package com.mmorpg.entity.end;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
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
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.EnumSet;

/**
 * Necrith : liche du Neant, mage de la famille de l'End. Flotte au-dessus du sol et garde ses distances (7 a 13 blocs).
 * <ul>
 *   <li>Rafale (2,0 s, longue portee) : leve le baton, puis trois coups (0,8 / 1,05 / 1,3 s) : trois orbes de neant lents
 *       a tete chercheuse (on les esquive en courant de cote, ils tournent mal).</li>
 *   <li>Faille (1,8 s, moyenne portee, 4 a 14 blocs) : abat le baton ; un cercle de runes s'ouvre sous la cible et, apres
 *       0,9 s d'avertissement, des pointes de neant en jaillissent : degats, cible clouee sur place et soulevee.</li>
 *   <li>Clignement (1,4 s, quand on l'approche a moins de 4 blocs) : se replie et s'evapore (0,55 s) ; une nova de neant
 *       explose la ou il etait (degats, recul) et il reapparait a 7-9 blocs.</li>
 * </ul>
 */
public class NecrithEntity extends EndCreature {
    private static final double MIN_RANGE = 6.0, MAX_RANGE = 13.0;
    private int volleyCooldown = 30, riftCooldown = 60, blinkCooldown = 40, strafeTicks;
    private boolean strafeLeft;

    public NecrithEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "necrith", NecrithAnims.LENGTH_TICKS, NecrithAnims.STRIKE_TICKS);
        this.xpReward = 12;
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(2, new CasterGoal());
        this.goalSelector.addGoal(6, new WaterAvoidingRandomStrollGoal(this, 0.6));
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 14.0F));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    private Vec3 forward(float partial) {
        float yaw = Mth.lerp(partial, this.yBodyRotO, this.yBodyRot) * Mth.DEG_TO_RAD;
        return new Vec3(-Mth.sin(yaw), 0, Mth.cos(yaw));
    }

    /** Cristal du baton (monde) ; pointed = baton tendu vers l'avant (coups de la rafale). */
    public Vec3 staffTip(float partial, boolean pointed) {
        Vec3 f = forward(partial), right = new Vec3(-f.z, 0, f.x).scale(-1.0);
        Vec3 p = this.getPosition(partial).add(right.scale(0.3));
        return pointed ? p.add(f.scale(1.6)).add(0, 1.4, 0) : p.add(f.scale(0.35)).add(0, 1.95, 0);
    }

    /** Coeur de neant dans la cage thoracique (monde). */
    public Vec3 core(float partial) {
        return this.getPosition(partial).add(forward(partial).scale(0.15)).add(0, 1.3, 0);
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case NecrithAnims.RAFALE -> {
                volleyCooldown = 70 + random.nextInt(30);
                riftCooldown = Math.max(riftCooldown, 25);
                playSound(EndFamilyRegistry.SND_NEC_CHANT.get(), 1.2F, 1.0F);
            }
            case NecrithAnims.FAILLE -> {
                riftCooldown = 150 + random.nextInt(60);
                volleyCooldown = Math.max(volleyCooldown, 30);
                playSound(EndFamilyRegistry.SND_NEC_CHANT.get(), 1.2F, 0.8F);
            }
            default -> {
                blinkCooldown = 160 + random.nextInt(60);
                playSound(EndFamilyRegistry.SND_NEC_VANISH.get(), 1.4F, 1.0F);
            }
        }
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        if (anim == NecrithAnims.RAFALE && (tick == 21 || tick == 26)) orb(level, target, tick == 21 ? 1 : -1);
        super.onAttackTick(level, anim, tick, target);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case NecrithAnims.RAFALE -> orb(level, target, 0);
            case NecrithAnims.FAILLE -> rift(level, target);
            case NecrithAnims.CLIGNEMENT -> blink(level, target);
            default -> {
            }
        }
    }

    private void orb(ServerLevel level, @Nullable LivingEntity t, int side) {
        Vec3 from = staffTip(1.0F, true);
        Vec3 aim = t != null ? t.position().add(0, t.getBbHeight() * 0.5, 0) : from.add(forward(1.0F).scale(10));
        Vec3 dir = aim.subtract(from).normalize().yRot(side * 25.0F * Mth.DEG_TO_RAD);     // depart en eventail, puis ils convergent
        EndShotEntity s = new EndShotEntity(EndFamilyRegistry.END_SHOT.get(), level);
        s.setup(this, EndShotEntity.SEEKER, 0.5);
        s.setTarget(t);
        s.setPos(from.x, from.y, from.z);
        s.setDeltaMovement(dir.scale(0.42));
        level.addFreshEntity(s);
        playSound(EndFamilyRegistry.SND_NEC_ORB.get(), 1.2F, 0.95F + random.nextFloat() * 0.15F);
        level.sendParticles(EndFamilyRegistry.STAR_SPARK.get(), from.x, from.y, from.z, 6, 0.2, 0.2, 0.2, 0.05);
    }

    private void rift(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 at = t != null ? t.position().add(t.getDeltaMovement().multiply(8, 0, 8)) : position().add(forward(1.0F).scale(6));
        double y = t != null && t.onGround() ? t.getY() : level.getHeight(Heightmap.Types.MOTION_BLOCKING, Mth.floor(at.x), Mth.floor(at.z));
        EndHazardEntity h = new EndHazardEntity(EndFamilyRegistry.END_HAZARD.get(), level);
        h.setup(this, EndHazardEntity.RIFT, 2.2F, EndHazardEntity.RIFT_TICKS, 1.2);
        h.setPos(at.x, y + 0.02, at.z);
        level.addFreshEntity(h);
        Vec3 tip = staffTip(1.0F, false);
        level.sendParticles(EndFamilyRegistry.VOID_FLAME.get(), getX() + forward(1.0F).x * 0.6, getY() + 0.1, getZ() + forward(1.0F).z * 0.6, 8, 0.3, 0.05, 0.3, 0.03);
        level.sendParticles(EndFamilyRegistry.STAR_SPARK.get(), tip.x, tip.y, tip.z, 8, 0.3, 0.3, 0.3, 0.05);
    }

    private void blink(ServerLevel level, @Nullable LivingEntity t) {
        EndHazardEntity nova = new EndHazardEntity(EndFamilyRegistry.END_HAZARD.get(), level);
        nova.setup(this, EndHazardEntity.NOVA, 3.8F, EndHazardEntity.NOVA_TICKS + 8, 0.9);
        nova.setPos(getX(), getY() + 0.05, getZ());
        level.addFreshEntity(nova);
        level.playSound(null, getX(), getY(), getZ(), EndFamilyRegistry.SND_NEC_NOVA.get(), SoundSource.HOSTILE, 1.5F, 1.0F);
        level.sendParticles(EndFamilyRegistry.VOID_WISP.get(), getX(), getY() + 1.0, getZ(), 24, 0.3, 0.6, 0.3, 0.08);
        Vec3 from = t != null ? t.position() : position();
        Vec3 dest = null;
        if (!isNoAi()) {
            for (int i = 0; i < 16 && dest == null; i++) {
                double a = random.nextDouble() * Math.PI * 2, d = 7.0 + random.nextDouble() * 2.0;
                int x = Mth.floor(from.x + Math.cos(a) * d), z = Mth.floor(from.z + Math.sin(a) * d);
                int y = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
                if (Math.abs(y - getY()) > 4 || !level.getBlockState(new BlockPos(x, y - 1, z)).isSolid()) continue;
                Vec3 c = new Vec3(x + 0.5, y, z + 0.5);
                if (level.noCollision(this, getBoundingBox().move(c.subtract(position())))) dest = c;
            }
        } else {
            dest = position().add(-1.2, 0, -2.0);                      // vitrine : reapparait vers la camera (reste dans le cadre)
        }
        if (dest == null) return;
        teleportTo(dest.x, dest.y, dest.z);
        level.sendParticles(EndFamilyRegistry.VOID_FLAME.get(), dest.x, dest.y + 1.0, dest.z, 12, 0.3, 0.6, 0.3, 0.04);
        level.sendParticles(EndFamilyRegistry.STAR_SPARK.get(), dest.x, dest.y + 1.0, dest.z, 10, 0.5, 0.8, 0.5, 0.05);
        level.playSound(null, dest.x, dest.y, dest.z, EndFamilyRegistry.SND_NEC_APPEAR.get(), SoundSource.HOSTILE, 1.3F, 1.0F);
        if (t != null) lookAt(net.minecraft.commands.arguments.EntityAnchorArgument.Anchor.EYES, t.getEyePosition());
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 10.0F : 6.0F;
    }

    @Override
    protected void serverTick(ServerLevel level) {
        if (volleyCooldown > 0) volleyCooldown--;
        if (riftCooldown > 0) riftCooldown--;
        if (blinkCooldown > 0) blinkCooldown--;
        if (tickCount % 40 == 7 && getDeltaMovement().horizontalDistanceSqr() > 0.002)
            playSound(EndFamilyRegistry.SND_NEC_DRIFT.get(), 0.4F, 0.9F + random.nextFloat() * 0.2F);
    }

    @Override
    public boolean causeFallDamage(double fallDistance, float multiplier, DamageSource source) {
        return false;
    }

    @Override
    protected void clientTick() {
        EndFamilyFx.necrithTick(this);
    }

    @Override
    protected void clientDeathTick() {
        EndFamilyFx.necrithDeath(this);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return EndFamilyRegistry.SND_NEC_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return EndFamilyRegistry.SND_NEC_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return EndFamilyRegistry.SND_NEC_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
    }

    // ------------------------------------------------------------------------------------------ IA

    /** Garde ses distances (recule si on l'approche, se decale de cote) ; clignement si on le colle. */
    private final class CasterGoal extends Goal {
        CasterGoal() {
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
            if (d < 4.0 && blinkCooldown <= 0) {
                startAttack(NecrithAnims.CLIGNEMENT, t);
                return;
            }
            if (d > MAX_RANGE || !sees) {
                getNavigation().moveTo(t, 1.0);
            } else if (d < MIN_RANGE) {
                Vec3 away = position().subtract(t.position()).normalize().scale(5.0).add(position());
                getNavigation().moveTo(away.x, away.y, away.z, 1.15);
            } else {
                getNavigation().stop();
                if (--strafeTicks <= 0) {
                    strafeTicks = 40 + random.nextInt(40);
                    strafeLeft = random.nextBoolean();
                }
                getMoveControl().strafe(0.0F, strafeLeft ? 0.35F : -0.35F);
            }
            if (!sees || d > MAX_RANGE + 3) return;
            if (riftCooldown <= 0 && d > 4.0 && d < 14.0) startAttack(NecrithAnims.FAILLE, t);
            else if (volleyCooldown <= 0) startAttack(NecrithAnims.RAFALE, t);
        }
    }
}
