#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets des mobs de la Mine d'Amethyste (textures/entity/mine_vfx/) et leurs oeufs d'apparition.
Additives (cercles, lueurs) : couleur pre-multipliee par l'opacite ; translucides (cristaux, rochers) : couleur pleine.
Usage : python art/mobs_donjons/mine_amethyste/textures_vfx.py"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, '..', '..', 'boss_donjons'))
from textures_commun import img, oeuf  # noqa: E402

ASSETS = os.path.join(ICI, '..', '..', '..', 'src', 'main', 'resources', 'assets', 'mmorpg')
D = os.path.join(ASSETS, 'textures', 'entity', 'mine_vfx')
AME = [(37, 11, 69), (67, 26, 114), (106, 42, 168), (145, 80, 214), (186, 132, 242), (232, 203, 255)]
ROCHE = [(28, 23, 25), (43, 36, 38), (60, 51, 53), (80, 69, 71), (104, 91, 91), (133, 119, 117), (163, 148, 144)]
QUARTZ = [(79, 66, 102), (125, 110, 156), (169, 155, 200), (210, 200, 234), (243, 238, 255)]
BOIS = [(30, 19, 11), (47, 30, 17), (67, 44, 24), (90, 61, 34), (115, 81, 46)]
FER = [(18, 18, 20), (31, 32, 35), (47, 49, 53), (69, 72, 77), (95, 99, 105), (130, 135, 140)]


def save_add(a, name):
    a = a.copy()
    a[..., :3] *= a[..., 3:4] / 255.0
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').save(os.path.join(D, name))


def polar(n=64):
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    dx, dy = (x - (n - 1) / 2) / (n / 2), (y - (n - 1) / 2) / (n / 2)
    return np.hypot(dx, dy), np.arctan2(dy, dx)


def cristaux():
    """Grappe de cristaux (32 x 32) qui jaillit du sol : un grand prisme au centre, deux petits penches de part et d'autre,
    faces claire / sombre, aretes blanches, base dans un amas de roche."""
    im = img(32, 32)
    p = im.load()

    def prisme(cx, base, h, w, lean):
        for y in range(base - h, base + 1):
            t = (base - y) / max(1, h)                                  # 0 = base, 1 = pointe
            half = w * (1.0 if t < 0.72 else max(0.0, (1 - t) / 0.28))
            x0 = cx + lean * (base - y)
            for x in range(32):
                dx = x - x0
                if abs(dx) <= half + 0.25 and 0 <= y < 32:
                    side = dx / max(0.5, half)
                    k = 5 if abs(dx) < 0.6 and t > 0.2 else (4 if side < -0.25 else (3 if side < 0.35 else 2))
                    if t > 0.85:
                        k = 5
                    if t < 0.12:
                        k = max(1, k - 2)
                    p[x, y] = AME[k] + (255,)

    prisme(9, 30, 13, 2.6, -0.35)
    prisme(23, 30, 15, 2.8, 0.3)
    prisme(16, 31, 27, 4.2, 0.02)
    rnd = random.Random(4)
    for y in range(27, 32):
        for x in range(4, 29):
            if rnd.random() < 0.55 - abs(x - 16) * 0.025:
                p[x, y] = ROCHE[rnd.randrange(1, 5)] + (255,)
    im.save(os.path.join(D, 'cristaux.png'))


def rocher():
    """Rocher qui tombe (32 x 32) : bloc anguleux de roche en strates, une veine d'amethyste, ombre portee en bas a droite."""
    rnd = random.Random(9)
    im = img(32, 32)
    p = im.load()
    pts = [(16 + 13 * math.cos(a) * (0.8 + 0.25 * rnd.random()), 16 + 12 * math.sin(a) * (0.8 + 0.25 * rnd.random()))
           for a in [k * 2 * math.pi / 9 for k in range(9)]]

    def inside(x, y):
        c = False
        for i in range(len(pts)):
            (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % len(pts)]
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                c = not c
        return c
    for y in range(32):
        for x in range(32):
            if inside(x + 0.5, y + 0.5):
                light = 1.0 - ((x - 10) + (y - 9)) / 40.0
                k = int(np.clip(1 + light * 4.2 + rnd.uniform(-0.6, 0.6), 0, 6))
                if (y + x // 5) % 7 == 0:
                    k = max(0, k - 2)
                col = ROCHE[k]
                if abs((x - 16) * 0.6 - (y - 16) + 3) < 1.1 and 8 < x < 25:
                    col = AME[4 if (x + y) % 3 else 5]
                p[x, y] = col + (255,)
    im.save(os.path.join(D, 'rocher.png'))


def cercle():
    """Cercle d'annonce d'eboulement (64 x 64, blanc, additif) : double anneau a crans irreguliers (des pierres), hachures
    d'ombre vers le centre."""
    r, a = polar()
    rnd = np.random.default_rng(12)
    ring = np.clip(1 - np.abs(r - 0.9) / 0.05, 0, 1) * (0.7 + 0.3 * (np.sin(a * 17) > -0.2))
    inner = 0.55 * np.clip(1 - np.abs(r - 0.74) / 0.025, 0, 1) * (np.sin(a * 9) > 0)
    hatch = 0.22 * ((np.floor((np.cos(a) * r + np.sin(a) * r) * 14) % 2) == 0) * (r < 0.7)
    stones = np.zeros_like(r)
    for k in range(14):
        ang = k * 2 * np.pi / 14 + rnd.uniform(-0.1, 0.1)
        cx, cy = 0.9 * np.cos(ang), 0.9 * np.sin(ang)
        y, x = np.mgrid[0:64, 0:64].astype(np.float32)
        d = np.hypot((x - 31.5) / 32 - cx, (y - 31.5) / 32 - cy)
        stones = np.maximum(stones, np.clip(1 - d / 0.06, 0, 1))
    v = np.maximum.reduce([ring, inner, hatch, stones])
    out = np.zeros((64, 64, 4), np.float32)
    out[..., :3] = 255
    out[..., 3] = v * 255
    save_add(out, 'cercle.png')


def fissure():
    """Roche fendue sous le fer (64 x 64) : faille principale en eclair, failles secondaires, lueur violette au fond.
    Sert deux fois : en decal sombre et en additif (lueur)."""
    rnd = random.Random(31)
    im = Image.new('L', (64, 64), 0)
    p = im.load()

    def branche(x, y, ang, long, force, w):
        for _ in range(int(long)):
            for ox in range(-w, w + 1):
                for oy in range(-w, w + 1):
                    xx, yy = int(x) + ox, int(y) + oy
                    if 0 <= xx < 64 and 0 <= yy < 64:
                        p[xx, yy] = max(p[xx, yy], int(255 * force * (1.0 if ox == 0 and oy == 0 else 0.6)))
            ang += rnd.uniform(-0.5, 0.5)
            x += math.cos(ang)
            y += math.sin(ang)
            force *= 0.97
            if rnd.random() < 0.08 and force > 0.35:
                branche(x, y, ang + rnd.choice((-1.0, 1.0)), long * 0.45, force * 0.8, 0)

    branche(32, 32, -math.pi / 2 + 0.2, 30, 1.0, 1)
    branche(32, 32, math.pi / 2 + 0.1, 28, 1.0, 1)
    for k in range(4):
        branche(32, 32, k * math.pi / 2 + 0.7, 14, 0.8, 0)
    a = np.asarray(im, np.float32)
    out = np.zeros((64, 64, 4), np.float32)
    out[..., 0], out[..., 1], out[..., 2] = 230, 200, 255
    out[..., 3] = a
    save_add(out, 'fissure.png')


def eclat():
    """Eclat de cristal en vol (32 x 8, translucide) : prisme allonge pointe a droite (u = 1), arete claire en haut, face
    sombre en bas, coeur lumineux pres de la pointe."""
    im = img(32, 8)
    p = im.load()
    for x in range(32):
        t = x / 31.0
        half = 3.4 * (min(1.0, t / 0.25) if t < 0.25 else (1.0 if t < 0.7 else max(0.0, (1 - t) / 0.3)))
        for y in range(8):
            dy = y - 3.5
            if abs(dy) <= half:
                k = 5 if (abs(dy) < 0.6 and t > 0.55) else (4 if dy < -0.4 else (3 if dy < 0.8 else 2))
                if t < 0.12:
                    k = max(1, k - 2)
                p[x, y] = AME[k] + (255,)
    im.save(os.path.join(D, 'eclat.png'))


def sillon():
    """Sillon de la roulade (64 x 64, sert en decal sombre et en additif) : rayures paralleles dans le sens de la marche
    (verticales dans l'image), plus marquees au centre, effilees aux deux bouts."""
    rnd = random.Random(17)
    a = np.zeros((64, 64), np.float32)
    for k in range(9):
        x0 = 32 + rnd.uniform(-20, 20)
        force = 1.0 - abs(x0 - 32) / 26.0
        y0, y1 = rnd.uniform(0, 14), rnd.uniform(50, 64)
        for y in range(int(y0), int(y1)):
            t = (y - y0) / max(1.0, y1 - y0)
            w = force * math.sin(math.pi * t)
            x = x0 + math.sin(y * 0.15 + k) * 1.2
            for dx in (-1, 0, 1):
                xx = int(x) + dx
                if 0 <= xx < 64:
                    a[y, xx] = max(a[y, xx], 255 * w * (1.0 if dx == 0 else 0.45))
    out = np.zeros((64, 64, 4), np.float32)
    out[..., 0], out[..., 1], out[..., 2] = 235, 215, 255
    out[..., 3] = a
    save_add(out, 'sillon.png')


def toile():
    """Toile de cristal (64 x 64, translucide) : huit rayons irreguliers et une spirale de fils pales, des perles de cristal
    aux croisements ; fils un peu plus epais pres du centre."""
    rnd = random.Random(23)
    a = np.zeros((64, 64), np.float32)
    col = np.zeros((64, 64, 3), np.float32)

    def dot(x, y, v, c):
        xi, yi = int(round(x)), int(round(y))
        if 0 <= xi < 64 and 0 <= yi < 64 and v > a[yi, xi]:
            a[yi, xi] = v
            col[yi, xi] = c
    angs = [k * 2 * math.pi / 8 + rnd.uniform(-0.2, 0.2) for k in range(8)]
    for ang in angs:
        for i in range(60):
            r = i * 0.5
            x, y = 31.5 + math.cos(ang) * r, 31.5 + math.sin(ang) * r
            dot(x, y, 245 - r * 2.0, QUARTZ[4])
            dot(x + 0.6, y + 0.6, 150 - r * 2.0, QUARTZ[3])
    for i in range(1400):
        th = i * 0.02
        r = 3 + th * 1.05
        if r > 29:
            break
        dot(31.5 + math.cos(th) * r, 31.5 + math.sin(th) * r, 225 - r * 2, QUARTZ[4])
    for ang in angs:
        for r in (8, 14, 20, 26):
            if rnd.random() < 0.6:
                x, y = 31.5 + math.cos(ang) * r, 31.5 + math.sin(ang) * r
                for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
                    dot(x + dx, y + dy, 255, AME[5] if dx + dy == 0 else AME[4])
    out = np.zeros((64, 64, 4), np.uint8)
    out[..., :3] = col.astype(np.uint8)
    out[..., 3] = np.clip(a, 0, 255).astype(np.uint8)
    Image.fromarray(out, 'RGBA').save(os.path.join(D, 'toile.png'))


def flamme():
    """Bouffee de flamme (64 x 64, additive) : goutte douce qui s'effile vers le haut, coeur blanc decale vers le bas,
    volutes de bruit lisse sur le bord pour que les bouffees ne se ressemblent pas une fois tournees."""
    n = 64
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    u, v = (x - 31.5) / 32.0, (y - 31.5) / 32.0
    rnd = np.random.default_rng(31)
    lo = Image.fromarray((rnd.random((6, 6)) * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC)
    nz = np.asarray(lo, np.float32) / 255.0 - 0.5
    w = np.clip(0.58 + 0.30 * v, 0.18, 1.0)                                  # large en bas, effile en haut
    d = np.hypot(u / w, (v - 0.12) / 0.82) + nz * 0.35 * (0.3 + np.clip(-v, 0, 1))
    body = np.clip(1.0 - d, 0.0, 1.0) ** 1.6
    core = np.clip(1.0 - np.hypot(u / 0.3, (v - 0.25) / 0.4), 0.0, 1.0) ** 1.3
    out = np.zeros((n, n, 4), np.float32)
    out[..., 0] = 205 + 50 * core
    out[..., 1] = 150 + 105 * core
    out[..., 2] = 255
    out[..., 3] = np.clip(body + core * 0.3, 0, 1) * 255
    save_add(out, 'flamme.png')


def rayons():
    """Eclair du Lanterneux (128 x 128, additif) : etoile de 14 rayons de longueurs inegales, fins et durs pres du
    centre, qui s'estompent au bout ; disque blanc au centre."""
    n = 128
    r, th = polar(n)
    rnd = random.Random(41)
    a = np.zeros((n, n), np.float32)
    for k in range(14):
        ang = k * 2 * math.pi / 14 + rnd.uniform(-0.12, 0.12)
        ln = rnd.uniform(0.55, 1.0)
        dth = np.angle(np.exp(1j * (th - ang)))
        width = 0.035 + 0.05 * (1 - r)
        ray = np.clip(1.0 - np.abs(dth) / width, 0, 1) * np.clip(1.0 - r / ln, 0, 1) ** 0.8
        a = np.maximum(a, ray)
    a = np.maximum(a, np.clip(1.0 - r / 0.18, 0, 1) ** 0.7)
    out = np.zeros((n, n, 4), np.float32)
    out[..., 0], out[..., 1], out[..., 2] = 245, 230, 255
    out[..., 3] = a * 255
    save_add(out, 'rayons.png')


def lame():
    """Lame en croissant de la Chauvelame (64 x 16, translucide) pour FxDraw.arc : u le long de l'arc, v du bord exterieur
    (0, tranchant clair) vers l'interieur. Le croissant s'effile aux deux bouts ; facettes plus sombres vers l'interieur."""
    w, h = 64, 16
    out = np.zeros((h, w, 4), np.uint8)
    for x in range(w):
        u = (x + 0.5) / w
        thick = math.sin(math.pi * u) ** 0.7                                  # epaisseur relative (1 au milieu)
        for y in range(h):
            v = (y + 0.5) / h
            if v > thick:
                continue
            k = v / max(thick, 1e-3)
            c = QUARTZ[4] if k < 0.18 else AME[5] if k < 0.4 else AME[4] if k < 0.65 else AME[3] if k < 0.85 else AME[2]
            if (x * 5 + y * 3) % 13 == 0 and k > 0.3:
                c = AME[3]
            out[y, x] = c + (int(255 * (1.0 if k < 0.85 else 0.7)),)
    Image.fromarray(out, 'RGBA').save(os.path.join(D, 'lame.png'))


def oeufs():
    mark = [(x, y, AME[4]) for x, y in ((7, 4), (8, 4), (7, 5), (8, 5), (6, 6), (9, 6))]
    mark += [(x, y, FER[5]) for x, y in ((4, 9), (5, 9), (6, 9), (9, 9), (10, 9), (11, 9))] + [(7, 10, BOIS[3]), (8, 10, BOIS[3]), (7, 11, BOIS[2]), (8, 12, BOIS[2])]
    oeuf('picassier', [ROCHE[1], ROCHE[3], ROCHE[4], ROCHE[5]], [AME[3], ROCHE[2], FER[3]], mark)
    mark = [(x, y, QUARTZ[4]) for x, y in ((5, 6), (6, 6), (7, 6), (8, 6), (9, 6), (10, 6))]
    mark += [(x, y, QUARTZ[3]) for x, y in ((4, 9), (5, 9), (6, 9), (7, 9), (8, 9), (9, 9), (10, 9), (11, 9))]
    mark += [(7, 3, AME[5]), (8, 3, AME[4]), (8, 4, AME[3]), (5, 12, AME[4]), (10, 12, AME[4])]
    mark2 = [(x, y, AME[4]) for x, y in ((7, 5), (8, 5), (6, 6), (9, 6), (7, 7), (8, 7))]
    mark2 += [(x, y, ROCHE[1]) for x, y in ((3, 8), (4, 9), (12, 8), (11, 9), (3, 11), (4, 10), (12, 11), (11, 10))]
    mark2 += [(7, 11, AME[5]), (8, 11, AME[5])]
    oeuf('drusier', [ROCHE[0], ROCHE[1], ROCHE[2], ROCHE[3]], [AME[3], AME[4], QUARTZ[3]], mark2)
    mark3 = [(x, y, FER[1]) for x, y in ((6, 3), (7, 3), (8, 3), (9, 3), (5, 4), (10, 4))]
    mark3 += [(x, y, AME[5]) for x, y in ((7, 7), (8, 7), (7, 8), (8, 8))] + [(x, y, AME[4]) for x, y in ((6, 8), (9, 8), (7, 9), (8, 9), (7, 6), (8, 6))]
    mark3 += [(x, y, FER[2]) for x, y in ((5, 11), (6, 11), (7, 11), (8, 11), (9, 11), (10, 11))]
    oeuf('lanterneux', [AME[1], AME[2], AME[3], QUARTZ[2]], [FER[2], AME[5], QUARTZ[4]], mark3)
    mark4 = [(x, y, AME[4]) for x, y in ((2, 7), (3, 6), (4, 6), (5, 7), (10, 7), (11, 6), (12, 6), (13, 7))]
    mark4 += [(x, y, AME[5]) for x, y in ((6, 4), (9, 4), (7, 8), (8, 8))] + [(x, y, ROCHE[0]) for x, y in ((6, 7), (7, 7), (8, 7), (9, 7), (7, 9), (8, 9))]
    oeuf('chauvelame', [ROCHE[0], ROCHE[1], AME[0], AME[1]], [AME[3], AME[4], QUARTZ[3]], mark4)
    oeuf('cristalope', [QUARTZ[1], QUARTZ[2], QUARTZ[3], QUARTZ[4]], [AME[3], AME[4], ROCHE[2]], mark)


if __name__ == '__main__':
    os.makedirs(D, exist_ok=True)
    cristaux()
    rocher()
    cercle()
    fissure()
    eclat()
    sillon()
    toile()
    flamme()
    rayons()
    lame()
    oeufs()
    print('textures mine_vfx ecrites')
