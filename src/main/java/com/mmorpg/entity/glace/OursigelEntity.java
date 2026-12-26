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
import java.util.HashMap;
import java.util.Map;

/**
 * Oursigel : ours polaire cuirasse de glace de la famille des glaces. Encaisse bien et tient le terrain.
 * <ul>
 *   <li>Griffes (1,1 s, courte portee) : se dresse a demi et laboure deux fois en travers (0,4 s puis 0,7 s) ; le second coup
 *       repousse.</li>
 *   <li>Souffle de blizzard (2 s, moyenne portee 3 a 8 blocs) : se dresse de toute sa hauteur et inspire (telegraphe), puis
 *       rugit un cone de givre de 0,75 a 1,5 s : degats continus, repousse ; rester dans le cone plus d'une demi-seconde fige
 *       sur place. On l'evite en sortant du cone ou en passant derriere lui pendant qu'il inspire.</li>
 *   <li>Rafale de glacons (1,6 s, longue portee 6 a 16 blocs) : gratte la glace, puis balaie des deux pattes : un eventail de
 *       cinq glacons tendus ({@link FrostShotEntity#SHARD}) part vers la cible ; on passe entre eux.</li>
 * </ul>
 */
public class OursigelEntity extends FrostCreature {
    private static final double CLAW_RANGE = 2.8, BREATH_RANGE = 8.0, BREATH_COS = 0.82;   // demi-angle du cone ~35 degres
    public static final int CLAW2 = 14, BREATH_START = 15, BREATH_END = 30;
    private int clawCooldown = 10, breathCooldown = 60, volleyCooldown = 40;
    private final Map<Integer, Integer> inBreath = new HashMap<>();

    public OursigelEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "oursigel", OursigelAnims.LENGTH_TICKS, OursigelAnims.STRIKE_TICKS);
        this.xpReward = 12;
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(2, new HuntGoal());
        this.goalSelector.addGoal(6, new WaterAvoidingRandomStrollGoal(this, 0.6));
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 14.0F));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this).setAlertOthers(OursigelEntity.class));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    @Override
    public double showcaseDistance(int anim) {
        return anim == OursigelAnims.GRIFFES ? 2.4 : anim == OursigelAnims.SOUFFLE ? 5.0 : 7.5;
    }

    Vec3 ahead(float partial, double forward, double up) {
        float yaw = Mth.lerp(partial, this.yBodyRotO, this.yBodyRot) * Mth.DEG_TO_RAD;
        Vec3 p = this.getPosition(partial);
        return new Vec3(p.x - Mth.sin(yaw) * forward, p.y + up, p.z + Mth.cos(yaw) * forward);
    }

    /** Gueule (monde), au repos. */
    public Vec3 mouth(float partial) {
        return ahead(partial, 1.45, 0.75);
    }

    /** Gueule pendant le souffle (dresse a demi, cou tendu). */
    public Vec3 breathMouth(float partial) {
        return ahead(partial, 1.35, 1.25);
    }

    /** Carapace de cristaux des epaules (monde). */
    public Vec3 crystals(float partial) {
        return ahead(partial, 0.3, 1.45);
    }

    public boolean breathing() {
        int a = clientAttack();
        if (a != OursigelAnims.SOUFFLE) return false;
        float ms = animMillis(a);
        return ms > BREATH_START * 50 && ms < BREATH_END * 50;
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        if (anim == OursigelAnims.SOUFFLE) {
            breathCooldown = 150 + random.nextInt(60);
            clawCooldown = Math.max(clawCooldown, 30);
            volleyCooldown = Math.max(volleyCooldown, 50);
            inBreath.clear();
        } else if (anim == OursigelAnims.RAFALE) {
            volleyCooldown = 110 + random.nextInt(50);
            clawCooldown = Math.max(clawCooldown, 25);
            breathCooldown = Math.max(breathCooldown, 40);
        } else {
            clawCooldown = 26 + random.nextInt(14);
        }
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        if (anim == OursigelAnims.GRIFFES && tick == CLAW2) claw(level, true);
        if (anim == OursigelAnims.SOUFFLE) {
            if (tick == 4) playSound(GlaceFamilyRegistry.SND_OURS_INHALE.get(), 1.2F, 0.95F + random.nextFloat() * 0.1F);
            if (tick >= BREATH_START && tick < BREATH_END) breath(level, tick);
        }
        if (anim == OursigelAnims.RAFALE && tick == 3) {
            playSound(GlaceFamilyRegistry.SND_OURS_SCRAPE.get(), 1.1F, 0.9F + random.nextFloat() * 0.2F);
            Vec3 f = ahead(1.0F, 1.2, 0.05);
            level.sendParticles(GlaceFamilyRegistry.ICE_SHARD.get(), f.x, f.y + 0.1, f.z, 8, 0.3, 0.05, 0.3, 0.1);
            level.sendParticles(GlaceFamilyRegistry.SNOW_PUFF.get(), f.x, f.y, f.z, 8, 0.3, 0.05, 0.3, 0.04);
        }
        super.onAttackTick(level, anim, tick, target);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        if (attack == OursigelAnims.SOUFFLE) return attackTick < BREATH_START ? 8.0F : 2.5F;   // balaie lentement pendant le souffle
        return beforeStrike ? 10.0F : 3.0F;
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == OursigelAnims.GRIFFES) claw(level, false);
        else if (anim == OursigelAnims.SOUFFLE) playSound(GlaceFamilyRegistry.SND_OURS_BREATH.get(), 1.6F, 0.95F + random.nextFloat() * 0.1F);
        else if (anim == OursigelAnims.RAFALE) volley(level, target);
    }

    /** Coup de griffes en travers (cone de 120 degres devant lui). */
    private void claw(ServerLevel level, boolean second) {
        playSound(GlaceFamilyRegistry.SND_OURS_CLAWS.get(), 1.1F, (second ? 0.9F : 1.0F) + random.nextFloat() * 0.15F);
        Vec3 fwd = Vec3.directionFromRotation(0, getYRot());
        Vec3 side = new Vec3(-fwd.z, 0, fwd.x).scale(second ? 1 : -1);
        Vec3 h = ahead(1.0F, 1.5, 0.9);
        level.sendParticles(GlaceFamilyRegistry.FROST_SPARK.get(), h.x, h.y, h.z, 10, 0.5, 0.3, 0.5, 0.04);
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(CLAW_RANGE, 1.0, CLAW_RANGE), e -> canHurt(this, e))) {
            Vec3 d = e.position().subtract(position()).multiply(1, 0, 1);
            double dist = d.length();
            if (dist > CLAW_RANGE + e.getBbWidth() * 0.5 || dist > 0.3 && d.normalize().dot(fwd) < -0.5) continue;
            RpgCombat.mobHit(this, e, 0.9);
            Vec3 k = second ? fwd.scale(0.7).add(side.scale(0.2)) : side.scale(0.35);
            e.push(k.x, second ? 0.35 : 0.15, k.z);
            e.needsSync = true;
            FrostCreature.chill(e, 30, 1, this);
            level.sendParticles(GlaceFamilyRegistry.ICE_SHARD.get(), e.getX(), e.getY() + e.getBbHeight() * 0.6, e.getZ(), 6, 0.2, 0.2, 0.2, 0.1);
        }
    }

    /** Cone de blizzard : degats toutes les 4 ticks, souffle qui repousse, gel apres 10 ticks dans le cone. */
    private void breath(ServerLevel level, int tick) {
        Vec3 m = breathMouth(1.0F).subtract(0, 0.5, 0);
        Vec3 fwd = Vec3.directionFromRotation(0, getYRot());
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(BREATH_RANGE, 2.0, BREATH_RANGE), e -> canHurt(this, e))) {
            Vec3 d = e.position().add(0, e.getBbHeight() * 0.5, 0).subtract(m);
            double dist = d.length();
            if (dist > BREATH_RANGE || dist < 0.2 || d.multiply(1, 0, 1).normalize().dot(fwd) < BREATH_COS) continue;
            int n = inBreath.merge(e.getId(), 1, Integer::sum);
            if (tick % 4 == 0) RpgCombat.mobHit(this, e, 0.3);
            Vec3 k = d.multiply(1, 0, 1).normalize().scale(0.09 * (1.0 - dist / BREATH_RANGE * 0.5));
            e.push(k.x, 0.0, k.z);
            e.needsSync = true;
            if (n == 10) {
                FrostCreature.freeze(e, 40, this);
                level.sendParticles(GlaceFamilyRegistry.ICE_SHARD.get(), e.getX(), e.getY() + e.getBbHeight() * 0.5, e.getZ(), 12, 0.3, 0.5, 0.3, 0.06);
            } else {
                FrostCreature.chill(e, 30, 2, this);
            }
        }
    }

    /** Eventail de cinq glacons vers la cible. */
    private void volley(ServerLevel level, @Nullable LivingEntity t) {
        playSound(GlaceFamilyRegistry.SND_OURS_VOLLEY.get(), 1.3F, 0.9F + random.nextFloat() * 0.2F);
        Vec3 from = ahead(1.0F, 1.5, 0.5);
        Vec3 aim = t != null ? t.position().add(0, t.getBbHeight() * 0.5, 0) : ahead(1.0F, 10.0, 0.8);
        Vec3 d = aim.subtract(from);
        double dist = d.length();
        float yaw = (float) (Mth.atan2(d.z, d.x) * Mth.RAD_TO_DEG) - 90.0F;
        float pitch = (float) -(Mth.atan2(d.y, Math.sqrt(d.x * d.x + d.z * d.z)) * Mth.RAD_TO_DEG) - (float) (dist * 0.25);
        for (int i = -2; i <= 2; i++) {
            FrostShotEntity s = new FrostShotEntity(GlaceFamilyRegistry.FROST_SHOT.get(), level);
            s.setup(this, FrostShotEntity.SHARD, 0.6);
            s.setPos(from.x, from.y, from.z);
            s.setDeltaMovement(Vec3.directionFromRotation(pitch + Math.abs(i) * 1.5F, yaw + i * 12.0F).scale(1.15));
            level.addFreshEntity(s);
        }
        level.sendParticles(GlaceFamilyRegistry.SNOW_PUFF.get(), from.x, from.y - 0.4, from.z, 12, 0.5, 0.1, 0.5, 0.08);
        level.sendParticles(GlaceFamilyRegistry.ICE_SHARD.get(), from.x, from.y, from.z, 8, 0.4, 0.2, 0.4, 0.12);
    }

    @Override
    protected void clientTick() {
        GlaceFamilyFx.oursigelTick(this);
    }

    @Override
    protected void clientDeathTick() {
        GlaceFamilyFx.deathFrost(this, 1.2);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return GlaceFamilyRegistry.SND_OURS_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return GlaceFamilyRegistry.SND_OURS_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return GlaceFamilyRegistry.SND_OURS_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(GlaceFamilyRegistry.SND_OURS_STEP.get(), 0.5F, 0.85F + random.nextFloat() * 0.2F);
    }

    // ------------------------------------------------------------------------------------------ IA

    @Override
    protected void serverTick(ServerLevel level) {
        if (clawCooldown > 0) clawCooldown--;
        if (breathCooldown > 0) breathCooldown--;
        if (volleyCooldown > 0) volleyCooldown--;
        if (isNoAi() && isAlive() && (busy() || !onGround())) travel(Vec3.ZERO);   // sans IA (vitrine), le moteur n'appelle pas travel
    }

    /** Approche ; griffes au contact, souffle a moyenne distance, glacons de loin. */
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
            if (d > 2.3 && --repath <= 0) {
                repath = 6;
                getNavigation().moveTo(t, 1.15);
            } else if (d <= 2.3) {
                getNavigation().stop();
            }
            if (!sees) return;
            if (breathCooldown <= 0 && d > 3.0 && d < BREATH_RANGE - 0.5) startAttack(OursigelAnims.SOUFFLE, t);
            else if (volleyCooldown <= 0 && d > 6.0 && d < 16.0) startAttack(OursigelAnims.RAFALE, t);
            else if (clawCooldown <= 0 && d < CLAW_RANGE + 0.3) startAttack(OursigelAnims.GRIFFES, t);
        }
    }
}
