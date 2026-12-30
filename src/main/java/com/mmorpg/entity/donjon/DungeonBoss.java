package com.mmorpg.entity.donjon;

import com.mmorpg.combat.RpgCombat;
import com.mmorpg.entity.boss.RpgBoss;
import com.mmorpg.entity.dummy.TrainingDummyEntity;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * Socle des boss de donjon : attaques annoncees sur la barre de boss, entree en scene (animation d'apparition + effets),
 * reactions aux coups, zones, tirs et points faibles communs ({@link DungeonHazardEntity}, {@link DungeonShotEntity},
 * {@link DungeonWeakPoint}) dont le boss recoit les evenements pour y mettre ses sons et ses particules.
 */
public abstract class DungeonBoss extends RpgBoss {
    private int lastHurtAnim = -100;

    protected DungeonBoss(EntityType<? extends Monster> type, Level level, String key) {
        super(type, level, key);
        this.xpReward = 100;
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
    }

    /** Les boss de donjon, leurs points faibles et leurs tirs ne se blessent pas entre eux ; les mannequins sont des cibles. */
    public static boolean canHurt(@Nullable Entity owner, Entity target) {
        if (target instanceof DungeonBoss || target instanceof DungeonWeakPoint || !(target instanceof LivingEntity le) || !le.isAlive()) return false;
        if (target instanceof TrainingDummyEntity) return true;
        return owner == null || RpgCombat.isEnemy(owner, target);
    }

    @Override
    protected boolean canHit(LivingEntity e) {
        return e != this && canHurt(this, e);
    }

    // ------------------------------------------------------------------------------------------ entree en scene

    /** Joue l'apparition (animation, sons, effets) : appele a l'invocation et par la vitrine. */
    public void intro() {
        AnimSet a = animSet();
        if (a != null && a.spawn() >= 0) {
            playAnim(a.spawn());
            immobile(a.lengths()[a.spawn()]);
        }
        if (level() instanceof ServerLevel sl) onSpawnAnim(sl);
    }

    /** Animation d'apparition : renvoie l'indice de l'animation de degats (reaction aux coups), -1 sans. */
    protected abstract int hurtAnim();

    // ------------------------------------------------------------------------------------------ evenements des zones, tirs, points faibles

    /** Instant fort d'une zone du boss (apparition, frappe, pulsation) : sons et particules. */
    public void hazardEvent(ServerLevel level, DungeonHazardEntity h, int event, int step) {
    }

    /** Un tir du boss touche (direct = entite touchee, null au sol ou en fin de course). */
    public void shotHit(ServerLevel level, DungeonShotEntity shot, Vec3 at, @Nullable Entity direct) {
    }

    /** Point ou revient un tir a retour (main du lanceur). */
    public @Nullable Vec3 shotHome(DungeonShotEntity shot) {
        return position().add(0, getBbHeight() * 0.5, 0);
    }

    /** Un tir a retour fait demi-tour (au bout de sa course ou en touchant). */
    public void shotTurn(ServerLevel level, DungeonShotEntity shot) {
    }

    /** Un tir a retour est revenu (hooked : cible ramenee, ou null). */
    public void shotReturned(ServerLevel level, DungeonShotEntity shot, @Nullable LivingEntity hooked) {
    }

    public void weakPointHit(ServerLevel level, DungeonWeakPoint wp, ServerPlayer by) {
    }

    public void weakPointBroken(ServerLevel level, DungeonWeakPoint wp, @Nullable ServerPlayer by) {
    }

    /** Un joueur a frappe un point faible protege (pour punir une erreur, par ex. le mauvais miroir). */
    public void weakPointGuardedHit(ServerLevel level, DungeonWeakPoint wp, ServerPlayer by) {
    }

    // ------------------------------------------------------------------------------------------ acteur de vitrine

    /** Les mecaniques des boss de donjon (bal, communion, floraison...) immobilisent le boss : elles doivent continuer. */
    @Override
    protected boolean tickWhileImmobile() {
        return true;
    }

    /** Etiquette du figurant de la vitrine (porte-armure) : compte comme un joueur pour les mecaniques quand il n'y a personne. */
    public static final String ACTOR_TAG = "mmorpg_actor";

    /** Joueurs a portee ; sans joueur (vitrine), le figurant etiquete. */
    protected java.util.List<LivingEntity> actors(ServerLevel level, double range) {
        java.util.List<LivingEntity> out = new java.util.ArrayList<>(foes(level, range));
        if (!out.isEmpty()) return out;
        out.addAll(level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(range), e -> e.isAlive() && e.entityTags().contains(ACTOR_TAG)));
        return out;
    }

    /** Ou la vitrine doit placer son figurant pour jouer la mecanique en cours (null : nulle part). */
    public @Nullable Vec3 actorSpot() {
        return null;
    }

    /** Vitrine : le figurant doit-il frapper le boss lui-meme maintenant ? */
    public boolean showcaseStrike() {
        return false;
    }

    // ------------------------------------------------------------------------------------------ aides

    protected void sound(SoundEvent s, float vol) {
        level().playSound(null, getX(), getY() + getBbHeight() * 0.5, getZ(), s, SoundSource.HOSTILE, vol, 0.95F + random.nextFloat() * 0.1F);
    }

    protected void soundAt(Vec3 at, SoundEvent s, float vol, float pitch) {
        level().playSound(null, at.x, at.y, at.z, s, SoundSource.HOSTILE, vol, pitch);
    }

    /** Point du corps en coordonnees du monde : devant, sur le cote (droite +), au-dessus des pieds. */
    public Vec3 local(float partial, double forward, double side, double up) {
        float yaw = Mth.lerp(partial, this.yBodyRotO, this.yBodyRot) * Mth.DEG_TO_RAD;
        Vec3 p = this.getPosition(partial);
        double fx = -Mth.sin(yaw), fz = Mth.cos(yaw);
        return new Vec3(p.x + fx * forward - fz * side, p.y + up, p.z + fz * forward + fx * side);
    }

    /** Sol sous un point (jusqu'a 8 blocs plus bas). */
    public static Vec3 ground(ServerLevel level, Vec3 at) {
        BlockPos p = BlockPos.containing(at.x, at.y + 1.0, at.z);
        for (int i = 0; i < 8 && level.getBlockState(p.below()).getCollisionShape(level, p.below()).isEmpty(); i++) p = p.below();
        return new Vec3(at.x, p.getY(), at.z);
    }

    /** Pose une zone au sol sous le point indique. */
    protected DungeonHazardEntity hazard(ServerLevel level, int kind, int style, Vec3 at, float radius, int life, int delay, double mult) {
        DungeonHazardEntity h = DungeonHazardEntity.spawn(level, this, kind, style, ground(level, at), radius, life, delay, mult * damageMultiplier());
        level.addFreshEntity(h);
        return h;
    }

    /** Attaque animee jouee chez le client (-1 sinon) : pour la lueur des attaques. */
    public int clientAttack() {
        AnimSet a = animSet();
        if (a == null) return -1;
        int hurt = hurtAnim();
        for (int i = 2; i < a.lengths().length; i++) if (i != hurt && i != a.death() && animStates[i].isStarted()) return i;
        return -1;
    }

    public int strikeTicks(int anim) {
        AnimSet a = animSet();
        return a == null ? 10 : a.strikes()[anim];
    }

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        boolean hurt = super.hurtServer(level, source, amount);
        if (hurt && isAlive() && !busy() && tickCount - lastHurtAnim > 30 && hurtAnim() >= 0) {
            lastHurtAnim = tickCount;
            playAnim(hurtAnim());
        }
        return hurt;
    }

    @Override
    public void tick() {
        super.tick();
        if (this.level() instanceof ServerLevel sl && this.isNoAi() && this.isAlive()) {   // vitrine sans IA : gravite, phases, mecaniques
            showcaseDash(sl);
            travel(Vec3.ZERO);
            updatePhase(sl);
            bossTick(sl);
        }
    }

    @Override
    protected float getSoundVolume() {
        return 2.0F;
    }
}
