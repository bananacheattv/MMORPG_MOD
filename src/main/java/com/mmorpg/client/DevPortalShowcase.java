package com.mmorpg.client;

import com.mmorpg.server.AdventurePortals;
import com.mmorpg.world.AdventurePortalData;
import com.mmorpg.world.DungeonBuilder.DungeonType;
import net.minecraft.client.Minecraft;
import net.minecraft.core.BlockPos;

import java.util.Locale;
import java.util.UUID;

/**
 * Vitrine des 20 arches de donjon (-Pshowcase=portails) : pose les arches sur une dalle a y 200, photographie chacune, puis fait
 * traverser une arche par le joueur et capture l'ecran d'entree (1280x720 puis 854x480). Journal « [PORTAILS] ». Outil de developpement.
 */
public final class DevPortalShowcase {
    private static final int START = 420, Y = 200, STEP = 16, SHOT = 70;
    private static final int TEST = Integer.getInteger("mmorpg.portails.test", 3);   // donjon traverse (Grotte Mycelienne)
    private static int tick, placed = -1;
    private static String dim = "minecraft:overworld";

    private DevPortalShowcase() {
    }

    private static void scmd(Minecraft mc, String c) {
        var s = mc.getSingleplayerServer();
        if (s != null) s.execute(() -> s.getCommands().performPrefixedCommand(s.createCommandSourceStack().withSuppressedOutput(), c));
    }

    private static int px(int i) { return (i - 10) * STEP; }

    public static void tick(Minecraft mc) {
        if (mc.player == null || mc.level == null) return;
        tick++;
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
        });
        if (tick == 12 && mc.gui.screen() instanceof com.mmorpg.client.screen.CharacterSelectScreen) mc.gui.setScreen(null);
        mc.gui.toastManager().clear();
        if (tick >= 20 && tick <= START && tick % 10 == 0) com.mmorpg.client.cinematic.CinematicClient.skip();
        if (tick == START - 120) {
            dim = mc.level.dimension().identifier().toString();
            mc.getWindow().setWindowed(1280, 720);
            mc.options.guiScale().set(2);
            mc.options.renderDistance().set(12);
            mc.resizeGui();
            scmd(mc, "gamemode creative @a");
            scmd(mc, "time set 6000");
            scmd(mc, "gamerule doDaylightCycle false");
            scmd(mc, "weather clear");
            scmd(mc, String.format(Locale.ROOT, "execute in %s run forceload add %d -24 %d 24", dim, px(0) - 16, px(19) + 16));
            scmd(mc, String.format(Locale.ROOT, "execute in %s run tp @a %d %d -20", dim, 0, Y + 6));
        }
        if (tick == START - 90) for (int x0 = px(0) - 12; x0 <= px(19) + 12; x0 += 40) {
            int x1 = Math.min(px(19) + 12, x0 + 39);
            scmd(mc, String.format(Locale.ROOT, "execute in %s run fill %d %d -20 %d %d 12 air", dim, x0, Y, x1, Y + 21));
            scmd(mc, String.format(Locale.ROOT, "execute in %s run fill %d %d -20 %d %d 12 grass_block", dim, x0, Y - 1, x1, Y - 1));
        }
        if (tick == START - 40) srv.execute(() -> {
            var pl = srv.getPlayerList().getPlayerByName(me);
            var rpg = com.mmorpg.server.RpgPlayers.get(pl);
            rpg.playerClass = com.mmorpg.rpg.PlayerClass.GUERRIER;
            rpg.level = 32;
            int n = 0;
            for (DungeonType t : DungeonType.values()) {
                var portal = new AdventurePortalData.Portal(UUID.randomUUID(), pl.level().dimension(), new BlockPos(px(t.ordinal()), Y, 0), true, "porte", -1, t.id, 0);
                if (AdventurePortals.place(pl, portal)) n++;
                else com.mmorpg.MMORPG.LOGGER.warn("[PORTAILS] pose refusee : {}", t.id);
            }
            placed = n;
            com.mmorpg.MMORPG.LOGGER.info("[PORTAILS] {} arche(s) posee(s) sur 20", n);
        });
        if (tick == START - 20) {
            scmd(mc, "gamemode spectator @a");
            if (!mc.gui.hud.isHidden()) mc.gui.hud.toggle();
            mc.options.fov().set(70);
        }
        if (tick < START) return;
        int rel = tick - START - 200, i = rel / SHOT, k = rel % SHOT;
        if (rel < 0) { if (rel == -200) scmd(mc, String.format(Locale.ROOT, "execute in %s run tp @a %.1f %.1f %.1f 0 8", dim, px(0) + .5, Y + 6.5, -19.5)); return; }
        if (i < 20) {
            if (k == 0) scmd(mc, String.format(Locale.ROOT, "execute in %s run tp @a %.1f %.1f %.1f 0 8", dim, px(i) + .5, Y + 6.5, -19.5));
            if (k == SHOT - 2) DevShowcase.shot(mc, "portail_" + String.format(Locale.ROOT, "%02d_", i + 1) + DungeonType.values()[i].id);
            return;
        }
        rel -= 20 * SHOT;
        if (rel == 0) scmd(mc, String.format(Locale.ROOT, "execute in %s run tp @a %.1f %.1f %.1f 0 6", dim, px(TEST) + .5, Y + 6.0, -22.0));
        if (rel == 60) DevShowcase.shot(mc, "portail_galerie_face");
        if (rel == 70) scmd(mc, String.format(Locale.ROOT, "execute in %s run tp @a %.1f %.1f %.1f -90 16", dim, px(0) - 40.0, Y + 22.0, -46.0));
        if (rel == 140) DevShowcase.shot(mc, "portail_galerie_vue");
        // traversee : joueur en survie devant l'arche, il entre dans le voile
        if (rel == 150) {
            scmd(mc, "gamemode survival @a");
            if (mc.gui.hud.isHidden()) mc.gui.hud.toggle();
            scmd(mc, String.format(Locale.ROOT, "execute in %s run tp @a %.1f %.1f %.1f 0 0", dim, px(TEST) + .5, Y + 0.0, -4.5));
        }
        if (rel >= 170 && rel <= 205 && mc.gui.screen() != null) mc.gui.setScreen(null);
        if (rel == 200) DevShowcase.shot(mc, "portail_avant_traversee");
        if (rel >= 210 && rel <= 230) mc.player.setDeltaMovement(0, mc.player.getDeltaMovement().y, 0.22);
        if (rel == 260 && mc.gui.screen() == null) { com.mmorpg.MMORPG.LOGGER.info("[PORTAILS] marche insuffisante, entree directe dans le voile"); scmd(mc, String.format(Locale.ROOT, "execute in %s run tp @a %.1f %.1f %.1f 0 0", dim, px(TEST) + .5, Y + 1.0, 0.5)); }
        if (rel == 300) {
            var sc = mc.gui.screen();
            com.mmorpg.MMORPG.LOGGER.info("[PORTAILS] ecran apres traversee : {}", sc == null ? "aucun" : sc.getClass().getSimpleName());
            if (sc instanceof com.mmorpg.client.screen.DungeonPortalScreen) com.mmorpg.MMORPG.LOGGER.info("[PORTAILS] PASS traversee -> fiche du donjon");
            DevShowcase.shot(mc, "portail_ecran_1280");
        }
        if (rel == 310) { mc.getWindow().setWindowed(854, 480); mc.resizeGui(); }
        if (rel == 360) DevShowcase.shot(mc, "portail_ecran_854");
        if (rel == 370) srv.execute(() -> {
            var pl = srv.getPlayerList().getPlayerByName(me);
            var data = AdventurePortalData.get(srv);
            var portal = data.all().stream().filter(p -> AdventurePortals.porte(p) && p.dungeon().equals(DungeonType.values()[TEST].id)).findFirst().orElse(null);
            if (portal == null || pl == null) { com.mmorpg.MMORPG.LOGGER.error("[PORTAILS] ECHEC : arche de test introuvable"); return; }
            var veil = com.mmorpg.server.DungeonPortalStyles.veil(portal);
            var level = pl.level();
            boolean before = veil.stream().allMatch(v -> level.getBlockState(v).is(com.mmorpg.registry.ModBlocks.VOILE_DONJON.get()));
            boolean removed = AdventurePortals.remove(pl, portal) && veil.stream().allMatch(v -> level.getBlockState(v).isAir()) && data.find(portal.id()) == null;
            boolean undone = AdventurePortals.undo(pl) && veil.stream().allMatch(v -> level.getBlockState(v).is(com.mmorpg.registry.ModBlocks.VOILE_DONJON.get())) && data.find(portal.id()) != null;
            boolean water = false;
            for (var any : data.all()) if (AdventurePortals.porte(any)) for (var e : com.mmorpg.server.DungeonPortalStyles.blocks(any).keySet()) for (var q : new net.minecraft.core.BlockPos[]{e, e.below(), e.north(), e.south(), e.east(), e.west()}) if (!level.getFluidState(q).isEmpty()) water = true;
            com.mmorpg.MMORPG.LOGGER.info("[PORTAILS] {} voile={} suppression={} annulation={} sans_eau={}", before && removed && undone && !water ? "PASS" : "ECHEC", before, removed, undone, !water);
        });
        if (rel == 380) DevShowcase.stop(mc);
    }
}
