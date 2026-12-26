#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets du Yetigel : bloc de glace lance (face + dessus enneige), plaque de verglas au sol, oeuf d'apparition.
Usage : python art/famille_glace/textures_yetigel.py"""
import math
import os
import random

from textures_commun import GIVRE, GLACE, NEIGE, FOURRURE, PEAU, PART, ITEM, img, ent_dir, oeuf, planche


def bloc():
    """16 x 32 : moitie haute = face de glace (bleu profond au coeur, aretes claires, fissures), moitie basse = dessus enneige."""
    im = img(16, 32)
    p = im.load()
    rnd = random.Random(7)
    cracks = set()
    for s in range(3):                                  # fissures de la face
        x, y = rnd.uniform(3, 12), 0.0
        while y < 16:
            cracks.add((int(x), int(y)))
            x += rnd.uniform(-1, 1)
            y += 1
    for y in range(16):
        for x in range(16):
            edge = min(x, 15 - x, y, 15 - y)
            lvl = 2.4 + (2.2 if edge == 0 else 1.2 if edge == 1 else 0.0) + rnd.uniform(-0.5, 0.5) + (y < 6) * 0.5
            if (x, y) in cracks and edge > 0:
                lvl += 2.0
            p[x, y] = GLACE[max(0, min(6, int(round(lvl))))] + (240,)
    for y in range(16, 32):
        for x in range(16):
            edge = min(x, 15 - x, y - 16, 31 - y)
            n = rnd.random()
            c = NEIGE[4] if n > 0.7 else NEIGE[3] if n > 0.25 else NEIGE[2]
            if edge == 0 and rnd.random() < 0.5:
                c = GLACE[5]
            p[x, y] = c + (255,)
    im.save(os.path.join(ent_dir('yetigel'), 'bloc.png'))


def verglas():
    """Plaque de verglas 64 x 64 : disque irregulier de glace translucide, reflets en diagonale, craquelures blanches, bord givre."""
    im = img(64, 64)
    p = im.load()
    rnd = random.Random(19)
    lobes = [(rnd.uniform(0, 2 * math.pi), rnd.uniform(0.015, 0.045), rnd.randint(3, 6)) for _ in range(3)]
    cracks = []
    for s in range(7):
        a = rnd.uniform(0, 2 * math.pi)
        x, y = 32 + math.cos(a) * rnd.uniform(0, 8), 32 + math.sin(a) * rnd.uniform(0, 8)
        for k in range(rnd.randint(8, 18)):
            cracks.append((x, y))
            a += rnd.uniform(-0.5, 0.5)
            x += math.cos(a) * 1.4
            y += math.sin(a) * 1.4
    for yy in range(64):
        for xx in range(64):
            dx, dy = (xx - 31.5) / 31.5, (yy - 31.5) / 31.5
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            lim = 0.86 + sum(amp * math.sin(n * ang + ph) for ph, amp, n in lobes)
            if r > lim:
                continue
            e = r / lim
            lvl = 3.2 + 1.2 * e + rnd.uniform(-0.35, 0.35)
            band = (xx + yy) % 23
            if band < 2 or band == 11:
                lvl += 1.3                              # reflet
            a = int(110 + 90 * e)
            c = GLACE[max(0, min(6, int(round(lvl))))]
            if e > 0.9:
                c, a = GIVRE[4], 235                    # bord givre
            if min((xx - cx) ** 2 + (yy - cy) ** 2 for cx, cy in cracks) < 0.35:
                c, a = GIVRE[4], 230
            p[xx, yy] = c + (a,)
    im.save(os.path.join(ent_dir('yetigel'), 'verglas.png'))


if __name__ == '__main__':
    os.makedirs(ITEM, exist_ok=True)
    bloc()
    verglas()
    oeuf('yetigel', FOURRURE[3:7], [FOURRURE[2], GLACE[4]],
         [(6, 3, GLACE[4]), (8, 2, GLACE[5]), (10, 3, GLACE[4]), (6, 6, PEAU[1]), (7, 6, PEAU[1]), (8, 6, PEAU[1]), (9, 6, PEAU[1]),
          (6, 7, GIVRE[4]), (9, 7, GIVRE[4]), (7, 9, GLACE[6]), (8, 9, GLACE[6])])
    d = ent_dir('yetigel')
    planche('yetigel', [os.path.join(d, 'bloc.png'), os.path.join(d, 'verglas.png'), os.path.join(ITEM, 'yetigel_spawn_egg.png')])
