package com.mmorpg.entity.donjonmob.jardins;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.DungeonMob;
import com.mmorpg.entity.donjonmob.MobHazard;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Mth;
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
 * Topiaire : golem de haie des Jardins Suspendus, lent et massif.
 * <ul>
 *   <li>Cisaille (0,9 s, frappe 0,45 s) : leve sa cisaille ouverte et la referme devant lui (2,7 blocs).</li>
 *   <li>Haie (1,5 s, frappe 0,8 s) : abat son poing de buis : une ligne de haies jaillit du sol vers la cible
 *       (8 blocs, une haie par tick), projette et ralentit qui s'y trouve.</li>
 *   <li>Tonte (1,8 s, de 0,6 a 1,45 s) : tournoie bras tendus, cisaille ouverte, dans un tourbillon de feuilles :
 *       touche quatre fois tout ce qui est a moins de 2,8 blocs.</li>
 * </ul>
 */
public class TopiaireEntity extends DungeonMob {
    public static final float RENDER_SCALE = 0.8F;
    /** Aspects : coup de cisaille, poing qui frappe, ligne de haies, tourbillon de tonte, feuilles a la mort. */
    public static final int STYLE_COUPE = 300, STYLE_FRAPPE = 301, STYLE_HAIES = 302, STYLE_TONTE = 303, STYLE_CHUTE = 304;
    public static final float LINE_LEN = 8.0F, SPIN_R = 2.8F;
    private static final int SPIN_END = 29;
    private int cisailleCooldown = 10, haieCooldown = 40, tonteCooldown = 70;

    public TopiaireEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "topiaire", TopiaireAnims.LENGTH_TICKS, TopiaireAnims.STRIKE_TICKS);
        this.xpReward = 16;
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (tonteCooldown <= 0 && d < 2.6) return TopiaireAnims.TONTE;
        if (haieCooldown <= 0 && d > 3.0 && d < 9.0) return TopiaireAnims.HAIE;
        if (cisailleCooldown <= 0 && d < 2.8) return TopiaireAnims.CISAILLE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case TopiaireAnims.HAIE -> {
                haieCooldown = 120 + random.nextInt(50);
                sound(JardinsMobs.SND_TOP_RUSTLE.get(), 1.2F, 0.85F);
            }
            case TopiaireAnims.TONTE -> {
                tonteCooldown = 160 + random.nextInt(60);
                sound(JardinsMobs.SND_TOP_OPEN.get(), 1.3F, 0.9F);
            }
            default -> {
                cisailleCooldown = 28 + random.nextInt(14);
                sound(JardinsMobs.SND_TOP_OPEN.get(), 1.2F, 0.95F + random.nextFloat() * 0.1F);
            }
        }
        cisailleCooldown = Math.max(cisailleCooldown, 14);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        if (attack == TopiaireAnims.TONTE) return 0.0F;
        return beforeStrike ? 8.0F : 2.0F;
    }

    @Override
    protected boolean movementLocked() {
        return attack == TopiaireAnims.TONTE || attack == TopiaireAnims.HAIE || super.movementLocked();
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        if (anim != TopiaireAnims.TONTE) return;
        int strike = strikeTick(anim);
        if (tick == strike - 3) sound(JardinsMobs.SND_TOP_SPIN.get(), 1.4F, 0.95F + random.nextFloat() * 0.1F);
        if (tick > strike && tick <= SPIN_END && (tick - strike) % 5 == 0) spinHit(level, tick == SPIN_END - 2);
        if (tick > strike && tick <= SPIN_END && tick % 2 == 0) {
            double a = random.nextDouble() * Math.PI * 2;
            level.sendParticles(p(DungeonBossRegistry.GLINT, JardinsMobs.FEUILLE), getX() + Math.cos(a) * SPIN_R, getY() + 0.8, getZ() + Math.sin(a) * SPIN_R,
                    2, 0.2, 0.3, 0.2, 0.02);
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case TopiaireAnims.CISAILLE -> snip(level);
            case TopiaireAnims.HAIE -> hedges(level, target);
            case TopiaireAnims.TONTE -> spinStart(level);
            default -> {
            }
        }
    }

    private void snip(ServerLevel level) {
        Vec3 c = local(1.0F, 1.6, 1.15, 0.45);
        sound(JardinsMobs.SND_TOP_SNIP.get(), 1.4F, 0.95F + random.nextFloat() * 0.1F);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_COUPE, c, 1.9F, 9, 0, 0.0).facing(getYRot()));
        boolean any = false;
        for (LivingEntity e : cone(level, 2.7, 0.5)) {
            hit(e, 1.15);
            knock(e, position(), 0.35, 0.1);
            any = true;
        }
        if (any) {
            sound(JardinsMobs.SND_TOP_CUT.get(), 1.3F, 0.95F + random.nextFloat() * 0.1F);
            level.sendParticles(p(DungeonBossRegistry.GLINT, JardinsMobs.ROSE), c.x, c.y, c.z, 8, 0.25, 0.25, 0.25, 0.05);
        }
    }

    private void hedges(ServerLevel level, @Nullable LivingEntity target) {
        Vec3 fist = local(1.0F, 1.45, 0.05, -0.45);
        sound(JardinsMobs.SND_TOP_SLAM.get(), 1.6F, 0.9F + random.nextFloat() * 0.1F);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FRAPPE, fist, 1.8F, 14, 0, 0.0).facing(getYRot()));
        level.sendParticles(p(DungeonBossRegistry.DUST, JardinsMobs.TERRE), fist.x, fist.y + 0.1, fist.z, 14, 0.5, 0.05, 0.5, 0.05);
        float yaw = getYRot();
        if (target != null) {
            Vec3 d = target.position().subtract(position());
            yaw = (float) (Mth.atan2(d.z, d.x) * Mth.RAD_TO_DEG) - 90.0F;
        }
        Vec3 start = position().add(fist.subtract(position()).multiply(1, 0, 1).scale(0.3));
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.LINE, STYLE_HAIES, start, LINE_LEN, 34, 1, 1.0).effects(0.5F, 40).facing(yaw));
    }

    private void spinStart(ServerLevel level) {
        sound(JardinsMobs.SND_TOP_LEAVES.get(), 1.4F, 1.0F);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_TONTE, position(), SPIN_R, SPIN_END - strikeTick(TopiaireAnims.TONTE) + 8, 0, 0.0)
                .facing(getYRot()));
        spinHit(level, false);
    }

    private void spinHit(ServerLevel level, boolean last) {
        for (LivingEntity e : around(level, position(), SPIN_R, 2.0)) {
            hit(e, 0.45);
            knock(e, position(), last ? 0.8 : 0.25, last ? 0.3 : 0.05);
        }
        if (random.nextBoolean()) sound(JardinsMobs.SND_TOP_SNIP.get(), 1.0F, 1.1F + random.nextFloat() * 0.15F);
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (h.style() != STYLE_HAIES || event != MobHazard.EV_STRIKE) return;
        Vec3 c = h.linePoint(index);
        if (index % 2 == 0) {
            level.playSound(null, c.x, c.y, c.z, JardinsMobs.SND_TOP_BURST.get(), getSoundSource(), 1.3F, 0.9F + random.nextFloat() * 0.2F);
        }
        level.sendParticles(p(DungeonBossRegistry.DUST, JardinsMobs.TERRE), c.x, c.y + 0.15, c.z, 5, 0.4, 0.05, 0.4, 0.03);
        level.sendParticles(p(DungeonBossRegistry.GLINT, JardinsMobs.FEUILLE), c.x, c.y + 0.9, c.z, 3, 0.4, 0.4, 0.4, 0.02);
    }

    // ------------------------------------------------------------------------------------------ boucle

    @Override
    protected void serverTick(ServerLevel level) {
        if (cisailleCooldown > 0) cisailleCooldown--;
        if (haieCooldown > 0) haieCooldown--;
        if (tonteCooldown > 0) tonteCooldown--;
    }

    @Override
    protected void clientTick() {
        if (random.nextInt(10) == 0) {                                                      // les yeux d'ambre luisent
            Vec3 c = local(1.0F, 0.45, 2.35, (random.nextFloat() - 0.5F) * 0.3);
            level().addParticle(p(DungeonBossRegistry.GLINT, JardinsMobs.AMBRE), c.x, c.y, c.z, 0, 0.005, 0);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        double w = getBbWidth() * 0.6;
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_CHUTE, position(), 1.6F, 40, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.DUST, JardinsMobs.FEUILLE_SOMBRE), getX(), getY() + 0.6, getZ(), 24, w, 0.5, w, 0.03);
        level.sendParticles(p(DungeonBossRegistry.GLINT, JardinsMobs.FEUILLE), getX(), getY() + 0.8, getZ(), 12, w, 0.6, w, 0.02);
        level.sendParticles(p(DungeonBossRegistry.DUST, JardinsMobs.TERRE_CUITE), getX(), getY() + 0.2, getZ(), 10, w, 0.1, w, 0.02);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return JardinsMobs.SND_TOP_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 120;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return JardinsMobs.SND_TOP_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return JardinsMobs.SND_TOP_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(JardinsMobs.SND_TOP_STEP.get(), 0.6F, 0.9F + random.nextFloat() * 0.15F);
    }

    @Override
    protected double preferredRange() {
        return 2.0;
    }

    @Override
    protected double chaseSpeed() {
        return 1.0;
    }
}
