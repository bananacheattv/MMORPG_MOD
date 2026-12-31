package com.mmorpg.entity.donjonmob.citadelle;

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

/** Essaim du vide : pique (dard), eclats chercheurs (essaim), puits qui aspire (abime). */
public class AbymiteEntity extends FlyingDungeonMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_DARD = 1120, STYLE_SHARD = 1121, STYLE_ECLAT = 1122, STYLE_ABIME = 1123, STYLE_FIN = 1124;
    private final int[] cooldown = new int[8];
    private int orbit = 1;

    public AbymiteEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "abymite", AbymiteAnims.LENGTH_TICKS, AbymiteAnims.STRIKE_TICKS);
        this.xpReward = 44;
        cooldown[AbymiteAnims.ABIME] = 80;
    }

    private void play(String name, float volume) {
        sound(CitadelleMobs.snd("abymite." + name), volume, 0.95F + random.nextFloat() * 0.1F);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return CitadelleMobs.snd("abymite.ambiance");
    }

    @Override
    public int getAmbientSoundInterval() {
        return 140;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return CitadelleMobs.snd("abymite.cri");
    }

    @Override
    protected SoundEvent getDeathSound() {
        return CitadelleMobs.snd("abymite.mort");
    }

    @Override
    protected void flight(ServerLevel level) {
        for (int i = 0; i < cooldown.length; i++) if (cooldown[i] > 0) cooldown[i]--;
        if (dashTicks > 0) {
            dashTicks--;
            for (LivingEntity e : around(level, position(), 1.6, 2.0))
                if (dashed.add(e.getUUID())) {
                    hit(e, 1.4);
                    knock(e, position(), 0.7, 0.3);
                }
        }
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
        if (cooldown[AbymiteAnims.ABIME] == 0 && d < 11.0) startAttack(AbymiteAnims.ABIME, t);
        else if (cooldown[AbymiteAnims.DARD] == 0 && d > 3.0 && d < 10.0) startAttack(AbymiteAnims.DARD, t);
        else if (cooldown[AbymiteAnims.ESSAIM] == 0 && d < 14.0) startAttack(AbymiteAnims.ESSAIM, t);
    }

    private final Set<UUID> dashed = new HashSet<>();

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        setDeltaMovement(getDeltaMovement().scale(0.3));
        cooldown[anim] = anim == AbymiteAnims.ESSAIM ? 70 : anim == AbymiteAnims.DARD ? 110 : 200;
        play("voix", 1.6F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        Vec3 to = target != null ? target.position() : position().add(forward(1.0F).scale(6));
        if (anim == AbymiteAnims.DARD) {
            play("dard", 2.0F);
            dashed.clear();
            dashTicks = 14;
            setDeltaMovement(to.add(0, 0.6, 0).subtract(position()).normalize().scale(0.75));
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_DARD, position(), 2.0F, 22, 0, 0.0).facing(getYRot()));
        } else if (anim == AbymiteAnims.ESSAIM) {
            play("essaim", 1.8F);
            Vec3 from = local(1.0F, 0.4, 0.8, 0.0);
            Vec3 aim = to.add(0, 1.0, 0).subtract(from).normalize();
            for (int i = -2; i <= 2; i++) {
                MobShot s = MobShot.fire(level, this, STYLE_SHARD, from, aim.yRot(i * 0.42F).scale(0.45), 0.35, 0.0F, 60);
                if (target != null) s.homing(target, 0.07F);
            }
        } else {
            play("abime", 2.4F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.POOL, STYLE_ABIME, CitadelleMobs.ground(level, to), 3.2F, 80, 14, 0.35).effects(0.0, 30));
        }
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard hazard, int event, int index) {
        if (hazard.style() != STYLE_ABIME || event != MobHazard.EV_PULSE) return;
        Vec3 c = hazard.position();
        for (LivingEntity e : around(level, c, 3.6, 2.5)) {
            if (!com.mmorpg.combat.CrowdControl.allow(e)) continue;
            Vec3 d = c.subtract(e.position()).multiply(1, 0, 1);
            if (d.lengthSqr() < 0.3) continue;
            e.setDeltaMovement(e.getDeltaMovement().add(d.normalize().scale(0.28)));
            e.needsSync = true;
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 2.0F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, CitadelleMobs.LUEUR), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 1.1F, 16, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, CitadelleMobs.snd("abymite.eclat"), getSoundSource(), 1.2F, 0.95F + random.nextFloat() * 0.2F);
    }
}
