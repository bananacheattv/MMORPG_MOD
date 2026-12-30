package com.mmorpg.entity.end;

import com.mmorpg.combat.RpgCombat;
import com.mmorpg.entity.FxKind;
import com.mmorpg.entity.SkillFxEntity;
import com.mmorpg.entity.boss.RpgBoss;
import com.mmorpg.network.Payloads;
import com.mmorpg.registry.ModAttachments;
import com.mmorpg.rpg.MobData;
import com.mmorpg.server.CombatTexts;
import com.mmorpg.server.Scheduler;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

/**
 * Nihilarque, l'Archonte du Neant : boss FINAL de la famille de l'End. Colosse cosmique d'une dizaine de blocs a quatre
 * bras, glaive a double lame, halo d'eclipse et coeur du Neant cache sous sa cuirasse.
 * <p>
 * Deroulement du combat (phases du socle {@link RpgBoss} a 75 / 50 / 25 % de vie) :
 * <ol>
 *   <li>Phase 1 : fauchage, orbes, failles.</li>
 *   <li>A chaque nouvelle phase : <b>Egide du Neant</b>. Il s'eleve, devient INVULNERABLE et des cristaux d'ancrage
 *       (3, puis 4, puis 5) surgissent autour de l'arene et le nourrissent par des rayons. Il fait pleuvoir les etoiles et
 *       appelle ses serviteurs. Il faut briser tous les cristaux avant 30 s, sinon <b>cataclysme</b> (enorme degat a tous)
 *       et les cristaux se reforment.</li>
 *   <li>Cristaux brises : il s'<b>effondre</b>, sa cuirasse s'ouvre et le <b>coeur du Neant</b> est a nu pendant 10 s : chaque
 *       coup porte au coeur lui arrache un gros morceau de vie, et il subit le double des degats.</li>
 *   <li>Phases 2 et 3 : + pics, appel, rayon du troisieme oeil ; + singularite, pluie d'etoiles.</li>
 *   <li>Phase 4 : apres la derniere egide, <b>transformation</b> (les ailes de cristal jaillissent) et l'<b>effondrement
 *       stellaire</b> : toute l'arene est frappee, sauf trois cercles surs.</li>
 * </ol>
 */
public class NihilarqueEntity extends RpgBoss {
    public static final float RENDER_SCALE = 1.15F;
    /** Blocs par unite du modele. */
    private static final double U = RENDER_SCALE / 16.0;
    public static final int VOID = 0xB04EE6, PALE = 0xE6CDF5, SAFE = 0x7CF0FF, DANGER = 0xFF3A6E;
    public static final int NORMAL = 0, AEGIS = 1, COLLAPSE = 2, RISING = 3, TRANSFORM = 4;
    private static final int AEGIS_MAX = 600, AEGIS_WARN = 400, COLLAPSE_TICKS = 200, RISE_TICKS = 40, TRANSFORM_TICKS = 76;
    private static final double AEGIS_LIFT = 5.0;
    private static final EntityDataAccessor<Integer> MODE = SynchedEntityData.defineId(NihilarqueEntity.class, EntityDataSerializers.INT);
    private static final AnimSet ANIMS = new AnimSet(NihilarqueAnims.LENGTH_TICKS, NihilarqueAnims.STRIKE_TICKS, NihilarqueAnims.LOOPING,
            NihilarqueAnims.HOLD, NihilarqueAnims.FAUCHAGE, NihilarqueAnims.MORT, NihilarqueAnims.EVEIL);
    private static final EntityDimensions STANDING = EntityDimensions.scalable(3.6F, 9.2F), KNEELING = EntityDimensions.scalable(2.2F, 5.0F);
    private int lastHurtAnim = -100, modeTick, lastImmune = -100, aegisRound;
    private double aegisBaseY;
    private boolean called;
    private final List<UUID> anchors = new ArrayList<>();
    private @Nullable UUID heartId;

    public NihilarqueEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "nihilarque");
        this.xpReward = 200;
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(MODE, NORMAL);
    }

    @Override
    protected AnimSet animSet() {
        return ANIMS;
    }

    @Override
    protected double preferredDistance() {
        return 0;
    }

    @Override
    protected int leashRadius() {
        return (int) Math.max(14, ability("leashRadius", 18));
    }

    /** Les attaques touchent les ennemis habituels des monstres et les mannequins, jamais la famille de l'End. */
    @Override
    protected boolean canHit(LivingEntity e) {
        return e != this && EndCreature.canHurt(this, e);
    }

    public int mode() {
        return this.entityData.get(MODE);
    }

    private void setMode(int m) {
        this.entityData.set(MODE, m);
        this.modeTick = 0;
    }

    /** Invulnerable : egide levee ou transformation en cours. */
    public boolean shielded() {
        int m = mode();
        return m == AEGIS || m == TRANSFORM;
    }

    /** Derniere forme (ailes deployees). */
    public boolean finalForm() {
        return altMode();
    }

    // ------------------------------------------------------------------------------------------ taille

    @Override
    public EntityDimensions getDefaultDimensions(Pose pose) {
        return mode() == COLLAPSE ? KNEELING : STANDING;
    }

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> key) {
        super.onSyncedDataUpdated(key);
        if (MODE.equals(key)) this.refreshDimensions();
    }

    // ------------------------------------------------------------------------------------------ points du modele

    private Vec3 local(float partial, double forward, double side, double up) {
        float yaw = Mth.lerp(partial, this.yBodyRotO, this.yBodyRot) * Mth.DEG_TO_RAD;
        Vec3 p = this.getPosition(partial);
        double fx = -Mth.sin(yaw), fz = Mth.cos(yaw);
        return new Vec3(p.x + fx * forward * U - fz * side * U, p.y + up * U, p.z + fz * forward * U + fx * side * U);
    }

    /** Coeur du Neant (monde) : au milieu de la cuirasse, plus bas quand il est effondre. */
    public Vec3 heart(float partial) {
        return mode() == COLLAPSE ? local(partial, 12, 0, 52) : local(partial, 10, 0, 82);
    }

    /** Troisieme oeil (monde), d'ou part le rayon. */
    public Vec3 eye(float partial) {
        return local(partial, 15, 0, 118);
    }

    /** Couronne (monde), au-dessus des cornes. */
    public Vec3 crown(float partial) {
        return local(partial, 2, 0, 142);
    }

    /** Centre du halo d'eclipse (monde), dans le dos. */
    public Vec3 halo(float partial) {
        return local(partial, -30, 0, 126);
    }

    /** Main basse droite (side = 1) ou gauche (-1) tendue : la ou naissent les orbes. */
    public Vec3 lowHand(float partial, int side) {
        return local(partial, 20, 22 * side, 40);
    }

    /** Animation d'apparition (aussi jouee par la vitrine). */
    public void intro() {
        playAnim(NihilarqueAnims.EVEIL);
        immobile(NihilarqueAnims.LENGTH_TICKS[NihilarqueAnims.EVEIL]);
        sound(EndFamilyRegistry.SND_ARC_WAKE.get(), 3.0F);
        Scheduler.later((ServerLevel) level(), NihilarqueAnims.STRIKE_TICKS[NihilarqueAnims.EVEIL], () -> {
            if (!isAlive()) return;
            sound(EndFamilyRegistry.SND_ARC_ROAR.get(), 3.5F);
            fx((ServerLevel) level(), FxKind.SHOCKWAVE, position().add(0, 0.2, 0), 12.0, VOID, 20);
        });
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void defineMoves(List<Move> out) {
        move(out, "fauchage", NihilarqueAnims.FAUCHAGE, 70, 1, 0, 9.0, this::fauchage);
        move(out, "orbes", NihilarqueAnims.ORBES, 150, 1, 0, 30, this::orbes);
        move(out, "failles", NihilarqueAnims.FAILLES, 190, 1, 0, 30, this::failles);
        move(out, "pics", NihilarqueAnims.PICS, 170, 2, 3, 26, this::pics);
        move(out, "rayon", NihilarqueAnims.RAYON, 260, 2, 4, 26, this::rayon);
        move(out, "appel", NihilarqueAnims.APPEL, 460, 2, 0, 40, this::appel);
        move(out, "singularite", NihilarqueAnims.SINGULARITE, 380, 3, 0, 40, this::singularite);
        move(out, "meteores", NihilarqueAnims.METEORES, 300, 3, 0, 40, this::meteores);
        move(out, "ultime", NihilarqueAnims.ULTIME, 520, 4, 0, 40, this::ultime);
    }

    private void sound(SoundEvent s, float vol) {
        level().playSound(null, getX(), getY() + 4.0, getZ(), s, SoundSource.HOSTILE, vol, 0.95F + random.nextFloat() * 0.1F);
    }

    private void fauchage(ServerLevel level) {
        int strike = NihilarqueAnims.STRIKE_TICKS[NihilarqueAnims.FAUCHAGE];
        telegraphCone(level, 9.0, 75, strike, EndFamilyRegistry.VOID_WISP.get());
        immobile(NihilarqueAnims.LENGTH_TICKS[NihilarqueAnims.FAUCHAGE]);
        Scheduler.later(level, strike - 5, () -> {
            if (isAlive()) sound(EndFamilyRegistry.SND_ARC_SWEEP.get(), 2.5F);
        });
        playThen(level, NihilarqueAnims.FAUCHAGE, () -> {
            Vec3 f = facing();
            EndHazardEntity h = new EndHazardEntity(EndFamilyRegistry.END_HAZARD.get(), level);
            h.setup(this, EndHazardEntity.SLASH, -8.5F, EndHazardEntity.SLASH_TICKS + 3, 0.0);
            h.setPos(getX(), getY() + 2.2, getZ());
            h.setYRot(getYRot());
            h.setXRot(-8.0F);
            level.addFreshEntity(h);
            Vec3 p = position().add(f.scale(5.0));
            level.sendParticles(EndFamilyRegistry.STAR_SPARK.get(), p.x, p.y + 1.2, p.z, 34, 3.0, 0.5, 3.0, 0.18);
            level.sendParticles(EndFamilyRegistry.VOID_FLAME.get(), p.x, p.y + 1.0, p.z, 24, 2.4, 0.4, 2.4, 0.06);
            hitCone(f, 9.0, 75, 1.4 * damageMultiplier(), e -> {
                knock(e, 1.5, 0.5);
                e.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 80, 0), this);
            });
        });
    }

    private void orbes(ServerLevel level) {
        Scheduler.later(level, 3, () -> {
            if (isAlive()) sound(EndFamilyRegistry.SND_ARC_ORBS.get(), 2.2F);
        });
        playThen(level, NihilarqueAnims.ORBES, () -> {
            List<LivingEntity> targets = new ArrayList<>();
            if (getTarget() != null) targets.add(getTarget());
            for (var p : foes(level, 34)) if (!targets.contains(p)) targets.add(p);
            int n = 6 + 2 * combatPhase();
            for (int side = -1; side <= 1; side += 2) {
                Vec3 from = lowHand(1.0F, side);
                level.sendParticles(EndFamilyRegistry.STAR_SPARK.get(), from.x, from.y, from.z, 20, 0.3, 0.3, 0.3, 0.2);
            }
            for (int i = 0; i < n; i++) {
                int ii = i;
                Scheduler.later(level, 2 * (i / 2), () -> {
                    if (!isAlive()) return;
                    LivingEntity t = targets.isEmpty() ? null : targets.get(ii % targets.size());
                    Vec3 o = lowHand(1.0F, ii % 2 == 0 ? 1 : -1);
                    Vec3 aim = t != null ? t.position().add(0, t.getBbHeight() * 0.5, 0) : o.add(facing().scale(10));
                    float spread = ((ii / 2) - (n / 2 - 1) / 2.0F) * 18.0F * (ii % 2 == 0 ? 1 : -1);
                    Vec3 dir = aim.subtract(o).normalize().yRot(spread * Mth.DEG_TO_RAD).add(0, 0.25, 0).normalize();
                    EndShotEntity s = new EndShotEntity(EndFamilyRegistry.END_SHOT.get(), level);
                    s.setup(this, EndShotEntity.SEEKER, 0.7 * damageMultiplier());
                    s.setTarget(t);
                    s.setPos(o.x, o.y, o.z);
                    s.setDeltaMovement(dir.scale(0.45));
                    level.addFreshEntity(s);
                    level.playSound(null, o.x, o.y, o.z, EndFamilyRegistry.SND_NEC_ORB.get(), SoundSource.HOSTILE, 1.2F, 0.7F + random.nextFloat() * 0.15F);
                });
            }
        });
    }

    private void failles(ServerLevel level) {
        sound(EndFamilyRegistry.SND_ARC_RIFTS.get(), 2.5F);
        immobile(NihilarqueAnims.LENGTH_TICKS[NihilarqueAnims.FAILLES]);
        playThen(level, NihilarqueAnims.FAILLES, () -> {
            Vec3 c = heart(1.0F);
            level.sendParticles(EndFamilyRegistry.VOID_FLAME.get(), c.x, c.y, c.z, 30, 1.0, 1.0, 1.0, 0.12);
            fx(level, FxKind.CRACKS, position(), 5.0, VOID, 30);
            List<Vec3> spots = new ArrayList<>();
            spots.add(aim());
            for (var p : foes(level, 34)) if (p.position().distanceTo(aim()) > 2.5) spots.add(p.position());
            for (int i = 0; i < 4 + 2 * combatPhase(); i++) spots.add(randomSpot(4));
            for (int i = 0; i < spots.size(); i++) {
                Vec3 g = ground(level, spots.get(i));
                Scheduler.later(level, 3 * i, () -> {
                    if (isAlive()) hazard(level, g, EndHazardEntity.RIFT, 2.2F, EndHazardEntity.RIFT_TICKS, 1.0 * damageMultiplier());
                });
            }
        });
    }

    private void pics(ServerLevel level) {
        immobile(NihilarqueAnims.LENGTH_TICKS[NihilarqueAnims.PICS]);
        Scheduler.later(level, 4, () -> {
            if (isAlive()) sound(EndFamilyRegistry.SND_ARC_SWEEP.get(), 1.5F);
        });
        playThen(level, NihilarqueAnims.PICS, () -> {
            sound(EndFamilyRegistry.SND_ARC_SPIKES.get(), 2.5F);
            Vec3 dir = dirTo(aim()), from = position().add(dir.scale(2.6));
            level.sendParticles(EndFamilyRegistry.END_DUST.get(), from.x, getY() + 0.2, from.z, 30, 1.2, 0.1, 1.2, 0.06);
            level.sendParticles(EndFamilyRegistry.OBSIDIAN_CHIP.get(), from.x, getY() + 0.3, from.z, 20, 0.8, 0.1, 0.8, 0.25);
            fx(level, FxKind.CRACKS, from, 3.0, VOID, 30);
            int lines = combatPhase() >= 3 ? 7 : 5;
            for (int i = 0; i < lines; i++) {
                Vec3 d = dir.yRot((i - (lines - 1) / 2.0F) * 20.0F * Mth.DEG_TO_RAD);
                EndHazardEntity h = new EndHazardEntity(EndFamilyRegistry.END_HAZARD.get(), level);
                h.setup(this, EndHazardEntity.SPIKE_LINE, 1.0F, EndHazardEntity.LINE_TICKS, 1.1 * damageMultiplier());
                Vec3 g = ground(level, from);
                h.setPos(from.x, g.y + 0.02, from.z);
                h.setYRot((float) (Mth.atan2(d.z, d.x) * Mth.RAD_TO_DEG) - 90.0F);
                level.addFreshEntity(h);
            }
        });
    }

    /** Rayon du troisieme oeil : il charge, puis balaie le sol d'un rayon de neant qui suit lentement sa cible. */
    private void rayon(ServerLevel level) {
        int strike = NihilarqueAnims.STRIKE_TICKS[NihilarqueAnims.RAYON];
        immobile(NihilarqueAnims.LENGTH_TICKS[NihilarqueAnims.RAYON]);
        sound(EndFamilyRegistry.SND_ARC_BEAM.get(), 2.8F);
        Vec3 d0 = dirTo(aim());
        telegraphLine(level, d0, 24, DANGER, strike);
        playThen(level, NihilarqueAnims.RAYON, () -> channel(36, 2.2F, 2, () -> {
            Vec3 dir = facing();
            Vec3 from = eye(1.0F);
            Vec3 end = ground(level, position().add(dir.scale(24))).add(0, 0.3, 0);
            level.addFreshEntity(SkillFxEntity.create(level, FxKind.BEAM, from, 0.9, VOID, 3).points(List.of(from, end)));
            for (double r = 3; r < 24; r += 2.5) {
                Vec3 p = position().add(dir.scale(r));
                level.sendParticles(EndFamilyRegistry.VOID_FLAME.get(), p.x, getY() + 0.3, p.z, 1, 0.3, 0.05, 0.3, 0.02);
            }
            level.sendParticles(EndFamilyRegistry.STAR_SPARK.get(), end.x, end.y, end.z, 4, 0.6, 0.2, 0.6, 0.15);
            if (this.tickCount % 6 == 0) hitLine(position(), dir, 24, 1.6, 0.55 * damageMultiplier(), e -> e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 30, 1), this));
        }));
    }

    private void appel(ServerLevel level) {
        playThen(level, NihilarqueAnims.APPEL, () -> {
            sound(EndFamilyRegistry.SND_ARC_CALL.get(), 3.0F);
            Vec3 c = crown(1.0F);
            level.sendParticles(EndFamilyRegistry.STAR_SPARK.get(), c.x, c.y, c.z, 40, 0.8, 0.8, 0.8, 0.15);
            level.sendParticles(EndFamilyRegistry.VOID_WISP.get(), c.x, c.y, c.z, 30, 1.0, 1.0, 1.0, 0.08);
            fx(level, FxKind.RING, position().add(0, 0.2, 0), 10.0, VOID, 18);
            summonAdds(level, combatPhase() >= 3 ? 4 : 3, 6);
        });
    }

    private void singularite(ServerLevel level) {
        int strike = NihilarqueAnims.STRIKE_TICKS[NihilarqueAnims.SINGULARITE];
        sound(EndFamilyRegistry.SND_ARC_ROAR.get(), 2.5F);
        immobile(NihilarqueAnims.LENGTH_TICKS[NihilarqueAnims.SINGULARITE]);
        telegraph(level, position(), 10.0, DANGER, strike);
        Scheduler.later(level, 10, () -> {
            if (!isAlive()) return;
            sound(EndFamilyRegistry.SND_ARC_SINGULARITY.get(), 3.0F);
            hazard(level, position(), EndHazardEntity.SINGULARITY, 18.0F, strike - 10, 0.0);
        });
        playThen(level, NihilarqueAnims.SINGULARITE, () -> {
            sound(EndFamilyRegistry.SND_ARC_IMPLODE.get(), 3.2F);
            Vec3 c = heart(1.0F);
            level.sendParticles(EndFamilyRegistry.VOID_FLAME.get(), c.x, c.y, c.z, 70, 1.2, 1.2, 1.2, 0.3);
            level.sendParticles(EndFamilyRegistry.STAR_SPARK.get(), c.x, c.y, c.z, 50, 0.8, 0.8, 0.8, 0.5);
            hazard(level, position(), EndHazardEntity.NOVA, 10.0F, EndHazardEntity.NOVA_TICKS + 12, 1.7 * damageMultiplier());
            fx(level, FxKind.BURST, c, 4.0, PALE, 16);
        });
    }

    /** Pluie d'etoiles : une etoile tombe sur chaque ennemi et un peu partout, annoncee par un cercle. */
    private void meteores(ServerLevel level) {
        immobile(NihilarqueAnims.LENGTH_TICKS[NihilarqueAnims.METEORES]);
        sound(EndFamilyRegistry.SND_ARC_METEORS.get(), 3.0F);
        playThen(level, NihilarqueAnims.METEORES, () -> {
            Vec3 h = halo(1.0F);
            level.sendParticles(EndFamilyRegistry.STAR_SPARK.get(), h.x, h.y, h.z, 50, 2.0, 2.0, 2.0, 0.3);
            starfall(level, 5 + 2 * combatPhase(), 2.8, 1.25 * damageMultiplier());
        });
    }

    private void starfall(ServerLevel level, int extra, double radius, double mult) {
        List<Vec3> spots = new ArrayList<>();
        for (ServerPlayer p : foes(level, 40)) spots.add(p.position());
        for (int i = 0; i < extra; i++) spots.add(randomSpot(5));
        for (int i = 0; i < spots.size(); i++) {
            Vec3 g = ground(level, spots.get(i));
            int delay = 26 + 4 * i;
            telegraph(level, g, radius, DANGER, delay);
            Scheduler.later(level, delay - 12, () -> {               // l'etoile file vers le sol
                for (int k = 0; k < 6; k++)
                    level.sendParticles(EndFamilyRegistry.STAR_SPARK.get(), g.x + (random.nextDouble() - 0.5), g.y + 14 + k, g.z + (random.nextDouble() - 0.5), 0, 0, -1.4, 0, 1.0);
                level.sendParticles(EndFamilyRegistry.VOID_FLAME.get(), g.x, g.y + 16, g.z, 0, 0, -1.2, 0, 1.0);
            });
            Scheduler.later(level, delay, () -> {
                if (!isAlive()) return;
                level.playSound(null, g.x, g.y, g.z, EndFamilyRegistry.SND_ARC_STAR.get(), SoundSource.HOSTILE, 2.0F, 0.9F + random.nextFloat() * 0.2F);
                fx(level, FxKind.PILLAR, g, radius * 0.6, PALE, 12);
                fx(level, FxKind.BURST, g.add(0, 0.5, 0), radius, VOID, 12);
                level.sendParticles(EndFamilyRegistry.OBSIDIAN_CHIP.get(), g.x, g.y + 0.3, g.z, 14, radius * 0.3, 0.2, radius * 0.3, 0.25);
                hitCircle(g, radius, mult, e -> knock(e, 0.4, 0.5));
            });
        }
    }

    /** Effondrement stellaire : toute l'arene est frappee, sauf trois cercles surs ou il faut se refugier. */
    private void ultime(ServerLevel level) {
        int strike = NihilarqueAnims.STRIKE_TICKS[NihilarqueAnims.ULTIME];
        immobile(NihilarqueAnims.LENGTH_TICKS[NihilarqueAnims.ULTIME]);
        sound(EndFamilyRegistry.SND_ARC_ULTIMATE.get(), 3.5F);
        warn(level, "☄ EFFONDREMENT STELLAIRE : réfugiez-vous dans les cercles bleus !");
        List<Vec3> safe = new ArrayList<>();
        for (int i = 0; i < 3; i++) safe.add(ground(level, randomSpot(6)));
        double radius = Math.max(16, getHomeRadius() + 2);
        Vec3 center = hasHome() ? Vec3.atBottomCenterOf(getHomePosition()) : position();
        telegraph(level, center, radius, DANGER, strike);
        for (Vec3 s : safe) telegraph(level, s, 2.6, SAFE, strike + 6);
        playThen(level, NihilarqueAnims.ULTIME, () -> cataclysm(level, center, radius, safe, 3.0));
    }

    /** Frappe tout ce qui n'est pas dans un cercle sur (cataclysme de l'egide : aucun cercle). */
    private void cataclysm(ServerLevel level, Vec3 center, double radius, List<Vec3> safe, double mult) {
        sound(EndFamilyRegistry.SND_ARC_CATACLYSM.get(), 4.0F);
        fx(level, FxKind.SHOCKWAVE, center.add(0, 0.2, 0), radius, VOID, 22);
        fx(level, FxKind.CRACKS, center, radius * 0.6, VOID, 40);
        for (int i = 0; i < 18; i++) {
            double a = random.nextDouble() * Math.PI * 2, r = random.nextDouble() * radius;
            Vec3 p = center.add(Math.cos(a) * r, 0.3, Math.sin(a) * r);
            level.sendParticles(EndFamilyRegistry.VOID_FLAME.get(), p.x, p.y, p.z, 6, 0.5, 0.2, 0.5, 0.12);
            level.sendParticles(EndFamilyRegistry.STAR_SPARK.get(), p.x, p.y, p.z, 3, 0.3, 0.6, 0.3, 0.2);
        }
        List<LivingEntity> list = victims(center, radius + 2);
        list.removeIf(e -> safe.stream().anyMatch(s -> Math.hypot(e.getX() - s.x, e.getZ() - s.z) <= 2.8));
        hit(list, mult * damageMultiplier(), e -> knock(e, 1.0, 0.8));
    }

    private void hazard(ServerLevel level, Vec3 at, int kind, float radius, int life, double mult) {
        EndHazardEntity h = new EndHazardEntity(EndFamilyRegistry.END_HAZARD.get(), level);
        h.setup(this, kind, radius, life, mult);
        Vec3 g = ground(level, at);
        h.setPos(g.x, g.y + 0.02, g.z);
        level.addFreshEntity(h);
    }

    private static Vec3 ground(ServerLevel level, Vec3 at) {
        BlockPos p = BlockPos.containing(at.x, at.y + 1.0, at.z);
        for (int i = 0; i < 12 && level.getBlockState(p.below()).getCollisionShape(level, p.below()).isEmpty(); i++) p = p.below();
        return new Vec3(at.x, p.getY(), at.z);
    }

    // ------------------------------------------------------------------------------------------ egide, effondrement, transformation

    @Override
    protected void onPhaseChange(ServerLevel level, int phase) {
        super.onPhaseChange(level, phase);
        if (phase >= 2 && mode() == NORMAL) startAegis(level);
    }

    /** L'egide se leve : il s'eleve, invulnerable, et des cristaux d'ancrage surgissent autour de l'arene. */
    public void startAegis(ServerLevel level) {
        clearAnchors(level);
        setMode(AEGIS);
        aegisRound++;
        called = false;
        aegisBaseY = getY();
        this.getNavigation().stop();
        immobile(20);
        playAnim(NihilarqueAnims.EGIDE);
        sound(EndFamilyRegistry.SND_ARC_AEGIS.get(), 3.5F);
        fx(level, FxKind.DOME, position().add(0, 4.5, 0), 6.5, VOID, 30);
        Vec3 home = hasHome() ? Vec3.atBottomCenterOf(getHomePosition()) : position();
        int n = Math.min(5, 1 + Math.max(2, combatPhase()));
        double r = Math.max(7, Math.min(12, getHomeRadius() - 3));
        int near = Math.max(1, foes(level, 48).size());
        double a0 = random.nextDouble() * Math.PI * 2;
        for (int i = 0; i < n; i++) {
            double a = a0 + 2 * Math.PI * i / n;
            Vec3 g = ground(level, new Vec3(home.x + Math.cos(a) * r, getY() + 1, home.z + Math.sin(a) * r));
            NihilarqueWeakPoint wp = EndFamilyRegistry.WEAK_POINT.get().create(level, net.minecraft.world.entity.EntitySpawnReason.MOB_SUMMONED);
            if (wp == null) continue;
            wp.setup(this, NihilarqueWeakPoint.ANCHOR, 5 + 3 * (near - 1));
            wp.snapTo(g.x, g.y, g.z, (float) Math.toDegrees(a), 0.0F);
            level.addFreshEntity(wp);
            anchors.add(wp.getUUID());
            level.sendParticles(EndFamilyRegistry.VOID_FLAME.get(), g.x, g.y + 0.5, g.z, 20, 0.6, 0.4, 0.6, 0.1);
            fx(level, FxKind.CIRCLE, g, 2.0, VOID, 40);
        }
        Scheduler.later(level, 6, () -> {
            if (isAlive()) sound(EndFamilyRegistry.SND_ARC_ANCHOR.get(), 3.0F);
        });
        setBarHint("Il est invulnérable ! Brisez les " + anchors.size() + " cristaux d'ancrage !");
        announce(level, "✦ L'ÉGIDE DU NÉANT se lève : il est invulnérable ! Brisez les " + anchors.size() + " cristaux d'ancrage !", 0xD88CFF);
    }

    private List<NihilarqueWeakPoint> liveAnchors(ServerLevel level) {
        List<NihilarqueWeakPoint> out = new ArrayList<>();
        for (UUID id : anchors) if (level.getEntity(id) instanceof NihilarqueWeakPoint wp && wp.isAlive() && !wp.broken()) out.add(wp);
        return out;
    }

    private void clearAnchors(ServerLevel level) {
        for (UUID id : anchors) if (level.getEntity(id) != null) level.getEntity(id).discard();
        anchors.clear();
    }

    /** Appele par un cristal qui vient de se briser. */
    void anchorBroken(ServerLevel level, NihilarqueWeakPoint wp, @Nullable ServerPlayer by) {
        int left = liveAnchors(level).size();
        if (left > 0) {
            announce(level, "✧ Cristal d'ancrage brisé" + (by != null ? " par " + by.getName().getString() : "") + " : encore " + left + " !", 0xE6CDF5);
        } else if (mode() == AEGIS) {
            collapse(level);
        }
    }

    /** Tous les cristaux sont brises : il s'ecrase, la cuirasse s'ouvre, le coeur est expose. */
    private void collapse(ServerLevel level) {
        stopAnim(NihilarqueAnims.EGIDE_MAINTIEN);
        if (getTarget() != null) {                                       // il s'effondre face a ses agresseurs : le coeur leur est offert
            faceTarget(getTarget(), 360.0F);
            this.setYBodyRot(getYRot());
            this.setYHeadRot(getYRot());
        }
        setMode(COLLAPSE);
        anchors.clear();
        this.setNoGravity(false);
        this.setDeltaMovement(0, -0.6, 0);
        playAnim(NihilarqueAnims.EFFONDREMENT);
        immobile(COLLAPSE_TICKS + RISE_TICKS);
        sound(EndFamilyRegistry.SND_ARC_COLLAPSE.get(), 3.5F);
        announce(level, "♥ L'Archonte s'effondre : son CŒUR est à nu, frappez-le !", 0xFF7AD9);
        Scheduler.later(level, NihilarqueAnims.STRIKE_TICKS[NihilarqueAnims.EFFONDREMENT], () -> {
            if (!isAlive() || mode() != COLLAPSE) return;
            fx(level, FxKind.SHOCKWAVE, position().add(0, 0.2, 0), 9.0, VOID, 18);
            level.sendParticles(EndFamilyRegistry.END_DUST.get(), getX(), getY() + 0.3, getZ(), 50, 3.0, 0.2, 3.0, 0.1);
            for (LivingEntity e : victims(position(), 6)) knock(e, 0.9, 0.4);
            expose(COLLAPSE_TICKS - 10);
            this.removeEffect(net.minecraft.world.effect.MobEffects.GLOWING);   // le coeur lumineux et la cible suffisent (contour illisible sur un colosse)
            NihilarqueWeakPoint wp = EndFamilyRegistry.WEAK_POINT.get().create(level, net.minecraft.world.entity.EntitySpawnReason.MOB_SUMMONED);
            if (wp == null) return;
            wp.setup(this, NihilarqueWeakPoint.HEART, 1);
            placeHeart(wp);
            level.addFreshEntity(wp);
            heartId = wp.getUUID();
            fx(level, FxKind.MARK, heart(1.0F).add(facing().scale(0.8)), 1.8, 0xFF7AD9, COLLAPSE_TICKS - 30);
        });
    }

    private void placeHeart(NihilarqueWeakPoint wp) {
        Vec3 h = heart(1.0F).add(facing().scale(0.7));
        wp.snapTo(h.x, h.y - wp.getBbHeight() / 2, h.z, getYRot(), 0.0F);
    }

    /** Un coup au coeur : gros degat bonus (part de la vie maximale), touche critique. */
    void heartStruck(ServerLevel level, ServerPlayer by, NihilarqueWeakPoint wp) {
        if (mode() != COLLAPSE) return;
        MobData md = this.getExistingDataOrNull(ModAttachments.MOB);
        double max = md != null ? md.maxHp : getMaxHealth();
        RpgCombat.dealDamage(by, this, max * 0.03, true, true);
        Vec3 h = heart(1.0F);
        level.playSound(null, h.x, h.y, h.z, EndFamilyRegistry.SND_ARC_HEART.get(), SoundSource.HOSTILE, 2.0F, 0.9F + random.nextFloat() * 0.2F);
        level.sendParticles(EndFamilyRegistry.VOID_FLAME.get(), h.x, h.y, h.z, 16, 0.4, 0.4, 0.4, 0.2);
        level.sendParticles(EndFamilyRegistry.STAR_SPARK.get(), h.x, h.y, h.z, 12, 0.3, 0.3, 0.3, 0.35);
        if (tickCount - lastHurtAnim > 10) {
            lastHurtAnim = tickCount;
            level.broadcastEntityEvent(this, (byte) 64);                    // le coeur tressaute (client)
        }
    }

    private void endCollapse(ServerLevel level) {
        if (heartId != null && level.getEntity(heartId) != null) level.getEntity(heartId).discard();
        heartId = null;
        setMode(RISING);
        playAnim(NihilarqueAnims.RELEVE);
        immobile(RISE_TICKS);
        Scheduler.later(level, NihilarqueAnims.STRIKE_TICKS[NihilarqueAnims.RELEVE], () -> {
            if (!isAlive()) return;
            sound(EndFamilyRegistry.SND_ARC_ROAR.get(), 3.5F);
            fx(level, FxKind.SHOCKWAVE, position().add(0, 0.2, 0), 10.0, VOID, 20);
            for (LivingEntity e : victims(position(), 8)) knock(e, 1.4, 0.6);
        });
    }

    /** Derniere forme : ailes de cristal, halo embrase ; toutes ses attaques s'accelerent (phase 4 du socle). */
    private void transform(ServerLevel level) {
        setMode(TRANSFORM);
        playAnim(NihilarqueAnims.TRANSFORMATION);
        immobile(TRANSFORM_TICKS);
        setAltMode(true);
        sound(EndFamilyRegistry.SND_ARC_TRANSFORM.get(), 4.0F);
        announce(level, "☠ NIHILARQUE RÉVÈLE SA FORME ULTIME !", 0xFF5050);
        Scheduler.later(level, NihilarqueAnims.STRIKE_TICKS[NihilarqueAnims.TRANSFORMATION], () -> {
            if (!isAlive()) return;
            sound(EndFamilyRegistry.SND_ARC_ROAR.get(), 4.0F);
            Vec3 c = heart(1.0F);
            fx(level, FxKind.BURST, c, 7.0, VOID, 20);
            fx(level, FxKind.SHOCKWAVE, position().add(0, 0.2, 0), 16.0, PALE, 24);
            level.sendParticles(EndFamilyRegistry.STAR_SPARK.get(), c.x, c.y, c.z, 120, 2.5, 2.5, 2.5, 0.6);
            level.sendParticles(EndFamilyRegistry.VOID_FLAME.get(), c.x, c.y, c.z, 80, 2.0, 2.0, 2.0, 0.4);
            hit(victims(position(), 12), 1.0 * damageMultiplier(), e -> knock(e, 1.8, 0.8));
        });
    }

    /** Vitrine et controles : passe tout de suite en derniere forme. */
    public void forceFinalForm(ServerLevel level) {
        transform(level);
    }

    private void aegisTick(ServerLevel level) {
        immobile(5);
        // il s'eleve et reste suspendu au-dessus de son trone
        this.setNoGravity(true);
        double ty = aegisBaseY + AEGIS_LIFT;
        this.setDeltaMovement(0, 0, 0);
        if (Math.abs(getY() - ty) > 0.05) this.setPos(getX(), getY() + (ty - getY()) * 0.08, getZ());
        if (modeTick == NihilarqueAnims.LENGTH_TICKS[NihilarqueAnims.EGIDE]) playAnim(NihilarqueAnims.EGIDE_MAINTIEN);
        List<NihilarqueWeakPoint> live = liveAnchors(level);
        if (modeTick % 4 == 0) {                                          // les cristaux nourrissent l'egide
            Vec3 h = heart(1.0F);
            for (NihilarqueWeakPoint wp : live) {
                Vec3 from = wp.position().add(0, 2.6, 0);
                level.addFreshEntity(SkillFxEntity.create(level, FxKind.BEAM, from, 0.35, VOID, 5).points(List.of(from, h)));
            }
        }
        if (modeTick % 30 == 0) fx(level, FxKind.DOME, position().add(0, 4.5, 0), 6.5, VOID, 32);
        int t = modeTick;
        if (t == 70 || t == 250 || t == 430) meteores(level);
        else if (t == 160 || t == 340 || t == 520) orbes(level);
        else if (t == 120 && !called && combatPhase() >= 3) {
            called = true;
            appel(level);
        }
        if (t == AEGIS_WARN) announce(level, "⚠ Le CATACLYSME approche : brisez les cristaux !", 0xFF4040);
        if (t >= AEGIS_MAX) {
            Vec3 center = hasHome() ? Vec3.atBottomCenterOf(getHomePosition()) : position();
            cataclysm(level, center, Math.max(16, getHomeRadius() + 2), List.of(), 2.2);
            for (UUID id : anchors) if (level.getEntity(id) instanceof NihilarqueWeakPoint wp) wp.restore();
            List<UUID> still = new ArrayList<>();
            for (UUID id : anchors) if (level.getEntity(id) instanceof NihilarqueWeakPoint wp && !wp.broken()) still.add(id);
            if (still.isEmpty()) {                                        // tous detruits entre-temps : on en refait
                setMode(NORMAL);
                startAegis(level);
                return;
            }
            announce(level, "☠ Cataclysme ! Les cristaux restants se reforment…", 0xFF4040);
            modeTick = 60;
        }
        if (live.isEmpty() && t > 10) collapse(level);
    }

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        if (shielded() && source.getEntity() != null && !source.is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY)) {
            if (tickCount - lastImmune > 8) {
                lastImmune = tickCount;
                level.playSound(null, getX(), getY() + 4, getZ(), EndFamilyRegistry.SND_ARC_AEGIS_HIT.get(), SoundSource.HOSTILE, 1.5F, 0.8F + random.nextFloat() * 0.2F);
                CombatTexts.above(this, 0, Payloads.CombatText.IMMUNE);
                if (source.getEntity() instanceof ServerPlayer p && mode() == AEGIS)
                    p.sendOverlayMessage(Component.literal("✦ Invulnérable : brisez les cristaux d'ancrage !").withColor(0xD88CFF));
            }
            return false;
        }
        boolean hurt = super.hurtServer(level, source, amount);
        if (hurt && isAlive() && !busy() && mode() == NORMAL && tickCount - lastHurtAnim > 40) {
            lastHurtAnim = tickCount;
            playAnim(NihilarqueAnims.DEGATS);
        }
        return hurt;
    }

    private void announce(ServerLevel level, String text, int color) {
        Component msg = Component.literal(text).withColor(color);
        for (ServerPlayer p : level.players()) if (p.distanceToSqr(this) < 64 * 64) p.sendOverlayMessage(msg);
    }

    @Override
    public void tick() {
        super.tick();
        if (this.level().isClientSide()) {
            if (this.deathTime > 0) EndFamilyFx.nihilarqueDeath(this);
            else EndFamilyFx.nihilarqueTick(this);
            return;
        }
        ServerLevel level = (ServerLevel) this.level();
        if (!this.isAlive()) return;
        modeTick++;
        if (mode() != AEGIS && !barHint().isEmpty()) setBarHint("");
        switch (mode()) {
            case AEGIS -> aegisTick(level);
            case COLLAPSE -> {
                if (heartId != null && level.getEntity(heartId) instanceof NihilarqueWeakPoint wp) placeHeart(wp);
                if (modeTick >= COLLAPSE_TICKS) endCollapse(level);
            }
            case RISING -> {
                if (modeTick >= RISE_TICKS) {
                    if (combatPhase() >= 4 && !finalForm()) transform(level);
                    else setMode(NORMAL);
                }
            }
            case TRANSFORM -> {
                if (modeTick >= TRANSFORM_TICKS) setMode(NORMAL);
            }
            default -> {
                if (this.isNoAi()) travel(Vec3.ZERO);                     // sans IA (vitrine) : la gravite s'applique quand meme
            }
        }
    }

    @Override
    public void handleEntityEvent(byte id) {
        if (id == 64) {
            heartPulse = tickCount;
            return;
        }
        super.handleEntityEvent(id);
    }

    /** Client : dernier coup recu au coeur (pour l'eclat du rendu). */
    public int heartPulse = -100;

    @Override
    public void die(DamageSource source) {
        if (level() instanceof ServerLevel sl) {
            clearAnchors(sl);
            if (heartId != null && sl.getEntity(heartId) != null) sl.getEntity(heartId).discard();
        }
        super.die(source);
    }

    @Override
    protected void readAdditionalSaveData(ValueInput in) {
        super.readAdditionalSaveData(in);
        this.setNoGravity(false);                                         // egide interrompue par un rechargement
    }

    /** Attaque jouee chez le client (-1 sinon). */
    public int clientAttack() {
        for (int i = NihilarqueAnims.EVEIL; i < NihilarqueAnims.DEGATS; i++) if (animStates[i].isStarted()) return i;
        return -1;
    }

    public float animMillis(int anim) {
        return animStates[anim].getTimeInMillis(this.tickCount);
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        if (random.nextInt(3) == 0) playSound(EndFamilyRegistry.SND_ARC_FLOAT.get(), 0.8F, 0.9F + random.nextFloat() * 0.2F);
    }

    @Override
    protected @Nullable SoundEvent getAmbientSound() {
        return EndFamilyRegistry.SND_ARC_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return EndFamilyRegistry.SND_ARC_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return EndFamilyRegistry.SND_ARC_DEATH.get();
    }

    @Override
    protected float getSoundVolume() {
        return 3.0F;
    }
}
