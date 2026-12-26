package com.mmorpg.entity.end;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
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
 * Golith : golem de l'End. Lent, lourd, tres resistant ; avance sur sa cible et frappe a toutes les distances.
 * <ul>
 *   <li>Double poing (1,5 s, courte portee) : leve les deux poings et les abat devant lui (0,75 s) : onde de choc de
 *       pierre (rayon 3,2) qui blesse et projette en l'air.</li>
 *   <li>Ligne de pics (1,8 s, 4 a 13 blocs) : plante le poing dans le sol (0,95 s) : une ligne de pointes d'obsidienne
 *       file vers la cible sur 11 blocs (on l'esquive de cote).</li>
 *   <li>Rocher (2,0 s, 6 a 18 blocs) : arrache un bloc du sol, le hisse au-dessus de sa tete et le lance en cloche
 *       (1,15 s) la ou sera la cible : il se fracasse (degats de zone, eclats).</li>
 * </ul>
 */
public class GolithEntity extends EndCreature {
    private int fistCooldown = 10, spikeCooldown = 50, rockCooldown = 70;

    public GolithEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "golith", GolithAnims.LENGTH_TICKS, GolithAnims.STRIKE_TICKS);
        this.xpReward = 16;
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(2, new BruteGoal());
        this.goalSelector.addGoal(6, new WaterAvoidingRandomStrollGoal(this, 0.6));
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 14.0F));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    public Vec3 forward(float partial) {
        float yaw = Mth.lerp(partial, this.yBodyRotO, this.yBodyRot) * Mth.DEG_TO_RAD;
        return new Vec3(-Mth.sin(yaw), 0, Mth.cos(yaw));
    }

    /** Point d'impact des poings au sol (monde). */
    public Vec3 fists(float partial) {
        return this.getPosition(partial).add(forward(partial).scale(2.0));
    }

    /** Point ou le poing droit plante le sol (ligne de pics). */
    public Vec3 punch(float partial) {
        Vec3 f = forward(partial);
        return this.getPosition(partial).add(f.scale(1.9)).add(-f.z * 0.6, 0, f.x * 0.6);
    }

    /** Rocher tenu au-dessus de la tete (monde). */
    public Vec3 rockHold(float partial) {
        return this.getPosition(partial).add(forward(partial).scale(0.2)).add(0, 3.1, 0);
    }

    /** Coeur de neant dans la poitrine (monde). */
    public Vec3 core(float partial) {
        return this.getPosition(partial).add(forward(partial).scale(0.35)).add(0, 1.7, 0);
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case GolithAnims.POINGS -> fistCooldown = 45 + random.nextInt(20);
            case GolithAnims.PICS -> {
                spikeCooldown = 110 + random.nextInt(50);
                playSound(EndFamilyRegistry.SND_GOL_RUMBLE.get(), 1.3F, 1.0F);
            }
            default -> rockCooldown = 120 + random.nextInt(60);
        }
        fistCooldown = Math.max(fistCooldown, 20);
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        if (anim == GolithAnims.ROCHER && tick == 9) {                   // le rocher sort du sol
            Vec3 p = position().add(forward(1.0F).scale(1.1));
            playSound(EndFamilyRegistry.SND_GOL_TEAR.get(), 1.4F, 1.0F);
            level.sendParticles(EndFamilyRegistry.END_DUST.get(), p.x, p.y + 0.2, p.z, 12, 0.5, 0.1, 0.5, 0.04);
            level.sendParticles(EndFamilyRegistry.OBSIDIAN_CHIP.get(), p.x, p.y + 0.3, p.z, 8, 0.4, 0.1, 0.4, 0.15);
        }
        super.onAttackTick(level, anim, tick, target);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case GolithAnims.POINGS -> slam(level);
            case GolithAnims.PICS -> spikes(level, target);
            case GolithAnims.ROCHER -> rock(level, target);
            default -> {
            }
        }
    }

    private void slam(ServerLevel level) {
        Vec3 c = fists(1.0F);
        EndHazardEntity h = new EndHazardEntity(EndFamilyRegistry.END_HAZARD.get(), level);
        h.setup(this, EndHazardEntity.SHOCK, 3.2F, EndHazardEntity.SHOCK_TICKS + 10, 1.3);
        h.setPos(c.x, getY() + 0.02, c.z);
        level.addFreshEntity(h);
        playSound(EndFamilyRegistry.SND_GOL_FISTS.get(), 1.6F, 0.9F + random.nextFloat() * 0.15F);
        playSound(EndFamilyRegistry.SND_GOL_WAVE.get(), 1.3F, 1.0F);
        level.sendParticles(EndFamilyRegistry.END_DUST.get(), c.x, getY() + 0.2, c.z, 22, 1.0, 0.1, 1.0, 0.06);
        level.sendParticles(EndFamilyRegistry.OBSIDIAN_CHIP.get(), c.x, getY() + 0.3, c.z, 14, 0.7, 0.1, 0.7, 0.22);
    }

    private void spikes(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 from = punch(1.0F);
        Vec3 dir = t != null ? t.position().subtract(from).multiply(1, 0, 1) : forward(1.0F);
        if (dir.lengthSqr() < 1.0E-4) dir = forward(1.0F);
        dir = dir.normalize();
        EndHazardEntity h = new EndHazardEntity(EndFamilyRegistry.END_HAZARD.get(), level);
        h.setup(this, EndHazardEntity.SPIKE_LINE, 1.0F, EndHazardEntity.LINE_TICKS, 1.1);
        h.setPos(from.x, getY() + 0.02, from.z);
        h.setYRot((float) (Mth.atan2(dir.z, dir.x) * Mth.RAD_TO_DEG) - 90.0F);
        level.addFreshEntity(h);
        playSound(EndFamilyRegistry.SND_GOL_FISTS.get(), 1.4F, 1.1F);
        level.sendParticles(EndFamilyRegistry.END_DUST.get(), from.x, getY() + 0.2, from.z, 12, 0.5, 0.1, 0.5, 0.05);
        level.sendParticles(EndFamilyRegistry.OBSIDIAN_CHIP.get(), from.x, getY() + 0.3, from.z, 8, 0.4, 0.1, 0.4, 0.2);
    }

    private void rock(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 from = rockHold(1.0F).add(forward(1.0F).scale(0.8));
        Vec3 aim = t != null ? t.position().add(t.getDeltaMovement().multiply(10, 0, 10)) : position().add(forward(1.0F).scale(10));
        Vec3 d = aim.subtract(from);
        double horiz = Math.sqrt(d.x * d.x + d.z * d.z);
        int T = Mth.clamp((int) (horiz / 0.75), 8, 32);
        double g = EndShotEntity.BOULDER_GRAVITY;
        Vec3 v = new Vec3(d.x / T, (d.y + 0.5 * g * T * (T + 1)) / T, d.z / T);
        EndShotEntity s = new EndShotEntity(EndFamilyRegistry.END_SHOT.get(), level);
        s.setup(this, EndShotEntity.BOULDER, 1.4);
        s.setPos(from.x, from.y, from.z);
        s.setDeltaMovement(v);
        level.addFreshEntity(s);
        playSound(EndFamilyRegistry.SND_GOL_THROW.get(), 1.5F, 0.9F + random.nextFloat() * 0.15F);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 6.0F : 1.5F;
    }

    @Override
    protected void serverTick(ServerLevel level) {
        if (fistCooldown > 0) fistCooldown--;
        if (spikeCooldown > 0) spikeCooldown--;
        if (rockCooldown > 0) rockCooldown--;
    }

    @Override
    public boolean causeFallDamage(double fallDistance, float multiplier, DamageSource source) {
        return false;
    }

    @Override
    protected void clientTick() {
        EndFamilyFx.golithTick(this);
    }

    @Override
    protected void clientDeathTick() {
        EndFamilyFx.golithDeath(this);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return EndFamilyRegistry.SND_GOL_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return EndFamilyRegistry.SND_GOL_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return EndFamilyRegistry.SND_GOL_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(EndFamilyRegistry.SND_GOL_STEP.get(), 0.8F, 0.9F + random.nextFloat() * 0.15F);
    }

    // ------------------------------------------------------------------------------------------ IA

    /** Avance sur la cible ; poings au contact, pics a moyenne portee, rocher de loin. */
    private final class BruteGoal extends Goal {
        private int repath;

        BruteGoal() {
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
            getLookControl().setLookAt(t, 20.0F, 20.0F);
            if (d > 2.6 && --repath <= 0) {
                repath = 10;
                getNavigation().moveTo(t, 1.0);
            }
            if (!getSensing().hasLineOfSight(t)) return;
            if (d < 3.6 && fistCooldown <= 0) startAttack(GolithAnims.POINGS, t);
            else if (d > 4.0 && d < 13.0 && spikeCooldown <= 0) startAttack(GolithAnims.PICS, t);
            else if (d > 6.0 && d < 18.0 && rockCooldown <= 0) startAttack(GolithAnims.ROCHER, t);
        }
    }
}
