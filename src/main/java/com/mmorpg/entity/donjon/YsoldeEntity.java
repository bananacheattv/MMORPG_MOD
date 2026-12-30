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
 * Ysolde, la Comtesse des Soupirs : boss du Manoir des Soupirs. Au Theatre des Ombres, la maitresse de maison donne encore son
 * dernier bal : une grande comtesse spectrale en robe a paniers de soie lie-de-vin, le bas de la robe defait en brume bleu-vert,
 * un loup de velours sur un visage blafard, un eventail de dentelle et un candelabre a flammes fantomes. Quatre phases (socle
 * {@link DungeonBoss}).
 * <ul>
 *   <li>Eventail (au contact) : un coup d'eventail en arc devant elle, un vent glace qui ralentit.</li>
 *   <li>Valse (3-20 blocs) : tournoie et traverse la salle d'un trait ; une brume glacee reste sur son passage.</li>
 *   <li>Soupir : un long soupir ; une onde de brume part d'elle, a sauter.</li>
 *   <li>Lustres (phase 2) : leve le candelabre ; les lustres du theatre s'ecrasent sur ses invites.</li>
 *   <li>Danseurs (phase 2) : une reverence ; des couples de danseurs fantomes traversent la salle en valsant.</li>
 *   <li>Rideau (phase 3) : les rideaux d'ombre se tirent un a un a travers la salle ; un seul passage reste ouvert.</li>
 *   <li>Bal des spectres (phases 3 et 4) : invulnerable (barre « PROTEGE »), elle valse en ronde avec ses doubles, tous
 *       identiques. Seule la vraie soupire (souffle de givre, onde de brume a ses pieds) : il faut la trouver et la frapper. Un
 *       double frappe se dechire en hurlant et des mains d'ombre jaillissent sous l'imprudent ; la ronde s'efface alors dans la
 *       brume et les danseuses changent de place. Demasquee trois fois : elle s'effondre (degats doubles) ; sinon la valse
 *       s'acheve en une onde de soupirs qui balaie la salle.</li>
 * </ul>
 */
public class YsoldeEntity extends DungeonBoss {
    public static final float RENDER_SCALE = 0.5F;
    /** Couleurs : soie, rose pale, spectre (bleu-vert), givre, argent, ombre. */
    public static final int SILK = 0x902E64, ROSE = 0xF0A8C8, SPECTRE = 0x72D6D6, FROST = 0xE8FFFC, SILVER = 0xCCD4DE, SHADOW = 0x1A1420;
    private static final AnimSet ANIMS = new AnimSet(YsoldeAnims.LENGTH_TICKS, YsoldeAnims.STRIKE_TICKS, YsoldeAnims.LOOPING,
            YsoldeAnims.HOLD, YsoldeAnims.EVENTAIL, YsoldeAnims.MORT, YsoldeAnims.EVEIL);
    private static final Map<String, String> LABELS = Map.of("eventail", "Coup d'éventail", "valse", "Valse glacée", "soupir", "Soupir",
            "lustres", "Chute des lustres", "danseurs", "Danseurs fantômes", "rideau", "Lever de rideau", "bal", "Le bal des spectres");
    /** Duree du bal ; rayon de la ronde ; demasquages necessaires ; ticks entre deux changements de place ; vitesse de la ronde. */
    public static final int BAL_TICKS = 20 * 42, SHUFFLE_TICKS = 150, FOUND_NEEDED = 3;
    public static final double RING = 7.0;
    private final List<DungeonWeakPoint> doubles = new ArrayList<>();
    private final Map<UUID, Integer> lastHit = new HashMap<>();
    private int balStart = -1, realSlot, found, nextShuffle, nextSigh, veilUntil = -1, lastSpin, wrongs;
    /** Elle a soupire depuis la derniere brume : seulement alors on peut la demasquer (il faut avoir guette l'indice). */
    private boolean sighed;
    private double spin, spinSpeed = 0.012;
    private boolean swapPending;
    private Vec3 balCenter = Vec3.ZERO;

    public YsoldeEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "ysolde");
    }

    @Override
    protected AnimSet animSet() {
        return ANIMS;
    }

    @Override
    protected int hurtAnim() {
        return YsoldeAnims.DEGATS;
    }

    @Override
    public @Nullable String moveLabel(String id) {
        return LABELS.get(id);
    }

    // ------------------------------------------------------------------------------------------ points du corps (monde)

    /** Medaillon ou brule son ame. */
    public Vec3 heart(float partial) {
        return local(partial, 0.35, 0, 2.45);
    }

    /** Bouche (sous le loup). */
    public Vec3 mouth(float partial) {
        return local(partial, 0.4, 0, 3.05);
    }

    /** Flammes du candelabre (main gauche). */
    public Vec3 candles(float partial) {
        return local(partial, 0.9, -0.6, 2.6);
    }

    /** Eventail (main droite). */
    public Vec3 fan(float partial) {
        return local(partial, 0.8, 0.6, 2.2);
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

    static void frost(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(p(GLINT, FROST), at.x, at.y, at.z, n, spread, spread, spread, 0.02);
        level.sendParticles(p(DUST, SPECTRE), at.x, at.y, at.z, n, spread, spread * 0.6, spread, 0.02);
    }

    private static void lace(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(p(SHARD, SILVER), at.x, at.y, at.z, n, spread, spread, spread, 0.12);
        level.sendParticles(p(GLINT, ROSE), at.x, at.y, at.z, Math.max(1, n / 2), spread, spread, spread, 0.03);
    }

    private static void shadow(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(p(DUST, SHADOW), at.x, at.y, at.z, n, spread, spread * 0.5, spread, 0.03);
        level.sendParticles(ParticleTypes.SMOKE, at.x, at.y, at.z, Math.max(1, n / 3), spread, spread * 0.5, spread, 0.01);
    }

    // ------------------------------------------------------------------------------------------ entree en scene

    /** Une robe vide affaissee sur le parquet se gonfle, la comtesse se dresse, ouvre l'eventail d'un coup sec et leve le
     *  candelabre : les flammes s'allument, une onde de soupir passe sur la salle de bal. */
    @Override
    protected void onSpawnAnim(ServerLevel level) {
        int strike = YsoldeAnims.STRIKE_TICKS[YsoldeAnims.EVEIL];
        sound(DungeonBossRegistry.SND_YSO_WAKE.get(), 2.6F);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.YSO_BRUME, position(), 4.0F, strike + 20, 0, 0);
        for (int k = 0; k < 10; k++) {
            int kk = k;
            Scheduler.later(level, 4 + k * 5, () -> {
                if (isAlive()) frost(level, position().add(0, 0.4 + kk * 0.15, 0), 6, 0.8);
            });
        }
        Scheduler.later(level, strike - 8, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_YSO_LAUGH.get(), 2.6F);
        });
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            sound(DungeonBossRegistry.SND_YSO_FAN.get(), 2.4F);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.YSO_SOUPIR, position(), 12.0F, 30, 24, 0);
            frost(level, candles(1.0F), 20, 0.3);
            lace(level, fan(1.0F), 12, 0.4);
        });
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void defineMoves(List<Move> out) {
        move(out, "eventail", YsoldeAnims.EVENTAIL, 60, 1, 0, 5.5, this::eventail);
        move(out, "valse", YsoldeAnims.VALSE, 150, 1, 3, 20, this::valse);
        move(out, "soupir", YsoldeAnims.SOUPIR, 170, 1, 0, 16, this::soupir);
        move(out, "lustres", YsoldeAnims.LUSTRES, 200, 2, 0, 30, this::lustres);
        move(out, "danseurs", YsoldeAnims.DANSEURS, 240, 2, 0, 30, this::danseurs);
        move(out, "rideau", YsoldeAnims.RIDEAU, 360, 3, 0, 30, this::rideau);
        move(out, "bal", YsoldeAnims.BAL, 900, 3, 0, 40, this::bal);
    }

    private void eventail(ServerLevel level) {
        int strike = YsoldeAnims.STRIKE_TICKS[YsoldeAnims.EVENTAIL];
        telegraphCone(level, 5.5, 110, strike, p(GLINT, FROST));
        Scheduler.later(level, strike - 2, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_YSO_FAN.get(), 2.4F);
        });
        playThen(level, YsoldeAnims.EVENTAIL, () -> {
            Vec3 f = facing();
            hitCone(f, 5.5, 110, 1.3 * damageMultiplier(), e -> {
                knock(e, 0.7, 0.3);
                e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 40, 1), this);
            });
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.YSO_EVENTAIL, ground(level, position()), 5.5F, 16, 0, 0).facing(yawOf(f));
            for (int i = -4; i <= 4; i++) {
                Vec3 q = position().add(rotY(f, i * 13).scale(3.8)).add(0, 1.4, 0);
                level.sendParticles(p(GLINT, FROST), q.x, q.y, q.z, 2, 0.3, 0.3, 0.3, 0.04);
            }
        });
    }

    /** Tournoie et fend la salle vers sa cible ; la brume glacee de sa traine reste sur le parquet. */
    private void valse(ServerLevel level) {
        int strike = YsoldeAnims.STRIKE_TICKS[YsoldeAnims.VALSE];
        Vec3 dir = dirTo(aim());
        telegraphLine(level, dir, 18, SPECTRE, strike);
        Scheduler.later(level, strike - 4, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_YSO_WALTZ.get(), 2.4F);
        });
        Vec3 from = ground(level, position());
        playThen(level, YsoldeAnims.VALSE, () -> {
            dash(dir, 16, 1.05, 1.25 * damageMultiplier());
            hazard(level, DungeonHazardEntity.LINE, DungeonHazardEntity.YSO_VALSE, from, 17.0F, 70, 0, 0.5).facing(yawOf(dir)).effects(0.2, 50);
            if (combatPhase() >= 3) Scheduler.later(level, 18, () -> {           // elle revient en tournoyant
                if (!isAlive() || balStart >= 0) return;
                Vec3 back = dirTo(aim());
                sound(DungeonBossRegistry.SND_YSO_WALTZ.get(), 2.0F);
                playAnim(YsoldeAnims.VALSE);
                Scheduler.later(level, YsoldeAnims.STRIKE_TICKS[YsoldeAnims.VALSE], () -> {
                    if (!isAlive() || balStart >= 0) return;
                    hazard(level, DungeonHazardEntity.LINE, DungeonHazardEntity.YSO_VALSE, ground(level, position()), 15.0F, 70, 0, 0.5)
                            .facing(yawOf(back)).effects(0.2, 50);
                    dash(back, 14, 1.05, 1.2 * damageMultiplier());
                });
            });
        });
    }

    private void soupir(ServerLevel level) {
        int strike = YsoldeAnims.STRIKE_TICKS[YsoldeAnims.SOUPIR];
        immobile(YsoldeAnims.LENGTH_TICKS[YsoldeAnims.SOUPIR] + 6);
        Scheduler.later(level, strike - 6, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_YSO_SIGH.get(), 2.6F);
        });
        int waves = combatPhase() >= 2 ? 2 : 1;
        for (int k = 0; k < waves; k++) {
            Scheduler.later(level, strike + k * 16, () -> {
                if (!isAlive()) return;
                hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.YSO_SOUPIR, ground(level, position()), 15.0F, 40, 30, 1.0).effects(0.5, 40);
                frost(level, mouth(1.0F), 20, 0.3);
            });
        }
        playAnim(YsoldeAnims.SOUPIR);
    }

    private void lustres(ServerLevel level) {
        int strike = YsoldeAnims.STRIKE_TICKS[YsoldeAnims.LUSTRES];
        Scheduler.later(level, strike - 4, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_YSO_CHANDELIERS.get(), 2.4F);
        });
        playThen(level, YsoldeAnims.LUSTRES, () -> frost(level, candles(1.0F), 24, 0.4));
        chandeliers(level, strike + 10, 3 + combatPhase());
    }

    /** Un lustre s'annonce au-dessus de chaque joueur (et de quelques dalles au hasard), puis s'ecrase. */
    private void chandeliers(ServerLevel level, int delay, int extra) {
        List<Vec3> spots = new ArrayList<>();
        for (LivingEntity pl : actors(level, 32)) spots.add(pl.position());
        if (spots.isEmpty()) spots.add(aim());
        for (int i = 0; i < extra; i++) spots.add(randomSpot(3));
        for (int i = 0; i < spots.size(); i++) {
            int d = delay + 5 * i;
            hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.YSO_LUSTRE, ground(level, spots.get(i)), 2.4F, d + 34, d, 1.3).effects(0.3, 0);
        }
    }

    private void danseurs(ServerLevel level) {
        int strike = YsoldeAnims.STRIKE_TICKS[YsoldeAnims.DANSEURS];
        immobile(YsoldeAnims.LENGTH_TICKS[YsoldeAnims.DANSEURS] + 6);
        Scheduler.later(level, strike - 4, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_YSO_DANCERS.get(), 2.4F);
        });
        playThen(level, YsoldeAnims.DANSEURS, () -> lace(level, position().add(0, 2.4, 0), 20, 0.8));
        // des couples entrent par les bords de la salle et la traversent en direction des joueurs
        List<LivingEntity> who = actors(level, 32);
        int n = 3 + (combatPhase() >= 3 ? 2 : 0);
        Vec3 c = home();
        for (int i = 0; i < n; i++) {
            Vec3 tgt = who.isEmpty() ? randomSpot(2) : who.get(i % who.size()).position();
            double a = random.nextDouble() * Math.PI * 2;
            Vec3 from = ground(level, c.add(Math.cos(a) * 13, 0, Math.sin(a) * 13));
            Vec3 dir = tgt.subtract(from).multiply(1, 0, 1).normalize();
            int d = strike + 14 + i * 10;
            hazard(level, DungeonHazardEntity.LINE, DungeonHazardEntity.YSO_DANSEUR, from, 26.0F, d + 30, d, 1.0).facing(yawOf(dir)).effects(0.3, 0);
        }
    }

    /** Les rideaux d'ombre se tirent un a un a travers la salle (lignes paralleles) ; une seule travee reste ouverte. */
    private void rideau(ServerLevel level) {
        int strike = YsoldeAnims.STRIKE_TICKS[YsoldeAnims.RIDEAU];
        immobile(YsoldeAnims.LENGTH_TICKS[YsoldeAnims.RIDEAU] + 10);
        warn(level, "Le rideau tombe ! Trouvez la travée ouverte !");
        Scheduler.later(level, strike - 4, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_YSO_CURTAIN.get(), 2.6F);
        });
        playAnim(YsoldeAnims.RIDEAU);
        Vec3 c = home();
        Vec3 f = dirTo(aim());
        Vec3 side = rotY(f, 90);
        int gap = random.nextInt(5);
        for (int k = 0; k < 6; k++) {
            if (k == gap) continue;
            double off = -10 + k * 4.0;
            Vec3 from = ground(level, c.add(side.scale(off)).add(f.scale(-14)));
            int d = strike + 20 + k * 4;
            hazard(level, DungeonHazardEntity.LINE, DungeonHazardEntity.YSO_RIDEAU, from, 28.0F, d + 40, d, 1.2).facing(yawOf(f)).effects(0.4, 0);
        }
    }

    // ------------------------------------------------------------------------------------------ bal des spectres

    private void bal(ServerLevel level) {
        if (balStart >= 0) return;
        immobile(YsoldeAnims.LENGTH_TICKS[YsoldeAnims.BAL]);
        Scheduler.later(level, 4, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_YSO_BALL.get(), 2.8F);
        });
        Scheduler.later(level, YsoldeAnims.STRIKE_TICKS[YsoldeAnims.BAL] - 4, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_YSO_LAUGH.get(), 2.8F);
        });
        playThen(level, YsoldeAnims.BAL, () -> startBal(level));
    }

    private int dancers() {
        return doubles.size() + 1;
    }

    private Vec3 slotPos(ServerLevel level, int slot) {
        Vec3 c = balCenter;
        double a = spin + slot * Math.PI * 2 / dancers();
        return new Vec3(c.x + Math.cos(a) * RING, c.y, c.z + Math.sin(a) * RING);
    }

    private float slotYaw(int slot) {
        double a = spin + slot * Math.PI * 2 / dancers();
        Vec3 tangent = new Vec3(-Math.sin(a), 0, Math.cos(a)).scale(Math.signum(spinSpeed));
        return yawOf(tangent);
    }

    private void startBal(ServerLevel level) {
        balStart = tickCount;
        balCenter = home();
        found = 0;
        sighed = false;
        wrongs = 0;
        spin = random.nextDouble() * Math.PI * 2;
        spinSpeed = 0.012;
        lastHit.clear();
        setBarShield(true);
        immobile(BAL_TICKS);
        warn(level, "Le bal des spectres ! Trouvez la vraie Ysolde parmi ses doubles : seule la vraie soupire !");
        int n = combatPhase() >= 4 ? 5 : 4;
        realSlot = random.nextInt(n + 1);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.YSO_BAL, balCenter, (float) RING, BAL_TICKS, 0, 0);
        for (int i = 0; i < n; i++) {
            DungeonWeakPoint wp = new DungeonWeakPoint(DungeonBossRegistry.WEAK_POINT_DOUBLE.get(), level);
            wp.setup(this, DungeonWeakPoint.YSO_DOUBLE, 9999);
            doubles.add(wp);
        }
        for (int s = 0, k = 0; s < dancers(); s++) {
            Vec3 at = slotPos(level, s);
            if (s == realSlot) {
                setPos(at.x, at.y, at.z);
                continue;
            }
            DungeonWeakPoint wp = doubles.get(k++);
            wp.setPos(at.x, at.y, at.z);
            wp.setYRot(slotYaw(s));
            wp.yBodyRot = wp.getYRot();
            level.addFreshEntity(wp);
        }
        for (int s = 0; s < dancers(); s++) {
            Vec3 at = slotPos(level, s);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.YSO_BRUME, at, 2.4F, 30, 0, 0);
            frost(level, at.add(0, 1.0, 0), 16, 0.8);
        }
        nextShuffle = tickCount + SHUFFLE_TICKS;
        nextSigh = tickCount + 30;
        lastSpin = -100;
        playAnim(YsoldeAnims.TOURNE);
    }

    /** Ordre des danseuses dans la ronde : le double k occupe la place k (sautant celle de la vraie). */
    private int slotOfDouble(int k) {
        return k < realSlot ? k : k + 1;
    }

    /** La ronde s'efface dans la brume ; sous le voile, la vraie change de place (et le sens de la ronde peut s'inverser). */
    private void veil(ServerLevel level) {
        veilUntil = tickCount + 22;
        swapPending = true;
        sound(DungeonBossRegistry.SND_YSO_MIST.get(), 2.2F);
        for (int s = 0; s < dancers(); s++) {
            Vec3 at = slotPos(level, s);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.YSO_BRUME, at, 2.6F, 34, 0, 0);
            frost(level, at.add(0, 1.2, 0), 12, 0.8);
        }
        nextShuffle = tickCount + SHUFFLE_TICKS;
        nextSigh = veilUntil + 24 + random.nextInt(30);
        sighed = false;
    }

    @Override
    protected void bossTick(ServerLevel level) {
        if (balStart < 0) return;
        int t = tickCount - balStart;
        doubles.removeIf(w -> w.isRemoved() || w.broken());
        spin += spinSpeed;
        if (swapPending && tickCount >= veilUntil - 12) {                  // sous la brume : on echange les places
            swapPending = false;
            realSlot = random.nextInt(dancers());
            if (random.nextInt(3) == 0) spinSpeed = -spinSpeed;
        }
        for (int k = 0; k < doubles.size(); k++) {
            int s = slotOfDouble(k);
            Vec3 at = slotPos(level, s);
            DungeonWeakPoint w = doubles.get(k);
            w.setPos(at.x, at.y, at.z);
            w.setYRot(slotYaw(s));
            w.yBodyRot = w.getYRot();
            w.yHeadRot = w.getYRot();
        }
        Vec3 me = slotPos(level, realSlot);
        setPos(me.x, me.y, me.z);
        setDeltaMovement(Vec3.ZERO);
        float yaw = slotYaw(realSlot);
        setYRot(yaw);
        yBodyRot = yaw;
        yHeadRot = yaw;
        if (tickCount - lastSpin >= YsoldeAnims.LENGTH_TICKS[YsoldeAnims.TOURNE]) {
            lastSpin = tickCount;
            playAnim(YsoldeAnims.TOURNE);
        }
        if (tickCount >= nextSigh && tickCount >= veilUntil) {             // le seul indice : la vraie soupire
            nextSigh = tickCount + 46 + random.nextInt(24);
            sighed = true;
            soundAt(mouth(1.0F), DungeonBossRegistry.SND_YSO_SIGH.get(), 2.2F, 1.1F + random.nextFloat() * 0.15F);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.YSO_SOUPIR, ground(level, position()), 2.6F, 22, 18, 0);
            Vec3 m = mouth(1.0F);
            Vec3 f = facing().scale(0.08);
            for (int i = 0; i < 8; i++) {
                level.sendParticles(p(GLINT, FROST), m.x, m.y, m.z, 0, f.x + (random.nextDouble() - 0.5) * 0.03, 0.01, f.z + (random.nextDouble() - 0.5) * 0.03, 1.0);
            }
            frost(level, m, 6, 0.15);
        }
        if (tickCount >= nextShuffle && tickCount >= veilUntil) veil(level);
        if (t > 60 && t % 110 == 55) chandeliers(level, 24, 0);           // les lustres tombent sur les invites qui hesitent
        if (t >= BAL_TICKS) finale(level);
    }

    /** Un double frappe : il se dechire en hurlant, des mains d'ombre jaillissent sous qui l'a frappe ; la ronde se brouille. */
    @Override
    public void weakPointHit(ServerLevel level, DungeonWeakPoint wp, ServerPlayer by) {
        if (balStart < 0 || tickCount < veilUntil) return;
        if (by.isSpectator() && wrongs > 0) return;                          // vitrine : le figurant ne se trompe qu'une fois
        UUID id = by.getUUID();
        if (tickCount - lastHit.getOrDefault(id, -100) < 20) return;
        lastHit.put(id, tickCount);
        wrongs++;
        Vec3 c = wp.position();
        soundAt(c.add(0, 2, 0), DungeonBossRegistry.SND_YSO_DOUBLE.get(), 2.4F, 0.9F + random.nextFloat() * 0.2F);
        warn(level, "Un double ! Il se déchire en hurlant…");
        hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.YSO_SOUPIR, ground(level, c), 6.0F, 24, 14, 0.8).effects(0.3, 30);
        LivingEntity victim = by.isSpectator() ? nearestActor(level, c) : by;
        if (victim != null) {
            hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.YSO_OMBRE, ground(level, victim.position()), 1.8F, 40, 10, 1.1).effects(0.6, 0);
        }
        frost(level, c.add(0, 2.0, 0), 20, 0.6);
        shadow(level, c.add(0, 1.0, 0), 16, 0.6);
        veil(level);
    }

    private @Nullable LivingEntity nearestActor(ServerLevel level, Vec3 c) {
        LivingEntity best = null;
        for (LivingEntity e : actors(level, 30)) if (best == null || e.distanceToSqr(c) < best.distanceToSqr(c)) best = e;
        return best;
    }

    /** La vraie est demasquee : elle se cabre, la ronde s'efface ; trois fois et le bal s'effondre. */
    private void unmasked(ServerLevel level) {
        found++;
        soundAt(heart(1.0F), DungeonBossRegistry.SND_YSO_FOUND.get(), 2.6F, 1.0F);
        sound(DungeonBossRegistry.SND_YSO_CRY.get(), 2.4F);
        playAnim(YsoldeAnims.DEGATS);
        lastSpin = tickCount - YsoldeAnims.LENGTH_TICKS[YsoldeAnims.TOURNE] + 10;
        lace(level, heart(1.0F), 24, 0.5);
        frost(level, heart(1.0F), 20, 0.5);
        if (found < FOUND_NEEDED) {
            warn(level, "Démasquée ! Le bal vacille (" + found + "/" + FOUND_NEEDED + ")");
            spinSpeed *= 1.3;
            veil(level);
            return;
        }
        for (DungeonWeakPoint w : List.copyOf(doubles)) w.shatter(level);
        endBal();
        warn(level, "Le bal s'effondre : Ysolde est démasquée !");
        playAnim(YsoldeAnims.DEGATS);
        immobile(60);
        expose(120);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.YSO_SOUPIR, ground(level, position()), 8.0F, 30, 24, 0);
    }

    /** Vitrine : le figurant se trompe d'abord de danseuse, puis trouve la vraie. */
    @Override
    public @Nullable Vec3 actorSpot() {
        if (balStart < 0 || !(level() instanceof ServerLevel sl) || doubles.isEmpty()) return null;
        if (tickCount < veilUntil || wrongs > 0 && !sighed) return null;     // le figurant attend le soupir avant de choisir
        int slot = (found == 0 && wrongs == 0) ? slotOfDouble(0) : realSlot;
        Vec3 at = slotPos(sl, slot), c = balCenter;
        return at.add(c.subtract(at).multiply(1, 0, 1).normalize().scale(1.6));
    }

    @Override
    public boolean showcaseStrike() {
        if (balStart < 0 || tickCount < veilUntil || !sighed || !(level() instanceof ServerLevel sl)) return false;
        for (LivingEntity e : actors(sl, 4)) if (!(e instanceof ServerPlayer) && e.distanceTo(this) < 2.6) return true;
        return false;
    }

    /** Temps ecoule : la valse s'acheve en une onde de soupirs qui balaie la salle (a sauter), elle reprend des forces. */
    private void finale(ServerLevel level) {
        warn(level, "La valse s'achève…");
        sound(DungeonBossRegistry.SND_YSO_ROAR.get(), 3.0F);
        sound(DungeonBossRegistry.SND_YSO_SIGH.get(), 3.0F);
        playAnim(YsoldeAnims.SOUPIR);
        hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.YSO_SOUPIR, position(), 24.0F, 50, 34, 2.2).effects(0.8, 60);
        heal(getMaxHealth() * 0.08F);
        for (DungeonWeakPoint w : List.copyOf(doubles)) w.shatter(level);
        endBal();
    }

    private void endBal() {
        balStart = -1;
        veilUntil = -1;
        swapPending = false;
        doubles.clear();
        setBarShield(false);
        release();
        stopAnim(YsoldeAnims.TOURNE);
    }

    @Override
    public void weakPointBroken(ServerLevel level, DungeonWeakPoint wp, @Nullable ServerPlayer by) {
        Vec3 c = wp.position().add(0, 1.8, 0);
        frost(level, c, 24, 0.7);
        shadow(level, c, 10, 0.6);
    }

    @Override
    public void hazardEvent(ServerLevel level, DungeonHazardEntity h, int event, int step) {
        Vec3 c = h.position();
        if (event == DungeonHazardEntity.EV_STRIKE && h.style() == DungeonHazardEntity.YSO_LUSTRE) {
            soundAt(c, DungeonBossRegistry.SND_YSO_CHANDELIER.get(), 1.9F, 0.85F + random.nextFloat() * 0.3F);
            level.sendParticles(p(SHARD, 0xE8F0FA), c.x, c.y + 0.4, c.z, 24, 0.8, 0.3, 0.8, 0.25);
            level.sendParticles(p(SPARK, 0xFFD890), c.x, c.y + 0.4, c.z, 10, 0.6, 0.3, 0.6, 0.1);
        } else if (event == DungeonHazardEntity.EV_STRIKE && h.style() == DungeonHazardEntity.YSO_DANSEUR) {
            if (step == 2) soundAt(c, DungeonBossRegistry.SND_YSO_DANCER.get(), 1.8F, 0.9F + random.nextFloat() * 0.2F);
            if (step % 3 == 0) {
                Vec3 q = h.linePoint(step);
                level.sendParticles(p(GLINT, SPECTRE), q.x, q.y + 1.0, q.z, 3, 0.4, 0.6, 0.4, 0.02);
            }
        } else if (event == DungeonHazardEntity.EV_STRIKE && h.style() == DungeonHazardEntity.YSO_RIDEAU) {
            if (step % 4 == 0) {
                Vec3 q = h.linePoint(step);
                shadow(level, q.add(0, 1.6, 0), 3, 0.4);
            }
        } else if (event == DungeonHazardEntity.EV_STRIKE && h.style() == DungeonHazardEntity.YSO_VALSE) {
            if (step % 3 == 0) {
                Vec3 q = h.linePoint(step);
                frost(level, q.add(0, 0.4, 0), 2, 0.4);
            }
        } else if (event == DungeonHazardEntity.EV_STRIKE && h.style() == DungeonHazardEntity.YSO_OMBRE) {
            shadow(level, c.add(0, 0.6, 0), 16, 0.5);
            level.playSound(null, c.x, c.y, c.z, SoundEvents.SOUL_ESCAPE.value(), SoundSource.HOSTILE, 1.6F, 0.6F);
        }
    }

    @Override
    protected void onPhaseChange(ServerLevel level, int phase) {
        super.onPhaseChange(level, phase);
        if (phase >= 3 && balStart < 0) Scheduler.later(level, 20, () -> {
            if (isAlive() && balStart < 0) forceMove(level, "bal");
        });
    }

    // ------------------------------------------------------------------------------------------ reactions, sons

    /** Pendant le bal, frapper la vraie comtesse la demasque (les coups ne blessent pas). */
    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        if (balStart >= 0 && !source.is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY)) {
            Entity by = source.getEntity();
            if (by != null && tickCount >= veilUntil && sighed) {
                UUID id = by.getUUID();
                if (tickCount - lastHit.getOrDefault(id, -100) >= 20) {
                    lastHit.put(id, tickCount);
                    unmasked(level);
                }
            }
            return false;
        }
        return super.hurtServer(level, source, amount);
    }

    @Override
    public void die(DamageSource source) {
        if (level() instanceof ServerLevel sl) {
            for (DungeonWeakPoint w : List.copyOf(doubles)) w.shatter(sl);
            frost(sl, heart(1.0F), 40, 0.8);
            lace(sl, position().add(0, 1.5, 0), 30, 1.0);
        }
        endBal();
        super.die(source);
    }

    @Override
    public void tick() {
        super.tick();
        if (this.level().isClientSide()) DungeonBossFx.ysoldeTick(this);
    }

    public boolean balling() {
        return barShielded();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(DungeonBossRegistry.SND_YSO_STEP.get(), 0.6F, 0.9F + random.nextFloat() * 0.2F);
    }

    @Override
    protected @Nullable SoundEvent getAmbientSound() {
        return DungeonBossRegistry.SND_YSO_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 180;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return DungeonBossRegistry.SND_YSO_CRY.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return DungeonBossRegistry.SND_YSO_DEATH.get();
    }
}
