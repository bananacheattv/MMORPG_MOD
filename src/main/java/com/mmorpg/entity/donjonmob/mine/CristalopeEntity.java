package com.mmorpg.entity.donjonmob.mine;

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
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.HashSet;
import java.util.Set;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Cristalope : cloporte geant a carapace de calcite de la Mine d'Amethyste. Rapide et bas sur pattes ; enroule, il encaisse
 * (degats reduits de moitie), mais sonne apres un choc il est vulnerable.
 * <ul>
 *   <li>Morsure (0,9 s, frappe 0,42 s) : se cabre et pince devant lui (1,8 bloc).</li>
 *   <li>Roulade (2,6 s, depart 0,5 s) : se roule en boule et fonce vers la cible en ligne presque droite (0,38 bloc par
 *       tick, 1,55 s au plus, il corrige un peu sa trajectoire) ; laisse un sillon de cristal. S'il percute quelqu'un, il le
 *       renverse et rebondit ; contre un mur, il rebondit et reste sonne (choc : 1,6 s, degats subis +30 %).</li>
 *   <li>Herisson (1,8 s, eclat 1,0 s) : roule en boule sur place, un cercle s'annonce, ses cristaux grandissent puis
 *       eclatent : une couronne de cristaux jaillit autour de lui (2,8 blocs) et huit eclats partent en etoile.</li>
 * </ul>
 */
public class CristalopeEntity extends DungeonMob {
    public static final float RENDER_SCALE = 0.5F;
    /** Aspects : eclat de cristal (tir), sillon de la roulade, couronne du herisson, impact du choc. */
    public static final int STYLE_ECLAT = 110, STYLE_SILLON = 111, STYLE_COURONNE = 112, STYLE_IMPACT = 113;
    private static final double ROLL_SPEED = 0.38;
    private static final int ROLL_END = 41;
    private int morsureCooldown = 10, rouladeCooldown = 50, herissonCooldown = 90;
    private float rollYaw;
    private final Set<Integer> rolled = new HashSet<>();

    public CristalopeEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "cristalope", CristalopeAnims.LENGTH_TICKS, CristalopeAnims.STRIKE_TICKS);
        this.xpReward = 9;
    }

    /** Vrai quand il est roule en boule (serveur) : il encaisse mieux. */
    public boolean curled() {
        return (attack == CristalopeAnims.ROULADE && attackTick >= 8 && attackTick <= ROLL_END + 4)
                || (attack == CristalopeAnims.HERISSON && attackTick >= 7 && attackTick <= 26);
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (herissonCooldown <= 0 && d < 3.2) return CristalopeAnims.HERISSON;
        if (rouladeCooldown <= 0 && d > 4.0 && d < 13.0) return CristalopeAnims.ROULADE;
        if (morsureCooldown <= 0 && d < 2.1) return CristalopeAnims.MORSURE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case CristalopeAnims.ROULADE -> {
                rouladeCooldown = 120 + random.nextInt(50);
                rollYaw = getYRot();
                rolled.clear();
                soundVar(MineMobs.SND_CRI_CURL.get(), 1.0F);
            }
            case CristalopeAnims.HERISSON -> {
                herissonCooldown = 150 + random.nextInt(50);
                soundVar(MineMobs.SND_CRI_CURL.get(), 1.0F);
                Vec3 at = position();
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_COURONNE, at, 2.8F, 20 + 36, 20, 1.0).effects(0.5, 25));
            }
            case CristalopeAnims.CHOC -> choc(level, false);
            default -> {
                morsureCooldown = 18 + random.nextInt(10);
                soundVar(MineMobs.SND_CRI_BITE.get(), 0.9F);
            }
        }
        morsureCooldown = Math.max(morsureCooldown, 10);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        if (attack == CristalopeAnims.ROULADE || attack == CristalopeAnims.CHOC || attack == CristalopeAnims.HERISSON) return 0.0F;
        return beforeStrike ? 14.0F : 4.0F;
    }

    @Override
    protected boolean movementLocked() {
        return attack == CristalopeAnims.ROULADE;
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        if (anim == CristalopeAnims.ROULADE) {
            if (tick < strikeTick(anim)) {                                               // s'enroule, vise
                if (target != null) rollYaw = Mth.approachDegrees(rollYaw, yawTo(target), 18.0F);
                face(rollYaw);
                return;
            }
            if (tick == strikeTick(anim)) {
                sound(MineMobs.SND_CRI_ROLL.get(), 1.3F, 1.0F);
                level.sendParticles(p(DungeonBossRegistry.DUST, 0x6B5F5C), getX(), getY() + 0.1, getZ(), 14, 0.4, 0.05, 0.4, 0.04);
            }
            if (tick <= ROLL_END) roll(level, tick, target);
            return;
        }
        super.onAttackTick(level, anim, tick, target);
    }

    private float yawTo(Entity t) {
        return (float) (Mth.atan2(t.getZ() - getZ(), t.getX() - getX()) * Mth.RAD_TO_DEG) - 90.0F;
    }

    private void face(float yaw) {
        setYRot(yaw);
        yBodyRot = yaw;
        yHeadRot = yaw;
    }

    /** Un tick de roulade : avance (deplacement scripte, marche aussi sans IA), renverse ce qu'il touche, rebondit sur un mur. */
    private void roll(ServerLevel level, int tick, @Nullable LivingEntity target) {
        if (target != null) rollYaw = Mth.approachDegrees(rollYaw, yawTo(target), 2.5F);
        face(rollYaw);
        Vec3 dir = forward(1.0F);
        double sp = ROLL_SPEED * Math.min(1.0, (tick - strikeTick(CristalopeAnims.ROULADE) + 2) / 4.0);
        Vec3 before = position();
        move(MoverType.SELF, new Vec3(dir.x * sp, -0.08, dir.z * sp));
        setDeltaMovement(Vec3.ZERO);
        if (tick % 2 == 0) {
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_SILLON, before, 0.9F, 50, 0, 0.0).facing(rollYaw));
            level.sendParticles(p(DungeonBossRegistry.SHARD, MineMobs.QUARTZ), getX(), getY() + 0.1, getZ(), 3, 0.2, 0.05, 0.2, 0.08);
        }
        for (LivingEntity e : around(level, position().add(dir.scale(0.3)), 0.95, 1.4)) {
            if (!rolled.add(e.getId())) continue;
            hit(e, 1.2);
            knock(e, position(), 0.9, 0.45);
            bounce(level, false);
            return;
        }
        if (horizontalCollision && tick > strikeTick(CristalopeAnims.ROULADE) + 2) bounce(level, true);
    }

    /** Rebond de la boule : en arriere, sonne (choc). */
    private void bounce(ServerLevel level, boolean wall) {
        chainAttack(level, CristalopeAnims.CHOC);
        choc(level, wall);
        Vec3 back = forward(1.0F).scale(-0.45);
        move(MoverType.SELF, new Vec3(back.x, 0, back.z));
        setDeltaMovement(Vec3.ZERO);
    }

    private void choc(ServerLevel level, boolean wall) {
        Vec3 f = local(1.0F, 0.45, 0.35, 0.0);
        sound(MineMobs.SND_CRI_CRASH.get(), wall ? 1.6F : 1.3F, wall ? 0.9F : 1.05F);
        level.sendParticles(p(DungeonBossRegistry.SHARD, MineMobs.QUARTZ), f.x, f.y, f.z, wall ? 22 : 14, 0.3, 0.3, 0.3, 0.18);
        level.sendParticles(p(DungeonBossRegistry.SHARD, MineMobs.AME), f.x, f.y, f.z, wall ? 12 : 6, 0.3, 0.3, 0.3, 0.16);
        level.sendParticles(p(DungeonBossRegistry.SPARK, MineMobs.PALE), f.x, f.y, f.z, 6, 0.2, 0.2, 0.2, 0.0);
        level.sendParticles(p(DungeonBossRegistry.DUST, 0x6B5F5C), getX(), getY() + 0.1, getZ(), 12, 0.5, 0.05, 0.5, 0.03);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_IMPACT, f.subtract(0, 0.35, 0), 1.3F, 24, 0, 0.0).facing(getYRot()));
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == CristalopeAnims.MORSURE) {
            Vec3 m = local(1.0F, 1.0, 0.25, 0.0);
            sound(MineMobs.SND_CRI_BITE.get(), 1.2F, 1.1F + random.nextFloat() * 0.1F);
            level.sendParticles(p(DungeonBossRegistry.SPARK, MineMobs.PALE), m.x, m.y, m.z, 4, 0.15, 0.1, 0.15, 0.0);
            for (LivingEntity e : cone(level, 1.9, 0.45)) {
                hit(e, 0.9);
                knock(e, position(), 0.3, 0.15);
            }
        } else if (anim == CristalopeAnims.HERISSON) {
            sound(MineMobs.SND_CRI_BURST.get(), 1.5F, 0.95F + random.nextFloat() * 0.1F);
            Vec3 c = position().add(0, 0.45, 0);
            level.sendParticles(p(DungeonBossRegistry.SHARD, MineMobs.AME), c.x, c.y, c.z, 26, 0.4, 0.3, 0.4, 0.3);
            level.sendParticles(p(DungeonBossRegistry.SHARD, MineMobs.QUARTZ), c.x, c.y, c.z, 14, 0.4, 0.3, 0.4, 0.25);
            level.sendParticles(p(DungeonBossRegistry.GLINT, MineMobs.PALE), c.x, c.y + 0.3, c.z, 10, 0.6, 0.3, 0.6, 0.02);
            float base = random.nextFloat() * Mth.TWO_PI;
            for (int i = 0; i < 8; i++) {
                float a = base + i * Mth.TWO_PI / 8;
                Vec3 v = new Vec3(Mth.cos(a) * 0.5, 0.16, Mth.sin(a) * 0.5);
                MobShot.fire(level, this, STYLE_ECLAT, c.add(v.normalize().scale(0.55)), v, 0.55, 0.035F, 28);
            }
        }
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.sendParticles(p(DungeonBossRegistry.SHARD, MineMobs.AME), at.x, at.y, at.z, 6, 0.12, 0.12, 0.12, 0.12);
        level.sendParticles(p(DungeonBossRegistry.GLINT, MineMobs.PALE), at.x, at.y, at.z, 2, 0.1, 0.1, 0.1, 0.0);
        if (random.nextInt(3) == 0)
            level.playSound(null, at.x, at.y, at.z, MineMobs.SND_CRI_BURST.get(), getSoundSource(), 0.5F, 1.4F + random.nextFloat() * 0.2F);
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (event == MobHazard.EV_STRIKE && h.style() == STYLE_COURONNE) {
            for (int i = 0; i < 12; i++) {
                float a = i * Mth.TWO_PI / 12;
                double x = h.getX() + Mth.cos(a) * 2.2, z = h.getZ() + Mth.sin(a) * 2.2;
                level.sendParticles(p(DungeonBossRegistry.SHARD, MineMobs.AME), x, h.getY() + 0.3, z, 2, 0.15, 0.2, 0.15, 0.1);
            }
            level.sendParticles(p(DungeonBossRegistry.DUST, 0x6B5F5C), h.getX(), h.getY() + 0.1, h.getZ(), 24, 1.6, 0.05, 1.6, 0.03);
            level.playSound(null, h.getX(), h.getY(), h.getZ(), MineMobs.SND_CRI_BRISTLE.get(), getSoundSource(), 1.3F, 1.0F);
        }
    }

    // ------------------------------------------------------------------------------------------ boucle

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        if (curled()) amount *= 0.5F;
        else if (attack == CristalopeAnims.CHOC) amount *= 1.3F;
        return super.hurtServer(level, source, amount);
    }

    @Override
    protected void serverTick(ServerLevel level) {
        if (morsureCooldown > 0) morsureCooldown--;
        if (rouladeCooldown > 0) rouladeCooldown--;
        if (herissonCooldown > 0) herissonCooldown--;
    }

    @Override
    protected void clientTick() {
        Level l = level();
        int a = clientAttack();
        if (a == CristalopeAnims.ROULADE) {                                              // la boule roule : eclats et poussiere
            float ms = animMillis(a);
            if (ms > 500 && ms < 2050) {
                l.addParticle(p(DungeonBossRegistry.DUST, 0x6B5F5C), getX() + (random.nextFloat() - 0.5) * 0.6, getY() + 0.05,
                        getZ() + (random.nextFloat() - 0.5) * 0.6, 0, 0.02, 0);
                if (random.nextInt(2) == 0) {
                    Vec3 b = local(1.0F, -0.3, 0.35 + random.nextFloat() * 0.3, (random.nextFloat() - 0.5) * 0.6);
                    l.addParticle(p(DungeonBossRegistry.SPARK, MineMobs.PALE), b.x, b.y, b.z, 0, 0.02, 0);
                }
            }
        } else if (a == CristalopeAnims.HERISSON) {                                      // les cristaux se chargent
            float ms = animMillis(a);
            if (ms > 400 && ms < 1000) {
                Vec3 b = position().add((random.nextFloat() - 0.5) * 0.9, 0.5 + random.nextFloat() * 0.5, (random.nextFloat() - 0.5) * 0.9);
                l.addParticle(p(DungeonBossRegistry.GLINT, MineMobs.AME), b.x, b.y, b.z, 0, 0.03, 0);
            }
        } else if (a == CristalopeAnims.CHOC && random.nextInt(3) == 0) {               // sonne : petites etoiles de quartz
            float t = tickCount * 0.5F;
            Vec3 h = local(1.0F, 0.4, 0.75, 0.0);
            l.addParticle(p(DungeonBossRegistry.GLINT, MineMobs.PALE), h.x + Mth.cos(t) * 0.3, h.y, h.z + Mth.sin(t) * 0.3, 0, 0, 0);
        } else if (random.nextInt(16) == 0) {                                            // les cristaux du dos scintillent
            Vec3 b = local(1.0F, (random.nextFloat() - 0.5) * 0.8, 0.6 + random.nextFloat() * 0.25, (random.nextFloat() - 0.5) * 0.5);
            l.addParticle(p(DungeonBossRegistry.SPARK, MineMobs.PALE), b.x, b.y, b.z, 0, 0, 0);
        }
    }

    @Override
    protected void clientDeathTick() {
        if (deathTime > 14 && random.nextInt(3) == 0)                                   // la lueur s'echappe d'entre les plaques
            level().addParticle(p(DungeonBossRegistry.GLINT, MineMobs.AME), getX() + (random.nextFloat() - 0.5) * 0.8, getY() + 0.3,
                    getZ() + (random.nextFloat() - 0.5) * 0.8, 0, 0.02, 0);
    }

    @Override
    protected void dissolve(ServerLevel level) {
        double w = getBbWidth() * 0.6;
        level.sendParticles(p(DungeonBossRegistry.SHARD, MineMobs.QUARTZ), getX(), getY() + 0.3, getZ(), 26, w, 0.2, w, 0.14);
        level.sendParticles(p(DungeonBossRegistry.SHARD, MineMobs.AME), getX(), getY() + 0.3, getZ(), 18, w, 0.2, w, 0.16);
        level.sendParticles(p(DungeonBossRegistry.GLINT, MineMobs.PALE), getX(), getY() + 0.4, getZ(), 10, w, 0.3, w, 0.01);
        level.sendParticles(p(DungeonBossRegistry.DUST, 0x6B5F5C), getX(), getY() + 0.1, getZ(), 14, w, 0.1, w, 0.02);
        level.playSound(null, getX(), getY(), getZ(), MineMobs.SND_CRI_BURST.get(), getSoundSource(), 1.0F, 0.8F);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return MineMobs.SND_CRI_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return MineMobs.SND_CRI_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return MineMobs.SND_CRI_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(MineMobs.SND_CRI_STEP.get(), 0.45F, 0.95F + random.nextFloat() * 0.2F);
    }

    @Override
    protected double preferredRange() {
        return 1.6;
    }

    @Override
    protected double chaseSpeed() {
        return 1.2;
    }
}
