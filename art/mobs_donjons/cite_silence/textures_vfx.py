#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets des mobs du Cite du Silence (textures/entity/silence_vfx/) et leurs oeufs."""
import math
import os
import sys

from PIL import Image, ImageDraw

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, '..', '..', 'boss_donjons'))
from textures_commun import oeuf  # noqa: E402

D = os.path.join(ICI, '..', '..', '..', 'src', 'main', 'resources', 'assets', 'mmorpg', 'textures', 'entity', 'silence_vfx')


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
    for x, y, r, c, a in ((8, 19, 6, (30, 90, 100), 190), (24, 20, 6, (30, 90, 100), 190), (13, 15, 7, (60, 150, 156), 200), (20, 14, 7, (90, 190, 190), 190), (16, 21, 6, (20, 60, 72), 200)):
        g.ellipse([x - r, y - r, x + r, y + r], fill=c + (a,))
    save(im, 'brume')


def murmure():
    im, g = new(16, 16)
    g.ellipse([1, 1, 14, 14], fill=(20, 160, 168, 255), outline=(150, 246, 240, 255), width=2)
    g.rectangle([5, 5, 6, 7], fill=(4, 30, 36, 255))
    g.rectangle([9, 5, 10, 7], fill=(4, 30, 36, 255))
    g.ellipse([6, 9, 9, 12], fill=(4, 30, 36, 255))
    save(im, 'ame')


def pelote():
    im, g = new(16, 16)
    g.ellipse([1, 1, 14, 14], fill=(246, 244, 250, 255), outline=(150, 144, 160, 255))
    for k in range(3):
        g.arc([1 + k * 3, -2, 12 + k * 3, 12], 70, 180, fill=(255, 255, 255, 255))
        g.arc([-2, 2 + k * 3, 14, 16 + k * 2], 200, 300, fill=(190, 184, 200, 255))
    save(im, 'pelote')


def trait():
    im, g = new(16, 16)
    g.ellipse([1, 1, 14, 14], fill=(150, 246, 240, 255))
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
    g.ellipse([1, 1, 62, 62], fill=(4, 34, 42, 160), outline=(60, 216, 216, 255), width=3)
    g.ellipse([11, 11, 52, 52], outline=(150, 246, 240, 255), width=2)
    for i in range(8):
        a = i / 8 * 2 * math.pi
        p = lambda r, da=0.0: (32 + r * math.cos(a + da), 32 + r * math.sin(a + da))
        g.polygon([p(29), p(22, 0.13), p(22, -0.13)], fill=(232, 255, 255, 255))
    g.ellipse([21, 25, 43, 39], outline=(232, 255, 255, 255), width=2)
    g.line([(17, 47), (47, 17)], fill=(232, 255, 255, 255), width=4)
    save(im, 'sceau')


brume()
murmure()
pelote()
trait()
toile()
sceau()
cellules('sculk', (16, 86, 98, 255), (60, 216, 216, 255), (2, 16, 20, 255))
cellules('ardoise', (75, 83, 97, 255), (140, 150, 160, 255), (12, 14, 18, 255))
cellules('voile', (68, 120, 130, 255), (148, 196, 200, 255), (16, 34, 44, 255))
cellules('laine', (138, 132, 144, 255), (210, 206, 212, 255), (42, 40, 48, 255))
cellules('bronze', (84, 112, 86, 255), (160, 188, 148, 255), (20, 26, 20, 255))
W, Y = (232, 255, 255), (60, 216, 216)
yeux = lambda c, y=7: [(x, v, c) for x in (5, 6, 9, 10) for v in (y, y + 1)]
oeuf('ecouteur', [(5, 34, 42), (10, 58, 68), (16, 86, 98), (26, 120, 128)], [Y, W, (192, 188, 162)], [(x, v, (232, 255, 255)) for x in (3, 4, 11, 12) for v in (5, 6, 7)])
oeuf('chuchoteur', [(16, 34, 44), (28, 58, 72), (44, 86, 100), (68, 120, 130)], [Y, W, (192, 188, 162)], yeux(Y) + [(x, v, (4, 8, 12)) for x in (7, 8) for v in (10, 11)])
oeuf('ameporteur', [(28, 24, 36), (50, 44, 62), (76, 68, 88), (108, 98, 118)], [Y, W, (116, 148, 114)], yeux(Y) + [(x, v, (150, 246, 240)) for x in range(6, 10) for v in (10, 11, 12)])
oeuf('tisselaine', [(42, 40, 48), (72, 68, 78), (138, 132, 144), (173, 167, 176)], [Y, W, (40, 100, 110)], yeux(Y, 8) + [(x, v, (224, 220, 196)) for x in (6, 9) for v in (11, 12)])
oeuf('taciturne', [(24, 28, 36), (42, 48, 56), (66, 74, 84), (96, 106, 118)], [Y, W, (116, 148, 114)], [(x, 7, Y) for x in range(4, 12)] + [(x, v, (232, 255, 255)) for x in (7, 8) for v in (9, 10, 11, 12)])
