package com.mmorpg.entity.donjonmob.englouti;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.FlyingDungeonMob;
import com.mmorpg.entity.donjonmob.MobHazard;
import com.mmorpg.entity.donjonmob.MobShot;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/** Medusel, volante : flotte autour de sa proie, cingle de ses tentacules, lache des bulles chercheuses, appelle la foudre. */
public class MeduselEntity extends FlyingDungeonMob {
    public static final float RENDER_SCALE = 0.9F;
    public static final int STYLE_FOUET = 720, STYLE_BULLE = 721, STYLE_ECLAT = 722, STYLE_FOUDRE = 723, STYLE_FIN = 724;
    private final int[] cooldown = {0, 0, 40, 30, 80, 0, 0, 0};
    private int orbit = 1;

    public MeduselEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "medusel", MeduselAnims.LENGTH_TICKS, MeduselAnims.STRIKE_TICKS);
        this.xpReward = 30;
    }

    private void play(String name, float volume) {
        sound(EngloutiMobs.snd("medusel." + name), volume, 0.95F + random.nextFloat() * 0.1F);
    }

    @Override
    protected void flight(ServerLevel level) {
        for (int i = 0; i < cooldown.length; i++) if (cooldown[i] > 0) cooldown[i]--;
        LivingEntity t = getTarget();
        if (busy()) return;
        if (t == null || !t.isAlive() || isNoAi()) {
            if (home != null) steer(home.add(0, Math.sin(tickCount * 0.06) * 0.2, 0), 0.02, 0.08);
            return;
        }
        if (random.nextInt(140) == 0) orbit = -orbit;
        double d = distanceTo(t), radius = cooldown[MeduselAnims.FOUET] == 0 ? 2.0 : 4.5;
        double ang = Math.atan2(getZ() - t.getZ(), getX() - t.getX()) + orbit * 0.25;
        steer(t.position().add(Math.cos(ang) * radius, 1.0, Math.sin(ang) * radius), 0.035, 0.22);
        face(t.position(), 12.0F);
        if (!getSensing().hasLineOfSight(t)) return;
        if (cooldown[MeduselAnims.FOUDRE] == 0 && d < 10.0) startAttack(MeduselAnims.FOUDRE, t);
        else if (cooldown[MeduselAnims.FOUET] == 0 && d < 3.5) startAttack(MeduselAnims.FOUET, t);
        else if (cooldown[MeduselAnims.BULLES] == 0 && d < 14.0) startAttack(MeduselAnims.BULLES, t);
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        setDeltaMovement(getDeltaMovement().scale(0.3));
        cooldown[anim] = anim == MeduselAnims.FOUET ? 50 : anim == MeduselAnims.BULLES ? 90 : 190;
        play("chant", 1.2F);
        if (anim == MeduselAnims.FOUDRE) {
            Vec3 at = EngloutiMobs.ground(level, target.position());
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_FOUDRE, at, 1.8F, strikeTick(anim) + 24, strikeTick(anim) + 10, 1.2).effects(0.35, 30));
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == MeduselAnims.FOUET) {
            play("fouet", 1.5F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FOUET, local(1.0F, 1.6, 0.7, 0.0), 1.4F, 10, 0, 0.0).facing(getYRot()));
            for (LivingEntity e : around(level, position().add(forward(1.0F).scale(1.5)), 2.0, 2.5)) {
                hit(e, 0.9);
                knock(e, position(), 0.5, 0.25);
            }
        } else if (anim == MeduselAnims.BULLES) {
            play("bulles", 1.5F);
            Vec3 f = forward(1.0F);
            for (int i = -1; i <= 1; i++) {
                Vec3 from = local(1.0F, 0.8, 1.0, i * 0.6);
                Vec3 v = f.yRot(i * 0.7F).scale(0.24).add(0, 0.1, 0);
                MobShot.fire(level, this, STYLE_BULLE, from, v, 0.55, 0.0F, 90).homing(target, 0.07F);
            }
        }
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard hazard, int event, int index) {
        if (event == MobHazard.EV_STRIKE && hazard.style() == STYLE_FOUDRE)
            level.playSound(null, hazard.getX(), hazard.getY(), hazard.getZ(), EngloutiMobs.snd("medusel.foudre"), getSoundSource(), 1.8F, 1.0F);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 1.0F, 14, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, EngloutiMobs.snd("medusel.eclat"), getSoundSource(), 1.1F, 0.95F + random.nextFloat() * 0.2F);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return EngloutiMobs.snd("medusel.ambiance");
    }

    @Override
    public int getAmbientSoundInterval() {
        return 140;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return EngloutiMobs.snd("medusel.cri");
    }

    @Override
    protected SoundEvent getDeathSound() {
        return EngloutiMobs.snd("medusel.mort");
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 1.8F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, EngloutiMobs.VIOLET), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }
}
