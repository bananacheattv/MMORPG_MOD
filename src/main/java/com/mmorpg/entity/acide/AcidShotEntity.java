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
    /** Dard du Bourdastre : rapide et presque tendu. */
    public static final int STINGER = 2;
    /** Goutte de miel acide du Bourdastre : tombe, laisse une flaque collante a l'impact. */
    public static final int HONEY = 3;
    /** Glaviot d'acide du Scolastre : tir en cloche, eclabousse a l'impact (petite zone). */
    public static final int SPIT = 4;
    private static final double[] GRAVITY = {0.02, 0.0, 0.008, 0.05, 0.04};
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
        return damageMult > 0 && super.canHitEntity(target) && !(target instanceof AcidShotEntity) && AcidCreature.canHurt(getOwner(), target);
    }

    @Override
    protected void onHitEntity(EntityHitResult result) {
        if (!(this.level() instanceof ServerLevel) || !(result.getEntity() instanceof LivingEntity target)) return;
        if (getOwner() instanceof LivingEntity owner) RpgCombat.mobHit(owner, target, damageMult);
        else target.hurt(this.damageSources().magic(), 3.0F);
        if (kind() == SCALE) target.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 30, 0), this);
        if (kind() == HONEY) target.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 60, 2), this);
        target.addEffect(new MobEffectInstance(MobEffects.POISON, kind() == STINGER ? 50 : 30, 0), this);
    }

    @Override
    protected void onHit(HitResult result) {
        super.onHit(result);
        if (!(this.level() instanceof ServerLevel level)) return;
        Vec3 c = result.getLocation();
        int kind = kind();
        boolean scale = kind == SCALE;
        var snd = switch (kind) {
            case SCALE -> AcidFamilyRegistry.SND_AILE_IMPACT.get();
            case STINGER -> AcidFamilyRegistry.SND_BEE_IMPACT.get();
            case HONEY -> AcidFamilyRegistry.SND_BEE_HONEY.get();
            case SPIT -> AcidFamilyRegistry.SND_SCOLO_SPLASH.get();
            default -> AcidFamilyRegistry.SND_FLORE_IMPACT.get();
        };
        level.playSound(null, c.x, c.y, c.z, snd, SoundSource.HOSTILE, kind == HONEY ? 1.3F : 0.7F, 0.9F + random.nextFloat() * 0.3F);
        if (kind == HONEY) {
            net.minecraft.world.phys.BlockHitResult down = level.clip(new net.minecraft.world.level.ClipContext(c.add(0, 0.3, 0), c.add(0, -4.5, 0),
                    net.minecraft.world.level.ClipContext.Block.COLLIDER, net.minecraft.world.level.ClipContext.Fluid.NONE, this));
            if (down.getType() == HitResult.Type.BLOCK) {
                AcidHazardEntity h = new AcidHazardEntity(AcidFamilyRegistry.ACID_HAZARD.get(), level);
                h.setup(getOwner() instanceof LivingEntity o ? o : null, AcidHazardEntity.HONEY, 2.3F, 150, 0.2);
                h.setPos(c.x, down.getLocation().y + 0.02, c.z);
                level.addFreshEntity(h);
            }
            level.sendParticles(PallastreRegistry.ACID_SPLASH.get(), c.x, c.y + 0.1, c.z, 2, 0.2, 0.05, 0.2, 0);
        } else if (kind == SPIT && damageMult > 0) {                // eclaboussure : touche aussi ce qui est juste a cote
            Entity direct = result instanceof EntityHitResult eh ? eh.getEntity() : null;
            for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new net.minecraft.world.phys.AABB(c, c).inflate(1.1),
                    e -> e != direct && AcidCreature.canHurt(getOwner(), e))) {
                if (getOwner() instanceof LivingEntity owner) RpgCombat.mobHit(owner, e, damageMult * 0.6);
                e.addEffect(new MobEffectInstance(MobEffects.POISON, 40, 0), this);
            }
            level.sendParticles(PallastreRegistry.ACID_SPLASH.get(), c.x, c.y + 0.1, c.z, 1, 0.1, 0.05, 0.1, 0);
        }
        for (int i = 0; i < 6; i++) {
            double a = random.nextDouble() * Math.PI * 2, s = 0.08 * (0.4 + random.nextDouble());
            level.sendParticles(PallastreRegistry.ACID_DROP.get(), c.x, c.y + 0.1, c.z, 0, Math.cos(a) * s, 0.2 * (0.5 + random.nextDouble()), Math.sin(a) * s, 1.0);
        }
        level.sendParticles(scale ? AcidFamilyRegistry.SCALE_DUST.get() : AcidFamilyRegistry.SPORE.get(), c.x, c.y + 0.15, c.z, scale ? 8 : 4, 0.15, 0.1, 0.15, 0.03);
        this.discard();
    }
}
