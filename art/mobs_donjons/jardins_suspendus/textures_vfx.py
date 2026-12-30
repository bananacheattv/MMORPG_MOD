#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets des mobs des Jardins Suspendus (textures/entity/jardins_vfx/) et leurs oeufs d'apparition.
Additives (lueurs, coupes, tourbillons) : couleur pre-multipliee par l'opacite ; translucides (feuilles, haies, terre) : pleine.
Usage : python art/mobs_donjons/jardins_suspendus/textures_vfx.py"""
import os
import sys

import numpy as np
from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, '..', '..', 'boss_donjons'))
from textures_commun import oeuf  # noqa: E402

ASSETS = os.path.join(ICI, '..', '..', '..', 'src', 'main', 'resources', 'assets', 'mmorpg')
D = os.path.join(ASSETS, 'textures', 'entity', 'jardins_vfx')
BUIS = [(8, 20, 10), (16, 35, 16), (24, 52, 24), (34, 72, 31), (47, 94, 39), (63, 118, 49), (85, 144, 61), (115, 171, 79)]
FEUILLE = [(40, 70, 20), (70, 110, 34), (106, 150, 52), (143, 190, 80), (186, 226, 120), (226, 248, 176)]
ROSE = [(42, 7, 16), (79, 12, 28), (122, 20, 40), (165, 31, 54), (207, 52, 72), (236, 96, 112), (255, 154, 164)]
AZALEE = [(74, 26, 58), (122, 44, 94), (168, 69, 127), (207, 106, 160), (235, 152, 192), (255, 200, 224)]
TERRE = [(30, 20, 12), (52, 36, 22), (78, 56, 36), (106, 80, 54), (138, 108, 76), (170, 140, 104)]
ACIER = [(60, 66, 72), (88, 96, 106), (124, 134, 146), (168, 178, 188), (210, 218, 226), (240, 246, 250)]
TREILLE = [(44, 36, 24), (74, 61, 42), (107, 90, 62), (141, 122, 86), (173, 154, 114), (203, 185, 143)]


def save_add(a, name):
    a = a.copy()
    a[..., :3] *= a[..., 3:4] / 255.0
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').save(os.path.join(D, name))


def save(a, name):
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').save(os.path.join(D, name))


def polar(n=64):
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    dx, dy = (x - (n - 1) / 2) / (n / 2), (y - (n - 1) / 2) / (n / 2)
    return np.hypot(dx, dy), np.arctan2(dy, dx)


def noise(w, h, scale, seed, octaves=3):
    rnd = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        g = max(2, int(scale * 2 ** o))
        base = rnd.random((g, g)).astype(np.float32)
        im = Image.fromarray((base * 255).astype(np.uint8), 'L').resize((w, h), Image.BICUBIC)
        out += amp * np.asarray(im, np.float32) / 255.0
        tot += amp
        amp *= 0.5
    return out / tot


def pal_idx(pal, v):
    return np.array(pal, np.float32)[np.clip(np.nan_to_num(v), 0, len(pal) - 1).astype(int)]


def _leaf(img, cx, cy, ang, ln, wd, cols, rnd):
    """Feuille ovale pointue (nervure claire) dans img (translucide)."""
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = (xx - cx) * np.cos(ang) + (yy - cy) * np.sin(ang)
    v = -(xx - cx) * np.sin(ang) + (yy - cy) * np.cos(ang)
    t = np.clip(u / ln, -1, 1)
    m = (np.abs(u) < ln) & (np.abs(v) < wd * np.sqrt(np.clip(1 - t * t, 0, 1)) * (1 - 0.35 * (t > 0) * t))
    shade = 2.0 + (v < 0) * 1.4 + rnd.uniform(-0.4, 0.4)
    img[m, :3] = pal_idx(cols, shade[m])
    img[m & (np.abs(v) < 0.6), :3] = cols[-2]
    img[m, 3] = 255


def feuilles():
    """Feuilles taillees (4 images de 32 x 32 en bande, translucide) : une feuille de buis, deux feuilles, un brin, un
    petale de rose."""
    n, f = 32, 4
    out = np.zeros((n, n * f, 4), np.float32)
    rnd = np.random.default_rng(901)
    for k in range(f):
        img = np.zeros((n, n, 4), np.float32)
        if k == 0:
            _leaf(img, 15.5, 15.5, 0.6, 12, 6, FEUILLE, rnd)
        elif k == 1:
            _leaf(img, 12, 13, -0.4, 9, 4.5, FEUILLE, rnd)
            _leaf(img, 20, 19, 1.1, 9, 4.5, FEUILLE, rnd)
        elif k == 2:
            for j, (cx, cy, a) in enumerate(((10, 10, 0.9), (17, 14, -0.5), (12, 21, 0.3))):
                _leaf(img, cx, cy, a, 6, 3.2, BUIS[2:], rnd)
        else:
            _leaf(img, 15.5, 15.5, 1.2, 10, 8, ROSE, rnd)
        out[:, k * n:(k + 1) * n] = img
    save(out, 'feuilles.png')


def haies():
    """Haies qui jaillissent (4 images de 32 x 48 en bande, translucide) : buis taille (cube arrondi, boule, cone, boule
    double) au feuillage dense, quelques roses et fleurs d'azalee, racines et terre a la base."""
    w, h, f = 32, 48, 4
    out = np.zeros((h, w * f, 4), np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    for k in range(f):
        nz = noise(w, h, 6, 911 + k, 3)
        fine = noise(w, h, 16, 921 + k, 1)
        if k == 0:
            shape = (np.abs(xx - 15.5) < 13 - 3 * ((yy < 10) * (10 - yy) / 10)) & (yy > 6) & (yy < 42)
        elif k == 1:
            shape = np.hypot(xx - 15.5, yy - 24) < 13.5
        elif k == 2:
            shape = (np.abs(xx - 15.5) < (yy - 2) * 0.33) & (yy > 2) & (yy < 42)
        else:
            shape = (np.hypot(xx - 15.5, yy - 29) < 11) | (np.hypot(xx - 15.5, yy - 12) < 8)
        edge = shape & (fine > 0.3 + 0.25 * nz)
        shape = shape & ((nz + 0.4 * fine) > 0.32)
        val = 2.4 + nz * 3.0 + fine * 2.2 + (xx < 15) * 0.7 - yy / h * 1.0
        img = np.zeros((h, w, 4), np.float32)
        img[shape, :3] = pal_idx(BUIS, val[shape])
        img[shape, 3] = 255
        rnd = np.random.default_rng(931 + k)
        sy, sx = np.nonzero(shape & (yy < 38))
        for _ in range(4):
            i = rnd.integers(len(sy))
            y0, x0 = sy[i], sx[i]
            col = ROSE if rnd.random() < 0.5 else AZALEE
            for dy, dx in ((0, 0), (0, 1), (1, 0), (1, 1), (-1, 0), (0, -1)):
                if 0 <= y0 + dy < h and 0 <= x0 + dx < w:
                    img[y0 + dy, x0 + dx, :3] = col[4 if dy + dx else 5]
                    img[y0 + dy, x0 + dx, 3] = 255
        base = (yy >= 40) & (np.abs(xx - 15.5) < 12 - (yy - 40) * 0.6) & (fine > 0.25)
        img[base, :3] = pal_idx(TERRE, 1 + nz[base] * 3)
        img[base, 3] = 255
        out[:, k * w:(k + 1) * w] = img
    save(out, 'haies.png')


def terre():
    """Mottes de terre et de mousse (4 images de 64 x 64, translucide) : bouffee brune granuleuse, bord effiloche."""
    n, f = 64, 4
    out = np.zeros((n, n * f, 4), np.float32)
    r, a = polar(n)
    for k in range(f):
        nz = noise(n, n, 5, 941 + k, 4)
        g = noise(n, n, 24, 951 + k, 1)
        v = np.clip(1 - r / (0.5 + 0.4 * nz), 0, 1) ** 1.2 * (0.6 + 0.4 * g)
        img = np.zeros((n, n, 4), np.float32)
        img[..., :3] = pal_idx(TERRE, 1.6 + nz * 3.2)
        img[..., 3] = np.clip(v * 2.2, 0, 1) * 230
        out[:, k * n:(k + 1) * n] = img
    save(out, 'terre.png')


def coupe():
    """Coup de cisaille (128 x 64, additif) : croissant d'acier fin au bord vif, traine verte qui s'effiloche."""
    w, h = 128, 64
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = 63.5, 70.0
    r = np.hypot(x - cx, y - cy) / 62.0
    ang = np.arctan2(y - cy, x - cx)
    u = np.clip((ang + np.pi * 0.95) / (np.pi * 0.9), 0, 1)
    band = np.clip(1 - np.abs(r - 0.84) / (0.025 + 0.07 * u), 0, 1) ** 1.4
    nz = noise(w, h, 8, 961, 3)
    v = band * np.clip(u * 1.3, 0, 1) * (0.7 + 0.3 * nz) * (y < 62)
    out = np.zeros((h, w, 4), np.float32)
    out[..., :3] = pal_idx(ACIER, 2 + v * 3.9) * (0.45 + 0.55 * u[..., None]) + pal_idx(FEUILLE, 2 + v * 3) * (0.55 - 0.55 * u[..., None])
    out[..., 3] = np.clip(v * 1.3, 0, 1) * 255
    save_add(out, 'coupe.png')


def tourbillon():
    """Tourbillon de tonte (256 x 256, additif) : stries vertes en spirale, plus denses au bord, centre vide."""
    n = 256
    r, a = polar(n)
    nz = noise(n, n, 10, 971, 3)
    sp = np.sin(a * 7 + r * 9 + nz * 3)
    streak = np.clip((sp - 0.55) / 0.45, 0, 1) * np.clip((r - 0.35) / 0.4, 0, 1) * np.clip((1.0 - r) / 0.12, 0, 1)
    rim = np.clip(1 - np.abs(r - 0.88) / 0.05, 0, 1) ** 2 * 0.6
    v = np.clip(np.maximum(streak * (0.6 + 0.5 * nz), rim * nz), 0, 1) * (r < 1)
    out = np.zeros((n, n, 4), np.float32)
    out[..., :3] = pal_idx(FEUILLE, 1.5 + v * 4.3)
    out[..., 3] = np.clip(v * 1.1, 0, 1) * 255
    save_add(out, 'tourbillon.png')


def eclat():
    """Eclat (64 x 64, additif) : etoile a branches inegales, coeur blanc-ambre."""
    n = 64
    r, a = polar(n)
    rays = np.zeros_like(r)
    rnd = np.random.default_rng(981)
    for k in range(9):
        ang = rnd.uniform(0, 2 * np.pi)
        L = rnd.uniform(0.5, 1.0)
        da = np.abs(np.angle(np.exp(1j * (a - ang))))
        rays = np.maximum(rays, np.clip(1 - da / (0.09 * (1.2 - r)), 0, 1) * np.clip(1 - r / L, 0, 1))
    core = np.clip(1 - r / 0.32, 0, 1) ** 1.5
    v = np.clip(np.maximum(rays, core), 0, 1)
    out = np.zeros((n, n, 4), np.float32)
    out[..., :3] = pal_idx(FEUILLE, 2.5 + v * 3.4)
    out[..., 3] = v * 255
    save_add(out, 'eclat.png')


def oeufs():
    markt = [(x, y, (63, 118, 49)) for x in range(4, 12) for y in range(2, 9) if (x - 7.5) ** 2 + (y - 5.5) ** 2 < 13] + [(6, 5, (255, 192, 74)), (9, 5, (255, 192, 74))]
    markt += [(x, y, (167, 90, 41)) for x in range(5, 11) for y in (10, 11)] + [(5, 1, (207, 52, 72)), (8, 1, (207, 52, 72)), (10, 2, (207, 52, 72))]
    markt += [(12, y, (168, 178, 188)) for y in range(6, 12)]
    oeuf('topiaire', [(24, 52, 24), (34, 72, 31), (47, 94, 39), (63, 118, 49)], [(167, 90, 41), (207, 52, 72), (235, 152, 192)], markt)


if __name__ == '__main__':
    os.makedirs(D, exist_ok=True)
    feuilles()
    haies()
    terre()
    coupe()
    tourbillon()
    eclat()
    oeufs()
    print('textures jardins_vfx ecrites')
