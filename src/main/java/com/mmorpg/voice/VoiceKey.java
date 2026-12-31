package com.mmorpg.voice;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;
import java.util.List;
import java.util.regex.Pattern;

/**
 * Lien entre une replique affichee et son enregistrement : l'empreinte du texte. Un texte modifie n'a donc plus de voix (silence)
 * plutot qu'une voix qui dit autre chose. Donnees pures, partagees avec tools/voix (meme calcul dans voix.py).
 */
public final class VoiceKey {
    private static final Pattern COLOR = Pattern.compile("§.");
    private static final Pattern QUOTED = Pattern.compile("«[^»]*»");
    private static final Pattern SPACES = Pattern.compile("[\\s\\u00A0\\u202F]+");

    private VoiceKey() {
    }

    /** Partie parlee d'un texte : le premier paragraphe (la suite est de l'aide : objectif, region, « Clique sur moi »). */
    public static String spoken(String text) {
        int cut = text.indexOf("\n\n");
        String s = cut < 0 ? text : text.substring(0, cut);
        return SPACES.matcher(COLOR.matcher(s).replaceAll("").replace('’', '\'')).replaceAll(" ").strip();
    }

    /** Empreinte d'un texte deja reduit a sa partie parlee. */
    private static String hash(String spoken) {
        try {
            byte[] d = MessageDigest.getInstance("SHA-1").digest(spoken.getBytes(StandardCharsets.UTF_8));
            return HexFormat.of().formatHex(d, 0, 6);
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException(e);
        }
    }

    public static String of(String text) {
        return hash(spoken(text));
    }

    /** Empreinte d'un texte ecrit en jeu : la voix et tous les paragraphes. */
    public static String full(String voice, String text) {
        return hash("jeu|" + voice + "|" + SPACES.matcher(COLOR.matcher(text).replaceAll("").replace('’', '\'')).replaceAll(" ").strip());
    }

    /** Empreintes a essayer : le texte exact, puis le meme texte sans le contenu des guillemets (« nom de quete »). */
    public static List<String> candidates(String text) {
        String s = spoken(text), masked = QUOTED.matcher(s).replaceAll("«»");
        return masked.equals(s) ? List.of(hash(s)) : List.of(hash(s), hash(masked));
    }
}
