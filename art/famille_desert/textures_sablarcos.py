#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets du Sablarcos : fleche d'os (vue de profil), fleche d'ame percante, cible au sol de la volee,
oeuf d'apparition. Usage : python art/famille_desert/textures_sablarcos.py"""
import math
import os

from textures_commun import AME, OS, SABLE, BRONZE, PART, ITEM, img, ent_dir, oeuf, planche

LIN = [(46, 39, 30), (70, 59, 46), (97, 83, 64), (125, 108, 84), (152, 135, 105)]


def fleche():
    """Fleche d'os 32 x 8, pointe a gauche : pointe de bronze au tranchant d'ame, hampe d'os a noeuds, empennage turquoise."""
    im = img(32, 8)
    p = im.load()
    for x in range(5, 25):                         # hampe
        p[x, 3] = OS[5] + (255,)
        p[x, 4] = OS[3] + (255,)
        if x % 5 == 0:
            p[x, 3] = OS[2] + (255,)
            p[x, 4] = OS[1] + (255,)
    for x in range(0, 6):                          # pointe (triangle)
        h = int(x * 0.6)
        for y in range(3 - h, 5 + h):
            if 0 <= y < 8:
                edge = y in (3 - h, 4 + h) or x == 0
                p[x, y] = (AME[4] if edge else BRONZE[4 if y < 4 else 2]) + (255,)
    for x in range(23, 32):                        # empennage
        k = x - 23
        for y in range(0, 8):
            if abs(y - 3.5) <= 1 + k * 0.4 and (y != 3 and y != 4 or x > 29):
                p[x, y] = (AME[3] if (x + y) % 3 else AME[2]) + (255,)
    for x in range(22, 25):
        p[x, 3] = LIN[3] + (255,)
        p[x, 4] = LIN[1] + (255,)
    im.save(os.path.join(ent_dir('sablarcos'), 'fleche.png'))


def fleche_ame():
    """Fleche d'ame 32 x 8 : trait lumineux effile, coeur blanc, aigrettes de flamme (rendu additif)."""
    im = img(32, 8)
    p = im.load()
    for x in range(32):
        k = x / 31.0
        half = 0.5 + 3.0 * math.sin(min(1.0, k * 1.4) * math.pi / 2) * (1 - 0.6 * k)
        for y in range(8):
            d = abs(y - 3.5)
            if d <= half:
                c = AME[5] if d < half * 0.35 else (AME[4] if d < half * 0.7 else AME[2])
                a = 255 if x < 26 else int(255 * (32 - x) / 6)
                p[x, y] = c + (a,)
    im.save(os.path.join(ent_dir('sablarcos'), 'fleche_ame.png'))


def cible():
    """Cible au sol de la volee 64 x 64 : double anneau de bronze, croix de visee, pointes de fleches vers le centre."""
    im = img(64, 64)
    p = im.load()
    c = 31.5
    for y in range(64):
        for x in range(64):
            r = math.hypot(x - c, y - c)
            a = math.atan2(y - c, x - c)
            if 28.5 <= r <= 31:
                p[x, y] = (BRONZE[5] if r < 29.6 else BRONZE[3]) + (255,)
            elif 20 <= r <= 21.2:
                p[x, y] = AME[3] + (230,)
            elif r < 28.5 and (abs(x - c) < 0.8 or abs(y - c) < 0.8) and r > 4:
                p[x, y] = BRONZE[4] + (200,)
            elif r < 20 and (int(r) % 6 == 0):
                p[x, y] = AME[2] + (110,)
    for i in range(8):                             # pointes de fleches
        a = i * math.pi / 4 + math.pi / 8
        for k in range(5):
            for w in range(-k // 2, k // 2 + 1):
                rr = 26 - k
                x = c + math.cos(a) * rr - math.sin(a) * w
                y = c + math.sin(a) * rr + math.cos(a) * w
                p[int(round(x)), int(round(y))] = AME[4] + (255,)
    im.save(os.path.join(ent_dir('sablarcos'), 'cible.png'))


if __name__ == '__main__':
    os.makedirs(PART, exist_ok=True)
    os.makedirs(ITEM, exist_ok=True)
    fleche()
    fleche_ame()
    cible()
    oeuf('sablarcos', SABLE[1:5], [LIN[2], BRONZE[4]],
         [(7, 4, OS[6]), (8, 4, OS[6]), (6, 5, OS[5]), (9, 5, OS[5]), (7, 5, (10, 8, 6)), (8, 5, (10, 8, 6)),
          (4, 9, BRONZE[4]), (5, 8, OS[5]), (6, 7, OS[5]), (7, 7, OS[5]), (8, 7, OS[5]), (9, 7, OS[5]), (10, 8, OS[5]), (11, 9, BRONZE[4]),
          (8, 9, AME[4]), (8, 10, AME[3]), (8, 11, AME[3])])
    d = ent_dir('sablarcos')
    planche('sablarcos', [os.path.join(d, n) for n in ('fleche.png', 'fleche_ame.png', 'cible.png')] + [os.path.join(ITEM, 'sablarcos_spawn_egg.png')])
