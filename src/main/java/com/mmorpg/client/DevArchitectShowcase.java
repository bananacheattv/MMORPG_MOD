package com.mmorpg.client;

import com.mmorpg.MMORPG;
import net.minecraft.client.Minecraft;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.List;

/** Vitrine de l'atelier d'architecte (-Pshowcase=architecte) : vrais clics de la baguette, paquets, serveur integre, captures. */
final class DevArchitectShowcase {
    private static final List<String> FAILS = new ArrayList<>();

    private DevArchitectShowcase() {
    }

    private static void aim(Minecraft mc, double x, double y, double z) {
        var p = mc.player;
        Vec3 eye = p.getEyePosition();
        double dx = x - eye.x, dy = y - eye.y, dz = z - eye.z;
        float yaw = (float) Math.toDegrees(Math.atan2(-dx, dz)), pitch = (float) -Math.toDegrees(Math.atan2(dy, Math.sqrt(dx * dx + dz * dz)));
        p.setYRot(yaw);
        p.setXRot(pitch);
        p.yRotO = yaw;
        p.xRotO = pitch;
        p.setYHeadRot(yaw);
    }

    private static CompoundTag pos(int x, int y, int z) {
        var t = new CompoundTag();
        t.putInt("x", x);
        t.putInt("y", y);
        t.putInt("z", z);
        return t;
    }

    private static void expect(boolean ok, String what) {
        if (!ok) FAILS.add(what);
    }

    private static final java.util.concurrent.atomic.AtomicBoolean READY = new java.util.concurrent.atomic.AtomicBoolean();
    private static int step, at;
    private static double[] look;

    /** Etape suivante quand la condition est vraie (le serveur integre peut etre occupe), ou apres 30 s. */
    private static boolean until(int tick, boolean condition, String what) {
        if (condition || tick - at > 600) {
            if (!condition) FAILS.add(what);
            step++;
            at = tick;
            return true;
        }
        return false;
    }

    private static boolean after(int tick, int delay) {
        if (tick - at < delay) return false;
        step++;
        at = tick;
        return true;
    }

    static void tick(Minecraft mc, int tick, String me) {
        var level = mc.level;
        if (look != null) aim(mc, look[0], look[1], look[2]);
        switch (step) {
            case 0 -> {
                mc.getSingleplayerServer().execute(() -> {
                    var server = mc.getSingleplayerServer();
                    var p = server.getPlayerList().getPlayerByName(me);
                    var sl = server.overworld();
                    com.mmorpg.hub.CinematicManager.finish(p);
                    p.setGameMode(net.minecraft.world.level.GameType.CREATIVE);
                    server.getPlayerList().op(new net.minecraft.server.players.NameAndId(p.getGameProfile()));   // monde solo sans triche : l'outil exige un OP
                    for (int x = -22; x <= 22; x++)
                        for (int z = -22; z <= 22; z++) {
                            sl.setBlock(new BlockPos(x, 99, z), ((x + z) & 1) == 0 ? Blocks.SMOOTH_STONE.defaultBlockState() : Blocks.POLISHED_ANDESITE.defaultBlockState(), 2);
                            for (int y = 100; y < 116; y++) sl.setBlock(new BlockPos(x, y, z), Blocks.AIR.defaultBlockState(), 2);
                        }
                    p.teleportTo(sl, 0.5, 100, 15.5, java.util.Set.of(), 180F, 25F, true);
                    p.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, new net.minecraft.world.item.ItemStack(com.mmorpg.registry.ModItems.ARCHITECT_WAND.get()));
                    server.getCommands().performPrefixedCommand(server.createCommandSourceStack().withSuppressedOutput(), "time set noon");
                    server.getCommands().performPrefixedCommand(server.createCommandSourceStack().withSuppressedOutput(), "weather clear");
                    READY.set(true);
                });
                step++;
                at = tick;
            }
            case 1 -> {
                if (until(tick, READY.get(), "preparation du serveur")) {
                    mc.gui.setScreen(null);
                    mc.getWindow().setWindowed(1280, 720);
                    mc.options.guiScale().set(2);
                    mc.resizeGui();
                }
            }
            case 2 -> {
                if (after(tick, 40)) {
                    ArchitectClient.tool = ArchitectClient.Tool.SELECTION;
                    aim(mc, -4.5, 100, -5.5);
                    ArchitectClient.perform(false);   // vrai clic gauche : coin 1 sur le sol (-5, 99, -6)
                    var d = new CompoundTag();
                    d.putBoolean("second", true);
                    d.put("pos", pos(3, 104, 1));     // coin 2 en hauteur (meme paquet qu'un clic droit)
                    ArchitectClient.send("corner", d);
                    look = new double[]{0, 101, -2};
                }
            }
            case 3 -> until(tick, new BlockPos(-5, 99, -6).equals(ArchitectClient.a) && new BlockPos(3, 104, 1).equals(ArchitectClient.b), "coins " + ArchitectClient.a + " " + ArchitectClient.b);
            case 4 -> {
                if (after(tick, 10)) {
                    DevShowcase.shot(mc, "architecte_selection");
                    var d = new CompoundTag();
                    d.putString("block", "minecraft:deepslate_bricks");
                    ArchitectClient.send("walls", d);
                }
            }
            case 5 -> until(tick, level.getBlockState(new BlockPos(-5, 102, -2)).is(Blocks.DEEPSLATE_BRICKS) && level.getBlockState(new BlockPos(0, 102, -2)).isAir(), "murs");
            case 6 -> {
                if (after(tick, 10)) {
                    DevShowcase.shot(mc, "architecte_murs");
                    ArchitectClient.tool = ArchitectClient.Tool.PINCEAU;
                    ArchitectClient.shape = com.mmorpg.server.ArchitectTool.Shape.SPHERE;
                    ArchitectClient.radius = 3;
                    ArchitectClient.block = "minecraft:moss_block";
                    look = new double[]{9.5, 100, 7.5};
                }
            }
            case 7 -> {
                if (after(tick, 10)) DevShowcase.shot(mc, "architecte_apercu_pinceau");
            }
            case 8 -> {
                if (after(tick, 5)) {
                    look = null;
                    ArchitectClient.perform(true);   // vrai clic droit : sphere de mousse posee sur le sol
                    look = new double[]{9.5, 100, 7.5};
                }
            }
            case 9 -> until(tick, level.getBlockState(new BlockPos(9, 103, 7)).is(Blocks.MOSS_BLOCK), "pinceau sphere");
            case 10 -> {
                if (after(tick, 10)) {
                    DevShowcase.shot(mc, "architecte_pinceau");
                    ArchitectClient.send("copy", null);
                    ArchitectClient.tool = ArchitectClient.Tool.COLLER;
                    ArchitectClient.rotation = 1;
                    look = new double[]{-13.5, 100, 6.5};
                }
            }
            case 11 -> until(tick, ArchitectClient.clipX == 9 && ArchitectClient.clipY == 6 && ArchitectClient.clipZ == 8, "presse-papiers " + ArchitectClient.clipX + "x" + ArchitectClient.clipY + "x" + ArchitectClient.clipZ);
            case 12 -> {
                if (after(tick, 10)) DevShowcase.shot(mc, "architecte_apercu_collage");
            }
            case 13 -> {
                if (after(tick, 5)) ArchitectClient.perform(true);
            }
            // ancre (-14, 100, 6) ; boîte tournée 8 (x) × 9 (z) : le mur (0,1,0) devient (7,1,0)
            case 14 -> until(tick, level.getBlockState(new BlockPos(-7, 100, 6)).is(Blocks.DEEPSLATE_BRICKS), "collage tourne");
            case 15 -> {
                if (after(tick, 10)) {
                    DevShowcase.shot(mc, "architecte_collage");
                    ArchitectClient.send("undo", null);
                }
            }
            case 16 -> until(tick, level.getBlockState(new BlockPos(-7, 100, 6)).isAir(), "annuler le collage");
            case 17 -> {
                if (after(tick, 10)) {
                    DevShowcase.shot(mc, "architecte_annuler");
                    mc.gui.setScreen(new com.mmorpg.client.screen.ArchitectScreen());
                }
            }
            case 18 -> {
                if (after(tick, 25)) DevShowcase.shot(mc, "architecte_menu");
            }
            case 19 -> {
                if (after(tick, 10)) {
                    MMORPG.LOGGER.info("[ARCHITECTE] VITRINE " + (FAILS.isEmpty() ? "OK" : "ECHEC " + FAILS));
                    DevShowcase.stop(mc);
                }
            }
            default -> {
            }
        }
    }

}
