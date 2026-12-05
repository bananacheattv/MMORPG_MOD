package com.mmorpg.server;

import com.mmorpg.MMORPG;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.players.NameAndId;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.ChestBlock;
import net.minecraft.world.level.block.entity.ChestBlockEntity;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.core.Direction;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.server.ServerStartedEvent;

import java.util.UUID;

/** Contrôles de l'atelier d'architecte : ./gradlew runServer -ParchitectChecks (monde de développement isolé uniquement). */
@EventBusSubscriber(modid = MMORPG.MODID)
public final class DevArchitectChecks {
    private static void check(boolean c, String label) {
        if (!c) throw new AssertionError("Architect check failed: " + label);
    }

    private static CompoundTag pos(BlockPos p) {
        var t = new CompoundTag();
        t.putInt("x", p.getX());
        t.putInt("y", p.getY());
        t.putInt("z", p.getZ());
        return t;
    }

    private static String act(net.minecraft.server.level.ServerPlayer p, String action, CompoundTag d) {
        d.putString("action", action);
        return ArchitectTool.action(p, d);
    }

    private static int count(net.minecraft.server.level.ServerLevel level, BlockPos min, BlockPos max, net.minecraft.world.level.block.Block block) {
        int n = 0;
        for (BlockPos c : BlockPos.betweenClosed(min, max)) if (level.getBlockState(c).is(block)) n++;
        return n;
    }

    @SubscribeEvent(priority = net.neoforged.bus.api.EventPriority.HIGHEST)
    public static void run(ServerStartedEvent event) {
        if (!Boolean.getBoolean("mmorpg.checkArchitect")) return;
        var server = event.getServer();
        var level = server.overworld();
        var id = new com.mojang.authlib.GameProfile(UUID.randomUUID(), "ArchitectChecks");
        var p = net.neoforged.neoforge.common.util.FakePlayerFactory.get(level, id);
        BlockPos base = new BlockPos(1000, 200, 1000);
        try {
            for (int x = -3; x <= 3; x++) for (int z = -3; z <= 3; z++) level.getChunk((base.getX() >> 4) + x, (base.getZ() >> 4) + z);
            BlockPos lo = base.offset(-30, -10, -30), hi = base.offset(30, 20, 30);
            for (BlockPos c : BlockPos.betweenClosed(lo, hi)) level.setBlock(c, Blocks.AIR.defaultBlockState(), 2);
            p.snapTo(base.getX() + .5, base.getY(), base.getZ() + .5, 0, 0);
            var d = new CompoundTag();
            d.putBoolean("second", false);
            d.put("pos", pos(base));

            // accès refusé sans permission de maître du jeu
            server.getPlayerList().deop(new NameAndId(id));
            check(act(p, "corner", d.copy()).isEmpty() && act(p, "fill", new CompoundTag()).isEmpty(), "non-op ignored");
            server.getPlayerList().op(new NameAndId(id));

            // sélection 5×3×4, remplir, annuler, refaire
            BlockPos a = base.offset(2, 0, 2), b = base.offset(6, 2, 5);
            d = new CompoundTag(); d.put("pos", pos(a)); act(p, "corner", d);
            d = new CompoundTag(); d.putBoolean("second", true); d.put("pos", pos(b));
            check(act(p, "corner", d).contains("60 blocs"), "selection volume");
            d = new CompoundTag(); d.putString("block", "minecraft:stone_bricks");
            check(act(p, "fill", d).contains("60"), "fill reports 60");
            check(count(level, a, b, Blocks.STONE_BRICKS) == 60, "fill placed 60");
            check(act(p, "undo", new CompoundTag()).startsWith("Annulé"), "undo message");
            check(count(level, a, b, Blocks.AIR) == 60, "undo restores air");
            act(p, "redo", new CompoundTag());
            check(count(level, a, b, Blocks.STONE_BRICKS) == 60, "redo");

            // remplacer, vider, murs, contour
            d = new CompoundTag(); d.putString("filter", "minecraft:stone_bricks"); d.putString("block", "minecraft:oak_planks");
            act(p, "replace", d);
            check(count(level, a, b, Blocks.OAK_PLANKS) == 60, "replace");
            act(p, "clear", new CompoundTag());
            check(count(level, a, b, Blocks.AIR) == 60, "clear");
            d = new CompoundTag(); d.putString("block", "minecraft:glass");
            act(p, "walls", d);
            check(count(level, a, b, Blocks.GLASS) == 60 - 3 * 3 * 2, "walls leave 3×2 interior columns over 3 layers"); // 5×4 base : intérieur 3×2
            act(p, "undo", new CompoundTag());
            act(p, "shell", d);
            check(count(level, a, b, Blocks.GLASS) == 60 - 3 * 2 * 1, "shell leaves 3×2×1 interior");
            act(p, "undo", new CompoundTag());

            // coffre plein : jamais de lâcher au sol, contenu rendu par l'annulation, copier/coller tourné
            BlockPos chest = a;
            level.setBlock(chest, Blocks.CHEST.defaultBlockState().setValue(ChestBlock.FACING, Direction.NORTH), 3);
            ((ChestBlockEntity) level.getBlockEntity(chest)).setItem(0, new ItemStack(Items.DIAMOND, 7));
            level.setBlock(a.above(), Blocks.OAK_STAIRS.defaultBlockState().setValue(BlockStateProperties.HORIZONTAL_FACING, Direction.NORTH), 3);
            check(act(p, "copy", new CompoundTag()).contains("60 blocs"), "copy");
            act(p, "clear", new CompoundTag());
            var box = new AABB(lo.getX(), lo.getY(), lo.getZ(), hi.getX(), hi.getY(), hi.getZ());
            check(level.getEntitiesOfClass(ItemEntity.class, box).isEmpty(), "no item dropped when a full chest is erased");
            act(p, "undo", new CompoundTag());
            check(level.getBlockEntity(chest) instanceof ChestBlockEntity c && c.getItem(0).is(Items.DIAMOND) && c.getItem(0).getCount() == 7, "undo restores chest contents");
            BlockPos at = base.offset(-20, 0, -20);
            d = new CompoundTag(); d.put("pos", pos(at)); d.putInt("rotation", 1); d.putBoolean("skipAir", true);
            check(act(p, "paste", d).startsWith("Collé"), "paste");
            // rotation d'un quart de tour : (0,0,0) d'une boîte 5×4 -> (sz-1-0, 0, 0) = (3,0,0)
            BlockPos pasted = at.offset(3, 0, 0);
            check(level.getBlockEntity(pasted) instanceof ChestBlockEntity c && c.getItem(0).getCount() == 7, "pasted chest keeps contents");
            check(level.getBlockState(pasted).getValue(ChestBlock.FACING) == Direction.EAST, "pasted chest rotated");
            check(level.getBlockState(pasted.above()).getValue(BlockStateProperties.HORIZONTAL_FACING) == Direction.EAST, "pasted stairs rotated");
            act(p, "undo", new CompoundTag());
            check(level.getBlockState(pasted).isAir(), "paste undone");

            // pinceaux : sphère posée sur l'air seulement, peinture de surface, gomme
            BlockPos center = base.offset(-10, 5, 10);
            int sphere = ArchitectTool.brushCells(ArchitectTool.Shape.SPHERE, 3, center).size();
            check(sphere == 179, "sphere r3 cells " + sphere);
            d = new CompoundTag(); d.putString("mode", "place"); d.putString("shape", "SPHERE"); d.putInt("radius", 3);
            d.putString("block", "minecraft:stone"); d.put("pos", pos(center));
            act(p, "brush", d);
            check(count(level, center.offset(-3, -3, -3), center.offset(3, 3, 3), Blocks.STONE) == sphere, "brush place");
            ArchitectTool.session(p).busyUntil = 0;
            d.putString("mode", "paint"); d.putString("block", "minecraft:moss_block"); d.putBoolean("surface", true);
            act(p, "brush", d);
            check(level.getBlockState(center).is(Blocks.STONE) && level.getBlockState(center.offset(3, 0, 0)).is(Blocks.MOSS_BLOCK), "paint surface only");
            ArchitectTool.session(p).busyUntil = 0;
            d.putString("mode", "erase"); d.putInt("radius", 4);
            act(p, "brush", d);
            check(count(level, center.offset(-4, -4, -4), center.offset(4, 4, 4), Blocks.AIR) == 9 * 9 * 9, "erase");
            check(act(p, "undo", new CompoundTag()).contains("Gomme"), "brush undo");

            // garde-fous
            d = new CompoundTag(); d.put("pos", pos(base.offset(400, 0, 0)));
            check(act(p, "corner", d).contains("trop éloigné"), "reach limit");
            d = new CompoundTag(); d.putBoolean("second", true); d.put("pos", pos(base.offset(100, 60, 100)));
            act(p, "corner", d);
            d = new CompoundTag(); d.putString("block", "minecraft:stone");
            check(act(p, "fill", d).contains("trop grande"), "volume limit");
            d = new CompoundTag(); d.putString("block", "minecraft:pas_un_bloc");
            check(act(p, "fill", d).contains("Bloc inconnu"), "unknown block");
            check(count(level, lo, hi, Blocks.STONE) <= sphere, "nothing placed by refused operations");
            for (BlockPos c : BlockPos.betweenClosed(lo, hi)) level.setBlock(c, Blocks.AIR.defaultBlockState(), 2);
            MMORPG.LOGGER.info("[CODEX CHECKS] ARCHITECT PASS: permissions, selection, fill/replace/clear/walls/shell, undo/redo, chest contents kept, rotated copy/paste, brushes, limits");
        } catch (Throwable e) {
            MMORPG.LOGGER.error("[CODEX CHECKS] ARCHITECT FAIL", e);
        } finally {
            server.getPlayerList().deop(new NameAndId(id));
            server.halt(false);
        }
    }
}
