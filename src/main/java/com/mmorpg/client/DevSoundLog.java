package com.mmorpg.client;

import com.mmorpg.MMORPG;
import net.minecraft.client.Camera;
import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;

import java.util.Locale;

/**
 * Journal des sons reellement joues par le client (developpement, -Dmmorpg.sndlog=true) : une ligne [SNDLOG] par son avec
 * le tick client (meme compteur que les vitrines qui capturent une image par tick), le fichier choisi, volume, hauteur,
 * position, portee et position de la camera. tools/mob_sfx/remix_video.py s'en sert pour poser la vraie bande son
 * (attenuation lineaire de Minecraft) sur une video tournee sous Xvfb, qui n'a pas de sortie audio.
 */
@EventBusSubscriber(modid = MMORPG.MODID, value = Dist.CLIENT)
public final class DevSoundLog {
    private static final boolean ON = Boolean.getBoolean("mmorpg.sndlog");
    private static int tick;
    private static boolean listening;

    private DevSoundLog() {
    }

    @SubscribeEvent
    public static void onTick(ClientTickEvent.Post event) {
        if (!ON) return;
        Minecraft mc = Minecraft.getInstance();
        if (!listening) {
            listening = true;
            mc.getSoundManager().addListener((sound, events, range) -> log(mc, sound, range));
            MMORPG.LOGGER.info("[SNDLOG] ecoute active");
        }
        if (mc.player != null && mc.level != null) tick++;
    }

    private static void log(Minecraft mc, SoundInstance s, float range) {
        if (s.getSound() == null) return;
        Camera cam = mc.gameRenderer.mainCamera();
        var c = cam.position();
        MMORPG.LOGGER.info(String.format(Locale.ROOT, "[SNDLOG] %d %s %.3f %.3f %.2f %.2f %.2f %.1f %s %.2f %.2f %.2f",
                DevAnimShowcase.frameIndex() >= 0 ? DevAnimShowcase.frameIndex() : tick,
                s.getSound().getLocation(), s.getVolume(), s.getPitch(), s.getX(), s.getY(), s.getZ(), range,
                s.isRelative() ? "rel" : "abs", c.x, c.y, c.z));
    }
}
