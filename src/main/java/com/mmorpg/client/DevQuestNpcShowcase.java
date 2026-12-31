package com.mmorpg.client;

import net.minecraft.client.Minecraft;

/**
 * Vitrine des 20 PNJ de quête (-Pshowcase=pnj_persos) : les aligne sur une dalle avec /mmorpg pnj perso tous
 * et les photographie par groupes de cinq. Outil de développement.
 */
public final class DevQuestNpcShowcase {
    private static int tick;

    private DevQuestNpcShowcase() {
    }

    private static void scmd(Minecraft mc, String c) {
        var s = mc.getSingleplayerServer();
        if (s != null) s.execute(() -> s.getCommands().performPrefixedCommand(s.createCommandSourceStack().withSuppressedOutput(),
                "execute in minecraft:overworld positioned 0.5 200 0.5 run " + c));
    }

    private static void cursor(Minecraft mc, double x, double y) {
        try {
            for (var value : new String[][]{{"xpos", Double.toString(x)}, {"ypos", Double.toString(y)}}) {
                var f = net.minecraft.client.MouseHandler.class.getDeclaredField(value[0]);
                f.setAccessible(true);
                f.setDouble(mc.mouseHandler, Double.parseDouble(value[1]));
            }
        } catch (ReflectiveOperationException e) {
            throw new IllegalStateException(e);
        }
    }

    public static void tick(Minecraft mc) {
        if (mc.player == null || mc.level == null) return;
        tick++;
        mc.gui.toastManager().clear();
        // Passe l'écran de choix du personnage et la cinématique d'arrivée.
        var srv = mc.getSingleplayerServer();
        String me = mc.player.getName().getString();
        if (tick == 5) srv.execute(() -> {
            var pl = srv.getPlayerList().getPlayerByName(me);
            if (pl == null) return;
            if (com.mmorpg.character.Characters.selecting(pl)) {
                var t = new net.minecraft.nbt.CompoundTag();
                t.putString("action", "play");
                t.putInt("slot", 0);
                com.mmorpg.character.Characters.action(pl, t);
            }
            com.mmorpg.hub.CinematicManager.finish(pl);
            com.mmorpg.server.RpgPlayers.get(pl).playerClass = com.mmorpg.rpg.PlayerClass.GUERRIER;
        });
        if (tick == 12 && mc.gui.screen() instanceof com.mmorpg.client.screen.CharacterSelectScreen) mc.gui.setScreen(null);
        if (tick >= 20 && tick <= 240 && tick % 10 == 0) com.mmorpg.client.cinematic.CinematicClient.skip();
        if (tick == 40) {
            mc.getWindow().setWindowed(1280, 720);
            mc.options.guiScale().set(2);
            mc.resizeGui();
            mc.options.fov().set(60);
            scmd(mc, "time set noon");
            scmd(mc, "weather clear");
            scmd(mc, "gamemode spectator VisualChecks");
            scmd(mc, "tp VisualChecks 0.5 200 -10 0 10");
            scmd(mc, "forceload add -24 -20 24 24");
        }
        if (tick == 160) scmd(mc, "fill -24 199 -20 24 199 24 minecraft:smooth_stone");
        if (tick == 260) {
            scmd(mc, "kill @e[type=mmorpg:pnj]");
            scmd(mc, "mmorpg pnj perso " + com.mmorpg.entity.NpcEntity.QUEST_IDS[Integer.getInteger("mmorpg.pnj", 0)]);
        }
        if (tick == 340) { scmd(mc, "gamemode creative VisualChecks"); scmd(mc, "tp VisualChecks 0.5 200 -2.4 0 8"); }
        if (tick > 340 && tick < 440 && mc.gui.screen() != null) mc.gui.setScreen(null);
        if (tick == 440) DevShowcase.shot(mc, "pnj_persos_en_jeu");
        // Planches des dix-huit personnages, six par image.
        for (int n = 0; n < 3; n++) {
            if (tick == 450 + n * 60) mc.gui.setScreen(new DevQuestNpcGallery(2 + n * 6));
            if (tick == 500 + n * 60) DevShowcase.shot(mc, "pnj_persos_lot" + (n + 1));
        }
        if (tick == 700) mc.gui.setScreen(null);
        // Regard vers le curseur dans la conversation d'un guide (interface réduite : échelle 3).
        if (tick == 1040) {
            mc.options.guiScale().set(3);
            mc.resizeGui();
            var data = new net.minecraft.nbt.CompoundTag();
            data.putInt("guide", 0);
            mc.gui.setScreen(new com.mmorpg.client.screen.HubGuideScreen(data));
        }
        // Curseur : sur le visage, puis loin à droite.
        if (tick > 1040 && tick < 1080) cursor(mc, 215, 300);
        if (tick == 1078) DevShowcase.shot(mc, "pnj_persos_regard_face");
        if (tick >= 1080 && tick < 1120) cursor(mc, 1100, 300);
        if (tick == 1118) DevShowcase.shot(mc, "pnj_persos_regard_droite");
        if (tick == 1130) DevShowcase.stop(mc);
    }
}
