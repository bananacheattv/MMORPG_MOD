package com.mmorpg.client;

import java.util.HashMap;
import java.util.Map;

/**
 * Qui est en train de parler : l'animation de parole des PNJ (bouche, tête, bras) suit cette durée.
 * La lecture des voix doit appeler {@link #speak} avec la durée du fichier, et {@link #stop} quand elle coupe.
 */
public final class NpcTalk {
    private record Line(long start, long end) {
    }

    private static final Map<String, Line> LINES = new HashMap<>();
    /** Vitrine : instant imposé (secondes) pour photographier l'animation image par image ; négatif = temps réel. */
    public static float debugTime = -1F;

    private NpcTalk() {
    }

    private static String key(String speaker) {
        int dot = speaker.indexOf(" ·");
        return dot < 0 ? speaker : speaker.substring(0, dot);
    }

    public static void speak(String speaker, int millis) {
        long now = System.currentTimeMillis();
        LINES.put(key(speaker), new Line(now, now + millis));
    }

    public static void stop() {
        LINES.clear();
    }

    /** Secondes écoulées depuis le début de la réplique, ou -1 si le personnage se tait. */
    public static float time(String speaker) {
        Line l = LINES.get(key(speaker));
        if (l == null) return -1F;
        if (debugTime >= 0F) return debugTime;
        long now = System.currentTimeMillis();
        return now >= l.end ? -1F : (now - l.start) / 1000F;
    }

    /** Intensité des gestes : monte au début de la réplique, retombe à la fin. */
    public static float weight(String speaker) {
        Line l = LINES.get(key(speaker));
        float t = time(speaker);
        if (l == null || t < 0F) return 0F;
        float left = debugTime >= 0F ? 1F : (l.end - System.currentTimeMillis()) / 1000F;
        return Math.clamp(Math.min(t * 4F, left * 4F), 0F, 1F);
    }
}
