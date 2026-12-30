package com.mmorpg.client;

import com.mmorpg.dungeon.InstanceManager;
import com.mmorpg.world.DungeonBuilder.DungeonType;
import net.minecraft.client.Minecraft;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * Prises de vue des donjons en jeu (-Pshowcase=donjons -Dmmorpg.donjons=&lt;fichier&gt;) : chaque ligne « donjon nom x y z lacet tangage
 * [champ [ticks]] » (coordonnees du plan) construit au besoin l'exemplaire, place la camera puis capture (moins de 10 ticks : image d'un travelling, camera deplacee sans attendre). « cmd ... » lance une commande serveur
 * et « ecran carte » ouvre la carte.
 * Les noms « sol... » et « chute... » jouent un vrai joueur en survie (chutes dans les vides) et notent ou il se trouve. Un nom « apparition... » filme la venue du boss devant un vrai joueur. Outil de developpement, jamais en jeu.
 */
public final class DevDonjonShowcase {
    private record Shot(String dungeon, String name, double x, double y, double z, float yaw, float pitch, int fov, int ticks) {
    }

    private static final int START = 420, SETTLE = Integer.getInteger("mmorpg.donjons.settle", 90);
    private static final List<Shot> SHOTS = new ArrayList<>();
    private static final Map<String, String> SLOTS = new HashMap<>();
    private static int tick, index = -1, wait;

    private DevDonjonShowcase() {
    }

    private static void scmd(Minecraft mc, String c) {
        var s = mc.getSingleplayerServer();
        if (s != null) s.execute(() -> s.getCommands().performPrefixedCommand(s.createCommandSourceStack().withSuppressedOutput(), c));
    }

    private static boolean real(Shot s) {
        return s.name.startsWith("sol") || s.name.startsWith("chute");
    }

    private static void load() {
        try {
            for (String line : Files.readAllLines(Path.of(System.getProperty("mmorpg.donjons", "")), StandardCharsets.UTF_8)) {
                String[] p = line.strip().split("\\s+");
                if (p.length < 7 || p[0].startsWith("#")) continue;
                SHOTS.add(new Shot(p[0], p[1], Double.parseDouble(p[2]), Double.parseDouble(p[3]), Double.parseDouble(p[4]), Float.parseFloat(p[5]), Float.parseFloat(p[6]), p.length > 7 ? Integer.parseInt(p[7]) : 80, p.length > 8 ? Integer.parseInt(p[8]) : SETTLE));
            }
        } catch (Exception e) {
            com.mmorpg.MMORPG.LOGGER.error("[DONJONS] fichier de vues illisible", e);
        }
    }

    public static void tick(Minecraft mc) {
        if (mc.player == null || mc.level == null) return;
        tick++;
        var srv = mc.getSingleplayerServer();
        String me = mc.player.getName().getString();
        if (tick == 5) {
            load();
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
            mc.options.renderDistance().set(12);
            mc.resizeGui();
            scmd(mc, "gamemode spectator @a");
            if (!mc.gui.hud.isHidden()) mc.gui.hud.toggle();
        }
        if (tick < START) return;
        if (wait > 0) {
            Shot cur = SHOTS.get(index);
            if (cur.name.startsWith("apparition")) {
                if (--wait % 2 == 0) DevShowcase.shot(mc, String.format(Locale.ROOT, "donjon_%s_%s_%03d", cur.dungeon, cur.name, (cur.ticks - wait) / 2));
            } else if (--wait == 2) {
                if (real(cur)) {
                    String[] o = SLOTS.get(cur.dungeon).split(",");
                    com.mmorpg.MMORPG.LOGGER.info("[CHUTE] {} : joueur en plan {} {} {}", cur.name, mc.player.getX() - Integer.parseInt(o[0]), mc.player.getY() - Integer.parseInt(o[1]) + 1, mc.player.getZ() - Integer.parseInt(o[2]));
                }
                DevShowcase.shot(mc, "donjon_" + cur.dungeon + "_" + cur.name);
            }
            return;
        }
        if (index + 1 >= SHOTS.size()) {
            DevShowcase.stop(mc);
            return;
        }
        Shot s = SHOTS.get(index + 1);
        String at = SLOTS.get(s.dungeon);
        if (at == null) {
            SLOTS.put(s.dungeon, "");
            srv.execute(() -> {
                String pool = InstanceManager.pool(DungeonType.byId(s.dungeon), 0);
                InstanceManager.allocate(srv, pool, "vitrine");
                SLOTS.put(s.dungeon, InstanceManager.debugSlot(srv, pool, InstanceManager.count(srv, pool) - 1));
            });
            return;
        }
        if (at.isEmpty()) return;
        index++;
        wait = s.ticks;
        String[] o = at.split(",");
        // « apparition » : vrai joueur dans l'antre, le boss surgit comme en partie ; HUD visible, une image tous les 2 ticks
        scmd(mc, real(s) ? "gamemode survival @a" : s.name.startsWith("apparition") ? "gamemode creative @a" : "gamemode spectator @a");
        if (mc.gui.hud.isHidden() == (real(s) || s.name.startsWith("apparition"))) mc.gui.hud.toggle();
        mc.options.fov().set(s.fov);
        if (s.ticks < 10) {
            mc.player.snapTo(Integer.parseInt(o[0]) + s.x, Integer.parseInt(o[1]) - 1 + s.y, Integer.parseInt(o[2]) + s.z, s.yaw, s.pitch);
            return;
        }
        scmd(mc, String.format(Locale.ROOT, "execute in mmorpg:donjons run tp @a %.2f %.2f %.2f %.1f %.1f", Integer.parseInt(o[0]) + s.x, Integer.parseInt(o[1]) - 1 + s.y, Integer.parseInt(o[2]) + s.z, s.yaw, s.pitch));
    }
}
