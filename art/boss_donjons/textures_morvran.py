#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets de Morvran (Galion des Brumes) : boulet fantome, cercle de tir (barre de navire), ecume de la lame de
fond, flaque d'eau noire, eclaboussure, ancre lancee (profil) et maillon de chaine, oeuf d'apparition.
Usage : python art/boss_donjons/textures_morvran.py"""
import math
import os
import random

import numpy as np
from PIL import Image

from textures_commun import ent_dir, img, oeuf, planche

SPECTRE = [(3, 38, 42), (6, 76, 82), (13, 122, 128), (33, 170, 176), (92, 220, 218), (180, 255, 246)]
FER = [(18, 20, 22), (30, 33, 36), (44, 48, 52), (60, 65, 70), (81, 87, 93), (108, 115, 122), (142, 149, 156)]
ROUILLE = [(90, 44, 18), (122, 62, 24)]
BOIS = [(30, 21, 14), (44, 32, 22), (60, 45, 31), (78, 60, 42), (100, 80, 54)]
D = ent_dir('morvran')


def save_add(a, name):
    """Textures additives : couleur pre-multipliee par l'opacite (le rendu additif ignore l'alpha)."""
    a = a.copy()
    a[..., :3] *= a[..., 3:4] / 255.0
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').save(os.path.join(D, name))


def save(a, name):
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').save(os.path.join(D, name))


def _polar(n=64):
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    dx, dy = (x - (n - 1) / 2) / (n / 2), (y - (n - 1) / 2) / (n / 2)
    return np.hypot(dx, dy), np.arctan2(dy, dx)


def boulet():
    """Boulet fantome (16 x 16) : fonte noire bosselee, reflet de lueur cyan sur le bord, coeur sombre."""
    im = img(16, 16)
    p = im.load()
    rnd = random.Random(3)
    for y in range(16):
        for x in range(16):
            dx, dy = (x - 7.5) / 7.2, (y - 7.5) / 7.2
            d = math.hypot(dx, dy)
            if d <= 1.0:
                light = -dx * 0.5 - dy * 0.7
                k = int(np.clip(2 + light * 3 + rnd.uniform(-0.6, 0.6), 0, 6))
                col = FER[k]
                if d > 0.82 and dx > 0.1:
                    col = SPECTRE[4] if d > 0.9 else SPECTRE[3]
                p[x, y] = col + (255,)
    im.save(os.path.join(D, 'boulet.png'))


def cercle_canon():
    """Cercle de tir (64 x 64, additif blanc) : double anneau, barre de navire a huit rayons et poignees, mire au centre."""
    r, a = _polar()
    ring = np.maximum(np.clip(1 - np.abs(r - 0.9) / 0.05, 0, 1), 0.6 * np.clip(1 - np.abs(r - 0.78) / 0.03, 0, 1))
    sp = np.abs(((a / (2 * np.pi) * 8) % 1) - 0.5)
    spokes = np.clip(1 - np.abs(sp - 0.5) * 2 * r * 60 / 8, 0, 1) * (r > 0.18) * (r < 0.98)
    handles = (np.abs(sp - 0.5) < 0.04) & (r > 0.92) & (r < 1.0)
    hub = np.clip(1 - np.abs(r - 0.16) / 0.04, 0, 1)
    fill = 0.12 * np.clip(1 - r, 0, 1)
    v = np.maximum.reduce([ring, spokes * 0.55, handles * 0.9, hub, fill]) * (r < 1.0)
    out = np.zeros((64, 64, 4), np.float32)
    out[..., :3] = 255
    out[..., 3] = v * 255
    save_add(out, 'cercle_canon.png')


def ecume():
    """Ecume de la lame de fond (64 x 64, additive) : bord d'ecume dechiquete et grumeleux, trainee plus faible derriere."""
    r, a = _polar()
    rng = np.random.default_rng(7)
    noise = np.zeros_like(r)
    for k in (5, 9, 17):
        ph = rng.uniform(0, 6.28, 3)
        noise += np.sin(a * k + ph[0]) * 0.5 + np.sin(a * (k + 2) + ph[1]) * 0.3
    edge = 0.9 + 0.025 * noise
    crest = np.clip(1 - np.abs(r - edge) / 0.05, 0, 1)
    trail = 0.35 * np.clip(1 - (edge - r) / 0.25, 0, 1) * (r < edge)
    speck = (rng.random(r.shape) < 0.25) * (r < edge) * (r > edge - 0.2) * 0.5
    v = np.clip(np.maximum.reduce([crest, trail, speck]), 0, 1)
    out = np.zeros((64, 64, 4), np.float32)
    out[..., 0], out[..., 1], out[..., 2] = 220, 255, 250
    out[..., 3] = v * 255
    save_add(out, 'ecume.png')


def flaque():
    """Flaque d'eau noire (64 x 64, translucide) : contour irregulier, eau sombre verdie, reflets et lueur au bord."""
    r, a = _polar()
    rng = np.random.default_rng(11)
    edge = 0.86 + 0.06 * np.sin(a * 3 + 1.0) + 0.04 * np.sin(a * 7 + 2.0) + 0.02 * np.sin(a * 13)
    inside = r < edge
    out = np.zeros((64, 64, 4), np.float32)
    base = np.array([6, 20, 22], np.float32)
    out[..., :3] = base + (np.array([20, 50, 52]) * np.clip(1 - r / edge, 0, 1)[..., None] * 0.6)
    rim = np.clip(1 - np.abs(r - edge) / 0.05, 0, 1)
    out[..., :3] += rim[..., None] * np.array([60, 160, 160])
    glints = (rng.random(r.shape) < 0.015) & inside
    out[glints, :3] = (150, 230, 225)
    out[..., 3] = np.where(inside, 205, 0) + rim * 50 * (~inside)
    save(out, 'flaque.png')


def eclaboussure():
    """Eclaboussure (64 x 64, additive) : couronne de gouttes projetees, fissures du pont en etoile."""
    r, a = _polar()
    rng = np.random.default_rng(13)
    v = np.zeros_like(r)
    for k in range(18):
        ang = rng.uniform(0, 6.28)
        rad = rng.uniform(0.45, 0.92)
        size = rng.uniform(0.04, 0.08)
        cx, cy = math.cos(ang) * rad, math.sin(ang) * rad
        y, x = np.mgrid[0:64, 0:64].astype(np.float32)
        dx, dy = (x - 31.5) / 32 - cx, (y - 31.5) / 32 - cy
        v = np.maximum(v, np.clip(1 - np.hypot(dx, dy) / size, 0, 1))
    ring = 0.7 * np.clip(1 - np.abs(r - 0.38) / 0.06, 0, 1)
    rays = np.zeros_like(r)
    for k in range(7):
        ang = k * 2 * np.pi / 7 + rng.uniform(-0.2, 0.2)
        d = np.abs(np.angle(np.exp(1j * (a - ang - 0.15 * np.sin(r * 8)))))
        rays = np.maximum(rays, np.clip(1 - d * r * 22, 0, 1) * (r > 0.1) * (r < 0.7) * 0.6)
    vv = np.maximum.reduce([v, ring, rays])
    out = np.zeros((64, 64, 4), np.float32)
    out[..., 0], out[..., 1], out[..., 2] = 210, 255, 250
    out[..., 3] = np.clip(vv, 0, 1) * 255
    save_add(out, 'eclaboussure.png')


def ancre_tir():
    """Ancre lancee (32 x 32, profil, pointe vers le haut = vers l'avant) : anneau, jas de bois, verge, bras releves a pattes."""
    im = img(32, 32)
    p = im.load()

    def put(x, y, c):
        if 0 <= x < 32 and 0 <= y < 32:
            p[x, y] = c + (255,)

    for y in range(4, 26):                                    # verge (du haut = avant vers le bas = anneau)
        for x in range(14, 18):
            put(x, y, FER[5 if x == 14 else 3 if x < 17 else 1])
        if y % 5 == 2:
            put(15, y, (92, 220, 218))
    for x in range(8, 24):                                    # jas
        for y in range(22, 25):
            put(x, y, BOIS[3 if y == 22 else 2])
    for y in range(25, 31):                                   # anneau
        for x in range(13, 19):
            if (x in (13, 18)) or (y in (25, 30)):
                put(x, y, FER[4])
    for side in (-1, 1):                                      # bras courbes depuis le diamant, pattes tournees vers l'anneau
        for k in range(16):
            t = k / 15 * math.pi / 2
            x = int(round(16 + side * (1 + 10 * math.sin(t))))
            y = int(round(4 + 8 * (1 - math.cos(t))))
            for w in range(-1, 2):
                put(x, y + w, FER[4 if w < 0 else 2])
        tipx, tipy = 16 + side * 11, 10
        for dy in range(0, 7):
            for dx in range(0, 4 - dy // 2):
                put(tipx + side * dx - side, tipy + dy, FER[5] if dx == 0 else FER[3])
    for x in range(13, 19):
        for y in range(2, 6):
            put(x, y, FER[2] if y > 2 else FER[4])
    for x, y in ((10, 9), (21, 12), (15, 14), (17, 19)):
        put(x, y, ROUILLE[1])
    im.save(os.path.join(D, 'ancre_tir.png'))


def chaine():
    """Maillon de chaine (16 x 8, se repete le long de la chaine) : un maillon de face, un de profil."""
    im = img(16, 8)
    p = im.load()
    for x in range(16):
        for y in range(8):
            ex = ((x - 3.5) / 3.8) ** 2 + ((y - 3.5) / 3.2) ** 2
            if x < 8 and 0.45 < ex <= 1.0:
                p[x, y] = FER[5 if y < 3 else 3] + (255,)
            if x >= 8 and 2 <= y <= 5:
                p[x, y] = FER[4 if y == 2 else 2] + (255,)
    p[2, 3] = ROUILLE[0] + (255,)
    p[11, 4] = ROUILLE[1] + (255,)
    im.save(os.path.join(D, 'chaine.png'))


def oeuf_morvran():
    shell = [(8, 14, 22), (20, 32, 46), (32, 50, 70), (52, 72, 96)]
    mark = []
    for x, y in ((7, 4), (8, 4), (7, 5), (8, 5), (6, 6), (7, 6), (8, 6), (9, 6)):
        mark.append((x, y, (190, 150, 50)))
    for x, y in ((6, 9), (9, 9)):
        mark.append((x, y, SPECTRE[5]))
    mark += [(7, 12, SPECTRE[3]), (8, 12, SPECTRE[3]), (6, 11, (40, 94, 44)), (9, 11, (40, 94, 44))]
    oeuf('morvran', shell, [(40, 94, 44), (150, 140, 120), (20, 32, 46)], mark)


if __name__ == '__main__':
    boulet()
    cercle_canon()
    ecume()
    flaque()
    eclaboussure()
    ancre_tir()
    chaine()
    oeuf_morvran()
    planche('morvran', [os.path.join(D, n) for n in ('boulet.png', 'cercle_canon.png', 'ecume.png', 'flaque.png', 'eclaboussure.png',
                                                    'ancre_tir.png', 'chaine.png')])
