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

/** Aurorine, volant : eventail de lueurs, colonne de lumiere sous la proie, voile d'aurore qui repousse. */
public class AurorineEntity extends FlyingDungeonMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_LUEUR = 860, STYLE_ECLAT = 861, STYLE_COLONNE = 862, STYLE_VOILE = 863, STYLE_FIN = 864;
    private final int[] cooldown = new int[8];
    private int orbit = 1;

    public AurorineEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "aurorine", AurorineAnims.LENGTH_TICKS, AurorineAnims.STRIKE_TICKS);
        this.xpReward = 38;
        cooldown[AurorineAnims.COLONNE] = 60;
        cooldown[AurorineAnims.VOILE] = 40;
    }

    private void play(String name, float volume) {
        sound(SanctuaireMobs.snd("aurorine." + name), volume, 0.95F + random.nextFloat() * 0.1F);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return SanctuaireMobs.snd("aurorine.ambiance");
    }

    @Override
    public int getAmbientSoundInterval() {
        return 140;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return SanctuaireMobs.snd("aurorine.cri");
    }

    @Override
    protected SoundEvent getDeathSound() {
        return SanctuaireMobs.snd("aurorine.mort");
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
        double ang = Math.atan2(getZ() - t.getZ(), getX() - t.getX()) + orbit * 0.22;
        steer(t.position().add(Math.cos(ang) * 6.5, 1.8, Math.sin(ang) * 6.5), 0.03, 0.2);
        face(t.position(), 12.0F);
        if (!getSensing().hasLineOfSight(t)) return;
        double d = distanceTo(t);
        if (cooldown[AurorineAnims.VOILE] == 0 && d < 6.0) startAttack(AurorineAnims.VOILE, t);
        else if (cooldown[AurorineAnims.COLONNE] == 0 && d < 14.0) startAttack(AurorineAnims.COLONNE, t);
        else if (cooldown[AurorineAnims.LUEURS] == 0 && d < 14.0) startAttack(AurorineAnims.LUEURS, t);
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        setDeltaMovement(getDeltaMovement().scale(0.3));
        cooldown[anim] = anim == AurorineAnims.LUEURS ? 60 : anim == AurorineAnims.COLONNE ? 140 : 190;
        play("voix", 1.6F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == AurorineAnims.LUEURS) {
            play("lueurs", 1.6F);
            Vec3 from = local(1.0F, 0.8, 1.0, 0.0);
            Vec3 aim = target != null ? target.position().add(0, target.getBbHeight() * 0.55, 0).subtract(from).normalize() : forward(1.0F);
            for (int i = -2; i <= 2; i++) {
                MobShot s = MobShot.fire(level, this, STYLE_LUEUR, from, aim.yRot(i * 0.3F).scale(0.55), 0.55, 0.0F, 40);
                if (target != null) s.homing(target, 0.04F);
            }
        } else if (anim == AurorineAnims.COLONNE) {
            play("colonne", 2.0F);
            Vec3 at = SanctuaireMobs.ground(level, target != null ? target.position() : position().add(forward(1.0F).scale(5)));
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_COLONNE, at, 2.6F, 38, 20, 1.5).effects(0.6, 0));
        } else {
            play("voile", 2.2F);
            Vec3 at = SanctuaireMobs.ground(level, position());
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_VOILE, at, 7.5F, 30, 22, 0.9).effects(0.7, 20));
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 1.8F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, SanctuaireMobs.AURORE), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 1.1F, 16, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, SanctuaireMobs.snd("aurorine.eclat"), getSoundSource(), 1.2F, 0.95F + random.nextFloat() * 0.2F);
    }
}
