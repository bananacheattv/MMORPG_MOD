package com.mmorpg.entity.donjon;

import com.mmorpg.server.Scheduler;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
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
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.UUID;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.DUST;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.GLINT;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.SHARD;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Thalassar, le Leviathan Englouti : boss du Temple Englouti. Le dieu du temple est un leviathan des abysses qui jaillit du
 * dallage inonde : corps de serpent de mer en S, ecailles bleu nuit semees de points bioluminescents, diademe et pectoral d'or
 * du temple, nageoires pectorales a griffes, tete de murene geante et leurre lumineux de poisson des abysses. Quatre phases
 * (socle {@link DungeonBoss}).
 * <ul>
 *   <li>Morsure (au contact) : il se ramasse, gueule ouverte, puis se detend et mord devant lui.</li>
 *   <li>Trombe : il crache une trombe d'eau qui file en ligne droite (trois en eventail en phase 3).</li>
 *   <li>Tourbillons : des tourbillons s'ouvrent sous les joueurs ; ils blessent et aspirent vers leur centre.</li>
 *   <li>Queue (phase 2) : sa queue jaillit du sol sous chaque joueur, deux fois de suite.</li>
 *   <li>Corail (phase 2) : il rugit vers la voute ; une pluie de blocs de corail s'abat sur la salle.</li>
 *   <li>Raz (phase 3) : il se dresse et retombe de tout son poids : deux raz-de-maree a sauter.</li>
 *   <li>Abysses (phases 2 a 4) : il plonge a demi dans un gouffre d'eau noire, invulnerable, et crache lentement des bulles
 *       d'abysse vers les joueurs. Une bulle qu'on laisse arriver eclate sur le joueur (degats) et le leviathan s'en nourrit
 *       (il se soigne). Une bulle qu'on frappe repart vers lui et lui eclate a la gueule : quatre renvois brisent sa garde, il
 *       est expose. Au bout du temps, il remonte en soulevant un raz-de-maree sur toute la salle et reprend des forces.</li>
 * </ul>
 */
public class ThalassarEntity extends DungeonBoss {
    public static final float RENDER_SCALE = 0.7F;
    /** Couleurs : cyan bioluminescent, ecume, eau profonde, or du temple, corail. */
    public static final int CYAN = 0x52E2EE, FOAM = 0xDFFBFF, DEEP = 0x0E3042, GOLD = 0xE8C060, CORAL = 0xE0604A;
    private static final AnimSet ANIMS = new AnimSet(ThalassarAnims.LENGTH_TICKS, ThalassarAnims.STRIKE_TICKS, ThalassarAnims.LOOPING,
            ThalassarAnims.HOLD, ThalassarAnims.MORSURE, ThalassarAnims.MORT, ThalassarAnims.EVEIL);
    private static final Map<String, String> LABELS = Map.of("morsure", "Morsure", "trombe", "Trombe", "tourbillons", "Tourbillons",
            "queue", "Coup de queue", "corail", "Pluie de corail", "raz", "Raz-de-marée", "abysses", "Bulles d'abysse");
    public static final int ABYSS_TICKS = 20 * 45, ABYSS_NEEDED = 4;
    /** Vitesse d'une bulle vers sa cible, de retour vers lui (blocs par tick). */
    private static final double BUBBLE_SPEED = 0.15, BUBBLE_BACK = 0.5;
    private int abyssStart = -1, returned, spat, nextSpit, lastReturn = -100, lastBurst = -100;
    private Vec3 abyssCenter = Vec3.ZERO;
    private @Nullable DungeonHazardEntity vortex;
    private final List<Bubble> bubbles = new ArrayList<>();

    /** Une bulle d'abysse en vol : sa cible, et si elle a ete renvoyee. */
    private static final class Bubble {
        final DungeonWeakPoint wp;
        @Nullable UUID target;
        boolean back;
        /** Premiere bulle de la phase : en vitrine, on la laisse passer pour montrer l'eclat. */
        boolean first;
        final int born;

        Bubble(DungeonWeakPoint wp, @Nullable UUID target, int born) {
            this.wp = wp;
            this.target = target;
            this.born = born;
        }
    }

    public ThalassarEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "thalassar");
    }

    @Override
    protected AnimSet animSet() {
        return ANIMS;
    }

    @Override
    protected int hurtAnim() {
        return ThalassarAnims.DEGATS;
    }

    @Override
    public @Nullable String moveLabel(String id) {
        return LABELS.get(id);
    }

    // ------------------------------------------------------------------------------------------ points du corps (monde)

    /** Gueule. */
    public Vec3 mouth(float partial) {
        return local(partial, 2.65, 0, 4.2);
    }

    /** Perle du leurre (front). */
    public Vec3 lure(float partial) {
        return local(partial, 3.1, 0, 5.6);
    }

    /** Pectoral d'or (poitrail). */
    public Vec3 chest(float partial) {
        return local(partial, 0.85, 0, 3.2);
    }

    /** Pointe de la queue (derriere lui, a droite). */
    public Vec3 tail(float partial) {
        return local(partial, -2.2, 1.25, 2.8);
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

    static void water(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(p(DUST, 0x6FC8DA), at.x, at.y, at.z, n, spread, spread, spread, 0.1);
        level.sendParticles(p(GLINT, FOAM), at.x, at.y, at.z, Math.max(1, n / 2), spread, spread, spread, 0.04);
        level.sendParticles(ParticleTypes.SPLASH, at.x, at.y, at.z, n, spread, spread * 0.5, spread, 0.2);
    }

    static void glow(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(p(GLINT, CYAN), at.x, at.y, at.z, n, spread, spread, spread, 0.03);
    }

    // ------------------------------------------------------------------------------------------ entree en scene

    /** L'eau du bassin central se met a tourner ; le leviathan en jaillit en vrille, se deploie, ouvre la gueule et rugit :
     *  une gerbe d'eau retombe tout autour. */
    @Override
    protected void onSpawnAnim(ServerLevel level) {
        int strike = ThalassarAnims.STRIKE_TICKS[ThalassarAnims.EVEIL];
        sound(DungeonBossRegistry.SND_THA_WAKE.get(), 2.8F);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.THA_ABYSSE, ground(level, position()), 4.0F, strike + 20, 0, 0);
        for (int k = 0; k < 8; k++) {
            int kk = k;
            Scheduler.later(level, 10 + k * 5, () -> {
                if (isAlive()) water(level, position().add(0, 0.3 + kk * 0.35, 0), 6, 1.2);
            });
        }
        Scheduler.later(level, strike - 10, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_THA_SONG.get(), 2.6F);
        });
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            sound(DungeonBossRegistry.SND_THA_ROAR.get(), 3.0F);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.THA_ECLAT, ground(level, position()), 7.0F, 30, 0, 0);
            water(level, mouth(1.0F), 30, 1.4);
            glow(level, lure(1.0F), 14, 0.4);
        });
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void defineMoves(List<Move> out) {
        move(out, "morsure", ThalassarAnims.MORSURE, 70, 1, 0, 6.5, this::morsure);
        move(out, "trombe", ThalassarAnims.TROMBE, 140, 1, 0, 15, this::trombe);
        move(out, "tourbillons", ThalassarAnims.TOURBILLONS, 200, 1, 0, 26, this::tourbillons);
        move(out, "queue", ThalassarAnims.QUEUE, 220, 2, 0, 26, this::queue);
        move(out, "corail", ThalassarAnims.CORAIL, 260, 2, 0, 24, this::corail);
        move(out, "raz", ThalassarAnims.RAZ, 300, 3, 0, 20, this::raz);
        move(out, "abysses", ThalassarAnims.ABYSSES, 900, 2, 0, 40, this::abysses);
    }

    @Override
    protected double preferredDistance() {
        return 0;
    }

    /** Il se ramasse en arriere (l'eau s'assombrit devant lui), puis se detend et mord : gerbe d'eau, projection. */
    private void morsure(ServerLevel level) {
        int strike = ThalassarAnims.STRIKE_TICKS[ThalassarAnims.MORSURE];
        immobile(ThalassarAnims.LENGTH_TICKS[ThalassarAnims.MORSURE] + 4);
        hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.THA_MORSURE, front(3.4), 2.8F, strike + 22, strike, 1.4).effects(0.6, 20);
        Scheduler.later(level, strike - 2, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_THA_BITE.get(), 2.6F);
        });
        playAnim(ThalassarAnims.MORSURE);
    }

    /** Il gonfle les branchies et crache une trombe d'eau qui file au ras du sol (trois en eventail en phase 3). */
    private void trombe(ServerLevel level) {
        int strike = ThalassarAnims.STRIKE_TICKS[ThalassarAnims.TROMBE];
        immobile(ThalassarAnims.LENGTH_TICKS[ThalassarAnims.TROMBE] + 6);
        Scheduler.later(level, strike - 3, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_THA_SPOUT.get(), 2.8F);
        });
        playAnim(ThalassarAnims.TROMBE);
        float base = getYRot();
        int n = combatPhase() >= 3 ? 3 : 1;
        for (int k = 0; k < n; k++) {
            float yaw = base + (n == 1 ? 0 : (k - 1) * 32);
            Vec3 dir = rotY(new Vec3(0, 0, 1), yaw);
            hazard(level, DungeonHazardEntity.LINE, DungeonHazardEntity.THA_TROMBE, ground(level, position().add(dir.scale(1.0))), 15.0F, strike + 30, strike,
                    1.1).facing(yaw).effects(0.5, 30);
        }
    }

    /** Des tourbillons s'ouvrent sous les joueurs : ils blessent et aspirent vers leur centre. */
    private void tourbillons(ServerLevel level) {
        int strike = ThalassarAnims.STRIKE_TICKS[ThalassarAnims.TOURBILLONS];
        immobile(ThalassarAnims.LENGTH_TICKS[ThalassarAnims.TOURBILLONS] + 4);
        sound(DungeonBossRegistry.SND_THA_SWIRL.get(), 2.6F);
        playAnim(ThalassarAnims.TOURBILLONS);
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            List<LivingEntity> who = actors(level, 26);
            List<Vec3> at = new ArrayList<>();
            for (LivingEntity e : who) at.add(e.position());
            if (at.isEmpty()) for (int k = 0; k < 3; k++) at.add(position().add(rotY(new Vec3(0, 0, 1), getYRot() + (k - 1) * 50).scale(7)));
            for (Vec3 a : at) hazard(level, DungeonHazardEntity.POOL, DungeonHazardEntity.THA_TOURBILLON, ground(level, a), 2.8F, 150, 14, 0.4);
        });
    }

    /** Sa queue jaillit du sol sous chaque joueur, deux fois de suite (le sol bouillonne avant). */
    private void queue(ServerLevel level) {
        int strike = ThalassarAnims.STRIKE_TICKS[ThalassarAnims.QUEUE];
        immobile(ThalassarAnims.LENGTH_TICKS[ThalassarAnims.QUEUE] + 30);
        warn(level, "Le sol bouillonne : sa queue va jaillir !");
        playAnim(ThalassarAnims.QUEUE);
        for (int k = 0; k < 2; k++) {
            Scheduler.later(level, strike + k * 22, () -> {
                if (!isAlive()) return;
                List<LivingEntity> who = actors(level, 26);
                if (who.isEmpty()) {
                    hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.THA_QUEUE, ground(level, front(6)), 2.0F, 50, 24, 1.3).effects(1.0, 20);
                    return;
                }
                for (LivingEntity e : who) hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.THA_QUEUE, ground(level, e.position()), 2.0F, 50, 24, 1.3)
                        .effects(1.0, 20);
            });
        }
    }

    /** Il rugit vers la voute : des blocs de corail se detachent et s'abattent dans la salle (ombres au sol). */
    private void corail(ServerLevel level) {
        int strike = ThalassarAnims.STRIKE_TICKS[ThalassarAnims.CORAIL];
        immobile(ThalassarAnims.LENGTH_TICKS[ThalassarAnims.CORAIL] + 10);
        Scheduler.later(level, strike - 2, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_THA_ROAR.get(), 2.6F);
        });
        playAnim(ThalassarAnims.CORAIL);
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            List<LivingEntity> who = actors(level, 26);
            int n = combatPhase() >= 3 ? 12 : 9;
            for (int k = 0; k < n; k++) {
                Vec3 at;
                if (k < who.size() * 2 && !who.isEmpty()) at = who.get(k % who.size()).position().add((random.nextDouble() - 0.5) * 3, 0, (random.nextDouble() - 0.5) * 3);
                else at = position().add(rotY(new Vec3(0, 0, 1), random.nextFloat() * 360).scale(3 + random.nextDouble() * 10));
                int d = 22 + k * 3 + random.nextInt(6);
                hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.THA_CORAIL, ground(level, at), 1.7F, d + 24, d, 1.1).effects(0.4, 20);
            }
        });
    }

    /** Il se dresse de toute sa hauteur et retombe : deux raz-de-maree a sauter. */
    private void raz(ServerLevel level) {
        int strike = ThalassarAnims.STRIKE_TICKS[ThalassarAnims.RAZ];
        immobile(ThalassarAnims.LENGTH_TICKS[ThalassarAnims.RAZ] + 24);
        Scheduler.later(level, strike - 4, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_THA_WAVE.get(), 3.0F);
        });
        playAnim(ThalassarAnims.RAZ);
        for (int k = 0; k < 2; k++) {
            Scheduler.later(level, strike + k * 20, () -> {
                if (!isAlive()) return;
                hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.THA_RAZ, ground(level, position()), 18.0F, 46, 34, 1.3).effects(0.6, 30);
                water(level, front(2.5).add(0, 0.5, 0), 24, 1.4);
            });
        }
    }

    // ------------------------------------------------------------------------------------------ abysses (bulles a renvoyer)

    private void abysses(ServerLevel level) {
        if (abyssStart >= 0) return;
        immobile(ThalassarAnims.LENGTH_TICKS[ThalassarAnims.ABYSSES] * 2);
        sound(DungeonBossRegistry.SND_THA_DIVE.get(), 3.0F);
        warn(level, "Thalassar plonge dans les abysses ! Frappez ses bulles pour les lui renvoyer !");
        playAnim(ThalassarAnims.ABYSSES);
        Scheduler.later(level, 20, () -> {
            if (isAlive() && abyssStart < 0) startAbyss(level);
        });
    }

    private void startAbyss(ServerLevel level) {
        abyssStart = tickCount;
        abyssCenter = home();
        returned = 0;
        spat = 0;
        lastReturn = -100;
        nextSpit = tickCount + 30;
        setBarShield(true);
        immobile(ABYSS_TICKS + 40);
        setPos(abyssCenter.x, abyssCenter.y, abyssCenter.z);
        playAnim(ThalassarAnims.ABYSSES);
        if (vortex != null) vortex.discard();
        vortex = hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.THA_ABYSSE, ground(level, abyssCenter), 4.5F, ABYSS_TICKS + 30, 0, 0);
        water(level, abyssCenter.add(0, 0.5, 0), 30, 2.0);
    }

    private @Nullable LivingEntity byId(ServerLevel level, @Nullable UUID id) {
        return id != null && level.getEntity(id) instanceof LivingEntity le && le.isAlive() ? le : null;
    }

    /** Il se tourne vers un joueur et crache une bulle d'abysse vers lui. */
    private void spit(ServerLevel level) {
        List<LivingEntity> who = actors(level, 30);
        LivingEntity t = who.isEmpty() ? null : who.get(random.nextInt(who.size()));
        if (t != null) {
            float yaw = yawOf(t.position().subtract(position()));
            setYRot(yaw);
            yBodyRot = yaw;
            yHeadRot = yaw;
        }
        playAnim(ThalassarAnims.CRACHE);
        int strike = ThalassarAnims.STRIKE_TICKS[ThalassarAnims.CRACHE];
        UUID tid = t == null ? null : t.getUUID();
        Scheduler.later(level, strike, () -> {
            if (!isAlive() || abyssStart < 0) return;
            Vec3 m = mouth(1.0F);
            DungeonWeakPoint wp = new DungeonWeakPoint(DungeonBossRegistry.WEAK_POINT_BUBBLE.get(), level);
            wp.setup(this, DungeonWeakPoint.THA_BUBBLE, 9999);
            wp.setPos(m.x, m.y - 0.6, m.z);
            level.addFreshEntity(wp);
            Bubble nb = new Bubble(wp, tid, tickCount);
            nb.first = spat == 0;
            bubbles.add(nb);
            spat++;
            sound(DungeonBossRegistry.SND_THA_BUBBLE.get(), 2.4F);
            water(level, m, 10, 0.5);
            glow(level, m, 8, 0.4);
        });
        Scheduler.later(level, ThalassarAnims.LENGTH_TICKS[ThalassarAnims.CRACHE], () -> {
            if (isAlive() && abyssStart >= 0) playAnim(ThalassarAnims.ABYSSES);
        });
    }

    @Override
    protected void bossTick(ServerLevel level) {
        if (abyssStart < 0) return;
        int t = tickCount - abyssStart;
        setPos(abyssCenter.x, abyssCenter.y, abyssCenter.z);
        setDeltaMovement(Vec3.ZERO);
        int maxOut = combatPhase() >= 4 ? 3 : 2;
        int live = 0;
        for (Bubble b : bubbles) if (!b.back) live++;
        if (tickCount >= nextSpit && live < maxOut && tickCount - lastReturn > 24) {
            spit(level);
            nextSpit = tickCount + (combatPhase() >= 4 ? 60 : 80);
        }
        Iterator<Bubble> it = bubbles.iterator();
        while (it.hasNext()) {
            Bubble b = it.next();
            DungeonWeakPoint wp = b.wp;
            if (wp.isRemoved()) {
                it.remove();
                continue;
            }
            Vec3 cur = wp.position().add(0, 0.6, 0);
            if (b.back) {                                                   // renvoyee : elle file vers sa gueule
                Vec3 goal = mouth(1.0F);
                Vec3 d = goal.subtract(cur);
                if (d.length() < BUBBLE_BACK * 1.5) {
                    it.remove();
                    bubbleReturned(level, b);
                    if (abyssStart < 0) return;                             // garde brisee : la liste a ete videe
                    continue;
                }
                Vec3 next = cur.add(d.normalize().scale(BUBBLE_BACK));
                wp.setPos(next.x, next.y - 0.6, next.z);
                if (t % 2 == 0) level.sendParticles(p(GLINT, GOLD), cur.x, cur.y, cur.z, 2, 0.15, 0.15, 0.15, 0.01);
                continue;
            }
            LivingEntity target = byId(level, b.target);
            if (target == null) {                                            // cible perdue : la plus proche
                LivingEntity best = null;
                for (LivingEntity e : actors(level, 30)) if (best == null || e.distanceToSqr(wp) < best.distanceToSqr(wp)) best = e;
                if (best != null) b.target = best.getUUID();
            }
            Vec3 goal = target != null ? target.position().add(0, 1.0, 0) : front(8).add(0, 1.0, 0);
            Vec3 d = goal.subtract(cur);
            double speed = BUBBLE_SPEED * (combatPhase() >= 4 ? 1.25 : 1.0);
            if (d.length() < 0.9 || tickCount - b.born > 400) {
                bubbleBurst(level, b, target);
                it.remove();
                continue;
            }
            Vec3 next = cur.add(d.normalize().scale(speed)).add(0, 0.04 * Mth.sin((tickCount - b.born) * 0.25F), 0);
            wp.setPos(next.x, next.y - 0.6, next.z);
            if (t % 3 == 0) {
                level.sendParticles(p(GLINT, CYAN), cur.x, cur.y, cur.z, 1, 0.2, 0.2, 0.2, 0.01);
                level.sendParticles(p(DUST, 0x2E7088), cur.x, cur.y - 0.3, cur.z, 1, 0.2, 0.1, 0.2, 0.01);
            }
        }
        if (t % 50 == 0) sound(DungeonBossRegistry.SND_THA_AMBIENT.get(), 1.6F);
        if (t >= ABYSS_TICKS) rise(level);
    }

    /** Une bulle qu'on a laissee arriver eclate sur le joueur ; le leviathan s'en nourrit. */
    private void bubbleBurst(ServerLevel level, Bubble b, @Nullable LivingEntity target) {
        Vec3 at = b.wp.position().add(0, 0.6, 0);
        b.wp.discard();
        lastBurst = tickCount;
        soundAt(at, DungeonBossRegistry.SND_THA_BURST.get(), 2.4F, 0.9F + random.nextFloat() * 0.2F);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.THA_ECLAT, ground(level, at), 2.6F, 22, 0, 0);
        water(level, at, 20, 0.6);
        glow(level, at, 12, 0.6);
        if (target != null && !target.entityTags().contains(ACTOR_TAG)) {
            com.mmorpg.combat.RpgCombat.mobHit(this, target, 1.2 * damageMultiplier());
            Vec3 push = target.position().subtract(position()).multiply(1, 0, 1).normalize().scale(0.8);
            target.push(push.x, 0.4, push.z);
            target.needsSync = true;
        }
        heal(getMaxHealth() * 0.03F);
        glow(level, chest(1.0F), 16, 0.5);
    }

    /** La bulle renvoyee lui eclate a la gueule ; au quatrieme renvoi, sa garde se brise. */
    private void bubbleReturned(ServerLevel level, Bubble b) {
        Vec3 at = mouth(1.0F);
        b.wp.discard();
        returned++;
        lastReturn = tickCount;
        soundAt(at, DungeonBossRegistry.SND_THA_HIT.get(), 2.8F, 0.9F + returned * 0.05F);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.THA_RENVOI, ground(level, position()), 5.0F, 26, 0, 0);
        water(level, at, 30, 0.9);
        level.sendParticles(p(SHARD, GOLD), at.x, at.y, at.z, 10, 0.5, 0.5, 0.5, 0.2);
        if (returned >= ABYSS_NEEDED) {
            guardBroken(level);
            return;
        }
        sound(DungeonBossRegistry.SND_THA_CRY.get(), 2.4F);
        playAnim(ThalassarAnims.DEGATS);
        Scheduler.later(level, ThalassarAnims.LENGTH_TICKS[ThalassarAnims.DEGATS] + 2, () -> {
            if (isAlive() && abyssStart >= 0) playAnim(ThalassarAnims.ABYSSES);
        });
        nextSpit = Math.max(nextSpit, tickCount + 30);
        warn(level, "Bulle renvoyée (" + returned + "/" + ABYSS_NEEDED + ") !");
    }

    @Override
    public void weakPointHit(ServerLevel level, DungeonWeakPoint wp, ServerPlayer by) {
        if (abyssStart < 0) return;
        for (Bubble b : bubbles) {
            if (b.wp != wp || b.back) continue;
            if (by.isSpectator() && b.first) return;                     // vitrine : la premiere bulle passe, pour montrer l'eclat
            b.back = true;
            wp.setGuarded(true);
            Vec3 at = wp.position().add(0, 0.6, 0);
            soundAt(at, DungeonBossRegistry.SND_THA_RETURN.get(), 2.4F, 0.95F + random.nextFloat() * 0.15F);
            water(level, at, 12, 0.4);
            level.sendParticles(p(GLINT, GOLD), at.x, at.y, at.z, 10, 0.3, 0.3, 0.3, 0.1);
            return;
        }
    }

    private void guardBroken(ServerLevel level) {
        Vec3 c = chest(1.0F);
        soundAt(c, DungeonBossRegistry.SND_THA_GUARD.get(), 3.0F, 1.0F);
        water(level, c, 40, 1.4);
        level.sendParticles(p(SHARD, GOLD), c.x, c.y, c.z, 20, 0.8, 0.8, 0.8, 0.3);
        endAbyss();
        warn(level, "Sa garde se brise : Thalassar est exposé !");
        sound(DungeonBossRegistry.SND_THA_CRY.get(), 2.6F);
        playAnim(ThalassarAnims.DEGATS);
        immobile(60);
        expose(140);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.THA_ECLAT, ground(level, position()), 8.0F, 34, 0, 0);
    }

    /** Temps ecoule : il remonte en soulevant un raz-de-maree sur toute la salle (a sauter) et reprend des forces. */
    private void rise(ServerLevel level) {
        warn(level, "Thalassar remonte des abysses !");
        sound(DungeonBossRegistry.SND_THA_ROAR.get(), 3.0F);
        sound(DungeonBossRegistry.SND_THA_WAVE.get(), 3.0F);
        hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.THA_RAZ, ground(level, position()), 24.0F, 50, 34, 2.2).effects(0.8, 60);
        heal(getMaxHealth() * 0.08F);
        endAbyss();
    }

    private void endAbyss() {
        abyssStart = -1;
        if (vortex != null) vortex.discard();
        vortex = null;
        for (Bubble b : bubbles) b.wp.discard();
        bubbles.clear();
        setBarShield(false);
        release();
        stopAnim(ThalassarAnims.ABYSSES);
    }

    /** Vitrine : le figurant attend les bulles a quelques pas devant lui, de biais (la premiere lui eclate dessus). */
    @Override
    public @Nullable Vec3 actorSpot() {
        if (abyssStart < 0) return null;
        return abyssCenter.add(3.0, 0, -7.0);
    }

    @Override
    protected void onPhaseChange(ServerLevel level, int phase) {
        super.onPhaseChange(level, phase);
        if (phase >= 2 && abyssStart < 0) Scheduler.later(level, 20, () -> {
            if (isAlive() && abyssStart < 0) forceMove(level, "abysses");
        });
    }

    @Override
    public void hazardEvent(ServerLevel level, DungeonHazardEntity h, int event, int step) {
        Vec3 c = h.position();
        if (event == DungeonHazardEntity.EV_PULSE && h.style() == DungeonHazardEntity.THA_TOURBILLON) {
            // le tourbillon aspire vers son centre
            double r = h.radius() + 1.5;
            for (LivingEntity e : actors(level, 30)) {
                Vec3 d = c.subtract(e.position()).multiply(1, 0, 1);
                double len = d.length();
                if (len > r || len < 0.3 || e.entityTags().contains(ACTOR_TAG)) continue;
                Vec3 pull = d.normalize().scale(0.35);
                e.push(pull.x, 0.02, pull.z);
                e.needsSync = true;
            }
            if (random.nextInt(6) == 0) soundAt(c, DungeonBossRegistry.SND_THA_SWIRL.get(), 1.0F, 1.1F + random.nextFloat() * 0.2F);
            level.sendParticles(ParticleTypes.SPLASH, c.x, c.y + 0.2, c.z, 8, h.radius() * 0.5, 0.05, h.radius() * 0.5, 0.05);
            return;
        }
        if (event != DungeonHazardEntity.EV_STRIKE) return;
        switch (h.style()) {
            case DungeonHazardEntity.THA_MORSURE -> {
                water(level, c.add(0, 0.5, 0), 26, 1.2);
                level.sendParticles(ParticleTypes.EXPLOSION, c.x, c.y + 0.4, c.z, 1, 0, 0, 0, 0);
            }
            case DungeonHazardEntity.THA_TROMBE -> {
                if (step % 2 == 0) {
                    Vec3 q = h.linePoint(step);
                    level.sendParticles(ParticleTypes.SPLASH, q.x, q.y + 0.5, q.z, 10, 0.4, 0.6, 0.4, 0.2);
                    level.sendParticles(p(DUST, 0x6FC8DA), q.x, q.y + 1.0, q.z, 3, 0.3, 0.6, 0.3, 0.05);
                }
                if (step % 4 == 0) soundAt(h.linePoint(step), DungeonBossRegistry.SND_THA_STEP.get(), 1.2F, 1.2F);
            }
            case DungeonHazardEntity.THA_QUEUE -> {
                soundAt(c, DungeonBossRegistry.SND_THA_TAIL.get(), 2.2F, 0.9F + random.nextFloat() * 0.2F);
                water(level, c.add(0, 1.0, 0), 22, 0.8);
                level.sendParticles(p(SHARD, 0x6E7C80), c.x, c.y + 0.3, c.z, 8, 0.5, 0.2, 0.5, 0.25);
            }
            case DungeonHazardEntity.THA_CORAIL -> {
                if (random.nextInt(2) == 0) soundAt(c, DungeonBossRegistry.SND_THA_CORAL.get(), 2.0F, 0.85F + random.nextFloat() * 0.3F);
                level.sendParticles(p(SHARD, CORAL), c.x, c.y + 0.4, c.z, 10, 0.5, 0.3, 0.5, 0.25);
                level.sendParticles(p(DUST, 0xC8B8A0), c.x, c.y + 0.3, c.z, 6, 0.6, 0.2, 0.6, 0.05);
            }
            case DungeonHazardEntity.THA_RAZ -> {
                if (step == 0) water(level, c.add(0, 0.4, 0), 16, 1.0);
            }
            default -> {
            }
        }
    }

    // ------------------------------------------------------------------------------------------ reactions, sons

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        if (abyssStart >= 0 && !source.is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY)) {
            Entity src = source.getEntity();
            if (src instanceof ServerPlayer && tickCount % 10 == 0)
                level.playSound(null, getX(), getY() + 2, getZ(), net.minecraft.sounds.SoundEvents.SHIELD_BLOCK.value(), net.minecraft.sounds.SoundSource.HOSTILE,
                        1.0F, 0.6F);
            return false;
        }
        return super.hurtServer(level, source, amount);
    }

    @Override
    public void die(DamageSource source) {
        if (level() instanceof ServerLevel sl) {
            water(sl, mouth(1.0F), 40, 1.4);
            glow(sl, lure(1.0F), 20, 0.6);
            hazard(sl, DungeonHazardEntity.VISUAL, DungeonHazardEntity.THA_ABYSSE, ground(sl, position()), 4.0F, 90, 0, 0);
        }
        endAbyss();
        super.die(source);
    }

    @Override
    public void tick() {
        super.tick();
        if (this.level().isClientSide()) DungeonBossFx.thalassarTick(this);
    }

    public boolean inAbyss() {
        return barShielded();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(DungeonBossRegistry.SND_THA_STEP.get(), 0.6F, 0.9F + random.nextFloat() * 0.2F);
    }

    @Override
    protected @Nullable SoundEvent getAmbientSound() {
        return DungeonBossRegistry.SND_THA_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 160;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return DungeonBossRegistry.SND_THA_CRY.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return DungeonBossRegistry.SND_THA_DEATH.get();
    }
}
