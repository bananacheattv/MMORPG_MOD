# -*- coding: utf-8 -*-
"""Textures VFX de l'Oeil du Cyclone (Temple des Tempetes) : bleu-blanc de la foudre, gris des nuees, cyan pale du vent, givre.
Additives pre-multipliees par l'alpha (save_add) ; translucides (save) pour les nuees et les grelons."""
import math
import os

import numpy as np
from PIL import Image, ImageDraw

from textures_commun import ent_dir, oeuf, planche
from textures_invictus import _polar, _blur, _rgba, _noise, _ssw

BOLT = (120, 190, 255)
WHITE = (244, 250, 255)
WIND = (190, 236, 240)
ICE = (200, 232, 255)
D = ent_dir('cyclone')
RNG = np.random.default_rng(91)


def save_add(a, name):
    a = a.astype(np.float32).copy()
    a[..., :3] *= a[..., 3:4] / 255.0
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').save(os.path.join(D, name))


def save(a, name):
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').save(os.path.join(D, name))


def _bolt_path(x0, y0, x1, y1, rough, rnd, depth=0):
    """Chemin de foudre (deplacement du point milieu), liste de points."""
    if depth > 6:
        return [(x0, y0), (x1, y1)]
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    L = math.hypot(x1 - x0, y1 - y0)
    nx, ny = -(y1 - y0) / max(L, 1e-6), (x1 - x0) / max(L, 1e-6)
    off = rnd.normal(0, rough * L)
    mx, my = mx + nx * off, my + ny * off
    return _bolt_path(x0, y0, mx, my, rough, rnd, depth + 1)[:-1] + _bolt_path(mx, my, x1, y1, rough, rnd, depth + 1)


def _draw_bolts(w, h, strokes, k=4):
    """strokes : (points, largeur) ; renvoie (coeur, halo) normalises."""
    def core(d, kk):
        for pts, wd in strokes:
            d.line([(x * kk, y * kk) for x, y in pts], fill=255, width=max(1, int(wd * kk)), joint='curve')
    c = _ssw(w, h, core, k)
    return c, _blur(c, 3.5) * 1.6


def foudre_sol():
    """Fourches de foudre au sol (256, additif) : six eclairs ramifies qui partent du centre."""
    n = 256
    rnd = np.random.default_rng(4)
    strokes = []
    for k in range(6):
        a = k / 6 * 2 * math.pi + rnd.uniform(-0.3, 0.3)
        L = rnd.uniform(0.7, 0.95) * n / 2
        x1, y1 = n / 2 + math.cos(a) * L, n / 2 + math.sin(a) * L
        p = _bolt_path(n / 2, n / 2, x1, y1, 0.12, rnd)
        strokes.append((p, 3))
        for _ in range(2):                                      # ramifications
            i = rnd.integers(len(p) // 4, len(p) - 2)
            bx, by = p[i]
            b = a + rnd.choice((-1, 1)) * rnd.uniform(0.4, 0.9)
            bl = L * rnd.uniform(0.25, 0.4)
            strokes.append((_bolt_path(bx, by, bx + math.cos(b) * bl, by + math.sin(b) * bl, 0.15, rnd), 1.6))
    c, g = _draw_bolts(n, n, strokes)
    r, _ = _polar(n)
    fade = np.clip(1.1 - r, 0, 1)
    v = np.clip((c + g * 0.6) * fade + np.clip(1 - r / 0.18, 0, 1) * 0.8, 0, 1)
    save_add(_rgba(v, WHITE, BOLT, c + np.clip(1 - r / 0.12, 0, 1)), 'foudre_sol.png')


def eclair():
    """Eclair vertical (96 x 512, additif) : trait brise du haut (v = 0) au bas, deux branches, halo bleu."""
    w, h = 96, 512
    rnd = np.random.default_rng(7)
    p = _bolt_path(w / 2, 0, w / 2 + rnd.uniform(-8, 8), h, 0.06, rnd)
    strokes = [(p, 5)]
    for _ in range(3):
        i = rnd.integers(len(p) // 6, len(p) * 3 // 4)
        bx, by = p[i]
        strokes.append((_bolt_path(bx, by, bx + rnd.choice((-1, 1)) * rnd.uniform(18, 34), by + rnd.uniform(60, 120), 0.12, rnd), 2.4))
    c, g = _draw_bolts(w, h, strokes)
    v = np.clip(c + g * 0.7, 0, 1)
    save_add(_rgba(v, WHITE, BOLT, c), 'eclair.png')


def cible():
    """Cible de foudre (256, additif) : anneau electrique, crans, arcs qui crepitent sur le bord."""
    n = 256
    r, a = _polar(n)
    ring = np.clip(1 - np.abs(r - 0.82) / 0.035, 0, 1)
    inner = np.clip(1 - np.abs(r - 0.62) / 0.018, 0, 1) * (np.sin(a * 24) > 0.2)
    ticks = (np.abs(np.sin(a * 6)) < 0.12) * (np.abs(r - 0.72) < 0.08)
    rnd = np.random.default_rng(3)
    strokes = []
    for k in range(10):
        a0 = rnd.uniform(0, 2 * math.pi)
        a1 = a0 + rnd.uniform(0.3, 0.6)
        pts = [(n / 2 + math.cos(a0 + (a1 - a0) * t / 8) * n * 0.41 * (1 + rnd.normal(0, 0.03)),
                n / 2 + math.sin(a0 + (a1 - a0) * t / 8) * n * 0.41 * (1 + rnd.normal(0, 0.03))) for t in range(9)]
        strokes.append((pts, 1.5))
    c, g = _draw_bolts(n, n, strokes)
    v = np.clip(ring + inner * 0.6 + ticks * 0.8 + c * 0.9 + g * 0.3, 0, 1)
    save_add(_rgba(v, WHITE, BOLT, ring * 0.5 + c), 'cible.png')


def rafale():
    """Cone de vent (256, additif) : stries de vent qui partent du centre vers le haut de l'image (v = 0), volutes."""
    n = 256
    r, a = _polar(n)
    ang = a + math.pi / 2                                          # 0 = vers le haut
    ang = (ang + math.pi) % (2 * math.pi) - math.pi
    cone = np.clip(1 - np.abs(ang) / 0.75, 0, 1) ** 0.6 * np.clip(r / 0.12, 0, 1) * np.clip((1.0 - r) / 0.12, 0, 1)
    streak = np.clip(np.sin(ang * 26 + _noise(n, 40) * 6) * 0.5 + 0.5, 0, 1) ** 3
    curl = np.clip(np.sin(r * 22 - ang * 4) * 0.5 + 0.5, 0, 1) ** 6
    v = np.clip(cone * (0.25 + streak * 0.7 + curl * 0.4), 0, 1)
    save_add(_rgba(v, WHITE, WIND, streak * cone), 'rafale.png')


def vent():
    """Bande de vent qui tourne (256 x 128, additif, raccord en u) : longues stries douces presque horizontales, effilees aux
    deux bouts, toutes inclinees dans le meme sens (le vent monte en tournant), voile leger derriere."""
    w, h = 256, 128
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u, vv = x / w, y / h
    s = np.zeros((h, w), np.float32)
    rnd = np.random.default_rng(5)
    for _ in range(26):
        u0, y0 = rnd.uniform(0, 1), rnd.uniform(0.1, 0.9)
        ln, th = rnd.uniform(0.25, 0.6), rnd.uniform(0.008, 0.022)
        du = (u - u0) % 1.0
        along = du / ln
        inside = (along < 1).astype(np.float32)
        taper = np.clip(np.sin(np.clip(along, 0, 1) * math.pi), 0, 1) ** 1.5 * inside
        d = vv - (y0 - 0.22 * du)
        s += np.exp(-(d / th) ** 2) * taper * rnd.uniform(0.45, 1.0)
    edge = np.clip(vv / 0.2, 0, 1) * np.clip((1 - vv) / 0.2, 0, 1)
    haze = 0.12 * (0.6 + 0.4 * np.sin(2 * math.pi * (u * 2 + vv * 0.5)))
    v = np.clip((s + haze) * edge, 0, 1)
    save_add(_rgba(v, WHITE, WIND, v), 'vent.png')


def nuee():
    """Nuee d'orage (256, translucide) : boule de nuage gris aux bords doux, ventre sombre, liseres clairs."""
    n = 256
    r, a = _polar(n)
    nz = _noise(n, 30, 4)
    m = np.clip((0.9 - r + (nz - 0.5) * 0.5) / 0.25, 0, 1)
    y = np.mgrid[0:n, 0:n][0].astype(np.float32) / n
    shade = 0.72 + 0.28 * np.clip(1.2 - y * 1.1 + (nz - 0.5) * 0.6, 0, 1)
    out = np.zeros((n, n, 4), np.float32)
    for i, c in enumerate((200, 208, 222)):
        out[..., i] = c * shade
    out[..., 3] = m * 235
    save(out, 'nuee.png')


def grele():
    """Sol gele par la grele (256, additif) : cercle de givre, etoiles de glace, crevasses."""
    n = 256
    r, a = _polar(n)
    disc = np.clip((0.92 - r) / 0.06, 0, 1)
    rim = np.clip(1 - np.abs(r - 0.88) / 0.03, 0, 1)
    rnd = np.random.default_rng(11)
    strokes = []
    for _ in range(18):
        cx, cy = rnd.uniform(0.2, 0.8) * n, rnd.uniform(0.2, 0.8) * n
        if math.hypot(cx - n / 2, cy - n / 2) > n * 0.38:
            continue
        L = rnd.uniform(6, 14)
        for k in range(6):
            b = k * math.pi / 3 + rnd.uniform(-0.1, 0.1)
            strokes.append(([(cx, cy), (cx + math.cos(b) * L, cy + math.sin(b) * L)], 1.4))
    c, g = _draw_bolts(n, n, strokes)
    frost = _noise(n, 12, 3)
    v = np.clip(disc * (0.18 + frost * 0.25) + rim * 0.7 + c * 0.9 + g * 0.15, 0, 1)
    save_add(_rgba(v, WHITE, ICE, c + rim * 0.5), 'grele.png')


def grelon():
    """Grelon (64, translucide) : bloc de glace a facettes, reflet blanc."""
    n = 64
    def dr(d, k):
        d.polygon([(32 * k, 4 * k), (54 * k, 18 * k), (58 * k, 40 * k), (36 * k, 60 * k), (10 * k, 48 * k), (6 * k, 22 * k)], fill=255)
    m = _ssw(n, n, dr)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    shade = np.clip(1.15 - (x + y) / (2 * n) * 0.8, 0, 1)
    spec = np.clip(1 - np.hypot(x - 22, y - 18) / 8, 0, 1)
    out = np.zeros((n, n, 4), np.float32)
    for i, c in enumerate((170, 210, 240)):
        out[..., i] = np.clip(c * shade + spec * 120, 0, 255)
    out[..., 3] = m * 235
    save(out, 'grelon.png')


def tonnerre():
    """Onde de tonnerre (256, additif) : anneau de foudre qui crepite, arcs electriques le long du bord."""
    n = 256
    r, a = _polar(n)
    ring = np.clip(1 - np.abs(r - 0.86) / 0.05, 0, 1) * (0.6 + 0.4 * _noise(n, 10))
    rnd = np.random.default_rng(13)
    strokes = []
    for k in range(14):
        a0 = k / 14 * 2 * math.pi
        a1 = a0 + 2 * math.pi / 14
        pts = [(n / 2 + math.cos(a0 + (a1 - a0) * t / 10) * n * 0.43 * (1 + rnd.normal(0, 0.04)),
                n / 2 + math.sin(a0 + (a1 - a0) * t / 10) * n * 0.43 * (1 + rnd.normal(0, 0.04))) for t in range(11)]
        strokes.append((pts, 2.2))
    c, g = _draw_bolts(n, n, strokes)
    v = np.clip(ring * 0.7 + c + g * 0.5, 0, 1)
    save_add(_rgba(v, WHITE, BOLT, c), 'tonnerre.png')


def impact():
    """Impact de foudre (256, additif) : etoile blanche, sol brule bleu, petites fourches."""
    n = 256
    r, a = _polar(n)
    star = np.clip(1 - r / (0.12 + 0.5 * np.abs(np.cos(a * 4)) ** 12), 0, 1)
    glow = np.clip(1 - r / 0.7, 0, 1) ** 2
    rnd = np.random.default_rng(17)
    strokes = []
    for k in range(8):
        b = k / 8 * 2 * math.pi + rnd.uniform(-0.2, 0.2)
        strokes.append((_bolt_path(n / 2, n / 2, n / 2 + math.cos(b) * n * 0.42, n / 2 + math.sin(b) * n * 0.42, 0.14, rnd), 1.8))
    c, g = _draw_bolts(n, n, strokes)
    v = np.clip(star + glow * 0.5 + c * 0.8 + g * 0.3, 0, 1)
    save_add(_rgba(v, WHITE, BOLT, star + c), 'impact.png')


def oeil_fx():
    """Oeil du cyclone (256, additif) : iris en spirale qui luit, pupille noire au centre (laissee vide), cils d'eclairs."""
    n = 256
    r, a = _polar(n)
    sp = np.clip(np.sin(a * 3 + r * 14) * 0.5 + 0.5, 0, 1) ** 2
    iris = np.clip((0.78 - r) / 0.08, 0, 1) * np.clip((r - 0.2) / 0.06, 0, 1)
    rim = np.clip(1 - np.abs(r - 0.8) / 0.03, 0, 1)
    v = np.clip(iris * (0.35 + 0.65 * sp) + rim, 0, 1)
    save_add(_rgba(v, WHITE, BOLT, sp * iris + rim), 'oeil.png')


def oeuf_cyclone():
    shell = [(40, 46, 56), (80, 92, 106), (130, 142, 156), (190, 200, 210)]
    mark = [(x, y, (120, 190, 255)) for x in range(6, 10) for y in range(6, 10)] + [(8, 7, (6, 10, 20)), (7, 8, (6, 10, 20))]
    oeuf('cyclone', shell, [(220, 230, 240), (120, 190, 255), (40, 46, 56)], mark)


if __name__ == '__main__':
    foudre_sol()
    eclair()
    cible()
    rafale()
    vent()
    nuee()
    grele()
    grelon()
    tonnerre()
    impact()
    oeil_fx()
    oeuf_cyclone()
    names = ('foudre_sol.png', 'eclair.png', 'cible.png', 'rafale.png', 'vent.png', 'nuee.png', 'grele.png', 'grelon.png', 'tonnerre.png', 'impact.png', 'oeil.png')
    planche('cyclone', [os.path.join(D, n) for n in names])
