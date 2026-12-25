#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures pixel art des effets du Pallastre (particules, boule d'acide, flaque en flipbook 4x4, oeuf).

usage : python art/pallastre/textures_vfx.py      (Pillow + numpy)
Sorties dans src/main/resources/assets/mmorpg/textures/ (particle/acide/, entity/pallastre/, item/) et un apercu
art/pallastre/apercu/vfx_planche.png."""
import math
import os

import numpy as np
from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(ICI, '..', '..', 'src', 'main', 'resources', 'assets', 'mmorpg', 'textures')
ACIDE = [(38, 70, 10), (61, 100, 16), (92, 143, 23), (134, 189, 34), (176, 224, 58), (214, 248, 106), (242, 255, 176)]
RNG = np.random.default_rng(7)


def c(i, a=255):
    return ACIDE[max(0, min(len(ACIDE) - 1, i))] + (a,)


def save(img, *rel):
    p = os.path.join(TEX, *rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    img.save(p)
    return img


def periodic_noise(w, h, t, scale=6.0, octaves=3, seed=0):
    """Bruit lisse qui boucle dans le temps (t dans [0, 1)) : on se deplace sur un cercle dans une 4e dimension."""
    rs = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w] / np.array([h, w])[:, None, None]
    out = np.zeros((h, w))
    amp = 1.0
    for o in range(octaves):
        f = scale * (2 ** o)
        for _ in range(4):
            kx, ky = rs.normal(size=2) * f
            ph = rs.uniform(0, 2 * np.pi)
            tw = rs.uniform(0.6, 1.4) * 2 * np.pi
            out += amp * np.sin(kx * xx + ky * yy + ph + np.sin(2 * np.pi * t) * tw * 0.35 + np.cos(2 * np.pi * t) * tw * 0.35)
        amp *= 0.5
    return out / np.abs(out).max()


def drops():
    shapes = [
        ['..X..', '.XXX.', 'XXHXX', 'XXXXX', '.XXX.'],
        ['.X.', 'XHX', 'XXX', '.X.'],
        ['..X...', '.XXX..', 'XXHXX.', 'XXXXXX', '.XXXX.', '..XX..'],
        ['XX', 'HX'],
    ]
    for i, sh in enumerate(shapes):
        img = Image.new('RGBA', (8, 8), (0, 0, 0, 0))
        oy, ox = (8 - len(sh)) // 2, (8 - len(sh[0])) // 2
        for y, row in enumerate(sh):
            for x, ch in enumerate(row):
                if ch == 'X':
                    img.putpixel((ox + x, oy + y), c(4 if y < len(sh) / 2 else 3))
                elif ch == 'H':
                    img.putpixel((ox + x, oy + y), c(6))
        save(img, 'particle', 'acide', f'goutte_{i}.png')


def ring(img, cx, cy, r, col, width=1.0, gaps=0.0, seed=0):
    rs = np.random.default_rng(seed)
    w, h = img.size
    for y in range(h):
        for x in range(w):
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
            if abs(d - r) <= width * 0.5 + 0.25:
                ang = math.atan2(y - cy, x - cx)
                if gaps and (math.sin(ang * 5 + seed) > 1 - gaps * 2):
                    continue
                img.putpixel((x, y), col)


def bubbles():
    for i in range(6):
        img = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
        if i < 4:                                    # bulle qui grossit
            r = 2.0 + i * 1.5
            ring(img, 8, 8, r, c(5), 1.0)
            for y in range(16):
                for x in range(16):
                    if math.hypot(x + 0.5 - 8, y + 0.5 - 8) < r - 0.6:
                        img.putpixel((x, y), c(3, 110))
            hx, hy = int(8 - r * 0.5), int(8 - r * 0.5)
            img.putpixel((hx, hy), c(6))
            if r > 3:
                img.putpixel((hx + 1, hy), c(6))
        elif i == 4:                                 # eclatement : anneau brise
            ring(img, 8, 8, 6.5, c(5), 1.0, gaps=0.35, seed=3)
        else:                                        # gouttelettes qui s'ecartent
            for a in range(8):
                ang = a * math.pi / 4 + 0.3
                img.putpixel((int(8 + math.cos(ang) * 7) % 16, int(8 + math.sin(ang) * 7) % 16), c(4))
        save(img, 'particle', 'acide', f'bulle_{i}.png')


def glows():
    for i in range(3):
        img = Image.new('RGBA', (8, 8), (0, 0, 0, 0))
        for y in range(8):
            for x in range(8):
                d = math.hypot(x + 0.5 - 4, y + 0.5 - 4)
                if i == 2:                           # petite etoile
                    if (x in (3, 4) and 1 <= y <= 6) or (y in (3, 4) and 1 <= x <= 6):
                        img.putpixel((x, y), c(6 if d < 1.5 else 4))
                elif d < 3.6 - i:
                    img.putpixel((x, y), c(6 if d < 1.2 else 5 if d < 2.3 else 3, 255 if d < 2.3 else 170))
        save(img, 'particle', 'acide', f'lueur_{i}.png')


def splashes():
    """Couronne d'eclaboussure en 8 images (32x32) : jaillissement, couronne, retombee."""
    for i in range(8):
        img = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
        t = i / 7
        base_y = 26
        # flaque d'appui qui s'etale
        rx, ry = 5 + 9 * t, 2 + 2 * t
        for y in range(32):
            for x in range(32):
                if ((x + 0.5 - 16) / rx) ** 2 + ((y + 0.5 - base_y) / ry) ** 2 <= 1:
                    edge = ((x + 0.5 - 16) / rx) ** 2 + ((y + 0.5 - base_y) / ry) ** 2 > 0.6
                    img.putpixel((x, y), c(5 if edge else 3, 255 if t < 0.8 else int(255 * (1 - t) * 4)))
        # pointes de la couronne
        h = (math.sin(min(1, t * 1.6) * math.pi)) * 14
        for k in range(7):
            x = int(16 + (k - 3) * (2 + 2.5 * t))
            hk = h * (1 - abs(k - 3) / 4.5)
            for y in range(int(base_y - hk), base_y):
                if 0 <= x < 32 and 0 <= y < 32:
                    img.putpixel((x, y), c(4 if y > base_y - hk + 2 else 6))
            # goutte detachee au sommet
            ty = int(base_y - hk - 3 - 6 * t)
            if 0 <= ty < 32 and t > 0.25 and k % 2 == 0:
                img.putpixel((x, ty), c(6))
                if ty + 1 < 32:
                    img.putpixel((x, ty + 1), c(4))
        save(img, 'particle', 'acide', f'eclaboussure_{i}.png')


def ball():
    img = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    n = periodic_noise(16, 16, 0.0, 3, 2, seed=4)
    for y in range(16):
        for x in range(16):
            ang = math.atan2(y - 7.5, x - 7.5)
            r = 6.2 + 0.9 * math.sin(ang * 3) + 0.5 * math.sin(ang * 5 + 1)
            d = math.hypot(x + 0.5 - 8, y + 0.5 - 8)
            if d < r:
                k = 2 + int((1 - d / r) * 3 + n[y, x] * 1.2)
                if d > r - 1.1:
                    k = 5
                img.putpixel((x, y), c(k))
    for x, y in ((5, 4), (6, 4), (5, 5), (10, 9)):
        img.putpixel((x, y), c(6))
    save(img, 'entity', 'pallastre', 'boule_acide.png')


def pool():
    """Flaque : contour irregulier fixe qui ondule un peu, interieur en remous (bruit periodique), lisere clair,
    reflets et bulles peints ; 16 images de 64x64 rangees en 4 x 4 (lecture gauche -> droite, haut -> bas)."""
    S, N = 64, 16
    sheet = Image.new('RGBA', (S * 4, S * 4), (0, 0, 0, 0))
    yy, xx = np.mgrid[0:S, 0:S] + 0.5
    ang = np.arctan2(yy - S / 2, xx - S / 2)
    dist = np.hypot(xx - S / 2, yy - S / 2) / (S / 2)
    lobes = 0.80 + 0.07 * np.sin(ang * 3 + 0.4) + 0.05 * np.sin(ang * 5 + 1.7) + 0.03 * np.sin(ang * 9 + 0.2)
    bayer = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0
    for f in range(N):
        t = f / N
        wob = 0.015 * np.sin(ang * 4 + 2 * np.pi * t) + 0.01 * np.sin(ang * 7 - 4 * np.pi * t)
        edge = lobes + wob
        inside = dist < edge
        rim = inside & (dist > edge - 0.07)
        swirl = periodic_noise(S, S, t, 3.0, 3, seed=11)
        lv = 0.62 + 0.3 * swirl - 0.22 * (dist / edge) ** 2
        th = bayer[(np.arange(S)[:, None] % 4), (np.arange(S)[None, :] % 4)]
        idx = np.clip(np.floor(lv * 5 + th), 0, 5).astype(int)
        img = np.zeros((S, S, 4), dtype=np.uint8)
        for y in range(S):
            for x in range(S):
                if not inside[y, x]:
                    continue
                k = 6 if rim[y, x] else idx[y, x]
                a = 255 if rim[y, x] else 225
                img[y, x] = ACIDE[k] + (a,)
        # traits clairs des remous (crete du bruit)
        crest = inside & ~rim & (np.abs(swirl - 0.55) < 0.035)
        img[crest] = ACIDE[5] + (240,)
        # gouttelettes autour de la flaque
        for k in range(10):
            a = k * 2 * np.pi / 10 + 0.37
            rr = (lobes[int(S / 2 + np.sin(a) * 20), int(S / 2 + np.cos(a) * 20)] + 0.09 + 0.03 * ((k * 7) % 3))
            x = int(S / 2 + np.cos(a) * rr * S / 2)
            y = int(S / 2 + np.sin(a) * rr * S / 2)
            if 0 <= x < S - 1 and 0 <= y < S - 1:
                img[y, x] = ACIDE[5] + (255,)
                if k % 3 == 0:
                    img[y, x + 1] = ACIDE[4] + (255,)
        # bulles qui naissent et eclatent a des endroits fixes (decalees dans le temps)
        for k, (bx, by) in enumerate(((22, 26), (40, 22), (30, 40), (44, 38), (18, 38), (34, 16))):
            ph = (t * 2 + k / 6) % 1.0
            r = 1 + ph * 3.2
            for y in range(int(by - r - 1), int(by + r + 2)):
                for x in range(int(bx - r - 1), int(bx + r + 2)):
                    if 0 <= x < S and 0 <= y < S and inside[y, x]:
                        d = math.hypot(x + 0.5 - bx, y + 0.5 - by)
                        if abs(d - r) < 0.55 and (ph < 0.85 or (x + y) % 2):
                            img[y, x] = ACIDE[6] + (255,)
            if ph < 0.85:
                hx, hy = int(bx - r * 0.5), int(by - r * 0.5)
                if inside[hy, hx]:
                    img[hy, hx] = (255, 255, 230, 255)
        sheet.paste(Image.fromarray(img, 'RGBA'), ((f % 4) * S, (f // 4) * S))
    save(sheet, 'entity', 'pallastre', 'flaque_acide.png')
    return sheet


def egg():
    img = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    dark = [(28, 24, 32), (42, 36, 48), (58, 50, 64), (75, 66, 80)]
    for y in range(16):
        for x in range(16):
            cx, cy = 7.5, 8.6
            if ((x - cx) / 5.6) ** 2 + ((y - cy) / (7.0 if y < cy else 6.0)) ** 2 <= 1:
                k = 2 if x < 7 else 1
                if y < 5:
                    k = 3
                img.putpixel((x, y), dark[k] + (255,))
    for x, y in ((6, 4), (9, 6), (5, 9), (10, 11), (7, 13), (8, 8)):
        img.putpixel((x, y), c(5))
    for x, y in ((7, 2), (8, 2), (7, 3)):
        img.putpixel((x, y), c(4))
    save(img, 'item', 'pallastre_spawn_egg.png')


def planche(sheet):
    files = [os.path.join(TEX, 'particle', 'acide', f) for f in sorted(os.listdir(os.path.join(TEX, 'particle', 'acide')))]
    W = 40 + len(files) * 70
    out = Image.new('RGBA', (max(W, 560), 640), (26, 26, 34, 255))
    for i, f in enumerate(files):
        im = Image.open(f)
        im = im.resize((64, 64 * im.height // im.width), Image.NEAREST)
        out.alpha_composite(im, (20 + i * 70, 20))
    out.alpha_composite(sheet.resize((512, 512), Image.NEAREST), (20, 110))
    os.makedirs(os.path.join(ICI, 'apercu'), exist_ok=True)
    out.convert('RGB').save(os.path.join(ICI, 'apercu', 'vfx_planche.png'))


if __name__ == '__main__':
    drops()
    bubbles()
    glows()
    splashes()
    ball()
    egg()
    planche(pool())
    print('textures VFX du Pallastre ecrites')
