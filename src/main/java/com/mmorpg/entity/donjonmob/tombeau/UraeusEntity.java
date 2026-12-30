package com.mmorpg.entity.donjonmob.tombeau;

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
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Uraeus : cobra royal du Tombeau des Sables, l'oeil brulant du roi. Il garde ses distances, crache le feu du soleil et
 * fige ceux qui croisent son regard.
 * <ul>
 *   <li>Morsure (1,1 s, frappe 0,55 s) : se detend et mord devant lui (3,2 blocs) ; empoisonne.</li>
 *   <li>Crachat solaire (1,5 s, globes a 0,75 / 0,9 / 1,05 s) : trois globes de feu d'or en cloche vers la cible et de
 *       part et d'autre ; chacun embrase le sol (brasier qui brule et ralentit).</li>
 *   <li>Regard (1,8 s, frappe 0,7 s) : capuchon grand ouvert, anneaux hypnotiques devant lui (cone de 8 blocs) pendant
 *       une seconde : ralentit fortement et aveugle ceux qui restent dans son regard.</li>
 * </ul>
 */
public class UraeusEntity extends DungeonMob {
    public static final float RENDER_SCALE = 1.2F;
    /** Aspects : morsure, globe de feu (tir), brasier au sol, regard hypnotique, effondrement. */
    public static final int STYLE_MORSURE = 380, STYLE_GLOBE = 381, STYLE_BRASIER = 382, STYLE_REGARD = 383, STYLE_EFFONDRE = 384;
    private static final int[] SPITS = {15, 18, 21};
    private static final int GAZE_TICKS = 20;
    private static final double GAZE_RANGE = 8.0;
    private static final float FIRE_R = 1.4F;
    private int morsureCooldown = 10, crachatCooldown = 30, regardCooldown = 60;
    private @Nullable Vec3 spitAim;

    public UraeusEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "uraeus", UraeusAnims.LENGTH_TICKS, UraeusAnims.STRIKE_TICKS);
        this.xpReward = 15;
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (regardCooldown <= 0 && d < GAZE_RANGE - 1) return UraeusAnims.REGARD;
        if (morsureCooldown <= 0 && d < 3.0) return UraeusAnims.MORSURE;
        if (crachatCooldown <= 0 && d > 3.5 && d < 13.0) return UraeusAnims.CRACHAT;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case UraeusAnims.REGARD -> {
                regardCooldown = 160 + random.nextInt(60);
                sound(TombeauMobs.SND_URA_HOOD.get(), 1.4F, 1.0F);
            }
            case UraeusAnims.CRACHAT -> {
                crachatCooldown = 80 + random.nextInt(40);
                spitAim = target.position();
                sound(TombeauMobs.SND_URA_HOOD.get(), 1.2F, 1.1F);
            }
            default -> {
                morsureCooldown = 36 + random.nextInt(16);
                sound(TombeauMobs.SND_URA_HISS.get(), 1.3F, 1.05F + random.nextFloat() * 0.1F);
            }
        }
        morsureCooldown = Math.max(morsureCooldown, 14);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 16.0F : 5.0F;
    }

    @Override
    protected boolean movementLocked() {
        return attack >= 0 || super.movementLocked();
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        if (anim == UraeusAnims.CRACHAT) {
            for (int k = 0; k < SPITS.length; k++) {
                if (tick == SPITS[k]) spit(level, target, k - 1);
            }
        } else if (anim == UraeusAnims.REGARD) {
            int s = strikeTick(anim);
            if (tick > s && tick < s + GAZE_TICKS && (tick - s) % 5 == 0) gaze(level, false);
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case UraeusAnims.MORSURE -> bite(level);
            case UraeusAnims.REGARD -> {
                sound(TombeauMobs.SND_URA_GAZE.get(), 1.6F, 1.0F);
                Vec3 eye = local(1.0F, 0.5, 1.75, 0.0);
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_REGARD, eye, (float) GAZE_RANGE, GAZE_TICKS + 10, 0, 0.0).facing(getYRot()));
                gaze(level, true);
            }
            default -> {
            }
        }
    }

    /** Morsure : la tete se detend devant lui. */
    private void bite(ServerLevel level) {
        Vec3 c = local(1.0F, 1.6, 1.3, 0.0);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_MORSURE, c, 1.2F, 10, 0, 0.0).facing(getYRot()));
        boolean any = false;
        for (LivingEntity e : cone(level, 3.2, 0.6)) {
            if (!hit(e, 1.0)) continue;
            any = true;
            e.addEffect(new MobEffectInstance(MobEffects.POISON, 70, 0), this);
            Vec3 at = e.position().add(0, e.getBbHeight() * 0.6, 0);
            level.sendParticles(p(DungeonBossRegistry.GLINT, TombeauMobs.CORNALINE), at.x, at.y, at.z, 6, 0.2, 0.2, 0.2, 0.04);
        }
        sound(any ? TombeauMobs.SND_URA_BITE.get() : TombeauMobs.SND_URA_HISS.get(), 1.3F, 0.95F + random.nextFloat() * 0.1F);
    }

    /** Un globe de feu d'or : en cloche vers la cible (k = -1, 0, 1 : a gauche, dessus, a droite). */
    private void spit(ServerLevel level, @Nullable LivingEntity target, int k) {
        Vec3 from = local(1.0F, 0.75, 1.75, 0.0);
        Vec3 aim = target != null ? target.position() : spitAim != null ? spitAim : position().add(forward(1.0F).scale(7));
        Vec3 dir = aim.subtract(position()).multiply(1, 0, 1);
        if (dir.lengthSqr() < 1e-3) dir = forward(1.0F);
        dir = dir.normalize();
        Vec3 side = new Vec3(-dir.z, 0, dir.x);
        Vec3 to = ground(level, aim.add(side.scale(k * 2.0)).add(dir.scale(k == 0 ? 0.0 : -0.8)));
        int ticks = 14 + Math.abs(k) * 2;
        MobShot.fire(level, this, STYLE_GLOBE, from, MobShot.lob(from, to, 0.05F, ticks), 0.6, 0.05F, ticks + 2);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.POOL, STYLE_BRASIER, to, FIRE_R, ticks + 64, ticks, 0.3));
        sound(TombeauMobs.SND_URA_SPIT.get(), 1.4F, 0.95F + random.nextFloat() * 0.15F);
        level.sendParticles(p(DungeonBossRegistry.GLINT, TombeauMobs.SOLEIL), from.x, from.y, from.z, 6, 0.1, 0.1, 0.1, 0.05);
    }

    /** Regard : ceux qui restent dans le cone sont ralentis et aveugles. */
    private void gaze(ServerLevel level, boolean first) {
        for (LivingEntity e : cone(level, GAZE_RANGE, 0.75)) {
            if (first) hit(e, 0.4);
            e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 40, 2), this);
            e.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 30, 0), this);
        }
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        if (shot.style() != STYLE_GLOBE) return;
        if (direct instanceof LivingEntity e) e.igniteForSeconds(2.0F);
        level.sendParticles(p(DungeonBossRegistry.GLINT, TombeauMobs.SOLEIL), at.x, at.y + 0.2, at.z, 10, 0.4, 0.2, 0.4, 0.06);
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (h.style() != STYLE_BRASIER || event != MobHazard.EV_PULSE) return;
        if (index == h.delay()) {                                                           // le globe touche le sol et s'embrase
            level.playSound(null, h.getX(), h.getY(), h.getZ(), TombeauMobs.SND_URA_FLARE.get(), getSoundSource(), 1.3F, 0.9F + random.nextFloat() * 0.2F);
            level.sendParticles(p(DungeonBossRegistry.GLINT, TombeauMobs.SOLEIL), h.getX(), h.getY() + 0.3, h.getZ(), 12, 0.5, 0.3, 0.5, 0.08);
        }
        for (LivingEntity e : around(level, h.position(), FIRE_R, 1.5)) e.igniteForSeconds(2.0F);
    }

    private static Vec3 ground(ServerLevel level, Vec3 at) {
        BlockPos b = BlockPos.containing(at.x, at.y + 0.5, at.z);
        for (int i = 0; i < 6; i++, b = b.below()) {
            if (!level.getBlockState(b).getCollisionShape(level, b).isEmpty()) return new Vec3(at.x, b.getY() + 1.0, at.z);
        }
        return at;
    }

    // ------------------------------------------------------------------------------------------ boucle

    @Override
    protected void serverTick(ServerLevel level) {
        if (morsureCooldown > 0) morsureCooldown--;
        if (crachatCooldown > 0) crachatCooldown--;
        if (regardCooldown > 0) regardCooldown--;
    }

    @Override
    protected void clientTick() {
        if (random.nextInt(10) == 0) {                                                      // les yeux brulent
            Vec3 c = local(1.0F, 0.35, 1.85, (random.nextBoolean() ? 1 : -1) * 0.17);
            level().addParticle(p(DungeonBossRegistry.GLINT, TombeauMobs.CORNALINE), c.x, c.y, c.z, 0, 0.01, 0);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_EFFONDRE, position(), 1.4F, 50, 0, 0.0).facing(getYRot()));
        double w = getBbWidth() * 0.7;
        level.sendParticles(p(DungeonBossRegistry.GLINT, TombeauMobs.OR), getX(), getY() + 0.4, getZ(), 16, w, 0.3, w, 0.03);
        level.sendParticles(p(DungeonBossRegistry.GLINT, TombeauMobs.LAPIS), getX(), getY() + 0.4, getZ(), 10, w, 0.3, w, 0.03);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return TombeauMobs.SND_URA_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 120;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return TombeauMobs.SND_URA_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return TombeauMobs.SND_URA_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(TombeauMobs.SND_URA_STEP.get(), 0.35F, 0.95F + random.nextFloat() * 0.15F);
    }

    @Override
    protected double preferredRange() {
        return 5.0;
    }
}
