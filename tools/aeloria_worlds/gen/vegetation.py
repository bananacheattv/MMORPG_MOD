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


def boulder(c, x, y, z, rng):
    r = rng.choice((1, 1, 2, 2, 3))
    mats = ["minecraft:stone", "minecraft:andesite", "minecraft:mossy_cobblestone", "minecraft:cobblestone", "minecraft:tuff"]
    for dx in range(-r, r + 1):
        for dy in range(-1, r + 1):
            for dz in range(-r, r + 1):
                if (dx * dx + (dy * 1.4) ** 2 + dz * dz) <= r * r + 0.5 and rng.random() > 0.1:
                    c.set(x + dx, y + dy, z + dz, rng.choice(mats))


def fallen_log(c, x, y, z, rng, wood="oak"):
    L = rng.randint(4, 7)
    axis = rng.choice("xz")
    for i in range(L):
        xx, zz = (x + i, z) if axis == "x" else (x, z + i)
        if c.is_air(xx, y, zz):
            c.set(xx, y, zz, f"minecraft:{wood}_log[axis={axis}]")
            if rng.random() < 0.3 and c.is_air(xx, y + 1, zz):
                c.set(xx, y + 1, zz, rng.choice(["minecraft:moss_carpet", "minecraft:brown_mushroom", "minecraft:red_mushroom"]))


def scatter(c, T, h, w, forbid, region_key="START", seed=5):
    """Bosquets, prairies fleuries, rochers, souches ; forbid : masque [z, x] des zones construites/routes."""
    from gen.terrain import KEYS
    n = c.n
    X, Z = T.crop(T.X), T.crop(T.Z)
    reg = T.crop(T.region)
    slope = np.maximum(np.abs(np.gradient(T.crop(T.height), axis=0)), np.abs(np.gradient(T.crop(T.height), axis=1)))
    forest = np.clip(fbm(X, Z, 260, 3, seed) * 2.1, -1, 1)
    grove = np.clip(fbm(X, Z, 70, 2, seed + 40) * 2.1, -1, 1)
    r = rand01(X.astype(np.int64), Z.astype(np.int64), seed + 9)
    r2 = rand01(X.astype(np.int64), Z.astype(np.int64), seed + 19)
    dry = (w <= h) & ~forbid & (slope < 1.6)
    start = (reg == KEYS.index("START")) & dry
    acid = (reg == KEYS.index("ACID")) & dry
    woods = np.clip((forest - 0.05) / 0.3, 0, 1)
    p_tree = 0.0007 + woods * 0.045 + np.clip(grove - 0.55, 0, 1) * 0.06
    trees = start & (r < p_tree)
    for lz, lx in zip(*np.nonzero(trees)):
        x, z, y = c.x0 + int(lx), c.z0 + int(lz), int(h[lz, lx]) + 1
        rng = random.Random(x * 73856093 ^ z * 19349663)
        if not c.is_air(x, y, z) or not c.is_air(x + 1, y + 2, z) or not c.is_air(x - 1, y + 2, z):
            continue
        kind = r2[lz, lx]
        deep = woods[lz, lx] > 0.6
        if deep and kind < 0.25:
            oak(c, x, y, z, rng, "dark_oak" if kind < 0.08 else "oak", big=True)
        elif kind < 0.5:
            oak(c, x, y, z, rng)
        elif kind < 0.8:
            birch(c, x, y, z, rng)
        else:
            spruce(c, x, y, z, rng)
        c.set(x, y - 1, z, "minecraft:dirt")
    for lz, lx in zip(*np.nonzero(acid & (r < 0.004))):
        x, z, y = c.x0 + int(lx), c.z0 + int(lz), int(h[lz, lx]) + 1
        rng = random.Random(x * 7 ^ z * 13)
        oak(c, x, y, z, rng, "mangrove" if rng.random() < 0.5 else "dark_oak")
    # rochers, souches, buissons
    for lz, lx in zip(*np.nonzero(start & (r > 0.9993))):
        x, z, y = c.x0 + int(lx), c.z0 + int(lz), int(h[lz, lx])
        boulder(c, x, y, z, random.Random(x * 31 + z))
    for lz, lx in zip(*np.nonzero(start & (r2 < 0.0012) & (woods > 0.3))):
        x, z, y = c.x0 + int(lx), c.z0 + int(lz), int(h[lz, lx]) + 1
        fallen_log(c, x, y, z, random.Random(x ^ z * 7), "oak" if (x + z) % 3 else "birch")
    for lz, lx in zip(*np.nonzero(start & (r > 0.9965) & (r <= 0.9993) & ((woods > 0.2) | (r2 > 0.6)))):
        x, z, y = c.x0 + int(lx), c.z0 + int(lz), int(h[lz, lx]) + 1
        if c.is_air(x, y, z):
            bush(c, x, y, z, random.Random(x ^ z * 31), "oak" if (x * z) % 4 else "azalea")
    # sous-bois et prairies
    flower_patch = fbm(X, Z, 28, 2, seed + 3)
    ftype = (np.clip(fbm(X, Z, 55, 1, seed + 4) * 2.1 + 1, 0, 1.999) / 2 * len(FLOWERS)).astype(int)
    for lz, lx in zip(*np.nonzero(start | acid)):
        x, z = c.x0 + int(lx), c.z0 + int(lz)
        y = int(h[lz, lx]) + 1
        if not c.is_air(x, y, z):
            continue
        under = c.get(x, y - 1, z)
        if not under.startswith(("minecraft:grass_block", "minecraft:moss_block", "minecraft:podzol")):
            continue
        rv, rv2 = r[lz, lx], r2[lz, lx]
        wd = woods[lz, lx]
        if wd > 0.4 and rv2 > 0.9:
            c.set(x, y, z, "minecraft:fern" if rv2 < 0.97 else ("minecraft:brown_mushroom" if rv2 < 0.985 else "minecraft:sweet_berry_bush[age=3]"))
        elif flower_patch[lz, lx] > 0.18 and rv2 > 0.82 and wd < 0.3:
            c.set(x, y, z, FLOWERS[ftype[lz, lx]])
        elif rv2 > 0.985:
            c.set(x, y, z, FLOWERS[int(rv * 997) % len(FLOWERS)])
        elif 0.4 < rv < 0.78:
            c.set(x, y, z, "minecraft:short_grass")
        elif 0.78 <= rv < 0.84 and c.is_air(x, y + 1, z):
            c.set(x, y, z, "minecraft:tall_grass[half=lower]")
            c.set(x, y + 1, z, "minecraft:tall_grass[half=upper]")
