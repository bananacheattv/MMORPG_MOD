package com.mmorpg.voice;

import com.google.gson.GsonBuilder;
import com.mmorpg.hub.CinematicConfig;
import com.mmorpg.hub.HubGuideLines;
import com.mmorpg.quest.DefaultQuests;
import com.mmorpg.quest.QuestDef;
import com.mmorpg.quest.QuestNpcPlan;
import com.mmorpg.quest.StoryBook;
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
        Map<String, QuestDef> quests = DefaultQuests.create(tier -> "parchemin_" + tier);
        // Flammeche : tutoriel et scenes
        for (String id : DefaultQuests.tutorialIds()) {
            c.add("Flammèche", quests.get(id).speech);
            c.add("Flammèche", quests.get(id).speechDone);
        }
        for (String s : FLAMMECHE) c.add("Flammèche", s);
        c.add("Ysméralde", "Regarde ! L'œuf brûlant au pied du Seuil... il bouge !");
        c.add("Ysméralde", "Il se fissure ! Recule un peu...");
        c.add("Aeloria", "Un œuf de Braise frémit près de toi... il va éclore !");
        // guides de la citadelle
        for (int g = 0; g < HubGuideLines.PAGES.length; g++)
            for (int p = 0; p < HubGuideLines.PAGES[g].length; p++) c.add(HubGuideLines.NAMES[g], HubGuideLines.spoken(g, p));
        // maitres de classe
        for (var cls : com.mmorpg.rpg.PlayerClass.values()) if (cls.isPlayable()) c.add("Maître " + cls.label, cls.description);
        // donneurs de quetes du spawn et maitre des classes
        for (var e : quests.entrySet()) {
            QuestDef q = e.getValue();
            String who = null;
            if (e.getKey().startsWith("classe_") || e.getKey().startsWith("evolution_")) who = "Maître des classes";
            for (var g : QuestNpcPlan.GIVERS) if (g.group().equals(q.giver)) who = g.name();
            if (who == null) continue;
            c.add(who, q.speech);
            c.add(who, q.speechDone);
        }
        for (var g : QuestNpcPlan.GIVERS) c.add(g.name(), NOTHING);
        c.add("Maître des classes", NOTHING);
        // PNJ du monde
        for (var e : WorldNpcData.entries()) {
            for (String id : e.quests()) {
                QuestDef q = quests.get(id);
                if (q == null) continue;
                c.add(e.name(), q.speech);
                c.add(e.name(), q.speechDone);
            }
            c.add(e.name(), com.mmorpg.quest.QuestLines.idle(e.name()));
        }
        // narrateur : cinematique d'arrivee, histoire, donjons, boss
        for (var e : JsonParser.parseString(CinematicConfig.DEFAULT).getAsJsonObject().getAsJsonArray("plans")) {
            var t = e.getAsJsonObject().getAsJsonObject("titre");
            if (t != null) c.add("Narrateur", t.get("texte").getAsString() + " — " + t.get("sous").getAsString());
        }
        for (int i = 1; i <= 20; i++) for (String l : com.mmorpg.quest.QuestLines.chapter("lore_ch" + i)) c.add("Narrateur", l);
        for (String l : StoryBook.get(StoryBook.EPILOGUE).lines()) c.add("Narrateur", l);
        for (var d : com.mmorpg.world.DungeonBuilder.DungeonType.values()) c.add("Narrateur", d.label + " — " + d.lore);
        return List.copyOf(c.out.values());
    }

    /** Reponse par defaut d'un PNJ sans quete a donner (QuestManager.talk). */
    public static final String NOTHING = "Je n'ai rien de plus à te confier pour l'instant. Reviens me voir plus tard !";

    /** Repliques de Flammeche hors quetes (MascotGuide, FlammecheScenes, QuestManager). */
    private static final String[] FLAMMECHE = {
            "Croaa ! ... Je veux dire : salut ! Je m'appelle Flammèche, et je te suis partout !",
            "Bienvenue sur Aeloria ! Deviens un héros de niveau 100 : quêtes, donjons, guildes et arènes t'attendent. Ouvre le Wiki pour découvrir chaque activité.",
            "Tu as réussi «» ! Clique sur moi pour ta récompense.",
            "Bravo ! Reviens me voir pour ta récompense.",
            "Tu connais déjà les premières étapes ! Consulte le Wiki pour découvrir les activités, puis suis tes quêtes. Donjons, guildes et arènes t'attendent sur le chemin du niveau 100.",
            "Je retourne au Seuil... On se reverra, promis !",
            "Regarde-moi ! Un vrai dragon de Braise, comme toi tu es devenu une légende !",
            "Tu as senti ça ? Ton Éveil m'a fait grandir aussi !"};

    public static void main(String[] args) throws Exception {
        Path file = Path.of(args.length > 0 ? args[0] : "tools/voix/catalogue.json");
        Files.writeString(file, new GsonBuilder().setPrettyPrinting().disableHtmlEscaping().create().toJson(build()) + "\n", StandardCharsets.UTF_8);
        System.out.println(build().size() + " repliques -> " + file);
    }
}
