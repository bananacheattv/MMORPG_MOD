package com.mmorpg.entity.donjonmob.horloge;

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

/** Coucou mecanique volant : eventail de lames, pique, cri en onde. */
public class CoucoulameEntity extends FlyingDungeonMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_PLUME = 920, STYLE_ECLAT = 921, STYLE_TRAIT = 922, STYLE_COUCOU = 923, STYLE_FIN = 924;
    private final int[] cooldown = new int[8];
    private int orbit = 1;

    public CoucoulameEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "coucoulame", CoucoulameAnims.LENGTH_TICKS, CoucoulameAnims.STRIKE_TICKS);
        this.xpReward = 40;
        cooldown[CoucoulameAnims.PIQUE] = 60;
        cooldown[CoucoulameAnims.COUCOU] = 40;
    }

    private void play(String name, float volume) {
        sound(HorlogeMobs.snd("coucoulame." + name), volume, 0.95F + random.nextFloat() * 0.1F);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return HorlogeMobs.snd("coucoulame.ambiance");
    }

    @Override
    public int getAmbientSoundInterval() {
        return 140;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return HorlogeMobs.snd("coucoulame.cri");
    }

    @Override
    protected SoundEvent getDeathSound() {
        return HorlogeMobs.snd("coucoulame.mort");
    }

    @Override
    protected void flight(ServerLevel level) {
        for (int i = 0; i < cooldown.length; i++) if (cooldown[i] > 0) cooldown[i]--;
        if (dashTicks > 0) dashTicks--;
        LivingEntity t = getTarget();
        if (busy()) return;
        if (t == null || !t.isAlive() || isNoAi()) {
            if (home != null) steer(home.add(0, Math.sin(tickCount * 0.09) * 0.25, 0), 0.02, 0.09);
            return;
        }
        if (random.nextInt(120) == 0) orbit = -orbit;
        double ang = Math.atan2(getZ() - t.getZ(), getX() - t.getX()) + orbit * 0.26;
        steer(t.position().add(Math.cos(ang) * 5.5, 2.0, Math.sin(ang) * 5.5), 0.04, 0.25);
        face(t.position(), 14.0F);
        if (!getSensing().hasLineOfSight(t)) return;
        double d = distanceTo(t);
        if (cooldown[CoucoulameAnims.COUCOU] == 0 && d < 6.5) startAttack(CoucoulameAnims.COUCOU, t);
        else if (cooldown[CoucoulameAnims.PIQUE] == 0 && d < 12.0) startAttack(CoucoulameAnims.PIQUE, t);
        else if (cooldown[CoucoulameAnims.PLUMES] == 0 && d < 14.0) startAttack(CoucoulameAnims.PLUMES, t);
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        setDeltaMovement(getDeltaMovement().scale(0.3));
        cooldown[anim] = anim == CoucoulameAnims.PLUMES ? 60 : anim == CoucoulameAnims.PIQUE ? 130 : 190;
        play("voix", 1.6F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == CoucoulameAnims.PLUMES) {
            play("plumes", 1.6F);
            Vec3 from = local(1.0F, 0.6, 0.9, 0.0);
            Vec3 aim = target != null ? target.position().add(0, target.getBbHeight() * 0.55, 0).subtract(from).normalize() : forward(1.0F);
            for (int i = -2; i <= 2; i++) MobShot.fire(level, this, STYLE_PLUME, from, aim.yRot(i * 0.18F).scale(0.8), 0.5, 0.0F, 32);
        } else if (anim == CoucoulameAnims.PIQUE) {
            play("pique", 1.8F);
            Vec3 to = target != null ? target.position().add(0, 0.6, 0) : position().add(forward(1.0F).scale(6)).add(0, -1.5, 0);
            Vec3 d = to.subtract(position());
            dive = d.scale(1.0 / DIVE);
            bitten = false;
            dashTicks = DIVE;
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_TRAIT, position().add(0, 0.6, 0), (float) d.horizontalDistance(), 20, 0, 0.0).facing(getYRot()));
        } else {
            play("coucou", 2.4F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_COUCOU, HorlogeMobs.ground(level, position()), 7.0F, 28, 20, 0.9).effects(0.5, 30));
        }
    }

    private static final int DIVE = 9;
    private Vec3 dive = Vec3.ZERO;
    private boolean bitten;

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        int t = tick - strikeTick(anim);
        if (anim != CoucoulameAnims.PIQUE || t <= 0 || t > DIVE) return;
        setDeltaMovement(dive);
        if (bitten) return;
        for (LivingEntity e : around(level, position(), 1.3, 1.6)) {
            bitten = true;
            hit(e, 1.3);
            knock(e, position(), 0.8, 0.3);
            play("eclat", 1.5F);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 1.8F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, HorlogeMobs.ROUGE), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 1.1F, 16, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, HorlogeMobs.snd("coucoulame.eclat"), getSoundSource(), 1.2F, 0.95F + random.nextFloat() * 0.2F);
    }
}
