#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures communes de la famille des glaces : particules (flocon, neige poudreuse, eclat de glace, paillette de givre,
souffle glace) et leurs fichiers particles/*.json, outils partages (oeuf d'apparition, planche d'apercu).
Usage : python art/famille_glace/textures_commun.py"""
import json
import math
import os
import random

from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(ICI, '..', '..', 'src', 'main', 'resources', 'assets', 'mmorpg')
PART = os.path.join(ASSETS, 'textures', 'particle', 'glace')
ITEM = os.path.join(ASSETS, 'textures', 'item')
GIVRE = [(31, 95, 140), (60, 149, 200), (108, 198, 236), (168, 232, 251), (226, 251, 255), (255, 255, 255)]
GLACE = [(18, 51, 82), (28, 80, 121), (44, 120, 170), (78, 166, 214), (137, 210, 242), (201, 239, 252), (242, 252, 255)]
NEIGE = [(143, 163, 187), (180, 198, 217), (213, 226, 238), (238, 244, 250), (255, 255, 255)]
FOURRURE = [(59, 71, 89), (89, 105, 127), (126, 143, 167), (166, 183, 204), (202, 216, 231), (231, 239, 247), (251, 253, 255)]
PEAU = [(22, 27, 34), (37, 44, 53), (54, 63, 74), (75, 85, 98)]


def img(w, h):
    return Image.new('RGBA', (w, h), (0, 0, 0, 0))


def ent_dir(key):
    d = os.path.join(ASSETS, 'textures', 'entity', key)
    os.makedirs(d, exist_ok=True)
    return d


def flocon():
    """Flocon 8 x 8 (4 formes) : etoiles a six branches simplifiees, coeur blanc, pointes bleutees."""
    shapes = [
        ['...4....', '.3.4.3..', '..343...', '4445444.', '..343...', '.3.4.3..', '...4....', '........'],
        ['........', '..3.3...', '...4....', '.34543..', '...4....', '..3.3...', '........', '........'],
        ['...3....', '3..4..3.', '.3.4.3..', '..454...', '.3.4.3..', '3..4..3.', '...3....', '........'],
        ['........', '........', '..4.4...', '...5....', '..4.4...', '........', '........', '........'],
    ]
    for i, rows in enumerate(shapes):
        im = img(8, 8)
        p = im.load()
        for y, r in enumerate(rows):
            for x, ch in enumerate(r):
                if ch != '.':
                    k = int(ch)
                    p[x, y] = (NEIGE[4] if k == 5 else GIVRE[k]) + (255 if k >= 4 else 210,)
        im.save(os.path.join(PART, f'flocon_{i}.png'))


def neige():
    """Bouffee de neige 8 x 8 (4 variantes) : grains blancs denses au centre, bord granuleux translucide bleute."""
    for i in range(4):
        rnd = random.Random(70 + i)
        im = img(8, 8)
        p = im.load()
        for y in range(8):
            for x in range(8):
                d = math.hypot(x - 3.5, y - 3.5) / (3.3 + 0.4 * rnd.random())
                if d < 1.0 and rnd.random() < 1.2 - d:
                    k = 4 if d < 0.45 else (3 if d < 0.75 else 2)
                    if rnd.random() < 0.2:
                        k = max(1, k - 1)
                    p[x, y] = NEIGE[k] + (int(255 * (1.15 - d * 0.7)) if d > 0.45 else 255,)
        im.save(os.path.join(PART, f'neige_{i}.png'))


def eclat():
    """Eclat de glace 8 x 8 (4 formes) : esquille translucide, arete claire, coeur bleu."""
    shapes = [
        ['........', '......6.', '.....64.', '....643.', '...642..', '..532...', '.42.....', '........'],
        ['........', '..66....', '.6543...', '.5432...', '..432...', '...2....', '........', '........'],
        ['........', '........', '.665544.', '.543322.', '..2..2..', '........', '........', '........'],
        ['........', '...6....', '..654...', '..543...', '..432...', '..322...', '...2....', '........'],
    ]
    for i, rows in enumerate(shapes):
        im = img(8, 8)
        p = im.load()
        for y, r in enumerate(rows):
            for x, ch in enumerate(r):
                if ch != '.':
                    k = int(ch)
                    p[x, y] = GLACE[k] + (255 if k >= 5 else 200,)
        im.save(os.path.join(PART, f'eclat_{i}.png'))


def givre():
    """Paillette de givre 8 x 8 en 4 etapes (etoile a quatre branches qui se resorbe en point)."""
    shapes = [
        ['...3....', '...4....', '...4....', '3445443.', '...4....', '...4....', '...3....', '........'],
        ['........', '...3....', '..242...', '.34543..', '..242...', '...3....', '........', '........'],
        ['........', '........', '...3....', '..353...', '...3....', '........', '........', '........'],
        ['........', '........', '........', '...4....', '........', '........', '........', '........'],
    ]
    for i, rows in enumerate(shapes):
        im = img(8, 8)
        p = im.load()
        for y, r in enumerate(rows):
            for x, ch in enumerate(r):
                if ch != '.':
                    k = int(ch)
                    p[x, y] = GIVRE[k] + (255 if k >= 3 else 180,)
        im.save(os.path.join(PART, f'givre_{i}.png'))


def souffle():
    """Souffle glace 16 x 16 (4 variantes) : volute de brume douce, bord diffus."""
    for i in range(4):
        rnd = random.Random(90 + i)
        im = img(16, 16)
        p = im.load()
        blobs = [(7.5 + rnd.uniform(-2, 2), 7.5 + rnd.uniform(-2, 2), rnd.uniform(3, 5)) for _ in range(4)]
        for y in range(16):
            for x in range(16):
                v = sum(max(0.0, 1 - math.hypot(x - bx, y - by) / br) for bx, by, br in blobs)
                if v > 0.15:
                    a = min(1.0, v) * 170
                    c = NEIGE[4] if v > 0.9 else (NEIGE[3] if v > 0.5 else NEIGE[2])
                    p[x, y] = c + (int(a),)
        im.save(os.path.join(PART, f'souffle_{i}.png'))


def particules_json():
    d = os.path.join(ASSETS, 'particles')
    for name in ('flocon', 'neige', 'eclat', 'givre', 'souffle'):
        with open(os.path.join(d, f'glace_{name}.json'), 'w', encoding='utf-8', newline='\n') as f:
            f.write(json.dumps({'textures': [f'mmorpg:glace/{name}_{i}' for i in range(4)]}, indent=2) + '\n')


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
    flocon()
    neige()
    eclat()
    givre()
    souffle()
    particules_json()
