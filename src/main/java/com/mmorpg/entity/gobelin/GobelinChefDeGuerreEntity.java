package com.mmorpg.entity.gobelin;

import com.mmorpg.entity.FxKind;
import com.mmorpg.entity.boss.RpgBoss;
import com.mmorpg.server.Scheduler;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;

/**
 * Chef de guerre gobelin : boss de la famille des gobelins (socle {@link RpgBoss} : quatre phases, recharges plus courtes,
 * renforts de la tribu, enrage). Couleur d'effet : rouge furie (runes de feu de sa hache).
 * <ul>
 *   <li>Hache (phase 1, au contact) : balayage horizontal tres large devant lui.</li>
 *   <li>Fracas (phase 1, 3-18 blocs) : la hache fend le sol, une ligne d'eruptions de feu file vers la cible.</li>
 *   <li>Charge (phase 1, 5-20 blocs) : ruee epaule en avant (ligne annoncee), renverse tout sur son passage.</li>
 *   <li>Cor (phase 1) : souffle dans le cor de guerre (onde qui repousse) et appelle des gobelins de la tribu.</li>
 *   <li>Bombardement (phase 2) : l'artillerie de la tribu pilonne des cercles annonces (sous chaque joueur et au hasard).</li>
 *   <li>Bond (phase 3) : saut ecrasant sur la cible, onde de choc et anneau d'eruptions de feu.</li>
 * </ul>
 * Charge et bond sont des trajets scriptes (memes avec ou sans IA, comme dans la vitrine).
 */
public class GobelinChefDeGuerreEntity extends RpgBoss {
    public static final int FURIE = 0xEE3A1A, FLAMME = 0xFF8A2A;
    private static final AnimSet ANIMS = new AnimSet(GobelinChefDeGuerreAnims.LENGTH_TICKS, GobelinChefDeGuerreAnims.STRIKE_TICKS,
            GobelinChefDeGuerreAnims.LOOPING, GobelinChefDeGuerreAnims.HOLD, GobelinChefDeGuerreAnims.HACHE, GobelinChefDeGuerreAnims.MORT,
            GobelinChefDeGuerreAnims.EVEIL);
    /** Echelle de rendu (le modele des gobelins est construit a 0,5). */
    public static final float RENDER_SCALE = 1.0F;
    private int lastHurtAnim = -100;
    // trajet scripte (charge, bond)
    private Vec3 pathFrom = Vec3.ZERO, pathTo = Vec3.ZERO;
    private int pathTotal = 1, pathLeft;
    private double pathHeight;
    private boolean pathCharge;
    private final Set<UUID> chargeHit = new HashSet<>();

    public GobelinChefDeGuerreEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "gobelin_chef_de_guerre");
        this.xpReward = 80;
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
    }

    @Override
    protected AnimSet animSet() {
        return ANIMS;
    }

    /** Les attaques touchent les ennemis habituels des monstres et les mannequins, jamais un gobelin. */
    @Override
    protected boolean canHit(LivingEntity e) {
        return e != this && GoblinCreature.canHurt(this, e);
    }

    @Override
    public void playSound(SoundEvent sound, float volume, float pitch) {
        super.playSound(sound, volume, pitch);
        GoblinCreature.logSound(sound, volume, pitch);
    }

    private void sound(SoundEvent s, float vol) {
        playSound(s, vol, 0.95F + random.nextFloat() * 0.1F);
    }

    private static void soundAt(ServerLevel level, Vec3 p, SoundEvent s, float vol) {
        float pitch = 0.9F + level.getRandom().nextFloat() * 0.2F;
        level.playSound(null, p.x, p.y, p.z, s, net.minecraft.sounds.SoundSource.HOSTILE, vol, pitch);
        GoblinCreature.logSound(s, vol, pitch);
    }

    /** Tete de la hache (monde), devant et au-dessus de la main droite. */
    public Vec3 axe(float partial) {
        float yaw = Mth.lerp(partial, this.yBodyRotO, this.yBodyRot) * Mth.DEG_TO_RAD;
        Vec3 p = this.getPosition(partial);
        return new Vec3(p.x - Mth.sin(yaw) * 1.3 - Mth.cos(yaw) * 0.55, p.y + 1.6, p.z + Mth.cos(yaw) * 1.3 - Mth.sin(yaw) * 0.55);
    }

    /** Animation d'apparition (aussi jouee par la vitrine). */
    public void intro() {
        int s = playAnim(GobelinChefDeGuerreAnims.EVEIL);
        immobile(GobelinChefDeGuerreAnims.LENGTH_TICKS[GobelinChefDeGuerreAnims.EVEIL]);
        if (level() instanceof ServerLevel level) {
            Scheduler.later(level, s, () -> {
                if (!isAlive()) return;
                Vec3 p = position().add(facing().scale(1.4));
                fx(level, FxKind.SHOCKWAVE, p.add(0, 0.1, 0), 4.0, FURIE, 14);
                fx(level, FxKind.CRACKS, p, 2.5, FURIE, 40);
                debris(level, p, 14, 2.0);
                sound(GoblinRegistry.SND_CHEF_ROAR.get(), 2.5F);
            });
        }
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void defineMoves(List<Move> out) {
        move(out, "hache", GobelinChefDeGuerreAnims.HACHE, 60, 1, 0, 5.5, this::hache);
        move(out, "fracas", GobelinChefDeGuerreAnims.FRACAS, 130, 1, 3, 18, this::fracas);
        move(out, "charge", GobelinChefDeGuerreAnims.CHARGE, 170, 1, 5, 20, this::charge);
        move(out, "cor", GobelinChefDeGuerreAnims.COR, 420, 1, 0, 40, this::cor);
        move(out, "bombardement", GobelinChefDeGuerreAnims.BOMBARDEMENT, 360, 2, 0, 40, this::bombardement);
        move(out, "bond", GobelinChefDeGuerreAnims.BOND, 220, 3, 5, 20, this::bond);
    }

    private void hache(ServerLevel level) {
        int s = GobelinChefDeGuerreAnims.STRIKE_TICKS[GobelinChefDeGuerreAnims.HACHE];
        telegraphCone(level, 6.0, 80, s, ParticleTypes.FLAME);
        sound(GoblinRegistry.SND_CHEF_AXE.get(), 1.6F);
        playThen(level, GobelinChefDeGuerreAnims.HACHE, () -> {
            Vec3 f = facing();
            fx(level, FxKind.SLASH, position().add(f.scale(2.4)).add(0, 1.1, 0), 4.8, FURIE, 10);
            fx(level, FxKind.WHIRL, position().add(0, 0.9, 0), 4.2, FLAMME, 8);
            Vec3 c = position().add(f.scale(2.5));
            level.sendParticles(GoblinRegistry.EMBER.get(), c.x, c.y + 1.0, c.z, 24, 1.6, 0.5, 1.6, 0.08);
            int n = hitCone(f, 6.0, 80, 1.35 * damageMultiplier(), e -> {
                knock(e, 1.0, 0.35);
                e.igniteForSeconds(3);
            });
            if (n > 0) sound(GoblinRegistry.SND_CHEF_IMPACT.get(), 1.4F);
        });
    }

    private void fracas(ServerLevel level) {
        Vec3 dir = dirTo(aim());
        int s = GobelinChefDeGuerreAnims.STRIKE_TICKS[GobelinChefDeGuerreAnims.FRACAS];
        telegraphLine(level, dir, 16, FURIE, s + 6);
        sound(GoblinRegistry.SND_CHEF_ROAR.get(), 1.0F);
        playThen(level, GobelinChefDeGuerreAnims.FRACAS, () -> {
            Vec3 d = facing();
            Vec3 start = position().add(d.scale(1.6));
            sound(GoblinRegistry.SND_CHEF_SLAM.get(), 2.0F);
            fx(level, FxKind.SHOCKWAVE, start.add(0, 0.1, 0), 2.6, FURIE, 12);
            fx(level, FxKind.CRACKS, start, 2.2, FURIE, 50);
            debris(level, start, 12, 1.2);
            for (int k = 0; k < 9; k++) {
                Vec3 p = start.add(d.scale(1.0 + 1.7 * k));
                Scheduler.later(level, 2 + 2 * k, () -> {
                    if (isAlive()) eruption(level, ground(level, p), 1.5, 1.0 * damageMultiplier(), true);
                });
            }
        });
    }

    /** Eruption de feu : colonne de flammes, eclats, degats et brulure dans un petit cercle. */
    private void eruption(ServerLevel level, Vec3 g, double r, double mult, boolean sfx) {
        fx(level, FxKind.PILLAR, g.add(0, 0.05, 0), r * 0.7, FURIE, 14);
        fx(level, FxKind.BURST, g.add(0, 0.3, 0), r, FLAMME, 10);
        fx(level, FxKind.CRACKS, g.add(0, 0.03, 0), r * 0.9, FURIE, 40);
        level.sendParticles(ParticleTypes.FLAME, g.x, g.y + 0.4, g.z, 14, r * 0.3, 0.6, r * 0.3, 0.06);
        level.sendParticles(GoblinRegistry.EMBER.get(), g.x, g.y + 0.6, g.z, 10, r * 0.3, 0.8, r * 0.3, 0.12);
        level.sendParticles(ParticleTypes.LAVA, g.x, g.y + 0.3, g.z, 3, 0.3, 0.1, 0.3, 0);
        debris(level, g, 4, 0.6);
        hitCircle(g, r, mult, e -> {
            e.igniteForSeconds(4);
            if (com.mmorpg.combat.CrowdControl.allow(e)) {
                e.push(0, 0.45, 0);
                e.needsSync = true;
            }
        });
        if (sfx) soundAt(level, g, GoblinRegistry.SND_CHEF_ERUPT.get(), 1.2F);
    }

    private void charge(ServerLevel level) {
        Vec3 dir = dirTo(aim());
        double dist = Mth.clamp(aim().distanceTo(position()) + 2.0, 6.0, 14.0);
        int s = GobelinChefDeGuerreAnims.STRIKE_TICKS[GobelinChefDeGuerreAnims.CHARGE];
        telegraphLine(level, dir, dist, FURIE, s + 10);
        sound(GoblinRegistry.SND_CHEF_ROAR.get(), 1.2F);
        playThen(level, GobelinChefDeGuerreAnims.CHARGE, () -> {
            Vec3 d = facing();
            sound(GoblinRegistry.SND_CHEF_CHARGE.get(), 1.8F);
            chargeHit.clear();
            path(position().add(d.scale(dist)), (int) Math.ceil(dist / 0.85), 0, true);
        });
    }

    private void cor(ServerLevel level) {
        playThen(level, GobelinChefDeGuerreAnims.COR, () -> {
            sound(GoblinRegistry.SND_CHEF_HORN.get(), 2.4F);
            Vec3 c = position();
            fx(level, FxKind.RING, c.add(0, 0.2, 0), 7.0, FURIE, 16);
            fx(level, FxKind.SHOCKWAVE, c.add(0, 0.1, 0), 7.0, FLAMME, 18);
            Scheduler.later(level, 8, () -> {
                if (isAlive()) fx(level, FxKind.RING, position().add(0, 0.2, 0), 9.0, FURIE, 14);
            });
            hitCircle(c, 7.0, 0.4 * damageMultiplier(), e -> {
                knock(e, 1.4, 0.35);
                e.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 120, 0), this);
            });
            addEffect(new MobEffectInstance(MobEffects.STRENGTH, 200, 0, false, false));
            for (GoblinCreature g : level.getEntitiesOfClass(GoblinCreature.class, getBoundingBox().inflate(16))) {
                g.addEffect(new MobEffectInstance(MobEffects.STRENGTH, 200, 0));
                g.addEffect(new MobEffectInstance(MobEffects.SPEED, 200, 0));
            }
            level.sendParticles(GoblinRegistry.EMBER.get(), c.x, c.y + 1.5, c.z, 30, 1.0, 0.8, 1.0, 0.1);
            Scheduler.later(level, 6, () -> {
                if (isAlive()) summonAdds(level, combatPhase() >= 3 ? 3 : 2, 5);
            });
        });
    }

    private void bombardement(ServerLevel level) {
        sound(GoblinRegistry.SND_CHEF_BARRAGE.get(), 2.0F);
        playThen(level, GobelinChefDeGuerreAnims.BOMBARDEMENT, () -> {
            List<Vec3> spots = new ArrayList<>();
            spots.add(aim());
            for (var p : foes(level, 40)) if (p.position().distanceTo(aim()) > 1) spots.add(p.position());
            for (int i = 0; i < 4 + 2 * combatPhase(); i++) spots.add(randomSpot(3));
            int flight = 22;
            for (int i = 0; i < spots.size(); i++) {
                Vec3 g = ground(level, spots.get(i));
                int when = 4 + i * 5;
                telegraph(level, g.add(0, 0.05, 0), GobelinArtificierEntity.BOMB_RADIUS, FURIE, when + flight + 2);
                Scheduler.later(level, when, () -> {
                    if (!isAlive()) return;
                    double a = random.nextDouble() * Math.PI * 2;
                    Vec3 from = g.add(Math.cos(a) * 3.0, 16.0, Math.sin(a) * 3.0);
                    GoblinShotEntity.lob(level, this, GoblinShotEntity.BOMB, 1.1 * damageMultiplier(), from, g.add(0, 0.2, 0), flight);
                    soundAt(level, g.add(0, 6, 0), GoblinRegistry.SND_CHEF_WHISTLE.get(), 1.2F);
                });
            }
        });
    }

    private void bond(ServerLevel level) {
        Vec3 landing = ground(level, aim());
        int s = GobelinChefDeGuerreAnims.STRIKE_TICKS[GobelinChefDeGuerreAnims.BOND];
        int lift = 8;
        telegraph(level, landing.add(0, 0.05, 0), 5.5, FURIE, s + 2);
        sound(GoblinRegistry.SND_CHEF_LEAP.get(), 1.6F);
        Scheduler.later(level, lift, () -> {
            if (!isAlive()) return;
            Vec3 d = landing.subtract(position());
            Vec3 to = d.horizontalDistance() > 1.6 ? landing.subtract(new Vec3(d.x, 0, d.z).normalize().scale(1.2)) : position();
            path(new Vec3(to.x, landing.y, to.z), s - lift, 4.5, false);
        });
        Scheduler.later(level, s, () -> {
            if (!isAlive()) return;
            Vec3 c = position();
            sound(GoblinRegistry.SND_CHEF_LAND.get(), 2.4F);
            fx(level, FxKind.SHOCKWAVE, c.add(0, 0.1, 0), 5.5, FURIE, 16);
            fx(level, FxKind.CRACKS, c, 4.0, FURIE, 50);
            debris(level, c, 20, 2.5);
            hitCircle(c, 5.5, 1.5 * damageMultiplier(), e -> knock(e, 1.1, 0.55));
            for (int k = 0; k < 8; k++) {
                double a = k * Math.PI / 4;
                Vec3 p = c.add(Math.cos(a) * 4.0, 0, Math.sin(a) * 4.0);
                Scheduler.later(level, 4 + k % 2 * 3, () -> eruption(level, ground(level, p), 1.3, 0.8 * damageMultiplier(), false));
            }
            Scheduler.later(level, 4, () -> soundAt(level, c, GoblinRegistry.SND_CHEF_ERUPT.get(), 1.6F));
        });
    }

    // ------------------------------------------------------------------------------------------ trajets scriptes

    private void path(Vec3 to, int ticks, double height, boolean charge) {
        pathFrom = position();
        pathTo = to;
        pathTotal = Math.max(1, ticks);
        pathLeft = pathTotal;
        pathHeight = height;
        pathCharge = charge;
        if (height > 0) setNoGravity(true);
    }

    private void tickPath(ServerLevel level) {
        pathLeft--;
        double t = 1.0 - pathLeft / (double) pathTotal;
        Vec3 p = pathFrom.lerp(pathTo, t).add(0, pathHeight * 4 * t * (1 - t), 0);
        Vec3 before = position();
        move(MoverType.SELF, p.subtract(position()));
        setDeltaMovement(Vec3.ZERO);
        needsSync = true;
        if (pathCharge) {
            Vec3 d = pathTo.subtract(pathFrom).multiply(1, 0, 1).normalize();
            level.sendParticles(ParticleTypes.CLOUD, getX(), getY() + 0.2, getZ(), 3, 0.4, 0.1, 0.4, 0.02);
            level.sendParticles(GoblinRegistry.DEBRIS.get(), getX(), getY() + 0.1, getZ(), 0, -d.x * 0.1, 0.3, -d.z * 0.1, 1.0);
            level.sendParticles(GoblinRegistry.EMBER.get(), getX(), getY() + 1.2, getZ(), 2, 0.4, 0.4, 0.4, 0.02);
            for (LivingEntity e : victims(position().add(d.scale(0.6)), getBbWidth() / 2 + 1.1)) {
                if (!chargeHit.add(e.getUUID())) continue;
                hit(List.of(e), 1.4 * damageMultiplier(), null);
                if (com.mmorpg.combat.CrowdControl.allow(e)) {
                    e.push(d.x * 1.3, 0.5, d.z * 1.3);
                    e.needsSync = true;
                }
                soundAt(level, e.position(), GoblinRegistry.SND_CHEF_IMPACT.get(), 1.5F);
            }
            if (position().distanceToSqr(before) < 0.01 && pathLeft < pathTotal - 2) pathLeft = 0;     // mur : la charge s'arrete
            if (pathLeft <= 0) {
                fx(level, FxKind.SHOCKWAVE, position().add(0, 0.1, 0), 2.5, FURIE, 10);
                debris(level, position(), 8, 1.0);
            }
        }
        if (pathLeft <= 0) setNoGravity(false);
    }

    private static void debris(ServerLevel level, Vec3 c, int n, double r) {
        for (int i = 0; i < n; i++) {
            double a = level.getRandom().nextDouble() * Math.PI * 2, rr = level.getRandom().nextDouble() * r;
            level.sendParticles(GoblinRegistry.DEBRIS.get(), c.x + Math.cos(a) * rr, c.y + 0.2, c.z + Math.sin(a) * rr, 0,
                    Math.cos(a) * 0.12, 0.3 + level.getRandom().nextDouble() * 0.25, Math.sin(a) * 0.12, 1.0);
        }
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
        if (hurt && isAlive() && !busy() && pathLeft <= 0 && tickCount - lastHurtAnim > 30) {
            lastHurtAnim = tickCount;
            playAnim(GobelinChefDeGuerreAnims.DEGATS);
        }
        return hurt;
    }

    @Override
    public void tick() {
        super.tick();
        if (this.level().isClientSide()) {
            if (this.deathTime > 0) GoblinFx.chefDeath(this);
            else GoblinFx.chefTick(this);
        } else if (this.level() instanceof ServerLevel level && this.isAlive()) {
            if (pathLeft > 0) tickPath(level);
            else if (this.isNoAi()) travel(Vec3.ZERO);              // sans IA (vitrine) : la gravite s'applique quand meme
        }
    }

    @Override
    public boolean causeFallDamage(double fallDistance, float multiplier, DamageSource source) {
        return false;
    }

    /** Attaque jouee chez le client (-1 sinon). */
    public int clientAttack() {
        for (int i = GobelinChefDeGuerreAnims.EVEIL; i < GobelinChefDeGuerreAnims.DEGATS; i++) if (animStates[i].isStarted()) return i;
        return -1;
    }

    public float animMillis(int anim) {
        return animStates[anim].getTimeInMillis(this.tickCount);
    }

    @Override
    protected @Nullable SoundEvent getAmbientSound() {
        return GoblinRegistry.SND_CHEF_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return GoblinRegistry.SND_CHEF_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return GoblinRegistry.SND_CHEF_DEATH.get();
    }

    @Override
    protected float getSoundVolume() {
        return 2.0F;
    }
}
