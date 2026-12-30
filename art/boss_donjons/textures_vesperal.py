#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets de Vesperal (Catacombes de la Liche) : onde d'accord (portee de musique en anneau), cercle du glas,
colonne d'ame qui s'abat, fumee d'encens au sol, note funebre, ligne de fugue, cercle de lumiere des cierges (refuge du dies
irae), onde du requiem, oeuf d'apparition. Usage : python art/boss_donjons/textures_vesperal.py"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from textures_commun import ent_dir, oeuf, planche

AME = (200, 150, 255)
D = ent_dir('vesperal')


def save_add(a, name):
    """Textures additives : couleur pre-multipliee par l'opacite (le rendu additif ignore l'alpha)."""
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


def onde_accord():
    """Onde d'accord (256, additif) : anneau fait des cinq lignes d'une portee, notes en filigrane, halo lilas."""
    n = 256
    r, a = _polar(n)
    lines = np.zeros_like(r)
    for k in range(5):
        rr = 0.80 + k * 0.035
        lines = np.maximum(lines, np.clip(1 - np.abs(r - rr) / 0.006, 0, 1))
    halo = np.clip(1 - np.abs(r - 0.87) / 0.12, 0, 1) ** 2 * 0.45
    heads = np.zeros_like(r)
    for k in range(16):                                         # tetes de notes posees sur la portee
        ang = k * 2 * math.pi / 16 + 0.1
        rr = 0.80 + (k * 7 % 5) * 0.035
        cx, cy = math.cos(ang) * rr, math.sin(ang) * rr
        y, x = np.mgrid[0:n, 0:n].astype(np.float32)
        dx, dy = (x - (n - 1) / 2) / (n / 2) - cx, (y - (n - 1) / 2) / (n / 2) - cy
        heads = np.maximum(heads, np.clip(1 - np.hypot(dx * 0.8, dy) / 0.022, 0, 1))
    v = np.clip(lines * 0.95 + halo + heads, 0, 1)
    save_add(_rgba(v, (255, 245, 255), AME, lines + heads), 'onde_accord.png')


def cercle_glas():
    """Cercle du glas (256, additif) : double anneau, douze graduations comme le bord d'une cloche, cloche en filigrane au
    centre."""
    n = 256
    r, a = _polar(n)
    ring = np.clip(1 - np.abs(r - 0.92) / 0.02, 0, 1) + np.clip(1 - np.abs(r - 0.82) / 0.01, 0, 1) * 0.8
    ticks = (np.abs(np.angle(np.exp(1j * a * 12))) < 0.09) * (r > 0.82) * (r < 0.92)
    im = Image.new('L', (n, n), 0)
    d = ImageDraw.Draw(im)
    c = n / 2
    d.polygon([(c - 22, c + 26), (c - 18, c - 6), (c - 10, c - 22), (c, c - 26), (c + 10, c - 22), (c + 18, c - 6), (c + 22, c + 26)],
              outline=255, width=3)
    d.line([(c - 28, c + 26), (c + 28, c + 26)], fill=255, width=3)
    d.ellipse([c - 5, c + 28, c + 5, c + 38], outline=255, width=3)
    bell = np.asarray(im, np.float32) / 255 * 0.7
    v = np.clip(ring + ticks * 0.9 + bell + 0.25 * _blur(ring, 4), 0, 1)
    save_add(_rgba(v, (255, 240, 255), AME, ring), 'cercle_glas.png')


def colonne_ame():
    """Colonne d'ame (64 x 256, additif) : colonne violette au coeur blanc, trainees verticales de spectres qui descendent."""
    w, h = 64, 256
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u = np.abs(x - (w - 1) / 2) / (w / 2)
    core = np.clip(1 - u / 0.22, 0, 1) ** 1.5
    soft = np.clip(1 - u, 0, 1) ** 2
    rng = np.random.default_rng(7)
    streak = np.zeros((h, w), np.float32)
    for _ in range(40):
        sx, sy, ln = rng.integers(8, w - 8), rng.integers(0, h), rng.integers(20, 70)
        streak[max(0, sy - ln):sy, sx] = np.linspace(0, 1, min(ln, sy) if sy > 0 else 1)[:max(0, min(ln, sy))] if sy > 0 else 0
    streak = _blur(streak, 1.0) * 2.0 * soft
    v = np.clip(soft * 0.5 + core * 0.6 + streak, 0, 1)
    save_add(_rgba(v, (255, 250, 255), (170, 110, 255), core + streak), 'colonne_ame.png')


def fumee():
    """Fumee d'encens au sol (256) : volutes gris-violet qui s'enroulent, bord doux, braises d'ame."""
    n = 256
    r, a = _polar(n)
    rng = np.random.default_rng(11)
    noise = np.zeros((n, n), np.float32)
    for s, wt in ((8, 0.5), (16, 0.3), (32, 0.2)):
        g = rng.random((s, s)).astype(np.float32)
        noise += np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC), np.float32) / 255 * wt
    swirl = 0.5 + 0.5 * np.sin(a * 3 + r * 9 + noise * 4)
    dens = np.clip((noise - 0.35) * 2.2 + swirl * 0.4, 0, 1) * np.clip((1 - r) / 0.35, 0, 1)
    v = _blur(dens, 2.0) * 0.85
    out = np.zeros((n, n, 4), np.float32)
    out[..., 0] = 96 + 60 * swirl
    out[..., 1] = 78 + 40 * swirl
    out[..., 2] = 120 + 80 * swirl
    out[..., 3] = v * 255
    emb = (rng.random((n, n)) < 0.002) * (r < 0.8)
    emb = _blur(emb.astype(np.float32), 0.8) * 4
    out[..., 0] = np.maximum(out[..., 0], emb * 230)
    out[..., 2] = np.maximum(out[..., 2], emb * 255)
    out[..., 3] = np.maximum(out[..., 3], np.clip(emb, 0, 1) * 255)
    save(out, 'fumee.png')


def note():
    """Note funebre (64, additif) : double croche lilas lumineuse, halo."""
    n = 64
    im = Image.new('L', (n * 4, n * 4), 0)
    d = ImageDraw.Draw(im)
    s = 4
    d.ellipse([10 * s, 40 * s, 26 * s, 52 * s], fill=255)
    d.ellipse([36 * s, 34 * s, 52 * s, 46 * s], fill=255)
    d.rectangle([23 * s, 12 * s, 26 * s, 46 * s], fill=255)
    d.rectangle([49 * s, 6 * s, 52 * s, 40 * s], fill=255)
    d.polygon([(23 * s, 12 * s), (52 * s, 6 * s), (52 * s, 13 * s), (23 * s, 19 * s)], fill=255)
    d.polygon([(23 * s, 22 * s), (52 * s, 16 * s), (52 * s, 22 * s), (23 * s, 28 * s)], fill=255)
    g = np.asarray(im.resize((n, n), Image.LANCZOS), np.float32) / 255
    v = np.clip(g + _blur(g, 3) * 0.7, 0, 1)
    save_add(_rgba(v, (255, 248, 255), AME, g), 'note.png')


def ligne_fugue():
    """Ligne de fugue (32 x 256, additif) : bande de son, trois cordes qui ondulent en se croisant, coeur clair."""
    w, h = 32, 256
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    v = np.zeros((h, w), np.float32)
    for k in range(3):
        cx = (w - 1) / 2 + 9 * np.sin(y * 0.09 + k * 2.1)
        v = np.maximum(v, np.clip(1 - np.abs(x - cx) / 1.3, 0, 1))
    u = np.abs(x - (w - 1) / 2) / (w / 2)
    soft = np.clip(1 - u, 0, 1) ** 2 * 0.4
    v = np.clip(v + soft + _blur(v, 2) * 0.5, 0, 1)
    save_add(_rgba(v, (255, 245, 255), AME, v), 'ligne_fugue.png')


def cercle_cierges():
    """Refuge des cierges (256, additif) : disque de lumiere chaude doree qui s'eteint au bord, couronne de petites flammes."""
    n = 256
    r, a = _polar(n)
    disk = np.clip(1 - r, 0, 1) ** 1.2 * 0.55
    ring = np.clip(1 - np.abs(r - 0.9) / 0.015, 0, 1)
    flames = np.zeros_like(r)
    for k in range(10):
        ang = k * 2 * math.pi / 10
        cx, cy = math.cos(ang) * 0.9, math.sin(ang) * 0.9
        y, x = np.mgrid[0:n, 0:n].astype(np.float32)
        dx, dy = (x - (n - 1) / 2) / (n / 2) - cx, (y - (n - 1) / 2) / (n / 2) - cy
        flames = np.maximum(flames, np.clip(1 - np.hypot(dx, dy) / 0.05, 0, 1))
    v = np.clip(disk + ring + flames + _blur(flames, 4) * 0.6, 0, 1)
    save_add(_rgba(v, (255, 250, 220), (255, 196, 96), ring + flames), 'cercle_cierges.png')


def requiem():
    """Onde du requiem (256, additif) : large anneau violet sombre a bord blanc, runes funebres en couronne."""
    n = 256
    r, a = _polar(n)
    edge = np.clip(1 - np.abs(r - 0.9) / 0.03, 0, 1)
    band = np.clip(1 - np.abs(r - 0.82) / 0.1, 0, 1) ** 1.5 * 0.6
    runes = ((np.cos(a * 36) > 0.6) * (np.abs(r - 0.78) < 0.025)).astype(np.float32)
    v = np.clip(edge + band + runes * 0.8 + _blur(edge, 3) * 0.4, 0, 1)
    save_add(_rgba(v, (255, 240, 255), (150, 70, 230), edge + runes), 'requiem.png')


def oeuf_vesperal():
    shell = [(26, 13, 38), (51, 28, 72), (78, 46, 110), (110, 70, 150)]
    mark = [(x, 4, (236, 226, 196)) for x in range(6, 10)] + [(x, 5, (236, 226, 196)) for x in range(5, 11)]
    mark += [(6, 5, (164, 102, 238)), (9, 5, (164, 102, 238)), (6, 6, (236, 226, 196)), (7, 6, (236, 226, 196)), (8, 6, (236, 226, 196)),
             (9, 6, (236, 226, 196))]
    mark += [(7, 9, (220, 172, 60)), (7, 10, (220, 172, 60)), (6, 10, (220, 172, 60)), (8, 10, (220, 172, 60)), (7, 11, (220, 172, 60))]
    oeuf('vesperal', shell, [(164, 102, 238), (220, 172, 60), (236, 226, 196)], mark)


if __name__ == '__main__':
    onde_accord()
    cercle_glas()
    colonne_ame()
    fumee()
    note()
    ligne_fugue()
    cercle_cierges()
    requiem()
    oeuf_vesperal()
    planche('vesperal', [os.path.join(D, n) for n in ('onde_accord.png', 'cercle_glas.png', 'colonne_ame.png', 'fumee.png', 'note.png',
                                                     'ligne_fugue.png', 'cercle_cierges.png', 'requiem.png')])
