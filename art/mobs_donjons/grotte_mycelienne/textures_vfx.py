#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets des mobs de la Grotte Mycelienne (textures/entity/grotte_vfx/) et leurs oeufs d'apparition.
Additives (lueurs, spores, ondes) : couleur pre-multipliee par l'opacite ; translucides (terre, champignons) : couleur pleine.
Usage : python art/mobs_donjons/grotte_mycelienne/textures_vfx.py"""
import os
import sys

import numpy as np
from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, '..', '..', 'boss_donjons'))
from textures_commun import oeuf  # noqa: E402

ASSETS = os.path.join(ICI, '..', '..', '..', 'src', 'main', 'resources', 'assets', 'mmorpg')
D = os.path.join(ASSETS, 'textures', 'entity', 'grotte_vfx')
BIOLUM = [(19, 46, 12), (37, 90, 20), (63, 138, 30), (106, 187, 44), (162, 228, 78), (220, 255, 154)]
LAMELLE = [(20, 8, 31), (39, 17, 56), (62, 27, 88), (90, 40, 124), (124, 58, 164), (168, 95, 208), (212, 154, 240)]
CHAPEAU = [(8, 14, 24), (15, 29, 46), (21, 45, 68), (26, 68, 88), (31, 94, 106), (42, 124, 128), (69, 164, 154), (124, 207, 184)]
PIED = [(35, 29, 26), (62, 52, 44), (94, 80, 66), (130, 114, 96), (168, 152, 126), (203, 190, 162), (232, 223, 200)]
TERRE = [(18, 12, 8), (31, 21, 14), (47, 33, 22), (64, 46, 31), (84, 64, 44)]
MYCELIUM = [(56, 50, 58), (90, 82, 98), (130, 120, 140), (170, 162, 180), (212, 206, 222), (242, 238, 246)]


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


def fissures_sol():
    """Sol eclate (128 x 128, translucide) : terre retournee, fissures rayonnantes ou luit le mycelium vert, bord doux."""
    n = 128
    r, a = polar(n)
    nz = noise(n, n, 6, 301, 4)
    nz2 = noise(n, n, 16, 307, 2)
    out = np.zeros((n, n, 4), np.float32)
    rough = np.clip(1 - r / (0.62 + 0.2 * nz), 0, 1)
    out[..., :3] = pal_idx(TERRE, 1.2 + nz2 * 3.2)
    out[..., 3] = np.clip(rough * 2.2, 0, 1) * 235
    rnd = np.random.default_rng(311)
    crack = np.zeros((n, n), np.float32)
    for k in range(11):                                         # fissures en zigzag depuis le centre
        ang = k / 11 * 2 * np.pi + rnd.uniform(-0.2, 0.2)
        L = rnd.uniform(0.55, 0.95)
        px, py = (n - 1) / 2 + np.cos(ang) * 7, (n - 1) / 2 + np.sin(ang) * 7
        steps = 40
        for s in range(steps):
            ang += rnd.uniform(-0.35, 0.35)
            nx, ny = px + np.cos(ang) * L * n / 2 / steps, py + np.sin(ang) * L * n / 2 / steps
            yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
            dd = np.hypot(xx - nx, yy - ny)
            crack = np.maximum(crack, np.clip(0.8 * (1 - s / steps) + 0.55 - dd, 0, 1))
            px, py = nx, ny
    glow = crack * (1 - r * 0.6)
    out[..., :3] = out[..., :3] * (1 - glow[..., None]) + pal_idx(BIOLUM, 2.0 + glow * 3.6) * glow[..., None]
    out[..., 3] = np.maximum(out[..., 3], glow * 255 * (r < 0.98))
    save(out, 'fissures_sol.png')


def fissures_lueur():
    """Lueur des fissures (128 x 128, additif) : meme reseau que fissures_sol, seulement la lumiere, pour pulser par-dessus."""
    n = 128
    r, a = polar(n)
    rnd = np.random.default_rng(311)
    crack = np.zeros((n, n), np.float32)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    for k in range(11):
        ang = k / 11 * 2 * np.pi + rnd.uniform(-0.2, 0.2)
        L = rnd.uniform(0.55, 0.95)
        px, py = (n - 1) / 2 + np.cos(ang) * 7, (n - 1) / 2 + np.sin(ang) * 7
        steps = 40
        for s in range(steps):
            ang += rnd.uniform(-0.35, 0.35)
            nx, ny = px + np.cos(ang) * L * n / 2 / steps, py + np.sin(ang) * L * n / 2 / steps
            dd = np.hypot(xx - nx, yy - ny)
            crack = np.maximum(crack, np.clip(1.6 * (1 - s / steps) + 0.9 - dd, 0, 1) * (1 - 0.5 * s / steps))
            px, py = nx, ny
    halo = np.clip(1 - r / 0.35, 0, 1) ** 2 * 0.6
    v = np.clip(np.maximum(crack, halo), 0, 1)
    out = np.zeros((n, n, 4), np.float32)
    out[..., :3] = pal_idx(BIOLUM, 2 + v * 3.9)
    out[..., 3] = v * 255
    save_add(out, 'fissures_lueur.png')


def spores():
    """Nuage de spores (4 images de 64 x 64 en bande, additif) : volute douce vert-jaune semee de points lumineux."""
    n, f = 64, 4
    out = np.zeros((n, n * f, 4), np.float32)
    r, a = polar(n)
    for k in range(f):
        nz = noise(n, n, 4, 321 + k, 4)
        v = np.clip(1 - r / (0.55 + 0.35 * nz), 0, 1) ** 1.6 * (0.45 + 0.55 * nz)
        rnd = np.random.default_rng(331 + k)
        dots = np.zeros((n, n), np.float32)
        yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
        for _ in range(26):
            cx, cy = rnd.normal(31.5, 11), rnd.normal(31.5, 11)
            dots = np.maximum(dots, np.clip(1.4 - np.hypot(xx - cx, yy - cy), 0, 1) * rnd.uniform(0.5, 1))
        v = np.clip(v * 1.1 + dots * (r < 0.9), 0, 1)
        img = np.zeros((n, n, 4), np.float32)
        img[..., :3] = pal_idx(BIOLUM, 1.5 + v * 4.4)
        img[..., 3] = v * 255
        out[:, k * n:(k + 1) * n] = img
    save_add(out, 'spores.png')


def poussiere():
    """Poussiere de terre (4 images de 64 x 64 en bande, translucide) : bouffee brune granuleuse, bord effiloche."""
    n, f = 64, 4
    out = np.zeros((n, n * f, 4), np.float32)
    r, a = polar(n)
    for k in range(f):
        nz = noise(n, n, 5, 341 + k, 4)
        g = noise(n, n, 24, 351 + k, 1)
        v = np.clip(1 - r / (0.5 + 0.4 * nz), 0, 1) ** 1.2 * (0.6 + 0.4 * g)
        img = np.zeros((n, n, 4), np.float32)
        img[..., :3] = pal_idx(TERRE, 1.4 + nz * 2.6) * 0.75 + np.array(PIED[2], np.float32) * 0.25
        img[..., 3] = np.clip(v * 2.2, 0, 1) * 230
        out[:, k * n:(k + 1) * n] = img
    save(out, 'poussiere.png')


def pousses():
    """Champignons qui jaillissent (4 images de 32 x 48 en bande, translucide) : pied pale, chapeau bleu-vert tache de
    vert lumineux, lamelles violettes ; silhouettes variees (large, pointu, double, penche)."""
    w, h, f = 32, 48, 4
    out = np.zeros((h, w * f, 4), np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    shapes = [(15.5, 30, 14, 9, 0.0), (15.5, 24, 9, 11, 0.0), (12.5, 34, 10, 7, -0.15), (17.5, 28, 12, 8, 0.22)]
    for k, (cx, top, rw, rh, lean) in enumerate(shapes):
        img = np.zeros((h, w, 4), np.float32)
        nz = noise(w, h, 4, 361 + k, 2)
        sx = cx + (h - 1 - yy) * lean * 0.2 - (h - 1 - top) * lean * 0.2
        stem_w = 3.2 + 1.8 * ((yy - top) / (h - top + 1e-3)) ** 2
        stem = (np.abs(xx - sx) < stem_w) & (yy > top) & (yy < h)
        img[stem, :3] = pal_idx(PIED, 4.0 + nz[stem] * 2.2 + (xx[stem] < sx[stem]) * 0.8)
        img[stem, 3] = 255
        ccx = cx + lean * 4
        cap = ((xx - ccx) / rw) ** 2 + ((yy - top) / rh) ** 2 < 1.0
        cap &= yy < top + 2
        img[cap, :3] = pal_idx(CHAPEAU, 4.4 + nz[cap] * 2.4 + (top - yy[cap]) / rh * 1.4)
        img[cap, 3] = 255
        gill = (yy >= top) & (yy < top + 2) & (np.abs(xx - ccx) < rw - 0.5)
        img[gill, :3] = LAMELLE[5]
        img[gill, 3] = 255
        rnd = np.random.default_rng(371 + k)
        for _ in range(5):
            px, py = rnd.uniform(ccx - rw * 0.7, ccx + rw * 0.7), rnd.uniform(top - rh * 0.8, top - 1)
            m = (np.hypot(xx - px, yy - py) < 1.3) & cap
            img[m, :3] = BIOLUM[5]
        out[:, k * w:(k + 1) * w] = img
    save(out, 'pousses.png')


def onde_spores():
    """Onde de spores (128 x 128, additif) : anneau vert-jaune au front net, traine diffuse vers l'interieur, points de spores."""
    n = 128
    r, a = polar(n)
    nz = noise(n, n, 8, 381, 3)
    front = np.clip(1 - np.abs(r - 0.86) / 0.08, 0, 1) ** 1.3
    trail = np.clip((r - 0.45) / 0.41, 0, 1) ** 2 * (r < 0.86) * 0.55
    v = np.maximum(front, trail) * (0.65 + 0.35 * nz)
    rnd = np.random.default_rng(383)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    for _ in range(70):
        ang, rr = rnd.uniform(0, 2 * np.pi), rnd.uniform(0.55, 0.92)
        cx, cy = 63.5 + np.cos(ang) * rr * 64, 63.5 + np.sin(ang) * rr * 64
        v = np.maximum(v, np.clip(1.5 - np.hypot(xx - cx, yy - cy), 0, 1) * 0.9)
    v = np.clip(v, 0, 1) * (r < 1.0)
    out = np.zeros((n, n, 4), np.float32)
    out[..., :3] = pal_idx(BIOLUM, 1.8 + v * 4.1)
    out[..., 3] = v * 255
    save_add(out, 'onde_spores.png')


def eclat():
    """Eclat de choc (64 x 64, additif) : etoile a branches inegales, coeur blanc-vert."""
    n = 64
    r, a = polar(n)
    rays = np.zeros_like(r)
    rnd = np.random.default_rng(391)
    for k in range(9):
        ang = rnd.uniform(0, 2 * np.pi)
        L = rnd.uniform(0.5, 1.0)
        da = np.abs(np.angle(np.exp(1j * (a - ang))))
        rays = np.maximum(rays, np.clip(1 - da / (0.09 * (1.2 - r)), 0, 1) * np.clip(1 - r / L, 0, 1))
    core = np.clip(1 - r / 0.32, 0, 1) ** 1.5
    v = np.clip(np.maximum(rays, core), 0, 1)
    out = np.zeros((n, n, 4), np.float32)
    out[..., :3] = pal_idx(BIOLUM, 2.5 + v * 3.4)
    out[..., 3] = v * 255
    save_add(out, 'eclat.png')


def oeufs():
    marks = [(x, 3, (31, 94, 106)) for x in range(4, 12)] + [(x, 2, (42, 124, 128)) for x in range(5, 11)] + [(x, 1, (69, 164, 154)) for x in range(6, 10)]
    marks += [(x, 4, (124, 58, 164)) for x in range(4, 12)] + [(6, 6, (220, 255, 154)), (9, 6, (220, 255, 154)), (6, 2, (220, 255, 154)), (9, 1, (162, 228, 78))]
    marks += [(3, y, (178, 108, 48)) for y in (7, 8)] + [(12, y, (178, 108, 48)) for y in (7, 8)]
    oeuf('sporgeon', [(94, 80, 66), (130, 114, 96), (168, 152, 126), (203, 190, 162)], [(106, 187, 44), (62, 52, 44), (42, 124, 128)], marks)


if __name__ == '__main__':
    os.makedirs(D, exist_ok=True)
    fissures_sol()
    fissures_lueur()
    spores()
    poussiere()
    pousses()
    onde_spores()
    eclat()
    oeufs()
    print('textures grotte_vfx ecrites')
