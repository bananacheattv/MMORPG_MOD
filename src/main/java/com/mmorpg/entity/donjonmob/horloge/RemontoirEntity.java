package com.mmorpg.entity.donjonmob.horloge;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.MobHazard;
import com.mmorpg.entity.donjonmob.MobShot;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/** Soldat a cle : baionnette, coup de mousquet, bond sur ressort. */
public class RemontoirEntity extends HorlogeMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_ESTOC = 930, STYLE_BALLE = 931, STYLE_ECLAT = 932, STYLE_CIBLE = 933, STYLE_CHOC = 934, STYLE_FEU = 935, STYLE_FIN = 936;

    public RemontoirEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "remontoir", RemontoirAnims.LENGTH_TICKS, RemontoirAnims.STRIKE_TICKS);
        this.xpReward = 44;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[RemontoirAnims.RESSORT] == 0 && d > 4.0 && d < 11.0) return RemontoirAnims.RESSORT;
        if (cooldown[RemontoirAnims.SALVE] == 0 && d > 3.0 && d < 16.0) return RemontoirAnims.SALVE;
        if (cooldown[RemontoirAnims.BAIONNETTE] == 0 && d < 3.6) return RemontoirAnims.BAIONNETTE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == RemontoirAnims.BAIONNETTE ? 30 : anim == RemontoirAnims.SALVE ? 70 : 190;
        play("voix", 1.4F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == RemontoirAnims.BAIONNETTE) {
            play("baionnette", 1.6F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ESTOC, local(1.0F, 2.0, 1.2, 0.0), 1.0F, 10, 0, 0.0).facing(getYRot()));
            for (LivingEntity e : cone(level, 3.8, 0.7)) {
                hit(e, 1.2);
                knock(e, position(), 0.8, 0.2);
            }
        } else if (anim == RemontoirAnims.SALVE) {
            play("salve", 2.2F);
            Vec3 from = local(1.0F, 1.6, 1.6, 0.2);
            Vec3 aim = target != null ? target.position().add(0, target.getBbHeight() * 0.55, 0).subtract(from).normalize() : forward(1.0F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FEU, from, 0.9F, 14, 0, 0.0));
            MobShot.fire(level, this, STYLE_BALLE, from, aim.scale(1.4), 1.3, 0.0F, 30);
        } else {
            play("ressort", 2.0F);
            Vec3 to = target != null ? target.position() : position().add(forward(1.0F).scale(6));
            leap = to.subtract(position()).multiply(1, 0, 1).scale(1.0 / LEAP);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_CIBLE, HorlogeMobs.ground(level, to), 2.6F, LEAP, 0, 0.0));
        }
    }

    private static final int LEAP = 9;
    private Vec3 leap = Vec3.ZERO;

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        int t = tick - strikeTick(anim);
        if (anim != RemontoirAnims.RESSORT || t <= 0 || t > LEAP) return;
        move(MoverType.SELF, new Vec3(leap.x, t <= LEAP / 2 ? 0.55 : -0.55, leap.z));
        setDeltaMovement(Vec3.ZERO);
        if (t < LEAP) return;
        play("eclat", 1.8F);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_CHOC, HorlogeMobs.ground(level, position()), 2.8F, 26, 0, 0.0));
        for (LivingEntity e : around(level, position(), 2.8, 2.2)) {
            hit(e, 1.4);
            knock(e, position(), 0.9, 0.45);
        }
    }

    @Override
    protected double preferredRange() {
        return 7.0;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 2.2F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, HorlogeMobs.ROUGE), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 1.1F, 16, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, HorlogeMobs.snd("remontoir.eclat"), getSoundSource(), 1.2F, 0.95F + random.nextFloat() * 0.2F);
    }
}
