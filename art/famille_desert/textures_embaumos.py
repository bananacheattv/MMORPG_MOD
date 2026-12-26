#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets de l'Embaumos : bandelette volante (projectile), vase canope (projectile), cercle de glyphes du
rituel, nuage de poussiere maudite au sol, particules de poussiere maudite, oeuf d'apparition.
Usage : python art/famille_desert/textures_embaumos.py"""
import math
import os
import random

from textures_commun import AME, OS, BRONZE, PART, ITEM, img, ent_dir, oeuf, planche

LIN = [(46, 39, 30), (70, 59, 46), (97, 83, 64), (125, 108, 84), (152, 135, 105), (186, 170, 136)]
LAPIS = [(16, 26, 60), (24, 41, 94), (35, 62, 136), (52, 89, 176)]
MAUDIT = [(20, 16, 28), (38, 30, 52), (60, 48, 78), (88, 74, 106), (120, 106, 136)]


def bandelette():
    """Bandelette 32 x 8 : ruban de lin ondulant, bords effiloches, glyphes d'ame peints, bout dechire."""
    im = img(32, 8)
    p = im.load()
    rnd = random.Random(2)
    for x in range(32):
        c = 3.5 + 1.2 * math.sin(x * 0.45)
        for y in range(8):
            d = abs(y - c)
            if d <= 2.2 and not (x > 26 and rnd.random() < (x - 26) / 7):
                k = 5 if d < 0.8 else 4 if d < 1.6 else 2
                p[x, y] = LIN[k] + (255,)
        if x % 7 == 3:
            yy = int(round(c))
            p[x, yy] = AME[4] + (255,)
            if 0 <= yy - 1 < 8:
                p[x, yy - 1] = AME[3] + (255,)
    im.save(os.path.join(ent_dir('embaumos'), 'bandelette.png'))


def jarre():
    """Vase canope 16 x 16 : panse d'albatre bandee de lapis, couvercle de bronze a oreilles, yeux d'ame."""
    im = img(16, 16)
    p = im.load()
    for y in range(16):
        for x in range(16):
            if y >= 6:
                w = 4.6 - abs(y - 10.5) * 0.25
                if abs(x - 7.5) <= w:
                    col = OS[5] if x < 7 else OS[4]
                    if y in (8, 9):
                        col = LAPIS[3] if (x % 2) else BRONZE[4]
                    if abs(x - 7.5) > w - 1:
                        col = OS[2]
                    p[x, y] = col + (255,)
            elif y >= 1:
                w = 3.5 if y > 2 else 2.5
                if abs(x - 7.5) <= w:
                    p[x, y] = (BRONZE[4] if x < 8 else BRONZE[3]) + (255,)
    for x, y in ((4, 0), (5, 0), (10, 0), (11, 0), (4, 1), (11, 1)):
        p[x, y] = BRONZE[2] + (255,)
    p[6, 3] = AME[4] + (255,)
    p[9, 3] = AME[4] + (255,)
    im.save(os.path.join(ent_dir('embaumos'), 'jarre.png'))


def glyphes():
    """Cercle rituel 64 x 64 : double anneau, glyphes geometriques (yeux, ankh-croix, scarabees stylises) entre les anneaux,
    etoile a huit branches au centre."""
    im = img(64, 64)
    p = im.load()
    c = 31.5
    rnd = random.Random(8)
    for y in range(64):
        for x in range(64):
            r = math.hypot(x - c, y - c)
            a = math.atan2(y - c, x - c)
            if 29.3 <= r <= 31 or 20.5 <= r <= 21.5:
                p[x, y] = AME[4 if r > 30 or r < 21 else 3] + (255,)
            elif r < 20 and abs(math.sin(4 * a)) < 0.06 * (20 - r) / 6 and r > 3:
                p[x, y] = AME[3] + (200,)
            elif r < 4.5:
                p[x, y] = AME[5 if r < 2 else 4] + (255,)
    shapes = [['.###.', '#.#.#', '.###.'], ['.#.', '###', '.#.', '.#.'], ['#.#', '.#.', '###', '.#.'], ['##.##', '.###.', '..#..']]
    for i in range(12):
        a = i * math.tau / 12
        sh = shapes[i % len(shapes)]
        cx, cy = c + math.cos(a) * 25.3, c + math.sin(a) * 25.3
        for j, row in enumerate(sh):
            for k, ch in enumerate(row):
                if ch == '#':
                    x, y = int(round(cx - len(row) / 2 + k)), int(round(cy - len(sh) / 2 + j))
                    p[x, y] = AME[4 if rnd.random() < 0.7 else 5] + (255,)
    im.save(os.path.join(ent_dir('embaumos'), 'glyphes.png'))


def nuage():
    """Nuage maudit au sol 64 x 64 : volutes sombres violacees, cranes de fumee, lueurs d'ame eparses."""
    im = img(64, 64)
    p = im.load()
    rnd = random.Random(12)
    blobs = [(31.5 + rnd.uniform(-13, 13), 31.5 + rnd.uniform(-13, 13), rnd.uniform(10, 16)) for _ in range(12)]
    for y in range(64):
        for x in range(64):
            r = math.hypot(x - 31.5, y - 31.5) / 31.0
            if r > 1:
                continue
            v = sum(max(0.0, 1 - math.hypot(x - bx, y - by) / br) for bx, by, br in blobs)
            v *= (1 - r) ** 0.5
            if v > 0.25:
                k = 4 if v > 1.4 else 3 if v > 0.9 else 2 if v > 0.5 else 1
                p[x, y] = MAUDIT[k] + (int(255 * min(0.95, v * 0.9)),)
            if rnd.random() < 0.01 and r < 0.8:
                p[x, y] = AME[4] + (255,)
    im.save(os.path.join(ent_dir('embaumos'), 'nuage.png'))


def poussiere():
    """Poussiere maudite 8 x 8 (flipbook 4 images) : bouffee sombre qui se dilate et s'effiloche, coeur d'ame."""
    for i in range(4):
        im = img(8, 8)
        p = im.load()
        rnd = random.Random(60 + i)
        rad = 1.8 + i * 0.7
        for y in range(8):
            for x in range(8):
                d = math.hypot(x - 3.5, y - 3.5)
                if d <= rad and rnd.random() < 1.2 - d / rad * (0.5 + i * 0.15):
                    k = 4 if d < rad * 0.35 else 3 if d < rad * 0.7 else 2
                    p[x, y] = MAUDIT[k] + (int(255 * (1 - i * 0.18)),)
        if i < 2:
            p[3, 3] = AME[4] + (255,)
        im.save(os.path.join(PART, f'poussiere_{i}.png'))


if __name__ == '__main__':
    os.makedirs(PART, exist_ok=True)
    os.makedirs(ITEM, exist_ok=True)
    bandelette()
    jarre()
    glyphes()
    nuage()
    poussiere()
    oeuf('embaumos', LIN[1:5], [LAPIS[3], BRONZE[4]],
         [(5, 3, LAPIS[3]), (6, 3, BRONZE[4]), (7, 3, LAPIS[3]), (8, 3, BRONZE[4]), (9, 3, LAPIS[3]), (10, 3, BRONZE[4]),
          (6, 5, OS[6]), (7, 5, OS[6]), (8, 5, OS[6]), (9, 5, OS[6]), (6, 6, (10, 8, 6)), (9, 6, (10, 8, 6)), (7, 6, AME[4]), (8, 6, AME[4]),
          (7, 7, OS[5]), (8, 7, OS[5]), (7, 9, AME[3]), (8, 9, AME[3]), (7, 10, BRONZE[4]), (8, 10, BRONZE[4])])
    d = ent_dir('embaumos')
    planche('embaumos', [os.path.join(d, n) for n in ('bandelette.png', 'jarre.png', 'glyphes.png', 'nuage.png')]
            + [os.path.join(PART, f'poussiere_{i}.png') for i in range(4)] + [os.path.join(ITEM, 'embaumos_spawn_egg.png')])
