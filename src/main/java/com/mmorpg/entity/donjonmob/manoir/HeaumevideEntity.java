package com.mmorpg.entity.donjonmob.manoir;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.MobHazard;
import com.mmorpg.entity.donjonmob.MobShot;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.HashSet;
import java.util.Set;
import java.util.UUID;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Heaumevide : armure vide, brute.
 * <ul>
 *   <li>Taille (frappe 0,75 s) : grand arc a deux mains.</li>
 *   <li>Pieu (frappe 0,9 s) : plante l'epee, des lames spectrales jaillissent en ligne.</li>
 *   <li>Heaume (frappe 0,65 s) : jette son heaume, qui mord puis revient.</li>
 * </ul>
 */
public class HeaumevideEntity extends ManoirMob {
    public static final float RENDER_SCALE = 0.95F;
    public static final int STYLE_ARC = 540, STYLE_LAMES = 541, STYLE_HEAUME = 542, STYLE_MORSURE = 543, STYLE_FIN = 544;

    public HeaumevideEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "heaumevide", HeaumevideAnims.LENGTH_TICKS, HeaumevideAnims.STRIKE_TICKS);
        this.xpReward = 34;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[HeaumevideAnims.HEAUME] == 0 && d > 4.0 && d < 13.0) return HeaumevideAnims.HEAUME;
        if (cooldown[HeaumevideAnims.PIEU] == 0 && d < 8.0) return HeaumevideAnims.PIEU;
        if (cooldown[HeaumevideAnims.TAILLE] == 0 && d < 3.6) return HeaumevideAnims.TAILLE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == HeaumevideAnims.TAILLE ? 40 : anim == HeaumevideAnims.PIEU ? 150 : 140;
        play(anim == HeaumevideAnims.HEAUME ? "echo" : "leve", 1.4F);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 9.0F : 1.0F;
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == HeaumevideAnims.TAILLE) {
            play("taille", 1.7F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ARC, local(1.0F, 0.0, 1.3, 0.0), 3.4F, 12, 0, 0.0).facing(getYRot()));
            for (LivingEntity e : cone(level, 3.4, 0.0)) {
                hit(e, 1.2);
                knock(e, position(), 1.0, 0.35);
            }
        } else if (anim == HeaumevideAnims.PIEU) {
            play("plante", 1.6F);
            Vec3 from = ManoirMobs.ground(level, local(1.0F, 0.6, 0.0, 0.0));
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.LINE, STYLE_LAMES, from, 9.0F, 44, 3, 1.1).facing(getYRot()).effects(0.5, 0));
        } else {
            play("jette", 1.6F);
            Vec3 from = local(1.0F, 0.6, 2.2, -0.4);
            Vec3 aim = target != null ? target.position().add(0, target.getBbHeight() * 0.6, 0) : from.add(forward(1.0F).scale(8));
            MobShot.fire(level, this, STYLE_HEAUME, from, aim.subtract(from).normalize().scale(0.75), 0.9, 0.0F, 18).homing(target, 0.05F);
        }
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_MORSURE, at, 0.8F, 12, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, ManoirMobs.snd("heaumevide.morsure"), getSoundSource(), 1.4F, 0.95F + random.nextFloat() * 0.1F);
        // le heaume revient : second vol, inoffensif, jusqu'au gorgerin
        if (shot.damageMult() > 0 && isAlive()) {
            Vec3 back = position().add(0, 2.4, 0).subtract(at);
            int ticks = Math.max(3, (int) (back.length() / 0.75));
            MobShot.fire(level, this, STYLE_HEAUME, at.add(back.normalize().scale(0.6)), back.scale(1.0 / ticks), 0.0, 0.0F, ticks - 1);
        }
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (event != MobHazard.EV_STRIKE || h.style() != STYLE_LAMES) return;
        Vec3 at = h.linePoint(index);
        level.sendParticles(p(DungeonBossRegistry.SPARK, ManoirMobs.SPECTRE), at.x, at.y + 0.2, at.z, 6, 0.2, 0.05, 0.2, 0.12);
        if (index % 2 == 0) level.playSound(null, at.x, at.y, at.z, ManoirMobs.snd("heaumevide.lames"), getSoundSource(), 1.2F, 0.9F + index * 0.04F);
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 1.6F, 50, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, ManoirMobs.ACIER), getX(), getY() + 1.0, getZ(), 24, 0.5, 0.8, 0.5, 0.1);
    }

    @Override
    protected double preferredRange() {
        return 2.8;
    }
}
