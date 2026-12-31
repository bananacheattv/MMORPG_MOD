package com.mmorpg.entity.donjonmob.tempetes;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.FlyingDungeonMob;
import com.mmorpg.entity.donjonmob.MobHazard;
import com.mmorpg.entity.donjonmob.MobShot;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.damagesource.DamageSource;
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

/** Golem paratonnerre : poings de marbre, couronne de foudres annoncees, decharge en onde. */
public class TonnerrolitheEntity extends TempetesMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_POING = 970, STYLE_CIBLE = 971, STYLE_ARC = 972, STYLE_DECHARGE = 973, STYLE_ECLAT = 974, STYLE_FIN = 975;

    public TonnerrolitheEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "tonnerrolithe", TonnerrolitheAnims.LENGTH_TICKS, TonnerrolitheAnims.STRIKE_TICKS);
        this.xpReward = 60;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[TonnerrolitheAnims.DECHARGE] == 0 && d < 7.0) return TonnerrolitheAnims.DECHARGE;
        if (cooldown[TonnerrolitheAnims.PARATONNERRE] == 0 && d < 12.0) return TonnerrolitheAnims.PARATONNERRE;
        if (cooldown[TonnerrolitheAnims.POING] == 0 && d < 4.2) return TonnerrolitheAnims.POING;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == TonnerrolitheAnims.POING ? 40 : anim == TonnerrolitheAnims.PARATONNERRE ? 160 : 220;
        play("voix", 1.4F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == TonnerrolitheAnims.POING) {
            play("poing", 2.0F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_POING, TempetesMobs.ground(level, local(1.0F, 2.4, 0.0, 0.0)), 2.8F, 26, 0, 0.0));
            for (LivingEntity e : cone(level, 4.4, 0.45)) {
                hit(e, 1.6);
                knock(e, position(), 1.0, 0.45);
            }
        } else if (anim == TonnerrolitheAnims.PARATONNERRE) {
            play("paratonnerre", 2.4F);
            float turn = random.nextFloat() * 6.28F;
            for (int i = 0; i < 5; i++) {
                double a = turn + i * Math.PI * 2 / 5;
                Vec3 c = TempetesMobs.ground(level, position().add(Math.cos(a) * 4.5, 0, Math.sin(a) * 4.5));
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_CIBLE, c, 1.7F, 28, 18, 1.3).effects(0.4, 0));
            }
            if (target != null) level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_CIBLE, TempetesMobs.ground(level, target.position()), 1.7F, 28, 18, 1.3).effects(0.4, 0));
        } else {
            play("decharge", 2.4F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_DECHARGE, TempetesMobs.ground(level, position()), 8.0F, 32, 22, 1.2).effects(0.6, 30));
        }
    }

    private int lastBolt = -10;

    @Override
    public void hazardEvent(ServerLevel level, MobHazard hazard, int event, int index) {
        if (hazard.style() != STYLE_CIBLE || event != MobHazard.EV_STRIKE) return;
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ARC, hazard.position(), 1.7F, 14, 0, 0.0));
        if (tickCount - lastBolt > 2) {
            lastBolt = tickCount;
            play("eclat", 2.0F);
        }
    }

    @Override
    protected double preferredRange() {
        return 3.2;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 2.8F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, TempetesMobs.MARBRE), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 1.1F, 16, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, TempetesMobs.snd("tonnerrolithe.eclat"), getSoundSource(), 1.2F, 0.95F + random.nextFloat() * 0.2F);
    }
}
