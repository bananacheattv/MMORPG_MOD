package com.mmorpg.entity.donjonmob.silence;

import com.mmorpg.entity.donjon.DungeonBossRegistry;

import com.mmorpg.entity.donjonmob.MobHazard;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/** Brute de sculk aveugle : frappe des deux bras, echo sonique en ligne, secousse au sol. */
public class EcouteurEntity extends SilenceMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_FRAPPE = 1000, STYLE_ECHO = 1001, STYLE_SECOUSSE = 1002, STYLE_ECLAT = 1003, STYLE_FIN = 1004;

    public EcouteurEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "ecouteur", EcouteurAnims.LENGTH_TICKS, EcouteurAnims.STRIKE_TICKS);
        this.xpReward = 64;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[EcouteurAnims.SECOUSSE] == 0 && d < 7.0) return EcouteurAnims.SECOUSSE;
        if (cooldown[EcouteurAnims.ECHO] == 0 && d > 3.0 && d < 13.0) return EcouteurAnims.ECHO;
        if (cooldown[EcouteurAnims.FRAPPE] == 0 && d < 4.2) return EcouteurAnims.FRAPPE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == EcouteurAnims.FRAPPE ? 40 : anim == EcouteurAnims.ECHO ? 110 : 220;
        play("voix", 1.4F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == EcouteurAnims.FRAPPE) {
            play("frappe", 2.0F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FRAPPE, SilenceMobs.ground(level, local(1.0F, 2.4, 0.0, 0.0)), 2.8F, 26, 0, 0.0));
            for (LivingEntity e : cone(level, 4.4, 0.45)) {
                hit(e, 1.6);
                knock(e, position(), 1.0, 0.45);
            }
        } else if (anim == EcouteurAnims.ECHO) {
            play("echo", 2.4F);
            float yaw = getYRot();
            for (int i = -1; i <= 1; i++)
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.LINE, STYLE_ECHO, SilenceMobs.ground(level, position()), 12.0F, 30, 6, 1.1)
                        .effects(0.35, 20).facing(yaw + i * 24.0F));
        } else {
            play("secousse", 2.4F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_SECOUSSE, SilenceMobs.ground(level, position()), 8.0F, 32, 22, 1.2).effects(0.6, 30));
        }
    }

    private int lastHit = -10;

    @Override
    public void hazardEvent(ServerLevel level, MobHazard hazard, int event, int index) {
        if (hazard.style() != STYLE_ECHO || event != MobHazard.EV_STRIKE || index % 3 != 0 || tickCount - lastHit < 2) return;
        lastHit = tickCount;
        Vec3 at = hazard.linePoint(index);
        level.playSound(null, at.x, at.y, at.z, SilenceMobs.snd("ecouteur.eclat"), getSoundSource(), 1.2F, 0.9F + 0.03F * index);
    }

    @Override
    protected double preferredRange() {
        return 3.2;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 2.8F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, SilenceMobs.AME), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }
}
