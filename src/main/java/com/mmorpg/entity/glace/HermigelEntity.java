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
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.EnumSet;
import java.util.HashSet;
import java.util.Set;

/**
 * Hermigel : hermine des neiges geante de la famille des glaces. Petite, vive, insaisissable.
 * <ul>
 *   <li>Morsure eclair (0,6 s, contact) : se ramasse et se detend d'un coup (0,3 s).</li>
 *   <li>Embuscade (2,4 s, 5 a 16 blocs) : plonge dans la neige (cachee et intouchable de {@link #HIDE_START} a {@link #HIDE_END}),
 *       file sous la surface vers la cible (un sillon de neige trahit sa course), s'arrete sous elle, la neige frissonne
 *       (telegraphe) puis elle surgit (1,9 s) : projection en l'air, degats, froid. On l'evite en bougeant quand la neige
 *       frissonne.</li>
 *   <li>Vrille (1,4 s, 3 a 8 blocs) : vibre, puis bondit corps tendu en tournant sur elle-meme a travers la cible et au-dela
 *       (0,45 a 0,95 s), entaillant tout ce qu'elle traverse.</li>
 * </ul>
 */
public class HermigelEntity extends FrostCreature {
    public static final int HIDE_START = 11, LOCK = 29, HIDE_END = 37, SPIN_START = 9, SPIN_END = 19;
    private int biteCooldown = 10, ambushCooldown = 60, spinCooldown = 40;
    private Vec3 spinFrom = Vec3.ZERO, spinTo = Vec3.ZERO;
    private final Set<Integer> slashed = new HashSet<>();

    public HermigelEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "hermigel", HermigelAnims.LENGTH_TICKS, HermigelAnims.STRIKE_TICKS);
        this.xpReward = 9;
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(2, new HuntGoal());
        this.goalSelector.addGoal(6, new WaterAvoidingRandomStrollGoal(this, 0.7));
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 12.0F));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this).setAlertOthers(HermigelEntity.class));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    @Override
    public double showcaseDistance(int anim) {
        return anim == HermigelAnims.MORSURE ? 1.6 : anim == HermigelAnims.VRILLE ? 5.0 : 7.0;
    }

    Vec3 ahead(float partial, double forward, double up) {
        float yaw = Mth.lerp(partial, this.yBodyRotO, this.yBodyRot) * Mth.DEG_TO_RAD;
        Vec3 p = this.getPosition(partial);
        return new Vec3(p.x - Mth.sin(yaw) * forward, p.y + up, p.z + Mth.cos(yaw) * forward);
    }

    public Vec3 mouth(float partial) {
        return ahead(partial, 0.82, 0.4);
    }

    /** Grappe de cristaux au bout de la queue (monde), au repos. */
    public Vec3 tailTip(float partial) {
        return ahead(partial, -0.88, 0.42);
    }

    /** Cachee sous la neige (client et serveur, d'apres l'animation). */
    public boolean hidden() {
        int a = clientAttackOrServer();
        if (a != HermigelAnims.EMBUSCADE) return false;
        int t = level().isClientSide() ? (int) (animMillis(a) / 50.0F) : attackTick;
        return t >= HIDE_START && t < HIDE_END;
    }

    /** Instant (ticks) dans l'embuscade en cours, -1 sinon. */
    public int ambushTick() {
        int a = clientAttackOrServer();
        if (a != HermigelAnims.EMBUSCADE) return -1;
        return level().isClientSide() ? (int) (animMillis(a) / 50.0F) : attackTick;
    }

    public boolean spinning() {
        int a = clientAttackOrServer();
        if (a != HermigelAnims.VRILLE) return false;
        int t = level().isClientSide() ? (int) (animMillis(a) / 50.0F) : attackTick;
        return t >= SPIN_START && t <= SPIN_END;
    }

    private int clientAttackOrServer() {
        return level().isClientSide() ? clientAttack() : attack;
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        if (anim == HermigelAnims.EMBUSCADE) {
            ambushCooldown = 150 + random.nextInt(60);
            biteCooldown = Math.max(biteCooldown, 20);
            spinCooldown = Math.max(spinCooldown, 40);
        } else if (anim == HermigelAnims.VRILLE) {
            spinCooldown = 90 + random.nextInt(40);
            biteCooldown = Math.max(biteCooldown, 16);
            ambushCooldown = Math.max(ambushCooldown, 40);
            slashed.clear();
            playSound(GlaceFamilyRegistry.SND_HERM_HISS.get(), 1.0F, 1.0F + random.nextFloat() * 0.15F);
        } else {
            biteCooldown = 14 + random.nextInt(10);
        }
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        if (anim == HermigelAnims.MORSURE && tick == 4) {
            Vec3 f = Vec3.directionFromRotation(0, getYRot()).scale(0.35);
            move(MoverType.SELF, f);
        }
        if (anim == HermigelAnims.EMBUSCADE) ambush(level, tick, target);
        if (anim == HermigelAnims.VRILLE) {
            if (tick == SPIN_START - 1) aimSpin(target);
            if (tick >= SPIN_START && tick <= SPIN_END) spin(level, tick);
        }
        super.onAttackTick(level, anim, tick, target);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        if (attack == HermigelAnims.VRILLE) return attackTick < SPIN_START - 1 ? 14.0F : 0.0F;
        if (attack == HermigelAnims.EMBUSCADE) return attackTick < HIDE_START ? 14.0F : 30.0F;
        return beforeStrike ? 16.0F : 4.0F;
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == HermigelAnims.MORSURE) bite(level);
        else if (anim == HermigelAnims.EMBUSCADE) burst(level);
        else if (anim == HermigelAnims.VRILLE) playSound(GlaceFamilyRegistry.SND_HERM_SPIN.get(), 1.2F, 0.95F + random.nextFloat() * 0.1F);
    }

    private void bite(ServerLevel level) {
        playSound(GlaceFamilyRegistry.SND_HERM_BITE.get(), 1.0F, 1.0F + random.nextFloat() * 0.2F);
        Vec3 m = mouth(1.0F);
        Vec3 fwd = Vec3.directionFromRotation(0, getYRot());
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(1.8, 0.8, 1.8), e -> canHurt(this, e))) {
            Vec3 d = e.position().subtract(position()).multiply(1, 0, 1);
            if (d.length() > 1.9 + e.getBbWidth() * 0.5 || d.lengthSqr() > 0.09 && d.normalize().dot(fwd) < 0.2) continue;
            RpgCombat.mobHit(this, e, 0.8);
            FrostCreature.chill(e, 30, 0, this);
            level.sendParticles(GlaceFamilyRegistry.ICE_SHARD.get(), m.x, m.y, m.z, 5, 0.15, 0.15, 0.15, 0.08);
        }
    }

    /** Plongee, course sous la neige, arret sous la cible. */
    private void ambush(ServerLevel level, int tick, @Nullable LivingEntity t) {
        if (tick == 8) {
            playSound(GlaceFamilyRegistry.SND_HERM_DIVE.get(), 1.0F, 0.95F + random.nextFloat() * 0.1F);
            Vec3 f = ahead(1.0F, 0.4, 0.05);
            level.sendParticles(GlaceFamilyRegistry.SNOW_PUFF.get(), f.x, f.y, f.z, 18, 0.35, 0.1, 0.35, 0.08);
        }
        if (tick == HIDE_START) {
            setInvisible(true);
            playSound(GlaceFamilyRegistry.SND_HERM_DIG.get(), 0.8F, 1.0F);
        }
        if (tick > HIDE_START && tick <= LOCK && t != null) {         // file sous la neige vers la cible
            Vec3 d = t.position().subtract(position()).multiply(1, 0, 1);
            double len = d.length();
            if (len > 0.05) {
                Vec3 step = d.scale(Math.min(0.55, len) / len);
                move(MoverType.SELF, step);
                setYRot((float) (Mth.atan2(d.z, d.x) * Mth.RAD_TO_DEG) - 90.0F);
                yBodyRot = yHeadRot = getYRot();
            }
            setDeltaMovement(Vec3.ZERO);
            needsSync = true;
        }
        if (tick == LOCK) {                                       // la neige se fend au-dessus d'elle : elle va surgir
            playSound(GlaceFamilyRegistry.SND_HERM_DIG.get(), 1.0F, 1.3F);
            FrostHazardEntity h = new FrostHazardEntity(GlaceFamilyRegistry.FROST_HAZARD.get(), level);
            h.setup(this, FrostHazardEntity.ERUPT_MARK, 1.6F, HIDE_END - LOCK + 14, 0.0);
            h.setPos(getX(), getY() + 0.02, getZ());
            level.addFreshEntity(h);
        }
        if (tick == HIDE_END) setInvisible(false);
    }

    /** Surgit : projection en l'air de tout ce qui est au-dessus. */
    private void burst(ServerLevel level) {
        setInvisible(false);
        Vec3 c = position();
        playSound(GlaceFamilyRegistry.SND_HERM_BURST.get(), 1.4F, 0.95F + random.nextFloat() * 0.1F);
        level.sendParticles(GlaceFamilyRegistry.SNOW_PUFF.get(), c.x, c.y + 0.2, c.z, 30, 0.6, 0.4, 0.6, 0.12);
        level.sendParticles(GlaceFamilyRegistry.ICE_SHARD.get(), c.x, c.y + 0.3, c.z, 16, 0.4, 0.3, 0.4, 0.2);
        level.sendParticles(GlaceFamilyRegistry.FROST_SPARK.get(), c.x, c.y + 0.5, c.z, 12, 0.5, 0.6, 0.5, 0.05);
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new AABB(c, c).inflate(1.6, 1.5, 1.6), e -> canHurt(this, e))) {
            if (e.distanceToSqr(c.x, e.getY(), c.z) > 1.6 * 1.6 + e.getBbWidth()) continue;
            RpgCombat.mobHit(this, e, 1.3);
            e.push(0, 0.85, 0);
            e.needsSync = true;
            FrostCreature.chill(e, 50, 1, this);
        }
    }

    private void aimSpin(@Nullable LivingEntity t) {
        Vec3 aim = t != null ? t.position() : ahead(1.0F, 5.0, 0.0);
        Vec3 d = aim.subtract(position()).multiply(1, 0, 1);
        double dist = d.length();
        Vec3 dir = dist > 0.01 ? d.scale(1.0 / dist) : Vec3.directionFromRotation(0, getYRot());
        spinFrom = position();
        spinTo = position().add(dir.scale(Mth.clamp(dist + 1.5, 4.0, 9.0)));
        setYRot((float) (Mth.atan2(dir.z, dir.x) * Mth.RAD_TO_DEG) - 90.0F);
        yBodyRot = yHeadRot = getYRot();
    }

    /** Bond en vrille (scripte) : entaille une fois chaque cible traversee. */
    private void spin(ServerLevel level, int tick) {
        double f = (tick - SPIN_START) / (double) (SPIN_END - SPIN_START);
        Vec3 want = spinFrom.lerp(spinTo, f).add(0, 0.7 * 4.0 * f * (1.0 - f), 0);
        move(MoverType.SELF, want.subtract(position()));
        setDeltaMovement(Vec3.ZERO);
        fallDistance = 0.0;
        needsSync = true;
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(0.7, 0.4, 0.7), e -> canHurt(this, e))) {
            if (!slashed.add(e.getId())) continue;
            RpgCombat.mobHit(this, e, 0.9);
            Vec3 side = e.position().subtract(position()).multiply(1, 0, 1);
            side = side.lengthSqr() > 1.0E-4 ? side.normalize().scale(0.45) : Vec3.ZERO;
            e.push(side.x, 0.25, side.z);
            e.needsSync = true;
            FrostCreature.chill(e, 40, 1, this);
            playSound(GlaceFamilyRegistry.SND_HERM_SLASH.get(), 1.1F, 0.95F + random.nextFloat() * 0.2F);
            level.sendParticles(GlaceFamilyRegistry.ICE_SHARD.get(), e.getX(), e.getY() + e.getBbHeight() * 0.5, e.getZ(), 10, 0.25, 0.3, 0.25, 0.12);
        }
    }

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        if (hidden()) return false;                         // sous la neige : intouchable
        return super.hurtServer(level, source, amount);
    }

    @Override
    public boolean causeFallDamage(double fallDistance, float multiplier, DamageSource source) {
        return busy() ? false : super.causeFallDamage(fallDistance, multiplier, source);
    }

    @Override
    protected void clientTick() {
        GlaceFamilyFx.hermigelTick(this);
    }

    @Override
    protected void clientDeathTick() {
        GlaceFamilyFx.deathFrost(this, 0.6);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return GlaceFamilyRegistry.SND_HERM_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return GlaceFamilyRegistry.SND_HERM_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return GlaceFamilyRegistry.SND_HERM_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        if (!hidden()) playSound(GlaceFamilyRegistry.SND_HERM_STEP.get(), 0.3F, 1.1F + random.nextFloat() * 0.3F);
    }

    // ------------------------------------------------------------------------------------------ IA

    @Override
    protected void serverTick(ServerLevel level) {
        if (biteCooldown > 0) biteCooldown--;
        if (ambushCooldown > 0) ambushCooldown--;
        if (spinCooldown > 0) spinCooldown--;
        if (!busy() && isInvisible()) setInvisible(false);
        if (isNoAi() && isAlive() && (busy() || !onGround())) travel(Vec3.ZERO);   // sans IA (vitrine), le moteur n'appelle pas travel
    }

    /** Harcele : mord au contact, vrille a moyenne distance, embuscade de loin. */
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
            if (d > 1.5 && --repath <= 0) {
                repath = 5;
                getNavigation().moveTo(t, 1.25);
            } else if (d <= 1.5) {
                getNavigation().stop();
            }
            if (!sees) return;
            if (ambushCooldown <= 0 && d > 5.0 && d < 16.0 && onGround()) startAttack(HermigelAnims.EMBUSCADE, t);
            else if (spinCooldown <= 0 && d > 3.0 && d < 8.0 && onGround()) startAttack(HermigelAnims.VRILLE, t);
            else if (biteCooldown <= 0 && d < 2.1) startAttack(HermigelAnims.MORSURE, t);
        }
    }
}
