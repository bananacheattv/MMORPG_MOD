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

import static com.mmorpg.entity.donjon.DungeonBossRegistry.DUST;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.GLINT;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.SHARD;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.SPARK;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Morvran, le Capitaine Noye : boss du Galion des Brumes. Le capitaine du galion echoue n'a jamais quitte son navire ; la mer
 * l'a garde et la brume le ramene sur le pont. Quatre phases (socle {@link DungeonBoss}).
 * <ul>
 *   <li>Coup d'ancre (au contact) : hisse l'ancre et l'abat devant lui ; le pont se fend sous l'eclaboussure.</li>
 *   <li>Moulinet de chaine (au contact) : fait tournoyer l'ancre autour de lui et repousse loin.</li>
 *   <li>Ancre lancee (5-20 blocs) : lance l'ancre au bout de sa chaine ; elle accroche la premiere cible et la ramene a lui.</li>
 *   <li>Bordee fantome : leve sa lanterne ; les canons du vaisseau fantome pilonnent des cercles (un sous chaque joueur) et un
 *       tir de barrage balaie le pont.</li>
 *   <li>Lame de fond (phase 2) : abat l'ancre a deux mains ; une vague balaie tout le pont (la sauter) et laisse des flaques
 *       noires qui blessent et ralentissent.</li>
 *   <li>Brume du naufrage (phase 2) : se dissout dans la brume et reparait sur le flanc de sa cible, crochet en avant.</li>
 *   <li>Appel des noyes (phase 3 et 4, a l'entree de chaque phase) : les cloches de brume surgissent du pont ; tant qu'elles
 *       se taisent il est protege (barre « PROTEGE »). Une cloche ne se casse pas : on la sonne en restant dans son cercle (la
 *       jauge recule si le cercle reste vide), pendant que la maree monte et que les boulets visent les sonneurs. Toutes
 *       sonnees a temps : il chancelle (degats doubles) ; sinon le galion sombre et une enorme lame balaie le pont.</li>
 * </ul>
 */
public class MorvranEntity extends DungeonBoss {
    public static final float RENDER_SCALE = 0.5F;
    /** Couleurs : lueur des noyes, ecume, brume, bois noye, laiton. */
    public static final int GHOST = 0x5CDCDA, PALE = 0xB4FFF6, DEEP = 0x0D7A80, MIST = 0x9FB4B2, WOOD = 0x4E3C2A, BRASS = 0xBF9533;
    private static final AnimSet ANIMS = new AnimSet(MorvranAnims.LENGTH_TICKS, MorvranAnims.STRIKE_TICKS, MorvranAnims.LOOPING,
            MorvranAnims.HOLD, MorvranAnims.ANCRE, MorvranAnims.MORT, MorvranAnims.EVEIL);
    private static final Map<String, String> LABELS = Map.of("ancre", "Coup d'ancre", "chaine", "Moulinet de chaîne",
            "harpon", "Ancre lancée", "bordee", "Bordée fantôme", "lame", "Lame de fond", "brume", "Brume du naufrage",
            "cloche", "Appel des noyés");
    /** Duree laissee pour sonner les cloches avant le naufrage ; secondes de presence pour sonner une cloche ; rayon du cercle. */
    public static final int CALL_TICKS = 20 * 30, RING_SECONDS = 6;
    public static final double RING_RADIUS = 2.8;
    private final List<DungeonWeakPoint> bells = new ArrayList<>();
    private int callStart = -1;
    private @Nullable DungeonShotEntity anchorShot;

    public MorvranEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "morvran");
    }

    @Override
    protected AnimSet animSet() {
        return ANIMS;
    }

    @Override
    protected int hurtAnim() {
        return MorvranAnims.DEGATS;
    }

    @Override
    public @Nullable String moveLabel(String id) {
        return LABELS.get(id);
    }

    // ------------------------------------------------------------------------------------------ points du corps (monde)

    /** Poing droit qui tient l'ancre. */
    public Vec3 hand(float partial) {
        return local(partial, 0.35, 1.0, 1.45);
    }

    /** Lanterne pendue au crochet. */
    public Vec3 lantern(float partial) {
        return local(partial, 0.75, -1.0, 0.75);
    }

    /** Poitrail creve (lueur des noyes). */
    public Vec3 chest(float partial) {
        return local(partial, 0.55, 0, 2.3);
    }

    public Vec3 mouth(float partial) {
        return local(partial, 0.8, 0, 3.05);
    }

    private Vec3 front(double dist) {
        return position().add(facing().scale(dist));
    }

    private static void splash(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(ParticleTypes.SPLASH, at.x, at.y + 0.2, at.z, n * 3, spread, 0.15, spread, 0.3);
        level.sendParticles(ParticleTypes.BUBBLE_POP, at.x, at.y + 0.3, at.z, n, spread * 0.8, 0.2, spread * 0.8, 0.05);
        level.sendParticles(p(DUST, MIST), at.x, at.y + 0.3, at.z, n, spread, 0.2, spread, 0.03);
    }

    // ------------------------------------------------------------------------------------------ entree en scene

    /** Remonte des flots : l'eau noire bouillonne, la brume monte, il emerge, leve sa lanterne, rugit et abat l'ancre. */
    @Override
    protected void onSpawnAnim(ServerLevel level) {
        int strike = MorvranAnims.STRIKE_TICKS[MorvranAnims.EVEIL];
        sound(DungeonBossRegistry.SND_GAL_WAKE.get(), 2.4F);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.GAL_FLAQUE, position(), 4.2F, strike + 70, 0, 0);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.GAL_BRUME, position(), 6.0F, strike + 40, 0, 0);
        for (int k = 0; k < 8; k++) {
            int kk = k;
            Scheduler.later(level, 2 + k * 5, () -> {
                if (!isAlive()) return;
                Vec3 c = position();
                level.sendParticles(ParticleTypes.BUBBLE_COLUMN_UP, c.x, c.y + 0.1, c.z, 10 + kk * 2, 1.4, 0.1, 1.4, 0.1);
                level.sendParticles(ParticleTypes.SPLASH, c.x, c.y + 0.2, c.z, 16, 1.6, 0.1, 1.6, 0.2);
                level.sendParticles(p(GLINT, GHOST), c.x, c.y + 0.4 + kk * 0.35, c.z, 3, 0.8, 0.3, 0.8, 0.02);
            });
        }
        Scheduler.later(level, 40, () -> {
            if (!isAlive()) return;
            Vec3 l = lantern(1.0F);
            level.sendParticles(p(GLINT, PALE), l.x, l.y + 2.0, l.z, 14, 0.3, 0.3, 0.3, 0.05);
        });
        Scheduler.later(level, strike - 5, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_GAL_ROAR.get(), 2.8F);
        });
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            Vec3 at = front(2.6);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.GAL_FRACAS, at, 3.0F, 70, 0, 0);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.GAL_VAGUE, position(), 11.0F, 26, 18, 0);
            sound(DungeonBossRegistry.SND_GAL_ANCHOR.get(), 2.4F);
            splash(level, at, 16, 1.4);
            level.sendParticles(p(SHARD, WOOD), at.x, at.y + 0.3, at.z, 16, 0.8, 0.1, 0.8, 0.2);
        });
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void defineMoves(List<Move> out) {
        move(out, "ancre", MorvranAnims.ANCRE, 60, 1, 0, 5.5, this::ancre);
        move(out, "chaine", MorvranAnims.CHAINE, 160, 1, 0, 6.5, this::chaine);
        move(out, "harpon", MorvranAnims.HARPON, 140, 1, 5, 20, this::harpon);
        move(out, "bordee", MorvranAnims.BORDEE, 220, 1, 0, 30, this::bordee);
        move(out, "lame", MorvranAnims.LAME, 200, 2, 0, 28, this::lame);
        move(out, "brume", MorvranAnims.BRUME, 260, 2, 4, 24, this::brume);
        move(out, "cloche", MorvranAnims.CLOCHE, 900, 3, 0, 40, this::cloche);
    }

    private void ancre(ServerLevel level) {
        int strike = MorvranAnims.STRIKE_TICKS[MorvranAnims.ANCRE];
        Vec3 at = front(3.0);
        telegraph(level, at, 2.8, GHOST, strike);
        Scheduler.later(level, strike - 5, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_GAL_CHAIN.get(), 1.4F);
        });
        playThen(level, MorvranAnims.ANCRE, () -> {
            Vec3 c = front(3.0);
            sound(DungeonBossRegistry.SND_GAL_ANCHOR.get(), 2.2F);
            hitCircle(c, 2.8, 1.4 * damageMultiplier(), e -> knock(e, 0.4, 0.45));
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.GAL_FRACAS, c, 2.8F, 60, 0, 0);
            splash(level, c, 12, 1.0);
            level.sendParticles(p(SHARD, WOOD), c.x, c.y + 0.3, c.z, 14, 0.7, 0.1, 0.7, 0.2);
        });
    }

    private void chaine(ServerLevel level) {
        int strike = MorvranAnims.STRIKE_TICKS[MorvranAnims.CHAINE];
        telegraph(level, position(), 6.5, GHOST, strike);
        Scheduler.later(level, 6, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_GAL_CHAIN.get(), 2.2F);
        });
        playThen(level, MorvranAnims.CHAINE, () -> {
            fx(level, FxKind.SPIN_ARC, position().add(0, 1.0, 0), 6.5, GHOST, 12);
            hitCircle(position(), 6.5, 1.1 * damageMultiplier(), e -> knock(e, 1.6, 0.45));
            for (int i = 0; i < 18; i++) {
                double a = i * Math.PI / 9;
                level.sendParticles(ParticleTypes.SPLASH, getX() + Math.cos(a) * 5.5, getY() + 0.3, getZ() + Math.sin(a) * 5.5, 3, 0.3, 0.05, 0.3, 0.1);
            }
            level.sendParticles(p(GLINT, GHOST), getX(), getY() + 1.2, getZ(), 14, 3.5, 0.3, 3.5, 0.02);
        });
    }

    private void harpon(ServerLevel level) {
        int strike = MorvranAnims.STRIKE_TICKS[MorvranAnims.HARPON];
        Vec3 dir = dirTo(aim());
        telegraphLine(level, dir, 18, GHOST, strike);
        playThen(level, MorvranAnims.HARPON, () -> {
            sound(DungeonBossRegistry.SND_GAL_THROW.get(), 2.2F);
            Vec3 from = hand(1.0F).add(0, 0.2, 0);
            Vec3 to = aim().add(0, 0.9, 0).subtract(from).normalize();
            anchorShot = DungeonShotEntity.fire(level, this, DungeonShotEntity.ANCHOR, from, to.scale(1.5), 0.9 * damageMultiplier(), 0.0F, 60)
                    .boomerang(12, 1.25, true);
        });
    }

    @Override
    public @Nullable Vec3 shotHome(DungeonShotEntity shot) {
        return isAlive() ? hand(1.0F) : null;
    }

    @Override
    public void shotTurn(ServerLevel level, DungeonShotEntity shot) {
        soundAt(shot.position(), DungeonBossRegistry.SND_GAL_ANCHOR_BACK.get(), 1.8F, 0.95F);
    }

    @Override
    public void shotReturned(ServerLevel level, DungeonShotEntity shot, @Nullable LivingEntity hooked) {
        anchorShot = null;
        sound(DungeonBossRegistry.SND_GAL_CHAIN.get(), 1.2F);
        if (hooked != null && hooked.isAlive()) {                         // la prise est jetee a ses pieds
            Vec3 at = hooked.position();
            splash(level, at, 8, 0.6);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.GAL_FRACAS, at, 1.8F, 40, 0, 0);
        }
    }

    private void bordee(ServerLevel level) {
        int strike = MorvranAnims.STRIKE_TICKS[MorvranAnims.BORDEE];
        Scheduler.later(level, strike - 8, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_GAL_BROADSIDE.get(), 2.6F);
        });
        playThen(level, MorvranAnims.BORDEE, () -> {
            Vec3 l = lantern(1.0F);
            level.sendParticles(p(GLINT, PALE), l.x, l.y + 1.5, l.z, 20, 0.4, 0.4, 0.4, 0.08);
            List<Vec3> spots = new ArrayList<>();
            for (ServerPlayer pl : foes(level, 32)) spots.add(pl.position());
            if (spots.isEmpty()) spots.add(aim());
            for (int i = 0; i < 2 + combatPhase(); i++) spots.add(randomSpot(4));
            for (int i = 0; i < spots.size(); i++) cannonball(level, spots.get(i), 30 + 6 * i);
            // tir de barrage : une ligne de boulets qui traverse le pont
            Vec3 c = aim();
            double a = random.nextDouble() * Math.PI;
            Vec3 d = new Vec3(Math.cos(a), 0, Math.sin(a));
            int n = 5 + combatPhase();
            for (int i = 0; i < n; i++) cannonball(level, c.add(d.scale((i - (n - 1) / 2.0) * 3.2)), 46 + 4 * i);
        });
    }

    /** Boulet du vaisseau fantome : la detonation au loin, le sifflement, l'impact sur le cercle annonce. */
    private void cannonball(ServerLevel level, Vec3 at, int delay) {
        hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.GAL_BOULET, at, 2.3F, delay + 30, delay, 1.1).effects(0.55, 0);
        Scheduler.later(level, Math.max(1, delay - 22), () -> {
            if (!isAlive()) return;
            Vec3 far = position().add(new Vec3(at.x - getX(), 0, at.z - getZ()).normalize().scale(-18)).add(0, 8, 0);
            soundAt(far, DungeonBossRegistry.SND_GAL_CANNON.get(), 2.6F, 0.9F + random.nextFloat() * 0.2F);
        });
    }

    private void lame(ServerLevel level) {
        int strike = MorvranAnims.STRIKE_TICKS[MorvranAnims.LAME];
        Scheduler.later(level, strike - 6, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_GAL_ROAR.get(), 1.8F);
        });
        playThen(level, MorvranAnims.LAME, () -> {
            Vec3 at = front(2.4);
            sound(DungeonBossRegistry.SND_GAL_ANCHOR.get(), 2.4F);
            sound(DungeonBossRegistry.SND_GAL_SWELL.get(), 2.6F);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.GAL_FRACAS, at, 3.2F, 70, 0, 0);
            hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.GAL_VAGUE, position(), 16.0F, 44, 32, 1.0).effects(0.6, 30);
            splash(level, at, 20, 1.6);
            int pools = 2 + combatPhase();
            for (int i = 0; i < pools; i++) {
                Vec3 s = randomSpot(5);
                hazard(level, DungeonHazardEntity.POOL, DungeonHazardEntity.GAL_FLAQUE, s, 2.4F, 200, 30 + i * 4, 0.25);
            }
        });
    }

    private void brume(ServerLevel level) {
        int strike = MorvranAnims.STRIKE_TICKS[MorvranAnims.BRUME];
        sound(DungeonBossRegistry.SND_GAL_MIST.get(), 2.2F);
        immobile(MorvranAnims.LENGTH_TICKS[MorvranAnims.BRUME] + 30);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.GAL_BRUME, position(), 3.4F, 60, 0, 0);
        playThen(level, MorvranAnims.BRUME, () -> {
            setInvisible(true);
            level.sendParticles(p(DUST, MIST), getX(), getY() + 1.5, getZ(), 40, 1.0, 1.4, 1.0, 0.04);
            Scheduler.later(level, 16, () -> {
                if (!isAlive()) return;
                Vec3 t = aim();
                Vec3 to = new Vec3(t.x - getX(), 0, t.z - getZ());
                Vec3 side = to.lengthSqr() < 1e-4 ? new Vec3(1, 0, 0) : new Vec3(-to.z, 0, to.x).normalize();
                if (random.nextBoolean()) side = side.scale(-1);
                Vec3 spot = ground(level, t.add(side.scale(3.0)));
                hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.GAL_BRUME, spot, 3.0F, 50, 0, 0);
                teleportTo(spot.x, spot.y, spot.z);
                float yaw = (float) (Mth.atan2(t.z - spot.z, t.x - spot.x) * Mth.RAD_TO_DEG) - 90.0F;
                setYRot(yaw);
                setYBodyRot(yaw);
                setYHeadRot(yaw);
                setInvisible(false);
                sound(DungeonBossRegistry.SND_GAL_MIST.get(), 1.6F);
                int s2 = MorvranAnims.STRIKE_TICKS[MorvranAnims.CROCHET];
                Scheduler.later(level, s2 - 4, () -> {
                    if (isAlive()) sound(DungeonBossRegistry.SND_GAL_HOOK.get(), 2.0F);
                });
                telegraphCone(level, 4.6, 70, s2, p(SPARK, GHOST));
                playThen(level, MorvranAnims.CROCHET, () -> {
                    hitCone(facing(), 4.6, 70, 1.3 * damageMultiplier(), e -> knock(e, 0.7, 0.3));
                    Vec3 f = front(2.0).add(0, 1.4, 0);
                    level.sendParticles(p(GLINT, GHOST), f.x, f.y, f.z, 14, 1.2, 0.4, 1.2, 0.04);
                });
            });
        });
    }

    private void cloche(ServerLevel level) {
        if (callStart >= 0) return;
        immobile(MorvranAnims.LENGTH_TICKS[MorvranAnims.CLOCHE]);
        Scheduler.later(level, 6, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_GAL_ROAR.get(), 2.4F);
        });
        playThen(level, MorvranAnims.CLOCHE, () -> startCall(level));
    }

    private void startCall(ServerLevel level) {
        callStart = tickCount;
        setBarShield(true);
        warn(level, "Morvran appelle ses noyés ! Restez près des cloches pour les sonner !");
        sound(DungeonBossRegistry.SND_GAL_BELL.get(), 2.6F);
        Vec3 home = hasHome() ? Vec3.atBottomCenterOf(getHomePosition()) : position();
        int n = combatPhase() >= 4 ? 4 : 3;
        double a0 = random.nextDouble() * Math.PI * 2;
        for (int i = 0; i < n; i++) {
            double a = a0 + i * Math.PI * 2 / n;
            Vec3 at = ground(level, new Vec3(home.x + Math.cos(a) * 9.0, getY(), home.z + Math.sin(a) * 9.0));
            DungeonWeakPoint wp = new DungeonWeakPoint(DungeonBossRegistry.WEAK_POINT_BELL.get(), level);
            wp.setup(this, DungeonWeakPoint.MIST_BELL, RING_SECONDS);
            wp.setGuarded(true);                                          // on ne la frappe pas : on la sonne en restant pres d'elle
            wp.setPos(at.x, at.y, at.z);
            wp.setYRot((float) (a * Mth.RAD_TO_DEG) + 90.0F);
            level.addFreshEntity(wp);
            bells.add(wp);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.GAL_FLAQUE, at, (float) RING_RADIUS, CALL_TICKS, 0, 0);
            int k = i;
            Scheduler.later(level, 4 + k * 5, () -> {
                soundAt(at, DungeonBossRegistry.SND_GAL_BELL.get(), 1.6F, 0.85F + k * 0.08F);
                splash(level, at, 10, 0.7);
            });
        }
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.GAL_BRUME, position(), 8.0F, 80, 0, 0);
    }

    /** Pendant l'appel : liens de lueur vers les cloches, maree qui monte, fin du temps imparti. */
    @Override
    protected void bossTick(ServerLevel level) {
        if (callStart < 0) return;
        int t = tickCount - callStart;
        bells.removeIf(w -> w.isRemoved() || w.broken());
        if (t % 3 == 0) {
            Vec3 c = chest(1.0F);
            for (DungeonWeakPoint w : bells) {
                Vec3 top = w.position().add(0, 1.6, 0);
                double k = random.nextDouble();
                Vec3 q = c.lerp(top, k).add(0, Math.sin(k * Math.PI) * 1.0, 0);
                level.sendParticles(p(GLINT, GHOST), q.x, q.y, q.z, 1, 0.05, 0.05, 0.05, 0.0);
            }
        }
        if (t > 20 && t % 20 == 0) {                                     // une seconde de plus pres d'une cloche : elle sonne plus fort
            List<net.minecraft.world.entity.LivingEntity> who = actors(level, 40);
            for (DungeonWeakPoint w : List.copyOf(bells)) {
                net.minecraft.world.entity.LivingEntity ringer = null;
                for (net.minecraft.world.entity.LivingEntity e : who) {
                    double dx = e.getX() - w.getX(), dz = e.getZ() - w.getZ();
                    if (dx * dx + dz * dz <= RING_RADIUS * RING_RADIUS) ringer = e;
                }
                Vec3 c = w.position().add(0, 1.4, 0);
                if (ringer != null) {
                    w.progress(level, ringer instanceof ServerPlayer sp ? sp : null, 1);
                    level.playSound(null, c.x, c.y, c.z, SoundEvents.BELL_BLOCK, SoundSource.HOSTILE, 1.4F, 0.5F + w.damageFraction() * 0.5F);
                    level.sendParticles(p(GLINT, PALE), c.x, c.y, c.z, 6 + (int) (w.damageFraction() * 14), 0.4, 0.6, 0.4, 0.04);
                    if (w.broken()) bellRung(level, w);
                } else if (t % 40 == 0 && w.hits() > 0) {                 // personne : la brume reprend la cloche
                    w.progress(level, null, -1);
                    level.sendParticles(p(DUST, MIST), c.x, c.y - 0.6, c.z, 12, 0.6, 0.3, 0.6, 0.02);
                }
            }
            if (callStart < 0) return;
        }
        if (t > 40 && t % 80 == 0 && !busy()) {                          // la maree monte : flaques sous les joueurs, boulets sur les sonneurs
            sound(DungeonBossRegistry.SND_GAL_BELL.get(), 1.5F);
            for (net.minecraft.world.entity.LivingEntity pl : actors(level, 32)) {
                hazard(level, DungeonHazardEntity.POOL, DungeonHazardEntity.GAL_FLAQUE, pl.position(), 2.2F, 160, 24, 0.25);
                cannonball(level, pl.position().add(random.nextGaussian() * 1.5, 0, random.nextGaussian() * 1.5), 34);
            }
            for (DungeonWeakPoint w : bells) cannonball(level, w.position().add(random.nextGaussian() * 2.5, 0, random.nextGaussian() * 2.5), 40);
        }
        if (t >= CALL_TICKS) naufrage(level);
    }

    /** Temps ecoule : le galion sombre, une lame enorme balaie tout le pont (on la saute), les cloches se taisent. */
    private void naufrage(ServerLevel level) {
        warn(level, "Le galion sombre !");
        sound(DungeonBossRegistry.SND_GAL_SWELL.get(), 3.0F);
        sound(DungeonBossRegistry.SND_GAL_ROAR.get(), 3.0F);
        playAnim(MorvranAnims.LAME);
        hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.GAL_VAGUE, position(), 24.0F, 50, 34, 2.2).effects(0.8, 40);
        for (DungeonWeakPoint w : List.copyOf(bells)) w.shatter(level);
        endCall();
    }

    private void endCall() {
        callStart = -1;
        bells.clear();
        setBarShield(false);
    }

    @Override
    public void weakPointHit(ServerLevel level, DungeonWeakPoint wp, ServerPlayer by) {
        Vec3 c = wp.position().add(0, 1.4, 0);
        level.sendParticles(p(GLINT, GHOST), c.x, c.y, c.z, 6, 0.3, 0.4, 0.3, 0.05);
        level.sendParticles(p(SPARK, PALE), c.x, c.y, c.z, 4, 0.3, 0.4, 0.3, 0.02);
        level.playSound(null, c.x, c.y, c.z, SoundEvents.BELL_BLOCK, SoundSource.HOSTILE, 1.3F, 0.55F + wp.damageFraction() * 0.4F);
    }

    @Override
    public void weakPointBroken(ServerLevel level, DungeonWeakPoint wp, @Nullable ServerPlayer by) {
        Vec3 c = wp.position().add(0, 1.2, 0);
        soundAt(c, DungeonBossRegistry.SND_GAL_BELL_BREAK.get(), 2.2F, 1.0F);
        level.sendParticles(p(SHARD, 0x5A7A4E), c.x, c.y, c.z, 24, 0.5, 0.6, 0.5, 0.25);
        level.sendParticles(p(SHARD, WOOD), c.x, c.y - 0.6, c.z, 14, 0.5, 0.5, 0.5, 0.2);
        level.sendParticles(p(GLINT, PALE), c.x, c.y, c.z, 16, 0.4, 0.8, 0.4, 0.06);
    }

    /** Une cloche a sonne jusqu'au bout : elle sombre dans la brume ; toutes : la brume se leve, il chancelle. */
    private void bellRung(ServerLevel level, DungeonWeakPoint wp) {
        bells.remove(wp);
        bells.removeIf(w -> w.isRemoved() || w.broken());
        Vec3 c = wp.position().add(0, 1.4, 0);
        level.playSound(null, c.x, c.y, c.z, SoundEvents.BELL_RESONATE, SoundSource.HOSTILE, 2.0F, 0.7F);
        if (!bells.isEmpty()) {
            int total = combatPhase() >= 4 ? 4 : 3;
            warn(level, "Une cloche sonne le glas des noyés ! (" + (total - bells.size()) + "/" + total + ")");
            return;
        }
        endCall();
        warn(level, "La brume se lève : Morvran chancelle !");
        sound(DungeonBossRegistry.SND_GAL_HURT.get(), 2.6F);
        playAnim(MorvranAnims.DEGATS);
        immobile(60);
        expose(120);
        Vec3 h = chest(1.0F);
        level.sendParticles(p(GLINT, GHOST), h.x, h.y, h.z, 40, 0.8, 1.0, 0.8, 0.1);
    }

    /** Vitrine : le figurant va sonner la cloche la plus proche (un pas dans son cercle). */
    @Override
    public @Nullable Vec3 actorSpot() {
        if (callStart < 0 || bells.isEmpty()) return null;
        DungeonWeakPoint best = null;
        for (DungeonWeakPoint w : bells) if (!w.broken() && (best == null || w.distanceToSqr(this) < best.distanceToSqr(this))) best = w;
        if (best == null) return null;
        Vec3 d = position().subtract(best.position()).multiply(1, 0, 1).normalize();
        return best.position().add(d.scale(1.6));
    }

    @Override
    public void hazardEvent(ServerLevel level, DungeonHazardEntity h, int event, int step) {
        Vec3 c = h.position();
        if (event == DungeonHazardEntity.EV_STRIKE && h.style() == DungeonHazardEntity.GAL_BOULET) {
            soundAt(c, DungeonBossRegistry.SND_GAL_BALL.get(), 1.9F, 0.9F + random.nextFloat() * 0.2F);
            splash(level, c, 10, 0.9);
            level.sendParticles(p(SHARD, WOOD), c.x, c.y + 0.4, c.z, 14, 0.6, 0.2, 0.6, 0.22);
            level.sendParticles(ParticleTypes.EXPLOSION, c.x, c.y + 0.4, c.z, 1, 0, 0, 0, 0);
        } else if (event == DungeonHazardEntity.EV_STRIKE && h.style() == DungeonHazardEntity.GAL_VAGUE && step % 8 == 0) {
            double r = h.radius() * Math.min(1.0, step / (double) Math.max(1, h.delay()));
            for (int i = 0; i < 10; i++) {
                double a = random.nextDouble() * Math.PI * 2;
                level.sendParticles(ParticleTypes.SPLASH, c.x + Math.cos(a) * r, c.y + 0.4, c.z + Math.sin(a) * r, 4, 0.2, 0.1, 0.2, 0.2);
            }
        } else if (event == DungeonHazardEntity.EV_PULSE && h.style() == DungeonHazardEntity.GAL_FLAQUE) {
            level.sendParticles(ParticleTypes.BUBBLE_POP, c.x, c.y + 0.1, c.z, 6, h.radius() * 0.5, 0.05, h.radius() * 0.5, 0.02);
        }
    }

    @Override
    public void shotHit(ServerLevel level, DungeonShotEntity shot, Vec3 at, @Nullable Entity direct) {
        soundAt(at, DungeonBossRegistry.SND_GAL_ANCHOR.get(), 1.4F, 1.1F);
        splash(level, at, 6, 0.4);
        level.sendParticles(p(SHARD, WOOD), at.x, at.y + 0.2, at.z, 8, 0.3, 0.2, 0.3, 0.18);
    }

    @Override
    protected void onPhaseChange(ServerLevel level, int phase) {
        super.onPhaseChange(level, phase);
        if (phase >= 3 && callStart < 0) Scheduler.later(level, 20, () -> {
            if (isAlive() && callStart < 0) forceMove(level, "cloche");
        });
    }

    // ------------------------------------------------------------------------------------------ reactions, sons

    /** Pendant l'appel, la lueur des noyes absorbe tout (tinte, etincelle). */
    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        if (callStart >= 0 && !source.is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY)) {
            Vec3 at = source.getSourcePosition() != null ? source.getSourcePosition() : position().add(0, 2, 0);
            Vec3 c = position().add(0, 2.0, 0).lerp(at, 0.3);
            level.sendParticles(p(SPARK, PALE), c.x, c.y, c.z, 6, 0.3, 0.3, 0.3, 0.04);
            if (tickCount % 4 == 0) level.playSound(null, c.x, c.y, c.z, SoundEvents.BELL_RESONATE, SoundSource.HOSTILE, 0.8F, 1.6F);
            return false;
        }
        return super.hurtServer(level, source, amount);
    }

    @Override
    public void die(DamageSource source) {
        if (level() instanceof ServerLevel sl) {
            for (DungeonWeakPoint w : List.copyOf(bells)) w.shatter(sl);
            hazard(sl, DungeonHazardEntity.VISUAL, DungeonHazardEntity.GAL_FLAQUE, position(), 3.6F, 140, 0, 0);
            hazard(sl, DungeonHazardEntity.VISUAL, DungeonHazardEntity.GAL_BRUME, position(), 5.0F, 120, 0, 0);
        }
        if (anchorShot != null) anchorShot.discard();
        endCall();
        setInvisible(false);
        super.die(source);
    }

    @Override
    public void tick() {
        super.tick();
        if (this.level().isClientSide()) DungeonBossFx.morvranTick(this);
    }

    /** Lueur des noyes levee (rendu : enveloppe). */
    public boolean calling() {
        return barShielded();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(DungeonBossRegistry.SND_GAL_STEP.get(), 1.0F, 0.9F + random.nextFloat() * 0.2F);
    }

    @Override
    protected @Nullable SoundEvent getAmbientSound() {
        return DungeonBossRegistry.SND_GAL_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 180;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return DungeonBossRegistry.SND_GAL_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return DungeonBossRegistry.SND_GAL_DEATH.get();
    }
}
