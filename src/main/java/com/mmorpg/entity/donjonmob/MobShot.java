package com.mmorpg.entity.donjonmob;

import com.mmorpg.combat.RpgCombat;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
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

/**
 * Tir d'un mob de donjon : aspect ({@link #style()}, dessine par le rendu client du mob) propre au mob, gravite et duree
 * reglables, tete chercheuse facultative ; a l'impact, le mob proprietaire decide de l'effet ({@link DungeonMob#shotHit}),
 * apres les degats directs. Les styles sont declares par chaque mob (constantes STYLE_* de sa classe).
 */
public class MobShot extends ThrowableProjectile {
    private static final EntityDataAccessor<Integer> STYLE = SynchedEntityData.defineId(MobShot.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Float> GRAVITY = SynchedEntityData.defineId(MobShot.class, EntityDataSerializers.FLOAT);
    private @Nullable LivingEntity target;
    private double damageMult = 0.5;
    private int maxLife = 80;
    private float homing;
    /** Positions precedentes (client) pour la trainee. */
    public final Deque<Vec3> trail = new ArrayDeque<>();

    public MobShot(EntityType<? extends MobShot> type, Level level) {
        super(type, level);
    }

    public static MobShot fire(ServerLevel level, LivingEntity owner, int style, Vec3 from, Vec3 velocity, double damageMult, float gravity, int life) {
        MobShot s = new MobShot(DungeonMobRegistry.SHOT.get(), level);
        s.setOwner(owner);
        s.entityData.set(STYLE, style);
        s.entityData.set(GRAVITY, gravity);
        s.damageMult = damageMult;
        s.maxLife = life;
        s.setPos(from.x, from.y, from.z);
        s.setDeltaMovement(velocity);
        level.addFreshEntity(s);
        return s;
    }

    /** Vitesse de lancement pour toucher un point avec une gravite donnee (tir en cloche, vol de {@code ticks} ticks). */
    public static Vec3 lob(Vec3 from, Vec3 to, float gravity, int ticks) {
        Vec3 d = to.subtract(from);
        double vy = (d.y + 0.5 * gravity * ticks * ticks) / ticks;
        return new Vec3(d.x / ticks, vy, d.z / ticks);
    }

    /** Tete chercheuse : part de la correction de trajectoire par tick (0,03 = tourne mal, on l'esquive de cote). */
    public MobShot homing(@Nullable LivingEntity target, float strength) {
        this.target = target;
        this.homing = strength;
        return this;
    }

    public int style() {
        return this.entityData.get(STYLE);
    }

    public double damageMult() {
        return damageMult;
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(STYLE, 0);
        builder.define(GRAVITY, 0.0F);
    }

    @Override
    protected double getDefaultGravity() {
        return this.entityData.get(GRAVITY);
    }

    @Override
    protected float getAirDrag() {
        return 1.0F;
    }

    /** Effets client de chaque tick : declares par le rendu du mob ({@code MobFxStyles}). */
    public static java.util.function.Consumer<MobShot> clientTick = s -> {
    };

    @Override
    public void tick() {
        super.tick();
        if (this.level().isClientSide()) {
            trail.addFirst(this.position());
            while (trail.size() > 10) trail.removeLast();
            clientTick.accept(this);
            return;
        }
        if (homing > 0 && target != null && target.isAlive() && tickCount > 3) {
            Vec3 v = getDeltaMovement();
            double sp = v.length();
            Vec3 want = target.position().add(0, target.getBbHeight() * 0.55, 0).subtract(position()).normalize().scale(sp);
            setDeltaMovement(v.add(want.subtract(v).scale(homing)).normalize().scale(sp));
        }
        if (tickCount > maxLife) {
            if (getOwner() instanceof DungeonMob m) m.shotHit((ServerLevel) level(), this, position(), null);
            this.discard();
        }
    }

    @Override
    protected boolean canHitEntity(Entity target) {
        return super.canHitEntity(target) && !(target instanceof MobShot) && DungeonMob.canHurt(getOwner(), target);
    }

    @Override
    protected void onHitEntity(EntityHitResult result) {
        if (!(this.level() instanceof ServerLevel) || !(result.getEntity() instanceof LivingEntity target)) return;
        if (getOwner() instanceof DungeonMob m) m.hit(target, damageMult);
        else if (getOwner() instanceof LivingEntity owner) RpgCombat.mobHit(owner, target, damageMult);
        else target.hurt(this.damageSources().magic(), 3.0F);
    }

    @Override
    protected void onHit(HitResult result) {
        super.onHit(result);
        if (!(this.level() instanceof ServerLevel level)) return;
        Entity direct = result instanceof EntityHitResult eh ? eh.getEntity() : null;
        if (getOwner() instanceof DungeonMob m) m.shotHit(level, this, result.getLocation(), direct);
        this.discard();
    }
}
