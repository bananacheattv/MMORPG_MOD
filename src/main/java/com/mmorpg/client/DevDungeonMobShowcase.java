package com.mmorpg.client;

import com.mmorpg.entity.donjonmob.DungeonMob;
import com.mmorpg.entity.dummy.TrainingDummyEntity;
import com.mmorpg.registry.ModEntities;
import net.minecraft.client.Minecraft;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.EntitySpawnReason;

/**
 * Captures des mobs exclusifs des donjons (-Pshowcase=mobdj_&lt;cle&gt;, ex. mobdj_picassier) : sur une dalle du sol de son
 * donjon dans le ciel (-Dmmorpg.mobdj.sol), le mob face a un mannequin, vu de cote (camera en spectateur). Chaque attaque est jouee a tour de role (captures avant, pendant
 * et apres la frappe, le mob revient a sa place entre deux attaques), puis la mort. Avec -Dmmorpg.mobdj.frames=true, une video fluide :
 * le jeu tourne au ralenti pendant le tournage (/tick rate -Dmmorpg.mobdj.rate, 2 par defaut) et une image est prise a chaque
 * 1/SUB de tick de jeu (-Dmmorpg.mobdj.sub, 2 par defaut : 40 images/s) depuis le rendu (sans GPU, l'image ne suit pas a 20 ticks/s) ;
 * le journal [MDJSND] donne l'instant de chaque attaque pour remixer les sons (Xvfb n'a pas de sortie audio).
 */
public final class DevDungeonMobShowcase {
    private static final boolean FRAMES = Boolean.getBoolean("mmorpg.mobdj.frames");
    private static final int START = 830, GAP = 70;
    private static final int RATE = Integer.getInteger("mmorpg.mobdj.rate", 2), SUB = Integer.getInteger("mmorpg.mobdj.sub", 2);
    private static final int FIRST = 795;
    private static int tick, frame = -1, deathTick = -1;
    private static boolean filming;
    private static String key;
    private static DungeonMob mob;
    private static TrainingDummyEntity dummy;
    /** Ecart du mob (vers +x) par rapport au centre ; la camera se place au milieu du mob et du mannequin. */
    private static final double MOB_X = Double.parseDouble(System.getProperty("mmorpg.mobdj.mobx", "3.5"));
    private static int bx, by, bz;
    /** Sol de la dalle (bloc du donjon du mob). */
    private static final String FLOOR = System.getProperty("mmorpg.mobdj.sol", "minecraft:polished_deepslate");

    private DevDungeonMobShowcase() {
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
                com.mmorpg.MMORPG.LOGGER.error("[MDJF] echec", ex);
            }
        });
    }

    public static void tick(Minecraft mc, String key) {
        if (mc.player == null || mc.level == null) return;
        tick++;
        DevDungeonMobShowcase.key = key;
        if (FRAMES && tick == FIRST - 10) scmd(mc, "tick rate " + RATE);
        if (FRAMES && tick == FIRST) filming = true;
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
        if (tick <= START && mc.gui.screen() instanceof com.mmorpg.client.screen.ClassSelectScreen) mc.gui.setScreen(null);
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
            mc.options.fov().set(Integer.getInteger("mmorpg.mobdj.fov", 50));
            mc.resizeGui();
            scmd(mc, "gamemode spectator @a");
            scmd(mc, "time set " + System.getProperty("mmorpg.mobdj.time", "5000"));
            scmd(mc, "weather clear");
            scmd(mc, "gamerule doDaylightCycle false");
            int w = 12;
            scmd(mc, "execute in " + dim + " run " + String.format("fill %d %d %d %d %d %d " + FLOOR + "", bx - w, by - 1, bz - 10, bx + w, by - 1, bz + 16 + (w - 12)));
            scmd(mc, "execute in " + dim + " run " + String.format("fill %d %d %d %d %d %d minecraft:air", bx - w, by, bz - 10, bx + w, by + 10 + 2 * (w - 12), bz + 16 + (w - 12)));
        }
        if (tick == 720) {
            float h = Float.parseFloat(System.getProperty("mmorpg.mobdj.camy", "1.5"));
            float back = Float.parseFloat(System.getProperty("mmorpg.mobdj.camz", "1.2"));
            // -Dmmorpg.mobdj.camx / camyaw : camera decalee et tournee (vue de trois quarts, utile pour une bete aux ailes deployees)
            double cx = Double.parseDouble(System.getProperty("mmorpg.mobdj.camx", "0"));
            scmd(mc, String.format(java.util.Locale.ROOT, "execute in %s run tp @a %.2f %.1f %.1f %s %s", dim, bx + 0.5 + (MOB_X - 3.5) / 2.0 + cx, by + h, bz - back,
                    System.getProperty("mmorpg.mobdj.camyaw", "0"), System.getProperty("mmorpg.mobdj.pitch", "9")));
            if (!mc.gui.hud.isHidden()) mc.gui.hud.toggle();
        }
        if (tick == 760) {
            server(mc, level -> {
                dummy = ModEntities.TRAINING_DUMMY.get().create(level, EntitySpawnReason.COMMAND);
                dummy.snapTo(bx - 3.0, by, bz + 3.5, 90.0F, 0.0F);
                level.addFreshEntity(dummy);
                mob = (DungeonMob) ModEntities.SPAWNABLE.get(key).get().create(level, EntitySpawnReason.COMMAND);
                mob.snapTo(bx + MOB_X, by + (mob.isNoGravity() ? 1.6 : 0.0), bz + 3.5, 90.0F, 0.0F);
                mob.setNoAi(true);
                mob.setPersistenceRequired();
                mob.setYHeadRot(90.0F);
                mob.setYBodyRot(90.0F);
                boolean ok = level.addFreshEntity(mob);
                com.mmorpg.MMORPG.LOGGER.info("[MDJF] {} base {} {} {} ajout={}", key, bx, by, bz, ok);
            });
        }
        if (tick == 800) DevShowcase.shot(mc, key + "_repos");
        if (mob == null || tick < START) {
            return;
        }
        int attacks = mob.anims.length - 4;                       // 0 repos, 1 deplacement, attaques, degats, mort
        int rel = tick - START, i = rel / GAP, k = rel % GAP;
        if (i < attacks) {
            int anim = 2 + i, strike = mob.strikeTick(anim);
            if (k == 0) {
                server(mc, l -> mob.startAttack(anim, dummy));
                com.mmorpg.MMORPG.LOGGER.info("[MDJSND] {} attaque {}", tick, anim);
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
            com.mmorpg.MMORPG.LOGGER.info("[MDJSND] {} mort", tick);
        }
        if (deathTick > 0) {
            int d = tick - deathTick;
            if (d == 8) DevShowcase.shot(mc, key + "_mort_1");
            if (d == 20) DevShowcase.shot(mc, key + "_mort_2");
            if (d == 34) DevShowcase.shot(mc, key + "_mort_3");
            if (d == 50) {
                filming = false;
                if (FRAMES) scmd(mc, "tick rate 20");
                DevShowcase.stop(mc);
            }
        }
    }

    /**
     * Apres chaque image rendue : une capture par 1/SUB de tick de jeu (instant = tick + fraction du rendu). Une case
     * sautee (rendu trop lent) reste un trou dans la numerotation : remix_video.py la comble par l'image precedente.
     */
    public static void frame(Minecraft mc) {
        if (!filming || key == null || mc.level == null) return;
        float pt = mc.getDeltaTracker().getGameTimeDeltaPartialTick(false);
        int slot = (int) Math.floor(((tick - FIRST) + pt) * SUB);
        if (slot <= frame) return;
        frame = slot;
        DevShowcase.shot(mc, String.format("%s_f%04d", key, slot));
    }
}
