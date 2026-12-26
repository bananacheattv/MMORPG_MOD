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
    /** Bombe de l'artificier : lancee en cloche, explose au sol (rayon 3). */
    public static final int BOMB = 6;
    /** Bombette issue d'une grappe : petite explosion. */
    public static final int BOMBLET = 7;
    /** Grappe : se divise en plein vol en quatre bombettes. */
    public static final int CLUSTER = 8;
    /** Fiole alchimique : eclate en nuage de gaz corrosif. */
    public static final int FLASK = 9;
    private static final double[] GRAVITY = {0.012, 0.006, 0.03, 0.008, 0.0, 0.0, 0.035, 0.035, 0.035, 0.035};
    private java.util.@Nullable List<Vec3> splitTargets;
    private int splitAt = -1, flight;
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

    public boolean isBomb() {
        return kind() >= BOMB && kind() <= FLASK;
    }

    /** Grappe : se divise a 'at' ticks de vol vers ces points (vol total 'total' ticks). */
    public void split(java.util.List<Vec3> targets, int at, int total) {
        this.splitTargets = targets;
        this.splitAt = at;
        this.flight = total;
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
        if (kind() == CLUSTER && splitTargets != null && life == splitAt) {
            ServerLevel level = (ServerLevel) this.level();
            for (Vec3 t : splitTargets) lob(level, shooter(), BOMBLET, damageMult, position(), t, Math.max(6, flight - splitAt));
            level.addFreshEntity(com.mmorpg.entity.SkillFxEntity.create(level, com.mmorpg.entity.FxKind.BURST, position(), 0.9, GobelinArtificierEntity.FIRE, 8));
            level.sendParticles(GoblinRegistry.EMBER.get(), getX(), getY(), getZ(), 14, 0.3, 0.3, 0.3, 0.1);
            SoundEvent snd = GoblinRegistry.SND_ART_POP.get();
            level.playSound(null, getX(), getY(), getZ(), snd, SoundSource.HOSTILE, 1.0F, 1.3F);
            GoblinCreature.logSound(snd, 1.0F, 1.3F);
            this.discard();
            return;
        }
        if (++life > (kind() == FLARE ? 14 : 80) && kind() != ORB) this.discard();
    }

    @Override
    protected boolean canHitEntity(Entity target) {
        return kind() != FLARE && super.canHitEntity(target) && !(target instanceof GoblinShotEntity) && GoblinCreature.canHurt(getOwner(), target);
    }

    @Override
    protected void onHitEntity(EntityHitResult result) {
        if (kind() == ORB || isBomb() || !(this.level() instanceof ServerLevel) || !(result.getEntity() instanceof LivingEntity target)) return;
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
        if (isBomb()) {
            Vec3 c = result.getLocation();
            LivingEntity owner = shooter();
            if (kind() == FLASK) shatter(level, c);
            else explode(level, owner, c, kind() == BOMB ? GobelinArtificierEntity.BOMB_RADIUS : GobelinArtificierEntity.BOMBLET_RADIUS,
                    damageMult, kind() == BOMB || kind() == CLUSTER);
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

    /** Fiole brisee : eclaboussure verte et nuage de gaz corrosif. */
    private void shatter(ServerLevel level, Vec3 c) {
        GoblinHazardEntity h = new GoblinHazardEntity(GoblinRegistry.HAZARD.get(), level);
        h.setup(shooter(), GoblinHazardEntity.GAS, (float) GobelinArtificierEntity.GAS_RADIUS, 100, damageMult);
        h.setPos(c.x, c.y + 0.02, c.z);
        level.addFreshEntity(h);
        level.addFreshEntity(com.mmorpg.entity.SkillFxEntity.create(level, com.mmorpg.entity.FxKind.BURST, c.add(0, 0.2, 0), 1.2, GobelinArtificierEntity.ALCHI, 10));
        level.addFreshEntity(com.mmorpg.entity.SkillFxEntity.create(level, com.mmorpg.entity.FxKind.RING, c.add(0, 0.06, 0), GobelinArtificierEntity.GAS_RADIUS, GobelinArtificierEntity.ALCHI, 14));
        level.sendParticles(GoblinRegistry.GAS.get(), c.x, c.y + 0.4, c.z, 24, 1.0, 0.3, 1.0, 0.03);
        level.sendParticles(GoblinRegistry.SPARK.get(), c.x, c.y + 0.3, c.z, 10, 0.3, 0.2, 0.3, 0.1);
        SoundEvent snd = GoblinRegistry.SND_ART_FLASK.get();
        level.playSound(null, c.x, c.y, c.z, snd, SoundSource.HOSTILE, 1.1F, 1.0F);
        GoblinCreature.logSound(snd, 1.1F, 1.0F);
        SoundEvent gas = GoblinRegistry.SND_ART_GAS.get();
        level.playSound(null, c.x, c.y, c.z, gas, SoundSource.HOSTILE, 0.9F, 1.0F);
        GoblinCreature.logSound(gas, 0.9F, 1.0F);
    }

    /** Explosion de bombe : degats decroissants avec la distance, projection, feu, fumee, eclats et cratere. */
    public static void explode(ServerLevel level, @Nullable LivingEntity owner, Vec3 c, double radius, double mult, boolean big) {
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new net.minecraft.world.phys.AABB(c, c).inflate(radius, radius, radius),
                e -> e.distanceToSqr(c) <= radius * radius + 1.0 && GoblinCreature.canHurt(owner, e))) {
            double k = 1.0 - Math.min(1.0, Math.sqrt(e.distanceToSqr(c)) / (radius + 1.0)) * 0.5;
            if (owner != null) RpgCombat.mobHit(owner, e, mult * k);
            else e.hurt(level.damageSources().explosion(null, null), (float) (6.0 * mult * k));
            Vec3 out = e.position().subtract(c).multiply(1, 0, 1);
            out = out.lengthSqr() > 1.0E-4 ? out.normalize() : Vec3.ZERO;
            e.push(out.x * (big ? 0.7 : 0.35), big ? 0.5 : 0.25, out.z * (big ? 0.7 : 0.35));
            e.needsSync = true;
        }
        int fire = GobelinArtificierEntity.FIRE;
        level.addFreshEntity(com.mmorpg.entity.SkillFxEntity.create(level, com.mmorpg.entity.FxKind.BURST, c.add(0, 0.4, 0), radius * 0.8, fire, 12));
        level.addFreshEntity(com.mmorpg.entity.SkillFxEntity.create(level, com.mmorpg.entity.FxKind.SHOCKWAVE, c.add(0, 0.05, 0), radius, 0xFFC04A, 12));
        if (big) level.addFreshEntity(com.mmorpg.entity.SkillFxEntity.create(level, com.mmorpg.entity.FxKind.CRACKS, c.add(0, 0.04, 0), radius * 0.8, fire, 50));
        level.sendParticles(net.minecraft.core.particles.ParticleTypes.EXPLOSION, c.x, c.y + 0.5, c.z, big ? 3 : 1, radius * 0.25, 0.3, radius * 0.25, 0.0);
        level.sendParticles(GoblinRegistry.EMBER.get(), c.x, c.y + 0.4, c.z, big ? 30 : 12, radius * 0.3, 0.3, radius * 0.3, 0.12);
        level.sendParticles(net.minecraft.core.particles.ParticleTypes.LARGE_SMOKE, c.x, c.y + 0.6, c.z, big ? 20 : 6, radius * 0.3, 0.4, radius * 0.3, 0.03);
        for (int i = 0; i < (big ? 18 : 6); i++) {
            double a = level.getRandom().nextDouble() * Math.PI * 2, r = level.getRandom().nextDouble() * radius * 0.6;
            level.sendParticles(GoblinRegistry.DEBRIS.get(), c.x + Math.cos(a) * r, c.y + 0.2, c.z + Math.sin(a) * r, 0,
                    Math.cos(a) * 0.12, 0.3 + level.getRandom().nextDouble() * 0.25, Math.sin(a) * 0.12, 1.0);
        }
        SoundEvent snd = big ? GoblinRegistry.SND_ART_BOOM.get() : GoblinRegistry.SND_ART_POP.get();
        float pitch = 0.9F + level.getRandom().nextFloat() * 0.2F;
        level.playSound(null, c.x, c.y, c.z, snd, SoundSource.HOSTILE, big ? 2.2F : 1.3F, pitch);
        GoblinCreature.logSound(snd, big ? 2.2F : 1.3F, pitch);
    }

    /** Lance en cloche de 'from' vers 'to' en 'ticks' ticks (la gravite du genre est compensee). */
    public static GoblinShotEntity lob(ServerLevel level, @Nullable LivingEntity owner, int kind, double mult, Vec3 from, Vec3 to, int ticks) {
        GoblinShotEntity s = new GoblinShotEntity(GoblinRegistry.SHOT.get(), level);
        if (owner != null) s.setup(owner, kind, mult);
        else {
            s.entityData.set(KIND, kind);
            s.damageMult = mult;
        }
        s.setPos(from.x, from.y, from.z);
        double g = gravityOf(kind), T = Math.max(1, ticks);
        s.setDeltaMovement((to.x - from.x) / T, (to.y - from.y + g * T * (T + 1) / 2) / T, (to.z - from.z) / T);
        level.addFreshEntity(s);
        return s;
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
