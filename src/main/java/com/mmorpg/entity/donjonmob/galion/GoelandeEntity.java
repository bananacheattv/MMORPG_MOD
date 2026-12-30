package com.mmorpg.entity.donjonmob.galion;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.FlyingDungeonMob;
import com.mmorpg.entity.donjonmob.MobHazard;
import com.mmorpg.entity.donjonmob.MobShot;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.HashSet;
import java.util.Set;
import java.util.UUID;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Goelande : goeland spectral du Galion des Brumes (une des mouettes noyees avec le navire). Tourne en grands cercles
 * au-dessus de sa cible (5 a 6 blocs, 2,5 a 3,5 au-dessus), en planant entre deux battements.
 * <ul>
 *   <li>Rase-vagues (1,4 s, passage 0,45 a 0,8 s) : monte, plonge et file au ras du sol a travers la cible, serres en avant,
 *       puis remonte ; lacere tout ce qu'elle croise (ralentit) et laisse un sillage de brume. On l'evite d'un pas de cote
 *       quand elle replie les ailes pour plonger.</li>
 *   <li>Nuee (1,6 s, cri 0,8 s) : se dresse et crie ; quatre mouettes spectrales jaillissent en eventail, tournoient puis
 *       fondent sur la cible (degats faibles chacune, ralentit).</li>
 *   <li>Bourrasque (1,2 s, frappe 0,7 s) : se dresse ailes rejetees en arriere puis les rabat : un cone de vent et d'embruns
 *       (6,5 blocs) qui repousse tres loin.</li>
 * </ul>
 */
public class GoelandeEntity extends FlyingDungeonMob {
    public static final float RENDER_SCALE = 0.6F;
    /** Aspects : sillage de brume, griffures, mouette spectrale (tir), eclatement, onde du cri, bourrasque, plumes a la mort. */
    public static final int STYLE_SILLAGE = 230, STYLE_GRIFFE = 231, STYLE_MOUETTE = 232, STYLE_ECLAT = 233, STYLE_CRI = 234,
            STYLE_BOURRASQUE = 235, STYLE_PLUMES = 236;
    /** Rase-vagues : debut du plongeon, fin du passage (ticks de l'animation). */
    private static final int DIVE = 7, PASS_END = 17;
    private static final double GUST = 6.5;
    private int raseCooldown = 40, nueeCooldown = 70, bourrasqueCooldown = 50;
    private int orbit = 1;
    private @Nullable Vec3 passFrom, passCtrl, passTo, passDir;
    private final Set<UUID> raked = new HashSet<>();

    public GoelandeEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "goelande", GoelandeAnims.LENGTH_TICKS, GoelandeAnims.STRIKE_TICKS);
        this.xpReward = 12;
    }

    /** Bec (monde). */
    public Vec3 beak(float partial) {
        return local(partial, 0.85, 0.9, 0.0);
    }

    // ------------------------------------------------------------------------------------------ vol

    @Override
    protected void flight(ServerLevel level) {
        if (raseCooldown > 0) raseCooldown--;
        if (nueeCooldown > 0) nueeCooldown--;
        if (bourrasqueCooldown > 0) bourrasqueCooldown--;
        LivingEntity t = getTarget();
        if (busy()) return;
        if (t == null || !t.isAlive() || isNoAi()) {
            if (home != null) steer(home.add(Math.sin(tickCount * 0.05) * 0.8, Math.sin(tickCount * 0.09) * 0.3, Math.cos(tickCount * 0.04) * 0.8), 0.03, 0.12);
            return;
        }
        if (random.nextInt(120) == 0) orbit = -orbit;
        double ang = Math.atan2(getZ() - t.getZ(), getX() - t.getX()) + orbit * 0.22;       // grands cercles planes
        double h = 3.0 + Math.sin(tickCount * 0.07) * 0.6;
        Vec3 want = t.position().add(Math.cos(ang) * 5.5, h, Math.sin(ang) * 5.5);
        steer(want, 0.045, 0.3);
        Vec3 v = getDeltaMovement();
        face(v.horizontalDistanceSqr() > 0.01 && distanceTo(t) > 4.0 ? position().add(v) : t.position(), 10.0F);
        double d = distanceTo(t);
        if (!getSensing().hasLineOfSight(t)) return;
        if (bourrasqueCooldown <= 0 && d < 5.5) startAttack(GoelandeAnims.BOURRASQUE, t);
        else if (raseCooldown <= 0 && d < 10.0) startAttack(GoelandeAnims.RASE, t);
        else if (nueeCooldown <= 0 && d < 16.0) startAttack(GoelandeAnims.NUEE, t);
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case GoelandeAnims.RASE -> {
                raseCooldown = 90 + random.nextInt(40);
                raked.clear();
                passFrom = null;
                soundVar(GalionMobs.SND_GOE_CALL.get(), 1.3F);
            }
            case GoelandeAnims.NUEE -> {
                nueeCooldown = 200 + random.nextInt(60);
                setDeltaMovement(getDeltaMovement().scale(0.2));
            }
            case GoelandeAnims.BOURRASQUE -> {
                bourrasqueCooldown = 150 + random.nextInt(60);
                setDeltaMovement(getDeltaMovement().scale(0.2));
            }
            default -> {
            }
        }
        raseCooldown = Math.max(raseCooldown, 25);
        nueeCooldown = Math.max(nueeCooldown, 30);
        bourrasqueCooldown = Math.max(bourrasqueCooldown, 30);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        if (attack == GoelandeAnims.RASE) return attackTick < DIVE ? 16.0F : 0.0F;   // le passage file droit
        return beforeStrike ? 12.0F : 4.0F;
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        if (anim == GoelandeAnims.RASE) pass(level, tick, target);
        else if ((anim == GoelandeAnims.NUEE || anim == GoelandeAnims.BOURRASQUE) && tick > strikeTick(anim))
            setDeltaMovement(getDeltaMovement().scale(0.8).add(0, 0.01, 0));
    }

    /** Rase-vagues : monte (6 ticks), puis courbe de Bezier du point de depart au-dela de la cible, au ras de ses epaules. */
    private void pass(ServerLevel level, int tick, @Nullable LivingEntity target) {
        if (tick < DIVE) {
            setDeltaMovement(getDeltaMovement().scale(0.5).add(0, 0.08, 0));
            return;
        }
        if (tick == DIVE) {
            Vec3 aim = target != null ? target.position() : position().add(forward(1.0F).scale(4.0)).add(0, -1.5, 0);
            Vec3 flat = aim.subtract(position()).multiply(1, 0, 1);
            passDir = flat.lengthSqr() < 1e-3 ? forward(1.0F) : flat.normalize();
            Vec3 p = aim.add(0, 0.5, 0);
            passFrom = position();
            passTo = p.add(passDir.scale(2.4)).add(0, 0.5, 0);
            passCtrl = p.subtract(passFrom.scale(0.16)).subtract(passTo.scale(0.36)).scale(1.0 / 0.48);   // passe par la cible a u = 0,6
            setYRot((float) (Mth.atan2(passDir.z, passDir.x) * Mth.RAD_TO_DEG) - 90.0F);
            yBodyRot = getYRot();
            yHeadRot = getYRot();
            sound(GalionMobs.SND_GOE_DIVE.get(), 1.4F, 1.0F);
        }
        if (passFrom == null || passCtrl == null || passTo == null || passDir == null) return;
        if (tick <= PASS_END) {
            double u = Math.min(1.0, (tick - DIVE + 1) / (double) (PASS_END - DIVE));
            setDeltaMovement(bezier(u).subtract(position()));
            if (tick > DIVE) level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_SILLAGE, position().add(0, 0.45, 0), 0.9F, 16, 0, 0.0)
                    .facing(getYRot()));
            if (tick >= DIVE + 2) rake(level);
        } else {
            setDeltaMovement(getDeltaMovement().scale(0.7).add(passDir.scale(0.03)).add(0, 0.05, 0));
        }
    }

    private Vec3 bezier(double u) {
        double a = (1 - u) * (1 - u), b = 2 * u * (1 - u), c = u * u;
        return passFrom.scale(a).add(passCtrl.scale(b)).add(passTo.scale(c));
    }

    /** Les serres lacerent une fois chaque ennemi croise : degats, recul dans le sens du passage, ralentit. */
    private void rake(ServerLevel level) {
        Vec3 claws = position().add(0, 0.3, 0);
        for (LivingEntity e : around(level, claws, 1.4, 2.2)) {
            if (!raked.add(e.getUUID()) || !hit(e, 1.0)) continue;
            knock(e, position().subtract(passDir), 0.55, 0.25);
            e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 30, 1), this);
            Vec3 at = e.position().add(0, e.getBbHeight() * 0.55, 0);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_GRIFFE, at, 1.0F, 10, 0, 0.0).facing(getYRot()));
            level.playSound(null, at.x, at.y, at.z, GalionMobs.SND_GOE_RAKE.get(), getSoundSource(), 1.2F, 0.9F + random.nextFloat() * 0.2F);
            level.sendParticles(p(DungeonBossRegistry.SHARD, GalionMobs.ECUME), at.x, at.y, at.z, 6, 0.2, 0.2, 0.2, 0.1);
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case GoelandeAnims.RASE -> sound(GalionMobs.SND_GOE_WAKE.get(), 1.3F, 1.0F);
            case GoelandeAnims.NUEE -> flock(level, target);
            case GoelandeAnims.BOURRASQUE -> gust(level);
            default -> {
            }
        }
    }

    /** Nuee : quatre mouettes spectrales partent en eventail du bec puis virent vers la cible. */
    private void flock(ServerLevel level, @Nullable LivingEntity target) {
        Vec3 m = beak(1.0F);
        sound(GalionMobs.SND_GOE_SCREAM.get(), 2.0F, 1.0F);
        sound(GalionMobs.SND_GOE_FLOCK.get(), 1.6F, 1.0F);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_CRI, m, 2.6F, 12, 0, 0.0).facing(getYRot()));
        Vec3 f = forward(1.0F);
        float[] angles = {-0.85F, -0.3F, 0.3F, 0.85F};
        for (int k = 0; k < angles.length; k++) {
            Vec3 v = f.yRot(angles[k]).scale(0.32).add(0, 0.16 + 0.08 * (k % 2), 0);         // eventail qui monte puis fond
            MobShot.fire(level, this, STYLE_MOUETTE, m.add(v.scale(1.5)), v, 0.5, 0.0F, 60).homing(target, 0.11F);
        }
        level.sendParticles(p(DungeonBossRegistry.GLINT, GalionMobs.BRUME), m.x, m.y, m.z, 14, 0.4, 0.3, 0.4, 0.12);
    }

    /** Bourrasque : cone de vent devant elle ; degats legers, repousse tres loin et souleve. */
    private void gust(ServerLevel level) {
        sound(GalionMobs.SND_GOE_GUST.get(), 2.0F, 1.0F);
        Vec3 c = local(1.0F, 0.4, 0.6, 0.0);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_BOURRASQUE, c, (float) GUST, 18, 0, 0.0).facing(getYRot()));
        for (LivingEntity e : cone(level, GUST, 0.55)) {
            if (Math.abs(e.getY() - getY()) > 5.0) continue;
            hit(e, 0.45);
            knock(e, position(), 1.5, 0.45);
        }
        setDeltaMovement(forward(1.0F).scale(-0.3).add(0, 0.05, 0));                          // le contrecoup la fait reculer
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        if (shot.style() != STYLE_MOUETTE) return;
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 0.9F, 24, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, GalionMobs.SND_GOE_BURST.get(), getSoundSource(), 1.0F, 0.9F + random.nextFloat() * 0.3F);
        if (direct instanceof LivingEntity e) e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 40, 0), this);
    }

    // ------------------------------------------------------------------------------------------ boucle

    @Override
    public void tick() {
        super.tick();
        if (!level().isClientSide() && isAlive()) {
            boolean beating = busy() || getDeltaMovement().y > 0.02 || tickCount % 40 < 22;     // plane entre deux series
            if (beating && tickCount % 9 == 0 && random.nextInt(3) > 0)
                playSound(GalionMobs.SND_GOE_FLAP.get(), 0.45F, 0.9F + random.nextFloat() * 0.2F);
        }
    }

    @Override
    protected void clientTick() {
        if (random.nextInt(4) == 0) {                                                     // la traine de brume s'effiloche
            Vec3 b = local(1.0F, -1.0 - random.nextFloat() * 0.6, 0.7, (random.nextFloat() - 0.5) * 0.3);
            level().addParticle(p(DungeonBossRegistry.GLINT, GalionMobs.BRUME), b.x, b.y, b.z, 0, -0.01, 0);
        }
    }

    @Override
    public void die(DamageSource source) {
        super.die(source);
        if (level() instanceof ServerLevel level && isDeadOrDying()) {
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_PLUMES, position().add(0, 0.8, 0), 1.2F, 60, 0, 0.0));
        }
    }

    @Override
    protected void clientDeathTick() {
        if (deathTime > 20 && random.nextInt(2) == 0) {
            Vec3 b = position().add((random.nextFloat() - 0.5) * 1.2, 0.1 + random.nextFloat() * 0.3, (random.nextFloat() - 0.5) * 1.2);
            level().addParticle(p(DungeonBossRegistry.GLINT, GalionMobs.BRUME), b.x, b.y, b.z, 0, 0.03, 0);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.sendParticles(p(DungeonBossRegistry.GLINT, GalionMobs.BRUME), getX(), getY() + 0.3, getZ(), 24, 0.6, 0.2, 0.6, 0.05);
        level.sendParticles(p(DungeonBossRegistry.DUST, GalionMobs.ECUME), getX(), getY() + 0.2, getZ(), 12, 0.6, 0.1, 0.6, 0.02);
        level.playSound(null, getX(), getY(), getZ(), GalionMobs.SND_GOE_WAKE.get(), getSoundSource(), 0.8F, 0.7F);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return random.nextInt(3) == 0 ? GalionMobs.SND_GOE_AMBIENT.get() : GalionMobs.SND_GOE_CALL.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return GalionMobs.SND_GOE_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return GalionMobs.SND_GOE_DEATH.get();
    }
}
