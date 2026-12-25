package com.mmorpg.entity.acide;

import com.mmorpg.combat.RpgCombat;
import com.mmorpg.entity.pallastre.PallastreRegistry;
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
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.EnumSet;

/**
 * Scolastre : mille-pattes geant cuirasse (2,8 blocs de long) qui rampe vite et harcele au corps a corps.
 * <ul>
 *   <li>Morsure (1,1 s) : se dresse pinces ouvertes, puis bondit (0,5 s) et referme les pinces : degats et poison.</li>
 *   <li>Gerbe (1,4 s) : s'enroule, ses epines de cristal enflent, puis il se cambre (0,75 s) et projette une couronne de
 *       glaviots d'acide tout autour de lui (et deux vers la cible).</li>
 *   <li>Fouir (3 s) : plonge dans le sol (0,9 s), file sous terre jusqu'a la cible (sol qui se fissure sous elle, 1 s
 *       de preavis) puis jaillit a la verticale (2,1 s) : gros degats et projection en l'air.</li>
 * </ul>
 */
public class ScolastreEntity extends AcidCreature {
    /** Instant (ticks) ou il jaillit du sol pendant {@link ScolastreAnims#FOUIR}. */
    public static final int EMERGE_TICK = 42;
    private static final int HIDE_TICK = 20;
    private int biteCooldown = 20, sprayCooldown = 60, burrowCooldown = 120;
    private boolean bitten;
    private @Nullable Vec3 burrowTo;

    public ScolastreEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "scolastre", ScolastreAnims.LENGTH_TICKS, ScolastreAnims.STRIKE_TICKS);
        this.xpReward = 9;
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(2, new CrawlGoal());
        this.goalSelector.addGoal(6, new WaterAvoidingRandomStrollGoal(this, 0.8));
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 12.0F));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    private Vec3 forward() {
        return Vec3.directionFromRotation(0, getYRot());
    }

    /** Tete (monde) : 1,3 bloc devant le centre. */
    public Vec3 head(float partial) {
        float yaw = Mth.lerp(partial, this.yBodyRotO, this.yBodyRot) * Mth.DEG_TO_RAD;
        Vec3 p = this.getPosition(partial);
        return new Vec3(p.x - Mth.sin(yaw) * 1.3, p.y + 0.3, p.z + Mth.cos(yaw) * 1.3);
    }

    /** Sous terre pendant Fouir : invisible, intouchable, ne heurte rien. */
    public boolean hidden() {
        return attack == ScolastreAnims.FOUIR && attackTick >= HIDE_TICK && attackTick < EMERGE_TICK;
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        if (attack == ScolastreAnims.FOUIR) return attackTick >= EMERGE_TICK ? 0.0F : 10.0F;
        return beforeStrike ? 14.0F : 2.0F;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        if (anim == ScolastreAnims.MORSURE) {
            biteCooldown = 40 + random.nextInt(20);
            bitten = false;
            playSound(AcidFamilyRegistry.SND_SCOLO_BITE.get(), 1.2F, 1.0F);
        } else if (anim == ScolastreAnims.GERBE) {
            sprayCooldown = 110 + random.nextInt(40);
            playSound(AcidFamilyRegistry.SND_SCOLO_CHARGE.get(), 1.2F, 1.0F);
        } else {
            burrowCooldown = 200 + random.nextInt(80);
            burrowTo = null;
            playSound(AcidFamilyRegistry.SND_SCOLO_DIG.get(), 1.3F, 1.0F);
        }
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        int s = strikeTick(anim);
        if (anim == ScolastreAnims.MORSURE) {
            if (tick == s) {
                Vec3 f = forward();
                setDeltaMovement(f.x * 0.75, 0.22, f.z * 0.75);
                needsSync = true;
            }
            if (tick >= s && tick <= s + 5 && !bitten) bite(level);
        } else if (anim == ScolastreAnims.GERBE) {
            if (tick == s) spray(level, target);
        } else if (anim == ScolastreAnims.FOUIR) {
            burrow(level, tick, target);
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
    }

    private void bite(ServerLevel level) {
        Vec3 h = head(1.0F);
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new AABB(h, h).inflate(1.1, 0.9, 1.1), e -> canHurt(this, e))) {
            bitten = true;
            RpgCombat.mobHit(this, e, 1.3);
            e.addEffect(new MobEffectInstance(MobEffects.POISON, 70, 0), this);
            Vec3 f = forward();
            e.push(f.x * 0.5, 0.2, f.z * 0.5);
            e.needsSync = true;
            playSound(AcidFamilyRegistry.SND_SCOLO_IMPACT.get(), 1.2F, 0.9F);
            level.sendParticles(PallastreRegistry.ACID_SPLASH.get(), e.getX(), e.getY() + 0.8, e.getZ(), 1, 0.1, 0.1, 0.1, 0);
            break;
        }
    }

    /** Couronne de 12 glaviots en cloche (3 a 5 blocs), plus deux tires vers la cible. */
    private void spray(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 o = position().add(0, 0.7, 0);
        playSound(AcidFamilyRegistry.SND_SCOLO_SPRAY.get(), 1.4F, 1.0F);
        for (int i = 0; i < 12; i++) {
            double a = i / 12.0 * Math.PI * 2 + random.nextDouble() * 0.2, h = 0.18 + random.nextDouble() * 0.1;
            glob(level, o, new Vec3(Math.cos(a) * h, 0.36 + random.nextDouble() * 0.08, Math.sin(a) * h));
        }
        if (t != null) {
            for (int i = 0; i < 2; i++) {
                double vy = 0.42, time = 2 * vy / 0.04;
                Vec3 d = t.position().subtract(o);
                glob(level, o, new Vec3(d.x / time + (random.nextDouble() - 0.5) * 0.03, vy, d.z / time + (random.nextDouble() - 0.5) * 0.03));
            }
        }
        level.sendParticles(PallastreRegistry.ACID_SPLASH.get(), o.x, o.y + 0.2, o.z, 2, 0.4, 0.1, 0.4, 0);
    }

    private void glob(ServerLevel level, Vec3 o, Vec3 v) {
        AcidShotEntity s = new AcidShotEntity(AcidFamilyRegistry.ACID_SHOT.get(), level);
        s.setup(this, AcidShotEntity.SPIT, 0.55);
        s.setPos(o.x + v.x * 2, o.y, o.z + v.z * 2);
        s.setDeltaMovement(v);
        level.addFreshEntity(s);
    }

    private void burrow(ServerLevel level, int tick, @Nullable LivingEntity t) {
        if (tick == HIDE_TICK) {
            setInvisible(true);
            noPhysics = true;
            setNoGravity(true);
            setDeltaMovement(Vec3.ZERO);
            dust(level, position(), 14);
        }
        if (tick == EMERGE_TICK - AcidHazardEntity.BURROW_DELAY) {     // le sol se fissure sous la cible : preavis
            Vec3 at = t != null ? t.position() : position().add(forward().scale(5));
            burrowTo = ground(level, at);
            AcidHazardEntity h = new AcidHazardEntity(AcidFamilyRegistry.ACID_HAZARD.get(), level);
            h.setup(this, AcidHazardEntity.BURROW, 1.8F, AcidHazardEntity.BURROW_DELAY + 30, 1.6);
            h.setPos(burrowTo.x, burrowTo.y + 0.02, burrowTo.z);
            level.addFreshEntity(h);
        }
        if (hidden()) {                                                 // file sous terre vers le point d'emergence
            Vec3 dest = burrowTo != null ? burrowTo : (t != null ? t.position() : position());
            Vec3 d = new Vec3(dest.x - getX(), 0, dest.z - getZ());
            double len = d.length();
            if (len > 0.01) {
                Vec3 step = d.scale(Math.min(len, 0.5) / len);
                setPos(getX() + step.x, burrowTo != null ? burrowTo.y : getY(), getZ() + step.z);
            }
            setDeltaMovement(Vec3.ZERO);
            if (tick % 3 == 0) dust(level, position(), 3);
        }
        if (tick == EMERGE_TICK) {
            if (burrowTo != null) setPos(burrowTo.x, burrowTo.y, burrowTo.z);
            setInvisible(false);
            noPhysics = false;
            setNoGravity(false);
            playSound(AcidFamilyRegistry.SND_SCOLO_EMERGE.get(), 1.5F, 1.0F);
            dust(level, position(), 24);
        }
    }

    private static Vec3 ground(ServerLevel level, Vec3 at) {
        BlockPos p = BlockPos.containing(at.x, at.y + 0.5, at.z);
        for (int i = 0; i < 6 && level.getBlockState(p.below()).getCollisionShape(level, p.below()).isEmpty(); i++) p = p.below();
        return new Vec3(at.x, p.getY(), at.z);
    }

    private void dust(ServerLevel level, Vec3 at, int n) {
        level.sendParticles(new net.minecraft.core.particles.BlockParticleOption(net.minecraft.core.particles.ParticleTypes.BLOCK,
                level.getBlockState(BlockPos.containing(at.x, at.y - 0.5, at.z))), at.x, at.y + 0.1, at.z, n, 0.5, 0.1, 0.5, 0.15);
        level.sendParticles(PallastreRegistry.ACID_GLOW.get(), at.x, at.y + 0.1, at.z, Math.max(1, n / 4), 0.4, 0.05, 0.4, 0.02);
    }

    @Override
    protected void serverTick(ServerLevel level) {
        if (biteCooldown > 0) biteCooldown--;
        if (sprayCooldown > 0) sprayCooldown--;
        if (burrowCooldown > 0) burrowCooldown--;
        if (this.isNoAi() && isAlive() && !hidden()) travel(Vec3.ZERO);     // sans IA (vitrine) : bond et gravite quand meme
    }

    @Override
    public void die(DamageSource source) {
        setInvisible(false);
        noPhysics = false;
        setNoGravity(false);
        super.die(source);
    }

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        return !hidden() && super.hurtServer(level, source, amount);
    }

    @Override
    public boolean isPushable() {
        return !hidden() && super.isPushable();
    }

    @Override
    public boolean isPickable() {
        return !hidden() && super.isPickable();
    }

    @Override
    protected void clientTick() {
        AcidFamilyFx.scolastreTick(this);
    }

    @Override
    protected void clientDeathTick() {
        AcidFamilyFx.scolastreDeath(this);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return AcidFamilyRegistry.SND_SCOLO_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return AcidFamilyRegistry.SND_SCOLO_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return AcidFamilyRegistry.SND_SCOLO_DEATH.get();
    }

    /** Rampe vers la cible ; morsure au contact, gerbe a mi-distance, fouir pour rattraper une cible lointaine. */
    private final class CrawlGoal extends Goal {
        CrawlGoal() {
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
            if (d > 2.2 || !sees) getNavigation().moveTo(t, 1.1);
            else getNavigation().stop();
            if (d > 18) return;
            if (burrowCooldown <= 0 && d > 6 && onGround()) startAttack(ScolastreAnims.FOUIR, t);
            else if (!sees) return;
            else if (d < 3.0 && biteCooldown <= 0) startAttack(ScolastreAnims.MORSURE, t);
            else if (d < 9 && sprayCooldown <= 0) startAttack(ScolastreAnims.GERBE, t);
        }
    }
}
