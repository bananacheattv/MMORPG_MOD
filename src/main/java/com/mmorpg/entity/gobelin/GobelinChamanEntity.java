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

import java.util.List;

/**
 * Gobelin chaman : lanceur de SORTS, portee moyenne/longue (10 blocs), fragile ; il appuie les autres gobelins.
 * <ul>
 *   <li>Eclair : un cercle jaune marque le sol sous la cible, puis la foudre s'y abat (on peut l'esquiver).</li>
 *   <li>Totem de foudre : il plante un totem qui foudroie l'ennemi le plus proche toutes les secondes et soigne les
 *       gobelins autour de lui (8 s).</li>
 *   <li>Orbes : trois orbes electriques lents qui poursuivent la cible et eclatent au contact.</li>
 * </ul>
 */
public class GobelinChamanEntity extends GoblinCreature {
    public static final int ELEC = 0xFFD84A, DEEP = 0xB07010;
    private static final double BOLT_RADIUS = 1.9;
    private static final int ORB_GAP = 4;
    private int boltCd = 20, totemCd = 60, orbCd = 50;
    private @Nullable Vec3 boltSpot;

    public GobelinChamanEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "gobelin_chaman", GobelinChamanAnims.LENGTH_TICKS, GobelinChamanAnims.STRIKE_TICKS);
        this.xpReward = 11;
    }

    @Override
    protected double preferredRange() {
        return 10.0;
    }

    @Override
    protected double minRange() {
        return 5.0;
    }

    @Override
    protected double chaseSpeed() {
        return 0.95;
    }

    @Override
    public double showcaseDistance(int anim) {
        return anim == GobelinChamanAnims.TOTEM ? 4.5 : 7.0;
    }

    @Override
    protected void chooseAttack(ServerLevel level, LivingEntity t, double d) {
        if (d < 12.0 && totemCd <= 0) startAttack(GobelinChamanAnims.TOTEM, t);
        else if (d < 16.0 && boltCd <= 0) startAttack(GobelinChamanAnims.ECLAIR, t);
        else if (d < 14.0 && orbCd <= 0) startAttack(GobelinChamanAnims.ORBES, t);
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        playSound(GoblinRegistry.SND_CHA_CHANT.get(), 1.1F, 0.95F + random.nextFloat() * 0.1F);
        if (anim == GobelinChamanAnims.ECLAIR) {
            boltCd = 50 + random.nextInt(30);
            boltSpot = groundAt(level, target.position().add(lead(target, strikeTick(anim), 3.0)));
            level.addFreshEntity(SkillFxEntity.create(level, FxKind.CIRCLE, boltSpot.add(0, 0.05, 0), BOLT_RADIUS, ELEC, strikeTick(anim) + 4));
        } else if (anim == GobelinChamanAnims.TOTEM) {
            totemCd = 260 + random.nextInt(80);
        } else {
            orbCd = 70 + random.nextInt(40);
        }
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        int s = strikeTick(anim);
        if (anim == GobelinChamanAnims.ORBES) {
            if (tick == s || tick == s + ORB_GAP || tick == s + 2 * ORB_GAP) orb(level, target, (tick - s) / ORB_GAP);
        } else if (tick == s) {
            onStrike(level, anim, target);
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == GobelinChamanAnims.ECLAIR) bolt(level);
        else totem(level);
    }

    /** Coeur du baton (monde), pendant les sorts. */
    public Vec3 staffTip() {
        return ahead(0.5).add(0, 2.1, 0);
    }

    /** Main gauche qui pousse les orbes (monde). */
    public Vec3 palm() {
        Vec3 side = Vec3.directionFromRotation(0, getYRot() - 90.0F);
        return ahead(0.7).add(side.scale(0.3)).add(0, 1.1, 0);
    }

    private void bolt(ServerLevel level) {
        Vec3 c = boltSpot != null ? boltSpot : ahead(6);
        boltSpot = null;
        level.addFreshEntity(SkillFxEntity.create(level, FxKind.CHAIN, c, 0.35, ELEC, 9)
                .points(List.of(c.add(0.6, 10, -0.4), c.add(-0.4, 6.5, 0.3), c.add(0.3, 3.0, -0.2), c.add(0, 0.05, 0))));
        level.addFreshEntity(SkillFxEntity.create(level, FxKind.PILLAR, c, 0.9, ELEC, 10));
        level.addFreshEntity(SkillFxEntity.create(level, FxKind.CRACKS, c.add(0, 0.04, 0), BOLT_RADIUS, ELEC, 30));
        level.addFreshEntity(SkillFxEntity.create(level, FxKind.RING, c.add(0, 0.08, 0), BOLT_RADIUS + 0.6, 0xFFFFFF, 10));
        level.sendParticles(GoblinRegistry.ZAP.get(), c.x, c.y + 0.3, c.z, 24, 0.6, 0.4, 0.6, 0.15);
        level.sendParticles(GoblinRegistry.DEBRIS.get(), c.x, c.y + 0.15, c.z, 8, 0.4, 0.05, 0.4, 0.15);
        playSound(GoblinRegistry.SND_CHA_BOLT.get(), 2.0F, 0.9F + random.nextFloat() * 0.15F);
        for (LivingEntity e : victims(level, c, BOLT_RADIUS, 3.0)) {
            RpgCombat.mobHit(this, e, 1.55);
            e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 30, 2), this);
        }
    }

    private void totem(ServerLevel level) {
        Vec3 p = groundAt(level, ahead(1.8));
        GoblinHazardEntity h = new GoblinHazardEntity(GoblinRegistry.HAZARD.get(), level);
        h.setup(this, GoblinHazardEntity.TOTEM, 6.0F, 160, 0.45);
        h.setPos(p.x, p.y + 0.02, p.z);
        level.addFreshEntity(h);
        playSound(GoblinRegistry.SND_CHA_TOTEM.get(), 1.4F, 1.0F);
        level.addFreshEntity(SkillFxEntity.create(level, FxKind.SHOCKWAVE, p.add(0, 0.05, 0), 2.2, ELEC, 12));
        level.addFreshEntity(SkillFxEntity.create(level, FxKind.PILLAR, p, 0.6, ELEC, 12));
        level.sendParticles(GoblinRegistry.DEBRIS.get(), p.x, p.y + 0.15, p.z, 10, 0.3, 0.05, 0.3, 0.16);
        level.sendParticles(GoblinRegistry.ZAP.get(), p.x, p.y + 1.0, p.z, 14, 0.3, 0.6, 0.3, 0.1);
    }

    private void orb(ServerLevel level, @Nullable LivingEntity t, int i) {
        Vec3 o = palm();
        Vec3 aim = t != null ? t.position().add(0, t.getBbHeight() * 0.55, 0) : o.add(Vec3.directionFromRotation(0, getYRot()).scale(8));
        GoblinShotEntity s = GoblinShotEntity.fire(level, this, GoblinShotEntity.ORB, 0.6, o, aim.add(0, 1.5, 0), 0.5, (i - 1) * 35.0F);
        s.setNoGravity(true);
        s.homing(t);
        playSound(GoblinRegistry.SND_CHA_ORB.get(), 1.1F, 0.9F + i * 0.12F);
        level.sendParticles(GoblinRegistry.ZAP.get(), o.x, o.y, o.z, 6, 0.15, 0.15, 0.15, 0.06);
    }

    private Vec3 groundAt(ServerLevel level, Vec3 p) {
        BlockHitResult down = level.clip(new ClipContext(p.add(0, 2.0, 0), p.add(0, -6.0, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this));
        return down.getType() == HitResult.Type.BLOCK ? down.getLocation() : p;
    }

    @Override
    protected void serverTick(ServerLevel level) {
        if (boltCd > 0) boltCd--;
        if (totemCd > 0) totemCd--;
        if (orbCd > 0) orbCd--;
    }

    @Override
    protected void clientTick() {
        GoblinFx.chamanTick(this);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return GoblinRegistry.SND_CHA_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return GoblinRegistry.SND_CHA_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return GoblinRegistry.SND_CHA_DEATH.get();
    }
}
