package com.mmorpg.entity.donjon;

import com.mmorpg.combat.CrowdControl;
import com.mmorpg.combat.RpgCombat;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;

/**
 * Zone au sol des boss de donjon. Le comportement ({@link #kind()}) est commun, l'aspect ({@link #style()}) propre a chaque boss
 * (dessine par {@code DungeonHazardRenderer}) ; le boss proprietaire recoit les instants forts ({@link DungeonBoss#hazardEvent})
 * pour y jouer ses sons et ses particules.
 * <ul>
 *   <li>{@link #IMPACT} : annonce pendant {@code delay} ticks, puis frappe une fois dans le rayon (projette en l'air).</li>
 *   <li>{@link #WAVE} : anneau qui s'etend jusqu'au rayon en {@code delay} ticks ; touche une fois au passage, sauf qui saute
 *       par-dessus.</li>
 *   <li>{@link #LINE} : pointes qui jaillissent l'une apres l'autre le long de sa direction (yRot), tous les {@link #LINE_STEP}
 *       blocs, a partir de {@code delay} ; rayon = longueur.</li>
 *   <li>{@link #POOL} : flaque qui blesse et ralentit toutes les 10 ticks a partir de {@code delay}.</li>
 *   <li>{@link #VISUAL} : purement visuelle.</li>
 * </ul>
 */
public class DungeonHazardEntity extends Entity {
    public static final int IMPACT = 0, WAVE = 1, LINE = 2, POOL = 3, VISUAL = 4;
    public static final double LINE_STEP = 1.1;
    /** Aspects de Geodrax : stalactite qui tombe (impact), ligne de cristaux, onde de resonance, fissures lumineuses. */
    public static final int GEO_STALACTITE = 0, GEO_SPIKES = 1, GEO_WAVE = 2, GEO_CRACKS = 3;
    /** Aspects de Morvran : boulet du vaisseau fantome (impact), lame de fond (onde), flaque d'eau noire, nappe de brume,
     *  eclaboussure fendue (ancre qui frappe le pont). */
    public static final int GAL_BOULET = 4, GAL_VAGUE = 5, GAL_FLAQUE = 6, GAL_BRUME = 7, GAL_FRACAS = 8;
    /** Aspects de Mycorhize : ligne de racines qui jaillissent, vesse-de-loup lancee (impact), nuage de spores (flaque), onde de
     *  mycelium, terre qui creve (impact : il jaillit dessous), filaments luisants au sol. */
    public static final int MYC_RACINES = 9, MYC_VESSE = 10, MYC_NUAGE = 11, MYC_ONDE = 12, MYC_TERTRE = 13, MYC_FILAMENTS = 14;
    /** Aspects de Ronceraine : ronces qui jaillissent en cercle (impact, enserrent), cosse de graines (impact), roncier au sol
     *  (flaque), essaim qui pourchasse (flaque mobile), petales tranchants (impact), liane qui fuse (visuel, rayon = longueur),
     *  rayon de soleil (visuel), eclosion solaire (onde). */
    public static final int RON_RONCES = 15, RON_COSSE = 16, RON_RONCIER = 17, RON_ESSAIM = 18, RON_PETALES = 19, RON_LIANE = 20,
            RON_RAYON = 21, RON_ECLOSION = 22;
    /** Aspects de Vesperal : fumee d'encens (flaque), onde d'accord (onde a sauter), colonne d'ame du glas (impact), ligne de fugue
     *  (impact allonge, rayon = longueur), note funebre qui tombe (impact), refuge de lumiere des cierges (visuel), dies irae (salle
     *  entiere, visuel), onde du requiem (onde). */
    public static final int VES_FUMEE = 23, VES_ACCORD = 24, VES_GLAS = 25, VES_FUGUE = 26, VES_NOTE = 27, VES_CIERGES = 28, VES_DIES = 29,
            VES_REQUIEM = 30;
    /** Fornax : failles de lave (choc du marteau), coulee de metal, flaque brulante, onde de chaleur, enclume qui tombe,
     *  faille de la fournaise, onde d'une enclume runique. */
    public static final int FOR_FAILLE = 31, FOR_COULEE = 32, FOR_FLAQUE = 33, FOR_CHALEUR = 34, FOR_ENCLUME = 35, FOR_FOURNAISE = 36, FOR_FRAPPE = 37;
    /** Liane de communion de Ronceraine (visuel suivi : origine = la reine, lacet et rayon = vers le joueur lie ; delai = tension
     *  0-100) ; trait du foyer de Fornax (visuel, rayon = rayon du cercle). */
    public static final int RON_LIEN = 44, FOR_FOYER = 45;
    /** Ysolde : coup d'eventail (visuel, secteur), brume de valse (ligne), onde de soupir (onde), lustre qui tombe (impact), couple
     *  de danseurs fantomes qui traverse la salle (ligne), rideau d'ombre qui se tire (ligne), nappe de brume (visuel), main
     *  d'ombre qui jaillit du parquet (impact), piste du bal des spectres (visuel, rayon = rayon de la ronde). */
    public static final int YSO_EVENTAIL = 46, YSO_VALSE = 47, YSO_SOUPIR = 48, YSO_LUSTRE = 49, YSO_DANSEUR = 50, YSO_RIDEAU = 51,
            YSO_BRUME = 52, YSO_OMBRE = 53, YSO_BAL = 54;
    /** Jadeon : paume de jade (impact), dragon d'esprit (ligne), porte de lune (impact ; sure : visuel dore), anneau de jade (onde),
     *  petales tranchants (ligne), regard de l'empereur (visuel suivi, secteur), gangue de jade (visuel, petrification), mandala de
     *  meditation (visuel), onde du gong (visuel). */
    public static final int JAD_PAUME = 55, JAD_DRAGON = 56, JAD_PORTE = 57, JAD_PORTE_SURE = 58, JAD_ANNEAU = 59, JAD_PETALE = 60,
            JAD_REGARD = 61, JAD_PETRIF = 62, JAD_MANDALA = 63, JAD_GONG = 64;
    /** Alchimere : eclaboussure de la pince (impact), jet d'acide (ligne), flaque d'acide (flaque), geyser (impact), bulle de reaction
     *  (impact), vague d'acide (onde), bain de reactif acide / basique (visuel), enveloppe de pH acide / basique (visuel suivi), enduit
     *  acide / basique (visuel suivi, aux pieds), neutralisation (visuel, vapeur blanche), reaction violente (visuel). */
    public static final int ALC_PINCE = 65, ALC_JET = 66, ALC_FLAQUE = 67, ALC_GEYSER = 68, ALC_BULLE = 69, ALC_VAGUE = 70, ALC_BAIN_A = 71,
            ALC_BAIN_B = 72, ALC_DOME_A = 73, ALC_DOME_B = 74, ALC_ENDUIT_A = 75, ALC_ENDUIT_B = 76, ALC_NEUTRE = 77, ALC_EXPLO = 78;
    /** Aspects de Thalassar : morsure (impact, gerbe d'eau), trombe d'eau (ligne), tourbillon qui aspire (flaque), queue qui
     *  jaillit du sol (impact), bloc de corail qui tombe (impact), raz-de-maree (onde), gouffre des abysses (visuel), eclat de
     *  bulle (visuel), bulle renvoyee qui lui eclate dessus (visuel). */
    public static final int THA_MORSURE = 79, THA_TROMBE = 80, THA_TOURBILLON = 81, THA_QUEUE = 82, THA_CORAIL = 83, THA_RAZ = 84, THA_ABYSSE = 85,
            THA_ECLAT = 86, THA_RENVOI = 87;
    /** Aspects de Palimpseste : claque (impact, onde arcane), pages tranchantes (ligne), flaque d'encre, cercle de runes
     *  (impact), livre qui tombe (impact), tempete de pages (onde) ; enigme : sceau au sol (symbole = lacet / 90), enonce
     *  (le sceau a trouver, au-dessus de lui), lecture juste (colonne d'or), sceau faux (eruption d'encre), grimoire ouvert
     *  sous lui (cercle d'apparition et de l'enigme). */
    public static final int PAL_CLAQUE = 88, PAL_PAGES = 89, PAL_ENCRE = 90, PAL_RUNE = 91, PAL_LIVRE = 92, PAL_TEMPETE = 93, PAL_SCEAU = 94,
            PAL_ENONCE = 95, PAL_JUSTE = 96, PAL_FAUX = 97, PAL_GRIMOIRE = 98;
    /** Aspects d'Invictus : taille (arc), charge du scutum (sillon de sable ; aussi onde de sable), pilum (cible + javelot),
     *  sable projete (eventail), lion spectral (ligne), saut (cratere) ; les jeux : epreuve du glaive, epreuve du lion, foule
     *  fantome des gradins, faveur (couronne de laurier, esquives = lacet / 20), pouce baisse, acclamation, huee. */
    public static final int INV_TAILLE = 99, INV_CHARGE = 100, INV_PILUM = 101, INV_SABLE = 102, INV_LION = 103, INV_SAUT = 104, INV_EPREUVE = 105,
            INV_EPREUVE_LION = 106, INV_FOULE = 107, INV_FAVEUR = 108, INV_POUCE = 109, INV_ACCLAME = 110, INV_HUEE = 111;
    /** Aspects du Grand Cadran : taille de l'aiguille-lame, fauche du balancier, roue dentee (ligne), onde du carillon, temps
     *  fige, spirale du rembobinage, impact ; l'heure juste : cadran au sol, aiguilles couchees (angle en dixiemes de degre dans
     *  le delai, +4000 si a l'heure), heure a atteindre (lacet = heure * 4 + quart), trotteuse (vitesse * 100 dans le delai),
     *  aiguille qui s'enclenche, mecanisme grippe. */
    public static final int CAD_TAILLE = 112, CAD_BALANCIER = 113, CAD_ROUAGE = 114, CAD_GLAS = 115, CAD_FIGE = 116, CAD_SPIRALE = 117, CAD_IMPACT = 118,
            CAD_SOL = 119, CAD_AIG_H = 120, CAD_AIG_M = 121, CAD_HEURE = 122, CAD_TROTTEUSE = 123, CAD_CLAC = 124, CAD_GRIPPE = 125;
    /** Aspects de l'Oeil du Cyclone : javelot de foudre (fourches au sol), cone de rafale, eclair (cible puis foudre), tornade
     *  (ligne), grele (sol gele), onde de tonnerre, impact ; l'oeil du cyclone : mur de cyclone, courants ascendants (lacet = angle
     *  de depart, vitesse * 100 dans le delai, rayon = orbite), oeil frappe, souffle de l'oeil, effondrement. */
    public static final int CYC_FOUDRE = 126, CYC_RAFALE = 127, CYC_ECLAIR = 128, CYC_TORNADE = 129, CYC_GRELE = 130, CYC_TONNERRE = 131, CYC_IMPACT = 132,
            CYC_MUR = 133, CYC_COURANT = 134, CYC_OEIL = 135, CYC_SOUFFLE = 136, CYC_CHUTE = 137;
    /** Aspects du Coeur du Silence : main de pierre (sol fendu), cri muet (cone), onde d'echo, battement (onde), main qui jaillit,
     *  cloche de silence (flaque) ; le labyrinthe d'echos : mur circulaire (lacet = centre de la breche), battement qui revele
     *  les murs (onde repetee), mur touche (lacet = angle du point touche, rayon = rayon du mur), eclat du coeur, effondrement. */
    public static final int SIL_FRAPPE = 138, SIL_CRI = 139, SIL_ONDE = 140, SIL_BATTEMENT = 141, SIL_MAIN = 142, SIL_CHAPE = 143, SIL_MUR = 144,
            SIL_PULSE = 145, SIL_TOUCHE = 146, SIL_COEUR = 147, SIL_CHUTE = 148;
    /** Instants transmis au boss : apparition, frappe (impact, pointe, passage de l'onde), pulsation d'une flaque. */
    public static final int EV_SPAWN = 0, EV_STRIKE = 1, EV_PULSE = 2;
    private static final EntityDataAccessor<Integer> KIND = SynchedEntityData.defineId(DungeonHazardEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> STYLE = SynchedEntityData.defineId(DungeonHazardEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Float> RADIUS = SynchedEntityData.defineId(DungeonHazardEntity.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Integer> LIFE = SynchedEntityData.defineId(DungeonHazardEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> DELAY = SynchedEntityData.defineId(DungeonHazardEntity.class, EntityDataSerializers.INT);
    private final Set<UUID> struck = new HashSet<>();
    private @Nullable UUID ownerId;
    private @Nullable LivingEntity owner;
    private double damageMult = 1.0, lift = 0.4;
    private int slow;

    public DungeonHazardEntity(EntityType<?> type, Level level) {
        super(type, level);
        this.noPhysics = true;
    }

    /** Pose une zone : comportement, aspect, rayon (longueur pour une ligne), duree, delai, degats (multiplicateur du boss). */
    public static DungeonHazardEntity spawn(ServerLevel level, @Nullable LivingEntity owner, int kind, int style, Vec3 pos, float radius, int life, int delay,
                                            double damageMult) {
        DungeonHazardEntity h = new DungeonHazardEntity(DungeonBossRegistry.HAZARD.get(), level);
        h.owner = owner;
        h.ownerId = owner != null ? owner.getUUID() : null;
        h.entityData.set(KIND, kind);
        h.entityData.set(STYLE, style);
        h.entityData.set(RADIUS, radius);
        h.entityData.set(LIFE, life);
        h.entityData.set(DELAY, delay);
        h.damageMult = damageMult;
        h.setPos(pos.x, pos.y + 0.02, pos.z);
        return h;
    }

    /** Hauteur de projection a la frappe et lenteur infligee (ticks). */
    public DungeonHazardEntity effects(double lift, int slowTicks) {
        this.lift = lift;
        this.slow = slowTicks;
        return this;
    }

    /** Zone qui suit (lien, rayon de vise...) : nouvelle longueur et valeur affichee (dans le champ du delai). */
    public void retarget(float radius, int shown) {
        this.entityData.set(RADIUS, radius);
        this.entityData.set(DELAY, shown);
    }

    public DungeonHazardEntity facing(float yaw) {
        this.setYRot(yaw);
        return this;
    }

    public int kind() {
        return this.entityData.get(KIND);
    }

    public int style() {
        return this.entityData.get(STYLE);
    }

    public float radius() {
        return this.entityData.get(RADIUS);
    }

    public int life() {
        return this.entityData.get(LIFE);
    }

    public int delay() {
        return this.entityData.get(DELAY);
    }

    /** Nombre de pointes d'une ligne. */
    public int lineCount() {
        return Math.max(1, (int) (radius() / LINE_STEP));
    }

    /** Position de la pointe i d'une ligne. */
    public Vec3 linePoint(int i) {
        float yaw = this.getYRot() * Mth.DEG_TO_RAD;
        double d = 1.2 + i * LINE_STEP;
        return new Vec3(getX() - Mth.sin(yaw) * d, getY(), getZ() + Mth.cos(yaw) * d);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(KIND, IMPACT);
        builder.define(STYLE, 0);
        builder.define(RADIUS, 1.5F);
        builder.define(LIFE, 40);
        builder.define(DELAY, 20);
    }

    private @Nullable DungeonBoss boss() {
        return owner instanceof DungeonBoss b ? b : null;
    }

    @Override
    public void tick() {
        super.tick();
        if (this.level().isClientSide()) {
            DungeonBossFx.hazardTick(this);
            return;
        }
        ServerLevel level = (ServerLevel) this.level();
        if (owner == null && ownerId != null && level.getEntity(ownerId) instanceof LivingEntity o) owner = o;
        DungeonBoss b = boss();
        if (tickCount == 1 && b != null) b.hazardEvent(level, this, EV_SPAWN, 0);
        int d = delay();
        switch (kind()) {
            case IMPACT -> {
                if (tickCount == d) {
                    if (b != null) b.hazardEvent(level, this, EV_STRIKE, 0);
                    for (LivingEntity e : victims(level, radius(), 3.0)) strike(e);
                }
            }
            case WAVE -> {
                if (tickCount <= d) {
                    double r = radius() * tickCount / (double) Math.max(1, d);
                    for (LivingEntity e : victims(level, r + 0.4, 2.0)) {
                        double dist = Math.hypot(e.getX() - getX(), e.getZ() - getZ());
                        if (dist < r - 1.1 || e.getY() > getY() + 0.9) continue;           // derriere l'onde, ou en l'air : sauve
                        if (struck.add(e.getUUID())) strike(e);
                    }
                    if (tickCount % 4 == 0 && b != null) b.hazardEvent(level, this, EV_STRIKE, tickCount);
                }
            }
            case LINE -> {
                int i = tickCount - d;
                if (i >= 0 && i < lineCount()) {
                    Vec3 p = linePoint(i);
                    if (b != null) b.hazardEvent(level, this, EV_STRIKE, i);
                    AABB box = new AABB(p.x - 1.2, p.y - 1, p.z - 1.2, p.x + 1.2, p.y + 2.5, p.z + 1.2);
                    for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, box, this::canHurt)) {
                        if (Math.hypot(e.getX() - p.x, e.getZ() - p.z) > 1.1 + e.getBbWidth() / 2) continue;
                        if (struck.add(e.getUUID())) strike(e);
                    }
                }
            }
            case POOL -> {
                if (tickCount >= d && (tickCount - d) % 10 == 0 && tickCount < life() - 8) {
                    if (b != null) b.hazardEvent(level, this, EV_PULSE, tickCount);
                    for (LivingEntity e : victims(level, radius(), 1.5)) {
                        hurt(e, damageMult);
                        e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 25, 1), this);
                        if (style() == MYC_NUAGE) e.addEffect(new MobEffectInstance(MobEffects.POISON, 50, 0), this);
                        if (style() == RON_ESSAIM) e.addEffect(new MobEffectInstance(MobEffects.POISON, 40, 0), this);
                    }
                }
            }
            default -> {
            }
        }
        if (tickCount >= life()) this.discard();
    }

    private void strike(LivingEntity e) {
        hurt(e, damageMult);
        if (slow > 0) e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, slow, 2), this);
        if (lift > 0 && CrowdControl.allow(e)) {
            Vec3 away = new Vec3(e.getX() - getX(), 0, e.getZ() - getZ());
            away = away.lengthSqr() < 1e-4 ? Vec3.ZERO : away.normalize().scale(0.35);
            e.setDeltaMovement(e.getDeltaMovement().multiply(0.3, 0, 0.3).add(away.x, lift, away.z));
            e.needsSync = true;
        }
    }

    private void hurt(LivingEntity e, double mult) {
        if (owner != null) RpgCombat.mobHit(owner, e, mult);
        else e.hurt(this.damageSources().magic(), 3.0F);
        if (boss() != null) boss().hitsLanded++;
    }

    private boolean canHurt(LivingEntity e) {
        return DungeonBoss.canHurt(owner, e);
    }

    private List<LivingEntity> victims(ServerLevel level, double r, double height) {
        AABB box = new AABB(getX() - r, getY() - 1, getZ() - r, getX() + r, getY() + height, getZ() + r);
        return level.getEntitiesOfClass(LivingEntity.class, box, e -> canHurt(e) && Math.hypot(e.getX() - getX(), e.getZ() - getZ()) <= r + e.getBbWidth() / 2);
    }

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        return false;
    }

    @Override
    public boolean isPickable() {
        return false;
    }

    @Override
    public PushReaction getPistonPushReaction() {
        return PushReaction.IGNORE_ENTITY;
    }

    @Override
    protected void readAdditionalSaveData(ValueInput input) {
    }

    @Override
    protected void addAdditionalSaveData(ValueOutput output) {
    }
}
