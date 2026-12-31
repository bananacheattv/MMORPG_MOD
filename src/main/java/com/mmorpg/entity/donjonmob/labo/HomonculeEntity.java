package com.mmorpg.entity.donjonmob.labo;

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

/** Homoncule, rapide : griffes (double coup), bond sur sa proie, cri strident (cone : nausee et lenteur). */
public class HomonculeEntity extends LaboMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_GRIFFES = 600, STYLE_CRI = 601, STYLE_CHOC = 602, STYLE_FIN = 603;

    public HomonculeEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "homoncule", HomonculeAnims.LENGTH_TICKS, HomonculeAnims.STRIKE_TICKS);
        this.xpReward = 22;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[HomonculeAnims.BOND] == 0 && d > 3.5 && d < 9.0) return HomonculeAnims.BOND;
        if (cooldown[HomonculeAnims.CRI] == 0 && d < 5.0) return HomonculeAnims.CRI;
        if (cooldown[HomonculeAnims.GRIFFES] == 0 && d < 2.6) return HomonculeAnims.GRIFFES;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == HomonculeAnims.GRIFFES ? 24 : anim == HomonculeAnims.BOND ? 90 : 160;
        play(anim == HomonculeAnims.CRI ? "cri" : "pas", 1.3F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == HomonculeAnims.GRIFFES) {
            claw(level, 1);
        } else if (anim == HomonculeAnims.BOND) {
            play("bond", 1.5F);
            double d = target != null ? Math.min(9.0, distanceTo(target)) : 5.0;
            leap = forward(1.0F).scale(Math.max(0.0, d - 0.9) / 8.0);
        } else {
            play("cri_aigu", 1.8F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_CRI, local(1.0F, 0.6, 1.1, 0.0), 5.0F, 22, 0, 0.0).facing(getYRot()));
            for (LivingEntity e : cone(level, 5.0, 0.6)) {
                hit(e, 0.6);
                e.addEffect(new MobEffectInstance(MobEffects.NAUSEA, 100), this);
                e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 60, 1), this);
            }
        }
    }

    private Vec3 leap = Vec3.ZERO;

    private void claw(ServerLevel level, int side) {
        play("griffes", 1.4F);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_GRIFFES, local(1.0F, 1.0, 0.8, 0.0), 1.0F, 9, side > 0 ? 1 : 0, 0.0).facing(getYRot()));
        for (LivingEntity e : cone(level, 2.6, 0.3)) hit(e, 0.65);
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        int s = strikeTick(anim);
        if (anim == HomonculeAnims.GRIFFES && tick == s + 6) claw(level, -1);
        if (anim != HomonculeAnims.BOND || tick <= s || tick > s + 10) return;
        if (tick <= s + 8) move(MoverType.SELF, new Vec3(leap.x, tick <= s + 4 ? 0.36 : -0.36, leap.z));
        if (tick == s + 9) {
            Vec3 at = LaboMobs.ground(level, position());
            sound(LaboMobs.snd("homoncule.choc"), 1.5F, 1.0F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_CHOC, at, 1.8F, 22, 0, 0.0));
            for (LivingEntity e : around(level, at, 1.8, 2.0)) {
                hit(e, 1.1);
                knock(e, at, 0.6, 0.35);
            }
        }
    }

    @Override
    protected double preferredRange() {
        return 1.8;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 1.6F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, LaboMobs.ACIDE), getX(), getY() + 0.8, getZ(), 20, 0.5, 0.5, 0.5, 0.12);
    }
}
