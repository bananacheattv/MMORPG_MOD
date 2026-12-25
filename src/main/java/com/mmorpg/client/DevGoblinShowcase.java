package com.mmorpg.client;

import com.mmorpg.entity.gobelin.GoblinCreature;
import com.mmorpg.entity.dummy.TrainingDummyEntity;
import com.mmorpg.registry.ModEntities;
import net.minecraft.client.Minecraft;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.EntitySpawnReason;

/**
 * Captures des mobs de la famille des gobelins (-Pshowcase=gob_&lt;cle&gt;, ex. gob_gobelin_cogneur) : sur une dalle dans
 * le ciel, le mob face a un mannequin, vu de cote. Chaque attaque est jouee a tour de role (captures avant, pendant
 * et apres la frappe), puis la mort. Avec -Dmmorpg.gobelin.frames=true, une image par tick pour monter une video ;
 * le journal [GOBSND] donne chaque son joue (image, son, volume, hauteur) : tools/video/video_gobelin.py en fait le MP4 (Xvfb n'a pas de sortie audio).
 */
public final class DevGoblinShowcase {
    private static final boolean FRAMES = Boolean.getBoolean("mmorpg.gobelin.frames");
    private static final int START = 830, GAP = 70;
    private static int tick, frame, deathTick = -1;
    private static GoblinCreature mob;
    private static TrainingDummyEntity dummy;
    private static int bx, by, bz;

    private DevGoblinShowcase() {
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
                com.mmorpg.MMORPG.LOGGER.error("[GOBELIN] echec", ex);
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
            mc.options.fov().set(Integer.getInteger("mmorpg.gobelin.fov", 50));
            mc.resizeGui();
            scmd(mc, "gamemode creative @a");
            scmd(mc, "time set " + System.getProperty("mmorpg.gobelin.time", "6000"));
            scmd(mc, "weather clear");
            scmd(mc, "gamerule doDaylightCycle false");
            scmd(mc, "execute in " + dim + " run " + String.format("fill %d %d %d %d %d %d minecraft:smooth_stone", bx - 12, by - 1, bz - 10, bx + 12, by - 1, bz + 16));
            scmd(mc, "execute in " + dim + " run " + String.format("fill %d %d %d %d %d %d minecraft:air", bx - 12, by, bz - 10, bx + 12, by + 10, bz + 16));
        }
        if (tick == 720) {
            float h = Float.parseFloat(System.getProperty("mmorpg.gobelin.camy", "1.6"));
            float back = Float.parseFloat(System.getProperty("mmorpg.gobelin.camz", "0.6"));
            scmd(mc, String.format(java.util.Locale.ROOT, "execute in %s run tp @a %.1f %.1f %.1f 0 %s", dim, bx - 1.5, by + h, bz - back,
                    System.getProperty("mmorpg.gobelin.pitch", "12")));
            if (!mc.gui.hud.isHidden()) mc.gui.hud.toggle();
        }
        if (tick == 760) {
            GoblinCreature.soundLog = line -> com.mmorpg.MMORPG.LOGGER.info("[GOBSND] f={} {}", frame, line);
            server(mc, level -> {
                dummy = ModEntities.TRAINING_DUMMY.get().create(level, EntitySpawnReason.COMMAND);
                dummy.snapTo(bx - 3.0, by, bz + 3.5, 90.0F, 0.0F);
                level.addFreshEntity(dummy);
                mob = (GoblinCreature) ModEntities.SPAWNABLE.get(key).get().create(level, EntitySpawnReason.COMMAND);
                mob.snapTo(bx - 3.0 + mob.showcaseDistance(2), by, bz + 3.5, 90.0F, 0.0F);
                mob.setNoAi(true);
                mob.setPersistenceRequired();
                mob.setYHeadRot(90.0F);
                mob.setYBodyRot(90.0F);
                boolean ok = level.addFreshEntity(mob);
                com.mmorpg.MMORPG.LOGGER.info("[GOBELIN] {} base {} {} {} ajout={}", key, bx, by, bz, ok);
            });
        }
        if (tick == 762 && mob != null) frame(mc, dim, mob.showcaseDistance(2));
        if (tick == 800) DevShowcase.shot(mc, key + "_repos");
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
                    double dist = mob.showcaseDistance(anim);      // chaque attaque a sa portee : le gobelin est replace
                    mob.snapTo(dummy.getX() + dist, by, dummy.getZ(), 90.0F, 0.0F);
                    mob.setYHeadRot(90.0F);
                    mob.setYBodyRot(90.0F);
                    mob.startAttack(anim, dummy);
                });
                frame(mc, dim, mob.showcaseDistance(anim));
                com.mmorpg.MMORPG.LOGGER.info("[GOBATT] {} attaque {}", tick, anim);
            }
            if (k == Math.max(2, strike - 4)) DevShowcase.shot(mc, key + "_a" + anim + "_1_montee");
            if (k == strike + 1) DevShowcase.shot(mc, key + "_a" + anim + "_2_frappe");
            if (k == strike + 6) DevShowcase.shot(mc, key + "_a" + anim + "_3_suite");
            if (k == strike + 20) DevShowcase.shot(mc, key + "_a" + anim + "_4_effet");
        } else if (i == attacks && k < 40) {                     // degats : un coup recu
            if (k == 0) server(mc, l -> mob.hurtServer(l, l.damageSources().generic(), 1.0F));
            if (k == 3) DevShowcase.shot(mc, key + "_degats");
        } else if (deathTick < 0) {
            deathTick = tick;
            server(mc, l -> mob.kill(l));
            com.mmorpg.MMORPG.LOGGER.info("[GOBATT] {} mort", tick);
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

    /** Recadre la camera pour voir le mannequin et le gobelin place a {@code dist} blocs (attaques a distance). */
    private static void frame(Minecraft mc, String dim, double dist) {
        float h = Float.parseFloat(System.getProperty("mmorpg.gobelin.camy", "1.6"));
        double depth = Math.max(4.1, (dist / 2 + 1.8) / 0.84);
        double cx = dist > 4 ? bx - 3.0 + dist / 2 - 0.5 : bx - 1.5;
        scmd(mc, String.format(java.util.Locale.ROOT, "execute in %s run tp @a %.2f %.2f %.2f 0 %s", dim, cx, by + h + (depth - 4.1) * 0.25,
                bz + 3.5 - depth, System.getProperty("mmorpg.gobelin.pitch", "12")));
    }
}
