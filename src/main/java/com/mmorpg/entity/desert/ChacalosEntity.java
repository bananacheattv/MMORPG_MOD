package com.mmorpg.entity.desert;

import com.mmorpg.combat.RpgCombat;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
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
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.EnumSet;

/**
 * Chacalos : chacal squelette, chasseur rapide de la famille des squelettes du desert. Court vers sa cible et la harcele.
 * <ul>
 *   <li>Morsure (0,8 s) : se ramasse et claque des machoires devant lui (frappe a 0,35 s).</li>
 *   <li>Bond (1,6 s) : s'aplatit en tremblant (telegraphe), bondit sur la cible depuis 4 a 11 blocs et retombe
 *       gueule ouverte (1,0 s) : morsure lourde si la cible est encore la, gerbe de sable et petite onde de choc.</li>
 *   <li>Hurlement (1,9 s) : s'assoit et hurle au ciel ; a 1,0 s une onde d'ame s'elargit autour de lui (affaiblit,
 *       ralentit, repousse ; un saut au bon moment passe au-dessus) et la meute proche accourt, plus rapide.</li>
 * </ul>
 */
public class ChacalosEntity extends BoneCreature {
    private static final double BITE_RANGE = 2.4;
    private int biteCooldown = 10, leapCooldown = 40, howlCooldown = 80;
    private boolean leaping, landed;

    public ChacalosEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "chacalos", ChacalosAnims.LENGTH_TICKS, ChacalosAnims.STRIKE_TICKS);
        this.xpReward = 8;
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(2, new HuntGoal());
        this.goalSelector.addGoal(6, new WaterAvoidingRandomStrollGoal(this, 0.7));
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 12.0F));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this).setAlertOthers(ChacalosEntity.class));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    /** Museau (monde), au bout de la gueule. */
    public Vec3 muzzle(float partial) {
        float yaw = Mth.lerp(partial, this.yBodyRotO, this.yBodyRot) * Mth.DEG_TO_RAD;
        Vec3 p = this.getPosition(partial);
        return new Vec3(p.x - Mth.sin(yaw) * 1.05, p.y + 0.72, p.z + Mth.cos(yaw) * 1.05);
    }

    /** Centre du coeur d'ame dans la cage thoracique (monde). */
    public Vec3 soulCore(float partial) {
        float yaw = Mth.lerp(partial, this.yBodyRotO, this.yBodyRot) * Mth.DEG_TO_RAD;
        Vec3 p = this.getPosition(partial);
        return new Vec3(p.x - Mth.sin(yaw) * 0.12, p.y + 0.62, p.z + Mth.cos(yaw) * 0.12);
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        if (anim == ChacalosAnims.BOND) {
            leapCooldown = 110 + random.nextInt(50);
            biteCooldown = Math.max(biteCooldown, 30);
            leaping = landed = false;
            playSound(DesertFamilyRegistry.SND_CHACAL_GROWL.get(), 1.1F, 1.0F + random.nextFloat() * 0.1F);
        } else if (anim == ChacalosAnims.HURLEMENT) {
            howlCooldown = 260 + random.nextInt(80);
            biteCooldown = Math.max(biteCooldown, 25);
            leapCooldown = Math.max(leapCooldown, 30);
        } else {
            biteCooldown = 18 + random.nextInt(10);
        }
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        if (anim == ChacalosAnims.BOND) {
            if (tick == 12) leap(level, target);
            if (leaping && !landed && tick > 14 && (onGround() || tick >= 26)) land(level, target);
            if (tick == lengthTicks(anim) - 1 && leaping && !landed) land(level, target);
            return;
        }
        if (anim == ChacalosAnims.HURLEMENT && tick == 2) playSound(DesertFamilyRegistry.SND_CHACAL_HOWL.get(), 2.0F, 0.95F + random.nextFloat() * 0.1F);
        super.onAttackTick(level, anim, tick, target);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return leaping ? 0.0F : beforeStrike ? 14.0F : 4.0F;
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == ChacalosAnims.MORSURE) bite(level, target, 0.9, BITE_RANGE);
        else if (anim == ChacalosAnims.HURLEMENT) howl(level);
    }

    private boolean bite(ServerLevel level, @Nullable LivingEntity t, double mult, double range) {
        Vec3 m = muzzle(1.0F);
        playSound(DesertFamilyRegistry.SND_CHACAL_BITE.get(), 1.0F, 0.9F + random.nextFloat() * 0.2F);
        level.sendParticles(DesertFamilyRegistry.BONE_CHIP.get(), m.x, m.y, m.z, 3, 0.1, 0.1, 0.1, 0.05);
        if (t == null || t.distanceToSqr(m) > range * range || !canHurt(this, t)) return false;
        RpgCombat.mobHit(this, t, mult);
        level.sendParticles(DesertFamilyRegistry.SOUL_WISP.get(), t.getX(), t.getY() + t.getBbHeight() * 0.6, t.getZ(), 5, 0.2, 0.2, 0.2, 0.02);
        return true;
    }

    private void leap(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 aim = t != null ? t.position() : position().add(Vec3.directionFromRotation(0, getYRot()).scale(6));
        Vec3 d = aim.subtract(position());
        double dist = Math.sqrt(d.x * d.x + d.z * d.z);
        Vec3 dir = dist > 0.01 ? new Vec3(d.x / dist, 0, d.z / dist) : Vec3.directionFromRotation(0, getYRot());
        double reach = Math.max(0.0, dist - 1.2), flight = 9.0;        // s'arrete devant la cible, gueule sur elle
        double h = Mth.clamp(reach / flight, 0.25, 1.15);
        setDeltaMovement(dir.x * h, 0.36 + Mth.clamp(d.y, 0.0, 2.0) * 0.08, dir.z * h);
        needsSync = true;
        leaping = true;
        playSound(DesertFamilyRegistry.SND_CHACAL_LEAP.get(), 1.2F, 0.95F + random.nextFloat() * 0.1F);
        level.sendParticles(DesertFamilyRegistry.SAND_PUFF.get(), getX(), getY() + 0.1, getZ(), 10, 0.3, 0.05, 0.3, 0.04);
    }

    private void land(ServerLevel level, @Nullable LivingEntity t) {
        landed = true;
        playSound(DesertFamilyRegistry.SND_CHACAL_LAND.get(), 1.3F, 0.9F + random.nextFloat() * 0.15F);
        for (int i = 0; i < 22; i++) {               // gerbe de sable en couronne
            double a = i / 22.0 * Math.PI * 2, s = 0.16 + random.nextDouble() * 0.08;
            level.sendParticles(DesertFamilyRegistry.SAND_PUFF.get(), getX() + Math.cos(a) * 0.5, getY() + 0.1, getZ() + Math.sin(a) * 0.5, 0,
                    Math.cos(a) * s, 0.08 + random.nextDouble() * 0.06, Math.sin(a) * s, 1.0);
        }
        level.sendParticles(DesertFamilyRegistry.BONE_CHIP.get(), getX(), getY() + 0.2, getZ(), 4, 0.3, 0.05, 0.3, 0.1);
        boolean bit = bite(level, t, 1.3, BITE_RANGE + 0.4);
        if (bit && t != null) t.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 30, 1), this);
        setDeltaMovement(getDeltaMovement().multiply(0.2, 1.0, 0.2));
    }

    private void howl(ServerLevel level) {
        BoneHazardEntity h = new BoneHazardEntity(DesertFamilyRegistry.BONE_HAZARD.get(), level);
        h.setup(this, BoneHazardEntity.HOWL, 6.5F, BoneHazardEntity.HOWL_TICKS + 10, 0.5);
        h.setPos(getX(), getY() + 0.05, getZ());
        level.addFreshEntity(h);
        Vec3 c = soulCore(1.0F);
        level.sendParticles(DesertFamilyRegistry.SOUL_WISP.get(), c.x, c.y + 0.3, c.z, 24, 0.25, 0.4, 0.25, 0.08);
        LivingEntity target = getTarget();
        for (ChacalosEntity pack : level.getEntitiesOfClass(ChacalosEntity.class, getBoundingBox().inflate(16.0), e -> e != this && e.isAlive())) {
            if (target != null && pack.getTarget() == null) pack.setTarget(target);      // appel de la meute
            pack.addEffect(new MobEffectInstance(MobEffects.SPEED, 120, 1), this);
        }
        addEffect(new MobEffectInstance(MobEffects.SPEED, 120, 0), this);
    }

    @Override
    protected void clientTick() {
        DesertFamilyFx.chacalosTick(this);
    }

    @Override
    protected void clientDeathTick() {
        DesertFamilyFx.chacalosDeath(this);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return DesertFamilyRegistry.SND_CHACAL_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return DesertFamilyRegistry.SND_CHACAL_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return DesertFamilyRegistry.SND_CHACAL_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(DesertFamilyRegistry.SND_CHACAL_STEP.get(), 0.35F, 0.9F + random.nextFloat() * 0.25F);
    }

    // ------------------------------------------------------------------------------------------ IA

    @Override
    protected void serverTick(ServerLevel level) {
        if (biteCooldown > 0) biteCooldown--;
        if (leapCooldown > 0) leapCooldown--;
        if (howlCooldown > 0) howlCooldown--;
        if (!busy()) leaping = false;
        if (isNoAi() && isAlive() && (leaping || !onGround())) travel(Vec3.ZERO);   // sans IA (vitrine), le moteur n'appelle pas travel
    }

    /** Court sur la cible ; mord au contact, bondit de loin, hurle quand la cible est a portee de l'onde. */
    private final class HuntGoal extends Goal {
        private int repath;

        HuntGoal() {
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
            getLookControl().setLookAt(t, 30.0F, 30.0F);
            double d = distanceTo(t);
            boolean sees = getSensing().hasLineOfSight(t);
            if (d > 1.6 && --repath <= 0) {
                repath = 5;
                getNavigation().moveTo(t, 1.25);
            } else if (d <= 1.6) {
                getNavigation().stop();
            }
            if (!sees) return;
            if (howlCooldown <= 0 && d < 5.5) startAttack(ChacalosAnims.HURLEMENT, t);
            else if (leapCooldown <= 0 && d > 4.0 && d < 11.0 && onGround()) startAttack(ChacalosAnims.BOND, t);
            else if (biteCooldown <= 0 && d < BITE_RANGE + 0.4) startAttack(ChacalosAnims.MORSURE, t);
        }
    }
}
