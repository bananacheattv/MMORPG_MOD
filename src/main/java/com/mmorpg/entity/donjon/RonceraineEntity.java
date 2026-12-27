package com.mmorpg.entity.donjon;

import com.mmorpg.combat.CrowdControl;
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
 * Ronceraine, la Reine des Ronces : boss des Jardins Suspendus. Les serres royales abandonnees aux ronces ont couronne leur
 * reine : un corps de lianes epineuses ne d'un noeud de ronces, un masque de bois pale, une immense rose cramoisie pour
 * couronne et une ruche doree dans la poitrine. Quatre phases (socle {@link DungeonBoss}).
 * <ul>
 *   <li>Fouet de ronce (au contact) : balaie un large arc devant elle ; saigne (lenteur).</li>
 *   <li>Etreinte (4-24 blocs) : abat ses bras ; sous chaque joueur un cercle d'epines s'annonce, puis les ronces jaillissent et
 *       enserrent qui est reste dedans (immobilise).</li>
 *   <li>Graines : ses boutons de rose crachent des cosses en cloche ; elles eclatent en ronciers qui blessent et ralentissent.</li>
 *   <li>Essaim (phase 2) : un essaim sort de la ruche et pourchasse le joueur le plus loin pendant 9 s (le distancer).</li>
 *   <li>Tourbillon de petales (phase 2) : elle tournoie ; trois bras de spirale de petales tranchants s'abattent autour d'elle,
 *       de l'interieur vers l'exterieur (trouver les trous).</li>
 *   <li>Saisie (phase 2) : lance sa serre sur le joueur le plus eloigne, le ramene a elle et l'ecrase.</li>
 *   <li>Communion solaire (phases 3 et 4) : s'ancre sous un rayon de soleil ; quatre lys solaires poussent au bord du jardin et la
 *       nourrissent (elle se soigne, barre « PROTEGE »). Les lys se ferment par moments (fermes, on ne peut pas les blesser).
 *       Brises a temps : elle se fane (degats doubles) ; sinon l'eclosion solaire balaie tout le jardin.</li>
 * </ul>
 */
public class RonceraineEntity extends DungeonBoss {
    public static final float RENDER_SCALE = 0.5F;
    /** Couleurs : feuille, epine, rose, rose claire, pollen, lumiere du soleil. */
    public static final int LEAF = 0x5AA444, THORN = 0x3E2218, ROSE = 0xC83652, PINK = 0xFF9AA8, POLLEN = 0xF4C840, SUN = 0xFFE89A;
    private static final AnimSet ANIMS = new AnimSet(RonceraineAnims.LENGTH_TICKS, RonceraineAnims.STRIKE_TICKS, RonceraineAnims.LOOPING,
            RonceraineAnims.HOLD, RonceraineAnims.FOUET, RonceraineAnims.MORT, RonceraineAnims.EVEIL);
    private static final Map<String, String> LABELS = Map.of("fouet", "Fouet de ronce", "etreinte", "Étreinte de ronces",
            "graines", "Pluie de graines", "essaim", "Essaim de la ruche", "petales", "Tourbillon de pétales", "saisie", "Serre de ronce",
            "communion", "Communion solaire");
    /** Duree laissee pour briser les lys avant l'eclosion solaire (ticks). */
    public static final int COMMUNION_TICKS = 20 * 26;
    private final List<DungeonWeakPoint> lilies = new ArrayList<>();
    private final Map<DungeonHazardEntity, UUID> swarms = new HashMap<>();
    private int communionStart = -1;
    private @Nullable DungeonHazardEntity sunbeam;

    public RonceraineEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "ronceraine");
    }

    @Override
    protected AnimSet animSet() {
        return ANIMS;
    }

    @Override
    protected int hurtAnim() {
        return RonceraineAnims.DEGATS;
    }

    @Override
    public @Nullable String moveLabel(String id) {
        return LABELS.get(id);
    }

    // ------------------------------------------------------------------------------------------ points du corps (monde)

    /** Ruche doree au milieu de la poitrine. */
    public Vec3 hive(float partial) {
        return local(partial, 0.38, 0, 1.72);
    }

    /** Coeur de la rose-couronne. */
    public Vec3 crown(float partial) {
        return local(partial, 0.05, 0, 3.05);
    }

    /** Bouton de rose dorsal (cote -1 / +1). */
    public Vec3 bud(float partial, int side) {
        return local(partial, -0.55, 0.3 * side, 2.75);
    }

    /** Bout du fouet (main droite). */
    public Vec3 whipTip(float partial) {
        return local(partial, 0.5, 0.7, 0.4);
    }

    private Vec3 front(double dist) {
        return position().add(facing().scale(dist));
    }

    private Vec3 home() {
        return hasHome() ? Vec3.atBottomCenterOf(getHomePosition()) : position();
    }

    private static void leaves(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(p(SHARD, LEAF), at.x, at.y + 0.3, at.z, n, spread, 0.2, spread, 0.2);
        level.sendParticles(p(DUST, 0x3A4C22), at.x, at.y + 0.2, at.z, n, spread, 0.1, spread, 0.04);
    }

    private static void petals(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(p(SHARD, ROSE), at.x, at.y + 0.5, at.z, n, spread, 0.4, spread, 0.12);
        level.sendParticles(p(GLINT, PINK), at.x, at.y + 0.6, at.z, Math.max(1, n / 3), spread, 0.4, spread, 0.02);
    }

    private static void pollen(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(p(GLINT, POLLEN), at.x, at.y, at.z, n, spread, spread, spread, 0.03);
        level.sendParticles(p(DUST, 0xD29A1E), at.x, at.y, at.z, n, spread, spread, spread, 0.02);
    }

    // ------------------------------------------------------------------------------------------ entree en scene

    /** Le noeud de ronces s'ouvre et ses vrilles rampent, elle se deploie, la rose eclot dans une gerbe de pollen, elle hurle et
     *  fait claquer son fouet. */
    @Override
    protected void onSpawnAnim(ServerLevel level) {
        int strike = RonceraineAnims.STRIKE_TICKS[RonceraineAnims.EVEIL];
        sound(DungeonBossRegistry.SND_RON_WAKE.get(), 2.4F);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.RON_RONCIER, position(), 4.5F, strike + 100, 0, 0);
        for (int k = 0; k < 8; k++) {
            int kk = k;
            Scheduler.later(level, 2 + k * 5, () -> {
                if (!isAlive()) return;
                leaves(level, position(), 4 + kk, 1.6);
            });
        }
        Scheduler.later(level, 46, () -> {                                // la rose eclot
            if (!isAlive()) return;
            Vec3 c = crown(1.0F);
            petals(level, c, 24, 0.9);
            pollen(level, c, 18, 0.7);
            level.sendParticles(ParticleTypes.CHERRY_LEAVES, c.x, c.y, c.z, 20, 1.2, 0.5, 1.2, 0.0);
        });
        Scheduler.later(level, strike - 8, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_RON_SHRIEK.get(), 2.8F);
        });
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            sound(DungeonBossRegistry.SND_RON_WHIP.get(), 2.6F);
            Vec3 at = front(3.0);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.RON_RONCES, at, 2.4F, 50, 0, 0);
            leaves(level, at, 14, 1.0);
        });
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void defineMoves(List<Move> out) {
        move(out, "fouet", RonceraineAnims.FOUET, 60, 1, 0, 6.5, this::fouet);
        move(out, "etreinte", RonceraineAnims.ETREINTE, 150, 1, 4, 24, this::etreinte);
        move(out, "graines", RonceraineAnims.GRAINES, 170, 1, 0, 28, this::graines);
        move(out, "essaim", RonceraineAnims.ESSAIM, 300, 2, 0, 30, this::essaim);
        move(out, "petales", RonceraineAnims.PETALES, 220, 2, 0, 10, this::petales);
        move(out, "saisie", RonceraineAnims.SAISIE, 240, 2, 7, 22, this::saisie);
        move(out, "communion", RonceraineAnims.COMMUNION, 900, 3, 0, 40, this::communion);
    }

    private void fouet(ServerLevel level) {
        int strike = RonceraineAnims.STRIKE_TICKS[RonceraineAnims.FOUET];
        telegraphCone(level, 6.5, 70, strike, p(SHARD, LEAF));
        Scheduler.later(level, strike - 2, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_RON_WHIP.get(), 2.4F);
        });
        playThen(level, RonceraineAnims.FOUET, () -> {
            Vec3 f = facing();
            hitCone(f, 6.5, 70, 1.3 * damageMultiplier(), e -> {
                knock(e, 0.6, 0.3);
                e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 40, 1), this);
            });
            for (int i = -3; i <= 3; i++) {                               // l'arc du fouet : feuilles et epines arrachees
                double a = Math.toRadians(i * 20);
                Vec3 d = new Vec3(f.x * Math.cos(a) - f.z * Math.sin(a), 0, f.x * Math.sin(a) + f.z * Math.cos(a));
                Vec3 q = position().add(d.scale(4.5)).add(0, 1.0, 0);
                level.sendParticles(p(SHARD, LEAF), q.x, q.y, q.z, 3, 0.3, 0.2, 0.3, 0.15);
                level.sendParticles(p(SPARK, PINK), q.x, q.y, q.z, 1, 0.2, 0.2, 0.2, 0.05);
            }
        });
    }

    private void etreinte(ServerLevel level) {
        int strike = RonceraineAnims.STRIKE_TICKS[RonceraineAnims.ETREINTE];
        List<Vec3> spots = new ArrayList<>();
        for (ServerPlayer pl : foes(level, 26)) spots.add(ground(level, pl.position()));
        if (spots.isEmpty()) spots.add(ground(level, aim()));
        if (combatPhase() >= 2) spots.add(ground(level, randomSpot(4)));
        int delay = strike + 22;
        for (Vec3 s : spots) hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.RON_RONCES, s, 2.8F, delay + 50, delay, 1.1)
                .effects(0.2, 50);
        Scheduler.later(level, strike - 4, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_RON_GRASP.get(), 2.4F);
        });
        playThen(level, RonceraineAnims.ETREINTE, () -> {
            leaves(level, front(1.5), 16, 1.4);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.RON_RONCIER, position(), 3.2F, 70, 0, 0);
        });
    }

    private void graines(ServerLevel level) {
        sound(DungeonBossRegistry.SND_RON_SEEDS.get(), 2.2F);
        playThen(level, RonceraineAnims.GRAINES, () -> {
            for (int s = -1; s <= 1; s += 2) {
                Vec3 c = bud(1.0F, s);
                petals(level, c, 8, 0.25);
                level.sendParticles(p(SHARD, LEAF), c.x, c.y, c.z, 8, 0.2, 0.2, 0.2, 0.2);
            }
            List<Vec3> spots = new ArrayList<>();
            for (ServerPlayer pl : foes(level, 32)) spots.add(pl.position());
            if (spots.isEmpty()) spots.add(aim());
            for (int i = 0; i < 4 + combatPhase(); i++) spots.add(randomSpot(3));
            for (int i = 0; i < spots.size(); i++) pod(level, spots.get(i), 24 + 4 * i);
        });
    }

    /** Cosse lancee en cloche : cercle annonce, eclate en roncier. */
    private void pod(ServerLevel level, Vec3 at, int delay) {
        hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.RON_COSSE, ground(level, at), 2.0F, delay + 24, delay, 1.0).effects(0.35, 0);
    }

    private void essaim(ServerLevel level) {
        int strike = RonceraineAnims.STRIKE_TICKS[RonceraineAnims.ESSAIM];
        Scheduler.later(level, strike - 6, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_RON_SWARM.get(), 2.4F);
        });
        playThen(level, RonceraineAnims.ESSAIM, () -> {
            Vec3 h = hive(1.0F);
            pollen(level, h, 30, 0.4);
            List<ServerPlayer> ps = new java.util.ArrayList<>(foes(level, 32));
            ps.sort((a, b) -> Double.compare(b.distanceToSqr(this), a.distanceToSqr(this)));
            int n = Math.min(ps.isEmpty() ? 1 : ps.size(), combatPhase() >= 4 ? 2 : 1);
            for (int i = 0; i < n; i++) {
                DungeonHazardEntity sw = hazard(level, DungeonHazardEntity.POOL, DungeonHazardEntity.RON_ESSAIM, ground(level, h), 2.0F, 180, 14, 0.35);
                swarms.put(sw, ps.isEmpty() ? null : ps.get(i).getUUID());
            }
        });
    }

    private void petales(ServerLevel level) {
        int strike = RonceraineAnims.STRIKE_TICKS[RonceraineAnims.PETALES];
        immobile(RonceraineAnims.LENGTH_TICKS[RonceraineAnims.PETALES] + 10);
        Scheduler.later(level, strike - 10, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_RON_PETALS.get(), 2.6F);
        });
        // spirale : trois bras, des impacts de l'interieur vers l'exterieur ; le bras tourne d'un cran a chaque pas
        Vec3 c = position();
        double a0 = random.nextDouble() * Math.PI * 2;
        int arms = combatPhase() >= 3 ? 4 : 3;
        for (int step = 0; step < 9; step++) {
            double r = 2.4 + step * 1.25;
            for (int k = 0; k < arms; k++) {
                double a = a0 + k * Math.PI * 2 / arms + step * 0.42;
                Vec3 at = ground(level, new Vec3(c.x + Math.cos(a) * r, c.y, c.z + Math.sin(a) * r));
                int d = strike + step * 3;
                hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.RON_PETALES, at, 1.6F, d + 16, d, 0.9).effects(0.3, 0);
            }
        }
        playThen(level, RonceraineAnims.PETALES, () -> petals(level, crown(1.0F), 30, 1.2));
        for (int t = 0; t < 26; t += 2) {                                 // petales arraches pendant le tourbillon
            Scheduler.later(level, strike - 8 + t, () -> {
                if (!isAlive()) return;
                Vec3 q = crown(1.0F);
                level.sendParticles(p(SHARD, ROSE), q.x, q.y, q.z, 4, 1.0, 0.3, 1.0, 0.25);
            });
        }
    }

    private void saisie(ServerLevel level) {
        int strike = RonceraineAnims.STRIKE_TICKS[RonceraineAnims.SAISIE];
        List<ServerPlayer> ps = new java.util.ArrayList<>(foes(level, 24));
        ps.sort((a, b) -> Double.compare(b.distanceToSqr(this), a.distanceToSqr(this)));
        Vec3 target = ps.isEmpty() ? aim() : ps.get(0).position();
        Vec3 dir = dirTo(target);
        double len = Math.min(22, Math.max(4, Math.hypot(target.x - getX(), target.z - getZ()) + 1.5));
        float yaw = (float) (Mth.atan2(dir.z, dir.x) * Mth.RAD_TO_DEG) - 90.0F;
        telegraphLine(level, dir, len, LEAF, strike);
        Scheduler.later(level, strike - 3, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_RON_GRAB.get(), 2.4F);
        });
        playThen(level, RonceraineAnims.SAISIE, () -> {
            DungeonHazardEntity v = hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.RON_LIANE, position().add(0, 0.0, 0), (float) len, 24, 0, 0)
                    .facing(yaw);
            v.setYRot(yaw);
            for (ServerPlayer pl : foes(level, len + 2)) {              // agrippe qui est dans le couloir de la liane
                Vec3 rel = pl.position().subtract(position());
                double along = rel.x * dir.x + rel.z * dir.z;
                double side = Math.abs(rel.x * dir.z - rel.z * dir.x);
                if (along < 0 || along > len || side > 1.3) continue;
                hitCircle(pl.position(), 0.6, 0.8 * damageMultiplier(), null);
                if (CrowdControl.allow(pl)) {
                    Vec3 pull = position().add(dir.scale(2.2)).subtract(pl.position());
                    pl.setDeltaMovement(pull.x * 0.32, 0.55, pull.z * 0.32);
                    pl.needsSync = true;
                }
                leaves(level, pl.position(), 10, 0.5);
            }
            Scheduler.later(level, 12, () -> {                           // et l'ecrase a ses pieds
                if (!isAlive()) return;
                Vec3 at = front(2.2);
                hitCircle(at, 2.4, 1.2 * damageMultiplier(), e -> knock(e, 0.5, 0.5));
                hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.RON_RONCES, at, 2.2F, 40, 0, 0);
                leaves(level, at, 14, 0.9);
                sound(DungeonBossRegistry.SND_RON_THORN.get(), 2.0F);
            });
        });
    }

    private void communion(ServerLevel level) {
        if (communionStart >= 0) return;
        immobile(RonceraineAnims.LENGTH_TICKS[RonceraineAnims.COMMUNION]);
        Scheduler.later(level, 4, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_RON_SHRIEK.get(), 2.4F);
        });
        Scheduler.later(level, RonceraineAnims.STRIKE_TICKS[RonceraineAnims.COMMUNION] - 8, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_RON_COMMUNION.get(), 2.8F);
        });
        playThen(level, RonceraineAnims.COMMUNION, () -> startCommunion(level));
    }

    private void startCommunion(ServerLevel level) {
        communionStart = tickCount;
        setBarShield(true);
        warn(level, "Ronceraine communie avec le soleil ! Brisez les lys solaires !");
        Vec3 home = home();
        int players = Math.max(1, foes(level, 40).size());
        double a0 = random.nextDouble() * Math.PI * 2;
        sunbeam = hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.RON_RAYON, position(), 2.2F, COMMUNION_TICKS + 20, 0, 0);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.RON_RONCIER, position(), 5.0F, COMMUNION_TICKS, 0, 0);
        for (int i = 0; i < 4; i++) {
            double a = a0 + i * Math.PI / 2;
            Vec3 at = ground(level, new Vec3(home.x + Math.cos(a) * 10.0, getY(), home.z + Math.sin(a) * 10.0));
            DungeonWeakPoint wp = new DungeonWeakPoint(DungeonBossRegistry.WEAK_POINT_LILY.get(), level);
            wp.setup(this, DungeonWeakPoint.SUN_LILY, 3 + 2 * players);
            wp.setPos(at.x, at.y, at.z);
            wp.setYRot((float) (a * Mth.RAD_TO_DEG) + 90.0F);
            level.addFreshEntity(wp);
            lilies.add(wp);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.RON_RONCIER, at, 2.0F, COMMUNION_TICKS, 0, 0);
            int k = i;
            Scheduler.later(level, 4 + k * 5, () -> {
                soundAt(at, DungeonBossRegistry.SND_RON_THORN.get(), 1.6F, 0.85F + k * 0.08F);
                leaves(level, at, 12, 0.7);
                pollen(level, at.add(0, 2.2, 0), 10, 0.4);
            });
        }
    }

    /** Essaims qui pourchassent ; pendant la communion : lys qui s'ouvrent et se ferment, soin, rayons, fin du temps imparti. */
    @Override
    protected void bossTick(ServerLevel level) {
        swarms.keySet().removeIf(h -> h.isRemoved());
        for (Map.Entry<DungeonHazardEntity, UUID> e : swarms.entrySet()) {
            DungeonHazardEntity h = e.getKey();
            if (h.tickCount < 14) continue;
            LivingEntity target = e.getValue() != null && level.getEntity(e.getValue()) instanceof LivingEntity l && l.isAlive() ? l : null;
            Vec3 goal = target != null ? target.position() : aim();
            Vec3 d = new Vec3(goal.x - h.getX(), 0, goal.z - h.getZ());
            double len = d.length();
            double speed = 0.17 + 0.02 * combatPhase();
            if (len > 0.05) {
                Vec3 step = d.scale(Math.min(speed, len) / len);
                Vec3 q = ground(level, h.position().add(step));
                h.setPos(q.x, q.y + 0.02, q.z);
            }
            if (h.tickCount % 20 == 0) soundAt(h.position(), DungeonBossRegistry.SND_RON_BUZZ.get(), 1.3F, 0.9F + random.nextFloat() * 0.2F);
        }
        if (communionStart < 0) return;
        int t = tickCount - communionStart;
        lilies.removeIf(w -> w.isRemoved() || w.broken());
        // les lys se ferment a tour de role (2 s fermes sur 5,5), jamais tous en meme temps
        for (int i = 0; i < lilies.size(); i++) {
            DungeonWeakPoint w = lilies.get(i);
            int ph = (t + i * 28) % 110;
            boolean shut = t > 40 && ph < 40;
            if (shut != w.guarded()) {
                w.setGuarded(shut);
                soundAt(w.position().add(0, 2, 0), SoundEvents.AZALEA_LEAVES_PLACE, 1.2F, shut ? 0.7F : 1.2F);
            }
        }
        if (t % 3 == 0) {                                                 // les lys renvoient le soleil a la reine
            Vec3 c = crown(1.0F);
            for (DungeonWeakPoint w : lilies) {
                if (w.guarded()) continue;
                Vec3 top = w.position().add(0, 2.4, 0);
                double k = random.nextDouble();
                Vec3 q = top.lerp(c, k).add(0, Math.sin(k * Math.PI) * 1.2, 0);
                level.sendParticles(p(GLINT, SUN), q.x, q.y, q.z, 1, 0.05, 0.05, 0.05, 0.0);
            }
        }
        if (t % 20 == 0) {                                                // soin : 0,35 % des PV max par lys ouvert et par seconde
            long open = lilies.stream().filter(w -> !w.guarded()).count();
            if (open > 0) {
                heal((float) (getMaxHealth() * 0.0035 * open));
                pollen(level, crown(1.0F), 4 + (int) open * 2, 0.6);
            }
        }
        if (t > 40 && t % 90 == 0 && !busy()) {                           // le jardin se defend : cosses sous chaque joueur
            sound(DungeonBossRegistry.SND_RON_SEEDS.get(), 1.6F);
            for (ServerPlayer pl : foes(level, 32)) pod(level, pl.position(), 22);
        }
        if (t >= COMMUNION_TICKS) eclosion(level);
    }

    /** Temps ecoule : l'eclosion solaire balaie tout le jardin (on la saute) et elle reprend des forces. */
    private void eclosion(ServerLevel level) {
        warn(level, "Éclosion solaire !");
        sound(DungeonBossRegistry.SND_RON_BLOOM.get(), 3.0F);
        sound(DungeonBossRegistry.SND_RON_SHRIEK.get(), 3.0F);
        playAnim(RonceraineAnims.ESSAIM);
        hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.RON_ECLOSION, position(), 24.0F, 50, 34, 2.2).effects(0.8, 40);
        heal(getMaxHealth() * 0.08F);
        for (DungeonWeakPoint w : List.copyOf(lilies)) w.shatter(level);
        endCommunion();
    }

    private void endCommunion() {
        communionStart = -1;
        lilies.clear();
        if (sunbeam != null) sunbeam.discard();
        sunbeam = null;
        setBarShield(false);
    }

    @Override
    public void weakPointHit(ServerLevel level, DungeonWeakPoint wp, ServerPlayer by) {
        Vec3 c = wp.position().add(0, 2.2, 0);
        level.sendParticles(p(GLINT, SUN), c.x, c.y, c.z, 6, 0.4, 0.4, 0.4, 0.04);
        level.sendParticles(p(SHARD, 0xECDC90), c.x, c.y, c.z, 4, 0.3, 0.3, 0.3, 0.12);
        level.playSound(null, c.x, c.y, c.z, SoundEvents.AZALEA_LEAVES_BREAK, SoundSource.HOSTILE, 1.4F, 0.7F + wp.damageFraction() * 0.5F);
    }

    @Override
    public void weakPointBroken(ServerLevel level, DungeonWeakPoint wp, @Nullable ServerPlayer by) {
        Vec3 c = wp.position().add(0, 2.2, 0);
        soundAt(c, DungeonBossRegistry.SND_RON_LILY_BREAK.get(), 2.2F, 1.0F);
        level.sendParticles(p(SHARD, 0xECDC90), c.x, c.y, c.z, 20, 0.5, 0.5, 0.5, 0.25);
        pollen(level, c, 20, 0.6);
        if (by == null || communionStart < 0) return;
        lilies.remove(wp);
        lilies.removeIf(w -> w.isRemoved() || w.broken());
        if (lilies.isEmpty()) {                                          // tous brises a temps : elle se fane
            endCommunion();
            warn(level, "Ronceraine se fane !");
            sound(DungeonBossRegistry.SND_RON_HISS.get(), 2.6F);
            playAnim(RonceraineAnims.DEGATS);
            immobile(60);
            expose(120);
            petals(level, crown(1.0F), 40, 1.0);
        }
    }

    @Override
    public void hazardEvent(ServerLevel level, DungeonHazardEntity h, int event, int step) {
        Vec3 c = h.position();
        if (event == DungeonHazardEntity.EV_STRIKE && h.style() == DungeonHazardEntity.RON_COSSE) {
            soundAt(c, DungeonBossRegistry.SND_RON_POD.get(), 1.9F, 0.9F + random.nextFloat() * 0.2F);
            leaves(level, c, 10, 0.8);
            level.sendParticles(p(GLINT, POLLEN), c.x, c.y + 0.4, c.z, 6, 0.5, 0.3, 0.5, 0.03);
            hazard(level, DungeonHazardEntity.POOL, DungeonHazardEntity.RON_RONCIER, c, 1.8F, 110, 2, 0.2);
        } else if (event == DungeonHazardEntity.EV_STRIKE && h.style() == DungeonHazardEntity.RON_RONCES) {
            soundAt(c, DungeonBossRegistry.SND_RON_THORN.get(), 1.8F, 0.85F + random.nextFloat() * 0.3F);
            leaves(level, c, 16, 1.4);
            for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, h.getBoundingBox().inflate(h.radius(), 2, h.radius()),
                    e -> canHit(e) && Math.hypot(e.getX() - c.x, e.getZ() - c.z) <= h.radius() + 0.3)) {
                if (CrowdControl.allow(e)) e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 45, 6), this);    // enserre
            }
        } else if (event == DungeonHazardEntity.EV_STRIKE && h.style() == DungeonHazardEntity.RON_PETALES) {
            if (random.nextInt(3) == 0) soundAt(c, DungeonBossRegistry.SND_RON_THORN.get(), 0.9F, 1.4F + random.nextFloat() * 0.3F);
            petals(level, c, 6, 0.6);
        } else if (event == DungeonHazardEntity.EV_STRIKE && h.style() == DungeonHazardEntity.RON_ECLOSION && step % 8 == 0) {
            double r = h.radius() * Math.min(1.0, step / (double) Math.max(1, h.delay()));
            for (int i = 0; i < 12; i++) {
                double a = random.nextDouble() * Math.PI * 2;
                level.sendParticles(p(GLINT, SUN), c.x + Math.cos(a) * r, c.y + 0.4, c.z + Math.sin(a) * r, 2, 0.2, 0.2, 0.2, 0.02);
            }
        } else if (event == DungeonHazardEntity.EV_PULSE && h.style() == DungeonHazardEntity.RON_ESSAIM) {
            level.sendParticles(p(DUST, 0x2A1A06), c.x, c.y + 1.0, c.z, 6, h.radius() * 0.5, 0.5, h.radius() * 0.5, 0.05);
        }
    }

    @Override
    protected void onPhaseChange(ServerLevel level, int phase) {
        super.onPhaseChange(level, phase);
        if (phase >= 3 && communionStart < 0) Scheduler.later(level, 20, () -> {
            if (isAlive() && communionStart < 0) forceMove(level, "communion");
        });
    }

    // ------------------------------------------------------------------------------------------ reactions, sons

    /** Pendant la communion, la lumiere du soleil la gaine : les coups glissent sur l'ecorce. */
    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        if (communionStart >= 0 && !source.is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY)) {
            Vec3 at = source.getSourcePosition() != null ? source.getSourcePosition() : position().add(0, 2, 0);
            Vec3 c = position().add(0, 2.0, 0).lerp(at, 0.3);
            level.sendParticles(p(SPARK, SUN), c.x, c.y, c.z, 6, 0.3, 0.3, 0.3, 0.04);
            if (tickCount % 4 == 0) level.playSound(null, c.x, c.y, c.z, SoundEvents.AZALEA_LEAVES_HIT, SoundSource.HOSTILE, 0.9F, 1.4F);
            return false;
        }
        return super.hurtServer(level, source, amount);
    }

    @Override
    public void die(DamageSource source) {
        if (level() instanceof ServerLevel sl) {
            for (DungeonWeakPoint w : List.copyOf(lilies)) w.shatter(sl);
            for (DungeonHazardEntity h : List.copyOf(swarms.keySet())) h.discard();
            hazard(sl, DungeonHazardEntity.VISUAL, DungeonHazardEntity.RON_RONCIER, position(), 4.5F, 160, 0, 0);
            petals(sl, position().add(0, 2.5, 0), 40, 1.2);
        }
        swarms.clear();
        endCommunion();
        super.die(source);
    }

    @Override
    public void tick() {
        super.tick();
        if (this.level().isClientSide()) DungeonBossFx.ronceraineTick(this);
    }

    public boolean communing() {
        return barShielded();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(DungeonBossRegistry.SND_RON_STEP.get(), 0.9F, 0.9F + random.nextFloat() * 0.2F);
    }

    @Override
    protected @Nullable SoundEvent getAmbientSound() {
        return DungeonBossRegistry.SND_RON_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 160;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return DungeonBossRegistry.SND_RON_HISS.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return DungeonBossRegistry.SND_RON_DEATH.get();
    }
}
