package com.mmorpg.entity.donjonmob.forge;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.DungeonMob;
import com.mmorpg.entity.donjonmob.MobHazard;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.damagesource.DamageSource;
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
 * Enclumier : golem-enclume de la Forge des Profondeurs. Tres lourd, tres blinde.
 * <ul>
 *   <li>Marteau (1,5 s, frappe 0,8 s) : abat la masse devant lui : la dalle eclate (degats, projete).</li>
 *   <li>Forge (1,8 s, frappe 0,95 s) : frappe sa propre enclume ; une couronne d'etincelles brulantes s'etend (a sauter).</li>
 *   <li>Charge (1,7 s, depart 0,6 s) : baisse la corne et fonce ; s'arrete sur sa proie ou contre un mur.</li>
 * </ul>
 */
public class EnclumierEntity extends DungeonMob {
    public static final float RENDER_SCALE = 1.0F;
    /** Aspects : dalle eclatee, anneau d'etincelles, gerbe sur l'enclume, trainee de charge, ferraille (mort). */
    public static final int STYLE_DALLE = 450, STYLE_ANNEAU = 451, STYLE_GERBE = 452, STYLE_TRAINEE = 453, STYLE_FERRAILLE = 454;
    private static final float SLAM_R = 2.3F, RING_R = 5.5F;
    private static final int DASH_TO = 26;
    private final Set<UUID> rammed = new HashSet<>();
    private boolean dashing;
    private int marteauCooldown = 10, forgeCooldown = 60, chargeCooldown = 40;

    public EnclumierEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "enclumier", EnclumierAnims.LENGTH_TICKS, EnclumierAnims.STRIKE_TICKS);
        this.xpReward = 28;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (chargeCooldown <= 0 && d > 4.0 && d < 9.0) return EnclumierAnims.CHARGE;
        if (forgeCooldown <= 0 && d < 5.0) return EnclumierAnims.FORGE;
        if (marteauCooldown <= 0 && d < 3.4) return EnclumierAnims.MARTEAU;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        dashing = false;
        switch (anim) {
            case EnclumierAnims.CHARGE -> {
                chargeCooldown = 150 + random.nextInt(60);
                rammed.clear();
                sound(ForgeMobs.SND_ENCL_GROWL.get(), 1.4F, 0.95F);
            }
            case EnclumierAnims.FORGE -> {
                forgeCooldown = 170 + random.nextInt(60);
                sound(ForgeMobs.SND_ENCL_GROWL.get(), 1.2F, 0.9F);
            }
            default -> {
                marteauCooldown = 45 + random.nextInt(20);
                sound(ForgeMobs.SND_ENCL_RAISE.get(), 1.3F, 0.95F + random.nextFloat() * 0.1F);
            }
        }
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        if (attack == EnclumierAnims.CHARGE) return beforeStrike ? 14.0F : (dashing ? 2.0F : 0.0F);
        return beforeStrike ? 8.0F : 1.0F;
    }

    @Override
    protected boolean movementLocked() {
        return attack >= 0 || super.movementLocked();
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        if (anim == EnclumierAnims.FORGE && tick == 9) anvilHit(level, 0.85F);
        if (anim == EnclumierAnims.CHARGE && dashing) {
            if (tick <= DASH_TO) dash(level, tick);
            else dashing = false;
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case EnclumierAnims.MARTEAU -> {
                Vec3 c = ground(level, local(1.0F, 1.8, 0.0, 0.5));
                sound(ForgeMobs.SND_ENCL_SLAM.get(), 1.8F, 0.92F + random.nextFloat() * 0.12F);
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_DALLE, c, SLAM_R, 34, 1, 1.4).effects(0.55, 0).facing(getYRot()));
                level.sendParticles(p(DungeonBossRegistry.SPARK, ForgeMobs.BRAISE), c.x, c.y + 0.2, c.z, 22, 0.5, 0.1, 0.5, 0.25);
                level.sendParticles(p(DungeonBossRegistry.DUST, ForgeMobs.SUIE), c.x, c.y + 0.1, c.z, 18, 0.9, 0.05, 0.9, 0.05);
                level.sendParticles(p(DungeonBossRegistry.SHARD, ForgeMobs.FER), c.x, c.y + 0.2, c.z, 10, 0.6, 0.1, 0.6, 0.18);
            }
            case EnclumierAnims.FORGE -> {
                anvilHit(level, 1.0F);
                sound(ForgeMobs.SND_ENCL_SPARKS.get(), 1.7F, 1.0F);
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_ANNEAU, ground(level, position()), RING_R, 26, 16, 1.0)
                        .effects(0.3, 0).facing(getYRot()));
            }
            case EnclumierAnims.CHARGE -> {
                dashing = true;
                sound(ForgeMobs.SND_ENCL_CHARGE.get(), 1.7F, 1.0F);
            }
            default -> {
            }
        }
    }

    /** Le marteau sonne sur l'enclume : gerbe d'etincelles au-dessus des epaules. */
    private void anvilHit(ServerLevel level, float volume) {
        Vec3 c = local(1.0F, 0.5, 2.5, 0.2);
        sound(ForgeMobs.SND_ENCL_ANVIL.get(), 1.6F * volume, 0.9F + volume * 0.1F);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_GERBE, c, 1.2F, 16, 0, 0.0).facing(getYRot()));
        level.sendParticles(p(DungeonBossRegistry.SPARK, ForgeMobs.BRAISE_VIVE), c.x, c.y, c.z, 18, 0.2, 0.1, 0.2, 0.3);
    }

    private void dash(ServerLevel level, int tick) {
        Vec3 f = forward(1.0F);
        move(MoverType.SELF, new Vec3(f.x * 0.45, -0.08, f.z * 0.45));
        if (tick % 2 == 0) {
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_TRAINEE, position(), 1.0F, 20, 0, 0.0).facing(getYRot()));
            level.sendParticles(p(DungeonBossRegistry.SPARK, ForgeMobs.BRAISE), getX(), getY() + 0.1, getZ(), 6, 0.4, 0.05, 0.4, 0.1);
            sound(ForgeMobs.SND_ENCL_STEP.get(), 1.1F, 1.0F + random.nextFloat() * 0.1F);
        }
        Vec3 c = local(1.0F, 1.1, 1.0, 0.0);
        if (horizontalCollision && tick > 14) {
            dashing = false;
            sound(ForgeMobs.SND_ENCL_RAM.get(), 1.5F, 0.85F);
            level.sendParticles(p(DungeonBossRegistry.SPARK, ForgeMobs.BRAISE_VIVE), c.x, c.y + 0.6, c.z, 20, 0.3, 0.3, 0.3, 0.25);
            return;
        }
        for (LivingEntity e : around(level, c, 1.25, 2.4)) {
            if (!rammed.add(e.getUUID())) continue;
            hit(e, 1.2);
            knock(e, position(), 1.6, 0.5);
            sound(ForgeMobs.SND_ENCL_RAM.get(), 1.7F, 0.95F + random.nextFloat() * 0.1F);
            level.sendParticles(p(DungeonBossRegistry.SPARK, ForgeMobs.BRAISE_VIVE), e.getX(), e.getY() + 1.0, e.getZ(), 16, 0.3, 0.3, 0.3, 0.25);
            dashing = false;
        }
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (event == MobHazard.EV_STRIKE && h.style() == STYLE_ANNEAU) {
            for (LivingEntity e : around(level, h.position(), Math.min(RING_R, h.radius() * index / 16.0F), 1.2)) {
                if (e.onGround()) e.igniteForSeconds(2);
            }
        }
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
        if (marteauCooldown > 0) marteauCooldown--;
        if (forgeCooldown > 0) forgeCooldown--;
        if (chargeCooldown > 0) chargeCooldown--;
    }

    @Override
    protected void clientTick() {
        if (random.nextInt(5) == 0) {                                                       // fumee de la cheminee
            Vec3 c = local(1.0F, -0.5, 2.45, 0.3);
            level().addParticle(p(DungeonBossRegistry.DUST, ForgeMobs.SUIE), c.x, c.y, c.z, 0, 0.05, 0);
        }
        if (random.nextInt(12) == 0) {
            Vec3 c = local(1.0F, 0.5, 1.3, (random.nextFloat() - 0.5) * 0.5);
            level().addParticle(p(DungeonBossRegistry.SPARK, ForgeMobs.BRAISE), c.x, c.y, c.z, 0, 0.03, 0);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FERRAILLE, ground(level, position()), 1.8F, 60, 0, 0.0).facing(getYRot()));
        double w = getBbWidth() * 0.6;
        level.sendParticles(p(DungeonBossRegistry.SHARD, ForgeMobs.FER), getX(), getY() + 0.8, getZ(), 24, w, 0.5, w, 0.1);
        level.sendParticles(p(DungeonBossRegistry.SPARK, ForgeMobs.BRAISE), getX(), getY() + 1.2, getZ(), 20, w, 0.3, w, 0.15);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return random.nextInt(3) == 0 ? ForgeMobs.SND_ENCL_GROWL.get() : ForgeMobs.SND_ENCL_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 140;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ForgeMobs.SND_ENCL_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ForgeMobs.SND_ENCL_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(ForgeMobs.SND_ENCL_STEP.get(), 0.7F, 0.85F + random.nextFloat() * 0.15F);
    }

    @Override
    protected double preferredRange() {
        return 2.6;
    }
}
