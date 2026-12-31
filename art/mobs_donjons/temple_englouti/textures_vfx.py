#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets des mobs de la Temple Englouti (textures/entity/englouti_vfx/) et leurs oeufs."""
import math
import os
import sys

from PIL import Image, ImageDraw

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, '..', '..', 'boss_donjons'))
from textures_commun import oeuf  # noqa: E402

D = os.path.join(ICI, '..', '..', '..', 'src', 'main', 'resources', 'assets', 'mmorpg', 'textures', 'entity', 'englouti_vfx')
K = (4, 30, 40, 255)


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


def eau():
    im, g = new(16, 16)
    g.polygon([(8, 0), (12, 7), (13, 11), (8, 15), (3, 11), (4, 7)], fill=(16, 160, 180, 230), outline=(8, 100, 122, 255))
    g.ellipse([6, 7, 10, 12], fill=(128, 252, 240, 255))
    g.point((7, 8), fill=(255, 255, 255, 255))
    save(im, 'eau')


def bulle():
    im, g = new(16, 16)
    g.ellipse([1, 1, 14, 14], fill=(80, 220, 230, 60), outline=(160, 252, 244, 230))
    g.arc([3, 3, 12, 12], 180, 270, fill=(255, 255, 255, 255))
    g.point((11, 11), fill=(224, 255, 250, 255))
    save(im, 'bulle')


def encre():
    im, g = new(64, 64)
    pts = [(32 + (26 + 5 * math.sin(i * 2.3)) * math.cos(i / 22 * 6.283), 32 + (26 + 5 * math.cos(i * 1.7)) * math.sin(i / 22 * 6.283)) for i in range(22)]
    g.polygon(pts, fill=(14, 10, 34, 215), outline=(74, 48, 144, 240))
    for x, y, r in ((22, 24, 5), (40, 36, 7), (26, 44, 3), (44, 20, 3), (33, 30, 2)):
        g.ellipse([x - r, y - r, x + r, y + r], fill=(30, 18, 66, 230), outline=(108, 76, 192, 240))
    save(im, 'encre')


def trait():
    im, g = new(16, 16)
    g.line([(1, 14), (10, 5)], fill=(48, 216, 220, 255), width=2)
    g.polygon([(8, 4), (15, 0), (11, 8)], fill=(224, 255, 250, 255), outline=(8, 100, 122, 255))
    g.line([(1, 11), (4, 14)], fill=(16, 160, 180, 255), width=2)
    save(im, 'trait')


for f in (eau, bulle, encre, trait):
    f()
cellules('ecailles', (44, 140, 122, 255), (128, 252, 240, 255), K)
cellules('nacre', (228, 210, 214, 255), (255, 248, 240, 255), (104, 80, 100, 255))
cellules('gelee', (108, 76, 192, 220), (192, 172, 250, 255), (26, 14, 56, 255))
cellules('gravats', (46, 74, 68, 255), (100, 140, 120, 255), (6, 20, 22, 255))
W, B, Y = (224, 255, 250), (6, 6, 14), (48, 216, 220)
yeux = lambda c, y=7: [(x, v, c) for x in (5, 6, 9, 10) for v in (y, y + 1)]
oeuf('murenoir', [(10, 42, 52), (16, 70, 78), (25, 104, 100), (44, 140, 122)], [Y, W, (192, 58, 52)], yeux(Y) + [(x, 3, (192, 58, 52)) for x in range(4, 12)])
oeuf('tritonide', [(16, 70, 78), (25, 104, 100), (44, 140, 122), (76, 180, 148)], [Y, W, (196, 168, 76)], yeux(Y) + [(x, 3, (196, 168, 76)) for x in range(4, 12)])
oeuf('medusel', [(46, 28, 98), (74, 48, 144), (108, 76, 192), (148, 120, 228)], [Y, W, (128, 252, 240)], yeux(Y) + [(x, v, (128, 252, 240)) for x in (4, 7, 11) for v in range(10, 13)])
oeuf('nautilame', [(104, 80, 100), (152, 124, 146), (196, 170, 184), (230, 210, 214)], [Y, W, (192, 58, 52)], yeux(Y) + [(x, v, (192, 58, 52)) for x in (4, 8, 12) for v in (3, 4, 10, 11)])
oeuf('abyssin', [(14, 16, 32), (23, 26, 52), (34, 38, 74), (50, 56, 98)], [Y, W, (228, 222, 192)], yeux(Y) + [(x, v, (228, 222, 192)) for x in (4, 6, 8, 10) for v in (11, 12)])
