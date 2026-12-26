package com.mmorpg.entity.glace;

import com.mmorpg.combat.RpgCombat;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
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
 * Zone d'effet au sol de la famille des glaces.
 * <ul>
 *   <li>{@link #SPIKE_LINE} : ruade du Cervigel ; une fissure de givre file au sol dans la direction de l'entite (sa rotation),
 *       sur {@link #radius()} blocs, a raison d'un bloc tous les {@link #SPIKE_STEP} ticks ; {@link #SPIKE_DELAY} ticks apres le
 *       passage de la fissure, un faisceau de pics de glace jaillit (degats, projection en l'air, froid), reste dresse
 *       {@link #SPIKE_STAND} ticks puis se brise. On l'evite en sortant de la ligne quand la fissure arrive.</li>
 *   <li>{@link #ICE_PATCH} : plaque de verglas laissee par le bloc de glace du Yetigel ; ralentit et glace ceux qui s'y tiennent.</li>
 *   <li>{@link #FROST_RING} : onde de givre du bond du Yetigel ; un anneau de glace s'elargit au sol jusqu'a {@link #radius()} en
 *       {@link #RING_TICKS} ticks et frappe une fois ceux qu'il traverse en etant au sol : on l'evite en sautant au bon moment.</li>
 *   <li>{@link #ICE_PRISON} : prison de glace du regard du Harfangel (visuelle : le gel est pose par le regard) ; des
 *       cristaux jaillissent autour de la victime et se referment sur elle, puis volent en eclats.</li>
 *   <li>{@link #ERUPT_MARK} : marque d'eruption (purement visuelle) : la neige se fend la ou l'Hermigel va surgir.</li>
 * </ul>
 */
public class FrostHazardEntity extends Entity {
    public static final int SPIKE_LINE = 0;
    public static final int ICE_PATCH = 1, FROST_RING = 2, ERUPT_MARK = 3, ICE_PRISON = 4;
    public static final int PATCH_TICKS = 120, RING_TICKS = 16, PRISON_TICKS = 50;
    public static final int SPIKE_STEP = 2, SPIKE_DELAY = 8, SPIKE_STAND = 26, SPIKE_BREAK = 8;
    private static final EntityDataAccessor<Integer> KIND = SynchedEntityData.defineId(FrostHazardEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Float> RADIUS = SynchedEntityData.defineId(FrostHazardEntity.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Integer> LIFE = SynchedEntityData.defineId(FrostHazardEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Float> DIR = SynchedEntityData.defineId(FrostHazardEntity.class, EntityDataSerializers.FLOAT);
    private @Nullable UUID ownerId;
    private @Nullable LivingEntity owner;
    private double damageMult = 1.0;
    private final Set<Integer> hit = new HashSet<>();

    public FrostHazardEntity(EntityType<?> type, Level level) {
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

    /** Ligne de pics de longueur length (blocs) vers yaw (degres, convention Minecraft) ; duree de vie calculee. */
    public void setupLine(@Nullable LivingEntity owner, float yaw, float length, double damageMult) {
        setup(owner, SPIKE_LINE, length, spikeTick(spikeCount(length) - 1) + SPIKE_STAND + SPIKE_BREAK + 2, damageMult);
        this.entityData.set(DIR, yaw);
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

    /** Direction (degres) des zones orientees. */
    public float dir() {
        return this.entityData.get(DIR);
    }

    /** Rayon de l'onde de givre a l'instant t (ticks). */
    public static float ringRadius(float max, float t) {
        return max * Mth.clamp(t / RING_TICKS, 0.0F, 1.0F);
    }

    public static int spikeCount(float length) {
        return Math.max(1, (int) length);
    }

    /** Instant (ticks) ou le faisceau i jaillit. */
    public static int spikeTick(int i) {
        return i * SPIKE_STEP + SPIKE_DELAY;
    }

    /** Position (monde) du faisceau i de la ligne. */
    public Vec3 spikePos(int i) {
        float yaw = dir() * Mth.DEG_TO_RAD;
        double d = 1.0 + i;
        return new Vec3(getX() - Mth.sin(yaw) * d, getY(), getZ() + Mth.cos(yaw) * d);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(KIND, SPIKE_LINE);
        builder.define(RADIUS, 1.5F);
        builder.define(LIFE, 40);
        builder.define(DIR, 0.0F);
    }

    @Override
    public void tick() {
        super.tick();
        if (this.level().isClientSide()) {
            GlaceFamilyFx.hazardTick(this);
            return;
        }
        ServerLevel level = (ServerLevel) this.level();
        if (owner == null && ownerId != null && level.getEntity(ownerId) instanceof LivingEntity o) owner = o;
        if (kind() == SPIKE_LINE) spikes(level);
        else if (kind() == ICE_PATCH) patch(level);
        else if (kind() == FROST_RING) ring(level);
        if (tickCount >= life()) this.discard();
    }

    private Iterable<LivingEntity> victims(ServerLevel level, Vec3 c, float r, double height) {
        return level.getEntitiesOfClass(LivingEntity.class, new AABB(c.x - r, c.y - 0.5, c.z - r, c.x + r, c.y + height, c.z + r),
                e -> e.distanceToSqr(c.x, e.getY(), c.z) <= r * r && FrostCreature.canHurt(owner, e));
    }

    private void spikes(ServerLevel level) {
        int n = spikeCount(radius());
        for (int i = 0; i < n; i++) {
            if (tickCount != spikeTick(i)) continue;
            Vec3 c = spikePos(i);
            if (i % 2 == 0 || i == n - 1)
                level.playSound(null, c.x, c.y, c.z, GlaceFamilyRegistry.SND_CERF_SPIKES.get(), SoundSource.HOSTILE, 0.9F, 0.85F + random.nextFloat() * 0.3F);
            for (LivingEntity e : victims(level, c, 0.95F, 2.2)) {
                if (!hit.add(e.getId())) continue;
                hurt(e, damageMult);
                e.push(0.0, 0.55, 0.0);
                e.needsSync = true;
                FrostCreature.chill(e, 60, 1, this);
            }
        }
    }

    private void patch(ServerLevel level) {
        if (tickCount % 10 != 0) return;
        for (LivingEntity e : victims(level, position(), radius(), 1.0)) {
            FrostCreature.chill(e, 25, 1, this);
            if (tickCount % 20 == 0 && hit.add(e.getId() * 31 + tickCount)) hurt(e, damageMult);
        }
    }

    private void ring(ServerLevel level) {
        if (tickCount > RING_TICKS) return;
        float r = ringRadius(radius(), tickCount), prev = ringRadius(radius(), tickCount - 1);
        Vec3 c = position();
        for (LivingEntity e : victims(level, c, r + 0.6F, 1.2)) {
            double d = Math.sqrt(e.distanceToSqr(c.x, e.getY(), c.z));
            if (d < prev - 0.6 || e.getY() - c.y > 0.45 || !hit.add(e.getId())) continue;    // en l'air : l'onde passe dessous
            hurt(e, damageMult);
            Vec3 out = new Vec3(e.getX() - c.x, 0, e.getZ() - c.z);
            out = out.lengthSqr() > 1.0E-4 ? out.normalize().scale(0.5) : Vec3.ZERO;
            e.push(out.x, 0.4, out.z);
            e.needsSync = true;
            FrostCreature.freeze(e, 30, this);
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
