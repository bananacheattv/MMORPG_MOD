#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures communes de la famille des squelettes du desert : particules (flammeche d'ame, bouffee de sable, eclat d'os)
et outils partages par les textures de chaque mob (oeuf d'apparition, planche d'apercu).
Usage : python art/famille_desert/textures_commun.py"""
import math
import os
import random

from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(ICI, '..', '..', 'src', 'main', 'resources', 'assets', 'mmorpg')
PART = os.path.join(ASSETS, 'textures', 'particle', 'desert')
ITEM = os.path.join(ASSETS, 'textures', 'item')
AME = [(11, 58, 66), (17, 98, 106), (26, 149, 143), (60, 201, 187), (138, 240, 226), (220, 255, 248)]
OS = [(62, 50, 38), (95, 79, 58), (133, 113, 85), (169, 147, 115), (201, 182, 147), (228, 214, 180), (246, 238, 214)]
SABLE = [(79, 55, 33), (112, 80, 47), (148, 105, 62), (184, 135, 81), (214, 167, 106), (236, 201, 141)]
BRONZE = [(51, 34, 14), (86, 58, 21), (127, 90, 29), (168, 125, 39), (208, 166, 58), (240, 210, 122)]


def img(w, h):
    return Image.new('RGBA', (w, h), (0, 0, 0, 0))


def ent_dir(key):
    d = os.path.join(ASSETS, 'textures', 'entity', key)
    os.makedirs(d, exist_ok=True)
    return d


def flamme_ame():
    """Flammeche d'ame 8 x 8 en 4 etapes (de la langue de feu a la braise qui s'eteint)."""
    shapes = [
        ['...5....', '..54....', '..454...', '.34543..', '.24554..', '.23443..', '..2332..', '...22...'],
        ['....5...', '...54...', '..4544..', '..3453..', '.23443..', '.12332..', '..1221..', '........'],
        ['........', '...4....', '..454...', '..343...', '..2332..', '..1221..', '...11...', '........'],
        ['........', '........', '...3....', '..343...', '..232...', '...1....', '........', '........'],
    ]
    for i, rows in enumerate(shapes):
        im = img(8, 8)
        p = im.load()
        for y, r in enumerate(rows):
            for x, ch in enumerate(r):
                if ch != '.':
                    k = int(ch)
                    p[x, y] = AME[k] + (255 if k >= 2 else 190,)
        im.save(os.path.join(PART, f'ame_{i}.png'))


def bouffee_sable():
    """Bouffee de sable 8 x 8 (4 variantes) : grains denses au centre, bord granuleux translucide."""
    for i in range(4):
        rnd = random.Random(40 + i)
        im = img(8, 8)
        p = im.load()
        for y in range(8):
            for x in range(8):
                d = math.hypot(x - 3.5, y - 3.5) / (3.2 + 0.4 * rnd.random())
                if d < 1.0 and rnd.random() < 1.15 - d:
                    k = 4 if d < 0.4 else (3 if d < 0.7 else 2)
                    if rnd.random() < 0.25:
                        k = max(1, k - 1)
                    p[x, y] = SABLE[k] + (int(255 * (1.1 - d * 0.6)) if d > 0.5 else 255,)
        im.save(os.path.join(PART, f'sable_{i}.png'))


def eclat_os():
    """Eclat d'os 8 x 8 (4 formes) : esquille claire a l'arete sombre."""
    shapes = [
        ['........', '......6.', '.....65.', '....652.', '...652..', '..642...', '.52.....', '........'],
        ['........', '..66....', '.6553...', '.5542...', '..432...', '...2....', '........', '........'],
        ['........', '........', '.666655.', '.544332.', '..2..2..', '........', '........', '........'],
        ['........', '...6....', '..656...', '..545...', '..434...', '..323...', '...2....', '........'],
    ]
    for i, rows in enumerate(shapes):
        im = img(8, 8)
        p = im.load()
        for y, r in enumerate(rows):
            for x, ch in enumerate(r):
                if ch != '.':
                    p[x, y] = OS[int(ch)] + (255,)
        im.save(os.path.join(PART, f'os_{i}.png'))


def oeuf(name, shell, spots, mark):
    """Oeuf d'apparition 16 x 16 : coque (palette shell), taches (spots), motif central (liste de (x, y, couleur))."""
    im = img(16, 16)
    p = im.load()
    rnd = random.Random(sum(map(ord, name)))
    for y in range(16):
        for x in range(16):
            dx, dy = (x - 7.5) / 5.6, (y - 8.8) / (7.0 if y > 8 else 7.6)
            d = dx * dx + dy * dy
            if d <= 1.0:
                col = shell[1] if d > 0.75 else shell[2]
                if x < 6 and y < 8 and d < 0.7:
                    col = shell[3]
                if rnd.random() < 0.09:
                    col = rnd.choice(spots)
                p[x, y] = col + (255,)
    for x, y, c in mark:
        p[x, y] = c + (255,)
    im.save(os.path.join(ITEM, f'{name}_spawn_egg.png'))


def planche(key, tiles):
    sc = 6
    ims = [Image.open(t) for t in tiles]
    out = Image.new('RGBA', (sum(i.width * sc + 12 for i in ims) + 12, max(i.height for i in ims) * sc + 24), (24, 22, 30, 255))
    x = 12
    for im in ims:
        big = im.resize((im.width * sc, im.height * sc), Image.NEAREST)
        out.alpha_composite(big, (x, 12))
        x += big.width + 12
    d = os.path.join(ICI, key, 'apercu')
    os.makedirs(d, exist_ok=True)
    out.save(os.path.join(d, 'vfx_planche.png'))


if __name__ == '__main__':
    os.makedirs(PART, exist_ok=True)
    flamme_ame()
    bouffee_sable()
    eclat_os()
