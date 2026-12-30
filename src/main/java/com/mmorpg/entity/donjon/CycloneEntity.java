package com.mmorpg.entity.donjon;

import com.mmorpg.server.Scheduler;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.DUST;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.GLINT;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.SHARD;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * L'Oeil du Cyclone : boss du Temple des Tempetes (« des iles de marbre tenues ensemble par la foudre »). La statue du dieu des
 * tempetes a ouvert son oeil : colosse de marbre d'orage fendu de foudre, sans jambes, porte par un cyclone de nuages ; oeil
 * unique au milieu du front, couronne d'eclats de marbre qui tournent, javelot de foudre et sphere de vent.
 * <ul>
 *   <li>Foudre (au contact) : il plante le javelot devant lui, la foudre fourche au sol.</li>
 *   <li>Rafale : il pousse les deux mains, un cone de vent projette au loin.</li>
 *   <li>Eclairs : il leve le javelot au ciel, la foudre tombe sur chaque joueur (cible au sol, a quitter).</li>
 *   <li>Tornades (phase 2) : il tourne sur lui-meme, trois tornades filent en etoile.</li>
 *   <li>Grele (phase 2) : il ecrase la sphere de vent, la grele gele le sol sous les joueurs (ralentit, blesse).</li>
 *   <li>Tonnerre (phase 3) : il monte et retombe des deux poings : coup de tonnerre, onde a sauter.</li>
 *   <li>L'oeil du cyclone (phases 2 a 4) : il monte au-dessus de l'arene, intouchable du sol, dans un mur de cyclone. Trois
 *       courants ascendants tournent autour de l'arene : y entrer souleve jusqu'a sa hauteur, d'ou l'on peut frapper son oeil.
 *       Tous les deux coups, l'oeil souffle et rejette les assaillants (il faut remonter). Quatre coups : il s'effondre, expose.
 *       La foudre tombe sur ceux qui restent au sol ; trop long, l'orage eclate (onde et soin).</li>
 * </ul>
 */
public class CycloneEntity extends DungeonBoss {
    public static final float RENDER_SCALE = 1.1F;
    /** Hauteur de l'oeil au-dessus des pieds (modele : y 73,5 px). */
    public static final float EYE_Y = 73.5F * RENDER_SCALE / 16.0F;
    /** Couleurs : foudre, blanc de l'eclair, vent, givre, gris des nuees. */
    public static final int BOLT = 0x78BEFF, WHITE = 0xF4FAFF, WIND = 0xBEECF0, ICE = 0xC8E8FF, CLOUD = 0x96A0AC;
    private static final AnimSet ANIMS = new AnimSet(CycloneAnims.LENGTH_TICKS, CycloneAnims.STRIKE_TICKS, CycloneAnims.LOOPING, CycloneAnims.HOLD,
            CycloneAnims.FOUDRE, CycloneAnims.MORT, CycloneAnims.EVEIL);
    private static final Map<String, String> LABELS = Map.of("foudre", "Javelot de foudre", "rafale", "Rafale", "eclairs", "Appel de la foudre",
            "tornades", "Tornades", "grele", "Grêle", "tonnerre", "Coup de tonnerre", "oeil", "L'œil du cyclone");
    public static final int EYE_TICKS = 20 * 55, EYE_HITS = 4;
    /** Hauteur de vol au-dessus du sol, rayon de l'orbite des courants, rayon d'un courant, vitesse (degres par tick). */
    public static final float LIFT = 8.0F, ORBIT = 11.0F, DRAFT_R = 1.9F, DRAFT_SPEED = 1.1F;
    private int eyeStart = -1, eyeHits, actorBlown, actorHitCd;
    private float draft0;
    private Vec3 center = Vec3.ZERO;
    private final Map<UUID, Integer> lastHit = new HashMap<>();
    private @Nullable DungeonHazardEntity wall, drafts;

    public CycloneEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "cyclone");
    }

    @Override
    protected AnimSet animSet() {
        return ANIMS;
    }

    @Override
    protected int hurtAnim() {
        return CycloneAnims.DEGATS;
    }

    @Override
    public @Nullable String moveLabel(String id) {
        return LABELS.get(id);
    }

    // ------------------------------------------------------------------------------------------ points du corps (monde)

    /** L'oeil, au milieu du front. */
    public Vec3 eye(float partial) {
        return local(partial, 0.5, 0, EYE_Y);
    }

    /** Pointe du javelot de foudre (main droite). */
    public Vec3 spear(float partial) {
        return local(partial, 0.5, 1.2, 3.6);
    }

    /** Sphere de vent (main gauche). */
    public Vec3 orb(float partial) {
        return local(partial, 0.3, -1.2, 2.2);
    }

    /** Couronne d'eclats au-dessus de la tete. */
    public Vec3 crown(float partial) {
        return local(partial, 0, 0, 5.8);
    }

    /** Pied du cyclone. */
    public Vec3 funnel(float partial) {
        return local(partial, 0, 0, 0.3);
    }

    private Vec3 front(double dist) {
        return position().add(facing().scale(dist));
    }

    private Vec3 home() {
        return hasHome() ? Vec3.atBottomCenterOf(getHomePosition()) : position();
    }

    private static Vec3 rotY(Vec3 d, double deg) {
        double a = Math.toRadians(deg), c = Math.cos(a), s = Math.sin(a);
        return new Vec3(d.x * c - d.z * s, 0, d.x * s + d.z * c);
    }

    private static float yawOf(Vec3 d) {
        return (float) (Mth.atan2(-d.x, d.z) * Mth.RAD_TO_DEG);
    }

    /** Direction d'un lacet (meme convention que facing()). */
    public static Vec3 dirOf(double yawDeg) {
        double a = Math.toRadians(yawDeg);
        return new Vec3(-Math.sin(a), 0, Math.cos(a));
    }

    private void face(Vec3 at) {
        float yaw = yawOf(at.subtract(position()));
        setYRot(yaw);
        yBodyRot = yaw;
        yHeadRot = yaw;
    }

    static void sparks(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(p(GLINT, BOLT), at.x, at.y, at.z, n, spread, spread, spread, 0.08);
        level.sendParticles(ParticleTypes.ELECTRIC_SPARK, at.x, at.y, at.z, Math.max(1, n / 2), spread, spread, spread, 0.2);
    }

    static void gust(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(ParticleTypes.CLOUD, at.x, at.y, at.z, n, spread, spread * 0.5, spread, 0.08);
        level.sendParticles(p(DUST, WIND), at.x, at.y, at.z, Math.max(1, n / 2), spread, spread * 0.5, spread, 0.05);
    }

    static void frost(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(p(SHARD, ICE), at.x, at.y, at.z, n, spread, spread * 0.6, spread, 0.12);
        level.sendParticles(ParticleTypes.SNOWFLAKE, at.x, at.y, at.z, Math.max(1, n / 2), spread, spread * 0.6, spread, 0.03);
    }

    private boolean isActor(LivingEntity e) {
        return e.entityTags().contains(ACTOR_TAG);
    }

    /** Vitrine filmee (la cible est sous la camera). */
    private boolean showcase() {
        return Boolean.getBoolean("mmorpg.donjon.frames") || getTarget() instanceof net.minecraft.world.entity.decoration.ArmorStand;
    }

    // ------------------------------------------------------------------------------------------ entree en scene

    /** Le cyclone se leve au centre du temple, la statue emerge des nuees, l'oeil s'ouvre et la foudre tombe sur le javelot. */
    @Override
    protected void onSpawnAnim(ServerLevel level) {
        int strike = CycloneAnims.STRIKE_TICKS[CycloneAnims.EVEIL];
        sound(DungeonBossRegistry.SND_CYC_WAKE.get(), 3.0F);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.CYC_MUR, ground(level, position()), 6.0F, strike + 30, 0, 0);
        for (int k = 0; k < 6; k++) {
            int kk = k;
            Scheduler.later(level, 10 + k * 8, () -> {
                if (isAlive()) gust(level, funnel(1.0F).add(0, kk * 0.6, 0), 12, 1.2 + kk * 0.2);
            });
        }
        Scheduler.later(level, strike - 4, () -> {
            if (!isAlive()) return;
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.CYC_ECLAIR, ground(level, position().add(facing().scale(0.5))), 3.0F, 24, 4, 0);
        });
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            sound(DungeonBossRegistry.SND_CYC_ROAR.get(), 3.0F);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.CYC_TONNERRE, ground(level, position()), 10.0F, 30, 18, 0);
            sparks(level, spear(1.0F), 30, 0.6);
            sparks(level, eye(1.0F), 16, 0.3);
        });
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void defineMoves(List<Move> out) {
        move(out, "foudre", CycloneAnims.FOUDRE, 70, 1, 0, 6.0, this::foudre);
        move(out, "rafale", CycloneAnims.RAFALE, 150, 1, 0, 10.0, this::rafale);
        move(out, "eclairs", CycloneAnims.ECLAIRS, 180, 1, 0, 26, this::eclairs);
        move(out, "tornades", CycloneAnims.TORNADES, 240, 2, 0, 22, this::tornades);
        move(out, "grele", CycloneAnims.GRELE, 240, 2, 0, 24, this::grele);
        move(out, "tonnerre", CycloneAnims.TONNERRE, 260, 3, 0, 14, this::tonnerre);
        move(out, "oeil", CycloneAnims.OEIL, 900, 2, 0, 40, this::oeil);
    }

    @Override
    protected double preferredDistance() {
        return 0;
    }

    /** Il leve le javelot et le plante devant lui : la foudre fourche au sol. */
    private void foudre(ServerLevel level) {
        int strike = CycloneAnims.STRIKE_TICKS[CycloneAnims.FOUDRE];
        immobile(CycloneAnims.LENGTH_TICKS[CycloneAnims.FOUDRE] + 4);
        hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.CYC_FOUDRE, front(3.0), 3.8F, strike + 20, strike, 1.4).facing(getYRot()).effects(0.5, 0);
        Scheduler.later(level, strike - 2, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_CYC_SPEAR.get(), 2.8F);
        });
        playAnim(CycloneAnims.FOUDRE);
    }

    /** Il pousse les deux mains : un cone de vent qui projette loin ceux qui sont devant lui. */
    private void rafale(ServerLevel level) {
        int strike = CycloneAnims.STRIKE_TICKS[CycloneAnims.RAFALE];
        LivingEntity t = getTarget();
        if (t != null) face(t.position());
        immobile(CycloneAnims.LENGTH_TICKS[CycloneAnims.RAFALE] + 4);
        float yaw = getYRot();
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.CYC_RAFALE, ground(level, position()), 11.0F, strike + 18, strike, 0).facing(yaw);
        playAnim(CycloneAnims.RAFALE);
        Scheduler.later(level, strike - 3, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_CYC_GUST.get(), 3.0F);
        });
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            Vec3 dir = dirOf(yaw);
            for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(12), e -> e != this && e.isAlive() && !isActor(e))) {
                Vec3 d = e.position().subtract(position()).multiply(1, 0, 1);
                double len = d.length();
                if (len > 11.5 || len < 0.1) continue;
                if (d.normalize().dot(dir) < Math.cos(Math.toRadians(40))) continue;
                com.mmorpg.combat.RpgCombat.mobHit(this, e, 1.0 * damageMultiplier());
                Vec3 push = d.normalize().scale(2.2);
                e.push(push.x, 0.55, push.z);
                e.needsSync = true;
            }
            for (int k = 0; k < 6; k++) gust(level, position().add(dir.scale(2 + k * 1.5)).add(0, 1.0, 0), 6, 0.6 + k * 0.2);
        });
    }

    /** Il leve le javelot au ciel : une cible s'allume sous chaque joueur, la foudre y tombe. */
    private void eclairs(ServerLevel level) {
        int strike = CycloneAnims.STRIKE_TICKS[CycloneAnims.ECLAIRS];
        immobile(CycloneAnims.LENGTH_TICKS[CycloneAnims.ECLAIRS] + 6);
        playAnim(CycloneAnims.ECLAIRS);
        sound(DungeonBossRegistry.SND_CYC_CALL.get(), 2.8F);
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            sparks(level, spear(1.0F), 20, 0.5);
            int d = 26;
            for (LivingEntity e : actors(level, 28))
                hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.CYC_ECLAIR, ground(level, e.position()), 2.6F, d + 24, d, 1.3).effects(0.3, 0);
            int n = combatPhase() >= 3 ? 6 : 4;
            for (int k = 0; k < n; k++) {
                Vec3 q = position().add(rotY(new Vec3(0, 0, 1), k * 360.0 / n + random.nextFloat() * 40).scale(4 + random.nextDouble() * 6));
                hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.CYC_ECLAIR, ground(level, q), 2.6F, d + 24 + k * 4, d + k * 4, 1.3).effects(0.3, 0);
            }
        });
    }

    /** Il tourne sur lui-meme bras tendus : trois tornades filent en etoile (cinq en phase 3). */
    private void tornades(ServerLevel level) {
        int strike = CycloneAnims.STRIKE_TICKS[CycloneAnims.TORNADES];
        LivingEntity t = getTarget();
        if (t != null) face(t.position());
        immobile(CycloneAnims.LENGTH_TICKS[CycloneAnims.TORNADES] + 4);
        playAnim(CycloneAnims.TORNADES);
        sound(DungeonBossRegistry.SND_CYC_TORNADOES.get(), 2.8F);
        float yaw = getYRot() + (showcase() ? 35 : 0);
        int n = combatPhase() >= 3 ? 5 : 3;
        for (int k = 0; k < n; k++)
            hazard(level, DungeonHazardEntity.LINE, DungeonHazardEntity.CYC_TORNADE, ground(level, position()), 20.0F, strike + 30, strike, 1.2)
                    .facing(yaw + k * 360.0F / n).effects(1.3, 0);
    }

    /** Il ecrase la sphere de vent : la grele tombe sous les joueurs et gele le sol (ralentit, blesse). */
    private void grele(ServerLevel level) {
        int strike = CycloneAnims.STRIKE_TICKS[CycloneAnims.GRELE];
        immobile(CycloneAnims.LENGTH_TICKS[CycloneAnims.GRELE] + 6);
        playAnim(CycloneAnims.GRELE);
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            sound(DungeonBossRegistry.SND_CYC_HAIL.get(), 3.0F);
            frost(level, orb(1.0F), 20, 0.5);
            for (LivingEntity e : actors(level, 28))
                hazard(level, DungeonHazardEntity.POOL, DungeonHazardEntity.CYC_GRELE, ground(level, e.position()), 3.4F, 110, 20, 0.5);
            for (int k = 0; k < 2; k++) {
                Vec3 q = position().add(rotY(facing(), (k == 0 ? -1 : 1) * (30 + random.nextFloat() * 30)).scale(5 + random.nextDouble() * 3));
                hazard(level, DungeonHazardEntity.POOL, DungeonHazardEntity.CYC_GRELE, ground(level, q), 3.4F, 110, 20, 0.5);
            }
        });
    }

    /** Il monte, se ramasse et retombe des deux poings : impact et coup de tonnerre (onde a sauter). */
    private void tonnerre(ServerLevel level) {
        int strike = CycloneAnims.STRIKE_TICKS[CycloneAnims.TONNERRE];
        immobile(CycloneAnims.LENGTH_TICKS[CycloneAnims.TONNERRE] + 6);
        playAnim(CycloneAnims.TONNERRE);
        sound(DungeonBossRegistry.SND_CYC_CRY.get(), 2.6F);
        hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.CYC_IMPACT, ground(level, front(1.5)), 4.5F, strike + 20, strike, 1.6).effects(0.8, 0);
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            sound(DungeonBossRegistry.SND_CYC_THUNDER.get(), 3.0F);
            hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.CYC_TONNERRE, ground(level, position()), 16.0F, 32, 22, 1.1).effects(0.5, 0);
            sparks(level, position().add(0, 0.5, 0), 30, 1.5);
        });
    }

    // ------------------------------------------------------------------------------------------ l'oeil du cyclone

    private void oeil(ServerLevel level) {
        if (eyeStart >= 0) return;
        immobile(CycloneAnims.LENGTH_TICKS[CycloneAnims.OEIL] * 2);
        sound(DungeonBossRegistry.SND_CYC_EYE.get(), 3.0F);
        warn(level, "Il monte dans l'œil du cyclone ! Prenez les courants ascendants pour frapper son œil !");
        playAnim(CycloneAnims.OEIL);
        Scheduler.later(level, 16, () -> {
            if (isAlive() && eyeStart < 0) startEye(level);
        });
    }

    private void startEye(ServerLevel level) {
        eyeStart = tickCount;
        eyeHits = 0;
        actorBlown = 0;
        lastHit.clear();
        center = home();
        setBarShield(true);
        immobile(EYE_TICKS + 80);
        setNoGravity(true);
        playAnim(CycloneAnims.OEIL);
        draft0 = random.nextFloat() * 360;
        Vec3 g = ground(level, center);
        discardAll();
        wall = hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.CYC_MUR, g, 19.0F, EYE_TICKS + 60, 0, 0);
        drafts = hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.CYC_COURANT, g, ORBIT, EYE_TICKS + 60, 0, 0).facing(draft0);
        drafts.retarget(ORBIT, Math.round(DRAFT_SPEED * 100));
        sound(DungeonBossRegistry.SND_CYC_DRAFT.get(), 3.0F);
    }

    private void discardAll() {
        for (DungeonHazardEntity h : new DungeonHazardEntity[]{wall, drafts}) if (h != null) h.discard();
        wall = drafts = null;
    }

    /** Position (au sol) du courant ascendant k au tick t de l'oeil. */
    private Vec3 draftAt(int k, int t) {
        return center.add(dirOf(draft0 + t * DRAFT_SPEED + k * 120.0).scale(ORBIT));
    }

    private int eyeT() {
        return tickCount - eyeStart;
    }

    private void eyeTick(ServerLevel level) {
        int t = eyeT();
        double hover = center.y + LIFT * Mth.clamp(t / 30.0, 0, 1);
        setPos(center.x, hover + 0.25 * Math.sin(t * 0.08), center.z);
        setDeltaMovement(Vec3.ZERO);
        List<LivingEntity> who = level.getEntitiesOfClass(LivingEntity.class, new net.minecraft.world.phys.AABB(center, center).inflate(26, 16, 26),
                e -> e != this && e.isAlive() && (e instanceof ServerPlayer sp && !sp.isSpectator() || isActor(e)));
        double top = center.y + LIFT + 0.5;
        for (LivingEntity e : who) {
            if (isActor(e)) continue;                                              // le figurant est conduit par actorSpot
            for (int k = 0; k < 3; k++) {
                Vec3 q = draftAt(k, t);
                if (Math.hypot(e.getX() - q.x, e.getZ() - q.z) > DRAFT_R || e.getY() > top + 1.5) continue;
                Vec3 dm = e.getDeltaMovement();
                e.setDeltaMovement(dm.x * 0.6, e.getY() < top ? 0.75 : 0.1, dm.z * 0.6);
                e.fallDistance = 0;
                e.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, 100, 0), this);
                e.needsSync = true;
                if (t % 8 == 0) soundAt(e.position(), DungeonBossRegistry.SND_CYC_STEP.get(), 1.4F, 1.2F);
            }
            // porte par le cyclone vers l'oeil une fois en haut
            if (e.getY() > top - 2.5 && e.getY() < top + 3 && Math.hypot(e.getX() - center.x, e.getZ() - center.z) > 3.2) {
                Vec3 in = center.subtract(e.position()).multiply(1, 0, 1).normalize().scale(0.22);
                e.setDeltaMovement(e.getDeltaMovement().add(in.x, 0, in.z));
                e.needsSync = true;
            }
        }
        // la foudre tombe sur ceux qui restent au sol
        if (t > 40 && t % 50 == 0) {
            for (LivingEntity e : who)
                if (e.getY() < center.y + 1.5)
                    hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.CYC_ECLAIR, ground(level, e.position()), 2.4F, 48, 24, 1.1).effects(0.3, 0);
        }
        if (t % 40 == 0) soundAt(center, DungeonBossRegistry.SND_CYC_AMBIENT.get(), 2.2F, 1.0F);
        if (actorBlown > 0) actorBlown--;
        if (actorHitCd > 0) actorHitCd--;
        if (t >= EYE_TICKS) storm(level);
    }

    /** Un coup a porte dans l'oeil. Tous les deux coups, l'oeil souffle et rejette les assaillants. */
    private void eyeStruck(ServerLevel level) {
        eyeHits++;
        sound(DungeonBossRegistry.SND_CYC_EYE_HIT.get(), 3.0F);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.CYC_OEIL, ground(level, center), 2.0F, 20, 0, 0).facing(eyeHits * 20.0F);
        sparks(level, eye(1.0F), 24, 0.4);
        playAnim(CycloneAnims.DEGATS);
        Scheduler.later(level, 10, () -> {
            if (isAlive() && eyeStart >= 0) playAnim(CycloneAnims.OEIL);
        });
        if (eyeHits >= EYE_HITS) {
            collapse(level);
            return;
        }
        warn(level, "L'œil est touché ! (" + eyeHits + "/" + EYE_HITS + ")");
        if (eyeHits % 2 == 0) Scheduler.later(level, 4, () -> {
            if (isAlive() && eyeStart >= 0) blow(level);
        });
    }

    /** L'oeil souffle : rejette tout ce qui vole autour de lui. */
    private void blow(ServerLevel level) {
        sound(DungeonBossRegistry.SND_CYC_BLOW.get(), 3.0F);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.CYC_SOUFFLE, ground(level, center), 9.0F, 24, 0, 0);
        gust(level, eye(1.0F), 30, 1.5);
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(9, 6, 9), e -> e != this && e.isAlive())) {
            if (isActor(e)) {
                actorBlown = 70;
                continue;
            }
            Vec3 d = e.position().subtract(position()).multiply(1, 0, 1);
            Vec3 push = (d.lengthSqr() < 0.01 ? dirOf(random.nextFloat() * 360) : d.normalize()).scale(1.8);
            e.push(push.x, 0.3, push.z);
            e.needsSync = true;
        }
    }

    /** Quatre coups : l'oeil se ferme, le cyclone se defait et il s'ecrase au sol, expose. */
    private void collapse(ServerLevel level) {
        endEye(level);
        warn(level, "L'œil se ferme : l'Œil du Cyclone s'effondre !");
        sound(DungeonBossRegistry.SND_CYC_FALL.get(), 3.0F);
        playAnim(CycloneAnims.DEGATS);
        immobile(160);
        double y0 = getY(), y1 = center.y;
        for (int k = 1; k <= 8; k++) {
            int kk = k;
            Scheduler.later(level, k, () -> {
                if (isAlive()) setPos(center.x, y0 + (y1 - y0) * (kk * kk) / 64.0, center.z);
            });
        }
        Scheduler.later(level, 9, () -> {
            if (!isAlive()) return;
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.CYC_CHUTE, ground(level, position()), 5.0F, 50, 0, 0);
            hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.CYC_TONNERRE, ground(level, position()), 10.0F, 24, 14, 0.6).effects(0.4, 0);
            sound(DungeonBossRegistry.SND_CYC_THUNDER.get(), 3.0F);
            sparks(level, position().add(0, 1, 0), 40, 1.5);
            gust(level, position().add(0, 1, 0), 30, 2.0);
            expose(140);
        });
    }

    /** Trop tard : l'orage eclate, onde de tonnerre et il reprend des forces. */
    private void storm(ServerLevel level) {
        warn(level, "L'orage éclate !");
        sound(DungeonBossRegistry.SND_CYC_STORM.get(), 3.0F);
        hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.CYC_TONNERRE, ground(level, center), 22.0F, 50, 34, 2.0).effects(0.8, 40);
        heal(getMaxHealth() * 0.08F);
        endEye(level);
        setPos(center.x, center.y, center.z);
    }

    private void endEye(ServerLevel level) {
        eyeStart = -1;
        discardAll();
        setBarShield(false);
        setNoGravity(false);
        release();
        stopAnim(CycloneAnims.OEIL);
    }

    private @Nullable LivingEntity actor(ServerLevel sl) {
        return sl.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(40, 24, 40), e -> e.isAlive() && isActor(e)).stream().findFirst().orElse(null);
    }

    private boolean nearEye(Entity e) {
        return e.getY() > getY() - 1.5 && e.getY() < getY() + 7 && Math.hypot(e.getX() - getX(), e.getZ() - getZ()) < 5.0;
    }

    @Override
    public boolean showcaseStrike() {
        return eyeStart >= 0;
    }

    private boolean actorAtEye() {
        if (actorHitCd > 0 || actorBlown > 0 || !(level() instanceof ServerLevel sl)) return false;
        LivingEntity a = actor(sl);
        return a != null && nearEye(a);
    }

    /** Vitrine : le figurant rejoint le courant le plus proche, monte avec lui, va frapper l'oeil, puis est rejete et redescend. */
    @Override
    public @Nullable Vec3 actorSpot() {
        if (!(level() instanceof ServerLevel sl)) return null;
        LivingEntity a = actor(sl);
        if (eyeStart < 0) {                                                          // apres l'oeil : il redescend au sol
            if (center != null && a != null && a.getY() > center.y + 0.05) return new Vec3(a.getX(), Math.max(center.y, a.getY() - 0.35), a.getZ());
            return null;
        }
        int t = eyeT();
        if (a == null) return draftAt(0, t);
        double gy = center.y, top = center.y + LIFT + 0.3;
        if (actorBlown > 0) {                                                        // rejete : il plane vers l'exterieur et redescend
            Vec3 out = a.position().subtract(center).multiply(1, 0, 1);
            Vec3 o = out.lengthSqr() < 0.01 ? dirOf(30) : out.normalize();
            double push = Math.hypot(a.getX() - center.x, a.getZ() - center.z) < 15 ? 0.3 : 0.0;
            return new Vec3(a.getX() + o.x * push, Math.max(gy, a.getY() - 0.28), a.getZ() + o.z * push);
        }
        if (a.getY() > top - 0.6) {                                                  // en haut : vers l'oeil
            Vec3 o = a.position().subtract(center).multiply(1, 0, 1);
            Vec3 d = o.lengthSqr() < 0.01 ? dirOf(0) : o.normalize();
            return new Vec3(center.x + d.x * 3.0, top, center.z + d.z * 3.0);
        }
        int best = 0;
        double bd = 1e9;
        for (int k = 0; k < 3; k++) {
            Vec3 q = draftAt(k, t + 4);
            double dd = Math.hypot(q.x - a.getX(), q.z - a.getZ());
            if (dd < bd) {
                bd = dd;
                best = k;
            }
        }
        Vec3 q = draftAt(best, t + 4);
        if (bd < DRAFT_R && a.getY() < top) return new Vec3(q.x, Math.min(top, a.getY() + 0.5), q.z);   // dans le courant : il monte
        return new Vec3(q.x, a.getY() > gy + 0.5 ? Math.max(gy, a.getY() - 0.28) : gy, q.z);
    }

    @Override
    protected void onPhaseChange(ServerLevel level, int phase) {
        super.onPhaseChange(level, phase);
        if (phase >= 2 && eyeStart < 0) Scheduler.later(level, 20, () -> {
            if (isAlive() && eyeStart < 0) forceMove(level, "oeil");
        });
    }

    @Override
    public void hazardEvent(ServerLevel level, DungeonHazardEntity h, int event, int step) {
        Vec3 c = h.position();
        if (event != DungeonHazardEntity.EV_STRIKE) return;
        switch (h.style()) {
            case DungeonHazardEntity.CYC_FOUDRE -> {
                sparks(level, c.add(0, 0.5, 0), 24, 1.2);
                soundAt(c, DungeonBossRegistry.SND_CYC_BOLT.get(), 2.4F, 1.1F);
            }
            case DungeonHazardEntity.CYC_ECLAIR -> {
                if (h.kind() != DungeonHazardEntity.IMPACT) return;
                sparks(level, c.add(0, 0.4, 0), 18, 0.8);
                level.sendParticles(ParticleTypes.EXPLOSION, c.x, c.y + 0.3, c.z, 1, 0, 0, 0, 0);
                soundAt(c, DungeonBossRegistry.SND_CYC_BOLT.get(), 2.6F, 0.9F + random.nextFloat() * 0.2F);
            }
            case DungeonHazardEntity.CYC_TORNADE -> {
                if (step % 3 == 0) {
                    Vec3 q = h.linePoint(step);
                    gust(level, q.add(0, 0.6, 0), 4, 0.5);
                    if (step % 9 == 0) soundAt(q, DungeonBossRegistry.SND_CYC_TORNADO.get(), 1.8F, 0.9F + random.nextFloat() * 0.2F);
                }
            }
            case DungeonHazardEntity.CYC_IMPACT -> {
                level.sendParticles(ParticleTypes.EXPLOSION, c.x, c.y + 0.4, c.z, 2, 0.8, 0, 0.8, 0);
                sparks(level, c.add(0, 0.5, 0), 20, 1.2);
                soundAt(c, DungeonBossRegistry.SND_CYC_HIT.get(), 2.4F, 0.8F);
            }
            default -> {
            }
        }
    }

    @Override
    protected void bossTick(ServerLevel level) {
        if (eyeStart >= 0) eyeTick(level);
    }

    // ------------------------------------------------------------------------------------------ reactions, sons

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        if (eyeStart >= 0 && !source.is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY)) {
            Entity src = source.getEntity();
            if (src == null || eyeT() < 30) return false;
            boolean high = showcase() ? actorAtEye() : nearEye(src);
            if (!high) {
                if (tickCount % 10 == 0) level.playSound(null, getX(), getY() + 2, getZ(), net.minecraft.sounds.SoundEvents.BREEZE_DEFLECT,
                        net.minecraft.sounds.SoundSource.HOSTILE, 0.8F, 1.0F);
                return false;
            }
            UUID id = src.getUUID();
            Integer last = lastHit.get(id);
            if (last != null && tickCount - last < 12) return false;
            lastHit.put(id, tickCount);
            if (showcase()) actorHitCd = 14;
            eyeStruck(level);
            return false;
        }
        boolean hurt = super.hurtServer(level, source, amount);
        if (hurt && random.nextInt(3) == 0) sparks(level, eye(1.0F), 4, 0.5);
        return hurt;
    }

    @Override
    public void die(DamageSource source) {
        if (level() instanceof ServerLevel sl) {
            sparks(sl, eye(1.0F), 40, 1.2);
            gust(sl, position().add(0, 1.5, 0), 40, 2.0);
            if (eyeStart >= 0) endEye(sl);
        }
        super.die(source);
    }

    @Override
    public void tick() {
        super.tick();
        if (this.level().isClientSide()) DungeonBossFx.cycloneTick(this);
    }

    public boolean inEye() {
        return barShielded();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(DungeonBossRegistry.SND_CYC_STEP.get(), 0.5F, 0.9F + random.nextFloat() * 0.2F);
    }

    @Override
    protected @Nullable SoundEvent getAmbientSound() {
        return DungeonBossRegistry.SND_CYC_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 140;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return random.nextInt(3) == 0 ? DungeonBossRegistry.SND_CYC_CRY.get() : DungeonBossRegistry.SND_CYC_HIT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return DungeonBossRegistry.SND_CYC_DEATH.get();
    }

    @Override
    public boolean causeFallDamage(double fallDistance, float multiplier, DamageSource source) {
        return false;
    }
}
