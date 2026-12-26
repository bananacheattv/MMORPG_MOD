#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets de Geodrax (Mine d'Amethyste) : eclat tire, stalactite, pointe de cristal, cercle d'impact fissure,
onde de resonance, fissures lumineuses au sol, oeuf d'apparition. Usage : python art/boss_donjons/textures_geodrax.py"""
import math
import os
import random

import numpy as np
from PIL import Image

from textures_commun import ent_dir, img, oeuf, planche

AME = [(37, 11, 69), (67, 26, 114), (106, 42, 168), (145, 80, 214), (186, 132, 242), (232, 203, 255)]
ROCHE = [(28, 23, 25), (43, 36, 38), (60, 51, 53), (80, 69, 71), (104, 91, 91), (133, 119, 117), (163, 148, 144)]
D = ent_dir('geodrax')


def save(a, name):
    """Textures additives : couleur pre-multipliee par l'opacite (le rendu additif ignore l'alpha : noir = invisible)."""
    a = a.copy()
    a[..., :3] *= a[..., 3:4] / 255.0
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').save(os.path.join(D, name))


def eclat_tir():
    """Eclat d'amethyste tire (16 x 16) : losange allonge a facettes, arete blanche, coeur violet, pointe vers le haut."""
    im = img(16, 16)
    p = im.load()
    for y in range(16):
        w = (y / 4.0) if y < 4 else max(0.0, (15 - y) / 11.0 * 4.0)
        for x in range(16):
            dx = x - 7.5
            if abs(dx) <= w + 0.2:
                t = (dx + w) / max(0.5, 2 * w)
                k = 5 if abs(dx) < 0.7 and y < 9 else (4 if t < 0.35 else (2 if t > 0.75 else 3))
                if y > 12:
                    k = max(1, k - 2)
                p[x, y] = AME[k] + (255,)
    im.save(os.path.join(D, 'eclat_tir.png'))


def stalactite():
    """Stalactite (16 x 48) : roche striee en cone, pointe vers le bas, veinee de cristal qui luit au bout."""
    rnd = random.Random(11)
    im = img(16, 48)
    p = im.load()
    for y in range(48):
        w = 7.4 * (1 - y / 48.0) ** 0.8 + 0.4
        for x in range(16):
            dx = x - 7.5
            if abs(dx) <= w:
                t = (dx + w) / (2 * w)
                k = 2 + int(3.2 * (1 - abs(t - 0.38) * 1.6))
                k = max(0, min(6, k + (1 if rnd.random() < 0.12 else 0) - (1 if (y + x * 3) % 9 == 0 else 0)))
                col = ROCHE[k]
                if y > 30 or (abs(dx - 1.5 + y * 0.05) < 0.8 and y > 12):
                    col = AME[3 + (1 if y > 38 else 0) + (1 if abs(dx) < 0.8 and y > 42 else 0)]
                p[x, y] = col + (255,)
    im.save(os.path.join(D, 'stalactite.png'))


def pointe():
    """Pointe de cristal (16 x 32) qui jaillit du sol : prisme a deux tons (face claire / face sombre), pointe blanche."""
    im = img(16, 32)
    p = im.load()
    for y in range(32):
        w = 7.0 if y > 9 else 7.0 * y / 9.0
        for x in range(16):
            dx = x - 7.5
            if abs(dx) <= w + 0.3:
                k = 4 if dx < -1 else (3 if dx < 2 else 2)
                if y < 6 or (abs(dx + 1.2) < 0.6 and y < 22):
                    k = 5
                if y > 27:
                    k = max(1, k - 2)
                p[x, y] = AME[k] + (255,)
    im.save(os.path.join(D, 'pointe.png'))


def _polar(n=64):
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    dx, dy = (x - (n - 1) / 2) / (n / 2), (y - (n - 1) / 2) / (n / 2)
    return np.hypot(dx, dy), np.arctan2(dy, dx)


def cercle():
    """Cercle d'impact (64 x 64, blanc, additif : teinte au rendu) : anneau facette a 12 crans, fissures vers le centre."""
    r, a = _polar()
    rnd = np.random.default_rng(5)
    ring = np.clip(1 - np.abs(r - 0.9) / 0.06, 0, 1)
    notch = (np.abs(((a / (2 * np.pi) * 12) % 1) - 0.5) < 0.08) & (r > 0.72) & (r < 0.94)
    cracks = np.zeros_like(r)
    for k in range(7):
        ang = k * 2 * np.pi / 7 + rnd.uniform(-0.2, 0.2)
        wob = ang + 0.12 * np.sin(r * 9 + k)
        d = np.abs(np.angle(np.exp(1j * (a - wob))))
        cracks = np.maximum(cracks, np.clip(1 - d * r * 18, 0, 1) * (r > 0.25) * (r < 0.88))
    fill = np.clip(0.18 * (1 - r), 0, 1) * (r < 0.9)
    v = np.maximum.reduce([ring, notch * 0.9, cracks * 0.75, fill])
    out = np.zeros((64, 64, 4), np.float32)
    out[..., :3] = 255
    out[..., 3] = v * 255
    save(out, 'cercle.png')


def onde():
    """Onde de resonance (64 x 64, additive) : trois anneaux fins concentriques, le plus exterieur plus vif, scintillants."""
    r, a = _polar()
    v = np.zeros_like(r)
    for rad, w, s in ((0.93, 0.04, 1.0), (0.8, 0.025, 0.6), (0.68, 0.02, 0.35)):
        v = np.maximum(v, s * np.clip(1 - np.abs(r - rad) / w, 0, 1))
    v *= 0.75 + 0.25 * np.cos(a * 24)
    v = np.maximum(v, 0.12 * np.clip(1 - np.abs(r - 0.86) / 0.12, 0, 1))
    out = np.zeros((64, 64, 4), np.float32)
    out[..., 0], out[..., 1], out[..., 2] = 236, 214, 255
    out[..., 3] = v * 255
    save(out, 'onde.png')


def fissures():
    """Fissures lumineuses au sol (64 x 64, additive) : etoile de failles ramifiees, plus vives au centre."""
    rnd = random.Random(23)
    im = Image.new('L', (64, 64), 0)
    p = im.load()

    def branche(x, y, ang, long, force):
        for _ in range(int(long)):
            if 0 <= int(x) < 64 and 0 <= int(y) < 64:
                p[int(x), int(y)] = max(p[int(x), int(y)], int(255 * force))
                if force > 0.6:
                    for ox, oy in ((1, 0), (0, 1)):
                        if 0 <= int(x) + ox < 64 and 0 <= int(y) + oy < 64:
                            p[int(x) + ox, int(y) + oy] = max(p[int(x) + ox, int(y) + oy], int(160 * force))
            ang += rnd.uniform(-0.35, 0.35)
            x += math.cos(ang)
            y += math.sin(ang)
            force *= 0.975
            if rnd.random() < 0.05 and force > 0.3:
                branche(x, y, ang + rnd.choice((-0.9, 0.9)), long * 0.4, force * 0.8)

    for k in range(8):
        branche(32, 32, k * math.pi / 4 + rnd.uniform(-0.25, 0.25), 26 + rnd.uniform(0, 6), 1.0)
    a = np.asarray(im, np.float32)
    out = np.zeros((64, 64, 4), np.float32)
    out[..., 0], out[..., 1], out[..., 2] = 220, 180, 255
    out[..., 3] = a
    save(out, 'fissures.png')


def oeuf_geodrax():
    shell = [ROCHE[1], ROCHE[3], ROCHE[4], ROCHE[5]]
    mark = []
    for x, y in ((7, 4), (8, 4), (6, 5), (7, 5), (8, 5), (9, 5), (7, 6), (8, 6)):
        mark.append((x, y, AME[4]))
    for x, y in ((5, 9), (10, 9), (5, 10), (10, 10)):
        mark.append((x, y, AME[5]))
    mark += [(7, 11, AME[3]), (8, 11, AME[3]), (7, 12, AME[2]), (8, 12, AME[2])]
    oeuf('geodrax', shell, [AME[2], AME[3], ROCHE[2]], mark)


if __name__ == '__main__':
    eclat_tir()
    stalactite()
    pointe()
    cercle()
    onde()
    fissures()
    oeuf_geodrax()
    planche('geodrax', [os.path.join(D, n) for n in ('eclat_tir.png', 'stalactite.png', 'pointe.png', 'cercle.png', 'onde.png', 'fissures.png')])
