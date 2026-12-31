package com.mmorpg.entity.donjonmob.forteresse;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.DungeonMob;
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

/** Cendrier, distance : souffle de cendres en cone, pluie de braises annoncee, anneau de feu autour de lui. */
public class CendrierEntity extends ForteresseMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_SOUFFLE = 680, STYLE_BRAISE = 681, STYLE_ANNEAU = 682, STYLE_FIN = 683;

    public CendrierEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "cendrier", CendrierAnims.LENGTH_TICKS, CendrierAnims.STRIKE_TICKS);
        this.xpReward = 28;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[CendrierAnims.EMBRASEMENT] == 0 && d < 6.0) return CendrierAnims.EMBRASEMENT;
        if (cooldown[CendrierAnims.CENDRES] == 0 && d < 5.5) return CendrierAnims.CENDRES;
        if (cooldown[CendrierAnims.PLUIE] == 0 && d < 16.0) return CendrierAnims.PLUIE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == CendrierAnims.CENDRES ? 90 : anim == CendrierAnims.PLUIE ? 100 : 220;
        play("incante", 1.4F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == CendrierAnims.CENDRES) {
            play("souffle", 1.8F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_SOUFFLE, local(1.0F, 0.9, 1.3, -0.2), 5.5F, 26, 0, 0.0).facing(getYRot()));
            for (LivingEntity e : cone(level, 5.5, 0.7)) {
                hit(e, 0.9);
                e.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 40), this);
                e.igniteForSeconds(2.0F);
            }
        } else if (anim == CendrierAnims.PLUIE) {
            play("pluie", 1.8F);
            Vec3 c = target != null ? target.position() : position().add(forward(1.0F).scale(7));
            for (int k = 0; k < 4; k++) {
                Vec3 at = k == 0 ? c : c.add(Math.cos(k * 2.1) * 2.6, 0, Math.sin(k * 2.1) * 2.6);
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_BRAISE, ForteresseMobs.ground(level, at), 1.5F, 16 + k * 5 + 16, 16 + k * 5, 0.8).effects(0.25, 0));
            }
        } else {
            play("embrase", 2.0F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_ANNEAU, ForteresseMobs.ground(level, position()), 7.0F, 30, 20, 0.9).effects(0.35, 30));
        }
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard hazard, int event, int index) {
        if (event == MobHazard.EV_STRIKE && hazard.style() == STYLE_BRAISE)
            level.playSound(null, hazard.getX(), hazard.getY(), hazard.getZ(), ForteresseMobs.snd("cendrier.eclat"), getSoundSource(), 1.2F, 1.0F);
    }

    @Override
    protected double minRange() {
        return 3.0;
    }

    @Override
    protected double preferredRange() {
        return 8.0;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 1.8F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, ForteresseMobs.CENDRE), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }
}
