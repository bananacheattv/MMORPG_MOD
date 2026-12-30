package com.mmorpg.entity.donjonmob.tombeau;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.DungeonMob;
import com.mmorpg.entity.donjonmob.MobHazard;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Sphinxet : petit sphinx de gres du Tombeau des Sables, gardien des portes. Vif comme un chat, il garde ses distances
 * et punit ceux qui restent immobiles.
 * <ul>
 *   <li>Griffes (1,2 s, frappes 0,45 et 0,7 s) : se dresse et frappe deux fois des pattes avant.</li>
 *   <li>Rugissement (1,6 s, frappe 0,7 s) : une onde de sable et de hieroglyphes part de lui (6 blocs) et ralentit ; a
 *       sauter.</li>
 *   <li>Sceau (1,6 s, frappe 0,8 s) : un sceau solaire se grave sous la cible ; une seconde plus tard, une colonne de
 *       lumiere en jaillit (projette).</li>
 * </ul>
 */
public class SphinxetEntity extends DungeonMob {
    public static final float RENDER_SCALE = 1.0F;
    /** Aspects : griffe, onde du rugissement, sceau solaire (et sa colonne), effondrement en sable. */
    public static final int STYLE_GRIFFE = 360, STYLE_RUGISSEMENT = 361, STYLE_SCEAU = 362, STYLE_EFFONDRE = 363;
    private static final int SECOND = 14, ROAR_DELAY = 12, SEAL_DELAY = 20;
    private static final float ROAR_R = 6.0F, SEAL_R = 1.8F;
    private int griffeCooldown = 10, rugCooldown = 40, sceauCooldown = 30;

    public SphinxetEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "sphinxet", SphinxetAnims.LENGTH_TICKS, SphinxetAnims.STRIKE_TICKS);
        this.xpReward = 15;
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (rugCooldown <= 0 && d < 4.0) return SphinxetAnims.RUGISSEMENT;
        if (griffeCooldown <= 0 && d < 2.6) return SphinxetAnims.GRIFFES;
        if (sceauCooldown <= 0 && d > 3.0 && d < 14.0) return SphinxetAnims.SCEAU;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case SphinxetAnims.RUGISSEMENT -> rugCooldown = 140 + random.nextInt(50);
            case SphinxetAnims.SCEAU -> {
                sceauCooldown = 80 + random.nextInt(40);
                sound(TombeauMobs.SND_SPH_GROWL.get(), 1.2F, 1.1F);
            }
            default -> griffeCooldown = 36 + random.nextInt(16);
        }
        griffeCooldown = Math.max(griffeCooldown, 14);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 18.0F : 4.0F;
    }

    @Override
    protected boolean movementLocked() {
        return attack >= 0 || super.movementLocked();
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        if (anim == SphinxetAnims.GRIFFES) {
            if (tick == strikeTick(anim) - 2 || tick == SECOND - 2) sound(TombeauMobs.SND_SPH_SLASH.get(), 1.2F, 0.95F + random.nextFloat() * 0.15F);
            if (tick == SECOND) claw(level, -1);
        } else if (anim == SphinxetAnims.SCEAU && tick == strikeTick(anim) - 6) {
            Vec3 c = local(1.0F, 0.6, 1.2, 0.0);                                                // les yeux brulent
            level.sendParticles(p(DungeonBossRegistry.GLINT, TombeauMobs.SOLEIL), c.x, c.y, c.z, 6, 0.15, 0.1, 0.15, 0.02);
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case SphinxetAnims.GRIFFES -> claw(level, 1);
            case SphinxetAnims.RUGISSEMENT -> {
                sound(TombeauMobs.SND_SPH_ROAR.get(), 2.0F, 1.0F);
                sound(TombeauMobs.SND_SPH_WAVE.get(), 1.5F, 1.0F);
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_RUGISSEMENT, position(), ROAR_R, ROAR_DELAY + 12, ROAR_DELAY, 0.6)
                        .effects(0.2, 40));
            }
            case SphinxetAnims.SCEAU -> seal(level, target);
            default -> {
            }
        }
    }

    /** Une patte : arc de griffes devant lui ; side 1 = droite, -1 = gauche. */
    private void claw(ServerLevel level, int side) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_GRIFFE, local(1.0F, 0.8, 0.9, 0.0), 1.6F, 7, side > 0 ? 0 : 1, 0.0)
                .facing(getYRot()));
        boolean any = false;
        for (LivingEntity e : cone(level, 2.6, 0.45)) {
            if (!hit(e, 0.65)) continue;
            any = true;
            Vec3 at = e.position().add(0, e.getBbHeight() * 0.6, 0);
            level.sendParticles(p(DungeonBossRegistry.DUST, TombeauMobs.SABLE), at.x, at.y, at.z, 6, 0.2, 0.3, 0.2, 0.05);
        }
        if (any) sound(TombeauMobs.SND_SPH_TEAR.get(), 1.3F, 0.95F + random.nextFloat() * 0.1F);
    }

    /** Sceau solaire sous la cible : annonce, puis colonne de lumiere. */
    private void seal(ServerLevel level, @Nullable LivingEntity target) {
        Vec3 at = target != null ? target.position() : position().add(forward(1.0F).scale(5));
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_SCEAU, at, SEAL_R, SEAL_DELAY + 22, SEAL_DELAY, 1.3).effects(0.6, 0));
        level.playSound(null, at.x, at.y, at.z, TombeauMobs.SND_SPH_SEAL.get(), getSoundSource(), 1.5F, 1.0F);
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (event != MobHazard.EV_STRIKE) return;
        Vec3 c = h.position();
        if (h.style() == STYLE_SCEAU) {
            level.playSound(null, c.x, c.y, c.z, TombeauMobs.SND_SPH_PILLAR.get(), getSoundSource(), 1.8F, 1.0F);
            level.sendParticles(p(DungeonBossRegistry.GLINT, TombeauMobs.SOLEIL), c.x, c.y + 1.0, c.z, 16, 0.4, 1.2, 0.4, 0.05);
            level.sendParticles(p(DungeonBossRegistry.DUST, TombeauMobs.SABLE), c.x, c.y + 0.1, c.z, 12, 0.8, 0.05, 0.8, 0.05);
        } else if (h.style() == STYLE_RUGISSEMENT) {
            double r = ROAR_R * index / (double) ROAR_DELAY;
            for (int i = 0; i < 8; i++) {
                double a = random.nextDouble() * Math.PI * 2;
                level.sendParticles(p(DungeonBossRegistry.DUST, TombeauMobs.SABLE), c.x + Math.cos(a) * r, c.y + 0.3, c.z + Math.sin(a) * r, 2, 0.15, 0.1, 0.15, 0.03);
            }
        }
    }

    // ------------------------------------------------------------------------------------------ boucle

    @Override
    protected void serverTick(ServerLevel level) {
        if (griffeCooldown > 0) griffeCooldown--;
        if (rugCooldown > 0) rugCooldown--;
        if (sceauCooldown > 0) sceauCooldown--;
    }

    @Override
    protected void clientTick() {
        if (random.nextInt(9) == 0) {                                                       // hieroglyphes qui luisent
            Vec3 c = local(1.0F, -0.3 + random.nextDouble() * 0.9, 0.6 + random.nextDouble() * 0.4, (random.nextBoolean() ? 1 : -1) * 0.36);
            level().addParticle(p(DungeonBossRegistry.GLINT, TombeauMobs.FAIENCE), c.x, c.y, c.z, 0, 0.01, 0);
        }
        if (random.nextInt(20) == 0) {                                                      // un peu de sable s'echappe des fissures
            Vec3 c = local(1.0F, random.nextDouble() * 0.6 - 0.3, 0.5, 0.0);
            level().addParticle(p(DungeonBossRegistry.DUST, TombeauMobs.SABLE), c.x, c.y, c.z, 0, -0.02, 0);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_EFFONDRE, position(), 1.4F, 50, 0, 0.0).facing(getYRot()));
        double w = getBbWidth() * 0.7;
        level.sendParticles(p(DungeonBossRegistry.DUST, TombeauMobs.SABLE), getX(), getY() + 0.5, getZ(), 24, w, 0.4, w, 0.04);
        level.sendParticles(p(DungeonBossRegistry.GLINT, TombeauMobs.FAIENCE), getX(), getY() + 0.6, getZ(), 8, w, 0.3, w, 0.02);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return random.nextInt(3) == 0 ? TombeauMobs.SND_SPH_GROWL.get() : TombeauMobs.SND_SPH_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 120;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return TombeauMobs.SND_SPH_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return TombeauMobs.SND_SPH_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(TombeauMobs.SND_SPH_STEP.get(), 0.45F, 1.0F + random.nextFloat() * 0.2F);
    }

    @Override
    protected double preferredRange() {
        return 2.0;
    }
}
