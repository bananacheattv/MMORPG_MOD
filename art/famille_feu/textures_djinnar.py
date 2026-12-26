#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets du Djinnar : orbe de feu, arc du fouet de flammes, sol fendu de magma (alerte de la colonne), paroi de
la colonne de feu, oeuf d'apparition. Usage : python art/famille_feu/textures_djinnar.py"""
import math
import os
import random

from textures_commun import MAGMA, BASALTE, LAITON, PART, ITEM, img, ent_dir, oeuf, planche


def orbe():
    """Orbe 32 x 32 (rendu additif) : coeur blanc, spirale de flammes orange qui s'effiloche en langues vers l'exterieur."""
    im = img(32, 32)
    p = im.load()
    c = 15.5
    for y in range(32):
        for x in range(32):
            dx, dy = x - c, y - c
            r = math.hypot(dx, dy) / 15.5
            a = math.atan2(dy, dx)
            swirl = 0.5 + 0.5 * math.sin(a * 3 + r * 9)
            edge = 0.72 + 0.22 * swirl
            if r < edge:
                k = r / edge
                if k < 0.3:
                    col = MAGMA[6]
                elif k < 0.55:
                    col = MAGMA[5]
                elif k < 0.8:
                    col = MAGMA[4] if swirl > 0.4 else MAGMA[3]
                else:
                    col = MAGMA[3] if swirl > 0.5 else MAGMA[2]
                p[x, y] = col + (255,)
    im.save(os.path.join(ent_dir('djinnar'), 'orbe.png'))


def fouet():
    """Arc du fouet 64 x 16 (u le long de l'arc : 0 = tete, 1 = queue ; v : 0 bord exterieur -> 1 interieur), additif."""
    im = img(64, 16)
    p = im.load()
    rnd = random.Random(5)
    for x in range(64):
        u = x / 63
        width = 1.0 - 0.85 * u                                 # epais a la tete, s'amincit vers la queue
        for y in range(16):
            v = y / 15
            d = abs(v - 0.3) / (0.32 * width + 0.02)          # le coeur est pres du bord exterieur
            if d < 1.0 and rnd.random() < 1.25 - d * 0.5 - u * 0.3:
                heat = (1 - d) * (1 - 0.7 * u)
                k = 6 if heat > 0.75 else 5 if heat > 0.55 else 4 if heat > 0.35 else 3 if heat > 0.2 else 2
                p[x, y] = MAGMA[k] + (255,)
    im.save(os.path.join(ent_dir('djinnar'), 'fouet.png'))


def sol_fendu():
    """Sol fendu 64 x 64 (additif) : etoile de fissures de magma depuis le centre, anneau de braises au bord."""
    im = img(64, 64)
    p = im.load()
    rnd = random.Random(11)
    c = 31.5

    def put(x, y, col):
        if 0 <= x < 64 and 0 <= y < 64:
            p[x, y] = col + (255,)
    for i in range(9):                                        # fissures principales qui se ramifient
        a = i * 2 * math.pi / 9 + rnd.uniform(-0.2, 0.2)
        x, y = c, c
        for s in range(30):
            a += rnd.uniform(-0.35, 0.35)
            x += math.cos(a)
            y += math.sin(a)
            heat = 1 - s / 30
            k = 6 if heat > 0.8 else 5 if heat > 0.55 else 4 if heat > 0.3 else 3
            put(int(x), int(y), MAGMA[k])
            if heat > 0.5:
                put(int(x) + 1, int(y), MAGMA[k - 1])
            if s > 8 and rnd.random() < 0.12:                 # branche
                bx, by, ba = x, y, a + rnd.choice((-0.9, 0.9))
                for t in range(rnd.randint(4, 9)):
                    bx += math.cos(ba)
                    by += math.sin(ba)
                    put(int(bx), int(by), MAGMA[3 if t < 4 else 2])
    for y in range(64):                                       # coeur incandescent
        for x in range(64):
            r = math.hypot(x - c, y - c)
            if r < 4:
                p[x, y] = MAGMA[6 if r < 2 else 5] + (255,)
            elif 28 <= r < 30.5 and rnd.random() < 0.5:
                p[x, y] = MAGMA[rnd.choice((2, 3))] + (255,)
    im.save(os.path.join(ent_dir('djinnar'), 'sol_fendu.png'))


def colonne():
    """Paroi de colonne 32 x 64 (additif, se repete en u ; v = 0 en haut) : langues de feu verticales, base blanche, haut
    dechiquete et sombre."""
    im = img(32, 64)
    p = im.load()
    for x in range(32):
        top = 10 + 12 * (0.5 + 0.5 * math.sin(x * 2 * math.pi / 32 * 3)) + 6 * (0.5 + 0.5 * math.sin(x * 2 * math.pi / 32 * 7 + 1))
        for y in range(64):
            if y < top:
                continue
            h = (y - top) / (64 - top)                        # 0 en haut de la langue, 1 a la base
            streak = 0.5 + 0.5 * math.sin(x * 2 * math.pi / 32 * 5 + y * 0.15)
            heat = h * 0.8 + streak * 0.25
            k = 6 if heat > 0.85 else 5 if heat > 0.65 else 4 if heat > 0.45 else 3 if heat > 0.28 else 2 if heat > 0.15 else 1
            p[x, y] = MAGMA[k] + (255,)
    im.save(os.path.join(ent_dir('djinnar'), 'colonne.png'))


if __name__ == '__main__':
    os.makedirs(PART, exist_ok=True)
    os.makedirs(ITEM, exist_ok=True)
    orbe()
    fouet()
    sol_fendu()
    colonne()
    oeuf('djinnar', [(61, 15, 8), (86, 23, 14), (114, 33, 20), (143, 47, 26)], [MAGMA[3], LAITON[4]],
         [(6, 5, MAGMA[6]), (9, 5, MAGMA[6]), (6, 4, BASALTE[0]), (9, 4, BASALTE[0]), (7, 7, MAGMA[4]), (8, 7, MAGMA[4]),
          (5, 2, (53, 35, 69)), (10, 2, (53, 35, 69)), (5, 3, (53, 35, 69)), (10, 3, (53, 35, 69)),
          (7, 10, LAITON[4]), (8, 10, LAITON[4]), (6, 10, LAITON[3]), (9, 10, LAITON[3]), (7, 12, MAGMA[4]), (8, 13, MAGMA[3])])
    d = ent_dir('djinnar')
    planche('djinnar', [os.path.join(d, f) for f in ('orbe.png', 'fouet.png', 'sol_fendu.png', 'colonne.png')] +
            [os.path.join(PART, f'{n}_{i}.png') for n in ('braise', 'flamme', 'fumee', 'cendre') for i in range(4)] +
            [os.path.join(ITEM, 'djinnar_spawn_egg.png')])
