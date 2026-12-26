package com.mmorpg.entity.end;

import com.mmorpg.network.Payloads;
import com.mmorpg.server.CombatTexts;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.AnimationState;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.OwnableEntity;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/**
 * Point faible du Nihilarque. Ne meurt jamais par les degats : chaque coup d'un joueur (melee, fleche, competence) compte
 * pour un, avec une courte protection par attaquant contre les degats sur la duree.
 * <ul>
 *   <li>{@link #ANCHOR} : cristal d'ancrage pose au sol pendant l'egide ; il se brise apres {@code needed} coups.</li>
 *   <li>{@link #HEART} : le coeur du Neant expose quand l'Archonte s'effondre (invisible : c'est le coeur du modele du boss
 *       qui se voit) ; chaque coup inflige au boss un gros degat bonus.</li>
 * </ul>
 */
public class NihilarqueWeakPoint extends Mob implements Enemy {
    public static final int ANCHOR = 0, HEART = 1;
    /** Ticks de l'animation de bris avant de disparaitre. */
    public static final int BREAK_TICKS = 20;
    private static final EntityDataAccessor<Integer> KIND = SynchedEntityData.defineId(NihilarqueWeakPoint.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> NEEDED = SynchedEntityData.defineId(NihilarqueWeakPoint.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> HITS = SynchedEntityData.defineId(NihilarqueWeakPoint.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> BROKEN = SynchedEntityData.defineId(NihilarqueWeakPoint.class, EntityDataSerializers.INT);
    /** Etats des animations (client) : indices de AncreNeantAnims. */
    public final AnimationState[] animStates = new AnimationState[AncreNeantAnims.COUNT];
    private final Map<UUID, Integer> lastHitBy = new HashMap<>();
    private @Nullable UUID ownerId;
    private int brokenAt = -1;

    public NihilarqueWeakPoint(EntityType<? extends Mob> type, Level level) {
        super(type, level);
        for (int i = 0; i < animStates.length; i++) animStates[i] = new AnimationState();
        this.setNoGravity(true);
        this.setPersistenceRequired();
        this.xpReward = 0;
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Mob.createMobAttributes().add(Attributes.MAX_HEALTH, 100).add(Attributes.KNOCKBACK_RESISTANCE, 1.0);
    }

    public void setup(NihilarqueEntity owner, int kind, int needed) {
        this.ownerId = owner.getUUID();
        this.entityData.set(KIND, kind);
        this.entityData.set(NEEDED, Math.max(1, needed));
        this.entityData.set(HITS, 0);
        this.setNoAi(true);
        this.setSilent(kind == HEART);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(KIND, ANCHOR);
        builder.define(NEEDED, 6);
        builder.define(HITS, 0);
        builder.define(BROKEN, 0);
    }

    public int kind() {
        return this.entityData.get(KIND);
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

    public boolean broken() {
        return this.entityData.get(BROKEN) > 0;
    }

    /** Ticks depuis le bris (client et serveur), 0 s'il tient. */
    public int brokenTicks() {
        int b = this.entityData.get(BROKEN);
        return b > 0 ? Math.max(1, this.tickCount - b) : 0;
    }

    /** Remet le cristal a neuf (cataclysme rate : les ancres se reforment). */
    public void restore() {
        this.entityData.set(HITS, 0);
        this.level().broadcastEntityEvent(this, (byte) 62);
    }

    public @Nullable NihilarqueEntity owner() {
        if (ownerId != null && this.level() instanceof ServerLevel sl && sl.getEntity(ownerId) instanceof NihilarqueEntity n && n.isAlive()) return n;
        return null;
    }

    @Override
    public void tick() {
        super.tick();
        this.setDeltaMovement(Vec3.ZERO);
        if (this.level().isClientSide()) {
            EndFamilyFx.weakPointTick(this);
            return;
        }
        if (broken() && this.tickCount - this.entityData.get(BROKEN) >= BREAK_TICKS) this.discard();
        if (this.tickCount % 20 == 0 && owner() == null) this.discard();      // boss mort ou parti
    }

    // ------------------------------------------------------------------------------------------ coups

    /** Joueur (ou son tir, son familier) a l'origine du coup, null sinon. */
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
        int last = lastHitBy.getOrDefault(p.getUUID(), -100);
        if (this.tickCount - last < 6) return false;                          // un coup compte au plus toutes les 6 ticks par joueur
        lastHitBy.put(p.getUUID(), this.tickCount);
        NihilarqueEntity boss = owner();
        level.broadcastDamageEvent(this, source);
        this.hurtTime = this.hurtDuration = 10;
        if (kind() == HEART) {
            if (boss != null) boss.heartStruck(level, p, this);
            CombatTexts.above(this, 0, Payloads.CombatText.CRIT);
            return true;
        }
        int hits = hits() + 1;
        this.entityData.set(HITS, hits);
        this.level().broadcastEntityEvent(this, (byte) 61);
        level.playSound(null, getX(), getY() + 1.5, getZ(), EndFamilyRegistry.SND_ARC_AEGIS_HIT.get(), SoundSource.HOSTILE, 1.0F, 1.3F + 0.4F * damageFraction());
        level.sendParticles(EndFamilyRegistry.STAR_SPARK.get(), getX(), getY() + 1.8, getZ(), 10, 0.4, 0.6, 0.4, 0.15);
        if (hits >= needed()) shatter(level, p);
        return true;
    }

    private void shatter(ServerLevel level, @Nullable ServerPlayer by) {
        this.entityData.set(BROKEN, this.tickCount);
        level.playSound(null, getX(), getY() + 1.5, getZ(), EndFamilyRegistry.SND_ARC_ANCHOR_BREAK.get(), SoundSource.HOSTILE, 2.0F, 1.0F);
        level.sendParticles(EndFamilyRegistry.OBSIDIAN_CHIP.get(), getX(), getY() + 2.0, getZ(), 30, 0.5, 0.8, 0.5, 0.3);
        level.sendParticles(EndFamilyRegistry.VOID_FLAME.get(), getX(), getY() + 2.0, getZ(), 24, 0.4, 0.8, 0.4, 0.15);
        NihilarqueEntity boss = owner();
        if (boss != null) boss.anchorBroken(level, this, by);
    }

    @Override
    public void handleEntityEvent(byte id) {
        if (id == 61) {
            animStates[AncreNeantAnims.DEGATS].start(this.tickCount);
        } else if (id == 62) {
            animStates[AncreNeantAnims.SURGIT].start(this.tickCount);
        } else {
            super.handleEntityEvent(id);
        }
    }

    @Override
    public void onAddedToLevel() {
        super.onAddedToLevel();
        if (this.level().isClientSide()) animStates[AncreNeantAnims.SURGIT].start(this.tickCount);
    }

    // ------------------------------------------------------------------------------------------ inertie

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
