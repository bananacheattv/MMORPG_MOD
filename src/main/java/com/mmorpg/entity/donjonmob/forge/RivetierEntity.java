package com.mmorpg.entity.donjonmob.forge;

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
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Rivetier : automate arbaletrier de la forge.
 * <ul>
 *   <li>Rivet (1,3 s, tir 0,7 s) : un rivet lourd, rapide et droit.</li>
 *   <li>Rafale (1,7 s, 0,75 / 0,9 / 1,05 s) : trois rivets en eventail.</li>
 *   <li>Clouage (1,6 s, frappe 0,8 s) : plante l'arbalete ; une ligne de rivets jaillit du sol vers la cible et la cloue.</li>
 * </ul>
 */
public class RivetierEntity extends DungeonMob {
    public static final float RENDER_SCALE = 1.0F;
    /** Aspects : rivet (tir), impact, eclair de bouche, rivets qui jaillissent, pieces (mort). */
    public static final int STYLE_RIVET = 470, STYLE_IMPACT = 471, STYLE_ECLAIR = 472, STYLE_LIGNE = 473, STYLE_PIECES = 474;
    private int rivetCooldown = 20, rafaleCooldown = 60, clouageCooldown = 90;

    public RivetierEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "rivetier", RivetierAnims.LENGTH_TICKS, RivetierAnims.STRIKE_TICKS);
        this.xpReward = 22;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (clouageCooldown <= 0 && d > 2.0 && d < 10.0) return RivetierAnims.CLOUAGE;
        if (rafaleCooldown <= 0 && d < 10.0) return RivetierAnims.RAFALE;
        if (rivetCooldown <= 0 && d < 16.0) return RivetierAnims.RIVET;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case RivetierAnims.CLOUAGE -> clouageCooldown = 180 + random.nextInt(60);
            case RivetierAnims.RAFALE -> rafaleCooldown = 120 + random.nextInt(50);
            default -> rivetCooldown = 35 + random.nextInt(20);
        }
        sound(ForgeMobs.SND_RIV_WIND.get(), 1.2F, 0.95F + random.nextFloat() * 0.1F);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 14.0F : 4.0F;
    }

    @Override
    protected boolean movementLocked() {
        return attack >= 0 || super.movementLocked();
    }

    private Vec3 muzzle() {
        return local(1.0F, 1.1, 1.45, 0.2);
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        int s = strikeTick(anim);
        if (anim == RivetierAnims.RAFALE && (tick == s + 3 || tick == s + 6)) shoot(level, target, tick == s + 3 ? -0.16F : 0.16F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case RivetierAnims.RIVET, RivetierAnims.RAFALE -> shoot(level, target, 0.0F);
            case RivetierAnims.CLOUAGE -> {
                sound(ForgeMobs.SND_RIV_PLANT.get(), 1.5F, 1.0F);
                Vec3 from = ground(level, local(1.0F, 1.1, 0.0, 0.2));
                double len = target != null ? Math.min(11.0, target.position().subtract(from).horizontalDistance() + 1.5) : 8.0;
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.LINE, STYLE_LIGNE, from, (float) len, 44, 2, 0.9).facing(getYRot()));
            }
            default -> {
            }
        }
    }

    private void shoot(ServerLevel level, @Nullable LivingEntity target, float angle) {
        Vec3 from = muzzle();
        Vec3 aim = target != null ? target.position().add(0, target.getBbHeight() * 0.55, 0) : from.add(forward(1.0F).scale(8));
        Vec3 dir = aim.subtract(from).normalize().yRot(angle);
        sound(ForgeMobs.SND_RIV_SHOT.get(), 1.5F, 0.95F + random.nextFloat() * 0.1F);
        MobShot.fire(level, this, STYLE_RIVET, from, dir.scale(1.3), 0.7, 0.008F, 24);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAIR, from, 0.6F, 6, 0, 0.0).facing(getYRot()));
        level.sendParticles(p(DungeonBossRegistry.SPARK, ForgeMobs.BRAISE_VIVE), from.x, from.y, from.z, 6, 0.08, 0.08, 0.08, 0.15);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        if (shot.style() != STYLE_RIVET) return;
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_IMPACT, at, 0.6F, 10, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SPARK, ForgeMobs.BRAISE_VIVE), at.x, at.y, at.z, 8, 0.1, 0.1, 0.1, 0.2);
        level.playSound(null, at.x, at.y, at.z, ForgeMobs.SND_RIV_HIT.get(), getSoundSource(), 1.1F, 0.95F + random.nextFloat() * 0.15F);
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (event != MobHazard.EV_STRIKE || h.style() != STYLE_LIGNE) return;
        Vec3 dir = new Vec3(-Math.sin(Math.toRadians(h.getYRot())), 0, Math.cos(Math.toRadians(h.getYRot())));
        Vec3 at = h.position().add(dir.scale((index + 1) * MobHazard.LINE_STEP));
        level.sendParticles(p(DungeonBossRegistry.SPARK, ForgeMobs.BRAISE), at.x, at.y + 0.1, at.z, 6, 0.2, 0.05, 0.2, 0.15);
        if (index % 2 == 0) level.playSound(null, at.x, at.y, at.z, ForgeMobs.SND_RIV_BURST.get(), getSoundSource(), 1.2F, 0.9F + index * 0.03F);
        for (LivingEntity e : around(level, at, 0.9, 1.6)) e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 40, 4), this);
    }

    private static Vec3 ground(ServerLevel level, Vec3 at) {
        BlockPos b = BlockPos.containing(at.x, at.y + 0.5, at.z);
        for (int i = 0; i < 6; i++, b = b.below()) {
            if (!level.getBlockState(b).getCollisionShape(level, b).isEmpty()) return new Vec3(at.x, b.getY() + 1.0, at.z);
        }
        return at;
    }

    @Override
    protected void serverTick(ServerLevel level) {
        if (rivetCooldown > 0) rivetCooldown--;
        if (rafaleCooldown > 0) rafaleCooldown--;
        if (clouageCooldown > 0) clouageCooldown--;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_PIECES, position(), 1.2F, 44, 0, 0.0).facing(getYRot()));
        level.sendParticles(p(DungeonBossRegistry.SHARD, ForgeMobs.BRONZE), getX(), getY() + 0.9, getZ(), 20, 0.3, 0.6, 0.3, 0.12);
        level.sendParticles(p(DungeonBossRegistry.SPARK, ForgeMobs.BRAISE), getX(), getY() + 1.2, getZ(), 12, 0.3, 0.4, 0.3, 0.15);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return random.nextInt(3) == 0 ? ForgeMobs.SND_RIV_CLICK.get() : ForgeMobs.SND_RIV_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 130;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ForgeMobs.SND_RIV_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ForgeMobs.SND_RIV_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(ForgeMobs.SND_RIV_STEP.get(), 0.5F, 0.9F + random.nextFloat() * 0.2F);
    }

    @Override
    protected double preferredRange() {
        return 8.0;
    }

    @Override
    protected double minRange() {
        return 3.5;
    }
}
