package com.mmorpg.entity.gobelin;

import com.mmorpg.combat.RpgCombat;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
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

/** Projectile des gobelins ; son genre ({@link #kind()}) choisit l'aspect, la gravite et l'effet a l'impact. */
public class GoblinShotEntity extends ThrowableProjectile {
    /** Dague empoisonnee du surineur : tournoie, legere courbe, empoisonne. */
    public static final int DAGGER = 0;
    /** Fleche de l'archer : tres rapide, presque droite. */
    public static final int ARROW = 1;
    /** Fleche de la pluie : tombe du ciel. */
    public static final int RAIN = 2;
    /** Fleche entravante : cloue la cible au sol (lenteur extreme). */
    public static final int SNARE = 3;
    /** Fleche tiree vers le ciel (pluie) : purement visuelle, ne touche rien. */
    public static final int FLARE = 4;
    /** Orbe electrique du chaman : lent, poursuit sa cible, eclate en zone. */
    public static final int ORB = 5;
    private static final double[] GRAVITY = {0.012, 0.006, 0.03, 0.008, 0.0, 0.0};
    private @Nullable LivingEntity homing;
    private static final EntityDataAccessor<Integer> KIND = SynchedEntityData.defineId(GoblinShotEntity.class, EntityDataSerializers.INT);
    private double damageMult = 0.5;
    private int life;
    /** Positions precedentes (client) pour la trainee. */
    public final Deque<Vec3> trail = new ArrayDeque<>();

    public GoblinShotEntity(EntityType<? extends GoblinShotEntity> type, Level level) {
        super(type, level);
    }

    public static double gravityOf(int kind) {
        return GRAVITY[Math.min(kind, GRAVITY.length - 1)];
    }

    public boolean isArrow() {
        return kind() >= ARROW && kind() <= FLARE;
    }

    /** Cible poursuivie (orbe). */
    public void homing(@Nullable LivingEntity target) {
        this.homing = target;
    }

    public void setup(LivingEntity owner, int kind, double damageMult) {
        this.setOwner(owner);
        this.entityData.set(KIND, kind);
        this.damageMult = damageMult;
    }

    public int kind() {
        return this.entityData.get(KIND);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(KIND, DAGGER);
    }

    @Override
    protected double getDefaultGravity() {
        return GRAVITY[Math.min(kind(), GRAVITY.length - 1)];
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
            while (trail.size() > 6) trail.removeLast();
            GoblinFx.shotTick(this);
            return;
        }
        if (kind() == ORB) {
            if (homing != null && homing.isAlive()) {               // virage progressif vers la cible
                Vec3 v = getDeltaMovement();
                double speed = Math.max(0.45, v.length());
                Vec3 want = homing.position().add(0, homing.getBbHeight() * 0.55, 0).subtract(position()).normalize().scale(speed);
                setDeltaMovement(v.scale(0.86).add(want.scale(0.14)).normalize().scale(speed));
            }
            if (life > 90) {
                burst((ServerLevel) this.level(), position());
                this.discard();
                return;
            }
        }
        if (++life > (kind() == FLARE ? 14 : 80) && kind() != ORB) this.discard();
    }

    @Override
    protected boolean canHitEntity(Entity target) {
        return kind() != FLARE && super.canHitEntity(target) && !(target instanceof GoblinShotEntity) && GoblinCreature.canHurt(getOwner(), target);
    }

    @Override
    protected void onHitEntity(EntityHitResult result) {
        if (kind() == ORB || !(this.level() instanceof ServerLevel) || !(result.getEntity() instanceof LivingEntity target)) return;
        if (getOwner() instanceof LivingEntity owner) RpgCombat.mobHit(owner, target, damageMult);
        else target.hurt(this.damageSources().magic(), 3.0F);
        if (kind() == DAGGER) target.addEffect(new MobEffectInstance(MobEffects.POISON, 50, 0), this);
        if (kind() == SNARE) {
            target.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 45, 5), this);
            target.setDeltaMovement(0, Math.min(0, target.getDeltaMovement().y), 0);
            target.needsSync = true;
            ServerLevel level = (ServerLevel) this.level();
            level.addFreshEntity(com.mmorpg.entity.SkillFxEntity.create(level, com.mmorpg.entity.FxKind.RING, target.position().add(0, 0.08, 0), 1.3,
                    GobelinArcherEntity.CRYSTAL, 45));
            level.addFreshEntity(com.mmorpg.entity.SkillFxEntity.create(level, com.mmorpg.entity.FxKind.MARK, target.position().add(0, target.getBbHeight() + 0.4, 0),
                    0.6, GobelinArcherEntity.CRYSTAL, 40));
            SoundEvent snd = GoblinRegistry.SND_ARC_SNARE.get();
            level.playSound(null, target.getX(), target.getY(), target.getZ(), snd, SoundSource.HOSTILE, 1.1F, 1.0F);
            GoblinCreature.logSound(snd, 1.1F, 1.0F);
        }
    }

    @Override
    protected void onHit(HitResult result) {
        if (kind() == FLARE) return;
        super.onHit(result);
        if (!(this.level() instanceof ServerLevel level)) return;
        if (kind() == ORB) {
            burst(level, result.getLocation());
            this.discard();
            return;
        }
        Vec3 c = result.getLocation();
        SoundEvent snd = isArrow() ? GoblinRegistry.SND_ARC_IMPACT.get() : GoblinRegistry.SND_SUR_IMPACT.get();
        float pitch = 0.9F + random.nextFloat() * 0.3F;
        if (kind() != RAIN || random.nextInt(3) == 0) {
            level.playSound(null, c.x, c.y, c.z, snd, SoundSource.HOSTILE, kind() == RAIN ? 0.5F : 0.8F, pitch);
            GoblinCreature.logSound(snd, kind() == RAIN ? 0.5F : 0.8F, pitch);
        }
        if (kind() == DAGGER) {
            level.sendParticles(GoblinRegistry.SHADOW.get(), c.x, c.y + 0.1, c.z, 6, 0.1, 0.1, 0.1, 0.03);
            level.sendParticles(net.minecraft.core.particles.ParticleTypes.CRIT, c.x, c.y + 0.1, c.z, 4, 0.05, 0.05, 0.05, 0.2);
        } else {
            level.sendParticles(GoblinRegistry.SPARK.get(), c.x, c.y + 0.1, c.z, kind() == RAIN ? 3 : 8, 0.1, 0.1, 0.1, 0.06);
            if (kind() == RAIN) level.sendParticles(GoblinRegistry.DEBRIS.get(), c.x, c.y + 0.1, c.z, 2, 0.1, 0.02, 0.1, 0.12);
        }
        this.discard();
    }

    /** Eclatement de l'orbe : petite zone electrique. */
    private void burst(ServerLevel level, Vec3 c) {
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new net.minecraft.world.phys.AABB(c, c).inflate(1.7),
                e -> e.distanceToSqr(c) <= 1.7 * 1.7 + 1.0 && GoblinCreature.canHurt(getOwner(), e))) {
            if (getOwner() instanceof LivingEntity owner) RpgCombat.mobHit(owner, e, damageMult);
            else e.hurt(this.damageSources().magic(), 3.0F);
        }
        level.addFreshEntity(com.mmorpg.entity.SkillFxEntity.create(level, com.mmorpg.entity.FxKind.BURST, c, 1.3, GobelinChamanEntity.ELEC, 10));
        level.sendParticles(GoblinRegistry.ZAP.get(), c.x, c.y, c.z, 12, 0.3, 0.3, 0.3, 0.12);
        SoundEvent snd = GoblinRegistry.SND_CHA_BURST.get();
        float pitch = 0.9F + random.nextFloat() * 0.2F;
        level.playSound(null, c.x, c.y, c.z, snd, SoundSource.HOSTILE, 1.0F, pitch);
        GoblinCreature.logSound(snd, 1.0F, pitch);
    }

    /** Lance un projectile depuis o vers 'aim' (vitesse speed, ecart angulaire 'spread' en degres autour de Y). */
    public static GoblinShotEntity fire(ServerLevel level, LivingEntity owner, int kind, double mult, Vec3 o, Vec3 aim, double speed, float spread) {
        GoblinShotEntity s = new GoblinShotEntity(GoblinRegistry.SHOT.get(), level);
        s.setup(owner, kind, mult);
        s.setPos(o.x, o.y, o.z);
        Vec3 v = aim.subtract(o).normalize().yRot(spread * net.minecraft.util.Mth.DEG_TO_RAD).scale(speed);
        s.setDeltaMovement(v.x, v.y + 0.03, v.z);
        level.addFreshEntity(s);
        return s;
    }

    public @Nullable LivingEntity shooter() {
        return getOwner() instanceof LivingEntity l ? l : null;
    }
}
