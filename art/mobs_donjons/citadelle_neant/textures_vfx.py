#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets des mobs du la Citadelle du Neant (textures/entity/citadelle_vfx/) et leurs oeufs."""
import math
import os
import sys

from PIL import Image, ImageDraw

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, '..', '..', 'boss_donjons'))
from textures_commun import oeuf  # noqa: E402

D = os.path.join(ICI, '..', '..', '..', 'src', 'main', 'resources', 'assets', 'mmorpg', 'textures', 'entity', 'citadelle_vfx')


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


def brume():
    im, g = new(32, 32)
    for x, y, r, c, a in ((8, 19, 6, (90, 30, 140), 190), (24, 20, 6, (90, 30, 140), 190), (13, 15, 7, (150, 80, 200), 200), (20, 14, 7, (190, 130, 240), 190), (16, 21, 6, (60, 16, 96), 200)):
        g.ellipse([x - r, y - r, x + r, y + r], fill=c + (a,))
    save(im, 'brume')


def murmure():
    im, g = new(16, 16)
    g.ellipse([1, 1, 14, 14], fill=(150, 70, 230, 255), outline=(230, 200, 255, 255), width=2)
    g.rectangle([5, 5, 6, 7], fill=(30, 4, 60, 255))
    g.rectangle([9, 5, 10, 7], fill=(4, 30, 36, 255))
    g.ellipse([6, 9, 9, 12], fill=(4, 30, 36, 255))
    save(im, 'orbe')


def pelote():
    im, g = new(16, 16)
    g.ellipse([1, 1, 14, 14], fill=(150, 80, 160, 255), outline=(60, 24, 70, 255))
    for k in range(3):
        g.arc([1 + k * 3, -2, 12 + k * 3, 12], 70, 180, fill=(220, 160, 230, 255))
        g.arc([-2, 2 + k * 3, 14, 16 + k * 2], 200, 300, fill=(100, 50, 120, 255))
    save(im, 'fruit')


def trait():
    im, g = new(16, 16)
    g.ellipse([1, 1, 14, 14], fill=(190, 120, 255, 255))
    g.ellipse([4, 4, 11, 11], fill=(255, 255, 255, 255))
    save(im, 'trait')


def toile():
    im, g = new(64, 64)
    for i in range(8):
        a = i / 8 * 2 * math.pi
        g.line([(32, 32), (32 + 31 * math.cos(a), 32 + 31 * math.sin(a))], fill=(224, 222, 230, 255), width=2)
    for r in (9, 17, 25, 31):
        pts = [(32 + r * math.cos(i / 8 * 2 * math.pi), 32 + r * math.sin(i / 8 * 2 * math.pi)) for i in range(9)]
        g.line(pts, fill=(196, 192, 204, 255), width=2)
    save(im, 'toile')


def sceau():
    im, g = new(64, 64)
    g.ellipse([1, 1, 62, 62], fill=(20, 4, 40, 190), outline=(180, 92, 255, 255), width=3)
    g.ellipse([11, 11, 52, 52], outline=(220, 170, 255, 255), width=2)
    for i in range(8):
        a = i / 8 * 2 * math.pi
        p = lambda r, da=0.0: (32 + r * math.cos(a + da), 32 + r * math.sin(a + da))
        g.polygon([p(29), p(22, 0.13), p(22, -0.13)], fill=(242, 228, 255, 255))
    g.ellipse([21, 25, 43, 39], outline=(242, 228, 255, 255), width=2)
    g.line([(17, 47), (47, 17)], fill=(242, 228, 255, 255), width=4)
    save(im, 'sceau')


brume()
murmure()
pelote()
trait()
toile()
sceau()
cellules('purpur', (170, 116, 170, 255), (204, 156, 202, 255), (72, 36, 78, 255))
cellules('end', (200, 200, 142, 255), (246, 246, 204, 255), (118, 118, 78, 255))
cellules('obsidienne', (38, 28, 60, 255), (132, 40, 224, 255), (6, 4, 12, 255))
cellules('chorus', (116, 54, 132, 255), (192, 124, 204, 255), (28, 12, 36, 255))
cellules('or', (192, 148, 40, 255), (252, 236, 156, 255), (46, 28, 4, 255))
P, W = (180, 92, 255), (242, 228, 255)
yeux = lambda c, y=7: [(x, v, c) for x in (5, 6, 9, 10) for v in (y, y + 1)]
oeuf('purpurgarde', [(72, 36, 78), (106, 58, 112), (140, 84, 142), (170, 116, 170)], [P, W, (226, 226, 172)], yeux(W, 6) + [(x, v, P) for x in (7, 8) for v in (10, 11)])
oeuf('chorusier', [(52, 22, 64), (82, 36, 96), (116, 54, 132), (154, 80, 168)], [P, W, (226, 226, 172)], [(x, v, (226, 226, 172)) for x in range(5, 11) for v in (5, 6, 7)] + yeux(P, 9))
oeuf('abymite', [(14, 10, 24), (24, 18, 40), (38, 28, 60), (56, 42, 84)], [P, W, (170, 116, 170)], [(x, v, P) for x in (3, 4, 11, 12) for v in (6, 7)] + yeux(W, 9))
oeuf('oracline', [(32, 18, 58), (52, 30, 90), (76, 44, 124), (106, 66, 160)], [P, W, (232, 196, 80)], [(x, 8, (232, 196, 80)) for x in range(4, 12)] + [(x, v, W) for x in (7, 8) for v in (5, 6)])
oeuf('vidaraigne', [(14, 10, 24), (38, 28, 60), (84, 16, 160), (132, 40, 224)], [P, W, (170, 116, 170)], yeux(W, 8) + [(x, v, P) for x in (6, 9) for v in (11, 12)])
