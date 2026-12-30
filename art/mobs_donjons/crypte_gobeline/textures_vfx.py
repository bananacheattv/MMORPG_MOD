#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets des mobs de la Crypte Gobeline (textures/entity/crypte_vfx/) et leurs oeufs d'apparition.
Additives (lueurs, fissures) : couleur pre-multipliee par l'opacite ; translucides (tapis, nuages, eclats) : couleur pleine.
Usage : python art/mobs_donjons/crypte_gobeline/textures_vfx.py"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, '..', '..', 'boss_donjons'))
from textures_commun import oeuf  # noqa: E402

ASSETS = os.path.join(ICI, '..', '..', '..', 'src', 'main', 'resources', 'assets', 'mmorpg')
D = os.path.join(ASSETS, 'textures', 'entity', 'crypte_vfx')
PIERRE = [(41, 42, 39), (57, 59, 54), (76, 78, 71), (98, 100, 91), (123, 125, 114), (150, 152, 139), (179, 180, 165)]
MOUSSE = [(22, 38, 14), (34, 58, 20), (48, 82, 27), (65, 108, 36), (87, 136, 46), (115, 166, 59), (151, 196, 84)]
SPORE = [(61, 107, 30), (106, 168, 58), (155, 227, 106), (200, 255, 154), (239, 255, 216)]
ROUGE = [(42, 13, 11), (69, 20, 18), (98, 29, 23), (130, 41, 31), (163, 58, 42), (196, 85, 56)]
OS = [(79, 72, 56), (110, 100, 80), (143, 132, 104), (176, 165, 133), (209, 199, 166), (235, 227, 198)]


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


def noise(n, scale, seed, octaves=3):
    """Bruit de valeur lisse (0..1), n x n, periodique."""
    rnd = np.random.default_rng(seed)
    out = np.zeros((n, n), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        g = max(2, int(scale * 2 ** o))
        base = rnd.random((g, g)).astype(np.float32)
        im = Image.fromarray((base * 255).astype(np.uint8), 'L').resize((n, n), Image.BICUBIC)
        out += amp * np.asarray(im, np.float32) / 255.0
        tot += amp
        amp *= 0.5
    return out / tot


def fissure():
    """Dalle fendue sous l'epee (128 x 128, additif, blanc-vert) : faille principale dans le sens du coup, failles
    secondaires en etoile ; sert aussi en decal sombre."""
    n = 128
    rnd = random.Random(41)
    im = Image.new('L', (n, n), 0)
    p = im.load()

    def branche(x, y, ang, long, force, w):
        for _ in range(int(long)):
            for ox in range(-w, w + 1):
                for oy in range(-w, w + 1):
                    xx, yy = int(x) + ox, int(y) + oy
                    if 0 <= xx < n and 0 <= yy < n:
                        p[xx, yy] = max(p[xx, yy], int(255 * force * (1.0 if ox == 0 and oy == 0 else 0.55)))
            ang += rnd.uniform(-0.45, 0.45)
            x += math.cos(ang)
            y += math.sin(ang)
            force *= 0.975
            if rnd.random() < 0.06 and force > 0.3:
                branche(x, y, ang + rnd.choice((-1.1, 1.1)), long * 0.4, force * 0.75, 0)

    branche(64, 64, -math.pi / 2 + 0.1, 62, 1.0, 2)
    branche(64, 64, math.pi / 2 - 0.15, 40, 0.95, 2)
    for k in range(6):
        branche(64, 64, k * math.pi / 3 + 0.5, 34, 0.8, 1)
    a = np.asarray(im, np.float32)
    out = np.zeros((n, n, 4), np.float32)
    out[..., 0], out[..., 1], out[..., 2] = 215, 255, 180
    out[..., 3] = a
    save_add(out, 'fissure.png')


def onde():
    """Onde de choc au sol (128 x 128, translucide) : anneau de dalles soulevees et de gravats, poussiere moussue au
    bord interieur, transparent au centre."""
    n = 128
    r, a = polar(n)
    rnd = np.random.default_rng(7)
    nz = noise(n, 6, 3)
    ring = np.clip(1 - np.abs(r - 0.82) / 0.13, 0, 1)
    ring = ring * (0.55 + 0.45 * (np.sin(a * 23 + nz * 6) > -0.3))
    dust = np.clip(1 - np.abs(r - 0.66) / 0.22, 0, 1) * 0.45 * nz
    out = np.zeros((n, n, 4), np.float32)
    k = np.clip((nz * 6).astype(int), 0, 6)
    col = np.array(PIERRE, np.float32)[k]
    out[..., :3] = col
    mo = (nz > 0.58) & (r < 0.85)
    out[mo, :3] = np.array(MOUSSE, np.float32)[np.clip(((nz[mo] - 0.58) * 14).astype(int) + 2, 0, 6)]
    al = np.maximum(ring, dust)
    # gravats : petits blocs nets sur l'anneau
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    for _ in range(46):
        ang, rr = rnd.uniform(0, 2 * np.pi), rnd.uniform(0.7, 0.93)
        cx, cy = 63.5 + rr * 64 * np.cos(ang), 63.5 + rr * 64 * np.sin(ang)
        s = rnd.uniform(1.5, 3.8)
        m = (np.abs(x - cx) < s) & (np.abs(y - cy) < s)
        out[m, :3] = PIERRE[rnd.integers(3, 7)]
        out[m & (y < cy - s + 1.2), :3] = PIERRE[6]
        al[m] = 1.0
    out[..., 3] = np.clip(al, 0, 1) * 255 * (r < 0.99)
    save(out, 'onde.png')


def tapis():
    """Tapis de spores (128 x 128, translucide) : mousse veloutee en taches, bord ronge, pustules et vesses-de-loup."""
    n = 128
    r, a = polar(n)
    nz = noise(n, 5, 11)
    nz2 = noise(n, 14, 12, 2)
    edge = 0.78 + 0.16 * (nz - 0.5) * 2
    al = np.clip((edge - r) / 0.1, 0, 1) * np.clip(nz2 * 1.6 - 0.25, 0, 1) ** 0.7
    out = np.zeros((n, n, 4), np.float32)
    k = np.clip((nz2 * 5 + (1 - r) * 1.2 - 0.6).astype(int), 0, 6)
    out[..., :3] = np.array(MOUSSE, np.float32)[k]
    rnd = np.random.default_rng(5)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    for _ in range(38):
        ang, rr = rnd.uniform(0, 2 * np.pi), rnd.uniform(0, 0.72) ** 0.7
        cx, cy = 63.5 + rr * 64 * np.cos(ang), 63.5 + rr * 64 * np.sin(ang)
        s = rnd.uniform(0.8, 1.8)
        d = np.hypot(x - cx, y - cy)
        m = d < s
        out[m, :3] = SPORE[2] if rnd.random() < 0.6 else OS[4]
        out[m & (d < s * 0.45), :3] = SPORE[4]
        al[m] = 1.0
    out[..., 3] = al * 255
    save(out, 'tapis.png')


def lueur_spores():
    """Points lumineux du tapis (128 x 128, additif) : les memes pustules que tapis(), seules, avec un halo."""
    n = 128
    rnd = np.random.default_rng(5)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    v = np.zeros((n, n), np.float32)
    for _ in range(38):
        ang, rr = rnd.uniform(0, 2 * np.pi), rnd.uniform(0, 0.72) ** 0.7
        cx, cy = 63.5 + rr * 64 * np.cos(ang), 63.5 + rr * 64 * np.sin(ang)
        s = rnd.uniform(0.8, 1.8)
        rnd.random()
        d = np.hypot(x - cx, y - cy)
        v = np.maximum(v, np.clip(1 - d / (s * 2.6), 0, 1) ** 1.6)
    out = np.zeros((n, n, 4), np.float32)
    out[..., 0], out[..., 1], out[..., 2] = 200, 255, 150
    out[..., 3] = v * 255
    save_add(out, 'lueur_spores.png')


def nuage():
    """Bouffee de spores (64 x 64, translucide) : volute ronde et duveteuse, verte au coeur, pale au bord ; 4 variantes en
    bande horizontale (256 x 64)."""
    n = 64
    out = np.zeros((n, n * 4, 4), np.float32)
    r, a = polar(n)
    for v in range(4):
        nz = noise(n, 4, 20 + v)
        nz2 = noise(n, 9, 40 + v, 2)
        shape = 0.62 + 0.3 * (nz - 0.5) * 2
        al = np.clip((shape - r) / 0.28, 0, 1) ** 1.3 * (0.55 + 0.45 * nz2)
        k = np.clip((nz2 * 3 + (1 - r) * 2.2).astype(int), 0, 4)
        col = np.array(SPORE, np.float32)[k] * 0.78 + np.array(MOUSSE[5], np.float32) * 0.22
        out[:, v * n:(v + 1) * n, :3] = col
        out[:, v * n:(v + 1) * n, 3] = al * 230
    save(out, 'nuage.png')


def voile():
    """Voile du rempart (128 x 64, additif, u = le long de l'arc, v = hauteur) : lueur verte forte au pied qui s'efface vers
    le haut, filets verticaux qui ondulent, une frise de runes de spores a mi-hauteur, bords d'arc adoucis."""
    w, h = 128, 64
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    v = 1.0 - y / (h - 1)                                   # 1 en haut de l'image ... on veut fort en bas
    base = (1.0 - v) ** 1.6
    streak = 0.35 + 0.65 * (0.5 + 0.5 * np.sin(x * 0.55 + np.sin(y * 0.18) * 2.0)) ** 3
    edge = np.clip(np.minimum(x, w - 1 - x) / 18.0, 0, 1)
    a = base * streak * 0.9
    rnd = random.Random(9)
    for k in range(12):                                     # runes : petits glyphes de 5 x 7 en ligne, a 55 % de hauteur
        cx, cy = int(5 + k * 10.3), int(h * 0.45)
        for _ in range(7):
            gx, gy = cx + rnd.randint(0, 4), cy + rnd.randint(0, 6)
            for dx, dy in ((0, 0), (1, 0), (0, 1)) if rnd.random() < 0.5 else ((0, 0), (0, 1), (0, 2)):
                if 0 <= gx + dx < w and 0 <= gy + dy < h:
                    a[gy + dy, gx + dx] = max(a[gy + dy, gx + dx], 0.95)
    a[0:2, :] *= 0.0
    a *= edge
    out = np.zeros((h, w, 4), np.float32)
    out[..., 0], out[..., 1], out[..., 2] = 190, 255, 140
    out[..., 3] = np.clip(a, 0, 1) * 255
    save_add(out, 'voile.png')


POIL = [(36, 29, 23), (56, 45, 35), (78, 64, 49), (102, 84, 64), (128, 106, 81), (156, 131, 101)]
PEAU = [(86, 53, 54), (115, 71, 72), (142, 92, 90), (168, 115, 109)]


def rats():
    """Rats de la horde (planche 4 x 1 de 32 x 16 : deux poses de course, deux variantes de pelage), vus de profil, tete a
    droite : dos rond, oreille, oeil rouge, pattes, longue queue rose ; pixel art net (translucide)."""
    out = np.zeros((16, 128, 4), np.uint8)
    for v in range(4):
        im = Image.new('RGBA', (32, 16), (0, 0, 0, 0))
        p = im.load()
        pose = v % 2
        dark = v >= 2
        pal = POIL[1:] if not dark else POIL[:-1]
        for x in range(8, 26):                                          # corps : ellipse
            for y in range(4, 13):
                dx, dy = (x - 16.5) / 8.6, (y - 9.2) / (4.4 if x < 20 else 3.6)
                if dx * dx + dy * dy <= 1:
                    k = 3 if y < 7 else 2 if y < 10 else 1
                    if (x * 7 + y * 3 + v) % 9 == 0:
                        k = max(0, k - 1)
                    p[x, y] = pal[k] + (255,)
        for x in range(23, 30):                                         # tete et museau
            for y in range(6, 12):
                dx, dy = (x - 25.5) / 4.2, (y - 9) / (3.0 - (x - 23) * 0.25)
                if dx * dx + dy * dy <= 1:
                    p[x, y] = pal[2 if y < 9 else 1] + (255,)
        p[30, 9] = PEAU[3] + (255,)
        p[29, 9] = PEAU[2] + (255,)
        p[26, 8] = (255, 80, 40, 255)                                   # oeil rouge
        for x, y in ((23, 5), (24, 5), (23, 6), (24, 4)):
            p[x, y] = PEAU[1] + (255,)
        legs = ((11, 13), (13, 14), (21, 13), (23, 14)) if pose == 0 else ((9, 14), (15, 13), (19, 14), (25, 13))
        for lx, ly in legs:
            for y in range(12, ly + 1):
                p[lx, y] = pal[0] + (255,)
            p[lx + 1, ly] = PEAU[1] + (255,)
        tail = [(7, 9), (6, 9), (5, 10), (4, 10), (3, 11), (2, 11), (1, 12), (0, 12)] if pose == 0 else \
               [(7, 9), (6, 8), (5, 8), (4, 8), (3, 9), (2, 9), (1, 10), (0, 10)]
        for x, y in tail:
            p[x, y] = PEAU[1] + (255,)
        out[:, v * 32:(v + 1) * 32] = np.asarray(im)
    Image.fromarray(out, 'RGBA').save(os.path.join(D, 'rats.png'))


def trainee():
    """Trainee de vermine (64 x 64, decal sombre) : griffures paralleles dans le sens de la course (verticales), crasse."""
    rnd = random.Random(23)
    a = np.zeros((64, 64), np.float32)
    nz = noise(64, 5, 31)
    a += np.clip(nz - 0.45, 0, 1) * 0.7 * 255
    for k in range(10):
        x0 = 32 + rnd.uniform(-22, 22)
        y0, y1 = rnd.uniform(0, 20), rnd.uniform(34, 64)
        for y in range(int(y0), int(y1)):
            t = (y - y0) / max(1.0, y1 - y0)
            x = x0 + math.sin(y * 0.2 + k) * 0.8
            for dx in (0, 1):
                xx = int(x) + dx * 2
                if 0 <= xx < 64:
                    a[y, xx] = max(a[y, xx], 255 * math.sin(math.pi * t) * (1.0 if dx == 0 else 0.6))
    r, _ = polar(64)
    a *= np.clip((1.0 - r) / 0.3, 0, 1)
    out = np.zeros((64, 64, 4), np.float32)
    out[..., 3] = a
    save(out, 'trainee.png')


def crocs():
    """Machoire de la morsure (64 x 32, translucide) : rangee de crocs jaunis, deux grandes incisives au milieu, gencive
    sombre ; dessinee pointes vers le bas (la machoire du haut), retournee en u/v pour celle du bas."""
    w, h = 64, 32
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    p = im.load()
    DENT = [(140, 113, 40), (179, 150, 57), (212, 185, 85), (236, 216, 137), (250, 240, 200)]
    for x in range(w):
        for y in range(0, 6):
            if abs(x - 31.5) < 30 - y * 1.5:
                p[x, y] = (60, 22, 22, 255) if y < 4 else (95, 38, 36, 255)
    teeth = [(8, 3, 9), (15, 3, 11), (22, 4, 13), (30, 4, 24), (34, 4, 24), (42, 4, 13), (49, 3, 11), (56, 3, 9)]
    for cx, hw, ln in teeth:
        for y in range(5, 5 + ln):
            ww = hw * (1 - (y - 5) / ln) + 0.4
            for x in range(int(cx - ww), int(cx + ww) + 1):
                if 0 <= x < w and y < h:
                    k = 4 if x < cx - ww + 1.2 else 1 if x > cx + ww - 1.2 else 3 if y < 5 + ln * 0.6 else 2
                    p[x, y] = DENT[k] + (255,)
    im.save(os.path.join(D, 'crocs.png'))


# ---------------------------------------------------------------------------------------------- Chandeleur
CIRE = [(90, 82, 54), (122, 111, 74), (160, 149, 106), (198, 187, 140), (226, 217, 173), (246, 240, 210)]
FLAMME = [(110, 58, 12), (184, 102, 26), (232, 154, 50), (255, 200, 100), (255, 240, 180)]


def griffes():
    """Lacerations de la griffe (64 x 64, additif) : trois entailles courbes en diagonale, coeur blanc-jaune, bord orange,
    effilees aux deux bouts."""
    n = 64
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    v = np.zeros((n, n), np.float32)
    for k, off in enumerate((-13, 0, 13)):
        # entaille : arc de parabole le long de la diagonale haut-droite -> bas-gauche
        u = (x - y) / np.sqrt(2) + off * 0.9            # distance perpendiculaire (decalee)
        t = (x + y) / np.sqrt(2) / (n * 1.414)          # 0..1 le long
        curve = 5.5 * (t - 0.5) ** 2 * 4 - 3.5
        w = 4.4 * np.clip(np.sin(np.clip((t - 0.08) / 0.84, 0, 1) * np.pi), 0, 1) ** 0.8
        d = np.abs(u - curve)
        core = np.clip(1 - d / np.maximum(w, 0.01), 0, 1) ** 1.2 * (w > 0.2)
        halo = np.clip(1 - d / np.maximum(w * 2.6, 0.01), 0, 1) ** 2 * 0.35 * (w > 0.2)
        v = np.maximum(v, np.maximum(core, halo))
    out = np.zeros((n, n, 4), np.float32)
    k = np.clip(v * 4.6, 0, 4).astype(int)
    out[..., :3] = np.array(FLAMME, np.float32)[k]
    out[..., 3] = np.clip(v * 1.25, 0, 1) * 255
    save_add(out, 'griffes.png')


def flaque():
    """Flaque de cire fondue (128 x 128, translucide) : nappe ivoire aux bords festonnes en coulures, plus chaude et
    luisante au centre, bourrelets et bulles, quelques meches noyees."""
    n = 128
    r, a = polar(n)
    nz = noise(n, 4, 61)
    nz2 = noise(n, 12, 62, 2)
    edge = 0.74 + 0.1 * (nz - 0.5) * 2 + 0.07 * np.sin(a * 7 + nz * 4)
    al = np.clip((edge - r) / 0.05, 0, 1)
    rim = np.clip(1 - np.abs(edge - 0.04 - r) / 0.05, 0, 1)
    k = np.clip((nz2 * 2.5 + (1 - r) * 2.2 + rim * 1.5).astype(int), 0, 5)
    out = np.zeros((n, n, 4), np.float32)
    out[..., :3] = np.array(CIRE, np.float32)[k]
    rnd = np.random.default_rng(63)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    for _ in range(26):                                  # bulles : anneau sombre, reflet clair
        ang, rr = rnd.uniform(0, 2 * np.pi), rnd.uniform(0, 0.62) ** 0.8
        cx, cy = 63.5 + rr * 64 * np.cos(ang), 63.5 + rr * 64 * np.sin(ang)
        s = rnd.uniform(1.0, 2.6)
        d = np.hypot(x - cx, y - cy)
        out[(d < s) & (d > s - 1), :3] = CIRE[1]
        out[d < s * 0.4, :3] = CIRE[5]
    for _ in range(4):                                   # meches noyees
        ang, rr = rnd.uniform(0, 2 * np.pi), rnd.uniform(0.15, 0.5)
        cx, cy = 63.5 + rr * 64 * np.cos(ang), 63.5 + rr * 64 * np.sin(ang)
        for t in range(6):
            px, py = int(cx + t * np.cos(ang + 1)), int(cy + t * np.sin(ang + 1))
            if 0 <= px < n and 0 <= py < n:
                out[py, px, :3] = (26, 20, 16)
    out[..., 3] = al * 245
    save(out, 'flaque.png')


def lueur_cire():
    """Chaleur de la flaque (128 x 128, additif) : lueur orangee au centre qui se ramifie en veines vers les bords."""
    n = 128
    r, a = polar(n)
    nz = noise(n, 10, 64, 3)
    vein = np.clip(1 - np.abs(nz - 0.5) / 0.06, 0, 1) * np.clip(0.75 - r, 0, 1) * 1.4
    core = np.clip(1 - r / 0.45, 0, 1) ** 1.8
    v = np.clip(np.maximum(core, vein), 0, 1)
    out = np.zeros((n, n, 4), np.float32)
    k = np.clip(v * 4.4, 0, 4).astype(int)
    out[..., :3] = np.array(FLAMME, np.float32)[k]
    out[..., 3] = v * 255
    save_add(out, 'lueur_cire.png')


def flammes():
    """Langues de feu (32 x 64 chacune, additif) : 4 images en bande (128 x 64) pour animer l'anneau d'embrasement et les
    feux de la flaque ; base large et blanche, pointe fourchue orange qui se tord."""
    w, h = 32, 64
    out = np.zeros((h, w * 4, 4), np.float32)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    for f in range(4):
        nz = noise(64, 6, 70 + f, 3)[:h, :w]
        t = 1 - y / (h - 1)                              # 0 en bas, 1 en haut
        sway = np.sin(t * 5 + f * 1.6) * 3.5 * t + (nz - 0.5) * 6 * t
        half = 12 * (1 - t) ** 0.7 * (0.75 + 0.5 * nz)
        d = np.abs(x - 15.5 - sway) / np.maximum(half, 0.5)
        v = np.clip(1 - d, 0, 1) ** 0.9 * np.clip(t * 6, 0, 1) * np.clip((1 - t) * 1.4 + nz * 0.5, 0, 1)
        k = np.clip(v * 3.2 + (1 - t) * 1.6, 0, 4).astype(int)
        out[:, f * w:(f + 1) * w, :3] = np.array(FLAMME, np.float32)[k]
        out[:, f * w:(f + 1) * w, 3] = np.clip(v * 1.4, 0, 1) * 255
    save_add(out, 'flammes.png')


def fumee():
    """Fumee de meche (64 x 64, translucide, 4 variantes en bande 256 x 64) : volute grise et filandreuse."""
    n = 64
    out = np.zeros((n, n * 4, 4), np.float32)
    r, a = polar(n)
    for v in range(4):
        nz = noise(n, 4, 80 + v)
        nz2 = noise(n, 10, 90 + v, 2)
        shape = 0.6 + 0.32 * (nz - 0.5) * 2
        al = np.clip((shape - r) / 0.3, 0, 1) ** 1.1 * (0.6 + 0.4 * nz2)
        g = 40 + nz2 * 70
        out[:, v * n:(v + 1) * n, 0], out[:, v * n:(v + 1) * n, 1], out[:, v * n:(v + 1) * n, 2] = g, g * 0.98, g * 0.92
        out[:, v * n:(v + 1) * n, 3] = np.clip(al * 300, 0, 240)
    save(out, 'fumee.png')


def goutte_cire():
    """Boule de cire fondue en vol (32 x 32, translucide) : goutte ivoire luisante, reflet, bord plus sombre."""
    n = 32
    r, a = polar(n)
    al = np.clip((0.9 - r) / 0.1, 0, 1)
    k = np.clip(((1 - r) * 4.2 + 0.6 * np.cos(a + 2.3) * (1 - r)).astype(int), 0, 5)
    out = np.zeros((n, n, 4), np.float32)
    out[..., :3] = np.array(CIRE, np.float32)[k]
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    out[np.hypot(x - 11, y - 10) < 3, :3] = (255, 252, 236)
    out[..., 3] = al * 255
    save(out, 'goutte_cire.png')


# ---------------------------------------------------------------------------------------------- Malletier
OR = [(74, 48, 8), (122, 82, 16), (168, 119, 26), (212, 161, 42), (240, 201, 74), (255, 240, 160)]
LANGUE = [(58, 14, 20), (94, 24, 32), (134, 38, 46), (168, 57, 62), (201, 85, 86), (228, 124, 120)]


def langue():
    """Langue (64 x 16, translucide, u = le long, v = en travers ; se repete) : chair rose, sillon sombre au milieu,
    bords arrondis, reflets mouilles."""
    w, h = 64, 16
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.abs(y - 7.5) / 8.0
    al = np.clip((1.0 - d) / 0.18, 0, 1)
    nz = noise(64, 8, 101, 2)[:h, :w]
    k = np.clip(((1 - d) * 3.2 + nz * 1.6).astype(int), 0, 5)
    out = np.zeros((h, w, 4), np.float32)
    out[..., :3] = np.array(LANGUE, np.float32)[k]
    out[(np.abs(y - 7.5) < 0.8), :3] = LANGUE[1]
    rnd = np.random.default_rng(102)
    for _ in range(40):
        px, py = rnd.integers(0, w), rnd.integers(3, h - 3)
        out[py, px, :3] = LANGUE[5] if rnd.random() < 0.5 else LANGUE[2]
    out[..., 3] = al * 255
    save(out, 'langue.png')


def piece():
    """Piece d'or gobeline (16 x 16, translucide) : disque bombe, rebord clair, tete de gobelin grossiere frappee."""
    n = 16
    r, a = polar(n)
    out = np.zeros((n, n, 4), np.float32)
    k = np.clip(((1 - r) * 3.5 + 0.8 * np.cos(a + 2.3) * r + 1).astype(int), 0, 5)
    out[..., :3] = np.array(OR, np.float32)[k]
    out[(r > 0.72) & (r < 0.9), :3] = OR[5]
    for x, y in ((6, 6), (9, 6), (7, 9), (8, 9), (5, 5), (10, 5)):
        out[y, x, :3] = OR[1]
    out[..., 3] = np.clip((0.95 - r) / 0.08, 0, 1) * 255
    save(out, 'piece.png')


def tas_pieces():
    """Pieces eparpillees au sol (128 x 128, translucide) : pieces a plat qui se chevauchent, plus serrees au centre."""
    n = 128
    out = np.zeros((n, n, 4), np.float32)
    rnd = np.random.default_rng(111)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    for _ in range(70):
        ang, rr = rnd.uniform(0, 2 * np.pi), rnd.uniform(0, 1) ** 1.6 * 0.85
        cx, cy = 63.5 + rr * 64 * np.cos(ang), 63.5 + rr * 64 * np.sin(ang)
        s = rnd.uniform(3.0, 4.5)
        d = np.hypot((x - cx), (y - cy) * 1.0)
        m = d < s
        k = np.clip((3 + (cx - x) / s * 1.5 + (cy - y) / s).astype(int), 1, 5)
        out[m, :3] = np.array(OR, np.float32)[k[m]]
        out[m & (d > s - 1.0), :3] = OR[2]
        out[m, 3] = 255
    save(out, 'tas_pieces.png')


# ---------------------------------------------------------------------------------------------- Fossoyeur
TERRE = [(30, 21, 13), (46, 32, 21), (66, 48, 31), (88, 65, 43), (111, 85, 56), (138, 108, 73)]


def mottes():
    """Mottes de terre en vol (16 x 16 chacune, translucide, 4 en bande 64 x 16) ; la derniere est un os."""
    out = np.zeros((16, 64, 4), np.float32)
    y, x = np.mgrid[0:16, 0:16].astype(np.float32)
    for v in range(3):
        nz = noise(16, 3, 120 + v, 2)
        r = np.hypot(x - 7.5, y - 7.5) / 8.0
        al = np.clip((0.75 + 0.3 * (nz - 0.5) - r) / 0.08, 0, 1)
        k = np.clip(((1 - r) * 2.5 + nz * 2.5 - (y - 7.5) / 8.0).astype(int), 0, 5)
        out[:, v * 16:(v + 1) * 16, :3] = np.array(TERRE, np.float32)[k]
        out[:, v * 16:(v + 1) * 16, 3] = al * 255
    for t in range(12):                                     # os : diagonale claire, noeuds aux bouts
        px, py = 50 + t, 13 - t
        for dx, dy in ((0, 0), (1, 0), (0, -1)):
            out[py + dy, px + dx, :3] = OS[4] if t % 4 else OS[3]
            out[py + dy, px + dx, 3] = 255
    for cx, cy in ((50, 13), (61, 2)):
        for dx in (-1, 1):
            for dy in (-1, 1):
                if 48 <= cx + dx < 64 and 0 <= cy + dy < 16:
                    out[cy + dy, cx + dx, :3] = OS[5]
                    out[cy + dy, cx + dx, 3] = 255
    save(out, 'mottes.png')


def sillon():
    """Sillon souterrain (64 x 128, translucide, v = le long, se repete) : bourrelet de terre retournee au milieu, dalles
    fendues de part et d'autre."""
    w, h = 64, 128
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    nz = noise(128, 6, 130, 3)[:h, :w]
    d = np.abs(x - 31.5 + (nz - 0.5) * 10) / 32.0
    mound = np.clip(1 - d / 0.45, 0, 1)
    al = np.clip(mound * 2.2, 0, 1) * (0.85 + 0.15 * nz)
    k = np.clip((mound * 3.5 + nz * 2.0 - 0.5).astype(int), 0, 5)
    out = np.zeros((h, w, 4), np.float32)
    out[..., :3] = np.array(TERRE, np.float32)[k]
    crack = (np.abs(d - 0.55 - (nz - 0.5) * 0.2) < 0.03)
    out[crack, :3] = (14, 12, 10)
    al = np.maximum(al, crack * 0.9)
    out[..., 3] = np.clip(al, 0, 1) * 255
    save(out, 'sillon.png')


def trou():
    """Trou de terrier (128 x 128, translucide) : fond noir, bord de terre retournee en mottes, dalles brisees autour."""
    n = 128
    r, a = polar(n)
    nz = noise(n, 5, 140, 3)
    edge = 0.42 + 0.08 * (nz - 0.5) * 2
    rim = np.clip(1 - np.abs(r - edge - 0.14) / 0.16, 0, 1) * (0.6 + 0.6 * nz)
    out = np.zeros((n, n, 4), np.float32)
    k = np.clip((rim * 4 + nz * 1.5).astype(int), 0, 5)
    out[..., :3] = np.array(TERRE, np.float32)[k]
    hole = r < edge
    out[hole, :3] = (8, 6, 5)
    al = np.where(hole, 1.0, np.clip(rim * 1.8, 0, 1))
    al *= np.clip((0.95 - r) / 0.1, 0, 1)
    out[..., 3] = al * 255
    save(out, 'trou.png')


def oeufs():
    mark = [(x, y, SPORE[3]) for x, y in ((6, 6), (9, 6))] + [(x, y, PIERRE[0]) for x, y in ((5, 6), (7, 6), (8, 6), (10, 6))]
    mark += [(x, y, PIERRE[5]) for x, y in ((5, 4), (6, 4), (7, 4), (8, 4), (9, 4), (10, 4))]
    mark += [(x, y, ROUGE[4]) for x, y in ((3, 3), (4, 3), (11, 3), (12, 3))] + [(x, y, OS[5]) for x, y in ((3, 2), (12, 2))]
    mark += [(x, y, MOUSSE[5]) for x, y in ((6, 8), (7, 8), (8, 8), (9, 8), (7, 9), (8, 9), (7, 10))]
    mark2 = [(x, y, PEAU[2]) for x, y in ((4, 3), (5, 3), (10, 3), (11, 3), (4, 4), (11, 4))] + [(6, 6, (255, 80, 40)), (9, 6, (255, 80, 40))]
    mark2 += [(x, y, (236, 216, 137)) for x, y in ((7, 9), (8, 9), (7, 10), (8, 10))] + [(x, y, OS[5]) for x, y in ((5, 12), (6, 12), (9, 12), (10, 12))]
    oeuf('ratelier', [POIL[0], POIL[1], POIL[2], POIL[3]], [PEAU[1], PEAU[2], ROUGE[3]], mark2)
    mark3 = [(x, y, (40, 34, 24)) for x, y in ((6, 6), (9, 6))] + [(6, 6, (155, 227, 106)), (9, 6, (155, 227, 106))]
    mark3 += [(x, y, CIRE[5]) for x, y in ((4, 2), (8, 1), (11, 3))] + [(x, y, FLAMME[3]) for x, y in ((4, 1), (8, 0), (11, 2))]
    mark3 += [(x, y, CIRE[2]) for x, y in ((6, 10), (6, 11), (9, 10), (9, 11), (9, 12))]
    oeuf('chandeleur', [CIRE[1], CIRE[3], CIRE[4], CIRE[5]], [(98, 106, 67), (127, 136, 87), FLAMME[2]], mark3)
    mark4 = [(x, y, (60, 40, 20)) for x in range(3, 13) for y in (7,)] + [(x, 8, (230, 225, 210)) for x in (4, 6, 8, 10)]
    mark4 += [(6, 5, (255, 106, 42)), (9, 5, (255, 106, 42)), (7, 11, OR[4]), (8, 11, OR[5])]
    oeuf('malletier', [(51, 35, 15), (70, 49, 23), (92, 65, 32), (116, 83, 43)], [(74, 70, 64), (133, 125, 112), OR[4]], mark4)
    mark5 = [(x, 3, (31, 26, 23)) for x in range(3, 13)] + [(x, 2, (44, 37, 32)) for x in range(5, 11)]
    mark5 += [(6, 6, (196, 255, 170)), (9, 6, (196, 255, 170)), (5, 11, (216, 240, 122)), (5, 12, (216, 240, 122))]
    mark5 += [(x, 9, (215, 200, 160)) for x in (6, 8, 10)]
    oeuf('fossoyeur', [(42, 42, 30), (62, 63, 43), (86, 88, 59), (111, 116, 76)], [(70, 53, 30), (110, 85, 56), (176, 109, 51)], mark5)
    oeuf('mousserain', [PIERRE[1], PIERRE[3], PIERRE[4], PIERRE[5]], [MOUSSE[3], MOUSSE[5], ROUGE[4]], mark)


if __name__ == '__main__':
    os.makedirs(D, exist_ok=True)
    fissure()
    onde()
    tapis()
    lueur_spores()
    nuage()
    voile()
    rats()
    trainee()
    crocs()
    griffes()
    flaque()
    lueur_cire()
    flammes()
    fumee()
    goutte_cire()
    langue()
    piece()
    tas_pieces()
    mottes()
    sillon()
    trou()
    oeufs()
    print('textures crypte_vfx ecrites')
