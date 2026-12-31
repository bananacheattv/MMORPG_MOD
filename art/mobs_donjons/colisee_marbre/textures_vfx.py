#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets des mobs du Colisee (textures/entity/colisee_vfx/) et leurs oeufs."""
import math
import os
import sys

from PIL import Image, ImageDraw

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, '..', '..', 'boss_donjons'))
from textures_commun import oeuf  # noqa: E402

D = os.path.join(ICI, '..', '..', '..', 'src', 'main', 'resources', 'assets', 'mmorpg', 'textures', 'entity', 'colisee_vfx')
K = (30, 16, 6, 255)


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


def filet():
    im, g = new(32, 32)
    for i in range(-32, 64, 6):
        g.line([(i, 0), (i + 32, 32)], fill=(196, 160, 104, 255), width=1)
        g.line([(i, 32), (i + 32, 0)], fill=(150, 112, 66, 255), width=1)
    g.ellipse([0, 0, 31, 31], outline=(120, 82, 40, 255), width=2)
    for i in range(8):
        x, y = 16 + 14 * math.cos(i / 8 * 6.283), 16 + 14 * math.sin(i / 8 * 6.283)
        g.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(210, 148, 56, 255), outline=K)
    mask = Image.new('L', (32, 32), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, 31, 31], fill=255)
    out = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    save(out, 'filet')


def fleche():
    im, g = new(16, 16)
    g.line([(2, 14), (12, 4)], fill=(138, 78, 40, 255), width=2)
    g.polygon([(15, 1), (9, 3), (13, 7)], fill=(230, 222, 206, 255), outline=K)
    g.polygon([(1, 11), (5, 11), (3, 15)], fill=(240, 236, 226, 255))
    g.polygon([(1, 11), (1, 15), (5, 15)], fill=(180, 42, 60, 255))
    save(im, 'fleche')


def plume():
    im, g = new(16, 16)
    g.polygon([(2, 14), (4, 7), (10, 2), (15, 0), (13, 7), (7, 12)], fill=(150, 106, 54, 255), outline=(50, 32, 16, 255))
    g.polygon([(10, 2), (15, 0), (13, 6)], fill=(240, 236, 226, 255))
    g.line([(0, 15), (13, 2)], fill=(248, 200, 104, 255))
    save(im, 'plume')


def sceau():
    im, g = new(64, 64)
    g.ellipse([1, 1, 62, 62], outline=(248, 200, 104, 255), width=2)
    g.ellipse([9, 9, 54, 54], outline=(210, 148, 56, 255))
    for i in range(16):
        a = i / 16 * 6.283
        g.line([(32 + 23 * math.cos(a), 32 + 23 * math.sin(a)), (32 + 30 * math.cos(a), 32 + 30 * math.sin(a))], fill=(255, 224, 150, 255), width=2)
    for a in (0.785, 2.356, 3.927, 5.498):
        g.line([(32, 32), (32 + 20 * math.cos(a), 32 + 20 * math.sin(a))], fill=(218, 74, 76, 255), width=2)
    save(im, 'sceau')


for f in (filet, fleche, plume, sceau):
    f()
cellules('sable', (216, 176, 112, 255), (246, 220, 160, 255), (140, 100, 54, 255))
cellules('marbre', (230, 222, 206, 255), (250, 246, 234, 255), (120, 112, 100, 255))
cellules('bronze', (210, 148, 56, 255), (248, 200, 104, 255), (76, 42, 10, 255))
cellules('crin', (156, 66, 28, 255), (196, 98, 42, 255), K)
cellules('duvet', (150, 106, 54, 255), (240, 236, 226, 255), (50, 32, 16, 255))
W, Y, C = (240, 236, 226), (255, 192, 64), (218, 74, 76)
yeux = lambda c, y=7: [(x, v, c) for x in (5, 6, 9, 10) for v in (y, y + 1)]
oeuf('retiaire', [(58, 10, 28), (94, 16, 42), (138, 26, 52), (180, 42, 60)], [Y, W, (210, 148, 56)], yeux(Y) + [(x, v, (210, 148, 56)) for x in (3, 8, 12) for v in (3, 4, 5)])
oeuf('myrmillon', [(76, 42, 10), (120, 70, 20), (168, 106, 34), (210, 148, 56)], [Y, W, C], yeux(Y) + [(x, v, C) for x in (7, 8) for v in (1, 2, 3, 4)])
oeuf('fauvarene', [(84, 48, 10), (132, 80, 20), (180, 118, 32), (216, 158, 56)], [Y, W, (156, 66, 28)], yeux(Y) + [(x, v, (156, 66, 28)) for x in range(3, 13) for v in (3, 12)])
oeuf('sagittaure', [(48, 16, 10), (80, 28, 14), (118, 44, 20), (156, 66, 28)], [Y, W, (204, 146, 100)], yeux(Y) + [(x, v, (204, 146, 100)) for x in range(5, 11) for v in (10, 11)])
oeuf('aquilin', [(50, 32, 16), (80, 52, 26), (114, 76, 38), (150, 106, 54)], [Y, W, Y], yeux(Y) + [(x, v, W) for x in range(5, 11) for v in (3, 4)])
