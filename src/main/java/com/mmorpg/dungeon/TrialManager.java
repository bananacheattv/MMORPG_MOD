package com.mmorpg.dungeon;

import com.mmorpg.MMORPG;
import com.mmorpg.dungeon.TrialData.Trial;
import com.mmorpg.network.Net;
import com.mmorpg.network.Payloads;
import com.mmorpg.registry.ModItems;
import com.mmorpg.registry.ModSounds;
import com.mmorpg.server.Scheduler;
import com.mmorpg.world.DungeonBuilder.DungeonType;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.BossEvent;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.ICancellableEvent;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.EntityTeleportEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.jspecify.annotations.Nullable;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

/**
 * Chef d'orchestre des epreuves : reveille celle ou un joueur approche ({@link Enigmes}, {@link Combats}, {@link Course}), lui transmet
 * les gestes et leve sa herse quand elle est reussie. L'etat « reussi » est enregistre avec le monde ; une epreuve en cours recommence
 * apres un redemarrage. Quand toutes les epreuves d'un donjon sont reussies, les lampes de la grande porte brillent et l'antre s'ouvre.
 */
@EventBusSubscriber(modid = MMORPG.MODID)
public final class TrialManager {
    private static final Map<String, Epreuve> LIVE = new HashMap<>();
    private static final Map<String, ServerBossEvent> BARS = new HashMap<>();
    private static final Set<String> SEEN = new HashSet<>();
    /** Tests automatiques : tout s'execute dans un seul tick, les herses s'ouvrent d'un coup. */
    static boolean instant;

    private TrialManager() {
    }

    // ================================================================== lien avec le plan

    static @Nullable DungeonType typeOf(String group) {
        DungeonType best = null;
        for (DungeonType t : DungeonType.values()) if (group.startsWith(t.id + "_") && (best == null || t.id.length() > best.id.length())) best = t;
        return best;
    }

    static Blueprint.@Nullable Spec spec(Trial t) {
        DungeonType type = typeOf(t.id());
        if (type == null) return null;
        var trials = Blueprint.of(type).meta.trials;
        int i;
        try {
            i = Integer.parseInt(t.id().substring(t.id().lastIndexOf("_t") + 2)) - 1;
        } catch (NumberFormatException e) {
            return null;
        }
        return i >= 0 && i < trials.size() && trials.get(i).k.equals(t.kind()) ? trials.get(i) : null;
    }

    static BlockPos origin(Trial t, Blueprint.Spec s) {
        return new BlockPos(t.pos().get(0) - s.p[0], t.pos().get(1) + 1 - s.p[1], t.pos().get(2) - s.p[2]);
    }

    /** Epreuve prete a jouer (creee et mise en place au premier passage), ou null si elle est finie ou inconnue. */
    static @Nullable Epreuve live(ServerLevel level, Trial t) {
        if (t.done()) return null;
        Epreuve e = LIVE.get(t.id());
        if (e != null) return e;
        Blueprint.Spec s = spec(t);
        if (s == null) return null;
        DungeonType type = typeOf(t.id());
        long seed = DungeonVariants.seedAt(level, origin(t, s)) + level.getGameTime() / 200;
        e = Enigmes.create(level, t, s, type, seed);
        if (e == null) e = Combats.create(level, t, s, type, seed);
        if (e == null && s.k.equals(TrialData.COURSE)) e = new Course(level, t, s, type, seed);
        if (e == null) return null;
        LIVE.put(t.id(), e);
        e.arm();
        return e;
    }

    // ================================================================== boucle serveur

    @SubscribeEvent
    public static void onServerTick(ServerTickEvent.Post event) {
        MinecraftServer server = event.getServer();
        if (server.getTickCount() % 5 != 0) return;
        TrialData data = TrialData.get(server);
        Set<String> bars = new HashSet<>();
        for (Trial t : data.all()) {
            ServerLevel level = server.getLevel(t.dim());
            if (level == null || level.players().isEmpty()) continue;
            boolean clues = t.kind().equals("cadrans") || t.kind().equals("ordre");      // leurs indices se lisent dans tout le donjon
            if (!near(level, t, clues ? 200 : 40)) continue;
            var at = InstanceManager.slotAt(server, level, t.pos().get(0), t.pos().get(2));
            if (at != null && InstanceManager.isSetupSlot(at)) continue;           // setup : ni vagues ni enigmes pendant l'edition
            if (t.done()) {
                if (t.kind().equals(TrialData.COURSE)) {
                    var s = spec(t);
                    if (s != null) Course.carry(level, t, s, origin(t, s));
                } else if (t.kind().equals("portails")) {
                    var s = spec(t);
                    if (s != null) Enigmes.passage(level, s, origin(t, s));
                }
                continue;
            }
            Epreuve e = live(level, t);
            if (e == null) continue;
            List<ServerPlayer> in = inside(level, t);
            for (ServerPlayer p : in) announce(p, t);
            e.tick(in, level.getGameTime() / 5 * 5);                                     // horloge alignee : les « toutes les 10 ticks » des epreuves tombent juste
            String label = e.over ? null : e.bar();
            if (label == null) continue;
            bars.add(t.id());
            var bar = BARS.computeIfAbsent(t.id(), k -> new ServerBossEvent(UUID.randomUUID(), Component.empty(), BossEvent.BossBarColor.PURPLE, BossEvent.BossBarOverlay.PROGRESS));
            bar.setName(Component.literal(label));
            bar.setProgress(Math.clamp(e.progress(), 0F, 1F));
            for (var old : new ArrayList<>(bar.getPlayers())) if (!in.contains(old)) bar.removePlayer(old);
            for (var p : in) bar.addPlayer(p);
        }
        BARS.entrySet().removeIf(en -> {
            if (bars.contains(en.getKey())) return false;
            en.getValue().removeAllPlayers();
            return true;
        });
    }

    @SubscribeEvent
    public static void stopped(net.neoforged.neoforge.event.server.ServerStoppedEvent event) {
        BARS.values().forEach(ServerBossEvent::removeAllPlayers);
        BARS.clear();
        LIVE.clear();
        SEEN.clear();
        LAST_CLICK.clear();
    }

    /** Un joueur est-il assez pres pour que les blocs et les monstres de la salle soient charges ? */
    private static boolean near(ServerLevel level, Trial t, double r) {
        var b = t.box();
        for (ServerPlayer p : level.players()) {
            if (p.isSpectator()) continue;
            double dx = Math.max(0, Math.max(b.get(0) - p.getX(), p.getX() - b.get(3))), dz = Math.max(0, Math.max(b.get(2) - p.getZ(), p.getZ() - b.get(5)));
            if (dx < r && dz < r) return true;
        }
        return false;
    }

    static List<ServerPlayer> inside(ServerLevel level, Trial t) {
        List<ServerPlayer> out = new ArrayList<>();
        for (ServerPlayer p : level.players()) {
            if (p.isAlive() && !p.isSpectator() && t.inBox(p.getX(), p.getY(), p.getZ())) out.add(p);
        }
        return out;
    }

    /** Un joueur est-il au milieu d'une enigme ou d'un parcours (les aleas de l'expedition l'epargnent) ? */
    static boolean thinking(ServerPlayer p) {
        for (Epreuve e : LIVE.values()) if (e.level == p.level() && !(e.t.done()) && !e.over && !combat(e.t.kind()) && e.t.inBox(p.getX(), p.getY(), p.getZ())) return true;
        return false;
    }

    private static boolean combat(String kind) {
        return switch (kind) {
            case "waves", "elite", "totems", "defense", "cercles", TrialData.AMBUSH -> true;
            default -> false;
        };
    }

    /** Titre et consigne a la premiere entree de chaque joueur (les combats s'annoncent eux-memes). */
    private static void announce(ServerPlayer p, Trial t) {
        if (t.title().isEmpty() || t.kind().equals("waves") || t.kind().equals("elite") || t.kind().equals(TrialData.AMBUSH) || !SEEN.add(p.getUUID() + t.id())) return;
        Net.toPlayer(p, new Payloads.Notify(Payloads.Notify.INFO, t.title(), t.hint(), 0xFFC060));
    }

    // ================================================================== gestes

    @SubscribeEvent(priority = EventPriority.HIGH)
    public static void onRightClick(PlayerInteractEvent.RightClickBlock event) {
        if (event.getEntity() instanceof ServerPlayer p && touch(p, event.getPos())) event.setCanceled(true);
    }

    @SubscribeEvent(priority = EventPriority.HIGH)
    public static void onLeftClick(PlayerInteractEvent.LeftClickBlock event) {
        if (event.getAction() != PlayerInteractEvent.LeftClickBlock.Action.START) return;
        if (event.getEntity() instanceof ServerPlayer p && touch(p, event.getPos())) event.setCanceled(true);
    }

    /** Une fleche ou un sort qui touche un bloc d'epreuve compte comme un coup. */
    @SubscribeEvent
    public static void onProjectile(net.neoforged.neoforge.event.entity.ProjectileImpactEvent event) {
        if (!(event.getRayTraceResult() instanceof net.minecraft.world.phys.BlockHitResult hit)) return;
        if (event.getProjectile().getOwner() instanceof ServerPlayer p && p.level() == event.getProjectile().level()) touch(p, hit.getBlockPos());
    }

    private static final Map<UUID, long[]> LAST_CLICK = new HashMap<>();

    /** Un clic droit arrive deux fois (une par main) et un clic gauche peut s'y ajouter : un second geste sur le meme bloc est ignore pendant 0,2 s. */
    private static boolean fresh(ServerLevel level, ServerPlayer p, BlockPos pos) {
        if (instant) return true;
        long now = level.getGameTime(), key = pos.asLong();
        long[] last = LAST_CLICK.get(p.getUUID());
        if (last != null && last[1] == key && now - last[0] < 4 && now >= last[0]) return false;
        LAST_CLICK.put(p.getUUID(), new long[]{now, key});
        return true;
    }

    /** @return vrai si le bloc appartient a une epreuve (le geste normal est alors annule) */
    static boolean touch(ServerPlayer p, BlockPos pos) {
        if (!(p.level() instanceof ServerLevel level) || p.isSpectator()) return false;
        for (Epreuve e : List.copyOf(LIVE.values())) {
            if (e.level != level || e.over) continue;
            boolean same = Math.abs(pos.getX() - e.o.getX()) < InstanceManager.HALF_X && pos.getZ() > e.o.getZ() - 32 && pos.getZ() < e.o.getZ() + InstanceManager.MAX_Z;
            if (!same) continue;
            long[] last = LAST_CLICK.get(p.getUUID());
            boolean dup = !instant && last != null && last[1] == pos.asLong() && level.getGameTime() - last[0] < 4 && level.getGameTime() >= last[0];
            if (dup) return true;
            if (e.click(p, pos)) {
                fresh(level, p, pos);
                return true;
            }
        }
        return false;
    }

    /** Pas de perle ni de fruit de chorus dans (ou vers) un parcours. */
    @SubscribeEvent(priority = EventPriority.HIGH)
    public static void onTeleport(EntityTeleportEvent event) {
        if (!(event instanceof EntityTeleportEvent.EnderPearl) && !(event instanceof EntityTeleportEvent.ItemConsumption)) return;
        if (!(event.getEntity() instanceof ServerPlayer p) || !(p.level() instanceof ServerLevel level)) return;
        if (!Course.at(level, p.getX(), p.getY(), p.getZ()) && !Course.at(level, event.getTargetX(), event.getTargetY(), event.getTargetZ())) return;
        event.setCanceled(true);
        Epreuve.say(p, "Impossible de se téléporter ici : traversez à pied.", Epreuve.WARN);
    }

    /** Pas de pont de fortune : on ne pose rien dans un parcours. */
    @SubscribeEvent(priority = EventPriority.HIGH)
    public static void onPlace(net.neoforged.neoforge.event.level.BlockEvent.EntityPlaceEvent event) {
        if (!(event.getLevel() instanceof ServerLevel level) || !(event.getEntity() instanceof ServerPlayer p)) return;
        if (p.isCreative() && p.permissions().hasPermission(net.minecraft.server.permissions.Permissions.COMMANDS_GAMEMASTER)) return;
        BlockPos pos = event.getPos();
        if (!Course.at(level, pos.getX(), pos.getY(), pos.getZ())) return;
        ((ICancellableEvent) event).setCanceled(true);
        Epreuve.say(p, "On ne construit pas dans cette épreuve.", Epreuve.WARN);
    }

    // ================================================================== reussite

    static void complete(ServerLevel level, Trial t, @Nullable ServerPlayer p) {
        TrialData data = TrialData.get(level.getServer());
        LIVE.remove(t.id());
        if (data.byId(t.id()) == null || data.byId(t.id()).done()) return;
        data.markDone(t.id());
        openGate(level, t.gate(), t.gateBlock());
        if (t.kind().equals(TrialData.AMBUSH)) return;
        BlockPos at = p != null ? p.blockPosition() : BlockPos.containing(t.pos().get(0), t.pos().get(1), t.pos().get(2));
        level.playSound(null, at, ModSounds.SUCCESS.get(), SoundSource.PLAYERS, 1.0F, 1.0F);
        level.sendParticles(ParticleTypes.TOTEM_OF_UNDYING, at.getX() + 0.5, at.getY() + 1.5, at.getZ() + 0.5, 40, 1.5, 1.0, 1.5, 0.3);
        String group = TrialData.group(t.id());
        var trials = data.inGroup(group).stream().filter(x -> !x.kind().equals(TrialData.AMBUSH)).toList();
        int done = (int) trials.stream().filter(Trial::done).count();
        boolean all = done == trials.size();
        for (ServerPlayer q : level.players()) {
            if (q.distanceToSqr(at.getX(), at.getY(), at.getZ()) > 60 * 60 && !t.inBox(q.getX(), q.getY(), q.getZ())) continue;
            Net.toPlayer(q, new Payloads.Notify(Payloads.Notify.QUEST, "ÉPREUVE RÉUSSIE · " + done + " / " + trials.size(), t.title(), 0x60FF80));
        }
        if (combat(t.kind())) {
            level.addFreshEntity(new ItemEntity(level, at.getX() + 0.5, at.getY() + 1, at.getZ() + 0.5, new ItemStack(ModItems.PIECE_OR.get(), 8 + t.level() / 4)));
        }
        Blueprint.Spec s = spec(t);
        if (s == null) return;
        Blueprint.Meta meta = Blueprint.of(typeOf(t.id())).meta;
        BlockPos o = origin(t, s);
        if (meta.boss == null) return;
        if (done - 1 < meta.seals.length) level.setBlock(Blueprint.at(o, meta.seals[done - 1]), Blueprint.state(meta.boss.on), 2);
        if (all) {
            for (int[] lamp : meta.seals) level.setBlock(Blueprint.at(o, lamp), Blueprint.state(meta.boss.on), 2);
            openLair(level, o, meta);
            for (ServerPlayer q : level.players()) {
                if (Math.abs(q.getX() - o.getX()) < InstanceManager.HALF_X && q.getZ() > o.getZ() - 32 && q.getZ() < o.getZ() + InstanceManager.MAX_Z)
                    Net.toPlayer(q, new Payloads.AreaEntry("L'ANTRE S'OUVRE", "Toutes les épreuves sont réussies : le boss vous attend", Payloads.AreaEntry.BOSS_ROOM, 0xFFD060, ""));
            }
        }
    }

    static void openLair(ServerLevel level, BlockPos o, Blueprint.Meta meta) {
        if (meta.boss == null) return;
        int[] g = meta.boss.g;
        openGate(level, List.of(o.getX() + g[0], o.getY() - 1 + g[1], o.getZ() + g[2], o.getX() + g[3], o.getY() - 1 + g[4], o.getZ() + g[5]), meta.boss.gb);
    }

    /** La herse se leve rangee par rangee, de bas en haut. */
    private static void openGate(ServerLevel level, List<Integer> g, String block) {
        if (g.size() != 6 || block.isEmpty()) return;
        BlockState st = Blueprint.state(block);
        BlockPos mid = new BlockPos((g.get(0) + g.get(3)) / 2, g.get(1) + 1, (g.get(2) + g.get(5)) / 2);
        for (int y = g.get(1); y <= g.get(4); y++) {
            int row = y;
            Runnable lift = () -> {
                for (int x = g.get(0); x <= g.get(3); x++) for (int z = g.get(2); z <= g.get(5); z++) {
                    BlockPos p = new BlockPos(x, row, z);
                    if (!level.getBlockState(p).is(st.getBlock())) continue;
                    level.setBlock(p, Blocks.AIR.defaultBlockState(), StyledDungeon.FLAGS);
                    level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, st), x + 0.5, row + 0.5, z + 0.5, 4, 0.3, 0.3, 0.3, 0);
                }
                level.playSound(null, mid, net.minecraft.sounds.SoundEvents.CHAIN_PLACE, SoundSource.BLOCKS, 1.2F, 0.7F);
            };
            if (instant) lift.run();
            else Scheduler.later(level, 6 + (row - g.get(1)) * 5, lift);
        }
        level.playSound(null, mid, ModSounds.DOOR.get(), SoundSource.BLOCKS, 1.4F, 0.7F);
    }

    // ================================================================== remise a zero

    /** Oublie l'etat en cours d'une epreuve : monstres et textes retires, consigne reaffichee a la prochaine expedition. */
    static void forget(ServerLevel level, String id) {
        Epreuve e = LIVE.remove(id);
        if (e != null) e.stop();
        SEEN.removeIf(k -> k.length() == 36 + id.length() && k.endsWith(id));
    }

    /** Test automatique : joue la solution d'une epreuve avec de vrais gestes. @return vrai si elle est reussie */
    public static boolean debugSolve(ServerLevel level, String id, ServerPlayer p) {
        TrialData data = TrialData.get(level.getServer());
        Trial t = data.byId(id);
        if (t == null) return false;
        Epreuve e = live(level, t);
        if (e != null) e.solve(p);
        return data.byId(id).done();
    }
}
