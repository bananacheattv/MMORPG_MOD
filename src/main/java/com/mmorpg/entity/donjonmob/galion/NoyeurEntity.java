package com.mmorpg.entity.donjonmob.galion;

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
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Noyeur : marin gobelin noye du Galion des Brumes. Gonfle d'eau, tricot raye en loques, bonnet rouge delave, algues pour
 * cheveux, une chaine d'ancre a la taille ; il traine un harpon de baleinier et ruisselle sans cesse.
 * <ul>
 *   <li>Estocade (1,1 s, coups 0,45 et 0,75 s) : deux coups de harpon droit devant (3,2 blocs), un jet d'eau suit la pointe.</li>
 *   <li>Harpon (1,4 s, lancer 0,7 s) : lance le harpon (tir rapide, esquivable) ; s'il touche, la corde ramene la proie a ses
 *       pieds et la ralentit ; sinon il le ramene a vide.</li>
 *   <li>Deferlante (1,8 s, frappe 0,95 s) : abat le harpon dans le pont ; une lame d'eau jaillit et court 9 blocs devant lui,
 *       projette et ralentit ce qu'elle emporte (on peut l'eviter de cote).</li>
 * </ul>
 */
public class NoyeurEntity extends DungeonMob {
    public static final float RENDER_SCALE = 0.56F;
    /** Aspects : jet d'estoc, harpon en vol, rappel de la corde, lame d'eau, gerbe d'ecume, flaque de mort. */
    public static final int STYLE_ESTOC = 200, STYLE_HARPON = 201, STYLE_RAPPEL = 202, STYLE_DEFERLANTE = 203, STYLE_GERBE = 204, STYLE_FLAQUE = 205;
    /** Second coup de l'estocade (ticks de l'animation). */
    private static final int SECOND_THRUST = 15;
    private static final double WAVE = 9.0;
    /** Vitesse du harpon lance (blocs par tick). */
    public static final float HARPOON_SPEED = 1.7F;
    private int estocadeCooldown = 10, harponCooldown = 40, deferlanteCooldown = 60;

    public NoyeurEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "noyeur", NoyeurAnims.LENGTH_TICKS, NoyeurAnims.STRIKE_TICKS);
        this.xpReward = 13;
    }

    /** Main qui tient le harpon (epaule droite, au lancer). */
    private Vec3 hand() {
        return local(1.0F, 0.6, 1.45, 0.3);
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (harponCooldown <= 0 && d > 5.0 && d < 12.5) return NoyeurAnims.HARPON;
        if (deferlanteCooldown <= 0 && d < 7.0) return NoyeurAnims.DEFERLANTE;
        if (estocadeCooldown <= 0 && d < 3.4) return NoyeurAnims.ESTOCADE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case NoyeurAnims.HARPON -> {
                harponCooldown = 120 + random.nextInt(50);
                soundVar(GalionMobs.SND_NOY_GURGLE.get(), 1.0F);
            }
            case NoyeurAnims.DEFERLANTE -> {
                deferlanteCooldown = 170 + random.nextInt(60);
                soundVar(GalionMobs.SND_NOY_HURT.get(), 1.0F);
            }
            default -> {
                estocadeCooldown = 32 + random.nextInt(14);
                soundVar(GalionMobs.SND_NOY_GURGLE.get(), 0.8F);
            }
        }
        estocadeCooldown = Math.max(estocadeCooldown, 16);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 10.0F : 0.0F;
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        if (anim == NoyeurAnims.ESTOCADE && tick == SECOND_THRUST) thrust(level, 1.15);
        if (anim == NoyeurAnims.DEFERLANTE && tick == 10) sound(GalionMobs.SND_NOY_DRIP.get(), 1.0F, 0.8F);
        if (anim == NoyeurAnims.HARPON && tick == 8) sound(GalionMobs.SND_NOY_DRIP.get(), 0.8F, 1.1F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case NoyeurAnims.ESTOCADE -> thrust(level, 0.9);
            case NoyeurAnims.HARPON -> throwHarpoon(level, target);
            case NoyeurAnims.DEFERLANTE -> deferlante(level);
            default -> {
            }
        }
    }

    private void thrust(ServerLevel level, double mult) {
        Vec3 c = local(1.0F, 0.9, 1.05, 0.25);
        sound(GalionMobs.SND_NOY_THRUST.get(), 1.3F, 0.92F + random.nextFloat() * 0.16F);
        level.sendParticles(ParticleTypes.SPLASH, c.x, c.y, c.z, 14, 0.4, 0.2, 0.4, 0.2);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ESTOC, c, 2.6F, 7, 0, 0.0).facing(getYRot()));
        for (LivingEntity e : cone(level, 3.3, 0.72)) {
            hit(e, mult);
            knock(e, position(), 0.3, 0.05);
        }
    }

    private void throwHarpoon(ServerLevel level, @Nullable LivingEntity target) {
        Vec3 from = hand();
        Vec3 aim = target != null ? target.position().add(0, target.getBbHeight() * 0.55, 0).add(target.getDeltaMovement().multiply(3, 0, 3))
                : from.add(forward(1.0F).scale(10));
        Vec3 dir = aim.subtract(from).normalize();
        sound(GalionMobs.SND_NOY_THROW.get(), 1.4F, 0.95F + random.nextFloat() * 0.1F);
        level.sendParticles(ParticleTypes.SPLASH, from.x, from.y, from.z, 10, 0.2, 0.2, 0.2, 0.1);
        MobShot.fire(level, this, STYLE_HARPON, from, dir.scale(HARPOON_SPEED), 1.1, 0.01F, 7);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        if (shot.style() != STYLE_HARPON) return;
        Vec3 from = hand();
        Vec3 d = at.subtract(from);
        float yaw = (float) (Mth.atan2(-d.x, d.z) * Mth.RAD_TO_DEG);
        boolean caught = direct instanceof LivingEntity;
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_RAPPEL, from, (float) d.horizontalDistance(), 10, caught ? 1 : 0, 0.0)
                .facing(yaw));
        level.playSound(null, at.x, at.y, at.z, GalionMobs.SND_NOY_ROPE.get(), getSoundSource(), 1.1F, caught ? 0.95F : 1.15F);
        if (!(direct instanceof LivingEntity e)) {
            level.sendParticles(p(DungeonBossRegistry.SHARD, 0x3A2A1C), at.x, at.y, at.z, 6, 0.15, 0.15, 0.15, 0.1);
            return;
        }
        level.playSound(null, at.x, at.y, at.z, GalionMobs.SND_NOY_HIT.get(), getSoundSource(), 1.3F, 0.95F + random.nextFloat() * 0.1F);
        level.sendParticles(ParticleTypes.SPLASH, at.x, at.y, at.z, 16, 0.3, 0.3, 0.3, 0.2);
        level.sendParticles(p(DungeonBossRegistry.DUST, GalionMobs.EAU_CLAIRE), at.x, at.y, at.z, 8, 0.25, 0.25, 0.25, 0.05);
        Vec3 pull = position().subtract(e.position()).multiply(1, 0, 1);
        double len = pull.length();
        if (len > 1.6) {                                                                  // la corde ramene la proie
            Vec3 v = pull.normalize().scale(Math.min(2.0, 0.4 + len * 0.17));
            e.setDeltaMovement(v.x, 0.32, v.z);
            e.needsSync = true;
        }
        e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 50, 1), this);
    }

    private void deferlante(ServerLevel level) {
        Vec3 g = local(1.0F, 1.1, 0.0, 0.2);
        g = ground(level, g);
        sound(GalionMobs.SND_NOY_WAVE.get(), 1.6F, 0.95F + random.nextFloat() * 0.08F);
        sound(GalionMobs.SND_NOY_SPLASH.get(), 1.3F, 0.85F);
        level.sendParticles(ParticleTypes.SPLASH, g.x, g.y + 0.2, g.z, 40, 0.8, 0.3, 0.8, 0.3);
        level.sendParticles(p(DungeonBossRegistry.DUST, GalionMobs.ECUME), g.x, g.y + 0.2, g.z, 14, 0.6, 0.2, 0.6, 0.06);
        level.sendParticles(p(DungeonBossRegistry.SHARD, 0x3A2A1C), g.x, g.y + 0.1, g.z, 8, 0.4, 0.1, 0.4, 0.15);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_GERBE, g, 1.8F, 26, 0, 0.0).facing(getYRot()));
        Vec3 start = new Vec3(getX(), g.y, getZ());
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.LINE, STYLE_DEFERLANTE, start, (float) WAVE, 22, 0, 1.15).effects(0.55, 45)
                .facing(getYRot()));
    }

    /** Pose un point sur le sol (jusqu'a 5 blocs plus bas). */
    private static Vec3 ground(ServerLevel level, Vec3 at) {
        BlockPos b = BlockPos.containing(at.x, at.y + 0.5, at.z);
        for (int i = 0; i < 6; i++, b = b.below()) {
            if (!level.getBlockState(b).getCollisionShape(level, b).isEmpty()) return new Vec3(at.x, b.getY() + 1.0, at.z);
        }
        return at;
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (h.style() == STYLE_DEFERLANTE && event == MobHazard.EV_STRIKE) {
            Vec3 at = h.linePoint(index);
            if (index % 2 == 0) level.playSound(null, at.x, at.y, at.z, GalionMobs.SND_NOY_SPLASH.get(), getSoundSource(), 1.1F,
                    0.9F + random.nextFloat() * 0.2F);
            level.sendParticles(ParticleTypes.SPLASH, at.x, at.y + 0.6, at.z, 26, 0.9, 0.3, 0.9, 0.25);
            level.sendParticles(p(DungeonBossRegistry.DUST, GalionMobs.ECUME), at.x, at.y + 0.9, at.z, 6, 0.7, 0.3, 0.7, 0.04);
        }
    }

    // ------------------------------------------------------------------------------------------ boucle

    @Override
    protected void serverTick(ServerLevel level) {
        if (estocadeCooldown > 0) estocadeCooldown--;
        if (harponCooldown > 0) harponCooldown--;
        if (deferlanteCooldown > 0) deferlanteCooldown--;
    }

    @Override
    protected void clientTick() {
        Level l = level();
        if (random.nextInt(3) == 0) {                                                     // il ruisselle sans cesse
            Vec3 b = local(1.0F, (random.nextFloat() - 0.3) * 0.4, 0.4 + random.nextFloat() * 1.0, (random.nextFloat() - 0.5) * 0.7);
            l.addParticle(ParticleTypes.FALLING_WATER, b.x, b.y, b.z, 0, 0, 0);
        }
        if (random.nextInt(14) == 0) {                                                    // l'oeil de brume luit
            Vec3 e = local(1.0F, 0.42, 1.68, -0.08);
            l.addParticle(p(DungeonBossRegistry.GLINT, GalionMobs.BRUME), e.x, e.y, e.z, 0, 0.005, 0);
        }
    }

    @Override
    public void die(DamageSource source) {
        super.die(source);
        if (level() instanceof ServerLevel level && isDeadOrDying()) {                   // il se vide : une flaque d'eau de mer
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FLAQUE, position(), 1.5F, deathTicks() + 40, 0, 0.0));
        }
    }

    @Override
    protected void clientDeathTick() {
        if (deathTime > 6 && deathTime < 30 && random.nextInt(2) == 0) {
            level().addParticle(ParticleTypes.SPLASH, getX() + (random.nextFloat() - 0.5) * 1.2, getY() + 0.3,
                    getZ() + (random.nextFloat() - 0.5) * 1.2, 0, 0.05, 0);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        double w = getBbWidth() * 0.9;
        level.sendParticles(ParticleTypes.SPLASH, getX(), getY() + 0.3, getZ(), 40, w, 0.2, w, 0.2);
        level.sendParticles(p(DungeonBossRegistry.DUST, GalionMobs.EAU_CLAIRE), getX(), getY() + 0.3, getZ(), 24, w, 0.2, w, 0.03);
        level.sendParticles(p(DungeonBossRegistry.SHARD, GalionMobs.ALGUE), getX(), getY() + 0.3, getZ(), 12, w, 0.2, w, 0.08);
        level.sendParticles(p(DungeonBossRegistry.GLINT, GalionMobs.BRUME), getX(), getY() + 0.6, getZ(), 8, w, 0.3, w, 0.01);
        level.playSound(null, getX(), getY(), getZ(), GalionMobs.SND_NOY_SPLASH.get(), getSoundSource(), 1.0F, 0.8F);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return GalionMobs.SND_NOY_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 140;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return GalionMobs.SND_NOY_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return GalionMobs.SND_NOY_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(GalionMobs.SND_NOY_STEP.get(), 0.6F, 0.9F + random.nextFloat() * 0.2F);
        if (random.nextInt(3) == 0) playSound(GalionMobs.SND_NOY_DRIP.get(), 0.3F, 0.9F + random.nextFloat() * 0.3F);
    }

    @Override
    protected double preferredRange() {
        return 2.6;
    }

    @Override
    protected double chaseSpeed() {
        return 1.0;
    }
}
