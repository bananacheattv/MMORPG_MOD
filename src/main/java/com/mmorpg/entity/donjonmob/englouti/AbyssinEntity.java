package com.mmorpg.entity.donjonmob.englouti;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.MobHazard;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/** Abyssin, brute : gueule qui broie, lanterne qui eblouit qui la regarde, aspiration puis torrent recrache. */
public class AbyssinEntity extends EngloutiMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_GUEULE = 740, STYLE_ECLAIR = 741, STYLE_ASPIRE = 742, STYLE_JET = 743, STYLE_FIN = 744;

    public AbyssinEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "abyssin", AbyssinAnims.LENGTH_TICKS, AbyssinAnims.STRIKE_TICKS);
        this.xpReward = 48;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[AbyssinAnims.ASPIRATION] == 0 && d > 3.5 && d < 11.0) return AbyssinAnims.ASPIRATION;
        if (cooldown[AbyssinAnims.LEURRE] == 0 && d < 9.0) return AbyssinAnims.LEURRE;
        if (cooldown[AbyssinAnims.GUEULE] == 0 && d < 4.2) return AbyssinAnims.GUEULE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == AbyssinAnims.GUEULE ? 44 : anim == AbyssinAnims.LEURRE ? 220 : 180;
        play("gronde", 1.6F);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 10.0F : 1.0F;
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == AbyssinAnims.GUEULE) {
            play("gueule", 2.0F);
            Vec3 at = EngloutiMobs.ground(level, local(1.0F, 2.4, 0.0, 0.0));
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_GUEULE, at, 2.6F, 28, 0, 0.0));
            for (LivingEntity e : cone(level, 4.4, 0.55)) {
                hit(e, 1.5);
                knock(e, position(), 0.7, 0.45);
            }
        } else if (anim == AbyssinAnims.LEURRE) {
            play("leurre", 2.0F);
            Vec3 lamp = local(1.0F, 2.2, 3.0, 0.0);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAIR, lamp, 3.4F, 18, 0, 0.0));
            for (LivingEntity e : around(level, position(), 9.0, 6.0)) {
                if (!e.hasLineOfSight(this) || e.getViewVector(1.0F).dot(lamp.subtract(e.getEyePosition()).normalize()) < 0.35) continue;
                hit(e, 0.5);
                e.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 55, 0), this);
                e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 30, 0), this);
            }
        } else {
            play("aspire", 2.0F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ASPIRE, local(1.0F, 1.8, 1.4, 0.0), 8.0F, 24, 0, 0.0).facing(getYRot()));
        }
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        int s = strikeTick(anim);
        if (anim != AbyssinAnims.ASPIRATION) return;
        if (tick > s && tick < s + 24 && tick % 2 == 0) {
            for (LivingEntity e : cone(level, 9.0, 0.8)) {
                Vec3 pull = position().subtract(e.position()).multiply(1, 0, 1);
                if (pull.length() < 2.5 || !com.mmorpg.combat.CrowdControl.allow(e)) continue;
                e.setDeltaMovement(e.getDeltaMovement().scale(0.5).add(pull.normalize().scale(0.18)));
                e.needsSync = true;
            }
        }
        if (tick == s + 27) {
            play("recrache", 2.0F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_JET, local(1.0F, 2.0, 1.3, 0.0), 6.0F, 26, 0, 0.0).facing(getYRot()));
            for (LivingEntity e : cone(level, 6.5, 0.7)) {
                hit(e, 1.3);
                knock(e, position(), 1.3, 0.4);
            }
        }
    }

    @Override
    protected double preferredRange() {
        return 3.2;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 2.8F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, EngloutiMobs.CYAN), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }
}
