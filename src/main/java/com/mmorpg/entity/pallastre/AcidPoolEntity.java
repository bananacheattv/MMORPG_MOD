package com.mmorpg.entity.pallastre;

import com.mmorpg.combat.RpgCombat;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.AABB;
import org.jspecify.annotations.Nullable;

import java.util.UUID;

/**
 * Flaque d'acide laissee par le gros crachat : s'etale en 0,4 s, ronge toutes les secondes ce qui se tient dedans
 * (degats + lenteur), gresille et fait des bulles, puis se resorbe pendant sa derniere seconde. N'est pas sauvegardee.
 */
public class AcidPoolEntity extends Entity {
    private static final EntityDataAccessor<Float> RADIUS = SynchedEntityData.defineId(AcidPoolEntity.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Integer> LIFE = SynchedEntityData.defineId(AcidPoolEntity.class, EntityDataSerializers.INT);
    public static final int GROW = 8, SHRINK = 24;
    private @Nullable UUID owner;

    public AcidPoolEntity(EntityType<? extends AcidPoolEntity> type, Level level) {
        super(type, level);
        this.noPhysics = true;
    }

    public void setup(@Nullable LivingEntity owner, float radius, int life) {
        this.owner = owner == null ? null : owner.getUUID();
        this.entityData.set(RADIUS, radius);
        this.entityData.set(LIFE, life);
    }

    public float maxRadius() {
        return this.entityData.get(RADIUS);
    }

    public int life() {
        return this.entityData.get(LIFE);
    }

    /** Rayon actuel : etalement rapide avec leger depassement, puis resorption. */
    public float radius(float partial) {
        float age = this.tickCount + partial;
        float r = maxRadius();
        if (age < GROW) {
            float t = age / GROW;
            return r * (1.0F + 0.12F * Mth.sin(t * Mth.PI)) * (1 - (1 - t) * (1 - t) * (1 - t));
        }
        float left = life() - age;
        return left < SHRINK ? r * Mth.clamp(left / SHRINK, 0, 1) : r;
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(RADIUS, 2.0F);
        builder.define(LIFE, 120);
    }

    @Override
    public void tick() {
        super.tick();
        if (this.level().isClientSide()) {
            PallastreFx.poolTick(this);
            return;
        }
        if (this.tickCount >= life()) {
            this.discard();
            return;
        }
        ServerLevel level = (ServerLevel) this.level();
        if (this.tickCount % 40 == 1) level.playSound(null, getX(), getY(), getZ(), PallastreRegistry.SND_POOL.get(), SoundSource.HOSTILE, 0.9F, 0.9F + random.nextFloat() * 0.2F);
        if (this.tickCount % 9 == 4 && random.nextInt(3) > 0)
            level.playSound(null, getX(), getY(), getZ(), PallastreRegistry.SND_BUBBLE.get(), SoundSource.HOSTILE, 0.6F, 0.8F + random.nextFloat() * 0.4F);
        if (this.tickCount % 20 == 10) burn(level);
    }

    private void burn(ServerLevel level) {
        float r = radius(0);
        if (r < 0.4F) return;
        Entity o = owner == null ? null : level.getEntity(owner);
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new AABB(getX() - r, getY() - 0.5, getZ() - r, getX() + r, getY() + 1.0, getZ() + r))) {
            double dx = e.getX() - getX(), dz = e.getZ() - getZ();
            if (dx * dx + dz * dz > r * r || !PallastreEntity.canHurt(o, e)) continue;
            if (o instanceof LivingEntity lo && lo.isAlive()) RpgCombat.mobHit(lo, e, 0.35);
            else e.hurt(this.damageSources().magic(), 3.0F);
            e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 30, 1), this);
        }
    }

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float damage) {
        return false;
    }

    @Override
    public boolean isPickable() {
        return false;
    }

    @Override
    public PushReaction getPistonPushReaction() {
        return PushReaction.IGNORE_ENTITY;
    }

    @Override
    public boolean shouldRenderAtSqrDistance(double distance) {
        return distance < 64 * 64;
    }

    @Override
    protected void readAdditionalSaveData(ValueInput input) {
    }

    @Override
    protected void addAdditionalSaveData(ValueOutput output) {
    }
}
