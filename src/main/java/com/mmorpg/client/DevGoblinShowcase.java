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
            scmd(mc, BOSS.equals(key) ? "gamemode spectator @a" : "gamemode creative @a");   // boss : ses pluies de bombes visent les joueurs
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
        if (BOSS.equals(key) && tick >= 760) {
            boss(mc, key, dim);
            return;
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
        if (tick == 762 && mob != null) frame(mc, dim, mob.showcaseSpan(2));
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
                frame(mc, dim, mob.showcaseSpan(anim));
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

    // ---------------------------------------------------------------------------------------------- boss

    private static final String BOSS = "gobelin_chef_de_guerre";
    private static final String[] BOSS_MOVES = {"hache", "fracas", "charge", "cor", "bombardement", "bond"};
    private static final double[] BOSS_DIST = {3.2, 8.0, 10.0, 6.0, 8.0, 8.5};
    private static final int BOSS_START = 900, BOSS_GAP = 90;
    private static com.mmorpg.entity.gobelin.GobelinChefDeGuerreEntity boss;

    /** Boss : apparition (eveil), chaque attaque a tour de role, un coup recu, puis la mort. Journal [GOBSND] / [GOBATT]. */
    private static void boss(Minecraft mc, String key, String dim) {
        if (tick == 760) {
            GoblinCreature.soundLog = line -> com.mmorpg.MMORPG.LOGGER.info("[GOBSND] f={} {}", frame, line);
            server(mc, level -> {
                dummy = ModEntities.TRAINING_DUMMY.get().create(level, EntitySpawnReason.COMMAND);
                dummy.snapTo(bx - 4.0, by, bz + 3.5, 90.0F, 0.0F);
                level.addFreshEntity(dummy);
                boss = (com.mmorpg.entity.gobelin.GobelinChefDeGuerreEntity) ModEntities.SPAWNABLE.get(key).get().create(level, EntitySpawnReason.COMMAND);
                boss.snapTo(bx - 4.0 + 6.0, by, bz + 3.5, 90.0F, 0.0F);
                boss.setNoAi(true);
                boss.setYHeadRot(90.0F);
                boss.setYBodyRot(90.0F);
                boolean ok = level.addFreshEntity(boss);
                com.mmorpg.server.MobLevels.forceLevel(boss, key, 28);
                boss.setTarget(dummy);
                com.mmorpg.MMORPG.LOGGER.info("[GOBELIN] {} base {} {} {} ajout={}", key, bx, by, bz, ok);
            });
        }
        if (tick == 762) bossFrame(mc, dim, 6.0);
        if (tick == 800) DevShowcase.shot(mc, key + "_repos");
        if (boss == null || tick < 830) {
            if (FRAMES && tick >= 795) DevShowcase.shot(mc, String.format("%s_f%04d", key, frame++));
            return;
        }
        if (tick == 830) {
            server(mc, l -> boss.intro());
            com.mmorpg.MMORPG.LOGGER.info("[GOBATT] {} eveil", tick);
        }
        if (tick == 830 + 20) DevShowcase.shot(mc, key + "_eveil_1");
        if (tick == 830 + 34) DevShowcase.shot(mc, key + "_eveil_2");
        if (tick == 830 + 42) DevShowcase.shot(mc, key + "_eveil_3");
        int rel = tick - BOSS_START, i = Math.floorDiv(rel, BOSS_GAP), k = Math.floorMod(rel, BOSS_GAP);
        if (rel >= 0 && i < BOSS_MOVES.length) {
            String id = BOSS_MOVES[i];
            double dist = BOSS_DIST[i];
            if (k == 0) {
                server(mc, l -> {
                    boss.snapTo(dummy.getX() + dist, by, dummy.getZ(), 90.0F, 0.0F);
                    boss.setYHeadRot(90.0F);
                    boss.setYBodyRot(90.0F);
                    boss.setDeltaMovement(net.minecraft.world.phys.Vec3.ZERO);
                    boss.setTarget(dummy);
                    boss.forceMove(l, id);
                });
                bossFrame(mc, dim, dist);
                com.mmorpg.MMORPG.LOGGER.info("[GOBATT] {} attaque {}", tick, id);
            }
            if (k == 30 && id.equals("cor"))                    // renforts figes : ils n'attaquent pas le mannequin
                server(mc, l -> l.getEntitiesOfClass(GoblinCreature.class, boss.getBoundingBox().inflate(30)).forEach(c -> c.setNoAi(true)));
            if (k == 88 && id.equals("cor"))
                server(mc, l -> l.getEntitiesOfClass(GoblinCreature.class, boss.getBoundingBox().inflate(30)).forEach(c -> c.discard()));
            if (k == 10) DevShowcase.shot(mc, key + "_" + id + "_1");
            if (k == 22) DevShowcase.shot(mc, key + "_" + id + "_2");
            if (k == 32) DevShowcase.shot(mc, key + "_" + id + "_3");
            if (k == 55) DevShowcase.shot(mc, key + "_" + id + "_4");
        } else if (rel >= 0 && i == BOSS_MOVES.length && k < 40) {
            if (k == 0) server(mc, l -> boss.hurtServer(l, l.damageSources().generic(), 1.0F));
            if (k == 3) DevShowcase.shot(mc, key + "_degats");
        } else if (rel >= 0 && deathTick < 0) {
            deathTick = tick;
            server(mc, l -> boss.kill(l));
            com.mmorpg.MMORPG.LOGGER.info("[GOBATT] {} mort", tick);
        }
        if (deathTick > 0) {
            int d = tick - deathTick;
            if (d == 15) DevShowcase.shot(mc, key + "_mort_1");
            if (d == 30) DevShowcase.shot(mc, key + "_mort_2");
            if (d == 50) DevShowcase.shot(mc, key + "_mort_3");
            if (d == 66) DevShowcase.stop(mc);
        }
        if (FRAMES) DevShowcase.shot(mc, String.format("%s_f%04d", key, frame++));
    }

    /** Camera du boss : plus haute et plus reculee (le chef mesure 2,5 blocs et ses attaques couvrent large). */
    private static void bossFrame(Minecraft mc, String dim, double dist) {
        double depth = Math.max(6.4, (dist / 2 + 3.4) / 0.84);
        double cx = bx - 4.0 + dist / 2;
        scmd(mc, String.format(java.util.Locale.ROOT, "execute in %s run tp @a %.2f %.2f %.2f 0 10", dim, cx, by + 2.1 + (depth - 6.4) * 0.3, bz + 3.5 - depth));
    }

    /** Recadre la camera pour voir le mannequin et le gobelin place a {@code dist} blocs (attaques a distance). */
    private static void frame(Minecraft mc, String dim, double dist) {
        float h = Float.parseFloat(System.getProperty("mmorpg.gobelin.camy", "1.6"));
        double depth = Math.max(4.1, (dist / 2 + 2.2) / 0.84);
        double cx = dist > 4 ? bx - 3.0 + dist / 2 + 0.4 : bx - 1.5;
        scmd(mc, String.format(java.util.Locale.ROOT, "execute in %s run tp @a %.2f %.2f %.2f 0 %s", dim, cx, by + h + (depth - 4.1) * 0.25,
                bz + 3.5 - depth, System.getProperty("mmorpg.gobelin.pitch", "12")));
    }
}
