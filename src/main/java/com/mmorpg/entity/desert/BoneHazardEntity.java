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
 *   <li>{@link #ARROW_RAIN} : cible de la volee du Sablarcos ; le cercle s'annonce au sol pendant {@link #RAIN_DELAY} ticks,
 *       puis une pluie de fleches d'os s'abat ({@link #RAIN_HIT}) : degats et lenteur dans le cercle, il faut en sortir.</li>
 *   <li>{@link #VENOM_POOL} : flaque du crachat du Scorpios ; toutes les {@link #POOL_PULSE} ticks, petits degats, poison et
 *       lenteur a qui se tient dedans, pendant {@link #POOL_TICKS} ticks.</li>
 *   <li>{@link #CURSE} : nuage de poussiere maudite du vase canope de l'Embaumos ; fletrissure et faiblesse toutes les
 *       10 ticks a qui y reste, pendant {@link #CURSE_TICKS} ticks.</li>
 *   <li>{@link #RITUAL} : cercle de glyphes du rituel de l'Embaumos (visuel ; le soin est applique par l'Embaumos).</li>
 *   <li>{@link #QUICKSAND} : sables mouvants de Pharaos ; aspire doucement vers le centre et englue (lenteur forte), use toutes
 *       les 10 ticks, pendant {@link #QUICK_TICKS} ticks.</li>
 *   <li>{@link #SPIKE} : pic d'os des obelisques de Pharaos ; le sol se fissure pendant {@link #SPIKE_DELAY} ticks puis le pic
 *       jaillit : degats et projection en l'air a qui est dessus.</li>
 *   <li>{@link #SUNRAY} : rayon du jugement de Pharaos ; cercle annonce pendant {@link #SUN_DELAY} ticks puis colonne de lumiere
 *       d'ame : gros degats et faiblesse dans le cercle.</li>
 *   <li>{@link #SANDSTORM} : tempete de sable du Vautros ; aspire et fait tourner vers le centre, use et aveugle toutes
 *       les 10 ticks, pendant {@link #STORM_TICKS} ticks.</li>
 * </ul>
 */
public class BoneHazardEntity extends Entity {
    public static final int HOWL = 0, ARROW_RAIN = 1, VENOM_POOL = 2, SANDSTORM = 3;
    public static final int STORM_TICKS = 80, STORM_GROW = 8;
    public static final int CURSE = 4, CURSE_TICKS = 90, RITUAL = 5, RITUAL_TICKS = 44, RITUAL_FLARE = 24;
    public static final int POOL_TICKS = 110, POOL_PULSE = 10;
    public static final int QUICKSAND = 6, QUICK_TICKS = 120, SPIKE = 7, SPIKE_DELAY = 14, SPIKE_TICKS = 34, SUNRAY = 8, SUN_DELAY = 26, SUN_TICKS = 42;
    public static final int HOWL_TICKS = 16;
    public static final int RAIN_DELAY = 20, RAIN_FALL = 5, RAIN_HIT = RAIN_DELAY + RAIN_FALL;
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
        else if (kind() == ARROW_RAIN && tickCount == RAIN_HIT) rain(level);
        else if (kind() == VENOM_POOL && tickCount % POOL_PULSE == 5 && tickCount < life() - 10) venom(level);
        else if (kind() == SANDSTORM && tickCount > STORM_GROW / 2 && tickCount < life() - 8) storm(level);
        else if (kind() == CURSE && tickCount % 10 == 4 && tickCount < life() - 10) curse(level);
        else if (kind() == QUICKSAND && tickCount > 4 && tickCount < life() - 8) quicksand(level);
        else if (kind() == SPIKE && tickCount == SPIKE_DELAY) spike(level);
        else if (kind() == SUNRAY && tickCount == SUN_DELAY) sunray(level);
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

    private void rain(ServerLevel level) {
        float r = radius();
        level.playSound(null, getX(), getY(), getZ(), DesertFamilyRegistry.SND_ARCHER_RAIN.get(), net.minecraft.sounds.SoundSource.HOSTILE, 1.4F,
                0.9F + random.nextFloat() * 0.2F);
        level.sendParticles(DesertFamilyRegistry.SAND_PUFF.get(), getX(), getY() + 0.1, getZ(), 24, r * 0.5, 0.05, r * 0.5, 0.04);
        level.sendParticles(DesertFamilyRegistry.BONE_CHIP.get(), getX(), getY() + 0.1, getZ(), 10, r * 0.5, 0.05, r * 0.5, 0.06);
        for (LivingEntity e : victims(level, r, 2.5)) {
            hurt(e, damageMult);
            e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 40, 1), this);
        }
    }

    /** Tempete : aspire vers le centre a chaque tick ; toutes les 10 ticks, use et aveugle. */
    private void storm(ServerLevel level) {
        float r = radius();
        boolean pulse = tickCount % 10 == 0;
        if (tickCount % 20 == 5)
            level.playSound(null, getX(), getY(), getZ(), DesertFamilyRegistry.SND_VULT_STORM.get(), net.minecraft.sounds.SoundSource.HOSTILE, 0.6F, 1.1F);
        for (LivingEntity e : victims(level, r, 4.0)) {
            Vec3 in = position().subtract(e.position()).multiply(1, 0, 1);
            double d = in.length();
            if (d > 0.3) {
                Vec3 tangent = new Vec3(-in.z, 0, in.x).normalize().scale(0.035);
                Vec3 pull = in.normalize().scale(0.05 + 0.03 * (1 - d / r));
                e.push(pull.x + tangent.x, e.getY() < getY() + 1.2 ? 0.012 : 0.0, pull.z + tangent.z);
                e.needsSync = true;
            }
            if (pulse) {
                hurt(e, damageMult);
                e.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 30, 0), this);
            }
        }
    }

    /** Sables mouvants : aspire doucement, englue ; toutes les 10 ticks, use. */
    private void quicksand(ServerLevel level) {
        float r = radius();
        boolean pulse = tickCount % 10 == 0;
        if (tickCount % 30 == 6)
            level.playSound(null, getX(), getY(), getZ(), DesertFamilyRegistry.SND_PHA_SANDS.get(), net.minecraft.sounds.SoundSource.HOSTILE, 0.5F, 0.8F);
        for (LivingEntity e : victims(level, r, 2.0)) {
            Vec3 in = position().subtract(e.position()).multiply(1, 0, 1);
            if (in.length() > 0.3) {
                Vec3 pull = in.normalize().scale(0.03);
                e.push(pull.x, 0, pull.z);
                e.needsSync = true;
            }
            e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 15, 3), this);
            if (pulse) hurt(e, damageMult);
        }
    }

    /** Le pic d'os jaillit : degats et projection en l'air. */
    private void spike(ServerLevel level) {
        level.playSound(null, getX(), getY(), getZ(), DesertFamilyRegistry.SND_PHA_SPIKES.get(), net.minecraft.sounds.SoundSource.HOSTILE, 0.9F,
                0.85F + random.nextFloat() * 0.3F);
        level.sendParticles(DesertFamilyRegistry.SAND_PUFF.get(), getX(), getY() + 0.1, getZ(), 8, 0.4, 0.05, 0.4, 0.05);
        level.sendParticles(DesertFamilyRegistry.BONE_CHIP.get(), getX(), getY() + 0.3, getZ(), 6, 0.2, 0.3, 0.2, 0.12);
        for (LivingEntity e : victims(level, radius(), 2.5)) {
            hurt(e, damageMult);
            if (com.mmorpg.combat.CrowdControl.allow(e)) {
                e.push(0, 0.75, 0);
                e.needsSync = true;
            }
        }
    }

    /** Le rayon du soleil d'ame s'abat. */
    private void sunray(ServerLevel level) {
        level.playSound(null, getX(), getY(), getZ(), DesertFamilyRegistry.SND_PHA_RAY.get(), net.minecraft.sounds.SoundSource.HOSTILE, 1.3F,
                0.9F + random.nextFloat() * 0.2F);
        level.sendParticles(DesertFamilyRegistry.SOUL_WISP.get(), getX(), getY() + 0.2, getZ(), 30, radius() * 0.4, 0.2, radius() * 0.4, 0.08);
        level.sendParticles(DesertFamilyRegistry.SAND_PUFF.get(), getX(), getY() + 0.1, getZ(), 12, radius() * 0.5, 0.05, radius() * 0.5, 0.05);
        for (LivingEntity e : victims(level, radius(), 4.0)) {
            hurt(e, damageMult);
            e.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 80, 0), this);
        }
    }

    private void curse(ServerLevel level) {
        for (LivingEntity e : victims(level, radius(), 1.8)) {
            hurt(e, damageMult);
            e.addEffect(new MobEffectInstance(MobEffects.WITHER, 40, 0), this);
            e.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 60, 0), this);
        }
    }

    private void venom(ServerLevel level) {
        for (LivingEntity e : victims(level, radius(), 1.2)) {
            hurt(e, damageMult);
            e.addEffect(new MobEffectInstance(MobEffects.POISON, 50, 0), this);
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
