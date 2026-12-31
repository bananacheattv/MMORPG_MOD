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

/** Chimere de rat, rapide : morsure des deux tetes, dard empoisonne tire par la queue, charge qui renverse. */
public class ChimeratEntity extends LaboMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_CROCS = 630, STYLE_DARD = 631, STYLE_PIQUE = 632, STYLE_CHARGE = 633, STYLE_FIN = 634;

    public ChimeratEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "chimerat", ChimeratAnims.LENGTH_TICKS, ChimeratAnims.STRIKE_TICKS);
        this.xpReward = 26;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[ChimeratAnims.CHARGE] == 0 && d > 4.0 && d < 10.0) return ChimeratAnims.CHARGE;
        if (cooldown[ChimeratAnims.DARD] == 0 && d > 3.0 && d < 12.0) return ChimeratAnims.DARD;
        if (cooldown[ChimeratAnims.MORSURE] == 0 && d < 2.8) return ChimeratAnims.MORSURE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == ChimeratAnims.MORSURE ? 26 : anim == ChimeratAnims.DARD ? 80 : 130;
        play("couine", 1.3F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == ChimeratAnims.MORSURE) {
            play("morsure", 1.5F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_CROCS, local(1.0F, 1.4, 0.8, 0.0), 1.1F, 10, 0, 0.0));
            for (LivingEntity e : cone(level, 2.8, 0.35)) hit(e, 1.1);
        } else if (anim == ChimeratAnims.DARD) {
            play("dard", 1.5F);
            Vec3 from = local(1.0F, 0.5, 1.6, 0.0);
            Vec3 aim = target != null ? target.position().add(0, target.getBbHeight() * 0.55, 0) : from.add(forward(1.0F).scale(8));
            MobShot.fire(level, this, STYLE_DARD, from, aim.subtract(from).normalize().scale(0.9), 0.9, 0.0F, 26);
        } else {
            play("charge", 1.6F);
            rammed.clear();
            double d = target != null ? Math.min(10.0, distanceTo(target) + 2.0) : 7.0;
            dash = forward(1.0F).scale(d / 10.0);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_CHARGE, LaboMobs.ground(level, position()), (float) d, 22, 0, 0.0).facing(getYRot()));
        }
    }

    private Vec3 dash = Vec3.ZERO;
    private final Set<UUID> rammed = new HashSet<>();

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 16.0F : 0.5F;
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        int s = strikeTick(anim);
        if (anim != ChimeratAnims.CHARGE || tick <= s || tick > s + 10) return;
        move(MoverType.SELF, new Vec3(dash.x, -0.2, dash.z));
        for (LivingEntity e : around(level, position(), 1.3, 1.8)) {
            if (!rammed.add(e.getUUID())) continue;
            hit(e, 1.2);
            knock(e, position(), 1.0, 0.45);
        }
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_PIQUE, at, 0.8F, 12, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, LaboMobs.snd("chimerat.pique"), getSoundSource(), 1.3F, 1.0F);
        if (direct instanceof LivingEntity le && DungeonMob.canHurt(this, le)) le.addEffect(new MobEffectInstance(MobEffects.POISON, 60), this);
    }

    @Override
    protected double preferredRange() {
        return 2.0;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 1.6F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, LaboMobs.SANG), getX(), getY() + 0.8, getZ(), 24, 0.5, 0.5, 0.5, 0.12);
    }
}
