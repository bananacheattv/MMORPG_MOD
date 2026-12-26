#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets du Necrith : orbe de neant (oeil d'etoile), cercle de runes de la faille, pointe de neant,
anneau de la nova, oeuf d'apparition. Usage : python art/famille_end/textures_necrith.py"""
import math
import os
import random

from textures_commun import VIDE, OBSI, CHORUS, PIERRE, PART, ITEM, img, ent_dir, oeuf, planche


def orbe():
    """Orbe 32 x 32 : coeur blanc, anneau violet, quatre pointes d'etoile, bord sombre."""
    im = img(32, 32)
    p = im.load()
    for y in range(32):
        for x in range(32):
            dx, dy = x - 15.5, y - 15.5
            r = math.hypot(dx, dy) / 15.5
            a = math.atan2(dy, dx)
            star = abs(math.cos(2 * a)) ** 8 * (1 - r) * 1.4
            if r > 1.0:
                continue
            if r < 0.22:
                col, al = VIDE[5], 255
            elif r < 0.42:
                col, al = VIDE[4], 255
            elif r < 0.62:
                col, al = VIDE[3], 235
            elif star > 0.25:
                col, al = CHORUS[4], 230
            elif r < 0.85:
                col, al = VIDE[1], 190
            else:
                col, al = OBSI[2], int(180 * (1 - r) / 0.15)
            p[x, y] = col + (al,)
    im.save(os.path.join(ent_dir('necrith'), 'orbe.png'))


def runes():
    """Cercle de runes 64 x 64 : deux anneaux, glyphes anguleux entre eux, etoile a six branches au centre."""
    im = img(64, 64)
    p = im.load()
    rnd = random.Random(23)
    glyph = [[rnd.random() < 0.45 for _ in range(12)] for _ in range(16)]
    for y in range(64):
        for x in range(64):
            dx, dy = x - 31.5, y - 31.5
            r = math.hypot(dx, dy) / 31.5
            a = (math.atan2(dy, dx) + math.pi) / (2 * math.pi)
            col = None
            if 0.92 < r <= 1.0 or 0.66 < r <= 0.71:
                col, al = VIDE[4], 255
            elif 0.73 < r < 0.9:
                gi, gj = int(a * 16) % 16, int((r - 0.73) / 0.17 * 4)
                sub = int((a * 16 % 1) * 3)
                if glyph[gi][min(3, gj) * 3 + sub] and (a * 16 % 1) > 0.12:
                    col, al = VIDE[3], 235
            elif r <= 0.62:
                ang = math.atan2(dy, dx)
                for k in range(6):                       # etoile : six segments du centre vers l'anneau
                    t = ang - k * math.pi / 3
                    d = abs(math.sin(t)) * r * 31.5
                    if d < 1.0 and math.cos(t) > 0:
                        col, al = VIDE[3], 220
                if 0.5 < r <= 0.55:
                    col, al = CHORUS[3], 220
                if r < 0.1:
                    col, al = VIDE[5], 255
            if col:
                p[x, y] = col + (al,)
    im.save(os.path.join(ent_dir('necrith'), 'runes.png'))


def pointe():
    """Pointe de neant 16 x 32 : triangle d'obsidienne, arete lumineuse violette, pointe blanche."""
    im = img(16, 32)
    p = im.load()
    for y in range(32):
        half = (y / 31) * 7.5                            # y = 0 en haut (la pointe)
        for x in range(16):
            dx = abs(x - 7.5)
            if dx > half:
                continue
            k = dx / max(half, 0.5)
            if y < 5:
                col = VIDE[5]
            elif k < 0.2:
                col = VIDE[4]
            elif k < 0.5:
                col = VIDE[2]
            elif k < 0.85:
                col = OBSI[3]
            else:
                col = OBSI[1]
            p[x, y] = col + (255,)
    im.save(os.path.join(ent_dir('necrith'), 'pointe.png'))


def nova():
    """Anneau de la nova 64 x 64 : bord net lumineux, voile qui s'estompe vers l'interieur, eclats d'etoile."""
    im = img(64, 64)
    p = im.load()
    rnd = random.Random(31)
    for y in range(64):
        for x in range(64):
            dx, dy = x - 31.5, y - 31.5
            r = math.hypot(dx, dy) / 31.5
            a = math.atan2(dy, dx)
            edge = 0.96 + 0.03 * math.sin(a * 13)
            if r > edge or r < 0.45:
                continue
            k = (r - 0.45) / (edge - 0.45)
            if k > 0.9:
                col, al = VIDE[5], 255
            elif k > 0.75:
                col, al = VIDE[4], 230
            else:
                col, al = VIDE[2], int(200 * k ** 1.5)
            if rnd.random() < 0.02:
                col, al = CHORUS[4], 255
            p[x, y] = col + (al,)
    im.save(os.path.join(ent_dir('necrith'), 'nova.png'))


if __name__ == '__main__':
    os.makedirs(PART, exist_ok=True)
    os.makedirs(ITEM, exist_ok=True)
    orbe()
    runes()
    pointe()
    nova()
    oeuf('necrith', PIERRE[0:4], [VIDE[3], CHORUS[3]],
         [(6, 4, VIDE[5]), (9, 4, VIDE[5]), (7, 7, OBSI[1]), (8, 7, OBSI[1]), (5, 2, CHORUS[4]), (10, 2, CHORUS[4]),
          (7, 1, CHORUS[4]), (8, 1, CHORUS[4]), (6, 10, VIDE[2]), (7, 11, VIDE[3]), (8, 11, VIDE[3]), (9, 10, VIDE[2])])
    d = ent_dir('necrith')
    planche('necrith', [os.path.join(d, n + '.png') for n in ('orbe', 'runes', 'pointe', 'nova')] +
            [os.path.join(ITEM, 'necrith_spawn_egg.png')])
