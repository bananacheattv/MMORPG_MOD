package com.mmorpg.dungeon;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.mmorpg.dungeon.TrialData.Trial;
import com.mmorpg.registry.ModSounds;
import com.mmorpg.world.DungeonBuilder.DungeonType;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Set;
import java.util.UUID;

/** Salles de reflexion : chacune tire une nouvelle enigme, toujours resoluble, a chaque partie. */
final class Enigmes {
    private Enigmes() {
    }

    static Epreuve create(ServerLevel l, Trial t, Blueprint.Spec s, DungeonType type, long seed) {
        return switch (s.k) {
            case "lumieres" -> new Lumieres(l, t, s, type, seed);
            case "leviers" -> new Leviers(l, t, s, type, seed);
            case "vitrail" -> new Vitrail(l, t, s, type, seed);
            case "cadrans" -> new Cadrans(l, t, s, type, seed);
            case "rayons" -> new Rayons(l, t, s, type, seed);
            case "caisses" -> new Caisses(l, t, s, type, seed);
            case "dalles" -> new Dalles(l, t, s, type, seed);
            case "sentier" -> new Sentier(l, t, s, type, seed);
            case "paires" -> new Paires(l, t, s, type, seed);
            case "menteurs" -> new Menteurs(l, t, s, type, seed);
            case "sphinx" -> new Sphinx(l, t, s, type, seed);
            case "flammes" -> new Flammes(l, t, s, type, seed);
            case "portails" -> new Portails(l, t, s, type, seed);
            case "simon" -> new Melodie(l, t, s, type, seed);
            case "ordre" -> new Ordre(l, t, s, type, seed);
            case "targets" -> new Cibles(l, t, s, type, seed);
            default -> null;
        };
    }

    /** Dedale deja resolu : toutes ses arches menent a la sortie (nul ne reste enferme dans une chambre). */
    static void passage(ServerLevel level, Blueprint.Spec s, BlockPos o) {
        int[] g = Epreuve.ints(s.x.get("goal"));
        for (ServerPlayer p : level.players()) {
            BlockPos b = p.blockPosition();
            if (p.isSpectator() || p.distanceToSqr(Vec3.atCenterOf(o)) > 400 * 400) continue;
            for (int[] a : s.pads) {
                if (!b.equals(Blueprint.at(o, a))) continue;
                BlockPos to = Blueprint.at(o, g);
                p.teleportTo(level, to.getX() + 0.5, to.getY(), to.getZ() + 0.5, Set.of(), g.length > 3 ? g[3] : p.getYRot(), 0F, true);
                level.playSound(null, to, ModSounds.TELEPORT.get(), net.minecraft.sounds.SoundSource.PLAYERS, 0.8F, 1.0F);
                break;
            }
        }
    }

    // ================================================================== lampes a basculer

    /** Toucher une dalle la retourne avec ses voisines ; le melange part de la solution, donc toujours resoluble. */
    private static final class Lumieres extends Epreuve {
        private boolean[] on;
        private final List<Integer> moves = new ArrayList<>();
        private final int n;

        Lumieres(ServerLevel l, Trial t, Blueprint.Spec s, DungeonType type, long seed) {
            super(l, t, s, type, seed);
            n = num("n", 3);
        }

        @Override void arm() {
            on = new boolean[n * n];
            Arrays.fill(on, true);
            moves.clear();
            int presses = Math.min(n * n - 1, 2 + n + diff);
            while (moves.size() < presses) {
                int k = rnd.nextInt(n * n);
                if (!moves.contains(k)) { moves.add(k); flip(k); }
            }
            if (all()) { flip(moves.removeLast()); }
            for (int i = 0; i < on.length; i++) show(i);
        }

        private boolean all() {
            for (boolean b : on) if (!b) return false;
            return true;
        }

        private void flip(int k) {
            int x = k % n, z = k / n;
            for (int[] d : new int[][]{{0, 0}, {1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {
                int a = x + d[0], b = z + d[1];
                if (a >= 0 && b >= 0 && a < n && b < n) on[b * n + a] = !on[b * n + a];
            }
        }

        private void show(int i) {
            paint(s.pads[i], size(), s.s[on[i] ? 1 : 0]);
        }

        @Override boolean click(ServerPlayer p, BlockPos pos) {
            int k = padAt(s.pads, pos, size());
            if (k < 0) return false;
            flip(k);
            for (int i = 0; i < on.length; i++) show(i);
            note(pos, k);
            if (all()) win(p);
            return true;
        }

        @Override void solve(ServerPlayer p) {
            for (int k : List.copyOf(moves)) click(p, at(s.pads[k]));
        }
    }

    /** Chaque commande inverse plusieurs lampes. */
    private static final class Leviers extends Epreuve {
        private boolean[] on;
        private int[] mask;
        private final List<Integer> moves = new ArrayList<>();
        private int[][] lamps;

        Leviers(ServerLevel l, Trial t, Blueprint.Spec s, DungeonType type, long seed) {
            super(l, t, s, type, seed);
        }

        @Override void arm() {
            lamps = points("lamps");
            int n = s.pads.length, m = lamps.length;
            mask = new int[n];
            Set<Integer> used = new java.util.HashSet<>();
            for (int i = 0; i < n; i++) {
                int v;
                do {
                    v = 1 << (i % m);
                    int extra = 1 + rnd.nextInt(2);
                    while (Integer.bitCount(v) < 1 + extra) v |= 1 << rnd.nextInt(m);
                } while (!used.add(v));
                mask[i] = v;
            }
            do {
                on = new boolean[m];
                Arrays.fill(on, true);
                moves.clear();
                int presses = 2 + rnd.nextInt(Math.max(1, n - 2));
                while (moves.size() < presses) {
                    int k = rnd.nextInt(n);
                    if (!moves.contains(k)) { moves.add(k); flip(k); }
                }
            } while (all());
            for (int i = 0; i < m; i++) paint(lamps[i], size(), s.s[on[i] ? 1 : 0]);
        }

        private boolean all() {
            for (boolean b : on) if (!b) return false;
            return true;
        }

        private void flip(int k) {
            for (int i = 0; i < on.length; i++) if ((mask[k] >> i & 1) == 1) on[i] = !on[i];
        }

        @Override boolean click(ServerPlayer p, BlockPos pos) {
            int k = padAt(s.pads, pos, new int[]{1, 1, 1});
            if (k < 0) return false;
            flip(k);
            for (int i = 0; i < on.length; i++) {
                if ((mask[k] >> i & 1) == 0) continue;
                paint(lamps[i], size(), s.s[on[i] ? 1 : 0]);
                line(Vec3.atCenterOf(pos), Vec3.atCenterOf(at(lamps[i])), on[i] ? 0xFFE070 : 0x8090A0, 0.5);
            }
            note(pos, k);
            if (all()) win(p);
            return true;
        }

        @Override void solve(ServerPlayer p) {
            for (int k : List.copyOf(moves)) click(p, at(s.pads[k]));
        }
    }

    // ================================================================== couleurs a reproduire

    private static final class Vitrail extends Epreuve {
        private int[] goal, now;
        private int[][] model;
        private int[] msz;

        Vitrail(ServerLevel l, Trial t, Blueprint.Spec s, DungeonType type, long seed) {
            super(l, t, s, type, seed);
        }

        @Override void arm() {
            model = points("model");
            msz = ints(s.x.get("msz"));
            int n = s.pads.length, c = Math.min(s.s.length, 3 + (diff > 0 ? 1 : 0));
            goal = new int[n];
            now = new int[n];
            for (int i = 0; i < n; i++) goal[i] = rnd.nextInt(c);
            if (Arrays.stream(goal).allMatch(v -> v == 0)) goal[0] = 1;
            for (int i = 0; i < n; i++) {
                paint(model[i], msz, s.s[goal[i]]);
                paint(s.pads[i], size(), s.s[0]);
            }
        }

        private int colors() {
            return Math.min(s.s.length, 3 + (diff > 0 ? 1 : 0));
        }

        @Override boolean click(ServerPlayer p, BlockPos pos) {
            int k = padAt(s.pads, pos, size());
            if (k < 0) return padAt(model, pos, msz) >= 0;
            now[k] = (now[k] + 1) % colors();
            paint(s.pads[k], size(), s.s[now[k]]);
            note(pos, now[k]);
            if (Arrays.equals(goal, now)) win(p);
            return true;
        }

        @Override void solve(ServerPlayer p) {
            for (int i = 0; i < goal.length && !over; i++) while (now[i] != goal[i] && !over) click(p, at(s.pads[i]));
        }
    }

    /** Code a cadrans : chaque symbole est grave ailleurs dans le donjon, sous son rang. */
    private static final class Cadrans extends Epreuve {
        private static final String[] ROMAN = {"I", "II", "III", "IV", "V", "VI"};
        private int[] goal, now;
        private int[][] clues;

        Cadrans(ServerLevel l, Trial t, Blueprint.Spec s, DungeonType type, long seed) {
            super(l, t, s, type, seed);
        }

        @Override void arm() {
            clues = points("clues");
            int n = s.pads.length;
            goal = new int[n];
            now = new int[n];
            for (int i = 0; i < n; i++) goal[i] = rnd.nextInt(s.s.length);
            if (Arrays.stream(goal).allMatch(v -> v == 0)) goal[0] = 1;
            stop();
            for (int i = 0; i < n; i++) {
                paint(clues[i], new int[]{1, 1, 1}, s.s[goal[i]]);
                paint(s.pads[i], new int[]{1, 1, 1}, s.s[0]);
                text(new double[]{s.pads[i][0] + 0.5, s.pads[i][1] + 1.15, s.pads[i][2] + 0.5}, ROMAN[i], 0xFFD070, 1.4F);
            }
        }

        /** Les indices sont loin : leur rang ne s'affiche (particules, texte) que devant eux. */
        @Override void tick(List<ServerPlayer> in, long now) {
            if (now % 20 != 0) return;
            for (int i = 0; i < clues.length; i++) {
                Vec3 c = center(clues[i], new int[]{1, 1, 1});
                for (ServerPlayer p : level.players()) {
                    if (p.distanceToSqr(c) > 49 || p.isSpectator()) continue;
                    sparkle(c, 0xFFD070, 6, 0.45);
                    say(p, "Symbole gravé : rang " + ROMAN[i], WARN);
                }
            }
        }

        @Override boolean click(ServerPlayer p, BlockPos pos) {
            int k = padAt(s.pads, pos, new int[]{1, 1, 1});
            if (k < 0) {
                int c = padAt(clues, pos, new int[]{1, 1, 1});
                if (c >= 0) say(p, "Symbole gravé : rang " + ROMAN[c], WARN);
                return c >= 0;
            }
            now[k] = (now[k] + 1) % s.s.length;
            paint(s.pads[k], new int[]{1, 1, 1}, s.s[now[k]]);
            note(pos, now[k]);
            if (Arrays.equals(goal, now)) win(p);
            return true;
        }

        @Override void solve(ServerPlayer p) {
            for (int i = 0; i < goal.length && !over; i++) while (now[i] != goal[i] && !over) click(p, at(s.pads[i]));
        }
    }

    // ================================================================== rayon de lumiere

    private static final class Rayons extends Epreuve {
        private static final int[][] V = {{0, -1}, {1, 0}, {0, 1}, {-1, 0}};
        private static final Direction[] FACE = {Direction.NORTH, Direction.EAST, Direction.SOUTH, Direction.WEST};
        private final List<Vec3> path = new ArrayList<>();
        private String[] map;
        private int cell, ox, oy, oz, dir, color;
        private int[] src, face, sol;
        private int[][] goals;
        private boolean[] lit;

        Rayons(ServerLevel l, Trial t, Blueprint.Spec s, DungeonType type, long seed) {
            super(l, t, s, type, seed);
        }

        @Override void arm() {
            JsonArray m = s.x.getAsJsonArray("map");
            map = new String[m.size()];
            for (int i = 0; i < map.length; i++) map[i] = m.get(i).getAsString();
            cell = num("cell", 2);
            ox = num("ox", 0);
            oy = num("oy", 1);
            oz = num("oz", 0);
            dir = num("dir", 0);
            color = num("color", 0xFFE9A0);
            src = ints(s.x.get("src"));
            sol = ints(s.x.get("sol"));
            goals = points("goals");
            face = new int[s.pads.length];
            do {
                for (int i = 0; i < face.length; i++) face[i] = rnd.nextInt(4);
                trace();
            } while (all());
            for (int i = 0; i < face.length; i++) turn(i);
            show();
        }

        private void turn(int i) {
            var st = Blueprint.state(s.x.get("statue").getAsString());
            var prop = st.hasProperty(BlockStateProperties.FACING) ? BlockStateProperties.FACING : BlockStateProperties.HORIZONTAL_FACING;
            level.setBlock(at(s.pads[i]), st.setValue(prop, FACE[face[i]]), Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
        }

        private boolean all() {
            for (boolean b : lit) if (!b) return false;
            return true;
        }

        private Vec3 point(int i, int j) {
            return new Vec3(o.getX() + ox + i * cell + 0.5, o.getY() - 1 + oy + 0.5, o.getZ() + oz + j * cell + 0.5);
        }

        private int find(int[][] pts, int i, int j) {
            for (int k = 0; k < pts.length; k++) if (pts[k][0] == ox + i * cell && pts[k][2] == oz + j * cell) return k;
            return -1;
        }

        private void trace() {
            lit = new boolean[goals.length];
            path.clear();
            int i = src[0], j = src[1], d = dir;
            path.add(point(i, j));
            boolean[] used = new boolean[face.length];
            for (int guard = 0; guard < 200; guard++) {
                i += V[d][0];
                j += V[d][1];
                if (j < 0 || j >= map.length || i < 0 || i >= map[j].length() || map[j].charAt(i) == '#') break;
                int g = find(goals, i, j);
                if (g >= 0) lit[g] = true;
                int k = find(s.pads, i, j);
                if (k >= 0) {
                    path.add(point(i, j));
                    if (used[k]) return;
                    used[k] = true;
                    if (face[k] == (d + 2) % 4) return;                     // la statue regarde le rayon : il s'y arrete
                    d = face[k];
                }
            }
            path.add(point(i, j).subtract(V[d][0] * cell * 0.5, 0, V[d][1] * cell * 0.5));
        }

        private void show() {
            for (int k = 0; k < goals.length; k++) paint(goals[k], new int[]{1, 1, 1}, s.s[lit[k] ? 1 : 0]);
        }

        @Override void tick(List<ServerPlayer> in, long now) {
            if (in.isEmpty()) return;
            for (int k = 0; k + 1 < path.size(); k++) line(path.get(k), path.get(k + 1), color, 0.35);
        }

        @Override boolean click(ServerPlayer p, BlockPos pos) {
            int k = padAt(s.pads, pos, new int[]{1, 1, 1});
            if (k < 0) return false;
            face[k] = (face[k] + 1) % 4;
            turn(k);
            boolean[] before = lit;
            trace();
            show();
            sound(pos, net.minecraft.sounds.SoundEvents.GRINDSTONE_USE, 0.6F, 1.3F);
            for (int g = 0; g < lit.length; g++) if (lit[g] && !before[g]) note(at(goals[g]), g);
            if (all()) win(p);
            return true;
        }

        @Override void solve(ServerPlayer p) {
            for (int i = 0; i < face.length && !over; i++) for (int n = 0; n < 4 && !over && sol[i] >= 0 && face[i] != sol[i]; n++) click(p, at(s.pads[i]));
        }
    }

    // ================================================================== blocs a pousser

    private static final class Caisses extends Epreuve {
        private String[] map;
        private int ox, oy, oz;
        private boolean slide;
        private int[][] start, cur, goals;

        Caisses(ServerLevel l, Trial t, Blueprint.Spec s, DungeonType type, long seed) {
            super(l, t, s, type, seed);
        }

        @Override void arm() {
            JsonArray m = s.x.getAsJsonArray("map");
            map = new String[m.size()];
            for (int i = 0; i < map.length; i++) map[i] = m.get(i).getAsString();
            ox = num("ox", 0);
            oy = num("oy", 1);
            oz = num("oz", 0);
            slide = num("slide", 0) == 1;
            start = points("crates");
            goals = points("goals");
            var crate = Blueprint.state(s.s[0]);
            for (int j = 0; j < map.length; j++) for (int i = 0; i < map[j].length(); i++) {
                if (map[j].charAt(i) == '#') continue;
                BlockPos q = at(new int[]{ox + i, oy, oz + j});
                if (level.getBlockState(q) == crate) level.setBlock(q, Blocks.AIR.defaultBlockState(), Block.UPDATE_CLIENTS);
            }
            cur = new int[start.length][];
            for (int i = 0; i < cur.length; i++) {
                cur[i] = start[i].clone();
                paint(cell(cur[i]), new int[]{1, 1, 1}, s.s[0]);
            }
        }

        private int[] cell(int[] c) {
            return new int[]{ox + c[0], oy, oz + c[1]};
        }

        private int crateAt(int i, int j) {
            for (int k = 0; k < cur.length; k++) if (cur[k][0] == i && cur[k][1] == j) return k;
            return -1;
        }

        private boolean open(int i, int j) {
            return j >= 0 && j < map.length && i >= 0 && i < map[j].length() && map[j].charAt(i) != '#' && crateAt(i, j) < 0
                    && level.getEntitiesOfClass(ServerPlayer.class, new AABB(at(new int[]{ox + i, oy, oz + j}))).stream().allMatch(ServerPlayer::isSpectator);
        }

        private boolean push(ServerPlayer p, int k, int dx, int dz) {
            int i = cur[k][0], j = cur[k][1], n = 0;
            BlockPos from = at(cell(cur[k]));
            while (open(i + dx, j + dz)) {
                i += dx;
                j += dz;
                n++;
                if (!slide) break;
            }
            if (n == 0) {
                sound(from, net.minecraft.sounds.SoundEvents.STONE_HIT, 0.8F, 0.6F);
                return false;
            }
            level.setBlock(from, Blocks.AIR.defaultBlockState(), Block.UPDATE_CLIENTS);
            cur[k] = new int[]{i, j};
            paint(cell(cur[k]), new int[]{1, 1, 1}, s.s[0]);
            sound(from, slide ? net.minecraft.sounds.SoundEvents.GLASS_STEP : net.minecraft.sounds.SoundEvents.GRINDSTONE_USE, 1F, slide ? 0.7F : 0.6F);
            line(Vec3.atCenterOf(from), Vec3.atCenterOf(at(cell(cur[k]))), 0xD0D0C0, 0.4);
            int done = 0;
            for (int[] g : goals) if (crateAt(g[0], g[1]) >= 0) done++;
            for (int[] g : goals) if (g[0] == i && g[1] == j) {
                note(from, done);
                say(p, "Bloc en place : " + done + " / " + goals.length, OK);
            }
            if (done == goals.length) win(p);
            return true;
        }

        @Override boolean click(ServerPlayer p, BlockPos pos) {
            if (padAt(s.pads, pos, new int[]{1, 1, 1}) >= 0) {
                arm();
                sound(pos, ModSounds.WHOOSH.get(), 0.8F, 1F);
                say(p, "Les blocs reprennent leur place.", INFO);
                return true;
            }
            int k = crateAt(pos.getX() - o.getX() - ox, pos.getZ() - o.getZ() - oz);
            if (k < 0 || pos.getY() != o.getY() - 1 + oy) return false;
            double dx = pos.getX() + 0.5 - p.getX(), dz = pos.getZ() + 0.5 - p.getZ();
            if (Math.abs(dx) > Math.abs(dz)) push(p, k, dx > 0 ? 1 : -1, 0);
            else push(p, k, 0, dz > 0 ? 1 : -1);
            return true;
        }

        @Override void solve(ServerPlayer p) {
            for (int[] m : points("sol")) {                                   // chaque coup : caisse (x, z) et direction ; le joueur se place derriere
                BlockPos c = at(new int[]{ox + m[0], oy, oz + m[1]});
                p.setPos(c.getX() + 0.5 - m[2] * 1.2, c.getY(), c.getZ() + 0.5 - m[3] * 1.2);
                click(p, c);
            }
        }
    }

    // ================================================================== dalles a fouler une seule fois

    private static final class Dalles extends Epreuve {
        private int[][] grid;
        private boolean[] seen;
        private int last, count, startPad;
        private UUID walker;

        Dalles(ServerLevel l, Trial t, Blueprint.Spec s, DungeonType type, long seed) {
            super(l, t, s, type, seed);
        }

        @Override void arm() {
            grid = points("grid");
            startPad = num("start", 0);
            reset();
        }

        private void reset() {
            seen = new boolean[s.pads.length];
            last = -1;
            count = 0;
            walker = null;
            for (int i = 0; i < seen.length; i++) paint(s.pads[i], size(), s.s[i == startPad ? 1 : 0]);
        }

        @Override void tick(List<ServerPlayer> in, long now) {
            step(in);
        }

        /** Suit le marcheur a chaque tick : une dalle traversee en courant compte. */
        void step(List<ServerPlayer> in) {
            for (ServerPlayer p : in) {
                if (over) return;
                int k = padUnder(s.pads, p, size());
                if (k < 0) {
                    if (p.getUUID().equals(walker) && p.onGround()) fail(p, "Vous avez quitté les dalles : reprenez au départ.");
                    continue;
                }
                if (walker == null) {
                    if (k != startPad) continue;
                    walker = p.getUUID();
                } else if (!walker.equals(p.getUUID()) || k == last) continue;
                if (last >= 0 && (seen[k] || Math.abs(grid[k][0] - grid[last][0]) + Math.abs(grid[k][1] - grid[last][1]) != 1)) {
                    fail(p, seen[k] ? "Dalle déjà foulée : reprenez au départ." : "Pas de saut : passez de dalle en dalle.");
                    continue;
                }
                seen[k] = true;
                last = k;
                count++;
                paint(s.pads[k], size(), s.s[1]);
                note(at(s.pads[k]), count);
                if (count == seen.length) win(p);
            }
        }

        private void fail(ServerPlayer p, String why) {
            error(p.blockPosition());
            say(p, why, BAD);
            reset();
        }

        @Override void solve(ServerPlayer p) {
            for (int k : ints(s.x.get("sol"))) {
                Vec3 c = center(s.pads[k], size());
                p.setPos(c.x, at(s.pads[k]).getY() + 1, c.z);
                p.setOnGround(true);
                step(List.of(p));
            }
        }
    }

    // ================================================================== sentier invisible

    private static final class Sentier extends Epreuve {
        private int nx, nz;
        private final List<Integer> way = new ArrayList<>();
        private long showUntil;
        private final java.util.Map<Integer, Long> broken = new java.util.HashMap<>();
        private int[] lectern;

        Sentier(ServerLevel l, Trial t, Blueprint.Spec s, DungeonType type, long seed) {
            super(l, t, s, type, seed);
        }

        @Override void arm() {
            nx = num("nx", 5);
            nz = num("nz", 6);
            lectern = ints(s.x.get("lectern"));
            way.clear();
            broken.clear();
            int x = rnd.nextInt(nx);
            for (int z = 0; z < nz; z++) {
                way.add(z * nx + x);
                if (z == nz - 1) break;
                int to = rnd.nextInt(nx);
                while (x != to) {
                    x += Integer.signum(to - x);
                    way.add(z * nx + x);
                }
            }
            for (int[] p : s.pads) paint(p, size(), s.s[0]);
        }

        @Override void tick(List<ServerPlayer> in, long now) {
            if (showUntil > 0 && now >= showUntil) {
                showUntil = 0;
                for (int k : way) paint(s.pads[k], size(), s.s[0]);
            }
            broken.entrySet().removeIf(e -> {
                if (now < e.getValue()) return false;
                paint(s.pads[e.getKey()], size(), s.s[0]);
                return true;
            });
            // celui qui tombe sort par le bas de la zone : on regarde toute la colonne
            var all = new java.util.ArrayList<>(in);
            var box = t.box();
            for (ServerPlayer p : level.players()) if (!all.contains(p) && p.isAlive() && !p.isSpectator() && !p.getAbilities().flying
                    && p.getX() >= box.get(0) && p.getX() < box.get(3) + 1 && p.getZ() >= box.get(2) && p.getZ() < box.get(5) + 1
                    && p.getY() < o.getY() - 1 + num("fall", -3) && p.getY() >= box.get(1) - 30) all.add(p);
            step(all, now);
        }

        void step(List<ServerPlayer> in, long now) {
            for (ServerPlayer p : in) {
                if (over) return;
                if (p.getY() < o.getY() - 1 + num("fall", -3)) {
                    BlockPos b = at(s.p);
                    p.teleportTo(level, b.getX() + 0.5, b.getY(), b.getZ() + 0.5, Set.of(), p.getYRot(), p.getXRot(), true);
                    p.resetFallDistance();
                    say(p, "Le vide vous rend au départ : le lutrin garde la mémoire du chemin.", BAD);
                    continue;
                }
                int k = padUnder(s.pads, p, size());
                if (k < 0 || broken.containsKey(k)) continue;
                if (way.contains(k)) {
                    if (k == way.getLast()) win(p);
                    continue;
                }
                broken.put(k, now + 60);
                paint(s.pads[k], size(), "air");
                Vec3 c = center(s.pads[k], size());
                level.sendParticles(ParticleTypes.CLOUD, c.x, c.y, c.z, 16, 0.5, 0.2, 0.5, 0.02);
                sound(at(s.pads[k]), net.minecraft.sounds.SoundEvents.STONE_BREAK, 1.2F, 0.6F);
            }
        }

        @Override boolean click(ServerPlayer p, BlockPos pos) {
            if (!pos.equals(at(lectern))) return false;
            showUntil = level.getGameTime() + Math.max(40, 90 - diff * 15);
            for (int k : way) if (!broken.containsKey(k)) paint(s.pads[k], size(), s.s[1]);
            sound(pos, ModSounds.CHIME.get(), 1F, 1F);
            return true;
        }

        @Override void solve(ServerPlayer p) {
            for (int k : List.copyOf(way)) {
                Vec3 c = center(s.pads[k], size());
                p.setPos(c.x, at(s.pads[k]).getY() + 1, c.z);
                p.setOnGround(true);
                step(List.of(p), level.getGameTime());
            }
        }
    }

    // ================================================================== paires

    private static final class Paires extends Epreuve {
        private int[] sym;
        private boolean[] found;
        private int open = -1, bad = -1;
        private long hideAt;

        Paires(ServerLevel l, Trial t, Blueprint.Spec s, DungeonType type, long seed) {
            super(l, t, s, type, seed);
        }

        @Override void arm() {
            int n = s.pads.length;
            sym = new int[n];
            found = new boolean[n];
            open = bad = -1;
            for (int i = 0; i < n; i++) sym[i] = 1 + i / 2;
            for (int i = n - 1; i > 0; i--) {
                int j = rnd.nextInt(i + 1), v = sym[i];
                sym[i] = sym[j];
                sym[j] = v;
            }
            for (int i = 0; i < n; i++) paint(s.pads[i], size(), s.s[0]);
        }

        private void hide() {
            if (bad < 0) return;
            paint(s.pads[open], size(), s.s[0]);
            paint(s.pads[bad], size(), s.s[0]);
            open = bad = -1;
        }

        @Override void tick(List<ServerPlayer> in, long now) {
            if (bad >= 0 && now >= hideAt) hide();
        }

        @Override boolean click(ServerPlayer p, BlockPos pos) {
            int k = padAt(s.pads, pos, size());
            if (k < 0) return false;
            if (bad >= 0) hide();
            if (found[k] || k == open) return true;
            paint(s.pads[k], size(), s.s[sym[k]]);
            note(pos, sym[k]);
            if (open < 0) {
                open = k;
            } else if (sym[open] == sym[k]) {
                found[k] = found[open] = true;
                open = -1;
                int left = 0;
                for (boolean b : found) if (!b) left++;
                sparkle(Vec3.atCenterOf(pos), 0x90FF90, 14, 0.5);
                say(p, left == 0 ? "Toutes les paires sont réunies !" : "Paire trouvée : encore " + left / 2, OK);
                if (left == 0) win(p);
            } else {
                bad = k;
                hideAt = level.getGameTime() + 25;
            }
            return true;
        }

        @Override void solve(ServerPlayer p) {
            for (int i = 0; i < sym.length; i++) for (int j = i + 1; j < sym.length; j++) if (sym[i] == sym[j]) {
                click(p, at(s.pads[i]));
                click(p, at(s.pads[j]));
            }
        }
    }

    // ================================================================== trois statues, une regle, un seul passage

    private static final class Menteurs extends Epreuve {
        private static final String[] NAME = {"AUBE", "MIDI", "SOIR"}, FROM = {"d'Aube", "de Midi", "de Soir"};
        private int right;
        /** Genre et cible de chaque phrase : 0 « ici », 1 « pas ici », 2 « chez X », 3 « pas chez X », 4 « X ment », 5 « X dit vrai ». */
        private final int[] kind = new int[3], about = new int[3];
        private int truths;
        private final List<UUID> mobs = new ArrayList<>();

        Menteurs(ServerLevel l, Trial t, Blueprint.Spec s, DungeonType type, long seed) {
            super(l, t, s, type, seed);
        }

        private static boolean says(int k, int me, int x, int answer, int truthMask) {
            return switch (k) {
                case 0 -> answer == me;
                case 1 -> answer != me;
                case 2 -> answer == x;
                case 3 -> answer != x;
                case 4 -> (truthMask >> x & 1) == 0;
                default -> (truthMask >> x & 1) == 1;
            };
        }

        /** Mondes possibles : gardien du passage et ensemble de ceux qui disent vrai, compatibles avec la regle. */
        private int solutions() {
            int answers = 0;
            for (int a = 0; a < 3; a++) for (int m = 0; m < 8; m++) {
                if (Integer.bitCount(m) != truths) continue;
                boolean ok = true;
                for (int i = 0; i < 3 && ok; i++) ok = says(kind[i], i, about[i], a, m) == ((m >> i & 1) == 1);
                if (ok) answers |= 1 << a;
            }
            return answers;
        }

        @Override void arm() {
            int sol;
            do {
                truths = 1 + rnd.nextInt(2);
                for (int i = 0; i < 3; i++) {
                    kind[i] = rnd.nextInt(diff > 0 ? 6 : 5);
                    about[i] = (i + 1 + rnd.nextInt(2)) % 3;
                }
                sol = solutions();
            } while (Integer.bitCount(sol) != 1 || kind[0] == kind[1] && kind[1] == kind[2]);
            right = Integer.numberOfTrailingZeros(sol);
            stop();
            for (int i = 0; i < 3; i++) {
                int[] a = s.pads[i], b = s.pads[3 + i];
                paint(b, new int[]{1, 1, 1}, s.s[0]);
                text(new double[]{a[0] + 0.5, a[1] + 1.35, a[2] + 0.5}, NAME[i] + " : « " + phrase(i) + " »", 0xFFE6B0, 0.85F);
                text(new double[]{b[0] + 0.5, b[1] + 1.2, b[2] + 0.5}, "Sceau " + FROM[i], 0xA0D8FF, 0.9F);
            }
            int[] m = s.pads[1];
            text(new double[]{m[0] + 0.5, m[1] + 2.7, m[2] + 0.5}, truths == 1 ? "Une seule statue dit la vérité" : "Une seule statue ment", 0xFFD060, 1.1F);
        }

        private String phrase(int i) {
            String x = FROM[about[i]], n = NAME[about[i]].charAt(0) + NAME[about[i]].substring(1).toLowerCase(java.util.Locale.ROOT);
            return switch (kind[i]) {
                case 0 -> "Mon sceau ouvre le passage.";
                case 1 -> "Mon sceau n'ouvre rien.";
                case 2 -> "C'est le sceau " + x + " qui ouvre.";
                case 3 -> "Le sceau " + x + " n'ouvre rien.";
                case 4 -> n + " ment.";
                default -> n + " dit vrai.";
            };
        }

        @Override boolean click(ServerPlayer p, BlockPos pos) {
            int k = padAt(s.pads, pos, new int[]{1, 1, 1});
            if (k < 0) return false;
            if (k < 3) {
                note(pos, k);
                say(p, NAME[k] + " : « " + phrase(k) + " »", WARN);
            } else if (k - 3 == right) {
                paint(s.pads[k], new int[]{1, 1, 1}, s.s[1]);
                win(p);
            } else {
                error(pos);
                sayAll("Mauvais sceau ! Les statues changent de paroles.", BAD);
                prune(mobs);
                for (int[] sp : points("spawn")) if (mobs.size() < 6) spawn(mob(rnd.nextInt(8)), sp, t.level(), mobs);
                arm();
            }
            return true;
        }

        @Override void solve(ServerPlayer p) {
            click(p, at(s.pads[3 + right]));
        }
    }

    // ================================================================== devinettes

    private static final class Sphinx extends Epreuve {
        private int question, good;
        private int[] order = {};
        private final List<UUID> mobs = new ArrayList<>();
        private final List<Integer> asked = new ArrayList<>();

        Sphinx(ServerLevel l, Trial t, Blueprint.Spec s, DungeonType type, long seed) {
            super(l, t, s, type, seed);
        }

        @Override void arm() {
            good = 0;
            asked.clear();
            ask();
        }

        private void ask() {
            if (asked.size() >= Devinettes.ALL.length) asked.clear();
            do question = rnd.nextInt(Devinettes.ALL.length); while (asked.contains(question));
            asked.add(question);
            order = new int[]{1, 2, 3, 4};
            for (int i = 3; i > 0; i--) {
                int j = rnd.nextInt(i + 1), v = order[i];
                order[i] = order[j];
                order[j] = v;
            }
            stop();
            int[] c = ints(s.x.get("speak"));
            text(new double[]{c[0] + 0.5, c[1] + 1.6, c[2] + 0.5}, (good + 1) + " / " + num("count", 3) + "  " + Devinettes.ALL[question][0], 0xFFE6B0, 0.95F);
            for (int i = 0; i < 4; i++) {
                int[] a = s.pads[i];
                text(new double[]{a[0] + size()[0] / 2.0, a[1] + size()[1] + 0.35, a[2] + size()[2] / 2.0}, Devinettes.ALL[question][order[i]], 0xFFFFFF, 0.9F);
            }
        }

        @Override boolean click(ServerPlayer p, BlockPos pos) {
            if (pos.equals(at(ints(s.x.get("speak"))))) {
                p.sendSystemMessage(net.minecraft.network.chat.Component.literal("Sphinx : « " + Devinettes.ALL[question][0] + " »").withColor(WARN));
                return true;
            }
            int k = padAt(s.pads, pos, size());
            if (k < 0) return false;
            if (order[k] == 1) {
                good++;
                sound(pos, ModSounds.CHIME.get(), 1.2F, 0.9F + good * 0.1F);
                sparkle(Vec3.atCenterOf(pos), 0x90FF90, 20, 0.6);
                if (good >= num("count", 3)) win(p);
                else {
                    sayAll("Juste ! Encore " + (num("count", 3) - good) + ".", OK);
                    ask();
                }
            } else {
                error(pos);
                sayAll("« " + Devinettes.ALL[question][order[k]] + " » : faux. Le sphinx envoie ses gardes !", BAD);
                prune(mobs);
                for (int[] sp : points("spawn")) if (mobs.size() < 6) spawn(mob(rnd.nextInt(8)), sp, t.level(), mobs);
                ask();
            }
            return true;
        }

        @Override void solve(ServerPlayer p) {
            for (int n = 0; n < 5 && !over; n++) for (int i = 0; i < 4; i++) if (order[i] == 1) { click(p, at(s.pads[i])); break; }
        }
    }

    // ================================================================== foyers chronometres

    private static final class Flammes extends Epreuve {
        private boolean[] on;
        private long until;

        Flammes(ServerLevel l, Trial t, Blueprint.Spec s, DungeonType type, long seed) {
            super(l, t, s, type, seed);
        }

        @Override void arm() {
            on = new boolean[s.pads.length];
            until = 0;
            for (int[] p : s.pads) paint(p, size(), s.s[0]);
        }

        private int lit() {
            int n = 0;
            for (boolean b : on) if (b) n++;
            return n;
        }

        private int ticks() {
            return Math.max(100, num("time", 14) * 20 - diff * 20);
        }

        @Override void tick(List<ServerPlayer> in, long now) {
            if (until > 0 && now >= until) {
                error(at(s.pads[0]));
                sayAll("Les foyers se sont éteints : allumez-les tous d'un seul élan.", BAD);
                arm();
            }
        }

        @Override String bar() {
            return until == 0 ? null : "Foyers allumés : " + lit() + " / " + on.length;
        }

        @Override float progress() {
            return Math.clamp((until - level.getGameTime()) / (float) ticks(), 0F, 1F);
        }

        @Override boolean click(ServerPlayer p, BlockPos pos) {
            int k = padAt(s.pads, pos, size());
            if (k < 0) return false;
            if (on[k]) return true;
            on[k] = true;
            if (until == 0) until = level.getGameTime() + ticks();
            paint(s.pads[k], size(), s.s[1]);
            sound(pos, net.minecraft.sounds.SoundEvents.FIRECHARGE_USE, 0.9F, 1.2F);
            level.sendParticles(ParticleTypes.FLAME, pos.getX() + 0.5, pos.getY() + 0.8, pos.getZ() + 0.5, 20, 0.3, 0.4, 0.3, 0.04);
            if (lit() == on.length) win(p);
            return true;
        }

        @Override void solve(ServerPlayer p) {
            for (int[] b : s.pads) click(p, at(b));
        }
    }

    // ================================================================== dedale de portails

    private static final class Portails extends Epreuve {
        private int[] per, right;
        private int[][] rooms;
        private int[] goal;

        Portails(ServerLevel l, Trial t, Blueprint.Spec s, DungeonType type, long seed) {
            super(l, t, s, type, seed);
        }

        @Override void arm() {
            per = ints(s.x.get("per"));
            rooms = points("at");
            goal = ints(s.x.get("goal"));
            right = new int[per.length];
            for (int i = 0; i < per.length; i++) right[i] = rnd.nextInt(per[i]);
        }

        @Override void tick(List<ServerPlayer> in, long now) {
            for (ServerPlayer p : in) step(p);
            if (now % 10 == 0 && !in.isEmpty()) for (int[] a : s.pads) {
                Vec3 c = center(a, size());
                level.sendParticles(ParticleTypes.PORTAL, c.x, c.y + 0.6, c.z, 5, 0.3, 0.7, 0.3, 0.2);
            }
        }

        private void step(ServerPlayer p) {
            if (over) return;
            int k = padAt(s.pads, p.blockPosition(), size());
            if (k < 0) return;
            int room = 0;
            while (k >= per[room]) k -= per[room++];
            boolean ok = k == right[room];
            if (ok && room == per.length - 1) {
                send(p, goal);
                win(p);
                return;
            }
            send(p, rooms[ok ? room + 1 : 0]);
            say(p, ok ? "Le chemin est juste : chambre " + (room + 2) + " / " + per.length : "Mauvaise arche : retour à la première chambre.", ok ? OK : BAD);
        }

        private void send(ServerPlayer p, int[] a) {
            BlockPos b = at(a);
            sound(p.blockPosition(), ModSounds.TELEPORT.get(), 0.8F, 1.2F);
            p.teleportTo(level, b.getX() + 0.5, b.getY(), b.getZ() + 0.5, Set.of(), a.length > 3 ? a[3] : p.getYRot(), 0F, true);
            sound(b, ModSounds.TELEPORT.get(), 0.8F, 1.0F);
        }

        @Override void solve(ServerPlayer p) {
            for (int room = 0, base = 0; room < per.length && !over; base += per[room++]) {
                BlockPos b = at(s.pads[base + right[room]]);
                p.setPos(b.getX() + 0.5, b.getY(), b.getZ() + 0.5);
                step(p);
            }
        }
    }

    // ================================================================== melodie, ordre, cibles

    /** Dalles allumees une par une : etat eteint et etat allume de chaque dalle, a la suite. */
    private abstract static class Touches extends Epreuve {
        Touches(ServerLevel l, Trial t, Blueprint.Spec s, DungeonType type, long seed) {
            super(l, t, s, type, seed);
        }

        void light(int k, boolean on) {
            paint(s.pads[k], new int[]{1, 1, 1}, s.s[k * 2 + (on ? 1 : 0)]);
            BlockPos up = at(s.pads[k]).above();
            if (on && level.isEmptyBlock(up)) level.setBlock(up, Blocks.LIGHT.defaultBlockState(), Block.UPDATE_CLIENTS);
            else if (!on && level.getBlockState(up).is(Blocks.LIGHT)) level.setBlock(up, Blocks.AIR.defaultBlockState(), Block.UPDATE_CLIENTS);
        }

        void allOff() {
            for (int i = 0; i < s.pads.length; i++) light(i, false);
        }
    }

    private static final class Melodie extends Touches {
        private final List<Integer> seq = new ArrayList<>();
        private int progress, shown = -1;
        private boolean input;
        private long nextAt;

        Melodie(ServerLevel l, Trial t, Blueprint.Spec s, DungeonType type, long seed) {
            super(l, t, s, type, seed);
        }

        @Override void arm() {
            seq.clear();
            input = false;
            shown = -1;
            allOff();
        }

        private void play(ServerPlayer p) {
            allOff();
            seq.clear();
            for (int i = 0; i < 4 + diff; i++) seq.add(rnd.nextInt(s.pads.length));
            input = false;
            shown = 0;
            nextAt = level.getGameTime() + 20;
            say(p, "Écoutez la mélodie…", WARN);
        }

        @Override void tick(List<ServerPlayer> in, long now) {
            if (shown < 0 || now < nextAt) return;
            int step = shown / 2;
            if (step >= seq.size()) {
                shown = -1;
                input = true;
                progress = 0;
                sayAll("À vous ! Rejouez les " + seq.size() + " notes.", INFO);
                return;
            }
            boolean on = shown % 2 == 0;
            light(seq.get(step), on);
            if (on) {
                note(at(s.pads[seq.get(step)]), seq.get(step));
                sparkle(center(s.pads[seq.get(step)], size()).add(0, 0.9, 0), 0xFFF0B0, 8, 0.25);
            }
            shown++;
            nextAt = now + (on ? 10 : 5);
        }

        @Override boolean click(ServerPlayer p, BlockPos pos) {
            if (pos.equals(at(s.p))) {
                play(p);
                return true;
            }
            int k = padAt(s.pads, pos, new int[]{1, 1, 1});
            if (k < 0) return false;
            if (!input) {
                say(p, shown >= 0 ? "Écoutez jusqu'au bout…" : "Touchez d'abord le lutrin pour entendre la mélodie.", WARN);
                return true;
            }
            if (seq.get(progress) == k) {
                note(pos, k);
                light(k, true);
                com.mmorpg.server.Scheduler.later(level, 7, () -> { if (!over) light(k, false); });
                if (++progress >= seq.size()) win(p);
            } else {
                input = false;
                error(pos);
                say(p, "Fausse note ! Le lutrin joue une nouvelle mélodie.", BAD);
            }
            return true;
        }

        @Override void solve(ServerPlayer p) {
            play(p);
            for (int i = 0; i < 40 && !input; i++) { nextAt = 0; tick(List.of(), 1); }
            for (int k : List.copyOf(seq)) click(p, at(s.pads[k]));
        }
    }

    private static final class Ordre extends Touches {
        private int[] order;
        private int progress;

        Ordre(ServerLevel l, Trial t, Blueprint.Spec s, DungeonType type, long seed) {
            super(l, t, s, type, seed);
        }

        @Override void arm() {
            int[][] clues = points("clues");
            order = new int[s.pads.length];
            for (int i = 0; i < order.length; i++) order[i] = i;
            for (int i = order.length - 1; i > 0; i--) {
                int j = rnd.nextInt(i + 1), v = order[i];
                order[i] = order[j];
                order[j] = v;
            }
            progress = 0;
            allOff();
            for (int i = 0; i < clues.length; i++) paint(clues[i], new int[]{1, 1, 1}, s.s[order[i] * 2]);
        }

        @Override boolean click(ServerPlayer p, BlockPos pos) {
            int k = padAt(s.pads, pos, new int[]{1, 1, 1});
            if (k < 0) return false;
            if (order[progress] == k) {
                light(k, true);
                note(pos, progress);
                if (++progress >= order.length) win(p);
            } else {
                boolean lit = false;
                for (int i = 0; i < progress; i++) lit |= order[i] == k;
                if (lit) return true;
                progress = 0;
                allOff();
                error(pos);
                say(p, "Mauvais ordre : relisez la fresque.", BAD);
            }
            return true;
        }

        @Override void solve(ServerPlayer p) {
            for (int k : order.clone()) click(p, at(s.pads[k]));
        }
    }

    private static final class Cibles extends Touches {
        private boolean[] hit;

        Cibles(ServerLevel l, Trial t, Blueprint.Spec s, DungeonType type, long seed) {
            super(l, t, s, type, seed);
        }

        @Override void arm() {
            hit = new boolean[s.pads.length];
            allOff();
        }

        @Override boolean click(ServerPlayer p, BlockPos pos) {
            int k = padAt(s.pads, pos, new int[]{1, 1, 1});
            if (k < 0) return false;
            if (hit[k]) return true;
            hit[k] = true;
            light(k, true);
            int n = 0;
            for (boolean b : hit) if (b) n++;
            note(pos, n);
            level.sendParticles(ParticleTypes.CRIT, pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5, 12, 0.4, 0.4, 0.4, 0.2);
            say(p, "Cible touchée : " + n + " / " + hit.length, WARN);
            if (n == hit.length) win(p);
            return true;
        }

        @Override void solve(ServerPlayer p) {
            for (int[] a : s.pads) click(p, at(a));
        }
    }
}
