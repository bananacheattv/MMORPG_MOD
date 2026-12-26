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
    /** Boule de lave du Magmasaure : tir en cloche, eclabousse a l'impact et laisse une flaque de lave. */
    public static final int LAVA = 1;
    public static final double LAVA_GRAVITY = 0.05;
    /** Plume de braise du Corbrase : file presque droit, se plante et brule. */
    public static final int FEATHER = 2;
    /** Meteore de Volcarion : tombe du ciel sur un cercle annonce, explose (grand rayon) et laisse une grande flaque de lave. */
    public static final int METEOR = 3;
    private static final double[] GRAVITY = {0.0, LAVA_GRAVITY, 0.008, 0.06};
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
        if (++life > 80) {
            if (kind() == LAVA || kind() == METEOR) splash((ServerLevel) this.level(), position());
            else if (kind() == FEATHER) discard();
            else burst((ServerLevel) this.level(), position());
        }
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
        if (this.level() instanceof ServerLevel level) {
            if (kind() == LAVA || kind() == METEOR) splash(level, result.getLocation());
            else if (kind() == FEATHER) stick(level, result);
            else burst(level, result.getLocation());
        }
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

    /** La boule de lave s'ecrase : eclaboussure (degats a qui est dessous) puis flaque de lave au sol. */
    private void splash(ServerLevel level, Vec3 c) {
        if (isRemoved()) return;
        Vec3 g = c;
        for (int i = 0; i < 4 && level.getBlockState(net.minecraft.core.BlockPos.containing(g.x, g.y - 0.1, g.z)).getCollisionShape(level,
                net.minecraft.core.BlockPos.containing(g.x, g.y - 0.1, g.z)).isEmpty(); i++) g = g.add(0, -1, 0);    // retombe au sol
        double gy = Math.floor(g.y - 0.05) + 1.0;
        if (gy > c.y + 0.6) gy = c.y;
        boolean big = kind() == METEOR;
        if (big) {
            level.playSound(null, c.x, c.y, c.z, FireFamilyRegistry.SND_BOSS_METEOR.get(), SoundSource.HOSTILE, 2.0F, 0.9F + random.nextFloat() * 0.2F);
            level.sendParticles(FireFamilyRegistry.FLAME.get(), c.x, gy + 0.5, c.z, 40, 1.2, 0.5, 1.2, 0.15);
            level.sendParticles(FireFamilyRegistry.EMBER.get(), c.x, gy + 0.3, c.z, 50, 0.8, 0.2, 0.8, 0.45);
            level.sendParticles(FireFamilyRegistry.SMOKE.get(), c.x, gy + 1.0, c.z, 20, 1.0, 0.6, 1.0, 0.04);
            level.sendParticles(FireFamilyRegistry.ASH.get(), c.x, gy + 0.3, c.z, 20, 1.2, 0.2, 1.2, 0.08);
        } else {
            level.playSound(null, c.x, c.y, c.z, FireFamilyRegistry.SND_MAG_IMPACT.get(), SoundSource.HOSTILE, 1.0F, 1.3F);
            level.sendParticles(FireFamilyRegistry.FLAME.get(), c.x, gy + 0.3, c.z, 16, 0.5, 0.2, 0.5, 0.08);
            level.sendParticles(FireFamilyRegistry.EMBER.get(), c.x, gy + 0.2, c.z, 24, 0.4, 0.1, 0.4, 0.3);
            level.sendParticles(FireFamilyRegistry.SMOKE.get(), c.x, gy + 0.4, c.z, 8, 0.5, 0.2, 0.5, 0.02);
        }
        Entity owner = getOwner();
        double r = big ? 2.6 : 1.4;
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new AABB(c, c).inflate(r, 1.5, r), e -> e.distanceToSqr(c) <= r * r * 1.6 && FlameCreature.canHurt(owner, e))) {
            if (owner instanceof LivingEntity o && o.isAlive()) RpgCombat.mobHit(o, e, damageMult);
            else e.hurt(this.damageSources().magic(), 3.0F);
            FlameCreature.ignite(e, 3.0F);
        }
        FireHazardEntity pool = new FireHazardEntity(FireFamilyRegistry.FIRE_HAZARD.get(), level);
        pool.setup(owner instanceof LivingEntity o ? o : null, FireHazardEntity.LAVA_POOL, big ? 2.6F : 1.9F, FireHazardEntity.LAVA_POOL_TICKS, big ? 0.25 : 0.3);
        pool.setPos(c.x, gy + 0.02, c.z);
        level.addFreshEntity(pool);
        this.discard();
    }

    /** La plume se plante : la cible touchee brule, une gerbe de braises au point d'impact. */
    private void stick(ServerLevel level, HitResult result) {
        if (isRemoved()) return;
        Vec3 c = result.getLocation();
        level.playSound(null, c.x, c.y, c.z, FireFamilyRegistry.SND_CROW_FEATHER_HIT.get(), SoundSource.HOSTILE, 0.9F, 0.9F + random.nextFloat() * 0.25F);
        level.sendParticles(FireFamilyRegistry.EMBER.get(), c.x, c.y, c.z, 8, 0.1, 0.1, 0.1, 0.12);
        level.sendParticles(FireFamilyRegistry.FLAME.get(), c.x, c.y, c.z, 3, 0.1, 0.1, 0.1, 0.02);
        if (result instanceof EntityHitResult eh && eh.getEntity() instanceof LivingEntity e && FlameCreature.canHurt(getOwner(), e)) {
            if (getOwner() instanceof LivingEntity o && o.isAlive()) RpgCombat.mobHit(o, e, damageMult);
            else e.hurt(this.damageSources().magic(), 2.0F);
            FlameCreature.ignite(e, 2.0F);
        }
        this.discard();
    }
}
