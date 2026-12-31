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

/** Griffon d'orage : eventail de plumes, pique serres en avant, trombe qui englue. */
public class GriffoudreEntity extends FlyingDungeonMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_PLUME = 980, STYLE_ECLAT = 981, STYLE_TRAIT = 982, STYLE_TORNADE = 983, STYLE_FIN = 984;
    private final int[] cooldown = new int[8];
    private int orbit = 1;

    public GriffoudreEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "griffoudre", GriffoudreAnims.LENGTH_TICKS, GriffoudreAnims.STRIKE_TICKS);
        this.xpReward = 52;
        cooldown[GriffoudreAnims.SERRES] = 60;
        cooldown[GriffoudreAnims.TORNADE] = 90;
    }

    private void play(String name, float volume) {
        sound(TempetesMobs.snd("griffoudre." + name), volume, 0.95F + random.nextFloat() * 0.1F);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return TempetesMobs.snd("griffoudre.ambiance");
    }

    @Override
    public int getAmbientSoundInterval() {
        return 140;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return TempetesMobs.snd("griffoudre.cri");
    }

    @Override
    protected SoundEvent getDeathSound() {
        return TempetesMobs.snd("griffoudre.mort");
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
        steer(t.position().add(Math.cos(ang) * 5.5, 2.2, Math.sin(ang) * 5.5), 0.04, 0.25);
        face(t.position(), 14.0F);
        if (!getSensing().hasLineOfSight(t)) return;
        double d = distanceTo(t);
        if (cooldown[GriffoudreAnims.TORNADE] == 0 && d < 12.0) startAttack(GriffoudreAnims.TORNADE, t);
        else if (cooldown[GriffoudreAnims.SERRES] == 0 && d < 12.0) startAttack(GriffoudreAnims.SERRES, t);
        else if (cooldown[GriffoudreAnims.PLUMES] == 0 && d < 14.0) startAttack(GriffoudreAnims.PLUMES, t);
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        setDeltaMovement(getDeltaMovement().scale(0.3));
        cooldown[anim] = anim == GriffoudreAnims.PLUMES ? 60 : anim == GriffoudreAnims.SERRES ? 120 : 200;
        play("voix", 1.6F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == GriffoudreAnims.PLUMES) {
            play("plumes", 1.6F);
            Vec3 from = local(1.0F, 1.0, 0.9, 0.0);
            Vec3 aim = target != null ? target.position().add(0, target.getBbHeight() * 0.55, 0).subtract(from).normalize() : forward(1.0F);
            for (int i = -2; i <= 2; i++) MobShot.fire(level, this, STYLE_PLUME, from, aim.yRot(i * 0.18F).scale(0.8), 0.5, 0.0F, 32);
        } else if (anim == GriffoudreAnims.SERRES) {
            play("serres", 2.0F);
            Vec3 to = target != null ? target.position().add(0, 0.5, 0) : position().add(forward(1.0F).scale(6)).add(0, -1.5, 0);
            Vec3 d = to.subtract(position());
            dive = d.scale(1.0 / DIVE);
            bitten = false;
            dashTicks = DIVE;
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_TRAIT, position().add(0, 0.6, 0), (float) d.horizontalDistance(), 20, 0, 0.0).facing(getYRot()));
        } else {
            play("tornade", 2.4F);
            Vec3 at = TempetesMobs.ground(level, target != null ? target.position() : position().add(forward(1.0F).scale(6)));
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.POOL, STYLE_TORNADE, at, 2.4F, 80, 10, 0.4).effects(0.0, 40));
        }
    }

    private static final int DIVE = 9;
    private Vec3 dive = Vec3.ZERO;
    private boolean bitten;

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        int t = tick - strikeTick(anim);
        if (anim != GriffoudreAnims.SERRES || t <= 0 || t > DIVE) return;
        setDeltaMovement(dive);
        if (bitten) return;
        for (LivingEntity e : around(level, position(), 1.6, 1.8)) {
            bitten = true;
            hit(e, 1.4);
            knock(e, position(), 0.9, 0.35);
            play("eclat", 1.5F);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 2.2F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, TempetesMobs.BLANC), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 1.1F, 16, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, TempetesMobs.snd("griffoudre.eclat"), getSoundSource(), 1.2F, 0.95F + random.nextFloat() * 0.2F);
    }
}
