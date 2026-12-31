#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets des mobs du Temple de Jade (textures/entity/jade_vfx/) et leurs oeufs d'apparition."""
import math
import os
import sys

from PIL import Image, ImageDraw

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, '..', '..', 'boss_donjons'))
from textures_commun import oeuf  # noqa: E402

D = os.path.join(ICI, '..', '..', '..', 'src', 'main', 'resources', 'assets', 'mmorpg', 'textures', 'entity', 'jade_vfx')
K = (6, 26, 18, 255)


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


def sceau():
    im, g = new(64, 64)
    g.ellipse([1, 1, 62, 62], outline=(80, 216, 150, 255), width=3)
    g.ellipse([7, 7, 56, 56], outline=(248, 212, 80, 230), width=1)
    for i in range(8):
        a = i * math.pi / 4
        x, y = 32 + 18 * math.cos(a), 32 + 18 * math.sin(a)
        g.polygon([(32 + 26 * math.cos(a), 32 + 26 * math.sin(a)), (x + 6 * math.cos(a + 1.6), y + 6 * math.sin(a + 1.6)), (32 + 10 * math.cos(a), 32 + 10 * math.sin(a)),
                   (x + 6 * math.cos(a - 1.6), y + 6 * math.sin(a - 1.6))], fill=(70, 166, 114, 150), outline=(182, 240, 200, 255))
    g.rectangle([25, 25, 38, 38], fill=(26, 92, 66, 220), outline=(248, 212, 80, 255), width=2)
    for y in (29, 33):
        g.line([(28, y), (35, y)], fill=(255, 242, 168, 255))
    g.line([(32, 28), (32, 35)], fill=(255, 242, 168, 255))
    save(im, 'sceau')


def perle():
    im, g = new(16, 16)
    g.ellipse([1, 1, 14, 14], fill=(70, 166, 114, 255), outline=K)
    g.ellipse([4, 4, 8, 8], fill=(214, 255, 232, 255))
    g.line([(3, 10), (12, 10)], fill=(248, 212, 80, 255))
    save(im, 'perle')


def eau():
    im, g = new(16, 16)
    g.ellipse([2, 2, 13, 13], fill=(64, 164, 204, 225), outline=(20, 80, 124, 255))
    g.ellipse([4, 4, 7, 7], fill=(230, 250, 255, 255))
    save(im, 'eau')


def flaque():
    im, g = new(64, 64)
    pts = [(32 + (28 + 3 * math.sin(i * 2.3)) * math.cos(i / 20 * 6.283), 32 + (28 + 3 * math.cos(i * 1.7)) * math.sin(i / 20 * 6.283)) for i in range(20)]
    g.polygon(pts, fill=(36, 120, 168, 150), outline=(124, 208, 232, 220))
    for r in (10, 19):
        g.ellipse([32 - r, 32 - r, 32 + r, 32 + r], outline=(208, 244, 255, 130))
    save(im, 'flaque')


for f in (sceau, perle, eau, flaque):
    f()
cellules('eclats', (70, 166, 114, 255), (182, 240, 200, 255), K)
cellules('papier', (240, 128, 32, 255), (255, 216, 120, 255), (106, 26, 8, 255))
cellules('pierre', (130, 130, 124, 255), (190, 190, 180, 255), (40, 40, 38, 255))
W, B, Y, R, C = (240, 255, 245), (10, 8, 10), (248, 212, 80), (200, 50, 26), (120, 240, 215)
yeux = lambda c, y=7: [(x, v, c) for x in (5, 6, 9, 10) for v in (y, y + 1)]
oeuf('lionjade', [(8, 37, 29), (26, 92, 66), (42, 128, 88), (118, 204, 150)], [Y, W, (15, 62, 46)], yeux(Y) + [(x, 11, W) for x in range(5, 11)])
oeuf('vulpenne', [(134, 130, 140), (212, 210, 216), (238, 236, 240), W], [R, C, W], yeux(Y) + [(x, 4, R) for x in (7, 8)] + [(x, 11, R) for x in (7, 8)])
oeuf('carpelong', [(60, 10, 8), (140, 30, 18), (184, 48, 26), (255, 138, 80)], [Y, W, R], yeux(W) + [(x, 8, B) for x in (6, 9)] + [(x, 11, Y) for x in range(6, 10)])
oeuf('jademoine', [(98, 18, 12), (140, 30, 18), (184, 48, 26), (224, 82, 42)], [Y, (70, 166, 114), B], [(x, y, (70, 166, 114)) for x in range(4, 12) for y in (5, 6)] + [(x, 10, W) for x in range(6, 10)])
oeuf('lampion', [(106, 26, 8), (208, 84, 20), (240, 128, 32), (255, 216, 120)], [C, Y, R], [(x, y, W) for x in range(6, 10) for y in range(6, 9)] + [(7, 7, B), (8, 7, B)] + [(x, 11, B) for x in range(5, 11)])
