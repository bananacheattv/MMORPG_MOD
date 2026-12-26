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
 * Embaumos : pretre embaumeur squelette, soutien de la famille des squelettes du desert. Reste a mi-distance.
 * <ul>
 *   <li>Crochet (0,9 s) : abat sa crosse devant lui (0,45 s) et le crochet ramene la cible vers lui.</li>
 *   <li>Bandelettes (1,2 s) : les bandelettes de son bras fusent (0,6 s) et entravent la cible touchee (presque immobile).</li>
 *   <li>Vase canope (1,3 s) : lance un vase en cloche (0,75 s) qui eclate en nuage de poussiere maudite au sol
 *       (fletrissure et faiblesse tant qu'on y reste).</li>
 *   <li>Rituel (2,2 s) : plante sa crosse, un cercle de glyphes s'embrase sous lui ; au paroxysme (1,2 s) il soigne et
 *       protege tous les squelettes du desert proches (lui compris). Utilise quand un allie ou lui-meme est blesse.</li>
 * </ul>
 */
public class EmbaumosEntity extends BoneCreature {
    private static final double MIN_RANGE = 4.0, MAX_RANGE = 10.0, HOOK_RANGE = 3.2, RITUAL_RADIUS = 9.0;
    private int hookCooldown = 10, bandageCooldown = 30, jarCooldown = 60, ritualCooldown = 120, strafeTicks;
    private boolean strafeLeft;

    public EmbaumosEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "embaumos", EmbaumosAnims.LENGTH_TICKS, EmbaumosAnims.STRIKE_TICKS);
        this.xpReward = 12;
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(2, new PriestGoal());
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

    /** Main gauche tendue (monde) : depart des bandelettes et du vase. */
    public Vec3 hand(float partial, boolean high) {
        Vec3 f = forward(partial), left = new Vec3(f.z, 0, -f.x);
        return this.getPosition(partial).add(f.scale(0.6)).add(left.scale(-0.25)).add(0, high ? 2.2 : 1.35, 0);
    }

    /** Gemme de la crosse (monde). */
    public Vec3 gem(float partial) {
        Vec3 f = forward(partial), right = new Vec3(-f.z, 0, f.x);
        return this.getPosition(partial).add(f.scale(0.3)).add(right.scale(-0.35)).add(0, 2.35, 0);
    }

    public Vec3 soulCore(float partial) {
        return this.getPosition(partial).add(forward(partial).scale(0.1)).add(0, 1.35, 0);
    }

    private boolean ally(LivingEntity e) {
        return e instanceof BoneCreature && e.isAlive();
    }

    private boolean someoneHurt(ServerLevel level) {
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(RITUAL_RADIUS), this::ally))
            if (e.getHealth() < e.getMaxHealth() * 0.7F) return true;
        return false;
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case EmbaumosAnims.RITUEL -> {
                ritualCooldown = 300 + random.nextInt(100);
                bandageCooldown = Math.max(bandageCooldown, 30);
                playSound(DesertFamilyRegistry.SND_EMB_RITUAL.get(), 1.4F, 1.0F);
                BoneHazardEntity h = new BoneHazardEntity(DesertFamilyRegistry.BONE_HAZARD.get(), level);
                h.setup(this, BoneHazardEntity.RITUAL, (float) RITUAL_RADIUS * 0.45F, BoneHazardEntity.RITUAL_TICKS, 0.0);
                h.setPos(getX(), getY() + 0.03, getZ());
                level.addFreshEntity(h);
            }
            case EmbaumosAnims.JARRE -> {
                jarCooldown = 160 + random.nextInt(60);
                bandageCooldown = Math.max(bandageCooldown, 20);
            }
            case EmbaumosAnims.BANDELETTES -> bandageCooldown = 70 + random.nextInt(30);
            default -> hookCooldown = 40 + random.nextInt(20);
        }
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return attack == EmbaumosAnims.RITUEL ? 0.0F : beforeStrike ? 10.0F : 3.0F;
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case EmbaumosAnims.CROCHET -> hook(level, target);
            case EmbaumosAnims.BANDELETTES -> bandage(level, target);
            case EmbaumosAnims.JARRE -> jar(level, target);
            case EmbaumosAnims.RITUEL -> ritual(level);
            default -> {
            }
        }
    }

    private void hook(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 f = forward(1.0F);
        playSound(DesertFamilyRegistry.SND_EMB_HOOK.get(), 1.1F, 0.9F + random.nextFloat() * 0.2F);
        Vec3 tip = position().add(f.scale(1.8)).add(0, 0.6, 0);
        level.sendParticles(DesertFamilyRegistry.SAND_PUFF.get(), tip.x, getY() + 0.1, tip.z, 8, 0.3, 0.05, 0.3, 0.04);
        if (t == null || !canHurt(this, t) || distanceTo(t) > HOOK_RANGE) return;
        Vec3 to = t.position().subtract(position()).multiply(1, 0, 1);
        if (to.length() > 1.0 && to.normalize().dot(f) < 0.4) return;
        RpgCombat.mobHit(this, t, 0.9);
        Vec3 pull = to.lengthSqr() > 1.0E-4 ? to.normalize().scale(-0.7) : Vec3.ZERO;          // le crochet ramene la cible
        t.push(pull.x, 0.2, pull.z);
        t.needsSync = true;
        level.sendParticles(DesertFamilyRegistry.SOUL_WISP.get(), t.getX(), t.getY() + t.getBbHeight() * 0.5, t.getZ(), 6, 0.2, 0.2, 0.2, 0.03);
    }

    private void bandage(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 from = hand(1.0F, false);
        Vec3 aim = t != null ? t.position().add(0, t.getBbHeight() * 0.5, 0) : from.add(forward(1.0F).scale(8));
        BoneShotEntity s = new BoneShotEntity(DesertFamilyRegistry.BONE_SHOT.get(), level);
        s.setup(this, BoneShotEntity.BANDAGE, 0.4);
        s.setPos(from.x, from.y, from.z);
        s.setDeltaMovement(aim.subtract(from).normalize().scale(1.05));
        level.addFreshEntity(s);
        playSound(DesertFamilyRegistry.SND_EMB_BANDAGE.get(), 1.2F, 1.0F);
    }

    private void jar(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 from = hand(1.0F, true);
        Vec3 aim = t != null ? t.position().add(t.getDeltaMovement().multiply(8, 0, 8)) : position().add(forward(1.0F).scale(7));
        double dx = aim.x - from.x, dz = aim.z - from.z, dist = Math.sqrt(dx * dx + dz * dz);
        double g = BoneShotEntity.VENOM_GRAVITY, time = Mth.clamp(dist * 1.8, 12.0, 26.0);
        BoneShotEntity s = new BoneShotEntity(DesertFamilyRegistry.BONE_SHOT.get(), level);
        s.setup(this, BoneShotEntity.JAR, 0.5);
        s.setPos(from.x, from.y, from.z);
        s.setDeltaMovement(dx / time, (aim.y - from.y) / time + 0.5 * g * time, dz / time);
        level.addFreshEntity(s);
        playSound(DesertFamilyRegistry.SND_EMB_JAR.get(), 1.1F, 1.0F);
    }

    private void ritual(ServerLevel level) {
        playSound(DesertFamilyRegistry.SND_EMB_HEAL.get(), 1.5F, 1.0F);
        Vec3 g = gem(1.0F);
        level.sendParticles(DesertFamilyRegistry.SOUL_WISP.get(), g.x, g.y, g.z, 20, 0.2, 0.3, 0.2, 0.1);
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(RITUAL_RADIUS), this::ally)) {
            e.heal(e.getMaxHealth() * (e == this ? 0.15F : 0.25F));
            e.addEffect(new MobEffectInstance(MobEffects.RESISTANCE, 120, 0), this);
            Vec3 c = e.position().add(0, e.getBbHeight() * 0.5, 0), d = c.subtract(g);
            for (int i = 1; i <= 8; i++) {                         // fil d'ame de la gemme vers l'allie soigne
                Vec3 p = g.add(d.scale(i / 8.0));
                level.sendParticles(DesertFamilyRegistry.SOUL_WISP.get(), p.x, p.y, p.z, 1, 0.05, 0.05, 0.05, 0.0);
            }
            level.sendParticles(DesertFamilyRegistry.SOUL_WISP.get(), c.x, c.y, c.z, 10, 0.3, 0.4, 0.3, 0.04);
        }
    }

    @Override
    protected void clientTick() {
        DesertFamilyFx.embaumosTick(this);
    }

    @Override
    protected void clientDeathTick() {
        DesertFamilyFx.embaumosDeath(this);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return DesertFamilyRegistry.SND_EMB_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return DesertFamilyRegistry.SND_EMB_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return DesertFamilyRegistry.SND_EMB_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(DesertFamilyRegistry.SND_EMB_STEP.get(), 0.4F, 0.9F + random.nextFloat() * 0.2F);
    }

    // ------------------------------------------------------------------------------------------ IA

    @Override
    protected void serverTick(ServerLevel level) {
        if (hookCooldown > 0) hookCooldown--;
        if (bandageCooldown > 0) bandageCooldown--;
        if (jarCooldown > 0) jarCooldown--;
        if (ritualCooldown > 0) ritualCooldown--;
    }

    /** Mi-distance : soigne quand quelqu'un est blesse, entrave, lance ses vases ; crochet si on le colle. */
    private final class PriestGoal extends Goal {
        PriestGoal() {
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
            ServerLevel level = (ServerLevel) level();
            if (ritualCooldown <= 0 && someoneHurt(level)) {
                startAttack(EmbaumosAnims.RITUEL, t);
                return;
            }
            if (d < HOOK_RANGE && hookCooldown <= 0 && sees) {
                startAttack(EmbaumosAnims.CROCHET, t);
                return;
            }
            if (d > MAX_RANGE || !sees) {
                getNavigation().moveTo(t, 1.0);
            } else if (d < MIN_RANGE) {
                Vec3 away = position().subtract(t.position()).normalize().scale(4.0).add(position());
                getNavigation().moveTo(away.x, away.y, away.z, 1.1);
            } else {
                getNavigation().stop();
                if (--strafeTicks <= 0) {
                    strafeTicks = 50 + random.nextInt(40);
                    strafeLeft = random.nextBoolean();
                }
                getMoveControl().strafe(0.0F, strafeLeft ? 0.3F : -0.3F);
            }
            if (!sees || d > MAX_RANGE + 3) return;
            if (jarCooldown <= 0 && d > 4.0) startAttack(EmbaumosAnims.JARRE, t);
            else if (bandageCooldown <= 0) startAttack(EmbaumosAnims.BANDELETTES, t);
        }
    }
}
