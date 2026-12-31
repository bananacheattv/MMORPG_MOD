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

/** Sonneur voute : coup de cloche, glas qui se propage en onde, carillon qui decroche des glacons. */
public class GlasonneurEntity extends SanctuaireMob {
    public static final float RENDER_SCALE = 1.1F;
    public static final int STYLE_BATTANT = 890, STYLE_ONDE = 891, STYLE_CARILLON = 892, STYLE_ECLAT = 893, STYLE_FIN = 894;

    public GlasonneurEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "glasonneur", GlasonneurAnims.LENGTH_TICKS, GlasonneurAnims.STRIKE_TICKS);
        this.xpReward = 52;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[GlasonneurAnims.CARILLON] == 0 && d < 13.0 && d > 3.0) return GlasonneurAnims.CARILLON;
        if (cooldown[GlasonneurAnims.GLAS] == 0 && d < 7.0) return GlasonneurAnims.GLAS;
        if (cooldown[GlasonneurAnims.BATTANT] == 0 && d < 3.8) return GlasonneurAnims.BATTANT;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == GlasonneurAnims.BATTANT ? 34 : anim == GlasonneurAnims.GLAS ? 150 : 180;
        play("voix", 1.4F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == GlasonneurAnims.BATTANT) {
            play("battant", 1.8F);
            Vec3 at = SanctuaireMobs.ground(level, local(1.0F, 2.0, 0.0, 0.3));
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_BATTANT, at, 2.2F, 24, 0, 0.0));
            for (LivingEntity e : cone(level, 3.8, 0.45)) {
                hit(e, 1.4);
                knock(e, position(), 0.9, 0.3);
            }
        } else if (anim == GlasonneurAnims.GLAS) {
            play("glas", 2.4F);
            Vec3 at = SanctuaireMobs.ground(level, position());
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_ONDE, at, 8.0F, 30, 22, 1.1).effects(0.4, 40));
        } else {
            play("carillon", 2.4F);
            Vec3 c = target != null ? target.position() : position().add(forward(1.0F).scale(6));
            for (int i = 0; i < 4; i++) {
                double a = i * 2.1 + random.nextDouble();
                Vec3 at = SanctuaireMobs.ground(level, i == 0 ? c : c.add(Math.cos(a) * 3.0, 0, Math.sin(a) * 3.0));
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_CARILLON, at, 1.8F, 36 + i * 5, 18 + i * 5, 1.0).effects(0.4, 40));
            }
        }
    }

    @Override
    protected double preferredRange() {
        return 2.8;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 2.4F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, SanctuaireMobs.AZUR), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 1.1F, 16, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, SanctuaireMobs.snd("glasonneur.eclat"), getSoundSource(), 1.2F, 0.95F + random.nextFloat() * 0.2F);
    }
}
