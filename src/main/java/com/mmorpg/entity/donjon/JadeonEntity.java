package com.mmorpg.entity.donjon;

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

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.DUST;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.GLINT;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.SHARD;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.SPARK;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Jadeon, l'Empereur de Jade : boss du Temple de Jade. Au sommet des mille marches, l'empereur qui voulut regner a jamais s'est
 * change en statue de jade vivant : il medite assis en lotus sur une fleur de jade qui flotte, halo de disque bi derriere la
 * tete, quatre disques bi en orbite, sceptre ruyi a la main droite. Quatre phases (socle {@link DungeonBoss}).
 * <ul>
 *   <li>Paume (au contact) : une paume de jade geante s'abat devant lui.</li>
 *   <li>Disques (5-24 blocs) : les disques bi tournoyants partent sur les joueurs, legerement chercheurs.</li>
 *   <li>Sceptre : frappe le sol du sceptre ; des anneaux de jade s'elargissent, a sauter.</li>
 *   <li>Dragon (phase 2) : un dragon d'esprit de jade ondule a travers la salle, d'un bord a l'autre, vers les joueurs.</li>
 *   <li>Portes (phase 2) : neuf portes de lune s'ouvrent au sol autour des joueurs ; une seule, doree, est sure.</li>
 *   <li>Lotus (phase 3) : le lotus s'ouvre et des petales tranchants fusent en etoile, puis une seconde gerbe decalee.</li>
 *   <li>Le Regard de l'Empereur (phases 2 a 4) : invulnerable (barre « PROTEGE »), il medite au centre et son regard (un
 *       secteur de rayons d'or) balaie lentement la salle. Qui bouge sous son regard se change peu a peu en jade (lenteur, puis
 *       petrifie, et l'empereur se soigne) ; qui reste immobile ne risque rien. Un sceau imperial de jade flotte dans son dos :
 *       il faut le frapper trois fois, et chaque coup le fait se retourner d'un coup apres un gong (il faut alors s'immobiliser
 *       ou s'ecarter du regard). De temps en temps il se retourne aussi de lui-meme. Sceau brise : il s'effondre (degats
 *       doubles) ; sinon, au bout du temps, le jugement celeste balaie la salle et il reprend des forces.</li>
 * </ul>
 */
public class JadeonEntity extends DungeonBoss {
    public static final float RENDER_SCALE = 0.5F;
    /** Couleurs : jade, jade clair, or, esprit (vert lumineux), cramoisi, pierre sombre. */
    public static final int JADE = 0x2A9A5E, PALE = 0xC8FFDE, GOLD = 0xFFD66E, SPIRIT = 0x6CEBA6, CRIMSON = 0xC02A30, DARK = 0x0B3A26;
    private static final AnimSet ANIMS = new AnimSet(JadeonAnims.LENGTH_TICKS, JadeonAnims.STRIKE_TICKS, JadeonAnims.LOOPING,
            JadeonAnims.HOLD, JadeonAnims.PAUME, JadeonAnims.MORT, JadeonAnims.EVEIL);
    private static final Map<String, String> LABELS = Map.of("paume", "Paume de jade", "disques", "Disques célestes", "sceptre", "Sceptre impérial",
            "dragon", "Dragon de jade", "portes", "Les neuf portes", "lotus", "Lotus tranchant", "regard", "Le Regard de l'Empereur");
    /** Duree de la meditation ; demi-angle et portee du regard ; coups au sceau ; vitesse de rotation (degres / tick). */
    public static final int MEDIT_TICKS = 20 * 45, SEAL_NEEDED = 3, GONG_TICKS = 26;
    public static final double GAZE_HALF = 35.0, GAZE_RANGE = 24.0, SEAL_DIST = 2.6;
    private static final float TURN = 0.8F;
    private @Nullable DungeonWeakPoint seal;
    private @Nullable DungeonHazardEntity gazeFx;
    private final Map<UUID, Vec3> lastPos = new HashMap<>();
    private final Map<UUID, Integer> stone = new HashMap<>();
    private final Map<UUID, Integer> petrifiedUntil = new HashMap<>();
    private int meditStart = -1, cracks, snapAt = -1, nextSelfSnap, lastCrack = -100;
    private float gazeYaw;
    private boolean caughtOnce;
    private Vec3 meditCenter = Vec3.ZERO;

    public JadeonEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "jadeon");
    }

    @Override
    protected AnimSet animSet() {
        return ANIMS;
    }

    @Override
    protected int hurtAnim() {
        return JadeonAnims.DEGATS;
    }

    @Override
    public @Nullable String moveLabel(String id) {
        return LABELS.get(id);
    }

    // ------------------------------------------------------------------------------------------ points du corps (monde)

    /** Yeux d'or (masque). */
    public Vec3 eyes(float partial) {
        return local(partial, 0.5, 0, 2.55);
    }

    /** Coeur du halo, derriere la tete. */
    public Vec3 halo(float partial) {
        return local(partial, -0.5, 0, 2.6);
    }

    /** Paume gauche tendue. */
    public Vec3 palm(float partial) {
        return local(partial, 1.2, -0.6, 1.6);
    }

    /** Tete du sceptre ruyi. */
    public Vec3 scepter(float partial) {
        return local(partial, 1.3, 0.6, 1.4);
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

    private static Vec3 dirOf(float yaw) {
        float r = yaw * Mth.DEG_TO_RAD;
        return new Vec3(-Mth.sin(r), 0, Mth.cos(r));
    }

    static void jade(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(p(SHARD, JADE), at.x, at.y, at.z, n, spread, spread, spread, 0.14);
        level.sendParticles(p(GLINT, SPIRIT), at.x, at.y, at.z, Math.max(1, n / 2), spread, spread, spread, 0.03);
    }

    static void gold(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(p(GLINT, GOLD), at.x, at.y, at.z, n, spread, spread, spread, 0.03);
        level.sendParticles(p(SPARK, GOLD), at.x, at.y, at.z, Math.max(1, n / 3), spread, spread, spread, 0.08);
    }

    // ------------------------------------------------------------------------------------------ entree en scene

    /** Une statue de jade eteinte, tete basse, sur un lotus pose au sol : un gong lointain, la statue releve la tete, le halo
     *  s'allume, les disques jaillissent autour d'elle et une onde de jade traverse le dallage. */
    @Override
    protected void onSpawnAnim(ServerLevel level) {
        int strike = JadeonAnims.STRIKE_TICKS[JadeonAnims.EVEIL];
        sound(DungeonBossRegistry.SND_JAD_WAKE.get(), 2.8F);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.JAD_MANDALA, position(), 5.0F, strike + 30, 0, 0);
        for (int k = 0; k < 8; k++) {
            int kk = k;
            Scheduler.later(level, 10 + k * 6, () -> {
                if (isAlive()) jade(level, position().add(0, 0.5 + kk * 0.25, 0), 4, 0.7);
            });
        }
        Scheduler.later(level, strike - 10, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_JAD_LAUGH.get(), 2.6F);
        });
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            sound(DungeonBossRegistry.SND_JAD_GONG.get(), 3.0F);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.JAD_GONG, ground(level, position()), 14.0F, 30, 24, 0);
            gold(level, halo(1.0F), 24, 0.6);
            jade(level, position().add(0, 1.6, 0), 24, 1.2);
        });
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void defineMoves(List<Move> out) {
        move(out, "paume", JadeonAnims.PAUME, 70, 1, 0, 6.5, this::paume);
        move(out, "disques", JadeonAnims.DISQUES, 150, 1, 5, 24, this::disques);
        move(out, "sceptre", JadeonAnims.SCEPTRE, 180, 1, 0, 14, this::sceptre);
        move(out, "dragon", JadeonAnims.DRAGON, 220, 2, 0, 30, this::dragon);
        move(out, "portes", JadeonAnims.PORTES, 300, 2, 0, 30, this::portes);
        move(out, "lotus", JadeonAnims.LOTUS, 260, 3, 0, 18, this::lotus);
        move(out, "regard", JadeonAnims.REGARD, 900, 2, 0, 40, this::regard);
    }

    @Override
    protected double preferredDistance() {
        return 0;
    }

    /** La paume s'annonce (empreinte d'or au sol devant lui), puis s'abat : choc et projection. */
    private void paume(ServerLevel level) {
        int strike = JadeonAnims.STRIKE_TICKS[JadeonAnims.PAUME];
        Vec3 at = ground(level, front(3.6));
        immobile(JadeonAnims.LENGTH_TICKS[JadeonAnims.PAUME]);
        hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.JAD_PAUME, at, 3.4F, strike + 26, strike, 1.4).facing(getYRot()).effects(0.8, 30);
        Scheduler.later(level, strike - 3, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_JAD_PALM.get(), 2.6F);
        });
        playThen(level, JadeonAnims.PAUME, () -> gold(level, palm(1.0F), 12, 0.3));
    }

    /** Les quatre disques partent l'un apres l'autre vers les joueurs, en tournoyant. */
    private void disques(ServerLevel level) {
        int strike = JadeonAnims.STRIKE_TICKS[JadeonAnims.DISQUES];
        immobile(JadeonAnims.LENGTH_TICKS[JadeonAnims.DISQUES]);
        Scheduler.later(level, strike - 8, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_JAD_DISCS.get(), 2.6F);
        });
        playThen(level, JadeonAnims.DISQUES, () -> {
            List<LivingEntity> who = actors(level, 30);
            int n = 4 + (combatPhase() >= 3 ? 2 : 0);
            for (int i = 0; i < n; i++) {
                int ii = i;
                Scheduler.later(level, i * 3, () -> {
                    if (!isAlive()) return;
                    double a = ii * Math.PI * 2 / n + tickCount * 0.1;
                    Vec3 from = position().add(Math.cos(a) * 1.4, 1.7, Math.sin(a) * 1.4);
                    LivingEntity t = who.isEmpty() ? null : who.get(ii % who.size());
                    Vec3 goal = t != null ? t.position().add(0, 1.0, 0) : front(10).add(0, 1, 0);
                    Vec3 v = rotY(goal.subtract(from).normalize(), (ii % 2 == 0 ? 1 : -1) * 18).add(0, (goal.y - from.y) / Math.max(1, goal.distanceTo(from)), 0)
                            .normalize().scale(0.75);
                    DungeonShotEntity.fire(level, this, DungeonShotEntity.JAD_DISC, from, v, 0.7 * damageMultiplier(), 0.0F, 70).homing(t, 0.05F);
                    gold(level, from, 4, 0.2);
                });
            }
        });
    }

    @Override
    public void shotHit(ServerLevel level, DungeonShotEntity shot, Vec3 at, @Nullable Entity direct) {
        soundAt(at, DungeonBossRegistry.SND_JAD_DISC.get(), 1.6F, 0.9F + random.nextFloat() * 0.25F);
        jade(level, at, 10, 0.3);
    }

    /** Frappe du sceptre : deux (trois en phase 3) anneaux de jade qui s'elargissent, a sauter. */
    private void sceptre(ServerLevel level) {
        int strike = JadeonAnims.STRIKE_TICKS[JadeonAnims.SCEPTRE];
        immobile(JadeonAnims.LENGTH_TICKS[JadeonAnims.SCEPTRE] + 10);
        Scheduler.later(level, strike - 2, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_JAD_SCEPTER.get(), 2.6F);
        });
        int rings = combatPhase() >= 3 ? 3 : 2;
        for (int k = 0; k < rings; k++) {
            Scheduler.later(level, strike + k * 14, () -> {
                if (!isAlive()) return;
                hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.JAD_ANNEAU, ground(level, position()), 15.0F, 40, 30, 1.1).effects(0.6, 30);
                jade(level, scepter(1.0F), 14, 0.4);
            });
        }
        playAnim(JadeonAnims.SCEPTRE);
    }

    /** Un dragon d'esprit entre par un bord de la salle et la traverse vers un joueur ; en phase 3, deux dragons croises. */
    private void dragon(ServerLevel level) {
        int strike = JadeonAnims.STRIKE_TICKS[JadeonAnims.DRAGON];
        immobile(JadeonAnims.LENGTH_TICKS[JadeonAnims.DRAGON] + 6);
        Scheduler.later(level, strike - 6, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_JAD_DRAGON.get(), 2.8F);
        });
        playThen(level, JadeonAnims.DRAGON, () -> gold(level, halo(1.0F), 20, 0.6));
        List<LivingEntity> who = actors(level, 32);
        int n = combatPhase() >= 3 ? 2 : 1;
        Vec3 c = home();
        for (int i = 0; i < n; i++) {
            Vec3 tgt = who.isEmpty() ? aim() : who.get(i % who.size()).position();
            Vec3 toward = tgt.subtract(c).multiply(1, 0, 1);
            if (toward.lengthSqr() < 1) toward = facing();
            Vec3 dir = rotY(toward.normalize(), i == 0 ? 0 : 90);
            Vec3 from = ground(level, tgt.subtract(dir.scale(14)));
            int d = strike + 16 + i * 14;
            hazard(level, DungeonHazardEntity.LINE, DungeonHazardEntity.JAD_DRAGON, from, 28.0F, d + 34, d, 1.3).facing(yawOf(dir)).effects(0.7, 20);
        }
    }

    /** Neuf portes de lune autour des joueurs (grille 3 x 3) : huit se referment en un eclair, la porte doree reste sure. */
    private void portes(ServerLevel level) {
        int strike = JadeonAnims.STRIKE_TICKS[JadeonAnims.PORTES];
        immobile(JadeonAnims.LENGTH_TICKS[JadeonAnims.PORTES] + 10);
        warn(level, "Les neuf portes s'ouvrent ! Une seule est sûre !");
        Scheduler.later(level, strike - 4, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_JAD_GATES.get(), 2.8F);
        });
        playAnim(JadeonAnims.PORTES);
        Vec3 c = actors(level, 32).isEmpty() ? aim() : actors(level, 32).get(0).position();
        Vec3 f = dirTo(c), side = rotY(f, 90);
        int safe = random.nextInt(9);
        double step = 4.2;
        for (int k = 0; k < 9; k++) {
            int gx = k % 3 - 1, gz = k / 3 - 1;
            Vec3 at = ground(level, c.add(side.scale(gx * step)).add(f.scale(gz * step)));
            int d = strike + 34;
            if (k == safe) {
                hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.JAD_PORTE_SURE, at, 2.1F, d + 20, d, 0);
            } else {
                hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.JAD_PORTE, at, 2.1F, d + 20, d, 1.3).effects(0.5, 20);
            }
        }
    }

    /** Le lotus s'ouvre : seize petales fusent en etoile (au ras du sol), puis une seconde gerbe decalee. */
    private void lotus(ServerLevel level) {
        int strike = JadeonAnims.STRIKE_TICKS[JadeonAnims.LOTUS];
        immobile(JadeonAnims.LENGTH_TICKS[JadeonAnims.LOTUS] + 20);
        Scheduler.later(level, strike - 4, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_JAD_LOTUS.get(), 2.6F);
        });
        playAnim(JadeonAnims.LOTUS);
        float base = random.nextFloat() * 360;
        for (int wave = 0; wave < 2; wave++) {
            int ww = wave;
            for (int k = 0; k < 8; k++) {
                float yaw = base + k * 45 + ww * 22.5F;
                int d = strike + 4 + ww * 22;
                hazard(level, DungeonHazardEntity.LINE, DungeonHazardEntity.JAD_PETALE, ground(level, position().add(dirOf(yaw).scale(1.6))), 15.0F, d + 22, d, 0.9)
                        .facing(yaw).effects(0.3, 20);
            }
        }
    }

    // ------------------------------------------------------------------------------------------ le Regard de l'Empereur

    private void regard(ServerLevel level) {
        if (meditStart >= 0) return;
        immobile(JadeonAnims.LENGTH_TICKS[JadeonAnims.REGARD] * 2);
        sound(DungeonBossRegistry.SND_JAD_GAZE.get(), 3.0F);
        warn(level, "Le Regard de l'Empereur ! Ne bougez pas sous son regard, frappez le sceau dans son dos !");
        playAnim(JadeonAnims.REGARD);
        Scheduler.later(level, 20, () -> {
            if (isAlive() && meditStart < 0) startMedit(level);
        });
    }

    private void startMedit(ServerLevel level) {
        meditStart = tickCount;
        meditCenter = home();
        cracks = 0;
        caughtOnce = false;
        snapAt = -1;
        lastCrack = -100;
        lastPos.clear();
        stone.clear();
        setBarShield(true);
        immobile(MEDIT_TICKS + 40);
        setPos(meditCenter.x, meditCenter.y, meditCenter.z);
        gazeYaw = getYRot();
        nextSelfSnap = tickCount + 200 + random.nextInt(80);
        playAnim(JadeonAnims.REGARD);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.JAD_MANDALA, ground(level, meditCenter), 6.0F, MEDIT_TICKS, 0, 0);
        gazeFx = hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.JAD_REGARD, ground(level, meditCenter), (float) GAZE_RANGE, MEDIT_TICKS + 10, 0, 0)
                .facing(gazeYaw);
        DungeonWeakPoint wp = new DungeonWeakPoint(DungeonBossRegistry.WEAK_POINT_SEAL.get(), level);
        wp.setup(this, DungeonWeakPoint.JAD_SEAL, 9999);
        Vec3 at = sealPos();
        wp.setPos(at.x, at.y, at.z);
        level.addFreshEntity(wp);
        seal = wp;
        jade(level, at.add(0, 0.8, 0), 20, 0.5);
        gold(level, halo(1.0F), 20, 0.6);
    }

    private Vec3 sealPos() {
        Vec3 back = dirOf(gazeYaw).scale(-SEAL_DIST);
        return new Vec3(meditCenter.x + back.x, meditCenter.y + 1.0, meditCenter.z + back.z);
    }

    /** Est-ce sous le regard (secteur devant lui) ? */
    private boolean inGaze(Vec3 at) {
        Vec3 d = new Vec3(at.x - getX(), 0, at.z - getZ());
        double len = d.length();
        if (len > GAZE_RANGE || len < 0.5) return len <= 0.5;
        double dot = d.scale(1 / len).dot(dirOf(gazeYaw));
        return dot > Math.cos(Math.toRadians(GAZE_HALF));
    }

    @Override
    protected void bossTick(ServerLevel level) {
        if (meditStart < 0) return;
        int t = tickCount - meditStart;
        // il tourne lentement ; au gong, volte-face d'un coup
        if (snapAt >= 0 && tickCount >= snapAt) {
            snapAt = -1;
            gazeYaw += 180 + (random.nextFloat() - 0.5F) * 40;
            playAnim(JadeonAnims.VOLTEFACE);
            sound(DungeonBossRegistry.SND_JAD_ROAR.get(), 2.6F);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.JAD_GONG, ground(level, position()), 8.0F, 20, 14, 0);
            gold(level, eyes(1.0F), 20, 0.4);
            Scheduler.later(level, JadeonAnims.LENGTH_TICKS[JadeonAnims.VOLTEFACE], () -> {
                if (isAlive() && meditStart >= 0) playAnim(JadeonAnims.REGARD);
            });
        } else if (snapAt < 0) {
            gazeYaw += TURN * (combatPhase() >= 4 ? 1.4F : 1.0F);
        }
        if (snapAt < 0 && tickCount >= nextSelfSnap) gong(level);
        setPos(meditCenter.x, meditCenter.y, meditCenter.z);
        setDeltaMovement(Vec3.ZERO);
        setYRot(gazeYaw);
        yBodyRot = gazeYaw;
        yHeadRot = gazeYaw;
        if (gazeFx != null && !gazeFx.isRemoved()) gazeFx.facing(gazeYaw);
        DungeonWeakPoint s = seal;
        if (s != null && !s.isRemoved()) {
            Vec3 at = sealPos();
            s.setPos(at.x, at.y, at.z);
            s.setYRot(gazeYaw);
            s.yBodyRot = gazeYaw;
            s.setGuarded(tickCount - lastCrack < 50);
        }
        // le regard : qui bouge dedans se change peu a peu en jade
        for (LivingEntity e : actors(level, GAZE_RANGE + 4)) {
            UUID id = e.getUUID();
            Vec3 now = e.position(), before = lastPos.put(id, now);
            if (petrifiedUntil.getOrDefault(id, -1) > tickCount) continue;
            boolean moving = before != null && now.subtract(before).horizontalDistanceSqr() > 0.0016;
            int st = stone.getOrDefault(id, 0);
            if (inGaze(now) && moving) {
                st += 2;
                if (st % 6 == 0) level.sendParticles(p(SHARD, JADE), now.x, now.y + 0.8, now.z, 3, 0.3, 0.5, 0.3, 0.05);
                e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 10, 1), this);
                if (st >= 30) {
                    st = 0;
                    petrify(level, e);
                }
            } else {
                st = Math.max(0, st - 1);
            }
            stone.put(id, st);
        }
        if (t > 0 && t % 120 == 60) gold(level, halo(1.0F), 10, 0.6);
        if (t >= MEDIT_TICKS) judgement(level);
    }

    /** Un gong : dans un instant il se retourne d'un coup. */
    private void gong(ServerLevel level) {
        snapAt = tickCount + GONG_TICKS;
        nextSelfSnap = tickCount + 180 + random.nextInt(100);
        sound(DungeonBossRegistry.SND_JAD_GONG.get(), 3.0F);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.JAD_GONG, ground(level, position()), 6.0F, 26, 20, 0);
        gold(level, halo(1.0F), 16, 0.5);
    }

    /** Petrifie : gangue de jade, cloue sur place, blesse ; l'empereur se soigne un peu. */
    private void petrify(ServerLevel level, LivingEntity e) {
        petrifiedUntil.put(e.getUUID(), tickCount + 50);
        caughtOnce = true;
        soundAt(e.position(), DungeonBossRegistry.SND_JAD_STONE.get(), 2.0F, 0.9F + random.nextFloat() * 0.2F);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.JAD_PETRIF, e.position(), 0.9F, 50, 0, 0);
        jade(level, e.position().add(0, 1.0, 0), 20, 0.4);
        if (e instanceof ServerPlayer) {
            e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 50, 9), this);
            e.addEffect(new MobEffectInstance(MobEffects.MINING_FATIGUE, 50, 3), this);
            com.mmorpg.combat.RpgCombat.mobHit(this, e, 0.8 * damageMultiplier());
            heal(getMaxHealth() * 0.015F);
        }
        warn(level, "Pétrifié par le regard de l'Empereur !");
    }

    /** Un coup au sceau : il se fend, l'empereur se retourne apres un gong ; trois coups et le sceau se brise. */
    @Override
    public void weakPointHit(ServerLevel level, DungeonWeakPoint wp, ServerPlayer by) {
        if (meditStart < 0 || wp != seal || tickCount - lastCrack < 50) return;
        LivingEntity who = by.isSpectator() ? nearestActor(level, wp.position()) : by;
        if (who != null && inGaze(who.position())) {                       // frappe sous son regard : rien, et la gangue
            petrify(level, who);
            return;
        }
        lastCrack = tickCount;
        cracks++;
        soundAt(wp.position().add(0, 0.8, 0), DungeonBossRegistry.SND_JAD_CRACK.get(), 2.4F, 0.9F + cracks * 0.08F);
        jade(level, wp.position().add(0, 0.8, 0), 18, 0.4);
        gold(level, wp.position().add(0, 0.8, 0), 8, 0.3);
        if (cracks >= SEAL_NEEDED) {
            wp.shatter(level);
            return;
        }
        warn(level, "Le sceau se fend (" + cracks + "/" + SEAL_NEEDED + ") ! L'Empereur se retourne !");
        gong(level);
    }

    @Override
    public void weakPointGuardedHit(ServerLevel level, DungeonWeakPoint wp, ServerPlayer by) {
        level.sendParticles(p(GLINT, GOLD), wp.getX(), wp.getY() + 0.9, wp.getZ(), 4, 0.4, 0.4, 0.4, 0.02);
    }

    @Override
    public void weakPointBroken(ServerLevel level, DungeonWeakPoint wp, @Nullable ServerPlayer by) {
        if (wp != seal || meditStart < 0) return;
        Vec3 c = wp.position().add(0, 0.8, 0);
        soundAt(c, DungeonBossRegistry.SND_JAD_SEAL_BREAK.get(), 3.0F, 1.0F);
        jade(level, c, 40, 0.8);
        gold(level, c, 20, 0.6);
        endMedit();
        warn(level, "Le sceau impérial se brise : l'Empereur vacille !");
        sound(DungeonBossRegistry.SND_JAD_CRY.get(), 2.6F);
        playAnim(JadeonAnims.DEGATS);
        immobile(60);
        expose(140);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.JAD_GONG, ground(level, position()), 10.0F, 30, 24, 0);
    }

    private @Nullable LivingEntity nearestActor(ServerLevel level, Vec3 c) {
        LivingEntity best = null;
        for (LivingEntity e : actors(level, 30)) if (best == null || e.distanceToSqr(c) < best.distanceToSqr(c)) best = e;
        return best;
    }

    /** Temps ecoule : le jugement celeste, une onde d'or qui balaie toute la salle (a sauter) ; il reprend des forces. */
    private void judgement(ServerLevel level) {
        warn(level, "Le jugement céleste !");
        sound(DungeonBossRegistry.SND_JAD_ROAR.get(), 3.0F);
        sound(DungeonBossRegistry.SND_JAD_GONG.get(), 3.0F);
        hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.JAD_ANNEAU, ground(level, position()), 24.0F, 50, 34, 2.2).effects(0.8, 60);
        heal(getMaxHealth() * 0.08F);
        DungeonWeakPoint s = seal;
        if (s != null && !s.broken()) s.shatter(level);
        endMedit();
    }

    private void endMedit() {
        meditStart = -1;
        snapAt = -1;
        seal = null;
        if (gazeFx != null) gazeFx.discard();
        gazeFx = null;
        setBarShield(false);
        release();
        stopAnim(JadeonAnims.REGARD);
    }

    /** Vitrine : le figurant contourne l'empereur pour atteindre le sceau ; quand le gong sonne il s'ecarte du regard (la
     *  premiere fois il traine et se fait petrifier). */
    @Override
    public @Nullable Vec3 actorSpot() {
        if (meditStart < 0 || seal == null || !(level() instanceof ServerLevel)) return null;
        LivingEntity actor = nearestActor((ServerLevel) level(), meditCenter);
        if (actor != null && petrifiedUntil.getOrDefault(actor.getUUID(), -1) > tickCount) return null;   // change en jade : fige
        if (snapAt >= 0 || tickCount - lastCrack < 40) {
            if (!caughtOnce) {                                            // la premiere fois, il traverse son regard... et se fait prendre
                if (snapAt >= 0) return null;
                Vec3 fr = dirOf(gazeYaw).scale(7);
                return new Vec3(meditCenter.x + fr.x, meditCenter.y, meditCenter.z + fr.z);
            }
            Vec3 side = rotY(dirOf(gazeYaw), 90).scale(4.5);
            return new Vec3(meditCenter.x + side.x, meditCenter.y, meditCenter.z + side.z);
        }
        Vec3 back = dirOf(gazeYaw).scale(-(SEAL_DIST + 1.4));
        return new Vec3(meditCenter.x + back.x, meditCenter.y, meditCenter.z + back.z);
    }

    @Override
    protected void onPhaseChange(ServerLevel level, int phase) {
        super.onPhaseChange(level, phase);
        if (phase >= 2 && meditStart < 0) Scheduler.later(level, 20, () -> {
            if (isAlive() && meditStart < 0) forceMove(level, "regard");
        });
    }

    @Override
    public void hazardEvent(ServerLevel level, DungeonHazardEntity h, int event, int step) {
        Vec3 c = h.position();
        if (event != DungeonHazardEntity.EV_STRIKE) return;
        switch (h.style()) {
            case DungeonHazardEntity.JAD_PAUME -> {
                level.sendParticles(p(SHARD, JADE), c.x, c.y + 0.3, c.z, 24, 1.2, 0.2, 1.2, 0.25);
                gold(level, c.add(0, 0.4, 0), 14, 1.0);
                level.sendParticles(ParticleTypes.EXPLOSION, c.x, c.y + 0.4, c.z, 1, 0, 0, 0, 0);
            }
            case DungeonHazardEntity.JAD_DRAGON -> {
                if (step == 2) soundAt(c, DungeonBossRegistry.SND_JAD_DRAGON.get(), 2.0F, 1.1F);
                if (step % 3 == 0) {
                    Vec3 q = h.linePoint(step);
                    level.sendParticles(p(GLINT, SPIRIT), q.x, q.y + 1.2, q.z, 3, 0.5, 0.5, 0.5, 0.02);
                }
            }
            case DungeonHazardEntity.JAD_PORTE -> {
                if (random.nextInt(3) == 0) soundAt(c, DungeonBossRegistry.SND_JAD_GATE.get(), 1.8F, 0.9F + random.nextFloat() * 0.2F);
                jade(level, c.add(0, 0.5, 0), 12, 0.8);
            }
            case DungeonHazardEntity.JAD_PETALE -> {
                if (step % 4 == 0) {
                    Vec3 q = h.linePoint(step);
                    level.sendParticles(p(GLINT, 0xFFB8C8), q.x, q.y + 0.4, q.z, 1, 0.2, 0.1, 0.2, 0.01);
                }
            }
            case DungeonHazardEntity.JAD_ANNEAU -> {
                if (step == 0) jade(level, c.add(0, 0.3, 0), 10, 0.6);
            }
            default -> {
            }
        }
    }

    // ------------------------------------------------------------------------------------------ reactions, sons

    /** Pendant la meditation, ses coups ne le blessent pas : seul le sceau compte. */
    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        if (meditStart >= 0 && !source.is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY)) {
            if (tickCount % 5 == 0) level.playSound(null, getX(), getY() + 2, getZ(), SoundEvents.SHIELD_BLOCK.value(), SoundSource.HOSTILE, 1.0F, 0.6F);
            return false;
        }
        return super.hurtServer(level, source, amount);
    }

    @Override
    public void die(DamageSource source) {
        if (level() instanceof ServerLevel sl) {
            DungeonWeakPoint s = seal;
            if (s != null) s.shatter(sl);
            jade(sl, position().add(0, 1.8, 0), 50, 1.2);
            gold(sl, halo(1.0F), 30, 0.8);
        }
        endMedit();
        super.die(source);
    }

    @Override
    public void tick() {
        super.tick();
        if (this.level().isClientSide()) DungeonBossFx.jadeonTick(this);
    }

    public boolean meditating() {
        return barShielded();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(DungeonBossRegistry.SND_JAD_STEP.get(), 0.5F, 0.9F + random.nextFloat() * 0.2F);
    }

    @Override
    protected @Nullable SoundEvent getAmbientSound() {
        return DungeonBossRegistry.SND_JAD_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 200;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return DungeonBossRegistry.SND_JAD_CRY.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return DungeonBossRegistry.SND_JAD_DEATH.get();
    }
}
