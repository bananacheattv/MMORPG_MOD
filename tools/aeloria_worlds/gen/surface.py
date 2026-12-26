"""Pose du terrain dans la tuile : roche, sous-sol, surface, eau, biomes."""
from __future__ import annotations

import numpy as np

from gen.canvas import Y0, H
from gen.noise import fbm, rand01
from gen.terrain import KEYS, SEA

# (surface, sous-sol, surface en pente, fond d'eau) par region
SURF = {
    "START": ("minecraft:grass_block[snowy=false]", "minecraft:dirt", "minecraft:stone", "minecraft:gravel"),
    "GOBLIN": ("minecraft:grass_block[snowy=false]", "minecraft:dirt", "minecraft:andesite", "minecraft:gravel"),
    "ACID": ("minecraft:moss_block", "minecraft:mud", "minecraft:packed_mud", "minecraft:mud"),
    "BONE": ("minecraft:coarse_dirt", "minecraft:dirt", "minecraft:tuff", "minecraft:gravel"),
    "IGNIS": ("minecraft:blackstone", "minecraft:basalt[axis=y]", "minecraft:basalt[axis=y]", "minecraft:magma_block"),
    "FROST": ("minecraft:snow_block", "minecraft:packed_ice", "minecraft:stone", "minecraft:gravel"),
    "VOID": ("minecraft:end_stone", "minecraft:end_stone", "minecraft:obsidian", "minecraft:end_stone"),
    "CROWN": ("minecraft:stone", "minecraft:stone", "minecraft:stone", "minecraft:gravel"),
    "CINDER": ("minecraft:red_sand", "minecraft:red_sandstone", "minecraft:terracotta", "minecraft:gravel"),
}
BIOME = {"START": "minecraft:plains", "GOBLIN": "minecraft:dark_forest", "ACID": "minecraft:swamp",
         "BONE": "minecraft:windswept_gravelly_hills", "IGNIS": "minecraft:basalt_deltas", "FROST": "minecraft:snowy_slopes",
         "VOID": "minecraft:end_highlands", "CROWN": "minecraft:stony_peaks", "CINDER": "minecraft:badlands"}


def lay(canvas, T):
    n = canvas.n
    h = np.rint(T.crop(T.height)).astype(np.int32)
    w = np.rint(T.crop(T.water)).astype(np.int32)
    reg = T.crop(T.region)
    X, Z = T.crop(T.X), T.crop(T.Z)
    slope = np.maximum(np.abs(np.gradient(T.crop(T.height), axis=0)), np.abs(np.gradient(T.crop(T.height), axis=1)))
    river = T.crop(T.river)
    road = T.crop(T.road_mask)
    P = canvas.pal
    top = np.zeros((n, n), np.uint16)
    sub = np.zeros((n, n), np.uint16)
    for i, k in enumerate(KEYS):
        m = reg == i
        if not m.any():
            continue
        s, d, steep, bed = (P(v) for v in SURF[k])
        top[m] = s
        sub[m] = d
        top[m & (slope > 1.6)] = steep
        under = m & (w > h)
        top[under] = bed
    # details de surface
    rnd = rand01(X.astype(np.int64), Z.astype(np.int64), 77)
    start = reg == KEYS.index("START")
    patch = fbm(X, Z, 16, 2, 78)
    forest = fbm(X, Z, 260, 3, 5) * 2.1
    top[start & (patch > 0.4) & (rnd < 0.55) & (slope < 1.2) & (w <= h)] = P("minecraft:coarse_dirt")
    top[start & (forest > 0.3) & (rnd < 0.3) & (w <= h)] = P("minecraft:podzol[snowy=false]")
    top[start & (forest > 0.3) & (rnd > 0.93) & (w <= h)] = P("minecraft:moss_block")
    top[river & (rnd < 0.25)] = P("minecraft:sand")
    top[river & (rnd > 0.85)] = P("minecraft:clay")
    bank = (~river) & (np.abs(h - np.where(T.crop(T.water) > -900, w, -999)) <= 1) & (w > -900)
    top[bank & (rnd < 0.5)] = P("minecraft:sand")
    # routes
    road_top = np.where(rnd < 0.55, P("minecraft:dirt_path"), np.where(rnd < 0.8, P("minecraft:gravel"), P("minecraft:coarse_dirt")))
    top[road & (w <= h)] = road_top[road & (w <= h)]
    stone, deep, bedrock, water = P("minecraft:stone"), P("minecraft:deepslate[axis=y]"), P("minecraft:bedrock"), P("minecraft:water[level=0]")
    B = canvas.blocks
    for ly in range(H):
        y = Y0 + ly
        layer = B[ly]
        if y == Y0:
            layer[:] = bedrock
            continue
        solid = y < h - 3
        layer[solid] = deep if y < 0 else stone
        m = (y >= h - 3) & (y < h)
        layer[m] = sub[m]
        m = y == h
        layer[m] = top[m]
        m = (y > h) & (y <= w)
        layer[m] = water
    # biomes (centre de chaque case 4x4)
    rq = reg[2::4, 2::4]
    riv = river[2::4, 2::4]
    fq = fbm(X[2::4, 2::4], Z[2::4, 2::4], 220, 3, 401)
    for i, k in enumerate(KEYS):
        canvas.biome[rq == i] = canvas.biome_id(BIOME[k])
    s = rq == KEYS.index("START")
    canvas.biome[s & (fq > 0.12)] = canvas.biome_id("minecraft:forest")
    canvas.biome[s & (fq < -0.2)] = canvas.biome_id("minecraft:meadow")
    canvas.biome[riv] = canvas.biome_id("minecraft:river")
    return h, w
