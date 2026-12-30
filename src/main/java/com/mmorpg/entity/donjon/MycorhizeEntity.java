package com.mmorpg.entity.donjon;

import com.mmorpg.entity.FxKind;
import com.mmorpg.server.Scheduler;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.DUST;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.GLINT;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.SHARD;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.SPARK;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Mycorhize, le Coeur du Mycelium : boss de la Grotte Mycelienne. Le reseau de mycelium qui court sous toute la grotte s'est
 * donne un corps de champignon geant ; au milieu de son torse, le Coeur palpite dans une cage de racines. Quatre phases
 * (socle {@link DungeonBoss}).
 * <ul>
 *   <li>Massue (au contact) : abat sa massue de mycelium devant lui ; la terre creve.</li>
 *   <li>Souffle de spores (cone) : penche son chapeau et souffle trois nuages de spores qui empoisonnent et ralentissent.</li>
 *   <li>Racines (4-22 blocs) : plonge ses doigts de racines dans le sol ; des lignes de racines jaillissent vers ses cibles.</li>
 *   <li>Vesses-de-loup : ses vesses dorsales crachent des boules de spores sur des ronds annonces (une sous chaque joueur) ;
 *       elles eclatent en petits nuages.</li>
 *   <li>Onde de mycelium (phase 2) : abat ses deux bras ; une onde court sur tout le sol (la sauter).</li>
 *   <li>Enfouissement (phase 2) : s'enfonce dans le sol, un tertre file sous sa cible, il jaillit dessous en uppercut.</li>
 *   <li>Floraison (phases 3 et 4) : s'enracine au centre, protege (barre « PROTEGE »), et une spore geante germe sur un joueur :
 *       elle le projette au loin et s'accroche a lui. Il faut la ramener contre Mycorhize avant qu'elle n'eclate : eclatee contre
 *       lui, elle fend son ecorce (trois fois, quatre en phase 4) ; trop loin, elle eclate pour rien. Ecorce fendue a temps : il
 *       s'effondre (degats doubles) ; sinon la grande sporee balaie toute la salle.</li>
 * </ul>
 */
public class MycorhizeEntity extends DungeonBoss {
    public static final float RENDER_SCALE = 0.5F;
    /** Couleurs : bioluminescence, lueur pale, lamelles, coeur, terre, spores. */
    public static final int GLOW = 0x7EC832, PALE = 0xDCFF9A, GILL = 0x9050C0, HEART = 0xC088EA, EARTH = 0x463322, SPORE = 0xB8C898;
    private static final AnimSet ANIMS = new AnimSet(MycorhizeAnims.LENGTH_TICKS, MycorhizeAnims.STRIKE_TICKS, MycorhizeAnims.LOOPING,
            MycorhizeAnims.HOLD, MycorhizeAnims.MASSUE, MycorhizeAnims.MORT, MycorhizeAnims.EVEIL);
    private static final Map<String, String> LABELS = Map.of("massue", "Massue de mycélium", "spores", "Souffle de spores",
            "racines", "Racines jaillissantes", "vesses", "Vesses-de-loup", "onde", "Onde de mycélium", "enfouir", "Enfouissement",
            "floraison", "Floraison");
    /** Duree de la floraison ; meche de la spore geante (ticks) ; distance de Mycorhize a laquelle l'eclatement le blesse. */
    public static final int BLOOM_TICKS = 20 * 38, FUSE_TICKS = 140;
    public static final double BLAST_REACH = 4.6;
    private @Nullable DungeonWeakPoint bomb;
    private net.minecraft.world.entity.@Nullable LivingEntity carrier;
    private int bombStart = -1, nextBomb, cracks, bombNo;
    private final List<DungeonWeakPoint> bulbs = new ArrayList<>();
    private int bloomStart = -1;
    private boolean buried;

    public MycorhizeEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "mycorhize");
    }

    @Override
    protected AnimSet animSet() {
        return ANIMS;
    }

    @Override
    protected int hurtAnim() {
        return MycorhizeAnims.DEGATS;
    }

    @Override
    public @Nullable String moveLabel(String id) {
        return LABELS.get(id);
    }

    // ------------------------------------------------------------------------------------------ points du corps (monde)

    /** Massue de mycelium (main droite). */
    public Vec3 club(float partial) {
        return local(partial, 0.2, 1.0, 0.95);
    }

    /** Coeur du Mycelium dans sa cage de racines. */
    public Vec3 heart(float partial) {
        return local(partial, 0.45, 0, 2.25);
    }

    public Vec3 mouth(float partial) {
        return local(partial, 0.75, 0, 3.0);
    }

    /** Pore d'une vesse-de-loup dorsale (cote -1 / +1). */
    public Vec3 sac(float partial, int side) {
        return local(partial, -0.55, 0.35 * side, 2.65);
    }

    /** Bord du chapeau (pour les spores qui en tombent). */
    public Vec3 capRim(float partial, double angle) {
        return local(partial, Math.cos(angle) * 1.05 - 0.12, Math.sin(angle) * 1.05, 3.5);
    }

    private Vec3 front(double dist) {
        return position().add(facing().scale(dist));
    }

    private static void sporeBurst(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(p(DUST, SPORE), at.x, at.y + 0.4, at.z, n * 2, spread, 0.4, spread, 0.03);
        level.sendParticles(p(GLINT, GLOW), at.x, at.y + 0.6, at.z, n, spread, 0.5, spread, 0.02);
        level.sendParticles(ParticleTypes.SPORE_BLOSSOM_AIR, at.x, at.y + 0.8, at.z, n, spread, 0.6, spread, 0.0);
    }

    private static void earth(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(p(SHARD, EARTH), at.x, at.y + 0.3, at.z, n, spread, 0.15, spread, 0.22);
        level.sendParticles(p(DUST, 0x5A432E), at.x, at.y + 0.2, at.z, n * 2, spread, 0.1, spread, 0.05);
    }

    // ------------------------------------------------------------------------------------------ entree en scene

    /** Les filaments s'etendent sur le sol, la terre se bombe, il jaillit, deploie son chapeau, rugit et abat sa massue. */
    @Override
    protected void onSpawnAnim(ServerLevel level) {
        int strike = MycorhizeAnims.STRIKE_TICKS[MycorhizeAnims.EVEIL];
        sound(DungeonBossRegistry.SND_MYC_WAKE.get(), 2.4F);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.MYC_FILAMENTS, position(), 7.0F, strike + 90, 0, 0);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.MYC_TERTRE, position(), 3.4F, strike + 60, 0, 0);
        for (int k = 0; k < 8; k++) {
            int kk = k;
            Scheduler.later(level, 2 + k * 5, () -> {
                if (!isAlive()) return;
                Vec3 c = position();
                earth(level, c, 6 + kk, 1.5);
                level.sendParticles(p(GLINT, GLOW), c.x, c.y + 0.3 + kk * 0.3, c.z, 3, 1.0, 0.3, 1.0, 0.02);
            });
        }
        Scheduler.later(level, 44, () -> {                                // le chapeau se deploie : pluie de spores
            if (!isAlive()) return;
            for (int i = 0; i < 12; i++) {
                Vec3 r = capRim(1.0F, i * Math.PI / 6);
                level.sendParticles(p(DUST, SPORE), r.x, r.y, r.z, 3, 0.2, 0.1, 0.2, 0.01);
            }
            sporeBurst(level, position().add(0, 3.2, 0), 10, 1.4);
        });
        Scheduler.later(level, strike - 6, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_MYC_ROAR.get(), 2.8F);
        });
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            Vec3 at = front(2.6);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.MYC_TERTRE, at, 2.6F, 70, 0, 0);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.MYC_ONDE, position(), 11.0F, 26, 18, 0);
            sound(DungeonBossRegistry.SND_MYC_CLUB.get(), 2.4F);
            earth(level, at, 16, 1.2);
            sporeBurst(level, at, 10, 1.0);
        });
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void defineMoves(List<Move> out) {
        move(out, "massue", MycorhizeAnims.MASSUE, 60, 1, 0, 5.5, this::massue);
        move(out, "spores", MycorhizeAnims.SPORES, 170, 1, 0, 9, this::spores);
        move(out, "racines", MycorhizeAnims.RACINES, 140, 1, 4, 22, this::racines);
        move(out, "vesses", MycorhizeAnims.VESSES, 220, 1, 0, 30, this::vesses);
        move(out, "onde", MycorhizeAnims.ONDE, 200, 2, 0, 28, this::onde);
        move(out, "enfouir", MycorhizeAnims.ENFOUIR, 260, 2, 5, 24, this::enfouir);
        move(out, "floraison", MycorhizeAnims.FLORAISON, 900, 3, 0, 40, this::floraison);
    }

    private void massue(ServerLevel level) {
        int strike = MycorhizeAnims.STRIKE_TICKS[MycorhizeAnims.MASSUE];
        Vec3 at = front(3.0);
        telegraph(level, at, 2.8, GLOW, strike);
        playThen(level, MycorhizeAnims.MASSUE, () -> {
            Vec3 c = front(3.0);
            sound(DungeonBossRegistry.SND_MYC_CLUB.get(), 2.2F);
            hitCircle(c, 2.8, 1.4 * damageMultiplier(), e -> knock(e, 0.4, 0.45));
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.MYC_TERTRE, c, 2.4F, 60, 0, 0);
            earth(level, c, 14, 0.9);
            sporeBurst(level, c, 6, 0.8);
        });
    }

    private void spores(ServerLevel level) {
        int strike = MycorhizeAnims.STRIKE_TICKS[MycorhizeAnims.SPORES];
        Vec3 dir = dirTo(aim());
        telegraphCone(level, 9.0, 50, strike, p(DUST, SPORE));
        Scheduler.later(level, strike - 3, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_MYC_SPORES.get(), 2.4F);
        });
        playThen(level, MycorhizeAnims.SPORES, () -> {});
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            Vec3 f = facing();
            for (int i = 0; i < 3; i++) {
                int k = i;
                Scheduler.later(level, i * 4, () -> {
                    if (!isAlive()) return;
                    double d = 2.6 + k * 2.6;
                    Vec3 s = position().add(f.scale(d)).add(new Vec3(-f.z, 0, f.x).scale((k - 1) * 0.6));
                    hazard(level, DungeonHazardEntity.POOL, DungeonHazardEntity.MYC_NUAGE, s, 1.8F + k * 0.5F, 110, 4, 0.22);
                });
            }
            hitCone(f, 9.0, 50, 0.7 * damageMultiplier(), e -> e.addEffect(new net.minecraft.world.effect.MobEffectInstance(
                    net.minecraft.world.effect.MobEffects.POISON, 60, 0), this));
        });
        for (int t = 0; t < 14; t++) {                                    // le souffle : jet de spores depuis la gueule
            Scheduler.later(level, strike + t, () -> {
                if (!isAlive()) return;
                Vec3 m = mouth(1.0F);
                Vec3 f = facing();
                level.sendParticles(p(DUST, SPORE), m.x, m.y, m.z, 0, f.x, -0.15, f.z, 0.6);
                for (int k = 0; k < 4; k++) {
                    double sp = 0.5 + random.nextDouble() * 0.5;
                    level.sendParticles(p(DUST, SPORE), m.x, m.y, m.z, 0, f.x * sp + random.nextGaussian() * 0.12, -0.12 + random.nextGaussian() * 0.06,
                            f.z * sp + random.nextGaussian() * 0.12, 1.0);
                }
                level.sendParticles(p(GLINT, GLOW), m.x + f.x * 2, m.y - 0.5, m.z + f.z * 2, 2, 0.6, 0.3, 0.6, 0.03);
            });
        }
    }

    private void racines(ServerLevel level) {
        int strike = MycorhizeAnims.STRIKE_TICKS[MycorhizeAnims.RACINES];
        List<Vec3> targets = new ArrayList<>();
        for (ServerPlayer pl : foes(level, 24)) targets.add(pl.position());
        if (targets.isEmpty()) targets.add(aim());
        int extra = combatPhase() >= 3 ? 2 : 0;
        Vec3 first = targets.get(0);
        float base = (float) (Mth.atan2(first.z - getZ(), first.x - getX()) * Mth.RAD_TO_DEG) - 90.0F;
        List<Float> yaws = new ArrayList<>();
        for (Vec3 t : targets) yaws.add((float) (Mth.atan2(t.z - getZ(), t.x - getX()) * Mth.RAD_TO_DEG) - 90.0F);
        for (int k = 1; k <= extra; k++) yaws.add(base + (k % 2 == 0 ? 28.0F : -28.0F));
        for (float y : yaws) {
            Vec3 d = new Vec3(-Mth.sin(y * Mth.DEG_TO_RAD), 0, Mth.cos(y * Mth.DEG_TO_RAD));
            telegraphLine(level, d, 18, GLOW, strike);
        }
        Scheduler.later(level, strike - 4, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_MYC_ROOTS.get(), 2.4F);
        });
        playThen(level, MycorhizeAnims.RACINES, () -> {
            Vec3 at = front(1.6);
            earth(level, at, 12, 0.8);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.MYC_TERTRE, at, 1.8F, 50, 0, 0);
            for (float y : yaws) {
                DungeonHazardEntity h = hazard(level, DungeonHazardEntity.LINE, DungeonHazardEntity.MYC_RACINES, at, 18.0F, 70, 2, 1.0)
                        .effects(0.6, 20).facing(y);
                h.setYRot(y);
            }
        });
    }

    private void vesses(ServerLevel level) {
        int strike = MycorhizeAnims.STRIKE_TICKS[MycorhizeAnims.VESSES];
        sound(DungeonBossRegistry.SND_MYC_PUFFS.get(), 2.2F);
        playThen(level, MycorhizeAnims.VESSES, () -> {
            for (int s = -1; s <= 1; s += 2) {
                Vec3 c = sac(1.0F, s);
                level.sendParticles(p(DUST, SPORE), c.x, c.y + 0.3, c.z, 18, 0.2, 0.3, 0.2, 0.08);
                level.sendParticles(p(GLINT, GLOW), c.x, c.y + 0.3, c.z, 8, 0.2, 0.3, 0.2, 0.05);
            }
            List<Vec3> spots = new ArrayList<>();
            for (ServerPlayer pl : foes(level, 32)) spots.add(pl.position());
            if (spots.isEmpty()) spots.add(aim());
            for (int i = 0; i < 3 + combatPhase(); i++) spots.add(randomSpot(4));
            for (int i = 0; i < spots.size(); i++) puffball(level, spots.get(i), 26 + 5 * i);
        });
    }

    /** Vesse-de-loup lancee en cloche : rond de sorciere annonce, eclate en nuage de spores. */
    private void puffball(ServerLevel level, Vec3 at, int delay) {
        hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.MYC_VESSE, at, 2.2F, delay + 26, delay, 1.0).effects(0.45, 0);
    }

    private void onde(ServerLevel level) {
        int strike = MycorhizeAnims.STRIKE_TICKS[MycorhizeAnims.ONDE];
        Scheduler.later(level, strike - 8, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_MYC_ROAR.get(), 1.8F);
        });
        playThen(level, MycorhizeAnims.ONDE, () -> {
            Vec3 at = front(2.2);
            sound(DungeonBossRegistry.SND_MYC_PULSE.get(), 2.6F);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.MYC_TERTRE, at, 3.0F, 70, 0, 0);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.MYC_FILAMENTS, position(), 9.0F, 120, 0, 0);
            hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.MYC_ONDE, position(), 16.0F, 44, 32, 1.0).effects(0.6, 30);
            earth(level, at, 18, 1.4);
            Vec3 h = heart(1.0F);
            level.sendParticles(p(GLINT, HEART), h.x, h.y, h.z, 20, 0.4, 0.4, 0.4, 0.08);
            int clouds = 1 + combatPhase();
            for (int i = 0; i < clouds; i++) {
                Vec3 s = randomSpot(5);
                hazard(level, DungeonHazardEntity.POOL, DungeonHazardEntity.MYC_NUAGE, s, 2.2F, 160, 30 + i * 4, 0.22);
            }
        });
    }

    private void enfouir(ServerLevel level) {
        int sink = MycorhizeAnims.LENGTH_TICKS[MycorhizeAnims.ENFOUIR];
        sound(DungeonBossRegistry.SND_MYC_SINK.get(), 2.2F);
        immobile(sink + 70);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.MYC_TERTRE, position(), 3.0F, sink + 20, 0, 0);
        for (int k = 0; k < 6; k++) Scheduler.later(level, 4 + k * 3, () -> {
            if (isAlive()) earth(level, position(), 8, 1.2);
        });
        playThen(level, MycorhizeAnims.ENFOUIR, () -> {
            buried = true;
            setInvisible(true);
            // le tertre file sous le sol jusqu'a la cible (un tertre tous les 3 ticks), puis il jaillit sous elle
            Vec3 from = position();
            Vec3 to = ground(level, aim());
            int steps = 10;
            for (int i = 1; i <= steps; i++) {
                int k = i;
                Scheduler.later(level, k * 3, () -> {
                    if (!isAlive()) return;
                    Vec3 q = ground(level, from.lerp(to, k / (double) steps));
                    hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.MYC_TERTRE, q, 1.6F, 26, 0, 0);
                    earth(level, q, 6, 0.6);
                    if (k % 3 == 0) soundAt(q, DungeonBossRegistry.SND_MYC_ROOT.get(), 1.2F, 0.7F);
                });
            }
            int hit = steps * 3 + 4;
            int ttl = 18;
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.MYC_FILAMENTS, to, 3.4F, hit + ttl + 30, 0, 0);
            telegraph(level, to, 3.2, GLOW, hit + ttl);
            Scheduler.later(level, hit + ttl - MycorhizeAnims.STRIKE_TICKS[MycorhizeAnims.JAILLIT], () -> {
                if (!isAlive()) return;
                teleportTo(to.x, to.y, to.z);
                Vec3 t = aim();
                float yaw = (float) (Mth.atan2(t.z - to.z, t.x - to.x) * Mth.RAD_TO_DEG) - 90.0F;
                setYRot(yaw);
                setYBodyRot(yaw);
                setYHeadRot(yaw);
                setInvisible(false);
                buried = false;
                sound(DungeonBossRegistry.SND_MYC_ERUPT.get(), 2.6F);
                playThen(level, MycorhizeAnims.JAILLIT, () -> {
                    hitCircle(position(), 3.2, 1.6 * damageMultiplier(), e -> knock(e, 0.9, 0.9));
                    hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.MYC_TERTRE, position(), 3.4F, 70, 0, 0);
                    hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.MYC_ONDE, position(), 6.0F, 18, 12, 0);
                    earth(level, position(), 24, 1.6);
                    sporeBurst(level, position(), 12, 1.4);
                });
            });
        });
    }

    private void floraison(ServerLevel level) {
        if (bloomStart >= 0) return;
        immobile(MycorhizeAnims.LENGTH_TICKS[MycorhizeAnims.FLORAISON]);
        Scheduler.later(level, 6, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_MYC_ROAR.get(), 2.4F);
        });
        Scheduler.later(level, MycorhizeAnims.STRIKE_TICKS[MycorhizeAnims.FLORAISON] - 6, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_MYC_BLOOM.get(), 2.6F);
        });
        playThen(level, MycorhizeAnims.FLORAISON, () -> startBloom(level));
    }

    private void startBloom(ServerLevel level) {
        bloomStart = tickCount;
        cracks = 0;
        bombNo = 0;
        nextBomb = tickCount + 30;
        setBarShield(true);
        warn(level, "Mycorhize s'enracine ! Ramenez la spore géante contre lui avant qu'elle n'éclate !");
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.MYC_FILAMENTS, position(), 10.0F, BLOOM_TICKS, 0, 0);
        immobile(BLOOM_TICKS);
    }

    private int cracksNeeded() {
        return combatPhase() >= 4 ? 4 : 3;
    }

    /** La spore geante germe sur un joueur (a tour de role) : elle le projette loin de Mycorhize et s'accroche a lui. */
    private void plantBomb(ServerLevel level) {
        List<net.minecraft.world.entity.LivingEntity> who = actors(level, 40);
        if (who.isEmpty()) {
            nextBomb = tickCount + 20;
            return;
        }
        net.minecraft.world.entity.LivingEntity e = who.get(bombNo++ % who.size());
        carrier = e;
        bombStart = tickCount;
        DungeonWeakPoint wp = new DungeonWeakPoint(DungeonBossRegistry.WEAK_POINT_SPORE.get(), level);
        wp.setup(this, DungeonWeakPoint.SPORE_BULB, FUSE_TICKS / 20);
        wp.setGuarded(true);
        wp.setPos(e.getX(), e.getY(), e.getZ());
        level.addFreshEntity(wp);
        bomb = wp;
        soundAt(e.position(), DungeonBossRegistry.SND_MYC_BLOOM.get(), 2.2F, 0.8F);
        sporeBurst(level, e.position().add(0, 1.0, 0), 24, 1.0);
        earth(level, e.position(), 14, 0.8);
        if (e instanceof ServerPlayer) knock(e, 2.4, 0.7);                 // projete loin du centre
        warn(level, "Une spore géante germe sur " + e.getName().getString() + " !");
    }

    /** La spore eclate : onde de spores autour d'elle ; contre Mycorhize, elle fend son ecorce. */
    private void detonate(ServerLevel level) {
        DungeonWeakPoint wp = bomb;
        bomb = null;
        carrier = null;
        bombStart = -1;
        nextBomb = tickCount + 50;
        if (wp == null) return;
        Vec3 c = wp.position();
        wp.shatter(level);
        sound(DungeonBossRegistry.SND_MYC_SPOREFALL.get(), 2.4F);
        hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.MYC_ONDE, c, 4.5F, 20, 6, 0.9).effects(0.4, 20);
        hazard(level, DungeonHazardEntity.POOL, DungeonHazardEntity.MYC_NUAGE, c, 2.4F, 120, 6, 0.2);
        sporeBurst(level, c.add(0, 1.2, 0), 40, 1.6);
        double dx = c.x - getX(), dz = c.z - getZ();
        if (dx * dx + dz * dz > BLAST_REACH * BLAST_REACH) {
            warn(level, "La spore éclate trop loin de Mycorhize !");
            return;
        }
        cracks++;
        Vec3 h = heart(1.0F);
        level.sendParticles(p(SHARD, 0x6E5638), h.x, h.y, h.z, 30, 0.8, 0.8, 0.8, 0.25);
        playAnim(MycorhizeAnims.DEGATS);
        sound(DungeonBossRegistry.SND_MYC_HURT.get(), 2.4F);
        if (cracks < cracksNeeded()) {
            warn(level, "La spore éclate contre Mycorhize : son écorce se fend ! (" + cracks + "/" + cracksNeeded() + ")");
            return;
        }
        endBloom();                                                       // ecorce fendue : il s'effondre
        warn(level, "L'écorce éclate : Mycorhize s'effondre !");
        immobile(60);
        expose(120);
        level.sendParticles(p(GLINT, HEART), h.x, h.y, h.z, 40, 0.8, 1.0, 0.8, 0.1);
    }

    /** Vitrine : le figurant est d'abord projete au loin, puis ramene la spore contre Mycorhize. */
    @Override
    public @Nullable Vec3 actorSpot() {
        if (bloomStart < 0) return null;
        Vec3 away = position().add(0, 0, -9);
        if (bombStart < 0) return away;
        Vec3 d = (carrier != null ? carrier.position() : away).subtract(position()).multiply(1, 0, 1);
        d = d.lengthSqr() < 1e-3 ? new Vec3(0, 0, -1) : d.normalize();
        return tickCount - bombStart < 40 ? position().add(d.scale(10.0)) : position().add(d.scale(3.4));
    }

    /** Pendant la floraison : filaments de lueur vers les bulbes, bouffees de spores, fin du temps imparti. */
    @Override
    protected void bossTick(ServerLevel level) {
        if (bloomStart < 0) return;
        int t = tickCount - bloomStart;
        if (bomb != null) {                                               // la spore suit son porteur ; la meche brule
            net.minecraft.world.entity.LivingEntity e = carrier;
            if (e == null || !e.isAlive() || e.isRemoved()) {
                detonate(level);
            } else {
                Vec3 back = e.getLookAngle().multiply(1, 0, 1);
                back = back.lengthSqr() < 1e-3 ? Vec3.ZERO : back.normalize().scale(-0.9);
                bomb.setPos(e.getX() + back.x, e.getY(), e.getZ() + back.z);
                int f = tickCount - bombStart;
                int every = f > FUSE_TICKS - 40 ? 5 : f > FUSE_TICKS - 80 ? 10 : 20;
                if (f % every == 0) {
                    Vec3 c = bomb.position().add(0, 1.4, 0);
                    level.playSound(null, c.x, c.y, c.z, SoundEvents.SLIME_BLOCK_HIT, SoundSource.HOSTILE, 1.5F, 0.6F + f / (float) FUSE_TICKS);
                    level.sendParticles(p(DUST, SPORE), c.x, c.y, c.z, 6 + f / 10, 0.4, 0.4, 0.4, 0.04);
                    level.sendParticles(p(GLINT, GLOW), c.x, c.y, c.z, 3, 0.3, 0.3, 0.3, 0.02);
                    if (f % 20 == 0 && bomb.hits() < bomb.needed() - 1) bomb.progress(level, null, 1);
                    level.broadcastEntityEvent(bomb, (byte) 70);
                }
                Vec3 h = heart(1.0F);                                     // filament de lueur entre la spore et son coeur
                double k = random.nextDouble();
                Vec3 q = h.lerp(bomb.position().add(0, 1.0, 0), k);
                level.sendParticles(p(GLINT, GLOW), q.x, q.y, q.z, 1, 0.05, 0.05, 0.05, 0.0);
                if (f >= FUSE_TICKS) detonate(level);
            }
        } else if (tickCount >= nextBomb && t < BLOOM_TICKS - FUSE_TICKS) {
            plantBomb(level);
        }
        if (bloomStart < 0) return;
        if (t > 40 && t % 90 == 0) {                          // les spores pleuvent sous les joueurs
            sound(DungeonBossRegistry.SND_MYC_BLOOM.get(), 1.5F);
            for (ServerPlayer pl : foes(level, 32)) {
                hazard(level, DungeonHazardEntity.POOL, DungeonHazardEntity.MYC_NUAGE, pl.position(), 2.2F, 140, 24, 0.22);
                puffball(level, pl.position().add(random.nextGaussian() * 2, 0, random.nextGaussian() * 2), 30);
            }
        }
        if (t >= BLOOM_TICKS) sporee(level);
    }

    /** Temps ecoule : la grande sporee balaie toute la salle (on la saute) et laisse des nuages partout. */
    private void sporee(ServerLevel level) {
        warn(level, "La grande sporée envahit la grotte !");
        sound(DungeonBossRegistry.SND_MYC_SPOREFALL.get(), 3.0F);
        sound(DungeonBossRegistry.SND_MYC_ROAR.get(), 3.0F);
        playAnim(MycorhizeAnims.ONDE);
        hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.MYC_ONDE, position(), 24.0F, 50, 34, 2.2).effects(0.8, 40);
        for (int i = 0; i < 6; i++) hazard(level, DungeonHazardEntity.POOL, DungeonHazardEntity.MYC_NUAGE, randomSpot(8), 2.6F, 200, 30, 0.3);
        if (bomb != null) bomb.shatter(level);
        endBloom();
    }

    private void endBloom() {
        bloomStart = -1;
        bomb = null;
        carrier = null;
        bombStart = -1;
        bulbs.clear();
        release();
        setBarShield(false);
    }

    @Override
    public void weakPointHit(ServerLevel level, DungeonWeakPoint wp, ServerPlayer by) {
        Vec3 c = wp.position().add(0, 1.6, 0);
        level.sendParticles(p(DUST, SPORE), c.x, c.y, c.z, 8, 0.4, 0.4, 0.4, 0.05);
        level.sendParticles(p(GLINT, GLOW), c.x, c.y, c.z, 4, 0.3, 0.4, 0.3, 0.02);
        level.playSound(null, c.x, c.y, c.z, SoundEvents.SLIME_BLOCK_HIT, SoundSource.HOSTILE, 1.4F, 0.6F + wp.damageFraction() * 0.4F);
    }

    @Override
    public void weakPointBroken(ServerLevel level, DungeonWeakPoint wp, @Nullable ServerPlayer by) {
        Vec3 c = wp.position().add(0, 1.6, 0);
        soundAt(c, DungeonBossRegistry.SND_MYC_BULB_BREAK.get(), 2.2F, 1.0F);
        sporeBurst(level, c, 20, 0.9);
        level.sendParticles(p(SHARD, 0xBCAEBC), c.x, c.y, c.z, 18, 0.5, 0.5, 0.5, 0.22);
    }

    @Override
    public void hazardEvent(ServerLevel level, DungeonHazardEntity h, int event, int step) {
        Vec3 c = h.position();
        if (event == DungeonHazardEntity.EV_STRIKE && h.style() == DungeonHazardEntity.MYC_VESSE) {
            soundAt(c, DungeonBossRegistry.SND_MYC_PUFF.get(), 1.9F, 0.9F + random.nextFloat() * 0.2F);
            sporeBurst(level, c, 14, 1.0);
            hazard(level, DungeonHazardEntity.POOL, DungeonHazardEntity.MYC_NUAGE, c, 1.8F, 80, 2, 0.18);
        } else if (event == DungeonHazardEntity.EV_STRIKE && h.style() == DungeonHazardEntity.MYC_RACINES) {
            Vec3 q = h.linePoint(step);
            if (step % 3 == 0) soundAt(q, DungeonBossRegistry.SND_MYC_ROOT.get(), 1.2F, 0.9F + random.nextFloat() * 0.2F);
            earth(level, q, 5, 0.4);
        } else if (event == DungeonHazardEntity.EV_STRIKE && h.style() == DungeonHazardEntity.MYC_ONDE && step % 8 == 0) {
            double r = h.radius() * Math.min(1.0, step / (double) Math.max(1, h.delay()));
            for (int i = 0; i < 10; i++) {
                double a = random.nextDouble() * Math.PI * 2;
                level.sendParticles(p(GLINT, GLOW), c.x + Math.cos(a) * r, c.y + 0.3, c.z + Math.sin(a) * r, 2, 0.2, 0.1, 0.2, 0.02);
            }
        } else if (event == DungeonHazardEntity.EV_PULSE && h.style() == DungeonHazardEntity.MYC_NUAGE) {
            level.sendParticles(p(DUST, SPORE), c.x, c.y + 0.6, c.z, 6, h.radius() * 0.5, 0.3, h.radius() * 0.5, 0.01);
        }
    }

    @Override
    protected void onPhaseChange(ServerLevel level, int phase) {
        super.onPhaseChange(level, phase);
        if (phase >= 3 && bloomStart < 0) Scheduler.later(level, 20, () -> {
            if (isAlive() && bloomStart < 0 && !buried) forceMove(level, "floraison");
        });
    }

    // ------------------------------------------------------------------------------------------ reactions, sons

    /** Pendant la floraison (et enfoui), les coups glissent sur la chair spongieuse : rien ne passe. */
    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        if ((bloomStart >= 0 || buried) && !source.is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY)) {
            if (buried) return false;
            Vec3 at = source.getSourcePosition() != null ? source.getSourcePosition() : position().add(0, 2, 0);
            Vec3 c = position().add(0, 2.0, 0).lerp(at, 0.3);
            level.sendParticles(p(SPARK, PALE), c.x, c.y, c.z, 6, 0.3, 0.3, 0.3, 0.04);
            if (tickCount % 4 == 0) level.playSound(null, c.x, c.y, c.z, SoundEvents.SLIME_BLOCK_HIT, SoundSource.HOSTILE, 0.8F, 1.4F);
            return false;
        }
        return super.hurtServer(level, source, amount);
    }

    @Override
    public void die(DamageSource source) {
        if (level() instanceof ServerLevel sl) {
            if (bomb != null) bomb.shatter(sl);
            hazard(sl, DungeonHazardEntity.VISUAL, DungeonHazardEntity.MYC_FILAMENTS, position(), 6.0F, 160, 0, 0);
            hazard(sl, DungeonHazardEntity.VISUAL, DungeonHazardEntity.MYC_TERTRE, position(), 3.4F, 140, 0, 0);
        }
        endBloom();
        buried = false;
        setInvisible(false);
        super.die(source);
    }

    @Override
    public void tick() {
        super.tick();
        if (this.level().isClientSide()) DungeonBossFx.mycorhizeTick(this);
    }

    public boolean blooming() {
        return barShielded();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(DungeonBossRegistry.SND_MYC_STEP.get(), 1.0F, 0.9F + random.nextFloat() * 0.2F);
    }

    @Override
    protected @Nullable SoundEvent getAmbientSound() {
        return DungeonBossRegistry.SND_MYC_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 180;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return DungeonBossRegistry.SND_MYC_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return DungeonBossRegistry.SND_MYC_DEATH.get();
    }
}
