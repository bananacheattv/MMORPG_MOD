#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets du Chacalos : onde du hurlement (anneau d'ame a crocs et glyphes), oeuf d'apparition. Usage : python art/famille_desert/textures_chacalos.py"""
import math
import os

from textures_commun import AME, OS, SABLE, BRONZE, PART, ITEM, img, ent_dir, oeuf, planche


def onde():
    """Onde du hurlement 64 x 64 : anneau lumineux epais, bord exterieur dechiquete en crocs, glyphes sur l'anneau."""
    im = img(64, 64)
    p = im.load()
    c = 31.5
    for y in range(64):
        for x in range(64):
            dx, dy = x - c, y - c
            r = math.hypot(dx, dy)
            a = math.atan2(dy, dx)
            fang = 1.6 * max(0.0, math.cos(a * 16)) ** 3            # 16 crocs vers l'exterieur
            outer, inner = 30.5 + fang, 24.0
            if inner <= r <= outer:
                k = (r - inner) / (outer - inner)
                col = AME[5] if 0.35 < k < 0.6 else (AME[4] if k < 0.8 else AME[3])
                alpha = 255 if k < 0.9 else 200
                if k < 0.18:
                    col, alpha = AME[2], 170
                p[x, y] = col + (alpha,)
            elif inner - 4 <= r < inner:                            # halo interieur diffus
                k = (r - inner + 4) / 4
                p[x, y] = AME[2] + (int(110 * k),)
    # glyphes (petites croix et yeux) sombres sur l'anneau
    for i in range(8):
        a = i * math.pi / 4 + math.pi / 8
        gx, gy = c + math.cos(a) * 27.5, c + math.sin(a) * 27.5
        for ox, oy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            xx, yy = int(round(gx + ox)), int(round(gy + oy))
            p[xx, yy] = AME[1] + (255,)
    im.save(os.path.join(ent_dir('chacalos'), 'onde.png'))


if __name__ == '__main__':
    os.makedirs(PART, exist_ok=True)
    os.makedirs(ITEM, exist_ok=True)
    onde()
    oeuf('chacalos', OS[2:6], [SABLE[3], BRONZE[4]],
         [(7, 4, AME[4]), (8, 4, AME[4]), (6, 6, OS[6]), (9, 6, OS[6]), (7, 7, (10, 8, 6)), (8, 7, (10, 8, 6)), (6, 7, AME[3]), (9, 7, AME[3]),
          (7, 10, BRONZE[4]), (8, 10, BRONZE[4]), (6, 10, BRONZE[3]), (9, 10, BRONZE[3])])
    d = ent_dir('chacalos')
    planche('chacalos', [os.path.join(d, 'onde.png')] +
            [os.path.join(PART, f'{n}_{i}.png') for n in ('ame', 'sable', 'os') for i in range(4)] + [os.path.join(ITEM, 'chacalos_spawn_egg.png')])
