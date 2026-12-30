package com.mmorpg.entity.donjon;

import com.mmorpg.server.Scheduler;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.DUST;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.GLINT;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.SHARD;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.SPARK;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Vesperal, l'Organiste des Morts : boss des Catacombes de la Liche. Sous la cathedrale, les morts tiennent encore l'orgue :
 * une grande liche-chantre qui flotte dans une soutane brodee d'or, l'ame brulant dans sa cage thoracique, un eventail de
 * tuyaux d'orgue dans le dos, une couronne de cierges sur le crane et un encensoir au bout d'une chaine. Quatre phases (socle
 * {@link DungeonBoss}).
 * <ul>
 *   <li>Encensoir (au contact) : balance l'encensoir en grand arc ; une fumee d'encens reste au sol (blesse, ralentit).</li>
 *   <li>Accord : l'orgue tonne trois fois ; trois ondes d'accord partent de lui, a sauter.</li>
 *   <li>Glas (3-26 blocs) : sonne le glas ; sous chaque joueur un cercle s'annonce puis une colonne d'ame s'abat (deux volees
 *       des la phase 2).</li>
 *   <li>Fugue (phase 2) : dirige le choeur ; quatre lignes de son partent de lui et balaient la salle en tournant.</li>
 *   <li>Notes funebres (phase 2) : joue dans le vide ; une pluie de notes s'abat autour des joueurs.</li>
 *   <li>Dies irae (phase 3) : s'eleve ; toute la rotonde sonne, sauf trois cercles de lumiere des cierges (s'y abriter).</li>
 *   <li>Grand requiem (phases 3 et 4) : invulnerable (barre « PROTEGE ») ; quatre tuyaux d'orgue sortent des dalles, chacun a sa
 *       note. L'orgue joue une melodie, tuyau par tuyau ; puis c'est aux joueurs de la rejouer en frappant les tuyaux dans le meme
 *       ordre. Une fausse note : le choeur punit (onde et notes funebres) et il rejoue la phrase. Trois phrases rejouees (de plus
 *       en plus longues) : il s'effondre (degats doubles) ; sinon le requiem s'acheve en une onde qui balaie la salle.</li>
 * </ul>
 */
public class VesperalEntity extends DungeonBoss {
    public static final float RENDER_SCALE = 0.5F;
    /** Couleurs : ame, lilas, os, or, cierge, fumee. */
    public static final int SOUL = 0xA466EE, LILAC = 0xD2A8FF, BONE = 0xE8DCC0, GOLD = 0xF4C858, CANDLE = 0xFFD890, SMOKE = 0x6E5A88;
    private static final AnimSet ANIMS = new AnimSet(VesperalAnims.LENGTH_TICKS, VesperalAnims.STRIKE_TICKS, VesperalAnims.LOOPING,
            VesperalAnims.HOLD, VesperalAnims.ENCENSOIR, VesperalAnims.MORT, VesperalAnims.EVEIL);
    private static final Map<String, String> LABELS = Map.of("encensoir", "Encensoir", "accord", "Accord des morts", "glas", "Glas",
            "fugue", "Fugue funèbre", "notes", "Notes funèbres", "dies_irae", "Dies irae", "requiem", "Grand requiem");
    /** Duree laissee pour briser les tuyaux avant la fin du requiem (ticks) ; duree du chant de chaque tuyau. */
    public static final int REQUIEM_TICKS = 20 * 55, SING_TICKS = 70, NOTE_TICKS = 22, ANSWER_TICKS = 20 * 14;
    /** Hauteur de la note de chaque tuyau (do, mi, sol, do aigu). */
    private static final float[] PIPE_PITCH = {0.7F, 0.88F, 1.05F, 1.4F};
    private final List<Integer> melody = new ArrayList<>();
    private int verse, played, showStart = -1, answerStart = -1;
    private final List<DungeonWeakPoint> pipes = new ArrayList<>();
    private int requiemStart = -1, singer = 0, singStart = 0;

    public VesperalEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "vesperal");
    }

    @Override
    protected AnimSet animSet() {
        return ANIMS;
    }

    @Override
    protected int hurtAnim() {
        return VesperalAnims.DEGATS;
    }

    @Override
    public @Nullable String moveLabel(String id) {
        return LABELS.get(id);
    }

    // ------------------------------------------------------------------------------------------ points du corps (monde)

    /** Ame qui brule dans la cage thoracique. */
    public Vec3 heart(float partial) {
        return local(partial, 0.3, 0, 1.85);
    }

    /** Crane. */
    public Vec3 skull(float partial) {
        return local(partial, 0.2, 0, 2.7);
    }

    /** Sommet de l'orgue dorsal (bouches des grands tuyaux). */
    public Vec3 organ(float partial) {
        return local(partial, -0.45, 0, 3.3);
    }

    /** Cierges de la couronne. */
    public Vec3 candles(float partial) {
        return local(partial, 0.15, 0, 3.15);
    }

    /** Encensoir (main droite). */
    public Vec3 censer(float partial) {
        return local(partial, 0.1, 0.58, 0.3);
    }

    private Vec3 front(double dist) {
        return position().add(facing().scale(dist));
    }

    private Vec3 home() {
        return hasHome() ? Vec3.atBottomCenterOf(getHomePosition()) : position();
    }

    private static void soul(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(p(GLINT, LILAC), at.x, at.y, at.z, n, spread, spread, spread, 0.03);
        level.sendParticles(p(DUST, SOUL), at.x, at.y, at.z, n, spread, spread, spread, 0.02);
    }

    private static void bones(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(p(SHARD, BONE), at.x, at.y + 0.3, at.z, n, spread, 0.2, spread, 0.2);
        level.sendParticles(p(DUST, 0x5E523A), at.x, at.y + 0.2, at.z, n, spread, 0.1, spread, 0.04);
    }

    private static void smoke(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(p(DUST, SMOKE), at.x, at.y, at.z, n, spread, spread * 0.5, spread, 0.02);
        level.sendParticles(ParticleTypes.SMOKE, at.x, at.y, at.z, Math.max(1, n / 2), spread, spread * 0.5, spread, 0.01);
    }

    // ------------------------------------------------------------------------------------------ entree en scene

    /** La soutane vide se gonfle sur les dalles, le crane se dresse, les cierges s'allument d'un coup, il ouvre les bras : l'orgue
     *  tonne et une onde d'accord passe sur la rotonde. */
    @Override
    protected void onSpawnAnim(ServerLevel level) {
        int strike = VesperalAnims.STRIKE_TICKS[VesperalAnims.EVEIL];
        sound(DungeonBossRegistry.SND_VES_WAKE.get(), 2.6F);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.VES_FUMEE, position(), 4.0F, strike + 80, 0, 0);
        for (int k = 0; k < 8; k++) {
            int kk = k;
            Scheduler.later(level, 2 + k * 5, () -> {
                if (!isAlive()) return;
                smoke(level, position().add(0, 0.4, 0), 6 + kk, 1.4);
                bones(level, position(), 2 + kk / 2, 1.2);
            });
        }
        Scheduler.later(level, 46, () -> {                                // les cierges s'allument
            if (!isAlive()) return;
            Vec3 c = candles(1.0F);
            soul(level, c, 24, 0.5);
            level.sendParticles(ParticleTypes.SOUL_FIRE_FLAME, c.x, c.y, c.z, 16, 0.5, 0.2, 0.5, 0.02);
        });
        Scheduler.later(level, strike - 6, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_VES_HOWL.get(), 2.8F);
        });
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            sound(DungeonBossRegistry.SND_VES_CHORD.get(), 2.8F);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.VES_ACCORD, position(), 14.0F, 34, 30, 0);
            soul(level, organ(1.0F), 30, 0.8);
        });
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void defineMoves(List<Move> out) {
        move(out, "encensoir", VesperalAnims.ENCENSOIR, 60, 1, 0, 7, this::encensoir);
        move(out, "accord", VesperalAnims.ACCORD, 170, 1, 0, 20, this::accord);
        move(out, "glas", VesperalAnims.GLAS, 150, 1, 3, 26, this::glas);
        move(out, "fugue", VesperalAnims.FUGUE, 230, 2, 0, 24, this::fugue);
        move(out, "notes", VesperalAnims.NOTES, 200, 2, 0, 30, this::notes);
        move(out, "dies_irae", VesperalAnims.DIES_IRAE, 420, 3, 0, 40, this::diesIrae);
        move(out, "requiem", VesperalAnims.REQUIEM, 900, 3, 0, 40, this::requiem);
    }

    private void encensoir(ServerLevel level) {
        int strike = VesperalAnims.STRIKE_TICKS[VesperalAnims.ENCENSOIR];
        telegraphCone(level, 7.0, 75, strike, p(DUST, SOUL));
        Scheduler.later(level, strike - 3, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_VES_CENSER.get(), 2.4F);
        });
        playThen(level, VesperalAnims.ENCENSOIR, () -> {
            Vec3 f = facing();
            hitCone(f, 7.0, 75, 1.3 * damageMultiplier(), e -> knock(e, 0.8, 0.35));
            hazard(level, DungeonHazardEntity.POOL, DungeonHazardEntity.VES_FUMEE, ground(level, front(3.6)), 2.6F, 110, 6, 0.22).effects(0, 30);
            for (int i = -3; i <= 3; i++) {                               // l'arc de l'encensoir : fumee et braises d'ame
                double a = Math.toRadians(i * 22);
                Vec3 d = new Vec3(f.x * Math.cos(a) - f.z * Math.sin(a), 0, f.x * Math.sin(a) + f.z * Math.cos(a));
                Vec3 q = position().add(d.scale(4.6)).add(0, 0.9, 0);
                smoke(level, q, 4, 0.3);
                level.sendParticles(p(SPARK, LILAC), q.x, q.y, q.z, 1, 0.2, 0.2, 0.2, 0.05);
            }
        });
    }

    private void accord(ServerLevel level) {
        int strike = VesperalAnims.STRIKE_TICKS[VesperalAnims.ACCORD];
        immobile(VesperalAnims.LENGTH_TICKS[VesperalAnims.ACCORD] + 20);
        for (int k = 0; k < 3; k++) {
            int d = strike + k * 13;
            Scheduler.later(level, d - 2, () -> {
                if (!isAlive()) return;
                sound(DungeonBossRegistry.SND_VES_CHORD.get(), 2.4F);
                soul(level, organ(1.0F), 14, 0.7);
            });
            Scheduler.later(level, d, () -> {
                if (isAlive()) hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.VES_ACCORD, ground(level, position()), 18.0F, 40, 30,
                        0.95).effects(0.5, 0);
            });
        }
        playAnim(VesperalAnims.ACCORD);
    }

    private void glas(ServerLevel level) {
        int strike = VesperalAnims.STRIKE_TICKS[VesperalAnims.GLAS];
        Scheduler.later(level, strike - 3, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_VES_KNELL.get(), 2.8F);
        });
        int volleys = combatPhase() >= 2 ? 2 : 1;
        for (int v = 0; v < volleys; v++) {
            int at = strike + v * 30;
            Scheduler.later(level, v == 0 ? 0 : at - 20, () -> {
                if (!isAlive()) return;
                List<Vec3> spots = new ArrayList<>();
                for (ServerPlayer pl : foes(level, 28)) spots.add(ground(level, pl.position()));
                if (spots.isEmpty()) spots.add(ground(level, aim()));
                if (combatPhase() >= 3) spots.add(ground(level, randomSpot(4)));
                for (Vec3 s : spots) hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.VES_GLAS, s, 2.6F, 44, 26, 1.15).effects(0.45, 0);
            });
            if (v > 0) Scheduler.later(level, at - 20, () -> {
                if (isAlive()) sound(DungeonBossRegistry.SND_VES_KNELL.get(), 2.4F);
            });
        }
        playThen(level, VesperalAnims.GLAS, () -> soul(level, skull(1.0F), 12, 0.6));
    }

    private void fugue(ServerLevel level) {
        int strike = VesperalAnims.STRIKE_TICKS[VesperalAnims.FUGUE];
        immobile(VesperalAnims.LENGTH_TICKS[VesperalAnims.FUGUE] + 44);
        Scheduler.later(level, strike - 4, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_VES_FUGUE.get(), 2.6F);
        });
        Vec3 c = position();
        float a0 = random.nextFloat() * 360.0F;
        int arms = combatPhase() >= 3 ? 5 : 4;
        float turn = random.nextBoolean() ? 14.0F : -14.0F;
        for (int step = 0; step < 6; step++) {                            // les lignes tournent d'un cran a chaque mesure
            for (int k = 0; k < arms; k++) {
                float yaw = a0 + k * 360.0F / arms + step * turn;
                int d = strike + step * 9;
                hazard(level, DungeonHazardEntity.LINE, DungeonHazardEntity.VES_FUGUE, c, 20.0F, d + 12, d, 0.75).facing(yaw).effects(0.3, 0);
            }
        }
        playAnim(VesperalAnims.FUGUE);
        for (int t = 1; t < 3; t++) Scheduler.later(level, t * 18, () -> {
            if (isAlive()) playAnim(VesperalAnims.FUGUE);
        });
    }

    private void notes(ServerLevel level) {
        int strike = VesperalAnims.STRIKE_TICKS[VesperalAnims.NOTES];
        sound(DungeonBossRegistry.SND_VES_NOTES.get(), 2.4F);
        playThen(level, VesperalAnims.NOTES, () -> soul(level, organ(1.0F), 20, 0.8));
        List<Vec3> spots = new ArrayList<>();
        for (ServerPlayer pl : foes(level, 32)) {
            spots.add(pl.position());
            for (int i = 0; i < 3; i++) spots.add(pl.position().add(random.nextGaussian() * 3.0, 0, random.nextGaussian() * 3.0));
        }
        if (spots.isEmpty()) spots.add(aim());
        for (int i = 0; i < 8 + 3 * combatPhase(); i++) spots.add(randomSpot(3));
        for (int i = 0; i < spots.size(); i++) {
            int d = strike + 6 + 3 * i;
            hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.VES_NOTE, ground(level, spots.get(i)), 1.5F, d + 14, d, 0.8).effects(0.25, 0);
        }
    }

    private void diesIrae(ServerLevel level) {
        int strike = VesperalAnims.STRIKE_TICKS[VesperalAnims.DIES_IRAE];
        int boom = strike + 34;
        immobile(boom + 10);
        warn(level, "Dies irae ! Abritez-vous dans la lumière des cierges !");
        Vec3 home = home();
        List<Vec3> safe = new ArrayList<>();
        double a0 = random.nextDouble() * Math.PI * 2;
        int n = combatPhase() >= 4 ? 2 : 3;
        for (int i = 0; i < n; i++) {
            double a = a0 + i * Math.PI * 2 / n + random.nextGaussian() * 0.3;
            double r = 7.0 + random.nextDouble() * 5.0;
            Vec3 s = ground(level, new Vec3(home.x + Math.cos(a) * r, getY(), home.z + Math.sin(a) * r));
            safe.add(s);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.VES_CIERGES, s, 2.6F, boom + 16, 0, 0);
            level.sendParticles(ParticleTypes.SMALL_FLAME, s.x, s.y + 0.4, s.z, 16, 1.4, 0.1, 1.4, 0.01);
        }
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.VES_DIES, ground(level, position()), 24.0F, boom + 14, boom, 0);
        Scheduler.later(level, 6, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_VES_HOWL.get(), 2.6F);
        });
        Scheduler.later(level, boom - 8, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_VES_DIES.get(), 3.0F);
        });
        playAnim(VesperalAnims.DIES_IRAE);
        Scheduler.later(level, boom, () -> {
            if (!isAlive()) return;
            for (ServerPlayer pl : foes(level, 30)) {
                boolean sheltered = safe.stream().anyMatch(s -> Math.hypot(pl.getX() - s.x, pl.getZ() - s.z) <= 2.7);
                if (sheltered) continue;
                hitCircle(pl.position(), 0.3, 1.9 * damageMultiplier(), e -> knock(e, 0.4, 0.5));
                soul(level, pl.position().add(0, 1, 0), 10, 0.4);
            }
            Vec3 c = position();
            for (int i = 0; i < 40; i++) {
                double a = random.nextDouble() * Math.PI * 2, r = random.nextDouble() * 20;
                level.sendParticles(p(GLINT, LILAC), c.x + Math.cos(a) * r, c.y + 0.3, c.z + Math.sin(a) * r, 1, 0.1, 0.4, 0.1, 0.02);
            }
        });
    }

    private void requiem(ServerLevel level) {
        if (requiemStart >= 0) return;
        immobile(VesperalAnims.LENGTH_TICKS[VesperalAnims.REQUIEM]);
        Scheduler.later(level, 4, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_VES_HOWL.get(), 2.6F);
        });
        Scheduler.later(level, VesperalAnims.STRIKE_TICKS[VesperalAnims.REQUIEM] - 6, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_VES_REQUIEM.get(), 3.0F);
        });
        playThen(level, VesperalAnims.REQUIEM, () -> startRequiem(level));
    }

    private void startRequiem(ServerLevel level) {
        requiemStart = tickCount;
        verse = 0;
        setBarShield(true);
        warn(level, "Le grand requiem commence ! Écoutez l'orgue, puis rejouez sa mélodie !");
        Vec3 home = home();
        double a0 = random.nextDouble() * Math.PI * 2;
        for (int i = 0; i < 4; i++) {
            double a = a0 + i * Math.PI / 2;
            Vec3 at = ground(level, new Vec3(home.x + Math.cos(a) * 9.0, getY(), home.z + Math.sin(a) * 9.0));
            DungeonWeakPoint wp = new DungeonWeakPoint(DungeonBossRegistry.WEAK_POINT_PIPE.get(), level);
            wp.setup(this, DungeonWeakPoint.ORGAN_PIPE, 9999);             // on ne le brise pas : on en joue
            wp.setPos(at.x, at.y, at.z);
            wp.setYRot((float) (a * Mth.RAD_TO_DEG) + 90.0F);
            wp.setGuarded(true);
            level.addFreshEntity(wp);
            pipes.add(wp);
            int k = i;
            Scheduler.later(level, 4 + k * 5, () -> {
                soundAt(at, DungeonBossRegistry.SND_VES_PILLAR.get(), 1.6F, 0.8F + k * 0.08F);
                bones(level, at, 14, 0.8);
                soul(level, at.add(0, 2.6, 0), 10, 0.4);
            });
        }
        newPhrase(level, true);
    }

    /** Nouvelle phrase (ou la meme apres une fausse note) : 3, 4 puis 5 notes. */
    private void newPhrase(ServerLevel level, boolean fresh) {
        if (fresh) {
            melody.clear();
            int len = 3 + verse;
            int last = -1;
            for (int i = 0; i < len; i++) {
                int n;
                do n = random.nextInt(4); while (n == last);
                melody.add(n);
                last = n;
            }
        }
        played = 0;
        answerStart = -1;
        showStart = tickCount + 30;
    }

    /** Un tuyau chante sa note (ouvert, ame qui monte, onde de lumiere). */
    private void sing(ServerLevel level, int i, float vol) {
        DungeonWeakPoint w = pipes.get(i);
        Vec3 top = w.position().add(0, 2.7, 0);
        soundAt(top, DungeonBossRegistry.SND_VES_NOTE.get(), vol, PIPE_PITCH[i]);
        level.playSound(null, top.x, top.y, top.z, SoundEvents.NOTE_BLOCK_BELL.value(), SoundSource.HOSTILE, 1.2F, PIPE_PITCH[i]);
        soul(level, top, 14, 0.35);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.VES_CIERGES, ground(level, w.position()), 2.2F, NOTE_TICKS + 4, 0, 0);
    }

    /** Pendant le requiem : l'orgue montre la phrase, puis attend la reponse des joueurs ; notes qui tombent ; fin du temps. */
    @Override
    protected void bossTick(ServerLevel level) {
        if (requiemStart < 0) return;
        int t = tickCount - requiemStart;
        pipes.removeIf(w -> w.isRemoved() || w.broken());
        if (pipes.size() < 4) return;
        if (showStart >= 0 && tickCount >= showStart) {                   // l'orgue joue la phrase, tuyau par tuyau
            int k = tickCount - showStart, note = k / (NOTE_TICKS + 6), in = k % (NOTE_TICKS + 6);
            for (int i = 0; i < 4; i++) {
                boolean open = note < melody.size() && melody.get(note) == i && in < NOTE_TICKS;
                if (open == pipes.get(i).guarded()) pipes.get(i).setGuarded(!open);
            }
            if (note < melody.size() && in == 0) {
                sing(level, melody.get(note), 2.2F);
                playAnim(VesperalAnims.NOTES);
            }
            if (note >= melody.size()) {                                   // a vous : tous les tuyaux s'ouvrent
                showStart = -1;
                answerStart = tickCount;
                for (DungeonWeakPoint w : pipes) w.setGuarded(false);
                warn(level, "À vous ! Rejouez la mélodie (" + melody.size() + " notes)");
                soundAt(position().add(0, 3, 0), DungeonBossRegistry.SND_VES_CHORD.get(), 1.4F, 1.3F);
            }
        }
        if (answerStart >= 0 && tickCount - answerStart >= ANSWER_TICKS) wrongNote(level, null);
        if (t % 3 == 0) {
            Vec3 org = organ(1.0F);
            for (DungeonWeakPoint w : pipes) {
                if (w.guarded()) continue;
                Vec3 top = w.position().add(0, 2.7, 0);
                double k = random.nextDouble();
                Vec3 q = top.lerp(org, k).add(0, Math.sin(k * Math.PI) * 1.4, 0);
                level.sendParticles(p(GLINT, LILAC), q.x, q.y, q.z, 1, 0.05, 0.05, 0.05, 0.0);
            }
        }
        if (t > 40 && t % 120 == 0 && !busy()) {                          // les morts chantent : notes sous chaque joueur
            sound(DungeonBossRegistry.SND_VES_NOTES.get(), 1.8F);
            for (ServerPlayer pl : foes(level, 32)) hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.VES_NOTE, ground(level, pl.position()),
                    1.6F, 36, 22, 0.8).effects(0.25, 0);
        }
        if (requiemStart >= 0 && t >= REQUIEM_TICKS) finale(level);
    }

    /** Fausse note (ou trop lent) : le choeur punit, l'orgue rejoue la phrase. */
    private void wrongNote(ServerLevel level, @Nullable DungeonWeakPoint at) {
        warn(level, at == null ? "Trop lent ! L'orgue reprend la phrase." : "Fausse note ! L'orgue reprend la phrase.");
        for (DungeonWeakPoint w : pipes) w.setGuarded(true);
        Vec3 c = at != null ? at.position() : position();
        sound(DungeonBossRegistry.SND_VES_HOWL.get(), 2.2F);
        hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.VES_ACCORD, ground(level, c), 7.0F, 30, 18, 0.9).effects(0.5, 0);
        for (ServerPlayer pl : foes(level, 32)) hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.VES_NOTE, ground(level, pl.position()),
                1.6F, 34, 20, 0.8).effects(0.25, 0);
        newPhrase(level, false);
    }

    /** Vitrine : le figurant va frapper le prochain tuyau de la phrase. */
    @Override
    public @Nullable Vec3 actorSpot() {
        if (requiemStart < 0 || pipes.size() < 4) return null;
        if (answerStart < 0 || played >= melody.size()) return null;      // il ecoute sur place
        DungeonWeakPoint w = pipes.get(melody.get(played));
        Vec3 d = position().subtract(w.position()).multiply(1, 0, 1).normalize();
        return w.position().add(d.scale(1.5));
    }

    /** Temps ecoule : le requiem s'acheve en une onde qui balaie la rotonde (a sauter) et il reprend des forces. */
    private void finale(ServerLevel level) {
        warn(level, "Le requiem s'achève !");
        sound(DungeonBossRegistry.SND_VES_FINALE.get(), 3.0F);
        sound(DungeonBossRegistry.SND_VES_HOWL.get(), 3.0F);
        playAnim(VesperalAnims.ACCORD);
        hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.VES_REQUIEM, position(), 24.0F, 50, 34, 2.2).effects(0.8, 40);
        heal(getMaxHealth() * 0.08F);
        for (DungeonWeakPoint w : List.copyOf(pipes)) w.shatter(level);
        endRequiem();
    }

    private void endRequiem() {
        requiemStart = -1;
        showStart = -1;
        answerStart = -1;
        pipes.clear();
        setBarShield(false);
    }

    /** Un joueur frappe un tuyau ouvert : il joue sa note ; juste, la phrase avance ; fausse, l'orgue se fache. */
    @Override
    public void weakPointHit(ServerLevel level, DungeonWeakPoint wp, ServerPlayer by) {
        int i = pipes.indexOf(wp);
        if (i < 0 || requiemStart < 0 || answerStart < 0) return;
        sing(level, i, 2.0F);
        if (melody.get(played) != i) {
            wrongNote(level, wp);
            return;
        }
        played++;
        if (played < melody.size()) return;
        verse++;                                                          // phrase rejouee : le requiem vacille
        answerStart = -1;
        for (DungeonWeakPoint w : pipes) w.setGuarded(true);
        sound(DungeonBossRegistry.SND_VES_RASP.get(), 2.4F);
        playAnim(VesperalAnims.DEGATS);
        soul(level, heart(1.0F), 30, 0.8);
        if (verse < 3) {
            warn(level, "La phrase est juste : le requiem vacille ! (" + verse + "/3)");
            newPhrase(level, true);
            showStart = tickCount + 50;
            return;
        }
        for (DungeonWeakPoint w : List.copyOf(pipes)) w.shatter(level);
        endRequiem();                                                    // trois phrases justes : il s'effondre
        warn(level, "Le requiem se brise : Vespéral s'effondre !");
        immobile(60);
        expose(120);
        bones(level, position(), 20, 1.2);
    }

    @Override
    public void weakPointBroken(ServerLevel level, DungeonWeakPoint wp, @Nullable ServerPlayer by) {
        Vec3 c = wp.position().add(0, 2.0, 0);
        soundAt(c, DungeonBossRegistry.SND_VES_PIPE_BREAK.get(), 2.2F, 1.0F);
        level.sendParticles(p(SHARD, 0xB08A4A), c.x, c.y, c.z, 18, 0.4, 0.8, 0.4, 0.25);
        soul(level, c.add(0, 0.6, 0), 24, 0.5);
    }

    @Override
    public void hazardEvent(ServerLevel level, DungeonHazardEntity h, int event, int step) {
        Vec3 c = h.position();
        if (event == DungeonHazardEntity.EV_STRIKE && h.style() == DungeonHazardEntity.VES_GLAS) {
            soundAt(c, DungeonBossRegistry.SND_VES_PILLAR.get(), 1.9F, 0.9F + random.nextFloat() * 0.2F);
            soul(level, c.add(0, 0.8, 0), 16, 0.7);
            bones(level, c, 8, 0.9);
        } else if (event == DungeonHazardEntity.EV_STRIKE && h.style() == DungeonHazardEntity.VES_NOTE) {
            if (random.nextInt(2) == 0) soundAt(c, DungeonBossRegistry.SND_VES_NOTE.get(), 1.2F, 0.8F + random.nextFloat() * 0.5F);
            level.sendParticles(p(GLINT, LILAC), c.x, c.y + 0.4, c.z, 6, 0.4, 0.3, 0.4, 0.04);
        } else if (event == DungeonHazardEntity.EV_STRIKE && h.style() == DungeonHazardEntity.VES_FUGUE && step == 0) {
            if (random.nextInt(3) == 0) soundAt(c, DungeonBossRegistry.SND_VES_NOTE.get(), 1.0F, 1.3F + random.nextFloat() * 0.3F);
        } else if (event == DungeonHazardEntity.EV_STRIKE && (h.style() == DungeonHazardEntity.VES_REQUIEM || h.style() == DungeonHazardEntity.VES_ACCORD)
                && step % 6 == 0) {
            double r = h.radius() * Math.min(1.0, step / (double) Math.max(1, h.delay()));
            for (int i = 0; i < 10; i++) {
                double a = random.nextDouble() * Math.PI * 2;
                level.sendParticles(p(GLINT, LILAC), c.x + Math.cos(a) * r, c.y + 0.4, c.z + Math.sin(a) * r, 1, 0.2, 0.2, 0.2, 0.02);
            }
        } else if (event == DungeonHazardEntity.EV_PULSE && h.style() == DungeonHazardEntity.VES_FUMEE) {
            smoke(level, c.add(0, 0.4, 0), 5, h.radius() * 0.5);
        }
    }

    @Override
    protected void onPhaseChange(ServerLevel level, int phase) {
        super.onPhaseChange(level, phase);
        if (phase >= 3 && requiemStart < 0) Scheduler.later(level, 20, () -> {
            if (isAlive() && requiemStart < 0) forceMove(level, "requiem");
        });
    }

    // ------------------------------------------------------------------------------------------ reactions, sons

    /** Pendant le requiem, la musique le garde : les coups se perdent dans son ame. */
    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        if (requiemStart >= 0 && !source.is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY)) {
            Vec3 at = source.getSourcePosition() != null ? source.getSourcePosition() : position().add(0, 2, 0);
            Vec3 c = position().add(0, 2.0, 0).lerp(at, 0.3);
            level.sendParticles(p(SPARK, LILAC), c.x, c.y, c.z, 6, 0.3, 0.3, 0.3, 0.04);
            if (tickCount % 4 == 0) level.playSound(null, c.x, c.y, c.z, SoundEvents.AMETHYST_BLOCK_HIT, SoundSource.HOSTILE, 0.9F, 0.6F);
            return false;
        }
        return super.hurtServer(level, source, amount);
    }

    @Override
    public void die(DamageSource source) {
        if (level() instanceof ServerLevel sl) {
            for (DungeonWeakPoint w : List.copyOf(pipes)) w.shatter(sl);
            hazard(sl, DungeonHazardEntity.VISUAL, DungeonHazardEntity.VES_FUMEE, position(), 4.0F, 160, 0, 0);
            soul(sl, position().add(0, 2.2, 0), 40, 1.0);
            bones(sl, position(), 30, 1.4);
        }
        endRequiem();
        super.die(source);
    }

    @Override
    public void tick() {
        super.tick();
        if (this.level().isClientSide()) DungeonBossFx.vesperalTick(this);
    }

    public boolean singing() {
        return barShielded();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(DungeonBossRegistry.SND_VES_STEP.get(), 0.7F, 0.9F + random.nextFloat() * 0.2F);
    }

    @Override
    protected @Nullable SoundEvent getAmbientSound() {
        return DungeonBossRegistry.SND_VES_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 160;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return DungeonBossRegistry.SND_VES_RASP.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return DungeonBossRegistry.SND_VES_DEATH.get();
    }
}
