#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets du Magmasaure : boule de lave (croute sombre sur magma), flaque de lave au sol, bande de l'onde de
choc (eruption), oeuf d'apparition. Usage : python art/famille_feu/textures_magmasaure.py"""
import math
import os
import random

from textures_commun import MAGMA, BASALTE, CENDRE, OBSI, PART, ITEM, img, ent_dir, oeuf, planche


def _noise(seed, n=24):
    rnd = random.Random(seed)
    waves = [(rnd.uniform(0.1, 0.5), rnd.uniform(0, 2 * math.pi), rnd.uniform(0, 2 * math.pi), rnd.uniform(0, 6.3)) for _ in range(n)]

    def f(x, y):
        s = 0.0
        for k, a, b, ph in waves:
            s += math.sin(k * (x * math.cos(a) + y * math.sin(a)) + ph) * (0.6 / (1 + k * 4))
        return s / n * 6
    return f


def lave():
    """Boule de lave 32 x 32 (opaque, enroulee sur une sphere) : plaques de croute de basalte, fissures de magma vives entre."""
    im = img(32, 32)
    p = im.load()
    f = _noise(3)
    for y in range(32):
        for x in range(32):
            n = f(x * 1.3, y * 1.3)
            if n > 0.02:
                col = BASALTE[2 + int((n * 9) % 3)]
            elif n > -0.06:
                col = MAGMA[2]
            elif n > -0.16:
                col = MAGMA[3]
            else:
                col = MAGMA[4] if n > -0.3 else MAGMA[5]
            p[x, y] = col + (255,)
    im.save(os.path.join(ent_dir('magmasaure'), 'lave.png'))


def flaque():
    """Flaque 64 x 64 (translucide, vue de dessus) : bord irregulier de croute sombre, lave vive et fissuree au centre,
    quelques cloques blanches."""
    im = img(64, 64)
    p = im.load()
    f = _noise(7)
    g = _noise(19, 16)
    rnd = random.Random(23)
    c = 31.5
    for y in range(64):
        for x in range(64):
            dx, dy = x - c, y - c
            r = math.hypot(dx, dy) / 31.5
            a = math.atan2(dy, dx)
            edge = 0.84 + 0.06 * math.sin(a * 3 + 1.0) + 0.04 * math.sin(a * 7 + 2.0)
            if r > edge:
                if r < edge + 0.08 and rnd.random() < 0.5:             # eclaboussures noircies autour
                    p[x, y] = BASALTE[1] + (200,)
                continue
            k = r / edge
            n = f(x, y) + g(x * 2, y * 2) * 0.4
            if k > 0.82:                                               # bord : croute qui refroidit
                col = BASALTE[2] if n > 0 else BASALTE[3]
                if rnd.random() < 0.15:
                    col = MAGMA[2]
            elif n > 0.06:                                             # plaques de croute qui flottent
                col = BASALTE[3] if n < 0.2 else BASALTE[2]
            elif n > 0.0:
                col = MAGMA[2]
            elif n > -0.12:
                col = MAGMA[3]
            elif n > -0.28:
                col = MAGMA[4]
            else:
                col = MAGMA[5]
            p[x, y] = col + (255,)
    for _ in range(7):                                                 # cloques
        a = rnd.uniform(0, 2 * math.pi)
        rr = rnd.uniform(3, 18)
        bx, by = int(c + math.cos(a) * rr), int(c + math.sin(a) * rr)
        for ox, oy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            p[bx + ox, by + oy] = MAGMA[6] + (255,)
    im.save(os.path.join(ent_dir('magmasaure'), 'flaque.png'))


def onde():
    """Bande de l'onde de choc 64 x 16 (additif ; u le long de l'anneau qui se repete, v : 0 front -> 1 arriere) : front
    de magma eclatant, debris de roche et fissures qui s'eteignent derriere."""
    im = img(64, 16)
    p = im.load()
    rnd = random.Random(31)
    for x in range(64):
        jag = 1.5 + 2.0 * (0.5 + 0.5 * math.sin(x * 2 * math.pi / 64 * 5)) + rnd.uniform(0, 1.5)
        for y in range(16):
            if y < jag * 0.4:
                continue
            v = (y - jag * 0.4) / (16 - jag * 0.4)
            heat = (1 - v) ** 1.4 + rnd.uniform(-0.15, 0.15)
            if rnd.random() > 1.2 - v * 0.9:
                continue
            k = 6 if heat > 0.85 else 5 if heat > 0.65 else 4 if heat > 0.45 else 3 if heat > 0.28 else 2 if heat > 0.15 else 1
            p[x, y] = MAGMA[k] + (255,)
    im.save(os.path.join(ent_dir('magmasaure'), 'onde.png'))


def debris():
    """Eclat de roche 8 x 8 (translucide) projete par l'onde : basalte avec un liseré de magma."""
    im = img(8, 8)
    p = im.load()
    rows = ['..aab...', '.abbbc..', 'abbcbbc.', 'abccbbcd', '.bbcbbdd', '.abbbdd.', '..bddd..', '...dd...']
    pal = {'a': MAGMA[4], 'b': BASALTE[3], 'c': BASALTE[4], 'd': BASALTE[1]}
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in pal:
                p[x, y] = pal[ch] + (255,)
    im.save(os.path.join(ent_dir('magmasaure'), 'debris.png'))


if __name__ == '__main__':
    os.makedirs(PART, exist_ok=True)
    os.makedirs(ITEM, exist_ok=True)
    lave()
    flaque()
    onde()
    debris()
    oeuf('magmasaure', [(26, 19, 17), (42, 31, 26), (60, 44, 36), (82, 60, 48)], [MAGMA[3], OBSI[3]],
         [(5, 6, MAGMA[5]), (6, 6, MAGMA[6]), (9, 6, MAGMA[6]), (10, 6, MAGMA[5]), (7, 9, MAGMA[3]), (8, 9, MAGMA[3]),
          (6, 3, CENDRE[3]), (9, 3, CENDRE[3]), (7, 2, MAGMA[4]), (8, 2, MAGMA[4]), (5, 11, OBSI[3]), (10, 11, OBSI[3]),
          (7, 12, MAGMA[4]), (8, 12, MAGMA[4]), (6, 13, BASALTE[0]), (9, 13, BASALTE[0])])
    d = ent_dir('magmasaure')
    planche('magmasaure', [os.path.join(d, f) for f in ('lave.png', 'flaque.png', 'onde.png', 'debris.png')] +
            [os.path.join(ITEM, 'magmasaure_spawn_egg.png')])
