package com.mmorpg.entity.donjonmob.crypte;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.DungeonMob;
import com.mmorpg.entity.donjonmob.MobHazard;
import com.mmorpg.entity.donjonmob.MobShot;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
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
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Chandeleur : goule de cire de la Crypte Gobeline, un vieux mort enrobe par des annees de cierges gobelins. Son dos est un
 * buisson de cierges allumes, ses orbites luisent vert.
 * <ul>
 *   <li>Griffe (1 s, frappe 0,5 s) : arme le bras tres haut et lacere en diagonale (cone de 2,6 blocs) ; la cire brulante
 *       colle et enflamme.</li>
 *   <li>Cire (1,3 s, jet 0,7 s) : puise de la cire fondue dans sa poitrine et la jette en cloche vers sa cible ; elle s'etale
 *       en flaque brulante (2,2 blocs, 6 s) qui englue et brule.</li>
 *   <li>Extinction (2,2 s, embrasement 1,4 s) : souffle toutes ses flammes, les tenebres tombent autour de lui (cecite des
 *       joueurs proches) ; puis il se redresse, tout se rallume d'un coup et un anneau de feu deferle jusqu'a 5,5 blocs (on
 *       le saute, ou on s'eloigne pendant le noir).</li>
 * </ul>
 */
public class ChandeleurEntity extends DungeonMob {
    public static final float RENDER_SCALE = 0.58F;
    /** Aspects : lacerations, boule de cire, flaque, tenebres, anneau de feu. */
    public static final int STYLE_GRIFFE = 170, STYLE_JET = 171, STYLE_FLAQUE = 172, STYLE_TENEBRES = 173, STYLE_EMBRASE = 174;
    /** Extinction : souffle (ticks de l'animation), flammes mortes jusqu'a l'embrasement. */
    private static final int SNUFF_TICK = 9;
    private static final double RING = 5.5;
    private int griffeCooldown = 10, cireCooldown = 30, extinctionCooldown = 80;

    public ChandeleurEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "chandeleur", ChandeleurAnims.LENGTH_TICKS, ChandeleurAnims.STRIKE_TICKS);
        this.xpReward = 11;
    }

    /** Main droite levee, au jet de cire. */
    private Vec3 throwHand() {
        return local(1.0F, 0.55, 1.75, -0.35);
    }

    /** Haut du buisson de cierges (dos). */
    private Vec3 candles(float partial) {
        return local(partial, -0.05, 1.95, 0.0);
    }

    public boolean snuffed() {
        int s = strikeTick(ChandeleurAnims.EXTINCTION);
        return attack == ChandeleurAnims.EXTINCTION && attackTick >= SNUFF_TICK + 3 && attackTick < s;
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (extinctionCooldown <= 0 && d < 5.0) return ChandeleurAnims.EXTINCTION;
        if (cireCooldown <= 0 && d > 3.0 && d < 11) return ChandeleurAnims.CIRE;
        if (griffeCooldown <= 0 && d < 2.8) return ChandeleurAnims.GRIFFE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case ChandeleurAnims.EXTINCTION -> {
                extinctionCooldown = 180 + random.nextInt(60);
                soundVar(CrypteMobs.SND_CHA_MOAN.get(), 1.1F);
            }
            case ChandeleurAnims.CIRE -> {
                cireCooldown = 90 + random.nextInt(40);
                sound(CrypteMobs.SND_CHA_SCOOP.get(), 1.1F, 0.95F + random.nextFloat() * 0.1F);
            }
            default -> griffeCooldown = 26 + random.nextInt(12);
        }
        griffeCooldown = Math.max(griffeCooldown, 14);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 10.0F : 0.0F;
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        if (anim == ChandeleurAnims.GRIFFE && tick == 6) soundVar(CrypteMobs.SND_CHA_MOAN.get(), 0.6F);
        if (anim == ChandeleurAnims.EXTINCTION) {
            if (tick == SNUFF_TICK) snuff(level);
            if (tick > SNUFF_TICK + 3 && tick < strikeTick(anim) && tick % 3 == 0) {      // fumee des meches dans le noir
                Vec3 c = candles(1.0F);
                level.sendParticles(ParticleTypes.SMOKE, c.x, c.y, c.z, 4, 0.25, 0.15, 0.25, 0.01);
            }
            if (tick == strikeTick(anim) - 4) sound(CrypteMobs.SND_CHA_MOAN.get(), 1.2F, 0.8F);
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case ChandeleurAnims.GRIFFE -> griffe(level);
            case ChandeleurAnims.CIRE -> jet(level, target);
            case ChandeleurAnims.EXTINCTION -> embrase(level);
            default -> {
            }
        }
    }

    private void griffe(ServerLevel level) {
        Vec3 f = local(1.0F, 1.1, 1.1, 0.0);
        sound(CrypteMobs.SND_CHA_CLAW.get(), 1.3F, 0.9F + random.nextFloat() * 0.2F);
        level.sendParticles(p(DungeonBossRegistry.SPARK, CrypteMobs.FLAMME), f.x, f.y, f.z, 8, 0.35, 0.35, 0.35, 0.08);
        level.sendParticles(p(DungeonBossRegistry.DUST, CrypteMobs.CIRE), f.x, f.y - 0.3, f.z, 6, 0.3, 0.2, 0.3, 0.05);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_GRIFFE, f, 0.85F, 9, 0, 0.0).facing(getYRot()));
        for (LivingEntity e : cone(level, 2.6, 0.4)) {
            hit(e, 1.0);
            knock(e, position(), 0.3, 0.12);
            e.igniteForSeconds(2.0F);
        }
    }

    private void jet(ServerLevel level, @Nullable LivingEntity target) {
        Vec3 from = throwHand();
        Vec3 to = target != null ? target.position().add(target.getDeltaMovement().multiply(8, 0, 8)) : position().add(forward(1.0F).scale(6));
        sound(CrypteMobs.SND_CHA_THROW.get(), 1.3F, 0.95F + random.nextFloat() * 0.1F);
        level.sendParticles(p(DungeonBossRegistry.DUST, CrypteMobs.CIRE), from.x, from.y, from.z, 6, 0.15, 0.15, 0.15, 0.05);
        int ticks = Mth.clamp((int) (from.distanceTo(to) * 2.2), 10, 22);
        MobShot.fire(level, this, STYLE_JET, from, MobShot.lob(from, to, 0.05F, ticks), 0.5, 0.05F, 40);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        if (shot.style() != STYLE_JET) return;
        Vec3 g = ground(level, at);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.POOL, STYLE_FLAQUE, g, 2.2F, 120, 0, 0.18));
        level.playSound(null, g.x, g.y, g.z, CrypteMobs.SND_CHA_SIZZLE.get(), getSoundSource(), 1.3F, 0.9F + random.nextFloat() * 0.1F);
        level.sendParticles(p(DungeonBossRegistry.DUST, CrypteMobs.CIRE), g.x, g.y + 0.2, g.z, 14, 0.7, 0.1, 0.7, 0.08);
        level.sendParticles(p(DungeonBossRegistry.SPARK, CrypteMobs.FLAMME), g.x, g.y + 0.2, g.z, 10, 0.6, 0.1, 0.6, 0.1);
    }

    /** Pose un point sur le sol (jusqu'a 5 blocs plus bas). */
    private static Vec3 ground(ServerLevel level, Vec3 at) {
        BlockPos b = BlockPos.containing(at.x, at.y + 0.5, at.z);
        for (int i = 0; i < 6; i++, b = b.below()) {
            if (!level.getBlockState(b).getCollisionShape(level, b).isEmpty()) return new Vec3(at.x, b.getY() + 1.0, at.z);
        }
        return at;
    }

    private void snuff(ServerLevel level) {
        Vec3 c = candles(1.0F);
        sound(CrypteMobs.SND_CHA_SNUFF.get(), 1.4F, 0.95F + random.nextFloat() * 0.1F);
        level.sendParticles(ParticleTypes.SMOKE, c.x, c.y, c.z, 24, 0.35, 0.2, 0.35, 0.03);
        level.sendParticles(ParticleTypes.LARGE_SMOKE, c.x, c.y + 0.2, c.z, 6, 0.3, 0.1, 0.3, 0.01);
        int dark = strikeTick(ChandeleurAnims.EXTINCTION) - SNUFF_TICK + 8;
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_TENEBRES, position(), 6.5F, dark, 0, 0.0));
        for (LivingEntity e : around(level, position(), 7.0, 3.0)) {
            if (e instanceof Player) e.addEffect(new MobEffectInstance(MobEffects.DARKNESS, dark + 30, 0), this);
        }
    }

    private void embrase(ServerLevel level) {
        Vec3 c = candles(1.0F);
        sound(CrypteMobs.SND_CHA_ROAR.get(), 1.6F, 0.95F + random.nextFloat() * 0.08F);
        level.sendParticles(ParticleTypes.FLAME, c.x, c.y, c.z, 30, 0.4, 0.3, 0.4, 0.08);
        level.sendParticles(p(DungeonBossRegistry.SPARK, CrypteMobs.FLAMME), c.x, c.y, c.z, 20, 0.5, 0.4, 0.5, 0.2);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_EMBRASE, position(), (float) RING, 30, 10, 0.7).effects(0.25, 0));
        for (LivingEntity e : around(level, position(), 1.8, 2.5)) {                     // au contact : brule tout de suite
            hit(e, 0.6);
            e.igniteForSeconds(3.0F);
        }
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (h.style() == STYLE_FLAQUE && event == MobHazard.EV_PULSE) {
            if ((index / 10) % 2 == 0) level.playSound(null, h.getX(), h.getY(), h.getZ(), CrypteMobs.SND_CHA_SIZZLE.get(), getSoundSource(), 0.6F,
                    0.95F + random.nextFloat() * 0.15F);
            level.sendParticles(ParticleTypes.SMOKE, h.getX(), h.getY() + 0.15, h.getZ(), 3, 0.9, 0.05, 0.9, 0.005);
            if (random.nextBoolean()) level.sendParticles(ParticleTypes.SMALL_FLAME, h.getX(), h.getY() + 0.1, h.getZ(), 2, 0.8, 0.02, 0.8, 0.005);
            for (LivingEntity e : around(level, h.position(), 2.2, 1.5)) e.igniteForSeconds(1.0F);
        } else if (h.style() == STYLE_EMBRASE && event == MobHazard.EV_STRIKE) {
            double r = RING * index / 10.0;
            for (int k = 0; k < 8; k++) {
                float a = random.nextFloat() * Mth.TWO_PI;
                level.sendParticles(ParticleTypes.FLAME, h.getX() + Mth.cos(a) * r, h.getY() + 0.2, h.getZ() + Mth.sin(a) * r, 1, 0.1, 0.1, 0.1, 0.02);
            }
            for (LivingEntity e : around(level, h.position(), r + 0.4, 1.0)) {
                double dist = Math.hypot(e.getX() - h.getX(), e.getZ() - h.getZ());
                if (dist > r - 1.4 && e.getY() < h.getY() + 0.9) e.igniteForSeconds(3.0F);
            }
        }
    }

    // ------------------------------------------------------------------------------------------ boucle

    @Override
    protected void serverTick(ServerLevel level) {
        if (griffeCooldown > 0) griffeCooldown--;
        if (cireCooldown > 0) cireCooldown--;
        if (extinctionCooldown > 0) extinctionCooldown--;
    }

    @Override
    protected void clientTick() {
        Level l = level();
        int a = clientAttack();
        boolean dark = false;
        if (a == ChandeleurAnims.EXTINCTION) {
            float ms = animMillis(a);
            dark = ms > 560 && ms < strikeTick(a) * 50.0F;
        }
        if (!dark && random.nextInt(5) == 0) {                                           // les cierges crepitent et fument
            Vec3 c = local(1.0F, -0.05 + (random.nextFloat() - 0.5) * 0.3, 1.9 + random.nextFloat() * 0.25, (random.nextFloat() - 0.5) * 0.4);
            l.addParticle(random.nextInt(3) == 0 ? ParticleTypes.SMOKE : ParticleTypes.SMALL_FLAME, c.x, c.y, c.z, 0, 0.015, 0);
        }
        if (random.nextInt(16) == 0) {                                                   // la cire goutte des bras
            Vec3 b = local(1.0F, 0.25, 0.7 + random.nextFloat() * 0.5, random.nextBoolean() ? 0.5 : -0.5);
            l.addParticle(p(DungeonBossRegistry.DUST, CrypteMobs.CIRE), b.x, b.y, b.z, 0, -0.05, 0);
        }
        if (a == ChandeleurAnims.CIRE) {                                                 // la poignee de cire fume dans la main
            float ms = animMillis(a);
            if (ms > 400 && ms < 700) {
                Vec3 h = throwHand();
                l.addParticle(ParticleTypes.SMOKE, h.x, h.y, h.z, 0, 0.02, 0);
                if (random.nextBoolean()) l.addParticle(ParticleTypes.SMALL_FLAME, h.x, h.y, h.z, 0, 0.01, 0);
            }
        }
    }

    @Override
    public void die(DamageSource source) {
        super.die(source);
        if (level() instanceof ServerLevel level && isDeadOrDying()) {                   // il fond : une flaque de cire s'etale sous lui
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FLAQUE, position(), 1.7F, deathTicks() + 30, 0, 0.0));
        }
    }

    @Override
    protected void clientDeathTick() {
        if (deathTime > 8 && random.nextInt(2) == 0) {
            double w = getBbWidth() * 0.9;
            level().addParticle(ParticleTypes.SMOKE, getX() + (random.nextFloat() - 0.5) * w * 2, getY() + 0.3, getZ() + (random.nextFloat() - 0.5) * w * 2,
                    0, 0.02, 0);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        double w = getBbWidth() * 0.9;
        level.sendParticles(p(DungeonBossRegistry.DUST, CrypteMobs.CIRE), getX(), getY() + 0.3, getZ(), 30, w, 0.15, w, 0.04);
        level.sendParticles(ParticleTypes.LARGE_SMOKE, getX(), getY() + 0.3, getZ(), 12, w, 0.2, w, 0.01);
        level.sendParticles(p(DungeonBossRegistry.GLINT, CrypteMobs.SPORE), getX(), getY() + 0.4, getZ(), 6, w, 0.3, w, 0.01);
        level.playSound(null, getX(), getY(), getZ(), CrypteMobs.SND_CHA_SIZZLE.get(), getSoundSource(), 1.0F, 0.8F);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return CrypteMobs.SND_CHA_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 140;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return CrypteMobs.SND_CHA_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return CrypteMobs.SND_CHA_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(CrypteMobs.SND_CHA_STEP.get(), 0.6F, 0.9F + random.nextFloat() * 0.2F);
    }

    @Override
    protected double preferredRange() {
        return 2.2;
    }

    @Override
    protected double chaseSpeed() {
        return 1.0;
    }
}
