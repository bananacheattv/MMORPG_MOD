package com.mmorpg.entity.pallastre;

import com.mmorpg.combat.RpgCombat;
import net.minecraft.core.BlockPos;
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
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayDeque;
import java.util.Deque;

/** Boule d'acide du Pallastre. Petite : rapide et presque tendue. Grosse : en cloche, laisse une flaque d'acide a l'impact. */
public class AcidBallEntity extends ThrowableProjectile {
    public static final double GRAVITY_SMALL = 0.012, GRAVITY_BIG = 0.05;
    private static final EntityDataAccessor<Boolean> BIG = SynchedEntityData.defineId(AcidBallEntity.class, EntityDataSerializers.BOOLEAN);
    private double damageMult = 0.8;
    private int life;
    /** Positions precedentes (client) pour la trainee. */
    public final Deque<Vec3> trail = new ArrayDeque<>();

    public AcidBallEntity(EntityType<? extends AcidBallEntity> type, Level level) {
        super(type, level);
    }

    public void setup(LivingEntity owner, boolean big, double damageMult) {
        this.setOwner(owner);
        this.entityData.set(BIG, big);
        this.damageMult = damageMult;
    }

    public boolean big() {
        return this.entityData.get(BIG);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(BIG, false);
    }

    @Override
    protected double getDefaultGravity() {
        return big() ? GRAVITY_BIG : GRAVITY_SMALL;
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
            while (trail.size() > (big() ? 9 : 6)) trail.removeLast();
            PallastreFx.ballTick(this);
            return;
        }
        if (++life > 100) this.discard();
    }

    @Override
    protected boolean canHitEntity(Entity target) {
        return super.canHitEntity(target) && !(target instanceof AcidBallEntity) && !(target instanceof AcidPoolEntity)
                && PallastreEntity.canHurt(getOwner(), target);
    }

    @Override
    protected void onHitEntity(EntityHitResult result) {
        if (!(this.level() instanceof ServerLevel) || !(result.getEntity() instanceof LivingEntity target)) return;
        if (getOwner() instanceof LivingEntity owner) RpgCombat.mobHit(owner, target, damageMult);
        else target.hurt(this.damageSources().magic(), 4.0F);
        target.addEffect(new MobEffectInstance(MobEffects.POISON, big() ? 60 : 40, 0), this);
    }

    @Override
    protected void onHit(HitResult result) {
        super.onHit(result);
        if (!(this.level() instanceof ServerLevel level)) return;
        Vec3 c = result.getLocation();
        boolean big = big();
        level.playSound(null, c.x, c.y, c.z, PallastreRegistry.SND_IMPACT.get(), SoundSource.HOSTILE, big ? 1.5F : 0.9F, big ? 0.85F : 1.15F);
        level.sendParticles(PallastreRegistry.ACID_SPLASH.get(), c.x, c.y + 0.1, c.z, big ? 3 : 1, 0.15, 0.05, 0.15, 0);
        // gerbe de gouttes projetees vers le haut (vitesse aleatoire par particule : count = 0 -> une seule par appel)
        int drops = big ? 34 : 12;
        for (int i = 0; i < drops; i++) {
            double a = random.nextDouble() * Math.PI * 2, s = (big ? 0.18 : 0.1) * (0.4 + random.nextDouble());
            level.sendParticles(PallastreRegistry.ACID_DROP.get(), c.x, c.y + 0.15, c.z, 0, Math.cos(a) * s, (big ? 0.42 : 0.25) * (0.5 + random.nextDouble()),
                    Math.sin(a) * s, 1.0);
        }
        level.sendParticles(PallastreRegistry.ACID_GLOW.get(), c.x, c.y + 0.2, c.z, big ? 14 : 5, 0.3, 0.2, 0.3, 0.05);
        if (big) {
            Vec3 ground = groundBelow(level, c);
            if (ground != null) {
                AcidPoolEntity pool = new AcidPoolEntity(PallastreRegistry.ACID_POOL.get(), level);
                pool.setup(getOwner() instanceof LivingEntity o ? o : null, 2.3F, 130);
                pool.setPos(ground.x, ground.y + 0.02, ground.z);
                level.addFreshEntity(pool);
            }
        }
        this.discard();
    }

    /** Sol sous le point d'impact (jusqu'a 4 blocs plus bas), ou null dans le vide. */
    private Vec3 groundBelow(ServerLevel level, Vec3 c) {
        Vec3 start = c.add(0, 0.3, 0);
        BlockHitResult hit = level.clip(new ClipContext(start, start.add(0, -4.5, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this));
        if (hit.getType() != HitResult.Type.BLOCK) return null;
        BlockPos p = hit.getBlockPos();
        return new Vec3(c.x, hit.getLocation().y, c.z);
    }
}
