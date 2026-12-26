package com.mmorpg.entity.feu;

import com.mmorpg.combat.RpgCombat;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.damagesource.DamageSource;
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
 * Zone d'effet de la famille de feu.
 * <ul>
 *   <li>{@link #WHIP} : trace du fouet de flammes du Djinnar (visuel, oriente selon la rotation de l'entite ; les degats
 *       sont appliques par le Djinnar).</li>
 *   <li>{@link #PILLAR} : colonne de feu du Djinnar ; le sol rougeoie et se fend pendant {@link #PILLAR_DELAY} ticks, puis
 *       une colonne de flammes jaillit : degats, projection en l'air et brulure a qui est dans le cercle. Il faut en sortir.</li>
 * </ul>
 */
public class FireHazardEntity extends Entity {
    public static final int WHIP = 0, PILLAR = 1;
    public static final int WHIP_TICKS = 9;
    public static final int PILLAR_DELAY = 22, PILLAR_TICKS = PILLAR_DELAY + 18;
    private static final EntityDataAccessor<Integer> KIND = SynchedEntityData.defineId(FireHazardEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Float> RADIUS = SynchedEntityData.defineId(FireHazardEntity.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Integer> LIFE = SynchedEntityData.defineId(FireHazardEntity.class, EntityDataSerializers.INT);
    private @Nullable UUID ownerId;
    private @Nullable LivingEntity owner;
    private double damageMult = 1.0;

    public FireHazardEntity(EntityType<?> type, Level level) {
        super(type, level);
        this.noPhysics = true;
    }

    public void setup(@Nullable LivingEntity owner, int kind, float radius, int life, double damageMult) {
        this.owner = owner;
        this.ownerId = owner != null ? owner.getUUID() : null;
        this.entityData.set(KIND, kind);
        this.entityData.set(RADIUS, radius);
        this.entityData.set(LIFE, life);
        this.damageMult = damageMult;
    }

    public int kind() {
        return this.entityData.get(KIND);
    }

    public float radius() {
        return this.entityData.get(RADIUS);
    }

    public int life() {
        return this.entityData.get(LIFE);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(KIND, WHIP);
        builder.define(RADIUS, 1.5F);
        builder.define(LIFE, 40);
    }

    @Override
    public void tick() {
        super.tick();
        if (this.level().isClientSide()) {
            FireFamilyFx.hazardTick(this);
            return;
        }
        ServerLevel level = (ServerLevel) this.level();
        if (owner == null && ownerId != null && level.getEntity(ownerId) instanceof LivingEntity o) owner = o;
        if (kind() == PILLAR && tickCount == PILLAR_DELAY) erupt(level);
        if (tickCount >= life()) this.discard();
    }

    private Iterable<LivingEntity> victims(ServerLevel level, float r, double height) {
        return level.getEntitiesOfClass(LivingEntity.class, new AABB(getX() - r, getY() - 0.5, getZ() - r, getX() + r, getY() + height, getZ() + r),
                e -> e.distanceToSqr(getX(), e.getY(), getZ()) <= r * r && FlameCreature.canHurt(owner, e));
    }

    private void erupt(ServerLevel level) {
        float r = radius();
        level.playSound(null, getX(), getY(), getZ(), FireFamilyRegistry.SND_DJINN_ERUPT.get(), SoundSource.HOSTILE, 1.6F, 0.9F + random.nextFloat() * 0.2F);
        level.sendParticles(FireFamilyRegistry.FLAME.get(), getX(), getY() + 1.0, getZ(), 40, r * 0.4, 1.2, r * 0.4, 0.06);
        level.sendParticles(FireFamilyRegistry.EMBER.get(), getX(), getY() + 0.5, getZ(), 30, r * 0.4, 0.4, r * 0.4, 0.25);
        level.sendParticles(FireFamilyRegistry.SMOKE.get(), getX(), getY() + 2.5, getZ(), 12, r * 0.4, 0.6, r * 0.4, 0.03);
        for (LivingEntity e : victims(level, r, 4.0)) {
            hurt(e, damageMult);
            FlameCreature.ignite(e, 4.0F);
            e.push(0, 0.75, 0);
            e.needsSync = true;
        }
    }

    private void hurt(LivingEntity e, double mult) {
        if (owner != null && owner.isAlive()) RpgCombat.mobHit(owner, e, mult);
        else e.hurt(this.damageSources().magic(), 3.0F);
    }

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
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
    protected void readAdditionalSaveData(ValueInput in) {
    }

    @Override
    protected void addAdditionalSaveData(ValueOutput out) {
    }
}
