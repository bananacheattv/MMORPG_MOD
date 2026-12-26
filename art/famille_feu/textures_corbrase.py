#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets du Corbrase : plume de braise (projectile), flamme basse de la trainee, oeuf d'apparition.
Usage : python art/famille_feu/textures_corbrase.py"""
import math
import os
import random

from textures_commun import MAGMA, BASALTE, OBSI, LAITON, PART, ITEM, img, ent_dir, oeuf, planche

PLUME = [(8, 6, 7), (17, 13, 14), (27, 21, 23), (39, 30, 32), (53, 40, 41)]


def plume():
    """Plume 32 x 8 (u : 0 = pointe qui avance, 1 = calamus ; v en travers) : vexille noire de suie, rachis clair, bord et
    pointe en braise qui eclairent."""
    im = img(32, 8)
    p = im.load()
    rnd = random.Random(4)
    for x in range(32):
        u = x / 31
        half = 3.4 * math.sin(math.pi * min(1.0, u * 1.25 + 0.05)) if u < 0.85 else 0.6
        for y in range(8):
            d = abs(y - 3.5)
            if d > half:
                continue
            edge = half - d
            if y in (3, 4) and u > 0.1:
                col = LAITON[4] if u > 0.85 else PLUME[4]
            elif edge < 0.9 or u < 0.18:
                col = MAGMA[5] if u < 0.12 else MAGMA[4] if edge < 0.5 else MAGMA[3]
            else:
                col = PLUME[rnd.choice((1, 2, 2, 3))]
                if (x + y) % 5 == 0:
                    col = PLUME[0]
            p[x, y] = col + (255,)
    im.save(os.path.join(ent_dir('corbrase'), 'plume.png'))


def flammeche():
    """Flammes basses 32 x 16 (additif, se repete en u ; v = 0 en haut) : petites langues irregulieres, base rouge."""
    im = img(32, 16)
    p = im.load()
    for x in range(32):
        top = 3 + 6 * (0.5 + 0.5 * math.sin(x * 2 * math.pi / 32 * 4)) + 3 * (0.5 + 0.5 * math.sin(x * 2 * math.pi / 32 * 9 + 2))
        for y in range(16):
            if y < top:
                continue
            h = (y - top) / (16 - top)
            k = 2 if h > 0.85 else 3 if h > 0.6 else 4 if h > 0.35 else 5 if h > 0.12 else 6
            p[x, y] = MAGMA[k] + (255,)
    im.save(os.path.join(ent_dir('corbrase'), 'flammeche.png'))


if __name__ == '__main__':
    os.makedirs(PART, exist_ok=True)
    os.makedirs(ITEM, exist_ok=True)
    plume()
    flammeche()
    oeuf('corbrase', [PLUME[1], PLUME[2], PLUME[3], PLUME[4]], [MAGMA[3], OBSI[3]],
         [(5, 5, MAGMA[5]), (10, 5, MAGMA[5]), (7, 7, OBSI[3]), (8, 7, OBSI[3]), (7, 8, LAITON[4]), (8, 8, LAITON[4]), (8, 9, OBSI[2]),
          (4, 11, MAGMA[4]), (5, 12, MAGMA[3]), (11, 11, MAGMA[4]), (10, 12, MAGMA[3]), (7, 13, MAGMA[2]), (8, 13, MAGMA[2]),
          (7, 3, MAGMA[5]), (8, 2, MAGMA[4])])
    d = ent_dir('corbrase')
    planche('corbrase', [os.path.join(d, f) for f in ('plume.png', 'flammeche.png')] + [os.path.join(ITEM, 'corbrase_spawn_egg.png')])
