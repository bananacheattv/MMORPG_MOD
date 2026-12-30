#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets de Jadeon (Temple de Jade) : empreinte de paume (cercle), dragon d'esprit (tete et ecailles), porte de
lune (cercle des neuf portes), anneau de jade (onde du sceptre), petale tranchant, regard de l'empereur (secteur de rayons d'or),
gangue de jade (petrification), mandala de meditation, disque bi lance, oeuf d'apparition.
Usage : python art/boss_donjons/textures_jadeon.py"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from textures_commun import ent_dir, oeuf, planche

JADE = (40, 170, 100)
PALE = (200, 255, 222)
GOLD = (255, 214, 110)
D = ent_dir('jadeon')
RNG = np.random.default_rng(50)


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


def _mask(n, draw):
    im = Image.new('L', (n, n), 0)
    draw(ImageDraw.Draw(im))
    return np.asarray(im, np.float32) / 255


def paume():
    """Empreinte de paume (256, additif) : anneau de nuages, grande main ouverte gravee de lignes d'or, au centre."""
    n = 256
    r, a = _polar(n)
    ring = np.clip(1 - np.abs(r - 0.93) / 0.02, 0, 1) + np.clip(1 - np.abs(r - 0.86 - 0.02 * np.sin(a * 12)) / 0.012, 0, 1) * 0.8

    def hand(d):
        d.ellipse([78, 104, 178, 214], fill=255)
        for x, top, w in ((86, 46, 22), (110, 26, 22), (134, 28, 22), (158, 50, 20)):
            d.rounded_rectangle([x, top, x + w, 130], radius=10, fill=255)
        d.polygon([(80, 170), (64, 120), (46, 104), (40, 112), (60, 160), (84, 196)], fill=255)
    hm = _mask(n, hand)
    edge = np.clip((hm - _blur(hm, 2.5)) * 4, 0, 1)
    lines = _mask(n, lambda d: [d.arc([96, 120, 170, 190], 200, 330, fill=255, width=3), d.arc([90, 140, 160, 200], 190, 300, fill=255, width=3),
                                d.line([(128, 150), (128, 205)], fill=255, width=3)])
    v = np.clip(ring + hm * 0.28 + edge + lines * hm * 0.8 + _blur(edge, 4) * 0.6, 0, 1)
    save_add(_rgba(v, GOLD, JADE, ring + edge + lines), 'paume.png')


def dragon_tete():
    """Tete du dragon d'esprit (128, additif) : profil de dragon de jade, crins, cornes, moustaches, oeil d'or."""
    n = 128

    def head(d):
        d.polygon([(10, 70), (40, 52), (78, 46), (108, 54), (122, 66), (112, 74), (92, 76), (110, 84), (100, 92), (70, 90), (40, 88), (14, 82)], fill=255)
        d.polygon([(60, 48), (72, 18), (78, 22), (70, 48)], fill=230)
        d.polygon([(48, 52), (52, 24), (58, 26), (56, 52)], fill=230)
        for k in range(6):
            d.polygon([(14 + k * 6, 66), (4 + k * 6, 40 + k * 2), (20 + k * 6, 60)], fill=200)
    core = _mask(n, head)
    feat = _mask(n, lambda d: [d.ellipse([84, 56, 94, 64], fill=255), d.line([(108, 70), (126, 96), (120, 116)], fill=255, width=2),
                               d.line([(100, 72), (112, 104), (100, 124)], fill=255, width=2), d.line([(92, 86), (68, 86)], fill=255, width=2)])
    rim = np.clip((core - _blur(core, 2)) * 4, 0, 1)
    scales = (np.sin(np.mgrid[0:n, 0:n][1] * 0.9) * np.sin(np.mgrid[0:n, 0:n][0] * 0.9) > 0.5) * core * 0.3
    v = np.clip(core * 0.55 + rim + feat + scales + _blur(core, 6) * 0.5, 0, 1)
    save_add(_rgba(v, PALE, JADE, rim + feat * 1.5), 'dragon_tete.png')


def ecailles():
    """Corps du dragon (64x256, additif, se repete le long du corps) : ecailles en ecusson, crete d'or, bords flous."""
    w, h = 64, 256
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    xx = (x - (w - 1) / 2) / (w / 2)
    body = np.clip(1 - np.abs(xx) ** 3, 0, 1)
    sc = ((y + np.abs(xx) * 10) % 16) / 16
    scale_edge = np.clip(1 - np.abs(sc - 0.1) / 0.08, 0, 1) * body
    crest = np.clip(1 - np.abs(xx) / 0.08, 0, 1) * (np.sin(y * 0.4) * 0.5 + 0.5)
    v = np.clip(body * 0.5 + scale_edge * 0.8 + crest, 0, 1)
    out = _rgba(v, PALE, JADE, scale_edge)
    out[..., :3] = out[..., :3] * (1 - crest[..., None]) + np.array(GOLD, np.float32) * crest[..., None]
    save_add(out, 'ecailles.png')


def porte():
    """Porte de lune (256, additif) : cercle de la porte (double anneau), carreaux de treillis, huit sceaux sur le pourtour."""
    n = 256
    r, a = _polar(n)
    ring = np.clip(1 - np.abs(r - 0.92) / 0.03, 0, 1) + np.clip(1 - np.abs(r - 0.8) / 0.015, 0, 1)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    lattice = ((np.abs(((x + y) / 18) % 1 - 0.5) < 0.05) | (np.abs(((x - y) / 18) % 1 - 0.5) < 0.05)) * (r < 0.78) * 0.45
    seals = np.zeros_like(r)
    for k in range(8):
        ak = k * math.pi / 4
        cx, cy = math.cos(ak) * 0.86, math.sin(ak) * 0.86
        dx, dy = (x - (n - 1) / 2) / (n / 2) - cx, (y - (n - 1) / 2) / (n / 2) - cy
        seals += (np.maximum(np.abs(dx), np.abs(dy)) < 0.045) * 1.0
    fill = np.clip(1 - r, 0, 1) ** 1.4 * 0.22 * (r < 0.92)
    v = np.clip(ring + lattice + seals + fill + _blur(ring, 3) * 0.5, 0, 1)
    save_add(_rgba(v, PALE, JADE, ring + seals), 'porte.png')


def anneau():
    """Anneau de jade (256, additif) : anneau epais grave de motifs a la grecque, halo."""
    n = 256
    r, a = _polar(n)
    band = np.clip(1 - np.abs(r - 0.86) / 0.06, 0, 1)
    meander = ((np.sin(a * 48) > 0) ^ (np.abs(r - 0.86) < 0.02)) * band * 0.5
    edge = np.clip(1 - np.abs(r - 0.92) / 0.012, 0, 1) + np.clip(1 - np.abs(r - 0.8) / 0.012, 0, 1)
    halo = np.clip(1 - np.abs(r - 0.86) / 0.18, 0, 1) ** 2 * 0.4
    v = np.clip(band * 0.6 + meander + edge + halo, 0, 1)
    save_add(_rgba(v, PALE, JADE, edge + meander), 'anneau.png')


def petale():
    """Petale tranchant (64, additif) : petale de lotus effile, nervure claire, pointe rose."""
    n = 64

    def p(d):
        d.polygon([(32, 2), (44, 20), (46, 40), (32, 62), (18, 40), (20, 20)], fill=255)
    core = _mask(n, p)
    vein = _mask(n, lambda d: d.line([(32, 6), (32, 58)], fill=255, width=2))
    rim = np.clip((core - _blur(core, 1.5)) * 4, 0, 1)
    v = np.clip(core * 0.5 + rim + vein * core + _blur(core, 4) * 0.5, 0, 1)
    out = _rgba(v, PALE, JADE, rim + vein)
    tip = np.clip(1 - np.mgrid[0:n, 0:n][0] / 22.0, 0, 1)
    out[..., 0] = out[..., 0] * (1 - tip) + 255 * tip
    out[..., 1] = out[..., 1] * (1 - tip * 0.4)
    save_add(out, 'petale.png')


def regard():
    """Regard de l'empereur (256, additif) : secteur de 70 degres vers le haut, rayons d'or qui partent du sommet, bord net."""
    n = 256
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    dx, dy = (x - (n - 1) / 2) / (n / 2), (n - 1 - y) / n            # sommet en bas au centre
    r = np.hypot(dx, dy)
    ang = np.arctan2(dx, dy)
    sector = (np.abs(ang) < math.radians(35)) & (r < 0.98)
    rays = (np.sin(ang * 60 + _noise(n, 40) * 3) * 0.5 + 0.5) ** 6 * sector
    edge = np.clip(1 - np.abs(np.abs(ang) - math.radians(35)) / 0.02, 0, 1) * (r < 0.98)
    arc = np.clip(1 - np.abs(r - 0.96) / 0.015, 0, 1) * (np.abs(ang) < math.radians(35))
    fill = sector * (0.18 + 0.2 * (1 - r))
    v = np.clip(rays * 0.6 + edge + arc + fill, 0, 1)
    save_add(_rgba(v, (255, 240, 170), GOLD, edge + arc + rays), 'regard.png')


def petrif():
    """Gangue de jade (128, translucide) : cristaux de jade dresses qui enserrent, reflets clairs, base opaque."""
    n = 128
    out = np.zeros((n, n, 4), np.float32)
    rnd = np.random.default_rng(7)
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k in range(14):
        x = rnd.uniform(4, n - 4)
        top = rnd.uniform(10, 70)
        w = rnd.uniform(8, 16)
        shade = int(rnd.uniform(0, 3))
        col = [(28, 120, 70), (44, 160, 96), (70, 196, 130)][shade]
        d.polygon([(x - w / 2, n), (x - w / 2, top + w), (x, top), (x + w / 2, top + w), (x + w / 2, n)], fill=col + (230,))
        d.line([(x - w / 4, n), (x - w / 4, top + w), (x, top + 2)], fill=(190, 250, 216, 240), width=2)
    out = np.asarray(im, np.float32)
    save(out, 'petrif.png')


def mandala():
    """Mandala de meditation (256, additif) : lotus a huit petales, anneaux de trigrammes, rayons."""
    n = 256
    r, a = _polar(n)
    petals = np.clip(1 - np.abs(r - (0.3 + 0.22 * np.abs(np.cos(a * 4)))) / 0.018, 0, 1) * (r < 0.56)
    inner = np.clip(1 - np.abs(r - (0.2 + 0.1 * np.abs(np.cos(a * 4 + math.pi / 4)))) / 0.015, 0, 1) * (r < 0.32)
    rings = sum(np.clip(1 - np.abs(r - rr) / 0.01, 0, 1) for rr in (0.62, 0.74, 0.95))
    tri = np.zeros_like(r)
    for k in range(8):
        ak = k * math.pi / 4
        rel = np.abs(((a - ak + math.pi) % (2 * math.pi)) - math.pi)
        for j, rr in enumerate((0.66, 0.68, 0.70)):
            broken = (k + j) % 2 == 0
            seg = (rel < 0.16) & ~((rel < 0.03) & broken)
            tri += seg * np.clip(1 - np.abs(r - rr) / 0.006, 0, 1)
    rays = (np.abs(np.sin(a * 16)) > 0.985) * (r > 0.76) * (r < 0.93) * 0.8
    v = np.clip(petals + inner + rings + tri + rays + np.clip(1 - r, 0, 1) * 0.12, 0, 1)
    save_add(_rgba(v, GOLD, JADE, rings + tri + rays), 'mandala.png')


def disque_tir():
    """Disque bi lance (64, translucide) : jade vert sombre, anneaux graves, grains en relief, trou central, liseré d'or."""
    n = 64
    r, a = _polar(n)
    out = np.zeros((n, n, 4), np.float32)
    disc = (r < 0.96) & (r > 0.3)
    base = np.array([30, 130, 80], np.float32)
    lit = np.array([110, 214, 150], np.float32)
    k = np.clip(0.5 + 0.5 * np.cos(a - 0.8) * 0.6 + (np.sin(r * 40) > 0.6) * 0.3, 0, 1)
    out[..., :3] = base * (1 - k[..., None]) + lit * k[..., None]
    gold = (np.abs(r - 0.93) < 0.04) | (np.abs(r - 0.33) < 0.04)
    out[gold, :3] = (240, 200, 90)
    out[..., 3] = disc * 255 + gold * 255
    save(np.clip(out, 0, 255), 'disque_tir.png')


def oeuf_jadeon():
    shell = [(8, 40, 26), (18, 84, 54), (42, 142, 92), (108, 203, 146)]
    mark = [(x, 6, (240, 200, 90)) for x in range(5, 11)] + [(7, y, (200, 255, 222)) for y in range(7, 12)] + [(8, y, (200, 255, 222)) for y in range(7, 12)]
    oeuf('jadeon', shell, [(240, 200, 90), (200, 255, 222), (164, 32, 38)], mark)


if __name__ == '__main__':
    paume()
    dragon_tete()
    ecailles()
    porte()
    anneau()
    petale()
    regard()
    petrif()
    mandala()
    disque_tir()
    oeuf_jadeon()
    planche('jadeon', [os.path.join(D, n) for n in ('paume.png', 'dragon_tete.png', 'ecailles.png', 'porte.png', 'anneau.png', 'petale.png',
                                                   'regard.png', 'petrif.png', 'mandala.png', 'disque_tir.png')])
