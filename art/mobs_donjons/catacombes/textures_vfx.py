#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets des mobs des Catacombes (textures/entity/catacombes_vfx/) et leurs oeufs d'apparition.
Additives (voix, ames, notes) : couleur pre-multipliee par l'opacite ; translucides (visages, os) : pleine.
Usage : python art/mobs_donjons/catacombes/textures_vfx.py"""
import os
import sys

import numpy as np
from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, '..', '..', 'boss_donjons'))
from textures_commun import oeuf  # noqa: E402

ASSETS = os.path.join(ICI, '..', '..', '..', 'src', 'main', 'resources', 'assets', 'mmorpg')
D = os.path.join(ASSETS, 'textures', 'entity', 'catacombes_vfx')
AME = [(20, 26, 52), (34, 48, 88), (52, 74, 128), (78, 106, 168), (114, 144, 204), (162, 188, 232), (219, 232, 255)]
ROUGE = (196, 52, 38)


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


# ---------------------------------------------------------------------------------------------- Chantre

def onde_voix():
    """Onde de voix (128 x 128, additif) : anneau principal net et lumineux, deux echos plus fins a l'interieur, cassures
    regulieres (la voix vibre), lueur bleu pale ; centre vide."""
    n = 128
    r, th = polar(n)
    out = np.zeros((n, n, 4), np.float32)
    wob = 0.025 * np.sin(th * 9) + 0.015 * np.sin(th * 23 + 1.0)
    main = np.clip(1 - np.abs(r + wob - 0.86) * 22, 0, 1)
    echo1 = np.clip(1 - np.abs(r - wob - 0.7) * 34, 0, 1) * 0.6
    echo2 = np.clip(1 - np.abs(r + wob * 0.5 - 0.56) * 44, 0, 1) * 0.35
    glow = np.clip(1 - np.abs(r - 0.82) * 6, 0, 1) * 0.35
    breaks = 0.75 + 0.25 * np.clip(np.sin(th * 14) * 3, -1, 1)
    a = np.maximum.reduce([main * breaks, echo1 * breaks, echo2, glow]) * (r < 0.99)
    col = np.where((main > 0.5)[..., None], np.array(AME[6], np.float32), np.array(AME[5], np.float32))
    out[..., :3] = col
    out[..., 3] = np.clip(a, 0, 1) * 255
    save_add(out, 'onde_voix.png')


def portee():
    """Portee qui flotte (256 x 32, additif) : quatre lignes de portee gregorienne (bleu pale), neumes carres lumineux
    poses dessus, cle d'ut ; les deux bouts s'estompent."""
    w, h = 256, 32
    out = np.zeros((h, w, 4), np.float32)
    rnd = np.random.default_rng(31)
    fade = np.clip(np.minimum(np.arange(w), w - 1 - np.arange(w)) / 28.0, 0, 1)
    lines = [7, 13, 19, 25]
    for y in lines:
        out[y, :, :3] = AME[5]
        out[y, :, 3] = 150 * fade
        out[y - 1, :, 3] = np.maximum(out[y - 1, :, 3], 40 * fade)
        out[y - 1, :, :3] = AME[4]
    x = 22
    while x < w - 16:
        y = lines[rnd.integers(0, 4)] + rnd.choice([-3, 0])
        k = rnd.integers(0, 3)
        for dx in range(5):
            for dy in range(5):
                yy = y - 2 + dy
                if 0 <= yy < h:
                    out[yy, x + dx, :3] = AME[6]
                    out[yy, x + dx, 3] = 255 * fade[x]
        if k == 1:                                              # virga : hampe a droite
            for dy in range(9):
                yy = y + 2 + dy
                if yy < h:
                    out[yy, x + 4, :3] = AME[6]
                    out[yy, x + 4, 3] = 230 * fade[x]
        elif k == 2:                                            # podatus : deux notes empilees
            for dx in range(5):
                for dy in range(4):
                    yy = y - 8 + dy
                    if 0 <= yy:
                        out[yy, x + dx, :3] = AME[6]
                        out[yy, x + dx, 3] = 255 * fade[x]
            for dy in range(-6, 0):
                out[y + dy, x + 4, 3] = 230 * fade[x]
                out[y + dy, x + 4, :3] = AME[6]
        x += 14 + int(rnd.integers(0, 10))
    for dy in range(-6, 7):                                      # cle d'ut
        out[16 + dy, 10, :3] = AME[6]
        out[16 + dy, 10, 3] = 220
    for dx in range(3):
        out[13, 11 + dx, :3] = AME[6]
        out[13, 11 + dx, 3] = 220
        out[19, 11 + dx, :3] = AME[6]
        out[19, 11 + dx, 3] = 220
    save_add(out, 'portee.png')


def neume():
    """Note d'ame (bande de 4 images, 256 x 64, additif) : neume carre lumineux (punctum, virga, podatus, clivis), coeur
    blanc, halo bleu pale, petites etincelles."""
    n = 64
    out = np.zeros((n, 4 * n, 4), np.float32)
    rnd = np.random.default_rng(37)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    shapes = [[(24, 24, 16, 16)], [(22, 20, 16, 16), (34, 20, 4, 30)], [(24, 34, 14, 12), (24, 14, 14, 12), (34, 14, 4, 32)],
              [(14, 16, 14, 12), (30, 30, 14, 12), (14, 16, 4, 26)]]
    for f, sh in enumerate(shapes):
        core = np.zeros((n, n), np.float32)
        for (x0, y0, w, h) in sh:
            core = np.maximum(core, ((xx >= x0) & (xx < x0 + w) & (yy >= y0) & (yy < y0 + h)).astype(np.float32))
        im = Image.fromarray((core * 255).astype(np.uint8), 'L')
        from PIL import ImageFilter
        halo = np.asarray(im.filter(ImageFilter.GaussianBlur(7)), np.float32) / 255.0
        halo2 = np.asarray(im.filter(ImageFilter.GaussianBlur(2)), np.float32) / 255.0
        a = np.clip(core + halo2 * 0.7 + halo * 1.2, 0, 1)
        col = np.where((core > 0.5)[..., None], np.array(AME[6], np.float32),
                       np.where((halo2 > 0.3)[..., None], np.array(AME[5], np.float32), np.array(AME[4], np.float32)))
        for _ in range(6):
            sx, sy = int(rnd.integers(4, n - 4)), int(rnd.integers(4, n - 4))
            a[sy, sx] = 1.0
            col[sy, sx] = AME[6]
        out[:, f * n:(f + 1) * n, :3] = col
        out[:, f * n:(f + 1) * n, 3] = a * 255
    save_add(out, 'neume.png')


def visage():
    """Choriste mort (bande de 4 images, 512 x 128, translucide) : visage d'ame emacie, orbites creuses, bouche qui
    s'ouvre de plus en plus en O (image 0 fermee, 3 hurlante), capuche de brume qui s'effiloche vers le bas."""
    n = 128
    out = np.zeros((n, 4 * n, 4), np.float32)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    nx, ny = (xx - 63.5) / 64, (yy - 63.5) / 64
    nz = noise(n, n, 5, 41)
    for f in range(4):
        op = f / 3.0
        head = ((nx / 0.42) ** 2 + ((ny + 0.05) / (0.56 + 0.04 * op)) ** 2) < 1
        hood = ((nx / 0.62) ** 2 + ((ny + 0.1) / 0.72) ** 2) < 1
        tail = (ny > 0.2) & (np.abs(nx) < 0.62 - (ny - 0.2) * 0.5) & (nz > 0.3 + (ny - 0.2) * 0.9)
        a = np.zeros((n, n), np.float32)
        col = np.zeros((n, n, 3), np.float32)
        body = hood | tail
        a[body] = 0.55
        col[body] = AME[2]
        a[head] = 0.92
        shade = np.clip(0.5 + 0.5 * (-ny) + 0.25 * nz - 0.6 * np.abs(nx), 0, 1)
        idx = np.clip((3 + shade * 3).astype(int), 0, 6)
        col[head] = np.array(AME, np.float32)[idx][head]
        for sx in (-1, 1):                                       # orbites creuses
            ex = nx - sx * 0.17
            ey = ny + 0.1 - ex * sx * 0.45                        # orbites tombantes vers l'exterieur (affliction)
            eye = ((ex / 0.1) ** 2 + (ey / (0.17 - 0.03 * op)) ** 2) < 1
            col[eye] = AME[0]
            a[eye] = 0.98
            pupil = ((ex / 0.03) ** 2 + ((ey - 0.03) / 0.03) ** 2) < 1
            col[pupil] = AME[5]
            brow = ((ex / 0.13) ** 2 + ((ey + 0.2) / 0.05) ** 2) < 1
            col[brow & head] = col[brow & head] * 0.7
        mouth = ((nx / (0.06 + 0.1 * op)) ** 2 + ((ny - 0.25 - 0.06 * op) / (0.04 + 0.2 * op)) ** 2) < 1
        col[mouth] = AME[0]
        a[mouth] = 0.98
        cheeks = head & (np.abs(nx) > 0.22) & (ny > 0.0) & (ny < 0.2)
        col[cheeks] = col[cheeks] * 0.75
        out[:, f * n:(f + 1) * n, :3] = col
        out[:, f * n:(f + 1) * n, 3] = a * 255
    save(out, 'visage.png')


def cercle_requiem():
    """Cercle du requiem au sol (256 x 256, additif) : double anneau, portee circulaire a quatre lignes avec ses neumes
    carres, croix pattees aux quatre points ; bord doux."""
    n = 256
    r, th = polar(n)
    out = np.zeros((n, n, 4), np.float32)
    a = np.zeros((n, n), np.float32)
    a = np.maximum(a, np.clip(1 - np.abs(r - 0.95) * 70, 0, 1))
    a = np.maximum(a, np.clip(1 - np.abs(r - 0.9) * 90, 0, 1) * 0.7)
    for k in range(4):
        rr = 0.62 + k * 0.05
        a = np.maximum(a, np.clip(1 - np.abs(r - rr) * 160, 0, 1) * 0.55)
    seg = (th / (2 * np.pi) * 28) % 1.0
    notes = (seg > 0.35) & (seg < 0.6) & (np.abs(r - (0.645 + 0.05 * ((np.floor(th / (2 * np.pi) * 28) * 7) % 3))) < 0.022)
    a = np.maximum(a, notes.astype(np.float32))
    for q in range(4):
        ang = q * np.pi / 2 + np.pi / 4
        d = np.abs(((th - ang + np.pi) % (2 * np.pi)) - np.pi)
        a = np.maximum(a, ((d < 0.05) & (r > 0.76) & (r < 0.88)).astype(np.float32))
        a = np.maximum(a, ((d < 0.16 - (r - 0.76) * 0.9) & (r > 0.76) & (r < 0.8)).astype(np.float32) * 0.9)
    a = np.maximum(a, np.clip(1 - r, 0, 1) ** 2 * 0.25)
    a *= (r < 0.99)
    col = np.where((a > 0.8)[..., None], np.array(AME[6], np.float32), np.array(AME[5], np.float32))
    out[..., :3] = col
    out[..., 3] = np.clip(a, 0, 1) * 255
    save_add(out, 'cercle_requiem.png')


# ---------------------------------------------------------------------------------------------- Gargouillard
EAU = [(14, 20, 14), (24, 34, 22), (36, 50, 32), (52, 70, 44), (74, 94, 58), (104, 124, 80), (150, 170, 120), (200, 214, 170)]
CAL = [(30, 30, 34), (48, 47, 52), (69, 68, 72), (92, 91, 94), (117, 115, 117), (143, 140, 139), (171, 167, 162), (200, 195, 186)]


def jet_croupi():
    """Jet d'eau croupie (256 x 32, translucide, u le long du jet) : eau vert-brun opaque au centre, filets plus clairs qui
    filent, bords qui s'effilochent en gouttes ; ecume claire par endroits."""
    w, h = 256, 32
    out = np.zeros((h, w, 4), np.float32)
    nz = noise(w, h, 6, 51)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = np.abs(yy - (h - 1) / 2) / (h / 2)
    edge = 0.75 + 0.2 * np.sin(xx * 0.21) + 0.12 * (nz - 0.5) * 2
    a = np.clip((edge - v) * 5, 0, 1)
    streak = (np.sin(xx * 0.09 + yy * 0.9) * 0.5 + 0.5) * (1 - v)
    lvl = 3.0 + streak * 2.6 + nz * 1.4 - v * 1.6
    col = np.array(EAU, np.float32)[np.clip(lvl.astype(int), 0, 7)]
    foam = (nz > 0.68) & (v < 0.55)
    col[foam] = EAU[7]
    out[..., :3] = col
    out[..., 3] = a * (150 + 90 * streak + 30 * foam)
    save(out, 'jet_croupi.png')


def flaque_croupie():
    """Mare d'eau croupie au sol (256 x 256, translucide) : eau sombre vert-brun, bord irregulier, ecume et lentilles
    d'eau, quelques os et feuilles mortes qui flottent, reflets clairs."""
    n = 256
    r, th = polar(n)
    out = np.zeros((n, n, 4), np.float32)
    nz = noise(n, n, 5, 53)
    rim = 0.84 + 0.05 * np.sin(th * 5 + 1) + 0.035 * np.sin(th * 11) + (nz - 0.5) * 0.12
    a = np.clip((rim - r) * 14, 0, 1)
    lvl = 1.1 + nz * 2.0 + np.clip(r / rim, 0, 1) * 0.9
    col = np.array(EAU, np.float32)[np.clip(lvl.astype(int), 0, 7)]
    rnd = np.random.default_rng(57)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    for _ in range(70):                                          # lentilles d'eau / ecume
        cx, cy = rnd.uniform(30, n - 30), rnd.uniform(30, n - 30)
        m = (xx - cx) ** 2 + (yy - cy) ** 2 < rnd.uniform(2, 9)
        col[m] = EAU[6] if rnd.random() < 0.6 else (120, 150, 60)
    for _ in range(4):                                           # os qui flottent
        cx, cy, ang = rnd.uniform(70, n - 70), rnd.uniform(70, n - 70), rnd.uniform(0, np.pi)
        dx, dy = np.cos(ang), np.sin(ang)
        t = (xx - cx) * dx + (yy - cy) * dy
        q = np.abs(-(xx - cx) * dy + (yy - cy) * dx)
        bone = (np.abs(t) < 12) & (q < 2.2) | (((np.abs(t) - 12) ** 2 + q ** 2) < 12)
        col[bone] = (206, 196, 166)
    gl = (np.abs(np.sin(xx * 0.05 + yy * 0.03)) > 0.997) & (r < rim - 0.15) & (nz > 0.5)
    col[gl] = EAU[7]
    out[..., :3] = col
    out[..., 3] = a * 225
    save(out, 'flaque_croupie.png')


def cratere():
    """Dalle qui eclate (256 x 256, translucide) : etoile de fissures noires bordees de clair, eclats de dalle souleves,
    poussiere claire au centre."""
    n = 256
    r, th = polar(n)
    out = np.zeros((n, n, 4), np.float32)
    rnd = np.random.default_rng(59)
    a = np.zeros((n, n), np.float32)
    col = np.zeros((n, n, 3), np.float32)
    for k in range(9):
        ang = k * 2 * np.pi / 9 + rnd.uniform(-0.25, 0.25)
        length = rnd.uniform(0.55, 0.95)
        wob = rnd.uniform(0.02, 0.05)
        d = np.abs(((th - ang - wob * np.sin(r * 9 + k) - 0.06 * r + np.pi) % (2 * np.pi)) - np.pi) * r
        crack = (d < 0.012 + 0.02 * (1 - r)) & (r < length)
        lip = (d < 0.03 + 0.025 * (1 - r)) & (r < length) & ~crack
        a[crack] = 1.0
        col[crack] = CAL[0]
        a[lip] = np.maximum(a[lip], 0.8)
        col[lip] = CAL[6]
    ring = np.abs(r - 0.33 - 0.02 * np.sin(th * 7)) < 0.012
    a[ring] = 1.0
    col[ring] = CAL[0]
    dust = np.clip(1 - r / 0.36, 0, 1) * (noise(n, n, 8, 61) > 0.42)
    a = np.maximum(a, dust * 0.55)
    col[dust > 0] = np.where(a[dust > 0, None] > 0.9, col[dust > 0], np.array(CAL[5], np.float32))
    out[..., :3] = col
    out[..., 3] = np.clip(a, 0, 1) * 255
    save(out, 'cratere.png')


def gravats():
    """Gravats de calcaire (bande de 4 images, 256 x 64, translucide) : eclats anguleux, face eclairee, arete sombre."""
    n = 64
    out = np.zeros((n, 4 * n, 4), np.float32)
    rnd = np.random.default_rng(67)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    for f in range(4):
        from PIL import ImageDraw
        k = int(rnd.integers(5, 8))
        ang = np.sort(rnd.uniform(0, 2 * np.pi, k))
        rad = rnd.uniform(17, 28, k)
        pts = [(32 + np.cos(a_) * r_, 32 + np.sin(a_) * r_) for a_, r_ in zip(ang, rad)]
        m = Image.new('L', (n, n), 0)
        ImageDraw.Draw(m).polygon(pts, fill=255)
        inside = np.asarray(m, np.float32) / 255.0
        shade = np.clip(3 + ((32 - yy) * 0.07 + (32 - xx) * 0.035) + (rnd.random() - 0.5), 1, 7).astype(int)
        col = np.array(CAL, np.float32)[shade]
        ridge = np.abs((xx - 32) * np.sin(ang[0]) - (yy - 32) * np.cos(ang[0])) < 1.2
        col[ridge] = CAL[1]
        out[:, f * n:(f + 1) * n, :3] = col
        out[:, f * n:(f + 1) * n, 3] = inside * 255
    save(out, 'gravats.png')


def gouttes():
    """Gouttes d'eau croupie (bande de 4 images, 256 x 64, translucide) : goutte allongee, reflet clair."""
    n = 64
    out = np.zeros((n, 4 * n, 4), np.float32)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    for f in range(4):
        s = 0.7 + 0.1 * f
        dx, dy = (xx - 32) / (11 * s), (yy - 36) / (16 * s)
        body = dx ** 2 + np.where(dy < 0, (dy * 0.6) ** 2, dy ** 2) < 1
        col = np.array(EAU, np.float32)[np.clip((4 - dy * 1.5).astype(int), 1, 7)]
        hl = ((xx - 27) ** 2 + (yy - 32) ** 2) < 10 * s
        col[hl] = EAU[7]
        out[:, f * n:(f + 1) * n, :3] = col
        out[:, f * n:(f + 1) * n, 3] = body * 235
    save(out, 'gouttes.png')


# ---------------------------------------------------------------------------------------------- Flagellant
FER = [(18, 18, 20), (30, 31, 34), (46, 48, 52), (67, 70, 75), (92, 96, 102), (122, 127, 134), (158, 163, 170)]
ROUILLE = [(22, 12, 8), (42, 22, 16), (68, 36, 24), (96, 52, 32), (126, 74, 42), (158, 102, 56), (192, 136, 80)]
SANG = [(30, 4, 4), (62, 8, 8), (100, 14, 12), (140, 22, 18), (178, 34, 26), (210, 60, 44)]


def _maillon(n, edge, seed):
    """Un maillon de chaine (n x n) : ovale de fer face (edge False) ou vu par la tranche (barre epaisse), rouille par
    plaques, reflet clair en haut a gauche, contour sombre."""
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    c = (n - 1) / 2
    if edge:
        dx, dy = (xx - c) / (n * 0.16), (yy - c) / (n * 0.46)
        r = np.hypot(dx, dy)
        body = r < 1
        shade = 1 - np.clip(dx * 0.5 + 0.5, 0, 1)
    else:
        dx, dy = (xx - c) / (n * 0.3), (yy - c) / (n * 0.46)
        r = np.hypot(dx, dy)
        body = (r < 1) & (r > 0.5)
        shade = np.clip(1 - (yy + xx) / (2 * n), 0, 1) * 0.8 + 0.2 * np.clip(1 - np.abs(r - 0.75) * 4, 0, 1)
    rust = noise(n, n, 3, seed) > 0.56
    out = np.zeros((n, n, 4), np.float32)
    idx = np.clip((2.5 + shade * 4.5).astype(int), 0, 6)
    col = np.array(FER, np.float32)[idx]
    col[rust] = np.array(ROUILLE, np.float32)[np.clip(idx[rust], 2, 6)]
    rim = body & ~(np.roll(body, 1, 0) & np.roll(body, -1, 0) & np.roll(body, 1, 1) & np.roll(body, -1, 1))
    col[rim] = FER[2]
    out[..., :3] = col
    out[..., 3] = body * 255
    return out


def maillons():
    """Maillons de chaine (bande de 2 images, 64 x 32, translucide, maillon couche : grand axe selon u) : face puis
    tranche, a alterner le long de la chaine."""
    n = 32
    out = np.zeros((n, 2 * n, 4), np.float32)
    out[:, :n] = np.transpose(_maillon(n, False, 41), (1, 0, 2))
    out[:, n:] = np.transpose(_maillon(n, True, 42), (1, 0, 2))
    save(out, 'maillons.png')


def grappin():
    """Grappin (64 x 32, translucide, pointe a droite) : tige de fer, anneau au talon, trois dents recourbees en arriere
    (une vue de face, deux de profil), pointes eclaircies, rouille."""
    w, h = 64, 32
    out = np.zeros((h, w, 4), np.float32)
    img = Image.new('RGBA', (w * 4, h * 4), (0, 0, 0, 0))
    from PIL import ImageDraw
    d = ImageDraw.Draw(img)
    S = 4
    d.ellipse([2 * S, 11 * S, 12 * S, 21 * S], outline=FER[4] + (255,), width=3 * S)                  # anneau
    d.rectangle([11 * S, 14 * S, 52 * S, 18 * S], fill=FER[3] + (255,))                                # tige
    d.rectangle([11 * S, 14 * S, 52 * S, 15 * S], fill=FER[5] + (255,))
    for sgn in (-1, 1):                                                                               # dents de profil
        d.line([(52 * S, 16 * S), (60 * S, (16 + sgn * 6) * S), (55 * S, (16 + sgn * 12) * S), (48 * S, (16 + sgn * 11) * S)],
               fill=FER[4] + (255,), width=3 * S, joint='curve')
        d.polygon([(48 * S, (16 + sgn * 9) * S), (44 * S, (16 + sgn * 13) * S), (50 * S, (16 + sgn * 13) * S)], fill=FER[6] + (255,))
    d.line([(52 * S, 16 * S), (63 * S, 16 * S)], fill=FER[5] + (255,), width=3 * S)                    # dent de face
    d.polygon([(60 * S, 12 * S), (64 * S, 16 * S), (60 * S, 20 * S)], fill=FER[6] + (255,))
    a = np.asarray(img.resize((w, h), Image.LANCZOS), np.float32)
    rust = (noise(w, h, 5, 43) > 0.6) & (a[..., 3] > 0)
    a[rust, :3] = a[rust, :3] * 0.4 + np.array(ROUILLE[4], np.float32) * 0.6
    a[..., 3] = np.where(a[..., 3] > 90, 255, 0)
    save(a, 'grappin.png')


def sang():
    """Gouttes de sang (bande de 4 images, 256 x 64, translucide) : gouttes, eclaboussure en etoile, filet, petites
    perles ; sang sombre, reflet rouge vif."""
    n = 64
    out = np.zeros((n, 4 * n, 4), np.float32)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    rnd = np.random.default_rng(44)
    for f in range(4):
        a = np.zeros((n, n), bool)
        blobs = [(32, 34, 12, 15)] if f == 0 else [(32 + rnd.normal() * 12, 32 + rnd.normal() * 12, 4 + rnd.random() * 6, 4 + rnd.random() * 6)
                                                    for _ in range(3 + 2 * f)]
        if f == 1:
            th = np.arctan2(yy - 32, xx - 32)
            a |= np.hypot(xx - 32, yy - 32) < 10 + 8 * np.clip(np.sin(th * 7), 0, 1) ** 3
        for (cx, cy, rx, ry) in blobs:
            a |= ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 < 1
        idx = np.clip((3 + (32 - yy) / 14).astype(int), 1, 4)
        col = np.array(SANG, np.float32)[idx]
        hl = a & ~np.roll(a, 3, 0) | (a & ~np.roll(a, 2, 1))
        col[hl] = SANG[5]
        out[:, f * n:(f + 1) * n, :3] = col
        out[:, f * n:(f + 1) * n, 3] = a * 240
    save(out, 'sang.png')


def chaines_sol():
    """Chaines qui jaillissent du sol (bande de 4 images, 256 x 128, translucide, bas = sol) : une chaine verticale de
    maillons alternes qui ondule et finit par un crochet, dalle soulevee et poussiere a la base."""
    w, h = 64, 128
    out = np.zeros((h, 4 * w, 4), np.float32)
    face, tranche = _maillon(24, False, 45), _maillon(24, True, 46)
    rnd = np.random.default_rng(47)
    for f in range(4):
        fr = np.zeros((h, w, 4), np.float32)
        ph, amp = rnd.random() * 6, 3 + 3 * rnd.random()
        top = 20 + f * 4
        for k, y in enumerate(range(h - 26, top, -16)):
            x = int(w / 2 - 12 + amp * np.sin(y / 18 + ph))
            m = face if k % 2 == 0 else tranche
            sub = fr[y - 12:y + 12, x:x + 24]
            mask = m[..., 3:4] > 0
            fr[y - 12:y + 12, x:x + 24] = np.where(mask, m, sub)
        # crochet au sommet
        img = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        from PIL import ImageDraw
        d = ImageDraw.Draw(img)
        x0 = int(w / 2 + amp * np.sin(top / 18 + ph))
        d.arc([x0 - 12, top - 18, x0 + 12, top + 6], 160, 20 + 360, fill=FER[5] + (255,), width=4)
        d.polygon([(x0 + 12, top - 8), (x0 + 17, top + 1), (x0 + 7, top - 2)], fill=FER[6] + (255,))
        hk = np.asarray(img, np.float32)
        fr = np.where(hk[..., 3:4] > 0, hk, fr)
        # dalle soulevee et eclats a la base
        for _ in range(6):
            cx, cy = w / 2 + rnd.normal() * 14, h - 6 + rnd.random() * 4
            ry, rx = 3 + rnd.random() * 3, 5 + rnd.random() * 6
            yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
            m = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 < 1
            g = 110 + rnd.random() * 40
            fr[m] = (g, g * 0.97, g * 0.95, 255)
        out[:, f * w:(f + 1) * w] = fr
    save(out, 'chaines_sol.png')


def sceau_penitence():
    """Sceau de penitence (256 x 256, translucide, decal au sol) : dalle fendue en etoile autour d'un cercle de maillons
    rouilles, sang dans les fissures, bord qui s'estompe."""
    n = 256
    r, th = polar(n)
    out = np.zeros((n, n, 4), np.float32)
    rnd = np.random.default_rng(48)
    crack = np.zeros((n, n), np.float32)
    for k in range(11):
        a0 = rnd.random() * 2 * np.pi
        wob = a0 + 0.012 * np.sin(r * 9 + k) + 0.006 * np.sin(r * 31)
        d = np.abs(np.angle(np.exp(1j * (th - wob)))) * r * n / 2
        crack = np.maximum(crack, np.clip(1 - d / (1.4 + 2.4 * (1 - r)), 0, 1) * (r > 0.08) * (r < 0.6 + 0.35 * rnd.random()))
    ring = np.clip(1 - np.abs(r - 0.42) * 30, 0, 1)
    links = 0.5 + 0.5 * np.sign(np.sin(th * 24))
    col = np.zeros((n, n, 3), np.float32)
    col[:] = (44, 40, 40)
    col[crack > 0.05] = (120, 114, 110)                                                       # bord de dalle eclate
    col[crack > 0.3] = SANG[1]
    col[crack > 0.6] = (16, 8, 8)
    rc = ring > 0.3
    col[rc] = np.where(links[rc, None] > 0.5, np.array(ROUILLE[4], np.float32), np.array(FER[3], np.float32))
    a = np.maximum(crack * 0.95, ring * 0.9)
    a = np.maximum(a, np.clip(1 - np.abs(r - 0.42) * 7, 0, 1) * 0.22)                     # poussiere de dalle
    a *= np.clip((0.98 - r) * 8, 0, 1)
    out[..., :3] = col
    out[..., 3] = np.clip(a, 0, 1) * 255
    save(out, 'sceau_penitence.png')


# ---------------------------------------------------------------------------------------------- Ossecolosse
OS = [(58, 50, 38), (90, 78, 58), (124, 110, 82), (160, 145, 110), (194, 180, 142), (221, 210, 176), (242, 236, 214)]


def _draw_hi(w, h, S=4):
    from PIL import ImageDraw
    img = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img), S


def _finish(img, w, h, seed):
    a = np.asarray(img.resize((w, h), Image.LANCZOS), np.float32)
    a[..., 3] = np.where(a[..., 3] > 100, 255, 0)
    dirt = (noise(w, h, 4, seed) > 0.6) & (a[..., 3] > 0)
    a[dirt, :3] *= 0.82
    return a


def os_volants():
    """Os qui volent (bande de 4 images, 256 x 64, translucide) : femur, cote courbe, vertebre, petit crane ; os clair,
    ombre en bas a droite, contour brun."""
    n = 64
    out = np.zeros((n, 4 * n, 4), np.float32)
    for f in range(4):
        img, d, S = _draw_hi(n, n)
        o, l, dk = OS[3] + (255,), OS[6] + (255,), OS[1] + (255,)
        if f == 0:                                                                                     # femur
            d.line([(14 * S, 50 * S), (50 * S, 14 * S)], fill=dk, width=10 * S)
            d.line([(14 * S, 50 * S), (50 * S, 14 * S)], fill=o, width=7 * S)
            for cx, cy in ((12, 52), (16, 47), (52, 12), (47, 16)):
                d.ellipse([(cx - 6) * S, (cy - 6) * S, (cx + 6) * S, (cy + 6) * S], fill=dk)
                d.ellipse([(cx - 4.5) * S, (cy - 4.5) * S, (cx + 4.5) * S, (cy + 4.5) * S], fill=o)
            d.line([(17 * S, 44 * S), (44 * S, 17 * S)], fill=l, width=2 * S)
        elif f == 1:                                                                                   # cote
            d.arc([8 * S, 8 * S, 60 * S, 70 * S], 190, 300, fill=dk, width=9 * S)
            d.arc([9 * S, 9 * S, 59 * S, 69 * S], 192, 298, fill=o, width=6 * S)
            d.arc([10 * S, 9 * S, 58 * S, 66 * S], 200, 290, fill=l, width=2 * S)
        elif f == 2:                                                                                   # vertebre
            d.ellipse([20 * S, 22 * S, 44 * S, 42 * S], fill=dk)
            d.ellipse([22 * S, 24 * S, 42 * S, 40 * S], fill=o)
            d.polygon([(30 * S, 24 * S), (34 * S, 24 * S), (36 * S, 6 * S), (28 * S, 6 * S)], fill=o, outline=dk)
            d.polygon([(22 * S, 30 * S), (8 * S, 26 * S), (8 * S, 34 * S), (22 * S, 36 * S)], fill=o, outline=dk)
            d.polygon([(42 * S, 30 * S), (56 * S, 26 * S), (56 * S, 34 * S), (42 * S, 36 * S)], fill=o, outline=dk)
            d.ellipse([28 * S, 29 * S, 36 * S, 35 * S], fill=OS[0] + (255,))
        else:                                                                                          # crane
            d.ellipse([12 * S, 8 * S, 52 * S, 46 * S], fill=dk)
            d.ellipse([14 * S, 10 * S, 50 * S, 44 * S], fill=o)
            d.rectangle([20 * S, 36 * S, 44 * S, 54 * S], fill=o, outline=dk, width=S)
            d.ellipse([18 * S, 22 * S, 30 * S, 34 * S], fill=OS[0] + (255,))
            d.ellipse([34 * S, 22 * S, 46 * S, 34 * S], fill=OS[0] + (255,))
            d.polygon([(32 * S, 34 * S), (29 * S, 40 * S), (35 * S, 40 * S)], fill=OS[0] + (255,))
            for k in range(5):
                d.rectangle([(22 + k * 4.5) * S, 46 * S, (24 + k * 4.5) * S, 52 * S], fill=dk)
            d.arc([16 * S, 11 * S, 44 * S, 36 * S], 200, 280, fill=l, width=3 * S)
        out[:, f * n:(f + 1) * n] = _finish(img, n, n, 50 + f)
    save(out, 'os_volants.png')


def cotes_sol():
    """Cote geante qui surgit du sol (bande de 2 images, 128 x 128, translucide, bas = sol) : longue cote courbe qui monte
    et s'incurve vers la droite (la cage se referme), pointe aigue ; image 2 plus fine, fendue. Terre et eclats a la base."""
    w, h = 64, 128
    out = np.zeros((h, 2 * w, 4), np.float32)
    for f in range(2):
        img, d, S = _draw_hi(w, h)
        o, l, dk = OS[5] + (255,), OS[6] + (255,), OS[2] + (255,)
        wd = 17 if f == 0 else 13
        pts = [(14 + 30 * (t / 10) ** 2.2, 124 - 112 * (t / 10)) for t in range(11)]
        for i in range(10):
            a, b = pts[i], pts[i + 1]
            ww = max(2, wd * (1 - i / 11))
            d.line([(a[0] * S, a[1] * S), (b[0] * S, b[1] * S)], fill=dk, width=int((ww + 3) * S))
        for i in range(10):
            a, b = pts[i], pts[i + 1]
            ww = max(1, wd * (1 - i / 11))
            d.line([(a[0] * S, a[1] * S), (b[0] * S, b[1] * S)], fill=o, width=int(ww * S))
            d.line([((a[0] - ww * 0.25) * S, a[1] * S), ((b[0] - ww * 0.25) * S, b[1] * S)], fill=l, width=max(S, int(ww * 0.3 * S)))
        if f == 1:
            d.line([(18 * S, 100 * S), (22 * S, 70 * S)], fill=dk, width=S)
        for k in range(5):                                                                              # gravats
            cx = 8 + k * 11 + (k % 2) * 3
            d.ellipse([(cx - 5) * S, 120 * S, (cx + 5) * S, 128 * S], fill=(112 - k * 6, 106 - k * 6, 100 - k * 6, 255))
        out[:, f * w:(f + 1) * w] = _finish(img, w, h, 60 + f)
    save(out, 'cotes_sol.png')


def cercle_os():
    """Cercle d'ossuaire (256 x 256, translucide, decal au sol) : couronne de petits cranes et d'os poses en rond, poussiere
    d'os a l'interieur, fissures fines, bord qui s'estompe."""
    n = 256
    r, th = polar(n)
    out = np.zeros((n, n, 4), np.float32)
    dust = noise(n, n, 10, 61)
    a = np.clip((0.86 - r) * 5, 0, 1) * (0.25 + 0.3 * dust)
    col = np.zeros((n, n, 3), np.float32)
    col[:] = OS[2]
    img = Image.fromarray(np.zeros((n, n, 4), np.uint8), 'RGBA')
    from PIL import ImageDraw
    d = ImageDraw.Draw(img)
    for k in range(18):
        ang = k / 18 * 2 * np.pi
        cx, cy = 128 + 98 * np.cos(ang), 128 + 98 * np.sin(ang)
        if k % 2 == 0:
            d.ellipse([cx - 9, cy - 8, cx + 9, cy + 9], fill=OS[5] + (255,), outline=OS[1] + (255,))
            d.ellipse([cx - 6, cy - 3, cx - 1, cy + 2], fill=OS[0] + (255,))
            d.ellipse([cx + 1, cy - 3, cx + 6, cy + 2], fill=OS[0] + (255,))
        else:
            dx, dy = -np.sin(ang) * 9, np.cos(ang) * 9
            d.line([cx - dx, cy - dy, cx + dx, cy + dy], fill=OS[1] + (255,), width=6)
            d.line([cx - dx, cy - dy, cx + dx, cy + dy], fill=OS[4] + (255,), width=4)
    ov = np.asarray(img, np.float32)
    m = ov[..., 3] > 0
    col[m] = ov[m, :3]
    a = np.where(m, 1.0, a)
    rnd = np.random.default_rng(62)
    for k in range(7):                                                                                  # fissures
        a0 = rnd.random() * 2 * np.pi
        dd = np.abs(np.angle(np.exp(1j * (th - a0 - 0.02 * np.sin(r * 12))))) * r * n / 2
        cr = (dd < 1.2) & (r > 0.2) & (r < 0.8)
        col[cr] = OS[0]
        a = np.where(cr, 0.9, a)
    out[..., :3] = col
    out[..., 3] = np.clip(a, 0, 1) * 255
    save(out, 'cercle_os.png')


# ---------------------------------------------------------------------------------------------- Encensier
def fumee():
    """Volutes d'encens (bande de 4 images, 256 x 64, translucide) : masse de lobes clairs gris-ivoire, bords fondus."""
    n = 64
    out = np.zeros((n, 4 * n, 4), np.float32)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    for f in range(4):
        rnd = np.random.default_rng(70 + f)
        a = np.zeros((n, n), np.float32)
        lit = np.zeros((n, n), np.float32)
        for _ in range(9):
            cx, cy, r = 32 + rnd.normal() * 9, 32 + rnd.normal() * 9, 8 + rnd.random() * 9
            d = np.hypot(xx - cx, yy - cy) / r
            a = np.maximum(a, np.clip(1.2 - d, 0, 1))
            lit = np.maximum(lit, np.clip(1 - np.hypot(xx - cx + 3, yy - cy + 3) / r, 0, 1))
        nz = noise(n, n, 6, 74 + f)
        a = np.clip(a * (0.55 + 0.9 * nz), 0, 1) * np.clip((30 - np.hypot(xx - 32, yy - 32)) / 6, 0, 1)
        col = np.array((132, 124, 120), np.float32) + lit[..., None] * np.array((110, 108, 96), np.float32)
        out[:, f * n:(f + 1) * n, :3] = col
        out[:, f * n:(f + 1) * n, 3] = np.round(a * 5) / 5 * 225
    save(out, 'fumee.png')


def benediction():
    """Sceau de benediction noire (256 x 256, additif) : deux anneaux d'or, croix pattee, douze flammeches."""
    n = 256
    r, th = polar(n)
    out = np.zeros((n, n, 4), np.float32)
    ring = np.clip(1 - np.abs(r - 0.9) * 36, 0, 1) + np.clip(1 - np.abs(r - 0.74) * 60, 0, 1) * 0.8
    arm = np.abs(np.angle(np.exp(4j * th))) / 4 * r
    cross = np.clip(1 - arm / (0.02 + 0.13 * np.clip(r, 0, 0.66) ** 2), 0, 1) * (r < 0.68) * (r > 0.1)
    teeth = np.clip(np.sin(th * 12), 0, 1) ** 4 * np.clip(1 - np.abs(r - 0.815) * 16, 0, 1)
    a = np.clip(ring + cross * 0.85 + teeth + np.clip(1 - np.abs(r - 0.82) * 5, 0, 1) * 0.2, 0, 1) * (r < 0.99)
    out[..., :3] = np.where((a > 0.7)[..., None], np.array((255, 232, 150), np.float32), np.array((220, 160, 50), np.float32))
    out[..., 3] = a * 255
    save_add(out, 'benediction.png')


def oeufs():
    marks = [(x, y, (221, 210, 176)) for x in range(6, 10) for y in range(3, 7)] + [(6, 5, (20, 18, 30)), (9, 5, (20, 18, 30))]
    marks += [(7, 5, (219, 232, 255)), (8, 7, (114, 144, 204))] + [(x, y, (235, 230, 210)) for x in range(5, 11) for y in range(8, 12)]
    marks += [(6, y, (120, 60, 154)) for y in range(8, 13)] + [(9, y, (120, 60, 154)) for y in range(8, 13)]
    marks += [(x, 2, (14, 12, 18)) for x in range(5, 11)] + [(4, 10, (124, 54, 36)), (3, 10, (124, 54, 36)), (3, 9, (218, 202, 162))]
    marks2 = [(x, y, (171, 167, 162)) for x in range(4, 12) for y in range(4, 11)] + [(5, 6, (162, 188, 232)), (10, 6, (162, 188, 232))]
    marks2 += [(x, 9, (40, 40, 44)) for x in range(5, 11)] + [(7, 10, (58, 122, 102)), (8, 10, (58, 122, 102))]
    marks2 += [(3, 2, (69, 68, 72)), (4, 3, (69, 68, 72)), (12, 2, (69, 68, 72)), (11, 3, (69, 68, 72))] + [(2, y, (92, 91, 94)) for y in range(6, 12)]
    marks2 += [(13, y, (92, 91, 94)) for y in range(6, 12)] + [(6, 5, (114, 130, 56)), (9, 8, (114, 130, 56))]
    oeuf('gargouillard', [(48, 47, 52), (69, 68, 72), (117, 115, 117), (143, 140, 139)], [(114, 130, 56), (58, 122, 102), (162, 188, 232)], marks2)
    marks3 = [(x, y, (104, 76, 50)) for x in range(5, 11) for y in range(2, 8)] + [(6, 5, (255, 122, 42)), (9, 5, (255, 122, 42))]
    marks3 += [(x, y, (138, 118, 108)) for x in range(5, 11) for y in range(8, 13)]
    marks3 += [(5 + k, 8 + k, (67, 70, 75)) for k in range(5)] + [(10 - k, 8 + k, (67, 70, 75)) for k in range(5)]
    marks3 += [(7, 11, (178, 34, 26)), (9, 10, (178, 34, 26)), (12, 12, (46, 48, 52)), (12, 13, (46, 48, 52)), (13, 13, (46, 48, 52))]
    marks4 = [(x, y, (221, 210, 176)) for x in range(5, 11) for y in range(3, 8)] + [(6, 5, (162, 188, 232)), (9, 5, (162, 188, 232))]
    marks4 += [(x, y, (194, 180, 142)) for x in range(4, 12) for y in range(9, 13) if (y % 2 == 0)] + [(7, 7, (58, 50, 38)), (8, 7, (58, 50, 38))]
    marks4 += [(7, 11, (162, 188, 232)), (8, 11, (162, 188, 232)), (3, 4, (242, 236, 214)), (12, 4, (242, 236, 214))]
    marks5 = [(x, y, (218, 178, 56)) for x in range(5, 11) for y in range(4, 10)] + [(6, 6, (20, 10, 4)), (9, 6, (20, 10, 4))]
    marks5 += [(x, y, (130, 32, 44)) for x in range(6, 10) for y in range(1, 4)] + [(x, y, (218, 178, 56)) for x in range(7, 9) for y in range(10, 14)]
    marks5 += [(12, y, (92, 96, 102)) for y in range(5, 10)] + [(x, y, (255, 122, 42)) for x in range(11, 14) for y in range(10, 12)]
    oeuf('encensier', [(48, 8, 16), (74, 14, 24), (102, 22, 32), (130, 32, 44)], [(218, 178, 56), (255, 122, 42), (34, 30, 40)], marks5)
    oeuf('ossecolosse', [(58, 50, 38), (90, 78, 58), (160, 145, 110), (194, 180, 142)], [(162, 188, 232), (242, 236, 214), (124, 110, 82)], marks4)
    oeuf('flagellant', [(26, 18, 12), (48, 34, 22), (94, 70, 46), (122, 92, 62)], [(178, 34, 26), (255, 122, 42), (92, 96, 102)], marks3)
    oeuf('chantre', [(14, 12, 18), (34, 30, 40), (62, 56, 72), (82, 74, 94)], [(114, 144, 204), (162, 188, 232), (120, 60, 154)], marks)


if __name__ == '__main__':
    os.makedirs(D, exist_ok=True)
    onde_voix()
    portee()
    neume()
    visage()
    cercle_requiem()
    jet_croupi()
    flaque_croupie()
    cratere()
    gravats()
    gouttes()
    maillons()
    grappin()
    sang()
    chaines_sol()
    sceau_penitence()
    os_volants()
    cotes_sol()
    cercle_os()
    fumee()
    benediction()
    oeufs()
    print('textures catacombes_vfx ecrites')
