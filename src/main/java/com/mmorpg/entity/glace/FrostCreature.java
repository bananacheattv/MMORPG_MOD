package com.mmorpg.entity.glace;

import com.mmorpg.combat.RpgCombat;
import com.mmorpg.entity.RpgMonster;
import com.mmorpg.entity.dummy.TrainingDummyEntity;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.AnimationState;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import org.jspecify.annotations.Nullable;

/**
 * Socle des mobs de la famille des glaces (meme style, attaques propres a chacun).
 * <p>Convention des animations (generees par art/famille_glace/generer.py) : 0 = repos, 1 = deplacement / vol / alerte,
 * puis les attaques, l'avant-derniere = degats (jouee quand il est touche hors attaque), la derniere = mort. Une attaque est lancee par {@link #startAttack} : l'animation part chez les
 * clients (evenement d'entite {@link #EVENT_ANIM} + indice), puis {@link #onAttackTick} est appele a chaque tick serveur ;
 * par defaut il appelle {@link #onStrike} a l'instant de frappe de l'animation. La mort est animee : le corps reste
 * le temps de l'animation de mort ; le givre le recouvre (couche lumineuse qui s'embrase), puis il eclate en eclats de glace et
 * en neige. {@link #chill} applique le froid de la famille (lenteur + givre a l'ecran de la cible, comme la neige poudreuse).</p>
 */
public abstract class FrostCreature extends RpgMonster {
    public static final byte EVENT_ANIM = 100;
    private static final EntityDataAccessor<Boolean> ALERT = SynchedEntityData.defineId(FrostCreature.class, EntityDataSerializers.BOOLEAN);

    public final AnimationState[] anims;
    private final int[] lengthTicks, strikeTicks;
    protected int attack = -1;
    protected int attackTick;
    protected @Nullable LivingEntity attackTarget;

    protected FrostCreature(EntityType<? extends Monster> type, Level level, String key, int[] lengthTicks, int[] strikeTicks) {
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

    /** Vitrine : distance au mannequin a laquelle jouer l'attaque anim. */
    public double showcaseDistance(int anim) {
        return 6.5;
    }

    public boolean busy() {
        return attack >= 0;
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

    /** Les attaques de la famille touchent les ennemis habituels des monstres, et aussi les mannequins d'entrainement. */
    public static boolean canHurt(@Nullable Entity owner, Entity target) {
        if (target instanceof FrostCreature || !(target instanceof LivingEntity le) || !le.isAlive()) return false;
        if (target instanceof TrainingDummyEntity) return true;
        return owner == null || RpgCombat.isEnemy(owner, target);
    }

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

    protected void serverTick(ServerLevel level) {
    }

    protected void clientTick() {
    }

    protected void clientDeathTick() {
    }

    private int lastHurtAnim = -100;

    @Override
    public boolean hurtServer(ServerLevel level, net.minecraft.world.damagesource.DamageSource source, float amount) {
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
    protected void tickDeath() {
        this.deathTime++;
        if (this.level().isClientSide()) {
            clientDeathTick();
        } else if (this.deathTime >= deathTicks() && !this.isRemoved()) {
            if (this.level() instanceof ServerLevel level) {
                double w = getBbWidth() * 0.5, h = Math.max(0.5, getBbHeight() * 0.4);
                level.sendParticles(GlaceFamilyRegistry.ICE_SHARD.get(), getX(), getY() + h, getZ(), 26, w, h * 0.6, w, 0.16);
                level.sendParticles(GlaceFamilyRegistry.SNOW_PUFF.get(), getX(), getY() + 0.2, getZ(), 16, w, 0.15, w, 0.03);
                level.sendParticles(GlaceFamilyRegistry.FROST_SPARK.get(), getX(), getY() + h, getZ(), 18, w, h * 0.6, w, 0.06);
                level.playSound(null, getX(), getY(), getZ(), GlaceFamilyRegistry.SND_SHATTER.get(), SoundSource.HOSTILE, 1.0F, 0.9F + random.nextFloat() * 0.2F);
            }
            this.level().broadcastEntityEvent(this, (byte) 60);
            this.remove(RemovalReason.KILLED);
        }
    }

    /** Froid de la famille : lenteur (niveau amp) pendant ticks, et le givre gagne l'ecran / le corps de la cible. */
    public static void chill(LivingEntity e, int ticks, int amp, @Nullable Entity source) {
        e.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.SLOWNESS, ticks, amp), source);
        int need = e.getTicksRequiredToFreeze();
        e.setTicksFrozen(Math.min(need + 20, Math.max(e.getTicksFrozen(), 0) + ticks * 2));
    }

    /** Gel : la cible est prise dans la glace (presque immobile) pendant ticks. */
    public static void freeze(LivingEntity e, int ticks, @Nullable Entity source) {
        e.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.SLOWNESS, ticks, 6), source);
        e.setTicksFrozen(e.getTicksRequiredToFreeze() + 20);
        e.setDeltaMovement(e.getDeltaMovement().multiply(0.0, 1.0, 0.0));
        e.needsSync = true;
    }

    @Override
    public boolean canFreeze() {
        return false;
    }

    @Override
    public SoundSource getSoundSource() {
        return SoundSource.HOSTILE;
    }
}
