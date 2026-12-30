package com.mmorpg.entity.donjonmob.grotte;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.FlyingDungeonMob;
import com.mmorpg.entity.donjonmob.MobHazard;
import com.mmorpg.entity.donjonmob.MobShot;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Sporelin : vesse-de-loup flottante de la Grotte Mycelienne. Elle flotte sur ses propres spores, a hauteur de tete, et tourne
 * autour de sa proie.
 * <ul>
 *   <li>Bouffee (1,2 s, jet 0,55 s) : se gonfle, se penche et se vide d'un coup : jet de spores en cone (4,5 blocs) qui
 *       blesse, aveugle un instant et empoisonne.</li>
 *   <li>Semis (1,4 s, crachat 0,8 s) : ouvre la bouche et crache trois petites vesses qui prennent racine autour de la cible,
 *       gonflent 1,5 s (on voit lesquelles) et eclatent.</li>
 *   <li>Chute (1,8 s, impact 1,0 s) : monte, se gonfle, se laisse tomber sur sa cible : onde de spores au sol qui repousse,
 *       puis rebondit a sa hauteur.</li>
 * </ul>
 * Mort : se degonfle, tombe et creve en un grand nuage de spores.
 */
public class SporelinEntity extends FlyingDungeonMob {
    public static final float RENDER_SCALE = 0.85F;
    /** Aspects : jet de spores, vesse en vol, vesse plantee, onde de la chute, nuage de la mort. */
    public static final int STYLE_JET = 270, STYLE_VESSE = 271, STYLE_GERME = 272, STYLE_ONDE = 273, STYLE_NUAGE = 274;
    public static final int SPROUT = 30;
    private static final int RISE_END = 12, SEEDS = 3;
    private static final float WAVE_R = 4.2F;
    private int bouffeeCooldown = 30, semisCooldown = 50, chuteCooldown = 90;
    private int orbit = 1;
    private @Nullable Vec3 dropFrom, dropTo;

    public SporelinEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "sporelin", SporelinAnims.LENGTH_TICKS, SporelinAnims.STRIKE_TICKS);
        this.xpReward = 10;
    }

    /** Ostiole (sommet). */
    private Vec3 pore() {
        return local(1.0F, 0.0, 1.65, 0.0);
    }

    /** Bouche (sous la calotte, devant). */
    private Vec3 mouth() {
        return local(1.0F, 0.45, 1.1, 0.0);
    }

    // ------------------------------------------------------------------------------------------ vol

    @Override
    protected void flight(ServerLevel level) {
        if (bouffeeCooldown > 0) bouffeeCooldown--;
        if (semisCooldown > 0) semisCooldown--;
        if (chuteCooldown > 0) chuteCooldown--;
        if (tickCount % 60 == 0 && random.nextInt(2) == 0) sound(GrotteMobs.SND_SPL_FLOAT.get(), 0.6F, 0.9F + random.nextFloat() * 0.2F);
        LivingEntity t = getTarget();
        if (busy()) return;
        if (t == null || !t.isAlive() || isNoAi()) {
            if (home != null) steer(home.add(0, Math.sin(tickCount * 0.06) * 0.12, 0), 0.02, 0.07);
            return;
        }
        if (random.nextInt(140) == 0) orbit = -orbit;
        double ang = Math.atan2(getZ() - t.getZ(), getX() - t.getX()) + orbit * 0.22;
        Vec3 want = t.position().add(Math.cos(ang) * 3.6, 1.8, Math.sin(ang) * 3.6);
        steer(want, 0.03, 0.18);
        face(t.position(), 10.0F);
        double d = distanceTo(t);
        if (!getSensing().hasLineOfSight(t)) return;
        if (chuteCooldown <= 0 && d < 7.0) startAttack(SporelinAnims.CHUTE, t);
        else if (bouffeeCooldown <= 0 && d < 5.0) startAttack(SporelinAnims.BOUFFEE, t);
        else if (semisCooldown <= 0 && d < 12.0) startAttack(SporelinAnims.SEMIS, t);
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        setDeltaMovement(getDeltaMovement().scale(0.3));
        switch (anim) {
            case SporelinAnims.BOUFFEE -> {
                bouffeeCooldown = 70 + random.nextInt(30);
                sound(GrotteMobs.SND_SPL_INFLATE.get(), 1.2F, 1.0F + random.nextFloat() * 0.1F);
            }
            case SporelinAnims.SEMIS -> {
                semisCooldown = 140 + random.nextInt(50);
                soundVar(GrotteMobs.SND_SPL_WHEEZE.get(), 1.0F);
            }
            case SporelinAnims.CHUTE -> {
                chuteCooldown = 180 + random.nextInt(60);
                sound(GrotteMobs.SND_SPL_INFLATE.get(), 1.3F, 0.8F);
                dropFrom = null;
                dropTo = null;
            }
            default -> {
            }
        }
        bouffeeCooldown = Math.max(bouffeeCooldown, 20);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 10.0F : 2.0F;
    }

    @Override
    protected boolean movementLocked() {
        return attack == SporelinAnims.CHUTE || super.movementLocked();
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        if (anim == SporelinAnims.BOUFFEE && tick < 10 && tick % 3 == 0) {                 // il aspire l'air, quelques spores tournent
            Vec3 c = pore();
            level.sendParticles(p(DungeonBossRegistry.GLINT, GrotteMobs.SPORE), c.x, c.y, c.z, 2, 0.4, 0.3, 0.4, 0.0);
        }
        if (anim == SporelinAnims.SEMIS && tick == 9) sound(GrotteMobs.SND_SPL_INFLATE.get(), 0.9F, 1.3F);
        if (anim != SporelinAnims.CHUTE) return;
        if (tick < RISE_END) {                                                             // monte en se gonflant
            move(MoverType.SELF, new Vec3(0, 0.07, 0));
            setDeltaMovement(Vec3.ZERO);
        } else if (tick < strikeTick(anim)) {                                              // se laisse tomber sur la cible
            if (dropFrom == null) {
                dropFrom = position();
                Vec3 aim = target != null ? target.position() : position().add(forward(1.0F).scale(3));
                Vec3 off = position().subtract(aim).multiply(1, 0, 1);
                off = off.lengthSqr() < 1e-3 ? forward(1.0F).scale(-1) : off.normalize();
                dropTo = ground(level, aim.add(off.scale(1.3)));
                sound(GrotteMobs.SND_SPL_DROP.get(), 1.3F, 1.0F);
            }
            float u = (tick - RISE_END + 1) / (float) (strikeTick(anim) - RISE_END);
            Vec3 at = dropFrom.lerp(dropTo, u * u);
            move(MoverType.SELF, at.subtract(position()));
            setDeltaMovement(Vec3.ZERO);
            level.sendParticles(p(DungeonBossRegistry.GLINT, GrotteMobs.SPORE), getX(), getY() + 1.4, getZ(), 1, 0.3, 0.2, 0.3, 0.01);
        } else if (dropFrom != null) {                                                     // rebondit a sa hauteur
            double up = dropFrom.y - getY();
            if (up > 0.05) move(MoverType.SELF, new Vec3(0, Math.min(0.22, up * 0.25 + 0.04), 0));
            setDeltaMovement(Vec3.ZERO);
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case SporelinAnims.BOUFFEE -> puff(level);
            case SporelinAnims.SEMIS -> sow(level, target);
            case SporelinAnims.CHUTE -> slam(level);
            default -> {
            }
        }
    }

    private void puff(ServerLevel level) {
        Vec3 c = local(1.0F, 0.6, 1.2, 0.0), f = forward(1.0F);
        sound(GrotteMobs.SND_SPL_PUFF.get(), 1.5F, 0.95F + random.nextFloat() * 0.1F);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_JET, local(1.0F, 0.6, 1.2, 0.0), 4.5F, 22, 0, 0.0).facing(getYRot()));
        for (int i = 0; i < 10; i++) {
            double k = 0.6 + random.nextDouble() * 3.8;
            Vec3 at = c.add(f.scale(k)).add(0, -0.25 * k, 0);
            level.sendParticles(p(DungeonBossRegistry.DUST, i % 2 == 0 ? GrotteMobs.SPORE : GrotteMobs.SPORE_SOMBRE), at.x, at.y, at.z, 1, 0.2 * k / 2, 0.2 * k / 2, 0.2 * k / 2, 0.02);
        }
        for (LivingEntity e : cone(level, 4.6, 0.6)) {
            if (e.getY() > getY() + 1.5) continue;
            hit(e, 0.6);
            if (e instanceof Player) {
                e.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 30, 0), this);
                e.addEffect(new MobEffectInstance(MobEffects.POISON, 50, 0), this);
            }
        }
    }

    private void sow(ServerLevel level, @Nullable LivingEntity target) {
        Vec3 from = mouth();
        Vec3 aim = target != null ? target.position() : position().add(forward(1.0F).scale(6));
        sound(GrotteMobs.SND_SPL_SPIT.get(), 1.4F, 0.95F + random.nextFloat() * 0.1F);
        level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.SPORE_SOMBRE), from.x, from.y, from.z, 10, 0.2, 0.2, 0.2, 0.05);
        float base = random.nextFloat() * Mth.TWO_PI;
        for (int i = 0; i < SEEDS; i++) {
            float a = base + i * Mth.TWO_PI / SEEDS;
            double r = i == 0 ? 0.4 : 2.0;
            Vec3 to = ground(level, aim.add(Mth.cos(a) * r, 0, Mth.sin(a) * r));
            int ticks = 13 + i * 3;
            MobShot.fire(level, this, STYLE_VESSE, from, MobShot.lob(from, to, 0.05F, ticks), 0.0, 0.05F, ticks + 1);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_GERME, to, 1.7F, ticks + SPROUT + 14, ticks + SPROUT, 0.55)
                    .effects(0.2F, 0));
        }
    }

    private void slam(ServerLevel level) {
        Vec3 c = position();
        sound(GrotteMobs.SND_SPL_SLAM.get(), 1.6F, 0.95F + random.nextFloat() * 0.1F);
        level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.TERRE), c.x, c.y + 0.2, c.z, 18, 1.2, 0.1, 1.2, 0.06);
        level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.SPORE), c.x, c.y + 0.4, c.z, 16, 1.0, 0.2, 1.0, 0.05);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_ONDE, c, WAVE_R, 16, 10, 0.75).effects(0.45F, 30));
        for (LivingEntity e : around(level, c, 1.6, 2.0)) {
            hit(e, 0.5);
            knock(e, c, 0.9, 0.45);
        }
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (event != MobHazard.EV_STRIKE) return;
        if (h.style() == STYLE_GERME) {                                                    // la petite vesse eclate
            level.playSound(null, h.getX(), h.getY(), h.getZ(), GrotteMobs.SND_SPL_BURST.get(), getSoundSource(), 1.3F, 0.95F + random.nextFloat() * 0.2F);
            level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.SPORE), h.getX(), h.getY() + 0.4, h.getZ(), 14, 0.5, 0.3, 0.5, 0.05);
            level.sendParticles(p(DungeonBossRegistry.GLINT, GrotteMobs.SPORE), h.getX(), h.getY() + 0.5, h.getZ(), 8, 0.4, 0.3, 0.4, 0.04);
            for (LivingEntity e : around(level, h.position(), 1.7, 1.8)) {
                if (e instanceof Player) e.addEffect(new MobEffectInstance(MobEffects.POISON, 60, 0), this);
            }
        } else if (h.style() == STYLE_ONDE) {
            for (LivingEntity e : around(level, h.position(), h.radius() + 0.3, 1.8)) {
                if (e instanceof Player && e.distanceTo(this) > h.radius() * 0.5) e.addEffect(new MobEffectInstance(MobEffects.NAUSEA, 80, 0), this);
            }
        }
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        if (shot.style() != STYLE_VESSE) return;
        level.playSound(null, at.x, at.y, at.z, GrotteMobs.SND_SPL_SPROUT.get(), getSoundSource(), 1.0F, 0.95F + random.nextFloat() * 0.15F);
        level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.TERRE), at.x, at.y + 0.1, at.z, 6, 0.2, 0.05, 0.2, 0.03);
    }

    /** Pose un point sur le sol (jusqu'a 6 blocs plus bas). */
    private static Vec3 ground(ServerLevel level, Vec3 at) {
        BlockPos b = BlockPos.containing(at.x, at.y + 0.5, at.z);
        for (int i = 0; i < 7; i++, b = b.below()) {
            if (!level.getBlockState(b).getCollisionShape(level, b).isEmpty()) return new Vec3(at.x, b.getY() + 1.0, at.z);
        }
        return at;
    }

    // ------------------------------------------------------------------------------------------ boucle

    @Override
    protected void clientTick() {
        Level l = level();
        if (tickCount % 5 == 0) {                                                          // le pore fume doucement
            Vec3 c = pore();
            l.addParticle(p(DungeonBossRegistry.DUST, GrotteMobs.SPORE_SOMBRE), c.x, c.y, c.z, 0, 0.02, 0);
        }
        if (random.nextInt(6) == 0) {                                                      // les bouts des filaments luisent
            Vec3 b = local(1.0F, (random.nextFloat() - 0.5) * 0.5, -0.2 + random.nextFloat() * 0.5, (random.nextFloat() - 0.5) * 0.5);
            l.addParticle(p(DungeonBossRegistry.GLINT, GrotteMobs.SPORE), b.x, b.y, b.z, 0, -0.01, 0);
        }
    }

    @Override
    protected void clientDeathTick() {
        if (deathTime < 24 && random.nextInt(2) == 0) {
            Vec3 c = pore();
            level().addParticle(p(DungeonBossRegistry.DUST, GrotteMobs.SPORE), c.x, c.y, c.z, (random.nextFloat() - 0.5) * 0.1, 0.06, (random.nextFloat() - 0.5) * 0.1);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        double w = getBbWidth() * 0.8;
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_NUAGE, position(), 2.6F, 60, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.SPORE_SOMBRE), getX(), getY() + 0.3, getZ(), 20, w, 0.2, w, 0.04);
        level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.SPORE), getX(), getY() + 0.5, getZ(), 24, w, 0.4, w, 0.05);
        level.sendParticles(p(DungeonBossRegistry.GLINT, GrotteMobs.SPORE), getX(), getY() + 0.6, getZ(), 12, w, 0.4, w, 0.02);
        level.playSound(null, getX(), getY(), getZ(), GrotteMobs.SND_SPL_BURST.get(), getSoundSource(), 1.2F, 0.75F);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return GrotteMobs.SND_SPL_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 110;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return GrotteMobs.SND_SPL_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return GrotteMobs.SND_SPL_DEATH.get();
    }
}
