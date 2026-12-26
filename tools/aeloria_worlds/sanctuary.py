"""Phase 4 : Aeloria Sanctuary, spawn principal (500 x 500, X/Z -250..249), monde independant.

python sanctuary.py DOSSIER_MONDE   ecrit les 4 fichiers de region (r.-1.-1, r.0.-1, r.-1.0, r.0.0) du monde.
Implantation : plan.SANCTUARY (une seule source). Toutes les constructions sont rejouees pour chaque tuile (decoupage).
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
from gen import connect, houses, states  # noqa: E402
from gen.canvas import Canvas, Y0, H  # noqa: E402
from gen.noise import fbm, rand01, ridged  # noqa: E402
from gen.shapes import (box, curtain, dome, gable, hip, lantern, pane, pick, round_tower, slab, stairs,  # noqa: E402
                        wall_post)
from gen import vegetation  # noqa: E402

M = "mmorpg:"
G = 70                      # sol de la ville
CASTLE_G = 82               # plateau du chateau
ZONES = {k: (x, z, hx, hz) for k, _, x, z, hx, hz in plan.SANCTUARY}
STONE = [(M + "roche_celeste", 6), ("minecraft:stone_bricks", 3), ("minecraft:cracked_stone_bricks", 1)]
DARK = [("minecraft:deepslate_bricks", 5), ("minecraft:deepslate_tiles", 2), ("minecraft:polished_deepslate", 1)]
PURPLE_GLASS = pane("minecraft:purple_stained_glass_pane")
BLUE_GLASS = pane("minecraft:blue_stained_glass_pane")
REGION_GLASS = {"START": "lime", "GOBLIN": "brown", "ACID": "yellow", "BONE": "white", "IGNIS": "red",
                "FROST": "light_blue", "VOID": "purple", "CROWN": "gray", "CINDER": "orange"}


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
    hm = 62 * (1 - np.exp(-r / 22))
    t = hm / 6
    f = t - np.floor(t)
    e = np.clip((f - 0.55) / 0.45, 0, 1)
    terr = (np.floor(t) + e * e * (3 - 2 * e)) * 6          # gradins : corniches herbeuses et falaises
    h = h + terr + ridged(X, Z, 30, 3, 4) * np.minimum(r, 24) * 0.45 + fbm(X, Z, 14, 2, 8) * np.minimum(r, 10) * 0.3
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


# ---------------------------------------------------------------- chateau
def castle(c):
    x0, z0, hx, hz = ZONES["chateau"]
    if not touches(c, x0 - hx - 12, z0 - hz - 12, x0 + hx + 12, z0 + hz + 12):
        return
    rng = random.Random(1)
    g = CASTLE_G
    X1, X2, Z1, Z2 = x0 - hx + 3, x0 + hx - 3, z0 - hz + 3, z0 + hz - 3
    # mur de soutenement du plateau (falaise maconnee)
    for x in range(x0 - hx - 2, x0 + hx + 3):
        for z in (z0 - hz - 2, z0 + hz + 2):
            for y in range(G - 8, g + 1):
                c.set(x, y, z, pick(rng, STONE if y > G + 3 else DARK))
    for z in range(z0 - hz - 2, z0 + hz + 3):
        for x in (x0 - hx - 2, x0 + hx + 2):
            for y in range(G - 8, g + 1):
                c.set(x, y, z, pick(rng, STONE if y > G + 3 else DARK))
    # cour interieure dallee
    for x in range(X1, X2 + 1):
        for z in range(Z1, Z2 + 1):
            c.set(x, g, z, pick(rng, [(M + "marbre_poli", 3), ("minecraft:polished_andesite", 2), (M + "roche_celeste", 1)]))
            for y in range(g + 1, g + 6):
                c.set(x, y, z, "minecraft:air")
    # courtines
    wall = STONE
    curtain(c, X1, Z1, X2, Z1, g, 18, 5, wall, "minecraft:deepslate_bricks", 2)
    curtain(c, X1, Z1, X1, Z2, g, 18, 5, wall, "minecraft:deepslate_bricks", 3)
    curtain(c, X2, Z1, X2, Z2, g, 18, 5, wall, "minecraft:deepslate_bricks", 4)
    curtain(c, X1, Z2, x0 - 14, Z2, g, 18, 5, wall, "minecraft:deepslate_bricks", 5)
    curtain(c, x0 + 14, Z2, X2, Z2, g, 18, 5, wall, "minecraft:deepslate_bricks", 6)
    roof = M + "tuile_pourpre"
    trim = "minecraft:deepslate_bricks"
    for i, (tx, tz) in enumerate(((X1, Z1), (X2, Z1), (X1, Z2), (X2, Z2))):
        round_tower(c, tx, g, tz, 8, 32, STONE, roof, trim, PURPLE_GLASS, 10 + i, crystal=M + "cristal_arcane")
    for i, (tx, tz) in enumerate(((x0, Z1), (X1, (Z1 + Z2) // 2), (X2, (Z1 + Z2) // 2))):
        round_tower(c, tx, g, tz, 6, 26, STONE, roof, trim, PURPLE_GLASS, 20 + i, crystal=M + "cristal_azur")
    # chatelet : deux tours, passage voute, herse levee
    for i, tx in enumerate((x0 - 11, x0 + 11)):
        round_tower(c, tx, g, Z2, 7, 30, STONE, roof, trim, PURPLE_GLASS, 30 + i, crystal=M + "cristal_arcane")
    for x in range(x0 - 6, x0 + 7):
        for z in range(Z2 - 4, Z2 + 5):
            for y in range(1, 26):
                inside = abs(x - x0) <= 3 and y <= 10 - max(0, abs(x - x0) - 1)
                c.set(x, g + y, z, "minecraft:air" if inside else pick(rng, STONE) if y < 24 else trim)
            c.set(x, g, z, M + "dalle_runique" if abs(x - x0) <= 1 else "minecraft:polished_andesite")
        c.set(x, g + 11, Z2 + 5, "minecraft:iron_bars[east=true,north=false,south=false,waterlogged=false,west=true]")
    for x in range(x0 - 7, x0 + 8):
        c.set(x, g + 25, Z2 + 5, stairs("minecraft:deepslate_brick_stairs", "north", "top"))
        c.set(x, g + 26, Z2 + 5, wall_post("minecraft:deepslate_brick_wall") if x % 2 == 0 else "minecraft:air")
    for x in (x0 - 4, x0 + 4):
        for y in range(12, 22):
            c.set(x, g + y, Z2 + 5, "minecraft:purple_wool")       # banniere
        c.set(x, g + 22, Z2 + 5, M + "or_ouvrage")
    # pont sur les douves jusqu'a l'esplanade
    for z in range(Z2 + 5, Z2 + 16):
        for x in range(x0 - 5, x0 + 6):
            yy = g - round((z - (Z2 + 5)) * (g - G) / 11)
            c.set(x, yy, z, M + "roche_celeste" if abs(x - x0) == 5 else "minecraft:polished_andesite")
            for y in range(G - 6, yy):
                c.set(x, y, z, pick(rng, STONE))
            if abs(x - x0) == 5:
                c.set(x, yy + 1, z, wall_post("minecraft:stone_brick_wall"))
    # donjon (corps de logis)
    kx1, kx2, kz1, kz2 = x0 - 36, x0 + 36, z0 - 42, z0 + 14
    KH = 30
    for y in range(1, KH + 1):
        for x in range(kx1, kx2 + 1):
            for z in range(kz1, kz2 + 1):
                edge = x in (kx1, kx2) or z in (kz1, kz2)
                if not edge:
                    c.set(x, g + y, z, "minecraft:air" if y % 10 else M + "marbre_poli")
                    continue
                b = pick(rng, STONE)
                if y % 10 == 0 or y == 1:
                    b = trim
                along = x if z in (kz1, kz2) else z
                if along % 6 in (2, 3) and 3 <= y % 10 <= 8:
                    b = PURPLE_GLASS if y % 10 < 8 else M + "or_ouvrage"
                c.set(x, g + y, z, b)
    for x in range(kx1, kx2 + 1, 6):           # contreforts
        for z, f in ((kz1 - 1, "north"), (kz2 + 1, "south")):
            for y in range(1, KH - 2):
                c.set(x, g + y, z, pick(rng, DARK))
            c.set(x, g + KH - 2, z, stairs("minecraft:deepslate_brick_stairs", "south" if f == "north" else "north"))
    hip(c, kx1, kz1, kx2, kz2, g + KH + 1, roof, M + "marbre_poli")
    for i, (tx, tz) in enumerate(((kx1, kz1), (kx2, kz1), (kx1, kz2), (kx2, kz2))):
        round_tower(c, tx, g, tz, 5, 44, STONE, roof, trim, PURPLE_GLASS, 40 + i, crystal=M + "cristal_azur", base_down=2)
    # grande fleche centrale
    round_tower(c, x0, g, (kz1 + kz2) // 2 - 6, 9, 68, [(M + "roche_celeste", 5), ("minecraft:deepslate_bricks", 2)],
                roof, M + "or_ouvrage", PURPLE_GLASS, 50, crystal=M + "cristal_arcane", base_down=2)
    # portail du donjon et perron
    for x in range(x0 - 5, x0 + 6):
        for y in range(1, 12):
            if abs(x - x0) <= 3 and y <= 9 - max(0, abs(x - x0) - 2):
                c.set(x, g + y, kz2, "minecraft:air")
        for k in range(1, 6):
            c.set(x, g + 1 - 1, kz2 + k, M + "marbre_poli")
    for x in (x0 - 5, x0 + 5):
        for y in range(1, 12):
            c.set(x, g + y, kz2 + 1, M + "colonne_marbre[axis=y]")
        c.set(x, g + 12, kz2 + 1, M + "or_ouvrage")
        c.set(x, g + 13, kz2 + 1, M + "cristal_arcane")
    c.set(x0, g + 10, kz2 + 1, M + "or_ouvrage")
    # salle du trone (emplacement) : tapis, trone, cristaux
    for z in range(kz1 + 4, kz2):
        for x in range(x0 - 2, x0 + 3):
            c.set(x, g + 1, z, "minecraft:purple_carpet")
    c.set(x0, g + 1, kz1 + 3, M + "marbre_dore")
    c.set(x0, g + 2, kz1 + 3, stairs(M + "or_ouvrage_stairs", "north"))
    for x in range(kx1 + 4, kx2 - 3, 8):
        for z in (kz1 + 3, kz2 - 3):
            for y in range(1, 10):
                c.set(x, g + y, z, M + "colonne_marbre[axis=y]")
            c.set(x, g + 10, z, M + "cristal_azur")
    # jardins de la cour
    for gx in (x0 - 52, x0 + 52):
        for x in range(gx - 10, gx + 11):
            for z in range(z0 - 30, z0 + 10):
                if abs(x - gx) in (10,) or z in (z0 - 30, z0 + 9):
                    c.set(x, g + 1, z, "minecraft:azalea_leaves[distance=1,persistent=true,waterlogged=false]")
                elif (x + z) % 5 == 0:
                    c.set(x, g, z, "minecraft:grass_block[snowy=false]")
                    c.set(x, g + 1, z, rng.choice(["minecraft:allium", "minecraft:lilac[half=lower]", "minecraft:cornflower"]))
                    if "lilac" in c.get(x, g + 1, z):
                        c.set(x, g + 2, z, "minecraft:lilac[half=upper]")
                else:
                    c.set(x, g, z, "minecraft:grass_block[snowy=false]")
        vegetation.oak(c, gx, g + 1, z0 - 10, random.Random(gx), "cherry", big=True)
    return True


# ---------------------------------------------------------------- statue monumentale
def statue(c, cx, cz, base_y=G, height_scale=1):
    if not touches(c, cx - 12, cz - 12, cx + 12, cz + 12):
        return
    # socle a gradins
    for k, (r, b) in enumerate(((7, "minecraft:polished_deepslate"), (6, M + "marbre_poli"), (5, M + "marbre"), (4, M + "marbre"))):
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                c.set(cx + dx, base_y + k, cz + dz, b)
                if max(abs(dx), abs(dz)) == r and k == 3:
                    c.set(cx + dx, base_y + k, cz + dz, M + "or_ouvrage")
    y0 = base_y + 4
    body, armor, cape = M + "roche_celeste", M + "or_ouvrage", "minecraft:purple_wool"
    def blk(x1, y1, z1, x2, y2, z2, b):
        for x in range(x1, x2 + 1):
            for y in range(y1, y2 + 1):
                for z in range(z1, z2 + 1):
                    c.set(cx + x, y0 + y, cz + z, b)
    blk(-3, 0, -1, -1, 8, 1, body)          # jambes
    blk(1, 0, -1, 3, 8, 1, body)
    blk(-3, 0, -2, 3, 1, 2, armor)          # bottes
    blk(-4, 9, -2, 4, 18, 2, body)          # torse
    blk(-4, 13, -2, 4, 14, 2, armor)        # ceinture/plastron
    blk(-4, 17, -2, 4, 18, 2, armor)
    blk(-3, 9, -3, 3, 19, -3, cape)           # cape (dos, cote nord)
    blk(-4, 2, -3, 4, 8, -3, cape)
    blk(-7, 10, -1, -5, 18, 1, body)        # bras gauche le long du corps
    blk(-7, 17, -2, -5, 19, 2, armor)
    blk(5, 15, -1, 7, 18, 1, body)          # bras droit leve
    blk(5, 19, -1, 7, 25, 1, body)
    blk(5, 17, -2, 7, 19, 2, armor)
    blk(-2, 19, -2, 2, 23, 2, body)         # tete
    blk(-2, 22, -2, 2, 24, 2, armor)        # casque
    blk(-1, 25, 0, 1, 25, 0, armor)
    for y in range(26, 40):                  # epee de cristal levee
        c.set(cx + 6, y0 + y, cz, M + "cristal_azur")
    blk(4, 26, 0, 8, 26, 0, armor)          # garde
    c.set(cx + 6, y0 + 40, cz, M + "cristal_arcane")
    c.sign(cx, base_y + 1, cz + 8, ["Le Gardien", "d'Aeloria"], "minecraft:dark_oak_sign[rotation=0,waterlogged=false]")


# ---------------------------------------------------------------- place principale
def plaza(c, rng):
    x0, z0, hx, hz = ZONES["place"]
    if not touches(c, x0 - hx, z0 - hz, x0 + hx, z0 + hz):
        return
    for x in range(x0 - hx, x0 + hx + 1):
        for z in range(z0 - hz, z0 + hz + 1):
            d = math.hypot(x - x0, z - z0)
            ring = int(d) % 6
            b = [M + "marbre_poli", "minecraft:polished_andesite", M + "roche_celeste", "minecraft:polished_andesite",
                 M + "marbre_poli", M + "pierre_azur"][ring]
            if abs(x - x0) <= 2 or abs(z - z0) <= 2:
                b = M + "marbre_poli"
            if 17.5 <= d < 18.5:
                b = M + "dalle_runique"
            c.set(x, G, z, b)
            for y in range(G + 1, G + 8):
                c.set(x, y, z, "minecraft:air")
    # fontaine monumentale
    for dx in range(-10, 11):
        for dz in range(-10, 11):
            d = math.hypot(dx, dz)
            if d <= 10.3:
                x, z = x0 + dx, z0 + dz
                if d > 9.2:
                    c.set(x, G + 1, z, M + "marbre_poli")
                    c.set(x, G + 2, z, slab(M + "marbre_poli_slab"))
                else:
                    c.set(x, G, z, M + "pierre_azur")
                    c.set(x, G + 1, z, "minecraft:water[level=0]")
                    c.set(x, G - 1, z, M + "pierre_azur")
    for y in range(1, 9):
        r = 2 if y < 5 else 1
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                c.set(x0 + dx, G + y, z0 + dz, M + "marbre" if y not in (4, 8) else M + "or_ouvrage")
    for dx in range(-4, 5):
        for dz in range(-4, 5):
            if 3.5 < math.hypot(dx, dz) <= 4.5:
                c.set(x0 + dx, G + 5, z0 + dz, M + "marbre_poli_slab[type=bottom,waterlogged=false]")
            elif math.hypot(dx, dz) <= 3.5 and math.hypot(dx, dz) > 1.5:
                c.set(x0 + dx, G + 5, z0 + dz, "minecraft:water[level=0]")
                c.set(x0 + dx, G + 4, z0 + dz, M + "marbre")
    c.set(x0, G + 9, z0, M + "cristal_arcane")
    c.set(x0, G + 10, z0, M + "cristal_arcane")
    # obelisques de cristal aux angles, bancs, lampadaires, arbres en bacs
    for sx in (-1, 1):
        for sz in (-1, 1):
            ox, oz = x0 + sx * (hx - 8), z0 + sz * (hz - 8)
            for y in range(1, 11):
                r = 1 if y < 9 else 0
                for dx in range(-r, r + 1):
                    for dz in range(-r, r + 1):
                        c.set(ox + dx, G + y, oz + dz, M + "roche_celeste" if y < 9 else M + "or_ouvrage")
            c.set(ox, G + 11, oz, M + "cristal_azur")
            for k in range(-3, 4):
                if abs(k) > 1:
                    c.set(ox + k, G + 1, oz - sz * 4, stairs("minecraft:dark_oak_stairs", "north" if sz < 0 else "south"))
            tx, tz = x0 + sx * 27, z0 + sz * 22
            for dx in range(-1, 2):
                for dz in range(-1, 2):
                    c.set(tx + dx, G + 1, tz + dz, M + "marbre_poli" if (dx or dz) else "minecraft:grass_block[snowy=false]")
            vegetation.oak(c, tx, G + 2, tz, random.Random(tx * 7 + tz), "cherry")
    for ang in range(0, 360, 30):
        lamp(c, x0 + round(math.cos(math.radians(ang)) * 24), G, z0 + round(math.sin(math.radians(ang)) * 24))
    c.sign(x0, G + 1, z0 + 12, ["Aeloria Sanctuary", "Grande Place"], "minecraft:dark_oak_sign[rotation=0,waterlogged=false]")


# ---------------------------------------------------------------- avenues
def streets(c, rng):
    mats = [(M + "roche_celeste", 3), ("minecraft:polished_andesite", 2), ("minecraft:stone_bricks", 2), ("minecraft:cobblestone", 1)]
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
                c.set(x, G, z, M + "marbre_poli" if (axis == "z" and abs(u) <= 1) else pick(rng, mats))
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


# ---------------------------------------------------------------- marche, residences (maisons du generateur de village)
def district(c, zone, roofs, seed, big_every=0, hall=False):
    """Quartier en ilots : rues est-ouest tous les 34 blocs, rue nord-sud au centre, maisons serrees des deux cotes."""
    x0, z0, hx, hz = ZONES[zone]
    if not touches(c, x0 - hx - 12, z0 - hz - 12, x0 + hx + 12, z0 + hz + 12):
        return 0
    rng = random.Random(seed)
    mats = [("minecraft:cobblestone", 2), ("minecraft:stone_bricks", 2), ("minecraft:andesite", 1), (M + "roche_celeste", 1)]
    X1, X2, Z1, Z2 = x0 - hx, x0 + hx, z0 - hz, z0 + hz
    rows = [z for z in range(z0 - 34 * 3, z0 + 34 * 3 + 1, 34) if Z1 + 12 <= z <= Z2 - 12]
    excl = [(x0 - 18, z0 - 13, x0 + 18, z0 + 13)] if hall else []
    for x in range(X1, X2 + 1):
        for z in range(Z1, Z2 + 1):
            c.set(x, G, z, "minecraft:grass_block[snowy=false]")
            st = any(abs(z - r) <= 2 for r in rows) or abs(x - x0) <= 2
            if st:
                c.set(x, G, z, pick(rng, mats))
            for y in range(G + 1, G + 4):
                if not c.is_air(x, y, z) and not c.get(x, y, z).startswith("minecraft:water"):
                    c.set(x, y, z, "minecraft:air")
    if hall:
        market_hall(c, x0, z0)
    n = 0
    s = 0
    for r in rows:
        for side in (-1, 1):
            cur = X1 + 2
            while cur < X2 - 4:
                s += 1
                seed2 = seed + 37 * s
                big = bool(big_every) and s % big_every == 0
                W, D, _ = houses.house_size(seed2, big)
                fx = cur + W // 2 + 1
                if abs(fx - x0) < W // 2 + 4:          # rue nord-sud
                    cur = x0 + 4
                    continue
                if fx + W // 2 + 1 > X2 - 1:
                    break
                fz = r + side * 3
                rot = 0 if side > 0 else 2
                zb = (fz, fz + D) if side > 0 else (fz - D, fz)
                box_ = (fx - W // 2 - 1, zb[0] - 1, fx + W // 2 + 1, zb[1] + 1)
                if zb[0] < Z1 + 1 or zb[1] > Z2 - 1 or any(not (box_[2] < e[0] or box_[0] > e[2] or box_[3] < e[1] or box_[1] > e[3]) for e in excl):
                    cur += 4
                    continue
                houses.house(c, fx, G, fz, rot, seed2, roof=rng.choice(roofs), big=big)
                n += 1
                if rng.random() < 0.4 and fx + W // 2 + 4 < X2:
                    lamp(c, fx + W // 2 + 2, G, r + side * 3, soul=False)
                cur = fx + W // 2 + 2 + rng.choice((1, 2, 3))
    return n


def market_hall(c, x0, z0):
    """Halle couverte : piliers de bois ancien, grand toit ecarlate, etals sous la halle."""
    x1, x2, z1, z2 = x0 - 14, x0 + 14, z0 - 9, z0 + 9
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            c.set(x, G, z, M + "pierre_solaire" if (x + z) % 2 else "minecraft:smooth_sandstone")
            for y in range(G + 1, G + 9):
                c.set(x, y, z, "minecraft:air")
    for x in range(x1, x2 + 1, 4):
        for z in (z1, z2):
            for y in range(G + 1, G + 8):
                c.set(x, y, z, M + "bois_ancien")
            c.set(x, G + 8, z, M + "or_ouvrage")
    for z in range(z1, z2 + 1, 6):
        for x in (x1, x2):
            for y in range(G + 1, G + 8):
                c.set(x, y, z, M + "bois_ancien")
    for x in range(x1, x2 + 1):
        for z in (z1, z2):
            c.set(x, G + 8, z, "minecraft:dark_oak_planks")
    gable(c, x1, z1, x2, z2, G + 9, M + "tuile_ecarlate", "minecraft:dark_oak_planks", along_x=True)
    for i, (sx, sz) in enumerate(((x0 - 8, z0 - 3), (x0, z0 - 3), (x0 + 8, z0 - 3), (x0 - 8, z0 + 4), (x0 + 8, z0 + 4))):
        houses.stall(c, sx, G, sz, 0 if i < 3 else 2, 700 + i)
    for x in (x0 - 10, x0 + 10):
        c.set(x, G + 7, z0, lantern(False, True))
    c.sign(x0, G + 1, z1 - 1, ["Quartier marchand", "Halle d'Aeloria"], "minecraft:dark_oak_sign[rotation=8,waterlogged=false]")


# ---------------------------------------------------------------- guilde des aventuriers
def guild(c, rng):
    x0, z0, hx, hz = ZONES["guilde"]
    if not touches(c, x0 - hx - 8, z0 - hz - 8, x0 + hx + 8, z0 + hz + 8):
        return
    # batiment principal (cote nord de la zone), facade vers le sud (cour d'entrainement)
    bx1, bx2, bz1, bz2 = x0 - 26, x0 + 26, z0 - hz, z0 - hz + 26
    for y in range(-3, 21):
        for x in range(bx1, bx2 + 1):
            for z in range(bz1, bz2 + 1):
                edge = x in (bx1, bx2) or z in (bz1, bz2)
                if y <= 0:
                    c.set(x, G + y, z, "minecraft:stone_bricks" if edge else "minecraft:dark_oak_planks")
                elif edge:
                    b = pick(rng, STONE) if y < 8 else (M + "bois_ancien" if (x % 5 == 0 or z % 5 == 0 or y in (8, 20)) else "minecraft:white_terracotta")
                    along = x if z in (bz1, bz2) else z
                    if along % 5 in (2, 3) and y % 6 in (2, 3, 4):
                        b = BLUE_GLASS
                    c.set(x, G + y, z, b)
                else:
                    c.set(x, G + y, z, "minecraft:air" if y not in (10,) else "minecraft:dark_oak_planks")
    gable(c, bx1, bz1, bx2, bz2, G + 21, M + "tuile_azur", M + "bois_ancien", along_x=True)
    round_tower(c, bx2, G, bz1, 6, 34, STONE, M + "tuile_azur", "minecraft:deepslate_bricks", BLUE_GLASS, 61, crystal=M + "cristal_azur")
    round_tower(c, bx1, G, bz1, 5, 28, STONE, M + "tuile_azur", "minecraft:deepslate_bricks", BLUE_GLASS, 62)
    # entree monumentale au sud
    for x in range(x0 - 4, x0 + 5):
        for y in range(1, 9):
            if abs(x - x0) <= 2 and y <= 7 - max(0, abs(x - x0) - 1):
                c.set(x, G + y, bz2, "minecraft:air")
        c.set(x, G, bz2 + 1, "minecraft:stone_bricks")
    for x in (x0 - 4, x0 + 4):
        for y in range(1, 12):
            c.set(x, G + y, bz2 + 1, M + "bois_ancien")
        for y in range(4, 11):
            c.set(x, G + y, bz2 + 2, "minecraft:blue_wool")
        c.set(x, G + 12, bz2 + 1, lantern(True))
    c.sign(x0, G + 9, bz2 + 1, ["Guilde des", "Aventuriers"], "minecraft:dark_oak_wall_sign[facing=south,waterlogged=false]")
    # cour d'entrainement : cibles, bottes de foin, ratelier, palissade
    for x in range(x0 - hx, x0 + hx + 1):
        for z in range(bz2 + 3, z0 + hz + 1):
            v = fbm(np.array(float(x)), np.array(float(z)), 5, 2, 44)
            c.set(x, G, z, "minecraft:dirt_path" if v < -0.25 else ("minecraft:coarse_dirt" if v < 0.2 else "minecraft:gravel"))
            edge = x in (x0 - hx, x0 + hx) or z == z0 + hz
            if edge and not abs(x - x0) <= 3:
                c.set(x, G + 1, z, "minecraft:spruce_fence[east=false,north=false,south=false,waterlogged=false,west=false]")
    for i, tx in enumerate(range(x0 - 20, x0 + 21, 10)):
        c.set(tx, G + 1, z0 + hz - 6, "minecraft:hay_block[axis=y]")
        c.set(tx, G + 2, z0 + hz - 6, "minecraft:target[power=0]")
    for x in range(x0 - 8, x0 + 9, 4):
        c.set(x, G + 1, bz2 + 6, "minecraft:barrel[facing=up,open=false]")
    # cercle de duel au centre de la cour
    rx, rz = x0, (bz2 + z0 + hz) // 2 + 2
    for dx in range(-11, 12):
        for dz in range(-11, 12):
            d = math.hypot(dx, dz)
            if d <= 11.4:
                c.set(rx + dx, G, rz + dz, "minecraft:sand" if d < 10 else M + "roche_celeste")
                if 10.4 <= d and int(math.degrees(math.atan2(dz, dx)) + 360) % 90 > 12:
                    c.set(rx + dx, G + 1, rz + dz, wall_post("minecraft:stone_brick_wall"))
    for k in range(4):
        a = k * math.tau / 4 + math.pi / 4
        lamp(c, rx + round(math.cos(a) * 12), G, rz + round(math.sin(a) * 12), soul=False)
    for sx in (-1, 1):
        for sz in (-1, 1):
            vegetation.oak(c, x0 + sx * (hx - 6), G + 1, z0 + hz - 5 + sz * 0 - (6 if sz < 0 else 0), random.Random(sx * 3 + sz + 90))
    # dortoirs et ateliers des aventuriers autour de la cour
    for i, zz in enumerate((bz2 + 10, bz2 + 30)):
        houses.house(c, x0 - hx + 14, G, zz, 1, 8100 + i, roof="azur", big=True)
        houses.house(c, x0 + hx - 14, G, zz, 3, 8200 + i, roof="azur", big=True)
    # tableau des quetes (emplacement) devant l'entree
    for x in range(x0 - 3, x0 + 4):
        c.set(x, G + 1, bz2 + 9, "minecraft:dark_oak_planks" if abs(x - x0) == 3 else "minecraft:air")
        c.set(x, G + 2, bz2 + 9, "minecraft:dark_oak_planks" if abs(x - x0) == 3 else "minecraft:air")
    c.set(x0, G + 1, bz2 + 9, M + "panneau_quetes[facing=south]")


# ---------------------------------------------------------------- sanctuaire et cercle des portails
def sanctuary_temple(c, rng):
    x0, z0, hx, hz = ZONES["portails"]
    if not touches(c, x0 - hx - 6, z0 - hz - 6, x0 + hx + 6, z0 + hz + 6):
        return
    # dallage du cercle et allee circulaire
    for dx in range(-hx, hx + 1):
        for dz in range(-hz, hz + 1):
            d = math.hypot(dx, dz)
            x, z = x0 + dx, z0 + dz
            if d <= hx:
                if 60 <= d <= 72:
                    c.set(x, G, z, M + "pierre_azur" if int(d) % 3 == 0 else M + "marbre_poli")
                elif d < 22:
                    c.set(x, G, z, M + "dalle_runique" if int(d) % 5 == 0 else M + "marbre_poli")
                elif d < 60 and (abs(dx) < 3 or abs(dz) < 3 or abs(abs(dx) - abs(dz)) < 3):
                    c.set(x, G, z, M + "marbre_poli")
                elif d < 60:
                    c.set(x, G, z, "minecraft:grass_block[snowy=false]")
                    if rand01(np.array(x), np.array(z), 9) < 0.08:
                        c.set(x, G + 1, z, rng.choice(["minecraft:allium", "minecraft:cornflower", "minecraft:lily_of_the_valley"]))
                for y in range(G + 1, G + 4):
                    if c.get(x, y, z).startswith("minecraft:grass") or c.get(x, y, z).startswith("minecraft:tall"):
                        c.set(x, y, z, "minecraft:air")
    # temple rond : colonnade, mur de marbre, dome a nervures d'or
    R = 15
    for dx in range(-R - 3, R + 4):
        for dz in range(-R - 3, R + 4):
            d = math.hypot(dx, dz)
            x, z = x0 + dx, z0 + dz
            if d <= R + 3:
                c.set(x, G + 1, z, M + "marbre_poli")
            if R - 0.7 <= d <= R + 0.3:
                for y in range(2, 16):
                    ang = math.degrees(math.atan2(dz, dx)) % 30
                    b = M + "marbre"
                    if 4 <= y <= 12 and 9 < ang < 21:
                        b = pane("minecraft:purple_stained_glass_pane")
                    if y in (2, 15):
                        b = M + "or_ouvrage"
                    c.set(x, G + y, z, b)
            elif d < R - 0.7:
                for y in range(2, 16):
                    c.set(x, G + y, z, "minecraft:air")
    for k in range(16):
        a = k * math.tau / 16
        x, z = x0 + round(math.cos(a) * (R + 2.5)), z0 + round(math.sin(a) * (R + 2.5))
        for y in range(2, 17):
            c.set(x, G + y, z, M + "colonne_marbre[axis=y]")
        c.set(x, G + 17, z, M + "or_ouvrage")
    for dx in range(-R - 3, R + 4):
        for dz in range(-R - 3, R + 4):
            if math.hypot(dx, dz) <= R + 3:
                c.set(x0 + dx, G + 16, z0 + dz, M + "marbre_poli_slab[type=bottom,waterlogged=false]" if math.hypot(dx, dz) > R else M + "marbre_poli")
    dome(c, x0, G + 16, z0, R, "minecraft:amethyst_block", ribs=M + "or_ouvrage", glass="minecraft:purple_stained_glass")
    for y in range(G + 16 + R, G + 16 + R + 4):
        c.set(x0, y, z0, M + "or_ouvrage")
    c.set(x0, G + 16 + R + 4, z0, M + "cristal_arcane")
    c.set(x0, G + 16 + R + 5, z0, M + "cristal_arcane")
    # entrees (nord vers l'avenue, sud)
    for zz in (z0 - R, z0 + R):
        for x in range(x0 - 2, x0 + 3):
            for y in range(2, 8):
                for zzz in range(zz - 1, zz + 2):
                    c.set(x, G + y, zzz, "minecraft:air")
    # autel central : cristal, dalles runiques
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            if math.hypot(dx, dz) <= 3.3:
                c.set(x0 + dx, G + 2, z0 + dz, M + "marbre_dore" if math.hypot(dx, dz) > 2 else M + "dalle_runique")
    for y in range(3, 7):
        c.set(x0, G + y, z0, M + "cristal_arcane" if y % 2 else M + "cristal_azur")
    for k in range(8):
        a = k * math.tau / 8
        c.set(x0 + round(math.cos(a) * 9), G + 2, z0 + round(math.sin(a) * 9), lantern(True))
    c.sign(x0, G + 2, z0 - R - 4, ["Sanctuaire", "d'Aeloria"], "minecraft:dark_oak_sign[rotation=8,waterlogged=false]")
    # parterres, cerisiers et lampadaires sur la pelouse du cercle
    for k in range(8):
        a = (k + 0.5) * math.tau / 8
        bx, bz = x0 + round(math.cos(a) * 40), z0 + round(math.sin(a) * 40)
        for dx in range(-5, 6):
            for dz in range(-5, 6):
                d = math.hypot(dx, dz)
                if d <= 5.4:
                    c.set(bx + dx, G, bz + dz, M + "marbre_poli" if d > 4.5 else "minecraft:grass_block[snowy=false]")
                    if d <= 4.5:
                        c.set(bx + dx, G + 1, bz + dz, ["minecraft:allium", "minecraft:lily_of_the_valley", "minecraft:cornflower"][(dx * dx + dz * dz) % 3]
                              if d > 2 else "minecraft:air")
        vegetation.oak(c, bx, G + 1, bz, random.Random(k * 13 + 1), "cherry", big=True)
        for r_ in range(26, 58, 8):
            a2 = k * math.tau / 8
            px2, pz2 = x0 + math.cos(a2) * r_, z0 + math.sin(a2) * r_
            lamp(c, round(px2 - math.sin(a2) * 3), G, round(pz2 + math.cos(a2) * 3))
    # portails
    for reg, px, pz in plan.PORTALS:
        portal(c, px, pz, x0, z0, reg)


def portal(c, px, pz, cx, cz, reg):
    """Grande arche brisee orientee vers le centre : piliers, voile de verre a la couleur de la region, obelisques, panneau."""
    ang = math.atan2(pz - cz, px - cx)
    tx, tz = -math.sin(ang), math.cos(ang)            # largeur
    nx, nz = math.cos(ang), math.sin(ang)             # profondeur (vers l'exterieur)
    glass = f"minecraft:{REGION_GLASS[reg]}_stained_glass"
    name = plan.REGIONS[reg][0]
    lv = plan.REGIONS[reg][1]
    W = 4
    def top_of(s):
        return 8 + round(4.6 * math.sqrt(max(0.0, 1 - (abs(s) / 4.8) ** 2)))
    def put(s, t, y, b):
        c.set(round(px + tx * s + nx * t), G + y, round(pz + tz * s + nz * t), b)
    for s2 in range(-18, 19):
        s = s2 / 2
        for t in (-1.0, -0.5, 0.0, 0.5, 1.0):
            # estrade
            for y in (0, 1):
                if abs(s) <= 9 and abs(t) <= 1 or (y == 0 and abs(s) <= 9):
                    put(s, t, y, M + "dalle_runique" if y == 1 and abs(s) <= W else M + "marbre_poli")
            for y in range(2, 20):
                a = abs(s)
                inner = a <= W and y <= top_of(s) + 1
                if a <= W + 2 and y <= (top_of(min(a, W)) + 3 if a <= W else 15):
                    if inner:
                        if abs(t) <= 0.25:
                            put(s, t, y, glass)
                        else:
                            put(s, t, y, "minecraft:air")
                    else:
                        put(s, t, y, M + "or_ouvrage" if (a <= W and y == top_of(min(a, W)) + 3) or y == 15
                            else (M + "roche_celeste" if a <= W + 1 else "minecraft:polished_deepslate"))
    # cle de voute et obelisques lateraux
    put(0, 0, top_of(0) + 4, M + "cristal_arcane")
    put(0, 0, top_of(0) + 5, M + "cristal_arcane")
    for s in (-8, 8):
        for y in range(2, 13):
            put(s, 0, y, M + "roche_celeste" if y < 12 else M + "or_ouvrage")
        put(s, 0, 13, M + "cristal_azur" if reg not in ("IGNIS", "CINDER", "VOID") else M + "cristal_arcane")
        put(s, -1.5, 2, lantern(True))
    x, z = round(px - nx * 3.5 + tx * 5.5), round(pz - nz * 3.5 + tz * 5.5)
    rot = int(round(((math.degrees(math.atan2(-nx, nz))) % 360) / 22.5)) % 16
    c.sign(x, G + 2, z, [f"Portail : {name}", f"niv. {lv}", "(a relier)"], f"minecraft:dark_oak_sign[rotation={(rot + 8) % 16},waterlogged=false]")


# ---------------------------------------------------------------- jardins
def gardens(c, rng):
    """Jardins a la francaise : allees en etoile, parterres fleuris bordes de buis, topiaires, cerisiers, bassin et kiosque."""
    x0, z0, hx, hz = ZONES["jardins"]
    if not touches(c, x0 - hx, z0 - hz, x0 + hx, z0 + hz):
        return
    hedge = "minecraft:azalea_leaves[distance=1,persistent=true,waterlogged=false]"
    box_ = "minecraft:oak_leaves[distance=1,persistent=true,waterlogged=false]"
    flowers = ["minecraft:allium", "minecraft:pink_tulip", "minecraft:white_tulip", "minecraft:cornflower",
               "minecraft:lily_of_the_valley", "minecraft:oxeye_daisy", "minecraft:azure_bluet"]
    def is_path(dx, dz):
        d = math.hypot(dx, dz)
        return (abs(dx) <= 1 or abs(dz) <= 1 or abs(abs(dx) - abs(dz)) <= 1 or abs(d - 30) < 1.6 or abs(d - 52) < 1.6) and d > 4
    for x in range(x0 - hx, x0 + hx + 1):
        for z in range(z0 - hz, z0 + hz + 1):
            dx, dz = x - x0, z - z0
            for y in range(G + 1, G + 4):
                c.set(x, y, z, "minecraft:air")
            c.set(x, G, z, "minecraft:grass_block[snowy=false]")
            if max(abs(dx) - hx, abs(dz) - hz) >= -1 and not (abs(dx) <= 2 or abs(dz) <= 2):
                c.set(x, G + 1, z, hedge)
                c.set(x, G + 2, z, hedge)
                continue
            if is_path(dx, dz):
                c.set(x, G, z, M + "marbre_poli" if (abs(dx) <= 1 or abs(dz) <= 1) else "minecraft:gravel")
                continue
            near = any(is_path(dx + a, dz + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if near:
                c.set(x, G + 1, z, box_)
            else:
                sector = (int((math.degrees(math.atan2(dz, dx)) + 360) // 45) + int(math.hypot(dx, dz) // 30)) % len(flowers)
                v = rand01(np.array(x), np.array(z), 17)
                if v < 0.55:
                    c.set(x, G + 1, z, flowers[sector] if v < 0.45 else flowers[(sector + 3) % len(flowers)])
    # cerisiers sur le cercle de 42, topiaires sur le cercle de 22
    for k in range(12):
        a = (k + 0.5) * math.tau / 12
        tx_, tz_ = x0 + round(math.cos(a) * 41), z0 + round(math.sin(a) * 41)
        if abs(tx_ - x0) < hx - 6 and abs(tz_ - z0) < hz - 6:
            vegetation.oak(c, tx_, G + 1, tz_, random.Random(k * 31 + 5), "cherry", big=k % 3 == 0)
    for k in range(8):
        a = (k + 0.5) * math.tau / 8
        tx_, tz_ = x0 + round(math.cos(a) * 22), z0 + round(math.sin(a) * 22)
        for dy, r in ((1, 1), (2, 1), (3, 0)):
            for ddx in range(-r, r + 1):
                for ddz in range(-r, r + 1):
                    c.set(tx_ + ddx, G + dy, tz_ + ddz, hedge)
        c.set(tx_, G + 4, tz_, hedge)
        lamp(c, x0 + round(math.cos(a) * 30), G, z0 + round(math.sin(a) * 30))
    # bassin rond aux nenuphars et kiosque central
    for dx in range(-11, 12):
        for dz in range(-11, 12):
            d = math.hypot(dx, dz)
            if 4.5 < d <= 11:
                x, z = x0 + dx, z0 + dz
                if d > 10:
                    c.set(x, G + 1, z, M + "marbre_poli_slab[type=bottom,waterlogged=false]")
                    c.set(x, G, z, M + "marbre_poli")
                else:
                    c.set(x, G, z, "minecraft:water[level=0]")
                    c.set(x, G - 1, z, "minecraft:water[level=0]")
                    c.set(x, G - 2, z, "minecraft:clay")
                    c.set(x, G + 1, z, "minecraft:air")
                    if 6 < d < 9.5 and (x * 7 + z * 3) % 9 == 0:
                        c.set(x, G + 1, z, "minecraft:lily_pad")
    for dx in (-1, 0, 1):                                    # passerelle vers le kiosque
        for dz in range(-11, 12):
            if abs(dz) > 4:
                c.set(x0 + dx, G, z0 + dz, M + "marbre_poli")
                c.set(x0 + dx, G + 1, z0 + dz, "minecraft:air")
    for dx in range(-4, 5):
        for dz in range(-4, 5):
            if math.hypot(dx, dz) <= 4.5:
                c.set(x0 + dx, G, z0 + dz, M + "marbre_poli")
                c.set(x0 + dx, G + 1, z0 + dz, M + "marbre_poli" if math.hypot(dx, dz) <= 4.3 else "minecraft:air")
    for k in range(6):
        a = k * math.tau / 6
        x, z = x0 + round(math.cos(a) * 4), z0 + round(math.sin(a) * 4)
        for y in range(2, 7):
            c.set(x, G + y, z, M + "colonne_marbre[axis=y]")
    for k in range(5):
        r = 6 - k
        for dx in range(-6, 7):
            for dz in range(-6, 7):
                d = math.hypot(dx, dz)
                if r - 1.2 < d <= r:
                    c.set(x0 + dx, G + 7 + k, z0 + dz, M + "tuile_azur")
    c.set(x0, G + 12, z0, M + "cristal_azur")
    c.set(x0, G + 6, z0, lantern(True, True))
    c.sign(x0, G + 1, z0 - hz + 3, ["Jardins", "d'Aeloria"], "minecraft:dark_oak_sign[rotation=8,waterlogged=false]")


# ---------------------------------------------------------------- amphitheatre de rassemblement
def amphitheatre(c, rng):
    """Theatre antique : orchestre, gradins en demi-cercle au nord, mur de scene a colonnes au sud, arcade exterieure."""
    x0, z0, hx, hz = ZONES["rassemblement"]
    if not touches(c, x0 - hx, z0 - hz, x0 + hx, z0 + hz):
        return
    cx, cz = x0, z0 + 15
    R0, R1, ROWS = 12, 41, 14
    for dx in range(-R1 - 1, R1 + 2):
        for dz in range(-R1 - 1, 3):
            d = math.hypot(dx, dz)
            x, z = cx + dx, cz + dz
            if d > R1 + 1.5:
                continue
            if d < R0:
                c.set(x, G, z, M + "dalle_runique" if abs(d - 6) < 0.6 else M + "marbre_poli")
                continue
            if d >= R1 - 0.5:                      # arcade exterieure
                ang = math.degrees(math.atan2(-dz, dx))
                for y in range(G - 2, G + ROWS + 4):
                    k = y - G
                    arch = int(ang * R1 * math.pi / 180) % 6
                    opening = (arch in (2, 3, 4) and 1 <= k <= 4) or (arch in (2, 3, 4) and ROWS - 4 <= k <= ROWS - 1 and arch == 3)
                    b = "minecraft:air" if opening else pick(rng, STONE)
                    if k in (5, ROWS):
                        b = M + "marbre_poli"
                    if k == ROWS + 2 and arch % 2:
                        b = "minecraft:air"
                    c.set(x, y, z, b)
                if int(ang) % 15 == 0:
                    c.set(x, G + ROWS + 3, z, lantern(True))
                continue
            row = int((d - R0) / 2)
            if row >= ROWS:
                row = ROWS - 1
            y = G + 1 + row
            for yy in range(G - 2, y):
                c.set(x, yy, z, pick(rng, STONE))
            aisle = int((math.degrees(math.atan2(-dz, dx)) + 1) % 30) < 2
            if aisle:
                c.set(x, y, z, M + "roche_celeste")
            elif (d - R0) % 2 < 1:
                f = ("north" if -dz >= abs(dx) else ("west" if dx < 0 else "east"))
                c.set(x, y, z, stairs("minecraft:stone_brick_stairs", f))
            else:
                c.set(x, y, z, M + "marbre_poli")
            for yy in range(y + 1, y + 4):
                c.set(x, yy, z, "minecraft:air")
    # scene et mur de scene
    for x in range(cx - 18, cx + 19):
        for z in range(cz + 3, cz + 11):
            c.set(x, G + 1, z, "minecraft:dark_oak_planks")
            c.set(x, G, z, pick(rng, STONE))
        for z in range(cz + 11, cz + 14):
            for y in range(1, 16):
                b = pick(rng, STONE) if z == cz + 13 else M + "marbre"
                if z == cz + 11 and (x - cx) % 6 == 0:
                    b = M + "colonne_marbre[axis=y]"
                elif z == cz + 11:
                    b = "minecraft:air" if y < 13 else M + "marbre_poli"
                if z == cz + 12 and abs(x - cx) <= 2 and y <= 6:
                    b = "minecraft:air"
                if y == 15:
                    b = M + "or_ouvrage"
                c.set(x, G + y, z, b)
    for x in range(cx - 15, cx + 16, 6):
        for y in range(5, 12):
            c.set(x + 3, G + y, cz + 12, "minecraft:purple_wool")
    gable(c, cx - 19, cz + 11, cx + 19, cz + 14, G + 16, M + "tuile_pourpre", M + "marbre", along_x=True)
    for k in (-8, 8):
        c.set(cx + k, G + 2, cz + 4, lantern(True))
    c.sign(cx, G + 2, cz + 3, ["Amphitheatre", "de rassemblement"], "minecraft:dark_oak_sign[rotation=8,waterlogged=false]")


# ---------------------------------------------------------------- caserne et ecuries
def barracks(c, rng):
    x0, z0, hx, hz = ZONES["caserne"]
    if not touches(c, x0 - hx, z0 - hz, x0 + hx, z0 + hz):
        return
    for x in range(x0 - hx, x0 + hx + 1):
        for z in range(z0 - hz, z0 + hz + 1):
            v = fbm(np.array(float(x)), np.array(float(z)), 6, 2, 55)
            c.set(x, G, z, "minecraft:gravel" if v < 0 else ("minecraft:coarse_dirt" if v < 0.4 else "minecraft:grass_block[snowy=false]"))
    for i, zz in enumerate((z0 - hz + 2, z0 + hz - 14)):
        x1, x2 = x0 - hx + 4, x0 + hx - 4
        for y in range(1, 9):
            for x in range(x1, x2 + 1):
                for z in range(zz, zz + 12):
                    edge = x in (x1, x2) or z in (zz, zz + 11)
                    if edge:
                        b = pick(rng, STONE) if y < 4 else (M + "bois_ancien" if x % 4 == 0 or y == 8 else "minecraft:spruce_planks")
                        if y in (5, 6) and x % 4 == 2:
                            b = pane()
                        c.set(x, G + y, z, b)
                    else:
                        c.set(x, G + y, z, "minecraft:air")
        gable(c, x1, zz, x2, zz + 11, G + 9, M + "tuile_pourpre", "minecraft:spruce_planks", along_x=True)
        door_z = zz + 11 if i == 0 else zz
        for x in range(x1 + 6, x2, 12):
            c.set(x, G + 1, door_z, "minecraft:air")
            c.set(x, G + 2, door_z, "minecraft:air")
            c.set(x + 1, G + 3, door_z + (1 if i == 0 else -1), lantern(False))
    # enclos et ecurie ouverte
    for x in range(x0 - 20, x0 + 21):
        for z in (z0 - 8, z0 + 8):
            c.set(x, G + 1, z, "minecraft:oak_fence[east=false,north=false,south=false,waterlogged=false,west=false]")
    for z in range(z0 - 8, z0 + 9):
        for x in (x0 - 20, x0 + 20):
            if abs(z - z0) > 1:
                c.set(x, G + 1, z, "minecraft:oak_fence[east=false,north=false,south=false,waterlogged=false,west=false]")
    for x in range(x0 - 18, x0 + 19, 6):
        c.set(x, G + 1, z0 + 6, "minecraft:hay_block[axis=y]")
        c.set(x, G + 1, z0 - 6, "minecraft:water_cauldron[level=3]")
    c.sign(x0, G + 1, z0 - 10, ["Caserne", "et ecuries"], "minecraft:dark_oak_sign[rotation=8,waterlogged=false]")


# ---------------------------------------------------------------- emplacements de services (aucun systeme technique cree)
def npc_slots():
    cx, cz, hx, hz = ZONES["chateau"]
    mx, mz = ZONES["marchand"][:2]
    gx, gz, ghx, ghz = ZONES["guilde"]
    px, pz = ZONES["portails"][:2]
    gb = gz - ghz + 26
    s = [
        ("Souverain d'Aeloria (salle du trone)", cx, CASTLE_G + 1, cz - 42 + 5),
        ("Garde du chatelet", cx + 4, CASTLE_G + 1, cz + hz - 3 + 8),
        ("Banque (suggestion)", 30, G + 1, -30),
        ("Hotel des ventes (suggestion)", -30, G + 1, -30),
        ("Maitre de la guilde", gx, G + 1, gz - ghz + 12),
        ("Tableau des quetes", gx, G + 1, gb + 9),
        ("Instructeur d'entrainement", gx, G + 1, gz + ghz - 10),
        ("Gardien du sanctuaire (autel)", px, G + 2, pz - 5),
        ("Crieur de la grande place", 6, G + 1, 20),
        ("Capitaine de la caserne", ZONES["caserne"][0], G + 1, ZONES["caserne"][1] - 12),
        ("Orateur de l'amphitheatre", ZONES["rassemblement"][0], G + 2, ZONES["rassemblement"][1] + ZONES["rassemblement"][3] - 8),
        ("Jardinier", ZONES["jardins"][0], G + 2, ZONES["jardins"][1] - 6),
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
    rocky = mount & (slope >= 1.1)
    stone, grass, dirt = P("minecraft:stone"), P("minecraft:grass_block[snowy=false]"), P("minecraft:dirt")
    B = c.blocks
    rockmat = np.where(patch < -0.35, P("minecraft:andesite"), np.where(patch < 0.0, stone,
                       np.where(patch < 0.3, P("minecraft:tuff"), np.where(patch < 0.55, P("minecraft:cobblestone"),
                                                                           P("minecraft:mossy_cobblestone")))))
    top = np.where(rocky, rockmat, np.where(mount & (patch > 0.45) & (slope > 0.6), P("minecraft:moss_block"), grass))
    snowy = h > G + 50 + 6 * patch
    top = np.where(snowy, np.where(slope < 2.2, P("minecraft:snow_block"),stone), top)
    soft = (top == grass) | (top == P("minecraft:moss_block"))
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
    # constructions
    streets(c, rng)
    castle(c)
    statue(c, ZONES["statue_n"][0], ZONES["statue_n"][1])
    plaza(c, rng)
    n_market = district(c, "marchand", ["ecarlate", "azur", "ecarlate", "pourpre"], 5000, big_every=5, hall=True)
    n_res = district(c, "residentiel", ["azur", "pourpre", "sylve", "azur"], 6000)
    guild(c, rng)
    sanctuary_temple(c, rng)
    gardens(c, rng)
    amphitheatre(c, rng)
    barracks(c, rng)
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
    connect.fix(c)
    return c, n_market + n_res


def main(world):
    t0 = time.time()
    from anvil import Palette
    pal = Palette()
    region_dir = os.path.join(world, "dimensions", "minecraft", "overworld", "region")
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
    main(sys.argv[1])
