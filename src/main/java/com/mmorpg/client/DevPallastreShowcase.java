package com.mmorpg.client;

import com.mmorpg.entity.dummy.TrainingDummyEntity;
import com.mmorpg.entity.pallastre.PallastreAnims;
import com.mmorpg.entity.pallastre.PallastreEntity;
import com.mmorpg.entity.pallastre.PallastreRegistry;
import com.mmorpg.registry.ModEntities;
import net.minecraft.client.Minecraft;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.EntitySpawnReason;

/**
 * Captures du Pallastre (-Pshowcase=pallastre) : sur une dalle dans le ciel, le Pallastre face a un mannequin, vu de cote
 * comme la video de reference. Crachat, crachat charge (flaque), puis mort ; une capture a chaque phase
 * (showcase_pallastre_*.png). Avec -Dmmorpg.pallastre.frames=true, une image par tick client pour monter une video.
 */
public final class DevPallastreShowcase {
    private static final boolean FRAMES = Boolean.getBoolean("mmorpg.pallastre.frames");
    private static int tick, frame;
    private static PallastreEntity pal;
    private static TrainingDummyEntity dummy;
    private static int bx, by, bz;

    private DevPallastreShowcase() {
    }

    private static void scmd(Minecraft mc, String c) {
        var s = mc.getSingleplayerServer();
        if (s != null) s.execute(() -> s.getCommands().performPrefixedCommand(s.createCommandSourceStack().withSuppressedOutput(), c));
    }

    private static void server(Minecraft mc, java.util.function.Consumer<ServerLevel> r) {
        var s = mc.getSingleplayerServer();
        if (s != null) s.execute(() -> r.accept(s.overworld()));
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
        if (tick == 690) {
            var bp = mc.player.blockPosition();
            bx = bp.getX();
            by = Math.min(bp.getY() + 24, 300);
            bz = bp.getZ();
        }
        if (tick == 700) {
            mc.getWindow().setWindowed(1280, 720);
            mc.options.guiScale().set(2);
            mc.resizeGui();
            scmd(mc, "gamemode creative @a");
            scmd(mc, "time set " + System.getProperty("mmorpg.pallastre.time", "6000"));
            scmd(mc, "weather clear");
            scmd(mc, "gamerule doDaylightCycle false");
            scmd(mc, String.format("fill %d %d %d %d %d %d minecraft:smooth_stone", bx - 12, by - 1, bz - 10, bx + 12, by - 1, bz + 16));
            scmd(mc, String.format("fill %d %d %d %d %d %d minecraft:air", bx - 12, by, bz - 10, bx + 12, by + 10, bz + 16));
        }
        if (tick == 720) {
            scmd(mc, String.format(java.util.Locale.ROOT, "tp @a %.1f %.1f %.1f 0 16", bx + 0.5, by + 0.6, bz - 4.8));
            if (!mc.gui.hud.isHidden()) mc.gui.hud.toggle();
            scmd(mc, "kill @e[type=mmorpg:pallastre]");
            
        }
        if (tick == 760) {
            server(mc, level -> {
                dummy = ModEntities.TRAINING_DUMMY.get().create(level, EntitySpawnReason.COMMAND);
                dummy.snapTo(bx - 3.0, by, bz + 3.5, 90.0F, 0.0F);
                level.addFreshEntity(dummy);
                pal = PallastreRegistry.PALLASTRE.get().create(level, EntitySpawnReason.COMMAND);
                pal.snapTo(bx + 4.0, by, bz + 3.5, 90.0F, 0.0F);
                pal.setNoAi(true);
                pal.setPersistenceRequired();
                pal.setYHeadRot(90.0F);
                pal.setYBodyRot(90.0F);
                level.addFreshEntity(pal);
            });
        }
        if (tick == 800) DevShowcase.shot(mc, "pallastre_repos");
        if (tick == 830) server(mc, l -> pal.startAttack(PallastreAnims.CRACHAT, dummy));
        if (tick == 835) DevShowcase.shot(mc, "pallastre_crachat_1_recul");
        if (tick == 839) DevShowcase.shot(mc, "pallastre_crachat_2_tir");
        if (tick == 842) DevShowcase.shot(mc, "pallastre_crachat_3_vol");
        if (tick == 846) DevShowcase.shot(mc, "pallastre_crachat_4_impact");
        if (tick == 900) server(mc, l -> pal.startAttack(PallastreAnims.CRACHAT_CHARGE, dummy));
        if (tick == 910) DevShowcase.shot(mc, "pallastre_charge_1_campe");
        if (tick == 919) DevShowcase.shot(mc, "pallastre_charge_2_max");
        if (tick == 923) DevShowcase.shot(mc, "pallastre_charge_3_tir");
        if (tick == 930) DevShowcase.shot(mc, "pallastre_charge_4_vol");
        if (tick == 940) DevShowcase.shot(mc, "pallastre_charge_5_impact");
        if (tick == 950) DevShowcase.shot(mc, "pallastre_flaque_1");
        if (tick == 990) DevShowcase.shot(mc, "pallastre_flaque_2");
        if (tick == 1050) DevShowcase.shot(mc, "pallastre_flaque_3");
        if (tick == 1080) server(mc, l -> pal.kill(l));
        if (tick == 1086) DevShowcase.shot(mc, "pallastre_mort_1");
        if (tick == 1096) DevShowcase.shot(mc, "pallastre_mort_2");
        if (tick == 1108) DevShowcase.shot(mc, "pallastre_mort_3");
        if (FRAMES && tick >= 795 && tick <= 1125) DevShowcase.shot(mc, String.format("pallastre_f%04d", frame++));
        if (tick == 1140) DevShowcase.stop(mc);
    }
}
