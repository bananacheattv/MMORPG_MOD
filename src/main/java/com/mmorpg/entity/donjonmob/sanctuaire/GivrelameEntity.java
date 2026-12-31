package com.mmorpg.entity.donjonmob.sanctuaire;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.DungeonMob;
import com.mmorpg.entity.donjonmob.FlyingDungeonMob;
import com.mmorpg.entity.donjonmob.MobHazard;
import com.mmorpg.entity.donjonmob.MobShot;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.damagesource.DamageSource;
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

/** Chevalier de givre : taille, percee (ruee lame en avant), crocs de glace plantes du sol. */
public class GivrelameEntity extends SanctuaireMob {
    public static final float RENDER_SCALE = 1.1F;
    public static final int STYLE_TAILLE = 850, STYLE_TRAIT = 851, STYLE_CROCS = 852, STYLE_PIC = 853, STYLE_ECLAT = 854, STYLE_FIN = 855;

    public GivrelameEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "givrelame", GivrelameAnims.LENGTH_TICKS, GivrelameAnims.STRIKE_TICKS);
        this.xpReward = 50;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[GivrelameAnims.CROCS] == 0 && d > 2.5 && d < 9.0) return GivrelameAnims.CROCS;
        if (cooldown[GivrelameAnims.PERCEE] == 0 && d > 4.0 && d < 11.0) return GivrelameAnims.PERCEE;
        if (cooldown[GivrelameAnims.TAILLE] == 0 && d < 3.8) return GivrelameAnims.TAILLE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == GivrelameAnims.TAILLE ? 30 : anim == GivrelameAnims.PERCEE ? 130 : 170;
        play("voix", 1.4F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == GivrelameAnims.TAILLE) {
            play("taille", 1.6F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_TAILLE, local(1.0F, 2.0, 1.3, 0.0), 1.7F, 10, 1, 0.0).facing(getYRot()));
            for (LivingEntity e : cone(level, 4.0, 0.45)) {
                hit(e, 1.3);
                knock(e, position(), 0.6, 0.2);
            }
        } else if (anim == GivrelameAnims.PERCEE) {
            play("percee", 1.8F);
            rammed.clear();
            double d = target != null ? Math.min(9.0, distanceTo(target) + 1.0) : 7.0;
            dash = forward(1.0F).scale(d / 9.0);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_TRAIT, SanctuaireMobs.ground(level, position()), (float) d, 34, 0, 0.0).facing(getYRot()));
        } else {
            play("crocs", 2.0F);
            Vec3 at = SanctuaireMobs.ground(level, local(1.0F, 1.5, 0.0, 0.0));
            for (int i = -1; i <= 1; i++)
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.LINE, STYLE_CROCS, at, 9.0F, 30, 3, 1.1).effects(0.45, 40).facing(getYRot() + i * 26.0F));
        }
    }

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
        if (anim != GivrelameAnims.PERCEE || tick <= s || tick > s + 9) return;
        move(MoverType.SELF, new Vec3(dash.x, -0.2, dash.z));
        for (LivingEntity e : around(level, position().add(forward(1.0F).scale(1.0)), 1.5, 2.8)) {
            if (!rammed.add(e.getUUID())) continue;
            hit(e, 1.4);
            knock(e, position(), 1.0, 0.35);
            play("eclat", 1.5F);
        }
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard hazard, int event, int index) {
        if (hazard.style() == STYLE_CROCS && event == MobHazard.EV_STRIKE) {
            Vec3 at = hazard.linePoint(index);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_PIC, at, 0.8F, 26, 0, 0.0));
        }
    }

    @Override
    protected double preferredRange() {
        return 3.0;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 2.4F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, SanctuaireMobs.GIVRE), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 1.1F, 16, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, SanctuaireMobs.snd("givrelame.eclat"), getSoundSource(), 1.2F, 0.95F + random.nextFloat() * 0.2F);
    }
}
