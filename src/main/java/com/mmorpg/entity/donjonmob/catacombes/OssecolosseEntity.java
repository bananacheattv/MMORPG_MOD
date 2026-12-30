package com.mmorpg.entity.donjonmob.catacombes;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.DungeonMob;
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
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Ossecolosse : colosse fait des os de mille morts, une ame unique brulant dans sa cage thoracique ouverte. Lent, tres
 * resistant, il marche sur ses poings de cranes.
 * <ul>
 *   <li>Martelement (1,6 s, frappe 0,85 s) : se dresse et abat les deux poings devant lui : la dalle eclate (degats,
 *       projete) et une onde d'os court jusqu'a 5 blocs (a sauter).</li>
 *   <li>Eclats (1,4 s, lancer 0,7 s) : arrache une poignee d'os de sa cage et la jette en eventail (5 os).</li>
 *   <li>Ossuaire (1,8 s, cage 1,1 s) : rugit bras ouverts, un cercle d'os se dessine sous la cible ; il plaque les poings au
 *       sol et une cage de cotes surgit : degats et emprisonne (immobilise 2,5 s) qui n'en est pas sorti.</li>
 * </ul>
 */
public class OssecolosseEntity extends DungeonMob {
    public static final float RENDER_SCALE = 0.95F;
    /** Aspects : dalle eclatee, onde d'os, os lance, eclat d'os a l'impact, cage d'ossuaire, tas d'os (mort). */
    public static final int STYLE_DALLE = 430, STYLE_ONDE = 431, STYLE_OS = 432, STYLE_ECLAT = 433, STYLE_CAGE = 434, STYLE_TAS = 435;
    private static final int CAGE_ANNOUNCE = 9;
    private static final float SLAM_R = 2.2F, WAVE_R = 5.0F, CAGE_R = 1.6F;
    private int martelementCooldown = 20, eclatsCooldown = 40, ossuaireCooldown = 60;
    private @Nullable Vec3 cageAt;

    public OssecolosseEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "ossecolosse", OssecolosseAnims.LENGTH_TICKS, OssecolosseAnims.STRIKE_TICKS);
        this.xpReward = 24;
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (ossuaireCooldown <= 0 && d > 3.0 && d < 10.0) return OssecolosseAnims.OSSUAIRE;
        if (martelementCooldown <= 0 && d < 3.6) return OssecolosseAnims.MARTELEMENT;
        if (eclatsCooldown <= 0 && d > 3.0 && d < 11.0) return OssecolosseAnims.ECLATS;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case OssecolosseAnims.OSSUAIRE -> {
                ossuaireCooldown = 170 + random.nextInt(60);
                cageAt = null;
                sound(CatacombesMobs.SND_OSC_GROWL.get(), 1.4F, 0.8F);
            }
            case OssecolosseAnims.ECLATS -> {
                eclatsCooldown = 110 + random.nextInt(40);
                sound(CatacombesMobs.SND_OSC_GROWL.get(), 1.2F, 0.95F);
            }
            default -> {
                martelementCooldown = 50 + random.nextInt(20);
                sound(CatacombesMobs.SND_OSC_GROWL.get(), 1.3F, 0.85F + random.nextFloat() * 0.1F);
            }
        }
        martelementCooldown = Math.max(martelementCooldown, 20);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 8.0F : 2.0F;
    }

    @Override
    protected boolean movementLocked() {
        return attack >= 0 || super.movementLocked();
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        switch (anim) {
            case OssecolosseAnims.ECLATS -> {
                if (tick == 6) {
                    sound(CatacombesMobs.SND_OSC_RIP.get(), 1.4F, 0.95F + random.nextFloat() * 0.1F);
                    Vec3 c = local(1.0F, 0.6, 1.5, 0.0);
                    level.sendParticles(p(DungeonBossRegistry.SHARD, CatacombesMobs.OS), c.x, c.y, c.z, 8, 0.2, 0.2, 0.2, 0.08);
                }
            }
            case OssecolosseAnims.OSSUAIRE -> {
                int s = strikeTick(anim);
                if (tick == 9) sound(CatacombesMobs.SND_OSC_ROAR.get(), 1.8F, 0.9F + random.nextFloat() * 0.08F);
                if (tick == s - CAGE_ANNOUNCE) {
                    Vec3 aim = target != null ? target.position() : position().add(forward(1.0F).scale(5));
                    cageAt = ground(level, aim);
                    level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_CAGE, cageAt, CAGE_R, CAGE_ANNOUNCE + 56, CAGE_ANNOUNCE, 1.2)
                            .effects(0.0, 50).facing(getYRot()));
                }
            }
            default -> {
            }
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case OssecolosseAnims.MARTELEMENT -> slam(level);
            case OssecolosseAnims.ECLATS -> throwBones(level, target);
            case OssecolosseAnims.OSSUAIRE -> {
                sound(CatacombesMobs.SND_OSC_SLAM.get(), 1.4F, 1.05F);
                Vec3 c = local(1.0F, 1.6, 0.1, 0.0);
                level.sendParticles(p(DungeonBossRegistry.DUST, CatacombesMobs.OS), c.x, c.y, c.z, 14, 0.6, 0.05, 0.6, 0.04);
            }
            default -> {
            }
        }
    }

    /** Les poings s'abattent : dalle eclatee devant lui, puis l'onde d'os part en anneau depuis le point d'impact. */
    private void slam(ServerLevel level) {
        Vec3 c = ground(level, local(1.0F, 1.7, 0.0, 0.0));
        sound(CatacombesMobs.SND_OSC_SLAM.get(), 1.8F, 0.85F + random.nextFloat() * 0.1F);
        sound(CatacombesMobs.SND_OSC_WAVE.get(), 1.4F, 0.95F);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_DALLE, c, SLAM_R, 32, 1, 1.35).effects(0.5, 0).facing(getYRot()));
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_ONDE, c, WAVE_R, 22, 12, 0.6).effects(0.3, 20).facing(getYRot()));
        level.sendParticles(p(DungeonBossRegistry.DUST, CatacombesMobs.OS), c.x, c.y + 0.1, c.z, 24, 1.0, 0.05, 1.0, 0.06);
        level.sendParticles(p(DungeonBossRegistry.SHARD, CatacombesMobs.OS), c.x, c.y + 0.2, c.z, 12, 0.6, 0.1, 0.6, 0.15);
    }

    /** Eclats : cinq os en eventail vers la cible, legere retombee. */
    private void throwBones(ServerLevel level, @Nullable LivingEntity target) {
        Vec3 from = local(1.0F, 0.9, 2.0, 0.3);
        Vec3 aim = target != null ? target.position().add(0, target.getBbHeight() * 0.5, 0) : from.add(forward(1.0F).scale(8));
        Vec3 dir = aim.subtract(from).normalize();
        float base = (float) Math.atan2(dir.z, dir.x);
        double up = dir.y;
        sound(CatacombesMobs.SND_OSC_THROW.get(), 1.5F, 0.95F + random.nextFloat() * 0.1F);
        for (int i = -2; i <= 2; i++) {
            float a = base + i * 0.22F;
            Vec3 v = new Vec3(Mth.cos(a), up + 0.12, Mth.sin(a)).normalize().scale(0.62);
            MobShot.fire(level, this, STYLE_OS, from, v, 0.7, 0.025F, 22);
        }
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        if (shot.style() != STYLE_OS) return;
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 0.6F, 12, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, CatacombesMobs.OS), at.x, at.y, at.z, 6, 0.15, 0.15, 0.15, 0.12);
        level.playSound(null, at.x, at.y, at.z, CatacombesMobs.SND_OSC_HIT.get(), getSoundSource(), 1.0F, 0.95F + random.nextFloat() * 0.15F);
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (event != MobHazard.EV_STRIKE) return;
        if (h.style() == STYLE_CAGE) {
            level.playSound(null, h.getX(), h.getY(), h.getZ(), CatacombesMobs.SND_OSC_CAGE.get(), getSoundSource(), 1.7F, 0.95F + random.nextFloat() * 0.1F);
            level.sendParticles(p(DungeonBossRegistry.SHARD, CatacombesMobs.OS), h.getX(), h.getY() + 0.3, h.getZ(), 16, 0.8, 0.3, 0.8, 0.12);
            for (LivingEntity e : around(level, h.position(), CAGE_R, 2.0)) {
                e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 50, 9), this);         // emprisonne
                e.setDeltaMovement(0, Math.min(0, e.getDeltaMovement().y), 0);
                e.needsSync = true;
            }
        } else if (h.style() == STYLE_DALLE) {
            level.sendParticles(p(DungeonBossRegistry.DUST, CatacombesMobs.PIERRE), h.getX(), h.getY() + 0.2, h.getZ(), 16, 1.0, 0.2, 1.0, 0.08);
        }
    }

    private static Vec3 ground(ServerLevel level, Vec3 at) {
        BlockPos b = BlockPos.containing(at.x, at.y + 0.5, at.z);
        for (int i = 0; i < 6; i++, b = b.below()) {
            if (!level.getBlockState(b).getCollisionShape(level, b).isEmpty()) return new Vec3(at.x, b.getY() + 1.0, at.z);
        }
        return at;
    }

    // ------------------------------------------------------------------------------------------ boucle

    @Override
    protected void serverTick(ServerLevel level) {
        if (martelementCooldown > 0) martelementCooldown--;
        if (eclatsCooldown > 0) eclatsCooldown--;
        if (ossuaireCooldown > 0) ossuaireCooldown--;
    }

    @Override
    protected void clientTick() {
        if (random.nextInt(6) == 0) {                                                       // l'ame brule dans la cage
            Vec3 c = local(1.0F, 0.15, 1.3 + random.nextFloat() * 0.3, (random.nextFloat() - 0.5) * 0.4);
            level().addParticle(p(DungeonBossRegistry.DUST, CatacombesMobs.AME), c.x, c.y, c.z, 0, 0.02, 0);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_TAS, ground(level, position()), 1.6F, 60, 0, 0.0).facing(getYRot()));
        double w = getBbWidth() * 0.6;
        level.sendParticles(p(DungeonBossRegistry.DUST, CatacombesMobs.OS), getX(), getY() + 0.4, getZ(), 24, w, 0.4, w, 0.04);
        level.sendParticles(p(DungeonBossRegistry.GLINT, CatacombesMobs.AME), getX(), getY() + 0.9, getZ(), 10, w, 0.3, w, 0.03);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return random.nextInt(3) == 0 ? CatacombesMobs.SND_OSC_GROWL.get() : CatacombesMobs.SND_OSC_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 140;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return CatacombesMobs.SND_OSC_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return CatacombesMobs.SND_OSC_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(CatacombesMobs.SND_OSC_STEP.get(), 0.7F, 0.85F + random.nextFloat() * 0.15F);
    }

    @Override
    protected double preferredRange() {
        return 2.6;
    }
}
