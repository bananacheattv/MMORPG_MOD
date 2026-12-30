#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets d'Invictus (Colisee des Champions) : arc de la taille, sillon de sable de la charge, pilum, cible des
javelots, eventail de sable, lion spectral, cratere du saut, cercle de l'epreuve, glaive fantome, foule fantome des gradins,
couronne de laurier (faveur), pouce de la foule, oeuf d'apparition.
Usage : python art/boss_donjons/textures_invictus.py"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from textures_commun import ent_dir, oeuf, planche

GOLD = (255, 216, 96)
PALE = (255, 246, 214)
SAND = (192, 164, 118)
GHOST = (196, 220, 255)
RED = (186, 64, 52)
WHITE = (255, 255, 255)
D = ent_dir('invictus')
RNG = np.random.default_rng(75)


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


def _ss(n, draw, k=3):
    """Masque dessine en sur-echantillonnage (traits lisses)."""
    im = Image.new('L', (n * k, n * k), 0)
    draw(ImageDraw.Draw(im), k)
    return np.asarray(im.resize((n, n), Image.LANCZOS), np.float32) / 255




def taille():
    """Arc de la taille (256, additif) : croissant de lumiere doree, coeur blanc, traine qui s'effiloche, etincelles."""
    n = 256
    r, a = _polar(n)
    nz = _noise(n, 24)
    ang = (a + math.pi) / (2 * math.pi)                      # 0..1 autour du centre
    sweep = np.clip((ang - 0.08) / 0.6, 0, 1) * (ang < 0.7)
    band = np.clip(1 - np.abs(r - 0.78) / (0.04 + 0.12 * sweep), 0, 1) * sweep ** 0.8
    core = np.clip(1 - np.abs(r - 0.8) / 0.025, 0, 1) * sweep
    streaks = (np.sin(r * 90 + nz * 6) * 0.5 + 0.5) ** 6 * band
    sparks = _drops(n, 30, 1.0, 2.5, 0.7, 0.95, 3) * (ang < 0.75)
    v = np.clip(band * 0.8 + core + streaks * 0.5 + sparks, 0, 1)
    save_add(_rgba(v, PALE, GOLD, core + sparks), 'taille.png')


def sillon():
    """Sillon de la charge (64 x 256, translucide, defile) : sable souleve en gerbes, mottes, ombre au centre."""
    w, h = 64, 256
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    xx = (x - (w - 1) / 2) / (w / 2)
    nz = _noise((h, w), 14)
    body = np.clip((0.75 + 0.2 * nz - np.abs(xx)) / 0.2, 0, 1)
    out = np.zeros((h, w, 4), np.float32)
    k = np.clip(0.4 + 0.6 * nz, 0, 1)[..., None]
    out[..., :3] = np.array((120, 96, 60), np.float32) * (1 - k) + np.array((220, 196, 150), np.float32) * k
    groove = np.clip(1 - np.abs(xx) / 0.25, 0, 1)
    out[..., :3] *= (1 - 0.45 * groove)[..., None]
    out[..., 3] = body * (150 + 90 * nz)
    save(out, 'sillon.png')


def pilum():
    """Pilum (32 x 128, translucide, pointe en bas) : longue hampe de bois, tige de fer, pointe pyramidale, empennage spectral."""
    w, h = 32, 128
    out = np.zeros((h, w, 4), np.float32)
    cx = w // 2
    for y in range(0, 70):                                    # hampe
        out[y, cx - 2:cx + 2, :3] = (120, 84, 46) if y % 9 else (90, 60, 30)
        out[y, cx - 2:cx + 2, 3] = 255
    out[64:70, cx - 3:cx + 3, :3] = (150, 120, 60)
    out[64:70, cx - 3:cx + 3, 3] = 255
    for y in range(70, 112):                                  # tige de fer
        out[y, cx - 1:cx + 1, :3] = (170, 176, 186)
        out[y, cx - 1:cx + 1, 3] = 255
    for y in range(112, 128):                                 # pointe
        hw = max(0, int((128 - y) / 4))
        out[y, cx - hw - 1:cx + hw + 1, :3] = (220, 226, 236)
        out[y, cx - hw - 1:cx + hw + 1, 3] = 255
    for y in range(0, 14):                                    # empennage spectral
        hw = int(6 - y / 3)
        out[y, cx - 2 - hw:cx - 2, :3] = GHOST
        out[y, cx + 2:cx + 2 + hw, :3] = GHOST
        out[y, cx - 2 - hw:cx - 2, 3] = 160
        out[y, cx + 2:cx + 2 + hw, 3] = 160
    save(out, 'pilum.png')


def cible():
    """Cible des javelots (256, additif) : cercle rouge et or, quatre fleches qui pointent vers le centre, croix fine."""
    n = 256
    r, a = _polar(n)
    ring = np.clip(1 - np.abs(r - 0.9) / 0.03, 0, 1) + np.clip(1 - np.abs(r - 0.55) / 0.02, 0, 1) * 0.7

    def dr(d, k):
        c = n * k / 2
        for i in range(4):
            ang = i * math.pi / 2 + math.pi / 4
            p0 = (c + math.cos(ang) * 0.85 * c, c + math.sin(ang) * 0.85 * c)
            p1 = (c + math.cos(ang) * 0.62 * c, c + math.sin(ang) * 0.62 * c)
            q = (math.cos(ang + math.pi / 2) * 0.07 * c, math.sin(ang + math.pi / 2) * 0.07 * c)
            d.polygon([(p0[0] + q[0], p0[1] + q[1]), (p0[0] - q[0], p0[1] - q[1]), p1], fill=255)
        d.line([(c - 0.2 * c, c), (c + 0.2 * c, c)], fill=255, width=int(3 * k))
        d.line([(c, c - 0.2 * c), (c, c + 0.2 * c)], fill=255, width=int(3 * k))
    sh = _ss(n, dr)
    v = np.clip(ring + sh, 0, 1)
    save_add(_rgba(v, (255, 200, 120), RED, sh), 'cible.png')


def sable():
    """Eventail de sable (256, translucide) : gerbe de sable en cone qui se disperse, grains, voile plus clair au bord."""
    n = 256
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    nz = _noise(n, 18)
    u = (x - n / 2) / (n / 2)
    v = 1 - y / n                                             # 0 en bas (pied du cone) -> 1 au bout
    cone = np.clip((v * 0.75 + 0.05 - np.abs(u)) / 0.15, 0, 1) * np.clip(v * 6, 0, 1)
    dens = cone * (0.4 + 0.6 * nz) * np.clip(1.2 - v, 0, 1)
    grains = _drops(n, 120, 0.6, 1.6, 0.0, 1.4, 4) * cone
    out = np.zeros((n, n, 4), np.float32)
    k = np.clip(nz, 0, 1)[..., None]
    out[..., :3] = np.array((150, 122, 82), np.float32) * (1 - k) + np.array((230, 206, 160), np.float32) * k
    out[..., 3] = np.clip(dens * 210 + grains * 200, 0, 255)
    save(out, 'sable.png')


def _ssw(w, h, draw, k=4):
    """Masque rectangulaire dessine en sur-echantillonnage."""
    im = Image.new('L', (w * k, h * k), 0)
    draw(ImageDraw.Draw(im), k)
    return np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255


def _bez(pts, n=14):
    """Courbe de Bezier (points de controle) echantillonnee."""
    out = []
    m = len(pts) - 1
    for i in range(n + 1):
        t = i / n
        x = y = 0.0
        for j, (px, py) in enumerate(pts):
            c = math.comb(m, j) * t ** j * (1 - t) ** (m - j)
            x += c * px
            y += c * py
        out.append((x, y))
    return out


def lion():
    """Lion spectral en plein bond (256 x 192, additif, tourne vers la droite) : corps allonge, pattes avant tendues, pattes
    arriere qui poussent, criniere en meches de flamme, gueule ouverte, queue a touffe ; contour clair, coeur voile, yeux d'or."""
    w, h = 256, 192

    def dr(d, k):
        S = lambda pts: [(x * k, y * k) for x, y in pts]
        body = (_bez([(70, 78), (110, 58), (160, 60), (190, 70)]) + _bez([(190, 70), (200, 96), (188, 112), (170, 112)])
                + _bez([(170, 112), (130, 118), (100, 116), (78, 110)]) + _bez([(78, 110), (56, 104), (54, 84), (70, 78)]))
        d.polygon(S(body), fill=255)
        d.ellipse([60 * k, 70 * k, 110 * k, 116 * k], fill=255)                                             # cuisse arriere
        d.ellipse([160 * k, 66 * k, 200 * k, 112 * k], fill=255)                                            # epaule
        for (a, b, c, wd) in (((182, 98), (214, 112), (240, 104), 17), ((172, 102), (198, 128), (226, 132), 15),   # pattes avant tendues
                              ((82, 104), (56, 128), (24, 140), 18), ((70, 98), (44, 112), (14, 114), 15)):        # pattes arriere qui poussent
            pts = _bez([a, b, c], 10)
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                d.line([(x0 * k, y0 * k), (x1 * k, y1 * k)], fill=255, width=int(wd * k))
            wd2 = wd * 0.6
            d.ellipse([(c[0] - wd2) * k, (c[1] - wd2 * 0.8) * k, (c[0] + wd2 * 1.4) * k, (c[1] + wd2 * 0.8) * k], fill=255)   # patte
        tail = _bez([(62, 84), (34, 70), (24, 40), (40, 24)], 16)                                           # queue relevee
        for (x0, y0), (x1, y1) in zip(tail, tail[1:]):
            d.line([(x0 * k, y0 * k), (x1 * k, y1 * k)], fill=255, width=int(5 * k))
        d.polygon(S([(40, 24), (30, 14), (46, 8), (52, 22), (44, 30)]), fill=255)                           # touffe
        cx, cy = 196, 62                                                                                     # criniere
        d.ellipse([(cx - 30) * k, (cy - 34) * k, (cx + 26) * k, (cy + 34) * k], fill=255)
        for q in range(15):
            ang = math.radians(-200 + q * 19)
            r0, r1 = 26, 44 + 8 * (q % 2)
            a0, a1 = ang - 0.16, ang + 0.16
            tip = (cx + math.cos(ang + 0.25) * r1, cy + math.sin(ang + 0.25) * r1 * 0.95)
            d.polygon(S([(cx + math.cos(a0) * r0, cy + math.sin(a0) * r0), tip, (cx + math.cos(a1) * r0, cy + math.sin(a1) * r0)]), fill=255)
        d.polygon(S([(212, 44), (240, 48), (250, 58), (246, 64), (226, 66)]), fill=255)                       # museau, machoire haute
        d.polygon(S([(222, 72), (246, 74), (240, 84), (218, 84)]), fill=255)                                  # machoire basse (gueule ouverte)
        d.ellipse([206 * k, 30 * k, 224 * k, 44 * k], fill=255)                                               # oreille

    m = _ssw(w, h, dr)
    edge = np.clip(m - _blur(m, 2.2), 0, 1) * 2.6
    nz = _noise((h, w), 14)
    body = m * (0.22 + 0.28 * nz) + _blur(m, 5) * 0.25
    v = np.clip(body + edge, 0, 1)
    out = _rgba(v, PALE, GOLD, edge)
    for (ex, ey) in ((228, 52),):                                                                            # oeil d'or
        out[ey - 2:ey + 3, ex - 3:ex + 3, :3] = (255, 250, 210)
        out[ey - 2:ey + 3, ex - 3:ex + 3, 3] = 255
    save_add(out, 'lion.png')


def cratere():
    """Cratere du saut (256, translucide) : sable creuse au centre (ombre), bourrelet clair, fissures rayonnantes, mottes."""
    n = 256
    r, a = _polar(n)
    nz = _noise(n, 20)
    rim = np.clip(1 - np.abs(r - 0.55 - 0.05 * nz) / 0.12, 0, 1)
    hole = np.clip((0.5 - r) / 0.5, 0, 1)
    cracks = (np.abs(np.sin(a * 7 + nz * 2)) < 0.06) * (r > 0.3) * (r < 0.95)
    clods = _drops(n, 40, 2, 5, 0.55, 0.95, 6)
    out = np.zeros((n, n, 4), np.float32)
    base = np.array((176, 148, 104), np.float32)
    shade = (1 - 0.55 * hole + 0.25 * rim)[..., None]
    out[..., :3] = base * shade
    out[cracks, :3] = (60, 44, 26)
    out[..., :3] = out[..., :3] * (1 - clods[..., None]) + np.array((206, 180, 132), np.float32) * clods[..., None]
    out[..., 3] = np.clip((hole * 0.8 + rim * 0.9 + cracks * 0.9 + clods) * 255, 0, 255) * (r < 0.98)
    save(out, 'cratere.png')


def epreuve():
    """Cercle de l'epreuve (256, additif) : couronne de laurier d'or autour d'un double cercle, glaive au centre, rayons."""
    n = 256
    r, a = _polar(n)
    rings = np.clip(1 - np.abs(r - 0.95) / 0.02, 0, 1) + np.clip(1 - np.abs(r - 0.7) / 0.02, 0, 1)

    def dr(d, k):
        c = n * k / 2
        for i in range(28):                                               # feuilles de laurier
            ang = i * 2 * math.pi / 28
            px, py = c + math.cos(ang) * 0.82 * c, c + math.sin(ang) * 0.82 * c
            ca, sa = math.cos(ang + 0.9), math.sin(ang + 0.9)
            L, W = 0.09 * c, 0.035 * c
            d.polygon([(px - ca * L, py - sa * L), (px - sa * W, py + ca * W), (px + ca * L, py + sa * L), (px + sa * W, py - ca * W)], fill=255)
        d.polygon([(c, c - 0.52 * c), (c + 0.07 * c, c - 0.4 * c), (c + 0.07 * c, c + 0.3 * c), (c - 0.07 * c, c + 0.3 * c), (c - 0.07 * c, c - 0.4 * c)],
                  fill=255)                                               # lame
        d.rectangle([c - 0.2 * c, c + 0.3 * c, c + 0.2 * c, c + 0.37 * c], fill=255)   # garde
        d.rectangle([c - 0.04 * c, c + 0.37 * c, c + 0.04 * c, c + 0.52 * c], fill=255)
    sh = _ss(n, dr)
    rays = (np.sin(a * 24) * 0.5 + 0.5) ** 8 * np.clip((r - 0.2) / 0.4, 0, 1) * (r < 0.68) * 0.4
    v = np.clip(rings + sh + rays, 0, 1)
    save_add(_rgba(v, PALE, GOLD, sh * 0.6 + rings * 0.4), 'epreuve.png')


def glaive_fantome():
    """Glaive fantome qui tombe du ciel (64 x 192, additif, pointe en bas) : lame claire, garde et poignee d'or, halo."""
    w, h = 64, 192

    def dr(d):
        d.polygon([(26, 40), (38, 40), (38, 170), (32, 190), (26, 170)], fill=255)
        d.rectangle([12, 32, 52, 40], fill=255)
        d.rectangle([28, 6, 36, 32], fill=255)
        d.ellipse([24, 0, 40, 10], fill=255)
    m = _mask(w, dr, (w, h))
    glow = _blur(m, 5) * 0.6
    edge = np.clip(m - _blur(m, 1.5), 0, 1) * 2
    v = np.clip(m * 0.7 + glow + edge, 0, 1)
    save_add(_rgba(v, PALE, GHOST, m), 'glaive_fantome.png')


def foule():
    """Foule fantome des gradins (512 x 256, additif, un panneau par travee) : trois rangs de spectateurs en toge, tetes et
    epaules, bras leves ou poings tendus, lueur bleu pale ; le rang du fond plus petit et plus pale."""
    w, h = 512, 256
    rnd = np.random.default_rng(12)
    layers = []
    for row, (y0, s, gap) in enumerate(((236, 1.0, 46), (170, 0.82, 40), (112, 0.66, 33))):
        def dr(d, k, y0=y0, s=s, gap=gap):
            x = rnd.uniform(4, gap * 0.6)
            while x < w - 6:
                hw = 15 * s + rnd.uniform(-1.5, 1.5)
                top = y0 - 74 * s
                d.ellipse([(x - 9 * s) * k, (top - 21 * s) * k, (x + 9 * s) * k, (top - 1 * s) * k], fill=255)          # tete
                d.rectangle([(x - 4 * s) * k, (top - 4 * s) * k, (x + 4 * s) * k, (top + 6 * s) * k], fill=255)          # cou
                d.ellipse([(x - hw * 1.15) * k, (top + 3 * s) * k, (x + hw * 1.15) * k, (top + 27 * s) * k], fill=255)  # epaules
                d.polygon([((x - hw * 1.12) * k, (top + 15 * s) * k), ((x + hw * 1.12) * k, (top + 15 * s) * k),
                           ((x + hw * 0.95) * k, (y0 + 20) * k), ((x - hw * 0.95) * k, (y0 + 20) * k)], fill=255)          # toge
                if rnd.random() < 0.5:                                                                                 # pli de toge en diagonale
                    d.line([((x - hw * 0.9) * k, (top + 12 * s) * k), ((x + hw * 0.7) * k, (top + 52 * s) * k)], fill=0, width=max(1, int(2 * s * k)))
                arms = rnd.random()
                for side in (-1, 1):
                    if arms < 0.35 or (arms < 0.6 and side == 1):                                                     # bras leve
                        bx, by = x + side * hw * 0.8, top + 10 * s
                        ex, ey = bx + side * rnd.uniform(6, 14) * s, by - rnd.uniform(30, 42) * s
                        d.line([(bx * k, by * k), (ex * k, ey * k)], fill=255, width=int(7 * s * k))
                        d.ellipse([(ex - 5 * s) * k, (ey - 5 * s) * k, (ex + 5 * s) * k, (ey + 5 * s) * k], fill=255)   # poing
                x += gap * rnd.uniform(0.85, 1.15)
        m = _ssw(w, h, dr)
        layers.append((m, (1.0, 0.75, 0.5)[row]))
    v = np.zeros((h, w), np.float32)
    edge_all = np.zeros((h, w), np.float32)
    for m, a in reversed(layers):                                       # du fond vers l'avant : chaque rang masque le precedent
        edge = np.clip(m - _blur(m, 1.6), 0, 1) * 2.4
        body = m * 0.28
        v = v * (1 - m * 0.85) + (body + edge) * a
        edge_all = np.maximum(edge_all * (1 - m), edge)
    y = np.mgrid[0:h, 0:w][0].astype(np.float32)
    v *= np.clip((h - y) / 40, 0, 1) * (0.85 + 0.3 * _noise((h, w), 30))
    save_add(_rgba(np.clip(v, 0, 1), (236, 244, 255), GHOST, edge_all), 'foule.png')


def laurier():
    """Couronne de laurier (128, additif) : deux branches de feuilles d'or qui se rejoignent, ruban pourpre en bas."""
    n = 128

    def dr(d, k):
        c = n * k / 2
        for side in (-1, 1):
            for i in range(11):
                t = i / 10
                ang = math.pi / 2 + side * (0.35 + t * 2.4)
                px, py = c + math.cos(ang) * 0.72 * c, c + math.sin(ang) * 0.72 * c
                tang = ang + side * math.pi / 2
                for off in (-0.55, 0.55):
                    la = tang + off * side
                    L, W = 0.16 * c, 0.055 * c
                    qx, qy = px + math.cos(la) * L * 0.6, py + math.sin(la) * L * 0.6
                    ca, sa = math.cos(la), math.sin(la)
                    d.polygon([(qx - ca * L * 0.6, qy - sa * L * 0.6), (qx - sa * W, qy + ca * W), (qx + ca * L * 0.6, qy + sa * L * 0.6),
                               (qx + sa * W, qy - ca * W)], fill=255)
    sh = _ss(n, dr)
    v = np.clip(sh + _blur(sh, 3) * 0.4, 0, 1)
    save_add(_rgba(v, PALE, GOLD, sh), 'laurier.png')


def pouce():
    """Main spectrale de la foule, pouce baisse (128, additif) : poing ferme, pouce tendu vers le bas, contour lumineux."""
    n = 128

    def dr(d):
        d.polygon([(70, 0), (100, 0), (96, 30), (66, 30)], fill=255)            # poignet (en haut)
        d.rounded_rectangle([40, 24, 98, 64], radius=12, fill=255)               # dos du poing
        for k in range(4):                                                       # quatre doigts replies, phalanges a gauche
            d.ellipse([28, 26 + k * 9, 52, 38 + k * 9], fill=255)
        d.rounded_rectangle([42, 54, 62, 124], radius=10, fill=255)            # pouce tendu vers le bas
    m = _mask(n, dr)
    gaps = _mask(n, lambda d: [d.line([(30, 35 + k * 9), (50, 35 + k * 9)], fill=255, width=2) for k in range(3)])
    m = np.clip(m - gaps * 0.7, 0, 1)
    edge = np.clip(m - _blur(m, 2), 0, 1) * 2.5
    v = np.clip(m * 0.4 + _blur(m, 4) * 0.3 + edge, 0, 1)
    save_add(_rgba(v, PALE, GOLD, edge), 'pouce.png')


def oeuf_invictus():
    shell = [(90, 84, 78), (170, 162, 152), (214, 206, 196), (244, 240, 232)]
    mark = [(x, 9, (232, 192, 96)) for x in range(5, 11)] + [(7, 7, (186, 64, 52)), (8, 7, (186, 64, 52)), (8, 6, (186, 64, 52)), (7, 11, (255, 216, 96))]
    oeuf('invictus', shell, [(255, 216, 96), (186, 64, 52), (120, 84, 46)], mark)


if __name__ == '__main__':
    taille()
    sillon()
    pilum()
    cible()
    sable()
    lion()
    cratere()
    epreuve()
    glaive_fantome()
    foule()
    laurier()
    pouce()
    oeuf_invictus()
    planche('invictus', [os.path.join(D, n) for n in ('taille.png', 'sillon.png', 'pilum.png', 'cible.png', 'sable.png', 'lion.png', 'cratere.png',
                                                       'epreuve.png', 'glaive_fantome.png', 'foule.png', 'laurier.png', 'pouce.png')])
