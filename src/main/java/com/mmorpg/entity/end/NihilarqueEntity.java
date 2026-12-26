package com.mmorpg.entity.end;

import com.mmorpg.entity.FxKind;
import com.mmorpg.entity.boss.RpgBoss;
import com.mmorpg.server.Scheduler;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.ArrayList;
import java.util.List;

/**
 * Nihilarque, l'Archonte du Neant : boss de la famille de l'End, souverain du Dracith, du Necrith, du Golith, du Javelith et
 * du Fendith. Titan flottant a la glaive de neant. Quatre phases (socle {@link RpgBoss} : recharges plus courtes, renforts,
 * enrage).
 * <ul>
 *   <li>Fauchage (phase 1, contact) : arme sa glaive et fauche devant lui (cone de 6,5 blocs) : gros recul et faiblesse.</li>
 *   <li>Orbes (phase 1, 0-26 blocs) : un orbe grossit dans sa main gauche puis eclate en une salve d'orbes a tete chercheuse.</li>
 *   <li>Failles (phase 1, 0-28 blocs) : plaque les paumes vers le sol ; des failles s'ouvrent sous chaque ennemi et un peu
 *       partout, les pointes jaillissent un instant plus tard (on s'ecarte).</li>
 *   <li>Pics (phase 2) : plante sa glaive ; trois lignes de pointes (cinq en phase 3) filent en eventail vers la cible.</li>
 *   <li>Appel (phase 2) : brandit la glaive vers le ciel, ses serviteurs accourent.</li>
 *   <li>Singularite (phase 3) : s'eleve bras ouverts, un trou noir aspire tout vers lui pendant deux secondes, puis il referme
 *       les bras : implosion (rayon 7,5). Il faut lutter contre l'aspiration et sortir du cercle.</li>
 * </ul>
 */
public class NihilarqueEntity extends RpgBoss {
    public static final float RENDER_SCALE = 0.6F;
    private static final double K = RENDER_SCALE / 0.5;
    public static final int VOID = 0xB04EE6, PALE = 0xE6CDF5;
    private static final AnimSet ANIMS = new AnimSet(NihilarqueAnims.LENGTH_TICKS, NihilarqueAnims.STRIKE_TICKS, NihilarqueAnims.LOOPING,
            NihilarqueAnims.HOLD, NihilarqueAnims.FAUCHAGE, NihilarqueAnims.MORT, NihilarqueAnims.EVEIL);
    private int lastHurtAnim = -100;

    public NihilarqueEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "nihilarque");
        this.xpReward = 100;
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
    }

    @Override
    protected AnimSet animSet() {
        return ANIMS;
    }

    @Override
    protected double preferredDistance() {
        return 0;
    }

    /** Les attaques touchent les ennemis habituels des monstres et les mannequins, jamais la famille de l'End. */
    @Override
    protected boolean canHit(LivingEntity e) {
        return e != this && EndCreature.canHurt(this, e);
    }

    private Vec3 local(float partial, double forward, double side, double up) {
        float yaw = Mth.lerp(partial, this.yBodyRotO, this.yBodyRot) * Mth.DEG_TO_RAD;
        Vec3 p = this.getPosition(partial);
        double fx = -Mth.sin(yaw), fz = Mth.cos(yaw);
        return new Vec3(p.x + fx * forward - fz * side, p.y + up, p.z + fz * forward + fx * side);
    }

    /** Coeur de neant (monde), au milieu de la cuirasse. */
    public Vec3 heart(float partial) {
        return local(partial, 0.35 * K, 0, 2.1 * K);
    }

    /** Couronne (monde), au-dessus de la tete. */
    public Vec3 crown(float partial) {
        return local(partial, 0.1 * K, 0, 3.2 * K);
    }

    /** Main gauche tendue (monde) : la ou naissent les orbes. */
    public Vec3 leftHand(float partial) {
        return local(partial, 1.0 * K, 0.55 * K, 1.9 * K);
    }

    /** Animation d'apparition (aussi jouee par la vitrine). */
    public void intro() {
        playAnim(NihilarqueAnims.EVEIL);
        sound(EndFamilyRegistry.SND_ARC_WAKE.get(), 2.0F);
        Scheduler.later((ServerLevel) level(), NihilarqueAnims.STRIKE_TICKS[NihilarqueAnims.EVEIL], () -> {
            if (!isAlive()) return;
            sound(EndFamilyRegistry.SND_ARC_ROAR.get(), 2.5F);
            fx((ServerLevel) level(), FxKind.RING, position().add(0, 0.2, 0), 7.0, VOID, 16);
        });
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void defineMoves(List<Move> out) {
        move(out, "fauchage", NihilarqueAnims.FAUCHAGE, 70, 1, 0, 6.5, this::fauchage);
        move(out, "orbes", NihilarqueAnims.ORBES, 150, 1, 0, 26, this::orbes);
        move(out, "failles", NihilarqueAnims.FAILLES, 190, 1, 0, 28, this::failles);
        move(out, "pics", NihilarqueAnims.PICS, 170, 2, 3, 22, this::pics);
        move(out, "appel", NihilarqueAnims.APPEL, 420, 2, 0, 40, this::appel);
        move(out, "singularite", NihilarqueAnims.SINGULARITE, 380, 3, 0, 40, this::singularite);
    }

    private void sound(SoundEvent s, float vol) {
        level().playSound(null, getX(), getY() + 2.0, getZ(), s, SoundSource.HOSTILE, vol, 0.95F + random.nextFloat() * 0.1F);
    }

    private void fauchage(ServerLevel level) {
        int strike = NihilarqueAnims.STRIKE_TICKS[NihilarqueAnims.FAUCHAGE];
        telegraphCone(level, 6.5, 70, strike, EndFamilyRegistry.VOID_WISP.get());
        immobile(NihilarqueAnims.LENGTH_TICKS[NihilarqueAnims.FAUCHAGE]);
        Scheduler.later(level, strike - 5, () -> {
            if (isAlive()) sound(EndFamilyRegistry.SND_ARC_SWEEP.get(), 2.0F);
        });
        playThen(level, NihilarqueAnims.FAUCHAGE, () -> {
            Vec3 f = facing();
            EndHazardEntity h = new EndHazardEntity(EndFamilyRegistry.END_HAZARD.get(), level);
            h.setup(this, EndHazardEntity.SLASH, -5.6F, EndHazardEntity.SLASH_TICKS + 3, 0.0);
            h.setPos(getX(), getY() + 1.6 * K, getZ());
            h.setYRot(getYRot());
            h.setXRot(-8.0F);
            level.addFreshEntity(h);
            Vec3 p = position().add(f.scale(3.5));
            level.sendParticles(EndFamilyRegistry.STAR_SPARK.get(), p.x, p.y + 1.2, p.z, 24, 2.0, 0.4, 2.0, 0.15);
            level.sendParticles(EndFamilyRegistry.VOID_FLAME.get(), p.x, p.y + 1.0, p.z, 16, 1.6, 0.3, 1.6, 0.05);
            hitCone(f, 6.5, 70, 1.3 * damageMultiplier(), e -> {
                knock(e, 1.2, 0.45);
                e.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 80, 0), this);
            });
        });
    }

    private void orbes(ServerLevel level) {
        Scheduler.later(level, 3, () -> {
            if (isAlive()) sound(EndFamilyRegistry.SND_ARC_ORBS.get(), 1.8F);
        });
        playThen(level, NihilarqueAnims.ORBES, () -> {
            Vec3 from = leftHand(1.0F);
            List<LivingEntity> targets = new ArrayList<>();
            if (getTarget() != null) targets.add(getTarget());
            for (var p : foes(level, 30)) if (!targets.contains(p)) targets.add(p);
            int n = 5 + combatPhase();
            level.sendParticles(EndFamilyRegistry.STAR_SPARK.get(), from.x, from.y, from.z, 20, 0.3, 0.3, 0.3, 0.2);
            level.sendParticles(EndFamilyRegistry.VOID_FLAME.get(), from.x, from.y, from.z, 12, 0.2, 0.2, 0.2, 0.08);
            for (int i = 0; i < n; i++) {
                int ii = i;
                Scheduler.later(level, 2 * i, () -> {
                    if (!isAlive()) return;
                    LivingEntity t = targets.isEmpty() ? null : targets.get(ii % targets.size());
                    Vec3 o = leftHand(1.0F);
                    Vec3 aim = t != null ? t.position().add(0, t.getBbHeight() * 0.5, 0) : o.add(facing().scale(10));
                    float spread = (ii - (n - 1) / 2.0F) * 16.0F;
                    Vec3 dir = aim.subtract(o).normalize().yRot(spread * Mth.DEG_TO_RAD).add(0, 0.25, 0).normalize();
                    EndShotEntity s = new EndShotEntity(EndFamilyRegistry.END_SHOT.get(), level);
                    s.setup(this, EndShotEntity.SEEKER, 0.7 * damageMultiplier());
                    s.setTarget(t);
                    s.setPos(o.x, o.y, o.z);
                    s.setDeltaMovement(dir.scale(0.4));
                    level.addFreshEntity(s);
                    level.playSound(null, o.x, o.y, o.z, EndFamilyRegistry.SND_NEC_ORB.get(), SoundSource.HOSTILE, 1.2F, 0.8F + random.nextFloat() * 0.15F);
                });
            }
        });
    }

    private void failles(ServerLevel level) {
        sound(EndFamilyRegistry.SND_ARC_RIFTS.get(), 2.0F);
        immobile(NihilarqueAnims.LENGTH_TICKS[NihilarqueAnims.FAILLES]);
        playThen(level, NihilarqueAnims.FAILLES, () -> {
            Vec3 c = heart(1.0F);
            level.sendParticles(EndFamilyRegistry.VOID_FLAME.get(), c.x, c.y, c.z, 24, 0.6, 0.6, 0.6, 0.1);
            fx(level, FxKind.CRACKS, position(), 3.0, VOID, 30);
            List<Vec3> spots = new ArrayList<>();
            spots.add(aim());
            for (var p : foes(level, 30)) if (p.position().distanceTo(aim()) > 2.5) spots.add(p.position());
            for (int i = 0; i < 3 + combatPhase(); i++) spots.add(randomSpot(3));
            for (int i = 0; i < spots.size(); i++) {
                Vec3 g = ground(level, spots.get(i));
                Scheduler.later(level, 3 * i, () -> {
                    if (isAlive()) hazard(level, g, EndHazardEntity.RIFT, 1.9F, EndHazardEntity.RIFT_TICKS, 1.0 * damageMultiplier());
                });
            }
        });
    }

    private void pics(ServerLevel level) {
        immobile(NihilarqueAnims.LENGTH_TICKS[NihilarqueAnims.PICS]);
        Scheduler.later(level, 4, () -> {
            if (isAlive()) sound(EndFamilyRegistry.SND_ARC_SWEEP.get(), 1.2F);
        });
        playThen(level, NihilarqueAnims.PICS, () -> {
            sound(EndFamilyRegistry.SND_ARC_SPIKES.get(), 2.0F);
            Vec3 dir = dirTo(aim()), from = position().add(dir.scale(1.6));
            level.sendParticles(EndFamilyRegistry.END_DUST.get(), from.x, getY() + 0.2, from.z, 20, 0.8, 0.1, 0.8, 0.06);
            level.sendParticles(EndFamilyRegistry.OBSIDIAN_CHIP.get(), from.x, getY() + 0.3, from.z, 14, 0.6, 0.1, 0.6, 0.25);
            fx(level, FxKind.CRACKS, from, 2.2, VOID, 30);
            int lines = combatPhase() >= 3 ? 5 : 3;
            for (int i = 0; i < lines; i++) {
                Vec3 d = dir.yRot((i - (lines - 1) / 2.0F) * 22.0F * Mth.DEG_TO_RAD);
                EndHazardEntity h = new EndHazardEntity(EndFamilyRegistry.END_HAZARD.get(), level);
                h.setup(this, EndHazardEntity.SPIKE_LINE, 1.0F, EndHazardEntity.LINE_TICKS, 1.1 * damageMultiplier());
                Vec3 g = ground(level, from);
                h.setPos(from.x, g.y + 0.02, from.z);
                h.setYRot((float) (Mth.atan2(d.z, d.x) * Mth.RAD_TO_DEG) - 90.0F);
                level.addFreshEntity(h);
            }
        });
    }

    private void appel(ServerLevel level) {
        playThen(level, NihilarqueAnims.APPEL, () -> {
            sound(EndFamilyRegistry.SND_ARC_CALL.get(), 2.4F);
            Vec3 c = crown(1.0F);
            level.sendParticles(EndFamilyRegistry.STAR_SPARK.get(), c.x, c.y, c.z, 30, 0.6, 0.6, 0.6, 0.15);
            level.sendParticles(EndFamilyRegistry.VOID_WISP.get(), c.x, c.y, c.z, 20, 0.8, 0.8, 0.8, 0.08);
            fx(level, FxKind.RING, position().add(0, 0.2, 0), 7.0, VOID, 18);
            summonAdds(level, combatPhase() >= 3 ? 3 : 2, 5);
        });
    }

    private void singularite(ServerLevel level) {
        int strike = NihilarqueAnims.STRIKE_TICKS[NihilarqueAnims.SINGULARITE];
        sound(EndFamilyRegistry.SND_ARC_ROAR.get(), 2.0F);
        immobile(NihilarqueAnims.LENGTH_TICKS[NihilarqueAnims.SINGULARITE]);
        telegraph(level, position(), 7.5, VOID, strike);
        Scheduler.later(level, 10, () -> {
            if (!isAlive()) return;
            sound(EndFamilyRegistry.SND_ARC_SINGULARITY.get(), 2.4F);
            hazard(level, position(), EndHazardEntity.SINGULARITY, 13.0F, strike - 10, 0.0);
        });
        playThen(level, NihilarqueAnims.SINGULARITE, () -> {
            sound(EndFamilyRegistry.SND_ARC_IMPLODE.get(), 2.6F);
            Vec3 c = heart(1.0F);
            level.sendParticles(EndFamilyRegistry.VOID_FLAME.get(), c.x, c.y, c.z, 50, 0.8, 0.8, 0.8, 0.25);
            level.sendParticles(EndFamilyRegistry.STAR_SPARK.get(), c.x, c.y, c.z, 40, 0.5, 0.5, 0.5, 0.45);
            hazard(level, position(), EndHazardEntity.NOVA, 7.5F, EndHazardEntity.NOVA_TICKS + 12, 1.7 * damageMultiplier());
            fx(level, FxKind.RING, position().add(0, 0.3, 0), 7.5, PALE, 14);
        });
    }

    private void hazard(ServerLevel level, Vec3 at, int kind, float radius, int life, double mult) {
        EndHazardEntity h = new EndHazardEntity(EndFamilyRegistry.END_HAZARD.get(), level);
        h.setup(this, kind, radius, life, mult);
        Vec3 g = ground(level, at);
        h.setPos(g.x, g.y + 0.02, g.z);
        level.addFreshEntity(h);
    }

    private static Vec3 ground(ServerLevel level, Vec3 at) {
        BlockPos p = BlockPos.containing(at.x, at.y + 1.0, at.z);
        for (int i = 0; i < 8 && level.getBlockState(p.below()).getCollisionShape(level, p.below()).isEmpty(); i++) p = p.below();
        return new Vec3(at.x, p.getY(), at.z);
    }

    // ------------------------------------------------------------------------------------------ reactions, effets

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        boolean hurt = super.hurtServer(level, source, amount);
        if (hurt && isAlive() && !busy() && tickCount - lastHurtAnim > 30) {
            lastHurtAnim = tickCount;
            playAnim(NihilarqueAnims.DEGATS);
        }
        return hurt;
    }

    @Override
    public void tick() {
        super.tick();
        if (this.level().isClientSide()) {
            if (this.deathTime > 0) EndFamilyFx.nihilarqueDeath(this);
            else EndFamilyFx.nihilarqueTick(this);
        } else if (this.isNoAi() && this.isAlive()) {
            travel(Vec3.ZERO);                       // sans IA (vitrine) : la gravite s'applique quand meme
        }
    }

    /** Attaque jouee chez le client (-1 sinon). */
    public int clientAttack() {
        for (int i = NihilarqueAnims.EVEIL; i < NihilarqueAnims.DEGATS; i++) if (animStates[i].isStarted()) return i;
        return -1;
    }

    public float animMillis(int anim) {
        return animStates[anim].getTimeInMillis(this.tickCount);
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        if (random.nextInt(3) == 0) playSound(EndFamilyRegistry.SND_ARC_FLOAT.get(), 0.6F, 0.9F + random.nextFloat() * 0.2F);
    }

    @Override
    protected @Nullable SoundEvent getAmbientSound() {
        return EndFamilyRegistry.SND_ARC_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return EndFamilyRegistry.SND_ARC_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return EndFamilyRegistry.SND_ARC_DEATH.get();
    }

    @Override
    protected float getSoundVolume() {
        return 2.0F;
    }
}
