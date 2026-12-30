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


RONCE = [(58, 20, 22), (88, 32, 30), (120, 46, 38), (152, 64, 48), (184, 88, 62), (214, 120, 84)]
SEVE = [(20, 60, 10), (50, 110, 20), (100, 170, 40), (160, 220, 80), (210, 250, 150), (245, 255, 220)]


def _stroke(img, pts, w0, w1, cols, thorns, rnd, leaf=0):
    """Tige epaisse le long de pts (polyligne), largeur w0 -> w1, epines claires sur les flancs, feuilles eventuelles."""
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    n = len(pts) - 1
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        dx, dy = x1 - x0, y1 - y0
        L = max(1e-3, np.hypot(dx, dy))
        t = np.clip(((xx - x0) * dx + (yy - y0) * dy) / (L * L), 0, 1)
        d = np.hypot(xx - (x0 + t * dx), yy - (y0 + t * dy))
        ww = w0 + (w1 - w0) * (i + t) / n
        m = d < ww
        side = ((xx - x0) * dy - (yy - y0) * dx) / L
        shade = 2.4 + np.clip(side / np.maximum(ww, 0.5), -1, 1) * 1.6
        img[m, :3] = pal_idx(cols, shade[m])
        img[m, 3] = 255
        if thorns and rnd.random() < 0.8:
            sgn = 1 if rnd.random() < 0.5 else -1
            px, py = x0 + dx * 0.5, y0 + dy * 0.5
            nx, ny = -dy / L * sgn, dx / L * sgn
            wd = w0 + (w1 - w0) * (i + 0.5) / n
            for k in range(4):
                qx, qy = int(round(px + nx * (wd + k * 0.8) - dx / L * k * 0.5)), int(round(py + ny * (wd + k * 0.8) - dy / L * k * 0.5))
                if 0 <= qx < w and 0 <= qy < h:
                    img[qy, qx, :3] = (226, 206, 170) if k > 1 else cols[-1]
                    img[qy, qx, 3] = 255
        if leaf and i % leaf == leaf - 1:
            ang = np.arctan2(dy, dx) + (0.9 if i % 2 else -0.9)
            _leaf(img, x1 + np.cos(ang) * 3, y1 + np.sin(ang) * 3, ang, 3.5, 2.0, FEUILLE, rnd)


def _curl(x0, y0, h, lean, curl, steps=10):
    """Polyligne d'une ronce qui monte de (x0, y0) puis s'enroule en crosse au sommet."""
    pts, a = [], -np.pi / 2 + lean
    x, y = x0, y0
    seg = h / steps
    for i in range(steps + 1):
        pts.append((x, y))
        a += curl * (i / steps) ** 2
        x += np.cos(a) * seg
        y += np.sin(a) * seg
    return pts


def ronces():
    """Ronces qui jaillissent (4 images de 32 x 64 en bande, translucide) : deux ou trois tiges epineuses qui montent du
    sol et se recourbent en crosse, quelques feuilles, une mure ; motte de terre au pied."""
    w, h, f = 32, 64, 4
    out = np.zeros((h, w * f, 4), np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    for k in range(f):
        rnd = np.random.default_rng(1001 + k)
        img = np.zeros((h, w, 4), np.float32)
        for j in range(2 + (k % 2)):
            x0 = 10 + j * 6 + rnd.uniform(-2, 2)
            pts = _curl(x0, 62, rnd.uniform(58, 72), rnd.uniform(-0.25, 0.25), rnd.choice((-1, 1)) * rnd.uniform(0.45, 0.8), steps=12)
            pts = [(min(w - 2.5, max(2.5, px)), max(2.5, py)) for px, py in pts]
            _stroke(img, pts, 2.6, 1.0, RONCE, True, rnd, leaf=3)
        if k % 2 == 0:
            sy, sx = np.nonzero(img[..., 3] > 0)
            i = rnd.integers(len(sy))
            for dy in range(-1, 2):
                for dx in range(-1, 2):
                    y0, x0 = sy[i] + dy, sx[i] + dx
                    if 0 <= y0 < h and 0 <= x0 < w:
                        img[y0, x0, :3] = (44, 16, 58) if (dx + dy) % 2 else (96, 50, 120)
                        img[y0, x0, 3] = 255
        nz = noise(w, h, 8, 1011 + k, 2)
        base = (yy >= 58) & (np.abs(xx - 15.5) < 13 - (yy - 58) * 0.8) & (nz > 0.3)
        img[base, :3] = pal_idx(TERRE, 1 + nz[base] * 3)
        img[base, 3] = 255
        out[:, k * w:(k + 1) * w] = img
    save(out, 'ronces.png')


def epine():
    """Epine lancee (64 x 16, translucide) : grosse epine courbe rouge-brun, pointe ivoire a droite, brin vert a la base."""
    w, h = 64, 16
    img = np.zeros((h, w, 4), np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = xx / (w - 1)
    centre = 8 + 2.5 * np.sin(u * np.pi * 0.9) - 1.5
    half = 5.5 * (1 - u) ** 0.8 + 0.4
    m = np.abs(yy - centre) < half
    shade = 1.6 + (centre - yy) / np.maximum(half, 0.5) * 1.5 + u * 1.5
    img[m, :3] = pal_idx(RONCE, shade[m])
    tip = m & (u > 0.72)
    img[tip, :3] = pal_idx([(150, 120, 90), (196, 170, 130), (232, 214, 180), (250, 240, 220)], ((u[tip] - 0.72) / 0.28 * 3.2))
    img[m, 3] = 255
    rnd = np.random.default_rng(1021)
    _leaf(img, 6, 4, -0.6, 5, 2.6, FEUILLE, rnd)
    save(img, 'epine.png')


def fouet():
    """Claquement du fouet (128 x 32, additif) : trait de seve vif, stries vertes qui s'effilochent vers la gauche."""
    w, h = 128, 32
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u = x / (w - 1)
    nz = noise(w, h, 10, 1031, 3)
    core = np.clip(1 - np.abs(y - 15.5) / (1.4 + 5 * u), 0, 1) ** 1.6
    streak = np.clip((noise(w, h, 3, 1041, 1) * 0 + np.sin(y * 1.7 + nz * 5) - 0.3) / 0.7, 0, 1) * np.clip(1 - np.abs(y - 15.5) / 14, 0, 1)
    v = np.clip(core * (0.5 + 0.5 * u) + streak * 0.45 * (1 - u) * nz, 0, 1) * np.clip(u * 3, 0, 1)
    out = np.zeros((h, w, 4), np.float32)
    out[..., :3] = pal_idx(SEVE, 1.4 + v * 4.6)
    out[..., 3] = np.clip(v * 1.2, 0, 1) * 255
    save_add(out, 'fouet.png')


def entrave():
    """Fourre de l'entrave (256 x 256, translucide) : couronne de ronces enchevetrees au sol, centre degage, mures."""
    n = 256
    img = np.zeros((n, n, 4), np.float32)
    rnd = np.random.default_rng(1051)
    for k in range(22):
        a0 = k / 22 * 2 * np.pi + rnd.uniform(-0.15, 0.15)
        r0 = rnd.uniform(0.6, 0.86) * n / 2
        pts = []
        for i in range(14):
            a = a0 + i * 0.09 * (1 if k % 2 else -1)
            r = r0 + 10 * np.sin(i * 0.7 + k)
            pts.append((n / 2 + np.cos(a) * r, n / 2 + np.sin(a) * r))
        _stroke(img, pts, 4.5, 2.0, RONCE, True, rnd, leaf=4)
    sy, sx = np.nonzero(img[..., 3] > 0)
    for _ in range(14):
        i = rnd.integers(len(sy))
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if dx * dx + dy * dy <= 5:
                    y0, x0 = sy[i] + dy, sx[i] + dx
                    img[y0, x0, :3] = (40, 14, 54) if (dx + dy) % 2 else (100, 52, 128)
                    img[y0, x0, 3] = 255
    save(img, 'entrave.png')


TURQ = [(10, 60, 64), (22, 110, 112), (42, 168, 168), (90, 212, 200), (168, 244, 232), (236, 255, 252)]


def lame():
    """Eclat d'aile-lame (4 images de 32 x 32 en bande, translucide) : fragment d'aile triangulaire, cellules acier pale
    irise, nervures sombres, bord affute blanc, pointe turquoise."""
    n, f = 32, 4
    out = np.zeros((n, n * f, 4), np.float32)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    for k in range(f):
        rnd = np.random.default_rng(1101 + k)
        a = rnd.uniform(0, np.pi)
        u = (xx - 15.5) * np.cos(a) + (yy - 15.5) * np.sin(a)
        v = -(xx - 15.5) * np.sin(a) + (yy - 15.5) * np.cos(a)
        L = 13.5
        half = np.clip((L - u) / (2 * L), 0, 1) * rnd.uniform(9.0, 12.0)
        m = (np.abs(u) < L) & (v > -half * 0.3) & (v < half)
        img = np.zeros((n, n, 4), np.float32)
        cells = ((np.floor((u + 20) / 4) + (v > half * 0.45)) % 3).astype(int)
        base = np.array([(150, 200, 210), (176, 214, 222), (140, 196, 186)], np.float32)[cells]
        img[..., :3] = base
        vein = (np.abs(((u + 20) % 4) - 2) < 0.5) | (np.abs(v - half * 0.45) < 0.5)
        img[vein, :3] = (70, 96, 104)
        edge = m & (v < -half * 0.3 + 1.3)
        img[edge, :3] = (240, 252, 252)
        tip = m & (u > L - 4)
        img[tip, :3] = pal_idx(TURQ, 3 + (u[tip] - (L - 4)) / 4 * 2)
        img[m, 3] = 255
        img[~m] = 0
        out[:, k * n:(k + 1) * n] = img
    save(out, 'lame.png')


def sillage():
    """Sillage des ailes (128 x 16, additif) : trait turquoise vif a droite, fines stries d'air qui s'effilochent a gauche."""
    w, h = 128, 16
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u = x / (w - 1)
    nz = noise(w, h, 12, 1111, 2)
    core = np.clip(1 - np.abs(y - 7.5) / (1.0 + 2.5 * u), 0, 1) ** 1.5
    lines = (np.abs(((y + nz * 3) % 4) - 2) < 0.6) * np.clip(1 - np.abs(y - 7.5) / 7.5, 0, 1) * 0.5
    v = np.clip(core * u ** 0.5 * 1.4 + lines * (1 - u) * nz * u * 4, 0, 1) * np.clip(u * 4, 0, 1)
    out = np.zeros((h, w, 4), np.float32)
    out[..., :3] = pal_idx(TURQ, 1.5 + v * 4.4)
    out[..., 3] = np.clip(v * 1.2, 0, 1) * 255
    save_add(out, 'sillage.png')


ORCHI = [(150, 100, 128), (198, 154, 178), (226, 191, 210), (244, 223, 234), (252, 240, 246), (255, 250, 253)]
FUCH = [(106, 20, 64), (154, 34, 94), (200, 56, 126), (232, 98, 162), (248, 156, 200)]


def _petal(img, cx, cy, ang, ln, wd, rnd, spots=True):
    """Petale d'orchidee : ovale arrondi nacre, nervures roses en eventail depuis la base, bord rose, points fuchsia."""
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = (xx - cx) * np.cos(ang) + (yy - cy) * np.sin(ang)
    v = -(xx - cx) * np.sin(ang) + (yy - cy) * np.cos(ang)
    t = np.clip((u + ln) / (2 * ln), 0, 1)
    prof = np.sqrt(np.clip(t, 0, 1)) * np.sqrt(np.clip(1.05 - t, 0, 1)) * 1.9
    m = (np.abs(u) < ln) & (np.abs(v) < wd * prof)
    edge = m & (np.abs(v) > wd * prof - 1.2)
    vein = m & (np.abs(np.sin(np.arctan2(v, u + ln) * 9)) < 0.18)
    img[m, :3] = pal_idx(ORCHI, 3.4 + t[m] * 1.5)
    img[vein, :3] = ORCHI[2]
    img[edge, :3] = ORCHI[2]
    img[m, 3] = 255
    if spots:
        for _ in range(3):
            k = rnd.integers(m.sum())
            yy0, xx0 = np.nonzero(m)
            img[yy0[k], xx0[k], :3] = FUCH[rnd.integers(2, 4)]


def petales():
    """Petales d'orchidee (4 images de 32 x 32 en bande, translucide) : un, deux, un petale courbe, un bouton rose."""
    n, f = 32, 4
    out = np.zeros((n, n * f, 4), np.float32)
    rnd = np.random.default_rng(1201)
    for k in range(f):
        img = np.zeros((n, n, 4), np.float32)
        if k == 0:
            _petal(img, 15.5, 15.5, 0.5, 13, 7, rnd)
        elif k == 1:
            _petal(img, 12, 14, -0.6, 10, 5.5, rnd)
            _petal(img, 19, 18, 1.0, 10, 5.5, rnd)
        elif k == 2:
            _petal(img, 15.5, 15.5, 1.9, 12, 5, rnd)
        else:
            _petal(img, 15.5, 15.5, 1.2, 9, 8, rnd, spots=False)
            img[13:18, 14:18, :3] = FUCH[3]
        out[:, k * n:(k + 1) * n] = img
    save(out, 'petales.png')


def faux():
    """Coup de faux (128 x 64, additif) : croissant rose nacre au bord vif, traine fuchsia qui s'effiloche."""
    w, h = 128, 64
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = 63.5, 70.0
    r = np.hypot(x - cx, y - cy) / 62.0
    ang = np.arctan2(y - cy, x - cx)
    u = np.clip((ang + np.pi * 0.95) / (np.pi * 0.9), 0, 1)
    band = np.clip(1 - np.abs(r - 0.82) / (0.03 + 0.09 * u), 0, 1) ** 1.3
    nz = noise(w, h, 8, 1211, 3)
    v = band * np.clip(u * 1.3, 0, 1) * (0.7 + 0.3 * nz) * (y < 62)
    out = np.zeros((h, w, 4), np.float32)
    out[..., :3] = pal_idx(ORCHI, 1 + v * 4.9) * (0.4 + 0.6 * u[..., None]) + pal_idx(FUCH, 1 + v * 3.9) * (0.6 - 0.6 * u[..., None])
    out[..., 3] = np.clip(v * 1.3, 0, 1) * 255
    save_add(out, 'faux.png')


def fleur():
    """Orchidee au sol (256 x 256, translucide) : cinq grands petales nacres en etoile et un labelle fuchsia, coeur dore."""
    n = 256
    img = np.zeros((n, n, 4), np.float32)
    rnd = np.random.default_rng(1221)
    for k in range(5):
        a = k / 5 * 2 * np.pi - np.pi / 2
        _petal(img, 128 + np.cos(a) * 62, 128 + np.sin(a) * 62, a, 62, 36, rnd)
    r, a = polar(n)
    lab = (r < 0.34) & (np.sin(a) > -0.3)
    img[lab, :3] = pal_idx(FUCH, 1.5 + (0.34 - r[lab]) * 8)
    img[lab, 3] = 255
    core = r < 0.12
    img[core, :3] = (246, 224, 96)
    img[core, 3] = 255
    save(img, 'fleur.png')


EAU_P = [(8, 40, 56), (14, 74, 92), (28, 118, 132), (52, 166, 172), (98, 208, 206), (164, 236, 232), (226, 252, 250)]


def jet():
    """Jet d'eau sous pression (256 x 32, additif) : coeur blanc-turquoise tendu, stries d'ecume qui filent, bords
    qui s'effilochent en gouttelettes ; u le long du jet (0 = bouche, 1 = bout)."""
    w, h = 256, 32
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u = x / (w - 1)
    nz = noise(w, h, 10, 3401, 3)
    streak = noise(w, h, 3, 3402, 2)
    streak = np.asarray(Image.fromarray((streak * 255).astype(np.uint8), 'L').resize((w // 8, h), Image.BICUBIC).resize((w, h), Image.BICUBIC), np.float32) / 255
    half = 3.0 + 9.0 * u ** 0.8                                                           # le jet s'evase
    d = np.abs(y - 15.5) / half
    core = np.clip(1 - d, 0, 1) ** 0.8
    stri = np.clip((np.sin((y - 15.5) / half * 9 + streak * 9) * 0.5 + 0.5) - 0.3, 0, 1) * np.clip(1 - d, 0, 1)
    rnd = np.random.default_rng(3403)
    drops = np.zeros((h, w), np.float32)
    for _ in range(90):
        cx, cy = rnd.uniform(40, 255), 15.5 + rnd.normal(0, 1) * (4 + 9 * rnd.random())
        rr = rnd.uniform(0.8, 1.8)
        drops = np.maximum(drops, np.clip(1 - np.hypot(x - cx, (y - cy) * 1.4) / rr, 0, 1))
    v = np.clip(core * (0.75 + 0.35 * nz) + stri * 0.5 + drops * 0.9, 0, 1) * np.clip((1 - u) * 6, 0, 1) * np.clip(u * 12 + 0.3, 0, 1)
    out = np.zeros((h, w, 4), np.float32)
    out[..., :3] = pal_idx(EAU_P, 2.0 + v * 4.9)
    out[..., 3] = np.clip(v * 1.15, 0, 1) * 255
    save_add(out, 'jet.png')


def gouttes():
    """Bande de 4 images (256 x 64, translucide) : goutte, gerbe, eclaboussure en couronne, filet d'ecume."""
    n = 64
    out = np.zeros((n, 4 * n, 4), np.float32)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    rnd = np.random.default_rng(3410)
    for f in range(4):
        img = np.zeros((n, n), np.float32)
        hi = np.zeros((n, n), np.float32)
        if f == 0:                                                                        # goutte
            dx, dy = (x - 32) / 13, (y - 36) / 16
            r = np.hypot(dx, np.where(dy < 0, dy * (1 + (-dy) * 0.9), dy))
            img = (r < 1).astype(np.float32)
            hi = np.clip(1 - np.hypot(x - 27, y - 32) / 5, 0, 1)
        else:
            k = 7 if f == 1 else 11 if f == 2 else 16
            for _ in range(k):
                a = rnd.uniform(-np.pi, 0) if f != 3 else rnd.uniform(-np.pi, np.pi)
                ln = rnd.uniform(10, 26)
                cx, cy = 32 + np.cos(a) * ln, (44 if f == 2 else 32) + np.sin(a) * ln * (0.8 if f == 2 else 1)
                rr = rnd.uniform(3, 6) if f != 3 else rnd.uniform(2, 4)
                img = np.maximum(img, (np.hypot(x - cx, y - cy) < rr).astype(np.float32))
                hi = np.maximum(hi, np.clip(1 - np.hypot(x - cx + rr * 0.35, y - cy + rr * 0.35) / (rr * 0.45), 0, 1))
            if f == 2:
                img = np.maximum(img, ((np.abs(np.hypot((x - 32) / 26, (y - 46) / 7) - 0.8) < 0.22)).astype(np.float32))
        tone = 4.1 + 1.8 * hi + 0.5 * noise(n, n, 6, 3411 + f, 2)
        c = pal_idx(EAU_P, tone)
        sl = out[:, f * n:(f + 1) * n]
        sl[..., :3] = c
        sl[..., 3] = img * 220
    save(out, 'gouttes.png')


def geyser():
    """Colonne de geyser (64 x 256, additif, v = 0 en haut) : stries verticales d'eau qui jaillit, pied blanc d'ecume,
    tete qui s'effiloche ; u tout autour de la colonne (raccord en boucle)."""
    w, h = 64, 256
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    v = y / (h - 1)
    ang = x / w * 2 * np.pi
    streak = sum(np.sin(ang * k + p) for k, p in ((3, 0.4), (5, 1.7), (8, 2.9), (13, 0.2))) / 4
    nz = noise(w, h, 8, 3420, 3)
    body = np.clip(0.55 + 0.45 * streak + 0.3 * (nz - 0.5), 0, 1)
    top = np.clip((v - 0.05) * 3.0, 0, 1) * np.clip(1 - (0.3 - v) * 3 * (nz > 0.45), 0, 1)
    foot = np.clip((v - 0.75) * 4, 0, 1)
    a = np.clip(body * top * (0.7 + 0.3 * v) + foot * 0.6, 0, 1)
    out = np.zeros((h, w, 4), np.float32)
    out[..., :3] = pal_idx(EAU_P, 2.2 + a * 3.2 + foot * 1.4)
    out[..., 3] = np.clip(a * 1.1, 0, 1) * 255
    save_add(out, 'geyser.png')


def ecume():
    """Anneau d'ecume (256 x 256, additif) : vague circulaire, crete blanche cotee exterieur, eau turquoise qui s'etire
    vers l'interieur, bouillons d'ecume."""
    n = 256
    r, a = polar(n)
    nz = noise(n, n, 10, 3430, 3)
    lumps = 0.5 + 0.5 * np.sin(a * 23 + nz * 6)
    crest = np.clip(1 - np.abs(r - 0.9 + 0.03 * lumps) / 0.06, 0, 1)
    trail = np.clip((r - 0.45) / 0.45, 0, 1) ** 2 * (r < 0.93)
    foam = (nz > 0.55) * trail * 0.8
    v = np.clip(crest * 1.0 + trail * 0.45 * (0.6 + 0.4 * nz) + foam, 0, 1) * (r < 1)
    out = np.zeros((n, n, 4), np.float32)
    out[..., :3] = pal_idx(EAU_P, 2.0 + v * 4.9)
    out[..., 3] = np.clip(v * 1.1, 0, 1) * 255
    save_add(out, 'ecume.png')


def flaque():
    """Flaque (256 x 256, translucide) : nappe d'eau turquoise aux bords decoupes, reflets clairs, eclats de marbre."""
    n = 256
    r, a = polar(n)
    nz = noise(n, n, 5, 3440, 3)
    edge = 0.72 + 0.22 * (nz - 0.5) * 2 + 0.06 * np.sin(a * 5)
    m = r < edge
    out = np.zeros((n, n, 4), np.float32)
    shine = np.clip(noise(n, n, 14, 3441, 2) - 0.55, 0, 1) * 4
    out[..., :3] = pal_idx(EAU_P, 3.2 + 1.4 * (r / np.maximum(edge, 0.01)) + shine * 2)
    out[..., 3] = np.where(m, 120 + 70 * np.clip((edge - r) * 8, 0, 1), 0)
    rnd = np.random.default_rng(3442)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    for _ in range(14):                                                                   # eclats de marbre
        cx, cy, rr = rnd.uniform(40, 216), rnd.uniform(40, 216), rnd.uniform(3, 8)
        sh = np.abs(x - cx) + np.abs(y - cy) * rnd.uniform(0.7, 1.4) < rr
        out[sh, :3] = rnd.choice([216, 232, 244]) - np.array([0, 4, 14])
        out[sh, 3] = 255
    save(out, 'flaque.png')


def oeufs():
    markt = [(x, y, (63, 118, 49)) for x in range(4, 12) for y in range(2, 9) if (x - 7.5) ** 2 + (y - 5.5) ** 2 < 13] + [(6, 5, (255, 192, 74)), (9, 5, (255, 192, 74))]
    markt += [(x, y, (167, 90, 41)) for x in range(5, 11) for y in (10, 11)] + [(5, 1, (207, 52, 72)), (8, 1, (207, 52, 72)), (10, 2, (207, 52, 72))]
    markt += [(12, y, (168, 178, 188)) for y in range(6, 12)]
    markr = [(x, y, (78, 56, 36)) for x in range(6, 10) for y in range(3, 13)] + [(7, 5, (160, 220, 80)), (8, 5, (160, 220, 80))]
    markr += [(x, 3 + (x % 3), (98, 38, 30)) for x in range(2, 14)] + [(4, 2, (96, 50, 120)), (11, 2, (235, 152, 192)), (12, 9, (160, 220, 80))]
    oeuf('ronceline', [(46, 14, 16), (70, 24, 22), (78, 56, 36), (106, 80, 54)], [(143, 190, 80), (96, 50, 120), (235, 152, 192)], markr)
    markl = [(x, 7, (36, 104, 140)) for x in range(3, 14)] + [(x, 8, (36, 104, 140)) for x in range(5, 12)] + [(13, 6, (90, 212, 200)), (14, 6, (90, 212, 200))]
    markl += [(x, 5, (220, 236, 238)) for x in range(4, 11)] + [(x, 10, (220, 236, 238)) for x in range(4, 11)] + [(7, 7, (244, 212, 90)), (10, 7, (244, 212, 90))]
    oeuf('libellame', [(12, 50, 80), (26, 76, 112), (42, 127, 92), (70, 160, 112)], [(90, 212, 200), (244, 212, 90), (220, 236, 238)], markl)
    markm = [(x, 9, (252, 240, 246)) for x in range(3, 13)] + [(x, 10, (226, 191, 210)) for x in range(4, 12)] + [(7, y, (252, 240, 246)) for y in range(3, 9)]
    markm += [(6, 2, (232, 98, 162)), (8, 2, (232, 98, 162)), (5, 4, (130, 180, 76)), (9, 4, (130, 180, 76)), (4, 5, (130, 180, 76)), (10, 5, (130, 180, 76))]
    oeuf('mantaflore', [(198, 154, 178), (226, 191, 210), (244, 223, 234), (252, 240, 246)], [(232, 98, 162), (130, 180, 76), (246, 224, 96)], markm)
    markf = [(x, y, (232, 228, 218)) for x in range(4, 12) for y in range(6, 13)] + [(x, 5, (98, 208, 206)) for x in range(3, 13)]
    markf += [(x, 4, (98, 208, 206)) for x in (3, 4, 11, 12)] + [(6, y, (98, 208, 206)) for y in range(8, 14)] + [(10, y, (98, 208, 206)) for y in range(9, 14)]
    markf += [(7, 8, (60, 120, 92)), (8, 8, (60, 120, 92)), (7, 9, (60, 120, 92)), (8, 9, (60, 120, 92)), (8, 11, (164, 236, 232))]
    oeuf('fontainier', [(176, 172, 164), (206, 202, 192), (226, 222, 212), (242, 240, 234)], [(98, 208, 206), (60, 120, 92), (164, 236, 232)], markf)
    oeuf('topiaire', [(24, 52, 24), (34, 72, 31), (47, 94, 39), (63, 118, 49)], [(167, 90, 41), (207, 52, 72), (235, 152, 192)], markt)


if __name__ == '__main__':
    os.makedirs(D, exist_ok=True)
    feuilles()
    haies()
    terre()
    coupe()
    tourbillon()
    eclat()
    ronces()
    epine()
    fouet()
    entrave()
    lame()
    sillage()
    petales()
    faux()
    fleur()
    jet()
    gouttes()
    geyser()
    ecume()
    flaque()
    oeufs()
    print('textures jardins_vfx ecrites')
