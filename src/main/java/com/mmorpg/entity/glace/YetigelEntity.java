package com.mmorpg.entity.glace;

import com.mmorpg.combat.RpgCombat;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.EnumSet;

/**
 * Yetigel : yeti de la famille des glaces. Lent et massif, il frappe fort a toutes les portees.
 * <ul>
 *   <li>Martelement (1 s, courte portee) : se dresse, poings joints au-dessus de la tete, et les abat devant lui (0,5 s) :
 *       degats et projection en l'air dans un cercle devant lui, plaque de verglas la ou les poings ont frappe.</li>
 *   <li>Lancer (1,7 s, longue portee 5 a 20 blocs) : plonge les mains dans la neige, arrache un bloc de glace, le hisse et le
 *       projette en cloche vers la cible (1,05 s) ; le bloc se fracasse (eclats autour) et laisse du verglas
 *       ({@link FrostShotEntity#BOULDER}). On l'evite en bougeant pendant qu'il le hisse.</li>
 *   <li>Bond ecrasant (2 s, moyenne portee 6 a 14 blocs) : s'accroupit en vibrant, bondit (0,7 s) et retombe pres de la cible
 *       (1,15 s) : choc au point d'impact et onde de givre qui s'elargit au sol ({@link FrostHazardEntity#FROST_RING}) ;
 *       on l'evite en sautant quand l'anneau arrive.</li>
 * </ul>
 */
public class YetigelEntity extends FrostCreature {
    private static final double POUND_RANGE = 3.0;
    private static final int LEAP_START = 14, LEAP_END = 23;
    private int poundCooldown = 10, throwCooldown = 50, leapCooldown = 80;
    private Vec3 leapFrom = Vec3.ZERO, leapTo = Vec3.ZERO;
    private double leapHeight;

    public YetigelEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "yetigel", YetigelAnims.LENGTH_TICKS, YetigelAnims.STRIKE_TICKS);
        this.xpReward = 14;
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(2, new HuntGoal());
        this.goalSelector.addGoal(6, new WaterAvoidingRandomStrollGoal(this, 0.6));
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 14.0F));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this).setAlertOthers(YetigelEntity.class));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    @Override
    public double showcaseDistance(int anim) {
        return anim == YetigelAnims.MARTELEMENT ? 2.6 : anim == YetigelAnims.BOND ? 7.0 : 7.0;
    }

    Vec3 ahead(float partial, double forward, double up) {
        float yaw = Mth.lerp(partial, this.yBodyRotO, this.yBodyRot) * Mth.DEG_TO_RAD;
        Vec3 p = this.getPosition(partial);
        return new Vec3(p.x - Mth.sin(yaw) * forward, p.y + up, p.z + Mth.cos(yaw) * forward);
    }

    /** Bouche (monde), au repos. */
    public Vec3 mouth(float partial) {
        return ahead(partial, 0.8, 2.15);
    }

    /** Cristaux des epaules (monde). */
    public Vec3 crystals(float partial) {
        return ahead(partial, 0.0, 2.45);
    }

    /** Bloc de glace tenu au-dessus de la tete (monde). */
    public Vec3 heldBlock(float partial) {
        return ahead(partial, 0.35, 3.3);
    }

    public boolean leaping() {
        int a = clientAttack();
        if (a != YetigelAnims.BOND) return false;
        float ms = animMillis(a);
        return ms > LEAP_START * 50 && ms < LEAP_END * 50;
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        if (anim == YetigelAnims.LANCER) {
            throwCooldown = 130 + random.nextInt(50);
            poundCooldown = Math.max(poundCooldown, 25);
            leapCooldown = Math.max(leapCooldown, 50);
        } else if (anim == YetigelAnims.BOND) {
            leapCooldown = 170 + random.nextInt(60);
            poundCooldown = Math.max(poundCooldown, 30);
            throwCooldown = Math.max(throwCooldown, 50);
            playSound(GlaceFamilyRegistry.SND_YETI_ROAR.get(), 1.6F, 0.95F + random.nextFloat() * 0.1F);
        } else {
            poundCooldown = 28 + random.nextInt(14);
        }
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        if (anim == YetigelAnims.LANCER && tick == 7) {                 // arrache le bloc de la neige
            playSound(GlaceFamilyRegistry.SND_YETI_RIP.get(), 1.2F, 0.9F + random.nextFloat() * 0.2F);
            Vec3 f = ahead(1.0F, 1.0, 0.1);
            level.sendParticles(GlaceFamilyRegistry.SNOW_PUFF.get(), f.x, f.y, f.z, 16, 0.5, 0.1, 0.5, 0.07);
            level.sendParticles(GlaceFamilyRegistry.ICE_SHARD.get(), f.x, f.y + 0.2, f.z, 10, 0.4, 0.1, 0.4, 0.12);
        }
        if (anim == YetigelAnims.BOND) {
            if (tick == LEAP_START - 1) aimLeap(level, target);
            if (tick == LEAP_START) {
                playSound(GlaceFamilyRegistry.SND_YETI_LEAP.get(), 1.3F, 0.95F + random.nextFloat() * 0.1F);
                level.sendParticles(GlaceFamilyRegistry.SNOW_PUFF.get(), getX(), getY() + 0.1, getZ(), 18, 0.6, 0.05, 0.6, 0.08);
            }
            if (tick >= LEAP_START && tick <= LEAP_END) fly(tick);
        }
        super.onAttackTick(level, anim, tick, target);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        if (attack == YetigelAnims.BOND) return attackTick < LEAP_START - 1 ? 10.0F : 0.0F;
        return beforeStrike ? 8.0F : 2.0F;
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == YetigelAnims.MARTELEMENT) pound(level);
        else if (anim == YetigelAnims.LANCER) hurl(level, target);
        else if (anim == YetigelAnims.BOND) land(level);
    }

    /** Les deux poings s'abattent : cercle de degats devant lui, verglas. */
    private void pound(ServerLevel level) {
        Vec3 f = ahead(1.0F, 1.7, 0.05);
        playSound(GlaceFamilyRegistry.SND_YETI_POUND.get(), 1.4F, 0.9F + random.nextFloat() * 0.15F);
        burst(level, f, 16, 0.5, 0.2);
        level.sendParticles(GlaceFamilyRegistry.ICE_SHARD.get(), f.x, f.y + 0.2, f.z, 14, 0.5, 0.1, 0.5, 0.15);
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new AABB(f, f).inflate(2.0, 1.5, 2.0), e -> canHurt(this, e))) {
            if (e.distanceToSqr(f.x, e.getY(), f.z) > 2.0 * 2.0 + e.getBbWidth()) continue;
            RpgCombat.mobHit(this, e, 1.3);
            Vec3 out = e.position().subtract(position()).multiply(1, 0, 1);
            out = out.lengthSqr() > 1.0E-4 ? out.normalize().scale(0.3) : Vec3.ZERO;
            e.push(out.x, 0.55, out.z);
            e.needsSync = true;
            FrostCreature.chill(e, 50, 1, this);
        }
        FrostHazardEntity h = new FrostHazardEntity(GlaceFamilyRegistry.FROST_HAZARD.get(), level);
        h.setup(this, FrostHazardEntity.ICE_PATCH, 1.8F, 80, 0.1);
        h.setPos(f.x, getY() + 0.02, f.z);
        level.addFreshEntity(h);
    }

    /** Projette le bloc en cloche vers la position (anticipee) de la cible. */
    private void hurl(ServerLevel level, @Nullable LivingEntity t) {
        playSound(GlaceFamilyRegistry.SND_YETI_THROW.get(), 1.3F, 0.9F + random.nextFloat() * 0.15F);
        Vec3 from = heldBlock(1.0F).add(Vec3.directionFromRotation(0, getYRot()).scale(0.5));
        Vec3 aim = t != null ? t.position().add(t.getDeltaMovement().multiply(6, 0, 6)) : ahead(1.0F, 10.0, 0.0);
        double dist = Math.sqrt(aim.subtract(from).horizontalDistanceSqr());
        int ticks = Mth.clamp((int) (dist * 1.3), 8, 24);
        FrostShotEntity shot = new FrostShotEntity(GlaceFamilyRegistry.FROST_SHOT.get(), level);
        shot.setup(this, FrostShotEntity.BOULDER, 1.4);
        shot.setPos(from.x, from.y, from.z);
        shot.setDeltaMovement(FrostShotEntity.lob(from, aim.add(0, 0.3, 0), ticks, FrostShotEntity.BOULDER_GRAVITY));
        level.addFreshEntity(shot);
    }

    private void aimLeap(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 aim = t != null ? t.position() : ahead(1.0F, 8.0, 0.0);
        Vec3 d = aim.subtract(position()).multiply(1, 0, 1);
        double dist = d.length();
        Vec3 dir = dist > 0.01 ? d.scale(1.0 / dist) : Vec3.directionFromRotation(0, getYRot());
        double go = Mth.clamp(dist - 1.4, 1.0, 14.0);
        Vec3 to = position().add(dir.scale(go));
        BlockHitResult down = level.clip(new ClipContext(to.add(0, 3.0, 0), to.add(0, -6.0, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this));
        leapFrom = position();
        leapTo = down.getType() == HitResult.Type.BLOCK ? down.getLocation() : new Vec3(to.x, getY(), to.z);
        leapHeight = 1.5 + go * 0.1;
        setYRot((float) (Mth.atan2(dir.z, dir.x) * Mth.RAD_TO_DEG) - 90.0F);
        yBodyRot = yHeadRot = getYRot();
    }

    /** Trajet du bond (scripte : marche aussi sans IA) ; parabole de leapFrom a leapTo. */
    private void fly(int tick) {
        double f = (tick - LEAP_START) / (double) (LEAP_END - LEAP_START);
        Vec3 want = leapFrom.lerp(leapTo, f).add(0, leapHeight * 4.0 * f * (1.0 - f), 0);
        move(MoverType.SELF, want.subtract(position()));
        setDeltaMovement(Vec3.ZERO);
        fallDistance = 0.0;
        needsSync = true;
    }

    /** Atterrissage : choc autour de lui et onde de givre. */
    private void land(ServerLevel level) {
        Vec3 c = position();
        playSound(GlaceFamilyRegistry.SND_YETI_POUND.get(), 1.6F, 0.75F);
        playSound(GlaceFamilyRegistry.SND_YETI_QUAKE.get(), 1.6F, 0.95F + random.nextFloat() * 0.1F);
        burst(level, ahead(1.0F, 0.9, 0.05), 24, 0.7, 0.26);
        level.sendParticles(GlaceFamilyRegistry.ICE_SHARD.get(), c.x, c.y + 0.3, c.z, 18, 0.8, 0.1, 0.8, 0.16);
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(1.6, 0.5, 1.6), e -> canHurt(this, e))) {
            RpgCombat.mobHit(this, e, 1.5);
            Vec3 out = e.position().subtract(c).multiply(1, 0, 1);
            out = out.lengthSqr() > 1.0E-4 ? out.normalize().scale(0.7) : Vec3.ZERO;
            e.push(out.x, 0.5, out.z);
            e.needsSync = true;
            FrostCreature.chill(e, 50, 1, this);
        }
        FrostHazardEntity h = new FrostHazardEntity(GlaceFamilyRegistry.FROST_HAZARD.get(), level);
        h.setup(this, FrostHazardEntity.FROST_RING, 7.0F, FrostHazardEntity.RING_TICKS + 14, 0.9);
        h.setPos(c.x, c.y + 0.02, c.z);
        level.addFreshEntity(h);
    }

    /** Gerbe de neige en couronne au ras du sol. */
    private void burst(ServerLevel level, Vec3 f, int n, double r0, double speed) {
        for (int i = 0; i < n; i++) {
            double a = i / (double) n * Math.PI * 2, s = speed * (0.8 + random.nextDouble() * 0.4);
            level.sendParticles(GlaceFamilyRegistry.SNOW_PUFF.get(), f.x + Math.cos(a) * r0, f.y + 0.1, f.z + Math.sin(a) * r0, 0,
                    Math.cos(a) * s, 0.05 + random.nextDouble() * 0.06, Math.sin(a) * s, 1.0);
        }
    }

    @Override
    public boolean causeFallDamage(double fallDistance, float multiplier, DamageSource source) {
        return busy() ? false : super.causeFallDamage(fallDistance, multiplier, source);
    }

    @Override
    protected void clientTick() {
        GlaceFamilyFx.yetigelTick(this);
    }

    @Override
    protected void clientDeathTick() {
        GlaceFamilyFx.deathFrost(this, 1.8);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return GlaceFamilyRegistry.SND_YETI_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return GlaceFamilyRegistry.SND_YETI_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return GlaceFamilyRegistry.SND_YETI_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(GlaceFamilyRegistry.SND_YETI_STEP.get(), 0.55F, 0.85F + random.nextFloat() * 0.2F);
    }

    // ------------------------------------------------------------------------------------------ IA

    @Override
    protected void serverTick(ServerLevel level) {
        if (poundCooldown > 0) poundCooldown--;
        if (throwCooldown > 0) throwCooldown--;
        if (leapCooldown > 0) leapCooldown--;
        if (isNoAi() && isAlive() && (busy() || !onGround())) travel(Vec3.ZERO);   // sans IA (vitrine), le moteur n'appelle pas travel
    }

    /** Approche ; martele au contact, bondit a moyenne distance, lance un bloc de loin. */
    private final class HuntGoal extends Goal {
        private int repath;

        HuntGoal() {
            this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
        }

        @Override
        public boolean canUse() {
            LivingEntity t = getTarget();
            return t != null && t.isAlive();
        }

        @Override
        public boolean requiresUpdateEveryTick() {
            return true;
        }

        @Override
        public void stop() {
            getNavigation().stop();
        }

        @Override
        public void tick() {
            LivingEntity t = getTarget();
            if (t == null || busy()) return;
            getLookControl().setLookAt(t, 30.0F, 30.0F);
            double d = distanceTo(t);
            boolean sees = getSensing().hasLineOfSight(t);
            if (d > 2.4 && --repath <= 0) {
                repath = 6;
                getNavigation().moveTo(t, 1.1);
            } else if (d <= 2.4) {
                getNavigation().stop();
            }
            if (!sees) return;
            if (leapCooldown <= 0 && d > 6.0 && d < 14.0 && onGround()) startAttack(YetigelAnims.BOND, t);
            else if (throwCooldown <= 0 && d > 5.0 && d < 20.0) startAttack(YetigelAnims.LANCER, t);
            else if (poundCooldown <= 0 && d < POUND_RANGE + 0.3) startAttack(YetigelAnims.MARTELEMENT, t);
        }
    }
}
