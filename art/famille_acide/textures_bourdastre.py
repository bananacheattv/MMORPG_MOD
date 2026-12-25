#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets du Bourdastre : dard, goutte de miel acide, flaque de miel (alveoles), oeuf.
Usage : python art/famille_acide/textures_bourdastre.py"""
import math
import os
import random

from PIL import Image

from textures_veneflore import ASSETS, ITEM, ACIDE, NAVY, ARM, img

ENT = os.path.join(ASSETS, 'textures', 'entity', 'bourdastre')
MIEL = [(92, 96, 14), (140, 150, 22), (186, 200, 40), (222, 236, 92), (246, 252, 170)]


def dard():
    """Dard 16 x 16 dessine en diagonale (le sprite tourne face a la camera) : pointe de cristal, base navy."""
    im = img(16, 16)
    p = im.load()
    for k in range(13):
        x, y = 2 + k, 13 - k
        col = ACIDE[5] if k > 10 else (ACIDE[3] if k > 6 else NAVY)
        p[x, y] = col + (255,)
        if k < 9:
            p[x, y - 1] = (ACIDE[2] if k > 4 else ARM[2]) + (255,)
            p[x + 1, y] = (ACIDE[1] if k > 4 else ARM[1]) + (255,)
    im.save(os.path.join(ENT, 'dard.png'))


def goutte():
    """Goutte de miel acide 16 x 16 : visqueuse, reflet clair."""
    im = img(16, 16)
    p = im.load()
    for y in range(16):
        for x in range(16):
            dx, dy = (x - 7.5) / 5.5, (y - 8.5) / 6.0
            if y < 8:
                dx *= 1 + (8 - y) * 0.12
            d = dx * dx + dy * dy
            if d <= 1.0:
                col = MIEL[1] if d > 0.7 else (MIEL[2] if d > 0.35 else MIEL[3])
                p[x, y] = col + (255,)
    for (x, y) in ((5, 6), (5, 7), (6, 5)):
        p[x, y] = MIEL[4] + (255,)
    im.save(os.path.join(ENT, 'goutte_miel.png'))


def flaque():
    """Flaque de miel 64 x 64 : alveoles hexagonales lumineuses dans un miel vert-ambre, bord irregulier."""
    im = img(64, 64)
    p = im.load()
    rnd = random.Random(5)
    c = 31.5
    s = 5.0
    for y in range(64):
        for x in range(64):
            r = math.hypot(x - c, y - c)
            a = math.atan2(y - c, x - c)
            edge = 27 + 2.5 * math.sin(a * 5 + 1.3) + 1.5 * math.sin(a * 11)
            if r > edge:
                continue
            # coordonnees hexagonales
            qx = x / (s * 1.5)
            col = int(round(qx))
            yy = y / (s * math.sqrt(3)) - (0.5 if col % 2 else 0)
            row = int(round(yy))
            cx, cy = col * s * 1.5, (row + (0.5 if col % 2 else 0)) * s * math.sqrt(3)
            dd = math.hypot(x - cx, y - cy)
            alpha = 235 if r < edge - 2 else 200
            if dd > s * 0.78:
                p[x, y] = MIEL[3] + (alpha,)
            else:
                p[x, y] = (MIEL[2] if dd > s * 0.5 else MIEL[1]) + (alpha,)
            if r > edge - 1.5:
                p[x, y] = MIEL[4] + (alpha,)
            if rnd.random() < 0.01:
                p[x, y] = ACIDE[5] + (255,)
    im.save(os.path.join(ENT, 'flaque_miel.png'))


def oeuf():
    im = img(16, 16)
    p = im.load()
    for y in range(16):
        for x in range(16):
            dx, dy = (x - 7.5) / 5.6, (y - 8.8) / (7.0 if y > 8 else 7.6)
            d = dx * dx + dy * dy
            if d <= 1.0:
                band = (y // 2) % 2 == 0
                col = (ACIDE[2] if band else NAVY) if d < 0.8 else (ACIDE[1] if band else ARM[0])
                p[x, y] = col + (255,)
    im.save(os.path.join(ITEM, 'bourdastre_spawn_egg.png'))


if __name__ == '__main__':
    os.makedirs(ENT, exist_ok=True)
    dard()
    goutte()
    flaque()
    oeuf()
    print('textures bourdastre ok')
