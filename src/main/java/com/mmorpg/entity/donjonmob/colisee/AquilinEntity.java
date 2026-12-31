package com.mmorpg.entity.donjonmob.colisee;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.DungeonMob;
import com.mmorpg.entity.donjonmob.MobHazard;
import com.mmorpg.entity.donjonmob.MobShot;
import com.mmorpg.entity.donjonmob.FlyingDungeonMob;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.MoverType;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/** Aquilin, volant : pique des serres, eventail de plumes, coup de vent qui repousse. */
public class AquilinEntity extends FlyingDungeonMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_SERRES = 840, STYLE_PLUME = 841, STYLE_ECLAT = 842, STYLE_VENT = 843, STYLE_FIN = 844;
    private final int[] cooldown = new int[8];
    private int orbit = 1;
    private Vec3 dive = Vec3.ZERO;
    private boolean struck;

    public AquilinEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "aquilin", AquilinAnims.LENGTH_TICKS, AquilinAnims.STRIKE_TICKS);
        this.xpReward = 36;
        cooldown[AquilinAnims.SERRES] = 30;
        cooldown[AquilinAnims.TEMPETE] = 90;
    }

    private void play(String name, float volume) {
        sound(ColiseeMobs.snd("aquilin." + name), volume, 0.95F + random.nextFloat() * 0.1F);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return ColiseeMobs.snd("aquilin.ambiance");
    }

    @Override
    public int getAmbientSoundInterval() {
        return 140;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ColiseeMobs.snd("aquilin.cri");
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ColiseeMobs.snd("aquilin.mort");
    }

    /** Vol en orbite autour de la proie ; renvoie la proie quand on peut attaquer. */
    private @Nullable LivingEntity hover(double radius, double height) {
        for (int i = 0; i < cooldown.length; i++) if (cooldown[i] > 0) cooldown[i]--;
        LivingEntity t = getTarget();
        if (busy()) return null;
        if (t == null || !t.isAlive() || isNoAi()) {
            if (home != null) steer(home.add(0, Math.sin(tickCount * 0.06) * 0.2, 0), 0.02, 0.08);
            return null;
        }
        if (random.nextInt(140) == 0) orbit = -orbit;
        double ang = Math.atan2(getZ() - t.getZ(), getX() - t.getX()) + orbit * 0.25;
        steer(t.position().add(Math.cos(ang) * radius, height, Math.sin(ang) * radius), 0.035, 0.22);
        face(t.position(), 12.0F);
        return getSensing().hasLineOfSight(t) ? t : null;
    }

    @Override
    protected void flight(ServerLevel level) {
        LivingEntity t = hover(6.0, 2.2);
        if (t == null) return;
        double d = distanceTo(t);
        if (cooldown[AquilinAnims.TEMPETE] == 0 && d < 7.0) startAttack(AquilinAnims.TEMPETE, t);
        else if (cooldown[AquilinAnims.SERRES] == 0 && d < 12.0) startAttack(AquilinAnims.SERRES, t);
        else if (cooldown[AquilinAnims.PLUMES] == 0 && d < 14.0) startAttack(AquilinAnims.PLUMES, t);
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        setDeltaMovement(getDeltaMovement().scale(0.3));
        cooldown[anim] = anim == AquilinAnims.SERRES ? 100 : anim == AquilinAnims.PLUMES ? 70 : 220;
        play("voix", 1.6F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == AquilinAnims.SERRES) {
            play("serres", 1.7F);
            struck = false;
            Vec3 to = target != null ? target.position().add(0, 0.6, 0) : position().add(forward(1.0F).scale(5));
            dive = to.subtract(position()).scale(1.0 / 6.0);
            dashTicks = 7;
        } else if (anim == AquilinAnims.PLUMES) {
            play("plumes", 1.6F);
            Vec3 from = local(1.0F, 1.0, 0.8, 0.0);
            Vec3 aim = target != null ? target.position().add(0, target.getBbHeight() * 0.55, 0).subtract(from).normalize() : forward(1.0F);
            for (int i = -3; i <= 3; i++) MobShot.fire(level, this, STYLE_PLUME, from, aim.yRot(i * 0.17F).scale(0.75), 0.4, 0.0F, 32);
        } else {
            play("tempete", 2.2F);
            Vec3 at = ColiseeMobs.ground(level, position());
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_VENT, at, 7.5F, 30, 22, 0.9).effects(0.7, 20));
        }
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        int t = tick - strikeTick(anim);
        if (dashTicks > 0) dashTicks--;
        if (anim != AquilinAnims.SERRES || t <= 0 || t > 6) return;
        move(MoverType.SELF, dive);
        if (struck) return;
        for (LivingEntity e : around(level, position(), 1.7, 2.0)) {
            struck = true;
            hit(e, 1.4);
            knock(e, position().subtract(dive), 0.7, 0.35);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_SERRES, e.position().add(0, 1.0, 0), 1.3F, 10, 1, 0.0).facing(getYRot()));
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 1.8F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, ColiseeMobs.MARBRE), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 1.1F, 16, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, ColiseeMobs.snd("aquilin.eclat"), getSoundSource(), 1.2F, 0.95F + random.nextFloat() * 0.2F);
    }
}
