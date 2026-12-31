package com.mmorpg.entity.donjonmob.colisee;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.DungeonMob;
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

/** Retiaire : estoc a longue allonge, filet qui entrave, moulinet du trident. */
public class RetiaireEntity extends ColiseeMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_ESTOC = 800, STYLE_FILET = 801, STYLE_ECLAT = 802, STYLE_FAUCHE = 803, STYLE_FIN = 804;

    public RetiaireEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "retiaire", RetiaireAnims.LENGTH_TICKS, RetiaireAnims.STRIKE_TICKS);
        this.xpReward = 34;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[RetiaireAnims.FILET] == 0 && d > 3.5 && d < 12.0) return RetiaireAnims.FILET;
        if (cooldown[RetiaireAnims.MOULINET] == 0 && d < 3.6) return RetiaireAnims.MOULINET;
        if (cooldown[RetiaireAnims.ESTOC] == 0 && d < 4.2) return RetiaireAnims.ESTOC;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == RetiaireAnims.ESTOC ? 30 : anim == RetiaireAnims.FILET ? 140 : 110;
        play("voix", 1.2F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == RetiaireAnims.ESTOC) {
            play("estoc", 1.5F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ESTOC, local(1.0F, 3.0, 1.2, 0.0), 1.2F, 10, 0, 0.0).facing(getYRot()));
            for (LivingEntity e : cone(level, 4.4, 0.85)) {
                hit(e, 1.2);
                knock(e, position(), 0.5, 0.15);
            }
        } else if (anim == RetiaireAnims.FILET) {
            play("filet", 1.6F);
            Vec3 from = local(1.0F, 0.8, 1.5, -0.6);
            Vec3 to = target != null ? target.position().add(0, 0.8, 0) : position().add(forward(1.0F).scale(8));
            MobShot.fire(level, this, STYLE_FILET, from, MobShot.lob(from, to, 0.03F, 14), 0.5, 0.03F, 40);
        } else {
            play("moulinet", 1.7F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FAUCHE, position().add(0, 1.2, 0), 3.4F, 14, 0, 0.0).facing(getYRot()));
            for (LivingEntity e : around(level, position(), 3.4, 2.5)) {
                hit(e, 1.0);
                knock(e, position(), 1.0, 0.3);
            }
        }
    }

    @Override
    protected double preferredRange() {
        return 3.4;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 1.8F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, ColiseeMobs.POURPRE), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 1.1F, 16, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, ColiseeMobs.snd("retiaire.eclat"), getSoundSource(), 1.2F, 0.95F + random.nextFloat() * 0.2F);
        if (direct instanceof LivingEntity le && DungeonMob.canHurt(this, le))
            le.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.SLOWNESS, 60, 3), this);
    }
}
