package com.mmorpg.entity.feu;

import com.mmorpg.combat.RpgCombat;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Mth;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.SpawnGroupData;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.HashSet;
import java.util.Set;

/**
 * Corbrase : corbeau de braise de la famille de feu. Chasse en bande de trois (une apparition naturelle en amene deux autres,
 * et toute la bande prend pour cible qui frappe l'un d'eux). Tourne au-dessus de sa proie, chaque corbeau a sa place sur
 * le cercle.
 * <ul>
 *   <li>Pique (1,5 s) : remonte, replie les ailes et fond bec en avant (impact a 0,85 s) : coup de bec brulant.</li>
 *   <li>Plumes de braise (1,1 s) : claque les ailes (0,55 s) et lance un eventail de trois plumes enflammees.</li>
 *   <li>Comete (1,6 s) : se cabre en s'embrasant, puis file en ligne droite a travers sa cible (0,6 s) pendant une demi-
 *       seconde : brule ce qu'il traverse et laisse au sol une trainee de feu qui brule encore 3 s.</li>
 * </ul>
 */
public class CorbraseEntity extends FlyingFlameCreature {
    /** Taille du modele (le rendu commun est a 0,5) ; les points d'ancrage sont a cette echelle. */
    public static final float RENDER_SCALE = 0.62F;
    private static final double K = RENDER_SCALE / 0.5;
    private static final double HEIGHT = 3.2, ORBIT = 5.0;
    private int diveCooldown = 30, featherCooldown = 20, cometCooldown = 80, flapSound, cometTicks;
    private float orbit;
    private int orbitDir = 1;
    private @Nullable Vec3 wander, cometDir;
    private int wanderTicks;
    private final Set<Integer> cometHit = new HashSet<>();

    public CorbraseEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "corbrase", CorbraseAnims.LENGTH_TICKS, CorbraseAnims.STRIKE_TICKS);
        this.xpReward = 5;
        this.orbit = random.nextFloat() * Mth.TWO_PI;
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this).setAlertOthers(CorbraseEntity.class));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    @Override
    public @Nullable SpawnGroupData finalizeSpawn(ServerLevelAccessor level, DifficultyInstance difficulty, EntitySpawnReason reason,
                                                  @Nullable SpawnGroupData data) {
        SpawnGroupData out = super.finalizeSpawn(level, difficulty, reason, data);
        if ((reason == EntitySpawnReason.NATURAL || reason == EntitySpawnReason.SPAWNER) && level instanceof ServerLevel sl) {
            for (int i = 0; i < 2; i++) {                                   // la bande : deux autres corbeaux
                CorbraseEntity c = FireFamilyRegistry.CORBRASE.get().create(sl, EntitySpawnReason.REINFORCEMENT);
                if (c == null) continue;
                c.snapTo(getX() + random.nextGaussian() * 1.5, getY() + 0.5 + random.nextDouble(), getZ() + random.nextGaussian() * 1.5,
                        random.nextFloat() * 360.0F, 0.0F);
                sl.addFreshEntity(c);
            }
        }
        return out;
    }

    private Vec3 forward(float partial) {
        float yaw = Mth.lerp(partial, this.yBodyRotO, this.yBodyRot) * Mth.DEG_TO_RAD;
        return new Vec3(-Mth.sin(yaw), 0, Mth.cos(yaw));
    }

    /** Poitrail et coeur de braise (monde) : depart des plumes. */
    public Vec3 chest(float partial) {
        return this.getPosition(partial).add(forward(partial).scale(0.22 * K)).add(0, 0.32 * K, 0);
    }

    /** Bec (monde). */
    public Vec3 beak(float partial) {
        return this.getPosition(partial).add(forward(partial).scale(0.6 * K)).add(0, 0.45 * K, 0);
    }

    /** Bout d'aile (monde) ; right = aile droite. */
    public Vec3 wingTip(float partial, boolean right) {
        Vec3 f = forward(partial), side = new Vec3(-f.z, 0, f.x).scale(right ? -1.0 : 1.0);
        return this.getPosition(partial).add(side.scale(0.85 * K)).add(f.scale(-0.1)).add(0, 0.47 * K, 0);
    }

    /** En comete en ce moment (client et serveur) : tout le corps flambe. */
    public boolean comet() {
        int a = level().isClientSide() ? clientAttack() : attack;
        if (a != CorbraseAnims.COMETE) return false;
        float ms = level().isClientSide() ? animMillis(a) : attackTick * 50.0F;
        return ms > 150 && ms < 1250;
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case CorbraseAnims.PIQUE -> {
                diveCooldown = 90 + random.nextInt(50);
                featherCooldown = Math.max(featherCooldown, 25);
                playSound(FireFamilyRegistry.SND_CROW_CAW.get(), 1.2F, 0.9F);
            }
            case CorbraseAnims.COMETE -> {
                cometCooldown = 200 + random.nextInt(80);
                diveCooldown = Math.max(diveCooldown, 40);
                featherCooldown = Math.max(featherCooldown, 30);
                playSound(FireFamilyRegistry.SND_CROW_IGNITE.get(), 1.3F, 1.0F);
            }
            default -> featherCooldown = 60 + random.nextInt(30);
        }
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        if (anim == CorbraseAnims.PIQUE) {
            if (tick < 8) setDeltaMovement(getDeltaMovement().add(0, 0.04, 0));
            if (tick == 10) dive(target);
        } else if (anim == CorbraseAnims.COMETE) {
            if (tick < 12) setDeltaMovement(getDeltaMovement().scale(0.7).add(0, 0.02, 0));
            if (tick == 3 || tick == 9) playSound(FireFamilyRegistry.SND_CROW_FLAP.get(), 1.0F, 1.2F);
        } else if (anim == CorbraseAnims.PLUMES && tick == 2) {
            playSound(FireFamilyRegistry.SND_CROW_FLAP.get(), 1.0F, 1.0F);
        }
        super.onAttackTick(level, anim, tick, target);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return dashTicks > 0 ? 0.0F : beforeStrike ? 14.0F : 5.0F;
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case CorbraseAnims.PIQUE -> peck(level, target);
            case CorbraseAnims.PLUMES -> feathers(level, target);
            case CorbraseAnims.COMETE -> cometStart(level, target);
            default -> {
            }
        }
    }

    private void dive(@Nullable LivingEntity t) {
        Vec3 aim = t != null ? t.position().add(0, t.getBbHeight() * 0.55, 0) : position().add(forward(1.0F).scale(5)).add(0, -2, 0);
        Vec3 d = aim.subtract(position());
        setDeltaMovement(d.normalize().scale(Mth.clamp(d.length() / 7.0, 0.5, 1.5)));
        needsSync = true;
        dashTicks = 7;
        playSound(FireFamilyRegistry.SND_CROW_DIVE.get(), 1.3F, 1.0F + random.nextFloat() * 0.1F);
    }

    private void peck(ServerLevel level, @Nullable LivingEntity t) {
        dashTicks = 0;
        setDeltaMovement(getDeltaMovement().scale(0.2).add(0, 0.3, 0));
        Vec3 b = beak(1.0F);
        level.sendParticles(FireFamilyRegistry.EMBER.get(), b.x, b.y, b.z, 8, 0.15, 0.15, 0.15, 0.12);
        if (t == null || !canHurt(this, t) || t.distanceTo(this) > 2.2) return;
        playSound(FireFamilyRegistry.SND_CROW_PECK.get(), 1.2F, 0.9F + random.nextFloat() * 0.2F);
        RpgCombat.mobHit(this, t, 1.0);
        ignite(t, 2.0F);
        level.sendParticles(FireFamilyRegistry.FLAME.get(), t.getX(), t.getY() + t.getBbHeight() * 0.6, t.getZ(), 6, 0.2, 0.2, 0.2, 0.03);
    }

    private void feathers(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 from = chest(1.0F);
        Vec3 aim = t != null ? t.position().add(0, t.getBbHeight() * 0.5, 0) : from.add(forward(1.0F).scale(10)).add(0, -2, 0);
        Vec3 dir = aim.subtract(from).normalize();
        for (int i = -1; i <= 1; i++) {
            FireShotEntity s = new FireShotEntity(FireFamilyRegistry.FIRE_SHOT.get(), level);
            s.setup(this, FireShotEntity.FEATHER, 0.4, null);
            s.setPos(from.x, from.y, from.z);
            s.setDeltaMovement(dir.yRot(i * 13.0F * Mth.DEG_TO_RAD).scale(1.1).add(0, Math.abs(i) * 0.02, 0));
            level.addFreshEntity(s);
        }
        playSound(FireFamilyRegistry.SND_CROW_FEATHERS.get(), 1.2F, 1.0F);
        level.sendParticles(FireFamilyRegistry.EMBER.get(), from.x, from.y, from.z, 8, 0.3, 0.2, 0.3, 0.08);
    }

    private void cometStart(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 aim = t != null ? t.position().add(0, t.getBbHeight() * 0.5, 0) : position().add(forward(1.0F).scale(8));
        Vec3 d = aim.subtract(position());
        cometDir = (d.lengthSqr() < 1.0E-4 ? forward(1.0F) : d).normalize();
        double speed = Mth.clamp(d.length() / 6.0, 0.7, 1.3);                  // traverse la cible et file encore autant
        setDeltaMovement(cometDir.scale(speed));
        needsSync = true;
        dashTicks = 11;
        cometTicks = 11;
        cometHit.clear();
        playSound(FireFamilyRegistry.SND_CROW_COMET.get(), 1.6F, 1.0F);
    }

    /** Pendant la comete : brule ce qu'il traverse, pose la trainee de feu au sol. */
    private void cometTick(ServerLevel level) {
        cometTicks--;
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(0.9), e -> canHurt(this, e))) {
            if (!cometHit.add(e.getId())) continue;
            RpgCombat.mobHit(this, e, 1.2);
            ignite(e, 3.0F);
            Vec3 push = cometDir != null ? cometDir.scale(0.5) : Vec3.ZERO;
            e.push(push.x, 0.25, push.z);
            e.needsSync = true;
            level.sendParticles(FireFamilyRegistry.FLAME.get(), e.getX(), e.getY() + e.getBbHeight() * 0.5, e.getZ(), 10, 0.3, 0.3, 0.3, 0.05);
        }
        if (cometTicks % 2 == 0) {
            BlockHitResult down = level.clip(new ClipContext(position(), position().add(0, -6.0, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this));
            if (down.getType() == HitResult.Type.BLOCK) {
                FireHazardEntity h = new FireHazardEntity(FireFamilyRegistry.FIRE_HAZARD.get(), level);
                h.setup(this, FireHazardEntity.TRAIL, 0.95F, FireHazardEntity.TRAIL_TICKS, 0.25);
                h.setPos(down.getLocation().x, down.getLocation().y + 0.02, down.getLocation().z);
                h.setYRot(getYRot());
                level.addFreshEntity(h);
            }
        }
        if (cometTicks <= 0) setDeltaMovement(getDeltaMovement().scale(0.3));
    }

    // ------------------------------------------------------------------------------------------ vol

    @Override
    protected void flight(ServerLevel level) {
        if (diveCooldown > 0) diveCooldown--;
        if (featherCooldown > 0) featherCooldown--;
        if (cometCooldown > 0) cometCooldown--;
        if (!isAlive()) return;
        if (--flapSound <= 0 && dashTicks <= 0) {
            flapSound = 10 + random.nextInt(8);
            playSound(FireFamilyRegistry.SND_CROW_FLAP.get(), 0.4F, 1.0F + random.nextFloat() * 0.2F);
        }
        if (cometTicks > 0) cometTick(level);
        if (dashTicks > 0) {
            if (--dashTicks == 0) setDeltaMovement(getDeltaMovement().scale(0.35));
            return;
        }
        if (this.isNoAi()) {                                // vitrine : revient a sa place apres le pique ou la comete
            boolean dashing = busy() && (attack == CorbraseAnims.PIQUE || attack == CorbraseAnims.COMETE) && attackTick <= strikeTick(attack) + 4;
            if (!dashing) steer(home, 0.06, 0.3);
            return;
        }
        LivingEntity t = getTarget();
        if (busy()) {
            if (attackTick > strikeTick(attack) + 2 && t != null) steer(t.position().add(0, HEIGHT, 0), 0.05, 0.35);
            return;
        }
        if (t != null && t.isAlive()) {
            if (random.nextInt(160) == 0) orbitDir = -orbitDir;
            orbit += 0.045F * orbitDir;
            float slot = (getId() % 3) * Mth.TWO_PI / 3;        // chaque corbeau de la bande a sa place sur le cercle
            Vec3 want = t.position().add(Mth.cos(orbit + slot) * ORBIT, HEIGHT + Mth.sin(tickCount * 0.06F + slot) * 0.7, Mth.sin(orbit + slot) * ORBIT);
            steer(want, 0.045, 0.38);
            face(t.position(), 12.0F);
            double d = distanceTo(t), hd = t.position().subtract(position()).horizontalDistance();
            if (!getSensing().hasLineOfSight(t) || d > 18) return;
            if (cometCooldown <= 0 && d > 3.5 && d < 11) startAttack(CorbraseAnims.COMETE, t);
            else if (diveCooldown <= 0 && hd > 2.0 && d < 10) startAttack(CorbraseAnims.PIQUE, t);
            else if (featherCooldown <= 0 && d < 14) startAttack(CorbraseAnims.PLUMES, t);
        } else {
            if (home == null) home = position();
            if (--wanderTicks <= 0 || wander == null) {
                wanderTicks = 50 + random.nextInt(50);
                wander = home.add((random.nextDouble() - 0.5) * 14, 2 + random.nextDouble() * 4, (random.nextDouble() - 0.5) * 14);
            }
            steer(wander, 0.025, 0.24);
            if (getDeltaMovement().horizontalDistanceSqr() > 0.002) face(position().add(getDeltaMovement()), 8.0F);
        }
    }

    @Override
    protected void clientTick() {
        FireFamilyFx.corbraseTick(this);
    }

    @Override
    protected void clientDeathTick() {
        FireFamilyFx.corbraseDeath(this);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return FireFamilyRegistry.SND_CROW_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return FireFamilyRegistry.SND_CROW_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return FireFamilyRegistry.SND_CROW_DEATH.get();
    }
}
