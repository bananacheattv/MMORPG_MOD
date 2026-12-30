package com.mmorpg.quest;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** Quetes par defaut. */
public final class DefaultQuests {
    /** Incremente quand les quetes par defaut changent : les quetes d'un quests.json plus ancien sont alors remplacees une fois. */
    public static final int REVISION = 15;

    private DefaultQuests() {
    }

    /** Aucune quete par defaut depuis la revision 15 : le moteur reste, le contenu sera refait plus tard. */
    public static Map<String, QuestDef> create() {
        return new LinkedHashMap<>();
    }

    /** Tutoriel de la Mascotte (vide). */
    public static Map<String, QuestDef> tutorial() {
        return new LinkedHashMap<>();
    }

    public static List<String> tutorialIds() {
        return List.copyOf(tutorial().keySet());
    }
}
