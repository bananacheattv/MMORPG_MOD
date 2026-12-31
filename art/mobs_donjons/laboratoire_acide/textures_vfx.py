#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets des mobs du Laboratoire Corrompu (textures/entity/labo_vfx/) et leurs oeufs d'apparition."""
import math
import os
import sys

from PIL import Image, ImageDraw

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, '..', '..', 'boss_donjons'))
from textures_commun import oeuf  # noqa: E402

D = os.path.join(ICI, '..', '..', '..', 'src', 'main', 'resources', 'assets', 'mmorpg', 'textures', 'entity', 'labo_vfx')
K = (20, 48, 10, 255)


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


def goutte():
    im, g = new(16, 16)
    g.ellipse([2, 2, 13, 13], fill=(118, 188, 24, 235), outline=K)
    g.ellipse([4, 4, 8, 7], fill=(246, 255, 200, 255))
    save(im, 'goutte')


def flaque():
    im, g = new(64, 64)
    pts = [(32 + (27 + 4 * math.sin(i * 2.3)) * math.cos(i / 22 * 6.283), 32 + (27 + 4 * math.cos(i * 1.7)) * math.sin(i / 22 * 6.283)) for i in range(22)]
    g.polygon(pts, fill=(90, 160, 20, 175), outline=(216, 255, 112, 235))
    for x, y, r in ((22, 24, 5), (40, 36, 7), (26, 44, 3), (44, 20, 3), (33, 30, 2)):
        g.ellipse([x - r, y - r, x + r, y + r], fill=(168, 224, 48, 210), outline=(246, 255, 200, 230))
    save(im, 'flaque')


def fiole():
    im, g = new(16, 16)
    g.ellipse([3, 6, 12, 15], fill=(168, 224, 48, 255), outline=(36, 72, 74, 255))
    g.rectangle([6, 2, 9, 7], fill=(196, 236, 224, 230), outline=(36, 72, 74, 255))
    g.rectangle([6, 0, 9, 2], fill=(108, 72, 48, 255))
    g.point((5, 9), fill=(255, 255, 255, 255))
    save(im, 'fiole')


def dard():
    im, g = new(16, 16)
    g.polygon([(1, 14), (9, 5), (15, 1), (11, 7), (3, 15)], fill=(224, 216, 180, 255), outline=(60, 50, 30, 255))
    g.ellipse([1, 11, 5, 15], fill=(168, 224, 48, 255))
    save(im, 'dard')


def buee():
    im, g = new(16, 16)
    for x, y, r in ((6, 9, 5), (10, 7, 4), (9, 11, 4)):
        g.ellipse([x - r, y - r, x + r, y + r], fill=(216, 244, 228, 120))
    g.ellipse([5, 5, 10, 10], fill=(250, 255, 252, 160))
    save(im, 'buee')


def croix():
    im, g = new(16, 16)
    g.polygon([(6, 1), (9, 1), (9, 6), (14, 6), (14, 9), (9, 9), (9, 14), (6, 14), (6, 9), (1, 9), (1, 6), (6, 6)], fill=(168, 224, 48, 255), outline=(246, 255, 200, 255))
    save(im, 'croix')


for f in (goutte, flaque, fiole, dard, buee, croix):
    f()
cellules('gouttes', (118, 188, 24, 240), (216, 255, 112, 255), K)
cellules('gravats', (110, 96, 88, 255), (176, 160, 148, 255), (34, 26, 22, 255))
cellules('verre', (148, 200, 192, 200), (240, 255, 250, 255), (36, 72, 74, 255))
G, Gd, Gl, W, B, Y = (118, 188, 24), (44, 90, 12), (216, 255, 112), (240, 255, 245), (10, 8, 10), (168, 224, 48)
yeux = lambda c, y=7: [(x, v, c) for x in (5, 6, 9, 10) for v in (y, y + 1)]
oeuf('homoncule', [(62, 70, 58), (138, 148, 116), (174, 182, 148), (206, 212, 180)], [Y, W, (60, 36, 20)], yeux(Y) + [(x, 11, W) for x in (6, 8, 10)])
oeuf('cuvard', [(92, 60, 52), (134, 88, 74), (172, 122, 102), (204, 156, 130)], [Y, Gl, (108, 54, 20)], yeux(Y) + [(x, 4, (194, 116, 46)) for x in range(5, 11)])
oeuf('alambique', [(66, 32, 12), (152, 82, 30), (194, 116, 46), (228, 156, 76)], [Y, Gl, (255, 204, 132)], yeux(Y) + [(x, 11, Y) for x in range(6, 10)])
oeuf('chimerat', [(22, 18, 20), (62, 54, 62), (88, 78, 86), (118, 106, 112)], [Y, (224, 136, 132), W], yeux(Y) + [(x, 11, (224, 136, 132)) for x in range(6, 10)])
oeuf('gelatide', [Gd, (76, 140, 16), G, Y], [Gl, W, (224, 216, 180)], [(x, y, W) for x in (5, 6, 9, 10) for y in (7, 8)] + [(6, 8, B), (9, 8, B)] + [(x, 11, B) for x in range(5, 11)])
