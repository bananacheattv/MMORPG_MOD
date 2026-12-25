package com.mmorpg.entity.acide;

import com.mmorpg.combat.RpgCombat;
import com.mmorpg.entity.pallastre.PallastreRegistry;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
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

import java.util.ArrayDeque;
import java.util.Deque;

/** Projectile de la famille du Pallastre ; son genre ({@link #kind()}) choisit l'aspect, la gravite et l'effet. */
public class AcidShotEntity extends ThrowableProjectile {
    /** Graine epineuse de la Veneflore : legere courbe, empoisonne. */
    public static final int SEED = 0;
    /** Ecaille de l'Ailestre : sans gravite, legerement chercheuse pendant 1 s. */
    public static final int SCALE = 1;
    private static final double[] GRAVITY = {0.02, 0.0};
    private static final EntityDataAccessor<Integer> KIND = SynchedEntityData.defineId(AcidShotEntity.class, EntityDataSerializers.INT);
    private double damageMult = 0.5;
    private int life;
    private @org.jspecify.annotations.Nullable LivingEntity homing;
    /** Positions precedentes (client) pour la trainee. */
    public final Deque<Vec3> trail = new ArrayDeque<>();

    public AcidShotEntity(EntityType<? extends AcidShotEntity> type, Level level) {
        super(type, level);
    }

    public void setup(LivingEntity owner, int kind, double damageMult) {
        this.setOwner(owner);
        this.entityData.set(KIND, kind);
        this.damageMult = damageMult;
    }

    /** Cible suivie (serveur) par les projectiles chercheurs. */
    public void home(@org.jspecify.annotations.Nullable LivingEntity target) {
        this.homing = target;
    }

    public int kind() {
        return this.entityData.get(KIND);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(KIND, SEED);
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
            while (trail.size() > 5) trail.removeLast();
            AcidFamilyFx.shotTick(this);
            return;
        }
        if (++life > 80) this.discard();
        LivingEntity h = homing;
        if (h != null && h.isAlive() && life < 22) {        // virage progressif vers la cible, vitesse constante
            Vec3 v = getDeltaMovement();
            double speed = v.length();
            Vec3 want = h.position().add(0, h.getBbHeight() * 0.5, 0).subtract(position()).normalize().scale(speed);
            setDeltaMovement(v.add(want.subtract(v).scale(0.12)).normalize().scale(speed));
        }
    }

    @Override
    protected boolean canHitEntity(Entity target) {
        return super.canHitEntity(target) && !(target instanceof AcidShotEntity) && AcidCreature.canHurt(getOwner(), target);
    }

    @Override
    protected void onHitEntity(EntityHitResult result) {
        if (!(this.level() instanceof ServerLevel) || !(result.getEntity() instanceof LivingEntity target)) return;
        if (getOwner() instanceof LivingEntity owner) RpgCombat.mobHit(owner, target, damageMult);
        else target.hurt(this.damageSources().magic(), 3.0F);
        if (kind() == SCALE) target.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 30, 0), this);
        target.addEffect(new MobEffectInstance(MobEffects.POISON, 30, 0), this);
    }

    @Override
    protected void onHit(HitResult result) {
        super.onHit(result);
        if (!(this.level() instanceof ServerLevel level)) return;
        Vec3 c = result.getLocation();
        boolean scale = kind() == SCALE;
        level.playSound(null, c.x, c.y, c.z, scale ? AcidFamilyRegistry.SND_AILE_IMPACT.get() : AcidFamilyRegistry.SND_FLORE_IMPACT.get(),
                SoundSource.HOSTILE, 0.7F, 0.9F + random.nextFloat() * 0.3F);
        for (int i = 0; i < 6; i++) {
            double a = random.nextDouble() * Math.PI * 2, s = 0.08 * (0.4 + random.nextDouble());
            level.sendParticles(PallastreRegistry.ACID_DROP.get(), c.x, c.y + 0.1, c.z, 0, Math.cos(a) * s, 0.2 * (0.5 + random.nextDouble()), Math.sin(a) * s, 1.0);
        }
        level.sendParticles(scale ? AcidFamilyRegistry.SCALE_DUST.get() : AcidFamilyRegistry.SPORE.get(), c.x, c.y + 0.15, c.z, scale ? 8 : 4, 0.15, 0.1, 0.15, 0.03);
        this.discard();
    }
}
