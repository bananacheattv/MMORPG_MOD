"""Riverwatch (Starting Lands) : village de berge organise autour d'une place, rues qui suivent le terrain,
tour de guet sur la rive, pont de pierre, quais, champs et emplacements reserves aux futurs PNJ et services."""
from __future__ import annotations

import math
import random

import numpy as np

from gen import houses
from gen.terrain import spline

CENTER = (300, 250)
BRIDGE = ((372, 262), (440, 262))
TOWER = (370, 228)
CHAPEL = (262, 196)
INN = (318, 222)

# rues (polylignes) : principale, ruelles, chemin de berge
STREETS = [
    ([(0, 0), (90, 70), (170, 150), (240, 230), (300, 250)], 3),        # route d'Aetherfall
    ([(300, 250), (372, 262)], 3),                                       # vers le pont
    ([(440, 262), (560, 250), (700, 255), (1000, 250)], 3),              # vers le Marais (Acid Wastes)
    ([(300, 250), (296, 210), (282, 178), (262, 150)], 2),              # ruelle nord
    ([(300, 250), (306, 290), (318, 326)], 2),                            # ruelle sud
    ([(300, 250), (262, 268), (226, 296)], 2),                            # ruelle ouest
    ([(352, 196), (360, 240), (362, 300), (354, 330)], 2),              # chemin de berge
]
NPC_SLOTS = [  # emplacements reserves (aucun PNJ invoque) : nom, x, z
    ("Marchand (place)", 292, 240), ("Aubergiste", 318, 230), ("Garde de la tour", 366, 238),
    ("Passeur du pont", 376, 270), ("Pretresse (chapelle)", 262, 204), ("Fermier", 236, 310),
    ("Panneau de quetes", 308, 258),
]


def roads_for_terrain():
    return [(pts, w) for pts, w in STREETS]


def flats_for_terrain():
    return [(CENTER[0], CENTER[1], 22, None), (TOWER[0], TOWER[1], 9, None), (CHAPEL[0], CHAPEL[1], 12, None),
            (INN[0], INN[1] + 6, 11, None)]


class Lots:
    def __init__(self):
        self.rects = []

    def free(self, x1, z1, x2, z2, pad=2):
        for a in self.rects:
            if x1 - pad <= a[2] and x2 + pad >= a[0] and z1 - pad <= a[3] and z2 + pad >= a[1]:
                return False
        return True

    def add(self, x1, z1, x2, z2):
        self.rects.append((x1, z1, x2, z2))


def footprint(fx, fz, rot, W, D):
    """Rectangle monde d'une maison dont la facade est centree en (fx, fz)."""
    u0, u1, v0, v1 = -(W // 2) - 1, W // 2 + 1, -2, D + 1
    pts = []
    for u, v in ((u0, v0), (u1, v0), (u0, v1), (u1, v1)):
        if rot == 0:
            pts.append((fx + u, fz + v))
        elif rot == 1:
            pts.append((fx - v, fz + u))
        elif rot == 2:
            pts.append((fx - u, fz - v))
        else:
            pts.append((fx + v, fz - u))
    xs, zs = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(zs), max(xs), max(zs)


def build(c, T, h, w):
    """h, w : hauteurs du sol et de l'eau de la tuile (apres pose du terrain)."""
    def g(x, z):
        lx, lz = x - c.x0, z - c.z0
        if 0 <= lx < c.n and 0 <= lz < c.n:
            return int(h[lz, lx])
        return None

    def wet(x, z):
        lx, lz = x - c.x0, z - c.z0
        return 0 <= lx < c.n and 0 <= lz < c.n and w[lz, lx] >= h[lz, lx]

    road = T.crop(T.road_mask)
    lots = Lots()
    report = {"maisons": 0, "lieux": []}
    cx, cz = CENTER
    gy = g(cx, cz)
    # ---------------- place : dallage en anneaux, cercle runique, puits
    for dx in range(-16, 17):
        for dz in range(-16, 17):
            d = math.hypot(dx, dz)
            if d > 16.4:
                continue
            x, z = cx + dx, cz + dz
            yy = g(x, z)
            for y in range(yy + 1, gy + 1):
                c.set(x, y, z, "minecraft:stone_bricks")
            for y in range(gy + 1, gy + 6):
                c.set(x, y, z, "minecraft:air")
            ring = int(d)
            b = "minecraft:polished_andesite" if ring % 4 == 0 else ("minecraft:stone_bricks" if ring % 2 else "minecraft:cobblestone")
            if 5.5 <= d < 6.5:
                b = "mmorpg:dalle_runique"
            if d > 15.4:
                b = "minecraft:mossy_stone_bricks"
            c.set(x, gy, z, b)
    houses.well(c, cx, gy, cz)
    lots.add(cx - 17, cz - 17, cx + 17, cz + 17)
    for i, ang in enumerate((30, 100, 160, 210, 330)):
        sx, sz = cx + round(math.cos(math.radians(ang)) * 11), cz + round(math.sin(math.radians(ang)) * 11)
        rot = [2, 3, 0, 1][int(((ang + 45) % 360) // 90)]
        houses.stall(c, sx, gy, sz, rot, 900 + i)
    for ang in range(0, 360, 45):
        houses.lamp_post(c, cx + round(math.cos(math.radians(ang + 22)) * 15), gy, cz + round(math.sin(math.radians(ang + 22)) * 15))
    c.sign(cx + 2, gy + 1, cz + 3, ["Riverwatch", "Starting Lands", "niv. 1-10"], "minecraft:spruce_sign[rotation=8,waterlogged=false]")
    report["lieux"].append(("Place de Riverwatch", cx, gy, cz))
    # ---------------- tour de guet
    tx, tz = TOWER
    ty = g(tx, tz)
    top = houses.watchtower(c, tx, ty, tz, 77)
    lots.add(tx - 7, tz - 7, tx + 7, tz + 7)
    report["lieux"].append(("Tour de guet", tx, ty, tz))
    # ---------------- auberge (grande maison) face a la place
    ix, iz = INN
    houses.house(c, ix, g(ix, iz) + 0, iz, 0, 4242, roof="azur", big=True, sign=["Auberge", "du Gue d'Azur"])
    W, D, _ = houses.house_size(4242, True)
    lots.add(*footprint(ix, iz, 0, W, D))
    # ---------------- chapelle d'Aeloria (marbre, toit pourpre, cristaux)
    chapel(c, CHAPEL[0], g(*CHAPEL), CHAPEL[1])
    lots.add(CHAPEL[0] - 8, CHAPEL[1] - 12, CHAPEL[0] + 8, CHAPEL[1] + 12)
    report["lieux"].append(("Chapelle", CHAPEL[0], g(*CHAPEL), CHAPEL[1]))
    # ---------------- pont de pierre
    bridge(c, BRIDGE, w, h)
    # ---------------- maisons le long des rues
    seed = 1000
    roofs = ["azur", "azur", "azur", "sylve", "pourpre"]
    for pts, width in STREETS[:2] + STREETS[3:]:
        line = spline(pts, 1.0)
        acc = 0.0
        last = None
        for i in range(1, len(line)):
            (ax, az), (bx, bz) = line[i - 1], line[i]
            seg = math.hypot(bx - ax, bz - az)
            acc += seg
            if acc < 12 or seg == 0:
                continue
            acc = 0.0
            tx_, tz_ = (bx - ax) / seg, (bz - az) / seg
            if math.hypot(bx - cx, bz - cz) > 95:
                continue
            for side in (-1, 1):
                nx, nz = -tz_ * side, tx_ * side
                seed += 1
                rng = random.Random(seed)
                W, D, _ = houses.house_size(seed)
                off = width + 3 + rng.randint(0, 2)
                fx, fz = round(bx + nx * off), round(bz + nz * off)
                # facade tournee vers la rue (direction -n)
                dx_, dz_ = -nx, -nz
                if abs(dx_) > abs(dz_):
                    rot = 1 if dx_ > 0 else 3
                else:
                    rot = 2 if dz_ > 0 else 0
                fp = footprint(fx, fz, rot, W, D)
                if not lots.free(*fp):
                    continue
                cells = [(x, z) for x in range(fp[0], fp[2] + 1, 2) for z in range(fp[1], fp[3] + 1, 2)]
                if any(wet(x, z) for x, z in cells) or any(math.hypot(x - cx, z - cz) > 105 for x, z in cells):
                    continue
                if any(road[z - c.z0, x - c.x0] for x, z in cells if 0 <= x - c.x0 < c.n and 0 <= z - c.z0 < c.n
                       and not (abs(x - fx) <= W // 2 + 1 and abs(z - fz) <= 1)):
                    continue
                hs = [g(x, z) for x, z in cells]
                if max(hs) - min(hs) > 5:
                    continue
                base = int(round(np.median(hs)))
                houses.house(c, fx, base, fz, rot, seed, roof=rng.choice(roofs))
                lots.add(*fp)
                report["maisons"] += 1
    # ---------------- lanternes le long des rues
    for pts, width in STREETS:
        line = spline(pts, 1.0)
        for i in range(0, len(line), 14):
            x, z = line[i]
            if math.hypot(x - cx, z - cz) > 110 or math.hypot(x - cx, z - cz) < 18:
                continue
            for side in (-1, 1):
                if i + 1 < len(line):
                    (ax, az), (bx, bz) = line[i], line[i + 1]
                    L = max(1e-6, math.hypot(bx - ax, bz - az))
                    px, pz = round(x - (bz - az) / L * (width + 1.5) * side), round(z + (bx - ax) / L * (width + 1.5) * side)
                    gg = g(px, pz)
                    if gg is not None and c.is_air(px, gg + 1, pz) and not wet(px, pz) and lots.free(px, pz, px, pz, 0):
                        houses.lamp_post(c, px, gg, pz)
                        break
    # ---------------- quais
    houses.dock(c, 374, 282, 386, 290, int(w[286 - c.z0, 380 - c.x0]) + 1 if w[286 - c.z0, 380 - c.x0] > -900 else g(380, 286) + 1)
    # ---------------- champs autour du village
    for i, (fx, fz, fw, fd, ax) in enumerate(((228, 198, 9, 12, True), (214, 246, 8, 8, False), (236, 330, 12, 7, True),
                                               (338, 352, 8, 10, False), (205, 300, 7, 9, True))):
        if lots.free(fx - fw, fz - fd, fx + fw, fz + fd, 1):
            houses.field(c, fx, fz, fw, fd, g, ax, 50 + i)
            lots.add(fx - fw, fz - fd, fx + fw, fz + fd)
            report["lieux"].append((f"Champ {i + 1}", fx, g(fx, fz), fz))
    # ---------------- emplacements PNJ (panneaux)
    for name, x, z in NPC_SLOTS:
        gg = g(x, z)
        if gg is None:
            continue
        y = gg + 1
        while not c.is_air(x, y, z) and y < gg + 12:
            y += 1
        report.setdefault("pnj", []).append((name, x, y, z))
    return lots, report


def chapel(c, cx, ground, cz):
    """Petite chapelle : nef en marbre, contreforts, toit pourpre, rosace de cristal, clocher."""
    from gen.build import Frame
    F = Frame(c, cx, ground, cz - 11, 0)
    W, D = 7, 18
    u0, u1 = -W // 2 - 1, W // 2 + 1
    F.fill(u0 - 1, -6, 0, u1 + 1, 0, D, "minecraft:stone_bricks")
    F.fill(u0 + 1, 1, 1, u1 - 1, 12, D - 1, "minecraft:air")
    F.fill(u0 + 1, 0, 1, u1 - 1, 0, D - 1, "mmorpg:marbre_poli")
    for y in range(1, 8):
        for v in range(0, D + 1):
            for u in (u0, u1):
                F.set(u, y, v, "mmorpg:marbre" if y < 7 else "mmorpg:or_ouvrage" if v % 4 == 0 else "mmorpg:marbre_poli")
        for u in range(u0, u1 + 1):
            for v in (0, D):
                F.set(u, y, v, "mmorpg:marbre")
    for v in range(3, D - 1, 4):
        for u in (u0, u1):
            for y in (2, 3, 4, 5):
                F.set(u, y, v, "minecraft:purple_stained_glass_pane[east=false,north=false,south=false,waterlogged=false,west=false]")
        for u, f in ((u0 - 1, "east"), (u1 + 1, "west")):
            for y in range(1, 5):
                F.set(u, y, v - 1, "mmorpg:marbre")
            F.set(u, 5, v - 1, houses.st("mmorpg:marbre_stairs", f))
    # rosace et portail
    for y, us in ((4, (-1, 0, 1)), (5, (-2, -1, 0, 1, 2)), (6, (-1, 0, 1))):
        for u in us:
            F.set(u, y, 0, "mmorpg:cristal_arcane" if (u == 0 and y == 5) else "minecraft:purple_stained_glass")
    F.set(0, 1, 0, "minecraft:air")
    F.set(0, 2, 0, "minecraft:air")
    F.set(0, 3, 0, houses.st("mmorpg:marbre_stairs", "south", "top"))
    F.set(-1, 1, -1, "mmorpg:colonne_marbre[axis=y]")
    F.set(1, 1, -1, "mmorpg:colonne_marbre[axis=y]")
    F.set(-1, 2, -1, "mmorpg:colonne_marbre[axis=y]")
    F.set(1, 2, -1, "mmorpg:colonne_marbre[axis=y]")
    F.set(-1, 3, -1, houses.lantern(False))
    F.set(1, 3, -1, houses.lantern(False))
    # toit
    for k in range(0, 6):
        for v in range(-1, D + 2):
            F.set(u0 - 1 + k, 8 + k, v, houses.st("mmorpg:tuile_pourpre_stairs", "east"))
            F.set(u1 + 1 - k, 8 + k, v, houses.st("mmorpg:tuile_pourpre_stairs", "west"))
        for v in (0, D):
            for u in range(u0 + k, u1 - k + 1):
                F.set(u, 8 + k - 1, v, "mmorpg:marbre")
    for v in range(-1, D + 2):
        F.set(0, 13, v, houses.slab("mmorpg:tuile_pourpre_slab"))
    # clocher a l'arriere
    for y in range(8, 20):
        for u in (-2, 2):
            for v in (D - 3, D + 1):
                F.set(u, y, v, "mmorpg:marbre" if y < 17 else "mmorpg:or_ouvrage")
    F.set(0, 17, D - 1, "minecraft:bell[attachment=ceiling,facing=north,powered=false]")
    F.fill(-2, 18, D - 3, 2, 18, D + 1, "mmorpg:marbre_poli")
    for k in range(0, 4):
        F.fill(-2 + k, 19 + k, D - 3 + k, 2 - k, 19 + k, D + 1 - k, "mmorpg:tuile_pourpre")
    F.set(0, 23, D - 1, "mmorpg:cristal_arcane")
    # autel
    F.fill(-1, 1, D - 3, 1, 1, D - 3, "mmorpg:marbre_dore")
    F.set(0, 2, D - 3, "mmorpg:cristal_azur")
    for v in range(4, D - 5, 2):
        F.set(-2, 1, v, houses.st("minecraft:spruce_stairs", "south"))
        F.set(2, 1, v, houses.st("minecraft:spruce_stairs", "south"))


def bridge(c, ends, w, h):
    """Pont de pierre en dos d'ane avec parapets et lanternes."""
    (x1, z1), (x2, z2) = ends
    L = x2 - x1
    wl = max(int(w[z1 - c.z0, x] ) for x in range(x1, x2 + 1) if 0 <= x - c.x0 < c.n)
    gl = max(int(h[z1 - c.z0, x1 - c.x0]), int(h[z1 - c.z0, x2 - c.x0 - 1]) if x2 - c.x0 - 1 < c.n else 0)
    base = max(wl + 3, gl)
    for i, x in enumerate(range(x1, x2 + 1)):
        t = i / max(1, L)
        y = base + round(3 * math.sin(math.pi * t))
        for dz in range(-3, 4):
            z = z1 + dz
            edge = abs(dz) == 3
            c.set(x, y, z, "minecraft:stone_bricks" if not edge else "minecraft:mossy_stone_bricks")
            c.set(x, y - 1, z, "minecraft:stone_brick_stairs[facing=north,half=top,shape=straight,waterlogged=false]" if dz == -3 else
                  "minecraft:stone_brick_stairs[facing=south,half=top,shape=straight,waterlogged=false]" if dz == 3 else "minecraft:stone_bricks")
            for yy in range(y + 1, y + 4):
                if not edge:
                    c.set(x, yy, z, "minecraft:air")
            if edge:
                c.set(x, y + 1, z, "minecraft:stone_brick_wall[east=none,north=none,south=none,up=true,waterlogged=false,west=none]")
            elif dz == 0 or abs(dz) == 1:
                c.set(x, y, z, "minecraft:polished_andesite" if dz == 0 else "minecraft:stone_bricks")
        if i % 11 == 0:
            for dz in (-3, 3):
                c.set(x, y + 1, z1 + dz, "minecraft:stone_bricks")
                c.set(x, y + 2, z1 + dz, houses.lantern(False))
        if i % 17 == 8:   # piles
            for dz in range(-3, 4):
                for yy in range(y - 12, y - 1):
                    if c.get(x, yy, z1 + dz).startswith(("minecraft:water", "minecraft:air", "minecraft:sand", "minecraft:gravel", "minecraft:clay")):
                        c.set(x, yy, z1 + dz, "minecraft:stone_bricks")
