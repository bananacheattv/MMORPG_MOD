package com.mmorpg.config;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** Valeurs par defaut des monstres et boss (ecrites dans mobs.json au premier lancement). */
public final class DefaultMobs {
    /** A augmenter quand de nouveaux objets sont ajoutes au butin par defaut : ils sont fusionnes dans les mobs.json existants. */
    public static final int DROPS_VERSION = 3;
    /** A augmenter quand les biomes/poids d'apparition par defaut changent : ils remplacent ceux des mobs.json existants (monstres importes). */
    public static final int SPAWN_VERSION = 1;
    /** Version des vitesses par defaut (v1 : mobs plus lents que le sprint du joueur). */
    public static final int SPEED_VERSION = 1;
    /** Monstres et boss supprimes du mod (25/12/2026) : retires des mobs.json existants au chargement. */
    public static final java.util.Set<String> REMOVED = java.util.Set.of(
            "zombie_des_cryptes", "araignee_venimeuse", "bandit_arbaletrier", "gobelin", "loup_sombre", "squelette_maudit", "orc_guerrier",
            "elementaire_feu", "spectre_givre", "golem_cristal", "chevalier_neant", "roi_gobelin", "liche_ancienne", "seigneur_ignis", "titan_glace",
            "avatar_neant", "mousseux", "sanglier_ronce", "archer_sylvestre", "veilleur_champignon", "colosse_racine", "crapaud_venimeux",
            "limace_acide", "luciole_geante", "sorcier_roseaux", "hydre_marais", "osselet", "araignee_os", "garde_funeraire", "spectre_enchaine",
            "roi_cryptes", "renard_givre", "scarabee_polaire", "harpie_neiges", "golem_iceberg", "wyrm_boreal", "scorpion_cuivre", "momie_dunes",
            "hyene_cendree", "djinn_braises", "tortue_volcanique", "mite_astrale", "rodeur_vide", "oeil_chaos", "chevalier_fracture",
            "devoreur_etoiles", "fernling", "champion_gobelin", "voyageur_squelette", "sentinelle_hibou", "minotaure", "morghul",
            "gardien_citadelle", "seigneur_squelette");

    /**
     * Materiaux de butin que laissaient les monstres supprimes (quetes de collecte, recettes) : a attribuer aux prochains monstres
     * dans mobs.json (champ drops), sinon ces quetes ne peuvent pas etre terminees.
     */
    public static final java.util.Set<String> MONSTER_MATERIALS = java.util.Set.of(
            "oreille_gobelin", "ferraille_gobeline", "soie_araignee", "croc_loup", "fourrure_sombre", "griffe_loup", "os_maudit", "poussiere_ame",
            "fragment_ossuaire", "crane_maudit", "defense_orc", "acier_orc", "sang_orc", "noyau_flamme", "cendre_ardente", "eclat_givre",
            "voile_spectral", "cristal_arcanique", "gemme_brute", "essence_neant", "plaque_neant", "couronne_roi_gobelin", "phylactere_liche",
            "coeur_infernal", "coeur_glace_eternelle", "ichor_cryptes", "glande_venin", "insigne_bandit", "mousse_vivante", "defense_ronce",
            "plume_sylvestre", "chapeau_luisant", "noeud_racine", "peau_crapaud", "perle_acide", "lanterne_luciole", "roseau_enchante", "croc_hydre",
            "phalange_osselet", "patte_araignee", "ecusson_funeraire", "maillon_spectral", "joyau_cryptes", "queue_renard", "elytre_polaire",
            "plume_harpie", "noyau_glace", "ecaille_boreale", "dard_scorpion", "scarabee_or", "crin_cendre", "fumee_djinn", "carapace_volcanique",
            "poudre_astrale", "griffe_vide", "pupille_chaos", "plaque_fracturee", "coeur_etoile", "ecorce_ancienne", "seve_lumineuse",
            "coeur_racine", "mucus_acide", "venin_marais", "ecaille_hydre", "relique_funeraire", "couronne_cryptes", "fourrure_polaire",
            "carapace_givree", "croc_wyrm", "carapace_cuivre", "bandelette_ancienne", "braise_djinn", "eclat_astral", "poussiere_etoile",
            "eclat_fracture");

    private DefaultMobs() {
    }

    private static MobConfig mob(int min, int max, double hp, double hpL, double atk, double atkL, double defL, double speed, double scale) {
        MobConfig c = new MobConfig();
        c.minLevel = min;
        c.maxLevel = max;
        c.baseHealth = hp;
        c.healthPerLevel = hpL;
        c.baseAttack = atk;
        c.attackPerLevel = atkL;
        c.defensePerLevel = defL;
        c.speed = speed;
        c.scale = scale;
        c.dropsVersion = DROPS_VERSION;
        c.spawnVersion = SPAWN_VERSION;
        c.speedVersion = SPEED_VERSION;
        return c;
    }

    private static void spawn(MobConfig c, int weight, int minG, int maxG, boolean dark, List<String> dims, String... biomes) {
        c.spawn.weight = weight;
        c.spawn.minGroup = minG;
        c.spawn.maxGroup = maxG;
        c.spawn.darkOnly = dark;
        c.spawn.dimensions = new ArrayList<>(dims);
        c.spawn.biomes = new ArrayList<>(List.of(biomes));
    }

    private static void drop(MobConfig c, String item, double chance, int min, int max) {
        c.drops.add(new MobConfig.Drop(item.contains(":") ? item : "mmorpg:" + item, chance, min, max));
    }

    private static MobConfig boss(int level, double hp, double hpL, double atk, double atkL, double defL, double speed, double scale) {
        MobConfig c = mob(level, level, hp, hpL, atk, atkL, defL, speed, scale);
        c.boss = true;
        c.xpMultiplier = 25;
        c.spawn.enabled = false;
        return c;
    }

    /** Aucun monstre ni boss par defaut : les monstres du mod ont ete supprimes ; les aides ci-dessus servent aux prochains. */
    public static Map<String, MobConfig> create() {
        Map<String, MobConfig> m = new LinkedHashMap<>();
        // Matriastre, la Mere-Couvee : boss de la famille du Pallastre (renforts : Scolastre, Bourdastre, Ailestre)
        MobConfig mere = boss(30, 2200, 300, 18, 4.0, 2.8, 0.2, 1.0);
        mere.displayName = "Matriastre, la Mère-Couvée";
        drop(mere, "perle_acide", 1.0, 1, 2);
        drop(mere, "mucus_acide", 1.0, 2, 4);
        drop(mere, "glande_venin", 0.6, 1, 2);
        drop(mere, "venin_marais", 0.5, 1, 2);
        drop(mere, "piece_or", 1.0, 30, 60);
        drop(mere, "pierre_amelioration", 1.0, 2, 4);
        mere.abilities.put("leashRadius", 16.0);
        m.put("matriastre", mere);
        // Chef de guerre gobelin : boss de la famille des gobelins (renforts : cogneur, surineur, archer, chaman, artificier)
        MobConfig chef = boss(28, 2400, 300, 20, 4.2, 3.0, 0.24, 1.0);
        chef.displayName = "Gorbag, Chef de guerre gobelin";
        drop(chef, "couronne_roi_gobelin", 0.35, 1, 1);
        drop(chef, "ferraille_gobeline", 1.0, 3, 6);
        drop(chef, "oreille_gobelin", 1.0, 2, 4);
        drop(chef, "piece_or", 1.0, 30, 60);
        drop(chef, "pierre_amelioration", 1.0, 2, 4);
        chef.abilities.put("leashRadius", 16.0);
        m.put("gobelin_chef_de_guerre", chef);
        // Pharaos, le Roi des Sables : boss de la famille des squelettes du desert (renforts : Chacalos, Sablarcos, Scorpios, Embaumos)
        MobConfig roi = boss(32, 2400, 320, 19, 4.2, 3.0, 0.22, 1.0);
        roi.displayName = "Pharaos, le Roi des Sables";
        drop(roi, "crane_maudit", 1.0, 1, 2);
        drop(roi, "os_maudit", 1.0, 2, 4);
        drop(roi, "poussiere_ame", 1.0, 2, 4);
        drop(roi, "fragment_ossuaire", 0.6, 1, 2);
        drop(roi, "piece_or", 1.0, 35, 70);
        drop(roi, "pierre_amelioration", 1.0, 2, 4);
        roi.abilities.put("leashRadius", 16.0);
        m.put("pharaos", roi);
        // Volcarion, le Coeur du Volcan : boss de la famille de feu (renforts : Djinnar, Molossard, Serpyre, Corbrase)
        MobConfig volcan = boss(34, 2600, 340, 21, 4.4, 3.2, 0.22, 1.0);
        volcan.displayName = "Volcarion, le Cœur du Volcan";
        drop(volcan, "coeur_infernal", 0.35, 1, 1);
        drop(volcan, "noyau_flamme", 1.0, 1, 2);
        drop(volcan, "cendre_ardente", 1.0, 2, 4);
        drop(volcan, "braise_djinn", 0.6, 1, 2);
        drop(volcan, "carapace_volcanique", 0.6, 1, 2);
        drop(volcan, "piece_or", 1.0, 35, 70);
        drop(volcan, "pierre_amelioration", 1.0, 2, 4);
        volcan.abilities.put("leashRadius", 16.0);
        m.put("volcarion", volcan);
        // Borealis, le Mammouth des Glaces : boss de la famille des glaces (renforts : Cervigel, Yetigel, Oursigel, Hermigel, Harfangel)
        MobConfig mammouth = boss(30, 2500, 320, 20, 4.4, 3.4, 0.22, 1.0);
        mammouth.displayName = "Boréalis, le Mammouth des Glaces";
        drop(mammouth, "ecaille_boreale", 0.35, 1, 1);
        drop(mammouth, "noyau_glace", 1.0, 1, 2);
        drop(mammouth, "eclat_givre", 1.0, 2, 4);
        drop(mammouth, "carapace_givree", 0.6, 1, 2);
        drop(mammouth, "plume_harpie", 0.6, 1, 2);
        drop(mammouth, "piece_or", 1.0, 35, 70);
        drop(mammouth, "pierre_amelioration", 1.0, 2, 4);
        mammouth.abilities.put("leashRadius", 16.0);
        m.put("borealis", mammouth);
        // Nihilarque, l'Archonte du Neant : boss FINAL de la famille de l'End (egides, cristaux d'ancrage, coeur expose, derniere forme) (renforts : Dracith, Necrith, Golith, Javelith, Fendith)
        MobConfig archonte = boss(40, 4000, 400, 24, 5.0, 3.6, 0.23, 1.0);
        archonte.displayName = "Nihilarque, l'Archonte du Néant";
        drop(archonte, "coeur_etoile", 0.35, 1, 1);
        drop(archonte, "essence_neant", 1.0, 2, 4);
        drop(archonte, "plaque_neant", 1.0, 1, 3);
        drop(archonte, "pupille_chaos", 0.6, 1, 2);
        drop(archonte, "eclat_astral", 0.6, 1, 2);
        drop(archonte, "piece_or", 1.0, 40, 80);
        drop(archonte, "pierre_amelioration", 1.0, 2, 4);
        archonte.abilities.put("leashRadius", 18.0);
        m.put("nihilarque", archonte);
        // Geodrax, le Coeur de la Geode : boss de la Mine d'Amethyste (chant de la geode : cristaux resonnants a briser)
        MobConfig geode = boss(5, 1900, 240, 13, 3.4, 2.4, 0.24, 1.0);
        geode.displayName = "Géodrax, le Cœur de la Géode";
        drop(geode, "gemme_brute", 1.0, 2, 4);
        drop(geode, "cristal_arcanique", 0.5, 1, 2);
        drop(geode, "piece_or", 1.0, 20, 40);
        drop(geode, "pierre_amelioration", 1.0, 1, 3);
        geode.abilities.put("leashRadius", 16.0);
        m.put("geodrax", geode);
        // Morvran, le Capitaine Noye : boss du Galion des Brumes (appel des noyes : cloches de brume a briser)
        MobConfig capitaine = boss(15, 2200, 280, 17, 3.9, 2.8, 0.25, 1.0);
        capitaine.displayName = "Morvran, le Capitaine Noyé";
        drop(capitaine, "cristal_arcanique", 0.7, 1, 2);
        drop(capitaine, "piece_or", 1.0, 30, 60);
        drop(capitaine, "pierre_amelioration", 1.0, 2, 4);
        capitaine.abilities.put("leashRadius", 16.0);
        m.put("morvran", capitaine);
        // Mycorhize, le Coeur du Mycelium : boss de la Grotte Mycelienne (floraison : bulbes a spores a briser)
        MobConfig mycelium = boss(20, 2300, 290, 18, 4.0, 2.9, 0.23, 1.0);
        mycelium.displayName = "Mycorhize, le Cœur du Mycélium";
        drop(mycelium, "cristal_arcanique", 0.7, 1, 2);
        drop(mycelium, "piece_or", 1.0, 32, 64);
        drop(mycelium, "pierre_amelioration", 1.0, 2, 4);
        mycelium.abilities.put("leashRadius", 16.0);
        m.put("mycorhize", mycelium);
        // Ronceraine, la Reine des Ronces : boss des Jardins Suspendus (communion solaire : lys solaires a briser)
        MobConfig reine = boss(25, 2500, 310, 19, 4.1, 3.0, 0.25, 1.0);
        reine.displayName = "Ronceraine, la Reine des Ronces";
        drop(reine, "cristal_arcanique", 0.75, 1, 2);
        drop(reine, "piece_or", 1.0, 36, 70);
        drop(reine, "pierre_amelioration", 1.0, 2, 4);
        reine.abilities.put("leashRadius", 17.0);
        m.put("ronceraine", reine);
        // Vesperal, l'Organiste des Morts : boss des Catacombes (requiem : tuyaux d'orgue a briser pendant qu'ils chantent)
        MobConfig organiste = boss(35, 2800, 340, 21, 4.3, 3.2, 0.24, 1.0);
        organiste.displayName = "Vespéral, l'Organiste des Morts";
        drop(organiste, "cristal_arcanique", 0.8, 1, 2);
        drop(organiste, "piece_or", 1.0, 40, 76);
        drop(organiste, "pierre_amelioration", 1.0, 2, 4);
        organiste.abilities.put("leashRadius", 17.0);
        m.put("vesperal", organiste);
        // Fornax, le Colosse des Profondeurs : boss de la Forge des Profondeurs (forge : enclumes runiques a briser quand elles rougissent)
        MobConfig colosse = boss(40, 3000, 360, 22, 4.4, 3.4, 0.22, 1.0);
        colosse.displayName = "Fornax, le Colosse des Profondeurs";
        drop(colosse, "cristal_arcanique", 0.8, 1, 2);
        drop(colosse, "piece_or", 1.0, 44, 82);
        drop(colosse, "pierre_amelioration", 1.0, 2, 5);
        colosse.abilities.put("leashRadius", 17.0);
        m.put("fornax", colosse);
        // Ysolde, la Comtesse des Soupirs : boss du Manoir des Soupirs (bal des spectres : trouver la vraie parmi ses doubles)
        MobConfig comtesse = boss(45, 3200, 380, 23, 4.5, 3.4, 0.26, 1.0);
        comtesse.displayName = "Ysolde, la Comtesse des Soupirs";
        drop(comtesse, "cristal_arcanique", 0.85, 1, 2);
        drop(comtesse, "piece_or", 1.0, 48, 88);
        drop(comtesse, "pierre_amelioration", 1.0, 2, 5);
        comtesse.abilities.put("leashRadius", 17.0);
        m.put("ysolde", comtesse);
        // Jadeon, l'Empereur de Jade : boss du Temple de Jade (le Regard : frapper le sceau dans son dos sans bouger sous son regard)
        MobConfig empereur = boss(50, 3500, 420, 25, 5.0, 3.6, 0.24, 1.0);
        empereur.displayName = "Jadéon, l'Empereur de Jade";
        drop(empereur, "cristal_arcanique", 0.9, 1, 2);
        drop(empereur, "piece_or", 1.0, 52, 96);
        drop(empereur, "pierre_amelioration", 1.0, 3, 6);
        empereur.abilities.put("leashRadius", 18.0);
        m.put("jadeon", empereur);
        // Alchimere, l'Experience Reussie : boss du Laboratoire Corrompu (neutralisation : frapper enduit du reactif oppose a son pH)
        MobConfig homoncule = boss(55, 3800, 460, 27, 5.5, 3.6, 0.25, 1.0);
        homoncule.displayName = "Alchimère, l'Expérience Réussie";
        drop(homoncule, "cristal_arcanique", 0.9, 1, 2);
        drop(homoncule, "piece_or", 1.0, 56, 104);
        drop(homoncule, "pierre_amelioration", 1.0, 3, 7);
        homoncule.abilities.put("leashRadius", 18.0);
        m.put("alchimere", homoncule);
        // Thalassar, le Leviathan Englouti : boss du Temple Englouti (abysses : renvoyer ses bulles d'abysse en les frappant)
        MobConfig leviathan = boss(65, 4100, 480, 29, 5.7, 3.8, 0.27, 1.0);
        leviathan.displayName = "Thalassar, le Léviathan Englouti";
        drop(leviathan, "cristal_arcanique", 0.9, 1, 2);
        drop(leviathan, "piece_or", 1.0, 60, 112);
        drop(leviathan, "pierre_amelioration", 1.0, 3, 7);
        leviathan.abilities.put("leashRadius", 18.0);
        m.put("thalassar", leviathan);
        // Palimpseste, le Grimoire Devoreur : boss de la Bibliotheque Arcanique (enigme : se tenir sur le sceau qu'il montre)
        MobConfig grimoire = boss(70, 4400, 510, 31, 6.0, 3.9, 0.26, 1.0);
        grimoire.displayName = "Palimpseste, le Grimoire Dévoreur";
        drop(grimoire, "cristal_arcanique", 0.95, 1, 2);
        drop(grimoire, "piece_or", 1.0, 64, 118);
        drop(grimoire, "pierre_amelioration", 1.0, 3, 8);
        grimoire.abilities.put("leashRadius", 18.0);
        m.put("palimpseste", grimoire);
        // Invictus, le Champion Eternel : boss du Colisee des Champions (les jeux : esquiver ses epreuves pour retourner la foule)
        MobConfig champion = boss(75, 4700, 540, 33, 6.2, 4.0, 0.27, 1.0);
        champion.displayName = "Invictus, le Champion Éternel";
        drop(champion, "cristal_arcanique", 0.95, 1, 2);
        drop(champion, "piece_or", 1.0, 68, 124);
        drop(champion, "pierre_amelioration", 1.0, 4, 8);
        champion.abilities.put("leashRadius", 18.0);
        m.put("invictus", champion);
        // Le Grand Cadran : boss de la Tour de l'Horloge (l'heure juste : trainer les aiguilles du sol jusqu'a l'heure de son cadran)
        MobConfig cadran = boss(85, 5200, 600, 36, 6.2, 4.0, 0.25, 1.0);
        cadran.displayName = "Le Grand Cadran";
        drop(cadran, "cristal_arcanique", 0.95, 1, 2);
        drop(cadran, "piece_or", 1.0, 76, 140);
        drop(cadran, "pierre_amelioration", 1.0, 4, 9);
        cadran.abilities.put("leashRadius", 20.0);
        m.put("cadran", cadran);
        // L'Oeil du Cyclone : boss du Temple des Tempetes (l'oeil du cyclone : monter par les courants ascendants frapper son oeil)
        MobConfig cyclone = boss(90, 5600, 640, 38, 6.6, 4.0, 0.25, 1.0);
        cyclone.displayName = "L'Œil du Cyclone";
        drop(cyclone, "cristal_arcanique", 0.95, 1, 2);
        drop(cyclone, "piece_or", 1.0, 80, 150);
        drop(cyclone, "pierre_amelioration", 1.0, 4, 10);
        cyclone.abilities.put("leashRadius", 22.0);
        m.put("cyclone", cyclone);
        // Le Coeur du Silence : boss de la Cite du Silence (le labyrinthe d'echos : trouver les breches des murs invisibles, frapper son coeur)
        MobConfig silence = boss(95, 6000, 680, 40, 6.0, 4.0, 0.24, 1.0);
        silence.displayName = "Le Cœur du Silence";
        drop(silence, "cristal_arcanique", 0.95, 1, 2);
        drop(silence, "poussiere_ame", 0.9, 1, 3);
        drop(silence, "piece_or", 1.0, 84, 160);
        drop(silence, "pierre_amelioration", 1.0, 5, 10);
        silence.abilities.put("leashRadius", 22.0);
        m.put("silence", silence);
        DungeonMobConfigs.add(m);                               // mobs exclusifs des donjons
        return m;
    }
}
