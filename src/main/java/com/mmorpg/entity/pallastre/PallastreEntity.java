package com.mmorpg.entity.pallastre;

import com.mmorpg.combat.RpgCombat;
import com.mmorpg.entity.RpgMonster;
import com.mmorpg.entity.dummy.TrainingDummyEntity;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.AnimationState;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.EnumSet;

/**
 * Pallastre : monstre trapu qui garde ses distances et crache de l'acide.
 * <ul>
 *   <li>Crachat (1 s) : recul et poche gonflee (telegraphe), jet rapide a l'instant d'impact de l'animation (0,4 s).</li>
 *   <li>Crachat charge (1,9 s) : se campe, cristaux dresses, son d'aspiration et lueurs qui convergent vers la gueule ;
 *       gros projectile en cloche (1,1 s) qui laisse une flaque d'acide au sol ; longue recuperation (fenetre pour punir).</li>
 * </ul>
 * Les animations sont declenchees par evenement d'entite ({@link #EVENT_ANIM} + indice) ; les degats tombent a l'instant
 * de frappe de l'animation ({@link PallastreAnims#STRIKE_TICKS}). La mort est animee (le corps reste 1,6 s).
 */
public class PallastreEntity extends RpgMonster {
    public static final byte EVENT_ANIM = 100;
    public static final int DEATH_TICKS = 34;
    private static final double MIN_RANGE = 4.5, MAX_RANGE = 13.0;

    public final AnimationState[] anims = new AnimationState[PallastreAnims.COUNT];
    private int attack = -1;
    private int attackTick;
    private int spitCooldown = 30;
    private int chargeCooldown = 80;
    private @Nullable LivingEntity attackTarget;

    public PallastreEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "pallastre");
        for (int i = 0; i < anims.length; i++) anims[i] = new AnimationState();
        this.xpReward = 12;
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(2, new SpitGoal());
        this.goalSelector.addGoal(6, new WaterAvoidingRandomStrollGoal(this, 0.8));
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 12.0F));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    // ------------------------------------------------------------------------------------------ attaques

    public boolean busy() {
        return attack >= 0;
    }

    /** Lance une attaque (serveur) : animation chez les clients, puis tir a l'instant de frappe. */
    public void startAttack(int anim, LivingEntity target) {
        if (busy() || !(this.level() instanceof ServerLevel level)) return;
        attack = anim;
        attackTick = 0;
        attackTarget = target;
        this.getNavigation().stop();
        level.broadcastEntityEvent(this, (byte) (EVENT_ANIM + anim));
        if (anim == PallastreAnims.CRACHAT_CHARGE) {
            playSound(PallastreRegistry.SND_CHARGE.get(), 1.4F, 1.0F);
            chargeCooldown = 160 + random.nextInt(60);
            spitCooldown = Math.max(spitCooldown, 50);
        } else {
            spitCooldown = 40 + random.nextInt(25);
        }
    }

    private void tickAttack(ServerLevel level) {
        if (attack < 0) return;
        attackTick++;
        LivingEntity t = attackTarget;
        if (t != null && t.isAlive()) {
            this.getLookControl().setLookAt(t, 40.0F, 30.0F);
            float yaw = (float) (Mth.atan2(t.getZ() - getZ(), t.getX() - getX()) * Mth.RAD_TO_DEG) - 90.0F;
            this.setYRot(Mth.approachDegrees(this.getYRot(), yaw, attackTick < PallastreAnims.STRIKE_TICKS[attack] ? 12.0F : 3.0F));
            this.yBodyRot = this.getYRot();
            this.yHeadRot = this.getYRot();
        }
        if (attackTick == PallastreAnims.STRIKE_TICKS[attack]) fire(level, attack == PallastreAnims.CRACHAT_CHARGE);
        if (attackTick >= PallastreAnims.LENGTH_TICKS[attack]) {
            attack = -1;
            attackTarget = null;
        }
    }

    /** Position de la gueule (monde), pour les tirs et les effets. */
    public Vec3 mouth(float partial) {
        float yaw = Mth.lerp(partial, this.yBodyRotO, this.yBodyRot) * Mth.DEG_TO_RAD;
        Vec3 p = this.getPosition(partial);
        return new Vec3(p.x - Mth.sin(yaw) * 1.05, p.y + 0.42, p.z + Mth.cos(yaw) * 1.05);
    }

    private void fire(ServerLevel level, boolean big) {
        Vec3 from = mouth(1.0F);
        LivingEntity t = attackTarget;
        Vec3 aim = t != null ? t.position().add(0, big ? 0.1 : t.getBbHeight() * 0.5, 0) : from.add(Vec3.directionFromRotation(0, getYRot()).scale(8));
        double horizSpeed = big ? 0.55 : 0.95;
        double dx = aim.x - from.x, dz = aim.z - from.z;
        double dist = Math.sqrt(dx * dx + dz * dz);
        double time = Math.max(4, dist / horizSpeed);
        if (t != null && !big) {                    // le petit crachat anticipe le deplacement de la cible
            Vec3 v = t.getDeltaMovement();
            aim = aim.add(v.x * time, 0, v.z * time);
            dx = aim.x - from.x;
            dz = aim.z - from.z;
            dist = Math.sqrt(dx * dx + dz * dz);
            time = Math.max(4, dist / horizSpeed);
        }
        double g = big ? AcidBallEntity.GRAVITY_BIG : AcidBallEntity.GRAVITY_SMALL;
        double vy = (aim.y - from.y) / time + 0.5 * g * time;
        AcidBallEntity ball = new AcidBallEntity(PallastreRegistry.ACID_BALL.get(), level);
        ball.setup(this, big, big ? 1.6 : 0.8);
        ball.setPos(from.x, from.y, from.z);
        ball.setDeltaMovement(dx / time, vy, dz / time);
        level.addFreshEntity(ball);
        playSound(PallastreRegistry.SND_SPIT.get(), big ? 1.4F : 1.0F, big ? 0.8F : 1.0F + (random.nextFloat() - 0.5F) * 0.2F);
        level.sendParticles(PallastreRegistry.ACID_DROP.get(), from.x, from.y, from.z, big ? 14 : 6, 0.12, 0.08, 0.12, 0.12);
        level.sendParticles(PallastreRegistry.ACID_GLOW.get(), from.x, from.y, from.z, big ? 8 : 3, 0.1, 0.1, 0.1, 0.02);
    }

    /** Les crachats touchent les ennemis habituels des monstres, et aussi les mannequins d'entrainement. */
    public static boolean canHurt(@Nullable Entity owner, Entity target) {
        if (target instanceof PallastreEntity || !(target instanceof LivingEntity le) || !le.isAlive()) return false;
        if (target instanceof TrainingDummyEntity) return true;
        return owner == null || RpgCombat.isEnemy(owner, target);
    }

    @Override
    public void aiStep() {
        super.aiStep();
        if (this.level() instanceof ServerLevel level) {
            if (spitCooldown > 0) spitCooldown--;
            if (chargeCooldown > 0) chargeCooldown--;
            tickAttack(level);
        } else {
            PallastreFx.clientTick(this);
        }
    }

    @Override
    public void handleEntityEvent(byte id) {
        if (id >= EVENT_ANIM && id < EVENT_ANIM + PallastreAnims.COUNT) {
            int i = id - EVENT_ANIM;
            for (AnimationState s : anims) s.stop();
            anims[i].start(this.tickCount);
            return;
        }
        super.handleEntityEvent(id);
    }

    // ------------------------------------------------------------------------------------------ mort, sons

    @Override
    protected void tickDeath() {
        this.deathTime++;
        if (this.level().isClientSide()) {
            PallastreFx.deathTick(this);
        } else if (this.deathTime >= DEATH_TICKS && !this.isRemoved()) {
            if (this.level() instanceof ServerLevel level) {
                level.sendParticles(PallastreRegistry.ACID_SPLASH.get(), getX(), getY() + 0.3, getZ(), 4, 0.5, 0.1, 0.5, 0);
                level.sendParticles(PallastreRegistry.ACID_GLOW.get(), getX(), getY() + 0.6, getZ(), 24, 0.6, 0.4, 0.6, 0.04);
            }
            this.level().broadcastEntityEvent(this, (byte) 60);
            this.remove(RemovalReason.KILLED);
        }
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return PallastreRegistry.SND_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return PallastreRegistry.SND_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return PallastreRegistry.SND_DEATH.get();
    }

    @Override
    public SoundSource getSoundSource() {
        return SoundSource.HOSTILE;
    }

    // ------------------------------------------------------------------------------------------ IA

    /** Garde la cible entre 4,5 et 13 blocs, crache des qu'elle est visible ; le gros crachat a sa propre recharge. */
    private final class SpitGoal extends Goal {
        private int strafeTicks;
        private boolean strafeLeft;

        SpitGoal() {
            this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
        }

        @Override
        public boolean canUse() {
            LivingEntity t = getTarget();
            return t != null && t.isAlive();
        }

        @Override
        public boolean requiresUpdateEveryTick() {
            return true;
        }

        @Override
        public void stop() {
            getNavigation().stop();
        }

        @Override
        public void tick() {
            LivingEntity t = getTarget();
            if (t == null || busy()) return;
            double d = distanceTo(t);
            boolean sees = getSensing().hasLineOfSight(t);
            getLookControl().setLookAt(t, 30.0F, 30.0F);
            if (d > MAX_RANGE || !sees) {
                getNavigation().moveTo(t, 1.0);
            } else if (d < MIN_RANGE) {
                Vec3 away = position().subtract(t.position()).normalize().scale(4.0).add(position());
                getNavigation().moveTo(away.x, away.y, away.z, 1.15);
            } else {
                getNavigation().stop();
                if (--strafeTicks <= 0) {
                    strafeTicks = 40 + random.nextInt(40);
                    strafeLeft = random.nextBoolean();
                }
                getMoveControl().strafe(0.0F, strafeLeft ? 0.35F : -0.35F);
            }
            if (!sees || d > MAX_RANGE + 2) return;
            if (chargeCooldown <= 0 && d > 5.5) startAttack(PallastreAnims.CRACHAT_CHARGE, t);
            else if (spitCooldown <= 0) startAttack(PallastreAnims.CRACHAT, t);
        }
    }
}
