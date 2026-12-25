package com.mmorpg.entity.gobelin;

import com.mmorpg.combat.RpgCombat;
import com.mmorpg.entity.FxKind;
import com.mmorpg.entity.SkillFxEntity;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.HashSet;
import java.util.Set;

/**
 * Gobelin cogneur : la brute de la tribu, portee COURTE (couleur d'effet : braise orange).
 * <ul>
 *   <li>Coup de massue (1,1 s, frappe 0,55 s) : cone de 2,8 blocs devant lui, gros degats, recul ; le sol se fend.</li>
 *   <li>Tourbillon (1,6 s, de 0,6 a 1,2 s) : deux tours massue tendue, cercle de 3 blocs, touche jusqu'a 3 fois.</li>
 *   <li>Bond ecrasant (1,5 s, atterrissage 0,85 s) : saute sur une cible a 4-9 blocs (cercle d'alerte au point
 *       d'arrivee), onde de choc de 3,5 blocs qui projette en l'air et ralentit.</li>
 * </ul>
 */
public class GobelinCogneurEntity extends GoblinCreature {
    public static final int EMBER = 0xFF8A2A, EARTH = 0xC08A50;
    private int swingCd = 20, whirlCd = 60, leapCd = 80;
    private @Nullable Vec3 landing;
    private final Set<Integer> whirlHits = new HashSet<>();

    public GobelinCogneurEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "gobelin_cogneur", GobelinCogneurAnims.LENGTH_TICKS, GobelinCogneurAnims.STRIKE_TICKS);
        this.xpReward = 9;
    }

    @Override
    protected double preferredRange() {
        return 2.2;
    }

    @Override
    public double showcaseDistance(int anim) {
        return anim == GobelinCogneurAnims.BOND ? 7.0 : anim == GobelinCogneurAnims.TOURBILLON ? 1.8 : 2.2;
    }

    /** Tete de la massue (monde) : devant et au-dessus de la main droite. */
    public Vec3 clubHead() {
        return ahead(1.0).add(0, 1.0, 0);
    }

    @Override
    protected void chooseAttack(ServerLevel level, LivingEntity t, double d) {
        int near = victims(level, position(), 3.2, 2.5).size();
        if (d < 3.0 && (near >= 2 || random.nextInt(3) == 0) && whirlCd <= 0) startAttack(GobelinCogneurAnims.TOURBILLON, t);
        else if (d < 2.9 && swingCd <= 0) startAttack(GobelinCogneurAnims.COUP, t);
        else if (d > 4.0 && d < 9.0 && leapCd <= 0 && onGround()) startAttack(GobelinCogneurAnims.BOND, t);
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        if (anim == GobelinCogneurAnims.COUP) {
            swingCd = 30 + random.nextInt(15);
            playSound(GoblinRegistry.SND_COG_SWING.get(), 1.0F, 0.95F + random.nextFloat() * 0.1F);
        } else if (anim == GobelinCogneurAnims.TOURBILLON) {
            whirlCd = 110 + random.nextInt(40);
            whirlHits.clear();
            playSound(GoblinRegistry.SND_COG_WHIRL.get(), 1.1F, 1.0F);
        } else {
            leapCd = 140 + random.nextInt(60);
            Vec3 goal = target.position().add(lead(target, 8, 2.0));
            Vec3 back = position().subtract(goal).multiply(1, 0, 1);
            landing = groundAt(level, back.lengthSqr() > 1.0 ? goal.add(back.normalize().scale(1.1)) : goal);
            // cercle d'alerte au point d'arrivee, le temps du saut
            level.addFreshEntity(SkillFxEntity.create(level, FxKind.CIRCLE, landing.add(0, 0.05, 0), 3.5, EMBER, strikeTick(anim) + 2));
            playSound(GoblinRegistry.SND_COG_LEAP.get(), 1.2F, 1.0F);
        }
    }

    private Vec3 groundAt(ServerLevel level, Vec3 p) {
        BlockHitResult down = level.clip(new ClipContext(p.add(0, 2.0, 0), p.add(0, -6.0, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this));
        return down.getType() == HitResult.Type.BLOCK ? down.getLocation() : p;
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        int s = strikeTick(anim);
        if (anim == GobelinCogneurAnims.TOURBILLON) {
            if (tick >= s && tick <= s + 12) {
                if ((tick - s) % 4 == 0) {
                    whirlHits.clear();             // jusqu'a 3 coups par victime
                    level.sendParticles(GoblinRegistry.DEBRIS.get(), getX(), getY() + 0.1, getZ(), 6, 1.4, 0.05, 1.4, 0.08);
                }
                for (LivingEntity e : victims(level, position(), 3.0, 2.2)) {
                    if (!whirlHits.add(e.getId())) continue;
                    RpgCombat.mobHit(this, e, 0.45);
                    Vec3 out = e.position().subtract(position()).multiply(1, 0, 1).normalize();
                    e.push(out.x * 0.35, 0.12, out.z * 0.35);
                    e.needsSync = true;
                }
                if (target != null && !isNoAi()) getNavigation().moveTo(target, 0.6);   // avance en tournant
            }
            if (tick == s) {
                level.addFreshEntity(SkillFxEntity.create(level, FxKind.WHIRL, position().add(0, 0.6, 0), 2.8, EMBER, 14).follow(this));
                level.addFreshEntity(SkillFxEntity.create(level, FxKind.RING, position().add(0, 0.08, 0), 3.0, EARTH, 18));
            }
        } else if (anim == GobelinCogneurAnims.BOND) {
            if (tick == 7 && landing != null) leap(landing, s - 8, 2.2);
            if (tick == s) land(level);
        } else if (tick == s) {
            onStrike(level, anim, target);
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        Vec3 hit = ahead(1.6);
        boolean any = false;
        for (LivingEntity e : cone(level, 2.8, 55)) {
            RpgCombat.mobHit(this, e, 1.25);
            Vec3 f = Vec3.directionFromRotation(0, getYRot());
            e.push(f.x * 0.7, 0.25, f.z * 0.7);
            e.needsSync = true;
            any = true;
        }
        playSound(GoblinRegistry.SND_COG_IMPACT.get(), 1.2F, any ? 0.9F : 1.05F);
        level.addFreshEntity(SkillFxEntity.create(level, FxKind.CRACKS, hit.add(0, 0.05, 0), 1.6, EMBER, 30));
        level.addFreshEntity(SkillFxEntity.create(level, FxKind.SHOCKWAVE, hit.add(0, 0.05, 0), 1.4, EARTH, 12));
        level.sendParticles(GoblinRegistry.DEBRIS.get(), hit.x, hit.y + 0.15, hit.z, 14, 0.35, 0.05, 0.35, 0.18);
        level.sendParticles(GoblinRegistry.EMBER.get(), hit.x, hit.y + 0.2, hit.z, 10, 0.3, 0.1, 0.3, 0.06);
    }

    private void land(ServerLevel level) {
        Vec3 c = position();
        for (LivingEntity e : victims(level, c, 3.5, 2.5)) {
            double k = 1.0 - Math.min(1.0, e.distanceTo(this) / 4.0) * 0.5;
            RpgCombat.mobHit(this, e, 1.1 * k);
            Vec3 out = e.position().subtract(c).multiply(1, 0, 1).normalize();
            e.push(out.x * 0.5, 0.55, out.z * 0.5);
            e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 50, 2), this);
            e.needsSync = true;
        }
        setDeltaMovement(Vec3.ZERO);
        playSound(GoblinRegistry.SND_COG_LAND.get(), 1.6F, 0.9F + random.nextFloat() * 0.1F);
        level.addFreshEntity(SkillFxEntity.create(level, FxKind.SHOCKWAVE, c.add(0, 0.05, 0), 3.6, EMBER, 16));
        level.addFreshEntity(SkillFxEntity.create(level, FxKind.CRACKS, c.add(0, 0.04, 0), 3.0, EMBER, 50));
        level.addFreshEntity(SkillFxEntity.create(level, FxKind.RING, c.add(0, 0.1, 0), 4.2, EARTH, 14));
        for (int i = 0; i < 28; i++) {
            double a = random.nextDouble() * Math.PI * 2, r = 0.6 + random.nextDouble() * 2.8, s = 0.12 + random.nextDouble() * 0.15;
            level.sendParticles(GoblinRegistry.DEBRIS.get(), c.x + Math.cos(a) * r, c.y + 0.15, c.z + Math.sin(a) * r, 0,
                    Math.cos(a) * 0.08, s * 2.4, Math.sin(a) * 0.08, 1.0);
        }
        level.sendParticles(GoblinRegistry.EMBER.get(), c.x, c.y + 0.3, c.z, 18, 1.2, 0.1, 1.2, 0.05);
        landing = null;
    }

    @Override
    protected void serverTick(ServerLevel level) {
        if (swingCd > 0) swingCd--;
        if (whirlCd > 0) whirlCd--;
        if (leapCd > 0) leapCd--;
    }

    @Override
    protected void clientTick() {
        GoblinFx.cogneurTick(this);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return GoblinRegistry.SND_COG_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return GoblinRegistry.SND_COG_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return GoblinRegistry.SND_COG_DEATH.get();
    }
}
