#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets des mobs du Tombeau des Sables (textures/entity/tombeau_vfx/) et leurs oeufs d'apparition.
Additives (lueurs, eclats d'or) : couleur pre-multipliee par l'opacite ; translucides (sable, boule) : pleine.
Usage : python art/mobs_donjons/tombeau_sables/textures_vfx.py"""
import os
import sys

import numpy as np
from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, '..', '..', 'boss_donjons'))
from textures_commun import oeuf  # noqa: E402

ASSETS = os.path.join(ICI, '..', '..', '..', 'src', 'main', 'resources', 'assets', 'mmorpg')
D = os.path.join(ASSETS, 'textures', 'entity', 'tombeau_vfx')
SABLE = [(96, 70, 40), (130, 98, 58), (166, 128, 80), (198, 160, 106), (224, 192, 136), (244, 222, 172), (254, 244, 214)]
OR = [(70, 40, 6), (128, 82, 14), (190, 132, 24), (230, 172, 44), (250, 208, 92), (255, 238, 168), (255, 252, 230)]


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


def sable():
    """Bande de 4 images (256 x 64, translucide) : bouffees de sable ocre, granuleuses, bord qui s'effiloche, coeur plus
    dense ; dessous plus sombre (ombre propre)."""
    n = 64
    out = np.zeros((n, 4 * n, 4), np.float32)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    for f in range(4):
        rnd = np.random.default_rng(4100 + f)
        nz = noise(n, n, 5, 4110 + f, 3)
        grain = rnd.random((n, n)).astype(np.float32)
        dens = np.zeros((n, n), np.float32)
        for _ in range(5):
            cx, cy, rr = rnd.uniform(22, 42), rnd.uniform(24, 40), rnd.uniform(14, 22)
            dens = np.maximum(dens, np.clip(1 - np.hypot(x - cx, y - cy) / rr, 0, 1))
        d = np.clip(dens * (0.65 + 0.7 * nz) - 0.15, 0, 1)
        shade = 2.2 + 2.6 * (1 - y / n) + 1.2 * (nz - 0.5) + (grain > 0.9) * 1.5
        sl = out[:, f * n:(f + 1) * n]
        sl[..., :3] = pal_idx(SABLE, shade)
        sl[..., 3] = np.clip(d * 1.6, 0, 1) * 235 * (grain > 0.12)
    save(out, 'sable.png')


def boule():
    """Boule de sable dore (64 x 64, translucide) : sphere granuleuse eclairee d'en haut a gauche, sillons spirales de
    sable, eclats d'or qui scintillent ; bord net."""
    n = 64
    r, a = polar(n)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    dx, dy = (x - 31.5) / 30, (y - 31.5) / 30
    z = np.sqrt(np.clip(1 - dx * dx - dy * dy, 0, 1))
    light = np.clip(-0.55 * dx - 0.6 * dy + 0.6 * z, 0, 1)
    nz = noise(n, n, 6, 4200, 3)
    swirl = 0.5 + 0.5 * np.sin(a * 3 + r * 9 + nz * 3)
    rnd = np.random.default_rng(4201)
    grain = rnd.random((n, n))
    v = 1.0 + light * 4.2 + (swirl - 0.5) * 1.0 + (grain - 0.5) * 0.8
    out = np.zeros((n, n, 4), np.float32)
    out[..., :3] = pal_idx(SABLE, v)
    gold = (grain > 0.965) & (light > 0.25)
    out[gold, :3] = OR[5]
    out[..., 3] = np.where(r < 0.97, 255, 0)
    save(out, 'boule.png')


def lueur_or():
    """Etincelle d'or (64 x 64, additif) : croix fine a quatre branches et halo doux."""
    n = 64
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    dx, dy = np.abs(x - 31.5) / 32, np.abs(y - 31.5) / 32
    cross = np.clip(1 - dx / 0.05, 0, 1) * np.clip(1 - dy, 0, 1) ** 2 + np.clip(1 - dy / 0.05, 0, 1) * np.clip(1 - dx, 0, 1) ** 2
    halo = np.clip(1 - np.hypot(dx, dy) / 0.5, 0, 1) ** 2
    v = np.clip(cross + halo * 0.7, 0, 1)
    out = np.zeros((n, n, 4), np.float32)
    out[..., :3] = pal_idx(OR, 2.5 + v * 4.4)
    out[..., 3] = v * 255
    save_add(out, 'lueur_or.png')


def onde_sable():
    """Anneau de sable souleve (256 x 256, translucide) : crete granuleuse, trainee qui s'efface vers l'interieur."""
    n = 256
    r, a = polar(n)
    nz = noise(n, n, 10, 4300, 3)
    rnd = np.random.default_rng(4301)
    grain = rnd.random((n, n))
    lumps = 0.5 + 0.5 * np.sin(a * 17 + nz * 5)
    crest = np.clip(1 - np.abs(r - 0.86 + 0.04 * lumps) / 0.1, 0, 1)
    trail = np.clip((r - 0.4) / 0.46, 0, 1) ** 2 * (r < 0.9) * 0.5
    v = np.clip(crest + trail * (0.5 + nz), 0, 1) * (r < 1) * (grain > 0.15)
    out = np.zeros((n, n, 4), np.float32)
    out[..., :3] = pal_idx(SABLE, 2.0 + 3.5 * crest + 1.2 * (nz - 0.5))
    out[..., 3] = np.clip(v * 1.2, 0, 1) * 230
    save(out, 'onde_sable.png')


def oeufs():
    marks = [(x, y, (246, 204, 88)) for x in range(4, 12) for y in range(4, 11) if (x - 7.5) ** 2 / 16 + (y - 7) ** 2 / 12 < 1]
    marks += [(7, y, (40, 60, 140)) for y in range(5, 11)] + [(8, y, (40, 60, 140)) for y in range(5, 11)]
    marks += [(x, 3, (191, 132, 24)) for x in range(5, 11)] + [(6, 4, (240, 122, 78)), (9, 4, (240, 122, 78))]
    marks += [(3, 6, (20, 18, 16)), (12, 6, (20, 18, 16)), (2, 8, (20, 18, 16)), (13, 8, (20, 18, 16)), (3, 10, (20, 18, 16)), (12, 10, (20, 18, 16))]
    oeuf('scarabor', [(90, 58, 16), (140, 90, 16), (191, 132, 24), (226, 170, 44)], [(44, 78, 160), (72, 200, 176), (240, 122, 78)], marks)


if __name__ == '__main__':
    os.makedirs(D, exist_ok=True)
    sable()
    boule()
    lueur_or()
    onde_sable()
    oeufs()
    print('textures tombeau_vfx ecrites')
