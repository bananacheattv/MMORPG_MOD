"""Hauts de Boréalis : château de glace, village d'igloos, mammouth gelé."""
import math, random
import numpy as np
from architecture import Local, sign, lamp, crystal, tower
from sitelib import finish, ring, rail_line, arch
from world import SEED

def spire(w, x, y, z, r, h, wall='white_concrete', roof='light_blue_concrete', glass='light_blue_stained_glass'):
    """Tour fine à toit en cône étagé, vitrage et escalier en colimaçon intérieur."""
    for dy in range(h):
        w.disk(x, y + dy, z, r, wall, max(0, r - 1))
        if dy % 7 == 3:
            for dx, dz in [(0, r), (0, -r), (r, 0), (-r, 0)]:
                w.box(x + dx, y + dy, z + dz, x + dx, y + dy + 2, z + dz, glass)
        if dy % 9 == 0:w.disk(x, y + dy, z, r + 1, 'packed_ice', max(0, r - 1))
    for k in range(r * 3 + 2):
        w.disk(x, y + h + k, z, max(0, r + 1 - k / 2.4), roof)
    top = y + h + r * 3 + 2
    w.box(x, top, z, x, top + 4, z, 'end_rod[facing=up]')
    for i in range(h * 3):
        a = i * math.pi / 5; w.put(x + round((r - 2) * math.cos(a)), y + i // 3, z + round((r - 2) * math.sin(a)), 'quartz_block')

def icecastle(w, st):
    x, z, y = st['x'], st['z'], w.site_y[st['id']]
    rng = random.Random(SEED + 511)
    # socle de glace et douves gelées
    w.disk(x, y, z, 34, 'packed_ice'); w.disk(x, y, z, 31, 'snow_block'); w.disk(x, y + 1, z, 26, 'blue_ice', 25)
    # remparts : quatre pans de mur, créneaux, quatre tours d'angle
    for sx in (-1, 1):
        w.box(x + sx * 20 - 1, y + 1, z - 20, x + sx * 20 + 1, y + 12, z + 20, 'white_concrete')
        w.box(x - 20, y + 1, z + sx * 20 - 1, x + 20, y + 12, z + sx * 20 + 1, 'white_concrete')
        for i in range(-20, 21, 3):
            w.box(x + sx * 20 - 1, y + 13, z + i, x + sx * 20 + 1, y + 14, z + i, 'quartz_block')
            w.box(x + i, y + 13, z + sx * 20 - 1, x + i, y + 14, z + sx * 20 + 1, 'quartz_block')
    for sx in (-1, 1):
        for sz in (-1, 1):spire(w, x + sx * 20, y + 1, z + sz * 20, 5, 26, roof='blue_ice')
    # porche : herse, pont-levis de glace, arche d'entrée au sud
    w.box(x - 3, y + 1, z + 19, x + 3, y + 10, z + 21, 'air')
    arch(w, x, y + 1, z + 20, 4, 11, 2, 'packed_ice', 'x', 2)
    for dx in (-2, 0, 2):w.box(x + dx, y + 7, z + 20, x + dx, y + 11, z + 20, 'iron_chain[axis=y]')
    w.box(x - 3, y + 1, z + 21, x + 3, y + 1, z + 34, 'blue_ice')
    # salle d'apparat : donjon central à vitraux, grandes tours médianes
    w.box(x - 11, y + 1, z - 12, x + 11, y + 22, z + 12, 'white_concrete')
    w.box(x - 9, y + 2, z - 10, x + 9, y + 20, z + 10, 'air')
    for k in range(10):w.box(x - 12 + k, y + 22 + k, z - 14, x + 12 - k, y + 22 + k, z + 14, 'light_blue_concrete')
    for sx in (-11, 11):
        for sz in (-8, 0, 8):w.box(x + sx, y + 6, z + sz, x + sx, y + 17, z + sz + 1, 'light_blue_stained_glass')
    w.box(x - 1, y + 2, z + 10, x + 1, y + 8, z + 12, 'air')
    spire(w, x, y + 22, z, 6, 22, roof='blue_ice')
    spire(w, x - 11, y + 22, z - 12, 3, 12, roof='packed_ice'); spire(w, x + 11, y + 22, z - 12, 3, 12, roof='packed_ice')
    # intérieur : sol damier, colonnes de glace, trône de cristal, lustres de glace
    for dx in range(-9, 10):
        for dz in range(-10, 11):w.put(x + dx, y + 1, z + dz, 'quartz_block' if (dx + dz) % 2 else 'snow_block')
    for dx in (-6, 6):
        for dz in (-7, -2, 3, 8):w.box(x + dx, y + 2, z + dz, x + dx, y + 18, z + dz, 'packed_ice'); w.put(x + dx, y + 19, z + dz, 'sea_lantern')
    w.box(x - 3, y + 2, z - 9, x + 3, y + 3, z - 6, 'blue_ice'); w.box(x - 1, y + 4, z - 9, x + 1, y + 9, z - 8, 'blue_ice'); w.put(x, y + 10, z - 9, 'sea_lantern')
    for dz in range(-6, 8, 4):w.box(x - 1, y + 2, z + dz, x + 1, y + 2, z + dz, 'light_blue_carpet')
    w.box(x, y + 18, z, x, y + 20, z, 'iron_chain[axis=y]'); w.sphere(x, y + 17, z, 2, 2, 2, 'sea_lantern')
    # jardin de glace dans la cour
    for dx, dz in [(-14, -4), (14, -4), (-14, 6), (14, 6)]:crystal(w, x + dx, y + 1, z + dz, 3, 12, ice=True)
    for _ in range(20):
        a = rng.random() * math.tau; r = rng.uniform(22, 30)
        w.sphere(x + r * math.cos(a), y + 1, z + r * math.sin(a), 2, 3, 2, 'packed_ice')
    finish(w, st, ['Château d’Aelwyn', 'Le froid y règne', 'depuis le premier hiver', ''], sx=-6, sz=36)

def igloos(w, st):
    x, z, y = st['x'], st['z'], w.site_y[st['id']]
    rng = random.Random(SEED + 512)
    # place centrale : foyer commun de pierre, bancs de neige, séchoirs à poisson
    w.disk(x, y, z, 7, 'packed_ice'); w.disk(x, y, z, 5, 'snow_block')
    w.disk(x, y + 1, z, 2, 'stone_bricks'); w.put(x, y + 2, z, 'campfire[lit=true]')
    for a in range(6):
        t = a * math.tau / 6; w.put(x + round(4 * math.cos(t)), y + 1, z + round(4 * math.sin(t)), 'spruce_stairs[facing=north]')
    for dx in (-5, 5):
        w.box(x + dx, y + 1, z + 9, x + dx, y + 3, z + 9, 'spruce_fence'); w.box(x + dx - 3, y + 3, z + 9, x + dx + 3, y + 3, z + 9, 'spruce_fence[east=true,west=true]')
        for k in range(-2, 3):w.put(x + dx + k, y + 2, z + 9, 'dried_kelp_block' if k % 2 else 'air')
    # six igloos de tailles différentes, entrées tournées vers la place
    spots = [(-14, -9, 6, 1), (-15, 8, 5, 0), (0, -17, 5, 3), (14, -9, 6, 3), (15, 8, 5, 0), (3, 17, 7, 2)]
    for i, (dx, dz, r, rot) in enumerate(spots):
        cx, cz = x + dx, z + dz
        w.disk(cx, y, cz, r + 1, 'packed_ice'); w.disk(cx, y, cz, r, 'spruce_planks')
        w.sphere(cx, y + 1, cz, r, r - 1, r, 'snow_block')
        w.sphere(cx, y + 1, cz, r - 1, r - 2, r - 1, 'air')
        w.box(cx - r + 1, y + 1, cz - r + 1, cx + r - 1, y + 1, cz + r - 1, 'air')
        # entrée en tunnel face à la place
        ex, ez = (1 if abs(x - cx) >= abs(z - cz) and x > cx else -1 if abs(x - cx) >= abs(z - cz) else 0, 0 if abs(x - cx) >= abs(z - cz) else (1 if z > cz else -1))
        for t in range(r - 2, r + 4):
            w.box(cx + ex * t - (1 if ez else 0), y + 1, cz + ez * t - (1 if ex else 0), cx + ex * t + (1 if ez else 0), y + 2, cz + ez * t + (1 if ex else 0), 'air')
            w.box(cx + ex * t - (2 if ez else 0), y + 1, cz + ez * t - (2 if ex else 0), cx + ex * t - (2 if ez else 0), y + 3, cz + ez * t - (2 if ex else 0), 'snow_block')
        w.put(cx, y + 1, cz, 'furnace[facing=south]' if i % 2 == 0 else 'barrel[facing=up]')
        w.put(cx - 1, y + 1, cz + 1, 'white_bed[part=head,facing=south]'); w.put(cx - 1, y + 1, cz + 2 if r > 4 else cz, 'white_bed[part=foot,facing=south]')
        w.put(cx, y + r - 1, cz, 'lantern[hanging=true]')
        w.box(cx + 1, y + 1, cz - 1, cx + 2, y + 1, cz - 1, 'white_carpet')
    # totem de bois sculpté
    w.box(x + 11, y + 1, z + 15, x + 11, y + 9, z + 15, 'stripped_spruce_log')
    for k, blk in enumerate(['red_concrete', 'white_concrete', 'blue_concrete']):w.box(x + 10, y + 3 + k * 2, z + 15, x + 12, y + 3 + k * 2, z + 15, blk)
    w.put(x + 11, y + 10, z + 15, 'carved_pumpkin[facing=south]')
    finish(w, st, ['Givrebord', 'Village d’igloos', 'Village protégé', 'Les Hauts de Boréalis'], sx=-3, sz=st['r'] - 1)

def mammoth(w, st):
    x, z, y = st['x'], st['z'], w.site_y[st['id']]
    b = Local(w, x, y, z, 0)
    rng = random.Random(SEED + 513)
    # lit de glace : le squelette est pris dans un grand bloc de glace brisée
    w.disk(x, y, z, 21, 'packed_ice'); w.disk(x, y + 1, z, 19, 'blue_ice', 17)
    # cage thoracique voûtée, 8 paires de côtes, colonne et crâne à défenses
    for s in range(-12, 11):b.p(0, 12 + round(2 * math.sin((s + 12) / 23 * math.pi)), s, 'bone_block[axis=z]')
    for s in range(-10, 10, 3):
        R = 5 + 3 * math.sin((s + 10) / 20 * math.pi)
        for side in (-1, 1):
            for t in np.linspace(0.03, .95, 22):
                b.p(round(side * (1 + R * math.sin(math.pi * t))), round(13 - 1.4 * R * t), s, 'bone_block')
    for side in (-1, 1):
        for sx, sz in [(5, -9), (5, 8)]:
            b.box(side * sx - (1 if side > 0 else 0), 1, sz, side * sx + (0 if side > 0 else 1), 8, sz + 1, 'bone_block')
            b.box(side * sx - 1, 1, sz - 1, side * sx + 1, 1, sz + 2, 'bone_block')
    b.box(-3, 8, 11, 3, 14, 18, 'bone_block'); b.box(-2, 9, 12, 2, 13, 17, 'air')
    b.box(-1, 7, 16, 1, 9, 21, 'bone_block')                                   # trompe
    for side in (-1, 1):                                                      # défenses recourbées
        for t in np.linspace(0, 1, 24):
            tx = side * (3 + 4 * math.sin(t * 1.6)); tz = 17 + 12 * t; ty = 10 - 7 * t + 7 * t * t * 1.2
            b.p(round(tx), round(ty), round(tz), 'quartz_block')
    b.p(-2, 12, 12, 'air'); b.p(2, 12, 12, 'air')
    # blocs de glace brisés et fragments dispersés
    for _ in range(14):
        a = rng.random() * math.tau; r = rng.uniform(12, 21)
        w.sphere(x + r * math.cos(a), y + 2, z + r * math.sin(a), rng.randint(1, 3), rng.randint(2, 4), rng.randint(1, 3), 'packed_ice')
    for dx, dz in [(-9, 15), (10, -14)]:w.put(x + dx, y + 2, z + dz, 'skeleton_skull[rotation=%d]' % rng.randint(0, 15))
    finish(w, st, ['Mammouth gelé', 'Pris par la glace', 'avant l’aube', ''], sx=-3, sz=st['r'] - 1)
