#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets des mobs du Temple des Tempetes (textures/entity/tempetes_vfx/) et leurs oeufs."""
import math
import os
import sys

from PIL import Image, ImageDraw

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, '..', '..', 'boss_donjons'))
from textures_commun import oeuf  # noqa: E402

D = os.path.join(ICI, '..', '..', '..', 'src', 'main', 'resources', 'assets', 'mmorpg', 'textures', 'entity', 'tempetes_vfx')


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


def nuage():
    im, g = new(32, 32)
    for x, y, r, c, a in ((7, 20, 6, (176, 190, 222), 210), (25, 20, 6, (176, 190, 222), 210), (12, 16, 7, (206, 216, 240), 225), (20, 15, 8, (226, 234, 250), 225),
                          (16, 21, 6, (150, 164, 204), 220), (13, 13, 3, (246, 248, 255), 230)):
        g.ellipse([x - r, y - r, x + r, y + r], fill=c + (a,))
    g.rectangle([0, 25, 31, 31], fill=(0, 0, 0, 0))
    save(im, 'nuage')


def eclair():
    im, g = new(16, 16)
    g.polygon([(9, 0), (2, 9), (7, 9), (4, 15), (14, 6), (9, 6), (13, 0)], fill=(255, 240, 120, 255), outline=(40, 110, 220, 255))
    save(im, 'eclair')


def orbe():
    im, g = new(16, 16)
    g.ellipse([1, 1, 14, 14], fill=(40, 132, 232, 255), outline=(168, 236, 255, 255), width=2)
    g.ellipse([5, 5, 10, 10], fill=(255, 255, 255, 255))
    save(im, 'orbe')


def trait():
    im, g = new(16, 16)
    g.ellipse([1, 1, 14, 14], fill=(190, 236, 255, 255))
    g.ellipse([4, 4, 11, 11], fill=(255, 255, 255, 255))
    save(im, 'trait')


def plume():
    im, g = new(16, 16)
    g.polygon([(15, 0), (15, 6), (9, 13), (3, 15), (1, 13), (3, 7), (9, 1)], fill=(88, 104, 148, 255), outline=(20, 24, 44, 255))
    g.polygon([(13, 2), (13, 5), (8, 11), (5, 11), (5, 8), (10, 3)], fill=(168, 184, 216, 255))
    g.line([(2, 14), (13, 3)], fill=(255, 232, 80, 255), width=2)
    save(im, 'plume_foudre')


def sceau():
    im, g = new(64, 64)
    g.ellipse([1, 1, 62, 62], fill=(16, 26, 80, 150), outline=(234, 200, 84, 255), width=3)
    g.ellipse([10, 10, 53, 53], outline=(84, 192, 255, 255), width=2)
    for i in range(8):
        a = i / 8 * 2 * math.pi
        p = lambda r, da=0.0: (32 + r * math.cos(a + da), 32 + r * math.sin(a + da))
        g.polygon([p(29), p(23, 0.14), p(23, -0.14)], fill=(255, 240, 172, 255))
    g.polygon([(36, 14), (23, 35), (32, 35), (27, 50), (42, 27), (33, 27), (40, 14)], fill=(168, 236, 255, 255), outline=(40, 110, 220, 255))
    save(im, 'sceau')


nuage()
eclair()
orbe()
plume()
sceau()
trait()
cellules('marbre', (188, 194, 214, 255), (255, 255, 255, 255), (90, 96, 118, 255))
cellules('etoffe', (44, 62, 126, 255), (96, 124, 200, 255), (10, 16, 40, 255))
cellules('or', (194, 156, 44, 255), (255, 240, 172, 255), (94, 68, 12, 255))
cellules('goutte', (84, 160, 232, 255), (224, 244, 255, 255), (30, 80, 170, 255))
cellules('peau', (68, 114, 196, 255), (156, 196, 244, 255), (20, 40, 90, 255))
W, Y = (255, 248, 200), (255, 222, 40)
yeux = lambda c, y=7: [(x, v, c) for x in (5, 6, 9, 10) for v in (y, y + 1)]
oeuf('foudrelin', [(26, 50, 112), (42, 78, 156), (68, 114, 196), (106, 154, 224)], [Y, W, (84, 192, 255)], yeux(Y) + [(x, v, (168, 236, 255)) for x in (4, 11) for v in (2, 3, 4)])
oeuf('cumulon', [(48, 56, 86), (72, 84, 120), (102, 116, 156), (140, 154, 190)], [Y, W, (84, 192, 255)], yeux(Y) + [(x, v, (168, 236, 255)) for x in (5, 8, 11) for v in (11, 12, 13)])
oeuf('tonnerrolithe', [(110, 116, 140), (150, 156, 180), (188, 194, 214), (222, 226, 238)], [Y, W, (194, 156, 44)], yeux(Y) + [(x, v, (84, 192, 255)) for x in (7, 8) for v in (10, 11, 12)])
oeuf('griffoudre', [(130, 92, 56), (170, 126, 80), (218, 224, 240), (242, 244, 252)], [Y, W, (84, 192, 255)], yeux((40, 60, 120)) + [(x, v, (234, 200, 84)) for x in (7, 8) for v in (9, 10, 11)])
oeuf('tempestaire', [(16, 22, 52), (28, 40, 86), (44, 62, 126), (66, 90, 164)], [Y, W, (234, 200, 84)], yeux(Y) + [(x, v, (242, 244, 252)) for x in range(6, 10) for v in (10, 11, 12)])
