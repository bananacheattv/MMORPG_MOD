package com.mmorpg.entity.donjon;

import com.mmorpg.entity.FxKind;
import com.mmorpg.server.Scheduler;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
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
 * Geodrax, le Coeur de la Geode : boss de la Mine d'Amethyste. Les gobelins ont creuse trop loin, la ou la pierre chante ;
 * la bete de roche a dos de geode s'est reveillee. Quatre phases (socle {@link DungeonBoss}).
 * <ul>
 *   <li>Griffes (au contact) : se cabre et abat ses pattes avant ; cone de 6,5 blocs, le sol se fend.</li>
 *   <li>Fauche de cristal (au contact) : pivote, la masse de cristaux de sa queue balaie tout autour et repousse loin.</li>
 *   <li>Gerbe d'eclats (4-24 blocs) : son dos s'illumine et crache un eventail d'eclats d'amethyste (deux salves en phase 2+).</li>
 *   <li>Pluie de stalactites : rugit vers la voute ; des stalactites tombent sur des cercles annonces (un sous chaque joueur).</li>
 *   <li>Eruption cristalline (phase 2) : frappe le sol ; une ligne de cristaux jaillit vers la cible (trois en eventail en phase 3+).</li>
 *   <li>Avalanche (phase 2) : se roule en boule et devale l'arene en rebondissant.</li>
 *   <li>Chant de la geode (phase 3 et 4, a l'entree de chaque phase) : il chante, une carapace de resonance le rend
 *       invulnerable (barre « PROTEGE ») et des piliers de cristal indestructibles surgissent autour de lui. La geode s'emballe :
 *       il se roule en boule et fonce sur un joueur apres l'avoir marque. Il faut se placer derriere un pilier pour qu'il s'y
 *       fracasse : chaque pilier brise fend la carapace et l'etourdit. Tous brises a temps : il s'effondre (degats doubles) ;
 *       sinon la geode entre en resonance et une grande onde balaie l'arene.</li>
 * </ul>
 */
public class GeodraxEntity extends DungeonBoss {
    public static final float RENDER_SCALE = 0.5F;
    /** Couleurs : amethyste vive, lilas pale, roche. */
    public static final int AME = 0xB57BFF, PALE = 0xEBD6FF, DEEP = 0x6A2AA8, ROCK = 0x8A7C78;
    private static final AnimSet ANIMS = new AnimSet(GeodraxAnims.LENGTH_TICKS, GeodraxAnims.STRIKE_TICKS, GeodraxAnims.LOOPING,
            GeodraxAnims.HOLD, GeodraxAnims.GRIFFES, GeodraxAnims.MORT, GeodraxAnims.EVEIL);
    private static final Map<String, String> LABELS = Map.of("griffes", "Griffes de roche", "queue", "Fauche de cristal",
            "eclats", "Gerbe d'éclats", "stalactites", "Pluie de stalactites", "eruption", "Éruption cristalline",
            "roulade", "Avalanche", "chant", "Chant de la géode");
    /** Duree laissee pour briser les cristaux resonnants avant la grande onde (ticks). */
    public static final int SONG_TICKS = 20 * 28;
    private final List<DungeonWeakPoint> pylons = new ArrayList<>();
    private int songStart = -1, songPhase, rollUntil = -1, rollNo, crashes, nextRoll;
    private Vec3 rollDir = Vec3.ZERO;

    public GeodraxEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "geodrax");
    }

    @Override
    protected AnimSet animSet() {
        return ANIMS;
    }

    @Override
    protected int hurtAnim() {
        return GeodraxAnims.DEGATS;
    }

    @Override
    public @Nullable String moveLabel(String id) {
        return LABELS.get(id);
    }

    // ------------------------------------------------------------------------------------------ points du corps (monde)

    /** Gueule (souffle d'eclats, rugissement). */
    public Vec3 mouth(float partial) {
        return local(partial, 3.2, 0, 1.3);
    }

    /** Coeur de geode, au milieu du poitrail. */
    public Vec3 heart(float partial) {
        return local(partial, 1.75, 0, 1.5);
    }

    /** Sommet des grappes du dos (i = 0..2 : avant, milieu, arriere). */
    public Vec3 crest(float partial, int i) {
        return local(partial, 0.4 - i * 0.9, 0, 3.6 - i * 0.6);
    }

    /** Masse de cristaux au bout de la queue (au repos). */
    public Vec3 mace(float partial) {
        return local(partial, -4.2, 0, 0.7);
    }

    private Vec3 front(double dist) {
        return position().add(facing().scale(dist));
    }

    // ------------------------------------------------------------------------------------------ entree en scene

    @Override
    protected void onSpawnAnim(ServerLevel level) {
        int strike = GeodraxAnims.STRIKE_TICKS[GeodraxAnims.EVEIL];
        sound(DungeonBossRegistry.SND_GEO_WAKE.get(), 2.4F);
        for (int k = 0; k < 4; k++) {
            int kk = k;
            Scheduler.later(level, 6 + k * 11, () -> {
                if (!isAlive()) return;
                Vec3 c = position();
                level.sendParticles(p(DUST, ROCK), c.x, c.y + 0.3, c.z, 18 + kk * 6, 1.6, 0.2, 1.6, 0.04);
                level.sendParticles(p(SHARD, AME), c.x, c.y + 2.5, c.z, 6 + kk * 3, 1.2, 0.8, 1.2, 0.12);
                Vec3 cr = crest(1.0F, kk % 3);
                level.sendParticles(p(GLINT, AME), cr.x, cr.y, cr.z, 4 + kk * 2, 0.5, 0.4, 0.5, 0.02);
                for (int i = 0; i < 3; i++) {                                   // poussiere qui tombe de la voute
                    Vec3 r = c.add(random.nextGaussian() * 4, 7 + random.nextDouble() * 3, random.nextGaussian() * 4);
                    level.sendParticles(p(DUST, ROCK), r.x, r.y, r.z, 4, 0.3, 0.1, 0.3, 0.0);
                }
            });
        }
        Scheduler.later(level, strike - 4, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_GEO_ROAR.get(), 2.8F);
        });
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            Vec3 h = heart(1.0F);
            level.sendParticles(p(GLINT, PALE), h.x, h.y, h.z, 24, 0.4, 0.4, 0.4, 0.08);
            for (int i = 0; i < 3; i++) {
                Vec3 cr = crest(1.0F, i);
                level.sendParticles(p(SPARK, PALE), cr.x, cr.y, cr.z, 10, 0.5, 0.5, 0.5, 0.05);
                level.sendParticles(p(SHARD, AME), cr.x, cr.y, cr.z, 10, 0.4, 0.3, 0.4, 0.2);
            }
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.GEO_WAVE, position(), 12.0F, 24, 16, 0);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.GEO_CRACKS, position(), 3.4F, 80, 0, 0);
            level.sendParticles(p(DUST, ROCK), getX(), getY() + 0.2, getZ(), 60, 3.0, 0.1, 3.0, 0.12);
        });
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void defineMoves(List<Move> out) {
        move(out, "griffes", GeodraxAnims.GRIFFES, 60, 1, 0, 6.5, this::griffes);
        move(out, "queue", GeodraxAnims.QUEUE, 150, 1, 0, 6.0, this::queue);
        move(out, "eclats", GeodraxAnims.ECLATS, 120, 1, 4, 24, this::eclats);
        move(out, "stalactites", GeodraxAnims.RUGISSEMENT, 210, 1, 0, 30, this::stalactites);
        move(out, "eruption", GeodraxAnims.ERUPTION, 150, 2, 3, 22, this::eruption);
        move(out, "roulade", GeodraxAnims.ROULADE, 230, 2, 6, 26, this::roulade);
        move(out, "chant", GeodraxAnims.CHANT, 900, 3, 0, 40, this::chant);
    }

    private void griffes(ServerLevel level) {
        int strike = GeodraxAnims.STRIKE_TICKS[GeodraxAnims.GRIFFES];
        telegraphCone(level, 6.5, 40, strike, p(SPARK, AME));
        Scheduler.later(level, strike - 6, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_GEO_CLAWS.get(), 2.0F);
        });
        playThen(level, GeodraxAnims.GRIFFES, () -> {
            Vec3 at = front(3.6);
            hitCone(facing(), 6.5, 40, 1.3 * damageMultiplier(), e -> knock(e, 0.5, 0.35));
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.GEO_CRACKS, at, 2.6F, 60, 0, 0);
            level.sendParticles(p(DUST, ROCK), at.x, at.y + 0.2, at.z, 30, 1.2, 0.1, 1.2, 0.08);
            level.sendParticles(p(SHARD, ROCK), at.x, at.y + 0.3, at.z, 14, 0.8, 0.1, 0.8, 0.15);
            level.sendParticles(p(SHARD, AME), at.x, at.y + 0.3, at.z, 6, 0.6, 0.1, 0.6, 0.15);
        });
    }

    private void queue(ServerLevel level) {
        int strike = GeodraxAnims.STRIKE_TICKS[GeodraxAnims.QUEUE];
        telegraph(level, position(), 6.0, AME, strike);
        Scheduler.later(level, strike - 7, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_GEO_TAIL.get(), 2.0F);
        });
        playThen(level, GeodraxAnims.QUEUE, () -> {
            fx(level, FxKind.SPIN_ARC, position().add(0, 0.8, 0), 6.0, AME, 10);
            hitCircle(position(), 6.0, 1.1 * damageMultiplier(), e -> knock(e, 1.5, 0.45));
            for (int i = 0; i < 16; i++) {
                double a = i * Math.PI / 8;
                level.sendParticles(p(DUST, ROCK), getX() + Math.cos(a) * 5, getY() + 0.2, getZ() + Math.sin(a) * 5, 2, 0.3, 0.05, 0.3, 0.05);
            }
            level.sendParticles(p(SHARD, AME), getX(), getY() + 0.8, getZ(), 12, 3.0, 0.3, 3.0, 0.18);
        });
    }

    private void eclats(ServerLevel level) {
        int strike = GeodraxAnims.STRIKE_TICKS[GeodraxAnims.ECLATS];
        for (int t = 0; t < strike; t += 3) {
            Scheduler.later(level, t, () -> {
                if (!isAlive()) return;
                for (int i = 0; i < 3; i++) {
                    Vec3 c = crest(1.0F, i);
                    level.sendParticles(p(GLINT, AME), c.x, c.y, c.z, 2, 0.4, 0.4, 0.4, 0.01);
                }
            });
        }
        Scheduler.later(level, strike - 5, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_GEO_SHARDS.get(), 2.0F);
        });
        playThen(level, GeodraxAnims.ECLATS, () -> {
            volley(level, 5 + combatPhase());
            if (combatPhase() >= 2) Scheduler.later(level, 9, () -> {
                if (isAlive()) {
                    sound(DungeonBossRegistry.SND_GEO_SHARDS.get(), 1.6F);
                    volley(level, 4 + combatPhase());
                }
            });
        });
    }

    /** Eventail d'eclats d'amethyste tires du dos vers la cible. */
    private void volley(ServerLevel level, int n) {
        Vec3 target = aim();
        Vec3 from = crest(1.0F, 0).add(0, -0.4, 0);
        Vec3 to = target.add(0, 0.9, 0).subtract(from);
        double yaw = Math.atan2(to.z, to.x), flat = Math.hypot(to.x, to.z), pitch = Math.atan2(to.y, flat);
        double spread = Math.toRadians(70);
        for (int i = 0; i < n; i++) {
            double a = yaw + (n == 1 ? 0 : -spread / 2 + spread * i / (n - 1)) + (random.nextDouble() - 0.5) * 0.06;
            double sp = 0.95, up = Math.sin(pitch) * sp + 0.12;
            Vec3 v = new Vec3(Math.cos(a) * Math.cos(pitch) * sp, up, Math.sin(a) * Math.cos(pitch) * sp);
            DungeonShotEntity.fire(level, this, DungeonShotEntity.GEODE_SHARD, from, v, 0.55 * damageMultiplier(), 0.015F, 40);
        }
        level.sendParticles(p(SPARK, PALE), from.x, from.y, from.z, 10, 0.6, 0.4, 0.6, 0.06);
    }

    private void stalactites(ServerLevel level) {
        int strike = GeodraxAnims.STRIKE_TICKS[GeodraxAnims.RUGISSEMENT];
        Scheduler.later(level, strike - 6, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_GEO_ROAR.get(), 2.6F);
        });
        playThen(level, GeodraxAnims.RUGISSEMENT, () -> {
            Vec3 m = mouth(1.0F);
            level.sendParticles(p(DUST, ROCK), m.x, m.y + 0.5, m.z, 20, 0.6, 0.6, 0.6, 0.05);
            List<Vec3> spots = new ArrayList<>();
            for (ServerPlayer pl : foes(level, 32)) spots.add(pl.position());
            if (spots.isEmpty()) spots.add(aim());
            for (int i = 0; i < 3 + combatPhase(); i++) spots.add(randomSpot(4));
            for (int i = 0; i < spots.size(); i++) {
                int delay = 30 + 5 * i;
                hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.GEO_STALACTITE, spots.get(i), 2.2F, delay + 36, delay, 1.2)
                        .effects(0.3, 30);
            }
        });
    }

    private void eruption(ServerLevel level) {
        Scheduler.later(level, 3, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_GEO_ERUPTION.get(), 2.2F);
        });
        playThen(level, GeodraxAnims.ERUPTION, () -> {
            Vec3 dir = dirTo(aim());
            float base = (float) (Mth.atan2(dir.z, dir.x) * Mth.RAD_TO_DEG) - 90.0F;
            Vec3 at = front(2.4);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.GEO_CRACKS, at, 2.0F, 50, 0, 0);
            level.sendParticles(p(DUST, ROCK), at.x, at.y + 0.2, at.z, 24, 1.0, 0.1, 1.0, 0.08);
            int lines = combatPhase() >= 3 ? 3 : 1;
            for (int k = 0; k < lines; k++) {
                float yaw = base + (k - (lines - 1) / 2.0F) * 25.0F;
                DungeonHazardEntity h = hazard(level, DungeonHazardEntity.LINE, DungeonHazardEntity.GEO_SPIKES, at, 18.0F, 60, 2, 1.0)
                        .effects(0.55, 0).facing(yaw);
                h.setYRot(yaw);
            }
        });
    }

    private void roulade(ServerLevel level) {
        int strike = GeodraxAnims.STRIKE_TICKS[GeodraxAnims.ROULADE];
        Vec3 dir = dirTo(aim());
        telegraphLine(level, dir, 16, AME, strike);
        Scheduler.later(level, 2, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_GEO_ROLL.get(), 2.2F);
        });
        playThen(level, GeodraxAnims.ROULADE, () -> {
            int ticks = 26;
            dash(dirTo(aim()), ticks, 0.85, 1.3 * damageMultiplier());
            for (int t = 6; t < ticks; t += 7) {
                Scheduler.later(level, t, () -> {
                    if (!isAlive()) return;
                    sound(DungeonBossRegistry.SND_GEO_BOUNCE.get(), 1.8F);
                    level.sendParticles(p(DUST, ROCK), getX(), getY() + 0.2, getZ(), 20, 1.2, 0.1, 1.2, 0.06);
                    level.sendParticles(p(SHARD, AME), getX(), getY() + 0.5, getZ(), 5, 0.8, 0.2, 0.8, 0.12);
                });
            }
            Scheduler.later(level, ticks, () -> {
                if (!isAlive()) return;
                sound(DungeonBossRegistry.SND_GEO_BOUNCE.get(), 2.2F);
                hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.GEO_CRACKS, position(), 3.0F, 60, 0, 0);
                hitCircle(position(), 3.8, 0.8 * damageMultiplier(), e -> knock(e, 1.0, 0.5));
                level.sendParticles(p(DUST, ROCK), getX(), getY() + 0.2, getZ(), 40, 2.0, 0.1, 2.0, 0.1);
            });
        });
    }

    private void chant(ServerLevel level) {
        if (songStart >= 0) return;
        immobile(GeodraxAnims.LENGTH_TICKS[GeodraxAnims.CHANT]);
        Scheduler.later(level, 4, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_GEO_SONG.get(), 2.6F);
        });
        playThen(level, GeodraxAnims.CHANT, () -> startSong(level));
    }

    private void startSong(ServerLevel level) {
        songStart = tickCount;
        songPhase = combatPhase();
        rollUntil = -1;
        rollNo = 0;
        crashes = 0;
        setBarShield(true);
        warn(level, "La géode s'emballe ! Attirez Géodrax contre les piliers de cristal !");
        Vec3 home = hasHome() ? Vec3.atBottomCenterOf(getHomePosition()) : position();
        int n = combatPhase() >= 4 ? 4 : 3;
        double a0 = random.nextDouble() * Math.PI * 2;
        for (int i = 0; i < n; i++) {
            double a = a0 + i * Math.PI * 2 / n;
            Vec3 at = ground(level, new Vec3(home.x + Math.cos(a) * 9.0, getY(), home.z + Math.sin(a) * 9.0));
            DungeonWeakPoint wp = new DungeonWeakPoint(DungeonBossRegistry.WEAK_POINT.get(), level);
            wp.setup(this, DungeonWeakPoint.GEODE_PYLON, 999);
            wp.setGuarded(true);                                          // indestructible a la main : seule sa charge le brise
            wp.setPos(at.x, at.y, at.z);
            wp.setYRot((float) (a * Mth.RAD_TO_DEG));
            level.addFreshEntity(wp);
            pylons.add(wp);
            int k = i;
            Scheduler.later(level, 2 + k * 4, () -> {
                soundAt(at, DungeonBossRegistry.SND_GEO_PYLON.get(), 2.0F, 0.9F + k * 0.06F);
                level.sendParticles(p(DUST, ROCK), at.x, at.y + 0.2, at.z, 20, 0.8, 0.1, 0.8, 0.06);
                level.sendParticles(p(SHARD, AME), at.x, at.y + 0.6, at.z, 10, 0.4, 0.4, 0.4, 0.15);
            });
        }
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.GEO_WAVE, position(), 9.0F, 20, 14, 0);
    }

    /** Cible de la prochaine charge : les joueurs a tour de role (sans joueur, le pilier le plus proche). */
    private @Nullable Entity rollTarget(ServerLevel level) {
        List<net.minecraft.world.entity.LivingEntity> fs = actors(level, 40);
        return fs.isEmpty() ? null : fs.get(rollNo % fs.size());
    }

    /** Vitrine : le figurant se cache derriere le pilier le plus proche. */
    @Override
    public @Nullable Vec3 actorSpot() {
        if (songStart < 0 || pylons.isEmpty()) return null;
        DungeonWeakPoint best = null;
        for (DungeonWeakPoint w : pylons) if (!w.broken() && (best == null || w.distanceToSqr(this) < best.distanceToSqr(this))) best = w;
        if (best == null) return null;
        Vec3 d = best.position().subtract(position()).multiply(1, 0, 1).normalize();
        return best.position().add(d.scale(3.0));
    }

    /** Marque sa cible (cercle sous ses pieds qui la suit), gratte le sol, puis se roule en boule et fonce la ou elle se
     *  trouve a cet instant : le temps de se cacher derriere un pilier. */
    private void chantRoll(ServerLevel level) {
        Entity target = rollTarget(level);
        rollNo++;
        Vec3 first = target != null ? target.position() : aim();
        int wind = GeodraxAnims.STRIKE_TICKS[GeodraxAnims.ROULADE] + 16;
        immobile(wind + 4);
        nextRoll = tickCount + wind + 60;
        telegraphLine(level, dirTo(first), 22, AME, wind);
        for (int k = 0; k < wind; k += 4) {
            Scheduler.later(level, k, () -> {
                if (!isAlive() || songStart < 0) return;
                Vec3 q = target != null ? target.position() : first;
                level.sendParticles(p(GLINT, AME), q.x, q.y + 0.1, q.z, 6, 0.6, 0.02, 0.6, 0.0);
                net.minecraft.world.entity.LivingEntity le = target instanceof net.minecraft.world.entity.LivingEntity l2 ? l2 : getTarget();
                if (le != null) faceTarget(le, 30.0F);
            });
        }
        Scheduler.later(level, 2, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_GEO_ROLL.get(), 2.2F);
        });
        Scheduler.later(level, 16, () -> {
            if (!isAlive() || songStart < 0) return;
            playThen(level, GeodraxAnims.ROULADE, () -> {
                if (songStart < 0) return;
                Vec3 dir = dirTo(target != null ? target.position() : first);
                rollDir = dir;
                rollUntil = tickCount + 34;
                dash(dir, 34, 0.8, 1.2 * damageMultiplier());
            });
        });
    }

    /** Fracas contre un pilier : le cristal eclate, la carapace se fend, il reste etourdi. */
    private void crash(ServerLevel level, DungeonWeakPoint w) {
        rollUntil = -1;
        dash(rollDir, 0, 0, 0);
        setDeltaMovement(0, getDeltaMovement().y, 0);
        crashes++;
        pylons.remove(w);
        w.shatter(level);
        Vec3 c = w.position().add(0, 1.2, 0);
        sound(DungeonBossRegistry.SND_GEO_HURT.get(), 2.6F);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.GEO_CRACKS, position(), 3.4F, 60, 0, 0);
        level.sendParticles(p(SHARD, AME), c.x, c.y, c.z, 40, 0.8, 0.8, 0.8, 0.3);
        level.sendParticles(p(DUST, ROCK), getX(), getY() + 0.4, getZ(), 30, 1.4, 0.4, 1.4, 0.08);
        if (pylons.isEmpty()) {
            endSong();                                                    // carapace brisee : il s'effondre, sonne
            warn(level, "La carapace vole en éclats : Géodrax est sonné !");
            playAnim(GeodraxAnims.DEGATS);
            immobile(70);
            expose(140);
            Vec3 h = heart(1.0F);
            level.sendParticles(p(SHARD, AME), h.x, h.y + 1.5, h.z, 50, 1.2, 1.0, 1.2, 0.3);
            return;
        }
        warn(level, "La carapace se fend ! (" + crashes + "/" + (crashes + pylons.size()) + ")");
        playAnim(GeodraxAnims.DEGATS);
        immobile(46);
    }

    /** Pendant le chant : ondes de resonance, liens lumineux vers les cristaux, fin du temps imparti. */
    @Override
    protected void bossTick(ServerLevel level) {
        if (songStart < 0) return;
        int t = tickCount - songStart;
        pylons.removeIf(w -> w.isRemoved() || w.broken());
        if (t % 3 == 0) {
            Vec3 c = crest(1.0F, 1);
            for (DungeonWeakPoint w : pylons) {
                Vec3 top = w.position().add(0, 1.9, 0);
                double k = random.nextDouble();
                Vec3 q = c.lerp(top, k).add(0, Math.sin(k * Math.PI) * 1.2, 0);
                level.sendParticles(p(GLINT, AME), q.x, q.y, q.z, 1, 0.05, 0.05, 0.05, 0.0);
            }
        }
        if (rollUntil >= 0) {                                             // en pleine charge : un pilier sur la route ?
            for (DungeonWeakPoint w : List.copyOf(pylons)) {
                double dx = w.getX() - getX(), dz = w.getZ() - getZ();
                if (dx * dx + dz * dz < 2.6 * 2.6) {
                    crash(level, w);
                    break;
                }
            }
            if (songStart >= 0 && tickCount >= rollUntil) {                // rate : il s'arrete et se secoue
                rollUntil = -1;
                sound(DungeonBossRegistry.SND_GEO_BOUNCE.get(), 2.0F);
                hitCircle(position(), 3.6, 0.8 * damageMultiplier(), e -> knock(e, 1.0, 0.5));
                level.sendParticles(p(DUST, ROCK), getX(), getY() + 0.2, getZ(), 30, 1.8, 0.1, 1.8, 0.08);
            }
        } else if (t > 40 && !busy() && tickCount >= nextRoll) {
            chantRoll(level);
        }
        if (songStart >= 0 && t > 30 && t % 90 == 45 && rollUntil < 0 && !busy()) {
            sound(DungeonBossRegistry.SND_GEO_SONG.get(), 1.6F);
            hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.GEO_WAVE, position(), 16.0F, 40, 28, 0.9).effects(0.5, 0);
        }
        if (songStart >= 0 && t >= SONG_TICKS) resonance(level);
    }

    /** Temps ecoule : la geode entre en resonance, grande onde dans toute l'arene (on la saute), les cristaux eclatent. */
    private void resonance(ServerLevel level) {
        warn(level, "La géode entre en résonance !");
        sound(DungeonBossRegistry.SND_GEO_ROAR.get(), 3.0F);
        playAnim(GeodraxAnims.RUGISSEMENT);
        hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.GEO_WAVE, position(), 24.0F, 50, 34, 2.2).effects(0.8, 40);
        for (DungeonWeakPoint w : List.copyOf(pylons)) w.shatter(level);
        endSong();
    }

    private void endSong() {
        songStart = -1;
        rollUntil = -1;
        pylons.clear();
        setBarShield(false);
    }

    @Override
    public void weakPointHit(ServerLevel level, DungeonWeakPoint wp, ServerPlayer by) {
        Vec3 c = wp.position().add(0, 1.4, 0);
        level.sendParticles(p(SHARD, AME), c.x, c.y, c.z, 6, 0.3, 0.5, 0.3, 0.15);
        level.sendParticles(p(SPARK, PALE), c.x, c.y, c.z, 4, 0.3, 0.6, 0.3, 0.02);
        level.playSound(null, c.x, c.y, c.z, SoundEvents.AMETHYST_BLOCK_HIT, SoundSource.HOSTILE, 1.4F, 0.8F + wp.damageFraction() * 0.6F);
    }

    @Override
    public void weakPointBroken(ServerLevel level, DungeonWeakPoint wp, @Nullable ServerPlayer by) {
        Vec3 c = wp.position().add(0, 1.2, 0);
        soundAt(c, DungeonBossRegistry.SND_GEO_PYLON_BREAK.get(), 2.2F, 1.0F);
        level.sendParticles(p(SHARD, AME), c.x, c.y, c.z, 30, 0.5, 0.8, 0.5, 0.25);
        level.sendParticles(p(GLINT, PALE), c.x, c.y, c.z, 16, 0.4, 0.8, 0.4, 0.06);
    }

    @Override
    public void hazardEvent(ServerLevel level, DungeonHazardEntity h, int event, int step) {
        if (event != DungeonHazardEntity.EV_STRIKE) return;
        Vec3 c = h.position();
        switch (h.style()) {
            case DungeonHazardEntity.GEO_STALACTITE -> {
                soundAt(c, DungeonBossRegistry.SND_GEO_STALACTITE.get(), 1.8F, 0.9F + random.nextFloat() * 0.2F);
                level.sendParticles(p(SHARD, ROCK), c.x, c.y + 0.4, c.z, 16, 0.6, 0.2, 0.6, 0.2);
                level.sendParticles(p(SHARD, AME), c.x, c.y + 0.4, c.z, 8, 0.5, 0.2, 0.5, 0.2);
                level.sendParticles(p(DUST, ROCK), c.x, c.y + 0.2, c.z, 22, 1.0, 0.1, 1.0, 0.06);
            }
            case DungeonHazardEntity.GEO_SPIKES -> {
                Vec3 q = h.linePoint(step);
                if (step % 3 == 0) soundAt(q, DungeonBossRegistry.SND_GEO_ERUPTION.get(), 1.0F, 1.1F + random.nextFloat() * 0.2F);
                level.sendParticles(p(SHARD, AME), q.x, q.y + 0.5, q.z, 4, 0.3, 0.3, 0.3, 0.14);
                level.sendParticles(p(DUST, ROCK), q.x, q.y + 0.1, q.z, 6, 0.5, 0.05, 0.5, 0.04);
            }
            default -> {
            }
        }
    }

    @Override
    public void shotHit(ServerLevel level, DungeonShotEntity shot, Vec3 at, @Nullable Entity direct) {
        soundAt(at, DungeonBossRegistry.SND_GEO_SHARD_HIT.get(), 0.9F, 0.9F + random.nextFloat() * 0.3F);
        level.sendParticles(p(SHARD, AME), at.x, at.y + 0.1, at.z, 7, 0.15, 0.15, 0.15, 0.14);
        level.sendParticles(p(SPARK, PALE), at.x, at.y + 0.1, at.z, 2, 0.1, 0.1, 0.1, 0.0);
    }

    @Override
    protected void onPhaseChange(ServerLevel level, int phase) {
        super.onPhaseChange(level, phase);
        if (phase >= 3 && songStart < 0) Scheduler.later(level, 20, () -> {
            if (isAlive() && songStart < 0) forceMove(level, "chant");
        });
    }

    // ------------------------------------------------------------------------------------------ reactions, sons

    /** Pendant le chant, la barriere de resonance absorbe tout (tinte et etincelle). */
    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        if (songStart >= 0 && !source.is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY)) {
            Vec3 at = source.getSourcePosition() != null ? source.getSourcePosition() : position().add(0, 2, 0);
            Vec3 c = position().add(0, 1.8, 0).lerp(at, 0.35);
            level.sendParticles(p(SPARK, PALE), c.x, c.y, c.z, 6, 0.3, 0.3, 0.3, 0.04);
            if (tickCount % 4 == 0) level.playSound(null, c.x, c.y, c.z, SoundEvents.AMETHYST_BLOCK_RESONATE, SoundSource.HOSTILE, 1.2F, 1.4F);
            return false;
        }
        return super.hurtServer(level, source, amount);
    }

    @Override
    public void die(DamageSource source) {
        if (level() instanceof ServerLevel sl) for (DungeonWeakPoint w : List.copyOf(pylons)) w.shatter(sl);
        endSong();
        super.die(source);
    }

    @Override
    public void tick() {
        super.tick();
        if (this.level().isClientSide()) DungeonBossFx.geodraxTick(this);
    }

    /** Barriere levee (rendu : enveloppe de resonance). */
    public boolean singing() {
        return barShielded();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(DungeonBossRegistry.SND_GEO_STEP.get(), 1.0F, 0.85F + random.nextFloat() * 0.2F);
    }

    @Override
    protected @Nullable SoundEvent getAmbientSound() {
        return DungeonBossRegistry.SND_GEO_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 160;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return DungeonBossRegistry.SND_GEO_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return DungeonBossRegistry.SND_GEO_DEATH.get();
    }
}
