package com.mmorpg.entity.gobelin;

import com.mmorpg.combat.RpgCombat;
import com.mmorpg.entity.RpgMonster;
import com.mmorpg.entity.dummy.TrainingDummyEntity;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.AnimationState;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.List;

/**
 * Socle des gobelins (meme corps, attaques, effets et portees propres a chacun).
 * <p>Convention des animations (generees par art/famille_gobelin/generer.py) : 0 = repos, 1 = course, puis les
 * attaques, l'avant-derniere = degats (jouee quand il est touche hors attaque), la derniere = mort. Une attaque est
 * lancee par {@link #startAttack} : l'animation part chez les clients (evenement d'entite {@link #EVENT_ANIM} + indice),
 * puis {@link #onAttackTick} est appele a chaque tick serveur ; par defaut il appelle {@link #onStrike} a l'instant de
 * frappe de l'animation. La mort est animee : le corps reste le temps de l'animation de mort.</p>
 * <p>IA de deplacement commune : le gobelin court vers sa cible et s'arrete a sa portee preferee
 * ({@link #preferredRange}), recule si elle est plus pres que {@link #minRange} (tireurs), puis choisit une attaque
 * dans {@link #chooseAttack}. Les sauts ({@link #leap}) sont simules aussi sans IA (vitrine).</p>
 */
public abstract class GoblinCreature extends RpgMonster {
    public static final byte EVENT_ANIM = 100;
    private static final EntityDataAccessor<Boolean> ALERT = SynchedEntityData.defineId(GoblinCreature.class, EntityDataSerializers.BOOLEAN);

    public final AnimationState[] anims;
    private final int[] lengthTicks, strikeTicks;
    protected int attack = -1;
    protected int attackTick;
    protected @Nullable LivingEntity attackTarget;
    /** Saut en cours (ticks restants) : vitesse imposee, gravite simulee sans IA. */
    protected int leapTicks;
    private int lastHurtAnim = -100;

    /** Vitrine : journal des sons joues (la capture Xvfb n'a pas de sortie audio ; sert au montage de la video). */
    public static java.util.function.@Nullable Consumer<String> soundLog;

    public static void logSound(net.minecraft.sounds.SoundEvent sound, float volume, float pitch) {
        var log = soundLog;
        if (log != null) log.accept(String.format(java.util.Locale.ROOT, "%s %.2f %.2f", BuiltInRegistries.SOUND_EVENT.getKey(sound), volume, pitch));
    }

    @Override
    public void playSound(net.minecraft.sounds.SoundEvent sound, float volume, float pitch) {
        super.playSound(sound, volume, pitch);
        logSound(sound, volume, pitch);
    }

    protected GoblinCreature(EntityType<? extends Monster> type, Level level, String key, int[] lengthTicks, int[] strikeTicks) {
        super(type, level, key);
        this.lengthTicks = lengthTicks;
        this.strikeTicks = strikeTicks;
        this.anims = new AnimationState[lengthTicks.length];
        for (int i = 0; i < anims.length; i++) anims[i] = new AnimationState();
        this.xpReward = 7;
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(ALERT, false);
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(6, new WaterAvoidingRandomStrollGoal(this, 0.8) {
            @Override
            public boolean canUse() {
                return getTarget() == null && !busy() && super.canUse();
            }
        });
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 12.0F));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this, GoblinCreature.class).setAlertOthers());
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    /** Vrai quand le gobelin a une cible (synchronise). */
    public boolean alert() {
        return this.entityData.get(ALERT);
    }

    public int hurtAnim() {
        return anims.length - 2;
    }

    public int deathAnim() {
        return anims.length - 1;
    }

    public int deathTicks() {
        return lengthTicks[deathAnim()] + 10;
    }

    public int strikeTick(int anim) {
        return strikeTicks[anim];
    }

    public int lengthTicks(int anim) {
        return lengthTicks[anim];
    }

    /** Attaque jouee en ce moment chez le client (-1 sinon). */
    public int clientAttack() {
        for (int i = 2; i < anims.length - 2; i++) if (anims[i].isStarted()) return i;
        return -1;
    }

    /** Temps (ms) depuis le debut de l'animation chez le client. */
    public float animMillis(int anim) {
        return anims[anim].getTimeInMillis(this.tickCount);
    }

    public boolean busy() {
        return attack >= 0;
    }

    /** Lance une attaque (serveur) : animation chez les clients, puis {@link #onAttackTick} a chaque tick. */
    public void startAttack(int anim, LivingEntity target) {
        if (busy() || !(this.level() instanceof ServerLevel level)) return;
        attack = anim;
        attackTick = 0;
        attackTarget = target;
        this.getNavigation().stop();
        level.broadcastEntityEvent(this, (byte) (EVENT_ANIM + anim));
        onAttackStart(level, anim, target);
    }

    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
    }

    /** Par defaut : frappe a l'instant de frappe de l'animation. */
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        if (tick == strikeTicks[anim]) onStrike(level, anim, target);
    }

    protected abstract void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target);

    /** Vitesse de rotation vers la cible pendant une attaque (degres par tick) avant et apres la frappe. */
    protected float turnSpeed(int anim, boolean beforeStrike) {
        return beforeStrike ? 14.0F : 4.0F;
    }

    /** Distance a laquelle le gobelin s'arrete devant sa cible. */
    protected abstract double preferredRange();

    /** En dessous, il recule (0 : jamais). */
    protected double minRange() {
        return 0.0;
    }

    /** Vitesse de course (multiplicateur de navigation). */
    protected double chaseSpeed() {
        return 1.15;
    }

    /** Choix d'une attaque (serveur, hors attaque, cible vivante a portee de vue). d = distance a la cible. */
    protected abstract void chooseAttack(ServerLevel level, LivingEntity target, double d);

    /** Vitrine : distance au mannequin a laquelle l'attaque est montree. */
    public double showcaseDistance(int anim) {
        return preferredRange();
    }

    /** Vitrine : largeur a cadrer depuis le mannequin (plus grande que la distance si le gobelin recule pendant l'attaque). */
    public double showcaseSpan(int anim) {
        return showcaseDistance(anim);
    }

    /** Les attaques des gobelins touchent les ennemis habituels des monstres et les mannequins, jamais un autre gobelin. */
    public static boolean canHurt(@Nullable Entity owner, Entity target) {
        if (target instanceof GoblinCreature || !(target instanceof LivingEntity le) || !le.isAlive()) return false;
        if (target instanceof TrainingDummyEntity) return true;
        return owner == null || RpgCombat.isEnemy(owner, target);
    }

    /** Victimes dans un cercle (rayon r autour de c, hauteur h). */
    public List<LivingEntity> victims(ServerLevel level, Vec3 c, double r, double h) {
        return level.getEntitiesOfClass(LivingEntity.class, new AABB(c.x - r, c.y - 0.5, c.z - r, c.x + r, c.y + h, c.z + r),
                e -> e.distanceToSqr(c.x, e.getY(), c.z) <= r * r && canHurt(this, e));
    }

    /** Victimes dans un cone devant le gobelin (demi-angle en degres). */
    public List<LivingEntity> cone(ServerLevel level, double range, double halfAngle) {
        Vec3 fwd = Vec3.directionFromRotation(0, getYRot());
        double cos = Math.cos(Math.toRadians(halfAngle));
        return victims(level, position(), range, 2.5).stream().filter(e -> {
            Vec3 d = new Vec3(e.getX() - getX(), 0, e.getZ() - getZ());
            return d.lengthSqr() < 0.6 || d.normalize().dot(fwd) >= cos;
        }).toList();
    }

    /** Avance prevue d'une cible en 'ticks' ticks (horizontale, bornee a 'max' blocs). */
    public static Vec3 lead(LivingEntity t, int ticks, double max) {
        if (!(t instanceof Player)) return Vec3.ZERO;              // seuls les joueurs bougent de facon previsible
        Vec3 v = t.getDeltaMovement().multiply(ticks, 0, ticks);
        return v.lengthSqr() > max * max ? v.normalize().scale(max) : v;
    }

    /** Point au sol devant le gobelin (distance dist). */
    public Vec3 ahead(double dist) {
        return position().add(Vec3.directionFromRotation(0, getYRot()).scale(dist));
    }

    /** Saut scripte vers 'to' en 'ticks' ticks (parabole de hauteur 'height') : meme trajet avec ou sans IA. */
    protected void leap(Vec3 to, int ticks, double height) {
        leapFrom = position();
        leapTo = to;
        leapTotal = Math.max(1, ticks);
        leapHeight = height;
        leapTicks = leapTotal;
        setNoGravity(true);
    }

    private Vec3 leapFrom = Vec3.ZERO, leapTo = Vec3.ZERO;
    private int leapTotal = 1;
    private double leapHeight;

    private void tickLeap() {
        leapTicks--;
        double t = 1.0 - leapTicks / (double) leapTotal;
        Vec3 p = leapFrom.lerp(leapTo, t).add(0, leapHeight * 4 * t * (1 - t), 0);
        move(MoverType.SELF, p.subtract(position()));
        setDeltaMovement(Vec3.ZERO);
        if (leapTicks <= 0) setNoGravity(false);
    }

    private void tickAttack(ServerLevel level) {
        if (attack < 0) return;
        attackTick++;
        LivingEntity t = attackTarget;
        if (t != null && t.isAlive()) {
            this.getLookControl().setLookAt(t, 40.0F, 30.0F);
            float yaw = (float) (Mth.atan2(t.getZ() - getZ(), t.getX() - getX()) * Mth.RAD_TO_DEG) - 90.0F;
            this.setYRot(Mth.approachDegrees(this.getYRot(), yaw, turnSpeed(attack, attackTick < strikeTicks[attack])));
            this.yBodyRot = this.getYRot();
            this.yHeadRot = this.getYRot();
        }
        int a = attack;
        onAttackTick(level, a, attackTick, t != null && t.isAlive() ? t : null);
        if (attack == a && attackTick >= lengthTicks[a]) {
            attack = -1;
            attackTarget = null;
        }
    }

    private void tickChase(ServerLevel level) {
        if (busy() || isNoAi()) return;
        LivingEntity t = getTarget();
        if (t == null || !t.isAlive()) return;
        double d = distanceTo(t);
        boolean sees = getSensing().hasLineOfSight(t);
        this.getLookControl().setLookAt(t, 30.0F, 30.0F);
        if (minRange() > 0 && d < minRange() && sees) {                 // tireur : recule en gardant la cible en vue
            Vec3 away = position().subtract(t.position()).multiply(1, 0, 1).normalize().scale(4.0);
            if (tickCount % 10 == 0) getNavigation().moveTo(getX() + away.x, getY(), getZ() + away.z, chaseSpeed());
        } else if (d > preferredRange() || !sees) {
            if (tickCount % 6 == 0 || getNavigation().isDone()) getNavigation().moveTo(t, chaseSpeed());
        } else {
            getNavigation().stop();
            float yaw = (float) (Mth.atan2(t.getZ() - getZ(), t.getX() - getX()) * Mth.RAD_TO_DEG) - 90.0F;
            setYRot(Mth.approachDegrees(getYRot(), yaw, 20.0F));
            yBodyRot = getYRot();
        }
        if (sees && !busy()) chooseAttack(level, t, d);
    }

    @Override
    public void aiStep() {
        super.aiStep();
        if (this.level() instanceof ServerLevel level) {
            boolean al = getTarget() != null && getTarget().isAlive();
            if (al != alert()) this.entityData.set(ALERT, al);
            tickAttack(level);
            if (isAlive()) tickChase(level);
            if (leapTicks > 0) tickLeap();
            serverTick(level);
        } else {
            for (int i = 2; i < anims.length - 1; i++)       // fin des attaques et des degats (jouees une fois)
                if (anims[i].isStarted() && anims[i].getTimeInMillis(this.tickCount) > lengthTicks[i] * 50.0F + 100.0F) anims[i].stop();
            clientTick();
        }
    }

    protected void serverTick(ServerLevel level) {
    }

    protected void clientTick() {
    }

    protected void clientDeathTick() {
    }

    @Override
    public boolean causeFallDamage(double fallDistance, float multiplier, DamageSource source) {
        return leapTicks <= 0 && attack < 0 && super.causeFallDamage(fallDistance, multiplier, source);
    }

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        boolean hurt = super.hurtServer(level, source, amount);
        if (hurt && isAlive() && !busy() && tickCount - lastHurtAnim > 12) {
            lastHurtAnim = tickCount;
            level.broadcastEntityEvent(this, (byte) (EVENT_ANIM + hurtAnim()));
        }
        return hurt;
    }

    @Override
    public void handleEntityEvent(byte id) {
        if (id >= EVENT_ANIM && id < EVENT_ANIM + anims.length) {
            for (AnimationState s : anims) s.stop();
            anims[id - EVENT_ANIM].start(this.tickCount);
            return;
        }
        super.handleEntityEvent(id);
    }

    @Override
    public void die(DamageSource source) {
        super.die(source);
        attack = -1;
        leapTicks = 0;
        setNoGravity(false);
    }

    @Override
    protected void tickDeath() {
        this.deathTime++;
        if (this.level().isClientSide()) {
            clientDeathTick();
        } else if (this.deathTime >= deathTicks() && !this.isRemoved()) {
            if (this.level() instanceof ServerLevel level) {
                level.sendParticles(ParticleTypes.POOF, getX(), getY() + 0.3, getZ(), 12, 0.4, 0.2, 0.4, 0.02);
                level.sendParticles(GoblinRegistry.DEBRIS.get(), getX(), getY() + 0.3, getZ(), 6, 0.3, 0.1, 0.3, 0.1);
            }
            this.level().broadcastEntityEvent(this, (byte) 60);
            this.remove(RemovalReason.KILLED);
        }
    }

    @Override
    public SoundSource getSoundSource() {
        return SoundSource.HOSTILE;
    }
}
