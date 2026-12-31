package com.mmorpg.entity.donjonmob.citadelle;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.MobHazard;
import com.mmorpg.entity.donjonmob.MobShot;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/** Golem de purpur : marteau du poing, piliers qui filent en ligne, rempart (onde). */
public class PurpurgardeEntity extends CitadelleMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_POING = 1100, STYLE_PILIERS = 1101, STYLE_REMPART = 1102, STYLE_ECLAT = 1103, STYLE_FIN = 1104;

    public PurpurgardeEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "purpurgarde", PurpurgardeAnims.LENGTH_TICKS, PurpurgardeAnims.STRIKE_TICKS);
        this.xpReward = 70;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[PurpurgardeAnims.REMPART] == 0 && d < 7.0) return PurpurgardeAnims.REMPART;
        if (cooldown[PurpurgardeAnims.PILIERS] == 0 && d > 3.0 && d < 13.0) return PurpurgardeAnims.PILIERS;
        if (cooldown[PurpurgardeAnims.POING] == 0 && d < 4.4) return PurpurgardeAnims.POING;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == PurpurgardeAnims.POING ? 40 : anim == PurpurgardeAnims.PILIERS ? 110 : 220;
        play("voix", 1.4F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == PurpurgardeAnims.POING) {
            play("poing", 2.0F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_POING, CitadelleMobs.ground(level, local(1.0F, 2.4, 0.0, 0.6)), 3.0F, 26, 0, 0.0));
            for (LivingEntity e : cone(level, 4.6, 0.45)) {
                hit(e, 1.6);
                knock(e, position(), 1.0, 0.45);
            }
        } else if (anim == PurpurgardeAnims.PILIERS) {
            play("piliers", 2.4F);
            float yaw = getYRot();
            for (int i = -1; i <= 1; i++)
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.LINE, STYLE_PILIERS, CitadelleMobs.ground(level, position()), 12.0F, 40, 6, 1.1)
                        .effects(0.45, 0).facing(yaw + i * 24.0F));
        } else {
            play("rempart", 2.4F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_REMPART, CitadelleMobs.ground(level, position()), 8.0F, 32, 22, 1.2).effects(0.6, 30));
        }
    }

    private int lastHit = -10;

    @Override
    public void hazardEvent(ServerLevel level, MobHazard hazard, int event, int index) {
        if (hazard.style() != STYLE_PILIERS || event != MobHazard.EV_STRIKE || index % 3 != 0 || tickCount - lastHit < 2) return;
        lastHit = tickCount;
        Vec3 at = hazard.linePoint(index);
        level.playSound(null, at.x, at.y, at.z, CitadelleMobs.snd("purpurgarde.eclat"), getSoundSource(), 1.2F, 0.9F + 0.03F * index);
    }

    @Override
    protected double preferredRange() {
        return 3.2;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 2.6F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, CitadelleMobs.PURPUR), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }
}
