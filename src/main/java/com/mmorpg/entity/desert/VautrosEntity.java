package com.mmorpg.entity.desert;

import com.mmorpg.combat.RpgCombat;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * Vautros : vautour squelette, harceleur aerien de la famille des squelettes du desert. Tourne au-dessus de sa cible.
 * <ul>
 *   <li>Plongeon (1,6 s) : s'eleve, replie les ailes et pique sur la cible (0,55 s), serres en avant a l'impact (0,9 s) :
 *       gros degats et lenteur, puis remonte.</li>
 *   <li>Plumes (1,2 s) : ouvre grand les ailes (tremblement), puis les claque vers l'avant (0,6 s) : eventail de cinq
 *       plumes d'os.</li>
 *   <li>Tempete (1,8 s) : se redresse et bat des ailes vers le sol ; au cri (0,9 s) une tempete de sable se leve sous la
 *       cible : elle aspire vers son centre, aveugle et use (il faut en sortir en luttant contre l'aspiration).</li>
 * </ul>
 */
public class VautrosEntity extends FlyingBoneCreature {
    private static final double HEIGHT = 3.6, ORBIT = 6.0;
    private int diveCooldown = 40, featherCooldown = 30, stormCooldown = 100, flapSound;
    private float orbit;
    private int orbitDir = 1;
    private @Nullable Vec3 wander, diveAim;
    private int wanderTicks;

    public VautrosEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "vautros", VautrosAnims.LENGTH_TICKS, VautrosAnims.STRIKE_TICKS);
        this.xpReward = 10;
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    private Vec3 forward(float partial) {
        float yaw = Mth.lerp(partial, this.yBodyRotO, this.yBodyRot) * Mth.DEG_TO_RAD;
        return new Vec3(-Mth.sin(yaw), 0, Mth.cos(yaw));
    }

    /** Poitrail (monde) : depart des plumes. */
    public Vec3 chest(float partial) {
        return this.getPosition(partial).add(forward(partial).scale(0.4)).add(0, 0.55, 0);
    }

    /** Bout d'aile (monde) ; right = aile droite. */
    public Vec3 wingTip(float partial, boolean right) {
        Vec3 f = forward(partial), side = new Vec3(-f.z, 0, f.x).scale(right ? -1.0 : 1.0);
        return this.getPosition(partial).add(side.scale(1.15)).add(f.scale(-0.3)).add(0, 0.75, 0);
    }

    /** Coeur d'ame (monde). */
    public Vec3 soulCore(float partial) {
        return this.getPosition(partial).add(forward(partial).scale(0.1)).add(0, 0.5, 0);
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case VautrosAnims.PLONGEON -> {
                diveCooldown = 120 + random.nextInt(60);
                featherCooldown = Math.max(featherCooldown, 25);
                diveAim = null;
                playSound(DesertFamilyRegistry.SND_VULT_HURT.get(), 1.2F, 0.8F);
            }
            case VautrosAnims.TEMPETE -> {
                stormCooldown = 260 + random.nextInt(80);
                featherCooldown = Math.max(featherCooldown, 30);
                diveCooldown = Math.max(diveCooldown, 40);
            }
            default -> featherCooldown = 60 + random.nextInt(30);
        }
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        if (anim == VautrosAnims.PLONGEON) {
            if (tick < 9) setDeltaMovement(getDeltaMovement().add(0, 0.05, 0));            // prend de la hauteur
            if (tick == 11) dive(target);
        } else if (anim == VautrosAnims.TEMPETE) {
            if (tick == 2) playSound(DesertFamilyRegistry.SND_VULT_CALL.get(), 1.8F, 1.0F);
            if (tick % 6 == 2) playSound(DesertFamilyRegistry.SND_VULT_FLAP.get(), 1.2F, 0.8F);
            setDeltaMovement(getDeltaMovement().multiply(0.6, 0.6, 0.6));
        } else if (anim == VautrosAnims.PLUMES && tick == 2) {
            playSound(DesertFamilyRegistry.SND_VULT_FLAP.get(), 1.0F, 0.9F);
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
            case VautrosAnims.PLONGEON -> talons(level, target);
            case VautrosAnims.PLUMES -> feathers(level, target);
            case VautrosAnims.TEMPETE -> storm(level, target);
            default -> {
            }
        }
    }

    private void dive(@Nullable LivingEntity t) {
        diveAim = t != null ? t.position().add(0, t.getBbHeight() * 0.4, 0) : position().add(forward(1.0F).scale(6)).add(0, -2, 0);
        Vec3 d = diveAim.subtract(position());
        double speed = Mth.clamp(d.length() / 7.0, 0.5, 1.6);
        setDeltaMovement(d.normalize().scale(speed));
        needsSync = true;
        dashTicks = 7;
        playSound(DesertFamilyRegistry.SND_VULT_DIVE.get(), 1.5F, 1.0F);
    }

    private void talons(ServerLevel level, @Nullable LivingEntity t) {
        dashTicks = 0;
        setDeltaMovement(getDeltaMovement().scale(0.2).add(0, 0.25, 0));
        playSound(DesertFamilyRegistry.SND_VULT_TALONS.get(), 1.3F, 0.9F + random.nextFloat() * 0.2F);
        level.sendParticles(DesertFamilyRegistry.BONE_CHIP.get(), getX(), getY() + 0.2, getZ(), 5, 0.3, 0.1, 0.3, 0.08);
        if (getY() - level.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING, getBlockX(), getBlockZ()) < 2.0)
            level.sendParticles(DesertFamilyRegistry.SAND_PUFF.get(), getX(), getY(), getZ(), 14, 0.6, 0.05, 0.6, 0.06);
        if (t == null || !canHurt(this, t) || t.distanceTo(this) > 2.4) return;
        RpgCombat.mobHit(this, t, 1.4);
        t.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 40, 1), this);
        level.sendParticles(DesertFamilyRegistry.SOUL_WISP.get(), t.getX(), t.getY() + t.getBbHeight() * 0.6, t.getZ(), 8, 0.2, 0.2, 0.2, 0.04);
    }

    private void feathers(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 from = chest(1.0F);
        Vec3 aim = t != null ? t.position().add(0, t.getBbHeight() * 0.5, 0) : from.add(forward(1.0F).scale(10)).add(0, -2, 0);
        Vec3 dir = aim.subtract(from).normalize();
        for (int i = -2; i <= 2; i++) {
            BoneShotEntity s = new BoneShotEntity(DesertFamilyRegistry.BONE_SHOT.get(), level);
            s.setup(this, BoneShotEntity.FEATHER, 0.45);
            s.setPos(from.x, from.y, from.z);
            s.setDeltaMovement(dir.yRot(i * 12.0F * Mth.DEG_TO_RAD).scale(1.15).add(0, Math.abs(i) * 0.02, 0));
            level.addFreshEntity(s);
        }
        playSound(DesertFamilyRegistry.SND_VULT_FEATHERS.get(), 1.3F, 1.0F);
        level.sendParticles(DesertFamilyRegistry.BONE_CHIP.get(), from.x, from.y, from.z, 6, 0.4, 0.2, 0.4, 0.06);
    }

    private void storm(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 at = t != null ? t.position() : position().add(forward(1.0F).scale(4));
        BlockHitResult down = level.clip(new ClipContext(at.add(0, 1.0, 0), at.add(0, -8.0, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this));
        double y = down.getType() == HitResult.Type.BLOCK ? down.getLocation().y : at.y;
        BoneHazardEntity h = new BoneHazardEntity(DesertFamilyRegistry.BONE_HAZARD.get(), level);
        h.setup(this, BoneHazardEntity.SANDSTORM, 3.2F, BoneHazardEntity.STORM_TICKS, 0.25);
        h.setPos(at.x, y + 0.02, at.z);
        level.addFreshEntity(h);
        playSound(DesertFamilyRegistry.SND_VULT_HURT.get(), 1.5F, 0.6F);
    }

    // ------------------------------------------------------------------------------------------ vol

    @Override
    protected void flight(ServerLevel level) {
        if (diveCooldown > 0) diveCooldown--;
        if (featherCooldown > 0) featherCooldown--;
        if (stormCooldown > 0) stormCooldown--;
        if (!isAlive()) return;
        if (--flapSound <= 0 && dashTicks <= 0) {
            flapSound = 16 + random.nextInt(10);
            playSound(DesertFamilyRegistry.SND_VULT_FLAP.get(), 0.5F, 0.9F + random.nextFloat() * 0.2F);
        }
        if (dashTicks > 0) {
            if (--dashTicks == 0) setDeltaMovement(getDeltaMovement().scale(0.35));
            return;
        }
        if (this.isNoAi()) {                                // vitrine : revient a sa place apres le plongeon
            if (!busy() || attack != VautrosAnims.PLONGEON || attackTick > strikeTick(attack) + 4) steer(home, 0.05, 0.25);
            return;
        }
        LivingEntity t = getTarget();
        if (busy()) {
            if (attack == VautrosAnims.PLONGEON && attackTick > strikeTick(attack) + 2 && t != null)
                steer(t.position().add(0, HEIGHT, 0), 0.05, 0.3);                       // remonte apres l'impact
            return;
        }
        if (t != null && t.isAlive()) {
            if (random.nextInt(200) == 0) orbitDir = -orbitDir;
            orbit += 0.03F * orbitDir;
            Vec3 want = t.position().add(Mth.cos(orbit) * ORBIT, HEIGHT + Mth.sin(tickCount * 0.04F) * 0.6, Mth.sin(orbit) * ORBIT);
            steer(want, 0.035, 0.32);
            face(t.position(), 10.0F);
            double d = distanceTo(t), hd = t.position().subtract(position()).horizontalDistance();
            if (!getSensing().hasLineOfSight(t) || d > 20) return;
            if (stormCooldown <= 0 && d < 12) startAttack(VautrosAnims.TEMPETE, t);
            else if (diveCooldown <= 0 && hd > 2.5 && d < 12) startAttack(VautrosAnims.PLONGEON, t);
            else if (featherCooldown <= 0 && d < 15) startAttack(VautrosAnims.PLUMES, t);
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
        DesertFamilyFx.vautrosTick(this);
    }

    @Override
    protected void clientDeathTick() {
        DesertFamilyFx.vautrosDeath(this);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return DesertFamilyRegistry.SND_VULT_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return DesertFamilyRegistry.SND_VULT_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return DesertFamilyRegistry.SND_VULT_DEATH.get();
    }
}
