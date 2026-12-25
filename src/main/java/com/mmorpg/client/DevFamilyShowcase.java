package com.mmorpg.client;

import com.mmorpg.entity.acide.AcidCreature;
import com.mmorpg.entity.dummy.TrainingDummyEntity;
import com.mmorpg.registry.ModEntities;
import net.minecraft.client.Minecraft;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.EntitySpawnReason;

/**
 * Captures des mobs de la famille du Pallastre (-Pshowcase=famille_&lt;cle&gt;, ex. famille_veneflore) : sur une dalle dans
 * le ciel, le mob face a un mannequin, vu de cote. Chaque attaque est jouee a tour de role (captures avant, pendant
 * et apres la frappe), puis la mort. Avec -Dmmorpg.famille.frames=true, une image par tick pour monter une video ;
 * le journal [FAMSND] donne l'instant de chaque attaque pour remixer les sons (Xvfb n'a pas de sortie audio).
 */
public final class DevFamilyShowcase {
    private static final boolean FRAMES = Boolean.getBoolean("mmorpg.famille.frames");
    private static final int START = 830, GAP = 70;
    private static int tick, frame, deathTick = -1;
    private static AcidCreature mob;
    private static TrainingDummyEntity dummy;
    private static int bx, by, bz;

    private DevFamilyShowcase() {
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
                com.mmorpg.MMORPG.LOGGER.error("[FAMILLE] echec", ex);
            }
        });
    }

    public static void tick(Minecraft mc, String key) {
        if (mc.player == null || mc.level == null) return;
        tick++;
        if (key.equals("matriastre")) {
            prelude(mc, key);
            boss(mc, key);
            return;
        }
        prelude(mc, key);
        family(mc, key);
    }

    private static com.mmorpg.entity.acide.MatriastreEntity boss;
    private static final String[] BOSS_MOVES = {"faux", "crachat", "queue", "spores", "bond", "ponte", "pluie"};
    private static final int BOSS_GAP = 90, BOSS_START = 830 + 84;

    /** Boss : apparition, chaque attaque a tour de role (90 ticks), un coup recu, puis la mort. Journal [FAMSND]. */
    private static void boss(Minecraft mc, String key) {
        if (tick == 760) {
            server(mc, level -> {
                dummy = ModEntities.TRAINING_DUMMY.get().create(level, EntitySpawnReason.COMMAND);
                dummy.snapTo(bx - 4.5, by, bz + 7.5, 90.0F, 0.0F);
                level.addFreshEntity(dummy);
                boss = (com.mmorpg.entity.acide.MatriastreEntity) ModEntities.SPAWNABLE.get(key).get().create(level, EntitySpawnReason.COMMAND);
                boss.snapTo(bx + 4.0, by, bz + 7.5, 90.0F, 0.0F);
                boss.setNoAi(true);
                boss.setYHeadRot(90.0F);
                boss.setYBodyRot(90.0F);
                level.addFreshEntity(boss);
                com.mmorpg.server.MobLevels.forceLevel(boss, key, 30);
                boss.setTarget(dummy);
            });
        }
        if (tick == 800) DevShowcase.shot(mc, key + "_repos");
        if (boss == null || tick < 830) {
            if (FRAMES && tick >= 795) DevShowcase.shot(mc, String.format("%s_f%04d", key, frame++));
            return;
        }
        if (tick == 830) {
            server(mc, l -> boss.intro());
            com.mmorpg.MMORPG.LOGGER.info("[FAMSND] {} eveil", tick);
        }
        if (tick == 830 + 46) DevShowcase.shot(mc, key + "_eveil");
        int rel = tick - BOSS_START, i = rel / BOSS_GAP, k = rel % BOSS_GAP;
        if (rel >= 0 && i < BOSS_MOVES.length) {
            String id = BOSS_MOVES[i];
            if (k == 0) {
                server(mc, l -> {
                    boss.setTarget(dummy);
                    boss.forceMove(l, id);
                });
                com.mmorpg.MMORPG.LOGGER.info("[FAMSND] {} attaque {}", tick, id);
            }
            if (k == 34 && id.equals("ponte"))                   // renforts figes : ils n'attaquent pas le joueur-camera
                server(mc, l -> l.getEntitiesOfClass(com.mmorpg.entity.acide.AcidCreature.class, boss.getBoundingBox().inflate(40)).forEach(c -> c.setNoAi(true)));
            if (k == 14) DevShowcase.shot(mc, key + "_" + id + "_1");
            if (k == 28) DevShowcase.shot(mc, key + "_" + id + "_2");
            if (k == 45) DevShowcase.shot(mc, key + "_" + id + "_3");
        } else if (rel >= 0 && i == BOSS_MOVES.length && k < 40) {
            if (k == 0) server(mc, l -> boss.hurtServer(l, l.damageSources().generic(), 1.0F));
            if (k == 3) DevShowcase.shot(mc, key + "_degats");
        } else if (rel >= 0 && deathTick < 0) {
            deathTick = tick;
            server(mc, l -> boss.kill(l));
            com.mmorpg.MMORPG.LOGGER.info("[FAMSND] {} mort", tick);
        }
        if (deathTick > 0) {
            int d = tick - deathTick;
            if (d == 30) DevShowcase.shot(mc, key + "_mort_1");
            if (d == 60) DevShowcase.shot(mc, key + "_mort_2");
            if (d == 80) DevShowcase.stop(mc);
        }
        if (FRAMES) DevShowcase.shot(mc, String.format("%s_f%04d", key, frame++));
    }

    private static void prelude(Minecraft mc, String key) {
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
            mc.options.fov().set(Integer.getInteger("mmorpg.famille.fov", 50));
            mc.resizeGui();
            scmd(mc, key.equals("matriastre") ? "gamemode spectator @a" : "gamemode creative @a");   // boss : camera hors d'atteinte de la pluie
            scmd(mc, "time set " + System.getProperty("mmorpg.famille.time", "14500"));
            scmd(mc, "weather clear");
            scmd(mc, "gamerule doDaylightCycle false");
            scmd(mc, "execute in " + dim + " run " + String.format("fill %d %d %d %d %d %d minecraft:smooth_stone", bx - 16, by - 1, bz - 10, bx + 16, by - 1, bz + 24));
            scmd(mc, "execute in " + dim + " run " + String.format("fill %d %d %d %d %d %d minecraft:air", bx - 16, by, bz - 10, bx + 16, by + 12, bz + 24));
        }
        if (tick == 720) {
            float h = Float.parseFloat(System.getProperty("mmorpg.famille.camy", key.equals("matriastre") ? "3.2" : "1.8"));
            float back = Float.parseFloat(System.getProperty("mmorpg.famille.camz", key.equals("matriastre") ? "4.5" : "3.4"));
            scmd(mc, String.format(java.util.Locale.ROOT, "execute in %s run tp @a %.1f %.1f %.1f 0 %s", dim, bx + 0.5, by + h, bz - back,
                    System.getProperty("mmorpg.famille.pitch", "9")));
            if (!mc.gui.hud.isHidden()) mc.gui.hud.toggle();
        }
    }

    private static void family(Minecraft mc, String key) {
        if (tick == 760) {
            server(mc, level -> {
                dummy = ModEntities.TRAINING_DUMMY.get().create(level, EntitySpawnReason.COMMAND);
                dummy.snapTo(bx - 3.0, by, bz + 3.5, 90.0F, 0.0F);
                level.addFreshEntity(dummy);
                mob = (AcidCreature) ModEntities.SPAWNABLE.get(key).get().create(level, EntitySpawnReason.COMMAND);
                mob.snapTo(bx + 3.5, by + (mob.isNoGravity() ? 1.6 : 0.0), bz + 3.5, 90.0F, 0.0F);
                mob.setNoAi(true);
                mob.setPersistenceRequired();
                mob.setYHeadRot(90.0F);
                mob.setYBodyRot(90.0F);
                boolean ok = level.addFreshEntity(mob);
                com.mmorpg.MMORPG.LOGGER.info("[FAMILLE] {} base {} {} {} ajout={}", key, bx, by, bz, ok);
            });
        }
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
                server(mc, l -> mob.startAttack(anim, dummy));
                com.mmorpg.MMORPG.LOGGER.info("[FAMSND] {} attaque {}", tick, anim);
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
            com.mmorpg.MMORPG.LOGGER.info("[FAMSND] {} mort", tick);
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
