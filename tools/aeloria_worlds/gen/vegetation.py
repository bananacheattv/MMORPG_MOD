"""Arbres, buissons, herbes et fleurs (modeles proceduraux, graine par position)."""
from __future__ import annotations

import math
import random

import numpy as np

from gen.noise import fbm, rand01

LEAF = "minecraft:{}_leaves[distance=1,persistent=true,waterlogged=false]"


def _blob(c, cx, cy, cz, rx, ry, rz, leaf, rng, holes=0.12):
    for dx in range(-rx, rx + 1):
        for dy in range(-ry, ry + 1):
            for dz in range(-rz, rz + 1):
                d = (dx / (rx + .5)) ** 2 + (dy / (ry + .5)) ** 2 + (dz / (rz + .5)) ** 2
                if d <= 1 and not (d > 0.6 and rng.random() < holes):
                    if c.is_air(cx + dx, cy + dy, cz + dz):
                        c.set(cx + dx, cy + dy, cz + dz, leaf)


def oak(c, x, y, z, rng, wood="oak", big=False):
    log = f"minecraft:{wood}_log[axis=y]"
    leaf = LEAF.format(wood)
    hgt = rng.randint(6, 8) + (3 if big else 0)
    for i in range(hgt):
        c.set(x, y + i, z, log)
    top = y + hgt
    if big:
        for a in range(rng.randint(3, 5)):
            ang = rng.random() * math.tau
            L = rng.randint(3, 5)
            by = y + hgt - rng.randint(2, 5)
            ex, ez = x, z
            for s in range(1, L + 1):
                ex = x + round(math.cos(ang) * s)
                ez = z + round(math.sin(ang) * s)
                axis = "x" if abs(math.cos(ang)) > abs(math.sin(ang)) else "z"
                c.set(ex, by + s // 2, ez, f"minecraft:{wood}_log[axis={axis}]")
            _blob(c, ex, by + L // 2 + 1, ez, 3, 2, 3, leaf, rng)
        _blob(c, x, top, z, 4, 3, 4, leaf, rng)
    else:
        _blob(c, x, top - 1, z, rng.choice((2, 3)), 2, rng.choice((2, 3)), leaf, rng)
        _blob(c, x, top + 1, z, 1, 1, 1, leaf, rng, 0)


def birch(c, x, y, z, rng):
    hgt = rng.randint(6, 9)
    for i in range(hgt):
        c.set(x, y + i, z, "minecraft:birch_log[axis=y]")
    _blob(c, x, y + hgt - 1, z, 2, 3, 2, LEAF.format("birch"), rng)


def spruce(c, x, y, z, rng):
    hgt = rng.randint(8, 13)
    for i in range(hgt):
        c.set(x, y + i, z, "minecraft:spruce_log[axis=y]")
    leaf = LEAF.format("spruce")
    r = 3
    for i in range(hgt - 1, 2, -1):
        rad = max(0, min(r, (hgt - i) // 2 + (1 if (hgt - i) % 2 else 0)))
        for dx in range(-rad, rad + 1):
            for dz in range(-rad, rad + 1):
                if abs(dx) + abs(dz) <= rad + (0 if rad < 2 else 1) and c.is_air(x + dx, y + i, z + dz):
                    c.set(x + dx, y + i, z + dz, leaf)
    c.set(x, y + hgt, z, leaf)
    c.set(x, y + hgt + 1, z, leaf)


def bush(c, x, y, z, rng, wood="oak"):
    _blob(c, x, y, z, rng.choice((1, 2)), 1, rng.choice((1, 2)), LEAF.format(wood), rng, 0.2)


FLOWERS = ["minecraft:poppy", "minecraft:dandelion", "minecraft:oxeye_daisy", "minecraft:cornflower",
           "minecraft:azure_bluet", "minecraft:allium", "minecraft:lily_of_the_valley"]


def scatter(c, T, h, w, forbid, region_key="START", seed=5):
    """Forets et herbes selon le bruit ; forbid : masque [z, x] des zones construites/routes."""
    from gen.terrain import KEYS
    n = c.n
    X, Z = T.crop(T.X), T.crop(T.Z)
    reg = T.crop(T.region)
    slope = np.maximum(np.abs(np.gradient(T.crop(T.height), axis=0)), np.abs(np.gradient(T.crop(T.height), axis=1)))
    dens = fbm(X, Z, 260, 3, seed) * 2.1 + 0.15 * fbm(X, Z, 50, 2, seed + 1)
    r = rand01(X.astype(np.int64), Z.astype(np.int64), seed + 9)
    r2 = rand01(X.astype(np.int64), Z.astype(np.int64), seed + 19)
    dry = (w <= h) & ~forbid & (slope < 1.5)
    start = (reg == KEYS.index("START")) & dry
    acid = (reg == KEYS.index("ACID")) & dry
    # arbres (grille jitter 1 sur ~ densite)
    p_tree = np.clip((dens - 0.05) * 0.06, 0, 0.05) + 0.0012
    trees = start & (r < p_tree)
    zs, xs = np.nonzero(trees)
    for lz, lx in zip(zs, xs):
        x, z, y = c.x0 + int(lx), c.z0 + int(lz), int(h[lz, lx]) + 1
        rng = random.Random(x * 73856093 ^ z * 19349663)
        if not c.is_air(x, y, z):
            continue
        kind = r2[lz, lx]
        if dens[lz, lx] > 0.55 and kind < 0.35:
            oak(c, x, y, z, rng, "dark_oak" if kind < 0.1 else "oak", big=True)
        elif kind < 0.55:
            oak(c, x, y, z, rng)
        elif kind < 0.85:
            birch(c, x, y, z, rng)
        else:
            spruce(c, x, y, z, rng)
        c.set(x, y - 1, z, "minecraft:dirt")
    acid_trees = acid & (r < 0.004)
    for lz, lx in zip(*np.nonzero(acid_trees)):
        x, z, y = c.x0 + int(lx), c.z0 + int(lz), int(h[lz, lx]) + 1
        rng = random.Random(x * 7 ^ z * 13)
        oak(c, x, y, z, rng, "mangrove" if rng.random() < 0.5 else "dark_oak")
    # buissons, herbes, fleurs
    b = start & (r > 0.995) & (dens > -0.2)
    for lz, lx in zip(*np.nonzero(b)):
        x, z, y = c.x0 + int(lx), c.z0 + int(lz), int(h[lz, lx]) + 1
        if c.is_air(x, y, z):
            bush(c, x, y, z, random.Random(x ^ z * 31))
    grass = (start | acid) & (r > 0.45) & (r < 0.80)
    flowers = start & (r2 > 0.965) & (fbm(X, Z, 70, 2, seed + 3) > 0.05)
    tall = start & (r > 0.80) & (r < 0.86)
    for mask, kind in ((grass, "g"), (flowers, "f"), (tall, "t")):
        for lz, lx in zip(*np.nonzero(mask)):
            x, z, y = c.x0 + int(lx), c.z0 + int(lz), int(h[lz, lx]) + 1
            if not c.is_air(x, y, z):
                continue
            under = c.get(x, y - 1, z)
            if not under.startswith(("minecraft:grass_block", "minecraft:moss_block", "minecraft:podzol", "minecraft:coarse_dirt")):
                continue
            if under.startswith("minecraft:coarse_dirt") and kind != "g":
                continue
            if kind == "g":
                c.set(x, y, z, "minecraft:short_grass")
            elif kind == "f":
                c.set(x, y, z, FLOWERS[int(r[lz, lx] * 1000) % len(FLOWERS)])
            elif c.is_air(x, y + 1, z):
                c.set(x, y, z, "minecraft:tall_grass[half=lower]")
                c.set(x, y + 1, z, "minecraft:tall_grass[half=upper]")
