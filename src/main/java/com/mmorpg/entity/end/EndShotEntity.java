package com.mmorpg.entity.end;

import com.mmorpg.combat.RpgCombat;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.projectile.ThrowableProjectile;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayDeque;
import java.util.Deque;

/** Projectile de la famille de l'End ; son genre ({@link #kind()}) choisit l'aspect, la gravite et l'effet. */
public class EndShotEntity extends ThrowableProjectile {
    /** Boule du neant du Dracith : lente, legere chute, eclate (degats de zone) et laisse une nappe de neant ({@link EndHazardEntity#VOID_POOL}). */
    public static final int ORB = 0;
    /** Orbe de neant du Necrith : sans gravite, tete chercheuse qui tourne mal (on l'esquive de cote), petit eclat a l'impact. */
    public static final int SEEKER = 1;
    /** Rocher du Golith : lance en cloche, tournoie, se fracasse a l'impact (degats de zone, eclats). */
    public static final int BOULDER = 2;
    public static final double BOULDER_GRAVITY = 0.05;
    /** Javelot du Javelith : rapide et tendu, oriente selon sa course ; petit eclat de neant a l'impact. */
    public static final int JAVELIN = 3;
    /** Eclat de cristal (eventail du Javelith) : rapide, courte portee, se brise. */
    public static final int SHARD = 4;
    /** Javelot-balise du Javelith : lobe, se plante dans le sol ({@link EndHazardEntity#BEACON}). */
    public static final int BEACON = 5;
    public static final double JAVELIN_GRAVITY = 0.012, BEACON_GRAVITY = 0.05;
    private static final double[] GRAVITY = {0.006, 0.0, BOULDER_GRAVITY, JAVELIN_GRAVITY, 0.0, BEACON_GRAVITY};
    private @org.jspecify.annotations.Nullable LivingEntity target;
    private static final EntityDataAccessor<Integer> KIND = SynchedEntityData.defineId(EndShotEntity.class, EntityDataSerializers.INT);
    private double damageMult = 0.5;
    private int life;
    /** Positions precedentes (client) pour la trainee. */
    public final Deque<Vec3> trail = new ArrayDeque<>();

    public EndShotEntity(EntityType<? extends EndShotEntity> type, Level level) {
        super(type, level);
    }

    public void setup(LivingEntity owner, int kind, double damageMult) {
        this.setOwner(owner);
        this.entityData.set(KIND, kind);
        this.damageMult = damageMult;
    }

    /** Cible suivie par un tir a tete chercheuse (serveur seulement). */
    public void setTarget(@org.jspecify.annotations.Nullable LivingEntity target) {
        this.target = target;
    }

    public int kind() {
        return this.entityData.get(KIND);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(KIND, ORB);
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
            while (trail.size() > 7) trail.removeLast();
            EndFamilyFx.shotTick(this);
            return;
        }
        if (kind() == SHARD && life > 13) {
            fizzle((ServerLevel) level(), position());
            this.discard();
            return;
        }
        if (kind() == SEEKER) {
            if (target != null && target.isAlive() && life > 4 && life < 70) {
                Vec3 v = getDeltaMovement();
                double sp = v.length();
                Vec3 want = target.position().add(0, target.getBbHeight() * 0.55, 0).subtract(position()).normalize().scale(sp);
                Vec3 nv = v.add(want.subtract(v).scale(0.07)).normalize().scale(Math.min(0.5, sp + 0.004));
                setDeltaMovement(nv);
            }
            if (life > 90) {
                fizzle((ServerLevel) level(), position());
                this.discard();
                return;
            }
        }
        if (++life > 100) this.discard();
    }

    @Override
    protected boolean canHitEntity(Entity target) {
        return super.canHitEntity(target) && !(target instanceof EndShotEntity) && EndCreature.canHurt(getOwner(), target);
    }

    @Override
    protected void onHitEntity(EntityHitResult result) {
        if (!(this.level() instanceof ServerLevel) || !(result.getEntity() instanceof LivingEntity target)) return;
        if (getOwner() instanceof LivingEntity owner) RpgCombat.mobHit(owner, target, damageMult);
        else target.hurt(this.damageSources().magic(), 3.0F);
    }

    @Override
    protected void onHit(HitResult result) {
        super.onHit(result);
        if (!(this.level() instanceof ServerLevel level)) return;
        if (kind() == ORB) burst(level, result);
        else if (kind() == BOULDER) shatter(level, result);
        else if (kind() == JAVELIN) pierce(level, result);
        else if (kind() == SHARD) fizzle(level, result.getLocation());
        else if (kind() == BEACON) plant(level, result);
        else fizzle(level, result.getLocation());
        this.discard();
    }

    /** Le javelot frappe : eclat de neant, eclats d'obsidienne. */
    private void pierce(ServerLevel level, HitResult result) {
        Vec3 c = result.getLocation();
        level.playSound(null, c.x, c.y, c.z, EndFamilyRegistry.SND_JAV_IMPACT.get(), SoundSource.HOSTILE, 1.2F, 0.9F + random.nextFloat() * 0.2F);
        level.sendParticles(EndFamilyRegistry.VOID_FLAME.get(), c.x, c.y, c.z, 6, 0.15, 0.15, 0.15, 0.05);
        level.sendParticles(EndFamilyRegistry.STAR_SPARK.get(), c.x, c.y, c.z, 8, 0.2, 0.2, 0.2, 0.15);
        level.sendParticles(EndFamilyRegistry.OBSIDIAN_CHIP.get(), c.x, c.y, c.z, 4, 0.1, 0.1, 0.1, 0.15);
    }

    /** La balise se plante au sol (sous l'impact) : javelot fiche dans un cercle de runes. */
    private void plant(ServerLevel level, HitResult result) {
        Vec3 c = result.getLocation();
        BlockHitResult down = level.clip(new ClipContext(c.add(0, 0.5, 0), c.add(0, -6.0, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this));
        double y = down.getType() == HitResult.Type.BLOCK ? down.getLocation().y : c.y;
        level.playSound(null, c.x, y, c.z, EndFamilyRegistry.SND_JAV_IMPACT.get(), SoundSource.HOSTILE, 1.2F, 0.8F);
        level.sendParticles(EndFamilyRegistry.END_DUST.get(), c.x, y + 0.1, c.z, 8, 0.3, 0.05, 0.3, 0.03);
        Vec3 v = getDeltaMovement();
        EndHazardEntity h = new EndHazardEntity(EndFamilyRegistry.END_HAZARD.get(), level);
        h.setup(getOwner() instanceof LivingEntity o ? o : null, EndHazardEntity.BEACON, 1.3F, EndHazardEntity.BEACON_TICKS, 0.0);
        h.setPos(c.x, y + 0.02, c.z);
        h.setYRot((float) (Math.atan2(v.z, v.x) * 180.0 / Math.PI) - 90.0F);
        h.setXRot((float) (Math.atan2(-v.y, Math.sqrt(v.x * v.x + v.z * v.z)) * 180.0 / Math.PI));
        level.addFreshEntity(h);
    }

    /** Le rocher se fracasse : degats de zone (hors cible directe, deja touchee), eclats d'obsidienne, poussiere. */
    private void shatter(ServerLevel level, HitResult result) {
        Vec3 c = result.getLocation();
        level.playSound(null, c.x, c.y, c.z, EndFamilyRegistry.SND_GOL_ROCK.get(), SoundSource.HOSTILE, 1.6F, 0.9F + random.nextFloat() * 0.2F);
        level.sendParticles(EndFamilyRegistry.END_DUST.get(), c.x, c.y + 0.3, c.z, 24, 0.8, 0.3, 0.8, 0.06);
        level.sendParticles(EndFamilyRegistry.OBSIDIAN_CHIP.get(), c.x, c.y + 0.4, c.z, 18, 0.5, 0.3, 0.5, 0.25);
        level.sendParticles(EndFamilyRegistry.STAR_SPARK.get(), c.x, c.y + 0.5, c.z, 8, 0.6, 0.4, 0.6, 0.1);
        Entity direct = result instanceof EntityHitResult eh ? eh.getEntity() : null;
        LivingEntity owner = getOwner() instanceof LivingEntity o ? o : null;
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new AABB(c, c).inflate(2.6), e -> e != direct && EndCreature.canHurt(owner, e))) {
            if (e.distanceToSqr(c) > 2.6 * 2.6) continue;
            if (owner != null) RpgCombat.mobHit(owner, e, damageMult * 0.6);
            else e.hurt(this.damageSources().magic(), 3.0F);
            Vec3 away = e.position().subtract(c).multiply(1, 0, 1);
            if (away.lengthSqr() > 1.0E-4) e.setDeltaMovement(e.getDeltaMovement().add(away.normalize().scale(0.5)).add(0, 0.25, 0));
            e.needsSync = true;
        }
    }

    /** L'orbe du Necrith se dissipe : eclat violet et etincelles. */
    private void fizzle(ServerLevel level, Vec3 c) {
        level.playSound(null, c.x, c.y, c.z, (kind() == SHARD ? EndFamilyRegistry.SND_JAV_SHARD : EndFamilyRegistry.SND_NEC_IMPACT).get(), SoundSource.HOSTILE,
                kind() == SHARD ? 0.8F : 1.1F, 0.9F + random.nextFloat() * 0.2F);
        level.sendParticles(EndFamilyRegistry.VOID_WISP.get(), c.x, c.y, c.z, 10, 0.2, 0.2, 0.2, 0.06);
        level.sendParticles(EndFamilyRegistry.STAR_SPARK.get(), c.x, c.y, c.z, 8, 0.3, 0.3, 0.3, 0.12);
    }

    /** La boule eclate : souffle de neant (degats de zone hors cible directe), eclats, nappe posee sur le sol sous l'impact. */
    private void burst(ServerLevel level, HitResult result) {
        Vec3 c = result.getLocation();
        level.playSound(null, c.x, c.y, c.z, EndFamilyRegistry.SND_DRAC_BURST.get(), SoundSource.HOSTILE, 1.4F, 0.9F + random.nextFloat() * 0.2F);
        level.sendParticles(EndFamilyRegistry.VOID_FLAME.get(), c.x, c.y + 0.2, c.z, 14, 0.35, 0.25, 0.35, 0.06);
        level.sendParticles(EndFamilyRegistry.STAR_SPARK.get(), c.x, c.y + 0.3, c.z, 12, 0.6, 0.4, 0.6, 0.1);
        level.sendParticles(EndFamilyRegistry.OBSIDIAN_CHIP.get(), c.x, c.y + 0.2, c.z, 6, 0.2, 0.1, 0.2, 0.15);
        Entity direct = result instanceof EntityHitResult eh ? eh.getEntity() : null;
        LivingEntity owner = getOwner() instanceof LivingEntity o ? o : null;
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new AABB(c, c).inflate(1.8), e -> e != direct && EndCreature.canHurt(owner, e))) {
            if (e.distanceToSqr(c) > 1.8 * 1.8) continue;
            if (owner != null) RpgCombat.mobHit(owner, e, damageMult * 0.6);
            else e.hurt(this.damageSources().magic(), 2.0F);
        }
        BlockHitResult down = level.clip(new ClipContext(c.add(0, 0.5, 0), c.add(0, -5.0, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this));
        double y = down.getType() == HitResult.Type.BLOCK ? down.getLocation().y : c.y;
        EndHazardEntity h = new EndHazardEntity(EndFamilyRegistry.END_HAZARD.get(), level);
        h.setup(owner, EndHazardEntity.VOID_POOL, 2.2F, EndHazardEntity.POOL_TICKS, 0.22);
        h.setPos(c.x, y + 0.02, c.z);
        level.addFreshEntity(h);
    }
}
