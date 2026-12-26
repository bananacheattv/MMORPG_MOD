package com.mmorpg.dungeon;

import com.mmorpg.MMORPG;
import com.mmorpg.dungeon.InstanceData.Slot;
import com.mmorpg.network.Net;
import com.mmorpg.network.Payloads;
import com.mmorpg.server.PartyManager;
import com.mmorpg.server.RpgPlayers;
import com.mmorpg.world.DungeonBuilder;
import com.mmorpg.world.DungeonBuilder.DungeonType;
import com.mmorpg.world.WaypointData;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Relative;
import net.minecraft.world.level.Level;
import org.jspecify.annotations.Nullable;

import java.util.List;
import java.util.Set;
import java.util.UUID;

/**
 * Donjons instancies : un exemplaire par joueur seul ou par groupe, dans la dimension des donjons. Les points de passage de type
 * « donjon » du reseau de teleportation ne menent plus a un lieu fixe : ils reservent (ou construisent) un exemplaire libre et y
 * envoient le joueur et les membres de son groupe proches. Un exemplaire se libere quand plus personne n'y est depuis trois minutes,
 * et il est remis a zero (herses, epreuves) au moment ou un autre groupe le reserve.
 */
@net.neoforged.fml.common.EventBusSubscriber(modid = MMORPG.MODID)
public final class InstanceManager {
    public static final ResourceKey<Level> DIM = ResourceKey.create(Registries.DIMENSION, MMORPG.id("donjons"));
    /** Nombre maximal d'exemplaires construits pour un meme donjon et une meme difficulte. */
    public static final int MAX_PER_POOL = 40;
    public static final int RELEASE_TICKS = 20 * 60 * 3;
    /** Les exemplaires sont alignes en x (un par reservation) et les types/difficultes empiles en z ; en deca de Z_BASE : les anciens donjons, oublies. */
    static final int Z_BASE = 60000;
    static final int Z_STEP = 600;
    private static final int X_STEP = 240;
    /** Emprise reservee a un exemplaire autour de son origine : demi-largeur en x, profondeur en z (32 blocs avant l'origine). */
    static final int HALF_X = 112, MAX_Z = 280;
    private static final DungeonType[] TYPES = DungeonType.values();

    private InstanceManager() {
    }

    public static String pool(DungeonType t, int difficulty) {
        return t.id + ":" + difficulty;
    }

    public static DungeonType typeOf(String pool) {
        return DungeonType.byId(pool.substring(0, pool.indexOf(':')));
    }

    public static int difficultyOf(String pool) {
        return Integer.parseInt(pool.substring(pool.indexOf(':') + 1));
    }
    /** Difficulte 3 = donjon de setup (reserve aux administrateurs, voir {@link DungeonSetup}). */
    public static final int SETUP = 3;
    static final String SETUP_OWNER = "setup";
    public static boolean isSetup(String pool) { return validPool(pool) && difficultyOf(pool) == SETUP; }
    static boolean isSetupSlot(Slot s) { return isSetup(s.pool); }
    /** Exemplaires dont le modele a change alors qu'ils etaient occupes : reconstruits a leur prochaine reservation. */
    static final java.util.Set<String> STALE = new java.util.HashSet<>();
    private static StyledDungeon.Job job(ServerLevel level, Slot s) {
        BlockPos at = s.origin();
        s.geom = Blueprint.of(typeOf(s.pool)).stamp;
        return isSetupSlot(s) ? StyledDungeon.prepareSetup(level, at, typeOf(s.pool)) : StyledDungeon.prepare(level, at, typeOf(s.pool), difficultyOf(s.pool));
    }
    public static boolean validPool(String pool) {
        try { return pool != null && typeOf(pool) != null && difficultyOf(pool) >= 0 && difficultyOf(pool) <= SETUP; }
        catch (RuntimeException e) { return false; }
    }
    public static boolean containsPlayer(ServerPlayer player) {
        return slotAt(player.level().getServer(),player.level(),player.getX(),player.getZ())!=null;
    }
    public static int capacity() {
        return com.mmorpg.network.NetworkConfig.current.enabled ? Math.clamp(com.mmorpg.network.NetworkConfig.current.dungeonMaxInstancesPerPool, 1, MAX_PER_POOL) : MAX_PER_POOL;
    }

    /** Cle du proprietaire d'une reservation : le chef de groupe, ou le joueur seul. */
    public static String ownerKey(ServerPlayer p) {
        var party = PartyManager.partyOf(p);
        return (party != null ? party.leader : p.getUUID()).toString();
    }

    // ================================================================== portes

    /** Cree la porte d'un donjon (point de passage visible dans tous les teleporteurs, sans structure en dur). */
    public static WaypointData.Waypoint createGate(ServerLevel level, BlockPos pos, DungeonType t, int difficulty, @Nullable ServerPlayer admin) {
        String suffix = difficulty == 1 ? " (héroïque)" : difficulty >= 2 ? " (mythique)" : "";
        WaypointData data = WaypointData.get(level.getServer());
        WaypointData.Waypoint w = data.create(level.dimension(), pos, t.label + suffix, WaypointData.DUNGEON, t.level + 5 * difficulty, new UUID(0, 0));
        InstanceData.get(level.getServer()).putGate(w.id, pool(t, difficulty));
        if (admin != null) RpgPlayers.get(admin).waypoints.add(w.id);
        return w;
    }

    public static boolean isGate(MinecraftServer server, UUID waypoint) {
        return InstanceData.get(server).gate(waypoint) != null;
    }

    // ================================================================== entree

    /** Envoie le joueur (et les membres de son groupe proches) dans leur exemplaire du donjon d'une porte. @return vrai si l'entree a commence */
    public static boolean enter(ServerPlayer player, UUID gateId) {
        String pool = InstanceData.get(player.level().getServer()).gate(gateId);
        return pool != null && enterPool(player, pool);
    }

    private static final class Build {
        final Slot slot;
        final StyledDungeon.Job job;
        int next;
        long worstNanos;

        Build(Slot slot, StyledDungeon.Job job) {
            this.slot = slot;
            this.job = job;
        }

        int percent() {
            return job.size() == 0 ? 100 : next * 100 / job.size();
        }
    }

    private record Transition(UUID player, Slot slot, long teleportAt, String title, String lore, int color) {
    }

    /** D'ou chaque joueur est entre dans un donjon : on l'y ramene a la victoire. */
    private record Return(ResourceKey<Level> dim, double x, double y, double z, float yaw) {
    }

    private static final java.util.Map<UUID, Return> RETURNS = new java.util.HashMap<>();
    private static final java.util.Map<String, Build> BUILDS = new java.util.LinkedHashMap<>();
    private static final List<Transition> TRANSITIONS = new java.util.ArrayList<>();
    /** Duree minimale de l'ecran de chargement (ticks) : meme un exemplaire deja pret laisse le temps de lire. */
    private static final int MIN_LOADING_TICKS = 70;

    private static String slotKey(Slot s) {
        return s.pool + "#" + s.index;
    }

    /**
     * Reserve l'exemplaire du joueur (son groupe) et l'y envoie derriere un ecran de chargement ; l'exemplaire est construit par
     * etapes s'il n'existe pas encore. @return vrai si le chargement a commence
     */
    public static boolean enterPool(ServerPlayer player, String pool) {
        if(!com.mmorpg.server.FeatureFlags.allow(player,"donjons"))return false;
        if (!validPool(pool) || isSetup(pool)) return false;
        if (!com.mmorpg.server.PortalAccess.consume(player,"donjon")) return false;
        if (com.mmorpg.network.GroupTravel.begin(player,"donjon",pool)) return true;
        if (com.mmorpg.network.DungeonTravel.enterRemote(player, pool)) return true;
        return enterLocal(player, pool, !com.mmorpg.network.GroupTravel.individual());
    }
    /** Each proxy arrival joins the same owner reservation without teleporting teammates already inside. */
    public static boolean enterArriving(ServerPlayer player, String pool) {
        if (!com.mmorpg.network.NetworkConfig.hosts(com.mmorpg.network.NetworkConfig.Role.DUNGEONS) || !validPool(pool)) return false;
        return enterLocal(player, pool, false);
    }
    static boolean enterLocal(ServerPlayer player, String pool, boolean groupEntry) {
        boolean setup = isSetup(pool);
        if (setup && !com.mmorpg.server.QuestEditor.allowed(player)) return false;
        if (!setup && RpgPlayers.get(player).level < com.mmorpg.dungeon.DungeonMaster.requiredLevel(typeOf(pool), difficultyOf(pool))) return false;
        MinecraftServer server = player.level().getServer();
        ServerLevel dim = server.getLevel(DIM);
        if (dim == null) return false;
        Slot slot = reserve(server, pool, setup ? SETUP_OWNER : ownerKey(player));
        if (slot == null) {
            player.sendOverlayMessage(Component.literal("Tous les exemplaires de ce donjon sont occupés : réessayez dans un instant.").withColor(0xFF6050));
            return false;
        }
        DungeonType t = typeOf(pool);
        String title = t.label + (setup ? " (setup admin)" : difficultyOf(pool) == 1 ? " (héroïque)" : difficultyOf(pool) >= 2 ? " (mythique)" : "");
        String lore = t.lore + " · " + DungeonVariants.description(slot.variantSeed);
        int color = t.color;
        long at = server.overworld().getGameTime() + MIN_LOADING_TICKS;
        for (ServerPlayer m : groupEntry && !setup ? PartyManager.onlineMembers(player) : java.util.List.of(player)) {
            if (!setup && RpgPlayers.get(m).level < com.mmorpg.dungeon.DungeonMaster.requiredLevel(typeOf(pool), difficultyOf(pool))) continue;
            if (!m.level().dimension().equals(DIM)) {
                var front = com.mmorpg.server.PortalOrigin.local(m);                    // devant le portail franchi, sinon position actuelle
                var frontDim = front == null ? null : net.minecraft.resources.ResourceKey.create(net.minecraft.core.registries.Registries.DIMENSION, net.minecraft.resources.Identifier.parse(front.dimension()));
                if (front != null && frontDim.equals(m.level().dimension())) RETURNS.put(m.getUUID(), new Return(frontDim, front.x(), front.y(), front.z(), front.yaw()));
                else RETURNS.put(m.getUUID(), new Return(m.level().dimension(), m.getX(), m.getY(), m.getZ(), m.getYRot()));
            }
            com.mmorpg.server.AdventureSummary.begin(m,"donjon");
            BossReveal.hold(m, MIN_LOADING_TICKS + 400);
            TRANSITIONS.removeIf(x -> x.player().equals(m.getUUID()));
            TRANSITIONS.add(new Transition(m.getUUID(), slot, at, title, lore, color));
            Net.toPlayer(m, new Payloads.Loading(Payloads.Loading.START, title, lore, color, slot.ready ? 100 : 0));
        }
        if (!slot.ready && !BUILDS.containsKey(slotKey(slot))) {
            ServerLevel level = server.getLevel(DIM);
            BUILDS.put(slotKey(slot), new Build(slot, job(level, slot)));
        }
        return true;
    }

    @net.neoforged.bus.api.SubscribeEvent
    public static void onServerTick(net.neoforged.neoforge.event.tick.ServerTickEvent.Post event) {
        if (!com.mmorpg.network.NetworkConfig.hosts(com.mmorpg.network.NetworkConfig.Role.DUNGEONS)) return;
        MinecraftServer server = event.getServer();
        if (BUILDS.isEmpty() && TRANSITIONS.isEmpty()) return;
        long now = server.overworld().getGameTime();
        long deadline = System.nanoTime() + Math.clamp(com.mmorpg.network.NetworkConfig.current.dungeonBuildBudgetMs, 1, 25) * 1_000_000L;
        // autant d'etapes que le budget du tick le permet, a tour de role entre les groupes : le serveur ne se fige jamais
        while (!BUILDS.isEmpty() && System.nanoTime() < deadline) {
            String key = BUILDS.keySet().iterator().next();
            Build b = BUILDS.get(key);
            long t0 = System.nanoTime();
            try {
                b.job.run(b.next++);
            } catch (RuntimeException e) {
                MMORPG.LOGGER.error("[MMORPG] Construction d'un exemplaire de donjon interrompue", e);
                b.slot.ready = false; DungeonVariants.finish(server,b.slot.pool,b.slot.owner);b.slot.owner = "";
                BUILDS.remove(key); InstanceData.get(server).dirty();
                TRANSITIONS.removeIf(transition -> {
                    if (transition.slot() != b.slot) return false;
                    ServerPlayer p = server.getPlayerList().getPlayer(transition.player());
                    if (p != null) {
                        BossReveal.release(p);
                        Net.toPlayer(p, new Payloads.Loading(Payloads.Loading.END, transition.title(), transition.lore(), transition.color(), 0));
                        p.sendSystemMessage(Component.literal("Construction du donjon impossible. Retour à l'entrée ; réessayez plus tard.").withColor(0xFF6060));
                        com.mmorpg.network.DungeonTravel.returnToSource(p);
                    }
                    return true;
                });
                continue;
            }
            b.worstNanos = Math.max(b.worstNanos, System.nanoTime() - t0);
            if (b.next >= b.job.size()) {
                b.slot.ready = true;
                InstanceData.get(server).dirty();
                MMORPG.LOGGER.info("[MMORPG] Donjon {} : exemplaire {} construit en {} etapes, la plus longue a pris {} ms", b.slot.pool, b.slot.index, b.job.size(), b.worstNanos / 1_000_000);
                BUILDS.remove(key);
            } else {
                // Rotate jobs so a slow stage cannot starve another group's construction.
                BUILDS.remove(key); BUILDS.put(key, b);
            }
        }
        var tr = TRANSITIONS.iterator();
        while (tr.hasNext()) {
            Transition x = tr.next();
            ServerPlayer p = server.getPlayerList().getPlayer(x.player());
            if (p == null) {
                tr.remove();
                continue;
            }
            Build b = BUILDS.get(slotKey(x.slot()));
            BossReveal.hold(p, 40);
            if (!x.slot().ready) {
                if (now % 4 == 0) Net.toPlayer(p, new Payloads.Loading(Payloads.Loading.PROGRESS, x.title(), x.lore(), x.color(), b == null ? 0 : b.percent()));
            } else if (now >= x.teleportAt()) {
                Net.toPlayer(p, new Payloads.Loading(Payloads.Loading.PROGRESS, x.title(), x.lore(), x.color(), 100));
                BossReveal.release(p);
                teleportIn(p, x.slot());
                Net.toPlayer(p, new Payloads.Loading(Payloads.Loading.END, x.title(), x.lore(), x.color(), 100));
                tr.remove();
            } else if (now % 4 == 0) {
                Net.toPlayer(p, new Payloads.Loading(Payloads.Loading.PROGRESS, x.title(), x.lore(), x.color(), 100));
            }
        }
    }

    /** Exemplaire du proprietaire, sinon un exemplaire libre (remis a zero), sinon un nouveau (marque « en construction »). */
    static @Nullable Slot reserve(MinecraftServer server, String pool, String owner) {
        if (!com.mmorpg.network.NetworkConfig.hosts(com.mmorpg.network.NetworkConfig.Role.DUNGEONS) || !validPool(pool)) return null;
        InstanceData data = InstanceData.get(server);
        List<Slot> slots = data.slotsOf(pool);
        for (Slot s : slots) {
            if (s.owner.equals(owner)) {
                if(s.variantSeed==0)s.variantSeed=DungeonVariants.preview(server,pool,owner);
                s.lastBusy = server.getTickCount();
                data.dirty();
                return s;
            }
        }
        for (Slot s : slots) {
            if (s.owner.isEmpty()) {
                s.owner = owner;
                s.variantSeed= DungeonVariants.preview(server,pool,owner);
                s.lastBusy = server.getTickCount();
                data.dirty();
                if (s.ready) resetSlot(server, s);                              // remis a neuf derriere l'ecran de chargement
                return s;
            }
        }
        if (slots.size() >= capacity()) return null;
        DungeonType t = typeOf(pool);
        int poolIndex = 0;
        for (int i = 0; i < TYPES.length; i++) {
            if (TYPES[i] == t) poolIndex = difficultyOf(pool) == SETUP ? TYPES.length * 3 + i : i * 3 + difficultyOf(pool);
        }
        Slot s = new Slot(pool, slots.size(), 200 + slots.size() * X_STEP, 101, Z_BASE + poolIndex * Z_STEP, owner, server.getTickCount(), false);
        s.variantSeed= DungeonVariants.preview(server,pool,owner);
        data.slots.add(s);
        data.dirty();
        return s;
    }

    /** Le groupe du joueur a-t-il deja un exemplaire de ce donjon (pour afficher « Reprendre ») ? */
    public static boolean hasInstance(MinecraftServer server, String pool, String owner) {
        if (!com.mmorpg.network.NetworkConfig.hosts(com.mmorpg.network.NetworkConfig.Role.DUNGEONS)) return false;
        for (Slot s : InstanceData.get(server).slotsOf(pool)) {
            if (s.owner.equals(owner)) return true;
        }
        return false;
    }

    /** Joueurs morts dans une expedition en cours : ils reapparaissent au depart du donjon, sans reinitialiser l'instance. */
    private static final java.util.Map<UUID, int[]> DIED_INSIDE = new java.util.concurrent.ConcurrentHashMap<>();

    /** A la mort : memorise l'exemplaire si le joueur est dans une expedition en cours. */
    public static boolean noteDeath(ServerPlayer p) {
        return noteDeathAt(p.getUUID(), p.level(), p.getX(), p.getZ());
    }

    static boolean noteDeathAt(UUID id, net.minecraft.world.level.Level where, double x, double z) {
        DIED_INSIDE.remove(id);
        if (!(where instanceof ServerLevel level) || !level.dimension().equals(DIM)) return false;
        Slot s = slotAt(level.getServer(), level, x, z);
        if (s == null || s.owner.isEmpty() || isSetupSlot(s)) return false;
        DungeonRun.Run r = DungeonRun.find(level.getServer(), s);
        if (r == null || r.done) return false;
        DIED_INSIDE.put(id, new int[]{s.x, s.z});
        return true;
    }

    /** Au respawn : retour au depart du donjon (progression conservee). false = repli habituel. */
    public static boolean respawnInside(ServerPlayer p) {
        return respawnInside(p, DIED_INSIDE.remove(p.getUUID()));
    }

    static boolean respawnInside(ServerPlayer p, int[] k) {
        if (k == null) return false;
        MinecraftServer server = p.level().getServer();
        ServerLevel level = server.getLevel(DIM);
        if (level == null) return false;
        for (Slot s : InstanceData.get(server).slots) {
            if (s.x != k[0] || s.z != k[1] || s.owner.isEmpty()) continue;
            p.stopRiding();
            com.mmorpg.server.LoadingShield.grant(p);
            arrive(p, level, s);
            s.lastBusy = server.getTickCount();
            InstanceData.get(server).dirty();
            return true;
        }
        return false;
    }

    private static void arrive(ServerPlayer p, ServerLevel level, Slot s) {
        int[] at = Blueprint.of(typeOf(s.pool)).meta.spawn;
        BlockPos b = Blueprint.at(s.origin(), at);
        p.teleportTo(level, b.getX() + 0.5, b.getY(), b.getZ() + 0.5, Set.<Relative>of(), at.length > 3 ? at[3] : 0F, 2F, true);
    }

    static void teleportIn(ServerPlayer p, Slot slot) {
        ServerLevel level = p.level().getServer().getLevel(DIM);
        if (level == null) return;
        p.stopRiding();
        com.mmorpg.zone.ZoneManager.forgetAnnouncements(p.getUUID());           // nouvelle partie : l'annonce d'entree se rejoue une fois
        com.mmorpg.server.LoadingShield.grant(p);
        arrive(p, level, slot);
        level.sendParticles(ParticleTypes.REVERSE_PORTAL, p.getX(), p.getY() + 1, p.getZ(), 50, 0.4, 0.9, 0.4, 0.1);
        slot.lastBusy = level.getServer().getTickCount();
        InstanceData.get(level.getServer()).dirty();
        DungeonRun.enter(p, slot);
    }

    // ================================================================== reservation

    /** Exemplaire du proprietaire, sinon un exemplaire libre (remis a zero), sinon un nouveau ; {@code null} si tout est occupe. */
    public static @Nullable Slot allocate(MinecraftServer server, String pool, String owner) {
        if (!com.mmorpg.network.NetworkConfig.hosts(com.mmorpg.network.NetworkConfig.Role.DUNGEONS) || !validPool(pool)) return null;
        if (com.mmorpg.network.NetworkConfig.current.enabled) {
            Slot slot = reserve(server, pool, owner);
            if (slot != null && !slot.ready && !BUILDS.containsKey(slotKey(slot))) {
                BUILDS.put(slotKey(slot), new Build(slot, job(server.getLevel(DIM), slot)));
            }
            return slot;
        }
        InstanceData data = InstanceData.get(server);
        List<Slot> slots = data.slotsOf(pool);
        for (Slot s : slots) {
            if (s.owner.equals(owner)) {
                if(s.variantSeed==0)s.variantSeed=DungeonVariants.preview(server,pool,owner);
                s.lastBusy = server.getTickCount();
                data.dirty();
                return s;
            }
        }
        for (Slot s : slots) {
            if (s.owner.isEmpty()) {
                s.owner = owner;
                s.variantSeed= DungeonVariants.preview(server,pool,owner);
                s.lastBusy = server.getTickCount();
                data.dirty();
                if (s.ready) resetSlot(server, s);
                finishNow(server, s);
                return s;
            }
        }
        if (slots.size() >= capacity()) return null;
        ServerLevel level = server.getLevel(DIM);
        if (level == null) return null;
        DungeonType t = typeOf(pool);
        int poolIndex = 0;
        for (int i = 0; i < TYPES.length; i++) {
            if (TYPES[i] == t) poolIndex = difficultyOf(pool) == SETUP ? TYPES.length * 3 + i : i * 3 + difficultyOf(pool);
        }
        Slot s = new Slot(pool, slots.size(), 200 + slots.size() * X_STEP, 101, Z_BASE + poolIndex * Z_STEP, owner, server.getTickCount(), false);
        s.variantSeed= DungeonVariants.preview(server,pool,owner);
        data.slots.add(s);
        data.dirty();
        finishNow(server, s);
        MMORPG.LOGGER.info("[MMORPG] Donjon {} : exemplaire {} construit en ({}, {})", pool, s.index, s.x, s.z);
        return s;
    }

    /** Construit (ou remet a neuf) un exemplaire d'un seul coup. */
    static void finishNow(MinecraftServer server, Slot s) {
        if (s.ready) return;
        BUILDS.remove(slotKey(s));
        StyledDungeon.Job job = job(server.getLevel(DIM), s);
        for (int i = 0; i < job.size(); i++) job.run(i);
        s.ready = true;
        InstanceData.get(server).dirty();
    }

    /** Identifiant du groupe d'epreuves d'un exemplaire (voir StyledDungeon). */
    static String group(String pool, Slot s) {
        return typeOf(pool).id + "_" + s.x + "_" + s.z;
    }

    /** Libere les exemplaires abandonnes depuis plus de trois minutes ; appelee regulierement. */
    static void releaseTick(MinecraftServer server) {
        if (!com.mmorpg.network.NetworkConfig.hosts(com.mmorpg.network.NetworkConfig.Role.DUNGEONS)) return;
        ServerLevel level = server.getLevel(DIM);
        if (level == null) return;
        InstanceData data = InstanceData.get(server);
        long now = server.getTickCount();
        for (Slot s : data.slots) {
            if (s.owner.isEmpty() || isSetupSlot(s)) continue;
            boolean occupied = false;
            for (ServerPlayer p : level.players()) {
                if (!p.isSpectator() && s.contains(p.getX(), p.getZ())) {
                    occupied = true;
                    break;
                }
            }
            if (occupied) {
                s.lastBusy = now;
            } else if (now - s.lastBusy > RELEASE_TICKS) {
                MMORPG.LOGGER.info("[MMORPG] Donjon {} : exemplaire {} libere", s.pool, s.index);
                DungeonVariants.finish(server,s.pool,s.owner);s.owner = "";
                data.dirty();
            }
        }
    }

    // ================================================================== victoire : retour a l'entree

    /** Delai (secondes) entre la mort du boss et le retour automatique a l'entree. */
    public static final int EXIT_SECONDS = 15;

    /** Exemplaire dont l'emprise contient la position, ou {@code null}. */
    public static @Nullable Slot slotAt(MinecraftServer server, ServerLevel level, double x, double z) {
        if (!level.dimension().equals(DIM)) return null;
        for (Slot s : InstanceData.get(server).slots) {
            if (s.contains(x, z)) return s;
        }
        return null;
    }

    /** Dans la salle d'entree (zone sure) ? */
    public static boolean inHall(Slot s, net.minecraft.world.phys.Vec3 at) {
        for (var r : Blueprint.of(typeOf(s.pool)).meta.rooms) {
            if (!r.k.equals("entree")) continue;
            double x = at.x - s.x, y = at.y - s.y + 1, z = at.z - s.z;
            if (x >= r.b[0] && x < r.b[3] + 1 && y >= r.b[1] && y < r.b[4] + 2 && z >= r.b[2] && z < r.b[5] + 1) return true;
        }
        return false;
    }

    private static net.minecraft.world.phys.AABB areaOf(Slot s) {
        return new net.minecraft.world.phys.AABB(s.x - HALF_X, s.y - 90, s.z - 32, s.x + HALF_X, s.y + 200, s.z + MAX_Z);
    }

    /**
     * Le boss d'un antre vient de tomber : les joueurs de l'exemplaire (ou du donjon, hors instance) sont ramenes a l'entree apres
     * {@link #EXIT_SECONDS} secondes avec un compte a rebours, puis l'exemplaire est libere et remis a neuf pour le groupe suivant.
     *
     * @param hall point d'arrivee hors instance (hall du donjon)
     */
    public static void victoryExit(ServerLevel level, double bossX, double bossZ, net.minecraft.world.phys.Vec3 hall) {
        MinecraftServer server = level.getServer();
        Slot slot = slotAt(server, level, bossX, bossZ);
        if(slot!=null)for(var mob:level.getEntitiesOfClass(net.minecraft.world.entity.Mob.class,areaOf(slot),m->m.isAlive()&&m instanceof net.minecraft.world.entity.monster.Enemy)){
            level.sendParticles(net.minecraft.core.particles.ParticleTypes.POOF,mob.getX(),mob.getY()+1,mob.getZ(),8,.3,.4,.3,.02);mob.discard();
        }
        java.util.function.Predicate<ServerPlayer> inside = p -> p.level() == level && p.isAlive() && (slot != null
                ? areaOf(slot).contains(p.position())
                : Math.abs(p.getX() - bossX) < HALF_X && Math.abs(p.getZ() - bossZ) < MAX_Z);
        for (ServerPlayer p : level.players()) {
            if (inside.test(p)) {
                com.mmorpg.achievement.Achievements.add(p, com.mmorpg.achievement.Achievement.DUNGEONS, 1);
                p.sendSystemMessage(Component.literal("✦ Donjon vaincu ! Récupérez votre butin : vous serez ramené à l'entrée dans " + EXIT_SECONDS + " secondes, ou parlez tout de suite au Passeur.").withColor(0xFFE080));
            }
        }
        for (int left = EXIT_SECONDS - 3; left >= 1; left--) {
            int n = left;
            com.mmorpg.server.Scheduler.later(level, (EXIT_SECONDS - left) * 20, () -> {
                for (ServerPlayer p : level.players()) {
                    if (inside.test(p)) p.sendOverlayMessage(Component.literal("Retour à l'entrée du donjon dans " + n + " s").withColor(n <= 5 ? 0xFF9060 : 0xFFE080));
                }
            });
        }
        com.mmorpg.server.Scheduler.later(level, EXIT_SECONDS * 20, () -> {
            for (ServerPlayer p : new java.util.ArrayList<>(level.players())) {
                if (inside.test(p)) bringBack(server, p, hall);
            }
            if (slot != null) {
                DungeonVariants.finish(server,slot.pool,slot.owner);slot.owner = "";
                InstanceData.get(server).dirty();
                com.mmorpg.server.Scheduler.later(level, 20, () -> resetSlot(server, slot));
            }
        });
    }

    /**
     * Le Passeur apparu a la mort du boss : ramene tout de suite le joueur a l'entree, sans attendre le compte a rebours.
     *
     * @param hall point d'arrivee hors instance, « x,y,z » (celui du compte a rebours)
     */
    /** Mort / respawn : le point de retour de l'instance n'est plus valable, le joueur repart au spawn. */
    public static void forgetReturn(ServerPlayer p) {
        RETURNS.remove(p.getUUID());
    }

    public static void leaveNow(ServerPlayer p, String hall) {
        String[] c = hall.split(",");
        if (c.length != 3) return;
        net.minecraft.world.phys.Vec3 v;
        try {
            v = new net.minecraft.world.phys.Vec3(Double.parseDouble(c[0]), Double.parseDouble(c[1]), Double.parseDouble(c[2]));
        } catch (NumberFormatException e) {
            return;
        }
        bringBack(p.level().getServer(), p, v);
    }

    /** Cree le Passeur pres de l'endroit ou le boss est tombe ; il disparait quand le compte a rebours ramene tout le monde. */
    public static void spawnPasseur(ServerLevel level, net.minecraft.core.BlockPos pos, net.minecraft.world.phys.Vec3 hall) {
        com.mmorpg.entity.NpcEntity npc = com.mmorpg.registry.ModEntities.NPC.get().create(level, net.minecraft.world.entity.EntitySpawnReason.COMMAND);
        if (npc == null) return;
        npc.snapTo(pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5, 0F, 0F);
        npc.setup(com.mmorpg.entity.NpcEntity.Role.SORTIE, "Passeur", 2, hall.x + "," + hall.y + "," + hall.z);
        level.addFreshEntity(npc);
        level.sendParticles(ParticleTypes.REVERSE_PORTAL, pos.getX() + 0.5, pos.getY() + 1, pos.getZ() + 0.5, 60, 0.5, 1.0, 0.5, 0.1);
        level.playSound(null, pos, com.mmorpg.registry.ModSounds.CHIME.get(), net.minecraft.sounds.SoundSource.NEUTRAL, 1.0F, 1.0F);
        com.mmorpg.server.Scheduler.later(level, EXIT_SECONDS * 20 + 10, () -> {
            if (npc.isAlive()) npc.discard();
        });
    }

    private static void bringBack(MinecraftServer server, ServerPlayer p, net.minecraft.world.phys.Vec3 hall) {
        if (com.mmorpg.network.DungeonTravel.returnToSource(p)) return;
        Return r = RETURNS.remove(p.getUUID());
        ServerLevel target = r == null ? null : server.getLevel(r.dim());
        p.stopRiding();
        ServerLevel from = p.level();
        from.sendParticles(ParticleTypes.REVERSE_PORTAL, p.getX(), p.getY() + 1, p.getZ(), 40, 0.4, 0.9, 0.4, 0.1);
        if (target != null) {
            p.teleportTo(target, r.x(), r.y(), r.z(), Set.<Relative>of(), r.yaw(), 0F, true);
        } else if (!from.dimension().equals(DIM)) {
            p.teleportTo(from, hall.x, hall.y, hall.z, Set.<Relative>of(), 0F, 4F, true);
        } else {
            var respawn = server.getRespawnData().globalPos();
            ServerLevel home = server.getLevel(respawn.dimension());
            if (home != null) p.teleportTo(home, respawn.pos().getX() + 0.5, respawn.pos().getY(), respawn.pos().getZ() + 0.5, Set.<Relative>of(), 180F, 0F, true);
        }
        p.level().sendParticles(ParticleTypes.REVERSE_PORTAL, p.getX(), p.getY() + 1, p.getZ(), 40, 0.4, 0.9, 0.4, 0.1);
        p.level().playSound(null, p.blockPosition(), com.mmorpg.registry.ModSounds.TELEPORT.get(), net.minecraft.sounds.SoundSource.PLAYERS, 1.0F, 1.0F);
        p.sendOverlayMessage(Component.literal("Vous êtes de retour à l'entrée du donjon.").withColor(0x80E0A0));
    }

    /**
     * Remet un exemplaire a neuf : expedition oubliee, epreuves et monstres retires. Les blocs (herses, dalles, coffres...) sont remis en
     * place par la construction, qui ne pose que les differences : l'exemplaire n'est plus « pret » jusqu'a la prochaine entree.
     */
    static void resetSlot(MinecraftServer server, Slot s) {
        ServerLevel level = server.getLevel(DIM);
        if (level == null || !s.ready) return;
        DungeonRun.cleanup(server, s);
        STALE.remove(slotKey(s));
        DungeonManager.forget(server, group(s.pool, s));
        clearEntities(level, s);
        s.ready = false;
        InstanceData.get(server).dirty();
    }

    private static void clearEntities(ServerLevel level, Slot s) {
        var box = areaOf(s);
        for (var e : level.getEntitiesOfClass(net.minecraft.world.entity.Mob.class, box, m -> m instanceof net.minecraft.world.entity.monster.Enemy || m instanceof com.mmorpg.entity.RpgMob)) {
            e.discard();
        }
        for (var e : level.getEntitiesOfClass(net.minecraft.world.entity.item.ItemEntity.class, box)) e.discard();
        for (var e : level.getEntitiesOfClass(com.mmorpg.entity.NpcEntity.class, box, n -> n.role() == com.mmorpg.entity.NpcEntity.Role.SORTIE)) e.discard();
    }

    /** Au demarrage : les exemplaires des anciens donjons ou d'un plan modifie sont oublies ou reconstruits a la prochaine entree. */
    @net.neoforged.bus.api.SubscribeEvent
    public static void onServerStarted(net.neoforged.neoforge.event.server.ServerStartedEvent event) {
        if (!com.mmorpg.network.NetworkConfig.hosts(com.mmorpg.network.NetworkConfig.Role.DUNGEONS)) return;
        MinecraftServer server = event.getServer();
        DungeonLobby.ensure(server);
        TrialData.get(server).removeInside(DIM, -1_000_000, -1_000_000, 1_000_000, Z_BASE - 1000);
        for (DungeonType t : TYPES) {
            com.mmorpg.zone.ZoneData.get(server).removeOverlapping(DIM, t.id + "_", -1_000_000, -1_000_000, 1_000_000, Z_BASE - 1000);
        }
        var data = InstanceData.get(server);
        data.slots.removeIf(slot -> slot.z < Z_BASE || !validPool(slot.pool));
        for (Slot slot : data.slots) if (slot.ready && !isSetupSlot(slot) && slot.geom != Blueprint.of(typeOf(slot.pool)).stamp) resetSlot(server, slot);
        data.dirty();
        // Tick counters restart at zero; keep the normal reconnect grace period after a restart.
        for (Slot slot : InstanceData.get(server).slots) slot.lastBusy = server.getTickCount();
    }

    // ================================================================== outils d'administration et de verification

    /** Un joueur qui se reconnecte dans un exemplaire reserve entre-temps par un autre groupe est renvoye au point d'apparition du monde. */
    @net.neoforged.bus.api.SubscribeEvent
    public static void onLogin(net.neoforged.neoforge.event.entity.player.PlayerEvent.PlayerLoggedInEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer p) || !p.level().dimension().equals(DIM)) return;
        if (!com.mmorpg.network.NetworkConfig.hosts(com.mmorpg.network.NetworkConfig.Role.DUNGEONS)) {
            if (com.mmorpg.network.NetworkConfig.current.role == com.mmorpg.network.NetworkConfig.Role.MAIN && p.getZ() >= Z_BASE - 100) com.mmorpg.hub.HubManager.goToSpawn(p);
            return;
        }
        if (com.mmorpg.network.NetworkPlayers.isArriving(p)) return;
        MinecraftServer server = p.level().getServer();
        String mine = ownerKey(p);
        for (Slot s : InstanceData.get(server).slots) {
            if (s.contains(p.getX(), p.getZ())) {
                if (s.owner.equals(mine) && s.ready) { DungeonRun.rejoin(p, s); return; }
                break;
            }
        }
        if (com.mmorpg.network.DungeonTravel.returnToSource(p)) return;
        var respawn = server.getRespawnData().globalPos();
        ServerLevel target = server.getLevel(respawn.dimension());
        if (target == null) return;
        p.teleportTo(target, respawn.pos().getX() + 0.5, respawn.pos().getY(), respawn.pos().getZ() + 0.5, Set.<Relative>of(), 180F, 0F, true);
        p.sendSystemMessage(Component.literal("Votre exemplaire de donjon a été libéré : vous êtes ramené au point d'apparition.").withColor(0xFFC060));
    }

    /** Test automatique : oublie tous les exemplaires enregistres. */
    public static void debugForgetAll(MinecraftServer server) {
        InstanceData d = InstanceData.get(server);
        d.slots.clear();
        d.dirty();
    }

    /** Construit {@code count} exemplaires libres d'avance (la premiere construction d'un exemplaire prend un moment). */
    public static int prewarm(MinecraftServer server, DungeonType t, int difficulty, int count) {
        if (!com.mmorpg.network.NetworkConfig.hosts(com.mmorpg.network.NetworkConfig.Role.DUNGEONS)) return 0;
        String pool = pool(t, difficulty);
        int built = 0;
        java.util.List<Slot> warming = new java.util.ArrayList<>();
        for (int i = 0; i < count; i++) {
            String tmp = "prechauffage-" + i;
            Slot s = allocate(server, pool, tmp);
            if (s != null && s.owner.equals(tmp)) {
                warming.add(s);
                built++;
            }
        }
        for (Slot slot : warming) {DungeonVariants.finish(server,slot.pool,slot.owner);slot.owner = "";}
        InstanceData.get(server).dirty();
        return built;
    }
    public static boolean returnToEntrance(ServerPlayer player) {
        TRANSITIONS.removeIf(t -> t.player().equals(player.getUUID()));
        BossReveal.release(player);
        if (com.mmorpg.network.DungeonTravel.returnToSource(player)) return true;
        if (!player.level().dimension().equals(DIM)) return false;
        bringBack(player.level().getServer(), player, player.position());
        return true;
    }

    /** Test automatique : origine (x, y, z) et proprietaire d'un exemplaire, ou {@code null}. */
    public static String debugSlot(MinecraftServer server, String pool, int index) {
        for (Slot s : InstanceData.get(server).slotsOf(pool)) {
            if (s.index == index) return s.x + "," + s.y + "," + s.z + "," + (s.owner.isEmpty() ? "libre" : "occupe") + "," + s.ready;
        }
        return null;
    }

    public static int count(MinecraftServer server, String pool) {
        return InstanceData.get(server).slotsOf(pool).size();
    }

    public static void release(MinecraftServer server, String pool, String owner) {
        for (Slot s : InstanceData.get(server).slotsOf(pool)) {
            if (s.owner.equals(owner)) {DungeonVariants.finish(server,s.pool,s.owner);s.owner = "";}
        }
        InstanceData.get(server).dirty();
    }
}
