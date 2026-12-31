package com.mmorpg.client;

import com.mmorpg.MMORPG;
import com.mmorpg.client.hud.BossTitleCard;
import com.mmorpg.client.screen.HubGuideScreen;
import com.mmorpg.network.Payloads.AreaEntry;
import com.mmorpg.server.MascotGuide;
import com.mmorpg.voice.VoiceCatalog;
import net.minecraft.client.Minecraft;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.sounds.SoundSource;

import java.util.UUID;

/**
 * Essai des voix en jeu (-Pshowcase=voix) : toutes les repliques du catalogue ont un fichier, puis bulle d'un PNJ, entree de donjon,
 * apparition d'un boss, guide de la citadelle et cinematique. Lignes « VOIXTEST » dans le journal. Outil de developpement.
 */
public final class DevVoiceShowcase {
    private static final int START = 420;
    private static int tick;

    private DevVoiceShowcase() {
    }

    private static void log(String s, Object... a) {
        MMORPG.LOGGER.info("VOIXTEST " + s, a);
    }

    private static void state(Minecraft mc, String name, String speaker) {
        log("{} : joue=[{}] anim={} musique={}", name, VoiceClient.debugState(), NpcTalk.time(speaker), VoiceClient.musicFactor());
        DevShowcase.shot(mc, "voix_" + name);
    }

    public static void tick(Minecraft mc) {
        if (mc.player == null || mc.level == null) return;
        tick++;
        mc.gui.toastManager().clear();
        int t = tick - START;
        var server = mc.getSingleplayerServer();
        if (t == 0) {
            for (SoundSource s : SoundSource.values())
                if (s != SoundSource.MASTER && s != SoundSource.VOICE) mc.options.getSoundSourceOptionInstance(s).set(0.0);
            int ok = 0, total = 0;
            for (var e : VoiceCatalog.build()) {
                total++;
                if (VoiceClient.duration(e.who(), e.text()) > 0) ok++;
                else log("muette : {} « {} »", e.who(), e.text());
            }
            log("catalogue : {}/{} repliques doublees", ok, total);
        }
        if (t == 20 && server != null) server.execute(() -> MascotGuide.say(server.getPlayerList().getPlayers().getFirst(), "Sélène", VoiceCatalog.NOTHING));
        if (t == 50) state(mc, "pnj", "Sélène");
        if (t == 200) AreaEntryClient.start(new AreaEntry("Crypte Gobeline", "Niveau 5 et plus", AreaEntry.DUNGEON, 0xFFC868,
                com.mmorpg.world.DungeonBuilder.DungeonType.values()[1].lore));
        if (t == 240) state(mc, "donjon", "Narrateur");
        if (t == 420) BossTitleCard.trigger(UUID.randomUUID(), "geodrax", "Géodrax, le Cœur de la Géode", 20);
        if (t == 470) state(mc, "boss", "Narrateur");
        if (t == 620) {
            CompoundTag d = new CompoundTag();
            d.putInt("guide", 0);
            d.putInt("entity", -1);
            mc.gui.setScreen(new HubGuideScreen(d));
        }
        if (t == 660) state(mc, "guide", "Sélène");
        if (t == 700) mc.gui.setScreen(null);
        if (t == 710) log("guide ferme : joue=[{}]", VoiceClient.debugState());
        if (t == 720) {
            CompoundTag c = new CompoundTag();
            c.putLong("origin", mc.player.blockPosition().asLong());
            c.putString("json", com.mmorpg.hub.CinematicConfig.shortened(com.mmorpg.hub.CinematicConfig.load()));
            com.mmorpg.client.cinematic.CinematicClient.start(c);
        }
        if (t > 730 && t < 1500 && t % 40 == 0) state(mc, "cinematique_" + t, "Narrateur");
        if (t == 1500) {
            log("fin");
            mc.stop();
        }
    }
}
