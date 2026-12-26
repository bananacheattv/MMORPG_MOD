package com.mmorpg.skill;

import org.junit.jupiter.api.Test;

import java.nio.charset.StandardCharsets;
import java.util.ArrayList;

import static org.junit.jupiter.api.Assertions.*;

/** Chaque competence active a sa partition sonore ; chaque son existe (fichier .ogg + entree de sounds.json + sous-titre). */
class SkillSoundsTest {
    @Test
    void everyActiveSkillHasASoundScore() {
        var missing = new ArrayList<String>();
        for (Skill s : Skills.all()) if (!s.passive && SkillSoundScore.score(s.id).isEmpty()) missing.add(s.id);
        assertTrue(missing.isEmpty(), "Competences muettes : " + missing);
        for (Skill s : Skills.all()) {
            SkillAnims.Entry anim = SkillAnims.of(s.id);
            for (SkillSoundScore.Cue c : SkillSoundScore.score(s.id)) {
                assertTrue(SkillSoundScore.known(c.name()), s.id + " : son inconnu " + c.name());
                assertTrue(c.tick() >= 0 && (anim == null || c.tick() <= anim.ticks() + 10), s.id + " : son hors de l'animation " + c);
            }
        }
    }

    @Test
    void everySoundHasItsFileAndDefinition() throws Exception {
        String json, fr;
        try (var in = getClass().getResourceAsStream("/assets/mmorpg/sounds.json");
             var lang = getClass().getResourceAsStream("/assets/mmorpg/lang/fr_fr.json")) {
            assertNotNull(in);
            assertNotNull(lang);
            json = new String(in.readAllBytes(), StandardCharsets.UTF_8);
            fr = new String(lang.readAllBytes(), StandardCharsets.UTF_8);
        }
        for (String n : SkillSoundScore.NAMES) {
            assertNotNull(getClass().getResource("/assets/mmorpg/sounds/competence/" + n + ".ogg"), "fichier manquant : " + n);
            assertTrue(json.contains("\"competence." + n + "\""), "sounds.json : " + n);
            assertTrue(fr.contains("\"subtitles.mmorpg.competence." + n + "\""), "sous-titre : " + n);
        }
    }
}
