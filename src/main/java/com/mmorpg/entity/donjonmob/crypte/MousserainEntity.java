package com.mmorpg.entity.donjonmob.crypte;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.DungeonMob;
import com.mmorpg.entity.donjonmob.MobHazard;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Mousserain : gisant de pierre leve par la mousse de la Crypte Gobeline. Lent, tres solide, il tient la salle.
 * <ul>
 *   <li>Taille (1,3 s, frappe 0,6 s) : leve l'epee par-dessus le heaume et l'abat devant lui (cone de 3 blocs) ; la dalle
 *       se fend et une onde de gravats court jusqu'a 4,5 blocs (on la saute).</li>
 *   <li>Rempart (2 s, frappe 1,45 s) : plante la dalle de son tombeau devant lui ; tant qu'elle est levee, tout ce qui vient
 *       de face ricoche (il faut le prendre de flanc ou de dos), puis il charge d'un coup de bouclier qui repousse loin.</li>
 *   <li>Spores (1,7 s, frappe 0,85 s) : plante l'epee et se cambre ; les champignons de ses epaules crachent un nuage qui
 *       retombe en tapis de spores autour de lui (3,4 blocs, 5 s) : poison et ralentissement, il faut en sortir.</li>
 * </ul>
 */
public class MousserainEntity extends DungeonMob {
    public static final float RENDER_SCALE = 0.5F;
    /** Aspects : dalle fendue, onde de gravats, barriere du rempart, tapis de spores, nuage de spores. */
    public static final int STYLE_FISSURE = 150, STYLE_ONDE = 151, STYLE_REMPART = 152, STYLE_TAPIS = 153, STYLE_NUAGE = 154;
    /** Fenetre du rempart (ticks de l'animation) : dalle plantee -> juste avant la charge. */
    private static final int GUARD_FROM = 6, GUARD_TO = 26;
    private int tailleCooldown = 10, rempartCooldown = 50, sporesCooldown = 90, blockSoundCd;

    public MousserainEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "mousserain", MousserainAnims.LENGTH_TICKS, MousserainAnims.STRIKE_TICKS);
        this.xpReward = 12;
    }

    /** Pointe de l'epee au sol, a la frappe de la taille. */
    private Vec3 swordTip() {
        return local(1.0F, 2.35, 0.05, 0.3);
    }

    /** Devant de la dalle, pendant le rempart. */
    public Vec3 shieldFront(float partial) {
        return local(partial, 0.95, 1.15, -0.1);
    }

    public boolean guarding() {
        return attack == MousserainAnims.REMPART && attackTick >= GUARD_FROM && attackTick <= GUARD_TO;
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (sporesCooldown <= 0 && d < 3.6) return MousserainAnims.SPORES;
        if (rempartCooldown <= 0 && d < 4.5 && (getHealth() < getMaxHealth() * 0.85F || random.nextInt(3) == 0)) return MousserainAnims.REMPART;
        if (tailleCooldown <= 0 && d < 3.2) return MousserainAnims.TAILLE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case MousserainAnims.REMPART -> {
                rempartCooldown = 150 + random.nextInt(50);
                soundVar(CrypteMobs.SND_MOU_RUMBLE.get(), 1.1F);
            }
            case MousserainAnims.SPORES -> {
                sporesCooldown = 170 + random.nextInt(60);
                soundVar(CrypteMobs.SND_MOU_RUMBLE.get(), 1.2F);
            }
            default -> {
                tailleCooldown = 30 + random.nextInt(14);
                soundVar(CrypteMobs.SND_MOU_RAISE.get(), 1.0F);
            }
        }
        tailleCooldown = Math.max(tailleCooldown, 16);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 8.0F : 0.0F;
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        if (anim == MousserainAnims.REMPART) {
            if (tick == GUARD_FROM) plantShield(level);
            int s = strikeTick(anim);
            if (tick == s - 5) sound(CrypteMobs.SND_MOU_CHARGE.get(), 1.3F, 0.95F);
            if (tick >= s - 1 && tick <= s + 3) {                                    // la charge : quelques pas lourds en avant
                Vec3 f = forward(1.0F).scale(tick <= s + 1 ? 0.42 : 0.2);
                move(MoverType.SELF, new Vec3(f.x, 0, f.z));
            }
        }
        if (anim == MousserainAnims.TAILLE && tick == 7) sound(CrypteMobs.SND_MOU_RAISE.get(), 0.8F, 1.15F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case MousserainAnims.TAILLE -> taille(level);
            case MousserainAnims.REMPART -> bash(level);
            case MousserainAnims.SPORES -> spores(level);
            default -> {
            }
        }
    }

    private void taille(ServerLevel level) {
        Vec3 g = swordTip();
        g = new Vec3(g.x, getY(), g.z);
        sound(CrypteMobs.SND_MOU_SLASH.get(), 1.5F, 0.9F + random.nextFloat() * 0.12F);
        sound(CrypteMobs.SND_MOU_WAVE.get(), 1.2F, 0.95F);
        level.sendParticles(p(DungeonBossRegistry.SHARD, CrypteMobs.PIERRE), g.x, g.y + 0.1, g.z, 16, 0.3, 0.05, 0.3, 0.14);
        level.sendParticles(p(DungeonBossRegistry.SHARD, CrypteMobs.MOUSSE), g.x, g.y + 0.1, g.z, 8, 0.3, 0.05, 0.3, 0.12);
        level.sendParticles(p(DungeonBossRegistry.DUST, 0x5E6152), g.x, g.y + 0.05, g.z, 14, 0.5, 0.05, 0.5, 0.03);
        level.sendParticles(p(DungeonBossRegistry.GLINT, CrypteMobs.PALE), g.x, g.y + 0.2, g.z, 5, 0.3, 0.1, 0.3, 0.0);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FISSURE, g, 1.7F, 70, 0, 0.0).facing(getYRot()));
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_ONDE, g, 4.5F, 22, 9, 0.45).effects(0.3, 20));
        for (LivingEntity e : cone(level, 3.0, 0.45)) {
            hit(e, 1.2);
            knock(e, position(), 0.35, 0.2);
        }
    }

    private void plantShield(ServerLevel level) {
        Vec3 s = shieldFront(1.0F);
        sound(CrypteMobs.SND_MOU_GUARD.get(), 1.4F, 0.95F);
        level.sendParticles(p(DungeonBossRegistry.DUST, 0x5E6152), s.x, getY() + 0.05, s.z, 14, 0.5, 0.05, 0.5, 0.02);
        level.sendParticles(p(DungeonBossRegistry.SHARD, CrypteMobs.MOUSSE), s.x, getY() + 0.2, s.z, 6, 0.4, 0.1, 0.4, 0.08);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_REMPART, position(), 1.0F, GUARD_TO - GUARD_FROM + 4, 0, 0.0)
                .facing(getYRot()));
    }

    private void bash(ServerLevel level) {
        Vec3 s = shieldFront(1.0F);
        sound(CrypteMobs.SND_MOU_BASH.get(), 1.6F, 0.9F + random.nextFloat() * 0.1F);
        level.sendParticles(p(DungeonBossRegistry.SHARD, CrypteMobs.PIERRE), s.x, s.y, s.z, 12, 0.3, 0.4, 0.3, 0.15);
        level.sendParticles(p(DungeonBossRegistry.DUST, 0x5E6152), s.x, getY() + 0.1, s.z, 16, 0.6, 0.1, 0.6, 0.04);
        for (LivingEntity e : cone(level, 2.8, 0.35)) {
            hit(e, 0.9);
            knock(e, position(), 1.35, 0.45);
            if (e instanceof net.minecraft.world.entity.player.Player) e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 30, 1), this);
        }
    }

    private void spores(ServerLevel level) {
        Vec3 top = position().add(0, 2.2, 0);
        sound(CrypteMobs.SND_MOU_SPORES.get(), 1.5F, 0.95F + random.nextFloat() * 0.1F);
        level.sendParticles(p(DungeonBossRegistry.DUST, CrypteMobs.SPORE), top.x, top.y, top.z, 30, 0.8, 0.3, 0.8, 0.06);
        level.sendParticles(p(DungeonBossRegistry.GLINT, CrypteMobs.PALE), top.x, top.y, top.z, 14, 1.0, 0.4, 1.0, 0.03);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_NUAGE, top, 3.4F, 46, 0, 0.0));
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.POOL, STYLE_TAPIS, position(), 3.4F, 110, 10, 0.22));
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (h.style() == STYLE_TAPIS && event == MobHazard.EV_PULSE) {
            if ((index / 10) % 2 == 0) level.playSound(null, h.getX(), h.getY(), h.getZ(), CrypteMobs.SND_MOU_CLOUD.get(), getSoundSource(), 0.7F,
                    0.9F + random.nextFloat() * 0.2F);
            level.sendParticles(p(DungeonBossRegistry.DUST, CrypteMobs.SPORE), h.getX(), h.getY() + 0.3, h.getZ(), 10, 1.6, 0.15, 1.6, 0.01);
            level.sendParticles(p(DungeonBossRegistry.GLINT, CrypteMobs.PALE), h.getX(), h.getY() + 0.4, h.getZ(), 4, 1.5, 0.3, 1.5, 0.01);
            for (LivingEntity e : around(level, h.position(), 3.4, 1.5)) e.addEffect(new MobEffectInstance(MobEffects.POISON, 50, 0), this);
        } else if (h.style() == STYLE_ONDE && event == MobHazard.EV_STRIKE) {
            double r = 4.5 * index / 9.0;
            for (int k = 0; k < 6; k++) {
                float a = random.nextFloat() * Mth.TWO_PI;
                level.sendParticles(p(DungeonBossRegistry.DUST, 0x5E6152), h.getX() + Mth.cos(a) * r, h.getY() + 0.1, h.getZ() + Mth.sin(a) * r, 1, 0.1, 0.0,
                        0.1, 0.02);
            }
        }
    }

    // ------------------------------------------------------------------------------------------ rempart : la dalle encaisse

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        if (guarding()) {
            Vec3 from = source.getSourcePosition();
            if (from == null && source.getEntity() != null) from = source.getEntity().position();
            if (from != null) {
                Vec3 d = from.subtract(position()).multiply(1, 0, 1);
                if (d.lengthSqr() > 1e-4 && d.normalize().dot(forward(1.0F)) > 0.25) {
                    Vec3 s = shieldFront(1.0F);
                    if (blockSoundCd <= 0) {
                        sound(CrypteMobs.SND_MOU_BLOCK.get(), 1.2F, 0.9F + random.nextFloat() * 0.25F);
                        blockSoundCd = 4;
                    }
                    level.sendParticles(p(DungeonBossRegistry.SPARK, 0xFFF2C8), s.x, s.y, s.z, 6, 0.2, 0.3, 0.2, 0.12);
                    level.sendParticles(p(DungeonBossRegistry.GLINT, CrypteMobs.PALE), s.x, s.y, s.z, 3, 0.3, 0.4, 0.3, 0.02);
                    return false;
                }
            }
        }
        return super.hurtServer(level, source, amount);
    }

    // ------------------------------------------------------------------------------------------ boucle

    @Override
    protected void serverTick(ServerLevel level) {
        if (tailleCooldown > 0) tailleCooldown--;
        if (rempartCooldown > 0) rempartCooldown--;
        if (sporesCooldown > 0) sporesCooldown--;
        if (blockSoundCd > 0) blockSoundCd--;
    }

    @Override
    protected void clientTick() {
        Level l = level();
        if (random.nextInt(9) == 0) {                                                    // les champignons des epaules relachent des spores
            double side = random.nextBoolean() ? 0.47 : -0.47;
            Vec3 b = local(1.0F, -0.05, 2.02, side + (random.nextFloat() - 0.5) * 0.2);
            l.addParticle(p(DungeonBossRegistry.GLINT, CrypteMobs.PALE), b.x, b.y, b.z, 0, 0.012, 0);
        }
        if (random.nextInt(24) == 0) {                                                   // la mousse suinte et goutte
            Vec3 b = local(1.0F, (random.nextFloat() - 0.5) * 0.4, 1.0 + random.nextFloat() * 0.9, (random.nextFloat() - 0.5) * 0.7);
            l.addParticle(p(DungeonBossRegistry.DUST, CrypteMobs.MOUSSE), b.x, b.y, b.z, 0, -0.03, 0);
        }
        int a = clientAttack();
        if (a == MousserainAnims.SPORES) {                                               // charge : les champignons gonflent et fument
            float ms = animMillis(a), strike = strikeTick(a) * 50.0F;
            if (ms > 300 && ms < strike && random.nextInt(2) == 0) {
                Vec3 b = local(1.0F, -0.05, 2.05, random.nextBoolean() ? 0.47 : -0.47);
                l.addParticle(p(DungeonBossRegistry.DUST, CrypteMobs.SPORE), b.x, b.y, b.z, (random.nextFloat() - 0.5) * 0.04, 0.03, (random.nextFloat() - 0.5) * 0.04);
            }
        }
    }

    @Override
    protected void clientDeathTick() {
        if (deathTime > 14 && random.nextInt(2) == 0) {
            double w = getBbWidth() * 0.8;
            level().addParticle(p(DungeonBossRegistry.DUST, 0x5E6152), getX() + (random.nextFloat() - 0.5) * w * 2, getY() + 0.3,
                    getZ() + (random.nextFloat() - 0.5) * w * 2, 0, 0.01, 0);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        double w = getBbWidth() * 0.9;
        level.sendParticles(p(DungeonBossRegistry.SHARD, CrypteMobs.PIERRE), getX(), getY() + 0.4, getZ(), 34, w, 0.3, w, 0.12);
        level.sendParticles(p(DungeonBossRegistry.SHARD, CrypteMobs.MOUSSE), getX(), getY() + 0.4, getZ(), 16, w, 0.3, w, 0.12);
        level.sendParticles(p(DungeonBossRegistry.DUST, 0x5E6152), getX(), getY() + 0.2, getZ(), 30, w, 0.15, w, 0.03);
        level.sendParticles(p(DungeonBossRegistry.GLINT, CrypteMobs.PALE), getX(), getY() + 0.5, getZ(), 12, w, 0.4, w, 0.01);
        level.playSound(null, getX(), getY(), getZ(), CrypteMobs.SND_MOU_WAVE.get(), getSoundSource(), 1.0F, 0.8F);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return CrypteMobs.SND_MOU_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return CrypteMobs.SND_MOU_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return CrypteMobs.SND_MOU_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(CrypteMobs.SND_MOU_STEP.get(), 0.75F, 0.9F + random.nextFloat() * 0.2F);
    }

    @Override
    protected double preferredRange() {
        return 2.4;
    }

    @Override
    protected double chaseSpeed() {
        return 1.05;
    }
}
