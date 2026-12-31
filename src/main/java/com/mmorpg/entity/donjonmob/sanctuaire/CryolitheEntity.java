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

/** Araignee de glace : morsure, jet de givre qui gele le sol, bond sur la proie. */
public class CryolitheEntity extends SanctuaireMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_CROCS = 880, STYLE_JET = 881, STYLE_ECLAT = 882, STYLE_FLAQUE = 883, STYLE_CIBLE = 884, STYLE_CHOC = 885, STYLE_FIN = 886;

    public CryolitheEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "cryolithe", CryolitheAnims.LENGTH_TICKS, CryolitheAnims.STRIKE_TICKS);
        this.xpReward = 40;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[CryolitheAnims.BOND] == 0 && d > 4.0 && d < 11.0) return CryolitheAnims.BOND;
        if (cooldown[CryolitheAnims.JET] == 0 && d > 3.0 && d < 13.0) return CryolitheAnims.JET;
        if (cooldown[CryolitheAnims.CROCS] == 0 && d < 3.0) return CryolitheAnims.CROCS;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == CryolitheAnims.CROCS ? 26 : anim == CryolitheAnims.JET ? 90 : 150;
        play("voix", 1.4F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == CryolitheAnims.CROCS) {
            play("crocs", 1.6F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_CROCS, local(1.0F, 1.6, 0.8, 0.0), 1.1F, 10, 0, 0.0).facing(getYRot()));
            for (LivingEntity e : cone(level, 3.2, 0.5)) {
                if (hit(e, 1.1)) e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 50, 1), this);
                knock(e, position(), 0.4, 0.15);
            }
        } else if (anim == CryolitheAnims.JET) {
            play("jet", 1.6F);
            Vec3 from = local(1.0F, 1.2, 0.8, 0.0);
            Vec3 to = target != null ? target.position().add(0, 0.3, 0) : position().add(forward(1.0F).scale(8));
            MobShot.fire(level, this, STYLE_JET, from, MobShot.lob(from, to, 0.04F, 16), 0.8, 0.04F, 40);
        } else {
            play("bond", 1.8F);
            Vec3 to = target != null ? target.position() : position().add(forward(1.0F).scale(6));
            leap = to.subtract(position()).multiply(1, 0, 1).scale(1.0 / LEAP);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_CIBLE, SanctuaireMobs.ground(level, to), 2.4F, LEAP, 0, 0.0));
        }
    }

    private static final int LEAP = 10;
    private Vec3 leap = Vec3.ZERO;

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        int t = tick - strikeTick(anim);
        if (anim != CryolitheAnims.BOND || t <= 0 || t > LEAP) return;
        move(MoverType.SELF, new Vec3(leap.x, t <= LEAP / 2 ? 0.45 : -0.45, leap.z));
        setDeltaMovement(Vec3.ZERO);
        if (t < LEAP) return;
        play("eclat", 1.8F);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_CHOC, SanctuaireMobs.ground(level, position()), 2.6F, 26, 0, 0.0));
        for (LivingEntity e : around(level, position(), 2.6, 2.0)) {
            hit(e, 1.4);
            knock(e, position(), 0.8, 0.45);
        }
    }

    @Override
    protected double preferredRange() {
        return 2.4;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 2.2F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, SanctuaireMobs.GIVRE), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 1.1F, 16, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, SanctuaireMobs.snd("cryolithe.eclat"), getSoundSource(), 1.2F, 0.95F + random.nextFloat() * 0.2F);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.POOL, STYLE_FLAQUE, SanctuaireMobs.ground(level, at), 2.2F, 80, 6, 0.3).effects(0.0, 30));
    }
}
