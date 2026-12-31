package com.mmorpg.entity.donjonmob.jade;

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

/** Carpe-dragon, distance : jet d'eau (flaque ralentissante), coup de queue circulaire, geysers en ligne. */
public class CarpelongEntity extends JadeMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_JET = 570, STYLE_FLAQUE = 571, STYLE_QUEUE = 572, STYLE_GEYSERS = 573, STYLE_FIN = 574;

    public CarpelongEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "carpelong", CarpelongAnims.LENGTH_TICKS, CarpelongAnims.STRIKE_TICKS);
        this.xpReward = 30;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[CarpelongAnims.QUEUE] == 0 && d < 3.2) return CarpelongAnims.QUEUE;
        if (cooldown[CarpelongAnims.TORRENT] == 0 && d < 10.0) return CarpelongAnims.TORRENT;
        if (cooldown[CarpelongAnims.JET] == 0 && d < 13.0) return CarpelongAnims.JET;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == CarpelongAnims.QUEUE ? 80 : anim == CarpelongAnims.TORRENT ? 160 : 70;
        play("bulle", 1.3F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == CarpelongAnims.JET) {
            play("jet", 1.6F);
            Vec3 from = local(1.0F, 1.1, 1.0, 0.0);
            Vec3 aim = target != null ? target.position().add(0, 0.4, 0) : from.add(forward(1.0F).scale(8));
            int ticks = Math.max(8, (int) (from.distanceTo(aim) / 0.6));
            MobShot.fire(level, this, STYLE_JET, from, MobShot.lob(from, aim, 0.04F, ticks), 0.9, 0.04F, ticks + 20);
        } else if (anim == CarpelongAnims.QUEUE) {
            play("queue", 1.6F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_QUEUE, position(), 3.0F, 14, 0, 0.0));
            for (LivingEntity e : around(level, position(), 3.0, 2.2)) {
                hit(e, 1.0);
                knock(e, position(), 1.1, 0.35);
            }
        } else {
            play("torrent", 1.6F);
            Vec3 from = JadeMobs.ground(level, local(1.0F, 1.2, 0.0, 0.0));
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.LINE, STYLE_GEYSERS, from, 10.0F, 48, 6, 1.1).facing(getYRot()).effects(0.8, 0));
        }
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.POOL, STYLE_FLAQUE, JadeMobs.ground(level, at), 2.2F, 80, 10, 0.15).effects(0.0, 30));
        level.playSound(null, at.x, at.y, at.z, JadeMobs.snd("carpelong.eclabousse"), getSoundSource(), 1.4F, 0.95F + random.nextFloat() * 0.1F);
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (event != MobHazard.EV_STRIKE || h.style() != STYLE_GEYSERS) return;
        Vec3 at = h.linePoint(index);
        level.sendParticles(net.minecraft.core.particles.ParticleTypes.SPLASH, at.x, at.y + 0.3, at.z, 24, 0.3, 0.6, 0.3, 0.2);
        if (index % 2 == 0) level.playSound(null, at.x, at.y, at.z, JadeMobs.snd("carpelong.geyser"), getSoundSource(), 1.3F, 0.9F + index * 0.03F);
    }

    @Override
    protected double preferredRange() {
        return 7.0;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 1.6F, 46, 0, 0.0));
        level.sendParticles(net.minecraft.core.particles.ParticleTypes.SPLASH, getX(), getY() + 0.4, getZ(), 50, 0.7, 0.3, 0.7, 0.2);
    }
}
