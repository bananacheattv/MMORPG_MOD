package com.mmorpg.dungeon;

import com.mmorpg.MMORPG;
import com.mmorpg.network.Net;
import com.mmorpg.network.S2COpenScreen;
import com.mmorpg.network.SharedLedger;
import com.mmorpg.registry.ModItems;
import com.mmorpg.world.DungeonBuilder;
import com.mojang.brigadier.CommandDispatcher;
import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.level.saveddata.SavedDataType;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.server.ServerStartedEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.jspecify.annotations.Nullable;

import java.util.ArrayList;
import java.util.List;

/**
 * Progression d'une expedition de donjon : chrono et classement de vitesse, coffre bonus si personne n'est mort, reprise apres plantage
 * du serveur et carte des salles decouvertes. L'etat de chaque expedition est enregistre (un exemplaire = une expedition) et efface
 * quand l'exemplaire est remis a neuf. L'avancee elle-meme (herses, antre) appartient aux epreuves : voir {@link TrialManager}.
 */
@EventBusSubscriber(modid = MMORPG.MODID)
public final class DungeonRun extends SavedData {
    /** Delai de grace apres un redemarrage du serveur avant de liberer un exemplaire en cours (en ticks). */
    public static final int CRASH_GRACE_TICKS = 20 * 60 * 20;
    public static final int RANK_SIZE = 10;

    // ------------------------------------------------------------------ etat enregistre

    public static final class Run {
        public final String pool;
        public final int index;
        public String owner;
        public long start;
        public int deaths;
        /** Bits : salles decouvertes (dans l'ordre du plan). */
        public int seen;
        public boolean done;
        public boolean hasBonus;
        public long bonusPos;
        public List<String> party = new ArrayList<>();
        /** Placements de monstres deja apparus pendant cette expedition. */
        public List<String> placed = new ArrayList<>();

        Run(String pool, int index, String owner, long start) {
            this.pool = pool;
            this.index = index;
            this.owner = owner;
            this.start = start;
        }

        static final Codec<Run> CODEC = RecordCodecBuilder.create(i -> i.group(
                Codec.STRING.fieldOf("pool").forGetter(r -> r.pool),
                Codec.INT.fieldOf("index").forGetter(r -> r.index),
                Codec.STRING.fieldOf("owner").forGetter(r -> r.owner),
                Codec.LONG.fieldOf("start").forGetter(r -> r.start),
                Codec.INT.optionalFieldOf("deaths", 0).forGetter(r -> r.deaths),
                Codec.INT.optionalFieldOf("seen", 0).forGetter(r -> r.seen),
                Codec.BOOL.optionalFieldOf("done", false).forGetter(r -> r.done),
                Codec.BOOL.optionalFieldOf("hasBonus", false).forGetter(r -> r.hasBonus),
                Codec.LONG.optionalFieldOf("bonusPos", 0L).forGetter(r -> r.bonusPos),
                Codec.STRING.listOf().optionalFieldOf("party", List.of()).forGetter(r -> r.party),
                Codec.STRING.listOf().optionalFieldOf("placed", List.of()).forGetter(r -> r.placed)
        ).apply(i, (pool, index, owner, start, deaths, seen, done, bonus, bonusPos, party, placed) -> {
            Run r = new Run(pool, index, owner, start);
            r.deaths = deaths; r.seen = seen; r.done = done; r.hasBonus = bonus; r.bonusPos = bonusPos;
            r.party = new ArrayList<>(party);
            r.placed = new ArrayList<>(placed);
            return r;
        }));
    }

    private static final Codec<DungeonRun> CODEC = RecordCodecBuilder.create(i -> i.group(
            Run.CODEC.listOf().optionalFieldOf("runs", List.of()).forGetter(d -> d.runs)
    ).apply(i, DungeonRun::new));
    public static final SavedDataType<DungeonRun> TYPE = new SavedDataType<>(MMORPG.id("dungeon_runs"), DungeonRun::new, CODEC);

    final List<Run> runs;

    public DungeonRun() {
        this.runs = new ArrayList<>();
    }

    private DungeonRun(List<Run> runs) {
        this.runs = new ArrayList<>(runs);
    }

    public static DungeonRun get(MinecraftServer server) {
        return server.overworld().getDataStorage().computeIfAbsent(TYPE);
    }

    public static @Nullable Run find(MinecraftServer server, InstanceData.Slot s) {
        for (Run r : get(server).runs) if (r.pool.equals(s.pool) && r.index == s.index) return r;
        return null;
    }

    private static long now(MinecraftServer server) {
        return server.overworld().getGameTime();
    }

    // ------------------------------------------------------------------ entree, reprise

    /** Un joueur arrive dans l'exemplaire : le chrono demarre a la premiere arrivee, les suivantes reprennent la meme expedition. */
    public static void enter(ServerPlayer p, InstanceData.Slot slot) {
        MinecraftServer server = p.level().getServer();
        DungeonRun data = get(server);
        Run r = find(server, slot);
        boolean fresh = r == null || r.done || !r.owner.equals(slot.owner);
        if (fresh) {
            data.runs.removeIf(x -> x.pool.equals(slot.pool) && x.index == slot.index);
            r = new Run(slot.pool, slot.index, slot.owner, now(server));
            data.runs.add(r);
        }
        String name = p.getName().getString();
        if (!r.party.contains(name)) r.party.add(name);
        data.setDirty();
        p.sendSystemMessage(Component.literal(fresh ? "⏱ Le chrono de l'expédition démarre. Carte du donjon : /donjon carte"
                : "⏱ Expédition reprise (" + time(now(server) - r.start) + "). Carte : /donjon carte").withColor(0x9CD8FF));
    }

    /** Reconnexion dans un exemplaire encore reserve (apres un plantage par exemple) : la progression continue. */
    public static void rejoin(ServerPlayer p, InstanceData.Slot slot) {
        MinecraftServer server = p.level().getServer();
        Run r = find(server, slot);
        if (r == null || r.done) return;
        String name = p.getName().getString();
        if (!r.party.contains(name)) { r.party.add(name); get(server).setDirty(); }
        p.sendSystemMessage(Component.literal("↺ Reconnexion : votre expédition continue (" + time(now(server) - r.start) + ", " + r.deaths + " mort"
                + (r.deaths > 1 ? "s" : "") + "). Carte : /donjon carte").withColor(0x9CD8FF));
    }

    /** Au demarrage : un exemplaire en cours n'est libere qu'apres un long delai de grace, les autres comme d'habitude. */
    @SubscribeEvent
    public static void onServerStarted(ServerStartedEvent e) {
        MinecraftServer server = e.getServer();
        DungeonRun data = get(server);
        long tick = server.getTickCount();
        for (InstanceData.Slot s : InstanceData.get(server).slots) {
            if (s.owner.isEmpty()) continue;
            Run r = find(server, s);
            boolean live = r != null && !r.done && r.owner.equals(s.owner);
            s.lastBusy = live ? tick + CRASH_GRACE_TICKS - InstanceManager.RELEASE_TICKS : tick;
        }
        InstanceData.get(server).dirty();
        data.setDirty();
    }

    /** L'exemplaire est remis a neuf : on oublie l'expedition et on retire le coffre bonus. */
    static void cleanup(MinecraftServer server, InstanceData.Slot s) {
        DungeonRun data = get(server);
        Run r = find(server, s);
        if (r == null) return;
        if (r.hasBonus) {
            ServerLevel level = server.getLevel(InstanceManager.DIM);
            if (level != null) {
                BlockPos at = BlockPos.of(r.bonusPos);
                if (level.getBlockState(at).is(com.mmorpg.registry.ModBlocks.DUNGEON_CHEST.get())) level.setBlock(at, Blocks.AIR.defaultBlockState(), 3);
            }
        }
        data.runs.remove(r);
        data.setDirty();
    }

    // ------------------------------------------------------------------ joueurs presents, mort, tick

    static List<ServerPlayer> inside(ServerLevel level, InstanceData.Slot s) {
        List<ServerPlayer> out = new ArrayList<>();
        for (ServerPlayer p : level.players()) {
            if (!p.isSpectator() && s.contains(p.getX(), p.getZ())) out.add(p);
        }
        return out;
    }

    @SubscribeEvent
    public static void onDeath(LivingDeathEvent e) {
        if (!(e.getEntity() instanceof ServerPlayer p) || !(p.level() instanceof ServerLevel level) || !level.dimension().equals(InstanceManager.DIM)) return;
        var slot = InstanceManager.slotAt(level.getServer(), level, p.getX(), p.getZ());
        if (slot == null) return;
        Run r = find(level.getServer(), slot);
        if (r == null || r.done) return;
        r.deaths++;
        get(level.getServer()).setDirty();
        for (ServerPlayer q : inside(level, slot)) q.sendSystemMessage(Component.literal("☠ " + p.getName().getString() + " est tombé : le coffre bonus sans mort est perdu.").withColor(0xFF7070));
    }

    /** Salle du plan ou se trouve ce point du monde, ou -1. */
    public static int roomAt(InstanceData.Slot s, net.minecraft.world.phys.Vec3 at) {
        return Blueprint.of(InstanceManager.typeOf(s.pool)).roomAt(at.x - s.x, at.y - s.y + 1, at.z - s.z);
    }

    @SubscribeEvent
    public static void onTick(ServerTickEvent.Post e) {
        MinecraftServer server = e.getServer();
        if (server.getTickCount() % 10 != 0) return;
        ServerLevel level = server.getLevel(InstanceManager.DIM);
        if (level == null || level.players().isEmpty()) return;
        DungeonRun data = get(server);
        for (InstanceData.Slot s : InstanceData.get(server).slots) {
            if (s.owner.isEmpty() || !s.ready || InstanceManager.isSetup(s.pool)) continue;
            Run r = find(server, s);
            if (r == null || r.done) continue;
            for (ServerPlayer p : inside(level, s)) {
                int room = roomAt(s, p.position());
                if (room < 0 || room > 30 || (r.seen >> room & 1) == 1) continue;
                r.seen |= 1 << room;
                data.setDirty();
                p.sendOverlayMessage(Component.literal(Blueprint.of(InstanceManager.typeOf(s.pool)).meta.rooms.get(room).n).withColor(0x9CD8FF));
            }
        }
    }

    /** Prochain but d'une expedition : l'epreuve la plus proche a reussir, sinon l'antre du boss. */
    public record Step(String label, net.minecraft.world.phys.Vec3 pos) {
    }

    public static Step nextStep(ServerLevel level, InstanceData.Slot slot, net.minecraft.world.phys.Vec3 from) {
        TrialData.Trial best = null;
        double far = Double.MAX_VALUE;
        for (var t : TrialData.get(level.getServer()).inGroup(InstanceManager.group(slot.pool, slot))) {
            if (t.done() || t.kind().equals(TrialData.AMBUSH)) continue;
            double d = from.distanceToSqr(t.pos().get(0), t.pos().get(1), t.pos().get(2));
            if (d < far) { far = d; best = t; }
        }
        if (best != null) return new Step("Épreuve : " + best.title(), new net.minecraft.world.phys.Vec3(best.pos().get(0) + 0.5, best.pos().get(1) + 1, best.pos().get(2) + 0.5));
        BlockPos altar = Blueprint.at(slot.origin(), Blueprint.of(InstanceManager.typeOf(slot.pool)).meta.altar);
        return new Step("Rejoindre l'antre du boss", net.minecraft.world.phys.Vec3.atCenterOf(altar));
    }

    // ------------------------------------------------------------------ victoire : chrono, classement, coffre bonus

    public static final class Entry {
        public String party = "";
        public long ticks;
        public int deaths;
        public int size;
        public long at;
    }

    public static final class Ranking {
        public java.util.Map<String, List<Entry>> best = new java.util.HashMap<>();
    }

    public static String time(long ticks) {
        long sec = Math.max(0, ticks / 20);
        return (sec / 60) + ":" + (sec % 60 < 10 ? "0" : "") + (sec % 60);
    }

    public static String poolLabel(String pool) {
        int d = InstanceManager.difficultyOf(pool);
        return InstanceManager.typeOf(pool).label + (d == 1 ? " (héroïque)" : d >= 2 ? " (mythique)" : "");
    }

    public static List<Entry> ranking(MinecraftServer server, String pool) {
        return SharedLedger.read(server, "donjon-vitesse", Ranking.class, Ranking::new,
                s -> new ArrayList<>(s.best.getOrDefault(pool, List.of())));
    }

    /** Le boss d'un antre vient de tomber : le chrono s'arrete, le temps entre au classement, le coffre bonus apparait si personne n'est mort. */
    public static void victory(ServerLevel level, BlockPos bossPos) {
        MinecraftServer server = level.getServer();
        var slot = InstanceManager.slotAt(server, level, bossPos.getX(), bossPos.getZ());
        if (slot == null || InstanceManager.isSetup(slot.pool)) return;
        Run r = find(server, slot);
        if (r == null || r.done) return;
        r.done = true;
        long ticks = now(server) - r.start;
        List<ServerPlayer> in = inside(level, slot);
        List<String> names = new ArrayList<>();
        for (ServerPlayer p : in) names.add(p.getName().getString());
        if (names.isEmpty()) names.addAll(r.party);
        Entry entry = new Entry();
        entry.party = String.join(", ", names);
        entry.ticks = ticks;
        entry.deaths = r.deaths;
        entry.size = Math.max(1, names.size());
        entry.at = System.currentTimeMillis();
        int rank;
        try {
            rank = SharedLedger.access(server, "donjon-vitesse", Ranking.class, Ranking::new, s -> {
                List<Entry> list = s.best.computeIfAbsent(slot.pool, k -> new ArrayList<>());
                list.add(entry);
                list.sort(java.util.Comparator.comparingLong(x -> x.ticks));
                while (list.size() > RANK_SIZE) list.remove(list.size() - 1);
                return list.indexOf(entry) + 1;
            });
        } catch (RuntimeException ex) {
            MMORPG.LOGGER.warn("[MMORPG] Classement de vitesse indisponible : {}", ex.toString());
            rank = 0;
        }
        String line = "⏱ " + poolLabel(slot.pool) + " vaincu en " + time(ticks) + (rank > 0 ? " — classement de vitesse : n°" + rank : "");
        for (ServerPlayer p : in) p.sendSystemMessage(Component.literal(line).withColor(0x9CD8FF));
        if (rank == 1) {
            for (ServerPlayer p : server.getPlayerList().getPlayers()) {
                p.sendSystemMessage(Component.literal("🏆 Record de vitesse : " + entry.party + " — " + poolLabel(slot.pool) + " en " + time(ticks) + " !").withColor(0xFFD060));
            }
        }
        if (r.deaths == 0) spawnBonus(level, slot, r, bossPos, in);
        else for (ServerPlayer p : in) p.sendSystemMessage(Component.literal("Coffre bonus : il fallait terminer sans aucune mort (" + r.deaths + ").").withColor(0xB9ABCF));
        get(server).setDirty();
    }

    private static void spawnBonus(ServerLevel level, InstanceData.Slot slot, Run r, BlockPos bossPos, List<ServerPlayer> in) {
        BlockPos at = bossPos;
        int[][] around = {{2, 0}, {-2, 0}, {0, 2}, {0, -2}, {3, 3}, {-3, -3}};
        for (int[] d : around) {
            BlockPos c = bossPos.offset(d[0], 0, d[1]);
            if (level.isEmptyBlock(c) && !level.isEmptyBlock(c.below())) { at = c; break; }
        }
        var type = InstanceManager.typeOf(slot.pool);
        var rnd = level.getRandom();
        List<ItemStack> loot = new ArrayList<>(DungeonLoot.treasure(type, rnd, 1));
        loot.add(new ItemStack(ModItems.PIECE_OR.get(), 20 + type.level / 2 + rnd.nextInt(20)));
        if (loot.size() > 27) loot = new ArrayList<>(loot.subList(0, 27));
        DungeonBuilder.chest(level, at, loot, rnd);
        r.hasBonus = true;
        r.bonusPos = at.asLong();
        level.sendParticles(ParticleTypes.TOTEM_OF_UNDYING, at.getX() + 0.5, at.getY() + 1, at.getZ() + 0.5, 40, 0.6, 0.8, 0.6, 0.3);
        level.playSound(null, at, SoundEvents.PLAYER_LEVELUP, SoundSource.PLAYERS, 1.2F, 1.0F);
        for (ServerPlayer p : in) p.sendSystemMessage(Component.literal("✦ Aucun mort : un coffre bonus est apparu près du boss !").withColor(0xFFE080));
    }

    // ------------------------------------------------------------------ carte et commandes

    public static void sendMap(ServerPlayer p) {
        if (!(p.level() instanceof ServerLevel level) || !level.dimension().equals(InstanceManager.DIM)) {
            p.sendSystemMessage(Component.literal("La carte n'est disponible qu'à l'intérieur d'un donjon.").withColor(0xFF8060));
            return;
        }
        MinecraftServer server = level.getServer();
        var slot = InstanceManager.slotAt(server, level, p.getX(), p.getZ());
        Run r = slot == null ? null : find(server, slot);
        if (r == null) {
            p.sendSystemMessage(Component.literal("Aucune expédition en cours ici.").withColor(0xFF8060));
            return;
        }
        CompoundTag t = new CompoundTag();
        t.putString("title", poolLabel(slot.pool));
        t.putInt("seen", r.seen);
        t.putInt("deaths", r.deaths);
        t.putInt("secs", (int) ((r.done ? 0 : now(server) - r.start) / 20));
        t.putBoolean("done", r.done);
        var bp = Blueprint.of(InstanceManager.typeOf(slot.pool));
        t.putInt("at", roomAt(slot, p.position()));
        t.putIntArray("pos", new int[]{(int) Math.floor(p.getX()) - slot.x, (int) Math.floor(p.getY()) - slot.y + 1, (int) Math.floor(p.getZ()) - slot.z, Math.round(p.getYRot())});
        var rooms = new net.minecraft.nbt.ListTag();
        for (var room : bp.meta.rooms) {
            CompoundTag q = new CompoundTag();
            q.putString("n", room.n);
            q.putString("k", room.k);
            q.putIntArray("b", room.b);
            rooms.add(q);
        }
        t.put("rooms", rooms);
        var trials = new net.minecraft.nbt.ListTag();
        for (var x : TrialData.get(server).inGroup(InstanceManager.group(slot.pool, slot))) {
            if (x.kind().equals(TrialData.AMBUSH)) continue;
            CompoundTag q = new CompoundTag();
            q.putString("t", x.title());
            q.putBoolean("done", x.done());
            q.putIntArray("p", new int[]{x.pos().get(0) - slot.x, x.pos().get(1) - slot.y + 1, x.pos().get(2) - slot.z});
            trials.add(q);
        }
        t.put("trials", trials);
        Net.toPlayer(p, new S2COpenScreen(S2COpenScreen.DUNGEON_MAP, t));
    }

    public static void register(CommandDispatcher<CommandSourceStack> d) {
        d.register(Commands.literal("donjon")
                .then(Commands.literal("carte").executes(c -> { sendMap(c.getSource().getPlayerOrException()); return 1; }))
                .then(Commands.literal("classement").executes(c -> { ranking(c.getSource().getPlayerOrException()); return 1; })));
    }

    private static void ranking(ServerPlayer p) {
        MinecraftServer server = p.level().getServer();
        String only = null;
        if (p.level() instanceof ServerLevel level && level.dimension().equals(InstanceManager.DIM)) {
            var slot = InstanceManager.slotAt(server, level, p.getX(), p.getZ());
            if (slot != null) only = slot.pool;
        }
        p.sendSystemMessage(Component.literal("⏱ Classement de vitesse des donjons").withColor(0xFFD060));
        boolean any = false;
        for (var type : DungeonBuilder.DungeonType.values()) {
            for (int diff = 0; diff < 3; diff++) {
                String pool = InstanceManager.pool(type, diff);
                if (only != null && !only.equals(pool)) continue;
                List<Entry> list = ranking(server, pool);
                if (list.isEmpty()) continue;
                any = true;
                p.sendSystemMessage(Component.literal(poolLabel(pool)).withColor(0x9CD8FF));
                for (int i = 0; i < Math.min(list.size(), only == null ? 3 : RANK_SIZE); i++) {
                    Entry en = list.get(i);
                    p.sendSystemMessage(Component.literal(" " + (i + 1) + ". " + time(en.ticks) + " — " + en.party + (en.deaths == 0 ? " ✦ sans mort" : "")).withColor(0xEDE8F5));
                }
            }
        }
        if (!any) p.sendSystemMessage(Component.literal("Aucun temps enregistré pour l'instant.").withColor(0xB9ABCF));
    }
}
