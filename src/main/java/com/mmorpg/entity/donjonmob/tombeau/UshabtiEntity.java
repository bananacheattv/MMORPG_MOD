package com.mmorpg.entity.donjonmob.tombeau;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.DungeonMob;
import com.mmorpg.entity.donjonmob.MobHazard;
import com.mmorpg.entity.donjonmob.MobShot;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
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
 * Ushabti : serviteur funeraire de faience du Tombeau des Sables, reveille pour travailler a la place du mort. Lent et
 * dur (la faience encaisse), il avance a petits sauts raides et laboure tout ce qui se trouve devant lui.
 * <ul>
 *   <li>Houes (1,3 s, frappe 0,6 s) : abat ses deux houes devant lui ; la dalle se fend (cone de 3 blocs, souleve).</li>
 *   <li>Sillon (1,6 s, frappe 0,7 s) : plante une houe et tire ; un sillon file vers la cible (9 blocs), la terre
 *       jaillit et des epis d'orge surgissent (ralentit) ; a esquiver de cote.</li>
 *   <li>« Me voici » (1,8 s, frappe 0,9 s) : bondit et retombe de tout son poids : coup autour de lui, onde d'eclats
 *       (5 blocs, a sauter) et eclats de faience projetes en couronne.</li>
 * </ul>
 */
public class UshabtiEntity extends DungeonMob {
    public static final float RENDER_SCALE = 1.2F;
    /** Aspects : dalle fendue, sillon d'epis, onde d'eclats, eclat de faience (tir), bris a la mort. */
    public static final int STYLE_FENTE = 370, STYLE_SILLON = 371, STYLE_APPEL = 372, STYLE_ECLAT = 373, STYLE_BRIS = 374;
    private static final int APPEL_DELAY = 10, SHARDS = 8;
    private static final float APPEL_R = 5.0F, FURROW_LEN = 9.0F;
    private int houeCooldown = 10, sillonCooldown = 30, appelCooldown = 60;

    public UshabtiEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "ushabti", UshabtiAnims.LENGTH_TICKS, UshabtiAnims.STRIKE_TICKS);
        this.xpReward = 15;
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (appelCooldown <= 0 && d < 4.5) return UshabtiAnims.APPEL;
        if (houeCooldown <= 0 && d < 2.9) return UshabtiAnims.HOUES;
        if (sillonCooldown <= 0 && d > 3.0 && d < FURROW_LEN + 1) return UshabtiAnims.SILLON;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case UshabtiAnims.APPEL -> appelCooldown = 150 + random.nextInt(50);
            case UshabtiAnims.SILLON -> sillonCooldown = 90 + random.nextInt(40);
            default -> houeCooldown = 40 + random.nextInt(16);
        }
        sound(TombeauMobs.SND_USH_CLINK.get(), 0.9F, 0.9F + random.nextFloat() * 0.2F);
        houeCooldown = Math.max(houeCooldown, 16);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 12.0F : 3.0F;
    }

    @Override
    protected boolean movementLocked() {
        return attack >= 0 || super.movementLocked();
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        int s = strikeTick(anim);
        if (anim == UshabtiAnims.HOUES && tick == s - 3) sound(TombeauMobs.SND_USH_SWING.get(), 1.2F, 0.95F + random.nextFloat() * 0.1F);
        if (anim == UshabtiAnims.SILLON && tick == s - 3) sound(TombeauMobs.SND_USH_SWING.get(), 1.0F, 1.1F);
        if (anim == UshabtiAnims.APPEL) {
            if (tick == 10) {                                                              // il s'arrache du sol
                sound(TombeauMobs.SND_USH_LEAP.get(), 1.3F, 1.0F);
                level.sendParticles(p(DungeonBossRegistry.DUST, TombeauMobs.SABLE), getX(), getY() + 0.1, getZ(), 14, 0.5, 0.05, 0.5, 0.06);
            }
            if (tick == 6) {                                                               // « me voici » : les yeux s'allument
                Vec3 c = local(1.0F, 0.25, 1.55, 0.0);
                level.sendParticles(p(DungeonBossRegistry.GLINT, TombeauMobs.FAIENCE), c.x, c.y, c.z, 8, 0.15, 0.1, 0.15, 0.02);
            }
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case UshabtiAnims.HOUES -> hoes(level);
            case UshabtiAnims.SILLON -> furrow(level, target);
            case UshabtiAnims.APPEL -> landing(level);
            default -> {
            }
        }
    }

    /** Houes : les deux lames frappent la dalle devant lui. */
    private void hoes(ServerLevel level) {
        Vec3 c = local(1.0F, 1.9, 0.0, 0.0);
        Vec3 g = new Vec3(c.x, getY() + 0.02, c.z);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FENTE, g, 1.7F, 46, 0, 0.0).facing(getYRot()));
        sound(TombeauMobs.SND_USH_CRACK.get(), 1.5F, 0.9F + random.nextFloat() * 0.15F);
        level.sendParticles(p(DungeonBossRegistry.DUST, TombeauMobs.SABLE), g.x, g.y + 0.1, g.z, 18, 0.5, 0.1, 0.5, 0.07);
        level.sendParticles(p(DungeonBossRegistry.GLINT, TombeauMobs.FAIENCE), g.x, g.y + 0.3, g.z, 6, 0.4, 0.2, 0.4, 0.03);
        for (LivingEntity e : cone(level, 3.0, 0.5)) {
            if (hit(e, 1.0)) knock(e, position(), 0.3, 0.45);
        }
    }

    /** Sillon : file de la houe plantee vers la cible. */
    private void furrow(ServerLevel level, @Nullable LivingEntity target) {
        float yaw = getYRot();
        if (target != null) {
            Vec3 d = target.position().subtract(position());
            yaw = (float) (Mth.atan2(d.z, d.x) * Mth.RAD_TO_DEG) - 90.0F;
        }
        sound(TombeauMobs.SND_USH_FURROW.get(), 1.5F, 1.0F);
        Vec3 start = new Vec3(getX(), getY() + 0.02, getZ());
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.LINE, STYLE_SILLON, start, FURROW_LEN, 40, 1, 0.85).effects(0.35F, 50).facing(yaw));
    }

    /** Retombee du bond : coup autour de lui, onde d'eclats, couronne d'eclats de faience. */
    private void landing(ServerLevel level) {
        sound(TombeauMobs.SND_USH_SHATTER.get(), 1.8F, 1.0F);
        sound(TombeauMobs.SND_USH_CRACK.get(), 1.4F, 0.8F);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_APPEL, position(), APPEL_R, APPEL_DELAY + 14, APPEL_DELAY, 0.7).effects(0.3, 0));
        level.sendParticles(p(DungeonBossRegistry.DUST, TombeauMobs.SABLE), getX(), getY() + 0.1, getZ(), 26, 0.9, 0.05, 0.9, 0.08);
        for (LivingEntity e : around(level, position(), 2.2, 2.0)) {
            if (hit(e, 1.0)) knock(e, position(), 0.6, 0.4);
        }
        Vec3 from = position().add(0, 0.7, 0);
        float base = getYRot() * Mth.DEG_TO_RAD;
        for (int i = 0; i < SHARDS; i++) {
            float a = base + i * Mth.TWO_PI / SHARDS + (random.nextFloat() - 0.5F) * 0.3F;
            Vec3 v = new Vec3(-Mth.sin(a) * 0.36, 0.22 + random.nextFloat() * 0.08, Mth.cos(a) * 0.36);
            MobShot.fire(level, this, STYLE_ECLAT, from.add(v.normalize().scale(0.5)), v, 0.45, 0.035F, 26);
        }
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        if (shot.style() != STYLE_ECLAT) return;
        level.sendParticles(p(DungeonBossRegistry.GLINT, TombeauMobs.FAIENCE), at.x, at.y + 0.1, at.z, 3, 0.15, 0.1, 0.15, 0.02);
        if (random.nextInt(3) == 0) level.playSound(null, at.x, at.y, at.z, TombeauMobs.SND_USH_CLINK.get(), getSoundSource(), 0.6F, 1.3F + random.nextFloat() * 0.2F);
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (event != MobHazard.EV_STRIKE) return;
        if (h.style() == STYLE_SILLON) {
            Vec3 c = h.linePoint(index);
            level.sendParticles(p(DungeonBossRegistry.DUST, TombeauMobs.SABLE), c.x, c.y + 0.2, c.z, 6, 0.3, 0.15, 0.3, 0.06);
            if (index % 2 == 0) level.playSound(null, c.x, c.y, c.z, TombeauMobs.SND_USH_EARS.get(), getSoundSource(), 1.0F, 0.9F + random.nextFloat() * 0.2F);
        } else if (h.style() == STYLE_APPEL) {
            Vec3 c = h.position();
            double r = APPEL_R * index / (double) APPEL_DELAY;
            for (int i = 0; i < 6; i++) {
                double a = random.nextDouble() * Math.PI * 2;
                level.sendParticles(p(DungeonBossRegistry.GLINT, TombeauMobs.FAIENCE), c.x + Math.cos(a) * r, c.y + 0.3, c.z + Math.sin(a) * r, 1, 0.1, 0.1, 0.1, 0.02);
            }
        }
    }

    // ------------------------------------------------------------------------------------------ boucle

    @Override
    protected void serverTick(ServerLevel level) {
        if (houeCooldown > 0) houeCooldown--;
        if (sillonCooldown > 0) sillonCooldown--;
        if (appelCooldown > 0) appelCooldown--;
    }

    @Override
    protected void clientTick() {
        if (random.nextInt(14) == 0) {                                                      // reflets de la glacure
            Vec3 c = local(1.0F, -0.2 + random.nextDouble() * 0.4, 0.3 + random.nextDouble() * 1.1, (random.nextDouble() - 0.5) * 0.5);
            level().addParticle(p(DungeonBossRegistry.GLINT, TombeauMobs.FAIENCE), c.x, c.y, c.z, 0, 0.005, 0);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        Vec3 c = local(1.0F, 1.0, 0.0, 0.0);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_BRIS, new Vec3(c.x, getY(), c.z), 1.3F, 50, 0, 0.0).facing(getYRot()));
        level.sendParticles(p(DungeonBossRegistry.GLINT, TombeauMobs.FAIENCE), c.x, getY() + 0.3, c.z, 14, 0.7, 0.2, 0.7, 0.04);
        level.sendParticles(p(DungeonBossRegistry.DUST, TombeauMobs.SABLE), c.x, getY() + 0.2, c.z, 12, 0.7, 0.1, 0.7, 0.03);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return TombeauMobs.SND_USH_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 140;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return TombeauMobs.SND_USH_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return TombeauMobs.SND_USH_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(TombeauMobs.SND_USH_STEP.get(), 0.5F, 0.95F + random.nextFloat() * 0.15F);
    }

    @Override
    protected double preferredRange() {
        return 2.0;
    }
}
