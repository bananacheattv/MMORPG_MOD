package com.mmorpg.config;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Butins des caisses d'aventure et des Lucky Blocks (config/mmorpg/butins.json), modifiables en jeu
 * avec /mmorpg butins (operateurs). Chaque entree est tiree au sort selon son poids.
 */
public class LootTables {
    public static final String CRATE = "caisse_aventure";
    public static final String LUCKY = "lucky_block";
    public static final String VOTE = "caisse_vote", QUETE = "caisse_quete", RARE = "caisse_rare", EPIQUE = "caisse_epique",
            LEGENDAIRE = "caisse_legendaire", MYTHIQUE = "caisse_mythique";
    /** Probabilites de l'Oeuf mystere (familiers) et du Sceau mystere (montures). */
    public static final String OEUF = "oeuf_mystere", SCEAU = "sceau_mystere";
    /** Toutes les tables modifiables en jeu (ordre des onglets de l'editeur). */
    public static final List<String> ALL = List.of(VOTE, QUETE, CRATE, RARE, EPIQUE, LEGENDAIRE, MYTHIQUE, "lucky_celeste","lucky_sylvestre","lucky_infernal","lucky_givre","lucky_neant", OEUF, SCEAU);
    public static final int MAX_ENTRIES = 48;
    /** Coffres des donjons : deux tables par donjon (salles, tresor du boss), editees depuis le donjon de setup. */
    public static String dungeonRooms(String dungeon) { return "donjon_" + dungeon; }
    public static String dungeonTreasure(String dungeon) { return "donjon_" + dungeon + "_tresor"; }
    public static List<String> dungeonTables() {
        List<String> out = new ArrayList<>();
        for (var t : com.mmorpg.world.DungeonBuilder.DungeonType.values()) { out.add(dungeonRooms(t.id)); out.add(dungeonTreasure(t.id)); }
        return out;
    }
    public static boolean isDungeonTable(String id) { return id != null && id.startsWith("donjon_") && dungeonTables().contains(id); }

    public Map<String, List<Entry>> tables = new LinkedHashMap<>();
    /** Lots de montures deja reportes dans la table des sceaux d'un fichier existant (1 = lot du 04/12/2026). */
    public int lotMontures = 0;
    /** Materiaux de donjon deja ajoutes aux tables existantes (voir sanitize). */
    public int lotDonjons = 0;
    private static final List<String> LOT_MONTURES_1 = List.of("mmorpg:sceau_dragon_braise", "mmorpg:sceau_bicephale_givre", "mmorpg:sceau_griffon_crepuscule", "mmorpg:sceau_destrier_caparacon", "mmorpg:sceau_coureur_nuees");

    public static class Entry {
        /** Identifiant d'objet, ou "or" pour des pieces d'or versees dans la bourse. */
        public String item = "mmorpg:piece_or";
        public int min = 1;
        public int max = 1;
        public int weight = 10;

        public Entry() {
        }

        public Entry(String item, int min, int max, int weight) {
            this.item = item;
            this.min = min;
            this.max = max;
            this.weight = weight;
        }

        public boolean isGold() {
            return "or".equals(item);
        }
    }

    /** Texte d'aide ecrit en tete de butins.json (JSON n'a pas de commentaires ; la cle est ignoree a la lecture). */
    public static final String DOC = "Butins des caisses, Lucky Blocks, oeufs/sceaux mystere et coffres de donjon. Une table par cle de 'tables', une ligne par objet : "
            + "item = identifiant (ou \"or\" pour des pieces), min/max = quantite, weight = poids relatif de tirage (0 = jamais). Maximum " + MAX_ENTRIES + " lignes par table. "
            + "Modifiable ici (redemarrer le serveur) ou en jeu avec /mmorpg butins.";

    /**
     * JSON lisible et stable : _doc en tete, tables dans l'ordre de l'editeur (caisses par rarete, Lucky Blocks, mystere, donjons),
     * un objet par ligne. Le contenu est identique a celui de Gson (seule la mise en page change).
     */
    public String toPrettyJson() {
        com.google.gson.Gson q = new com.google.gson.GsonBuilder().disableHtmlEscaping().create();
        List<String> order = new ArrayList<>(ALL);
        order.addAll(dungeonTables());
        for (String id : tables.keySet()) if (!order.contains(id)) order.add(id);
        StringBuilder sb = new StringBuilder("{\n  \"_doc\": ").append(q.toJson(DOC))
                .append(",\n  \"lotMontures\": ").append(lotMontures).append(",\n  \"lotDonjons\": ").append(lotDonjons).append(",\n  \"tables\": {\n");
        boolean firstTable = true;
        for (String id : order) {
            List<Entry> list = tables.get(id);
            if (list == null) continue;
            if (!firstTable) sb.append(",\n");
            firstTable = false;
            sb.append("\n    ").append(q.toJson(id)).append(": [");
            for (int i = 0; i < list.size(); i++) {
                Entry x = list.get(i);
                sb.append(i == 0 ? "\n" : ",\n").append("      { \"item\": ").append(q.toJson(x.item))
                        .append(", \"min\": ").append(x.min).append(", \"max\": ").append(x.max).append(", \"weight\": ").append(x.weight).append(" }");
            }
            sb.append(list.isEmpty() ? "]" : "\n    ]");
        }
        return sb.append("\n  }\n}\n").toString();
    }

    public List<Entry> table(String id) {
        return tables.getOrDefault(id, List.of());
    }

    public static String label(String id) {
        if (id.startsWith("donjon_")) return id.endsWith("_tresor") ? "Trésor du boss" : "Coffres des salles";
        return switch (id) {
            case LUCKY -> "Lucky Block";
            case VOTE -> "Vote";
            case QUETE -> "Quête";
            case CRATE -> "Commune";
            case RARE -> "Rare";
            case EPIQUE -> "Épique";
            case LEGENDAIRE -> "Légendaire";
            case MYTHIQUE -> "Mythique";
            case OEUF -> "Œuf mystère";
            case SCEAU -> "Sceau mystère";
            default -> id;
        };
    }

    private static Entry e(String item, int min, int max, int weight) {
        return new Entry(item.equals("or") || item.contains(":") ? item : "mmorpg:" + item, min, max, weight);
    }

    public static LootTables defaults() {
        LootTables t = new LootTables();
        t.tables.put(CRATE, new ArrayList<>(List.of(
                e("potion_soin", 2, 4, 22), e("potion_mana", 2, 4, 18), e("pierre_amelioration", 1, 3, 16),
                e("or", 60, 200, 18), e("pierre_amelioration_sup", 1, 1, 5), e("charme_experience", 1, 1, 4),
                e("charme_chance", 1, 1, 4), e("trefle_chance", 1, 2, 6), e("nourriture_familier", 2, 4, 5),
                e("coffre_cosmetique", 1, 1, 2), e("cle_rare", 1, 1, 3), e("oeuf_mystere", 1, 1, 4))));
        // cosmetiques (coffre cosmetique), familiers (oeufs) et montures (sceaux) ne s'obtiennent que dans les caisses et les Lucky Blocks
        t.tables.put(VOTE, new ArrayList<>(List.of(
                e("or", 50, 250, 25), e("potion_soin", 2, 5, 15), e("potion_mana", 2, 5, 12), e("pierre_amelioration", 1, 3, 14),
                e("trefle_chance", 1, 2, 8), e("cle_commune", 1, 2, 10), e("cle_rare", 1, 1, 4), e("lucky_celeste", 1, 1, 5),
                e("coffre_cosmetique", 1, 1, 3), e("oeuf_mystere", 1, 1, 4), e("sceau_mystere", 1, 1, 1))));
        t.tables.put(QUETE, new ArrayList<>(List.of(
                e("or", 150, 500, 20), e("potion_soin_majeure", 1, 3, 12), e("potion_mana_majeure", 1, 3, 10),
                e("pierre_amelioration_sup", 1, 2, 12), e("charme_experience", 1, 1, 8), e("charme_chance", 1, 1, 8),
                e("cle_rare", 1, 1, 8), e("cle_epique", 1, 1, 3), e("coffre_cosmetique", 1, 1, 5), e("oeuf_mystere", 1, 1, 9))));
        t.tables.put(RARE, new ArrayList<>(List.of(
                e("or", 200, 600, 20), e("pierre_amelioration_sup", 1, 3, 15), e("elixir_experience", 1, 2, 10),
                e("charme_chance", 1, 2, 8), e("trefle_quatre_feuilles", 1, 1, 8), e("cle_epique", 1, 1, 6),
                e("coffre_cosmetique", 1, 1, 8), e("oeuf_mystere", 1, 1, 15), e("sceau_mystere", 1, 1, 16))));
        t.tables.put(EPIQUE, new ArrayList<>(List.of(
                e("or", 500, 1500, 18), e("pierre_amelioration_sup", 2, 4, 14), e("fragment_divin", 1, 1, 6),
                e("trefle_dore", 1, 1, 6), e("cle_legendaire", 1, 1, 5), e("coffre_cosmetique", 1, 2, 12), e("oeuf_mystere", 1, 1, 20), e("sceau_mystere", 1, 1, 16))));
        t.tables.put(LEGENDAIRE, new ArrayList<>(List.of(
                e("or", 1500, 4000, 16), e("fragment_divin", 1, 2, 12), e("trefle_celeste", 1, 1, 6),
                e("cle_mythique", 1, 1, 4), e("coffre_cosmetique", 2, 3, 14), e("oeuf_mystere", 1, 1, 18), e("sceau_mystere", 1, 1, 15))));
        t.tables.put(MYTHIQUE, new ArrayList<>(List.of(
                e("or", 5000, 12000, 14), e("fragment_divin", 2, 4, 14), e("trefle_divin", 1, 1, 8),
                e("coffre_cosmetique", 3, 5, 18), e("oeuf_mystere", 1, 1, 20), e("sceau_mystere", 1, 1, 16))));
        t.tables.put(LUCKY, new ArrayList<>(List.of(
                e("or", 30, 300, 25), e("potion_soin_majeure", 1, 2, 12), e("potion_mana_majeure", 1, 2, 10),
                e("cle_aventure", 1, 1, 10), e("trefle_quatre_feuilles", 1, 1, 8), e("pierre_amelioration_sup", 1, 2, 8),
                e("charme_chance", 1, 1, 7), e("elixir_experience", 1, 1, 7), e("lucky_celeste", 1, 1, 5), e("coffre_cosmetique", 1, 1, 3), e("fragment_divin", 1, 1, 2), e("oeuf_mystere", 1, 1, 3), e("sceau_mystere", 1, 1, 1))));
        t.tables.put(OEUF, new ArrayList<>(List.of(
                e("oeuf_feu_follet", 1, 1, 30), e("oeuf_slime", 1, 1, 30), e("oeuf_chouette", 1, 1, 12), e("oeuf_loup_spectral", 1, 1, 12),
                e("oeuf_golem", 1, 1, 12), e("oeuf_fee", 1, 1, 6), e("oeuf_phenix", 1, 1, 3), e("oeuf_dragonnet", 1, 1, 1))));
        t.tables.put(SCEAU, new ArrayList<>(List.of(
                e("sceau_sanglier", 1, 1, 40), e("sceau_loup_givre", 1, 1, 22), e("sceau_cerf_sylvestre", 1, 1, 22), e("sceau_tortue_cristal", 1, 1, 22),
                e("sceau_chevre_celeste", 1, 1, 22), e("sceau_lezard_lave", 1, 1, 12), e("sceau_raptor_sables", 1, 1, 12), e("sceau_ours_runique", 1, 1, 12),
                e("sceau_scorpion_dunes", 1, 1, 12), e("sceau_felin_vide", 1, 1, 5), e("sceau_araignee_cavernes", 1, 1, 5), e("sceau_hippogriffe", 1, 1, 2), e("sceau_taureau_guerre", 1, 1, 14), e("sceau_lion_dore", 1, 1, 10), e("sceau_rhinoceros_cuirasse", 1, 1, 9), e("sceau_bison_geant", 1, 1, 7), e("sceau_mammouth", 1, 1, 5), e("sceau_elephant_guerre", 1, 1, 3), e("sceau_tortue_forteresse", 1, 1, 2), e("sceau_drake_caravane", 1, 1, 1),
                e("sceau_coureur_nuees", 1, 1, 8), e("sceau_bicephale_givre", 1, 1, 4), e("sceau_destrier_caparacon", 1, 1, 4), e("sceau_dragon_braise", 1, 1, 1), e("sceau_griffon_crepuscule", 1, 1, 1))));
        for (var dt : com.mmorpg.world.DungeonBuilder.DungeonType.values()) {
            int lv = dt.level;
            String heal = lv >= 50 ? "potion_soin_majeure" : lv >= 20 ? "potion_soin" : "potion_soin_mineure";
            String mana = lv >= 50 ? "potion_mana_majeure" : lv >= 20 ? "potion_mana" : "potion_mana_mineure";
            List<Entry> rooms = new ArrayList<>(List.of(e("or", 5 + lv / 3, 14 + lv / 3, 30), e(heal, 1, 3, 25), e(mana, 1, 2, 20), e("pierre_amelioration", 1, 1, 12)));
            for (String m : dt.loot) rooms.add(e(m, 1, 3, 22));
            t.tables.put(LootTables.dungeonRooms(dt.id), rooms);
            List<Entry> boss = new ArrayList<>(List.of(e("or", 40 + lv, 120 + lv * 2, 30), e(heal, 2, 4, 15), e(mana, 2, 3, 12), e("pierre_amelioration", 1, 2, 14),
                    e("pierre_amelioration_sup", 1, 1, 8), e("parchemin_teleportation", 1, 2, 8), e("oeuf_mystere", 1, 1, 4)));
            if (lv >= 50) boss.add(e("fragment_divin", 1, 1, 6));
            for (String m : dt.loot) boss.add(e(m, 2, 5, 16));
            t.tables.put(LootTables.dungeonTreasure(dt.id), boss);
        }
        for(var tier:com.mmorpg.block.LuckyTier.values()){
            int rank=tier.ordinal()+1;
            t.tables.put(tier.id,new ArrayList<>(List.of(e("or",80*rank,250*rank,24),e("potion_soin_majeure",rank,rank+2,15),e("potion_mana_majeure",rank,rank+2,12),e("pierre_amelioration_sup",1,rank,12),e("charme_chance",1,1,8),e("charme_experience",1,1,8),e("coffre_cosmetique",1,rank,8+rank),e("oeuf_mystere",1,1,6+rank),e("sceau_mystere",1,1,3+rank),e("cle_"+new String[]{"rare","epique","legendaire","mythique","mythique"}[tier.ordinal()],1,1,5))));
        }
        return t;
    }

    private static void merge(List<Entry> list, String prefix, String mystery) {
        int weight = 0;
        for (var it = list.iterator(); it.hasNext(); ) {
            Entry x = it.next();
            if (x != null && x.item != null && x.item.startsWith(prefix) && !x.item.equals(mystery)) {
                weight += x.weight;
                it.remove();
            }
        }
        if (weight <= 0) return;
        for (Entry x : list) if (x != null && mystery.equals(x.item)) { x.weight += weight; return; }
        list.add(new Entry(mystery, 1, 1, weight));
    }

    /** Corrige les valeurs invalides et complete les tables manquantes. */
    public LootTables sanitize() {
        if (tables == null) tables = new LinkedHashMap<>();
        LootTables d = defaults();
        List<String> every = new ArrayList<>(ALL);
        every.addAll(dungeonTables());
        for (String id : every) {
            List<Entry> list = tables.get(id);
            if (list == null) tables.put(id, d.tables.get(id));
        }
        // montures ajoutees apres la creation du fichier : leurs sceaux entrent une seule fois dans la table des sceaux (un retrait par l'admin reste respecte)
        if (lotMontures < 1) {
            List<Entry> seals = tables.get(SCEAU);
            if (seals != null) for (Entry x : d.tables.get(SCEAU))
                if (LOT_MONTURES_1.contains(x.item) && seals.stream().noneMatch(y -> y != null && x.item.equals(y.item))) seals.add(new Entry(x.item, x.min, x.max, x.weight));
            lotMontures = 1;
        }
        // materiaux des donjons apres la refonte des monstres : ajoutes une seule fois aux coffres deja enregistres
        if (lotDonjons < 1) {
            for (var dt : com.mmorpg.world.DungeonBuilder.DungeonType.values()) {
                for (String id : List.of(dungeonRooms(dt.id), dungeonTreasure(dt.id))) {
                    List<Entry> list = tables.get(id);
                    if (list == null) continue;
                    for (Entry x : d.tables.get(id))
                        if (dt.loot.contains(x.item.replace("mmorpg:", "")) && list.stream().noneMatch(y -> y != null && x.item.equals(y.item)))
                            list.add(new Entry(x.item, x.min, x.max, x.weight));
                }
            }
            lotDonjons = 1;
        }
        // un seul Oeuf mystere / Sceau mystere dans les caisses : les oeufs et sceaux individuels y sont regroupes
        for (Map.Entry<String, List<Entry>> t : tables.entrySet()) {
            if (t.getKey().equals(OEUF) || t.getKey().equals(SCEAU) || t.getValue() == null) continue;
            merge(t.getValue(), "mmorpg:oeuf_", "mmorpg:oeuf_mystere");
            merge(t.getValue(), "mmorpg:sceau_", "mmorpg:sceau_mystere");
        }
        for (List<Entry> list : tables.values()) {
            for(var entry:list)if(entry!=null&&(entry.item.equals("mmorpg:lucky_block")||entry.item.equals("lucky_block")))entry.item="mmorpg:lucky_celeste";
            list.removeIf(x -> x == null || x.item == null || x.item.isBlank() || com.mmorpg.server.RetiredItems.id(x.item));
            for (Entry x : list) {
                if(x.item.equals("mmorpg:lucky_block")||x.item.equals("lucky_block"))x.item="mmorpg:lucky_celeste";
                x.min = Math.max(1, x.min);
                x.max = Math.max(x.min, x.max);
                x.weight = Math.max(0, x.weight);
            }
            while (list.size() > MAX_ENTRIES) list.remove(list.size() - 1);
        }
        return this;
    }
}
