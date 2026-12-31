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

/** Alambic marcheur, lanceur / soutien : fiole d'acide en cloche (flaque), jet de vapeur aveuglant, distillation qui soigne les siens et repousse. */
public class AlambiqueEntity extends LaboMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_FIOLE = 620, STYLE_BRIS = 621, STYLE_FLAQUE = 622, STYLE_VAPEUR = 623, STYLE_SOIN = 624, STYLE_FIN = 625;

    public AlambiqueEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "alambique", AlambiqueAnims.LENGTH_TICKS, AlambiqueAnims.STRIKE_TICKS);
        this.xpReward = 30;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[AlambiqueAnims.DISTILLATION] == 0 && d < 12.0 && (getHealth() < getMaxHealth() * 0.8F || d < 3.5)) return AlambiqueAnims.DISTILLATION;
        if (cooldown[AlambiqueAnims.VAPEUR] == 0 && d < 4.5) return AlambiqueAnims.VAPEUR;
        if (cooldown[AlambiqueAnims.FIOLE] == 0 && d < 13.0) return AlambiqueAnims.FIOLE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == AlambiqueAnims.FIOLE ? 55 : anim == AlambiqueAnims.VAPEUR ? 130 : 220;
        play(anim == AlambiqueAnims.DISTILLATION ? "distille" : "ambiance", 1.3F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == AlambiqueAnims.FIOLE) {
            play("lance", 1.5F);
            Vec3 from = local(1.0F, 0.8, 2.0, 0.7);
            Vec3 to = target != null ? target.position().add(0, 0.2, 0) : from.add(forward(1.0F).scale(6)).subtract(0, 1.8, 0);
            MobShot.fire(level, this, STYLE_FIOLE, from, MobShot.lob(from, to, 0.05F, 16), 0.8, 0.05F, 40);
        } else if (anim == AlambiqueAnims.VAPEUR) {
            play("vapeur", 1.7F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_VAPEUR, local(1.0F, 0.6, 1.9, 0.0), 4.5F, 26, 0, 0.0).facing(getYRot()));
            for (LivingEntity e : cone(level, 4.8, 0.55)) {
                hit(e, 0.9);
                e.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 40), this);
                knock(e, position(), 0.7, 0.2);
            }
        } else {
            play("soin", 1.8F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_SOIN, LaboMobs.ground(level, position()), 4.0F, 30, 0, 0.0));
            for (DungeonMob m : level.getEntitiesOfClass(DungeonMob.class, getBoundingBox().inflate(6.0, 2.0, 6.0))) {
                if (m.isAlive()) m.heal(m.getMaxHealth() * 0.12F);
            }
            for (LivingEntity e : around(level, position(), 3.5, 2.5)) {
                hit(e, 0.7);
                knock(e, position(), 1.0, 0.4);
            }
        }
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        Vec3 g = LaboMobs.ground(level, at);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_BRIS, at, 1.2F, 16, 0, 0.0));
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.POOL, STYLE_FLAQUE, g, 1.7F, 80, 8, 0.25).effects(0.0, 20));
        level.playSound(null, at.x, at.y, at.z, LaboMobs.snd("alambique.brise"), getSoundSource(), 1.4F, 0.95F + random.nextFloat() * 0.1F);
        for (LivingEntity e : around(level, g, 1.6, 2.0)) if (e != direct) hit(e, shot.damageMult());
    }

    @Override
    protected double preferredRange() {
        return 6.5;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 1.6F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, LaboMobs.CUIVRE), getX(), getY() + 0.8, getZ(), 36, 0.5, 0.5, 0.5, 0.12);
    }
}
