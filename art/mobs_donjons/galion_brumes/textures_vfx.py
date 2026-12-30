#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets des mobs du Galion des Brumes (textures/entity/galion_vfx/) et leurs oeufs d'apparition.
Additives (lueurs, jets) : couleur pre-multipliee par l'opacite ; translucides (eau, ecume, cordage) : couleur pleine.
Usage : python art/mobs_donjons/galion_brumes/textures_vfx.py"""
import os
import sys

import numpy as np
from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, '..', '..', 'boss_donjons'))
from textures_commun import oeuf  # noqa: E402

ASSETS = os.path.join(ICI, '..', '..', '..', 'src', 'main', 'resources', 'assets', 'mmorpg')
D = os.path.join(ASSETS, 'textures', 'entity', 'galion_vfx')
EAU = [(10, 34, 42), (18, 58, 68), (30, 88, 100), (52, 124, 136), (90, 166, 176), (150, 208, 214), (214, 240, 240)]
ECUME = [(150, 186, 190), (188, 214, 216), (220, 236, 236), (244, 252, 252)]
BRUME = [(36, 72, 90), (63, 120, 146), (95, 168, 200), (150, 210, 234), (214, 242, 252)]
BOIS = [(23, 15, 10), (35, 23, 15), (49, 33, 22), (65, 45, 30), (83, 58, 39), (103, 74, 50)]
CORDE = [(38, 29, 19), (58, 45, 29), (80, 65, 42), (104, 85, 56), (129, 109, 71)]
FER = [(18, 18, 18), (30, 28, 27), (45, 42, 39), (64, 59, 54), (87, 80, 74), (114, 105, 96)]
ROUILLE = [(42, 20, 12), (74, 36, 18), (110, 56, 24), (143, 81, 34), (176, 109, 51)]
ALGUE = [(13, 28, 18), (22, 48, 27), (32, 68, 37), (43, 89, 45), (59, 113, 54), (82, 137, 62)]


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
    """Bruit de valeur lisse (0..1), w x h."""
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


# ---------------------------------------------------------------------------------------------- Noyeur
def estoc():
    """Jet d'estoc (128 x 32, additif) : fuseau d'eau qui file de gauche (base) a droite (pointe), coeur blanc, bord
    bleu-vert, filets d'eau qui s'en echappent vers l'arriere."""
    w, h = 128, 32
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u = x / (w - 1)
    half = 14 * np.clip(np.sin(np.clip(u, 0, 1) * np.pi), 0, 1) ** 0.7 * (0.35 + 0.65 * u)
    d = np.abs(y - (h - 1) / 2)
    nz = noise(w, h, 6, 11)
    core = np.clip(1 - d / np.maximum(half * 0.4, 0.01), 0, 1) ** 0.7
    body = np.clip(1 - d / np.maximum(half, 0.01), 0, 1) ** 0.9 * (0.55 + 0.45 * nz)
    for k in range(7):                                    # filets
        rr = np.random.default_rng(k + 20)
        yy, l0 = rr.uniform(6, 26), rr.uniform(0.05, 0.6)
        fil = np.clip(1 - np.abs(y - yy - (x / w - 0.5) * rr.uniform(-6, 6)) / 0.9, 0, 1) * ((u > l0) & (u < l0 + 0.3))
        body = np.maximum(body, fil * 0.55 * np.sin(np.clip((u - l0) / 0.3, 0, 1) * np.pi))
    v = np.maximum(core, body * 0.8)
    out = np.zeros((h, w, 4), np.float32)
    out[..., :3] = pal_idx(BRUME, v * 4.6)
    out[..., 3] = np.clip(v * 1.2, 0, 1) * 255
    save_add(out, 'estoc.png')


def gouttes():
    """Eclaboussure (4 images de 32 x 32 en bande, translucide) : gerbe de gouttes qui s'ecarte et retombe."""
    n, f = 32, 4
    out = np.zeros((n, n * f, 4), np.float32)
    rnd = np.random.default_rng(31)
    drops = [(rnd.uniform(0, 2 * np.pi), rnd.uniform(0.3, 1.0), rnd.uniform(1.0, 2.4)) for _ in range(16)]
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    for k in range(f):
        t = (k + 1) / f
        img = np.zeros((n, n, 4), np.float32)
        for ang, sp, s in drops:
            cx = 15.5 + np.cos(ang) * sp * 13 * t
            cy = 15.5 + np.sin(ang) * sp * 10 * t - 8 * t + 14 * t * t
            r = s * (1 - 0.35 * t)
            dd = np.hypot(x - cx, (y - cy) * 0.8)
            m = dd < r
            img[m, :3] = ECUME[2]
            img[m & (dd > r - 0.9), :3] = EAU[4]
            img[m, 3] = 235
            hl = np.hypot(x - cx + r * 0.3, y - cy + r * 0.3) < r * 0.35
            img[hl & m, :3] = ECUME[3]
        out[:, k * n:(k + 1) * n] = img
    save(out, 'gouttes.png')


def harpon():
    """Harpon en vol (128 x 32, translucide), pointe a droite : hampe de bois noir, douille de fer, fer rouille a deux
    barbes, cordage enroule au talon."""
    w, h = 128, 32
    out = np.zeros((h, w, 4), np.float32)
    rnd = np.random.default_rng(41)
    cy = 15.5
    for x in range(8, 96):                                # hampe
        for y in range(14, 18):
            k = 3 if y == 14 else 1 if y == 17 else 2
            if (x // 3 + y) % 7 == 0:
                k -= 1
            out[y, x, :3] = BOIS[max(0, k + rnd.integers(0, 2))]
            out[y, x, 3] = 255
    for x in range(0, 10):                                # cordage enroule
        for y in range(12, 20):
            k = 3 if (x + y) % 3 else 1
            out[y, x, :3] = CORDE[k]
            out[y, x, 3] = 255
    for x in range(94, 102):                              # douille
        for y in range(13, 19):
            out[y, x, :3] = FER[4 if y < 15 else 2]
            out[y, x, 3] = 255
    for x in range(100, 128):                             # fer : losange effile
        half = 4.2 * (1 - (x - 100) / 28) ** 0.8 if x > 110 else 2.2
        for y in range(h):
            if abs(y - cy) <= half:
                k = 3 if y < cy else 2
                out[y, x, :3] = ROUILLE[k] if x < 120 else FER[5 if y < cy else 3]
                out[y, x, 3] = 255
    for i in range(10):                                   # barbes
        for s in (-1, 1):
            yy = int(cy + s * (2 + i * 0.7))
            xx = 108 - i
            if 0 <= yy < h:
                out[yy, xx, :3] = ROUILLE[2]
                out[yy, xx, 3] = 255
    save(out, 'harpon.png')


def corde():
    """Cordage (32 x 32, translucide) : brin goudronne torsade, a enchainer en pastilles."""
    n = 32
    r, a = polar(n)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    out = np.zeros((n, n, 4), np.float32)
    tw = ((x + y) / 4.0) % 2 < 1
    k = np.where(tw, 3, 1) + (y < 12)
    out[..., :3] = pal_idx(CORDE, k)
    out[..., 3] = np.clip((0.78 - r) / 0.08, 0, 1) * 255
    save(out, 'corde.png')


def vague():
    """Lame d'eau (128 x 64, translucide) : mur d'eau vert-bleu, plus clair et transparent en haut, crete d'ecume
    dechiquetee qui deferle, veines claires ; la base se fond."""
    w, h = 128, 64
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    nz = noise(w, h, 5, 51)
    nz2 = noise(w, h, 16, 52, 2)
    crest = 6 + 5 * np.sin(x / w * np.pi * 4 + nz[0] * 5) + nz * 12
    v = (y - crest) / (h - crest)
    al = np.clip((y - crest) / 3.0, 0, 1) * np.clip((h - 1 - y) / 10.0, 0, 1) ** 0.6
    al *= np.clip(1 - np.abs(x - (w - 1) / 2) / (w / 2) * 0.15, 0, 1)
    edge = np.clip(1 - np.abs(x - (w - 1) / 2) / (w / 2), 0, 1)
    al *= np.clip(edge / 0.25, 0, 1)
    k = 4.5 - v * 3.5 + (nz2 - 0.5) * 2.2
    out = np.zeros((h, w, 4), np.float32)
    out[..., :3] = pal_idx(EAU, k)
    foam = np.clip(1 - np.abs(y - crest - 2) / 3.5, 0, 1) * (nz2 > 0.35)
    foam = np.maximum(foam, (np.abs(y - crest - 2) < 2) * 1.0)
    out[..., :3] = out[..., :3] * (1 - foam[..., None]) + np.array(ECUME[3], np.float32) * foam[..., None]
    streak = ((np.sin(x * 0.45 + nz * 9) > 0.92) & (v > 0.1) & (v < 0.8))
    out[streak, :3] = EAU[5]
    out[..., 3] = np.clip(al * (0.72 + 0.28 * foam) * 255 + foam * al * 40, 0, 255)
    rnd = np.random.default_rng(53)                       # embruns au-dessus de la crete
    for _ in range(60):
        px, py = rnd.integers(4, w - 4), rnd.integers(0, 14)
        if py < crest[py, px]:
            out[py, px, :3] = ECUME[3]
            out[py, px, 3] = 220
    save(out, 'vague.png')


def ecume():
    """Ecume au sol (128 x 128, translucide) : nappe d'eau sombre aux bords dechires, reseau d'ecume blanche, trous."""
    n = 128
    r, a = polar(n)
    nz = noise(n, n, 4, 61)
    nz2 = noise(n, n, 14, 62, 2)
    edge = 0.8 + 0.12 * (nz - 0.5) * 2
    al = np.clip((edge - r) / 0.1, 0, 1)
    out = np.zeros((n, n, 4), np.float32)
    lace = np.clip(1 - np.abs(nz2 - 0.5) / 0.06, 0, 1)
    out[..., :3] = pal_idx(EAU, 2.5 + nz * 2)
    out[..., :3] = out[..., :3] * (1 - lace[..., None]) + np.array(ECUME[2], np.float32) * lace[..., None]
    out[..., 3] = al * (120 + 120 * lace)
    save(out, 'ecume.png')


def flaque_eau():
    """Flaque d'eau de mer (128 x 128, translucide) : nappe sombre luisante, liseré d'ecume, algues et balanes tombees."""
    n = 128
    r, a = polar(n)
    nz = noise(n, n, 4, 71)
    nz2 = noise(n, n, 12, 72, 2)
    edge = 0.74 + 0.12 * (nz - 0.5) * 2 + 0.05 * np.sin(a * 6 + nz * 5)
    al = np.clip((edge - r) / 0.05, 0, 1)
    rim = np.clip(1 - np.abs(edge - 0.03 - r) / 0.04, 0, 1)
    out = np.zeros((n, n, 4), np.float32)
    out[..., :3] = pal_idx(EAU, 1 + nz2 * 2.2 + (1 - r) * 0.8)
    out[..., :3] = out[..., :3] * (1 - rim[..., None] * 0.8) + np.array(ECUME[1], np.float32) * rim[..., None] * 0.8
    rnd = np.random.default_rng(73)
    for _ in range(9):                                    # algues
        ang, rr = rnd.uniform(0, 2 * np.pi), rnd.uniform(0.1, 0.55)
        cx, cy = 63.5 + rr * 64 * np.cos(ang), 63.5 + rr * 64 * np.sin(ang)
        dirn = rnd.uniform(0, 2 * np.pi)
        for t in range(rnd.integers(8, 18)):
            dirn += rnd.uniform(-0.4, 0.4)
            px, py = int(cx + t * np.cos(dirn)), int(cy + t * np.sin(dirn))
            for ox in (0, 1):
                if 0 <= px + ox < n and 0 <= py < n:
                    out[py, px + ox, :3] = ALGUE[3 + (t % 2)]
    for _ in range(14):                                   # reflets
        px, py = rnd.integers(30, 98), rnd.integers(30, 98)
        if r[py, px] < 0.6:
            out[py, px:px + 3, :3] = EAU[5]
    out[..., 3] = al * 225
    save(out, 'flaque_eau.png')


# ---------------------------------------------------------------------------------------------- Crabesque
CARAPACE = [(42, 13, 8), (74, 23, 12), (110, 37, 18), (147, 57, 27), (180, 82, 40), (207, 113, 59), (230, 154, 94)]


def claque():
    """Claquement de pince (64 x 64, additif) : eclair blanc-orange en etoile ecrasee (deux machoires qui se ferment),
    eclats rayonnants."""
    n = 64
    r, a = polar(n)
    v = np.clip(1 - r / 0.42, 0, 1) ** 0.9
    for k in range(10):
        ang = k * np.pi / 5 + 0.2 * np.sin(k * 3)
        d = np.abs(np.angle(np.exp(1j * (a - ang))))
        ray = np.clip(1 - d / (0.16 * (1 - r) + 0.02), 0, 1) * np.clip(1 - r / (0.7 + 0.25 * (k % 3) / 2), 0, 1)
        v = np.maximum(v, ray * (1.0 if k % 2 else 0.75))
    flat = np.clip(1 - np.abs(np.sin(a)) * r / 0.18, 0, 1) * np.clip(1 - r / 0.95, 0, 1)   # barre horizontale : les machoires
    v = np.maximum(v, flat * 0.8)
    out = np.zeros((n, n, 4), np.float32)
    pal = [(150, 60, 20), (220, 120, 50), (255, 190, 120), (255, 235, 200), (255, 255, 245)]
    out[..., :3] = pal_idx(pal, v * 4.6)
    out[..., 3] = np.clip(v * 1.3, 0, 1) * 255
    save_add(out, 'claque.png')


def tourbillon():
    """Tourbillon d'ecume (128 x 128, translucide) : deux bras de spirale d'ecume blanche sur une nappe d'eau, centre vide."""
    n = 128
    r, a = polar(n)
    nz = noise(n, n, 10, 81, 2)
    arm = np.zeros_like(r)
    for k in range(3):
        ph = (a + k * 2 * np.pi / 3 + r * 5.5) % (2 * np.pi)
        arm = np.maximum(arm, np.clip(1 - np.abs(ph - np.pi) / (0.55 + 0.3 * nz), 0, 1))
    ring = np.clip((r - 0.28) / 0.1, 0, 1) * np.clip((0.95 - r) / 0.15, 0, 1)
    out = np.zeros((n, n, 4), np.float32)
    k = 2 + arm * 4.2
    out[..., :3] = pal_idx(EAU, k)
    out[..., :3] = np.where((arm > 0.75)[..., None], np.array(ECUME[3], np.float32), out[..., :3])
    out[..., 3] = ring * (90 + 160 * arm)
    save(out, 'tourbillon.png')


def bulle():
    """Bulle d'ecume (64 x 64, translucide) : sphere presque transparente, liseré irise, reflet blanc en croissant."""
    n = 64
    r, a = polar(n)
    out = np.zeros((n, n, 4), np.float32)
    rim = np.clip(1 - np.abs(r - 0.82) / 0.1, 0, 1)
    inside = r < 0.9
    hue = (a / (2 * np.pi) + 0.5)
    irid = np.stack([150 + 90 * np.sin(hue * 6.28), 200 + 50 * np.sin(hue * 6.28 + 2), 230 + 25 * np.sin(hue * 6.28 + 4)], -1)
    out[..., :3] = np.where(inside[..., None], irid, 0)
    al = np.where(inside, 40 + 200 * rim ** 1.5, 0)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    hl = np.clip(1 - np.hypot((x - 22) / 9, (y - 20) / 5), 0, 1)
    out[..., :3] = out[..., :3] * (1 - hl[..., None]) + 255 * hl[..., None]
    out[..., 3] = np.maximum(al, hl * 250)
    save(out, 'bulle.png')


# ---------------------------------------------------------------------------------------------- Mortier
FEU = [(90, 29, 6), (163, 65, 14), (224, 122, 30), (255, 179, 71), (255, 227, 154), (255, 250, 230)]
SUIE = [(14, 12, 11), (28, 25, 23), (46, 42, 39), (68, 63, 58), (95, 89, 82), (126, 119, 110)]


def bombe():
    """Bombe de mortier (32 x 32, translucide) : boule de fonte noire, reflet, bouchon de bronze et meche courte."""
    n = 32
    out = np.zeros((n, n, 4), np.float32)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    d = np.hypot(x - 15.5, y - 17.5)
    ball = d < 11
    shade = np.clip(1 - np.hypot(x - 11, y - 12) / 16, 0, 1)
    out[ball, :3] = pal_idx(FER, shade * 5.5)[ball]
    out[ball, 3] = 255
    out[(np.abs(x - 15.5) < 3) & (y > 4) & (y < 8), :3] = (58, 110, 93)
    out[(np.abs(x - 15.5) < 3) & (y > 4) & (y < 8), 3] = 255
    for k in range(5):
        out[4 - k // 2, 16 + k, :3] = CORDE[3]
        out[4 - k // 2, 16 + k, 3] = 255
    save(out, 'bombe.png')


def explosion():
    """Explosion (4 images de 64 x 64 en bande, additif) : boule de feu qui gonfle, se dechire en flammeches et s'eteint."""
    n, f = 64, 4
    out = np.zeros((n, n * f, 4), np.float32)
    for k in range(f):
        t = (k + 1) / f
        r, a = polar(n)
        nz = noise(n, n, 5, 91 + k, 3)
        edge = (0.45 + 0.45 * t) * (0.75 + 0.35 * nz)
        v = np.clip((edge - r) / 0.25, 0, 1) * (1.15 - t * 0.6)
        holes = np.clip((nz - (0.75 - t * 0.5)) * 3, 0, 1) * t
        v = np.clip(v - holes, 0, 1)
        img = np.zeros((n, n, 4), np.float32)
        img[..., :3] = pal_idx(FEU, v * 5.4 - t * 0.8)
        img[..., 3] = np.clip(v * 1.3, 0, 1) * 255
        out[:, k * n:(k + 1) * n] = img
    save_add(out, 'explosion.png')


def fumee_poudre():
    """Fumee de poudre (4 images de 64 x 64, translucide) : volutes grises epaisses aux bords effiloches."""
    n, f = 64, 4
    out = np.zeros((n, n * f, 4), np.float32)
    for k in range(f):
        r, a = polar(n)
        nz = noise(n, n, 4, 101 + k, 3)
        edge = 0.72 + 0.25 * (nz - 0.5) * 2
        al = np.clip((edge - r) / 0.25, 0, 1) * (0.55 + 0.45 * nz)
        img = np.zeros((n, n, 4), np.float32)
        img[..., :3] = pal_idx(SUIE, 2 + nz * 3.5)
        img[..., 3] = al * 230
        out[:, k * n:(k + 1) * n] = img
    save(out, 'fumee_poudre.png')


def brulure():
    """Brulure au sol (128 x 128, translucide) : etoile de suie rayonnante, braises au centre."""
    n = 128
    r, a = polar(n)
    nz = noise(n, n, 6, 111, 3)
    rays = 0.5 + 0.5 * np.sin(a * 9 + nz * 6)
    edge = 0.45 + 0.4 * rays * (0.6 + 0.4 * nz)
    al = np.clip((edge - r) / 0.2, 0, 1)
    out = np.zeros((n, n, 4), np.float32)
    out[..., :3] = pal_idx(SUIE, nz * 2.5 + r * 2)
    out[..., 3] = al * 215
    rnd = np.random.default_rng(113)
    for _ in range(30):
        ang, rr = rnd.uniform(0, 2 * np.pi), rnd.uniform(0, 0.35)
        px, py = int(63.5 + rr * 64 * np.cos(ang)), int(63.5 + rr * 64 * np.sin(ang))
        out[py, px, :3] = FEU[rnd.integers(2, 5)]
        out[py, px, 3] = 255
    save(out, 'brulure.png')


def cible():
    """Annonce d'impact (128 x 128, additif) : cercle double, quatre crans de visee, centre en croix."""
    n = 128
    r, a = polar(n)
    v = np.clip(1 - np.abs(r - 0.9) / 0.05, 0, 1) + 0.5 * np.clip(1 - np.abs(r - 0.78) / 0.025, 0, 1)
    ticks = (np.abs(np.angle(np.exp(1j * (a * 4)))) < 0.18) & (r > 0.55) & (r < 0.75)
    v = np.maximum(v, ticks * 0.9)
    cross = ((np.abs(np.sin(a * 2)) * r < 0.02) & (r < 0.18)) * 0.8
    v = np.maximum(v, cross)
    v = np.maximum(v, np.clip(1 - r / 0.95, 0, 1) ** 2 * 0.18)
    out = np.zeros((n, n, 4), np.float32)
    out[..., :3] = pal_idx(FEU, 2 + v * 3)
    out[..., 3] = np.clip(v, 0, 1) * 255
    save_add(out, 'cible.png')


# ---------------------------------------------------------------------------------------------- Goelande
def _seg_dist(x, y, a, b):
    ax, ay = a
    bx, by = b
    vx, vy = bx - ax, by - ay
    t = np.clip(((x - ax) * vx + (y - ay) * vy) / max(vx * vx + vy * vy, 1e-6), 0, 1)
    return np.hypot(x - ax - vx * t, y - ay - vy * t), t


def volute():
    """Volute de brume (64 x 64, additif) : nappe douce aux bords effiloches, enroulee sur elle-meme."""
    n = 64
    r, a = polar(n)
    nz = noise(n, n, 4, 141, 3)
    curl = 0.5 + 0.5 * np.sin(a * 2 + r * 7 + nz * 4)
    v = np.clip(1 - r / (0.6 + 0.35 * nz), 0, 1) ** 0.9 * (0.6 + 0.4 * curl)
    out = np.zeros((n, n, 4), np.float32)
    out[..., :3] = pal_idx(BRUME, 2.0 + v * 2.9)
    out[..., 3] = np.clip(v * 1.5, 0, 1) * 255
    save_add(out, 'volute.png')


def griffes():
    """Griffures (64 x 64, additif) : trois entailles paralleles en biais, effilees aux deux bouts, coeur blanc."""
    n = 64
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    v = np.zeros((n, n), np.float32)
    for k, off in enumerate((-13, 0, 13)):
        d, t = _seg_dist(x, y, (14 + off, 52 + off * 0.2), (46 + off, 10 + off * 0.2))
        w = 3.2 * np.clip(np.sin(np.clip(t, 0, 1) * np.pi), 0, 1) ** 0.8 + 0.2
        v = np.maximum(v, np.clip(1 - d / w, 0, 1) ** 0.8 * (0.85 + 0.15 * (k == 1)))
    out = np.zeros((n, n, 4), np.float32)
    out[..., :3] = pal_idx(BRUME, 2 + v * 2.9)
    out[..., 3] = np.clip(v * 1.4, 0, 1) * 255
    save_add(out, 'griffes.png')


def mouette():
    """Mouette spectrale (4 images de 64 x 64 en bande, additif) : silhouette vue de face, ailes en M qui battent (haut, a
    plat, bas, remontee), corps fusele, coeur clair et halo de brume, filets qui trainent sous elle."""
    n, f = 64, 4
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    nz = noise(n, n, 5, 151, 2)
    poses = [(14, 20), (5, -3), (-6, -14), (6, 6)]                            # (hauteur du poignet, hauteur du bout)
    out = np.zeros((n, n * f, 4), np.float32)
    for k, (hw, ht) in enumerate(poses):
        v = np.zeros((n, n), np.float32)
        body = np.clip(1 - np.hypot((x - 31.5) / 3.6, (y - 33) / 8.5), 0, 1)
        head = np.clip(1 - np.hypot((x - 31.5) / 3.0, (y - 24) / 3.0), 0, 1)
        v = np.maximum(v, np.maximum(body, head) ** 0.6)
        for sx in (-1, 1):
            sh, wr, tp = (31.5 + sx * 2, 31), (31.5 + sx * 13, 31 - hw), (31.5 + sx * 29, 31 - ht)
            d1, t1 = _seg_dist(x, y, sh, wr)
            d2, t2 = _seg_dist(x, y, wr, tp)
            w1, w2 = 4.2 - 1.0 * t1, 3.2 * (1 - t2) ** 0.8 + 0.5
            wing = np.maximum(np.clip(1 - d1 / w1, 0, 1), np.clip(1 - d2 / w2, 0, 1))
            v = np.maximum(v, wing ** 0.7)
        tail = np.clip(1 - np.abs(x - 31.5 - np.sin(y * 0.4 + k) * 1.5) / (2.2 * np.clip((60 - y) / 20, 0, 1) + 0.01), 0, 1) * (y > 38)
        v = np.maximum(v, tail * 0.55 * np.clip((62 - y) / 24, 0, 1))
        halo = np.clip(v * 1.0, 0, 1)
        g = (halo * (0.75 + 0.25 * nz))
        img = np.zeros((n, n, 4), np.float32)
        img[..., :3] = pal_idx(BRUME, 1.2 + g * 3.7)
        img[..., 3] = np.clip(g * 1.25, 0, 1) * 255
        eye = (np.hypot(x - 30, y - 23.5) < 0.9) | (np.hypot(x - 33, y - 23.5) < 0.9)
        img[eye, :3] = (255, 255, 255)
        out[:, k * n:(k + 1) * n] = img
    save_add(out, 'mouette.png')


def plume():
    """Plume (32 x 32, translucide) : rachis en biais, vexille blanc bleui au bout gris, barbes ebouriffees."""
    n = 32
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    d, t = _seg_dist(x, y, (6, 27), (26, 4))
    w = 4.6 * np.clip(np.sin(np.clip(t * 1.05, 0, 1) * np.pi), 0, 1) ** 0.7
    rnd = np.random.default_rng(161)
    barbs = 0.5 + 0.5 * np.sin(t * 60 + rnd.uniform(0, 1))
    m = (d < w * (0.86 + 0.14 * barbs)) & (t > 0.08)
    out = np.zeros((n, n, 4), np.float32)
    col = np.where((t > 0.78)[..., None], np.array((120, 140, 150), np.float32), np.array((226, 238, 242), np.float32))
    col = col - (d / np.maximum(w, 0.1))[..., None] * 40
    out[..., :3] = col
    out[..., 3] = m * 235
    shaft = (d < 0.7) & (t > 0.02)
    out[shaft, :3] = (200, 210, 214)
    out[shaft, 3] = 255
    save(out, 'plume.png')


def onde_cri():
    """Onde du cri (128 x 128, additif) : trois anneaux concentriques ondules, le plus large le plus pale."""
    n = 128
    r, a = polar(n)
    v = np.zeros_like(r)
    for k, (rad, wd, amp) in enumerate(((0.9, 0.05, 0.55), (0.7, 0.04, 0.8), (0.5, 0.035, 1.0))):
        rr = rad + 0.025 * np.sin(a * (9 + k * 2) + k)
        v = np.maximum(v, np.clip(1 - np.abs(r - rr) / wd, 0, 1) * amp)
    out = np.zeros((n, n, 4), np.float32)
    out[..., :3] = pal_idx(BRUME, 1.5 + v * 3.4)
    out[..., 3] = np.clip(v, 0, 1) * 255
    save_add(out, 'onde_cri.png')


def vent():
    """Filets de vent (128 x 32, additif) : traits fins un peu courbes, effiles aux deux bouts, d'intensites inegales."""
    w, h = 128, 32
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u = x / (w - 1)
    rnd = np.random.default_rng(171)
    v = np.zeros((h, w), np.float32)
    for k in range(7):
        yy, l0, ln, amp = rnd.uniform(5, 27), rnd.uniform(0.0, 0.35), rnd.uniform(0.45, 0.65), rnd.uniform(0.5, 1.0)
        bend = rnd.uniform(-4, 4)
        cy = yy + bend * (u - 0.5) ** 2 * 4
        env = np.sin(np.clip((u - l0) / ln, 0, 1) * np.pi)
        v = np.maximum(v, np.clip(1 - np.abs(y - cy) / (0.6 + 0.9 * env), 0, 1) * env * amp)
    out = np.zeros((h, w, 4), np.float32)
    out[..., :3] = pal_idx(BRUME, 2 + v * 2.9)
    out[..., 3] = np.clip(v * 1.2, 0, 1) * 255
    save_add(out, 'vent.png')


# ---------------------------------------------------------------------------------------------- Brumelin
LINCEUL = [(29, 37, 41), (44, 55, 60), (63, 77, 83), (86, 102, 108), (112, 129, 135), (142, 159, 164), (180, 195, 198)]


def griffes_arc():
    """Taillade (128 x 32, additif) : trois entailles paralleles le long de l'arc (u), effilees aux deux bouts."""
    w, h = 128, 32
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u = x / (w - 1)
    v = np.zeros((h, w), np.float32)
    for k, yy in enumerate((7, 16, 25)):
        env = np.clip(np.sin(np.clip((u - 0.04 * k) / 0.9, 0, 1) * np.pi), 0, 1) ** 0.8
        v = np.maximum(v, np.clip(1 - np.abs(y - yy) / (0.6 + 2.6 * env), 0, 1) * env * (1.0 if k == 1 else 0.8))
    out = np.zeros((h, w, 4), np.float32)
    out[..., :3] = pal_idx(BRUME, 2 + v * 2.9)
    out[..., 3] = np.clip(v * 1.4, 0, 1) * 255
    save_add(out, 'griffes_arc.png')


def lambeau():
    """Lambeaux de linceul (4 images de 32 x 32 en bande, translucide) : morceaux de toile dechires aux bords effiloches."""
    n, f = 32, 4
    out = np.zeros((n, n * f, 4), np.float32)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    for k in range(f):
        nz = noise(n, n, 5, 191 + k, 3)
        rr = np.random.default_rng(201 + k)
        ax, ay, ang = rr.uniform(8, 12), rr.uniform(5, 9), rr.uniform(0, np.pi)
        xr = (x - 15.5) * np.cos(ang) + (y - 15.5) * np.sin(ang)
        yr = -(x - 15.5) * np.sin(ang) + (y - 15.5) * np.cos(ang)
        m = (np.hypot(xr / ax, yr / ay) + (nz - 0.5) * 0.7) < 1.0
        img = np.zeros((n, n, 4), np.float32)
        img[..., :3] = pal_idx(LINCEUL, 2 + nz * 3 + 0.6 * np.sin(xr * 0.9))
        img[..., 3] = m * 240
        out[:, k * n:(k + 1) * n] = img
    save(out, 'lambeau.png')


def brouillard_sol():
    """Banc de brouillard au sol (256 x 256, translucide) : nappe laiteuse en volutes, bord tres doux, quelques trouees."""
    n = 256
    r, a = polar(n)
    nz = noise(n, n, 6, 211, 4)
    nz2 = noise(n, n, 14, 223, 3)
    v = np.clip(1 - r / (0.7 + 0.25 * nz), 0, 1) ** 0.8 * (0.55 + 0.45 * nz2)
    out = np.zeros((n, n, 4), np.float32)
    out[..., :3] = pal_idx(BRUME, 1.6 + v * 2.6) * 0.55 + np.array((200, 214, 220), np.float32) * 0.45
    out[..., 3] = np.clip(v * 1.1, 0, 1) * 215
    save(out, 'brouillard_sol.png')


def oeufs():
    mark = [(x, 2, (126, 53, 37)) for x in range(4, 12)] + [(x, 1, (126, 53, 37)) for x in range(6, 10)]
    mark += [(6, 6, (150, 210, 234)), (9, 6, (30, 40, 40)), (10, 6, (194, 191, 172)), (10, 5, (194, 191, 172))]
    mark += [(x, 9, (46, 61, 82)) for x in range(4, 12)] + [(x, 11, (46, 61, 82)) for x in range(4, 12)]
    mark += [(13, y, (65, 45, 30)) for y in range(3, 14)] + [(13, 2, (143, 81, 34)), (13, 1, (176, 109, 51))]
    markc = [(5, 4, (10, 10, 10)), (10, 4, (10, 10, 10)), (5, 3, (147, 57, 27)), (10, 3, (147, 57, 27))]
    markc += [(x, y, (60, 40, 25)) for x in range(3, 13) for y in (9, 12)] + [(x, 10, (90, 85, 80)) for x in range(3, 13)]
    markc += [(12, 6, (207, 113, 59)), (13, 6, (207, 113, 59)), (13, 7, (230, 154, 94))]
    oeuf('crabesque', [CARAPACE[2], CARAPACE[3], CARAPACE[4], CARAPACE[5]], [(42, 27, 17), (81, 54, 31), (230, 221, 210)], markc)
    markm = [(6, 6, (150, 210, 234)), (9, 6, (150, 210, 234)), (6, 5, (126, 53, 37)), (7, 5, (126, 53, 37)), (8, 5, (126, 53, 37)), (9, 5, (126, 53, 37))]
    markm += [(12, y, (85, 144, 122)) for y in range(2, 7)] + [(11, 2, (85, 144, 122)), (13, 2, (85, 144, 122)), (12, 1, (255, 179, 71))]
    oeuf('mortier', [(31, 58, 71), (47, 84, 101), (68, 116, 133), (98, 151, 166)], [(67, 48, 31), (115, 87, 58), (255, 179, 71)], markm)
    markg = [(x, 4, (201, 168, 67)) for x in range(9, 13)] + [(12, 5, (154, 70, 51)), (7, 4, (150, 210, 234))]
    markg += [(x, y, (14, 19, 23)) for x in range(2, 5) for y in (10, 11)] + [(x, y, (14, 19, 23)) for x in range(12, 15) for y in (10, 11)]
    oeuf('goelande', [(95, 114, 128), (138, 158, 169), (181, 199, 207), (214, 227, 232)], [(60, 78, 90), (83, 104, 117), (201, 168, 67)], markg)
    markb = [(x, y, (8, 10, 12)) for x in range(5, 11) for y in range(4, 9)] + [(6, 6, (150, 210, 234)), (9, 6, (150, 210, 234))]
    markb += [(12, y, (85, 144, 122)) for y in range(9, 13)] + [(11, 12, (85, 144, 122)), (13, 12, (85, 144, 122))]
    oeuf('brumelin', [(44, 55, 60), (63, 77, 83), (86, 102, 108), (112, 129, 135)], [(29, 37, 41), (142, 159, 164), (150, 210, 234)], markb)
    oeuf('noyeur', [(52, 66, 60), (74, 92, 83), (98, 119, 107), (126, 148, 133)], [(34, 47, 64), (61, 78, 102), (154, 70, 51)], mark)


if __name__ == '__main__':
    os.makedirs(D, exist_ok=True)
    estoc()
    gouttes()
    harpon()
    corde()
    vague()
    ecume()
    flaque_eau()
    claque()
    tourbillon()
    bulle()
    bombe()
    explosion()
    fumee_poudre()
    brulure()
    cible()
    volute()
    griffes()
    mouette()
    plume()
    onde_cri()
    vent()
    griffes_arc()
    lambeau()
    brouillard_sol()
    oeufs()
    print('textures galion_vfx ecrites')
