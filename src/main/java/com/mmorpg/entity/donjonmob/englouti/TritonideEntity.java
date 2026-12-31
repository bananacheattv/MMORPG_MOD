package com.mmorpg.entity.donjonmob.englouti;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.DungeonMob;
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

/** Tritonide, lanceur : estoc du trident, trait d'eau a distance, lame de fond en ligne droite. */
public class TritonideEntity extends EngloutiMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_ESTOC = 710, STYLE_TRAIT = 711, STYLE_ECLAT = 712, STYLE_MAREE = 713, STYLE_FIN = 714;

    public TritonideEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "tritonide", TritonideAnims.LENGTH_TICKS, TritonideAnims.STRIKE_TICKS);
        this.xpReward = 34;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[TritonideAnims.MAREE] == 0 && d > 2.5 && d < 10.0) return TritonideAnims.MAREE;
        if (cooldown[TritonideAnims.HARPON] == 0 && d > 4.0 && d < 15.0) return TritonideAnims.HARPON;
        if (cooldown[TritonideAnims.ESTOC] == 0 && d < 3.4) return TritonideAnims.ESTOC;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == TritonideAnims.ESTOC ? 30 : anim == TritonideAnims.HARPON ? 70 : 170;
        play("gronde", 1.2F);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 14.0F : 1.0F;
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == TritonideAnims.ESTOC) {
            play("estoc", 1.4F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ESTOC, local(1.0F, 1.9, 1.2, 0.2), 1.4F, 10, 0, 0.0).facing(getYRot()));
            for (LivingEntity e : cone(level, 3.6, 0.7)) {
                hit(e, 1.1);
                knock(e, position(), 0.4, 0.2);
            }
        } else if (anim == TritonideAnims.HARPON) {
            play("harpon", 1.6F);
            Vec3 from = local(1.0F, 1.0, 2.1, 0.4);
            Vec3 aim = target != null ? target.position().add(0, target.getBbHeight() * 0.55, 0) : from.add(forward(1.0F).scale(8));
            MobShot.fire(level, this, STYLE_TRAIT, from, aim.subtract(from).normalize().scale(1.0), 1.0, 0.0F, 30);
        } else {
            play("maree", 2.0F);
            Vec3 at = EngloutiMobs.ground(level, local(1.0F, 1.2, 0.0, 0.0));
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.LINE, STYLE_MAREE, at, 10.0F, 24, 2, 1.1).effects(0.55, 30).facing(getYRot()));
        }
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 1.3F, 18, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, EngloutiMobs.snd("tritonide.eclat"), getSoundSource(), 1.3F, 1.0F);
        if (direct instanceof LivingEntity le && DungeonMob.canHurt(this, le)) knock(le, position(), 0.5, 0.2);
    }

    @Override
    protected double preferredRange() {
        return 3.0;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 1.8F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, EngloutiMobs.CYAN), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }
}
