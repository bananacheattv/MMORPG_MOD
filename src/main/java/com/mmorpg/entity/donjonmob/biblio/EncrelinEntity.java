package com.mmorpg.entity.donjonmob.biblio;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.DungeonMob;
import com.mmorpg.entity.donjonmob.FlyingDungeonMob;
import com.mmorpg.entity.donjonmob.MobHazard;
import com.mmorpg.entity.donjonmob.MobShot;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.damagesource.DamageSource;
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

/** Encrelin, lanceur : gifle d'encre, crachat en cloche qui laisse une flaque, deferlante a sauter. */
public class EncrelinEntity extends BiblioMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_GIFLE = 760, STYLE_GOUTTE = 761, STYLE_ECLAT = 762, STYLE_FLAQUE = 763, STYLE_ONDE = 764, STYLE_FIN = 765;

    public EncrelinEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "encrelin", EncrelinAnims.LENGTH_TICKS, EncrelinAnims.STRIKE_TICKS);
        this.xpReward = 34;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[EncrelinAnims.DEFERLANTE] == 0 && d < 5.0) return EncrelinAnims.DEFERLANTE;
        if (cooldown[EncrelinAnims.CRACHAT] == 0 && d > 3.5 && d < 14.0) return EncrelinAnims.CRACHAT;
        if (cooldown[EncrelinAnims.GIFLE] == 0 && d < 3.4) return EncrelinAnims.GIFLE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == EncrelinAnims.GIFLE ? 30 : anim == EncrelinAnims.CRACHAT ? 90 : 170;
        play("voix", 1.2F);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 14.0F : 1.0F;
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == EncrelinAnims.GIFLE) {
            play("gifle", 1.5F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_GIFLE, local(1.0F, 1.7, 1.1, 0.0), 1.5F, 10, 0, 0.0).facing(getYRot()));
            for (LivingEntity e : cone(level, 3.6, 0.5)) {
                hit(e, 1.1);
                knock(e, position(), 0.6, 0.25);
            }
        } else if (anim == EncrelinAnims.CRACHAT) {
            play("crachat", 1.6F);
            Vec3 from = local(1.0F, 0.6, 1.5, 0.0);
            Vec3 to = target != null ? target.position().add(0, 0.2, 0) : position().add(forward(1.0F).scale(7));
            MobShot.fire(level, this, STYLE_GOUTTE, from, MobShot.lob(from, to, 0.05F, 16), 0.7, 0.05F, 40);
        } else {
            play("deferlante", 2.0F);
            Vec3 at = BiblioMobs.ground(level, position());
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_ONDE, at, 6.0F, 26, 18, 1.1).effects(0.35, 40));
        }
    }

    @Override
    protected double preferredRange() {
        return 3.0;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 1.8F, 46, 0, 0.0));
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FLAQUE, BiblioMobs.ground(level, position()), 1.6F, 60, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, BiblioMobs.ENCRE), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 1.3F, 18, 0, 0.0));
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.POOL, STYLE_FLAQUE, BiblioMobs.ground(level, at), 2.2F, 90, 4, 0.2));
        level.playSound(null, at.x, at.y, at.z, BiblioMobs.snd("encrelin.eclat"), getSoundSource(), 1.3F, 1.0F);
    }
}
