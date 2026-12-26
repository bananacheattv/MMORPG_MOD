package com.mmorpg.entity.feu;

import com.mmorpg.entity.FxKind;
import com.mmorpg.entity.boss.RpgBoss;
import com.mmorpg.server.Scheduler;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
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
 * Volcarion, le Coeur du Volcan : boss de la famille de feu, le titan de basalte qui regne sur le Djinnar, le Magmasaure, le
 * Corbrase, le Serpyre et le Molossard. Quatre phases (socle {@link RpgBoss} : recharges plus courtes, renforts, enrage).
 * <ul>
 *   <li>Marteau (phase 1, au contact) : abat son marteau devant lui (cone de 7 blocs) ; le sol se fend, une onde de choc part
 *       du point d'impact (sauter l'evite).</li>
 *   <li>Balayage (phase 1, au contact) : fauche tout autour de lui avec le marteau, repousse loin.</li>
 *   <li>Meteores (phase 1, 0-26 blocs) : leve le poing au ciel ; des meteores tombent sur des cercles annonces (un sous chaque
 *       joueur, d'autres au hasard) et laissent des flaques de lave.</li>
 *   <li>Coulee (phase 2) : poing au sol, une ligne de colonnes de feu file vers la cible (le sol rougeoie avant : on s'ecarte).</li>
 *   <li>Appel (phase 2) : se frappe la poitrine et rugit ; le Djinnar, le Molossard, le Serpyre et le Corbrase accourent.</li>
 *   <li>Cataclysme (phase 3) : le coeur s'embrase, il abat les deux poings : trois murs de flammes partent de lui en anneau
 *       (s'eloigner ou passer entre deux) et des colonnes jaillissent sous chaque joueur.</li>
 * </ul>
 */
public class VolcarionEntity extends RpgBoss {
    public static final float RENDER_SCALE = 0.7F;
    private static final double K = RENDER_SCALE / 0.5;
    public static final int LAVA = 0xF06A12, HOT = 0xFFD86A;
    private static final AnimSet ANIMS = new AnimSet(VolcarionAnims.LENGTH_TICKS, VolcarionAnims.STRIKE_TICKS, VolcarionAnims.LOOPING,
            VolcarionAnims.HOLD, VolcarionAnims.MARTEAU, VolcarionAnims.MORT, VolcarionAnims.EVEIL);
    private int lastHurtAnim = -100;

    public VolcarionEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "volcarion");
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

    /** Les attaques touchent les ennemis habituels des monstres et les mannequins, jamais la famille de feu. */
    @Override
    protected boolean canHit(LivingEntity e) {
        return e != this && FlameCreature.canHurt(this, e);
    }

    private Vec3 local(float partial, double forward, double side, double up) {
        float yaw = Mth.lerp(partial, this.yBodyRotO, this.yBodyRot) * Mth.DEG_TO_RAD;
        Vec3 p = this.getPosition(partial);
        double fx = -Mth.sin(yaw), fz = Mth.cos(yaw);
        return new Vec3(p.x + fx * forward - fz * side, p.y + up, p.z + fz * forward + fx * side);
    }

    /** Coeur de magma (monde), au milieu de la poitrine. */
    public Vec3 heart(float partial) {
        return local(partial, 0.45 * K, 0, 2.05 * K);
    }

    /** Couronne de flammes (monde), au-dessus de la tete. */
    public Vec3 crown(float partial) {
        return local(partial, 0.35 * K, 0, 3.15 * K);
    }

    /** Volcan de l'epaule (monde), side = 1 droite, -1 gauche. */
    public Vec3 shoulder(float partial, int side) {
        return local(partial, 0, -0.72 * K * side, 2.6 * K);
    }

    /** Cheminee dorsale i (monde). */
    public Vec3 chimney(float partial, int i) {
        return local(partial, -0.4 * K, (i - 1) * 0.28 * K, 2.5 * K);
    }

    /** Point d'impact du marteau / des poings, devant lui au sol. */
    private Vec3 impact(double dist) {
        return position().add(facing().scale(dist));
    }

    /** Animation d'apparition (aussi jouee par la vitrine). */
    public void intro() {
        playAnim(VolcarionAnims.EVEIL);
        sound(FireFamilyRegistry.SND_BOSS_WAKE.get(), 2.0F);
        Scheduler.later((ServerLevel) level(), VolcarionAnims.STRIKE_TICKS[VolcarionAnims.EVEIL], () -> {
            if (isAlive()) sound(FireFamilyRegistry.SND_BOSS_ROAR.get(), 2.5F);
        });
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void defineMoves(List<Move> out) {
        move(out, "marteau", VolcarionAnims.MARTEAU, 70, 1, 0, 7, this::marteau);
        move(out, "balayage", VolcarionAnims.BALAYAGE, 160, 1, 0, 5.5, this::balayage);
        move(out, "meteores", VolcarionAnims.METEORES, 200, 1, 0, 26, this::meteores);
        move(out, "coulee", VolcarionAnims.COULEE, 170, 2, 3, 22, this::coulee);
        move(out, "appel", VolcarionAnims.APPEL, 420, 2, 0, 40, this::appel);
        move(out, "cataclysme", VolcarionAnims.CATACLYSME, 380, 3, 0, 40, this::cataclysme);
    }

    private void sound(SoundEvent s, float vol) {
        level().playSound(null, getX(), getY() + 2.0, getZ(), s, SoundSource.HOSTILE, vol, 0.95F + random.nextFloat() * 0.1F);
    }

    private void marteau(ServerLevel level) {
        int strike = VolcarionAnims.STRIKE_TICKS[VolcarionAnims.MARTEAU];
        telegraphCone(level, 7.0, 32, strike, FireFamilyRegistry.EMBER.get());
        Scheduler.later(level, 4, () -> {
            if (isAlive()) sound(FireFamilyRegistry.SND_BOSS_HAMMER.get(), 1.8F);
        });
        immobile(VolcarionAnims.LENGTH_TICKS[VolcarionAnims.MARTEAU]);
        playThen(level, VolcarionAnims.MARTEAU, () -> {
            Vec3 f = facing(), p = impact(4.2);
            sound(FireFamilyRegistry.SND_BOSS_CRASH.get(), 2.2F);
            level.sendParticles(FireFamilyRegistry.FLAME.get(), p.x, p.y + 0.4, p.z, 30, 1.0, 0.3, 1.0, 0.12);
            level.sendParticles(FireFamilyRegistry.ASH.get(), p.x, p.y + 0.2, p.z, 24, 1.2, 0.1, 1.2, 0.1);
            hitCone(f, 7.0, 32, 1.4 * damageMultiplier(), e -> {
                knock(e, 0.6, 0.4);
                FlameCreature.ignite(e, 3.0F);
            });
            hazard(level, p, FireHazardEntity.QUAKE, 4.5F + combatPhase() * 0.5F, FireHazardEntity.QUAKE_TICKS + 20, 0.6 * damageMultiplier());
        });
    }

    private void balayage(ServerLevel level) {
        int strike = VolcarionAnims.STRIKE_TICKS[VolcarionAnims.BALAYAGE];
        telegraph(level, position(), 5.5, LAVA, strike);
        immobile(VolcarionAnims.LENGTH_TICKS[VolcarionAnims.BALAYAGE]);
        Scheduler.later(level, strike - 4, () -> {
            if (isAlive()) sound(FireFamilyRegistry.SND_BOSS_SWEEP.get(), 1.8F);
        });
        playThen(level, VolcarionAnims.BALAYAGE, () -> {
            fx(level, FxKind.SPIN_ARC, position().add(0, 1.6, 0), 5.5, LAVA, 10);
            level.sendParticles(FireFamilyRegistry.EMBER.get(), getX(), getY() + 1.5, getZ(), 30, 2.5, 0.4, 2.5, 0.12);
            hitCircle(position(), 5.5, 1.1 * damageMultiplier(), e -> {
                knock(e, 1.6, 0.5);
                FlameCreature.ignite(e, 2.0F);
            });
        });
    }

    private void meteores(ServerLevel level) {
        sound(FireFamilyRegistry.SND_BOSS_METEORS.get(), 2.0F);
        playThen(level, VolcarionAnims.METEORES, () -> {
            List<Vec3> spots = new ArrayList<>();
            spots.add(aim());
            for (var p : foes(level, 30)) if (p.position().distanceTo(aim()) > 3) spots.add(p.position());
            for (int i = 0; i < 3 + combatPhase(); i++) spots.add(randomSpot(4));
            for (int i = 0; i < spots.size(); i++) {
                Vec3 g = ground(level, spots.get(i));
                telegraph(level, g, 2.6, LAVA, 30 + 6 * i);
                Scheduler.later(level, 6 * i + 10, () -> {
                    if (!isAlive()) return;
                    FireShotEntity m = new FireShotEntity(FireFamilyRegistry.FIRE_SHOT.get(), level);
                    m.setup(this, FireShotEntity.METEOR, 1.3 * damageMultiplier(), null);
                    m.setPos(g.x + 4.2, g.y + 9.0, g.z);                               // arrive en biais (on le voit venir)
                    m.setDeltaMovement(-0.35, -0.5, 0.0);
                    level.addFreshEntity(m);
                });
            }
        });
    }

    private void coulee(ServerLevel level) {
        playThen(level, VolcarionAnims.COULEE, () -> {
            Vec3 dir = dirTo(aim());
            sound(FireFamilyRegistry.SND_BOSS_CRASH.get(), 2.0F);
            sound(FireFamilyRegistry.SND_BOSS_FLOW.get(), 1.8F);
            fx(level, FxKind.CRACKS, impact(2.5), 2.5, LAVA, 30);
            level.sendParticles(FireFamilyRegistry.ASH.get(), getX() + dir.x * 2.5, getY() + 0.2, getZ() + dir.z * 2.5, 20, 1.0, 0.1, 1.0, 0.08);
            int n = 7 + combatPhase();
            for (int k = 0; k < n; k++) {
                Vec3 p = position().add(dir.scale(3.0 + 2.0 * k));
                Scheduler.later(level, 2 * k, () -> {
                    if (isAlive()) hazard(level, p, FireHazardEntity.PILLAR, 1.4F, FireHazardEntity.PILLAR_TICKS, 1.0 * damageMultiplier());
                });
            }
        });
    }

    private void appel(ServerLevel level) {
        Scheduler.later(level, 4, () -> {
            if (isAlive()) sound(FireFamilyRegistry.SND_BOSS_CHEST.get(), 2.0F);
        });
        playThen(level, VolcarionAnims.APPEL, () -> {
            sound(FireFamilyRegistry.SND_BOSS_ROAR.get(), 2.5F);
            Vec3 c = heart(1.0F);
            level.sendParticles(FireFamilyRegistry.FLAME.get(), c.x, c.y, c.z, 30, 0.6, 0.6, 0.6, 0.12);
            fx(level, FxKind.RING, position().add(0, 0.2, 0), 6.0, LAVA, 16);
            summonAdds(level, combatPhase() >= 3 ? 3 : 2, 5);
        });
    }

    private void cataclysme(ServerLevel level) {
        sound(FireFamilyRegistry.SND_BOSS_ROAR.get(), 2.2F);
        immobile(VolcarionAnims.LENGTH_TICKS[VolcarionAnims.CATACLYSME]);
        playThen(level, VolcarionAnims.CATACLYSME, () -> {
            sound(FireFamilyRegistry.SND_BOSS_CATACLYSM.get(), 2.5F);
            Vec3 c = heart(1.0F);
            level.sendParticles(FireFamilyRegistry.FLAME.get(), c.x, c.y, c.z, 50, 0.8, 0.8, 0.8, 0.2);
            level.sendParticles(FireFamilyRegistry.EMBER.get(), c.x, c.y, c.z, 40, 0.5, 0.5, 0.5, 0.4);
            for (int k = 0; k < 3; k++) {
                int kk = k;
                Scheduler.later(level, 12 * k, () -> {
                    if (!isAlive()) return;
                    hazard(level, position(), FireHazardEntity.RING, 9.0F + 2.0F * kk, FireHazardEntity.RING_TICKS + 10, 0.9 * damageMultiplier());
                    if (kk > 0) sound(FireFamilyRegistry.SND_HOUND_RING.get(), 2.0F);
                });
            }
            List<Vec3> spots = new ArrayList<>();
            for (var p : foes(level, 40)) spots.add(p.position());
            if (spots.isEmpty()) spots.add(aim());
            for (int i = 0; i < 2 + combatPhase(); i++) spots.add(randomSpot(5));
            for (int i = 0; i < spots.size(); i++) {
                Vec3 p = spots.get(i);
                Scheduler.later(level, 8 + 4 * i, () -> {
                    if (isAlive()) hazard(level, p, FireHazardEntity.PILLAR, 1.8F, FireHazardEntity.PILLAR_TICKS, 1.1 * damageMultiplier());
                });
            }
        });
    }

    private void hazard(ServerLevel level, Vec3 at, int kind, float radius, int life, double mult) {
        FireHazardEntity h = new FireHazardEntity(FireFamilyRegistry.FIRE_HAZARD.get(), level);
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
            playAnim(VolcarionAnims.DEGATS);
        }
        return hurt;
    }

    @Override
    public boolean fireImmune() {
        return true;
    }

    @Override
    public void tick() {
        super.tick();
        if (this.level().isClientSide()) {
            if (this.deathTime > 0) FireFamilyFx.volcarionDeath(this);
            else FireFamilyFx.volcarionTick(this);
        } else if (this.isNoAi() && this.isAlive()) {
            travel(Vec3.ZERO);                       // sans IA (vitrine) : la gravite s'applique quand meme
        }
    }

    /** Attaque jouee chez le client (-1 sinon). */
    public int clientAttack() {
        for (int i = VolcarionAnims.EVEIL; i < VolcarionAnims.DEGATS; i++) if (animStates[i].isStarted()) return i;
        return -1;
    }

    public float animMillis(int anim) {
        return animStates[anim].getTimeInMillis(this.tickCount);
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(FireFamilyRegistry.SND_BOSS_STEP.get(), 1.0F, 0.9F + random.nextFloat() * 0.2F);
    }

    @Override
    protected @Nullable SoundEvent getAmbientSound() {
        return FireFamilyRegistry.SND_BOSS_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return FireFamilyRegistry.SND_BOSS_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return FireFamilyRegistry.SND_BOSS_DEATH.get();
    }

    @Override
    protected float getSoundVolume() {
        return 2.0F;
    }
}
