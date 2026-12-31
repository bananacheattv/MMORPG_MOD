package com.mmorpg.client;

import com.mmorpg.MMORPG;
import com.mmorpg.entity.NpcEntity;
import com.mmorpg.server.QuestEditor;
import com.mmorpg.server.QuestManager;
import com.mmorpg.world.NpcDirectory;
import net.minecraft.client.Minecraft;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.fml.loading.FMLPaths;

import java.nio.file.Files;
import java.util.UUID;

/**
 * Essai des voix automatiques (-Pshowcase=voix_auto, avec tools/voix/serveur.py lance) : un PNJ et une quete sont ecrits par l'editeur,
 * leurs voix sont fabriquees, puis les PNJ parlent. Lignes « VOIXTEST » dans le journal. Outil de developpement.
 */
public final class DevAutoVoiceShowcase {
    private static final String LORE = "La mine est envahie depuis trois jours, et mes marteaux prennent la poussière. Débarrasse-moi d'un monstre, et je te forgerai une lame digne de ce nom.";
    private static int tick, ready = -1;

    private DevAutoVoiceShowcase() {
    }

    private static void log(String s, Object... a) {
        MMORPG.LOGGER.info("VOIXTEST " + s, a);
    }

    private static void scmd(Minecraft mc, String c) {
        var s = mc.getSingleplayerServer();
        s.execute(() -> s.getCommands().performPrefixedCommand(s.createCommandSourceStack().withSuppressedOutput(), "execute in minecraft:overworld positioned 0.5 200 0.5 run " + c));
    }

    private static CompoundTag npc(ServerPlayer p, String name) {
        var list = NpcDirectory.get(p.level().getServer()).snapshot();
        for (int i = 0; i < list.size(); i++) if (name.equals(list.getCompoundOrEmpty(i).getStringOr("name", ""))) return list.getCompoundOrEmpty(i);
        return new CompoundTag();
    }

    private static void talk(ServerPlayer p, String name) {
        if (p.level().getEntity(UUID.fromString(npc(p, name).getStringOr("id", ""))) instanceof NpcEntity n) QuestManager.talk(p, n);
        else log("PNJ introuvable : {}", name);
    }

    private static void save(ServerPlayer p) {
        log("operateur : {}", QuestEditor.allowed(p));
        var t = new CompoundTag();
        t.putString("action", "save_npc");
        t.putString("name", "Rosalie");
        t.putInt("skin", NpcEntity.questSkin(5));
        t.putString("dialogue", "Bonjour, voyageur ! Le pain sort tout juste du four.\n\nMais les loups rôdent près du moulin. Fais attention à toi, d'accord ?");
        QuestEditor.action(p, t);
        var q = new CompoundTag();
        q.putString("action", "save_quest");
        q.putString("id", "essai_voix");
        q.putString("json", "{\"name\":\"Essai de voix\",\"description\":\"" + LORE + "\",\"npc\":\"" + npc(p, "Borin").getStringOr("id", "") + "\",\"objectives\":[{\"type\":\"kill\",\"target\":\"*\",\"count\":1}]}");
        QuestEditor.action(p, q);
    }

    private static int files() {
        try (var s = Files.list(FMLPaths.CONFIGDIR.get().resolve(MMORPG.MODID).resolve("voix"))) {
            return (int) s.filter(f -> f.toString().endsWith(".ogg")).count();
        } catch (java.io.IOException e) {
            return 0;
        }
    }

    public static void tick(Minecraft mc) {
        if (mc.player == null || mc.level == null) return;
        tick++;
        mc.gui.toastManager().clear();
        var srv = mc.getSingleplayerServer();
        var p = srv.getPlayerList().getPlayerByName(mc.player.getName().getString());
        if (p == null) return;
        if (tick == 5) srv.execute(() -> {
            if (com.mmorpg.character.Characters.selecting(p)) {
                var t = new CompoundTag();
                t.putString("action", "play");
                t.putInt("slot", 0);
                com.mmorpg.character.Characters.action(p, t);
            }
            com.mmorpg.hub.CinematicManager.finish(p);
            com.mmorpg.server.RpgPlayers.get(p).playerClass = com.mmorpg.rpg.PlayerClass.GUERRIER;
        });
        if (tick == 12) mc.gui.setScreen(null);
        if (tick >= 20 && tick <= 200 && tick % 10 == 0) com.mmorpg.client.cinematic.CinematicClient.skip();
        if (tick == 40) {
            mc.getWindow().setWindowed(1280, 720);
            mc.options.guiScale().set(2);
            mc.resizeGui();
            for (var s : net.minecraft.sounds.SoundSource.values())
                if (s != net.minecraft.sounds.SoundSource.MASTER && s != net.minecraft.sounds.SoundSource.VOICE) mc.options.getSoundSourceOptionInstance(s).set(0.0);
            scmd(mc, "time set noon");
            scmd(mc, "gamemode creative VisualChecks");
            scmd(mc, "forceload add -24 -20 24 24");
        }
        if (tick == 120) scmd(mc, "fill -12 199 -12 12 199 12 minecraft:smooth_stone");
        if (tick == 130) scmd(mc, "tp VisualChecks 0.5 200 -2.4 0 8");
        if (tick == 130) srv.execute(() -> srv.getPlayerList().op(new net.minecraft.server.players.NameAndId(p.getGameProfile())));
        if (tick == 160) {
            scmd(mc, "kill @e[type=mmorpg:pnj]");
            scmd(mc, "execute positioned 2.5 200 0.5 run mmorpg pnj perso borin");
        }
        if (tick == 200) scmd(mc, "tp VisualChecks 0.5 200 0.5 180 8");
        if (tick == 215) srv.execute(() -> save(p));
        if (tick == 225) scmd(mc, "tp VisualChecks 0.5 200 -2.8 0 8");
        if (tick == 236) {
            var d = new CompoundTag();
            d.put("npcs", NpcDirectory.get(srv).snapshot());
            d.put("quests", new CompoundTag());
            d.putString("openNpc", npc(p, "Rosalie").getStringOr("id", ""));
            var editor = new com.mmorpg.client.screen.QuestEditorScreen(d);
            mc.gui.setScreen(editor);
            editor.showLook();
        }
        if (tick == 260) DevShowcase.shot(mc, "voix_auto_aspect");
        if (tick == 262) {
            var c = new java.util.ArrayList<com.mmorpg.client.screen.EditorChoiceScreen.Choice>();
            for (int i = 0; i < NpcEntity.SKINS; i++) c.add(new com.mmorpg.client.screen.EditorChoiceScreen.Choice(Integer.toString(i), NpcEntity.APPEARANCES[i]));
            var chooser = new com.mmorpg.client.screen.EditorChoiceScreen(mc.gui.screen(), "Apparence", c, v -> { });
            chooser.previewSkins(NpcEntity.questSkin(1), 0);
            mc.gui.setScreen(chooser);
        }
        if (tick == 285) DevShowcase.shot(mc, "voix_auto_choix_skin");
        if ((tick > 215 && tick < 236 || tick > 290) && mc.gui.screen() != null) mc.gui.setScreen(null);
        if (tick == 232) DevShowcase.shot(mc, "voix_auto_preparation");
        if (tick > 300 && ready < 0 && files() >= 2) {
            ready = tick + 20;
            log("voix pretes apres {} ticks", tick - 215);
        }
        if (ready < 0) return;
        int t = tick - ready;
        if (t == 0) srv.execute(() -> talk(p, "Rosalie"));
        if (t == 40) state(mc, "rosalie", "Rosalie");
        if (t == 300) log("fin de Rosalie : joue=[{}]", VoiceClient.debugState());
        if (t == 310) srv.execute(() -> talk(p, "Rosalie"));
        if (t == 340) state(mc, "rosalie_bis", "Rosalie");
        if (t == 350) srv.execute(() -> talk(p, "Borin"));
        if (t == 390) state(mc, "borin_quete", "Borin");
        if (t == 700) {
            Thread.startVirtualThread(() -> log("{}", com.mmorpg.voice.AutoVoice.status()));
            log("fin : joue=[{}]", VoiceClient.debugState());
        }
        if (t == 730) mc.stop();
    }

    private static void state(Minecraft mc, String name, String speaker) {
        log("{} : joue=[{}] parole={} musique={}", name, VoiceClient.debugState(), NpcTalk.time(speaker), VoiceClient.musicFactor());
        DevShowcase.shot(mc, "voix_auto_" + name);
    }
}
