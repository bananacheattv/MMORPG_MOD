#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets du Scolastre : glaviot d'acide (gerbe), oeuf.
Usage : python art/famille_acide/textures_scolastre.py"""
import os

from textures_veneflore import ASSETS, ITEM, ACIDE, NAVY, ROCHE, ARM, img

ENT = os.path.join(ASSETS, 'textures', 'entity', 'scolastre')


def glaviot():
    """Goutte d'acide epaisse 16x16 : coeur clair, bord vert profond, deux bulles."""
    im = img(16, 16)
    p = im.load()
    for y in range(16):
        for x in range(16):
            dx, dy = (x - 7.5) / 6.2, (y - 8.5) / 5.8
            d = dx * dx + dy * dy
            if d > 1.0:
                continue
            col = ACIDE[4] if d < 0.12 else ACIDE[3] if d < 0.4 else ACIDE[2] if d < 0.75 else ACIDE[1]
            if (x - 5) ** 2 + (y - 6) ** 2 <= 1:
                col = (250, 255, 220)
            if (x - 10) ** 2 + (y - 10) ** 2 <= 1 and d > 0.12:
                col = ACIDE[4]
            p[x, y] = col + (255,)
    im.save(os.path.join(ENT, 'glaviot.png'))


def oeuf():
    """Oeuf a anneaux : plaques roche / gris-bleu, fines bandes d'acide, points de pattes."""
    im = img(16, 16)
    p = im.load()
    for y in range(16):
        for x in range(16):
            dx, dy = (x - 7.5) / 5.6, (y - 8.8) / (7.0 if y > 8 else 7.6)
            d = dx * dx + dy * dy
            if d > 1.0:
                continue
            ring = y // 3
            if y % 3 == 2:
                col = ACIDE[2]
            else:
                col = (ARM[1] if ring % 2 else ROCHE[1]) if d < 0.8 else NAVY
            if d >= 0.8 and y % 3 == 1:
                col = ACIDE[3]
            p[x, y] = col + (255,)
    im.save(os.path.join(ITEM, 'scolastre_spawn_egg.png'))


if __name__ == '__main__':
    os.makedirs(ENT, exist_ok=True)
    glaviot()
    oeuf()
    print('textures scolastre ok')
