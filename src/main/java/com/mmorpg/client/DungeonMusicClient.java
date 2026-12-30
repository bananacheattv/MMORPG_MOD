package com.mmorpg.client;

import com.mmorpg.MMORPG;
import com.mmorpg.client.cinematic.CinematicClient;
import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.sounds.AbstractTickableSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.sound.PlaySoundEvent;

/**
 * Musique d'ambiance des donjons, des mines et des plaines (assets/mmorpg/sounds/music/donjon_*.ogg, voir tools/build_music.py) : le serveur indique la piste
 * quand le joueur entre dans un donjon, dans l'antre d'un boss, ou en sort (piste vide). Les pistes se succedent en fondu, et les
 * musiques de Minecraft sont coupees tant qu'une piste joue. Chaque donjon a son propre morceau : joue en entier, il laisse place a un
 * silence de 15 a 35 s (les bruits du donjon) avant de reprendre, comme la musique de Minecraft ; l'antre du boss a son propre theme epique
 * (« boss_<donjon> »), qui tourne en boucle.
 */
@EventBusSubscriber(modid = MMORPG.MODID, value = Dist.CLIENT)
public final class DungeonMusicClient {
    private static String wanted = "";
    private static Track music;
    /** Ticks consecutifs ou le moteur de son ne joue plus la piste (Minecraft coupe tous les sons au changement de dimension). */
    private static int silent;
    /** Silence entre deux lectures d'un morceau de donjon (ticks restants), et piste qu'il precede. */
    private static int pause;
    private static String pauseTrack = "";
    private static final RandomSource RNG = RandomSource.create();

    private DungeonMusicClient() {
    }

    /** Piste demandee par le serveur (nom d'un donjon, « boss_<donjon> », « boss », « mines », « plaines », ou vide pour arreter). */
    public static void set(String track) {
        wanted = track == null ? "" : track;
    }

    /** Test automatique : piste voulue et piste qui joue. */
    public static String debugState() {
        return "voulue « " + wanted + " » ; joue « " + (music == null ? "" : music.track + (music.leaving() ? " (fondu de sortie)" : "")) + " »" + (pause > 0 ? " ; silence " + pause / 20 + " s" : "");
    }

    private static boolean active(Minecraft mc) {
        return !wanted.isEmpty() && mc.level != null && mc.player != null && !CinematicClient.active();
    }

    @SubscribeEvent
    public static void onTick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        boolean want = active(mc);
        if (music != null && music.isStopped()) music = null;
        if (music != null) {
            if (mc.getSoundManager().isActive(music)) silent = 0;
            else if (++silent > 20) {
                // morceau joue jusqu'au bout : un silence avant de le reprendre (coupe tot = changement de dimension : reprise immediate)
                if (!music.isLooping() && !music.leaving() && music.age > 600) {
                    pause = 300 + RNG.nextInt(400);
                    pauseTrack = music.track;
                    MMORPG.LOGGER.info("[MMORPG] Musique de donjon : {} terminee, silence de {} s", pauseTrack, pause / 20);
                }
                music = null;
                silent = 0;
            }
        }
        if (pause > 0) {
            if (!want || !pauseTrack.equals(wanted)) pause = 0;
            else if (--pause > 0) return;
        }
        if (music != null && (!want || !music.track.equals(wanted))) music.fadeOut();
        if (want && (music == null || music.leaving())) {
            if (music == null || !music.track.equals(wanted)) {
                Track fresh = new Track(wanted);
                mc.getSoundManager().play(fresh);
                MMORPG.LOGGER.info("[MMORPG] Musique de donjon : {} (lecture = {})", wanted, mc.getSoundManager().isActive(fresh));
                if (music != null) music.fadeOut();
                music = fresh;
            }
        }
    }

    @SubscribeEvent
    public static void onLogout(ClientPlayerNetworkEvent.LoggingOut event) {
        wanted = "";
        pause = 0;
        if (music != null) music.fadeOut();
    }

    /** Tant qu'une piste de donjon est voulue, aucune autre musique que la sienne. */
    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void onPlaySound(PlaySoundEvent event) {
        if (event.getSound() != null && event.getSound().getSource() == SoundSource.MUSIC && !(event.getSound() instanceof Track) && active(Minecraft.getInstance())) {
            event.setSound(null);
        }
    }

    private static final class Track extends AbstractTickableSoundInstance {
        private static final float FADE_IN_TICKS = 100F;
        /** Pistes qui tournent en boucle sans silence (combat de boss, grandes cartes) ; les morceaux de donjon, eux, respirent. */
        private static boolean loops(String track) {
            return track.startsWith("boss") || track.equals("mines") || track.equals("plaines");
        }

        private static final float FADE_OUT_TICKS = 60F;
        final String track;
        int age;
        private int out = -1;

        Track(String track) {
            super(SoundEvent.createVariableRangeEvent(MMORPG.id(track.equals("mines") || track.equals("plaines") ? track + ".ambiance" : "dungeon." + track)), SoundSource.MUSIC, RandomSource.create());
            this.track = track;
            this.looping = loops(track);
            this.delay = 0;
            this.volume = 0.0001F;
            this.relative = true;
            this.attenuation = SoundInstance.Attenuation.NONE;
        }

        void fadeOut() {
            if (out < 0) out = 0;
        }

        boolean leaving() {
            return out >= 0;
        }

        @Override
        public void tick() {
            age++;
            float v = Mth.clamp(age / FADE_IN_TICKS, 0F, 1F);
            v = v * v * (3F - 2F * v);
            if (out >= 0) {
                out++;
                v *= 1F - Mth.clamp(out / FADE_OUT_TICKS, 0F, 1F);
                if (out >= FADE_OUT_TICKS) {
                    this.stop();
                    return;
                }
            }
            this.volume = Math.max(0.0001F, v * 0.85F * ClientConfig.ambientMusic() * VoiceClient.musicFactor());
        }

        @Override
        public boolean canStartSilent() {
            return true;
        }
    }
}
