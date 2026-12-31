package com.mmorpg.entity.donjonmob.horloge;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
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

/** Horloge a balancier : fauchage, lame qui fend le sol, douze coups de minuit. */
public class PendulierEntity extends HorlogeMob {
    public static final float RENDER_SCALE = 1.1F;
    public static final int STYLE_BALANCE = 910, STYLE_LAME = 911, STYLE_PIC = 912, STYLE_ONDE = 913, STYLE_ECLAT = 914, STYLE_FIN = 915;

    public PendulierEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "pendulier", PendulierAnims.LENGTH_TICKS, PendulierAnims.STRIKE_TICKS);
        this.xpReward = 54;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[PendulierAnims.MINUIT] == 0 && d < 7.0) return PendulierAnims.MINUIT;
        if (cooldown[PendulierAnims.PENDULE] == 0 && d > 3.0 && d < 10.0) return PendulierAnims.PENDULE;
        if (cooldown[PendulierAnims.BALANCE] == 0 && d < 4.0) return PendulierAnims.BALANCE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == PendulierAnims.BALANCE ? 34 : anim == PendulierAnims.PENDULE ? 110 : 180;
        play("voix", 1.4F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == PendulierAnims.BALANCE) {
            play("balance", 1.8F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_BALANCE, position().add(0, 1.2, 0), 3.8F, 16, 0, 0.0).facing(getYRot()));
            for (LivingEntity e : cone(level, 4.2, 0.0)) {
                hit(e, 1.3);
                knock(e, position(), 0.9, 0.25);
            }
        } else if (anim == PendulierAnims.PENDULE) {
            play("pendule", 1.8F);
            Vec3 at = HorlogeMobs.ground(level, local(1.0F, 1.5, 0.0, 0.0));
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.LINE, STYLE_LAME, at, 10.0F, 32, 3, 1.3).effects(0.5, 0).facing(getYRot()));
        } else {
            play("minuit", 2.4F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_ONDE, HorlogeMobs.ground(level, position()), 8.0F, 30, 22, 1.1).effects(0.6, 30));
        }
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard hazard, int event, int index) {
        if (hazard.style() == STYLE_LAME && event == MobHazard.EV_STRIKE)
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_PIC, hazard.linePoint(index), 0.9F, 22, 0, 0.0));
    }

    @Override
    protected double preferredRange() {
        return 3.2;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 2.4F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, HorlogeMobs.BOIS), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 1.1F, 16, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, HorlogeMobs.snd("pendulier.eclat"), getSoundSource(), 1.2F, 0.95F + random.nextFloat() * 0.2F);
    }
}
