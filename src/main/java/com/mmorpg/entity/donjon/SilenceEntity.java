package com.mmorpg.entity.donjon;

import com.mmorpg.server.Scheduler;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.DUST;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.GLINT;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Le Coeur du Silence : boss de la Cite du Silence (« personne ne parle dans la cite engloutie sous la roche »). La gardienne de
 * la cite : haute silhouette voilee d'un linceul de pierre, masque lisse a la bouche cousue, poitrine ouverte en reliquaire ou
 * bat un coeur de cristal, aureole de fer brise ou pendent des cloches muettes.
 * <ul>
 *   <li>Frappe (au contact) : elle abat sa longue main de pierre, le sol se fend.</li>
 *   <li>Cri muet : un cri sans son, en cone ; l'air se plisse, repousse et ralentit.</li>
 *   <li>Echos : elle frappe des mains, une onde d'echo s'eleve sous chaque joueur (a sauter).</li>
 *   <li>Battement (phase 2) : elle serre son coeur, trois battements, trois ondes de plus en plus larges (a sauter).</li>
 *   <li>Mains (phase 2) : elle appuie les mains vers le sol, des mains de pierre jaillissent sous les joueurs.</li>
 *   <li>Chape (phase 3) : un geste de l'index, des cloches de silence tombent et etouffent le sol (ralentit, blesse).</li>
 *   <li>Le labyrinthe d'echos (phases 2 a 4) : agenouillee au centre, repliee sur son coeur, intouchable de loin. Trois murs
 *       d'echo circulaires se dressent autour d'elle, chacun avec une seule breche ; ils sont invisibles, seul son battement
 *       (toutes les deux secondes) les revele un instant. Toucher un mur : il repousse et blesse. Atteindre le coeur et le
 *       frapper : son cri rejette tout le monde hors du labyrinthe, qui se reforme avec d'autres breches. Trois coups : il
 *       s'effondre, elle est exposee. Trop long : le grand silence (onde et soin).</li>
 * </ul>
 */
public class SilenceEntity extends DungeonBoss {
    public static final float RENDER_SCALE = 1.15F;
    /** Couleurs : sarcelle des echos, blanc de l'eclat, pierre pale, bronze verdi. */
    public static final int TEAL = 0x3CC8BC, WHITE = 0xD6FFF8, STONE = 0xB0B4AC, BRONZE = 0x96703A;
    private static final AnimSet ANIMS = new AnimSet(SilenceAnims.LENGTH_TICKS, SilenceAnims.STRIKE_TICKS, SilenceAnims.LOOPING, SilenceAnims.HOLD,
            SilenceAnims.FRAPPE, SilenceAnims.MORT, SilenceAnims.EVEIL);
    private static final Map<String, String> LABELS = Map.of("frappe", "Main de pierre", "cri_muet", "Cri muet", "echos", "Échos",
            "battement", "Battement", "mains", "Mains de la cité", "chape", "Chape de silence", "labyrinthe", "Le labyrinthe d'échos");
    public static final int MAZE_TICKS = 20 * 55, HEART_HITS = 3, PULSE = 40;
    /** Rayons des trois murs (du dehors vers le centre), demi-largeur d'une breche (degres), rayon ou l'on peut frapper le coeur. */
    public static final float[] RINGS = {16.0F, 11.0F, 6.0F};
    public static final float GAP = 17.0F, HEART_R = 3.6F, OUT_R = 19.0F;
    private int mazeStart = -1, hits, actorHitCd, actorBumps;
    private final float[] gaps = new float[3];
    private Vec3 center = Vec3.ZERO;
    private final Map<UUID, Integer> lastHit = new HashMap<>();
    private final Map<UUID, Double> lastR = new HashMap<>();
    private final Map<UUID, Integer> lastBump = new HashMap<>();
    private final DungeonHazardEntity[] walls = new DungeonHazardEntity[3];
    private @Nullable DungeonHazardEntity pulse;

    public SilenceEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "silence");
    }

    @Override
    protected AnimSet animSet() {
        return ANIMS;
    }

    @Override
    protected int hurtAnim() {
        return SilenceAnims.DEGATS;
    }

    @Override
    public @Nullable String moveLabel(String id) {
        return LABELS.get(id);
    }

    // ------------------------------------------------------------------------------------------ points du corps (monde)

    /** Le coeur de cristal, dans la poitrine ouverte (modele : y 48 px). */
    public Vec3 heart(float partial) {
        return local(partial, 0.55, 0, 48 * RENDER_SCALE / 16.0);
    }

    /** Le masque. */
    public Vec3 mask(float partial) {
        return local(partial, 0.5, 0, 63 * RENDER_SCALE / 16.0);
    }

    /** L'aureole de cloches, derriere la tete. */
    public Vec3 bells(float partial) {
        return local(partial, -0.7, 0, 70 * RENDER_SCALE / 16.0);
    }

    /** Ourlet de la robe. */
    public Vec3 hem(float partial) {
        return local(partial, 0, 0, 0.2);
    }

    private Vec3 front(double dist) {
        return position().add(facing().scale(dist));
    }

    private Vec3 home() {
        return hasHome() ? Vec3.atBottomCenterOf(getHomePosition()) : position();
    }

    private static Vec3 rotY(Vec3 d, double deg) {
        double a = Math.toRadians(deg), c = Math.cos(a), s = Math.sin(a);
        return new Vec3(d.x * c - d.z * s, 0, d.x * s + d.z * c);
    }

    private static float yawOf(Vec3 d) {
        return (float) (Mth.atan2(-d.x, d.z) * Mth.RAD_TO_DEG);
    }

    /** Direction d'un lacet (meme convention que facing()). */
    public static Vec3 dirOf(double yawDeg) {
        double a = Math.toRadians(yawDeg);
        return new Vec3(-Math.sin(a), 0, Math.cos(a));
    }

    private static double angDiff(double a, double b) {
        return Math.abs(Mth.wrapDegrees(a - b));
    }

    private void face(Vec3 at) {
        float yaw = yawOf(at.subtract(position()));
        setYRot(yaw);
        yBodyRot = yaw;
        yHeadRot = yaw;
    }

    static void echo(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(p(GLINT, TEAL), at.x, at.y, at.z, n, spread, spread * 0.6, spread, 0.04);
        level.sendParticles(p(DUST, WHITE), at.x, at.y, at.z, Math.max(1, n / 2), spread, spread * 0.6, spread, 0.02);
    }

    static void dust(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(p(DUST, STONE), at.x, at.y, at.z, n, spread, spread * 0.4, spread, 0.06);
        level.sendParticles(ParticleTypes.POOF, at.x, at.y, at.z, Math.max(1, n / 3), spread, spread * 0.3, spread, 0.02);
    }

    private boolean isActor(LivingEntity e) {
        return e.entityTags().contains(ACTOR_TAG);
    }

    /** Vitrine filmee (la cible est sous la camera). */
    private boolean showcase() {
        return Boolean.getBoolean("mmorpg.donjon.frames") || getTarget() instanceof net.minecraft.world.entity.decoration.ArmorStand;
    }

    // ------------------------------------------------------------------------------------------ entree en scene

    /** Agenouillee dans son linceul, elle se redresse, le coeur s'allume battement apres battement ; « chut » : onde de silence. */
    @Override
    protected void onSpawnAnim(ServerLevel level) {
        int strike = SilenceAnims.STRIKE_TICKS[SilenceAnims.EVEIL];
        sound(DungeonBossRegistry.SND_SIL_WAKE.get(), 3.0F);
        for (int t : new int[]{12, 30, 44, 56, strike}) {
            Scheduler.later(level, t, () -> {
                if (!isAlive()) return;
                hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.SIL_COEUR, ground(level, position()), 1.0F, 14, 0, 0);
                echo(level, heart(1.0F), 8, 0.3);
            });
        }
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            sound(DungeonBossRegistry.SND_SIL_ROAR.get(), 3.0F);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.SIL_ONDE, ground(level, position()), 12.0F, 34, 26, 0);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.SIL_ONDE, ground(level, position()), 7.0F, 30, 22, 0);
            echo(level, mask(1.0F), 20, 0.4);
        });
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void defineMoves(List<Move> out) {
        move(out, "frappe", SilenceAnims.FRAPPE, 70, 1, 0, 6.0, this::frappe);
        move(out, "cri_muet", SilenceAnims.CRI_MUET, 150, 1, 0, 11.0, this::criMuet);
        move(out, "echos", SilenceAnims.ECHOS, 180, 1, 0, 26, this::echos);
        move(out, "battement", SilenceAnims.BATTEMENT, 240, 2, 0, 16, this::battement);
        move(out, "mains", SilenceAnims.MAINS, 240, 2, 0, 24, this::mains);
        move(out, "chape", SilenceAnims.CHAPE, 260, 3, 0, 24, this::chape);
        move(out, "labyrinthe", SilenceAnims.COCON, 900, 2, 0, 40, this::labyrinthe);
    }

    @Override
    protected double preferredDistance() {
        return 0;
    }

    /** Elle abat sa longue main de pierre devant elle : le sol se fend. */
    private void frappe(ServerLevel level) {
        int strike = SilenceAnims.STRIKE_TICKS[SilenceAnims.FRAPPE];
        immobile(SilenceAnims.LENGTH_TICKS[SilenceAnims.FRAPPE] + 4);
        hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.SIL_FRAPPE, front(3.0), 3.6F, strike + 22, strike, 1.4).facing(getYRot()).effects(0.4, 0);
        playAnim(SilenceAnims.FRAPPE);
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            sound(DungeonBossRegistry.SND_SIL_SLAM.get(), 2.8F);
            dust(level, front(3.0).add(0, 0.3, 0), 18, 1.0);
        });
    }

    /** Cri muet : la tete rejetee, un cri sans son ; un cone ou l'air se plisse, repousse et ralentit. */
    private void criMuet(ServerLevel level) {
        int strike = SilenceAnims.STRIKE_TICKS[SilenceAnims.CRI_MUET];
        LivingEntity t = getTarget();
        if (t != null) face(t.position());
        immobile(SilenceAnims.LENGTH_TICKS[SilenceAnims.CRI_MUET] + 4);
        float yaw = getYRot();
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.SIL_CRI, ground(level, position()), 11.0F, strike + 22, strike, 0).facing(yaw);
        playAnim(SilenceAnims.CRI_MUET);
        Scheduler.later(level, strike - 2, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_SIL_SCREAM.get(), 3.0F);
        });
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            Vec3 dir = dirOf(yaw);
            for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(12), e -> e != this && e.isAlive() && !isActor(e))) {
                Vec3 d = e.position().subtract(position()).multiply(1, 0, 1);
                double len = d.length();
                if (len > 11.5 || len < 0.1) continue;
                if (d.normalize().dot(dir) < Math.cos(Math.toRadians(38))) continue;
                com.mmorpg.combat.RpgCombat.mobHit(this, e, 1.0 * damageMultiplier());
                Vec3 push = d.normalize().scale(1.8);
                e.push(push.x, 0.35, push.z);
                e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 60, 1), this);
                e.needsSync = true;
            }
            for (int k = 0; k < 5; k++) echo(level, position().add(dir.scale(2 + k * 2)).add(0, 1.5, 0), 6, 0.5 + k * 0.3);
        });
    }

    /** Echos : elle frappe des mains ; une onde d'echo s'eleve sous chaque joueur (a sauter), d'autres autour d'elle. */
    private void echos(ServerLevel level) {
        int strike = SilenceAnims.STRIKE_TICKS[SilenceAnims.ECHOS];
        immobile(SilenceAnims.LENGTH_TICKS[SilenceAnims.ECHOS] + 6);
        playAnim(SilenceAnims.ECHOS);
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            sound(DungeonBossRegistry.SND_SIL_CLAP.get(), 3.0F);
            echo(level, front(1.2).add(0, 3.6, 0), 16, 0.3);
            int k = 0;
            for (LivingEntity e : actors(level, 28)) {
                hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.SIL_ONDE, ground(level, e.position()), 5.0F, 30 + k * 6, 16 + k * 6, 1.1).effects(0.3, 20);
                k++;
            }
            int n = combatPhase() >= 3 ? 4 : 3;
            for (int i = 0; i < n; i++) {
                Vec3 q = position().add(rotY(facing(), (i - (n - 1) / 2.0) * 50 + random.nextFloat() * 14).scale(5 + random.nextDouble() * 4));
                hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.SIL_ONDE, ground(level, q), 5.0F, 34 + i * 6, 20 + i * 6, 1.1).effects(0.3, 20);
            }
        });
    }

    /** Battement : elle serre son coeur ; trois battements, trois ondes de plus en plus larges (a sauter). */
    private void battement(ServerLevel level) {
        immobile(SilenceAnims.LENGTH_TICKS[SilenceAnims.BATTEMENT] + 6);
        playAnim(SilenceAnims.BATTEMENT);
        int[] beats = {12, 20, 28};
        for (int i = 0; i < beats.length; i++) {
            int ii = i;
            Scheduler.later(level, beats[i], () -> {
                if (!isAlive()) return;
                sound(DungeonBossRegistry.SND_SIL_BEAT.get(), 3.0F);
                hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.SIL_BATTEMENT, ground(level, position()), 9.0F + ii * 3.5F, 34, 22, 1.0).effects(0.4, 0);
                hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.SIL_COEUR, ground(level, position()), 1.0F, 12, 0, 0);
                echo(level, heart(1.0F), 10, 0.3);
            });
        }
    }

    /** Mains de la cite : elle appuie les mains vers le sol ; des mains de pierre jaillissent sous les joueurs. */
    private void mains(ServerLevel level) {
        int strike = SilenceAnims.STRIKE_TICKS[SilenceAnims.MAINS];
        immobile(SilenceAnims.LENGTH_TICKS[SilenceAnims.MAINS] + 6);
        playAnim(SilenceAnims.MAINS);
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            sound(DungeonBossRegistry.SND_SIL_HANDS.get(), 3.0F);
            dust(level, front(1.5).add(0, 0.2, 0), 20, 1.2);
            int d = 22;
            for (LivingEntity e : actors(level, 28))
                hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.SIL_MAIN, ground(level, e.position()), 2.2F, d + 28, d, 1.3).effects(0.9, 0);
            int n = combatPhase() >= 3 ? 6 : 4;
            for (int k = 0; k < n; k++) {
                Vec3 q = position().add(rotY(new Vec3(0, 0, 1), k * 360.0 / n + random.nextFloat() * 30).scale(4 + random.nextDouble() * 5));
                hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.SIL_MAIN, ground(level, q), 2.2F, d + 28 + k * 3, d + k * 3, 1.3).effects(0.9, 0);
            }
        });
    }

    /** Chape de silence : d'un geste de l'index, des cloches de silence tombent sous les joueurs et etouffent le sol. */
    private void chape(ServerLevel level) {
        int strike = SilenceAnims.STRIKE_TICKS[SilenceAnims.CHAPE];
        immobile(SilenceAnims.LENGTH_TICKS[SilenceAnims.CHAPE] + 6);
        playAnim(SilenceAnims.CHAPE);
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            sound(DungeonBossRegistry.SND_SIL_BELL.get(), 3.0F);
            for (LivingEntity e : actors(level, 28))
                hazard(level, DungeonHazardEntity.POOL, DungeonHazardEntity.SIL_CHAPE, ground(level, e.position()), 3.2F, 120, 20, 0.5).effects(0, 40);
            for (int k = 0; k < 2; k++) {
                Vec3 q = position().add(rotY(facing(), (k == 0 ? -1 : 1) * (30 + random.nextFloat() * 25)).scale(5 + random.nextDouble() * 3));
                hazard(level, DungeonHazardEntity.POOL, DungeonHazardEntity.SIL_CHAPE, ground(level, q), 3.2F, 120, 20, 0.5).effects(0, 40);
            }
        });
    }

    // ------------------------------------------------------------------------------------------ le labyrinthe d'echos

    private void labyrinthe(ServerLevel level) {
        if (mazeStart >= 0) return;
        immobile(SilenceAnims.LENGTH_TICKS[SilenceAnims.COCON] * 2);
        sound(DungeonBossRegistry.SND_SIL_MAZE.get(), 3.0F);
        warn(level, "Le labyrinthe d'échos se dresse ! Suivez son battement pour trouver les brèches et frapper son cœur !");
        playAnim(SilenceAnims.COCON);
        Scheduler.later(level, 20, () -> {
            if (isAlive() && mazeStart < 0) startMaze(level);
        });
    }

    private void startMaze(ServerLevel level) {
        mazeStart = tickCount;
        hits = 0;
        actorBumps = 0;
        lastHit.clear();
        lastR.clear();
        center = home();
        setPos(center.x, center.y, center.z);
        setBarShield(true);
        immobile(MAZE_TICKS + 80);
        playAnim(SilenceAnims.COCON);
        buildRings(level);
        sound(DungeonBossRegistry.SND_SIL_MAZE.get(), 3.0F);
    }

    /** Trois murs, chacun avec une breche ; deux breches voisines jamais alignees (il faut tourner entre chaque mur). */
    private void buildRings(ServerLevel level) {
        discardAll();
        Vec3 g = ground(level, center);
        float a = random.nextFloat() * 360;
        for (int i = 0; i < RINGS.length; i++) {
            if (i > 0) a += (random.nextBoolean() ? 1 : -1) * (90 + random.nextFloat() * 70);
            gaps[i] = Mth.wrapDegrees(a);
            walls[i] = hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.SIL_MUR, g, RINGS[i], MAZE_TICKS + 60, 0, 0).facing(gaps[i]);
        }
        pulse = hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.SIL_PULSE, g, OUT_R + 1, MAZE_TICKS + 60, 0, 0);
    }

    private void discardAll() {
        for (int i = 0; i < walls.length; i++) {
            if (walls[i] != null) walls[i].discard();
            walls[i] = null;
        }
        if (pulse != null) pulse.discard();
        pulse = null;
    }

    private int mazeT() {
        return tickCount - mazeStart;
    }

    private void mazeTick(ServerLevel level) {
        int t = mazeT();
        setPos(center.x, center.y, center.z);
        setDeltaMovement(Vec3.ZERO);
        // le battement : revele les murs (onde qui part du coeur)
        if (pulse != null && (pulse.tickCount % PULSE) == 1) {
            soundAt(center, DungeonBossRegistry.SND_SIL_PULSE.get(), 3.0F, 1.0F);
            echo(level, heart(1.0F), 6, 0.2);
        }
        List<LivingEntity> who = level.getEntitiesOfClass(LivingEntity.class, new net.minecraft.world.phys.AABB(center, center).inflate(24, 8, 24),
                e -> e != this && e.isAlive() && (e instanceof ServerPlayer sp && !sp.isSpectator() || isActor(e)));
        for (LivingEntity e : who) {
            Vec3 d = e.position().subtract(center).multiply(1, 0, 1);
            double r = d.length();
            double ang = yawOf(d);
            Double pr = lastR.put(e.getUUID(), r);
            if (pr == null) continue;
            for (int i = 0; i < RINGS.length; i++) {
                double R = RINGS[i];
                boolean crossed = (pr - R) * (r - R) <= 0 || Math.abs(r - R) < 0.45;
                if (!crossed || angDiff(ang, gaps[i]) < GAP) continue;
                bump(level, e, d, pr >= R ? R + 0.8 : R - 0.8, ang);
                lastR.put(e.getUUID(), pr >= R ? R + 0.8 : R - 0.8);
                break;
            }
        }
        if (actorHitCd > 0) actorHitCd--;
        if (t >= MAZE_TICKS) grandSilence(level);
    }

    /** Un mur d'echo touche : il se montre, repousse et blesse. */
    private void bump(ServerLevel level, LivingEntity e, Vec3 d, double backR, double ang) {
        Vec3 dir = d.lengthSqr() < 0.01 ? dirOf(ang) : d.normalize();
        Vec3 back = center.add(dir.scale(backR));
        Vec3 hit = center.add(dir.scale((backR + (backR > d.length() ? -0.8 : 0.8))));
        if (isActor(e)) {
            e.snapTo(back.x, e.getY(), back.z, e.getYRot(), 0);
            actorBumps++;
        } else {
            e.teleportTo(back.x, e.getY(), back.z);
            Vec3 push = back.subtract(e.position()).multiply(1, 0, 1);
            Vec3 pv = (push.lengthSqr() < 0.01 ? dir.scale(backR > d.length() ? 1 : -1) : push.normalize()).scale(0.6);
            e.push(pv.x, 0.2, pv.z);
            e.needsSync = true;
        }
        Integer last = lastBump.get(e.getUUID());
        if (last == null || tickCount - last > 10) {
            lastBump.put(e.getUUID(), tickCount);
            if (!isActor(e)) com.mmorpg.combat.RpgCombat.mobHit(this, e, 0.4 * damageMultiplier());
            soundAt(hit, DungeonBossRegistry.SND_SIL_WALL.get(), 2.4F, 0.9F + random.nextFloat() * 0.2F);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.SIL_TOUCHE, ground(level, hit), (float) (backR > d.length() ? backR - 0.8 : backR + 0.8),
                    24, 0, 0).facing((float) ang);
            echo(level, hit.add(0, 1.2, 0), 10, 0.5);
        }
    }

    /** Le coeur est frappe : son cri rejette tout le monde hors du labyrinthe, qui se reforme avec d'autres breches. */
    private void heartStruck(ServerLevel level) {
        hits++;
        sound(DungeonBossRegistry.SND_SIL_HEART_HIT.get(), 3.0F);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.SIL_COEUR, ground(level, center), 2.0F, 20, 0, 0);
        echo(level, heart(1.0F), 30, 0.4);
        playAnim(SilenceAnims.DEGATS);
        Scheduler.later(level, 10, () -> {
            if (isAlive() && mazeStart >= 0) playAnim(SilenceAnims.COCON);
        });
        if (hits >= HEART_HITS) {
            collapse(level);
            return;
        }
        warn(level, "Le cœur est frappé ! (" + hits + "/" + HEART_HITS + ") Le labyrinthe se referme…");
        Scheduler.later(level, 6, () -> {
            if (!isAlive() || mazeStart < 0) return;
            sound(DungeonBossRegistry.SND_SIL_SCREAM.get(), 3.0F);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.SIL_ONDE, ground(level, center), OUT_R, 22, 16, 0);
            for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new net.minecraft.world.phys.AABB(center, center).inflate(OUT_R, 8, OUT_R),
                    e -> e != this && e.isAlive() && (e instanceof ServerPlayer sp && !sp.isSpectator() || isActor(e)))) {
                Vec3 d = e.position().subtract(center).multiply(1, 0, 1);
                Vec3 dir = d.lengthSqr() < 0.01 ? dirOf(random.nextFloat() * 360) : d.normalize();
                Vec3 out = center.add(dir.scale(OUT_R));
                echo(level, e.position().add(0, 1, 0), 12, 0.4);
                if (isActor(e)) e.snapTo(out.x, e.getY(), out.z, e.getYRot(), 0);
                else {
                    e.teleportTo(out.x, e.getY(), out.z);
                    e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 30, 1), this);
                }
                lastR.put(e.getUUID(), (double) OUT_R);
            }
            buildRings(level);
        });
    }

    /** Trois coups : le labyrinthe s'effondre, elle se fige, exposee. */
    private void collapse(ServerLevel level) {
        endMaze(level);
        warn(level, "Le labyrinthe s'effondre : le Cœur du Silence est exposé !");
        sound(DungeonBossRegistry.SND_SIL_FALL.get(), 3.0F);
        playAnim(SilenceAnims.DEGATS);
        immobile(160);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.SIL_CHUTE, ground(level, center), OUT_R, 40, 0, 0);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.SIL_COEUR, ground(level, center), 3.0F, 24, 0, 0);
        dust(level, center.add(0, 1, 0), 40, 2.0);
        expose(140);
    }

    /** Trop tard : le grand silence, une onde qui ecrase toute l'arene, et elle reprend des forces. */
    private void grandSilence(ServerLevel level) {
        warn(level, "Le grand silence tombe !");
        sound(DungeonBossRegistry.SND_SIL_SILENCE.get(), 3.0F);
        hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.SIL_BATTEMENT, ground(level, center), 22.0F, 50, 34, 2.0).effects(0.6, 60);
        heal(getMaxHealth() * 0.08F);
        endMaze(level);
    }

    private void endMaze(ServerLevel level) {
        mazeStart = -1;
        discardAll();
        setBarShield(false);
        release();
        stopAnim(SilenceAnims.COCON);
    }

    private @Nullable LivingEntity actor(ServerLevel sl) {
        return sl.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(40, 24, 40), e -> e.isAlive() && isActor(e)).stream().findFirst().orElse(null);
    }

    @Override
    public boolean showcaseStrike() {
        return mazeStart >= 0;
    }

    /** Vitrine : le figurant fonce d'abord droit au coeur (il se cogne au premier mur), puis longe chaque mur jusqu'a sa breche. */
    @Override
    public @Nullable Vec3 actorSpot() {
        if (mazeStart < 0 || !(level() instanceof ServerLevel sl)) return null;
        LivingEntity a = actor(sl);
        if (a == null) return center.add(dirOf(gaps[0] + 70).scale(OUT_R));
        Vec3 d = a.position().subtract(center).multiply(1, 0, 1);
        double r = d.length(), ang = yawOf(d);
        int k = -1;
        for (int i = 0; i < RINGS.length; i++) if (r > RINGS[i] - 0.3) {
            k = i;
            break;
        }
        if (k < 0) return center.add(dirOf(ang).scale(HEART_R - 1.0)).add(0, center.y - center.y, 0);
        if (actorBumps == 0) return center.add(dirOf(ang).scale(RINGS[k] - 1.5));         // premiere fois : tout droit, il se cogne
        double diff = Mth.wrapDegrees(gaps[k] - ang);
        double ring = RINGS[k] + 1.0;
        if (Math.abs(diff) > 4) {                                                        // il longe le mur jusqu'a la breche
            double step = Math.toDegrees(0.45 / ring) * 1.6;
            double na = ang + Math.signum(diff) * Math.min(Math.abs(diff), step);
            if (r > ring + 0.6) return center.add(dirOf(ang).scale(r - 0.45));
            return center.add(dirOf(na).scale(ring));
        }
        return center.add(dirOf(gaps[k]).scale(RINGS[k] - 1.6));                       // par la breche
    }

    @Override
    protected void onPhaseChange(ServerLevel level, int phase) {
        super.onPhaseChange(level, phase);
        if (phase >= 2 && mazeStart < 0) Scheduler.later(level, 20, () -> {
            if (isAlive() && mazeStart < 0) forceMove(level, "labyrinthe");
        });
    }

    @Override
    public void hazardEvent(ServerLevel level, DungeonHazardEntity h, int event, int step) {
        Vec3 c = h.position();
        if (event != DungeonHazardEntity.EV_STRIKE) return;
        switch (h.style()) {
            case DungeonHazardEntity.SIL_MAIN -> {
                dust(level, c.add(0, 0.5, 0), 14, 0.7);
                soundAt(c, DungeonBossRegistry.SND_SIL_HAND.get(), 2.4F, 0.9F + random.nextFloat() * 0.2F);
            }
            case DungeonHazardEntity.SIL_CHAPE -> {
                if (step > 1) return;
                echo(level, c.add(0, 0.5, 0), 16, 1.2);
                soundAt(c, DungeonBossRegistry.SND_SIL_BELL.get(), 2.0F, 0.8F + random.nextFloat() * 0.2F);
            }
            case DungeonHazardEntity.SIL_ONDE -> {
                if (step == 4) soundAt(c, DungeonBossRegistry.SND_SIL_ECHO.get(), 1.8F, 0.9F + random.nextFloat() * 0.2F);
            }
            case DungeonHazardEntity.SIL_FRAPPE -> echo(level, c.add(0, 0.3, 0), 12, 1.0);
            default -> {
            }
        }
    }

    @Override
    protected void bossTick(ServerLevel level) {
        if (mazeStart >= 0) mazeTick(level);
    }

    // ------------------------------------------------------------------------------------------ reactions, sons

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        if (mazeStart >= 0 && !source.is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY)) {
            Entity src = source.getEntity();
            if (src == null || mazeT() < 20) return false;
            LivingEntity a = showcase() ? actor(level) : null;
            Entity who = a != null ? a : src;
            boolean close = Math.hypot(who.getX() - center.x, who.getZ() - center.z) < HEART_R + 0.6;
            if (!close || (a != null && actorHitCd > 0)) {
                if (tickCount % 10 == 0 && !showcase()) soundAt(position().add(0, 2, 0), DungeonBossRegistry.SND_SIL_WALL.get(), 1.0F, 1.4F);
                return false;
            }
            UUID id = who.getUUID();
            Integer last = lastHit.get(id);
            if (last != null && tickCount - last < 12) return false;
            lastHit.put(id, tickCount);
            if (a != null) actorHitCd = 14;
            heartStruck(level);
            return false;
        }
        boolean hurt = super.hurtServer(level, source, amount);
        if (hurt && random.nextInt(3) == 0) echo(level, heart(1.0F), 4, 0.3);
        return hurt;
    }

    @Override
    public void die(DamageSource source) {
        if (level() instanceof ServerLevel sl) {
            echo(sl, heart(1.0F), 50, 0.6);
            dust(sl, position().add(0, 1.0, 0), 40, 1.6);
            if (mazeStart >= 0) endMaze(sl);
        }
        super.die(source);
    }

    @Override
    public void tick() {
        super.tick();
        if (this.level().isClientSide()) DungeonBossFx.silenceTick(this);
    }

    public boolean inMaze() {
        return barShielded();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(DungeonBossRegistry.SND_SIL_STEP.get(), 0.5F, 0.9F + random.nextFloat() * 0.2F);
    }

    @Override
    protected @Nullable SoundEvent getAmbientSound() {
        return DungeonBossRegistry.SND_SIL_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 160;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return random.nextInt(3) == 0 ? DungeonBossRegistry.SND_SIL_CRY.get() : DungeonBossRegistry.SND_SIL_HIT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return DungeonBossRegistry.SND_SIL_DEATH.get();
    }
}
