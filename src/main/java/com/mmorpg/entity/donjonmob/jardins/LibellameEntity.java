package com.mmorpg.entity.donjonmob.jardins;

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
 * Libellame : libellule geante des serres, ailes affutees comme des lames. Fait du sur-place a 3,5 blocs de sa cible en
 * bourdonnant, puis change de place d'un trait (vol de libellule).
 * <ul>
 *   <li>Fauche (1,2 s, passage 0,4 a 0,7 s) : recule cabree, puis traverse sa cible en ligne droite, ailes tendues en avant
 *       comme des lames ; tranche une fois tout ce qu'elle croise (saigne : ralentit).</li>
 *   <li>Essaim de lames (1,4 s, frappe 0,7 s) : fait vibrer ses ailes de plus en plus vite et en arrache quatre eclats
 *       d'acier qui partent sur les cotes, tournoient puis fondent sur la cible.</li>
 *   <li>Pique (1,6 s, frappe 0,8 s) : monte a la verticale de sa proie (un cercle turquoise marque le sol), recourbe
 *       l'abdomen et tombe dard en avant ; frappe fort dans un petit rayon et projette.</li>
 * </ul>
 */
public class LibellameEntity extends FlyingDungeonMob {
    public static final float RENDER_SCALE = 0.6F;
    /** Aspects : sillage des ailes, entaille, vibration des ailes, eclat de lame (tir), eclat qui touche, cible du pique, ailes brisees. */
    public static final int STYLE_SILLAGE = 320, STYLE_ENTAILLE = 321, STYLE_VIBRE = 322, STYLE_LAME = 323, STYLE_TOUCHE = 324,
            STYLE_PIQUE = 325, STYLE_BRIS = 326;
    /** Fauche : fin du recul, fin du passage. Pique : fin de la montee, frappe. */
    private static final int DASH = 8, DASH_END = 14, RISE_END = 11, DIVE_HIT = 16;
    public static final int DIVE_WARN = 12;
    public static final float DIVE_R = 1.6F;
    private int faucheCooldown = 30, essaimCooldown = 60, piqueCooldown = 90;
    private int hop;
    private @Nullable Vec3 spot, dashFrom, dashTo, dashDir, divePoint;
    private final Set<UUID> sliced = new HashSet<>();

    public LibellameEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "libellame", LibellameAnims.LENGTH_TICKS, LibellameAnims.STRIKE_TICKS);
        this.xpReward = 13;
    }

    // ------------------------------------------------------------------------------------------ vol

    @Override
    protected void flight(ServerLevel level) {
        if (faucheCooldown > 0) faucheCooldown--;
        if (essaimCooldown > 0) essaimCooldown--;
        if (piqueCooldown > 0) piqueCooldown--;
        if (hop > 0) hop--;
        LivingEntity t = getTarget();
        if (busy()) return;
        if (t == null || !t.isAlive() || isNoAi()) {
            if (home != null) steer(home.add(Math.sin(tickCount * 0.11) * 0.25, Math.sin(tickCount * 0.17) * 0.15, Math.cos(tickCount * 0.09) * 0.25), 0.03, 0.1);
            setDeltaMovement(getDeltaMovement().scale(0.85));
            return;
        }
        // vol de libellule : sur-place, puis un trait vers un nouveau point autour de la cible
        if (spot == null || hop <= 0) {
            double ang = random.nextDouble() * Math.PI * 2;
            spot = t.position().add(Math.cos(ang) * 3.5, 1.6 + random.nextDouble() * 1.2, Math.sin(ang) * 3.5);
            hop = 18 + random.nextInt(22);
        }
        if (position().distanceToSqr(spot) > 0.3) steer(spot, 0.14, 0.55);
        else setDeltaMovement(getDeltaMovement().scale(0.6));
        face(t.position(), 18.0F);
        double d = distanceTo(t);
        if (!getSensing().hasLineOfSight(t)) return;
        if (faucheCooldown <= 0 && d < 7.0) startAttack(LibellameAnims.FAUCHE, t);
        else if (piqueCooldown <= 0 && d < 9.0) startAttack(LibellameAnims.PIQUE, t);
        else if (essaimCooldown <= 0 && d < 14.0) startAttack(LibellameAnims.ESSAIM, t);
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        setDeltaMovement(getDeltaMovement().scale(0.3));
        switch (anim) {
            case LibellameAnims.FAUCHE -> {
                faucheCooldown = 80 + random.nextInt(40);
                sliced.clear();
                dashFrom = null;
                sound(JardinsMobs.SND_LIB_CHITTER.get(), 1.2F, 1.0F);
            }
            case LibellameAnims.ESSAIM -> {
                essaimCooldown = 150 + random.nextInt(50);
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_VIBRE, position().add(0, 0.6, 0), 1.6F, 15, 0, 0.0)
                        .facing(getYRot()));
                sound(JardinsMobs.SND_LIB_VIBRATE.get(), 1.5F, 1.0F);
            }
            case LibellameAnims.PIQUE -> {
                piqueCooldown = 150 + random.nextInt(50);
                divePoint = null;
                sound(JardinsMobs.SND_LIB_BUZZ.get(), 1.3F, 1.2F);
            }
            default -> {
            }
        }
        faucheCooldown = Math.max(faucheCooldown, 25);
        essaimCooldown = Math.max(essaimCooldown, 30);
        piqueCooldown = Math.max(piqueCooldown, 35);
        spot = null;
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        if (attack == LibellameAnims.FAUCHE) return attackTick < DASH ? 20.0F : 0.0F;
        if (attack == LibellameAnims.PIQUE) return 0.0F;
        return beforeStrike ? 14.0F : 6.0F;
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        switch (anim) {
            case LibellameAnims.FAUCHE -> dash(level, tick, target);
            case LibellameAnims.PIQUE -> dive(level, tick, target);
            case LibellameAnims.ESSAIM -> setDeltaMovement(getDeltaMovement().scale(0.6).add(0, tick < strikeTick(anim) ? 0.012 : 0.0, 0));
            default -> {
            }
        }
    }

    /** Fauche : recule (8 ticks), puis traverse la cible en ligne droite en 6 ticks, 3,5 blocs au-dela. */
    private void dash(ServerLevel level, int tick, @Nullable LivingEntity target) {
        if (tick < DASH) {
            setDeltaMovement(forward(1.0F).scale(-0.09).add(0, 0.02, 0));
            return;
        }
        if (tick == DASH) {
            Vec3 aim = target != null ? target.position().add(0, target.getBbHeight() * 0.55, 0) : position().add(forward(1.0F).scale(5));
            Vec3 flat = aim.subtract(position()).multiply(1, 0, 1);
            dashDir = flat.lengthSqr() < 1e-3 ? forward(1.0F) : flat.normalize();
            dashFrom = position();
            dashTo = aim.add(dashDir.scale(3.5)).add(0, -0.3, 0);
            setYRot((float) (Mth.atan2(dashDir.z, dashDir.x) * Mth.RAD_TO_DEG) - 90.0F);
            yBodyRot = getYRot();
            yHeadRot = getYRot();
            sound(JardinsMobs.SND_LIB_DART.get(), 1.5F, 1.0F);
        }
        if (dashFrom == null || dashTo == null || dashDir == null) return;
        if (tick <= DASH_END) {
            double u = (tick - DASH + 1) / (double) (DASH_END - DASH + 1);
            Vec3 next = dashFrom.add(dashTo.subtract(dashFrom).scale(u));
            setDeltaMovement(next.subtract(position()));
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_SILLAGE, position().add(0, 0.55, 0), 1.0F, 10, 0, 0.0)
                    .facing(getYRot()));
            slice(level);
        } else {
            setDeltaMovement(getDeltaMovement().scale(0.55).add(0, 0.02, 0));
        }
    }

    /** Les ailes tranchent une fois chaque ennemi croise : degats, saignee (ralentit), leger recul dans le sens du passage. */
    private void slice(ServerLevel level) {
        for (LivingEntity e : around(level, position().add(0, 0.3, 0), 1.5, 2.0)) {
            if (!sliced.add(e.getUUID()) || !hit(e, 1.0)) continue;
            if (dashDir != null) knock(e, e.position().subtract(dashDir), 0.35, 0.15);
            e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 40, 1), this);
            Vec3 at = e.position().add(0, e.getBbHeight() * 0.6, 0);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ENTAILLE, at, 1.0F, 10, 0, 0.0).facing(getYRot()));
            level.playSound(null, at.x, at.y, at.z, JardinsMobs.SND_LIB_SLICE.get(), getSoundSource(), 1.3F, 0.95F + random.nextFloat() * 0.1F);
            level.sendParticles(p(DungeonBossRegistry.SHARD, JardinsMobs.EAU), at.x, at.y, at.z, 6, 0.2, 0.25, 0.2, 0.12);
        }
    }

    /** Pique : monte a la verticale de la cible, puis tombe pour frapper pile au moment de l'impact annonce. */
    private void dive(ServerLevel level, int tick, @Nullable LivingEntity target) {
        if (tick == 3) {
            Vec3 aim = target != null ? target.position() : position().add(forward(1.0F).scale(3)).add(0, -2, 0);
            divePoint = ground(level, aim.add(0, 0.5, 0));
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_PIQUE, divePoint, DIVE_R, DIVE_HIT - 3 + 18, DIVE_HIT - 3, 1.3)
                    .effects(0.35, 30));
        }
        if (divePoint == null) {
            setDeltaMovement(getDeltaMovement().scale(0.5).add(0, 0.06, 0));
            return;
        }
        if (tick <= RISE_END) {
            steer(divePoint.add(0, 4.2, 0), 0.16, 0.5);
        } else if (tick <= DIVE_HIT) {
            Vec3 land = divePoint.add(0, 1.05, 0);
            int left = DIVE_HIT - tick + 1;
            setDeltaMovement(land.subtract(position()).scale(1.0 / left));
            if (tick == RISE_END + 1) sound(JardinsMobs.SND_LIB_DIVE.get(), 1.5F, 1.0F);
        } else {
            setDeltaMovement(getDeltaMovement().scale(0.5).add(0, tick < DIVE_HIT + 8 ? 0.07 : 0.02, 0));
        }
    }

    private static Vec3 ground(ServerLevel level, Vec3 at) {
        BlockPos b = BlockPos.containing(at.x, at.y, at.z);
        for (int i = 0; i < 8; i++, b = b.below()) {
            if (!level.getBlockState(b).getCollisionShape(level, b).isEmpty()) return new Vec3(at.x, b.getY() + 1.0, at.z);
        }
        return at;
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == LibellameAnims.ESSAIM) blades(level, target);
    }

    /** Essaim de lames : quatre eclats partent sur les cotes (deux par aile), puis virent sur la cible. */
    private void blades(ServerLevel level, @Nullable LivingEntity target) {
        sound(JardinsMobs.SND_LIB_BLADES.get(), 1.6F, 1.0F);
        Vec3 f = forward(1.0F), side = new Vec3(-f.z, 0, f.x);
        for (int k = 0; k < 4; k++) {
            double sx = k < 2 ? 1 : -1;
            Vec3 from = local(1.0F, 0.1 * (k % 2), 0.65, sx * 0.9);
            Vec3 v = side.scale(sx * 0.22).add(f.scale(0.12 + 0.08 * (k % 2))).add(0, 0.08, 0);
            MobShot.fire(level, this, STYLE_LAME, from, v, 0.45, 0.0F, 60).homing(target, 0.14F);
        }
        Vec3 c = position().add(0, 0.6, 0);
        level.sendParticles(p(DungeonBossRegistry.SHARD, JardinsMobs.EAU), c.x, c.y, c.z, 10, 0.8, 0.2, 0.8, 0.1);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        if (shot.style() != STYLE_LAME) return;
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_TOUCHE, at, 0.8F, 10, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, JardinsMobs.SND_LIB_HIT.get(), getSoundSource(), 1.0F, 0.9F + random.nextFloat() * 0.25F);
        if (direct instanceof LivingEntity e) e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 30, 0), this);
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (h.style() != STYLE_PIQUE || event != MobHazard.EV_STRIKE) return;
        Vec3 c = h.position();
        level.playSound(null, c.x, c.y, c.z, JardinsMobs.SND_LIB_IMPACT.get(), getSoundSource(), 1.6F, 1.0F);
        level.sendParticles(p(DungeonBossRegistry.DUST, JardinsMobs.TERRE), c.x, c.y + 0.1, c.z, 14, DIVE_R * 0.4, 0.05, DIVE_R * 0.4, 0.05);
        level.sendParticles(p(DungeonBossRegistry.SHARD, JardinsMobs.EAU), c.x, c.y + 0.3, c.z, 8, 0.3, 0.2, 0.3, 0.15);
    }

    // ------------------------------------------------------------------------------------------ boucle

    @Override
    public void tick() {
        super.tick();
        if (!level().isClientSide() && isAlive() && tickCount % 12 == 0 && random.nextInt(3) > 0)
            playSound(JardinsMobs.SND_LIB_BUZZ.get(), 0.4F, 0.95F + random.nextFloat() * 0.15F);
    }

    @Override
    protected void clientTick() {
        if (random.nextInt(6) == 0) {                                                       // les yeux et le pterostigma luisent
            Vec3 b = local(1.0F, 0.8, 0.6, (random.nextFloat() - 0.5) * 2.0);
            level().addParticle(p(DungeonBossRegistry.GLINT, JardinsMobs.EAU), b.x, b.y, b.z, 0, -0.01, 0);
        }
    }

    @Override
    public void die(DamageSource source) {
        super.die(source);
        if (level() instanceof ServerLevel level && isDeadOrDying())
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_BRIS, position().add(0, 0.6, 0), 1.2F, 40, 0, 0.0));
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.sendParticles(p(DungeonBossRegistry.SHARD, JardinsMobs.EAU), getX(), getY() + 0.3, getZ(), 16, 0.6, 0.2, 0.6, 0.05);
        level.sendParticles(p(DungeonBossRegistry.GLINT, JardinsMobs.FEUILLE), getX(), getY() + 0.3, getZ(), 10, 0.6, 0.2, 0.6, 0.02);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return random.nextInt(3) == 0 ? JardinsMobs.SND_LIB_CHITTER.get() : JardinsMobs.SND_LIB_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 90;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return JardinsMobs.SND_LIB_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return JardinsMobs.SND_LIB_DEATH.get();
    }
}
