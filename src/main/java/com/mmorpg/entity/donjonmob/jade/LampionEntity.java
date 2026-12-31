package com.mmorpg.entity.donjonmob.jade;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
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

/** Lanterne hantee, distance : boule de feu, pluie de braises, embrasement (onde de feu). */
public class LampionEntity extends JadeMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_FLAMME = 590, STYLE_BRULE = 591, STYLE_BRAISE = 592, STYLE_ONDE = 593, STYLE_FIN = 594;

    public LampionEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "lampion", LampionAnims.LENGTH_TICKS, LampionAnims.STRIKE_TICKS);
        this.xpReward = 26;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[LampionAnims.ECLAT] == 0 && d < 4.0) return LampionAnims.ECLAT;
        if (cooldown[LampionAnims.PLUIE] == 0 && d < 12.0) return LampionAnims.PLUIE;
        if (cooldown[LampionAnims.FLAMME] == 0 && d < 13.0) return LampionAnims.FLAMME;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == LampionAnims.FLAMME ? 45 : anim == LampionAnims.PLUIE ? 150 : 170;
        play(anim == LampionAnims.ECLAT ? "gonfle" : "rire", 1.3F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == LampionAnims.FLAMME) {
            play("flamme", 1.5F);
            Vec3 from = local(1.0F, 0.9, 1.1, 0.0);
            Vec3 aim = target != null ? target.position().add(0, target.getBbHeight() * 0.6, 0) : from.add(forward(1.0F).scale(8));
            MobShot.fire(level, this, STYLE_FLAMME, from, aim.subtract(from).normalize().scale(0.7), 1.0, 0.0F, 30);
        } else if (anim == LampionAnims.PLUIE) {
            play("pluie", 1.6F);
            if (target == null) return;
            for (int i = 0; i < 5; i++) {
                double a = i * Math.PI * 2 / 4, r = i == 4 ? 0.0 : 2.6;
                Vec3 at = JadeMobs.ground(level, target.position().add(Math.cos(a) * r, 0, Math.sin(a) * r));
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_BRAISE, at, 1.5F, 36, i == 4 ? 16 : 20 + i * 3, 0.55));
            }
        } else {
            play("eclat", 1.8F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_ONDE, JadeMobs.ground(level, position()), 5.0F, 24, 14, 1.2).effects(0.4, 0));
        }
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_BRULE, at, 0.8F, 12, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, JadeMobs.snd("lampion.brule"), getSoundSource(), 1.3F, 0.95F + random.nextFloat() * 0.1F);
        if (direct instanceof LivingEntity le) le.igniteForSeconds(2.0F);
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (event != MobHazard.EV_STRIKE || h.style() != STYLE_BRAISE) return;
        level.playSound(null, h.getX(), h.getY(), h.getZ(), JadeMobs.snd("lampion.brule"), getSoundSource(), 1.1F, 0.9F + random.nextFloat() * 0.2F);
        level.sendParticles(p(DungeonBossRegistry.SPARK, JadeMobs.BRAISE), h.getX(), h.getY() + 0.2, h.getZ(), 10, 0.3, 0.05, 0.3, 0.12);
    }

    @Override
    protected void clientTick() {
        if (random.nextInt(4) == 0) {
            level().addParticle(p(DungeonBossRegistry.SPARK, JadeMobs.BRAISE), getX() + (random.nextFloat() - 0.5), getY() + 0.8,
                    getZ() + (random.nextFloat() - 0.5), 0, 0.02, 0);
        }
    }

    @Override
    protected double preferredRange() {
        return 6.5;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 1.6F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SPARK, JadeMobs.BRAISE), getX(), getY() + 0.8, getZ(), 34, 0.4, 0.4, 0.4, 0.15);
    }
}
