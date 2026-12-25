#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets de l'Ailestre : ecailles d'aile (particules), ecaille projectile, oeuf.
Usage : python art/famille_acide/textures_ailestre.py"""
import math
import os
import random

from PIL import Image

from textures_veneflore import ASSETS, PART, ITEM, ACIDE, NAVY, ROCHE, img

ENT = os.path.join(ASSETS, 'textures', 'entity', 'ailestre')
AILE = [(20, 18, 42), (31, 28, 62), (44, 40, 86), (60, 56, 112), (80, 74, 138)]


def ecailles():
    """6 ecailles 8 x 8 : losanges irises (navy, violet, vert acide), bord clair."""
    tints = [(ACIDE[3], ACIDE[5]), (AILE[4], ACIDE[4]), (ACIDE[2], ACIDE[4]), (AILE[3], (190, 220, 255)), (ACIDE[4], ACIDE[5]), (AILE[4], ACIDE[3])]
    for i, (body, edge) in enumerate(tints):
        im = img(8, 8)
        p = im.load()
        w = 2.2 + (i % 3) * 0.5
        for y in range(8):
            for x in range(8):
                dx, dy = abs(x - 3.5) / w, abs(y - 3.5) / 3.6
                if dx + dy <= 1.0:
                    p[x, y] = (edge if dx + dy > 0.7 else body) + (255,)
        im.save(os.path.join(PART, f'ecaille_{i}.png'))


def ecaille_tir():
    """Ecaille projectile 16 x 16 : grande ecaille effilee, coeur lumineux, nervure."""
    im = img(16, 16)
    p = im.load()
    for y in range(16):
        for x in range(16):
            dx, dy = abs(x - 7.5) / 4.2, abs(y - 7.5) / 7.5
            v = dx ** 1.2 + dy ** 1.6
            if v <= 1.0:
                col = ACIDE[5] if v < 0.25 else (ACIDE[3] if v < 0.55 else (AILE[3] if v < 0.85 else ACIDE[2]))
                if abs(x - 7.5) < 0.6 and v > 0.25:
                    col = ACIDE[4]
                p[x, y] = col + (255,)
    im.save(os.path.join(ENT, 'ecaille_tir.png'))


def oeuf():
    im = img(16, 16)
    p = im.load()
    rnd = random.Random(41)
    for y in range(16):
        for x in range(16):
            dx, dy = (x - 7.5) / 5.6, (y - 8.8) / (7.0 if y > 8 else 7.6)
            d = dx * dx + dy * dy
            if d <= 1.0:
                col = AILE[1] if d > 0.75 else AILE[2]
                if x < 6 and y < 8 and d < 0.7:
                    col = AILE[3]
                if rnd.random() < 0.06:
                    col = ACIDE[2]
                p[x, y] = col + (255,)
    for (x, y) in ((4, 6), (5, 7), (6, 7), (10, 6), (9, 7), (8, 7), (5, 9), (10, 9)):
        p[x, y] = ACIDE[3] + (255,)
    p[7, 7] = ROCHE[3] + (255,)
    p[7, 8] = ROCHE[3] + (255,)
    p[7, 9] = ROCHE[2] + (255,)
    im.save(os.path.join(ITEM, 'ailestre_spawn_egg.png'))


if __name__ == '__main__':
    os.makedirs(ENT, exist_ok=True)
    ecailles()
    ecaille_tir()
    oeuf()
    print('textures ailestre ok')
