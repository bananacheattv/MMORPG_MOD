package com.mmorpg.client;

import net.minecraft.client.Minecraft;

/** Vitrine des trophées 3D de gardiens (-Pshowcase=trophees) : 10 trophées sur piédestaux, vus de face puis de 3/4. */
final class DevTrophyShowcase {
    private static int tick, wait;
    private static boolean loadingSeen;
    private static net.minecraft.core.BlockPos base;

    private DevTrophyShowcase() {}

    static void phase(Minecraft mc, String me) {
        if (com.mmorpg.client.LoadingClient.active()) { loadingSeen = true; wait = 0; return; }
        if (tick == 0 && mc.gui.screen() instanceof com.mmorpg.client.screen.CharacterSelectScreen cs) {
            if (++wait == 40) try { var m = cs.getClass().getDeclaredMethod("play"); m.setAccessible(true); m.invoke(cs); } catch (Exception ex) { throw new RuntimeException(ex); }
            return;
        }
        if (tick == 0 && (mc.gui.screen() != null || com.mmorpg.client.cinematic.CinematicClient.active())) { if (com.mmorpg.client.cinematic.CinematicClient.active()) wait = 0; return; }
        if (!loadingSeen && ++wait < 1800) return;
        int t = ++tick;
        if (mc.level == null || mc.player == null) return;
        if (t == 5) mc.getWindow().setWindowed(1280, 720);
        if (t == 20) { base = mc.player.blockPosition(); srv(mc, "time set day"); srv(mc, "weather clear"); }
        var p = base;
        if (p == null) return;
        if (t == 30) {
            int y = p.getY();
            srv(mc, "fill " + (p.getX() - 11) + " " + y + " " + (p.getZ() + 2) + " " + (p.getX() + 11) + " " + (y + 6) + " " + (p.getZ() + 13) + " minecraft:air");
            srv(mc, "fill " + (p.getX() - 11) + " " + (y - 1) + " " + (p.getZ() + 2) + " " + (p.getX() + 11) + " " + (y - 1) + " " + (p.getZ() + 13) + " minecraft:polished_deepslate");
            for (int i = 0; i < 10; i++) {
                int x = p.getX() - 8 + 4 * (i % 5), z = p.getZ() + (i < 5 ? 5 : 10);
                srv(mc, "setblock " + x + " " + y + " " + z + " minecraft:chiseled_deepslate");
                srv(mc, "summon minecraft:item_display " + (x + .5) + " " + (y + 1) + " " + (z + .5) + " {item:{id:\"mmorpg:trophee_boss_" + i + "\",count:1},item_display:\"fixed\",transformation:{translation:[0f,.75f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[1.5f,1.5f,1.5f]}}");
            }
        }
        if (t == 40) { mc.player.setYRot(0); mc.player.setXRot(20); }
        if (t == 120) DevShowcase.shot(mc, "trophees_1");
        if (t == 125) { mc.player.setPos(p.getX() - 4 + .5, p.getY() + 1, p.getZ() + 2.5); mc.player.setYRot(0); mc.player.setXRot(25); }
        if (t == 170) DevShowcase.shot(mc, "trophees_2");
        if (t == 175) { mc.player.setPos(p.getX() + 4 + .5, p.getY() + 1, p.getZ() + 2.5); mc.player.setYRot(25); mc.player.setXRot(25); }
        if (t == 220) DevShowcase.shot(mc, "trophees_3");
        if (t == 225) { mc.player.setPos(p.getX() + .5, p.getY() + 1, p.getZ() + 6.5); mc.player.setYRot(0); mc.player.setXRot(20); }
        if (t == 270) DevShowcase.shot(mc, "trophees_4");
        if (t == 300) DevShowcase.stop(mc);
    }

    /** Commande exécutée par le serveur intégré (droits complets), comme GuildHall le fait en jeu. */
    private static void srv(Minecraft mc, String command) {
        var server = mc.getSingleplayerServer();
        if (server == null) return;
        server.execute(() -> server.getCommands().performPrefixedCommand(server.createCommandSourceStack().withLevel(server.getLevel(mc.player.level().dimension())), command));
    }
}
