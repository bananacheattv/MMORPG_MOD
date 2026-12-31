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

/** Renarde-esprit, rapide : griffes (deux coups), feux follets chercheurs, mirage (ressurgit derriere sa proie). */
public class VulpenneEntity extends JadeMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_GRIFFES = 560, STYLE_FOLLET = 561, STYLE_ECLAT = 562, STYLE_MIRAGE = 563, STYLE_FIN = 564;

    public VulpenneEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "vulpenne", VulpenneAnims.LENGTH_TICKS, VulpenneAnims.STRIKE_TICKS);
        this.xpReward = 28;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[VulpenneAnims.MIRAGE] == 0 && d > 3.0 && d < 10.0) return VulpenneAnims.MIRAGE;
        if (cooldown[VulpenneAnims.FEUX] == 0 && d > 3.5 && d < 13.0) return VulpenneAnims.FEUX;
        if (cooldown[VulpenneAnims.GRIFFES] == 0 && d < 3.0) return VulpenneAnims.GRIFFES;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == VulpenneAnims.GRIFFES ? 28 : anim == VulpenneAnims.FEUX ? 110 : 160;
        play("glapit", 1.3F);
    }

    private void slash(ServerLevel level, float side) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_GRIFFES, local(1.0F, 1.3, 0.9, side), 1.3F, 9, side > 0 ? 1 : 0, 0.0).facing(getYRot()));
        for (LivingEntity e : cone(level, 2.6, 0.3)) hit(e, 0.6);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == VulpenneAnims.GRIFFES) {
            play("griffes", 1.4F);
            slash(level, 0.4F);
        } else if (anim == VulpenneAnims.FEUX) {
            play("feux", 1.6F);
            for (int i = -1; i <= 1; i++) {
                Vec3 from = local(1.0F, 0.2, 2.0, i * 1.0);
                Vec3 dir = forward(1.0F).yRot(-i * 0.5F).scale(0.45);
                MobShot.fire(level, this, STYLE_FOLLET, from, dir, 0.55, 0.0F, 45).homing(target, 0.09F);
            }
        } else if (target != null) {
            play("mirage", 1.6F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_MIRAGE, position(), 1.2F, 24, 0, 0.0));
        }
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        int s = strikeTick(anim);
        if (anim == VulpenneAnims.GRIFFES && tick == s + 5) slash(level, -0.4F);
        if (anim == VulpenneAnims.MIRAGE && tick == s + 4 && target != null) {
            Vec3 back = target.position().add(target.position().subtract(position()).multiply(1, 0, 1).normalize().scale(1.8));
            Vec3 dest = JadeMobs.ground(level, back);
            if (level.noCollision(this, getBoundingBox().move(dest.subtract(position())))) teleportTo(dest.x, dest.y, dest.z);
            float yaw = (float) (net.minecraft.util.Mth.atan2(target.getZ() - getZ(), target.getX() - getX()) * net.minecraft.util.Mth.RAD_TO_DEG) - 90.0F;
            setYRot(yaw);
            yBodyRot = yaw;
            yHeadRot = yaw;
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_MIRAGE, position(), 1.2F, 24, 0, 0.0));
        }
        if (anim == VulpenneAnims.MIRAGE && tick == s + 8) slash(level, 0.4F);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 0.7F, 12, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, JadeMobs.snd("vulpenne.brule"), getSoundSource(), 1.2F, 0.95F + random.nextFloat() * 0.1F);
    }

    @Override
    protected void clientTick() {
        if (random.nextInt(5) == 0) {
            level().addParticle(p(DungeonBossRegistry.GLINT, JadeMobs.FEU), getX() + (random.nextFloat() - 0.5), getY() + 0.2,
                    getZ() + (random.nextFloat() - 0.5), 0, 0.03, 0);
        }
    }

    @Override
    protected double preferredRange() {
        return 2.2;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 1.6F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.DUST, JadeMobs.FEU), getX(), getY() + 0.8, getZ(), 20, 0.4, 0.4, 0.4, 0.04);
    }
}
