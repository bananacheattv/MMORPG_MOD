package com.mmorpg.entity.glace;

import com.mmorpg.combat.RpgCombat;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * Harfangel : harfang des neiges geant de la famille des glaces, chasseur aerien silencieux. Tourne au-dessus de sa cible.
 * <ul>
 *   <li>Pique (1,6 s, 4 a 12 blocs) : s'eleve, replie les ailes et fond sur la cible (0,55 s), serres en avant a l'impact
 *       (0,9 s) : gros degats et gel bref, puis remonte.</li>
 *   <li>Bourrasque (1,4 s, cone de {@link #GUST_RANGE} blocs) : se cabre, ramene les ailes en arriere (tremblement) puis
 *       les rabat d'un coup (0,7 s) : rafale de neige qui repousse loin, blesse un peu et glace.</li>
 *   <li>Regard boreal (2,2 s, {@link #GAZE_RANGE} blocs) : fait pivoter sa tete a l'envers, deploie un voile d'aurore, ses
 *       yeux s'embrasent ; a l'eclat (1,5 s), tout joueur qui le REGARDE (et le voit) est pris dans une prison de glace
 *       (gel, degats). Les creatures, qui ne savent pas detourner les yeux, sont toujours prises. On l'evite en tournant
 *       la camera au moment ou ses yeux brillent le plus.</li>
 * </ul>
 */
public class HarfangelEntity extends FlyingFrostCreature {
    public static final int DIVE_TICK = 11, GAZE_CHARGE = 16;
    public static final double GUST_RANGE = 9.0, GAZE_RANGE = 16.0;
    private static final double HEIGHT = 3.8, ORBIT = 6.5;
    private int diveCooldown = 40, gustCooldown = 30, gazeCooldown = 90, flapSound;
    private float orbit;
    private int orbitDir = 1;
    private @Nullable Vec3 wander, attackFrom;
    private int wanderTicks;

    public HarfangelEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "harfangel", HarfangelAnims.LENGTH_TICKS, HarfangelAnims.STRIKE_TICKS);
        this.xpReward = 11;
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    @Override
    public double showcaseDistance(int anim) {
        return anim == HarfangelAnims.BOURRASQUE ? 4.0 : 5.0;
    }

    Vec3 forward(float partial) {
        float yaw = Mth.lerp(partial, this.yBodyRotO, this.yBodyRot) * Mth.DEG_TO_RAD;
        return new Vec3(-Mth.sin(yaw), 0, Mth.cos(yaw));
    }

    /** Yeux (monde). */
    public Vec3 eyes(float partial) {
        return this.getPosition(partial).add(forward(partial).scale(0.32)).add(0, 1.03, 0);
    }

    /** Serres (monde). */
    public Vec3 talons(float partial) {
        return this.getPosition(partial).add(forward(partial).scale(0.1)).add(0, 0.05, 0);
    }

    /** Bout d'aile (monde) ; right = aile droite. */
    public Vec3 wingTip(float partial, boolean right) {
        Vec3 f = forward(partial), side = new Vec3(-f.z, 0, f.x).scale(right ? -1.0 : 1.0);
        return this.getPosition(partial).add(side.scale(1.5)).add(0, 0.72, 0);
    }

    /** Instant (ticks, client et serveur) dans l'attaque anim, -1 si une autre. */
    public int attackTicks(int anim) {
        if (level().isClientSide()) return clientAttack() == anim ? (int) (animMillis(anim) / 50.0F) : -1;
        return attack == anim ? attackTick : -1;
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        attackFrom = position();
        switch (anim) {
            case HarfangelAnims.PLONGEON -> {
                diveCooldown = 110 + random.nextInt(60);
                gustCooldown = Math.max(gustCooldown, 25);
                playSound(GlaceFamilyRegistry.SND_HARF_HURT.get(), 1.1F, 1.1F);
            }
            case HarfangelAnims.REGARD -> {
                gazeCooldown = 240 + random.nextInt(80);
                gustCooldown = Math.max(gustCooldown, 30);
                diveCooldown = Math.max(diveCooldown, 40);
                playSound(GlaceFamilyRegistry.SND_HARF_HOOT.get(), 1.6F, 0.8F);
            }
            default -> {
                gustCooldown = 70 + random.nextInt(30);
                diveCooldown = Math.max(diveCooldown, 20);
            }
        }
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        if (anim == HarfangelAnims.PLONGEON) {
            if (tick < 9) setDeltaMovement(getDeltaMovement().add(0, 0.05, 0));             // prend de la hauteur
            if (tick == DIVE_TICK) dive(target);
        } else if (anim == HarfangelAnims.BOURRASQUE) {
            if (tick == 4 || tick == 9) playSound(GlaceFamilyRegistry.SND_HARF_FLAP.get(), 1.0F, 0.8F);
            setDeltaMovement(getDeltaMovement().scale(0.6));
        } else if (anim == HarfangelAnims.REGARD) {
            if (tick == GAZE_CHARGE) playSound(GlaceFamilyRegistry.SND_HARF_GAZE.get(), 1.8F, 1.0F);
            if (tick % 10 == 3) playSound(GlaceFamilyRegistry.SND_HARF_FLAP.get(), 0.6F, 0.9F);
            setDeltaMovement(getDeltaMovement().scale(0.6));
        }
        super.onAttackTick(level, anim, tick, target);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return dashTicks > 0 ? 0.0F : beforeStrike ? 12.0F : 4.0F;
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case HarfangelAnims.PLONGEON -> strikeTalons(level, target);
            case HarfangelAnims.BOURRASQUE -> gust(level, target);
            case HarfangelAnims.REGARD -> gaze(level);
            default -> {
            }
        }
    }

    private void dive(@Nullable LivingEntity t) {
        Vec3 aim = t != null ? t.position().add(0, t.getBbHeight() * 0.5, 0) : position().add(forward(1.0F).scale(6)).add(0, -2, 0);
        Vec3 d = aim.subtract(position());
        double speed = Mth.clamp(d.length() / 7.0, 0.5, 1.6);
        setDeltaMovement(d.normalize().scale(speed));
        needsSync = true;
        dashTicks = 7;
        playSound(GlaceFamilyRegistry.SND_HARF_DIVE.get(), 1.5F, 1.0F);
    }

    private void strikeTalons(ServerLevel level, @Nullable LivingEntity t) {
        dashTicks = 0;
        setDeltaMovement(getDeltaMovement().scale(0.2).add(0, 0.25, 0));
        playSound(GlaceFamilyRegistry.SND_HARF_TALONS.get(), 1.3F, 0.9F + random.nextFloat() * 0.2F);
        Vec3 c = talons(1.0F);
        level.sendParticles(GlaceFamilyRegistry.ICE_SHARD.get(), c.x, c.y, c.z, 10, 0.3, 0.2, 0.3, 0.15);
        level.sendParticles(GlaceFamilyRegistry.FROST_SPARK.get(), c.x, c.y, c.z, 8, 0.4, 0.3, 0.4, 0.05);
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(1.4, 1.2, 1.4), e -> canHurt(this, e))) {
            if (e.distanceTo(this) > 2.6) continue;
            RpgCombat.mobHit(this, e, 1.4);
            FrostCreature.freeze(e, 20, this);
            FrostCreature.chill(e, 60, 1, this);
            level.sendParticles(GlaceFamilyRegistry.SNOW_PUFF.get(), e.getX(), e.getY() + 0.2, e.getZ(), 16, 0.5, 0.2, 0.5, 0.08);
        }
    }

    /** Rafale : cone vers l'avant (et vers le bas), repousse, blesse un peu, glace. */
    private void gust(ServerLevel level, @Nullable LivingEntity t) {
        playSound(GlaceFamilyRegistry.SND_HARF_GUST.get(), 1.6F, 1.0F);
        Vec3 from = position().add(0, 0.6, 0);
        Vec3 dir = t != null ? t.position().add(0, t.getBbHeight() * 0.5, 0).subtract(from).normalize() : forward(1.0F).add(0, -0.25, 0).normalize();
        AABB box = new AABB(from, from).inflate(GUST_RANGE);
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, box, e -> canHurt(this, e))) {
            Vec3 d = e.position().add(0, e.getBbHeight() * 0.5, 0).subtract(from);
            double len = d.length();
            if (len > GUST_RANGE || len < 0.1 || d.scale(1.0 / len).dot(dir) < 0.75) continue;
            double k = 1.0 - 0.5 * len / GUST_RANGE;
            RpgCombat.mobHit(this, e, 0.6);
            Vec3 push = new Vec3(d.x, 0, d.z).normalize().scale(1.4 * k);
            e.push(push.x, 0.35 * k, push.z);
            e.needsSync = true;
            FrostCreature.chill(e, 70, 1, this);
            level.sendParticles(GlaceFamilyRegistry.SNOW_PUFF.get(), e.getX(), e.getY() + 0.6, e.getZ(), 14, 0.4, 0.5, 0.4, 0.12);
        }
    }

    /** Regard boreal : prison de glace pour qui le regarde. */
    private void gaze(ServerLevel level) {
        Vec3 eye = eyes(1.0F);
        level.sendParticles(GlaceFamilyRegistry.FROST_SPARK.get(), eye.x, eye.y, eye.z, 20, 0.3, 0.3, 0.3, 0.15);
        AABB box = new AABB(eye, eye).inflate(GAZE_RANGE);
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, box, e -> canHurt(this, e))) {
            if (e.distanceTo(this) > GAZE_RANGE || !hasLineOfSight(e)) continue;
            if (e instanceof Player p) {
                Vec3 toMe = eye.subtract(p.getEyePosition()).normalize();
                if (p.getViewVector(1.0F).dot(toMe) < 0.6) continue;           // il a detourne les yeux
            }
            RpgCombat.mobHit(this, e, 0.7);
            FrostCreature.freeze(e, FrostHazardEntity.PRISON_TICKS, this);
            BlockHitResult down = level.clip(new ClipContext(e.position().add(0, 0.5, 0), e.position().add(0, -3.0, 0), ClipContext.Block.COLLIDER,
                    ClipContext.Fluid.NONE, this));
            double y = down.getType() == HitResult.Type.BLOCK ? down.getLocation().y : e.getY();
            FrostHazardEntity h = new FrostHazardEntity(GlaceFamilyRegistry.FROST_HAZARD.get(), level);
            h.setup(this, FrostHazardEntity.ICE_PRISON, Math.max(0.55F, e.getBbWidth() * 0.75F + 0.25F), FrostHazardEntity.PRISON_TICKS, 0.0);
            h.setPos(e.getX(), y + 0.01, e.getZ());
            level.addFreshEntity(h);
            level.playSound(null, e.getX(), e.getY(), e.getZ(), GlaceFamilyRegistry.SND_HARF_FREEZE.get(), SoundSource.HOSTILE, 1.4F, 0.95F + random.nextFloat() * 0.1F);
            level.sendParticles(GlaceFamilyRegistry.ICE_SHARD.get(), e.getX(), e.getY() + e.getBbHeight() * 0.5, e.getZ(), 14, 0.3, 0.5, 0.3, 0.1);
        }
    }

    // ------------------------------------------------------------------------------------------ vol

    @Override
    protected void flight(ServerLevel level) {
        if (diveCooldown > 0) diveCooldown--;
        if (gustCooldown > 0) gustCooldown--;
        if (gazeCooldown > 0) gazeCooldown--;
        if (!isAlive()) return;
        if (--flapSound <= 0 && dashTicks <= 0) {
            flapSound = 18 + random.nextInt(10);
            playSound(GlaceFamilyRegistry.SND_HARF_FLAP.get(), 0.35F, 0.9F + random.nextFloat() * 0.2F);
        }
        if (dashTicks > 0) {
            if (--dashTicks == 0) setDeltaMovement(getDeltaMovement().scale(0.35));
            return;
        }
        if (this.isNoAi()) {                                // vitrine : tient sa place, revient apres le pique
            if (busy() && attackFrom != null) {
                if (attack != HarfangelAnims.PLONGEON || attackTick > strikeTick(attack) + 4) steer(attackFrom, 0.05, 0.25);
            } else if (home != null) steer(home, 0.05, 0.25);
            return;
        }
        LivingEntity t = getTarget();
        if (busy()) {
            if (attack == HarfangelAnims.PLONGEON && attackTick > strikeTick(attack) + 2 && t != null)
                steer(t.position().add(0, HEIGHT, 0), 0.05, 0.3);                       // remonte apres l'impact
            if (t != null && attack != HarfangelAnims.PLONGEON) face(t.position(), 8.0F);
            return;
        }
        if (t != null && t.isAlive()) {
            if (random.nextInt(200) == 0) orbitDir = -orbitDir;
            orbit += 0.028F * orbitDir;
            Vec3 want = t.position().add(Mth.cos(orbit) * ORBIT, HEIGHT + Mth.sin(tickCount * 0.04F) * 0.6, Mth.sin(orbit) * ORBIT);
            steer(want, 0.035, 0.32);
            face(t.position(), 10.0F);
            double d = distanceTo(t), hd = t.position().subtract(position()).horizontalDistance();
            if (!getSensing().hasLineOfSight(t) || d > 22) return;
            if (gazeCooldown <= 0 && d < GAZE_RANGE - 2) startAttack(HarfangelAnims.REGARD, t);
            else if (gustCooldown <= 0 && d < GUST_RANGE - 1.5) startAttack(HarfangelAnims.BOURRASQUE, t);
            else if (diveCooldown <= 0 && hd > 2.5 && d < 12) startAttack(HarfangelAnims.PLONGEON, t);
        } else {
            if (home == null) home = position();
            if (--wanderTicks <= 0 || wander == null) {
                wanderTicks = 60 + random.nextInt(60);
                wander = home.add((random.nextDouble() - 0.5) * 16, 2 + random.nextDouble() * 4, (random.nextDouble() - 0.5) * 16);
            }
            steer(wander, 0.02, 0.2);
            if (getDeltaMovement().horizontalDistanceSqr() > 0.002) face(position().add(getDeltaMovement()), 6.0F);
        }
    }

    @Override
    protected void clientTick() {
        GlaceFamilyFx.harfangelTick(this);
    }

    @Override
    protected void clientDeathTick() {
        GlaceFamilyFx.deathFrost(this, 0.8);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return GlaceFamilyRegistry.SND_HARF_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return GlaceFamilyRegistry.SND_HARF_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return GlaceFamilyRegistry.SND_HARF_DEATH.get();
    }
}
