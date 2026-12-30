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


TRUFFE = [(12, 9, 8), (29, 23, 20), (47, 38, 34), (67, 55, 51), (93, 77, 71), (122, 104, 98)]
DEFENSE = [(90, 74, 54), (127, 108, 82), (163, 144, 116), (196, 179, 148), (222, 209, 180), (241, 233, 212)]
SOIE = [(76, 95, 102), (109, 133, 139), (147, 171, 174), (185, 207, 207), (220, 235, 232), (244, 251, 248)]


def arc_defense():
    """Coup de defenses (128 x 64, additif) : croissant ivoire au bord vif, coeur blanc, effiloche vert vers la traine."""
    w, h = 128, 64
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = 63.5, 70.0
    r = np.hypot(x - cx, y - cy) / 62.0
    ang = np.arctan2(y - cy, x - cx)
    u = np.clip((ang + np.pi * 0.95) / (np.pi * 0.9), 0, 1)                 # 0 = traine (gauche), 1 = tete (droite)
    band = np.clip(1 - np.abs(r - 0.82) / (0.04 + 0.12 * u), 0, 1) ** 1.4
    nz = noise(w, h, 8, 401, 3)
    v = band * np.clip(u * 1.3, 0, 1) * (0.7 + 0.3 * nz) * (y < 62)
    out = np.zeros((h, w, 4), np.float32)
    col = pal_idx(DEFENSE, 2 + v * 3.9) * (0.4 + 0.6 * u[..., None]) + pal_idx(BIOLUM, 2 + v * 3) * (0.6 - 0.6 * u[..., None])
    out[..., :3] = col
    out[..., 3] = np.clip(v * 1.3, 0, 1) * 255
    save_add(out, 'arc_defense.png')


def truffe():
    """Truffe en vol (32 x 32, translucide) : boule noire verruqueuse, reflets bruns, cerne de terre."""
    n = 32
    r, a = polar(n)
    nz = noise(n, n, 6, 411, 2)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    m = r < 0.78 + 0.08 * (nz - 0.5)
    warts = noise(n, n, 10, 413, 1) > 0.55
    shade = np.clip(1.6 - np.hypot(xx - 11, yy - 10) / 10, 0, 2)
    out = np.zeros((n, n, 4), np.float32)
    out[..., :3] = pal_idx(TRUFFE, 1 + shade * 1.5 + warts * 0.9 + nz)
    out[..., 3] = m * 255
    save(out, 'truffe.png')


def puanteur():
    """Nuage puant (4 images de 64 x 64 en bande, translucide) : bouffee brun-vert epaisse, volutes, bord doux."""
    n, f = 64, 4
    out = np.zeros((n, n * f, 4), np.float32)
    r, a = polar(n)
    for k in range(f):
        nz = noise(n, n, 4, 421 + k, 4)
        nz2 = noise(n, n, 10, 431 + k, 2)
        v = np.clip(1 - r / (0.5 + 0.4 * nz), 0, 1) ** 1.1 * (0.55 + 0.45 * nz2)
        img = np.zeros((n, n, 4), np.float32)
        img[..., :3] = pal_idx(BIOLUM, 1.0 + nz * 2.0) * 0.55 + pal_idx(TERRE, 2 + nz2 * 2) * 0.45
        img[..., 3] = np.clip(v * 1.6, 0, 1) * 200
        out[:, k * n:(k + 1) * n] = img
    save(out, 'puanteur.png')


def soie():
    """Soie de mycelium en vol (64 x 16, additif) : aiguille pale a pointe verte (droite), traine qui s'efface (gauche)."""
    w, h = 64, 16
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u = x / (w - 1)
    half = 1.2 + 2.2 * np.sin(np.clip(u, 0, 1) * np.pi * 0.5) * (u < 0.92) + 0.0
    d = np.abs(y - 7.5)
    core = np.clip(1 - d / np.maximum(half * 0.5, 0.3), 0, 1) * (u > 0.45)
    trail = np.clip(1 - d / np.maximum(half, 0.3), 0, 1) * u ** 2 * 0.6
    v = np.clip(np.maximum(core, trail), 0, 1)
    out = np.zeros((h, w, 4), np.float32)
    out[..., :3] = pal_idx(SOIE, 2 + v * 3.9) * (u[..., None] < 0.85) + pal_idx(BIOLUM, 3 + v * 2.9) * (u[..., None] >= 0.85)
    out[..., 3] = v * 255
    save_add(out, 'soie.png')


def mottes():
    """Mottes de terre (4 images de 16 x 16 en bande, translucide) : morceaux de terre et de racines, formes variees."""
    n, f = 16, 4
    out = np.zeros((n, n * f, 4), np.float32)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    for k in range(f):
        rnd = np.random.default_rng(441 + k)
        nz = noise(n, n, 3, 451 + k, 2)
        ax, ay, ang = rnd.uniform(4, 6.5), rnd.uniform(3, 5), rnd.uniform(0, np.pi)
        xr = (xx - 7.5) * np.cos(ang) + (yy - 7.5) * np.sin(ang)
        yr = -(xx - 7.5) * np.sin(ang) + (yy - 7.5) * np.cos(ang)
        m = np.hypot(xr / ax, yr / ay) + (nz - 0.5) * 0.6 < 1
        img = np.zeros((n, n, 4), np.float32)
        img[..., :3] = pal_idx(TERRE, 1 + nz * 3 + (yr < 0) * 0.8)
        img[..., 3] = m * 255
        out[:, k * n:(k + 1) * n] = img
    save(out, 'mottes.png')


PERIDIE = [(77, 67, 53), (115, 102, 79), (154, 139, 109), (191, 176, 142), (220, 208, 174), (238, 230, 204), (250, 246, 230)]
GLEBE = [(26, 31, 10), (47, 56, 18), (74, 88, 28), (107, 125, 39), (147, 168, 53), (196, 217, 90)]


def vesse():
    """Petite vesse (2 images de 32 x 32, translucide) : boule creme perlee, ombre brune dessous, pore au sommet ;
    image 2 = gonflee, la peau tendue et fendue, la glebe qui luit dans les fentes."""
    n = 32
    out = np.zeros((n, n * 2, 4), np.float32)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    for k in range(2):
        cx, cy, rx, ry = 15.5, 17.5 - k, 12.5 + k, 11.5 + k * 1.5
        q = np.hypot((xx - cx) / rx, (yy - cy) / ry)
        nz = noise(n, n, 6, 611 + k, 2)
        perl = noise(n, n, 16, 621 + k, 1)
        shade = np.clip(1.2 - np.hypot(xx - cx + 4, yy - cy + 5) / 13, 0, 1.2)
        img = np.zeros((n, n, 4), np.float32)
        img[..., :3] = pal_idx(PERIDIE, 1.2 + shade * 4.2 + (perl > 0.62) * 0.8 - (perl < 0.3) * 0.6 + nz * 0.5)
        top = np.hypot(xx - cx, yy - (cy - ry + 2.5)) < 1.8
        img[..., :3][top] = np.array(GLEBE[4], np.float32)
        if k == 1:
            crack = (np.abs(noise(n, n, 5, 631, 2) - 0.5) < 0.035) & (q < 0.9)
            img[..., :3][crack] = np.array(GLEBE[5], np.float32)
        img[..., 3] = (q < 1.0) * 255
        out[:, k * n:(k + 1) * n] = img
    save(out, 'vesse.png')


def bouffee():
    """Bouffee de spores (4 images de 64 x 64 en bande, translucide) : nuage creme-olive dense, volutes, coeur plus vert."""
    n, f = 64, 4
    out = np.zeros((n, n * f, 4), np.float32)
    r, a = polar(n)
    for k in range(f):
        nz = noise(n, n, 4, 641 + k, 4)
        nz2 = noise(n, n, 12, 651 + k, 2)
        v = np.clip(1 - r / (0.48 + 0.42 * nz), 0, 1) ** 1.0 * (0.6 + 0.4 * nz2)
        img = np.zeros((n, n, 4), np.float32)
        core = np.clip(1 - r * 1.6, 0, 1)[..., None]
        img[..., :3] = pal_idx(PERIDIE, 2.5 + nz * 3.0) * (1 - core * 0.6) + pal_idx(GLEBE, 2.5 + nz2 * 2.5) * core * 0.6
        img[..., 3] = np.clip(v * 1.8, 0, 1) * 215
        out[:, k * n:(k + 1) * n] = img
    save(out, 'bouffee.png')


FIL = [(42, 36, 48), (67, 59, 76), (101, 91, 112), (138, 128, 150), (176, 168, 186), (214, 208, 222), (240, 236, 244)]


def _line(img, x0, y0, x1, y1, col, a, w=1.0):
    n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
    H, W = img.shape[:2]
    for k in range(n + 1):
        t = k / n
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                xi, yi = int(round(x)) + dx, int(round(y)) + dy
                if 0 <= xi < W and 0 <= yi < H:
                    q = max(0.0, 1.0 - np.hypot(xi - x, yi - y) / (0.5 + w))
                    if q * a > img[yi, xi, 3] / 255.0:
                        img[yi, xi, :3] = col
                        img[yi, xi, 3] = q * a * 255


def toile():
    """Toile au sol (256 x 256, translucide) : rayons et spirale de soie pale un peu irreguliere, gouttes vertes qui luisent,
    centre plus dense ; les fils s'effacent vers le bord."""
    n = 256
    img = np.zeros((n, n, 4), np.float32)
    rnd = np.random.default_rng(701)
    c = (n - 1) / 2
    rays = 14
    angs = [k * 2 * np.pi / rays + rnd.uniform(-0.12, 0.12) for k in range(rays)]
    for a in angs:
        _line(img, c, c, c + np.cos(a) * n * 0.48, c + np.sin(a) * n * 0.48, FIL[5], 0.95, 0.8)
    r = 10.0
    k = 0
    while r < n * 0.46:
        a0, a1 = angs[k % rays], angs[(k + 1) % rays] + (2 * np.pi if (k + 1) % rays == 0 else 0)
        r1 = r + 1.25
        fade = 1.0 - 0.5 * (r / (n * 0.46))
        _line(img, c + np.cos(a0) * r, c + np.sin(a0) * r, c + np.cos(a1) * r1, c + np.sin(a1) * r1, FIL[4] if k % 3 else FIL[6], 0.85 * fade, 0.5)
        r, k = r1, k + 1
    for _ in range(40):                                                            # gouttes de rosee verte
        a, rr = rnd.uniform(0, 2 * np.pi), rnd.uniform(8, n * 0.45)
        x, y = int(c + np.cos(a) * rr), int(c + np.sin(a) * rr)
        img[y - 1:y + 2, x - 1:x + 2, :3] = BIOLUM[4]
        img[y - 1:y + 2, x - 1:x + 2, 3] = 230
        img[y, x, :3] = BIOLUM[5]
    save(img, 'toile.png')


def boule_soie():
    """Boule de soie (32 x 32, translucide) : pelote de fils pales emmeles, coeur vert qui luit."""
    n = 32
    img = np.zeros((n, n, 4), np.float32)
    rnd = np.random.default_rng(711)
    c = (n - 1) / 2
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    q = np.hypot(xx - c, yy - c) / (n * 0.42)
    img[..., :3] = np.array(FIL[4], np.float32)
    img[..., 3] = np.clip(1.2 - q, 0, 1) ** 0.7 * 200
    core = q < 0.35
    img[..., :3][core] = np.array(BIOLUM[4], np.float32)
    for _ in range(26):
        a, b = rnd.uniform(0, 2 * np.pi), rnd.uniform(0, 2 * np.pi)
        r1, r2 = rnd.uniform(4, 13), rnd.uniform(4, 13)
        _line(img, c + np.cos(a) * r1, c + np.sin(a) * r1, c + np.cos(b) * r2, c + np.sin(b) * r2, FIL[rnd.integers(5, 7)], 1.0, 0.3)
    save(img, 'boule_soie.png')


def fil():
    """Fil de mycelium tendu (64 x 8, additif) : ligne fine pale au coeur vert, qui s'amincit aux deux bouts."""
    w, h = 64, 8
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u = x / (w - 1)
    half = 0.6 + 1.6 * np.sin(u * np.pi)
    v = np.clip(1 - np.abs(y - 3.5) / half, 0, 1)
    out = np.zeros((h, w, 4), np.float32)
    out[..., :3] = pal_idx(FIL, 3 + v * 3.9) * 0.6 + pal_idx(BIOLUM, 2 + v * 3.9) * 0.4
    out[..., 3] = v * 255
    save_add(out, 'fil.png')


# ---------------------------------------------------------------------------------------------- Morillon
MORILLE = [(26, 15, 8), (46, 28, 16), (74, 47, 26), (107, 70, 38), (140, 98, 54), (173, 129, 80), (203, 160, 110), (226, 192, 142)]


def rond():
    """Rond de sorciere (256 x 256, additif) : anneau de mycelium lumineux fait de fils entremeles, petites runes en
    pointilles sur le pourtour interieur, voile tres leger vers le centre ; bord exterieur net, interieur qui s'efface."""
    n = 256
    r, a = polar(n)
    nz = noise(n, n, 10, 811, 3)
    fil = noise(n, n, 28, 812, 2)
    band = np.clip(1 - np.abs(r - 0.86) / 0.07, 0, 1) ** 1.6 * (0.55 + 0.6 * nz)
    threads = (np.abs(np.sin(a * 40 + fil * 9 + r * 30)) > 0.93) * np.clip(1 - np.abs(r - 0.84) / 0.13, 0, 1) * 0.9
    runes = np.zeros((n, n), np.float32)
    rnd = np.random.default_rng(813)
    for k in range(24):
        aa = k / 24 * 2 * np.pi + rnd.uniform(-0.03, 0.03)
        for j in range(rnd.integers(2, 5)):
            rr = 0.70 - j * 0.035
            x, y = int((n - 1) / 2 + np.cos(aa) * rr * n / 2), int((n - 1) / 2 + np.sin(aa) * rr * n / 2)
            runes[y - 1:y + 2, x - 1:x + 2] = 0.9
    veil = np.clip(1 - r / 0.82, 0, 1) ** 2 * 0.10 * (0.6 + 0.8 * nz) * (r < 0.82)
    v = np.clip(np.maximum.reduce([band, threads, runes]) + veil, 0, 1) * (r < 0.95)
    out = np.zeros((n, n, 4), np.float32)
    out[..., :3] = pal_idx(BIOLUM, 1.5 + v * 4.2)
    out[..., 3] = np.clip(v * 1.15, 0, 1) * 255
    save_add(out, 'rond.png')


def morilles():
    """Morilles qui sortent de terre (4 images de 32 x 48, translucide) : pied creme epais, chapeau conique brun a
    alveoles sombres et aretes claires ; silhouettes variees (haute, trapue, double, penchee)."""
    w, h, f = 32, 48, 4
    out = np.zeros((h, w * f, 4), np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    shapes = [(15.5, 8, 9, 22, 0.0), (15.5, 16, 10, 16, 0.0), (13.5, 12, 8, 18, -0.12), (17.5, 10, 9, 20, 0.15)]
    for k, (cx, top, rw, ch, lean) in enumerate(shapes):
        img = np.zeros((h, w, 4), np.float32)
        nz = noise(w, h, 4, 821 + k, 2)
        base = top + ch
        sx = cx + (yy - base) * lean
        stem = (np.abs(xx - sx) < 3.6 + 0.6 * (yy - base) / (h - base + 1e-3)) & (yy >= base - 1) & (yy < h)
        img[stem, :3] = pal_idx(PIED, 4.2 + nz[stem] * 2.0 + (xx[stem] < sx[stem]) * 0.8)
        img[stem, 3] = 255
        u = np.clip((yy - top) / ch, 0, 1)
        halfw = 1.5 + (rw - 1.5) * u ** 0.7
        ccx = cx + (yy - base) * lean
        cap = (np.abs(xx - ccx) < halfw) & (yy >= top) & (yy < base + 1)
        vert = np.abs(np.sin((xx - ccx) / np.maximum(halfw, 1) * 4.2 + nz * 2.5)) < 0.3
        horiz = (np.abs(np.sin(yy * 0.75 + (xx - ccx) * 0.35 + nz * 4)) < 0.22)
        ridge = vert | horiz
        val = np.where(ridge, 5.0 + nz * 2.2, 0.6 + nz * 1.4) + (xx < ccx) * 0.6
        img[cap, :3] = pal_idx(MORILLE, val[cap])
        img[cap, 3] = 255
        out[:, k * w:(k + 1) * w] = img
    save(out, 'morilles.png')


def follet():
    """Feu follet de spores (64 x 64, additif) : coeur blanc-vert, halo vert qui palpite en lobes, petites spores autour."""
    n = 64
    r, a = polar(n)
    nz = noise(n, n, 6, 831, 2)
    core = np.clip(1 - r / 0.28, 0, 1) ** 1.5
    halo = np.clip(1 - r / (0.85 + 0.12 * np.sin(a * 5) + 0.1 * nz), 0, 1) ** 1.5 * 0.9
    v = np.clip(core + halo, 0, 1)
    rnd = np.random.default_rng(832)
    for _ in range(14):
        aa, rr = rnd.uniform(0, 2 * np.pi), rnd.uniform(0.45, 0.85)
        x, y = int(31.5 + np.cos(aa) * rr * 32), int(31.5 + np.sin(aa) * rr * 32)
        v[y, x] = max(v[y, x], 0.85)
    out = np.zeros((n, n, 4), np.float32)
    out[..., :3] = pal_idx(BIOLUM, 2 + v * 3.99)
    out[..., 3] = np.clip(v * 1.1, 0, 1) * 255
    save_add(out, 'follet.png')


def oeufs():
    marks = [(x, 3, (31, 94, 106)) for x in range(4, 12)] + [(x, 2, (42, 124, 128)) for x in range(5, 11)] + [(x, 1, (69, 164, 154)) for x in range(6, 10)]
    marks += [(x, 4, (124, 58, 164)) for x in range(4, 12)] + [(6, 6, (220, 255, 154)), (9, 6, (220, 255, 154)), (6, 2, (220, 255, 154)), (9, 1, (162, 228, 78))]
    marks += [(3, y, (178, 108, 48)) for y in (7, 8)] + [(12, y, (178, 108, 48)) for y in (7, 8)]
    markt = [(x, y, (176, 124, 116)) for x in (11, 12, 13) for y in (8, 9)] + [(12, 8, (60, 30, 30)), (10, 6, (162, 228, 78)), (13, 10, (222, 209, 180)),
             (13, 11, (222, 209, 180))] + [(x, 3, (185, 207, 207)) for x in range(3, 10)] + [(x, 2, (162, 228, 78)) for x in range(4, 9, 2)]
    oeuf('truffard', [(33, 23, 18), (52, 38, 28), (77, 58, 42), (104, 82, 60)], [(18, 14, 12), (212, 206, 222), (67, 55, 51)], markt)
    marksp = [(x, y, (238, 230, 204)) for x in range(5, 11) for y in range(2, 9) if (x - 7.5) ** 2 + (y - 5.5) ** 2 < 11] + [(7, 2, (147, 168, 53)),
              (8, 2, (147, 168, 53)), (6, 6, (220, 255, 154)), (9, 6, (220, 255, 154))] + [(x, 11, (170, 162, 180)) for x in (5, 7, 9, 11)] + [(x, 12, (162, 228, 78)) for x in (5, 7, 9, 11)]
    oeuf('sporelin', [(154, 139, 109), (191, 176, 142), (220, 208, 174), (238, 230, 204)], [(107, 125, 39), (115, 102, 79), (196, 217, 90)], marksp)
    markf = [(x, y, (176, 168, 186)) for x in range(4, 12) for y in range(3, 9) if (x - 7.5) ** 2 / 16 + (y - 5.5) ** 2 / 9 < 1] + [(7, 4, (106, 187, 44)), (8, 5, (106, 187, 44)),
             (7, 6, (106, 187, 44))] + [(x, 10, (65, 56, 76)) for x in (3, 5, 10, 12)] + [(x, 11, (65, 56, 76)) for x in (2, 4, 11, 13)] + [(6, 9, (220, 255, 154)), (9, 9, (220, 255, 154))]
    oeuf('filandre', [(67, 59, 76), (101, 91, 112), (138, 128, 150), (176, 168, 186)], [(31, 25, 38), (162, 228, 78), (124, 58, 164)], markf)
    markm = [(x, y, (173, 129, 80)) for x in range(5, 11) for y in range(1, 8) if abs(x - 7.5) < 0.6 + y * 0.45] + [(6, 3, (46, 28, 16)), (8, 4, (46, 28, 16)),
             (7, 6, (46, 28, 16)), (9, 6, (46, 28, 16))] + [(6, 9, (220, 255, 154)), (9, 9, (220, 255, 154))] + [(12, y, (104, 77, 48)) for y in range(4, 14)] + [(12, 3, (162, 228, 78))]
    oeuf('morillon', [(35, 27, 17), (53, 42, 27), (74, 59, 39), (95, 76, 51)], [(72, 106, 48), (173, 129, 80), (20, 13, 26)], markm)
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
    arc_defense()
    truffe()
    puanteur()
    soie()
    mottes()
    vesse()
    bouffee()
    toile()
    boule_soie()
    fil()
    rond()
    morilles()
    follet()
    oeufs()
    print('textures grotte_vfx ecrites')
