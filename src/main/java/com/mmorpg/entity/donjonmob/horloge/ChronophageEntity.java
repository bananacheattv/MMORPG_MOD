package com.mmorpg.entity.donjonmob.horloge;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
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

/** Horloger spectral : aiguilles chercheuses, sablier qui englue, arret du temps. */
public class ChronophageEntity extends HorlogeMob {
    public static final float RENDER_SCALE = 1.1F;
    public static final int STYLE_AIGUILLE = 940, STYLE_ECLAT = 941, STYLE_SABLIER = 942, STYLE_ARRET = 943, STYLE_FIN = 944;

    public ChronophageEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "chronophage", ChronophageAnims.LENGTH_TICKS, ChronophageAnims.STRIKE_TICKS);
        this.xpReward = 56;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[ChronophageAnims.ARRET] == 0 && d < 7.0) return ChronophageAnims.ARRET;
        if (cooldown[ChronophageAnims.SABLIER] == 0 && d < 13.0) return ChronophageAnims.SABLIER;
        if (cooldown[ChronophageAnims.AIGUILLES] == 0 && d < 15.0) return ChronophageAnims.AIGUILLES;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == ChronophageAnims.AIGUILLES ? 60 : anim == ChronophageAnims.SABLIER ? 150 : 220;
        play("voix", 1.4F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == ChronophageAnims.AIGUILLES) {
            play("aiguilles", 1.6F);
            Vec3 from = local(1.0F, 0.9, 1.7, 0.0);
            Vec3 aim = target != null ? target.position().add(0, target.getBbHeight() * 0.55, 0).subtract(from).normalize() : forward(1.0F);
            for (int i = -2; i <= 2; i++) {
                MobShot s = MobShot.fire(level, this, STYLE_AIGUILLE, from, aim.yRot(i * 0.3F).scale(0.6), 0.55, 0.0F, 40);
                if (target != null) s.homing(target, 0.04F);
            }
        } else if (anim == ChronophageAnims.SABLIER) {
            play("sablier", 2.0F);
            Vec3 at = HorlogeMobs.ground(level, target != null ? target.position() : position().add(forward(1.0F).scale(6)));
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.POOL, STYLE_SABLIER, at, 3.0F, 110, 16, 0.3).effects(0.0, 40));
        } else {
            play("arret", 2.4F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_ARRET, HorlogeMobs.ground(level, position()), 8.0F, 34, 24, 0.8).effects(0.2, 80));
        }
    }

    @Override
    protected double preferredRange() {
        return 9.0;
    }

    @Override
    protected double minRange() {
        return 4.0;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 2.4F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, HorlogeMobs.TEMPS), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 1.1F, 16, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, HorlogeMobs.snd("chronophage.eclat"), getSoundSource(), 1.2F, 0.95F + random.nextFloat() * 0.2F);
    }
}
