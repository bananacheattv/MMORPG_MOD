package com.mmorpg.entity.feu;

import com.mmorpg.combat.RpgCombat;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.projectile.ThrowableProjectile;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.ArrayDeque;
import java.util.Deque;

/** Projectile de la famille de feu ; son genre ({@link #kind()}) choisit l'aspect, la trajectoire et l'effet. */
public class FireShotEntity extends ThrowableProjectile {
    /** Orbe de feu du Djinnar : sans gravite, s'infléchit vers sa cible, explose (petite zone, brulure). */
    public static final int ORB = 0;
    private static final double[] GRAVITY = {0.0};
    private static final EntityDataAccessor<Integer> KIND = SynchedEntityData.defineId(FireShotEntity.class, EntityDataSerializers.INT);
    private double damageMult = 0.5;
    private int life;
    private @Nullable LivingEntity homing;
    /** Positions precedentes (client) pour la trainee. */
    public final Deque<Vec3> trail = new ArrayDeque<>();

    public FireShotEntity(EntityType<? extends FireShotEntity> type, Level level) {
        super(type, level);
    }

    public void setup(LivingEntity owner, int kind, double damageMult, @Nullable LivingEntity homing) {
        this.setOwner(owner);
        this.entityData.set(KIND, kind);
        this.damageMult = damageMult;
        this.homing = homing;
    }

    public int kind() {
        return this.entityData.get(KIND);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(KIND, ORB);
    }

    @Override
    protected double getDefaultGravity() {
        return GRAVITY[Math.min(kind(), GRAVITY.length - 1)];
    }

    @Override
    protected float getAirDrag() {
        return 1.0F;
    }

    @Override
    public void tick() {
        if (!this.level().isClientSide() && kind() == ORB && homing != null && homing.isAlive() && life > 4 && life < 50) {
            Vec3 v = getDeltaMovement();
            double speed = v.length();
            Vec3 want = homing.position().add(0, homing.getBbHeight() * 0.55, 0).subtract(position()).normalize().scale(speed);
            setDeltaMovement(v.scale(0.88).add(want.scale(0.12)).normalize().scale(speed));     // virage doux : on peut l'esquiver
            needsSync = true;
        }
        super.tick();
        if (this.level().isClientSide()) {
            trail.addFirst(this.position());
            while (trail.size() > 7) trail.removeLast();
            FireFamilyFx.shotTick(this);
            return;
        }
        if (++life > 80) burst((ServerLevel) this.level(), position());
    }

    @Override
    protected boolean canHitEntity(Entity target) {
        return super.canHitEntity(target) && !(target instanceof FireShotEntity) && FlameCreature.canHurt(getOwner(), target);
    }

    @Override
    protected void onHitEntity(EntityHitResult result) {
    }

    @Override
    protected void onHit(HitResult result) {
        super.onHit(result);
        if (this.level() instanceof ServerLevel level) burst(level, result.getLocation());
    }

    /** L'orbe eclate : gerbe de flammes et de braises, petite zone qui brule. */
    private void burst(ServerLevel level, Vec3 c) {
        if (isRemoved()) return;
        level.playSound(null, c.x, c.y, c.z, FireFamilyRegistry.SND_DJINN_BURST.get(), SoundSource.HOSTILE, 1.1F, 0.9F + random.nextFloat() * 0.2F);
        level.sendParticles(FireFamilyRegistry.FLAME.get(), c.x, c.y, c.z, 14, 0.25, 0.25, 0.25, 0.08);
        level.sendParticles(FireFamilyRegistry.EMBER.get(), c.x, c.y, c.z, 16, 0.2, 0.2, 0.2, 0.18);
        level.sendParticles(FireFamilyRegistry.SMOKE.get(), c.x, c.y, c.z, 6, 0.3, 0.2, 0.3, 0.02);
        double r = 1.6;
        Entity owner = getOwner();
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new AABB(c, c).inflate(r), e -> e.distanceToSqr(c) <= r * r && FlameCreature.canHurt(owner, e))) {
            if (owner instanceof LivingEntity o && o.isAlive()) RpgCombat.mobHit(o, e, damageMult);
            else e.hurt(this.damageSources().magic(), 3.0F);
            FlameCreature.ignite(e, 3.0F);
        }
        this.discard();
    }
}
