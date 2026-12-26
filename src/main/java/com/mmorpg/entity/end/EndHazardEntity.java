package com.mmorpg.entity.end;

import com.mmorpg.combat.RpgCombat;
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

import java.util.UUID;

/**
 * Zone d'effet au sol de la famille de l'End.
 * <ul>
 *   <li>{@link #VOID_POOL} : nappe de neant laissee par la boule du Dracith ; toutes les {@link #POOL_PULSE} ticks, petits
 *       degats, faiblesse et lenteur a qui s'y tient, pendant {@link #POOL_TICKS} ticks.</li>
 * </ul>
 */
public class EndHazardEntity extends Entity {
    public static final int VOID_POOL = 0;
    /** Faille du Necrith : cercle de runes (avertissement {@link #RIFT_DELAY} ticks), puis pointes de neant (degats, cible clouee et soulevee). */
    public static final int RIFT = 1;
    /** Nova du Necrith : anneau de neant qui s'etend jusqu'au rayon en {@link #NOVA_TICKS} ticks (degats et recul au passage). */
    public static final int NOVA = 2;
    /** Onde de choc des poings du Golith : anneau de pierre qui s'etend en {@link #SHOCK_TICKS} ticks (degats, projete en l'air). */
    public static final int SHOCK = 3;
    /** Ligne de pics du Golith : pointes d'obsidienne qui jaillissent une a une le long de sa direction (yRot), une tous les
     *  {@link #LINE_STEP} blocs par tick, sur {@link #LINE_COUNT} pointes. */
    public static final int SPIKE_LINE = 4;
    /** Balise du Javelith : javelot plante dans un cercle (le Javelith s'y teleporte) ; purement visuelle. */
    public static final int BEACON = 5;
    public static final int BEACON_TICKS = 30;
    /** Taillade du Fendith : arc de neant (purement visuel) ; xRot = inclinaison du plan, rayon negatif = balayage inverse. */
    public static final int SLASH = 6;
    /** Vortex du tourbillon du Fendith : blesse et aspire toutes les {@link #VORTEX_PULSE} ticks. */
    public static final int VORTEX = 7;
    /** Singularite du Nihilarque : aspire tout vers son centre (sans degats) ; l'implosion est une NOVA a part. */
    public static final int SINGULARITY = 8;
    public static final int SLASH_TICKS = 7, VORTEX_TICKS = 14, VORTEX_PULSE = 3;
    public static final int SHOCK_TICKS = 6, LINE_COUNT = 15, LINE_TICKS = 40;
    public static final double LINE_STEP = 0.75, LINE_START = 0.6;
    public static final int POOL_TICKS = 100, POOL_PULSE = 10;
    public static final int RIFT_DELAY = 18, RIFT_TICKS = 44, NOVA_TICKS = 10;
    private final java.util.Set<UUID> struck = new java.util.HashSet<>();
    private static final EntityDataAccessor<Integer> KIND = SynchedEntityData.defineId(EndHazardEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Float> RADIUS = SynchedEntityData.defineId(EndHazardEntity.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Integer> LIFE = SynchedEntityData.defineId(EndHazardEntity.class, EntityDataSerializers.INT);
    private @Nullable UUID ownerId;
    private @Nullable LivingEntity owner;
    private double damageMult = 1.0;

    public EndHazardEntity(EntityType<?> type, Level level) {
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
        builder.define(KIND, VOID_POOL);
        builder.define(RADIUS, 1.5F);
        builder.define(LIFE, 40);
    }

    @Override
    public void tick() {
        super.tick();
        if (this.level().isClientSide()) {
            EndFamilyFx.hazardTick(this);
            return;
        }
        ServerLevel level = (ServerLevel) this.level();
        if (owner == null && ownerId != null && level.getEntity(ownerId) instanceof LivingEntity o) owner = o;
        if (kind() == VOID_POOL) {
            if (tickCount == 2) level.playSound(null, getX(), getY(), getZ(), EndFamilyRegistry.SND_DRAC_POOL.get(), SoundSource.HOSTILE, 0.9F, 1.0F);
            if (tickCount % POOL_PULSE == 5 && tickCount < life() - 10) pool(level);
        }
        if (kind() == RIFT) {
            if (tickCount == 1) level.playSound(null, getX(), getY(), getZ(), EndFamilyRegistry.SND_NEC_RIFT.get(), SoundSource.HOSTILE, 1.2F, 1.0F);
            if (tickCount == RIFT_DELAY) rift(level);
        }
        if (kind() == NOVA && tickCount <= NOVA_TICKS) nova(level);
        if (kind() == SHOCK && tickCount <= SHOCK_TICKS) shock(level);
        if (kind() == VORTEX && tickCount % VORTEX_PULSE == 1 && tickCount < VORTEX_TICKS) vortex(level);
        if (kind() == SINGULARITY && tickCount < life() - 2) singularity(level);
        if (kind() == SPIKE_LINE && tickCount <= LINE_COUNT) spikeLine(level, tickCount - 1);
        if (tickCount >= life()) this.discard();
    }

    /** Les pointes jaillissent : degats, cible clouee (lenteur forte) et soulevee. */
    private void rift(ServerLevel level) {
        level.playSound(null, getX(), getY(), getZ(), EndFamilyRegistry.SND_NEC_SPIKES.get(), SoundSource.HOSTILE, 1.5F, 1.0F);
        level.sendParticles(EndFamilyRegistry.OBSIDIAN_CHIP.get(), getX(), getY() + 0.3, getZ(), 14, radius() * 0.5, 0.2, radius() * 0.5, 0.2);
        level.sendParticles(EndFamilyRegistry.VOID_FLAME.get(), getX(), getY() + 0.4, getZ(), 16, radius() * 0.5, 0.3, radius() * 0.5, 0.05);
        for (LivingEntity e : victims(level, radius(), 2.5)) {
            hurt(e, damageMult);
            e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 30, 4), this);
            e.setDeltaMovement(e.getDeltaMovement().multiply(0.2, 0, 0.2).add(0, 0.55, 0));
            e.needsSync = true;
        }
    }

    /** Le vortex blesse et aspire vers son centre. */
    private void vortex(ServerLevel level) {
        if (tickCount == 1) level.playSound(null, getX(), getY(), getZ(), EndFamilyRegistry.SND_FEN_SLASH.get(), SoundSource.HOSTILE, 1.0F, 0.8F);
        for (LivingEntity e : victims(level, radius(), 2.2)) {
            hurt(e, damageMult);
            net.minecraft.world.phys.Vec3 in = position().subtract(e.position()).multiply(1, 0, 1);
            if (in.lengthSqr() > 0.25) e.setDeltaMovement(e.getDeltaMovement().add(in.normalize().scale(0.18)));
            e.needsSync = true;
        }
    }

    /** La singularite aspire : plus fort pres du centre et a mesure qu'elle grossit. */
    private void singularity(ServerLevel level) {
        float k = Math.min(1.0F, tickCount / 12.0F);
        for (LivingEntity e : victims(level, radius(), 4.0)) {
            net.minecraft.world.phys.Vec3 in = position().subtract(e.position()).multiply(1, 0, 1);
            double d = in.length();
            if (d < 0.8) continue;
            e.setDeltaMovement(e.getDeltaMovement().add(in.scale(1.0 / d).scale(k * (0.05 + 0.07 * (1.0 - d / radius())))));
            e.needsSync = true;
        }
    }

    /** Position (monde) de la i-eme pointe de la ligne. */
    public net.minecraft.world.phys.Vec3 linePoint(int i) {
        float yaw = getYRot() * net.minecraft.util.Mth.DEG_TO_RAD;
        double d = LINE_START + i * LINE_STEP;
        return new net.minecraft.world.phys.Vec3(getX() - net.minecraft.util.Mth.sin(yaw) * d, getY(), getZ() + net.minecraft.util.Mth.cos(yaw) * d);
    }

    private void spikeLine(ServerLevel level, int i) {
        net.minecraft.world.phys.Vec3 p = linePoint(i);
        if (i % 3 == 0) level.playSound(null, p.x, p.y, p.z, EndFamilyRegistry.SND_GOL_SPIKES.get(), SoundSource.HOSTILE, 1.0F, 0.9F + random.nextFloat() * 0.2F);
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new AABB(p.x - 0.9, p.y - 0.5, p.z - 0.9, p.x + 0.9, p.y + 2.0, p.z + 0.9),
                e -> EndCreature.canHurt(owner, e))) {
            if (!struck.add(e.getUUID())) continue;
            hurt(e, damageMult);
            e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 25, 2), this);
            e.setDeltaMovement(e.getDeltaMovement().multiply(0.3, 0, 0.3).add(0, 0.6, 0));
            e.needsSync = true;
        }
    }

    /** L'onde de pierre grandit : touche une fois chaque victime, la projette en l'air et vers l'exterieur. */
    private void shock(ServerLevel level) {
        float r = radius() * tickCount / SHOCK_TICKS;
        for (LivingEntity e : victims(level, r, 1.6)) {
            if (!struck.add(e.getUUID())) continue;
            hurt(e, damageMult);
            net.minecraft.world.phys.Vec3 away = e.position().subtract(position()).multiply(1, 0, 1);
            away = away.lengthSqr() < 1.0E-4 ? new net.minecraft.world.phys.Vec3(1, 0, 0) : away.normalize();
            e.setDeltaMovement(e.getDeltaMovement().add(away.scale(0.6)).add(0, 0.5, 0));
            e.needsSync = true;
        }
    }

    /** L'anneau grandit : touche une fois chaque victime qu'il croise et la repousse vers l'exterieur. */
    private void nova(ServerLevel level) {
        float r = radius() * tickCount / NOVA_TICKS;
        for (LivingEntity e : victims(level, r, 2.0)) {
            if (!struck.add(e.getUUID())) continue;
            hurt(e, damageMult);
            net.minecraft.world.phys.Vec3 away = e.position().subtract(position()).multiply(1, 0, 1);
            away = away.lengthSqr() < 1.0E-4 ? new net.minecraft.world.phys.Vec3(1, 0, 0) : away.normalize();
            e.setDeltaMovement(e.getDeltaMovement().add(away.scale(0.9)).add(0, 0.3, 0));
            e.needsSync = true;
        }
    }

    private Iterable<LivingEntity> victims(ServerLevel level, float r, double height) {
        return level.getEntitiesOfClass(LivingEntity.class, new AABB(getX() - r, getY() - 0.5, getZ() - r, getX() + r, getY() + height, getZ() + r),
                e -> e.distanceToSqr(getX(), e.getY(), getZ()) <= r * r && EndCreature.canHurt(owner, e));
    }

    private void pool(ServerLevel level) {
        for (LivingEntity e : victims(level, radius(), 1.4)) {
            hurt(e, damageMult);
            e.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 50, 0), this);
            e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 25, 0), this);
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
