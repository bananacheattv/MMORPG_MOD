package com.mmorpg.entity.acide;

import com.mmorpg.combat.RpgCombat;
import com.mmorpg.entity.pallastre.PallastreRegistry;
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
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * Ailestre : papillon de nuit geant qui vole en cercle autour de sa cible, a hauteur de tete.
 * <ul>
 *   <li>Poudre (1,3 s) : se cabre ailes dressees, puis grand battement : nuage d'ecailles en cone devant lui (6,5 blocs,
 *       poison et lenteur). Seulement de pres.</li>
 *   <li>Rafale (1,6 s) : trois battements secs, trois ecailles chercheuses a chaque fois (a 0,45 / 0,8 / 1,15 s).</li>
 *   <li>Plongeon (1,8 s) : remonte, replie ses ailes et pique sur la cible (0,7 s) ; touche fort au contact,
 *       puis remonte lentement : fenetre pour le frapper.</li>
 * </ul>
 * Vol maison (sans gravite, trainee de l'air) ; a la mort il retombe au sol.
 */
public class AilestreEntity extends AcidCreature {
    private static final double ORBIT = 6.5, HEIGHT = 2.6;
    private int powderCooldown = 40, scaleCooldown = 30, diveCooldown = 90;
    private int dashTicks, wanderTicks;
    private Vec3 dashDir = Vec3.ZERO;
    private @Nullable Vec3 home, wander;
    private float orbit;
    private int orbitDir = 1;

    public AilestreEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "ailestre", AilestreAnims.LENGTH_TICKS, AilestreAnims.STRIKE_TICKS);
        this.setNoGravity(true);
        this.xpReward = 10;
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 12.0F));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    // ------------------------------------------------------------------------------------------ vol

    @Override
    public void travel(Vec3 input) {
        if (!this.isAlive()) {
            super.travel(input);
            return;
        }
        this.move(MoverType.SELF, this.getDeltaMovement());
        this.setDeltaMovement(this.getDeltaMovement().scale(dashTicks > 0 ? 0.98 : 0.86));
    }

    @Override
    protected boolean omnidirectionalAirMover() {
        return true;
    }

    @Override
    public boolean causeFallDamage(double fallDistance, float multiplier, DamageSource source) {
        return false;
    }

    @Override
    public void die(DamageSource source) {
        super.die(source);
        this.setNoGravity(false);
        dashTicks = 0;
    }

    private void steer(Vec3 desired, double accel, double max) {
        Vec3 d = desired.subtract(position());
        if (d.lengthSqr() < 0.04) return;
        Vec3 v = getDeltaMovement().add(d.normalize().scale(Math.min(accel, d.length() * 0.05)));
        if (v.length() > max) v = v.normalize().scale(max);
        setDeltaMovement(v);
    }

    private void face(Vec3 at, float speed) {
        float yaw = (float) (Mth.atan2(at.z - getZ(), at.x - getX()) * Mth.RAD_TO_DEG) - 90.0F;
        setYRot(Mth.approachDegrees(getYRot(), yaw, speed));
        yBodyRot = getYRot();
        yHeadRot = getYRot();
    }

    // ------------------------------------------------------------------------------------------ attaques

    /** Avant du corps (monde), d'ou partent la poudre et les ecailles. */
    public Vec3 front(float partial) {
        float yaw = Mth.lerp(partial, this.yBodyRotO, this.yBodyRot) * Mth.DEG_TO_RAD;
        Vec3 p = this.getPosition(partial);
        return new Vec3(p.x - Mth.sin(yaw) * 0.45, p.y + 0.4, p.z + Mth.cos(yaw) * 0.45);
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        if (anim == AilestreAnims.POUDRE) {
            powderCooldown = 130 + random.nextInt(50);
        } else if (anim == AilestreAnims.PLONGEON) {
            diveCooldown = 140 + random.nextInt(60);
            playSound(AcidFamilyRegistry.SND_AILE_DIVE.get(), 1.4F, 1.0F);
        } else {
            scaleCooldown = 70 + random.nextInt(30);
        }
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return attack == AilestreAnims.PLONGEON && !beforeStrike ? 0.0F : 14.0F;
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        int s = strikeTick(anim);
        if (anim == AilestreAnims.RAFALE) {
            if (tick == s || tick == s + 7 || tick == s + 14) scales(level, target);
        } else if (anim == AilestreAnims.PLONGEON) {
            if (tick < s) setDeltaMovement(getDeltaMovement().add(0, 0.035, 0));          // reprend de la hauteur
            else if (tick == s) dive(target);
        } else if (tick == s) {
            powder(level, target);
        }
        if (anim != AilestreAnims.PLONGEON || tick < s) setDeltaMovement(getDeltaMovement().multiply(0.8, 1, 0.8));
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
    }

    private void powder(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 o = front(1.0F);
        Vec3 dir = t != null ? t.position().add(0, t.getBbHeight() * 0.5, 0).subtract(o).normalize() : Vec3.directionFromRotation(20, getYRot());
        playSound(AcidFamilyRegistry.SND_AILE_POWDER.get(), 1.5F, 1.0F);
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(7.0), e -> canHurt(this, e))) {
            Vec3 to = e.position().add(0, e.getBbHeight() * 0.5, 0).subtract(o);
            if (to.length() > 7.0 || to.normalize().dot(dir) < Math.cos(Math.toRadians(38))) continue;
            RpgCombat.mobHit(this, e, 0.8);
            e.addEffect(new MobEffectInstance(MobEffects.POISON, 60, 0), this);
            e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 40, 1), this);
        }
        for (int i = 0; i < 70; i++) {                   // nuage d'ecailles en cone (vitesse propre a chaque particule)
            Vec3 v = dir.add((random.nextDouble() - 0.5) * 0.9, (random.nextDouble() - 0.5) * 0.6, (random.nextDouble() - 0.5) * 0.9).normalize()
                    .scale(0.18 + random.nextDouble() * 0.35);
            level.sendParticles(AcidFamilyRegistry.SCALE_DUST.get(), o.x, o.y, o.z, 0, v.x, v.y, v.z, 1.0);
        }
        level.sendParticles(PallastreRegistry.ACID_GLOW.get(), o.x, o.y, o.z, 16, 0.4, 0.3, 0.4, 0.08);
    }

    private void scales(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 o = front(1.0F);
        Vec3 aim = t != null ? t.position().add(0, t.getBbHeight() * 0.5, 0) : o.add(Vec3.directionFromRotation(10, getYRot()).scale(8));
        double base = Math.atan2(aim.z - o.z, aim.x - o.x);
        double pitch = Math.atan2(aim.y - o.y, Math.hypot(aim.x - o.x, aim.z - o.z));
        for (int i = -1; i <= 1; i++) {
            double a = base + i * Math.toRadians(28), speed = 0.55;
            AcidShotEntity s = new AcidShotEntity(AcidFamilyRegistry.ACID_SHOT.get(), level);
            s.setup(this, AcidShotEntity.SCALE, 0.35);
            s.home(t);
            s.setPos(o.x, o.y, o.z);
            s.setDeltaMovement(Math.cos(a) * Math.cos(pitch) * speed, Math.sin(pitch) * speed + 0.05, Math.sin(a) * Math.cos(pitch) * speed);
            level.addFreshEntity(s);
        }
        playSound(AcidFamilyRegistry.SND_AILE_SHOT.get(), 1.0F, 0.95F + random.nextFloat() * 0.15F);
        level.sendParticles(AcidFamilyRegistry.SCALE_DUST.get(), o.x, o.y, o.z, 6, 0.2, 0.2, 0.2, 0.05);
    }

    private void dive(@Nullable LivingEntity t) {
        Vec3 aim = t != null ? t.position().add(0, t.getBbHeight() * 0.4, 0) : position().add(Vec3.directionFromRotation(35, getYRot()).scale(6));
        dashDir = aim.subtract(position()).normalize();
        dashTicks = 14;
        if (this.isNoAi() && home == null) home = position();
    }

    private void tickDash(ServerLevel level) {
        dashTicks--;
        setDeltaMovement(dashDir.scale(0.85));
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(0.4), e -> canHurt(this, e))) {
            RpgCombat.mobHit(this, e, 1.3);
            e.addEffect(new MobEffectInstance(MobEffects.POISON, 40, 0), this);
            e.push(dashDir.x * 0.8, 0.35, dashDir.z * 0.8);
            e.needsSync = true;
            playSound(AcidFamilyRegistry.SND_AILE_IMPACT.get(), 1.3F, 0.8F);
            level.sendParticles(PallastreRegistry.ACID_SPLASH.get(), e.getX(), e.getY() + 0.8, e.getZ(), 1, 0.1, 0.1, 0.1, 0);
            dashTicks = 0;
            break;
        }
        if (dashTicks > 0 && (horizontalCollision || onGround())) {
            level.sendParticles(AcidFamilyRegistry.SCALE_DUST.get(), getX(), getY() + 0.2, getZ(), 20, 0.4, 0.1, 0.4, 0.1);
            dashTicks = 0;
        }
        if (dashTicks == 0) setDeltaMovement(dashDir.scale(-0.15).add(0, 0.3, 0));     // rebondit et remonte
    }

    @Override
    protected void serverTick(ServerLevel level) {
        flight(level);
        if (this.isNoAi() && isAlive()) travel(Vec3.ZERO);        // sans IA (vitrine), le moteur n'appelle pas travel
    }

    private void flight(ServerLevel level) {
        if (powderCooldown > 0) powderCooldown--;
        if (scaleCooldown > 0) scaleCooldown--;
        if (diveCooldown > 0) diveCooldown--;
        if (!isAlive()) return;
        if (dashTicks > 0) {
            tickDash(level);
            return;
        }
        if (home == null) home = position();
        if (this.isNoAi()) {                               // vitrine : revient a sa place apres un plongeon
            if (!busy() || attack != AilestreAnims.PLONGEON || attackTick > strikeTick(attack) + 16) steer(home, 0.05, 0.25);
            return;
        }
        LivingEntity t = getTarget();
        if (busy()) return;
        if (t != null && t.isAlive()) {
            if (random.nextInt(160) == 0) orbitDir = -orbitDir;
            orbit += 0.035F * orbitDir;
            double d = distanceTo(t);
            double r = powderCooldown <= 0 ? 4.0 : ORBIT;
            Vec3 want = t.position().add(Mth.cos(orbit) * r, HEIGHT + Mth.sin(tickCount * 0.05F) * 0.4, Mth.sin(orbit) * r);
            steer(want, 0.04, 0.34);
            face(t.position(), 10.0F);
            if (!getSensing().hasLineOfSight(t) || d > 18) return;
            if (d < 6.5 && powderCooldown <= 0) startAttack(AilestreAnims.POUDRE, t);
            else if (diveCooldown <= 0 && d > 4 && d < 14) startAttack(AilestreAnims.PLONGEON, t);
            else if (scaleCooldown <= 0) startAttack(AilestreAnims.RAFALE, t);
        } else {
            if (--wanderTicks <= 0 || wander == null) {
                wanderTicks = 60 + random.nextInt(60);
                wander = home.add((random.nextDouble() - 0.5) * 14, 1.5 + random.nextDouble() * 3, (random.nextDouble() - 0.5) * 14);
            }
            steer(wander, 0.02, 0.18);
            if (getDeltaMovement().horizontalDistanceSqr() > 0.002) face(position().add(getDeltaMovement()), 6.0F);
        }
    }

    @Override
    protected void clientTick() {
        AcidFamilyFx.ailestreTick(this);
    }

    @Override
    protected void clientDeathTick() {
        AcidFamilyFx.ailestreDeath(this);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return AcidFamilyRegistry.SND_AILE_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return AcidFamilyRegistry.SND_AILE_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return AcidFamilyRegistry.SND_AILE_DEATH.get();
    }
}
