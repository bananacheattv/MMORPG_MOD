#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets de Pharaos : crane d'ame (projectile), sables mouvants au sol, pic d'os (obelisques), colonne du
rayon solaire, oeuf d'apparition.
Usage : python art/famille_desert/textures_pharaos.py"""
import math
import os
import random

from textures_commun import AME, OS, BRONZE, PART, ITEM, img, ent_dir, oeuf, planche

LAPIS = [(16, 26, 60), (24, 41, 94), (35, 62, 136), (52, 89, 176)]
SABLE = [(79, 55, 33), (112, 80, 47), (148, 105, 62), (184, 135, 81), (214, 167, 106), (236, 201, 141)]


def crane():
    """Crane d'ame 16 x 16 : crane blanchi, orbites ou brule l'ame, machoire dentee, aura turquoise."""
    im = img(16, 16)
    p = im.load()
    for y in range(16):
        for x in range(16):
            d = math.hypot((x - 7.5) / 6.5, (y - 6.5) / 6.0)
            if d <= 1.0 and y <= 11:
                p[x, y] = (OS[5] if x < 8 else OS[4]) + (255,)
                if d > 0.85:
                    p[x, y] = OS[2] + (255,)
            elif 4 <= x <= 11 and 11 < y <= 14:
                p[x, y] = (OS[4] if (x + y) % 2 else OS[3]) + (255,)
    for cx in (5, 10):
        for dy in range(3):
            for dx in range(-1, 1):
                p[cx + dx, 6 + dy] = (10, 8, 6, 255)
        p[cx - 1 if cx == 5 else cx, 7] = AME[5] + (255,)
        p[cx if cx == 5 else cx - 1, 7] = AME[4] + (255,)
    p[7, 10] = (10, 8, 6, 255)
    p[8, 10] = (10, 8, 6, 255)
    for x in range(5, 11):
        p[x, 12] = (10, 8, 6, 255) if x % 2 else OS[6] + (255,)
    for x in range(4, 12):
        p[x, 1] = AME[3] + (255,)
    im.save(os.path.join(ent_dir('pharaos'), 'crane.png'))


def sables():
    """Sables mouvants 64 x 64 : tourbillon de sable en spirale qui s'enfonce, centre sombre, grains clairs."""
    im = img(64, 64)
    p = im.load()
    rnd = random.Random(31)
    for y in range(64):
        for x in range(64):
            dx, dy = x - 31.5, y - 31.5
            r = math.hypot(dx, dy) / 31.0
            if r > 1:
                continue
            a = math.atan2(dy, dx)
            s = math.sin(3 * a + r * 11.0)
            k = 2 + int(2.5 * (0.5 + 0.5 * s) * r + 1.0 * r)
            if r < 0.18:
                k = 0 if r < 0.1 else 1
            if rnd.random() < 0.04:
                k = min(5, k + 2)
            alpha = 255 if r < 0.85 else int(255 * (1 - r) / 0.15)
            p[x, y] = SABLE[max(0, min(5, k))] + (alpha,)
    im.save(os.path.join(ent_dir('pharaos'), 'sables.png'))


def pic():
    """Pic d'os 16 x 32 : grand os effile vers le haut, fissures d'ame, base de sable eclate."""
    im = img(16, 32)
    p = im.load()
    rnd = random.Random(5)
    for y in range(32):
        w = 0.5 + 6.5 * (y / 31.0) ** 0.8
        for x in range(16):
            d = abs(x - 7.5)
            if d <= w:
                col = OS[5] if x < 7.5 else OS[3]
                if d > w - 1:
                    col = OS[2]
                if y > 4 and rnd.random() < 0.04:
                    col = AME[4]
                p[x, y] = col + (255,)
    for y in range(26, 32):
        for x in range(16):
            if rnd.random() < 0.5:
                p[x, y] = SABLE[rnd.randint(2, 4)] + (255,)
    for y in range(8, 24, 5):
        p[7, y] = AME[3] + (255,)
        p[8, y + 1] = AME[4] + (255,)
    im.save(os.path.join(ent_dir('pharaos'), 'pic.png'))


def rayon():
    """Colonne de lumiere 16 x 64 : coeur blanc, bords turquoise, stries verticales qui defilent."""
    im = img(16, 64)
    p = im.load()
    for y in range(64):
        for x in range(16):
            d = abs(x - 7.5) / 7.5
            v = (1 - d) ** 1.5 * (0.75 + 0.25 * math.sin(y * 0.6 + x))
            if v < 0.05:
                continue
            col = AME[5] if v > 0.7 else AME[4] if v > 0.4 else AME[3]
            p[x, y] = col + (int(255 * min(1.0, v * 1.3)),)
    im.save(os.path.join(ent_dir('pharaos'), 'rayon.png'))


if __name__ == '__main__':
    os.makedirs(PART, exist_ok=True)
    os.makedirs(ITEM, exist_ok=True)
    crane()
    sables()
    pic()
    rayon()
    oeuf('pharaos', [LAPIS[1], LAPIS[2], LAPIS[3], BRONZE[3]], [BRONZE[5], BRONZE[4]],
         [(5, 3, BRONZE[5]), (6, 3, LAPIS[3]), (7, 3, BRONZE[5]), (8, 3, LAPIS[3]), (9, 3, BRONZE[5]), (10, 3, LAPIS[3]),
          (6, 5, BRONZE[5]), (7, 5, BRONZE[5]), (8, 5, BRONZE[5]), (9, 5, BRONZE[5]), (6, 6, AME[4]), (9, 6, AME[4]), (7, 6, BRONZE[4]), (8, 6, BRONZE[4]),
          (7, 7, OS[5]), (8, 7, OS[5]), (7, 9, BRONZE[4]), (8, 9, BRONZE[4]), (7, 10, LAPIS[3]), (8, 10, LAPIS[3]), (7, 11, BRONZE[4]), (8, 11, BRONZE[4])])
    d = ent_dir('pharaos')
    planche('pharaos', [os.path.join(d, n) for n in ('crane.png', 'sables.png', 'pic.png', 'rayon.png')] + [os.path.join(ITEM, 'pharaos_spawn_egg.png')])
