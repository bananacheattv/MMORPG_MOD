#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets d'Ysolde (Manoir des Soupirs) : cercle de lustre (rosace de bal et flammes), brume de valse (bande),
brume glacee (flaque), onde de soupir, rideau de scene (velours et franges d'or), eventail de dentelle (secteur), faces de
lustre (or et pampilles), danseurs fantomes, main d'ombre, oeuf d'apparition.
Usage : python art/boss_donjons/textures_ysolde.py"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from textures_commun import ent_dir, oeuf, planche

TEAL = (54, 170, 176)
PALE = (210, 250, 246)
D = ent_dir('ysolde')
RNG = np.random.default_rng(45)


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



def cercle_lustre():
    """Cercle de lustre (256, additif) : anneau, rosace de parquet de bal a huit petales, couronne de petites flammes."""
    n = 256
    r, a = _polar(n)
    ring = np.clip(1 - np.abs(r - 0.93) / 0.022, 0, 1) + np.clip(1 - np.abs(r - 0.74) / 0.015, 0, 1) * 0.7
    petal = np.clip(1 - np.abs(r - (0.28 + 0.3 * np.abs(np.cos(a * 4)))) / 0.02, 0, 1) * (r < 0.62)
    flames = np.zeros_like(r)
    for k in range(16):
        ak = k * math.pi / 8
        cx, cy = math.cos(ak) * 0.835, math.sin(ak) * 0.835
        y, x = np.mgrid[0:n, 0:n].astype(np.float32)
        dx, dy = (x - (n - 1) / 2) / (n / 2) - cx, (y - (n - 1) / 2) / (n / 2) - cy
        flames += np.clip(1 - np.hypot(dx, dy) / 0.045, 0, 1) ** 1.5
    fill = np.clip(1 - r, 0, 1) ** 1.6 * 0.25 * (r < 0.95)
    v = np.clip(ring + petal + flames + fill + _blur(ring + flames, 3) * 0.6, 0, 1)
    save_add(_rgba(v, PALE, TEAL, ring + flames + petal), 'cercle_lustre.png')


def valse():
    """Brume de valse (32x256, additif, se repete) : bande de brume qui tourbillonne, filets clairs en spirale."""
    w, h = 32, 256
    x = (np.arange(w, dtype=np.float32) - (w - 1) / 2) / (w / 2)
    nz = _noise(256, 20)[:h, :w]
    edge = np.clip(1 - np.abs(x)[None, :] ** 2 * (0.8 + 0.5 * nz), 0, 1)
    swirl = np.clip(np.sin((np.arange(h)[:, None] / h * 14 + x[None, :] * 1.6 + nz * 2) * math.pi) * 0.5 + 0.5, 0, 1) ** 5
    core = np.clip(edge ** 2 * (0.3 + 0.8 * swirl), 0, 1)
    save_add(_rgba(np.clip(edge * (0.6 + 0.5 * nz), 0, 1), PALE, TEAL, core), 'valse.png')


def brume():
    """Brume glacee (256, additif) : nappe de brume spectrale aux bords effiloches, volutes."""
    n = 256
    r, a = _polar(n)
    nz = _noise(n, 30)
    shape = np.clip((0.82 + 0.25 * (nz - 0.5) * 2 - r) / 0.25, 0, 1)
    wisps = np.clip(np.sin((a * 3 + r * 9 + nz * 4)) * 0.5 + 0.5, 0, 1) ** 4
    v = np.clip(shape * (0.45 + 0.55 * wisps), 0, 1)
    save_add(_rgba(v, PALE, TEAL, wisps * shape), 'brume.png')


def onde_soupir():
    """Onde de soupir (256, additif) : anneau de volutes de brume, halo pale."""
    n = 256
    r, a = _polar(n)
    nz = _noise(n, 18)
    ring = np.clip(1 - np.abs(r - 0.88 - 0.03 * np.sin(a * 11 + nz * 4)) / 0.035, 0, 1)
    halo = np.clip(1 - np.abs(r - 0.8) / 0.16, 0, 1) ** 2 * (0.35 + 0.4 * nz)
    v = np.clip(ring + halo, 0, 1)
    save_add(_rgba(v, PALE, TEAL, ring), 'onde_soupir.png')


def rideau():
    """Rideau de scene (64x128, translucide) : velours lie-de-vin plisse, galon et franges d'or en bas, ombre en haut."""
    w, h = 64, 128
    x = np.arange(w, dtype=np.float32)
    fold = 0.5 + 0.5 * np.cos(x / w * 2 * math.pi * 4)
    base = np.array([70, 14, 40], np.float32)
    lit = np.array([150, 40, 86], np.float32)
    out = np.zeros((h, w, 4), np.float32)
    col = base[None] * (1 - fold[:, None]) + lit[None] * fold[:, None]
    out[..., :3] = col[None, :, :]
    yy = np.arange(h, dtype=np.float32)[:, None]
    out[..., :3] *= (0.55 + 0.45 * np.clip(yy / 30, 0, 1))[..., None]
    out[h - 16:h - 12, :, :3] = (220, 172, 60)
    out[h - 13, :, :3] = (255, 230, 140)
    for xx in range(w):
        ln = 9 + (xx * 7) % 4
        c = (236, 190, 80) if xx % 2 else (170, 120, 36)
        out[h - 12:h - 12 + ln, xx, :3] = c
        out[h - 12 + ln:, xx, 3] = 0
        out[:h - 12 + ln, xx, 3] = 245
    save(out, 'rideau.png')


def eventail():
    """Eventail de dentelle (256, additif) : secteur de 120 degres vers le haut, baguettes, resille, feston."""
    n = 256
    r, a = _polar(n)
    ang = np.arctan2(-((np.mgrid[0:n, 0:n][0] - (n - 1) / 2)), (np.mgrid[0:n, 0:n][1] - (n - 1) / 2))
    rel = np.abs(ang - math.pi / 2)
    sector = (rel < math.radians(60)) & (r < 0.95)
    ribs = np.clip(1 - np.abs(((rel / math.radians(10)) % 1) - 0.5) / 0.08, 0, 1) * sector
    lace = ((np.sin(r * 90) * np.sin(ang * 60)) > 0.6) * sector * 0.5
    scallop = np.clip(1 - np.abs(r - (0.9 + 0.03 * np.cos(rel * 36))) / 0.02, 0, 1) * (rel < math.radians(60))
    fill = sector * 0.22 * np.clip(r / 0.95, 0, 1)
    v = np.clip(ribs + lace + scallop + fill, 0, 1)
    save_add(_rgba(v, PALE, TEAL, ribs + scallop), 'eventail.png')


def lustre():
    """Faces de lustre (64, translucide) : armature d'or, pampilles de cristal, bougies."""
    n = 64
    out = np.zeros((n, n, 4), np.float32)
    out[..., :3] = (140, 100, 30)
    out[..., 3] = 255
    out[:4, :, :3] = (240, 200, 90)
    out[-4:, :, :3] = (90, 60, 16)
    for xx in range(4, n - 4, 8):
        for yy in range(8, n - 6):
            k = (yy - 8) % 10
            out[yy, xx:xx + 3, :3] = (230, 250, 255) if k < 2 else (150, 200, 220) if k < 6 else (90, 130, 160)
    save(out, 'lustre.png')


def danseur():
    """Danseurs fantomes (128, additif) : un couple qui valse, la dame en robe a paniers, halo spectral."""
    n = 128
    im = Image.new('L', (n, n), 0)
    d = ImageDraw.Draw(im)
    d.ellipse([40, 14, 56, 30], fill=255)
    d.polygon([(42, 30), (54, 30), (58, 50), (38, 50)], fill=255)
    d.polygon([(38, 48), (58, 48), (84, 108), (14, 108)], fill=255)
    d.polygon([(54, 34), (72, 38), (70, 44), (54, 42)], fill=255)
    d.ellipse([70, 10, 86, 26], fill=200)
    d.polygon([(68, 28), (88, 28), (86, 70), (70, 70)], fill=200)
    d.polygon([(70, 70), (77, 70), (74, 110), (68, 110)], fill=200)
    d.polygon([(79, 70), (86, 70), (90, 110), (83, 110)], fill=200)
    d.polygon([(68, 34), (56, 46), (60, 50), (70, 40)], fill=200)
    core = np.asarray(im.filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255
    v = np.clip(core * 0.8 + _blur(core, 7) * 0.9, 0, 1)
    save_add(_rgba(v, PALE, TEAL, core), 'danseur.png')


def ombre():
    """Main d'ombre (128, translucide) : main griffue de fumee noire qui jaillit du parquet, liseres spectraux."""
    n = 128
    im = Image.new('L', (n, n), 0)
    d = ImageDraw.Draw(im)
    d.polygon([(44, 127), (84, 127), (80, 70), (48, 70)], fill=255)
    d.ellipse([40, 50, 88, 86], fill=255)
    for k, (x, top) in enumerate(((44, 14), (56, 6), (68, 8), (80, 18))):
        d.polygon([(x - 5, 60), (x + 5, 60), (x + 2, top), (x - 1, top + 2)], fill=255)
    d.polygon([(40, 74), (46, 66), (22, 44), (20, 48)], fill=255)
    core = np.asarray(im, np.float32) / 255
    rim = np.clip((_blur(core, 3) - core) * 3, 0, 1) + np.clip((core - _blur(core, 2)) * 4, 0, 1)
    out = np.zeros((n, n, 4), np.float32)
    out[..., 0] = 8 + 60 * rim
    out[..., 1] = 6 + 180 * rim
    out[..., 2] = 12 + 180 * rim
    out[..., 3] = np.clip(core * 240 + rim * 160, 0, 255)
    save(out, 'ombre.png')


def oeuf_ysolde():
    shell = [(46, 10, 32), (90, 24, 62), (124, 36, 79), (174, 68, 126)]
    mark = [(x, 5, (114, 214, 214)) for x in range(5, 11)] + [(x, 6, (238, 242, 248)) for x in range(6, 10)]
    mark += [(7, y, (166, 174, 188)) for y in range(8, 12)] + [(8, y, (166, 174, 188)) for y in range(8, 12)]
    oeuf('ysolde', shell, [(114, 214, 214), (238, 242, 248), (220, 172, 60)], mark)


if __name__ == '__main__':
    cercle_lustre()
    valse()
    brume()
    onde_soupir()
    rideau()
    eventail()
    lustre()
    danseur()
    ombre()
    oeuf_ysolde()
    planche('ysolde', [os.path.join(D, n) for n in ('cercle_lustre.png', 'valse.png', 'brume.png', 'onde_soupir.png', 'rideau.png',
                                                   'eventail.png', 'lustre.png', 'danseur.png', 'ombre.png')])
