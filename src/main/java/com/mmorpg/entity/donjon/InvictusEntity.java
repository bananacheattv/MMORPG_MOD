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

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.DUST;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.GLINT;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.SHARD;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Invictus, le Champion Eternel : boss du Colisee des Champions (« le public est parti depuis des siecles, les jeux
 * continuent »). La statue de marbre du plus grand champion de l'arene a fini par combattre a sa place : murmillon colossal de
 * marbre veine, felures recousues d'or qui luit, casque a grille de bronze et cimier pourpre, manica de lamelles, glaive de fer
 * et grand scutum pourpre au lion d'or, fers brises aux poignets.
 * <ul>
 *   <li>Taille (au contact) : il arme le glaive derriere l'epaule et taille en grand arc devant lui.</li>
 *   <li>Bouclier : il se ramasse derriere le scutum puis charge en ligne droite (le sable se souleve sur sa trajectoire).</li>
 *   <li>Pilums : il pointe le glaive vers les gradins ; les legionnaires fantomes font pleuvoir leurs javelots sur les joueurs.</li>
 *   <li>Sable (phase 2) : le bord du scutum racle le sable et le projette en eventail devant lui (aveugle, ralentit).</li>
 *   <li>Lions (phase 2) : il frappe trois fois son bouclier ; les grilles s'ouvrent, des lions spectraux traversent l'arene.</li>
 *   <li>Saut (phase 3) : il bondit tres haut et retombe glaive plante sur un joueur (onde de sable).</li>
 *   <li>Les jeux (phases 2 a 4) : il salue la foule fantome des gradins, invulnerable : le spectacle commence. Il designe les
 *       joueurs l'un apres l'autre et une epreuve tombe sur eux (un glaive du ciel, un lion qui bondit). Celui qui l'esquive au
 *       dernier moment fait rugir la foule ; celui qui l'encaisse la fait huer et le champion se nourrit des huees (soin). Quand
 *       la foule est conquise (quatre esquives), elle baisse le pouce sur son ancien favori : il est expose. Si le spectacle
 *       dure trop, la foule scande son nom et il reprend des forces.</li>
 * </ul>
 */
public class InvictusEntity extends DungeonBoss {
    public static final float RENDER_SCALE = 0.72F;
    /** Couleurs : or de l'ichor, blanc du marbre, pourpre, sable, bleu des fantomes. */
    public static final int GOLD = 0xFFD860, MARBLE = 0xF0ECE4, PURPLE = 0xB84034, SAND = 0xC0A476, GHOST = 0xC4DCFF;
    private static final AnimSet ANIMS = new AnimSet(InvictusAnims.LENGTH_TICKS, InvictusAnims.STRIKE_TICKS, InvictusAnims.LOOPING,
            InvictusAnims.HOLD, InvictusAnims.TAILLE, InvictusAnims.MORT, InvictusAnims.EVEIL);
    private static final Map<String, String> LABELS = Map.of("taille", "Taille", "bouclier", "Charge du scutum", "pilums", "Pluie de pilums",
            "sable", "Sable aux yeux", "lions", "Lâcher de lions", "saut", "Bond du champion", "spectacle", "Les jeux du cirque");
    public static final int GAMES_TICKS = 20 * 55, FAVOR_NEEDED = 4;
    private int gamesStart = -1, favor, trials, nextTrial, trialTick = -100;
    private Vec3 center = Vec3.ZERO;
    private @Nullable DungeonHazardEntity crowd, meter, trial;
    private final Set<UUID> marked = new HashSet<>();
    /** Vitrine : place du figurant, et ou il plonge pour esquiver l'epreuve en cours. */
    private @Nullable Vec3 actorBase, dodgeTo;
    private int dodgeSide = 1;

    public InvictusEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "invictus");
    }

    @Override
    protected AnimSet animSet() {
        return ANIMS;
    }

    @Override
    protected int hurtAnim() {
        return InvictusAnims.DEGATS;
    }

    @Override
    public @Nullable String moveLabel(String id) {
        return LABELS.get(id);
    }

    // ------------------------------------------------------------------------------------------ points du corps (monde)

    /** Grille du casque (les yeux d'or). */
    public Vec3 visor(float partial) {
        return local(partial, 0.7, 0, 5.2);
    }

    /** Pointe du glaive (garde haute). */
    public Vec3 blade(float partial) {
        return local(partial, 2.1, 1.25, 2.6);
    }

    /** Scutum. */
    public Vec3 shield(float partial) {
        return local(partial, 0.8, -1.45, 2.4);
    }

    /** Poitrail de marbre. */
    public Vec3 chest(float partial) {
        return local(partial, 0.4, 0, 3.9);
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

    private void face(Vec3 at) {
        float yaw = yawOf(at.subtract(position()));
        setYRot(yaw);
        yBodyRot = yaw;
        yHeadRot = yaw;
    }

    static void sand(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(p(DUST, SAND), at.x, at.y, at.z, n, spread, spread * 0.5, spread, 0.12);
        level.sendParticles(p(SHARD, 0xA08458), at.x, at.y, at.z, Math.max(1, n / 3), spread * 0.6, spread * 0.3, spread * 0.6, 0.2);
    }

    static void ichor(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(p(GLINT, GOLD), at.x, at.y, at.z, n, spread, spread, spread, 0.04);
    }

    static void marble(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(p(SHARD, MARBLE), at.x, at.y, at.z, n, spread, spread, spread, 0.2);
        level.sendParticles(p(DUST, 0xD8D2C8), at.x, at.y, at.z, Math.max(1, n / 2), spread, spread, spread, 0.05);
    }

    /** Vitrine filmee (la cible est sous la camera) : bonds et charges raccourcis pour rester dans le cadre. */
    private boolean showcaseDummy() {
        return Boolean.getBoolean("mmorpg.donjon.frames") || getTarget() instanceof net.minecraft.world.entity.decoration.ArmorStand;
    }

    private boolean isActor(LivingEntity e) {
        return e.entityTags().contains(ACTOR_TAG);
    }

    // ------------------------------------------------------------------------------------------ entree en scene

    /** La statue agenouillee au centre du sable s'eveille : les felures d'or s'allument, il se releve, leve le glaive vers les
     *  gradins vides (la foule fantome apparait et acclame), frappe son bouclier et rugit. */
    @Override
    protected void onSpawnAnim(ServerLevel level) {
        int strike = InvictusAnims.STRIKE_TICKS[InvictusAnims.EVEIL];
        sound(DungeonBossRegistry.SND_INV_WAKE.get(), 2.8F);
        for (int k = 0; k < 6; k++) {
            int kk = k;
            Scheduler.later(level, 8 + k * 7, () -> {
                if (isAlive()) {
                    ichor(level, chest(1.0F).add(0, -0.6 + kk * 0.3, 0), 6, 0.6);
                    marble(level, position().add(0, 0.3, 0), 3, 0.8);
                }
            });
        }
        Scheduler.later(level, strike - 14, () -> {
            if (!isAlive()) return;
            sound(DungeonBossRegistry.SND_INV_HORN.get(), 2.8F);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.INV_FOULE, ground(level, home()), 17.0F, 90, 0, 0);
        });
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            sound(DungeonBossRegistry.SND_INV_SHIELD.get(), 2.6F);
            sound(DungeonBossRegistry.SND_INV_ROAR.get(), 3.0F);
            sound(DungeonBossRegistry.SND_INV_CROWD.get(), 2.8F);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.INV_SAUT, ground(level, position()), 5.0F, 34, 0, 0);
            sand(level, position().add(0, 0.3, 0), 30, 2.0);
            ichor(level, shield(1.0F), 16, 0.5);
        });
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void defineMoves(List<Move> out) {
        move(out, "taille", InvictusAnims.TAILLE, 70, 1, 0, 6.0, this::taille);
        move(out, "bouclier", InvictusAnims.BOUCLIER, 150, 1, 3, 16, this::bouclier);
        move(out, "pilums", InvictusAnims.PILUMS, 200, 1, 0, 26, this::pilums);
        move(out, "sable", InvictusAnims.SABLE, 200, 2, 0, 9, this::sable);
        move(out, "lions", InvictusAnims.LIONS, 260, 2, 0, 26, this::lions);
        move(out, "saut", InvictusAnims.SAUT, 260, 3, 4, 24, this::saut);
        move(out, "spectacle", InvictusAnims.ARENE, 900, 2, 0, 40, this::spectacle);
    }

    @Override
    protected double preferredDistance() {
        return 0;
    }

    /** Il arme le glaive loin derriere l'epaule et taille en grand arc devant lui. */
    private void taille(ServerLevel level) {
        int strike = InvictusAnims.STRIKE_TICKS[InvictusAnims.TAILLE];
        immobile(InvictusAnims.LENGTH_TICKS[InvictusAnims.TAILLE] + 4);
        hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.INV_TAILLE, front(3.2), 3.8F, strike + 16, strike, 1.4).facing(getYRot()).effects(0.7, 0);
        Scheduler.later(level, strike - 3, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_INV_SLASH.get(), 2.6F);
        });
        playAnim(InvictusAnims.TAILLE);
    }

    /** Il se ramasse derriere le scutum et charge : le sable se souleve sur toute sa trajectoire. */
    private void bouclier(ServerLevel level) {
        int strike = InvictusAnims.STRIKE_TICKS[InvictusAnims.BOUCLIER];
        LivingEntity t = getTarget();
        List<LivingEntity> who = actors(level, 24);
        if (t == null && !who.isEmpty()) t = who.get(0);
        if (t != null) face(t.position());
        if (showcaseDummy()) face(position().add(rotY(facing(), 75)));     // vitrine : il charge en travers du cadre
        float yaw = getYRot();
        Vec3 dir = rotY(new Vec3(0, 0, 1), yaw);
        immobile(InvictusAnims.LENGTH_TICKS[InvictusAnims.BOUCLIER] + 6);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.INV_CHARGE, ground(level, position()), showcaseDummy() ? 7.0F : 12.0F, strike + 26, strike, 0).facing(yaw);
        playAnim(InvictusAnims.BOUCLIER);
        Scheduler.later(level, strike - 2, () -> {
            if (!isAlive()) return;
            sound(DungeonBossRegistry.SND_INV_SHIELD.get(), 2.8F);
            dash(dir, showcaseDummy() ? 6 : 11, 1.05, 1.5);
        });
    }

    /** Il pointe le glaive vers les gradins : les legionnaires fantomes lancent leurs pilums sur les joueurs (trois chacun). */
    private void pilums(ServerLevel level) {
        int strike = InvictusAnims.STRIKE_TICKS[InvictusAnims.PILUMS];
        immobile(InvictusAnims.LENGTH_TICKS[InvictusAnims.PILUMS] + 6);
        sound(DungeonBossRegistry.SND_INV_CALL.get(), 2.6F);
        playAnim(InvictusAnims.PILUMS);
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            sound(DungeonBossRegistry.SND_INV_CROWD.get(), 2.0F);
            List<LivingEntity> who = actors(level, 26);
            List<Vec3> at = new ArrayList<>();
            for (LivingEntity e : who) at.add(e.position());
            if (at.isEmpty()) at.add(front(7));
            int n = combatPhase() >= 3 ? 4 : 3;
            for (int k = 0; k < 6; k++) {                                     // la volee couvre aussi le sable autour de lui
                Vec3 q = position().add(rotY(new Vec3(0, 0, 1), k * 60 + random.nextFloat() * 40).scale(3.5 + random.nextDouble() * 5.5));
                int d = 18 + random.nextInt(18);
                hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.INV_PILUM, ground(level, q), 1.5F, d + 30, d, 1.0).effects(0.2, 0);
            }
            for (Vec3 a : at) {
                for (int k = 0; k < n; k++) {
                    Vec3 q = k == 0 ? a : a.add(rotY(new Vec3(0, 0, 1), random.nextFloat() * 360).scale(1.5 + random.nextDouble() * 2.5));
                    int d = 20 + k * 7;
                    hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.INV_PILUM, ground(level, q), 1.5F, d + 30, d, 1.0).effects(0.2, 0);
                }
            }
        });
    }

    /** Il racle le sable du bord du scutum et le projette en eventail devant lui : aveugle et ralentit. */
    private void sable(ServerLevel level) {
        int strike = InvictusAnims.STRIKE_TICKS[InvictusAnims.SABLE];
        immobile(InvictusAnims.LENGTH_TICKS[InvictusAnims.SABLE] + 4);
        playAnim(InvictusAnims.SABLE);
        float yaw = getYRot();
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.INV_SABLE, ground(level, position()), 9.0F, strike + 30, strike, 0).facing(yaw);
        Scheduler.later(level, strike - 2, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_INV_SAND.get(), 2.6F);
        });
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            Vec3 f = rotY(new Vec3(0, 0, 1), yaw);
            for (LivingEntity e : actors(level, 11)) {
                Vec3 d = e.position().subtract(position()).multiply(1, 0, 1);
                double len = d.length();
                if (len > 9.5 || len < 0.1 || d.normalize().dot(f) < Math.cos(Math.toRadians(38)) || isActor(e)) continue;
                com.mmorpg.combat.RpgCombat.mobHit(this, e, 0.8 * damageMultiplier());
                e.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 50, 0), this);
                e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 60, 1), this);
            }
            sand(level, front(3).add(0, 0.8, 0), 40, 1.6);
        });
    }

    /** Il frappe trois fois son bouclier ; les grilles de l'arene s'ouvrent et des lions spectraux la traversent en bondissant. */
    private void lions(ServerLevel level) {
        int strike = InvictusAnims.STRIKE_TICKS[InvictusAnims.LIONS];
        immobile(InvictusAnims.LENGTH_TICKS[InvictusAnims.LIONS] + 10);
        playAnim(InvictusAnims.LIONS);
        for (int k = 0; k < 3; k++) {
            Scheduler.later(level, 5 + k * 5, () -> {
                if (isAlive()) soundAt(shield(1.0F), DungeonBossRegistry.SND_INV_HIT.get(), 2.2F, 1.1F);
            });
        }
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            sound(DungeonBossRegistry.SND_INV_GATES.get(), 2.8F);
            Vec3 c = home();
            List<LivingEntity> who = actors(level, 26);
            int n = combatPhase() >= 3 ? 5 : 3;
            for (int k = 0; k < n; k++) {
                Vec3 aim = !who.isEmpty() ? who.get(k % who.size()).position() : c.add(rotY(new Vec3(0, 0, 1), k * 60).scale(4));
                float gate = getYRot() + 180 + (k - (n - 1) / 2.0F) * 40 + random.nextFloat() * 10;
                Vec3 from = c.add(rotY(new Vec3(0, 0, 1), gate).scale(16));
                float yaw = yawOf(aim.subtract(from));
                int d = 16 + k * 8;
                hazard(level, DungeonHazardEntity.LINE, DungeonHazardEntity.INV_LION, ground(level, from), 30.0F, d + 34, d, 1.2).facing(yaw).effects(0.9, 20);
                Scheduler.later(level, d, () -> {
                    if (isAlive()) soundAt(from, DungeonBossRegistry.SND_INV_LION.get(), 2.6F, 0.9F + random.nextFloat() * 0.2F);
                });
            }
        });
    }

    /** Il bondit tres haut et retombe glaive plante sur un joueur : cratere et onde de sable. */
    private void saut(ServerLevel level) {
        int strike = InvictusAnims.STRIKE_TICKS[InvictusAnims.SAUT];
        List<LivingEntity> who = actors(level, 24);
        Vec3 at = who.isEmpty() ? front(7) : who.get(random.nextInt(who.size())).position();
        Vec3 off = at.subtract(position()).multiply(1, 0, 1);
        if (showcaseDummy()) at = position().add(rotY(off.lengthSqr() < 0.01 ? facing() : off.normalize(), -80).scale(6.5));   // vitrine : bond en travers du cadre
        else if (off.length() > 16) at = position().add(off.normalize().scale(16));
        Vec3 c = home();
        if (hasHome() && at.distanceTo(c) > getHomeRadius() - 3) at = c.add(at.subtract(c).normalize().scale(getHomeRadius() - 3));
        Vec3 land = ground(level, at);
        face(land);
        immobile(InvictusAnims.LENGTH_TICKS[InvictusAnims.SAUT] + 6);
        playAnim(InvictusAnims.SAUT);
        hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.INV_SAUT, land, 3.6F, strike + 40, strike, 1.7).effects(1.0, 30);
        Scheduler.later(level, strike - 8, () -> {
            if (!isAlive()) return;
            Vec3 dir = land.subtract(position()).multiply(1, 0, 1);
            Vec3 stop = dir.length() > 1.6 ? land.subtract(dir.normalize().scale(1.8)) : position();
            setPos(stop.x, land.y, stop.z);
        });
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            sound(DungeonBossRegistry.SND_INV_LAND.get(), 3.0F);
            hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.INV_CHARGE, land, 9.0F, 30, 16, 0.8).effects(0.5, 0);
            sand(level, land.add(0, 0.4, 0), 40, 1.8);
        });
    }

    // ------------------------------------------------------------------------------------------ les jeux du cirque

    private void spectacle(ServerLevel level) {
        if (gamesStart >= 0) return;
        immobile(InvictusAnims.LENGTH_TICKS[InvictusAnims.ARENE] * 2);
        sound(DungeonBossRegistry.SND_INV_HORN.get(), 3.0F);
        warn(level, "Les jeux commencent ! Esquivez ses épreuves pour retourner la foule contre lui !");
        playAnim(InvictusAnims.ARENE);
        Scheduler.later(level, 20, () -> {
            if (isAlive() && gamesStart < 0) startGames(level);
        });
    }

    private void startGames(ServerLevel level) {
        gamesStart = tickCount;
        center = home();
        favor = 0;
        trials = 0;
        trial = null;
        marked.clear();
        nextTrial = tickCount + 40;
        actorBase = center.add(3.0, 0, -6.0);
        dodgeTo = null;
        setBarShield(true);
        immobile(GAMES_TICKS + 60);
        setPos(center.x, center.y, center.z);
        playAnim(InvictusAnims.ARENE);
        if (crowd != null) crowd.discard();
        crowd = hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.INV_FOULE, ground(level, center), 17.0F, GAMES_TICKS + 40, 0, 0);
        showFavor(level);
        sound(DungeonBossRegistry.SND_INV_CROWD.get(), 3.0F);
    }

    /** Couronne de laurier au-dessus de lui : une feuille d'or s'allume a chaque esquive (nombre = lacet / 20). */
    private void showFavor(ServerLevel level) {
        if (meter != null) meter.discard();
        meter = hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.INV_FAVEUR, ground(level, center), 1.4F, GAMES_TICKS + 40, 0, 0);
        meter.facing(favor * 20.0F);
    }

    /** Il designe un joueur (le suivant), l'epreuve tombe sur chacun : glaive du ciel ou lion qui bondit. */
    private void startTrial(ServerLevel level) {
        List<LivingEntity> who = actors(level, 30);
        if (who.isEmpty()) {
            nextTrial = tickCount + 20;
            return;
        }
        LivingEntity first = who.get(trials % who.size());
        face(first.position());
        playAnim(InvictusAnims.DESIGNE);
        Scheduler.later(level, InvictusAnims.LENGTH_TICKS[InvictusAnims.DESIGNE], () -> {
            if (isAlive() && gamesStart >= 0) playAnim(InvictusAnims.ARENE);
        });
        int delay = combatPhase() >= 4 ? 24 : 30;
        int style = trials % 2 == 0 ? DungeonHazardEntity.INV_EPREUVE : DungeonHazardEntity.INV_EPREUVE_LION;
        marked.clear();
        Vec3 at = first.position();
        for (LivingEntity e : who) {
            DungeonHazardEntity h = hazard(level, DungeonHazardEntity.IMPACT, style, ground(level, e.position()), 2.6F, delay + 22, delay, 1.3);
            h.effects(0.6, 0);
            if (e == first) trial = h;
            marked.add(e.getUUID());
        }
        sound(DungeonBossRegistry.SND_INV_TRIAL.get(), 2.6F);
        trialTick = tickCount;
        trials++;
        // vitrine : le figurant encaisse la premiere epreuve, puis plonge sur le cote au dernier moment
        dodgeTo = null;
        if (trials > 1 && actorBase != null) {
            Vec3 radial = at.subtract(center).multiply(1, 0, 1);
            Vec3 side = radial.lengthSqr() < 0.01 ? new Vec3(1, 0, 0) : new Vec3(-radial.z, 0, radial.x).normalize();
            dodgeTo = at.add(side.scale(4.2 * dodgeSide));
            dodgeSide = -dodgeSide;
        }
        nextTrial = tickCount + delay + 34;
    }

    @Override
    public void hazardEvent(ServerLevel level, DungeonHazardEntity h, int event, int step) {
        Vec3 c = h.position();
        if (event != DungeonHazardEntity.EV_STRIKE) return;
        switch (h.style()) {
            case DungeonHazardEntity.INV_EPREUVE, DungeonHazardEntity.INV_EPREUVE_LION -> {
                sand(level, c.add(0, 0.4, 0), 20, 1.0);
                soundAt(c, h.style() == DungeonHazardEntity.INV_EPREUVE ? DungeonBossRegistry.SND_INV_LAND.get() : DungeonBossRegistry.SND_INV_LION.get(), 2.2F,
                        1.0F + random.nextFloat() * 0.15F);
                if (gamesStart >= 0) judge(level, h);
            }
            case DungeonHazardEntity.INV_TAILLE -> {
                sand(level, c.add(0, 0.4, 0), 14, 1.2);
                ichor(level, blade(1.0F), 8, 0.4);
            }
            case DungeonHazardEntity.INV_PILUM -> {
                if (random.nextInt(2) == 0) soundAt(c, DungeonBossRegistry.SND_INV_PILUM.get(), 2.0F, 0.9F + random.nextFloat() * 0.25F);
                sand(level, c.add(0, 0.3, 0), 8, 0.4);
            }
            case DungeonHazardEntity.INV_LION -> {
                if (step % 3 == 0) {
                    Vec3 q = h.linePoint(step);
                    level.sendParticles(p(GLINT, GHOST), q.x, q.y + 0.8, q.z, 3, 0.4, 0.4, 0.4, 0.02);
                    sand(level, q.add(0, 0.2, 0), 3, 0.4);
                }
            }
            case DungeonHazardEntity.INV_SAUT -> {
                level.sendParticles(ParticleTypes.EXPLOSION, c.x, c.y + 0.4, c.z, 1, 0, 0, 0, 0);
                marble(level, c.add(0, 0.5, 0), 10, 0.8);
            }
            default -> {
            }
        }
    }

    /** L'epreuve tombe : esquivee (la cible est sortie du cercle), la foule rugit ; encaissee, la foule hue et il se soigne. */
    private void judge(ServerLevel level, DungeonHazardEntity h) {
        boolean main = h == trial;
        List<LivingEntity> who = actors(level, 32);
        int dodged = 0, hit = 0;
        for (LivingEntity e : who) {
            if (!marked.contains(e.getUUID())) continue;
            Vec3 c = h.position();
            double dist = Math.hypot(e.getX() - c.x, e.getZ() - c.z);
            boolean mine = isActor(e) || who.size() == 1 || dist < h.radius() + 6;
            if (!mine) continue;
            marked.remove(e.getUUID());
            if (dist <= h.radius() + e.getBbWidth() / 2) {
                hit++;
                hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.INV_HUEE, ground(level, e.position()), 2.0F, 36, 0, 0);
            } else {
                dodged++;
                hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.INV_ACCLAME, ground(level, e.position()), 2.2F, 36, 0, 0);
            }
        }
        if (main && dodgeTo != null) {
            actorBase = dodgeTo;
            dodgeTo = null;
        }
        if (hit > 0) {
            sound(DungeonBossRegistry.SND_INV_BOO.get(), 3.0F);
            heal(getMaxHealth() * 0.03F * hit);
            ichor(level, chest(1.0F), 16, 0.6);
            warn(level, "La foule hue : le champion se nourrit de votre échec !");
        }
        if (dodged > 0) {
            favor += dodged;
            sound(DungeonBossRegistry.SND_INV_CROWD.get(), 3.0F);
            showFavor(level);
            if (favor >= FAVOR_NEEDED) {
                crowdTurns(level);
                return;
            }
            warn(level, "La foule rugit (" + favor + "/" + FAVOR_NEEDED + ") !");
        }
    }

    /** La foule est conquise : elle baisse le pouce sur son ancien favori, ses felures d'or s'eteignent, il est expose. */
    private void crowdTurns(ServerLevel level) {
        endGames();
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.INV_POUCE, ground(level, position()), 3.0F, 70, 0, 0);
        sound(DungeonBossRegistry.SND_INV_THUMB.get(), 3.0F);
        sound(DungeonBossRegistry.SND_INV_CRY.get(), 2.8F);
        warn(level, "La foule baisse le pouce : Invictus est exposé !");
        Vec3 c = chest(1.0F);
        marble(level, c, 30, 1.0);
        ichor(level, c, 20, 0.8);
        playAnim(InvictusAnims.DEGATS);
        immobile(60);
        expose(140);
    }

    /** Le spectacle dure trop : la foule scande son nom, il reprend des forces et souleve une onde de sable. */
    private void crowdCheers(ServerLevel level) {
        warn(level, "La foule scande le nom d'Invictus !");
        sound(DungeonBossRegistry.SND_INV_CROWD.get(), 3.0F);
        sound(DungeonBossRegistry.SND_INV_ROAR.get(), 3.0F);
        hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.INV_CHARGE, ground(level, position()), 22.0F, 50, 34, 2.0).effects(0.8, 40);
        heal(getMaxHealth() * 0.08F);
        endGames();
    }

    private void endGames() {
        gamesStart = -1;
        if (crowd != null) crowd.discard();
        if (meter != null) meter.discard();
        crowd = null;
        meter = null;
        trial = null;
        marked.clear();
        dodgeTo = null;
        setBarShield(false);
        release();
        stopAnim(InvictusAnims.ARENE);
    }

    @Override
    protected void bossTick(ServerLevel level) {
        if (gamesStart < 0) return;
        int t = tickCount - gamesStart;
        setPos(center.x, center.y, center.z);
        setDeltaMovement(Vec3.ZERO);
        if (tickCount >= nextTrial) startTrial(level);
        if (t % 70 == 0) sound(DungeonBossRegistry.SND_INV_AMBIENT.get(), 1.8F);
        if (t >= GAMES_TICKS) crowdCheers(level);
    }

    /** Vitrine : le figurant attend devant lui, encaisse la premiere epreuve puis plonge sur le cote au dernier moment. */
    @Override
    public @Nullable Vec3 actorSpot() {
        if (gamesStart < 0) return null;
        if (dodgeTo != null && tickCount - trialTick > 12) return dodgeTo;
        return actorBase;
    }

    @Override
    protected void onPhaseChange(ServerLevel level, int phase) {
        super.onPhaseChange(level, phase);
        if (phase >= 2 && gamesStart < 0) Scheduler.later(level, 20, () -> {
            if (isAlive() && gamesStart < 0) forceMove(level, "spectacle");
        });
    }

    // ------------------------------------------------------------------------------------------ reactions, sons

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        if (gamesStart >= 0 && !source.is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY)) {
            Entity src = source.getEntity();
            if (src instanceof ServerPlayer && tickCount % 10 == 0)
                level.playSound(null, getX(), getY() + 2, getZ(), net.minecraft.sounds.SoundEvents.SHIELD_BLOCK.value(), net.minecraft.sounds.SoundSource.HOSTILE,
                        1.0F, 0.6F);
            return false;
        }
        boolean hurt = super.hurtServer(level, source, amount);
        if (hurt && random.nextInt(3) == 0) marble(level, chest(1.0F), 4, 0.6);
        return hurt;
    }

    @Override
    public void die(DamageSource source) {
        if (level() instanceof ServerLevel sl) {
            marble(sl, chest(1.0F), 40, 1.2);
            ichor(sl, chest(1.0F), 30, 1.0);
            hazard(sl, DungeonHazardEntity.VISUAL, DungeonHazardEntity.INV_FOULE, ground(sl, home()), 17.0F, 90, 0, 0);
            sl.playSound(null, getX(), getY() + 2, getZ(), DungeonBossRegistry.SND_INV_CROWD.get(), net.minecraft.sounds.SoundSource.HOSTILE, 3.0F, 0.9F);
        }
        endGames();
        super.die(source);
    }

    @Override
    public void tick() {
        super.tick();
        if (this.level().isClientSide()) DungeonBossFx.invictusTick(this);
    }

    public boolean inGames() {
        return barShielded();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(DungeonBossRegistry.SND_INV_STEP.get(), 0.8F, 0.9F + random.nextFloat() * 0.2F);
    }

    @Override
    protected @Nullable SoundEvent getAmbientSound() {
        return DungeonBossRegistry.SND_INV_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 200;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return random.nextInt(3) == 0 ? DungeonBossRegistry.SND_INV_CRY.get() : DungeonBossRegistry.SND_INV_HIT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return DungeonBossRegistry.SND_INV_DEATH.get();
    }
}
