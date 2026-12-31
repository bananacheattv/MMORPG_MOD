package com.mmorpg.entity.donjonmob.silence;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.FlyingDungeonMob;
import com.mmorpg.entity.donjonmob.MobShot;
import com.mmorpg.entity.donjonmob.MobHazard;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.damagesource.DamageSource;
import org.jspecify.annotations.Nullable;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/** Spectre : murmures chercheurs, plainte en onde, suaire qui englue. */
public class ChuchoteurEntity extends FlyingDungeonMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_AME = 1010, STYLE_ECLAT = 1011, STYLE_PLAINTE = 1012, STYLE_SUAIRE = 1013, STYLE_FIN = 1014;
    private final int[] cooldown = new int[8];
    private int orbit = 1;

    public ChuchoteurEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "chuchoteur", ChuchoteurAnims.LENGTH_TICKS, ChuchoteurAnims.STRIKE_TICKS);
        this.xpReward = 52;
        cooldown[ChuchoteurAnims.PLAINTE] = 60;
        cooldown[ChuchoteurAnims.SUAIRE] = 90;
    }

    private void play(String name, float volume) {
        sound(SilenceMobs.snd("chuchoteur." + name), volume, 0.95F + random.nextFloat() * 0.1F);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return SilenceMobs.snd("chuchoteur.ambiance");
    }

    @Override
    public int getAmbientSoundInterval() {
        return 140;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return SilenceMobs.snd("chuchoteur.cri");
    }

    @Override
    protected SoundEvent getDeathSound() {
        return SilenceMobs.snd("chuchoteur.mort");
    }

    @Override
    protected void flight(ServerLevel level) {
        for (int i = 0; i < cooldown.length; i++) if (cooldown[i] > 0) cooldown[i]--;
        LivingEntity t = getTarget();
        if (busy()) return;
        if (t == null || !t.isAlive() || isNoAi()) {
            if (home != null) steer(home.add(0, Math.sin(tickCount * 0.09) * 0.2, 0), 0.02, 0.09);
            return;
        }
        if (random.nextInt(140) == 0) orbit = -orbit;
        double ang = Math.atan2(getZ() - t.getZ(), getX() - t.getX()) + orbit * 0.22;
        steer(t.position().add(Math.cos(ang) * 6.0, 0.8, Math.sin(ang) * 6.0), 0.035, 0.2);
        face(t.position(), 14.0F);
        if (!getSensing().hasLineOfSight(t)) return;
        double d = distanceTo(t);
        if (cooldown[ChuchoteurAnims.PLAINTE] == 0 && d < 7.5) startAttack(ChuchoteurAnims.PLAINTE, t);
        else if (cooldown[ChuchoteurAnims.SUAIRE] == 0 && d < 12.0) startAttack(ChuchoteurAnims.SUAIRE, t);
        else if (cooldown[ChuchoteurAnims.MURMURES] == 0 && d < 16.0) startAttack(ChuchoteurAnims.MURMURES, t);
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        setDeltaMovement(getDeltaMovement().scale(0.3));
        cooldown[anim] = anim == ChuchoteurAnims.MURMURES ? 60 : anim == ChuchoteurAnims.PLAINTE ? 180 : 200;
        play("voix", 1.6F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == ChuchoteurAnims.MURMURES) {
            play("murmures", 1.8F);
            Vec3 from = local(1.0F, 0.9, 1.6, 0.0);
            Vec3 aim = target != null ? target.position().add(0, target.getBbHeight() * 0.55, 0).subtract(from).normalize() : forward(1.0F);
            for (int i = -2; i <= 2; i++) {
                MobShot s = MobShot.fire(level, this, STYLE_AME, from, aim.yRot(i * 0.35F).scale(0.5), 0.4, 0.0F, 45);
                if (target != null) s.homing(target, 0.04F);
            }
        } else if (anim == ChuchoteurAnims.PLAINTE) {
            play("plainte", 2.4F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_PLAINTE, SilenceMobs.ground(level, position()), 8.0F, 32, 20, 1.0).effects(0.5, 40));
        } else {
            play("suaire", 2.2F);
            Vec3 at = SilenceMobs.ground(level, target != null ? target.position() : position().add(forward(1.0F).scale(6)));
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.POOL, STYLE_SUAIRE, at, 2.8F, 90, 12, 0.4).effects(0.0, 40));
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 2.0F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, SilenceMobs.VOILE), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 1.1F, 16, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, SilenceMobs.snd("chuchoteur.eclat"), getSoundSource(), 1.2F, 0.95F + random.nextFloat() * 0.2F);
    }
}
