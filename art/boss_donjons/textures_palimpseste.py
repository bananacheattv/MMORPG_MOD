#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets de Palimpseste (Bibliotheque Arcanique) : onde de la claque (impact arcane), page volante, flaque
d'encre, cercle de runes, livre qui tombe, tempete de pages (anneau), quatre sceaux de l'enigme (oeil, cle, lune, etoile),
eclaboussure d'encre, oeuf d'apparition.
Usage : python art/boss_donjons/textures_palimpseste.py"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from textures_commun import ent_dir, oeuf, planche

ARC = (112, 128, 255)
PALE = (228, 236, 255)
GOLD = (232, 192, 96)
INK = (8, 8, 24)
PARCH = (232, 222, 194)
WHITE = (255, 255, 255)
D = ent_dir('palimpseste')
RNG = np.random.default_rng(70)


def save_add(a, name):
    a = a.astype(np.float32).copy()
    a[..., :3] *= a[..., 3:4] / 255.0
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').save(os.path.join(D, name))


def save(a, name):
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').save(os.path.join(D, name))


def _polar(n):
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    dx, dy = (x - (n - 1) / 2) / (n / 2), (y - (n - 1) / 2) / (n / 2)
    return np.hypot(dx, dy), np.arctan2(dy, dx)


def _blur(v, r):
    im = Image.fromarray((np.clip(v, 0, 1) * 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(r)), np.float32) / 255


def _rgba(v, rgb_core, rgb_edge, core):
    out = np.zeros(v.shape + (4,), np.float32)
    for i in range(3):
        out[..., i] = rgb_edge[i] + (rgb_core[i] - rgb_edge[i]) * np.clip(core, 0, 1)
    out[..., 3] = np.clip(v, 0, 1) * 255
    return out


def _noise(shape, scale, octaves=3):
    h, w = shape if isinstance(shape, tuple) else (shape, shape)
    v = np.zeros((h, w), np.float32)
    amp = 1.0
    for o in range(octaves):
        sx, sy = max(2, int(w / scale * 2 ** o)), max(2, int(h / scale * 2 ** o))
        g = RNG.random((sy, sx)).astype(np.float32)
        v += amp * np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
        amp *= 0.5
    return v / (2 - 2 ** (1 - octaves))


def _mask(n, draw, size=None):
    im = Image.new('L', size or (n, n), 0)
    draw(ImageDraw.Draw(im))
    return np.asarray(im, np.float32) / 255


def _drops(n, count, rmin, rmax, inner, outer, seed=0):
    rnd = np.random.default_rng(seed)

    def dr(d):
        for _ in range(count):
            a = rnd.uniform(0, 2 * math.pi)
            rr = rnd.uniform(inner, outer) * n / 2
            x, y = n / 2 + math.cos(a) * rr, n / 2 + math.sin(a) * rr
            s = rnd.uniform(rmin, rmax)
            d.ellipse([x - s, y - s, x + s, y + s], fill=255)
    return _mask(n, dr)




def _ss(n, draw, k=3):
    """Masque dessine en sur-echantillonnage (traits lisses)."""
    im = Image.new('L', (n * k, n * k), 0)
    draw(ImageDraw.Draw(im), k)
    return np.asarray(im.resize((n, n), Image.LANCZOS), np.float32) / 255


def claque():
    """Onde de la claque (256, additif) : eclair arcane au centre, anneau de choc, eclats de pages (traits), runes qui volent."""
    n = 256
    r, a = _polar(n)
    nz = _noise(n, 26)
    ring = np.clip(1 - np.abs(r - 0.62 - 0.05 * np.sin(a * 7 + nz * 3)) / 0.06, 0, 1)
    core = np.clip((0.3 - r) / 0.2, 0, 1) ** 1.5
    rays = np.clip(np.sin(a * 13 + nz * 4) * 0.5 + 0.5, 0, 1) ** 8 * np.clip((r - 0.25) / 0.2, 0, 1) * (r < 0.9)
    bits = _drops(n, 40, 1.5, 3.5, 0.6, 0.95, 7)
    v = np.clip(ring + core + rays * 0.8 + bits, 0, 1)
    save_add(_rgba(v, PALE, ARC, core + ring * 0.6 + bits), 'claque.png')


def page():
    """Page volante (64 x 80, translucide) : parchemin un peu corne, lignes d'ecriture, lettrine rouge, bord dore qui luit."""
    w, h = 64, 80
    rnd = np.random.default_rng(5)
    out = np.zeros((h, w, 4), np.float32)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    nz = _noise((h, w), 12)
    k = np.clip(0.6 + 0.4 * nz, 0, 1)[..., None]
    out[..., :3] = np.array((180, 164, 128), np.float32) * (1 - k) + np.array(PARCH, np.float32) * k
    edge = (x < 2) | (x > w - 3) | (y < 2) | (y > h - 3)
    out[edge, :3] = (200, 160, 80)
    for row in range(8, h - 8, 5):
        xx = 7
        while xx < w - 8:
            ln = int(rnd.integers(3, 10))
            out[row:row + 2, xx:min(w - 7, xx + ln), :3] = (40, 36, 60)
            xx += ln + int(rnd.integers(2, 4))
    out[7:17, 6:16, :3] = (150, 40, 36)
    out[9:15, 8:14, :3] = (220, 180, 90)
    out[..., 3] = 255
    out[0:6, w - 6:w, 3] = np.where((x[0:6, w - 6:w] - (w - 6)) > y[0:6, w - 6:w], 0, 255)   # coin corne
    save(out, 'page.png')


def encre():
    """Flaque d'encre (256, translucide) : encre bleu-noir brillante, bord a coulures irregulieres, reflets, paillettes arcane."""
    n = 256
    r, a = _polar(n)
    nz = _noise(n, 22)
    edge = 0.78 + 0.12 * np.sin(a * 5 + nz * 4) + 0.06 * np.sin(a * 13)
    m = np.clip((edge - r) / 0.04, 0, 1)
    blobs = _drops(n, 14, 5, 12, 0.85, 1.0, 3)
    m = np.clip(m + blobs, 0, 1)
    out = np.zeros((n, n, 4), np.float32)
    k = np.clip(r * 1.2, 0, 1)[..., None]
    out[..., :3] = np.array((4, 4, 14), np.float32) * (1 - k) + np.array((26, 30, 70), np.float32) * k
    gloss = np.clip(1 - np.abs(r - 0.5 - 0.1 * nz) / 0.05, 0, 1) * (np.sin(a * 2 + 1) > 0.3)
    out[..., :3] += gloss[..., None] * np.array((90, 100, 160), np.float32)
    sp = _drops(n, 40, 0.6, 1.4, 0.1, 0.8, 11)
    out[..., :3] = out[..., :3] * (1 - sp[..., None]) + np.array(ARC, np.float32) * sp[..., None]
    out[..., 3] = m * 235
    save(out, 'encre.png')


GLYPHS = [[(0, 0), (1, 0), (2, 0), (1, 1), (1, 2), (0, 3), (2, 3)], [(0, 0), (0, 1), (0, 2), (0, 3), (1, 1), (2, 0), (2, 2), (2, 3)],
          [(1, 0), (0, 1), (2, 1), (1, 2), (1, 3)], [(0, 0), (2, 0), (1, 1), (0, 2), (2, 2), (1, 3)], [(0, 0), (1, 0), (2, 0), (0, 1), (0, 2), (1, 2), (2, 3)],
          [(2, 0), (1, 1), (0, 2), (1, 2), (2, 2), (1, 3)]]


def _glyph_ring(n, r0, r1, count, seed):
    """Couronne de glyphes (masque) entre les rayons r0 et r1 (en fraction du demi-cote)."""
    rnd = np.random.default_rng(seed)

    def dr(d, k):
        c = n * k / 2
        for i in range(count):
            ang = i * 2 * math.pi / count
            g = GLYPHS[int(rnd.integers(len(GLYPHS)))]
            cell = (r1 - r0) * n * k / 2 / 4.2
            rr = (r0 + r1) / 2 * n * k / 2
            cx, cy = c + math.cos(ang) * rr, c + math.sin(ang) * rr
            for (gx, gy) in g:
                px, py = (gx - 1) * cell, (gy - 1.5) * cell
                ca, sa = math.cos(ang + math.pi / 2), math.sin(ang + math.pi / 2)
                qx, qy = cx + px * ca - py * sa, cy + px * sa + py * ca
                d.ellipse([qx - cell * 0.55, qy - cell * 0.55, qx + cell * 0.55, qy + cell * 0.55], fill=255)
    return _ss(n, dr)


def rune():
    """Cercle de runes (256, additif) : double cercle, couronne de glyphes, etoile a sept branches, lueur au centre."""
    n = 256
    r, a = _polar(n)
    rings = np.clip(1 - np.abs(r - 0.94) / 0.02, 0, 1) + np.clip(1 - np.abs(r - 0.72) / 0.018, 0, 1) + np.clip(1 - np.abs(r - 0.3) / 0.02, 0, 1)
    glyphs = _glyph_ring(n, 0.75, 0.92, 22, 4)

    def star(d, k):
        c = n * k / 2
        pts = [(c + math.cos(i * 2 * math.pi / 7 - math.pi / 2) * 0.7 * c, c + math.sin(i * 2 * math.pi / 7 - math.pi / 2) * 0.7 * c) for i in range(7)]
        order = [pts[(i * 3) % 7] for i in range(8)]
        d.line(order, fill=255, width=int(3 * k))
    st = _ss(n, star)
    core = np.clip((0.28 - r) / 0.28, 0, 1) ** 2 * 0.6
    v = np.clip(rings + glyphs + st * 0.9 + core, 0, 1)
    save_add(_rgba(v, PALE, ARC, rings * 0.5 + glyphs * 0.6 + core), 'rune.png')


def livre():
    """Livre qui tombe (64, translucide) : gros livre ferme vu de trois quarts, cuir, coins d'or, tranche de pages."""
    n = 64

    def dr(d):
        d.polygon([(8, 18), (40, 8), (58, 22), (26, 34)], fill=255)
        d.polygon([(8, 18), (26, 34), (26, 54), (8, 38)], fill=255)
        d.polygon([(26, 34), (58, 22), (58, 42), (26, 54)], fill=255)
    m = _mask(n, dr)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    nz = _noise(n, 8)
    out = np.zeros((n, n, 4), np.float32)
    top = (y < 34 - (x - 8) * 0.0) & (y < (x < 26) * (18 + (x - 8) * 16 / 18) + (x >= 26) * (34 - (x - 26) * 12 / 32) + 0.5)
    side_l = (x < 26) & ~top
    side_r = (x >= 26) & ~top
    out[..., :3] = np.array((96, 44, 124), np.float32)
    out[side_l, :3] = (60, 26, 82)
    out[side_r, :3] = (226, 214, 180)
    lines = side_r & (((y - (x - 26) * -12 / 32) % 3) < 1)
    out[lines, :3] = (170, 156, 120)
    out[..., :3] *= (0.8 + 0.3 * nz)[..., None]
    out[top & ((np.abs(x - 33) < 1.2) | (np.abs(y - 21) < 0.8)), :3] = GOLD
    out[..., 3] = m * 255
    save(out, 'livre.png')


def tempete():
    """Tempete de pages (256, additif) : front d'onde arcane au bord, reflets de pages (les vraies pages sont dessinees en jeu), traine."""
    n = 256
    r, a = _polar(n)
    nz = _noise(n, 24)
    crest = np.clip(1 - np.abs(r - 0.9 - 0.03 * np.sin(a * 18 + nz * 4)) / 0.045, 0, 1)
    trail = np.clip((r - 0.45) / 0.45, 0, 1) * (r < 0.93) * (0.2 + 0.4 * nz)
    rnd = np.random.default_rng(9)

    def dr(d, k):
        c = n * k / 2
        for _ in range(26):
            ang = rnd.uniform(0, 2 * math.pi)
            rr = rnd.uniform(0.62, 0.92) * c
            cx, cy = c + math.cos(ang) * rr, c + math.sin(ang) * rr
            s = rnd.uniform(4, 7) * k
            ca, sa = math.cos(ang + 0.6), math.sin(ang + 0.6)
            pts = [(cx + (px * ca - py * sa), cy + (px * sa + py * ca)) for px, py in ((-s, -s * 1.3), (s, -s * 1.3), (s, s * 1.3), (-s, s * 1.3))]
            d.polygon(pts, fill=255)
    pages = _ss(n, dr)
    v = np.clip(crest + trail + pages * 0.25, 0, 1)
    save_add(_rgba(v, PALE, ARC, crest), 'tempete.png')


def _symbol(idx):
    """Symbole d'un sceau (masque 256, k = sur-echantillonnage) : 0 oeil, 1 cle, 2 lune, 3 etoile."""
    def dr(d, k):
        c = 128 * k
        w = int(7 * k)
        if idx == 0:
            d.chord([c - 62 * k, c - 70 * k, c + 62 * k, c + 30 * k], 20, 160, outline=255, width=w)
            d.chord([c - 62 * k, c - 30 * k, c + 62 * k, c + 70 * k], 200, 340, outline=255, width=w)
            d.arc([c - 62 * k, c - 70 * k, c + 62 * k, c + 30 * k], 20, 160, fill=255, width=w)
            d.arc([c - 62 * k, c - 30 * k, c + 62 * k, c + 70 * k], 200, 340, fill=255, width=w)
            d.ellipse([c - 24 * k, c - 24 * k, c + 24 * k, c + 24 * k], outline=255, width=w)
            d.ellipse([c - 10 * k, c - 10 * k, c + 10 * k, c + 10 * k], fill=255)
        elif idx == 1:
            d.ellipse([c - 30 * k, c - 66 * k, c + 30 * k, c - 6 * k], outline=255, width=w)
            d.ellipse([c - 9 * k, c - 45 * k, c + 9 * k, c - 27 * k], fill=255)
            d.rectangle([c - 4 * k, c - 6 * k, c + 4 * k, c + 66 * k], fill=255)
            d.rectangle([c, c + 34 * k, c + 26 * k, c + 42 * k], fill=255)
            d.rectangle([c, c + 52 * k, c + 20 * k, c + 60 * k], fill=255)
        elif idx == 2:
            d.ellipse([c - 60 * k, c - 60 * k, c + 60 * k, c + 60 * k], fill=255)
            d.ellipse([c - 30 * k, c - 70 * k, c + 74 * k, c + 50 * k], fill=0)
            for (sx, sy, s) in ((38, -30, 7), (52, 12, 5), (20, 40, 4)):
                d.ellipse([c + (sx - s) * k, c + (sy - s) * k, c + (sx + s) * k, c + (sy + s) * k], fill=255)
        else:
            pts = []
            for i in range(10):
                rr = (66 if i % 2 == 0 else 26) * k
                ang = -math.pi / 2 + i * math.pi / 5
                pts.append((c + math.cos(ang) * rr, c + math.sin(ang) * rr))
            d.polygon(pts, outline=255, fill=0)
            d.line(pts + [pts[0]], fill=255, width=w)
            d.ellipse([c - 10 * k, c - 10 * k, c + 10 * k, c + 10 * k], fill=255)
    return _ss(256, dr)


def sceaux():
    """Quatre sceaux de l'enigme (256, additif, blancs : teintes en jeu) : cercle double a couronne de glyphes, symbole au
    centre bien lisible (oeil, cle, lune, etoile), lueur interieure."""
    n = 256
    r, a = _polar(n)
    for idx in range(4):
        rings = np.clip(1 - np.abs(r - 0.95) / 0.02, 0, 1) + np.clip(1 - np.abs(r - 0.74) / 0.02, 0, 1)
        glyphs = _glyph_ring(n, 0.77, 0.93, 18, 20 + idx)
        sym = _symbol(idx)
        glow = _blur(sym, 6) * 0.7 + np.clip((0.72 - r) / 0.72, 0, 1) * 0.15
        v = np.clip(rings + glyphs * 0.75 + sym + glow, 0, 1)
        out = _rgba(v, WHITE, (200, 210, 255), sym + rings * 0.5)
        save_add(out, f'sceau_{idx}.png')


def oeuf_palimpseste():
    shell = [(18, 6, 28), (52, 20, 74), (96, 48, 126), (152, 100, 178)]
    mark = [(x, 9, (232, 192, 96)) for x in range(5, 11)] + [(5, 10, (232, 222, 194)), (10, 10, (232, 222, 194)), (7, 8, (112, 128, 255)), (8, 8, (112, 128, 255))]
    oeuf('palimpseste', shell, [(112, 128, 255), (232, 222, 194), (232, 192, 96)], mark)


if __name__ == '__main__':
    claque()
    page()
    encre()
    rune()
    livre()
    tempete()
    sceaux()
    oeuf_palimpseste()
    planche('palimpseste', [os.path.join(D, n) for n in ('claque.png', 'page.png', 'encre.png', 'rune.png', 'livre.png', 'tempete.png', 'sceau_0.png',
                                                          'sceau_1.png', 'sceau_2.png', 'sceau_3.png')])
