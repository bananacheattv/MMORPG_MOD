package com.mmorpg.entity.donjonmob.citadelle;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.MobHazard;
import com.mmorpg.entity.donjonmob.MobShot;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/** Araignee du vide : morsure, fil qui tisse une mare gluante, faille (bond qui dechire le sol). */
public class VidaraigneEntity extends CitadelleMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_MORSURE = 1140, STYLE_FIL = 1141, STYLE_ECLAT = 1142, STYLE_TOILE = 1143, STYLE_FAILLE = 1144, STYLE_FIN = 1145;

    public VidaraigneEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "vidaraigne", VidaraigneAnims.LENGTH_TICKS, VidaraigneAnims.STRIKE_TICKS);
        this.xpReward = 66;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[VidaraigneAnims.FAILLE] == 0 && d > 3.0 && d < 11.0 && onGround()) return VidaraigneAnims.FAILLE;
        if (cooldown[VidaraigneAnims.FIL] == 0 && d > 3.5 && d < 13.0) return VidaraigneAnims.FIL;
        if (cooldown[VidaraigneAnims.MORSURE] == 0 && d < 3.4) return VidaraigneAnims.MORSURE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == VidaraigneAnims.MORSURE ? 26 : anim == VidaraigneAnims.FIL ? 90 : 170;
        play("voix", 1.4F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        Vec3 to = target != null ? target.position() : position().add(forward(1.0F).scale(6));
        if (anim == VidaraigneAnims.MORSURE) {
            play("morsure", 1.6F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_MORSURE, local(1.0F, 1.6, 0.6, 0.0), 1.2F, 12, 0, 0.0).facing(getYRot()));
            for (LivingEntity e : cone(level, 3.4, 0.45)) {
                hit(e, 1.3);
                knock(e, position(), 0.4, 0.2);
            }
        } else if (anim == VidaraigneAnims.FIL) {
            play("fil", 1.8F);
            Vec3 from = local(1.0F, 0.9, 1.2, 0.0);
            MobShot.fire(level, this, STYLE_FIL, from, MobShot.lob(from, to.add(0, 0.5, 0), 0.05F, 16), 0.7, 0.05F, 60);
        } else {
            play("faille", 2.2F);
            Vec3 d = to.subtract(position()).multiply(1, 0, 1);
            setDeltaMovement(d.scale(0.11).add(0, 0.55, 0));
            needsSync = true;
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_FAILLE, CitadelleMobs.ground(level, to), 3.0F, 36, 14, 1.4).effects(0.6, 30));
        }
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 1.1F, 16, 0, 0.0));
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.POOL, STYLE_TOILE, CitadelleMobs.ground(level, at), 2.6F, 90, 6, 0.35).effects(0.0, 40));
        level.playSound(null, at.x, at.y, at.z, CitadelleMobs.snd("vidaraigne.eclat"), getSoundSource(), 1.2F, 0.95F + random.nextFloat() * 0.2F);
    }

    @Override
    protected double preferredRange() {
        return 2.4;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 2.6F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, CitadelleMobs.VOID), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }
}
