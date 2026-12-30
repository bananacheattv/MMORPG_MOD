package com.mmorpg.quest;

import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

/** Les quetes ont ete supprimees (revision 15) : aucune quete par defaut ne doit revenir. */
class QuestPlanTest {
    @Test
    void noDefaultQuestRemains() {
        assertTrue(DefaultQuests.create().isEmpty());
        assertTrue(DefaultQuests.tutorialIds().isEmpty());
        assertTrue(LoreQuests.all().isEmpty());
        assertTrue(QuestNpcPlan.discoveryDefinitions().isEmpty());
    }
}
