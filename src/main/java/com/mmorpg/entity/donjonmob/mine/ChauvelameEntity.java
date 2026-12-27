package com.mmorpg.entity.donjonmob.mine;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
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
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Chauvelame : chauve-souris d'amethyste de la Mine. Vol nerveux en zigzag autour de sa cible (4 blocs, 1,5 a 3 au-dessus).
 * <ul>
 *   <li>Pique (1,2 s, morsure 0,6 s) : remonte, replie les ailes et fond sur la cible ; morsure si elle arrive au contact,
 *       puis remonte. On l'esquive d'un pas de cote au moment ou elle replie les ailes.</li>
 *   <li>Cri de resonance (1,6 s, onde 0,9 s) : deploie les ailes et hurle ; une onde part d'elle (7 blocs) : degats legers,
 *       nausee et lenteur. Le cri s'annonce par la poitrine qui gonfle et les oreilles qui s'illuminent.</li>
 *   <li>Lames (1,3 s, lancer 0,65 s) : balaie l'air de ses ailes et en detache deux eclats en croissant qui tournoient et
 *       virent vers la cible (on les evite en courant de travers).</li>
 * </ul>
 */
public class ChauvelameEntity extends FlyingDungeonMob {
    public static final float RENDER_SCALE = 0.65F;
    /** Aspects : lame en croissant (tir), onde du cri. */
    public static final int STYLE_LAME = 140, STYLE_ONDE = 141;
    private int piqueCooldown = 30, criCooldown = 80, lamesCooldown = 50;
    private int orbit = 1;
    private @Nullable Vec3 diveFrom;

    public ChauvelameEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "chauvelame", ChauvelameAnims.LENGTH_TICKS, ChauvelameAnims.STRIKE_TICKS);
        this.xpReward = 8;
    }

    /** Gueule (monde). */
    public Vec3 mouth(float partial) {
        return local(partial, 0.55, 0.65, 0.0);
    }

    // ------------------------------------------------------------------------------------------ vol

    @Override
    protected void flight(ServerLevel level) {
        if (piqueCooldown > 0) piqueCooldown--;
        if (criCooldown > 0) criCooldown--;
        if (lamesCooldown > 0) lamesCooldown--;
        LivingEntity t = getTarget();
        if (busy()) return;
        if (t == null || !t.isAlive() || isNoAi()) {
            if (home != null) steer(home.add(Math.sin(tickCount * 0.07) * 0.6, Math.sin(tickCount * 0.11) * 0.3, Math.cos(tickCount * 0.05) * 0.6), 0.03, 0.12);
            return;
        }
        if (random.nextInt(70) == 0) orbit = -orbit;
        double ang = Math.atan2(getZ() - t.getZ(), getX() - t.getX()) + orbit * 0.35;
        double h = 2.2 + Math.sin(tickCount * 0.13) * 0.8;                              // monte et descend sans cesse
        Vec3 want = t.position().add(Math.cos(ang) * 4.2, h, Math.sin(ang) * 4.2);
        steer(want.add(Math.sin(tickCount * 0.4) * 0.6, 0, Math.cos(tickCount * 0.37) * 0.6), 0.06, 0.34);
        face(t.position(), 18.0F);
        double d = distanceTo(t);
        if (!getSensing().hasLineOfSight(t)) return;
        if (criCooldown <= 0 && d < 6.5) startAttack(ChauvelameAnims.CRI, t);
        else if (piqueCooldown <= 0 && d < 8.0) startAttack(ChauvelameAnims.PIQUE, t);
        else if (lamesCooldown <= 0 && d < 14.0) startAttack(ChauvelameAnims.LAMES, t);
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case ChauvelameAnims.PIQUE -> {
                piqueCooldown = 70 + random.nextInt(40);
                diveFrom = position();
                soundVar(MineMobs.SND_CHV_SQUEAK.get(), 1.2F);
            }
            case ChauvelameAnims.CRI -> {
                criCooldown = 220 + random.nextInt(80);
                setDeltaMovement(getDeltaMovement().scale(0.2));
                sound(MineMobs.SND_CHV_INHALE.get(), 1.3F, 1.0F);
            }
            case ChauvelameAnims.LAMES -> {
                lamesCooldown = 110 + random.nextInt(50);
                setDeltaMovement(getDeltaMovement().scale(0.3));
            }
            default -> {
            }
        }
        piqueCooldown = Math.max(piqueCooldown, 20);
        lamesCooldown = Math.max(lamesCooldown, 25);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return attack == ChauvelameAnims.PIQUE ? (beforeStrike ? 14.0F : 4.0F) : 10.0F;
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        if (anim == ChauvelameAnims.PIQUE) {
            int s = strikeTick(anim);
            if (tick < 7) setDeltaMovement(getDeltaMovement().scale(0.5).add(0, 0.09, 0));                     // remonte
            else if (tick < s + 1 && target != null) {                                                    // fond sur la cible
                if (tick == 7) sound(MineMobs.SND_CHV_DIVE.get(), 1.4F, 1.0F);
                Vec3 to = target.position().add(0, target.getBbHeight() * 0.6, 0).subtract(position());
                double dist = to.length();
                setDeltaMovement(to.normalize().scale(Math.min(0.75, dist / Math.max(1, s + 1 - tick) + 0.1)));
            } else if (tick < s + 10) {                                                                   // et remonte
                Vec3 back = diveFrom != null ? diveFrom.subtract(position()) : new Vec3(0, 1, 0);
                setDeltaMovement(getDeltaMovement().scale(0.6).add(back.normalize().scale(0.12)).add(0, 0.05, 0));
            }
        } else if (anim == ChauvelameAnims.CRI && tick > 4 && tick < 17) {                                 // les oreilles s'allument
            Vec3 m = local(1.0F, 0.3, 0.9, 0.0);
            level.sendParticles(p(DungeonBossRegistry.GLINT, MineMobs.PALE), m.x, m.y, m.z, 1, 0.25, 0.1, 0.25, 0.01);
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case ChauvelameAnims.PIQUE -> bite(level);
            case ChauvelameAnims.CRI -> shriek(level);
            case ChauvelameAnims.LAMES -> blades(level, target);
            default -> {
            }
        }
    }

    private void bite(ServerLevel level) {
        Vec3 m = mouth(1.0F);
        boolean any = false;
        for (LivingEntity e : around(level, m, 1.9, 2.4)) {
            if (hit(e, 0.9)) {
                any = true;
                knock(e, position(), 0.35, 0.15);
            }
        }
        soundVar(MineMobs.SND_CHV_BITE.get(), any ? 1.2F : 0.7F);
        level.sendParticles(p(DungeonBossRegistry.SHARD, MineMobs.QUARTZ), m.x, m.y, m.z, any ? 6 : 2, 0.15, 0.15, 0.15, 0.08);
    }

    /** Le cri : une onde depuis la gueule ; degats legers, nausee et lenteur a qui est dans les 7 blocs. */
    private void shriek(ServerLevel level) {
        Vec3 m = mouth(1.0F);
        sound(MineMobs.SND_CHV_RESONANCE.get(), 2.2F, 1.0F);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ONDE, m, 7.0F, 22, 0, 0.0).facing(getYRot()));
        level.sendParticles(p(DungeonBossRegistry.GLINT, MineMobs.PALE), m.x, m.y, m.z, 24, 0.5, 0.4, 0.5, 0.25);
        for (LivingEntity e : around(level, position(), 7.0, 6.0)) {
            if (!hit(e, 0.45)) continue;
            knock(e, position(), 0.5, 0.1);
            if (e instanceof Player) {
                e.addEffect(new MobEffectInstance(MobEffects.NAUSEA, 90, 0), this);
                e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 50, 1), this);
            }
        }
    }

    private void blades(ServerLevel level, @Nullable LivingEntity target) {
        sound(MineMobs.SND_CHV_BLADES.get(), 1.4F, 1.0F);
        Vec3 f = forward(1.0F);
        for (int side = -1; side <= 1; side += 2) {
            Vec3 from = local(1.0F, 0.2, 0.45, side * 0.9);
            Vec3 v = f.yRot(-side * 0.55F).scale(0.42).add(0, 0.02, 0);
            MobShot.fire(level, this, STYLE_LAME, from, v, 0.6, 0.0F, 60).homing(target, 0.045F);
            level.sendParticles(p(DungeonBossRegistry.SHARD, MineMobs.AME), from.x, from.y, from.z, 4, 0.1, 0.05, 0.1, 0.05);
        }
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.sendParticles(p(DungeonBossRegistry.SHARD, MineMobs.AME), at.x, at.y, at.z, 10, 0.15, 0.15, 0.15, 0.12);
        level.sendParticles(p(DungeonBossRegistry.GLINT, MineMobs.PALE), at.x, at.y, at.z, 5, 0.1, 0.1, 0.1, 0.05);
        level.playSound(null, at.x, at.y, at.z, MineMobs.SND_CHV_BLADE.get(), getSoundSource(), 0.9F, 0.9F + random.nextFloat() * 0.25F);
    }

    // ------------------------------------------------------------------------------------------ boucle

    @Override
    public void tick() {
        super.tick();
        if (!level().isClientSide() && isAlive()) {
            int period = alert() ? 5 : 7;                                               // battements d'ailes audibles
            if (tickCount % period == 0 && random.nextInt(3) > 0)
                playSound(MineMobs.SND_CHV_FLAP.get(), 0.35F, 0.95F + random.nextFloat() * 0.2F);
        }
    }

    @Override
    protected void clientTick() {
        if (random.nextInt(6) == 0) {                                                   // poussiere de cristal sous les ailes
            Vec3 b = local(1.0F, (random.nextFloat() - 0.5) * 0.6, 0.45, (random.nextFloat() - 0.5) * 2.0);
            level().addParticle(p(DungeonBossRegistry.GLINT, MineMobs.LAMPE), b.x, b.y, b.z, 0, -0.02, 0);
        }
    }

    @Override
    protected void clientDeathTick() {
        if (deathTime < 20 && random.nextInt(3) == 0) {
            Vec3 b = position().add((random.nextFloat() - 0.5) * 0.8, 0.2 + random.nextFloat() * 0.3, (random.nextFloat() - 0.5) * 0.8);
            level().addParticle(p(DungeonBossRegistry.GLINT, MineMobs.AME), b.x, b.y, b.z, 0, 0.03, 0);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.sendParticles(p(DungeonBossRegistry.SHARD, MineMobs.AME), getX(), getY() + 0.2, getZ(), 16, 0.4, 0.15, 0.4, 0.12);
        level.sendParticles(p(DungeonBossRegistry.DUST, 0x2A2134), getX(), getY() + 0.2, getZ(), 12, 0.4, 0.1, 0.4, 0.02);
        level.playSound(null, getX(), getY(), getZ(), MineMobs.SND_CHV_BLADE.get(), getSoundSource(), 0.8F, 0.75F);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return random.nextInt(3) == 0 ? MineMobs.SND_CHV_AMBIENT.get() : MineMobs.SND_CHV_SQUEAK.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return MineMobs.SND_CHV_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return MineMobs.SND_CHV_DEATH.get();
    }
}
