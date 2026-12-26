package com.mmorpg.entity.glace;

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
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayDeque;
import java.util.Deque;

/** Projectile de la famille des glaces ; son genre ({@link #kind()}) choisit l'aspect, la gravite et l'effet. */
public class FrostShotEntity extends ThrowableProjectile {
    /** Bloc de glace du Yetigel : lourd, en cloche ; se fracasse en eclats (degats de zone) et laisse une plaque de verglas. */
    public static final int BOULDER = 0;
    public static final double BOULDER_GRAVITY = 0.05;
    /** Glacon de l'Oursigel : rapide et tendu, se brise a l'impact (degats + froid). */
    public static final int SHARD = 1;
    private static final double[] GRAVITY = {BOULDER_GRAVITY, 0.012};
    private static final EntityDataAccessor<Integer> KIND = SynchedEntityData.defineId(FrostShotEntity.class, EntityDataSerializers.INT);
    private double damageMult = 0.5;
    private int life;
    /** Positions precedentes (client) pour la trainee. */
    public final Deque<Vec3> trail = new ArrayDeque<>();

    public FrostShotEntity(EntityType<? extends FrostShotEntity> type, Level level) {
        super(type, level);
    }

    public void setup(LivingEntity owner, int kind, double damageMult) {
        this.setOwner(owner);
        this.entityData.set(KIND, kind);
        this.damageMult = damageMult;
    }

    public int kind() {
        return this.entityData.get(KIND);
    }

    /** Vitesse initiale d'un tir en cloche de from vers to en ticks ticks (gravite g par tick, sans frottement). */
    public static Vec3 lob(Vec3 from, Vec3 to, int ticks, double g) {
        Vec3 d = to.subtract(from);
        return new Vec3(d.x / ticks, d.y / ticks + 0.5 * g * (ticks + 1), d.z / ticks);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(KIND, BOULDER);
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
        super.tick();
        if (this.level().isClientSide()) {
            trail.addFirst(this.position());
            while (trail.size() > 6) trail.removeLast();
            GlaceFamilyFx.shotTick(this);
            return;
        }
        if (++life > (kind() == SHARD ? 30 : 100)) this.discard();
    }

    @Override
    protected boolean canHitEntity(Entity target) {
        return super.canHitEntity(target) && !(target instanceof FrostShotEntity) && FrostCreature.canHurt(getOwner(), target);
    }

    @Override
    protected void onHitEntity(EntityHitResult result) {
        if (!(this.level() instanceof ServerLevel) || !(result.getEntity() instanceof LivingEntity target)) return;
        if (getOwner() instanceof LivingEntity owner) RpgCombat.mobHit(owner, target, damageMult);
        else target.hurt(this.damageSources().magic(), 3.0F);
        if (kind() == SHARD) FrostCreature.chill(target, 40, 1, this);
    }

    @Override
    protected void onHit(HitResult result) {
        super.onHit(result);
        if (!(this.level() instanceof ServerLevel level)) return;
        if (kind() == BOULDER) shatter(level, result);
        else {
            Vec3 c = result.getLocation();
            level.playSound(null, c.x, c.y, c.z, GlaceFamilyRegistry.SND_OURS_SHARD.get(), SoundSource.HOSTILE, 0.8F, 0.9F + random.nextFloat() * 0.3F);
            level.sendParticles(GlaceFamilyRegistry.ICE_SHARD.get(), c.x, c.y + 0.1, c.z, 6, 0.1, 0.1, 0.1, 0.1);
            level.sendParticles(GlaceFamilyRegistry.FROST_SPARK.get(), c.x, c.y + 0.1, c.z, 4, 0.15, 0.15, 0.15, 0.03);
        }
        this.discard();
    }

    /** Le bloc se fracasse : eclats et neige, degats autour du point d'impact, plaque de verglas posee au sol. */
    private void shatter(ServerLevel level, HitResult result) {
        Vec3 c = result.getLocation();
        level.playSound(null, c.x, c.y, c.z, (getOwner() instanceof BorealisEntity ? GlaceFamilyRegistry.SND_BOR_BLOCK : GlaceFamilyRegistry.SND_YETI_SMASH).get(),
                SoundSource.HOSTILE, 1.5F, 0.9F + random.nextFloat() * 0.2F);
        level.sendParticles(GlaceFamilyRegistry.ICE_SHARD.get(), c.x, c.y + 0.3, c.z, 30, 0.4, 0.3, 0.4, 0.2);
        level.sendParticles(GlaceFamilyRegistry.SNOW_PUFF.get(), c.x, c.y + 0.3, c.z, 20, 0.7, 0.2, 0.7, 0.06);
        level.sendParticles(GlaceFamilyRegistry.FROST_SPARK.get(), c.x, c.y + 0.4, c.z, 14, 0.8, 0.4, 0.8, 0.05);
        LivingEntity owner = getOwner() instanceof LivingEntity o ? o : null;
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new AABB(c, c).inflate(2.6, 1.6, 2.6),
                e -> e.distanceToSqr(c) <= 2.6 * 2.6 + 1.0 && FrostCreature.canHurt(owner, e))) {
            if (result instanceof EntityHitResult eh && eh.getEntity() == e) continue;   // deja touche de plein fouet
            if (owner != null) RpgCombat.mobHit(owner, e, damageMult * 0.6);
            else e.hurt(this.damageSources().magic(), 2.0F);
            Vec3 out = e.position().subtract(c).multiply(1, 0, 1);
            if (out.lengthSqr() > 1.0E-4) {
                out = out.normalize().scale(0.4);
                e.push(out.x, 0.25, out.z);
                e.needsSync = true;
            }
            FrostCreature.chill(e, 40, 1, this);
        }
        BlockHitResult down = level.clip(new ClipContext(c.add(0, 0.5, 0), c.add(0, -5.0, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this));
        double y = down.getType() == HitResult.Type.BLOCK ? down.getLocation().y : c.y;
        FrostHazardEntity h = new FrostHazardEntity(GlaceFamilyRegistry.FROST_HAZARD.get(), level);
        h.setup(owner, FrostHazardEntity.ICE_PATCH, 2.6F, FrostHazardEntity.PATCH_TICKS, 0.15);
        h.setPos(c.x, y + 0.02, c.z);
        level.addFreshEntity(h);
    }
}
