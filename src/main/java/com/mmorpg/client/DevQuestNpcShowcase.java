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
            scmd(mc, "mmorpg pnj perso tous");
        }
        // Chaque groupe de cinq : face au nord pour la première rangée, au sud pour la seconde.
        double[][] views = {{-6.5, -5.2, 0}, {8.5, -5.2, 0}, {-6.5, 9.2, 180}, {8.5, 9.2, 180}};
        for (int i = 0; i < views.length; i++) {
            int at = 340 + i * 120;
            if (tick == at) scmd(mc, "tp VisualChecks " + views[i][0] + " 200 " + views[i][1] + " " + (int) views[i][2] + " 12");
            if (tick >= at && tick < at + 100 && mc.gui.screen() != null) mc.gui.setScreen(null);
            if (tick == at + 100) DevShowcase.shot(mc, "pnj_persos_" + (i + 1));
        }
        // Planche : les vingt modèles en grand.
        if (tick == 830) mc.gui.setScreen(new DevQuestNpcGallery());
        if (tick == 870) DevShowcase.shot(mc, "pnj_persos_planche1");
        if (tick == 880 && mc.gui.screen() instanceof DevQuestNpcGallery g) g.page = 1;
        if (tick == 920) DevShowcase.shot(mc, "pnj_persos_planche2");
        if (tick == 940) DevShowcase.stop(mc);
    }
}
