#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets du Fendith : taillade (croissant de neant, u = le long de l'arc, v = du bord exterieur vers
l'interieur), vortex du tourbillon, oeuf d'apparition. Usage : python art/famille_end/textures_fendith.py"""
import math
import os
import random

from textures_commun import VIDE, OBSI, CHORUS, PIERRE, PURPUR, PART, ITEM, img, ent_dir, oeuf, planche


def taillade():
    """Taillade 64 x 16 : fil blanc net au bord exterieur, voile violet qui s'estompe vers l'interieur et vers les bouts."""
    im = img(64, 16)
    p = im.load()
    rnd = random.Random(61)
    for y in range(16):
        for x in range(64):
            u = x / 63.0
            ends = math.sin(math.pi * u) ** 0.6
            k = y / 15.0
            if k < 0.12:
                col, al = VIDE[5], 255
            elif k < 0.3:
                col, al = VIDE[4], 235
            else:
                col, al = VIDE[3] if k < 0.55 else VIDE[2], int(220 * (1 - k) ** 1.3)
            al = int(al * ends)
            if rnd.random() < 0.02 and k < 0.6:
                col, al = CHORUS[5], 255
            if al > 4:
                p[x, y] = col + (al,)
    im.save(os.path.join(ent_dir('fendith'), 'taillade.png'))


def vortex():
    """Vortex 64 x 64 : quatre bras de neant en spirale, coeur sombre."""
    im = img(64, 64)
    p = im.load()
    for y in range(64):
        for x in range(64):
            dx, dy = x - 31.5, y - 31.5
            r = math.hypot(dx, dy) / 31.5
            if r > 1 or r < 0.2:
                continue
            a = math.atan2(dy, dx)
            arm = 0.5 + 0.5 * math.cos(4 * a - 9 * r)
            fade = min(1, (1 - r) / 0.25) * min(1, (r - 0.2) / 0.2)
            if arm > 0.75:
                col = VIDE[4] if arm > 0.9 else VIDE[3]
            elif arm > 0.45:
                col = VIDE[2]
            else:
                continue
            p[x, y] = col + (int(240 * fade * arm),)
    im.save(os.path.join(ent_dir('fendith'), 'vortex.png'))


if __name__ == '__main__':
    os.makedirs(PART, exist_ok=True)
    os.makedirs(ITEM, exist_ok=True)
    taillade()
    vortex()
    oeuf('fendith', OBSI[1:5], [PURPUR[3], VIDE[3]],
         [(6, 5, VIDE[5]), (7, 5, VIDE[5]), (8, 5, VIDE[5]), (9, 5, VIDE[5]), (5, 2, CHORUS[4]), (10, 2, CHORUS[4]),
          (4, 9, VIDE[4]), (5, 10, VIDE[4]), (11, 9, VIDE[4]), (10, 10, VIDE[4]), (7, 12, PIERRE[4]), (8, 12, PIERRE[4])])
    d = ent_dir('fendith')
    planche('fendith', [os.path.join(d, n + '.png') for n in ('taillade', 'vortex')] + [os.path.join(ITEM, 'fendith_spawn_egg.png')])
