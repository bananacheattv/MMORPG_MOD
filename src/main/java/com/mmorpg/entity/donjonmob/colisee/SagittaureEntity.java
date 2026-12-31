package com.mmorpg.entity.donjonmob.colisee;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.DungeonMob;
import com.mmorpg.entity.donjonmob.MobHazard;
import com.mmorpg.entity.donjonmob.MobShot;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/** Sagittaure, tireur : fleche precise, pluie de fleches sur des zones annoncees, ruade au contact. */
public class SagittaureEntity extends ColiseeMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_FLECHE = 830, STYLE_ECLAT = 831, STYLE_PLUIE = 832, STYLE_TIR = 833, STYLE_RUADE = 834, STYLE_FIN = 835;

    public SagittaureEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "sagittaure", SagittaureAnims.LENGTH_TICKS, SagittaureAnims.STRIKE_TICKS);
        this.xpReward = 42;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[SagittaureAnims.RUADE] == 0 && d < 3.6) return SagittaureAnims.RUADE;
        if (cooldown[SagittaureAnims.PLUIE] == 0 && d < 15.0) return SagittaureAnims.PLUIE;
        if (cooldown[SagittaureAnims.FLECHE] == 0 && d < 18.0) return SagittaureAnims.FLECHE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == SagittaureAnims.FLECHE ? 45 : anim == SagittaureAnims.PLUIE ? 200 : 90;
        play("voix", 1.3F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == SagittaureAnims.FLECHE) {
            play("fleche", 1.6F);
            Vec3 from = local(1.0F, 1.2, 2.2, -0.3);
            Vec3 aim = target != null ? target.position().add(0, target.getBbHeight() * 0.55, 0).subtract(from).normalize() : forward(1.0F);
            MobShot.fire(level, this, STYLE_FLECHE, from, aim.scale(1.1), 1.2, 0.0F, 30);
        } else if (anim == SagittaureAnims.PLUIE) {
            play("pluie", 1.8F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_TIR, local(1.0F, 0.6, 3.2, 0.0), 1.2F, 14, 0, 0.0));
            Vec3 c = target != null ? target.position() : position().add(forward(1.0F).scale(7));
            for (int i = 0; i < 5; i++) {
                Vec3 off = i == 0 ? Vec3.ZERO : new Vec3(2.8, 0, 0).yRot(i * 1.5708F + random.nextFloat());
                int delay = 18 + i * 4;
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_PLUIE, ColiseeMobs.ground(level, c.add(off)), 1.7F, delay + 16, delay, 0.8).effects(0.2, 0));
            }
        } else {
            play("ruade", 1.7F);
            Vec3 at = ColiseeMobs.ground(level, local(1.0F, 1.8, 0.0, 0.0));
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_RUADE, at, 2.4F, 24, 0, 0.0));
            for (LivingEntity e : cone(level, 3.8, 0.3)) {
                hit(e, 1.2);
                knock(e, position(), 1.6, 0.5);
            }
        }
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard hazard, int event, int index) {
        if (event == MobHazard.EV_STRIKE && hazard.style() == STYLE_PLUIE)
            level.playSound(null, hazard.getX(), hazard.getY(), hazard.getZ(), ColiseeMobs.snd("sagittaure.eclat"), getSoundSource(), 1.4F, 0.9F + random.nextFloat() * 0.2F);
    }

    @Override
    protected double preferredRange() {
        return 10.0;
    }

    @Override
    protected double minRange() {
        return 5.0;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 2.4F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, ColiseeMobs.OR), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 1.1F, 16, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, ColiseeMobs.snd("sagittaure.eclat"), getSoundSource(), 1.2F, 0.95F + random.nextFloat() * 0.2F);
    }
}
