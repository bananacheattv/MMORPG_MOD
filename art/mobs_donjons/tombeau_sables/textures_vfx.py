#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets des mobs du Tombeau des Sables (textures/entity/tombeau_vfx/) et leurs oeufs d'apparition.
Additives (lueurs, eclats d'or) : couleur pre-multipliee par l'opacite ; translucides (sable, boule) : pleine.
Usage : python art/mobs_donjons/tombeau_sables/textures_vfx.py"""
import os
import sys

import numpy as np
from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, '..', '..', 'boss_donjons'))
from textures_commun import oeuf  # noqa: E402

ASSETS = os.path.join(ICI, '..', '..', '..', 'src', 'main', 'resources', 'assets', 'mmorpg')
D = os.path.join(ASSETS, 'textures', 'entity', 'tombeau_vfx')
SABLE = [(96, 70, 40), (130, 98, 58), (166, 128, 80), (198, 160, 106), (224, 192, 136), (244, 222, 172), (254, 244, 214)]
OR = [(70, 40, 6), (128, 82, 14), (190, 132, 24), (230, 172, 44), (250, 208, 92), (255, 238, 168), (255, 252, 230)]


def save_add(a, name):
    a = a.copy()
    a[..., :3] *= a[..., 3:4] / 255.0
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').save(os.path.join(D, name))


def save(a, name):
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').save(os.path.join(D, name))


def polar(n=64):
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    dx, dy = (x - (n - 1) / 2) / (n / 2), (y - (n - 1) / 2) / (n / 2)
    return np.hypot(dx, dy), np.arctan2(dy, dx)


def noise(w, h, scale, seed, octaves=3):
    rnd = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        g = max(2, int(scale * 2 ** o))
        base = rnd.random((g, g)).astype(np.float32)
        im = Image.fromarray((base * 255).astype(np.uint8), 'L').resize((w, h), Image.BICUBIC)
        out += amp * np.asarray(im, np.float32) / 255.0
        tot += amp
        amp *= 0.5
    return out / tot


def pal_idx(pal, v):
    return np.array(pal, np.float32)[np.clip(np.nan_to_num(v), 0, len(pal) - 1).astype(int)]


def sable():
    """Bande de 4 images (256 x 64, translucide) : bouffees de sable ocre, granuleuses, bord qui s'effiloche, coeur plus
    dense ; dessous plus sombre (ombre propre)."""
    n = 64
    out = np.zeros((n, 4 * n, 4), np.float32)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    for f in range(4):
        rnd = np.random.default_rng(4100 + f)
        nz = noise(n, n, 5, 4110 + f, 3)
        grain = rnd.random((n, n)).astype(np.float32)
        dens = np.zeros((n, n), np.float32)
        for _ in range(5):
            cx, cy, rr = rnd.uniform(22, 42), rnd.uniform(24, 40), rnd.uniform(14, 22)
            dens = np.maximum(dens, np.clip(1 - np.hypot(x - cx, y - cy) / rr, 0, 1))
        d = np.clip(dens * (0.65 + 0.7 * nz) - 0.15, 0, 1)
        shade = 2.2 + 2.6 * (1 - y / n) + 1.2 * (nz - 0.5) + (grain > 0.9) * 1.5
        sl = out[:, f * n:(f + 1) * n]
        sl[..., :3] = pal_idx(SABLE, shade)
        sl[..., 3] = np.clip(d * 1.6, 0, 1) * 235 * (grain > 0.12)
    save(out, 'sable.png')


def boule():
    """Boule de sable dore (64 x 64, translucide) : sphere granuleuse eclairee d'en haut a gauche, sillons spirales de
    sable, eclats d'or qui scintillent ; bord net."""
    n = 64
    r, a = polar(n)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    dx, dy = (x - 31.5) / 30, (y - 31.5) / 30
    z = np.sqrt(np.clip(1 - dx * dx - dy * dy, 0, 1))
    light = np.clip(-0.55 * dx - 0.6 * dy + 0.6 * z, 0, 1)
    nz = noise(n, n, 6, 4200, 3)
    swirl = 0.5 + 0.5 * np.sin(a * 3 + r * 9 + nz * 3)
    rnd = np.random.default_rng(4201)
    grain = rnd.random((n, n))
    v = 1.0 + light * 4.2 + (swirl - 0.5) * 1.0 + (grain - 0.5) * 0.8
    out = np.zeros((n, n, 4), np.float32)
    out[..., :3] = pal_idx(SABLE, v)
    gold = (grain > 0.965) & (light > 0.25)
    out[gold, :3] = OR[5]
    out[..., 3] = np.where(r < 0.97, 255, 0)
    save(out, 'boule.png')


def lueur_or():
    """Etincelle d'or (64 x 64, additif) : croix fine a quatre branches et halo doux."""
    n = 64
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    dx, dy = np.abs(x - 31.5) / 32, np.abs(y - 31.5) / 32
    cross = np.clip(1 - dx / 0.05, 0, 1) * np.clip(1 - dy, 0, 1) ** 2 + np.clip(1 - dy / 0.05, 0, 1) * np.clip(1 - dx, 0, 1) ** 2
    halo = np.clip(1 - np.hypot(dx, dy) / 0.5, 0, 1) ** 2
    v = np.clip(cross + halo * 0.7, 0, 1)
    out = np.zeros((n, n, 4), np.float32)
    out[..., :3] = pal_idx(OR, 2.5 + v * 4.4)
    out[..., 3] = v * 255
    save_add(out, 'lueur_or.png')


def onde_sable():
    """Anneau de sable souleve (256 x 256, translucide) : crete granuleuse, trainee qui s'efface vers l'interieur."""
    n = 256
    r, a = polar(n)
    nz = noise(n, n, 10, 4300, 3)
    rnd = np.random.default_rng(4301)
    grain = rnd.random((n, n))
    lumps = 0.5 + 0.5 * np.sin(a * 17 + nz * 5)
    crest = np.clip(1 - np.abs(r - 0.86 + 0.04 * lumps) / 0.1, 0, 1)
    trail = np.clip((r - 0.4) / 0.46, 0, 1) ** 2 * (r < 0.9) * 0.5
    v = np.clip(crest + trail * (0.5 + nz), 0, 1) * (r < 1) * (grain > 0.15)
    out = np.zeros((n, n, 4), np.float32)
    out[..., :3] = pal_idx(SABLE, 2.0 + 3.5 * crest + 1.2 * (nz - 0.5))
    out[..., 3] = np.clip(v * 1.2, 0, 1) * 230
    save(out, 'onde_sable.png')


FAI = [(6, 48, 44), (12, 80, 72), (22, 118, 106), (38, 160, 140), (72, 200, 176), (138, 232, 212), (208, 255, 244)]
GLYPHS = [["..#..", ".###.", "..#..", "..#..", "..#.."],                   # ankh simplifie
          [".###.", "#...#", "#.#.#", "#...#", ".###."],                   # disque solaire
          ["#.#.#", ".#.#.", "#.#.#", "....."[0:5], "#####"],              # eau
          ["##...", "#.#..", "#..#.", "#...#", "#####"],                   # pyramide
          ["..#..", ".#.#.", "#...#", ".#.#.", "..#.."],                   # oeil
          ["#...#", "#...#", "#####", "..#..", "..#.."]]                   # sceptre


def _glyph(img, cx, cy, g, cell, col, rnd):
    for j, row in enumerate(g):
        for i, ch in enumerate(row):
            if ch == '#':
                x0, y0 = int(cx + (i - 2) * cell), int(cy + (j - 2) * cell)
                img[y0:y0 + cell, x0:x0 + cell, :3] = col
                img[y0:y0 + cell, x0:x0 + cell, 3] = 255


def glyphes():
    """Bande de 4 images (256 x 64, additif) : hieroglyphes de faience lumineux (ankh, disque, oeil, sceptre) avec halo."""
    n = 64
    out = np.zeros((n, 4 * n, 4), np.float32)
    rnd = np.random.default_rng(4400)
    for f in range(4):
        img = np.zeros((n, n, 4), np.float32)
        _glyph(img, 32, 32, GLYPHS[[0, 1, 4, 5][f]], 8, FAI[6], rnd)
        a = img[..., 3] / 255.0
        blur = np.asarray(Image.fromarray((a * 255).astype(np.uint8), 'L').filter(__import__('PIL.ImageFilter', fromlist=['x']).GaussianBlur(5)), np.float32) / 255
        v = np.clip(a + blur * 1.2, 0, 1)
        sl = out[:, f * n:(f + 1) * n]
        sl[..., :3] = pal_idx(FAI, 2.5 + 4.4 * v)
        sl[..., 3] = v * 255
    save_add(out, 'glyphes.png')


def sceau():
    """Sceau solaire au sol (256 x 256, additif) : disque central rayonnant, double anneau, couronne de hieroglyphes
    entre les anneaux, rayons fins."""
    n = 256
    r, a = polar(n)
    img = np.zeros((n, n), np.float32)
    img += np.clip(1 - np.abs(r - 0.92) / 0.025, 0, 1) + np.clip(1 - np.abs(r - 0.66) / 0.02, 0, 1) * 0.9
    img += np.clip(1 - r / 0.22, 0, 1) ** 0.7
    rays = (np.abs(((a / (2 * np.pi) * 24) % 1) - 0.5) < 0.06) * (r > 0.26) * (r < 0.6) * np.clip(1 - (r - 0.26) / 0.34, 0, 1)
    img += rays * 0.8
    gl = np.zeros((n, n, 4), np.float32)
    rnd = np.random.default_rng(4410)
    for k in range(12):
        ang = k / 12 * 2 * np.pi
        cx, cy = 128 + np.cos(ang) * 101, 128 + np.sin(ang) * 101
        _glyph(gl, cx, cy, GLYPHS[k % len(GLYPHS)], 3, (255, 255, 255), rnd)
    img += gl[..., 3] / 255.0
    v = np.clip(img, 0, 1) * (r < 1)
    out = np.zeros((n, n, 4), np.float32)
    out[..., :3] = pal_idx(OR, 2.5 + v * 4.4)
    out[..., 3] = v * 255
    save_add(out, 'sceau.png')


def colonne():
    """Colonne de lumiere (64 x 256, additif, v = 0 en haut) : coeur blanc-or, stries verticales, pied eclatant, haut qui
    s'evanouit."""
    w, h = 64, 256
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    v = y / (h - 1)
    ang = x / w * 2 * np.pi
    streak = sum(np.sin(ang * k + p) for k, p in ((2, 0.3), (5, 1.1), (9, 2.2))) / 3
    a = np.clip(0.6 + 0.4 * streak, 0, 1) * np.clip(v * 1.4, 0, 1) ** 1.5 + np.clip((v - 0.85) * 5, 0, 1) * 0.6
    a = np.clip(a, 0, 1)
    out = np.zeros((h, w, 4), np.float32)
    out[..., :3] = pal_idx(OR, 3.0 + a * 3.9)
    out[..., 3] = a * 255
    save_add(out, 'colonne.png')


def griffes():
    """Trois entailles de griffes (128 x 32, additif) : u le long de l'arc (tete vive a droite, traine a gauche), v en
    travers : trois traits fins or-blanc."""
    w, h = 128, 32
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u = x / (w - 1)
    v = np.zeros((h, w), np.float32)
    for c in (6, 16, 26):
        v = np.maximum(v, np.clip(1 - np.abs(y - c) / (0.8 + 1.6 * u), 0, 1))
    v *= np.clip(u * 1.6, 0, 1) ** 1.3 * np.clip((1 - u) * 10, 0, 1)
    out = np.zeros((h, w, 4), np.float32)
    out[..., :3] = pal_idx(OR, 3.0 + v * 3.9)
    out[..., 3] = np.clip(v * 1.2, 0, 1) * 255
    save_add(out, 'griffes.png')


FAI = [(6, 48, 44), (12, 80, 72), (22, 118, 106), (38, 160, 140), (72, 200, 176), (138, 232, 212), (208, 255, 244)]


def fente():
    """Dalle fendue (256 x 256, translucide) : fissures sombres en etoile depuis l'impact, levres claires, eclats
    soulevés ; le centre est un creux noir."""
    n = 256
    rnd = np.random.default_rng(71)
    im = Image.new('L', (n, n), 0)
    from PIL import ImageDraw
    dr = ImageDraw.Draw(im)
    c = n / 2
    for k in range(9):
        a = k / 9 * 2 * np.pi + rnd.uniform(-0.25, 0.25)
        x, y, w = c, c, 7.0
        for seg in range(9):
            a += rnd.uniform(-0.45, 0.45)
            l = rnd.uniform(9, 15)
            nx, ny = x + np.cos(a) * l, y + np.sin(a) * l
            dr.line([(x, y), (nx, ny)], fill=255, width=max(1, int(w)))
            if rnd.random() < 0.35:
                b = a + rnd.choice((-1, 1)) * rnd.uniform(0.6, 1.1)
                dr.line([(nx, ny), (nx + np.cos(b) * l * 0.8, ny + np.sin(b) * l * 0.8)], fill=200, width=max(1, int(w * 0.5)))
            x, y, w = nx, ny, w * 0.8
            if np.hypot(x - c, y - c) > n * 0.47:
                break
    dr.ellipse([c - 16, c - 16, c + 16, c + 16], fill=255)
    a = np.asarray(im, np.float32) / 255.0
    edge = np.asarray(im.filter(__import__('PIL.ImageFilter', fromlist=['x']).MaxFilter(5)), np.float32) / 255.0
    r, _ = polar(n)
    out = np.zeros((n, n, 4), np.float32)
    col = np.where(a[..., None] > 0.3, np.array((24, 16, 10), np.float32), np.array((214, 190, 150), np.float32))
    out[..., :3] = col
    al = np.maximum(a * 0.95, (edge - a).clip(0, 1) * 0.55)
    al *= np.clip((1.0 - r) * 4.0, 0, 1)
    out[..., 3] = al * 255
    save(out, 'fente.png')


def epis():
    """Bande de 4 images (256 x 64, translucide, pied en bas) : touffes d'epis d'orge dores, tiges vertes jaunies, barbes
    fines, grain clair sur le dos de l'epi."""
    n = 64
    out = np.zeros((n, 4 * n, 4), np.float32)
    rnd = np.random.default_rng(73)
    GR = [(150, 120, 50), (196, 160, 70), (230, 196, 96), (248, 222, 130), (255, 238, 170), (255, 250, 220)]
    TI = [(150, 160, 70), (190, 186, 92), (226, 210, 120)]
    def px(x, y, c, a=255):
        if 0 <= x < 4 * n and 0 <= y < n:
            out[y, x, :3] = c
            out[y, x, 3] = a
    for f in range(4):
        x0 = f * n
        for st in range(rnd.integers(4, 7)):
            bx = x0 + int(rnd.uniform(14, 50))
            lean = rnd.uniform(-0.35, 0.35)
            hgt = int(rnd.uniform(34, 58))
            for y in range(hgt):
                xx = int(round(bx + lean * y))
                px(xx, n - 1 - y, TI[min(2, y * 3 // hgt)])
                px(xx + 1, n - 1 - y, TI[min(2, y * 3 // hgt)], 140)
            # epi : grains en chevron, barbes vers le haut
            top_x = bx + lean * hgt
            for k in range(9):
                yy = n - 1 - hgt + 2 + k * 2
                xx = int(round(top_x - lean * (hgt - (n - 1 - yy))))
                for dx, c in ((-1, GR[2]), (0, GR[4]), (1, GR[3])):
                    px(xx + dx, yy, c)
                    px(xx + dx, yy + 1, GR[2 if dx else 3])
                for side in (-1, 1):
                    for j in range(1, 6):
                        px(xx + side * (1 + j // 2), yy - j, GR[4] if j < 3 else GR[5], 200 - 25 * j)
    save(out, 'epis.png')


def eclats():
    """Bande de 4 images (256 x 64, translucide) : eclats de faience turquoise (triangles), glacure claire sur une arete,
    tranche d'argile rose dessous."""
    n = 64
    out = np.zeros((n, 4 * n, 4), np.float32)
    rnd = np.random.default_rng(79)
    from PIL import ImageDraw
    for f in range(4):
        im = Image.new('RGBA', (n, n), (0, 0, 0, 0))
        dr = ImageDraw.Draw(im)
        c = n / 2
        m = 3 + (f % 2)
        a0 = rnd.uniform(0, 2 * np.pi)
        pts = [(c + np.cos(a0 + k * 2 * np.pi / m + rnd.uniform(-0.3, 0.3)) * r, c + np.sin(a0 + k * 2 * np.pi / m + rnd.uniform(-0.3, 0.3)) * r)
               for k, r in enumerate(rnd.uniform(18, 28, m))]
        dr.polygon([(x + 2, y + 3) for x, y in pts], fill=(200, 120, 90, 255))       # tranche d'argile
        dr.polygon(pts, fill=FAI[4] + (255,))
        inner = [(c + (x - c) * 0.6 - 2, c + (y - c) * 0.6 - 2) for x, y in pts]
        dr.polygon(inner, fill=FAI[5] + (255,))
        dr.line(pts[:2], fill=FAI[6] + (255,), width=2)
        for k in range(len(pts)):
            dr.line([pts[k], pts[(k + 1) % len(pts)]], fill=FAI[2] + (255,), width=1)
        out[:, f * n:(f + 1) * n] = np.asarray(im, np.float32)
    save(out, 'eclats.png')


def feu():
    """Bande de 4 images (256 x 64, additif, pied en bas) : flammes du soleil, coeur blanc-or, langues orangees qui
    s'effilent vers le haut."""
    n = 64
    out = np.zeros((n, 4 * n, 4), np.float32)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    v = 1.0 - y / (n - 1)                                    # 0 en bas, 1 en haut
    for f in range(4):
        nz = noise(n, n, 4, 300 + f, 3)
        wob = (nz - 0.5) * 18 * v
        cx = (n - 1) / 2 + wob
        width = 22 * (1 - v) ** 0.7 + 2
        d = np.abs(x - cx) / width
        a = np.clip(1 - d, 0, 1) * np.clip((1 - v) * 1.4 + nz * 0.5 - 0.15, 0, 1)
        a = np.clip(a * 1.6, 0, 1) ** 1.2
        heat = np.clip(a * 1.2 - v * 0.3, 0, 1)
        col = np.stack([np.full_like(heat, 255), 80 + 160 * heat ** 1.3, 10 + 150 * heat ** 3], -1)
        out[:, f * n:(f + 1) * n, :3] = col
        out[:, f * n:(f + 1) * n, 3] = a * 255
    save_add(out, 'feu.png')


def regard():
    """Anneau hypnotique (128 x 128, additif) : cercles concentriques or et lapis, rayons fins, oeil d'Horus stylise au
    centre ; bord doux."""
    n = 128
    r, th = polar(n)
    out = np.zeros((n, n, 4), np.float32)
    rings = np.clip(1 - np.abs(((r * 5) % 1.0) - 0.5) * 6, 0, 1) * (r < 0.98)
    rays = np.clip(1 - np.abs(((th / (2 * np.pi) * 24) % 1.0) - 0.5) * 10, 0, 1) * ((r > 0.55) & (r < 0.9))
    a = np.maximum(rings, rays * 0.6) * np.clip((1 - r) * 6, 0, 1)
    band = ((r * 5).astype(int) % 2)
    col = np.where(band[..., None] == 0, np.array(OR[5], np.float32), np.array((110, 150, 240), np.float32))
    out[..., :3] = col
    out[..., 3] = a * 255
    save_add(out, 'regard.png')


def plume_or():
    """Bande de 4 images (256 x 64, translucide) : plume d'or (rachis clair, vexille d'or a bandes de lapis), inclinee,
    pointe en haut a droite."""
    n = 64
    out = np.zeros((n, 4 * n, 4), np.float32)
    LAP = [(20, 36, 94), (30, 54, 126), (44, 78, 160)]
    for f in range(4):
        ang = np.radians(40 + f * 12)
        y, x = np.mgrid[0:n, 0:n].astype(np.float32)
        cx, cy = n / 2, n / 2
        dx, dy = x - cx, y - cy
        along = dx * np.cos(ang) - dy * np.sin(ang)                      # le long du rachis
        across = dx * np.sin(ang) + dy * np.cos(ang)
        L = 26.0
        u = (along + L) / (2 * L)
        width = 7.5 * np.sin(np.clip(u, 0, 1) * np.pi) ** 0.7 * (1 - 0.25 * u)
        inside = (np.abs(across) < width) & (u > 0) & (u < 1)
        band = ((u * 7).astype(int) % 2 == 1) & (np.abs(across) > 1.2)
        col = np.where(band[..., None], np.array(LAP[2], np.float32), np.array(OR[4], np.float32))
        col = np.where((np.abs(across) < 1.0)[..., None], np.array(OR[6], np.float32), col)
        edge = inside & (np.abs(across) > width - 1.2)
        col = np.where(edge[..., None], np.array(OR[5], np.float32), col)
        out[:, f * n:(f + 1) * n, :3] = col
        out[:, f * n:(f + 1) * n, 3] = inside * 255
    save(out, 'plume_or.png')


def disque_re():
    """Disque d'Aton (256 x 256, additif) : soleil central, rayons fins qui s'ecartent et finissent par de petites mains
    (ankh tenus), couronne de hieroglyphes ; bord doux."""
    n = 256
    from PIL import ImageDraw
    im = Image.new('L', (n, n), 0)
    dr = ImageDraw.Draw(im)
    c = n / 2
    dr.ellipse([c - 34, c - 34, c + 34, c + 34], fill=255)
    dr.ellipse([c - 42, c - 42, c + 42, c + 42], outline=200, width=3)
    for k in range(20):
        a = k / 20 * 2 * np.pi
        x0, y0 = c + np.cos(a) * 46, c + np.sin(a) * 46
        x1, y1 = c + np.cos(a) * 112, c + np.sin(a) * 112
        dr.line([(x0, y0), (x1, y1)], fill=170, width=3)
        hx, hy = c + np.cos(a) * 116, c + np.sin(a) * 116
        dr.ellipse([hx - 5, hy - 5, hx + 5, hy + 5], fill=230)
    dr.ellipse([c - 124, c - 124, c + 124, c + 124], outline=120, width=2)
    a = np.asarray(im, np.float32) / 255.0
    r, _ = polar(n)
    out = np.zeros((n, n, 4), np.float32)
    out[..., :3] = pal_idx(OR, 3.0 + a * 3.9)
    core = r < 0.28
    out[core, :3] = np.array((255, 150, 90), np.float32)
    out[..., 3] = a * np.clip((1.02 - r) * 8, 0, 1) * 255
    save_add(out, 'disque_re.png')


def rayon():
    """Rayon solaire (64 x 32, additif) : u le long du rayon (pulsations), v en travers : coeur blanc, bord or doux."""
    w, h = 64, 32
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    v = (y - (h - 1) / 2) / (h / 2)
    core = np.exp(-(v / 0.22) ** 2)
    glow = np.exp(-(v / 0.6) ** 2) * (0.75 + 0.25 * np.sin(x / w * 2 * np.pi * 3))
    a = np.clip(core + glow * 0.7, 0, 1)
    out = np.zeros((h, w, 4), np.float32)
    out[..., 0] = 255
    out[..., 1] = 180 + 75 * core
    out[..., 2] = 60 + 195 * core
    out[..., 3] = a * 255
    save_add(out, 'rayon.png')


def oeufs():
    marks = [(x, y, (246, 204, 88)) for x in range(4, 12) for y in range(4, 11) if (x - 7.5) ** 2 / 16 + (y - 7) ** 2 / 12 < 1]
    marks += [(7, y, (40, 60, 140)) for y in range(5, 11)] + [(8, y, (40, 60, 140)) for y in range(5, 11)]
    marks += [(x, 3, (191, 132, 24)) for x in range(5, 11)] + [(6, 4, (240, 122, 78)), (9, 4, (240, 122, 78))]
    marks += [(3, 6, (20, 18, 16)), (12, 6, (20, 18, 16)), (2, 8, (20, 18, 16)), (13, 8, (20, 18, 16)), (3, 10, (20, 18, 16)), (12, 10, (20, 18, 16))]
    marks2 = [(x, y, (192, 154, 100)) for x in range(4, 13) for y in range(8, 12)] + [(x, y, (220, 188, 132)) for x in range(9, 13) for y in range(3, 8)]
    marks2 += [(x, 3, (44, 78, 160)) for x in range(9, 13)] + [(x, 5, (226, 170, 44)) for x in range(9, 13)] + [(10, 6, (255, 220, 110)), (12, 6, (255, 220, 110))]
    marks2 += [(4, 12, (226, 170, 44)), (12, 12, (226, 170, 44)), (3, 7, (44, 78, 160))]
    marks3 = [(x, y, (20, 22, 40)) for x in range(5, 11) for y in range(2, 6)] + [(6, 4, (208, 255, 244)), (9, 4, (208, 255, 244))]
    marks3 += [(x, 8, (20, 18, 16)) for x in range(4, 12)] + [(7, y, (20, 18, 16)) for y in range(10, 14)] + [(8, 11, (20, 18, 16))]
    marks3 += [(3, y, (134, 86, 42)) for y in range(4, 12)] + [(12, y, (134, 86, 42)) for y in range(4, 12)] + [(2, 4, (168, 116, 64)), (13, 4, (168, 116, 64))]
    oeuf('ushabti', [(12, 80, 72), (22, 118, 106), (38, 160, 140), (72, 200, 176)], [(20, 22, 40), (134, 86, 42), (208, 255, 244)], marks3)
    marks4 = [(x, y, (44, 78, 160)) for x in range(5, 11) for y in range(6, 13) if (x + y) % 3] + [(x, y, (226, 170, 44)) for x in range(6, 10) for y in range(2, 5)]
    marks4 += [(6, 3, (255, 122, 78)), (9, 3, (255, 122, 78))] + [(4, y, (72, 200, 176)) for y in range(5, 11)] + [(11, y, (72, 200, 176)) for y in range(5, 11)]
    oeuf('uraeus', [(30, 54, 126), (44, 78, 160), (74, 112, 196), (226, 170, 44)], [(226, 170, 44), (212, 72, 42), (72, 200, 176)], marks4)
    marks5 = [(x, y, (226, 170, 44)) for x in range(5, 11) for y in range(6, 11)] + [(x, y, (44, 78, 160)) for x in range(2, 5) for y in range(5, 9)]
    marks5 += [(x, y, (44, 78, 160)) for x in range(11, 14) for y in range(5, 9)] + [(x, y, (240, 90, 50)) for x in range(6, 10) for y in range(1, 4)]
    marks5 += [(7, 7, (20, 18, 16)), (8, 7, (20, 18, 16)), (7, 8, (44, 78, 160))]
    oeuf('horakhet', [(140, 90, 16), (191, 132, 24), (226, 170, 44), (246, 204, 88)], [(44, 78, 160), (212, 72, 42), (72, 200, 176)], marks5)
    oeuf('sphinxet', [(126, 90, 52), (160, 122, 74), (192, 154, 100), (220, 188, 132)], [(44, 78, 160), (226, 170, 44), (72, 200, 176)], marks2)
    oeuf('scarabor', [(90, 58, 16), (140, 90, 16), (191, 132, 24), (226, 170, 44)], [(44, 78, 160), (72, 200, 176), (240, 122, 78)], marks)


if __name__ == '__main__':
    os.makedirs(D, exist_ok=True)
    sable()
    boule()
    lueur_or()
    onde_sable()
    glyphes()
    sceau()
    colonne()
    griffes()
    fente()
    epis()
    eclats()
    feu()
    regard()
    plume_or()
    disque_re()
    rayon()
    oeufs()
    print('textures tombeau_vfx ecrites')
