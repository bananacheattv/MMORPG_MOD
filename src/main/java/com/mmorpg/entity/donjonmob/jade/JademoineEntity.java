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

/** Moine de jade, lanceur et soutien : paume (repousse), chapelet (perles en couronne), sceaux de jade (soigne les siens). */
public class JademoineEntity extends JadeMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_PAUME = 580, STYLE_PERLE = 581, STYLE_ECLAT = 582, STYLE_SCEAU = 583, STYLE_SOIN = 584, STYLE_FIN = 585;

    public JademoineEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "jademoine", JademoineAnims.LENGTH_TICKS, JademoineAnims.STRIKE_TICKS);
        this.xpReward = 32;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[JademoineAnims.SCEAUX] == 0 && d < 14.0) return JademoineAnims.SCEAUX;
        if (cooldown[JademoineAnims.PAUME] == 0 && d < 3.6) return JademoineAnims.PAUME;
        if (cooldown[JademoineAnims.CHAPELET] == 0 && d < 10.0) return JademoineAnims.CHAPELET;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == JademoineAnims.PAUME ? 50 : anim == JademoineAnims.CHAPELET ? 100 : 200;
        play("mantra", 1.3F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == JademoineAnims.PAUME) {
            play("paume", 1.6F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_PAUME, local(1.0F, 0.6, 1.2, 0.0), 4.0F, 12, 0, 0.0).facing(getYRot()));
            for (LivingEntity e : cone(level, 4.0, 0.5)) {
                hit(e, 1.0);
                knock(e, position(), 1.4, 0.35);
            }
        } else if (anim == JademoineAnims.CHAPELET) {
            play("chapelet", 1.6F);
            for (int i = 0; i < 8; i++) {
                Vec3 dir = forward(1.0F).yRot(i * (float) (Math.PI / 4));
                MobShot.fire(level, this, STYLE_PERLE, position().add(dir.x, 1.1, dir.z), dir.scale(0.45), 0.6, 0.0F, 28);
            }
        } else {
            play("gong", 2.0F);
            if (target != null) {
                Vec3 at = JadeMobs.ground(level, target.position());
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_SCEAU, at, 2.4F, 40, 22, 1.2));
                for (int i = 0; i < 2; i++) {
                    Vec3 near = JadeMobs.ground(level, at.add((random.nextFloat() - 0.5) * 7, 0, (random.nextFloat() - 0.5) * 7));
                    level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_SCEAU, near, 2.0F, 46, 28 + i * 6, 0.9));
                }
            }
            for (Monster ally : level.getEntitiesOfClass(Monster.class, getBoundingBox().inflate(9.0),
                    m -> m.isAlive() && m instanceof com.mmorpg.entity.donjonmob.DungeonMob)) {
                ally.heal(ally.getMaxHealth() * 0.08F);
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_SOIN, ally.position(), 1.0F, 24, 0, 0.0));
            }
        }
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 0.6F, 10, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, JadeMobs.snd("jademoine.perle"), getSoundSource(), 1.0F, 0.95F + random.nextFloat() * 0.1F);
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (event != MobHazard.EV_STRIKE || h.style() != STYLE_SCEAU) return;
        level.playSound(null, h.getX(), h.getY(), h.getZ(), JadeMobs.snd("jademoine.sceau"), getSoundSource(), 1.6F, 0.95F + random.nextFloat() * 0.1F);
        level.sendParticles(p(DungeonBossRegistry.SHARD, JadeMobs.JADE), h.getX(), h.getY() + 0.3, h.getZ(), 14, 0.6, 0.1, 0.6, 0.15);
    }

    @Override
    protected double preferredRange() {
        return 5.0;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 1.6F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, JadeMobs.JADE), getX(), getY() + 1.0, getZ(), 20, 0.4, 0.7, 0.4, 0.08);
    }
}
