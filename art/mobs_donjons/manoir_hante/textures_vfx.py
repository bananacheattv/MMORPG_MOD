#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets des mobs du Manoir (textures/entity/manoir_vfx/) et leurs oeufs d'apparition.
Usage : python art/mobs_donjons/manoir_hante/textures_vfx.py"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, '..', '..', 'boss_donjons'))
from textures_commun import oeuf  # noqa: E402

D = os.path.join(ICI, '..', '..', '..', 'src', 'main', 'resources', 'assets', 'mmorpg', 'textures', 'entity', 'manoir_vfx')
K, SP, PA, PR, PRC, OR, ORS, AC, ACC, BL = ((14, 10, 20), (110, 196, 180), (230, 255, 246), (104, 52, 132), (176, 124, 196),
                                            (232, 204, 92), (108, 80, 18), (112, 122, 138), (200, 208, 218), (240, 244, 255))


def new(w, h):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def save(im, name):
    im.save(os.path.join(D, name + '.png'))


def a(c, v=255):
    return (*c, v)


def petale():
    im, g = new(16, 16)
    g.polygon([(8, 1), (13, 6), (11, 13), (8, 15), (5, 13), (3, 6)], fill=a(PR), outline=a(K))
    g.line([(8, 4), (8, 13)], fill=a(PRC), width=1)
    g.line([(6, 5), (5, 9)], fill=a(PRC), width=1)
    save(im, 'petale')


def eclats():
    im, g = new(64, 16)
    for k, pts in enumerate(([(2, 3), (13, 6), (6, 14)], [(8, 1), (13, 10), (8, 15), (4, 8)], [(3, 5), (10, 2), (13, 12), (6, 11)], [(2, 9), (14, 4), (9, 12)])):
        g.polygon([(x + 16 * k, y) for x, y in pts], fill=a(ACC), outline=a(K))
        g.line([(pts[0][0] + 16 * k + 2, pts[0][1] + 1), (pts[1][0] + 16 * k - 2, pts[1][1])], fill=a(BL), width=1)
    save(im, 'eclats')


def cristal():
    im, g = new(64, 16)                                   # u le long du tir
    g.polygon([(0, 8), (20, 2), (63, 8), (20, 14)], fill=(188, 220, 234, 235), outline=(74, 106, 140, 255))
    g.line([(6, 8), (60, 8)], fill=a(BL), width=2)
    save(im, 'cristal')


def plateau():
    im, g = new(64, 64)
    g.ellipse([1, 1, 62, 62], fill=a(AC), outline=a(ORS), width=2)
    g.ellipse([4, 4, 59, 59], outline=a(OR), width=4)
    g.ellipse([14, 14, 49, 49], fill=a(ACC), outline=a(AC), width=2)
    g.arc([10, 10, 53, 53], 190, 280, fill=a(BL), width=3)
    g.ellipse([26, 26, 37, 37], outline=a(ORS), width=2)
    save(im, 'plateau')


def main_spectrale():
    """Main dressee (le ruban couche la texture : u = du poignet au bout des doigts)."""
    im, g = new(64, 32)
    g.polygon([(0, 11), (26, 9), (34, 6), (34, 26), (26, 23), (0, 21)], fill=a(SP, 225))
    for y, x1 in ((6, 55), (11, 63), (17, 60), (22, 52)):
        g.line([(32, y + 2), (x1, y)], fill=a(SP, 240), width=4)
        g.line([(x1 - 6, y), (x1, y - 1)], fill=a(PA), width=2)
    g.line([(20, 24), (38, 31)], fill=a(SP, 230), width=4)
    g.line([(4, 16), (30, 16)], fill=a(PA, 200), width=2)
    save(im, 'main')


def lame():
    im, g = new(64, 16)
    g.polygon([(0, 2), (50, 4), (63, 8), (50, 12), (0, 14)], fill=a(SP, 235), outline=a(PA))
    g.line([(0, 8), (56, 8)], fill=a(BL), width=2)
    save(im, 'lame')


def tache():
    im, g = new(32, 32)
    g.ellipse([5, 5, 26, 26], fill=a(PR), outline=a(K))
    for x, y, r in ((6, 8, 3), (25, 22, 4), (22, 6, 3), (8, 25, 2)):
        g.ellipse([x - r, y - r, x + r, y + r], fill=a(PR))
    g.ellipse([11, 10, 18, 15], fill=a(PRC))
    g.ellipse([17, 18, 22, 22], fill=a(SP))
    save(im, 'tache')


def flaque():
    im, g = new(128, 128)
    rnd = np.random.default_rng(31)
    g.ellipse([22, 22, 106, 106], fill=(60, 24, 82, 225))
    for _ in range(46):
        th, r, s = rnd.random() * 6.283, 30 + rnd.random() * 26, 3 + rnd.random() * 9
        x, y = 64 + np.cos(th) * r, 64 + np.sin(th) * r
        s = min(s, 62 - r)
        g.ellipse([x - s, y - s, x + s, y + s], fill=(60, 24, 82, 225))
    for col, n in (((138, 78, 164, 235), 26), ((70, 144, 142, 230), 14), ((194, 160, 48, 230), 6)):
        for _ in range(n):
            th, r = rnd.random() * 6.283, rnd.random() * 34
            x, y, s = 64 + np.cos(th) * r, 64 + np.sin(th) * r, 3 + rnd.random() * 9
            g.ellipse([x - s, y - s * 0.6, x + s, y + s * 0.6], fill=col)
    save(im, 'flaque_peinture')


def heaume():
    im, g = new(32, 32)
    g.rectangle([7, 7, 24, 27], fill=a(AC), outline=a(K))
    g.rectangle([9, 9, 22, 11], fill=a(ACC))
    g.rectangle([7, 13, 24, 14], fill=a(OR))
    g.rectangle([9, 16, 22, 19], fill=a(K))
    for x in (11, 19):
        g.rectangle([x, 17, x + 2, 18], fill=a(PA))
    g.line([(16, 12), (16, 27)], fill=a(OR), width=2)
    for x in (11, 14, 19):
        g.line([(x, 22), (x, 25)], fill=a(K))
    g.polygon([(15, 6), (20, 1), (30, 4), (22, 7)], fill=a(PR), outline=a(K))
    save(im, 'heaume')


def note():
    im, g = new(16, 16)
    g.ellipse([2, 10, 8, 15], fill=a(OR), outline=a(ORS))
    g.line([(8, 12), (8, 1)], fill=a(OR), width=2)
    g.line([(9, 1), (14, 6)], fill=a(OR), width=2)
    save(im, 'note')


def fissures():
    im, g = new(128, 128)
    rnd = np.random.default_rng(9)
    for k in range(10):
        th = k / 10 * 6.283 + rnd.random() * 0.4
        x, y = 64.0, 64.0
        for i in range(6):
            t2 = th + (rnd.random() - 0.5) * 0.8
            x2, y2 = x + np.cos(t2) * 9.5, y + np.sin(t2) * 9.5
            g.line([(x, y), (x2, y2)], fill=a(K, 235), width=max(1, 5 - i))
            if i < 3:
                g.line([(x, y), (x2, y2)], fill=a(PA), width=1)
            x, y = x2, y2
    g.ellipse([54, 54, 74, 74], fill=a(SP, 200))
    save(im, 'fissures')


def oeufs():
    oeuf('valseur', [K, (36, 16, 48), PR, PRC], [SP, PA, OR], [(x, y, PA) for x in (5, 6, 9, 10) for y in (6, 7)] + [(x, 11, OR) for x in range(5, 11)])
    oeuf('lustrelle', [(68, 48, 10), ORS, (150, 118, 30), OR], [SP, PA, BL], [(x, y, PA) for x in (4, 7, 8, 11) for y in (6, 7)] + [(x, 10, BL) for x in range(4, 12)])
    oeuf('majordome', [K, (26, 23, 32), (51, 46, 62), (71, 64, 82)], [BL, PR, OR], [(x, y, BL) for x in (7, 8) for y in range(6, 12)] + [(6, 7, OR), (9, 7, OR)])
    oeuf('cadrevif', [ORS, (150, 118, 30), OR, (255, 240, 168)], [PR, SP, K], [(x, y, PR) for x in range(5, 11) for y in range(6, 12)] + [(6, 8, PA), (9, 8, PA)])
    oeuf('heaumevide', [(21, 23, 28), (56, 62, 74), AC, ACC], [OR, PR, SP], [(x, 8, K) for x in range(5, 11)] + [(6, 8, PA), (9, 8, PA)])


if __name__ == '__main__':
    os.makedirs(D, exist_ok=True)
    for fn in (petale, eclats, cristal, plateau, main_spectrale, lame, tache, flaque, heaume, note, fissures, oeufs):
        fn()
