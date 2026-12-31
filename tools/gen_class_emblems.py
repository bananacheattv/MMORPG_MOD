"""Emblemes 3D des classes du hub (epees croisees, arc, chapeau de mage, bouclier de paladin) avec panneau grave.

    python tools/gen_class_emblems.py [--preview DOSSIER]

Ecrit : bbmodels/deco_embleme_*.bbmodel (editable dans Blockbench, texture integree), le modele runtime lu par ImportedModel,
sa texture, l'icone, le blockstate, la loot table et les textes. Blocs declares dans DecorExtraList.java.
Face avant vers -z : poser le bloc avec facing = cote d'ou l'on doit lire le panneau.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_decor_bb as D
import bbmount_lib as L
from gen_decor_bb import B, Bc, G, cyl, new, ROOT, RES

SCALE = 1.7                                             # echelle finale : ~10 blocs de large au-dessus d'un portail de 13
STEEL, STEEL2 = ('metal', '#c4ccd8'), ('metal', '#eef3fa')
DARK = ('metal', '#3a3d48')
GOLD, GOLD2 = ('gold', '#dca832'), ('gold', '#f6d468')
WOOD, WOOD2 = ('wood', '#7a4e2c'), ('wood', '#4a2d1a')
LEATHER = ('leather', '#5e2f22')
RUBY, EMER, AMET = ('crystal', '#e0304a'), ('crystal', '#38c860'), ('crystal', '#a050f0')
CX, CY = 0, 68                                          # centre de l'embleme


def rbox(m, cx, cy, z0, z1, hw, y0, y1, mat, ang, pivot=None):
    """Boite d'axe vertical puis inclinee de ang degres dans le plan de face."""
    m.box(G, (cx - hw, y0, z0), (cx + hw, y1, z1), mat, (0, 0, ang), pivot or (cx, cy, 0))


def disc(m, c, r, t0, t1, mat, axis='y', step=2.0):
    """Disque pixelise : bandes jointives, jamais superposees (les boites tournees se recouvraient et scintillaient en jeu)."""
    n = max(3, int(round(2 * r / step))) | 1
    st = 2 * r / n
    rows = []
    for i in range(n):
        q = -r + (i + .5) * st
        w = max(st / 2, round(math.sqrt(max(0, r * r - q * q)) / (st / 2)) * st / 2)
        if rows and abs(rows[-1][2] - w) < 1e-6: rows[-1][1] = q + st / 2
        else: rows.append([q - st / 2, q + st / 2, w])
    for q0, q1, w in rows:
        if axis == 'y': B(m, (c[0] - w, t0, c[1] + q0), (c[0] + w, t1, c[1] + q1), mat)
        else: B(m, (c[0] - w, c[1] + q0, t0), (c[0] + w, c[1] + q1, t1), mat)


CONTRAST = {'metal': .16, 'gold': .2, 'wood': .26, 'leather': .2, 'cloth_plain': .12, 'crystal': .26, 'glowc': .12, 'feather': .14, 'bone': .08, 'dark': .1}


def paint(mat, P, N, seed, top):
    """Aplats de pixels a 5 tons, sans hachures : variation douce + lumiere par face + leger degrade vertical."""
    kind = mat[0]
    s = (.03, .3, .3) if kind == 'wood' else (.11, .11, .11)
    v = .65 * L.vnoise(P, s, seed) + .35 * L.vnoise(P, tuple(k * 3 for k in s), seed + 5)
    v = np.round(np.clip((v - .2) / .6, 0, 1) * 4) / 4 - .5
    img = L.rgb(mat[1]) * (1 + CONTRAST[kind] * v)[..., None]
    if kind == 'glowc': return img
    light = np.array([-.35, .8, -.6]); light /= np.linalg.norm(light)
    lam = .5 + .5 * float(np.clip(N @ light, -1, 1))
    return img * (.66 + .46 * lam) * (.88 + .12 * np.clip(P[..., 1] / top, 0, 1))[..., None]


def build(m, density=1.0, size=512):
    """Atlas : 1 pixel par unite (grain Minecraft), bord de chaque face etale de 1 px pour eviter les lisieres transparentes."""
    top = max(b['to'][1] for b in m.boxes); rects = []
    for b in m.boxes:
        d = [b['to'][i] - b['from'][i] for i in range(3)]; k = 2.0 if b is m.text_box else density
        for f, (fw, fh) in {'north': (d[0], d[1]), 'south': (d[0], d[1]), 'east': (d[2], d[1]), 'west': (d[2], d[1]), 'up': (d[0], d[2]), 'down': (d[0], d[2])}.items():
            rects.append((b, f, max(1, round(fw * k)), max(1, round(fh * k))))
    rects.sort(key=lambda r: -r[3])
    while True:
        x = y = row = 0; out = []
        for b, f, w, h in rects:
            if x + w + 2 > size: x, y, row = 0, y + row, 0
            if y + h + 2 > size: out = None; break
            out.append((b, f, x + 1, y + 1, w, h)); x += w + 2; row = max(row, h + 2)
        if out: break
        size *= 2
    A = np.zeros((size, size, 4), np.uint8); A[..., 3] = 255
    for b, f, x, y, w, h in out:
        P, N = L.face_points(b, f, w, h)
        img = np.clip(paint(b['mat'], P, N, m.seed, top), 0, 255).astype(np.uint8)
        A[y - 1:y + h + 1, x - 1:x + w + 1, :3] = np.pad(img, ((1, 1), (1, 1), (0, 0)), 'edge')
        b.setdefault('uv', {})[f] = [x, y, x + w, y + h]
    L.ATLAS = size
    return Image.fromarray(A, 'RGBA')


def view(m, tex, yaw, pitch, size):
    k = 5; big = tex.resize((tex.width * k, tex.height * k), Image.NEAREST); old = [b['uv'] for b in m.boxes]
    for b in m.boxes: b['uv'] = {f: [v * k for v in uv] for f, uv in b['uv'].items()}
    im = ImageOps.mirror(L.render(m, big, yaw, pitch, size))
    for b, o in zip(m.boxes, old): b['uv'] = o
    return im


def plaque(m, accent):
    B(m, (-46, 8, -3), (46, 32, 3), WOOD)
    for y in (8, 14, 20, 26):
        B(m, (-45, y, -3.5), (45, y + 5.4, -2.5), WOOD2)
    for a, b in (((-49, 5, -5), (49, 9, 5)), ((-49, 31, -5), (49, 35, 5))):
        B(m, a, b, WOOD)
    for s in (-1, 1):
        B(m, (s * 49 - 3, 3, -5.6), (s * 49 + 3, 37, 5.6), WOOD2)
        for y in (3, 34):
            B(m, (s * 49 - 3.8, y, -6.4), (s * 49 + 3.8, y + 3.2, 6.4), GOLD)
        Bc(m, s * 49, 0, 37.2, 41, 2.6, 2.6, GOLD2)
        m.box(G, (s * 49 - 1.9, 41, -1.9), (s * 49 + 1.9, 44.8, 1.9), accent, (0, 45, 0), (s * 49, 41, 0))
        for y in (0,):
            B(m, (s * 30 - 3, 0, -4), (s * 30 + 3, 6, 4), DARK)
        for y in (11, 29):
            Bc(m, s * 42.5, -4, y - 1, y + 1, 1, 1, GOLD2)
    m.text = (-44, 9.4, 44, 31.6)                       # zone gravee (x0, y0, x1, y1)
    m.box(G, (-41, 9.6, -4.1), (41, 31, -3.4), ('dark', '#2c1c12'))
    m.text_box = m.boxes[-1]
    m.box(G, (-7, 34, -4), (7, 41, 4), DARK)            # support de l'embleme
    B(m, (-9, 34.6, -5), (9, 37, 5), GOLD)


def guerrier():
    m = new('deco_embleme_guerrier', 101); plaque(m, RUBY)
    disc(m, (0, CY), 20, 6.4, 8, WOOD2, 'z'); disc(m, (0, CY), 23, 4, 6.4, GOLD, 'z'); disc(m, (0, CY), 19, 3, 4, ('cloth_plain', '#a3202a'), 'z')
    for i in range(8):
        a = math.radians(i * 45 + 22.5)
        Bc(m, math.cos(a) * 21, 3.4, CY + math.sin(a) * 21 - 1.1, CY + math.sin(a) * 21 + 1.1, 1.1, .9, GOLD2)
    for z, s in ((-3.2, 1), (.6, -1)):                   # deux epees croisees
        ang = s * -42
        o = (0, CY - 2, z)
        def bx(hw, y0, y1, hz, mat, dx=0):
            m.box(G, (dx - hw, CY + y0, z - hz), (dx + hw, CY + y1, z + hz), mat, (0, 0, ang), o)
        bx(3.3, -14, 26, .7, STEEL)
        bx(1.0, -14, 27, 1.25, STEEL2)                   # arete
        for q in (-1, 1):
            bx(.45, -14, 26, .4, STEEL2, q * 3.5)        # tranchants
        for i, w in enumerate((2.8, 2.2, 1.6, 1.0, .5)):
            bx(w, 26 + i * 1.7, 27.7 + i * 1.7, .7, STEEL)
        bx(9, -18, -14, 1.9, GOLD)                       # garde
        for q in (-1, 1):
            bx(1.6, -17, -11, 2.2, GOLD2, q * 9.4)
            bx(1.0, -11, -9, 1.5, GOLD2, q * 9.8)
        bx(2.4, -18.8, -12.6, 2.4, GOLD2)
        bx(1.3, -17.4, -14.4, 2.9, RUBY)
        bx(1.5, -28, -18, 1.5, LEATHER)                  # poignee gainee
        for k in range(4):
            bx(1.8, -26.6 + k * 2.2, -25.8 + k * 2.2, 1.8, GOLD)
        bx(2.7, -32.4, -28, 2.7, GOLD)
        bx(1.4, -31.4, -29, 3.2, RUBY)
    return m


def archer():
    m = new('deco_embleme_archer', 102); plaque(m, EMER)
    tilt = 142                                           # fleche vers le haut a droite, vue de face
    def R(x, y):
        a = math.radians(tilt)
        return (x * math.cos(a) - y * math.sin(a), CY + x * math.sin(a) + y * math.cos(a))
    def seg(p, q, hw, hz, mat, z=0, over=.5):
        (x0, y0), (x1, y1) = R(*p), R(*q)
        ln = math.hypot(x1 - x0, y1 - y0); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
        m.box(G, (cx - ln / 2 - over, cy - hw, z - hz), (cx + ln / 2 + over, cy + hw, z + hz), mat, (0, 0, ang), (cx, cy, 0))
    pts = []                                             # branche double courbure
    for i in range(13):
        t = i / 12
        pts.append((13 - 21 * t ** 1.9 + 3.5 * max(0, t - .72) * 3.3, 5 + 24.5 * t))
    for s in (1, -1):
        P = [(x, y * s) for x, y in pts]
        for i in range(12):
            w = 2.7 - i * .13
            seg(P[i], P[i + 1], w, 2.3 - i * .1, WOOD)
            seg((P[i][0] + w * .75, P[i][1]), (P[i + 1][0] + w * .75, P[i + 1][1]), .8, 2.6 - i * .1, WOOD2)
            if i in (1, 5, 9):
                seg(P[i], (P[i][0] * .6 + P[i + 1][0] * .4, P[i][1] * .6 + P[i + 1][1] * .4), w + .8, 3, GOLD)
        seg(P[12], (P[12][0] + 3, P[12][1] + 3.4 * s), 1.5, 1.6, GOLD2)
        seg((P[3][0] + 2.5, P[3][1]), (P[3][0] + 7, P[3][1] + 4 * s), .9, .7, EMER)       # feuilles
        seg((P[6][0] + 2.5, P[6][1]), (P[6][0] + 6.4, P[6][1] + 4.6 * s), .8, .7, EMER)
        seg((P[12][0] + .6, P[12][1]), (-15, 0), .38, .38, ('bone', '#f4f0e4'))           # corde tendue
    seg((13.2, -5.6), (13.2, 5.6), 3, 2.8, LEATHER)
    for y in (-5.4, 0, 5.4):
        seg((13.2, y - .8), (13.2, y + .8), 3.6, 3.3, GOLD)
    seg((-15, 0), (32, 0), .95, .95, ('wood', '#c79a5e'), -3.2)                            # fleche
    for i, w in enumerate((3.8, 3.0, 2.2, 1.4, .6)):
        seg((31 + i * 1.8, 0), (32.8 + i * 1.8, 0), w, .8, STEEL2, -3.2, 0)
    seg((29.5, 0), (31, 0), 1.7, 1.7, GOLD, -3.2)
    for s in (1, -1):
        for i in range(4):
            seg((-18 + i * 2.6, 2 * s), (-14.6 + i * 2.6, 2 * s), 1.9 - i * .35, .5, ('feather', '#2f9a44', '#8fe08a'), -3.2, .1)
    seg((-18, 0), (-9, 0), .5, 2.6, ('feather', '#e8e4d8', '#ffffff'), -3.2)
    return m


def mage():
    m = new('deco_embleme_mage', 103); plaque(m, AMET)
    BL, BL2, PU = ('cloth_plain', '#2c46c0'), ('cloth_plain', '#22348e'), ('cloth_plain', '#5a2fb0')
    y = 43
    disc(m, (0, 0), 26, y, y + .8, BL2); disc(m, (0, 0), 27.6, y + .8, y + 2.4, GOLD); disc(m, (0, 0), 26, y + 2.4, y + 3.2, BL)
    disc(m, (0, 0), 16.4, y + 3.2, y + 4.4, GOLD); disc(m, (0, 0), 15.4, y + 4.4, y + 7.4, PU); disc(m, (0, 0), 16.4, y + 7.4, y + 8.6, GOLD)
    prof = []
    n = 15
    for i in range(n):
        t = i / (n - 1)
        prof.append((13.8 * (1 - t) ** .92 + 1.2, 11.5 * max(0, t - .45) ** 1.6 * 3.0, y + 8.6 + 43 * t * (1 - .13 * t)))
    for i in range(n - 1):
        r, cx, y0 = prof[i]; y1 = prof[i + 1][2]
        disc(m, (cx, 0), r, y0, y1, BL, 'y', 1.7)
    tx, ty = prof[-1][1], prof[-1][2]
    for i, (dx, dy, r) in enumerate(((3, .6, 1.9), (5.4, -1.4, 1.6), (6.6, -4, 1.3))):   # pointe retombante
        m.box(G, (tx + dx - r - .6, ty + dy - r, -r), (tx + dx + r + .6, ty + dy + r, r), BL, (0, 0, -20 - 25 * i), (tx + dx, ty + dy, 0))
    m.box(G, (tx + 5.2, ty - 9.4, -1.6), (tx + 8.4, ty - 6.2, 1.6), GOLD2, (0, 0, 45), (tx + 6.8, ty - 7.8, 0))
    B(m, (-5, y + 2, -17.6), (5, y + 9.6, -15.4), GOLD)  # boucle
    B(m, (-3, y + 3.8, -18), (3, y + 7.8, -15.4), AMET)
    def star(cx, cy, z, s):
        for a in (0, 45):
            m.box(G, (cx - s, cy - s, z), (cx + s, cy + s, z + 1.3), GOLD2, (0, 0, a), (cx, cy, 0))
        m.box(G, (cx - s * .3, cy - s * 1.9, z + .2), (cx + s * .3, cy + s * 1.9, z + 1.2), GOLD2)
        m.box(G, (cx - s * 1.9, cy - s * .3, z + .2), (cx + s * 1.9, cy + s * .3, z + 1.2), GOLD2)
    star(-4, y + 16, -13.4, 2.1); star(5, y + 24, -10.4, 1.6); star(1.5, y + 34, -7.2, 1.2)
    for i in range(5):                                   # cristaux flottants
        a = math.radians(i * 72 + 18); x, z = math.cos(a) * 31, math.sin(a) * 31
        yy = y + 16 + (i % 3) * 8
        for h, w in ((3.6, 1.3), (2.4, 2.1)):
            m.box(G, (x - w, yy - h, z - w), (x + w, yy + h, z + w), AMET if i % 2 else ('crystal', '#58a8ff'), (0, 45, 0), (x, yy, z))
    return m


def paladin():
    m = new('deco_embleme_paladin', 105); SAP = ('crystal', '#48a0ff'); plaque(m, SAP)
    WHITE, WHITE2, BLUE = ('metal', '#eceff6'), ('metal', '#c3cbdc'), ('cloth_plain', '#2f6fc4')
    cy = 68
    def half(y):                                         # demi-largeur de l'ecu a la hauteur y (-25..21)
        if y > 14: return 17.5 - (y - 14) * .12
        if y > -4: return 17.5
        return max(.8, 17.5 * math.sqrt(max(0, 1 - ((-4 - y) / 22) ** 1.7)))
    n = 24
    for i in range(n):                                   # trois couches : or, acier blanc, champ bleu
        y0, y1 = -26 + 47 * i / n, -26 + 47 * (i + 1) / n
        c = (y0 + y1) / 2; w = half(c)
        B(m, (-w - 2.2, cy + y0, -1.5), (w + 2.2, cy + y1, 3), GOLD)
        if c > -23: B(m, (-w + .2, cy + y0, -3), (w - .2, cy + y1, 0), WHITE)
        if -20 < c < 17.5: B(m, (-w + 3.4, cy + y0, -3.8), (w - 3.4, cy + y1, -1), BLUE)
    for x, y in ((-17.8, 19), (17.8, 19), (-18.6, 2), (18.6, 2), (-13, -18), (13, -18)):
        Bc(m, x, -2.6, cy + y - 1.5, cy + y + 1.5, 1.5, 1.4, GOLD2)
    B(m, (-6, cy + 20.6, -2.6), (6, cy + 24, 3.4), GOLD); Bc(m, 0, 0, cy + 24, cy + 27.4, 2.4, 2.2, GOLD2)
    m.box(G, (-2, cy + 27, -2), (2, cy + 31, 2), SAP, (0, 45, 0), (0, cy + 27, 0))
    B(m, (-2.3, cy - 16, -5.4), (2.3, cy + 15, -3), GOLD2); B(m, (-11.6, cy + 1.6, -5.4), (11.6, cy + 6.2, -3), GOLD2)   # croix
    for x, y in ((0, 15), (0, -17), (-12.4, 3.9), (12.4, 3.9)):
        m.box(G, (x - 2.3, cy + y - 2.3, -5.6), (x + 2.3, cy + y + 2.3, -3), GOLD, (0, 0, 45), (x, cy + y, 0))
    for i in range(8):                                   # soleil central
        m.box(G, (-1, cy + 3.9, -4.9), (1, cy + 3.9 + (11 if i % 2 else 0) + 1, -3.6), GOLD, (0, 0, i * 45), (0, cy + 3.9, 0))
    for a in (0, 45):
        m.box(G, (-4.3, cy - .4, -6.4), (4.3, cy + 8.2, -3), GOLD, (0, 0, a), (0, cy + 3.9, 0))
    m.box(G, (-2.5, cy + 1.4, -7.6), (2.5, cy + 6.4, -4), SAP, (0, 0, 45), (0, cy + 3.9, 0))
    for s in (-1, 1):                                    # ailes : trois rangs de plumes
        for row, (cnt, ln, wd, z, mat) in enumerate(((7, 25, 2.3, 3.4, WHITE2), (6, 18, 2.2, 2.3, WHITE), (5, 11, 2.0, 1.2, GOLD2))):
            for k in range(cnt):
                ang = 18 + k * 13 - row * 2
                bx, by = s * (17 + k * .5), cy + 12 - k * 1.9
                L_ = ln * (1 - k * .075)
                m.box(G, (bx - wd, by, z - .55 + k * .14), (bx + wd, by + L_, z + .55 + k * .14), mat, (0, 0, -s * ang), (bx, by, 0))
                m.box(G, (bx - wd * .6, by + L_ - .2, z - .5 + k * .14), (bx + wd * .6, by + L_ + 2.2, z + .5 + k * .14), mat, (0, 0, -s * ang), (bx, by, 0))
        Bc(m, s * 18.4, 1.6, cy + 5, cy + 14.6, 2.6, 3, GOLD)
    return m


MODELS = {'guerrier': (guerrier, 'Guerrier', 'Warrior', 12), 'archer': (archer, 'Archer', 'Archer', 12),
          'mage': (mage, 'Mage', 'Mage', 12), 'paladin': (paladin, 'Paladin', 'Paladin', 13)}


def font(px):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 'C:/Windows/Fonts/verdanab.ttf'):
        if Path(p).exists():
            return ImageFont.truetype(p, px)
    return ImageFont.load_default(px)


def engrave(m, tex, title):
    """Grave le nom et « Testez la classe » en pixels nets sur la face avant du panneau."""
    x0, y0, x1, y1 = m.text_box['uv']['north']
    w, h = x1 - x0, y1 - y0
    def line(txt, px, color, shadow):
        f = font(px); bb = f.getbbox(txt)
        mask = Image.new('L', (bb[2] + 2, bb[3] + 2)); ImageDraw.Draw(mask).text((0, 0), txt, 255, font=f)
        mask = mask.crop(mask.getbbox()).point(lambda v: 255 if v > 110 else 0)
        return mask, color, shadow
    rows = [(line(title, 15, (255, 214, 92), (74, 40, 8)), .60, .07), (line('Testez la classe', 11, (250, 244, 226), (40, 26, 16)), .24, .71)]
    for (mask, col, sh), rel, top in rows:
        nh = int(h * rel); nw = int(mask.width * nh / mask.height)
        if nw > w * .94:
            nh = int(nh * w * .94 / nw); nw = int(w * .94)
        mk = mask.resize((nw, nh), Image.NEAREST)
        px, py = x0 + (w - nw) // 2, y0 + int(h * top)
        o = max(1, h // 40)
        tex.paste(sh + (255,), (px + o, py + o), mk); tex.paste(col + (255,), (px, py), mk)
    return tex


def main():
    prev = Path(sys.argv[sys.argv.index('--preview') + 1]) if '--preview' in sys.argv else None
    langs = {}
    for name, (fn, fr, en, light) in MODELS.items():
        key = f'deco_embleme_{name}'
        m = fn()
        for b in m.boxes:                                # mise a l'echelle, base conservee au sol
            for k in ('from', 'to', 'origin'):
                b[k] = [round(v * SCALE, 4) for v in b[k]]
        tex = build(m)
        engrave(m, tex, fr)
        data = L.to_bbmodel(m, tex, [])
        runtime, png = L.bbmodel_to_runtime(data)
        (ROOT / 'bbmodels' / f'{key}.bbmodel').write_text(json.dumps(data, separators=(',', ':')), encoding='utf-8')
        (RES / f'bbmodels/props/{key}.json').write_text(json.dumps(runtime, separators=(',', ':')), encoding='utf-8')
        (RES / f'textures/imported/props/{key}.png').write_bytes(png)
        view(m, tex, -20, -14, 256).resize((64, 64), Image.LANCZOS).save(RES / f'textures/item/{key}.png')
        (RES / f'models/item/{key}.json').write_text(json.dumps({'parent': 'minecraft:item/generated', 'textures': {'layer0': f'mmorpg:item/{key}'}}, indent=2), encoding='utf-8')
        (RES / f'items/{key}.json').write_text(json.dumps({'model': {'type': 'minecraft:model', 'model': f'mmorpg:item/{key}'}}, indent=2), encoding='utf-8')
        (RES / f'blockstates/{key}.json').write_text(json.dumps({'variants': {f'facing={d}': {'model': 'mmorpg:block/coffre_donjon'} for d in ('north', 'east', 'south', 'west')}}, separators=(',', ':')), encoding='utf-8')
        loot = {'type': 'minecraft:block', 'pools': [{'rolls': 1, 'entries': [{'type': 'minecraft:item', 'name': f'mmorpg:{key}'}], 'conditions': [{'condition': 'minecraft:survives_explosion'}]}], 'random_sequence': f'mmorpg:blocks/{key}'}
        (ROOT / f'src/main/resources/data/mmorpg/loot_table/blocks/{key}.json').write_text(json.dumps(loot, separators=(',', ':')), encoding='utf-8')
        langs[f'block.mmorpg.{key}'] = (f'Emblème de classe : {fr}', f'Class Emblem: {en}')
        lo = np.min([b['from'] for b in m.boxes], 0); hi = np.max([b['to'] for b in m.boxes], 0)
        print(key, len(m.boxes), 'cubes', 'atlas', tex.width, 'emprise blocs', np.round((hi - lo) / 16, 1))
        if prev:
            prev.mkdir(parents=True, exist_ok=True)
            view(m, tex, -20, -10, 760).save(prev / f'{key}.png')
    D.lang_update(langs)


if __name__ == '__main__':
    main()
