package com.mmorpg.entity.donjonmob.biblio;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.DungeonMob;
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

/** Plumacier, rapide : estoc de la pointe, rature (ruee tournoyante), couronne de plumes. */
public class PlumacierEntity extends BiblioMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_ESTOC = 780, STYLE_PENNE = 781, STYLE_ECLAT = 782, STYLE_TRAIT = 783, STYLE_COURONNE = 784, STYLE_FIN = 785;
    private Vec3 dash = Vec3.ZERO;
    private final Set<UUID> rammed = new HashSet<>();

    public PlumacierEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "plumacier", PlumacierAnims.LENGTH_TICKS, PlumacierAnims.STRIKE_TICKS);
        this.xpReward = 30;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[PlumacierAnims.CALLIGRAPHIE] == 0 && d < 7.0) return PlumacierAnims.CALLIGRAPHIE;
        if (cooldown[PlumacierAnims.RATURE] == 0 && d > 3.5 && d < 10.0) return PlumacierAnims.RATURE;
        if (cooldown[PlumacierAnims.ESTOC] == 0 && d < 3.2) return PlumacierAnims.ESTOC;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == PlumacierAnims.ESTOC ? 24 : anim == PlumacierAnims.RATURE ? 110 : 180;
        play("voix", 1.2F);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 18.0F : 1.0F;
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == PlumacierAnims.ESTOC) {
            play("estoc", 1.4F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ESTOC, local(1.0F, 1.8, 0.9, 0.0), 1.2F, 10, 0, 0.0).facing(getYRot()));
            for (LivingEntity e : cone(level, 3.4, 0.7)) {
                hit(e, 1.0);
                knock(e, position(), 0.3, 0.15);
            }
        } else if (anim == PlumacierAnims.RATURE) {
            play("rature", 1.7F);
            rammed.clear();
            double d = target != null ? Math.min(9.0, distanceTo(target) + 1.5) : 7.0;
            dash = forward(1.0F).scale(d / 9.0);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_TRAIT, BiblioMobs.ground(level, position()), (float) d, 34, 0, 0.0).facing(getYRot()));
        } else {
            play("calligraphie", 2.0F);
            Vec3 from = local(1.0F, 0.0, 1.5, 0.0);
            for (int i = 0; i < 12; i++) MobShot.fire(level, this, STYLE_PENNE, from, forward(1.0F).yRot(i * (float) (Math.PI / 6)).scale(0.55), 0.6, 0.0F, 22);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_COURONNE, from, 1.6F, 14, 0, 0.0));
        }
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        int s = strikeTick(anim);
        if (anim != PlumacierAnims.RATURE || tick <= s || tick > s + 9) return;
        move(MoverType.SELF, new Vec3(dash.x, tick <= s + 4 ? 0.15 : -0.3, dash.z));
        for (LivingEntity e : around(level, position(), 1.4, 2.5)) {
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
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 1.6F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, BiblioMobs.PLUME), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 1.1F, 16, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, BiblioMobs.snd("plumacier.eclat"), getSoundSource(), 1.2F, 0.95F + random.nextFloat() * 0.2F);
        
    }

}
