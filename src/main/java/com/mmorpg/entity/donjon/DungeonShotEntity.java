package com.mmorpg.entity.donjon;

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
 * Tir d'un boss de donjon : aspect ({@link #style()}) propre au boss, gravite et duree reglables, tete chercheuse facultative ;
 * a l'impact, le boss proprietaire decide de l'effet ({@link DungeonBoss#shotHit}), apres les degats directs.
 */
public class DungeonShotEntity extends ThrowableProjectile {
    /** Eclat d'amethyste de Geodrax : rapide, tendu, se brise en eclats. */
    public static final int GEODE_SHARD = 0;
    /** Ancre de Morvran lancee au bout de sa chaine : part droit, accroche la premiere cible, revient a sa main. */
    public static final int ANCHOR = 1;
    /** Rivet chauffe a blanc de Fornax : petit, en cloche, trainee de braise. */
    public static final int RIVET = 2;
    /** Disque bi de Jadeon : tournoie, legerement chercheur. */
    public static final int JAD_DISC = 3;
    /** Fiole d'Alchimere : lancee en cloche, eclate en flaque d'acide. */
    public static final int ALC_FLASK = 4;
    private static final EntityDataAccessor<Integer> STYLE = SynchedEntityData.defineId(DungeonShotEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Float> GRAVITY = SynchedEntityData.defineId(DungeonShotEntity.class, EntityDataSerializers.FLOAT);
    private @Nullable LivingEntity target;
    private double damageMult = 0.5;
    private int maxLife = 80;
    private float homing;
    /** Retour vers le lanceur (ticks avant demi-tour, 0 = jamais), cible accrochee ramenee avec le tir. */
    private int returnAfter;
    private boolean returning, hooks;
    private @Nullable LivingEntity hooked;
    private double returnSpeed = 1.2;
    /** Positions precedentes (client) pour la trainee. */
    public final Deque<Vec3> trail = new ArrayDeque<>();

    public DungeonShotEntity(EntityType<? extends DungeonShotEntity> type, Level level) {
        super(type, level);
    }

    public static DungeonShotEntity fire(ServerLevel level, LivingEntity owner, int style, Vec3 from, Vec3 velocity, double damageMult, float gravity, int life) {
        DungeonShotEntity s = new DungeonShotEntity(DungeonBossRegistry.SHOT.get(), level);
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

    /** Tete chercheuse : part de la correction de trajectoire par tick (0,03 = tourne mal, on l'esquive de cote). */
    public DungeonShotEntity homing(@Nullable LivingEntity target, float strength) {
        this.target = target;
        this.homing = strength;
        return this;
    }

    /** Tir qui revient vers son lanceur apres {@code ticks} (ou en touchant un mur) ; {@code hook} : ramene la premiere cible touchee. */
    public DungeonShotEntity boomerang(int ticks, double speed, boolean hook) {
        this.returnAfter = ticks;
        this.returnSpeed = speed;
        this.hooks = hook;
        return this;
    }

    public boolean returning() {
        return returning;
    }

    public int style() {
        return this.entityData.get(STYLE);
    }

    public double damageMult() {
        return damageMult;
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(STYLE, GEODE_SHARD);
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

    @Override
    public void tick() {
        Vec3 back = null;
        if (!this.level().isClientSide() && returnAfter > 0) {
            if (!returning && tickCount >= returnAfter) startReturn();
            if (returning) {
                Vec3 home = getOwner() instanceof DungeonBoss b ? b.shotHome(this) : null;
                if (home == null) {
                    this.discard();
                    return;
                }
                Vec3 to = home.subtract(position());
                if (to.length() < returnSpeed + 0.4) {
                    if (getOwner() instanceof DungeonBoss b) b.shotReturned((ServerLevel) level(), this, hooked);
                    this.discard();
                    return;
                }
                back = to.normalize().scale(returnSpeed);
                setPos(position().add(back));                    // retour en ligne droite, a travers tout
                setDeltaMovement(Vec3.ZERO);
                if (hooked != null && hooked.isAlive() && com.mmorpg.combat.CrowdControl.allow(hooked)) {
                    Vec3 pull = position().subtract(hooked.position()).add(0, -0.6, 0);
                    hooked.setDeltaMovement(pull.scale(0.45));
                    hooked.needsSync = true;
                    hooked.fallDistance = 0;
                }
            }
        }
        super.tick();
        if (back != null) setDeltaMovement(back);
        if (this.level().isClientSide()) {
            trail.addFirst(this.position());
            while (trail.size() > 8) trail.removeLast();
            DungeonBossFx.shotTick(this);
            return;
        }
        if (homing > 0 && target != null && target.isAlive() && tickCount > 3) {
            Vec3 v = getDeltaMovement();
            double sp = v.length();
            Vec3 want = target.position().add(0, target.getBbHeight() * 0.55, 0).subtract(position()).normalize().scale(sp);
            setDeltaMovement(v.add(want.subtract(v).scale(homing)).normalize().scale(sp));
        }
        if (tickCount > maxLife && !returning) {
            if (getOwner() instanceof DungeonBoss b) b.shotHit((ServerLevel) level(), this, position(), null);
            this.discard();
        }
    }

    private void startReturn() {
        returning = true;
        if (getOwner() instanceof DungeonBoss b && this.level() instanceof ServerLevel sl) b.shotTurn(sl, this);
    }

    @Override
    protected boolean canHitEntity(Entity target) {
        return !returning && super.canHitEntity(target) && !(target instanceof DungeonShotEntity) && DungeonBoss.canHurt(getOwner(), target);
    }

    @Override
    protected void onHitEntity(EntityHitResult result) {
        if (!(this.level() instanceof ServerLevel) || !(result.getEntity() instanceof LivingEntity target)) return;
        if (getOwner() instanceof LivingEntity owner) RpgCombat.mobHit(owner, target, damageMult);
        else target.hurt(this.damageSources().magic(), 3.0F);
        if (getOwner() instanceof DungeonBoss b) b.hitsLanded++;
        if (hooks && hooked == null) hooked = target;
    }

    @Override
    protected void onHit(HitResult result) {
        super.onHit(result);
        if (!(this.level() instanceof ServerLevel level)) return;
        Entity direct = result instanceof EntityHitResult eh ? eh.getEntity() : null;
        if (returning) return;
        if (getOwner() instanceof DungeonBoss b) b.shotHit(level, this, result.getLocation(), direct);
        if (returnAfter > 0) {
            startReturn();                                          // l'ancre mord le mur ou la cible : la chaine se tend
            return;
        }
        this.discard();
    }
}
