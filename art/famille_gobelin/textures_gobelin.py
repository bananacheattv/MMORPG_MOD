#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets de la famille des gobelins (particules, projectiles, zones) et oeufs d'apparition.
Usage : python art/famille_gobelin/textures_gobelin.py [cle ...]      (sans argument : tout)"""
import math
import os
import random
import sys

from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(ICI, '..', '..', 'src', 'main', 'resources', 'assets', 'mmorpg')
PART = os.path.join(ASSETS, 'textures', 'particle', 'gobelin')
ITEM = os.path.join(ASSETS, 'textures', 'item')
PEAU = [(44, 61, 23), (58, 80, 32), (74, 100, 40), (91, 120, 49), (110, 140, 59), (134, 166, 74)]
CUIR = [(36, 22, 13), (51, 31, 18), (70, 44, 25), (90, 58, 34), (112, 73, 43)]
PIERRE = [(52, 46, 40), (74, 66, 56), (98, 88, 74), (124, 112, 94), (150, 138, 116)]
TERRE = [(60, 40, 24), (84, 58, 34), (108, 76, 46)]
BRAISE = [(90, 22, 6), (143, 42, 8), (201, 72, 14), (244, 122, 28), (255, 177, 74), (255, 224, 154)]


def img(w, h):
    return Image.new('RGBA', (w, h), (0, 0, 0, 0))


def save(im, *path):
    p = os.path.join(*path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    im.save(p)


def debris():
    """4 eclats 8 x 8 : cailloux anguleux et mottes de terre, face eclairee en haut a gauche."""
    rnd = random.Random(3)
    for k in range(4):
        im = img(8, 8)
        p = im.load()
        pal = PIERRE if k < 3 else TERRE + [TERRE[2]]
        n = rnd.randint(5, 7)
        pts = [(3.5 + math.cos(a) * rnd.uniform(2.0, 3.6), 3.5 + math.sin(a) * rnd.uniform(2.0, 3.6))
               for a in sorted(rnd.uniform(0, 2 * math.pi) for _ in range(n))]
        for y in range(8):
            for x in range(8):
                inside = True
                for i in range(n):
                    (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
                    if (x1 - x0) * (y + 0.5 - y0) - (y1 - y0) * (x + 0.5 - x0) < 0:
                        inside = False
                        break
                if inside:
                    light = (3.5 - x) + (3.5 - y)
                    idx = 2 + (1 if light > 1.5 else 0) - (1 if light < -1.5 else 0) + (1 if rnd.random() < 0.15 else 0)
                    p[x, y] = pal[max(0, min(len(pal) - 1, idx))] + (255,)
        # contour sombre
        q = im.copy().load()
        for y in range(8):
            for x in range(8):
                if q[x, y][3] and any(not (0 <= x + dx < 8 and 0 <= y + dy < 8) or not q[x + dx, y + dy][3] for dx, dy in ((1, 0), (0, 1))):
                    p[x, y] = pal[0] + (255,)
        save(im, PART, f'debris_{k}.png')


def braise():
    """3 braises 8 x 8 : coeur jaune pale, halo orange qui s'eteint."""
    for k, r0 in enumerate((2.2, 2.8, 3.4)):
        im = img(8, 8)
        p = im.load()
        for y in range(8):
            for x in range(8):
                d = math.hypot(x - 3.5, y - 3.5) / r0
                if d < 1.0:
                    c = BRAISE[5] if d < 0.3 else BRAISE[4] if d < 0.55 else BRAISE[3] if d < 0.8 else BRAISE[2]
                    p[x, y] = c + (int(255 * min(1.0, 1.25 - d * 0.6)),)
        save(im, PART, f'braise_{k}.png')


def oeuf(key, accent, motif):
    """Oeuf d'apparition 16 x 16 : coque vert gobelin tachetee, bande de cuir, motif de la couleur d'effet."""
    im = img(16, 16)
    p = im.load()
    rnd = random.Random(hash(key) & 0xffff)
    for y in range(16):
        for x in range(16):
            dx, dy = (x - 7.5) / 5.6, (y - 8.8) / (7.0 if y > 8 else 7.6)
            d = dx * dx + dy * dy
            if d <= 1.0:
                col = PEAU[1] if d > 0.75 else PEAU[3]
                if x < 6 and y < 8 and d < 0.7:
                    col = PEAU[5]
                if rnd.random() < 0.1:
                    col = PEAU[0]
                if 10 <= y <= 11:
                    col = CUIR[2] if y == 10 else CUIR[1]
                p[x, y] = col + (255,)
    for (x, y) in motif:
        p[x, y] = accent + (255,)
    save(im, ITEM, f'{key}_spawn_egg.png')


def gobelin_cogneur():
    debris()
    braise()
    oeuf('gobelin_cogneur', BRAISE[3], [(7, 4), (8, 4), (6, 5), (7, 5), (8, 5), (9, 5), (7, 6), (8, 6), (7, 7), (8, 7), (7, 8), (8, 8)])


TOUT = {'gobelin_cogneur': gobelin_cogneur}

if __name__ == '__main__':
    for k in (sys.argv[1:] or TOUT):
        TOUT[k]()
        print('textures', k)
