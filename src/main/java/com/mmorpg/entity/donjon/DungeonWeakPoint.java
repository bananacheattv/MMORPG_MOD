package com.mmorpg.entity.donjon;

import com.mmorpg.network.Payloads;
import com.mmorpg.server.CombatTexts;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.AnimationState;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.OwnableEntity;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/**
 * Point faible d'un boss de donjon (cristal resonnant, pilier, totem...) : il ne meurt pas par les degats ; chaque coup d'un
 * joueur (melee, fleche, competence) compte pour un, au plus toutes les 6 ticks par joueur, et il se brise au bout de
 * {@code needed} coups. Son boss est prevenu a chaque coup et au bris ({@link DungeonBoss#weakPointHit},
 * {@link DungeonBoss#weakPointBroken}). Son aspect ({@link #style()}) est choisi par le boss.
 */
public class DungeonWeakPoint extends Mob implements Enemy {
    /** Cristal resonnant de Geodrax. */
    public static final int GEODE_PYLON = 0;
    /** Cloche de brume de Morvran. */
    public static final int MIST_BELL = 1;
    /** Bulbe a spores de Mycorhize. */
    public static final int SPORE_BULB = 2;
    /** Lys solaire de Ronceraine (se referme par moments : ferme, il ne prend pas de coups). */
    public static final int SUN_LILY = 3;
    /** Tuyau d'orgue de Vesperal (muet par moments : volet ferme, il ne prend pas de coups). */
    public static final int ORGAN_PIPE = 4;
    /** Enclume runique de Fornax (protegee tant que son marteau est leve, rouge et vulnerable juste apres le coup). */
    public static final int RUNIC_ANVIL = 5;
    /** Double spectral d'Ysolde (identique a la comtesse ; frappe, il se dechire et punit). */
    public static final int YSO_DOUBLE = 6;
    /** Sceau imperial de Jadeon (dans son dos, a frapper hors de son regard). */
    public static final int JAD_SEAL = 7;
    /** Bulle d'abysse de Thalassar (crachee vers un joueur ; frappee, elle repart vers lui ; gardee pendant le retour). */
    public static final int THA_BUBBLE = 8;
    /** Animations communes (indices des clips du modele du point faible) : 0 repos, 1 surgit, 2 degats, 3 bris (mort). */
    public static final int ANIM_IDLE = 0, ANIM_RISE = 1, ANIM_HURT = 2, ANIM_BREAK = 3;
    public static final int BREAK_TICKS = 20;
    private static final EntityDataAccessor<Integer> STYLE = SynchedEntityData.defineId(DungeonWeakPoint.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> NEEDED = SynchedEntityData.defineId(DungeonWeakPoint.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> HITS = SynchedEntityData.defineId(DungeonWeakPoint.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> BROKEN = SynchedEntityData.defineId(DungeonWeakPoint.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Boolean> GUARDED = SynchedEntityData.defineId(DungeonWeakPoint.class, EntityDataSerializers.BOOLEAN);
    /** Cote client : 0 ouvert .. 1 ferme, suit {@link #guarded()} en douceur (rendu). */
    public float closeAnim, closeAnimO;
    private int guardedHitAt = -100;
    public final AnimationState[] animStates = new AnimationState[4];
    private final Map<UUID, Integer> lastHitBy = new HashMap<>();
    private @Nullable UUID ownerId;

    public DungeonWeakPoint(EntityType<? extends Mob> type, Level level) {
        super(type, level);
        for (int i = 0; i < animStates.length; i++) animStates[i] = new AnimationState();
        this.setNoGravity(true);
        this.setPersistenceRequired();
        this.xpReward = 0;
    }

    public void setup(DungeonBoss owner, int style, int needed) {
        this.ownerId = owner.getUUID();
        this.entityData.set(STYLE, style);
        this.entityData.set(NEEDED, Math.max(1, needed));
        this.entityData.set(HITS, 0);
        this.setNoAi(true);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(STYLE, GEODE_PYLON);
        builder.define(NEEDED, 6);
        builder.define(HITS, 0);
        builder.define(BROKEN, 0);
        builder.define(GUARDED, false);
    }

    public int style() {
        return this.entityData.get(STYLE);
    }

    public int needed() {
        return this.entityData.get(NEEDED);
    }

    public int hits() {
        return this.entityData.get(HITS);
    }

    /** 0..1 : part des coups deja portes (fissures, lueur). */
    public float damageFraction() {
        return Math.min(1.0F, hits() / (float) needed());
    }

    /** Ferme (garde) : les coups glissent dessus. */
    public boolean guarded() {
        return this.entityData.get(GUARDED);
    }

    public void setGuarded(boolean g) {
        this.entityData.set(GUARDED, g);
    }

    public boolean broken() {
        return this.entityData.get(BROKEN) > 0;
    }

    /** Ticks depuis le bris, 0 s'il tient. */
    public int brokenTicks() {
        int b = this.entityData.get(BROKEN);
        return b > 0 ? Math.max(1, this.tickCount - b) : 0;
    }

    public @Nullable DungeonBoss owner() {
        if (ownerId != null && this.level() instanceof ServerLevel sl && sl.getEntity(ownerId) instanceof DungeonBoss b && b.isAlive()) return b;
        return null;
    }

    @Override
    public void tick() {
        super.tick();
        this.setDeltaMovement(Vec3.ZERO);
        if (this.level().isClientSide()) {
            if (!animStates[ANIM_IDLE].isStarted()) animStates[ANIM_IDLE].start(this.tickCount);
            closeAnimO = closeAnim;
            closeAnim = Mth.clamp(closeAnim + (guarded() ? 0.12F : -0.12F), 0.0F, 1.0F);
            return;
        }
        if (broken() && this.tickCount - this.entityData.get(BROKEN) >= BREAK_TICKS) this.discard();
        if (this.tickCount % 20 == 0 && owner() == null) this.discard();
    }

    private static @Nullable ServerPlayer attacker(DamageSource source) {
        Entity e = source.getEntity();
        if (e instanceof ServerPlayer p) return p;
        if (e instanceof OwnableEntity own && own.getOwner() instanceof ServerPlayer p) return p;
        return null;
    }

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        ServerPlayer p = attacker(source);
        if (p == null || broken() || !this.isAlive()) return false;
        if (guarded()) {
            DungeonBoss gb = owner();
            if (gb != null && this.tickCount - guardedHitAt > 10) {
                guardedHitAt = this.tickCount;
                gb.weakPointGuardedHit(level, this, p);
            }
            if (this.tickCount % 5 == 0) level.playSound(null, getX(), getY() + 1.5, getZ(), net.minecraft.sounds.SoundEvents.SHIELD_BLOCK.value(),
                    net.minecraft.sounds.SoundSource.HOSTILE, 0.7F, 1.4F);
            return false;
        }
        int last = lastHitBy.getOrDefault(p.getUUID(), -100);
        if (this.tickCount - last < 6) return false;
        lastHitBy.put(p.getUUID(), this.tickCount);
        level.broadcastDamageEvent(this, source);
        this.hurtTime = this.hurtDuration = 10;
        int hits = hits() + 1;
        this.entityData.set(HITS, hits);
        this.level().broadcastEntityEvent(this, (byte) 70);
        CombatTexts.above(this, 0, Payloads.CombatText.CRIT);
        DungeonBoss boss = owner();
        if (boss != null) boss.weakPointHit(level, this, p);
        if (hits >= needed()) {
            this.entityData.set(BROKEN, this.tickCount);
            this.level().broadcastEntityEvent(this, (byte) 71);
            if (boss != null) boss.weakPointBroken(level, this, p);
        }
        return true;
    }

    /** Avance (ou recule) la jauge sans coup : cloche qu'on sonne en restant pres d'elle, etc. Pleine : brise (by = qui l'a
     *  achevee). */
    public void progress(ServerLevel level, @Nullable ServerPlayer by, int amount) {
        if (broken() || !this.isAlive()) return;
        int hits = Mth.clamp(hits() + amount, 0, needed());
        if (hits == hits()) return;
        this.entityData.set(HITS, hits);
        if (amount > 0) this.level().broadcastEntityEvent(this, (byte) 70);
        if (hits >= needed()) {
            this.entityData.set(BROKEN, this.tickCount);
            this.level().broadcastEntityEvent(this, (byte) 71);
            DungeonBoss boss = owner();
            if (boss != null) boss.weakPointBroken(level, this, by);
        }
    }

    /** Brise le point faible sans joueur (fin de mecanique, vitrine). */
    public void shatter(ServerLevel level) {
        if (broken()) return;
        this.entityData.set(BROKEN, this.tickCount);
        this.level().broadcastEntityEvent(this, (byte) 71);
        DungeonBoss boss = owner();
        if (boss != null) boss.weakPointBroken(level, this, null);
    }

    @Override
    public void handleEntityEvent(byte id) {
        if (id == 70) animStates[ANIM_HURT].start(this.tickCount);
        else if (id == 71) animStates[ANIM_BREAK].start(this.tickCount);
        else super.handleEntityEvent(id);
    }

    @Override
    public void onAddedToLevel() {
        super.onAddedToLevel();
        if (this.level().isClientSide()) animStates[ANIM_RISE].start(this.tickCount);
    }

    @Override
    public boolean isPushable() {
        return false;
    }

    @Override
    protected void doPush(Entity entity) {
    }

    @Override
    public boolean isPickable() {
        return !broken();
    }

    @Override
    public PushReaction getPistonPushReaction() {
        return PushReaction.IGNORE_ENTITY;
    }

    @Override
    public boolean shouldBeSaved() {
        return false;
    }

    @Override
    public boolean removeWhenFarAway(double distSqr) {
        return false;
    }

    @Override
    public boolean canBeLeashed() {
        return false;
    }

    @Override
    public boolean isAffectedByPotions() {
        return false;
    }

    @Override
    public boolean causeFallDamage(double fallDistance, float multiplier, DamageSource source) {
        return false;
    }

    @Override
    public boolean canUsePortal(boolean allowPassengers) {
        return false;
    }
}
