package com.mmorpg.client;

import com.mmorpg.client.screen.WikiScreen;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;

/** Captures de contrôle : chaque démonstration 3D du wiki, au milieu de chacune de ses trois étapes. */
public final class DevWikiScenes {
    private static int tick;
    private DevWikiScenes() {}
    public static void tick(Minecraft mc) {
        if (mc.player == null || mc.level == null || com.mmorpg.client.LoadingClient.active()) return;
        int t = ++tick; mc.gui.toastManager().clear();
        if (t < 80) com.mmorpg.client.cinematic.CinematicClient.skip();
        if (t == 80) { mc.getWindow().setWindowed(1280, 720); mc.options.guiScale().set(2); mc.resizeGui(); }
        var pages = WikiScreen.pageIds();
        int i = (t - 100) / 12;
        if (t < 100 || i >= pages.size() * 3) { if (i == pages.size() * 3 && (t - 100) % 12 == 0) mc.stop(); return; }
        String page = pages.get(i / 3); int step = i % 3;
        if ((t - 100) % 12 == 0) mc.gui.setScreen(new WikiScreen(page, step * 120 + 70));
        if ((t - 100) % 12 == 10) Screenshot.grab(mc.gameDirectory, "showcase_wiki_" + page + "_" + (step + 1) + ".png", mc.gameRenderer.mainRenderTarget(), 1, ignored -> {});
    }
}
