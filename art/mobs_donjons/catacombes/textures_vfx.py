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
    oeufs()
    print('textures catacombes_vfx ecrites')
