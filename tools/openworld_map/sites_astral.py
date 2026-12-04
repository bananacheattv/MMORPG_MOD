"""Éclats d'Astréon : anneau stellaire, cratère de la comète, jardin des éclats."""
import math, random
import numpy as np
from architecture import Local, sign, lamp, crystal
from sitelib import finish, ring, arch
from world import SEED

def starring(w, st):
    x, z, y = st['x'], st['z'], w.site_y[st['id']]
    rng = random.Random(SEED + 541)
    # parvis circulaire à trois marches, symboles stellaires incrustés
    for k, (r, blk) in enumerate([(21, 'polished_blackstone_bricks'), (18, 'purpur_block'), (15, 'smooth_quartz')]):w.disk(x, y + k, z, r, blk)
    for r in (6, 11):w.disk(x, y + 3, z, r, 'amethyst_block', r - 1)
    for k in range(8):
        a = k * math.tau / 8; w.line((x, y + 3, z), (x + round(14 * math.cos(a)), y + 3, z + round(14 * math.sin(a))), 'gold_block' if k % 2 == 0 else 'quartz_block')
    # anneau vertical de 11 blocs de rayon, tube de 2 : amétrine et purpur, pointes d'obsidienne
    for a in np.linspace(0, math.tau, 360, endpoint=False):
        px, py = 11.5 * math.cos(a), 12.5 + 11.5 * math.sin(a)
        blk = 'purpur_pillar' if int(a / math.tau * 24) % 3 == 0 else 'amethyst_block'
        w.sphere(x + px, y + 4 + py, z, 1.5, 1.5, 1.5, blk)
    for k in range(12):
        a = k * math.tau / 12; w.sphere(x + 11.5 * math.cos(a), y + 16.5 + 11.5 * math.sin(a), z, 1.2, 1.2, 1.2, 'sea_lantern' if k % 3 == 0 else 'crying_obsidian')
    # voile d'énergie au centre : verre teinté en disque, noyau de lumière
    for dx in range(-10, 11):
        for dy in range(-10, 11):
            d = dx * dx + dy * dy
            if d <= 100:w.put(x + dx, y + 16 + dy, z, 'tinted_glass' if d > 12 else 'sea_lantern' if d <= 2 else 'purple_stained_glass')
    # piliers-obélisques et cristaux autour du parvis
    for k in range(6):
        a = k * math.tau / 6 + .5; px, pz = x + round(19 * math.cos(a)), z + round(19 * math.sin(a))
        w.box(px - 1, y + 3, pz - 1, px + 1, y + 11, pz + 1, 'purpur_pillar'); crystal(w, px, y + 12, pz, 2, 9)
    for dz in range(23, 33):w.box(x - 2, y, z + dz, x + 2, y, z + dz, 'purpur_block')
    finish(w, st, ['Anneau stellaire', 'Éclats d’Astréon', 'Il s’ouvre', 'quand les astres s’alignent'], sx=-4, sz=34)

def crater(w, st):
    x, z, y = st['x'], st['z'], w.site_y[st['id']]
    rng = random.Random(SEED + 542)
    # cuvette d'impact : bol sculpté à même le sol, lèvre relevée de blocs fondus
    R = 24
    for dz in range(-R - 6, R + 7):
        for dx in range(-R - 6, R + 7):
            d = math.hypot(dx, dz)
            if d > R + 6:continue
            depth = 0 if d > R else round(11 * (1 - (d / R) ** 2))
            rim = 0 if d < R - 2 or d > R + 5 else round(3 * math.sin((d - (R - 2)) / 7 * math.pi))
            top = y - depth + rim
            w.box(x + dx, y - 14, z + dz, x + dx, top - 1, z + dz, 'end_stone')
            w.box(x + dx, top, z + dz, x + dx, y + 6, z + dz, 'air')
            blk = 'obsidian' if d < 6 else 'blackstone' if d < 12 else 'magma_block' if (dx * 7 + dz * 3) % 11 == 0 and d < 18 else 'end_stone' if d < R else 'purple_terracotta'
            w.put(x + dx, top, z + dz, blk)
    # la comète : noyau de cristaux incandescents encastré au fond, panache de poussière
    cy = y - 10
    w.sphere(x, cy + 3, z, 5, 4, 5, 'crying_obsidian'); w.sphere(x, cy + 4, z, 3, 3, 3, 'magma_block'); w.sphere(x, cy + 6, z, 1.5, 1.5, 1.5, 'sea_lantern')
    for k in range(9):
        a = k * math.tau / 9; crystal(w, x + round(7 * math.cos(a)), cy + 2, z + round(7 * math.sin(a)), 2, 6 + k % 4)
    # rampe en spirale pour descendre
    for i in range(140):
        a = i * .08; r = R - 3 - i * 0.03; d = i * 11 / 140; px, pz = x + round(r * math.cos(a)), z + round(r * math.sin(a))
        top = y - round(11 * (1 - (r / R) ** 2)) + 0
        w.box(px - 1, top, pz - 1, px + 1, top, pz + 1, 'polished_blackstone_bricks')
    # débris projetés autour de la cuvette
    for _ in range(26):
        a = rng.random() * math.tau; r = rng.uniform(R + 2, R + 12); px, pz = x + r * math.cos(a), z + r * math.sin(a)
        w.sphere(px, w.ground(int(px), int(pz)) + 1, pz, rng.randint(1, 2), rng.randint(1, 2), rng.randint(1, 2), 'blackstone')
    finish(w, st, ['Cratère de la Comète', 'Chute d’une étoile', 'La roche chante', 'encore la nuit'], sx=-4, sz=R + 8)

def garden(w, st):
    x, z, y = st['x'], st['z'], w.site_y[st['id']]
    rng = random.Random(SEED + 543)
    w.disk(x, y, z, 24, 'end_stone'); w.disk(x, y, z, 20, 'purple_terracotta', 19)
    # jardin en couronnes : trois cercles concentriques d'éclats de tailles croissantes
    for k, (r, n, h) in enumerate([(7, 5, 8), (13, 8, 12), (19, 11, 16)]):
        for i in range(n):
            a = i * math.tau / n + k * .4
            crystal(w, x + round(r * math.cos(a)), y + 1, z + round(r * math.sin(a)), 2 + k // 2, h + (i % 3) * 3)
    # arche de cristal et bassin d'eau lumineuse
    arch(w, x, y + 1, z - 22, 6, 12, 2, 'amethyst_block', 'x', 2)
    w.disk(x, y, z, 3.5, 'water[level=0]'); w.disk(x, y - 1, z, 3.5, 'blackstone')
    for k in range(8):
        a = k * math.tau / 8; w.put(x + round(3 * math.cos(a)), y + 1, z + round(3 * math.sin(a)), 'end_rod[facing=up]')
    for _ in range(50):
        a = rng.random() * math.tau; r = rng.uniform(3, 20); px, pz = x + round(r * math.cos(a)), z + round(r * math.sin(a))
        if w.get(px, y + 1, pz) == 'minecraft:air':w.put(px, y + 1, pz, rng.choice(['small_amethyst_bud[facing=up]', 'medium_amethyst_bud[facing=up]', 'end_rod[facing=up]']))
    finish(w, st, ['Jardin des Éclats', 'Rien n’y pousse', 'que la lumière', ''], sx=-3, sz=26)
