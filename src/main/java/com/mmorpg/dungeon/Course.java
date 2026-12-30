package com.mmorpg.dungeon;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.mmorpg.dungeon.TrialData.Trial;
import com.mmorpg.registry.ModSounds;
import com.mmorpg.world.DungeonBuilder.DungeonType;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

/**
 * Parcours : paliers a franchir dans l'ordre (une chute ramene au dernier), plateformes qui alternent, dalles qui cedent, jets
 * reguliers et liquide qui monte. Une fois gagne, le parcours se fige et porte lui-meme les retardataires jusqu'a l'arrivee.
 */
final class Course extends Epreuve {
    private static final int BLINK = 45;
    /** Plus loin en cinq ticks : teleportation, pas un saut. */
    private static final double MAX_STEP = 11;

    private record Jet(Vec3 from, Vec3 dir, double len, int every, int on, int phase, String kind) {
    }

    private record Crumb(List<int[]> cells, long[] at) {
    }

    private int[][] points;
    private int[] end;
    private int fall, yaw;
    private final List<List<int[]>> blinkA = new ArrayList<>(), blinkB = new ArrayList<>();
    private final List<Crumb> crumbs = new ArrayList<>();
    private final List<Jet> jets = new ArrayList<>();
    private int phase = -1;
    // liquide
    private JsonObject rise;
    private int riseY;
    private long riseNext;
    private final Map<UUID, Integer> reached = new HashMap<>();
    private final Map<UUID, Vec3> last = new HashMap<>();

    Course(ServerLevel l, Trial t, Blueprint.Spec s, DungeonType type, long seed) {
        super(l, t, s, type, seed);
    }

    private static List<int[]> cells(JsonElement e) {
        List<int[]> out = new ArrayList<>();
        for (JsonElement c : e.getAsJsonArray()) out.add(ints(c));
        return out;
    }

    @Override void arm() {
        points = points("points");
        end = ints(s.x.get("end"));
        fall = num("fall", -4);
        yaw = num("yaw", 0);
        reached.clear();
        last.clear();
        blinkA.clear();
        blinkB.clear();
        crumbs.clear();
        jets.clear();
        phase = -1;
        if (s.x.has("blink")) for (JsonElement e : s.x.getAsJsonArray("blink")) {
            blinkA.add(cells(e.getAsJsonObject().get("a")));
            blinkB.add(cells(e.getAsJsonObject().get("b")));
        }
        if (s.x.has("crumble")) for (JsonElement e : s.x.getAsJsonArray("crumble")) crumbs.add(new Crumb(cells(e), new long[]{0, 0}));
        if (s.x.has("jets")) for (JsonElement e : s.x.getAsJsonArray("jets")) {
            JsonObject j = e.getAsJsonObject();
            int[] f = ints(j.get("from")), d = ints(j.get("dir"));
            jets.add(new Jet(Vec3.atCenterOf(at(f)), new Vec3(d[0], d[1], d[2]), j.get("len").getAsDouble(), j.has("every") ? j.get("every").getAsInt() : 60,
                    j.has("on") ? j.get("on").getAsInt() : 25, j.has("phase") ? j.get("phase").getAsInt() : 0, j.has("kind") ? j.get("kind").getAsString() : "flamme"));
        }
        rise = s.x.has("rise") && s.x.get("rise").isJsonObject() ? s.x.getAsJsonObject("rise") : null;
        settle();
    }

    /** Tout est en place et solide, le liquide au plus bas. */
    private void settle() {
        for (var g : blinkA) for (int[] c : g) solid(c, true);
        for (var g : blinkB) for (int[] c : g) solid(c, true);
        for (Crumb c : crumbs) {
            for (int[] p : c.cells) solid(p, true);
            c.at[0] = c.at[1] = 0;
        }
        if (rise != null) drain();
    }

    private void solid(int[] c, boolean on) {
        BlockPos p = at(c);
        var st = on ? Blueprint.of(type).stateAt(c) : Blocks.AIR.defaultBlockState();
        if (level.getBlockState(p) != st) level.setBlock(p, st, StyledDungeon.FLAGS);
    }

    // ------------------------------------------------------------------ liquide qui monte

    private void drain() {
        int y0 = rise.get("y0").getAsInt(), y1 = rise.get("y1").getAsInt();
        for (int y = y1; y > y0; y--) fluid(y, false);
        riseY = y0;
        riseNext = 0;
    }

    private void fluid(int y, boolean on) {
        int[] b = ints(rise.get("box"));
        var st = Blueprint.state(rise.get("fluid").getAsString());
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        for (int x = b[0]; x <= b[2]; x++) for (int z = b[1]; z <= b[3]; z++) {
            p.set(o.getX() + x, o.getY() - 1 + y, o.getZ() + z);
            var now = level.getBlockState(p);
            if (on ? now.isAir() : now == st) level.setBlock(p, on ? st : Blocks.AIR.defaultBlockState(), StyledDungeon.FLAGS);
        }
    }

    // ------------------------------------------------------------------ joueurs

    private static boolean in(int[] b, double x, double y, double z) {
        return x >= b[0] && x < b[3] + 1 && y >= b[1] - 0.5 && y < b[4] + 1 && z >= b[2] && z < b[5] + 1;
    }

    private void back(ServerPlayer p, String why, int color) {
        int k = reached.getOrDefault(p.getUUID(), 0);
        Vec3 to;
        int[] next = k < points.length ? points[k] : end;
        if (k == 0) to = Vec3.atBottomCenterOf(at(s.p));
        else {
            int[] b = points[k - 1];
            to = new Vec3(o.getX() + (b[0] + b[3] + 1) / 2.0, o.getY() - 1 + b[1], o.getZ() + (b[2] + b[5] + 1) / 2.0);
        }
        double dx = o.getX() + (next[0] + next[3] + 1) / 2.0 - to.x, dz = o.getZ() + (next[2] + next[5] + 1) / 2.0 - to.z;
        float face = k == 0 ? yaw : (float) Math.toDegrees(Math.atan2(-dx, dz));
        p.setDeltaMovement(Vec3.ZERO);
        p.teleportTo(level, to.x, to.y, to.z, Set.of(), face, 12F, true);
        p.resetFallDistance();
        p.clearFire();
        last.put(p.getUUID(), to);
        say(p, why, color);
        sound(BlockPos.containing(to), ModSounds.TELEPORT.get(), 0.8F, 1.0F);
        if (rise != null && to.y - (o.getY() - 1) <= riseY + 2) drain();                  // le palier ne doit jamais etre noye
    }

    /** Parcours gagne : celui qui tombe est porte jusqu'a l'arrivee. */
    static void carry(ServerLevel level, Trial t, Blueprint.Spec s, BlockPos o) {
        int fall = s.x.has("fall") ? s.x.get("fall").getAsInt() : -4;
        int[] end = ints(s.x.get("end"));
        for (ServerPlayer p : level.players()) {
            if (p.isSpectator() || !p.isAlive() || p.getAbilities().flying || !t.inBox(p.getX(), t.box().get(1) + 1, p.getZ())) continue;
            if (p.getY() >= o.getY() - 1 + fall || p.getY() < t.box().get(1) - 6) continue;
            p.teleportTo(level, o.getX() + (end[0] + end[3] + 1) / 2.0, o.getY() - 1 + end[1], o.getZ() + (end[2] + end[5] + 1) / 2.0, Set.of(), p.getYRot(), p.getXRot(), true);
            p.resetFallDistance();
            say(p, "Le parcours est vaincu : il vous porte jusqu'à l'arrivée.", OK);
        }
    }

    @Override void tick(List<ServerPlayer> ignored, long now) {
        // les joueurs qui tombent sortent par le bas de la zone : on regarde toute la colonne
        List<ServerPlayer> in = new ArrayList<>();
        for (ServerPlayer p : level.players()) {
            if (p.isAlive() && !p.isSpectator() && p.getX() >= t.box().get(0) && p.getX() < t.box().get(3) + 1 && p.getZ() >= t.box().get(2) && p.getZ() < t.box().get(5) + 1
                    && p.getY() >= t.box().get(1) - 12 && p.getY() < t.box().get(4) + 1) in.add(p);
            else last.remove(p.getUUID());
        }
        if (in.isEmpty()) {
            if (rise != null && riseY > rise.get("y0").getAsInt()) drain();
            return;
        }
        for (ServerPlayer p : in) {
            if (over) return;
            if (!p.getAbilities().flying) step(p);
        }
        if (over) return;
        blink(now);
        crumble(in, now);
        spray(in, now);
        flood(in, now);
        if (now % 10 == 0) for (int[] b : points) {                                       // paliers : petite lueur
            Vec3 c = new Vec3(o.getX() + (b[0] + b[3] + 1) / 2.0, o.getY() - 1 + b[1] + 0.3, o.getZ() + (b[2] + b[5] + 1) / 2.0);
            level.sendParticles(ParticleTypes.END_ROD, c.x, c.y, c.z, 1, 0.4, 0.2, 0.4, 0.01);
        }
    }

    private void step(ServerPlayer p) {
        double x = p.getX() - o.getX(), y = p.getY() - o.getY() + 1, z = p.getZ() - o.getZ();
        Vec3 before = last.put(p.getUUID(), p.position());
        int k = reached.getOrDefault(p.getUUID(), 0);
        if (y < fall) {
            back(p, k == 0 ? "Chute ! Retour au départ." : "Chute ! Retour au palier " + k + ".", WARN);
            return;
        }
        if (before != null && Math.hypot(p.getX() - before.x, p.getZ() - before.z) > MAX_STEP && k < points.length) {
            back(p, "Le parcours se traverse à pied.", BAD);
            return;
        }
        if (k < points.length && in(points[k], x, y, z)) {
            reached.put(p.getUUID(), k + 1);
            sound(p.blockPosition(), ModSounds.CHIME.get(), 0.9F, 0.9F + k * 0.12F);
            level.sendParticles(ParticleTypes.TOTEM_OF_UNDYING, p.getX(), p.getY() + 1, p.getZ(), 14, 0.4, 0.5, 0.4, 0.15);
            say(p, "Palier " + (k + 1) + " / " + points.length + " atteint", OK);
        } else if (in(end, x, y, z)) {
            if (k >= points.length) {
                win(p);
                settle();
            } else {
                back(p, "Il manque un palier : le parcours se fait en entier.", BAD);
            }
        }
    }

    private void blink(long now) {
        if (blinkA.isEmpty()) return;
        int want = (int) (now / BLINK % 2);
        if (want == phase) {
            if (BLINK - now % BLINK <= 10) for (int g = 0; g < blinkA.size(); g++) for (int[] c : (phase == 0 ? blinkA : blinkB).get(g)) sparkle(center(c, new int[]{1, 2, 1}), 0xFFFFFF, 1, 0.3);
            return;
        }
        phase = want;
        for (int g = 0; g < blinkA.size(); g++) {
            for (int[] c : blinkA.get(g)) solid(c, phase == 0);
            for (int[] c : blinkB.get(g)) solid(c, phase == 1);
        }
        BlockPos at = at((phase == 0 ? blinkA : blinkB).getFirst().getFirst());
        sound(at, ModSounds.NOTES[phase].get(), 0.6F, 1.4F);
    }

    private void crumble(List<ServerPlayer> in, long now) {
        for (Crumb c : crumbs) {
            if (c.at[1] > 0) {
                if (now >= c.at[1]) {
                    for (int[] p : c.cells) solid(p, true);
                    c.at[0] = c.at[1] = 0;
                }
                continue;
            }
            if (c.at[0] > 0) {
                Vec3 m = center(c.cells.getFirst(), new int[]{1, 1, 1});
                level.sendParticles(ParticleTypes.ASH, m.x, m.y, m.z, 10, 0.6, 0.2, 0.6, 0.02);
                if (now >= c.at[0]) {
                    for (int[] p : c.cells) solid(p, false);
                    c.at[1] = now + 60;
                    level.sendParticles(ParticleTypes.CLOUD, m.x, m.y, m.z, 14, 0.6, 0.2, 0.6, 0.02);
                    sound(BlockPos.containing(m), net.minecraft.sounds.SoundEvents.STONE_BREAK, 1.2F, 0.6F);
                }
                continue;
            }
            for (ServerPlayer p : in) {
                if (!p.onGround()) continue;
                BlockPos u = BlockPos.containing(p.getX(), p.getY() - 0.2, p.getZ());
                for (int[] q : c.cells) if (at(q).equals(u)) c.at[0] = now + 15;
            }
            if (c.at[0] > 0) sound(at(c.cells.getFirst()), net.minecraft.sounds.SoundEvents.STONE_HIT, 1F, 0.7F);
        }
    }

    private void spray(List<ServerPlayer> in, long now) {
        for (Jet j : jets) {
            long c = Math.floorMod(now + j.phase, (long) j.every);
            Vec3 tip = j.from.add(j.dir.scale(j.len));
            ParticleOptions fx = switch (j.kind) {
                case "vapeur" -> ParticleTypes.CLOUD;
                case "givre" -> ParticleTypes.SNOWFLAKE;
                case "acide" -> ParticleTypes.ITEM_SLIME;
                case "foudre" -> ParticleTypes.ELECTRIC_SPARK;
                default -> ParticleTypes.FLAME;
            };
            if (c >= j.on) {
                if (j.every - c <= 15) level.sendParticles(ParticleTypes.SMOKE, j.from.x, j.from.y, j.from.z, 3, 0.1, 0.1, 0.1, 0.01);
                continue;
            }
            if (c < 5) sound(BlockPos.containing(j.from), net.minecraft.sounds.SoundEvents.FIRE_EXTINGUISH, 0.5F, j.kind.equals("flamme") ? 0.6F : 1.2F);
            for (double d = 0; d <= j.len; d += 0.4) {
                Vec3 q = j.from.add(j.dir.scale(d));
                level.sendParticles(fx, q.x, q.y, q.z, 1, 0.12, 0.12, 0.12, 0.01);
            }
            AABB hit = new AABB(j.from, tip).inflate(0.35);
            for (ServerPlayer p : in) {
                if (!p.getBoundingBox().intersects(hit) || p.isCreative()) continue;
                p.hurtServer(level, level.damageSources().magic(), 1F);
                back(p, "Touché ! Observez le rythme des jets.", BAD);
            }
        }
    }

    private void flood(List<ServerPlayer> in, long now) {
        if (rise == null) return;
        int y0 = rise.get("y0").getAsInt(), y1 = rise.get("y1").getAsInt();
        boolean busy = false;
        for (ServerPlayer p : in) {
            if (reached.getOrDefault(p.getUUID(), 0) > 0 || p.position().distanceTo(Vec3.atBottomCenterOf(at(s.p))) > 6) busy = true;
            if (riseY > y0 && p.getY() - (o.getY() - 1) < riseY + 0.9) {
                back(p, "Le flot vous a rattrapé !", BAD);
                return;
            }
        }
        if (!busy || riseY >= y1) return;
        if (riseNext == 0) riseNext = now + 60;
        if (now < riseNext) return;
        riseNext = now + Math.max(20, rise.get("every").getAsInt() - diff * 5L);
        fluid(++riseY, true);
        sound(at(s.p), net.minecraft.sounds.SoundEvents.BUBBLE_COLUMN_UPWARDS_AMBIENT, 1F, 0.7F);
    }

    /** Un test automatique franchit chaque palier puis l'arrivee (la distance entre deux plateformes est verifiee a la construction du plan). */
    @Override void solve(ServerPlayer p) {
        for (int k = 0; k <= points.length && !over; k++) {
            int[] b = k < points.length ? points[k] : end;
            last.remove(p.getUUID());
            p.setPos(o.getX() + (b[0] + b[3] + 1) / 2.0, o.getY() - 1 + b[1], o.getZ() + (b[2] + b[5] + 1) / 2.0);
            step(p);
        }
    }

    // ------------------------------------------------------------------ pas de raccourci

    /** Colonne d'un parcours, gagne ou non : ses chutes sont gerees par le parcours. */
    static boolean covers(ServerLevel level, double x, double z) {
        for (Trial t : TrialData.get(level.getServer()).all()) {
            if (!t.kind().equals(TrialData.COURSE) || !t.dim().equals(level.dimension())) continue;
            var b = t.box();
            if (x >= b.get(0) && x < b.get(3) + 1 && z >= b.get(2) && z < b.get(5) + 1) return true;
        }
        return false;
    }

    /** Parcours non termine qui contient ce point ? */
    static boolean at(ServerLevel level, double x, double y, double z) {
        for (Trial t : TrialData.get(level.getServer()).all()) {
            if (!t.kind().equals(TrialData.COURSE) || t.done() || !t.dim().equals(level.dimension())) continue;
            var b = t.box();
            if (x >= b.get(0) && x < b.get(3) + 1 && z >= b.get(2) && z < b.get(5) + 1 && y >= b.get(1) - 12 && y < b.get(4) + 1) return true;
        }
        return false;
    }
}
