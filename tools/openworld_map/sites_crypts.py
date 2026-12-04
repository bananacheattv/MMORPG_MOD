"""Val des Cryptes : cimetière aux mausolées, manoir hanté en ruine."""
import math, random
import numpy as np
from architecture import Local, sign, lamp
from sitelib import finish, ring, rail_line, arch
from world import SEED

def mausoleum(w, x, y, z, rot, big=False):
    b = Local(w, x, y, z, rot)
    hw, hl = (4, 6) if not big else (6, 8)
    b.box(-hw - 1, 1, -hl - 1, hw + 1, 1, hl + 1, 'stone_bricks')
    b.box(-hw, 2, -hl, hw, 7, hl, 'stone_bricks'); b.box(-hw + 1, 3, -hl + 1, hw - 1, 6, hl - 1, 'air')
    for xx in (-hw, hw):
        for zz in range(-hl, hl + 1, 4):b.box(xx, 2, zz, xx, 8, zz, 'polished_andesite')
    for xx in range(-hw - 1, hw + 2):
        ry = 8 + (hw + 1 - abs(xx)) // 2; b.box(xx, ry, -hl - 1, xx, ry, hl + 1, 'stone_brick_stairs[facing=' + ('east' if xx < 0 else 'west') + ']' if abs(xx) > 0 else 'stone_brick_slab[type=bottom]')
    # façade à fronton, porte voûtée et colonnes
    for xx in (-2, 2):b.box(xx, 2, -hl - 2, xx, 7, -hl - 2, 'polished_andesite')
    b.box(-3, 8, -hl - 2, 3, 8, -hl - 2, 'stone_bricks')
    # sarcophages, lanternes de l'âme, escalier vers la crypte
    for zz in (-1, 3):b.box(-1, 3, zz, 1, 3, zz + 1, 'polished_deepslate')
    b.p(0, 4, 3, 'skeleton_skull[rotation=0]'); b.p(-hw + 1, 3, -hl + 1, 'soul_lantern'); b.p(hw - 1, 3, -hl + 1, 'soul_lantern')
    b.p(0, 3, hl - 2, 'cobweb')
    for k in range(5):b.box(0, 1 - k, hl - 1 - k, 0, 1 - k, hl - 1 - k, 'air'); 

def gravestones(w, x, y, z, rows, cols, rng):
    for r in range(rows):
        for c in range(cols):
            gx, gz = x + c * 4, z + r * 5
            if rng.random() < .13:continue
            w.box(gx, y, gz, gx + 1, y, gz + 2, 'coarse_dirt')
            kind = rng.random()
            if kind < .45:w.box(gx, y + 1, gz, gx, y + 3, gz, 'stone_bricks'); w.put(gx, y + 3, gz, 'stone_brick_slab[type=bottom]')
            elif kind < .8:w.box(gx, y + 1, gz, gx, y + 3, gz, 'stone_bricks'); w.box(gx - 1, y + 2, gz, gx + 1, y + 2, gz, 'stone_bricks')
            else:w.put(gx, y + 1, gz, 'cobbled_deepslate_slab[type=bottom]'); w.put(gx, y + 2, gz, 'skeleton_skull[rotation=%d]' % rng.randint(0, 15)) if rng.random() < .4 else None

def cemetery(w, st):
    x, z, y = st['x'], st['z'], w.site_y[st['id']]
    rng = random.Random(SEED + 531)
    # clôture de fer forgé (chaînes + murets) avec portail en arc au sud
    x1, x2, z1, z2 = x - 24, x + 24, z - 20, z + 20
    rail_line(w, 'stone_brick_wall', x1, z1, x2, z1, y + 1, wall=True); rail_line(w, 'stone_brick_wall', x1, z2, x2, z2, y + 1, wall=True, gaps=range(x - 2, x + 3))
    rail_line(w, 'stone_brick_wall', x1, z1, x1, z2, y + 1, wall=True); rail_line(w, 'stone_brick_wall', x2, z1, x2, z2, y + 1, wall=True)
    for px in (x - 3, x + 3):w.box(px, y + 1, z2, px, y + 6, z2, 'stone_bricks'); w.put(px, y + 7, z2, 'soul_lantern')
    w.box(x - 3, y + 6, z2, x + 3, y + 6, z2, 'stone_brick_slab[type=bottom]')
    for i in range(-2, 3):w.put(x + i, y + 5, z2, 'iron_chain[axis=y]')
    # allée centrale, tombes en rangées irrégulières, arbres morts tordus
    w.box(x - 1, y, z1 + 2, x + 1, y, z2, 'gravel')
    gravestones(w, x - 21, y, z - 17, 6, 4, rng); gravestones(w, x + 6, y, z - 17, 6, 4, rng)
    for dx, dz in [(-20, 14), (22, -16), (-8, 6), (12, 12)]:
        h = rng.randint(7, 10); w.box(x + dx, y + 1, z + dz, x + dx, y + h, z + dz, 'dark_oak_log')
        for k in range(3):
            a = rng.random() * math.tau; w.line((x + dx, y + h - 3, z + dz), (x + dx + round(4 * math.cos(a)), y + h, z + dz + round(4 * math.sin(a))), 'dark_oak_log')
    # chapelle funéraire en ruine au fond, deux mausolées et un grand mausolée de famille
    mausoleum(w, x - 14, y, z - 3, 1); mausoleum(w, x + 14, y, z - 3, 3)
    mausoleum(w, x, y, z - 11, 2, big=True)
    # statue d'ange pleureur au centre : socle, corps et ailes
    w.box(x - 1, y + 1, z + 6, x + 1, y + 2, z + 8, 'stone_bricks'); w.box(x, y + 3, z + 7, x, y + 7, z + 7, 'quartz_block')
    for s in (-1, 1):
        for k in range(4):w.put(x + s * (1 + k), y + 6 + k, z + 7, 'quartz_block')
    w.put(x, y + 8, z + 7, 'quartz_block'); w.put(x, y + 1, z + 5, 'soul_lantern')
    finish(w, st, ['Cimetière des Brumes', 'Val des Cryptes', 'Ici repose la veille', ''], sx=-6, sz=24)

def manor(w, st):
    x, z, y = st['x'], st['z'], w.site_y[st['id']]
    rng = random.Random(SEED + 532)
    b = Local(w, x, y, z, 0)
    wall, trim = 'deepslate_bricks', 'polished_blackstone_bricks'
    # fondations en terrasse, perron, grille d'entrée tordue
    b.box(-19, 0, -14, 19, 0, 14, 'cobbled_deepslate')
    for k in range(5):b.box(-3, 1, 15 + k, 3, 1, 15 + k, 'stone_bricks')
    # corps principal en deux étages, ailes latérales, tour d'angle effondrée
    b.box(-14, 1, -9, 14, 14, 9, wall); b.box(-13, 2, -8, 13, 13, 8, 'air'); b.box(-13, 7, -8, 13, 7, 8, 'dark_oak_planks')
    for sx in (-1, 1):
        b.box(sx * 17 - 3, 1, -8, sx * 17 + 3, 11, 8, wall); b.box(sx * 17 - 2, 2, -7, sx * 17 + 2, 10, 7, 'air')
    b.box(-13, 1, -8, 13, 1, 8, 'dark_oak_planks')
    # toit à deux pans : on le pose couche par couche puis on y ouvre des trous (effondrement)
    for k in range(7):
        b.box(-15, 14 + k, -10 + k, 15, 14 + k, -10 + k, 'deepslate_tile_stairs[facing=south]'); b.box(-15, 14 + k, 10 - k, 15, 14 + k, 10 - k, 'deepslate_tile_stairs[facing=north]')
    b.box(-15, 21, -3, 15, 21, 3, 'deepslate_tile_slab[type=bottom]')
    for (cx, cz, r) in [(-6, -4, 4), (7, 2, 5)]:    # effondrements voulus : deux brèches dans la toiture
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if dx * dx + dz * dz <= r * r:b.box(cx + dx, 14, cz + dz, cx + dx, 22, cz + dz, 'air')
    # fenêtres hautes à vitraux brisés, volets pendants, chandeliers
    for zz in (-9, 9):
        for xx in range(-11, 12, 4):
            b.box(xx, 3, zz, xx, 5, zz, 'purple_stained_glass'); b.box(xx, 9, zz, xx, 11, zz, 'purple_stained_glass' if rng.random() < .6 else 'air')
    for xx in (-14, 14):
        for zz in (-4, 4):b.box(xx, 3, zz, xx, 5, zz, 'purple_stained_glass')
    # porte double et vestibule
    b.box(-1, 2, -9, 1, 5, -9, 'air'); b.p(-1, 2, -9, 'dark_oak_door[half=lower,facing=north,hinge=left,open=true]'); b.p(-1, 3, -9, 'dark_oak_door[half=upper,facing=north,hinge=left,open=true]')
    # salle à manger, bibliothèque, chambre à l'étage, cuisine, escalier monumental
    for dx in range(-8, 0, 2):b.box(dx, 2, 2, dx, 2, 5, 'dark_oak_planks'); b.p(dx, 3, 3, 'candle[candles=3,lit=true]')
    b.box(-9, 2, 3, -1, 2, 3, 'dark_oak_fence'); b.box(-8, 2, 1, -2, 2, 1, 'dark_oak_stairs[facing=south]')
    b.box(6, 2, -7, 12, 5, -7, 'bookshelf'); b.box(6, 2, 7, 12, 4, 7, 'bookshelf'); b.p(9, 2, 0, 'lectern[facing=north]')
    b.box(-12, 8, 3, -10, 8, 7, 'red_carpet'); b.p(-12, 8, 6, 'red_bed[part=head,facing=south]'); b.p(-12, 8, 5, 'red_bed[part=foot,facing=south]')
    b.p(12, 2, 6, 'furnace[facing=west]'); b.p(11, 2, 6, 'cauldron'); b.p(12, 2, 5, 'smoker[facing=west]')
    for k in range(6):b.box(-2, 2 + k, 7 - k, 2, 2 + k, 7 - k, 'dark_oak_stairs[facing=north]')
    b.p(0, 12, 0, 'iron_chain[axis=y]'); b.p(0, 11, 0, 'soul_lantern[hanging=true]')
    for _ in range(26):b.p(rng.randint(-12, 12), rng.randint(2, 7), rng.randint(-7, 7), 'cobweb')
    # tour effondrée au nord-ouest : base, pans de mur, gravats
    for dy in range(16):
        for a in np.linspace(0, math.tau, 40):
            if dy > 6 and 1.2 < a < 3.5:continue
            b.p(-21 + round(4 * math.cos(a)), 1 + dy, -12 + round(4 * math.sin(a)), wall)
    b.box(-24, 1, -16, -18, 3, -8, 'cobbled_deepslate')
    # sous-sol : cave à vin et cachot avec cage, sous la grande salle
    b.box(-9, -6, -6, 9, -2, 6, wall); b.box(-8, -5, -5, 8, -3, 5, 'air')
    for dx in range(-7, 8, 2):b.p(dx, -5, 5, 'barrel[facing=up]')
    b.box(-1, -3, -9, 1, -3, -6, 'air'); b.box(-1, -1, -9, 1, -1, -7, 'air')
    # parc : grille en fer, saules morts, tombes de famille, portail
    rail_line(w, 'stone_brick_wall', x - 32, z + 24, x + 32, z + 24, y + 1, wall=True, gaps=range(x - 3, x + 4))
    rail_line(w, 'stone_brick_wall', x - 32, z - 24, x + 32, z - 24, y + 1, wall=True)
    rail_line(w, 'stone_brick_wall', x - 32, z - 24, x - 32, z + 24, y + 1, wall=True); rail_line(w, 'stone_brick_wall', x + 32, z - 24, x + 32, z + 24, y + 1, wall=True)
    for dx, dz in [(-26, 18), (27, 14), (-27, -17), (26, -20)]:
        h = rng.randint(8, 12); w.box(x + dx, y + 1, z + dz, x + dx, y + h, z + dz, 'dark_oak_log')
        for k in range(4):
            a = rng.random() * math.tau; w.line((x + dx, y + h - 3, z + dz), (x + dx + round(5 * math.cos(a)), y + h - 1, z + dz + round(5 * math.sin(a))), 'dark_oak_log')
    for px in (x - 3, x + 3):w.box(px, y + 1, z + 24, px, y + 5, z + 24, 'stone_bricks'); w.put(px, y + 6, z + 24, 'soul_lantern')
    finish(w, st, ['Manoir de Valmort', 'Propriété abandonnée', 'On entend encore', 'les violons'], sx=-6, sz=26)
