package com.mmorpg.entity.desert;

import com.mmorpg.combat.RpgCombat;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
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
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.HashSet;
import java.util.Set;
import java.util.UUID;

/**
 * Zone d'effet au sol de la famille des squelettes du desert.
 * <ul>
 *   <li>{@link #HOWL} : onde d'ame du hurlement du Chacalos ; l'anneau s'elargit de 0,5 bloc jusqu'au rayon en
 *       {@link #HOWL_TICKS} ticks et frappe une fois chaque ennemi au passage du front (degats, faiblesse, lenteur,
 *       petite poussee vers l'exterieur). On l'evite en sautant par-dessus ou en restant hors de portee.</li>
 * </ul>
 */
public class BoneHazardEntity extends Entity {
    public static final int HOWL = 0;
    public static final int HOWL_TICKS = 16;
    private static final EntityDataAccessor<Integer> KIND = SynchedEntityData.defineId(BoneHazardEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Float> RADIUS = SynchedEntityData.defineId(BoneHazardEntity.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Integer> LIFE = SynchedEntityData.defineId(BoneHazardEntity.class, EntityDataSerializers.INT);
    private @Nullable UUID ownerId;
    private @Nullable LivingEntity owner;
    private double damageMult = 1.0;
    private final Set<Integer> hit = new HashSet<>();

    public BoneHazardEntity(EntityType<?> type, Level level) {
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

    /** Rayon du front de l'onde du hurlement a l'instant t (ticks, fractionnaire). */
    public static float howlFront(float t, float radius) {
        float k = Mth.clamp(t / HOWL_TICKS, 0.0F, 1.0F);
        return 0.5F + (radius - 0.5F) * (1.0F - (1.0F - k) * (1.0F - k));
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(KIND, HOWL);
        builder.define(RADIUS, 1.5F);
        builder.define(LIFE, 40);
    }

    @Override
    public void tick() {
        super.tick();
        if (this.level().isClientSide()) {
            DesertFamilyFx.hazardTick(this);
            return;
        }
        ServerLevel level = (ServerLevel) this.level();
        if (owner == null && ownerId != null && level.getEntity(ownerId) instanceof LivingEntity o) owner = o;
        if (kind() == HOWL && tickCount <= HOWL_TICKS + 1) howl(level);
        if (tickCount >= life()) this.discard();
    }

    private Iterable<LivingEntity> victims(ServerLevel level, float r, double height) {
        return level.getEntitiesOfClass(LivingEntity.class, new AABB(getX() - r, getY() - 0.5, getZ() - r, getX() + r, getY() + height, getZ() + r),
                e -> e.distanceToSqr(getX(), e.getY(), getZ()) <= r * r && BoneCreature.canHurt(owner, e));
    }

    private void howl(ServerLevel level) {
        float front = howlFront(tickCount, radius()), back = Math.max(0.0F, front - 1.4F);
        for (LivingEntity e : victims(level, front + 0.4F, 1.6)) {
            double d = Math.sqrt(e.distanceToSqr(getX(), e.getY(), getZ()));
            if (d < back || e.getY() > getY() + 1.1 || !hit.add(e.getId())) continue;       // un saut au bon moment passe au-dessus
            hurt(e, damageMult);
            e.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 80, 0), this);
            e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 50, 1), this);
            Vec3 out = e.position().subtract(position()).multiply(1, 0, 1);
            if (out.lengthSqr() > 1.0E-4) {
                out = out.normalize().scale(0.45);
                e.push(out.x, 0.15, out.z);
                e.needsSync = true;
            }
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
