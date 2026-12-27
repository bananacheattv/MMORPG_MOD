#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets de Ronceraine (Jardins Suspendus) : tige de ronce qui jaillit, cercle d'epines (etreinte), cosse de
graines, roncier au sol, petale de rose, cercle de petales, abeille, rayon de soleil, eclosion solaire, oeuf d'apparition.
Usage : python art/boss_donjons/textures_ronceraine.py"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from textures_commun import ent_dir, img, oeuf, planche

LIANE = [(13, 18, 9), (25, 35, 18), (40, 54, 26), (58, 76, 34), (78, 99, 43), (102, 124, 54), (131, 150, 69)]
FEUILLE = [(8, 22, 10), (16, 42, 20), (26, 66, 30), (38, 92, 40), (53, 122, 50), (76, 152, 64), (114, 186, 88)]
ROSE = [(26, 3, 8), (52, 7, 18), (86, 12, 30), (124, 20, 44), (164, 31, 60), (200, 54, 82), (230, 106, 126), (255, 172, 182)]
POLLEN = [(58, 38, 4), (106, 70, 8), (160, 108, 16), (210, 154, 30), (244, 200, 64), (255, 240, 160)]
EPINE = [(10, 5, 5), (25, 12, 10), (42, 22, 16), (62, 34, 24), (86, 50, 34)]
D = ent_dir('ronceraine')


def save_add(a, name):
    """Textures additives : couleur pre-multipliee par l'opacite (le rendu additif ignore l'alpha)."""
    a = a.astype(np.float32).copy()
    a[..., :3] *= a[..., 3:4] / 255.0
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').save(os.path.join(D, name))


def save(a, name):
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').save(os.path.join(D, name))


def _polar(n):
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    dx, dy = (x - (n - 1) / 2) / (n / 2), (y - (n - 1) / 2) / (n / 2)
    return np.hypot(dx, dy), np.arctan2(dy, dx)


def ronce():
    """Tige de ronce qui jaillit (32 x 64) : tige verte torsadee qui s'effile vers le haut, epines rouge sombre alternees,
    une feuille, pointe tres fine (haut de l'image)."""
    im = img(32, 64)
    p = im.load()
    rnd = random.Random(3)
    cx = [15.5 + 2.2 * math.sin(y * 0.11) for y in range(64)]
    for y in range(64):
        half = 0.6 + 4.2 * min(1.0, y / 50.0) ** 0.9
        for x in range(32):
            dx = x - cx[y]
            if abs(dx) <= half:
                t = dx / max(1.0, half)
                k = int(np.clip(3.2 - t * 2.0 + rnd.uniform(-0.5, 0.5) + (1 if (x + y * 2) % 7 == 0 else 0), 0, 6))
                p[x, y] = LIANE[k] + (255,)
    for k, y in enumerate(range(8, 62, 5)):
        side = 1 if k % 2 else -1
        half = 0.6 + 4.2 * min(1.0, y / 50.0) ** 0.9
        x0 = cx[y] + side * half
        ln = 2 + int(3 * min(1.0, y / 40.0))
        for i in range(ln + 1):
            xx, yy = int(round(x0 + side * i)), int(round(y - i * 0.9))
            if 0 <= xx < 32 and 0 <= yy < 64:
                p[xx, yy] = (EPINE[3] if i < ln - 1 else ROSE[4]) + (255,)
    for i in range(9):                                       # une feuille
        for j in range(-2 + abs(i - 4) // 2, 3 - abs(i - 4) // 2):
            xx, yy = int(cx[40] + 4 + i), 38 - i // 2 + j
            if 0 <= xx < 32:
                p[xx, yy] = (FEUILLE[5] if j == 0 else FEUILLE[3]) + (255,)
    im.save(os.path.join(D, 'ronce.png'))


def cercle_epines():
    """Cercle d'epines (256, additif) : anneau vert-or qui pulse, epines qui pointent vers le centre, cercle interieur fin."""
    n = 256
    r, a = _polar(n)
    ring = np.clip(1 - np.abs(r - 0.9) / 0.025, 0, 1) + 0.4 * np.clip(1 - np.abs(r - 0.9) / 0.07, 0, 1)
    spikes = np.zeros_like(r)
    for k in range(24):
        ang = k * 2 * math.pi / 24
        d = np.abs(np.angle(np.exp(1j * (a - ang))))
        ln = 0.2 if k % 2 else 0.13
        w = np.clip((r - (0.9 - ln)) / ln, 0, 1)
        spikes = np.maximum(spikes, np.clip(1 - d * r / (0.07 * (1 - w) + 0.004), 0, 1) * (r < 0.9) * (r > 0.9 - ln))
    inner = np.clip(1 - np.abs(r - 0.42) / 0.012, 0, 1) * 0.6
    v = np.clip(ring + spikes * 0.9 + inner, 0, 1)
    out = np.zeros((n, n, 4), np.float32)
    out[..., 0] = 150 + 100 * spikes
    out[..., 1] = 230
    out[..., 2] = 90
    out[..., 3] = v * 255
    save_add(out, 'cercle_epines.png')


def cosse():
    """Cosse de graines (32 x 32) : bogue verte herissee, fente doree lumineuse, eclairee en haut a gauche."""
    im = img(32, 32)
    p = im.load()
    rnd = random.Random(9)
    for y in range(32):
        for x in range(32):
            dx, dy = (x - 15.5) / 11.0, (y - 16) / 12.0
            d = math.hypot(dx, dy)
            if d <= 1.0:
                light = -dx * 0.5 - dy * 0.6
                k = int(np.clip(3 + light * 3 + rnd.uniform(-0.6, 0.6), 0, 6))
                p[x, y] = FEUILLE[k] + (255,)
    for k in range(16):                                      # piquants
        ang = k * 2 * math.pi / 16 + 0.2
        for i in range(4):
            rr = 11.5 + i
            xx, yy = int(round(15.5 + math.cos(ang) * rr)), int(round(16 + math.sin(ang) * rr * 1.08))
            if 0 <= xx < 32 and 0 <= yy < 32:
                p[xx, yy] = (FEUILLE[2] if i < 2 else EPINE[3]) + (255,)
    for y in range(9, 24):                                   # fente doree
        xx = int(round(15.5 + 1.5 * math.sin(y * 0.4)))
        p[xx, y] = POLLEN[5] + (255,)
        p[xx + 1, y] = POLLEN[4] + (255,)
    im.save(os.path.join(D, 'cosse.png'))


def roncier():
    """Roncier au sol (256, translucide) : enchevetrement de tiges de ronce et d'epines, feuilles, bord effiloche."""
    n, S = 256, 2
    big = Image.new('RGBA', (n * S, n * S), (0, 0, 0, 0))
    dr = ImageDraw.Draw(big)
    rng = random.Random(14)
    c = n * S / 2
    for k in range(46):
        ang = rng.uniform(0, 2 * math.pi)
        r0 = rng.uniform(0, c * 0.5)
        x, y = c + math.cos(ang) * r0, c + math.sin(ang) * r0
        a = rng.uniform(0, 2 * math.pi)
        pts = [(x, y)]
        for _ in range(rng.randint(18, 34)):
            a += rng.uniform(-0.35, 0.35)
            x += math.cos(a) * 9
            y += math.sin(a) * 9
            if math.hypot(x - c, y - c) > c * 0.94:
                break
            pts.append((x, y))
        col = LIANE[rng.randint(2, 5)]
        w = rng.randint(9, 15)
        dr.line(pts, fill=col + (255,), width=w)
        dr.line(pts, fill=LIANE[6] + (255,), width=max(1, w // 4))
        for i in range(1, len(pts), 2):                      # epines
            (x0, y0), (x1, y1) = pts[i - 1], pts[i]
            nx, ny = -(y1 - y0), x1 - x0
            ln = math.hypot(nx, ny) or 1
            s = 1 if i % 4 == 1 else -1
            tip = (x1 + s * nx / ln * 9, y1 + s * ny / ln * 9)
            dr.polygon([(x1 - (x1 - x0) * 0.25, y1 - (y1 - y0) * 0.25), (x1 + (x1 - x0) * 0.2, y1 + (y1 - y0) * 0.2), tip],
                       fill=EPINE[2] + (255,))
            dr.point(tip, fill=ROSE[4] + (255,))
        if rng.random() < 0.6:                               # feuille
            fx, fy = pts[len(pts) // 2]
            dr.ellipse((fx - 9, fy - 5, fx + 9, fy + 5), fill=FEUILLE[rng.randint(3, 5)] + (255,))
    im = np.asarray(big.resize((n, n), Image.LANCZOS)).astype(np.float32)
    rr, _ = _polar(n)
    im[..., 3] *= np.clip((1 - rr) / 0.12, 0, 1)
    save(im, 'roncier.png')


def petale():
    """Petale de rose (32 x 32, translucide) : goutte cramoisie, coeur sombre, bord clair, legerement ourle."""
    im = img(32, 32)
    p = im.load()
    for y in range(32):
        for x in range(32):
            u, v = (x - 15.5) / 13.0, (y - 3) / 27.0
            if 0 <= v <= 1:
                half = math.sqrt(max(0.0, 1 - ((v - 0.38) / 0.4) ** 2)) if v < 0.38 else (1 - (v - 0.38) / 0.62) ** 0.8
                half *= 1 - 0.15 * abs(math.sin(u * 3))
                if abs(u) <= half:
                    e = abs(u) / max(1e-3, half)
                    k = 6 if v < 0.12 else 5 if v < 0.4 else 4 if v < 0.75 else 3
                    if e > 0.8:
                        k += 1 if v < 0.5 else -1
                    p[x, y] = ROSE[int(np.clip(k, 0, 7))] + (255,)
    im.save(os.path.join(D, 'petale.png'))


def cercle_petales():
    """Cercle de petales (256, additif) : anneau cramoisi et rose, corolle de petales en filigrane, mire au centre."""
    n = 256
    r, a = _polar(n)
    ring = np.clip(1 - np.abs(r - 0.92) / 0.025, 0, 1) + 0.35 * np.clip(1 - np.abs(r - 0.92) / 0.08, 0, 1)
    pet = 0.5 + 0.5 * np.cos(a * 8)
    corolla = np.clip(1 - np.abs(r - 0.35 - 0.4 * pet) / 0.02, 0, 1) * (r < 0.9) * 0.8
    dot = np.clip(1 - r / 0.08, 0, 1)
    v = np.clip(ring + corolla + dot, 0, 1)
    out = np.zeros((n, n, 4), np.float32)
    out[..., 0], out[..., 1], out[..., 2] = 255, 110 + 80 * corolla, 140
    out[..., 3] = v * 255
    save_add(out, 'cercle_petales.png')


def abeille():
    """Abeille (16 x 16) : corps rond raye or et noir, ailes pales, dard."""
    rows = ['................',
            '.....ww..ww.....',
            '....wWWwwWWw....',
            '....wWWwwWWw....',
            '.....wwKKww.....',
            '.....KgggK......',
            '....KgKKKgK.....',
            '....KGGGGGK.....',
            '....KKKKKKK.....',
            '....KgggggK.....',
            '.....KKKKK......',
            '......KgK.......',
            '.......K........',
            '................',
            '................',
            '................']
    col = {'K': (20, 14, 6), 'g': POLLEN[3], 'G': POLLEN[5], 'w': (220, 230, 240), 'W': (250, 252, 255)}
    im = img(16, 16)
    p = im.load()
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in col:
                p[x, y] = col[ch] + ((150,) if ch in 'wW' else (255,))
    im.save(os.path.join(D, 'abeille.png'))


def rayon():
    """Rayon de soleil (64 x 256, additif) : colonne doree au coeur blanc, bords doux, poussiere de lumiere qui scintille."""
    w, h = 64, 256
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u = np.abs(x - (w - 1) / 2) / (w / 2)
    core = np.clip(1 - u / 0.25, 0, 1) ** 1.5
    soft = np.clip(1 - u, 0, 1) ** 2
    rng = np.random.default_rng(4)
    motes = (rng.random((h, w)) < 0.012).astype(np.float32) * soft
    motes = np.asarray(Image.fromarray((motes * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)), np.float32) / 255 * 3
    v = np.clip(soft * 0.55 + core * 0.6 + motes, 0, 1)
    out = np.zeros((h, w, 4), np.float32)
    out[..., 0] = 255
    out[..., 1] = 220 + 35 * core
    out[..., 2] = 120 + 120 * core
    out[..., 3] = v * 255
    save_add(out, 'rayon.png')


def eclosion():
    """Eclosion solaire (256, additif) : anneau de lumiere doree, rayons qui partent du centre."""
    n = 256
    r, a = _polar(n)
    ring = np.clip(1 - np.abs(r - 0.88) / 0.04, 0, 1) + 0.5 * np.clip(1 - np.abs(r - 0.88) / 0.12, 0, 1)
    rays = np.clip(np.cos(a * 18) * 0.5 + 0.5, 0, 1) ** 6 * np.clip(1 - r / 0.88, 0, 1) * (r < 0.88) * 0.6
    v = np.clip(ring + rays, 0, 1)
    out = np.zeros((n, n, 4), np.float32)
    out[..., 0], out[..., 1], out[..., 2] = 255, 226, 130
    out[..., 3] = v * 255
    save_add(out, 'eclosion.png')


def oeuf_ronceraine():
    shell = [(36, 52, 22), (56, 82, 34), (80, 112, 46), (112, 150, 64)]
    mark = []
    for x, y in ((6, 3), (7, 3), (8, 3), (9, 3), (5, 4), (6, 4), (9, 4), (10, 4), (6, 5), (7, 5), (8, 5), (9, 5)):
        mark.append((x, y, (200, 54, 82)))
    mark += [(7, 4, (244, 200, 64)), (8, 4, (244, 200, 64))]
    mark += [(7, 8, (62, 34, 24)), (8, 9, (62, 34, 24)), (7, 10, (62, 34, 24)), (8, 11, (62, 34, 24))]
    oeuf('ronceraine', shell, [(200, 54, 82), (244, 200, 64), (114, 186, 88)], mark)


if __name__ == '__main__':
    ronce()
    cercle_epines()
    cosse()
    roncier()
    petale()
    cercle_petales()
    abeille()
    rayon()
    eclosion()
    oeuf_ronceraine()
    planche('ronceraine', [os.path.join(D, n) for n in ('ronce.png', 'cercle_epines.png', 'cosse.png', 'roncier.png', 'petale.png',
                                                       'cercle_petales.png', 'abeille.png', 'rayon.png', 'eclosion.png')])
