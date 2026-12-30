package com.mmorpg.server;

import com.mmorpg.MMORPG;
import com.mmorpg.world.AdventurePortalData;
import com.mmorpg.world.AdventurePortalData.Portal;
import com.mmorpg.world.DungeonBuilder.DungeonType;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import java.util.*;

/** Operator-placed portals and a bounded, conflict-aware undo history. */
@EventBusSubscriber(modid = MMORPG.MODID)
public final class AdventurePortals {
    private static final Map<UUID, UUID> INSIDE = new HashMap<>();
    private static final Map<UUID, Deque<Change>> HISTORY = new HashMap<>();
    private static final int MAX_HISTORY = 20;
    /** Portails dont le cadre a deja ete verifie depuis le demarrage (un cadre cassé ensuite reste cassé : l'arche devient inactive). */
    private static final Set<UUID> HEALED = new HashSet<>();
    private record Change(Portal portal, boolean placed, Map<BlockPos, BlockState> before, Map<BlockPos, BlockState> after, long order) {
        Change(Portal portal, boolean placed, Map<BlockPos, BlockState> before, Map<BlockPos, BlockState> after) {
            this(portal, placed, before, after, SpawnEditor.nextOrder());
        }
    }
    private AdventurePortals() { }

    /** Demi-largeur de l'ouverture : 2 pour les arches normales, 4 pour le grand portail du monde ouvert. */
    private static int hw(Portal p) { return p.kind().equals("openworld") ? 4 : porte(p) ? 3 : 2; }
    /** Portail de donjon stylé (une arche par donjon, écran d'entrée au passage). */
    public static boolean porte(Portal p) { return p.kind().equals("porte"); }
    /** Hauteur du linteau (y du dernier rang du cadre). */
    private static int top(Portal p) { return p.kind().equals("openworld") || porte(p) ? 8 : 4; }
    /** Même bloc (les connexions de barrières, murets, vitres, etc. changent l'état sans changer l'arche). */
    private static boolean same(BlockState a, BlockState b) { return a.getBlock() == b.getBlock(); }
    /** Arche intacte : tout le voile et au moins 90 % du décor (une bougie volée ne l'éteint pas). */
    private static final Map<UUID, Boolean> INTACT = new HashMap<>();
    private static boolean intact(ServerLevel level, Portal p, boolean refresh) {
        if (!porte(p)) return frame(p).entrySet().stream().allMatch(e -> same(level.getBlockState(e.getKey()), e.getValue()));
        Boolean known = INTACT.get(p.id());
        if (known != null && !refresh) return known;
        var blocks = frame(p);
        long ok = blocks.entrySet().stream().filter(e -> same(level.getBlockState(e.getKey()), e.getValue())).count();
        boolean good = !blocks.isEmpty() && ok >= blocks.size() * 0.9 && DungeonPortalStyles.veil(p).stream().allMatch(v -> level.getBlockState(v).is(com.mmorpg.registry.ModBlocks.VOILE_DONJON.get()));
        INTACT.put(p.id(), good);
        return good;
    }

    public static AABB passage(Portal portal) {
        BlockPos p = portal.pos();
        if (portal.block() && portal.max().isPresent()) { BlockPos m = portal.max().get(); return new AABB(p.getX() - .3, p.getY() - .1, p.getZ() - .3, m.getX() + 1.3, m.getY() + 2, m.getZ() + 1.3); }
        if (portal.block()) return new AABB(p.getX() - .3, p.getY() - .1, p.getZ() - .3, p.getX() + 1.3, p.getY() + 2, p.getZ() + 1.3);
        int w = hw(portal) - 1, h = top(portal);
        return portal.widthX() ? new AABB(p.getX() - w, p.getY(), p.getZ() + .15, p.getX() + w + 1, p.getY() + h, p.getZ() + .85)
                : new AABB(p.getX() + .15, p.getY(), p.getZ() - w, p.getX() + .85, p.getY() + h, p.getZ() + w + 1);
    }
    public static String label(Portal portal) {
        return switch (portal.kind()) {
            case "donjon" -> DungeonType.byId(portal.dungeon()).label + " · " + new String[]{"normal", "héroïque", "mythique"}[portal.difficulty()] + " · niv. " + com.mmorpg.dungeon.DungeonMaster.requiredLevel(DungeonType.byId(portal.dungeon()), portal.difficulty());
            case "openworld" -> "Monde ouvert d'Aeloria";
            case "donjons" -> "Donjons : choix du donjon";
            case "porte" -> DungeonType.byId(portal.dungeon()).label + " · niv. " + DungeonType.byId(portal.dungeon()).level + "+";
            case "hub" -> "Hub : choix de classe";
            case "spawn" -> "Spawn d'Aeloria";
            default -> "Portail inconnu";
        };
    }
    public static boolean valid(Portal p) {
        return switch (p.kind()) {
            case "donjon" -> DungeonType.byId(p.dungeon()) != null && p.difficulty() >= 0 && p.difficulty() <= 2;
            case "porte" -> !p.block() && DungeonPortalStyles.exists(p.dungeon());
            case "hub", "spawn", "donjons", "openworld" -> true;
            default -> false;
        };
    }
    private static BlockState frame(Portal p, int x, int y) {
        if (Math.abs(x) == hw(p) && y == top(p) - 1) return com.mmorpg.registry.DecorBlocks.get(switch (p.kind()) {
            case "openworld" -> "cristal_azur"; default -> "cristal_arcane";
        }).defaultBlockState();
        return com.mmorpg.registry.DecorBlocks.get(y == top(p) ? "marbre_dore" : "marbre_poli").defaultBlockState();
    }
    private static Map<BlockPos, BlockState> frame(Portal p) {
        Map<BlockPos, BlockState> blocks = new LinkedHashMap<>();
        if (p.block()) return blocks;
        if (porte(p)) return DungeonPortalStyles.blocks(p);
        for (int x = -hw(p); x <= hw(p); x++) for (int y = 0; y <= top(p); y++) {
            if (Math.abs(x) == hw(p) || y == top(p)) blocks.put(p.at(x, y), frame(p, x, y));
        }
        return blocks;
    }
    /** Remet les blocs manquants (air) du cadre d'un portail enregistré ; les blocs différents ne sont jamais remplacés. @return nombre de blocs reposés */
    public static int heal(ServerLevel level, Portal portal) {
        if (!valid(portal) || !portal.dimension().equals(level.dimension())) return 0;
        int n = 0;
        for (var e : frame(portal).entrySet()) {
            BlockPos at = e.getKey();
            if (!level.hasChunkAt(at) || level.isOutsideBuildHeight(at) || !level.getBlockState(at).isAir()) continue;
            level.setBlockAndUpdate(at, e.getValue());
            n++;
        }
        if (n > 0) MMORPG.LOGGER.info("[MMORPG] Portail {} : {} bloc(s) du cadre rétabli(s) ({})", portal.id().toString().substring(0, 8), n, label(portal));
        return n;
    }
    private static void remember(ServerPlayer p, Change change) {
        Deque<Change> history = HISTORY.computeIfAbsent(p.getUUID(), id -> new ArrayDeque<>());
        history.push(change);
        while (history.size() > MAX_HISTORY) history.removeLast();
    }
    /** Only air is replaced. Terrain, block entities and inventories cannot be overwritten by placement. */
    public static boolean place(ServerPlayer player, Portal portal) {
        ServerLevel level = player.level();
        if (!valid(portal)) return fail(player, "Destination de portail inconnue : utilisez les suggestions de la commande.");
        if (!portal.dimension().equals(level.dimension())) return false;
        var data = AdventurePortalData.get(level.getServer());
        if (data.all().size() >= 256 || data.find(portal.id()) != null) return fail(player, "Limite de portails atteinte ou identifiant déjà utilisé.");
        for (Portal other : data.all()) if (!portal.block() && !other.block() && other.dimension().equals(portal.dimension()) && passage(other).inflate(2).intersects(passage(portal))) return fail(player, "Un portail est déjà trop proche.");
        if (portal.block()) {
            if (data.all().stream().anyMatch(o -> o.block() && o.dimension().equals(portal.dimension()) && o.pos().equals(portal.pos()))) return fail(player, "Ce bloc est déjà un portail.");
            if (portal.max().isEmpty() && level.getBlockState(portal.pos()).isAir()) return fail(player, "Visez un bloc.");
            if (portal.max().isPresent()) { var box = passage(portal); if (box.getXsize() > 40 || box.getYsize() > 40 || box.getZsize() > 40) return fail(player, "Zone trop grande (40 blocs max par côté)."); }
            data.put(portal);
            remember(player, new Change(portal, true, new LinkedHashMap<>(), new LinkedHashMap<>()));
            return true;
        }
        if (porte(portal)) {
            for (BlockPos at : frame(portal).keySet()) if (level.isOutsideBuildHeight(at) || !level.getWorldBorder().isWithinBounds(at) || !level.hasChunkAt(at) || !level.getBlockState(at).isAir())
                return fail(player, "Il faut un espace vide d'environ 15 blocs de large, 9 de profondeur et 20 de haut pour l'arche de ce donjon. Aucun terrain n'a été remplacé.");
            for (BlockPos g : DungeonPortalStyles.ground(portal)) if (level.getBlockState(g).getCollisionShape(level, g).isEmpty()) return fail(player, "Placez le portail sur un sol plat et solide.");
            var after = frame(portal);
            Map<BlockPos, BlockState> before = new LinkedHashMap<>();
            after.forEach((pos, state) -> before.put(pos, level.getBlockState(pos)));
            build(level, after);
            data.put(portal);
            INTACT.remove(portal.id());
            remember(player, new Change(portal, true, before, after));
            return true;
        }
        for (int x = -hw(portal); x <= hw(portal); x++) for (int y = 0; y <= top(portal); y++) {
            BlockPos at = portal.at(x, y);
            if (level.isOutsideBuildHeight(at) || !level.getWorldBorder().isWithinBounds(at) || !level.hasChunkAt(at) || !level.getBlockState(at).isAir()) return fail(player, "Il faut un espace vide de "+(2*hw(portal)+1)+" blocs de large et "+(top(portal)+1)+" de haut, dans la bordure du monde. Aucun terrain n'a été remplacé.");
        }
        for (int x = -hw(portal); x <= hw(portal); x++) {
            BlockPos ground = portal.at(x, -1);
            if (level.getBlockState(ground).getCollisionShape(level, ground).isEmpty()) return fail(player, "Placez le portail sur un sol plat et solide.");
        }
        var after = frame(portal);
        Map<BlockPos, BlockState> before = new LinkedHashMap<>();
        after.forEach((pos, state) -> before.put(pos, level.getBlockState(pos)));
        after.forEach(level::setBlockAndUpdate);
        data.put(portal);
        remember(player, new Change(portal, true, before, after));
        return true;
    }
    /** Pose sans réactions en chaîne (aucun objet ne tombe pendant la construction), puis raccords des barrières, murets et vitres. */
    private static void build(ServerLevel level, Map<BlockPos, BlockState> blocks) {
        blocks.forEach((pos, state) -> level.setBlock(pos, state, net.minecraft.world.level.block.Block.UPDATE_CLIENTS));
        blocks.forEach((pos, state) -> {
            BlockState shaped = net.minecraft.world.level.block.Block.updateFromNeighbourShapes(state, level, pos);
            if (!shaped.isAir() && shaped != state) level.setBlock(pos, shaped, net.minecraft.world.level.block.Block.UPDATE_CLIENTS);
        });
    }
    public static boolean remove(ServerPlayer player, Portal portal) {
        if (!portal.dimension().equals(player.level().dimension())) return false;
        var level = player.level();
        var data = AdventurePortalData.get(level.getServer());
        if (!portal.equals(data.find(portal.id()))) return false;
        Map<BlockPos, BlockState> before = new LinkedHashMap<>(), after = new LinkedHashMap<>();
        frame(portal).forEach((pos, state) -> {
            // Keep blocks subsequently changed by a builder.
            if (same(level.getBlockState(pos), state) && (level.getBlockEntity(pos) == null || porte(portal))) {
                before.put(pos, state); after.put(pos, Blocks.AIR.defaultBlockState());
            }
        });
        after.forEach(level::setBlockAndUpdate);
        data.remove(portal.id());
        HEALED.remove(portal.id());
        INTACT.remove(portal.id());
        remember(player, new Change(portal, false, before, after));
        return true;
    }
    public static boolean undo(ServerPlayer player) {
        Deque<Change> history = HISTORY.get(player.getUUID());
        if (SpawnEditor.lastOrder(player) > (history == null || history.isEmpty() ? 0 : history.peek().order())) return SpawnEditor.undoOwn(player);
        if (history == null || history.isEmpty()) return fail(player, "Aucune modification de portail à annuler dans cette session.");
        Change change = history.peek();
        var server = player.level().getServer();
        ServerLevel level = server.getLevel(change.portal().dimension());
        if (level == null) return fail(player, "La dimension de cette modification n'est pas disponible.");
        var data = AdventurePortalData.get(server);
        Portal current = data.find(change.portal().id());
        if (change.placed() ? !change.portal().equals(current) : current != null) return fail(player, "Le portail a été modifié depuis : annulation refusée pour préserver ces changements.");
        for (var entry : change.after().entrySet()) {
            if (!same(level.getBlockState(entry.getKey()), entry.getValue()) || (level.getBlockEntity(entry.getKey()) != null && !porte(change.portal()))) return fail(player, "Un bloc a été modifié depuis : annulation refusée pour ne pas écraser le travail d'un autre bâtisseur.");
        }
        if (porte(change.portal())) {
            if (change.placed()) change.before().forEach((pos, state) -> level.setBlock(pos, state, net.minecraft.world.level.block.Block.UPDATE_CLIENTS));
            else build(level, change.before());
            INTACT.remove(change.portal().id());
        } else change.before().forEach(level::setBlockAndUpdate);
        if (change.placed()) data.remove(change.portal().id()); else data.put(change.portal());
        history.pop();
        INSIDE.entrySet().removeIf(entry -> entry.getValue().equals(change.portal().id()));
        return true;
    }
    private static boolean fail(ServerPlayer p, String message) { p.sendSystemMessage(Component.literal(message).withColor(0xFF8080)); return false; }

    public static boolean allowed(ServerPlayer p, Portal portal) {
        if (valid(portal) && (portal.kind().equals("hub") || portal.kind().equals("spawn") || portal.kind().equals("openworld")))
            return p.isAlive() && !com.mmorpg.hub.ClassTrial.active(p) && !com.mmorpg.hub.CinematicManager.isLocked(p)
                    && RpgPlayers.get(p).pvpUntilTick <= p.level().getServer().getTickCount();
        if (!valid(portal) || !p.isAlive() || p.isSpectator() || !RpgPlayers.get(p).playerClass.isPlayable()) return false;
        if (com.mmorpg.hub.ClassTrial.active(p) || com.mmorpg.hub.CinematicManager.isLocked(p)) return false;
        if (RpgPlayers.get(p).pvpUntilTick > p.level().getServer().getTickCount()) return false;
        return switch (portal.kind()) {
            case "donjons", "porte" -> true;
            case "donjon" -> RpgPlayers.get(p).level >= com.mmorpg.dungeon.DungeonMaster.requiredLevel(DungeonType.byId(portal.dungeon()), portal.difficulty());
            default -> false;
        };
    }
    public static boolean nearDungeonMenu(ServerPlayer p){return AdventurePortalData.get(p.level().getServer()).all().stream().anyMatch(portal->portal.kind().equals("donjons")&&portal.dimension().equals(p.level().dimension())&&allowed(p,portal)&&p.distanceToSqr(portal.pos().getX()+.5,portal.pos().getY(),portal.pos().getZ()+.5)<=100);}
    /** Le joueur se tient près d'une arche de ce donjon (choix de difficulté sur son écran). */
    public static boolean nearPorte(ServerPlayer p, DungeonType t) {
        return t != null && AdventurePortalData.get(p.level().getServer()).all().stream().anyMatch(portal -> porte(portal) && portal.dungeon().equals(t.id) && portal.dimension().equals(p.level().dimension())
                && allowed(p, portal) && passage(portal).inflate(6).contains(p.position()));
    }
    public static void enter(ServerPlayer p, Portal portal) {
        if (!FeatureFlags.allow(p, "portails")) return;
        if (!allowed(p, portal)) { fail(p, "Accès refusé : choisissez votre classe, respectez le niveau et découvrez d'abord cette région. Terminez aussi tout essai, cinématique ou combat PvP."); return; }
        PortalAccess.grant(p, portal.kind().equals("donjons") || porte(portal) ? "donjon" : portal.kind());
        PortalOrigin.capture(p, portal);
        switch (portal.kind()) {
            case "hub" -> com.mmorpg.hub.HubManager.goToHub(p);
            case "spawn" -> { if (!PortalOrigin.exit(p)) com.mmorpg.hub.HubManager.goToSpawn(p); }
            case "openworld" -> com.mmorpg.hub.HubManager.goToOpenWorld(p);
            case "donjons" -> com.mmorpg.dungeon.DungeonMaster.open(p,null);
            case "porte" -> com.mmorpg.dungeon.DungeonMaster.openPortal(p, DungeonType.byId(portal.dungeon()));
            case "donjon" -> com.mmorpg.dungeon.InstanceManager.enterPool(p, com.mmorpg.dungeon.InstanceManager.pool(DungeonType.byId(portal.dungeon()), portal.difficulty()));
        }
    }
    /** Returning from an instance inside its entrance must not immediately start another run. */
    public static boolean visit(ServerPlayer p, Portal inside) {
        UUID previous = INSIDE.get(p.getUUID());
        if (inside == null) {
            Portal old = previous == null ? null : AdventurePortalData.get(p.level().getServer()).find(previous);
            // Clear only after physically stepping out near the source arch. Keep the marker while away in an instance.
            if (old == null || (old.dimension().equals(p.level().dimension()) && p.distanceToSqr(old.pos().getX() + .5, old.pos().getY(), old.pos().getZ() + .5) < 64)) INSIDE.remove(p.getUUID());
            return false;
        }
        INSIDE.put(p.getUUID(), inside.id());
        return !inside.id().equals(previous) && p.tickCount >= 40;
    }
    @SubscribeEvent public static void tick(ServerTickEvent.Post event) {
        var server = event.getServer();
        if (server.getTickCount() % 8 != 0) return;
        var portals = AdventurePortalData.get(server).all();
        for (ServerPlayer p : new ArrayList<>(server.getPlayerList().getPlayers())) {
            Portal inside = null;
            for (Portal portal : portals) {
                if (!valid(portal) || !p.level().dimension().equals(portal.dimension()) || p.distanceToSqr(portal.pos().getX() + .5, portal.pos().getY() + 2, portal.pos().getZ() + .5) > 32 * 32) continue;
                if (HEALED.add(portal.id())) heal(p.level(), portal);
                if (!intact(p.level(), portal, server.getTickCount() % 40 == 0)) continue;
                if (portal.block() && portal.max().isEmpty() && p.level().getBlockState(portal.pos()).isAir()) continue;
                int color = portal.kind().equals("openworld") ? 0x60C8FF : porte(portal) ? DungeonType.byId(portal.dungeon()).color : 0xB070FF;
                p.level().sendParticles(p, new DustParticleOptions(color, 1.3f), false, false, portal.pos().getX() + .5, portal.pos().getY() + (portal.block() ? 1.2 : top(portal) / 2.0), portal.pos().getZ() + .5, portal.kind().equals("openworld") ? 30 : 12, portal.block() ? .5 : portal.widthX() ? hw(portal) - .8 : .1, portal.block() ? .5 : top(portal) / 2.7, portal.block() ? .5 : portal.widthX() ? .1 : hw(portal) - .8, 0);
                if (portal.max().isPresent()) { var box = passage(portal); p.level().sendParticles(p, new DustParticleOptions(color, 1.3f), false, false, box.getCenter().x, box.getCenter().y, box.getCenter().z, 16, box.getXsize() / 2, box.getYsize() / 2, box.getZsize() / 2, 0); }
                if (p.distanceToSqr(portal.pos().getX() + .5, portal.pos().getY(), portal.pos().getZ() + .5) < 36 && server.getTickCount() % 40 == 0) p.sendOverlayMessage(Component.literal(label(portal)).withColor(color));
                if (passage(portal).contains(p.position())) inside = portal;
            }
            boolean entered = visit(p, inside);
            if (entered && !com.mmorpg.network.NetworkPlayers.portalBlocked(p)) enter(p, inside);
        }
    }
    @SubscribeEvent public static void logout(PlayerEvent.PlayerLoggedOutEvent event) { INSIDE.remove(event.getEntity().getUUID()); }
    @SubscribeEvent public static void stopped(ServerStoppedEvent event) { INSIDE.clear(); HISTORY.clear(); HEALED.clear(); INTACT.clear(); }

    private static int create(net.minecraft.commands.CommandSourceStack source, String kind, int region, String dungeon, int difficulty) throws com.mojang.brigadier.exceptions.CommandSyntaxException {
        return create(source, kind, region, dungeon, difficulty, false);
    }
    /** block=true : le bloc visé (6 blocs max) devient lui-même le portail, sans arche. */
    private static int create(net.minecraft.commands.CommandSourceStack source, String kind, int region, String dungeon, int difficulty, boolean block) throws com.mojang.brigadier.exceptions.CommandSyntaxException {
        ServerPlayer p = source.getPlayerOrException();
        if (block && kind.startsWith("zone:")) {
            kind = kind.substring(5);
            var sel = com.mmorpg.zone.ZoneManager.selection(p);
            if (!sel.complete() || !p.level().dimension().equals(sel.dimension)) { fail(p, "Sélectionnez 2 coins avec la baguette de zone (clic droit sur chaque coin)."); return 0; }
            BlockPos lo = new BlockPos(Math.min(sel.a.getX(), sel.b.getX()), Math.min(sel.a.getY(), sel.b.getY()), Math.min(sel.a.getZ(), sel.b.getZ()));
            BlockPos hi = new BlockPos(Math.max(sel.a.getX(), sel.b.getX()), Math.max(sel.a.getY(), sel.b.getY()), Math.max(sel.a.getZ(), sel.b.getZ()));
            Portal zp = new Portal(UUID.randomUUID(), p.level().dimension(), lo, true, kind, region, dungeon, difficulty, true, java.util.Optional.of(hi));
            if (!place(p, zp)) return 0;
            com.mmorpg.zone.ZoneManager.clearSelection(p);
            source.sendSuccess(() -> Component.literal("Zone portail : " + label(zp) + ". Entrer dans la zone téléporte. /portail supprimer (près de son coin min), /undoportail."), true);
            return 1;
        }
        if (block) {
            var hit = p.pick(6, 0, false);
            if (!(hit instanceof net.minecraft.world.phys.BlockHitResult bh) || hit.getType() != net.minecraft.world.phys.HitResult.Type.BLOCK) { fail(p, "Visez un bloc (6 blocs max)."); return 0; }
            Portal bp = new Portal(UUID.randomUUID(), p.level().dimension(), bh.getBlockPos(), true, kind, region, dungeon, difficulty, true);
            if (!place(p, bp)) return 0;
            source.sendSuccess(() -> Component.literal("Bloc portail : " + label(bp) + ". Marchez dessus pour entrer. /portail supprimer : retirer, /undoportail : annuler."), true);
            return 1;
        }
        Direction facing = p.getDirection();
        Portal portal = new Portal(UUID.randomUUID(), p.level().dimension(), p.blockPosition().relative(facing, 4), facing.getAxis() == Direction.Axis.Z, kind, region, dungeon, difficulty);
        if (!place(p, portal)) return 0;
        source.sendSuccess(() -> Component.literal("Portail posé : " + label(portal) + ". Traversez l'arche pour entrer. Annuler : /undoportail."), true);
        return 1;
    }
    /** Les 20 arches de donjon cote a cote, devant l'administrateur (16 blocs d'ecart, du plus facile au plus dur). */
    public static int galerie(ServerPlayer p) {
        Direction facing = p.getDirection(), side = facing.getClockWise();
        BlockPos start = p.blockPosition().relative(facing, 8);
        int n = 0;
        for (DungeonType t : DungeonType.values()) {
            BlockPos at = start.relative(side, (t.ordinal() - 10) * 16);
            Portal portal = new Portal(UUID.randomUUID(), p.level().dimension(), at, facing.getAxis() == Direction.Axis.Z, "porte", -1, t.id, 0);
            if (place(p, portal)) n++;
        }
        final int placed = n;
        p.sendSystemMessage(Component.literal(placed + " arche(s) de donjon posée(s) sur 20. /undoportail " + Math.max(1, placed) + " pour tout annuler.").withColor(placed == 20 ? 0x80FF80 : 0xFFC060));
        return placed;
    }
    private static void kinds(com.mojang.brigadier.builder.ArgumentBuilder<net.minecraft.commands.CommandSourceStack, ?> parent, boolean block) { kinds(parent, block, ""); }
    private static void kinds(com.mojang.brigadier.builder.ArgumentBuilder<net.minecraft.commands.CommandSourceStack, ?> parent, boolean block, String pre) {
        parent.then(Commands.literal("hub").executes(c -> create(c.getSource(), pre + "hub", -1, "", 0, block)));
        parent.then(Commands.literal("spawn").executes(c -> create(c.getSource(), pre + "spawn", -1, "", 0, block)));
        parent.then(Commands.literal("openworld").executes(c -> create(c.getSource(), pre + "openworld", -1, "", 0, block)));
        var dungeon = Commands.argument("type", StringArgumentType.word())
                .suggests((c, b) -> SharedSuggestionProvider.suggest(Arrays.stream(DungeonType.values()).map(t -> t.id), b))
                .executes(c -> create(c.getSource(), pre + (block ? "donjon" : "porte"), -1, StringArgumentType.getString(c, "type"), 0, block));
        for (int i = 0; i < 3; i++) {
            final int difficulty = i;
            dungeon.then(Commands.literal(new String[]{"normal", "heroique", "mythique"}[i]).executes(c -> create(c.getSource(), pre + "donjon", -1, StringArgumentType.getString(c, "type"), difficulty, block)));
        }
        parent.then(Commands.literal("donjon").then(dungeon));
    }
    @SubscribeEvent(priority = net.neoforged.bus.api.EventPriority.LOWEST)
    public static void commands(RegisterCommandsEvent event) {
        var dispatcher = event.getDispatcher();
        var root = Commands.literal("portail").requires(Commands.hasPermission(Commands.LEVEL_GAMEMASTERS));
        kinds(root, false);
        var blocRoot = Commands.literal("bloc");
        kinds(blocRoot, true);
        root.then(blocRoot);
        var zoneRoot = Commands.literal("zone");
        kinds(zoneRoot, true, "zone:");
        root.then(zoneRoot);
        root.then(Commands.literal("galerie").executes(c -> galerie(c.getSource().getPlayerOrException())));
        root.then(Commands.literal("liste").executes(c -> {
            var portals = AdventurePortalData.get(c.getSource().getServer()).all();
            c.getSource().sendSuccess(() -> Component.literal(portals.size() + " portail(s) enregistré(s)."), false);
            for (Portal portal : portals) c.getSource().sendSuccess(() -> Component.literal(portal.id().toString().substring(0, 8) + " · " + (valid(portal) ? label(portal) : "invalide") + " · " + portal.dimension().identifier() + " " + portal.pos().toShortString()), false);
            return portals.size();
        }));
        root.then(Commands.literal("supprimer").executes(c -> {
            ServerPlayer p = c.getSource().getPlayerOrException();
            Portal nearest = AdventurePortalData.get(p.level().getServer()).all().stream().filter(g -> g.dimension().equals(p.level().dimension()) && passage(g).distanceToSqr(p.position()) < 64).min(Comparator.comparingDouble(g -> passage(g).distanceToSqr(p.position()))).orElse(null);
            if (nearest == null) { fail(p, "Aucun portail à moins de 8 blocs."); return 0; }
            if (!remove(p, nearest)) return 0;
            c.getSource().sendSuccess(() -> Component.literal("Portail supprimé. /undoportail permet de le rétablir."), true);
            return 1;
        }));
        dispatcher.register(root);
        var undo = dispatcher.register(Commands.literal("undoportail").requires(Commands.hasPermission(Commands.LEVEL_GAMEMASTERS))
                .executes(c -> { boolean ok = undo(c.getSource().getPlayerOrException()); if (ok) c.getSource().sendSuccess(() -> Component.literal("Dernier aménagement annulé ; état précédent restauré."), true); return ok ? 1 : 0; })
                .then(Commands.argument("nombre", IntegerArgumentType.integer(1, MAX_HISTORY)).executes(c -> {
                    int count = 0;
                    for (int i = 0; i < IntegerArgumentType.getInteger(c, "nombre") && undo(c.getSource().getPlayerOrException()); i++) count++;
                    final int total = count; c.getSource().sendSuccess(() -> Component.literal(total + " modification(s) de portail annulée(s)."), true); return count;
                })));
        if (dispatcher.getRoot().getChild("undo") == null) dispatcher.register(Commands.literal("undo").requires(Commands.hasPermission(Commands.LEVEL_GAMEMASTERS)).executes(undo.getCommand()).redirect(undo));
    }
}
