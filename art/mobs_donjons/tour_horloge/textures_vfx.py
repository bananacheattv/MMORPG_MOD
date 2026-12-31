#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets des mobs de la Tour de l'Horloge (textures/entity/horloge_vfx/) et leurs oeufs."""
import math
import os
import sys

from PIL import Image, ImageDraw

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, '..', '..', 'boss_donjons'))
from textures_commun import oeuf  # noqa: E402

D = os.path.join(ICI, '..', '..', '..', 'src', 'main', 'resources', 'assets', 'mmorpg', 'textures', 'entity', 'horloge_vfx')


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


def rouage(name, fill, hi, edge, dents, size):
    im, g = new(size, size)
    c = size / 2
    pts = []
    for i in range(dents * 4):
        a = i / (dents * 4) * 2 * math.pi
        r = c - 1 if i % 4 in (1, 2) else c * 0.74
        pts.append((c + r * math.cos(a), c + r * math.sin(a)))
    g.polygon(pts, fill=fill, outline=edge)
    g.ellipse([c * 0.55, c * 0.55, size - c * 0.55, size - c * 0.55], outline=hi)
    g.ellipse([c * 0.82, c * 0.82, size - c * 0.82, size - c * 0.82], fill=(0, 0, 0, 0), outline=edge)
    save(im, name)


def cadran(name, face, ink, rim):
    im, g = new(64, 64)
    g.ellipse([1, 1, 62, 62], fill=face, outline=rim, width=3)
    for i in range(12):
        a = i / 12 * 2 * math.pi
        r0 = 20 if i % 3 == 0 else 24
        g.line([(32 + r0 * math.cos(a), 32 + r0 * math.sin(a)), (32 + 28 * math.cos(a), 32 + 28 * math.sin(a))], fill=ink, width=3 if i % 3 == 0 else 1)
    g.line([(32, 32), (32, 10)], fill=ink, width=2)
    g.line([(32, 32), (47, 32)], fill=ink, width=3)
    g.ellipse([29, 29, 35, 35], fill=rim)
    save(im, name)


def aiguille(name, fill, hi):
    im, g = new(16, 16)
    g.polygon([(15, 1), (10, 3), (11, 4), (2, 13), (3, 14), (12, 5), (13, 6)], fill=fill, outline=(60, 36, 8, 255))
    g.ellipse([1, 10, 6, 15], outline=fill)
    g.line([(4, 12), (13, 3)], fill=hi)
    save(im, name)


def lame():
    im, g = new(16, 16)
    g.polygon([(15, 0), (15, 5), (8, 13), (2, 15), (1, 14), (3, 8), (10, 1)], fill=(170, 180, 196, 255), outline=(54, 58, 74, 255))
    g.polygon([(13, 2), (13, 4), (7, 11), (5, 11), (5, 9), (11, 3)], fill=(232, 238, 248, 255))
    save(im, 'lame')


rouage('engrenage', (188, 144, 36, 255), (255, 234, 160, 255), (60, 36, 8, 255), 8, 16)
rouage('grand_rouage', (188, 144, 36, 190), (255, 234, 160, 255), (60, 36, 8, 255), 12, 64)
cadran('cadran', (216, 210, 188, 210), (20, 18, 30, 255), (188, 144, 36, 255))
cadran('cadran_temps', (12, 68, 52, 170), (176, 255, 224, 255), (84, 208, 164, 255))
aiguille('aiguille', (228, 188, 72, 255), (255, 255, 240, 255))
lame()
cellules('laiton', (188, 144, 36, 255), (255, 234, 160, 255), (90, 60, 10, 255))
cellules('bois', (134, 90, 46, 255), (168, 120, 68, 255), (42, 24, 10, 255))
cellules('plume', (170, 180, 196, 255), (255, 255, 255, 255), (54, 58, 74, 255))
cellules('sable', (232, 200, 120, 255), (255, 240, 190, 255), (150, 110, 50, 255))
cellules('temps', (84, 208, 164, 255), (224, 255, 240, 255), (22, 112, 86, 255))
W, Y = (255, 240, 200), (255, 184, 48)
yeux = lambda c, y=7: [(x, v, c) for x in (5, 6, 9, 10) for v in (y, y + 1)]
oeuf('rouagier', [(90, 60, 10), (140, 100, 20), (188, 144, 36), (228, 188, 72)], [Y, W, (184, 94, 48)], yeux(Y) + [(x, v, (90, 60, 10)) for x in range(3, 13, 2) for v in (11, 12)])
oeuf('pendulier', [(42, 24, 10), (70, 42, 18), (100, 64, 30), (134, 90, 46)], [Y, W, (239, 235, 216)], yeux(Y) + [(x, v, (239, 235, 216)) for x in (7, 8) for v in (10, 11, 12, 13)])
oeuf('coucoulame', [(86, 10, 18), (138, 22, 32), (184, 42, 48), (224, 80, 72)], [Y, W, (228, 188, 72)], yeux(Y) + [(x, v, (228, 188, 72)) for x in range(6, 10) for v in (10, 11)])
oeuf('remontoir', [(32, 34, 48), (138, 22, 32), (184, 42, 48), (224, 80, 72)], [Y, W, (228, 188, 72)], yeux((20, 20, 26)) + [(x, v, (228, 188, 72)) for x in (7, 8) for v in range(2, 6)])
oeuf('chronophage', [(22, 14, 40), (38, 26, 66), (58, 42, 94), (84, 64, 130)], [Y, W, (84, 208, 164)], yeux((176, 255, 224)) + [(x, v, (188, 144, 36)) for x in range(5, 11) for v in (11,)])
