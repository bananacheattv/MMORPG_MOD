#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets de la famille des gobelins (particules, projectiles, zones) et oeufs d'apparition.
Usage : python art/famille_gobelin/textures_gobelin.py [cle ...]      (sans argument : tout)"""
import math
import os
import random
import sys

from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(ICI, '..', '..', 'src', 'main', 'resources', 'assets', 'mmorpg')
PART = os.path.join(ASSETS, 'textures', 'particle', 'gobelin')
ITEM = os.path.join(ASSETS, 'textures', 'item')
PEAU = [(44, 61, 23), (58, 80, 32), (74, 100, 40), (91, 120, 49), (110, 140, 59), (134, 166, 74)]
CUIR = [(36, 22, 13), (51, 31, 18), (70, 44, 25), (90, 58, 34), (112, 73, 43)]
PIERRE = [(52, 46, 40), (74, 66, 56), (98, 88, 74), (124, 112, 94), (150, 138, 116)]
TERRE = [(60, 40, 24), (84, 58, 34), (108, 76, 46)]
BRAISE = [(90, 22, 6), (143, 42, 8), (201, 72, 14), (244, 122, 28), (255, 177, 74), (255, 224, 154)]


def img(w, h):
    return Image.new('RGBA', (w, h), (0, 0, 0, 0))


def save(im, *path):
    p = os.path.join(*path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    im.save(p)


def debris():
    """4 eclats 8 x 8 : cailloux anguleux et mottes de terre, face eclairee en haut a gauche."""
    rnd = random.Random(3)
    for k in range(4):
        im = img(8, 8)
        p = im.load()
        pal = PIERRE if k < 3 else TERRE + [TERRE[2]]
        n = rnd.randint(5, 7)
        pts = [(3.5 + math.cos(a) * rnd.uniform(2.0, 3.6), 3.5 + math.sin(a) * rnd.uniform(2.0, 3.6))
               for a in sorted(rnd.uniform(0, 2 * math.pi) for _ in range(n))]
        for y in range(8):
            for x in range(8):
                inside = True
                for i in range(n):
                    (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
                    if (x1 - x0) * (y + 0.5 - y0) - (y1 - y0) * (x + 0.5 - x0) < 0:
                        inside = False
                        break
                if inside:
                    light = (3.5 - x) + (3.5 - y)
                    idx = 2 + (1 if light > 1.5 else 0) - (1 if light < -1.5 else 0) + (1 if rnd.random() < 0.15 else 0)
                    p[x, y] = pal[max(0, min(len(pal) - 1, idx))] + (255,)
        # contour sombre
        q = im.copy().load()
        for y in range(8):
            for x in range(8):
                if q[x, y][3] and any(not (0 <= x + dx < 8 and 0 <= y + dy < 8) or not q[x + dx, y + dy][3] for dx, dy in ((1, 0), (0, 1))):
                    p[x, y] = pal[0] + (255,)
        save(im, PART, f'debris_{k}.png')


def braise():
    """3 braises 8 x 8 : coeur jaune pale, halo orange qui s'eteint."""
    for k, r0 in enumerate((2.2, 2.8, 3.4)):
        im = img(8, 8)
        p = im.load()
        for y in range(8):
            for x in range(8):
                d = math.hypot(x - 3.5, y - 3.5) / r0
                if d < 1.0:
                    c = BRAISE[5] if d < 0.3 else BRAISE[4] if d < 0.55 else BRAISE[3] if d < 0.8 else BRAISE[2]
                    p[x, y] = c + (int(255 * min(1.0, 1.25 - d * 0.6)),)
        save(im, PART, f'braise_{k}.png')


def oeuf(key, accent, motif):
    """Oeuf d'apparition 16 x 16 : coque vert gobelin tachetee, bande de cuir, motif de la couleur d'effet."""
    im = img(16, 16)
    p = im.load()
    rnd = random.Random(hash(key) & 0xffff)
    for y in range(16):
        for x in range(16):
            dx, dy = (x - 7.5) / 5.6, (y - 8.8) / (7.0 if y > 8 else 7.6)
            d = dx * dx + dy * dy
            if d <= 1.0:
                col = PEAU[1] if d > 0.75 else PEAU[3]
                if x < 6 and y < 8 and d < 0.7:
                    col = PEAU[5]
                if rnd.random() < 0.1:
                    col = PEAU[0]
                if 10 <= y <= 11:
                    col = CUIR[2] if y == 10 else CUIR[1]
                p[x, y] = col + (255,)
    for (x, y) in motif:
        p[x, y] = accent + (255,)
    save(im, ITEM, f'{key}_spawn_egg.png')


def gobelin_cogneur():
    debris()
    braise()
    oeuf('gobelin_cogneur', BRAISE[3], [(7, 4), (8, 4), (6, 5), (7, 5), (8, 5), (9, 5), (7, 6), (8, 6), (7, 7), (8, 7), (7, 8), (8, 8)])


POISON = [(42, 12, 74), (74, 26, 128), (114, 50, 194), (154, 92, 240), (198, 154, 255), (236, 220, 255)]
ACIER = [(60, 63, 70), (85, 89, 98), (112, 117, 127), (143, 148, 158), (178, 183, 192), (212, 216, 222)]
FUMEE = [(34, 30, 42), (48, 42, 60), (64, 56, 80), (82, 74, 100), (104, 96, 122)]


def dague_tir():
    """Dague 16 x 16 en diagonale : lame d'acier au fil violet, garde, manche de cuir."""
    im = img(16, 16)
    p = im.load()
    for k in range(14):
        x, y = 1 + k, 14 - k
        if k < 4:
            p[x, y] = CUIR[2 + (k % 2)] + (255,)
        elif k == 4:
            for d in (-2, -1, 0, 1, 2):
                if 0 <= x + d < 16 and 0 <= y + d < 16:
                    p[x + d, y + d] = (110, 112, 118, 255)
        else:
            p[x, y] = ACIER[4 if k < 12 else 5] + (255,)
            if y + 1 < 16:
                p[x, y + 1] = POISON[4 if k > 8 else 3] + (255,)
            if x - 1 >= 0 and k < 12:
                p[x - 1, y] = ACIER[2] + (255,)
    save(im, ASSETS, 'textures', 'entity', 'gobelin_surineur', 'dague_tir.png')


def ombre():
    """3 volutes d'ombre 8 x 8 : flamme violette lumineuse."""
    for k, h in enumerate((5, 6, 7)):
        im = img(8, 8)
        p = im.load()
        for y in range(8):
            for x in range(8):
                fy = (7 - y) / h
                w = 2.8 * (1 - fy) ** 0.7 if fy <= 1 else 0
                dx = abs(x - 3.5 - 0.6 * math.sin(fy * 3 + k))
                if dx < w:
                    c = POISON[5] if dx < w * 0.3 and fy < 0.5 else POISON[4] if dx < w * 0.6 else POISON[3]
                    p[x, y] = c + (int(255 * (1 - fy * 0.5)),)
        save(im, PART, f'ombre_{k}.png')


def fumee():
    """4 volutes de fumee 16 x 16 : boules sombres violacees, bord doux."""
    rnd = random.Random(9)
    for k in range(4):
        im = img(16, 16)
        p = im.load()
        blobs = [(rnd.uniform(5, 11), rnd.uniform(5, 11), rnd.uniform(3, 5.5)) for _ in range(4)]
        for y in range(16):
            for x in range(16):
                v = max(1 - math.hypot(x - bx, y - by) / br for bx, by, br in blobs)
                if v > 0:
                    light = 0.5 + 0.5 * ((8 - x) + (8 - y)) / 16
                    idx = int(min(4, max(0, v * 3 + light * 1.5 + rnd.uniform(-0.3, 0.3))))
                    p[x, y] = FUMEE[idx] + (int(255 * min(1.0, v * 2.2)),)
        save(im, PART, f'fumee_{k}.png')


def gobelin_surineur():
    dague_tir()
    ombre()
    fumee()
    oeuf('gobelin_surineur', POISON[3], [(5, 4), (6, 5), (7, 6), (8, 7), (9, 8), (10, 4), (9, 5), (6, 7), (5, 8)])


CRISTAL = [(10, 58, 60), (17, 98, 94), (28, 143, 134), (53, 196, 180), (122, 232, 220), (208, 255, 248)]
BOIS_F = [(42, 26, 14), (60, 38, 20), (81, 52, 28), (103, 68, 38)]
PLUME_F = [(74, 82, 96), (106, 118, 134), (142, 156, 174), (184, 196, 212)]
ENTITE = os.path.join(ASSETS, 'textures', 'entity')


def fleche_tir():
    """Fleche 32 x 8 horizontale (u = 0 empennage, u = 1 pointe) : plumes claires, hampe de bois, pointe de cristal."""
    im = img(32, 8)
    p = im.load()
    for x in range(4, 26):                       # hampe
        p[x, 3] = BOIS_F[2 + (x % 2)] + (255,)
        p[x, 4] = BOIS_F[1] + (255,)
    for x in range(0, 8):                        # empennage en chevrons
        h = 1 + (x // 3)
        for d in range(1, h + 1):
            c = PLUME_F[3 if (x + d) % 2 else 2]
            if 3 - d >= 0:
                p[x, 3 - d] = c + (255,)
            if 4 + d < 8:
                p[x, 4 + d] = PLUME_F[1] + (255,)
    for x in range(24, 27):                      # ligature
        p[x, 3] = (40, 28, 20, 255)
        p[x, 4] = (40, 28, 20, 255)
    for x in range(26, 32):                      # pointe de cristal (losange)
        w = int(3 * (1 - abs(x - 28.5) / 3.5)) if x <= 28 else int(3 * (31 - x) / 3)
        for y in range(4 - w - 1, 4 + w + 1):
            if 0 <= y < 8:
                k = 5 if y == 3 and x < 30 else 4 if abs(y - 3.5) < w * 0.6 else 3
                p[x, y] = CRISTAL[k] + (255,)
    save(im, ENTITE, 'gobelin_archer', 'fleche_tir.png')


def eclat():
    """3 eclats de cristal 8 x 8 : etoile a 4 branches turquoise, coeur blanc."""
    for k, r in enumerate((2, 3, 3)):
        im = img(8, 8)
        p = im.load()
        for y in range(8):
            for x in range(8):
                dx, dy = abs(x - 3.5), abs(y - 3.5)
                if (dx < 0.6 + (k == 2) * 0.4 and dy <= r + 0.5) or (dy < 0.6 + (k == 2) * 0.4 and dx <= r + 0.5) or (dx + dy < 1.6):
                    c = CRISTAL[5] if dx + dy < 1.2 else CRISTAL[4] if dx + dy < 2.4 else CRISTAL[3]
                    p[x, y] = c + (255 if dx + dy < 2.4 else 190,)
        save(im, PART, f'eclat_{k}.png')


def gobelin_archer():
    fleche_tir()
    eclat()
    oeuf('gobelin_archer', CRISTAL[3], [(4, 12), (5, 11), (6, 10), (7, 9), (8, 8), (9, 7), (10, 6), (11, 5), (10, 5), (11, 6), (4, 11), (5, 12)])


FOUDRE = [(90, 58, 6), (154, 106, 12), (216, 160, 26), (255, 216, 74), (255, 240, 138), (255, 251, 224)]


def orbe_tir():
    """Orbe electrique 16 x 16 : boule jaune au coeur blanc, arcs qui la ceinturent."""
    im = img(16, 16)
    p = im.load()
    rnd = random.Random(7)
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - 7.5, y - 7.5)
            if d < 5.2:
                k = 5 if d < 2 else 4 if d < 3.4 else 3
                p[x, y] = FOUDRE[k] + (255,)
            elif d < 6.4:
                p[x, y] = FOUDRE[2] + (150,)
    for _ in range(5):                                   # petits arcs
        a = rnd.random() * math.tau
        for k in range(4):
            r = 5.5 + k * 0.5
            x, y = int(7.5 + math.cos(a + k * 0.25) * r), int(7.5 + math.sin(a + k * 0.25) * r)
            if 0 <= x < 16 and 0 <= y < 16:
                p[x, y] = FOUDRE[4] + (230,)
    save(im, ENTITE, 'gobelin_chaman', 'orbe_tir.png')


def totem():
    """Totem 16 x 40 : poteau de bois sculpte de trois visages, yeux et bouches electriques, ailes d'os en haut."""
    im = img(16, 40)
    p = im.load()
    rnd = random.Random(11)
    for y in range(4, 40):                                # poteau
        for x in range(4, 12):
            c = BOIS_F[1 + ((x + y // 3) % 3)]
            if rnd.random() < 0.12:
                c = BOIS_F[0]
            p[x, y] = c + (255,)
    for i, y0 in enumerate((6, 17, 28)):                  # trois visages
        for x in range(4, 12):
            p[x, y0 - 1] = BOIS_F[0] + (255,)
        for x in (5, 6, 9, 10):
            p[x, y0 + 2] = FOUDRE[4] + (255,)
        p[6, y0 + 3] = FOUDRE[3] + (255,)
        p[9, y0 + 3] = FOUDRE[3] + (255,)
        for x in range(6, 10):
            p[x, y0 + 6] = (FOUDRE[3] if i == 0 else (30, 20, 12)) + (255,)
        p[7, y0 + 4] = BOIS_F[3] + (255,)
        p[8, y0 + 4] = BOIS_F[3] + (255,)
    for y in range(4, 9):                                 # ailes d'os
        w = 4 - (y - 4) // 2
        for x in range(0, w):
            p[x, y] = (210, 200, 170, 255)
            p[15 - x, y] = (210, 200, 170, 255)
    for x in range(5, 11):                                # sommet : coeur de foudre
        for y in range(0, 4):
            if math.hypot(x - 7.5, y - 2) < 2.6:
                p[x, y] = FOUDRE[5 if math.hypot(x - 7.5, y - 2) < 1.2 else 3] + (255,)
    save(im, ENTITE, 'gobelin_chaman', 'totem.png')


def foudre():
    """3 etincelles electriques 8 x 8 : zigzags jaunes au coeur blanc."""
    shapes = [[(1, 1), (2, 2), (3, 3), (3, 4), (4, 5), (5, 5), (6, 6)], [(6, 1), (5, 2), (4, 2), (3, 3), (3, 4), (2, 5), (1, 6)],
              [(3, 0), (4, 1), (3, 2), (4, 3), (3, 4), (4, 5), (3, 6), (4, 7)]]
    for k, pts in enumerate(shapes):
        im = img(8, 8)
        p = im.load()
        for (x, y) in pts:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if 0 <= x + dx < 8 and 0 <= y + dy < 8 and p[x + dx, y + dy][3] == 0:
                    p[x + dx, y + dy] = FOUDRE[2] + (170,)
        for (x, y) in pts:
            p[x, y] = FOUDRE[5] + (255,)
        save(im, PART, f'foudre_{k}.png')


def gobelin_chaman():
    orbe_tir()
    totem()
    foudre()
    oeuf('gobelin_chaman', FOUDRE[3], [(9, 3), (8, 4), (7, 5), (8, 5), (9, 5), (8, 6), (7, 7), (6, 8), (7, 8), (5, 9)])


ALCHI = [(30, 74, 8), (46, 116, 16), (74, 168, 28), (126, 224, 58), (184, 255, 122), (234, 255, 208)]
GAZ = [(28, 52, 12), (40, 74, 18), (56, 100, 26), (78, 130, 36), (104, 160, 50)]


def bombe_tir():
    """Bombe 16 x 16 : boule de fonte noire avec reflet, anneau de fer et meche allumee."""
    im = img(16, 16)
    p = im.load()
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - 7.5, y - 9.0)
            if d < 5.6:
                hl = math.hypot(x - 5.5, y - 7.0)
                c = (70, 70, 80) if hl < 1.3 else (44, 44, 52) if hl < 2.8 else (24, 24, 30) if d < 4.6 else (14, 14, 18)
                p[x, y] = c + (255,)
    for x in range(6, 10):
        p[x, 3] = (110, 112, 120, 255)
        p[x, 4] = (80, 82, 90, 255)
    for (x, y, c) in ((8, 2, (200, 160, 110)), (9, 1, (255, 192, 74)), (10, 0, (255, 240, 176)), (9, 0, (255, 138, 26))):
        p[x, y] = c + (255,)
    save(im, ENTITE, 'gobelin_artificier', 'bombe_tir.png')


def fiole_tir():
    """Fiole 16 x 16 : verre bombe rempli de liquide vert lumineux, col et bouchon de liege."""
    im = img(16, 16)
    p = im.load()
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - 7.5, y - 10.0)
            if d < 4.6:
                c = ALCHI[5] if math.hypot(x - 6, y - 8.5) < 1.2 else ALCHI[3] if y > 8 else (170, 220, 200)
                p[x, y] = c + (255 if y > 8 else 150,)
    for y in range(3, 6):
        for x in range(6, 10):
            p[x, y] = (190, 230, 210, 170)
    for x in range(6, 10):
        p[x, 2] = (120, 80, 46, 255)
        p[x, 1] = (150, 104, 60, 255)
    save(im, ENTITE, 'gobelin_artificier', 'fiole_tir.png')


def gaz():
    """4 volutes de gaz 16 x 16 : boules vert alchimique, bord doux."""
    rnd = random.Random(19)
    for k in range(4):
        im = img(16, 16)
        p = im.load()
        blobs = [(rnd.uniform(5, 11), rnd.uniform(5, 11), rnd.uniform(3, 5.5)) for _ in range(4)]
        for y in range(16):
            for x in range(16):
                v = max(1 - math.hypot(x - bx, y - by) / br for bx, by, br in blobs)
                if v > 0:
                    light = 0.5 + 0.5 * ((8 - x) + (8 - y)) / 16
                    idx = int(min(4, max(0, v * 3 + light * 1.5 + rnd.uniform(-0.3, 0.3))))
                    p[x, y] = GAZ[idx] + (int(230 * min(1.0, v * 2.2)),)
        save(im, PART, f'gaz_{k}.png')


def gobelin_artificier():
    bombe_tir()
    fiole_tir()
    gaz()
    oeuf('gobelin_artificier', ALCHI[3], [(7, 4), (8, 5), (9, 4), (6, 6), (7, 7), (8, 7), (9, 7), (10, 6), (8, 8)])


def gobelin_chef_de_guerre():
    """Oeuf du chef de guerre : couronne rouge furie."""
    oeuf('gobelin_chef_de_guerre', (238, 58, 26), [(5, 5), (7, 4), (9, 4), (11, 5), (5, 6), (6, 6), (7, 6), (8, 6), (9, 6), (10, 6), (11, 6),
                                                    (6, 7), (7, 7), (8, 7), (9, 7), (10, 7)])


TOUT = {'gobelin_cogneur': gobelin_cogneur, 'gobelin_surineur': gobelin_surineur, 'gobelin_archer': gobelin_archer, 'gobelin_chaman': gobelin_chaman, 'gobelin_artificier': gobelin_artificier,
        'gobelin_chef_de_guerre': gobelin_chef_de_guerre}

if __name__ == '__main__':
    for k in (sys.argv[1:] or TOUT):
        TOUT[k]()
        print('textures', k)
