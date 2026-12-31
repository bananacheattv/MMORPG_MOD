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

/** Cuvard, brute et champion : poing geant (impact annonce), jet d'acide (cone et flaque), cuve qui eclate (onde a sauter). */
public class CuvardEntity extends LaboMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_ECRASE = 610, STYLE_JET = 611, STYLE_FLAQUE = 612, STYLE_ONDE = 613, STYLE_FIN = 614;

    public CuvardEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "cuvard", CuvardAnims.LENGTH_TICKS, CuvardAnims.STRIKE_TICKS);
        this.xpReward = 44;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[CuvardAnims.CUVE] == 0 && d < 6.0) return CuvardAnims.CUVE;
        if (cooldown[CuvardAnims.VOMI] == 0 && d < 8.0 && d > 2.5) return CuvardAnims.VOMI;
        if (cooldown[CuvardAnims.ECRASEMENT] == 0 && d < 3.8) return CuvardAnims.ECRASEMENT;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == CuvardAnims.ECRASEMENT ? 50 : anim == CuvardAnims.VOMI ? 140 : 220;
        play(anim == CuvardAnims.CUVE ? "cuve" : "gronde", 1.3F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == CuvardAnims.ECRASEMENT) {
            play("ecrase", 1.9F);
            Vec3 at = LaboMobs.ground(level, local(1.0F, 2.0, 0.0, 0.7));
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECRASE, at, 2.6F, 28, 0, 0.0));
            for (LivingEntity e : around(level, at, 2.6, 2.5)) {
                hit(e, 1.5);
                knock(e, position(), 0.8, 0.55);
            }
        } else if (anim == CuvardAnims.VOMI) {
            play("vomi", 1.8F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_JET, local(1.0F, 1.1, 2.1, 0.0), 5.5F, 24, 0, 0.0).facing(getYRot()));
            for (LivingEntity e : cone(level, 6.0, 0.75)) hit(e, 0.9);
            Vec3 at = LaboMobs.ground(level, local(1.0F, 4.0, 0.0, 0.0));
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.POOL, STYLE_FLAQUE, at, 2.2F, 110, 10, 0.25).effects(0.0, 30));
            level.playSound(null, at.x, at.y, at.z, LaboMobs.snd("cuvard.flaque"), getSoundSource(), 1.3F, 1.0F);
        } else {
            play("eclat", 2.0F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_ONDE, LaboMobs.ground(level, position()), 7.0F, 30, 20, 0.9).effects(0.35, 40));
        }
    }

    @Override
    protected double preferredRange() {
        return 2.8;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 2.4F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, LaboMobs.ACIDE), getX(), getY() + 1.4, getZ(), 48, 0.9, 0.9, 0.9, 0.14);
    }
}
