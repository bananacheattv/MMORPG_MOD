package com.mmorpg.client;

import com.mmorpg.entity.glace.FrostCreature;
import com.mmorpg.entity.dummy.TrainingDummyEntity;
import com.mmorpg.registry.ModEntities;
import net.minecraft.client.Minecraft;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.EntitySpawnReason;

/**
 * Captures des mobs de la famille des glaces (-Pshowcase=glace_&lt;cle&gt;, ex. glace_cervigel) : sur une dalle dans
 * le ciel, le mob face a un mannequin, vu de cote. Chaque attaque est jouee a tour de role (captures avant, pendant
 * et apres la frappe, le mob revient a sa place entre deux attaques), puis la mort. Avec -Dmmorpg.glace.frames=true, une image par tick pour monter une video ;
 * le journal [GLASND] donne l'instant de chaque attaque pour remixer les sons (Xvfb n'a pas de sortie audio).
 */
public final class DevGlaceShowcase {
    private static final boolean FRAMES = Boolean.getBoolean("mmorpg.glace.frames");
    private static final int START = 830, GAP = 70;
    private static int tick, frame, deathTick = -1;
    private static FrostCreature mob;
    private static TrainingDummyEntity dummy;
    private static int bx, by, bz;

    private DevGlaceShowcase() {
    }

    private static void scmd(Minecraft mc, String c) {
        var s = mc.getSingleplayerServer();
        if (s != null) s.execute(() -> s.getCommands().performPrefixedCommand(s.createCommandSourceStack().withSuppressedOutput(), c));
    }

    private static void server(Minecraft mc, java.util.function.Consumer<ServerLevel> r) {
        var s = mc.getSingleplayerServer();
        if (s == null) return;
        String me = mc.player.getName().getString();
        s.execute(() -> {
            try {
                var pl = s.getPlayerList().getPlayerByName(me);
                r.accept(pl != null ? pl.level() : s.overworld());
            } catch (RuntimeException ex) {
                com.mmorpg.MMORPG.LOGGER.error("[GLACE] echec", ex);
            }
        });
    }

    public static void tick(Minecraft mc, String key) {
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
        String dim = tick > 600 ? mc.level.dimension().identifier().toString() : "";
        if (tick == 690) {
            var bp = mc.player.blockPosition();
            bx = bp.getX();
            by = Math.min(bp.getY() + 24, 300);
            bz = bp.getZ();
        }
        if (tick == 700) {
            mc.getWindow().setWindowed(1280, 720);
            mc.options.guiScale().set(2);
            mc.options.fov().set(Integer.getInteger("mmorpg.glace.fov", 50));
            mc.resizeGui();
            scmd(mc, "gamemode creative @a");
            scmd(mc, "time set " + System.getProperty("mmorpg.glace.time", "5000"));
            scmd(mc, "weather clear");
            scmd(mc, "gamerule doDaylightCycle false");
            scmd(mc, "execute in " + dim + " run " + String.format("fill %d %d %d %d %d %d minecraft:snow_block", bx - 12, by - 1, bz - 10, bx + 12, by - 1, bz + 16));
            scmd(mc, "execute in " + dim + " run " + String.format("fill %d %d %d %d %d %d minecraft:air", bx - 12, by, bz - 10, bx + 12, by + 10, bz + 16));
        }
        if (tick == 720) {
            float h = Float.parseFloat(System.getProperty("mmorpg.glace.camy", "1.5"));
            float back = Float.parseFloat(System.getProperty("mmorpg.glace.camz", "1.2"));
            scmd(mc, String.format(java.util.Locale.ROOT, "execute in %s run tp @a %.1f %.1f %.1f 0 %s", dim, bx + 0.5, by + h, bz - back,
                    System.getProperty("mmorpg.glace.pitch", "9")));
            if (!mc.gui.hud.isHidden()) mc.gui.hud.toggle();
        }
        if (tick == 760) {
            server(mc, level -> {
                dummy = ModEntities.TRAINING_DUMMY.get().create(level, EntitySpawnReason.COMMAND);
                dummy.snapTo(bx - 3.0, by, bz + 3.5, 90.0F, 0.0F);
                level.addFreshEntity(dummy);
                mob = (FrostCreature) ModEntities.SPAWNABLE.get(key).get().create(level, EntitySpawnReason.COMMAND);
                mob.snapTo(bx + 3.5, by + (mob.isNoGravity() ? 1.6 : 0.0), bz + 3.5, 90.0F, 0.0F);
                mob.setNoAi(true);
                mob.setPersistenceRequired();
                mob.setYHeadRot(90.0F);
                mob.setYBodyRot(90.0F);
                boolean ok = level.addFreshEntity(mob);
                com.mmorpg.MMORPG.LOGGER.info("[GLACE] {} base {} {} {} ajout={}", key, bx, by, bz, ok);
            });
        }
        if (tick == 800) DevShowcase.shot(mc, key + "_repos");
        if (Boolean.getBoolean("mmorpg.glace.debugpos") && mob != null && tick % 10 == 0)
            com.mmorpg.MMORPG.LOGGER.info("[GLAPOS] {} {} {} {} home-by {}", tick, mob.getX() - bx, mob.getY() - by, mob.getZ() - bz, mob.getDeltaMovement());
        if (mob == null || tick < START) {
            if (FRAMES && tick >= 795) DevShowcase.shot(mc, String.format("%s_f%04d", key, frame++));
            return;
        }
        int attacks = mob.anims.length - 4;                       // 0 repos, 1 deplacement, attaques, degats, mort
        int rel = tick - START, i = rel / GAP, k = rel % GAP;
        if (i < attacks) {
            int anim = 2 + i, strike = mob.strikeTick(anim);
            if (k == 0) {
                server(mc, l -> {
                    mob.snapTo(bx - 3.0 + mob.showcaseDistance(anim), by + (mob.isNoGravity() ? 1.6 : 0.0), bz + 3.5, 90.0F, 0.0F);
                    mob.startAttack(anim, dummy);
                });
                com.mmorpg.MMORPG.LOGGER.info("[GLASND] {} attaque {}", tick, anim);
            }
            if (k == Math.max(2, strike - 4)) DevShowcase.shot(mc, key + "_a" + anim + "_1_montee");
            if (k == strike + 1) DevShowcase.shot(mc, key + "_a" + anim + "_2_frappe");
            if (k == strike + 6) DevShowcase.shot(mc, key + "_a" + anim + "_3_suite");
            if (k == strike + 20) DevShowcase.shot(mc, key + "_a" + anim + "_4_effet");
            if (k == GAP - 4) server(mc, l -> {
                mob.snapTo(bx + 3.5, by + (mob.isNoGravity() ? 1.6 : 0.0), bz + 3.5, 90.0F, 0.0F);
                mob.setDeltaMovement(net.minecraft.world.phys.Vec3.ZERO);
                mob.setYHeadRot(90.0F);
                mob.setYBodyRot(90.0F);
            });
        } else if (i == attacks && k < 40) {                     // degats : un coup recu
            if (k == 0) server(mc, l -> mob.hurtServer(l, l.damageSources().generic(), 1.0F));
            if (k == 3) DevShowcase.shot(mc, key + "_degats");
        } else if (deathTick < 0) {
            deathTick = tick;
            server(mc, l -> mob.kill(l));
            com.mmorpg.MMORPG.LOGGER.info("[GLASND] {} mort", tick);
        }
        if (deathTick > 0) {
            int d = tick - deathTick;
            if (d == 8) DevShowcase.shot(mc, key + "_mort_1");
            if (d == 20) DevShowcase.shot(mc, key + "_mort_2");
            if (d == 34) DevShowcase.shot(mc, key + "_mort_3");
            if (d == 50) DevShowcase.stop(mc);
        }
        if (FRAMES) DevShowcase.shot(mc, String.format("%s_f%04d", key, frame++));
    }
}
