"""Batiments de village medieval-fantasy (Starting Lands) : maisons a colombages, auberge, tour de guet, chapelle,
puits, etals, quais, champs. Chaque maison est tiree d'une graine : gabarit, materiaux, toiture, details."""
from __future__ import annotations

import math
import random

from gen.build import Frame

M = "mmorpg:"
STAIRS = "[facing={f},half={h},shape=straight,waterlogged=false]"


def st(block, f, h="bottom"):
    return block + STAIRS.format(f=f, h=h)


def slab(block, t="bottom"):
    return f"{block}[type={t},waterlogged=false]"


ROOFS = {"azur": M + "tuile_azur", "sylve": M + "tuile_sylve", "pourpre": M + "tuile_pourpre",
         "ecarlate": M + "tuile_ecarlate", "givre": M + "tuile_givre"}
INFILL = ["minecraft:calcite", M + "marbre", "minecraft:white_terracotta", "minecraft:smooth_sandstone",
          "minecraft:mud_bricks", "minecraft:stripped_birch_wood[axis=y]"]
FRAMES = [M + "bois_ancien", "minecraft:stripped_dark_oak_log[axis=y]", "minecraft:dark_oak_log[axis=y]",
          "minecraft:stripped_spruce_log[axis=y]"]
BASES = ["minecraft:cobblestone", "minecraft:stone_bricks", "minecraft:mossy_cobblestone", M + "pierre_solaire",
         "minecraft:tuff_bricks"]
FLOORS = ["minecraft:spruce_planks", "minecraft:oak_planks", "minecraft:dark_oak_planks"]


def pane(c=None):
    return "minecraft:glass_pane[east=false,north=false,south=false,west=false,waterlogged=false]"


def door(f, half, hinge="left"):
    return f"minecraft:spruce_door[facing={f},half={half},hinge={hinge},open=false,powered=false]"


def lantern(hanging=False):
    return f"minecraft:lantern[hanging={'true' if hanging else 'false'},waterlogged=false]"


def trapdoor(f, half="top", open_=True, wood="spruce"):
    return f"minecraft:{wood}_trapdoor[facing={f},half={half},open={'true' if open_ else 'false'},powered=false,waterlogged=false]"


def house_size(seed, big=False):
    rng = random.Random(seed)
    W = rng.choice((7, 9, 9, 11)) + (4 if big else 0)
    D = rng.choice((7, 9, 9)) + (2 if big else 0)
    return W, D, rng


def house(c, cx, ground, cz, rot, seed, roof="azur", big=False, sign=None, style=None):
    """Maison a colombages. (cx, cz) = centre de la facade, rot = orientation (0 : facade au nord, sens horaire)."""
    W, D, rng = house_size(seed, big)
    floors = 2 if (big or rng.random() < 0.55) else 1
    if big:
        floors = 3
    fh = 4                                       # hauteur d'etage
    jetty = floors == 2 and rng.random() < 0.7
    st_ = style or {}
    base = rng.choice(st_.get("base", BASES))
    frame = rng.choice(st_.get("frame", FRAMES))
    infill = rng.choice(st_.get("infill", INFILL))
    floor_b = rng.choice(st_.get("floor", FLOORS))
    rb = ROOFS.get(roof, roof)            # cle courte (tuiles du mod) ou famille vanilla (prefixe de _stairs/_slab)
    # repere : facade en v = 0 centree sur u = 0
    F = Frame(c, cx, ground, cz, rot)
    u0, u1, v0, v1 = -(W // 2), W // 2, 0, D - 1
    # fondation : 1 bloc au-dessus du sol, descend jusqu'au terrain
    F.fill(u0, -6, v0, u1, 0, v1, base)
    F.fill(u0 + 1, 1, v0 + 1, u1 - 1, floors * fh + 8, v1 - 1, "minecraft:air")
    F.fill(u0 + 1, 0, v0 + 1, u1 - 1, 0, v1 - 1, floor_b)
    top = 0
    for fl in range(floors):
        y0 = 1 + fl * fh
        o = 1 if (jetty and fl == 1) else 0           # encorbellement sur la facade et l'arriere
        a0, a1, b0, b1 = u0, u1, v0 - o, v1 + o
        for y in range(y0, y0 + fh):
            for u in range(a0, a1 + 1):
                for v in (b0, b1):
                    edge = u in (a0, a1)
                    F.set(u, y, v, frame if (edge or y == y0 + fh - 1 or (u - a0) % 4 == 0) else infill)
            for v in range(b0 + 1, b1):
                for u in (a0, a1):
                    F.set(u, y, v, frame if (y == y0 + fh - 1 or (v - b0) % 4 == 0) else infill)
        # croix de Saint-Andre en facade a l'etage
        if fl == 1 and W >= 9:
            for k in range(1, 3):
                F.set(a0 + 1 + k, y0 + k - 1 + 1, b0, frame)
                F.set(a1 - 1 - k, y0 + k - 1 + 1, b0, frame)
        if o:
            F.fill(a0, y0 - 1, b0, a1, y0 - 1, b0, st("minecraft:dark_oak_stairs", "south", "top"))
            F.fill(a0, y0 - 1, b1, a1, y0 - 1, b1, st("minecraft:dark_oak_stairs", "north", "top"))
            F.fill(a0 + 1, y0 - 1, b0 + 1, a1 - 1, y0 - 1, b1 - 1, floor_b)
        F.fill(a0 + 1, y0 + fh - 1, b0 + 1, a1 - 1, y0 + fh - 1, b1 - 1, floor_b)
        # fenetres
        for u in range(a0 + 2, a1 - 1, 2 if W <= 9 else 3):
            if fl == 0 and abs(u) <= 1:
                continue
            for v, f in ((b0, "north"), (b1, "south")):
                F.set(u, y0 + 1, v, pane())
                if fl == 0 or rng.random() < 0.5:
                    F.set(u, y0 + 2, v, pane())
        for v in range(b0 + 2, b1 - 1, 3):
            for u in (a0, a1):
                F.set(u, y0 + 1, v, pane())
                F.set(u, y0 + 2, v, pane())
        # jardinieres sous les fenetres du rez-de-chaussee
        if fl == 0:
            for u in range(a0 + 2, a1 - 1, 2 if W <= 9 else 3):
                if abs(u) > 1 and rng.random() < 0.6:
                    F.set(u, y0, b0 - 1, trapdoor("north", "top", False))
        top = y0 + fh - 1
    # porte, perron, lanterne
    F.set(0, 1, 0, door("north", "lower"))
    F.set(0, 2, 0, door("north", "upper"))
    F.set(0, 0, -1, st("minecraft:stone_brick_stairs", "south"))
    F.set(1, 3, -1, "minecraft:dark_oak_fence[east=false,north=false,south=false,waterlogged=false,west=false]")
    F.set(1, 2, -1, lantern(True))
    if sign:
        F.sign(-1, 2, -1, sign, "spruce", "north")
    # toiture a pignon, faitage parallele a la facade (axe u), debord de 1
    o = 1 if jetty else 0
    b0, b1 = v0 - o - 1, v1 + o + 1
    half = (b1 - b0 + 1) // 2
    ry = top + 1
    for k in range(half + 1):
        y = ry + k
        vf, vb = b0 + k, b1 - k
        if vf > vb:
            break
        for u in range(u0 - 1, u1 + 2):
            if vf == vb:
                F.set(u, y, vf, slab(rb + "_slab", "bottom"))
            else:
                F.set(u, y, vf, st(rb + "_stairs", "south"))
                F.set(u, y, vb, st(rb + "_stairs", "north"))
                if k > 0 and u in (u0 - 1, u1 + 1):
                    F.set(u, y - 1, vf, st(rb + "_stairs", "north", "top"))
                    F.set(u, y - 1, vb, st(rb + "_stairs", "south", "top"))
        # pignons (planches + colombage)
        for v in range(vf + 1, vb):
            for u in (u0, u1):
                F.set(u, y, v, frame if (v - vf) % 3 == 0 else rng.choice((infill, "minecraft:spruce_planks")))
            if k == 1 and vb - vf > 4:
                F.set(u0, y, (vf + vb) // 2, pane())
                F.set(u1, y, (vf + vb) // 2, pane())
        if vb - vf == 1:
            for u in range(u0 - 1, u1 + 2):
                F.set(u, y + 1, vf, slab(rb + "_slab", "bottom"))
                F.set(u, y + 1, vb, slab(rb + "_slab", "bottom"))
            break
    # cheminee
    if rng.random() < 0.75:
        cu = u1 - 1 if rng.random() < 0.5 else u0 + 1
        cv = v1 - 1
        for y in range(1, ry + half + 2):
            F.set(cu, y, cv, "minecraft:bricks" if y > top else "minecraft:stone_bricks")
        F.set(cu, ry + half + 2, cv, "minecraft:campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]")
        if D > 7:
            F.set(cu, 1, cv - 1, "minecraft:furnace[facing=north,lit=false]")
    # interieur
    F.set(u0 + 1, 1, v1 - 1, "minecraft:barrel[facing=up,open=false]")
    F.set(u0 + 2, 1, v1 - 1, "minecraft:crafting_table")
    F.set(u1 - 2, 1, v0 + 2, M + "table_aeloria[facing=north]")
    F.set(u1 - 2, 2, v0 + 2, lantern(False))
    F.set(u1 - 2, 1, v0 + 3, M + "chaise_aeloria[facing=north]")
    F.set(u0 + 1, 1, v0 + 2, M + "jarre_ancienne[facing=east]")
    for fl in range(1, floors):
        # escalier interieur le long du mur gauche
        for k in range(fh):
            F.set(u0 + 1, 1 + k, v0 + 2 + k, st("minecraft:spruce_stairs", "south"))
            F.set(u0 + 1, fh, v0 + 2 + k, "minecraft:air")
        F.set(u1 - 2, fh + 1, v1 - 2, "minecraft:white_carpet")
        F.set(u1 - 1, fh + 1, v0 + 2, lantern(False))
    return {"W": W, "D": D, "top": ry + half}


def watchtower(c, cx, ground, cz, seed):
    """Tour de guet ronde sur la berge : pierre, chemin de ronde, toit conique bleu, feu de veille en cristal."""
    rng = random.Random(seed)
    R, Ht = 4, 22
    for y in range(-6, Ht):
        for dx in range(-R - 1, R + 2):
            for dz in range(-R - 1, R + 2):
                d = math.hypot(dx, dz)
                if d <= R + 0.5:
                    if d >= R - 0.6 or y <= 0:
                        b = "minecraft:stone_bricks"
                        r = rng.random()
                        if r < 0.18:
                            b = "minecraft:mossy_stone_bricks"
                        elif r < 0.26:
                            b = "minecraft:cracked_stone_bricks"
                        if y in (1, 7, 13, 19):
                            b = M + "pierre_azur"
                        c.set(cx + dx, ground + y, cz + dz, b)
                    else:
                        c.set(cx + dx, ground + y, cz + dz, "minecraft:air")
    # planchers et escalier en colimaçon
    for fl in (6, 12, 18):
        for dx in range(-R + 1, R):
            for dz in range(-R + 1, R):
                if math.hypot(dx, dz) < R - 0.6:
                    c.set(cx + dx, ground + fl, cz + dz, "minecraft:spruce_planks")
    for y in range(1, Ht):
        a = y * 0.9
        x, z = cx + round(math.cos(a) * 2), cz + round(math.sin(a) * 2)
        c.set(x, ground + y, z, slab("minecraft:spruce_slab", "top"))
        c.set(x, ground + y + 1, z, "minecraft:air")
        c.set(x, ground + y + 2, z, "minecraft:air")
    c.set(cx, ground + 1, cz, "minecraft:spruce_fence[east=false,north=false,south=false,waterlogged=false,west=false]")
    # meurtrieres
    for y in (3, 9, 15):
        for ang in range(0, 360, 90):
            x, z = cx + round(math.cos(math.radians(ang + y * 10)) * R), cz + round(math.sin(math.radians(ang + y * 10)) * R)
            c.set(x, ground + y, z, "minecraft:air")
            c.set(x, ground + y + 1, z, "minecraft:air")
    # porte au sud-ouest
    c.set(cx - R, ground + 1, cz, "minecraft:air")
    c.set(cx - R, ground + 2, cz, "minecraft:air")
    # couronne en encorbellement et creneaux
    top = ground + Ht
    for dx in range(-R - 2, R + 3):
        for dz in range(-R - 2, R + 3):
            d = math.hypot(dx, dz)
            if d <= R + 1.5:
                c.set(cx + dx, top, cz + dz, "minecraft:stone_bricks" if d > R - 0.5 else "minecraft:spruce_planks")
            if R + 0.6 < d <= R + 1.5:
                c.set(cx + dx, top - 1, cz + dz, "minecraft:stone_brick_stairs[facing=north,half=top,shape=straight,waterlogged=false]")
                if (dx + dz) % 2 == 0:
                    c.set(cx + dx, top + 1, cz + dz, "minecraft:stone_brick_wall[east=none,north=none,south=none,up=true,waterlogged=false,west=none]")
    # poteaux et toit conique
    for dx, dz in ((-R, -R + 1), (R, R - 1), (-R + 1, R), (R - 1, -R)):
        for y in range(1, 4):
            c.set(cx + dx, top + y, cz + dz, M + "bois_ancien")
    for k in range(0, 9):
        rr = R + 1.5 - k * 0.75
        y = top + 4 + k
        for dx in range(-R - 2, R + 3):
            for dz in range(-R - 2, R + 3):
                d = math.hypot(dx, dz)
                if rr - 1.0 < d <= rr:
                    c.set(cx + dx, y, cz + dz, M + "tuile_azur")
    c.set(cx, top + 13, cz, M + "or_ouvrage")
    c.set(cx, top + 14, cz, "minecraft:lightning_rod[facing=up,powered=false,waterlogged=false]")
    c.set(cx, top + 1, cz, M + "cristal_azur")
    c.set(cx, top + 2, cz, M + "cristal_azur")
    return top


def well(c, cx, ground, cz):
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            ring = max(abs(dx), abs(dz)) == 2
            c.set(cx + dx, ground, cz + dz, "minecraft:stone_bricks" if ring else "minecraft:water[level=0]")
            for y in range(-5, 0):
                c.set(cx + dx, ground + y, cz + dz, "minecraft:stone_bricks" if ring else "minecraft:water[level=0]")
            if ring:
                c.set(cx + dx, ground + 1, cz + dz, slab("minecraft:stone_brick_slab"))
    for dx, dz in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        for y in range(2, 5):
            c.set(cx + dx, ground + y, cz + dz, M + "bois_ancien")
    for dx in range(-3, 4):
        c.set(cx + dx, ground + 5, cz - 1, st(M + "tuile_azur_stairs", "south"))
        c.set(cx + dx, ground + 5, cz + 1, st(M + "tuile_azur_stairs", "north"))
        c.set(cx + dx, ground + 5, cz, slab(M + "tuile_azur_slab", "top"))
    c.set(cx, ground + 4, cz, "minecraft:iron_chain[axis=y,waterlogged=false]")
    c.set(cx, ground + 3, cz, lantern(True))


WOOLS = ["red", "blue", "yellow", "light_blue", "purple", "green", "orange"]


def stall(c, cx, ground, cz, rot, seed):
    rng = random.Random(seed)
    F = Frame(c, cx, ground, cz, rot)
    wool = rng.choice(WOOLS)
    for u, v in ((-2, 0), (2, 0), (-2, 2), (2, 2)):
        for y in range(1, 4):
            F.set(u, y, v, "minecraft:spruce_fence[east=false,north=false,south=false,waterlogged=false,west=false]")
    for u in range(-2, 3):
        for v in range(-1, 4):
            F.set(u, 4, v, f"minecraft:{wool if (u + 2) % 2 == 0 else 'white'}_wool")
    for u in range(-1, 2):
        F.set(u, 1, 0, "minecraft:spruce_planks")
    F.set(-1, 2, 0, rng.choice(["minecraft:melon", "minecraft:pumpkin", "minecraft:hay_block[axis=y]", "minecraft:barrel[facing=up,open=false]"]))
    F.set(1, 2, 0, M + "pot_decore[facing=north]")
    F.set(0, 2, 0, rng.choice(["minecraft:flower_pot", "minecraft:cake[bites=0]", M + "jarre_ancienne[facing=north]"]))


def dock(c, x1, z1, x2, z2, y):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for z in range(min(z1, z2), max(z1, z2) + 1):
            c.set(x, y, z, "minecraft:spruce_planks")
            edge = x in (x1, x2) or z in (z1, z2)
            if edge and (x + z) % 3 == 0:
                for yy in range(y - 6, y):
                    c.set(x, yy, z, "minecraft:spruce_log[axis=y]")
                c.set(x, y + 1, z, "minecraft:spruce_fence[east=false,north=false,south=false,waterlogged=false,west=false]")


def field(c, cx, cz, w, d, ground_of, rot_axis_x=True, seed=0):
    """Champ cultive avec rigole d'eau, cloture et epouvantail."""
    rng = random.Random(seed)
    crop = rng.choice(["minecraft:wheat[age=7]", "minecraft:carrots[age=7]", "minecraft:potatoes[age=7]", "minecraft:beetroots[age=3]"])
    for dx in range(-w, w + 1):
        for dz in range(-d, d + 1):
            x, z = cx + dx, cz + dz
            g = ground_of(x, z)
            if g is None:
                continue
            border = abs(dx) == w or abs(dz) == d
            ditch = (dz if rot_axis_x else dx) % 5 == 0
            for y in range(g + 1, g + 6):
                if not c.get(x, y, z).startswith("minecraft:water"):
                    c.set(x, y, z, "minecraft:air")
            if border:
                c.set(x, g, z, "minecraft:grass_block[snowy=false]")
                c.set(x, g + 1, z, "minecraft:oak_fence[east=false,north=false,south=false,waterlogged=false,west=false]")
            elif ditch:
                c.set(x, g, z, "minecraft:water[level=0]")
            else:
                c.set(x, g, z, "minecraft:farmland[moisture=7]")
                c.set(x, g + 1, z, crop)
    g = ground_of(cx, cz)
    if g is not None:
        c.set(cx, g, cz, "minecraft:farmland[moisture=7]")
        c.set(cx, g + 1, cz, "minecraft:oak_fence[east=false,north=false,south=false,waterlogged=false,west=false]")
        c.set(cx, g + 2, cz, "minecraft:hay_block[axis=y]")
        c.set(cx, g + 3, cz, "minecraft:carved_pumpkin[facing=south]")


def lamp_post(c, x, g, z):
    for y in range(1, 4):
        c.set(x, g + y, z, "minecraft:dark_oak_fence[east=false,north=false,south=false,waterlogged=false,west=false]")
    c.set(x, g + 4, z, lantern(False))
