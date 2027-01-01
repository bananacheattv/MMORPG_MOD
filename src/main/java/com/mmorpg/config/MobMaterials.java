package com.mmorpg.config;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Quels monstres laissent quel materiau d'artisanat. Chaque ingredient de la forge doit avoir une source, a un niveau proche
 * de la premiere recette qui l'utilise ; chaque monstre laisse au moins un materiau. Les chances s'ajoutent au butin de
 * {@link DefaultMobs} et {@link DungeonMobConfigs} sans remplacer ce qui y est deja. Rappel : dans un donjon, le butin des
 * monstres est divise par dix (KillRewards), les coffres des salles restent la source principale.
 */
public final class MobMaterials {
    private MobMaterials() {
    }

    /** materiau, chance, monstres. */
    private static final Object[] TABLE = {
            // ---- debuts (niveaux 1 a 10) : gobelins, mine d'amethyste, crypte gobeline
            "poussiere_ame", 0.35, "gobelin_chaman lanterneux chandeleur",
            "ecorce_ancienne", 0.4, "gobelin_cogneur picassier",
            "fourrure_sombre", 0.4, "gobelin_surineur chauvelame cristalope truffard",
            "croc_loup", 0.35, "gobelin_surineur chauvelame lionjade",
            "soie_araignee", 0.4, "gobelin_archer lanterneux filandre vidaraigne tisselaine",
            "lanterne_luciole", 0.25, "lanterneux lampion",
            "plume_sylvestre", 0.35, "gobelin_archer goelande libellame",
            "defense_ronce", 0.35, "cristalope",
            "crin_cendre", 0.35, "cristalope diablotin sagittaure",
            "griffe_loup", 0.35, "chauvelame drusier vulpenne fauvarene",
            "peau_crapaud", 0.35, "drusier sporgeon",
            "ecusson_funeraire", 0.3, "fossoyeur flagellant",
            "phalange_osselet", 0.4, "ratelier ossecolosse",
            "carapace_cuivre", 0.4, "malletier crabesque rouagier",
            "mousse_vivante", 0.4, "mousserain sporgeon",
            "noeud_racine", 0.3, "mousserain topiaire",
            "seve_lumineuse", 0.3, "mousserain sporelin fontainier mantaflore",
            "scarabee_or", 0.25, "malletier",
            "couronne_roi_gobelin", 0.12, "gobelin_chaman malletier",
            // ---- niveaux 15 a 30
            "roseau_enchante", 0.35, "noyeur sporelin",
            "insigne_bandit", 0.35, "mortier goelande brumelin",
            "sang_orc", 0.3, "gobelin_artificier mortier myrmillon taurebrase",
            "fumee_djinn", 0.3, "brumelin soufflet djinnar",
            "griffe_vide", 0.25, "filandre chimerat abymite",
            "venin_marais", 0.35, "morillon alambique",
            "patte_araignee", 0.35, "filandre vidaraigne",
            "croc_hydre", 0.3, "sporgeon tritonide",
            "chapeau_luisant", 0.35, "morillon sporelin",
            "elytre_polaire", 0.3, "libellame crabesque",
            "acier_orc", 0.3, "gobelin_cogneur picassier enclumier rivetier fondeur pendulier myrmillon retiaire",
            "defense_orc", 0.2, "gobelin_cogneur enclumier runegarde aquilin",
            "noyau_flamme", 0.25, "chandeleur soufflet fondeur balistar",
            "dard_scorpion", 0.35, "scorpios uraeus",
            "perle_acide", 0.2, "crabesque gelatide",
            // ---- niveaux 35 a 55
            "ichor_cryptes", 0.35, "chantre encensier homoncule cuvard",
            "voile_spectral", 0.3, "encensier chantre valseur cadrevif ameporteur",
            "maillon_spectral", 0.3, "flagellant geolier",
            "relique_funeraire", 0.3, "ushabti ossecolosse",
            "plume_harpie", 0.3, "gargouillard sphinxet horakhet harfangel coucoulame",
            "joyau_cryptes", 0.25, "gargouillard runegarde",
            "carapace_volcanique", 0.3, "magmasaure fondeur taurebrase",
            "phylactere_liche", 0.1, "necrith majordome lustrelle",
            "phylactere_liche", 0.5, "vesperal",
            "crane_maudit", 0.25, "embaumos ossecolosse",
            "bandelette_ancienne", 0.3, "embaumos",
            "queue_renard", 0.4, "vulpenne jademoine",
            // ---- niveaux 55 a 75
            "braise_djinn", 0.2, "djinnar cendrier",
            "cendre_ardente", 0.35, "cendrier",
            "coeur_infernal", 0.1, "taurebrase balistar diablotin",
            "coeur_racine", 0.1, "topiaire mantaflore",
            "coeur_racine", 0.6, "ronceraine",
            "fourrure_polaire", 0.4, "cervigel oursigel hermigel glasonneur",
            "fourrure_polaire", 1.0, "borealis",
            "carapace_givree", 0.25, "yetigel oursigel givrelame",
            "croc_wyrm", 0.25, "murenoir carpelong",
            "croc_wyrm", 0.6, "jadeon",
            "ecaille_hydre", 0.3, "tritonide abyssin nautilame medusel",
            "couronne_cryptes", 0.1, "ossecolosse heaumevide",
            "couronne_cryptes", 0.5, "vesperal",
            "poussiere_etoile", 0.3, "grimoirin encrelin plumacier astrolabe tempestaire remontoir",
            "poudre_astrale", 0.3, "grimoirin astrolabe chronophage",
            "eclat_astral", 0.3, "astrolabe cumulon foudrelin",
            "eclat_fracture", 0.25, "golith javelith tonnerrolithe abymite",
            "plaque_neant", 0.25, "relieur purpurgarde",
            "coeur_etoile", 0.1, "oracline",
            // ---- fin de progression (80 a 100)
            "ecaille_boreale", 0.2, "vitrailline cryolithe",
            "plaque_fracturee", 0.3, "tonnerrolithe griffoudre purpurgarde taciturne",
            "pupille_chaos", 0.25, "oracline chuchoteur",
            "essence_neant", 0.3, "oracline ecouteur chorusier",
            "coeur_glace_eternelle", 0.06, "givrelame aurorine vitrailline cryolithe glasonneur",
            "coeur_glace_eternelle", 0.5, "thalassar cyclone silence",
    };

    /** materiau:monstre dont il porte le nom (voir tools/gen_loot_icons.py) ; les autres portent le nom d'une famille. */
    static final String FLAGSHIP =
            "ecorce_ancienne:gobelin_cogneur defense_orc:gobelin_cogneur poussiere_ame:gobelin_chaman sang_orc:gobelin_artificier " +
            "couronne_roi_gobelin:gobelin_chef_de_guerre acier_orc:picassier gemme_brute:cristalope croc_loup:chauvelame " +
            "griffe_loup:drusier lanterne_luciole:lanterneux cristal_arcanique:geodrax mousse_vivante:mousserain " +
            "noyau_flamme:chandeleur ecusson_funeraire:fossoyeur phalange_osselet:ratelier fragment_ossuaire:mousserain " +
            "carapace_cuivre:crabesque roseau_enchante:noyeur insigne_bandit:mortier fumee_djinn:brumelin plume_sylvestre:goelande " +
            "peau_crapaud:sporgeon croc_hydre:sporgeon chapeau_luisant:sporelin venin_marais:morillon soie_araignee:filandre " +
            "patte_araignee:filandre griffe_vide:filandre fourrure_sombre:truffard mucus_acide:pallastre glande_venin:veneflore " +
            "perle_acide:matriastre noeud_racine:topiaire defense_ronce:ronceline seve_lumineuse:mantaflore elytre_polaire:libellame " +
            "coeur_racine:ronceraine os_maudit:chacalos dard_scorpion:scorpios crane_maudit:ossecolosse bandelette_ancienne:embaumos " +
            "relique_funeraire:ushabti scarabee_or:scarabor ichor_cryptes:chantre voile_spectral:valseur maillon_spectral:flagellant " +
            "joyau_cryptes:gargouillard couronne_cryptes:vesperal phylactere_liche:necrith queue_renard:vulpenne " +
            "plume_harpie:horakhet braise_djinn:djinnar carapace_volcanique:magmasaure cendre_ardente:cendrier " +
            "coeur_infernal:volcarion crin_cendre:sagittaure croc_wyrm:murenoir ecaille_hydre:abyssin eclat_givre:cervigel " +
            "noyau_glace:yetigel fourrure_polaire:hermigel carapace_givree:oursigel coeur_glace_eternelle:glasonneur " +
            "ecaille_boreale:vitrailline poussiere_etoile:grimoirin eclat_astral:astrolabe poudre_astrale:chronophage " +
            "essence_neant:dracith plaque_neant:golith eclat_fracture:javelith coeur_etoile:nihilarque plaque_fracturee:purpurgarde " +
            "pupille_chaos:oracline ";

    /** Monstre eponyme d'un materiau, ou null. */
    static String flagship(String material) {
        for (String pair : FLAGSHIP.trim().split(" ")) if (pair.startsWith(material + ":")) return pair.substring(material.length() + 1);
        return null;
    }

    /** Ajoute les materiaux aux fiches de monstres (sans doublon). */
    static void apply(Map<String, MobConfig> mobs) {
        for (int i = 0; i < TABLE.length; i += 3) {
            String item = "mmorpg:" + TABLE[i];
            double chance = (Double) TABLE[i + 1];
            for (String key : ((String) TABLE[i + 2]).split(" ")) {
                MobConfig c = mobs.get(key);
                if (c == null) throw new IllegalStateException("monstre inconnu : " + key);
                if (c.drops.stream().noneMatch(d -> d.item.equals(item))) c.drops.add(new MobConfig.Drop(item, chance, 1, c.boss ? 2 : 1));
            }
        }
    }

    private static Map<String, List<String>> sources;

    /** Noms des monstres qui laissent ce materiau : son eponyme d'abord, puis par niveau croissant (vide s'il ne vient d'aucun monstre). */
    public static synchronized List<String> sources(String material) {
        if (sources == null) {
            Map<String, MobConfig> mobs = DefaultMobs.create();
            Map<String, List<MobConfig>> by = new LinkedHashMap<>();
            for (MobConfig c : mobs.values()) {
                for (MobConfig.Drop d : c.drops) by.computeIfAbsent(d.item, k -> new ArrayList<>()).add(c);
            }
            sources = new LinkedHashMap<>();
            by.forEach((item, list) -> {
                String key = flagship(item.replace("mmorpg:", ""));
                MobConfig first = key == null ? null : mobs.get(key);
                if (first != null && !list.contains(first)) throw new IllegalStateException(key + " ne laisse pas " + item);
                sources.put(item, list.stream().sorted(java.util.Comparator.<MobConfig>comparingInt(c -> c == first ? 0 : 1).thenComparingInt(c -> c.minLevel))
                        .map(c -> c.displayName).toList());
            });
        }
        return sources.getOrDefault("mmorpg:" + material, List.of());
    }
}
