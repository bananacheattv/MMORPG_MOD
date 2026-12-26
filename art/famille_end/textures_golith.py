#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets du Golith : rocher (face de bloc de pierre de l'End fendue), pic d'obsidienne, onde de pierre,
oeuf d'apparition. Usage : python art/famille_end/textures_golith.py"""
import math
import os
import random

from textures_commun import VIDE, OBSI, CHORUS, PIERRE, PART, ITEM, img, ent_dir, oeuf, planche


def rocher():
    """Face de rocher 16 x 16 : pierre de l'End tachetee, bord sombre, fissure de neant."""
    im = img(16, 16)
    p = im.load()
    rnd = random.Random(41)
    for y in range(16):
        for x in range(16):
            k = 2 + (rnd.random() < 0.35) - (rnd.random() < 0.2)
            if x in (0, 15) or y in (0, 15):
                k = 1
            p[x, y] = PIERRE[k] + (255,)
    x = 5
    for y in range(2, 14):                               # fissure qui serpente
        x = max(2, min(13, x + rnd.choice((-1, 0, 1))))
        p[x, y] = VIDE[3] + (255,)
        if y % 4 == 0:
            p[x + 1, y] = VIDE[2] + (255,)
    im.save(os.path.join(ent_dir('golith'), 'rocher.png'))


def pic():
    """Pic d'obsidienne 16 x 32 : lame etoilee, arete violette, pointe de neant, base de pierre cassee."""
    im = img(16, 32)
    p = im.load()
    rnd = random.Random(43)
    for y in range(32):
        half = 1 + (y / 31) * 6.5
        for x in range(16):
            dx = abs(x - 7.5)
            if dx > half:
                continue
            k = dx / half
            if y < 4:
                col = VIDE[4] if y < 2 else VIDE[3]
            elif y > 27:
                col = PIERRE[1 + (rnd.random() < 0.4)]
            elif k < 0.15:
                col = VIDE[2]
            elif k < 0.6:
                col = OBSI[3] if rnd.random() > 0.05 else VIDE[5]
            else:
                col = OBSI[1]
            p[x, y] = col + (255,)
    im.save(os.path.join(ent_dir('golith'), 'pic.png'))


def onde():
    """Onde de pierre 64 x 64 : anneau de poussiere de pierre de l'End, bord net, eclats sombres."""
    im = img(64, 64)
    p = im.load()
    rnd = random.Random(47)
    for y in range(64):
        for x in range(64):
            r = math.hypot(x - 31.5, y - 31.5) / 31.5
            a = math.atan2(y - 31.5, x - 31.5)
            edge = 0.95 + 0.04 * math.sin(a * 11)
            if r > edge or r < 0.5:
                continue
            k = (r - 0.5) / (edge - 0.5)
            col = PIERRE[4] if k > 0.85 else PIERRE[3] if k > 0.6 else PIERRE[2]
            al = int(255 * min(1, k * 1.3))
            if rnd.random() < 0.05:
                col, al = OBSI[2], 255
            p[x, y] = col + (al,)
    im.save(os.path.join(ent_dir('golith'), 'onde.png'))


if __name__ == '__main__':
    os.makedirs(PART, exist_ok=True)
    os.makedirs(ITEM, exist_ok=True)
    rocher()
    pic()
    onde()
    oeuf('golith', PIERRE[1:5], [OBSI[2], VIDE[3]],
         [(6, 5, VIDE[4]), (9, 5, VIDE[4]), (5, 3, CHORUS[4]), (10, 3, CHORUS[4]), (7, 9, OBSI[1]), (8, 9, OBSI[1]),
          (6, 11, OBSI[2]), (9, 11, OBSI[2]), (7, 12, VIDE[3]), (8, 12, VIDE[3])])
    d = ent_dir('golith')
    planche('golith', [os.path.join(d, n + '.png') for n in ('rocher', 'pic', 'onde')] + [os.path.join(ITEM, 'golith_spawn_egg.png')])
