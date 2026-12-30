package com.mmorpg.server;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mmorpg.MMORPG;
import com.mmorpg.block.VeilBlock;
import com.mmorpg.registry.ModBlocks;
import com.mmorpg.world.AdventurePortalData.Portal;
import com.mmorpg.world.DungeonBuilder.DungeonType;
import net.minecraft.commands.arguments.blocks.BlockStateParser;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;

import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Arches des portails de donjon, une par style (data/mmorpg/portails/&lt;donjon&gt;.json, ecrites par tools/aeloria_worlds/moxel/portails/build.cjs).
 * Repere local : x = largeur, y = 0 sur le terrain, z = profondeur (0 = plan du voile). Ouverture x -2..2, y 1..7.
 */
public final class DungeonPortalStyles {
    private record Cell(int x, int y, int z, BlockState state, boolean veil) {
    }

    private static final Map<String, List<Cell>> CACHE = new HashMap<>();

    private DungeonPortalStyles() {
    }

    /** Cases du style (null si le fichier manque ou est illisible). */
    private static synchronized List<Cell> style(String id) {
        if (CACHE.containsKey(id)) return CACHE.get(id);
        List<Cell> cells = null;
        try (var in = MMORPG.class.getResourceAsStream("/data/mmorpg/portails/" + id + ".json")) {
            if (in != null) {
                JsonObject j = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
                JsonArray pal = j.getAsJsonArray("palette");
                BlockState[] states = new BlockState[pal.size()];
                for (int i = 0; i < pal.size(); i++) {
                    String s = pal.get(i).getAsString();
                    if (s.equals("VOILE")) continue;
                    try {
                        states[i] = BlockStateParser.parseForBlock(BuiltInRegistries.BLOCK, s, false).blockState();
                        // jamais d'eau : coraux, cornichons de mer, conduits... sont gorges d'eau par defaut
                        if (states[i].hasProperty(net.minecraft.world.level.block.state.properties.BlockStateProperties.WATERLOGGED)) states[i] = states[i].setValue(net.minecraft.world.level.block.state.properties.BlockStateProperties.WATERLOGGED, false);
                    } catch (Exception e) {
                        MMORPG.LOGGER.warn("[MMORPG] Portail {} : etat illisible {} ({})", id, s, e.getMessage());
                    }
                }
                cells = new ArrayList<>();
                for (var e : j.getAsJsonArray("blocks")) {
                    JsonArray a = e.getAsJsonArray();
                    int k = a.get(3).getAsInt();
                    boolean veil = pal.get(k).getAsString().equals("VOILE");
                    if (!veil && states[k] == null) continue;
                    cells.add(new Cell(a.get(0).getAsInt(), a.get(1).getAsInt(), a.get(2).getAsInt(), states[k], veil));
                }
                cells.sort(java.util.Comparator.comparingInt(Cell::y));   // les appuis d'abord
            }
        } catch (Exception e) {
            MMORPG.LOGGER.error("[MMORPG] Portail de donjon {} illisible", id, e);
            cells = null;
        }
        CACHE.put(id, cells);
        return cells;
    }

    public static boolean exists(String dungeon) {
        return DungeonType.byId(dungeon) != null && style(dungeon) != null;
    }

    /** Position monde d'une case locale ; largeur selon X (widthX) ou selon Z (quart de tour horaire). */
    public static BlockPos at(Portal p, int x, int y, int z) {
        return p.widthX() ? p.pos().offset(x, y, z) : p.pos().offset(-z, y, x);
    }

    /** Blocs de l'arche dans le monde, dans l'ordre de pose (du bas vers le haut). */
    public static Map<BlockPos, BlockState> blocks(Portal p) {
        Map<BlockPos, BlockState> out = new LinkedHashMap<>();
        List<Cell> cells = style(p.dungeon());
        DungeonType t = DungeonType.byId(p.dungeon());
        if (cells == null || t == null) return out;
        BlockState veil = ModBlocks.VOILE_DONJON.get().defaultBlockState().setValue(VeilBlock.AXIS, p.widthX() ? Direction.Axis.X : Direction.Axis.Z).setValue(VeilBlock.TEINTE, Math.min(19, t.ordinal()));
        for (Cell c : cells) out.put(at(p, c.x, c.y, c.z), c.veil ? veil : p.widthX() ? c.state : c.state.rotate(Rotation.CLOCKWISE_90));
        return out;
    }

    /** Cases du voile (l'arche est active tant qu'il est entier). */
    public static List<BlockPos> veil(Portal p) {
        List<BlockPos> out = new ArrayList<>();
        List<Cell> cells = style(p.dungeon());
        if (cells != null) for (Cell c : cells) if (c.veil) out.add(at(p, c.x, c.y, c.z));
        return out;
    }

    /** Sol sous le seuil (doit etre solide). */
    public static List<BlockPos> ground(Portal p) {
        List<BlockPos> out = new ArrayList<>();
        for (int x = -2; x <= 2; x++) out.add(at(p, x, -1, 0));
        return out;
    }
}
