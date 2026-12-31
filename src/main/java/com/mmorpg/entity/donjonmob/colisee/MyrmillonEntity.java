package com.mmorpg.entity.donjonmob.colisee;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.DungeonMob;
import com.mmorpg.entity.donjonmob.MobHazard;
import com.mmorpg.entity.donjonmob.MobShot;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.MoverType;
import java.util.HashSet;
import java.util.Set;
import java.util.UUID;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/** Myrmillon, lourd : taille du glaive, ruee bouclier en avant, fracas qui souleve une onde. Le bouclier arrete les coups de face. */
public class MyrmillonEntity extends ColiseeMob {
    public static final float RENDER_SCALE = 1.15F;
    public static final int STYLE_TAILLE = 810, STYLE_TRAIT = 811, STYLE_CHOC = 812, STYLE_ONDE = 813, STYLE_FIN = 814;
    private Vec3 dash = Vec3.ZERO;
    private final Set<UUID> rammed = new HashSet<>();

    public MyrmillonEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "myrmillon", MyrmillonAnims.LENGTH_TICKS, MyrmillonAnims.STRIKE_TICKS);
        this.xpReward = 48;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[MyrmillonAnims.FRACAS] == 0 && d < 5.0) return MyrmillonAnims.FRACAS;
        if (cooldown[MyrmillonAnims.RUEE] == 0 && d > 4.0 && d < 11.0) return MyrmillonAnims.RUEE;
        if (cooldown[MyrmillonAnims.TAILLE] == 0 && d < 3.6) return MyrmillonAnims.TAILLE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == MyrmillonAnims.TAILLE ? 34 : anim == MyrmillonAnims.RUEE ? 130 : 190;
        play("voix", 1.6F);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 10.0F : 1.0F;
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == MyrmillonAnims.TAILLE) {
            play("taille", 1.6F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_TAILLE, local(1.0F, 2.0, 1.3, 0.0), 1.6F, 10, 0, 0.0).facing(getYRot()));
            for (LivingEntity e : cone(level, 3.8, 0.45)) {
                hit(e, 1.3);
                knock(e, position(), 0.6, 0.2);
            }
        } else if (anim == MyrmillonAnims.RUEE) {
            play("ruee", 1.8F);
            rammed.clear();
            double d = target != null ? Math.min(9.0, distanceTo(target) + 1.0) : 7.0;
            dash = forward(1.0F).scale(d / 10.0);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_TRAIT, ColiseeMobs.ground(level, position()), (float) d, 34, 0, 0.0).facing(getYRot()));
        } else {
            play("fracas", 2.0F);
            Vec3 at = ColiseeMobs.ground(level, local(1.0F, 1.4, 0.0, -0.3));
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_CHOC, at, 2.8F, 28, 0, 0.0));
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_ONDE, at, 6.5F, 28, 18, 1.2).effects(0.4, 30));
        }
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        int s = strikeTick(anim);
        if (anim != MyrmillonAnims.RUEE || tick <= s || tick > s + 10) return;
        move(MoverType.SELF, new Vec3(dash.x, -0.2, dash.z));
        for (LivingEntity e : around(level, position().add(forward(1.0F).scale(0.8)), 1.5, 2.8)) {
            if (!rammed.add(e.getUUID())) continue;
            hit(e, 1.4);
            knock(e, position(), 1.2, 0.45);
            play("eclat", 1.6F);
        }
    }

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        Vec3 from = source.getSourcePosition();
        if (from != null && !busy() && !isNoAi()) {
            Vec3 d = from.subtract(position()).multiply(1, 0, 1);
            if (d.lengthSqr() > 1e-4 && d.normalize().dot(forward(1.0F)) > 0.5) {
                amount *= 0.4F;
                play("eclat", 1.2F);
            }
        }
        return super.hurtServer(level, source, amount);
    }

    @Override
    protected double preferredRange() {
        return 2.8;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 2.4F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, ColiseeMobs.BRONZE), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }
}
