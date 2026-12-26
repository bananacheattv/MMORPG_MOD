package com.mmorpg.entity.donjon;

import com.mmorpg.combat.RpgCombat;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.projectile.ThrowableProjectile;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.ArrayDeque;
import java.util.Deque;

/**
 * Tir d'un boss de donjon : aspect ({@link #style()}) propre au boss, gravite et duree reglables, tete chercheuse facultative ;
 * a l'impact, le boss proprietaire decide de l'effet ({@link DungeonBoss#shotHit}), apres les degats directs.
 */
public class DungeonShotEntity extends ThrowableProjectile {
    /** Eclat d'amethyste de Geodrax : rapide, tendu, se brise en eclats. */
    public static final int GEODE_SHARD = 0;
    private static final EntityDataAccessor<Integer> STYLE = SynchedEntityData.defineId(DungeonShotEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Float> GRAVITY = SynchedEntityData.defineId(DungeonShotEntity.class, EntityDataSerializers.FLOAT);
    private @Nullable LivingEntity target;
    private double damageMult = 0.5;
    private int maxLife = 80;
    private float homing;
    /** Positions precedentes (client) pour la trainee. */
    public final Deque<Vec3> trail = new ArrayDeque<>();

    public DungeonShotEntity(EntityType<? extends DungeonShotEntity> type, Level level) {
        super(type, level);
    }

    public static DungeonShotEntity fire(ServerLevel level, LivingEntity owner, int style, Vec3 from, Vec3 velocity, double damageMult, float gravity, int life) {
        DungeonShotEntity s = new DungeonShotEntity(DungeonBossRegistry.SHOT.get(), level);
        s.setOwner(owner);
        s.entityData.set(STYLE, style);
        s.entityData.set(GRAVITY, gravity);
        s.damageMult = damageMult;
        s.maxLife = life;
        s.setPos(from.x, from.y, from.z);
        s.setDeltaMovement(velocity);
        level.addFreshEntity(s);
        return s;
    }

    /** Tete chercheuse : part de la correction de trajectoire par tick (0,03 = tourne mal, on l'esquive de cote). */
    public DungeonShotEntity homing(@Nullable LivingEntity target, float strength) {
        this.target = target;
        this.homing = strength;
        return this;
    }

    public int style() {
        return this.entityData.get(STYLE);
    }

    public double damageMult() {
        return damageMult;
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(STYLE, GEODE_SHARD);
        builder.define(GRAVITY, 0.0F);
    }

    @Override
    protected double getDefaultGravity() {
        return this.entityData.get(GRAVITY);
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
            while (trail.size() > 8) trail.removeLast();
            DungeonBossFx.shotTick(this);
            return;
        }
        if (homing > 0 && target != null && target.isAlive() && tickCount > 3) {
            Vec3 v = getDeltaMovement();
            double sp = v.length();
            Vec3 want = target.position().add(0, target.getBbHeight() * 0.55, 0).subtract(position()).normalize().scale(sp);
            setDeltaMovement(v.add(want.subtract(v).scale(homing)).normalize().scale(sp));
        }
        if (tickCount > maxLife) {
            if (getOwner() instanceof DungeonBoss b) b.shotHit((ServerLevel) level(), this, position(), null);
            this.discard();
        }
    }

    @Override
    protected boolean canHitEntity(Entity target) {
        return super.canHitEntity(target) && !(target instanceof DungeonShotEntity) && DungeonBoss.canHurt(getOwner(), target);
    }

    @Override
    protected void onHitEntity(EntityHitResult result) {
        if (!(this.level() instanceof ServerLevel) || !(result.getEntity() instanceof LivingEntity target)) return;
        if (getOwner() instanceof LivingEntity owner) RpgCombat.mobHit(owner, target, damageMult);
        else target.hurt(this.damageSources().magic(), 3.0F);
        if (getOwner() instanceof DungeonBoss b) b.hitsLanded++;
    }

    @Override
    protected void onHit(HitResult result) {
        super.onHit(result);
        if (!(this.level() instanceof ServerLevel level)) return;
        Entity direct = result instanceof EntityHitResult eh ? eh.getEntity() : null;
        if (getOwner() instanceof DungeonBoss b) b.shotHit(level, this, result.getLocation(), direct);
        this.discard();
    }
}
