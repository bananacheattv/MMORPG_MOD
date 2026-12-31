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
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Fondeur : la derniere coulee de la forge, qui s'est dressee. Insensible au feu.
 * <ul>
 *   <li>Louche (1,4 s, frappe 0,7 s) : balaie devant lui une nappe de fonte (brule).</li>
 *   <li>Coulee (1,9 s, frappe 0,9 s) : verse le creuset ; une riviere ardente file au sol vers la cible.</li>
 *   <li>Irruption (2,2 s, frappe 1,3 s) : s'enfonce dans sa flaque puis jaillit : anneau de feu et flaques.</li>
 * </ul>
 */
public class FondeurEntity extends DungeonMob {
    public static final float RENDER_SCALE = 1.0F;
    /** Aspects : nappe de fonte, riviere ardente, flaque, marmite bouillonnante, anneau d'irruption, croute (mort). */
    public static final int STYLE_NAPPE = 480, STYLE_RIVIERE = 481, STYLE_FLAQUE = 482, STYLE_BOUILLON = 483, STYLE_ERUPTION = 484, STYLE_CROUTE = 485;
    private static final float LADLE_R = 3.4F;
    private int loucheCooldown = 15, couleeCooldown = 50, irruptionCooldown = 100;

    public FondeurEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "fondeur", FondeurAnims.LENGTH_TICKS, FondeurAnims.STRIKE_TICKS);
        this.xpReward = 26;
    }

    @Override
    public boolean fireImmune() {
        return true;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (irruptionCooldown <= 0 && d < 5.0) return FondeurAnims.IRRUPTION;
        if (couleeCooldown <= 0 && d > 2.5 && d < 10.0) return FondeurAnims.COULEE;
        if (loucheCooldown <= 0 && d < 3.4) return FondeurAnims.LOUCHE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case FondeurAnims.IRRUPTION -> {
                irruptionCooldown = 220 + random.nextInt(60);
                sound(ForgeMobs.SND_FON_SINK.get(), 1.5F, 1.0F);
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_BOUILLON, position(), 2.6F, strikeTick(anim), 0, 0.0));
            }
            case FondeurAnims.COULEE -> {
                couleeCooldown = 130 + random.nextInt(50);
                sound(ForgeMobs.SND_FON_BUBBLE.get(), 1.4F, 0.9F);
            }
            default -> {
                loucheCooldown = 50 + random.nextInt(20);
                sound(ForgeMobs.SND_FON_BUBBLE.get(), 1.2F, 1.05F);
            }
        }
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 9.0F : 1.0F;
    }

    @Override
    protected boolean movementLocked() {
        return attack >= 0 || super.movementLocked();
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case FondeurAnims.LOUCHE -> {
                sound(ForgeMobs.SND_FON_LADLE.get(), 1.7F, 0.95F + random.nextFloat() * 0.1F);
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_NAPPE, local(1.0F, 0.2, 0.9, 0.0), LADLE_R, 18, 0, 0.0)
                        .facing(getYRot()));
                for (LivingEntity e : cone(level, LADLE_R, 0.35)) {
                    if (hit(e, 1.0)) e.igniteForSeconds(3);
                    knock(e, position(), 0.8, 0.25);
                }
            }
            case FondeurAnims.COULEE -> {
                sound(ForgeMobs.SND_FON_POUR.get(), 1.7F, 1.0F);
                Vec3 from = ground(level, local(1.0F, 0.9, 0.0, 0.0));
                double len = target != null ? Math.min(10.0, target.position().subtract(from).horizontalDistance() + 2.0) : 8.0;
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.LINE, STYLE_RIVIERE, from, (float) len, 70, 1, 0.8).facing(getYRot()));
            }
            case FondeurAnims.IRRUPTION -> {
                sound(ForgeMobs.SND_FON_ERUPT.get(), 2.0F, 1.0F);
                Vec3 c = ground(level, position());
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_ERUPTION, c, 5.0F, 26, 12, 1.0).effects(0.45, 0));
                for (int i = 0; i < 4; i++) {
                    double a = i * Math.PI / 2 + Math.PI / 4;
                    level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.POOL, STYLE_FLAQUE, c.add(Math.cos(a) * 2.4, 0, Math.sin(a) * 2.4),
                            1.1F, 80, 10, 0.3));
                }
                level.sendParticles(p(DungeonBossRegistry.SPARK, ForgeMobs.BRAISE_VIVE), c.x, c.y + 0.4, c.z, 40, 0.6, 0.3, 0.6, 0.35);
                level.sendParticles(p(DungeonBossRegistry.DUST, ForgeMobs.SUIE), c.x, c.y + 0.6, c.z, 20, 0.9, 0.5, 0.9, 0.05);
            }
            default -> {
            }
        }
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (h.style() == STYLE_RIVIERE && event == MobHazard.EV_STRIKE) {
            Vec3 dir = new Vec3(-Math.sin(Math.toRadians(h.getYRot())), 0, Math.cos(Math.toRadians(h.getYRot())));
            Vec3 at = h.position().add(dir.scale((index + 1) * MobHazard.LINE_STEP));
            for (LivingEntity e : around(level, at, 0.9, 1.4)) e.igniteForSeconds(3);
            level.sendParticles(p(DungeonBossRegistry.SPARK, ForgeMobs.BRAISE), at.x, at.y + 0.2, at.z, 8, 0.3, 0.05, 0.3, 0.15);
            if (index % 3 == 0) level.playSound(null, at.x, at.y, at.z, ForgeMobs.SND_FON_SIZZLE.get(), getSoundSource(), 1.1F, 0.9F + random.nextFloat() * 0.2F);
        } else if (h.style() == STYLE_FLAQUE && event == MobHazard.EV_PULSE) {
            for (LivingEntity e : around(level, h.position(), h.radius(), 1.2)) e.igniteForSeconds(2);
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
        if (loucheCooldown > 0) loucheCooldown--;
        if (couleeCooldown > 0) couleeCooldown--;
        if (irruptionCooldown > 0) irruptionCooldown--;
    }

    @Override
    protected void clientTick() {
        if (random.nextInt(4) == 0) {
            Vec3 c = local(1.0F, random.nextFloat() - 0.5, 0.3 + random.nextFloat() * 1.4, random.nextFloat() - 0.5);
            level().addParticle(p(DungeonBossRegistry.SPARK, ForgeMobs.BRAISE), c.x, c.y, c.z, 0, -0.02, 0);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_CROUTE, ground(level, position()), 1.8F, 60, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, ForgeMobs.SUIE), getX(), getY() + 0.5, getZ(), 24, 0.6, 0.4, 0.6, 0.1);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return random.nextInt(3) == 0 ? ForgeMobs.SND_FON_BUBBLE.get() : ForgeMobs.SND_FON_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 120;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ForgeMobs.SND_FON_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ForgeMobs.SND_FON_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(ForgeMobs.SND_FON_STEP.get(), 0.5F, 0.9F + random.nextFloat() * 0.2F);
    }

    @Override
    protected double preferredRange() {
        return 2.6;
    }
}
