"""Villes, villages et lieux remarquables de The Shattered Realms, avec un style propre a chaque region.

Chaque constructeur est deterministe (graine = cle du lieu) et ecrit en coordonnees absolues : il est rejoue sur
chaque tuile qu'il touche, Canvas.set ignorant ce qui sort de la tuile.
"""
from __future__ import annotations

import math
import random
import zlib

from gen import houses
from gen.shapes import lantern, pane, pick, round_tower, slab, stairs, wall_post
from gen.vegetation import oak

M = "mmorpg:"

STYLES = {
    "START": dict(base=["minecraft:cobblestone", "minecraft:stone_bricks", M + "pierre_solaire"],
                  frame=[M + "bois_ancien", "minecraft:stripped_dark_oak_log[axis=y]"],
                  infill=["minecraft:calcite", M + "marbre", "minecraft:white_terracotta"],
                  floor=["minecraft:spruce_planks", "minecraft:oak_planks"],
                  roofs=["azur", "ecarlate", "pourpre"], wall=[(M + "roche_celeste", 4), ("minecraft:stone_bricks", 3)],
                  trim="minecraft:deepslate_bricks", tower_roof=M + "tuile_azur", crystal=M + "cristal_azur",
                  street=[("minecraft:stone_bricks", 3), ("minecraft:cobblestone", 2), ("minecraft:polished_andesite", 2)],
                  plaza=[M + "marbre_poli", "minecraft:polished_andesite", M + "pierre_azur"], soul=True,
                  glass="minecraft:blue_stained_glass_pane"),
    "GOBLIN": dict(base=["minecraft:mossy_cobblestone", "minecraft:cobblestone"],
                   frame=["minecraft:spruce_log[axis=y]", "minecraft:dark_oak_log[axis=y]"],
                   infill=["minecraft:mud_bricks", "minecraft:packed_mud", "minecraft:spruce_planks"],
                   floor=["minecraft:spruce_planks", "minecraft:coarse_dirt"],
                   roofs=["minecraft:spruce", "minecraft:dark_oak", "sylve"], wall=[("minecraft:spruce_log[axis=y]", 5), ("minecraft:dark_oak_log[axis=y]", 2)],
                   trim="minecraft:spruce_planks", tower_roof="minecraft:dark_oak_planks", crystal="minecraft:campfire[facing=north,lit=true,signal_fire=true,waterlogged=false]",
                   street=[("minecraft:coarse_dirt", 3), ("minecraft:dirt_path", 3), ("minecraft:gravel", 1)],
                   plaza=["minecraft:packed_mud", "minecraft:coarse_dirt", "minecraft:mud_bricks"], soul=False,
                   glass="minecraft:brown_stained_glass_pane", palisade=True),
    "ACID": dict(base=["minecraft:mud_bricks", "minecraft:tuff_bricks"],
                 frame=["minecraft:mangrove_log[axis=y]", "minecraft:stripped_mangrove_log[axis=y]"],
                 infill=["minecraft:packed_mud", "minecraft:green_terracotta", "minecraft:mangrove_planks"],
                 floor=["minecraft:mangrove_planks"], roofs=["minecraft:mangrove", "sylve", "minecraft:mud_brick"],
                 wall=[("minecraft:tuff_bricks", 4), ("minecraft:mud_bricks", 3), ("minecraft:mossy_cobblestone", 1)],
                 trim="minecraft:polished_tuff", tower_roof=M + "tuile_sylve", crystal="minecraft:verdant_froglight[axis=y]",
                 street=[("minecraft:mud_bricks", 2), ("minecraft:packed_mud", 2), ("minecraft:mangrove_planks", 1)],
                 plaza=["minecraft:tuff_bricks", "minecraft:polished_tuff", "minecraft:oxidized_cut_copper"], soul=False,
                 glass="minecraft:lime_stained_glass_pane"),
    "BONE": dict(base=["minecraft:tuff_bricks", "minecraft:polished_basalt[axis=y]"],
                 frame=["minecraft:bone_block[axis=y]", "minecraft:stripped_dark_oak_log[axis=y]"],
                 infill=["minecraft:calcite", "minecraft:smooth_basalt", "minecraft:gray_terracotta"],
                 floor=["minecraft:dark_oak_planks", "minecraft:polished_deepslate"], roofs=["minecraft:deepslate_tile", "minecraft:polished_blackstone_brick"],
                 wall=[("minecraft:deepslate_bricks", 4), ("minecraft:cracked_deepslate_bricks", 2), ("minecraft:tuff_bricks", 2)],
                 trim="minecraft:bone_block[axis=y]", tower_roof="minecraft:deepslate_tiles", crystal="minecraft:soul_campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]",
                 street=[("minecraft:deepslate_bricks", 2), ("minecraft:cobbled_deepslate", 2), ("minecraft:gravel", 1)],
                 plaza=["minecraft:polished_deepslate", "minecraft:deepslate_tiles", "minecraft:bone_block[axis=y]"], soul=True,
                 glass="minecraft:white_stained_glass_pane"),
    "IGNIS": dict(base=["minecraft:blackstone", "minecraft:polished_blackstone_bricks"],
                  frame=["minecraft:basalt[axis=y]", "minecraft:crimson_stem[axis=y]"],
                  infill=["minecraft:nether_bricks", "minecraft:red_nether_bricks", "minecraft:polished_blackstone"],
                  floor=["minecraft:crimson_planks", "minecraft:polished_blackstone"], roofs=["ecarlate", "minecraft:nether_brick", "minecraft:red_nether_brick"],
                  wall=[("minecraft:polished_blackstone_bricks", 4), ("minecraft:cracked_polished_blackstone_bricks", 2), ("minecraft:blackstone", 2)],
                  trim="minecraft:gilded_blackstone", tower_roof=M + "tuile_ecarlate", crystal=M + "cristal_ambre",
                  street=[("minecraft:polished_blackstone", 2), ("minecraft:blackstone", 2), ("minecraft:basalt[axis=y]", 1)],
                  plaza=["minecraft:polished_blackstone_bricks", "minecraft:magma_block", "minecraft:gilded_blackstone"], soul=False,
                  glass="minecraft:red_stained_glass_pane"),
    "FROST": dict(base=["minecraft:stone_bricks", "minecraft:packed_ice"],
                  frame=["minecraft:stripped_spruce_log[axis=y]", "minecraft:spruce_log[axis=y]"],
                  infill=["minecraft:white_terracotta", "minecraft:calcite", "minecraft:light_blue_terracotta"],
                  floor=["minecraft:spruce_planks"], roofs=["givre", "minecraft:spruce"],
                  wall=[("minecraft:stone_bricks", 4), ("minecraft:packed_ice", 2), ("minecraft:polished_diorite", 1)],
                  trim="minecraft:blue_ice", tower_roof=M + "tuile_givre", crystal=M + "cristal_azur",
                  street=[("minecraft:packed_ice", 1), ("minecraft:stone_bricks", 3), ("minecraft:snow_block", 1)],
                  plaza=["minecraft:polished_diorite", "minecraft:packed_ice", "minecraft:blue_ice"], soul=True,
                  glass="minecraft:light_blue_stained_glass_pane"),
    "VOID": dict(base=["minecraft:purpur_block", "minecraft:end_stone_bricks"],
                 frame=["minecraft:purpur_pillar[axis=y]", "minecraft:obsidian"],
                 infill=["minecraft:end_stone_bricks", "minecraft:purple_terracotta", "minecraft:amethyst_block"],
                 floor=["minecraft:purpur_block"], roofs=["pourpre", "minecraft:purpur"],
                 wall=[("minecraft:end_stone_bricks", 4), ("minecraft:purpur_block", 2), ("minecraft:obsidian", 1)],
                 trim="minecraft:crying_obsidian", tower_roof=M + "tuile_pourpre", crystal=M + "cristal_arcane",
                 street=[("minecraft:end_stone_bricks", 3), ("minecraft:purpur_block", 1), ("minecraft:obsidian", 1)],
                 plaza=["minecraft:purpur_block", M + "dalle_runique", "minecraft:end_stone_bricks"], soul=True,
                 glass="minecraft:purple_stained_glass_pane"),
    "CROWN": None, "CINDER": dict(base=["minecraft:red_sandstone", "minecraft:smooth_red_sandstone"],
                                  frame=["minecraft:stripped_acacia_log[axis=y]", "minecraft:acacia_log[axis=y]"],
                                  infill=["minecraft:terracotta", "minecraft:orange_terracotta", "minecraft:smooth_red_sandstone"],
                                  floor=["minecraft:acacia_planks"], roofs=["minecraft:red_sandstone", "minecraft:acacia", "ecarlate"],
                                  wall=[("minecraft:red_sandstone", 4), ("minecraft:cut_red_sandstone", 2)],
                                  trim="minecraft:chiseled_red_sandstone", tower_roof=M + "tuile_ecarlate", crystal=M + "cristal_ambre",
                                  street=[("minecraft:red_sandstone", 2), ("minecraft:red_sand", 2), ("minecraft:terracotta", 1)],
                                  plaza=["minecraft:smooth_red_sandstone", "minecraft:cut_red_sandstone", "minecraft:terracotta"], soul=False,
                                  glass="minecraft:orange_stained_glass_pane"),
}
STYLES["CROWN"] = STYLES["START"]


class Lots:
    def __init__(self):
        self.rects = []

    def free(self, r):
        return all(r[2] < a[0] or r[0] > a[2] or r[3] < a[1] or r[1] > a[3] for a in self.rects)

    def add(self, r):
        self.rects.append(r)


def footprint(fx, fz, rot, W, D):
    u0, u1, v0, v1 = -(W // 2) - 1, W // 2 + 1, -2, D + 1
    pts = []
    for u, v in ((u0, v0), (u1, v0), (u0, v1), (u1, v1)):
        pts.append({0: (fx + u, fz + v), 1: (fx - v, fz + u), 2: (fx - u, fz - v), 3: (fx + v, fz - u)}[rot])
    xs, zs = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(zs), max(xs), max(zs)


def lamp(c, x, y, z, soul):
    for k in range(1, 4):
        c.set(x, y + k, z, "minecraft:dark_oak_fence[east=false,north=false,south=false,waterlogged=false,west=false]" if k < 3
              else wall_post("minecraft:polished_blackstone_brick_wall"))
    c.set(x, y + 4, z, lantern(soul))


def clear(c, x, z, g, up=10):
    for y in range(g + 1, g + up):
        c.set(x, y, z, "minecraft:air")


# ------------------------------------------------------------------ elements
def circular_wall(c, cx, cz, R, g, st, rng, gates=4, H=11, towers=8):
    """Enceinte circulaire : courtine epaisse, merlons, tours rondes, portes aux points cardinaux."""
    n = int(R * math.tau)
    gate_ang = [k * math.tau / gates for k in range(gates)]
    for i in range(n):
        a = i / n * math.tau
        if min(abs((a - ga + math.pi) % math.tau - math.pi) for ga in gate_ang) * R < 4:
            continue
        for t in (-1, 0, 1):
            x, z = cx + round(math.cos(a) * (R + t)), cz + round(math.sin(a) * (R + t))
            for y in range(-6, H):
                b = st["trim"] if y in (1, H - 1) else pick(rng, st["wall"])
                c.set(x, g + y, z, b)
            if t == 1 and i % 2 == 0:
                c.set(x, g + H, z, pick(rng, st["wall"]))
        if st.get("palisade"):
            x, z = cx + round(math.cos(a) * (R + 1)), cz + round(math.sin(a) * (R + 1))
            c.set(x, g + H, z, "minecraft:spruce_fence[east=false,north=false,south=false,waterlogged=false,west=false]")
    for k in range(towers):
        a = (k + 0.5) * math.tau / towers
        round_tower(c, cx + round(math.cos(a) * R), g, cz + round(math.sin(a) * R), 4, H + 7, st["wall"], st["tower_roof"],
                    st["trim"] if not st["trim"].endswith("]") else "minecraft:stone_bricks", pane(st["glass"]), rng.randint(0, 999),
                    crystal=None if st.get("palisade") else st["crystal"], base_down=6)
    for ga in gate_ang:
        for s in (-1, 1):
            a = ga + s * 5.5 / R
            round_tower(c, cx + round(math.cos(a) * R), g, cz + round(math.sin(a) * R), 3, H + 10, st["wall"], st["tower_roof"],
                        "minecraft:stone_bricks", pane(st["glass"]), rng.randint(0, 999), crystal=None, base_down=6)
        # linteau au-dessus de la porte
        for w in range(-4, 5):
            px, pz = -math.sin(ga), math.cos(ga)
            for t in (-1, 0, 1):
                x = cx + round(math.cos(ga) * (R + t) + px * w)
                z = cz + round(math.sin(ga) * (R + t) + pz * w)
                for y in range(7, H):
                    c.set(x, g + y, z, pick(rng, st["wall"]))


def plaza(c, cx, cz, r, g, st, rng):
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            d = math.hypot(dx, dz)
            if d <= r + 0.4:
                x, z = cx + dx, cz + dz
                for y in range(g - 4, g):
                    c.set(x, y, z, "minecraft:stone")
                c.set(x, g, z, st["plaza"][int(d) % 3] if d > 3 else st["plaza"][0])
                clear(c, x, z, g)


def fountain(c, cx, cz, g, st):
    for dx in range(-4, 5):
        for dz in range(-4, 5):
            d = math.hypot(dx, dz)
            if d <= 4.4:
                if d > 3.4:
                    c.set(cx + dx, g + 1, cz + dz, st["plaza"][0])
                else:
                    c.set(cx + dx, g, cz + dz, "minecraft:water[level=0]")
    for y in range(1, 4):
        c.set(cx, g + y, cz, st["plaza"][0])
    c.set(cx, g + 4, cz, st["crystal"])


def street(c, pts, width, g_of, st, rng, lots=None):
    """Rue droite par segments : dallage, degagement, lots reserves."""
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        L = max(1, int(math.hypot(bx - ax, bz - az)))
        for i in range(L + 1):
            t = i / L
            x0, z0 = ax + (bx - ax) * t, az + (bz - az) * t
            for wx in range(-width, width + 1):
                for wz in range(-width, width + 1):
                    if wx * wx + wz * wz > width * width + 0.5:
                        continue
                    x, z = round(x0 + wx), round(z0 + wz)
                    g = g_of(x, z)
                    if g is None:
                        continue
                    c.set(x, g, z, pick(rng, st["street"]))
                    clear(c, x, z, g, 6)


def house_row(c, lots, pts, side_off, g, st, seed, rmax_center=None, big_every=6):
    """Maisons alignees le long d'une rue (des deux cotes), facade vers la rue."""
    rng = random.Random(seed)
    n = 0
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, bz - az)
        if L < 8:
            continue
        ux, uz = (bx - ax) / L, (bz - az) / L
        for side in (-1, 1):
            nx, nz = -uz * side, ux * side                 # normale vers le lot
            # orientation de la facade : elle regarde la rue (sens -n)
            if abs(nx) > abs(nz):
                rot = 3 if nx > 0 else 1
            else:
                rot = 0 if nz > 0 else 2
            s = 6.0
            while s < L - 6:
                k = rng.randint(0, 10 ** 6)
                big = big_every and k % big_every == 0
                W, D, _ = houses.house_size(k, big)
                fx = round(ax + ux * (s + W / 2) + nx * side_off)
                fz = round(az + uz * (s + W / 2) + nz * side_off)
                fp = footprint(fx, fz, rot, W, D)
                if rmax_center and max(math.hypot(fp[0] - rmax_center[0], fp[1] - rmax_center[1]),
                                       math.hypot(fp[2] - rmax_center[0], fp[3] - rmax_center[1]),
                                       math.hypot(fp[0] - rmax_center[0], fp[3] - rmax_center[1]),
                                       math.hypot(fp[2] - rmax_center[0], fp[1] - rmax_center[1])) > rmax_center[2]:
                    s += W + 2
                    continue
                if lots.free(fp):
                    lots.add(fp)
                    houses.house(c, fx, g, fz, rot, k, roof=rng.choice(st["roofs"]), big=big, style=st)
                    n += 1
                s += W + rng.choice((2, 3, 4))
    return n


def keep(c, cx, cz, g, st, rng, R=8, H=38):
    round_tower(c, cx, g, cz, R, H, st["wall"], st["tower_roof"], "minecraft:stone_bricks" if st["trim"].endswith("]") else st["trim"],
                pane(st["glass"]), rng.randint(0, 999), crystal=st["crystal"] if not st.get("palisade") else None, base_down=6)
    # porte du donjon
    for y in range(1, 5):
        for w in (-1, 0, 1):
            c.set(cx + w, g + y, cz + R, "minecraft:air")
            c.set(cx + w, g + y, cz + R - 1, "minecraft:air")


def tent(c, x, z, g, rng):
    wool = rng.choice(["brown", "gray", "green", "red"])
    for dx in range(-3, 4):
        for dz in range(-2, 3):
            hgt = 3 - abs(dz)
            if abs(dx) == 3:
                for y in range(1, hgt + 1):
                    c.set(x + dx, g + y, z + dz, f"minecraft:{wool}_wool" if dz != 0 or dx < 0 else "minecraft:air")
            c.set(x + dx, g + hgt + 1, z + dz, f"minecraft:{wool}_wool" if abs(dz) < 3 else "minecraft:air")
    c.set(x, g + 1, z, "minecraft:campfire[facing=north,lit=false,signal_fire=false,waterlogged=false]" if rng.random() < 0.3 else "minecraft:barrel[facing=up,open=false]")


def graves(c, cx, cz, r, g, rng):
    for dx in range(-r, r + 1, 3):
        for dz in range(-r, r + 1, 4):
            if math.hypot(dx, dz) > r or rng.random() < 0.2:
                continue
            x, z = cx + dx, cz + dz
            c.set(x, g, z, "minecraft:coarse_dirt")
            c.set(x, g, z + 1, "minecraft:podzol[snowy=false]")
            c.set(x, g + 1, z, rng.choice([wall_post("minecraft:cobblestone_wall"), wall_post("minecraft:mossy_stone_brick_wall"),
                                           "minecraft:chiseled_stone_bricks", wall_post("minecraft:deepslate_brick_wall")]))
            if rng.random() < 0.3:
                c.set(x, g + 2, z, "minecraft:candle[candles=1,lit=true,waterlogged=false]")


def tank(c, x, z, g, rng):
    R, H = rng.randint(4, 6), rng.randint(8, 14)
    for y in range(1, H + 1):
        for dx in range(-R, R + 1):
            for dz in range(-R, R + 1):
                d = math.hypot(dx, dz)
                if d <= R + 0.3:
                    edge = d > R - 0.8 or y in (1, H)
                    c.set(x + dx, g + y, z + dz, ("minecraft:oxidized_copper" if y % 4 else "minecraft:weathered_cut_copper")
                          if edge else "minecraft:air")
    for dx in range(-R + 1, R):
        for dz in range(-R + 1, R):
            if math.hypot(dx, dz) < R - 0.8:
                c.set(x + dx, g + 2, z + dz, "minecraft:slime_block" if (dx + dz) % 3 else "minecraft:lime_stained_glass")
    for k in range(3):
        c.set(x + R + 1 + k, g + 3, z, "minecraft:oxidized_cut_copper")
    c.set(x, g + H + 1, z, "minecraft:lightning_rod[facing=up,powered=false,waterlogged=false]")


def chimney(c, x, z, g, rng, H=24):
    for y in range(1, H):
        for dx in range(-1, 2):
            for dz in range(-1, 2):
                c.set(x + dx, g + y, z + dz, "minecraft:bricks" if (dx or dz) else "minecraft:air")
    c.set(x, g + H - 1, z, "minecraft:campfire[facing=north,lit=true,signal_fire=true,waterlogged=false]")


def forge(c, x, z, g, rng):
    for dx in range(-6, 7):
        for dz in range(-4, 5):
            c.set(x + dx, g, z + dz, "minecraft:polished_blackstone_bricks")
            if abs(dx) == 6 or abs(dz) == 4:
                for y in range(1, 6):
                    if not (abs(dx) < 2 and dz == 4):
                        c.set(x + dx, g + y, z + dz, "minecraft:nether_bricks" if y < 5 else "minecraft:polished_blackstone_bricks")
            c.set(x + dx, g + 6, z + dz, "minecraft:nether_brick_slab[type=bottom,waterlogged=false]")
    for dx in range(-4, 5):
        c.set(x + dx, g, z - 2, "minecraft:lava[level=0]")
    for dx in (-3, 0, 3):
        c.set(x + dx, g + 1, z + 1, "minecraft:anvil[facing=north]")
    c.set(x + 4, g + 1, z + 2, "minecraft:blast_furnace[facing=south,lit=true]")
    chimney(c, x - 5, z - 3, g, rng, 16)


def ruins(c, cx, cz, r, g, st, rng):
    for _ in range(14):
        a = rng.random() * math.tau
        d = rng.random() * r
        x, z = cx + round(math.cos(a) * d), cz + round(math.sin(a) * d)
        L = rng.randint(4, 10)
        ax = rng.random() < 0.5
        for i in range(L):
            hx, hz = (x + i, z) if ax else (x, z + i)
            for y in range(1, rng.randint(1, 7)):
                c.set(hx, g + y, hz, rng.choice(["minecraft:mossy_stone_bricks", "minecraft:cracked_stone_bricks", "minecraft:stone_bricks",
                                                 "minecraft:mossy_cobblestone"]))
    for k in range(8):
        a = k * math.tau / 8
        x, z = cx + round(math.cos(a) * r * 0.5), cz + round(math.sin(a) * r * 0.5)
        for y in range(1, rng.randint(3, 10)):
            c.set(x, g + y, z, M + "colonne_marbre[axis=y]")


# ------------------------------------------------------------------ lieux
def town(c, poi, g, region, g_of):
    key, name, kind, reg, cx, cz, R = poi
    st = STYLES[region]
    rng = random.Random(key)
    if not (c.x0 - R - 20 < cx < c.x0 + c.n + R + 20 and c.z0 - R - 20 < cz < c.z0 + c.n + R + 20):
        return 0
    flat = lambda x, z: g
    W = R - 10
    lots = Lots()
    plaza(c, cx, cz, 20, g, st, rng)
    lots.add((cx - 22, cz - 22, cx + 22, cz + 22))
    keep(c, cx, cz - 2, g, st, rng, R=7, H=36 if kind == "ville" else 26)
    for k in range(6):
        a = k * math.tau / 6
        lamp(c, cx + round(math.cos(a) * 16), g, cz + round(math.sin(a) * 16), st["soul"])
    axes = [[(cx + 20, cz), (cx + W + 8, cz)], [(cx - 20, cz), (cx - W - 8, cz)],
            [(cx, cz + 20), (cx, cz + W + 8)], [(cx, cz - 20), (cx, cz - W - 8)]]
    ringr = round(W * 0.58)
    ring = [(cx + round(math.cos(k * math.tau / 32) * ringr), cz + round(math.sin(k * math.tau / 32) * ringr)) for k in range(33)]
    for p in axes:
        street(c, p, 2, flat, st, rng)
    street(c, ring, 2, flat, st, rng)
    for p in axes:
        lots.add((min(p[0][0], p[1][0]) - 3, min(p[0][1], p[1][1]) - 3, max(p[0][0], p[1][0]) + 3, max(p[0][1], p[1][1]) + 3))
    n = 0
    lim = (cx, cz, W - 3)
    for i, p in enumerate(axes):
        n += house_row(c, lots, p, 5, g, st, zlib.crc32(f'{key}{i}'.encode()) & 0xffff, lim)
    n += house_row(c, lots, ring, 5, g, st, zlib.crc32(f'{key}r'.encode()) & 0xffff, lim)
    circular_wall(c, cx, cz, W, g, st, rng)
    # place du marche : etals
    for k in range(5):
        a = (k + 0.5) * math.tau / 5 + 0.3
        houses.stall(c, cx + round(math.cos(a) * 12), g, cz + round(math.sin(a) * 12), k % 4, rng.randint(0, 999))
    fountain(c, cx + 11, cz + 11, g, st) if kind == "ville" else None
    return n


def village(c, poi, g, region, g_of):
    key, name, kind, reg, cx, cz, R = poi
    st = STYLES[region]
    rng = random.Random(key)
    if not (c.x0 - R - 20 < cx < c.x0 + c.n + R + 20 and c.z0 - R - 20 < cz < c.z0 + c.n + R + 20):
        return 0
    flat = lambda x, z: g
    lots = Lots()
    plaza(c, cx, cz, 10, g, st, rng)
    lots.add((cx - 11, cz - 11, cx + 11, cz + 11))
    houses.well(c, cx, g, cz) if region in ("START", "CROWN", "FROST") else fountain(c, cx, cz, g, st)
    n = 0
    spokes = []
    for k in range(5):
        a = k * math.tau / 5 + rng.random() * 0.4
        p = [(cx + round(math.cos(a) * 10), cz + round(math.sin(a) * 10)), (cx + round(math.cos(a) * (R - 6)), cz + round(math.sin(a) * (R - 6)))]
        street(c, p, 1, flat, st, rng)
        spokes.append(p)
        lots.add((min(p[0][0], p[1][0]) - 2, min(p[0][1], p[1][1]) - 2, max(p[0][0], p[1][0]) + 2, max(p[0][1], p[1][1]) + 2))
    special = key
    if special == "cimetiere":
        graves(c, cx, cz, R - 12, g, rng)
        houses.house(c, cx, g, cz - 14, 2, 4242, roof=st["roofs"][0], big=True, style=st)
        return 1
    if special == "camp_militaire" or st.get("palisade"):
        circular_wall(c, cx, cz, R - 6, g, st, rng, gates=2, H=7, towers=4)
        for k in range(8):
            a = (k + 0.3) * math.tau / 8
            tent(c, cx + round(math.cos(a) * (R * 0.5)), cz + round(math.sin(a) * (R * 0.5)), g, rng)
        n += 8
    for i, p in enumerate(spokes):
        n += house_row(c, lots, p, 4, g, st, zlib.crc32(f'{key}{i}'.encode()) & 0xffff, (cx, cz, R - 4), big_every=0)
    if special == "raffinerie":
        for k in range(5):
            a = k * math.tau / 5 + 0.6
            tank(c, cx + round(math.cos(a) * (R * 0.62)), cz + round(math.sin(a) * (R * 0.62)), g, rng)
        chimney(c, cx + 18, cz - 18, g, rng, 30)
    if special == "forge_demoniaque":
        for k in range(3):
            a = k * math.tau / 3 + 0.4
            forge(c, cx + round(math.cos(a) * (R * 0.55)), cz + round(math.sin(a) * (R * 0.55)), g, rng)
    if special in ("forteresse_osseuse", "forteresse_gelee"):
        circular_wall(c, cx, cz, R - 8, g, st, rng, gates=2, H=13, towers=6)
        keep(c, cx, cz - 20, g, st, rng, R=7, H=32)
    return n


def watchtower(c, poi, g, region, g_of):
    houses.watchtower(c, poi[4], g, poi[5], zlib.crc32(poi[0].encode()) & 0xffff)
    return 1


def ruin_site(c, poi, g, region, g_of):
    ruins(c, poi[4], poi[5], poi[6], g, STYLES[region], random.Random(poi[0]))
    return 0


def pass_fort(c, poi, g, region, g_of):
    """Fort de passage : enceinte, donjon, etendards."""
    key, name, kind, reg, cx, cz, R = poi
    st = STYLES["START"] if region == "CROWN" else STYLES["IGNIS"]
    rng = random.Random(key)
    plaza(c, cx, cz, 12, g, st, rng)
    circular_wall(c, cx, cz, R - 12, g, st, rng, gates=2, H=12, towers=6)
    keep(c, cx, cz, g, st, rng, R=8, H=34)
    return 0


def bridge(c, x1, z1, x2, z2, y, st, rng):
    L = max(1, int(math.hypot(x2 - x1, z2 - z1)))
    ux, uz = (x2 - x1) / L, (z2 - z1) / L
    for i in range(L + 1):
        for w in range(-3, 4):
            x = round(x1 + ux * i - uz * w)
            z = round(z1 + uz * i + ux * w)
            c.set(x, y, z, pick(rng, st["street"]) if abs(w) < 3 else pick(rng, st["wall"]))
            for k in range(1, 5):
                c.set(x, y + k, z, "minecraft:air")
            if abs(w) == 3:
                c.set(x, y + 1, z, wall_post("minecraft:stone_brick_wall"))
            c.set(x, y - 1, z, pick(rng, st["wall"]))
        if i % 18 == 9:
            for w in (-4, 4):
                x, z = round(x1 + ux * i - uz * w), round(z1 + uz * i + ux * w)
                for k in range(-40, 1):
                    c.set(x, y + k, z, pick(rng, st["wall"]))
                lamp(c, x, y, z, st["soul"])


BUILDERS = {"ville": town, "village": village}
