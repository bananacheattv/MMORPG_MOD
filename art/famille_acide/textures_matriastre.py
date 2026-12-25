#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Oeuf d'apparition de la Matriastre (boss) : coquille de roche, couronne de cristal, coeur d'acide lumineux.
Usage : python art/famille_acide/textures_matriastre.py"""
import os

from textures_veneflore import ITEM, ACIDE, NAVY, ROCHE, ARM, img


def oeuf():
    im = img(16, 16)
    p = im.load()
    for y in range(16):
        for x in range(16):
            dx, dy = (x - 7.5) / 5.8, (y - 8.8) / (7.0 if y > 8 else 7.6)
            d = dx * dx + dy * dy
            if d > 1.0:
                continue
            col = ROCHE[2] if d < 0.8 else NAVY
            if (x * 7 + y * 3) % 11 == 0 and d < 0.8:
                col = ROCHE[3]
            if 0.12 < d < 0.3 and y > 7:
                col = ACIDE[3]
            if d <= 0.12 and y > 7:
                col = ACIDE[5]
            if y <= 4 and d < 0.9 and x % 2 == 0:
                col = ACIDE[4]
            if y == 5 and d < 0.9:
                col = ARM[2]
            p[x, y] = col + (255,)
    im.save(os.path.join(ITEM, 'matriastre_spawn_egg.png'))


if __name__ == '__main__':
    oeuf()
    print('oeuf matriastre ok')
