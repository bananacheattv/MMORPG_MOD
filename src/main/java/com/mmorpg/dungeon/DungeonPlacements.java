package com.mmorpg.dungeon;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.mmorpg.MMORPG;
import com.mmorpg.config.ConfigManager;
import com.mmorpg.network.Net;
import com.mmorpg.network.S2COpenScreen;
import com.mmorpg.registry.ModBlocks;
import com.mmorpg.registry.ModEntities;
import com.mmorpg.registry.ModItems;
import com.mmorpg.server.MobSpawner;
import com.mmorpg.server.QuestEditor;
import com.mmorpg.world.DungeonBuilder.DungeonType;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.StringTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/**
 * Placements poses a la main dans le donjon de setup avec l'outil de donjon : monstres (un seul ou un groupe) et coffres. Ils sont
 * enregistres a chaque geste (config/donjons/&lt;id&gt;.placements.json, positions dans le repere du plan) et rejoues dans chaque
 * exemplaire : les coffres a la construction, les monstres quand un joueur approche (une fois par expedition).
 */
@EventBusSubscriber(modid = MMORPG.MODID)
public final class DungeonPlacements {
    /** Distance (horizontale / verticale) a laquelle un placement de monstres s'eveille. */
    private static final int WAKE = 24, WAKE_Y = 10;
    public static final int MAX_GROUP = 20;
    private static final String TEXT = "placement";

    public static final class Mobs {
        public int x, y, z;
        /** Une cle par monstre (repetee pour plusieurs exemplaires). */
        public List<String> keys = new ArrayList<>();
    }

    public static final class Chest {
        public int x, y, z;
        public boolean treasure;
        public String face = "north";
    }

    public static final class Data {
        public List<Mobs> mobs = new ArrayList<>();
        public List<Chest> chests = new ArrayList<>();
        /** Coffres du plan retires a la gomme. */
        public List<int[]> removed = new ArrayList<>();
    }

    /** Reglage de l'outil pour un administrateur. */
    private static final class Tool {
        String mode = "mobs";
        final Map<String, Integer> counts = new LinkedHashMap<>();
        int room = -1;
    }

    private static final Gson GSON = new GsonBuilder().setPrettyPrinting().create();
    private static final Map<String, Data> CACHE = new HashMap<>();
    private static final Map<UUID, Tool> TOOLS = new HashMap<>();
    private static final Map<UUID, Long> LAST = new HashMap<>();

    private DungeonPlacements() {
    }

    // ------------------------------------------------------------------ enregistrement

    static Path file(DungeonType t) {
        return ConfigManager.dir().resolve("donjons").resolve(t.id + ".placements.json");
    }

    public static synchronized Data get(DungeonType t) {
        return CACHE.computeIfAbsent(file(t).toString(), k -> {
            Path f = Path.of(k);
            if (!Files.exists(f)) return new Data();
            try {
                Data d = GSON.fromJson(Files.readString(f, StandardCharsets.UTF_8), Data.class);
                return d == null ? new Data() : d;
            } catch (Exception e) {
                MMORPG.LOGGER.error("[MMORPG] Placements de donjon illisibles : {}", f, e);
                try {
                    Files.copy(f, f.resolveSibling(f.getFileName() + ".illisible"), java.nio.file.StandardCopyOption.REPLACE_EXISTING);
                } catch (IOException ignored) {
                }
                return new Data();
            }
        });
    }

    public static synchronized boolean save(DungeonType t) {
        Path f = file(t);
        try {
            Files.createDirectories(f.getParent());
            Path tmp = f.resolveSibling(t.id + ".placements.tmp");
            Files.writeString(tmp, GSON.toJson(get(t)), StandardCharsets.UTF_8);
            Files.move(tmp, f, java.nio.file.StandardCopyOption.REPLACE_EXISTING);
            return true;
        } catch (IOException e) {
            MMORPG.LOGGER.error("[MMORPG] Enregistrement des placements impossible : {}", f, e);
            return false;
        }
    }

    static synchronized void forget(DungeonType t) {
        CACHE.remove(file(t).toString());
    }

    // ------------------------------------------------------------------ coffres dans un exemplaire

    private static BlockPos at(BlockPos o, int x, int y, int z) {
        return o.offset(x, y - 1, z);
    }

    /** Apres le remplissage normal des coffres : pose ceux ajoutes a la main et retire ceux gommes. */
    static void applyChests(ServerLevel level, BlockPos o, DungeonType t, int bonus) {
        Data d = get(t);
        for (int[] r : d.removed) {
            BlockPos p = at(o, r[0], r[1], r[2]);
            if (isChest(level.getBlockState(p))) clearChest(level, p);
        }
        var rnd = level.getRandom();
        for (Chest c : d.chests) {
            BlockPos p = at(o, c.x, c.y, c.z);
            placeChest(level, p, Direction.byName(c.face));
            var loot = c.treasure ? DungeonLoot.treasure(t, rnd, bonus) : DungeonLoot.room(t, rnd);
            DungeonLoot.fill(level, p, loot.size() > 27 ? loot.subList(0, 27) : loot, rnd);
        }
    }

    private static boolean isChest(BlockState s) {
        return s.is(ModBlocks.DUNGEON_CHEST.get()) || s.is(Blocks.CHEST);
    }

    private static void clearChest(ServerLevel level, BlockPos p) {
        if (level.getBlockEntity(p) instanceof net.minecraft.world.level.block.entity.ChestBlockEntity c) c.clearContent();
        level.setBlock(p, Blocks.AIR.defaultBlockState(), Block.UPDATE_CLIENTS);
    }

    private static void placeChest(ServerLevel level, BlockPos p, Direction face) {
        BlockState s = ModBlocks.DUNGEON_CHEST.get().defaultBlockState();
        if (face != null && s.hasProperty(BlockStateProperties.HORIZONTAL_FACING)) s = s.setValue(BlockStateProperties.HORIZONTAL_FACING, face);
        level.setBlock(p, s, Block.UPDATE_CLIENTS);
    }

    // ------------------------------------------------------------------ outil

    public static void give(ServerPlayer p) {
        if (!p.getInventory().contains(s -> s.is(ModItems.DUNGEON_TOOL.get()))) p.getInventory().add(new ItemStack(ModItems.DUNGEON_TOOL.get()));
    }

    private static InstanceData.Slot setupSlot(ServerPlayer p) {
        var slot = InstanceManager.slotAt(p.level().getServer(), p.level(), p.getX(), p.getZ());
        return slot != null && InstanceManager.isSetupSlot(slot) ? slot : null;
    }

    private static Tool tool(ServerPlayer p, DungeonType t) {
        Tool tool = TOOLS.computeIfAbsent(p.getUUID(), k -> new Tool());
        tool.counts.keySet().removeIf(k -> !ModEntities.SPAWNABLE.containsKey(k));
        if (tool.counts.isEmpty()) {
            var keys = mobKeys(t);
            if (!keys.isEmpty()) tool.counts.put(keys.getFirst(), 1);
        }
        return tool;
    }

    /** Monstres proposes : ceux du donjon d'abord, puis tous les autres (hors boss). */
    static List<String> mobKeys(DungeonType t) {
        var out = new java.util.LinkedHashSet<String>();
        for (String k : t.mobs) if (ModEntities.SPAWNABLE.containsKey(k)) out.add(k);
        for (String k : ModEntities.SPAWNABLE.keySet()) {
            var cfg = ConfigManager.mob(k);
            if (cfg != null && !cfg.boss) out.add(k);
        }
        return List.copyOf(out);
    }

    /** Ouvre le menu de l'outil (ou le met a jour). */
    public static void open(ServerPlayer p, boolean refresh) {
        if (!QuestEditor.allowed(p)) return;
        var slot = setupSlot(p);
        if (slot == null) {
            p.sendSystemMessage(Component.literal("L'outil de donjon ne sert que dans un donjon de setup (/donjonsetup <donjon>).").withColor(0xFF6050));
            return;
        }
        DungeonType t = InstanceManager.typeOf(slot.pool);
        Tool tool = tool(p, t);
        Data d = get(t);
        CompoundTag tag = new CompoundTag();
        tag.putBoolean("tool", true);
        tag.putBoolean("refresh", refresh);
        tag.putString("label", t.label);
        tag.putString("mode", tool.mode);
        tag.putInt("own", (int) t.mobs.stream().filter(ModEntities.SPAWNABLE::containsKey).count());
        ListTag keys = new ListTag();
        for (String k : mobKeys(t)) keys.add(StringTag.valueOf(k));
        tag.put("keys", keys);
        CompoundTag counts = new CompoundTag();
        tool.counts.forEach(counts::putInt);
        tag.put("counts", counts);
        tag.putInt("mobs", d.mobs.size());
        tag.putInt("chests", d.chests.size());
        var rooms = Blueprint.of(t).meta.rooms;
        tag.putString("room", tool.room < 0 || tool.room >= rooms.size() ? "" : rooms.get(tool.room).n);
        Net.toPlayer(p, new S2COpenScreen(S2COpenScreen.DUNGEON_SETUP, tag));
    }

    /** Reglages envoyes par le menu (actions « tool_* » de {@link DungeonSetup}). */
    static void action(ServerPlayer p, InstanceData.Slot slot, CompoundTag data) {
        DungeonType t = InstanceManager.typeOf(slot.pool);
        Tool tool = tool(p, t);
        switch (data.getStringOr("do", "")) {
            case "tool_mode" -> {
                String m = data.getStringOr("mode", "");
                if (m.equals("mobs") || m.equals("chest") || m.equals("treasure")) tool.mode = m;
            }
            case "tool_count" -> {
                String key = data.getStringOr("key", "");
                if (!ModEntities.SPAWNABLE.containsKey(key)) return;
                int total = tool.counts.values().stream().mapToInt(Integer::intValue).sum();
                int now = tool.counts.getOrDefault(key, 0);
                int next = Math.clamp(now + data.getIntOr("add", 0), 0, now + MAX_GROUP - total);
                tool.mode = "mobs";
                if (next == 0) tool.counts.remove(key);
                else tool.counts.put(key, next);
            }
            case "tool_only" -> {
                String key = data.getStringOr("key", "");
                if (!ModEntities.SPAWNABLE.containsKey(key)) return;
                tool.mode = "mobs";
                tool.counts.clear();
                tool.counts.put(key, 1);
            }
            case "tool_room" -> {
                var rooms = Blueprint.of(t).meta.rooms;
                if (rooms.isEmpty()) return;
                tool.room = Math.floorMod(tool.room + data.getIntOr("add", 1), rooms.size());
                teleportRoom(p, slot, rooms.get(tool.room));
            }
            case "tool_open" -> {
                give(p);
            }
            default -> {
                return;
            }
        }
        open(p, !data.getStringOr("do", "").equals("tool_open"));
    }

    /** Les herses restent fermees dans le setup : on saute d'une salle a l'autre. */
    private static void teleportRoom(ServerPlayer p, InstanceData.Slot slot, Blueprint.Room room) {
        ServerLevel level = (ServerLevel) p.level();
        int[] b = room.b;
        BlockPos o = slot.origin();
        int cx = (b[0] + b[3]) / 2, cz = (b[2] + b[5]) / 2;
        BlockPos best = null;
        // la case debout (sol plein, deux cases libres) la plus proche du centre de la salle
        double far = Double.MAX_VALUE;
        for (int x = b[0]; x <= b[3]; x++) for (int z = b[2]; z <= b[5]; z++) for (int y = b[1] - 2; y <= b[4]; y++) {
            double dist = (x - cx) * (x - cx) + (z - cz) * (z - cz) + Math.abs(y - b[1] - 1) * 0.5;
            if (dist >= far) continue;
            BlockPos q = at(o, x, y, z);
            if (!standable(level, q) || !free(level, q.above())) continue;
            best = q;
            far = dist;
        }
        if (best == null) best = at(o, cx, b[1] + 1, cz);
        com.mmorpg.server.LoadingShield.grant(p);
        p.teleportTo(level, best.getX() + 0.5, best.getY(), best.getZ() + 0.5, java.util.Set.of(), p.getYRot(), p.getXRot(), true);
    }

    private static boolean free(ServerLevel level, BlockPos p) {
        return level.getBlockState(p).getCollisionShape(level, p).isEmpty();
    }

    private static boolean standable(ServerLevel level, BlockPos p) {
        return free(level, p) && !free(level, p.below());
    }

    /** Pose ce que l'outil a de selectionne contre la face cliquee. */
    public static boolean place(ServerPlayer p, BlockPos clicked, Direction face) {
        var slot = setupSlot(p);
        if (slot == null || !QuestEditor.allowed(p)) return false;
        ServerLevel level = (ServerLevel) p.level();
        DungeonType t = InstanceManager.typeOf(slot.pool);
        Tool tool = tool(p, t);
        Data d = get(t);
        BlockPos pos = clicked.relative(face), o = slot.origin();
        int x = pos.getX() - o.getX(), y = pos.getY() - o.getY() + 1, z = pos.getZ() - o.getZ();
        String what;
        if (tool.mode.equals("mobs")) {
            if (!free(level, pos)) return say(p, "Il faut une case libre.", false);
            if (tool.counts.isEmpty()) return say(p, "Choisissez d'abord un monstre (clic droit en l'air).", false);
            Mobs m = new Mobs();
            m.x = x;
            m.y = y;
            m.z = z;
            tool.counts.forEach((k, n) -> {
                for (int i = 0; i < n; i++) m.keys.add(k);
            });
            d.mobs.removeIf(a -> a.x == x && a.y == y && a.z == z);
            d.mobs.add(m);
            what = m.keys.size() == 1 ? "Monstre placé : " + name(m.keys.getFirst()) : "Groupe de " + m.keys.size() + " monstres placé";
        } else {
            if (!level.getBlockState(pos).isAir()) return say(p, "Il faut une case libre.", false);
            Chest c = new Chest();
            c.x = x;
            c.y = y;
            c.z = z;
            c.treasure = tool.mode.equals("treasure");
            c.face = p.getDirection().getOpposite().getName();
            d.chests.removeIf(a -> a.x == x && a.y == y && a.z == z);
            d.removed.removeIf(a -> a[0] == x && a[1] == y && a[2] == z);
            d.chests.add(c);
            placeChest(level, pos, p.getDirection().getOpposite());
            what = c.treasure ? "Coffre au trésor placé" : "Coffre placé";
        }
        if (!save(t)) return say(p, "Enregistrement impossible (voir la console).", false);
        drawMarkers(level, slot);
        return say(p, what + " · enregistré", true);
    }

    /** Gomme : retire le coffre clique, sinon le groupe de monstres le plus proche de la face cliquee. */
    public static boolean erase(ServerPlayer p, BlockPos clicked, Direction face) {
        var slot = setupSlot(p);
        if (slot == null || !QuestEditor.allowed(p)) return false;
        ServerLevel level = (ServerLevel) p.level();
        DungeonType t = InstanceManager.typeOf(slot.pool);
        Data d = get(t);
        BlockPos o = slot.origin();
        int x = clicked.getX() - o.getX(), y = clicked.getY() - o.getY() + 1, z = clicked.getZ() - o.getZ();
        String what;
        if (isChest(level.getBlockState(clicked))) {
            boolean added = d.chests.removeIf(a -> a.x == x && a.y == y && a.z == z);
            if (!added && d.removed.stream().noneMatch(a -> a[0] == x && a[1] == y && a[2] == z)) d.removed.add(new int[]{x, y, z});
            clearChest(level, clicked);
            what = "Coffre retiré";
        } else {
            BlockPos pos = clicked.relative(face);
            double px = pos.getX() - o.getX(), py = pos.getY() - o.getY() + 1, pz = pos.getZ() - o.getZ();
            Mobs best = null;
            double far = 2.5 * 2.5;
            for (Mobs m : d.mobs) {
                double dist = (m.x - px) * (m.x - px) + (m.y - py) * (m.y - py) + (m.z - pz) * (m.z - pz);
                if (dist <= far) {
                    best = m;
                    far = dist;
                }
            }
            if (best == null) return say(p, "Rien à retirer ici.", false);
            d.mobs.remove(best);
            what = "Monstres retirés";
        }
        if (!save(t)) return say(p, "Enregistrement impossible (voir la console).", false);
        drawMarkers(level, slot);
        return say(p, what + " · enregistré", true);
    }

    private static boolean say(ServerPlayer p, String msg, boolean ok) {
        p.sendOverlayMessage(Component.literal(msg).withColor(ok ? 0x90E0A0 : 0xFF8060));
        return ok;
    }

    private static String name(String key) {
        var h = ModEntities.SPAWNABLE.get(key);
        return h == null ? key : h.get().getDescription().getString();
    }

    // ------------------------------------------------------------------ reperes du setup

    /** Un texte flottant par groupe de monstres place. */
    static void drawMarkers(ServerLevel level, InstanceData.Slot slot) {
        AABB area = new AABB(slot.x - InstanceManager.HALF_X, slot.y - 90, slot.z - 32, slot.x + InstanceManager.HALF_X, slot.y + 200, slot.z + InstanceManager.MAX_Z);
        Textes.clear(level, area, TEXT);
        BlockPos o = slot.origin();
        for (Mobs m : get(InstanceManager.typeOf(slot.pool)).mobs) {
            Map<String, Integer> n = new LinkedHashMap<>();
            for (String k : m.keys) n.merge(k, 1, Integer::sum);
            StringBuilder s = new StringBuilder("▼");
            n.forEach((k, v) -> s.append(' ').append(v).append("× ").append(name(k)));
            BlockPos p = at(o, m.x, m.y, m.z);
            if (level.isLoaded(p)) Textes.put(level, TEXT, p.getX() + 0.5, p.getY() + 0.9, p.getZ() + 0.5, s.toString(), 0xFF7060, 0.8F);
        }
    }

    // ------------------------------------------------------------------ gestes

    private static boolean holding(net.minecraft.world.entity.player.Player p) {
        return p.getMainHandItem().is(ModItems.DUNGEON_TOOL.get());
    }

    /** Un clic peut arriver plusieurs fois (deux mains, bouton maintenu) : un geste toutes les 0,3 s. */
    private static boolean fresh(ServerPlayer p) {
        long now = p.level().getGameTime();
        Long last = LAST.get(p.getUUID());
        if (last != null && now >= last && now - last < 6) return false;
        LAST.put(p.getUUID(), now);
        return true;
    }

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void onRightClickBlock(PlayerInteractEvent.RightClickBlock e) {
        if (!holding(e.getEntity())) return;
        e.setCanceled(true);
        e.setCancellationResult(InteractionResult.SUCCESS);
        if (!(e.getEntity() instanceof ServerPlayer p) || e.getHand() != net.minecraft.world.InteractionHand.MAIN_HAND || !fresh(p)) return;
        if (p.isShiftKeyDown()) open(p, false);
        else place(p, e.getPos(), e.getFace() == null ? Direction.UP : e.getFace());
    }

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void onLeftClickBlock(PlayerInteractEvent.LeftClickBlock e) {
        if (!holding(e.getEntity())) return;
        e.setCanceled(true);
        if (e.getEntity() instanceof ServerPlayer p && e.getAction() == PlayerInteractEvent.LeftClickBlock.Action.START && fresh(p)) {
            erase(p, e.getPos(), e.getFace() == null ? Direction.UP : e.getFace());
        }
    }

    // ------------------------------------------------------------------ en jeu

    @SubscribeEvent
    public static void onTick(ServerTickEvent.Post e) {
        MinecraftServer server = e.getServer();
        if (server.getTickCount() % 10 != 0) return;
        ServerLevel level = server.getLevel(InstanceManager.DIM);
        if (level == null || level.players().isEmpty()) return;
        for (InstanceData.Slot s : InstanceData.get(server).slots) {
            if (!s.ready) continue;
            var in = DungeonRun.inside(level, s);
            if (in.isEmpty()) continue;
            if (InstanceManager.isSetupSlot(s)) {
                if (server.getTickCount() % 60 == 0) drawMarkers(level, s);      // reperes redessines a l'arrivee de l'administrateur
            } else {
                wake(level, s, in);
            }
        }
    }

    /** Fait apparaitre les monstres places pres des joueurs de l'exemplaire, une fois par expedition. */
    static int wake(ServerLevel level, InstanceData.Slot s, List<ServerPlayer> in) {
        MinecraftServer server = level.getServer();
        var run = DungeonRun.find(server, s);
        if (run == null || run.done) return 0;
        DungeonType t = InstanceManager.typeOf(s.pool);
        int lvl = t.level + 5 * InstanceManager.difficultyOf(s.pool);
        BlockPos o = s.origin();
        int spawned = 0;
        for (Mobs m : get(t).mobs) {
            String id = m.x + "," + m.y + "," + m.z;
            BlockPos p = at(o, m.x, m.y, m.z);
            if (run.placed.contains(id) || in.stream().noneMatch(q -> Math.hypot(q.getX() - p.getX(), q.getZ() - p.getZ()) < WAKE && Math.abs(q.getY() - p.getY()) < WAKE_Y)) continue;
            run.placed.add(id);
            DungeonRun.get(server).setDirty();
            var rnd = level.getRandom();
            for (int i = 0; i < m.keys.size(); i++) {
                BlockPos q = p;
                if (m.keys.size() > 1) {                                          // un groupe se repartit autour du point, sans entrer dans les murs
                    int r = 1 + m.keys.size() / 6;
                    for (int tries = 0; tries < 8; tries++) {
                        BlockPos c = p.offset(rnd.nextInt(2 * r + 1) - r, 0, rnd.nextInt(2 * r + 1) - r);
                        if (standable(level, c) && free(level, c.above())) {
                            q = c;
                            break;
                        }
                    }
                }
                if (MobSpawner.spawnForCommand(level, m.keys.get(i), q, lvl) != null) {
                    spawned++;
                    level.sendParticles(ParticleTypes.PORTAL, q.getX() + 0.5, q.getY() + 1, q.getZ() + 0.5, 18, 0.3, 0.7, 0.3, 0.4);
                }
            }
        }
        return spawned;
    }
}
