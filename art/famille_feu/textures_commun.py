#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures communes de la famille de feu : particules (braise, langue de flamme, fumee, cendre) et outils partages par les
textures de chaque mob (oeuf d'apparition, planche d'apercu).
Usage : python art/famille_feu/textures_commun.py"""
import json
import math
import os
import random

from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(ICI, '..', '..', 'src', 'main', 'resources', 'assets', 'mmorpg')
PART = os.path.join(ASSETS, 'textures', 'particle', 'feu')
ITEM = os.path.join(ASSETS, 'textures', 'item')
MAGMA = [(74, 8, 2), (138, 22, 4), (200, 53, 8), (240, 106, 18), (255, 165, 42), (255, 216, 106), (255, 246, 214)]
BASALTE = [(14, 10, 9), (26, 19, 17), (42, 31, 26), (60, 44, 36), (82, 60, 48), (107, 79, 62), (134, 102, 82)]
CENDRE = [(29, 26, 25), (50, 45, 42), (75, 68, 63), (103, 94, 87), (135, 128, 117), (170, 162, 150)]
LAITON = [(47, 29, 10), (86, 53, 16), (132, 85, 22), (176, 125, 34), (214, 168, 56), (242, 210, 118)]
OBSI = [(8, 6, 12), (20, 14, 28), (34, 23, 46), (53, 35, 69), (76, 50, 99)]


def img(w, h):
    return Image.new('RGBA', (w, h), (0, 0, 0, 0))


def ent_dir(key):
    d = os.path.join(ASSETS, 'textures', 'entity', key)
    os.makedirs(d, exist_ok=True)
    return d


def from_rows(rows, pal, alpha_min=2):
    im = img(len(rows[0]), len(rows))
    p = im.load()
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != '.':
                k = int(ch)
                p[x, y] = pal[k] + (255 if k >= alpha_min else 200,)
    return im


def braise():
    """Braise 8 x 8 en 4 etapes : etincelle a coeur blanc, puis point rouge qui s'eteint."""
    shapes = [
        ['........', '........', '...5....', '..565...', '...54...', '....3...', '........', '........'],
        ['........', '........', '...4....', '..454...', '...43...', '........', '........', '........'],
        ['........', '........', '........', '...3....', '..343...', '...2....', '........', '........'],
        ['........', '........', '........', '...2....', '...21...', '........', '........', '........'],
    ]
    for i, rows in enumerate(shapes):
        from_rows(rows, MAGMA, 1).save(os.path.join(PART, f'braise_{i}.png'))


def flamme():
    """Langue de flamme 8 x 8 en 4 etapes (flamme haute a coeur jaune -> petite flamme rouge -> braise)."""
    shapes = [
        ['....5...', '...54...', '...554..', '..4654..', '..45654.', '.345543.', '.234432.', '..2332..'],
        ['........', '....4...', '...454..', '..4554..', '..34543.', '.23443..', '..2332..', '...22...'],
        ['........', '........', '...3....', '..343...', '..3443..', '.2332...', '..221...', '........'],
        ['........', '........', '........', '...2....', '..232...', '..121...', '...1....', '........'],
    ]
    for i, rows in enumerate(shapes):
        from_rows(rows, MAGMA, 2).save(os.path.join(PART, f'flamme_{i}.png'))


def fumee():
    """Fumee 8 x 8 (4 variantes) : volute sombre, bord granuleux translucide."""
    for i in range(4):
        rnd = random.Random(70 + i)
        im = img(8, 8)
        p = im.load()
        for y in range(8):
            for x in range(8):
                d = math.hypot(x - 3.5 + rnd.uniform(-0.4, 0.4), y - 3.5) / (3.4 + 0.3 * rnd.random())
                if d < 1.0 and rnd.random() < 1.2 - d:
                    k = 1 if d < 0.45 else (2 if d < 0.75 else 3)
                    if rnd.random() < 0.2:
                        k = min(4, k + 1)
                    p[x, y] = CENDRE[k] + (int(230 * (1.15 - d)),)
        im.save(os.path.join(PART, f'fumee_{i}.png'))


def cendre():
    """Flocon de cendre 8 x 8 (4 formes) : paillette grise, parfois un coeur encore rouge."""
    shapes = [
        ['........', '........', '...44...', '..4534..', '...33...', '........', '........', '........'],
        ['........', '........', '..4.....', '..543...', '...32...', '....2...', '........', '........'],
        ['........', '........', '........', '..4544..', '..3r3...', '........', '........', '........'],
        ['........', '...4....', '..454...', '...3....', '........', '........', '........', '........'],
    ]
    for i, rows in enumerate(shapes):
        im = img(8, 8)
        p = im.load()
        for y, r in enumerate(rows):
            for x, ch in enumerate(r):
                if ch == 'r':
                    p[x, y] = MAGMA[3] + (255,)
                elif ch != '.':
                    p[x, y] = CENDRE[int(ch)] + (255,)
        im.save(os.path.join(PART, f'cendre_{i}.png'))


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


def particules_json():
    d = os.path.join(ASSETS, 'particles')
    for name in ('braise', 'flamme', 'fumee', 'cendre'):
        with open(os.path.join(d, f'feu_{name}.json'), 'w', encoding='utf-8', newline='\n') as f:
            f.write(json.dumps({'textures': [f'mmorpg:feu/{name}_{i}' for i in range(4)]}, indent=2) + '\n')


if __name__ == '__main__':
    os.makedirs(PART, exist_ok=True)
    braise()
    flamme()
    fumee()
    cendre()
    particules_json()
