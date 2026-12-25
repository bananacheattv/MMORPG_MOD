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
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.EnumSet;

/**
 * Scorpios : scorpion squelette, cogneur cuirasse de la famille des squelettes du desert.
 * <ul>
 *   <li>Pinces (0,8 s) : arme ses pinces grandes ouvertes et les referme sur la cible (frappe 0,4 s) : degats et la cible,
 *       saisie, est fortement ralentie.</li>
 *   <li>Dard (1,2 s) : se cabre, la queue tremble en arriere (telegraphe), puis fouette par-dessus sa tete (0,65 s) :
 *       gros degats et poison jusqu'a 3,6 blocs devant lui.</li>
 *   <li>Venin (1,4 s) : la glande enfle et palpite, il crache un glob de venin en cloche (0,8 s) qui eclate en flaque
 *       toxique au sol (poison et lenteur tant qu'on reste dedans).</li>
 *   <li>Tourbillon (1,5 s) : s'ancre et pivote d'un tour complet, la queue deroulee balaie tout autour (0,75 s) : degats
 *       et forte projection de tous les ennemis a 3 blocs. Utilise quand il est encercle ou serre de pres.</li>
 * </ul>
 */
public class ScorpiosEntity extends BoneCreature {
    private static final double CLAW_RANGE = 2.6, STING_RANGE = 3.6, SPIN_RADIUS = 3.0;
    private int clawCooldown = 10, stingCooldown = 50, venomCooldown = 60, spinCooldown = 80;

    public ScorpiosEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "scorpios", ScorpiosAnims.LENGTH_TICKS, ScorpiosAnims.STRIKE_TICKS);
        this.xpReward = 10;
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(2, new HuntGoal());
        this.goalSelector.addGoal(6, new WaterAvoidingRandomStrollGoal(this, 0.6));
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 12.0F));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    private Vec3 forward(float partial) {
        float yaw = Mth.lerp(partial, this.yBodyRotO, this.yBodyRot) * Mth.DEG_TO_RAD;
        return new Vec3(-Mth.sin(yaw), 0, Mth.cos(yaw));
    }

    /** Glande a venin au bout de la queue (monde) ; striking : queue rabattue vers l'avant (crachat, coup de dard). */
    public Vec3 tailTip(float partial, boolean striking) {
        Vec3 p = this.getPosition(partial), f = forward(partial);
        return striking ? p.add(f.scale(0.35)).add(0, 1.0, 0) : p.add(f.scale(-0.2)).add(0, 1.05, 0);
    }

    /** Entre les deux pinces (monde). */
    public Vec3 clawPoint(float partial) {
        return this.getPosition(partial).add(forward(partial).scale(1.25)).add(0, 0.33, 0);
    }

    /** Coeur d'ame dans la cage ventrale (monde). */
    public Vec3 soulCore(float partial) {
        return this.getPosition(partial).add(forward(partial).scale(-0.1)).add(0, 0.35, 0);
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case ScorpiosAnims.DARD -> {
                stingCooldown = 90 + random.nextInt(40);
                clawCooldown = Math.max(clawCooldown, 20);
                playSound(DesertFamilyRegistry.SND_SCORP_HURT.get(), 0.9F, 0.7F);
            }
            case ScorpiosAnims.VENIN -> {
                venomCooldown = 140 + random.nextInt(60);
                clawCooldown = Math.max(clawCooldown, 20);
                playSound(DesertFamilyRegistry.SND_SCORP_CHARGE.get(), 1.1F, 1.0F);
            }
            case ScorpiosAnims.TOURBILLON -> {
                spinCooldown = 200 + random.nextInt(60);
                clawCooldown = Math.max(clawCooldown, 25);
                stingCooldown = Math.max(stingCooldown, 30);
            }
            default -> clawCooldown = 22 + random.nextInt(12);
        }
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        if (anim == ScorpiosAnims.TOURBILLON && tick == 8) playSound(DesertFamilyRegistry.SND_SCORP_SPIN.get(), 1.4F, 1.0F);
        if (anim == ScorpiosAnims.TOURBILLON && tick > 8 && tick < 20 && tick % 3 == 0) sweepSand(level, tick);
        super.onAttackTick(level, anim, tick, target);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return attack == ScorpiosAnims.TOURBILLON ? 0.0F : beforeStrike ? 8.0F : 3.0F;
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case ScorpiosAnims.PINCES -> claws(level, target);
            case ScorpiosAnims.DARD -> sting(level, target);
            case ScorpiosAnims.VENIN -> spit(level, target);
            case ScorpiosAnims.TOURBILLON -> spin(level);
            default -> {
            }
        }
    }

    private void claws(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 c = clawPoint(1.0F);
        playSound(DesertFamilyRegistry.SND_SCORP_CLAWS.get(), 1.1F, 0.9F + random.nextFloat() * 0.2F);
        level.sendParticles(DesertFamilyRegistry.BONE_CHIP.get(), c.x, c.y, c.z, 3, 0.15, 0.1, 0.15, 0.05);
        if (t == null || distanceTo(t) > CLAW_RANGE + 0.3 || !canHurt(this, t)) return;
        RpgCombat.mobHit(this, t, 1.0);
        t.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 30, 2), this);
        level.sendParticles(DesertFamilyRegistry.SOUL_WISP.get(), t.getX(), t.getY() + t.getBbHeight() * 0.5, t.getZ(), 6, 0.2, 0.2, 0.2, 0.03);
    }

    private void sting(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 f = forward(1.0F), hit = position().add(f.scale(1.6)).add(0, 0.6, 0);
        playSound(DesertFamilyRegistry.SND_SCORP_STING.get(), 1.3F, 0.95F + random.nextFloat() * 0.1F);
        level.sendParticles(DesertFamilyRegistry.VENOM_DROP.get(), hit.x, hit.y + 0.3, hit.z, 8, 0.2, 0.1, 0.2, 0.08);
        level.sendParticles(DesertFamilyRegistry.SAND_PUFF.get(), hit.x, getY() + 0.1, hit.z, 6, 0.3, 0.02, 0.3, 0.03);
        if (t == null || !canHurt(this, t)) return;
        Vec3 to = t.position().subtract(position());
        if (to.horizontalDistance() > STING_RANGE || to.horizontalDistance() > 1.0 && to.multiply(1, 0, 1).normalize().dot(f) < 0.5) return;
        RpgCombat.mobHit(this, t, 1.4);
        t.addEffect(new MobEffectInstance(MobEffects.POISON, 80, 1), this);
        level.sendParticles(DesertFamilyRegistry.VENOM_DROP.get(), t.getX(), t.getY() + t.getBbHeight() * 0.6, t.getZ(), 10, 0.2, 0.2, 0.2, 0.06);
    }

    private void spit(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 from = tailTip(1.0F, true);
        Vec3 aim = t != null ? t.position().add(t.getDeltaMovement().multiply(6, 0, 6)) : position().add(forward(1.0F).scale(8));
        double dx = aim.x - from.x, dz = aim.z - from.z, dist = Math.sqrt(dx * dx + dz * dz);
        double g = BoneShotEntity.VENOM_GRAVITY, time = Mth.clamp(dist * 1.6, 10.0, 24.0);
        BoneShotEntity s = new BoneShotEntity(DesertFamilyRegistry.BONE_SHOT.get(), level);
        s.setup(this, BoneShotEntity.VENOM, 0.6);
        s.setPos(from.x, from.y, from.z);
        s.setDeltaMovement(dx / time, (aim.y - from.y) / time + 0.5 * g * time, dz / time);
        level.addFreshEntity(s);
        playSound(DesertFamilyRegistry.SND_SCORP_SPIT.get(), 1.2F, 0.95F + random.nextFloat() * 0.1F);
        level.sendParticles(DesertFamilyRegistry.VENOM_DROP.get(), from.x, from.y, from.z, 6, 0.1, 0.1, 0.1, 0.05);
    }

    private void spin(ServerLevel level) {
        for (int i = 0; i < 32; i++) {                          // couronne de sable balayee par la queue
            double a = i / 32.0 * Math.PI * 2, s = 0.22 + random.nextDouble() * 0.1;
            level.sendParticles(DesertFamilyRegistry.SAND_PUFF.get(), getX() + Math.cos(a) * 1.6, getY() + 0.15, getZ() + Math.sin(a) * 1.6, 0,
                    Math.cos(a) * s, 0.06 + random.nextDouble() * 0.05, Math.sin(a) * s, 1.0);
        }
        level.sendParticles(DesertFamilyRegistry.BONE_CHIP.get(), getX(), getY() + 0.3, getZ(), 6, 0.8, 0.1, 0.8, 0.1);
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(SPIN_RADIUS), e -> canHurt(this, e))) {
            Vec3 out = e.position().subtract(position()).multiply(1, 0, 1);
            if (out.length() > SPIN_RADIUS + e.getBbWidth() * 0.5 || e.getY() > getY() + 1.6) continue;
            RpgCombat.mobHit(this, e, 1.1);
            out = out.lengthSqr() > 1.0E-4 ? out.normalize() : forward(1.0F);
            e.push(out.x * 0.9, 0.35, out.z * 0.9);
            e.needsSync = true;
        }
    }

    private void sweepSand(ServerLevel level, int tick) {
        double a = (getYRot() + 90 - (tick - 9) * 30.0) * Mth.DEG_TO_RAD;           // la queue balaie un tour
        double x = getX() + Math.cos(a) * 1.5, z = getZ() + Math.sin(a) * 1.5;
        level.sendParticles(DesertFamilyRegistry.SAND_PUFF.get(), x, getY() + 0.1, z, 4, 0.2, 0.05, 0.2, 0.04);
    }

    @Override
    protected void clientTick() {
        DesertFamilyFx.scorpiosTick(this);
    }

    @Override
    protected void clientDeathTick() {
        DesertFamilyFx.scorpiosDeath(this);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return DesertFamilyRegistry.SND_SCORP_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return DesertFamilyRegistry.SND_SCORP_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return DesertFamilyRegistry.SND_SCORP_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(DesertFamilyRegistry.SND_SCORP_STEP.get(), 0.35F, 0.9F + random.nextFloat() * 0.25F);
    }

    // ------------------------------------------------------------------------------------------ IA

    @Override
    protected void serverTick(ServerLevel level) {
        if (clawCooldown > 0) clawCooldown--;
        if (stingCooldown > 0) stingCooldown--;
        if (venomCooldown > 0) venomCooldown--;
        if (spinCooldown > 0) spinCooldown--;
    }

    /** Avance sur la cible ; pinces au contact, dard a courte portee, venin de loin, tourbillon quand on le serre. */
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
            if (d > 2.0 && --repath <= 0) {
                repath = 6;
                getNavigation().moveTo(t, 1.1);
            } else if (d <= 2.0) {
                getNavigation().stop();
            }
            if (!sees) return;
            int crowd = level().getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(SPIN_RADIUS),
                    e -> canHurt(ScorpiosEntity.this, e)).size();
            if (spinCooldown <= 0 && (crowd >= 2 || d < 1.8)) startAttack(ScorpiosAnims.TOURBILLON, t);
            else if (venomCooldown <= 0 && d > 4.5 && d < 13.0) startAttack(ScorpiosAnims.VENIN, t);
            else if (stingCooldown <= 0 && d < STING_RANGE && d > 1.2) startAttack(ScorpiosAnims.DARD, t);
            else if (clawCooldown <= 0 && d < CLAW_RANGE) startAttack(ScorpiosAnims.PINCES, t);
        }
    }
}
