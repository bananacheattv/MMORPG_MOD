"""Phase 5 : The Shattered Realms (5000 x 5000, X/Z -2500..2499), monde independant, genere region par region.

python openworld.py DOSSIER_MONDE [--tiles x0,z0;x0,z0...] [--jobs 3]
  Ecrit les 100 fichiers de region r.-5.-5 .. r.4.4 de l'overworld (tuiles de 512 alignees).
  Les altitudes des plateaux (villes, villages, donjons...) sont calculees une fois et gardees dans
  maps/aeloria-worlds/openworld_niveaux.json pour que toutes les tuiles soient raccord.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plan  # noqa: E402
from gen import connect, flora, states, surface, towns, vegetation, village  # noqa: E402
from gen.canvas import Canvas, H as CH, Y0  # noqa: E402
from gen.noise import fbm, rand01, ridged  # noqa: E402
from gen.terrain import KEYS, Terrain, smoothstep, spline, polyline_field  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LEVELS = os.path.join(ROOT, "maps", "aeloria-worlds", "openworld_niveaux.json")
TILES = [(x0, z0) for x0 in range(-2560, 2560, 512) for z0 in range(-2560, 2560, 512)]
POI = {p[0]: p for p in plan.POIS}
NO_FLAT = {"volcan", "arene_demon_lord", "glacier", "grande_faille", "temple_flottant", "fissure_lumineuse", "pont_couronne",
           "riverwatch"}
VOLCANO = (-2100, 2200)
RIFT = ((2200 - 110, 1700 - 60), (2200 + 110, 1700 + 60), 9)          # Grande faille : axe, demi-largeur
RAVINE = ((-60 - 90, -2150), (-60 + 90, -2150), 7)                     # ravin du pont de Crown Pass
FISSURE = ((280 - 45, 2050 - 20), (280 + 45, 2050 + 20), 2)


def seg_dist(X, Z, a, b):
    (ax, az), (bx, bz) = a, b
    dx, dz = bx - ax, bz - az
    t = np.clip(((X - ax) * dx + (Z - az) * dz) / (dx * dx + dz * dz), 0, 1)
    return np.hypot(X - (ax + t * dx), Z - (az + t * dz)), t


# ------------------------------------------------------------------ relief remarquable (avant les plateaux)
def sculpt(T):
    X, Z, Hh = T.X, T.Z, T.height
    # bord du monde : chaine de montagnes infranchissable sur les 100 derniers blocs
    e = np.maximum(np.abs(X + 0.5), np.abs(Z + 0.5)) - 2400
    Hh = Hh + smoothstep(0, 100, e) * (70 + 40 * ridged(X, Z, 60, 3, 501))
    # volcan : cone, levre, caldeira plate (arene) a 150
    d = np.hypot(X - VOLCANO[0], Z - VOLCANO[1])
    cone = 210 - (d - 55) * 0.85 + 6 * ridged(X, Z, 30, 2, 502)
    Hh = np.where(d < 200, np.maximum(Hh, np.minimum(cone, 212)), Hh)
    Hh = np.where(d < 52, 150, Hh)
    # Grande faille, ravin, fissure : entailles profondes
    for (a, b, w), floor in ((RIFT, 18), (RAVINE, 58), (FISSURE, 70)):
        dd, t = seg_dist(X, Z, a, b)
        ww = w * (0.55 + 0.45 * np.sin(t * math.pi)) + 2 * fbm(X, Z, 20, 2, 503)
        k = smoothstep(ww + 6, ww, dd)
        Hh = Hh * (1 - k) + np.minimum(Hh, floor + 4 * fbm(X, Z, 15, 2, 504)) * k
    T.height = Hh


def poi_level(key):
    p = POI[key]
    x, z, r = p[4], p[5], p[6]
    T = Terrain(int(x) - 256, int(z) - 256)
    sculpt(T)
    d = np.hypot(T.X - x, T.Z - z)
    return float(np.median(T.height[d < r]))


def levels():
    if os.path.exists(LEVELS):
        return json.load(open(LEVELS, encoding="utf-8"))
    out = {}
    for k, p in POI.items():
        if k in NO_FLAT:
            continue
        out[k] = round(poi_level(k))
    # une arene construite dans un lieu en prend le niveau
    for a, host in plan.ARENA_IN.items() if isinstance(plan.ARENA_IN, dict) else []:
        if host in out and a in out:
            out[a] = out[host]
    with open(LEVELS, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, sort_keys=True)
    return out


def roads():
    pos = {p[0]: (p[4], p[5]) for p in plan.POIS}
    out = []
    for a, b in plan.ROUTES:
        if {a, b} & {"riverwatch", "marais"} and "aetherfall" in (a, b):
            continue
        A, B = pos[a], pos[b]
        mid = ((A[0] + B[0]) / 2 + (B[1] - A[1]) * 0.08, (A[1] + B[1]) / 2 - (B[0] - A[0]) * 0.08)
        out.append(([A, mid, B], 3))
    return out


# ------------------------------------------------------------------ details apres la pose du sol
def post_surface(c, T, h, w):
    X, Z = T.crop(T.X), T.crop(T.Z)
    reg = T.crop(T.region)
    B = c.blocks
    P = c.pal
    r = rand01(X.astype(np.int64), Z.astype(np.int64), 611)
    ly_top = h - Y0
    # mesas de Cinder Rift : bandes de terre cuite sur les pentes
    cin = reg == KEYS.index("CINDER")
    if cin.any():
        slope = np.maximum(np.abs(np.gradient(T.crop(T.height), axis=0)), np.abs(np.gradient(T.crop(T.height), axis=1)))
        steep = cin & (slope > 0.9)
        bands = [P(s) for s in ("minecraft:terracotta", "minecraft:orange_terracotta", "minecraft:red_terracotta",
                                "minecraft:white_terracotta", "minecraft:yellow_terracotta", "minecraft:brown_terracotta",
                                "minecraft:terracotta", "minecraft:light_gray_terracotta")]
        for ly in range(int(ly_top[steep].min()) - 12 if steep.any() else 0, int(ly_top.max()) + 1 if steep.any() else 0):
            y = Y0 + ly
            m = steep & (ly <= ly_top) & (ly > ly_top - 12)
            if m.any():
                B[ly][m] = bands[(y // 3) % len(bands)]
    # volcan : lac de lave annulaire autour de la caldeira, pentes de basalte et de magma
    d = np.hypot(X - VOLCANO[0], Z - VOLCANO[1])
    if (d < 200).any():
        ring = (d >= 46) & (d < 52)
        for ly in (int(150 - Y0),):
            B[ly][ring] = P("minecraft:lava[level=0]")
        flank = (d >= 52) & (d < 200)
        top = np.where(r < 0.6, P("minecraft:basalt[axis=y]"), np.where(r < 0.85, P("minecraft:blackstone"), P("minecraft:magma_block")))
        idx = np.nonzero(flank)
        B[ly_top[idx], idx[0], idx[1]] = top[idx]
        floor = d < 46
        idx = np.nonzero(floor)
        B[ly_top[idx], idx[0], idx[1]] = np.where(r[idx] < 0.7, P("minecraft:polished_blackstone"), P("minecraft:blackstone"))
    # glacier : nappe de glace et crevasses
    gx, gz, gr = POI["glacier"][4], POI["glacier"][5], POI["glacier"][6]
    dg = np.hypot(X - gx, Z - gz) + 25 * fbm(X, Z, 60, 2, 612)
    gl = (dg < gr) & (w < h)
    if gl.any():
        idx = np.nonzero(gl)
        B[ly_top[idx], idx[0], idx[1]] = np.where(r[idx] < 0.65, P("minecraft:packed_ice"), P("minecraft:blue_ice"))
        crev = gl & (np.abs(fbm(X, Z, 35, 2, 613)) < 0.025)
        idx = np.nonzero(crev)
        for k in range(0, 9):
            B[ly_top[idx] - k, idx[0], idx[1]] = 0
    # faille du Neant et fissure lumineuse : parois cristallines
    for (a, b, ww), glow in ((RIFT, ("minecraft:crying_obsidian", M_ARC, "minecraft:amethyst_block")),
                             (FISSURE, ("minecraft:shroomlight", "minecraft:ochre_froglight[axis=y]", "minecraft:glowstone")),
                             (RAVINE, ("minecraft:stone", "minecraft:andesite", "minecraft:tuff"))):
        dd, _ = seg_dist(X, Z, a, b)
        m = dd < ww + 7
        if not m.any():
            continue
        idx = np.nonzero(m)
        pal = [P(s) for s in glow]
        B[ly_top[idx], idx[0], idx[1]] = np.array(pal, dtype=np.uint16)[(r[idx] * 3).astype(int) % 3]
        if glow[0] != "minecraft:stone":
            for k in range(1, 4):
                sel = r[idx] < 0.25
                B[ly_top[idx][sel] - k, idx[0][sel], idx[1][sel]] = pal[k % 3]


M_ARC = "mmorpg:cristal_arcane"


# ------------------------------------------------------------------ lieux remarquables
def floating_temple(c, poi, g):
    import random
    key, _, _, _, cx, cz, R = poi
    rng = random.Random(key)
    base = 150
    for dx in range(-R // 2, R // 2 + 1):
        for dz in range(-R // 2, R // 2 + 1):
            d = math.hypot(dx, dz) / (R / 2)
            if d > 1:
                continue
            bottom = round(34 * (1 - d) ** 1.3)
            for k in range(-bottom, 1):
                c.set(cx + dx, base + k, cz + dz, "minecraft:end_stone" if k > -bottom + 2 or rng.random() < 0.7 else "minecraft:obsidian")
            c.set(cx + dx, base, cz + dz, "minecraft:end_stone_bricks" if d < 0.55 else "minecraft:end_stone")
    st = towns.STYLES["VOID"]
    towns.plaza(c, cx, cz, 16, base, st, rng)
    from gen.shapes import dome
    for dx in range(-10, 11):
        for dz in range(-10, 11):
            dd = math.hypot(dx, dz)
            if 9.3 <= dd <= 10.3:
                for y in range(1, 9):
                    c.set(cx + dx, base + y, cz + dz, "minecraft:purpur_pillar[axis=y]" if int(math.degrees(math.atan2(dz, dx))) % 30 < 8 else "minecraft:air")
    dome(c, cx, base + 9, cz, 10, "minecraft:purpur_block", ribs="minecraft:crying_obsidian", glass="minecraft:purple_stained_glass")
    c.set(cx, base + 20, cz, M_ARC)
    c.set(cx, base + 1, cz, "minecraft:end_rod[facing=up]")
    # chaines de cristal vers le sol (guide visuel)
    for k in range(4):
        a = k * math.tau / 4 + 0.4
        x, z = cx + round(math.cos(a) * (R / 2 - 4)), cz + round(math.sin(a) * (R / 2 - 4))
        for y in range(base - 34, base - 2, 1):
            if y % 2:
                c.set(x, y, z, "minecraft:iron_chain[axis=y,waterlogged=false]")


def build_pois(c, T, h, w, lv):
    def g_of(x, z):
        lx, lz = x - c.x0, z - c.z0
        if 0 <= lx < c.n and 0 <= lz < c.n:
            return int(h[lz, lx])
        return None
    n = 0
    for p in plan.POIS:
        key, name, kind, reg, x, z, R = p
        if not (c.x0 - R - 60 < x < c.x0 + c.n + R + 60 and c.z0 - R - 60 < z < c.z0 + c.n + R + 60):
            continue
        g = lv.get(key)
        if key == "riverwatch":
            if c.x0 == 0 and c.z0 == 0:
                lots, rep = village.build(c, T, h, w)
                n += rep["maisons"]
            continue
        if kind in ("ville", "village"):
            n += towns.BUILDERS[kind](c, p, g, reg, g_of)
        elif kind == "passage":
            towns.pass_fort(c, p, g, reg, g_of)
        elif key.startswith("tour_"):
            towns.watchtower(c, p, g, reg, g_of)
        elif key.startswith("ruines"):
            towns.ruin_site(c, p, g, reg, g_of)
        elif key == "temple_flottant":
            floating_temple(c, p, g)
        elif key == "pont_couronne":
            gl = lv.get("fort_couronne", 140)
            (ax, az), _, _ = RAVINE
            import random
            towns.bridge(c, x, z - 30, x, z + 30, round(poi_deck(T, x, z)), towns.STYLES["START"], random.Random(key))
    return n


def poi_deck(T, x, z):
    """Hauteur du tablier : bord du ravin (max des deux rives)."""
    d1 = T.height[np.clip(int(z - 30 - T.z0 + 96), 0, T.height.shape[0] - 1), np.clip(int(x - T.x0 + 96), 0, T.height.shape[1] - 1)]
    d2 = T.height[np.clip(int(z + 30 - T.z0 + 96), 0, T.height.shape[0] - 1), np.clip(int(x - T.x0 + 96), 0, T.height.shape[1] - 1)]
    return max(d1, d2) + 1


# ------------------------------------------------------------------ tuile
def build_tile(args):
    x0, z0, world, lv = args
    t0 = time.time()
    T = Terrain(x0, z0)
    sculpt(T)
    flats = [(p[4], p[5], p[6], lv[p[0]]) for p in plan.POIS if p[0] in lv]
    rds = roads()
    if x0 == 0 and z0 == 0 or True:
        flats += [(a, b, r, None) for a, b, r, _ in village.flats_for_terrain()]
        rds += village.roads_for_terrain()
    T.finish(flats=flats, roads=rds)
    c = Canvas(x0, z0)
    h, w = surface.lay(c, T)
    post_surface(c, T, h, w)
    n = build_pois(c, T, h, w, lv)
    X, Z = T.crop(T.X), T.crop(T.Z)
    forbid = T.crop(T.road_mask).copy()
    for p in plan.POIS:
        forbid |= np.hypot(X - p[4], Z - p[5]) < p[6] + 8
    forbid |= np.hypot(X - VOLCANO[0], Z - VOLCANO[1]) < 200
    vegetation.scatter(c, T, h, w, forbid)
    flora.scatter(c, T, h, w, forbid)
    connect.fix(c)
    unknown = states.check(c.pal.states)
    if unknown:
        raise SystemExit(f"tuile {x0},{z0} : blocs inconnus {unknown}")
    region_dir = os.path.join(world, "dimensions", "minecraft", "overworld", "region")
    os.makedirs(region_dir, exist_ok=True)
    c.write(region_dir)
    # apercu 1/4 de la tuile (couleur du bloc de surface + ombrage) pour la carte generale
    prev = preview(c)
    np.save(os.path.join(world, f"apercu_{x0}_{z0}.npy"), prev)
    return {"tuile": [x0, z0], "maisons": n, "etats": len(c.pal.states), "s": round(time.time() - t0, 1),
            "mmorpg": sorted({s.split("[")[0] for s in c.pal.states if s.startswith("mmorpg:")})}


def preview(c):
    import hashlib
    B = c.blocks
    nz = B != 0
    top = B.shape[0] - 1 - np.argmax(nz[::-1], axis=0)
    ids = np.take_along_axis(B, top[None], 0)[0]
    lut = np.zeros((len(c.pal.states), 3), np.uint8)
    named = {"grass": (95, 150, 70), "water": (50, 90, 190), "leaves": (45, 110, 45), "snow": (240, 245, 250), "ice": (170, 200, 240),
             "sand": (215, 200, 150), "stone": (125, 125, 125), "basalt": (70, 70, 75), "blackstone": (45, 40, 45), "lava": (230, 100, 20),
             "magma": (160, 60, 20), "end_stone": (220, 220, 160), "mud": (70, 60, 50), "moss": (80, 120, 50), "terracotta": (165, 90, 60),
             "coarse": (120, 90, 60), "podzol": (100, 75, 40), "path": (150, 125, 80), "gravel": (135, 130, 125), "obsidian": (30, 20, 40),
             "purpur": (170, 120, 170), "tuile": (60, 80, 180), "planks": (150, 110, 70), "log": (100, 80, 50), "bricks": (150, 150, 150),
             "chorus": (130, 90, 130), "amethyst": (150, 100, 200), "tuff": (110, 110, 100)}
    for i, s in enumerate(c.pal.states):
        n = s.split("[")[0]
        col = None
        for k, v in named.items():
            if k in n:
                col = v
        if col is None:
            hh = hashlib.md5(n.encode()).digest()
            col = (hh[0] // 2 + 60, hh[1] // 2 + 60, hh[2] // 2 + 60)
        lut[i] = col
    img = lut[ids].astype(np.float32)
    ht = top.astype(np.float32)
    sh = np.clip(1 + (np.gradient(ht, axis=1) - np.gradient(ht, axis=0)) * 0.06, 0.55, 1.35)
    img = np.clip(img * sh[..., None], 0, 255).astype(np.uint8)
    return img[::4, ::4]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("world")
    ap.add_argument("--tiles", default="")
    ap.add_argument("--jobs", type=int, default=3)
    a = ap.parse_args()
    t0 = time.time()
    lv = levels()
    tiles = [tuple(int(v) for v in s.split(",")) for s in a.tiles.split(";") if s] or TILES
    out = []
    with Pool(a.jobs) as pool:
        for res in pool.imap_unordered(build_tile, [(x, z, a.world, lv) for x, z in tiles]):
            out.append(res)
            print(json.dumps(res, ensure_ascii=False), flush=True)
    # carte generale
    from PIL import Image
    big = np.zeros((1280, 1280, 3), np.uint8)
    for x0, z0 in TILES:
        f = os.path.join(a.world, f"apercu_{x0}_{z0}.npy")
        if os.path.exists(f):
            big[(z0 + 2560) // 4:(z0 + 2560) // 4 + 128, (x0 + 2560) // 4:(x0 + 2560) // 4 + 128] = np.load(f)
    Image.fromarray(big[15:1265, 15:1265]).save(os.path.join(a.world, "carte_openworld.png"))
    stats = {"monde": "The Shattered Realms", "x": [plan.WORLD_MIN, plan.WORLD_MAX], "z": [plan.WORLD_MIN, plan.WORLD_MAX],
             "tuiles": len(out), "maisons": sum(r["maisons"] for r in out), "temps_s": round(time.time() - t0, 1),
             "blocs_mmorpg": sorted({b for r in out for b in r["mmorpg"]}), "spawn": [0, lv.get("aetherfall", 80) + 1, 30]}
    with open(os.path.join(a.world, "openworld.json"), "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=1)
    print(json.dumps(stats, ensure_ascii=False))


if __name__ == "__main__":
    main()
