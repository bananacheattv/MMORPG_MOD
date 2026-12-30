package com.mmorpg.entity.donjonmob.grotte;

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
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Filandre : araignee de mycelium de la Grotte Mycelienne.
 * <ul>
 *   <li>Morsure (0,9 s, frappe 0,45 s) : se cabre, plonge et mord (2,4 blocs) : poison.</li>
 *   <li>Toile (1,3 s, jet 0,7 s) : releve l'abdomen et projette une boule de soie qui s'etale en toile collante au sol
 *       (rayon 2,2) : ralentit fort qui reste dedans.</li>
 *   <li>Bond (1,4 s, reception 0,85 s) : se tasse et bondit sur sa cible (jusqu'a 7 blocs) ; a la reception, des fils de
 *       mycelium jaillissent tout autour et repoussent.</li>
 * </ul>
 */
public class FilandreEntity extends DungeonMob {
    public static final float RENDER_SCALE = 0.75F;
    /** Aspects : morsure, boule de soie (tir), toile au sol, fils de la reception, poussiere du bond. */
    public static final int STYLE_MORSURE = 280, STYLE_BOULE = 281, STYLE_TOILE = 282, STYLE_FILS = 283, STYLE_ENVOL = 284;
    private static final int LEAP_START = 9;
    private static final float WEB_R = 2.2F;
    private int morsureCooldown = 10, toileCooldown = 40, bondCooldown = 60;
    private @Nullable Vec3 leapFrom, leapTo;

    public FilandreEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "filandre", FilandreAnims.LENGTH_TICKS, FilandreAnims.STRIKE_TICKS);
        this.xpReward = 11;
    }

    /** Crochets (devant, bas). */
    private Vec3 fangs() {
        return local(1.0F, 1.1, 0.35, 0.0);
    }

    /** Filieres, abdomen releve (au-dessus du dos). */
    private Vec3 spinnerets() {
        return local(1.0F, 0.1, 1.3, 0.0);
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (bondCooldown <= 0 && d > 3.5 && d < 8.0) return FilandreAnims.BOND;
        if (toileCooldown <= 0 && d > 3.0 && d < 12.0) return FilandreAnims.TOILE;
        if (morsureCooldown <= 0 && d < 2.6) return FilandreAnims.MORSURE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case FilandreAnims.BOND -> {
                bondCooldown = 150 + random.nextInt(60);
                soundVar(GrotteMobs.SND_FIL_HISS.get(), 1.1F);
                leapFrom = null;
                leapTo = null;
            }
            case FilandreAnims.TOILE -> {
                toileCooldown = 130 + random.nextInt(50);
                sound(GrotteMobs.SND_FIL_SPIN.get(), 1.2F, 1.0F);
            }
            default -> {
                morsureCooldown = 26 + random.nextInt(14);
                sound(GrotteMobs.SND_FIL_REAR.get(), 1.2F, 0.95F + random.nextFloat() * 0.1F);
            }
        }
        morsureCooldown = Math.max(morsureCooldown, 12);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return attack == FilandreAnims.BOND ? (beforeStrike ? 14.0F : 0.0F) : beforeStrike ? 12.0F : 3.0F;
    }

    @Override
    protected boolean movementLocked() {
        return attack == FilandreAnims.BOND || super.movementLocked();
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        if (anim == FilandreAnims.TOILE && tick == 8) {
            Vec3 s = spinnerets();
            level.sendParticles(p(DungeonBossRegistry.GLINT, GrotteMobs.SPORE), s.x, s.y, s.z, 6, 0.15, 0.15, 0.15, 0.02);
        }
        if (anim != FilandreAnims.BOND) return;
        int strike = strikeTick(anim);
        if (tick == LEAP_START) {                                                          // detente : choisit son point de chute
            leapFrom = position();
            Vec3 aim = target != null ? target.position() : position().add(forward(1.0F).scale(5));
            Vec3 off = position().subtract(aim).multiply(1, 0, 1);
            off = off.lengthSqr() < 1e-3 ? forward(1.0F).scale(-1) : off.normalize();
            double far = Math.min(7.0, aim.subtract(position()).multiply(1, 0, 1).length());
            Vec3 dir = aim.subtract(position()).multiply(1, 0, 1);
            dir = dir.lengthSqr() < 1e-3 ? forward(1.0F) : dir.normalize();
            leapTo = ground(level, position().add(dir.scale(Math.max(0.0, far - 1.3))).add(0, 0.5, 0));
            sound(GrotteMobs.SND_FIL_LEAP.get(), 1.3F, 0.95F + random.nextFloat() * 0.1F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ENVOL, position(), 1.2F, 12, 0, 0.0).facing(getYRot()));
            level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.TERRE), getX(), getY() + 0.1, getZ(), 10, 0.5, 0.05, 0.5, 0.04);
        }
        if (leapFrom != null && leapTo != null && tick > LEAP_START && tick <= strike) {   // vol en cloche
            float u = (tick - LEAP_START) / (float) (strike - LEAP_START);
            Vec3 at = leapFrom.lerp(leapTo, u).add(0, Math.sin(u * Math.PI) * 2.2, 0);
            move(MoverType.SELF, at.subtract(position()));
            setDeltaMovement(Vec3.ZERO);
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case FilandreAnims.MORSURE -> bite(level);
            case FilandreAnims.TOILE -> web(level, target);
            case FilandreAnims.BOND -> land(level);
            default -> {
            }
        }
    }

    private void bite(ServerLevel level) {
        Vec3 c = fangs();
        sound(GrotteMobs.SND_FIL_BITE.get(), 1.3F, 0.95F + random.nextFloat() * 0.12F);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_MORSURE, c, 1.2F, 8, 0, 0.0).facing(getYRot()));
        boolean any = false;
        for (LivingEntity e : cone(level, 2.4, 0.55)) {
            hit(e, 1.0);
            knock(e, position(), 0.25, 0.1);
            if (e instanceof Player) e.addEffect(new MobEffectInstance(MobEffects.POISON, 70, 0), this);
            any = true;
        }
        if (any) {
            sound(GrotteMobs.SND_FIL_PIERCE.get(), 1.2F, 1.0F);
            level.sendParticles(p(DungeonBossRegistry.GLINT, GrotteMobs.SPORE), c.x, c.y, c.z, 6, 0.15, 0.15, 0.15, 0.03);
        }
    }

    private void web(ServerLevel level, @Nullable LivingEntity target) {
        Vec3 from = spinnerets();
        Vec3 aim = target != null ? target.position() : position().add(forward(1.0F).scale(7));
        Vec3 to = ground(level, aim.add(0, 0.5, 0));
        int ticks = Math.max(10, Math.min(18, (int) (to.distanceTo(from) * 2.0)));
        sound(GrotteMobs.SND_FIL_WEB.get(), 1.4F, 0.95F + random.nextFloat() * 0.1F);
        level.sendParticles(p(DungeonBossRegistry.GLINT, GrotteMobs.SPORE), from.x, from.y, from.z, 8, 0.15, 0.15, 0.15, 0.04);
        MobShot.fire(level, this, STYLE_BOULE, from, MobShot.lob(from, to, 0.05F, ticks), 0.5, 0.05F, ticks + 2);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.POOL, STYLE_TOILE, to, WEB_R, ticks + 120, ticks, 0.0));
    }

    private void land(ServerLevel level) {
        Vec3 c = position();
        sound(GrotteMobs.SND_FIL_LAND.get(), 1.5F, 0.95F + random.nextFloat() * 0.1F);
        level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.TERRE), c.x, c.y + 0.1, c.z, 18, 1.0, 0.05, 1.0, 0.05);
        level.sendParticles(p(DungeonBossRegistry.GLINT, GrotteMobs.SPORE), c.x, c.y + 0.3, c.z, 10, 1.4, 0.1, 1.4, 0.02);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_FILS, c, 2.8F, 22, 2, 0.8).effects(0.4F, 30).facing(getYRot()));
        for (LivingEntity e : around(level, c, 1.5, 2.0)) {
            hit(e, 0.6);
            knock(e, c, 0.6, 0.3);
        }
        leapFrom = null;
        leapTo = null;
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        if (shot.style() != STYLE_BOULE) return;
        level.playSound(null, at.x, at.y, at.z, GrotteMobs.SND_FIL_STICK.get(), getSoundSource(), 1.2F, 0.95F + random.nextFloat() * 0.1F);
        level.sendParticles(p(DungeonBossRegistry.GLINT, GrotteMobs.SPORE), at.x, at.y + 0.2, at.z, 8, 0.4, 0.1, 0.4, 0.02);
        if (direct instanceof Player pl) pl.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 50, 2), this);
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (h.style() != STYLE_TOILE || event != MobHazard.EV_PULSE) return;
        for (LivingEntity e : around(level, h.position(), WEB_R, 1.2)) {
            if (!(e instanceof Player)) continue;
            e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 25, 3), this);
            e.setDeltaMovement(e.getDeltaMovement().multiply(0.3, 1.0, 0.3));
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
        if (morsureCooldown > 0) morsureCooldown--;
        if (toileCooldown > 0) toileCooldown--;
        if (bondCooldown > 0) bondCooldown--;
    }

    @Override
    protected void clientTick() {
        if (random.nextInt(8) == 0) {                                                      // les veines de l'abdomen luisent
            Vec3 c = local(1.0F, -0.65 - random.nextFloat() * 0.3, 0.55 + random.nextFloat() * 0.35, (random.nextFloat() - 0.5) * 0.6);
            level().addParticle(p(DungeonBossRegistry.GLINT, GrotteMobs.SPORE), c.x, c.y, c.z, 0, 0.01, 0);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        double w = getBbWidth() * 0.6;
        level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.SPORE_SOMBRE), getX(), getY() + 0.3, getZ(), 26, w, 0.2, w, 0.03);
        level.sendParticles(p(DungeonBossRegistry.GLINT, GrotteMobs.SPORE), getX(), getY() + 0.4, getZ(), 14, w, 0.3, w, 0.02);
        level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.TERRE), getX(), getY() + 0.1, getZ(), 12, w, 0.1, w, 0.02);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return GrotteMobs.SND_FIL_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 100;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return GrotteMobs.SND_FIL_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return GrotteMobs.SND_FIL_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(GrotteMobs.SND_FIL_STEP.get(), 0.4F, 0.95F + random.nextFloat() * 0.2F);
    }

    @Override
    protected double preferredRange() {
        return 2.0;
    }

    @Override
    protected double chaseSpeed() {
        return 1.15;
    }
}
