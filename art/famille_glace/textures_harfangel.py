#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Oeuf d'apparition du Harfangel et texture du voile d'aurore (aurore.png : ruban, u = long du ruban, v = largeur ;
pied lumineux qui s'estompe vers le haut, bords doux, fines stries).
Usage : python art/famille_glace/textures_harfangel.py"""
import math
import os

from PIL import Image

from textures_commun import GIVRE, GLACE, FOURRURE, PEAU, ITEM, oeuf, planche

ENT = os.path.join(os.path.dirname(ITEM), 'entity', 'harfangel')


def aurore():
    w, h = 64, 16
    im = Image.new('RGBA', (w, h))
    for x in range(w):
        u = x / (w - 1)
        along = (1.0 - u) ** 1.6 * (0.55 + 0.45 * math.exp(-((u - 0.08) / 0.08) ** 2))
        for y in range(h):
            v = (y + 0.5) / h * 2 - 1
            across = math.exp(-(v / 0.6) ** 2) * (0.8 + 0.2 * math.cos(v * 9 + x * 0.3))
            a = max(0.0, min(1.0, along * across * 1.15))
            im.putpixel((x, y), (255, 255, 255, int(255 * a)))
    os.makedirs(ENT, exist_ok=True)
    im.save(os.path.join(ENT, 'aurore.png'))


if __name__ == '__main__':
    os.makedirs(ITEM, exist_ok=True)
    oeuf('harfangel', FOURRURE[3:7], [GLACE[3], GIVRE[3]],
         [(5, 2, GLACE[4]), (7, 1, GLACE[5]), (9, 2, GLACE[4]), (11, 3, GLACE[3]), (6, 7, GIVRE[4]), (9, 7, GIVRE[4]),
          (7, 9, PEAU[0]), (8, 9, PEAU[0]), (7, 10, PEAU[1]), (8, 10, PEAU[1])])
    planche('harfangel', [os.path.join(ITEM, 'harfangel_spawn_egg.png')])
    aurore()
