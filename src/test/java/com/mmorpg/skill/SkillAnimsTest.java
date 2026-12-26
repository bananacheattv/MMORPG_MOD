package com.mmorpg.skill;

import com.mmorpg.client.anim.BodyAnims;
import com.mmorpg.client.anim.Pose;
import com.mmorpg.entity.CastAnim;
import org.junit.jupiter.api.Test;

import java.util.ArrayList;

import static org.junit.jupiter.api.Assertions.*;

/** Chaque competence active joue une animation du corps, et chaque animation a ses poses cle. */
class SkillAnimsTest {
    @Test
    void everyActiveSkillHasABodyAnimation() {
        var missing = new ArrayList<String>();
        for (Skill s : Skills.all()) if (!s.passive && SkillAnims.of(s.id) == null) missing.add(s.id);
        assertTrue(missing.isEmpty(), "Competences sans animation : " + missing);
        for (var e : SkillAnims.all().entrySet()) {
            assertNotNull(Skills.get(e.getKey()), "animation pour une competence inconnue : " + e.getKey());
            assertTrue(e.getValue().ticks() >= 6, e.getKey());
        }
    }

    @Test
    void everyCastAnimHasKeyframesThatEndAtRest() {
        for (CastAnim a : CastAnim.values()) {
            var clip = BodyAnims.cast(a);
            assertNotNull(clip, a.name());
            float[] end = clip.eval(1, new float[Pose.N]);
            for (int i = 0; i < Pose.N; i++) {
                float v = i == Pose.YAW || i == Pose.PITCH || i == Pose.ROLL ? (float) Math.IEEEremainder(end[i], 360) : end[i];
                assertEquals(0, v, 1e-3, a + " ne revient pas au repos (canal " + i + ")");
            }
        }
    }
}
