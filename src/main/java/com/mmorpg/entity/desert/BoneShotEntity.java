package com.mmorpg.entity.desert;

import com.mmorpg.combat.RpgCombat;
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
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.HashSet;
import java.util.Set;

/** Projectile de la famille des squelettes du desert ; son genre ({@link #kind()}) choisit l'aspect, la gravite et l'effet. */
public class BoneShotEntity extends ThrowableProjectile {
    /** Fleche d'os du Sablarcos : rapide, legere courbe. */
    public static final int ARROW = 0;
    /** Fleche d'ame percante : sans gravite, traverse tout ce qu'elle touche (une fois chacun), repousse. */
    public static final int SOUL_ARROW = 1;
    /** Fleche de volee qui monte au ciel (visuelle, disparait en hauteur). */
    public static final int VOLLEY = 2;
    private static final double[] GRAVITY = {0.012, 0.0, 0.0};
    private static final EntityDataAccessor<Integer> KIND = SynchedEntityData.defineId(BoneShotEntity.class, EntityDataSerializers.INT);
    private double damageMult = 0.5;
    private int life;
    private final Set<Integer> pierced = new HashSet<>();
    /** Positions precedentes (client) pour la trainee. */
    public final Deque<Vec3> trail = new ArrayDeque<>();

    public BoneShotEntity(EntityType<? extends BoneShotEntity> type, Level level) {
        super(type, level);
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
        builder.define(KIND, ARROW);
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
            while (trail.size() > (kind() == SOUL_ARROW ? 8 : 5)) trail.removeLast();
            DesertFamilyFx.shotTick(this);
            return;
        }
        if (++life > (kind() == VOLLEY ? 14 : 70)) this.discard();
    }

    @Override
    protected boolean canHitEntity(Entity target) {
        return kind() != VOLLEY && super.canHitEntity(target) && !(target instanceof BoneShotEntity) && !pierced.contains(target.getId())
                && BoneCreature.canHurt(getOwner(), target);
    }

    @Override
    protected void onHitEntity(EntityHitResult result) {
        if (!(this.level() instanceof ServerLevel level) || !(result.getEntity() instanceof LivingEntity target)) return;
        if (getOwner() instanceof LivingEntity owner) RpgCombat.mobHit(owner, target, damageMult);
        else target.hurt(this.damageSources().magic(), 3.0F);
        Vec3 c = result.getLocation();
        if (kind() == SOUL_ARROW) {
            pierced.add(target.getId());
            Vec3 v = getDeltaMovement().normalize().scale(0.8);
            target.push(v.x, 0.2, v.z);
            target.needsSync = true;
            target.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 40, 1), this);
            level.playSound(null, c.x, c.y, c.z, DesertFamilyRegistry.SND_ARCHER_IMPACT.get(), SoundSource.HOSTILE, 1.0F, 0.6F);
            level.sendParticles(DesertFamilyRegistry.SOUL_WISP.get(), c.x, c.y, c.z, 10, 0.2, 0.2, 0.2, 0.06);
        }
    }

    @Override
    protected void onHit(HitResult result) {
        if (kind() == SOUL_ARROW && result.getType() == HitResult.Type.ENTITY) {   // perce : continue sa course
            onHitEntity((EntityHitResult) result);
            return;
        }
        super.onHit(result);
        if (!(this.level() instanceof ServerLevel level)) return;
        Vec3 c = result.getLocation();
        level.playSound(null, c.x, c.y, c.z, DesertFamilyRegistry.SND_ARCHER_IMPACT.get(), SoundSource.HOSTILE, kind() == SOUL_ARROW ? 1.2F : 0.8F,
                0.9F + random.nextFloat() * 0.3F);
        level.sendParticles(DesertFamilyRegistry.BONE_CHIP.get(), c.x, c.y + 0.05, c.z, kind() == SOUL_ARROW ? 6 : 3, 0.05, 0.05, 0.05, 0.08);
        if (result instanceof BlockHitResult)
            level.sendParticles(DesertFamilyRegistry.SAND_PUFF.get(), c.x, c.y + 0.05, c.z, 4, 0.1, 0.02, 0.1, 0.02);
        level.sendParticles(DesertFamilyRegistry.SOUL_WISP.get(), c.x, c.y + 0.05, c.z, kind() == SOUL_ARROW ? 12 : 2, 0.1, 0.1, 0.1, 0.05);
        this.discard();
    }
}
