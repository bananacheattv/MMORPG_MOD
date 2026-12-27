package com.mmorpg.client;

import com.mmorpg.client.hud.HudEffects;
import com.mmorpg.network.Payloads;
import com.mmorpg.network.Payloads.AreaEntry;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/**
 * Vitrine de tous les textes affiches a l'ecran (-Pshowcase=textes) : chaque carton est declenche tour a tour, capture pendant
 * l'arrivee des lettres puis une fois pose. Avec -Dmmorpg.textes.film=true, une image par tick (textes_%05d.png) pour la video,
 * jeu ralenti ; -Dmmorpg.textes.echelle=3 pour une petite interface ;
 * -Dmmorpg.textes.seul=&lt;etape&gt; pour n'en jouer qu'une (« cinematique » n'existe que la). Outil de developpement, jamais en jeu.
 */
public final class DevTextShowcase {
    private record Step(String name, int ticks, Runnable play) {
    }

    private static final boolean FILM = Boolean.getBoolean("mmorpg.textes.film");
    private static final int START = 420;
    private static final List<Step> STEPS = new ArrayList<>();
    private static int tick, index = -1, local, frame;

    private DevTextShowcase() {
    }

    private static void scmd(Minecraft mc, String c) {
        var s = mc.getSingleplayerServer();
        if (s != null) s.execute(() -> s.getCommands().performPrefixedCommand(s.createCommandSourceStack().withSuppressedOutput(), c));
    }

    private static void area(String name, int ticks, AreaEntry p) {
        STEPS.add(new Step(name, ticks, () -> AreaEntryClient.start(p)));
    }

    private static void notify(String name, int kind, String title, String sub, int color) {
        STEPS.add(new Step(name, 72, () -> HudEffects.addBanner(new Payloads.Notify(kind, title, sub, color))));
    }

    private static void prepare(Minecraft mc) {
        area("zone", 95, new AreaEntry("Plaines d'Aeloria", "PvP interdit · Construction interdite", AreaEntry.ZONE, 0xFFD878, ""));
        area("donjon", 150, new AreaEntry("Crypte Gobeline", "Niveau 5 et plus · 1 à 5 joueurs", AreaEntry.DUNGEON, 0xFFC868,
                "Sous la colline, les tambours gobelins n'ont jamais cessé de battre."));
        area("vague", 72, new AreaEntry("VAGUE 2", "7 ennemis surgissent !", AreaEntry.WAVE, 0xFFB040, "2/4"));
        area("vague_finale", 72, new AreaEntry("VAGUE FINALE", "11 ennemis surgissent !", AreaEntry.WAVE, 0xFF4A30, "4/4"));
        area("salle_boss", 132, new AreaEntry("Trône du Chef de Guerre", "Le sol tremble sous vos pas", AreaEntry.BOSS_ROOM, 0xFF5A3C, ""));
        area("phase", 92, new AreaEntry("GRUMGAR, LE CHEF DE GUERRE", "Des renforts surgissent !", AreaEntry.PHASE, 0xFF8040, "2"));
        area("victoire", 160, new AreaEntry("VICTOIRE", "Grumgar est tombé !", AreaEntry.VICTORY, 0xFFD060, "Crypte Gobeline vaincue"));
        notify("niveau", Payloads.Notify.LEVEL_UP, "NIVEAU 12", "+3 points d'attribut · +1 point de compétence", 0xFFD040);
        notify("evolution", Payloads.Notify.EVOLUTION, "ÉVOLUTION !", "Vous devenez Chevalier de l'Aube", 0xFF7A50);
        notify("quete", Payloads.Notify.QUEST, "QUÊTE PRINCIPALE : OBJECTIFS ACCOMPLIS", "Les tambours sous la colline", 0x60FF80);
        notify("epreuve", Payloads.Notify.INFO, "Les dalles gravées", "Les couleurs gravées dans le couloir d'entrée donnent l'ordre des dalles : marchez dessus dans le bon ordre.", 0xFFC060);
        STEPS.add(new Step("titre_flammeche", 100, () -> {
            mc.gui.hud.setTimes(5, 70, 20);
            mc.gui.hud.setSubtitle(Component.literal("Un dragonnet de Braise s'attache à vous"));
            mc.gui.hud.setTitle(Component.literal("Flammèche est né !").withColor(0xFFB050));
        }));
        STEPS.add(new Step("message_action", 60, () -> mc.gui.hud.setOverlayMessage(Component.literal("Cible : Gobelin éclaireur"), false)));
        STEPS.add(new Step("message_action_couleur", 60, () -> mc.gui.hud.setOverlayMessage(Component.literal("§cIl vous faut une pioche pour extraire ce minerai."), false)));
        STEPS.add(new Step("peche", 40, () -> {
            CompoundTag t = new CompoundTag();
            t.putInt("rarity", 3);
            t.putInt("rounds", 3);
            t.putInt("allowed", 1);
            t.putFloat("half", 0.15F);
            FishFightClient.receive(t);
        }));
        STEPS.add(new Step("arene_alerte", 40, () -> {
            CompoundTag t = new CompoundTag();
            t.putBoolean("active", true);
            t.putInt("red", 180);
            t.putInt("blue", 240);
            t.putInt("danger", 34);
            ClientData.arenaState = t;
            ClientData.arenaUpdated = ClientData.now();
        }));
        STEPS.add(new Step("essai", 50, () -> {
            ClientData.arenaState = new CompoundTag();
            ClientData.trialActive = true;
            ClientData.trialClass = com.mmorpg.rpg.PlayerClass.MAGE.ordinal();
            ClientData.trialLevel = 50;
            ClientData.trialSince = System.nanoTime();
        }));
        STEPS.add(new Step("chargement", 80, () -> {
            ClientData.trialActive = false;
            LoadingClient.handle(new Payloads.Loading(Payloads.Loading.START, "Sanctuaire de Glace", "Le vent y murmure encore le nom des disparus.", 0x7FD8FF, 45));
        }));
        STEPS.add(new Step("fin_chargement", 60, () -> LoadingClient.handle(new Payloads.Loading(Payloads.Loading.END, "", "", 0, 100))));
        STEPS.add(new Step("histoire", 70, () -> mc.gui.setScreen(new com.mmorpg.client.screen.StorySceneScreen("hist_3"))));
        STEPS.add(new Step("mort", 30, () -> mc.gui.setScreen(new com.mmorpg.client.screen.RpgDeathScreen(
                new Payloads.DeathInfo(1240, 12, 3100, 8000, "Terrassé par un Gobelin éclaireur", "")))));
        STEPS.add(new Step("superposition", 260, () -> {          // une annonce recue pendant un carton attend sa fin
            AreaEntryClient.start(new AreaEntry("Plaines d'Aeloria", "PvP interdit", AreaEntry.ZONE, 0xFFD878, ""));
            HudEffects.addBanner(new Payloads.Notify(Payloads.Notify.LEVEL_UP, "NIVEAU 12", "+3 points d'attribut", 0xFFD040));
            HudEffects.addBanner(new Payloads.Notify(Payloads.Notify.QUEST, "QUÊTE TERMINÉE", "Les tambours sous la colline", 0x60FF80));
        }));
        String only = System.getProperty("mmorpg.textes.seul", "");
        if (only.equals("cinematique")) STEPS.add(new Step("cinematique", 900, () -> {          // titres de plan de l'arrivee au hub
            CompoundTag t = new CompoundTag();
            t.putLong("origin", mc.player.blockPosition().asLong());
            t.putString("json", com.mmorpg.hub.CinematicConfig.shortened(com.mmorpg.hub.CinematicConfig.load()));
            com.mmorpg.client.cinematic.CinematicClient.start(t);
        }));
        if (!only.isEmpty()) STEPS.removeIf(s -> !s.name().startsWith(only));
    }

    public static void tick(Minecraft mc) {
        if (mc.player == null || mc.level == null) return;
        tick++;
        var srv = mc.getSingleplayerServer();
        String me = mc.player.getName().getString();
        if (tick == 5) {
            prepare(mc);
            srv.execute(() -> {
                var pl = srv.getPlayerList().getPlayerByName(me);
                if (pl == null) return;
                if (com.mmorpg.character.Characters.selecting(pl)) {
                    CompoundTag t = new CompoundTag();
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
        if (tick == START - 60) {
            mc.getWindow().setWindowed(1280, 720);
            mc.options.guiScale().set(Integer.getInteger("mmorpg.textes.echelle", 2));
            mc.resizeGui();
            scmd(mc, "gamemode creative @a");
            scmd(mc, "time set day");
            if (FILM) scmd(mc, "tick rate 6");
            ShowClock.useGameTime();
        }
        if (tick > START - 60) ShowClock.tick();
        if (tick < START || index >= STEPS.size()) return;
        if (index < 0 || local >= STEPS.get(index).ticks()) {
            if (++index >= STEPS.size()) {
                DevShowcase.stop(mc);
                return;
            }
            local = 0;
            if (mc.gui.screen() != null) mc.gui.setScreen(null);
            HudEffects.clear();
            AreaEntryClient.cancel();
            FishFightClient.reset();
            STEPS.get(index).play().run();
        }
        local++;
        Step s = STEPS.get(index);
        if (FILM) Screenshot.grab(mc.gameDirectory, String.format(Locale.ROOT, "textes_%05d.png", frame++), mc.gameRenderer.mainRenderTarget(), 1, m -> {
        });
        else if (s.name().equals("cinematique") || s.name().equals("superposition")) {          // etapes longues : une image toutes les 1,5 s
            if (local % 30 == 0) DevShowcase.shot(mc, String.format(Locale.ROOT, "%s_%03d", s.name(), local));
        } else if (local == 12) DevShowcase.shot(mc, String.format(Locale.ROOT, "%02d_%s_a", index, s.name()));
        else if (local == Math.min(s.ticks() - 12, 56)) DevShowcase.shot(mc, String.format(Locale.ROOT, "%02d_%s_b", index, s.name()));
    }
}
