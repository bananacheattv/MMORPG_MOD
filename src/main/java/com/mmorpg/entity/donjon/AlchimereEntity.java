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
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.UUID;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.DUST;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.GLINT;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.SPARK;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Alchimere, l'Experience Reussie : boss du Laboratoire Corrompu. L'homoncule du Grand OEuvre a grandi dans sa cuve de vitriol
 * jusqu'a la faire marcher sur quatre pattes d'acier et de laiton ; il emerge de la cuve, masque d'alchimiste, bras de chair
 * gonflee a droite, pince de laiton a gauche, reservoirs d'acide et de base dans le dos. Quatre phases (socle {@link DungeonBoss}).
 * <ul>
 *   <li>Pince (au contact) : la pince de laiton s'abat devant lui.</li>
 *   <li>Jet : un jet d'acide balaie un eventail devant lui et laisse une flaque.</li>
 *   <li>Fioles (5-24 blocs) : il lance des fioles en cloche qui eclatent en flaques d'acide.</li>
 *   <li>Geysers (phase 2) : l'acide jaillit trois fois du sol sous chaque joueur, qui doit bouger.</li>
 *   <li>Reaction (phase 2) : il remue la cuve ; une reaction en chaine de bulles eclate en spirale autour de lui.</li>
 *   <li>Deluge (phase 3) : il se cabre et retombe, les reservoirs debordent : deux vagues d'acide a sauter.</li>
 *   <li>Neutralisation (phases 2 a 4) : il se retire dans sa cuve, invulnerable, enveloppe d'acide (vert) ou de base (violet).
 *       Quatre bains de reactif bouillonnent dans la salle, deux d'acide, deux de base. Marcher dans un bain enduit l'arme de ce
 *       reactif (15 s) ; le frapper enduit du reactif OPPOSE a son enveloppe le neutralise (vapeur) : il change alors de pH et les
 *       bains echangent leurs couleurs. Le frapper avec le MEME reactif provoque une reaction violente (explosion sur le joueur,
 *       il se soigne). Quatre neutralisations : la cuve se fend, il est expose ; sinon, au bout du temps, le reacteur fond (vague
 *       sur toute la salle) et il reprend des forces.</li>
 * </ul>
 */
public class AlchimereEntity extends DungeonBoss {
    public static final float RENDER_SCALE = 0.5F;
    /** Couleurs : acide, acide clair, base (violet), base claire, vapeur, laiton, rouge (reaction). */
    public static final int ACID = 0x9EE034, PALE = 0xE6FFAA, BASE = 0xA058D6, BASE_PALE = 0xE2C4FF, STEAM = 0xF0F6F0, BRASS = 0xDFBB5A, RED = 0xFF5A2A;
    private static final AnimSet ANIMS = new AnimSet(AlchimereAnims.LENGTH_TICKS, AlchimereAnims.STRIKE_TICKS, AlchimereAnims.LOOPING,
            AlchimereAnims.HOLD, AlchimereAnims.PINCE, AlchimereAnims.MORT, AlchimereAnims.EVEIL);
    private static final Map<String, String> LABELS = Map.of("pince", "Pince de laiton", "jet", "Jet d'acide", "fioles", "Fioles de vitriol",
            "geysers", "Geysers d'acide", "reaction", "Réaction en chaîne", "deluge", "Déluge", "neutralisation", "Neutralisation");
    public static final int NEUT_TICKS = 20 * 45, NEUT_NEEDED = 4, COAT_TICKS = 20 * 15;
    public static final double BATH_DIST = 9.0, BATH_R = 1.9;
    /** pH de l'enveloppe : 0 = acide (vert), 1 = base (violet). */
    private int ph, neutStart = -1, neutCount, lastNeut = -100, lastBlockMsg = -100, bathTurn, lastBlast = -100;
    private boolean wrongOnce;
    private Vec3 neutCenter = Vec3.ZERO;
    private @Nullable DungeonHazardEntity dome;
    private final List<DungeonHazardEntity> baths = new ArrayList<>();
    private final List<Vec3> bathPos = new ArrayList<>();
    private final List<Integer> bathColor = new ArrayList<>();
    /** Enduits : reactif (0 acide, 1 base) et fin, par entite ; marqueur aux pieds. */
    private final Map<UUID, int[]> coats = new HashMap<>();
    private final Map<UUID, DungeonHazardEntity> coatFx = new HashMap<>();

    public AlchimereEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "alchimere");
    }

    @Override
    protected AnimSet animSet() {
        return ANIMS;
    }

    @Override
    protected int hurtAnim() {
        return AlchimereAnims.DEGATS;
    }

    @Override
    public @Nullable String moveLabel(String id) {
        return LABELS.get(id);
    }

    // ------------------------------------------------------------------------------------------ points du corps (monde)

    /** Lunettes du masque. */
    public Vec3 eyes(float partial) {
        return local(partial, 0.45, 0, 3.85);
    }

    /** Main de chair (droite). */
    public Vec3 hand(float partial) {
        return local(partial, 1.0, 0.75, 2.1);
    }

    /** Pince de laiton (gauche). */
    public Vec3 claw(float partial) {
        return local(partial, 0.9, -0.7, 1.8);
    }

    /** Haut de la cuve (bouillon). */
    public Vec3 vatTop(float partial) {
        return local(partial, 0, 0, 2.75);
    }

    /** Sommet de la cheminee (dos). */
    public Vec3 chimney(float partial) {
        return local(partial, -0.8, 0, 3.6);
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

    static void acid(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(p(DUST, ACID), at.x, at.y, at.z, n, spread, spread, spread, 0.08);
        level.sendParticles(p(GLINT, PALE), at.x, at.y, at.z, Math.max(1, n / 2), spread, spread, spread, 0.03);
    }

    static void base(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(p(DUST, BASE), at.x, at.y, at.z, n, spread, spread, spread, 0.08);
        level.sendParticles(p(GLINT, BASE_PALE), at.x, at.y, at.z, Math.max(1, n / 2), spread, spread, spread, 0.03);
    }

    static void reagent(ServerLevel level, int color, Vec3 at, int n, double spread) {
        if (color == 0) acid(level, at, n, spread);
        else base(level, at, n, spread);
    }

    static void steam(ServerLevel level, Vec3 at, int n, double spread) {
        level.sendParticles(p(DUST, STEAM), at.x, at.y, at.z, n, spread, spread * 0.6, spread, 0.06);
        level.sendParticles(ParticleTypes.CLOUD, at.x, at.y, at.z, Math.max(1, n / 3), spread, spread * 0.5, spread, 0.04);
    }

    // ------------------------------------------------------------------------------------------ entree en scene

    /** La flaque d'acide au centre de la salle se met a bouillir ; des pattes de laiton en sortent, la cuve remonte, l'homoncule
     *  affale se redresse, ouvre les bras et hurle : l'acide gicle tout autour. */
    @Override
    protected void onSpawnAnim(ServerLevel level) {
        int strike = AlchimereAnims.STRIKE_TICKS[AlchimereAnims.EVEIL];
        sound(DungeonBossRegistry.SND_ALC_WAKE.get(), 2.8F);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.ALC_FLAQUE, position(), 4.5F, strike + 40, 0, 0);
        for (int k = 0; k < 10; k++) {
            int kk = k;
            Scheduler.later(level, 4 + k * 5, () -> {
                if (isAlive()) acid(level, position().add(0, 0.2 + kk * 0.2, 0), 5, 1.0);
            });
        }
        Scheduler.later(level, strike - 12, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_ALC_LAUGH.get(), 2.6F);
        });
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            sound(DungeonBossRegistry.SND_ALC_ROAR.get(), 3.0F);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.ALC_NEUTRE, ground(level, position()), 7.0F, 30, 0, 0);
            acid(level, vatTop(1.0F), 30, 1.2);
            steam(level, chimney(1.0F), 12, 0.4);
        });
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void defineMoves(List<Move> out) {
        move(out, "pince", AlchimereAnims.PINCE, 70, 1, 0, 6.0, this::pince);
        move(out, "jet", AlchimereAnims.JET, 140, 1, 0, 11, this::jet);
        move(out, "fioles", AlchimereAnims.FIOLES, 160, 1, 5, 24, this::fioles);
        move(out, "geysers", AlchimereAnims.GEYSERS, 240, 2, 0, 30, this::geysers);
        move(out, "reaction", AlchimereAnims.REACTION, 280, 2, 0, 16, this::reaction);
        move(out, "deluge", AlchimereAnims.DELUGE, 300, 3, 0, 20, this::deluge);
        move(out, "neutralisation", AlchimereAnims.NEUTRALISATION, 900, 2, 0, 40, this::neutralisation);
    }

    @Override
    protected double preferredDistance() {
        return 0;
    }

    /** La pince grande ouverte se leve (eclaboussure annoncee au sol), puis s'abat : choc, projection. */
    private void pince(ServerLevel level) {
        int strike = AlchimereAnims.STRIKE_TICKS[AlchimereAnims.PINCE];
        immobile(AlchimereAnims.LENGTH_TICKS[AlchimereAnims.PINCE]);
        hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.ALC_PINCE, front(3.2), 3.2F, strike + 24, strike, 1.4).effects(0.7, 30);
        Scheduler.later(level, strike - 3, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_ALC_CLAW.get(), 2.6F);
        });
        playAnim(AlchimereAnims.PINCE);
    }

    /** Trois jets d'acide balaient un eventail devant lui (de droite a gauche), une flaque reste au bout du jet central. */
    private void jet(ServerLevel level) {
        int strike = AlchimereAnims.STRIKE_TICKS[AlchimereAnims.JET];
        immobile(AlchimereAnims.LENGTH_TICKS[AlchimereAnims.JET] + 6);
        Scheduler.later(level, strike - 2, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_ALC_JET.get(), 2.6F);
        });
        playAnim(AlchimereAnims.JET);
        float base = getYRot();
        for (int k = 0; k < 3; k++) {
            float yaw = base + (k - 1) * 28;
            int d = strike + k * 4;
            Vec3 dir = rotY(new Vec3(0, 0, 1), yaw);
            hazard(level, DungeonHazardEntity.LINE, DungeonHazardEntity.ALC_JET, position().add(dir.scale(1.2)), 11.0F, d + 24, d, 1.0).facing(yaw).effects(0.2, 30);
            if (k == 1) Scheduler.later(level, d + 10, () -> {
                if (isAlive()) hazard(level, DungeonHazardEntity.POOL, DungeonHazardEntity.ALC_FLAQUE, position().add(dir.scale(9)), 2.4F, 140, 0, 0.35);
            });
        }
    }

    /** Fioles lancees en cloche vers les joueurs (trois, cinq en phase 3) : elles eclatent en flaques d'acide. */
    private void fioles(ServerLevel level) {
        int strike = AlchimereAnims.STRIKE_TICKS[AlchimereAnims.FIOLES];
        immobile(AlchimereAnims.LENGTH_TICKS[AlchimereAnims.FIOLES]);
        Scheduler.later(level, strike - 8, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_ALC_FLASKS.get(), 2.6F);
        });
        playThen(level, AlchimereAnims.FIOLES, () -> {
        });
        Scheduler.later(level, strike, () -> {
            if (!isAlive()) return;
            List<LivingEntity> who = actors(level, 30);
            int n = combatPhase() >= 3 ? 5 : 3;
            for (int i = 0; i < n; i++) {
                int ii = i;
                Scheduler.later(level, i * 3, () -> {
                    if (!isAlive()) return;
                    LivingEntity t = who.isEmpty() ? null : who.get(ii % who.size());
                    Vec3 goal = t != null ? t.position() : front(9);
                    goal = goal.add((random.nextDouble() - 0.5) * 4, 0, (random.nextDouble() - 0.5) * 4);
                    lob(level, hand(1.0F), goal);
                });
            }
        });
    }

    private void lob(ServerLevel level, Vec3 from, Vec3 goal) {
        float g = 0.05F;
        double dist = Math.max(2, goal.subtract(from).horizontalDistance());
        double ticks = Mth.clamp(dist * 1.6, 14, 30);
        Vec3 h = goal.subtract(from).multiply(1, 0, 1).scale(1 / ticks);
        double vy = (goal.y - from.y + 0.5 * g * ticks * ticks) / ticks;
        DungeonShotEntity.fire(level, this, DungeonShotEntity.ALC_FLASK, from, new Vec3(h.x, vy, h.z), 0.6 * damageMultiplier(), g, 80);
    }

    @Override
    public void shotHit(ServerLevel level, DungeonShotEntity shot, Vec3 at, @Nullable Entity direct) {
        soundAt(at, DungeonBossRegistry.SND_ALC_FLASK.get(), 1.8F, 0.9F + random.nextFloat() * 0.25F);
        acid(level, at.add(0, 0.3, 0), 14, 0.4);
        hazard(level, DungeonHazardEntity.POOL, DungeonHazardEntity.ALC_FLAQUE, at, 2.2F, 120, 0, 0.35);
    }

    /** L'acide jaillit trois fois du sol sous chaque joueur, a l'endroit ou il se trouve a chaque fois. */
    private void geysers(ServerLevel level) {
        int strike = AlchimereAnims.STRIKE_TICKS[AlchimereAnims.GEYSERS];
        immobile(AlchimereAnims.LENGTH_TICKS[AlchimereAnims.GEYSERS] + 10);
        warn(level, "Geysers d'acide ! Ne restez pas immobiles !");
        Scheduler.later(level, strike - 2, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_ALC_ROAR.get(), 2.4F);
        });
        playAnim(AlchimereAnims.GEYSERS);
        for (int k = 0; k < 3; k++) {
            Scheduler.later(level, strike + k * 16, () -> {
                if (!isAlive()) return;
                List<LivingEntity> who = actors(level, 30);
                if (who.isEmpty()) {
                    hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.ALC_GEYSER, front(6), 1.8F, 46, 22, 1.2).effects(1.0, 20);
                    return;
                }
                for (LivingEntity e : who) hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.ALC_GEYSER, e.position(), 1.8F, 46, 22, 1.2).effects(1.0, 20);
            });
        }
    }

    /** Il remue la cuve ; la reaction en chaine fait eclater des bulles d'acide en spirale autour de lui, de pres a loin. */
    private void reaction(ServerLevel level) {
        int strike = AlchimereAnims.STRIKE_TICKS[AlchimereAnims.REACTION];
        immobile(AlchimereAnims.LENGTH_TICKS[AlchimereAnims.REACTION] + 20);
        sound(DungeonBossRegistry.SND_ALC_REACTION.get(), 2.6F);
        playAnim(AlchimereAnims.REACTION);
        Vec3 c = position();
        float a0 = random.nextFloat() * 360;
        int arms = combatPhase() >= 3 ? 3 : 2;
        for (int arm = 0; arm < arms; arm++) {
            for (int k = 0; k < 8; k++) {
                double r = 2.6 + k * 1.35;
                float a = a0 + arm * (360F / arms) + k * 38;
                Vec3 at = c.add(rotY(new Vec3(0, 0, 1), a).scale(r));
                int d = strike + 4 + k * 5;
                hazard(level, DungeonHazardEntity.IMPACT, DungeonHazardEntity.ALC_BULLE, at, 1.9F, d + 16, d, 1.0).effects(0.5, 20);
            }
        }
    }

    /** Il se cabre et retombe : les reservoirs debordent, deux vagues d'acide (a sauter) et des flaques autour de lui. */
    private void deluge(ServerLevel level) {
        int strike = AlchimereAnims.STRIKE_TICKS[AlchimereAnims.DELUGE];
        immobile(AlchimereAnims.LENGTH_TICKS[AlchimereAnims.DELUGE] + 20);
        Scheduler.later(level, strike - 4, () -> {
            if (isAlive()) sound(DungeonBossRegistry.SND_ALC_DELUGE.get(), 2.8F);
        });
        playAnim(AlchimereAnims.DELUGE);
        for (int k = 0; k < 2; k++) {
            Scheduler.later(level, strike + k * 18, () -> {
                if (!isAlive()) return;
                hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.ALC_VAGUE, ground(level, position()), 16.0F, 44, 32, 1.2).effects(0.6, 30);
                acid(level, vatTop(1.0F), 20, 1.0);
            });
        }
        Scheduler.later(level, strike + 6, () -> {
            if (!isAlive()) return;
            for (int k = 0; k < 4; k++) {
                Vec3 at = position().add(rotY(new Vec3(0, 0, 1), random.nextFloat() * 360).scale(4 + random.nextDouble() * 7));
                hazard(level, DungeonHazardEntity.POOL, DungeonHazardEntity.ALC_FLAQUE, at, 2.0F, 120, 0, 0.35);
            }
        });
    }

    // ------------------------------------------------------------------------------------------ neutralisation

    private void neutralisation(ServerLevel level) {
        if (neutStart >= 0) return;
        immobile(AlchimereAnims.LENGTH_TICKS[AlchimereAnims.NEUTRALISATION] * 2);
        sound(DungeonBossRegistry.SND_ALC_BOIL.get(), 3.0F);
        warn(level, "Neutralisation ! Enduisez votre arme du réactif opposé dans les bains, puis frappez !");
        playAnim(AlchimereAnims.NEUTRALISATION);
        Scheduler.later(level, 20, () -> {
            if (isAlive() && neutStart < 0) startNeut(level);
        });
    }

    private void startNeut(ServerLevel level) {
        neutStart = tickCount;
        neutCenter = home();
        neutCount = 0;
        lastNeut = -100;
        ph = random.nextInt(2);
        bathTurn = random.nextInt(4);
        wrongOnce = false;
        setBarShield(true);
        immobile(NEUT_TICKS + 40);
        setPos(neutCenter.x, neutCenter.y, neutCenter.z);
        playAnim(AlchimereAnims.NEUTRALISATION);
        placeDome(level);
        placeBaths(level, random.nextInt(2));
        acid(level, vatTop(1.0F), 20, 0.8);
    }

    private void placeDome(ServerLevel level) {
        if (dome != null) dome.discard();
        dome = hazard(level, DungeonHazardEntity.VISUAL, ph == 0 ? DungeonHazardEntity.ALC_DOME_A : DungeonHazardEntity.ALC_DOME_B, ground(level, neutCenter), 2.6F,
                NEUT_TICKS + 20, 0, 0);
    }

    /** Quatre bains autour de la cuve, couleurs alternees ; {@code first} = couleur du premier. */
    private void placeBaths(ServerLevel level, int first) {
        for (DungeonHazardEntity b : baths) b.discard();
        baths.clear();
        bathPos.clear();
        bathColor.clear();
        float a0 = bathTurn * 90 + 45;
        for (int k = 0; k < 4; k++) {
            int color = (first + k) % 2;
            Vec3 at = ground(level, neutCenter.add(rotY(new Vec3(0, 0, 1), a0 + k * 90).scale(BATH_DIST)));
            int left = NEUT_TICKS - (tickCount - neutStart) + 20;
            baths.add(hazard(level, DungeonHazardEntity.VISUAL, color == 0 ? DungeonHazardEntity.ALC_BAIN_A : DungeonHazardEntity.ALC_BAIN_B, at, (float) BATH_R,
                    Math.max(40, left), 0, 0));
            bathPos.add(at);
            bathColor.add(color);
            reagent(level, color, at.add(0, 0.5, 0), 16, 0.8);
        }
    }

    @Override
    protected void bossTick(ServerLevel level) {
        if (neutStart < 0) return;
        int t = tickCount - neutStart;
        setPos(neutCenter.x, neutCenter.y, neutCenter.z);
        setDeltaMovement(Vec3.ZERO);
        // les bains enduisent l'arme de qui y marche ; l'enduit suit ses pieds et s'evapore
        for (LivingEntity e : actors(level, BATH_DIST + 14)) {
            for (int k = 0; k < bathPos.size(); k++) {
                Vec3 b = bathPos.get(k);
                if (e.position().subtract(b).horizontalDistanceSqr() < BATH_R * BATH_R) coat(level, e, bathColor.get(k));
            }
        }
        Iterator<Map.Entry<UUID, int[]>> it = coats.entrySet().iterator();
        while (it.hasNext()) {
            Map.Entry<UUID, int[]> en = it.next();
            Entity e = level.getEntity(en.getKey());
            DungeonHazardEntity fx = coatFx.get(en.getKey());
            if (e == null || !e.isAlive() || tickCount > en.getValue()[1]) {
                if (fx != null) fx.discard();
                coatFx.remove(en.getKey());
                it.remove();
                continue;
            }
            if (fx != null && !fx.isRemoved()) fx.setPos(e.getX(), e.getY() + 0.05, e.getZ());
            if (t % 3 == 0) reagent(level, en.getValue()[0], e.position().add(0, 1.0, 0), 2, 0.3);
        }
        if (t % 70 == 35) {                                          // la cuve crache encore des fioles, pour presser
            List<LivingEntity> who = actors(level, 30);
            if (!who.isEmpty()) {
                LivingEntity e = who.get(random.nextInt(who.size()));
                if (!(e.entityTags().contains(ACTOR_TAG))) lob(level, vatTop(1.0F), e.position());
            }
        }
        if (t % 40 == 0) sound(DungeonBossRegistry.SND_ALC_BOIL.get(), 1.6F);
        if (t >= NEUT_TICKS) meltdown(level);
    }

    private void coat(ServerLevel level, LivingEntity e, int color) {
        int[] c = coats.get(e.getUUID());
        if (c != null && c[0] == color) {
            c[1] = tickCount + COAT_TICKS;
            return;
        }
        coats.put(e.getUUID(), new int[]{color, tickCount + COAT_TICKS});
        DungeonHazardEntity old = coatFx.remove(e.getUUID());
        if (old != null) old.discard();
        coatFx.put(e.getUUID(), hazard(level, DungeonHazardEntity.VISUAL, color == 0 ? DungeonHazardEntity.ALC_ENDUIT_A : DungeonHazardEntity.ALC_ENDUIT_B,
                e.position(), 0.9F, COAT_TICKS + 20, 0, 0));
        soundAt(e.position(), DungeonBossRegistry.SND_ALC_COAT.get(), 2.0F, color == 0 ? 1.05F : 0.9F);
        reagent(level, color, e.position().add(0, 1.0, 0), 14, 0.4);
        if (e instanceof ServerPlayer sp) sp.sendOverlayMessage(net.minecraft.network.chat.Component.literal(color == 0 ? "§aArme enduite d'acide" : "§5Arme enduite de base"));
    }

    private void uncoat(LivingEntity e) {
        coats.remove(e.getUUID());
        DungeonHazardEntity fx = coatFx.remove(e.getUUID());
        if (fx != null) fx.discard();
    }

    /** Un coup pendant la neutralisation : sans enduit, rien ; meme reactif, reaction violente ; reactif oppose, neutralise. */
    private void neutHit(ServerLevel level, LivingEntity who) {
        int[] c = coats.get(who.getUUID());
        if (c == null) {
            if (tickCount - lastBlockMsg > 60) {
                lastBlockMsg = tickCount;
                warn(level, "L'enveloppe " + (ph == 0 ? "acide" : "basique") + " absorbe le coup : enduisez-vous " + (ph == 0 ? "de base (violet)" : "d'acide (vert)") + " !");
            }
            level.playSound(null, getX(), getY() + 2, getZ(), SoundEvents.SHIELD_BLOCK.value(), SoundSource.HOSTILE, 1.0F, 0.6F);
            return;
        }
        if (tickCount - lastNeut < 20) return;
        uncoat(who);
        if (c[0] == ph) {                                             // meme reactif : la reaction lui explose au visage
            wrongOnce = true;
            lastBlast = tickCount;
            Vec3 at = who.position();
            soundAt(at, DungeonBossRegistry.SND_ALC_BLAST.get(), 2.6F, 1.0F);
            hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.ALC_EXPLO, at, 2.6F, 20, 0, 0);
            level.sendParticles(ParticleTypes.EXPLOSION, at.x, at.y + 1, at.z, 1, 0, 0, 0, 0);
            reagent(level, ph, at.add(0, 1, 0), 24, 0.6);
            if (who instanceof ServerPlayer) {
                com.mmorpg.combat.RpgCombat.mobHit(this, who, 1.0 * damageMultiplier());
                Vec3 push = at.subtract(position()).multiply(1, 0, 1).normalize().scale(1.2);
                who.push(push.x, 0.5, push.z);
                who.needsSync = true;
                heal(getMaxHealth() * 0.02F);
            }
            warn(level, "Même réactif : réaction violente ! Il faut le réactif OPPOSÉ.");
            return;
        }
        lastNeut = tickCount;
        neutCount++;
        Vec3 v = vatTop(1.0F);
        soundAt(v, DungeonBossRegistry.SND_ALC_NEUTRAL.get(), 2.8F, 0.9F + neutCount * 0.06F);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.ALC_NEUTRE, ground(level, position()), 5.0F, 30, 0, 0);
        steam(level, v, 30, 1.0);
        if (neutCount >= NEUT_NEEDED) {
            vatBroken(level);
            return;
        }
        ph = 1 - ph;
        placeDome(level);
        bathTurn++;
        placeBaths(level, random.nextInt(2));
        sound(DungeonBossRegistry.SND_ALC_CRY.get(), 2.4F);
        playAnim(AlchimereAnims.DEGATS);
        Scheduler.later(level, AlchimereAnims.LENGTH_TICKS[AlchimereAnims.DEGATS], () -> {
            if (isAlive() && neutStart >= 0) playAnim(AlchimereAnims.NEUTRALISATION);
        });
        warn(level, "Neutralisé (" + neutCount + "/" + NEUT_NEEDED + ") ! Alchimère passe " + (ph == 0 ? "à l'acide (vert)" : "à la base (violet)") + " !");
    }

    private void vatBroken(ServerLevel level) {
        Vec3 c = vatTop(1.0F);
        soundAt(c, DungeonBossRegistry.SND_ALC_VAT_BREAK.get(), 3.0F, 1.0F);
        steam(level, c, 40, 1.2);
        acid(level, c, 30, 1.0);
        endNeut();
        warn(level, "La cuve se fend : Alchimère est exposé !");
        sound(DungeonBossRegistry.SND_ALC_CRY.get(), 2.6F);
        playAnim(AlchimereAnims.DEGATS);
        immobile(60);
        expose(140);
        hazard(level, DungeonHazardEntity.VISUAL, DungeonHazardEntity.ALC_NEUTRE, ground(level, position()), 9.0F, 34, 0, 0);
    }

    /** Temps ecoule : le reacteur fond, une vague d'acide balaie toute la salle (a sauter) ; il reprend des forces. */
    private void meltdown(ServerLevel level) {
        warn(level, "Fusion du réacteur !");
        sound(DungeonBossRegistry.SND_ALC_ROAR.get(), 3.0F);
        sound(DungeonBossRegistry.SND_ALC_DELUGE.get(), 3.0F);
        hazard(level, DungeonHazardEntity.WAVE, DungeonHazardEntity.ALC_VAGUE, ground(level, position()), 24.0F, 50, 34, 2.2).effects(0.8, 60);
        heal(getMaxHealth() * 0.08F);
        endNeut();
    }

    private void endNeut() {
        neutStart = -1;
        if (dome != null) dome.discard();
        dome = null;
        for (DungeonHazardEntity b : baths) b.discard();
        baths.clear();
        bathPos.clear();
        bathColor.clear();
        for (DungeonHazardEntity fx : coatFx.values()) fx.discard();
        coatFx.clear();
        coats.clear();
        setBarShield(false);
        release();
        stopAnim(AlchimereAnims.NEUTRALISATION);
    }

    private @Nullable LivingEntity nearestActor(ServerLevel level, Vec3 c) {
        LivingEntity best = null;
        for (LivingEntity e : actors(level, 30)) if (best == null || e.distanceToSqr(c) < best.distanceToSqr(c)) best = e;
        return best;
    }

    /** Vitrine : le figurant va s'enduire dans un bain (la premiere fois, du meme reactif : explosion), puis revient frapper. */
    @Override
    public @Nullable Vec3 actorSpot() {
        if (neutStart < 0 || bathPos.isEmpty() || !(level() instanceof ServerLevel sl)) return null;
        if (tickCount - lastNeut < 26 || tickCount - lastBlast < 30) return null;   // il regarde l'effet avant de repartir
        LivingEntity actor = nearestActor(sl, neutCenter);
        int[] c = actor == null ? null : coats.get(actor.getUUID());
        if (c != null) {
            Vec3 d = actor.position().subtract(neutCenter).multiply(1, 0, 1);
            if (d.lengthSqr() < 0.01) d = new Vec3(0, 0, -1);
            return neutCenter.add(d.normalize().scale(2.5));
        }
        int want = wrongOnce ? 1 - ph : ph;
        Vec3 best = null;
        for (int k = 0; k < bathPos.size(); k++) {
            if (bathColor.get(k) != want) continue;
            Vec3 b = bathPos.get(k);
            if (best == null || (actor != null && actor.distanceToSqr(b) < actor.distanceToSqr(best))) best = b;
        }
        return best;
    }

    @Override
    public boolean showcaseStrike() {
        if (neutStart < 0 || !(level() instanceof ServerLevel sl)) return false;
        LivingEntity actor = nearestActor(sl, neutCenter);
        return actor != null && coats.containsKey(actor.getUUID()) && actor.position().subtract(neutCenter).horizontalDistance() < 3.2;
    }

    @Override
    protected void onPhaseChange(ServerLevel level, int phase) {
        super.onPhaseChange(level, phase);
        if (phase >= 2 && neutStart < 0) Scheduler.later(level, 20, () -> {
            if (isAlive() && neutStart < 0) forceMove(level, "neutralisation");
        });
    }

    @Override
    public void hazardEvent(ServerLevel level, DungeonHazardEntity h, int event, int step) {
        Vec3 c = h.position();
        if (event == DungeonHazardEntity.EV_PULSE && h.style() == DungeonHazardEntity.ALC_FLAQUE) {
            if (random.nextInt(3) == 0) level.sendParticles(p(GLINT, PALE), c.x, c.y + 0.1, c.z, 2, h.radius() * 0.4, 0.05, h.radius() * 0.4, 0.01);
            return;
        }
        if (event != DungeonHazardEntity.EV_STRIKE) return;
        switch (h.style()) {
            case DungeonHazardEntity.ALC_PINCE -> {
                acid(level, c.add(0, 0.3, 0), 24, 1.2);
                level.sendParticles(p(SPARK, BRASS), c.x, c.y + 0.3, c.z, 10, 0.8, 0.2, 0.8, 0.2);
                level.sendParticles(ParticleTypes.EXPLOSION, c.x, c.y + 0.4, c.z, 1, 0, 0, 0, 0);
            }
            case DungeonHazardEntity.ALC_JET -> {
                if (step % 2 == 0) {
                    Vec3 q = h.linePoint(step);
                    level.sendParticles(p(DUST, ACID), q.x, q.y + 0.6, q.z, 3, 0.3, 0.3, 0.3, 0.04);
                }
            }
            case DungeonHazardEntity.ALC_GEYSER -> {
                if (random.nextInt(2) == 0) soundAt(c, DungeonBossRegistry.SND_ALC_GEYSER.get(), 2.0F, 0.9F + random.nextFloat() * 0.2F);
                level.sendParticles(p(DUST, ACID), c.x, c.y + 1.5, c.z, 20, 0.4, 1.4, 0.4, 0.12);
                level.sendParticles(p(GLINT, PALE), c.x, c.y + 2.5, c.z, 8, 0.4, 1.2, 0.4, 0.05);
            }
            case DungeonHazardEntity.ALC_BULLE -> {
                if (random.nextInt(2) == 0) soundAt(c, DungeonBossRegistry.SND_ALC_BUBBLE.get(), 1.8F, 0.85F + random.nextFloat() * 0.3F);
                acid(level, c.add(0, 0.8, 0), 12, 0.6);
            }
            case DungeonHazardEntity.ALC_VAGUE -> {
                if (step == 0) acid(level, c.add(0, 0.3, 0), 12, 0.8);
            }
            default -> {
            }
        }
    }

    // ------------------------------------------------------------------------------------------ reactions, sons

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        if (neutStart >= 0 && !source.is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY)) {
            Entity src = source.getEntity();
            LivingEntity who = null;
            if (src instanceof ServerPlayer sp && sp.isSpectator()) who = nearestActor(level, neutCenter);
            else if (src instanceof LivingEntity le) who = le;
            if (who != null) neutHit(level, who);
            return false;
        }
        return super.hurtServer(level, source, amount);
    }

    @Override
    public void die(DamageSource source) {
        if (level() instanceof ServerLevel sl) {
            acid(sl, vatTop(1.0F), 50, 1.4);
            steam(sl, vatTop(1.0F), 30, 1.2);
            hazard(sl, DungeonHazardEntity.VISUAL, DungeonHazardEntity.ALC_FLAQUE, position(), 4.0F, 120, 0, 0);
        }
        endNeut();
        super.die(source);
    }

    @Override
    public void tick() {
        super.tick();
        if (this.level().isClientSide()) DungeonBossFx.alchimereTick(this);
    }

    public boolean neutralizing() {
        return barShielded();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(DungeonBossRegistry.SND_ALC_STEP.get(), 0.6F, 0.9F + random.nextFloat() * 0.2F);
    }

    @Override
    protected @Nullable SoundEvent getAmbientSound() {
        return DungeonBossRegistry.SND_ALC_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 160;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return DungeonBossRegistry.SND_ALC_CRY.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return DungeonBossRegistry.SND_ALC_DEATH.get();
    }
}
