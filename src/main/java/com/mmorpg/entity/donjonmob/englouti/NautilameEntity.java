package com.mmorpg.entity.donjonmob.englouti;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.MobHazard;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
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

/** Nautilame, cuirasse : double taillade, charge en roulant dans sa coquille, jet d'encre qui aveugle et englue. */
public class NautilameEntity extends EngloutiMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_LAMES = 730, STYLE_SILLAGE = 731, STYLE_ENCRE = 732, STYLE_FLAQUE = 733, STYLE_FIN = 734;

    private Vec3 dash = Vec3.ZERO;
    private final Set<UUID> rammed = new HashSet<>();

    public NautilameEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "nautilame", NautilameAnims.LENGTH_TICKS, NautilameAnims.STRIKE_TICKS);
        this.xpReward = 38;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[NautilameAnims.ROULADE] == 0 && d > 4.0 && d < 12.0) return NautilameAnims.ROULADE;
        if (cooldown[NautilameAnims.ENCRE] == 0 && d < 7.0) return NautilameAnims.ENCRE;
        if (cooldown[NautilameAnims.LAMES] == 0 && d < 3.4) return NautilameAnims.LAMES;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == NautilameAnims.LAMES ? 34 : anim == NautilameAnims.ROULADE ? 150 : 220;
        play("claque", 1.3F);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 14.0F : 0.5F;
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == NautilameAnims.LAMES) {
            slash(level, 0);
        } else if (anim == NautilameAnims.ROULADE) {
            play("roulade", 1.9F);
            rammed.clear();
            double d = target != null ? Math.min(11.0, distanceTo(target) + 2.0) : 8.0;
            dash = forward(1.0F).scale(d / 12.0);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_SILLAGE, EngloutiMobs.ground(level, position()), (float) d, 26, 0, 0.0).facing(getYRot()));
        } else {
            play("encre", 1.8F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ENCRE, local(1.0F, 0.9, 0.7, 0.0), 5.0F, 26, 0, 0.0).facing(getYRot()));
            for (LivingEntity e : cone(level, 6.0, 0.75)) {
                hit(e, 0.5);
                e.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 40, 0), this);
            }
            Vec3 at = EngloutiMobs.ground(level, target != null ? target.position() : local(1.0F, 3.5, 0.0, 0.0));
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.POOL, STYLE_FLAQUE, at, 2.0F, 110, 12, 0.25));
        }
    }

    private void slash(ServerLevel level, int side) {
        play("lames", 1.5F);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_LAMES, local(1.0F, 1.8, 0.9, 0.0), 1.5F, 10, side, 0.0).facing(getYRot()));
        for (LivingEntity e : cone(level, 3.4, 0.45)) hit(e, 0.7);
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        int s = strikeTick(anim);
        if (anim == NautilameAnims.LAMES && tick == s + 6) slash(level, 1);
        if (anim != NautilameAnims.ROULADE || tick <= s || tick > s + 12) return;
        move(MoverType.SELF, new Vec3(dash.x, -0.2, dash.z));
        for (LivingEntity e : around(level, position(), 1.4, 2.0)) {
            if (!rammed.add(e.getUUID())) continue;
            hit(e, 1.4);
            knock(e, position(), 1.0, 0.5);
        }
    }

    @Override
    protected double preferredRange() {
        return 2.6;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 2.0F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, EngloutiMobs.NACRE), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }
}
