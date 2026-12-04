"""Coffres des caisses a cle (un modele original par rarete), au format Blockbench.

Ecrit art/imported_models/chests/aeloria/coffre_<tier>.bbmodel (Blockbench 5, format generique, texture peinte integree,
memes os et animations que wooden-chest.bbmodel : 'shine' / 'backshine' pour l'etoile, 'woodchest' pour le corps,
'top5' pour le couvercle) puis les importe dans le mod via tools/import_chests.py.
Les fichiers .bbmodel s'ouvrent et se retouchent dans Blockbench ; relancer ensuite `python3 tools/import_chests.py`.

Texture : espace UV 128x128 (1 unite UV = 1 unite de modele), image 256x256 (2 pixels par unite).
Usage : python3 tools/gen_crate_models.py [--preview chemin.png]
"""
import base64
import colorsys
import copy
import io
import json
import math
import random
import sys
import uuid
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / 'art/imported_models/chests'
OUT = ART / 'aeloria'
PX = 2            # pixels par unite UV
UVS = 128         # taille de l'espace UV
TIERS = ['vote', 'quete', 'commune', 'rare', 'epique', 'legendaire', 'mythique']
NS = uuid.UUID('6f1f6c1e-1d2a-4b8e-9c55-aa0e10c0ffee')
BODY_UUID, LID_UUID = 'c3104a35-75d7-cf19-18e8-38b56fcc2e85', 'de91bd30-d102-491e-cad7-2d4cf58c9285'

# ---------------------------------------------------------------- palettes (couleur de base par role)
PAL = {
    'commune':    dict(wood='#8a5a34', dwood='#5a3a22', metal='#8c939e', gold='#c9a24a', gem='#e8e8f0', inner='#4a3020', leather='#6a4426', bone='#e2d8c4'),
    'vote':       dict(wood='#7a6038', dwood='#4e3a22', metal='#7d8c72', gold='#b7c25a', gem='#4cff86', inner='#3e3a22', leaf='#3f8c34', moss='#5aa43c',
                       flower='#ff7ab8', flower2='#ffe25a', bone='#e8dcc0', leather='#5e4a2a', mush='#d8423a'),
    'quete':      dict(wood='#94602e', dwood='#5e3a1a', metal='#8f7f62', gold='#e2b443', gem='#ffd24a', inner='#7a2a22', leather='#6a3c1c', paper='#e9d9ac',
                       cloth='#9a2c24', bone='#ead9a8'),
    'rare':       dict(wood='#4d6a8a', dwood='#2f4560', metal='#c6d4e4', gold='#9cc4f0', gem='#58b4ff', inner='#2c4258', ice='#9fdcff', snow='#eef6ff', bone='#e8f4ff', leather='#34485e'),
    'epique':     dict(wood='#4c2c70', dwood='#2c1848', metal='#9a86b8', gold='#e0b84a', gem='#c46cff', inner='#3a1e52', rune='#e4a0ff', stone='#3a2a52', bone='#efe0ff', leather='#3e2458'),
    'legendaire': dict(wood='#7e3c1c', dwood='#4a2010', metal='#a88a5a', gold='#f2c23c', gem='#ff9a22', inner='#5a2a12', scale='#c4441c', bone='#f2e2bc',
                       leather='#8a2a18', coin='#f6cc3a'),
    'mythique':   dict(wood='#2c1c2a', dwood='#170d16', metal='#4e4652', gold='#a8323e', gem='#ff2a48', inner='#3a141c', stone='#231820', accent='#ff3b30',
                       bone='#d6c8b6', leather='#3a1a22', glow='#ff6a3a'),
}

# materiau -> (peintre, role de palette)
MATS = {
    'wood': ('wood', 'wood'), 'dwood': ('wood', 'dwood'), 'bark': ('bark', 'dwood'), 'inner': ('inner', 'inner'),
    'metal': ('metal', 'metal'), 'gold': ('gold', 'gold'), 'gem': ('gem', 'gem'), 'bone': ('bone', 'bone'),
    'leaf': ('leaf', 'leaf'), 'moss': ('moss', 'moss'), 'flower': ('gem', 'flower'), 'flower2': ('gem', 'flower2'), 'mush': ('spots', 'mush'),
    'leather': ('leather', 'leather'), 'paper': ('paper', 'paper'), 'cloth': ('leather', 'cloth'),
    'ice': ('ice', 'ice'), 'snow': ('snow', 'snow'), 'rune': ('runes', 'stone'), 'stone': ('stone', 'stone'),
    'scale': ('scale', 'scale'), 'coin': ('gold', 'coin'), 'glow': ('glow', 'glow'), 'obsid': ('obsidian', 'stone'),
    'membrane': ('membrane', 'leather'),
}


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))


def ramp(h):
    """5 tons (plus sombre -> reflet) avec decalage de teinte : ombres vers le bleu, reflets vers le jaune."""
    r, g, b = hexrgb(h)
    hh, s, v = colorsys.rgb_to_hsv(r, g, b)
    out = []
    for dv, ds, dh in ((.42, 1.15, -.035), (.68, 1.08, -.018), (1, 1, 0), (1.25, .9, .014), (1.55, .7, .03)):
        h2 = hh + dh if s > .12 else hh
        rr, gg, bb = colorsys.hsv_to_rgb(h2 % 1, min(1, s * ds), min(1, v * dv + (.06 if dv > 1.4 else 0)))
        out.append((int(rr * 255), int(gg * 255), int(bb * 255), 255))
    return out


# ---------------------------------------------------------------- peintres (dessinent un rectangle de pixels)
class Canvas:
    def __init__(self, img, x, y, w, h):
        self.img, self.x, self.y, self.w, self.h = img, x, y, w, h
        self.px = img.load()

    def set(self, i, j, c):
        if 0 <= i < self.w and 0 <= j < self.h:
            self.px[self.x + i, self.y + j] = c

    def get(self, i, j):
        return self.px[self.x + i, self.y + j]

    def fill(self, c, i0=0, j0=0, i1=None, j1=None):
        for j in range(j0, self.h if j1 is None else j1):
            for i in range(i0, self.w if i1 is None else i1):
                self.set(i, j, c)


def bevel(cv, P, top=3, left=None, bottom=0, right=None):
    for i in range(cv.w):
        cv.set(i, 0, P[top]); cv.set(i, cv.h - 1, P[bottom])
    for j in range(1, cv.h - 1):
        cv.set(0, j, P[top if left is None else left]); cv.set(cv.w - 1, j, P[1 if right is None else right])


def p_wood(cv, P, r, face, horizontal=True):
    w, h = (cv.w, cv.h) if horizontal else (cv.h, cv.w)
    put = (lambda i, j, c: cv.set(i, j, c)) if horizontal else (lambda i, j, c: cv.set(j, i, c))
    ph = 5 if h >= 10 else max(3, h)
    j = 0
    while j < h:
        tone = r.choice((2, 2, 2, 3)) if r.random() < .8 else 1
        seams = [] if w < 26 else sorted(r.sample(range(6, w - 6), max(1, w // 26)))
        for jj in range(j, min(h, j + ph)):
            for i in range(w):
                put(i, jj, P[tone])
        for i in range(w):
            put(i, j, P[min(4, tone + 1)])
            if j + ph - 1 < h:
                put(i, j + ph - 1, P[0])
        for _ in range(max(1, w // 6)):                     # fibres
            gy = j + r.randint(1, max(1, ph - 2))
            gx = r.randint(0, max(0, w - 4))
            for k in range(r.randint(3, 9)):
                if gx + k < w and gy < h:
                    put(gx + k, gy, P[max(0, tone - 1)])
        if r.random() < .25 and w > 8 and ph >= 4:          # noeud
            kx, ky = r.randint(2, w - 4), j + 1 + r.randint(0, ph - 4)
            put(kx, ky, P[1]); put(kx + 1, ky, P[0]); put(kx, ky + 1, P[0]); put(kx + 1, ky + 1, P[1])
        for s in seams:                                      # joints + clous
            for jj in range(j, min(h, j + ph)):
                put(s, jj, P[0])
            if ph >= 4:
                put(s - 2, j + 1, P[4]); put(s + 2, j + 1, P[4]); put(s - 2, j + 2, P[0]); put(s + 2, j + 2, P[0])
        j += ph
    for jj in range(h):                                      # aretes sombres
        put(0, jj, P[1]); put(w - 1, jj, P[0])


def p_bark(cv, P, r, face):
    cv.fill(P[1])
    for i in range(cv.w):
        if r.random() < .45:
            for j in range(cv.h):
                if r.random() < .8:
                    cv.set(i, j, P[r.choice((0, 1, 2))])
    for _ in range(cv.w * cv.h // 12):
        cv.set(r.randrange(cv.w), r.randrange(cv.h), P[3])


def p_inner(cv, P, r, face):
    p_wood(cv, P, r, face, horizontal=True)


def p_metal(cv, P, r, face):
    cv.fill(P[2])
    for j in range(cv.h):
        t = j / max(1, cv.h - 1)
        if t < .2:
            for i in range(cv.w): cv.set(i, j, P[3])
        elif t > .8:
            for i in range(cv.w): cv.set(i, j, P[1])
    for _ in range(cv.w * cv.h // 9):
        cv.set(r.randrange(cv.w), r.randrange(cv.h), P[r.choice((1, 3))])
    bevel(cv, P, top=4, bottom=0, left=3, right=1)
    long_w = cv.w >= cv.h
    n = (cv.w if long_w else cv.h)
    if min(cv.w, cv.h) >= 4 and n >= 8:                     # rivets
        for k in range(4, n - 3, 8):
            i, j = (k, cv.h // 2 - 1) if long_w else (cv.w // 2 - 1, k)
            cv.set(i, j, P[4]); cv.set(i + 1, j, P[3]); cv.set(i, j + 1, P[3]); cv.set(i + 1, j + 1, P[0])


def p_gold(cv, P, r, face):
    p_metal(cv, P, r, face)
    if cv.w >= 8 and cv.h >= 8:                              # gravure
        for i in range(2, cv.w - 2):
            cv.set(i, 2, P[1]); cv.set(i, cv.h - 3, P[1])
        for j in range(2, cv.h - 2):
            cv.set(2, j, P[1]); cv.set(cv.w - 3, j, P[1])
    for _ in range(max(1, cv.w * cv.h // 28)):
        cv.set(r.randrange(cv.w), r.randrange(cv.h), P[4])


def p_gem(cv, P, r, face):
    for j in range(cv.h):
        for i in range(cv.w):
            d = abs((i + .5) / cv.w - .5) * 2 + abs((j + .5) / cv.h - .5) * 2
            cv.set(i, j, P[4 if d < .35 else 3 if d < .75 else 2 if d < 1.15 else 1 if d < 1.5 else 0])
    gx, gy = max(0, int(cv.w * .28)), max(0, int(cv.h * .25))
    cv.set(gx, gy, (255, 255, 255, 255)); cv.set(gx + 1, gy, (255, 255, 255, 255)); cv.set(gx, gy + 1, (255, 255, 255, 255))


def p_ice(cv, P, r, face):
    p_gem(cv, P, r, face)
    for k in range(-cv.h, cv.w, 5):                          # reflets diagonaux
        for t in range(cv.h):
            if r.random() < .7:
                cv.set(k + t, t, P[4])


def p_glow(cv, P, r, face):
    cv.fill(P[3])
    for j in range(cv.h):
        for i in range(cv.w):
            if r.random() < .35: cv.set(i, j, P[4])
    bevel(cv, P, top=4, bottom=2, left=3, right=2)


def p_bone(cv, P, r, face):
    cv.fill(P[3])
    for j in range(cv.h):
        if j > cv.h * .7:
            for i in range(cv.w): cv.set(i, j, P[2])
    for _ in range(cv.w * cv.h // 7):
        cv.set(r.randrange(cv.w), r.randrange(cv.h), P[r.choice((2, 4))])
    for _ in range(max(1, cv.w * cv.h // 60)):               # fissures
        x, y = r.randrange(cv.w), r.randrange(cv.h)
        for _ in range(r.randint(3, 7)):
            cv.set(x, y, P[1]); x += r.choice((-1, 0, 1)); y += r.choice((0, 1))
    bevel(cv, P, top=4, bottom=1, left=3, right=2)


def p_leaf(cv, P, r, face):
    cv.fill(P[1])
    for _ in range(max(2, cv.w * cv.h // 5)):
        x, y, rad, c = r.randrange(cv.w), r.randrange(cv.h), r.choice((1, 1, 2)), P[r.choice((2, 2, 3))]
        for j in range(-rad, rad + 1):
            for i in range(-rad, rad + 1):
                if i * i + j * j <= rad * rad: cv.set(x + i, y + j, c)
    for _ in range(max(1, cv.w * cv.h // 16)):
        cv.set(r.randrange(cv.w), r.randrange(cv.h), P[4])
    for _ in range(max(1, cv.w * cv.h // 14)):
        cv.set(r.randrange(cv.w), r.randrange(cv.h), P[0])


def p_moss(cv, P, r, face):
    p_leaf(cv, P, r, face)
    for i in range(cv.w):                                     # lisiere irreguliere en bas des faces laterales
        if face not in ('up', 'down'):
            for j in range(cv.h - r.randint(0, 2), cv.h):
                cv.set(i, j, P[0])


def p_spots(cv, P, r, face):
    cv.fill(P[2])
    bevel(cv, P, top=3, bottom=0, left=2, right=1)
    for _ in range(max(1, cv.w * cv.h // 10)):
        x, y = r.randrange(cv.w), r.randrange(cv.h)
        cv.set(x, y, (245, 240, 230, 255)); cv.set(x + 1, y, (225, 220, 210, 255))


def p_leather(cv, P, r, face):
    cv.fill(P[2])
    for _ in range(cv.w * cv.h // 6):
        cv.set(r.randrange(cv.w), r.randrange(cv.h), P[r.choice((1, 3))])
    bevel(cv, P, top=3, bottom=0, left=1, right=1)
    if cv.w >= 6 and cv.h >= 6:                              # couture
        long_w = cv.w >= cv.h
        for k in range(2, (cv.w if long_w else cv.h) - 2, 2):
            if long_w:
                cv.set(k, 1, P[4]); cv.set(k, cv.h - 2, P[4])
            else:
                cv.set(1, k, P[4]); cv.set(cv.w - 2, k, P[4])


def p_paper(cv, P, r, face):
    cv.fill(P[3])
    for _ in range(cv.w * cv.h // 8):
        cv.set(r.randrange(cv.w), r.randrange(cv.h), P[r.choice((2, 4))])
    if cv.w >= 8 and cv.h >= 4:                              # trace de carte : chemin pointille + croix
        y = r.randrange(1, cv.h - 1)
        for i in range(1, cv.w - 1, 2):
            y = max(1, min(cv.h - 2, y + r.choice((-1, 0, 1))))
            cv.set(i, y, P[0])
        cx, cy = cv.w - 4, r.randrange(1, cv.h - 1)
        for d in (-1, 0, 1):
            cv.set(cx + d, cy + d, (170, 30, 30, 255)); cv.set(cx + d, cy - d, (170, 30, 30, 255))
    bevel(cv, P, top=4, bottom=1, left=2, right=1)


def p_snow(cv, P, r, face):
    cv.fill(P[3])
    for _ in range(cv.w * cv.h // 4):
        cv.set(r.randrange(cv.w), r.randrange(cv.h), P[r.choice((2, 4, 4))])
    if face not in ('up', 'down'):
        for i in range(cv.w):
            for j in range(cv.h - 1 - r.randint(0, 1), cv.h):
                cv.set(i, j, P[1])


def p_stone(cv, P, r, face):
    cv.fill(P[2])
    for _ in range(cv.w * cv.h // 4):
        cv.set(r.randrange(cv.w), r.randrange(cv.h), P[r.choice((1, 1, 3))])
    bevel(cv, P, top=3, bottom=0, left=2, right=1)


def p_obsidian(cv, P, r, face, crack=None):
    cv.fill(P[1])
    for _ in range(cv.w * cv.h // 5):
        cv.set(r.randrange(cv.w), r.randrange(cv.h), P[r.choice((0, 2, 3))])
    if crack and cv.w * cv.h >= 30:                          # fissures incandescentes
        for _ in range(max(1, cv.w * cv.h // 90)):
            x, y = r.randrange(cv.w), r.randrange(cv.h)
            for _ in range(r.randint(5, 12)):
                cv.set(x, y, crack[3]); cv.set(x + 1, y, crack[2])
                x += r.choice((-1, 1, 1)); y += r.choice((-1, 0, 1, 1))
    bevel(cv, P, top=3, bottom=0, left=2, right=0)


def p_scale(cv, P, r, face):
    cv.fill(P[1])
    for row, j in enumerate(range(0, cv.h, 4)):
        off = 2 if row % 2 else 0
        for i0 in range(-off, cv.w, 4):
            for dj in range(4):
                for di in range(4):
                    c = P[3] if dj == 0 and 0 < di < 3 else P[2] if dj < 2 else P[1] if dj == 2 else P[0]
                    if dj == 3 and di in (0, 3): c = P[1]
                    cv.set(i0 + di, j + dj, c)
    for _ in range(max(1, cv.w * cv.h // 30)):
        cv.set(r.randrange(cv.w), r.randrange(cv.h), P[4])


def p_membrane(cv, P, r, face):
    cv.fill(P[1])
    for j in range(cv.h):
        for i in range(cv.w):
            if (i + j) % 7 == 0: cv.set(i, j, P[0])
            elif r.random() < .15: cv.set(i, j, P[2])


RUNES = ['010111010', '111101111', '101010101', '110011110', '011110011', '111010010', '100111001', '010101111']


def p_runes(cv, P, r, face, glow=None):
    p_stone(cv, P, r, face)
    if glow and cv.w >= 5 and cv.h >= 5:
        n = max(1, (cv.w - 2) // 6)
        for k in range(n):
            g = r.choice(RUNES)
            ox = 2 + k * 6 + (cv.w - 2 - n * 6) // 2
            oy = (cv.h - 5) // 2
            for t, ch in enumerate(g):
                if ch == '1':
                    i, j = ox + (t % 3) + (t % 3 > 0) * (t % 3 - 0), oy + (t // 3) * 2
                    cv.set(i, j, glow[4]); cv.set(i, j + 1, glow[3])


PAINTERS = dict(wood=p_wood, bark=p_bark, inner=p_inner, metal=p_metal, gold=p_gold, gem=p_gem, ice=p_ice, glow=p_glow, bone=p_bone,
                leaf=p_leaf, moss=p_moss, spots=p_spots, leather=p_leather, paper=p_paper, snow=p_snow, stone=p_stone, obsidian=p_obsidian,
                scale=p_scale, membrane=p_membrane, runes=p_runes)


# ---------------------------------------------------------------- decalcomanies (face precise d'un cube)
def d_keyhole(cv, P, r):
    cx, cy = cv.w // 2, cv.h // 2 - 1
    for j in range(-1, 2):
        for i in range(-1, 1):
            cv.set(cx + i, cy + j, P[0])
    for j in range(2, 5):
        cv.set(cx - 1 + (j > 3), cy + j, P[0]); cv.set(cx, cy + j, P[0])
    cv.set(cx - 2, cy - 2, P[4]); cv.set(cx + 1, cy - 2, P[4])


def d_skull(cv, P, r):
    w, h = cv.w, cv.h
    for (x0, y0) in ((w // 2 - 1 - w // 4, h // 3), (w // 2 + w // 4 - 2, h // 3)):    # orbites
        for j in range(3):
            for i in range(3):
                cv.set(x0 + i, y0 + j, P[0])
        cv.set(x0, y0, P[1])
    cx = w // 2
    cv.set(cx - 1, h // 3 + 4, P[0]); cv.set(cx, h // 3 + 4, P[0]); cv.set(cx - 1, h // 3 + 5, P[1]); cv.set(cx, h // 3 + 5, P[1])
    for i in range(2, w - 2):                                 # dents
        cv.set(i, h - 3, P[0] if i % 2 else P[4]); cv.set(i, h - 2, P[1])


def d_slit(cv, P, r):
    cx = cv.w // 2
    for j in range(1, cv.h - 1):
        cv.set(cx, j, (20, 8, 4, 255))
        if cv.w > 4: cv.set(cx - 1, j, (40, 14, 8, 255))


def d_nostrils(cv, P, r):
    y = cv.h // 3
    for x in (cv.w // 2 - 3, cv.w // 2 + 2):
        cv.set(x, y, P[0]); cv.set(x + 1, y, P[0]); cv.set(x, y + 1, P[1])


def d_mouth(cv, P, r):
    y = cv.h // 2
    for i in range(1, cv.w - 1):
        cv.set(i, y, P[0])
    for i in range(2, cv.w - 2, 3):
        cv.set(i, y - 1, (240, 232, 210, 255)); cv.set(i, y + 1, (240, 232, 210, 255))


DECALS = dict(keyhole=d_keyhole, skull=d_skull, slit=d_slit, nostrils=d_nostrils, mouth=d_mouth)


# ---------------------------------------------------------------- modele
FACE_DIMS = {'north': (0, 1), 'south': (0, 1), 'east': (2, 1), 'west': (2, 1), 'up': (0, 2), 'down': (0, 2)}


class Chest:
    def __init__(self, tier, W=12, D=9, H=13):
        self.tier, self.W, self.D, self.H = tier, W, D, H
        self.pal = {k: ramp(v) for k, v in PAL[tier].items()}
        self.els = []

    def box(self, grp, a, b, mat, rot=None, pivot=None, glow=False, skip=(), fmat=None, decal=None, name=None):
        a, b = [min(a[i], b[i]) for i in range(3)], [max(a[i], b[i]) for i in range(3)]
        e = dict(grp=grp, a=[round(v, 4) for v in a], b=[round(v, 4) for v in b], mat=mat, rot=rot,
                 pivot=pivot or [(a[i] + b[i]) / 2 for i in range(3)], glow=glow, skip=set(skip), fmat=fmat or {}, decal=decal or {},
                 name=name or (('glow_' if glow else '') + mat))
        self.els.append(e)
        return e

    def mirror(self, e):
        a, b = e['a'], e['b']
        m = dict(e)
        m['a'], m['b'] = [-b[0], a[1], a[2]], [-a[0], b[1], b[2]]
        m['pivot'] = [-e['pivot'][0], e['pivot'][1], e['pivot'][2]]
        if e['rot']: m['rot'] = [e['rot'][0], -e['rot'][1], -e['rot'][2]]
        swap = {'east': 'west', 'west': 'east'}
        m['skip'] = {swap.get(f, f) for f in e['skip']}
        m['fmat'] = {swap.get(f, f): v for f, v in e['fmat'].items()}
        m['decal'] = {swap.get(f, f): v for f, v in e['decal'].items()}
        self.els.append(m)
        return m

    def boxm(self, grp, a, b, mat, **k):
        e = self.box(grp, a, b, mat, **k)
        self.mirror(e)
        return e

    # ---- pieces communes
    def body(self, wood='wood', inner='inner', rim='metal', plinth='dwood', post='metal', feet='metal', posts=True, wall=1.5):
        W, D, H = self.W, self.D, self.H
        y0 = 2
        B = 'body'
        self.box(B, (-W, y0, -D), (W, H, -D + wall), wood, fmat={'south': inner, 'up': 'dwood'}, skip=('down',))
        self.box(B, (-W, y0, D - wall), (W, H, D), wood, fmat={'north': inner, 'up': 'dwood'}, skip=('down',))
        self.box(B, (-W, y0, -D + wall), (-W + wall, H, D - wall), wood, fmat={'east': inner, 'up': 'dwood'}, skip=('down', 'north', 'south'))
        self.box(B, (W - wall, y0, -D + wall), (W, H, D - wall), wood, fmat={'west': inner, 'up': 'dwood'}, skip=('down', 'north', 'south'))
        self.box(B, (-W + wall, y0, -D + wall), (W - wall, y0 + 2.5, D - wall), inner, skip=('down', 'north', 'south', 'east', 'west'))
        self.box(B, (-W - .5, y0, -D - .5), (W + .5, y0 + 2, D + .5), plinth, skip=('down',))
        if rim:
            for z0, z1 in ((-D - .4, -D + wall), (D - wall, D + .4)):
                self.box(B, (-W - .4, H - 1.5, z0), (W + .4, H, z1), rim)
            self.boxm(B, (W - wall, H - 1.5, -D + wall), (W + .4, H, D - wall), rim, skip=('north', 'south'))
        if posts:
            for sz in (-1, 1):
                e = self.box(B, (W - 1.6, y0, sz * D - 1.1), (W + .7, H - 1.5, sz * D + 1.1), post)
                self.mirror(e)
        if feet:
            for sz in (-1, 1):
                self.boxm(B, (W - 3, 0, sz * (D - 1.5) - 1.5), (W, y0, sz * (D - 1.5) + 1.5), feet)

    def arc(self, n, ry, rz=None, ext=0.0):
        rz = (rz or self.D) + ext
        ry = ry + ext
        pts = []
        for i in range(n + 1):
            t = math.pi * i / n
            pts.append((-rz * math.cos(t), self.H + ry * math.sin(t)))
        return pts

    def lid(self, n=6, ry=None, wood='wood', panel_mats=None, inner='inner', rim='metal', thick=1.5, side='wood'):
        """Couvercle : n planches inclinees le long d'une demi-ellipse + remplissage en escalier (flancs)."""
        W, D, H = self.W, self.D, self.H
        ry = ry or D
        L = 'lid'
        pts = self.arc(n, ry - thick / 2)
        self.panels = []
        for i in range(n):
            (z0, y0), (z1, y1) = pts[i], pts[i + 1]
            dz, dy = z1 - z0, y1 - y0
            ln = math.hypot(dz, dy) + .45
            phi = math.degrees(math.atan2(-dy, dz))
            mz, my = (z0 + z1) / 2, (y0 + y1) / 2
            m = (panel_mats or {}).get(i, wood)
            self.panels.append(self.box(L, (-W, my - thick / 2, mz - ln / 2), (W, my + thick / 2, mz + ln / 2), m,
                                        rot=[round(phi, 3), 0, 0], pivot=[0, my, mz], skip=('down',)))
        rows = max(3, int(ry // 1.5))
        for j in range(rows):
            ya, yb = H + ry * j / rows, H + ry * (j + 1) / rows
            t = min(1, (yb - H) / (ry - thick * .7))
            ze = (D - thick * .8) * math.sqrt(max(0.0, 1 - t * t))
            if ze < .6:
                ze = .6
            skip = ['up', 'north', 'south'] + ([] if j == 0 else ['down'])
            self.box(L, (-W + .25, ya, -ze), (W - .25, yb + .01, ze), side, skip=skip, fmat={'down': inner})
        if rim:
            self.box(L, (-W - .4, H, -D - .4), (W + .4, H + 1.2, -D + 1), rim, skip=('down',))
            self.box(L, (-W - .4, H, D - 1), (W + .4, H + 1.2, D + .4), rim, skip=('down',))
            self.boxm(L, (W - .8, H, -D + 1), (W + .4, H + 1.2, D - 1), rim, skip=('down', 'north', 'south'))

    def lid_band(self, x, width, mat, n=None, ry=None, ext=.5, thick=1.0, glow=False):
        n = n or len(self.panels)
        ry = ry or self._ry
        pts = self.arc(n, ry - .75 + ext * .2, ext=ext * .2)
        out = []
        for i in range(n):
            (z0, y0), (z1, y1) = pts[i], pts[i + 1]
            dz, dy = z1 - z0, y1 - y0
            ln = math.hypot(dz, dy) + .35
            phi = math.degrees(math.atan2(-dy, dz))
            nz, ny = -dy / math.hypot(dz, dy), dz / math.hypot(dz, dy)       # normale vers l'exterieur
            nz, ny = -nz, -ny
            mz, my = (z0 + z1) / 2 + nz * ext, (y0 + y1) / 2 + ny * ext
            out.append(self.box('lid', (x - width / 2, my - thick / 2, mz - ln / 2), (x + width / 2, my + thick / 2, mz + ln / 2), mat,
                                rot=[round(phi, 3), 0, 0], pivot=[x, my, mz], skip=('down',), glow=glow))
        return out

    def arc_point(self, t, ext=0.0, ry=None):
        """Point (z, y) et angle de la normale sur l'arc du couvercle, t de 0 (avant) a 1 (arriere)."""
        ry = (ry or self._ry) + ext
        rz = self.D + ext
        a = math.pi * t
        z, y = -rz * math.cos(a), self.H + ry * math.sin(a)
        nz, ny = -math.cos(a) * ry, math.sin(a) * rz
        k = math.hypot(nz, ny)
        return z, y, nz / k, ny / k

    def body_band(self, x, width, mat):
        W, D, H = self.W, self.D, self.H
        self.box('body', (x - width / 2, 2.5, -D - .5), (x + width / 2, H - 1.5, -D), mat, skip=('up', 'down'))
        self.box('body', (x - width / 2, 2.5, D), (x + width / 2, H - 1.5, D + .5), mat, skip=('up', 'down'))

    def lock(self, plate='gold', w=6, h=6, y=None, gem=None, hasp=True):
        D, H = self.D, self.H
        y = H - 1.5 - h if y is None else y
        self.box('body', (-w / 2, y, -D - 1), (w / 2, y + h, -D), plate, decal={'north': 'keyhole'})
        self.box('body', (-w / 2 - .5, y - .5, -D - .6), (w / 2 + .5, y + h + .5, -D), 'dwood', skip=('down',))
        if gem:
            self.box('body', (-1, y + h - .2, -D - 1.4), (1, y + h + 1.8, -D - .6), gem, glow=True)
        if hasp:
            self.box('lid', (-1.5, H - 2, -D - 1.6), (1.5, H + 2.5, -D - .4), plate)

    def handles(self, mat='metal', y=None):
        W, H = self.W, self.H
        y = H - 6 if y is None else y
        for z in (-3, 2):
            self.boxm('body', (W + .4, y, z), (W + 1.4, y + 1, z + 1), mat)
        self.boxm('body', (W + 1.4, y - 2.5, -3), (W + 2.2, y + 1, 3), mat)

    def hinges(self, mat='metal'):
        W, D, H = self.W, self.D, self.H
        for x in (-7, 7):
            self.box('body', (x - 1.5, H - 3.5, D), (x + 1.5, H, D + .8), mat)
            self.box('lid', (x - 1.5, H, D), (x + 1.5, H + 3, D + .8), mat)



# ---------------------------------------------------------------- les 7 coffres
def chest_commune():
    c = Chest('commune')
    c._ry = 8.5
    c.body(wood='wood', rim='metal', post='metal', feet='metal')
    c.lid(n=6, ry=c._ry, wood='wood', rim='metal')
    for x in (-7, 7):
        c.lid_band(x, 2.4, 'metal')
        c.body_band(x, 2.4, 'metal')
    c.lock('metal', gem=None)
    c.handles('metal')
    c.hinges('metal')
    return c


def chest_vote():
    c = Chest('vote')
    c._ry = 9
    W, D, H = c.W, c.D, c.H
    c.body(wood='wood', rim='bark', post='bark', feet='bark', plinth='bark')
    c.lid(n=6, ry=c._ry, wood='wood', panel_mats={2: 'moss', 3: 'moss'}, rim='bark')
    for x in (-8, 8):                                           # branches enroulees au lieu de bandes de fer
        c.lid_band(x, 2.2, 'bark')
        c.body_band(x, 2.2, 'bark')
    # mousse qui deborde du dessus
    z, y, nz, ny = c.arc_point(.5, ext=.3)
    c.box('lid', (-W + 1, y + .2, -4), (W - 1, y + 1.4, 4), 'moss')
    c.box('lid', (-W + 3, y + 1.4, -2.5), (W - 5, y + 2, 2.5), 'moss')
    # lianes pendantes a l'avant
    r = random.Random(7)
    for x in (-10, -6.5, -3.5, 4, 7.5, 10.5):
        ln = r.choice((4, 6, 7, 9))
        c.box('body', (x - .6, H - ln, -D - 1.1), (x + .6, H, -D - .4), 'leaf')
        c.box('body', (x - 1.3, H - ln + 1, -D - 1.2), (x + 1.3, H - ln + 2.5, -D - .3), 'leaf')
    # fleurs et pousse sur le couvercle
    for (x, zz, m) in ((-7, -1.5, 'flower'), (-4, 2, 'flower2'), (6, -2, 'flower'), (9, 1.5, 'flower2')):
        c.box('lid', (x - .2, y + 1.4, zz - .2), (x + .2, y + 3, zz + .2), 'leaf')
        c.box('lid', (x - 1, y + 3, zz - 1), (x + 1, y + 4, zz + 1), m)
        c.box('lid', (x - .4, y + 3.6, zz - .4), (x + .4, y + 4.4, zz + .4), 'flower2' if m == 'flower' else 'flower', glow=True)
    c.box('lid', (1.2, y + 2, -.4), (2, y + 7, .4), 'bark')
    for (dx, dy, rz) in ((-1.5, 5.5, 25), (3.5, 6.3, -25), (1.6, 7.6, 0)):
        c.box('lid', (1.6 + dx - 1.6, y + dy - .5, -1.2), (1.6 + dx + 1.6, y + dy + .5, 1.2), 'leaf', rot=[0, 0, rz], pivot=[1.6 + dx, y + dy, 0])
    # champignons sur le flanc
    for (zz, s) in ((-4, 1), (3.5, .8)):
        c.box('body', (W + .3, 4, zz - .4), (W + 1.1, 5.5 + s, zz + .4), 'bone')
        c.box('body', (W, 5.5 + s, zz - 1.6 * s), (W + 2.4 * s + .2, 6.5 + 1.2 * s, zz + 1.6 * s), 'mush')
    c.lock('gold', gem='gem')
    c.hinges('bark')
    # racines aux pieds
    for sz in (-1, 1):
        c.boxm('body', (W - 1, 0, sz * (D - 1.5) - .8), (W + 2.5, 1.2, sz * (D - 1.5) + .8), 'bark', rot=[0, sz * 25, 0], pivot=[W - 1, .6, sz * (D - 1.5)])
    return c


def chest_quete():
    c = Chest('quete', W=12, D=9, H=12)
    c._ry = 6.5
    W, D, H = c.W, c.D, c.H
    c.body(wood='wood', rim='gold', post='gold', feet='gold')
    c.lid(n=5, ry=c._ry, wood='leather', rim='gold')
    for x in (-6.5, 6.5):                                       # sangles de cuir + boucles
        c.lid_band(x, 2.6, 'leather', ext=.45)
        c.body_band(x, 2.6, 'leather')
        c.box('body', (x - 1.8, H - 6, -D - 1.1), (x + 1.8, H - 3, -D - .4), 'gold', decal={'north': 'keyhole'})
    # carte roulee sanglee sur le dessus
    z, y, nz, ny = c.arc_point(.5)
    yy = y + 2.2
    for a in (0, 45):
        c.box('lid', (-8, yy - 1.3, -1.3), (8, yy + 1.3, 1.3), 'paper', rot=[a, 0, 0], pivot=[0, yy, 0])
    c.box('lid', (-8.4, yy - .9, -.9), (8.4, yy + .9, .9), 'dwood')
    for x in (-4, 4):
        c.box('lid', (x - .7, yy - 1.6, -1.6), (x + .7, yy + 1.6, 1.6), 'cloth')
    # coins renforces et poignees
    c.handles('gold')
    c.hinges('gold')
    c.lock('gold', w=6, h=5, gem='gem')
    # etiquette de voyage (decor) sur le flanc
    c.box('body', (W + .1, 5, -5), (W + .5, 9, 1), 'paper')
    return c


def chest_rare():
    c = Chest('rare')
    c._ry = 8
    W, D, H = c.W, c.D, c.H
    c.body(wood='wood', rim='metal', post='metal', feet='metal')
    c.lid(n=3, ry=c._ry, wood='wood', panel_mats={1: 'snow'}, rim='metal')
    for x in (-8, 8):
        c.lid_band(x, 2, 'metal', ext=.4)
        c.body_band(x, 2, 'metal')
    # couche de neige
    z, y, nz, ny = c.arc_point(.5, ext=.75)
    c.box('lid', (-W + .5, y - .2, -3.5), (W - .5, y + 1, 3.5), 'snow')
    # stalactites de glace sous le rebord du couvercle
    r = random.Random(3)
    for x in (-10.5, -7.5, -4, -1, 2.5, 5.5, 9, 11):
        ln = r.choice((2.5, 3.5, 4.5))
        c.box('lid', (x - .8, H - 1.2, -D - 1.2), (x + .8, H, -D - .2), 'ice', glow=True)
        c.box('lid', (x - .5, H - 1.2 - ln * .6, -D - 1), (x + .5, H - 1.2, -D - .4), 'ice', glow=True)
        c.box('lid', (x - .25, H - 1.2 - ln, -D - .85), (x + .25, H - 1.2 - ln * .6, -D - .55), 'ice', glow=True)
    # grappes de cristaux sur le dessus et aux coins
    for (x, zz, s, rx, rz) in ((0, 0, 1.4, 0, 0), (-3, 1.2, 1, 18, 22), (3.2, -1, .9, -15, -24), (-9, -2, .8, 10, 30), (9.5, 2, .8, -12, -28)):
        hgt = 6 * s
        c.box('lid', (x - 1.1 * s, y + .5, zz - 1.1 * s), (x + 1.1 * s, y + .5 + hgt, zz + 1.1 * s), 'ice', rot=[rx, 45, rz],
              pivot=[x, y + .5, zz], glow=True)
    for sz in (-1, 1):
        c.boxm('body', (W - .5, H - 3, sz * D - 1), (W + 1.5, H + 1.5, sz * D + 1), 'ice', rot=[0, 45, -14], pivot=[W, H - 3, sz * D], glow=True)
    c.lock('metal', gem='gem')
    c.handles('metal')
    c.hinges('metal')
    return c


def chest_epique():
    c = Chest('epique')
    c._ry = 10
    W, D, H = c.W, c.D, c.H
    c.body(wood='wood', rim='gold', post='gold', feet='gold', plinth='stone')
    c.lid(n=7, ry=c._ry, wood='wood', rim='gold')
    for x in (-9.5, 0, 9.5):
        c.lid_band(x, 1.6 if x else 3, 'gold', ext=.4)
    # panneaux runiques lumineux sur l'avant et les flancs
    for x in (-6, 6):
        c.box('body', (x - 3.5, 4.5, -D - .6), (x + 3.5, H - 2.5, -D), 'rune', glow=True, decal={})
    c.boxm('body', (W, 4.5, -4), (W + .6, H - 2.5, 4), 'rune', glow=True)
    # obelisques aux coins avec orbes flottants
    for sz in (-1, 1):
        c.boxm('body', (W - .5, 0, sz * D - 1.5), (W + 2.5, H + 4, sz * D + 1.5), 'stone')
        c.boxm('body', (W - 1, H + 4, sz * D - 2), (W + 3, H + 5, sz * D + 2), 'gold')
        c.boxm('body', (W, H + 6.2, sz * D - 1), (W + 2, H + 8.2, sz * D + 1), 'gem', rot=[0, 45, 0], pivot=[W + 1, H + 7.2, sz * D], glow=True)
        c.boxm('body', (W - 1, 2, sz * D - 2), (W + 3, 3, sz * D + 2), 'gold')
    # cristal flottant au-dessus du couvercle + eclats en orbite
    z, y, nz, ny = c.arc_point(.5, ext=.6)
    c.box('lid', (-3, y, -2), (3, y + 1, 2), 'gold')
    c.box('lid', (-1.8, y + 2.5, -1.8), (1.8, y + 9.5, 1.8), 'gem', rot=[0, 45, 0], pivot=[0, y + 6, 0], glow=True)
    c.box('lid', (-1, y + 9.5, -1), (1, y + 11.5, 1), 'gem', rot=[0, 45, 0], pivot=[0, y + 10.5, 0], glow=True)
    for (x, zz, yy) in ((-4, 0, 5), (4, 0, 7), (0, -4, 8.5)):
        c.box('lid', (x - .6, y + yy - .6, zz - .6), (x + .6, y + yy + .6, zz + .6), 'gem', rot=[45, 45, 0], pivot=[x, y + yy, zz], glow=True)
    # oeil arcanique en serrure
    c.box('body', (-3, H - 8, -D - 1), (3, H - 1.5, -D), 'gold')
    c.box('body', (-2, H - 7, -D - 1.6), (2, H - 2.5, -D - .8), 'gem', glow=True, decal={'north': 'slit'})
    c.box('lid', (-1.5, H - 1.5, -D - 1.8), (1.5, H + 2.5, -D - .5), 'gold')
    c.hinges('gold')
    return c


def chest_legendaire():
    c = Chest('legendaire')
    c._ry = 9
    W, D, H = c.W, c.D, c.H
    c.body(wood='scale', rim='gold', post='gold', feet='gold', plinth='dwood')
    c.lid(n=6, ry=c._ry, wood='scale', rim='gold')
    for x in (-10, 10):
        c.lid_band(x, 1.5, 'gold', ext=.4)
    # crete dorsale (pointes le long de l'arc)
    for t in (.18, .3, .42, .54, .66, .78, .9):
        z, y, nz, ny = c.arc_point(t, ext=.6)
        ang = math.degrees(math.atan2(-nz, ny))
        s = 1.2 - abs(t - .5) * 1.2
        c.box('lid', (-.45 * s, y - .5, z - .8 * s), (.45 * s, y + 2.4 * s, z + .8 * s), 'gold', rot=[round(ang, 2), 0, 0], pivot=[0, y, z])
    # tete de dragon a l'avant du couvercle
    c.box('lid', (-3.5, H + .5, -D - 3.5), (3.5, H + 6, -D + 1), 'scale', decal={'north': 'mouth'})
    c.box('lid', (-2.6, H + 1, -D - 7), (2.6, H + 4.4, -D - 3.5), 'scale', decal={'north': 'nostrils'})
    c.box('lid', (-2.4, H - .6, -D - 6.6), (2.4, H + 1, -D - 3.5), 'dwood')
    for x in (-1.8, -.6, .6, 1.8):
        c.box('lid', (x - .25, H + .3, -D - 6.4), (x + .25, H + 1.2, -D - 5.9), 'bone')
    c.boxm('lid', (2.2, H + 3.6, -D - 2.8), (3.7, H + 5, -D - 1.6), 'gem', glow=True, decal={'east': 'slit', 'north': 'slit'})
    c.boxm('lid', (1.8, H + 5.4, -D - 2.6), (3.8, H + 6.4, -D - .6), 'scale')                    # arcades
    c.boxm('lid', (2, H + 5, -D - .5), (3.4, H + 6.4, -D + 5), 'bone', rot=[-28, 0, -12], pivot=[2.7, H + 5.7, -D])   # cornes
    c.boxm('lid', (2.3, H + 7.2, -D + 4.3), (3.1, H + 8, -D + 8), 'bone', rot=[-48, 0, -16], pivot=[2.7, H + 7.6, -D + 4.5])
    c.boxm('lid', (3.6, H + 1.2, -D - 2.6), (5.2, H + 4, -D - 1), 'gold', rot=[0, 20, 0], pivot=[4, H + 2.6, -D - 1.8])  # collerette
    # ailes repliees sur les flancs
    c.boxm('body', (W + .7, 4, -5.5), (W + 1.3, H + 1, 5.5), 'membrane')
    c.boxm('body', (W + .5, H - 1, -7), (W + 2, H + 1, 7), 'bone', rot=[0, 0, 0])
    for zz in (-5, -1.5, 2, 5.5):
        c.boxm('body', (W + 1.2, 4.5, zz - .35), (W + 1.9, H, zz + .35), 'bone', rot=[(zz) * 3, 0, 0], pivot=[W + 1.5, H, zz])
    # pattes griffues
    for sz in (-1, 1):
        for dx in (-1, 0, 1):
            c.boxm('body', (W - 1.5 + dx * .9 - .3, 0, sz * (D - 1.5) - (1.5 if sz < 0 else -1.5) * 1.6 - .3), (W - 1.5 + dx * .9 + .3, .8, sz * (D - 1.5) - (1.5 if sz < 0 else -1.5) * 1.6 + .3), 'bone')
    # tresor qui deborde : pieces au pied
    r = random.Random(11)
    for k in range(14):
        x, zz = r.uniform(-9, 9), r.uniform(-D - 3.5, -D - .8)
        c.box('body', (x - .9, 0, zz - .9), (x + .9, .5 + (k % 3) * .4, zz + .9), 'coin', rot=[0, r.choice((0, 22.5, 45)), r.choice((0, 0, 22.5))], pivot=[x, .2, zz])
    # queue enroulee a l'arriere
    for k, (x, zz, a) in enumerate(((7, D + 1, 0), (9.5, D + 1.6, 30), (11.5, D + 1, 60), (12.5, D - 1, 90))):
        s = 1.4 - k * .22
        c.box('body', (x - 1.6, 0, zz - s), (x + 1.6, 2 * s, zz + s), 'scale', rot=[0, -a, 0], pivot=[x, s, zz])
    c.box('body', (12.2, 0, D - 3.8), (13.4, 3, D - 2.6), 'bone', rot=[0, 0, -20], pivot=[12.8, 0, D - 3.2])
    c.lock('gold', w=5, h=5, y=H - 9, gem=None, hasp=False)
    c.handles('gold')
    c.hinges('gold')
    return c


def chest_mythique():
    c = Chest('mythique', W=12, D=9, H=13)
    c._ry = 9
    W, D, H = c.W, c.D, c.H
    c.body(wood='obsid', rim='metal', post='metal', feet='metal', plinth='stone')
    c.lid(n=4, ry=c._ry, wood='obsid', rim='metal', side='obsid')
    for x in (-8, 8):
        c.lid_band(x, 1.8, 'metal', ext=.4)
        c.body_band(x, 1.8, 'metal')
    # pointes le long de l'arete et des aretes du corps
    for t in (.5,):
        z, y, nz, ny = c.arc_point(t, ext=.5)
    for x in (-9, -4.5, 0, 4.5, 9):
        c.box('lid', (x - .6, y - .5, -.6), (x + .6, y + 2.8, .6), 'metal', rot=[0, 45, 0], pivot=[x, y, 0])
        c.box('lid', (x - .3, y + 2.8, -.3), (x + .3, y + 4, .3), 'metal', rot=[0, 45, 0], pivot=[x, y, 0])
    for sz in (-1, 1):
        for yy in (5, 9):
            c.boxm('body', (W + .6, yy - .5, sz * D - .5), (W + 3, yy + .5, sz * D + .5), 'metal', rot=[0, 0, 0])
    # grandes cornes recourbees : segments enchaines (chacun part du bout du precedent), d'abord vers l'exterieur puis vers le haut
    x, y0, zz = W - 3, H + 6.5, -1.5
    for s_, ln, ang in ((2.4, 3.6, 62), (2, 3.4, 38), (1.6, 3, 14), (1.1, 2.6, -12), (.7, 1.8, -32)):
        c.boxm('lid', (x - s_ / 2, y0 - .3, zz - s_ / 2), (x + s_ / 2, y0 + ln, zz + s_ / 2), 'bone', rot=[-8, 0, -ang], pivot=[x, y0, zz])
        x, y0 = x + (ln - .5) * math.sin(math.radians(ang)), y0 + (ln - .5) * math.cos(math.radians(ang))
    # crane sur l'avant du couvercle, yeux rouges
    c.box('lid', (-3.5, H + 1.5, -D - 2.4), (3.5, H + 8, -D + 1), 'bone', decal={'north': 'skull'})
    c.box('lid', (-2.5, H + .2, -D - 2.2), (2.5, H + 1.6, -D), 'bone')
    for x in (-1.75, 1.75):
        c.box('lid', (x - .75, H + 4.7, -D - 2.6), (x + .75, H + 5.9, -D - 2.2), 'gem', glow=True)
    # chaines en guirlande devant + cadenas
    for k in range(13):
        t = k / 12
        x = -W + 1 + t * (2 * W - 2)
        yy = H - 2.5 - 4.2 * math.sin(math.pi * t)
        vert = k % 2 == 0
        a, b = ((x - .9, yy - .5, -D - 1.6), (x + .9, yy + .5, -D - 1)) if vert else ((x - .5, yy - .8, -D - 1.9), (x + .5, yy + .8, -D - .7))
        c.box('body', a, b, 'metal')
    c.box('body', (-2, H - 10.5, -D - 2.4), (2, H - 6.8, -D - .9), 'metal', decal={'north': 'keyhole'})
    c.box('body', (-1.3, H - 6.8, -D - 1.9), (1.3, H - 5.6, -D - 1.3), 'metal')
    c.box('body', (-.6, H - 9.5, -D - 2.7), (.6, H - 8.3, -D - 2.3), 'gem', glow=True)
    # cotes sur les flancs
    for zz in (-5, -1.5, 2, 5.5):
        c.boxm('body', (W + .4, 4, zz - .5), (W + 1.2, H - 2, zz + .5), 'bone', rot=[0, 0, -6], pivot=[W + .8, 8, zz])
    # braises flottantes
    for (x, yy, zz) in ((-6, 3, -1), (5, 4.5, 1), (0, 6, 2.5), (-2.5, 7.5, -2)):
        z0, y0, *_ = c.arc_point(.5)
        c.box('lid', (x - .4, y0 + yy, zz - .4), (x + .4, y0 + yy + .8, zz + .4), 'glow', glow=True, rot=[45, 45, 0], pivot=[x, y0 + yy + .4, zz])
    c.hinges('metal')
    c.handles('metal')
    return c


BUILDERS = dict(vote=chest_vote, quete=chest_quete, commune=chest_commune, rare=chest_rare, epique=chest_epique,
                legendaire=chest_legendaire, mythique=chest_mythique)


# ---------------------------------------------------------------- UV : rangement en etageres + peinture
def half_up(v):
    return max(.5, math.ceil(v * 2 - 1e-6) / 2)


def pack(rects, size=UVS, pad=.5):
    order = sorted(range(len(rects)), key=lambda i: (-rects[i][1], -rects[i][0]))
    pos = [None] * len(rects)
    x = y = shelf = 0
    for i in order:
        w, h = rects[i]
        if x + w > size:
            x, y, shelf = 0, y + shelf + pad, 0
        if y + h > size:
            return None
        pos[i] = (x, y)
        x += w + pad
        shelf = max(shelf, h)
    return pos


def layout(c, dens=1.0):
    faces = []
    for ei, e in enumerate(c.els):
        dims = [e['b'][k] - e['a'][k] for k in range(3)]
        for f, (du, dv) in FACE_DIMS.items():
            if f in e['skip']:
                continue
            faces.append((ei, f, half_up(dims[du] * dens), half_up(dims[dv] * dens)))
    pos = pack([(w, h) for _, _, w, h in faces])
    return faces, pos


def paint(c):
    for dens in (1.0, .9, .8, .7, .6):
        faces, pos = layout(c, dens)
        if pos:
            break
    else:
        raise SystemExit(f'{c.tier} : texture trop petite')
    img = Image.new('RGBA', (UVS * PX, UVS * PX), (0, 0, 0, 0))
    uvs = {}
    crack = c.pal.get('accent')
    glowp = c.pal.get('rune')
    for k, ((ei, f, w, h), (u, v)) in enumerate(zip(faces, pos)):
        e = c.els[ei]
        mat = e['fmat'].get(f, e['mat'])
        painter, role = MATS[mat]
        P = c.pal.get(role) or c.pal['wood']
        cv = Canvas(img, int(u * PX), int(v * PX), int(w * PX), int(h * PX))
        r = random.Random(hash((c.tier, ei, f)) & 0xffffffff)
        fn = PAINTERS[painter]
        if painter == 'wood':
            fn(cv, P, r, f, horizontal=not (f in ('up', 'down') and h > w))
        elif painter == 'obsidian':
            fn(cv, P, r, f, crack=crack)
        elif painter == 'runes':
            fn(cv, P, r, f, glow=glowp)
        else:
            fn(cv, P, r, f)
        if f in e['decal']:
            DECALS[e['decal'][f]](cv, P, r)
        uvs[(ei, f)] = [u, v, u + w, v + h]
    return img, uvs


# ---------------------------------------------------------------- ecriture .bbmodel
def b64png(img):
    buf = io.BytesIO()
    img.save(buf, 'PNG')
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()


def write_bbmodel(c, path):
    tpl = json.loads((ART / 'wooden-chest.bbmodel').read_text(encoding='utf-8'))
    img, uvs = paint(c)
    shine_tex = next(t for t in tpl['textures'] if t['name'] == 'shine')
    main_tex = copy.deepcopy(next(t for t in tpl['textures'] if t['name'] != 'shine'))
    main_tex.update(name=f'coffre_{c.tier}', id='1', width=UVS * PX, height=UVS * PX, uv_width=UVS, uv_height=UVS,
                    uuid=str(uuid.uuid5(NS, c.tier + '-tex')), source=b64png(img))
    shine_index, main_index = 0, 1
    cube_tpl = next(e for e in tpl['elements'] if e.get('type') == 'cube')
    shine_groups = {g['uuid'] for g in tpl['groups'] if g['name'] in ('shine', 'backshine')}

    def shine_elements(node):
        out = []
        for ch in node.get('children', []):
            out += [ch] if isinstance(ch, str) else shine_elements(ch)
        return out
    shine_root = next(o for o in tpl['outliner'] if isinstance(o, dict) and o['uuid'] in shine_groups)
    keep = set(shine_elements(shine_root))
    elements = []
    for e in tpl['elements']:
        if e['uuid'] in keep:
            e = copy.deepcopy(e)
            for f in e['faces'].values():
                f['texture'] = shine_index
            elements.append(e)
    body, lid = [], []
    for ei, e in enumerate(c.els):
        el = copy.deepcopy(cube_tpl)
        el.update(name=e['name'], **{'from': e['a'], 'to': e['b']}, origin=[round(v, 4) for v in e['pivot']],
                  uuid=str(uuid.uuid5(NS, f'{c.tier}-{ei}')), color=ei % 8)
        if e['rot']:
            el['rotation'] = e['rot']
        else:
            el.pop('rotation', None)
        el['faces'] = {}
        for f in FACE_DIMS:
            if (ei, f) in uvs:
                el['faces'][f] = {'uv': uvs[(ei, f)], 'texture': main_index}
            else:
                el['faces'][f] = {'uv': [0, 0, 0, 0], 'texture': None}
        elements.append(el)
        (lid if e['grp'] == 'lid' else body).append(el['uuid'])
    groups = []
    for g in tpl['groups']:
        g = copy.deepcopy(g)
        if g['name'] == 'top5':
            g['origin'] = [0, c.H, c.D]
        groups.append(g)
    outliner = [copy.deepcopy(shine_root),
                {'uuid': BODY_UUID, 'isOpen': True, 'children': body + [{'uuid': LID_UUID, 'isOpen': True, 'children': lid}]}]
    model = {k: copy.deepcopy(v) for k, v in tpl.items() if k not in ('elements', 'groups', 'outliner', 'textures')}
    model.update(name=f'Coffre {c.tier}', resolution={'width': UVS, 'height': UVS}, elements=elements, groups=groups, outliner=outliner,
                 textures=[copy.deepcopy(shine_tex), main_tex])
    model['textures'][0]['id'] = '0'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(model, ensure_ascii=False, indent=1), encoding='utf-8')
    return img


# ---------------------------------------------------------------- apercu rapide (sans Minecraft)
def preview(path):
    S = 380
    sheet = Image.new('RGB', (S * 4, S * 2), (40, 44, 54))
    for idx, t in enumerate(TIERS):
        c = BUILDERS[t]()
        img, uvs = paint(c)
        a, bb = math.radians(180 - 32), math.radians(20)

        def tr(p):
            x, y, z = p
            x, z = x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a)
            y, z = y * math.cos(bb) - z * math.sin(bb), y * math.sin(bb) + z * math.cos(bb)
            return x, y, z

        def rot(p, r, pv):
            x, y, z = p[0] - pv[0], p[1] - pv[1], p[2] - pv[2]
            rx, ry, rz = [math.radians(v) for v in r]
            y, z = y * math.cos(rx) - z * math.sin(rx), y * math.sin(rx) + z * math.cos(rx)
            x, z = x * math.cos(ry) + z * math.sin(ry), -x * math.sin(ry) + z * math.cos(ry)
            x, y = x * math.cos(rz) - y * math.sin(rz), x * math.sin(rz) + y * math.cos(rz)
            return x + pv[0], y + pv[1], z + pv[2]
        polys = []
        quads = {'up': [(0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1)], 'down': [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)],
                 'north': [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)], 'south': [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)],
                 'west': [(0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)], 'east': [(1, 0, 0), (1, 0, 1), (1, 1, 1), (1, 1, 0)]}
        shade = dict(up=1.1, down=.5, north=.95, south=.75, west=.85, east=.7)
        for ei, e in enumerate(c.els):
            for f, q in quads.items():
                if (ei, f) not in uvs:
                    continue
                pts = []
                for (i, j, k) in q:
                    p = (e['b'][0] if i else e['a'][0], e['b'][1] if j else e['a'][1], e['b'][2] if k else e['a'][2])
                    if e['rot']:
                        p = rot(p, e['rot'], e['pivot'])
                    pts.append(tr(p))
                u0, v0, u1, v1 = [int(x * PX) for x in uvs[(ei, f)]]
                crop = img.crop((u0, v0, max(u0 + 1, u1), max(v0 + 1, v1))).convert('RGB').resize((1, 1), Image.BILINEAR)
                col = tuple(int(min(255, x * shade[f])) for x in crop.getpixel((0, 0)))
                polys.append((sum(p[2] for p in pts) / 4, pts, col))
        polys.sort(key=lambda p: p[0])
        allp = [p for _, ps, _ in polys for p in ps]
        mnx, mxx = min(p[0] for p in allp), max(p[0] for p in allp)
        mny, mxy = min(p[1] for p in allp), max(p[1] for p in allp)
        sc = (S - 40) / max(mxx - mnx, mxy - mny)
        im = Image.new('RGB', (S, S), (40, 44, 54))
        d = ImageDraw.Draw(im)
        for _, ps, col in polys:
            d.polygon([((p[0] - mnx) * sc + 20, S - 20 - (p[1] - mny) * sc) for p in ps], fill=col, outline=tuple(int(v * .7) for v in col))
        d.text((6, 6), t, fill=(255, 255, 255))
        sheet.paste(im, ((idx % 4) * S, (idx // 4) * S))
    sheet.save(path)


if __name__ == '__main__':
    if '--preview' in sys.argv:
        preview(sys.argv[sys.argv.index('--preview') + 1])
        sys.exit()
    for t in TIERS:
        c = BUILDERS[t]()
        write_bbmodel(c, OUT / f'coffre_{t}.bbmodel')
        print(t, len(c.els), 'cubes')
    sys.path.insert(0, str(ROOT / 'tools'))
    import import_chests
    import_chests.main()
