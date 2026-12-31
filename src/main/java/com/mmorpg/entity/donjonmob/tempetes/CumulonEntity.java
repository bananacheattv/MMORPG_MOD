package com.mmorpg.entity.donjonmob.tempetes;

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
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.HashSet;
import java.util.Set;
import java.util.UUID;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/** Nuage d'orage : averse qui englue, foudre annoncee, rafale qui repousse. */
public class CumulonEntity extends FlyingDungeonMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_PLUIE = 960, STYLE_FOUDRE = 961, STYLE_ARC = 962, STYLE_RAFALE = 963, STYLE_ECLAT = 964, STYLE_FIN = 965;
    private final int[] cooldown = new int[8];
    private int orbit = 1;

    public CumulonEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "cumulon", CumulonAnims.LENGTH_TICKS, CumulonAnims.STRIKE_TICKS);
        this.xpReward = 44;
        cooldown[CumulonAnims.PLUIE] = 50;
        cooldown[CumulonAnims.RAFALE] = 80;
    }

    private void play(String name, float volume) {
        sound(TempetesMobs.snd("cumulon." + name), volume, 0.95F + random.nextFloat() * 0.1F);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return TempetesMobs.snd("cumulon.ambiance");
    }

    @Override
    public int getAmbientSoundInterval() {
        return 140;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return TempetesMobs.snd("cumulon.cri");
    }

    @Override
    protected SoundEvent getDeathSound() {
        return TempetesMobs.snd("cumulon.mort");
    }

    @Override
    protected void flight(ServerLevel level) {
        for (int i = 0; i < cooldown.length; i++) if (cooldown[i] > 0) cooldown[i]--;
        LivingEntity t = getTarget();
        if (busy()) return;
        if (t == null || !t.isAlive() || isNoAi()) {
            if (home != null) steer(home.add(0, Math.sin(tickCount * 0.09) * 0.25, 0), 0.02, 0.09);
            return;
        }
        if (random.nextInt(120) == 0) orbit = -orbit;
        double ang = Math.atan2(getZ() - t.getZ(), getX() - t.getX()) + orbit * 0.26;
        steer(t.position().add(Math.cos(ang) * 5.0, 2.4, Math.sin(ang) * 5.0), 0.04, 0.25);
        face(t.position(), 14.0F);
        if (!getSensing().hasLineOfSight(t)) return;
        double d = distanceTo(t);
        if (cooldown[CumulonAnims.RAFALE] == 0 && d < 6.0) startAttack(CumulonAnims.RAFALE, t);
        else if (cooldown[CumulonAnims.PLUIE] == 0 && d < 12.0) startAttack(CumulonAnims.PLUIE, t);
        else if (cooldown[CumulonAnims.FOUDRE] == 0 && d < 14.0) startAttack(CumulonAnims.FOUDRE, t);
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        setDeltaMovement(getDeltaMovement().scale(0.3));
        cooldown[anim] = anim == CumulonAnims.FOUDRE ? 70 : anim == CumulonAnims.PLUIE ? 180 : 160;
        play("voix", 1.6F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        Vec3 at = TempetesMobs.ground(level, target != null ? target.position() : position().add(forward(1.0F).scale(5)));
        if (anim == CumulonAnims.PLUIE) {
            play("pluie", 2.0F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.POOL, STYLE_PLUIE, at, 3.0F, 90, 12, 0.35).effects(0.0, 40));
        } else if (anim == CumulonAnims.FOUDRE) {
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_FOUDRE, at, 2.0F, 24, 14, 1.5).effects(0.5, 20));
        } else {
            play("rafale", 2.2F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_RAFALE, TempetesMobs.ground(level, position()), 7.0F, 26, 18, 0.7).effects(0.7, 0));
        }
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard hazard, int event, int index) {
        if (hazard.style() == STYLE_FOUDRE && event == MobHazard.EV_STRIKE) {
            play("foudre", 2.4F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ARC, hazard.position(), 2.0F, 14, 0, 0.0));
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 2.0F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, TempetesMobs.NUAGE), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 1.1F, 16, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, TempetesMobs.snd("cumulon.eclat"), getSoundSource(), 1.2F, 0.95F + random.nextFloat() * 0.2F);
    }
}
