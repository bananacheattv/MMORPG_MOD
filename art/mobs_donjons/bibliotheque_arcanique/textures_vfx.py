#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets des mobs de la Bibliotheque Arcanique (textures/entity/biblio_vfx/) et leurs oeufs."""
import math
import os
import sys

from PIL import Image, ImageDraw

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, '..', '..', 'boss_donjons'))
from textures_commun import oeuf  # noqa: E402

D = os.path.join(ICI, '..', '..', '..', 'src', 'main', 'resources', 'assets', 'mmorpg', 'textures', 'entity', 'biblio_vfx')
K = (20, 12, 40, 255)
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




def page():
    im, g = new(16, 16)
    g.polygon([(3, 1), (13, 3), (12, 15), (2, 13)], fill=(228, 210, 156, 255), outline=(106, 82, 48, 255))
    for y in (5, 7, 9, 11):
        g.line([(4, y), (11, y + 1)], fill=(58, 42, 120, 255))
    save(im, 'page')


def rune():
    im, g = new(64, 64)
    g.ellipse([1, 1, 62, 62], outline=(144, 188, 255, 255), width=2)
    g.ellipse([10, 10, 53, 53], outline=(88, 128, 240, 255), width=1)
    pts = [(32 + 26 * math.cos(i * 4 * math.pi / 5 - math.pi / 2), 32 + 26 * math.sin(i * 4 * math.pi / 5 - math.pi / 2)) for i in range(5)]
    for i in range(5):
        g.line([pts[i], pts[(i + 1) % 5]], fill=(144, 188, 255, 255))
    for i in range(12):
        x, y = 32 + 27 * math.cos(i / 12 * 6.283), 32 + 27 * math.sin(i / 12 * 6.283)
        g.rectangle([x - 1, y - 2, x + 1, y + 2], fill=(224, 240, 255, 255))
    save(im, 'rune')


def encre():
    im, g = new(64, 64)
    pts = [(32 + (26 + 5 * math.sin(i * 2.3)) * math.cos(i / 22 * 6.283), 32 + (26 + 5 * math.cos(i * 1.7)) * math.sin(i / 22 * 6.283)) for i in range(22)]
    g.polygon(pts, fill=(14, 8, 34, 225), outline=(86, 64, 164, 245))
    for x, y, r in ((22, 24, 5), (40, 36, 7), (26, 44, 3), (44, 20, 3), (33, 30, 2)):
        g.ellipse([x - r, y - r, x + r, y + r], fill=(30, 18, 66, 235), outline=(108, 90, 210, 240))
    save(im, 'encre')


def goutte():
    im, g = new(16, 16)
    g.polygon([(8, 0), (12, 7), (13, 11), (8, 15), (3, 11), (4, 7)], fill=(37, 26, 84, 245), outline=(12, 8, 32, 255))
    g.ellipse([5, 7, 8, 10], fill=(144, 120, 240, 255))
    save(im, 'goutte')


def plume():
    im, g = new(16, 16)
    g.polygon([(2, 14), (4, 7), (10, 2), (15, 0), (13, 7), (7, 12)], fill=(100, 192, 184, 255), outline=(28, 92, 102, 255))
    g.line([(0, 15), (13, 2)], fill=(232, 196, 68, 255))
    save(im, 'plume')


def etoile():
    im, g = new(16, 16)
    g.polygon([(8, 0), (10, 6), (16, 8), (10, 10), (8, 16), (6, 10), (0, 8), (6, 6)], fill=(255, 240, 136, 255), outline=(192, 148, 36, 255))
    g.rectangle([7, 7, 9, 9], fill=(255, 255, 255, 255))
    save(im, 'etoile')


def tome():
    im, g = new(16, 16)
    g.rectangle([2, 1, 13, 14], fill=(140, 40, 38, 255), outline=(62, 14, 18, 255))
    g.rectangle([4, 2, 12, 13], outline=(232, 196, 68, 255))
    g.ellipse([6, 5, 10, 9], fill=(144, 188, 255, 255))
    g.line([(13, 2), (13, 13)], fill=(228, 210, 156, 255), width=2)
    save(im, 'tome')


for f in (page, rune, encre, goutte, plume, etoile, tome):
    f()
cellules('papier', (228, 210, 156, 255), (251, 240, 200, 255), (106, 82, 48, 255))
cellules('cuir', (140, 40, 38, 255), (212, 100, 68, 255), (32, 6, 8, 255))
cellules('tache', (58, 42, 120, 255), (86, 64, 164, 255), K)
cellules('laiton', (192, 148, 36, 255), (255, 240, 136, 255), (44, 28, 4, 255))
W, Y, C = (224, 240, 255), (255, 228, 90), (144, 188, 255)
yeux = lambda c, y=7: [(x, v, c) for x in (5, 6, 9, 10) for v in (y, y + 1)]
oeuf('grimoirin', [(62, 14, 18), (98, 24, 28), (140, 40, 38), (176, 64, 48)], [Y, W, (228, 210, 156)], yeux(Y) + [(x, v, (228, 210, 156)) for x in range(4, 12) for v in (11, 12)])
oeuf('encrelin', [(12, 8, 32), (23, 16, 56), (37, 26, 84), (58, 42, 120)], [Y, W, C], yeux(Y) + [(x, 3, C) for x in range(5, 11)])
oeuf('relieur', [(16, 22, 62), (26, 38, 96), (40, 60, 136), (60, 88, 176)], [Y, W, (232, 196, 68)], yeux(Y) + [(x, v, (232, 196, 68)) for x in range(3, 13) for v in (3, 11)])
oeuf('plumacier', [(28, 92, 102), (52, 144, 148), (100, 192, 184), (168, 228, 212)], [Y, W, (232, 196, 68)], yeux(Y) + [(8, v, (232, 196, 68)) for v in range(2, 14)])
oeuf('astrolabe', [(88, 60, 8), (140, 100, 18), (192, 148, 36), (232, 196, 68)], [Y, W, C], yeux(C) + [(x, v, C) for x in (3, 12) for v in range(5, 11)])
