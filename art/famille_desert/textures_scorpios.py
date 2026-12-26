#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets du Scorpios : gouttes et bulles de venin d'ame (particules), flaque de venin au sol (decal),
glob de venin crache, oeuf d'apparition. Usage : python art/famille_desert/textures_scorpios.py"""
import math
import os
import random

from textures_commun import AME, OS, SABLE, PART, ITEM, img, ent_dir, oeuf, planche

VENIN = [(12, 51, 28), (24, 95, 48), (47, 154, 72), (98, 208, 106), (180, 245, 154), (234, 254, 216)]


def gouttes():
    """Goutte de venin 8 x 8 (4 formes) : coeur clair, reflet blanc, bord sombre."""
    shapes = [
        ['...3....', '...3....', '..343...', '.23453..', '.23443..', '.12332..', '..1221..', '........'],
        ['........', '..233...', '.23453..', '.23443..', '.12332..', '..121...', '........', '........'],
        ['........', '........', '..2332..', '.234542.', '.123432.', '..1221..', '........', '........'],
        ['........', '....3...', '...343..', '..2353..', '..2332..', '...12...', '........', '........'],
    ]
    for i, rows in enumerate(shapes):
        im = img(8, 8)
        p = im.load()
        for y, r in enumerate(rows):
            for x, ch in enumerate(r):
                if ch != '.':
                    k = int(ch)
                    p[x, y] = VENIN[k] + (255,)
        im.save(os.path.join(PART, f'venin_{i}.png'))


def bulles():
    """Bulle de venin 8 x 8 en 4 etapes : petite, gonflee (reflet), tendue, eclatee (anneau de gouttelettes)."""
    for i, (rad, pop) in enumerate(((1.6, False), (2.6, False), (3.3, False), (3.4, True))):
        im = img(8, 8)
        p = im.load()
        for y in range(8):
            for x in range(8):
                d = math.hypot(x - 3.5, y - 3.5)
                if pop:
                    a = math.atan2(y - 3.5, x - 3.5)
                    if abs(d - rad) < 0.6 and int((a + math.pi) / (math.pi / 4)) % 2 == 0:
                        p[x, y] = VENIN[4] + (220,)
                elif d <= rad:
                    edge = d > rad - 0.9
                    col = VENIN[4] if edge else VENIN[2]
                    alpha = 255 if edge else 120
                    p[x, y] = col + (alpha,)
        if not pop:
            hx = int(3.5 - rad * 0.45)
            p[hx, hx] = VENIN[5] + (255,)
        im.save(os.path.join(PART, f'bulle_{i}.png'))


def flaque():
    """Flaque de venin 64 x 64 : tache organique aux bords irreguliers, remous concentriques, reflets d'ame, cloques."""
    im = img(64, 64)
    p = im.load()
    rnd = random.Random(77)
    lobes = [(rnd.uniform(0, math.tau), rnd.uniform(0.025, 0.06), rnd.randint(3, 9)) for _ in range(5)]
    for y in range(64):
        for x in range(64):
            dx, dy = x - 31.5, y - 31.5
            r = math.hypot(dx, dy) / 30.0
            a = math.atan2(dy, dx)
            edge = 0.86 + sum(amp * math.sin(n * a + ph) for ph, amp, n in lobes)
            if r > edge:
                continue
            k = r / edge
            ring = 0.5 + 0.5 * math.sin(k * 16 + 0.6 * math.sin(3 * a))
            if k > 0.9:
                col, al = VENIN[4], 255
            elif k > 0.8:
                col, al = VENIN[1], 235
            else:
                col = VENIN[2] if ring > 0.55 else VENIN[1]
                al = 210
                if ring > 0.92:
                    col = VENIN[3]
            if rnd.random() < 0.025 and k < 0.8:
                col, al = AME[4], 255
            p[x, y] = col + (al,)
    for _ in range(9):                                 # cloques
        a, d = rnd.uniform(0, math.tau), rnd.uniform(0.1, 0.65) * 30
        cx, cy, rr = 31.5 + math.cos(a) * d, 31.5 + math.sin(a) * d, rnd.uniform(1.2, 2.6)
        for y in range(int(cy - 3), int(cy + 4)):
            for x in range(int(cx - 3), int(cx + 4)):
                dd = math.hypot(x - cx, y - cy)
                if dd <= rr and 0 <= x < 64 and 0 <= y < 64:
                    p[x, y] = (VENIN[5] if dd < 0.8 else VENIN[4] if dd > rr - 0.8 else VENIN[3]) + (255,)
    im.save(os.path.join(ent_dir('scorpios'), 'flaque.png'))


def glob():
    """Glob de venin 16 x 16 (crachat) : sphere gluante, coeur lumineux, coulures."""
    im = img(16, 16)
    p = im.load()
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - 7.5, (y - 7.0) * (1.0 if y < 7 else 0.85))
            if d <= 6.2:
                k = 5 if d < 1.6 else 4 if d < 3.2 else 3 if d < 4.6 else 2 if d < 5.6 else 1
                p[x, y] = VENIN[k] + (255,)
    for x, y in ((5, 13), (5, 14), (10, 13), (10, 14), (10, 15)):
        p[x, y] = VENIN[2] + (255,)
    p[5, 4] = VENIN[5] + (255,)
    p[6, 4] = VENIN[5] + (255,)
    im.save(os.path.join(ent_dir('scorpios'), 'goutte.png'))


if __name__ == '__main__':
    os.makedirs(PART, exist_ok=True)
    os.makedirs(ITEM, exist_ok=True)
    gouttes()
    bulles()
    flaque()
    glob()
    oeuf('scorpios', SABLE[1:5], [OS[4], VENIN[3]],
         [(7, 3, VENIN[4]), (8, 4, OS[5]), (9, 5, OS[5]), (9, 6, OS[5]), (8, 7, OS[6]), (7, 8, OS[6]), (6, 8, OS[6]),
          (5, 9, OS[5]), (6, 9, OS[5]), (7, 9, OS[5]), (8, 9, OS[5]), (9, 9, OS[5]), (10, 9, OS[5]),
          (4, 10, OS[4]), (11, 10, OS[4]), (3, 11, OS[4]), (12, 11, OS[4]), (7, 10, AME[4]), (8, 10, AME[3])])
    d = ent_dir('scorpios')
    planche('scorpios', [os.path.join(PART, f'venin_{i}.png') for i in range(4)] + [os.path.join(PART, f'bulle_{i}.png') for i in range(4)]
            + [os.path.join(d, 'flaque.png'), os.path.join(d, 'goutte.png'), os.path.join(ITEM, 'scorpios_spawn_egg.png')])
