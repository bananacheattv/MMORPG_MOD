package com.mmorpg.entity.donjonmob.forge;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.DungeonMob;
import com.mmorpg.entity.donjonmob.MobHazard;
import com.mmorpg.entity.donjonmob.MobShot;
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
 * Soufflet : automate-soufflet qui attisait le foyer royal.
 * <ul>
 *   <li>Souffle (2 s, feu de 0,8 a 1,55 s) : cone de flammes continu (brule).</li>
 *   <li>Bourrasque (1,4 s, rafale 0,7 s) : se vide d'un coup et repousse loin.</li>
 *   <li>Braises (1,6 s, 0,7 / 0,9 / 1,1 s) : trois braises en cloche qui laissent des flaques ardentes.</li>
 * </ul>
 */
public class SouffletEntity extends DungeonMob {
    public static final float RENDER_SCALE = 1.0F;
    /** Aspects : cone de feu, rafale, braise (tir), flaque ardente, cendres (mort). */
    public static final int STYLE_FEU = 460, STYLE_RAFALE = 461, STYLE_BRAISE = 462, STYLE_FLAQUE = 463, STYLE_CENDRES = 464;
    private static final float FIRE_RANGE = 5.5F;
    private static final int FIRE_TICKS = 16, EMBER_FLIGHT = 16;
    private int souffleCooldown = 30, bourrasqueCooldown = 20, braisesCooldown = 70;

    public SouffletEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "soufflet", SouffletAnims.LENGTH_TICKS, SouffletAnims.STRIKE_TICKS);
        this.xpReward = 22;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (bourrasqueCooldown <= 0 && d < 2.8) return SouffletAnims.BOURRASQUE;
        if (braisesCooldown <= 0 && d > 3.5 && d < 11.0) return SouffletAnims.BRAISES;
        if (souffleCooldown <= 0 && d < FIRE_RANGE) return SouffletAnims.SOUFFLE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case SouffletAnims.BOURRASQUE -> bourrasqueCooldown = 120 + random.nextInt(40);
            case SouffletAnims.BRAISES -> braisesCooldown = 150 + random.nextInt(60);
            default -> souffleCooldown = 80 + random.nextInt(40);
        }
        sound(ForgeMobs.SND_SOU_SWELL.get(), 1.3F, anim == SouffletAnims.BOURRASQUE ? 1.2F : 1.0F);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 10.0F : 2.5F;
    }

    @Override
    protected boolean movementLocked() {
        return attack >= 0 || super.movementLocked();
    }

    private Vec3 nozzle() {
        return local(1.0F, 1.25, 1.1, 0.0);
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        int s = strikeTick(anim);
        if (anim == SouffletAnims.SOUFFLE && tick > s && tick <= s + FIRE_TICKS) {
            Vec3 n = nozzle(), f = forward(1.0F);
            for (int i = 0; i < 3; i++) {
                level.sendParticles(p(DungeonBossRegistry.SPARK, ForgeMobs.BRAISE), n.x, n.y, n.z, 0,
                        f.x + (random.nextFloat() - 0.5) * 0.4, (random.nextFloat() - 0.6) * 0.3, f.z + (random.nextFloat() - 0.5) * 0.4, 0.4);
            }
            if ((tick - s) % 5 == 1) {
                for (LivingEntity e : cone(level, FIRE_RANGE, 0.82)) {
                    if (hit(e, 0.45)) e.igniteForSeconds(3);
                }
            }
        }
        if (anim == SouffletAnims.BRAISES && (tick == s + 4 || tick == s + 8)) ember(level, target, tick == s + 4 ? -1 : 1);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        Vec3 n = nozzle();
        switch (anim) {
            case SouffletAnims.SOUFFLE -> {
                sound(ForgeMobs.SND_SOU_FIRE.get(), 1.7F, 0.95F + random.nextFloat() * 0.1F);
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FEU, n, FIRE_RANGE, FIRE_TICKS + 8, FIRE_TICKS, 0.0)
                        .facing(getYRot()));
            }
            case SouffletAnims.BOURRASQUE -> {
                sound(ForgeMobs.SND_SOU_GUST.get(), 1.8F, 0.95F + random.nextFloat() * 0.1F);
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_RAFALE, n, 4.5F, 14, 8, 0.0).facing(getYRot()));
                for (LivingEntity e : cone(level, 4.2, 0.5)) {
                    hit(e, 0.6);
                    knock(e, position(), 2.0, 0.4);
                }
                level.sendParticles(p(DungeonBossRegistry.DUST, ForgeMobs.VAPEUR), n.x, n.y, n.z, 20, 0.6, 0.3, 0.6, 0.12);
            }
            case SouffletAnims.BRAISES -> ember(level, target, 0);
            default -> {
            }
        }
    }

    /** Une braise en cloche (k = -1, 0, 1 : a gauche de la cible, dessus, a droite). */
    private void ember(ServerLevel level, @Nullable LivingEntity target, int k) {
        Vec3 from = local(1.0F, 0.9, 1.7, 0.0), f = forward(1.0F);
        Vec3 to = target != null ? target.position() : from.add(f.scale(7)).subtract(0, 1.7, 0);
        to = to.add(-f.z * k * 1.7, 0.1, f.x * k * 1.7);
        sound(ForgeMobs.SND_SOU_SPIT.get(), 1.3F, 0.95F + k * 0.08F);
        MobShot.fire(level, this, STYLE_BRAISE, from, MobShot.lob(from, to, 0.05F, EMBER_FLIGHT), 0.6, 0.05F, EMBER_FLIGHT + 2);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.POOL, STYLE_FLAQUE, to, 1.3F, EMBER_FLIGHT + 60, EMBER_FLIGHT, 0.3)
                .facing(getYRot()));
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (h.style() != STYLE_FLAQUE || event != MobHazard.EV_PULSE) return;
        if (index == h.delay()) {
            level.playSound(null, h.getX(), h.getY(), h.getZ(), ForgeMobs.SND_SOU_EMBER.get(), getSoundSource(), 1.1F, 0.95F + random.nextFloat() * 0.15F);
            level.sendParticles(p(DungeonBossRegistry.SPARK, ForgeMobs.BRAISE_VIVE), h.getX(), h.getY() + 0.2, h.getZ(), 14, 0.3, 0.1, 0.3, 0.2);
        }
        for (LivingEntity e : around(level, h.position(), h.radius(), 1.2)) e.igniteForSeconds(2);
    }

    @Override
    protected void serverTick(ServerLevel level) {
        if (souffleCooldown > 0) souffleCooldown--;
        if (bourrasqueCooldown > 0) bourrasqueCooldown--;
        if (braisesCooldown > 0) braisesCooldown--;
    }

    @Override
    protected void clientTick() {
        if (random.nextInt(8) == 0) {
            Vec3 c = local(1.0F, 1.2, 1.1, 0.0);
            level().addParticle(p(DungeonBossRegistry.SPARK, ForgeMobs.BRAISE), c.x, c.y, c.z, 0, 0.03, 0);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_CENDRES, position(), 1.4F, 44, 0, 0.0).facing(getYRot()));
        level.sendParticles(p(DungeonBossRegistry.SHARD, ForgeMobs.BRONZE), getX(), getY() + 0.6, getZ(), 18, 0.4, 0.4, 0.4, 0.12);
        level.sendParticles(p(DungeonBossRegistry.DUST, ForgeMobs.VAPEUR), getX(), getY() + 0.7, getZ(), 22, 0.5, 0.3, 0.5, 0.05);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return random.nextInt(3) == 0 ? ForgeMobs.SND_SOU_WHEEZE.get() : ForgeMobs.SND_SOU_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 130;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ForgeMobs.SND_SOU_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ForgeMobs.SND_SOU_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(ForgeMobs.SND_SOU_STEP.get(), 0.5F, 0.9F + random.nextFloat() * 0.2F);
    }

    @Override
    protected double preferredRange() {
        return 4.0;
    }
}
