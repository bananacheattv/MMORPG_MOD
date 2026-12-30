package com.mmorpg.entity.donjonmob.jardins;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.DungeonMob;
import com.mmorpg.entity.donjonmob.MobHazard;
import com.mmorpg.entity.donjonmob.MobShot;
import net.minecraft.core.BlockPos;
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
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Ronceline : dryade de ronces des Jardins Suspendus, vive et vicieuse, qui harcele a distance moyenne.
 * <ul>
 *   <li>Fouet (1,0 s, frappe 0,5 s) : cingle de son bras-fouet jusqu'a 3,8 blocs devant elle et ramene sa proie vers elle.</li>
 *   <li>Epines (1,2 s, jet 0,6 s) : gerbe de cinq epines en eventail ; elles empoisonnent.</li>
 *   <li>Entrave (1,6 s, frappe 0,8 s) : plaque les mains au sol ; 0,7 s plus tard des ronces jaillissent sous la cible
 *       (rayon 1,8) et l'enserrent : elle ne peut presque plus bouger pendant 2 s.</li>
 * </ul>
 */
public class RoncelineEntity extends DungeonMob {
    public static final float RENDER_SCALE = 0.75F;
    /** Aspects : claquement du fouet, epine (tir), ronces de l'entrave, appel au sol, feuilles fanees a la mort. */
    public static final int STYLE_FOUET = 310, STYLE_EPINE = 311, STYLE_ENTRAVE = 312, STYLE_APPEL = 313, STYLE_FANE = 314;
    public static final int SNARE_DELAY = 14;
    public static final float SNARE_R = 1.8F;
    private int fouetCooldown = 10, epinesCooldown = 30, entraveCooldown = 60;

    public RoncelineEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "ronceline", RoncelineAnims.LENGTH_TICKS, RoncelineAnims.STRIKE_TICKS);
        this.xpReward = 13;
    }

    /** Main gauche (lancer d'epines, revers). */
    private Vec3 leftHand() {
        return local(1.0F, 0.6, 1.25, -0.35);
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (entraveCooldown <= 0 && d > 2.5 && d < 11.0) return RoncelineAnims.ENTRAVE;
        if (fouetCooldown <= 0 && d < 3.7) return RoncelineAnims.FOUET;
        if (epinesCooldown <= 0 && d > 3.0 && d < 12.0) return RoncelineAnims.EPINES;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case RoncelineAnims.ENTRAVE -> {
                entraveCooldown = 150 + random.nextInt(50);
                sound(JardinsMobs.SND_RON_CALL.get(), 1.3F, 1.0F);
            }
            case RoncelineAnims.EPINES -> {
                epinesCooldown = 70 + random.nextInt(30);
                sound(JardinsMobs.SND_RON_BREATH.get(), 1.0F, 1.1F);
            }
            default -> {
                fouetCooldown = 30 + random.nextInt(14);
                sound(JardinsMobs.SND_RON_BREATH.get(), 1.0F, 0.95F + random.nextFloat() * 0.1F);
            }
        }
        fouetCooldown = Math.max(fouetCooldown, 12);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 14.0F : 4.0F;
    }

    @Override
    protected boolean movementLocked() {
        return attack == RoncelineAnims.ENTRAVE || super.movementLocked();
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        if (anim == RoncelineAnims.FOUET && tick == strikeTick(anim) - 2) sound(JardinsMobs.SND_RON_WHIP.get(), 1.4F, 0.95F + random.nextFloat() * 0.1F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case RoncelineAnims.FOUET -> lash(level);
            case RoncelineAnims.EPINES -> thorns(level, target);
            case RoncelineAnims.ENTRAVE -> snare(level, target);
            default -> {
            }
        }
    }

    private void lash(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FOUET, local(1.0F, 0.0, 1.3, 0.15), 2.9F, 9, 0, 0.0).facing(getYRot()));
        boolean any = false;
        for (LivingEntity e : cone(level, 3.8, 0.75)) {
            hit(e, 0.9);
            knock(e, position(), -0.55, 0.15);                                            // la ronce ramene sa proie
            any = true;
            level.sendParticles(p(DungeonBossRegistry.GLINT, JardinsMobs.ROSE), e.getX(), e.getY() + 1.0, e.getZ(), 6, 0.25, 0.3, 0.25, 0.04);
        }
        if (any) sound(JardinsMobs.SND_RON_LASH.get(), 1.3F, 0.95F + random.nextFloat() * 0.1F);
    }

    private void thorns(ServerLevel level, @Nullable LivingEntity target) {
        Vec3 from = leftHand();
        Vec3 aim = target != null ? target.position().add(0, target.getBbHeight() * 0.5, 0) : from.add(forward(1.0F).scale(8));
        Vec3 dir = aim.subtract(from).normalize();
        Vec3 side = new Vec3(-dir.z, 0, dir.x).normalize();
        for (int i = -2; i <= 2; i++) {
            Vec3 v = dir.add(side.scale(i * 0.16)).add(0, 0.04, 0).normalize().scale(0.75);
            MobShot.fire(level, this, STYLE_EPINE, from.add(side.scale(i * 0.08)), v, 0.4, 0.008F, 24);
        }
        sound(JardinsMobs.SND_RON_THROW.get(), 1.3F, 0.95F + random.nextFloat() * 0.1F);
        level.sendParticles(p(DungeonBossRegistry.GLINT, JardinsMobs.FEUILLE), from.x, from.y, from.z, 6, 0.15, 0.15, 0.15, 0.05);
    }

    private void snare(ServerLevel level, @Nullable LivingEntity target) {
        Vec3 hands = local(1.0F, 0.9, 0.05, 0.0);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_APPEL, hands, 1.4F, 16, 0, 0.0).facing(getYRot()));
        level.sendParticles(p(DungeonBossRegistry.DUST, JardinsMobs.TERRE), hands.x, hands.y + 0.1, hands.z, 10, 0.4, 0.05, 0.4, 0.04);
        Vec3 aim = target != null ? target.position() : position().add(forward(1.0F).scale(5));
        Vec3 at = ground(level, aim.add(0, 0.5, 0));
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_ENTRAVE, at, SNARE_R, SNARE_DELAY + 46, SNARE_DELAY, 0.8)
                .effects(0.05F, 10).facing(getYRot()));
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        if (shot.style() != STYLE_EPINE) return;
        level.playSound(null, at.x, at.y, at.z, JardinsMobs.SND_RON_THORN.get(), getSoundSource(), 0.9F, 0.95F + random.nextFloat() * 0.15F);
        level.sendParticles(p(DungeonBossRegistry.GLINT, JardinsMobs.FEUILLE), at.x, at.y, at.z, 3, 0.1, 0.1, 0.1, 0.03);
        if (direct instanceof Player pl) pl.addEffect(new MobEffectInstance(MobEffects.POISON, 50, 0), this);
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (h.style() != STYLE_ENTRAVE || event != MobHazard.EV_STRIKE) return;
        Vec3 c = h.position();
        level.playSound(null, c.x, c.y, c.z, JardinsMobs.SND_RON_BURST.get(), getSoundSource(), 1.5F, 0.95F + random.nextFloat() * 0.1F);
        level.playSound(null, c.x, c.y, c.z, JardinsMobs.SND_RON_TIGHTEN.get(), getSoundSource(), 1.2F, 1.0F);
        level.sendParticles(p(DungeonBossRegistry.DUST, JardinsMobs.TERRE), c.x, c.y + 0.1, c.z, 14, SNARE_R * 0.5, 0.05, SNARE_R * 0.5, 0.04);
        for (LivingEntity e : around(level, c, SNARE_R, 1.5)) {
            e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 40, 5), this);
            e.setDeltaMovement(Vec3.ZERO);
            e.needsSync = true;
        }
    }

    /** Pose un point sur le sol (jusqu'a 6 blocs plus bas). */
    private static Vec3 ground(ServerLevel level, Vec3 at) {
        BlockPos b = BlockPos.containing(at.x, at.y, at.z);
        for (int i = 0; i < 7; i++, b = b.below()) {
            if (!level.getBlockState(b).getCollisionShape(level, b).isEmpty()) return new Vec3(at.x, b.getY() + 1.0, at.z);
        }
        return at;
    }

    // ------------------------------------------------------------------------------------------ boucle

    @Override
    protected void serverTick(ServerLevel level) {
        if (fouetCooldown > 0) fouetCooldown--;
        if (epinesCooldown > 0) epinesCooldown--;
        if (entraveCooldown > 0) entraveCooldown--;
    }

    @Override
    protected void clientTick() {
        if (random.nextInt(9) == 0) {                                                      // la seve luit au bout du fouet et sur le coeur
            Vec3 c = local(1.0F, 0.1, 1.3, 0.0);
            level().addParticle(p(DungeonBossRegistry.GLINT, JardinsMobs.FEUILLE), c.x, c.y, c.z, 0, 0.01, 0);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        double w = getBbWidth() * 0.7;
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FANE, position(), 1.2F, 40, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.DUST, JardinsMobs.FEUILLE_SOMBRE), getX(), getY() + 0.5, getZ(), 18, w, 0.4, w, 0.03);
        level.sendParticles(p(DungeonBossRegistry.GLINT, JardinsMobs.FEUILLE), getX(), getY() + 0.6, getZ(), 10, w, 0.5, w, 0.02);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return JardinsMobs.SND_RON_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 110;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return JardinsMobs.SND_RON_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return JardinsMobs.SND_RON_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(JardinsMobs.SND_RON_STEP.get(), 0.35F, 1.0F + random.nextFloat() * 0.15F);
    }

    @Override
    protected double preferredRange() {
        return 3.0;
    }

    @Override
    protected double chaseSpeed() {
        return 1.15;
    }
}
