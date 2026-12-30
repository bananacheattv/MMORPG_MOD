package com.mmorpg.client.model.donjon;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.entity.donjon.DungeonHazardEntity;
import com.mmorpg.entity.donjon.GeodraxEntity;
import com.mmorpg.entity.donjon.MorvranEntity;
import com.mmorpg.entity.donjon.MycorhizeEntity;
import com.mmorpg.entity.donjon.RonceraineEntity;
import com.mmorpg.entity.donjon.VesperalEntity;
import com.mmorpg.entity.donjon.FornaxEntity;
import com.mmorpg.entity.donjon.YsoldeEntity;
import com.mmorpg.entity.donjon.JadeonEntity;
import com.mmorpg.entity.donjon.AlchimereEntity;
import com.mmorpg.entity.donjon.ThalassarEntity;
import com.mmorpg.entity.donjon.PalimpsesteEntity;
import com.mmorpg.entity.donjon.InvictusEntity;
import com.mmorpg.entity.donjon.CadranEntity;
import com.mmorpg.entity.donjon.CycloneEntity;
import com.mmorpg.entity.donjon.SilenceEntity;
import org.joml.Quaternionf;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import org.joml.Vector3f;

import java.util.Random;

/**
 * Zones au sol des boss de donjon, dessinees selon leur aspect ({@link DungeonHazardEntity#style()}).
 * <ul>
 *   <li>Stalactite (Geodrax) : cercle fissure qui tourne et clignote de plus en plus vite, ombre qui grossit ; la stalactite
 *       tombe les 7 derniers ticks, se fiche dans le sol, puis s'y enfonce.</li>
 *   <li>Ligne de cristaux (Geodrax) : chaque prisme jaillit a son tour (2 ticks, leger rebond), reste, puis rentre.</li>
 *   <li>Onde de resonance (Geodrax) : anneau et rideau de lumiere qui s'etendent au ras du sol (hauteur d'un saut).</li>
 *   <li>Fissures (Geodrax) : etoile de failles lumineuses qui s'ouvre et s'eteint lentement.</li>
 * </ul>
 */
public class DungeonHazardRenderer extends EntityRenderer<DungeonHazardEntity, DungeonHazardRenderer.State> {
    private static final Identifier GEO_CIRCLE = tex("geodrax/cercle"), GEO_STALACTITE = tex("geodrax/stalactite"),
            GEO_SPIKE = tex("geodrax/pointe"), GEO_WAVE = tex("geodrax/onde"), GEO_CRACKS = tex("geodrax/fissures");
    private static final Identifier GAL_BALL = tex("morvran/boulet"), GAL_TARGET = tex("morvran/cercle_canon"), GAL_FOAM = tex("morvran/ecume"),
            GAL_POOL = tex("morvran/flaque"), GAL_SPLASH = tex("morvran/eclaboussure");
    private static final Identifier MYC_ROOT = tex("mycorhize/racine"), MYC_PUFF = tex("mycorhize/vesse"), MYC_TARGET = tex("mycorhize/cercle_spore"),
            MYC_CLOUD = tex("mycorhize/nuage"), MYC_PULSE = tex("mycorhize/onde"), MYC_THREADS = tex("mycorhize/filaments"),
            MYC_EARTH = tex("mycorhize/terre");
    private static final Identifier RON_THORN = tex("ronceraine/ronce"), RON_TARGET = tex("ronceraine/cercle_epines"), RON_POD = tex("ronceraine/cosse"),
            RON_BRAMBLE = tex("ronceraine/roncier"), RON_PETAL = tex("ronceraine/petale"), RON_PETAL_RING = tex("ronceraine/cercle_petales"),
            RON_BEE = tex("ronceraine/abeille"), RON_BEAM = tex("ronceraine/rayon"), RON_BLOOM = tex("ronceraine/eclosion");
    private static final Identifier VES_CHORD = tex("vesperal/onde_accord"), VES_KNELL = tex("vesperal/cercle_glas"), VES_COLUMN = tex("vesperal/colonne_ame"),
            VES_SMOKE = tex("vesperal/fumee"), VES_NOTE = tex("vesperal/note"), VES_FUGUE = tex("vesperal/ligne_fugue"),
            VES_CANDLES = tex("vesperal/cercle_cierges"), VES_REQUIEM = tex("vesperal/requiem");
    private static final Identifier FOR_CIRCLE = tex("fornax/cercle_forge"), FOR_CRACKS = tex("fornax/failles"), FOR_FLOW = tex("fornax/coulee"),
            FOR_POOL = tex("fornax/flaque"), FOR_WAVE = tex("fornax/onde_chaleur"), FOR_ANVIL = tex("fornax/enclume");
    private static final Identifier YSO_CIRCLE = tex("ysolde/cercle_lustre"), YSO_WALTZ = tex("ysolde/valse"), YSO_MIST = tex("ysolde/brume"),
            YSO_SIGH = tex("ysolde/onde_soupir"), YSO_CURTAIN = tex("ysolde/rideau"), YSO_FAN = tex("ysolde/eventail"), YSO_CHANDELIER = tex("ysolde/lustre"),
            YSO_DANCER = tex("ysolde/danseur"), YSO_HAND = tex("ysolde/ombre");
    private static final Identifier JAD_PALM = tex("jadeon/paume"), JAD_HEAD = tex("jadeon/dragon_tete"), JAD_SCALES = tex("jadeon/ecailles"),
            JAD_GATE = tex("jadeon/porte"), JAD_RING = tex("jadeon/anneau"), JAD_PETAL = tex("jadeon/petale"), JAD_GAZE = tex("jadeon/regard"),
            JAD_CRUST = tex("jadeon/petrif"), JAD_MANDALA = tex("jadeon/mandala");
    private static final Identifier ALC_IMPACT = tex("alchimere/impact"), ALC_JET = tex("alchimere/jet"), ALC_POOL = tex("alchimere/flaque"),
            ALC_GEYSER = tex("alchimere/geyser"), ALC_BUBBLE = tex("alchimere/bulle"), ALC_WAVE = tex("alchimere/vague"), ALC_BATH = tex("alchimere/bain"),
            ALC_CIRCLE = tex("alchimere/cercle"), ALC_DOME = tex("alchimere/dome"), ALC_COAT = tex("alchimere/enduit");
    private static final Identifier THA_IMPACT = tex("thalassar/impact"), THA_SPOUT = tex("thalassar/trombe"), THA_SWIRL = tex("thalassar/tourbillon"),
            THA_TAIL = tex("thalassar/queue"), THA_CORAL = tex("thalassar/corail"), THA_WAVE = tex("thalassar/vague"), THA_ABYSS = tex("thalassar/abysse");
    private static final Identifier PAL_SLAM = tex("palimpseste/claque"), PAL_PAGE = tex("palimpseste/page"), PAL_INK = tex("palimpseste/encre"),
            PAL_RUNE = tex("palimpseste/rune"), PAL_BOOK = tex("palimpseste/livre"), PAL_STORM = tex("palimpseste/tempete");
    private static final Identifier INV_SLASH = tex("invictus/taille"), INV_TRAIL = tex("invictus/sillon"), INV_PILUM_TEX = tex("invictus/pilum"),
            INV_TARGET = tex("invictus/cible"), INV_SAND = tex("invictus/sable"), INV_LION_TEX = tex("invictus/lion"), INV_CRATER = tex("invictus/cratere"),
            INV_TRIAL = tex("invictus/epreuve"), INV_GHOST_SWORD = tex("invictus/glaive_fantome"), INV_CROWD = tex("invictus/foule"),
            INV_LAUREL = tex("invictus/laurier"), INV_THUMB = tex("invictus/pouce");
    private static final Identifier CAD_SLASH = tex("cadran/taille"), CAD_FAN = tex("cadran/balancier"), CAD_GEAR = tex("cadran/rouage"),
            CAD_RING = tex("cadran/glas"), CAD_FROZEN = tex("cadran/fige"), CAD_DIAL = tex("cadran/cadran_sol"), CAD_HAND_H = tex("cadran/aiguille_sol_h"),
            CAD_HAND_M = tex("cadran/aiguille_sol_m"), CAD_SECOND = tex("cadran/trotteuse"), CAD_FACE = tex("cadran/heure"), CAD_SPIRAL = tex("cadran/spirale"),
            CAD_HIT = tex("cadran/impact");
    private static final Identifier CYC_FORK = tex("cyclone/foudre_sol"), CYC_BOLT = tex("cyclone/eclair"), CYC_TARGET = tex("cyclone/cible"),
            CYC_GUST = tex("cyclone/rafale"), CYC_WIND = tex("cyclone/vent"), CYC_CLOUD = tex("cyclone/nuee"), CYC_HAIL = tex("cyclone/grele"),
            CYC_HAILSTONE = tex("cyclone/grelon"), CYC_THUNDER = tex("cyclone/tonnerre"), CYC_HIT = tex("cyclone/impact"), CYC_EYE = tex("cyclone/oeil");
    private static final Identifier SIL_WAVE = tex("silence/onde"), SIL_WALL = tex("silence/mur"), SIL_TARGET = tex("silence/cible"),
            SIL_CRACK = tex("silence/fissure"), SIL_HAND = tex("silence/main"), SIL_BELL = tex("silence/chape"), SIL_HUSH = tex("silence/silence_sol"),
            SIL_SCREAM = tex("silence/cri"), SIL_HEART = tex("silence/coeur");
    private static final Identifier[] PAL_SIGILS = {tex("palimpseste/sceau_0"), tex("palimpseste/sceau_1"), tex("palimpseste/sceau_2"), tex("palimpseste/sceau_3")};

    public static class State extends EntityRenderState {
        int kind, style, life, delay, seed;
        float radius, age, yaw;
    }

    private static Identifier tex(String path) {
        return MMORPG.id("textures/entity/" + path + ".png");
    }

    public DungeonHazardRenderer(EntityRendererProvider.Context c) {
        super(c);
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public boolean shouldRender(DungeonHazardEntity entity, Frustum culler, double camX, double camY, double camZ, float partialTicks) {
        return true;
    }

    @Override
    public void extractRenderState(DungeonHazardEntity e, State s, float partial) {
        super.extractRenderState(e, s, partial);
        s.kind = e.kind();
        s.style = e.style();
        s.life = e.life();
        s.delay = e.delay();
        s.radius = e.radius();
        s.age = e.tickCount + partial;
        s.seed = e.getId();
        s.yaw = e.getYRot();
    }

    @Override
    public void submit(State s, PoseStack ps, SubmitNodeCollector out, CameraRenderState camera) {
        switch (s.style) {
            case DungeonHazardEntity.GEO_STALACTITE -> stalactite(s, ps, out);
            case DungeonHazardEntity.GEO_SPIKES -> spikes(s, ps, out);
            case DungeonHazardEntity.GEO_WAVE -> wave(s, ps, out);
            case DungeonHazardEntity.GEO_CRACKS -> cracks(s, ps, out, GEO_CRACKS, GeodraxEntity.AME, GeodraxEntity.PALE);
            case DungeonHazardEntity.GAL_BOULET -> cannonball(s, ps, out, camera.orientation);
            case DungeonHazardEntity.GAL_VAGUE -> swell(s, ps, out);
            case DungeonHazardEntity.GAL_FLAQUE -> pool(s, ps, out);
            case DungeonHazardEntity.GAL_BRUME -> mist(s, ps, out, camera.orientation);
            case DungeonHazardEntity.GAL_FRACAS -> cracks(s, ps, out, GAL_SPLASH, MorvranEntity.GHOST, MorvranEntity.PALE);
            case DungeonHazardEntity.MYC_RACINES -> roots(s, ps, out);
            case DungeonHazardEntity.MYC_VESSE -> puffball(s, ps, out, camera.orientation);
            case DungeonHazardEntity.MYC_NUAGE -> sporeCloud(s, ps, out, camera.orientation);
            case DungeonHazardEntity.MYC_ONDE -> pulse(s, ps, out);
            case DungeonHazardEntity.MYC_TERTRE -> mound(s, ps, out);
            case DungeonHazardEntity.MYC_FILAMENTS -> threads(s, ps, out);
            case DungeonHazardEntity.RON_RONCES -> brambleRing(s, ps, out);
            case DungeonHazardEntity.RON_COSSE -> seedPod(s, ps, out, camera.orientation);
            case DungeonHazardEntity.RON_RONCIER -> thicket(s, ps, out);
            case DungeonHazardEntity.RON_ESSAIM -> swarm(s, ps, out, camera.orientation);
            case DungeonHazardEntity.RON_PETALES -> petalBlades(s, ps, out, camera.orientation);
            case DungeonHazardEntity.RON_LIANE -> vineLash(s, ps, out);
            case DungeonHazardEntity.RON_RAYON -> sunbeam(s, ps, out);
            case DungeonHazardEntity.RON_ECLOSION -> solarBloom(s, ps, out);
            case DungeonHazardEntity.VES_FUMEE -> incense(s, ps, out, camera.orientation);
            case DungeonHazardEntity.VES_ACCORD -> chord(s, ps, out, VES_CHORD, 1.0F);
            case DungeonHazardEntity.VES_REQUIEM -> chord(s, ps, out, VES_REQUIEM, 2.2F);
            case DungeonHazardEntity.VES_GLAS -> knell(s, ps, out);
            case DungeonHazardEntity.VES_FUGUE -> fugue(s, ps, out, camera.orientation);
            case DungeonHazardEntity.VES_NOTE -> fallingNote(s, ps, out, camera.orientation);
            case DungeonHazardEntity.VES_CIERGES -> candleCircle(s, ps, out);
            case DungeonHazardEntity.VES_DIES -> diesIrae(s, ps, out);
            case DungeonHazardEntity.FOR_FAILLE -> cracks(s, ps, out, FOR_CRACKS, FornaxEntity.EMBER, FornaxEntity.HOT);
            case DungeonHazardEntity.FOR_COULEE -> moltenFlow(s, ps, out, camera.orientation, 0.95F, false);
            case DungeonHazardEntity.FOR_FOURNAISE -> moltenFlow(s, ps, out, camera.orientation, 0.6F, true);
            case DungeonHazardEntity.FOR_FLAQUE -> moltenPool(s, ps, out);
            case DungeonHazardEntity.FOR_CHALEUR -> heatWave(s, ps, out, 1.0F);
            case DungeonHazardEntity.FOR_FRAPPE -> heatWave(s, ps, out, 0.7F);
            case DungeonHazardEntity.FOR_ENCLUME -> fallingAnvil(s, ps, out);
            case DungeonHazardEntity.RON_LIEN -> vineTether(s, ps, out, camera.orientation);
            case DungeonHazardEntity.FOR_FOYER -> furnaceMouth(s, ps, out);
            case DungeonHazardEntity.YSO_EVENTAIL -> fanSweep(s, ps, out);
            case DungeonHazardEntity.YSO_VALSE -> waltzTrail(s, ps, out, camera.orientation);
            case DungeonHazardEntity.YSO_SOUPIR -> sighWave(s, ps, out);
            case DungeonHazardEntity.YSO_LUSTRE -> chandelier(s, ps, out, camera.orientation);
            case DungeonHazardEntity.YSO_DANSEUR -> ghostDancers(s, ps, out, camera.orientation);
            case DungeonHazardEntity.YSO_RIDEAU -> curtain(s, ps, out);
            case DungeonHazardEntity.YSO_BRUME -> spectralMist(s, ps, out, camera.orientation);
            case DungeonHazardEntity.YSO_OMBRE -> shadowHand(s, ps, out, camera.orientation);
            case DungeonHazardEntity.YSO_BAL -> ballFloor(s, ps, out);
            case DungeonHazardEntity.JAD_PAUME -> jadePalm(s, ps, out);
            case DungeonHazardEntity.JAD_DRAGON -> jadeDragon(s, ps, out, camera.orientation);
            case DungeonHazardEntity.JAD_PORTE -> moonGate(s, ps, out, false);
            case DungeonHazardEntity.JAD_PORTE_SURE -> moonGate(s, ps, out, true);
            case DungeonHazardEntity.JAD_ANNEAU -> jadeRing(s, ps, out);
            case DungeonHazardEntity.JAD_PETALE -> petalLine(s, ps, out, camera.orientation);
            case DungeonHazardEntity.JAD_REGARD -> emperorGaze(s, ps, out);
            case DungeonHazardEntity.JAD_PETRIF -> jadeCrust(s, ps, out);
            case DungeonHazardEntity.JAD_MANDALA -> mandala(s, ps, out);
            case DungeonHazardEntity.JAD_GONG -> gongWave(s, ps, out);
            case DungeonHazardEntity.ALC_PINCE -> acidSplash(s, ps, out);
            case DungeonHazardEntity.ALC_JET -> acidJet(s, ps, out);
            case DungeonHazardEntity.ALC_FLAQUE -> acidPool(s, ps, out);
            case DungeonHazardEntity.ALC_GEYSER -> acidGeyser(s, ps, out);
            case DungeonHazardEntity.ALC_BULLE -> reactionBubble(s, ps, out, camera.orientation);
            case DungeonHazardEntity.ALC_VAGUE -> acidWave(s, ps, out);
            case DungeonHazardEntity.ALC_BAIN_A -> reagentBath(s, ps, out, AlchimereEntity.ACID, AlchimereEntity.PALE);
            case DungeonHazardEntity.ALC_BAIN_B -> reagentBath(s, ps, out, AlchimereEntity.BASE, AlchimereEntity.BASE_PALE);
            case DungeonHazardEntity.ALC_DOME_A -> phDome(s, ps, out, AlchimereEntity.ACID, AlchimereEntity.PALE);
            case DungeonHazardEntity.ALC_DOME_B -> phDome(s, ps, out, AlchimereEntity.BASE, AlchimereEntity.BASE_PALE);
            case DungeonHazardEntity.ALC_ENDUIT_A -> coatMark(s, ps, out, AlchimereEntity.ACID, AlchimereEntity.PALE);
            case DungeonHazardEntity.ALC_ENDUIT_B -> coatMark(s, ps, out, AlchimereEntity.BASE, AlchimereEntity.BASE_PALE);
            case DungeonHazardEntity.ALC_NEUTRE -> neutralBurst(s, ps, out, camera.orientation);
            case DungeonHazardEntity.ALC_EXPLO -> violentBlast(s, ps, out, camera.orientation);
            case DungeonHazardEntity.THA_MORSURE -> biteSplash(s, ps, out);
            case DungeonHazardEntity.THA_TROMBE -> waterSpout(s, ps, out);
            case DungeonHazardEntity.THA_TOURBILLON -> whirlpool(s, ps, out);
            case DungeonHazardEntity.THA_QUEUE -> tailBurst(s, ps, out);
            case DungeonHazardEntity.THA_CORAIL -> coralFall(s, ps, out, camera.orientation);
            case DungeonHazardEntity.THA_RAZ -> tidalWave(s, ps, out);
            case DungeonHazardEntity.THA_ABYSSE -> abyssVortex(s, ps, out);
            case DungeonHazardEntity.THA_ECLAT -> bubbleBurst(s, ps, out, camera.orientation);
            case DungeonHazardEntity.THA_RENVOI -> returnBlast(s, ps, out, camera.orientation);
            case DungeonHazardEntity.PAL_CLAQUE -> bookSlam(s, ps, out, camera.orientation);
            case DungeonHazardEntity.PAL_PAGES -> pageBlades(s, ps, out, camera.orientation);
            case DungeonHazardEntity.PAL_ENCRE -> inkPool(s, ps, out);
            case DungeonHazardEntity.PAL_RUNE -> runeCircle(s, ps, out, camera.orientation);
            case DungeonHazardEntity.PAL_LIVRE -> fallingBook(s, ps, out, camera.orientation);
            case DungeonHazardEntity.PAL_TEMPETE -> pageStorm(s, ps, out, camera.orientation);
            case DungeonHazardEntity.PAL_SCEAU -> floorSigil(s, ps, out);
            case DungeonHazardEntity.PAL_ENONCE -> riddleSigil(s, ps, out, camera.orientation);
            case DungeonHazardEntity.PAL_JUSTE -> rightReading(s, ps, out, camera.orientation);
            case DungeonHazardEntity.PAL_FAUX -> inkEruption(s, ps, out, camera.orientation);
            case DungeonHazardEntity.PAL_GRIMOIRE -> grimoireCircle(s, ps, out);
            case DungeonHazardEntity.INV_TAILLE -> gladiusSlash(s, ps, out);
            case DungeonHazardEntity.INV_CHARGE -> scutumCharge(s, ps, out);
            case DungeonHazardEntity.INV_PILUM -> pilumFall(s, ps, out, camera.orientation);
            case DungeonHazardEntity.INV_SABLE -> sandThrow(s, ps, out);
            case DungeonHazardEntity.INV_LION -> lionRun(s, ps, out);
            case DungeonHazardEntity.INV_SAUT -> championLeap(s, ps, out, camera.orientation);
            case DungeonHazardEntity.INV_EPREUVE, DungeonHazardEntity.INV_EPREUVE_LION -> arenaTrial(s, ps, out, camera.orientation);
            case DungeonHazardEntity.INV_FOULE -> ghostCrowd(s, ps, out);
            case DungeonHazardEntity.INV_FAVEUR -> crowdFavor(s, ps, out, camera.orientation);
            case DungeonHazardEntity.INV_POUCE -> thumbDown(s, ps, out, camera.orientation);
            case DungeonHazardEntity.INV_ACCLAME -> crowdCheer(s, ps, out, camera.orientation);
            case DungeonHazardEntity.INV_HUEE -> crowdBoo(s, ps, out, camera.orientation);
            case DungeonHazardEntity.CAD_TAILLE -> handSlash(s, ps, out);
            case DungeonHazardEntity.CAD_BALANCIER -> pendulumFan(s, ps, out);
            case DungeonHazardEntity.CAD_ROUAGE -> rollingGear(s, ps, out, camera.orientation);
            case DungeonHazardEntity.CAD_GLAS -> bellRing(s, ps, out);
            case DungeonHazardEntity.CAD_FIGE -> frozenTime(s, ps, out, camera.orientation);
            case DungeonHazardEntity.CAD_SPIRALE -> rewindSpiral(s, ps, out);
            case DungeonHazardEntity.CAD_IMPACT -> clockImpact(s, ps, out, camera.orientation);
            case DungeonHazardEntity.CAD_SOL -> floorDial(s, ps, out);
            case DungeonHazardEntity.CAD_AIG_H -> floorHand(s, ps, out, CAD_HAND_H, 0.85F, 0.07F);
            case DungeonHazardEntity.CAD_AIG_M -> floorHand(s, ps, out, CAD_HAND_M, 0.62F, 0.09F);
            case DungeonHazardEntity.CAD_HEURE -> goalClock(s, ps, out, camera.orientation);
            case DungeonHazardEntity.CAD_TROTTEUSE -> secondHand(s, ps, out);
            case DungeonHazardEntity.CAD_CLAC -> handLock(s, ps, out, camera.orientation);
            case DungeonHazardEntity.CAD_GRIPPE -> clockJam(s, ps, out, camera.orientation);
            case DungeonHazardEntity.CYC_FOUDRE -> spearFork(s, ps, out, camera.orientation);
            case DungeonHazardEntity.CYC_RAFALE -> windCone(s, ps, out);
            case DungeonHazardEntity.CYC_ECLAIR -> lightningStrike(s, ps, out, camera.orientation);
            case DungeonHazardEntity.CYC_TORNADE -> tornado(s, ps, out, camera.orientation);
            case DungeonHazardEntity.CYC_GRELE -> hailField(s, ps, out, camera.orientation);
            case DungeonHazardEntity.CYC_TONNERRE -> thunderRing(s, ps, out);
            case DungeonHazardEntity.CYC_IMPACT -> stormImpact(s, ps, out, camera.orientation);
            case DungeonHazardEntity.CYC_MUR -> cycloneWall(s, ps, out, camera.orientation);
            case DungeonHazardEntity.CYC_COURANT -> updrafts(s, ps, out, camera.orientation);
            case DungeonHazardEntity.CYC_OEIL -> eyeStruck(s, ps, out, camera.orientation);
            case DungeonHazardEntity.CYC_SOUFFLE -> eyeBlow(s, ps, out);
            case DungeonHazardEntity.CYC_CHUTE -> stormFall(s, ps, out, camera.orientation);
            case DungeonHazardEntity.SIL_FRAPPE -> silSlam(s, ps, out, camera.orientation);
            case DungeonHazardEntity.SIL_CRI -> silScream(s, ps, out);
            case DungeonHazardEntity.SIL_ONDE -> silEcho(s, ps, out, false);
            case DungeonHazardEntity.SIL_BATTEMENT -> silEcho(s, ps, out, true);
            case DungeonHazardEntity.SIL_MAIN -> silHand(s, ps, out, camera.orientation);
            case DungeonHazardEntity.SIL_CHAPE -> silBell(s, ps, out, camera.orientation);
            case DungeonHazardEntity.SIL_MUR -> silWall(s, ps, out);
            case DungeonHazardEntity.SIL_PULSE -> silPulse(s, ps, out);
            case DungeonHazardEntity.SIL_TOUCHE -> silTouch(s, ps, out);
            case DungeonHazardEntity.SIL_COEUR -> silHeart(s, ps, out, camera.orientation);
            case DungeonHazardEntity.SIL_CHUTE -> silFall(s, ps, out);
            default -> {
            }
        }
        super.submit(s, ps, out, camera);
    }

    /** Deux quads croises verticaux de largeur w entre y0 et y1 (texture entiere, v = 0 en haut). */
    private static void crossed(com.mojang.blaze3d.vertex.VertexConsumer b, PoseStack.Pose p, float x, float z, float y0, float y1, float w,
                                float rot, float lean, int col) {
        for (int j = 0; j < 2; j++) {
            float c = Mth.cos(rot + j * Mth.HALF_PI) * w, sn = Mth.sin(rot + j * Mth.HALF_PI) * w;
            float lx = Mth.cos(rot) * lean, lz = Mth.sin(rot) * lean;
            FxDraw.quad(b, p, new Vector3f(x - c, y0, z - sn), new Vector3f(x + c, y0, z + sn), new Vector3f(x + c + lx, y1, z + sn + lz),
                    new Vector3f(x - c + lx, y1, z - sn + lz), 0, 0, 1, 1, col);
        }
    }

    private void stalactite(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = s.delay, r = s.radius;
        float warn = Mth.clamp(t / d, 0.0F, 1.0F), fade = Mth.clamp((s.life - t) / 12.0F, 0.0F, 1.0F);
        if (t < d) {
            float open = FxDraw.ease(Mth.clamp(t / 6.0F, 0.0F, 1.0F));
            float blink = 0.6F + 0.4F * Mth.sin(t * (0.4F + warn * 1.4F));
            out.submitCustomGeometry(ps, FxDraw.additive(GEO_CIRCLE), (p, b) -> {
                FxDraw.ground(b, p, 0, 0.04F, 0, r * open, t * 0.03F, FxDraw.col(GeodraxEntity.AME, (0.45F + 0.5F * warn) * blink));
                FxDraw.ground(b, p, 0, 0.05F, 0, r * open * (1.0F - 0.6F * warn), -t * 0.05F, FxDraw.col(GeodraxEntity.PALE, 0.3F * warn));
            });
            out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.GLOW), (p, b) ->                 // ombre de la stalactite qui approche
                    FxDraw.ground(b, p, 0, 0.035F, 0, r * (0.3F + 0.7F * warn), 0, FxDraw.colA(0x000000, 0.55F * warn)));
        }
        float fall = d - 7;
        if (t < fall) return;
        float k = Mth.clamp((t - fall) / 7.0F, 0.0F, 1.0F);
        float y = 9.0F * (1.0F - k * k);                                                   // chute acceleree
        float sink = t > d ? Mth.clamp((t - d - 14) / (s.life - d - 14.0F), 0.0F, 1.0F) : 0.0F;
        float h = 2.6F, base = y - 0.7F - sink * 2.4F;
        float rot = (s.seed % 13) * 0.4F, lean = t >= d ? 0.18F : 0.0F;
        out.submitCustomGeometry(ps, FxDraw.translucent(GEO_STALACTITE), (p, b) ->
                crossed(b, p, 0, 0, base + h, base, 0.42F, rot, lean, FxDraw.colA(0xFFFFFF, sink > 0.8F ? (1 - sink) * 5 : 1.0F)));
        if (t >= d) {
            float flash = Mth.clamp(1.0F - (t - d) / 8.0F, 0.0F, 1.0F);
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.06F, 0, r * 1.4F, 0, FxDraw.col(GeodraxEntity.PALE, 0.8F * flash)));
            out.submitCustomGeometry(ps, FxDraw.additive(GEO_CRACKS), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.05F, 0, r * 1.1F, rot, FxDraw.col(GeodraxEntity.AME, (0.5F + 0.5F * flash) * fade)));
        }
    }

    private void spikes(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, yaw = s.yaw * Mth.DEG_TO_RAD;
        float dx = -Mth.sin(yaw), dz = Mth.cos(yaw);
        int n = Math.max(1, (int) (s.radius / DungeonHazardEntity.LINE_STEP));
        Random rnd = new Random(s.seed * 17L);
        float fadeAll = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(GEO_SPIKE), (p, b) -> {
            for (int i = 0; i < n; i++) {
                float side = (rnd.nextFloat() - 0.5F) * 0.8F, hgt = 1.2F + rnd.nextFloat() * 0.9F + Math.min(i, 8) * 0.06F;
                float w = 0.26F + rnd.nextFloat() * 0.14F, lean = (rnd.nextFloat() - 0.5F) * 0.6F, rot = rnd.nextFloat() * Mth.PI;
                float up = t - s.delay - i;
                float k = up < 0 ? 0 : up < 2 ? FxDraw.ease(up / 2.0F) * 1.12F : up < 3 ? 1.12F - 0.12F * (up - 2) : 1.0F;
                k *= Mth.clamp((s.life - 10 - t) / 10.0F + 1.0F, 0.0F, 1.0F);
                if (k <= 0) continue;
                float dd = (float) (1.2 + i * DungeonHazardEntity.LINE_STEP);
                float x = dx * dd - dz * side, z = dz * dd + dx * side;
                crossed(b, p, x, z, -0.25F, hgt * k - 0.25F, w, rot, lean * k, 0xFFFFFFFF);
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            int risen = Math.min(n, (int) (t - s.delay));
            for (int i = 0; i < risen; i++) {
                float dd = (float) (1.2 + i * DungeonHazardEntity.LINE_STEP);
                float fresh = Mth.clamp(1.0F - (t - s.delay - i) / 10.0F, 0.0F, 1.0F);
                FxDraw.ground(b, p, dx * dd, 0.05F, dz * dd, 0.8F, 0, FxDraw.col(GeodraxEntity.AME, (0.25F + 0.5F * fresh) * fadeAll));
            }
            // annonce : trainee lumineuse au sol, devant la pointe qui progresse
            float head = Mth.clamp(t - s.delay, 0, n);
            for (int i = (int) head; i < Math.min(n, head + 4); i++) {
                float dd = (float) (1.2 + i * DungeonHazardEntity.LINE_STEP);
                FxDraw.ground(b, p, dx * dd, 0.04F, dz * dd, 0.5F, 0, FxDraw.col(GeodraxEntity.PALE, 0.25F * (1 - (i - head) / 4.0F)));
            }
        });
    }

    private void wave(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = Math.max(1, s.delay);
        float k = FxDraw.ease(Mth.clamp(t / d, 0.0F, 1.0F));
        float fade = t <= d ? 1.0F : Mth.clamp(1.0F - (t - d) / 8.0F, 0.0F, 1.0F);
        if (fade <= 0) return;
        float r = Math.max(0.3F, s.radius * k);
        boolean hurts = s.kind == DungeonHazardEntity.WAVE;
        float hgt = hurts ? 0.85F : 0.5F;
        out.submitCustomGeometry(ps, FxDraw.additive(GEO_WAVE), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.06F, 0, r, t * 0.02F, FxDraw.col(0xFFFFFF, 0.9F * fade));
            FxDraw.ground(b, p, 0, 0.4F, 0, r * 0.97F, -t * 0.03F, FxDraw.col(0xFFFFFF, 0.35F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) ->
                FxDraw.cylinder(b, p, 0, 0.0F, 0, r * 0.93F, hgt, Math.max(24, (int) (r * 6)), t * 0.05F, FxDraw.col(GeodraxEntity.AME, 0.8F * fade)));
        if (t < 8) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.07F, 0, 3.0F, 0, FxDraw.col(GeodraxEntity.PALE, 0.7F * (1 - t / 8.0F))));
    }

    private void cracks(State s, PoseStack ps, SubmitNodeCollector out, Identifier tex, int color, int flashColor) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 4.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 25.0F, 0.0F, 1.0F);
        float flash = Mth.clamp(1.0F - t / 10.0F, 0.0F, 1.0F);
        float rot = (s.seed % 11) * 0.57F;
        out.submitCustomGeometry(ps, FxDraw.additive(tex), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, s.radius * open, rot, FxDraw.col(color, (0.55F + 0.45F * flash) * fade)));
        out.submitCustomGeometry(ps, FxDraw.decal(FxDraw.CRACK), (p, b) ->
                FxDraw.ground(b, p, 0, 0.035F, 0, s.radius * open * 0.9F, rot + 0.8F, FxDraw.colA(0x000000, 0.5F * fade)));
        if (flash > 0) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.05F, 0, s.radius * 1.2F, 0, FxDraw.col(flashColor, 0.6F * flash)));
    }

    // ------------------------------------------------------------------------------------------ Morvran

    /** Boulet fantome : barre de navire qui tourne et clignote, ombre qui grossit ; le boulet arrive en cloche du large les
     *  12 derniers ticks (lueur, trainee), puis eclaboussure et fissures. */
    private void cannonball(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = s.delay, r = s.radius;
        float warn = Mth.clamp(t / d, 0.0F, 1.0F), fade = Mth.clamp((s.life - t) / 12.0F, 0.0F, 1.0F);
        if (t < d) {
            float open = FxDraw.ease(Mth.clamp(t / 6.0F, 0.0F, 1.0F));
            float blink = 0.6F + 0.4F * Mth.sin(t * (0.4F + warn * 1.5F));
            out.submitCustomGeometry(ps, FxDraw.additive(GAL_TARGET), (p, b) -> {
                FxDraw.ground(b, p, 0, 0.04F, 0, r * open, t * 0.04F, FxDraw.col(MorvranEntity.GHOST, (0.45F + 0.5F * warn) * blink));
                FxDraw.ground(b, p, 0, 0.05F, 0, r * open * (1.0F - 0.65F * warn), -t * 0.06F, FxDraw.col(MorvranEntity.PALE, 0.35F * warn));
            });
            out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.GLOW), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.035F, 0, r * (0.25F + 0.6F * warn), 0, FxDraw.colA(0x000000, 0.5F * warn)));
            float fly = d - 12;
            if (t >= fly) {
                float k = Mth.clamp((t - fly) / 12.0F, 0.0F, 1.0F);
                float rot = (s.seed % 8) * 0.785F;
                float dx = Mth.cos(rot) * 9.0F * (1 - k), dz = Mth.sin(rot) * 9.0F * (1 - k);
                float y = 0.4F + 10.0F * (1 - k) * (0.6F + 0.4F * (1 - k));
                float k2 = Math.max(0.0F, k - 0.12F);
                float px = Mth.cos(rot) * 9.0F * (1 - k2), pz = Mth.sin(rot) * 9.0F * (1 - k2), py = 0.4F + 10.0F * (1 - k2) * (0.6F + 0.4F * (1 - k2));
                out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
                    FxDraw.billboard(b, p, cam, dx, y, dz, 1.3F, 0, FxDraw.col(MorvranEntity.GHOST, 0.6F));
                    FxDraw.ribbon(b, p, cam, new Vector3f(px, py, pz), new Vector3f(dx, y, dz), 0.05F, 0.3F, 0, 1,
                            FxDraw.col(MorvranEntity.DEEP, 0.0F), FxDraw.col(MorvranEntity.GHOST, 0.7F));
                });
                out.submitCustomGeometry(ps, FxDraw.translucent(GAL_BALL), (p, b) ->
                        FxDraw.billboard(b, p, cam, dx, y, dz, 0.55F, t * 0.3F, 0xFFFFFFFF));
            }
        } else {
            float k = Mth.clamp((t - d) / 10.0F, 0.0F, 1.0F), flash = 1.0F - k;
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.06F, 0, r * 1.5F, 0, FxDraw.col(MorvranEntity.PALE, 0.8F * flash)));
            out.submitCustomGeometry(ps, FxDraw.additive(GAL_SPLASH), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.05F, 0, r * (0.7F + 0.6F * FxDraw.ease(k)), (s.seed % 9) * 0.7F,
                            FxDraw.col(MorvranEntity.GHOST, (0.4F + 0.6F * flash) * fade)));
            out.submitCustomGeometry(ps, FxDraw.decal(FxDraw.CRACK), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.035F, 0, r * 0.9F, (s.seed % 7) * 0.9F, FxDraw.colA(0x000000, 0.55F * fade)));
            if (t < d + 6) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) ->
                    FxDraw.cylinder(b, p, 0, 0, 0, r * (0.4F + k * 1.4F), 1.6F * flash, 20, 0, FxDraw.col(MorvranEntity.PALE, 0.6F * flash)));
        }
    }

    /** Lame de fond : mur d'eau translucide qui s'etend au ras du pont (hauteur d'un saut), crete d'ecume, ressac derriere. */
    private void swell(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = Math.max(1, s.delay);
        float k = FxDraw.ease(Mth.clamp(t / d, 0.0F, 1.0F));
        float fade = t <= d ? 1.0F : Mth.clamp(1.0F - (t - d) / 8.0F, 0.0F, 1.0F);
        if (fade <= 0) return;
        float r = Math.max(0.3F, s.radius * k);
        boolean hurts = s.kind == DungeonHazardEntity.WAVE;
        float hgt = hurts ? 0.95F : 0.55F;
        out.submitCustomGeometry(ps, FxDraw.additive(GAL_FOAM), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.06F, 0, r, t * 0.015F, FxDraw.col(0xFFFFFF, 0.95F * fade));
            FxDraw.ground(b, p, 0, hgt * 0.9F, 0, r * 0.985F, -t * 0.02F, FxDraw.col(0xFFFFFF, 0.55F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(FxDraw.WAVE), (p, b) ->
                FxDraw.cylinder(b, p, 0, 0.0F, 0, r * 0.97F, hgt, Math.max(24, (int) (r * 6)), t * 0.04F, FxDraw.colA(0x2A8A90, 0.55F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) -> {
            FxDraw.cylinder(b, p, 0, 0.0F, 0, r * 0.95F, hgt * 1.1F, Math.max(24, (int) (r * 6)), -t * 0.05F, FxDraw.col(MorvranEntity.GHOST, 0.7F * fade));
            FxDraw.cylinder(b, p, 0, 0.0F, 0, r * 0.88F, hgt * 0.55F, Math.max(24, (int) (r * 6)), t * 0.07F, FxDraw.col(MorvranEntity.PALE, 0.35F * fade));
        });
        if (t < 8) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.07F, 0, 3.0F, 0, FxDraw.col(MorvranEntity.PALE, 0.7F * (1 - t / 8.0F))));
    }

    /** Flaque d'eau noire : s'etale, frissonne (cercles d'ecume qui partent du centre), luit faiblement, se resorbe. */
    private void pool(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 10.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 20.0F, 0.0F, 1.0F);
        float r = s.radius * open, rot = (s.seed % 13) * 0.48F;
        boolean hurts = s.kind == DungeonHazardEntity.POOL && t >= s.delay;
        out.submitCustomGeometry(ps, FxDraw.translucent(GAL_POOL), (p, b) ->
                FxDraw.ground(b, p, 0, 0.03F + (s.seed % 5) * 0.002F, 0, r, rot, FxDraw.colA(0xFFFFFF, 0.92F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(GAL_FOAM), (p, b) -> {
            for (int i = 0; i < 2; i++) {
                float ph = ((t * 0.025F) + i * 0.5F) % 1.0F;
                FxDraw.ground(b, p, 0, 0.045F, 0, r * (0.2F + 0.75F * ph), rot + i, FxDraw.col(MorvranEntity.GHOST, 0.3F * (1 - ph) * fade));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.05F, 0, r * 1.05F, 0, FxDraw.col(MorvranEntity.DEEP, (hurts ? 0.45F + 0.15F * Mth.sin(t * 0.3F) : 0.25F) * fade)));
    }

    /** Nappe de brume : volutes grises qui roulent et montent lentement, voile au ras du sol. */
    private void mist(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 12.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 25.0F, 0.0F, 1.0F);
        float r = s.radius;
        Random rnd = new Random(s.seed * 31L);
        out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.SMOKE), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.1F, 0, r * 1.1F * open, t * 0.01F, FxDraw.colA(MorvranEntity.MIST, 0.35F * fade));
            int n = 6 + (int) (r * 2);
            for (int i = 0; i < n; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI + t * 0.012F * (rnd.nextBoolean() ? 1 : -1);
                float rr = (0.25F + 0.75F * rnd.nextFloat()) * r * open, h = 0.5F + rnd.nextFloat() * 1.6F + t * 0.01F;
                float size = 1.4F + rnd.nextFloat() * 1.6F;
                FxDraw.billboard(b, p, cam, Mth.cos(a) * rr, h, Mth.sin(a) * rr, size, a + t * 0.02F,
                        FxDraw.colA(MorvranEntity.MIST, (0.22F + 0.12F * rnd.nextFloat()) * fade * open));
            }
        });
    }

    // ------------------------------------------------------------------------------------------ Mycorhize

    /** Racines : souches noueuses qui crevent le sol l'une apres l'autre, motte de terre et lueur verte a leur pied. */
    private void roots(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, yaw = s.yaw * Mth.DEG_TO_RAD;
        float dx = -Mth.sin(yaw), dz = Mth.cos(yaw);
        int n = Math.max(1, (int) (s.radius / DungeonHazardEntity.LINE_STEP));
        Random rnd = new Random(s.seed * 23L);
        float fadeAll = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(MYC_ROOT), (p, b) -> {
            for (int i = 0; i < n; i++) {
                float side = (rnd.nextFloat() - 0.5F) * 0.9F, hgt = 1.0F + rnd.nextFloat() * 0.9F + Math.min(i, 8) * 0.05F;
                float w = 0.22F + rnd.nextFloat() * 0.12F, lean = (rnd.nextFloat() - 0.5F) * 0.9F, rot = rnd.nextFloat() * Mth.PI;
                float up = t - s.delay - i;
                float k = up < 0 ? 0 : up < 2 ? FxDraw.ease(up / 2.0F) * 1.15F : up < 3 ? 1.15F - 0.15F * (up - 2) : 1.0F;
                k *= Mth.clamp((s.life - 10 - t) / 10.0F + 1.0F, 0.0F, 1.0F);
                if (k <= 0) continue;
                float dd = (float) (1.2 + i * DungeonHazardEntity.LINE_STEP);
                float x = dx * dd - dz * side, z = dz * dd + dx * side;
                crossed(b, p, x, z, -0.2F, hgt * k - 0.2F, w, rot, lean * k, 0xFFFFFFFF);
                if (rnd.nextFloat() < 0.5F) crossed(b, p, x + dz * 0.35F, z - dx * 0.35F, -0.2F, hgt * 0.55F * k - 0.2F, w * 0.7F, rot + 1.0F, -lean * k, 0xFFFFFFFF);
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(MYC_EARTH), (p, b) -> {
            int risen = Math.min(n, (int) (t - s.delay));
            for (int i = 0; i < risen; i++) {
                float dd = (float) (1.2 + i * DungeonHazardEntity.LINE_STEP);
                FxDraw.ground(b, p, dx * dd, 0.03F + (i % 3) * 0.002F, dz * dd, 0.75F, i * 1.3F, FxDraw.colA(0xFFFFFF, 0.9F * fadeAll));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            int risen = Math.min(n, (int) (t - s.delay));
            for (int i = 0; i < risen; i++) {
                float dd = (float) (1.2 + i * DungeonHazardEntity.LINE_STEP);
                float fresh = Mth.clamp(1.0F - (t - s.delay - i) / 10.0F, 0.0F, 1.0F);
                FxDraw.ground(b, p, dx * dd, 0.05F, dz * dd, 0.8F, 0, FxDraw.col(MycorhizeEntity.GLOW, (0.2F + 0.45F * fresh) * fadeAll));
            }
            float head = Mth.clamp(t - s.delay, 0, n);
            for (int i = (int) head; i < Math.min(n, head + 4); i++) {
                float dd = (float) (1.2 + i * DungeonHazardEntity.LINE_STEP);
                FxDraw.ground(b, p, dx * dd, 0.04F, dz * dd, 0.5F, 0, FxDraw.col(MycorhizeEntity.PALE, 0.25F * (1 - (i - head) / 4.0F)));
            }
        });
    }

    /** Vesse-de-loup : rond de sorciere qui tourne et clignote, ombre qui grossit ; la vesse tombe en cloche les 14 derniers
     *  ticks en tournoyant, puis eclate (bouffee de spores, terre). */
    private void puffball(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = s.delay, r = s.radius;
        float warn = Mth.clamp(t / d, 0.0F, 1.0F), fade = Mth.clamp((s.life - t) / 12.0F, 0.0F, 1.0F);
        if (t < d) {
            float open = FxDraw.ease(Mth.clamp(t / 6.0F, 0.0F, 1.0F));
            float blink = 0.6F + 0.4F * Mth.sin(t * (0.4F + warn * 1.5F));
            out.submitCustomGeometry(ps, FxDraw.additive(MYC_TARGET), (p, b) -> {
                FxDraw.ground(b, p, 0, 0.04F, 0, r * open, t * 0.03F, FxDraw.col(MycorhizeEntity.GLOW, (0.45F + 0.5F * warn) * blink));
                FxDraw.ground(b, p, 0, 0.05F, 0, r * open * (1.0F - 0.6F * warn), -t * 0.05F, FxDraw.col(MycorhizeEntity.PALE, 0.3F * warn));
            });
            out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.GLOW), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.035F, 0, r * (0.25F + 0.6F * warn), 0, FxDraw.colA(0x000000, 0.5F * warn)));
            float fly = d - 14;
            if (t >= fly) {
                float k = Mth.clamp((t - fly) / 14.0F, 0.0F, 1.0F);
                float rot = (s.seed % 8) * 0.785F;
                float dx = Mth.cos(rot) * 6.0F * (1 - k), dz = Mth.sin(rot) * 6.0F * (1 - k);
                float y = 0.35F + 4.0F * Mth.sin((1 - k) * Mth.PI * 0.5F + k * 0.0F) * (1 - k) * 2.2F;
                out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.SMOKE), (p, b) -> {
                    for (int i = 1; i <= 3; i++) {
                        float k2 = Math.max(0.0F, k - 0.06F * i);
                        float px = Mth.cos(rot) * 6.0F * (1 - k2), pz = Mth.sin(rot) * 6.0F * (1 - k2);
                        float py = 0.35F + 4.0F * Mth.sin((1 - k2) * Mth.PI * 0.5F) * (1 - k2) * 2.2F;
                        FxDraw.billboard(b, p, cam, px, py, pz, 0.5F + i * 0.15F, t * 0.1F + i, FxDraw.colA(MycorhizeEntity.SPORE, 0.35F / i));
                    }
                });
                out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                        FxDraw.billboard(b, p, cam, dx, y, dz, 1.0F, 0, FxDraw.col(MycorhizeEntity.GLOW, 0.45F)));
                out.submitCustomGeometry(ps, FxDraw.translucent(MYC_PUFF), (p, b) ->
                        FxDraw.billboard(b, p, cam, dx, y, dz, 0.6F, t * 0.25F, 0xFFFFFFFF));
            }
        } else {
            float k = Mth.clamp((t - d) / 12.0F, 0.0F, 1.0F), flash = 1.0F - k;
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.06F, 0, r * 1.5F, 0, FxDraw.col(MycorhizeEntity.PALE, 0.7F * flash)));
            out.submitCustomGeometry(ps, FxDraw.translucent(MYC_EARTH), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.035F, 0, r * 0.8F, (s.seed % 7) * 0.9F, FxDraw.colA(0xFFFFFF, 0.85F * fade)));
            Random rnd = new Random(s.seed * 7L);
            out.submitCustomGeometry(ps, FxDraw.translucent(MYC_CLOUD), (p, b) -> {
                for (int i = 0; i < 6; i++) {
                    float a = rnd.nextFloat() * Mth.TWO_PI, rr = r * (0.2F + 0.9F * FxDraw.ease(k)) * rnd.nextFloat();
                    FxDraw.billboard(b, p, cam, Mth.cos(a) * rr, 0.4F + rnd.nextFloat() * 1.2F + k * 0.6F, Mth.sin(a) * rr, 1.2F + 1.4F * k, a,
                            FxDraw.colA(0xFFFFFF, 0.75F * (1 - k * 0.6F) * fade));
                }
            });
        }
    }

    /** Nuage de spores : volutes vert-gris qui roulent et montent lentement, voile luisant au sol. */
    private void sporeCloud(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 10.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 22.0F, 0.0F, 1.0F);
        float r = s.radius;
        boolean hurts = s.kind == DungeonHazardEntity.POOL && t >= s.delay;
        Random rnd = new Random(s.seed * 41L);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.05F, 0, r * 1.1F * open, 0, FxDraw.col(MycorhizeEntity.GLOW, (hurts ? 0.3F + 0.1F * Mth.sin(t * 0.3F) : 0.15F) * fade)));
        out.submitCustomGeometry(ps, FxDraw.translucent(MYC_CLOUD), (p, b) -> {
            int n = 5 + (int) (r * 2.5F);
            for (int i = 0; i < n; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI + t * 0.01F * (rnd.nextBoolean() ? 1 : -1);
                float rr = (0.15F + 0.8F * rnd.nextFloat()) * r * open, h = 0.4F + rnd.nextFloat() * 1.3F + Mth.sin(t * 0.05F + i) * 0.15F;
                float size = 1.1F + rnd.nextFloat() * 1.3F;
                FxDraw.billboard(b, p, cam, Mth.cos(a) * rr, h, Mth.sin(a) * rr, size * (0.7F + 0.3F * open), a + t * 0.015F,
                        FxDraw.colA(0xFFFFFF, (0.5F + 0.25F * rnd.nextFloat()) * fade * open));
            }
        });
    }

    /** Onde de mycelium : crete verte qui court au ras du sol (hauteur d'un saut), filaments qui la suivent, rideau translucide. */
    private void pulse(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = Math.max(1, s.delay);
        float k = FxDraw.ease(Mth.clamp(t / d, 0.0F, 1.0F));
        float fade = t <= d ? 1.0F : Mth.clamp(1.0F - (t - d) / 8.0F, 0.0F, 1.0F);
        if (fade <= 0) return;
        float r = Math.max(0.3F, s.radius * k);
        boolean hurts = s.kind == DungeonHazardEntity.WAVE;
        float hgt = hurts ? 0.85F : 0.45F;
        out.submitCustomGeometry(ps, FxDraw.additive(MYC_PULSE), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.06F, 0, r, t * 0.015F, FxDraw.col(0xFFFFFF, 0.95F * fade));
            FxDraw.ground(b, p, 0, 0.3F, 0, r * 0.985F, -t * 0.02F, FxDraw.col(0xFFFFFF, 0.35F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(FxDraw.WAVE), (p, b) ->
                FxDraw.cylinder(b, p, 0, 0.0F, 0, r * 0.97F, hgt, Math.max(24, (int) (r * 6)), t * 0.04F, FxDraw.colA(0x7A9A60, 0.45F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) -> {
            FxDraw.cylinder(b, p, 0, 0.0F, 0, r * 0.95F, hgt * 1.05F, Math.max(24, (int) (r * 6)), -t * 0.05F, FxDraw.col(MycorhizeEntity.GLOW, 0.7F * fade));
            FxDraw.cylinder(b, p, 0, 0.0F, 0, r * 0.9F, hgt * 0.5F, Math.max(24, (int) (r * 6)), t * 0.07F, FxDraw.col(MycorhizeEntity.HEART, 0.3F * fade));
        });
        if (t < 8) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.07F, 0, 3.0F, 0, FxDraw.col(MycorhizeEntity.PALE, 0.7F * (1 - t / 8.0F))));
    }

    /** Terre qui creve : motte retournee qui s'ouvre, fissures luisantes, eclair vert, puis se tasse. */
    private void mound(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 4.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 20.0F, 0.0F, 1.0F);
        float flash = Mth.clamp(1.0F - t / 10.0F, 0.0F, 1.0F);
        float rot = (s.seed % 11) * 0.57F;
        out.submitCustomGeometry(ps, FxDraw.translucent(MYC_EARTH), (p, b) ->
                FxDraw.ground(b, p, 0, 0.032F + (s.seed % 5) * 0.002F, 0, s.radius * open, rot, FxDraw.colA(0xFFFFFF, 0.95F * fade)));
        out.submitCustomGeometry(ps, FxDraw.decal(FxDraw.CRACK), (p, b) ->
                FxDraw.ground(b, p, 0, 0.038F, 0, s.radius * open * 0.9F, rot + 0.8F, FxDraw.colA(0x000000, 0.45F * fade)));
        if (flash > 0) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.05F, 0, s.radius * 1.2F, 0, FxDraw.col(MycorhizeEntity.GLOW, 0.55F * flash)));
    }

    /** Filaments luisants : le reseau de mycelium s'etend au sol depuis le centre et palpite doucement. */
    private void threads(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 30.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 30.0F, 0.0F, 1.0F);
        float beat = 0.75F + 0.25F * Mth.sin(t * 0.22F);
        float rot = (s.seed % 13) * 0.48F;
        out.submitCustomGeometry(ps, FxDraw.additive(MYC_THREADS), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.042F, 0, s.radius * open, rot, FxDraw.col(MycorhizeEntity.GLOW, 0.75F * beat * fade));
            FxDraw.ground(b, p, 0, 0.044F, 0, s.radius * open * 0.7F, rot + 1.9F, FxDraw.col(MycorhizeEntity.PALE, 0.35F * beat * fade));
        });
    }

    // ---------------------------------------------------------------------------------------------- Ronceraine

    /** Etreinte : cercle d'epines qui tourne et clignote ; a la frappe, une couronne de ronces jaillit tout autour (penchees vers
     *  l'interieur), le roncier tapisse le sol, puis tout rentre. Rayon 2,2 sans annonce (VISUAL) : jaillit tout de suite. */
    private void brambleRing(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = s.delay, r = s.radius;
        float warn = Mth.clamp(t / Math.max(1, d), 0.0F, 1.0F);
        if (t < d) {
            float open = FxDraw.ease(Mth.clamp(t / 6.0F, 0.0F, 1.0F));
            float blink = 0.6F + 0.4F * Mth.sin(t * (0.4F + warn * 1.5F));
            out.submitCustomGeometry(ps, FxDraw.additive(RON_TARGET), (p, b) -> {
                FxDraw.ground(b, p, 0, 0.04F, 0, r * open, t * 0.03F, FxDraw.col(RonceraineEntity.LEAF, (0.45F + 0.5F * warn) * blink));
                FxDraw.ground(b, p, 0, 0.05F, 0, r * open * (1.0F - 0.55F * warn), -t * 0.05F, FxDraw.col(RonceraineEntity.POLLEN, 0.3F * warn));
            });
            return;
        }
        float up = t - d, fade = Mth.clamp((s.life - t) / 12.0F, 0.0F, 1.0F);
        float k = up < 3 ? FxDraw.ease(up / 3.0F) * 1.12F : up < 5 ? 1.12F - 0.06F * (up - 3) : 1.0F;
        k *= fade;
        float kk = k;
        Random rnd = new Random(s.seed * 31L);
        int n = Math.max(10, (int) (r * 6));
        out.submitCustomGeometry(ps, FxDraw.translucent(RON_BRAMBLE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.035F, 0, r * 1.05F * Math.min(1.0F, up / 3.0F + 0.3F), (s.seed % 9) * 0.7F, FxDraw.colA(0xFFFFFF, 0.95F * fade)));
        out.submitCustomGeometry(ps, FxDraw.translucent(RON_THORN), (p, b) -> {
            for (int i = 0; i < n; i++) {
                float a = Mth.TWO_PI * i / n + rnd.nextFloat() * 0.3F, rr = r * (0.82F + rnd.nextFloat() * 0.25F);
                float x = Mth.cos(a) * rr, z = Mth.sin(a) * rr;
                float hgt = (1.4F + rnd.nextFloat() * 1.1F) * kk, w = 0.28F + rnd.nextFloat() * 0.12F;
                // penchee vers le centre : le sommet se rapproche de l'axe
                FxDraw.quad(b, p, new Vector3f(x - Mth.sin(a) * w, -0.1F, z + Mth.cos(a) * w), new Vector3f(x + Mth.sin(a) * w, -0.1F, z - Mth.cos(a) * w),
                        new Vector3f(x * 0.6F + Mth.sin(a) * w * 0.3F, hgt, z * 0.6F - Mth.cos(a) * w * 0.3F),
                        new Vector3f(x * 0.6F - Mth.sin(a) * w * 0.3F, hgt, z * 0.6F + Mth.cos(a) * w * 0.3F), 0, 0, 1, 1, 0xFFFFFFFF);
                if (i % 2 == 0) crossed(b, p, x * 1.1F, z * 1.1F, -0.1F, hgt * 0.6F, w * 0.8F, a, -0.3F * kk, 0xFFFFFFFF);
            }
        });
        float flash = Mth.clamp(1.0F - up / 8.0F, 0.0F, 1.0F);
        if (flash > 0) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.06F, 0, r * 1.4F, 0, FxDraw.col(RonceraineEntity.LEAF, 0.5F * flash)));
    }

    /** Cosse de graines : cercle d'epines dore qui clignote, ombre qui grossit ; la cosse tombe en cloche en tournoyant les 14
     *  derniers ticks, puis eclate (eclair dore, debris de feuilles). */
    private void seedPod(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = s.delay, r = s.radius;
        float warn = Mth.clamp(t / d, 0.0F, 1.0F);
        if (t < d) {
            float open = FxDraw.ease(Mth.clamp(t / 6.0F, 0.0F, 1.0F));
            float blink = 0.6F + 0.4F * Mth.sin(t * (0.4F + warn * 1.5F));
            out.submitCustomGeometry(ps, FxDraw.additive(RON_TARGET), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.04F, 0, r * open, -t * 0.04F, FxDraw.col(RonceraineEntity.POLLEN, (0.4F + 0.5F * warn) * blink)));
            out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.GLOW), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.035F, 0, r * (0.25F + 0.6F * warn), 0, FxDraw.colA(0x000000, 0.5F * warn)));
            float fly = d - 14;
            if (t >= fly) {
                float k = Mth.clamp((t - fly) / 14.0F, 0.0F, 1.0F);
                float rot = (s.seed % 8) * 0.785F;
                float dx = Mth.cos(rot) * 6.0F * (1 - k), dz = Mth.sin(rot) * 6.0F * (1 - k);
                float y = 0.35F + 8.8F * Mth.sin((1 - k) * Mth.PI * 0.5F) * (1 - k);
                out.submitCustomGeometry(ps, FxDraw.translucent(RON_PETAL), (p, b) -> {
                    for (int i = 1; i <= 3; i++) {
                        float k2 = Math.max(0.0F, k - 0.06F * i);
                        float px = Mth.cos(rot) * 6.0F * (1 - k2), pz = Mth.sin(rot) * 6.0F * (1 - k2);
                        float py = 0.35F + 8.8F * Mth.sin((1 - k2) * Mth.PI * 0.5F) * (1 - k2);
                        FxDraw.billboard(b, p, cam, px, py, pz, 0.22F, t * 0.3F + i * 2, FxDraw.colA(0xFFFFFF, 0.7F / i));
                    }
                });
                out.submitCustomGeometry(ps, FxDraw.translucent(RON_POD), (p, b) -> FxDraw.billboard(b, p, cam, dx, y, dz, 0.55F, t * 0.35F, 0xFFFFFFFF));
            }
        } else {
            float k = Mth.clamp((t - d) / 10.0F, 0.0F, 1.0F), flash = 1.0F - k;
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.06F, 0, r * 1.5F, 0, FxDraw.col(RonceraineEntity.POLLEN, 0.75F * flash)));
            Random rnd = new Random(s.seed * 7L);
            out.submitCustomGeometry(ps, FxDraw.translucent(RON_POD), (p, b) -> {
                for (int i = 0; i < 5; i++) {
                    float a = rnd.nextFloat() * Mth.TWO_PI, rr = r * 0.9F * FxDraw.ease(k);
                    FxDraw.billboard(b, p, cam, Mth.cos(a) * rr, 0.3F + Mth.sin(k * Mth.PI) * 1.0F, Mth.sin(a) * rr, 0.25F * (1 - k * 0.5F), a + t * 0.3F,
                            FxDraw.colA(0xFFFFFF, flash));
                }
            });
        }
    }

    /** Roncier : enchevetrement de ronces qui s'etend au sol, quelques tiges dressees qui frissonnent, puis se resorbe. */
    private void thicket(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 8.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 16.0F, 0.0F, 1.0F);
        float r = s.radius * open, rot = (s.seed % 11) * 0.57F;
        out.submitCustomGeometry(ps, FxDraw.translucent(RON_BRAMBLE), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.03F + (s.seed % 5) * 0.002F, 0, r, rot, FxDraw.colA(0xFFFFFF, 0.95F * fade));
            FxDraw.ground(b, p, 0, 0.033F + (s.seed % 5) * 0.002F, 0, r * 0.7F, rot + 1.7F, FxDraw.colA(0xFFFFFF, 0.8F * fade));
        });
        Random rnd = new Random(s.seed * 13L);
        int n = Math.max(3, (int) (s.radius * 2.2F));
        out.submitCustomGeometry(ps, FxDraw.translucent(RON_THORN), (p, b) -> {
            for (int i = 0; i < n; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, rr = (float) Math.sqrt(rnd.nextFloat()) * r * 0.85F;
                float hgt = (0.5F + rnd.nextFloat() * 0.6F) * open * fade, sway = 0.12F * Mth.sin(t * 0.15F + i);
                crossed(b, p, Mth.cos(a) * rr, Mth.sin(a) * rr, -0.05F, hgt, 0.18F, a, sway, 0xFFFFFFFF);
            }
        });
    }

    /** Essaim : nuee d'abeilles qui tourbillonne en boule (chacune son orbite), ombre et voile sombre au sol. */
    private void swarm(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 12.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 14.0F, 0.0F, 1.0F);
        float r = s.radius;
        out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, r * 1.2F * open, 0, FxDraw.colA(0x000000, 0.45F * fade)));
        Random rnd = new Random(s.seed * 17L);
        out.submitCustomGeometry(ps, FxDraw.translucent(RON_BEE), (p, b) -> {
            for (int i = 0; i < 34; i++) {
                float sp = 0.18F + rnd.nextFloat() * 0.25F, ph = rnd.nextFloat() * Mth.TWO_PI, tilt = rnd.nextFloat() * 1.2F - 0.6F;
                float rr = r * (0.35F + rnd.nextFloat() * 0.75F) * open, hy = 1.0F + rnd.nextFloat() * 1.2F;
                float a = ph + t * sp * (i % 2 == 0 ? 1 : -1);
                float x = Mth.cos(a) * rr, z = Mth.sin(a) * rr, y = hy + Mth.sin(a * 2 + tilt) * 0.4F + Mth.sin(t * 0.9F + i) * 0.06F;
                FxDraw.billboard(b, p, cam, x, y, z, 0.13F, 0, FxDraw.colA(0xFFFFFF, fade));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.SMOKE), (p, b) ->
                FxDraw.billboard(b, p, cam, 0, 1.5F, 0, r * 1.1F * open, t * 0.02F, FxDraw.colA(0x2A1C08, 0.22F * fade)));
    }

    /** Petales tranchants : cercle de petales qui s'allume, petales qui tombent en spirale ; a la frappe, eclair rose et gerbe de
     *  petales qui partent en tournoyant. */
    private void petalBlades(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = s.delay, r = s.radius;
        Random rnd = new Random(s.seed * 5L);
        if (t < d) {
            float warn = Mth.clamp(t / d, 0.0F, 1.0F), open = FxDraw.ease(Mth.clamp(t / 5.0F, 0.0F, 1.0F));
            out.submitCustomGeometry(ps, FxDraw.additive(RON_PETAL_RING), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.045F, 0, r * open, t * 0.08F, FxDraw.col(RonceraineEntity.ROSE, 0.4F + 0.55F * warn)));
            out.submitCustomGeometry(ps, FxDraw.translucent(RON_PETAL), (p, b) -> {
                for (int i = 0; i < 5; i++) {
                    float a = rnd.nextFloat() * Mth.TWO_PI + t * 0.2F, rr = r * 0.6F * (1 - warn * 0.5F);
                    float y = 3.5F * (1 - warn) + 0.3F + rnd.nextFloat() * 0.6F;
                    FxDraw.billboard(b, p, cam, Mth.cos(a) * rr, y, Mth.sin(a) * rr, 0.2F, a + t * 0.4F, FxDraw.colA(0xFFFFFF, 0.9F));
                }
            });
        } else {
            float k = Mth.clamp((t - d) / 14.0F, 0.0F, 1.0F), flash = 1.0F - k;
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.SLASH), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.07F, 0, r * (0.8F + 0.6F * k), (s.seed % 6) * 1.04F, FxDraw.col(RonceraineEntity.PINK, 0.9F * flash)));
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.06F, 0, r * 1.3F, 0, FxDraw.col(RonceraineEntity.ROSE, 0.6F * flash)));
            out.submitCustomGeometry(ps, FxDraw.translucent(RON_PETAL), (p, b) -> {
                for (int i = 0; i < 10; i++) {
                    float a = rnd.nextFloat() * Mth.TWO_PI, rr = r * (0.3F + 1.2F * FxDraw.ease(k)) * (0.5F + rnd.nextFloat() * 0.5F);
                    float y = 0.3F + Mth.sin(k * Mth.PI) * (0.6F + rnd.nextFloat() * 0.8F);
                    FxDraw.billboard(b, p, cam, Mth.cos(a) * rr, y, Mth.sin(a) * rr, 0.22F, a + t * 0.6F, FxDraw.colA(0xFFFFFF, flash));
                }
            });
        }
    }

    /** Liane de la serre : une ronce fuse au ras du sol jusqu'au bout (rayon = longueur), puis se retracte. */
    private void vineLash(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, yaw = s.yaw * Mth.DEG_TO_RAD;
        float dx = -Mth.sin(yaw), dz = Mth.cos(yaw);
        float ext = t < 5 ? FxDraw.ease(t / 5.0F) : t < 12 ? 1.0F : Mth.clamp(1.0F - (t - 12) / 10.0F, 0.0F, 1.0F);
        float len = s.radius * ext;
        int n = Math.max(1, (int) (len / 0.6F));
        out.submitCustomGeometry(ps, FxDraw.translucent(RON_THORN), (p, b) -> {
            for (int i = 0; i < n; i++) {
                float d0 = 0.8F + i * 0.6F, d1 = d0 + 0.75F, y = 1.0F - 0.6F * (d0 / Math.max(1.0F, s.radius)) + 0.12F * Mth.sin(i * 1.3F + t);
                float w = 0.16F;
                // segment couche a l'horizontale (deux plans croises), la pointe vers le bout
                FxDraw.quad(b, p, new Vector3f(dx * d0 - dz * w, y, dz * d0 + dx * w), new Vector3f(dx * d0 + dz * w, y, dz * d0 - dx * w),
                        new Vector3f(dx * d1 + dz * w, y, dz * d1 - dx * w), new Vector3f(dx * d1 - dz * w, y, dz * d1 + dx * w), 0, 0, 1, 1, 0xFFFFFFFF);
                FxDraw.quad(b, p, new Vector3f(dx * d0, y - w, dz * d0), new Vector3f(dx * d0, y + w, dz * d0),
                        new Vector3f(dx * d1, y + w, dz * d1), new Vector3f(dx * d1, y - w, dz * d1), 0, 0, 1, 1, 0xFFFFFFFF);
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, dx * len, 0.06F, dz * len, 1.0F, 0, FxDraw.col(RonceraineEntity.LEAF, 0.5F * ext)));
    }

    /** Lien de ronce : liane epineuse tendue de la main de la reine jusqu'au joueur ; elle s'affaisse quand on est pres,
     *  se tend et rougeoit de plus en plus quand on s'eloigne (delai = tension 0..100), puis claque. */
    private void vineTether(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, yaw = s.yaw * Mth.DEG_TO_RAD, len = Math.max(0.5F, s.radius);
        float dx = -Mth.sin(yaw), dz = Mth.cos(yaw);
        float grow = FxDraw.ease(Mth.clamp(t / 10.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 8.0F, 0.0F, 1.0F);
        float ten = Mth.clamp(s.delay / 100.0F, 0.0F, 1.0F), shake = ten > 0.5F ? (ten - 0.5F) * 0.12F : 0.0F;
        float sag = 1.4F * (1.0F - ten) + 0.15F;
        int n = Math.max(5, (int) (len * grow / 0.7F));
        Vector3f[] pts = new Vector3f[n + 1];
        for (int i = 0; i <= n; i++) {
            float k = i / (float) n, d = 0.9F + (len * grow - 0.9F) * k;
            float y = Mth.lerp(k, 2.2F, 1.1F) - sag * 4.0F * k * (1.0F - k) + 0.08F * Mth.sin(i * 1.7F + t * 0.3F)
                    + shake * Mth.sin(t * 2.3F + i * 2.1F);
            float side = 0.18F * Mth.sin(i * 0.9F + t * 0.15F) * (1.0F - ten);
            pts[i] = new Vector3f(dx * d - dz * side, y, dz * d + dx * side);
        }
        int body = FxDraw.colA(0xFFFFFF, fade);
        Vector3f look = cam.transform(new Vector3f(0, 0, -1));
        out.submitCustomGeometry(ps, FxDraw.translucent(RON_THORN), (p, b) -> {
            for (int i = 0; i < n; i++) {                                   // tige epineuse : bas de la texture, face camera
                float w = 0.62F - 0.18F * i / n;
                Vector3f side = new Vector3f(pts[i + 1]).sub(pts[i]).cross(look);
                if (side.lengthSquared() < 1e-6F) side.set(1, 0, 0);
                side.normalize().mul(w);
                FxDraw.quad(b, p, new Vector3f(pts[i]).sub(side), new Vector3f(pts[i]).add(side), new Vector3f(pts[i + 1]).add(side),
                        new Vector3f(pts[i + 1]).sub(side), 0.0F, 0.3F, 1.0F, 1.0F, body);
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            float pulse = 0.75F + 0.25F * Mth.sin(t * (0.3F + ten * 0.9F));
            int c = FxDraw.col(ten > 0.6F ? RonceraineEntity.PINK : RonceraineEntity.ROSE, Math.min(1.0F, 0.35F + 0.75F * ten) * pulse * fade);
            for (int i = 0; i < n; i++) FxDraw.ribbon(b, p, cam, pts[i], pts[i + 1], 0.45F, 0.45F, 0.0F, 1.0F, c, c);
            Vector3f e = pts[n];
            FxDraw.billboard(b, p, cam, e.x, e.y, e.z, 0.6F + 0.5F * ten, t * 0.1F, c);
        });
    }

    /** Foyer ouvert : bouche de forge chauffee a blanc devant Fornax (la fenetre ou frapper), gerbe de lumiere et halo au sol. */
    private void furnaceMouth(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 5.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 5.0F, 0.0F, 1.0F);
        float beat = 0.8F + 0.2F * Mth.sin(t * 0.9F), r = s.radius * open;
        out.submitCustomGeometry(ps, FxDraw.additive(FOR_CIRCLE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.05F, 0, r, t * 0.03F, FxDraw.col(FornaxEntity.HOT, 0.85F * beat * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.06F, 0, r * 1.6F, 0, FxDraw.col(FornaxEntity.EMBER, 0.55F * beat * fade));
            FxDraw.ground(b, p, 0, 0.07F, 0, r * 0.7F, 0, FxDraw.col(0xFFFFFF, 0.35F * beat * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) ->
                FxDraw.cylinder(b, p, 0, 0.0F, 0, r * 0.8F, 1.6F * open, 24, t * 0.06F, FxDraw.col(FornaxEntity.HOT, 0.45F * beat * fade)));
    }

    /** Rayon de soleil : colonne doree qui tombe du ciel sur la reine, coeur blanc qui palpite, halo au sol. */
    private void sunbeam(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 16.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 20.0F, 0.0F, 1.0F);
        float r = s.radius * open, beat = 0.85F + 0.15F * Mth.sin(t * 0.18F);
        out.submitCustomGeometry(ps, FxDraw.additive(RON_BEAM), (p, b) -> {
            FxDraw.cylinder(b, p, 0, 0, 0, r, 40.0F, 20, t * 0.004F, FxDraw.col(RonceraineEntity.SUN, 0.55F * beat * fade));
            FxDraw.cylinder(b, p, 0, 0, 0, r * 0.45F, 40.0F, 14, -t * 0.006F, FxDraw.col(0xFFFFFF, 0.5F * beat * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.06F, 0, r * 2.6F, 0, FxDraw.col(RonceraineEntity.SUN, 0.5F * beat * fade));
            FxDraw.ground(b, p, 0, 0.07F, 0, r * 1.2F, 0, FxDraw.col(0xFFFFFF, 0.35F * beat * fade));
        });
    }

    /** Eclosion solaire : anneau de lumiere doree qui court au ras du sol (le sauter), rideau lumineux, eclair au centre. */
    private void solarBloom(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = Math.max(1, s.delay);
        float k = FxDraw.ease(Mth.clamp(t / d, 0.0F, 1.0F));
        float fade = t <= d ? 1.0F : Mth.clamp(1.0F - (t - d) / 8.0F, 0.0F, 1.0F);
        if (fade <= 0) return;
        float r = Math.max(0.3F, s.radius * k);
        out.submitCustomGeometry(ps, FxDraw.additive(RON_BLOOM), (p, b) ->
                FxDraw.ground(b, p, 0, 0.06F, 0, r, t * 0.01F, FxDraw.col(0xFFFFFF, 0.95F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) -> {
            FxDraw.cylinder(b, p, 0, 0.0F, 0, r * 0.97F, 0.9F, Math.max(24, (int) (r * 6)), -t * 0.05F, FxDraw.col(RonceraineEntity.SUN, 0.75F * fade));
            FxDraw.cylinder(b, p, 0, 0.0F, 0, r * 0.92F, 0.45F, Math.max(24, (int) (r * 6)), t * 0.07F, FxDraw.col(RonceraineEntity.PINK, 0.3F * fade));
        });
        if (t < 10) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.07F, 0, 5.0F, 0, FxDraw.col(0xFFFFFF, 0.8F * (1 - t / 10.0F))));
    }

    // ------------------------------------------------------------------------------------------ Vesperal

    /** Encens : volutes violettes qui roulent au ras du sol et montent lentement ; voile au sol (nappe nocive) ou
     *  simple brume autour de l'organiste. */
    private void incense(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 10.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 22.0F, 0.0F, 1.0F);
        float r = s.radius;
        boolean pool = s.kind == DungeonHazardEntity.POOL;
        Random rnd = new Random(s.seed * 29L);
        if (pool) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.05F, 0, r * 1.2F * open, 0, FxDraw.col(VesperalEntity.SOUL, (0.35F + 0.1F * Mth.sin(t * 0.25F)) * fade)));
        out.submitCustomGeometry(ps, FxDraw.translucent(VES_SMOKE), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.08F, 0, r * 1.15F * open, t * 0.008F, FxDraw.colA(0xFFFFFF, (pool ? 0.75F : 0.35F) * fade));
            int n = pool ? 9 : 6;
            for (int i = 0; i < n; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI + t * 0.01F * (rnd.nextBoolean() ? 1 : -1);
                float rr = (0.2F + 0.8F * rnd.nextFloat()) * r * open;
                float life = 60.0F + rnd.nextFloat() * 40.0F, ph = ((t + rnd.nextFloat() * life) % life) / life;
                float h = 0.3F + ph * (pool ? 2.2F : 3.2F), size = (0.9F + rnd.nextFloat() * 0.9F) * (0.6F + 0.7F * ph);
                float alpha = Mth.sin(ph * Mth.PI) * (pool ? 0.6F : 0.35F) * fade * open;
                FxDraw.billboard(b, p, cam, Mth.cos(a) * rr, h, Mth.sin(a) * rr, size, a + t * 0.015F, FxDraw.colA(0xFFFFFF, alpha));
            }
        });
    }

    /** Onde d'accord / requiem : cercle de portees qui s'etend au ras du sol, rideau violet ; en annonce (VISUAL) l'onde se
     *  resserre sur l'organiste comme une inspiration. */
    private void chord(State s, PoseStack ps, SubmitNodeCollector out, Identifier tex, float tall) {
        float t = s.age, d = Math.max(1, s.delay);
        boolean charge = s.kind == DungeonHazardEntity.VISUAL;
        float k = FxDraw.ease(Mth.clamp(t / d, 0.0F, 1.0F));
        if (charge) k = 1.0F - k * 0.85F;
        float fade = charge ? Mth.clamp((s.life - t) / 6.0F, 0.0F, 1.0F) * Mth.clamp(t / 6.0F, 0.0F, 1.0F)
                : t <= d ? 1.0F : Mth.clamp(1.0F - (t - d) / 8.0F, 0.0F, 1.0F);
        if (fade <= 0) return;
        float r = Math.max(0.3F, s.radius * k), ff = fade;
        float hgt = (charge ? 0.4F : 0.85F) * tall;
        out.submitCustomGeometry(ps, FxDraw.additive(tex), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.06F, 0, r, t * 0.02F, FxDraw.col(0xFFFFFF, 0.9F * ff));
            FxDraw.ground(b, p, 0, 0.35F * tall, 0, r * 0.97F, -t * 0.03F, FxDraw.col(0xFFFFFF, 0.3F * ff));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) -> {
            FxDraw.cylinder(b, p, 0, 0.0F, 0, r * 0.95F, hgt, Math.max(24, (int) (r * 6)), t * 0.05F, FxDraw.col(VesperalEntity.SOUL, 0.8F * ff));
            FxDraw.cylinder(b, p, 0, 0.0F, 0, r * 0.9F, hgt * 0.55F, Math.max(24, (int) (r * 6)), -t * 0.07F, FxDraw.col(VesperalEntity.LILAC, 0.35F * ff));
        });
        if (!charge && t < 8) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.07F, 0, 3.0F * tall, 0, FxDraw.col(VesperalEntity.LILAC, 0.7F * (1 - t / 8.0F))));
    }

    /** Glas : cercle de cloche qui tourne et clignote ; au coup, colonne d'ame qui jaillit de la voute jusqu'au sol puis se
     *  dissipe, anneau de choc. */
    private void knell(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = Math.max(1, s.delay), r = s.radius;
        float warn = Mth.clamp(t / d, 0.0F, 1.0F);
        if (t < d) {
            float open = FxDraw.ease(Mth.clamp(t / 6.0F, 0.0F, 1.0F));
            float blink = 0.6F + 0.4F * Mth.sin(t * (0.4F + warn * 1.5F));
            out.submitCustomGeometry(ps, FxDraw.additive(VES_KNELL), (p, b) -> {
                FxDraw.ground(b, p, 0, 0.04F, 0, r * open, t * 0.03F, FxDraw.col(VesperalEntity.SOUL, (0.45F + 0.5F * warn) * blink));
                FxDraw.ground(b, p, 0, 0.05F, 0, r * open * (1.0F - 0.6F * warn), -t * 0.05F, FxDraw.col(VesperalEntity.LILAC, 0.35F * warn));
            });
            if (warn > 0.5F) out.submitCustomGeometry(ps, FxDraw.additive(VES_COLUMN), (p, b) ->
                    FxDraw.cylinder(b, p, 0, 0, 0, r * 0.25F, 12.0F, 12, t * 0.02F, FxDraw.col(VesperalEntity.SOUL, 0.18F * (warn - 0.5F) * 2)));
            return;
        }
        float up = t - d, fade = Mth.clamp((s.life - t) / 12.0F, 0.0F, 1.0F);
        float k = Mth.clamp(up / 3.0F, 0.0F, 1.0F), flash = Mth.clamp(1.0F - up / 10.0F, 0.0F, 1.0F);
        float cr = r * (0.55F + 0.25F * k) * (0.6F + 0.4F * fade);
        out.submitCustomGeometry(ps, FxDraw.additive(VES_COLUMN), (p, b) -> {
            float top = 12.0F, bottom = top * (1 - k);
            FxDraw.cylinder(b, p, 0, bottom, 0, cr, top - bottom, 14, -t * 0.05F, FxDraw.col(VesperalEntity.SOUL, 0.85F * fade));
            FxDraw.cylinder(b, p, 0, bottom, 0, cr * 0.5F, top - bottom, 10, t * 0.08F, FxDraw.col(0xFFFFFF, 0.5F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(VES_KNELL), (p, b) ->
                FxDraw.ground(b, p, 0, 0.05F, 0, r * (1.0F + 0.5F * (1 - flash)), t * 0.03F, FxDraw.col(VesperalEntity.LILAC, 0.8F * fade)));
        out.submitCustomGeometry(ps, FxDraw.decal(FxDraw.CRACK), (p, b) ->
                FxDraw.ground(b, p, 0, 0.035F, 0, r * 0.85F, (s.seed % 7) * 0.9F, FxDraw.colA(0x000000, 0.45F * fade)));
        if (flash > 0) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.06F, 0, r * 1.6F, 0, FxDraw.col(VesperalEntity.LILAC, 0.75F * flash)));
    }

    /** Fugue : portee lumineuse posee au sol qui s'annonce faiblement, puis une note de tete file le long de la ligne et
     *  l'allume derriere elle. */
    private void fugue(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = s.delay, yaw = s.yaw * Mth.DEG_TO_RAD;
        float dx = -Mth.sin(yaw), dz = Mth.cos(yaw), sx = dz, sz = -dx;
        int n = Math.max(1, (int) (s.radius / DungeonHazardEntity.LINE_STEP));
        float reach = Math.min(n, Math.max(0, (int) (s.life - d)));
        float len = (float) (1.2 + reach * DungeonHazardEntity.LINE_STEP);
        float head = t < d ? 0 : Math.min(len, (float) (1.2 + (t - d) * DungeonHazardEntity.LINE_STEP));
        float fade = Mth.clamp((s.life - t) / 8.0F, 0.0F, 1.0F), warn = Mth.clamp(t / Math.max(1, d), 0.0F, 1.0F);
        float w = 0.85F;
        out.submitCustomGeometry(ps, FxDraw.additive(VES_FUGUE), (p, b) -> {
            // annonce : toute la ligne, faible et qui palpite
            float a = (0.18F + 0.25F * warn) * (0.7F + 0.3F * Mth.sin(t * 0.6F)) * fade;
            FxDraw.quad(b, p, new Vector3f(sx * w, 0.04F, sz * w), new Vector3f(-sx * w, 0.04F, -sz * w),
                    new Vector3f(dx * len - sx * w, 0.04F, dz * len - sz * w), new Vector3f(dx * len + sx * w, 0.04F, dz * len + sz * w),
                    0, 0, 1, 1, FxDraw.col(VesperalEntity.SOUL, a));
            if (head > 0) FxDraw.quad(b, p, new Vector3f(sx * w, 0.05F, sz * w), new Vector3f(-sx * w, 0.05F, -sz * w),
                    new Vector3f(dx * head - sx * w, 0.05F, dz * head - sz * w), new Vector3f(dx * head + sx * w, 0.05F, dz * head + sz * w),
                    0, 1 - head / len, 1, 1, FxDraw.col(0xFFFFFF, 0.95F * fade));
        });
        if (t >= d && head < len) {
            float hx = dx * head, hz = dz * head;
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                    FxDraw.ground(b, p, hx, 0.07F, hz, 1.6F, 0, FxDraw.col(VesperalEntity.LILAC, 0.8F)));
            out.submitCustomGeometry(ps, FxDraw.additive(VES_COLUMN), (p, b) ->
                    FxDraw.cylinder(b, p, hx, 0, hz, 0.45F, 2.4F, 10, t * 0.1F, FxDraw.col(VesperalEntity.SOUL, 0.7F)));
            out.submitCustomGeometry(ps, FxDraw.translucent(VES_NOTE), (p, b) ->
                    FxDraw.billboard(b, p, cam, hx, 1.3F + 0.2F * Mth.sin(t * 0.8F), hz, 0.45F, 0.2F * Mth.sin(t * 0.5F), 0xFFFFFFFF));
        }
    }

    /** Note qui tombe : cercle de portee au sol, la note descend en se balancant et frappe a l'echeance (eclair lilas). */
    private void fallingNote(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay), r = s.radius;
        float warn = Mth.clamp(t / d, 0.0F, 1.0F);
        if (t < d) {
            float open = FxDraw.ease(Mth.clamp(t / 5.0F, 0.0F, 1.0F));
            out.submitCustomGeometry(ps, FxDraw.additive(VES_KNELL), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.04F + (s.seed % 4) * 0.002F, 0, r * open, -t * 0.05F,
                            FxDraw.col(VesperalEntity.LILAC, (0.35F + 0.5F * warn) * (0.7F + 0.3F * Mth.sin(t * 0.9F)))));
            float fall = d - 16;
            if (t >= fall) {
                float k = Mth.clamp((t - fall) / 16.0F, 0.0F, 1.0F);
                float y = 0.6F + 9.0F * (1 - k * k), sway = 0.6F * Mth.sin(t * 0.35F + s.seed) * (1 - k);
                out.submitCustomGeometry(ps, FxDraw.translucent(VES_NOTE), (p, b) ->
                        FxDraw.billboard(b, p, cam, sway, y, 0, 0.55F, 0.3F * Mth.sin(t * 0.4F), 0xFFFFFFFF));
                out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                        FxDraw.billboard(b, p, cam, sway, y, 0, 0.9F, 0, FxDraw.col(VesperalEntity.SOUL, 0.5F)));
            }
            return;
        }
        float k = Mth.clamp((t - d) / 10.0F, 0.0F, 1.0F), flash = 1.0F - k;
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.06F, 0, r * (1.2F + k), 0, FxDraw.col(VesperalEntity.LILAC, 0.8F * flash)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                FxDraw.ground(b, p, 0, 0.07F, 0, r * (0.6F + 1.4F * FxDraw.ease(k)), 0, FxDraw.col(VesperalEntity.SOUL, 0.8F * flash)));
    }

    /** Cercle de cierges (abri du Dies irae) : couronne de cierges dores au sol et colonne de lumiere chaude. */
    private void candleCircle(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 10.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
        float r = s.radius * open, beat = 0.85F + 0.15F * Mth.sin(t * 0.3F);
        out.submitCustomGeometry(ps, FxDraw.additive(VES_CANDLES), (p, b) ->
                FxDraw.ground(b, p, 0, 0.06F, 0, r * 1.1F, t * 0.01F, FxDraw.col(0xFFFFFF, 0.95F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) -> {
            FxDraw.cylinder(b, p, 0, 0, 0, r, 3.2F, 24, t * 0.02F, FxDraw.col(VesperalEntity.CANDLE, 0.55F * beat * fade));
            FxDraw.cylinder(b, p, 0, 0, 0, r * 0.96F, 1.4F, 24, -t * 0.03F, FxDraw.col(VesperalEntity.GOLD, 0.35F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.07F, 0, r * 1.5F, 0, FxDraw.col(VesperalEntity.CANDLE, 0.4F * beat * fade)));
    }

    /** Dies irae : la salle s'assombrit, cercle de runes violettes qui tourne de plus en plus vite ; au jugement, eclair
     *  d'ame sur toute la salle. */
    private void diesIrae(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = Math.max(1, s.delay), r = s.radius;
        float warn = Mth.clamp(t / d, 0.0F, 1.0F), open = FxDraw.ease(Mth.clamp(t / 16.0F, 0.0F, 1.0F));
        if (t < d) {
            out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.GLOW), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.03F, 0, r * 1.3F * open, 0, FxDraw.colA(0x000000, 0.55F * warn)));
            float spin = t * (0.01F + 0.04F * warn);
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RUNES), (p, b) -> {
                FxDraw.ground(b, p, 0, 0.04F, 0, r * open, spin, FxDraw.col(VesperalEntity.SOUL, (0.3F + 0.45F * warn) * (0.8F + 0.2F * Mth.sin(t * 0.5F))));
                FxDraw.ground(b, p, 0, 0.045F, 0, r * 0.55F * open, -spin * 1.6F, FxDraw.col(VesperalEntity.LILAC, 0.35F * warn));
            });
            return;
        }
        float k = Mth.clamp((t - d) / 12.0F, 0.0F, 1.0F), flash = 1.0F - k;
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.06F, 0, r * 1.4F, 0, FxDraw.col(VesperalEntity.LILAC, 0.85F * flash)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) ->
                FxDraw.cylinder(b, p, 0, 0, 0, r * (0.3F + 0.7F * FxDraw.ease(k)), 4.0F * flash, 48, t * 0.05F, FxDraw.col(VesperalEntity.SOUL, 0.8F * flash)));
    }

    // ------------------------------------------------------------------------------------------ Ysolde

    /** Coup d'eventail : secteur de dentelle de givre qui s'ouvre devant elle et s'efface. */
    private void fanSweep(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, yaw = s.yaw * Mth.DEG_TO_RAD, open = FxDraw.ease(Mth.clamp(t / 4.0F, 0.0F, 1.0F));
        float fade = Mth.clamp((s.life - t) / 8.0F, 0.0F, 1.0F), r = s.radius * (0.6F + 0.4F * open);
        float dx = -Mth.sin(yaw) * r, dz = Mth.cos(yaw) * r, sx = dz, sz = -dx;
        out.submitCustomGeometry(ps, FxDraw.additive(YSO_FAN), (p, b) -> FxDraw.quad(b, p,
                new Vector3f(-dx - sx, 0.08F, -dz - sz), new Vector3f(-dx + sx, 0.08F, -dz + sz), new Vector3f(dx + sx, 0.08F, dz + sz),
                new Vector3f(dx - sx, 0.08F, dz - sz), 0, 0, 1, 1, FxDraw.col(0xFFFFFF, 0.95F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, dx * 0.5F, 0.07F, dz * 0.5F, r * 0.8F, 0, FxDraw.col(YsoldeEntity.SPECTRE, 0.35F * fade)));
    }

    /** Brume de valse : ruban de brume glacee qui se deroule derriere elle et reste au sol, volutes qui tournent. */
    private void waltzTrail(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = s.delay, yaw = s.yaw * Mth.DEG_TO_RAD;
        float dx = -Mth.sin(yaw), dz = Mth.cos(yaw), sx = dz, sz = -dx, w = 1.1F;
        float len = (float) (1.2 + s.radius);
        float head = t < d ? 0 : Math.min(len, (float) (1.2 + (t - d) * DungeonHazardEntity.LINE_STEP));
        float fade = Mth.clamp((s.life - t) / 20.0F, 0.0F, 1.0F);
        if (head <= 0) return;
        float y = 0.06F + (s.seed % 5) * 0.002F, hd = head;
        out.submitCustomGeometry(ps, FxDraw.additive(YSO_WALTZ), (p, b) -> {
            FxDraw.quad(b, p, new Vector3f(sx * w, y, sz * w), new Vector3f(-sx * w, y, -sz * w), new Vector3f(dx * hd - sx * w, y, dz * hd - sz * w),
                    new Vector3f(dx * hd + sx * w, y, dz * hd + sz * w), 0, 0, 1, Math.min(1.0F, hd / len), FxDraw.col(0xFFFFFF, 0.9F * fade));
            FxDraw.quad(b, p, new Vector3f(sx * w * 0.6F, y + 0.5F, sz * w * 0.6F), new Vector3f(-sx * w * 0.6F, y + 0.5F, -sz * w * 0.6F),
                    new Vector3f(dx * hd - sx * w * 0.6F, y + 0.5F, dz * hd - sz * w * 0.6F), new Vector3f(dx * hd + sx * w * 0.6F, y + 0.5F, dz * hd + sz * w * 0.6F),
                    0, 0, 1, Math.min(1.0F, hd / len), FxDraw.col(YsoldeEntity.SPECTRE, 0.3F * fade));
        });
        Random rnd = new Random(s.seed * 13L);
        out.submitCustomGeometry(ps, FxDraw.additive(YSO_MIST), (p, b) -> {
            int n = (int) (hd / 1.6F);
            for (int i = 0; i < n; i++) {
                float k = (i + rnd.nextFloat()) * 1.6F, side = (rnd.nextFloat() - 0.5F) * 1.2F;
                FxDraw.billboard(b, p, cam, dx * k + sx * side, 0.5F + rnd.nextFloat() * 0.6F, dz * k + sz * side, 1.3F + rnd.nextFloat(),
                        t * 0.03F + i, FxDraw.col(YsoldeEntity.SPECTRE, 0.22F * fade));
            }
        });
    }

    /** Onde de soupir : anneau de volutes de brume qui s'etend au ras du sol (a sauter), rideau bleu-vert ; en petit, le soupir
     *  de la vraie comtesse au bal. */
    private void sighWave(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = Math.max(1, s.delay);
        boolean small = s.kind == DungeonHazardEntity.VISUAL;
        float k = FxDraw.ease(Mth.clamp(t / d, 0.0F, 1.0F));
        float fade = t <= d ? 1.0F : Mth.clamp(1.0F - (t - d) / 8.0F, 0.0F, 1.0F);
        if (fade <= 0) return;
        float r = Math.max(0.3F, s.radius * k), hgt = small ? 0.5F : 0.9F;
        out.submitCustomGeometry(ps, FxDraw.additive(YSO_SIGH), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.06F, 0, r, t * 0.02F, FxDraw.col(0xFFFFFF, 0.9F * fade));
            FxDraw.ground(b, p, 0, 0.35F, 0, r * 0.97F, -t * 0.03F, FxDraw.col(0xFFFFFF, 0.3F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) -> {
            FxDraw.cylinder(b, p, 0, 0.0F, 0, r * 0.95F, hgt, Math.max(24, (int) (r * 6)), t * 0.05F, FxDraw.col(YsoldeEntity.SPECTRE, 0.8F * fade));
            FxDraw.cylinder(b, p, 0, 0.0F, 0, r * 0.9F, hgt * 0.55F, Math.max(24, (int) (r * 6)), -t * 0.07F, FxDraw.col(YsoldeEntity.FROST, 0.35F * fade));
        });
    }

    /** Lustre qui tombe : rosace de bal qui tourne et clignote, ombre qui grossit ; le lustre de cristal tombe les 10 derniers
     *  ticks (armature d'or, pampilles, bougies), eclate sur le parquet. */
    private void chandelier(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay), r = s.radius;
        float warn = Mth.clamp(t / d, 0.0F, 1.0F), rot = (s.seed % 8) * 0.785F + t * 0.03F;
        if (t < d) {
            float open = FxDraw.ease(Mth.clamp(t / 6.0F, 0.0F, 1.0F));
            float blink = 0.6F + 0.4F * Mth.sin(t * (0.4F + warn * 1.5F));
            out.submitCustomGeometry(ps, FxDraw.additive(YSO_CIRCLE), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.04F + (s.seed % 4) * 0.002F, 0, r * open, t * 0.03F, FxDraw.col(YsoldeEntity.SPECTRE, (0.45F + 0.5F * warn) * blink)));
            out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.GLOW), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.035F, 0, r * (0.25F + 0.6F * warn), 0, FxDraw.colA(0x000000, 0.5F * warn)));
            float fall = d - 10;
            float y = t < fall ? 11.0F : 11.0F * (1 - ((t - fall) / 10.0F) * ((t - fall) / 10.0F));
            float yy = y + 0.6F;
            out.submitCustomGeometry(ps, FxDraw.translucent(YSO_CHANDELIER), (p, b) -> {
                box(b, p, 0, yy + 0.5F, 0, 0.12F, 0.6F, 0.12F, rot, 0xFFFFFFFF);            // tige
                box(b, p, 0, yy, 0, 0.7F, 0.12F, 0.7F, rot, 0xFFFFFFFF);                    // couronne
                for (int i = 0; i < 6; i++) {                                                // bras et bougies
                    float a = rot + i * Mth.TWO_PI / 6, cx = Mth.cos(a) * 0.95F, cz = Mth.sin(a) * 0.95F;
                    box(b, p, cx, yy + 0.1F, cz, 0.12F, 0.18F, 0.12F, a, 0xFFFFFFFF);
                    box(b, p, cx * 0.7F, yy - 0.35F, cz * 0.7F, 0.06F, 0.25F, 0.06F, a, 0xFFFFFFFF);
                }
            });
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
                for (int i = 0; i < 6; i++) {
                    float a = rot + i * Mth.TWO_PI / 6;
                    FxDraw.billboard(b, p, cam, Mth.cos(a) * 0.95F, yy + 0.45F, Mth.sin(a) * 0.95F, 0.45F, 0, FxDraw.col(YsoldeEntity.SPECTRE, 0.8F));
                }
            });
            return;
        }
        float k = Mth.clamp((t - d) / 8.0F, 0.0F, 1.0F), flash = 1.0F - k;
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.06F, 0, r * (1.2F + k), 0, FxDraw.col(YsoldeEntity.SPECTRE, 0.8F * flash)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                FxDraw.ground(b, p, 0, 0.07F, 0, r * (0.6F + 1.4F * FxDraw.ease(k)), 0, FxDraw.col(YsoldeEntity.FROST, 0.8F * flash)));
    }

    /** Danseurs fantomes : la ligne s'annonce en brume pale, puis un couple spectral traverse la salle en valsant, trainee de brume. */
    private void ghostDancers(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = s.delay, yaw = s.yaw * Mth.DEG_TO_RAD;
        float dx = -Mth.sin(yaw), dz = Mth.cos(yaw), sx = dz, sz = -dx;
        float len = (float) (1.2 + s.radius);
        float warn = Mth.clamp(t / Math.max(1, d), 0.0F, 1.0F);
        if (t < d) {
            out.submitCustomGeometry(ps, FxDraw.additive(YSO_WALTZ), (p, b) -> FxDraw.quad(b, p, new Vector3f(sx * 0.6F, 0.05F, sz * 0.6F),
                    new Vector3f(-sx * 0.6F, 0.05F, -sz * 0.6F), new Vector3f(dx * len - sx * 0.6F, 0.05F, dz * len - sz * 0.6F),
                    new Vector3f(dx * len + sx * 0.6F, 0.05F, dz * len + sz * 0.6F), 0, 0, 1, 1, FxDraw.col(YsoldeEntity.SPECTRE, 0.15F + 0.35F * warn)));
            return;
        }
        float head = (float) (1.2 + (t - d) * DungeonHazardEntity.LINE_STEP);
        if (head > len + 2) return;
        float hx = dx * head, hz = dz * head, tail = Math.max(0, head - 5.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(YSO_WALTZ), (p, b) -> FxDraw.quad(b, p, new Vector3f(dx * tail + sx * 0.8F, 0.06F, dz * tail + sz * 0.8F),
                new Vector3f(dx * tail - sx * 0.8F, 0.06F, dz * tail - sz * 0.8F), new Vector3f(hx - sx * 0.8F, 0.06F, hz - sz * 0.8F),
                new Vector3f(hx + sx * 0.8F, 0.06F, hz + sz * 0.8F), 0, 0, 1, 1, FxDraw.col(0xFFFFFF, 0.7F)));
        out.submitCustomGeometry(ps, FxDraw.additive(YSO_DANCER), (p, b) ->
                FxDraw.billboard(b, p, cam, hx, 1.3F + 0.15F * Mth.sin(t * 0.5F), hz, 1.5F, 0.25F * Mth.sin(t * 0.4F), FxDraw.col(0xFFFFFF, 0.95F)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.ground(b, p, hx, 0.07F, hz, 1.6F, 0, FxDraw.col(YsoldeEntity.SPECTRE, 0.6F));
            FxDraw.billboard(b, p, cam, hx, 1.3F, hz, 2.0F, 0, FxDraw.col(YsoldeEntity.SPECTRE, 0.35F));
        });
    }

    /** Rideau d'ombre : la travee s'assombrit, puis des pans de velours tombent de haut l'un apres l'autre le long de la ligne. */
    private void curtain(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = s.delay, yaw = s.yaw * Mth.DEG_TO_RAD;
        float dx = -Mth.sin(yaw), dz = Mth.cos(yaw), sx = dz, sz = -dx;
        float len = (float) (1.2 + s.radius), warn = Mth.clamp(t / Math.max(1, d), 0.0F, 1.0F);
        float fade = Mth.clamp((s.life - t) / 12.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.GLOW), (p, b) -> FxDraw.quad(b, p, new Vector3f(sx * 0.9F, 0.04F, sz * 0.9F),
                new Vector3f(-sx * 0.9F, 0.04F, -sz * 0.9F), new Vector3f(dx * len - sx * 0.9F, 0.04F, dz * len - sz * 0.9F),
                new Vector3f(dx * len + sx * 0.9F, 0.04F, dz * len + sz * 0.9F), 0, 0, 1, 1, FxDraw.colA(0x000000, 0.45F * warn * fade)));
        if (t < d) return;
        float head = Math.min(len, (float) (1.2 + (t - d) * DungeonHazardEntity.LINE_STEP));
        out.submitCustomGeometry(ps, FxDraw.translucent(YSO_CURTAIN), (p, b) -> {
            for (float k = 0; k < head; k += 1.4F) {
                float since = (head - k) / (float) DungeonHazardEntity.LINE_STEP;          // ticks depuis le passage de la tete
                float drop = FxDraw.ease(Mth.clamp(since / 6.0F, 0.0F, 1.0F)), top = 3.4F, bot = top - 3.4F * drop;
                float k1 = Math.min(head, k + 1.45F);
                FxDraw.quad(b, p, new Vector3f(dx * k, bot, dz * k), new Vector3f(dx * k1, bot, dz * k1), new Vector3f(dx * k1, top, dz * k1),
                        new Vector3f(dx * k, top, dz * k), 0, 0, 1, drop, FxDraw.colA(0xFFFFFF, fade));
            }
        });
    }

    /** Nappe de brume spectrale : volutes bleu-vert qui montent et tournent, nappe au sol (le bal se brouille). */
    private void spectralMist(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 6.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 14.0F, 0.0F, 1.0F);
        float r = s.radius;
        Random rnd = new Random(s.seed * 37L);
        out.submitCustomGeometry(ps, FxDraw.additive(YSO_MIST), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.08F, 0, r * 1.2F * open, t * 0.02F, FxDraw.col(YsoldeEntity.SPECTRE, 0.6F * fade));
            int n = 8 + (int) (r * 2);
            for (int i = 0; i < n; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI + t * 0.03F * (rnd.nextBoolean() ? 1 : -1);
                float rr = (0.2F + 0.8F * rnd.nextFloat()) * r * open, h = 0.4F + rnd.nextFloat() * 3.0F + t * 0.02F;
                FxDraw.billboard(b, p, cam, Mth.cos(a) * rr, h, Mth.sin(a) * rr, 1.2F + rnd.nextFloat() * 1.4F, a + t * 0.03F,
                        FxDraw.col(rnd.nextInt(3) == 0 ? YsoldeEntity.FROST : YsoldeEntity.SPECTRE, (0.3F + 0.2F * rnd.nextFloat()) * fade * open));
            }
        });
    }

    /** Main d'ombre : une tache noire s'etend sous la cible, puis une main griffue de fumee jaillit du parquet et se referme. */
    private void shadowHand(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay), r = s.radius, warn = Mth.clamp(t / d, 0.0F, 1.0F);
        float fade = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, r * (0.4F + 0.8F * warn), 0, FxDraw.colA(0x000000, 0.7F * fade)));
        if (t < d) return;
        float k = Mth.clamp((t - d) / 5.0F, 0.0F, 1.0F), sink = Mth.clamp((t - d - 14) / 12.0F, 0.0F, 1.0F);
        float y = -1.2F + 2.4F * FxDraw.ease(k) - 2.4F * sink;
        out.submitCustomGeometry(ps, FxDraw.translucent(YSO_HAND), (p, b) ->
                FxDraw.billboard(b, p, cam, 0, y + 0.2F, 0, 1.5F, 0, FxDraw.colA(0xFFFFFF, fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.06F, 0, r * 1.3F, 0, FxDraw.col(YsoldeEntity.SPECTRE, 0.4F * (1 - sink) * fade)));
    }

    /** Piste du bal des spectres : grande rosace de parquet lumineuse sous la ronde, qui tourne lentement ; halo qui palpite. */
    private void ballFloor(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 20.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 20.0F, 0.0F, 1.0F);
        float r = (s.radius + 1.8F) * open, beat = 0.8F + 0.2F * Mth.sin(t * 0.08F);
        out.submitCustomGeometry(ps, FxDraw.additive(YSO_CIRCLE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.03F, 0, r, t * 0.006F, FxDraw.col(YsoldeEntity.SPECTRE, 0.55F * beat * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.035F, 0, r * 1.2F, 0, FxDraw.col(YsoldeEntity.SPECTRE, 0.18F * beat * fade)));
    }

    // ------------------------------------------------------------------------------------------ Jadeon

    /** Paume de jade : l'empreinte d'or s'allume au sol, une paume geante de jade descend du ciel et s'abat ; eclair et anneau. */
    private void jadePalm(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = Math.max(1, s.delay), r = s.radius, warn = Mth.clamp(t / d, 0.0F, 1.0F);
        float rot = -s.yaw * Mth.DEG_TO_RAD + Mth.PI;
        if (t < d) {
            float blink = 0.7F + 0.3F * Mth.sin(t * (0.4F + warn));
            out.submitCustomGeometry(ps, FxDraw.additive(JAD_PALM), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.05F, 0, r, rot, FxDraw.col(JadeonEntity.GOLD, (0.35F + 0.6F * warn) * blink)));
            float y = 7.0F * (1 - FxDraw.ease(warn)) + 0.3F;
            out.submitCustomGeometry(ps, FxDraw.additive(JAD_PALM), (p, b) ->
                    FxDraw.ground(b, p, 0, y, 0, r * (0.9F + 0.2F * warn), rot, FxDraw.col(JadeonEntity.SPIRIT, 0.25F + 0.5F * warn)));
            out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.GLOW), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.04F, 0, r * (0.4F + 0.7F * warn), 0, FxDraw.colA(0x000000, 0.4F * warn)));
            return;
        }
        float k = Mth.clamp((t - d) / 10.0F, 0.0F, 1.0F), flash = 1.0F - k;
        out.submitCustomGeometry(ps, FxDraw.additive(JAD_PALM), (p, b) ->
                FxDraw.ground(b, p, 0, 0.06F, 0, r, rot, FxDraw.col(JadeonEntity.PALE, 0.9F * flash)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                FxDraw.ground(b, p, 0, 0.07F, 0, r * (0.8F + 1.6F * FxDraw.ease(k)), 0, FxDraw.col(JadeonEntity.GOLD, 0.8F * flash)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) ->
                FxDraw.cylinder(b, p, 0, 0, 0, r * (0.7F + 0.8F * k), 1.4F * flash, 28, t * 0.05F, FxDraw.col(JadeonEntity.SPIRIT, 0.7F * flash)));
    }

    /** Dragon d'esprit : la travee s'annonce en vert pale, puis un long dragon de jade ondule le long de la ligne (tete, corps
     *  d'ecailles qui serpente, lueur au sol sous la tete). */
    private void jadeDragon(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = s.delay, yaw = s.yaw * Mth.DEG_TO_RAD;
        float dx = -Mth.sin(yaw), dz = Mth.cos(yaw), sx = dz, sz = -dx;
        float len = (float) (1.2 + s.radius), warn = Mth.clamp(t / Math.max(1, d), 0.0F, 1.0F);
        if (t < d) {
            out.submitCustomGeometry(ps, FxDraw.additive(JAD_SCALES), (p, b) -> FxDraw.quad(b, p, new Vector3f(sx * 0.9F, 0.05F, sz * 0.9F),
                    new Vector3f(-sx * 0.9F, 0.05F, -sz * 0.9F), new Vector3f(dx * len - sx * 0.9F, 0.05F, dz * len - sz * 0.9F),
                    new Vector3f(dx * len + sx * 0.9F, 0.05F, dz * len + sz * 0.9F), 0, 0, 1, len / 4.0F, FxDraw.col(JadeonEntity.SPIRIT, 0.12F + 0.3F * warn)));
            return;
        }
        float head = (float) (1.2 + (t - d) * DungeonHazardEntity.LINE_STEP);
        if (head > len + 9) return;
        int n = 18;
        Vector3f[] pts = new Vector3f[n + 1];
        for (int i = 0; i <= n; i++) {
            float k = head - i * 0.5F;
            float wig = Mth.sin(k * 0.55F - t * 0.25F) * 1.1F, up = 1.3F + Mth.sin(k * 0.4F - t * 0.2F) * 0.5F;
            pts[i] = new Vector3f(dx * k + sx * wig, up, dz * k + sz * wig);
        }
        Vector3f look = cam.transform(new Vector3f(0, 0, -1));
        out.submitCustomGeometry(ps, FxDraw.additive(JAD_SCALES), (p, b) -> {
            for (int i = 0; i < n; i++) {
                Vector3f a = pts[i + 1], c = pts[i];
                float w0 = 0.75F * (1 - (i + 1) / (float) (n + 2)), w1 = 0.75F * (1 - i / (float) (n + 2));
                Vector3f side = new Vector3f(c).sub(a).cross(look);
                if (side.lengthSquared() < 1e-6F) side.set(1, 0, 0);
                side.normalize();
                FxDraw.quad(b, p, new Vector3f(a).sub(new Vector3f(side).mul(w0)), new Vector3f(a).add(new Vector3f(side).mul(w0)),
                        new Vector3f(c).add(new Vector3f(side).mul(w1)), new Vector3f(c).sub(new Vector3f(side).mul(w1)),
                        0, (i + 1) * 0.12F, 1, i * 0.12F, FxDraw.col(0xFFFFFF, 0.95F * (1 - i / (float) (n + 4))));
            }
        });
        Vector3f h = pts[0];
        out.submitCustomGeometry(ps, FxDraw.additive(JAD_HEAD), (p, b) ->
                FxDraw.billboard(b, p, cam, h.x, h.y + 0.2F, h.z, 1.3F, 0, FxDraw.col(0xFFFFFF, 1.0F)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.ground(b, p, h.x, 0.07F, h.z, 2.0F, 0, FxDraw.col(JadeonEntity.SPIRIT, 0.6F));
            FxDraw.billboard(b, p, cam, h.x, h.y, h.z, 2.2F, 0, FxDraw.col(JadeonEntity.SPIRIT, 0.35F));
        });
    }

    /** Porte de lune : cercle de treillis qui tourne et clignote de plus en plus vite ; elle se referme dans un eclair et une
     *  colonne de jade. La porte sure est doree, calme, une colonne de lumiere d'or au-dessus. */
    private void moonGate(State s, PoseStack ps, SubmitNodeCollector out, boolean safe) {
        float t = s.age, d = Math.max(1, s.delay), r = s.radius, warn = Mth.clamp(t / d, 0.0F, 1.0F);
        float open = FxDraw.ease(Mth.clamp(t / 8.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 8.0F, 0.0F, 1.0F);
        if (safe) {
            float beat = 0.8F + 0.2F * Mth.sin(t * 0.15F);
            out.submitCustomGeometry(ps, FxDraw.additive(JAD_GATE), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.05F, 0, r * open, t * 0.01F, FxDraw.col(JadeonEntity.GOLD, 0.9F * beat * fade)));
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) ->
                    FxDraw.cylinder(b, p, 0, 0, 0, r * 0.85F * open, 3.0F, 24, t * 0.02F, FxDraw.col(JadeonEntity.GOLD, 0.35F * beat * fade)));
            return;
        }
        if (t < d) {
            float blink = 0.6F + 0.4F * Mth.sin(t * (0.3F + warn * 1.6F));
            out.submitCustomGeometry(ps, FxDraw.additive(JAD_GATE), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.05F + (s.seed % 4) * 0.002F, 0, r * open, -t * 0.02F, FxDraw.col(JadeonEntity.SPIRIT, (0.4F + 0.5F * warn) * blink)));
            return;
        }
        float k = Mth.clamp((t - d) / 10.0F, 0.0F, 1.0F), flash = 1.0F - k;
        out.submitCustomGeometry(ps, FxDraw.additive(JAD_GATE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.06F, 0, r, 0, FxDraw.col(JadeonEntity.PALE, 0.9F * flash)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) ->
                FxDraw.cylinder(b, p, 0, 0, 0, r * 0.9F, 4.0F * flash + 0.5F, 24, t * 0.06F, FxDraw.col(JadeonEntity.SPIRIT, 0.8F * flash)));
    }

    /** Anneau de jade : anneau grave a la grecque qui s'elargit au ras du sol (a sauter), rideau vert. */
    private void jadeRing(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = Math.max(1, s.delay);
        float k = FxDraw.ease(Mth.clamp(t / d, 0.0F, 1.0F));
        float fade = t <= d ? 1.0F : Mth.clamp(1.0F - (t - d) / 8.0F, 0.0F, 1.0F);
        if (fade <= 0) return;
        float r = Math.max(0.3F, s.radius * k);
        out.submitCustomGeometry(ps, FxDraw.additive(JAD_RING), (p, b) -> FxDraw.ground(b, p, 0, 0.06F, 0, r, t * 0.02F, FxDraw.col(0xFFFFFF, 0.95F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) -> {
            FxDraw.cylinder(b, p, 0, 0, 0, r * 0.86F, 0.8F, Math.max(24, (int) (r * 6)), t * 0.05F, FxDraw.col(JadeonEntity.SPIRIT, 0.8F * fade));
            FxDraw.cylinder(b, p, 0, 0, 0, r * 0.84F, 0.45F, Math.max(24, (int) (r * 6)), -t * 0.07F, FxDraw.col(JadeonEntity.GOLD, 0.35F * fade));
        });
    }

    /** Petales tranchants : la ligne s'annonce en rose pale, puis trois petales de jade fusent en tournoyant, trainee rose. */
    private void petalLine(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = s.delay, yaw = s.yaw * Mth.DEG_TO_RAD;
        float dx = -Mth.sin(yaw), dz = Mth.cos(yaw), sx = dz, sz = -dx;
        float len = (float) (1.2 + s.radius), warn = Mth.clamp(t / Math.max(1, d), 0.0F, 1.0F);
        if (t < d) {
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.quad(b, p, new Vector3f(sx * 0.35F, 0.05F, sz * 0.35F),
                    new Vector3f(-sx * 0.35F, 0.05F, -sz * 0.35F), new Vector3f(dx * len - sx * 0.35F, 0.05F, dz * len - sz * 0.35F),
                    new Vector3f(dx * len + sx * 0.35F, 0.05F, dz * len + sz * 0.35F), 0, 0, 1, 1, FxDraw.col(0xFF9CB8, 0.15F + 0.4F * warn)));
            return;
        }
        float head = (float) (1.2 + (t - d) * DungeonHazardEntity.LINE_STEP * 1.2);
        if (head > len + 1) return;
        out.submitCustomGeometry(ps, FxDraw.additive(JAD_PETAL), (p, b) -> {
            for (int i = 0; i < 3; i++) {
                float k = head - i * 0.7F, off = (i - 1) * 0.35F;
                FxDraw.billboard(b, p, cam, dx * k + sx * off, 0.6F + 0.1F * i, dz * k + sz * off, 0.55F, t * 0.6F + i * 2, FxDraw.col(0xFFFFFF, 1.0F));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            float tail = Math.max(0, head - 3.0F);
            FxDraw.quad(b, p, new Vector3f(dx * tail + sx * 0.3F, 0.06F, dz * tail + sz * 0.3F), new Vector3f(dx * tail - sx * 0.3F, 0.06F, dz * tail - sz * 0.3F),
                    new Vector3f(dx * head - sx * 0.3F, 0.06F, dz * head - sz * 0.3F), new Vector3f(dx * head + sx * 0.3F, 0.06F, dz * head + sz * 0.3F),
                    0, 0, 1, 1, FxDraw.col(0xFF9CB8, 0.6F));
        });
    }

    /** Regard de l'Empereur : secteur de rayons d'or qui part de lui et suit sa rotation, bord net qui palpite. */
    private void emperorGaze(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 20.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
        float yaw = s.yaw * Mth.DEG_TO_RAD, r = s.radius * open;
        float dx = -Mth.sin(yaw) * r, dz = Mth.cos(yaw) * r, sx = Mth.cos(yaw) * r, sz = Mth.sin(yaw) * r;
        float beat = 0.75F + 0.25F * Mth.sin(t * 0.2F);
        out.submitCustomGeometry(ps, FxDraw.additive(JAD_GAZE), (p, b) -> {
            FxDraw.quad(b, p, new Vector3f(-sx, 0.09F, -sz), new Vector3f(sx, 0.09F, sz), new Vector3f(dx + sx, 0.09F, dz + sz),
                    new Vector3f(dx - sx, 0.09F, dz - sz), 0, 0, 1, 1, FxDraw.col(0xFFE6A0, 0.7F * beat * fade));
            FxDraw.quad(b, p, new Vector3f(-sx, 1.2F, -sz), new Vector3f(sx, 1.2F, sz), new Vector3f(dx + sx, 1.2F, dz + sz),
                    new Vector3f(dx - sx, 1.2F, dz - sz), 0, 0, 1, 1, FxDraw.col(JadeonEntity.GOLD, 0.12F * fade));
        });
    }

    /** Gangue de jade : des cristaux de jade jaillissent du sol autour de la victime et l'enserrent, puis se brisent. */
    private void jadeCrust(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, grow = FxDraw.ease(Mth.clamp(t / 6.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 8.0F, 0.0F, 1.0F);
        float r = s.radius * 0.7F, h = 2.1F * grow * (0.5F + 0.5F * fade);
        out.submitCustomGeometry(ps, FxDraw.translucent(JAD_CRUST), (p, b) -> {
            for (int i = 0; i < 6; i++) {
                float a0 = Mth.TWO_PI * i / 6 + 0.3F, a1 = Mth.TWO_PI * (i + 1) / 6 + 0.3F;
                FxDraw.quad(b, p, new Vector3f(Mth.cos(a0) * r, 0, Mth.sin(a0) * r), new Vector3f(Mth.cos(a1) * r, 0, Mth.sin(a1) * r),
                        new Vector3f(Mth.cos(a1) * r * 0.8F, h, Mth.sin(a1) * r * 0.8F), new Vector3f(Mth.cos(a0) * r * 0.8F, h, Mth.sin(a0) * r * 0.8F),
                        0, 0, 1, 1, FxDraw.colA(0xFFFFFF, fade));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.06F, 0, r * 2.2F, 0, FxDraw.col(JadeonEntity.SPIRIT, 0.5F * fade)));
    }

    /** Mandala de meditation : lotus et trigrammes d'or qui tournent lentement sous l'empereur, halo qui palpite. */
    private void mandala(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 20.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 20.0F, 0.0F, 1.0F);
        float r = s.radius * open, beat = 0.8F + 0.2F * Mth.sin(t * 0.08F);
        out.submitCustomGeometry(ps, FxDraw.additive(JAD_MANDALA), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.03F, 0, r, t * 0.006F, FxDraw.col(0xFFFFFF, 0.8F * beat * fade));
            FxDraw.ground(b, p, 0, 0.035F, 0, r * 0.6F, -t * 0.01F, FxDraw.col(JadeonEntity.SPIRIT, 0.4F * fade));
        });
    }

    /** Onde du gong : anneau d'or qui s'elargit, rideau dore. */
    private void gongWave(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = Math.max(1, s.delay), k = FxDraw.ease(Mth.clamp(t / d, 0.0F, 1.0F));
        float fade = Mth.clamp(1.0F - t / (float) Math.max(1, s.life), 0.0F, 1.0F);
        float r = Math.max(0.3F, s.radius * k);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.08F, 0, r, 0, FxDraw.col(JadeonEntity.GOLD, 0.9F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) ->
                FxDraw.cylinder(b, p, 0, 0, 0, r * 0.95F, 1.6F, Math.max(24, (int) (r * 6)), t * 0.05F, FxDraw.col(JadeonEntity.GOLD, 0.5F * fade)));
    }

    // ------------------------------------------------------------------------------------------ Fornax

    /** Coulee de metal (ou faille de la fournaise) : la ligne s'annonce faiblement, puis le metal avance et l'allume derriere lui,
     *  lueur et bouillonnement a la tete ; la faille est plus etroite, plus rouge, et jaillit en gerbes. */
    private void moltenFlow(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam, float w, boolean crack) {
        float t = s.age, d = s.delay, yaw = s.yaw * Mth.DEG_TO_RAD;
        float dx = -Mth.sin(yaw), dz = Mth.cos(yaw), sx = dz, sz = -dx;
        int n = Math.max(1, (int) (s.radius / DungeonHazardEntity.LINE_STEP));
        float reach = Math.min(n, Math.max(0, (int) (s.life - d)));
        float len = (float) (1.2 + reach * DungeonHazardEntity.LINE_STEP);
        float head = t < d ? 0 : Math.min(len, (float) (1.2 + (t - d) * DungeonHazardEntity.LINE_STEP));
        float fade = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F), warn = Mth.clamp(t / Math.max(1, d), 0.0F, 1.0F);
        float y = 0.04F + (s.seed % 5) * 0.002F;
        out.submitCustomGeometry(ps, FxDraw.additive(FOR_FLOW), (p, b) -> {
            float a = (crack ? 0.25F + 0.3F * warn : 0.15F) * (0.7F + 0.3F * Mth.sin(t * 0.7F)) * fade;
            FxDraw.quad(b, p, new Vector3f(sx * w * 0.6F, y, sz * w * 0.6F), new Vector3f(-sx * w * 0.6F, y, -sz * w * 0.6F),
                    new Vector3f(dx * len - sx * w * 0.6F, y, dz * len - sz * w * 0.6F), new Vector3f(dx * len + sx * w * 0.6F, y, dz * len + sz * w * 0.6F),
                    0, 0, 1, 1, FxDraw.col(crack ? 0xE0400A : FornaxEntity.EMBER, a));
            if (head > 0) FxDraw.quad(b, p, new Vector3f(sx * w, y + 0.01F, sz * w), new Vector3f(-sx * w, y + 0.01F, -sz * w),
                    new Vector3f(dx * head - sx * w, y + 0.01F, dz * head - sz * w), new Vector3f(dx * head + sx * w, y + 0.01F, dz * head + sz * w),
                    0, 1 - head / len, 1, 1, FxDraw.col(0xFFFFFF, 0.95F * fade));
        });
        if (t >= d && head < len) {
            float hx = dx * head, hz = dz * head;
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
                FxDraw.ground(b, p, hx, 0.07F, hz, crack ? 1.4F : 1.9F, 0, FxDraw.col(FornaxEntity.EMBER, 0.85F));
                FxDraw.billboard(b, p, cam, hx, crack ? 0.9F : 0.5F, hz, crack ? 0.9F : 0.7F, t * 0.2F, FxDraw.col(FornaxEntity.HOT, 0.8F));
            });
            if (crack) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) ->
                    FxDraw.cylinder(b, p, hx, 0, hz, 0.45F, 1.8F, 10, t * 0.1F, FxDraw.col(FornaxEntity.EMBER, 0.75F)));
        }
    }

    /** Flaque de metal en fusion : croute craquelee qui s'etale, lueur qui palpite dans les fissures. */
    private void moltenPool(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 8.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 20.0F, 0.0F, 1.0F);
        float r = s.radius * open, rot = (s.seed % 13) * 0.48F;
        out.submitCustomGeometry(ps, FxDraw.translucent(FOR_POOL), (p, b) ->
                FxDraw.ground(b, p, 0, 0.03F + (s.seed % 5) * 0.002F, 0, r, rot, FxDraw.colA(0xFFFFFF, 0.95F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.05F, 0, r * 1.15F, 0, FxDraw.col(FornaxEntity.EMBER, (0.4F + 0.15F * Mth.sin(t * 0.25F + s.seed)) * fade)));
    }

    /** Onde de chaleur : anneau de braise qui court au ras du sol (a sauter), rideau orange, eclair au centre. */
    private void heatWave(State s, PoseStack ps, SubmitNodeCollector out, float tall) {
        float t = s.age, d = Math.max(1, s.delay);
        boolean visual = s.kind == DungeonHazardEntity.VISUAL;
        float k = FxDraw.ease(Mth.clamp(t / d, 0.0F, 1.0F));
        float fade = t <= d ? 1.0F : Mth.clamp(1.0F - (t - d) / 8.0F, 0.0F, 1.0F);
        if (fade <= 0) return;
        float r = Math.max(0.3F, s.radius * k), hgt = (visual ? 0.5F : 0.9F) * tall;
        out.submitCustomGeometry(ps, FxDraw.additive(FOR_WAVE), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.06F, 0, r, t * 0.02F, FxDraw.col(0xFFFFFF, 0.95F * fade));
            FxDraw.ground(b, p, 0, 0.4F * tall, 0, r * 0.97F, -t * 0.03F, FxDraw.col(0xFFFFFF, 0.3F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) -> {
            FxDraw.cylinder(b, p, 0, 0.0F, 0, r * 0.95F, hgt, Math.max(24, (int) (r * 6)), t * 0.05F, FxDraw.col(FornaxEntity.EMBER, 0.85F * fade));
            FxDraw.cylinder(b, p, 0, 0.0F, 0, r * 0.9F, hgt * 0.5F, Math.max(24, (int) (r * 6)), -t * 0.07F, FxDraw.col(FornaxEntity.HOT, 0.35F * fade));
        });
        if (t < 8) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.07F, 0, 3.0F * tall, 0, FxDraw.col(FornaxEntity.HOT, 0.75F * (1 - t / 8.0F))));
    }

    /** Pave texture (6 faces) centre en (x, y, z), demi-tailles hx, hy, hz, tourne de rot autour de y. */
    private static void box(com.mojang.blaze3d.vertex.VertexConsumer b, PoseStack.Pose p, float x, float y, float z, float hx, float hy, float hz,
                            float rot, int col) {
        float c = Mth.cos(rot), sn = Mth.sin(rot);
        Vector3f[] v = new Vector3f[8];
        for (int i = 0; i < 8; i++) {
            float lx = (i & 1) == 0 ? -hx : hx, ly = (i & 2) == 0 ? -hy : hy, lz = (i & 4) == 0 ? -hz : hz;
            v[i] = new Vector3f(x + lx * c - lz * sn, y + ly, z + lx * sn + lz * c);
        }
        int[][] f = {{0, 1, 3, 2}, {5, 4, 6, 7}, {4, 0, 2, 6}, {1, 5, 7, 3}, {2, 3, 7, 6}, {4, 5, 1, 0}};
        for (int[] q : f) FxDraw.quad(b, p, v[q[0]], v[q[1]], v[q[2]], v[q[3]], 0, 0, 1, 1, col);
    }

    /** Enclume qui tombe : cercle de forge qui tourne et clignote, ombre qui grossit ; l'enclume tombe du plafond les 8 derniers
     *  ticks (table, taille, pied, bigorne), se fiche dans les dalles, failles de lave, puis s'enfonce. */
    private void fallingAnvil(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = Math.max(1, s.delay), r = s.radius;
        float warn = Mth.clamp(t / d, 0.0F, 1.0F), rot = (s.seed % 8) * 0.785F;
        float y;
        if (t < d) {
            float open = FxDraw.ease(Mth.clamp(t / 6.0F, 0.0F, 1.0F));
            float blink = 0.6F + 0.4F * Mth.sin(t * (0.4F + warn * 1.5F));
            out.submitCustomGeometry(ps, FxDraw.additive(FOR_CIRCLE), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.04F + (s.seed % 4) * 0.002F, 0, r * open, t * 0.03F, FxDraw.col(FornaxEntity.EMBER, (0.45F + 0.5F * warn) * blink)));
            out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.GLOW), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.035F, 0, r * (0.25F + 0.6F * warn), 0, FxDraw.colA(0x000000, 0.55F * warn)));
            float fall = d - 8;
            if (t < fall) return;
            float k = (t - fall) / 8.0F;
            y = 12.0F * (1 - k * k);
        } else {
            float k = Mth.clamp((t - d) / 6.0F, 0.0F, 1.0F), flash = 1.0F - k;
            float sink = Mth.clamp((t - d - 14) / 16.0F, 0.0F, 1.0F);
            y = -0.25F - 1.6F * sink;
            float fade = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
            out.submitCustomGeometry(ps, FxDraw.additive(FOR_CRACKS), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.045F, 0, r * 1.2F, rot, FxDraw.col(FornaxEntity.EMBER, (0.5F + 0.5F * flash) * fade)));
            if (flash > 0) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.06F, 0, r * 1.6F, 0, FxDraw.col(FornaxEntity.HOT, 0.7F * flash)));
        }
        float yy = y;
        out.submitCustomGeometry(ps, FxDraw.translucent(FOR_ANVIL), (p, b) -> {
            box(b, p, 0, yy + 0.25F, 0, 0.55F, 0.25F, 0.4F, rot, 0xFFFFFFFF);            // pied
            box(b, p, 0, yy + 0.65F, 0, 0.32F, 0.18F, 0.25F, rot, 0xFFFFFFFF);           // taille
            box(b, p, 0, yy + 1.05F, 0, 0.85F, 0.22F, 0.42F, rot, 0xFFFFFFFF);           // table
            float bx = -1.1F * Mth.cos(rot), bz = -1.1F * Mth.sin(rot);
            box(b, p, bx, yy + 1.08F, bz, 0.3F, 0.15F, 0.22F, rot, 0xFFFFFFFF);          // bigorne
        });
    }

    // ------------------------------------------------------------------------------------------ Alchimere

    /** Pince d'Alchimere : l'eclaboussure s'annonce en vert qui clignote (ombre de la pince qui descend), puis eclate : fissures
     *  claires, anneau, rideau d'acide. */
    private void acidSplash(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = Math.max(1, s.delay), r = s.radius, warn = Mth.clamp(t / d, 0.0F, 1.0F);
        if (t < d) {
            float blink = 0.65F + 0.35F * Mth.sin(t * (0.5F + warn));
            out.submitCustomGeometry(ps, FxDraw.additive(ALC_IMPACT), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.05F, 0, r * (0.5F + 0.5F * warn), s.seed % 7, FxDraw.col(AlchimereEntity.ACID, (0.3F + 0.55F * warn) * blink)));
            out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.GLOW), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.04F, 0, r * (0.4F + 0.8F * warn), 0, FxDraw.colA(0x000000, 0.45F * warn)));
            return;
        }
        float k = Mth.clamp((t - d) / 12.0F, 0.0F, 1.0F), flash = 1.0F - k;
        out.submitCustomGeometry(ps, FxDraw.additive(ALC_IMPACT), (p, b) ->
                FxDraw.ground(b, p, 0, 0.06F, 0, r * (1.0F + 0.15F * k), s.seed % 7, FxDraw.col(AlchimereEntity.PALE, 0.95F * flash)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                FxDraw.ground(b, p, 0, 0.07F, 0, r * (0.8F + 1.5F * FxDraw.ease(k)), 0, FxDraw.col(AlchimereEntity.ACID, 0.8F * flash)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) ->
                FxDraw.cylinder(b, p, 0, 0, 0, r * (0.6F + 0.7F * k), 1.6F * flash, 28, t * 0.05F, FxDraw.col(AlchimereEntity.ACID, 0.7F * flash)));
    }

    /** Jet d'acide : la travee s'annonce en vert pale, puis le jet file au ras du sol (ruban horizontal + lame verticale qui
     *  defilent), s'epaissit et retombe en gouttes. */
    private void acidJet(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = s.delay, yaw = s.yaw * Mth.DEG_TO_RAD;
        float dx = -Mth.sin(yaw), dz = Mth.cos(yaw), sx = dz, sz = -dx;
        float len = (float) (1.2 + s.radius), warn = Mth.clamp(t / Math.max(1, d), 0.0F, 1.0F);
        if (t < d) {
            out.submitCustomGeometry(ps, FxDraw.additive(ALC_JET), (p, b) -> FxDraw.quad(b, p, new Vector3f(sx * 0.6F, 0.05F, sz * 0.6F),
                    new Vector3f(-sx * 0.6F, 0.05F, -sz * 0.6F), new Vector3f(dx * len - sx * 0.6F, 0.05F, dz * len - sz * 0.6F),
                    new Vector3f(dx * len + sx * 0.6F, 0.05F, dz * len + sz * 0.6F), 0, 0, 1, len / 3.0F, FxDraw.col(AlchimereEntity.ACID, 0.1F + 0.3F * warn)));
            return;
        }
        float head = Math.min(len, (float) (1.2 + (t - d) * DungeonHazardEntity.LINE_STEP * 2.0));
        float fade = Mth.clamp((s.life - t) / 8.0F, 0.0F, 1.0F), w = 0.75F, v0 = -t * 0.12F, v1 = v0 + head / 3.0F;
        out.submitCustomGeometry(ps, FxDraw.additive(ALC_JET), (p, b) -> {
            FxDraw.quad(b, p, new Vector3f(sx * w, 0.55F, sz * w), new Vector3f(-sx * w, 0.55F, -sz * w), new Vector3f(dx * head - sx * w, 0.35F, dz * head - sz * w),
                    new Vector3f(dx * head + sx * w, 0.35F, dz * head + sz * w), 0, v0, 1, v1, FxDraw.col(0xFFFFFF, 0.95F * fade));
            FxDraw.quad(b, p, new Vector3f(0, 0.55F + w, 0), new Vector3f(0, 0.55F - w * 0.6F, 0), new Vector3f(dx * head, 0.35F - w * 0.6F, dz * head),
                    new Vector3f(dx * head, 0.35F + w, dz * head), 0, v0, 1, v1, FxDraw.col(0xFFFFFF, 0.7F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, dx * head, 0.06F, dz * head, 1.6F, 0, FxDraw.col(AlchimereEntity.ACID, 0.6F * fade)));
    }

    /** Flaque d'acide : nappe translucide qui s'etale, ronde lente des reflets, halo vert, et qui s'evapore. */
    private void acidPool(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, grow = FxDraw.ease(Mth.clamp(t / 8.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 20.0F, 0.0F, 1.0F);
        float r = s.radius * grow * (0.85F + 0.15F * fade), rot = s.seed % 6 + t * 0.004F;
        out.submitCustomGeometry(ps, FxDraw.translucent(ALC_POOL), (p, b) -> FxDraw.ground(b, p, 0, 0.03F + (s.seed % 5) * 0.002F, 0, r, rot, FxDraw.colA(0xFFFFFF, fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.05F, 0, r * 1.15F, 0, FxDraw.col(AlchimereEntity.ACID, (0.28F + 0.08F * Mth.sin(t * 0.2F)) * fade)));
    }

    /** Geyser : le sol bouillonne (flaque qui gonfle, anneau qui clignote), puis une colonne d'acide jaillit et retombe. */
    private void acidGeyser(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = Math.max(1, s.delay), r = s.radius, warn = Mth.clamp(t / d, 0.0F, 1.0F);
        if (t < d) {
            float blink = 0.6F + 0.4F * Mth.sin(t * (0.5F + warn * 1.5F));
            out.submitCustomGeometry(ps, FxDraw.translucent(ALC_POOL), (p, b) -> FxDraw.ground(b, p, 0, 0.04F, 0, r * (0.3F + 0.6F * warn), t * 0.05F,
                    FxDraw.colA(0xFFFFFF, 0.5F + 0.4F * warn)));
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.06F, 0, r, 0, FxDraw.col(AlchimereEntity.ACID, (0.4F + 0.5F * warn) * blink)));
            return;
        }
        float k = Mth.clamp((t - d) / 18.0F, 0.0F, 1.0F);
        float h = 5.0F * Mth.sin(Mth.PI * Math.min(1.0F, k * 1.3F)), fade = 1.0F - k;
        if (h > 0.05F) out.submitCustomGeometry(ps, FxDraw.additive(ALC_GEYSER), (p, b) -> crossed(b, p, 0, 0, 0, h, r * 0.75F, t * 0.1F, 0, FxDraw.col(0xFFFFFF, 0.95F)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                FxDraw.ground(b, p, 0, 0.07F, 0, r * (1.0F + 1.2F * k), 0, FxDraw.col(AlchimereEntity.ACID, 0.8F * fade)));
        out.submitCustomGeometry(ps, FxDraw.translucent(ALC_POOL), (p, b) -> FxDraw.ground(b, p, 0, 0.04F, 0, r * 1.1F, 0, FxDraw.colA(0xFFFFFF, 0.9F * fade)));
    }

    /** Bulle de reaction : une bulle irisee gonfle sur le sol, tremble, puis creve (anneau, eclair vert). */
    private void reactionBubble(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay), r = s.radius, warn = Mth.clamp(t / d, 0.0F, 1.0F);
        if (t < d) {
            float rr = r * (0.15F + 0.5F * FxDraw.ease(warn)) * (1 + 0.06F * Mth.sin(t * 1.3F) * warn);
            out.submitCustomGeometry(ps, FxDraw.additive(ALC_BUBBLE), (p, b) -> FxDraw.sphere(b, p, 0, rr * 0.55F, 0, rr, 8, 12, t * 0.05F, FxDraw.col(0xFFFFFF, 0.45F + 0.2F * warn)));
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.05F, 0, r, 0, FxDraw.col(AlchimereEntity.ACID, 0.3F + 0.5F * warn)));
            return;
        }
        float k = Mth.clamp((t - d) / 10.0F, 0.0F, 1.0F), flash = 1.0F - k;
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.billboard(b, p, cam, 0, r * 0.6F, 0, r * (1.8F + k), 0, FxDraw.col(AlchimereEntity.PALE, 0.9F * flash)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.07F, 0, r * (1.0F + 1.4F * k), 0, FxDraw.col(AlchimereEntity.ACID, 0.9F * flash)));
        out.submitCustomGeometry(ps, FxDraw.additive(ALC_IMPACT), (p, b) -> FxDraw.ground(b, p, 0, 0.06F, 0, r * 1.2F, s.seed % 7, FxDraw.col(AlchimereEntity.ACID, 0.7F * flash)));
    }

    /** Vague d'acide : bourrelet d'ecume qui s'elargit au ras du sol (a sauter), rideau vert. */
    private void acidWave(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = Math.max(1, s.delay);
        float k = FxDraw.ease(Mth.clamp(t / d, 0.0F, 1.0F));
        float fade = t <= d ? 1.0F : Mth.clamp(1.0F - (t - d) / 8.0F, 0.0F, 1.0F);
        if (fade <= 0) return;
        float r = Math.max(0.3F, s.radius * k);
        out.submitCustomGeometry(ps, FxDraw.additive(ALC_WAVE), (p, b) -> FxDraw.ground(b, p, 0, 0.06F, 0, r, t * 0.02F, FxDraw.col(0xFFFFFF, 0.95F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) -> {
            FxDraw.cylinder(b, p, 0, 0, 0, r * 0.88F, 0.9F, Math.max(24, (int) (r * 6)), t * 0.05F, FxDraw.col(AlchimereEntity.ACID, 0.85F * fade));
            FxDraw.cylinder(b, p, 0, 0, 0, r * 0.86F, 0.5F, Math.max(24, (int) (r * 6)), -t * 0.07F, FxDraw.col(AlchimereEntity.PALE, 0.4F * fade));
        });
    }

    /** Bain de reactif : surface liquide de sa couleur (rides, reflets), cercle alchimique qui tourne autour, colonne de lumiere
     *  et halo : on le voit de loin. */
    private void reagentBath(State s, PoseStack ps, SubmitNodeCollector out, int color, int pale) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 12.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 12.0F, 0.0F, 1.0F);
        float r = s.radius * open, beat = 0.8F + 0.2F * Mth.sin(t * 0.18F);
        out.submitCustomGeometry(ps, FxDraw.translucent(ALC_BATH), (p, b) -> FxDraw.ground(b, p, 0, 0.04F, 0, r, t * 0.01F, FxDraw.colA(color, 0.95F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(ALC_CIRCLE), (p, b) -> FxDraw.ground(b, p, 0, 0.06F, 0, r * 1.45F, -t * 0.015F, FxDraw.col(pale, 0.85F * beat * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.ground(b, p, 0, 0.05F, 0, r * 1.9F, 0, FxDraw.col(color, 0.45F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) ->
                FxDraw.cylinder(b, p, 0, 0, 0, r * 0.9F, 3.2F, 24, t * 0.02F, FxDraw.col(color, 0.3F * beat * fade)));
    }

    /** Enveloppe de pH : coque de treillis de sa couleur autour de la cuve, qui tourne lentement, anneau au sol. */
    private void phDome(State s, PoseStack ps, SubmitNodeCollector out, int color, int pale) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 14.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
        float r = s.radius * open, beat = 0.75F + 0.25F * Mth.sin(t * 0.22F);
        out.submitCustomGeometry(ps, FxDraw.additive(ALC_DOME), (p, b) -> FxDraw.sphere(b, p, 0, 1.6F, 0, r * 1.15F, 10, 16, t * 0.01F, FxDraw.col(color, 0.4F * beat * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(ALC_CIRCLE), (p, b) -> FxDraw.ground(b, p, 0, 0.07F, 0, r * 1.25F, t * 0.012F, FxDraw.col(pale, 0.8F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.ground(b, p, 0, 0.05F, 0, r * 2.0F, 0, FxDraw.col(color, 0.4F * fade)));
    }

    /** Enduit : cercle de symboles de la couleur du reactif qui tourne aux pieds, voile montant. */
    private void coatMark(State s, PoseStack ps, SubmitNodeCollector out, int color, int pale) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 6.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 20.0F, 0.0F, 1.0F);
        float r = s.radius * open;
        out.submitCustomGeometry(ps, FxDraw.additive(ALC_COAT), (p, b) -> FxDraw.ground(b, p, 0, 0.08F, 0, r, t * 0.08F, FxDraw.col(pale, 0.9F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) ->
                FxDraw.cylinder(b, p, 0, 0, 0, r * 0.7F, 1.9F, 16, t * 0.06F, FxDraw.col(color, 0.45F * fade)));
    }

    /** Neutralisation : nuage de vapeur blanche qui s'eleve, anneau qui s'elargit. */
    private void neutralBurst(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, k = Mth.clamp(t / (float) Math.max(1, s.life), 0.0F, 1.0F), fade = 1.0F - k;
        float r = s.radius * FxDraw.ease(Math.min(1.0F, k * 1.6F));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.08F, 0, r, 0, FxDraw.col(AlchimereEntity.STEAM, 0.9F * fade)));
        out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.SMOKE), (p, b) -> {
            for (int i = 0; i < 6; i++) {
                float a = i * Mth.TWO_PI / 6 + s.seed;
                FxDraw.billboard(b, p, cam, Mth.cos(a) * r * 0.5F, 1.0F + k * 2.5F, Mth.sin(a) * r * 0.5F, 1.4F + k * 2.0F, a, FxDraw.colA(0xEEF4EE, 0.6F * fade));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) ->
                FxDraw.cylinder(b, p, 0, 0, 0, r * 0.9F, 2.4F * fade, 28, t * 0.05F, FxDraw.col(AlchimereEntity.STEAM, 0.5F * fade)));
    }

    /** Reaction violente : eclair orange, onde rouge, fumee. */
    private void violentBlast(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, k = Mth.clamp(t / (float) Math.max(1, s.life), 0.0F, 1.0F), fade = 1.0F - k;
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.BURST), (p, b) ->
                FxDraw.billboard(b, p, cam, 0, 1.0F, 0, s.radius * (1.0F + 1.5F * k), t * 0.1F, FxDraw.col(AlchimereEntity.RED, 0.95F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                FxDraw.ground(b, p, 0, 0.08F, 0, s.radius * (0.6F + 1.6F * k), 0, FxDraw.col(0xFFB040, 0.9F * fade)));
    }

    // ------------------------------------------------------------------------------------------ Thalassar

    /** Morsure : l'eau s'assombrit et frissonne devant lui (ombre de la gueule), puis la gerbe eclate : couronne d'ecume, anneau,
     *  rideau d'eau. */
    private void biteSplash(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = Math.max(1, s.delay), r = s.radius, warn = Mth.clamp(t / d, 0.0F, 1.0F);
        if (t < d) {
            float blink = 0.65F + 0.35F * Mth.sin(t * (0.5F + warn));
            out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.GLOW), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.04F, 0, r * (0.5F + 0.7F * warn), 0, FxDraw.colA(0x000810, 0.55F * warn)));
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.05F, 0, r, 0, FxDraw.col(ThalassarEntity.CYAN, (0.3F + 0.5F * warn) * blink)));
            return;
        }
        float k = Mth.clamp((t - d) / 14.0F, 0.0F, 1.0F), flash = 1.0F - k;
        out.submitCustomGeometry(ps, FxDraw.additive(THA_IMPACT), (p, b) ->
                FxDraw.ground(b, p, 0, 0.06F, 0, r * (1.0F + 0.3F * k), s.seed % 7, FxDraw.col(0xFFFFFF, 0.95F * flash)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                FxDraw.ground(b, p, 0, 0.07F, 0, r * (0.8F + 1.6F * FxDraw.ease(k)), 0, FxDraw.col(ThalassarEntity.FOAM, 0.8F * flash)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) ->
                FxDraw.cylinder(b, p, 0, 0, 0, r * (0.5F + 0.8F * k), 2.0F * flash, 28, t * 0.05F, FxDraw.col(ThalassarEntity.CYAN, 0.75F * flash)));
    }

    /** Trombe d'eau : la travee frissonne en cyan pale, puis un mur d'eau file au ras du sol (ruban + lame verticale qui
     *  defilent), ecume au front de la trombe. */
    private void waterSpout(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = s.delay, yaw = s.yaw * Mth.DEG_TO_RAD;
        float dx = -Mth.sin(yaw), dz = Mth.cos(yaw), sx = dz, sz = -dx;
        float len = (float) (1.2 + s.radius), warn = Mth.clamp(t / Math.max(1, d), 0.0F, 1.0F);
        if (t < d) {
            out.submitCustomGeometry(ps, FxDraw.additive(THA_SPOUT), (p, b) -> FxDraw.quad(b, p, new Vector3f(sx * 0.8F, 0.05F, sz * 0.8F),
                    new Vector3f(-sx * 0.8F, 0.05F, -sz * 0.8F), new Vector3f(dx * len - sx * 0.8F, 0.05F, dz * len - sz * 0.8F),
                    new Vector3f(dx * len + sx * 0.8F, 0.05F, dz * len + sz * 0.8F), 0, -t * 0.05F, 1, len / 3.0F - t * 0.05F,
                    FxDraw.col(ThalassarEntity.CYAN, 0.1F + 0.3F * warn)));
            return;
        }
        float head = Math.min(len, (float) (1.2 + (t - d) * DungeonHazardEntity.LINE_STEP));
        float tail = Math.max(0.0F, head - 7.0F);
        float fade = Mth.clamp((s.life - t) / 8.0F, 0.0F, 1.0F), w = 0.9F, v0 = -t * 0.15F, v1 = v0 + (head - tail) / 3.0F;
        float hx = dx * head, hz = dz * head, tx = dx * tail, tz = dz * tail;
        out.submitCustomGeometry(ps, FxDraw.additive(THA_SPOUT), (p, b) -> {
            FxDraw.quad(b, p, new Vector3f(tx + sx * w, 0.1F, tz + sz * w), new Vector3f(tx - sx * w, 0.1F, tz - sz * w), new Vector3f(hx - sx * w, 0.1F, hz - sz * w),
                    new Vector3f(hx + sx * w, 0.1F, hz + sz * w), 0, v0, 1, v1, FxDraw.col(0xFFFFFF, 0.8F * fade));
            FxDraw.quad(b, p, new Vector3f(tx, 0.0F, tz), new Vector3f(tx, 0.6F, tz), new Vector3f(hx, 2.4F, hz),
                    new Vector3f(hx, 0.0F, hz), 0, v0, 1, v1, FxDraw.col(0xFFFFFF, 0.85F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) ->
                FxDraw.cylinder(b, p, hx, 0, hz, 0.9F, 2.6F, 16, t * 0.1F, FxDraw.col(ThalassarEntity.FOAM, 0.7F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, hx, 0.06F, hz, 1.8F, 0, FxDraw.col(ThalassarEntity.CYAN, 0.6F * fade)));
    }

    /** Tourbillon : spirale d'eau sombre qui tourne de plus en plus vite, liseré d'ecume, voile d'eau qui monte en tournant. */
    private void whirlpool(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = Math.max(1, s.delay), open = FxDraw.ease(Mth.clamp(t / d, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 16.0F, 0.0F, 1.0F);
        float r = s.radius * (0.3F + 0.7F * open), spin = -t * (0.08F + 0.06F * open);
        out.submitCustomGeometry(ps, FxDraw.translucent(THA_SWIRL), (p, b) -> FxDraw.ground(b, p, 0, 0.04F, 0, r, spin, FxDraw.colA(0xFFFFFF, 0.95F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.06F, 0, r, 0, FxDraw.col(ThalassarEntity.FOAM, 0.6F * open * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) -> {
            FxDraw.cylinder(b, p, 0, 0, 0, r * 0.85F, 0.9F * open, 24, spin * 2, FxDraw.col(ThalassarEntity.CYAN, 0.5F * fade));
            FxDraw.cylinder(b, p, 0, 0, 0, r * 0.5F, 1.4F * open, 18, spin * 3, FxDraw.col(ThalassarEntity.FOAM, 0.35F * fade));
        });
    }

    /** Queue : le sol bouillonne (cercle d'eau qui s'assombrit, anneaux), puis la nageoire caudale jaillit, se dresse, retombe
     *  dans une gerbe. */
    private void tailBurst(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = Math.max(1, s.delay), r = s.radius, warn = Mth.clamp(t / d, 0.0F, 1.0F);
        if (t < d) {
            float blink = 0.6F + 0.4F * Mth.sin(t * (0.5F + warn * 1.5F));
            out.submitCustomGeometry(ps, FxDraw.translucent(THA_SWIRL), (p, b) -> FxDraw.ground(b, p, 0, 0.04F, 0, r * (0.3F + 0.6F * warn), t * 0.08F,
                    FxDraw.colA(0xFFFFFF, 0.5F + 0.4F * warn)));
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
                FxDraw.ground(b, p, 0, 0.06F, 0, r, 0, FxDraw.col(ThalassarEntity.CYAN, (0.4F + 0.5F * warn) * blink));
                FxDraw.ground(b, p, 0, 0.065F, 0, r * (0.3F + 0.7F * ((t * 0.08F) % 1.0F)), 0, FxDraw.col(ThalassarEntity.FOAM, 0.5F * warn));
            });
            return;
        }
        float k = Mth.clamp((t - d) / 22.0F, 0.0F, 1.0F);
        float h = 4.2F * Mth.sin(Mth.PI * Math.min(1.0F, k * 1.25F)), fade = 1.0F - k, rot = (s.seed % 9) * 0.7F;
        if (h > 0.05F) out.submitCustomGeometry(ps, FxDraw.translucent(THA_TAIL), (p, b) -> crossed(b, p, 0, 0, -0.3F, h, h * 0.42F, rot, 0.15F * k, 0xFFFFFFFF));
        out.submitCustomGeometry(ps, FxDraw.additive(THA_IMPACT), (p, b) -> FxDraw.ground(b, p, 0, 0.06F, 0, r * (1.0F + 0.4F * k), s.seed % 7, FxDraw.col(0xFFFFFF, 0.9F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) ->
                FxDraw.cylinder(b, p, 0, 0, 0, r * (0.6F + 0.8F * k), 1.6F * fade, 24, t * 0.06F, FxDraw.col(ThalassarEntity.CYAN, 0.6F * fade)));
    }

    /** Pluie de corail : une ombre grossit au sol, le bloc de corail tombe de la voute en tournant, se fracasse (gerbe rose). */
    private void coralFall(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay), r = s.radius, warn = Mth.clamp(t / d, 0.0F, 1.0F);
        if (t < d) {
            out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.GLOW), (p, b) -> FxDraw.ground(b, p, 0, 0.04F, 0, r * (0.4F + 0.7F * warn), 0, FxDraw.colA(0x000000, 0.6F * warn)));
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.05F, 0, r, 0, FxDraw.col(ThalassarEntity.CORAL, 0.25F + 0.55F * warn)));
            float fall = Mth.clamp((t - (d - 14)) / 14.0F, 0.0F, 1.0F);
            if (fall > 0) {
                float y = 11.0F * (1 - fall * fall) + 0.5F, size = 0.9F, roll = t * 0.3F + s.seed;
                out.submitCustomGeometry(ps, FxDraw.translucent(THA_CORAL), (p, b) -> FxDraw.billboard(b, p, cam, 0, y, 0, size, roll, 0xFFFFFFFF));
            }
            return;
        }
        float k = Mth.clamp((t - d) / 12.0F, 0.0F, 1.0F), flash = 1.0F - k;
        out.submitCustomGeometry(ps, FxDraw.additive(THA_IMPACT), (p, b) -> FxDraw.ground(b, p, 0, 0.06F, 0, r * (1.0F + 0.3F * k), s.seed % 7,
                FxDraw.col(ThalassarEntity.CORAL, 0.9F * flash)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.07F, 0, r * (0.8F + 1.2F * k), 0, FxDraw.col(0xFFD0C0, 0.8F * flash)));
    }

    /** Raz-de-maree : crete d'ecume qui s'elargit au ras du sol (a sauter), mur d'eau cyan. */
    private void tidalWave(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = Math.max(1, s.delay);
        float k = FxDraw.ease(Mth.clamp(t / d, 0.0F, 1.0F));
        float fade = t <= d ? 1.0F : Mth.clamp(1.0F - (t - d) / 8.0F, 0.0F, 1.0F);
        if (fade <= 0) return;
        float r = Math.max(0.3F, s.radius * k);
        out.submitCustomGeometry(ps, FxDraw.additive(THA_WAVE), (p, b) -> FxDraw.ground(b, p, 0, 0.06F, 0, r, t * 0.02F, FxDraw.col(0xFFFFFF, 0.95F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) -> {
            FxDraw.cylinder(b, p, 0, 0, 0, r * 0.9F, 1.3F, Math.max(24, (int) (r * 6)), t * 0.05F, FxDraw.col(ThalassarEntity.CYAN, 0.85F * fade));
            FxDraw.cylinder(b, p, 0, 0, 0, r * 0.87F, 0.7F, Math.max(24, (int) (r * 6)), -t * 0.07F, FxDraw.col(ThalassarEntity.FOAM, 0.5F * fade));
        });
    }

    /** Gouffre des abysses : eau noire qui tourne lentement, spirale de lueurs qui plonge vers le centre, anneau d'ecume, voile
     *  d'eau cyan autour de lui. */
    private void abyssVortex(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 20.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 14.0F, 0.0F, 1.0F);
        float r = s.radius * open, beat = 0.8F + 0.2F * Mth.sin(t * 0.15F);
        out.submitCustomGeometry(ps, FxDraw.translucent(THA_SWIRL), (p, b) -> FxDraw.ground(b, p, 0, 0.04F, 0, r * 1.25F, -t * 0.03F, FxDraw.colA(0xFFFFFF, 0.8F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(THA_ABYSS), (p, b) -> FxDraw.ground(b, p, 0, 0.06F, 0, r * 1.3F, -t * 0.02F, FxDraw.col(0xFFFFFF, 0.6F * beat * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.ground(b, p, 0, 0.05F, 0, r * 2.0F, 0, FxDraw.col(ThalassarEntity.CYAN, 0.3F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) ->
                FxDraw.cylinder(b, p, 0, 0, 0, r * 1.1F, 1.2F, 28, -t * 0.03F, FxDraw.col(ThalassarEntity.CYAN, 0.35F * beat * fade)));
    }

    /** Une bulle d'abysse eclate : eclair cyan, anneau d'ecume, gerbe. */
    private void bubbleBurst(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, k = Mth.clamp(t / (float) Math.max(1, s.life), 0.0F, 1.0F), fade = 1.0F - k, r = s.radius;
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.billboard(b, p, cam, 0, 1.0F, 0, r * (0.8F + 1.2F * k), 0, FxDraw.col(ThalassarEntity.CYAN, 0.9F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.07F, 0, r * (0.6F + 1.4F * FxDraw.ease(k)), 0, FxDraw.col(ThalassarEntity.FOAM, 0.9F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(THA_IMPACT), (p, b) -> FxDraw.ground(b, p, 0, 0.06F, 0, r * (0.9F + 0.3F * k), s.seed % 7, FxDraw.col(0xFFFFFF, 0.8F * fade)));
    }

    /** La bulle renvoyee lui eclate dessus : eclair d'or, onde, colonne d'eau. */
    private void returnBlast(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, k = Mth.clamp(t / (float) Math.max(1, s.life), 0.0F, 1.0F), fade = 1.0F - k, r = s.radius;
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.BURST), (p, b) -> FxDraw.billboard(b, p, cam, 0, 3.0F, 0, r * (0.6F + 0.9F * k), t * 0.1F,
                FxDraw.col(ThalassarEntity.GOLD, 0.9F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.08F, 0, r * (0.5F + 1.3F * k), 0, FxDraw.col(ThalassarEntity.FOAM, 0.9F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) ->
                FxDraw.cylinder(b, p, 0, 0, 0, r * (0.4F + 0.5F * k), 3.5F * fade, 24, t * 0.08F, FxDraw.col(ThalassarEntity.CYAN, 0.6F * fade)));
    }

    // ------------------------------------------------------------------------------------------ Palimpseste

    @FunctionalInterface
    private interface PaperDraw {
        void draw(PoseStack.Pose p, com.mojang.blaze3d.vertex.VertexConsumer b, boolean add);
    }

    /** Pages volantes : passe translucide (le parchemin et l'encre) puis passe additive legere (le parchemin reste clair la nuit). */
    private static void paper(PoseStack ps, SubmitNodeCollector out, PaperDraw d) {
        out.submitCustomGeometry(ps, FxDraw.translucent(PAL_PAGE), (p, b) -> d.draw(p, b, false));
        out.submitCustomGeometry(ps, FxDraw.additive(PAL_PAGE), (p, b) -> d.draw(p, b, true));
    }

    private static int pc(boolean add, float alpha) {
        return add ? FxDraw.col(0xFFF4E0, 0.45F * Mth.clamp(alpha, 0.0F, 1.0F)) : FxDraw.colA(0xFFFFFF, Mth.clamp(alpha, 0.0F, 1.0F));
    }

    private static int sigil(State s) {
        return Math.floorMod(Math.round(s.yaw / 90.0F), 4);
    }

    /** Claque : l'ombre du livre s'etend devant lui et clignote, puis l'onde arcane eclate, pages projetees en couronne. */
    private void bookSlam(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = s.delay, r = s.radius, warn = Mth.clamp(t / Math.max(1, d), 0.0F, 1.0F);
        if (t < d) {
            float blink = 0.65F + 0.35F * Mth.sin(t * (0.5F + warn));
            out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.GLOW), (p, b) -> FxDraw.ground(b, p, 0, 0.04F, 0, r * (0.5F + 0.7F * warn), 0, FxDraw.colA(0x04040C, 0.6F * warn)));
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.05F, 0, r, 0,
                    FxDraw.col(PalimpsesteEntity.ARCANE, (0.3F + 0.5F * warn) * blink)));
            return;
        }
        float k = Mth.clamp((t - d) / 16.0F, 0.0F, 1.0F), flash = 1.0F - k;
        if (flash <= 0) return;
        out.submitCustomGeometry(ps, FxDraw.additive(PAL_SLAM), (p, b) -> FxDraw.ground(b, p, 0, 0.06F, 0, r * (0.9F + 0.5F * k), s.seed % 7, FxDraw.col(0xFFFFFF, 0.95F * flash)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.07F, 0, r * (0.8F + 1.6F * FxDraw.ease(k)), 0,
                FxDraw.col(PalimpsesteEntity.PALE, 0.85F * flash)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) ->
                FxDraw.cylinder(b, p, 0, 0, 0, r * (0.5F + 0.9F * k), 1.8F * flash, 28, t * 0.05F, FxDraw.col(PalimpsesteEntity.ARCANE, 0.7F * flash)));
        paper(ps, out, (p, b, add) -> {
            for (int i = 0; i < 8; i++) {
                float a = i * Mth.TWO_PI / 8 + s.seed, rr = r * (0.4F + 1.3F * k);
                FxDraw.billboard(b, p, cam, Mth.cos(a) * rr, 0.4F + 1.6F * Mth.sin(Mth.PI * k), Mth.sin(a) * rr, 0.28F, a + t * 0.4F,
                        pc(add, Math.min(1.0F, flash * 1.5F)));
            }
        });
    }

    /** Pages tranchantes : la travee luit faiblement, puis trois pages filent au ras du sol en tournoyant, traine arcane. */
    private void pageBlades(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = s.delay, yaw = s.yaw * Mth.DEG_TO_RAD;
        float dx = -Mth.sin(yaw), dz = Mth.cos(yaw), sx = dz, sz = -dx;
        float len = (float) (1.2 + s.radius), warn = Mth.clamp(t / Math.max(1, d), 0.0F, 1.0F);
        if (t < d) {
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.quad(b, p, new Vector3f(sx * 0.5F, 0.05F, sz * 0.5F),
                    new Vector3f(-sx * 0.5F, 0.05F, -sz * 0.5F), new Vector3f(dx * len - sx * 0.5F, 0.05F, dz * len - sz * 0.5F),
                    new Vector3f(dx * len + sx * 0.5F, 0.05F, dz * len + sz * 0.5F), 0.3F, 0, 0.7F, 1, FxDraw.col(PalimpsesteEntity.ARCANE, 0.1F + 0.35F * warn)));
            return;
        }
        float head = Math.min(len, (float) (1.2 + (t - d) * DungeonHazardEntity.LINE_STEP));
        float fade = Mth.clamp((s.life - t) / 6.0F, 0.0F, 1.0F);
        if (head >= len && t - d > s.radius / DungeonHazardEntity.LINE_STEP + 3) fade = Math.min(fade, 0.0F);
        if (fade <= 0) return;
        float tail = Math.max(0.0F, head - 4.0F), w = 0.45F, f = fade;
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.quad(b, p, new Vector3f(dx * tail + sx * w, 0.6F, dz * tail + sz * w),
                new Vector3f(dx * tail - sx * w, 0.6F, dz * tail - sz * w), new Vector3f(dx * head - sx * w, 0.7F, dz * head - sz * w),
                new Vector3f(dx * head + sx * w, 0.7F, dz * head + sz * w), 0.2F, 0, 0.8F, 1, FxDraw.col(PalimpsesteEntity.ARCANE, 0.55F * f)));
        paper(ps, out, (p, b, add) -> {
            for (int i = 0; i < 3; i++) {
                float hd = head - i * 0.7F;
                if (hd < 0.5F) continue;
                float side = (i - 1) * 0.35F, roll = t * 0.9F + i * 2.1F + s.seed;
                FxDraw.billboard(b, p, cam, dx * hd + sx * side, 0.7F + 0.15F * Mth.sin(t * 0.6F + i), dz * hd + sz * side, 0.34F, roll, pc(add, f));
            }
        });
    }

    /** Flaque d'encre : encre bleu-noir brillante qui s'etale, paillettes arcane qui luisent dessus. */
    private void inkPool(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = Math.max(1, s.delay), open = FxDraw.ease(Mth.clamp(t / d, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 16.0F, 0.0F, 1.0F);
        float r = s.radius * (0.25F + 0.75F * open), beat = 0.75F + 0.25F * Mth.sin(t * 0.15F + s.seed);
        out.submitCustomGeometry(ps, FxDraw.translucent(PAL_INK), (p, b) -> FxDraw.ground(b, p, 0, 0.04F, 0, r, s.seed % 6, FxDraw.colA(0xFFFFFF, 0.95F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.05F, 0, r * 0.95F, 0,
                FxDraw.col(PalimpsesteEntity.ARCANE, 0.35F * beat * open * fade)));
    }

    /** Cercle de runes : il s'inscrit en tournant et s'illumine de plus en plus, puis explose (eclair, colonne). */
    private void runeCircle(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay), r = s.radius, warn = Mth.clamp(t / d, 0.0F, 1.0F);
        if (t < d) {
            float draw = FxDraw.ease(Math.min(1.0F, t / 8.0F)), blink = 0.7F + 0.3F * Mth.sin(t * (0.6F + warn * 1.2F));
            out.submitCustomGeometry(ps, FxDraw.additive(PAL_RUNE), (p, b) -> FxDraw.ground(b, p, 0, 0.05F, 0, r * draw, t * 0.06F,
                    FxDraw.col(PalimpsesteEntity.ARCANE, (0.35F + 0.6F * warn) * blink)));
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) ->
                    FxDraw.cylinder(b, p, 0, 0, 0, r * 0.9F, 0.5F + 0.8F * warn, 20, t * 0.05F, FxDraw.col(PalimpsesteEntity.ARCANE, 0.25F * warn)));
            return;
        }
        float k = Mth.clamp((t - d) / 14.0F, 0.0F, 1.0F), flash = 1.0F - k;
        if (flash <= 0) return;
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.BURST), (p, b) -> FxDraw.billboard(b, p, cam, 0, 0.8F, 0, r * (0.7F + k), t * 0.1F,
                FxDraw.col(PalimpsesteEntity.PALE, 0.9F * flash)));
        out.submitCustomGeometry(ps, FxDraw.additive(PAL_RUNE), (p, b) -> FxDraw.ground(b, p, 0, 0.06F, 0, r * (1.0F + 0.5F * k), t * 0.06F,
                FxDraw.col(PalimpsesteEntity.PALE, 0.9F * flash)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) ->
                FxDraw.cylinder(b, p, 0, 0, 0, r * (0.5F + 0.4F * k), 3.0F * flash, 20, t * 0.08F, FxDraw.col(PalimpsesteEntity.ARCANE, 0.7F * flash)));
    }

    /** Chute des rayonnages : une ombre grossit, le livre tombe de la voute en tournant, s'ecrase (poussiere, pages). */
    private void fallingBook(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay), r = s.radius, warn = Mth.clamp(t / d, 0.0F, 1.0F);
        if (t < d) {
            out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.GLOW), (p, b) -> FxDraw.ground(b, p, 0, 0.04F, 0, r * (0.4F + 0.7F * warn), 0, FxDraw.colA(0x000000, 0.6F * warn)));
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.05F, 0, r, 0,
                    FxDraw.col(PalimpsesteEntity.GOLD, 0.25F + 0.5F * warn)));
            float fall = Mth.clamp((t - (d - 14)) / 14.0F, 0.0F, 1.0F);
            if (fall > 0) {
                float y = 11.0F * (1 - fall * fall) + 0.5F, roll = t * 0.25F + s.seed;
                out.submitCustomGeometry(ps, FxDraw.translucent(PAL_BOOK), (p, b) -> FxDraw.billboard(b, p, cam, 0, y, 0, 0.85F, roll, 0xFFFFFFFF));
            }
            return;
        }
        float k = Mth.clamp((t - d) / 12.0F, 0.0F, 1.0F), flash = 1.0F - k;
        if (flash <= 0) return;
        out.submitCustomGeometry(ps, FxDraw.additive(PAL_SLAM), (p, b) -> FxDraw.ground(b, p, 0, 0.06F, 0, r * (0.8F + 0.4F * k), s.seed % 7,
                FxDraw.col(PalimpsesteEntity.GOLD, 0.8F * flash)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.07F, 0, r * (0.8F + 1.2F * k), 0, FxDraw.col(0xFFE8C0, 0.8F * flash)));
        out.submitCustomGeometry(ps, FxDraw.translucent(PAL_BOOK), (p, b) -> FxDraw.billboard(b, p, cam, 0, 0.45F - 0.3F * k, 0, 0.85F, s.seed, FxDraw.colA(0xFFFFFF, flash)));
    }

    /** Tempete de pages : front d'onde arcane au ras du sol (a sauter), pages qui tourbillonnent sur la crete. */
    private void pageStorm(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay);
        float k = FxDraw.ease(Mth.clamp(t / d, 0.0F, 1.0F));
        float fade = t <= d ? 1.0F : Mth.clamp(1.0F - (t - d) / 8.0F, 0.0F, 1.0F);
        if (fade <= 0) return;
        float r = Math.max(0.3F, s.radius * k);
        out.submitCustomGeometry(ps, FxDraw.additive(PAL_STORM), (p, b) -> FxDraw.ground(b, p, 0, 0.06F, 0, r, t * 0.03F, FxDraw.col(0xFFFFFF, 0.95F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) -> {
            FxDraw.cylinder(b, p, 0, 0, 0, r * 0.9F, 1.2F, Math.max(24, (int) (r * 6)), t * 0.05F, FxDraw.col(PalimpsesteEntity.ARCANE, 0.8F * fade));
            FxDraw.cylinder(b, p, 0, 0, 0, r * 0.88F, 0.6F, Math.max(24, (int) (r * 6)), -t * 0.07F, FxDraw.col(PalimpsesteEntity.PALE, 0.45F * fade));
        });
        int n = Math.max(12, (int) (r * 3.0F));
        paper(ps, out, (p, b, add) -> {
            for (int i = 0; i < n; i++) {
                float a = i * Mth.TWO_PI / n + t * 0.04F + s.seed;
                FxDraw.billboard(b, p, cam, Mth.cos(a) * r * 0.9F, 0.5F + 0.6F * Mth.sin(t * 0.3F + i * 1.7F), Mth.sin(a) * r * 0.9F, 0.24F, a * 3 + t * 0.5F,
                        pc(add, fade));
            }
        });
    }

    /** Sceau au sol : il s'inscrit en tournant, son symbole bien lisible ; l'anneau du compte se resserre sur lui et clignote
     *  a la fin ; un voile de sa couleur monte du sol. */
    private void floorSigil(State s, PoseStack ps, SubmitNodeCollector out) {
        int sym = sigil(s), color = PalimpsesteEntity.SIGIL_COLORS[sym];
        float t = s.age, len = Math.max(1, s.delay), open = FxDraw.ease(Mth.clamp(t / 10.0F, 0.0F, 1.0F));
        float fade = Mth.clamp((s.life - t) / 8.0F, 0.0F, 1.0F), left = Mth.clamp(1.0F - t / len, 0.0F, 1.0F);
        float r = s.radius * open, spin = (1.0F - open) * 3.0F;
        float blink = left < 0.3F ? 0.6F + 0.4F * Mth.sin(t * 1.3F) : 1.0F;
        out.submitCustomGeometry(ps, FxDraw.additive(PAL_SIGILS[sym]), (p, b) -> FxDraw.ground(b, p, 0, 0.06F, 0, r, spin, FxDraw.col(color, 0.95F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.ground(b, p, 0, 0.05F, 0, r * 1.6F, 0, FxDraw.col(color, 0.35F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.07F, 0, r * (1.02F + 0.7F * left), 0,
                FxDraw.col(color, 0.8F * blink * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) ->
                FxDraw.cylinder(b, p, 0, 0, 0, r * 0.95F, 1.2F + 0.8F * (1 - left), 24, t * 0.03F, FxDraw.col(color, 0.3F * fade)));
    }

    /** Enonce : le sceau a trouver s'allume au-dessus de lui, grand, face a la camera ; un anneau du compte se resserre. */
    private void riddleSigil(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        int sym = sigil(s), color = PalimpsesteEntity.SIGIL_COLORS[sym];
        float t = s.age, len = Math.max(1, s.delay), open = FxDraw.ease(Mth.clamp(t / 12.0F, 0.0F, 1.0F));
        float fade = Mth.clamp((s.life - t) / 8.0F, 0.0F, 1.0F), left = Mth.clamp(1.0F - t / len, 0.0F, 1.0F);
        float y = 6.4F + 0.12F * Mth.sin(t * 0.12F), size = s.radius * open, beat = 0.85F + 0.15F * Mth.sin(t * 0.25F);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.billboard(b, p, cam, 0, y, 0, size * 1.9F, 0, FxDraw.col(color, 0.55F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(PAL_SIGILS[sym]), (p, b) -> FxDraw.billboard(b, p, cam, 0, y, 0, size, 0, FxDraw.col(color, beat * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.billboard(b, p, cam, 0, y, 0, size * (1.05F + 0.6F * left), 0,
                FxDraw.col(PalimpsesteEntity.PALE, (left < 0.3F ? 0.6F + 0.4F * Mth.sin(t * 1.3F) : 0.8F) * fade)));
    }

    /** Lecture juste : colonne de lumiere de la couleur du sceau, eclair d'or, pages arrachees qui s'envolent. */
    private void rightReading(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        int color = PalimpsesteEntity.SIGIL_COLORS[sigil(s)];
        float t = s.age, k = Mth.clamp(t / (float) Math.max(1, s.life), 0.0F, 1.0F), fade = 1.0F - k, r = s.radius;
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.BEAM), (p, b) -> FxDraw.cylinder(b, p, 0, 0, 0, r * (0.5F + 0.3F * k), 7.0F * fade + 1, 24, t * 0.05F,
                FxDraw.col(color, 0.8F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.BURST), (p, b) -> FxDraw.billboard(b, p, cam, 0, 1.2F, 0, r * (0.7F + 1.0F * k), t * 0.1F,
                FxDraw.col(PalimpsesteEntity.GOLD, 0.9F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.08F, 0, r * (0.6F + 1.4F * k), 0, FxDraw.col(PalimpsesteEntity.PALE, 0.9F * fade)));
        paper(ps, out, (p, b, add) -> {
            for (int i = 0; i < 6; i++) {
                float a = i * Mth.TWO_PI / 6 + s.seed;
                FxDraw.billboard(b, p, cam, Mth.cos(a) * r * 0.4F * (1 + k), 0.6F + k * 5.0F + i * 0.3F, Mth.sin(a) * r * 0.4F * (1 + k), 0.3F, a + t * 0.3F,
                        pc(add, Math.min(1.0F, fade * 1.6F)));
            }
        });
    }

    /** Sceau faux : l'encre jaillit du sceau (flaque qui gicle, panache noir), eclair arcane. */
    private void inkEruption(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay), r = s.radius;
        if (t < d) {
            out.submitCustomGeometry(ps, FxDraw.translucent(PAL_INK), (p, b) -> FxDraw.ground(b, p, 0, 0.05F, 0, r * 0.6F * t / d, s.seed, FxDraw.colA(0xFFFFFF, 0.9F)));
            return;
        }
        float k = Mth.clamp((t - d) / (float) Math.max(1, s.life - d), 0.0F, 1.0F), fade = 1.0F - k;
        out.submitCustomGeometry(ps, FxDraw.translucent(PAL_INK), (p, b) -> FxDraw.ground(b, p, 0, 0.05F, 0, r * (0.8F + 0.5F * k), s.seed, FxDraw.colA(0xFFFFFF, 0.95F * fade)));
        out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.SMOKE), (p, b) -> {
            for (int i = 0; i < 7; i++) {
                float a = i * Mth.TWO_PI / 7 + s.seed;
                FxDraw.billboard(b, p, cam, Mth.cos(a) * r * 0.35F, 0.6F + k * 3.0F + (i % 3) * 0.5F, Mth.sin(a) * r * 0.35F, 0.8F + k * 1.4F, a,
                        FxDraw.colA(0x0A0C22, 0.85F * fade));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.08F, 0, r * (0.6F + 1.2F * k), 0, FxDraw.col(PalimpsesteEntity.ARCANE, 0.8F * fade)));
    }

    /** Grimoire ouvert sous lui : grand cercle de runes double qui tourne en sens contraires, lueur arcane. */
    private void grimoireCircle(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 24.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 14.0F, 0.0F, 1.0F);
        float r = s.radius * open, beat = 0.8F + 0.2F * Mth.sin(t * 0.12F);
        out.submitCustomGeometry(ps, FxDraw.additive(PAL_RUNE), (p, b) -> FxDraw.ground(b, p, 0, 0.05F, 0, r * 1.3F, t * 0.012F, FxDraw.col(PalimpsesteEntity.ARCANE, 0.85F * beat * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RUNES), (p, b) -> FxDraw.ground(b, p, 0, 0.06F, 0, r * 0.8F, -t * 0.02F, FxDraw.col(PalimpsesteEntity.PALE, 0.6F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.ground(b, p, 0, 0.04F, 0, r * 2.0F, 0, FxDraw.col(PalimpsesteEntity.ARCANE, 0.35F * fade)));
    }

    // ------------------------------------------------------------------------------------------ Invictus

    /** Quad debout, tourne vers la camera autour de l'axe vertical : bas (v = 1) en y0, haut en y0 + h. */
    private static void upright(com.mojang.blaze3d.vertex.VertexConsumer b, PoseStack.Pose p, Quaternionf cam, float x, float y0, float z, float h, float w,
                                float lean, int col) {
        Vector3f r = cam.transform(new Vector3f(1, 0, 0));
        float l = Mth.sqrt(r.x * r.x + r.z * r.z);
        float rx = l < 1.0E-3F ? w : r.x / l * w, rz = l < 1.0E-3F ? 0 : r.z / l * w;
        FxDraw.quad(b, p, new Vector3f(x - rx, y0, z - rz), new Vector3f(x + rx, y0, z + rz), new Vector3f(x + rx + lean * rx / w, y0 + h, z + rz + lean * rz / w),
                new Vector3f(x - rx + lean * rx / w, y0 + h, z - rz + lean * rz / w), 0, 0, 1, 1, col);
    }

    /** Lion spectral de profil, dans le plan vertical de sa course (vu de l'autre cote, l'image se retourne d'elle-meme). */
    private static void lionSide(com.mojang.blaze3d.vertex.VertexConsumer b, PoseStack.Pose p, float x, float y, float z, float dx, float dz, float len, int col) {
        float h = len * 0.75F, hx = dx * len * 0.5F, hz = dz * len * 0.5F;
        FxDraw.quad(b, p, new Vector3f(x - hx, y, z - hz), new Vector3f(x + hx, y, z + hz), new Vector3f(x + hx, y + h, z + hz), new Vector3f(x - hx, y + h, z - hz),
                0, 0, 1, 1, col);
    }

    /** Taille : l'ombre de l'arc s'etend devant lui et l'or clignote, puis le croissant de la lame balaie le sable. */
    private void gladiusSlash(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = Math.max(1, s.delay), r = s.radius, warn = Mth.clamp(t / d, 0.0F, 1.0F), yaw = s.yaw * Mth.DEG_TO_RAD;
        float dx = -Mth.sin(yaw), dz = Mth.cos(yaw), ox = -dx * 1.2F, oz = -dz * 1.2F, rot = yaw + Mth.HALF_PI;
        if (t < d) {
            float blink = 0.65F + 0.35F * Mth.sin(t * (0.5F + warn));
            out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.GLOW), (p, b) -> FxDraw.ground(b, p, 0, 0.04F, 0, r * (0.5F + 0.6F * warn), 0, FxDraw.colA(0x100804, 0.5F * warn)));
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.05F, 0, r, 0, FxDraw.col(InvictusEntity.GOLD, (0.25F + 0.5F * warn) * blink)));
            return;
        }
        float k = Mth.clamp((t - d) / 12.0F, 0.0F, 1.0F), flash = 1.0F - k;
        if (flash <= 0) return;
        float sweep = rot - 0.9F + 0.9F * FxDraw.ease(Math.min(1.0F, k * 3.0F));
        out.submitCustomGeometry(ps, FxDraw.additive(INV_SLASH), (p, b) -> {
            FxDraw.ground(b, p, ox, 0.35F, oz, r * 1.35F, sweep, FxDraw.col(0xFFFFFF, 0.95F * flash));
            FxDraw.ground(b, p, ox, 0.9F, oz, r * 1.2F, sweep - 0.15F, FxDraw.col(InvictusEntity.GOLD, 0.5F * flash));
        });
        out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.SMOKE), (p, b) -> FxDraw.ground(b, p, dx * 1.2F, 0.06F, dz * 1.2F, r * (0.8F + 0.6F * k), s.seed % 5,
                FxDraw.colA(InvictusEntity.SAND, 0.5F * flash)));
    }

    /** Charge du scutum : le sillon de sable s'allume devant lui ; en onde (atterrissage, foule) : mur de sable qui s'elargit. */
    private void scutumCharge(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = Math.max(1, s.delay);
        if (s.kind == DungeonHazardEntity.WAVE) {
            float k = FxDraw.ease(Mth.clamp(t / d, 0.0F, 1.0F)), fade = t <= d ? 1.0F : Mth.clamp(1.0F - (t - d) / 8.0F, 0.0F, 1.0F);
            if (fade <= 0) return;
            float r = Math.max(0.3F, s.radius * k);
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.06F, 0, r, 0, FxDraw.col(InvictusEntity.GOLD, 0.8F * fade)));
            out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.WAVE), (p, b) ->
                    FxDraw.cylinder(b, p, 0, 0, 0, r * 0.95F, 1.2F, Math.max(24, (int) (r * 6)), t * 0.05F, FxDraw.colA(InvictusEntity.SAND, 0.7F * fade)));
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) ->
                    FxDraw.cylinder(b, p, 0, 0, 0, r * 0.9F, 0.6F, Math.max(24, (int) (r * 6)), -t * 0.07F, FxDraw.col(0xFFE8B0, 0.35F * fade)));
            return;
        }
        float yaw = s.yaw * Mth.DEG_TO_RAD, dx = -Mth.sin(yaw), dz = Mth.cos(yaw), sx = dz, sz = -dx, len = s.radius, w = 1.5F;
        float warn = Mth.clamp(t / d, 0.0F, 1.0F), fade = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
        float reach = t < d ? len : len * Mth.clamp((t - d) / 11.0F, 0.0F, 1.0F) + 0.01F;
        float a = t < d ? (0.25F + 0.55F * warn) * (0.7F + 0.3F * Mth.sin(t * 0.6F)) : 0.9F * fade;
        float ex = dx * (t < d ? len : reach), ez = dz * (t < d ? len : reach);
        out.submitCustomGeometry(ps, t < d ? FxDraw.additive(INV_TRAIL) : FxDraw.smoky(INV_TRAIL), (p, b) -> FxDraw.quad(b, p,
                new Vector3f(sx * w, 0.05F, sz * w), new Vector3f(-sx * w, 0.05F, -sz * w), new Vector3f(ex - sx * w, 0.05F, ez - sz * w), new Vector3f(ex + sx * w, 0.05F, ez + sz * w),
                0, 0, 1, 1, t < d ? FxDraw.col(InvictusEntity.GOLD, a) : FxDraw.colA(0xFFFFFF, a)));
        if (t >= d) out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.SMOKE), (p, b) -> FxDraw.ground(b, p, ex, 0.5F, ez, 1.8F, t * 0.1F,
                FxDraw.colA(InvictusEntity.SAND, 0.6F * fade)));
    }

    /** Pilum : la cible rouge se resserre, l'ombre grossit, le javelot tombe des gradins et se plante, fiche dans le sable. */
    private void pilumFall(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay), r = s.radius, warn = Mth.clamp(t / d, 0.0F, 1.0F), lean = ((s.seed % 7) - 3) * 0.05F;
        if (t < d) {
            out.submitCustomGeometry(ps, FxDraw.additive(INV_TARGET), (p, b) -> FxDraw.ground(b, p, 0, 0.05F, 0, r * (1.4F - 0.4F * warn), t * 0.05F,
                    FxDraw.col(0xFFFFFF, 0.35F + 0.6F * warn)));
            out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.GLOW), (p, b) -> FxDraw.ground(b, p, 0, 0.04F, 0, r * (0.3F + 0.6F * warn), 0, FxDraw.colA(0x000000, 0.5F * warn)));
            float fall = Mth.clamp((t - (d - 10)) / 10.0F, 0.0F, 1.0F);
            if (fall > 0) {
                float y = 16.0F * (1 - fall * fall);
                out.submitCustomGeometry(ps, FxDraw.translucent(INV_PILUM_TEX), (p, b) -> upright(b, p, cam, -lean * 4, y, 0, 3.8F, 0.5F, lean, 0xFFFFFFFF));
            }
            return;
        }
        float fade = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F), k = Mth.clamp((t - d) / 10.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(INV_PILUM_TEX), (p, b) -> upright(b, p, cam, 0, -1.0F, 0, 3.8F, 0.5F, lean, FxDraw.colA(0xFFFFFF, fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.06F, 0, r * (0.5F + 1.2F * k), 0, FxDraw.col(0xFFE0A0, 0.8F * (1 - k))));
        out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.SMOKE), (p, b) -> FxDraw.ground(b, p, 0, 0.3F, 0, r * (0.6F + 0.6F * k), s.seed, FxDraw.colA(InvictusEntity.SAND, 0.55F * (1 - k))));
    }

    /** Sable aux yeux : l'eventail se dessine devant lui, puis la gerbe de sable jaillit du scutum et s'etale. */
    private void sandThrow(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = Math.max(1, s.delay), yaw = s.yaw * Mth.DEG_TO_RAD, dx = -Mth.sin(yaw), dz = Mth.cos(yaw), sx = dz, sz = -dx;
        float warn = Mth.clamp(t / d, 0.0F, 1.0F), len = s.radius, half = 0.78F;
        float reach = t < d ? len : len * FxDraw.ease(Mth.clamp((t - d) / 7.0F, 0.0F, 1.0F));
        float fade = Mth.clamp((s.life - t) / 14.0F, 0.0F, 1.0F);
        float fx = dx * reach, fz = dz * reach, w = reach * half;
        if (reach < 0.05F) return;
        float y = t < d ? 0.05F : 0.08F + 0.6F * Mth.clamp((t - d) / 14.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, t < d ? FxDraw.additive(INV_SAND) : FxDraw.smoky(INV_SAND), (p, b) -> FxDraw.quad(b, p,
                new Vector3f(-sx * 0.3F, 0.05F, -sz * 0.3F), new Vector3f(sx * 0.3F, 0.05F, sz * 0.3F), new Vector3f(fx + sx * w, y, fz + sz * w), new Vector3f(fx - sx * w, y, fz - sz * w),
                0, 0, 1, 1, t < d ? FxDraw.col(InvictusEntity.GOLD, 0.08F + 0.22F * warn) : FxDraw.colA(0xFFFFFF, 0.95F * fade)));
        if (t >= d) {
            float k = Mth.clamp((t - d) / 20.0F, 0.0F, 1.0F);
            out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.SMOKE), (p, b) -> {
                for (int i = 0; i < 3; i++) {
                    float a = (i - 1) * 0.45F, cx = (dx * Mth.cos(a) - sx * Mth.sin(a)) * reach * 0.65F, cz = (dz * Mth.cos(a) - sz * Mth.sin(a)) * reach * 0.65F;
                    FxDraw.ground(b, p, cx, 0.9F + 0.8F * k, cz, 2.0F + 1.5F * k, t * 0.05F + i, FxDraw.colA(InvictusEntity.SAND, 0.5F * fade));
                }
            });
        }
    }

    /** Lion spectral : la grille luit au bord de l'arene, puis le fauve traverse le sable en bondissant, poussiere dans son sillage. */
    private void lionRun(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = Math.max(1, s.delay), yaw = s.yaw * Mth.DEG_TO_RAD, dx = -Mth.sin(yaw), dz = Mth.cos(yaw), sx = dz, sz = -dx;
        float len = s.radius, warn = Mth.clamp(t / d, 0.0F, 1.0F);
        if (t < d) {
            float blink = 0.6F + 0.4F * Mth.sin(t * 0.7F);
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.ground(b, p, 0, 0.06F, 0, 1.6F + warn, 0, FxDraw.col(InvictusEntity.GHOST, 0.6F * blink)));
            out.submitCustomGeometry(ps, FxDraw.additive(INV_TRAIL), (p, b) -> FxDraw.quad(b, p, new Vector3f(sx * 0.9F, 0.05F, sz * 0.9F),
                    new Vector3f(-sx * 0.9F, 0.05F, -sz * 0.9F), new Vector3f(dx * len - sx * 0.9F, 0.05F, dz * len - sz * 0.9F),
                    new Vector3f(dx * len + sx * 0.9F, 0.05F, dz * len + sz * 0.9F), 0, 0, 1, 1, FxDraw.col(InvictusEntity.GHOST, 0.06F + 0.14F * warn)));
            return;
        }
        float head = Math.min(len, (float) (1.2 + (t - d) * DungeonHazardEntity.LINE_STEP));
        float fade = Mth.clamp((s.life - t) / 8.0F, 0.0F, 1.0F) * Mth.clamp((len - head) / 3.0F + 0.2F, 0.0F, 1.0F);
        float hop = Math.abs(Mth.sin((t - d) * 0.55F)), hx = dx * head, hz = dz * head;
        out.submitCustomGeometry(ps, FxDraw.translucent(INV_LION_TEX), (p, b) ->
                lionSide(b, p, hx, 0.1F + hop * 1.0F, hz, dx, dz, 3.6F, FxDraw.colA(0xFFE0A0, 0.9F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(INV_LION_TEX), (p, b) -> {
            lionSide(b, p, hx, 0.1F + hop * 1.0F, hz, dx, dz, 3.6F, FxDraw.col(0xFFF4D0, 0.8F * fade));
            lionSide(b, p, hx - dx * 0.7F, 0.1F + hop * 1.0F, hz - dz * 0.7F, dx, dz, 3.7F, FxDraw.col(InvictusEntity.GHOST, 0.3F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.SMOKE), (p, b) -> {
            for (int i = 1; i <= 3; i++)
                FxDraw.ground(b, p, hx - dx * i * 1.6F, 0.2F + i * 0.15F, hz - dz * i * 1.6F, 0.8F + i * 0.4F, t * 0.1F + i, FxDraw.colA(InvictusEntity.SAND, 0.45F * fade / i));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.ground(b, p, hx, 0.06F, hz, 1.6F, 0, FxDraw.col(InvictusEntity.GHOST, 0.35F * fade)));
    }

    /** Bond du champion : la cible et son ombre grossissent, puis il retombe : cratere, anneau d'or, mur de sable. */
    private void championLeap(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = s.delay, r = s.radius;
        if (t < d) {
            float warn = Mth.clamp(t / Math.max(1, d), 0.0F, 1.0F), blink = 0.6F + 0.4F * Mth.sin(t * (0.4F + warn * 1.6F));
            out.submitCustomGeometry(ps, FxDraw.additive(INV_TARGET), (p, b) -> FxDraw.ground(b, p, 0, 0.05F, 0, r * 1.1F, -t * 0.04F, FxDraw.col(0xFFFFFF, (0.4F + 0.55F * warn) * blink)));
            out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.GLOW), (p, b) -> FxDraw.ground(b, p, 0, 0.04F, 0, r * (0.3F + 0.8F * warn), 0, FxDraw.colA(0x000000, 0.6F * warn)));
            return;
        }
        float k = Mth.clamp((t - d) / 16.0F, 0.0F, 1.0F), flash = 1.0F - k, fade = Mth.clamp((s.life - t) / 14.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(INV_CRATER), (p, b) -> FxDraw.ground(b, p, 0, 0.04F, 0, r * 1.2F, s.seed % 7, FxDraw.colA(0xFFFFFF, 0.95F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.07F, 0, r * (0.6F + 1.8F * FxDraw.ease(k)), 0, FxDraw.col(InvictusEntity.GOLD, 0.9F * flash)));
        out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.WAVE), (p, b) ->
                FxDraw.cylinder(b, p, 0, 0, 0, r * (0.5F + 1.0F * k), 2.0F * flash, 28, t * 0.05F, FxDraw.colA(InvictusEntity.SAND, 0.7F * flash)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.BURST), (p, b) -> FxDraw.billboard(b, p, cam, 0, 1.0F, 0, r * (0.5F + 0.6F * k), s.seed, FxDraw.col(0xFFE8B0, 0.7F * flash)));
    }

    /** Epreuve : le cercle d'or tourne et clignote de plus en plus vite sous le joueur designe ; au dernier moment un glaive
     *  fantome tombe du ciel (ou un lion bondit des gradins) et frappe le cercle. */
    private void arenaTrial(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        boolean lion = s.style == DungeonHazardEntity.INV_EPREUVE_LION;
        float t = s.age, d = Math.max(1, s.delay), r = s.radius, warn = Mth.clamp(t / d, 0.0F, 1.0F);
        int tint = lion ? 0xFF9050 : InvictusEntity.GOLD;
        if (t < d) {
            float open = FxDraw.ease(Mth.clamp(t / 6.0F, 0.0F, 1.0F)), blink = 0.6F + 0.4F * Mth.sin(t * (0.3F + warn * 1.8F));
            out.submitCustomGeometry(ps, FxDraw.additive(INV_TRIAL), (p, b) -> {
                FxDraw.ground(b, p, 0, 0.05F, 0, r * open, t * 0.04F, FxDraw.col(tint, (0.5F + 0.5F * warn) * blink));
                FxDraw.ground(b, p, 0, 0.055F, 0, r * open * (1.6F - 0.6F * warn), -t * 0.03F, FxDraw.col(tint, 0.25F * warn));
            });
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) ->
                    FxDraw.cylinder(b, p, 0, 0, 0, r * open, 0.8F + 1.6F * warn, 24, t * 0.04F, FxDraw.col(tint, 0.25F * warn)));
            float fall = Mth.clamp((t - (d - 12)) / 12.0F, 0.0F, 1.0F);
            if (fall > 0 && !lion) {
                float y = 18.0F * (1 - fall * fall);
                out.submitCustomGeometry(ps, FxDraw.additive(INV_GHOST_SWORD), (p, b) -> upright(b, p, cam, 0, y, 0, 4.2F, 0.7F, 0, FxDraw.col(0xFFF0C0, 0.9F)));
            } else if (fall > 0) {
                float a = (s.seed % 360) * Mth.DEG_TO_RAD, ldx = Mth.cos(a), ldz = Mth.sin(a), dist = (r + 6.0F) * (1 - fall);
                float y = 3.5F * Mth.sin(Mth.PI * fall) + 0.1F;
                out.submitCustomGeometry(ps, FxDraw.translucent(INV_LION_TEX), (p, b) ->
                        lionSide(b, p, -ldx * dist, y, -ldz * dist, ldx, ldz, 3.4F, FxDraw.colA(0xFFB080, 0.9F)));
                out.submitCustomGeometry(ps, FxDraw.additive(INV_LION_TEX), (p, b) ->
                        lionSide(b, p, -ldx * dist, y, -ldz * dist, ldx, ldz, 3.4F, FxDraw.col(0xFFE0B0, 0.8F)));
            }
            return;
        }
        float k = Mth.clamp((t - d) / 14.0F, 0.0F, 1.0F), flash = 1.0F - k, fade = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
        if (!lion) out.submitCustomGeometry(ps, FxDraw.additive(INV_GHOST_SWORD), (p, b) -> upright(b, p, cam, 0, -1.4F, 0, 4.2F, 0.7F, 0, FxDraw.col(0xFFF0C0, 0.8F * fade)));
        out.submitCustomGeometry(ps, FxDraw.translucent(INV_CRATER), (p, b) -> FxDraw.ground(b, p, 0, 0.04F, 0, r * 1.1F, s.seed % 7, FxDraw.colA(0xFFFFFF, 0.9F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.07F, 0, r * (0.7F + 1.5F * FxDraw.ease(k)), 0, FxDraw.col(tint, 0.9F * flash)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.BURST), (p, b) -> FxDraw.billboard(b, p, cam, 0, 0.8F, 0, r * (0.5F + 0.6F * k), s.seed, FxDraw.col(tint, 0.8F * flash)));
    }

    /** La foule fantome : deux rangs de spectres bleutes tout autour de l'arene, qui ondulent. */
    private void ghostCrowd(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, fade = Mth.clamp(t / 20.0F, 0.0F, 1.0F) * Mth.clamp((s.life - t) / 20.0F, 0.0F, 1.0F);
        if (fade <= 0) return;
        out.submitCustomGeometry(ps, FxDraw.additive(INV_CROWD), (p, b) -> {
            for (int tier = 0; tier < 2; tier++) {
                int n = 16;
                float r = s.radius + tier * 2.4F, y0 = 1.6F + tier * 2.6F, w = Mth.TWO_PI * r / n * 0.53F, h = w;
                for (int k = 0; k < n; k++) {
                    float a = (k + tier * 0.5F) * Mth.TWO_PI / n, cx = Mth.cos(a) * r, cz = Mth.sin(a) * r, tx = -Mth.sin(a) * w, tz = Mth.cos(a) * w;
                    float y = y0 + 0.12F * Mth.sin(t * 0.35F + k * 1.7F + tier), flick = 0.75F + 0.25F * Mth.sin(t * 0.21F + k * 2.3F);
                    FxDraw.quad(b, p, new Vector3f(cx - tx, y, cz - tz), new Vector3f(cx + tx, y, cz + tz), new Vector3f(cx + tx, y + h, cz + tz),
                            new Vector3f(cx - tx, y + h, cz - tz), 0, 0, 1, 1, FxDraw.col(InvictusEntity.GHOST, (tier == 0 ? 0.85F : 0.6F) * fade * flick));
                }
            }
        });
    }

    /** Faveur de la foule : couronne de laurier au-dessus de lui, une lueur d'or par esquive (nombre = lacet / 20). */
    private void crowdFavor(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 10.0F, 0.0F, 1.0F));
        int lit = Math.round(s.yaw / 20.0F);
        Vector3f right = cam.transform(new Vector3f(1, 0, 0)), up = cam.transform(new Vector3f(0, 1, 0));
        float y = 7.5F, size = 1.5F * open, pulse = 0.85F + 0.15F * Mth.sin(t * 0.2F);
        out.submitCustomGeometry(ps, FxDraw.additive(INV_LAUREL), (p, b) -> FxDraw.billboard(b, p, cam, 0, y, 0, size, 0,
                FxDraw.col(InvictusEntity.GOLD, (0.6F + 0.1F * lit) * pulse)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            for (int i = 0; i < InvictusEntity.FAVOR_NEEDED; i++) {
                float a = Mth.PI * (0.25F + 0.5F * i / (InvictusEntity.FAVOR_NEEDED - 1)), ox = -Mth.cos(a) * size * 0.62F, oy = -Mth.sin(a) * size * 0.62F + size * 0.1F;
                boolean on = i < lit;
                float px = right.x * ox + up.x * oy, py = y + right.y * ox + up.y * oy, pz = right.z * ox + up.z * oy;
                FxDraw.billboard(b, p, cam, px, py, pz, (on ? 0.5F : 0.26F) * open, 0, on ? FxDraw.col(0xFFF0A0, 1.0F * pulse) : FxDraw.col(0x8890A8, 0.55F));
            }
        });
    }

    /** La foule baisse le pouce : grand pouce d'or qui se retourne au-dessus de lui, lueur pourpre. */
    private void thumbDown(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, turn = FxDraw.ease(Mth.clamp((t - 6) / 16.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 14.0F, 0.0F, 1.0F) * Mth.clamp(t / 6.0F, 0.0F, 1.0F);
        float y = 8.8F - 1.2F * turn, size = 2.0F, roll = Mth.PI * (1.0F - turn);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.billboard(b, p, cam, 0, y, 0, size * 2.2F, 0, FxDraw.col(InvictusEntity.PURPLE, 0.6F * fade)));
        out.submitCustomGeometry(ps, FxDraw.translucent(INV_THUMB), (p, b) -> FxDraw.billboard(b, p, cam, 0, y, 0, size, roll, FxDraw.colA(0xFFFFFF, fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(INV_THUMB), (p, b) -> FxDraw.billboard(b, p, cam, 0, y, 0, size, roll, FxDraw.col(0xFFE8A0, 0.35F * fade)));
        if (turn >= 1.0F) {
            float k = Mth.clamp((t - 22) / 14.0F, 0.0F, 1.0F);
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.08F, 0, s.radius * (1.0F + 3.0F * k), 0, FxDraw.col(InvictusEntity.PURPLE, 0.9F * (1 - k))));
        }
    }

    /** Esquive : la foule rugit : couronne de laurier qui monte au-dessus du joueur, eclat d'or. */
    private void crowdCheer(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, k = Mth.clamp(t / (float) Math.max(1, s.life), 0.0F, 1.0F), fade = 1.0F - k * k;
        out.submitCustomGeometry(ps, FxDraw.additive(INV_LAUREL), (p, b) -> FxDraw.billboard(b, p, cam, 0, 2.4F + 1.4F * k, 0, 0.7F + 0.2F * k, 0, FxDraw.col(InvictusEntity.GOLD, 0.95F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.08F, 0, s.radius * (0.5F + 1.5F * FxDraw.ease(k)), 0, FxDraw.col(0xFFF0A0, 0.9F * (1 - k))));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.BURST), (p, b) -> FxDraw.billboard(b, p, cam, 0, 1.2F, 0, 1.2F + k, t * 0.1F, FxDraw.col(InvictusEntity.GOLD, 0.5F * (1 - k))));
    }

    /** Coup encaisse : la foule hue : petit pouce baisse au-dessus du joueur, anneau rouge. */
    private void crowdBoo(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, k = Mth.clamp(t / (float) Math.max(1, s.life), 0.0F, 1.0F), fade = 1.0F - k * k;
        float y = 3.2F - 0.8F * k;
        out.submitCustomGeometry(ps, FxDraw.translucent(INV_THUMB), (p, b) -> FxDraw.billboard(b, p, cam, 0, y, 0, 0.6F, 0, FxDraw.colA(0xFFB0A0, fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.billboard(b, p, cam, 0, y, 0, 1.2F, 0, FxDraw.col(0xFF3020, 0.5F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.08F, 0, s.radius * (0.6F + 1.0F * k), 0, FxDraw.col(0xFF4030, 0.85F * (1 - k))));
    }

    // ============================================================================================== Le Grand Cadran

    /** Direction d'un angle du cadran (0 = XII, sens horaire vu d'en haut) : meme convention que le lacet. */
    private static Vector3f clockVec(float deg) {
        float a = deg * Mth.DEG_TO_RAD;
        return new Vector3f(-Mth.sin(a), 0, Mth.cos(a));
    }

    /** Bande texturee au sol de la base (recul tail) a la pointe (len), demi-largeur hw ; pointe = haut de l'image. */
    private static void strip(com.mojang.blaze3d.vertex.VertexConsumer b, PoseStack.Pose p, Vector3f d, float tail, float len, float hw, float y, int col) {
        float wx = d.z, wz = -d.x;
        FxDraw.quad(b, p, new Vector3f(-d.x * tail - wx * hw, y, -d.z * tail - wz * hw), new Vector3f(-d.x * tail + wx * hw, y, -d.z * tail + wz * hw),
                new Vector3f(d.x * len + wx * hw, y, d.z * len + wz * hw), new Vector3f(d.x * len - wx * hw, y, d.z * len - wz * hw), 0, 0, 1, 1, col);
    }

    /** Carre au sol dont le haut de l'image pointe vers d (non miroir vu d'en haut). */
    private static void groundTo(com.mojang.blaze3d.vertex.VertexConsumer b, PoseStack.Pose p, float x, float y, float z, Vector3f d, float h, int col) {
        float rx = -d.z, rz = d.x;                                    // droite de l'image, vue d'en haut
        FxDraw.quad(b, p, new Vector3f(x - d.x * h - rx * h, y, z - d.z * h - rz * h), new Vector3f(x - d.x * h + rx * h, y, z - d.z * h + rz * h),
                new Vector3f(x + d.x * h + rx * h, y, z + d.z * h + rz * h), new Vector3f(x + d.x * h - rx * h, y, z + d.z * h - rz * h), 0, 0, 1, 1, col);
    }

    /** Taille de l'aiguille-lame : l'arc d'avertissement se dessine, puis l'eventail de laiton fauche devant lui. */
    private void handSlash(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = Math.max(1, s.delay), r = s.radius, warn = Mth.clamp(t / d, 0.0F, 1.0F);
        Vector3f dir = clockVec(s.yaw);
        if (t < d) {
            float blink = 0.65F + 0.35F * Mth.sin(t * (0.5F + warn));
            out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.GLOW), (p, b) -> FxDraw.ground(b, p, 0, 0.04F, 0, r * (0.5F + 0.6F * warn), 0, FxDraw.colA(0x100804, 0.5F * warn)));
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.05F, 0, r, 0, FxDraw.col(CadranEntity.BRASS, (0.25F + 0.5F * warn) * blink)));
            return;
        }
        float k = Mth.clamp((t - d) / 12.0F, 0.0F, 1.0F), flash = 1.0F - k;
        if (flash <= 0) return;
        float sweep = (1.0F - FxDraw.ease(Math.min(1.0F, k * 3.0F))) * 50.0F;
        Vector3f d1 = clockVec(s.yaw + sweep), d2 = clockVec(s.yaw + sweep + 12);
        out.submitCustomGeometry(ps, FxDraw.additive(CAD_SLASH), (p, b) -> {
            groundTo(b, p, -dir.x * 0.8F, 0.4F, -dir.z * 0.8F, d1, r * 1.3F, FxDraw.col(0xFFFFFF, 0.95F * flash));
            groundTo(b, p, -dir.x * 0.8F, 1.0F, -dir.z * 0.8F, d2, r * 1.15F, FxDraw.col(CadranEntity.AMBER, 0.5F * flash));
        });
        out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.SMOKE), (p, b) -> FxDraw.ground(b, p, dir.x * 1.2F, 0.06F, dir.z * 1.2F, r * (0.7F + 0.5F * k), s.seed % 5,
                FxDraw.colA(0x6A5A48, 0.4F * flash)));
    }

    /** Fauche du balancier : l'eventail se dessine devant lui, puis le disque solaire balaie l'eventail en eclair d'or. */
    private void pendulumFan(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = Math.max(1, s.delay), r = s.radius, warn = Mth.clamp(t / d, 0.0F, 1.0F);
        Vector3f dir = clockVec(s.yaw);
        if (t < d) {
            float blink = 0.6F + 0.4F * Mth.sin(t * (0.4F + warn * 1.4F));
            out.submitCustomGeometry(ps, FxDraw.additive(CAD_FAN), (p, b) -> groundTo(b, p, 0, 0.05F, 0, dir, r, FxDraw.col(CadranEntity.AMBER, (0.12F + 0.3F * warn) * blink)));
            return;
        }
        float k = Mth.clamp((t - d) / 14.0F, 0.0F, 1.0F), flash = 1.0F - k;
        if (flash <= 0) return;
        float swing = -70.0F + 140.0F * FxDraw.ease(Math.min(1.0F, k * 2.5F));
        Vector3f bobDir = clockVec(s.yaw + swing);
        out.submitCustomGeometry(ps, FxDraw.additive(CAD_FAN), (p, b) -> groundTo(b, p, 0, 0.08F, 0, dir, r, FxDraw.col(0xFFFFFF, 0.9F * flash)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.ground(b, p, bobDir.x * r * 0.8F, 0.6F, bobDir.z * r * 0.8F, 2.0F, 0,
                FxDraw.col(CadranEntity.AMBER, 0.9F * flash)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.SLASH), (p, b) -> groundTo(b, p, 0, 0.7F, 0, bobDir, r * 0.9F, FxDraw.col(CadranEntity.BRASS, 0.6F * flash)));
        out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.SMOKE), (p, b) -> FxDraw.ground(b, p, dir.x * r * 0.5F, 0.3F, dir.z * r * 0.5F, r * (0.5F + 0.4F * k), s.seed,
                FxDraw.colA(0x5A4A3A, 0.4F * flash)));
    }

    /** Roue dentee : la trace s'allume au sol, puis la roue de laiton roule sur la tranche en crachant des braises. */
    private void rollingGear(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay), len = s.radius, warn = Mth.clamp(t / d, 0.0F, 1.0F);
        Vector3f dir = clockVec(s.yaw);
        if (t < d) {
            float a = (0.2F + 0.4F * warn) * (0.7F + 0.3F * Mth.sin(t * 0.6F));
            out.submitCustomGeometry(ps, FxDraw.additive(CAD_SECOND), (p, b) -> strip(b, p, dir, 0, len, 0.9F, 0.05F, FxDraw.col(CadranEntity.AMBER, a)));
            out.submitCustomGeometry(ps, FxDraw.additive(CAD_GEAR), (p, b) -> FxDraw.ground(b, p, dir.x * 1.5F, 0.06F, dir.z * 1.5F, 1.2F * warn, t * 0.15F,
                    FxDraw.col(CadranEntity.BRASS, 0.8F * warn)));
            return;
        }
        float head = Math.min(len, (float) (1.0 + (t - d) * DungeonHazardEntity.LINE_STEP));
        float fade = Mth.clamp((s.life - t) / 8.0F, 0.0F, 1.0F) * Mth.clamp((len - head) / 2.5F + 0.15F, 0.0F, 1.0F);
        float gr = 1.25F, phi = -head / gr, hx = dir.x * head, hz = dir.z * head;
        out.submitCustomGeometry(ps, FxDraw.additive(CAD_GEAR), (p, b) -> {
            FxDraw.billboard(b, p, cam, hx, gr + 0.05F, hz, gr, phi, FxDraw.col(0xFFFFFF, 0.95F * fade));
            FxDraw.billboard(b, p, cam, hx - dir.x * 0.6F, gr + 0.05F, hz - dir.z * 0.6F, gr * 1.05F, phi + 0.3F, FxDraw.col(CadranEntity.AMBER, 0.35F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.ground(b, p, hx, 0.06F, hz, 1.5F, 0, FxDraw.col(CadranEntity.AMBER, 0.6F * fade));
            strip(b, p, dir, -Math.max(0, head - 5.0F), head, 0.45F, 0.05F, FxDraw.col(CadranEntity.RED, 0.3F * fade));
        });
    }

    /** Onde du carillon : anneau de son grave qui s'elargit, mur vibrant (a sauter). En visuel : simple onde d'apparition. */
    private void bellRing(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age;
        boolean visual = s.kind == DungeonHazardEntity.VISUAL;
        float d = visual ? Math.max(1, s.life) : Math.max(1, s.delay);
        if (!visual && t < d * 0.0F) return;
        float k = FxDraw.ease(Mth.clamp(t / d, 0.0F, 1.0F)), fade = visual ? 1.0F - k : t <= d ? 1.0F : Mth.clamp(1.0F - (t - d) / 8.0F, 0.0F, 1.0F);
        if (fade <= 0) return;
        float r = Math.max(0.3F, s.radius * k), wob = 0.06F * Mth.sin(t * 2.1F);
        out.submitCustomGeometry(ps, FxDraw.additive(CAD_RING), (p, b) -> FxDraw.ground(b, p, 0, 0.07F, 0, r * (1.05F + wob), t * 0.02F, FxDraw.col(0xFFFFFF, 0.85F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) -> {
            FxDraw.cylinder(b, p, 0, 0, 0, r * 0.97F, 1.1F, Math.max(24, (int) (r * 6)), t * 0.05F, FxDraw.col(CadranEntity.BRASS, 0.55F * fade));
            FxDraw.cylinder(b, p, 0, 0, 0, r * 0.93F, 0.55F, Math.max(24, (int) (r * 6)), -t * 0.08F, FxDraw.col(CadranEntity.AMBER, 0.35F * fade));
        });
    }

    /** Temps fige : un cadran de givre s'ouvre sous le joueur, sa trotteuse tourne de plus en plus lentement ; a l'heure, eclat
     *  de givre bleu et colonne de temps arrete. */
    private void frozenTime(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay), r = s.radius, warn = Mth.clamp(t / d, 0.0F, 1.0F);
        if (t < d) {
            float open = FxDraw.ease(Mth.clamp(t / 6.0F, 0.0F, 1.0F)), hand = 360.0F * (1.0F - (1.0F - warn) * (1.0F - warn));
            Vector3f hd = clockVec(hand);
            out.submitCustomGeometry(ps, FxDraw.additive(CAD_FROZEN), (p, b) -> FxDraw.ground(b, p, 0, 0.05F, 0, r * open, 0, FxDraw.col(0xFFFFFF, 0.5F + 0.45F * warn)));
            out.submitCustomGeometry(ps, FxDraw.additive(CAD_SECOND), (p, b) -> strip(b, p, hd, 0.2F, r * 0.85F * open, 0.18F, 0.07F, FxDraw.col(CadranEntity.TIME, 0.9F)));
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) ->
                    FxDraw.cylinder(b, p, 0, 0, 0, r * open, 0.5F + 1.6F * warn, 24, t * 0.03F, FxDraw.col(CadranEntity.TIME, 0.2F * warn)));
            return;
        }
        float k = Mth.clamp((t - d) / 16.0F, 0.0F, 1.0F), flash = 1.0F - k, fade = Mth.clamp((s.life - t) / 12.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(CAD_FROZEN), (p, b) -> FxDraw.ground(b, p, 0, 0.05F, 0, r, 0, FxDraw.col(0xD8F0FF, 0.7F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) ->
                FxDraw.cylinder(b, p, 0, 0, 0, r * 0.8F, 3.5F * fade, 24, t * 0.02F, FxDraw.col(CadranEntity.TIME, 0.45F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.08F, 0, r * (0.8F + 1.2F * FxDraw.ease(k)), 0, FxDraw.col(0xFFFFFF, 0.9F * flash)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.BURST), (p, b) -> FxDraw.billboard(b, p, cam, 0, 1.0F, 0, r * (0.6F + 0.5F * k), s.seed, FxDraw.col(CadranEntity.TIME, 0.7F * flash)));
    }

    /** Rembobinage : spirale d'ambre qui tourne a l'envers au point de depart. */
    private void rewindSpiral(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 8.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
        float r = s.radius * open;
        out.submitCustomGeometry(ps, FxDraw.additive(CAD_SPIRAL), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.06F, 0, r, -t * 0.25F, FxDraw.col(0xFFFFFF, 0.9F * fade));
            FxDraw.ground(b, p, 0, 0.9F, 0, r * 0.7F, -t * 0.4F, FxDraw.col(CadranEntity.AMBER, 0.4F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) ->
                FxDraw.cylinder(b, p, 0, 0, 0, r * 0.6F, 2.4F, 20, -t * 0.08F, FxDraw.col(CadranEntity.AMBER, 0.3F * fade)));
    }

    /** Impact (charge, retour) : cercle d'avertissement puis eclat de rouages et de laiton. */
    private void clockImpact(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay), r = s.radius;
        if (t < d) {
            float warn = Mth.clamp(t / d, 0.0F, 1.0F);
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.05F, 0, r, 0, FxDraw.col(CadranEntity.AMBER, 0.4F + 0.5F * warn)));
            return;
        }
        float k = Mth.clamp((t - d) / 16.0F, 0.0F, 1.0F), flash = 1.0F - k;
        if (flash <= 0) return;
        out.submitCustomGeometry(ps, FxDraw.additive(CAD_HIT), (p, b) -> FxDraw.ground(b, p, 0, 0.06F, 0, r * (0.9F + 0.5F * k), s.seed % 7, FxDraw.col(0xFFFFFF, 0.95F * flash)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.08F, 0, r * (0.6F + 1.6F * FxDraw.ease(k)), 0, FxDraw.col(CadranEntity.BRASS, 0.9F * flash)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.BURST), (p, b) -> FxDraw.billboard(b, p, cam, 0, 1.0F, 0, r * (0.5F + 0.5F * k), s.seed, FxDraw.col(CadranEntity.AMBER, 0.7F * flash)));
        out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.SMOKE), (p, b) -> FxDraw.ground(b, p, 0, 0.4F + k, 0, r * (0.6F + 0.6F * k), s.seed, FxDraw.colA(0x50463C, 0.5F * flash)));
    }

    private static float showFade(State s, float in, float outT) {
        return Mth.clamp(s.age / in, 0.0F, 1.0F) * Mth.clamp((s.life - s.age) / outT, 0.0F, 1.0F);
    }

    /** Cadran geant au sol : couronne d'email ivoire aux chiffres romains (XII vers +z), liseres de laiton qui luisent. */
    private void floorDial(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, fade = showFade(s, 16.0F, 16.0F), r = s.radius * (0.85F + 0.15F * FxDraw.ease(Mth.clamp(t / 16.0F, 0.0F, 1.0F)));
        if (fade <= 0) return;
        Vector3f north = clockVec(0);
        out.submitCustomGeometry(ps, FxDraw.translucent(CAD_DIAL), (p, b) -> groundTo(b, p, 0, 0.03F, 0, north, r, FxDraw.colA(0xFFFFFF, 0.92F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(CAD_DIAL), (p, b) -> groundTo(b, p, 0, 0.035F, 0, north, r, FxDraw.col(CadranEntity.BRASS, 0.18F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.04F, 0, r * 1.02F, 0, FxDraw.col(CadranEntity.BRASS, (0.5F + 0.15F * Mth.sin(t * 0.1F)) * fade));
            FxDraw.ground(b, p, 0, 0.04F, 0, 2.2F, 0, FxDraw.col(CadranEntity.AMBER, 0.6F * fade));
        });
    }

    /** Aiguille couchee sur le cadran (angle en dixiemes de degre dans le delai, +4000 si a l'heure) ; la pointe a saisir luit. */
    private void floorHand(State s, PoseStack ps, SubmitNodeCollector out, Identifier tex, float hw, float y) {
        float t = s.age, fade = showFade(s, 14.0F, 14.0F);
        if (fade <= 0) return;
        boolean locked = s.delay >= 4000;
        float ang = (s.delay % 4000) / 10.0F, len = s.radius;
        Vector3f d = clockVec(ang);
        float pulse = 0.7F + 0.3F * Mth.sin(t * 0.25F);
        out.submitCustomGeometry(ps, FxDraw.translucent(tex), (p, b) -> strip(b, p, d, len * 0.12F, len, hw, y, FxDraw.colA(0xFFFFFF, fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(tex), (p, b) -> strip(b, p, d, len * 0.12F, len, hw, y + 0.005F,
                FxDraw.col(locked ? CadranEntity.AMBER : CadranEntity.BRASS, (locked ? 0.55F * pulse : 0.2F) * fade)));
        float tx = d.x * len * 0.85F, tz = d.z * len * 0.85F;
        out.submitCustomGeometry(ps, FxDraw.additive(locked ? FxDraw.GLOW : FxDraw.RING), (p, b) -> FxDraw.ground(b, p, tx, y + 0.01F, tz, locked ? 1.4F : 2.4F + 0.2F * pulse, 0,
                FxDraw.col(locked ? CadranEntity.AMBER : 0xFFE8B0, (locked ? 0.5F : 0.55F * pulse) * fade)));
    }

    /** L'heure a atteindre : cadran d'email au-dessus de lui (heure = lacet / 7,5) ; reperes d'or sur le bord du cadran au sol. */
    private void goalClock(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, fade = showFade(s, 12.0F, 12.0F), open = FxDraw.ease(Mth.clamp(t / 12.0F, 0.0F, 1.0F));
        if (fade <= 0) return;
        int code = Math.floorMod(Math.round(s.yaw / 7.5F), 48), h = code / 4, mq = code % 4;
        float aH = h * 30.0F, aM = mq * 90.0F, y = 6.9F, size = 1.8F * open;
        Vector3f right = cam.transform(new Vector3f(1, 0, 0)), up = cam.transform(new Vector3f(0, 1, 0));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.billboard(b, p, cam, 0, y, 0, size * 1.4F, 0,
                FxDraw.col(CadranEntity.AMBER, (0.22F + 0.08F * Mth.sin(t * 0.2F)) * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(CAD_FACE), (p, b) -> FxDraw.billboard(b, p, cam, 0, y, 0, size, 0, FxDraw.col(0xFFFFFF, fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            for (float[] hand : new float[][]{{aH, 0.55F, 0.075F}, {aM, 0.86F, 0.05F}}) {
                float a = hand[0] * Mth.DEG_TO_RAD, ca = Mth.cos(a), sa = Mth.sin(a), L = size * hand[1], w = size * hand[2];
                Vector3f dv = new Vector3f(up).mul(ca).add(new Vector3f(right).mul(sa)), wv = new Vector3f(right).mul(ca).sub(new Vector3f(up).mul(sa));
                Vector3f o = new Vector3f(0, y, 0), tail = new Vector3f(dv).mul(-L * 0.12F).add(o), tip = new Vector3f(dv).mul(L).add(o);
                for (int pass = 0; pass < 2; pass++) {
                    float ww = pass == 0 ? w * 2.2F : w;
                    int col = pass == 0 ? FxDraw.col(CadranEntity.AMBER, 0.6F * fade) : FxDraw.col(0xFFF4D8, fade);
                    FxDraw.quad(b, p, new Vector3f(tail).sub(new Vector3f(wv).mul(ww)), new Vector3f(tail).add(new Vector3f(wv).mul(ww)),
                            new Vector3f(tip).add(new Vector3f(wv).mul(ww * 0.4F)), new Vector3f(tip).sub(new Vector3f(wv).mul(ww * 0.4F)),
                            0.47F, 0.47F, 0.53F, 0.53F, col);
                }
            }
            FxDraw.billboard(b, p, cam, 0, y, 0, size * 0.12F, 0, FxDraw.col(0xFFFFFF, fade));
        });
        // reperes au sol : ou doivent arriver les deux aiguilles
        float pulse = 0.6F + 0.4F * Mth.sin(t * 0.3F);
        Vector3f gH = clockVec(aH), gM = clockVec(aM);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.ground(b, p, gH.x * CadranEntity.HOUR_LEN, 0.1F, gH.z * CadranEntity.HOUR_LEN, 1.2F, 0, FxDraw.col(CadranEntity.AMBER, 0.55F * pulse * fade));
            FxDraw.ground(b, p, gM.x * CadranEntity.MINUTE_LEN, 0.1F, gM.z * CadranEntity.MINUTE_LEN, 1.2F, 0, FxDraw.col(CadranEntity.AMBER, 0.55F * pulse * fade));
        });
    }

    /** Trotteuse : longue aiguille rouge qui balaie le cadran (angle = lacet + age * vitesse), sillage qui s'efface. */
    private void secondHand(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, fade = showFade(s, 20.0F, 10.0F), speed = s.delay / 100.0F, ang = s.yaw + t * speed, len = s.radius;
        if (fade <= 0) return;
        out.submitCustomGeometry(ps, FxDraw.additive(CAD_SECOND), (p, b) -> {
            strip(b, p, clockVec(ang), len * 0.08F, len, 0.32F, 0.12F, FxDraw.col(0xFFFFFF, fade));
            for (int i = 1; i <= 5; i++)
                strip(b, p, clockVec(ang - i * speed * 1.2F), 0, len, 0.32F, 0.11F, FxDraw.col(CadranEntity.RED, 0.35F * fade / i));
        });
        Vector3f d = clockVec(ang);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) -> {
            float x0 = d.x * 1.5F, z0 = d.z * 1.5F, x1 = d.x * len, z1 = d.z * len;
            FxDraw.quad(b, p, new Vector3f(x0, 0.1F, z0), new Vector3f(x1, 0.1F, z1), new Vector3f(x1, 0.8F, z1), new Vector3f(x0, 0.8F, z0), 0, 0, 1, 1,
                    FxDraw.col(CadranEntity.RED, 0.45F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.ground(b, p, d.x * len, 0.13F, d.z * len, 0.9F, 0, FxDraw.col(CadranEntity.RED, 0.8F * fade)));
    }

    /** Une aiguille s'enclenche : declic de laiton, anneau et eclat. */
    private void handLock(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float k = Mth.clamp(s.age / Math.max(1, s.life), 0.0F, 1.0F), flash = 1.0F - k;
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.12F, 0, s.radius * (0.4F + 1.8F * FxDraw.ease(k)), 0, FxDraw.col(CadranEntity.AMBER, 0.95F * flash)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.BURST), (p, b) -> FxDraw.billboard(b, p, cam, 0, 0.8F, 0, 1.2F + 1.4F * k, s.seed, FxDraw.col(CadranEntity.BRASS, 0.8F * flash)));
    }

    /** Mecanisme grippe : rouages qui ralentissent et se bloquent autour de lui, eclats et fumee. */
    private void clockJam(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, k = Mth.clamp(t / Math.max(1, s.life), 0.0F, 1.0F), fade = 1.0F - k * k, spin = 3.0F * (1.0F - Mth.clamp(t / 20.0F, 0.0F, 1.0F));
        out.submitCustomGeometry(ps, FxDraw.additive(CAD_GEAR), (p, b) -> {
            for (int i = 0; i < 3; i++) {
                float a = i * Mth.TWO_PI / 3 + 0.4F;
                FxDraw.billboard(b, p, cam, Mth.cos(a) * 1.6F, 2.5F + i * 0.9F, Mth.sin(a) * 1.6F, 0.9F + 0.2F * i, (i % 2 == 0 ? 1 : -1) * spin * Math.min(t, 20) * 0.1F,
                        FxDraw.col(0xFFFFFF, 0.9F * fade));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.1F, 0, s.radius * (0.6F + 2.4F * FxDraw.ease(k)), 0, FxDraw.col(CadranEntity.BRASS, 0.9F * (1 - k))));
        out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.SMOKE), (p, b) -> FxDraw.billboard(b, p, cam, 0, 4.0F + k * 2.0F, 0, 2.0F + 2.0F * k, t * 0.03F, FxDraw.colA(0x4A4038, 0.55F * fade)));
    }

    // ============================================================================================== L'Oeil du Cyclone

    /** Eclair vertical du ciel jusqu'au sol, legerement tremblant, avec halo. */
    private static void bolt(com.mojang.blaze3d.vertex.VertexConsumer b, PoseStack.Pose p, Quaternionf cam, float x, float z, float h, float w, float a, int seed) {
        float lean = ((seed % 5) - 2) * 0.25F;
        upright(b, p, cam, x, 0, z, h, w, lean, FxDraw.col(0xFFFFFF, a));
        upright(b, p, cam, x, 0, z, h, w * 2.4F, lean, FxDraw.col(CycloneEntity.BOLT, a * 0.45F));
    }

    /** Bande de vent cylindrique qui tourne (u defile), du rayon r0 en bas au rayon r1 en haut. */
    private static void windBands(com.mojang.blaze3d.vertex.VertexConsumer b, PoseStack.Pose p, float x, float z, float y0, float h, float r0, float r1, int n,
                                  float spin, int col) {
        float bh = h / n;
        for (int i = 0; i < n; i++) {
            float k = (i + 0.5F) / n, r = r0 + (r1 - r0) * k;
            FxDraw.cylinder(b, p, x, y0 + i * bh, z, r, bh * 1.3F, Math.max(12, (int) (r * 7)), spin * (1.0F + 0.15F * i) + i * 0.37F, col);
        }
    }

    /** Javelot de foudre : cercle d'avertissement, puis la foudre tombe sur le point d'impact et fourche au sol. */
    private void spearFork(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay), r = s.radius, warn = Mth.clamp(t / d, 0.0F, 1.0F);
        if (t < d) {
            float blink = 0.6F + 0.4F * Mth.sin(t * (0.5F + warn));
            out.submitCustomGeometry(ps, FxDraw.additive(CYC_TARGET), (p, b) -> FxDraw.ground(b, p, 0, 0.05F, 0, r * (1.3F - 0.3F * warn), t * 0.06F,
                    FxDraw.col(CycloneEntity.BOLT, (0.35F + 0.55F * warn) * blink)));
            return;
        }
        float k = Mth.clamp((t - d) / 14.0F, 0.0F, 1.0F), flash = 1.0F - k;
        if (flash <= 0) return;
        out.submitCustomGeometry(ps, FxDraw.additive(CYC_FORK), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.06F, 0, r * 1.5F, s.seed % 6, FxDraw.col(0xFFFFFF, 0.95F * flash));
            FxDraw.ground(b, p, 0, 0.07F, 0, r * 1.1F, s.seed % 6 + 1.3F, FxDraw.col(CycloneEntity.BOLT, 0.5F * flash));
        });
        if (k < 0.5F) out.submitCustomGeometry(ps, FxDraw.additive(CYC_BOLT), (p, b) -> bolt(b, p, cam, 0, 0, 5.5F, 0.6F, (1.0F - k * 2) * 0.95F, s.seed));
        out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.SMOKE), (p, b) -> FxDraw.ground(b, p, 0, 0.3F + k, 0, r * (0.6F + 0.6F * k), s.seed, FxDraw.colA(0x2A3040, 0.45F * flash)));
    }

    /** Rafale : le cone se dessine devant lui, puis le souffle part en eventail de stries. */
    private void windCone(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = Math.max(1, s.delay), r = s.radius, warn = Mth.clamp(t / d, 0.0F, 1.0F);
        Vector3f dir = clockVec(s.yaw);
        if (t < d) {
            float blink = 0.6F + 0.4F * Mth.sin(t * (0.4F + warn * 1.4F));
            out.submitCustomGeometry(ps, FxDraw.additive(CYC_GUST), (p, b) -> groundTo(b, p, 0, 0.05F, 0, dir, r, FxDraw.col(CycloneEntity.WIND, (0.12F + 0.3F * warn) * blink)));
            return;
        }
        float k = Mth.clamp((t - d) / 16.0F, 0.0F, 1.0F), flash = 1.0F - k * k;
        if (flash <= 0) return;
        float grow = 0.5F + 0.6F * FxDraw.ease(Math.min(1.0F, k * 2.0F));
        out.submitCustomGeometry(ps, FxDraw.additive(CYC_GUST), (p, b) -> {
            groundTo(b, p, 0, 0.3F, 0, dir, r * grow, FxDraw.col(0xFFFFFF, 0.9F * flash));
            groundTo(b, p, 0, 1.2F, 0, dir, r * grow * 0.9F, FxDraw.col(CycloneEntity.WIND, 0.55F * flash));
            groundTo(b, p, 0, 2.1F, 0, dir, r * grow * 0.75F, FxDraw.col(CycloneEntity.WIND, 0.3F * flash));
        });
    }

    /** Foudre appelee : la cible bleue se resserre, une nuee se forme au-dessus, puis l'eclair tombe : impact et etoile. */
    private void lightningStrike(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay), r = s.radius, warn = Mth.clamp(t / d, 0.0F, 1.0F);
        if (t < d) {
            float blink = 0.6F + 0.4F * Mth.sin(t * (0.4F + warn * 1.8F));
            out.submitCustomGeometry(ps, FxDraw.additive(CYC_TARGET), (p, b) -> FxDraw.ground(b, p, 0, 0.05F, 0, r * (1.5F - 0.5F * warn), -t * 0.08F,
                    FxDraw.col(CycloneEntity.BOLT, (0.4F + 0.55F * warn) * blink)));
            out.submitCustomGeometry(ps, FxDraw.translucent(CYC_CLOUD), (p, b) -> FxDraw.billboard(b, p, cam, 0, 12.0F, 0, 1.0F + 2.4F * warn, s.seed,
                    FxDraw.colA(0xB0B8C6, 0.85F * warn)));
            if (warn > 0.7F && ((int) t) % 3 == 0)
                out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.billboard(b, p, cam, 0, 11.5F, 0, 3.0F, 0, FxDraw.col(CycloneEntity.BOLT, 0.5F)));
            return;
        }
        float k = Mth.clamp((t - d) / 14.0F, 0.0F, 1.0F), flash = 1.0F - k;
        if (flash <= 0) return;
        if (k < 0.55F) {
            float a = (1.0F - k / 0.55F);
            out.submitCustomGeometry(ps, FxDraw.additive(CYC_BOLT), (p, b) -> {
                bolt(b, p, cam, 0, 0, 12.0F, 0.75F, a, s.seed);
                if (k < 0.2F) bolt(b, p, cam, 0.3F, 0.2F, 12.0F, 0.5F, a * 0.7F, s.seed + 3);
            });
        }
        out.submitCustomGeometry(ps, FxDraw.additive(CYC_HIT), (p, b) -> FxDraw.ground(b, p, 0, 0.07F, 0, r * (1.0F + 0.5F * k), s.seed % 7, FxDraw.col(0xFFFFFF, 0.95F * flash)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.08F, 0, r * (0.6F + 1.6F * FxDraw.ease(k)), 0, FxDraw.col(CycloneEntity.BOLT, 0.9F * flash)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.BURST), (p, b) -> FxDraw.billboard(b, p, cam, 0, 0.8F, 0, r * (0.6F + 0.5F * k), s.seed, FxDraw.col(CycloneEntity.WHITE, 0.8F * flash)));
        out.submitCustomGeometry(ps, FxDraw.translucent(CYC_CLOUD), (p, b) -> FxDraw.billboard(b, p, cam, 0, 12.0F, 0, 3.4F, s.seed, FxDraw.colA(0xB0B8C6, 0.85F * flash)));
    }

    /** Tornade : la trace s'allume au sol, puis l'entonnoir de vent file en tournant, nuee au sommet. */
    private void tornado(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay), len = s.radius, warn = Mth.clamp(t / d, 0.0F, 1.0F);
        Vector3f dir = clockVec(s.yaw);
        if (t < d) {
            float a = (0.15F + 0.35F * warn) * (0.7F + 0.3F * Mth.sin(t * 0.6F));
            out.submitCustomGeometry(ps, FxDraw.additive(CYC_WIND), (p, b) -> strip(b, p, dir, 0, len, 1.1F, 0.05F, FxDraw.col(CycloneEntity.WIND, a)));
            return;
        }
        float head = Math.min(len, (float) (1.0 + (t - d) * DungeonHazardEntity.LINE_STEP));
        float fade = Mth.clamp((s.life - t) / 8.0F, 0.0F, 1.0F) * Mth.clamp((len - head) / 3.0F + 0.15F, 0.0F, 1.0F);
        float hx = dir.x * head, hz = dir.z * head, wob = 0.3F * Mth.sin(t * 0.7F);
        out.submitCustomGeometry(ps, FxDraw.additive(CYC_WIND), (p, b) -> {
            windBands(b, p, hx + wob, hz, 0, 6.0F, 0.5F, 2.4F, 6, t * 0.12F, FxDraw.col(0xFFFFFF, 0.8F * fade));
            windBands(b, p, hx + wob * 0.5F, hz, 0, 5.5F, 0.35F, 2.0F, 5, -t * 0.09F, FxDraw.col(CycloneEntity.WIND, 0.45F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(CYC_CLOUD), (p, b) -> FxDraw.billboard(b, p, cam, hx, 6.2F, hz, 2.6F, t * 0.05F, FxDraw.colA(0xD0D6E0, 0.8F * fade)));
        out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.SMOKE), (p, b) -> FxDraw.ground(b, p, hx, 0.15F, hz, 2.4F, t * 0.2F, FxDraw.colA(0x606060, 0.5F * fade)));
    }

    /** Grele : le sol gele en cercle, des grelons tombent du ciel en continu. */
    private void hailField(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay), r = s.radius, open = FxDraw.ease(Mth.clamp(t / 10.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 14.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(CYC_HAIL), (p, b) -> FxDraw.ground(b, p, 0, 0.05F, 0, r * open, s.seed % 5, FxDraw.col(0xFFFFFF, (t < d ? 0.5F : 0.9F) * fade)));
        out.submitCustomGeometry(ps, FxDraw.translucent(CYC_HAILSTONE), (p, b) -> {
            for (int i = 0; i < 9; i++) {
                float ph = (t * 0.06F + i * 0.37F + (s.seed % 11) * 0.09F) % 1.0F;
                float a = i * 2.4F + s.seed, rr = r * 0.85F * ((i * 0.618F) % 1.0F);
                float y = 9.0F * (1.0F - ph);
                FxDraw.billboard(b, p, cam, Mth.cos(a) * rr, y, Mth.sin(a) * rr, 0.22F, t * 0.3F + i, FxDraw.colA(0xFFFFFF, fade * Mth.clamp(ph * 5, 0, 1)));
            }
        });
    }

    /** Onde de tonnerre : anneau de foudre qui crepite et s'elargit, mur electrique (a sauter). */
    private void thunderRing(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age;
        boolean visual = s.kind == DungeonHazardEntity.VISUAL;
        float d = Math.max(1, s.delay);
        float k = FxDraw.ease(Mth.clamp(t / d, 0.0F, 1.0F)), fade = t <= d ? 1.0F : Mth.clamp(1.0F - (t - d) / (visual ? 12.0F : 8.0F), 0.0F, 1.0F);
        if (fade <= 0) return;
        float r = Math.max(0.3F, s.radius * k);
        out.submitCustomGeometry(ps, FxDraw.additive(CYC_THUNDER), (p, b) -> FxDraw.ground(b, p, 0, 0.07F, 0, r * 1.1F, t * 0.15F, FxDraw.col(0xFFFFFF, 0.95F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) -> {
            FxDraw.cylinder(b, p, 0, 0, 0, r * 0.97F, 1.1F, Math.max(24, (int) (r * 6)), t * 0.07F, FxDraw.col(CycloneEntity.BOLT, 0.6F * fade));
            FxDraw.cylinder(b, p, 0, 0, 0, r * 0.93F, 0.5F, Math.max(24, (int) (r * 6)), -t * 0.1F, FxDraw.col(CycloneEntity.WHITE, 0.4F * fade));
        });
    }

    /** Impact des poings : etoile de foudre, anneau, nuage de poussiere. */
    private void stormImpact(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay), r = s.radius;
        if (t < d) {
            float warn = Mth.clamp(t / d, 0.0F, 1.0F);
            out.submitCustomGeometry(ps, FxDraw.additive(CYC_TARGET), (p, b) -> FxDraw.ground(b, p, 0, 0.05F, 0, r, t * 0.05F, FxDraw.col(CycloneEntity.BOLT, 0.35F + 0.55F * warn)));
            return;
        }
        float k = Mth.clamp((t - d) / 16.0F, 0.0F, 1.0F), flash = 1.0F - k;
        if (flash <= 0) return;
        out.submitCustomGeometry(ps, FxDraw.additive(CYC_HIT), (p, b) -> FxDraw.ground(b, p, 0, 0.06F, 0, r * (1.0F + 0.5F * k), s.seed % 7, FxDraw.col(0xFFFFFF, 0.95F * flash)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.BURST), (p, b) -> FxDraw.billboard(b, p, cam, 0, 1.2F, 0, r * (0.6F + 0.5F * k), s.seed, FxDraw.col(CycloneEntity.BOLT, 0.7F * flash)));
        out.submitCustomGeometry(ps, FxDraw.translucent(CYC_CLOUD), (p, b) -> FxDraw.billboard(b, p, cam, 0, 1.0F + k * 1.5F, 0, r * (0.6F + 0.6F * k), s.seed,
                FxDraw.colA(0xB8C0CC, 0.7F * flash)));
    }

    /** Mur du cyclone : bandes de vent qui tournent tout autour de l'arene, nuees qui orbitent a plusieurs hauteurs. */
    private void cycloneWall(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, fade = showFade(s, 24.0F, 20.0F), R = s.radius;
        if (fade <= 0) return;
        float h = Math.max(6.0F, R * 0.8F);
        out.submitCustomGeometry(ps, FxDraw.additive(CYC_WIND), (p, b) -> {
            windBands(b, p, 0, 0, 0, h, R * 0.96F, R * 1.05F, 5, t * 0.02F, FxDraw.col(0xFFFFFF, 0.55F * fade));
            windBands(b, p, 0, 0, 0, h * 0.9F, R * 0.9F, R, 4, -t * 0.015F, FxDraw.col(CycloneEntity.WIND, 0.35F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(CYC_CLOUD), (p, b) -> {
            int n = Math.max(6, (int) (R * 0.9F));
            for (int i = 0; i < n; i++) {
                for (int tier = 0; tier < 2; tier++) {
                    float a = i * Mth.TWO_PI / n + t * 0.012F * (tier == 0 ? 1 : 1.4F) + tier * 0.5F;
                    FxDraw.billboard(b, p, cam, Mth.cos(a) * R, 1.6F + tier * h * 0.55F, Mth.sin(a) * R, 1.6F + R * 0.08F, a * 3 + t * 0.01F,
                            FxDraw.colA(tier == 0 ? 0xA8B0BE : 0xD0D6E0, 0.6F * fade));
                }
            }
        });
    }

    /** Courants ascendants : trois colonnes de vent qui tournent autour de l'arene (angle = lacet + age * vitesse). */
    private void updrafts(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, fade = showFade(s, 20.0F, 14.0F), speed = s.delay / 100.0F;
        if (fade <= 0) return;
        for (int k = 0; k < 3; k++) {
            Vector3f d = clockVec(s.yaw + t * speed + k * 120.0F);
            float x = d.x * s.radius, z = d.z * s.radius;
            out.submitCustomGeometry(ps, FxDraw.additive(CYC_WIND), (p, b) -> {
                windBands(b, p, x, z, 0, 11.0F, CycloneEntity.DRAFT_R * 0.9F, CycloneEntity.DRAFT_R * 1.15F, 6, -t * 0.08F, FxDraw.col(0xFFFFFF, 0.55F * fade));
                windBands(b, p, x, z, 0, 11.0F, CycloneEntity.DRAFT_R * 0.6F, CycloneEntity.DRAFT_R * 0.8F, 5, t * 0.11F, FxDraw.col(CycloneEntity.WIND, 0.3F * fade));
            });
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
                FxDraw.ground(b, p, x, 0.08F, z, CycloneEntity.DRAFT_R * (1.1F + 0.1F * Mth.sin(t * 0.3F)), 0, FxDraw.col(CycloneEntity.WIND, 0.9F * fade));
                for (int i = 0; i < 4; i++) {
                    float y = (t * 0.25F + i * 2.75F) % 11.0F;
                    FxDraw.ground(b, p, x, y, z, CycloneEntity.DRAFT_R * (0.7F + 0.06F * i), t * 0.1F, FxDraw.col(0xFFFFFF, 0.35F * fade * Mth.clamp((11 - y) / 3, 0, 1)));
                }
            });
        }
    }

    /** Entonnoir de vent autour de la queue du cyclone (dessine par le rendu du boss, repere de l'entite, non tourne). */
    public static void cycloneFunnel(float age, float scale, PoseStack ps, SubmitNodeCollector out) {
        float k = scale / 16.0F, h = 40 * k;
        out.submitCustomGeometry(ps, FxDraw.additive(CYC_WIND), (p, b) -> {
            windBands(b, p, 0, 0, 2 * k, h, 5 * k, 19 * k, 6, age * 0.09F, FxDraw.col(0xFFFFFF, 0.5F));
            windBands(b, p, 0, 0, 0, h * 0.9F, 3 * k, 14 * k, 5, -age * 0.13F, FxDraw.col(CycloneEntity.WIND, 0.35F));
        });
    }

    /** L'oeil est frappe : il se plisse dans un eclair blanc, anneau de foudre a sa hauteur. */
    private void eyeStruck(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float k = Mth.clamp(s.age / Math.max(1, s.life), 0.0F, 1.0F), flash = 1.0F - k;
        float y = CycloneEntity.LIFT + CycloneEntity.EYE_Y;
        out.submitCustomGeometry(ps, FxDraw.additive(CYC_EYE), (p, b) -> FxDraw.billboard(b, p, cam, 0, y, 0, 1.2F + 1.6F * k, k * 2, FxDraw.col(0xFFFFFF, 0.9F * flash)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.BURST), (p, b) -> FxDraw.billboard(b, p, cam, 0, y, 0, 2.0F + 2.0F * k, s.seed, FxDraw.col(CycloneEntity.BOLT, 0.8F * flash)));
    }

    /** L'oeil souffle : anneau de vent horizontal a sa hauteur qui s'elargit. */
    private void eyeBlow(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, k = FxDraw.ease(Mth.clamp(t / Math.max(1, s.life), 0.0F, 1.0F)), fade = 1.0F - k;
        float y = CycloneEntity.LIFT + CycloneEntity.EYE_Y - 0.4F, r = 1.0F + s.radius * k;
        out.submitCustomGeometry(ps, FxDraw.additive(CYC_GUST), (p, b) -> {
            for (int i = 0; i < 6; i++) groundTo(b, p, 0, y - 0.5F + (i % 2) * 0.6F, 0, clockVec(i * 60.0F + t * 2), r, FxDraw.col(0xFFFFFF, 0.6F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) -> FxDraw.cylinder(b, p, 0, y - 1.0F, 0, r * 0.95F, 2.0F, 28, t * 0.1F, FxDraw.col(CycloneEntity.WIND, 0.6F * fade)));
    }

    /** Il s'ecrase au sol : etoile de foudre, nuees qui roulent, anneau. */
    private void stormFall(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, k = Mth.clamp(t / Math.max(1, s.life), 0.0F, 1.0F), flash = 1.0F - k;
        out.submitCustomGeometry(ps, FxDraw.additive(CYC_FORK), (p, b) -> FxDraw.ground(b, p, 0, 0.06F, 0, s.radius * 1.6F, s.seed % 5, FxDraw.col(0xFFFFFF, 0.95F * flash)));
        out.submitCustomGeometry(ps, FxDraw.translucent(CYC_CLOUD), (p, b) -> {
            for (int i = 0; i < 6; i++) {
                float a = i * Mth.TWO_PI / 6, rr = s.radius * (0.5F + 0.9F * k);
                FxDraw.billboard(b, p, cam, Mth.cos(a) * rr, 0.8F + k, Mth.sin(a) * rr, 1.4F + k, a + t * 0.02F, FxDraw.colA(0xB8C0CC, 0.8F * flash));
            }
        });
    }


    // ============================================================================================== Le Coeur du Silence

    /** Main de pierre : cible sarcelle, puis le sol se fend sous la main, poussiere de pierre. */
    private void silSlam(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay), r = s.radius, warn = Mth.clamp(t / d, 0.0F, 1.0F);
        if (t < d) {
            float blink = 0.6F + 0.4F * Mth.sin(t * (0.5F + warn));
            out.submitCustomGeometry(ps, FxDraw.additive(SIL_TARGET), (p, b) -> FxDraw.ground(b, p, 0, 0.05F, 0, r * (1.25F - 0.25F * warn), t * 0.04F,
                    FxDraw.col(SilenceEntity.TEAL, (0.3F + 0.55F * warn) * blink)));
            return;
        }
        float k = Mth.clamp((t - d) / 20.0F, 0.0F, 1.0F), flash = 1.0F - k;
        if (flash <= 0) return;
        out.submitCustomGeometry(ps, FxDraw.additive(SIL_CRACK), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.06F, 0, r * 1.35F, s.seed % 6, FxDraw.col(SilenceEntity.WHITE, 0.95F * flash));
            FxDraw.ground(b, p, 0, 0.07F, 0, r * 1.0F, s.seed % 6 + 1.1F, FxDraw.col(SilenceEntity.TEAL, 0.6F * flash));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(SIL_WAVE), (p, b) -> FxDraw.ground(b, p, 0, 0.08F, 0, r * (0.5F + 1.2F * FxDraw.ease(k)), 0,
                FxDraw.col(SilenceEntity.TEAL, 0.8F * flash)));
        out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.SMOKE), (p, b) -> FxDraw.billboard(b, p, cam, 0, 0.6F + k, 0, r * (0.5F + 0.5F * k), s.seed,
                FxDraw.colA(0x8A8E88, 0.55F * flash)));
    }

    /** Cri muet : un cone ou l'air se plisse (arcs de rides qui s'eloignent, a trois hauteurs). */
    private void silScream(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = Math.max(1, s.delay), r = s.radius, warn = Mth.clamp(t / d, 0.0F, 1.0F);
        Vector3f dir = clockVec(s.yaw);
        if (t < d) {
            float blink = 0.6F + 0.4F * Mth.sin(t * (0.4F + warn * 1.4F));
            out.submitCustomGeometry(ps, FxDraw.additive(SIL_SCREAM), (p, b) -> groundTo(b, p, 0, 0.05F, 0, dir, r, FxDraw.col(SilenceEntity.TEAL, (0.1F + 0.3F * warn) * blink)));
            return;
        }
        float k = Mth.clamp((t - d) / 20.0F, 0.0F, 1.0F), flash = 1.0F - k * k;
        if (flash <= 0) return;
        float grow = 0.45F + 0.7F * FxDraw.ease(Math.min(1.0F, k * 1.6F));
        out.submitCustomGeometry(ps, FxDraw.additive(SIL_SCREAM), (p, b) -> {
            groundTo(b, p, 0, 0.2F, 0, dir, r * grow, FxDraw.col(SilenceEntity.WHITE, 0.85F * flash));
            groundTo(b, p, 0, 1.4F, 0, dir, r * grow * 0.92F, FxDraw.col(SilenceEntity.TEAL, 0.55F * flash));
            groundTo(b, p, 0, 2.6F, 0, dir, r * grow * 0.8F, FxDraw.col(SilenceEntity.TEAL, 0.35F * flash));
            groundTo(b, p, 0, 3.6F, 0, dir, r * grow * 0.65F, FxDraw.col(SilenceEntity.TEAL, 0.2F * flash));
        });
    }

    /** Onde d'echo (ou battement du coeur, plus large et plus haute) : anneau qui s'elargit, voile vertical (a sauter). */
    private void silEcho(State s, PoseStack ps, SubmitNodeCollector out, boolean beat) {
        float t = s.age, d = Math.max(1, s.delay);
        boolean visual = s.kind == DungeonHazardEntity.VISUAL;
        float k = FxDraw.ease(Mth.clamp(t / d, 0.0F, 1.0F)), fade = t <= d ? 1.0F : Mth.clamp(1.0F - (t - d) / (visual ? 12.0F : 8.0F), 0.0F, 1.0F);
        if (fade <= 0) return;
        float r = Math.max(0.3F, s.radius * k), h = beat ? 1.3F : 0.9F;
        int col = beat ? SilenceEntity.TEAL : SilenceEntity.WHITE;
        out.submitCustomGeometry(ps, FxDraw.additive(SIL_WAVE), (p, b) -> FxDraw.ground(b, p, 0, 0.07F, 0, r * 1.08F, t * 0.05F, FxDraw.col(col, 0.95F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(SIL_WALL), (p, b) -> FxDraw.cylinder(b, p, 0, 0, 0, r * 0.96F, h, Math.max(24, (int) (r * 6)), t * 0.02F,
                FxDraw.col(SilenceEntity.TEAL, (beat ? 0.75F : 0.55F) * fade)));
        if (t < 4 && !visual) out.submitCustomGeometry(ps, FxDraw.additive(SIL_HEART), (p, b) -> FxDraw.ground(b, p, 0, 0.1F, 0, 1.2F, 0,
                FxDraw.col(SilenceEntity.WHITE, 0.8F)));
    }

    /** Mains de la cite : la cible se fend, puis une main de pierre jaillit du sol, se dresse et retombe en poussiere. */
    private void silHand(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay), r = s.radius, warn = Mth.clamp(t / d, 0.0F, 1.0F);
        if (t < d) {
            float blink = 0.6F + 0.4F * Mth.sin(t * (0.5F + warn));
            out.submitCustomGeometry(ps, FxDraw.additive(SIL_TARGET), (p, b) -> FxDraw.ground(b, p, 0, 0.05F, 0, r * 1.3F, t * 0.05F,
                    FxDraw.col(SilenceEntity.TEAL, (0.3F + 0.5F * warn) * blink)));
            out.submitCustomGeometry(ps, FxDraw.additive(SIL_CRACK), (p, b) -> FxDraw.ground(b, p, 0, 0.06F, 0, r * (0.4F + 0.9F * warn), s.seed % 6,
                    FxDraw.col(SilenceEntity.TEAL, 0.6F * warn)));
            return;
        }
        float since = t - d, rise = FxDraw.ease(Mth.clamp(since / 5.0F, 0.0F, 1.0F)), sink = Mth.clamp((s.life - t) / 8.0F, 0.0F, 1.0F);
        float h = 3.6F, y0 = -h + h * rise * (0.25F + 0.75F * sink) + 0.05F;
        float tilt = ((s.seed % 5) - 2) * 0.15F;
        out.submitCustomGeometry(ps, FxDraw.translucent(SIL_HAND), (p, b) -> upright(b, p, cam, 0, y0, 0, h, 0.9F, tilt, FxDraw.colA(0xFFFFFF, 0.97F)));
        float flash = Mth.clamp(1.0F - since / 14.0F, 0.0F, 1.0F);
        if (flash > 0) {
            out.submitCustomGeometry(ps, FxDraw.additive(SIL_CRACK), (p, b) -> FxDraw.ground(b, p, 0, 0.06F, 0, r * 1.3F, s.seed % 6, FxDraw.col(SilenceEntity.WHITE, 0.9F * flash)));
            out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.SMOKE), (p, b) -> FxDraw.billboard(b, p, cam, 0, 0.4F + since * 0.05F, 0, r * 0.9F, s.seed,
                    FxDraw.colA(0x8A8E88, 0.6F * flash)));
        }
    }

    /** Chape de silence : une grande cloche de bronze tombe du plafond, se pose et s'enfonce ; le sol reste etouffe. */
    private void silBell(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay), r = s.radius, fall = Mth.clamp(t / d, 0.0F, 1.0F);
        float fade = Mth.clamp((s.life - t) / 16.0F, 0.0F, 1.0F), open = FxDraw.ease(Mth.clamp(t / 10.0F, 0.0F, 1.0F));
        out.submitCustomGeometry(ps, FxDraw.additive(SIL_HUSH), (p, b) -> FxDraw.ground(b, p, 0, 0.05F, 0, r * open, t * 0.01F,
                FxDraw.col(SilenceEntity.TEAL, (t < d ? 0.35F + 0.4F * fall : 0.8F) * fade)));
        float after = t - d;
        if (after < 18) {
            float y = t < d ? 10.0F * (1.0F - fall * fall) : -2.6F * Mth.clamp(after / 18.0F, 0.0F, 1.0F) * Mth.clamp(after / 18.0F, 0.0F, 1.0F);
            float a = t < d ? Mth.clamp(t / 4.0F, 0.0F, 1.0F) : 1.0F - Mth.clamp((after - 8) / 10.0F, 0.0F, 1.0F);
            out.submitCustomGeometry(ps, FxDraw.translucent(SIL_BELL), (p, b) -> upright(b, p, cam, 0, y, 0, r * 0.95F, r * 0.55F, 0, FxDraw.colA(0xFFFFFF, 0.95F * a)));
        }
        if (after >= 0 && after < 12) out.submitCustomGeometry(ps, FxDraw.additive(SIL_WAVE), (p, b) -> FxDraw.ground(b, p, 0, 0.08F, 0,
                r * (0.8F + 0.8F * after / 12.0F), 0, FxDraw.col(SilenceEntity.WHITE, 0.9F * (1 - after / 12.0F))));
    }

    /** Arc de mur d'echo (angles du lacet), du sol a h, texture qui defile. */
    private static void wallArc(com.mojang.blaze3d.vertex.VertexConsumer b, PoseStack.Pose p, float R, float h, float a0, float a1, float uOff, int col) {
        int segs = Math.max(6, (int) (Math.abs(a1 - a0) * Mth.DEG_TO_RAD * R / 0.8F));
        float uLen = Math.abs(a1 - a0) * Mth.DEG_TO_RAD * R / 6.0F;
        for (int i = 0; i < segs; i++) {
            float aa = a0 + (a1 - a0) * i / segs, ab = a0 + (a1 - a0) * (i + 1) / segs;
            Vector3f v0 = clockVec(aa), v1 = clockVec(ab);
            float u0 = uOff + uLen * i / segs, u1 = uOff + uLen * (i + 1) / segs;
            FxDraw.quad(b, p, new Vector3f(v0.x * R, 0, v0.z * R), new Vector3f(v1.x * R, 0, v1.z * R), new Vector3f(v1.x * R, h, v1.z * R),
                    new Vector3f(v0.x * R, h, v0.z * R), u0, 0, u1, 1, col);
        }
    }

    /** Instant ou le battement (onde de PULSE ticks, PULSE_RUN ticks pour aller du coeur au bord) passe au rayon R. */
    private static float sinceBeat(float age, float R) {
        float run = 24.0F, ph = age % SilenceEntity.PULSE, pass = run * R / (SilenceEntity.OUT_R + 1);
        float dt = ph - pass;
        return dt < 0 ? dt + SilenceEntity.PULSE : dt;
    }

    /** Mur d'echo circulaire, invisible : le battement le revele un instant ; il luit aussi quand on s'en approche. Breche
     *  (lacet) marquee par deux montants. */
    private void silWall(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, fade = showFade(s, 10.0F, 14.0F), R = s.radius, gap = SilenceEntity.GAP;
        if (fade <= 0) return;
        float dt = sinceBeat(t, R);
        float reveal = Math.max((float) Math.exp(-dt / 7.0F), t < 30 ? 1.0F - t / 30.0F : 0.0F);
        float near = 0.0F;
        net.minecraft.client.player.LocalPlayer pl = net.minecraft.client.Minecraft.getInstance().player;
        if (pl != null && !pl.isSpectator()) {
            double r = Math.hypot(pl.getX() - s.x, pl.getZ() - s.z);
            near = (float) Mth.clamp(1.0 - Math.abs(r - R) / 3.0, 0.0, 1.0);
        }
        float a = (0.04F + 0.9F * reveal + 0.4F * near) * fade;
        float h = 3.6F, g0 = s.yaw + gap, g1 = s.yaw + 360.0F - gap;
        out.submitCustomGeometry(ps, FxDraw.additive(SIL_WALL), (p, b) -> {
            wallArc(b, p, R, h, g0, g1, t * 0.004F, FxDraw.col(SilenceEntity.TEAL, Math.min(1.0F, a)));
            wallArc(b, p, R - 0.05F, h * 0.6F, g0, g1, -t * 0.006F, FxDraw.col(SilenceEntity.WHITE, Math.min(1.0F, a * 0.5F)));
        });
        float post = (0.15F + 0.85F * reveal) * fade;
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            for (float e : new float[]{g0, g1}) {
                Vector3f v = clockVec(e);
                FxDraw.quad(b, p, new Vector3f(v.x * R - 0.35F, 0, v.z * R), new Vector3f(v.x * R + 0.35F, 0, v.z * R), new Vector3f(v.x * R + 0.35F, h + 0.6F, v.z * R),
                        new Vector3f(v.x * R - 0.35F, h + 0.6F, v.z * R), 0, 0, 1, 1, FxDraw.col(SilenceEntity.WHITE, post));
                FxDraw.quad(b, p, new Vector3f(v.x * R, 0, v.z * R - 0.35F), new Vector3f(v.x * R, 0, v.z * R + 0.35F), new Vector3f(v.x * R, h + 0.6F, v.z * R + 0.35F),
                        new Vector3f(v.x * R, h + 0.6F, v.z * R - 0.35F), 0, 0, 1, 1, FxDraw.col(SilenceEntity.WHITE, post));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.04F, 0, R + 0.2F, 0, FxDraw.col(SilenceEntity.TEAL, 0.12F * fade + 0.3F * reveal * fade)));
    }

    /** Le battement du coeur : une onde part du centre toutes les PULSE ticks et court jusqu'au bord du labyrinthe. */
    private void silPulse(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, fade = showFade(s, 10.0F, 14.0F), ph = t % SilenceEntity.PULSE, run = 24.0F;
        if (fade <= 0 || ph > run + 4) return;
        float k = Mth.clamp(ph / run, 0.0F, 1.0F), r = 0.8F + s.radius * k, a = (1.0F - k * 0.6F) * fade * Mth.clamp((run + 4 - ph) / 4.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(SIL_WAVE), (p, b) -> FxDraw.ground(b, p, 0, 0.09F, 0, r, 0, FxDraw.col(SilenceEntity.WHITE, 0.85F * a)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) -> FxDraw.cylinder(b, p, 0, 0, 0, r * 0.97F, 0.6F, Math.max(24, (int) (r * 6)), 0,
                FxDraw.col(SilenceEntity.TEAL, 0.45F * a)));
        if (ph < 6) out.submitCustomGeometry(ps, FxDraw.additive(SIL_HEART), (p, b) -> FxDraw.ground(b, p, 0, 0.1F, 0, 2.0F, 0, FxDraw.col(SilenceEntity.WHITE, 0.7F * (1 - ph / 6))));
    }

    /** Mur touche : un pan du mur s'allume autour du point touche et s'eteint. */
    private void silTouch(State s, PoseStack ps, SubmitNodeCollector out) {
        float k = Mth.clamp(s.age / Math.max(1, s.life), 0.0F, 1.0F), flash = 1.0F - k;
        float R = s.radius, span = 26.0F + 10.0F * k;
        // le hazard est pose au point touche : on se replace au centre du mur
        Vector3f c = clockVec(s.yaw);
        out.submitCustomGeometry(ps, FxDraw.additive(SIL_WALL), (p, b) -> {
            p = p.copy();
            p.translate(-c.x * R, 0, -c.z * R);
            wallArc(b, p, R, 3.6F, s.yaw - span, s.yaw + span, s.age * 0.01F, FxDraw.col(SilenceEntity.WHITE, 0.95F * flash));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(SIL_WAVE), (p, b) -> FxDraw.ground(b, p, 0, 0.08F, 0, 0.6F + 2.4F * k, 0, FxDraw.col(SilenceEntity.TEAL, 0.9F * flash)));
    }

    /** Eclat du coeur : losange de lumiere a hauteur de poitrine (plus bas quand elle est agenouillee). */
    private void silHeart(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float k = Mth.clamp(s.age / Math.max(1, s.life), 0.0F, 1.0F), flash = 1.0F - k;
        float y = s.radius >= 2 ? 2.4F : 3.4F, z = 0.0F;
        out.submitCustomGeometry(ps, FxDraw.additive(SIL_HEART), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, y, z, 0.8F + s.radius * (0.6F + 0.8F * k), k * 0.6F, FxDraw.col(SilenceEntity.WHITE, 0.95F * flash));
            FxDraw.billboard(b, p, cam, 0, y, z, 1.6F + s.radius * 1.4F * k, 0.4F, FxDraw.col(SilenceEntity.TEAL, 0.6F * flash));
        });
    }

    /** Le labyrinthe s'effondre : les murs tombent en anneaux de poussiere, felures au centre. */
    private void silFall(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, k = Mth.clamp(t / Math.max(1, s.life), 0.0F, 1.0F), flash = 1.0F - k;
        out.submitCustomGeometry(ps, FxDraw.additive(SIL_CRACK), (p, b) -> FxDraw.ground(b, p, 0, 0.06F, 0, 5.0F, s.seed % 5, FxDraw.col(SilenceEntity.WHITE, 0.9F * flash)));
        out.submitCustomGeometry(ps, FxDraw.additive(SIL_WALL), (p, b) -> {
            for (float R : SilenceEntity.RINGS)
                FxDraw.cylinder(b, p, 0, 0, 0, R, 3.6F * (1.0F - FxDraw.ease(k)), Math.max(24, (int) (R * 5)), t * 0.02F, FxDraw.col(SilenceEntity.TEAL, 0.8F * flash));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(SIL_WAVE), (p, b) -> FxDraw.ground(b, p, 0, 0.08F, 0, 2 + s.radius * FxDraw.ease(k), 0, FxDraw.col(SilenceEntity.WHITE, 0.8F * flash)));
    }
}
