package com.mmorpg.client;

import com.mmorpg.MMORPG;
import com.mmorpg.client.screen.DungeonToolScreen;
import com.mmorpg.dungeon.DungeonPlacements;
import com.mmorpg.dungeon.InstanceManager;
import com.mmorpg.registry.ModBlocks;
import com.mmorpg.world.DungeonBuilder.DungeonType;
import net.minecraft.client.Minecraft;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;

/** Vitrine de l'outil de donjon (-Pshowcase=outildonjon) : setup, vrais clics, menu, puis partie jouee avec les placements. */
final class DevDungeonToolShowcase {
    private static final List<String> FAILS = new ArrayList<>();
    private static final DungeonType T = DungeonType.byId("mine_amethyste");
    private static int step, at;
    private static BlockPos floor, single, group, chest;

    private DevDungeonToolShowcase() {
    }

    private static void server(Minecraft mc, String me, Consumer<ServerPlayer> run) {
        var s = mc.getSingleplayerServer();
        s.execute(() -> run.accept(s.getPlayerList().getPlayerByName(me)));
    }

    private static void next(int tick) {
        step++;
        at = tick;
    }

    private static void expect(boolean ok, String what) {
        if (!ok) FAILS.add(what);
        MMORPG.LOGGER.info("[OUTILDONJON] {} : {}", what, ok ? "ok" : "ECHEC");
    }

    private static void act(String what, String key, int add, String mode) {
        CompoundTag t = new CompoundTag();
        t.putString("do", what);
        t.putString("key", key);
        t.putInt("add", add);
        t.putString("mode", mode);
        ClientNet.send(new com.mmorpg.network.Payloads.DungeonSetupAction(t));
    }

    private static void look(Minecraft mc, Vec3 to) {
        var p = mc.player;
        Vec3 d = to.subtract(p.getEyePosition());
        p.setYRot((float) Math.toDegrees(Math.atan2(-d.x, d.z)));
        p.setXRot((float) -Math.toDegrees(Math.atan2(d.y, Math.hypot(d.x, d.z))));
        p.yRotO = p.getYRot();
        p.xRotO = p.getXRot();
    }

    private static void use(Minecraft mc, BlockPos on) {
        mc.gameMode.useItemOn(mc.player, InteractionHand.MAIN_HAND, new BlockHitResult(Vec3.atCenterOf(on).add(0, 0.5, 0), Direction.UP, on, false));
    }

    private static long mobs(Minecraft mc, String key) {
        var p = mc.player;
        return mc.level.getEntitiesOfClass(net.minecraft.world.entity.Mob.class, p.getBoundingBox().inflate(40),
                m -> m.isAlive() && net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getKey(m.getType()).getPath().equals(key)).size();
    }

    static void tick(Minecraft mc, int tick, String me) {
        switch (step) {
            case 0 -> {
                mc.getWindow().setWindowed(1280, 720);
                mc.options.guiScale().set(2);
                mc.resizeGui();
                server(mc, me, p -> {
                    var s = mc.getSingleplayerServer();
                    com.mmorpg.hub.CinematicManager.finish(p);
                    s.getPlayerList().op(new net.minecraft.server.players.NameAndId(p.getGameProfile()));
                    p.setGameMode(net.minecraft.world.level.GameType.CREATIVE);
                    p.getInventory().setSelectedSlot(0);
                    p.getInventory().clearContent();
                    try {
                        java.nio.file.Files.deleteIfExists(com.mmorpg.config.ConfigManager.dir().resolve("donjons").resolve(T.id + ".placements.json"));
                    } catch (java.io.IOException ignored) {
                    }
                    s.getCommands().performPrefixedCommand(p.createCommandSourceStack(), "donjonsetup " + T.id);
                });
                next(tick);
            }
            case 1 -> {
                if (mc.level.dimension().equals(InstanceManager.DIM) && mc.gui.screen() == null && mc.player.onGround() && tick - at > 200) {
                    floor = mc.player.blockPosition().below();
                    single = floor.offset(-2, 1, 4);
                    group = floor.offset(2, 1, 4);
                    chest = floor.offset(-2, 1, 2);
                    expect(mc.player.getMainHandItem().is(com.mmorpg.registry.ModItems.DUNGEON_TOOL.get()), "outil recu");
                    act("tool_only", "picassier", 0, "");
                    next(tick);
                } else if (tick - at > 2400) {
                    expect(false, "entree dans le setup");
                    step = 20;
                }
            }
            case 2 -> {
                if (tick - at > 20) {
                    use(mc, single.below());                       // vrai clic droit : un seul monstre
                    next(tick);
                }
            }
            case 3 -> {
                if (tick - at > 20) {
                    act("tool_count", "picassier", 2, "");
                    act("tool_count", "cristalope", 2, "");
                    next(tick);
                }
            }
            case 4 -> {
                if (tick - at > 20) {
                    use(mc, group.below());                        // groupe de 5
                    act("tool_mode", "", 0, "treasure");
                    next(tick);
                }
            }
            case 5 -> {
                if (tick - at > 20) {
                    use(mc, chest.below());
                    act("tool_mode", "", 0, "mobs");
                    next(tick);
                }
            }
            case 6 -> {
                if (tick - at == 20) use(mc, floor.offset(3, 0, 1));                                  // un de trop...
                if (tick - at == 50) mc.gameMode.startDestroyBlock(floor.offset(3, 0, 1), Direction.UP);   // ...retire au clic gauche
                if (tick - at == 60) mc.gameMode.stopDestroyBlock();
                look(mc, Vec3.atCenterOf(floor.offset(0, 1, 7)));
                if (tick - at > 100) {
                    var d = DungeonPlacements.get(T);
                    expect(d.mobs.size() == 2 && d.mobs.get(0).keys.size() == 1 && d.mobs.get(1).keys.size() == 5, "placements enregistres " + d.mobs.size());
                    expect(d.chests.size() == 1 && d.chests.getFirst().treasure && mc.level.getBlockState(chest).is(ModBlocks.DUNGEON_CHEST.get()), "coffre pose");
                    DevShowcase.shot(mc, "outildonjon_setup");
                    mc.gameMode.useItem(mc.player, InteractionHand.MAIN_HAND);   // clic droit en l'air : menu
                    mc.player.setXRot(-80);
                    server(mc, me, p -> DungeonPlacements.open(p, false));
                    next(tick);
                }
            }
            case 7 -> {
                if (tick - at > 40) {
                    expect(mc.gui.screen() instanceof DungeonToolScreen, "menu ouvert");
                    DevShowcase.shot(mc, "outildonjon_menu");
                    mc.gui.setScreen(null);
                    act("tool_room", "", 1, "");
                    act("tool_room", "", 1, "");
                    next(tick);
                }
            }
            case 8 -> {
                if (tick - at > 60) {
                    mc.gui.setScreen(null);
                    expect(mc.player.blockPosition().distManhattan(floor) > 4, "saut de salle");
                    DevShowcase.shot(mc, "outildonjon_salle");
                    var server = mc.getSingleplayerServer();
                    server(mc, me, p -> {
                        InstanceManager.returnToEntrance(p);
                        com.mmorpg.server.RpgPlayers.setLevel(p, 10);
                    });
                    next(tick);
                }
            }
            case 9 -> {
                if (tick - at > 100) {
                    server(mc, me, p -> {
                        InstanceManager.enterArriving(p, InstanceManager.pool(T, 0));
                    });
                    next(tick);
                }
            }
            case 10 -> {
                if (mc.level.dimension().equals(InstanceManager.DIM) && tick - at > 100 && mc.gui.screen() == null && mc.player.blockPosition().distManhattan(floor) > 100) {
                    next(tick);
                } else if (tick - at > 2400) {
                    expect(false, "entree dans l'exemplaire");
                    step = 20;
                }
            }
            case 11 -> {
                BlockPos in = mc.player.blockPosition().below();
                look(mc, Vec3.atCenterOf(in.offset(0, 1, 7)));
                if (tick - at > 100) {
                    BlockPos shift = in.subtract(floor);
                    expect(mobs(mc, "picassier") == 4, "picassiers " + mobs(mc, "picassier"));
                    expect(mobs(mc, "cristalope") == 2, "cristalopes " + mobs(mc, "cristalope"));
                    expect(mc.level.getBlockState(chest.offset(shift)).is(ModBlocks.DUNGEON_CHEST.get()), "coffre dans l'exemplaire");
                    DevShowcase.shot(mc, "outildonjon_en_jeu");
                    next(tick);
                }
            }
            case 12 -> {
                if (tick - at > 20) step = 20;
            }
            case 20 -> {
                MMORPG.LOGGER.info("[OUTILDONJON] VITRINE " + (FAILS.isEmpty() ? "OK" : "ECHEC " + FAILS));
                DevShowcase.stop(mc);
                step++;
            }
            default -> {
            }
        }
    }
}
