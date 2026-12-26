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
import net.minecraft.util.Mth;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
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
    public static final int WHIP = 0, PILLAR = 1, LAVA_POOL = 2, QUAKE = 3, TRAIL = 4, EMERGE = 5, RING = 6;
    /** Mur de flammes de l'embrasement du Molossard : part de lui en anneau jusqu'a son rayon. */
    public static final int RING_TICKS = 12;
    /** Trainee de feu laissee au sol par la comete du Corbrase. */
    public static final int TRAIL_TICKS = 60;
    public static final int LAVA_POOL_TICKS = 110;
    /** Duree de l'onde de choc de l'eruption (de 0 au rayon) ; les geysers jaillissent sur son passage. */
    public static final int QUAKE_TICKS = 14;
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
        if ((kind() == PILLAR || kind() == EMERGE) && tickCount == PILLAR_DELAY) erupt(level);
        if (kind() == LAVA_POOL) pool(level);
        if (kind() == QUAKE) quake(level);
        if (kind() == RING) ring(level);
        if (kind() == TRAIL && tickCount % 10 == 4 && tickCount < life() - 10) {
            for (LivingEntity e : victims(level, radius(), 1.2)) {
                hurt(e, damageMult);
                FlameCreature.ignite(e, 2.0F);
            }
        }
        if (tickCount >= life()) this.discard();
    }

    private Iterable<LivingEntity> victims(ServerLevel level, float r, double height) {
        return level.getEntitiesOfClass(LivingEntity.class, new AABB(getX() - r, getY() - 0.5, getZ() - r, getX() + r, getY() + height, getZ() + r),
                e -> e.distanceToSqr(getX(), e.getY(), getZ()) <= r * r && FlameCreature.canHurt(owner, e));
    }

    private void erupt(ServerLevel level) {
        float r = radius();
        if (kind() == PILLAR)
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

    /** Flaque de lave : brule qui reste dedans (toutes les 10 ticks), gresille. */
    private void pool(ServerLevel level) {
        if (tickCount == 1 || tickCount % 40 == 0)
            level.playSound(null, getX(), getY(), getZ(), FireFamilyRegistry.SND_MAG_POOL.get(), SoundSource.HOSTILE, tickCount == 1 ? 1.0F : 0.6F, 0.9F + random.nextFloat() * 0.2F);
        if (tickCount % 10 != 5 || tickCount > life() - 15) return;
        for (LivingEntity e : victims(level, radius() * 0.9F, 1.0)) {
            hurt(e, damageMult);
            FlameCreature.ignite(e, 2.0F);
        }
    }

    private final java.util.Set<Integer> quakeHit = new java.util.HashSet<>();

    /** Onde de choc : un anneau qui s'elargit au sol ; touche une fois qui est au sol sur son passage (sauter l'evite). */
    public float quakeRadius(float t) {
        return radius() * Mth.clamp(t / QUAKE_TICKS, 0.0F, 1.0F);
    }

    private void quake(ServerLevel level) {
        if (tickCount > QUAKE_TICKS + 1) return;
        float r1 = quakeRadius(tickCount), r0 = Math.max(0.0F, quakeRadius(tickCount - 1) - 0.6F);
        for (LivingEntity e : victims(level, r1 + 0.4F, 1.2)) {
            double d = Math.sqrt(e.distanceToSqr(getX(), e.getY(), getZ()));
            if (d < r0 || !quakeHit.add(e.getId()) || e.getY() > getY() + 0.7) continue;
            hurt(e, damageMult);
            FlameCreature.ignite(e, 2.0F);
            Vec3 out = new Vec3(e.getX() - getX(), 0, e.getZ() - getZ());
            out = out.lengthSqr() > 1.0E-4 ? out.normalize() : Vec3.ZERO;
            e.push(out.x * 0.6, 0.55, out.z * 0.6);
            e.needsSync = true;
        }
        if (tickCount % 3 == 0) {                                // geysers de magma sur le front de l'onde
            for (int i = 0; i < 6; i++) {
                double a = (i + (tickCount / 3) * 0.5) * Math.PI / 3;
                double x = getX() + Math.cos(a) * r1, z = getZ() + Math.sin(a) * r1;
                level.sendParticles(FireFamilyRegistry.FLAME.get(), x, getY() + 0.4, z, 3, 0.15, 0.4, 0.15, 0.1);
            }
        }
    }

    public float ringRadius(float t) {
        return radius() * Mth.clamp(t / RING_TICKS, 0.0F, 1.0F);
    }

    /** Mur de flammes : touche une fois qui est sur son passage (on ne le saute pas, il faut etre deja hors du rayon). */
    private void ring(ServerLevel level) {
        if (tickCount > RING_TICKS + 1) return;
        float r1 = ringRadius(tickCount), r0 = Math.max(0.0F, ringRadius(tickCount - 1) - 0.6F);
        for (LivingEntity e : victims(level, r1 + 0.4F, 2.2)) {
            double d = Math.sqrt(e.distanceToSqr(getX(), e.getY(), getZ()));
            if (d < r0 || !quakeHit.add(e.getId())) continue;
            hurt(e, damageMult);
            FlameCreature.ignite(e, 3.0F);
            Vec3 out = new Vec3(e.getX() - getX(), 0, e.getZ() - getZ());
            out = out.lengthSqr() > 1.0E-4 ? out.normalize() : Vec3.ZERO;
            e.push(out.x * 0.5, 0.3, out.z * 0.5);
            e.needsSync = true;
        }
        if (tickCount % 2 == 0) {
            for (int i = 0; i < 10; i++) {
                double a = (i + tickCount * 0.25) * Math.PI / 5;
                level.sendParticles(FireFamilyRegistry.FLAME.get(), getX() + Math.cos(a) * r1, getY() + 0.5, getZ() + Math.sin(a) * r1, 2, 0.15, 0.3, 0.15, 0.06);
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
