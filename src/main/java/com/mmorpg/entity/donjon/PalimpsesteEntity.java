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
import java.util.List;
import java.util.Map;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.DUST;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.GLINT;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.SHARD;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Palimpseste, le Grimoire Devoreur : boss de la Bibliotheque Arcanique (« les livres s'y lisent entre eux et n'aiment pas les
 * visiteurs »). Le plus vieux grimoire de la bibliotheque a lu tous les autres et s'en est fait un corps : il flotte sur un
 * tourbillon de pages arrachees, le tronc fait d'une pile de trois enormes livres relies de cuir, ceinture de chaines et
 * cadenas d'or ; sa tete est le grimoire lui-meme, ouvert comme une gueule a crocs de pages, un grand oeil arcanique serti d'or
 * dresse sur le plat, trois chandelles a flamme bleue. Plume geante en guise de lame, livre de sorts dans l'autre main.
 * <ul>
 *   <li>Claque (au contact) : la gueule s'ouvre grand et s'abat devant lui en se refermant.</li>
 *   <li>Pages : il balaie l'air de son livre de sorts : un eventail de pages tranchantes file au ras du sol.</li>
 *   <li>Encre : il bave l'encre et plante sa plume : une flaque d'encre s'etale sous chaque joueur (ralentit, blesse).</li>
 *   <li>Runes (phase 2) : il ecrit dans l'air ; des cercles de runes s'inscrivent sous les joueurs, l'un apres l'autre, et
 *       explosent : il faut bouger sans cesse.</li>
 *   <li>Rayonnages (phase 2) : il leve les bras vers la voute : des livres tombent des rayonnages (ombres au sol).</li>
 *   <li>Tempete (phase 3) : il tourne sur lui-meme, bras ouverts : deux ondes de pages a sauter.</li>
 *   <li>Enigme des sceaux (phases 2 a 4) : il s'eleve, invulnerable, et pose son enigme. Un sceau (oeil, cle, lune ou etoile)
 *       s'allume au-dessus de lui et quatre sceaux s'inscrivent au sol, melanges a chaque manche. Il faut qu'un joueur se tienne
 *       sur le sceau identique avant la fin du compte : le sceau est lu, une page de son grimoire se dechire. Les sceaux faux
 *       font jaillir l'encre ; si personne n'a lu juste, il se nourrit de l'echec (soin). Trois lectures justes : il est
 *       expose. Les manches raccourcissent a chaque reussite. Au bout du temps, il referme le livre : tempete de pages sur toute
 *       la salle, et il reprend des forces.</li>
 * </ul>
 */
public class PalimpsesteEntity extends DungeonBoss {
    public static final float RENDER_SCALE = 0.75F;
    /** Couleurs : lueur arcane, blanc arcane, encre, or des reliures, parchemin, et les teintes des quatre sceaux. */
    public static final int ARCANE = 0x7080FF, PALE = 0xE4ECFF, INK = 0x0C0E2C, GOLD = 0xE8C060, PARCH = 0xE8DEC2;
    public static final int[] SIGIL_COLORS = {0x6FA8FF, 0xF0C860, 0xC080FF, 0xFF6878};
    public static final String[] SIGIL_NAMES = {"l'Œil", "la Clé", "la Lune", "l'Étoile"};
    private static final AnimSet ANIMS = new AnimSet(PalimpsesteAnims.LENGTH_TICKS, PalimpsesteAnims.STRIKE_TICKS, PalimpsesteAnims.LOOPING,
            PalimpsesteAnims.HOLD, PalimpsesteAnims.CLAQUE, PalimpsesteAnims.MORT, PalimpsesteAnims.EVEIL);
    private static final Map<String, String> LABELS = Map.of("claque", "Claque", "pages", "Pages tranchantes", "encre", "Flots d'encre",
            "runes", "Runes en chaîne", "rayonnages", "Chute des rayonnages", "tempete", "Tempête de pages", "enigme", "L'énigme des sceaux");
    public static final int RIDDLE_TICKS = 20 * 60, RIDDLE_NEEDED = 3;
    /** Distance des sceaux au centre ; rayon de lecture d'un sceau. */
    private static final double SIGIL_DIST = 6.5, SIGIL_READ = 2.3;
    private static final int PAUSE = 34;
    private int riddleStart = -1, solved, round, roundStart = -1, roundLen, answer = -1, nextRound;
    private final int[] layout = {0, 1, 2, 3};
    private float layoutBase;
    private Vec3 center = Vec3.ZERO;
    private final List<DungeonHazardEntity> riddleFx = new ArrayList<>();
    private @Nullable DungeonHazardEntity book;

    public PalimpsesteEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "palimpseste");
    }

    @Override
    protected AnimSet animSet() {
        return ANIMS;
    }

    @Override
    protected int hurtAnim() {
        return PalimpsesteAnims.DEGATS;
    }

    @Override
    public @Nullable String moveLabel(String id) {
        return LABELS.get(id);
    }

    // ------------------------------------------------------------------------------------------ points du corps (monde)

    /** Gueule (entre les deux plats). */
    public Vec3 mouth(float partial) {
        return local(partial, 1.0, 0, 3.5);
    }

    /** Grand oeil serti sur le plat superieur. */
    public Vec3 eye(float partial) {
        return local(partial, 1.05, 0, 4.3);
    }

    /** Livre de sorts (main gauche). */
    public Vec3 spellbook(float partial) {
        return local(partial, 0.5, -1.4, 1.3);
    }

    /** Pointe de la plume (main droite). */
    public Vec3 quill(float partial) {
        return local(partial, 2.4, 1.1, 1.2);
    }

    /** Pile de livres (tronc). */
    public Vec3 chest(float partial) {
        return local(partial, 0.6, 0, 2.3);
    }

    /** Flammes des chandelles, sur la reliure. */
    public Vec3 candles(float partial) {
        return local(partial, -0.4, 0, 4.9);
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

    /** Eclats de pages et poussiere de parchemin. */
    static void pages(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(p(SHARD, PARCH), at.x, at.y, at.z, n, spread, spread, spread, 0.15);
        level.sendParticles(p(DUST, 0xB8A986), at.x, at.y, at.z, Math.max(1, n / 2), spread, spread, spread, 0.04);
    }

    static void arcane(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(p(GLINT, ARCANE), at.x, at.y, at.z, n, spread, spread, spread, 0.03);
        level.sendParticles(ParticleTypes.ENCHANT, at.x, at.y, at.z, n, spread, spread, spread, 0.4);
    }

    static void ink(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(p(DUST, 0x141838), at.x, at.y, at.z, n, spread, spread * 0.6, spread, 0.12);
        level.sendParticles(ParticleTypes.SQUID_INK, at.x, at.y, at.z, Math.max(1, n / 3), spread * 0.6, spread * 0.4, spread * 0.6, 0.05);
    }

    // ------------------------------------------------------------------------------------------ entree en scene

    /** Un grimoire ferme gît au centre ; il s'eleve en tournoyant dans un cercle de runes, les pages s'arrachent et tournent
     *  autour de lui, il s'ouvre en grand, l'oeil s'allume, il rugit : souffle de pages. */
    @Override
    protected void onSpawnAnim(ServerLevel level) {
        int strike = PalimpsesteAnims.STRIKE_TICKS[PalimpsesteAnims.EVEIL];
        sound(DungeonBossRegistry.SND_PAL_WAKE.get(), 2.8F);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.PAL_GRIMOIRE, ground(level, position()), 4.2F, strike + 30, 0, 0);
        for (int k = 0; k < 8; k++) {
            int kk = k;
            Scheduler.later(level, 14 + k * 5, () -> {
                if (isAlive()) {
                    pages(level, position().add(0, 0.4 + kk * 0.35, 0), 6, 1.3);
                    arcane(level, position().add(0, 0.5, 0), 4, 1.6);
                }
            });
        }
        Scheduler.later(level, strike - 16, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_PAL_WHISPER.get(), 2.6F);
        });
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            sound(DungeonBossRegistry.SND_PAL_ROAR.get(), 3.0F);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.PAL_CLAQUE, ground(level, position()), 7.0F, 30, 0, 0);
            pages(level, mouth(1.0F), 30, 1.4);
            arcane(level, eye(1.0F), 14, 0.4);
        });
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void defineMoves(List<Move> out) {
        move(out, "claque", PalimpsesteAnims.CLAQUE, 70, 1, 0, 6.0, this::claque);
        move(out, "pages", PalimpsesteAnims.PAGES, 140, 1, 0, 16, this::pages);
        move(out, "encre", PalimpsesteAnims.ENCRE, 200, 1, 0, 26, this::encre);
        move(out, "runes", PalimpsesteAnims.RUNES, 220, 2, 0, 26, this::runes);
        move(out, "rayonnages", PalimpsesteAnims.RAYONNAGES, 260, 2, 0, 24, this::rayonnages);
        move(out, "tempete", PalimpsesteAnims.TEMPETE, 300, 3, 0, 20, this::tempete);
        move(out, "enigme", PalimpsesteAnims.ENIGME, 900, 2, 0, 40, this::enigme);
    }

    @Override
    protected double preferredDistance() {
        return 0;
    }

    /** La gueule s'ouvre grand (l'ombre du livre s'etend devant lui), puis s'abat et se referme : onde arcane, pages. */
    private void claque(ServerLevel level) {
        int strike = PalimpsesteAnims.STRIKE_TICKS[PalimpsesteAnims.CLAQUE];
        immobile(PalimpsesteAnims.LENGTH_TICKS[PalimpsesteAnims.CLAQUE] + 4);
        hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.PAL_CLAQUE, front(3.0), 2.9F, strike + 22, strike, 1.4).effects(0.6, 20);
        Scheduler.later(level, strike - 1, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_PAL_SLAM.get(), 2.8F);
        });
        playAnim(PalimpsesteAnims.CLAQUE);
    }

    /** Il arme son livre de sorts et balaie : cinq pages tranchantes filent en eventail au ras du sol (sept en phase 3). */
    private void pages(ServerLevel level) {
        int strike = PalimpsesteAnims.STRIKE_TICKS[PalimpsesteAnims.PAGES];
        immobile(PalimpsesteAnims.LENGTH_TICKS[PalimpsesteAnims.PAGES] + 6);
        Scheduler.later(level, strike - 3, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_PAL_PAGES.get(), 2.8F);
        });
        playAnim(PalimpsesteAnims.PAGES);
        float base = getYRot();
        int n = combatPhase() >= 3 ? 7 : 5;
        for (int k = 0; k < n; k++) {
            float yaw = base + (k - (n - 1) / 2.0F) * (80.0F / (n - 1));
            Vec3 dir = rotY(new Vec3(0, 0, 1), yaw);
            hazard(level, DungeonHazardEntity.LINE, DungeonHazardEntity.PAL_PAGES, ground(level, position().add(dir.scale(0.8))), 14.0F, strike + 24, strike + k % 2 * 2,
                    0.9).facing(yaw).effects(0.3, 0);
        }
    }

    /** Il bave l'encre et plante sa plume dans le sol : une flaque d'encre s'etale sous chaque joueur. */
    private void encre(ServerLevel level) {
        int strike = PalimpsesteAnims.STRIKE_TICKS[PalimpsesteAnims.ENCRE];
        immobile(PalimpsesteAnims.LENGTH_TICKS[PalimpsesteAnims.ENCRE] + 4);
        sound(DungeonBossRegistry.SND_PAL_INK.get(), 2.6F);
        playAnim(PalimpsesteAnims.ENCRE);
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            ink(level, quill(1.0F), 20, 0.5);
            List<LivingEntity> who = actors(level, 26);
            List<Vec3> at = new ArrayList<>();
            for (LivingEntity e : who) at.add(e.position());
            if (at.isEmpty()) for (int k = 0; k < 3; k++) at.add(position().add(rotY(new Vec3(0, 0, 1), getYRot() + (k - 1) * 50).scale(7)));
            for (Vec3 a : at) hazard(level, DungeonHazardEntity.POOL, DungeonHazardEntity.PAL_ENCRE, ground(level, a), 2.7F, 160, 12, 0.35);
        });
    }

    /** Il ecrit dans l'air avec sa plume : sous chaque joueur, trois cercles de runes s'inscrivent l'un apres l'autre, la ou il se
     *  trouve a cet instant, et explosent. */
    private void runes(ServerLevel level) {
        int strike = PalimpsesteAnims.STRIKE_TICKS[PalimpsesteAnims.RUNES];
        immobile(PalimpsesteAnims.LENGTH_TICKS[PalimpsesteAnims.RUNES] + 30);
        sound(DungeonBossRegistry.SND_PAL_RUNES.get(), 2.6F);
        warn(level, "Des runes s'inscrivent sous vos pieds : ne restez pas en place !");
        playAnim(PalimpsesteAnims.RUNES);
        int n = combatPhase() >= 3 ? 4 : 3;
        for (int k = 0; k < n; k++) {
            Scheduler.later(level, strike + k * 14, () -> {
                if (!isAlive()) return;
                List<LivingEntity> who = actors(level, 26);
                if (who.isEmpty()) {
                    hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.PAL_RUNE, ground(level, front(6)), 2.1F, 46, 24, 1.2).effects(0.3, 20);
                    return;
                }
                for (LivingEntity e : who) hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.PAL_RUNE, ground(level, e.position()), 2.1F, 46, 24, 1.2)
                        .effects(0.3, 20);
            });
        }
    }

    /** Il leve les bras vers la voute et rugit : des livres se detachent des rayonnages et s'abattent dans la salle. */
    private void rayonnages(ServerLevel level) {
        int strike = PalimpsesteAnims.STRIKE_TICKS[PalimpsesteAnims.RAYONNAGES];
        immobile(PalimpsesteAnims.LENGTH_TICKS[PalimpsesteAnims.RAYONNAGES] + 10);
        Scheduler.later(level, strike - 2, () -> {
            if (isAlive()) {
                sound(DungeonBossRegistry.SND_PAL_ROAR.get(), 2.6F);
                sound(DungeonBossRegistry.SND_PAL_SHELVES.get(), 2.8F);
            }
        });
        playAnim(PalimpsesteAnims.RAYONNAGES);
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            List<LivingEntity> who = actors(level, 26);
            int n = combatPhase() >= 3 ? 13 : 10;
            for (int k = 0; k < n; k++) {
                Vec3 at;
                if (k < who.size() * 2 && !who.isEmpty()) at = who.get(k % who.size()).position().add((random.nextDouble() - 0.5) * 3, 0, (random.nextDouble() - 0.5) * 3);
                else at = position().add(rotY(new Vec3(0, 0, 1), random.nextFloat() * 360).scale(3 + random.nextDouble() * 10));
                int d = 22 + k * 3 + random.nextInt(6);
                hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.PAL_LIVRE, ground(level, at), 1.7F, d + 24, d, 1.1).effects(0.4, 20);
            }
        });
    }

    /** Il tourne sur lui-meme, bras ouverts : la tempete de pages souleve deux ondes a sauter. */
    private void tempete(ServerLevel level) {
        int strike = PalimpsesteAnims.STRIKE_TICKS[PalimpsesteAnims.TEMPETE];
        immobile(PalimpsesteAnims.LENGTH_TICKS[PalimpsesteAnims.TEMPETE] + 24);
        sound(DungeonBossRegistry.SND_PAL_STORM.get(), 3.0F);
        playAnim(PalimpsesteAnims.TEMPETE);
        for (int k = 0; k < 2; k++) {
            Scheduler.later(level, strike + k * 18, () -> {
                if (!isAlive()) return;
                hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.PAL_TEMPETE, ground(level, position()), 18.0F, 46, 34, 1.3).effects(0.6, 30);
                pages(level, chest(1.0F), 24, 1.4);
            });
        }
    }

    // ------------------------------------------------------------------------------------------ enigme des sceaux

    private void enigme(ServerLevel level) {
        if (riddleStart >= 0) return;
        immobile(PalimpsesteAnims.LENGTH_TICKS[PalimpsesteAnims.ENIGME] * 2);
        sound(DungeonBossRegistry.SND_PAL_RIDDLE.get(), 3.0F);
        warn(level, "Palimpseste pose son énigme : tenez-vous sur le sceau qu'il vous montre !");
        playAnim(PalimpsesteAnims.ENIGME);
        Scheduler.later(level, 20, () -> {
            if (isAlive() && riddleStart < 0) startRiddle(level);
        });
    }

    private void startRiddle(ServerLevel level) {
        riddleStart = tickCount;
        center = home();
        solved = 0;
        round = 0;
        roundStart = -1;
        answer = -1;
        nextRound = tickCount + 20;
        setBarShield(true);
        immobile(RIDDLE_TICKS + 60);
        setPos(center.x, center.y, center.z);
        playAnim(PalimpsesteAnims.ENIGME);
        if (book != null) book.discard();
        book = hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.PAL_GRIMOIRE, ground(level, center), 4.0F, RIDDLE_TICKS + 40, 0, 0);
        arcane(level, center.add(0, 1.0, 0), 30, 2.0);
    }

    /** Position au sol de la case k (les quatre cases sont en croix, en biais par rapport a la porte). */
    private Vec3 slot(int k) {
        return center.add(rotY(new Vec3(0, 0, 1), layoutBase + k * 90).scale(SIGIL_DIST));
    }

    private int slotOf(int symbol) {
        for (int k = 0; k < 4; k++) if (layout[k] == symbol) return k;
        return 0;
    }

    /** Nouvelle manche : les sceaux sont melanges, un symbole s'allume au-dessus de lui. */
    private void startRound(ServerLevel level) {
        for (int k = 3; k > 0; k--) {
            int j = random.nextInt(k + 1), x = layout[k];
            layout[k] = layout[j];
            layout[j] = x;
        }
        int prev = answer;
        do answer = random.nextInt(4); while (answer == prev);
        layoutBase = 45;
        roundLen = Math.max(80, 150 - solved * 20 - (combatPhase() >= 4 ? 20 : 0));
        roundStart = tickCount;
        clearRiddleFx();
        for (int k = 0; k < 4; k++) {
            DungeonHazardEntity h = hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.PAL_SCEAU, ground(level, slot(k)), (float) SIGIL_READ, roundLen + 14, roundLen, 0);
            h.facing(layout[k] * 90.0F);
            riddleFx.add(h);
            arcane(level, slot(k).add(0, 0.3, 0), 10, 1.0);
        }
        DungeonHazardEntity e = hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.PAL_ENONCE, ground(level, center), 1.6F, roundLen + 14, roundLen, 0);
        e.facing(answer * 90.0F);
        riddleFx.add(e);
        sound(DungeonBossRegistry.SND_PAL_WHISPER.get(), 2.6F);
        arcane(level, eye(1.0F), 16, 0.4);
        warn(level, "Le sceau de " + SIGIL_NAMES[answer] + " !");
    }

    private void clearRiddleFx() {
        for (DungeonHazardEntity h : riddleFx) h.discard();
        riddleFx.clear();
    }

    /** Fin du compte : le sceau juste est-il occupe ? Les sceaux faux font jaillir l'encre. */
    private void endRound(ServerLevel level) {
        int good = slotOf(answer);
        Vec3 g = slot(good);
        boolean ok = false;
        for (LivingEntity e : actors(level, 30)) if (Math.hypot(e.getX() - g.x, e.getZ() - g.z) <= SIGIL_READ + e.getBbWidth() / 2) ok = true;
        clearRiddleFx();
        roundStart = -1;
        round++;
        for (int k = 0; k < 4; k++) {
            if (k == good) continue;
            hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.PAL_FAUX, ground(level, slot(k)), (float) SIGIL_READ + 0.2F, 32, 4, 1.4).effects(0.7, 20);
        }
        if (ok) {
            solved++;
            soundAt(g, DungeonBossRegistry.SND_PAL_RIGHT.get(), 3.0F, 1.0F);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.PAL_JUSTE, ground(level, g), 2.6F, 34, 0, 0).facing(answer * 90.0F);
            Vec3 m = mouth(1.0F);
            soundAt(m, DungeonBossRegistry.SND_PAL_TEAR.get(), 3.0F, 0.9F + solved * 0.06F);
            pages(level, m, 34, 0.9);
            level.sendParticles(p(SHARD, GOLD), m.x, m.y, m.z, 10, 0.5, 0.5, 0.5, 0.2);
            if (solved >= RIDDLE_NEEDED) {
                guardBroken(level);
                return;
            }
            sound(DungeonBossRegistry.SND_PAL_CRY.get(), 2.4F);
            playAnim(PalimpsesteAnims.DEGATS);
            Scheduler.later(level, PalimpsesteAnims.LENGTH_TICKS[PalimpsesteAnims.DEGATS] + 2, () -> {
                if (isAlive() && riddleStart >= 0) playAnim(PalimpsesteAnims.ENIGME);
            });
            warn(level, "Sceau lu (" + solved + "/" + RIDDLE_NEEDED + ") : une page se déchire !");
        } else {
            sound(DungeonBossRegistry.SND_PAL_WRONG.get(), 3.0F);
            heal(getMaxHealth() * 0.04F);
            arcane(level, chest(1.0F), 20, 0.8);
            warn(level, "Mauvaise lecture : le grimoire se nourrit de votre erreur !");
        }
        nextRound = tickCount + PAUSE;
    }

    @Override
    protected void bossTick(ServerLevel level) {
        if (riddleStart < 0) return;
        int t = tickCount - riddleStart;
        setPos(center.x, center.y, center.z);
        setDeltaMovement(Vec3.ZERO);
        if (roundStart < 0 && tickCount >= nextRound) startRound(level);
        if (roundStart >= 0) {
            int r = tickCount - roundStart, left = roundLen - r;
            if (left > 0 && (left <= 40 ? left % 10 == 0 : r % 20 == 0))
                soundAt(center, DungeonBossRegistry.SND_PAL_TICK.get(), 2.0F, left <= 40 ? 1.25F : 1.0F);
            if (r % 4 == 0) {
                Vec3 eyeAt = eye(1.0F);
                level.sendParticles(p(GLINT, SIGIL_COLORS[answer]), eyeAt.x, eyeAt.y + 1.2, eyeAt.z, 2, 0.4, 0.3, 0.4, 0.01);
                if (combatPhase() >= 3 && r % 40 == 20) {                // phase 3+ : l'encre deborde sur un sceau au hasard
                    Vec3 q = slot(random.nextInt(4));
                    hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.PAL_RUNE, ground(level, q.add(rotY(new Vec3(0, 0, 1), random.nextFloat() * 360)
                            .scale(1.0))), 1.6F, 40, 22, 0.8);
                }
            }
            if (r >= roundLen) endRound(level);
            if (riddleStart < 0) return;                                    // garde brisee
        }
        if (t % 60 == 0) sound(DungeonBossRegistry.SND_PAL_AMBIENT.get(), 1.6F);
        if (t >= RIDDLE_TICKS) closeBook(level);
    }

    private void guardBroken(ServerLevel level) {
        Vec3 c = chest(1.0F);
        endRiddle();
        warn(level, "L'énigme est résolue : Palimpseste est exposé !");
        sound(DungeonBossRegistry.SND_PAL_CRY.get(), 2.8F);
        pages(level, c, 50, 1.4);
        level.sendParticles(p(SHARD, GOLD), c.x, c.y, c.z, 20, 0.8, 0.8, 0.8, 0.3);
        playAnim(PalimpsesteAnims.DEGATS);
        immobile(60);
        expose(140);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.PAL_JUSTE, ground(level, position()), 5.0F, 40, 0, 0).facing(answer * 90.0F);
    }

    /** Temps ecoule : il referme le livre d'un coup, tempete de pages sur toute la salle (a sauter), et il reprend des forces. */
    private void closeBook(ServerLevel level) {
        warn(level, "Palimpseste referme son livre !");
        sound(DungeonBossRegistry.SND_PAL_SLAM.get(), 3.0F);
        sound(DungeonBossRegistry.SND_PAL_STORM.get(), 3.0F);
        hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.PAL_TEMPETE, ground(level, position()), 24.0F, 50, 34, 2.2).effects(0.8, 60);
        heal(getMaxHealth() * 0.08F);
        endRiddle();
    }

    private void endRiddle() {
        riddleStart = -1;
        roundStart = -1;
        if (book != null) book.discard();
        book = null;
        clearRiddleFx();
        setBarShield(false);
        release();
        stopAnim(PalimpsesteAnims.ENIGME);
    }

    /** Vitrine : le figurant se trompe de sceau a la premiere manche (pour montrer l'encre), puis lit juste. */
    @Override
    public @Nullable Vec3 actorSpot() {
        if (riddleStart < 0 || roundStart < 0 || answer < 0) return null;
        int good = slotOf(answer);
        int k = round == 0 ? (good + 1) % 4 : good;
        return slot(k);
    }

    @Override
    protected void onPhaseChange(ServerLevel level, int phase) {
        super.onPhaseChange(level, phase);
        if (phase >= 2 && riddleStart < 0) Scheduler.later(level, 20, () -> {
            if (isAlive() && riddleStart < 0) forceMove(level, "enigme");
        });
    }

    @Override
    public void hazardEvent(ServerLevel level, DungeonHazardEntity h, int event, int step) {
        Vec3 c = h.position();
        if (event == DungeonHazardEntity.EV_PULSE && h.style() == DungeonHazardEntity.PAL_ENCRE) {
            if (random.nextInt(3) == 0) level.sendParticles(ParticleTypes.SQUID_INK, c.x, c.y + 0.15, c.z, 3, h.radius() * 0.4, 0.02, h.radius() * 0.4, 0.01);
            return;
        }
        if (event != DungeonHazardEntity.EV_STRIKE) return;
        switch (h.style()) {
            case DungeonHazardEntity.PAL_CLAQUE -> {
                pages(level, c.add(0, 0.5, 0), 24, 1.2);
                arcane(level, c.add(0, 0.4, 0), 10, 1.0);
                level.sendParticles(ParticleTypes.EXPLOSION, c.x, c.y + 0.4, c.z, 1, 0, 0, 0, 0);
            }
            case DungeonHazardEntity.PAL_PAGES -> {
                if (step % 2 == 0) {
                    Vec3 q = h.linePoint(step);
                    level.sendParticles(p(SHARD, PARCH), q.x, q.y + 0.6, q.z, 3, 0.3, 0.3, 0.3, 0.08);
                }
                if (step % 5 == 0 && random.nextInt(3) == 0) soundAt(h.linePoint(step), DungeonBossRegistry.SND_PAL_PAGE.get(), 1.4F, 0.9F + random.nextFloat() * 0.3F);
            }
            case DungeonHazardEntity.PAL_RUNE -> {
                if (random.nextInt(2) == 0) soundAt(c, DungeonBossRegistry.SND_PAL_RUNE.get(), 2.0F, 0.9F + random.nextFloat() * 0.25F);
                arcane(level, c.add(0, 0.4, 0), 12, 0.7);
            }
            case DungeonHazardEntity.PAL_LIVRE -> {
                if (random.nextInt(2) == 0) soundAt(c, DungeonBossRegistry.SND_PAL_BOOK.get(), 2.0F, 0.85F + random.nextFloat() * 0.3F);
                pages(level, c.add(0, 0.4, 0), 10, 0.6);
                level.sendParticles(p(DUST, 0x8A7A60), c.x, c.y + 0.3, c.z, 6, 0.6, 0.2, 0.6, 0.05);
            }
            case DungeonHazardEntity.PAL_FAUX -> {
                ink(level, c.add(0, 0.6, 0), 26, 0.9);
                soundAt(c, DungeonBossRegistry.SND_PAL_INK.get(), 1.8F, 1.1F + random.nextFloat() * 0.2F);
            }
            case DungeonHazardEntity.PAL_TEMPETE -> {
                if (step == 0) pages(level, c.add(0, 0.6, 0), 16, 1.0);
            }
            default -> {
            }
        }
    }

    // ------------------------------------------------------------------------------------------ reactions, sons

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        if (riddleStart >= 0 && !source.is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY)) {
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
            pages(sl, chest(1.0F), 60, 1.6);
            arcane(sl, eye(1.0F), 20, 0.6);
            hazard(sl, DungeonHazardEntity.VISUAL, DungeonHazardEntity.PAL_GRIMOIRE, ground(sl, position()), 4.0F, 90, 0, 0);
        }
        endRiddle();
        super.die(source);
    }

    @Override
    public void tick() {
        super.tick();
        if (this.level().isClientSide()) DungeonBossFx.palimpsesteTick(this);
    }

    public boolean inRiddle() {
        return barShielded();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(DungeonBossRegistry.SND_PAL_STEP.get(), 0.6F, 0.9F + random.nextFloat() * 0.2F);
    }

    @Override
    protected @Nullable SoundEvent getAmbientSound() {
        return DungeonBossRegistry.SND_PAL_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 160;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return DungeonBossRegistry.SND_PAL_CRY.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return DungeonBossRegistry.SND_PAL_DEATH.get();
    }
}
