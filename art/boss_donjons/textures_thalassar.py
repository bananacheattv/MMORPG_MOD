#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets de Thalassar (Temple Englouti) : gerbe de la morsure (impact), trombe d'eau (ruban), tourbillon
(spirale translucide), queue qui jaillit (silhouette de nageoire caudale), bloc de corail (billboard), raz-de-maree (anneau),
gouffre des abysses (vortex sombre a bord lumineux), oeuf d'apparition.
Usage : python art/boss_donjons/textures_thalassar.py"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from textures_commun import ent_dir, oeuf, planche

CYAN = (82, 226, 238)
FOAM = (226, 252, 255)
DEEP = (14, 48, 66)
WHITE = (255, 255, 255)
D = ent_dir('thalassar')
RNG = np.random.default_rng(65)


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
    """Gerbe d'eau de la morsure (256, additif) : couronne d'eclaboussures, rides, gouttes projetees, ecume au centre."""
    n = 256
    r, a = _polar(n)
    nz = _noise(n, 28)
    crown = np.clip(1 - np.abs(r - 0.55 - 0.08 * np.sin(a * 9 + nz * 3)) / 0.07, 0, 1)
    rays = np.clip(np.sin(a * 17 + nz * 5) * 0.5 + 0.5, 0, 1) ** 6 * np.clip((r - 0.4) / 0.2, 0, 1) * (r < 0.85)
    ripples = (np.sin(r * 40) * 0.5 + 0.5) ** 3 * (r < 0.5) * 0.5
    drops = _drops(n, 46, 2, 6, 0.5, 0.95, 4)
    foam = np.clip((0.22 - r) / 0.06, 0, 1) * (0.5 + 0.5 * nz)
    v = np.clip(crown + rays * 0.8 + ripples + drops * 0.9 + foam, 0, 1)
    save_add(_rgba(v, FOAM, CYAN, crown + foam + drops * 0.5), 'impact.png')


def trombe():
    """Trombe d'eau (64 x 256, additif, defile) : mur d'eau turbulent, coeur d'ecume, filets qui ruissellent."""
    w, h = 64, 256
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    xx = (x - (w - 1) / 2) / (w / 2)
    nz = _noise((h, w), 20)
    width = 0.6 + 0.3 * nz
    body = np.clip((width - np.abs(xx)) / 0.15, 0, 1)
    core = np.clip((0.2 + 0.12 * nz - np.abs(xx)) / 0.1, 0, 1)
    streak = (np.sin(y * 0.3 + xx * 4 + nz * 7) * 0.5 + 0.5) ** 5 * body
    foam = (nz > 0.62) * body
    v = np.clip(body * 0.55 + core * 0.9 + streak * 0.7 + foam * 0.6, 0, 1)
    save_add(_rgba(v, FOAM, CYAN, core + streak + foam), 'trombe.png')


def tourbillon():
    """Tourbillon (256, translucide) : eau sombre qui s'enroule en spirale vers un oeil noir, bras d'ecume, bord net."""
    n = 256
    r, a = _polar(n)
    nz = _noise(n, 30)
    inside = np.clip((0.96 - r) / 0.03, 0, 1)
    sp = np.sin(a * 3 + r * 16 + nz * 2) * 0.5 + 0.5
    arms = sp ** 6
    out = np.zeros((n, n, 4), np.float32)
    k = np.clip(r * 1.1, 0, 1)[..., None]
    out[..., :3] = np.array((4, 14, 24), np.float32) * (1 - k) + np.array((30, 100, 130), np.float32) * k
    out[..., :3] = out[..., :3] * (1 - arms[..., None]) + np.array((200, 240, 250), np.float32) * arms[..., None] * np.clip(r * 1.4, 0, 1)[..., None]
    rim = np.clip(1 - np.abs(r - 0.93) / 0.04, 0, 1)
    out[..., :3] = out[..., :3] * (1 - rim[..., None]) + np.array(FOAM, np.float32) * rim[..., None]
    out[..., 3] = inside * (150 + 60 * arms + 40 * rim) * np.clip(r * 3, 0.6, 1)
    save(out, 'tourbillon.png')


def queue():
    """Nageoire caudale qui jaillit du sol (128 x 256, translucide, v = 1 en bas) : pedoncule sombre a ecailles, lobes
    membraneux a rayons, liseres lumineux, eau qui ruisselle."""
    w, h = 128, 256

    def dr(d):
        d.polygon([(48, 255), (80, 255), (74, 140), (54, 140)], fill=255)                 # pedoncule
        d.polygon([(50, 160), (14, 110), (0, 30), (6, 4), (36, 40), (64, 100), (92, 40), (122, 4), (128, 30), (114, 110), (78, 160)], fill=255)
    m = _mask(w, dr, (w, h))
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    nz = _noise((h, w), 16)
    out = np.zeros((h, w, 4), np.float32)
    k = np.clip(0.4 + 0.6 * nz, 0, 1)[..., None]
    out[..., :3] = np.array((10, 34, 50), np.float32) * (1 - k) + np.array((40, 104, 130), np.float32) * k
    rays = ((np.abs(np.arctan2(x - 64, 160 - y) * 12) % 1.0) < 0.18) * (y < 150)
    out[rays, :3] *= 0.55
    edge = np.clip(m - _blur(m, 1.5) * 1.05, 0, 1) * 3
    out[..., :3] = out[..., :3] * (1 - np.clip(edge, 0, 1)[..., None]) + np.array(CYAN, np.float32) * np.clip(edge, 0, 1)[..., None]
    scales = ((np.sin(x * 0.8) + np.sin(y * 0.8)) > 1.4) * (y > 150)
    out[scales, :3] = out[scales, :3] * 0.6 + np.array((80, 160, 180), np.float32) * 0.4
    out[..., 3] = m * 255
    save(out, 'queue.png')


def corail():
    """Bloc de corail qui tombe (64, translucide) : roche rose-rouge ramifiee, pores, arete claire."""
    n = 64
    rnd = np.random.default_rng(3)

    def dr(d):
        d.ellipse([10, 26, 54, 58], fill=255)
        for k in range(5):
            x0 = 14 + k * 9
            d.polygon([(x0 - 3, 34), (x0 + rnd.integers(-6, 7), rnd.integers(4, 14)), (x0 + 4, 34)], fill=255)
            d.ellipse([x0 - 5 + rnd.integers(-6, 7) // 2, rnd.integers(2, 12) - 2, x0 + 3, rnd.integers(12, 18)], fill=255)
    m = _mask(n, dr)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    nz = _noise(n, 10)
    out = np.zeros((n, n, 4), np.float32)
    k = np.clip(nz, 0, 1)[..., None]
    out[..., :3] = np.array((150, 50, 50), np.float32) * (1 - k) + np.array((240, 120, 100), np.float32) * k
    pores = _drops(n, 30, 0.8, 1.6, 0.0, 0.9, 5)
    out[..., :3] = out[..., :3] * (1 - pores[..., None] * 0.6)
    out[..., 3] = m * 255
    save(out, 'corail.png')


def vague():
    """Raz-de-maree (256, additif) : crete d'ecume au bord, eau qui s'estompe vers le centre, embruns."""
    n = 256
    r, a = _polar(n)
    nz = _noise(n, 26)
    crest = np.clip(1 - np.abs(r - 0.9 - 0.025 * np.sin(a * 24 + nz * 5)) / 0.04, 0, 1)
    trail = np.clip((r - 0.5) / 0.4, 0, 1) * (r < 0.93) * (0.25 + 0.45 * nz)
    foam = (nz > 0.6) * np.clip(1 - np.abs(r - 0.85) / 0.07, 0, 1)
    spray = _drops(n, 50, 1.5, 3.5, 0.9, 0.99, 6)
    v = np.clip(crest + trail + foam + spray, 0, 1)
    save_add(_rgba(v, FOAM, CYAN, crest + foam + spray), 'vague.png')


def abysse():
    """Gouffre des abysses (256, additif) : spirale de lueurs cyan qui plonge vers le centre noir, anneau d'ecume, plancton."""
    n = 256
    r, a = _polar(n)
    nz = _noise(n, 30)
    sp = (np.sin(a * 4 - np.log(r + 0.05) * 7 + nz * 2) * 0.5 + 0.5) ** 4
    arms = sp * np.clip((r - 0.12) / 0.3, 0, 1) * (r < 0.95)
    rim = np.clip(1 - np.abs(r - 0.92) / 0.035, 0, 1)
    plank = _drops(n, 70, 0.8, 1.8, 0.15, 0.95, 9)
    v = np.clip(arms * 0.8 + rim + plank, 0, 1)
    save_add(_rgba(v, FOAM, CYAN, rim + plank), 'abysse.png')


def film():
    """Pellicule d'eau de la bulle d'abysse (128, additif, repetee sur une sphere) : moires cyan, reflets clairs, plancton."""
    n = 128
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    nz = _noise(n, 32)
    bands = np.sin((x * 0.7 + y) * 0.1 + nz * 8) * 0.5 + 0.5
    out = np.zeros((n, n, 4), np.float32)
    k = bands[..., None]
    out[..., :3] = np.array((20, 110, 140), np.float32) * (1 - k) + np.array((170, 250, 255), np.float32) * k
    plank = _drops(n, 30, 0.6, 1.2, 0.0, 1.4, 12)
    out[..., :3] = np.clip(out[..., :3] + plank[..., None] * 200, 0, 255)
    out[..., 3] = (0.18 + 0.4 * bands ** 4 + 0.6 * plank) * 255
    save_add(out, 'bulle_film.png')


def oeuf_thalassar():
    shell = [(4, 16, 26), (14, 48, 66), (32, 88, 112), (72, 144, 166)]
    mark = [(x, 9, (232, 192, 96)) for x in range(5, 11)] + [(5, 8, (232, 192, 96)), (8, 7, (232, 192, 96)), (10, 8, (232, 192, 96)), (8, 11, (82, 226, 238))]
    oeuf('thalassar', shell, [(82, 226, 238), (160, 240, 250), (232, 192, 96)], mark)


if __name__ == '__main__':
    impact()
    trombe()
    tourbillon()
    queue()
    corail()
    vague()
    abysse()
    film()
    oeuf_thalassar()
    planche('thalassar', [os.path.join(D, n) for n in ('impact.png', 'trombe.png', 'tourbillon.png', 'queue.png', 'corail.png', 'vague.png', 'abysse.png')])
