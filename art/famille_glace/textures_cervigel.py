#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets du Cervigel : pic de glace (faces des cristaux), fissure de givre au sol, oeuf d'apparition.
Usage : python art/famille_glace/textures_cervigel.py"""
import math
import os
import random

from textures_commun import GIVRE, GLACE, FOURRURE, PEAU, PART, ITEM, img, ent_dir, oeuf, planche


def pic():
    """Face de pic 16 x 32 (pointe en haut) : glace bleue profonde a la base, aretes claires, veines de givre, pointe blanche."""
    im = img(16, 32)
    p = im.load()
    rnd = random.Random(5)
    for y in range(32):
        k = y / 31.0                                   # 0 = pointe, 1 = base
        for x in range(16):
            edge = min(x, 15 - x)
            lvl = 5.6 - 4.2 * k + (0.9 if edge == 0 else 0.4 if edge == 1 else 0.0) + rnd.uniform(-0.4, 0.4)
            if abs(x - 7.5 + (y % 9) * 0.3 - 1.2) < 0.6 and 6 < y < 28:
                lvl += 1.2                            # veine de givre
            c = GLACE[max(0, min(6, int(round(lvl))))]
            a = 255 if k > 0.15 else 235
            p[x, y] = c + (a,)
    im.save(os.path.join(ent_dir('cervigel'), 'pic.png'))


def fissure():
    """Fissure de givre au sol 32 x 32 (additif) : craquelure lumineuse ramifiee le long de l'axe vertical, halo diffus."""
    im = img(32, 32)
    p = im.load()
    rnd = random.Random(11)
    pts = []
    x = 16.0
    for y in range(32):
        x += rnd.uniform(-1.1, 1.1)
        x = max(11, min(20, x))
        pts.append((x, y))
        if rnd.random() < 0.22:                       # branche laterale
            bx, by, dx = x, y, rnd.choice((-1, 1))
            for s in range(rnd.randint(3, 7)):
                bx += dx * rnd.uniform(0.6, 1.2)
                by += rnd.uniform(-0.6, 0.9)
                pts.append((bx, by))
    for yy in range(32):
        for xx in range(32):
            dmin = min(math.hypot(xx - px, yy - py) for px, py in pts)
            if dmin < 0.7:
                c, a = GIVRE[5], 255
            elif dmin < 1.5:
                c, a = GIVRE[3], 230
            elif dmin < 3.5:
                c, a = GIVRE[1], int(150 * (1 - (dmin - 1.5) / 2.0))
            else:
                continue
            p[xx, yy] = c + (a,)
    im.save(os.path.join(ent_dir('cervigel'), 'fissure.png'))


if __name__ == '__main__':
    os.makedirs(ITEM, exist_ok=True)
    pic()
    fissure()
    oeuf('cervigel', FOURRURE[2:6], [FOURRURE[6], GLACE[4]],
         [(6, 2, GIVRE[4]), (9, 2, GIVRE[4]), (6, 3, GIVRE[3]), (9, 3, GIVRE[3]), (5, 3, GIVRE[2]), (10, 3, GIVRE[2]),
          (7, 6, PEAU[1]), (8, 6, PEAU[1]), (6, 7, GIVRE[4]), (9, 7, GIVRE[4]), (7, 9, PEAU[2]), (8, 9, PEAU[2])])
    d = ent_dir('cervigel')
    planche('cervigel', [os.path.join(d, 'pic.png'), os.path.join(d, 'fissure.png')] +
            [os.path.join(PART, f'{n}_{i}.png') for n in ('flocon', 'neige', 'eclat', 'givre', 'souffle') for i in range(4)] +
            [os.path.join(ITEM, 'cervigel_spawn_egg.png')])
