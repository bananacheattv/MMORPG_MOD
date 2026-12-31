package com.mmorpg.quest;

import com.google.gson.Gson;
import com.google.gson.JsonObject;

import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;

/** Repliques des PNJ du monde (data/mmorpg/lore/repliques.json). Donnees pures, doublees par les voix (tools/voix). */
public final class QuestLines {
    public static final String RESOURCE = "/data/mmorpg/lore/repliques.json";

    private static List<String> idle;

    private QuestLines() {
    }

    private static synchronized List<String> lines() {
        if (idle == null) {
            try (Reader r = new InputStreamReader(QuestLines.class.getResourceAsStream(RESOURCE), StandardCharsets.UTF_8)) {
                List<String> out = new ArrayList<>();
                new Gson().fromJson(r, JsonObject.class).getAsJsonArray("repos").forEach(e -> out.add(e.getAsString()));
                idle = List.copyOf(out);
            } catch (Exception ex) {
                throw new IllegalStateException("Repliques des PNJ illisibles : " + ex, ex);
            }
        }
        return idle;
    }

    /** Ce que repond un PNJ du monde quand il n'a rien a donner. */
    public static String idle(String npc) {
        return lines().get(Math.floorMod(npc.hashCode(), lines().size()));
    }
}
