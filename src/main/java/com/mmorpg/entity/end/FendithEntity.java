package com.mmorpg.entity.end;

import com.mmorpg.combat.RpgCombat;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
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
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.EnumSet;

/**
 * Fendith : duelliste du Neant, guerrier de corps a corps de la famille de l'End. Rapide, fonce sur sa cible.
 * <ul>
 *   <li>Enchainement (1,6 s, contact) : trois taillades (0,45 / 0,8 / 1,15 s) : droite, revers gauche, double plongeante
 *       plus lourde ; chaque coup le fait avancer d'un pas.</li>
 *   <li>Estoc fantome (1,6 s, 3,5 a 10 blocs) : s'evanouit (0,5 s), reapparait dans le dos de la cible et la transperce
 *       (0,9 s) : gros degats et faiblesse.</li>
 *   <li>Tourbillon (1,8 s, contact) : tourne deux fois sur lui-meme lames tendues (0,8 a 1,4 s) dans un vortex de neant
 *       (rayon 2,8) qui blesse quatre fois et aspire.</li>
 * </ul>
 */
public class FendithEntity extends EndCreature {
    private static final int[] COMBO = {9, 16, 23};
    private static final int BLINK_TICK = 11;
    private int comboCooldown = 0, thrustCooldown = 40, spinCooldown = 60;

    public FendithEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "fendith", FendithAnims.LENGTH_TICKS, FendithAnims.STRIKE_TICKS);
        this.xpReward = 12;
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(2, new DuelGoal());
        this.goalSelector.addGoal(6, new WaterAvoidingRandomStrollGoal(this, 0.8));
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 12.0F));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    public Vec3 forward(float partial) {
        float yaw = Mth.lerp(partial, this.yBodyRotO, this.yBodyRot) * Mth.DEG_TO_RAD;
        return new Vec3(-Mth.sin(yaw), 0, Mth.cos(yaw));
    }

    /** Pointe de la lame tendue devant lui (estoc). */
    public Vec3 bladeTip(float partial) {
        return getPosition(partial).add(forward(partial).scale(1.6)).add(0, 1.1, 0);
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case FendithAnims.ENCHAINEMENT -> comboCooldown = 16 + random.nextInt(14);
            case FendithAnims.ESTOC -> {
                thrustCooldown = 110 + random.nextInt(50);
                comboCooldown = Math.max(comboCooldown, 10);
            }
            default -> {
                spinCooldown = 130 + random.nextInt(50);
                comboCooldown = Math.max(comboCooldown, 20);
                playSound(EndFamilyRegistry.SND_FEN_SPIN.get(), 1.4F, 1.0F);
            }
        }
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        if (anim == FendithAnims.ENCHAINEMENT && (tick == COMBO[1] || tick == COMBO[2])) slash(level, tick == COMBO[1] ? 1 : 2);
        if (anim == FendithAnims.ESTOC && tick == BLINK_TICK) blink(level, target);
        if (anim == FendithAnims.ESTOC && tick == BLINK_TICK - 2) {
            level.sendParticles(EndFamilyRegistry.VOID_WISP.get(), getX(), getY() + 1.0, getZ(), 16, 0.3, 0.6, 0.3, 0.06);
            playSound(EndFamilyRegistry.SND_FEN_VANISH.get(), 1.3F, 1.0F);
        }
        super.onAttackTick(level, anim, tick, target);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case FendithAnims.ENCHAINEMENT -> slash(level, 0);
            case FendithAnims.ESTOC -> thrust(level);
            case FendithAnims.TOURBILLON -> spin(level);
            default -> {
            }
        }
    }

    /** Taillade n (0 droite, 1 revers gauche, 2 double plongeante) : cone devant lui, arc de neant, petit pas en avant. */
    private void slash(ServerLevel level, int n) {
        Vec3 f = forward(1.0F);
        int hits = cone(level, 3.0, 0.45, n == 2 ? 1.2 : 0.8, 0.35);
        EndHazardEntity h = new EndHazardEntity(EndFamilyRegistry.END_HAZARD.get(), level);
        h.setup(this, EndHazardEntity.SLASH, n == 1 ? -2.4F : 2.4F, EndHazardEntity.SLASH_TICKS, 0.0);
        h.setPos(getX(), getY() + (n == 2 ? 0.9 : 1.05), getZ());
        h.setYRot(getYRot());
        h.setXRot(n == 0 ? -28.0F : n == 1 ? 24.0F : 80.0F);
        level.addFreshEntity(h);
        playSound(EndFamilyRegistry.SND_FEN_SLASH.get(), 1.2F, n == 2 ? 0.85F : 1.0F + n * 0.08F);
        if (hits > 0) playSound(EndFamilyRegistry.SND_FEN_HIT.get(), 1.1F, 0.95F + random.nextFloat() * 0.1F);
        if (!isNoAi()) setDeltaMovement(getDeltaMovement().add(f.scale(n == 2 ? 0.45 : 0.3)));
    }

    /** Touche les ennemis dans un cone devant lui ; renvoie le nombre de victimes. */
    private int cone(ServerLevel level, double range, double dotMin, double mult, double push) {
        Vec3 f = forward(1.0F);
        int n = 0;
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(range), e -> e != this && EndCreature.canHurt(this, e))) {
            Vec3 d = e.position().subtract(position()).multiply(1, 0, 1);
            double dist = d.length();
            if (dist > range + e.getBbWidth() * 0.5 || (dist > 0.6 && d.normalize().dot(f) < dotMin)) continue;
            RpgCombat.mobHit(this, e, mult);
            e.setDeltaMovement(e.getDeltaMovement().add(f.scale(push)).add(0, 0.1, 0));
            e.needsSync = true;
            Vec3 c = e.position().add(0, e.getBbHeight() * 0.6, 0);
            level.sendParticles(EndFamilyRegistry.STAR_SPARK.get(), c.x, c.y, c.z, 6, 0.2, 0.2, 0.2, 0.12);
            level.sendParticles(EndFamilyRegistry.VOID_FLAME.get(), c.x, c.y, c.z, 3, 0.1, 0.1, 0.1, 0.03);
            n++;
        }
        return n;
    }

    private void blink(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 dest;
        if (t != null) {
            Vec3 away = t.position().subtract(position()).multiply(1, 0, 1);
            away = away.lengthSqr() < 1.0E-4 ? forward(1.0F) : away.normalize();
            dest = t.position().add(away.scale(isNoAi() ? 0.2 : 1.5));
            if (isNoAi()) dest = dest.add(0, 0, -1.7);                    // vitrine : de biais, vers la camera
            if (!level.noCollision(this, getBoundingBox().move(dest.subtract(position())))) dest = t.position().subtract(away.scale(1.5));
        } else {
            dest = position().add(forward(1.0F).scale(4.0));
        }
        teleportTo(dest.x, dest.y, dest.z);
        if (t != null) {
            float yaw = (float) (Mth.atan2(t.getZ() - dest.z, t.getX() - dest.x) * Mth.RAD_TO_DEG) - 90.0F;
            setYRot(yaw);
            this.yBodyRot = yaw;
            this.yHeadRot = yaw;
        }
        level.sendParticles(EndFamilyRegistry.VOID_FLAME.get(), dest.x, dest.y + 1.0, dest.z, 12, 0.3, 0.6, 0.3, 0.04);
        level.sendParticles(EndFamilyRegistry.STAR_SPARK.get(), dest.x, dest.y + 1.0, dest.z, 8, 0.4, 0.7, 0.4, 0.05);
    }

    private void thrust(ServerLevel level) {
        int hits = 0;
        Vec3 f = forward(1.0F);
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(3.4), e -> e != this && EndCreature.canHurt(this, e))) {
            Vec3 d = e.position().subtract(position()).multiply(1, 0, 1);
            if (d.length() > 3.4 || (d.length() > 0.5 && d.normalize().dot(f) < 0.75)) continue;
            RpgCombat.mobHit(this, e, 1.6);
            e.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 80, 0), this);
            e.setDeltaMovement(e.getDeltaMovement().add(f.scale(0.6)).add(0, 0.15, 0));
            e.needsSync = true;
            hits++;
        }
        Vec3 tip = bladeTip(1.0F);
        level.sendParticles(EndFamilyRegistry.STAR_SPARK.get(), tip.x, tip.y, tip.z, 12, 0.15, 0.15, 0.15, 0.2);
        level.sendParticles(EndFamilyRegistry.VOID_FLAME.get(), tip.x, tip.y, tip.z, 8, 0.1, 0.1, 0.1, 0.06);
        playSound(EndFamilyRegistry.SND_FEN_THRUST.get(), 1.4F, 1.0F);
        if (hits > 0) playSound(EndFamilyRegistry.SND_FEN_HIT.get(), 1.3F, 0.8F);
        if (!isNoAi()) setDeltaMovement(getDeltaMovement().add(f.scale(0.5)));
    }

    private void spin(ServerLevel level) {
        EndHazardEntity h = new EndHazardEntity(EndFamilyRegistry.END_HAZARD.get(), level);
        h.setup(this, EndHazardEntity.VORTEX, 2.8F, EndHazardEntity.VORTEX_TICKS, 0.45);
        h.setPos(getX(), getY() + 0.05, getZ());
        level.addFreshEntity(h);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 18.0F : 6.0F;
    }

    @Override
    protected void serverTick(ServerLevel level) {
        if (comboCooldown > 0) comboCooldown--;
        if (thrustCooldown > 0) thrustCooldown--;
        if (spinCooldown > 0) spinCooldown--;
    }

    @Override
    protected void clientTick() {
        EndFamilyFx.fendithTick(this);
    }

    @Override
    protected void clientDeathTick() {
        EndFamilyFx.fendithDeath(this);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return EndFamilyRegistry.SND_FEN_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return EndFamilyRegistry.SND_FEN_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return EndFamilyRegistry.SND_FEN_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(EndFamilyRegistry.SND_FEN_STEP.get(), 0.3F, 1.0F + random.nextFloat() * 0.2F);
    }

    // ------------------------------------------------------------------------------------------ IA

    /** Fonce sur la cible ; enchainement au contact, estoc fantome a mi-distance, tourbillon quand on l'entoure. */
    private final class DuelGoal extends Goal {
        private int repath;

        DuelGoal() {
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
            if (t == null) return;
            if (busy()) {
                getNavigation().stop();
                return;
            }
            double d = distanceTo(t);
            getLookControl().setLookAt(t, 30.0F, 30.0F);
            if (d > 2.0 && --repath <= 0) {
                repath = 6;
                getNavigation().moveTo(t, 1.25);
            }
            if (!getSensing().hasLineOfSight(t)) return;
            int near = level().getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(3.0), e -> e != FendithEntity.this && EndCreature.canHurt(FendithEntity.this, e)).size();
            if (d < 2.8 && spinCooldown <= 0 && (near >= 2 || random.nextInt(3) == 0)) startAttack(FendithAnims.TOURBILLON, t);
            else if (d < 2.8 && comboCooldown <= 0) startAttack(FendithAnims.ENCHAINEMENT, t);
            else if (d > 3.5 && d < 10.0 && thrustCooldown <= 0) startAttack(FendithAnims.ESTOC, t);
        }
    }
}
