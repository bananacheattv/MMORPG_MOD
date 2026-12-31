#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets des mobs de la Forteresse Infernale (textures/entity/forteresse_vfx/) et leurs oeufs."""
import math
import os
import sys

from PIL import Image, ImageDraw

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, '..', '..', 'boss_donjons'))
from textures_commun import oeuf  # noqa: E402

D = os.path.join(ICI, '..', '..', '..', 'src', 'main', 'resources', 'assets', 'mmorpg', 'textures', 'entity', 'forteresse_vfx')
K = (58, 10, 0, 255)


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


def feu():
    im, g = new(16, 16)
    g.polygon([(8, 0), (11, 5), (14, 9), (12, 14), (8, 15), (4, 14), (2, 9), (6, 6)], fill=(240, 106, 8, 235), outline=(192, 60, 0, 255))
    g.ellipse([5, 7, 11, 14], fill=(255, 210, 80, 255))
    g.ellipse([6, 10, 9, 13], fill=(255, 244, 176, 255))
    save(im, 'feu')


def flaque():
    im, g = new(64, 64)
    pts = [(32 + (27 + 4 * math.sin(i * 2.3)) * math.cos(i / 22 * 6.283), 32 + (27 + 4 * math.cos(i * 1.7)) * math.sin(i / 22 * 6.283)) for i in range(22)]
    g.polygon(pts, fill=(122, 28, 0, 180), outline=(255, 160, 32, 235))
    for x, y, r in ((22, 24, 5), (40, 36, 7), (26, 44, 3), (44, 20, 3), (33, 30, 2)):
        g.ellipse([x - r, y - r, x + r, y + r], fill=(240, 106, 8, 220), outline=(255, 210, 80, 240))
    save(im, 'flaque')


def carreau():
    im, g = new(16, 16)
    g.line([(1, 14), (10, 5)], fill=(108, 72, 48, 255), width=2)
    g.polygon([(8, 4), (15, 0), (11, 8)], fill=(255, 160, 32, 255), outline=(58, 10, 0, 255))
    g.line([(1, 11), (4, 14)], fill=(216, 74, 38, 255), width=2)
    save(im, 'carreau')


def cendre():
    im, g = new(16, 16)
    for x, y, r in ((6, 9, 5), (10, 7, 4), (9, 11, 4)):
        g.ellipse([x - r, y - r, x + r, y + r], fill=(84, 70, 72, 140))
    for x, y in ((5, 8), (10, 10), (9, 5)):
        g.point((x, y), fill=(255, 160, 32, 255))
    save(im, 'cendre')


def maillon():
    im, g = new(16, 16)
    g.ellipse([3, 0, 12, 15], outline=(56, 56, 64, 255), width=3)
    g.arc([4, 1, 11, 14], 180, 290, fill=(150, 150, 164, 255))
    save(im, 'maillon')


def barreau():
    im, g = new(8, 32)
    g.rectangle([2, 4, 5, 31], fill=(36, 36, 42, 255), outline=(8, 8, 10, 255))
    g.polygon([(3, 0), (4, 0), (6, 5), (1, 5)], fill=(255, 160, 32, 255))
    g.line([(3, 6), (3, 30)], fill=(112, 112, 124, 255))
    g.rectangle([2, 26, 5, 31], fill=(192, 60, 0, 255))
    save(im, 'barreau')


for f in (feu, flaque, carreau, cendre, maillon, barreau):
    f()
cellules('braises', (240, 106, 8, 240), (255, 210, 80, 255), K)
cellules('gravats', (84, 38, 36, 255), (142, 76, 66, 255), (20, 8, 10, 255))
cellules('fer', (56, 56, 64, 255), (130, 130, 142, 255), (8, 8, 10, 255))
W, B, Y = (255, 244, 176), (10, 8, 10), (255, 160, 32)
yeux = lambda c, y=7: [(x, v, c) for x in (5, 6, 9, 10) for v in (y, y + 1)]
oeuf('diablotin', [(84, 16, 10), (130, 28, 16), (176, 44, 24), (216, 74, 38)], [Y, W, (60, 36, 20)], yeux(Y) + [(x, 3, (188, 164, 124)) for x in (4, 11)])
oeuf('geolier', [(20, 8, 10), (60, 26, 30), (84, 38, 36), (112, 54, 52)], [Y, W, (112, 112, 124)], yeux(Y) + [(x, v, (80, 80, 90)) for x in (4, 7, 11) for v in range(4, 12)])
oeuf('balistar', [(36, 22, 12), (82, 52, 32), (108, 72, 48), (138, 98, 68)], [Y, W, (56, 56, 64)], yeux(Y) + [(x, 4, (255, 160, 32)) for x in range(3, 13)])
oeuf('cendrier', [(30, 20, 36), (48, 30, 54), (68, 44, 74), (90, 62, 96)], [Y, W, (170, 112, 26)], yeux(Y) + [(x, 11, Y) for x in range(6, 10)])
oeuf('taurebrase', [(38, 16, 20), (84, 38, 36), (112, 54, 52), (142, 76, 66)], [Y, W, (228, 208, 164)], yeux(Y) + [(x, v, (228, 208, 164)) for x in (3, 12) for v in (3, 4, 5)])
