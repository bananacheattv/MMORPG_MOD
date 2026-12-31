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

/** Gelee corrosive, special : bond ecrasant, crachat gluant qui englue, division en gouttes chercheuses. */
public class GelatideEntity extends LaboMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_CHOC = 640, STYLE_GLU = 641, STYLE_ECLAT = 642, STYLE_FLAQUE = 643, STYLE_GOUTTE = 644, STYLE_DIVISE = 645, STYLE_FIN = 646;

    public GelatideEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "gelatide", GelatideAnims.LENGTH_TICKS, GelatideAnims.STRIKE_TICKS);
        this.xpReward = 32;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[GelatideAnims.DIVISION] == 0 && d < 9.0) return GelatideAnims.DIVISION;
        if (cooldown[GelatideAnims.CRACHAT] == 0 && d > 3.0 && d < 12.0) return GelatideAnims.CRACHAT;
        if (cooldown[GelatideAnims.ECRASEMENT] == 0 && d < 6.0) return GelatideAnims.ECRASEMENT;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == GelatideAnims.ECRASEMENT ? 60 : anim == GelatideAnims.CRACHAT ? 70 : 200;
        play(anim == GelatideAnims.ECRASEMENT ? "bond" : "ambiance", 1.3F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == GelatideAnims.ECRASEMENT) {
            double d = target != null ? Math.min(6.0, distanceTo(target)) : 3.0;
            leap = forward(1.0F).scale(d / 10.0);
        } else if (anim == GelatideAnims.CRACHAT) {
            play("crache", 1.6F);
            Vec3 from = local(1.0F, 1.1, 0.7, 0.0);
            Vec3 to = target != null ? target.position().add(0, target.getBbHeight() * 0.5, 0) : from.add(forward(1.0F).scale(7));
            MobShot.fire(level, this, STYLE_GLU, from, MobShot.lob(from, to, 0.03F, 14), 0.9, 0.03F, 40);
        } else {
            play("divise", 1.8F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_DIVISE, position(), 2.4F, 20, 0, 0.0));
            for (int i = -1; i <= 1; i++) {
                Vec3 dir = forward(1.0F).yRot(i * 0.9F);
                MobShot.fire(level, this, STYLE_GOUTTE, position().add(dir.x, 1.4, dir.z), dir.scale(0.3).add(0, 0.12, 0), 0.6, 0.0F, 60)
                        .homing(target, 0.1F);
            }
        }
    }

    private Vec3 leap = Vec3.ZERO;

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        int s = strikeTick(anim);
        if (anim != GelatideAnims.ECRASEMENT || tick <= s || tick > s + 11) return;
        if (tick <= s + 10) move(MoverType.SELF, new Vec3(leap.x, tick <= s + 5 ? 0.4 : -0.4, leap.z));
        if (tick == s + 11) {
            Vec3 at = LaboMobs.ground(level, position());
            sound(LaboMobs.snd("gelatide.choc"), 1.8F, 1.0F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_CHOC, at, 3.0F, 28, 0, 0.0));
            for (LivingEntity e : around(level, at, 3.0, 2.0)) {
                hit(e, 1.3);
                knock(e, at, 0.8, 0.45);
            }
        }
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 1.0F, 14, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, LaboMobs.snd("gelatide.colle"), getSoundSource(), 1.3F, 0.95F + random.nextFloat() * 0.1F);
        if (shot.style() == STYLE_GLU) {
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.POOL, STYLE_FLAQUE, LaboMobs.ground(level, at), 1.5F, 70, 6, 0.2).effects(0.0, 40));
        }
        if (direct instanceof LivingEntity le && DungeonMob.canHurt(this, le)) le.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 60, 1), this);
    }

    @Override
    protected double preferredRange() {
        return 3.0;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 1.6F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, LaboMobs.ACIDE), getX(), getY() + 0.8, getZ(), 40, 0.5, 0.5, 0.5, 0.12);
    }
}
