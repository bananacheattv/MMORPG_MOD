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
 * Runegarde : spectre du dernier gardien des runes.
 * <ul>
 *   <li>Taille (1,5 s, frappe 0,7 s) : large coup de hache runique.</li>
 *   <li>Rune (1,6 s, trace 0,8 s) : une rune se dessine sous la cible et explose peu apres (a quitter).</li>
 *   <li>Serment (2 s, frappe 0,9 s) : plante la hache ; un cercle de runes le soigne, soigne les siens et brule les intrus.</li>
 * </ul>
 */
public class RunegardeEntity extends DungeonMob {
    public static final float RENDER_SCALE = 1.0F;
    /** Aspects : arc de hache, rune explosive, cercle du serment, depart d'ame (mort). */
    public static final int STYLE_ARC = 490, STYLE_RUNE = 491, STYLE_SERMENT = 492, STYLE_AME = 493;
    private static final int RUNE_DELAY = 18;
    private static final float AXE_R = 3.6F, OATH_R = 4.0F;
    private int tailleCooldown = 15, runeCooldown = 45, sermentCooldown = 120;

    public RunegardeEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "runegarde", RunegardeAnims.LENGTH_TICKS, RunegardeAnims.STRIKE_TICKS);
        this.xpReward = 28;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (sermentCooldown <= 0 && d < 8.0 && getHealth() < getMaxHealth() * 0.8F) return RunegardeAnims.SERMENT;
        if (runeCooldown <= 0 && d > 2.5 && d < 12.0) return RunegardeAnims.RUNE;
        if (tailleCooldown <= 0 && d < 3.4) return RunegardeAnims.TAILLE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case RunegardeAnims.SERMENT -> sermentCooldown = 300 + random.nextInt(80);
            case RunegardeAnims.RUNE -> {
                runeCooldown = 100 + random.nextInt(40);
                sound(ForgeMobs.SND_RUN_DRAW.get(), 1.4F, 1.0F);
            }
            default -> tailleCooldown = 45 + random.nextInt(20);
        }
        sound(ForgeMobs.SND_RUN_MURMUR.get(), 1.2F, 0.95F + random.nextFloat() * 0.1F);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 10.0F : 2.0F;
    }

    @Override
    protected boolean movementLocked() {
        return attack >= 0 || super.movementLocked();
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case RunegardeAnims.TAILLE -> {
                sound(ForgeMobs.SND_RUN_CLEAVE.get(), 1.7F, 0.95F + random.nextFloat() * 0.1F);
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ARC, local(1.0F, 0.2, 1.1, 0.0), AXE_R, 12, 0, 0.0)
                        .facing(getYRot()));
                for (LivingEntity e : cone(level, AXE_R, 0.25)) {
                    hit(e, 1.15);
                    knock(e, position(), 1.0, 0.3);
                }
            }
            case RunegardeAnims.RUNE -> {
                Vec3 at = ground(level, target != null ? target.position() : position().add(forward(1.0F).scale(5)));
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_RUNE, at, 2.0F, RUNE_DELAY + 20, RUNE_DELAY, 1.3).effects(0.4, 30));
            }
            case RunegardeAnims.SERMENT -> {
                sound(ForgeMobs.SND_RUN_OATH.get(), 1.9F, 1.0F);
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.POOL, STYLE_SERMENT, ground(level, position()), OATH_R, 100, 4, 0.25));
            }
            default -> {
            }
        }
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (h.style() == STYLE_RUNE && event == MobHazard.EV_STRIKE) {
            level.playSound(null, h.getX(), h.getY(), h.getZ(), ForgeMobs.SND_RUN_BURST.get(), getSoundSource(), 1.6F, 0.95F + random.nextFloat() * 0.1F);
            level.sendParticles(p(DungeonBossRegistry.GLINT, ForgeMobs.RUNE), h.getX(), h.getY() + 0.6, h.getZ(), 16, 0.7, 0.5, 0.7, 0.08);
        } else if (h.style() == STYLE_SERMENT && event == MobHazard.EV_PULSE) {
            for (DungeonMob m : level.getEntitiesOfClass(DungeonMob.class, h.getBoundingBox().inflate(OATH_R, 2.0, OATH_R),
                    m -> m.isAlive() && m.distanceToSqr(h) <= OATH_R * OATH_R)) {
                if (m.getHealth() >= m.getMaxHealth()) continue;
                m.heal(m.getMaxHealth() * 0.025F);
                level.sendParticles(p(DungeonBossRegistry.GLINT, ForgeMobs.RUNE), m.getX(), m.getY() + 1.2, m.getZ(), 5, 0.3, 0.5, 0.3, 0.03);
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
        if (tailleCooldown > 0) tailleCooldown--;
        if (runeCooldown > 0) runeCooldown--;
        if (sermentCooldown > 0) sermentCooldown--;
    }

    @Override
    protected void clientTick() {
        if (random.nextInt(4) == 0) {
            Vec3 c = local(1.0F, random.nextFloat() - 0.5, 0.2 + random.nextFloat() * 0.4, random.nextFloat() - 0.5);
            level().addParticle(p(DungeonBossRegistry.DUST, ForgeMobs.RUNE), c.x, c.y, c.z, 0, -0.01, 0);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_AME, position(), 1.4F, 44, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.GLINT, ForgeMobs.RUNE), getX(), getY() + 1.0, getZ(), 18, 0.4, 0.6, 0.4, 0.05);
        level.sendParticles(p(DungeonBossRegistry.SHARD, ForgeMobs.BRONZE), getX(), getY() + 0.8, getZ(), 12, 0.3, 0.4, 0.3, 0.08);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return random.nextInt(3) == 0 ? ForgeMobs.SND_RUN_MURMUR.get() : ForgeMobs.SND_RUN_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 140;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ForgeMobs.SND_RUN_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ForgeMobs.SND_RUN_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(ForgeMobs.SND_RUN_STEP.get(), 0.5F, 0.9F + random.nextFloat() * 0.2F);
    }

    @Override
    protected double preferredRange() {
        return 2.8;
    }
}
