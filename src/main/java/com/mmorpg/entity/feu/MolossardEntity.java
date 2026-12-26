package com.mmorpg.entity.feu;

import com.mmorpg.combat.RpgCombat;
import net.minecraft.core.BlockPos;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MoverType;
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
 * Molossard : molosse de feu de la famille de feu. Fonce sur sa proie et ne la lache plus.
 * <ul>
 *   <li>Crocs (1,0 s) : deux morsures coup sur coup (0,3 et 0,6 s) juste devant lui, chacune brule.</li>
 *   <li>Ruee (1,6 s) : gratte le sol puis charge tout droit (0,55 s) pendant 0,8 s, criniere couchee : le premier qu'il
 *       percute est renverse (gros recul, projete en l'air) et s'enflamme ; on l'esquive de cote.</li>
 *   <li>Embrasement (1,8 s) : se dresse et retombe en rugissant (0,95 s) : un mur de flammes part de lui en anneau (5 blocs,
 *       touche une fois), puis sa criniere brule pendant 5 s : il va plus vite et brule qui reste colle a lui.</li>
 * </ul>
 */
public class MolossardEntity extends FlameCreature {
    public static final float RENDER_SCALE = 0.8F;
    private static final double K = RENDER_SCALE / 0.5;
    private static final EntityDataAccessor<Integer> BLAZE = SynchedEntityData.defineId(MolossardEntity.class, EntityDataSerializers.INT);
    private static final int BLAZE_TICKS = 100, RUSH_TICKS = 16;
    private int biteCooldown = 10, rushCooldown = 50, blazeCooldown = 100, rushTicks;
    private @Nullable Vec3 rushDir;

    public MolossardEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "molossard", MolossardAnims.LENGTH_TICKS, MolossardAnims.STRIKE_TICKS);
        this.xpReward = 9;
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(BLAZE, 0);
    }

    /** Criniere embrasee (aura) en cours. */
    public boolean blazing() {
        return this.entityData.get(BLAZE) > 0;
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(2, new HuntGoal());
        this.goalSelector.addGoal(6, new WaterAvoidingRandomStrollGoal(this, 0.8));
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 12.0F));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    private Vec3 forward(float partial) {
        float yaw = Mth.lerp(partial, this.yBodyRotO, this.yBodyRot) * Mth.DEG_TO_RAD;
        return new Vec3(-Mth.sin(yaw), 0, Mth.cos(yaw));
    }

    /** Gueule (monde). */
    public Vec3 mouth(float partial) {
        return this.getPosition(partial).add(forward(partial).scale(0.92 * K)).add(0, 0.47 * K, 0);
    }

    /** Criniere (monde), i = 0 nuque .. 2 epaules. */
    public Vec3 mane(float partial, int i) {
        return this.getPosition(partial).add(forward(partial).scale((10 - 5 * i) / 32.0 * K)).add(0, (0.85 - 0.04 * i) * K, 0);
    }

    /** Panache de la queue (monde). */
    public Vec3 tail(float partial) {
        return this.getPosition(partial).add(forward(partial).scale(-0.72 * K)).add(0, 0.78 * K, 0);
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case MolossardAnims.RUEE -> {
                rushCooldown = 110 + random.nextInt(40);
                playSound(FireFamilyRegistry.SND_HOUND_BARK.get(), 1.4F, 0.9F);
            }
            case MolossardAnims.EMBRASEMENT -> blazeCooldown = 260 + random.nextInt(60);
            default -> {
                biteCooldown = 22 + random.nextInt(10);
                playSound(FireFamilyRegistry.SND_HOUND_GROWL.get(), 1.0F, 1.0F);
            }
        }
        biteCooldown = Math.max(biteCooldown, 12);
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        if (anim == MolossardAnims.CROCS && tick == 12) bite(level, 0.9);
        if (anim == MolossardAnims.EMBRASEMENT && tick == 8) playSound(FireFamilyRegistry.SND_HOUND_BLAZE.get(), 1.5F, 1.0F);
        super.onAttackTick(level, anim, tick, target);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        if (attack == MolossardAnims.RUEE) return beforeStrike ? 14.0F : 0.0F;
        return beforeStrike ? 12.0F : 4.0F;
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case MolossardAnims.CROCS -> bite(level, 0.9);
            case MolossardAnims.RUEE -> {
                rushDir = forward(1.0F);
                rushTicks = RUSH_TICKS;
                playSound(FireFamilyRegistry.SND_HOUND_RUSH.get(), 1.5F, 1.0F);
            }
            case MolossardAnims.EMBRASEMENT -> blaze(level);
            default -> {
            }
        }
    }

    private void bite(ServerLevel level, double mult) {
        Vec3 f = forward(1.0F), m = mouth(1.0F);
        playSound(FireFamilyRegistry.SND_HOUND_BITE.get(), 1.2F, 0.9F + random.nextFloat() * 0.2F);
        level.sendParticles(FireFamilyRegistry.EMBER.get(), m.x, m.y, m.z, 6, 0.15, 0.15, 0.15, 0.1);
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(2.6, 1.0, 2.6), e -> canHurt(this, e))) {
            Vec3 d = e.position().subtract(position()).multiply(1, 0, 1);
            if (d.length() > 2.6 + e.getBbWidth() * 0.5 || (d.lengthSqr() > 0.01 && d.normalize().dot(f) < 0.45)) continue;
            RpgCombat.mobHit(this, e, mult);
            ignite(e, 1.5F);
        }
    }

    private void rushTick(ServerLevel level) {
        rushTicks--;
        Vec3 v = (rushDir != null ? rushDir : forward(1.0F)).scale(0.85);
        if (isNoAi()) move(MoverType.SELF, v);                                   // vitrine (sans IA, le moteur ne deplace pas)
        else setDeltaMovement(v.x, getDeltaMovement().y, v.z);
        if (rushTicks % 2 == 0) level.sendParticles(FireFamilyRegistry.EMBER.get(), getX(), getY() + 0.2, getZ(), 4, 0.4, 0.1, 0.4, 0.04);
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().move(v.scale(0.8)).inflate(0.4), e -> canHurt(this, e))) {
            RpgCombat.mobHit(this, e, 1.5);
            ignite(e, 3.0F);
            e.push(v.x * 1.6, 0.6, v.z * 1.6);
            e.needsSync = true;
            playSound(FireFamilyRegistry.SND_HOUND_RAM.get(), 1.5F, 0.9F + random.nextFloat() * 0.15F);
            level.sendParticles(FireFamilyRegistry.FLAME.get(), e.getX(), e.getY() + e.getBbHeight() * 0.5, e.getZ(), 12, 0.3, 0.3, 0.3, 0.06);
            level.sendParticles(FireFamilyRegistry.ASH.get(), e.getX(), e.getY() + 0.2, e.getZ(), 10, 0.4, 0.1, 0.4, 0.05);
            rushTicks = 0;
            break;
        }
        if (rushTicks <= 0) setDeltaMovement(getDeltaMovement().multiply(0.2, 1, 0.2));
    }

    private void blaze(ServerLevel level) {
        FireHazardEntity h = new FireHazardEntity(FireFamilyRegistry.FIRE_HAZARD.get(), level);
        h.setup(this, FireHazardEntity.RING, 5.0F, FireHazardEntity.RING_TICKS + 10, 0.9);
        h.setPos(getX(), getY() + 0.02, getZ());
        level.addFreshEntity(h);
        playSound(FireFamilyRegistry.SND_HOUND_RING.get(), 1.8F, 1.0F);
        this.entityData.set(BLAZE, BLAZE_TICKS);
        addEffect(new MobEffectInstance(MobEffects.SPEED, BLAZE_TICKS, 1), this);
        level.sendParticles(FireFamilyRegistry.FLAME.get(), getX(), getY() + 1.0, getZ(), 20, 0.6, 0.4, 0.6, 0.1);
    }

    @Override
    protected void clientTick() {
        FireFamilyFx.molossardTick(this);
    }

    @Override
    protected void clientDeathTick() {
        FireFamilyFx.molossardDeath(this);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return FireFamilyRegistry.SND_HOUND_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return FireFamilyRegistry.SND_HOUND_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return FireFamilyRegistry.SND_HOUND_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(FireFamilyRegistry.SND_HOUND_STEP.get(), 0.5F, 0.9F + random.nextFloat() * 0.2F);
    }

    // ------------------------------------------------------------------------------------------ IA

    @Override
    protected void serverTick(ServerLevel level) {
        if (biteCooldown > 0) biteCooldown--;
        if (rushCooldown > 0) rushCooldown--;
        if (blazeCooldown > 0) blazeCooldown--;
        if (rushTicks > 0) rushTick(level);
        int b = this.entityData.get(BLAZE);
        if (b > 0) {
            this.entityData.set(BLAZE, b - 1);
            if (b % 10 == 0) {                                                    // l'aura brule qui reste colle a lui
                for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(1.4, 0.5, 1.4), e -> canHurt(this, e))) {
                    RpgCombat.mobHit(this, e, 0.25);
                    ignite(e, 2.0F);
                }
            }
        }
    }

    /** Poursuit sa cible : crocs au contact, ruee a moyenne distance, embrasement quand on le serre. */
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
            if (t == null || busy() || rushTicks > 0) return;
            getLookControl().setLookAt(t, 30.0F, 30.0F);
            double d = distanceTo(t);
            if (d > 2.4 && --repath <= 0) {
                repath = 6;
                getNavigation().moveTo(t, 1.25);
            } else if (d <= 2.4) getNavigation().stop();
            if (!getSensing().hasLineOfSight(t)) return;
            if (blazeCooldown <= 0 && d < 4.0) startAttack(MolossardAnims.EMBRASEMENT, t);
            else if (rushCooldown <= 0 && d > 5.0 && d < 12.0) startAttack(MolossardAnims.RUEE, t);
            else if (biteCooldown <= 0 && d < 3.2) startAttack(MolossardAnims.CROCS, t);
        }
    }
}
