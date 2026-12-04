package com.mmorpg.client;

import com.mmorpg.MMORPG;
import com.mmorpg.client.hud.MmoHud;
import net.minecraft.client.Minecraft;

/** Scenario de QA du ciblage : verrouille un zombie, le blesse, tourne le dos et verifie que ses PV restent affiches. */
public final class DevTargetCheck {
    private static int tick;

    private DevTargetCheck() {
    }

    private static void scmd(Minecraft mc, String c) {
        var s = mc.getSingleplayerServer();
        if (s != null) s.execute(() -> s.getCommands().performPrefixedCommand(s.createCommandSourceStack().withSuppressedOutput(), c));
    }

    public static void tick(Minecraft mc) {
        if (mc.player == null || mc.level == null) return;
        tick++;
        if (tick == 5) {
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
        if (tick >= 20 && tick <= 800 && tick % 10 == 0) com.mmorpg.client.cinematic.CinematicClient.skip();
        if (tick == 760) {
            mc.getWindow().setWindowed(1280, 720);
            mc.options.guiScale().set(2);
            mc.resizeGui();
            scmd(mc, "time set midnight");
            scmd(mc, "gamemode creative @a");
        }
        if (tick == 780) scmd(mc, "execute as @p at @p run summon zombie ^ ^ ^6 {NoAI:1b,Silent:1b,PersistenceRequired:1b}");
        if (tick == 820) mc.player.setXRot(0);
        if (tick == 830) MmoHud.toggleLock(mc);
        if (tick == 850) scmd(mc, "execute as @e[type=zombie,limit=1] run damage @s 8");
        if (tick == 900) {
            mc.player.setYRot(mc.player.getYRot() + 180);
            Minecraft.getInstance().player.setYHeadRot(mc.player.getYRot());
        }
        if (tick == 960) DevShowcase.shot(mc, "cible_dos");
        if (tick == 970) DevShowcase.stop(mc);
        if (tick == 961) MMORPG.LOGGER.info("[CIBLE] verrou actif");
    }
}
