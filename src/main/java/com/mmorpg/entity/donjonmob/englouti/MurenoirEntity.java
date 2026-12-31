package com.mmorpg.entity.donjonmob.englouti;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.MobHazard;
import net.minecraft.server.level.ServerLevel;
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

/** Murenoir, rapide : morsure, ruee a travers sa proie, decharge electrique circulaire. */
public class MurenoirEntity extends EngloutiMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_MORSURE = 700, STYLE_SILLAGE = 701, STYLE_ARC = 702, STYLE_ONDE = 703, STYLE_FIN = 704;

    private Vec3 dash = Vec3.ZERO;
    private final Set<UUID> rammed = new HashSet<>();

    public MurenoirEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "murenoir", MurenoirAnims.LENGTH_TICKS, MurenoirAnims.STRIKE_TICKS);
        this.xpReward = 30;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[MurenoirAnims.DECHARGE] == 0 && d < 4.0) return MurenoirAnims.DECHARGE;
        if (cooldown[MurenoirAnims.RUEE] == 0 && d > 3.5 && d < 10.0) return MurenoirAnims.RUEE;
        if (cooldown[MurenoirAnims.MORSURE] == 0 && d < 3.2) return MurenoirAnims.MORSURE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == MurenoirAnims.MORSURE ? 24 : anim == MurenoirAnims.RUEE ? 110 : 170;
        play("siffle", 1.3F);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 16.0F : 1.0F;
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == MurenoirAnims.MORSURE) {
            play("morsure", 1.5F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_MORSURE, local(1.0F, 1.7, 0.9, 0.0), 1.2F, 10, 0, 0.0).facing(getYRot()));
            for (LivingEntity e : cone(level, 3.2, 0.6)) hit(e, 1.0);
        } else if (anim == MurenoirAnims.RUEE) {
            play("ruee", 1.7F);
            rammed.clear();
            double d = target != null ? Math.min(9.0, distanceTo(target) + 1.5) : 7.0;
            dash = forward(1.0F).scale(d / 9.0);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_SILLAGE, EngloutiMobs.ground(level, position()), (float) d, 24, 0, 0.0).facing(getYRot()));
        } else {
            play("decharge", 2.0F);
            Vec3 at = EngloutiMobs.ground(level, position());
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ARC, at, 2.0F, 14, 0, 0.0));
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_ONDE, at, 5.0F, 22, 14, 0.9).effects(0.3, 40));
        }
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        int s = strikeTick(anim);
        if (anim != MurenoirAnims.RUEE || tick <= s || tick > s + 9) return;
        move(MoverType.SELF, new Vec3(dash.x, tick <= s + 4 ? 0.2 : -0.3, dash.z));
        for (LivingEntity e : around(level, position(), 1.4, 2.0)) {
            if (!rammed.add(e.getUUID())) continue;
            hit(e, 1.2);
            knock(e, position(), 0.7, 0.3);
        }
    }

    @Override
    protected double preferredRange() {
        return 2.4;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 1.8F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, EngloutiMobs.CYAN), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }
}
