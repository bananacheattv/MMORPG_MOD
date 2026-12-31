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

import java.util.HashSet;
import java.util.Set;
import java.util.UUID;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/** Roue dentee : coup de poings, roulade qui fauche, engrenages lances. */
public class RouagierEntity extends HorlogeMob {
    public static final float RENDER_SCALE = 1.1F;
    public static final int STYLE_DENTS = 900, STYLE_TRAIT = 901, STYLE_ENGRENAGE = 902, STYLE_ECLAT = 903, STYLE_FIN = 904;

    public RouagierEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "rouagier", RouagierAnims.LENGTH_TICKS, RouagierAnims.STRIKE_TICKS);
        this.xpReward = 52;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[RouagierAnims.ROULADE] == 0 && d > 4.0 && d < 12.0) return RouagierAnims.ROULADE;
        if (cooldown[RouagierAnims.ENGRENAGES] == 0 && d > 3.5 && d < 14.0) return RouagierAnims.ENGRENAGES;
        if (cooldown[RouagierAnims.DENTS] == 0 && d < 3.8) return RouagierAnims.DENTS;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == RouagierAnims.DENTS ? 30 : anim == RouagierAnims.ROULADE ? 140 : 110;
        play("voix", 1.4F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == RouagierAnims.DENTS) {
            play("dents", 1.6F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_DENTS, HorlogeMobs.ground(level, local(1.0F, 1.8, 0.0, 0.0)), 2.0F, 24, 0, 0.0));
            for (LivingEntity e : cone(level, 3.8, 0.45)) {
                hit(e, 1.4);
                knock(e, position(), 0.7, 0.3);
            }
        } else if (anim == RouagierAnims.ROULADE) {
            play("roulade", 1.8F);
            rammed.clear();
            double d = target != null ? Math.min(10.0, distanceTo(target) + 2.0) : 8.0;
            dash = forward(1.0F).scale(d / ROLL);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_TRAIT, HorlogeMobs.ground(level, position()), (float) d, 34, 0, 0.0).facing(getYRot()));
        } else {
            play("engrenages", 1.8F);
            Vec3 from = local(1.0F, 1.2, 1.4, 0.0);
            Vec3 aim = target != null ? target.position().add(0, target.getBbHeight() * 0.5, 0).subtract(from).normalize() : forward(1.0F);
            for (int i = -1; i <= 1; i++) MobShot.fire(level, this, STYLE_ENGRENAGE, from, aim.yRot(i * 0.22F).scale(0.75), 0.7, 0.0F, 34);
        }
    }

    private static final int ROLL = 11;
    private Vec3 dash = Vec3.ZERO;
    private final Set<UUID> rammed = new HashSet<>();

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 10.0F : 1.0F;
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        int s = strikeTick(anim);
        if (anim != RouagierAnims.ROULADE || tick <= s || tick > s + ROLL) return;
        move(MoverType.SELF, new Vec3(dash.x, -0.2, dash.z));
        for (LivingEntity e : around(level, position().add(forward(1.0F).scale(0.8)), 1.6, 2.4)) {
            if (!rammed.add(e.getUUID())) continue;
            hit(e, 1.5);
            knock(e, position(), 1.2, 0.4);
            play("eclat", 1.5F);
        }
    }

    @Override
    protected double preferredRange() {
        return 3.0;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 2.4F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, HorlogeMobs.LAITON), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 1.1F, 16, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, HorlogeMobs.snd("rouagier.eclat"), getSoundSource(), 1.2F, 0.95F + random.nextFloat() * 0.2F);
    }
}
