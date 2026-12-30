package com.mmorpg.entity.donjonmob;

import com.mmorpg.combat.RpgCombat;
import com.mmorpg.entity.RpgMonster;
import com.mmorpg.entity.dummy.TrainingDummyEntity;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.AnimationState;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.EnumSet;
import java.util.List;

/**
 * Socle des mobs exclusifs des donjons (cinq par donjon, jamais en open world ; chacun son modele, ses sons et ses effets).
 * <p>Convention des animations (generees par art/mobs_donjons/generer.py) : 0 = repos, 1 = deplacement / vol / alerte,
 * puis les attaques, l'avant-derniere = degats (jouee quand il est touche hors attaque), la derniere = mort. Une attaque est
 * lancee par {@link #startAttack} : l'animation part chez les clients (evenement d'entite {@link #EVENT_ANIM} + indice), puis
 * {@link #onAttackTick} est appele a chaque tick serveur ; par defaut il appelle {@link #onStrike} a l'instant de frappe de
 * l'animation. L'IA commune ({@link HuntGoal}) garde la distance preferee du mob ({@link #preferredRange}) et lui demande
 * quelle attaque lancer ({@link #chooseAttack}). La mort est animee : le corps reste le temps de l'animation, puis se
 * dissipe ({@link #dissolve}).</p>
 */
public abstract class DungeonMob extends RpgMonster {
    public static final byte EVENT_ANIM = 100;
    private static final EntityDataAccessor<Boolean> ALERT = SynchedEntityData.defineId(DungeonMob.class, EntityDataSerializers.BOOLEAN);

    public final AnimationState[] anims;
    private final int[] lengthTicks, strikeTicks;
    protected int attack = -1;
    protected int attackTick;
    protected @Nullable LivingEntity attackTarget;
    /** Coups portes (tirs, zones, frappes) : pour les controles. */
    public int hitsLanded;
    private int lastHurtAnim = -100;

    protected DungeonMob(EntityType<? extends Monster> type, Level level, String key, int[] lengthTicks, int[] strikeTicks) {
        super(type, level, key);
        this.lengthTicks = lengthTicks;
        this.strikeTicks = strikeTicks;
        this.anims = new AnimationState[lengthTicks.length];
        for (int i = 0; i < anims.length; i++) anims[i] = new AnimationState();
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(ALERT, false);
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(2, new HuntGoal());
        this.goalSelector.addGoal(6, new WaterAvoidingRandomStrollGoal(this, 0.7));
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 12.0F));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    /** Vrai quand le mob a une cible (synchronise : animation d'alerte des mobs immobiles). */
    public boolean alert() {
        return this.entityData.get(ALERT);
    }

    public int hurtAnim() {
        return anims.length - 2;
    }

    public int deathAnim() {
        return anims.length - 1;
    }

    public int deathTicks() {
        return lengthTicks[deathAnim()] + 2;
    }

    public int strikeTick(int anim) {
        return strikeTicks[anim];
    }

    public int lengthTicks(int anim) {
        return lengthTicks[anim];
    }

    /** Attaque jouee en ce moment chez le client (-1 sinon). */
    public int clientAttack() {
        for (int i = 2; i < anims.length - 2; i++) if (anims[i].isStarted()) return i;
        return -1;
    }

    /** Temps (ms) depuis le debut de l'animation chez le client. */
    public float animMillis(int anim) {
        return anims[anim].getTimeInMillis(this.tickCount);
    }

    /** Montee (0 -> 1 jusqu'a la frappe) puis retombee de l'attaque en cours chez le client : sert aux lueurs. */
    public float clientCharge(float ageInTicks) {
        int a = clientAttack();
        if (a < 0) return 0.0F;
        float ms = anims[a].getTimeInMillis(ageInTicks), strike = Math.max(1, strikeTicks[a]) * 50.0F;
        return ms < strike ? ms / strike : Math.max(0.0F, 1.0F - (ms - strike) / 400.0F);
    }

    public boolean busy() {
        return attack >= 0;
    }

    public int currentAttack() {
        return attack;
    }

    /** Lance une attaque (serveur) : animation chez les clients, puis {@link #onAttackTick} a chaque tick. */
    public void startAttack(int anim, LivingEntity target) {
        if (busy() || !(this.level() instanceof ServerLevel level)) return;
        attack = anim;
        attackTick = 0;
        attackTarget = target;
        this.getNavigation().stop();
        level.broadcastEntityEvent(this, (byte) (EVENT_ANIM + anim));
        onAttackStart(level, anim, target);
    }

    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
    }

    /** Enchaine sur une autre animation au milieu d'une attaque (rebond apres une ruee, etc.) : meme cible, compteur remis a zero. */
    protected void chainAttack(ServerLevel level, int anim) {
        attack = anim;
        attackTick = 0;
        level.broadcastEntityEvent(this, (byte) (EVENT_ANIM + anim));
    }

    /** Par defaut : frappe a l'instant de frappe de l'animation. */
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        if (tick == strikeTicks[anim]) onStrike(level, anim, target);
    }

    protected abstract void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target);

    /** Vitesse de rotation vers la cible pendant une attaque (degres par tick) avant et apres la frappe. */
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 12.0F : 3.0F;
    }

    private void tickAttack(ServerLevel level) {
        if (attack < 0) return;
        attackTick++;
        LivingEntity t = attackTarget;
        if (t != null && t.isAlive()) {
            this.getLookControl().setLookAt(t, 40.0F, 30.0F);
            float yaw = (float) (Mth.atan2(t.getZ() - getZ(), t.getX() - getX()) * Mth.RAD_TO_DEG) - 90.0F;
            this.setYRot(Mth.approachDegrees(this.getYRot(), yaw, turnSpeed(attackTick < strikeTicks[attack])));
            this.yBodyRot = this.getYRot();
            this.yHeadRot = this.getYRot();
        }
        int a = attack;
        onAttackTick(level, a, attackTick, t != null && t.isAlive() ? t : null);
        if (attack == a && attackTick >= lengthTicks[a]) {
            attack = -1;
            attackTarget = null;
        }
    }

    /** Les attaques des mobs de donjon touchent les ennemis habituels des monstres, et aussi les mannequins d'entrainement. */
    public static boolean canHurt(@Nullable Entity owner, Entity target) {
        if (target instanceof DungeonMob || !(target instanceof LivingEntity le) || !le.isAlive()) return false;
        if (target instanceof TrainingDummyEntity) return true;
        return owner == null || RpgCombat.isEnemy(owner, target);
    }

    // ------------------------------------------------------------------------------------------ aides de combat

    /** Direction du regard (corps) dans le plan. */
    public Vec3 forward(float partial) {
        float yaw = Mth.lerp(partial, this.yBodyRotO, this.yBodyRot) * Mth.DEG_TO_RAD;
        return new Vec3(-Mth.sin(yaw), 0, Mth.cos(yaw));
    }

    /** Point du modele en coordonnees monde : avant (blocs), hauteur (blocs), cote (blocs, + = droite du mob). */
    public Vec3 local(float partial, double ahead, double up, double right) {
        Vec3 f = forward(partial);
        return this.getPosition(partial).add(f.scale(ahead)).add(-f.z * right, up, f.x * right);
    }

    /** Ennemis dans un cone devant le mob (portee, cosinus du demi-angle). */
    public List<LivingEntity> cone(ServerLevel level, double range, double minDot) {
        Vec3 f = forward(1.0F);
        return level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(range, 1.5, range), e -> {
            if (!canHurt(this, e)) return false;
            Vec3 d = e.position().subtract(position()).multiply(1, 0, 1);
            if (d.length() > range + e.getBbWidth() * 0.5) return false;
            return d.lengthSqr() < 0.04 || d.normalize().dot(f) >= minDot;
        });
    }

    /** Ennemis dans un rayon autour d'un point. */
    public List<LivingEntity> around(ServerLevel level, Vec3 c, double r, double height) {
        return level.getEntitiesOfClass(LivingEntity.class, new net.minecraft.world.phys.AABB(c.x - r, c.y - 1, c.z - r, c.x + r, c.y + height, c.z + r),
                e -> canHurt(this, e) && Math.hypot(e.getX() - c.x, e.getZ() - c.z) <= r + e.getBbWidth() * 0.5);
    }

    /** Coup du mob (multiplicateur de son attaque) ; compte le coup. */
    public boolean hit(LivingEntity e, double mult) {
        boolean ok = RpgCombat.mobHit(this, e, mult);
        if (ok) hitsLanded++;
        return ok;
    }

    /** Recul horizontal depuis un point, avec une hauteur. */
    public static void knock(LivingEntity e, Vec3 from, double power, double lift) {
        if (!com.mmorpg.combat.CrowdControl.allow(e)) return;
        Vec3 d = e.position().subtract(from).multiply(1, 0, 1);
        d = d.lengthSqr() < 1e-4 ? Vec3.ZERO : d.normalize().scale(power);
        e.setDeltaMovement(e.getDeltaMovement().multiply(0.3, 0, 0.3).add(d.x, lift, d.z));
        e.needsSync = true;
    }

    public void sound(SoundEvent s, float volume, float pitch) {
        playSound(s, volume, pitch);
    }

    public void soundVar(SoundEvent s, float volume) {
        playSound(s, volume, 0.92F + random.nextFloat() * 0.16F);
    }

    public void burst(ServerLevel level, ParticleOptions p, Vec3 at, int n, double spread, double speed) {
        level.sendParticles(p, at.x, at.y, at.z, n, spread, spread, spread, speed);
    }

    // ------------------------------------------------------------------------------------------ IA commune

    /** Distance a laquelle le mob aime se tenir de sa cible (corps a corps : ~2). */
    protected double preferredRange() {
        return 2.2;
    }

    /** En dessous, le mob recule (0 = jamais). */
    protected double minRange() {
        return 0.0;
    }

    /** Vitesse de poursuite (multiplicateur de navigation). */
    protected double chaseSpeed() {
        return 1.15;
    }

    /** Attaque a lancer maintenant vers la cible (indice d'animation), ou -1. Appele hors attaque, avec ligne de vue. */
    protected abstract int chooseAttack(LivingEntity target, double distance);

    /** Tick serveur des cooldowns et des effets en cours (appele toujours, meme pendant une attaque). */
    protected void serverTick(ServerLevel level) {
    }

    /** Effets client (particules) de chaque tick vivant. */
    protected void clientTick() {
    }

    /** Effets client de chaque tick d'agonie. */
    protected void clientDeathTick() {
    }

    /** Vrai si le mob doit garder sa position (enracine, tourelle). */
    protected boolean rooted() {
        return false;
    }

    /** Poursuit la cible en gardant la distance preferee, recule si on le serre, et lance l'attaque choisie. */
    protected class HuntGoal extends Goal {
        private int repath, strafe;

        public HuntGoal() {
            this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
        }

        @Override
        public boolean canUse() {
            LivingEntity t = getTarget();
            return t != null && t.isAlive();
        }

        @Override
        public boolean requiresUpdateEveryTick() {
            return true;
        }

        @Override
        public void stop() {
            getNavigation().stop();
        }

        @Override
        public void tick() {
            LivingEntity t = getTarget();
            if (t == null || busy() || movementLocked()) return;
            getLookControl().setLookAt(t, 30.0F, 30.0F);
            double d = distanceTo(t);
            double want = preferredRange();
            if (!rooted()) {
                if (minRange() > 0 && d < minRange()) {
                    if (--repath <= 0) {
                        repath = 8;
                        Vec3 away = position().subtract(t.position()).multiply(1, 0, 1);
                        if (away.lengthSqr() > 1e-4) {
                            Vec3 dest = position().add(away.normalize().scale(4.0));
                            getNavigation().moveTo(dest.x, dest.y, dest.z, chaseSpeed());
                        }
                    }
                } else if (d > want + 0.3 || !getSensing().hasLineOfSight(t)) {
                    if (--repath <= 0) {
                        repath = 6;
                        getNavigation().moveTo(t, chaseSpeed());
                    }
                } else {
                    getNavigation().stop();
                    if (want > 4 && ++strafe % 40 == 0 && random.nextBoolean()) {     // tireurs : petit pas de cote
                        Vec3 side = t.position().subtract(position()).multiply(1, 0, 1).normalize().yRot(random.nextBoolean() ? 1.57F : -1.57F);
                        Vec3 dest = position().add(side.scale(2.5));
                        getNavigation().moveTo(dest.x, dest.y, dest.z, 0.9);
                    }
                }
            }
            if (!getSensing().hasLineOfSight(t)) return;
            int a = chooseAttack(t, d);
            if (a >= 2) startAttack(a, t);
        }
    }

    /** Vrai pendant un mouvement scripte (ruee, bond, roulade) : l'IA ne pilote pas la navigation. */
    protected boolean movementLocked() {
        return false;
    }

    // ------------------------------------------------------------------------------------------ boucle

    @Override
    public void aiStep() {
        super.aiStep();
        if (this.level() instanceof ServerLevel level) {
            boolean al = getTarget() != null && getTarget().isAlive();
            if (al != alert()) this.entityData.set(ALERT, al);
            tickAttack(level);
            serverTick(level);
        } else {
            for (int i = 2; i < anims.length - 1; i++)       // fin des attaques et des degats (jouees une fois)
                if (anims[i].isStarted() && anims[i].getTimeInMillis(this.tickCount) > lengthTicks[i] * 50.0F + 100.0F) anims[i].stop();
            clientTick();
        }
    }

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        boolean hurt = super.hurtServer(level, source, amount);
        if (hurt && isAlive() && !busy() && tickCount - lastHurtAnim > 12) {
            lastHurtAnim = tickCount;
            level.broadcastEntityEvent(this, (byte) (EVENT_ANIM + hurtAnim()));
        }
        return hurt;
    }

    @Override
    public void handleEntityEvent(byte id) {
        if (id >= EVENT_ANIM && id < EVENT_ANIM + anims.length) {
            for (AnimationState s : anims) s.stop();
            anims[id - EVENT_ANIM].start(this.tickCount);
            return;
        }
        super.handleEntityEvent(id);
    }

    @Override
    public void die(DamageSource source) {
        super.die(source);
        attack = -1;
    }

    @Override
    protected void tickDeath() {
        this.deathTime++;
        if (this.level().isClientSide()) {
            clientDeathTick();
        } else if (this.deathTime >= deathTicks() && !this.isRemoved()) {
            if (this.level() instanceof ServerLevel level) dissolve(level);
            // pas de fumee blanche vanilla (evenement 60) : chaque mob se dissipe a sa facon
            this.remove(RemovalReason.KILLED);
        }
    }

    /** Fin de l'agonie (serveur) : le corps se dissipe (particules et son propres au mob). */
    protected abstract void dissolve(ServerLevel level);

    @Override
    public boolean causeFallDamage(double fallDistance, float multiplier, DamageSource source) {
        return false;
    }

    @Override
    public SoundSource getSoundSource() {
        return SoundSource.HOSTILE;
    }

    // ------------------------------------------------------------------------------------------ tirs et zones

    /** Impact d'un tir du mob (apres les degats directs) : effets propres au tir. */
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
    }

    /** Instants forts d'une zone du mob ({@link MobHazard#EV_SPAWN}, {@link MobHazard#EV_STRIKE}, {@link MobHazard#EV_PULSE}). */
    public void hazardEvent(ServerLevel level, MobHazard hazard, int event, int index) {
    }
}
