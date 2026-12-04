"""Sylveronce et Brumevert : village dans les arbres, cabane de la sorcière, cromlech."""
import math, random
import numpy as np
from architecture import Local, sign, lamp, crystal, tower
from sitelib import finish, ring, rail_line, arch
from world import SEED

def giant_tree(w, x, y, z, h, r=2):
    for dy in range(h):
        w.disk(x, y + dy, z, r + (1.5 if dy < 4 else 0) - dy / (h * 3.2), 'oak_log' if dy % 11 else 'stripped_oak_log')
    for i in range(7):
        a = i * math.tau / 7 + .4; ln = 7 + i % 3 * 2; by = y + h - 4 - i % 3 * 2
        w.line((x, by - 3, z), (x + round(ln * math.cos(a)), by, z + round(ln * math.sin(a))), 'oak_log', 1)
        w.sphere(x + ln * math.cos(a), by + 3, z + ln * math.sin(a), 6, 4, 6, 'oak_leaves[persistent=true]', air_only=True)
    w.sphere(x, y + h + 2, z, 8, 5, 8, 'oak_leaves[persistent=true]', air_only=True)
    for i in range(5):
        a = i * math.tau / 5; w.line((x, y + 3, z), (x + round(5 * math.cos(a)), y, z + round(5 * math.sin(a))), 'oak_log', 1)

def cabin(w, x, y, z, rot, w2=3, l2=4, roof='spruce'):
    b = Local(w, x, y, z, rot)
    b.box(-w2, 1, -l2, w2, 4, l2, 'spruce_planks'); b.box(-w2 + 1, 1, -l2 + 1, w2 - 1, 3, l2 - 1, 'air')
    for xx in (-w2, w2):
        for zz in (-l2, l2):b.box(xx, 1, zz, xx, 5, zz, 'stripped_oak_log')
    for xx in range(-w2 - 1, w2 + 2):
        ry = 5 + max(0, w2 + 1 - abs(xx)); b.box(xx, ry, -l2 - 1, xx, ry, l2 + 1, roof + '_stairs[facing=' + ('east' if xx < 0 else 'west') + ']')
    b.box(-1, 1, -l2, 0, 2, -l2, 'air'); b.p(0, 1, -l2, 'spruce_door[half=lower,facing=north,hinge=left,open=false]'); b.p(0, 2, -l2, 'spruce_door[half=upper,facing=north,hinge=left,open=false]')
    b.box(-w2, 3, 0, -w2, 3, 1, 'glass')
    b.p(-w2 + 1, 1, l2 - 1, 'red_bed[part=head,facing=south]'); b.p(-w2 + 1, 1, l2 - 2, 'red_bed[part=foot,facing=south]')
    b.p(w2 - 1, 1, l2 - 1, 'barrel[facing=up]'); b.p(0, 3, 0, 'lantern[hanging=true]'); b.p(w2 - 1, 1, 0, 'bookshelf')

def treehouse(w, st):
    x, z, y = st['x'], st['z'], w.site_y[st['id']]
    rng = random.Random(SEED + 521)
    trunks = [(0, 0, 40), (-17, -9, 34), (16, -10, 36), (-9, 17, 32), (14, 15, 30)]
    for dx, dz, h in trunks:giant_tree(w, x + dx, y, z + dz, h)
    # plates-formes circulaires autour de chaque tronc, avec garde-corps
    levels = {(0, 0): [14, 26], (-17, -9): [12], (16, -10): [13, 24], (-9, 17): [11], (14, 15): [10]}
    for (dx, dz), ys in levels.items():
        for k, ly in enumerate(ys):
            r = 8 if k == 0 else 6
            w.disk(x + dx, y + ly, z + dz, r, 'spruce_planks'); w.disk(x + dx, y + ly, z + dz, r, 'dark_oak_planks', r - 1)
            ring(w, x + dx, y + ly + 1, z + dz, r - .5, 'spruce_fence', h=1)
            for t in range(4):
                a = t * math.pi / 2 + .6; lamp_x = x + dx + round((r - 1) * math.cos(a)); lamp_z = z + dz + round((r - 1) * math.sin(a))
                w.put(lamp_x, y + ly + 2, lamp_z, 'lantern')
            # cabanes sur la plate-forme
            if k == 0:cabin(w, x + dx + (r - 5) // 2, y + ly, z + dz - 2, (dx + dz) % 4)
            # escalier en spirale enroulé autour du tronc : une marche tous les 22,5°, une hauteur tous les 2 pas
            base = 0 if k == 0 else ys[0]
            for i in range((ly - base) * 2):
                a2 = i * math.pi / 8 + dx
                w.put(x + dx + round(4.2 * math.cos(a2)), y + base + 1 + i // 2, z + dz + round(4.2 * math.sin(a2)), 'spruce_planks')
    # passerelles suspendues entre les troncs
    for (a, ya, c, yc) in [((x, z), 14, (x - 17, z - 9), 12), ((x, z), 14, (x + 16, z - 10), 13), ((x, z), 14, (x - 9, z + 17), 11), ((x + 16, z - 10), 13, (x + 14, z + 15), 10)]:
        n = int(math.hypot(c[0] - a[0], c[1] - a[1]))
        for i in range(8, n - 7):
            t = i / n; px = round(a[0] + (c[0] - a[0]) * t); pz = round(a[1] + (c[1] - a[1]) * t); py = round(ya + (yc - ya) * t)
            w.box(px - 1, y + py, pz - 1, px + 1, y + py, pz + 1, 'oak_planks')
            if i % 3 == 0:
                w.put(px - 2, y + py + 1, pz, 'oak_fence'); w.put(px + 2, y + py + 1, pz, 'oak_fence')
    # place au pied du grand arbre : feu de camp, bancs, échelle de corde
    w.disk(x, y, z + 11, 5, 'coarse_dirt'); w.put(x, y + 1, z + 11, 'campfire[lit=true]')
    for a in range(4):
        t = a * math.pi / 2; w.put(x + round(3 * math.cos(t)), y + 1, z + 11 + round(3 * math.sin(t)), 'spruce_stairs[facing=north]')
    w.box(x + 3, y + 1, z + 3, x + 3, y + 14, z + 3, 'ladder[facing=west]')
    finish(w, st, ['Haut-Perchoir', 'Village dans les arbres', 'Village protégé', 'Sylveronce'], sx=-3, sz=st['r'] - 1)

def witch(w, st):
    x, z, y = st['x'], st['z'], w.site_y[st['id']]
    rng = random.Random(SEED + 522)
    # îlot de boue au cœur du marais, relié à la berge par un ponton
    w.disk(x, y, z, 9, 'mud'); w.disk(x, y - 1, z, 9, 'mud'); w.disk(x, y - 2, z, 9, 'mud')
    for dx in (-4, 4):
        for dz in (-4, 4):w.box(x + dx, y - 6, z + dz, x + dx, y + 3, z + dz, 'stripped_dark_oak_log')
    w.box(x - 5, y + 4, z - 5, x + 5, y + 4, z + 5, 'dark_oak_planks')
    # cabane de planches sombres, toit en pointe, cheminée de pierre
    for xx in (-4, 4):
        for zz in (-4, 4):w.box(x + xx, y + 5, z + zz, x + xx, y + 9, z + zz, 'stripped_dark_oak_log')
    w.box(x - 4, y + 5, z - 4, x + 4, y + 8, z + 4, 'dark_oak_planks'); w.box(x - 3, y + 5, z - 3, x + 3, y + 8, z + 3, 'air')
    for xx in range(-5, 6):
        ry = 9 + max(0, 4 - abs(xx)); w.box(x + xx, ry, z - 5, x + xx, ry, z + 5, 'dark_oak_stairs[facing=' + ('east' if xx < 0 else 'west') + ']')
    w.box(x - 1, y + 5, z - 4, x, y + 6, z - 4, 'air')
    w.put(x, y + 5, z - 4, 'dark_oak_door[half=lower,facing=north,hinge=left,open=false]'); w.put(x, y + 6, z - 4, 'dark_oak_door[half=upper,facing=north,hinge=left,open=false]')
    for dx in (-4, 4):w.box(x + dx, y + 6, z, x + dx, y + 7, z, 'green_stained_glass')
    w.box(x + 3, y + 5, z + 3, x + 3, y + 15, z + 3, 'cobblestone'); w.put(x + 3, y + 16, z + 3, 'campfire[lit=true]')
    w.put(x - 2, y + 5, z + 2, 'cauldron'); w.put(x + 2, y + 5, z + 1, 'brewing_stand'); w.put(x - 2, y + 5, z - 1, 'crafting_table'); w.put(x + 2, y + 5, z - 2, 'flower_pot')
    w.put(x - 2, y + 5, z + 3, 'bookshelf'); w.put(x - 3, y + 5, z + 3, 'bookshelf'); w.put(x, y + 8, z, 'lantern[hanging=true]'); w.put(x + 1, y + 7, z + 2, 'cobweb')
    # ponton vers la berge et lanternes de marais
    n = 0
    for dz in range(5, 22):
        w.box(x - 1, y + 4, z + dz, x + 1, y + 4, z + dz, 'dark_oak_planks')
        if dz % 4 == 0:w.put(x - 2, y + 5, z + dz, 'dark_oak_fence'); w.put(x + 2, y + 5, z + dz, 'dark_oak_fence'); w.put(x - 2, y + 6, z + dz, 'lantern')
    # champignons géants et saules rabougris autour
    for k in range(6):
        a = k * math.tau / 6 + .5; px, pz = x + round(8 * math.cos(a)), z + round(8 * math.sin(a))
        if k % 2:
            h = rng.randint(4, 6); w.box(px, y + 1, pz, px, y + h, pz, 'mushroom_stem'); w.sphere(px, y + h, pz, 3, 2, 3, 'red_mushroom_block')
        else:
            w.box(px, y + 1, pz, px, y + 6, pz, 'dark_oak_log'); w.sphere(px, y + 7, pz, 3, 2, 3, 'mangrove_leaves[persistent=true]')
    finish(w, st, ['Cabane de la Sorcière', 'Marais de Brumevert', 'Tenez-vous à l’écart', ''], sx=0, sz=22, y=y + 4)

def cromlech(w, st):
    x, z, y = st['x'], st['z'], w.site_y[st['id']]
    rng = random.Random(SEED + 523)
    w.disk(x, y, z, 22, 'moss_block'); w.disk(x, y, z, 21, 'grass_block')
    # douze menhirs de hauteurs différentes sur le grand cercle ; entrée ouverte au sud
    for k in range(12):
        a = k * math.tau / 12 + .2
        h = 5 + (k * 5) % 4; px = x + round(19 * math.cos(a)); pz = z + round(19 * math.sin(a))
        w.box(px - 1, y + 1, pz - 1, px + 1, y + h, pz + 1, 'mossy_cobblestone'); w.box(px, y + h + 1, pz, px, y + h + 1, pz, 'stone_bricks')
        w.put(px, y + h + 2, pz, 'lantern') if k % 3 == 0 else None
    # trilithes : deux dalles dressées et un linteau
    for k in range(3):
        a = k * math.tau / 3 + 1.0; cx = x + round(8 * math.cos(a)); cz = z + round(8 * math.sin(a))
        horiz = abs(math.cos(a)) < .7
        for s in (-2, 2):
            ox, oz = (s, 0) if horiz else (0, s)
            w.box(cx + ox - (0 if horiz else 1), y + 1, cz + oz - (1 if horiz else 0), cx + ox + (0 if horiz else 1), y + 8, cz + oz + (1 if horiz else 0), 'stone_bricks')
        w.box(cx - (3 if horiz else 1), y + 9, cz - (1 if horiz else 3), cx + (3 if horiz else 1), y + 9, cz + (1 if horiz else 3), 'chiseled_stone_bricks')
    # autel central, runes lumineuses sur le sol et petit tertre funéraire
    w.disk(x, y + 1, z, 3, 'mossy_stone_bricks'); w.box(x - 1, y + 2, z - 1, x + 1, y + 2, z + 1, 'chiseled_stone_bricks'); w.put(x, y + 3, z, 'amethyst_cluster[facing=up]')
    for k in range(8):
        a = k * math.tau / 8; w.put(x + round(5 * math.cos(a)), y, z + round(5 * math.sin(a)), 'glowstone')
    w.sphere(x, y + 1, z - 15, 5, 4, 5, 'grass_block'); w.box(x - 1, y + 1, z - 11, x + 1, y + 3, z - 10, 'air'); w.put(x, y + 3, z - 11, 'chiseled_stone_bricks')
    finish(w, st, ['Cromlech des Anciens', 'Cercle de pierres', 'Sylveronce se souvient', ''], sx=-3, sz=24)
