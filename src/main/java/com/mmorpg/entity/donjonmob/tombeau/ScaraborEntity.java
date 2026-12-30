package com.mmorpg.entity.donjonmob.tombeau;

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

import java.util.HashSet;
import java.util.Set;
import java.util.UUID;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Scarabor : scarabee sacre geant du Tombeau des Sables, carapace d'or incrustee de lapis. Lourd et blinde, il fouille le
 * sable et le retourne contre les pilleurs.
 * <ul>
 *   <li>Coup de pelle (1,0 s, frappe 0,45 s) : glisse son chaperon sous sa proie et la projette en l'air.</li>
 *   <li>Boule solaire (1,6 s, frappe 0,8 s) : ratisse le sable en une boule doree et la pousse vers la cible ; elle roule
 *       et eclate en gerbe de sable (degats autour).</li>
 *   <li>Tempete (1,6 s, souffle de 0,6 a 1,2 s) : ouvre les elytres, ses ailes soulevent un cone de sable aveuglant.</li>
 * </ul>
 */
public class ScaraborEntity extends DungeonMob {
    public static final float RENDER_SCALE = 1.0F;
    /** Aspects : pelle (gerbe), boule (tir), eclatement, tempete (cone de sable), poussiere d'or a la mort. */
    public static final int STYLE_PELLE = 350, STYLE_BOULE = 351, STYLE_ECLAT = 352, STYLE_TEMPETE = 353, STYLE_POUSSIERE = 354;
    private static final int STORM_TICKS = 12;
    private static final double STORM_RANGE = 5.0, BURST_R = 2.0;
    private int pelleCooldown = 10, bouleCooldown = 30, tempeteCooldown = 50;
    private final Set<UUID> blinded = new HashSet<>();

    public ScaraborEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "scarabor", ScaraborAnims.LENGTH_TICKS, ScaraborAnims.STRIKE_TICKS);
        this.xpReward = 16;
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (tempeteCooldown <= 0 && d < 4.5) return ScaraborAnims.TEMPETE;
        if (pelleCooldown <= 0 && d < 2.4) return ScaraborAnims.PELLE;
        if (bouleCooldown <= 0 && d > 3.0 && d < 12.0) return ScaraborAnims.BOULE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case ScaraborAnims.TEMPETE -> {
                tempeteCooldown = 150 + random.nextInt(50);
                sound(TombeauMobs.SND_SCA_ELYTRA.get(), 1.3F, 1.0F);
            }
            case ScaraborAnims.BOULE -> {
                bouleCooldown = 90 + random.nextInt(40);
                sound(TombeauMobs.SND_SCA_RAKE.get(), 1.3F, 1.0F);
            }
            default -> {
                pelleCooldown = 40 + random.nextInt(20);
                sound(TombeauMobs.SND_SCA_SHOVEL.get(), 1.2F, 1.0F);
            }
        }
        pelleCooldown = Math.max(pelleCooldown, 16);
        blinded.clear();
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 14.0F : (attack == ScaraborAnims.TEMPETE ? 3.0F : 0.0F);
    }

    @Override
    protected boolean movementLocked() {
        return attack >= 0 || super.movementLocked();
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        if (anim == ScaraborAnims.BOULE && tick > 2 && tick < 14 && tick % 3 == 0) {               // le sable gicle sous les rateaux
            Vec3 c = local(1.0F, 1.2, 0.1, 0.0);
            level.sendParticles(p(DungeonBossRegistry.DUST, TombeauMobs.SABLE), c.x, c.y, c.z, 5, 0.3, 0.1, 0.3, 0.05);
        }
        int s = strikeTick(anim);
        if (anim == ScaraborAnims.TEMPETE && tick >= s && tick < s + STORM_TICKS && (tick - s) % 2 == 0) storm(level);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case ScaraborAnims.PELLE -> shovel(level);
            case ScaraborAnims.BOULE -> ball(level, target);
            case ScaraborAnims.TEMPETE -> {
                sound(TombeauMobs.SND_SCA_STORM.get(), 1.6F, 1.0F);
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_TEMPETE, local(1.0F, 1.0, 0.4, 0.0), (float) STORM_RANGE,
                        STORM_TICKS + 8, 0, 0.0).facing(getYRot()));
            }
            default -> {
            }
        }
    }

    /** Coup de pelle : le chaperon passe sous la proie et la projette en l'air. */
    private void shovel(ServerLevel level) {
        Vec3 c = local(1.0F, 1.3, 0.1, 0.0);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_PELLE, c, 1.4F, 16, 0, 0.0).facing(getYRot()));
        level.sendParticles(p(DungeonBossRegistry.DUST, TombeauMobs.SABLE), c.x, c.y + 0.1, c.z, 14, 0.4, 0.2, 0.4, 0.08);
        boolean any = false;
        for (LivingEntity e : cone(level, 2.6, 0.5)) {
            if (!hit(e, 0.9)) continue;
            any = true;
            knock(e, position(), 0.35, 0.85);
        }
        if (any) sound(TombeauMobs.SND_SCA_TOSS.get(), 1.4F, 0.95F + random.nextFloat() * 0.1F);
    }

    /** Boule solaire : roule au ras du sol vers la cible. */
    private void ball(ServerLevel level, @Nullable LivingEntity target) {
        Vec3 from = local(1.0F, 1.6, 0.45, 0.0);
        Vec3 aim = target != null ? target.position().add(0, 0.45, 0) : from.add(forward(1.0F).scale(6));
        Vec3 d = aim.subtract(from).multiply(1, 0, 1);
        Vec3 v = d.lengthSqr() < 0.01 ? forward(1.0F).scale(0.32) : d.normalize().scale(0.32);
        MobShot.fire(level, this, STYLE_BOULE, from, v, 1.0, 0.0F, 34);
        sound(TombeauMobs.SND_SCA_ROLL.get(), 1.5F, 1.0F);
    }

    /** Tempete : souffle de sable devant lui ; chaque proie est aveuglee et repoussee une fois, griffee par le sable. */
    private void storm(ServerLevel level) {
        Vec3 f = forward(1.0F);
        for (int i = 0; i < 4; i++) {
            double u = 0.8 + random.nextDouble() * (STORM_RANGE - 0.8);
            Vec3 at = position().add(f.scale(u)).add(0, 0.3 + random.nextDouble() * 1.2, 0);
            level.sendParticles(p(DungeonBossRegistry.DUST, TombeauMobs.SABLE), at.x, at.y, at.z, 3, 0.4, 0.3, 0.4, 0.06);
        }
        for (LivingEntity e : cone(level, STORM_RANGE, 0.55)) {
            if (!blinded.add(e.getUUID()) || !hit(e, 0.6)) continue;
            e.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 50, 0), this);
            knock(e, position(), 0.7, 0.15);
        }
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        if (shot.style() != STYLE_BOULE) return;
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, new Vec3(at.x, shot.getY() - 0.45, at.z), (float) BURST_R, 22, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, TombeauMobs.SND_SCA_BURST.get(), getSoundSource(), 1.5F, 0.9F + random.nextFloat() * 0.2F);
        level.sendParticles(p(DungeonBossRegistry.DUST, TombeauMobs.SABLE), at.x, at.y, at.z, 22, 0.7, 0.3, 0.7, 0.1);
        level.sendParticles(p(DungeonBossRegistry.GLINT, TombeauMobs.SOLEIL), at.x, at.y + 0.2, at.z, 8, 0.6, 0.3, 0.6, 0.04);
        for (LivingEntity e : around(level, at, BURST_R, 2.0)) {
            if (e == direct) continue;
            if (hit(e, 0.6)) knock(e, at, 0.5, 0.25);
        }
    }

    // ------------------------------------------------------------------------------------------ boucle

    @Override
    protected void serverTick(ServerLevel level) {
        if (pelleCooldown > 0) pelleCooldown--;
        if (bouleCooldown > 0) bouleCooldown--;
        if (tempeteCooldown > 0) tempeteCooldown--;
    }

    @Override
    protected void clientTick() {
        if (random.nextInt(14) == 0) {                                                       // reflet d'or sur la carapace
            Vec3 c = local(1.0F, -0.2 + random.nextDouble() * 0.6, 0.75, (random.nextDouble() - 0.5) * 0.8);
            level().addParticle(p(DungeonBossRegistry.SPARK, TombeauMobs.SOLEIL), c.x, c.y, c.z, 0, 0, 0);
        }
        if (getDeltaMovement().horizontalDistanceSqr() > 0.002 && random.nextInt(3) == 0) {
            level().addParticle(p(DungeonBossRegistry.DUST, TombeauMobs.SABLE), getX() + (random.nextDouble() - 0.5) * 1.2, getY() + 0.05,
                    getZ() + (random.nextDouble() - 0.5) * 1.2, 0, 0.01, 0);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_POUSSIERE, position(), 1.4F, 40, 0, 0.0));
        double w = getBbWidth() * 0.7;
        level.sendParticles(p(DungeonBossRegistry.GLINT, TombeauMobs.SOLEIL), getX(), getY() + 0.4, getZ(), 14, w, 0.3, w, 0.02);
        level.sendParticles(p(DungeonBossRegistry.DUST, TombeauMobs.SABLE), getX(), getY() + 0.3, getZ(), 16, w, 0.2, w, 0.03);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return random.nextInt(2) == 0 ? TombeauMobs.SND_SCA_CLICK.get() : TombeauMobs.SND_SCA_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 110;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return TombeauMobs.SND_SCA_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return TombeauMobs.SND_SCA_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(TombeauMobs.SND_SCA_STEP.get(), 0.45F, 0.95F + random.nextFloat() * 0.2F);
    }

    @Override
    protected double preferredRange() {
        return 1.9;
    }
}
