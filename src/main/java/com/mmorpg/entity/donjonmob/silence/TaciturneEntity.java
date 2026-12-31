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

/** Chevalier muet : grande taille, estoc en charge, baillon (onde de silence qui aveugle). */
public class TaciturneEntity extends SilenceMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_TAILLE = 1040, STYLE_TRAIT = 1041, STYLE_BAILLON = 1042, STYLE_FIN = 1043;

    public TaciturneEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "taciturne", TaciturneAnims.LENGTH_TICKS, TaciturneAnims.STRIKE_TICKS);
        this.xpReward = 66;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[TaciturneAnims.BAILLON] == 0 && d < 7.0) return TaciturneAnims.BAILLON;
        if (cooldown[TaciturneAnims.ESTOC] == 0 && d > 3.5 && d < 11.0) return TaciturneAnims.ESTOC;
        if (cooldown[TaciturneAnims.TAILLE] == 0 && d < 4.0) return TaciturneAnims.TAILLE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == TaciturneAnims.TAILLE ? 32 : anim == TaciturneAnims.ESTOC ? 120 : 240;
        play("voix", 1.4F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == TaciturneAnims.TAILLE) {
            play("taille", 1.8F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_TAILLE, local(1.0F, 1.8, 1.4, 0.0), 2.2F, 14, 0, 0.0).facing(getYRot()));
            for (LivingEntity e : cone(level, 4.2, 0.0)) {
                hit(e, 1.4);
                knock(e, position(), 0.7, 0.3);
            }
        } else if (anim == TaciturneAnims.ESTOC) {
            play("estoc", 2.0F);
            Vec3 to = target != null ? target.position() : position().add(forward(1.0F).scale(6));
            Vec3 d = to.subtract(position()).multiply(1, 0, 1);
            double len = Math.min(9.0, d.length() + 1.0);
            dash = d.lengthSqr() < 0.01 ? Vec3.ZERO : d.normalize().scale(len / DASH);
            pierced = false;
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_TRAIT, position(), (float) len, 20, 0, 0.0).facing(getYRot()));
        } else {
            play("baillon", 2.4F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_BAILLON, SilenceMobs.ground(level, position()), 9.0F, 36, 24, 1.1).effects(0.4, 60));
            for (LivingEntity e : around(level, position(), 4.0, 2.0))
                e.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.DARKNESS, 60, 0), this);
        }
    }

    private static final int DASH = 7;
    private Vec3 dash = Vec3.ZERO;
    private boolean pierced;

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        int t = tick - strikeTick(anim);
        if (anim != TaciturneAnims.ESTOC || t < 0 || t >= DASH) return;
        move(net.minecraft.world.entity.MoverType.SELF, dash);
        if (pierced) return;
        for (LivingEntity e : around(level, position().add(forward(1.0F).scale(1.4)), 1.4, 2.4)) {
            pierced = true;
            hit(e, 1.6);
            knock(e, position(), 1.0, 0.35);
            play("eclat", 1.6F);
        }
    }

    @Override
    protected double preferredRange() {
        return 3.0;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 2.6F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, SilenceMobs.AME), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }
}
