#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets de la Veneflore : graine epineuse, pic de racine-cristal, sol fissure, spores (particules), oeuf.
Usage : python art/famille_acide/textures_veneflore.py"""
import math
import os
import random

from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(ICI, '..', '..', 'src', 'main', 'resources', 'assets', 'mmorpg')
ENT = os.path.join(ASSETS, 'textures', 'entity', 'veneflore')
PART = os.path.join(ASSETS, 'textures', 'particle', 'acide')
ITEM = os.path.join(ASSETS, 'textures', 'item')
ACIDE = [(61, 100, 16), (92, 143, 23), (134, 189, 34), (176, 224, 58), (214, 248, 106), (242, 255, 176)]
NAVY = (26, 30, 54)
ROCHE = [(28, 24, 32), (42, 36, 48), (58, 50, 64), (75, 66, 80), (94, 84, 98)]
ARM = [(38, 44, 61), (52, 60, 82), (70, 80, 104), (91, 102, 128), (119, 130, 154)]


def img(w, h):
    return Image.new('RGBA', (w, h), (0, 0, 0, 0))


def graine():
    """Graine epineuse 16 x 16 : coque sombre, coeur d'acide, 6 epines claires."""
    im = img(16, 16)
    p = im.load()
    c = 7.5
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - c, y - c)
            if d < 3.2:
                p[x, y] = ACIDE[5] + (255,) if d < 1.3 else ACIDE[3] + (255,)
            elif d < 4.8:
                p[x, y] = (NAVY if (x + y) % 3 else ARM[2]) + (255,)
            elif d < 5.4:
                p[x, y] = ARM[0] + (255,)
    for k in range(6):
        a = k * math.pi / 3 + 0.3
        for r in range(5, 8):
            x, y = int(round(c + math.cos(a) * r)), int(round(c + math.sin(a) * r))
            if 0 <= x < 16 and 0 <= y < 16:
                p[x, y] = (ACIDE[4] if r == 7 else ACIDE[2]) + (255,)
    im.save(os.path.join(ENT, 'graine.png'))


def racine_pic():
    """Pic de racine-cristal 16 x 32 (bas = racine sombre rayee, haut = pointe de cristal lumineuse)."""
    im = img(16, 32)
    p = im.load()
    rnd = random.Random(4)
    for y in range(32):
        k = y / 31.0                              # 0 en haut (pointe), 1 en bas
        half = 0.5 + 7.0 * (k ** 0.8)
        for x in range(16):
            dx = abs(x - 7.5)
            if dx > half:
                continue
            edge = dx > half - 1.2
            if k < 0.45:                          # cristal
                col = ACIDE[5] if k < 0.08 else (ACIDE[4] if edge or x < 7 else ACIDE[3])
            else:                                 # racine sombre a anneaux verts
                band = (y // 3) % 3 == 0
                col = ACIDE[2] if band and not edge else (ARM[1] if edge else (NAVY if rnd.random() < 0.6 else ARM[2]))
            p[x, y] = col + (255,)
    im.save(os.path.join(ENT, 'racine_pic.png'))


def sol_fissure():
    """Fissures lumineuses rayonnantes 64 x 64 (posees au sol pendant le telegraphe)."""
    im = img(64, 64)
    p = im.load()
    rnd = random.Random(9)
    c = 31.5
    for k in range(9):
        a = k * 2 * math.pi / 9 + rnd.uniform(-0.2, 0.2)
        x, y = c, c
        length = rnd.uniform(18, 30)
        steps = int(length)
        for s in range(steps):
            a += rnd.uniform(-0.35, 0.35)
            x += math.cos(a)
            y += math.sin(a)
            ix, iy = int(x), int(y)
            if not (0 <= ix < 64 and 0 <= iy < 64):
                break
            t = s / steps
            col = ACIDE[5] if t < 0.3 else (ACIDE[4] if t < 0.6 else ACIDE[3])
            p[ix, iy] = col + (int(255 * (1 - t * 0.6)),)
            if t < 0.5:
                for ox, oy in ((1, 0), (0, 1)):
                    if 0 <= ix + ox < 64 and 0 <= iy + oy < 64 and p[ix + ox, iy + oy][3] == 0:
                        p[ix + ox, iy + oy] = ACIDE[1] + (200,)
            if rnd.random() < 0.08:              # embranchement
                b = a + rnd.choice((-1, 1)) * rnd.uniform(0.5, 1.0)
                bx, by = x, y
                for _ in range(rnd.randint(3, 7)):
                    bx += math.cos(b)
                    by += math.sin(b)
                    if 0 <= int(bx) < 64 and 0 <= int(by) < 64:
                        p[int(bx), int(by)] = ACIDE[2] + (180,)
    for y in range(64):                          # coeur enfonce sombre
        for x in range(64):
            if math.hypot(x - c, y - c) < 3.5:
                p[x, y] = ROCHE[1] + (230,)
    im.save(os.path.join(ENT, 'sol_fissure.png'))


def spores():
    """4 spores 8 x 8 : boule duveteuse claire, aigrettes."""
    for i in range(4):
        im = img(8, 8)
        p = im.load()
        rnd = random.Random(20 + i)
        r0 = 1.6 + 0.4 * (i % 2)
        for y in range(8):
            for x in range(8):
                d = math.hypot(x - 3.5, y - 3.5)
                if d < r0:
                    p[x, y] = (ACIDE[5] if d < 0.9 else ACIDE[4]) + (255,)
                elif d < r0 + 1.3 and rnd.random() < 0.5:
                    p[x, y] = ACIDE[3] + (170,)
                elif d < 3.9 and rnd.random() < 0.18:
                    p[x, y] = ACIDE[2] + (110,)
        im.save(os.path.join(PART, f'spore_{i}.png'))


def oeuf():
    """Oeuf d'apparition 16 x 16 : coque de roche sombre, taches de cristal, petite fleur."""
    im = img(16, 16)
    p = im.load()
    rnd = random.Random(31)
    for y in range(16):
        for x in range(16):
            dx, dy = (x - 7.5) / 5.6, (y - 8.8) / (7.0 if y > 8 else 7.6)
            d = dx * dx + dy * dy
            if d <= 1.0:
                col = ROCHE[2] if d > 0.75 else ROCHE[3]
                if x < 6 and y < 8 and d < 0.7:
                    col = ROCHE[4]
                if rnd.random() < 0.08:
                    col = ACIDE[2]
                p[x, y] = col + (255,)
    for (x, y) in ((7, 5), (6, 6), (8, 6), (7, 7), (7, 6)):
        p[x, y] = (ACIDE[5] if (x, y) == (7, 6) else ACIDE[3]) + (255,)
    for y in range(8, 12):
        p[7, y] = ARM[3] + (255,)
    p[6, 10] = ACIDE[2] + (255,)
    p[8, 9] = ACIDE[2] + (255,)
    im.save(os.path.join(ITEM, 'veneflore_spawn_egg.png'))


def planche():
    tiles = [os.path.join(ENT, 'graine.png'), os.path.join(ENT, 'racine_pic.png'), os.path.join(ENT, 'sol_fissure.png')] + \
            [os.path.join(PART, f'spore_{i}.png') for i in range(4)] + [os.path.join(ITEM, 'veneflore_spawn_egg.png')]
    sc = 6
    out = Image.new('RGBA', (sum(Image.open(t).width * sc + 12 for t in tiles) + 12, 64 * sc + 24), (24, 22, 30, 255))
    x = 12
    for t in tiles:
        im = Image.open(t)
        big = im.resize((im.width * sc, im.height * sc), Image.NEAREST)
        out.alpha_composite(big, (x, 12))
        x += big.width + 12
    os.makedirs(os.path.join(ICI, 'veneflore', 'apercu'), exist_ok=True)
    out.save(os.path.join(ICI, 'veneflore', 'apercu', 'vfx_planche.png'))


if __name__ == '__main__':
    for d in (ENT, PART, ITEM):
        os.makedirs(d, exist_ok=True)
    graine()
    racine_pic()
    sol_fissure()
    spores()
    oeuf()
    planche()
    print('textures veneflore ok')
