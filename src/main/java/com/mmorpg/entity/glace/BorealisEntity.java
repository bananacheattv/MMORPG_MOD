package com.mmorpg.entity.glace;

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
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;

/**
 * Borealis, le Mammouth des Glaces : boss de la famille des glaces, le colosse qui regne sur le Cervigel, le Yetigel,
 * l'Oursigel, l'Hermigel et le Harfangel. Quatre phases (socle {@link RpgBoss} : recharges plus courtes, renforts, enrage).
 * <ul>
 *   <li>Defenses (phase 1, au contact) : baisse la tete et fauche devant lui avec ses defenses de glace (cone), projette en l'air.</li>
 *   <li>Pietinement (phase 1, au contact) : se cabre et retombe ; ecrasement au centre, puis une onde de givre file au sol
 *       jusqu'a 9 blocs (la sauter), verglas sous lui.</li>
 *   <li>Barrissement (phase 1, 0-12 blocs) : trompe au ciel, puis barrit vers l'avant : un souffle glace en cone gele sur
 *       place tout ce qu'il touche.</li>
 *   <li>Grele (phase 1, 0-26 blocs) : les cristaux du dos crachent des blocs de glace qui retombent sur des cercles annonces
 *       (un sous chaque joueur, d'autres au hasard) et laissent du verglas.</li>
 *   <li>Charge (phase 2, 6-22 blocs) : gratte le sol (ligne annoncee), puis rue tete baissee (trajet scripte) ; renverse tout,
 *       et une ligne de pics de glace jaillit derriere lui.</li>
 *   <li>Appel (phase 2) : barrit vers le ciel ; le Cervigel, le Yetigel, l'Oursigel, l'Hermigel et le Harfangel accourent.</li>
 *   <li>Hiver eternel (phase 3) : se dresse, les cristaux s'embrasent, il retombe : huit lignes de pics en etoile, une grande
 *       onde de givre et un ecrasement au centre.</li>
 * </ul>
 */
public class BorealisEntity extends RpgBoss {
    public static final float RENDER_SCALE = 0.7F;
    private static final double K = RENDER_SCALE / 0.5;
    public static final int FROST = 0x6CC6EC, PALE = 0xD8F4FF;
    /** Souffle du barrissement : duree (ticks apres la frappe), portee et demi-angle (degres). */
    public static final int BLAST_TICKS = 14;
    public static final double BLAST_RANGE = 12.0, BLAST_HALF = 30.0;
    private static final AnimSet ANIMS = new AnimSet(BorealisAnims.LENGTH_TICKS, BorealisAnims.STRIKE_TICKS, BorealisAnims.LOOPING,
            BorealisAnims.HOLD, BorealisAnims.DEFENSES, BorealisAnims.MORT, BorealisAnims.EVEIL);
    private int lastHurtAnim = -100;
    // charge scriptee
    private Vec3 pathFrom = Vec3.ZERO, pathTo = Vec3.ZERO;
    private int pathLeft, pathTotal;
    private final Set<UUID> chargeHit = new HashSet<>();

    public BorealisEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "borealis");
        this.xpReward = 110;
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

    /** Les attaques touchent les ennemis habituels des monstres et les mannequins, jamais la famille des glaces. */
    @Override
    protected boolean canHit(LivingEntity e) {
        return e != this && FrostCreature.canHurt(this, e);
    }

    private Vec3 local(float partial, double forward, double side, double up) {
        float yaw = Mth.lerp(partial, this.yBodyRotO, this.yBodyRot) * Mth.DEG_TO_RAD;
        Vec3 p = this.getPosition(partial);
        double fx = -Mth.sin(yaw), fz = Mth.cos(yaw);
        return new Vec3(p.x + fx * forward - fz * side, p.y + up, p.z + fz * forward + fx * side);
    }

    /** Couronne de cristaux sur la bosse (monde). */
    public Vec3 crystals(float partial) {
        return local(partial, 0.0, 0, 2.45 * K);
    }

    /** Bout de la trompe levee (monde), d'ou part le souffle. */
    public Vec3 trunk(float partial) {
        return local(partial, 1.75 * K, 0, 1.2 * K);
    }

    /** Pointes des defenses (monde), side = 1 droite, -1 gauche. */
    public Vec3 tusk(float partial, int side) {
        return local(partial, 1.75 * K, -0.3 * K * side, 0.75 * K);
    }

    /** Vrai pendant la ruee (client et serveur, d'apres l'animation). */
    public boolean charging() {
        int a = level().isClientSide() ? clientAttack() : -1;
        if (!level().isClientSide()) return pathLeft > 0;
        if (a != BorealisAnims.CHARGE) return false;
        float t = animMillis(a) / 50.0F;
        return t >= BorealisAnims.STRIKE_TICKS[a] && t < BorealisAnims.LENGTH_TICKS[a] - 4;
    }

    /** Animation d'apparition (aussi jouee par la vitrine). */
    public void intro() {
        playAnim(BorealisAnims.EVEIL);
        sound(GlaceFamilyRegistry.SND_BOR_WAKE.get(), 2.0F);
        Scheduler.later((ServerLevel) level(), BorealisAnims.STRIKE_TICKS[BorealisAnims.EVEIL], () -> {
            if (isAlive()) sound(GlaceFamilyRegistry.SND_BOR_TRUMPET.get(), 2.5F);
        });
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void defineMoves(List<Move> out) {
        move(out, "defenses", BorealisAnims.DEFENSES, 70, 1, 0, 6.5, this::defenses);
        move(out, "pietinement", BorealisAnims.PIETINEMENT, 170, 1, 0, 6, this::pietinement);
        move(out, "barrissement", BorealisAnims.BARRISSEMENT, 150, 1, 0, 12, this::barrissement);
        move(out, "charge", BorealisAnims.CHARGE, 180, 2, 6, 22, this::charge);
        move(out, "grele", BorealisAnims.GRELE, 200, 1, 0, 26, this::grele);
        move(out, "appel", BorealisAnims.APPEL, 420, 2, 0, 40, this::appel);
        move(out, "hiver", BorealisAnims.HIVER, 380, 3, 0, 40, this::hiver);
    }

    private void sound(SoundEvent s, float vol) {
        level().playSound(null, getX(), getY() + 2.0, getZ(), s, SoundSource.HOSTILE, vol, 0.95F + random.nextFloat() * 0.1F);
    }

    private Vec3 impact(double dist) {
        return position().add(facing().scale(dist));
    }

    private void defenses(ServerLevel level) {
        int strike = BorealisAnims.STRIKE_TICKS[BorealisAnims.DEFENSES];
        telegraphCone(level, 6.5, 60, strike, GlaceFamilyRegistry.FROST_SPARK.get());
        immobile(BorealisAnims.LENGTH_TICKS[BorealisAnims.DEFENSES]);
        Scheduler.later(level, strike - 4, () -> {
            if (isAlive()) sound(GlaceFamilyRegistry.SND_BOR_TUSKS.get(), 1.8F);
        });
        playThen(level, BorealisAnims.DEFENSES, () -> {
            Vec3 f = facing(), p = impact(3.5);
            fx(level, FxKind.SLASH, p.add(0, 1.4, 0), 4.5, PALE, 10);
            level.sendParticles(GlaceFamilyRegistry.ICE_SHARD.get(), p.x, p.y + 1.0, p.z, 24, 1.5, 0.6, 1.5, 0.15);
            level.sendParticles(GlaceFamilyRegistry.SNOW_PUFF.get(), p.x, p.y + 0.3, p.z, 20, 1.6, 0.2, 1.6, 0.08);
            hitCone(f, 6.5, 60, 1.3 * damageMultiplier(), e -> {
                knock(e, 0.9, 0.6);
                FrostCreature.chill(e, 60, 1, this);
            });
        });
    }

    private void pietinement(ServerLevel level) {
        int strike = BorealisAnims.STRIKE_TICKS[BorealisAnims.PIETINEMENT];
        telegraph(level, position(), 4.0, FROST, strike);
        immobile(BorealisAnims.LENGTH_TICKS[BorealisAnims.PIETINEMENT]);
        sound(GlaceFamilyRegistry.SND_BOR_TRUMPET.get(), 1.6F);
        playThen(level, BorealisAnims.PIETINEMENT, () -> {
            Vec3 p = impact(1.8);
            sound(GlaceFamilyRegistry.SND_BOR_CRACK.get(), 2.4F);
            fx(level, FxKind.SHOCKWAVE, p.add(0, 0.1, 0), 4.0, FROST, 12);
            level.sendParticles(GlaceFamilyRegistry.SNOW_PUFF.get(), p.x, p.y + 0.2, p.z, 40, 2.5, 0.2, 2.5, 0.12);
            level.sendParticles(GlaceFamilyRegistry.ICE_SHARD.get(), p.x, p.y + 0.3, p.z, 24, 2.0, 0.3, 2.0, 0.2);
            hitCircle(p, 4.0, 1.2 * damageMultiplier(), e -> knock(e, 0.6, 0.5));
            hazard(level, p, FrostHazardEntity.FROST_RING, 9.0F + combatPhase(), FrostHazardEntity.RING_TICKS + 10, 0.8 * damageMultiplier());
            hazard(level, p, FrostHazardEntity.ICE_PATCH, 3.5F, FrostHazardEntity.PATCH_TICKS, 0.15 * damageMultiplier());
        });
    }

    private void barrissement(ServerLevel level) {
        int strike = BorealisAnims.STRIKE_TICKS[BorealisAnims.BARRISSEMENT];
        telegraphCone(level, BLAST_RANGE, BLAST_HALF, strike, GlaceFamilyRegistry.FROST_SPARK.get());
        immobile(BorealisAnims.LENGTH_TICKS[BorealisAnims.BARRISSEMENT]);
        Scheduler.later(level, strike - 6, () -> {
            if (isAlive()) sound(GlaceFamilyRegistry.SND_BOR_TRUMPET.get(), 2.4F);
        });
        playThen(level, BorealisAnims.BARRISSEMENT, () -> {
            sound(GlaceFamilyRegistry.SND_BOR_BLAST.get(), 2.2F);
            Vec3 f = facing();
            Set<UUID> frozen = new HashSet<>();
            for (int k = 0; k < 3; k++) {                       // le souffle deferle en trois vagues
                int kk = k;
                Scheduler.later(level, 4 * k, () -> {
                    if (!isAlive()) return;
                    hitCone(f, BLAST_RANGE * (0.55 + 0.225 * kk), BLAST_HALF, 0.35 * damageMultiplier(), e -> {
                        FrostCreature.chill(e, 80, 2, this);
                        if (frozen.add(e.getUUID())) {
                            FrostCreature.freeze(e, 40, this);
                            level.sendParticles(GlaceFamilyRegistry.ICE_SHARD.get(), e.getX(), e.getY() + e.getBbHeight() * 0.5, e.getZ(), 12, 0.3, 0.5, 0.3, 0.1);
                        }
                    });
                });
            }
        });
    }

    private void charge(ServerLevel level) {
        Vec3 dir = dirTo(aim());
        double dist = Mth.clamp(aim().distanceTo(position()) + 3.0, 8.0, 16.0);
        int s = BorealisAnims.STRIKE_TICKS[BorealisAnims.CHARGE];
        telegraphLine(level, dir, dist, FROST, s + 10);
        sound(GlaceFamilyRegistry.SND_BOR_TRUMPET.get(), 1.4F);
        playThen(level, BorealisAnims.CHARGE, () -> {
            Vec3 d = facing();
            sound(GlaceFamilyRegistry.SND_BOR_CHARGE.get(), 2.2F);
            chargeHit.clear();
            pathFrom = position();
            pathTo = position().add(d.scale(dist));
            pathTotal = Math.max(1, (int) Math.ceil(dist / 0.9));
            pathLeft = pathTotal;
            immobile(pathTotal + 6);
            FrostHazardEntity line = new FrostHazardEntity(GlaceFamilyRegistry.FROST_HAZARD.get(), level);
            float yaw = (float) (Mth.atan2(d.z, d.x) * Mth.RAD_TO_DEG) - 90.0F;
            line.setupLine(this, yaw, (float) dist, 0.9 * damageMultiplier());
            Vec3 g = ground(level, position());
            line.setPos(g.x, g.y + 0.02, g.z);
            level.addFreshEntity(line);
        });
    }

    private void tickCharge(ServerLevel level) {
        pathLeft--;
        double t = 1.0 - pathLeft / (double) pathTotal;
        Vec3 p = pathFrom.lerp(pathTo, t);
        Vec3 before = position();
        move(MoverType.SELF, new Vec3(p.x - getX(), 0, p.z - getZ()));
        setDeltaMovement(0, getDeltaMovement().y, 0);
        needsSync = true;
        Vec3 d = pathTo.subtract(pathFrom).multiply(1, 0, 1).normalize();
        level.sendParticles(GlaceFamilyRegistry.SNOW_PUFF.get(), getX(), getY() + 0.2, getZ(), 6, 1.0, 0.1, 1.0, 0.06);
        for (LivingEntity e : victims(position().add(d.scale(1.6)), getBbWidth() / 2 + 1.3)) {
            if (!chargeHit.add(e.getUUID())) continue;
            hit(List.of(e), 1.5 * damageMultiplier(), null);
            if (com.mmorpg.combat.CrowdControl.allow(e)) {
                e.push(d.x * 1.5, 0.6, d.z * 1.5);
                e.needsSync = true;
            }
            FrostCreature.chill(e, 60, 1, this);
            level.playSound(null, e.getX(), e.getY(), e.getZ(), GlaceFamilyRegistry.SND_BOR_CRACK.get(), SoundSource.HOSTILE, 1.4F, 1.1F);
        }
        if (position().distanceToSqr(before) < 0.01 && pathLeft < pathTotal - 2) pathLeft = 0;     // mur : la charge s'arrete
        if (pathLeft <= 0) {
            fx(level, FxKind.SHOCKWAVE, position().add(0, 0.1, 0), 3.0, FROST, 10);
            level.sendParticles(GlaceFamilyRegistry.ICE_SHARD.get(), getX(), getY() + 0.4, getZ(), 18, 1.2, 0.3, 1.2, 0.15);
        }
    }

    private void grele(ServerLevel level) {
        sound(GlaceFamilyRegistry.SND_BOR_HAIL.get(), 2.0F);
        playThen(level, BorealisAnims.GRELE, () -> {
            List<Vec3> spots = new ArrayList<>();
            spots.add(aim());
            for (var p : foes(level, 30)) if (p.position().distanceTo(aim()) > 3) spots.add(p.position());
            for (int i = 0; i < 3 + combatPhase(); i++) spots.add(randomSpot(4));
            Vec3 c = crystals(1.0F);
            level.sendParticles(GlaceFamilyRegistry.FROST_SPARK.get(), c.x, c.y, c.z, 30, 0.8, 0.5, 0.8, 0.15);
            level.sendParticles(GlaceFamilyRegistry.ICE_SHARD.get(), c.x, c.y, c.z, 16, 0.6, 0.3, 0.6, 0.2);
            for (int i = 0; i < spots.size(); i++) {
                Vec3 g = ground(level, spots.get(i));
                int flight = 24 + 3 * i;
                telegraph(level, g, 2.6, FROST, flight + 3 * i);
                Scheduler.later(level, 3 * i, () -> {
                    if (!isAlive()) return;
                    Vec3 from = crystals(1.0F).add(0, 0.6, 0);
                    FrostShotEntity b = new FrostShotEntity(GlaceFamilyRegistry.FROST_SHOT.get(), level);
                    b.setup(this, FrostShotEntity.BOULDER, 1.2 * damageMultiplier());
                    b.setPos(from.x, from.y, from.z);
                    b.setDeltaMovement(FrostShotEntity.lob(from, g, flight, FrostShotEntity.BOULDER_GRAVITY));
                    level.addFreshEntity(b);
                    sound(GlaceFamilyRegistry.SND_BOR_HAIL.get(), 0.8F);
                });
            }
        });
    }

    private void appel(ServerLevel level) {
        playThen(level, BorealisAnims.APPEL, () -> {
            sound(GlaceFamilyRegistry.SND_BOR_TRUMPET.get(), 2.8F);
            Vec3 c = trunk(1.0F).add(0, 1.5, 0);
            level.sendParticles(GlaceFamilyRegistry.FROST_SPARK.get(), c.x, c.y, c.z, 30, 0.6, 0.8, 0.6, 0.15);
            fx(level, FxKind.RING, position().add(0, 0.2, 0), 7.0, FROST, 16);
            level.sendParticles(GlaceFamilyRegistry.SNOW_PUFF.get(), getX(), getY() + 0.1, getZ(), 30, 3.0, 0.05, 3.0, 0.05);
            summonAdds(level, combatPhase() >= 3 ? 3 : 2, 5);
        });
    }

    private void hiver(ServerLevel level) {
        sound(GlaceFamilyRegistry.SND_BOR_TRUMPET.get(), 2.6F);
        immobile(BorealisAnims.LENGTH_TICKS[BorealisAnims.HIVER]);
        telegraph(level, position(), 4.5, FROST, BorealisAnims.STRIKE_TICKS[BorealisAnims.HIVER]);
        playThen(level, BorealisAnims.HIVER, () -> {
            sound(GlaceFamilyRegistry.SND_BOR_WINTER.get(), 2.8F);
            Vec3 p = impact(1.8), c = crystals(1.0F);
            level.sendParticles(GlaceFamilyRegistry.FROST_SPARK.get(), c.x, c.y, c.z, 50, 1.0, 0.8, 1.0, 0.25);
            level.sendParticles(GlaceFamilyRegistry.SNOW_PUFF.get(), p.x, p.y + 0.2, p.z, 60, 3.5, 0.3, 3.5, 0.15);
            fx(level, FxKind.SHOCKWAVE, p.add(0, 0.1, 0), 5.0, FROST, 14);
            hitCircle(p, 4.5, 1.5 * damageMultiplier(), e -> knock(e, 1.0, 0.6));
            float base = getYRot();
            for (int k = 0; k < 8; k++) {
                FrostHazardEntity line = new FrostHazardEntity(GlaceFamilyRegistry.FROST_HAZARD.get(), level);
                line.setupLine(this, base + 45.0F * k, 10.0F + 2.0F * combatPhase(), 1.0 * damageMultiplier());
                Vec3 g = ground(level, p);
                line.setPos(g.x, g.y + 0.02, g.z);
                level.addFreshEntity(line);
            }
            hazard(level, p, FrostHazardEntity.FROST_RING, 12.0F, FrostHazardEntity.RING_TICKS + 10, 0.9 * damageMultiplier());
        });
    }

    private void hazard(ServerLevel level, Vec3 at, int kind, float radius, int life, double mult) {
        FrostHazardEntity h = new FrostHazardEntity(GlaceFamilyRegistry.FROST_HAZARD.get(), level);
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
            playAnim(BorealisAnims.DEGATS);
        }
        return hurt;
    }

    @Override
    public boolean canFreeze() {
        return false;
    }

    @Override
    public void tick() {
        super.tick();
        if (this.level().isClientSide()) {
            if (this.deathTime > 0) GlaceFamilyFx.borealisDeath(this);
            else GlaceFamilyFx.borealisTick(this);
        } else if (this.level() instanceof ServerLevel level && this.isAlive()) {
            if (pathLeft > 0) tickCharge(level);
            if (this.isNoAi()) travel(Vec3.ZERO);   // sans IA (vitrine) : la gravite s'applique quand meme
        }
    }

    /** Attaque jouee chez le client (-1 sinon). */
    public int clientAttack() {
        for (int i = BorealisAnims.EVEIL; i < BorealisAnims.DEGATS; i++) if (animStates[i].isStarted()) return i;
        return -1;
    }

    public float animMillis(int anim) {
        return animStates[anim].getTimeInMillis(this.tickCount);
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(GlaceFamilyRegistry.SND_BOR_STEP.get(), 1.0F, 0.9F + random.nextFloat() * 0.2F);
    }

    @Override
    protected @Nullable SoundEvent getAmbientSound() {
        return GlaceFamilyRegistry.SND_BOR_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return GlaceFamilyRegistry.SND_BOR_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return GlaceFamilyRegistry.SND_BOR_DEATH.get();
    }

    @Override
    protected float getSoundVolume() {
        return 2.0F;
    }
}
