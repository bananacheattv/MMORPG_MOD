package com.mmorpg.client;

import com.google.gson.Gson;
import com.google.gson.JsonObject;
import com.mmorpg.MMORPG;
import com.mmorpg.network.Payloads;
import com.mmorpg.voice.VoiceKey;
import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.sounds.AbstractTickableSoundInstance;
import net.minecraft.client.resources.sounds.Sound;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.client.sounds.AudioStream;
import net.minecraft.client.sounds.JOrbisAudioStream;
import net.minecraft.client.sounds.SoundBufferLibrary;
import net.minecraft.client.sounds.SoundManager;
import net.minecraft.client.sounds.WeighedSoundEvents;
import net.minecraft.resources.Identifier;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.util.valueproviders.ConstantFloat;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.ClientTickEvent;

import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.CompletableFuture;

/**
 * Voix des personnages (assets/mmorpg/voix/index.json, fichiers sounds/voix/&lt;voix&gt;/&lt;empreinte&gt;.ogg, produits par tools/voix).
 * Une seule voix a la fois : une nouvelle replique coupe la precedente. Le volume est le curseur « Voix » des options de son de
 * Minecraft, et la musique du mod baisse tant qu'un personnage parle.
 */
@EventBusSubscriber(modid = MMORPG.MODID, value = Dist.CLIENT)
public final class VoiceClient {
    /** Personnage qui raconte : cinematiques, cartes de chapitre, entrees de donjon, apparition des boss. */
    public static final String NARRATOR = "Narrateur";
    private static final String INDEX = "/assets/mmorpg/voix/index.json";
    private static final float DUCKED = 0.4F;

    private static Map<String, String> cast;
    private static Map<String, Integer> lines;
    private static Line current;
    private static final Map<String, byte[]> received = new HashMap<>();
    private static final ByteArrayOutputStream incoming = new ByteArrayOutputStream();
    private static float duck = 1F;

    private VoiceClient() {
    }

    private static void load() {
        if (cast != null) return;
        cast = new HashMap<>();
        lines = new HashMap<>();
        try (var in = VoiceClient.class.getResourceAsStream(INDEX)) {
            if (in == null) return;
            Reader r = new InputStreamReader(in, StandardCharsets.UTF_8);
            JsonObject o = new Gson().fromJson(r, JsonObject.class);
            o.getAsJsonObject("personnages").entrySet().forEach(e -> cast.put(e.getKey(), e.getValue().getAsString()));
            o.getAsJsonObject("repliques").entrySet().forEach(e -> lines.put(e.getKey(), e.getValue().getAsInt()));
        } catch (Exception e) {
            MMORPG.LOGGER.error("[MMORPG] Voix : index illisible, les personnages restent muets", e);
        }
    }

    /** Voix d'un personnage : nom complet (« Orin · Artisan de la cité »), sinon le nom avant le point median. */
    private static String voice(String speaker) {
        String v = cast.get(speaker);
        if (v != null) return v;
        int dot = speaker.indexOf(" ·");
        return dot < 0 ? null : cast.get(speaker.substring(0, dot));
    }

    /** Fichier de la replique (« voix/empreinte »), ou null si elle n'est pas doublee. */
    private static String find(String speaker, String text) {
        load();
        String v = voice(speaker);
        if (v == null || text.isBlank()) return null;
        for (String k : VoiceKey.candidates(text)) if (lines.containsKey(v + "/" + k)) return v + "/" + k;
        return null;
    }

    /** Duree de la replique en millisecondes (0 : pas doublee). */
    public static int duration(String speaker, String text) {
        String id = find(speaker, text);
        return id == null ? 0 : lines.get(id);
    }

    /** Dit la replique et coupe la precedente ; renvoie sa duree en millisecondes (0 : pas doublee). */
    public static int say(String speaker, String text) {
        stop();
        String id = find(speaker, text);
        if (id == null) return 0;
        var sounds = Minecraft.getInstance().getSoundManager();
        current = new Line(id);
        sounds.play(current);
        NpcTalk.speak(speaker, lines.get(id));      // animations du PNJ calees sur la voix
        MMORPG.LOGGER.debug("[MMORPG] Voix : {} -> {} (lecture = {})", speaker, id, sounds.isActive(current));
        return lines.get(id);
    }

    /** Voix fabriquee par le serveur (texte ecrit en jeu) : gardee jusqu'a la deconnexion, dite si son texte est encore affiche. */
    public static void receive(Payloads.VoiceData p) {
        if (p.parts() > 0) {
            if (p.part() == 0) incoming.reset();
            incoming.writeBytes(p.data());
            if (p.part() + 1 < p.parts()) return;
            received.put(p.key(), incoming.toByteArray());
            incoming.reset();
        }
        byte[] ogg = received.get(p.key());
        if (ogg == null) return;
        int ms = oggMillis(ogg);
        if (!MascotDialogClient.voiced(p.line(), ms)) return;
        stop();
        current = new Line(p.key(), ogg);
        Minecraft.getInstance().getSoundManager().play(current);
        NpcTalk.speak(MascotDialogClient.speaker(), ms);
    }

    /** Duree d'un OGG Vorbis : position de la derniere page / frequence (en-tete d'identification). */
    private static int oggMillis(byte[] b) {
        var le = java.nio.ByteBuffer.wrap(b).order(java.nio.ByteOrder.LITTLE_ENDIAN);
        int rate = b.length > 44 ? le.getInt(40) : 0;
        for (int i = b.length - 27; rate > 0 && i >= 0; i--)
            if (b[i] == 'O' && b[i + 1] == 'g' && b[i + 2] == 'g' && b[i + 3] == 'S') return (int) (le.getLong(i + 6) * 1000 / rate);
        return 0;
    }

    public static int narrate(String text) {
        return say(NARRATOR, text);
    }

    public static void stop() {
        if (current != null) current.fadeOut();
        current = null;
        NpcTalk.stop();
    }

    /** Test automatique : fichier en cours de lecture (vide : silence). */
    public static String debugState() {
        return current != null && Minecraft.getInstance().getSoundManager().isActive(current) ? current.id : "";
    }

    /** Facteur applique a la musique du mod : baisse pendant qu'un personnage parle. */
    public static float musicFactor() {
        return duck;
    }

    @SubscribeEvent
    public static void onTick(ClientTickEvent.Post event) {
        if (current != null && current.age > 10 && !Minecraft.getInstance().getSoundManager().isActive(current)) current = null;
        boolean audible = current != null && Minecraft.getInstance().options.getSoundSourceVolume(SoundSource.VOICE) > 0F;
        duck = Mth.approach(duck, audible ? DUCKED : 1F, audible ? 0.08F : 0.03F);
    }

    @SubscribeEvent
    public static void onLogout(ClientPlayerNetworkEvent.LoggingOut event) {
        received.clear();
        stop();
    }

    private static final class Line extends AbstractTickableSoundInstance {
        private static final int FADE_TICKS = 4;
        final String id;
        int age;
        private int out = -1;

        /** Fichier recu du serveur, sinon null (fichier du mod). */
        private final byte[] ogg;

        Line(String id) {
            this(id, null);
        }

        Line(String id, byte[] ogg) {
            super(SoundEvent.createVariableRangeEvent(MMORPG.id("voix/" + id)), SoundSource.VOICE, RandomSource.create());
            this.id = id;
            this.ogg = ogg;
            this.relative = true;
            this.attenuation = SoundInstance.Attenuation.NONE;
        }

        /** Le fichier est designe directement : pas d'entree dans sounds.json pour chaque replique. */
        @Override
        public WeighedSoundEvents getOrResolve(SoundManager manager) {
            if (soundEvent != null) return soundEvent;
            Identifier file = MMORPG.id("voix/" + id);
            this.sound = new Sound(file, ConstantFloat.of(1F), ConstantFloat.of(1F), 1, Sound.Type.FILE, true, false, 16);
            this.soundEvent = new WeighedSoundEvents(file, null);
            this.soundEvent.addSound(sound);
            return soundEvent;
        }

        @Override
        public CompletableFuture<AudioStream> getStream(SoundBufferLibrary library, Sound sound, boolean looping) {
            if (ogg == null) return super.getStream(library, sound, looping);
            try {
                return CompletableFuture.completedFuture(new JOrbisAudioStream(new ByteArrayInputStream(ogg)));
            } catch (IOException e) {
                return CompletableFuture.failedFuture(e);
            }
        }

        void fadeOut() {
            if (out < 0) out = 0;
        }

        @Override
        public void tick() {
            age++;
            if (out < 0) return;
            this.volume = Math.max(0.0001F, 1F - (float) ++out / FADE_TICKS);
            if (out >= FADE_TICKS) this.stop();
        }
    }
}
