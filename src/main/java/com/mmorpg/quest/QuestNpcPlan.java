package com.mmorpg.quest;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/**
 * Plan des PNJ donneurs de quetes du spawn et chaine d'introduction. Donnees pures (aucune classe Minecraft) pour pouvoir etre validees
 * par les tests. Les positions sont des decalages (est, sud) en blocs depuis le point d'arrivee du spawn ; les PNJ sont espaces d'au
 * moins {@link #MIN_DISTANCE} blocs.
 */
public final class QuestNpcPlan {
    private QuestNpcPlan() {
    }

    /** Distance minimale (blocs) entre deux donneurs de quetes du spawn. */
    public static final int MIN_DISTANCE = 60;

    public static final String GROUP_PLAINES = "quetes_plaines", GROUP_MORTS = "quetes_morts_vivants", GROUP_ELEMENTS = "quetes_elements",
            GROUP_NEANT = "quetes_neant", GROUP_FORGE = "quetes_forge";

    /** Groupe de la Mascotte (guide du tutoriel) et identifiant fixe de son entite. */
    public static final String GROUP_TUTORIAL = "tutoriel";
    public static final UUID MASCOT_ID = UUID.nameUUIDFromBytes("aeloria:tutorial-mascot".getBytes(java.nio.charset.StandardCharsets.UTF_8));

    public record Giver(int index, String name, int skin, String group, int dx, int dz) {
        public UUID uuid() {
            return QuestNpcPlan.uuid(index);
        }
    }

    /**
     * Le tout premier (Maelys) se tient a cote du point d'arrivee, seule exception a l'espacement. Les cinq premiers forment la chaine de
     * decouverte (anneau interieur, rayon 54) ; les cinq suivants donnent la campagne (anneau
     * exterieur, rayon 100, decale de 36 degres), du garde-chasse (niveau 1) a la veilleuse du Neant (niveau 80+).
     */
    public static final List<Giver> GIVERS = List.of(
            new Giver(0, "Maëlys · Accueil d’Aeloria", 4, "spawn_decouverte_0", 0, -6),
            new Giver(1, "Orin · Artisan de la cité", 6, "spawn_decouverte_1", 51, -17),
            new Giver(2, "Lysandre · Intendante", 8, "spawn_decouverte_2", 32, 44),
            new Giver(3, "Érian · Éclaireur", 7, "spawn_decouverte_3", -32, 44),
            new Giver(4, "Capitaine Vaël", 5, "spawn_decouverte_4", -51, -17),
            new Giver(5, "Brenn · Garde-chasse", 1, GROUP_PLAINES, -59, -81),
            new Giver(6, "Sora · Veilleuse des tombes", 2, GROUP_MORTS, 59, -81),
            new Giver(7, "Ashe · Chasseur de braises", 3, GROUP_ELEMENTS, 95, 31),
            new Giver(8, "Orion · Veilleur du Néant", 13, GROUP_NEANT, 0, 100),
            new Giver(9, "Thorgal · Maître forgeron", 6, GROUP_FORGE, -95, 31));


    public static UUID uuid(int index) {
        return UUID.nameUUIDFromBytes(("aeloria:spawn-discovery:" + index).getBytes(java.nio.charset.StandardCharsets.UTF_8));
    }

    public static double distance(Giver a, Giver b) {
        return Math.hypot(a.dx() - b.dx(), a.dz() - b.dz());
    }

    // ------------------------------------------------------------------ chaine de decouverte

    public static final String[] DISCOVERY_IDS = {"spawn_bienvenue", "spawn_artisans", "spawn_economie", "spawn_expeditions", "spawn_premiere_chasse"};
    /** Chaine de decouverte du spawn (vide : les quetes ont ete supprimees). */
    public static Map<String, QuestDef> discoveryDefinitions() {
        return new LinkedHashMap<>();
    }
}
