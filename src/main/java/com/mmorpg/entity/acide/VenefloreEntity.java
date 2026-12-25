package com.mmorpg.entity.acide;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.EnumSet;

/**
 * Veneflore : fleur carnivore enracinee (ne se deplace pas, ne se laisse pas pousser), tourne vers sa cible.
 * <ul>
 *   <li>Graines (1,2 s) : se cabre puis crache un eventail de 5 graines epineuses (frappe a 0,5 s).</li>
 *   <li>Spores (2 s) : se referme en bouton, gonfle et tremble, puis eclate en un nuage de spores autour d'elle
 *       (poison et lenteur pendant 4,5 s) ; seulement si la cible est proche : punit le corps a corps.</li>
 *   <li>Racines (1,6 s) : fouette le sol ; un cercle s'allume sous la cible et des racines-cristaux en jaillissent
 *       0,8 s plus tard (degats, immobilise) : il faut sortir du cercle.</li>
 * </ul>
 */
public class VenefloreEntity extends AcidCreature {
    private static final double RANGE = 16.0, CLOSE = 4.5;
    private int seedCooldown = 30, sporeCooldown = 40, rootCooldown = 60;

    public VenefloreEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "veneflore", VenefloreAnims.LENGTH_TICKS, VenefloreAnims.STRIKE_TICKS);
        this.xpReward = 10;
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(2, new FlowerGoal());
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 12.0F));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    // ------------------------------------------------------------------------------------------ enracinee

    @Override
    public boolean isPushable() {
        return false;
    }

    @Override
    public void push(Entity entity) {
    }

    @Override
    public void knockback(double power, double xd, double zd, net.minecraft.world.damagesource.DamageSource source, float damage, boolean comesFromEffect) {
    }

    @Override
    public void travel(Vec3 input) {
        super.travel(Vec3.ZERO);
        this.setDeltaMovement(0, Math.min(0, getDeltaMovement().y), 0);
    }

    // ------------------------------------------------------------------------------------------ attaques

    /** Gueule (monde) : au centre de la corolle. */
    public Vec3 mouth(float partial) {
        float yaw = Mth.lerp(partial, this.yBodyRotO, this.yBodyRot) * Mth.DEG_TO_RAD;
        Vec3 p = this.getPosition(partial);
        return new Vec3(p.x - Mth.sin(yaw) * 0.4, p.y + 1.68, p.z + Mth.cos(yaw) * 0.4);
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        if (anim == VenefloreAnims.SPORES) {
            playSound(AcidFamilyRegistry.SND_FLORE_CHARGE.get(), 1.3F, 1.0F);
            sporeCooldown = 150 + random.nextInt(50);
            seedCooldown = Math.max(seedCooldown, 30);
        } else if (anim == VenefloreAnims.RACINES) {
            rootCooldown = 100 + random.nextInt(40);
            seedCooldown = Math.max(seedCooldown, 25);
        } else {
            seedCooldown = 45 + random.nextInt(20);
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == VenefloreAnims.GRAINES) seeds(level, target);
        else if (anim == VenefloreAnims.SPORES) spores(level);
        else if (anim == VenefloreAnims.RACINES) roots(level, target);
    }

    private void seeds(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 from = mouth(1.0F);
        Vec3 aim = t != null ? t.position().add(0, t.getBbHeight() * 0.5, 0) : from.add(Vec3.directionFromRotation(0, getYRot()).scale(8));
        double dx = aim.x - from.x, dz = aim.z - from.z, dist = Math.max(0.5, Math.sqrt(dx * dx + dz * dz));
        double speed = 0.9, time = Math.max(3, dist / speed), g = 0.02;
        double vy = (aim.y - from.y) / time + 0.5 * g * time;
        double base = Math.atan2(dz, dx);
        for (int i = -2; i <= 2; i++) {
            double a = base + i * Math.toRadians(11);
            AcidShotEntity s = new AcidShotEntity(AcidFamilyRegistry.ACID_SHOT.get(), level);
            s.setup(this, AcidShotEntity.SEED, 0.45);
            s.setPos(from.x, from.y, from.z);
            s.setDeltaMovement(Math.cos(a) * speed, vy + (Math.abs(i) == 1 ? 0.03 : 0), Math.sin(a) * speed);
            level.addFreshEntity(s);
        }
        playSound(AcidFamilyRegistry.SND_FLORE_SEEDS.get(), 1.2F, 0.95F + random.nextFloat() * 0.1F);
        level.sendParticles(AcidFamilyRegistry.SPORE.get(), from.x, from.y, from.z, 8, 0.15, 0.15, 0.15, 0.03);
    }

    private void spores(ServerLevel level) {
        AcidHazardEntity h = new AcidHazardEntity(AcidFamilyRegistry.ACID_HAZARD.get(), level);
        h.setup(this, AcidHazardEntity.SPORES, 3.8F, 90, 0.3);
        h.setPos(getX(), getY() + 0.02, getZ());
        level.addFreshEntity(h);
        playSound(AcidFamilyRegistry.SND_FLORE_SPORES.get(), 1.5F, 1.0F);
        Vec3 m = mouth(1.0F);
        for (int i = 0; i < 40; i++) {
            double a = random.nextDouble() * Math.PI * 2, s = 0.12 + random.nextDouble() * 0.18;
            level.sendParticles(AcidFamilyRegistry.SPORE.get(), m.x, m.y, m.z, 0, Math.cos(a) * s, (random.nextDouble() - 0.6) * 0.15, Math.sin(a) * s, 1.0);
        }
    }

    private void roots(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 at = t != null ? t.position() : position().add(Vec3.directionFromRotation(0, getYRot()).scale(5));
        AcidHazardEntity h = new AcidHazardEntity(AcidFamilyRegistry.ACID_HAZARD.get(), level);
        h.setup(this, AcidHazardEntity.ROOTS, 1.7F, AcidHazardEntity.ROOT_DELAY + 22, 1.1);
        h.setPos(at.x, (t != null && t.onGround() ? t.getY() : at.y) + 0.02, at.z);
        level.addFreshEntity(h);
        playSound(AcidFamilyRegistry.SND_FLORE_IMPACT.get(), 1.4F, 0.6F);
    }

    @Override
    protected void clientTick() {
        AcidFamilyFx.venefloreTick(this);
    }

    @Override
    protected void clientDeathTick() {
        AcidFamilyFx.venefloreDeath(this);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return AcidFamilyRegistry.SND_FLORE_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return AcidFamilyRegistry.SND_FLORE_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return AcidFamilyRegistry.SND_FLORE_DEATH.get();
    }

    // ------------------------------------------------------------------------------------------ IA

    @Override
    protected void serverTick(ServerLevel level) {
        if (seedCooldown > 0) seedCooldown--;
        if (sporeCooldown > 0) sporeCooldown--;
        if (rootCooldown > 0) rootCooldown--;
    }

    /** Tourne vers la cible et choisit l'attaque selon la distance. */
    private final class FlowerGoal extends Goal {
        FlowerGoal() {
            this.setFlags(EnumSet.of(Flag.LOOK));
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
        public void tick() {
            LivingEntity t = getTarget();
            if (t == null || busy()) return;
            getLookControl().setLookAt(t, 30.0F, 30.0F);
            float yaw = (float) (Mth.atan2(t.getZ() - getZ(), t.getX() - getX()) * Mth.RAD_TO_DEG) - 90.0F;
            setYRot(Mth.approachDegrees(getYRot(), yaw, 8.0F));
            yBodyRot = getYRot();
            double d = distanceTo(t);
            if (d > RANGE || !getSensing().hasLineOfSight(t)) return;
            if (d < CLOSE && sporeCooldown <= 0) startAttack(VenefloreAnims.SPORES, t);
            else if (rootCooldown <= 0 && d > 3.0) startAttack(VenefloreAnims.RACINES, t);
            else if (seedCooldown <= 0 && d > 2.0) startAttack(VenefloreAnims.GRAINES, t);
            else if (d <= 2.0 && rootCooldown <= 0) startAttack(VenefloreAnims.RACINES, t);
        }
    }
}
