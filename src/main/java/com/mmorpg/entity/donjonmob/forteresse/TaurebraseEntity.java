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

/** Taurebrase, champion : coup de cornes qui souleve, charge qui laisse une trainee de feu, pietinement en onde. */
public class TaurebraseEntity extends ForteresseMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_CORNES = 690, STYLE_CHARGE = 691, STYLE_FEU = 692, STYLE_ONDE = 693, STYLE_SOL = 694, STYLE_FIN = 695;

    public TaurebraseEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "taurebrase", TaurebraseAnims.LENGTH_TICKS, TaurebraseAnims.STRIKE_TICKS);
        this.xpReward = 42;
    }

    private Vec3 dash = Vec3.ZERO;
    private final Set<UUID> rammed = new HashSet<>();

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[TaurebraseAnims.CHARGE] == 0 && d > 4.5 && d < 14.0) return TaurebraseAnims.CHARGE;
        if (cooldown[TaurebraseAnims.PIETINEMENT] == 0 && d < 6.0) return TaurebraseAnims.PIETINEMENT;
        if (cooldown[TaurebraseAnims.CORNES] == 0 && d < 3.8) return TaurebraseAnims.CORNES;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == TaurebraseAnims.CORNES ? 40 : anim == TaurebraseAnims.CHARGE ? 160 : 200;
        play("souffle", 1.5F);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 14.0F : 0.5F;
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == TaurebraseAnims.CORNES) {
            play("cornes", 1.8F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_CORNES, local(1.0F, 2.0, 1.3, 0.0), 1.5F, 12, 0, 0.0));
            for (LivingEntity e : cone(level, 3.8, 0.4)) {
                hit(e, 1.3);
                knock(e, position(), 0.6, 0.8);
            }
        } else if (anim == TaurebraseAnims.CHARGE) {
            play("charge", 2.0F);
            rammed.clear();
            double d = target != null ? Math.min(12.0, distanceTo(target) + 2.0) : 9.0;
            dash = forward(1.0F).scale(d / 12.0);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_CHARGE, ForteresseMobs.ground(level, position()), (float) d, 26, 0, 0.0).facing(getYRot()));
        } else {
            play("pietine", 2.0F);
            Vec3 at = ForteresseMobs.ground(level, local(1.0F, 1.2, 0.0, 0.0));
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_SOL, at, 2.6F, 28, 0, 0.0));
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_ONDE, at, 8.0F, 30, 22, 1.0).effects(0.45, 20));
        }
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        int s = strikeTick(anim);
        if (anim != TaurebraseAnims.CHARGE || tick <= s || tick > s + 12) return;
        move(MoverType.SELF, new Vec3(dash.x, -0.2, dash.z));
        if ((tick - s) % 3 == 0) level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.POOL, STYLE_FEU, ForteresseMobs.ground(level, position()), 1.3F, 90, 10, 0.2).effects(0.0, 20));
        for (LivingEntity e : around(level, position(), 1.6, 2.2)) {
            if (!rammed.add(e.getUUID())) continue;
            hit(e, 1.4);
            knock(e, position(), 1.1, 0.5);
        }
    }

    @Override
    protected double preferredRange() {
        return 2.8;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 2.8F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, ForteresseMobs.FEU), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }
}
