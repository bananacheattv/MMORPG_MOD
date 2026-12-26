#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures communes des boss de donjon : particules teintees (eclat, lueur, poussiere, etincelle) en niveaux de gris (la
teinte vient de la particule), leurs fichiers particles/*.json, et outils partages (oeuf d'apparition, planche d'apercu).
Usage : python art/boss_donjons/textures_commun.py"""
import json
import math
import os
import random

from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(ICI, '..', '..', 'src', 'main', 'resources', 'assets', 'mmorpg')
PART = os.path.join(ASSETS, 'textures', 'particle', 'donjon')
ITEM = os.path.join(ASSETS, 'textures', 'item')
GRIS = [(70, 70, 70), (110, 110, 110), (150, 150, 150), (190, 190, 190), (225, 225, 225), (255, 255, 255)]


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


def eclat():
    """Eclat 8 x 8 (4 formes) : esquille anguleuse, arete claire, face sombre (teinte = matiere : cristal, os, pierre)."""
    _rows('eclat', [
        ['........', '......5.', '.....54.', '....542.', '...541..', '..531...', '.41.....', '........'],
        ['........', '..55....', '.5442...', '.4431...', '..321...', '...1....', '........', '........'],
        ['........', '........', '.555544.', '.433221.', '..1..1..', '........', '........', '........'],
        ['........', '...5....', '..545...', '..434...', '..323...', '..212...', '...1....', '........'],
    ], GRIS, 255)


def lueur():
    """Lueur 8 x 8 en 4 etapes : point brillant a coeur blanc et halo doux qui se resserre en s'eteignant."""
    for i in range(4):
        im = img(8, 8)
        p = im.load()
        rad = 3.6 - 0.55 * i
        for y in range(8):
            for x in range(8):
                d = math.hypot(x - 3.5, y - 3.5) / rad
                if d < 1.0:
                    k = 5 if d < 0.3 else (4 if d < 0.55 else (3 if d < 0.8 else 2))
                    a = 255 if d < 0.55 else int(255 * (1.0 - d) / 0.45)
                    p[x, y] = GRIS[k] + (a,)
        im.save(os.path.join(PART, f'lueur_{i}.png'))


def poussiere():
    """Poussiere 8 x 8 (4 variantes) : grains denses au centre, bord granuleux translucide."""
    for i in range(4):
        rnd = random.Random(190 + i)
        im = img(8, 8)
        p = im.load()
        for y in range(8):
            for x in range(8):
                d = math.hypot(x - 3.5, y - 3.5) / (3.2 + 0.4 * rnd.random())
                if d < 1.0 and rnd.random() < 1.15 - d:
                    k = 4 if d < 0.4 else (3 if d < 0.7 else 2)
                    if rnd.random() < 0.25:
                        k = max(1, k - 1)
                    p[x, y] = GRIS[k] + (int(255 * (1.1 - d * 0.6)) if d > 0.5 else 255,)
        im.save(os.path.join(PART, f'poussiere_{i}.png'))


def etincelle():
    """Etincelle 8 x 8 : croix a quatre branches qui scintille (petite, grande, en X, point)."""
    _rows('etincelle', [
        ['........', '...4....', '...5....', '.45554..', '...5....', '...4....', '........', '........'],
        ['...3....', '...4....', '...5....', '3455543.', '...5....', '...4....', '...3....', '........'],
        ['........', '.3...3..', '..4.4...', '...5....', '..4.4...', '.3...3..', '........', '........'],
        ['........', '........', '...4....', '..454...', '...4....', '........', '........', '........'],
    ], GRIS, 220)


def particules_json():
    d = os.path.join(ASSETS, 'particles')
    for name, tex in (('donjon_eclat', 'eclat'), ('donjon_lueur', 'lueur'), ('donjon_poussiere', 'poussiere'), ('donjon_etincelle', 'etincelle')):
        with open(os.path.join(d, f'{name}.json'), 'w', encoding='utf-8', newline='\n') as f:
            f.write(json.dumps({'textures': [f'mmorpg:donjon/{tex}_{i}' for i in range(4)]}, indent=2) + '\n')


def oeuf(name, shell, spots, mark):
    """Oeuf d'apparition 16 x 16 : coque (palette shell, 4 tons), taches (spots), motif central (liste de (x, y, couleur))."""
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
                if d > 0.92:
                    col = shell[0]
                if rnd.random() < 0.09:
                    col = rnd.choice(spots)
                p[x, y] = col + (255,)
    for x, y, c in mark:
        p[x, y] = c + (255,)
    im.save(os.path.join(ITEM, f'{name}_spawn_egg.png'))


def planche(key, tiles, bg=(24, 22, 30, 255)):
    sc = 4
    ims = [Image.open(t) for t in tiles]
    out = Image.new('RGBA', (sum(min(256, i.width * sc) + 12 for i in ims) + 12, max(min(256, i.height * sc) for i in ims) + 24), bg)
    x = 12
    for im in ims:
        k = max(1, min(sc, 256 // max(im.width, im.height)))
        big = im.resize((im.width * k, im.height * k), Image.NEAREST)
        out.alpha_composite(big, (x, 12))
        x += big.width + 12
    d = os.path.join(ICI, key, 'apercu')
    os.makedirs(d, exist_ok=True)
    out.save(os.path.join(d, 'vfx_planche.png'))


if __name__ == '__main__':
    os.makedirs(PART, exist_ok=True)
    eclat()
    lueur()
    poussiere()
    etincelle()
    particules_json()
