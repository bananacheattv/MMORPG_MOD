package com.mmorpg.client;

import net.minecraft.client.Minecraft;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/**
 * Visite d'une carte construite hors du jeu (-Pshowcase=tour -PquickWorld=&lt;sauvegarde&gt; -Dmmorpg.tour=&lt;fichier&gt;) :
 * chaque ligne du fichier « nom x y z lacet tangage [dimension] » place la camera puis prend une capture une fois les
 * tronçons charges et dessines. Outil de developpement des mondes d'Aeloria (tools/aeloria_worlds), jamais en jeu.
 */
public final class DevTourShowcase {
    private record View(String name, double x, double y, double z, float yaw, float pitch, String dim) {
    }

    private static final int START = 700, SETTLE = Integer.getInteger("mmorpg.tour.settle", 260);
    private static final List<View> VIEWS = new ArrayList<>();
    private static int tick;

    private DevTourShowcase() {
    }

    private static void scmd(Minecraft mc, String c) {
        var s = mc.getSingleplayerServer();
        if (s != null) s.execute(() -> s.getCommands().performPrefixedCommand(s.createCommandSourceStack().withSuppressedOutput(), c));
    }

    private static void load() {
        String file = System.getProperty("mmorpg.tour", "");
        try {
            for (String line : Files.readAllLines(Path.of(file), StandardCharsets.UTF_8)) {
                String t = line.strip();
                if (t.isEmpty() || t.startsWith("#")) continue;
                String[] p = t.split("\\s+");
                VIEWS.add(new View(p[0], Double.parseDouble(p[1]), Double.parseDouble(p[2]), Double.parseDouble(p[3]),
                        Float.parseFloat(p[4]), Float.parseFloat(p[5]), p.length > 6 ? p[6] : "minecraft:overworld"));
            }
        } catch (Exception ex) {
            com.mmorpg.MMORPG.LOGGER.error("[TOUR] fichier de visite illisible : {}", file, ex);
        }
        com.mmorpg.MMORPG.LOGGER.info("[TOUR] {} vue(s)", VIEWS.size());
    }

    public static void tick(Minecraft mc) {
        if (mc.player == null || mc.level == null) return;
        tick++;
        if (tick == 5) {
            load();
            var srv = mc.getSingleplayerServer();
            String me = mc.player.getName().getString();
            srv.execute(() -> {
                var pl = srv.getPlayerList().getPlayerByName(me);
                if (pl == null) return;
                if (com.mmorpg.character.Characters.selecting(pl)) {
                    var t = new net.minecraft.nbt.CompoundTag();
                    t.putString("action", "play");
                    t.putInt("slot", 0);
                    com.mmorpg.character.Characters.action(pl, t);
                }
                com.mmorpg.hub.CinematicManager.finish(pl);
            });
        }
        if (tick == 12 && mc.gui.screen() instanceof com.mmorpg.client.screen.CharacterSelectScreen) mc.gui.setScreen(null);
        mc.gui.toastManager().clear();
        if (tick >= 20 && tick <= START && tick % 10 == 0) com.mmorpg.client.cinematic.CinematicClient.skip();
        if (tick == START - 20) {
            mc.getWindow().setWindowed(1280, 720);
            mc.options.guiScale().set(2);
            mc.options.fov().set(Integer.getInteger("mmorpg.tour.fov", 70));
            mc.options.renderDistance().set(Integer.getInteger("mmorpg.tour.distance", 16));
            mc.resizeGui();
            scmd(mc, "gamemode spectator @a");
            scmd(mc, "time set " + System.getProperty("mmorpg.tour.time", "6000"));
            scmd(mc, "weather clear");
            scmd(mc, "gamerule doDaylightCycle false");
            if (!mc.gui.hud.isHidden()) mc.gui.hud.toggle();
        }
        if (tick < START) return;
        int rel = tick - START, i = rel / SETTLE, k = rel % SETTLE;
        if (i >= VIEWS.size()) {
            DevShowcase.stop(mc);
            return;
        }
        View v = VIEWS.get(i);
        if (k == 0 || k == SETTLE / 2) scmd(mc, String.format(Locale.ROOT, "execute in %s run tp @a %.2f %.2f %.2f %.1f %.1f", v.dim, v.x, v.y, v.z, v.yaw, v.pitch));
        if (k == SETTLE - 2) DevShowcase.shot(mc, "tour_" + v.name);
    }
}
