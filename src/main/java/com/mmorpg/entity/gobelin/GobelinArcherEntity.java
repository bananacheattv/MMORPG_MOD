package com.mmorpg.entity.gobelin;

import com.mmorpg.entity.FxKind;
import com.mmorpg.entity.SkillFxEntity;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * Gobelin archer : portee LONGUE, il garde ses distances (13 blocs) et recule quand on le colle.
 * <ul>
 *   <li>Tir charge : bande lentement son arc (la pointe de cristal s'illumine) puis decoche une fleche tres rapide.</li>
 *   <li>Pluie de fleches : tire vers le ciel, un cercle turquoise marque la zone, puis une averse de fleches s'y abat.</li>
 *   <li>Saut en arriere : bondit pour reprendre ses distances et decoche en plein vol une fleche entravante qui cloue
 *       la cible au sol (lenteur extreme).</li>
 * </ul>
 */
public class GobelinArcherEntity extends GoblinCreature {
    public static final int CRYSTAL = 0x3CE0D0, DEEP = 0x11625E;
    private static final int RAIN_START = 21, RAIN_END = 31, LEAP_TICK = 2;
    private static final double RAIN_RADIUS = 3.2;
    private int shotCd = 25, rainCd = 90, leapCd = 60;
    private @Nullable Vec3 rainCenter;

    public GobelinArcherEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "gobelin_archer", GobelinArcherAnims.LENGTH_TICKS, GobelinArcherAnims.STRIKE_TICKS);
        this.xpReward = 9;
    }

    @Override
    protected double preferredRange() {
        return 13.0;
    }

    @Override
    protected double minRange() {
        return 6.0;
    }

    @Override
    public double showcaseDistance(int anim) {
        return anim == GobelinArcherAnims.TIR ? 8.0 : anim == GobelinArcherAnims.PLUIE ? 7.5 : 3.5;
    }

    @Override
    public double showcaseSpan(int anim) {
        return anim == GobelinArcherAnims.PIEGE ? 8.5 : showcaseDistance(anim);
    }

    @Override
    protected void chooseAttack(ServerLevel level, LivingEntity t, double d) {
        if (d < 5.5 && leapCd <= 0) startAttack(GobelinArcherAnims.PIEGE, t);
        else if (d > 6.0 && d < 20.0 && rainCd <= 0) startAttack(GobelinArcherAnims.PLUIE, t);
        else if (d < 22.0 && shotCd <= 0) startAttack(GobelinArcherAnims.TIR, t);
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        if (anim == GobelinArcherAnims.TIR) shotCd = 30 + random.nextInt(20);
        else if (anim == GobelinArcherAnims.PLUIE) rainCd = 160 + random.nextInt(60);
        else leapCd = 120 + random.nextInt(40);
        playSound(GoblinRegistry.SND_ARC_DRAW.get(), 1.0F, 0.95F + random.nextFloat() * 0.1F);
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        int s = strikeTick(anim);
        if (anim == GobelinArcherAnims.TIR) {
            if (tick == s) aimedShot(level, target);
        } else if (anim == GobelinArcherAnims.PLUIE) {
            if (tick == s) skyShot(level, target);
            if (rainCenter != null && tick >= RAIN_START && tick < RAIN_END) rain(level, rainCenter);
            if (tick == RAIN_END) rainCenter = null;
        } else {
            if (tick == LEAP_TICK) leapBack(level, target);
            if (tick == s) snare(level, target);
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
    }

    /** Pointe de la fleche encochee (monde) : devant, a hauteur d'epaule. */
    public Vec3 bow() {
        return ahead(0.7).add(0, 1.05, 0);
    }

    private Vec3 aimAt(@Nullable LivingEntity t, Vec3 o, double speed, double gravity) {
        Vec3 aim = t != null ? t.position().add(lead(t, 6, 2.5)).add(0, t.getBbHeight() * 0.55, 0)
                : o.add(Vec3.directionFromRotation(0, getYRot()).scale(12));
        double ticks = aim.distanceTo(o) / speed;
        return aim.add(0, 0.5 * gravity * ticks * ticks, 0);              // compense la chute
    }

    private void aimedShot(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 o = bow();
        GoblinShotEntity.fire(level, this, GoblinShotEntity.ARROW, 1.35, o, aimAt(t, o, 2.4, GoblinShotEntity.gravityOf(GoblinShotEntity.ARROW)), 2.4, 0);
        release(level, o, 1.0F);
    }

    private void release(ServerLevel level, Vec3 o, float pitch) {
        playSound(GoblinRegistry.SND_ARC_SHOT.get(), 1.2F, pitch * (0.95F + random.nextFloat() * 0.1F));
        level.addFreshEntity(SkillFxEntity.create(level, FxKind.BURST, o, 0.7, CRYSTAL, 6));
        level.sendParticles(GoblinRegistry.SPARK.get(), o.x, o.y, o.z, 8, 0.15, 0.15, 0.15, 0.05);
    }

    private void skyShot(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 o = bow().add(0, 0.4, 0);
        GoblinShotEntity up = GoblinShotEntity.fire(level, this, GoblinShotEntity.FLARE, 0, o, o.add(Vec3.directionFromRotation(0, getYRot()).scale(0.4)).add(0, 3, 0), 1.8, 0);
        up.setNoGravity(true);
        release(level, o, 0.9F);
        Vec3 c = t != null ? t.position() : ahead(8);
        rainCenter = groundAt(level, c);
        level.addFreshEntity(SkillFxEntity.create(level, FxKind.CIRCLE, rainCenter.add(0, 0.05, 0), RAIN_RADIUS, CRYSTAL, RAIN_END - strikeTick(GobelinArcherAnims.PLUIE) + 4));
    }

    private void rain(ServerLevel level, Vec3 c) {
        if (getTick() % 3 == 0) playSound(GoblinRegistry.SND_ARC_RAIN.get(), 1.1F, 0.9F + random.nextFloat() * 0.2F);
        for (int i = 0; i < 2; i++) {
            double a = random.nextDouble() * Math.PI * 2, r = Math.sqrt(random.nextDouble()) * RAIN_RADIUS;
            Vec3 hit = c.add(Math.cos(a) * r, 0, Math.sin(a) * r);
            Vec3 from = hit.add(-0.8, 9.0, 0.4);
            GoblinShotEntity s = new GoblinShotEntity(GoblinRegistry.SHOT.get(), level);
            s.setup(this, GoblinShotEntity.RAIN, 0.35);
            s.setPos(from.x, from.y, from.z);
            s.setDeltaMovement(hit.subtract(from).normalize().scale(1.5));
            level.addFreshEntity(s);
        }
    }

    private int getTick() {
        return attackTick;
    }

    private void leapBack(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 away = t != null ? position().subtract(t.position()).multiply(1, 0, 1) : Vec3.directionFromRotation(0, getYRot()).scale(-1);
        if (away.lengthSqr() < 1.0E-4) away = Vec3.directionFromRotation(0, getYRot()).scale(-1);
        Vec3 to = groundAt(level, position().add(away.normalize().scale(4.5)));
        leap(to, 10, 1.5);
        playSound(GoblinRegistry.SND_ARC_LEAP.get(), 1.1F, 1.0F);
        level.sendParticles(net.minecraft.core.particles.ParticleTypes.POOF, getX(), getY() + 0.1, getZ(), 8, 0.3, 0.05, 0.3, 0.02);
    }

    private void snare(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 o = bow();
        GoblinShotEntity.fire(level, this, GoblinShotEntity.SNARE, 0.7, o, aimAt(t, o, 2.0, GoblinShotEntity.gravityOf(GoblinShotEntity.SNARE)), 2.0, 0);
        release(level, o, 1.15F);
    }

    private Vec3 groundAt(ServerLevel level, Vec3 p) {
        BlockHitResult down = level.clip(new ClipContext(p.add(0, 2.0, 0), p.add(0, -6.0, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this));
        return down.getType() == HitResult.Type.BLOCK ? down.getLocation() : p;
    }

    @Override
    protected void serverTick(ServerLevel level) {
        if (shotCd > 0) shotCd--;
        if (rainCd > 0) rainCd--;
        if (leapCd > 0) leapCd--;
    }

    @Override
    protected void clientTick() {
        GoblinFx.archerTick(this);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return GoblinRegistry.SND_ARC_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(net.minecraft.world.damagesource.DamageSource source) {
        return GoblinRegistry.SND_ARC_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return GoblinRegistry.SND_ARC_DEATH.get();
    }
}
