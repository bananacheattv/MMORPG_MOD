"""Phase 4 : Aeloria Sanctuary, spawn principal (500 x 500, X/Z -250..249), monde independant.

python sanctuary.py DOSSIER_MONDE   ecrit les 4 fichiers de region (r.-1.-1, r.0.-1, r.-1.0, r.0.0) dans la dimension
mmorpg:spawn (celle ou /spawn et les portails envoient les joueurs) et le SpawnData du mod (layout PREBUILT : pas de marche
automatique, arrivee devant la grande place). --overworld : ancienne sortie dans minecraft:overworld (tests).
Implantation : plan.SANCTUARY (une seule source). Terrain ici (numpy) ; chaque quartier est un script Moxel
(moxel/zones/<zone>.js, apercu dans le schema Moxel « aeloria_sanctuary ») execute par node et estampille (gen/moxel.py).
"""
from __future__ import annotations

import json
import math
import os
import random
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plan  # noqa: E402
from gen import connect, gravity, moxel, states, vegetation  # noqa: E402
from gen.canvas import Canvas, Y0, H  # noqa: E402
from gen.noise import fbm, rand01, ridged  # noqa: E402
from gen.shapes import lantern, pick, wall_post  # noqa: E402

M = "mmorpg:"
G = 70                      # sol de la ville
CASTLE_G = 82               # plateau du chateau
ZONES = {k: (x, z, hx, hz) for k, _, x, z, hx, hz in plan.SANCTUARY}
# quartier -> (script Moxel, y du sol) ; le centre vient de plan.SANCTUARY
MOXEL_ZONES = {"chateau": CASTLE_G, "statue_n": G, "place": G, "marchand": G, "guilde": G, "sanctuaire": G,
               "residentiel": G, "jardins": G, "rassemblement": G, "caserne": G}
MOXEL_FILE = {"rassemblement": "amphitheatre"}


# ---------------------------------------------------------------- terrain
def castle_mask(X, Z):
    x, z, hx, hz = ZONES["chateau"]
    return (np.abs(X - x) <= hx + 2) & (np.abs(Z - z) <= hz + 2)


def rim(X, Z):
    """Distance (carre arrondi, bord deforme) au-dela de laquelle montent les montagnes qui ferment le spawn."""
    s = (np.abs(X) ** 6 + np.abs(Z) ** 6) ** (1 / 6) + 9 * fbm(X, Z, 70, 2, 21)
    r = np.clip(s - 214, 0, None)
    dz = np.full(X.shape, 1e9)
    for zx, zz, hx, hz in ZONES.values():                  # pas de pente sur les quartiers construits
        d = np.maximum(np.abs(X - zx) - hx - 3, np.abs(Z - zz) - hz - 3)
        dz = np.minimum(dz, np.maximum(d, 0))
    r = r * np.clip(dz / 14, 0, 1)
    return r * r / (r + 12)


def heights(X, Z):
    h = G + 0.8 * fbm(X, Z, 60, 2, 3)
    r = rim(X, Z)
    hm = 66 * (1 - np.exp(-r / 30))                         # montagnes douces qui ferment le spawn
    h = h + hm + ridged(X, Z, 38, 3, 4) * np.minimum(r, 30) * 0.55 + fbm(X, Z, 16, 2, 8) * np.minimum(r, 12) * 0.35
    cm = castle_mask(X, Z)
    h = np.where(cm, CASTLE_G, h)
    return h


def moat(X, Z):
    x, z, hx, hz = ZONES["chateau"]
    dx = np.abs(X - x) - (hx + 2)
    dz = np.abs(Z - z) - (hz + 2)
    d = np.maximum(dx, dz)
    return (d > 0) & (d <= 7) & ~((np.abs(X - x) <= 6) & (Z > z))   # coupe : pont du chatelet au sud


# ---------------------------------------------------------------- outils
def touches(c, x1, z1, x2, z2):
    return not (x2 < c.x0 or x1 >= c.x0 + c.n or z2 < c.z0 or z1 >= c.z0 + c.n)


def pave(c, x, z, y, rng, mats):
    c.set(x, y, z, pick(rng, mats))


def lamp(c, x, y, z, soul=True):
    for k in range(1, 4):
        c.set(x, y + k, z, "minecraft:dark_oak_fence[east=false,north=false,south=false,waterlogged=false,west=false]" if k < 3
              else wall_post("minecraft:polished_blackstone_brick_wall"))
    c.set(x, y + 4, z, lantern(soul))


def streets(c, rng):
    mats = [("minecraft:stone_bricks", 4), ("minecraft:polished_andesite", 3), ("minecraft:andesite", 2), ("minecraft:cobblestone", 2),
            ("minecraft:mossy_stone_bricks", 1), ("minecraft:cracked_stone_bricks", 1)]
    xc, zc = ZONES["chateau"][0], ZONES["chateau"][1] + ZONES["chateau"][3]
    zp = ZONES["portails"][1] - ZONES["portails"][3]
    segs = [((-6, 6), (zc + 16, zp + 4), "z"), ((-232, 232), (-4, 14), "x")]
    for (a, b), (p, q), axis in segs:
        for u in range(a, b + 1):
            for v in range(p, q + 1):
                x, z = (u, v) if axis == "z" else (v, u)
                if axis == "x":
                    x, z = u, v
                if not c.inside(x, z):
                    continue
                if math.hypot(x - ZONES["place"][0], z - ZONES["place"][1]) < 48:
                    continue
                c.set(x, G, z, "minecraft:calcite" if (axis == "z" and abs(u) <= 1) else pick(rng, mats))
                for y in range(G + 1, G + 6):
                    if not c.get(x, y, z).startswith(("minecraft:water",)):
                        c.set(x, y, z, "minecraft:air")
    for zz in range(zc + 20, zp, 12):
        for xx in (-8, 8):
            if c.inside(xx, zz):
                lamp(c, xx, G, zz)
    for xx in range(-228, 229, 14):
        for zz in (-6, 16):
            if c.inside(xx, zz) and abs(xx) > 50:
                lamp(c, xx, G, zz)


def castle_stair(c):
    """Grand escalier du pont du chatelet (plateau y 82) jusqu'a la ville (y 70), entre les douves."""
    x0, zc = ZONES["chateau"][0], ZONES["chateau"][1] + ZONES["chateau"][3] + 2       # bord du plateau
    for k in range(CASTLE_G - G):
        z, y = zc + 1 + k, CASTLE_G - k
        for x in range(x0 - 6, x0 + 7):
            for yy in range(G, y):
                c.set(x, yy, z, "minecraft:stone_bricks")
            c.set(x, y, z, "minecraft:stone_brick_stairs[facing=north,half=bottom,shape=straight]")
            for yy in range(y + 1, CASTLE_G + 6):
                c.set(x, yy, z, "minecraft:air")
        for x in (x0 - 7, x0 + 7):
            for yy in range(G - 6, y + 2):
                c.set(x, yy, z, "minecraft:mossy_stone_bricks" if (x + yy + z) % 4 == 0 else "minecraft:stone_bricks")
            c.set(x, y + 2, z, wall_post("minecraft:stone_brick_wall"))
            if k % 4 == 0:
                c.set(x, y + 3, z, lantern(False))


def npc_slots():
    cx, cz, hx, hz = ZONES["chateau"]
    mx, mz = ZONES["marchand"][:2]
    gx, gz, ghx, ghz = ZONES["guilde"]
    px, pz = ZONES["portails"][:2]
    gb = gz - ghz + 26
    s = [
        ("Souverain d'Aeloria (salle du trone)", cx, CASTLE_G + 4, cz - 36),
        ("Garde du chatelet", cx + 4, CASTLE_G + 1, cz + hz - 3 + 8),
        ("Banque (suggestion)", 30, G + 1, -30),
        ("Hotel des ventes (suggestion)", -30, G + 1, -30),
        ("Maitre de la guilde", gx, G + 1, gz - ghz + 12),
        ("Tableau des quetes", gx, G + 1, gb + 11),
        ("Instructeur d'entrainement", gx, G + 1, gz + ghz - 10),
        ("Gardien du sanctuaire (autel)", px, G + 3, pz - 8),
        ("Crieur de la grande place", 6, G + 3, 20),
        ("Capitaine de la caserne", ZONES["caserne"][0], G + 1, ZONES["caserne"][1] - 12),
        ("Orateur de l'amphitheatre", ZONES["rassemblement"][0], G + 4, ZONES["rassemblement"][1] + ZONES["rassemblement"][3] - 8),
        ("Jardinier", ZONES["jardins"][0], G + 1, ZONES["jardins"][1] - 14),
    ]
    for i, (sx, sz) in enumerate(((mx - 8, mz - 3), (mx, mz - 3), (mx + 8, mz - 3), (mx - 8, mz + 4), (mx + 8, mz + 4))):
        s.append((f"Marchand de la halle {i + 1}", sx, G + 1, sz + (1 if i < 3 else -1)))
    for reg, x, z in plan.PORTALS:
        a = math.atan2(z - pz, x - px)
        s.append((f"Passeur du portail {plan.REGIONS[reg][0]}", x - round(math.cos(a) * 5), G + 1, z - round(math.sin(a) * 5)))
    return [{"role": r, "x": x, "y": y, "z": z} for r, x, y, z in s]


# ---------------------------------------------------------------- monde
def build_tile(x0, z0, pal):
    c = Canvas(x0, z0, palette=pal)
    n = c.n
    xs = np.arange(x0, x0 + n, dtype=np.float64)
    zs = np.arange(z0, z0 + n, dtype=np.float64)
    X, Z = np.meshgrid(xs, zs)
    inside = (X >= plan.SANCTUARY_MIN) & (X <= plan.SANCTUARY_MAX) & (Z >= plan.SANCTUARY_MIN) & (Z <= plan.SANCTUARY_MAX)
    h = np.rint(heights(X, Z)).astype(np.int32)
    water_m = moat(X, Z)
    hw = np.where(water_m, G - 4, h)
    P = c.pal
    gx, gz = np.gradient(h.astype(np.float64))
    slope = np.hypot(gx, gz)
    mount = rim(X, Z) > 0.5
    patch = fbm(X, Z, 7, 2, 33)
    rocky = mount & (slope >= 2.4 + 0.8 * patch)
    stone, grass, dirt = P("minecraft:stone"), P("minecraft:grass_block[snowy=false]"), P("minecraft:dirt")
    B = c.blocks
    rockmat = np.where(patch < -0.35, P("minecraft:andesite"), np.where(patch < 0.0, stone,
                       np.where(patch < 0.3, P("minecraft:tuff"), np.where(patch < 0.55, P("minecraft:cobblestone"),
                                                                           P("minecraft:mossy_cobblestone")))))
    top = np.where(rocky, rockmat, np.where(mount & (patch > 0.4) & (slope > 0.8), P("minecraft:moss_block"),
                   np.where(mount & (patch < -0.45) & (slope > 1.2), P("minecraft:coarse_dirt"), grass)))
    snowy = h > G + 50 + 6 * patch
    top = np.where(snowy, np.where(slope < 2.2, P("minecraft:snow_block"),stone), top)
    soft = (top == grass) | (top == P("minecraft:moss_block")) | (top == P("minecraft:coarse_dirt"))
    for ly in range(H):
        y = Y0 + ly
        layer = B[ly]
        layer[:] = 0
        m = inside & (y < hw)
        layer[m] = stone
        m = inside & soft & (y > hw - 4) & (y < hw)
        layer[m] = dirt
        m = inside & (y == hw)
        layer[m] = np.where(water_m, P("minecraft:clay"), top)[m]
        m = inside & water_m & (y > hw) & (y <= G - 1)
        layer[m] = P("minecraft:water[level=0]")
        if y == Y0:
            layer[inside] = P("minecraft:bedrock")
    c.biome[:] = c.biome_id("minecraft:meadow")
    c.biome[mount[::4, ::4] & (h[::4, ::4] > G + 18)] = c.biome_id("minecraft:old_growth_spruce_taiga")
    rng = random.Random(7)
    # constructions : rues, escalier du chateau, puis les quartiers dessines dans Moxel
    streets(c, rng)
    castle_stair(c)
    n_blocks = 0
    for key, gy in MOXEL_ZONES.items():
        zx, zz, hx, hz = ZONES[key]
        if touches(c, zx - hx - 30, zz - hz - 30, zx + hx + 30, zz + hz + 30):
            n_blocks += moxel.stamp(c, MOXEL_FILE.get(key, key), zx, gy + 1, zz)
    # arbres et prairies hors des zones construites, foret sur les pentes
    zone_mask = np.zeros(X.shape, dtype=bool)
    for k, (zx, zz, hx, hz) in ZONES.items():
        zone_mask |= (np.abs(X - zx) <= hx + 6) & (np.abs(Z - zz) <= hz + 6)
    zone_mask |= (np.abs(X) <= 10) | ((Z >= -8) & (Z <= 18))
    zone_mask |= water_m | castle_mask(X, Z) | ~inside
    r = rand01(X.astype(np.int64), Z.astype(np.int64), 11)
    for lz, lx in zip(*np.nonzero(~zone_mask & (r < np.where(mount, np.where(rocky, 0.004, 0.04), 0.006)) & (h < G + 60))):
        x, z, y = x0 + int(lx), z0 + int(lz), int(h[lz, lx]) + 1
        rr = random.Random(x * 991 + z)
        k = rr.random()
        if not c.is_air(x, y, z):
            continue
        if h[lz, lx] > G + 12:
            vegetation.spruce(c, x, y, z, rr)
        elif k < 0.25:
            vegetation.oak(c, x, y, z, rr, "cherry")
        elif k < 0.6:
            vegetation.oak(c, x, y, z, rr)
        else:
            vegetation.birch(c, x, y, z, rr)
    for lz, lx in zip(*np.nonzero(~zone_mask & (r > 0.55) & (r < 0.75) & (h < G + 6))):
        x, z, y = x0 + int(lx), z0 + int(lz), int(h[lz, lx]) + 1
        if c.is_air(x, y, z) and c.get(x, y - 1, z).startswith("minecraft:grass_block"):
            c.set(x, y, z, "minecraft:short_grass" if r[lz, lx] < 0.72 else vegetation.FLOWERS[int(r[lz, lx] * 1e4) % 7])
    gravity.settle(c)
    connect.fix(c)
    return c, n_blocks


ARRIVAL = (0.5, G + 1, 40.5, 180.0)          # x, y, z, lacet (180 = regard vers le nord, le chateau)


def write_spawn_data(world):
    """SpawnData du mod (overworld/data/mmorpg/spawn.dat) : spawn fourni tout fait (SpawnBuilder.PREBUILT)."""
    import nbtlib
    from nbtlib import Compound, Double, Float, Int, IntArray, List
    d = os.path.join(world, "dimensions", "minecraft", "overworld", "data", "mmorpg")
    os.makedirs(d, exist_ok=True)
    x, y, z, yaw = ARRIVAL
    data = Compound({"origin": IntArray([0, int(y), 40]), "layout": Int(2 ** 31 - 1),
                     "arrival": List[Double]([Double(x), Double(y), Double(z)]), "yaw": Float(yaw), "pitch": Float(0.0)})
    nbtlib.File(Compound({"data": data, "DataVersion": Int(5023)})).save(os.path.join(d, "spawn.dat"), gzipped=True)


def main(world, overworld=False):
    t0 = time.time()
    from anvil import Palette
    pal = Palette()
    dim = ("minecraft", "overworld") if overworld else ("mmorpg", "spawn")
    region_dir = os.path.join(world, "dimensions", *dim, "region")
    if not overworld:
        write_spawn_data(world)
    os.makedirs(region_dir, exist_ok=True)
    total = 0
    for x0 in (-512, 0):
        for z0 in (-512, 0):
            c, n = build_tile(x0, z0, pal)
            total = max(total, n)
            unknown = states.check(c.pal.states)
            if unknown:
                raise SystemExit(f"blocs inconnus : {unknown}")
            c.write(region_dir)
    stats = {"monde": "Aeloria Sanctuary", "x": [plan.SANCTUARY_MIN, plan.SANCTUARY_MAX], "z": [plan.SANCTUARY_MIN, plan.SANCTUARY_MAX],
             "spawn": [0, G + 1, 40], "pnj": npc_slots(), "etats_de_blocs": len(pal.states),
             "blocs_mmorpg": sorted({s.split("[")[0] for s in pal.states if s.startswith("mmorpg:")}),
             "temps_s": round(time.time() - t0, 1),
             "taille_mo": round(sum(os.path.getsize(os.path.join(region_dir, f)) for f in os.listdir(region_dir)) / 2 ** 20, 2)}
    with open(os.path.join(world, "sanctuary.json"), "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=1)
    print(json.dumps(stats, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1], "--overworld" in sys.argv[2:])
