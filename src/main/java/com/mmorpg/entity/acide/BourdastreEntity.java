package com.mmorpg.entity.acide;

import com.mmorpg.combat.RpgCombat;
import com.mmorpg.entity.pallastre.PallastreRegistry;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * Bourdastre : abeille-bourdon cuirassee, agressive, qui colle a sa cible (vol bourdonnant a 3,5 blocs).
 * <ul>
 *   <li>Dard (1,2 s) : recule, recourbe l'abdomen sous elle puis fonce et pique (0,55 s) : gros poison.</li>
 *   <li>Salve (1,4 s) : abdomen braque, 5 dards rapides (a 0,4 s puis toutes les 0,15 s).</li>
 *   <li>Bombe (1,6 s) : monte au-dessus de la cible, l'abdomen gonfle, lache une goutte de miel acide (0,8 s) qui laisse
 *       une flaque collante (forte lenteur) pendant 7,5 s.</li>
 * </ul>
 */
public class BourdastreEntity extends FlyingAcidCreature {
    private int stingCooldown = 30, volleyCooldown = 40, bombCooldown = 90;
    private int wanderTicks;
    private Vec3 dashDir = Vec3.ZERO;
    private @Nullable Vec3 wander;
    private float orbit;

    public BourdastreEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "bourdastre", BourdastreAnims.LENGTH_TICKS, BourdastreAnims.STRIKE_TICKS);
        this.xpReward = 8;
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 12.0F));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    /** Pointe du dard (monde) : sous et derriere le corps, ou devant quand l'abdomen est recourbe. */
    public Vec3 stinger(float partial) {
        float yaw = Mth.lerp(partial, this.yBodyRotO, this.yBodyRot) * Mth.DEG_TO_RAD;
        Vec3 p = this.getPosition(partial);
        return new Vec3(p.x - Mth.sin(yaw) * 0.2, p.y + 0.1, p.z + Mth.cos(yaw) * 0.2);
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        if (anim == BourdastreAnims.DARD) {
            stingCooldown = 60 + random.nextInt(30);
            playSound(AcidFamilyRegistry.SND_BEE_STING.get(), 1.3F, 1.0F);
        } else if (anim == BourdastreAnims.BOMBE) {
            bombCooldown = 150 + random.nextInt(60);
            playSound(AcidFamilyRegistry.SND_BEE_BOMB.get(), 1.3F, 1.0F);
        } else {
            volleyCooldown = 70 + random.nextInt(30);
        }
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        int s = strikeTick(anim);
        if (anim == BourdastreAnims.DARD) {
            if (tick < s - 2 && target != null)                       // recule avant de foncer
                setDeltaMovement(getDeltaMovement().add(position().subtract(target.position()).normalize().scale(0.03)));
            else if (tick == s - 2) {
                Vec3 aim = target != null ? target.position().add(0, target.getBbHeight() * 0.5, 0) : position().add(Vec3.directionFromRotation(10, getYRot()).scale(4));
                dashDir = aim.subtract(position().add(0, 0.4, 0)).normalize();
                dashTicks = 8;
            }
        } else if (anim == BourdastreAnims.SALVE) {
            setDeltaMovement(getDeltaMovement().scale(0.7));
            if (tick >= s && tick <= s + 12 && (tick - s) % 3 == 0) dart(level, target);
        } else if (anim == BourdastreAnims.BOMBE) {
            if (tick < s && target != null) steer(target.position().add(target.getDeltaMovement().scale(6)).add(0, 3.6, 0), 0.06, 0.3);
            if (tick == s) bomb(level, target);
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
    }

    private void dart(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 o = stinger(1.0F);
        Vec3 aim = t != null ? t.position().add(0, t.getBbHeight() * 0.5, 0) : o.add(Vec3.directionFromRotation(10, getYRot()).scale(8));
        Vec3 v = aim.subtract(o).normalize().add((random.nextDouble() - 0.5) * 0.08, (random.nextDouble() - 0.5) * 0.05, (random.nextDouble() - 0.5) * 0.08)
                .normalize().scale(1.1);
        AcidShotEntity s = new AcidShotEntity(AcidFamilyRegistry.ACID_SHOT.get(), level);
        s.setup(this, AcidShotEntity.STINGER, 0.3);
        s.setPos(o.x, o.y, o.z);
        s.setDeltaMovement(v.x, v.y + 0.02, v.z);
        level.addFreshEntity(s);
        playSound(AcidFamilyRegistry.SND_BEE_SHOT.get(), 0.9F, 0.9F + random.nextFloat() * 0.25F);
    }

    private void bomb(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 o = position().add(0, 0.1, 0);
        AcidShotEntity s = new AcidShotEntity(AcidFamilyRegistry.ACID_SHOT.get(), level);
        s.setup(this, AcidShotEntity.HONEY, 0.7);
        s.setPos(o.x, o.y, o.z);
        Vec3 v = t != null ? new Vec3(t.getX() - o.x, 0, t.getZ() - o.z).scale(0.06) : Vec3.ZERO;
        s.setDeltaMovement(v.x, -0.05, v.z);
        level.addFreshEntity(s);
        level.sendParticles(PallastreRegistry.ACID_DROP.get(), o.x, o.y, o.z, 8, 0.15, 0.05, 0.15, 0.05);
    }

    private void tickDash(ServerLevel level) {
        dashTicks--;
        setDeltaMovement(dashDir.scale(0.75));
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(0.35), e -> canHurt(this, e))) {
            RpgCombat.mobHit(this, e, 1.1);
            e.addEffect(new MobEffectInstance(MobEffects.POISON, 100, 1), this);
            e.push(dashDir.x * 0.4, 0.15, dashDir.z * 0.4);
            e.needsSync = true;
            playSound(AcidFamilyRegistry.SND_BEE_IMPACT.get(), 1.2F, 0.8F);
            level.sendParticles(PallastreRegistry.ACID_SPLASH.get(), e.getX(), e.getY() + 0.9, e.getZ(), 1, 0.1, 0.1, 0.1, 0);
            dashTicks = 0;
            break;
        }
        if (dashTicks > 0 && horizontalCollision) dashTicks = 0;
        if (dashTicks == 0) setDeltaMovement(dashDir.scale(-0.25).add(0, 0.15, 0));
    }

    @Override
    protected void flight(ServerLevel level) {
        if (stingCooldown > 0) stingCooldown--;
        if (volleyCooldown > 0) volleyCooldown--;
        if (bombCooldown > 0) bombCooldown--;
        if (!isAlive()) return;
        if (dashTicks > 0) {
            tickDash(level);
            return;
        }
        if (this.isNoAi()) {
            if (!busy() || attack == BourdastreAnims.SALVE || attackTick > strikeTick(attack) + 4) steer(home, 0.06, 0.3);
            return;
        }
        if (busy()) return;
        LivingEntity t = getTarget();
        if (t != null && t.isAlive()) {
            orbit += 0.06F;
            double d = distanceTo(t);
            Vec3 want = t.position().add(Mth.cos(orbit) * 3.5, 1.8 + Mth.sin(tickCount * 0.15F) * 0.3, Mth.sin(orbit) * 3.5);
            steer(want, 0.05, 0.38);
            face(t.position(), 14.0F);
            if (!getSensing().hasLineOfSight(t) || d > 16) return;
            if (d < 5.5 && stingCooldown <= 0) startAttack(BourdastreAnims.DARD, t);
            else if (bombCooldown <= 0 && d < 10) startAttack(BourdastreAnims.BOMBE, t);
            else if (volleyCooldown <= 0) startAttack(BourdastreAnims.SALVE, t);
        } else {
            if (--wanderTicks <= 0 || wander == null) {
                wanderTicks = 40 + random.nextInt(40);
                wander = home.add((random.nextDouble() - 0.5) * 12, 1 + random.nextDouble() * 2.5, (random.nextDouble() - 0.5) * 12);
            }
            steer(wander, 0.03, 0.22);
            if (getDeltaMovement().horizontalDistanceSqr() > 0.002) face(position().add(getDeltaMovement()), 10.0F);
        }
    }

    @Override
    protected void clientTick() {
        AcidFamilyFx.bourdastreTick(this);
    }

    @Override
    protected void clientDeathTick() {
        AcidFamilyFx.bourdastreDeath(this);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return AcidFamilyRegistry.SND_BEE_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return AcidFamilyRegistry.SND_BEE_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return AcidFamilyRegistry.SND_BEE_DEATH.get();
    }
}
