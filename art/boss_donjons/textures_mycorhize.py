#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets de Mycorhize (Grotte Mycelienne) : vesse-de-loup lancee, rond de sorciere (cercle d'impact), nuage de
spores, onde de mycelium, filaments luisants au sol, racine qui jaillit, terre retournee, oeuf d'apparition.
Usage : python art/boss_donjons/textures_mycorhize.py"""
import math
import os
import random

import numpy as np
from PIL import Image

from textures_commun import ent_dir, img, oeuf, planche

BIOLUM = [(19, 46, 12), (37, 90, 20), (63, 138, 30), (106, 187, 44), (162, 228, 78), (220, 255, 154)]
LAMELLE = [(20, 8, 31), (39, 17, 56), (62, 27, 88), (90, 40, 124), (124, 58, 164), (168, 95, 208), (212, 154, 240)]
VESSE = [(46, 38, 48), (76, 64, 80), (110, 96, 114), (149, 133, 152), (188, 174, 188), (222, 210, 220)]
RACINE = [(14, 9, 6), (27, 18, 11), (42, 29, 18), (60, 42, 26), (80, 58, 36), (104, 77, 48)]
TERRE = [(18, 12, 8), (31, 21, 14), (47, 33, 22), (64, 46, 31), (84, 64, 44)]
D = ent_dir('mycorhize')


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


def vesse():
    """Vesse-de-loup lancee (16 x 16) : boule pale violacee, eclairee en haut a gauche, pores verts luisants."""
    im = img(16, 16)
    p = im.load()
    rnd = random.Random(5)
    for y in range(16):
        for x in range(16):
            dx, dy = (x - 7.5) / 7.3, (y - 7.8) / 7.0
            d = math.hypot(dx, dy)
            if d <= 1.0:
                light = -dx * 0.5 - dy * 0.7
                k = int(np.clip(2.5 + light * 3 + rnd.uniform(-0.5, 0.5), 0, 5))
                p[x, y] = VESSE[k] + (255,)
    for x, y in ((5, 5), (9, 4), (11, 8), (6, 10), (9, 11), (3, 8), (7, 1)):
        p[x, y] = BIOLUM[5] + (255,)
        if x + 1 < 16:
            p[x + 1, y] = BIOLUM[4] + (255,)
    im.save(os.path.join(D, 'vesse.png'))


def cercle_spore():
    """Rond de sorciere (64 x 64, additif) : anneau de petits champignons et de spores, cercle interieur plus fin, mire."""
    r, a = _polar()
    rng = np.random.default_rng(3)
    ring = np.clip(1 - np.abs(r - 0.9) / 0.035, 0, 1)
    inner = 0.55 * np.clip(1 - np.abs(r - 0.62) / 0.02, 0, 1)
    dots = np.zeros_like(r)
    y, x = np.mgrid[0:64, 0:64].astype(np.float32)
    for k in range(14):
        ang = k * 2 * math.pi / 14 + rng.uniform(-0.08, 0.08)
        cx, cy = 31.5 + math.cos(ang) * 0.9 * 32, 31.5 + math.sin(ang) * 0.9 * 32
        dots = np.maximum(dots, np.clip(1 - np.hypot(x - cx, y - cy) / 2.6, 0, 1))
    for k in range(40):
        ang, rad = rng.uniform(0, 6.28), rng.uniform(0.2, 0.85)
        cx, cy = 31.5 + math.cos(ang) * rad * 32, 31.5 + math.sin(ang) * rad * 32
        dots = np.maximum(dots, 0.5 * np.clip(1 - np.hypot(x - cx, y - cy) / 1.1, 0, 1))
    cross = 0.5 * ((np.abs(x - 31.5) < 0.8) | (np.abs(y - 31.5) < 0.8)) * (r < 0.18)
    v = np.clip(np.maximum.reduce([ring, inner, dots, cross]), 0, 1)
    out = np.zeros((64, 64, 4), np.float32)
    out[..., 0], out[..., 1], out[..., 2] = 220, 255, 170
    out[..., 3] = v * 255
    save_add(out, 'cercle_spore.png')


def nuage():
    """Nuage de spores (64 x 64, translucide) : volute douce vert-gris, bord effiloche, grains de spores clairs."""
    r, a = _polar()
    rng = np.random.default_rng(9)
    edge = 0.78 + 0.08 * np.sin(a * 3 + 0.4) + 0.05 * np.sin(a * 5 + 2.0) + 0.03 * np.sin(a * 11)
    body = np.clip(1 - r / edge, 0, 1) ** 0.8
    out = np.zeros((64, 64, 4), np.float32)
    out[..., :3] = np.array([120, 150, 96]) + body[..., None] * np.array([60, 70, 40])
    out[..., 3] = body * 170
    grains = (rng.random(r.shape) < 0.05) & (r < edge * 0.95)
    out[grains, :3] = (226, 255, 170)
    out[grains, 3] = 230
    save(out, 'nuage.png')


def onde():
    """Onde de mycelium (256 x 256, additive) : crete verte luisante d'ou partent des filaments ramifies vers l'interieur."""
    r, a = _polar(256)
    rng = np.random.default_rng(17)
    crest = np.clip(1 - np.abs(r - 0.9) / 0.03, 0, 1) + 0.35 * np.clip(1 - np.abs(r - 0.9) / 0.09, 0, 1)
    fil = np.zeros_like(r)
    for k in range(36):
        ang = k * 2 * math.pi / 36 + rng.uniform(-0.05, 0.05)
        wob = 0.06 * np.sin(r * 18 + k)
        d = np.abs(np.angle(np.exp(1j * (a - ang - wob))))
        ln = rng.uniform(0.18, 0.4)
        fil = np.maximum(fil, np.clip(1 - d * r * 90, 0, 1) * (r < 0.9) * np.clip((r - (0.9 - ln)) / 0.08, 0, 1) * 0.75)
    v = np.clip(np.maximum(crest, fil), 0, 1)
    out = np.zeros((256, 256, 4), np.float32)
    out[..., 0], out[..., 1], out[..., 2] = 190, 255, 120
    out[..., 3] = v * 255
    save_add(out, 'onde.png')


def filaments():
    """Filaments de mycelium au sol (256 x 256, additif) : reseau fin et ramifie qui rayonne du centre, trace anticrenele,
    halo doux autour des brins, noeuds plus clairs. Fin pour rester net meme etale sur 16 blocs."""
    from PIL import ImageDraw, ImageFilter
    n, S = 256, 4
    big = Image.new('L', (n * S, n * S), 0)
    dr = ImageDraw.Draw(big)
    rng = random.Random(21)
    nodes = []

    def branch(x, y, ang, ln, w, depth):
        pts = [(x, y)]
        step = 6.0
        while ln > 0:
            x += math.cos(ang) * step
            y += math.sin(ang) * step
            ang += rng.uniform(-0.1, 0.1)
            pts.append((x, y))
            if rng.random() < 0.07 and depth < 4 and ln > 60:
                nodes.append((x, y))
                branch(x, y, ang + rng.choice((-1, 1)) * rng.uniform(0.5, 1.0), ln * 0.55, w * 0.7, depth + 1)
            ln -= step
        for k in range(len(pts) - 1):
            ww = max(1, int(w * (1 - k / len(pts)) + 0.5))
            dr.line([pts[k], pts[k + 1]], fill=255, width=ww)
    c = n * S / 2
    for k in range(11):
        branch(c, c, k * 2 * math.pi / 11 + rng.uniform(-0.15, 0.15), c * 0.98, 8, 0)
    for x, y in nodes:
        dr.ellipse((x - 4, y - 4, x + 4, y + 4), fill=255)
    dr.ellipse((c - 26, c - 26, c + 26, c + 26), fill=255)
    line = np.asarray(big.resize((n, n), Image.LANCZOS), np.float32) / 255
    glow = np.asarray(big.resize((n, n), Image.BILINEAR).filter(ImageFilter.GaussianBlur(3)), np.float32) / 255
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    rr = np.hypot(xx - n / 2, yy - n / 2) / (n / 2)
    v = np.clip(line + glow * 0.55, 0, 1) * np.clip((1 - rr) / 0.15, 0, 1)
    out = np.zeros((n, n, 4), np.float32)
    out[..., 0] = 150 + 90 * line
    out[..., 1] = 255
    out[..., 2] = 100 + 120 * line
    out[..., 3] = v * 255
    save_add(out, 'filaments.png')


def racine():
    """Racine qui jaillit (16 x 32) : ecorce brune noueuse, filaments verts, pointe effilee (le haut de l'image)."""
    im = img(16, 32)
    p = im.load()
    rnd = random.Random(8)
    for y in range(32):
        half = 1.2 + 6.3 * min(1.0, y / 22.0) ** 0.8
        for x in range(16):
            dx = x - 7.5
            if abs(dx) <= half:
                t = dx / max(1.0, half)
                k = int(np.clip(2.6 - t * 1.6 + rnd.uniform(-0.7, 0.7) + (0.8 if (x * 3 + y) % 7 == 0 else 0), 0, 5))
                p[x, y] = RACINE[k] + (255,)
    for x0 in (5, 9):
        x = x0
        for y in range(8, 32):
            p[x, y] = BIOLUM[4] + (255,) if y % 5 else BIOLUM[5] + (255,)
            if rnd.random() < 0.25:
                x = max(3, min(12, x + rnd.choice((-1, 1))))
    im.save(os.path.join(D, 'racine.png'))


def terre():
    """Terre retournee (64 x 64, translucide) : motte sombre, mottes plus claires, fissures luisantes au centre."""
    r, a = _polar()
    rng = np.random.default_rng(29)
    edge = 0.84 + 0.07 * np.sin(a * 4 + 0.3) + 0.04 * np.sin(a * 9 + 1.0)
    inside = r < edge
    out = np.zeros((64, 64, 4), np.float32)
    lv = np.clip(1.5 + rng.normal(0, 0.9, r.shape) + (1 - r) * 1.5, 0, 4).astype(int)
    out[..., :3] = np.array(TERRE, np.float32)[lv]
    cr = np.zeros_like(r)
    for k in range(6):
        ang = k * 2 * np.pi / 6 + rng.uniform(-0.3, 0.3)
        d = np.abs(np.angle(np.exp(1j * (a - ang - 0.2 * np.sin(r * 9)))))
        cr = np.maximum(cr, np.clip(1 - d * r * 34, 0, 1) * (r > 0.05) * (r < 0.7) * np.clip(1.2 - r * 1.4, 0, 1))
    out[..., :3] = out[..., :3] * (1 - cr[..., None]) + cr[..., None] * np.array([150, 230, 90])
    out[..., 3] = np.where(inside, 235, 0) * np.clip((edge - r) / 0.08, 0, 1)
    save(out, 'terre.png')


def oeuf_mycorhize():
    shell = [(16, 34, 44), (22, 60, 70), (32, 94, 100), (60, 150, 140)]
    mark = []
    for x, y in ((6, 4), (7, 4), (8, 4), (9, 4), (5, 5), (10, 5)):
        mark.append((x, y, (124, 58, 164)))
    for x, y in ((7, 8), (8, 8), (7, 9), (8, 9)):
        mark.append((x, y, (168, 95, 208)))
    mark += [(6, 11, (80, 58, 36)), (9, 11, (80, 58, 36)), (7, 12, (80, 58, 36)), (8, 12, (80, 58, 36))]
    oeuf('mycorhize', shell, [(162, 228, 78), (220, 255, 154), (120, 110, 90)], mark)


if __name__ == '__main__':
    vesse()
    cercle_spore()
    nuage()
    onde()
    filaments()
    racine()
    terre()
    oeuf_mycorhize()
    planche('mycorhize', [os.path.join(D, n) for n in ('vesse.png', 'cercle_spore.png', 'nuage.png', 'onde.png', 'filaments.png', 'racine.png',
                                                      'terre.png')])
