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
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.HashSet;
import java.util.Set;
import java.util.UUID;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Crabesque : bernard-l'ermite geant du Galion des Brumes, loge dans un baril de poudre (douelles noires, cercles rouilles,
 * tete de mort a la chaux) ; carapace rouge brique, yeux sur pedoncules, une pince broyeuse enorme.
 * <ul>
 *   <li>Pince (1,1 s, frappe 0,5 s) : se cabre, pince grande ouverte, et la referme d'un coup devant lui : lourd, etourdit.</li>
 *   <li>Toupie (2,4 s, de 0,5 a 2 s) : rentre dans son baril qui se dresse et tournoie en fonçant droit devant (il corrige un
 *       peu sa course) ; renverse et projette tout ce qu'il croise ; le baril encaisse (degats reduits).</li>
 *   <li>Ecume (1,3 s, souffle 0,7 s) : souffle cinq bulles qui derivent vers la cible et eclatent : degats faibles, ralentit.</li>
 * </ul>
 */
public class CrabesqueEntity extends DungeonMob {
    public static final float RENDER_SCALE = 0.56F;
    /** Aspects : claquement de pince, tourbillon de la toupie, sillage d'ecume, bulle, eclatement. */
    public static final int STYLE_CLAQUE = 210, STYLE_TOURBILLON = 211, STYLE_SILLAGE = 212, STYLE_BULLE = 213, STYLE_ECLAT = 214;
    /** Fin de la toupie (ticks de l'animation). */
    private static final int SPIN_END = 40;
    private int pinceCooldown = 10, toupieCooldown = 60, ecumeCooldown = 30;
    private final Set<UUID> bowled = new HashSet<>();

    public CrabesqueEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "crabesque", CrabesqueAnims.LENGTH_TICKS, CrabesqueAnims.STRIKE_TICKS);
        this.xpReward = 13;
    }

    public boolean spinning() {
        return attack == CrabesqueAnims.TOUPIE && attackTick >= strikeTick(CrabesqueAnims.TOUPIE) && attackTick < SPIN_END;
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (toupieCooldown <= 0 && d > 3.5 && d < 11) return CrabesqueAnims.TOUPIE;
        if (ecumeCooldown <= 0 && d > 2.5 && d < 9) return CrabesqueAnims.ECUME;
        if (pinceCooldown <= 0 && d < 2.8) return CrabesqueAnims.PINCE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case CrabesqueAnims.TOUPIE -> {
                toupieCooldown = 180 + random.nextInt(60);
                sound(GalionMobs.SND_CRA_WITHDRAW.get(), 1.1F, 1.0F);
                bowled.clear();
            }
            case CrabesqueAnims.ECUME -> {
                ecumeCooldown = 110 + random.nextInt(40);
                soundVar(GalionMobs.SND_CRA_HISS.get(), 1.0F);
            }
            default -> {
                pinceCooldown = 30 + random.nextInt(14);
                sound(GalionMobs.SND_CRA_CLACK.get(), 0.9F, 0.9F);
            }
        }
        pinceCooldown = Math.max(pinceCooldown, 14);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        if (attack == CrabesqueAnims.TOUPIE) return beforeStrike ? 12.0F : 2.5F;
        return beforeStrike ? 10.0F : 0.0F;
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        if (anim == CrabesqueAnims.PINCE && tick == 6) sound(GalionMobs.SND_CRA_CLACK.get(), 1.0F, 1.1F);
        if (anim == CrabesqueAnims.ECUME && tick == 8) sound(GalionMobs.SND_CRA_POP.get(), 0.5F, 1.3F);
        if (anim != CrabesqueAnims.TOUPIE || !spinning()) return;
        Vec3 f = forward(1.0F);
        int run = tick - strikeTick(anim);
        double speed = run < 20 ? 0.3 : 0.3 * Math.max(0.0, 1.0 - (run - 20) / 10.0);   // le baril fonce droit devant, puis s'essouffle
        move(MoverType.SELF, new Vec3(f.x * speed, -0.05, f.z * speed));
        if (tick % 2 == 0) {
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_TOURBILLON, position(), 1.35F, 3, 0, 0.0)
                    .facing(tick * 47.0F));
        }
        if (tick % 3 == 0) {
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_SILLAGE, position(), 0.9F, 30, 0, 0.0).facing(random.nextFloat() * 360));
        }
        if (tick % 4 == 0) sound(GalionMobs.SND_CRA_SPIN.get(), 0.8F, 0.95F + random.nextFloat() * 0.1F);
        level.sendParticles(ParticleTypes.SPLASH, getX(), getY() + 0.2, getZ(), 6, 0.6, 0.1, 0.6, 0.15);
        for (LivingEntity e : around(level, position(), 1.4, 1.8)) {
            if (!bowled.add(e.getUUID())) continue;
            hit(e, 1.2);
            knock(e, position(), 0.95, 0.4);
            level.playSound(null, e.getX(), e.getY(), e.getZ(), GalionMobs.SND_CRA_SLAM.get(), getSoundSource(), 1.3F, 0.9F + random.nextFloat() * 0.15F);
            level.sendParticles(p(DungeonBossRegistry.SHARD, 0x3C2717), e.getX(), e.getY() + 0.6, e.getZ(), 8, 0.3, 0.3, 0.3, 0.15);
        }
        if (horizontalCollision && tick > strikeTick(anim) + 2) {                          // heurte un mur : le baril rebondit
            level.playSound(null, getX(), getY(), getZ(), GalionMobs.SND_CRA_SLAM.get(), getSoundSource(), 1.2F, 0.8F);
            level.sendParticles(p(DungeonBossRegistry.SHARD, 0x3C2717), getX(), getY() + 0.6, getZ(), 10, 0.4, 0.3, 0.4, 0.15);
            attackTick = SPIN_END;
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case CrabesqueAnims.PINCE -> pince(level);
            case CrabesqueAnims.TOUPIE -> sound(GalionMobs.SND_CRA_SPIN.get(), 1.3F, 1.0F);
            case CrabesqueAnims.ECUME -> ecume(level, target);
            default -> {
            }
        }
    }

    private void pince(ServerLevel level) {
        Vec3 c = local(1.0F, 1.25, 0.45, 0.3);
        sound(GalionMobs.SND_CRA_CRUSH.get(), 1.5F, 0.92F + random.nextFloat() * 0.16F);
        level.sendParticles(p(DungeonBossRegistry.SHARD, 0xB45228), c.x, c.y, c.z, 8, 0.2, 0.2, 0.2, 0.15);
        level.sendParticles(ParticleTypes.SPLASH, c.x, c.y, c.z, 10, 0.3, 0.2, 0.3, 0.15);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_CLAQUE, c, 0.9F, 8, 0, 0.0).facing(getYRot()));
        for (LivingEntity e : cone(level, 2.7, 0.55)) {
            hit(e, 1.5);
            knock(e, position(), 0.5, 0.15);
            e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 30, 2), this);
        }
    }

    private void ecume(ServerLevel level, @Nullable LivingEntity target) {
        Vec3 m = local(1.0F, 0.75, 0.75, 0.0);
        sound(GalionMobs.SND_CRA_BLOW.get(), 1.3F, 0.95F + random.nextFloat() * 0.1F);
        level.sendParticles(ParticleTypes.SPLASH, m.x, m.y, m.z, 12, 0.2, 0.2, 0.2, 0.1);
        float yaw = getYRot() * Mth.DEG_TO_RAD;
        for (int i = 0; i < 5; i++) {
            float a = yaw + (i - 2) * 0.32F + (random.nextFloat() - 0.5F) * 0.1F;
            Vec3 v = new Vec3(-Mth.sin(a) * 0.28, 0.05 + random.nextFloat() * 0.04, Mth.cos(a) * 0.28);
            MobShot.fire(level, this, STYLE_BULLE, m, v, 0.45, 0.0F, 60 + random.nextInt(15)).homing(target, 0.045F);
        }
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        if (shot.style() != STYLE_BULLE) return;
        level.playSound(null, at.x, at.y, at.z, GalionMobs.SND_CRA_POP.get(), getSoundSource(), 1.0F, 0.9F + random.nextFloat() * 0.3F);
        level.sendParticles(ParticleTypes.SPLASH, at.x, at.y, at.z, 12, 0.2, 0.2, 0.2, 0.15);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 0.7F, 8, 0, 0.0));
        for (LivingEntity e : around(level, at, 1.3, 1.5)) e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 50, 1), this);
    }

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        if (spinning() && !source.is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY)) {   // le baril encaisse
            level.playSound(null, getX(), getY(), getZ(), GalionMobs.SND_CRA_SLAM.get(), getSoundSource(), 0.6F, 1.4F);
            amount *= 0.3F;
        }
        return super.hurtServer(level, source, amount);
    }

    // ------------------------------------------------------------------------------------------ boucle

    @Override
    protected void serverTick(ServerLevel level) {
        if (pinceCooldown > 0) pinceCooldown--;
        if (toupieCooldown > 0) toupieCooldown--;
        if (ecumeCooldown > 0) ecumeCooldown--;
    }

    @Override
    protected void clientTick() {
        if (random.nextInt(12) == 0) {                                                    // il bave de l'ecume
            Vec3 m = local(1.0F, 0.75, 0.6, 0.0);
            level().addParticle(ParticleTypes.FALLING_WATER, m.x, m.y, m.z, 0, 0, 0);
        }
        if (random.nextInt(18) == 0) {                                                    // le baril degoutte
            Vec3 b = local(1.0F, -0.4 + random.nextFloat() * 0.6, 0.3 + random.nextFloat() * 0.5, (random.nextFloat() - 0.5) * 0.9);
            level().addParticle(ParticleTypes.DRIPPING_WATER, b.x, b.y, b.z, 0, 0, 0);
        }
    }

    @Override
    public void die(DamageSource source) {
        super.die(source);
        if (level() instanceof ServerLevel level && isDeadOrDying()) {
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, NoyeurEntity.STYLE_FLAQUE, position(), 1.4F, deathTicks() + 40, 0, 0.0));
        }
    }

    @Override
    protected void clientDeathTick() {
        if (deathTime > 10 && random.nextInt(3) == 0) {
            level().addParticle(ParticleTypes.BUBBLE_POP, getX() + (random.nextFloat() - 0.5) * 1.2, getY() + 0.4, getZ() + (random.nextFloat() - 0.5) * 1.2,
                    0, 0.02, 0);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        double w = getBbWidth() * 0.8;
        level.sendParticles(ParticleTypes.SPLASH, getX(), getY() + 0.3, getZ(), 30, w, 0.2, w, 0.2);
        level.sendParticles(p(DungeonBossRegistry.SHARD, 0x3C2717), getX(), getY() + 0.5, getZ(), 18, w, 0.3, w, 0.12);
        level.sendParticles(p(DungeonBossRegistry.SHARD, 0xB45228), getX(), getY() + 0.4, getZ(), 10, w, 0.2, w, 0.1);
        level.sendParticles(ParticleTypes.BUBBLE_POP, getX(), getY() + 0.5, getZ(), 14, w, 0.3, w, 0.02);
        level.playSound(null, getX(), getY(), getZ(), GalionMobs.SND_CRA_SLAM.get(), getSoundSource(), 1.0F, 0.75F);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return GalionMobs.SND_CRA_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 150;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return GalionMobs.SND_CRA_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return GalionMobs.SND_CRA_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(GalionMobs.SND_CRA_STEP.get(), 0.5F, 0.9F + random.nextFloat() * 0.25F);
    }

    @Override
    protected double preferredRange() {
        return 2.2;
    }

    @Override
    protected double chaseSpeed() {
        return 1.05;
    }
}
