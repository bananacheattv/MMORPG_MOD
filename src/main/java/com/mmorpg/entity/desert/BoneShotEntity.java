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
    /** Glob de venin du Scorpios : tir en cloche, eclate en flaque toxique ({@link BoneHazardEntity#VENOM_POOL}). */
    public static final int VENOM = 3;
    public static final double VENOM_GRAVITY = 0.04;
    /** Plume d'os du Vautros : rapide, legere chute. */
    public static final int FEATHER = 4;
    /** Bandelette de l'Embaumos : sans gravite, entrave la cible touchee. */
    public static final int BANDAGE = 5;
    /** Vase canope de l'Embaumos : en cloche, eclate en nuage maudit ({@link BoneHazardEntity#CURSE}). */
    public static final int JAR = 6;
    /** Crane d'ame de Pharaos : vole droit en traquant mollement sa cible, eclate en petite explosion d'ame. */
    public static final int SKULL = 7;
    public static final double SKULL_SPEED = 0.42, SKULL_RADIUS = 1.8;
    private static final double[] GRAVITY = {0.012, 0.0, 0.0, VENOM_GRAVITY, 0.008, 0.0, VENOM_GRAVITY, 0.0};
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
            while (trail.size() > (kind() == SOUL_ARROW || kind() == SKULL ? 8 : 5)) trail.removeLast();
            DesertFamilyFx.shotTick(this);
            return;
        }
        if (kind() == SKULL) {
            if (life > 6 && getOwner() instanceof net.minecraft.world.entity.Mob m && m.getTarget() != null && m.getTarget().isAlive()) {
                Vec3 to = m.getTarget().position().add(0, m.getTarget().getBbHeight() * 0.5, 0).subtract(position());
                Vec3 v = getDeltaMovement().normalize().lerp(to.normalize(), 0.06).normalize().scale(SKULL_SPEED);
                setDeltaMovement(v);
                needsSync = true;
            }
            if (life >= 90) {
                burst((ServerLevel) this.level(), position());
                this.discard();
                return;
            }
        }
        if (++life > (kind() == VOLLEY ? 14 : kind() == SKULL ? 91 : 70)) this.discard();
    }

    @Override
    protected boolean canHitEntity(Entity target) {
        return kind() != VOLLEY && super.canHitEntity(target) && !(target instanceof BoneShotEntity) && !pierced.contains(target.getId())
                && BoneCreature.canHurt(getOwner(), target);
    }

    @Override
    protected void onHitEntity(EntityHitResult result) {
        if (!(this.level() instanceof ServerLevel level) || !(result.getEntity() instanceof LivingEntity target)) return;
        if (kind() == SKULL) return;                               // l'explosion (onHit) inflige les degats
        if (getOwner() instanceof LivingEntity owner) RpgCombat.mobHit(owner, target, damageMult);
        else target.hurt(this.damageSources().magic(), 3.0F);
        Vec3 c = result.getLocation();
        if (kind() == VENOM) target.addEffect(new MobEffectInstance(MobEffects.POISON, 60, 0), this);
        if (kind() == BANDAGE) {                                   // entrave : presque immobile
            target.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 45, 5), this);
            target.setDeltaMovement(target.getDeltaMovement().multiply(0.1, 1.0, 0.1));
            target.needsSync = true;
            level.playSound(null, target.getX(), target.getY(), target.getZ(), DesertFamilyRegistry.SND_EMB_BIND.get(), SoundSource.HOSTILE, 1.2F, 1.0F);
            level.sendParticles(DesertFamilyRegistry.SOUL_WISP.get(), target.getX(), target.getY() + target.getBbHeight() * 0.5, target.getZ(), 8, 0.3, 0.5, 0.3, 0.02);
        }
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
        if (kind() == SKULL) {
            burst(level, c);
            this.discard();
            return;
        }
        if (kind() == JAR) {
            shatter(level, result);
            this.discard();
            return;
        }
        if (kind() == VENOM) {
            splash(level, result);
            this.discard();
            return;
        }
        level.playSound(null, c.x, c.y, c.z, (kind() == FEATHER ? DesertFamilyRegistry.SND_VULT_IMPACT : DesertFamilyRegistry.SND_ARCHER_IMPACT).get(),
                SoundSource.HOSTILE, kind() == SOUL_ARROW ? 1.2F : 0.8F,
                0.9F + random.nextFloat() * 0.3F);
        level.sendParticles(DesertFamilyRegistry.BONE_CHIP.get(), c.x, c.y + 0.05, c.z, kind() == SOUL_ARROW ? 6 : 3, 0.05, 0.05, 0.05, 0.08);
        if (result instanceof BlockHitResult)
            level.sendParticles(DesertFamilyRegistry.SAND_PUFF.get(), c.x, c.y + 0.05, c.z, 4, 0.1, 0.02, 0.1, 0.02);
        level.sendParticles(DesertFamilyRegistry.SOUL_WISP.get(), c.x, c.y + 0.05, c.z, kind() == SOUL_ARROW ? 12 : 2, 0.1, 0.1, 0.1, 0.05);
        this.discard();
    }

    /** Le vase canope se brise : eclats, poussiere maudite et nuage au sol sous le point d'impact. */
    private void shatter(ServerLevel level, HitResult result) {
        Vec3 c = result.getLocation();
        level.playSound(null, c.x, c.y, c.z, DesertFamilyRegistry.SND_EMB_SHATTER.get(), SoundSource.HOSTILE, 1.2F, 0.9F + random.nextFloat() * 0.2F);
        level.sendParticles(DesertFamilyRegistry.BONE_CHIP.get(), c.x, c.y + 0.2, c.z, 10, 0.1, 0.1, 0.1, 0.15);
        level.sendParticles(DesertFamilyRegistry.CURSE_DUST.get(), c.x, c.y + 0.3, c.z, 20, 0.4, 0.2, 0.4, 0.06);
        net.minecraft.world.phys.BlockHitResult down = level.clip(new net.minecraft.world.level.ClipContext(c.add(0, 0.5, 0), c.add(0, -5.0, 0),
                net.minecraft.world.level.ClipContext.Block.COLLIDER, net.minecraft.world.level.ClipContext.Fluid.NONE, this));
        double y = down.getType() == HitResult.Type.BLOCK ? down.getLocation().y : c.y;
        BoneHazardEntity h = new BoneHazardEntity(DesertFamilyRegistry.BONE_HAZARD.get(), level);
        h.setup(getOwner() instanceof LivingEntity o ? o : null, BoneHazardEntity.CURSE, 2.6F, BoneHazardEntity.CURSE_TICKS, 0.2);
        h.setPos(c.x, y + 0.02, c.z);
        level.addFreshEntity(h);
    }

    /** Le glob eclate : gerbe de gouttes et flaque de venin posee sur le sol sous le point d'impact. */
    private void splash(ServerLevel level, HitResult result) {
        Vec3 c = result.getLocation();
        level.playSound(null, c.x, c.y, c.z, DesertFamilyRegistry.SND_SCORP_POOL.get(), SoundSource.HOSTILE, 1.2F, 0.9F + random.nextFloat() * 0.2F);
        level.sendParticles(DesertFamilyRegistry.VENOM_DROP.get(), c.x, c.y + 0.1, c.z, 16, 0.15, 0.05, 0.15, 0.18);
        net.minecraft.world.phys.BlockHitResult down = level.clip(new net.minecraft.world.level.ClipContext(c.add(0, 0.5, 0), c.add(0, -5.0, 0),
                net.minecraft.world.level.ClipContext.Block.COLLIDER, net.minecraft.world.level.ClipContext.Fluid.NONE, this));
        double y = down.getType() == HitResult.Type.BLOCK ? down.getLocation().y : c.y;
        BoneHazardEntity h = new BoneHazardEntity(DesertFamilyRegistry.BONE_HAZARD.get(), level);
        h.setup(getOwner() instanceof LivingEntity o ? o : null, BoneHazardEntity.VENOM_POOL, 1.9F, BoneHazardEntity.POOL_TICKS, 0.25);
        h.setPos(c.x, y + 0.02, c.z);
        level.addFreshEntity(h);
    }

    /** Le crane eclate : degats d'ame et lenteur dans un petit rayon, gerbe de flammeches et d'eclats. */
    private void burst(ServerLevel level, Vec3 c) {
        level.playSound(null, c.x, c.y, c.z, DesertFamilyRegistry.SND_PHA_BURST.get(), SoundSource.HOSTILE, 1.4F, 0.9F + random.nextFloat() * 0.2F);
        level.sendParticles(DesertFamilyRegistry.SOUL_WISP.get(), c.x, c.y, c.z, 24, 0.3, 0.3, 0.3, 0.12);
        level.sendParticles(DesertFamilyRegistry.BONE_CHIP.get(), c.x, c.y, c.z, 8, 0.1, 0.1, 0.1, 0.15);
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new net.minecraft.world.phys.AABB(c, c).inflate(SKULL_RADIUS),
                e -> e.distanceToSqr(c) <= SKULL_RADIUS * SKULL_RADIUS + 1 && BoneCreature.canHurt(getOwner(), e))) {
            if (getOwner() instanceof LivingEntity owner) RpgCombat.mobHit(owner, e, damageMult);
            else e.hurt(this.damageSources().magic(), 4.0F);
            e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 40, 1), this);
        }
    }
}
