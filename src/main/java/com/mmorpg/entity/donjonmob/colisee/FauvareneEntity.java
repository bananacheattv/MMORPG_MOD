package com.mmorpg.entity.donjonmob.colisee;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.DungeonMob;
import com.mmorpg.entity.donjonmob.MobHazard;
import com.mmorpg.entity.donjonmob.MobShot;
import net.minecraft.world.entity.MoverType;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/** Fauvarene : griffes, bond sur la proie (zone d'atterrissage annoncee), rugissement qui ralentit. */
public class FauvareneEntity extends ColiseeMob {
    public static final float RENDER_SCALE = 1.05F;
    public static final int STYLE_GRIFFES = 820, STYLE_CIBLE = 821, STYLE_RECEPTION = 822, STYLE_RUGIT = 823, STYLE_FIN = 824;
    private Vec3 leap = Vec3.ZERO;
    private static final int AIR = 9;

    public FauvareneEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "fauvarene", FauvareneAnims.LENGTH_TICKS, FauvareneAnims.STRIKE_TICKS);
        this.xpReward = 40;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[FauvareneAnims.BOND] == 0 && d > 3.5 && d < 11.0) return FauvareneAnims.BOND;
        if (cooldown[FauvareneAnims.RUGISSEMENT] == 0 && d < 6.0) return FauvareneAnims.RUGISSEMENT;
        if (cooldown[FauvareneAnims.GRIFFES] == 0 && d < 3.4) return FauvareneAnims.GRIFFES;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == FauvareneAnims.GRIFFES ? 24 : anim == FauvareneAnims.BOND ? 100 : 220;
        play("voix", 1.3F);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 18.0F : 1.0F;
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == FauvareneAnims.GRIFFES) {
            play("griffes", 1.5F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_GRIFFES, local(1.0F, 2.1, 1.0, 0.0), 1.4F, 10, 1, 0.0).facing(getYRot()));
            for (LivingEntity e : cone(level, 3.4, 0.55)) {
                hit(e, 1.1);
                knock(e, position(), 0.4, 0.2);
            }
        } else if (anim == FauvareneAnims.BOND) {
            play("bond", 1.7F);
            double d = target != null ? Math.min(10.0, Math.max(2.0, distanceTo(target) - 0.8)) : 6.0;
            leap = forward(1.0F).scale(d / AIR);
            Vec3 end = ColiseeMobs.ground(level, position().add(forward(1.0F).scale(d + 0.8)));
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_CIBLE, end, 2.4F, AIR, 0, 0.0));
        } else {
            play("rugissement", 2.4F);
            Vec3 at = ColiseeMobs.ground(level, position());
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_RUGIT, at, 7.0F, 24, 16, 0.8).effects(0.25, 60));
        }
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        int t = tick - strikeTick(anim);
        if (anim != FauvareneAnims.BOND || t <= 0 || t > AIR) return;
        move(MoverType.SELF, new Vec3(leap.x, t <= AIR / 2 ? 0.38 : -0.42, leap.z));
        if (t == AIR) {
            Vec3 at = ColiseeMobs.ground(level, local(1.0F, 0.8, 0.0, 0.0));
            play("eclat", 1.8F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_RECEPTION, at, 2.6F, 24, 0, 0.0));
            for (LivingEntity e : around(level, at, 2.4, 2.5)) {
                hit(e, 1.5);
                knock(e, position(), 0.7, 0.45);
            }
        }
    }

    @Override
    protected double preferredRange() {
        return 2.6;
    }

    @Override
    protected double chaseSpeed() {
        return 1.3;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 2.0F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, ColiseeMobs.SABLE), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }
}
