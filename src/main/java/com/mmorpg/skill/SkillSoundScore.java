package com.mmorpg.skill;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * Partitions sonores des competences (donnees pures, sans Minecraft : testables). Chaque competence liste ses sons poses au tick
 * pres sur son animation ; les sons sont joues par {@link SkillSounds}.
 */
public final class SkillSoundScore {
    /** Tous les sons de competence (nom de fichier = nom de l'evenement « competence.<nom> »). */
    public static final String[] NAMES = {
            "souffle1", "souffle2", "souffle3", "souffle_lourd", "impact_lame", "impact_lourd", "vrille", "fracas_sol", "cor_guerre", "rage",
            "ruee", "execution", "souffle_vital", "benediction", "bouclier_choc", "bouclier_leve", "forteresse", "provocation", "aura_sacree",
            "titan", "crochet", "fureur_envol", "fureur_impact", "fragilise", "vampire", "jugement", "incantation", "feu_lancer",
            "feu_explosion", "givre_nova", "givre_lance", "eclair", "teleport", "mana_bouclier", "meteore_appel", "meteore_impact",
            "souffle_dragon", "implosion", "meditation", "invocation", "arc_tension", "arc_tir", "fleche_impact", "pluie_fleches",
            "explosion_petite", "tempete", "saut", "esquive", "pas_leger", "entrave", "recul",
    };

    private static final Set<String> KNOWN = Set.of(NAMES);

    /** Un son de la partition : tick apres le lancement, nom, volume, hauteur. */
    public record Cue(int tick, String name, float volume, float pitch) {
    }

    private static final Map<String, List<Cue>> SCORE = new HashMap<>();

    private SkillSoundScore() {
    }

    private static void score(String skill, Object... cues) {
        List<Cue> list = new ArrayList<>();
        for (int i = 0; i < cues.length; i += 4) {
            list.add(new Cue((int) cues[i], (String) cues[i + 1], ((Number) cues[i + 2]).floatValue(), ((Number) cues[i + 3]).floatValue()));
        }
        SCORE.put(skill, List.copyOf(list));
    }

    static {
        // ------------------------------------------------------------------ guerrier (les ticks suivent les animations de SkillAnims)
        score("frappe_puissante", 0, "souffle_lourd", 0.9, 1.0, 6, "impact_lourd", 1.0, 1.0);
        score("cri_de_guerre", 3, "cor_guerre", 1.0, 1.0);
        score("tourbillon", 3, "vrille", 1.0, 1.0, 8, "impact_lame", 0.8, 1.05, 15, "fracas_sol", 0.55, 1.25);
        score("charge_brutale", 0, "ruee", 1.0, 1.0, 9, "impact_lourd", 0.9, 0.9);
        score("rage_sanguinaire", 2, "rage", 1.0, 1.0);
        score("fureur_divine", 2, "fureur_envol", 1.0, 1.0, 22, "fureur_impact", 1.0, 1.0);
        score("frappe_fragilisante", 1, "souffle2", 0.8, 1.05, 4, "fragilise", 1.0, 1.0);
        score("execution", 2, "souffle_lourd", 0.9, 0.9, 7, "execution", 1.0, 1.0);
        score("impact_vampirique", 2, "souffle3", 0.8, 0.95, 7, "vampire", 1.0, 1.0);
        score("second_souffle", 2, "souffle_vital", 1.0, 1.0);
        // ------------------------------------------------------------------ mage
        score("boule_de_feu", 0, "incantation", 0.5, 1.2, 4, "feu_lancer", 1.0, 1.0);
        score("nova_de_givre", 0, "incantation", 0.5, 1.0, 4, "givre_nova", 1.0, 1.0);
        score("eclair_en_chaine", 0, "incantation", 0.5, 1.3, 4, "eclair", 1.0, 1.0);
        score("teleportation_arcanique", 0, "teleport", 1.0, 1.0);
        score("bouclier_de_mana", 2, "mana_bouclier", 1.0, 1.0);
        score("meteore_celeste", 0, "incantation", 0.7, 0.8, 4, "meteore_appel", 1.0, 1.0);
        score("lance_de_givre", 0, "incantation", 0.4, 1.1, 5, "givre_lance", 1.0, 1.0);
        score("souffle_draconique", 2, "souffle_dragon", 1.0, 1.0);
        score("implosion", 0, "implosion", 1.0, 1.0);
        score("meditation", 4, "meditation", 0.9, 1.0);
        // ------------------------------------------------------------------ archer
        score("chimere", 2, "invocation", 1.0, 1.0);
        score("pluie_de_fleches", 0, "arc_tension", 0.8, 1.0, 5, "arc_tir", 0.9, 0.9, 7, "pluie_fleches", 1.0, 1.0);
        score("saut_arriere", 0, "saut", 1.0, 1.0, 3, "arc_tir", 0.8, 1.1);
        score("fleche_explosive", 0, "arc_tension", 1.0, 0.9, 6, "arc_tir", 1.0, 0.85);
        score("volee_de_fleches", 0, "arc_tension", 0.8, 1.05, 3, "arc_tir", 1.0, 1.0, 4, "arc_tir", 0.7, 1.12, 5, "arc_tir", 0.6, 0.94);
        score("tempete_divine", 0, "arc_tension", 0.7, 0.9, 6, "arc_tir", 0.9, 0.8, 8, "tempete", 1.0, 1.0);
        score("tir_entravant", 0, "arc_tension", 0.6, 1.2, 3, "arc_tir", 0.9, 1.1, 4, "entrave", 0.8, 1.0);
        score("tir_de_recul", 0, "arc_tension", 0.6, 1.1, 4, "arc_tir", 1.0, 1.0, 5, "recul", 1.0, 1.0);
        score("esquive", 0, "esquive", 1.0, 1.0);
        score("pas_leger", 1, "pas_leger", 1.0, 1.0);
        // ------------------------------------------------------------------ paladin
        score("coup_de_bouclier", 2, "souffle1", 0.7, 0.85, 5, "bouclier_choc", 1.0, 1.0);
        score("provocation", 2, "provocation", 1.0, 1.0);
        score("forteresse", 3, "forteresse", 1.0, 1.0);
        score("onde_de_choc", 1, "souffle_lourd", 0.9, 0.85, 7, "fracas_sol", 1.0, 1.0);
        score("aura_sacree", 2, "aura_sacree", 1.0, 1.0);
        score("rempart_du_titan", 4, "titan", 1.0, 1.0);
        score("crochet_du_gardien", 2, "crochet", 1.0, 1.0);
        score("jugement", 2, "vrille", 0.8, 1.15, 9, "jugement", 1.0, 1.0);
        score("garde_partagee", 3, "bouclier_leve", 1.0, 1.0);
        score("souffle_du_gardien", 3, "benediction", 1.0, 1.0);
    }

    /** Partition d'une competence (vide si aucune). */
    public static List<Cue> score(String skill) {
        return SCORE.getOrDefault(skill, List.of());
    }

    public static boolean known(String name) {
        return KNOWN.contains(name);
    }
}
