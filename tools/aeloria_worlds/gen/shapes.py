"""Formes architecturales generiques en coordonnees monde : tours rondes, courtines, toitures, domes, arches."""
from __future__ import annotations

import math
import random

M = "mmorpg:"


def stairs(b, f, h="bottom"):
    return f"{b}[facing={f},half={h},shape=straight,waterlogged=false]"


def slab(b, t="bottom"):
    return f"{b}[type={t},waterlogged=false]"


def wall_post(b):
    return f"{b}[east=none,north=none,south=none,up=true,waterlogged=false,west=none]"


def pane(b="minecraft:glass_pane"):
    return f"{b}[east=false,north=false,south=false,waterlogged=false,west=false]"


def lantern(soul=False, hanging=False):
    return f"minecraft:{'soul_' if soul else ''}lantern[hanging={'true' if hanging else 'false'},waterlogged=false]"


def pick(rng, mats):
    """mats : [(etat, poids)]"""
    t = sum(w for _, w in mats)
    r = rng.random() * t
    for s, w in mats:
        r -= w
        if r <= 0:
            return s
    return mats[-1][0]


def round_tower(c, cx, y0, cz, R, H, wall, roof, trim, glass, seed, cone=True, crystal=None, floors=8, base_down=8):
    rng = random.Random(seed)
    for y in range(-base_down, H):
        for dx in range(-R - 1, R + 2):
            for dz in range(-R - 1, R + 2):
                d = math.hypot(dx, dz)
                if d > R + 0.5:
                    continue
                if d >= R - 0.7 or y <= 0:
                    b = pick(rng, wall) if isinstance(wall, list) else wall
                    if y > 0 and y % floors == 0:
                        b = trim
                    c.set(cx + dx, y0 + y, cz + dz, b)
                else:
                    c.set(cx + dx, y0 + y, cz + dz, "minecraft:air" if y % floors else "minecraft:dark_oak_planks")
    # fenetres etroites
    for y in range(4, H - 2, floors):
        for k in range(6):
            a = k * math.tau / 6 + y * 0.3
            x, z = cx + round(math.cos(a) * R), cz + round(math.sin(a) * R)
            c.set(x, y0 + y, z, glass)
            c.set(x, y0 + y + 1, z, glass)
    top = y0 + H
    # couronne en encorbellement + creneaux
    for dx in range(-R - 2, R + 3):
        for dz in range(-R - 2, R + 3):
            d = math.hypot(dx, dz)
            if d <= R + 1.5:
                c.set(cx + dx, top, cz + dz, trim if d > R + 0.5 else "minecraft:dark_oak_planks")
            if R + 0.6 < d <= R + 1.5:
                c.set(cx + dx, top - 1, cz + dz, stairs(trim + "_stairs" if trim.startswith(M) else "minecraft:deepslate_brick_stairs", "north", "top"))
                if not cone and (dx + dz) % 2 == 0:
                    c.set(cx + dx, top + 1, cz + dz, wall_post("minecraft:deepslate_brick_wall"))
    if cone:
        steps = int((R + 2) * 2.2)
        for k in range(steps):
            rr = R + 2 - k * (R + 2) / steps
            for dx in range(-R - 2, R + 3):
                for dz in range(-R - 2, R + 3):
                    d = math.hypot(dx, dz)
                    if rr - 1.2 < d <= rr:
                        c.set(cx + dx, top + 1 + k, cz + dz, roof)
        c.set(cx, top + 1 + steps, cz, M + "or_ouvrage")
        c.set(cx, top + 2 + steps, cz, crystal or (M + "or_ouvrage"))
        c.set(cx, top + 3 + steps, cz, "minecraft:lightning_rod[facing=up,powered=false,waterlogged=false]")
        return top + 3 + steps
    if crystal:
        c.set(cx, top + 1, cz, crystal)
        c.set(cx, top + 2, cz, crystal)
    return top


def curtain(c, x1, z1, x2, z2, y0, H, T, wall, trim, seed, base_down=10):
    """Courtine droite (axe X ou Z) d'epaisseur T, chemin de ronde et merlons."""
    rng = random.Random(seed)
    horiz = z1 == z2
    L = abs(x2 - x1) if horiz else abs(z2 - z1)
    for i in range(L + 1):
        for t in range(-(T // 2), T // 2 + 1):
            x = (min(x1, x2) + i) if horiz else x1 + t
            z = z1 + t if horiz else (min(z1, z2) + i)
            for y in range(-base_down, H):
                b = pick(rng, wall) if isinstance(wall, list) else wall
                if y == H - 1 or y == 1:
                    b = trim
                c.set(x, y0 + y, z, b)
            if abs(t) == T // 2:
                if i % 2 == 0:
                    c.set(x, y0 + H, z, b)
                    c.set(x, y0 + H + 1, z, slab(trim + "_slab") if trim.startswith(M) else slab("minecraft:deepslate_brick_slab"))
            if i % 12 == 6 and abs(t) == T // 2:
                c.set(x, y0 + H - 5, z, "minecraft:air")
                c.set(x, y0 + H - 4, z, "minecraft:air")


def gable(c, x1, z1, x2, z2, y, roof, gable_mat, along_x=True, overhang=1, ridge_slab=True):
    """Toit a deux pans sur le rectangle [x1..x2]x[z1..z2] (faitage parallele a X si along_x)."""
    xa, xb = sorted((x1, x2))
    za, zb = sorted((z1, z2))
    if along_x:
        a, b = za - overhang, zb + overhang
        lo, hi = xa - overhang, xb + overhang
    else:
        a, b = xa - overhang, xb + overhang
        lo, hi = za - overhang, zb + overhang
    k = 0
    while a + k <= b - k:
        yy = y + k
        for s in range(lo, hi + 1):
            if a + k == b - k:
                pts = [(a + k, slab(roof + "_slab"))]
            else:
                pts = [(a + k, stairs(roof + "_stairs", "south" if along_x else "east")),
                       (b - k, stairs(roof + "_stairs", "north" if along_x else "west"))]
            for p, st in pts:
                x, z = (s, p) if along_x else (p, s)
                c.set(x, yy, z, st)
        # pignons
        for p in range(a + k + 1, b - k):
            for s in ((xa, xb) if along_x else (za, zb)):
                x, z = (s, p) if along_x else (p, s)
                c.set(x, yy, z, gable_mat)
        k += 1
    return y + k


def hip(c, x1, z1, x2, z2, y, roof, fill):
    """Toit en croupe (quatre pans) sur le rectangle."""
    xa, xb = sorted((x1, x2))
    za, zb = sorted((z1, z2))
    xa -= 1; xb += 1; za -= 1; zb += 1
    k = 0
    while xa + k <= xb - k and za + k <= zb - k:
        yy = y + k
        for x in range(xa + k, xb - k + 1):
            for z in range(za + k, zb - k + 1):
                edge_n, edge_s = z == za + k, z == zb - k
                edge_w, edge_e = x == xa + k, x == xb - k
                if xa + k == xb - k or za + k == zb - k:
                    c.set(x, yy, z, slab(roof + "_slab"))
                elif edge_n:
                    c.set(x, yy, z, stairs(roof + "_stairs", "south"))
                elif edge_s:
                    c.set(x, yy, z, stairs(roof + "_stairs", "north"))
                elif edge_w:
                    c.set(x, yy, z, stairs(roof + "_stairs", "east"))
                elif edge_e:
                    c.set(x, yy, z, stairs(roof + "_stairs", "west"))
                else:
                    c.set(x, yy, z, fill if k == 0 else "minecraft:air")
        k += 1
    return y + k


def dome(c, cx, y0, cz, R, shell, ribs=None, glass=None, seed=0):
    for dy in range(0, R + 1):
        for dx in range(-R, R + 1):
            for dz in range(-R, R + 1):
                d = math.sqrt(dx * dx + dy * dy + dz * dz)
                if R - 1.0 < d <= R + 0.2:
                    ang = math.degrees(math.atan2(dz, dx)) % 45
                    b = shell
                    if ribs and (ang < 6 or ang > 39):
                        b = ribs
                    elif glass and dy < R * 0.6 and dy > 1:
                        b = glass
                    c.set(cx + dx, y0 + dy, cz + dz, b)
                elif d <= R - 1.0 and dy > 0:
                    c.set(cx + dx, y0 + dy, cz + dz, "minecraft:air")


def box(c, x1, y1, z1, x2, y2, z2, wall, floor=None, hollow=True):
    xa, xb = sorted((x1, x2))
    za, zb = sorted((z1, z2))
    for y in range(y1, y2 + 1):
        for x in range(xa, xb + 1):
            for z in range(za, zb + 1):
                edge = x in (xa, xb) or z in (za, zb)
                if edge or not hollow:
                    c.set(x, y, z, wall)
                elif y == y1 and floor:
                    c.set(x, y, z, floor)
                else:
                    c.set(x, y, z, "minecraft:air")


def arch_portal(c, cx, y0, cz, facing_x, frame, trim, fill, crystal, width=5, height=8):
    """Grande arche de portail ; facing_x : l'ouverture regarde vers +-X (sinon +-Z)."""
    hw = width // 2 + 1
    for s in range(-hw - 1, hw + 2):
        for y in range(0, height + 4):
            x, z = (cx, cz + s) if facing_x else (cx + s, cz)
            inner = abs(s) < hw and y < height - max(0, abs(s) - hw + 3) and y >= 1
            arch_top = y >= height + max(0, abs(s) - 1) // 1 - 0
            if abs(s) >= hw or y == 0 or y >= height - (1 if abs(s) < hw - 1 else 0) + (abs(s) // 2):
                if y <= height + 3 - abs(s) // 2:
                    c.set(x, y0 + y, z, trim if (abs(s) == hw + 1 or y == 0) else frame)
            elif inner:
                c.set(x, y0 + y, z, fill)
    x, z = (cx, cz) if True else (cx, cz)
    c.set(cx, y0 + height + 3, cz, crystal)
    for s in (-hw - 1, hw + 1):
        x, z = (cx, cz + s) if facing_x else (cx + s, cz)
        c.set(x, y0 + height + 2, z, crystal)
