package com.mmorpg.dungeon;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.mmorpg.world.DungeonBuilder;
import com.mmorpg.world.DungeonBuilder.DungeonType;
import com.mmorpg.world.WaypointData;
import com.mmorpg.zone.ZoneData;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.IronBarsBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.WallBlock;
import net.minecraft.world.level.block.FenceBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.AABB;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

/**
 * Pose un donjon a partir de son plan ({@link Blueprint}) : blocs, raccords des murets et escaliers, coffres, epreuves et zones
 * d'annonce. Rejouer la construction au meme endroit ne pose que les blocs qui different : c'est aussi la remise a neuf.
 */
public final class StyledDungeon {
    /** Pose sans reaction des voisins : tout le plan est deja a sa forme finale. */
    static final int FLAGS = Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE | Block.UPDATE_SUPPRESS_DROPS | Block.UPDATE_SKIP_ON_PLACE;
    /** Largeur (en x) d'une tranche de construction. */
    private static final int SLICE = 2;

    private StyledDungeon() {
    }

    /** Construction decoupee en etapes : d'un coup ({@link #build}) ou etalee sur plusieurs ticks (exemplaires, avec progression). */
    public static final class Job {
        final ServerLevel level;
        /** Origine de l'exemplaire (pieds du joueur : y = 1 du plan). */
        final BlockPos o;
        final DungeonType t;
        final Blueprint bp;
        final int bonus;
        /** Donjon de setup (admin) : le modele enregistre n'est pas recopie. */
        final boolean setup;
        public final BlockPos tp;
        private short[] cells;
        private final List<Runnable> steps = new ArrayList<>();

        Job(ServerLevel level, BlockPos origin, DungeonType t, int bonus, boolean setup) {
            this.level = level;
            this.o = origin;
            this.t = t;
            this.bp = Blueprint.of(t);
            this.bonus = bonus;
            this.setup = setup;
            this.tp = Blueprint.at(origin, bp.meta.spawn);
            steps.add(this::clear);
            steps.add(this::climate);
            for (int x = 0; x < bp.w; x += SLICE) {
                int a = x;
                steps.add(() -> place(a, Math.min(bp.w, a + SLICE)));
            }
            for (int x = 0; x < bp.w; x += SLICE * 4) {
                int a = x;
                steps.add(() -> connect(a, Math.min(bp.w, a + SLICE * 4)));
            }
            var template = setup ? null : DungeonTemplate.get(t);
            if (template != null) {
                for (int k = 0; k < DungeonTemplate.slices(template); k++) {
                    int slice = k;
                    steps.add(() -> DungeonTemplate.paste(level, o, template, slice));
                }
                steps.add(() -> DungeonTemplate.finish(level, o, template));
            }
            steps.add(this::refillChests);
            steps.add(this::register);
        }

        public int size() {
            return steps.size();
        }

        public void run(int i) {
            steps.get(i).run();
        }

        private String key() {
            return t.id + "_" + o.getX() + "_" + o.getZ();
        }

        AABB area() {
            return new AABB(o.getX() + bp.x0, o.getY() + bp.y0 - 1, o.getZ() + bp.z0, o.getX() + bp.x0 + bp.w, o.getY() + bp.y0 + bp.h, o.getZ() + bp.z0 + bp.d);
        }

        /** Oublie les epreuves, zones et textes d'une construction precedente au meme endroit. */
        private void clear() {
            var data = TrialData.get(level.getServer());
            for (var t : data.all()) if (t.dim().equals(level.dimension()) && area().contains(t.pos().get(0), t.pos().get(1), t.pos().get(2))) TrialManager.forget(level, t.id());
            data.removeInside(level.dimension(), o.getX() + bp.x0, o.getZ() + bp.z0, o.getX() + bp.x0 + bp.w, o.getZ() + bp.z0 + bp.d);
            for (DungeonType other : DungeonType.values()) {
                ZoneData.get(level.getServer()).removeOverlapping(level.dimension(), other.id + "_", o.getX() + bp.x0, o.getZ() + bp.z0, o.getX() + bp.x0 + bp.w, o.getZ() + bp.z0 + bp.d);
            }
            Textes.clear(level, area(), null);
            cells = bp.cells();
        }

        /** Biome propre au donjon : teinte de la lumiere, brouillard, particules et boucle sonore (voir donjons/build.cjs). */
        private void climate() {
            var want = level.registryAccess().lookupOrThrow(net.minecraft.core.registries.Registries.BIOME)
                    .get(net.minecraft.resources.ResourceKey.create(net.minecraft.core.registries.Registries.BIOME, com.mmorpg.MMORPG.id("donjon_" + t.id)));
            if (want.isEmpty()) return;
            List<net.minecraft.world.level.chunk.ChunkAccess> sent = new ArrayList<>();
            for (int cx = (o.getX() + bp.x0) >> 4; cx <= (o.getX() + bp.x0 + bp.w) >> 4; cx++) for (int cz = (o.getZ() + bp.z0) >> 4; cz <= (o.getZ() + bp.z0 + bp.d) >> 4; cz++) {
                var chunk = level.getChunk(cx, cz);
                if (chunk.getNoiseBiome(cx << 2, o.getY() >> 2, cz << 2).is(want.get())) continue;
                chunk.fillBiomesFromNoise((x, y, z) -> want.get());
                chunk.markUnsaved();
                sent.add(chunk);
            }
            if (!sent.isEmpty()) level.getChunkSource().chunkMap.resendBiomesForChunks(sent);
        }

        private void place(int xa, int xb) {
            BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
            int ox = o.getX() + bp.x0, oy = o.getY() - 1 + bp.y0, oz = o.getZ() + bp.z0;
            for (int x = xa; x < xb; x++) for (int z = 0; z < bp.d; z++) {
                int i = (x * bp.d + z) * bp.h;
                for (int y = 0; y < bp.h; y++) {
                    int v = cells[i + y];
                    if (v == 0) continue;
                    BlockState s = bp.palette[v];
                    BlockState old = level.getBlockState(p.set(ox + x, oy + y, oz + z));
                    if (old == s || joins(s) && old.is(s.getBlock()) && sameSet(old, s)) continue;
                    level.setBlock(p, s, FLAGS);
                }
            }
        }

        private static boolean joins(BlockState s) {
            Block b = s.getBlock();
            return b instanceof WallBlock || b instanceof FenceBlock || b instanceof IronBarsBlock || b instanceof StairBlock;
        }

        /** Meme bloc deja raccorde : on ne le defait pas (seul un escalier peut etre tourne autrement). */
        private static boolean sameSet(BlockState a, BlockState b) {
            return !(a.getBlock() instanceof StairBlock) || a.getValue(StairBlock.FACING) == b.getValue(StairBlock.FACING) && a.getValue(StairBlock.HALF) == b.getValue(StairBlock.HALF);
        }

        /** Murets, barrieres, vitres et angles d'escalier prennent la forme de leur voisinage. */
        private void connect(int xa, int xb) {
            boolean[] join = new boolean[bp.palette.length];
            for (int i = 2; i < join.length; i++) join[i] = joins(bp.palette[i]);
            BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
            for (int x = xa; x < xb; x++) for (int z = 0; z < bp.d; z++) {
                int i = (x * bp.d + z) * bp.h;
                for (int y = 0; y < bp.h; y++) {
                    if (!join[cells[i + y]]) continue;
                    p.set(o.getX() + bp.x0 + x, o.getY() - 1 + bp.y0 + y, o.getZ() + bp.z0 + z);
                    BlockState s = level.getBlockState(p), n = Block.updateFromNeighbourShapes(s, level, p);
                    if (n != s && !n.isAir()) level.setBlock(p, n, FLAGS);
                }
            }
            if (xb >= bp.w) cells = null;
        }

        private void register() {
            boolean inst = level.dimension().equals(InstanceManager.DIM);
            var server = level.getServer();
            if (!inst) {                                                    // hors exemplaire : le donjon est un point de passage
                WaypointData data = WaypointData.get(server);
                data.removeAt(level.dimension(), tp);
                data.create(level.dimension(), tp, t.label, WaypointData.DUNGEON, t.level, new UUID(0, 0));
            }
            TrialData trials = TrialData.get(server);
            for (int i = 0; i < bp.meta.trials.size(); i++) {
                var s = bp.meta.trials.get(i);
                boolean fight = t.mobs.isEmpty() && s.k.equals(TrialData.AMBUSH);
                if (fight) continue;
                trials.add(new TrialData.Trial(key() + "_t" + (i + 1), s.k, level.dimension(), box(s.b), s.g == null ? List.of() : box(s.g), s.gb == null ? "" : s.gb, pos(s.p),
                        List.of(), List.of(), t.level + 4 * bonus, s.d + bonus, List.of(), s.t, s.h, false));
            }
            ZoneData zones = ZoneData.get(server);
            zones.add(new ZoneData.Zone(key(), t.label, level.dimension(), o.getX() + bp.x0, o.getZ() + bp.z0, o.getX() + bp.x0 + bp.w, o.getZ() + bp.z0 + bp.d,
                    true, true, false, ZoneData.Zone.STYLE_DUNGEON, t.lore + "|Donjon · niveau " + (t.level + 5 * bonus) + (bonus == 1 ? " · héroïque" : bonus >= 2 ? " · mythique" : "")));
            int[] a = bp.meta.arena;
            zones.add(new ZoneData.Zone(key() + "_boss", arenaName(bp), level.dimension(), o.getX() + a[0] - a[3], o.getZ() + a[2] - a[3], o.getX() + a[0] + a[3], o.getZ() + a[2] + a[3],
                    true, true, false, ZoneData.Zone.STYLE_BOSS, "Boss · niveau " + (t.level + 5 * bonus)));
        }

        private List<Integer> pos(int[] p) {
            return List.of(o.getX() + p[0], o.getY() - 1 + p[1], o.getZ() + p[2]);
        }

        private List<Integer> box(int[] b) {
            return List.of(o.getX() + b[0], o.getY() - 1 + b[1], o.getZ() + b[2], o.getX() + b[3], o.getY() - 1 + b[4], o.getZ() + b[5]);
        }

        /** Remplit les coffres du plan (ou du modele enregistre par un administrateur). */
        void refillChests() {
            var template = setup ? null : DungeonTemplate.get(t);
            if (template != null) {
                DungeonTemplate.fillChests(level, o, template, t, bonus);
                DungeonPlacements.applyChests(level, o, t, bonus);
                return;
            }
            var r = level.getRandom();
            for (JsonElement e : bp.meta.chests) {
                JsonArray c = e.getAsJsonArray();
                int tier = c.get(4).getAsInt();
                BlockPos at = Blueprint.at(o, c);
                var loot = tier >= 2 ? DungeonLoot.treasure(t, r, bonus) : DungeonLoot.room(t, r);
                if (tier == 1) loot.addAll(DungeonLoot.room(t, r));
                DungeonBuilder.chest(level, at, loot.size() > 27 ? new ArrayList<>(loot.subList(0, 27)) : loot, r);
                BlockState s = level.getBlockState(at);
                var face = net.minecraft.core.Direction.byName(c.get(3).getAsString());
                if (face != null && s.hasProperty(BlockStateProperties.HORIZONTAL_FACING)) level.setBlock(at, s.setValue(BlockStateProperties.HORIZONTAL_FACING, face), Block.UPDATE_CLIENTS);
            }
            DungeonPlacements.applyChests(level, o, t, bonus);
        }
    }

    static String arenaName(Blueprint bp) {
        for (var r : bp.meta.rooms) if (r.k.equals("boss")) return r.n;
        return "Antre du boss";
    }

    public static Job prepare(ServerLevel level, BlockPos origin, DungeonType t, int bonus) {
        return new Job(level, origin, t, bonus, false);
    }

    /** Donjon de setup : plan d'origine (difficulte normale), sans modele ; l'administrateur le modifie puis l'enregistre. */
    public static Job prepareSetup(ServerLevel level, BlockPos origin, DungeonType t) {
        return new Job(level, origin, t, 0, true);
    }

    /** Remet des objets neufs dans les coffres d'un exemplaire. */
    public static void refill(ServerLevel level, BlockPos origin, DungeonType t, int bonus) {
        new Job(level, origin, t, bonus, false).refillChests();
    }

    /** @return la position d'arrivee */
    public static BlockPos build(ServerLevel level, BlockPos origin, DungeonType t) {
        return build(level, origin, t, 0);
    }

    /** @param bonus difficulte : 0 normal, 1 heroique, 2 mythique (epreuves plus dures, monstres plus forts, meilleur butin) */
    public static BlockPos build(ServerLevel level, BlockPos origin, DungeonType t, int bonus) {
        Job job = prepare(level, origin, t, bonus);
        for (int i = 0; i < job.size(); i++) job.run(i);
        return job.tp;
    }
}
