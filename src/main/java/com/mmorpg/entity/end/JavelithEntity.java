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
 * Javelith : lanceur de javelots du Neant, guerrier a distance de la famille de l'End. Garde ses distances (8 a 16
 * blocs) et se decale de cote.
 * <ul>
 *   <li>Javelot (1,4 s, longue portee) : lancer par-dessus l'epaule (0,8 s) d'un javelot rapide et tendu, qui vise la ou
 *       sera la cible ; a l'impact, petit eclat de neant.</li>
 *   <li>Eventail (1,6 s, moyenne portee) : croise les bras puis les ouvre (0,9 s) : cinq eclats de cristal en eventail
 *       sur 50 degres (courte portee, 12 blocs).</li>
 *   <li>Balise (1,8 s, quand on le colle a moins de 5 blocs) : lobe un javelot par-dessus la cible (0,9 s) ; il se plante
 *       8 blocs derriere elle, et le Javelith s'y teleporte (1,4 s) en frappant le sol (nova de neant).</li>
 * </ul>
 */
public class JavelithEntity extends EndCreature {
    private static final double MIN_RANGE = 7.0, MAX_RANGE = 16.0;
    private static final int BEACON_FLIGHT = 6, BEACON_JUMP = 28;
    private int javelinCooldown = 20, fanCooldown = 60, beaconCooldown = 40, strafeTicks;
    private boolean strafeLeft;
    private @Nullable Vec3 beacon;

    public JavelithEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "javelith", JavelithAnims.LENGTH_TICKS, JavelithAnims.STRIKE_TICKS);
        this.xpReward = 12;
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(2, new SkirmishGoal());
        this.goalSelector.addGoal(6, new WaterAvoidingRandomStrollGoal(this, 0.7));
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 14.0F));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    public Vec3 forward(float partial) {
        float yaw = Mth.lerp(partial, this.yBodyRotO, this.yBodyRot) * Mth.DEG_TO_RAD;
        return new Vec3(-Mth.sin(yaw), 0, Mth.cos(yaw));
    }

    private Vec3 right(float partial) {
        Vec3 f = forward(partial);
        return new Vec3(-f.z, 0, f.x).scale(-1.0);
    }

    /** Main droite levee au-dessus de l'epaule (lancer). */
    public Vec3 throwHand(float partial) {
        return getPosition(partial).add(right(partial).scale(0.35)).add(forward(partial).scale(0.6)).add(0, 1.9, 0);
    }

    /** Devant la poitrine, la ou se forment les eclats. */
    public Vec3 chest(float partial) {
        return getPosition(partial).add(forward(partial).scale(0.55)).add(0, 1.45, 0);
    }

    public @Nullable Vec3 beacon() {
        return beacon;
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case JavelithAnims.JAVELOT -> javelinCooldown = 45 + random.nextInt(25);
            case JavelithAnims.EVENTAIL -> {
                fanCooldown = 90 + random.nextInt(40);
                javelinCooldown = Math.max(javelinCooldown, 25);
            }
            default -> {
                beaconCooldown = 150 + random.nextInt(60);
                javelinCooldown = Math.max(javelinCooldown, 35);
            }
        }
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        if (anim == JavelithAnims.BALISE && tick == BEACON_JUMP) jump(level, target);
        super.onAttackTick(level, anim, tick, target);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case JavelithAnims.JAVELOT -> javelin(level, target);
            case JavelithAnims.EVENTAIL -> fan(level, target);
            case JavelithAnims.BALISE -> lob(level, target);
            default -> {
            }
        }
    }

    private void javelin(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 from = throwHand(1.0F);
        Vec3 aim;
        if (t != null) {
            double flight = from.distanceTo(t.position()) / 1.6;
            aim = t.position().add(0, t.getBbHeight() * 0.55, 0).add(t.getDeltaMovement().multiply(flight, 0, flight));
        } else {
            aim = from.add(forward(1.0F).scale(12));
        }
        Vec3 d = aim.subtract(from);
        double dist = d.length();
        Vec3 v = d.normalize().scale(1.6).add(0, EndShotEntity.JAVELIN_GRAVITY * (dist / 1.6) * 0.5, 0);
        EndShotEntity s = new EndShotEntity(EndFamilyRegistry.END_SHOT.get(), level);
        s.setup(this, EndShotEntity.JAVELIN, 1.1);
        s.setPos(from.x, from.y, from.z);
        s.setDeltaMovement(v);
        level.addFreshEntity(s);
        playSound(EndFamilyRegistry.SND_JAV_THROW.get(), 1.3F, 0.95F + random.nextFloat() * 0.15F);
    }

    private void fan(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 from = chest(1.0F);
        Vec3 dir = t != null ? t.position().add(0, t.getBbHeight() * 0.5, 0).subtract(from).normalize() : forward(1.0F);
        for (int i = -2; i <= 2; i++) {
            Vec3 v = dir.yRot(i * 12.5F * Mth.DEG_TO_RAD).scale(0.95);
            EndShotEntity s = new EndShotEntity(EndFamilyRegistry.END_SHOT.get(), level);
            s.setup(this, EndShotEntity.SHARD, 0.55);
            s.setPos(from.x + v.x * 0.4, from.y, from.z + v.z * 0.4);
            s.setDeltaMovement(v);
            level.addFreshEntity(s);
        }
        playSound(EndFamilyRegistry.SND_JAV_FAN.get(), 1.3F, 1.0F);
        level.sendParticles(EndFamilyRegistry.STAR_SPARK.get(), from.x, from.y, from.z, 10, 0.4, 0.3, 0.4, 0.1);
    }

    /** Point de chute de la balise : 8 blocs derriere la cible (vu d'ici), au sol ; null si on ne peut pas s'y tenir. */
    private @Nullable Vec3 landing(ServerLevel level, @Nullable LivingEntity t) {
        if (isNoAi()) return position().add(-1.2, 0, -2.4);                // vitrine : reste dans le cadre
        Vec3 base = t != null ? t.position() : position();
        Vec3 dir = base.subtract(position()).multiply(1, 0, 1);
        dir = dir.lengthSqr() < 1.0E-4 ? forward(1.0F) : dir.normalize();
        for (double k : new double[]{8.0, 6.5, 5.0}) {
            for (float turn : new float[]{0, 25, -25, 50, -50}) {
                Vec3 p = base.add(dir.yRot(turn * Mth.DEG_TO_RAD).scale(k));
                int x = Mth.floor(p.x), z = Mth.floor(p.z);
                int y = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
                if (Math.abs(y - getY()) > 5 || !level.getBlockState(new BlockPos(x, y - 1, z)).isSolid()) continue;
                Vec3 c = new Vec3(x + 0.5, y, z + 0.5);
                if (level.noCollision(this, getBoundingBox().move(c.subtract(position())))) return c;
            }
        }
        return null;
    }

    private void lob(ServerLevel level, @Nullable LivingEntity t) {
        beacon = landing(level, t);
        Vec3 from = throwHand(1.0F);
        Vec3 to = beacon != null ? beacon : from.add(forward(1.0F).scale(8)).add(0, -1.9, 0);
        int T = BEACON_FLIGHT;
        double g = EndShotEntity.BEACON_GRAVITY;
        Vec3 d = to.subtract(from);
        Vec3 v = new Vec3(d.x / T, (d.y + 0.5 * g * T * (T + 1)) / T, d.z / T);
        EndShotEntity s = new EndShotEntity(EndFamilyRegistry.END_SHOT.get(), level);
        s.setup(this, EndShotEntity.BEACON, 0.6);
        s.setPos(from.x, from.y, from.z);
        s.setDeltaMovement(v);
        level.addFreshEntity(s);
        playSound(EndFamilyRegistry.SND_JAV_BEACON.get(), 1.3F, 1.0F);
    }

    private void jump(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 dest = beacon;
        beacon = null;
        if (dest == null) return;
        level.sendParticles(EndFamilyRegistry.VOID_WISP.get(), getX(), getY() + 1.0, getZ(), 18, 0.3, 0.7, 0.3, 0.06);
        level.playSound(null, getX(), getY(), getZ(), EndFamilyRegistry.SND_JAV_BLINK.get(), SoundSource.HOSTILE, 1.3F, 1.0F);
        teleportTo(dest.x, dest.y, dest.z);
        setDeltaMovement(Vec3.ZERO);
        EndHazardEntity nova = new EndHazardEntity(EndFamilyRegistry.END_HAZARD.get(), level);
        nova.setup(this, EndHazardEntity.NOVA, 2.6F, EndHazardEntity.NOVA_TICKS + 6, 0.8);
        nova.setPos(dest.x, dest.y + 0.05, dest.z);
        level.addFreshEntity(nova);
        level.playSound(null, dest.x, dest.y, dest.z, EndFamilyRegistry.SND_JAV_LAND.get(), SoundSource.HOSTILE, 1.4F, 1.0F);
        level.sendParticles(EndFamilyRegistry.VOID_FLAME.get(), dest.x, dest.y + 0.3, dest.z, 14, 0.5, 0.2, 0.5, 0.05);
        level.sendParticles(EndFamilyRegistry.END_DUST.get(), dest.x, dest.y + 0.1, dest.z, 12, 0.6, 0.05, 0.6, 0.04);
        if (t != null) lookAt(net.minecraft.commands.arguments.EntityAnchorArgument.Anchor.EYES, t.getEyePosition());
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 12.0F : 4.0F;
    }

    @Override
    protected void serverTick(ServerLevel level) {
        if (javelinCooldown > 0) javelinCooldown--;
        if (fanCooldown > 0) fanCooldown--;
        if (beaconCooldown > 0) beaconCooldown--;
    }

    @Override
    protected void clientTick() {
        EndFamilyFx.javelithTick(this);
    }

    @Override
    protected void clientDeathTick() {
        EndFamilyFx.javelithDeath(this);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return EndFamilyRegistry.SND_JAV_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return EndFamilyRegistry.SND_JAV_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return EndFamilyRegistry.SND_JAV_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(EndFamilyRegistry.SND_JAV_STEP.get(), 0.4F, 0.95F + random.nextFloat() * 0.15F);
    }

    // ------------------------------------------------------------------------------------------ IA

    /** Garde ses distances en se decalant de cote ; la balise le sort du corps a corps. */
    private final class SkirmishGoal extends Goal {
        SkirmishGoal() {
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
            boolean sees = getSensing().hasLineOfSight(t);
            getLookControl().setLookAt(t, 30.0F, 30.0F);
            if (d < 5.0 && beaconCooldown <= 0 && sees) {
                startAttack(JavelithAnims.BALISE, t);
                return;
            }
            if (d > MAX_RANGE || !sees) {
                getNavigation().moveTo(t, 1.0);
            } else if (d < MIN_RANGE) {
                Vec3 away = position().subtract(t.position()).normalize().scale(5.0).add(position());
                getNavigation().moveTo(away.x, away.y, away.z, 1.2);
            } else {
                getNavigation().stop();
                if (--strafeTicks <= 0) {
                    strafeTicks = 30 + random.nextInt(40);
                    strafeLeft = random.nextBoolean();
                }
                getMoveControl().strafe(0.0F, strafeLeft ? 0.4F : -0.4F);
            }
            if (!sees) return;
            if (d < 11.0 && fanCooldown <= 0) startAttack(JavelithAnims.EVENTAIL, t);
            else if (d > 4.0 && d < 24.0 && javelinCooldown <= 0) startAttack(JavelithAnims.JAVELOT, t);
        }
    }
}
