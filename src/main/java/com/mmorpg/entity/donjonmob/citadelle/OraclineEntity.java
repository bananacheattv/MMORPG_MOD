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

/** Oracle : astres chercheurs, presage (colonnes annoncees), regard (rayon en ligne). */
public class OraclineEntity extends CitadelleMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_ORBE = 1130, STYLE_ECLAT = 1131, STYLE_CIBLE = 1132, STYLE_COLONNE = 1133, STYLE_REGARD = 1134, STYLE_FIN = 1135;

    public OraclineEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "oracline", OraclineAnims.LENGTH_TICKS, OraclineAnims.STRIKE_TICKS);
        this.xpReward = 68;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[OraclineAnims.PRESAGE] == 0 && d < 13.0) return OraclineAnims.PRESAGE;
        if (cooldown[OraclineAnims.REGARD] == 0 && d < 12.0) return OraclineAnims.REGARD;
        if (cooldown[OraclineAnims.ORBES] == 0 && d < 16.0) return OraclineAnims.ORBES;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == OraclineAnims.ORBES ? 60 : anim == OraclineAnims.REGARD ? 120 : 210;
        play("voix", 1.4F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == OraclineAnims.ORBES) {
            play("orbes", 1.8F);
            Vec3 from = local(1.0F, 0.9, 1.7, 0.0);
            Vec3 aim = target != null ? target.position().add(0, target.getBbHeight() * 0.55, 0).subtract(from).normalize() : forward(1.0F);
            for (int i = -1; i <= 1; i++) {
                MobShot s = MobShot.fire(level, this, STYLE_ORBE, from, aim.yRot(i * 0.55F).scale(0.45), 0.55, 0.0F, 60);
                if (target != null) s.homing(target, 0.055F);
            }
        } else if (anim == OraclineAnims.REGARD) {
            play("regard", 2.4F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.LINE, STYLE_REGARD, CitadelleMobs.ground(level, position()), 13.0F, 34, 8, 1.3)
                    .effects(0.3, 30).facing(getYRot()));
        } else {
            play("presage", 2.4F);
            float turn = random.nextFloat() * 6.28F;
            for (int i = 0; i < 6; i++) {
                double a = turn + i * Math.PI / 3;
                Vec3 c = CitadelleMobs.ground(level, position().add(Math.cos(a) * 4.5, 0, Math.sin(a) * 4.5));
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_CIBLE, c, 1.6F, 26 + i * 2, 16 + i * 2, 1.2).effects(0.45, 20));
            }
            if (target != null)
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_CIBLE, CitadelleMobs.ground(level, target.position()), 1.6F, 30, 20, 1.2).effects(0.45, 20));
        }
    }

    private int lastColumn = -10;

    @Override
    public void hazardEvent(ServerLevel level, MobHazard hazard, int event, int index) {
        if (hazard.style() != STYLE_CIBLE || event != MobHazard.EV_STRIKE) return;
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_COLONNE, hazard.position(), 1.6F, 18, 0, 0.0));
        if (tickCount - lastColumn > 2) {
            lastColumn = tickCount;
            level.playSound(null, hazard.getX(), hazard.getY(), hazard.getZ(), CitadelleMobs.snd("oracline.eclat"), getSoundSource(), 1.6F, 0.85F + random.nextFloat() * 0.25F);
        }
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 1.1F, 16, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, CitadelleMobs.snd("oracline.eclat"), getSoundSource(), 1.2F, 0.95F + random.nextFloat() * 0.2F);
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
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 2.6F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, CitadelleMobs.LUEUR), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }
}
