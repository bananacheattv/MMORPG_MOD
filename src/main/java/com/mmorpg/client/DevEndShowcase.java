package com.mmorpg.client;

import com.mmorpg.entity.end.EndCreature;
import com.mmorpg.entity.dummy.TrainingDummyEntity;
import com.mmorpg.registry.ModEntities;
import net.minecraft.client.Minecraft;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.EntitySpawnReason;

/**
 * Captures des mobs de la famille de l'End (-Pshowcase=end_&lt;cle&gt;, ex. end_dracith) : sur une dalle dans
 * le ciel, le mob face a un mannequin, vu de cote. Chaque attaque est jouee a tour de role (captures avant, pendant
 * et apres la frappe, le mob revient a sa place entre deux attaques), puis la mort. Avec -Dmmorpg.end.frames=true, une image par tick pour monter une video ;
 * le journal [ENDSND] donne l'instant de chaque attaque pour remixer les sons (Xvfb n'a pas de sortie audio).
 */
public final class DevEndShowcase {
    private static final boolean FRAMES = Boolean.getBoolean("mmorpg.end.frames");
    private static final int START = 830, GAP = 70;
    private static int tick, frame, deathTick = -1;
    private static EndCreature mob;
    private static TrainingDummyEntity dummy;
    /** Ecart du mob (vers +x) par rapport au centre ; la camera se place au milieu du mob et du mannequin. */
    private static final double MOB_X = Double.parseDouble(System.getProperty("mmorpg.end.mobx", "3.5"));
    private static int bx, by, bz;
    /** Boss de la famille : vu en spectateur (sinon ses zones tuent la camera), chaque attaque a tour de role. */
    private static final String BOSS = "nihilarque";
    private static final String[] BOSS_MOVES = {"fauchage", "orbes", "failles", "pics", "rayon", "appel", "singularite", "meteores"};
    private static final int[] BOSS_ANIMS = {3, 4, 5, 6, 9, 7, 8, 10};
    private static final int BOSS_GAP = 90, BOSS_START = START + 70;
    private static com.mmorpg.entity.end.NihilarqueEntity boss;

    private DevEndShowcase() {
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
                com.mmorpg.MMORPG.LOGGER.error("[ENDF] echec", ex);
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
            mc.options.fov().set(Integer.getInteger("mmorpg.end.fov", 50));
            mc.resizeGui();
            scmd(mc, BOSS.equals(key) ? "gamemode spectator @a" : "gamemode creative @a");
            scmd(mc, "time set " + System.getProperty("mmorpg.end.time", "5000"));
            scmd(mc, "weather clear");
            scmd(mc, "gamerule doDaylightCycle false");
            int w = BOSS.equals(key) ? 20 : 12;
            scmd(mc, "execute in " + dim + " run " + String.format("fill %d %d %d %d %d %d minecraft:smooth_stone", bx - w, by - 1, bz - 10, bx + w, by - 1, bz + 16 + (w - 12)));
            scmd(mc, "execute in " + dim + " run " + String.format("fill %d %d %d %d %d %d minecraft:air", bx - w, by, bz - 10, bx + w, by + 10 + 2 * (w - 12), bz + 16 + (w - 12)));
        }
        if (tick == 720) {
            float h = Float.parseFloat(System.getProperty("mmorpg.end.camy", "1.5"));
            float back = Float.parseFloat(System.getProperty("mmorpg.end.camz", "1.2"));
            scmd(mc, String.format(java.util.Locale.ROOT, "execute in %s run tp @a %.2f %.1f %.1f 0 %s", dim, bx + 0.5 + (MOB_X - 3.5) / 2.0, by + h, bz - back,
                    System.getProperty("mmorpg.end.pitch", "9")));
            if (!mc.gui.hud.isHidden()) mc.gui.hud.toggle();
        }
        if (BOSS.equals(key) && tick >= 760) {
            boss(mc, key);
            return;
        }
        if (tick == 760) {
            server(mc, level -> {
                dummy = ModEntities.TRAINING_DUMMY.get().create(level, EntitySpawnReason.COMMAND);
                dummy.snapTo(bx - 3.0, by, bz + 3.5, 90.0F, 0.0F);
                level.addFreshEntity(dummy);
                mob = (EndCreature) ModEntities.SPAWNABLE.get(key).get().create(level, EntitySpawnReason.COMMAND);
                mob.snapTo(bx + MOB_X, by + (mob.isNoGravity() ? 1.6 : 0.0), bz + 3.5, 90.0F, 0.0F);
                mob.setNoAi(true);
                mob.setPersistenceRequired();
                mob.setYHeadRot(90.0F);
                mob.setYBodyRot(90.0F);
                boolean ok = level.addFreshEntity(mob);
                com.mmorpg.MMORPG.LOGGER.info("[ENDF] {} base {} {} {} ajout={}", key, bx, by, bz, ok);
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
                com.mmorpg.MMORPG.LOGGER.info("[ENDSND] {} attaque {}", tick, anim);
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
            server(mc, l -> mob.kill(l));
            com.mmorpg.MMORPG.LOGGER.info("[ENDSND] {} mort", tick);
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
        boss.snapTo(bx + MOB_X, by, bz + 9.5, 180.0F, 0.0F);
        boss.setDeltaMovement(net.minecraft.world.phys.Vec3.ZERO);
        boss.setYHeadRot(180.0F);
        boss.setYBodyRot(180.0F);
        boss.setTarget(dummy);
    }

    /** Coup porte par le joueur de la vitrine (spectateur) : sert a briser les cristaux et frapper le coeur. */
    private static void strike(ServerLevel l, net.minecraft.world.entity.LivingEntity target) {
        var srv = l.getServer();
        var pl = srv.getPlayerList().getPlayers().isEmpty() ? null : srv.getPlayerList().getPlayers().get(0);
        if (pl != null && target.isAlive()) target.hurtServer(l, l.damageSources().playerAttack(pl), 5.0F);
    }

    private static final String[] BOSS_SHOTS = {"montee", "frappe", "suite", "effet"};

    /**
     * Boss final : apparition, les attaques a tour de role, puis le combat a mecaniques : egide (invulnerable, cristaux
     * d'ancrage brises un par un), effondrement et coups au coeur, releve, transformation en derniere forme, effondrement
     * stellaire, puis la mort. Journal [ENDSND] ; captures a chaque etape.
     */
    private static void boss(Minecraft mc, String key) {
        if (tick == 760) {
            server(mc, level -> {
                dummy = ModEntities.TRAINING_DUMMY.get().create(level, EntitySpawnReason.COMMAND);
                dummy.snapTo(bx + MOB_X, by, bz + 1.5, 180.0F, 0.0F);
                level.addFreshEntity(dummy);
                boss = (com.mmorpg.entity.end.NihilarqueEntity) ModEntities.SPAWNABLE.get(key).get().create(level, EntitySpawnReason.COMMAND);
                boss.setNoAi(true);
                placeBoss();
                level.addFreshEntity(boss);
                com.mmorpg.server.MobLevels.forceLevel(boss, key, 40);
                boss.setTarget(dummy);
                com.mmorpg.MMORPG.LOGGER.info("[ENDF] {} base {} {} {}", key, bx, by, bz);
            });
        }
        if (tick == 800) DevShowcase.shot(mc, key + "_repos");
        if (boss == null || tick < START) {
            if (FRAMES && tick >= 795) DevShowcase.shot(mc, String.format("%s_f%04d", key, frame++));
            return;
        }
        if (tick == START) {
            server(mc, l -> boss.intro());
            com.mmorpg.MMORPG.LOGGER.info("[ENDSND] {} eveil", tick);
        }
        if (tick == START + 20) DevShowcase.shot(mc, key + "_eveil_1");
        if (tick == START + 42) DevShowcase.shot(mc, key + "_eveil_2");
        int rel = tick - BOSS_START, i = rel / BOSS_GAP, k = rel % BOSS_GAP;
        int mech = BOSS_START + BOSS_MOVES.length * BOSS_GAP;          // debut des mecaniques
        if (rel >= 0 && i < BOSS_MOVES.length) {
            String id = BOSS_MOVES[i];
            if (k == 0) {
                server(mc, l -> {
                    placeBoss();
                    boss.forceMove(l, id);
                });
                com.mmorpg.MMORPG.LOGGER.info("[ENDSND] {} attaque {}", tick, id);
            }
            if (k == 36 && id.equals("appel"))                  // renforts figes pour la vitrine
                server(mc, l -> l.getEntitiesOfClass(EndCreature.class, boss.getBoundingBox().inflate(40)).forEach(c -> c.setNoAi(true)));
            if (k == 80 && id.equals("appel"))
                server(mc, l -> l.getEntitiesOfClass(EndCreature.class, boss.getBoundingBox().inflate(40)).forEach(c -> c.discard()));
            int strike = com.mmorpg.entity.end.NihilarqueAnims.STRIKE_TICKS[BOSS_ANIMS[i]];
            int[] at = {Math.max(2, strike - 4), strike + 2, strike + 14, strike + 32};
            for (int s = 0; s < 4; s++) if (k == at[s]) DevShowcase.shot(mc, key + "_" + id + "_" + (s + 1) + "_" + BOSS_SHOTS[s]);
        }
        int m = tick - mech;
        if (m == 0) {
            server(mc, l -> {
                placeBoss();
                boss.startAegis(l);
            });
            com.mmorpg.MMORPG.LOGGER.info("[ENDSND] {} egide", tick);
        }
        if (m == 40) DevShowcase.shot(mc, key + "_egide_1");
        if (m == 100) DevShowcase.shot(mc, key + "_egide_2_cristaux");
        if (m >= 110 && m < 260 && (m - 110) % 8 == 0) server(mc, l -> {             // on brise les cristaux un par un
            var list = l.getEntitiesOfClass(com.mmorpg.entity.end.NihilarqueWeakPoint.class, boss.getBoundingBox().inflate(30),
                    w -> w.kind() == com.mmorpg.entity.end.NihilarqueWeakPoint.ANCHOR && !w.broken());
            if (!list.isEmpty()) strike(l, list.get(0));
        });
        if (m == 150) DevShowcase.shot(mc, key + "_egide_3_bris");
        if (boss.mode() == com.mmorpg.entity.end.NihilarqueEntity.COLLAPSE) {
            if (collapseTick < 0) {
                collapseTick = tick;
                com.mmorpg.MMORPG.LOGGER.info("[ENDSND] {} effondrement", tick);
            }
            int c = tick - collapseTick;
            if (c == 30) DevShowcase.shot(mc, key + "_effondrement_1");
            if (c == 70) DevShowcase.shot(mc, key + "_effondrement_2_coeur");
            if (c >= 40 && c < 180 && c % 10 == 0) server(mc, l -> {
                var hearts = l.getEntitiesOfClass(com.mmorpg.entity.end.NihilarqueWeakPoint.class, boss.getBoundingBox().inflate(10),
                        w -> w.kind() == com.mmorpg.entity.end.NihilarqueWeakPoint.HEART);
                if (!hearts.isEmpty()) strike(l, hearts.get(0));
            });
        }
        if (collapseTick > 0 && riseTick < 0 && boss.mode() == com.mmorpg.entity.end.NihilarqueEntity.RISING) {
            riseTick = tick;
            com.mmorpg.MMORPG.LOGGER.info("[ENDSND] {} releve", tick);
        }
        if (riseTick > 0) {
            int r = tick - riseTick;
            if (r == 30) DevShowcase.shot(mc, key + "_releve");
            if (r == 44) {
                server(mc, l -> boss.forceFinalForm(l));
                com.mmorpg.MMORPG.LOGGER.info("[ENDSND] {} transformation", tick);
            }
            if (r == 44 + 30) DevShowcase.shot(mc, key + "_transformation_1");
            if (r == 44 + 52) DevShowcase.shot(mc, key + "_transformation_2");
            if (r == 44 + 72) DevShowcase.shot(mc, key + "_forme_ultime");
            if (r == 130) {
                server(mc, l -> {
                    placeBoss();
                    boss.forceMove(l, "ultime");
                });
                com.mmorpg.MMORPG.LOGGER.info("[ENDSND] {} ultime", tick);
            }
            if (r == 130 + 30) DevShowcase.shot(mc, key + "_ultime_1");
            if (r == 130 + 54) DevShowcase.shot(mc, key + "_ultime_2");
            if (r == 130 + 64) DevShowcase.shot(mc, key + "_ultime_3");
            if (r == 240) {
                server(mc, l -> boss.forceMove(l, "rayon"));
                com.mmorpg.MMORPG.LOGGER.info("[ENDSND] {} attaque rayon", tick);
            }
            if (r == 270) DevShowcase.shot(mc, key + "_rayon_forme_ultime");
            if (r == 320 && deathTick < 0) {
                deathTick = tick;
                server(mc, l -> {
                    boss.kill(l);
                    l.getEntitiesOfClass(EndCreature.class, boss.getBoundingBox().inflate(40)).forEach(c -> c.discard());
                });
                com.mmorpg.MMORPG.LOGGER.info("[ENDSND] {} mort", tick);
            }
        }
        if (deathTick > 0) {
            int d = tick - deathTick;
            if (d == 20) DevShowcase.shot(mc, key + "_mort_1");
            if (d == 45) DevShowcase.shot(mc, key + "_mort_2");
            if (d == 70) DevShowcase.shot(mc, key + "_mort_3");
            if (d == 90) DevShowcase.stop(mc);
        }
        if (tick > mech + 1400 && deathTick < 0) DevShowcase.stop(mc);     // garde-fou
        if (FRAMES) DevShowcase.shot(mc, String.format("%s_f%04d", key, frame++));
    }

    private static int collapseTick = -1, riseTick = -1;
}
