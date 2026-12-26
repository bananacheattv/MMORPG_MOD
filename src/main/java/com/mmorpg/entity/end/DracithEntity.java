package com.mmorpg.entity.end;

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
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.HashSet;
import java.util.Set;

/**
 * Dracith : petit dragon du Neant, harceleur aerien de la famille de l'End. Tournoie autour de sa cible, un peu au-dessus.
 * <ul>
 *   <li>Souffle (1,7 s, courte portee, 7 blocs) : se cabre et gonfle la gorge (telegraphe), puis crache de 0,75 a 1,4 s un
 *       jet de neant conique qui balaie de gauche a droite : degats toutes les 3 ticks et faiblesse a qui reste dans le cone.</li>
 *   <li>Boule (1,3 s, longue portee, 6 a 16 blocs) : recule la tete et crache une boule de neant lente ; elle eclate a
 *       l'impact (degats de zone) et laisse une nappe de neant au sol qui ronge et ralentit.</li>
 *   <li>Ruee (1,4 s, moyenne portee, 4 a 12 blocs) : replie les ailes et fond en vrille a travers la cible (0,45 s) : gros
 *       degats et projection au passage, puis freine ailes ouvertes. Esquivable de cote.</li>
 * </ul>
 */
public class DracithEntity extends FlyingEndCreature {
    private static final double HEIGHT = 2.6, ORBIT = 6.5, BREATH_RANGE = 7.0;
    private int breathCooldown = 30, orbCooldown = 50, dashCooldown = 80, flapSound;
    private float orbit, breathYaw;
    private int orbitDir = 1;
    private @Nullable Vec3 wander;
    private int wanderTicks;
    private final Set<Integer> dashHit = new HashSet<>();

    public DracithEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "dracith", DracithAnims.LENGTH_TICKS, DracithAnims.STRIKE_TICKS);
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

    /** Gueule (monde). */
    public Vec3 mouth(float partial) {
        return this.getPosition(partial).add(forward(partial).scale(1.0)).add(0, 0.45, 0);
    }

    /** Coeur de neant (monde). */
    public Vec3 core(float partial) {
        return this.getPosition(partial).add(forward(partial).scale(0.1)).add(0, 0.48, 0);
    }

    /** Direction du jet du souffle a l'instant (balayage de gauche a droite pendant le jet). */
    public Vec3 breathDir(float partial) {
        float ms = animMillis(DracithAnims.SOUFFLE);
        float sweep = ms < 950 ? 0 : ms < 1200 ? -20.0F * (ms - 950) / 250.0F : -20.0F + 40.0F * Math.min(1.0F, (ms - 1200) / 200.0F);
        return forward(partial).yRot(-sweep * Mth.DEG_TO_RAD).add(0, -0.35, 0).normalize();
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case DracithAnims.SOUFFLE -> {
                breathCooldown = 110 + random.nextInt(40);
                orbCooldown = Math.max(orbCooldown, 25);
                playSound(EndFamilyRegistry.SND_DRAC_INHALE.get(), 1.2F, 1.0F);
            }
            case DracithAnims.RUEE -> {
                dashCooldown = 140 + random.nextInt(60);
                orbCooldown = Math.max(orbCooldown, 25);
                dashHit.clear();
                playSound(EndFamilyRegistry.SND_DRAC_HURT.get(), 1.2F, 0.8F);
            }
            default -> orbCooldown = 70 + random.nextInt(30);
        }
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        if (anim == DracithAnims.SOUFFLE) {
            setDeltaMovement(getDeltaMovement().scale(0.7));
            if (tick == strikeTick(anim)) breathYaw = getYRot();
            if (tick >= strikeTick(anim) && tick <= 28 && (tick - strikeTick(anim)) % 3 == 0) breath(level, tick);
        } else if (anim == DracithAnims.RUEE) {
            if (tick < 8) setDeltaMovement(getDeltaMovement().add(0, 0.02, 0));
            if (tick == 9) dash(target);
            if (dashTicks > 0) dashContact(level);
        } else if (anim == DracithAnims.BOULE && tick == 3) {
            playSound(EndFamilyRegistry.SND_DRAC_FLAP.get(), 1.0F, 0.9F);
        }
        super.onAttackTick(level, anim, tick, target);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        if (attack == DracithAnims.SOUFFLE) return beforeStrike ? 10.0F : 1.5F;
        return dashTicks > 0 ? 0.0F : beforeStrike ? 12.0F : 4.0F;
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == DracithAnims.SOUFFLE) playSound(EndFamilyRegistry.SND_DRAC_BREATH.get(), 1.6F, 1.0F);
        else if (anim == DracithAnims.BOULE) orb(level, target);
    }

    /** Jet conique : degats a qui est dans le cone (7 blocs, ~32 degres) dans l'axe balaye du souffle. */
    private void breath(ServerLevel level, int tick) {
        Vec3 m = mouth(1.0F), dir = breathDir(1.0F);
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new AABB(m, m).inflate(BREATH_RANGE), e -> canHurt(this, e))) {
            Vec3 to = e.position().add(0, e.getBbHeight() * 0.5, 0).subtract(m);
            double d = to.length();
            if (d > BREATH_RANGE || d < 0.01 || to.normalize().dot(dir) < 0.84) continue;
            RpgCombat.mobHit(this, e, 0.32);
            e.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 60, 0), this);
            level.sendParticles(EndFamilyRegistry.STAR_SPARK.get(), e.getX(), e.getY() + e.getBbHeight() * 0.6, e.getZ(), 3, 0.2, 0.2, 0.2, 0.02);
        }
        if (tick % 6 == 3) level.sendParticles(EndFamilyRegistry.END_DUST.get(), m.x + dir.x * 5, m.y + dir.y * 5, m.z + dir.z * 5, 3, 0.4, 0.1, 0.4, 0.02);
    }

    private void orb(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 from = mouth(1.0F);
        Vec3 aim = t != null ? t.position().add(t.getDeltaMovement().scale(6)).add(0, t.getBbHeight() * 0.4, 0) : from.add(forward(1.0F).scale(10)).add(0, -2, 0);
        Vec3 d = aim.subtract(from);
        double speed = 0.62, time = d.length() / speed;
        EndShotEntity s = new EndShotEntity(EndFamilyRegistry.END_SHOT.get(), level);
        s.setup(this, EndShotEntity.ORB, 0.85);
        s.setPos(from.x, from.y, from.z);
        s.setDeltaMovement(d.normalize().scale(speed).add(0, 0.006 * time * 0.5, 0));       // compense la legere chute
        level.addFreshEntity(s);
        playSound(EndFamilyRegistry.SND_DRAC_ORB.get(), 1.4F, 1.0F);
        level.sendParticles(EndFamilyRegistry.VOID_FLAME.get(), from.x, from.y, from.z, 5, 0.1, 0.1, 0.1, 0.03);
    }

    private void dash(@Nullable LivingEntity t) {
        Vec3 aim = t != null ? t.position().add(0, t.getBbHeight() * 0.5 - 0.45, 0) : position().add(forward(1.0F).scale(6));   // le corps (0,45 au-dessus des pieds) traverse la cible
        Vec3 d = aim.subtract(position());
        Vec3 through = aim.add(d.normalize().scale(3.0));                 // traverse la cible et continue
        Vec3 path = through.subtract(position());
        double speed = Mth.clamp(path.length() / 9.0, 0.7, 1.5);
        setDeltaMovement(path.normalize().scale(speed));
        needsSync = true;
        dashTicks = 9;
        playSound(EndFamilyRegistry.SND_DRAC_DASH.get(), 1.5F, 1.0F);
    }

    private void dashContact(ServerLevel level) {
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(0.9), e -> canHurt(this, e) && !dashHit.contains(e.getId()))) {
            dashHit.add(e.getId());
            RpgCombat.mobHit(this, e, 1.3);
            Vec3 v = getDeltaMovement().normalize();
            Vec3 side = new Vec3(-v.z, 0, v.x);
            if (side.dot(e.position().subtract(position())) < 0) side = side.scale(-1);
            e.push(side.x * 0.6 + v.x * 0.3, 0.3, side.z * 0.6 + v.z * 0.3);
            e.needsSync = true;
            playSound(EndFamilyRegistry.SND_DRAC_BITE.get(), 1.3F, 0.9F + random.nextFloat() * 0.2F);
            level.sendParticles(EndFamilyRegistry.STAR_SPARK.get(), e.getX(), e.getY() + e.getBbHeight() * 0.6, e.getZ(), 8, 0.3, 0.3, 0.3, 0.06);
            level.sendParticles(EndFamilyRegistry.OBSIDIAN_CHIP.get(), e.getX(), e.getY() + e.getBbHeight() * 0.6, e.getZ(), 4, 0.2, 0.2, 0.2, 0.1);
        }
    }

    // ------------------------------------------------------------------------------------------ vol

    @Override
    protected void flight(ServerLevel level) {
        if (breathCooldown > 0) breathCooldown--;
        if (orbCooldown > 0) orbCooldown--;
        if (dashCooldown > 0) dashCooldown--;
        if (!isAlive()) return;
        if (--flapSound <= 0 && dashTicks <= 0) {
            flapSound = 12 + random.nextInt(8);
            playSound(EndFamilyRegistry.SND_DRAC_FLAP.get(), 0.45F, 0.95F + random.nextFloat() * 0.2F);
        }
        if (dashTicks > 0) {
            if (--dashTicks == 0) setDeltaMovement(getDeltaMovement().scale(0.3));
            return;
        }
        if (this.isNoAi()) {                                 // vitrine : revient a sa place apres la ruee
            if (!busy() || attack != DracithAnims.RUEE || attackTick > strikeTick(attack) + 6) steer(home, 0.05, 0.25);
            return;
        }
        LivingEntity t = getTarget();
        if (busy()) {
            if (attack == DracithAnims.RUEE && attackTick > strikeTick(attack) + 4 && t != null) steer(t.position().add(0, HEIGHT, 0), 0.05, 0.3);
            return;
        }
        if (t != null && t.isAlive()) {
            if (random.nextInt(160) == 0) orbitDir = -orbitDir;
            orbit += 0.035F * orbitDir;
            double radius = breathCooldown <= 0 ? 3.5 : ORBIT;                // se rapproche quand le souffle est pret
            Vec3 want = t.position().add(Mth.cos(orbit) * radius, HEIGHT + Mth.sin(tickCount * 0.05F) * 0.5, Mth.sin(orbit) * radius);
            steer(want, 0.04, 0.34);
            face(t.position(), 12.0F);
            double d = distanceTo(t);
            if (!getSensing().hasLineOfSight(t) || d > 22) return;
            if (breathCooldown <= 0 && d < BREATH_RANGE - 0.5) startAttack(DracithAnims.SOUFFLE, t);
            else if (dashCooldown <= 0 && d > 4 && d < 12) startAttack(DracithAnims.RUEE, t);
            else if (orbCooldown <= 0 && d > 5 && d < 17) startAttack(DracithAnims.BOULE, t);
        } else {
            if (home == null) home = position();
            if (--wanderTicks <= 0 || wander == null) {
                wanderTicks = 50 + random.nextInt(60);
                wander = home.add((random.nextDouble() - 0.5) * 14, 2 + random.nextDouble() * 3, (random.nextDouble() - 0.5) * 14);
            }
            steer(wander, 0.02, 0.2);
            if (getDeltaMovement().horizontalDistanceSqr() > 0.002) face(position().add(getDeltaMovement()), 7.0F);
        }
    }

    @Override
    protected void clientTick() {
        EndFamilyFx.dracithTick(this);
    }

    @Override
    protected void clientDeathTick() {
        EndFamilyFx.dracithDeath(this);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return EndFamilyRegistry.SND_DRAC_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return EndFamilyRegistry.SND_DRAC_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return EndFamilyRegistry.SND_DRAC_DEATH.get();
    }
}
