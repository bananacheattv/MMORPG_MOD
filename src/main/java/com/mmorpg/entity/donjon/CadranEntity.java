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

import java.util.List;
import java.util.Map;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.DUST;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.GLINT;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.SHARD;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Le Grand Cadran : boss de la Tour de l'Horloge (« chaque rouage est un piege, chaque heure une porte »). L'horloge maitresse de
 * la tour s'est remontee toute seule : automate d'horlogerie qui flotte, haute caisse de noyer cerclee de laiton, cadran d'email
 * aux yeux de braise, clocheton et cloche de bronze, grand engrenage dans le dos, balancier et poids d'horloge a coucou dessous ;
 * l'aiguille des heures en guise de lame, un sablier dans l'autre main.
 * <ul>
 *   <li>Aiguille (au contact) : il arme l'aiguille-lame et taille devant lui.</li>
 *   <li>Pendule : il se penche, le balancier fauche en eventail devant lui.</li>
 *   <li>Engrenages : trois roues dentees lancees en eventail roulent sur le sol.</li>
 *   <li>Carillon (phase 2) : la cloche sonne trois fois, trois ondes de son a sauter.</li>
 *   <li>Arret (phase 2) : il retourne le sablier, des cadrans figent le temps sous les joueurs.</li>
 *   <li>Rembobine (phase 3) : il fonce sur un joueur, frappe, puis le temps se rembobine et le ramene en arriere, frappant encore.</li>
 *   <li>L'heure juste (phases 2 a 4) : il monte au centre, invulnerable. Un cadran geant s'allume au sol avec ses deux aiguilles
 *       couchees ; au-dessus de lui, son cadran montre une heure. Il faut se placer a la pointe d'une aiguille et marcher le long
 *       du cadran pour la trainer jusqu'a cette heure (l'aiguille suit le joueur), puis l'autre. Les deux aiguilles a l'heure : le
 *       mecanisme se grippe, il est expose. Pendant ce temps la trotteuse balaie le sol (a sauter). A minuit (trop tard), les douze
 *       coups sonnent : onde et soin.</li>
 * </ul>
 */
public class CadranEntity extends DungeonBoss {
    public static final float RENDER_SCALE = 0.7F;
    /** Couleurs : laiton, ambre de la chaudiere, email ivoire, bleu du temps fige. */
    public static final int BRASS = 0xE8BA5A, AMBER = 0xFFA03C, IVORY = 0xF6EED6, TIME = 0x96D2FF, RED = 0xFF5A32;
    private static final AnimSet ANIMS = new AnimSet(CadranAnims.LENGTH_TICKS, CadranAnims.STRIKE_TICKS, CadranAnims.LOOPING, CadranAnims.HOLD,
            CadranAnims.AIGUILLE, CadranAnims.MORT, CadranAnims.EVEIL);
    private static final Map<String, String> LABELS = Map.of("aiguille", "Aiguille", "pendule", "Fauche du balancier", "engrenages", "Roues dentées",
            "carillon", "Carillon", "arret", "Temps figé", "rembobine", "Rembobinage", "cadran", "L'heure juste");
    public static final int CLOCK_TICKS = 20 * 50;
    /** Longueur des aiguilles couchees (blocs), rayon du cadran au sol. */
    public static final float HOUR_LEN = 9.0F, MINUTE_LEN = 12.5F, DIAL_R = 14.5F, SWEEP_LEN = 14.0F;
    private static final float GRAB = 2.8F, LOCK_DEG = 5.0F, DRAG_DEG = 2.2F;
    private int clockStart = -1;
    private Vec3 center = Vec3.ZERO;
    /** Angles des aiguilles du sol (degres, 0 = XII vers +z, sens horaire vu d'en haut), heure a atteindre. */
    private double angH, angM, goalH, goalM;
    private boolean lockH, lockM;
    private float sweep0, sweepSpeed;
    private @Nullable DungeonHazardEntity dial, handH, handM, goal, sweeper;

    public CadranEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "cadran");
    }

    @Override
    protected AnimSet animSet() {
        return ANIMS;
    }

    @Override
    protected int hurtAnim() {
        return CadranAnims.DEGATS;
    }

    @Override
    public @Nullable String moveLabel(String id) {
        return LABELS.get(id);
    }

    // ------------------------------------------------------------------------------------------ points du corps (monde)

    /** Centre du cadran (son visage). */
    public Vec3 face(float partial) {
        return local(partial, 0.45, 0, 3.3);
    }

    /** Cloche du clocheton. */
    public Vec3 bell(float partial) {
        return local(partial, 0.05, 0, 5.3);
    }

    /** Pointe de l'aiguille-lame. */
    public Vec3 blade(float partial) {
        return local(partial, 1.4, 1.4, 1.4);
    }

    /** Sablier (main gauche). */
    public Vec3 hourglass(float partial) {
        return local(partial, 0.3, -1.45, 1.8);
    }

    /** Ouies de la chaudiere (flancs de la caisse). */
    public Vec3 vents(float partial, int side) {
        return local(partial, 0, side * 1.1, 3.2);
    }

    /** Disque du balancier. */
    public Vec3 bob(float partial) {
        return local(partial, 0.05, 0, 0.4);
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

    private void face(Vec3 at) {
        float yaw = yawOf(at.subtract(position()));
        setYRot(yaw);
        yBodyRot = yaw;
        yHeadRot = yaw;
    }

    /** Direction d'un angle du cadran au sol (0 = XII vers +z, sens horaire vu d'en haut) : meme convention que le lacet. */
    public static Vec3 clockDir(double deg) {
        double a = Math.toRadians(deg);
        return new Vec3(-Math.sin(a), 0, Math.cos(a));
    }

    static void brass(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(p(GLINT, BRASS), at.x, at.y, at.z, n, spread, spread, spread, 0.05);
        level.sendParticles(p(SHARD, 0xB08A40), at.x, at.y, at.z, Math.max(1, n / 3), spread, spread, spread, 0.15);
    }

    static void embers(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(p(GLINT, AMBER), at.x, at.y, at.z, n, spread, spread, spread, 0.04);
    }

    static void frost(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(p(GLINT, TIME), at.x, at.y, at.z, n, spread, spread * 0.6, spread, 0.02);
        level.sendParticles(p(DUST, 0xD8ECFF), at.x, at.y, at.z, Math.max(1, n / 2), spread, spread * 0.5, spread, 0.01);
    }

    private boolean isActor(LivingEntity e) {
        return e.entityTags().contains(ACTOR_TAG);
    }

    /** Vitrine filmee (la cible est sous la camera) : charges en travers du cadre. */
    private boolean showcase() {
        return Boolean.getBoolean("mmorpg.donjon.frames") || getTarget() instanceof net.minecraft.world.entity.decoration.ArmorStand;
    }

    // ------------------------------------------------------------------------------------------ entree en scene

    /** L'horloge arretee, eteinte, se remonte : les aiguilles s'emballent, la chaudiere s'allume, il se deplie et la cloche
     *  sonne a la volee (onde de son). */
    @Override
    protected void onSpawnAnim(ServerLevel level) {
        int strike = CadranAnims.STRIKE_TICKS[CadranAnims.EVEIL];
        sound(DungeonBossRegistry.SND_CAD_WAKE.get(), 2.8F);
        for (int k = 0; k < 8; k++) {
            int kk = k;
            Scheduler.later(level, 20 + k * 5, () -> {
                if (isAlive()) {
                    embers(level, vents(1.0F, kk % 2 == 0 ? 1 : -1), 6, 0.3);
                    if (kk % 3 == 0) soundAt(face(1.0F), DungeonBossRegistry.SND_CAD_TICK.get(), 1.6F, 1.0F + kk * 0.06F);
                }
            });
        }
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            sound(DungeonBossRegistry.SND_CAD_CHIME.get(), 3.0F);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.CAD_GLAS, ground(level, position()), 9.0F, 30, 0, 0);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.CAD_SOL, ground(level, home()), DIAL_R, 50, 0, 0);
            brass(level, bell(1.0F), 20, 0.6);
            embers(level, face(1.0F), 20, 1.0);
        });
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void defineMoves(List<Move> out) {
        move(out, "aiguille", CadranAnims.AIGUILLE, 70, 1, 0, 6.0, this::aiguille);
        move(out, "pendule", CadranAnims.PENDULE, 140, 1, 0, 8.0, this::pendule);
        move(out, "engrenages", CadranAnims.ENGRENAGES, 180, 1, 3, 24, this::engrenages);
        move(out, "carillon", CadranAnims.CARILLON, 240, 2, 0, 16, this::carillon);
        move(out, "arret", CadranAnims.ARRET, 240, 2, 0, 26, this::arret);
        move(out, "rembobine", CadranAnims.REMBOBINE, 260, 3, 4, 20, this::rembobine);
        move(out, "cadran", CadranAnims.CADRAN, 900, 2, 0, 40, this::cadran);
    }

    @Override
    protected double preferredDistance() {
        return 0;
    }

    /** Il arme l'aiguille-lame au-dessus de l'epaule et taille en travers devant lui. */
    private void aiguille(ServerLevel level) {
        int strike = CadranAnims.STRIKE_TICKS[CadranAnims.AIGUILLE];
        immobile(CadranAnims.LENGTH_TICKS[CadranAnims.AIGUILLE] + 4);
        hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.CAD_TAILLE, front(3.0), 3.6F, strike + 16, strike, 1.4).facing(getYRot()).effects(0.6, 0);
        Scheduler.later(level, strike - 3, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_CAD_SLASH.get(), 2.6F);
        });
        playAnim(CadranAnims.AIGUILLE);
    }

    /** Il se penche, le balancier part loin derriere puis fauche en eventail devant lui. */
    private void pendule(ServerLevel level) {
        int strike = CadranAnims.STRIKE_TICKS[CadranAnims.PENDULE];
        immobile(CadranAnims.LENGTH_TICKS[CadranAnims.PENDULE] + 4);
        hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.CAD_BALANCIER, front(1.0), 6.0F, strike + 18, strike, 1.5).facing(getYRot()).effects(1.0, 0);
        Scheduler.later(level, strike - 4, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_CAD_PENDULUM.get(), 2.8F);
        });
        playAnim(CadranAnims.PENDULE);
    }

    /** Il arrache ses engrenages d'epaule et les lance en eventail : trois roues dentees roulent sur le sol. */
    private void engrenages(ServerLevel level) {
        int strike = CadranAnims.STRIKE_TICKS[CadranAnims.ENGRENAGES];
        LivingEntity t = getTarget();
        if (t != null) face(t.position());
        immobile(CadranAnims.LENGTH_TICKS[CadranAnims.ENGRENAGES] + 4);
        playAnim(CadranAnims.ENGRENAGES);
        float yaw = getYRot();
        int n = combatPhase() >= 3 ? 5 : 3;
        for (int k = 0; k < n; k++) {
            float y = yaw + (k - (n - 1) / 2.0F) * (n > 3 ? 18 : 25);
            hazard(level, DungeonHazardEntity.LINE, DungeonHazardEntity.CAD_ROUAGE, ground(level, position()), 22.0F, strike + 30, strike, 1.1).facing(y).effects(0.5, 0);
        }
        Scheduler.later(level, strike, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_CAD_GEARS.get(), 2.6F);
        });
    }

    /** La cloche sonne a la volee trois fois : trois ondes de son qui s'elargissent (a sauter). */
    private void carillon(ServerLevel level) {
        int strike = CadranAnims.STRIKE_TICKS[CadranAnims.CARILLON];
        immobile(CadranAnims.LENGTH_TICKS[CadranAnims.CARILLON] + 30);
        playAnim(CadranAnims.CARILLON);
        sound(DungeonBossRegistry.SND_CAD_CHIME.get(), 3.0F);
        for (int k = 0; k < 3; k++) {
            int d = strike + k * 14;
            hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.CAD_GLAS, ground(level, position()), 15.0F, d + 22, d, 1.0).effects(0.4, 0);
            Scheduler.later(level, d - 2, () -> {
                if (isAlive()) soundAt(bell(1.0F), DungeonBossRegistry.SND_CAD_TOLL.get(), 3.0F, 1.0F);
            });
        }
    }

    /** Il retourne le sablier : sous chaque joueur un cadran de givre se fige, la seconde tourne puis s'arrete (fige et blesse). */
    private void arret(ServerLevel level) {
        int strike = CadranAnims.STRIKE_TICKS[CadranAnims.ARRET];
        immobile(CadranAnims.LENGTH_TICKS[CadranAnims.ARRET] + 6);
        playAnim(CadranAnims.ARRET);
        sound(DungeonBossRegistry.SND_CAD_STOP.get(), 2.6F);
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            frost(level, hourglass(1.0F), 16, 0.4);
            List<LivingEntity> who = actors(level, 26);
            int d = 30;
            for (LivingEntity e : who)
                hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.CAD_FIGE, ground(level, e.position()), 2.8F, d + 40, d, 1.1).effects(0, 60);
            for (int k = 0; k < (combatPhase() >= 3 ? 4 : 2); k++) {
                Vec3 q = position().add(rotY(new Vec3(0, 0, 1), random.nextFloat() * 360).scale(4 + random.nextDouble() * 6));
                hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.CAD_FIGE, ground(level, q), 2.8F, d + 40, d + 6, 1.1).effects(0, 60);
            }
        });
    }

    /** Il fonce sur un joueur aiguille tendue, frappe ; puis le temps se rembobine : il est ramene a reculons a son point de
     *  depart (spirale d'ambre), frappant de nouveau a l'arrivee. */
    private void rembobine(ServerLevel level) {
        int strike = CadranAnims.STRIKE_TICKS[CadranAnims.REMBOBINE];
        LivingEntity t = getTarget();
        List<LivingEntity> who = actors(level, 22);
        if (t == null && !who.isEmpty()) t = who.get(0);
        if (t != null) face(t.position());
        if (showcase()) face(position().add(rotY(facing(), -75)));
        Vec3 anchor = position();
        Vec3 dir = rotY(new Vec3(0, 0, 1), getYRot());
        int ticks = showcase() ? 7 : 10;
        immobile(CadranAnims.LENGTH_TICKS[CadranAnims.REMBOBINE] + ticks + 26);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.CAD_SPIRALE, ground(level, anchor), 2.6F, strike + ticks + 40, 0, 0);
        playAnim(CadranAnims.REMBOBINE);
        Scheduler.later(level, strike - 2, () -> {
            if (!isAlive()) return;
            sound(DungeonBossRegistry.SND_CAD_SLASH.get(), 2.6F);
            dash(dir, ticks, 1.1, 1.4);
        });
        Scheduler.later(level, strike + ticks, () -> {
            if (!isAlive()) return;
            hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.CAD_IMPACT, ground(level, position()), 3.2F, 26, 4, 1.3).effects(0.7, 0);
            sound(DungeonBossRegistry.SND_CAD_REWIND.get(), 2.8F);
        });
        Scheduler.later(level, strike + ticks + 10, () -> {
            if (!isAlive()) return;
            dash(dir.scale(-1), ticks, 1.1, 1.4);
        });
        Scheduler.later(level, strike + ticks * 2 + 12, () -> {
            if (!isAlive()) return;
            face(position().add(dir));
            hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.CAD_IMPACT, ground(level, position()), 3.6F, 26, 2, 1.3).effects(0.8, 0);
            embers(level, position().add(0, 1, 0), 20, 1.0);
        });
    }

    // ------------------------------------------------------------------------------------------ l'heure juste

    private void cadran(ServerLevel level) {
        if (clockStart >= 0) return;
        immobile(CadranAnims.LENGTH_TICKS[CadranAnims.CADRAN] * 2);
        sound(DungeonBossRegistry.SND_CAD_CLOCK.get(), 3.0F);
        warn(level, "L'horloge se dérègle ! Traînez les aiguilles du sol jusqu'à l'heure de son cadran !");
        playAnim(CadranAnims.CADRAN);
        Scheduler.later(level, 20, () -> {
            if (isAlive() && clockStart < 0) startClock(level);
        });
    }

    private void startClock(ServerLevel level) {
        clockStart = tickCount;
        center = home();
        setBarShield(true);
        immobile(CLOCK_TICKS + 60);
        setPos(center.x, center.y, center.z);
        face(center.add(0, 0, -1));
        playAnim(CadranAnims.CADRAN);
        int h = 1 + random.nextInt(12), mq = random.nextInt(4);
        goalH = (h % 12) * 30.0;
        goalM = mq * 90.0;
        angH = Math.floorMod((int) goalH + 120 + random.nextInt(90), 360);
        angM = Math.floorMod((int) goalM + 110 + random.nextInt(100), 360);
        lockH = lockM = false;
        sweepSpeed = combatPhase() >= 4 ? 5.0F : 3.5F;
        sweep0 = (float) Math.floorMod((int) angM + 180, 360);
        Vec3 g = ground(level, center);
        discardAll();
        dial = hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.CAD_SOL, g, DIAL_R, CLOCK_TICKS + 40, 0, 0);
        handH = hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.CAD_AIG_H, g, HOUR_LEN, CLOCK_TICKS + 40, 0, 0);
        handM = hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.CAD_AIG_M, g, MINUTE_LEN, CLOCK_TICKS + 40, 0, 0);
        goal = hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.CAD_HEURE, g, 1.4F, CLOCK_TICKS + 40, 0, 0).facing((h % 12 * 4 + mq) * 7.5F);
        sweeper = hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.CAD_TROTTEUSE, g, SWEEP_LEN, CLOCK_TICKS + 40, 0, 0).facing(sweep0);
        sweeper.retarget(SWEEP_LEN, Math.round(sweepSpeed * 100));
        syncHands();
        sound(DungeonBossRegistry.SND_CAD_TOLL.get(), 3.0F);
    }

    private void discardAll() {
        for (DungeonHazardEntity h : new DungeonHazardEntity[]{dial, handH, handM, goal, sweeper}) if (h != null) h.discard();
        dial = handH = handM = goal = sweeper = null;
    }

    /** Angle des aiguilles et verrou transmis au rendu dans le champ du delai : dixiemes de degre, +4000 si verrouillee. */
    private void syncHands() {
        if (handH != null) handH.retarget(HOUR_LEN, (int) Math.round(angH * 10) + (lockH ? 4000 : 0));
        if (handM != null) handM.retarget(MINUTE_LEN, (int) Math.round(angM * 10) + (lockM ? 4000 : 0));
    }

    private static double clockOf(Vec3 c, Vec3 p) {
        double a = Math.toDegrees(Math.atan2(-(p.x - c.x), p.z - c.z));
        return a < 0 ? a + 360 : a;
    }

    private static double diff(double from, double to) {
        return Mth.wrapDegrees(to - from);
    }

    private Vec3 tip(double ang, float len) {
        return center.add(clockDir(ang).scale(len * 0.85));
    }

    private void clockTick(ServerLevel level) {
        int t = tickCount - clockStart;
        setPos(center.x, center.y, center.z);
        setDeltaMovement(Vec3.ZERO);
        List<LivingEntity> who = actors(level, 30);
        boolean moved = false;
        for (LivingEntity e : who) {
            Vec3 p = e.position();
            double dm = lockM ? 99 : Math.hypot(p.x - tip(angM, MINUTE_LEN).x, p.z - tip(angM, MINUTE_LEN).z);
            double dh = lockH ? 99 : Math.hypot(p.x - tip(angH, HOUR_LEN).x, p.z - tip(angH, HOUR_LEN).z);
            if (Math.min(dm, dh) > GRAB) continue;
            double want = clockOf(center, p);
            if (dm <= dh) {
                double d = diff(angM, want);
                angM = (angM + Mth.clamp(d, -DRAG_DEG, DRAG_DEG) + 360) % 360;
            } else {
                double d = diff(angH, want);
                angH = (angH + Mth.clamp(d, -DRAG_DEG, DRAG_DEG) + 360) % 360;
            }
            moved = true;
            if (t % 6 == 0) soundAt(p, DungeonBossRegistry.SND_CAD_STEP.get(), 1.4F, 0.8F + random.nextFloat() * 0.2F);
        }
        if (!lockM && Math.abs(diff(angM, goalM)) < LOCK_DEG) {
            angM = goalM;
            lockM = true;
            locked(level, tip(angM, MINUTE_LEN));
        }
        if (!lockH && Math.abs(diff(angH, goalH)) < LOCK_DEG) {
            angH = goalH;
            lockH = true;
            locked(level, tip(angH, HOUR_LEN));
        }
        if (moved || t % 10 == 0) syncHands();
        // la trotteuse balaie le sol : la sauter (ou etre hors du cadran)
        double sw = (sweep0 + t * sweepSpeed) % 360;
        for (LivingEntity e : who) {
            if (isActor(e)) continue;
            Vec3 p = e.position();
            double r = Math.hypot(p.x - center.x, p.z - center.z);
            if (r < 1.5 || r > SWEEP_LEN + 0.5 || p.y > center.y + 0.7) continue;
            double a = clockOf(center, p);
            double lag = diff(a, sw);
            if (lag >= 0 && lag < sweepSpeed + 1.5) {
                com.mmorpg.combat.RpgCombat.mobHit(this, e, 0.7 * damageMultiplier());
                Vec3 push = clockDir(sw + 90).scale(0.8);
                e.push(push.x, 0.35, push.z);
                e.needsSync = true;
            }
        }
        if (t % 20 == 0) soundAt(center, DungeonBossRegistry.SND_CAD_TICK.get(), 2.4F, 1.0F);
        if (t % 60 == 30) soundAt(center, DungeonBossRegistry.SND_CAD_SWEEP.get(), 1.8F, 1.0F);
        if (lockH && lockM) {
            jam(level);
            return;
        }
        if (t >= CLOCK_TICKS) midnight(level);
    }

    private void locked(ServerLevel level, Vec3 at) {
        sound(DungeonBossRegistry.SND_CAD_LOCK.get(), 3.0F);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.CAD_CLAC, ground(level, at), 2.2F, 30, 0, 0);
        brass(level, at.add(0, 0.5, 0), 20, 0.6);
        warn(level, lockH && lockM ? "L'horloge est à l'heure !" : "Une aiguille est à l'heure !");
        syncHands();
    }

    /** Les deux aiguilles sont a l'heure : le mecanisme se grippe, les engrenages crachent des eclats, il tombe expose. */
    private void jam(ServerLevel level) {
        endClock();
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.CAD_GRIPPE, ground(level, position()), 3.5F, 60, 0, 0);
        sound(DungeonBossRegistry.SND_CAD_CRY.get(), 3.0F);
        sound(DungeonBossRegistry.SND_CAD_LOCK.get(), 3.0F);
        warn(level, "Le mécanisme se grippe : le Grand Cadran est exposé !");
        brass(level, face(1.0F), 30, 1.0);
        embers(level, face(1.0F), 30, 1.2);
        playAnim(CadranAnims.DEGATS);
        immobile(60);
        expose(140);
    }

    /** Trop tard : minuit sonne, douze coups, onde de son et il reprend des forces. */
    private void midnight(ServerLevel level) {
        warn(level, "Minuit sonne !");
        sound(DungeonBossRegistry.SND_CAD_MIDNIGHT.get(), 3.0F);
        hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.CAD_GLAS, ground(level, position()), 22.0F, 50, 34, 2.0).effects(0.8, 40);
        heal(getMaxHealth() * 0.08F);
        endClock();
    }

    private void endClock() {
        clockStart = -1;
        discardAll();
        setBarShield(false);
        release();
        stopAnim(CadranAnims.CADRAN);
    }

    @Override
    public void hazardEvent(ServerLevel level, DungeonHazardEntity h, int event, int step) {
        Vec3 c = h.position();
        if (event != DungeonHazardEntity.EV_STRIKE) return;
        switch (h.style()) {
            case DungeonHazardEntity.CAD_TAILLE -> brass(level, blade(1.0F), 10, 0.4);
            case DungeonHazardEntity.CAD_BALANCIER -> {
                brass(level, c.add(0, 0.6, 0), 14, 1.5);
                level.sendParticles(ParticleTypes.SWEEP_ATTACK, c.x, c.y + 1, c.z, 3, 1.5, 0.2, 1.5, 0);
            }
            case DungeonHazardEntity.CAD_ROUAGE -> {
                if (step % 3 == 0) {
                    Vec3 q = h.linePoint(step);
                    embers(level, q.add(0, 0.2, 0), 3, 0.3);
                    if (step % 9 == 0) soundAt(q, DungeonBossRegistry.SND_CAD_GEAR.get(), 1.6F, 0.9F + random.nextFloat() * 0.2F);
                }
            }
            case DungeonHazardEntity.CAD_FIGE -> {
                frost(level, c.add(0, 0.6, 0), 16, 1.0);
                soundAt(c, DungeonBossRegistry.SND_CAD_FREEZE.get(), 2.2F, 1.0F + random.nextFloat() * 0.15F);
            }
            case DungeonHazardEntity.CAD_IMPACT -> {
                level.sendParticles(ParticleTypes.EXPLOSION, c.x, c.y + 0.4, c.z, 1, 0, 0, 0, 0);
                brass(level, c.add(0, 0.5, 0), 12, 0.8);
                soundAt(c, DungeonBossRegistry.SND_CAD_HIT.get(), 2.2F, 0.9F);
            }
            default -> {
            }
        }
    }

    @Override
    protected void bossTick(ServerLevel level) {
        if (clockStart >= 0) clockTick(level);
    }

    /** Vitrine : le figurant va a la pointe de l'aiguille des minutes et marche le long du cadran jusqu'a l'heure, puis fait de
     *  meme avec l'aiguille des heures. */
    @Override
    public @Nullable Vec3 actorSpot() {
        if (clockStart < 0) return null;
        boolean minute = !lockM;
        double ang = minute ? angM : angH, goalA = minute ? goalM : goalH;
        float len = minute ? MINUTE_LEN : HOUR_LEN;
        if (lockM && lockH) return null;
        Vec3 tp = tip(ang, len);
        LivingEntity a = level() instanceof ServerLevel sl ? actors(sl, 40).stream().filter(this::isActor).findFirst().orElse(null) : null;
        if (a == null || Math.hypot(a.getX() - tp.x, a.getZ() - tp.z) > GRAB - 0.6) return tp;
        double d = diff(ang, goalA);
        double step = Math.signum(d) * Math.min(Math.abs(d), 14);
        return tip(ang + step, len);
    }

    @Override
    protected void onPhaseChange(ServerLevel level, int phase) {
        super.onPhaseChange(level, phase);
        if (phase >= 2 && clockStart < 0) Scheduler.later(level, 20, () -> {
            if (isAlive() && clockStart < 0) forceMove(level, "cadran");
        });
    }

    // ------------------------------------------------------------------------------------------ reactions, sons

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        if (clockStart >= 0 && !source.is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY)) {
            Entity src = source.getEntity();
            if (src instanceof ServerPlayer && tickCount % 10 == 0)
                level.playSound(null, getX(), getY() + 2, getZ(), net.minecraft.sounds.SoundEvents.ANVIL_LAND, net.minecraft.sounds.SoundSource.HOSTILE, 0.6F, 1.6F);
            return false;
        }
        boolean hurt = super.hurtServer(level, source, amount);
        if (hurt && random.nextInt(3) == 0) brass(level, face(1.0F), 4, 0.6);
        return hurt;
    }

    @Override
    public void die(DamageSource source) {
        if (level() instanceof ServerLevel sl) {
            brass(sl, face(1.0F), 40, 1.2);
            embers(sl, face(1.0F), 30, 1.0);
        }
        endClock();
        super.die(source);
    }

    @Override
    public void tick() {
        super.tick();
        if (this.level().isClientSide()) DungeonBossFx.cadranTick(this);
    }

    public boolean inClock() {
        return barShielded();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(DungeonBossRegistry.SND_CAD_STEP.get(), 0.6F, 0.9F + random.nextFloat() * 0.2F);
    }

    @Override
    protected @Nullable SoundEvent getAmbientSound() {
        return DungeonBossRegistry.SND_CAD_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 160;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return random.nextInt(3) == 0 ? DungeonBossRegistry.SND_CAD_CRY.get() : DungeonBossRegistry.SND_CAD_HIT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return DungeonBossRegistry.SND_CAD_DEATH.get();
    }
}
