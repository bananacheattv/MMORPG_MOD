#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets du Vautros : plume d'os (projectile), parois de la tempete de sable (bande qui se repete en
largeur), spirale de sable au sol, oeuf d'apparition. Usage : python art/famille_desert/textures_vautros.py"""
import math
import os
import random

from textures_commun import AME, OS, SABLE, BRONZE, PART, ITEM, img, ent_dir, oeuf, planche

LIN = [(46, 39, 30), (70, 59, 46), (97, 83, 64), (125, 108, 84), (152, 135, 105)]


def plume():
    """Plume d'os 32 x 8, pointe a gauche : pointe d'ame, rachis d'os, barbes de lin effilochees."""
    im = img(32, 8)
    p = im.load()
    rnd = random.Random(5)
    for x in range(32):
        half = 3.4 * math.sin(min(1.0, x / 24.0) * math.pi * 0.5) if x < 28 else 1
        for y in range(8):
            d = abs(y - 3.5)
            if d <= half and not (x > 6 and rnd.random() < 0.12 and d > 1):
                k = 4 if d < 1 else (3 if (x + y) % 3 else 2)
                p[x, y] = LIN[k] + (255,)
        p[x, 3] = OS[5] + (255,)
        p[x, 4] = OS[3] + (255,)
    for x in range(0, 5):
        for y in range(3 - x // 2, 5 + x // 2):
            p[x, y] = (AME[4] if x < 2 else AME[3]) + (255,)
    im.save(os.path.join(ent_dir('vautros'), 'plume.png'))


def paroi():
    """Paroi de la tempete 64 x 32 : trainees de sable obliques plus ou moins denses, bords transparents (rendu additif)."""
    im = img(64, 32)
    p = im.load()
    rnd = random.Random(9)
    streaks = [(rnd.uniform(0, 64), rnd.uniform(0.5, 2.2), rnd.uniform(0.4, 1.0)) for _ in range(26)]
    for y in range(32):
        v = math.sin(math.pi * y / 31.0) ** 0.7
        for x in range(64):
            a = 0.0
            for x0, w, s in streaks:
                xx = (x - x0 - y * 0.6) % 64
                dd = min(xx, 64 - xx)
                if dd < w:
                    a = max(a, s * (1 - dd / w))
            a *= v
            if a > 0.05:
                k = 5 if a > 0.8 else 4 if a > 0.55 else 3
                p[x, y] = SABLE[k] + (int(255 * min(1.0, a)),)
    im.save(os.path.join(ent_dir('vautros'), 'paroi.png'))


def spirale():
    """Spirale de sable au sol 64 x 64 : bras enroules vers le centre, grains, oeil sombre."""
    im = img(64, 64)
    p = im.load()
    rnd = random.Random(3)
    for y in range(64):
        for x in range(64):
            dx, dy = x - 31.5, y - 31.5
            r = math.hypot(dx, dy) / 31.0
            if r > 1.0:
                continue
            a = math.atan2(dy, dx)
            arm = 0.5 + 0.5 * math.cos(3 * a + r * 9.0)
            al = arm * (1 - r) ** 0.6 * 1.2
            if r < 0.12:
                p[x, y] = SABLE[0] + (200,)
                continue
            if al > 0.15 or rnd.random() < 0.04 * (1 - r):
                k = 5 if arm > 0.85 else 4 if arm > 0.6 else 3
                p[x, y] = SABLE[k] + (int(255 * min(1.0, al + 0.2)),)
    im.save(os.path.join(ent_dir('vautros'), 'spirale.png'))


if __name__ == '__main__':
    os.makedirs(PART, exist_ok=True)
    os.makedirs(ITEM, exist_ok=True)
    plume()
    paroi()
    spirale()
    oeuf('vautros', LIN[1:5], [OS[5], SABLE[4]],
         [(7, 3, OS[6]), (8, 3, OS[6]), (7, 4, (10, 8, 6)), (8, 4, OS[5]), (9, 4, BRONZE[4]), (10, 5, BRONZE[3]),
          (3, 8, OS[5]), (4, 7, OS[5]), (5, 7, OS[5]), (6, 8, OS[5]), (9, 8, OS[5]), (10, 7, OS[5]), (11, 7, OS[5]), (12, 8, OS[5]),
          (2, 9, AME[4]), (13, 9, AME[4]), (7, 9, AME[3]), (8, 9, AME[3])])
    d = ent_dir('vautros')
    planche('vautros', [os.path.join(d, n) for n in ('plume.png', 'paroi.png', 'spirale.png')] + [os.path.join(ITEM, 'vautros_spawn_egg.png')])
