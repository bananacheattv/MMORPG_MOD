#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets d'Alchimere (Laboratoire Corrompu) : eclaboussure de la pince (impact), jet d'acide (ruban), flaque
d'acide (translucide), geyser (colonne), bulle de reaction (pellicule irisee), vague d'acide (anneau), bain de reactif
(surface + cercle alchimique, blancs : teintes acide / base au rendu), enveloppe de pH (treillis hexagonal), enduit (cercle de
symboles qui tourne), fiole lancee, oeuf d'apparition.
Usage : python art/boss_donjons/textures_alchimere.py"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from textures_commun import ent_dir, oeuf, planche

ACID = (150, 230, 50)
PALE = (230, 255, 170)
DEEP = (40, 110, 20)
WHITE = (255, 255, 255)
D = ent_dir('alchimere')
RNG = np.random.default_rng(55)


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


def impact():
    """Eclaboussure de la pince (256, additif) : fissures rayonnantes, flaque centrale, gouttes projetees, anneau."""
    n = 256
    r, a = _polar(n)
    cracks = np.zeros_like(r)
    for k in range(11):
        ak = k * 2 * math.pi / 11 + RNG.uniform(-0.2, 0.2)
        wob = ak + 0.08 * np.sin(r * 18 + k)
        rel = np.abs(((a - wob + math.pi) % (2 * math.pi)) - math.pi)
        cracks += np.clip(1 - rel * r * n / 2 / 2.2, 0, 1) * (r < RNG.uniform(0.6, 0.95)) * (r > 0.12)
    blob = np.clip((0.34 + 0.06 * np.sin(a * 7) + 0.04 * np.sin(a * 13) - r) / 0.03, 0, 1)
    drops = _drops(n, 40, 2, 6, 0.4, 0.92, 3)
    ring = np.clip(1 - np.abs(r - 0.95) / 0.02, 0, 1)
    v = np.clip(blob * 0.75 + cracks * 0.9 + drops * 0.9 + ring + _blur(blob, 6) * 0.4, 0, 1)
    save_add(_rgba(v, PALE, ACID, cracks + ring + blob * 0.4), 'impact.png')


def jet():
    """Jet d'acide (64 x 256, additif, defile) : coeur clair turbulent, bords verts dechiquetes, gouttes qui s'echappent."""
    w, h = 64, 256
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    xx = (x - (w - 1) / 2) / (w / 2)
    nz = _noise((h, w), 24)
    width = 0.55 + 0.3 * nz
    body = np.clip((width - np.abs(xx)) / 0.12, 0, 1)
    core = np.clip((0.18 + 0.1 * nz - np.abs(xx)) / 0.08, 0, 1)
    streak = (np.sin(y * 0.35 + xx * 3 + nz * 6) * 0.5 + 0.5) ** 4 * body
    drops = np.zeros_like(xx)
    rnd = np.random.default_rng(8)
    for _ in range(24):
        cx, cy, s = rnd.uniform(4, w - 4), rnd.uniform(0, h), rnd.uniform(1.5, 3)
        drops = np.maximum(drops, np.clip(1 - np.hypot(x - cx, y - cy) / s, 0, 1) * (np.abs(xx) > 0.5))
    v = np.clip(body * 0.6 + core + streak * 0.6 + drops, 0, 1)
    save_add(_rgba(v, PALE, ACID, core + streak), 'jet.png')


def flaque():
    """Flaque d'acide (256, translucide) : nappe irreguliere vert vif, bord sombre ronge, bulles claires, reflets."""
    n = 256
    r, a = _polar(n)
    nz = _noise(n, 40)
    edge_r = 0.78 + 0.1 * np.sin(a * 5 + 1) + 0.06 * np.sin(a * 11) + 0.08 * (nz - 0.5)
    inside = np.clip((edge_r - r) / 0.03, 0, 1)
    rim = np.clip(1 - np.abs(r - edge_r + 0.03) / 0.04, 0, 1) * inside
    out = np.zeros((n, n, 4), np.float32)
    k = np.clip(0.45 + 0.55 * nz, 0, 1)[..., None]
    out[..., :3] = np.array((60, 150, 20), np.float32) * (1 - k) + np.array((170, 240, 60), np.float32) * k
    out[..., :3] = out[..., :3] * (1 - rim[..., None]) + np.array((30, 60, 10), np.float32) * rim[..., None]
    bub = _drops(n, 60, 2, 7, 0.0, 0.7, 11)
    ring = np.clip(bub - _blur(bub, 1.2) * 1.2, 0, 1)
    out[..., :3] = out[..., :3] * (1 - ring[..., None]) + np.array((236, 255, 190), np.float32) * ring[..., None]
    out[..., 3] = inside * (170 + 60 * rim + 25 * ring)
    save(out, 'flaque.png')


def geyser():
    """Geyser (64 x 256, additif, v = 1 en bas) : colonne d'acide plus large et mousseuse en haut, coeur clair, ecume."""
    w, h = 64, 256
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    t = 1 - y / (h - 1)                              # 0 en bas, 1 en haut
    xx = (x - (w - 1) / 2) / (w / 2)
    nz = _noise((h, w), 20)
    width = 0.35 + 0.45 * t + 0.25 * (nz - 0.5)
    body = np.clip((width - np.abs(xx)) / 0.1, 0, 1) * np.clip((1.0 - t) / 0.15 + 0.2, 0, 1)
    core = np.clip((0.15 + 0.1 * (1 - t) - np.abs(xx)) / 0.08, 0, 1) * (t < 0.85)
    foam = (nz > 0.6) * body * t
    v = np.clip(body * 0.65 + core + foam * 0.8, 0, 1)
    save_add(_rgba(v, PALE, ACID, core + foam), 'geyser.png')


def bulle():
    """Pellicule de bulle (128, additif, repetee sur une sphere) : moires irisees vert-jaune-violet, reflets."""
    n = 128
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    nz = _noise(n, 32)
    bands = np.sin((x + y) * 0.12 + nz * 9) * 0.5 + 0.5
    out = np.zeros((n, n, 4), np.float32)
    c1, c2, c3 = np.array((140, 240, 60), np.float32), np.array((240, 255, 150), np.float32), np.array((170, 110, 230), np.float32)
    k = bands[..., None]
    out[..., :3] = c1 * (1 - k) + c2 * k
    v3 = np.clip((nz - 0.65) * 4, 0, 1)[..., None]
    out[..., :3] = out[..., :3] * (1 - v3) + c3 * v3
    out[..., 3] = (0.25 + 0.45 * bands ** 3 + 0.3 * v3[..., 0]) * 255
    save_add(out, 'bulle.png')


def vague():
    """Vague d'acide (256, additif) : bourrelet d'ecume au bord exterieur, trainee qui s'estompe vers le centre, gouttes."""
    n = 256
    r, a = _polar(n)
    nz = _noise(n, 30)
    crest = np.clip(1 - np.abs(r - 0.9 - 0.02 * np.sin(a * 20 + nz * 4)) / 0.035, 0, 1)
    trail = np.clip((r - 0.55) / 0.35, 0, 1) * (r < 0.92) * (0.3 + 0.4 * nz)
    foam = (nz > 0.62) * np.clip(1 - np.abs(r - 0.86) / 0.06, 0, 1)
    v = np.clip(crest + trail + foam, 0, 1)
    save_add(_rgba(v, PALE, ACID, crest + foam), 'vague.png')


def bain():
    """Surface d'un bain de reactif (256, translucide, blanc : teinte au rendu) : rides concentriques, reflets, bord net."""
    n = 256
    r, a = _polar(n)
    nz = _noise(n, 36)
    inside = np.clip((0.96 - r) / 0.02, 0, 1)
    ripples = np.sin(r * 38 - nz * 4) * 0.5 + 0.5
    out = np.zeros((n, n, 4), np.float32)
    lum = (0.55 + 0.3 * ripples ** 2 + 0.15 * nz)[..., None]
    out[..., :3] = np.array(WHITE, np.float32) * lum
    spec = np.clip(1 - np.hypot(r * np.cos(a) + 0.3, r * np.sin(a) + 0.35) / 0.18, 0, 1)
    out[..., :3] = np.clip(out[..., :3] + spec[..., None] * 120, 0, 255)
    rim = np.clip(1 - np.abs(r - 0.93) / 0.03, 0, 1)
    out[..., 3] = inside * (175 + 60 * rim)
    save(out, 'bain.png')


def cercle():
    """Cercle alchimique d'un bain (256, additif, blanc) : double cercle, triangle, carre, symboles aux pointes."""
    n = 256

    def dr(d):
        c = n / 2
        for rr, wd in ((124, 3), (112, 2), (70, 2)):
            d.ellipse([c - rr, c - rr, c + rr, c + rr], outline=255, width=wd)
        pts = [(c + math.cos(math.radians(-90 + k * 120)) * 112, c + math.sin(math.radians(-90 + k * 120)) * 112) for k in range(3)]
        d.polygon(pts, outline=255, width=2)
        pts2 = [(c + math.cos(math.radians(-90 + 60 + k * 120)) * 112, c + math.sin(math.radians(-90 + 60 + k * 120)) * 112) for k in range(3)]
        d.polygon(pts2, outline=255, width=2)
        for k in range(6):
            ang = math.radians(-90 + k * 60)
            x, y = c + math.cos(ang) * 118, c + math.sin(ang) * 118
            d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=0, outline=255, width=2)
            d.line([(x, y - 4), (x, y + 4)], fill=255, width=2)
        for k in range(36):
            ang = math.radians(k * 10)
            d.line([(c + math.cos(ang) * 102, c + math.sin(ang) * 102), (c + math.cos(ang) * 108, c + math.sin(ang) * 108)], fill=255, width=1)
    m = _mask(n, dr)
    v = np.clip(m + _blur(m, 3) * 0.6, 0, 1)
    save_add(_rgba(v, WHITE, (200, 200, 200), m), 'cercle.png')


def dome():
    """Enveloppe de pH (128, additif, blanc) : treillis hexagonal lumineux, cellules a peine voilees."""
    n = 128
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    s = 16.0
    q = (x * math.sqrt(3) / 3 - y / 3) / s
    rr = y * 2 / 3 / s
    cx, cz = q, rr
    cy = -cx - cz
    rx, ry, rz = np.round(cx), np.round(cy), np.round(cz)
    dx, dy, dz = np.abs(rx - cx), np.abs(ry - cy), np.abs(rz - cz)
    d = np.maximum(np.maximum(dx, dy), dz)
    line = np.clip(1 - np.abs(d - 0.5) / 0.08, 0, 1)
    v = np.clip(line + 0.12, 0, 1)
    save_add(_rgba(v, WHITE, (200, 200, 200), line), 'dome.png')


def enduit():
    """Enduit de reactif (128, additif, blanc) : petit cercle de quatre symboles qui tourne aux pieds de qui en est couvert."""
    n = 128

    def dr(d):
        c = n / 2
        d.ellipse([c - 60, c - 60, c + 60, c + 60], outline=255, width=3)
        d.ellipse([c - 44, c - 44, c + 44, c + 44], outline=255, width=2)
        for k in range(4):
            ang = math.radians(45 + k * 90)
            x, y = c + math.cos(ang) * 52, c + math.sin(ang) * 52
            if k % 2:
                d.polygon([(x, y - 7), (x - 7, y + 6), (x + 7, y + 6)], outline=255, width=2)
            else:
                d.ellipse([x - 6, y - 6, x + 6, y + 6], outline=255, width=2)
                d.point((x, y), fill=255)
    m = _mask(n, dr)
    v = np.clip(m + _blur(m, 2.5) * 0.7, 0, 1)
    save_add(_rgba(v, WHITE, (200, 200, 200), m), 'enduit.png')


def fiole_tir():
    """Fiole lancee (32, translucide) : ballon de verre plein de vitriol, col et bouchon de liege, reflet."""
    n = 32

    def body(d):
        d.ellipse([7, 12, 25, 30], fill=255)
        d.rectangle([13, 4, 19, 14], fill=255)
    m = _mask(n, body)
    out = np.zeros((n, n, 4), np.float32)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    liquid = (y > 17) & (m > 0.5)
    out[..., :3] = (120, 150, 140)
    out[liquid, :3] = (150, 230, 50)
    out[(y < 7) & (m > 0.5), :3] = (140, 96, 56)
    hl = (np.hypot(x - 12, y - 18) < 2.2)
    out[hl & (m > 0.5), :3] = (240, 255, 220)
    out[..., 3] = m * 255
    save(out, 'fiole_tir.png')


def oeuf_alchimere():
    shell = [(24, 20, 10), (70, 54, 22), (150, 116, 44), (210, 176, 90)]
    mark = [(x, 10, (162, 220, 52)) for x in range(5, 11)] + [(7, y, (162, 220, 52)) for y in range(5, 10)] + [(8, y, (162, 220, 52)) for y in range(5, 10)]
    oeuf('alchimere', shell, [(162, 220, 52), (160, 88, 214), (200, 210, 220)], mark)


if __name__ == '__main__':
    impact()
    jet()
    flaque()
    geyser()
    bulle()
    vague()
    bain()
    cercle()
    dome()
    enduit()
    fiole_tir()
    oeuf_alchimere()
    planche('alchimere', [os.path.join(D, n) for n in ('impact.png', 'jet.png', 'flaque.png', 'geyser.png', 'bulle.png', 'vague.png', 'bain.png',
                                                      'cercle.png', 'dome.png', 'enduit.png', 'fiole_tir.png')])
