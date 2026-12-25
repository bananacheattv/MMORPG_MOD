package com.mmorpg.entity.acide;

import com.mmorpg.combat.RpgCombat;
import com.mmorpg.entity.pallastre.PallastreRegistry;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundSource;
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

import java.util.HashSet;
import java.util.Set;
import java.util.UUID;

/**
 * Zone d'effet au sol de la famille du Pallastre.
 * <ul>
 *   <li>{@link #ROOTS} : telegraphe au sol ({@link #ROOT_DELAY} ticks), puis des racines-cristaux jaillissent : degats et immobilisation.</li>
 *   <li>{@link #SPORES} : nuage de spores qui empoisonne et ralentit, une fois par seconde, tant qu'il dure.</li>
 *   <li>{@link #HONEY} : flaque de miel acide collante : englue (forte lenteur) et ronge un peu chaque seconde.</li>
 *   <li>{@link #BURROW} : le sol se fissure et se souleve ({@link #BURROW_DELAY} ticks), puis le Scolastre jaillit : gros degats, projection en l'air.</li>
 * </ul>
 */
public class AcidHazardEntity extends Entity {
    public static final int ROOTS = 0, SPORES = 1, HONEY = 2, BURROW = 3;
    public static final int ROOT_DELAY = 16;
    /** Preavis (ticks) avant que le Scolastre jaillisse sous la zone {@link #BURROW}. */
    public static final int BURROW_DELAY = 20;
    private static final EntityDataAccessor<Integer> KIND = SynchedEntityData.defineId(AcidHazardEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Float> RADIUS = SynchedEntityData.defineId(AcidHazardEntity.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Integer> LIFE = SynchedEntityData.defineId(AcidHazardEntity.class, EntityDataSerializers.INT);
    private @Nullable UUID ownerId;
    private @Nullable LivingEntity owner;
    private double damageMult = 1.0;
    private final Set<Integer> hit = new HashSet<>();

    public AcidHazardEntity(EntityType<?> type, Level level) {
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
        builder.define(KIND, ROOTS);
        builder.define(RADIUS, 1.5F);
        builder.define(LIFE, 40);
    }

    @Override
    public void tick() {
        super.tick();
        if (this.level().isClientSide()) {
            AcidFamilyFx.hazardTick(this);
            return;
        }
        ServerLevel level = (ServerLevel) this.level();
        if (owner == null && ownerId != null && level.getEntity(ownerId) instanceof LivingEntity o) owner = o;
        if (kind() == ROOTS) {
            if (tickCount == ROOT_DELAY) erupt(level);
        } else if (kind() == SPORES && tickCount % 20 == 5) {
            spores(level);
        } else if (kind() == BURROW) {
            if (tickCount == BURROW_DELAY) emerge(level);
        } else if (kind() == HONEY && tickCount % 10 == 0) {
            honey(level, tickCount % 20 == 0);
        }
        if (tickCount >= life()) this.discard();
    }

    private Iterable<LivingEntity> victims(ServerLevel level, float r, double height) {
        return level.getEntitiesOfClass(LivingEntity.class, new AABB(getX() - r, getY() - 0.5, getZ() - r, getX() + r, getY() + height, getZ() + r),
                e -> e.distanceToSqr(getX(), e.getY(), getZ()) <= r * r && AcidCreature.canHurt(owner, e));
    }

    private void erupt(ServerLevel level) {
        float r = radius();
        level.playSound(null, getX(), getY(), getZ(), AcidFamilyRegistry.SND_FLORE_ROOTS.get(), SoundSource.HOSTILE, 1.3F, 0.9F + random.nextFloat() * 0.2F);
        level.sendParticles(PallastreRegistry.ACID_SPLASH.get(), getX(), getY() + 0.1, getZ(), 2, r * 0.4, 0.05, r * 0.4, 0);
        for (int i = 0; i < 18; i++) {
            double a = random.nextDouble() * Math.PI * 2, s = 0.12 * (0.4 + random.nextDouble());
            level.sendParticles(PallastreRegistry.ACID_DROP.get(), getX(), getY() + 0.2, getZ(), 0, Math.cos(a) * s, 0.35 * (0.5 + random.nextDouble()), Math.sin(a) * s, 1.0);
        }
        for (LivingEntity e : victims(level, r, 2.0)) {
            if (!hit.add(e.getId())) continue;
            hurt(e, damageMult);
            e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 35, 4), this);
            e.push(0, 0.35, 0);
            e.needsSync = true;
        }
    }

    private void emerge(ServerLevel level) {
        float r = radius();
        level.sendParticles(PallastreRegistry.ACID_SPLASH.get(), getX(), getY() + 0.1, getZ(), 3, r * 0.4, 0.05, r * 0.4, 0);
        for (int i = 0; i < 22; i++) {
            double a = random.nextDouble() * Math.PI * 2, s = 0.15 * (0.4 + random.nextDouble());
            level.sendParticles(PallastreRegistry.ACID_DROP.get(), getX(), getY() + 0.2, getZ(), 0, Math.cos(a) * s, 0.45 * (0.5 + random.nextDouble()), Math.sin(a) * s, 1.0);
        }
        for (LivingEntity e : victims(level, r, 2.5)) {
            if (!hit.add(e.getId())) continue;
            hurt(e, damageMult);
            e.addEffect(new MobEffectInstance(MobEffects.POISON, 80, 1), this);
            double dx = e.getX() - getX(), dz = e.getZ() - getZ(), l = Math.max(0.3, Math.sqrt(dx * dx + dz * dz));
            e.push(dx / l * 0.35, 0.75, dz / l * 0.35);
            e.needsSync = true;
        }
    }

    private void spores(ServerLevel level) {
        for (LivingEntity e : victims(level, radius(), 2.5)) {
            hurt(e, damageMult);
            e.addEffect(new MobEffectInstance(MobEffects.POISON, 50, 0), this);
            e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 30, 0), this);
        }
    }

    private void honey(ServerLevel level, boolean bite) {
        for (LivingEntity e : victims(level, radius(), 1.2)) {
            e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 20, 3), this);
            if (bite) hurt(e, damageMult);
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
