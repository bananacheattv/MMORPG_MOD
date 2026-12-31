#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets des mobs du Sanctuaire Glace (textures/entity/sanctuaire_vfx/) et leurs oeufs."""
import math
import os
import sys

from PIL import Image, ImageDraw

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, '..', '..', 'boss_donjons'))
from textures_commun import oeuf  # noqa: E402

D = os.path.join(ICI, '..', '..', '..', 'src', 'main', 'resources', 'assets', 'mmorpg', 'textures', 'entity', 'sanctuaire_vfx')
K = (12, 40, 66, 255)


def new(w, h):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def save(im, name):
    os.makedirs(D, exist_ok=True)
    im.save(os.path.join(D, name + '.png'))


def cellules(name, fill, hi, edge):
    im, g = new(64, 16)
    for k, pts in enumerate(([(2, 3), (13, 6), (6, 14)], [(8, 1), (13, 10), (8, 15), (4, 8)], [(3, 5), (10, 2), (13, 12), (6, 11)], [(2, 9), (14, 4), (9, 12)])):
        g.polygon([(x + 16 * k, y) for x, y in pts], fill=fill, outline=edge)
        g.line([(pts[0][0] + 16 * k + 2, pts[0][1] + 1), (pts[1][0] + 16 * k - 2, pts[1][1])], fill=hi)
    save(im, name)


def givre():
    im, g = new(64, 64)
    for r, c in ((31, (120, 200, 240, 255)), (24, (200, 240, 255, 255))):
        g.ellipse([32 - r, 32 - r, 32 + r - 1, 32 + r - 1], outline=c, width=2)
    for i in range(6):
        a = i / 6 * 6.283
        ca, sa = math.cos(a), math.sin(a)
        g.line([(32, 32), (32 + 29 * ca, 32 + 29 * sa)], fill=(228, 251, 255, 255), width=2)
        for d in (11, 20):
            for s in (-0.7, 0.7):
                g.line([(32 + d * ca, 32 + d * sa), (32 + d * ca + 8 * math.cos(a + s), 32 + d * sa + 8 * math.sin(a + s))], fill=(156, 220, 238, 255))
    save(im, 'givre')


def rosace():
    im, g = new(64, 64)
    cols = [(230, 116, 196, 255), (248, 192, 72, 255), (64, 216, 160, 255), (98, 174, 208, 255)]
    for i in range(12):
        g.pieslice([2, 2, 61, 61], i * 30, i * 30 + 30, fill=cols[i % 4], outline=(214, 222, 232, 255))
    for i in range(6):
        g.pieslice([15, 15, 48, 48], i * 60 + 30, i * 60 + 90, fill=cols[(i + 2) % 4], outline=(214, 222, 232, 255))
    g.ellipse([26, 26, 37, 37], fill=(228, 251, 255, 255), outline=(214, 222, 232, 255))
    g.ellipse([1, 1, 62, 62], outline=(214, 222, 232, 255), width=2)
    save(im, 'rosace')


def pointe(name, fill, hi):
    im, g = new(16, 16)
    g.polygon([(15, 1), (9, 10), (1, 15), (6, 7)], fill=fill, outline=(70, 150, 200, 255))
    g.line([(3, 13), (13, 3)], fill=hi)
    save(im, name)


givre()
rosace()
pointe('glacon', (156, 220, 238, 255), (255, 255, 255, 255))
pointe('tesson', (230, 116, 196, 255), (255, 236, 160, 255))
cellules('glace', (156, 220, 238, 255), (228, 251, 255, 255), (34, 84, 122, 255))
cellules('neige', (214, 222, 232, 255), (255, 255, 255, 255), (134, 144, 158, 255))
cellules('verre', (230, 116, 196, 255), (248, 192, 72, 255), (48, 10, 48, 255))
cellules('aurore', (64, 216, 160, 255), (224, 255, 240, 255), (18, 112, 88, 255))
cellules('metal', (180, 146, 60, 255), (226, 196, 104, 255), (58, 44, 16, 255))
W, Y = (228, 251, 255), (112, 232, 255)
yeux = lambda c, y=7: [(x, v, c) for x in (5, 6, 9, 10) for v in (y, y + 1)]
oeuf('givrelame', [(28, 42, 64), (46, 66, 98), (70, 94, 132), (106, 132, 168)], [Y, W, (156, 220, 238)], yeux(Y) + [(x, v, (156, 220, 238)) for x in (3, 12) for v in (2, 3, 4)])
oeuf('aurorine', [(18, 112, 88), (30, 172, 124), (64, 216, 160), (140, 244, 196)], [Y, W, (230, 116, 196)], yeux(Y) + [(x, v, (230, 116, 196)) for x in range(5, 11) for v in (11, 12)])
oeuf('vitrailline', [(90, 20, 82), (140, 36, 120), (188, 64, 160), (230, 116, 196)], [Y, W, (248, 192, 72)], yeux(Y) + [(x, v, (248, 192, 72)) for x in (7, 8) for v in range(2, 14)])
oeuf('cryolithe', [(14, 18, 48), (26, 32, 80), (42, 50, 114), (64, 74, 150)], [Y, W, (156, 220, 238)], yeux(Y) + yeux(W, 4))
oeuf('glasonneur', [(30, 38, 52), (48, 60, 80), (70, 84, 108), (96, 112, 136)], [Y, W, (180, 146, 60)], yeux(Y) + [(x, v, (180, 146, 60)) for x in range(5, 11) for v in (10, 11, 12)])
