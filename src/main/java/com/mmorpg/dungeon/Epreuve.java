package com.mmorpg.dungeon;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.mmorpg.dungeon.TrialData.Trial;
import com.mmorpg.registry.ModSounds;
import com.mmorpg.server.MobSpawner;
import com.mmorpg.world.DungeonBuilder.DungeonType;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

/**
 * Epreuve en cours d'un donjon. {@link #arm} tire une nouvelle enigme et remet les blocs en place, {@link #tick} est appele toutes
 * les cinq ticks avec les joueurs presents, {@link #click} quand un bloc est touche (main, arme, fleche ou sort).
 */
abstract class Epreuve {
    static final int OK = 0xA0E0A0, WARN = 0xFFC060, BAD = 0xFF6050, INFO = 0x80E0FF;

    final ServerLevel level;
    final Trial t;
    final Blueprint.Spec s;
    final DungeonType type;
    /** Origine de l'exemplaire (y = 1 du plan). */
    final BlockPos o;
    final RandomSource rnd;
    final int diff;
    boolean over;

    Epreuve(ServerLevel level, Trial t, Blueprint.Spec s, DungeonType type, long seed) {
        this.level = level;
        this.t = t;
        this.s = s;
        this.type = type;
        this.o = new BlockPos(t.pos().get(0) - s.p[0], t.pos().get(1) + 1 - s.p[1], t.pos().get(2) - s.p[2]);
        this.rnd = RandomSource.create(seed ^ t.id().hashCode() * 7919L);
        this.diff = Math.min(3, t.diff());
    }

    abstract void arm();

    void tick(List<ServerPlayer> in, long now) {
    }

    /** @return vrai si le bloc touche appartient a l'epreuve */
    boolean click(ServerPlayer p, BlockPos pos) {
        return false;
    }

    /** Progression affichee dans la barre du haut (null : pas de barre) et part accomplie. */
    String bar() {
        return null;
    }

    float progress() {
        return 0;
    }

    /** Range l'epreuve (textes, monstres) ; l'etat des blocs est refait par {@link #arm} ou par la remise a neuf. */
    void stop() {
        Textes.clear(level, bounds().inflate(24), t.id());
    }

    /** Test automatique : joue la solution avec de vrais gestes. */
    abstract void solve(ServerPlayer p);

    void win(ServerPlayer p) {
        if (over) return;
        over = true;
        stop();
        TrialManager.complete(level, t, p);
    }

    // ------------------------------------------------------------------ outils

    AABB bounds() {
        return new AABB(t.box().get(0), t.box().get(1), t.box().get(2), t.box().get(3) + 1, t.box().get(4) + 1, t.box().get(5) + 1);
    }

    BlockPos at(int[] p) {
        return Blueprint.at(o, p);
    }

    static int[] ints(JsonElement e) {
        JsonArray a = e.getAsJsonArray();
        int[] r = new int[a.size()];
        for (int i = 0; i < r.length; i++) r[i] = a.get(i).getAsInt();
        return r;
    }

    int[][] points(String key) {
        if (!s.x.has(key) || s.x.get(key).isJsonNull()) return new int[0][];
        JsonArray a = s.x.getAsJsonArray(key);
        int[][] r = new int[a.size()][];
        for (int i = 0; i < r.length; i++) r[i] = ints(a.get(i));
        return r;
    }

    int num(String key, int def) {
        return s.x.has(key) && !s.x.get(key).isJsonNull() ? s.x.get(key).getAsInt() : def;
    }

    int[] size() {
        return s.sz == null ? new int[]{1, 1, 1} : s.sz;
    }

    /** Dalle touchee (les dalles peuvent faire plusieurs blocs), ou -1. */
    int padAt(int[][] pads, BlockPos pos, int[] sz) {
        int x = pos.getX() - o.getX(), y = pos.getY() - o.getY() + 1, z = pos.getZ() - o.getZ();
        for (int i = 0; i < pads.length; i++) {
            int[] p = pads[i];
            if (x >= p[0] && x < p[0] + sz[0] && y >= p[1] && y < p[1] + sz[1] && z >= p[2] && z < p[2] + sz[2]) return i;
        }
        return -1;
    }

    /** Dalle sous les pieds du joueur, ou -1 (en l'air compris). */
    int padUnder(int[][] pads, ServerPlayer p, int[] sz) {
        return p.onGround() ? padAt(pads, BlockPos.containing(p.getX(), p.getY() - 0.2, p.getZ()), sz) : -1;
    }

    void paint(int[] p, int[] sz, String state) {
        var st = Blueprint.state(state);
        BlockPos b = at(p);
        for (int x = 0; x < sz[0]; x++) for (int y = 0; y < sz[1]; y++) for (int z = 0; z < sz[2]; z++) {
            BlockPos q = b.offset(x, y, z);
            if (level.getBlockState(q) != st) level.setBlock(q, st, Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
        }
    }

    Vec3 center(int[] p, int[] sz) {
        BlockPos b = at(p);
        return new Vec3(b.getX() + sz[0] / 2.0, b.getY() + sz[1] / 2.0, b.getZ() + sz[2] / 2.0);
    }

    void text(double[] at, String txt, int color, float scale) {
        Textes.put(level, t.id(), o.getX() + at[0], o.getY() - 1 + at[1], o.getZ() + at[2], txt, color, scale);
    }

    void note(BlockPos p, int k) {
        level.playSound(null, p, ModSounds.NOTES[Math.floorMod(k, ModSounds.NOTES.length)].get(), SoundSource.BLOCKS, 1.1F, k >= ModSounds.NOTES.length ? 1.5F : 1.0F);
    }

    void sound(BlockPos p, SoundEvent e, float vol, float pitch) {
        level.playSound(null, p, e, SoundSource.BLOCKS, vol, pitch);
    }

    void error(BlockPos p) {
        sound(p, ModSounds.ERROR.get(), 1.4F, 0.5F);
        level.sendParticles(ParticleTypes.SMOKE, p.getX() + 0.5, p.getY() + 1.1, p.getZ() + 0.5, 14, 0.3, 0.2, 0.3, 0.02);
    }

    void sparkle(Vec3 c, int color, int n, double spread) {
        level.sendParticles(new DustParticleOptions(color, 1.3F), c.x, c.y, c.z, n, spread, spread, spread, 0);
    }

    void line(Vec3 a, Vec3 b, int color, double step) {
        double len = a.distanceTo(b);
        var dust = new DustParticleOptions(color, 0.9F);
        for (double d = 0; d <= len; d += step) {
            Vec3 q = a.lerp(b, len == 0 ? 0 : d / len);
            level.sendParticles(dust, q.x, q.y, q.z, 1, 0, 0, 0, 0);
        }
    }

    static void say(ServerPlayer p, String msg, int color) {
        if (p != null) p.sendOverlayMessage(Component.literal(msg).withColor(color));
    }

    void sayAll(String msg, int color) {
        for (ServerPlayer p : TrialManager.inside(level, t)) say(p, msg, color);
    }

    /** Fait surgir des monstres du donjon a un point d'apparition du plan. */
    Entity spawn(String key, int[] at, int lvl, List<UUID> into) {
        BlockPos p = at(at);
        for (int tries = 0; tries < 6; tries++) {                       // autour du point, jamais dans un mur
            BlockPos q = p.offset(rnd.nextInt(3) - 1, 0, rnd.nextInt(3) - 1);
            if (level.getBlockState(q).getCollisionShape(level, q).isEmpty() && !level.getBlockState(q.below()).getCollisionShape(level, q.below()).isEmpty()) { p = q; break; }
        }
        Entity e = MobSpawner.spawnForCommand(level, key, p, lvl);
        if (e == null) return null;
        into.add(e.getUUID());
        level.sendParticles(ParticleTypes.PORTAL, e.getX(), e.getY() + 1, e.getZ(), 18, 0.3, 0.7, 0.3, 0.4);
        return e;
    }

    String mob(int i) {
        return type.mobs.get(Math.floorMod(i, type.mobs.size()));
    }

    void prune(List<UUID> mobs) {
        mobs.removeIf(id -> {
            Entity e = level.getEntity(id);
            return e == null || !e.isAlive();
        });
    }

    void discard(List<UUID> mobs) {
        for (UUID id : new ArrayList<>(mobs)) {
            Entity e = level.getEntity(id);
            if (e != null) e.discard();
        }
        mobs.clear();
    }
}
