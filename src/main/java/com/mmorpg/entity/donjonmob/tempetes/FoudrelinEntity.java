package com.mmorpg.entity.donjonmob.tempetes;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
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

/** Lutin de foudre : griffes, trois eclairs, bond qui le fait surgir derriere sa cible. */
public class FoudrelinEntity extends TempetesMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_GRIFFES = 950, STYLE_TRAIT = 951, STYLE_ECLAT = 952, STYLE_BOND = 953, STYLE_FIN = 954;

    public FoudrelinEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "foudrelin", FoudrelinAnims.LENGTH_TICKS, FoudrelinAnims.STRIKE_TICKS);
        this.xpReward = 48;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[FoudrelinAnims.BOND] == 0 && d > 4.0 && d < 12.0) return FoudrelinAnims.BOND;
        if (cooldown[FoudrelinAnims.ECLAIRS] == 0 && d > 3.5 && d < 13.0) return FoudrelinAnims.ECLAIRS;
        if (cooldown[FoudrelinAnims.GRIFFES] == 0 && d < 3.0) return FoudrelinAnims.GRIFFES;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == FoudrelinAnims.GRIFFES ? 24 : anim == FoudrelinAnims.ECLAIRS ? 80 : 150;
        play("voix", 1.4F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == FoudrelinAnims.GRIFFES) {
            play("griffes", 1.6F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_GRIFFES, local(1.0F, 1.4, 1.0, 0.0), 1.2F, 12, 0, 0.0).facing(getYRot()));
            for (LivingEntity e : cone(level, 3.0, 0.45)) {
                hit(e, 1.2);
                knock(e, position(), 0.5, 0.2);
            }
        } else if (anim == FoudrelinAnims.ECLAIRS) {
            play("eclairs", 1.8F);
            Vec3 from = local(1.0F, 0.8, 1.1, 0.0);
            Vec3 aim = target != null ? target.position().add(0, target.getBbHeight() * 0.55, 0).subtract(from).normalize() : forward(1.0F);
            for (int i = -1; i <= 1; i++) MobShot.fire(level, this, STYLE_TRAIT, from, aim.yRot(i * 0.25F).scale(0.85), 0.55, 0.0F, 30);
        } else {
            play("bond", 1.8F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_BOND, position().add(0, 0.8, 0), 1.4F, 16, 0, 0.0));
            if (target != null) {
                Vec3 back = target.position().add(Vec3.directionFromRotation(0, target.getYRot()).scale(-1.8));
                Vec3 to = TempetesMobs.ground(level, back);
                if (level.noCollision(this, getBoundingBox().move(to.subtract(position())))) teleportTo(to.x, to.y, to.z);
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_BOND, position().add(0, 0.8, 0), 1.4F, 16, 0, 0.0));
                setYRot((float) (Math.atan2(target.getZ() - getZ(), target.getX() - getX()) * 180.0 / Math.PI) - 90.0F);
                yBodyRot = getYRot();
                if (distanceTo(target) < 3.0 && hit(target, 1.4)) knock(target, position(), 0.7, 0.3);
            }
        }
    }

    @Override
    protected double preferredRange() {
        return 4.0;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 1.6F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, TempetesMobs.ECLAIR), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 1.1F, 16, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, TempetesMobs.snd("foudrelin.eclat"), getSoundSource(), 1.2F, 0.95F + random.nextFloat() * 0.2F);
    }
}
