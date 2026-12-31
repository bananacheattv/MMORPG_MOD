package com.mmorpg.voice;

import com.google.gson.Gson;
import com.google.gson.JsonObject;
import com.mmorpg.MMORPG;
import com.mmorpg.config.ConfigManager;
import com.mmorpg.entity.NpcEntity;
import com.mmorpg.network.Net;
import com.mmorpg.network.Payloads;
import com.mmorpg.quest.QuestDef;
import com.mmorpg.world.NpcDirectory;
import net.minecraft.ChatFormatting;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.fml.loading.FMLPaths;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.server.ServerStartedEvent;
import net.neoforged.neoforge.event.server.ServerStoppingEvent;

import java.io.IOException;
import java.io.InputStreamReader;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.time.Duration;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.LinkedBlockingQueue;

/**
 * Voix des textes ecrits en jeu (dialogue d'un PNJ, lore d'une quete). Chaque texte absent des voix livrees avec le mod est envoye au
 * programme de voix (tools/voix/serveur.py, adresse dans general.json : voiceServer), garde dans config/mmorpg/voix, puis envoye au
 * joueur a qui le PNJ parle. Programme eteint : le PNJ reste muet et la file reprend des qu'il repond.
 */
@EventBusSubscriber(modid = MMORPG.MODID)
public final class AutoVoice {
    private static final int PART = 200_000, RETRY_MS = 30_000;
    private static final String[] MEN = {"h1", "h2", "h3", "h4"};

    private record Job(MinecraftServer server, String speaker, String voice, String text, String key, UUID author, int seed) {
    }

    private static Map<String, String> cast;
    private static Set<String> shipped = Set.of();
    private static final LinkedBlockingQueue<Job> QUEUE = new LinkedBlockingQueue<>();
    private static final Set<String> PENDING = ConcurrentHashMap.newKeySet(), FAILED = ConcurrentHashMap.newKeySet();
    /** Voix deja envoyees a chaque joueur depuis sa connexion : empreinte -> date du fichier. */
    private static final Map<UUID, Map<String, Long>> SENT = new HashMap<>();
    private static volatile Boolean online;
    private static Thread worker;

    private AutoVoice() {
    }

    private static Path dir() {
        return FMLPaths.CONFIGDIR.get().resolve(MMORPG.MODID).resolve("voix");
    }

    private static Path file(String key) {
        return dir().resolve(key + ".ogg");
    }

    private static boolean enabled() {
        String url = ConfigManager.general().voiceServer;
        return url != null && !url.isBlank();
    }

    private static synchronized void load() {
        if (cast != null) return;
        cast = new HashMap<>();
        try (var in = AutoVoice.class.getResourceAsStream("/assets/mmorpg/voix/index.json")) {
            if (in == null) return;
            JsonObject o = new Gson().fromJson(new InputStreamReader(in, StandardCharsets.UTF_8), JsonObject.class);
            o.getAsJsonObject("personnages").entrySet().forEach(e -> cast.put(e.getKey(), e.getValue().getAsString()));
            shipped = Set.copyOf(o.getAsJsonObject("repliques").keySet());
        } catch (Exception e) {
            MMORPG.LOGGER.error("[MMORPG] Voix : index illisible", e);
        }
    }

    /** Voix d'un PNJ : son nom, sinon le personnage dont il a l'apparence, sinon une voix d'homme choisie par son nom. */
    static String voice(MinecraftServer server, String speaker) {
        load();
        String v = cast.get(speaker);
        int dot = speaker.indexOf(" ·");
        if (v == null && dot > 0) v = cast.get(speaker.substring(0, dot));
        if (v != null) return v;
        for (CompoundTag npc : npcs(server)) {
            if (!speaker.equals(npc.getStringOr("name", ""))) continue;
            int skin = npc.getIntOr("skin", 0) - 4;
            int quest = skin < 0 || skin >= NpcEntity.AUTHORED_MODELS.length ? -1 : Arrays.asList(NpcEntity.QUEST_IDS).indexOf(NpcEntity.AUTHORED_MODELS[skin]);
            if (quest >= 0 && cast.containsKey(NpcEntity.QUEST_NAMES[quest])) return cast.get(NpcEntity.QUEST_NAMES[quest]);
        }
        return MEN[Math.floorMod(speaker.hashCode(), MEN.length)];
    }

    private static List<CompoundTag> npcs(MinecraftServer server) {
        var out = new ArrayList<CompoundTag>();
        var list = NpcDirectory.get(server).snapshot();
        for (int i = 0; i < list.size(); i++) out.add(list.getCompoundOrEmpty(i));
        return out;
    }

    private static boolean isShipped(String voice, String text) {
        for (String k : VoiceKey.candidates(text)) if (shipped.contains(voice + "/" + k)) return true;
        return false;
    }

    /** Un PNJ parle a un joueur : envoie la voix si elle existe, sinon la commande pour la prochaine fois. */
    public static void speak(ServerPlayer p, String speaker, String text) {
        if (!enabled() || text.isBlank()) return;
        var server = p.level().getServer();
        String voice = voice(server, speaker), key = VoiceKey.full(voice, text);
        if (isShipped(voice, text)) return;
        Path f = file(key);
        try {
            if (!Files.exists(f)) {
                want(server, speaker, text, null, 0);
                return;
            }
            long date = Files.getLastModifiedTime(f).toMillis();
            var sent = SENT.computeIfAbsent(p.getUUID(), u -> new HashMap<>());
            if (Long.valueOf(date).equals(sent.put(key, date))) {          // deja chez le joueur : simple ordre de lecture
                Net.toPlayer(p, new Payloads.VoiceData(key, text.hashCode(), 0, 0, new byte[0]));
                return;
            }
            byte[] data = Files.readAllBytes(f);
            int parts = Math.max(1, (data.length + PART - 1) / PART);
            for (int i = 0; i < parts; i++)
                Net.toPlayer(p, new Payloads.VoiceData(key, text.hashCode(), i, parts, Arrays.copyOfRange(data, i * PART, Math.min(data.length, (i + 1) * PART))));
        } catch (IOException e) {
            MMORPG.LOGGER.error("[MMORPG] Voix illisible : {}", f, e);
        }
    }

    /** Commande une voix si elle manque ; vrai si elle vient d'etre mise en file. */
    private static boolean want(MinecraftServer server, String speaker, String text, UUID author, int seed) {
        if (!enabled() || text == null || text.isBlank()) return false;
        String voice = voice(server, speaker), key = VoiceKey.full(voice, text);
        if (isShipped(voice, text) || seed == 0 && (Files.exists(file(key)) || FAILED.contains(key)) || !PENDING.add(key)) return false;
        FAILED.remove(key);
        QUEUE.add(new Job(server, speaker, voice, text, key, author, seed));
        start();
        return true;
    }

    /** Textes ecrits pour les PNJ : leur dialogue et ce qu'ils disent pour chaque quete ; npc vide = tous. */
    private static int scan(MinecraftServer server, String only, UUID author, int seed) {
        int n = 0;
        for (CompoundTag npc : npcs(server)) {
            String name = npc.getStringOr("name", "");
            if (name.isBlank() || !only.isEmpty() && !only.equalsIgnoreCase(name) || npc.getBooleanOr("tutorialGuide", false)) continue;
            if (want(server, name, npc.getStringOr("dialogue", ""), author, seed)) n++;
            if (npc.getIntOr("role", -1) != 0) continue;
            for (QuestDef q : ConfigManager.quests().values()) {
                boolean byId = q.npc != null && !q.npc.isEmpty(), byGroup = q.giver != null && !q.giver.isEmpty();
                if (!byId && !byGroup || byId && !q.npc.equals(npc.getStringOr("id", "")) || byGroup && !q.giver.equalsIgnoreCase(npc.getStringOr("group", ""))) continue;
                if (want(server, name, q.speech.isEmpty() ? q.description : q.speech, author, seed)) n++;
                if (want(server, name, q.speechDone, author, seed)) n++;
            }
        }
        return n;
    }

    /** Apres un enregistrement dans l'editeur : prepare les voix manquantes et previent l'auteur. */
    public static void saved(ServerPlayer author) {
        if (!enabled()) return;
        int n = scan(author.level().getServer(), "", author.getUUID(), 0);
        if (n > 0) tell(author, n + (n > 1 ? " voix en préparation…" : " voix en préparation…") + (Boolean.FALSE.equals(online) ? " Le programme de voix est éteint : elles se feront dès qu'il sera lancé." : ""), ChatFormatting.GRAY);
    }

    /** /mmorpg voix refaire : nouvelle prise de toutes les voix d'un PNJ ; renvoie leur nombre. */
    public static int redo(MinecraftServer server, String npc, UUID author) {
        return scan(server, npc, author, 1 + (int) (System.currentTimeMillis() / 1000 % 100_000));
    }

    public static List<String> speakers(MinecraftServer server) {
        return npcs(server).stream().map(t -> t.getStringOr("name", "")).filter(s -> !s.isBlank()).distinct().sorted().toList();
    }

    public static String status() {
        if (!enabled()) return "Voix automatiques désactivées (voiceServer vide dans general.json).";
        int files = 0;
        try (var s = Files.list(dir())) {
            files = (int) s.filter(f -> f.toString().endsWith(".ogg")).count();
        } catch (IOException ignored) {
            // dossier pas encore cree
        }
        return "Programme de voix : " + (ping() ? "en marche" : "éteint ou injoignable") + " (" + ConfigManager.general().voiceServer + ") · "
                + files + " prête(s) · " + PENDING.size() + " en attente · " + FAILED.size() + " ratée(s)";
    }

    private static HttpRequest.Builder request(String path) {
        var g = ConfigManager.general();
        var b = HttpRequest.newBuilder(URI.create(g.voiceServer.strip().replaceAll("/+$", "") + path));
        if (g.voiceKey != null && !g.voiceKey.isBlank()) b.header("X-Cle", g.voiceKey);
        return b;
    }

    private static HttpClient client() {
        return HttpClient.newBuilder().version(HttpClient.Version.HTTP_1_1).connectTimeout(Duration.ofSeconds(3)).build();
    }

    private static boolean ping() {
        try (var c = client()) {
            return online = c.send(request("/etat").timeout(Duration.ofSeconds(3)).GET().build(), HttpResponse.BodyHandlers.discarding()).statusCode() == 200;
        } catch (Exception e) {
            return online = false;
        }
    }

    private static synchronized void start() {
        if (worker != null && worker.isAlive()) return;
        worker = new Thread(AutoVoice::run, "MMORPG voix");
        worker.setDaemon(true);
        worker.start();
    }

    private static void run() {
        try (var http = client()) {
            while (true) {
                Job j = QUEUE.take();
                while (!attempt(http, j)) Thread.sleep(RETRY_MS);
                PENDING.remove(j.key);
            }
        } catch (InterruptedException e) {
            // arret du serveur
        }
    }

    /** Vrai si la demande est reglee (reussie ou refusee), faux s'il faut reessayer plus tard. */
    private static boolean attempt(HttpClient http, Job j) throws InterruptedException {
        try {
            JsonObject o = new JsonObject();
            o.addProperty("voix", j.voice);
            o.addProperty("texte", j.text);
            o.addProperty("graine", j.seed);
            var r = http.send(request("/voix").timeout(Duration.ofMinutes(60)).header("Content-Type", "application/json")
                    .POST(HttpRequest.BodyPublishers.ofString(o.toString())).build(), HttpResponse.BodyHandlers.ofByteArray());
            online = true;
            if (r.statusCode() == 200 && r.body().length > 4 && r.body()[0] == 'O' && r.body()[1] == 'g') {
                Files.createDirectories(dir());
                Path tmp = dir().resolve(j.key + ".tmp");
                Files.write(tmp, r.body());
                Files.move(tmp, file(j.key), StandardCopyOption.REPLACE_EXISTING);
                MMORPG.LOGGER.info("[MMORPG] Voix prete : {} ({}, {} Ko)", j.speaker, j.key, r.body().length / 1024);
                report(j, "Voix prête : " + j.speaker + ". Clique sur le PNJ pour l'écouter.", ChatFormatting.GREEN);
            } else {
                FAILED.add(j.key);
                MMORPG.LOGGER.warn("[MMORPG] Voix refusee ({}) : {} « {} »", r.statusCode(), j.speaker, j.text);
                report(j, r.statusCode() == 403 ? "Voix refusée : voiceKey ne correspond pas à la clé du programme de voix."
                        : "Voix ratée pour " + j.speaker + " : change un peu le texte ou tape /mmorpg voix refaire " + j.speaker, ChatFormatting.RED);
            }
            return true;
        } catch (IOException | IllegalArgumentException e) {
            if (!Boolean.FALSE.equals(online)) {
                MMORPG.LOGGER.info("[MMORPG] Programme de voix injoignable ({}), nouvel essai toutes les {} s : {}", ConfigManager.general().voiceServer, RETRY_MS / 1000, e.toString());
                report(j, "Le programme de voix est éteint : les voix se feront dès qu'il sera lancé.", ChatFormatting.YELLOW);
            }
            online = false;
            return false;
        }
    }

    private static void report(Job j, String text, ChatFormatting color) {
        if (j.author == null) return;
        j.server.execute(() -> {
            var p = j.server.getPlayerList().getPlayer(j.author);
            if (p != null) tell(p, text, color);
        });
    }

    private static void tell(ServerPlayer p, String text, ChatFormatting color) {
        p.sendSystemMessage(Component.literal(text).withStyle(color));
    }

    @SubscribeEvent
    public static void started(ServerStartedEvent e) {
        if (enabled()) scan(e.getServer(), "", null, 0);
    }

    @SubscribeEvent
    public static void stopping(ServerStoppingEvent e) {
        synchronized (AutoVoice.class) {
            if (worker != null) worker.interrupt();
            worker = null;
        }
        QUEUE.clear();
        PENDING.clear();
        FAILED.clear();
        SENT.clear();
        online = null;
    }

    @SubscribeEvent
    public static void left(PlayerEvent.PlayerLoggedOutEvent e) {
        SENT.remove(e.getEntity().getUUID());
    }
}
