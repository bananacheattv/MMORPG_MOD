#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets du Javelith : javelot en vol (hampe d'obsidienne, pointe de neant), eclat de cristal, cercle de
la balise, oeuf d'apparition. Usage : python art/famille_end/textures_javelith.py"""
import math
import os
import random

from textures_commun import VIDE, OBSI, CHORUS, PURPUR, OR, PART, ITEM, img, ent_dir, oeuf, planche


def javelot():
    """Javelot 8 x 48 (pointe en haut) : pointe de neant blanche et magenta, ailettes de cristal, bague d'or, hampe runee."""
    im = img(8, 48)
    p = im.load()
    for y in range(48):
        for x in range(8):
            dx = abs(x - 3.5)
            col = None
            if y < 10:                                    # pointe
                if dx <= (y / 10) * 3.5:
                    col = VIDE[5] if dx < 1 else VIDE[4] if y < 6 else VIDE[3]
            elif y < 13:
                if dx <= 3.5:
                    col = CHORUS[4] if dx > 1.5 else CHORUS[3]
            elif y < 15:
                if dx <= 2:
                    col = OR[4]
            elif dx <= 1:
                col = VIDE[3] if y % 7 == 3 else OBSI[3] if dx < 0.6 else OBSI[1]
            if col:
                p[x, y] = col + (255,)
    im.save(os.path.join(ent_dir('javelith'), 'javelot.png'))


def eclat():
    """Eclat de cristal 16 x 16 : losange de chorus, coeur lumineux."""
    im = img(16, 16)
    p = im.load()
    for y in range(16):
        for x in range(16):
            d = abs(x - 7.5) / 4.0 + abs(y - 7.5) / 7.5
            if d > 1:
                continue
            col = VIDE[5] if d < 0.3 else CHORUS[4] if d < 0.6 else CHORUS[3] if d < 0.85 else CHORUS[1]
            p[x, y] = col + (255,)
    im.save(os.path.join(ent_dir('javelith'), 'eclat.png'))


def balise():
    """Cercle de balise 64 x 64 : anneau, quatre fleches vers le centre, points d'etoile."""
    im = img(64, 64)
    p = im.load()
    rnd = random.Random(53)
    for y in range(64):
        for x in range(64):
            dx, dy = x - 31.5, y - 31.5
            r = math.hypot(dx, dy) / 31.5
            a = math.atan2(dy, dx)
            col = None
            if 0.86 < r <= 0.96:
                col, al = VIDE[4], 255
            elif 0.45 < r < 0.82:
                for k in range(4):
                    t = a - k * math.pi / 2
                    t = (t + math.pi) % (2 * math.pi) - math.pi
                    if abs(t) < (0.82 - r) * 0.6:
                        col, al = VIDE[3], 230
            elif r < 0.12:
                col, al = VIDE[5], 255
            if col is None and r < 0.96 and rnd.random() < 0.015:
                col, al = CHORUS[4], 255
            if col:
                p[x, y] = col + (al,)
    im.save(os.path.join(ent_dir('javelith'), 'balise.png'))


if __name__ == '__main__':
    os.makedirs(PART, exist_ok=True)
    os.makedirs(ITEM, exist_ok=True)
    javelot()
    eclat()
    balise()
    oeuf('javelith', PURPUR[1:5], [OBSI[2], OR[4]],
         [(6, 4, VIDE[5]), (7, 4, VIDE[5]), (8, 4, VIDE[5]), (9, 4, VIDE[5]), (7, 1, CHORUS[4]), (8, 1, CHORUS[4]),
          (11, 6, VIDE[4]), (11, 7, OBSI[2]), (11, 9, OBSI[2]), (11, 11, OBSI[2]), (7, 9, OR[4]), (8, 9, OR[4])])
    d = ent_dir('javelith')
    planche('javelith', [os.path.join(d, n + '.png') for n in ('javelot', 'eclat', 'balise')] + [os.path.join(ITEM, 'javelith_spawn_egg.png')])
