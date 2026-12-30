package com.mmorpg.voice;

import com.google.gson.GsonBuilder;
import com.mmorpg.hub.CinematicConfig;
import com.mmorpg.hub.HubGuideLines;
import com.mmorpg.quest.QuestNpcPlan;
import com.mmorpg.quest.WorldNpcData;
import com.google.gson.JsonParser;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Catalogue de tout ce qui se dit a voix haute : personnage, texte affiche et empreinte. Ecrit par « gradlew voiceCatalog » dans
 * tools/voix/catalogue.json, lu par tools/voix/voix.py. Donnees pures (aucune classe Minecraft).
 */
public final class VoiceCatalog {
    /** Une replique. @param who personnage, comme dans le jeu @param text partie parlee @param key empreinte */
    public record Entry(String who, String text, String key) {
    }

    private final Map<String, Entry> out = new LinkedHashMap<>();

    private VoiceCatalog() {
    }

    private void add(String who, String text) {
        String s = VoiceKey.spoken(text);
        if (!s.isEmpty()) out.putIfAbsent(who + "|" + VoiceKey.of(s), new Entry(who, s, VoiceKey.of(s)));
    }

    public static List<Entry> build() {
        var c = new VoiceCatalog();
        // Flammeche, quand un operateur la reactive (/mascotte)
        for (String s : FLAMMECHE) c.add("Flammèche", s);
        // guides de la citadelle
        for (int g = 0; g < HubGuideLines.PAGES.length; g++)
            for (int p = 0; p < HubGuideLines.PAGES[g].length; p++) c.add(HubGuideLines.NAMES[g], HubGuideLines.spoken(g, p));
        // maitres de classe
        for (var cls : com.mmorpg.rpg.PlayerClass.values()) if (cls.isPlayable()) c.add("Maître " + cls.label, cls.description);
        for (var g : QuestNpcPlan.GIVERS) c.add(g.name(), NOTHING);
        c.add("Maître des classes", NOTHING);
        for (String name : PNJ_PERSO) c.add(name, NOTHING);
        // PNJ du monde
        for (var e : WorldNpcData.entries()) c.add(e.name(), com.mmorpg.quest.QuestLines.idle(e.name()));
        // narrateur : cinematique d'arrivee, donjons, boss
        for (var e : JsonParser.parseString(CinematicConfig.DEFAULT).getAsJsonObject().getAsJsonArray("plans")) {
            var t = e.getAsJsonObject().getAsJsonObject("titre");
            if (t != null) c.add("Narrateur", t.get("texte").getAsString() + " — " + t.get("sous").getAsString());
        }
        for (var d : com.mmorpg.world.DungeonBuilder.DungeonType.values()) c.add("Narrateur", d.label + " — " + d.lore);
        for (var m : com.mmorpg.config.DefaultMobs.create().values()) if (m.boss) c.add("Narrateur", m.displayName);
        return List.copyOf(c.out.values());
    }

    /** Reponse par defaut d'un PNJ sans quete a donner (QuestManager.talk). */
    public static final String NOTHING = "Je n'ai rien de plus à te confier pour l'instant. Reviens me voir plus tard !";

    /** Ce que Flammeche dit encore depuis la suppression des quetes (MascotGuide, FlammecheScenes, QuestManager). */
    private static final String[] FLAMMECHE = {
            "Bienvenue sur Aeloria ! Deviens un héros de niveau 100 : quêtes, donjons, guildes et arènes t'attendent. Ouvre le Wiki pour découvrir chaque activité.",
            "Tu connais déjà les premières étapes ! Consulte le Wiki pour découvrir les activités, puis suis tes quêtes. Donjons, guildes et arènes t'attendent sur le chemin du niveau 100.",
            "Je retourne au Seuil... On se reverra, promis !",
            "Regarde-moi ! Un vrai dragon de Braise, comme toi tu es devenu une légende !",
            "Tu as senti ça ? Ton Éveil m'a fait grandir aussi !"};

    /** PNJ a poser avec /mmorpg pnj perso (memes noms que NpcEntity.QUEST_NAMES). */
    private static final String[] PNJ_PERSO = {"Sélène", "Kaël", "Borin", "Élyra", "Néria", "Maëlys", "Orin", "Lysandre", "Érian", "Capitaine Vaël",
            "Thorgal", "Brenn", "Orion", "Sora", "Ashe", "Maître des classes", "Maître Guerrier", "Maître Mage", "Maître Archer", "Maître Paladin"};

    public static void main(String[] args) throws Exception {
        Path file = Path.of(args.length > 0 ? args[0] : "tools/voix/catalogue.json");
        Files.writeString(file, new GsonBuilder().setPrettyPrinting().disableHtmlEscaping().create().toJson(build()) + "\n", StandardCharsets.UTF_8);
        System.out.println(build().size() + " repliques -> " + file);
    }
}
