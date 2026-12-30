package com.mmorpg.entity.donjonmob.tombeau;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.FlyingDungeonMob;
import com.mmorpg.entity.donjonmob.MobHazard;
import com.mmorpg.entity.donjonmob.MobShot;
import net.minecraft.core.BlockPos;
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
 * Horakhet : faucon solaire du Tombeau des Sables (« Horus de l'horizon »). Tourne haut au-dessus de sa proie et fond sur
 * elle, ou la brule de loin avec le disque solaire qu'il porte au-dessus de la tete.
 * <ul>
 *   <li>Serres (1,4 s, passage 0,45 a 0,8 s) : monte, plonge et file a travers la cible serres en avant ; lacere tout ce
 *       qu'il croise et laisse un sillage de lumiere. On l'evite d'un pas de cote quand il replie les ailes.</li>
 *   <li>Rayon de Re (1,6 s, frappe 0,8 s) : se dresse sur place ; un cercle solaire se grave sous la cible (annonce de
 *       0,4 s) puis le disque darde un rayon brulant (degats forts, enflamme) ; a quitter.</li>
 *   <li>Plumes d'or (1,2 s, frappe 0,6 s) : rabat les ailes ; cinq plumes d'or partent en eventail vers la cible.</li>
 * </ul>
 */
public class HorakhetEntity extends FlyingDungeonMob {
    public static final float RENDER_SCALE = 0.65F;
    /** Aspects : sillage solaire, griffures, rayon (du disque a la cible), brulure au sol, plume d'or (tir), plumes a la mort. */
    public static final int STYLE_SILLAGE = 390, STYLE_GRIFFE = 391, STYLE_RAYON = 392, STYLE_BRULURE = 393, STYLE_PLUME = 394, STYLE_CHUTE = 395;
    private static final int DIVE = 7, PASS_END = 17, RAY_WARN = 8;
    private static final float BURN_R = 1.6F;
    private int serresCooldown = 40, rayonCooldown = 50, plumesCooldown = 30;
    private int orbit = 1;
    private @Nullable Vec3 passFrom, passCtrl, passTo, passDir, rayAt;
    private final Set<UUID> raked = new HashSet<>();

    public HorakhetEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "horakhet", HorakhetAnims.LENGTH_TICKS, HorakhetAnims.STRIKE_TICKS);
        this.xpReward = 15;
    }

    /** Disque solaire (monde). */
    public Vec3 disk(float partial) {
        return local(partial, 0.55, 1.45, 0.0);
    }

    // ------------------------------------------------------------------------------------------ vol

    @Override
    protected void flight(ServerLevel level) {
        if (serresCooldown > 0) serresCooldown--;
        if (rayonCooldown > 0) rayonCooldown--;
        if (plumesCooldown > 0) plumesCooldown--;
        LivingEntity t = getTarget();
        if (busy()) return;
        if (t == null || !t.isAlive() || isNoAi()) {
            if (home != null) steer(home.add(Math.sin(tickCount * 0.05) * 0.8, Math.sin(tickCount * 0.09) * 0.3, Math.cos(tickCount * 0.04) * 0.8), 0.03, 0.12);
            return;
        }
        if (random.nextInt(120) == 0) orbit = -orbit;
        double ang = Math.atan2(getZ() - t.getZ(), getX() - t.getX()) + orbit * 0.2;          // tourne haut au-dessus d'elle
        double h = 4.0 + Math.sin(tickCount * 0.06) * 0.7;
        Vec3 want = t.position().add(Math.cos(ang) * 6.0, h, Math.sin(ang) * 6.0);
        steer(want, 0.045, 0.32);
        Vec3 v = getDeltaMovement();
        face(v.horizontalDistanceSqr() > 0.01 && distanceTo(t) > 4.0 ? position().add(v) : t.position(), 10.0F);
        double d = distanceTo(t);
        if (!getSensing().hasLineOfSight(t)) return;
        if (serresCooldown <= 0 && d < 10.0) startAttack(HorakhetAnims.SERRES, t);
        else if (rayonCooldown <= 0 && d < 16.0) startAttack(HorakhetAnims.RAYON, t);
        else if (plumesCooldown <= 0 && d < 12.0) startAttack(HorakhetAnims.PLUMES, t);
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case HorakhetAnims.SERRES -> {
                serresCooldown = 90 + random.nextInt(40);
                raked.clear();
                passFrom = null;
                sound(TombeauMobs.SND_HOR_CALL.get(), 1.6F, 1.0F + random.nextFloat() * 0.1F);
            }
            case HorakhetAnims.RAYON -> {
                rayonCooldown = 130 + random.nextInt(50);
                rayAt = null;
                setDeltaMovement(getDeltaMovement().scale(0.2));
                sound(TombeauMobs.SND_HOR_CHARGE.get(), 1.6F, 1.0F);
            }
            case HorakhetAnims.PLUMES -> {
                plumesCooldown = 70 + random.nextInt(30);
                setDeltaMovement(getDeltaMovement().scale(0.2));
            }
            default -> {
            }
        }
        serresCooldown = Math.max(serresCooldown, 25);
        rayonCooldown = Math.max(rayonCooldown, 30);
        plumesCooldown = Math.max(plumesCooldown, 25);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        if (attack == HorakhetAnims.SERRES) return attackTick < DIVE ? 16.0F : 0.0F;
        return beforeStrike ? 12.0F : 4.0F;
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        if (anim == HorakhetAnims.SERRES) pass(level, tick, target);
        else if (anim == HorakhetAnims.RAYON) {
            int s = strikeTick(anim);
            if (tick < s) setDeltaMovement(getDeltaMovement().scale(0.7).add(0, 0.012, 0));
            if (tick > 4 && tick < s && tick % 2 == 0) {                                     // le disque se charge
                Vec3 c = disk(1.0F);
                level.sendParticles(p(DungeonBossRegistry.GLINT, TombeauMobs.SOLEIL), c.x, c.y, c.z, 2, 0.5, 0.5, 0.5, -0.05);
            }
            if (tick == s - RAY_WARN) {
                Vec3 aim = target != null ? target.position() : position().add(forward(1.0F).scale(5)).add(0, -3, 0);
                rayAt = ground(level, aim);
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_BRULURE, rayAt, BURN_R, RAY_WARN + 34, RAY_WARN, 1.25).effects(0.3, 0));
            }
        } else if (anim == HorakhetAnims.PLUMES && tick > strikeTick(anim)) {
            setDeltaMovement(getDeltaMovement().scale(0.8).add(0, 0.01, 0));
        }
    }

    /** Serres : monte (6 ticks), puis courbe de Bezier du point de depart au-dela de la cible, au ras de ses epaules. */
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
            passCtrl = p.subtract(passFrom.scale(0.16)).subtract(passTo.scale(0.36)).scale(1.0 / 0.48);
            setYRot((float) (Mth.atan2(passDir.z, passDir.x) * Mth.RAD_TO_DEG) - 90.0F);
            yBodyRot = getYRot();
            yHeadRot = getYRot();
            sound(TombeauMobs.SND_HOR_DIVE.get(), 1.5F, 1.0F);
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

    private void rake(ServerLevel level) {
        Vec3 claws = position().add(0, 0.3, 0);
        for (LivingEntity e : around(level, claws, 1.4, 2.2)) {
            if (!raked.add(e.getUUID()) || !hit(e, 1.0)) continue;
            knock(e, position().subtract(passDir), 0.55, 0.3);
            Vec3 at = e.position().add(0, e.getBbHeight() * 0.55, 0);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_GRIFFE, at, 1.0F, 10, 0, 0.0).facing(getYRot()));
            level.playSound(null, at.x, at.y, at.z, TombeauMobs.SND_HOR_RAKE.get(), getSoundSource(), 1.3F, 0.9F + random.nextFloat() * 0.2F);
            level.sendParticles(p(DungeonBossRegistry.GLINT, TombeauMobs.SOLEIL), at.x, at.y, at.z, 6, 0.2, 0.2, 0.2, 0.08);
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case HorakhetAnims.SERRES -> {
            }
            case HorakhetAnims.RAYON -> ray(level);
            case HorakhetAnims.PLUMES -> feathers(level, target);
            default -> {
            }
        }
    }

    /** Rayon de Re : du disque jusqu'au cercle grave sous la cible (le cercle frappe au meme instant). */
    private void ray(ServerLevel level) {
        if (rayAt == null) return;
        Vec3 from = disk(1.0F);
        Vec3 d = rayAt.subtract(from);
        float yaw = (float) (Mth.atan2(d.z, d.x) * Mth.RAD_TO_DEG) - 90.0F;
        float horiz = (float) Math.sqrt(d.x * d.x + d.z * d.z);
        int drop = (int) Math.round(-d.y * 10.0);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_RAYON, from, Math.max(0.1F, horiz), 16, Math.max(0, drop), 0.0).facing(yaw));
        sound(TombeauMobs.SND_HOR_RAY.get(), 2.0F, 1.0F);
    }

    /** Plumes d'or : cinq plumes en eventail depuis le poitrail, vers la cible. */
    private void feathers(ServerLevel level, @Nullable LivingEntity target) {
        sound(TombeauMobs.SND_HOR_FEATHERS.get(), 1.8F, 1.0F);
        Vec3 from = local(1.0F, 0.8, 0.7, 0.0);
        Vec3 aim = target != null ? target.position().add(0, target.getBbHeight() * 0.5, 0) : from.add(forward(1.0F).scale(6)).add(0, -2, 0);
        Vec3 dir = aim.subtract(from).normalize();
        float[] angles = {-0.5F, -0.25F, 0.0F, 0.25F, 0.5F};
        for (float a : angles) {
            Vec3 v = dir.yRot(a).scale(0.55);
            MobShot.fire(level, this, STYLE_PLUME, from.add(v.scale(1.2)), v, 0.5, 0.0F, 26);
        }
        level.sendParticles(p(DungeonBossRegistry.GLINT, TombeauMobs.OR), from.x, from.y, from.z, 12, 0.6, 0.3, 0.6, 0.08);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        if (shot.style() != STYLE_PLUME) return;
        level.sendParticles(p(DungeonBossRegistry.GLINT, TombeauMobs.SOLEIL), at.x, at.y, at.z, 5, 0.15, 0.15, 0.15, 0.04);
        level.playSound(null, at.x, at.y, at.z, TombeauMobs.SND_HOR_PIN.get(), getSoundSource(), 0.9F, 0.9F + random.nextFloat() * 0.3F);
        if (direct instanceof LivingEntity e) e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 30, 0), this);
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (h.style() != STYLE_BRULURE || event != MobHazard.EV_STRIKE) return;
        Vec3 c = h.position();
        level.playSound(null, c.x, c.y, c.z, TombeauMobs.SND_HOR_BURN.get(), getSoundSource(), 1.6F, 1.0F);
        level.sendParticles(p(DungeonBossRegistry.GLINT, TombeauMobs.SOLEIL), c.x, c.y + 0.4, c.z, 18, 0.6, 0.4, 0.6, 0.08);
        for (LivingEntity e : around(level, c, BURN_R, 2.0)) e.igniteForSeconds(3.0F);
    }

    private static Vec3 ground(ServerLevel level, Vec3 at) {
        BlockPos b = BlockPos.containing(at.x, at.y + 0.5, at.z);
        for (int i = 0; i < 8; i++, b = b.below()) {
            if (!level.getBlockState(b).getCollisionShape(level, b).isEmpty()) return new Vec3(at.x, b.getY() + 1.0, at.z);
        }
        return at;
    }

    // ------------------------------------------------------------------------------------------ boucle

    @Override
    public void tick() {
        super.tick();
        if (!level().isClientSide() && isAlive()) {
            boolean beating = busy() || getDeltaMovement().y > 0.02 || tickCount % 40 < 22;
            if (beating && tickCount % 9 == 0 && random.nextInt(3) > 0)
                playSound(TombeauMobs.SND_HOR_FLAP.get(), 0.5F, 0.9F + random.nextFloat() * 0.2F);
        }
    }

    @Override
    protected void clientTick() {
        if (random.nextInt(3) == 0) {                                                       // le disque rayonne
            Vec3 c = disk(1.0F);
            level().addParticle(p(DungeonBossRegistry.GLINT, random.nextBoolean() ? TombeauMobs.SOLEIL : TombeauMobs.CORNALINE),
                    c.x + (random.nextFloat() - 0.5) * 0.5, c.y + (random.nextFloat() - 0.5) * 0.5, c.z + (random.nextFloat() - 0.5) * 0.5, 0, 0.01, 0);
        }
    }

    @Override
    public void die(DamageSource source) {
        super.die(source);
        if (level() instanceof ServerLevel level && isDeadOrDying()) {
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_CHUTE, position().add(0, 0.8, 0), 1.2F, 60, 0, 0.0));
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.sendParticles(p(DungeonBossRegistry.GLINT, TombeauMobs.OR), getX(), getY() + 0.3, getZ(), 24, 0.6, 0.2, 0.6, 0.05);
        level.sendParticles(p(DungeonBossRegistry.GLINT, TombeauMobs.CORNALINE), getX(), getY() + 0.3, getZ(), 8, 0.4, 0.2, 0.4, 0.03);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return random.nextInt(3) == 0 ? TombeauMobs.SND_HOR_AMBIENT.get() : TombeauMobs.SND_HOR_CALL.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return TombeauMobs.SND_HOR_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return TombeauMobs.SND_HOR_DEATH.get();
    }
}
