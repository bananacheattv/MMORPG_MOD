package com.mmorpg.entity.glace;

import com.mmorpg.combat.RpgCombat;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.EnumSet;
import java.util.HashSet;
import java.util.Set;

/**
 * Cervigel : cerf de givre de la famille des glaces. Garde ses distances et choisit son attaque selon la portee.
 * <ul>
 *   <li>Coup de bois (0,9 s, courte portee) : baisse la ramure et balaie en arc devant lui (frappe a 0,45 s), rejette de cote.</li>
 *   <li>Charge (2,2 s, moyenne portee 5 a 13 blocs) : gratte deux fois le sol tete baissee (telegraphe), puis fonce en ligne
 *       droite dans la direction visee (de 0,75 a 1,75 s) ; renverse et glace ce qu'il percute, s'arrete au-dela de la cible ou
 *       contre un mur. On l'evite en sortant de l'axe pendant qu'il gratte le sol.</li>
 *   <li>Ruade de givre (1,8 s, longue portee jusqu'a 10 blocs) : se cabre en bramant, abat ses sabots (0,95 s) : petite onde
 *       sous les sabots et une ligne de pics de glace file vers la cible ({@link FrostHazardEntity#SPIKE_LINE}).</li>
 * </ul>
 */
public class CervigelEntity extends FrostCreature {
    private static final double SWEEP_RANGE = 3.0;
    private static final int RUN_START = 15, RUN_END = 35;
    private int sweepCooldown = 10, chargeCooldown = 60, rearCooldown = 50;
    private @Nullable Vec3 runDir;
    private double runLeft;
    private final Set<Integer> rammed = new HashSet<>();

    public CervigelEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "cervigel", CervigelAnims.LENGTH_TICKS, CervigelAnims.STRIKE_TICKS);
        this.xpReward = 10;
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(2, new HuntGoal());
        this.goalSelector.addGoal(6, new WaterAvoidingRandomStrollGoal(this, 0.6));
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 14.0F));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this).setAlertOthers(CervigelEntity.class));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    private Vec3 ahead(float partial, double forward, double up) {
        float yaw = Mth.lerp(partial, this.yBodyRotO, this.yBodyRot) * Mth.DEG_TO_RAD;
        Vec3 p = this.getPosition(partial);
        return new Vec3(p.x - Mth.sin(yaw) * forward, p.y + up, p.z + Mth.cos(yaw) * forward);
    }

    /** Naseaux (monde), au bout du museau au repos. */
    public Vec3 muzzle(float partial) {
        return ahead(partial, 1.08, 1.5);
    }

    /** Milieu de la ramure (monde). */
    public Vec3 antlers(float partial) {
        return ahead(partial, 0.6, 2.35);
    }

    /** Cristaux du dos (monde). */
    public Vec3 crystals(float partial) {
        return ahead(partial, 0.25, 1.35);
    }

    public boolean running() {
        int a = clientAttack();
        if (a != CervigelAnims.CHARGE) return false;
        float ms = animMillis(a);
        return ms > RUN_START * 50 && ms < RUN_END * 50;
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        if (anim == CervigelAnims.CHARGE) {
            chargeCooldown = 150 + random.nextInt(60);
            sweepCooldown = Math.max(sweepCooldown, 30);
            rearCooldown = Math.max(rearCooldown, 40);
            runDir = null;
            rammed.clear();
        } else if (anim == CervigelAnims.RUADE) {
            rearCooldown = 170 + random.nextInt(60);
            sweepCooldown = Math.max(sweepCooldown, 30);
            chargeCooldown = Math.max(chargeCooldown, 50);
            playSound(GlaceFamilyRegistry.SND_CERF_REAR.get(), 1.2F, 0.95F + random.nextFloat() * 0.1F);
        } else {
            sweepCooldown = 22 + random.nextInt(12);
        }
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        if (anim == CervigelAnims.CHARGE) {
            if (tick == 3 || tick == 9) {
                playSound(GlaceFamilyRegistry.SND_CERF_PAW.get(), 1.0F, 0.9F + random.nextFloat() * 0.2F);
                Vec3 f = ahead(1.0F, 0.5, 0.05);
                level.sendParticles(GlaceFamilyRegistry.SNOW_PUFF.get(), f.x, f.y, f.z, 6, 0.15, 0.02, 0.15, 0.04);
            }
            if (tick == RUN_START - 1) aimRun(target);
            if (tick >= RUN_START && tick < RUN_END && runDir != null) run(level);
            if (tick == RUN_END) setDeltaMovement(getDeltaMovement().multiply(0.25, 1.0, 0.25));
            return;
        }
        if (anim == CervigelAnims.RUADE && tick == 10) playSound(GlaceFamilyRegistry.SND_CERF_BELL.get(), 1.6F, 0.95F + random.nextFloat() * 0.1F);
        super.onAttackTick(level, anim, tick, target);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        if (attack == CervigelAnims.CHARGE) return attackTick < RUN_START - 1 ? 10.0F : 0.0F;
        return beforeStrike ? 10.0F : 2.0F;
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == CervigelAnims.COUP_BOIS) sweep(level, target);
        else if (anim == CervigelAnims.RUADE) stomp(level, target);
    }

    /** Balayage en arc (cone de 140 degres devant lui). */
    private void sweep(ServerLevel level, @Nullable LivingEntity t) {
        playSound(GlaceFamilyRegistry.SND_CERF_ANTLERS.get(), 1.0F, 0.9F + random.nextFloat() * 0.2F);
        Vec3 a = antlers(1.0F);
        level.sendParticles(GlaceFamilyRegistry.FROST_SPARK.get(), a.x, a.y - 0.6, a.z, 8, 0.6, 0.3, 0.6, 0.05);
        Vec3 fwd = Vec3.directionFromRotation(0, getYRot());
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(SWEEP_RANGE, 1.0, SWEEP_RANGE), e -> canHurt(this, e))) {
            Vec3 d = e.position().subtract(position()).multiply(1, 0, 1);
            double dist = d.length();
            if (dist > SWEEP_RANGE + e.getBbWidth() * 0.5 || dist > 0.3 && d.normalize().dot(fwd) < -0.35) continue;
            RpgCombat.mobHit(this, e, 1.0);
            Vec3 side = new Vec3(-fwd.z, 0, fwd.x).scale(-0.6).add(fwd.scale(0.3));
            e.push(side.x, 0.25, side.z);
            e.needsSync = true;
            FrostCreature.chill(e, 30, 0, this);
            level.sendParticles(GlaceFamilyRegistry.ICE_SHARD.get(), e.getX(), e.getY() + e.getBbHeight() * 0.6, e.getZ(), 5, 0.2, 0.2, 0.2, 0.08);
        }
    }

    private void aimRun(@Nullable LivingEntity t) {
        Vec3 aim = t != null ? t.position() : position().add(Vec3.directionFromRotation(0, getYRot()).scale(8));
        Vec3 d = aim.subtract(position()).multiply(1, 0, 1);
        double dist = d.length();
        runDir = dist > 0.01 ? d.scale(1.0 / dist) : Vec3.directionFromRotation(0, getYRot());
        runLeft = Mth.clamp(dist + 1.5, 4.0, 13.0);
        setYRot((float) (Mth.atan2(runDir.z, runDir.x) * Mth.RAD_TO_DEG) - 90.0F);
        yBodyRot = yHeadRot = getYRot();
    }

    private void run(ServerLevel level) {
        if (attackTick == RUN_START) playSound(GlaceFamilyRegistry.SND_CERF_CHARGE.get(), 1.4F, 0.95F + random.nextFloat() * 0.1F);
        if (runLeft <= 0.0 || attackTick > RUN_START + 2 && horizontalCollision) {
            if (horizontalCollision && runLeft > 0.0) {               // percute un mur : gerbe de glace
                Vec3 f = ahead(1.0F, 0.9, 1.0);
                level.sendParticles(GlaceFamilyRegistry.ICE_SHARD.get(), f.x, f.y, f.z, 10, 0.3, 0.3, 0.3, 0.12);
                playSound(GlaceFamilyRegistry.SND_CERF_RAM.get(), 1.2F, 0.8F);
            }
            runLeft = 0.0;
            setDeltaMovement(getDeltaMovement().multiply(0.3, 1.0, 0.3));
            return;
        }
        double speed = 0.62;
        runLeft -= speed;
        setDeltaMovement(runDir.x * speed, getDeltaMovement().y, runDir.z * speed);
        needsSync = true;
        if (attackTick % 3 == 0) {
            playStepSound(blockPosition(), level.getBlockState(blockPosition().below()));
        }
        Vec3 front = position().add(runDir.scale(0.9));
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(0.6, 0.2, 0.6).move(runDir.scale(0.6)), e -> canHurt(this, e))) {
            if (!rammed.add(e.getId())) continue;
            RpgCombat.mobHit(this, e, 1.4);
            Vec3 side = e.position().subtract(front).multiply(1, 0, 1);
            Vec3 k = runDir.scale(1.1).add(side.lengthSqr() > 1.0E-4 ? side.normalize().scale(0.4) : Vec3.ZERO);
            e.push(k.x, 0.45, k.z);
            e.needsSync = true;
            FrostCreature.chill(e, 50, 1, this);
            playSound(GlaceFamilyRegistry.SND_CERF_RAM.get(), 1.3F, 0.9F + random.nextFloat() * 0.2F);
            level.sendParticles(GlaceFamilyRegistry.ICE_SHARD.get(), e.getX(), e.getY() + e.getBbHeight() * 0.5, e.getZ(), 10, 0.25, 0.25, 0.25, 0.12);
            level.sendParticles(GlaceFamilyRegistry.SNOW_PUFF.get(), e.getX(), e.getY() + 0.3, e.getZ(), 8, 0.3, 0.2, 0.3, 0.05);
        }
    }

    /** Les sabots retombent : onde sous les sabots, ligne de pics vers la cible. */
    private void stomp(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 f = ahead(1.0F, 0.85, 0.05);
        for (int i = 0; i < 18; i++) {                        // gerbe de neige en couronne
            double a = i / 18.0 * Math.PI * 2, s = 0.18 + random.nextDouble() * 0.08;
            level.sendParticles(GlaceFamilyRegistry.SNOW_PUFF.get(), f.x + Math.cos(a) * 0.4, f.y + 0.1, f.z + Math.sin(a) * 0.4, 0,
                    Math.cos(a) * s, 0.06 + random.nextDouble() * 0.05, Math.sin(a) * s, 1.0);
        }
        level.sendParticles(GlaceFamilyRegistry.ICE_SHARD.get(), f.x, f.y + 0.2, f.z, 8, 0.4, 0.05, 0.4, 0.1);
        playSound(GlaceFamilyRegistry.SND_CERF_RAM.get(), 1.0F, 0.7F);
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new net.minecraft.world.phys.AABB(f, f).inflate(1.8, 1.0, 1.8), e -> canHurt(this, e))) {
            if (e.distanceToSqr(f) > 1.8 * 1.8 + 1.0) continue;
            RpgCombat.mobHit(this, e, 0.7);
            e.push(0, 0.3, 0);
            e.needsSync = true;
        }
        float yaw = getYRot();
        if (t != null) yaw = (float) (Mth.atan2(t.getZ() - getZ(), t.getX() - getX()) * Mth.RAD_TO_DEG) - 90.0F;
        FrostHazardEntity h = new FrostHazardEntity(GlaceFamilyRegistry.FROST_HAZARD.get(), level);
        h.setupLine(this, yaw, 10.0F, 1.1);
        h.setPos(getX(), getY() + 0.02, getZ());
        level.addFreshEntity(h);
    }

    @Override
    protected void clientTick() {
        GlaceFamilyFx.cervigelTick(this);
    }

    @Override
    protected void clientDeathTick() {
        GlaceFamilyFx.deathFrost(this, 1.2);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return GlaceFamilyRegistry.SND_CERF_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return GlaceFamilyRegistry.SND_CERF_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return GlaceFamilyRegistry.SND_CERF_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(GlaceFamilyRegistry.SND_CERF_STEP.get(), 0.4F, 0.9F + random.nextFloat() * 0.25F);
    }

    // ------------------------------------------------------------------------------------------ IA

    @Override
    protected void serverTick(ServerLevel level) {
        if (sweepCooldown > 0) sweepCooldown--;
        if (chargeCooldown > 0) chargeCooldown--;
        if (rearCooldown > 0) rearCooldown--;
        if (isNoAi() && isAlive() && (busy() || !onGround())) travel(Vec3.ZERO);   // sans IA (vitrine), le moteur n'appelle pas travel
    }

    /** Approche ; balaie au contact, charge a moyenne distance, ruade de loin. */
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
            if (d > 2.2 && --repath <= 0) {
                repath = 6;
                getNavigation().moveTo(t, 1.15);
            } else if (d <= 2.2) {
                getNavigation().stop();
            }
            if (!sees) return;
            if (chargeCooldown <= 0 && d > 5.0 && d < 13.0 && onGround()) startAttack(CervigelAnims.CHARGE, t);
            else if (rearCooldown <= 0 && d > 3.5 && d < 10.0) startAttack(CervigelAnims.RUADE, t);
            else if (sweepCooldown <= 0 && d < SWEEP_RANGE + 0.3) startAttack(CervigelAnims.COUP_BOIS, t);
        }
    }
}
