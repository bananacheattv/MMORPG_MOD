package com.mmorpg.dungeon;

import com.google.gson.Gson;
import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.mmorpg.MMORPG;
import com.mmorpg.world.DungeonBuilder.DungeonType;
import net.minecraft.commands.arguments.blocks.BlockStateParser;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

import java.io.DataInputStream;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.zip.GZIPInputStream;

/**
 * Plan d'un donjon, dessine avec Moxel (tools/aeloria_worlds/moxel/donjons) et embarque dans le mod : data/mmorpg/donjons/&lt;id&gt;.dj.
 * Repere du plan : y = 0 est le sol du niveau principal, on entre vers z = 0 et on avance vers +Z ; x est centre sur 0.
 */
public final class Blueprint {
    /** Une epreuve du plan (coordonnees du plan). Champs courts : ce sont les cles du fichier. */
    public static final class Spec {
        /** Genre, titre, consigne. */
        public String k = "", t = "", h = "";
        /** Difficulte propre, 1 si facultative (embuscade). */
        public int d, o;
        /** Emprise, herse, bloc de la herse, centre. */
        public int[] b, g, p;
        public String gb = "";
        public int[][] pads;
        public int[] sz;
        /** Etats de blocs. */
        public String[] s;
        /** Reglages propres au genre. */
        public JsonObject x = new JsonObject();
    }

    /** Salle : nom, genre (entree, nef, salle, couloir, boss, tresor), emprise. */
    public static final class Room {
        public String n = "", k = "";
        public int[] b;
    }

    public static final class Boss {
        public int[] g;
        public String gb = "", off = "", on = "";
    }

    public static final class Meta {
        public List<Room> rooms = List.of();
        public List<Spec> trials = List.of();
        public JsonArray chests = new JsonArray();
        public int[][] seals = {};
        public int[][] runes = {};
        /** Vides : x1, z1, x2, z2, sol, fond. */
        public int[][] pits = {};
        public int[] spawn, altar, arena;
        public Boss boss;
    }

    private static final class Head {
        int[] min, size;
        String[] palette;
        Meta meta;
    }

    private static final Map<String, Blueprint> CACHE = new ConcurrentHashMap<>();
    private static final Map<String, BlockState> STATES = new ConcurrentHashMap<>();

    public final int x0, y0, z0, w, h, d;
    public final BlockState[] palette;
    public final Meta meta;
    /** Empreinte du plan : un exemplaire construit avec un autre plan est reconstruit. */
    public final int stamp;
    private final byte[] rle;

    private Blueprint(Head head, byte[] rle, int stamp) {
        this.x0 = head.min[0];
        this.y0 = head.min[1];
        this.z0 = head.min[2];
        this.w = head.size[0];
        this.h = head.size[1];
        this.d = head.size[2];
        this.palette = new BlockState[head.palette.length];
        for (int i = 2; i < palette.length; i++) palette[i] = state(head.palette[i]);
        palette[1] = Blocks.AIR.defaultBlockState();
        this.meta = head.meta;
        this.rle = rle;
        this.stamp = stamp;
    }

    public static Blueprint of(DungeonType t) {
        return CACHE.computeIfAbsent(t.id, Blueprint::load);
    }

    private static Blueprint load(String id) {
        try (InputStream in = Blueprint.class.getResourceAsStream("/data/mmorpg/donjons/" + id + ".dj")) {
            if (in == null) throw new IllegalStateException("Plan de donjon absent : " + id);
            byte[] raw = in.readAllBytes();
            try (DataInputStream data = new DataInputStream(new GZIPInputStream(new java.io.ByteArrayInputStream(raw)))) {
                byte[] head = data.readNBytes(data.readInt());
                return new Blueprint(new Gson().fromJson(new String(head, StandardCharsets.UTF_8), Head.class), data.readAllBytes(), java.util.Arrays.hashCode(raw));
            }
        } catch (java.io.IOException e) {
            throw new IllegalStateException("Plan de donjon illisible : " + id, e);
        }
    }

    /** Etat de bloc ecrit « nom[prop=valeur] » (espace de noms minecraft par defaut). */
    public static BlockState state(String s) {
        return STATES.computeIfAbsent(s, k -> {
            try {
                return BlockStateParser.parseForBlock(BuiltInRegistries.BLOCK, k, false).blockState();
            } catch (Exception e) {
                MMORPG.LOGGER.error("[MMORPG] Etat de bloc inconnu dans un plan de donjon : {}", k);
                return Blocks.STONE.defaultBlockState();
            }
        });
    }

    /** Indices de palette de toutes les cases, ranges par x puis z puis y ; 0 = hors du donjon (rien a poser), 1 = air. */
    short[] cells() {
        short[] out = new short[w * h * d];
        int i = 0, n = 0;
        while (n < out.length) {
            int v = 0, s = 0, b;
            do { b = rle[i++]; v |= (b & 127) << s; s += 7; } while (b < 0);
            int c = 0;
            s = 0;
            do { b = rle[i++]; c |= (b & 127) << s; s += 7; } while (b < 0);
            if (v != 0) java.util.Arrays.fill(out, n, n + c, (short) v);
            n += c;
        }
        return out;
    }

    private java.lang.ref.SoftReference<short[]> kept = new java.lang.ref.SoftReference<>(null);

    /** Etat prevu par le plan a cet endroit (air hors du donjon). */
    synchronized BlockState stateAt(int[] p) {
        short[] c = kept.get();
        if (c == null) kept = new java.lang.ref.SoftReference<>(c = cells());
        int v = c[index(p[0], p[1], p[2])];
        return palette[v == 0 ? 1 : v];
    }

    int index(int x, int y, int z) {
        return ((x - x0) * d + (z - z0)) * h + (y - y0);
    }

    /** Position du monde d'un point du plan, pour un exemplaire dont l'origine (pieds, y = 1 du plan) est {@code slot}. */
    public static BlockPos at(BlockPos slot, int[] p) {
        return slot.offset(p[0], p[1] - 1, p[2]);
    }

    public static BlockPos at(BlockPos slot, JsonArray a) {
        return slot.offset(a.get(0).getAsInt(), a.get(1).getAsInt() - 1, a.get(2).getAsInt());
    }

    /** Numero de la salle (carte) contenant un point du plan, ou -1. */
    public int roomAt(double x, double y, double z) {
        int best = -1;
        double area = Double.MAX_VALUE;
        for (int i = 0; i < meta.rooms.size(); i++) {
            int[] b = meta.rooms.get(i).b;
            if (x < b[0] - 1 || x >= b[3] + 2 || z < b[2] - 1 || z >= b[5] + 2 || y < b[1] - 12 || y > b[4] + 2) continue;
            // etages superposes : la salle dont le sol est le plus proche sous le joueur
            double a = (b[3] - b[0]) * (double) (b[5] - b[2]) + (y < b[1] - 1 ? 1e6 : 0);
            if (a < area) { area = a; best = i; }
        }
        return best;
    }
}
