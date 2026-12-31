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

/** Balistar, lanceur : carreau enflamme, salve de trois traits en eventail, ruade si on le serre. */
public class BalistarEntity extends ForteresseMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_CARREAU = 670, STYLE_IMPACT = 671, STYLE_TIR = 672, STYLE_RUADE = 673, STYLE_FIN = 674;

    public BalistarEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "balistar", BalistarAnims.LENGTH_TICKS, BalistarAnims.STRIKE_TICKS);
        this.xpReward = 30;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[BalistarAnims.RUADE] == 0 && d < 3.2) return BalistarAnims.RUADE;
        if (cooldown[BalistarAnims.SALVE] == 0 && d > 3.0 && d < 16.0) return BalistarAnims.SALVE;
        if (cooldown[BalistarAnims.CARREAU] == 0 && d > 3.0 && d < 18.0) return BalistarAnims.CARREAU;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == BalistarAnims.RUADE ? 60 : anim == BalistarAnims.SALVE ? 180 : 55;
        play("treuil", 1.4F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == BalistarAnims.RUADE) {
            play("ruade", 1.6F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_RUADE, ForteresseMobs.ground(level, local(1.0F, 1.5, 0.0, 0.0)), 2.2F, 20, 0, 0.0));
            for (LivingEntity e : cone(level, 3.2, 0.2)) {
                hit(e, 1.0);
                knock(e, position(), 1.3, 0.4);
            }
        } else if (anim == BalistarAnims.CARREAU) {
            bolt(level, target, 0.0F, 1.3, 1.5);
        } else {
            for (int k = -1; k <= 1; k++) bolt(level, target, k * 0.22F, 0.7, 1.2);
        }
    }

    private void bolt(ServerLevel level, @Nullable LivingEntity target, float spread, double mult, double speed) {
        play("tire", 1.8F);
        Vec3 from = local(1.0F, 1.3, 1.25, 0.0);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_TIR, from, 0.8F, 10, 0, 0.0));
        Vec3 aim = target != null ? target.position().add(0, target.getBbHeight() * 0.55, 0) : from.add(forward(1.0F).scale(10));
        MobShot.fire(level, this, STYLE_CARREAU, from, aim.subtract(from).normalize().yRot(spread).scale(speed), mult, 0.0F, 24);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_IMPACT, at, 1.1F, 16, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, ForteresseMobs.snd("balistar.impact"), getSoundSource(), 1.3F, 1.0F);
    }

    @Override
    protected double minRange() {
        return 4.0;
    }

    @Override
    protected double preferredRange() {
        return 11.0;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 2.2F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, ForteresseMobs.OR), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }
}
