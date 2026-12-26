package com.mmorpg.entity.gobelin;

import com.mmorpg.combat.RpgCombat;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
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
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.List;
import java.util.UUID;

/**
 * Zone d'effet au sol des gobelins.
 * <ul>
 *   <li>{@link #SMOKE} : nuage de fumee du surineur : aveugle et ralentit ses ennemis, une fois par demi-seconde.</li>
 * </ul>
 */
public class GoblinHazardEntity extends Entity {
    public static final int SMOKE = 0;
    /** Totem de foudre du chaman : foudroie l'ennemi le plus proche chaque seconde, soigne les gobelins. */
    public static final int TOTEM = 1;
    /** Gaz corrosif de l'artificier : empoisonne et ralentit, ronge un peu chaque seconde. */
    public static final int GAS = 2;
    private static final EntityDataAccessor<Integer> KIND = SynchedEntityData.defineId(GoblinHazardEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Float> RADIUS = SynchedEntityData.defineId(GoblinHazardEntity.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Integer> LIFE = SynchedEntityData.defineId(GoblinHazardEntity.class, EntityDataSerializers.INT);
    private @Nullable UUID ownerId;
    private @Nullable LivingEntity owner;
    private double damageMult = 1.0;

    public GoblinHazardEntity(EntityType<?> type, Level level) {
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
        builder.define(KIND, SMOKE);
        builder.define(RADIUS, 2.0F);
        builder.define(LIFE, 60);
    }

    @Override
    public void tick() {
        super.tick();
        if (this.level().isClientSide()) {
            GoblinFx.hazardTick(this);
            return;
        }
        ServerLevel level = (ServerLevel) this.level();
        if (owner == null && ownerId != null && level.getEntity(ownerId) instanceof LivingEntity o) owner = o;
        if (kind() == SMOKE && tickCount % 10 == 2) {
            for (LivingEntity e : victims(level, radius(), 2.5)) {
                e.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 40, 0), this);
                e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 20, 1), this);
                if (damageMult > 0 && tickCount % 20 == 2) hurt(e, damageMult);
            }
        }
        if (kind() == TOTEM && tickCount % 20 == 10) totemPulse(level);
        if (kind() == GAS && tickCount % 10 == 3) {
            for (LivingEntity e : victims(level, radius(), 2.5)) {
                e.addEffect(new MobEffectInstance(MobEffects.POISON, 60, 1), this);
                e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 20, 0), this);
                if (tickCount % 20 == 3) hurt(e, damageMult);
            }
        }
        if (tickCount >= life()) this.discard();
    }

    private void totemPulse(ServerLevel level) {
        Vec3 top = position().add(0, 1.7, 0);
        LivingEntity best = null;
        double bd = Double.MAX_VALUE;
        for (LivingEntity e : victims(level, radius(), 4.0)) {
            double d = e.distanceToSqr(this);
            if (d < bd) {
                bd = d;
                best = e;
            }
        }
        if (best != null) {
            Vec3 c = best.position().add(0, best.getBbHeight() * 0.6, 0);
            Vec3 mid = top.add(c).scale(0.5).add(0, 0.6, 0);
            level.addFreshEntity(com.mmorpg.entity.SkillFxEntity.create(level, com.mmorpg.entity.FxKind.CHAIN, top, 0.25, GobelinChamanEntity.ELEC, 4)
                    .points(List.of(top, mid, c)));
            level.sendParticles(GoblinRegistry.ZAP.get(), c.x, c.y, c.z, 8, 0.2, 0.3, 0.2, 0.08);
            hurt(best, damageMult);
            net.minecraft.sounds.SoundEvent snd = GoblinRegistry.SND_CHA_ZAP.get();
            float pitch = 0.9F + random.nextFloat() * 0.2F;
            level.playSound(null, getX(), getY(), getZ(), snd, net.minecraft.sounds.SoundSource.HOSTILE, 1.0F, pitch);
            GoblinCreature.logSound(snd, 1.0F, pitch);
        }
        for (GoblinCreature g : level.getEntitiesOfClass(GoblinCreature.class, getBoundingBox().inflate(radius(), 3.0, radius()),
                g -> g.isAlive() && g.getHealth() < g.getMaxHealth())) {
            g.heal(3.0F);
            level.sendParticles(net.minecraft.core.particles.ParticleTypes.HAPPY_VILLAGER, g.getX(), g.getY() + 1.2, g.getZ(), 4, 0.3, 0.4, 0.3, 0.0);
        }
    }

    private List<LivingEntity> victims(ServerLevel level, float r, double height) {
        return level.getEntitiesOfClass(LivingEntity.class, new AABB(getX() - r, getY() - 0.5, getZ() - r, getX() + r, getY() + height, getZ() + r),
                e -> e.distanceToSqr(getX(), e.getY(), getZ()) <= r * r && GoblinCreature.canHurt(owner, e));
    }

    private void hurt(LivingEntity e, double mult) {
        if (owner != null && owner.isAlive()) RpgCombat.mobHit(owner, e, mult);
        else e.hurt(this.damageSources().magic(), 2.0F);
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
