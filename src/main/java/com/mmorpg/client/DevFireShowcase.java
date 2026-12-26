package com.mmorpg.client;

import com.mmorpg.entity.feu.FlameCreature;
import com.mmorpg.entity.dummy.TrainingDummyEntity;
import com.mmorpg.registry.ModEntities;
import net.minecraft.client.Minecraft;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.EntitySpawnReason;

/**
 * Captures des mobs de la famille de feu (-Pshowcase=feu_&lt;cle&gt;, ex. feu_djinnar) : sur une dalle dans
 * le ciel, le mob face a un mannequin, vu de cote. Chaque attaque est jouee a tour de role (captures avant, pendant
 * et apres la frappe, le mob revient a sa place entre deux attaques), puis la mort. Avec -Dmmorpg.feu.frames=true, une image par tick pour monter une video ;
 * le journal [FEUSND] donne l'instant de chaque attaque pour remixer les sons (Xvfb n'a pas de sortie audio).
 */
public final class DevFireShowcase {
    private static final boolean FRAMES = Boolean.getBoolean("mmorpg.feu.frames");
    private static final int START = 830, GAP = 70;
    private static int tick, frame, deathTick = -1;
    private static FlameCreature mob;
    /** Mobs en bande (-Dmmorpg.feu.pack=N) : les compagnons du premier, qui attaquent avec lui en decale. */
    private static final int PACK = Integer.getInteger("mmorpg.feu.pack", 1);
    private static final java.util.List<FlameCreature> mates = new java.util.ArrayList<>();
    private static final java.util.List<net.minecraft.world.phys.Vec3> mateHome = new java.util.ArrayList<>();
    private static TrainingDummyEntity dummy;
    /** Placement du mob et du mannequin le long de x (-Dmmorpg.feu.mobx / dummyx), pour les mobs de melee. */
    private static final float MOB_X = Float.parseFloat(System.getProperty("mmorpg.feu.mobx", "3.5"));
    private static final float DUMMY_X = Float.parseFloat(System.getProperty("mmorpg.feu.dummyx", "-3.0"));
    private static int bx, by, bz;
    /** Boss de la famille : vu en spectateur (sinon ses zones tuent la camera), chaque attaque a tour de role. */
    private static final String BOSS = "volcarion";
    private static final String[] BOSS_MOVES = {"marteau", "balayage", "meteores", "coulee", "appel", "cataclysme"};
    private static final int[] BOSS_ANIMS = {3, 4, 5, 6, 7, 8};
    private static final int BOSS_GAP = 90, BOSS_START = START + 70;
    private static com.mmorpg.entity.feu.VolcarionEntity boss;

    private DevFireShowcase() {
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
                com.mmorpg.MMORPG.LOGGER.error("[FEU] echec", ex);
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
            mc.options.fov().set(Integer.getInteger("mmorpg.feu.fov", 50));
            mc.resizeGui();
            scmd(mc, BOSS.equals(key) ? "gamemode spectator @a" : "gamemode creative @a");
            scmd(mc, "time set " + System.getProperty("mmorpg.feu.time", "5000"));
            scmd(mc, "weather clear");
            scmd(mc, "gamerule doDaylightCycle false");
            scmd(mc, "execute in " + dim + " run " + String.format("fill %d %d %d %d %d %d minecraft:smooth_stone", bx - 12, by - 1, bz - 10, bx + 12, by - 1, bz + 16));
            scmd(mc, "execute in " + dim + " run " + String.format("fill %d %d %d %d %d %d minecraft:air", bx - 12, by, bz - 10, bx + 12, by + 10, bz + 16));
        }
        if (tick == 720) {
            boolean b = BOSS.equals(key);
            float h = Float.parseFloat(System.getProperty("mmorpg.feu.camy", b ? "2.6" : "1.5"));
            float back = Float.parseFloat(System.getProperty("mmorpg.feu.camz", b ? "0.6" : "1.2"));
            scmd(mc, String.format(java.util.Locale.ROOT, "execute in %s run tp @a %.1f %.1f %.1f 0 %s", dim, bx + 0.5, by + h, bz - back,
                    System.getProperty("mmorpg.feu.pitch", "9")));
            if (!mc.gui.hud.isHidden()) mc.gui.hud.toggle();
        }
        if (BOSS.equals(key) && tick >= 760) {
            boss(mc, key);
            return;
        }
        if (tick == 760) {
            server(mc, level -> {
                dummy = ModEntities.TRAINING_DUMMY.get().create(level, EntitySpawnReason.COMMAND);
                dummy.snapTo(bx + DUMMY_X, by, bz + 3.5, 90.0F, 0.0F);
                level.addFreshEntity(dummy);
                mob = (FlameCreature) ModEntities.SPAWNABLE.get(key).get().create(level, EntitySpawnReason.COMMAND);
                mob.snapTo(bx + MOB_X, by + (mob.isNoGravity() ? 1.6 : 0.0), bz + 3.5, 90.0F, 0.0F);
                mob.setNoAi(true);
                mob.setPersistenceRequired();
                mob.setYHeadRot(90.0F);
                mob.setYBodyRot(90.0F);
                boolean ok = level.addFreshEntity(mob);
                for (int m = 1; m < PACK; m++) {
                    FlameCreature c = (FlameCreature) ModEntities.SPAWNABLE.get(key).get().create(level, EntitySpawnReason.COMMAND);
                    var at = new net.minecraft.world.phys.Vec3(bx + MOB_X + 0.7 * m, by + (c.isNoGravity() ? 1.6 + 0.5 * m : 0.0), bz + 3.5 + 1.8 * m);
                    c.snapTo(at.x, at.y, at.z, 90.0F, 0.0F);
                    c.setNoAi(true);
                    c.setPersistenceRequired();
                    c.setYHeadRot(90.0F);
                    c.setYBodyRot(90.0F);
                    level.addFreshEntity(c);
                    mates.add(c);
                    mateHome.add(at);
                }
                com.mmorpg.MMORPG.LOGGER.info("[FEU] {} base {} {} {} ajout={}", key, bx, by, bz, ok);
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
            for (int m = 0; m < mates.size(); m++) {
                FlameCreature c = mates.get(m);
                if (k == 4 + 5 * m) server(mc, l -> c.startAttack(anim, dummy));
                if (k == GAP - 4) {
                    var h = mateHome.get(m);
                    server(mc, l -> {
                        c.snapTo(h.x, h.y, h.z, 90.0F, 0.0F);
                        c.setDeltaMovement(net.minecraft.world.phys.Vec3.ZERO);
                        c.setYHeadRot(90.0F);
                        c.setYBodyRot(90.0F);
                    });
                }
            }
            if (k == 0) {
                server(mc, l -> mob.startAttack(anim, dummy));
                com.mmorpg.MMORPG.LOGGER.info("[FEUSND] {} attaque {}", tick, anim);
            }
            if (k == Math.max(2, strike - 4)) DevShowcase.shot(mc, key + "_a" + anim + "_1_montee");
            if (k == strike + 1) DevShowcase.shot(mc, key + "_a" + anim + "_2_frappe");
            if (k == strike + 6) DevShowcase.shot(mc, key + "_a" + anim + "_3_suite");
            if (k == strike + 20) DevShowcase.shot(mc, key + "_a" + anim + "_4_effet");
            if (k == GAP - 4) server(mc, l -> {
                mob.snapTo(bx + MOB_X, by + (mob.isNoGravity() ? 1.6 : 0.0), bz + 3.5, 90.0F, 0.0F);
                mob.setDeltaMovement(net.minecraft.world.phys.Vec3.ZERO);
                mob.setYHeadRot(90.0F);
                mob.setYBodyRot(90.0F);
            });
        } else if (i == attacks && k < 40) {                     // degats : un coup recu
            if (k == 0) server(mc, l -> mob.hurtServer(l, l.damageSources().generic(), 1.0F));
            if (k == 3) DevShowcase.shot(mc, key + "_degats");
        } else if (deathTick < 0) {
            deathTick = tick;
            server(mc, l -> {
                mob.kill(l);
                for (FlameCreature c : mates) c.kill(l);
            });
            com.mmorpg.MMORPG.LOGGER.info("[FEUSND] {} mort", tick);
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

    private static void placeBoss() {
        boss.snapTo(bx + 4.0, by, bz + 7.5, 90.0F, 0.0F);
        boss.setDeltaMovement(net.minecraft.world.phys.Vec3.ZERO);
        boss.setYHeadRot(90.0F);
        boss.setYBodyRot(90.0F);
        boss.setTarget(dummy);
    }

    /** Boss : apparition, chaque attaque a tour de role (90 ticks), un coup recu, puis la mort. Journal [FEUSND]. */
    private static void boss(Minecraft mc, String key) {
        if (tick == 760) {
            server(mc, level -> {
                dummy = ModEntities.TRAINING_DUMMY.get().create(level, EntitySpawnReason.COMMAND);
                dummy.snapTo(bx - 4.5, by, bz + 7.5, 90.0F, 0.0F);
                level.addFreshEntity(dummy);
                boss = (com.mmorpg.entity.feu.VolcarionEntity) ModEntities.SPAWNABLE.get(key).get().create(level, EntitySpawnReason.COMMAND);
                boss.setNoAi(true);
                placeBoss();
                level.addFreshEntity(boss);
                com.mmorpg.server.MobLevels.forceLevel(boss, key, 34);
                boss.setTarget(dummy);
                com.mmorpg.MMORPG.LOGGER.info("[FEU] {} base {} {} {}", key, bx, by, bz);
            });
        }
        if (tick == 800) DevShowcase.shot(mc, key + "_repos");
        if (boss == null || tick < START) {
            if (FRAMES && tick >= 795) DevShowcase.shot(mc, String.format("%s_f%04d", key, frame++));
            return;
        }
        if (tick == START) {
            server(mc, l -> boss.intro());
            com.mmorpg.MMORPG.LOGGER.info("[FEUSND] {} attaque 2", tick);
        }
        if (tick == START + 20) DevShowcase.shot(mc, key + "_eveil_1");
        if (tick == START + 42) DevShowcase.shot(mc, key + "_eveil_2");
        int rel = tick - BOSS_START, i = rel / BOSS_GAP, k = rel % BOSS_GAP;
        if (rel >= 0 && i < BOSS_MOVES.length) {
            String id = BOSS_MOVES[i];
            if (k == 0) {
                server(mc, l -> {
                    placeBoss();
                    boss.forceMove(l, id);
                });
                com.mmorpg.MMORPG.LOGGER.info("[FEUSND] {} attaque {}", tick, BOSS_ANIMS[i]);
            }
            if (k == 36 && id.equals("appel"))                  // renforts figes pour la vitrine
                server(mc, l -> l.getEntitiesOfClass(FlameCreature.class, boss.getBoundingBox().inflate(40)).forEach(c -> c.setNoAi(true)));
            int strike = com.mmorpg.entity.feu.VolcarionAnims.STRIKE_TICKS[BOSS_ANIMS[i]];
            if (k == Math.max(2, strike - 4)) DevShowcase.shot(mc, key + "_" + id + "_1_montee");
            if (k == strike + 2) DevShowcase.shot(mc, key + "_" + id + "_2_frappe");
            if (k == strike + 14) DevShowcase.shot(mc, key + "_" + id + "_3_suite");
            if (k == strike + 32) DevShowcase.shot(mc, key + "_" + id + "_4_effet");
        } else if (rel >= 0 && i == BOSS_MOVES.length && k < 40) {
            if (k == 0) {
                server(mc, l -> boss.hurtServer(l, l.damageSources().generic(), 1.0F));
                com.mmorpg.MMORPG.LOGGER.info("[FEUSND] {} degats", tick);
            }
            if (k == 3) DevShowcase.shot(mc, key + "_degats");
        } else if (rel >= 0 && deathTick < 0) {
            deathTick = tick;
            server(mc, l -> {
                boss.kill(l);
                l.getEntitiesOfClass(FlameCreature.class, boss.getBoundingBox().inflate(40)).forEach(c -> c.discard());
            });
            com.mmorpg.MMORPG.LOGGER.info("[FEUSND] {} mort", tick);
        }
        if (deathTick > 0) {
            int d = tick - deathTick;
            if (d == 20) DevShowcase.shot(mc, key + "_mort_1");
            if (d == 45) DevShowcase.shot(mc, key + "_mort_2");
            if (d == 70) DevShowcase.shot(mc, key + "_mort_3");
            if (d == 80) DevShowcase.stop(mc);
        }
        if (FRAMES) DevShowcase.shot(mc, String.format("%s_f%04d", key, frame++));
    }
}
