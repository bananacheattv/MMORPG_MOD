package com.mmorpg.entity.donjonmob.jardins;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.DungeonMob;
import com.mmorpg.entity.donjonmob.MobHazard;
import com.mmorpg.entity.donjonmob.MobShot;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Mantaflore : mante orchidee geante des Jardins Suspendus. Immobile comme une fleur, elle se balance en attendant, puis
 * frappe tres vite.
 * <ul>
 *   <li>Fauchage (1,2 s, frappes 0,45 et 0,6 s) : deplie ses faux et frappe deux fois en croix devant elle (2,8 blocs).</li>
 *   <li>Eclosion (1,6 s, frappe 0,75 s) : se ramasse en bouton puis s'ouvre en grande orchidee : huit petales tranchants
 *       partent en etoile tout autour d'elle (saignee : ralentit).</li>
 *   <li>Saisie (1,4 s, bond 0,3 a 0,7 s) : se tasse, bondit sur sa proie et l'enserre dans ses faux : degats et proie
 *       clouee sur place 1,5 s.</li>
 * </ul>
 */
public class MantafloreEntity extends DungeonMob {
    public static final float RENDER_SCALE = 1.05F;
    /** Aspects : coup de faux, petale (tir), eclosion (fleur au sol), saisie, petales fanes a la mort. */
    public static final int STYLE_FAUX = 330, STYLE_PETALE = 331, STYLE_ECLOSION = 332, STYLE_SAISIE = 333, STYLE_FANE = 334;
    /** Saisie : debut et fin du bond (ticks). Fauchage : seconde frappe. */
    private static final int LEAP = 6, LEAP_END = 14, SECOND = 12;
    private int fauchageCooldown = 10, eclosionCooldown = 50, saisieCooldown = 40;
    private @Nullable Vec3 leapFrom, leapTo;

    public MantafloreEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "mantaflore", MantafloreAnims.LENGTH_TICKS, MantafloreAnims.STRIKE_TICKS);
        this.xpReward = 14;
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (saisieCooldown <= 0 && d > 3.0 && d < 8.0) return MantafloreAnims.SAISIE;
        if (eclosionCooldown <= 0 && d < 4.5) return MantafloreAnims.ECLOSION;
        if (fauchageCooldown <= 0 && d < 3.3) return MantafloreAnims.FAUCHAGE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case MantafloreAnims.SAISIE -> {
                saisieCooldown = 140 + random.nextInt(50);
                leapFrom = null;
                sound(JardinsMobs.SND_MAN_CLICK.get(), 1.2F, 1.1F);
            }
            case MantafloreAnims.ECLOSION -> {
                eclosionCooldown = 130 + random.nextInt(40);
                sound(JardinsMobs.SND_MAN_CLICK.get(), 1.2F, 0.9F);
            }
            default -> {
                fauchageCooldown = 34 + random.nextInt(14);
                sound(JardinsMobs.SND_MAN_UNFOLD.get(), 1.2F, 1.0F);
            }
        }
        fauchageCooldown = Math.max(fauchageCooldown, 14);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        if (attack == MantafloreAnims.SAISIE) return attackTick < LEAP ? 20.0F : 0.0F;
        return beforeStrike ? 16.0F : 5.0F;
    }

    @Override
    protected boolean movementLocked() {
        return attack == MantafloreAnims.SAISIE || attack == MantafloreAnims.ECLOSION || super.movementLocked();
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        if (anim == MantafloreAnims.FAUCHAGE) {
            if (tick == strikeTick(anim) - 2 || tick == SECOND - 2) sound(JardinsMobs.SND_MAN_SLASH.get(), 1.3F, 0.95F + random.nextFloat() * 0.15F);
            if (tick == SECOND) scythe(level, -1);
        } else if (anim == MantafloreAnims.SAISIE) {
            leap(level, tick, target);
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case MantafloreAnims.FAUCHAGE -> scythe(level, 1);
            case MantafloreAnims.ECLOSION -> bloom(level);
            case MantafloreAnims.SAISIE -> grab(level, target);
            default -> {
            }
        }
    }

    /** Une faux : cone devant elle ; side 1 = droite (arc qui descend de droite a gauche), -1 = gauche. */
    private void scythe(ServerLevel level, int side) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FAUX, local(1.0F, 0.9, 1.5, 0.0), 2.4F, 8, side > 0 ? 0 : 1, 0.0)
                .facing(getYRot()));
        boolean any = false;
        for (LivingEntity e : cone(level, 3.4, 0.45)) {
            if (!hit(e, 0.7)) continue;
            any = true;
            Vec3 at = e.position().add(0, e.getBbHeight() * 0.6, 0);
            level.sendParticles(p(DungeonBossRegistry.GLINT, JardinsMobs.AZALEE), at.x, at.y, at.z, 6, 0.25, 0.3, 0.25, 0.05);
        }
        if (any) sound(JardinsMobs.SND_MAN_CUT.get(), 1.3F, 0.95F + random.nextFloat() * 0.1F);
    }

    /** Eclosion : grande orchidee au sol, huit petales tranchants qui partent en etoile. */
    private void bloom(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLOSION, position(), 2.8F, 24, 0, 0.0).facing(getYRot()));
        sound(JardinsMobs.SND_MAN_BLOOM.get(), 1.6F, 1.0F);
        Vec3 c = position().add(0, 1.2, 0);
        for (int k = 0; k < 8; k++) {
            double a = Math.toRadians(getYRot()) + k * Math.PI / 4;
            Vec3 v = new Vec3(-Math.sin(a), 0.03, Math.cos(a)).scale(0.5);
            MobShot.fire(level, this, STYLE_PETALE, c.add(v.scale(1.2)), v, 0.5, 0.0F, 14);
        }
        level.sendParticles(p(DungeonBossRegistry.GLINT, JardinsMobs.AMBRE), c.x, c.y, c.z, 10, 0.4, 0.2, 0.4, 0.06);
    }

    /** Saisie : bond en cloche jusqu'a la cible (8 ticks). */
    private void leap(ServerLevel level, int tick, @Nullable LivingEntity target) {
        if (tick == LEAP) {
            Vec3 aim = target != null ? target.position() : position().add(forward(1.0F).scale(4));
            Vec3 d = aim.subtract(position()).multiply(1, 0, 1);
            double len = d.length();
            leapFrom = position();
            leapTo = len < 0.1 ? position() : position().add(d.normalize().scale(Math.max(0.0, len - 1.5))).add(0, aim.y - getY(), 0);
            sound(JardinsMobs.SND_MAN_POUNCE.get(), 1.3F, 1.0F);
        }
        if (leapFrom == null || leapTo == null || tick < LEAP) return;
        if (tick <= LEAP_END) {
            double u = (tick - LEAP + 1) / (double) (LEAP_END - LEAP + 1);
            Vec3 p = leapFrom.add(leapTo.subtract(leapFrom).scale(u)).add(0, 1.6 * 4 * u * (1 - u), 0);
            move(MoverType.SELF, p.subtract(position()));                                     // scripte : marche aussi sans IA (vitrine)
            setDeltaMovement(Vec3.ZERO);
        }
    }

    /** Les faux se referment sur la proie : degats, proie clouee sur place. */
    private void grab(ServerLevel level, @Nullable LivingEntity target) {
        Vec3 c = local(1.0F, 1.1, 1.2, 0.0);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_SAISIE, c, 1.7F, 14, 0, 0.0).facing(getYRot()));
        for (LivingEntity e : around(level, position().add(forward(1.0F).scale(1.2)), 1.8, 2.4)) {
            if (!hit(e, 1.1)) continue;
            e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 30, 6), this);
            e.setDeltaMovement(0, e.getDeltaMovement().y, 0);
            e.needsSync = true;
            sound(JardinsMobs.SND_MAN_SNAP.get(), 1.4F, 1.0F);
        }
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        if (shot.style() != STYLE_PETALE) return;
        level.playSound(null, at.x, at.y, at.z, JardinsMobs.SND_MAN_PETAL.get(), getSoundSource(), 0.9F, 0.95F + random.nextFloat() * 0.2F);
        level.sendParticles(p(DungeonBossRegistry.GLINT, JardinsMobs.AZALEE), at.x, at.y, at.z, 4, 0.15, 0.15, 0.15, 0.04);
        if (direct instanceof LivingEntity e) e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 30, 1), this);
    }

    // ------------------------------------------------------------------------------------------ boucle

    @Override
    protected void serverTick(ServerLevel level) {
        if (fauchageCooldown > 0) fauchageCooldown--;
        if (eclosionCooldown > 0) eclosionCooldown--;
        if (saisieCooldown > 0) saisieCooldown--;
    }

    @Override
    protected void clientTick() {
        if (random.nextInt(10) == 0) {                                                      // pollen dore sous le ventre
            Vec3 c = local(1.0F, -0.15, 0.9, 0.0);
            level().addParticle(p(DungeonBossRegistry.GLINT, JardinsMobs.AMBRE), c.x, c.y, c.z, 0, -0.01, 0);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FANE, position(), 1.6F, 40, 0, 0.0));
        double w = getBbWidth() * 0.7;
        level.sendParticles(p(DungeonBossRegistry.GLINT, JardinsMobs.AZALEE), getX(), getY() + 0.5, getZ(), 14, w, 0.4, w, 0.02);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return random.nextInt(3) == 0 ? JardinsMobs.SND_MAN_CLICK.get() : JardinsMobs.SND_MAN_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 120;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return JardinsMobs.SND_MAN_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return JardinsMobs.SND_MAN_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(JardinsMobs.SND_MAN_STEP.get(), 0.3F, 1.0F + random.nextFloat() * 0.2F);
    }

    @Override
    protected double preferredRange() {
        return 2.7;
    }
}
