# -*- coding: utf-8 -*-
"""Textures VFX du Coeur du Silence (Cite du Silence) : sarcelle pale des echos, pierre pale des mains, bronze verdi des
cloches. Additives pre-multipliees par l'alpha (save_add) ; translucides (save) pour les mains de pierre et les cloches."""
import math
import os

import numpy as np

from textures_commun import ent_dir, oeuf, planche
from textures_invictus import _polar, _blur, _rgba, _noise, _ssw, _bez
from textures_cyclone import _bolt_path, _draw_bolts

CORE = (214, 255, 248)
TEAL = (60, 200, 188)
DEEP = (20, 110, 110)
D = ent_dir('silence')


def save_add(a, name):
    a = a.astype(np.float32).copy()
    a[..., :3] *= a[..., 3:4] / 255.0
    from PIL import Image
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').save(os.path.join(D, name))


def save(a, name):
    from PIL import Image
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').save(os.path.join(D, name))


def onde():
    """Onde d'echo (256, additif) : anneau net, trois rides qui le suivent a l'interieur, bord qui se dechire par endroits."""
    n = 256
    r, a = _polar(n)
    brk = 0.55 + 0.45 * np.clip(_noise(n, 18) * 1.6 - 0.2, 0, 1)
    ring = np.clip(1 - np.abs(r - 0.86) / 0.03, 0, 1)
    rides = sum(np.clip(1 - np.abs(r - (0.86 - 0.09 * k)) / 0.016, 0, 1) * (0.5 / k) for k in (1, 2, 3))
    glow = np.clip(1 - np.abs(r - 0.86) / 0.12, 0, 1) ** 2 * 0.35
    v = np.clip((ring + rides + glow) * brk, 0, 1)
    save_add(_rgba(v, CORE, TEAL, ring), 'onde.png')


def mur():
    """Mur d'echo (256 x 128, additif, raccord en u) : voile vitreux, fines stries verticales qui refractent, rides
    horizontales qui montent, pied plus lumineux."""
    w, h = 256, 128
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = x / w, y / h
    rnd = np.random.default_rng(21)
    s = np.zeros((h, w), np.float32)
    for _ in range(22):
        u0, th = rnd.uniform(0, 1), rnd.uniform(0.002, 0.006)
        du = np.minimum(np.abs(u - u0), 1 - np.abs(u - u0))
        s += np.exp(-(du / th) ** 2) * rnd.uniform(0.25, 0.7) * (0.6 + 0.4 * np.sin(v * rnd.uniform(6, 14) + rnd.uniform(0, 6)))
    rides = np.clip(np.sin(v * 2 * math.pi * 5 + np.sin(u * 2 * math.pi * 2) * 0.4) * 0.5 + 0.5, 0, 1) ** 12 * 0.22
    base = np.clip((v - 0.82) / 0.18, 0, 1) ** 2 * 0.9
    veil = 0.12
    fade = np.clip(v / 0.35, 0, 1)
    val = np.clip((s + rides + veil) * fade + base, 0, 1)
    save_add(_rgba(val, CORE, TEAL, s * 0.6 + base), 'mur.png')


def cible():
    """Cible (256, additif) : double anneau, tirets, petits signes « chut » (traits verticaux barres) sur le pourtour."""
    n = 256
    r, a = _polar(n)
    ring = np.clip(1 - np.abs(r - 0.84) / 0.03, 0, 1)
    dash = np.clip(1 - np.abs(r - 0.7) / 0.015, 0, 1) * (np.sin(a * 32) > 0)
    k = 8
    sec = (a % (2 * math.pi / k)) - math.pi / k
    glyph = (np.abs(sec) < 0.02) * (np.abs(r - 0.77) < 0.045) + (np.abs(sec) < 0.07) * (np.abs(r - 0.77) < 0.008)
    v = np.clip(ring + dash * 0.6 + glyph * 0.9, 0, 1)
    save_add(_rgba(v, CORE, TEAL, ring), 'cible.png')


def fissure():
    """Sol fendu (256, additif) : felures sarcelle qui partent du centre, lueur sourde au coeur."""
    n = 256
    rnd = np.random.default_rng(8)
    strokes = []
    for k in range(7):
        a = k / 7 * 2 * math.pi + rnd.uniform(-0.25, 0.25)
        L = rnd.uniform(0.6, 0.92) * n / 2
        p = _bolt_path(n / 2, n / 2, n / 2 + math.cos(a) * L, n / 2 + math.sin(a) * L, 0.07, rnd)
        strokes.append((p, 2.4))
        i = rnd.integers(len(p) // 3, len(p) - 2)
        bx, by = p[i]
        b = a + rnd.choice((-1, 1)) * rnd.uniform(0.5, 1.0)
        strokes.append((_bolt_path(bx, by, bx + math.cos(b) * L * 0.35, by + math.sin(b) * L * 0.35, 0.1, rnd), 1.3))
    c, g = _draw_bolts(n, n, strokes)
    r, _ = _polar(n)
    v = np.clip((c + g * 0.4) * np.clip(1.1 - r, 0, 1) + np.clip(1 - r / 0.25, 0, 1) ** 2 * 0.5, 0, 1)
    save_add(_rgba(v, CORE, TEAL, c), 'fissure.png')


def main_pierre():
    """Main de pierre (128 x 256, translucide, v = 0 en haut) : avant-bras qui sort du sol, paume large ouverte vers
    l'avant, quatre doigts epais a phalanges marquees, pouce ecarte ; pierre pale ombree, felures sarcelle."""
    w, h = 128, 256

    def dr(d, k):
        d.polygon([(38 * k, 256 * k), (36 * k, 170 * k), (26 * k, 120 * k), (102 * k, 120 * k), (92 * k, 170 * k), (90 * k, 256 * k)], fill=255)
        d.ellipse([22 * k, 100 * k, 106 * k, 150 * k], fill=255)                                       # paume
        for i, (x0, top, lean, wd) in enumerate(((34, 40, -12, 17), (54, 22, -4, 18), (74, 26, 4, 18), (93, 50, 12, 16))):
            pts = _bez([(x0, 116), (x0 + lean * 0.4, 70), (x0 + lean, top)], 10)
            d.line([(px * k, py * k) for px, py in pts], fill=255, width=int(wd * k), joint='curve')
            d.ellipse([(x0 + lean - wd / 2) * k, (top - wd / 2) * k, (x0 + lean + wd / 2) * k, (top + wd / 2) * k], fill=255)
        pts = _bez([(30, 150), (10, 132), (6, 100)], 10)
        d.line([(px * k, py * k) for px, py in pts], fill=255, width=int(16 * k), joint='curve')
        d.ellipse([-2 * k, 92 * k, 14 * k, 108 * k], fill=255)
    m = _ssw(w, h, dr)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    shade = np.clip(0.75 + 0.35 * (1 - x / w) - 0.2 * (y / h), 0.35, 1.15) * (0.82 + 0.18 * _noise((h, w), 10))
    knuck = np.zeros((h, w), np.float32)                                                            # plis des phalanges
    for yy in (60, 88):
        knuck += np.clip(1 - np.abs(y - yy - (x - 64) * 0.1) / 2.2, 0, 1) * (x > 22) * (x < 110)
    edge = np.clip(1 - m / 0.55, 0, 1) * (m > 0.02)                                                 # contour sombre
    rnd = np.random.default_rng(5)
    strokes = [(_bolt_path(rnd.uniform(44, 86), 250, rnd.uniform(34, 94), rnd.uniform(100, 150), 0.12, rnd), 1.6) for _ in range(4)]
    c, _g = _draw_bolts(w, h, strokes)
    out = np.zeros((h, w, 4), np.float32)
    for i, (col, gl) in enumerate(zip((196, 200, 190), TEAL)):
        base = col * shade * (1 - 0.35 * knuck) * (1 - 0.55 * edge)
        out[..., i] = base * (1 - c) + gl * c
    out[..., 3] = np.clip(m * 1.15, 0, 1) * 250
    save(out, 'main.png')


def chape():
    """Cloche de silence (256, translucide) : vraie cloche de bronze verdi (anse, epaule, taille, levre evasee),
    moulures claires, sceau du silence sarcelle, bouche noire sans battant."""
    n = 256

    def dr(d, k):
        prof = [(128, 30), (166, 32), (178, 52), (180, 110), (186, 170), (214, 210), (240, 228)]
        pts = _bez(prof[:4], 10) + _bez(prof[3:], 10)
        left = [(256 - px, py) for px, py in reversed(pts)]
        d.polygon([(px * k, py * k) for px, py in left + pts + [(240, 238), (16, 238)]], fill=255)
        d.ellipse([108 * k, 6 * k, 148 * k, 40 * k], outline=255, width=int(9 * k))                       # anse
    m = _ssw(n, n, dr)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    half = 52 + np.clip((y - 110) / 118, 0, 1) ** 1.6 * 60
    cx = np.clip(np.abs(x - 128) / half, 0, 1.2)
    shade = np.clip(1.0 - cx ** 2 * 0.7 + 0.45 * np.exp(-((x - 128 + half * 0.45) / 9) ** 2), 0.2, 1.4) * (0.85 + 0.15 * _noise(n, 9))
    bands = sum(np.clip(1 - np.abs(y - yy) / 2.5, 0, 1) for yy in (60, 72, 196, 204))
    lip = np.clip(1 - np.abs(y - 226) / 6, 0, 1)
    mouth = np.clip(1 - ((x - 128) / 108) ** 2 - ((y - 236) / 7) ** 2, 0, 1) ** 0.5
    seal = (np.abs(np.hypot(x - 128, y - 138) - 22) < 2.2) | ((np.abs(x - 128) < 2) & (np.abs(y - 138) < 14)) | ((np.abs(y - 138) < 2) & (np.abs(x - 128) < 14))
    seal = seal * (cx < 0.9)
    verd = np.clip(_noise(n, 14, 2) * 1.8 - 0.9, 0, 1) * 0.8
    out = np.zeros((n, n, 4), np.float32)
    bronze, verdet = np.array((176, 128, 62)), np.array((70, 140, 120))
    for i in range(3):
        v = (bronze[i] * (1 - verd) + verdet[i] * verd) * shade + (bands + lip) * 70
        v = v * (1 - mouth * 0.92)
        out[..., i] = v * (1 - seal) + TEAL[i] * seal
    out[..., 3] = m * 245
    save(out, 'chape.png')


def silence_sol():
    """Sol etouffe (256, additif) : disque de silence sourd, cercles concentriques, couronne de signes muets."""
    n = 256
    r, a = _polar(n)
    disc = np.clip((0.92 - r) / 0.1, 0, 1) * (0.15 + 0.1 * _noise(n, 16))
    circles = np.clip(np.sin(r * 2 * math.pi * 6) * 0.5 + 0.5, 0, 1) ** 10 * (r < 0.9) * 0.35
    rim = np.clip(1 - np.abs(r - 0.9) / 0.025, 0, 1)
    k = 12
    sec = (a % (2 * math.pi / k)) - math.pi / k
    glyph = (np.abs(sec) < 0.018) * (np.abs(r - 0.8) < 0.04)
    v = np.clip(disc + circles + rim + glyph * 0.8, 0, 1)
    save_add(_rgba(v, CORE, DEEP, rim + glyph), 'silence_sol.png')


def cri():
    """Cri muet (256, additif) : cone vers le haut (v = 0) d'arcs de rides qui s'eloignent, l'air plisse."""
    n = 256
    r, a = _polar(n)
    ang = (a + math.pi / 2 + math.pi) % (2 * math.pi) - math.pi
    cone = np.clip(1 - np.abs(ang) / 0.72, 0, 1) ** 0.5 * np.clip(r / 0.1, 0, 1) * np.clip((1.0 - r) / 0.1, 0, 1)
    arcs = np.clip(np.sin(r * 2 * math.pi * 7 + _noise(n, 30) * 1.5) * 0.5 + 0.5, 0, 1) ** 6
    v = np.clip(cone * (0.12 + arcs * 0.9), 0, 1)
    save_add(_rgba(v, CORE, TEAL, arcs * cone), 'cri.png')


def coeur():
    """Eclat du coeur (128, additif) : losange de lumiere, quatre rais, halo sarcelle."""
    n = 128
    r, a = _polar(n)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    dx, dy = np.abs(x - n / 2) / (n / 2), np.abs(y - n / 2) / (n / 2)
    dia = np.clip(1 - (dx + dy) / 0.32, 0, 1)
    rays = np.clip(1 - np.minimum(dx, dy) / 0.03, 0, 1) * np.clip(1 - r, 0, 1) ** 1.5
    halo = np.clip(1 - r / 0.8, 0, 1) ** 2 * 0.5
    v = np.clip(dia + rays * 0.8 + halo, 0, 1)
    save_add(_rgba(v, CORE, TEAL, dia + rays), 'coeur.png')


def oeuf_silence():
    shell = [(14, 20, 22), (30, 42, 46), (54, 70, 74), (100, 118, 120)]
    mark = [(x, y, (90, 220, 206)) for x, y in ((8, 5), (7, 6), (8, 6), (9, 6), (6, 7), (7, 7), (8, 7), (9, 7), (10, 7), (7, 8), (8, 8), (9, 8), (8, 9))]
    oeuf('silence', shell, [(180, 186, 180), (60, 200, 188), (14, 20, 22)], mark)


if __name__ == '__main__':
    onde()
    mur()
    cible()
    fissure()
    main_pierre()
    chape()
    silence_sol()
    cri()
    coeur()
    oeuf_silence()
    names = ('onde.png', 'mur.png', 'cible.png', 'fissure.png', 'main.png', 'chape.png', 'silence_sol.png', 'cri.png', 'coeur.png')
    planche('silence', [os.path.join(D, n) for n in names])
