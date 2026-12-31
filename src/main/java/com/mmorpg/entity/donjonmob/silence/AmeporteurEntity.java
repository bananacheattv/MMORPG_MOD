package com.mmorpg.entity.donjonmob.silence;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.MobShot;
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

/** Porteur de lanterne : balancier de lanterne, ames chercheuses, veillee (colonnes d'ame annoncees). */
public class AmeporteurEntity extends SilenceMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_BALANCIER = 1020, STYLE_AME = 1021, STYLE_ECLAT = 1022, STYLE_CIBLE = 1023, STYLE_COLONNE = 1024, STYLE_FIN = 1025;

    public AmeporteurEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "ameporteur", AmeporteurAnims.LENGTH_TICKS, AmeporteurAnims.STRIKE_TICKS);
        this.xpReward = 60;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[AmeporteurAnims.VEILLEE] == 0 && d < 13.0) return AmeporteurAnims.VEILLEE;
        if (cooldown[AmeporteurAnims.BALANCIER] == 0 && d < 3.6) return AmeporteurAnims.BALANCIER;
        if (cooldown[AmeporteurAnims.AMES] == 0 && d < 16.0) return AmeporteurAnims.AMES;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == AmeporteurAnims.BALANCIER ? 36 : anim == AmeporteurAnims.AMES ? 70 : 200;
        play("voix", 1.4F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == AmeporteurAnims.BALANCIER) {
            play("balancier", 1.8F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_BALANCIER, local(1.0F, 1.7, 1.0, 0.0), 1.6F, 14, 0, 0.0).facing(getYRot()));
            for (LivingEntity e : cone(level, 3.6, 0.1)) {
                hit(e, 1.3);
                knock(e, position(), 0.8, 0.3);
            }
        } else if (anim == AmeporteurAnims.AMES) {
            play("ames", 1.8F);
            Vec3 from = local(1.0F, 1.0, 1.4, 0.4);
            Vec3 aim = target != null ? target.position().add(0, target.getBbHeight() * 0.55, 0).subtract(from).normalize() : forward(1.0F);
            for (int i = -1; i <= 1; i++) {
                MobShot s = MobShot.fire(level, this, STYLE_AME, from, aim.yRot(i * 0.55F).scale(0.45), 0.55, 0.0F, 60);
                if (target != null) s.homing(target, 0.055F);
            }
        } else {
            play("veillee", 2.4F);
            float turn = random.nextFloat() * 6.28F;
            for (int i = 0; i < 6; i++) {
                double a = turn + i * Math.PI / 3;
                Vec3 c = SilenceMobs.ground(level, position().add(Math.cos(a) * 4.5, 0, Math.sin(a) * 4.5));
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_CIBLE, c, 1.6F, 26 + i * 2, 16 + i * 2, 1.2).effects(0.45, 20));
            }
            if (target != null)
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_CIBLE, SilenceMobs.ground(level, target.position()), 1.6F, 30, 20, 1.2).effects(0.45, 20));
        }
    }

    private int lastColumn = -10;

    @Override
    public void hazardEvent(ServerLevel level, MobHazard hazard, int event, int index) {
        if (hazard.style() != STYLE_CIBLE || event != MobHazard.EV_STRIKE) return;
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_COLONNE, hazard.position(), 1.6F, 18, 0, 0.0));
        if (tickCount - lastColumn > 2) {
            lastColumn = tickCount;
            level.playSound(null, hazard.getX(), hazard.getY(), hazard.getZ(), SilenceMobs.snd("ameporteur.eclat"), getSoundSource(), 1.6F, 0.85F + random.nextFloat() * 0.25F);
        }
    }

    @Override
    protected double preferredRange() {
        return 7.0;
    }

    @Override
    protected double minRange() {
        return 2.5;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 2.2F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, SilenceMobs.AME), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 1.1F, 16, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, SilenceMobs.snd("ameporteur.eclat"), getSoundSource(), 1.2F, 0.95F + random.nextFloat() * 0.2F);
    }
}
