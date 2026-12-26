"""Flore et details de surface propres a chaque region (hors zone de depart, traitee par vegetation.scatter).

Toutes les positions sont tirees d'un bruit en coordonnees absolues : deux tuiles voisines donnent le meme resultat.
"""
from __future__ import annotations

import math
import random

import numpy as np

from gen.noise import fbm, rand01
from gen.terrain import KEYS
from gen.vegetation import LEAF, _blob, boulder, bush, fallen_log, oak, spruce

M = "mmorpg:"


def _pts(mask):
    return zip(*np.nonzero(mask))


def _rng(x, z, s=0):
    return random.Random((x * 73856093) ^ (z * 19349663) ^ s)


# ------------------------------------------------------------------ modeles
def dead_tree(c, x, y, z, rng, log="minecraft:spruce_log"):
    hgt = rng.randint(5, 9)
    for i in range(hgt):
        c.set(x, y + i, z, f"{log}[axis=y]")
    for _ in range(rng.randint(2, 4)):
        a = rng.random() * math.tau
        by = y + rng.randint(hgt // 2, hgt - 1)
        ax = "x" if abs(math.cos(a)) > abs(math.sin(a)) else "z"
        for s in range(1, rng.randint(2, 4)):
            c.set(x + round(math.cos(a) * s), by + s // 2, z + round(math.sin(a) * s), f"{log}[axis={ax}]")


def mangrove(c, x, y, z, rng):
    hgt = rng.randint(6, 9)
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for k in range(3):
            c.set(x + dx * (2 - k // 2), y + k - 1, z + dz * (2 - k // 2), "minecraft:mangrove_roots[waterlogged=false]")
    for i in range(1, hgt):
        c.set(x, y + i, z, "minecraft:mangrove_log[axis=y]")
    _blob(c, x, y + hgt, z, 3, 2, 3, LEAF.format("mangrove"), rng, 0.18)
    for _ in range(5):
        hx, hz = x + rng.randint(-3, 3), z + rng.randint(-3, 3)
        for k in range(rng.randint(1, 3)):
            if c.is_air(hx, y + hgt - 2 - k, hz):
                c.set(hx, y + hgt - 2 - k, hz, "minecraft:vine[east=false,north=true,south=false,up=false,west=false]")


def bone_rib(c, x, y, z, rng):
    """Squelette fossile geant : colonne vertebrale et cotes en arc."""
    L = rng.randint(10, 18)
    axis = rng.choice("xz")
    for i in range(L):
        xx, zz = (x + i, z) if axis == "x" else (x, z + i)
        c.set(xx, y + 1, zz, f"minecraft:bone_block[axis={axis}]")
        if i % 3 == 1 and 2 <= i <= L - 3:
            r = 4 + (2 if L // 3 < i < 2 * L // 3 else 0)
            for s in (-1, 1):
                for k in range(1, r * 2):
                    a = k / (r * 2) * math.pi * 0.85
                    off, up = round(math.sin(a) * r) * s, round((1 - math.cos(a)) * r * 0.9)
                    bx, bz = (xx, zz + off) if axis == "x" else (xx + off, zz)
                    c.set(bx, y + 1 + up, bz, "minecraft:bone_block[axis=y]")


def basalt_pillar(c, x, y, z, rng):
    h = rng.randint(4, 14)
    r = rng.choice((0, 1, 1, 2))
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            if dx * dx + dz * dz <= r * r + 0.5:
                hh = h - (abs(dx) + abs(dz)) * rng.randint(1, 3)
                for k in range(max(1, hh)):
                    c.set(x + dx, y + k, z + dz, "minecraft:basalt[axis=y]" if k < hh - 1 or rng.random() < 0.6 else "minecraft:magma_block")


def ice_spike(c, x, y, z, rng):
    h = rng.randint(8, 22)
    r = 2 if h > 14 else 1
    for k in range(h):
        rr = r * (1 - k / h) + 0.4
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if dx * dx + dz * dz <= rr * rr:
                    c.set(x + dx, y + k, z + dz, "minecraft:packed_ice" if k % 5 else "minecraft:blue_ice")


def chorus(c, x, y, z, rng):
    """Plante de chorus (etats de connexion calcules)."""
    cells = {(0, 0, 0)}
    tips = [(0, 0, 0)]
    for _ in range(rng.randint(4, 9)):
        bx, by, bz = rng.choice(tips)
        if rng.random() < 0.65 or by < 2:
            n = (bx, by + 1, bz)
        else:
            d = rng.choice(((1, 0), (-1, 0), (0, 1), (0, -1)))
            n = (bx + d[0], by, bz + d[1])
        cells.add(n)
        tips.append(n)
    for (bx, by, bz) in cells:
        s = lambda dx, dy, dz: "true" if (bx + dx, by + dy, bz + dz) in cells or (dy == -1 and by == 0 and dx == dz == 0) else "false"
        c.set(x + bx, y + by, z + bz, f"minecraft:chorus_plant[down={s(0, -1, 0)},east={s(1, 0, 0)},north={s(0, 0, -1)},"
                                      f"south={s(0, 0, 1)},up={s(0, 1, 0)},west={s(-1, 0, 0)}]")
    top = max(cells, key=lambda p: p[1])
    c.set(x + top[0], y + top[1] + 1, z + top[2], "minecraft:chorus_flower[age=5]")


def obsidian_spire(c, x, y, z, rng):
    h = rng.randint(10, 26)
    r = 2
    for k in range(-2, h):
        rr = max(0.4, r * (1 - max(k, 0) / h) + 0.3)
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if dx * dx + dz * dz <= rr * rr:
                    c.set(x + dx, y + k, z + dz, "minecraft:obsidian" if (k + dx) % 7 else "minecraft:crying_obsidian")
    c.set(x, y + h, z, "minecraft:end_rod[facing=up]")
    c.set(x, y + h + 1, z, M + "cristal_arcane")


def floating_island(c, x, y, z, rng):
    """Ilot flottant d'end stone : dessous en cone, dessus herbu de chorus/ameythste."""
    R = rng.randint(5, 12)
    depth = R + rng.randint(0, 5)
    for dx in range(-R, R + 1):
        for dz in range(-R, R + 1):
            d = math.hypot(dx, dz) / R
            if d > 1:
                continue
            bottom = round(depth * (1 - d) ** 1.4)
            for k in range(-bottom, 1):
                b = "minecraft:end_stone" if k > -3 else ("minecraft:obsidian" if rng.random() < 0.15 else "minecraft:end_stone")
                c.set(x + dx, y + k, z + dz, b)
            if d > 0.85 and rng.random() < 0.1:
                c.set(x + dx, y - bottom - 1, z + dz, "minecraft:amethyst_cluster[facing=down,waterlogged=false]")
    for _ in range(R // 3 + 1):
        chorus(c, x + rng.randint(-R // 2, R // 2), y + 1, z + rng.randint(-R // 2, R // 2), rng)
    c.set(x, y + 1, z, "minecraft:amethyst_block")
    c.set(x, y + 2, z, "minecraft:amethyst_cluster[facing=up,waterlogged=false]")


def mushroom_giant(c, x, y, z, rng):
    red = rng.random() < 0.5
    hgt = rng.randint(5, 8)
    stem = "minecraft:mushroom_stem[down=false,east=true,north=true,south=true,up=false,west=true]"
    for i in range(hgt):
        c.set(x, y + i, z, stem)
    cap = "minecraft:red_mushroom_block" if red else "minecraft:brown_mushroom_block"
    full = f"{cap}[down=false,east=true,north=true,south=true,up=true,west=true]"
    r = 2 if red else 3
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            if abs(dx) == r and abs(dz) == r:
                continue
            c.set(x + dx, y + hgt, z + dz, full)
            if red and (abs(dx) == r or abs(dz) == r):
                c.set(x + dx, y + hgt - 1, z + dz, full)


# ------------------------------------------------------------------ par region
def scatter(c, T, h, w, forbid, seed=91):
    """Flore et details pour toutes les regions sauf START (deja traitee)."""
    X, Z = T.crop(T.X), T.crop(T.Z)
    reg = T.crop(T.region)
    hh = T.crop(T.height)
    slope = np.maximum(np.abs(np.gradient(hh, axis=0)), np.abs(np.gradient(hh, axis=1)))
    Xi, Zi = X.astype(np.int64), Z.astype(np.int64)
    r = rand01(Xi, Zi, seed)
    r2 = rand01(Xi, Zi, seed + 7)
    dens = np.clip(fbm(X, Z, 180, 3, seed + 3) * 2.1, -1, 1)
    dry = (w < h) & ~forbid
    flat = slope < 1.5
    R = {k: (reg == KEYS.index(k)) for k in KEYS}

    def top(lx, lz):
        return c.x0 + int(lx), int(h[lz, lx]) + 1, c.z0 + int(lz)

    def free(x, y, z):
        return c.is_air(x, y, z) and c.is_air(x, y + 2, z)

    # GOBLIN : foret sombre, champignons geants, fougeres, rochers moussus
    g = R["GOBLIN"] & dry & flat
    for lz, lx in _pts(g & (r < 0.018 + np.clip(dens, 0, 1) * 0.03)):
        x, y, z = top(lx, lz)
        if not free(x, y, z):
            continue
        rng = _rng(x, z, 1)
        k = r2[lz, lx]
        if k < 0.55:
            oak(c, x, y, z, rng, "dark_oak", big=k < 0.25)
        elif k < 0.8:
            oak(c, x, y, z, rng)
        elif k < 0.93:
            spruce(c, x, y, z, rng)
        else:
            mushroom_giant(c, x, y, z, rng)
        c.set(x, y - 1, z, "minecraft:dirt")
    for lz, lx in _pts(g & (r > 0.9992)):
        x, y, z = top(lx, lz)
        boulder(c, x, y - 1, z, _rng(x, z, 2))
    for lz, lx in _pts(g & (r > 0.6) & (r < 0.75)):
        x, y, z = top(lx, lz)
        if c.is_air(x, y, z) and c.get(x, y - 1, z).startswith(("minecraft:grass_block", "minecraft:podzol", "minecraft:moss")):
            v = r2[lz, lx]
            c.set(x, y, z, "minecraft:fern" if v < 0.45 else "minecraft:short_grass" if v < 0.85 else
                  ("minecraft:brown_mushroom" if v < 0.93 else "minecraft:red_mushroom"))

    # ACID : mangroves, saules morts, nenuphars, mousse, champignons
    a = R["ACID"]
    for lz, lx in _pts(a & dry & (r < 0.006)):
        x, y, z = top(lx, lz)
        if free(x, y, z):
            mangrove(c, x, y, z, _rng(x, z, 3))
    for lz, lx in _pts(a & dry & (r > 0.9985)):
        x, y, z = top(lx, lz)
        if free(x, y, z):
            dead_tree(c, x, y, z, _rng(x, z, 4), "minecraft:dark_oak_log")
    wet = a & (w >= h) & (w - h <= 2)
    for lz, lx in _pts(wet & (r < 0.06)):
        x, z = c.x0 + int(lx), c.z0 + int(lz)
        y = int(w[lz, lx]) + 1
        if c.is_air(x, y, z):
            c.set(x, y, z, "minecraft:lily_pad")
    for lz, lx in _pts(a & dry & (r > 0.5) & (r < 0.7)):
        x, y, z = top(lx, lz)
        if c.is_air(x, y, z):
            v = r2[lz, lx]
            c.set(x, y, z, "minecraft:moss_carpet" if v < 0.4 else "minecraft:short_grass" if v < 0.8 else
                  ("minecraft:brown_mushroom" if v < 0.9 else "minecraft:dead_bush"))

    # BONE : arbres morts, fossiles, buissons morts
    b = R["BONE"] & dry & flat
    for lz, lx in _pts(b & (r < 0.0025)):
        x, y, z = top(lx, lz)
        if free(x, y, z):
            dead_tree(c, x, y, z, _rng(x, z, 5), "minecraft:stripped_dark_oak_log" if r2[lz, lx] < 0.5 else "minecraft:spruce_log")
    for lz, lx in _pts(b & (r > 0.99997)):
        x, y, z = top(lx, lz)
        bone_rib(c, x, y - 1, z, _rng(x, z, 6))
    for lz, lx in _pts(b & (r > 0.97) & (r < 0.985)):
        x, y, z = top(lx, lz)
        if c.is_air(x, y, z):
            c.set(x, y, z, "minecraft:dead_bush")

    # IGNIS : piliers de basalte, flaques de lave, cheminees de magma
    i_ = R["IGNIS"] & dry
    for lz, lx in _pts(i_ & (r < 0.0015)):
        x, y, z = top(lx, lz)
        basalt_pillar(c, x, y, z, _rng(x, z, 7))
    pools = i_ & flat & (fbm(X, Z, 24, 2, seed + 11) > 0.38)
    for lz, lx in _pts(pools):
        x, y, z = top(lx, lz)
        c.set(x, y - 1, z, "minecraft:lava[level=0]")
        c.set(x, y - 2, z, "minecraft:magma_block")
    for lz, lx in _pts(i_ & (r > 0.9985)):
        x, y, z = top(lx, lz)
        if c.is_air(x, y, z):
            c.set(x, y, z, "minecraft:fire[age=0,east=false,north=false,south=false,up=false,west=false]")
            c.set(x, y - 1, z, "minecraft:netherrack")

    # FROST : sapins enneiges, pics de glace, couche de neige, eau gelee
    f = R["FROST"]
    for lz, lx in _pts(f & dry & flat & (h < 150) & (r < 0.012 + np.clip(dens, 0, 1) * 0.02)):
        x, y, z = top(lx, lz)
        if free(x, y, z):
            rng = _rng(x, z, 8)
            spruce(c, x, y, z, rng)
            for k in range(3, 14):
                for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (0, 0)):
                    if c.get(x + dx, y + k, z + dz).startswith("minecraft:spruce_leaves") and c.is_air(x + dx, y + k + 1, z + dz):
                        c.set(x + dx, y + k + 1, z + dz, "minecraft:snow[layers=1]")
    for lz, lx in _pts(f & dry & flat & (r > 0.99975)):
        x, y, z = top(lx, lz)
        ice_spike(c, x, y - 1, z, _rng(x, z, 9))
    for lz, lx in _pts(f & (w >= h)):
        x, z = c.x0 + int(lx), c.z0 + int(lz)
        c.set(x, int(w[lz, lx]), z, "minecraft:ice")
    for lz, lx in _pts((f | (R["CROWN"] & (h > 170))) & dry & (slope < 2.2)):
        x, y, z = top(lx, lz)
        if c.is_air(x, y, z):
            c.set(x, y, z, "minecraft:snow[layers=1]")

    # CROWN : sapins clairsemes en altitude moyenne, rochers
    cr = R["CROWN"] & dry & flat
    for lz, lx in _pts(cr & (h < 165) & (r < 0.006)):
        x, y, z = top(lx, lz)
        if free(x, y, z):
            spruce(c, x, y, z, _rng(x, z, 10))
            c.set(x, y - 1, z, "minecraft:podzol[snowy=false]")
    for lz, lx in _pts(cr & (r > 0.9994)):
        x, y, z = top(lx, lz)
        boulder(c, x, y - 1, z, _rng(x, z, 11))

    # CINDER : buissons morts, acacias morts, rochers rouges
    ci = R["CINDER"] & dry & flat
    for lz, lx in _pts(ci & (r < 0.0012)):
        x, y, z = top(lx, lz)
        if free(x, y, z):
            dead_tree(c, x, y, z, _rng(x, z, 12), "minecraft:acacia_log")
    for lz, lx in _pts(ci & (r > 0.985)):
        x, y, z = top(lx, lz)
        if c.is_air(x, y, z):
            c.set(x, y, z, "minecraft:dead_bush")

    # VOID : chorus, fleches d'obsidienne, ilots flottants, amethyste
    v = R["VOID"]
    for lz, lx in _pts(v & dry & flat & (r < 0.004)):
        x, y, z = top(lx, lz)
        if c.is_air(x, y, z):
            chorus(c, x, y, z, _rng(x, z, 13))
    for lz, lx in _pts(v & dry & (r > 0.99965)):
        x, y, z = top(lx, lz)
        obsidian_spire(c, x, y - 1, z, _rng(x, z, 14))
    for lz, lx in _pts(v & dry & (r > 0.995) & (r < 0.996)):
        x, y, z = top(lx, lz)
        if c.is_air(x, y, z):
            c.set(x, y - 1, z, "minecraft:amethyst_block")
            c.set(x, y, z, "minecraft:amethyst_cluster[facing=up,waterlogged=false]")
    # ilots flottants : grille de 96 blocs, un ilot par case avec une probabilite
    gx0, gz0 = c.x0 // 96 - 1, c.z0 // 96 - 1
    for gx in range(gx0, gx0 + c.n // 96 + 3):
        for gz in range(gz0, gz0 + c.n // 96 + 3):
            rng = _rng(gx, gz, 15)
            if rng.random() > 0.55:
                continue
            ix, iz = gx * 96 + rng.randint(10, 86), gz * 96 + rng.randint(10, 86)
            lx, lz = ix - c.x0, iz - c.z0
            # region evaluee sur la colonne si elle est dans la tuile, sinon via la tuile voisine (meme bruit)
            from gen.terrain import warped_index
            if warped_index(np.array([[float(ix)]]), np.array([[float(iz)]]))[0, 0] != KEYS.index("VOID"):
                continue
            base = 66 + 26 + rng.randint(20, 60)
            floating_island(c, ix, base, iz, rng)
