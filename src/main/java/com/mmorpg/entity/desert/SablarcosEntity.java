package com.mmorpg.entity.desert;

import com.mmorpg.combat.RpgCombat;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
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
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.EnumSet;

/**
 * Sablarcos : archer squelette des dunes. Garde sa cible entre 6 et 13 blocs et tourne autour d'elle.
 * <ul>
 *   <li>Tir (1,1 s) : encoche, bande, lache une fleche d'os rapide (frappe a 0,55 s).</li>
 *   <li>Volee (1,9 s) : vise le ciel ; a 1,05 s les fleches montent et une cible s'allume au sol sous le joueur (la ou il
 *       va) : 1 s plus tard la pluie de fleches s'abat dans le cercle.</li>
 *   <li>Fleche d'ame (2,0 s) : genou a terre, bande longtemps en tremblant pendant que l'ame afflue sur la pointe ; a
 *       1,3 s la fleche percante part en ligne droite, traverse tout et repousse.</li>
 *   <li>Jet de sable (0,9 s) : si on l'approche, balaie le sable vers l'avant (aveugle et ralentit dans un cone) puis
 *       saute en arriere pour reprendre ses distances.</li>
 * </ul>
 */
public class SablarcosEntity extends BoneCreature {
    private static final double MIN_RANGE = 6.0, MAX_RANGE = 13.0;
    private int shotCooldown = 20, volleyCooldown = 60, pierceCooldown = 100, sandCooldown = 0;
    private int strafeTicks;
    private boolean strafeLeft, hopping;

    public SablarcosEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "sablarcos", SablarcosAnims.LENGTH_TICKS, SablarcosAnims.STRIKE_TICKS);
        this.xpReward = 9;
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(2, new ArcherGoal());
        this.goalSelector.addGoal(6, new WaterAvoidingRandomStrollGoal(this, 0.8));
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 14.0F));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    /** Point de depart des fleches (monde) : devant le buste, a hauteur de la corde tiree. */
    public Vec3 bowPoint(float partial, boolean kneeling) {
        float yaw = Mth.lerp(partial, this.yBodyRotO, this.yBodyRot) * Mth.DEG_TO_RAD;
        Vec3 p = this.getPosition(partial);
        return new Vec3(p.x - Mth.sin(yaw) * 0.75, p.y + (kneeling ? 1.15 : 1.45), p.z + Mth.cos(yaw) * 0.75);
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case SablarcosAnims.VOLEE -> {
                volleyCooldown = 160 + random.nextInt(60);
                shotCooldown = Math.max(shotCooldown, 25);
                playSound(DesertFamilyRegistry.SND_ARCHER_DRAW.get(), 1.0F, 0.85F);
            }
            case SablarcosAnims.PERCANTE -> {
                pierceCooldown = 200 + random.nextInt(60);
                shotCooldown = Math.max(shotCooldown, 30);
                playSound(DesertFamilyRegistry.SND_ARCHER_CHARGE.get(), 1.3F, 1.0F);
            }
            case SablarcosAnims.SABLE -> {
                sandCooldown = 120 + random.nextInt(40);
                hopping = false;
            }
            default -> {
                shotCooldown = 30 + random.nextInt(15);
                playSound(DesertFamilyRegistry.SND_ARCHER_DRAW.get(), 0.9F, 1.0F + random.nextFloat() * 0.15F);
            }
        }
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        if (anim == SablarcosAnims.SABLE && tick == strikeTick(anim) + 2) hopBack(target);
        super.onAttackTick(level, anim, tick, target);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return hopping ? 0.0F : beforeStrike ? 10.0F : 3.0F;
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case SablarcosAnims.TIR -> arrow(level, target);
            case SablarcosAnims.VOLEE -> volley(level, target);
            case SablarcosAnims.PERCANTE -> pierce(level, target);
            case SablarcosAnims.SABLE -> sand(level);
            default -> {
            }
        }
    }

    private Vec3 aimAt(@Nullable LivingEntity t, Vec3 from) {
        return t != null ? t.position().add(0, t.getBbHeight() * 0.55, 0) : from.add(Vec3.directionFromRotation(0, getYRot()).scale(10));
    }

    private void arrow(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 from = bowPoint(1.0F, false);
        Vec3 aim = aimAt(t, from);
        double dx = aim.x - from.x, dz = aim.z - from.z, dist = Math.max(0.5, Math.sqrt(dx * dx + dz * dz));
        double speed = 1.5, time = Math.max(2, dist / speed), g = 0.012;
        BoneShotEntity s = new BoneShotEntity(DesertFamilyRegistry.BONE_SHOT.get(), level);
        s.setup(this, BoneShotEntity.ARROW, 0.7);
        s.setPos(from.x, from.y, from.z);
        s.setDeltaMovement(dx / dist * speed, (aim.y - from.y) / time + 0.5 * g * time, dz / dist * speed);
        level.addFreshEntity(s);
        playSound(DesertFamilyRegistry.SND_ARCHER_SHOT.get(), 1.0F, 0.95F + random.nextFloat() * 0.1F);
    }

    private void volley(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 from = bowPoint(1.0F, false).add(0, 0.4, 0);
        for (int i = 0; i < 3; i++) {
            BoneShotEntity s = new BoneShotEntity(DesertFamilyRegistry.BONE_SHOT.get(), level);
            s.setup(this, BoneShotEntity.VOLLEY, 0.0);
            s.setPos(from.x, from.y, from.z);
            s.setDeltaMovement((random.nextDouble() - 0.5) * 0.15, 1.6, (random.nextDouble() - 0.5) * 0.15);
            level.addFreshEntity(s);
        }
        playSound(DesertFamilyRegistry.SND_ARCHER_VOLLEY.get(), 1.3F, 1.0F);
        Vec3 at = t != null ? t.position().add(t.getDeltaMovement().multiply(12, 0, 12)) : position().add(Vec3.directionFromRotation(0, getYRot()).scale(8));
        BlockHitResult down = level.clip(new ClipContext(at.add(0, 2.0, 0), at.add(0, -6.0, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this));
        double y = down.getType() == HitResult.Type.BLOCK ? down.getLocation().y : at.y;
        BoneHazardEntity h = new BoneHazardEntity(DesertFamilyRegistry.BONE_HAZARD.get(), level);
        h.setup(this, BoneHazardEntity.ARROW_RAIN, 2.6F, BoneHazardEntity.RAIN_HIT + 16, 1.0);
        h.setPos(at.x, y + 0.02, at.z);
        level.addFreshEntity(h);
    }

    private void pierce(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 from = bowPoint(1.0F, true);
        Vec3 dir = aimAt(t, from).subtract(from).normalize();
        BoneShotEntity s = new BoneShotEntity(DesertFamilyRegistry.BONE_SHOT.get(), level);
        s.setup(this, BoneShotEntity.SOUL_ARROW, 1.5);
        s.setPos(from.x, from.y, from.z);
        s.setDeltaMovement(dir.scale(1.7));
        level.addFreshEntity(s);
        playSound(DesertFamilyRegistry.SND_ARCHER_PIERCE.get(), 1.6F, 1.0F);
        level.sendParticles(DesertFamilyRegistry.SOUL_WISP.get(), from.x, from.y, from.z, 14, 0.15, 0.15, 0.15, 0.08);
        setDeltaMovement(getDeltaMovement().add(dir.multiply(-0.35, 0, -0.35)));
    }

    private void sand(ServerLevel level) {
        Vec3 fwd = Vec3.directionFromRotation(0, getYRot());
        playSound(DesertFamilyRegistry.SND_ARCHER_SAND.get(), 1.2F, 1.0F + random.nextFloat() * 0.1F);
        for (int i = 0; i < 30; i++) {                     // eventail de sable
            double a = (random.nextDouble() - 0.5) * 1.3, s = 0.25 + random.nextDouble() * 0.25;
            Vec3 d = fwd.yRot((float) a);
            level.sendParticles(DesertFamilyRegistry.SAND_PUFF.get(), getX() + d.x * 0.6, getY() + 0.3, getZ() + d.z * 0.6, 0,
                    d.x * s, 0.06 + random.nextDouble() * 0.1, d.z * s, 1.0);
        }
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(4.5), e -> canHurt(this, e))) {
            Vec3 to = e.position().subtract(position());
            double d = to.horizontalDistance();
            if (d > 4.5 || d < 1.0E-3 || to.multiply(1, 0, 1).normalize().dot(fwd) < 0.55) continue;
            RpgCombat.mobHit(this, e, 0.3);
            e.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 50, 0), this);
            e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 40, 0), this);
        }
    }

    private void hopBack(@Nullable LivingEntity t) {
        Vec3 away = t != null ? position().subtract(t.position()).multiply(1, 0, 1) : Vec3.directionFromRotation(0, getYRot()).scale(-1);
        away = away.lengthSqr() > 1.0E-4 ? away.normalize() : Vec3.directionFromRotation(0, getYRot()).scale(-1);
        setDeltaMovement(away.x * 0.85, 0.42, away.z * 0.85);
        needsSync = true;
        hopping = true;
    }

    @Override
    protected void clientTick() {
        DesertFamilyFx.sablarcosTick(this);
    }

    @Override
    protected void clientDeathTick() {
        DesertFamilyFx.sablarcosDeath(this);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return DesertFamilyRegistry.SND_ARCHER_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return DesertFamilyRegistry.SND_ARCHER_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return DesertFamilyRegistry.SND_ARCHER_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(DesertFamilyRegistry.SND_ARCHER_STEP.get(), 0.4F, 0.9F + random.nextFloat() * 0.2F);
    }

    // ------------------------------------------------------------------------------------------ IA

    @Override
    protected void serverTick(ServerLevel level) {
        if (shotCooldown > 0) shotCooldown--;
        if (volleyCooldown > 0) volleyCooldown--;
        if (pierceCooldown > 0) pierceCooldown--;
        if (sandCooldown > 0) sandCooldown--;
        if (!busy()) hopping = false;
        if (isNoAi() && isAlive() && (hopping || !onGround())) travel(Vec3.ZERO);   // sans IA (vitrine), le moteur n'appelle pas travel
    }

    /** Garde la cible a distance de tir, tourne autour d'elle et choisit le tir selon la distance. */
    private final class ArcherGoal extends Goal {
        ArcherGoal() {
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
            double d = distanceTo(t);
            boolean sees = getSensing().hasLineOfSight(t);
            getLookControl().setLookAt(t, 30.0F, 30.0F);
            if (d < 3.2 && sandCooldown <= 0 && sees) {
                startAttack(SablarcosAnims.SABLE, t);
                return;
            }
            if (d > MAX_RANGE || !sees) {
                getNavigation().moveTo(t, 1.0);
            } else if (d < MIN_RANGE) {
                Vec3 away = position().subtract(t.position()).normalize().scale(5.0).add(position());
                getNavigation().moveTo(away.x, away.y, away.z, 1.2);
            } else {
                getNavigation().stop();
                if (--strafeTicks <= 0) {
                    strafeTicks = 40 + random.nextInt(40);
                    strafeLeft = random.nextBoolean();
                }
                getMoveControl().strafe(0.0F, strafeLeft ? 0.4F : -0.4F);
            }
            if (!sees || d > MAX_RANGE + 3) return;
            if (pierceCooldown <= 0 && d > 7.0) startAttack(SablarcosAnims.PERCANTE, t);
            else if (volleyCooldown <= 0 && d > 5.0) startAttack(SablarcosAnims.VOLEE, t);
            else if (shotCooldown <= 0) startAttack(SablarcosAnims.TIR, t);
        }
    }
}
