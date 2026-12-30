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
import net.minecraft.world.entity.Entity;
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
import java.util.UUID;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.DUST;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.GLINT;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.SHARD;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.SPARK;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Fornax, le Colosse des Profondeurs : boss de la Forge des Profondeurs. Le grand automate de forge du dernier roi nain, une
 * chaudiere de fonte sur deux jambes : foyer en poitrail, cheminee et soufflets dans le dos, heaume a visiere de braise, un
 * marteau de forge enorme a droite, des tenailles et un lingot chauffe a blanc a gauche. Quatre phases (socle
 * {@link DungeonBoss}).
 * <ul>
 *   <li>Marteau (au contact) : abat le marteau devant lui ; choc et failles de lave (des failles qui courent des la phase 2).</li>
 *   <li>Tenailles (au contact) : grand balayage en arc, repousse sur le cote.</li>
 *   <li>Coulee : ouvre son foyer, une coulee de metal en fusion avance vers sa cible et laisse des flaques brulantes (trois
 *       coulees en eventail des la phase 3).</li>
 *   <li>Etincelles : frappe le lingot, gerbe de rivets chauffes a blanc (deux gerbes des la phase 2).</li>
 *   <li>Soufflet : les soufflets ecrasent, onde de chaleur a sauter (deux ondes des la phase 3).</li>
 *   <li>Enclumes (phase 2) : brandit le marteau ; des enclumes tombent sur chaque joueur et autour.</li>
 *   <li>Fournaise (phase 3) : s'agenouille et frappe trois fois le sol ; a chaque coup, onde et failles de lave en etoile.</li>
 *   <li>Forge (phases 3 et 4) : chauffe a blanc, invulnerable (barre « PROTEGE »), il se plante au centre de la forge. A
 *       intervalles, il ouvre grand la porte de son foyer : c'est le seul moment ou les coups portent (ils etouffent le feu) ;
 *       porte fermee, la fonte brule qui la frappe. Quand la porte claque, une onde de chaleur part de lui (a sauter). Foyer
 *       etouffe a temps : il s'effondre (degats doubles) ; sinon la forge deborde en une coulee de chaleur.</li>
 * </ul>
 */
public class FornaxEntity extends DungeonBoss {
    public static final float RENDER_SCALE = 0.5F;
    /** Couleurs : braise, metal chauffe a blanc, fonte, cuivre, suie, rune. */
    public static final int EMBER = 0xFF7A1C, HOT = 0xFFD070, IRON = 0x47403A, COPPER = 0xD6823E, SOOT = 0x2A2522, RUNE = 0xFFAE3C;
    private static final AnimSet ANIMS = new AnimSet(FornaxAnims.LENGTH_TICKS, FornaxAnims.STRIKE_TICKS, FornaxAnims.LOOPING,
            FornaxAnims.HOLD, FornaxAnims.MARTEAU, FornaxAnims.MORT, FornaxAnims.EVEIL);
    private static final Map<String, String> LABELS = Map.of("marteau", "Marteau de forge", "tenailles", "Tenailles", "coulee", "Coulée",
            "etincelles", "Gerbe de rivets", "soufflet", "Soufflet", "enclumes", "Pluie d'enclumes", "fournaise", "Fournaise", "forge", "La forge s'éveille");
    /** Duree de la forge ; cycle d'ouverture du foyer et temps ou la porte reste ouverte (ticks). */
    public static final int FORGE_TICKS = 20 * 32, CYCLE_TICKS = 100, OPEN_TICKS = 30;
    private final Map<java.util.UUID, Integer> lastHit = new java.util.HashMap<>();
    private int doused, douseNeeded, openAt = -1;
    private final List<DungeonWeakPoint> anvils = new ArrayList<>();
    private int forgeStart = -1;

    public FornaxEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "fornax");
    }

    @Override
    protected AnimSet animSet() {
        return ANIMS;
    }

    @Override
    protected int hurtAnim() {
        return FornaxAnims.DEGATS;
    }

    @Override
    public @Nullable String moveLabel(String id) {
        return LABELS.get(id);
    }

    // ------------------------------------------------------------------------------------------ points du corps (monde)

    /** Foyer du poitrail. */
    public Vec3 furnace(float partial) {
        return local(partial, 0.62, 0, 2.35);
    }

    /** Sommet de la cheminee. */
    public Vec3 chimney(float partial) {
        return local(partial, -0.72, 0, 4.3);
    }

    /** Visiere du heaume. */
    public Vec3 visor(float partial) {
        return local(partial, 0.62, 0, 3.45);
    }

    /** Lingot chauffe a blanc (dans les tenailles, main gauche). */
    public Vec3 ingot(float partial) {
        return local(partial, 1.7, -1.2, 1.3);
    }

    /** Becs des soufflets (cote : +1 droite, -1 gauche). */
    public Vec3 bellows(float partial, int side) {
        return local(partial, -0.62, 0.5 * side, 1.8);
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

    private static void embers(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(p(SPARK, HOT), at.x, at.y, at.z, n, spread, spread, spread, 0.08);
        level.sendParticles(p(GLINT, EMBER), at.x, at.y, at.z, n, spread, spread, spread, 0.03);
    }

    private static void soot(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(p(DUST, SOOT), at.x, at.y, at.z, n, spread, spread * 0.6, spread, 0.02);
        level.sendParticles(ParticleTypes.LARGE_SMOKE, at.x, at.y, at.z, Math.max(1, n / 3), spread, spread * 0.5, spread, 0.01);
    }

    private static void debris(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(p(SHARD, 0x5C534B), at.x, at.y + 0.3, at.z, n, spread, 0.2, spread, 0.22);
        level.sendParticles(p(DUST, 0x35302C), at.x, at.y + 0.2, at.z, n, spread, 0.1, spread, 0.05);
    }

    // ------------------------------------------------------------------------------------------ entree en scene

    /** Agenouille, eteint : la porte du foyer s'ouvre, les braises s'embrasent, la cheminee crache, il se releve et abat son
     *  marteau sur les dalles. */
    @Override
    protected void onSpawnAnim(ServerLevel level) {
        int strike = FornaxAnims.STRIKE_TICKS[FornaxAnims.EVEIL];
        sound(DungeonBossRegistry.SND_FOR_WAKE.get(), 2.6F);
        for (int k = 0; k < 8; k++) {
            int kk = k;
            Scheduler.later(level, 4 + k * 4, () -> {
                if (!isAlive()) return;
                embers(level, furnace(1.0F), 3 + kk, 0.3);
                if (kk % 2 == 0) soot(level, chimney(1.0F), 6, 0.3);
            });
        }
        Scheduler.later(level, strike - 6, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_FOR_ROAR.get(), 2.8F);
        });
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            Vec3 at = front(2.6);
            sound(DungeonBossRegistry.SND_FOR_HAMMER.get(), 2.8F);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.FOR_FAILLE, at, 4.0F, 70, 0, 0);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.FOR_CHALEUR, position(), 12.0F, 30, 24, 0);
            embers(level, at.add(0, 0.3, 0), 30, 1.0);
            debris(level, at, 20, 1.2);
        });
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void defineMoves(List<Move> out) {
        move(out, "marteau", FornaxAnims.MARTEAU, 70, 1, 0, 6.5, this::marteau);
        move(out, "tenailles", FornaxAnims.TENAILLES, 90, 1, 0, 6, this::tenailles);
        move(out, "coulee", FornaxAnims.COULEE, 160, 1, 2, 18, this::coulee);
        move(out, "etincelles", FornaxAnims.ETINCELLES, 140, 1, 3, 22, this::etincelles);
        move(out, "soufflet", FornaxAnims.SOUFFLET, 180, 1, 0, 14, this::soufflet);
        move(out, "enclumes", FornaxAnims.ENCLUMES, 220, 2, 0, 30, this::enclumes);
        move(out, "fournaise", FornaxAnims.FOURNAISE, 400, 3, 0, 30, this::fournaise);
        move(out, "forge", FornaxAnims.FORGE, 900, 3, 0, 40, this::forge);
    }

    private void marteau(ServerLevel level) {
        int strike = FornaxAnims.STRIKE_TICKS[FornaxAnims.MARTEAU];
        Vec3 at = front(3.8);
        telegraph(level, ground(level, at), 3.0, EMBER, strike);
        Scheduler.later(level, strike - 2, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_FOR_HAMMER.get(), 2.6F);
        });
        playThen(level, FornaxAnims.MARTEAU, () -> {
            Vec3 c = front(3.8);
            hitCircle(c, 3.0, 1.45 * damageMultiplier(), e -> knock(e, 0.6, 0.5));
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.FOR_FAILLE, c, 3.4F, 60, 0, 0);
            embers(level, c.add(0, 0.3, 0), 18, 0.8);
            debris(level, c, 14, 1.0);
            if (combatPhase() >= 2) {                                     // les failles courent devant lui
                Vec3 f = facing();
                for (int i = -1; i <= 1; i++) {
                    hazard(level, DungeonHazardEntity.LINE, DungeonHazardEntity.FOR_FOURNAISE, c, 9.0F, 22, 4, 0.8).facing(yawOf(rotY(f, i * 28)))
                            .effects(0.35, 0);
                }
            }
        });
    }

    private void tenailles(ServerLevel level) {
        int strike = FornaxAnims.STRIKE_TICKS[FornaxAnims.TENAILLES];
        telegraphCone(level, 6.5, 100, strike, p(GLINT, EMBER));
        Scheduler.later(level, strike - 3, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_FOR_TONGS.get(), 2.4F);
        });
        playThen(level, FornaxAnims.TENAILLES, () -> {
            Vec3 f = facing();
            Vec3 side = rotY(f, 90);
            hitCone(f, 6.5, 100, 1.25 * damageMultiplier(), e -> {
                e.push(side.x * 0.9, 0.35, side.z * 0.9);
                e.needsSync = true;
            });
            for (int i = -4; i <= 4; i++) {                               // l'arc des tenailles : braises du lingot
                Vec3 q = position().add(rotY(f, i * 22).scale(5.0)).add(0, 1.2, 0);
                level.sendParticles(p(SPARK, HOT), q.x, q.y, q.z, 2, 0.2, 0.2, 0.2, 0.05);
            }
        });
    }

    private void coulee(ServerLevel level) {
        int strike = FornaxAnims.STRIKE_TICKS[FornaxAnims.COULEE];
        Scheduler.later(level, strike - 4, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_FOR_POUR.get(), 2.6F);
        });
        immobile(FornaxAnims.LENGTH_TICKS[FornaxAnims.COULEE] + 6);
        Vec3 f = dirTo(aim());
        playThen(level, FornaxAnims.COULEE, () -> {
            int n = combatPhase() >= 3 ? 3 : 1;
            Vec3 from = front(1.4);
            for (int i = 0; i < n; i++) {
                double off = n == 1 ? 0 : (i - 1) * 25;
                hazard(level, DungeonHazardEntity.LINE, DungeonHazardEntity.FOR_COULEE, from, 17.0F, 30, 0, 1.0).facing(yawOf(rotY(f, off)))
                        .effects(0.3, 0);
            }
            embers(level, furnace(1.0F), 24, 0.4);
            level.sendParticles(ParticleTypes.LAVA, from.x, from.y + 0.5, from.z, 10, 0.4, 0.2, 0.4, 0.0);
        });
    }

    private void etincelles(ServerLevel level) {
        int strike = FornaxAnims.STRIKE_TICKS[FornaxAnims.ETINCELLES];
        Scheduler.later(level, strike - 2, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_FOR_SPARKS.get(), 2.4F);
        });
        playThen(level, FornaxAnims.ETINCELLES, () -> {
            volley(level, 7 + combatPhase());
            if (combatPhase() >= 2) Scheduler.later(level, 10, () -> {
                if (!isAlive()) return;
                sound(DungeonBossRegistry.SND_FOR_SPARKS.get(), 2.0F);
                volley(level, 6 + combatPhase());
            });
        });
    }

    /** Eventail de rivets chauffes a blanc tires du lingot vers la cible. */
    private void volley(ServerLevel level, int n) {
        Vec3 from = ingot(1.0F);
        Vec3 to = aim().add(0, 0.9, 0).subtract(from);
        double yaw = Math.atan2(to.z, to.x), flat = Math.hypot(to.x, to.z), pitch = Math.atan2(to.y, flat);
        double spread = Math.toRadians(80);
        for (int i = 0; i < n; i++) {
            double a = yaw + (n == 1 ? 0 : -spread / 2 + spread * i / (n - 1)) + (random.nextDouble() - 0.5) * 0.08;
            double sp = 0.85, up = Math.sin(pitch) * sp + 0.18 + random.nextDouble() * 0.06;
            Vec3 v = new Vec3(Math.cos(a) * Math.cos(pitch) * sp, up, Math.sin(a) * Math.cos(pitch) * sp);
            DungeonShotEntity.fire(level, this, DungeonShotEntity.RIVET, from, v, 0.5 * damageMultiplier(), 0.03F, 50);
        }
        embers(level, from, 16, 0.3);
    }

    private void soufflet(ServerLevel level) {
        int strike = FornaxAnims.STRIKE_TICKS[FornaxAnims.SOUFFLET];
        immobile(FornaxAnims.LENGTH_TICKS[FornaxAnims.SOUFFLET] + 10);
        Scheduler.later(level, strike - 4, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_FOR_BELLOWS.get(), 2.6F);
        });
        int waves = combatPhase() >= 3 ? 2 : 1;
        for (int k = 0; k < waves; k++) {
            Scheduler.later(level, strike + k * 14, () -> {
                if (!isAlive()) return;
                hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.FOR_CHALEUR, ground(level, position()), 16.0F, 40, 30, 1.0).effects(0.5, 0);
                for (int s = -1; s <= 1; s += 2) soot(level, bellows(1.0F, s), 10, 0.3);
                soot(level, chimney(1.0F), 14, 0.4);
            });
        }
        playAnim(FornaxAnims.SOUFFLET);
    }

    private void enclumes(ServerLevel level) {
        int strike = FornaxAnims.STRIKE_TICKS[FornaxAnims.ENCLUMES];
        Scheduler.later(level, strike - 4, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_FOR_ROAR.get(), 2.4F);
        });
        playThen(level, FornaxAnims.ENCLUMES, () -> embers(level, local(1.0F, 0.2, 0.9, 5.0), 20, 0.5));
        List<Vec3> spots = new ArrayList<>();
        for (ServerPlayer pl : foes(level, 32)) spots.add(pl.position());
        if (spots.isEmpty()) spots.add(aim());
        for (int i = 0; i < 3 + combatPhase(); i++) spots.add(randomSpot(3));
        for (int i = 0; i < spots.size(); i++) {
            int d = strike + 12 + 4 * i;
            hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.FOR_ENCLUME, ground(level, spots.get(i)), 2.2F, d + 30, d, 1.3).effects(0.4, 0);
        }
    }

    private void fournaise(ServerLevel level) {
        int strike = FornaxAnims.STRIKE_TICKS[FornaxAnims.FOURNAISE];
        immobile(FornaxAnims.LENGTH_TICKS[FornaxAnims.FOURNAISE] + 10);
        warn(level, "Fournaise ! Évitez les failles de lave !");
        Scheduler.later(level, 4, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_FOR_ROAR.get(), 2.6F);
        });
        float a0 = random.nextFloat() * 45.0F;
        for (int k = 0; k < 3; k++) {
            int kk = k;
            Scheduler.later(level, strike + k * 8, () -> {
                if (!isAlive()) return;
                Vec3 c = ground(level, position());
                sound(DungeonBossRegistry.SND_FOR_FURNACE.get(), 2.8F);
                hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.FOR_CHALEUR, c, 9.0F, 26, 16, 0.9).effects(0.4, 0);
                for (int i = 0; i < 8; i++) {
                    float yaw = a0 + i * 45.0F + kk * 15.0F;
                    hazard(level, DungeonHazardEntity.LINE, DungeonHazardEntity.FOR_FOURNAISE, c, 18.0F, 40, 6, 1.1).facing(yaw).effects(0.5, 0);
                }
                debris(level, front(1.5), 16, 1.2);
                embers(level, furnace(1.0F), 20, 0.4);
            });
        }
        playAnim(FornaxAnims.FOURNAISE);
    }

    private void forge(ServerLevel level) {
        if (forgeStart >= 0) return;
        immobile(FornaxAnims.LENGTH_TICKS[FornaxAnims.FORGE]);
        Scheduler.later(level, 4, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_FOR_ROAR.get(), 2.6F);
        });
        Scheduler.later(level, FornaxAnims.STRIKE_TICKS[FornaxAnims.FORGE] - 6, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_FOR_FORGE.get(), 3.0F);
        });
        playThen(level, FornaxAnims.FORGE, () -> startForge(level));
    }

    private void startForge(ServerLevel level) {
        forgeStart = tickCount;
        doused = 0;
        openAt = -1;
        douseNeeded = 6 + 3 * Math.max(0, foes(level, 40).size() - 1);
        lastHit.clear();
        setBarShield(true);
        immobile(FORGE_TICKS);
        warn(level, "La forge s'embrase ! Frappez le foyer de Fornax quand sa porte s'ouvre !");
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.FOR_FAILLE, position(), 5.0F, FORGE_TICKS, 0, 0);
    }

    public boolean furnaceOpen() {
        return openAt >= 0 && tickCount - openAt < OPEN_TICKS;
    }

    /** Pendant la forge : le foyer s'ouvre a intervalles (la seule fenetre), onde de chaleur quand il claque, rivets. */
    @Override
    protected void bossTick(ServerLevel level) {
        if (forgeStart < 0) return;
        int t = tickCount - forgeStart;
        int ph = (t - 40) % CYCLE_TICKS;
        if (t >= 40 && ph == 0) {                                         // la porte s'ouvre : fenetre de tir
            openAt = tickCount;
            playAnim(FornaxAnims.FOYER);
            sound(DungeonBossRegistry.SND_FOR_BELLOWS.get(), 2.4F);
            soundAt(furnace(1.0F), SoundEvents.IRON_DOOR_OPEN, 2.0F, 0.5F);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.FOR_FOYER, ground(level, front(2.2)), 2.4F, OPEN_TICKS, 0, 0);
        }
        if (furnaceOpen() && t % 2 == 0) embers(level, furnace(1.0F), 4, 0.25);
        if (openAt >= 0 && tickCount - openAt == OPEN_TICKS) {             // la porte claque : onde de chaleur
            soundAt(furnace(1.0F), SoundEvents.IRON_DOOR_CLOSE, 2.2F, 0.5F);
            sound(DungeonBossRegistry.SND_FOR_RUNE_STRIKE.get(), 2.2F);
            hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.FOR_FRAPPE, ground(level, position()), 7.0F, 26, 14, 0.8).effects(0.4, 0);
            soot(level, chimney(1.0F), 16, 0.4);
        }
        if (t % 20 == 0) heal((float) (getMaxHealth() * 0.004));
        if (t > 60 && t % 140 == 70 && !furnaceOpen()) {                  // les soufflets crachent une gerbe de rivets
            sound(DungeonBossRegistry.SND_FOR_SPARKS.get(), 1.8F);
            volley(level, 5 + combatPhase());
        }
        if (t >= FORGE_TICKS) finale(level);
    }

    /** Un coup sur le foyer ouvert l'etouffe (vapeur, braises) ; porte fermee, la fonte brule l'imprudent. */
    private void forgeHit(ServerLevel level, @Nullable Entity by) {
        UUID id = by != null ? by.getUUID() : new UUID(0, 0);
        if (tickCount - lastHit.getOrDefault(id, -100) < 6) return;
        lastHit.put(id, tickCount);
        Vec3 f = furnace(1.0F);
        if (!furnaceOpen()) {
            level.sendParticles(p(SPARK, HOT), f.x, f.y, f.z, 8, 0.3, 0.3, 0.3, 0.06);
            level.playSound(null, f.x, f.y, f.z, SoundEvents.FIRE_EXTINGUISH, SoundSource.HOSTILE, 0.8F, 1.6F);
            if (by instanceof LivingEntity le && !(le instanceof DungeonBoss)) {
                le.igniteForSeconds(3.0F);
                if (by instanceof ServerPlayer sp && tickCount % 3 == 0) sp.sendSystemMessage(net.minecraft.network.chat.Component.literal("§6La fonte est brûlante !"), true);
            }
            return;
        }
        doused++;
        level.playSound(null, f.x, f.y, f.z, SoundEvents.FIRE_EXTINGUISH, SoundSource.HOSTILE, 1.6F, 0.6F + 0.6F * doused / douseNeeded);
        level.sendParticles(ParticleTypes.CLOUD, f.x, f.y, f.z, 10, 0.3, 0.3, 0.3, 0.06);
        embers(level, f, 10, 0.3);
        if (doused < douseNeeded) {
            if (doused % 2 == 0) warn(level, "Le foyer s'étouffe ! (" + doused + "/" + douseNeeded + ")");
            return;
        }
        endForge();                                                       // foyer etouffe : il s'effondre
        warn(level, "Le foyer s'éteint : Fornax s'effondre !");
        sound(DungeonBossRegistry.SND_FOR_GRIND.get(), 2.6F);
        playAnim(FornaxAnims.DEGATS);
        immobile(60);
        expose(120);
        soot(level, chimney(1.0F), 30, 0.6);
        debris(level, position(), 20, 1.2);
    }

    /** Vitrine : le figurant se tient devant le foyer quand il s'ouvre, recule quand il se ferme. */
    @Override
    public @Nullable Vec3 actorSpot() {
        if (forgeStart < 0) return null;
        Vec3 f = facing(), side = new Vec3(-f.z, 0, f.x).scale(1.8);       // de biais : la camera voit la porte du foyer
        return (openAt >= 0 && tickCount - openAt < OPEN_TICKS + 4 ? front(2.4) : front(6.5)).add(side);
    }

    /** Vitrine : frapper maintenant ? (foyer ouvert) */
    @Override
    public boolean showcaseStrike() {
        return furnaceOpen() && tickCount - openAt > 6;
    }

    /** Temps ecoule : la forge deborde en une onde de chaleur qui balaie la salle (a sauter) et il reprend des forces. */
    private void finale(ServerLevel level) {
        warn(level, "La forge déborde !");
        sound(DungeonBossRegistry.SND_FOR_FURNACE.get(), 3.0F);
        sound(DungeonBossRegistry.SND_FOR_ROAR.get(), 3.0F);
        playAnim(FornaxAnims.SOUFFLET);
        hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.FOR_CHALEUR, position(), 24.0F, 50, 34, 2.2).effects(0.8, 40);
        heal(getMaxHealth() * 0.08F);
        endForge();
    }

    private void endForge() {
        forgeStart = -1;
        openAt = -1;
        anvils.clear();
        setBarShield(false);
        release();
    }

    @Override
    public void weakPointHit(ServerLevel level, DungeonWeakPoint wp, ServerPlayer by) {
        Vec3 c = wp.position().add(0, 1.0, 0);
        level.sendParticles(p(SPARK, HOT), c.x, c.y, c.z, 8, 0.4, 0.3, 0.4, 0.1);
        level.playSound(null, c.x, c.y, c.z, SoundEvents.ANVIL_LAND, SoundSource.HOSTILE, 0.5F, 1.2F + wp.damageFraction() * 0.5F);
    }

    @Override
    public void weakPointBroken(ServerLevel level, DungeonWeakPoint wp, @Nullable ServerPlayer by) {
        Vec3 c = wp.position().add(0, 1.0, 0);
        soundAt(c, DungeonBossRegistry.SND_FOR_ANVIL_BREAK.get(), 2.2F, 1.0F);
        level.sendParticles(p(SHARD, 0x5C534B), c.x, c.y, c.z, 20, 0.5, 0.6, 0.5, 0.25);
        embers(level, c.add(0, 0.4, 0), 24, 0.6);
    }

    @Override
    public void shotHit(ServerLevel level, DungeonShotEntity shot, Vec3 at, @Nullable Entity direct) {
        if (random.nextInt(2) == 0) soundAt(at, DungeonBossRegistry.SND_FOR_RIVET.get(), 0.9F, 0.9F + random.nextFloat() * 0.3F);
        level.sendParticles(p(SPARK, HOT), at.x, at.y + 0.1, at.z, 6, 0.15, 0.15, 0.15, 0.12);
    }

    @Override
    public void hazardEvent(ServerLevel level, DungeonHazardEntity h, int event, int step) {
        Vec3 c = h.position();
        if (event == DungeonHazardEntity.EV_STRIKE && h.style() == DungeonHazardEntity.FOR_ENCLUME) {
            soundAt(c, DungeonBossRegistry.SND_FOR_ANVIL.get(), 1.9F, 0.85F + random.nextFloat() * 0.3F);
            debris(level, c, 10, 0.9);
            embers(level, c.add(0, 0.4, 0), 6, 0.6);
        } else if (event == DungeonHazardEntity.EV_STRIKE && h.style() == DungeonHazardEntity.FOR_COULEE) {
            if (step % 3 == 1) {                                          // la coulee laisse des flaques de metal brulant
                Vec3 q = h.linePoint(step);
                hazard(level, DungeonHazardEntity.POOL, DungeonHazardEntity.FOR_FLAQUE, q, 1.7F, 110, 4, 0.22).effects(0, 0);
            }
            if (step % 4 == 0) {
                Vec3 q = h.linePoint(step);
                level.sendParticles(ParticleTypes.LAVA, q.x, q.y + 0.3, q.z, 2, 0.3, 0.1, 0.3, 0.0);
            }
        } else if (event == DungeonHazardEntity.EV_STRIKE && h.style() == DungeonHazardEntity.FOR_FOURNAISE) {
            if (step % 3 == 0) {
                Vec3 q = h.linePoint(step);
                level.sendParticles(p(SPARK, HOT), q.x, q.y + 0.2, q.z, 3, 0.3, 0.3, 0.3, 0.1);
            }
        } else if (event == DungeonHazardEntity.EV_PULSE && h.style() == DungeonHazardEntity.FOR_FLAQUE) {
            if (random.nextInt(2) == 0) level.sendParticles(ParticleTypes.LAVA, c.x, c.y + 0.2, c.z, 1, h.radius() * 0.4, 0.05, h.radius() * 0.4, 0.0);
        }
    }

    @Override
    protected void onPhaseChange(ServerLevel level, int phase) {
        super.onPhaseChange(level, phase);
        if (phase >= 3 && forgeStart < 0) Scheduler.later(level, 20, () -> {
            if (isAlive() && forgeStart < 0) forceMove(level, "forge");
        });
    }

    // ------------------------------------------------------------------------------------------ reactions, sons

    /** Pendant la forge, le colosse est chauffe a blanc : les coups glissent sur la fonte. */
    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        if (forgeStart >= 0 && !source.is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY)) {
            forgeHit(level, source.getEntity());
            return false;
        }
        return super.hurtServer(level, source, amount);
    }

    @Override
    public void die(DamageSource source) {
        if (level() instanceof ServerLevel sl) {
            for (DungeonWeakPoint w : List.copyOf(anvils)) w.shatter(sl);
            soot(sl, chimney(1.0F), 40, 0.8);
            embers(sl, furnace(1.0F), 40, 0.6);
            debris(sl, position(), 30, 1.4);
        }
        endForge();
        super.die(source);
    }

    @Override
    public void tick() {
        super.tick();
        if (this.level().isClientSide()) DungeonBossFx.fornaxTick(this);
    }

    public boolean forging() {
        return barShielded();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(DungeonBossRegistry.SND_FOR_STEP.get(), 0.9F, 0.9F + random.nextFloat() * 0.2F);
    }

    @Override
    protected @Nullable SoundEvent getAmbientSound() {
        return DungeonBossRegistry.SND_FOR_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 160;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return DungeonBossRegistry.SND_FOR_GRIND.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return DungeonBossRegistry.SND_FOR_DEATH.get();
    }
}
