"""Dunes d'Ignis : squelette de léviathan, oasis habitée, tombeau-pyramide, allée d'obélisques."""
import math, random
import numpy as np
from architecture import Local, sign, lamp, stall, crystal
from sitelib import finish, ring, rail_line, arch
from world import SEED

BONE = 'bone_block'

def dino(w, st):
    """Squelette de théropode géant (≈ 62 blocs, tête à +z) : colonne arquée, cage thoracique à côtes espacées, pattes, crâne ouvert."""
    x, z, y = st['x'], st['z'], w.site_y[st['id']]
    b = Local(w, x, y, z + 2, 0)
    F = 1.5
    def sy(s):                                    # hauteur de la colonne (blocs locaux) selon la position s le long du corps
        if s < -12: return 4 + (s + 40) / 28 * 9
        if s <= 12: return 13 + 2.2 * math.sin((s + 12) / 24 * math.pi)
        return 13 + (s - 12) * .5
    # dunes qui ensevelissent à moitié la queue et le bassin
    for (dx, dz, rx, ry, rz) in [(0, -38, 7, 3, 6), (-11, -26, 6, 2, 7), (10, -4, 5, 2, 5), (-12, 14, 6, 2, 6), (9, 30, 6, 2, 5)]:
        w.sphere(*b.at(dx, 0, dz), rx, ry, rz, 'sand')
    # colonne vertébrale : vertèbres espacées, apophyses, queue effilée
    prev = None
    for s in range(-40, 22):
        ys = 1 + round(sy(s)); thick = 1 if s < -30 else 2
        b.box(0, ys, s, 0, ys + (thick - 1), s, 'bone_block[axis=z]')
        if s % 3 == 0 and s > -36:b.p(0, ys + thick, s, 'bone_block'); b.p(0, ys + thick + 1, s, 'quartz_slab[type=bottom]') if s % 6 == 0 else None
    # cage thoracique : 6 arcs de côtes, très espacés, qui descendent puis se referment vers le sternum
    for s in range(-9, 11, 3 + 0):
        R = 4.0 + 5.2 * math.sin((s + 9) / 20 * math.pi)
        ys = 1 + round(sy(s))
        for side in (-1, 1):
            prev = None
            for t in np.linspace(0, 1, 18):
                px = side * (1 + R * math.sin(t * math.pi * .95)); py = ys - 1 - 1.6 * R * t ** 1.05
                cur = (round(px), round(py), s)
                if prev:b.line(prev, cur, 'bone_block')
                prev = cur
        b.p(0, ys - 1 - round(1.6 * R), s, 'quartz_slab[type=top]')
    b.box(0, 3, -9, 0, 3, 10, 'quartz_block')                 # sternum reliant le bas des côtes
    # bassin et pattes : cuisses massives, tibias, pieds à trois orteils
    for side in (-1, 1):
        b.box(side * 2, 12, -14, side * 3, 15, -8, 'bone_block')
        pts = [(side * 3, 13, -11), (side * 5, 7, -6), (side * 5, 3, -13), (side * 5, 1, -8)]
        for u, v in zip(pts[:-1], pts[1:]):b.line(u, v, 'bone_block', 1)
        for toe in (-1, 0, 1):
            b.line((side * 5, 1, -8), (side * 5 + toe, 1, -2), 'bone_block'); b.p(side * 5 + toe, 1, -1, 'quartz_slab[type=bottom]')
        b.line((side * 2, 13, 10), (side * 3, 10, 13), 'bone_block'); b.line((side * 3, 10, 13), (side * 3, 8, 15), 'bone_block')
        b.p(side * 3, 7, 15, 'quartz_slab[type=top]')
    # crâne colossal : voûte, museau, mâchoire inférieure ouverte, dents, orbites
    b.box(-3, 18, 20, 3, 24, 30, 'bone_block'); b.box(-2, 19, 21, 2, 23, 29, 'air')
    b.box(-2, 18, 30, 2, 22, 38, 'bone_block'); b.box(-1, 19, 30, 1, 21, 37, 'air')
    b.box(-2, 14, 24, 2, 15, 37, 'bone_block')
    b.box(-1, 25, 21, 1, 25, 26, 'bone_block')
    for zz in range(26, 38, 2):
        for dx in (-2, 2):b.p(dx, 17, zz, 'calcite'); b.p(dx, 16, zz, 'calcite') if zz % 4 == 0 else None
        for dx in (-1, 1):b.p(dx, 16, zz + 1, 'calcite')
    for side in (-1, 1):
        b.box(side * 3, 20, 23, side * 3, 22, 25, 'air')
        b.line((side * 3, 22, 21), (side * 2, 25, 24), 'bone_block')
    b.line((0, 17, 22), (0, 15, 23), 'bone_block'); b.line((0, 17, 22), (0, 19, 20), 'bone_block')
    # campement d'explorateurs abandonné près du crâne
    c = Local(w, x + 16, y, z + 36, 0)
    for xx in range(-3, 4):
        c.box(xx, 4 - abs(xx), -2, xx, 4 - abs(xx), 3, 'white_wool' if xx % 2 else 'red_wool')
    c.box(-3, 1, -2, -3, 3, -2, 'spruce_fence'); c.box(3, 1, -2, 3, 3, -2, 'spruce_fence')
    c.p(0, 1, 0, 'campfire[lit=false]'); c.p(2, 1, 2, 'barrel[facing=up]'); c.p(-2, 1, 2, 'brown_carpet')
    for dx, dz in [(-8, -3), (11, 0)]:w.put(x + dx + 6, y + 1, z + 30 + dz, 'dead_bush')
    finish(w, st, ['Léviathan des sables', 'Ossements géants', 'Ne réveillez pas', 'ce qui dort'], sx=-3, sz=-st['r'] + 6)


def palm(w, x, y, z, rng, h=None):
    h = h or rng.randint(8, 12)
    a = rng.random() * math.tau; lean = rng.randint(1, 3)
    px, pz = x, z
    for i in range(h):
        px = x + round(math.cos(a) * lean * (i / h) ** 1.6); pz = z + round(math.sin(a) * lean * (i / h) ** 1.6)
        w.put(px, y + 1 + i, pz, 'jungle_log')
    ty = y + h
    w.put(px, ty + 1, pz, 'jungle_leaves[persistent=true]')
    for k in range(8):
        aa = k * math.tau / 8 + rng.uniform(-.2, .2)
        for r in range(1, 5):
            w.put(px + round(r * math.cos(aa)), ty + 1 - (1 if r > 2 else 0) - (1 if r > 3 else 0), pz + round(r * math.sin(aa)), 'jungle_leaves[persistent=true]')
    return px, ty, pz


def oasis(w, st):
    x, z, y = st['x'], st['z'], w.site_y[st['id']]
    rng = random.Random(SEED + 502)
    w.disk(x, y, z, 14, 'sand'); w.disk(x, y, z, 12, 'moss_block'); w.disk(x, y, z, 9.5, 'sand')
    for yy, blk in [(y, 'water[level=0]'), (y - 1, 'water[level=0]'), (y - 2, 'sand')]:
        w.disk(x, yy, z, 8, blk)
    for k in range(10):
        a = k * math.tau / 10 + .3
        px, pz = x + round(9.5 * math.cos(a)), z + round(9.5 * math.sin(a))
        if k % 2 == 0:w.box(px, y + 1, pz, px, y + 2 + k % 3, pz, 'sugar_cane')
    # palmiers, herbes et petite végétation autour du bassin
    for k in range(9):
        a = k * math.tau / 9 + rng.uniform(-.2, .2); r = rng.randint(10, 13)
        palm(w, x + round(r * math.cos(a)), y, z + round(r * math.sin(a)), rng)
    for _ in range(40):
        a = rng.random() * math.tau; r = rng.uniform(10, 14)
        px, pz = x + round(r * math.cos(a)), z + round(r * math.sin(a))
        if w.get(px, y, pz) == 'minecraft:moss_block' and w.get(px, y + 1, pz) == 'minecraft:air':w.put(px, y + 1, pz, rng.choice(['short_grass', 'fern', 'dandelion']))
    # tentes de caravane autour, ouvertes sur le bassin ; étals et lanternes
    for k, (dx, dz, rot, col) in enumerate([(-20, 0, 1, 'red'), (20, 0, 3, 'orange'), (0, -21, 0, 'yellow'), (-15, 15, 2, 'white')]):
        t = Local(w, x + dx, y, z + dz, rot)
        t.box(-3, 0, -3, 3, 0, 4, 'smooth_sandstone')
        for zz in range(-3, 5):
            for xx in range(-3, 4):
                ry = 5 - abs(xx) - (1 if zz in (-3, 4) else 0)
                if ry > 0:t.p(xx, ry, zz, col + '_wool' if (xx + zz) % 2 else 'white_wool')
        t.box(-2, 1, -2, 2, 3, 3, 'air')
        t.p(-2, 1, 2, 'red_bed[part=head,facing=south]'); t.p(-2, 1, 1, 'red_bed[part=foot,facing=south]')
        t.p(2, 1, 2, 'barrel[facing=up]'); t.p(0, 4, 1, 'lantern[hanging=true]'); t.box(-1, 1, 0, 1, 1, 0, 'orange_carpet')
        t.box(-3, 1, -3, -3, 4, -3, 'spruce_fence'); t.box(3, 1, -3, 3, 4, -3, 'spruce_fence')
    for dx, dz, rot in [(14, 14, 1), (-10, -17, 2)]:stall(w, x + dx, y, z + dz, 3, rot, 'orange')
    for dx, dz in [(-13, 12), (13, -12), (12, 13), (-12, -12)]:lamp(w, x + dx, y + 1, z + dz, 3)
    # feu de camp central et chariot
    w.box(x + 17, y + 1, z + 9, x + 21, y + 1, z + 11, 'dark_oak_planks'); w.box(x + 17, y + 2, z + 9, x + 21, y + 3, z + 9, 'barrel[facing=up]')
    for dx in (17, 21):w.disk(x + dx, y + 1, z + 12, 1.5, 'spruce_planks')
    finish(w, st, ['Oasis du Mirage', 'Halte des caravanes', 'Eau fraîche', 'Village protégé'], sx=-3, sz=st['r'] - 1)


def tomb(w, st):
    x, z, y = st['x'], st['z'], w.site_y[st['id']]
    base = 21
    for lvl in range(30):
        half = base - round(lvl * .7)
        if half < 1:break
        blk = 'smooth_sandstone' if lvl % 6 else 'cut_sandstone'
        w.box(x - half, y + 1 + lvl, z - half, x + half, y + 1 + lvl, z + half, blk)
    w.box(x - 1, y + 29, z - 1, x + 1, y + 31, z + 1, 'gold_block')
    w.put(x, y + 32, z, 'lightning_rod[facing=up]')
    # rampe d'entrée, portique à colonnes et statues gardiennes
    for k in range(8):w.box(x - 3, y + 1 + k // 2, z + base + 1 + (7 - k), x + 3, y + 1 + k // 2, z + base + 1 + (7 - k), 'smooth_sandstone')
    w.box(x - 4, y + 1, z + base - 2, x + 4, y + 1, z + base + 8, 'cut_sandstone')
    for dx in (-5, 5):
        w.box(x + dx, y + 1, z + base + 3, x + dx, y + 9, z + base + 3, 'chiseled_sandstone')
        w.box(x + dx - 1, y + 9, z + base + 2, x + dx + 1, y + 11, z + base + 4, 'gold_block')
        w.box(x + dx, y + 12, z + base + 3, x + dx, y + 12, z + base + 3, 'gilded_blackstone')
    # galerie intérieure : couloir, antichambre à colonnes, caveau et sarcophage
    ent = z + base
    w.box(x - 1, y + 2, z + 6, x + 1, y + 5, ent + 1, 'air')
    for zz in range(z + 6, ent, 3):w.put(x - 1, y + 5, zz, 'lantern[hanging=true]')
    w.box(x - 7, y + 2, z - 7, x + 7, y + 11, z + 6, 'air')
    for dx in (-5, -2, 2, 5):
        for dz in (-5, -1, 3):w.box(x + dx, y + 2, z + dz, x + dx, y + 10, z + dz, 'chiseled_sandstone')
    w.box(x - 7, y + 1, z - 7, x + 7, y + 1, z + 6, 'cut_sandstone')
    w.box(x - 2, y + 2, z - 6, x + 2, y + 3, z - 4, 'gold_block'); w.box(x - 1, y + 4, z - 6, x + 1, y + 4, z - 4, 'black_concrete')
    for dx in (-6, 6):
        w.box(x + dx, y + 2, z - 6, x + dx, y + 3, z - 6, 'gold_block'); w.put(x + dx, y + 4, z - 6, 'soul_lantern')
    for dx in (-6, 6):
        for dz in (-6, 0, 5):w.put(x + dx, y + 2, z + dz, 'flower_pot')
    w.box(x - 6, y + 2, z + 5, x - 4, y + 3, z + 5, 'sandstone_stairs[facing=south]')
    # puits piégé descendant vers un trésor
    w.box(x + 4, y - 8, z - 4, x + 6, y + 1, z - 2, 'air'); w.box(x + 4, y - 9, z - 4, x + 6, y - 9, z - 2, 'gold_block')
    # obélisques d'angle
    for sx in (-1, 1):
        for sz in (-1, 1):
            ox, oz = x + sx * 30, z + sz * 26
            w.box(ox - 1, y + 1, oz - 1, ox + 1, y + 2, oz + 1, 'cut_sandstone')
            w.box(ox, y + 3, oz, ox, y + 12, oz, 'chiseled_sandstone'); w.put(ox, y + 13, oz, 'gold_block')
    finish(w, st, ['Tombeau du Pharaon', 'doré', 'Le soleil y dort', 'depuis mille ans'], sx=-3, sz=base + 9)


def obelisks(w, st):
    x, z, y = st['x'], st['z'], w.site_y[st['id']]
    w.box(x - 4, y, z - 20, x + 4, y, z + 20, 'smooth_sandstone')
    for zz in range(-20, 21):
        w.put(x - 4, y, z + zz, 'cut_sandstone'); w.put(x + 4, y, z + zz, 'cut_sandstone')
    for i, zz in enumerate(range(-16, 17, 6)):
        for sx in (-1, 1):
            ox = x + sx * 8; oz = z + zz
            broken = (i == 3 and sx == 1) or (i == 1 and sx == -1)
            top = 5 if broken else 12 + (i % 2) * 2
            w.box(ox - 2, y + 1, oz - 2, ox + 2, y + 1, oz + 2, 'cut_sandstone')
            w.box(ox - 1, y + 2, oz - 1, ox + 1, y + 6, oz + 1, 'chiseled_sandstone')
            if not broken:
                w.box(ox, y + 7, oz, ox, y + top, oz, 'chiseled_sandstone'); w.put(ox, y + top + 1, oz, 'gold_block')
            else:
                w.put(ox + 2, y + 1, oz + 1, 'sandstone_stairs[facing=west]'); w.put(ox - 2, y + 1, oz - 2, 'cut_sandstone_slab[type=bottom]')
                w.box(ox, y + 7, oz, ox, y + 8, oz, 'chiseled_sandstone')
            if i % 2 == 0:w.put(ox - sx * 3, y + 1, oz, 'lantern')
    # stèle terminale : disque solaire au bout de l'allée
    w.box(x - 5, y + 1, z - 22, x + 5, y + 14, z - 20, 'sandstone')
    w.box(x - 5, y + 1, z - 22, x + 5, y + 2, z - 20, 'cut_red_sandstone')
    # disque solaire vertical, posé bloc par bloc
    for dx in range(-3, 4):
        for dy in range(-3, 4):
            if dx * dx + dy * dy <= 10:w.put(x + dx, y + 9 + dy, z - 19, 'gold_block' if dx * dx + dy * dy < 5 else 'orange_stained_glass')
    finish(w, st, ['Allée des obélisques', 'Les Dunes d’Ignis', 'Le Soleil compte', 'les siècles'], sx=-6, sz=22)
