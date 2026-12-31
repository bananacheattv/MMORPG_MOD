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

/** Lion gardien de jade, brute : morsure (cone), rugissement (onde a sauter), bond ecrasant. */
public class LionjadeEntity extends JadeMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_CROCS = 550, STYLE_RUGIT = 551, STYLE_CHOC = 552, STYLE_FIN = 553;

    public LionjadeEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "lionjade", LionjadeAnims.LENGTH_TICKS, LionjadeAnims.STRIKE_TICKS);
        this.xpReward = 34;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[LionjadeAnims.BOND] == 0 && d > 4.0 && d < 11.0) return LionjadeAnims.BOND;
        if (cooldown[LionjadeAnims.RUGISSEMENT] == 0 && d < 5.5) return LionjadeAnims.RUGISSEMENT;
        if (cooldown[LionjadeAnims.MORSURE] == 0 && d < 3.4) return LionjadeAnims.MORSURE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == LionjadeAnims.MORSURE ? 36 : anim == LionjadeAnims.RUGISSEMENT ? 170 : 130;
        play("gronde", 1.3F);
    }

    private Vec3 leap = Vec3.ZERO;

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 14.0F : 1.0F;
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == LionjadeAnims.MORSURE) {
            play("morsure", 1.6F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_CROCS, local(1.0F, 1.6, 1.2, 0.0), 1.3F, 10, 0, 0.0));
            for (LivingEntity e : cone(level, 3.2, 0.35)) {
                hit(e, 1.1);
                knock(e, position(), 0.6, 0.25);
            }
        } else if (anim == LionjadeAnims.RUGISSEMENT) {
            play("rugit", 2.0F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_RUGIT, JadeMobs.ground(level, position()), 7.0F, 30, 20, 0.7).effects(0.3, 40));
        } else {
            play("bond", 1.6F);
            double d = target != null ? Math.min(10.0, distanceTo(target)) : 6.0;
            leap = forward(1.0F).scale(Math.max(0.0, d - 1.4) / 8.0);
        }
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        int s = strikeTick(anim);
        if (anim != LionjadeAnims.BOND || tick <= s || tick > s + 10) return;
        if (tick <= s + 8) move(MoverType.SELF, new Vec3(leap.x, tick <= s + 4 ? 0.42 : -0.42, leap.z));
        if (tick == s + 10) {
            Vec3 at = JadeMobs.ground(level, position());
            sound(JadeMobs.snd("lionjade.choc"), 1.8F, 1.0F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_CHOC, at, 3.6F, 30, 0, 0.0));
            for (LivingEntity e : around(level, at, 3.6, 2.0)) {
                hit(e, 1.4);
                knock(e, at, 0.9, 0.5);
            }
        }
    }

    @Override
    protected double preferredRange() {
        return 2.6;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 1.6F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, JadeMobs.JADE), getX(), getY() + 1.0, getZ(), 34, 0.6, 0.6, 0.6, 0.12);
    }
}
