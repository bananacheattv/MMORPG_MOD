package com.mmorpg.entity.donjonmob.forteresse;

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

/** Diablotin, rapide : double estoc du trident, boule de feu, bond aile sur sa proie. */
public class DiablotinEntity extends ForteresseMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_ESTOC = 650, STYLE_BOULE = 651, STYLE_ECLAT = 652, STYLE_CHOC = 653, STYLE_FIN = 654;

    public DiablotinEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "diablotin", DiablotinAnims.LENGTH_TICKS, DiablotinAnims.STRIKE_TICKS);
        this.xpReward = 24;
    }

    private Vec3 leap = Vec3.ZERO;

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[DiablotinAnims.BOND] == 0 && d > 3.5 && d < 9.0) return DiablotinAnims.BOND;
        if (cooldown[DiablotinAnims.BOULE] == 0 && d > 3.0 && d < 13.0) return DiablotinAnims.BOULE;
        if (cooldown[DiablotinAnims.TRIDENT] == 0 && d < 3.0) return DiablotinAnims.TRIDENT;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == DiablotinAnims.TRIDENT ? 26 : anim == DiablotinAnims.BOULE ? 80 : 130;
        play("rire", 1.3F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == DiablotinAnims.TRIDENT) {
            stab(level);
        } else if (anim == DiablotinAnims.BOULE) {
            play("boule", 1.5F);
            Vec3 from = local(1.0F, 0.8, 1.3, -0.3);
            Vec3 aim = target != null ? target.position().add(0, target.getBbHeight() * 0.55, 0) : from.add(forward(1.0F).scale(8));
            MobShot.fire(level, this, STYLE_BOULE, from, aim.subtract(from).normalize().scale(0.8), 0.9, 0.0F, 30);
        } else {
            play("bond", 1.5F);
            double d = target != null ? Math.min(9.0, distanceTo(target)) : 5.0;
            leap = forward(1.0F).scale(Math.max(0.0, d - 1.1) / 8.0);
        }
    }

    private void stab(ServerLevel level) {
        play("estoc", 1.4F);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ESTOC, local(1.0F, 1.0, 0.9, 0.2), 2.0F, 9, 0, 0.0).facing(getYRot()));
        for (LivingEntity e : cone(level, 3.0, 0.6)) hit(e, 0.65);
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        int s = strikeTick(anim);
        if (anim == DiablotinAnims.TRIDENT && tick == s + 5) stab(level);
        if (anim != DiablotinAnims.BOND || tick <= s || tick > s + 10) return;
        if (tick <= s + 8) move(MoverType.SELF, new Vec3(leap.x, tick <= s + 4 ? 0.4 : -0.4, leap.z));
        if (tick == s + 9) {
            Vec3 at = ForteresseMobs.ground(level, position());
            sound(ForteresseMobs.snd("diablotin.eclat"), 1.5F, 1.1F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_CHOC, at, 2.0F, 22, 0, 0.0));
            for (LivingEntity e : around(level, at, 2.0, 2.0)) {
                hit(e, 1.1);
                knock(e, at, 0.6, 0.35);
            }
        }
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 1.2F, 18, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, ForteresseMobs.snd("diablotin.eclat"), getSoundSource(), 1.3F, 1.0F);
        if (direct instanceof LivingEntity le && DungeonMob.canHurt(this, le)) le.igniteForSeconds(3.0F);
    }

    @Override
    protected double preferredRange() {
        return 2.0;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 1.6F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, ForteresseMobs.FEU), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }
}
