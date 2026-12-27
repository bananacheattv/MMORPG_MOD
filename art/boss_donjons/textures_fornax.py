#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets de Fornax (Forge des Profondeurs) : cercle de forge (runes naines), failles de lave, coulee de metal
(bande), flaque de metal en fusion, onde de chaleur, enclume (faces), rivet ardent, oeuf d'apparition.
Usage : python art/boss_donjons/textures_fornax.py"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from textures_commun import ent_dir, oeuf, planche

EMBER = (255, 122, 28)
D = ent_dir('fornax')
RNG = np.random.default_rng(40)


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


def _noise(n, scale, octaves=3):
    v = np.zeros((n, n), np.float32)
    amp = 1.0
    for o in range(octaves):
        s = max(2, int(n / scale * 2 ** o))
        g = RNG.random((s, s)).astype(np.float32)
        v += amp * np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC), np.float32) / 255
        amp *= 0.5
    return v / (2 - 2 ** (1 - octaves))


def _rune_mask(n, r0, r1, count):
    """Couronne de runes naines anguleuses entre les rayons r0 et r1 (en fraction du demi-cote)."""
    im = Image.new('L', (n, n), 0)
    d = ImageDraw.Draw(im)
    c = n / 2
    for k in range(count):
        a = k * 2 * math.pi / count
        rm = (r0 + r1) / 2 * c
        cx, cy = c + math.cos(a) * rm, c + math.sin(a) * rm
        h = (r1 - r0) * c * 0.9
        t = (-math.sin(a), math.cos(a))
        rad = (math.cos(a), math.sin(a))
        g = k % 4
        def P(u, v):
            return (cx + t[0] * u * h + rad[0] * v * h, cy + t[1] * u * h + rad[1] * v * h)
        lines = [[P(0, -0.5), P(0, 0.5)], [P(-0.25, -0.5), P(0.25, 0.0), P(-0.25, 0.5)], [P(-0.25, 0.5), P(0, -0.5), P(0.25, 0.5)],
                 [P(-0.25, -0.5), P(0.25, 0.5)]]
        d.line(lines[g], fill=255, width=max(2, n // 110))
        if g != 0:
            d.line([P(0, -0.5), P(0, 0.5)], fill=255, width=max(2, n // 110))
    return np.asarray(im, np.float32) / 255


def cercle_forge():
    """Cercle de forge (256, additif) : double anneau, couronne de runes naines, rayons de chaleur."""
    n = 256
    r, a = _polar(n)
    ring = np.clip(1 - np.abs(r - 0.92) / 0.025, 0, 1) + np.clip(1 - np.abs(r - 0.66) / 0.018, 0, 1) * 0.8
    runes = _rune_mask(n, 0.7, 0.88, 18)
    fill = np.clip(1 - r, 0, 1) ** 1.5 * 0.35 * (r < 0.95)
    v = np.clip(ring + runes + fill + _blur(ring + runes, 3) * 0.5, 0, 1)
    save_add(_rgba(v, (255, 240, 190), EMBER, ring + runes), 'cercle_forge.png')


def failles():
    """Failles de lave (256, additif) : etoile de fissures irregulieres, coeur blanc-jaune, bords rouges."""
    n = 256
    im = Image.new('L', (n, n), 0)
    d = ImageDraw.Draw(im)
    c = n / 2
    for k in range(9):
        a = k * 2 * math.pi / 9 + RNG.random() * 0.4
        x, y = c, c
        w = 7
        for s in range(14):
            a += (RNG.random() - 0.5) * 0.7
            ln = n * 0.035 * (1 + RNG.random())
            nx, ny = x + math.cos(a) * ln, y + math.sin(a) * ln
            d.line([(x, y), (nx, ny)], fill=255, width=max(1, int(w)))
            if RNG.random() < 0.25:
                b = a + (RNG.random() - 0.5) * 1.8
                d.line([(nx, ny), (nx + math.cos(b) * ln * 1.4, ny + math.sin(b) * ln * 1.4)], fill=200, width=max(1, int(w * 0.6)))
            x, y, w = nx, ny, w * 0.86
            if math.hypot(x - c, y - c) > n * 0.47:
                break
    core = np.asarray(im, np.float32) / 255
    r, _ = _polar(n)
    glow = _blur(core, 4) * 0.8 + np.clip(1 - r / 0.35, 0, 1) ** 2 * 0.5
    v = np.clip(core + glow, 0, 1) * np.clip((1 - r) / 0.1, 0, 1)
    save_add(_rgba(v, (255, 236, 160), (230, 60, 10), core), 'failles.png')


def coulee():
    """Coulee de metal en fusion (32x256, additif, se repete) : bande orange aux bords croutes, veines blanches qui coulent."""
    w, h = 32, 256
    x = (np.arange(w, dtype=np.float32) - (w - 1) / 2) / (w / 2)
    nz = _noise(256, 24)[:h, :w]
    edge = np.clip(1 - np.abs(x)[None, :] ** 2 * (0.9 + 0.3 * nz), 0, 1)
    veins = np.clip(np.sin((np.arange(h)[:, None] / h * 18 + nz * 3) * math.pi) * 0.5 + 0.5, 0, 1) ** 6
    core = np.clip(edge ** 2 * (0.6 + 0.5 * veins), 0, 1)
    v = np.clip(edge * 1.2, 0, 1)
    save_add(_rgba(v, (255, 246, 200), (220, 50, 8), core), 'coulee.png')


def flaque():
    """Flaque de metal en fusion (256, opaque translucide) : croute noire craquelee sur metal orange qui luit dans les fissures."""
    n = 256
    r, a = _polar(n)
    nz = _noise(n, 40)
    shape = np.clip((0.86 + 0.12 * (nz - 0.5) * 2 - r) / 0.06, 0, 1)
    cells = _noise(n, 10, 2)
    cracks = np.clip(1 - np.abs(cells - 0.5) / 0.06, 0, 1)
    hot = np.clip(cracks + np.clip(1 - r / 0.5, 0, 1) ** 2 * 0.6, 0, 1)
    out = np.zeros((n, n, 4), np.float32)
    crust = np.array([30, 22, 18], np.float32)
    lava = np.array([255, 150, 40], np.float32)
    white = np.array([255, 240, 190], np.float32)
    col = crust[None, None] * (1 - hot[..., None]) + lava[None, None] * hot[..., None]
    col = col * (1 - (hot ** 3)[..., None]) + white[None, None] * (hot ** 3)[..., None]
    out[..., :3] = col
    out[..., 3] = shape * 235
    save(out, 'flaque.png')


def onde_chaleur():
    """Onde de chaleur (256, additif) : anneau orange avec scories qui volent, halo."""
    n = 256
    r, a = _polar(n)
    ring = np.clip(1 - np.abs(r - 0.88) / 0.03, 0, 1)
    halo = np.clip(1 - np.abs(r - 0.82) / 0.14, 0, 1) ** 2 * 0.5
    sparks = (RNG.random((n, n)) > 0.996).astype(np.float32) * (np.abs(r - 0.8) < 0.15)
    sparks = np.clip(_blur(sparks, 1) * 6, 0, 1)
    v = np.clip(ring + halo + sparks, 0, 1)
    save_add(_rgba(v, (255, 236, 170), EMBER, ring + sparks), 'onde_chaleur.png')


def enclume():
    """Faces d'enclume (64, opaque) : fonte sombre, liseres clairs, rune de braise au milieu, rouille."""
    n = 64
    nz = _noise(n, 8)
    base = 45 + nz * 30
    out = np.zeros((n, n, 4), np.float32)
    out[..., 0] = base
    out[..., 1] = base * 0.92
    out[..., 2] = base * 0.86
    out[..., 3] = 255
    out[:3, :, :3] = 120
    out[-3:, :, :3] = 25
    out[:, :2, :3] *= 0.6
    out[:, -2:, :3] *= 0.6
    m = _rune_mask(n, 0.0, 0.0, 1)
    im = Image.new('L', (n, n), 0)
    d = ImageDraw.Draw(im)
    d.line([(32, 18), (32, 46)], fill=255, width=3)
    d.line([(22, 22), (32, 32), (42, 22)], fill=255, width=3)
    rune = np.asarray(im, np.float32) / 255
    out[..., 0] = out[..., 0] * (1 - rune) + 255 * rune
    out[..., 1] = out[..., 1] * (1 - rune) + 150 * rune
    out[..., 2] = out[..., 2] * (1 - rune) + 40 * rune
    save(out, 'enclume.png')


def rivet():
    """Rivet ardent (32, additif) : point blanc-jaune, halo orange."""
    n = 32
    r, _ = _polar(n)
    v = np.clip(1 - r, 0, 1) ** 1.5
    save_add(_rgba(v, (255, 250, 220), EMBER, np.clip(1 - r / 0.4, 0, 1)), 'rivet.png')


def oeuf_fornax():
    shell = [(26, 22, 20), (53, 48, 44), (92, 83, 75), (120, 109, 98)]
    mark = [(x, 5, (255, 122, 28)) for x in range(5, 11)] + [(x, 6, (255, 220, 120)) for x in range(6, 10)]
    mark += [(7, y, (214, 130, 62)) for y in range(8, 13)] + [(8, y, (214, 130, 62)) for y in range(8, 13)]
    mark += [(x, 8, (70, 64, 58)) for x in range(5, 11)]
    oeuf('fornax', shell, [(255, 122, 28), (214, 130, 62), (255, 220, 120)], mark)


if __name__ == '__main__':
    cercle_forge()
    failles()
    coulee()
    flaque()
    onde_chaleur()
    enclume()
    rivet()
    oeuf_fornax()
    planche('fornax', [os.path.join(D, n) for n in ('cercle_forge.png', 'failles.png', 'coulee.png', 'flaque.png', 'onde_chaleur.png',
                                                   'enclume.png', 'rivet.png')])
