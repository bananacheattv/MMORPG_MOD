#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets du Dracith : boule du neant (tourbillon a coeur blanc), nappe de neant au sol (spirale et etoiles),
oeuf d'apparition. Usage : python art/famille_end/textures_dracith.py"""
import math
import os
import random

from textures_commun import VIDE, OBSI, CHORUS, PIERRE, PART, ITEM, img, ent_dir, oeuf, planche


def boule():
    """Boule du neant 32 x 32 : spirale a trois bras du blanc au violet, bord noir etoile."""
    im = img(32, 32)
    p = im.load()
    rnd = random.Random(5)
    for y in range(32):
        for x in range(32):
            dx, dy = x - 15.5, y - 15.5
            r = math.hypot(dx, dy) / 15.5
            if r > 1.0:
                continue
            a = math.atan2(dy, dx)
            arm = 0.5 + 0.5 * math.cos(3 * a + 7 * r)
            v = (1 - r) * 0.8 + arm * 0.45 * (1 - r * 0.6)
            k = max(0, min(5, int(v * 6)))
            col = VIDE[k] if r < 0.85 else OBSI[3 + (k > 2)]
            alpha = 255 if r < 0.9 else int(255 * (1 - r) / 0.1)
            if r > 0.6 and rnd.random() < 0.04:
                col = VIDE[5]
            p[x, y] = col + (alpha,)
    im.save(os.path.join(ent_dir('dracith'), 'boule.png'))


def nappe():
    """Nappe de neant 64 x 64 : disque violet sombre aux bords festonnes, spirale lumineuse, etoiles, liseré magenta."""
    im = img(64, 64)
    p = im.load()
    rnd = random.Random(11)
    for y in range(64):
        for x in range(64):
            dx, dy = x - 31.5, y - 31.5
            r = math.hypot(dx, dy) / 31.5
            a = math.atan2(dy, dx)
            edge = 0.92 + 0.06 * math.sin(a * 9) + 0.03 * math.sin(a * 23 + 1)
            if r > edge:
                continue
            spiral = 0.5 + 0.5 * math.cos(2 * a + 10 * r)
            if r > edge - 0.07:
                col, al = VIDE[4], 230
            elif spiral > 0.8 and r > 0.15:
                col, al = VIDE[3], 220
            elif spiral > 0.55:
                col, al = VIDE[1], 200
            else:
                col, al = OBSI[2], 190
            if r < 0.12:
                col, al = VIDE[2], 210
            if rnd.random() < 0.02:
                col, al = (VIDE[5] if rnd.random() < 0.5 else CHORUS[4]), 255
            p[x, y] = col + (al,)
    im.save(os.path.join(ent_dir('dracith'), 'nappe.png'))


if __name__ == '__main__':
    os.makedirs(PART, exist_ok=True)
    os.makedirs(ITEM, exist_ok=True)
    boule()
    nappe()
    oeuf('dracith', OBSI[1:5], [VIDE[3], CHORUS[3]],
         [(6, 5, VIDE[4]), (9, 5, VIDE[4]), (5, 3, CHORUS[4]), (10, 3, CHORUS[4]), (7, 8, OBSI[5]), (8, 8, OBSI[5]),
          (6, 10, VIDE[3]), (7, 11, VIDE[3]), (8, 11, VIDE[3]), (9, 10, VIDE[3]), (7, 12, PIERRE[4]), (8, 12, PIERRE[4])])
    d = ent_dir('dracith')
    planche('dracith', [os.path.join(d, 'boule.png'), os.path.join(d, 'nappe.png')] +
            [os.path.join(PART, f'{n}_{i}.png') for n in ('neant', 'etincelle', 'eclat', 'poussiere') for i in range(4)] +
            [os.path.join(PART, f'flamme_{i}.png') for i in range(4)] + [os.path.join(ITEM, 'dracith_spawn_egg.png')])
