#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures communes de la famille de l'End : particules (flammeche et flamme de neant, etincelle d'etoile, eclat
d'obsidienne, poussiere de pierre de l'End), leurs fichiers particles/*.json, et outils partages (oeuf, planche).
Usage : python art/famille_end/textures_commun.py"""
import json
import math
import os
import random

from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(ICI, '..', '..', 'src', 'main', 'resources', 'assets', 'mmorpg')
PART = os.path.join(ASSETS, 'textures', 'particle', 'end')
ITEM = os.path.join(ASSETS, 'textures', 'item')
VIDE = [(42, 6, 64), (79, 14, 120), (127, 34, 180), (176, 78, 230), (216, 140, 255), (246, 220, 255)]
OBSI = [(7, 5, 12), (17, 11, 28), (28, 18, 48), (42, 27, 69), (60, 40, 98), (86, 57, 138)]
PIERRE = [(93, 88, 56), (127, 122, 79), (162, 157, 106), (196, 191, 134), (220, 216, 160), (240, 237, 196)]
CHORUS = [(59, 33, 80), (90, 52, 120), (125, 79, 160), (161, 115, 196), (198, 156, 224), (230, 205, 245)]
PURPUR = [(58, 31, 69), (90, 49, 104), (122, 74, 140), (154, 104, 170), (185, 140, 198), (214, 180, 224)]
OR = [(58, 42, 16), (94, 71, 24), (138, 108, 34), (184, 149, 46), (220, 192, 74), (246, 228, 138)]


def img(w, h):
    return Image.new('RGBA', (w, h), (0, 0, 0, 0))


def ent_dir(key):
    d = os.path.join(ASSETS, 'textures', 'entity', key)
    os.makedirs(d, exist_ok=True)
    return d


def _rows(name, shapes, pal, alpha_low=190):
    for i, rows in enumerate(shapes):
        im = img(8, 8)
        p = im.load()
        for y, r in enumerate(rows):
            for x, ch in enumerate(r):
                if ch != '.':
                    k = int(ch)
                    p[x, y] = pal[k] + (255 if k >= 2 else alpha_low,)
        im.save(os.path.join(PART, f'{name}_{i}.png'))


def flammeche():
    """Flammeche de neant 8 x 8 en 4 etapes (langue de feu violette a coeur blanc -> braise)."""
    _rows('neant', [
        ['...5....', '..54....', '..454...', '.34543..', '.24554..', '.23443..', '..2332..', '...22...'],
        ['....5...', '...54...', '..4544..', '..3453..', '.23443..', '.12332..', '..1221..', '........'],
        ['........', '...4....', '..454...', '..343...', '..2332..', '..1221..', '...11...', '........'],
        ['........', '........', '...3....', '..343...', '..232...', '...1....', '........', '........'],
    ], VIDE)


def flamme():
    """Grosse flamme de neant 16 x 16 en 4 etapes : boule de feu ronde a coeur blanc, puis fumee violette effilochee."""
    for i in range(4):
        rnd = random.Random(70 + i)
        im = img(16, 16)
        p = im.load()
        for y in range(16):
            for x in range(16):
                d = math.hypot(x - 7.5, y - 7.5) / (7.2 - 0.3 * i)
                d += 0.18 * (rnd.random() - 0.5) + 0.06 * i * math.sin(x * 1.3 + y * 0.7 + i)
                if d < 1.0:
                    core = max(0, 5 - i - int(d * (6 - i * 0.5)))
                    k = min(5, core)
                    if i >= 2 and rnd.random() < 0.15 * i:
                        continue
                    a = 255 if d < 0.75 else int(255 * (1 - d) / 0.25)
                    p[x, y] = VIDE[k] + (a,)
        im.save(os.path.join(PART, f'flamme_{i}.png'))


def etincelle():
    """Etincelle d'etoile 8 x 8 : croix a quatre branches qui scintille (4 images : petite, grande, en X, point)."""
    _rows('etincelle', [
        ['........', '...4....', '...5....', '.45554..', '...5....', '...4....', '........', '........'],
        ['...3....', '...4....', '...5....', '3455543.', '...5....', '...4....', '...3....', '........'],
        ['........', '.3...3..', '..4.4...', '...5....', '..4.4...', '.3...3..', '........', '........'],
        ['........', '........', '...4....', '..454...', '...4....', '........', '........', '........'],
    ], VIDE, 220)


def eclat():
    """Eclat d'obsidienne 8 x 8 (4 formes) : esquille noire a l'arete violette brillante."""
    _rows('eclat', [
        ['........', '......5.', '.....54.', '....542.', '...541..', '..531...', '.41.....', '........'],
        ['........', '..55....', '.5442...', '.4431...', '..321...', '...1....', '........', '........'],
        ['........', '........', '.555544.', '.433221.', '..1..1..', '........', '........', '........'],
        ['........', '...5....', '..545...', '..434...', '..323...', '..212...', '...1....', '........'],
    ], OBSI, 255)


def poussiere():
    """Poussiere de pierre de l'End 8 x 8 (4 variantes) : grains creme denses au centre, bord granuleux translucide."""
    for i in range(4):
        rnd = random.Random(90 + i)
        im = img(8, 8)
        p = im.load()
        for y in range(8):
            for x in range(8):
                d = math.hypot(x - 3.5, y - 3.5) / (3.2 + 0.4 * rnd.random())
                if d < 1.0 and rnd.random() < 1.15 - d:
                    k = 4 if d < 0.4 else (3 if d < 0.7 else 2)
                    if rnd.random() < 0.25:
                        k = max(1, k - 1)
                    p[x, y] = PIERRE[k] + (int(255 * (1.1 - d * 0.6)) if d > 0.5 else 255,)
        im.save(os.path.join(PART, f'poussiere_{i}.png'))


def particules_json():
    d = os.path.join(ASSETS, 'particles')
    for name, tex in (('end_neant', 'neant'), ('end_flamme', 'flamme'), ('end_etincelle', 'etincelle'), ('end_eclat', 'eclat'),
                      ('end_poussiere', 'poussiere')):
        with open(os.path.join(d, f'{name}.json'), 'w', encoding='utf-8', newline='\n') as f:
            f.write(json.dumps({'textures': [f'mmorpg:end/{tex}_{i}' for i in range(4)]}, indent=2) + '\n')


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
    flammeche()
    flamme()
    etincelle()
    eclat()
    poussiere()
    particules_json()
