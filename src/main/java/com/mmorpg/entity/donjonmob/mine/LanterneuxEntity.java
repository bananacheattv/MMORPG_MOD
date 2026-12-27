package com.mmorpg.entity.donjonmob.mine;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.FlyingDungeonMob;
import com.mmorpg.entity.donjonmob.MobHazard;
import com.mmorpg.entity.donjonmob.MobShot;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Mth;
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
 * Lanterneux : esprit de lanterne de la Mine d'Amethyste. Vole autour de sa cible a 5 blocs, 2 blocs au-dessus.
 * <ul>
 *   <li>Eblouissement (1,6 s, eclair 1,0 s) : la flamme enfle (la lanterne tremble, un tintement de verre previent), puis un
 *       eclair : qui regarde la lanterne (a 10 blocs, a vue) est aveugle 2,5 s et blesse ; il suffit de detourner les yeux.
 *       Tout le monde a moins de 3 blocs est brule.</li>
 *   <li>Feux follets (1,4 s, lancer 0,7 s) : trois petites flammes partent en eventail puis cherchent leur cible (on les
 *       distance en courant, elles s'eteignent apres 4,5 s).</li>
 *   <li>Souffle (1,8 s, jet 0,55 a 1,4 s) : plonge vers la cible et crache un jet de flamme d'amethyste devant lui (4,5 blocs).</li>
 * </ul>
 */
public class LanterneuxEntity extends FlyingDungeonMob {
    public static final float RENDER_SCALE = 0.75F;
    /** Aspects : feu follet (tir), eclair, jet de flamme. */
    public static final int STYLE_FOLLET = 130, STYLE_ECLAIR = 131, STYLE_SOUFFLE = 132;
    private static final float BREATH_PITCH = 28.0F;
    private int eblouirCooldown = 60, folletsCooldown = 30, souffleCooldown = 40;
    private int orbit = 1;

    public LanterneuxEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "lanterneux", LanterneuxAnims.LENGTH_TICKS, LanterneuxAnims.STRIKE_TICKS);
        this.xpReward = 9;
    }

    /** Coeur de la flamme (monde). */
    public Vec3 flame(float partial) {
        return local(partial, 0.0, 1.5, 0.0);
    }

    private Vec3 mouth() {
        return local(1.0F, 0.47, 1.31, 0.0);
    }

    // ------------------------------------------------------------------------------------------ vol

    @Override
    protected void flight(ServerLevel level) {
        if (eblouirCooldown > 0) eblouirCooldown--;
        if (folletsCooldown > 0) folletsCooldown--;
        if (souffleCooldown > 0) souffleCooldown--;
        LivingEntity t = getTarget();
        if (busy()) return;
        if (t == null || !t.isAlive() || isNoAi()) {
            if (home != null) steer(home.add(0, Math.sin(tickCount * 0.05) * 0.15, 0), 0.02, 0.08);
            return;
        }
        if (random.nextInt(160) == 0) orbit = -orbit;
        double ang = Math.atan2(getZ() - t.getZ(), getX() - t.getX()) + orbit * 0.25;
        Vec3 want = t.position().add(Math.cos(ang) * 5.0, 2.2, Math.sin(ang) * 5.0);
        steer(want, 0.035, 0.24);
        face(t.position(), 12.0F);
        double d = distanceTo(t);
        if (!getSensing().hasLineOfSight(t)) return;
        if (eblouirCooldown <= 0 && d < 9.0) startAttack(LanterneuxAnims.EBLOUIR, t);
        else if (souffleCooldown <= 0 && d < 7.0) startAttack(LanterneuxAnims.SOUFFLE, t);
        else if (folletsCooldown <= 0 && d < 14.0) startAttack(LanterneuxAnims.FOLLETS, t);
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        setDeltaMovement(getDeltaMovement().scale(0.3));
        switch (anim) {
            case LanterneuxAnims.EBLOUIR -> {
                eblouirCooldown = 200 + random.nextInt(60);
                sound(MineMobs.SND_LAN_CHARGE.get(), 1.4F, 1.0F);
            }
            case LanterneuxAnims.FOLLETS -> {
                folletsCooldown = 90 + random.nextInt(40);
                soundVar(MineMobs.SND_LAN_WHISPER.get(), 1.0F);
            }
            case LanterneuxAnims.SOUFFLE -> {
                souffleCooldown = 120 + random.nextInt(40);
                soundVar(MineMobs.SND_LAN_WHISPER.get(), 1.0F);
            }
            default -> {
            }
        }
        folletsCooldown = Math.max(folletsCooldown, 25);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return attack == LanterneuxAnims.SOUFFLE ? (beforeStrike ? 10.0F : 2.5F) : 8.0F;
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        if (anim != LanterneuxAnims.SOUFFLE) return;
        int s = strikeTick(anim);
        if (target != null && tick < s + 2 && !isNoAi()) {                               // plonge a 3 blocs de la cible, 1,3 au-dessus
            Vec3 off = position().subtract(target.position()).multiply(1, 0, 1);
            off = off.lengthSqr() < 1e-3 ? forward(1.0F).scale(-1) : off.normalize();
            steer(target.position().add(off.scale(3.0)).add(0, 1.3, 0), 0.06, 0.3);
        }
        if (tick >= s && tick <= 28 && (tick - s) % 3 == 0) {
            Vec3 mo = mouth();
            for (LivingEntity e : cone(level, 4.8, 0.72)) {
                if (e.getY() < getY() - 4.5) continue;
                hit(e, 0.32);
            }
            Vec3 f = forward(1.0F);
            double cp = Mth.cos(BREATH_PITCH * Mth.DEG_TO_RAD), sp = Mth.sin(BREATH_PITCH * Mth.DEG_TO_RAD);
            for (int i = 0; i < 6; i++) {
                double k = 0.8 + random.nextDouble() * 3.6;
                Vec3 at = mo.add(f.x * cp * k, -sp * k, f.z * cp * k);
                level.sendParticles(p(DungeonBossRegistry.GLINT, i % 2 == 0 ? MineMobs.LAMPE : MineMobs.AME), at.x, at.y, at.z, 1, 0.2 * k / 3, 0.2 * k / 3, 0.2 * k / 3, 0.02);
            }
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case LanterneuxAnims.EBLOUIR -> flash(level);
            case LanterneuxAnims.FOLLETS -> wisps(level, target);
            case LanterneuxAnims.SOUFFLE -> {
                sound(MineMobs.SND_LAN_BREATH.get(), 1.5F, 1.0F);
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_SOUFFLE, mouth().subtract(0, 0.02, 0), 4.6F, 19, 0, 0.0).facing(getYRot()));
            }
            default -> {
            }
        }
    }

    /** L'eclair : aveugle qui regarde la lanterne, brule qui est tout pres. */
    private void flash(ServerLevel level) {
        Vec3 c = flame(1.0F);
        sound(MineMobs.SND_LAN_FLASH.get(), 2.0F, 1.0F);
        level.sendParticles(p(DungeonBossRegistry.GLINT, MineMobs.PALE), c.x, c.y, c.z, 30, 0.6, 0.6, 0.6, 0.25);
        level.sendParticles(p(DungeonBossRegistry.SPARK, 0xFFFFFF), c.x, c.y, c.z, 14, 0.4, 0.4, 0.4, 0.2);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAIR, c, 3.6F, 16, 0, 0.0));
        for (LivingEntity e : around(level, position(), 10.0, 8.0)) {
            boolean near = e.distanceTo(this) < 3.0;
            boolean looks = e.hasLineOfSight(this) && e.getViewVector(1.0F).dot(c.subtract(e.getEyePosition()).normalize()) > 0.35;
            if (!near && !looks) continue;
            hit(e, near ? 0.7 : 0.45);
            if (looks && e instanceof Player) {
                e.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 50, 0), this);
                e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 30, 0), this);
            }
        }
    }

    private void wisps(ServerLevel level, @Nullable LivingEntity target) {
        sound(MineMobs.SND_LAN_WISPS.get(), 1.3F, 1.0F);
        Vec3 f = forward(1.0F);
        for (int i = -1; i <= 1; i++) {
            Vec3 from = local(1.0F, 0.5, 1.4, i * 0.5);
            Vec3 v = f.yRot(i * 0.7F).scale(0.22).add(0, 0.12 + 0.04 * Math.abs(i), 0);
            MobShot.fire(level, this, STYLE_FOLLET, from, v, 0.5, 0.0F, 90).homing(target, 0.07F);
            level.sendParticles(p(DungeonBossRegistry.GLINT, MineMobs.LAMPE), from.x, from.y, from.z, 4, 0.1, 0.1, 0.1, 0.03);
        }
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.sendParticles(p(DungeonBossRegistry.GLINT, MineMobs.LAMPE), at.x, at.y, at.z, 10, 0.15, 0.15, 0.15, 0.08);
        level.sendParticles(p(DungeonBossRegistry.DUST, 0x3A2850), at.x, at.y, at.z, 4, 0.1, 0.1, 0.1, 0.02);
        level.playSound(null, at.x, at.y, at.z, MineMobs.SND_LAN_WISP.get(), getSoundSource(), 0.9F, 0.95F + random.nextFloat() * 0.2F);
    }

    // ------------------------------------------------------------------------------------------ boucle

    @Override
    protected void clientTick() {
        Level l = level();
        Vec3 fl = flame(1.0F);
        if (tickCount % 4 == 0)                                                          // la cheminee fume
            l.addParticle(p(DungeonBossRegistry.DUST, 0x3A2850), fl.x, fl.y + 0.85, fl.z, 0, 0.03, 0);
        if (random.nextInt(5) == 0) {                                                    // l'ectoplasme s'effiloche
            Vec3 b = local(1.0F, (random.nextFloat() - 0.5) * 0.3, 0.35 + random.nextFloat() * 0.5, (random.nextFloat() - 0.5) * 0.3);
            l.addParticle(p(DungeonBossRegistry.GLINT, MineMobs.LAMPE), b.x, b.y, b.z, 0, -0.01, 0);
        }
        int a = clientAttack();
        if (a == LanterneuxAnims.EBLOUIR) {                                              // la flamme aspire la lumiere
            float ms = animMillis(a);
            if (ms > 300 && ms < 1000) {
                double ox = (random.nextFloat() - 0.5) * 2.0, oy = (random.nextFloat() - 0.5) * 2.0, oz = (random.nextFloat() - 0.5) * 2.0;
                l.addParticle(p(DungeonBossRegistry.GLINT, MineMobs.PALE), fl.x + ox, fl.y + oy, fl.z + oz, -ox * 0.09, -oy * 0.09, -oz * 0.09);
            }
        }
    }

    @Override
    protected void clientDeathTick() {
        if (deathTime < 24 && random.nextInt(2) == 0) {
            Vec3 b = position().add((random.nextFloat() - 0.5) * 0.5, 0.4 + random.nextFloat() * 0.6, (random.nextFloat() - 0.5) * 0.5);
            level().addParticle(p(DungeonBossRegistry.GLINT, MineMobs.LAMPE), b.x, b.y, b.z, 0, 0.04, 0);
        } else if (random.nextInt(3) == 0) {
            level().addParticle(p(DungeonBossRegistry.DUST, 0x3A2850), getX(), getY() + 0.3, getZ(), 0, 0.03, 0);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.sendParticles(p(DungeonBossRegistry.DUST, 0x3A2850), getX(), getY() + 0.3, getZ(), 18, 0.3, 0.2, 0.3, 0.02);
        level.sendParticles(p(DungeonBossRegistry.SHARD, MineMobs.QUARTZ), getX(), getY() + 0.3, getZ(), 10, 0.25, 0.2, 0.25, 0.1);
        level.sendParticles(p(DungeonBossRegistry.GLINT, MineMobs.LAMPE), getX(), getY() + 0.4, getZ(), 6, 0.2, 0.2, 0.2, 0.01);
        level.playSound(null, getX(), getY(), getZ(), MineMobs.SND_LAN_WISP.get(), getSoundSource(), 0.8F, 0.7F);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return random.nextInt(3) == 0 ? MineMobs.SND_LAN_WHISPER.get() : MineMobs.SND_LAN_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return MineMobs.SND_LAN_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return MineMobs.SND_LAN_DEATH.get();
    }

    @Override
    public void tick() {
        super.tick();
        if (!level().isClientSide() && isAlive() && tickCount % 50 == 0 && random.nextInt(3) == 0)
            playSound(MineMobs.SND_LAN_CREAK.get(), 0.5F, 0.9F + random.nextFloat() * 0.2F);
    }
}
