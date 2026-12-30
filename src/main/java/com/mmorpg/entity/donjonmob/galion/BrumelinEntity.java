package com.mmorpg.entity.donjonmob.galion;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.DungeonMob;
import com.mmorpg.entity.donjonmob.MobHazard;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Brumelin : spectre de brume du Galion des Brumes, mousse noye cousu dans sa voile ; griffes d'os, cloche de brume.
 * <ul>
 *   <li>Griffes (1,1 s, taillade 0,4 s puis revers 0,7 s) : deux coups de griffes devant lui, le revers repousse.</li>
 *   <li>Evanescence (2,2 s) : se dissout en brume (0,3 a 0,5 s, intouchable), glisse dans le dos de sa cible et en ressurgit
 *       griffe levee (1,45 s) ; taillade a 1,7 s. On l'evite en se retournant ou en s'ecartant quand la brume se reforme.</li>
 *   <li>Glas de brume (1,8 s, trois coups de cloche 0,6 / 0,8 / 1,0 s) : un banc de brouillard monte autour de la cible
 *       (3,2 blocs, 5 s) : blesse peu, ralentit et aveugle qui y reste.</li>
 * </ul>
 */
public class BrumelinEntity extends DungeonMob {
    public static final float RENDER_SCALE = 0.56F;
    /** Aspects : taillade de griffes, voile qui se dechire, volute en route, onde de la cloche, banc de brouillard, linceul a la mort. */
    public static final int STYLE_TAILLADE = 240, STYLE_VOILE = 241, STYLE_VOLUTE = 242, STYLE_GLAS = 243, STYLE_BROUILLARD = 244, STYLE_LINCEUL = 245;
    /** Evanescence : dissous, deplacement, reforme (ticks de l'animation). Glas : coups de cloche. Griffes : revers. */
    private static final int FADE = 9, MOVE = 25, BACK = 31, REVERS = 14;
    private static final int[] TOLLS = {12, 16, 20};
    private static final float FOG = 3.2F;
    private int griffesCooldown = 10, evanescenceCooldown = 60, glasCooldown = 80;
    private @Nullable Vec3 phaseTo;

    public BrumelinEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "brumelin", BrumelinAnims.LENGTH_TICKS, BrumelinAnims.STRIKE_TICKS);
        this.xpReward = 13;
    }

    /** Dissous dans la brume : invisible et intouchable. */
    public boolean faded() {
        return attack == BrumelinAnims.EVANESCENCE && attackTick >= FADE && attackTick < BACK;
    }

    /** La cloche levee au-dessus de la tete (glas). */
    private Vec3 bell() {
        return local(1.0F, 0.1, 2.75, -0.45);
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (griffesCooldown <= 0 && d < 2.8) return BrumelinAnims.GRIFFES;
        if (evanescenceCooldown <= 0 && d > 3.5 && d < 13) return BrumelinAnims.EVANESCENCE;
        if (glasCooldown <= 0 && d < 11) return BrumelinAnims.GLAS;
        return -1;
    }

    @Override
    protected double preferredRange() {
        return 2.2;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case BrumelinAnims.EVANESCENCE -> {
                evanescenceCooldown = 140 + random.nextInt(60);
                phaseTo = null;
                soundVar(GalionMobs.SND_BRU_WHISPER.get(), 1.0F);
            }
            case BrumelinAnims.GLAS -> glasCooldown = 220 + random.nextInt(80);
            default -> griffesCooldown = 26 + random.nextInt(14);
        }
        griffesCooldown = Math.max(griffesCooldown, 12);
        evanescenceCooldown = Math.max(evanescenceCooldown, 30);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        if (attack == BrumelinAnims.GRIFFES) return attackTick <= REVERS ? 14.0F : 3.0F;
        return beforeStrike ? 12.0F : 3.0F;
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        switch (anim) {
            case BrumelinAnims.GRIFFES -> {
                if (tick == REVERS) slash(level, true);
            }
            case BrumelinAnims.EVANESCENCE -> phase(level, tick, target);
            case BrumelinAnims.GLAS -> {
                for (int k = 0; k < TOLLS.length; k++) {
                    if (tick == TOLLS[k]) toll(level, k);
                }
            }
            default -> {
            }
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case BrumelinAnims.GRIFFES -> slash(level, false);
            case BrumelinAnims.EVANESCENCE -> backstab(level);
            case BrumelinAnims.GLAS -> fog(level, target);
            default -> {
            }
        }
    }

    /** Taillade (ou revers) : cone court devant lui ; le revers frappe plus fort et repousse. */
    private void slash(ServerLevel level, boolean revers) {
        sound(GalionMobs.SND_BRU_SLASH.get(), 1.2F, revers ? 0.9F : 1.05F);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_TAILLADE, local(1.0F, 0.2, 0.0, 0.0), 2.4F, 8, revers ? 1 : 0, 0.0)
                .facing(getYRot()));
        boolean any = false;
        for (LivingEntity e : cone(level, 2.7, 0.3)) {
            if (!hit(e, revers ? 0.95 : 0.8)) continue;
            any = true;
            if (revers) knock(e, position(), 0.55, 0.15);
        }
        if (any) sound(GalionMobs.SND_BRU_REND.get(), 1.1F, 0.95F + random.nextFloat() * 0.1F);
    }

    /** Evanescence : se dechire en brume, une volute file dans le dos de la cible, il s'y reforme. */
    private void phase(ServerLevel level, int tick, @Nullable LivingEntity target) {
        if (tick == 6) {
            sound(GalionMobs.SND_BRU_FADE.get(), 1.3F, 1.0F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_VOILE, position().add(0, 1.0, 0), 1.3F, 18, 0, 0.0));
        }
        if (tick == FADE) {
            Vec3 aim = target != null ? target.position() : position().add(forward(1.0F).scale(5.0));
            Vec3 d = aim.subtract(position()).multiply(1, 0, 1);
            Vec3 dir = d.lengthSqr() < 1e-3 ? forward(1.0F) : d.normalize();
            phaseTo = ground(level, aim.add(dir.scale(1.25)));
        }
        if (phaseTo == null) return;
        if (tick > FADE && tick < MOVE && tick % 2 == 0) {
            double u = (tick - FADE) / (double) (MOVE - FADE);
            Vec3 at = position().lerp(phaseTo, u).add(0, 0.9 + 0.5 * Math.sin(u * Math.PI), 0);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_VOLUTE, at, 0.8F, 14, 0, 0.0));
        }
        if (tick == MOVE) {
            teleportTo(phaseTo.x, phaseTo.y, phaseTo.z);
            if (target != null) {
                float yaw = (float) (Mth.atan2(target.getZ() - getZ(), target.getX() - getX()) * Mth.RAD_TO_DEG) - 90.0F;
                setYRot(yaw);
                yBodyRot = yaw;
                yHeadRot = yaw;
            }
            sound(GalionMobs.SND_BRU_EMERGE.get(), 1.3F, 1.0F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_VOILE, position().add(0, 1.0, 0), 1.3F, 16, 1, 0.0));
        }
    }

    /** Ressurgi dans le dos : grande taillade descendante. */
    private void backstab(ServerLevel level) {
        sound(GalionMobs.SND_BRU_SLASH.get(), 1.4F, 0.85F);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_TAILLADE, local(1.0F, 0.2, 0.0, 0.0), 2.6F, 9, 2, 0.0).facing(getYRot()));
        boolean any = false;
        for (LivingEntity e : cone(level, 2.9, 0.2)) {
            if (!hit(e, 1.2)) continue;
            any = true;
            knock(e, position(), 0.4, 0.2);
            e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 40, 1), this);
        }
        if (any) sound(GalionMobs.SND_BRU_REND.get(), 1.3F, 0.85F);
    }

    /** Un coup de cloche : onde de brume qui part de la cloche. */
    private void toll(ServerLevel level, int k) {
        Vec3 b = bell();
        level.playSound(null, b.x, b.y, b.z, GalionMobs.SND_BRU_BELL.get(), getSoundSource(), 1.8F, 1.0F - 0.04F * k);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_GLAS, b, 2.2F + 0.6F * k, 16, k, 0.0));
        level.sendParticles(p(DungeonBossRegistry.GLINT, GalionMobs.BRUME), b.x, b.y, b.z, 6, 0.2, 0.2, 0.2, 0.05);
    }

    /** Glas : le banc de brouillard monte autour de la cible. */
    private void fog(ServerLevel level, @Nullable LivingEntity target) {
        Vec3 at = ground(level, target != null ? target.position() : position().add(forward(1.0F).scale(4.0)));
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.POOL, STYLE_BROUILLARD, at, FOG, 110, 10, 0.25));
        level.playSound(null, at.x, at.y, at.z, GalionMobs.SND_BRU_FOG.get(), getSoundSource(), 1.6F, 1.0F);
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (h.style() != STYLE_BROUILLARD || event != MobHazard.EV_PULSE) return;
        for (LivingEntity e : around(level, h.position(), FOG, 2.5)) {
            if (e instanceof Player) e.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 30, 0), this);
        }
    }

    /** Pose un point sur le sol (jusqu'a 5 blocs plus bas). */
    private static Vec3 ground(ServerLevel level, Vec3 at) {
        BlockPos b = BlockPos.containing(at.x, at.y + 0.5, at.z);
        for (int i = 0; i < 6 && level.getBlockState(b.below()).isAir(); i++) b = b.below();
        return new Vec3(at.x, b.getY(), at.z);
    }

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        if (faded() && !source.is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY)) return false;
        return super.hurtServer(level, source, amount);
    }

    // ------------------------------------------------------------------------------------------ boucle

    @Override
    protected void serverTick(ServerLevel level) {
        if (griffesCooldown > 0) griffesCooldown--;
        if (evanescenceCooldown > 0) evanescenceCooldown--;
        if (glasCooldown > 0) glasCooldown--;
        if (isAlive() && tickCount % 30 == 0 && random.nextInt(3) == 0 && !faded())
            playSound(GalionMobs.SND_BRU_RUSTLE.get(), 0.4F, 0.9F + random.nextFloat() * 0.2F);
    }

    @Override
    protected void clientTick() {
        int a = clientAttack();
        boolean hidden = a == BrumelinAnims.EVANESCENCE && animMillis(a) > FADE * 50.0F && animMillis(a) < BACK * 50.0F;
        if (!hidden && random.nextInt(3) == 0) {                                          // la brume s'echappe du bas du linceul
            Vec3 b = local(1.0F, (random.nextFloat() - 0.5) * 0.4, 0.15 + random.nextFloat() * 0.3, (random.nextFloat() - 0.5) * 0.4);
            level().addParticle(p(DungeonBossRegistry.GLINT, GalionMobs.BRUME), b.x, b.y, b.z, 0, -0.01, 0);
        }
    }

    @Override
    public void die(DamageSource source) {
        super.die(source);
        if (level() instanceof ServerLevel level && isDeadOrDying()) {
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_LINCEUL, position(), 1.6F, deathTicks() + 30, 0, 0.0));
        }
    }

    @Override
    protected void clientDeathTick() {
        if (deathTime > 12 && random.nextInt(2) == 0) {
            Vec3 b = position().add((random.nextFloat() - 0.5) * 1.0, 0.1 + random.nextFloat() * 0.4, (random.nextFloat() - 0.5) * 1.0);
            level().addParticle(p(DungeonBossRegistry.GLINT, GalionMobs.BRUME), b.x, b.y, b.z, 0, 0.04, 0);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.sendParticles(p(DungeonBossRegistry.GLINT, GalionMobs.BRUME), getX(), getY() + 0.3, getZ(), 26, 0.6, 0.25, 0.6, 0.05);
        level.sendParticles(p(DungeonBossRegistry.DUST, 0x56666C), getX(), getY() + 0.2, getZ(), 14, 0.6, 0.1, 0.6, 0.02);
        level.playSound(null, getX(), getY(), getZ(), GalionMobs.SND_BRU_FADE.get(), getSoundSource(), 0.9F, 0.8F);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return random.nextInt(3) == 0 ? GalionMobs.SND_BRU_AMBIENT.get() : GalionMobs.SND_BRU_WHISPER.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return GalionMobs.SND_BRU_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return GalionMobs.SND_BRU_DEATH.get();
    }
}
