package com.mmorpg.client;

import com.mmorpg.client.hud.MmoHud;
import net.minecraft.client.Minecraft;

/** Capture des plaques de vie des monstres (-Pshowcase=barre_vie) : trois gobelins devant le joueur, l'un cible et blesse. */
public final class DevMobPlates {
    private static int tick;

    private DevMobPlates() {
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
            scmd(mc, "time set noon");
            scmd(mc, "gamemode creative @a");
            mc.player.setXRot(5);
        }
        if (tick == 780) {
            scmd(mc, "execute as @p at @p run summon mmorpg:gobelin ^ ^ ^5 {NoAI:1b,Silent:1b,PersistenceRequired:1b}");
            scmd(mc, "execute as @p at @p run summon mmorpg:gobelin ^3 ^ ^8 {NoAI:1b,Silent:1b,PersistenceRequired:1b}");
            scmd(mc, "execute as @p at @p run summon mmorpg:gobelin ^-3 ^ ^9 {NoAI:1b,Silent:1b,PersistenceRequired:1b}");
        }
        if (tick == 830) MmoHud.toggleLock(mc);
        if (tick == 850) scmd(mc, "execute as @p at @p run damage @e[type=mmorpg:gobelin,sort=nearest,limit=1] 6 minecraft:player_attack by @p");
        if (tick == 870) scmd(mc, "execute as @p at @p run damage @e[type=mmorpg:gobelin,sort=furthest,limit=1] 30 minecraft:player_attack by @p");
        if (tick == 920) DevShowcase.shot(mc, "barre_vie");
        if (tick == 960) DevShowcase.stop(mc);
    }
}
