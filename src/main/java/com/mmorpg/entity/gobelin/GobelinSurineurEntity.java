package com.mmorpg.entity.gobelin;

import com.mmorpg.combat.RpgCombat;
import com.mmorpg.entity.FxKind;
import com.mmorpg.entity.SkillFxEntity;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.HashSet;
import java.util.Set;

/**
 * Gobelin surineur : l'assassin de la tribu, portee MOYENNE (couleur d'effet : ombre violette).
 * <ul>
 *   <li>Volee de dagues (1,0 s, lancer 0,5 s) : 5 dagues empoisonnees en eventail, portee utile 12 blocs.</li>
 *   <li>Ruee (1,2 s, de 0,34 a 0,65 s) : fonce a travers sa cible sur 6 blocs, entaille tout ce qu'il traverse.</li>
 *   <li>Bombe fumigene (1,6 s) : nuage de 3 blocs qui aveugle et ralentit (5 s) ; il devient invisible, reapparait dans
 *       le dos de sa cible (1,0 s) et la poignarde des deux mains (1,15 s, gros degats + poison).</li>
 * </ul>
 */
public class GobelinSurineurEntity extends GoblinCreature {
    public static final int SHADOW = 0x9A5CF0, DEEP = 0x4A1A80;
    private static final int AMBUSH_TICK = 21, STAB_TICK = 23, DASH_START = 7, DASH_END = 13;
    private int throwCd = 30, dashCd = 70, smokeCd = 120;
    private Vec3 dashDir = Vec3.ZERO;
    private final Set<Integer> dashHits = new HashSet<>();

    public GobelinSurineurEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "gobelin_surineur", GobelinSurineurAnims.LENGTH_TICKS, GobelinSurineurAnims.STRIKE_TICKS);
        this.xpReward = 9;
    }

    @Override
    protected double preferredRange() {
        return 6.5;
    }

    @Override
    protected double minRange() {
        return 2.5;
    }

    @Override
    protected double chaseSpeed() {
        return 1.25;
    }

    @Override
    public double showcaseDistance(int anim) {
        return anim == GobelinSurineurAnims.LANCER ? 7.0 : anim == GobelinSurineurAnims.RUEE ? 4.5 : 3.0;
    }

    @Override
    protected void chooseAttack(ServerLevel level, LivingEntity t, double d) {
        if (d < 4.5 && smokeCd <= 0) startAttack(GobelinSurineurAnims.FUMEE, t);
        else if (d > 3.0 && d < 7.5 && dashCd <= 0) startAttack(GobelinSurineurAnims.RUEE, t);
        else if (d < 13.0 && throwCd <= 0) startAttack(GobelinSurineurAnims.LANCER, t);
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        if (anim == GobelinSurineurAnims.LANCER) {
            throwCd = 50 + random.nextInt(25);
        } else if (anim == GobelinSurineurAnims.RUEE) {
            dashCd = 90 + random.nextInt(40);
            dashHits.clear();
        } else {
            smokeCd = 220 + random.nextInt(80);
        }
    }

    @Override
    protected float turnSpeed(int anim, boolean beforeStrike) {
        return anim == GobelinSurineurAnims.RUEE && !beforeStrike ? 0.0F : super.turnSpeed(anim, beforeStrike);
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        int s = strikeTick(anim);
        if (anim == GobelinSurineurAnims.LANCER) {
            if (tick == s) volley(level, target);
        } else if (anim == GobelinSurineurAnims.RUEE) {
            if (tick == DASH_START) {
                Vec3 aim = target != null ? target.position() : ahead(4);
                dashDir = aim.subtract(position()).multiply(1, 0, 1).normalize();
                playSound(GoblinRegistry.SND_SUR_DASH.get(), 1.1F, 1.0F);
                level.addFreshEntity(SkillFxEntity.create(level, FxKind.TRAIL, position().add(0, 0.6, 0), 0.6, SHADOW, DASH_END - DASH_START + 8).follow(this));
            }
            if (tick >= DASH_START && tick < DASH_END) dashStep(level);
            if (tick == DASH_END) setDeltaMovement(dashDir.scale(0.1));
        } else {
            if (tick == s) smoke(level);
            if (tick == AMBUSH_TICK) ambush(level, target);
            if (tick == STAB_TICK) stab(level);
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
    }

    /** Main qui lance (monde) : devant et a hauteur d'epaule. */
    public Vec3 hand() {
        return ahead(0.4).add(0, 0.9, 0);
    }

    private void volley(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 o = hand();
        Vec3 aim = t != null ? t.position().add(0, t.getBbHeight() * 0.55, 0) : o.add(Vec3.directionFromRotation(0, getYRot()).scale(10));
        double dist = aim.distanceTo(o);
        aim = aim.add(0, dist * 0.04, 0);                    // compense la courbe
        for (int i = -2; i <= 2; i++) GoblinShotEntity.fire(level, this, GoblinShotEntity.DAGGER, 0.42, o, aim, 1.25, i * 11.0F);
        playSound(GoblinRegistry.SND_SUR_THROW.get(), 1.1F, 0.95F + random.nextFloat() * 0.1F);
        level.sendParticles(GoblinRegistry.SHADOW.get(), o.x, o.y, o.z, 8, 0.2, 0.15, 0.2, 0.04);
    }

    private void dashStep(ServerLevel level) {
        Vec3 step = dashDir.scale(0.95);
        move(MoverType.SELF, step);
        setDeltaMovement(0, getDeltaMovement().y, 0);
        level.sendParticles(GoblinRegistry.SHADOW.get(), getX(), getY() + 0.5, getZ(), 3, 0.2, 0.3, 0.2, 0.01);
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(0.7), e -> canHurt(this, e))) {
            if (!dashHits.add(e.getId())) continue;
            RpgCombat.mobHit(this, e, 0.95);
            e.addEffect(new MobEffectInstance(MobEffects.POISON, 60, 0), this);
            e.push(-dashDir.z * 0.3, 0.1, dashDir.x * 0.3);          // projete sur le cote
            e.needsSync = true;
            playSound(GoblinRegistry.SND_SUR_SLASH.get(), 1.1F, 1.0F + random.nextFloat() * 0.1F);
            level.addFreshEntity(SkillFxEntity.create(level, FxKind.SLASH, e.position().add(0, 0.9, 0), 1.3, SHADOW, 8)
                    .angle(getYRot() + (random.nextBoolean() ? 30 : -30)));
            level.sendParticles(net.minecraft.core.particles.ParticleTypes.CRIT, e.getX(), e.getY() + 1.0, e.getZ(), 8, 0.2, 0.3, 0.2, 0.2);
        }
    }

    private void smoke(ServerLevel level) {
        GoblinHazardEntity h = new GoblinHazardEntity(GoblinRegistry.HAZARD.get(), level);
        h.setup(this, GoblinHazardEntity.SMOKE, 3.0F, 100, 0.0);
        h.setPos(getX(), getY() + 0.02, getZ());
        level.addFreshEntity(h);
        playSound(GoblinRegistry.SND_SUR_SMOKE.get(), 1.3F, 1.0F);
        level.sendParticles(GoblinRegistry.SMOKE.get(), getX(), getY() + 0.5, getZ(), 30, 1.0, 0.5, 1.0, 0.04);
        level.addFreshEntity(SkillFxEntity.create(level, FxKind.BLINK, position().add(0, 0.7, 0), 1.2, SHADOW, 10));
        addEffect(new MobEffectInstance(MobEffects.INVISIBILITY, AMBUSH_TICK - strikeTick(GobelinSurineurAnims.FUMEE), 0, false, false));
    }

    private void ambush(ServerLevel level, @Nullable LivingEntity t) {
        removeEffect(MobEffects.INVISIBILITY);
        if (t == null) return;
        Vec3 back = Vec3.directionFromRotation(0, t.getYRot()).scale(-1.4);
        Vec3 p = t.position().add(back.x, 0, back.z);
        if (level.noCollision(this, getBoundingBox().move(p.subtract(position())))) teleportTo(p.x, p.y, p.z);
        float yaw = (float) (Mth.atan2(t.getZ() - getZ(), t.getX() - getX()) * Mth.RAD_TO_DEG) - 90.0F;
        setYRot(yaw);
        yBodyRot = yHeadRot = yaw;
        playSound(GoblinRegistry.SND_SUR_AMBUSH.get(), 1.2F, 1.0F);
        level.addFreshEntity(SkillFxEntity.create(level, FxKind.BLINK, position().add(0, 0.7, 0), 1.0, SHADOW, 10));
        level.sendParticles(GoblinRegistry.SMOKE.get(), getX(), getY() + 0.6, getZ(), 10, 0.3, 0.4, 0.3, 0.02);
    }

    private void stab(ServerLevel level) {
        boolean any = false;
        for (LivingEntity e : cone(level, 2.2, 60)) {
            RpgCombat.mobHit(this, e, 1.6);
            e.addEffect(new MobEffectInstance(MobEffects.POISON, 80, 1), this);
            any = true;
            level.sendParticles(net.minecraft.core.particles.ParticleTypes.CRIT, e.getX(), e.getY() + 1.0, e.getZ(), 14, 0.2, 0.3, 0.2, 0.3);
        }
        playSound(GoblinRegistry.SND_SUR_SLASH.get(), 1.3F, any ? 0.8F : 1.0F);
        Vec3 c = ahead(0.9).add(0, 0.8, 0);
        level.addFreshEntity(SkillFxEntity.create(level, FxKind.SLASH, c, 1.2, SHADOW, 8).angle(getYRot() + 90));
        level.addFreshEntity(SkillFxEntity.create(level, FxKind.MARK, c.add(0, 0.8, 0), 0.6, DEEP, 20));
        level.sendParticles(GoblinRegistry.SHADOW.get(), c.x, c.y, c.z, 14, 0.3, 0.3, 0.3, 0.06);
    }

    @Override
    protected void serverTick(ServerLevel level) {
        if (throwCd > 0) throwCd--;
        if (dashCd > 0) dashCd--;
        if (smokeCd > 0) smokeCd--;
    }

    @Override
    protected void clientTick() {
        GoblinFx.surineurTick(this);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return GoblinRegistry.SND_SUR_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return GoblinRegistry.SND_SUR_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return GoblinRegistry.SND_SUR_DEATH.get();
    }
}
