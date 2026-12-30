package com.mmorpg.quest;

import com.google.gson.Gson;
import com.google.gson.JsonArray;
import com.google.gson.JsonObject;

import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Repliques jouees par les PNJ (data/mmorpg/lore/repliques.json) : ce que dit le donneur a l'acceptation et a la remise. Le journal
 * garde la description d'origine. Donnees pures, doublees par les voix (tools/voix).
 */
public final class QuestLines {
    public static final String RESOURCE = "/data/mmorpg/lore/repliques.json";

    private record Data(Map<String, List<String>> themes, List<String> thanks, List<String> idle, Map<String, List<String>> quests,
                        Map<String, List<String>> chapters) {
    }

    private static Data data;

    private QuestLines() {
    }

    private static List<String> list(JsonArray a) {
        List<String> out = new ArrayList<>();
        a.forEach(e -> out.add(e.getAsString()));
        return List.copyOf(out);
    }

    private static Map<String, List<String>> map(JsonObject o) {
        Map<String, List<String>> out = new LinkedHashMap<>();
        o.entrySet().forEach(e -> out.put(e.getKey(), list(e.getValue().getAsJsonArray())));
        return out;
    }

    private static synchronized Data data() {
        if (data == null) {
            try (Reader r = new InputStreamReader(QuestLines.class.getResourceAsStream(RESOURCE), StandardCharsets.UTF_8)) {
                JsonObject o = new Gson().fromJson(r, JsonObject.class);
                data = new Data(map(o.getAsJsonObject("themes")), list(o.getAsJsonArray("merci")), list(o.getAsJsonArray("repos")), map(o.getAsJsonObject("quetes")),
                        map(o.getAsJsonObject("chapitres")));
            } catch (Exception ex) {
                throw new IllegalStateException("Repliques des PNJ illisibles : " + ex, ex);
            }
        }
        return data;
    }

    private static String pick(List<String> lines, String seed) {
        return lines.get(Math.floorMod(seed.hashCode(), lines.size()));
    }

    /** Ce que repond un PNJ du monde quand il n'a plus de quete a donner. */
    public static String idle(String npc) {
        return pick(data().idle(), npc);
    }

    /** Ouverture d'un chapitre de la trame, dite par le narrateur (vide : aucune). */
    public static List<String> chapter(String scene) {
        return data().chapters().getOrDefault(scene, List.of());
    }

    /** Pose les repliques des quetes donnees par un PNJ (les quetes qui en ont deja, comme le tutoriel, ne changent pas). */
    public static void apply(Map<String, QuestDef> quests) {
        Data d = data();
        int theme = 0;
        for (var e : quests.entrySet()) {
            QuestDef q = e.getValue();
            if (!q.speech.isEmpty()) continue;
            String id = e.getKey();
            var own = d.quests().get(id.startsWith("classe_") ? "classe_" + id.substring(id.lastIndexOf('_') + 1) : id);
            if (own != null) {
                q.speech = own.get(0);
                q.speechDone = own.get(1);
            } else if (q.lore != null && !q.npc.isEmpty()) {
                var lines = d.themes().get(q.description.split("\n\n")[0]);
                if (lines == null) continue;
                // a tour de role : deux quetes voisines d'un meme theme ne disent pas la meme chose
                q.speech = lines.get(theme++ % lines.size()) + "\n\nObjectif : " + q.lore.objective;
                q.speechDone = pick(d.thanks(), id);
            }
        }
    }
}
