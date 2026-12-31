package com.mmorpg.entity.donjonmob.sanctuaire;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.DungeonMob;
import com.mmorpg.entity.donjonmob.FlyingDungeonMob;
import com.mmorpg.entity.donjonmob.MobHazard;
import com.mmorpg.entity.donjonmob.MobShot;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.damagesource.DamageSource;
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

/** Colosse de vitrail : volee d'eclats, rosace au sol qui explose sous la proie, tournoi de lames de verre. */
public class VitraillineEntity extends SanctuaireMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_ECLATS = 870, STYLE_ECLAT = 871, STYLE_ROSACE = 872, STYLE_TOURNOI = 873, STYLE_FIN = 874;

    public VitraillineEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "vitrailline", VitraillineAnims.LENGTH_TICKS, VitraillineAnims.STRIKE_TICKS);
        this.xpReward = 44;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[VitraillineAnims.TOURNOI] == 0 && d < 3.8) return VitraillineAnims.TOURNOI;
        if (cooldown[VitraillineAnims.ROSACE] == 0 && d < 13.0) return VitraillineAnims.ROSACE;
        if (cooldown[VitraillineAnims.ECLATS] == 0 && d < 14.0) return VitraillineAnims.ECLATS;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == VitraillineAnims.ECLATS ? 60 : anim == VitraillineAnims.ROSACE ? 160 : 90;
        play("voix", 1.4F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == VitraillineAnims.ECLATS) {
            play("eclats", 1.6F);
            Vec3 from = local(1.0F, 0.9, 1.6, 0.0);
            Vec3 aim = target != null ? target.position().add(0, target.getBbHeight() * 0.55, 0).subtract(from).normalize() : forward(1.0F);
            for (int i = -2; i <= 2; i++) MobShot.fire(level, this, STYLE_ECLATS, from, aim.yRot(i * 0.16F).scale(0.8), 0.5, 0.0F, 32);
        } else if (anim == VitraillineAnims.ROSACE) {
            play("rosace", 2.0F);
            Vec3 at = SanctuaireMobs.ground(level, target != null ? target.position() : position().add(forward(1.0F).scale(5)));
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_ROSACE, at, 3.4F, 38, 20, 1.5).effects(0.7, 0));
        } else {
            play("tournoi", 1.8F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_TOURNOI, position().add(0, 1.3, 0), 3.4F, 16, 0, 0.0).facing(getYRot()));
            for (LivingEntity e : around(level, position(), 3.6, 2.8)) {
                hit(e, 1.1);
                knock(e, position(), 1.1, 0.35);
            }
        }
    }

    @Override
    protected double preferredRange() {
        return 7.0;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 2.2F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, SanctuaireMobs.ROSE), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 1.1F, 16, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, SanctuaireMobs.snd("vitrailline.eclat"), getSoundSource(), 1.2F, 0.95F + random.nextFloat() * 0.2F);
    }
}
