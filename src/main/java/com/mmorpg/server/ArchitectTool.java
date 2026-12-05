package com.mmorpg.server;

import com.mmorpg.MMORPG;
import com.mmorpg.network.Net;
import com.mmorpg.network.S2COpenScreen;
import com.mmorpg.registry.ModItems;
import net.minecraft.commands.Commands;
import net.minecraft.commands.arguments.blocks.BlockStateParser;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.permissions.Permissions;
import net.minecraft.util.ProblemReporter;
import net.minecraft.world.Clearable;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.TagValueInput;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;

import java.util.*;

/**
 * Atelier d'architecte : outil de construction des operateurs (selection, pinceaux, remplissage, copier/coller,
 * annuler/refaire). Ecrit pour le mod ; le client n'envoie que des intentions, le serveur reverifie tout.
 */
@EventBusSubscriber(modid = MMORPG.MODID)
public final class ArchitectTool {
    /** Blocs modifies au plus par operation. */
    public static final int MAX_BLOCKS = 300_000;
    public static final int MAX_RADIUS = 32;
    /** Distance maximale entre le joueur et le point vise. */
    public static final int REACH = 160;
    private static final int HISTORY = 40;
    /** Blocs gardes au plus dans l'historique d'un joueur (annuler + refaire). */
    private static final int HISTORY_BLOCKS = 3_000_000;
    /** Pas de lâchers d'objets, pas d'effets de bloc-entité (contenus non éjectés), pas de mises à jour de voisins. */
    static final int FLAGS = Block.UPDATE_CLIENTS | Block.UPDATE_SUPPRESS_DROPS | Block.UPDATE_SKIP_BLOCK_ENTITY_SIDEEFFECTS;

    public enum Shape { SPHERE, CUBE, CYLINDRE }

    record Snap(BlockState state, CompoundTag be) { }
    record Change(ResourceKey<Level> dim, String label, Map<BlockPos, Snap> before, Map<BlockPos, Snap> after) {
        int size() { return before.size(); }
    }
    record Clip(int sx, int sy, int sz, List<Map.Entry<BlockPos, Snap>> blocks) { }

    static final class Session {
        ResourceKey<Level> dim;
        BlockPos a, b;
        Clip clip;
        final Deque<Change> undo = new ArrayDeque<>(), redo = new ArrayDeque<>();
        long busyUntil;
    }

    private static final Map<UUID, Session> SESSIONS = new HashMap<>();

    private ArchitectTool() {
    }

    static Session session(ServerPlayer p) {
        return SESSIONS.computeIfAbsent(p.getUUID(), k -> new Session());
    }

    public static boolean allowed(ServerPlayer p) {
        return p.permissions().hasPermission(Permissions.COMMANDS_GAMEMASTER);
    }

    // ------------------------------------------------------------------ actions réseau

    /** Point d'entrée des paquets « architect ». Renvoie le message affiché (vide si rien). */
    public static String action(ServerPlayer p, CompoundTag d) {
        if (!allowed(p)) return "";
        String msg;
        try {
            msg = switch (d.getStringOr("action", "")) {
                case "corner" -> corner(p, d.getBooleanOr("second", false), pos(d, "pos"));
                case "brush" -> brush(p, d.getStringOr("mode", ""), shape(d), d.getIntOr("radius", 1), pos(d, "pos"),
                        state(p, d.getStringOr("block", "")), d.getBooleanOr("surface", true));
                case "fill" -> fill(p, state(p, d.getStringOr("block", "")), "fill");
                case "clear" -> fill(p, Blocks.AIR.defaultBlockState(), "clear");
                case "walls" -> fill(p, state(p, d.getStringOr("block", "")), "walls");
                case "shell" -> fill(p, state(p, d.getStringOr("block", "")), "shell");
                case "replace" -> replace(p, state(p, d.getStringOr("filter", "")), state(p, d.getStringOr("block", "")));
                case "copy" -> copy(p);
                case "paste" -> paste(p, pos(d, "pos"), d.getIntOr("rotation", 0), d.getBooleanOr("skipAir", true));
                case "undo" -> undo(p);
                case "redo" -> redo(p);
                case "deselect" -> {
                    var s = session(p);
                    s.a = s.b = null;
                    yield "Sélection effacée.";
                }
                case "sync" -> "";
                default -> "Action inconnue.";
            };
        } catch (IllegalArgumentException e) {
            msg = e.getMessage();
        }
        sync(p, msg);
        return msg;
    }

    private static BlockPos pos(CompoundTag d, String key) {
        var t = d.getCompoundOrEmpty(key);
        if (!t.contains("x") || !t.contains("y") || !t.contains("z")) throw new IllegalArgumentException("Position manquante.");
        return new BlockPos(t.getIntOr("x", 0), t.getIntOr("y", 0), t.getIntOr("z", 0));
    }

    private static Shape shape(CompoundTag d) {
        try {
            return Shape.valueOf(d.getStringOr("shape", "SPHERE"));
        } catch (IllegalArgumentException e) {
            return Shape.SPHERE;
        }
    }

    /** Lit un état de bloc au format des commandes (« minecraft:oak_stairs[facing=east] »), sans NBT. */
    static BlockState state(ServerPlayer p, String text) {
        if (text.isBlank()) throw new IllegalArgumentException("Choisis d'abord un bloc (clic molette sur un bloc ou menu de l'atelier).");
        try {
            return BlockStateParser.parseForBlock(p.registryAccess().lookupOrThrow(Registries.BLOCK), text, false).blockState();
        } catch (Exception e) {
            throw new IllegalArgumentException("Bloc inconnu : " + text);
        }
    }

    private static void reachable(ServerPlayer p, BlockPos pos) {
        ServerLevel level = p.level();
        if (pos.distSqr(p.blockPosition()) > (double) REACH * REACH) throw new IllegalArgumentException("Point trop éloigné (" + REACH + " blocs max).");
        if (level.isOutsideBuildHeight(pos) || !level.getWorldBorder().isWithinBounds(pos)) throw new IllegalArgumentException("Hors des limites du monde.");
    }

    private static void loaded(ServerLevel level, Collection<BlockPos> cells) {
        long last = Long.MIN_VALUE;
        for (BlockPos c : cells) {
            long chunk = (long) (c.getX() >> 4) << 32 | ((c.getZ() >> 4) & 0xFFFFFFFFL);
            if (chunk == last) continue;
            last = chunk;
            if (!level.hasChunkAt(c)) throw new IllegalArgumentException("Une partie de la zone n'est pas chargée : rapproche-toi.");
        }
    }

    private static void loadedBox(ServerLevel level, BlockPos min, BlockPos max) {
        for (int cx = min.getX() >> 4; cx <= max.getX() >> 4; cx++)
            for (int cz = min.getZ() >> 4; cz <= max.getZ() >> 4; cz++)
                if (!level.hasChunk(cx, cz)) throw new IllegalArgumentException("Une partie de la zone n'est pas chargée : rapproche-toi.");
    }

    // ------------------------------------------------------------------ sélection

    static String corner(ServerPlayer p, boolean second, BlockPos pos) {
        reachable(p, pos);
        var s = session(p);
        if (s.dim != null && !s.dim.equals(p.level().dimension())) s.a = s.b = null;
        s.dim = p.level().dimension();
        if (second) s.b = pos.immutable();
        else s.a = pos.immutable();
        return (second ? "Coin 2 : " : "Coin 1 : ") + pos.toShortString() + volumeText(s);
    }

    private static String volumeText(Session s) {
        if (s.a == null || s.b == null) return "";
        long v = (long) (Math.abs(s.a.getX() - s.b.getX()) + 1) * (Math.abs(s.a.getY() - s.b.getY()) + 1) * (Math.abs(s.a.getZ() - s.b.getZ()) + 1);
        return " (" + v + " blocs)";
    }

    private static BlockPos[] box(ServerPlayer p) {
        var s = session(p);
        if (s.a == null || s.b == null) throw new IllegalArgumentException("Sélectionne deux coins (clic gauche puis clic droit en mode Sélection).");
        if (!p.level().dimension().equals(s.dim)) throw new IllegalArgumentException("La sélection est dans une autre dimension.");
        BlockPos min = BlockPos.min(s.a, s.b), max = BlockPos.max(s.a, s.b);
        long v = (long) (max.getX() - min.getX() + 1) * (max.getY() - min.getY() + 1) * (max.getZ() - min.getZ() + 1);
        if (v > MAX_BLOCKS) throw new IllegalArgumentException("Sélection trop grande : " + v + " blocs (" + MAX_BLOCKS + " max).");
        return new BlockPos[]{min, max};
    }

    // ------------------------------------------------------------------ opérations

    static String fill(ServerPlayer p, BlockState state, String kind) {
        BlockPos[] b = box(p);
        BlockPos min = b[0], max = b[1];
        Map<BlockPos, Snap> target = new LinkedHashMap<>();
        Snap snap = new Snap(state, null);
        for (BlockPos c : BlockPos.betweenClosed(min, max)) {
            boolean edgeX = c.getX() == min.getX() || c.getX() == max.getX();
            boolean edgeZ = c.getZ() == min.getZ() || c.getZ() == max.getZ();
            boolean edgeY = c.getY() == min.getY() || c.getY() == max.getY();
            boolean keep = switch (kind) {
                case "walls" -> edgeX || edgeZ;
                case "shell" -> edgeX || edgeZ || edgeY;
                default -> true;
            };
            if (keep) target.put(c.immutable(), snap);
        }
        String label = switch (kind) {
            case "clear" -> "Vider";
            case "walls" -> "Murs";
            case "shell" -> "Contour";
            default -> "Remplir";
        };
        int n = apply(p, label, target, false);
        return label + " : " + n + " bloc(s) modifié(s).";
    }

    static String replace(ServerPlayer p, BlockState filter, BlockState state) {
        BlockPos[] b = box(p);
        ServerLevel level = p.level();
        loadedBox(level, b[0], b[1]);
        Map<BlockPos, Snap> target = new LinkedHashMap<>();
        Snap snap = new Snap(state, null);
        for (BlockPos c : BlockPos.betweenClosed(b[0], b[1]))
            if (level.getBlockState(c).is(filter.getBlock())) target.put(c.immutable(), snap);
        int n = apply(p, "Remplacer", target, false);
        return "Remplacer : " + n + " bloc(s) modifié(s).";
    }

    /** Cellules d'un pinceau centré sur {@code center}. */
    static List<BlockPos> brushCells(Shape shape, int r, BlockPos center) {
        List<BlockPos> out = new ArrayList<>();
        double lim = (r + .5) * (r + .5);
        for (int dx = -r; dx <= r; dx++)
            for (int dy = -r; dy <= r; dy++)
                for (int dz = -r; dz <= r; dz++) {
                    boolean in = switch (shape) {
                        case CUBE -> true;
                        case SPHERE -> dx * dx + dy * dy + dz * dz <= lim;
                        case CYLINDRE -> dx * dx + dz * dz <= lim;
                    };
                    if (in) out.add(center.offset(dx, dy, dz));
                }
        return out;
    }

    static String brush(ServerPlayer p, String mode, Shape shape, int radius, BlockPos center, BlockState state, boolean surfaceOnly) {
        if (!mode.equals("place") && !mode.equals("erase") && !mode.equals("paint")) return "Pinceau inconnu.";
        reachable(p, center);
        var s = session(p);
        long now = System.currentTimeMillis();
        if (now < s.busyUntil) return "";
        int r = Math.max(0, Math.min(MAX_RADIUS, radius));
        ServerLevel level = p.level();
        List<BlockPos> cells = brushCells(shape, r, center);
        loaded(level, cells);
        Map<BlockPos, Snap> target = new LinkedHashMap<>();
        Snap air = new Snap(Blocks.AIR.defaultBlockState(), null), paint = new Snap(state, null);
        for (BlockPos c : cells) {
            if (level.isOutsideBuildHeight(c)) continue;
            BlockState cur = level.getBlockState(c);
            switch (mode) {
                case "place" -> { if (cur.canBeReplaced()) target.put(c, paint); }
                case "erase" -> { if (!cur.isAir()) target.put(c, air); }
                default -> { if (!cur.isAir() && (!surfaceOnly || exposed(level, c))) target.put(c, paint); }
            }
        }
        int n = apply(p, switch (mode) { case "place" -> "Pinceau"; case "erase" -> "Gomme"; default -> "Peinture"; }, target, true);
        s.busyUntil = now + Math.min(1500, n / 150);
        return "";
    }

    private static boolean exposed(ServerLevel level, BlockPos c) {
        for (var dir : net.minecraft.core.Direction.values()) {
            BlockState n = level.getBlockState(c.relative(dir));
            if (n.isAir() || !n.canOcclude()) return true;
        }
        return false;
    }

    static String copy(ServerPlayer p) {
        BlockPos[] b = box(p);
        ServerLevel level = p.level();
        loadedBox(level, b[0], b[1]);
        List<Map.Entry<BlockPos, Snap>> blocks = new ArrayList<>();
        for (BlockPos c : BlockPos.betweenClosed(b[0], b[1])) blocks.add(Map.entry(c.subtract(b[0]), snapshot(level, c)));
        var s = session(p);
        s.clip = new Clip(b[1].getX() - b[0].getX() + 1, b[1].getY() - b[0].getY() + 1, b[1].getZ() - b[0].getZ() + 1, blocks);
        return "Copié : " + blocks.size() + " blocs (" + s.clip.sx + "×" + s.clip.sy + "×" + s.clip.sz + ").";
    }

    /** Position relative tournée autour de l'axe vertical dans une boîte sx × sz (quarts de tour horaires). */
    static BlockPos rotate(BlockPos rel, int quarter, int sx, int sz) {
        return switch (quarter & 3) {
            case 1 -> new BlockPos(sz - 1 - rel.getZ(), rel.getY(), rel.getX());
            case 2 -> new BlockPos(sx - 1 - rel.getX(), rel.getY(), sz - 1 - rel.getZ());
            case 3 -> new BlockPos(rel.getZ(), rel.getY(), sx - 1 - rel.getX());
            default -> rel;
        };
    }

    static String paste(ServerPlayer p, BlockPos at, int quarter, boolean skipAir) {
        var s = session(p);
        if (s.clip == null) throw new IllegalArgumentException("Presse-papiers vide : sélectionne une zone puis Copier.");
        reachable(p, at);
        Rotation rot = Rotation.values()[quarter & 3];
        Map<BlockPos, Snap> target = new LinkedHashMap<>();
        for (var e : s.clip.blocks) {
            Snap snap = e.getValue();
            if (skipAir && snap.state.isAir()) continue;
            BlockPos c = at.offset(rotate(e.getKey(), quarter, s.clip.sx, s.clip.sz));
            if (p.level().isOutsideBuildHeight(c)) continue;
            target.put(c, new Snap(snap.state.rotate(rot), snap.be));
        }
        int n = apply(p, "Coller", target, false);
        return "Collé : " + n + " bloc(s).";
    }

    // ------------------------------------------------------------------ application et historique

    static Snap snapshot(ServerLevel level, BlockPos c) {
        var be = level.getBlockEntity(c);
        return new Snap(level.getBlockState(c), be == null ? null : be.saveWithFullMetadata(level.registryAccess()));
    }

    static void write(ServerLevel level, BlockPos c, Snap snap) {
        // le contenu d'un coffre remplacé est gardé dans l'instantané (annuler le rend) : jamais éjecté au sol
        if (level.getBlockEntity(c) instanceof Clearable clearable) clearable.clearContent();
        level.setBlock(c, snap.state, FLAGS);
        if (snap.be != null) {
            var be = level.getBlockEntity(c);
            if (be != null) {
                be.loadWithComponents(TagValueInput.create(ProblemReporter.DISCARDING, level.registryAccess(), snap.be));
                be.setChanged();
                level.sendBlockUpdated(c, snap.state, snap.state, Block.UPDATE_CLIENTS);
            }
        }
    }

    /** Applique un état cible, enregistre l'opération ; renvoie le nombre de blocs réellement changés. */
    static int apply(ServerPlayer p, String label, Map<BlockPos, Snap> target, boolean quiet) {
        if (target.size() > MAX_BLOCKS) throw new IllegalArgumentException("Opération trop grande : " + target.size() + " blocs (" + MAX_BLOCKS + " max).");
        ServerLevel level = p.level();
        loaded(level, target.keySet());
        Map<BlockPos, Snap> before = new LinkedHashMap<>(), after = new LinkedHashMap<>();
        for (var e : target.entrySet()) {
            BlockPos c = e.getKey();
            if (level.isOutsideBuildHeight(c) || !level.getWorldBorder().isWithinBounds(c)) continue;
            Snap old = snapshot(level, c);
            if (old.state.equals(e.getValue().state) && old.be == null && e.getValue().be == null) continue;
            before.put(c, old);
            after.put(c, e.getValue());
            write(level, c, e.getValue());
        }
        if (!before.isEmpty()) {
            var s = session(p);
            s.undo.push(new Change(level.dimension(), label, before, after));
            s.redo.clear();
            trim(s);
            if (!quiet || before.size() > 2000)
                MMORPG.LOGGER.info("[MMORPG] ARCHITECTE : {} {} {} bloc(s) dans {}", p.getGameProfile().name(), label, before.size(), level.dimension().identifier());
        }
        return before.size();
    }

    private static void trim(Session s) {
        long total = 0;
        for (var c : s.undo) total += c.size();
        for (var c : s.redo) total += c.size();
        while (s.undo.size() > HISTORY || (total > HISTORY_BLOCKS && s.undo.size() > 1)) total -= s.undo.removeLast().size();
    }

    private static String replay(ServerPlayer p, Deque<Change> from, Deque<Change> to, boolean undo) {
        var s = session(p);
        Change c = from.peek();
        if (c == null) return undo ? "Rien à annuler." : "Rien à refaire.";
        if (!c.dim.equals(p.level().dimension())) return "Cette opération a été faite dans une autre dimension.";
        ServerLevel level = p.level();
        loaded(level, c.before.keySet());
        from.pop();
        var states = undo ? c.before : c.after;
        for (var e : states.entrySet()) write(level, e.getKey(), e.getValue());
        to.push(c);
        trim(s);
        MMORPG.LOGGER.info("[MMORPG] ARCHITECTE : {} {} « {} » ({} blocs)", p.getGameProfile().name(), undo ? "annule" : "refait", c.label, c.size());
        return (undo ? "Annulé : " : "Refait : ") + c.label + " (" + c.size() + " blocs).";
    }

    static String undo(ServerPlayer p) {
        var s = session(p);
        return replay(p, s.undo, s.redo, true);
    }

    static String redo(ServerPlayer p) {
        var s = session(p);
        return replay(p, s.redo, s.undo, false);
    }

    // ------------------------------------------------------------------ synchronisation client

    static void sync(ServerPlayer p, String message) {
        if (p instanceof net.neoforged.neoforge.common.util.FakePlayer) return;
        var s = session(p);
        CompoundTag t = new CompoundTag();
        t.putString("message", message == null ? "" : message);
        boolean here = s.dim != null && s.dim.equals(p.level().dimension());
        if (here && s.a != null) t.putLong("a", s.a.asLong());
        if (here && s.b != null) t.putLong("b", s.b.asLong());
        if (s.clip != null) {
            t.putInt("cx", s.clip.sx);
            t.putInt("cy", s.clip.sy);
            t.putInt("cz", s.clip.sz);
        }
        t.putInt("undo", s.undo.size());
        t.putInt("redo", s.redo.size());
        t.putString("undoLabel", s.undo.isEmpty() ? "" : s.undo.peek().label);
        Net.toPlayer(p, new S2COpenScreen(S2COpenScreen.ARCHITECT_STATE, t));
    }

    // ------------------------------------------------------------------ commandes et cycle de vie

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent event) {
        var root = Commands.literal("architecte").requires(Commands.hasPermission(Commands.LEVEL_GAMEMASTERS))
                .executes(c -> {
                    var p = c.getSource().getPlayerOrException();
                    if (!p.getInventory().add(new ItemStack(ModItems.ARCHITECT_WAND.get()))) return 0;
                    p.sendSystemMessage(Component.literal("Baguette d'architecte reçue. Touche O : menu de l'atelier."));
                    sync(p, "");
                    return 1;
                });
        root.then(Commands.literal("annuler").executes(c -> say(c.getSource().getPlayerOrException(), undo(c.getSource().getPlayerOrException()))));
        root.then(Commands.literal("refaire").executes(c -> say(c.getSource().getPlayerOrException(), redo(c.getSource().getPlayerOrException()))));
        event.getDispatcher().register(root);
    }

    private static int say(ServerPlayer p, String msg) {
        p.sendSystemMessage(Component.literal(msg));
        sync(p, "");
        return 1;
    }

    @SubscribeEvent
    public static void logout(PlayerEvent.PlayerLoggedOutEvent event) {
        SESSIONS.remove(event.getEntity().getUUID());
    }

    @SubscribeEvent
    public static void stopped(ServerStoppedEvent event) {
        SESSIONS.clear();
    }
}
