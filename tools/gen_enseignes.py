"""Enseignes 3D du spawn (cle, forge, etable, banque, poste, auberge) : modeles Blockbench et integration au mod.

    python tools/gen_enseignes.py [id ...] [--preview DOSSIER]

Meme repere et memes sorties que tools/gen_decor_bb.py (16 unites = 1 bloc, face avant vers -z, y = 0 au sol), mais une
texture individuelle par modele. N'ecrit que ses propres fichiers, sa liste Java (DecorEnseigneList) et ses cles dans
decor_shapes.json : les autres decors ne sont pas regeneres.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_decor_bb as D
import gen_decor_shapes as S
from gen_decor_bb import B, Bc, G, L, RES, ROOT, cyl, taper

L.ATLAS = 1024


class SignShader(D.DShader):
    def s_gold(self, P, color='#d9a830'):
        """Or martele : reflets larges et doux, sans rayures."""
        c = L.rgb(color)
        n = L.fbm(P, (.16, .16, .16), self.seed + 8)
        g = L.vnoise(P, (1.1, 1.1, 1.1), self.seed + 3)
        return c * (.84 + .3 * n + .08 * g)[..., None] + 10 * n[..., None]


L.Shader = SignShader


class SignModel(L.Model):
    def box(self, grp, frm, to, mat, rot=None, pivot=None, mirror=False, hide=()):
        """Les primitives blob/curve passent les faces masquees en 7e position (celle de mirror) : pas de symetrie ici."""
        if isinstance(mirror, (set, frozenset)):
            mirror, hide = False, mirror
        super().box(grp, frm, to, mat, rot, pivot, mirror, hide)


def new(key, seed):
    m = SignModel(key, seed)
    m.group(G, (0, 0, 0))
    return m


GOLD, GOLD2 = ('gold', '#e0b23a'), ('gold', '#a9781c')
WOOD, WOOD2, WOOD3 = ('wood', '#7a4f2c'), ('wood', '#4a2e1a'), ('wood', '#94643a')
IRON, IRON2, STEEL = ('metal', '#5b5f6b'), ('metal', '#33363f'), ('metal', '#a9afbd')
VIO, VIO2, ROSE = ('crystal', '#a050f0'), ('crystal', '#7a30c8'), ('crystal', '#f080d0')
LEATHER = ('leather', '#6b3a20')
PAPER, PAPER2 = ('bone', '#f0e4c4'), ('bone', '#c9b78c')
MODELS = {}


def sign(key, fr, en, shape, light):
    def deco(f):
        MODELS[key] = (f, fr, en, shape, light)
        return f
    return deco


def plinth(m, hw, hd):
    """Socle de bois sculpte : moulures, filet d'or, cabochons violets."""
    Bc(m, 0, 0, 0, 2, hw + 1, hd + 1, WOOD2)
    Bc(m, 0, 0, 2, 6, hw, hd, WOOD)
    Bc(m, 0, 0, 6, 7, hw + .6, hd + .6, GOLD)
    Bc(m, 0, 0, 7, 8, hw - .8, hd - .8, WOOD2)
    for sx in (-1, 1):
        for sz in (-1, 1):
            Bc(m, sx * hw, sz * hd, 0, 7.6, 1.5, 1.5, GOLD2)
            Bc(m, sx * hw, sz * hd, 7.6, 8.8, 1, 1, GOLD)
    n = max(1, int(hw // 8))
    for i in range(-n, n + 1):
        x = i * hw * .8 / (n + .5)
        B(m, (x - 1.3, 2.7, -hd - .6), (x + 1.3, 5.3, -hd), VIO, rot=(0, 0, 45), pivot=(x, 4, -hd))


def arc(cx, cy, z, r, a0, a1, n):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)), z) for i in range(n + 1)]


def disc(m, cx, cy, z0, z1, r, mat, n=6):
    """Disque d'axe z (polygone a 2n cotes)."""
    k = r * math.tan(math.pi / (2 * n))
    for i in range(n):
        e = i * .012                                       # evite les faces coplanaires
        m.box(G, (cx - r, cy - k, z0 - e), (cx + r, cy + k, z1 + e), mat, (0, 0, i * 180 / n), (cx, cy, 0))


@sign('deco_enseigne_cle', 'Enseigne : clé', 'Sign: Key', (2, 0, 4, 14, 16, 12), 12)
def cle():
    m = new('deco_enseigne_cle', 101)
    plinth(m, 14, 9)
    cyl(m, 0, 0, 8, 11, 5, GOLD2)
    cyl(m, 0, 0, 11, 13, 3.8, GOLD)
    cyl(m, 0, 0, 13, 50, 2.7, GOLD)                                    # tige
    for y in (30, 45, 49):                                             # bagues
        cyl(m, 0, 0, y, y + 1.4, 3.6, GOLD2)
        cyl(m, 0, 0, y + 1.4, y + 2.6, 4.3, GOLD)
    for y0, y1, x in ((14, 17.5, 17), (18.6, 22, 12), (23, 26.6, 17)):  # panneton
        B(m, (2, y0, -1.7), (x, y1, 1.7), GOLD)
        B(m, (x - 2.6, y0 - .7, -2.1), (x, y1 + .7, 2.1), GOLD2)
    B(m, (2, 14, -1.2), (6.5, 26.6, 1.2), GOLD2)
    B(m, (12.4, 17, -1.4), (14.6, 24, 1.4), GOLD)
    L.curve(m, G, arc(0, 68, 0, 13.5, -90, 270, 24), 2.5, 2.5, GOLD)    # anneau
    L.curve(m, G, arc(0, 68, 0, 9.6, -90, 270, 20), .8, .8, GOLD2)
    for a in (0, 90, 180):                                             # trois lobes
        cx, cy = 20 * math.cos(math.radians(a)), 68 + 20 * math.sin(math.radians(a))
        L.curve(m, G, arc(cx, cy, 0, 5.4, a + 130, a - 130, 14), 1.7, 1.7, GOLD)
        B(m, (cx - 1.9, cy - 1.9, -1.9), (cx + 1.9, cy + 1.9, 1.9), ROSE, rot=(0, 0, 45), pivot=(cx, cy, 0))
        ex, ey = cx + 7.6 * math.cos(math.radians(a)), cy + 7.6 * math.sin(math.radians(a))
        B(m, (ex - 1.3, ey - 1.3, -1.3), (ex + 1.3, ey + 1.3, 1.3), GOLD2, rot=(0, 0, 45), pivot=(ex, ey, 0))
    for a in range(45, 405, 90):                                       # griffes et volutes
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        L.curve(m, G, [(c * 11.5, 68 + s * 11.5, 0), (c * 8, 68 + s * 8, 0), (c * 5, 68 + s * 5, 0)], 1.1, .8, GOLD)
        B(m, (c * 14 - 1.4, 68 + s * 14 - 1.4, -3.2), (c * 14 + 1.4, 68 + s * 14 + 1.4, 3.2), GOLD2, rot=(0, 0, 45), pivot=(c * 14, 68 + s * 14, 0))
    for r, h, mat in ((5.2, 1.6, VIO2), (4.2, 2.8, VIO), (2.6, 3.8, ROSE)):   # gemme taillee
        B(m, (-r, 68 - r, -h), (r, 68 + r, h), mat, rot=(0, 0, 45), pivot=(0, 68, 0))
    return m


@sign('deco_enseigne_forge', 'Enseigne : enclume et marteau', 'Sign: Anvil and Hammer', (1, 0, 3, 15, 16, 13), 10)
def forge():
    m = new('deco_enseigne_forge', 102)
    plinth(m, 22, 11)
    cyl(m, 0, 0, 8, 20, 10, WOOD)                                      # billot cercle de fer
    cyl(m, 0, 0, 19.6, 20.4, 8.4, WOOD3)
    for y in (9.5, 16):
        cyl(m, 0, 0, y, y + 2, 10.5, IRON2)
    for a in range(0, 360, 45):
        c, s = math.cos(math.radians(a)) * 10.6, math.sin(math.radians(a)) * 10.6
        Bc(m, c, s, 16.5, 17.5, .6, .6, STEEL)
    Bc(m, 0, 0, 20.4, 23, 13, 7.5, IRON2)                              # enclume
    Bc(m, 0, 0, 23, 25, 10.5, 6, IRON)
    Bc(m, 0, 0, 25, 27, 8, 5, IRON2)
    Bc(m, 0, 0, 27, 31, 6.4, 4.2, IRON)
    Bc(m, 0, 0, 31, 33, 9, 5, IRON2)
    Bc(m, 0, 0, 33, 40, 14, 6.4, IRON)
    Bc(m, 0, 0, 40, 41.2, 14.4, 6.8, STEEL)
    B(m, (-6, 34.4, -7), (6, 38.6, -6.4), IRON2)
    B(m, (-4.6, 35.2, -7.4), (4.6, 37.8, -7), GOLD)
    n = 14
    for i in range(n):                                                 # corne
        t = i / n
        h = 4 * (1 - t) ** .7 + .5
        x = 14 + i * 1.2
        B(m, (x, 40.8 - 1.7 * h, -h * .7), (x + 1.2, 40.8, h * .7), IRON)
        B(m, (x, 40.3 - 1.4 * h, -h), (x + 1.2, 40.3 - .3 * h, h), IRON)
        B(m, (x, 40.8, -h * .66), (x + 1.2, 41.1, h * .66), STEEL)
    B(m, (-20, 35.5, -5.2), (-14, 41, 5.2), IRON)
    B(m, (-20.4, 40.6, -5.4), (-14, 41.3, 5.4), STEEL)
    B(m, (-17.6, 41.2, -1), (-15.6, 41.5, 1), IRON2)
    B(m, (2, 41.2, -2), (13, 43.4, 1.6), ('flame', '#ff7a1e'), rot=(0, 8, 0), pivot=(8, 41, 0))   # lingot incandescent
    B(m, (3.4, 43.4, -1.4), (11.6, 44, 1), ('glowc', '#ffd070'), rot=(0, 8, 0), pivot=(8, 41, 0))
    p, r = (-6, 41.3, 0), (0, 0, 16)                                   # marteau pose, manche dresse
    B(m, (-15, 41.3, -4.6), (3, 50, 4.6), IRON, r, p)
    for x0, x1 in ((-17.4, -14.4), (2.4, 5.4)):
        B(m, (x0, 40.6, -5.4), (x1, 50.7, 5.4), STEEL, r, p)
        B(m, (x0 + 1, 40.3, -5.8), (x0 + 1.8, 51, 5.8), GOLD, r, p)
    B(m, (-9.4, 42.6, -5.1), (-2.6, 48.8, 5.1), GOLD2, r, p)
    B(m, (-7.6, 44.1, -5.6), (-4.4, 47.3, 5.6), VIO, (0, 0, 61), (-6, 45.7, 0))
    B(m, (-7.7, 50, -1.7), (-4.3, 76, 1.7), WOOD, r, p)
    B(m, (-8.1, 50, -2.1), (-3.9, 52, 2.1), GOLD, r, p)
    for i in range(7):
        B(m, (-8, 58 + i * 2, -2), (-4, 59.4 + i * 2, 2), LEATHER, r, p)
    B(m, (-8.5, 74, -2.5), (-3.5, 77.6, 2.5), GOLD, r, p)
    for x, y, z in ((10, 48, -3), (14, 52, 1), (6, 50, 3), (12, 46, 4)):   # etincelles
        B(m, (x - .5, y - .5, z - .5), (x + .5, y + .5, z + .5), ('glowc', '#ffc050'), (0, 0, 45), (x, y, z))
    return m


@sign('deco_enseigne_etable', 'Enseigne : cheval', 'Sign: Horse', (1, 0, 3, 15, 16, 13), 8)
def etable():
    m = new('deco_enseigne_etable', 103)
    COAT, COAT2, MANE = ('fur', '#8a5230', '#6a3a20'), ('fur', '#a86a42', '#8a5230'), ('fur', '#2c1c16', '#18100c')
    plinth(m, 22, 11)
    pts = arc(0, 38, 5, 25, -58, 238, 26)                              # fer a cheval
    L.curve(m, G, pts, 3.4, 3.4, GOLD)
    L.curve(m, G, [(x, y, z - 2.6) for x, y, z in arc(0, 38, 5, 25, -52, 232, 26)], 1.4, 1.4, GOLD2)
    for s in (-1, 1):
        B(m, (s * 13.2 - 4.4, 13, 1), (s * 13.2 + 4.4, 18, 9), GOLD2)
        B(m, (s * 13.2 - 3, 8, 2.4), (s * 13.2 + 3, 13, 7.6), GOLD)
    for a in (-30, -5, 20, 160, 185, 210):
        x, y = 25 * math.cos(math.radians(a)), 38 + 25 * math.sin(math.radians(a))
        B(m, (x - 1.2, y - 1.2, .2), (x + 1.2, y + 1.2, 1.6), IRON2, (0, 0, a), (x, y, 1))
    cyl(m, 0, 2, 8, 11, 9.4, GOLD2)                                    # buste
    n = 16
    for i in range(n):                                                 # encolure cambree
        t = i / (n - 1)
        y = 10 + t * 32
        z = 3 - 5 * math.sin(t * 1.5)
        w, d = 8.4 - 3.6 * t, 9 - 2.6 * t
        Bc(m, 0, z, y, y + 2.4, w, d * .72, COAT)
        Bc(m, 0, z, y, y + 2.3, w * .7, d, COAT if i % 2 else COAT2)
    L.blob(m, G, (0, 45, -4), (5.4, 6.6, 7.4), COAT, step=1.6)          # crane
    hz, hy = -7, 44.5
    head = (-28, 0, 0), (0, hy, hz)                                      # tete inclinee vers le bas
    for i in range(9):
        t = i / 8
        w, h = 4.8 - 1.5 * t + (.7 if i > 6 else 0), 5.4 - 1.9 * t
        z1 = hz - i * 2.1
        B(m, (-w, hy - h, z1 - 2.1), (w, hy + h * .72, z1), COAT, *head)
        B(m, (-w * .62, hy + h * .7, z1 - 2.1), (w * .62, hy + h, z1), ('fur', '#f0e6d8', '#d8c8b4'), *head)   # liste blanche
    ze = hz - 18.9
    B(m, (-3.7, hy - 3.7, ze - 1.4), (3.7, hy + 2.2, ze), COAT2, *head)
    B(m, (-3.1, hy - 4.3, ze - .9), (3.1, hy - 2.6, ze + 4), ('fur', '#5a3828', '#3c241a'), *head)
    for s in (-1, 1):
        B(m, (s * 2.2 - .8, hy - .6, ze - 1.8), (s * 2.2 + .8, hy + 1, ze - 1.2), IRON2, *head)      # naseaux
        B(m, (s * 4.7 - .5, hy + .6, hz - 4.6), (s * 4.7 + .5, hy + 3, hz - 2), IRON2, *head)       # yeux
        B(m, (s * 5 - .4, hy + 1.8, hz - 3.6), (s * 5 + .4, hy + 2.6, hz - 2.8), ('glowc', '#ffffff'), *head)
        B(m, (s * 4.7 - .7, hy + 3, hz - 5), (s * 4.7 + .7, hy + 3.7, hz - 1.6), COAT2, *head)
        for k, (w, h0, h1) in enumerate(((1.7, 49, 52), (1.3, 52, 54.6), (.7, 54.6, 56.6))):          # oreilles
            B(m, (s * 3.2 - w, h0, -4.6), (s * 3.2 + w, h1, -2.6), COAT, (0, 0, -s * 9), (s * 3.2, 49, -3.6))
        B(m, (s * 3.2 - .8, 50, -5), (s * 3.2 + .8, 53.6, -4.5), ('fur', '#d8a090', '#c08878'), (0, 0, -s * 9), (s * 3.2, 49, -3.6))
        B(m, (s * 5.1 - .35, hy - 4.6, hz - 1.6), (s * 5.1 + .35, hy + 4.8, hz), LEATHER, *head)     # bride
        B(m, (s * 4.1 - .35, hy - 4, hz - 14), (s * 4.1 + .35, hy + 3, hz - 12.4), LEATHER, *head)
        B(m, (s * 4.7 - .35, hy - 1.6, hz - 13), (s * 4.7 + .35, hy - .4, hz - 1), LEATHER, *head)
        B(m, (s * 4.6 - 1, hy - 2.4, hz - 14.6), (s * 4.6 + 1, hy + .4, hz - 11.8), GOLD, *head)
        B(m, (s * 5.3 - .8, hy - 2.2, hz - 2), (s * 5.3 + .8, hy + .2, hz + .4), GOLD, *head)
    B(m, (-4.2, hy + 3.2, hz - 14), (4.2, hy + 4.2, hz - 12.4), LEATHER, *head)
    B(m, (-4.6, hy + 5, hz - 1.6), (4.6, hy + 6, hz), LEATHER, *head)
    B(m, (-1.4, hy + 5.4, hz - 2.6), (1.4, hy + 8.2, hz - 1.6), VIO, (-28, 0, 45), (0, hy + 6.8, hz - 2))
    for i in range(15):                                                # criniere
        t = i / 14
        y = 14 + t * 36
        z = 11 - 7 * math.sin(t * 1.5)
        s = -1 if i % 2 else 1
        B(m, (-1.5, y, z - 3), (1.5, y + 3.4, z + 2.6), MANE, (-14, 0, 0), (0, y, z))
        B(m, (s * 1 - .8, y - 1.4, z - 4.4), (s * 4.6 + .8, y + 2, z - 1.4), MANE, (-10, 0, s * 24), (s * 1, y + 2, z - 3))
    for x, r in ((-1.6, 10), (0, 0), (1.6, -10)):                       # toupet
        B(m, (x - .9, 46, -10), (x + .9, 52.4, -8), MANE, (-12, 0, r), (x, 52, -8))
    for i in range(9):                                                 # collier : tapis violet et or
        a = -160 + i * 35
        x, z = 9.4 * math.sin(math.radians(a)), 2 - 9 * math.cos(math.radians(a))
        Bc(m, x, z, 14 if i % 2 else 13, 16.4, 1.7, 1.2, VIO if i % 2 else GOLD)
    return m


@sign('deco_enseigne_banque', 'Enseigne : pièces d’or', 'Sign: Gold Coins', (1, 0, 3, 15, 16, 13), 10)
def banque():
    m = new('deco_enseigne_banque', 104)
    plinth(m, 24, 12)
    cy = 38
    B(m, (-8, 8, 0), (8, 13, 8), WOOD2)
    B(m, (-6, 13, 1), (6, 17, 7), GOLD2)
    disc(m, 0, cy, 1.4, 6.6, 22, GOLD2, 9)                             # grande piece
    disc(m, 0, cy, .6, 7.4, 19.4, GOLD, 9)
    for i in range(36):                                                # tranche cannelee et grenetis
        a = math.radians(i * 10)
        x, y = 22 * math.cos(a), cy + 22 * math.sin(a)
        B(m, (x - .8, y - .9, .6), (x + .8, y + .9, 7.4), GOLD, (0, 0, i * 10), (x, y, 4))
        if i % 2 == 0:
            x, y = 17.4 * math.cos(a), cy + 17.4 * math.sin(a)
            B(m, (x - .7, y - .7, -.3), (x + .7, y + .7, 8.3), GOLD2, (0, 0, i * 10), (x, y, 4))
    for z0, z1, o in ((-1, .8, 1), (7.2, 9, -1)):                      # couronne en relief
        B(m, (-10, cy - 9, z0), (10, cy - 5.4, z1), GOLD2)
        B(m, (-9, cy - 8.2, z0 - .5), (9, cy - 6.2, z1 + .5), GOLD)
        for x, h in ((-8.4, 6), (-4.2, 3), (0, 9), (4.2, 3), (8.4, 6)):
            B(m, (x - 1.7, cy - 5.4, z0), (x + 1.7, cy - 5.4 + h, z1), GOLD2)
            B(m, (x - 1.5, cy - 5.6 + h, z0 - .3), (x + 1.5, cy - 2.6 + h, z1 + .3), VIO if x == 0 else ROSE if abs(x) > 8 else GOLD, (0, 0, 45), (x, cy - 4.1 + h, 0))
        for x in (-6, 0, 6):
            B(m, (x - 1, cy - 8.2, z0 - 1), (x + 1, cy - 6.2, z1 + 1), VIO, (0, 0, 45), (x, cy - 7.2, 0))
    for x, z, h, sd in ((-18, -4, 9, 1), (-11, -8, 5, 2), (-19, 5, 5, 3), (18.5, 4, 6, 6)):   # piles de pieces
        for j in range(h):
            dx, dz = .6 * math.sin(j * 2.1 + sd), .6 * math.cos(j * 1.7 + sd)
            cyl(m, x + dx, z + dz, 8 + j * 1.7, 9.4 + j * 1.7, 4.4, GOLD if j % 2 else GOLD2)
            cyl(m, x + dx, z + dz, 9.4 + j * 1.7, 9.7 + j * 1.7, 3.6, GOLD2)
    for i, (x, z) in enumerate(((-3, -8), (1.5, -9.4), (-5.6, -4))):    # pieces eparses
        B(m, (x - 2.6, 8, z - 2.6), (x + 2.6, 8.9, z + 2.6), GOLD, (6 * i - 6, 20 + 30 * i, 0), (x, 8, z))
    LB, LB2 = ('leather', '#7a4526'), ('leather', '#5c3018')            # bourse
    for y0, y1, r in ((8, 9.6, 6.6), (9.6, 14, 7.8), (14, 17, 6.8), (17, 19, 5), (19, 20.6, 3.2)):
        cyl(m, 14, -5, y0, y1, r, LB)
    cyl(m, 14, -5, 20.4, 21.8, 3.7, GOLD)
    taper(m, 14, -5, 21.8, 25, 3.2, 5.2, LB2, 3)
    cyl(m, 14, -5, 24.4, 25.6, 4, GOLD)
    B(m, (12.4, 11, -13.4), (15.6, 14.2, -12.6), GOLD, (0, 0, 45), (14, 12.6, -13))
    for x, z, c in ((5, -9, VIO), (7.4, -6, ROSE)):
        B(m, (x - 1.5, 8, z - 1.5), (x + 1.5, 11, z + 1.5), c, (30, 25, 20), (x, 9.4, z))
    return m


@sign('deco_enseigne_poste', 'Enseigne : lettre ailée', 'Sign: Winged Letter', (1, 0, 4, 15, 16, 12), 8)
def poste():
    m = new('deco_enseigne_poste', 105)
    plinth(m, 16, 9)
    cyl(m, 0, 2, 8, 11, 5, GOLD2)
    cyl(m, 0, 2, 11, 24, 2.4, WOOD)
    cyl(m, 0, 2, 16, 18, 3.2, GOLD)
    L.curve(m, G, arc(0, 17, -3.4, 5.2, 200, 520, 16), 1, 1.3, GOLD)    # cor de poste
    L.curve(m, G, [(4.8, 15, -3.4), (8, 14.2, -3.6), (11, 14.6, -3.8), (13, 15.6, -4)], 1.3, 3, GOLD)
    L.curve(m, G, [(-4.9, 15.4, -3.4), (-8, 15, -3.2), (-10.4, 16.4, -3)], 1, .7, GOLD2)
    x0, x1, y0, y1 = -22, 22, 23, 52                                   # enveloppe
    B(m, (x0, y0, -1), (x1, y1, 4), PAPER)
    for a, b in (((x0 - .8, y0 - .8), (x1 + .8, y0 + .8)), ((x0 - .8, y1 - .8), (x1 + .8, y1 + .8)), ((x0 - .8, y0), (x0 + .8, y1)), ((x1 - .8, y0), (x1 + .8, y1))):
        B(m, (a[0], a[1], -1.6), (b[0], b[1], 4.6), GOLD)
    cy = 35.5
    for s in (-1, 1):                                                  # plis
        L.curve(m, G, [(s * 21.4, y0 + .8, -1.1), (s * 10, 30, -1.3), (s * 3, 34, -1.4)], .45, .45, PAPER2)
    n = 14
    for i in range(n):                                                 # rabat triangulaire en relief
        t = i / n
        w = 21 * (1 - t) + 1.2
        yb = y1 - .8 - (i + 1) * (y1 - cy) / n
        B(m, (-w, yb, -2.3 - .5 * t), (w, yb + (y1 - cy) / n, -1), PAPER)
        for s in (-1, 1):
            B(m, (s * w - .5, yb, -2.8 - .5 * t), (s * w + .5, yb + (y1 - cy) / n, -1), PAPER2)
    disc(m, 0, cy, -4.6, -2, 5.6, ('crystal', '#8a38d0'), 6)     # cachet de cire
    disc(m, 0, cy, -5.2, -2, 4.2, VIO2, 6)
    for r in (0, 45):
        B(m, (-2, cy - 2, -5.8), (2, cy + 2, -3), GOLD, (0, 0, r), (0, cy, 0))
    for s in (-1, 1):                                                  # ailes a trois rangs de plumes
        for i in range(8):
            a = 62 - i * 14
            ln = 27 - abs(i - 2.2) * 2.1
            px, py = s * 21, 45 - i * 2
            B(m, (min(px, px + s * ln), py - 1.9, 2.6 + i * .12), (max(px, px + s * ln), py + 1.9, 3.6 + i * .12), ('feather', '#fbf6ff', '#c9a8ea'), (0, 0, s * a), (px, py, 3))
        for i in range(6):
            a = 60 - i * 18
            ln = 17 - abs(i - 2) * 1.2
            px, py = s * 21, 45 - i * 2.4
            B(m, (min(px, px + s * ln), py - 1.8, 1.4 + i * .1), (max(px, px + s * ln), py + 1.8, 2.5 + i * .1), ('feather', '#ffffff', '#e6d2f8'), (0, 0, s * a), (px, py, 2))
        for i in range(4):
            a = 50 - i * 26
            px, py = s * 21, 44 - i * 2.8
            B(m, (min(px, px + s * 9), py - 1.8, .2 + i * .1), (max(px, px + s * 9), py + 1.8, 1.4 + i * .1), ('feather', '#fff6e0', '#e0b850'), (0, 0, s * a), (px, py, 1))
        cyl(m, s * 21.6, 1.6, 36, 46, 1.6, GOLD)
    return m


@sign('deco_enseigne_auberge', 'Enseigne : chope', 'Sign: Tankard', (2, 0, 2, 14, 16, 14), 8)
def auberge():
    m = new('deco_enseigne_auberge', 106)
    plinth(m, 19, 13)
    cx = -3
    cyl(m, cx, 0, 8, 10, 12.6, IRON2)
    n = 16
    for i in range(n):                                                 # douves
        a = 360 * i / n
        w = 11.6 * math.tan(math.pi / n) - .15
        B(m, (cx - w, 9, -11.8), (cx + w, 44, -9), WOOD if i % 2 else WOOD3, (0, a, 0), (cx, 9, 0))
    cyl(m, cx, 0, 9.5, 41, 9.4, WOOD2)
    for y, h, mat in ((12, 3, IRON), (25, 2.4, GOLD), (37, 3, IRON)):  # cerclages rivetes
        for i in range(n):
            a = 360 * i / n
            w = 12.6 * math.tan(math.pi / n) + .05
            B(m, (cx - w, y, -12.6), (cx + w, y + h, -11.4), mat, (0, a, 0), (cx, y, 0))
            if i % 2 == 0:
                B(m, (cx - .55, y + h / 2 - .55, -13.1), (cx + .55, y + h / 2 + .55, -12.4), STEEL if mat is IRON else VIO, (0, a, 0), (cx, y, 0))
    L.curve(m, G, L.bez((cx + 11, 38, 0), (cx + 28, 40, 0), (cx + 27, 13, 0), 12, (cx + 11, 16, 0)), 2, 2, WOOD2)   # anse
    L.curve(m, G, L.bez((cx + 11, 40, 0), (cx + 31, 42, 0), (cx + 30, 11, 0), 12, (cx + 11, 14, 0)), .9, .9, GOLD)
    cyl(m, cx, 0, 40, 43.4, 9.6, ('water', '#e09a28'))
    FOAM, FOAM2 = ('cloth_plain', '#fffaf0'), ('cloth_plain', '#f3e8d2')
    for i in range(12):                                                # mousse
        a = math.radians(i * 30)
        r = 3 + (i * 7 % 5) * .35
        L.blob(m, G, (cx + 8.8 * math.cos(a), 44.6 + (i % 3) * .7, 8.8 * math.sin(a)), (r, r * .85, r), FOAM if i % 2 else FOAM2, step=1.6)
    for x, y, z, r in ((0, 47, 0, 5.4), (-4, 48, -3, 3.4), (4, 48.4, 2, 3.6), (2, 49.6, -3, 2.6), (-2, 50, 3, 2.6)):
        L.blob(m, G, (cx + x, y, z), (r, r * .8, r), FOAM, step=1.6)
    for a, ln in ((-14, 11), (8, 6), (32, 14), (150, 9), (200, 12), (-60, 7)):   # coulures
        for k in range(3):
            w = 2 - k * .4
            B(m, (cx - w, 43 - ln * (k + 1) / 3, -13.6 + k * .2), (cx + w, 43.6 - ln * k / 3, -11.6), FOAM if k % 2 else FOAM2, (0, a, 0), (cx, 40, 0))
    for r, h, mat in ((3.4, 14, GOLD2), (2.4, 14.8, VIO), (1.2, 15.4, ROSE)):   # blason
        B(m, (cx - r, 26.2 - r, -h), (cx + r, 26.2 + r, -11.6), mat, (0, 0, 45), (cx, 26.2, 0))
    for i in range(5):                                                 # grappe de raisin et pampre
        for j in range(5 - i):
            x, y = 12 + (j - (4 - i) / 2) * 2.6, 17 - i * 1.9
            L.blob(m, G, (x, y, -10.4 + (j % 2) * .8), (1.6, 1.6, 1.6), VIO if (i + j) % 2 else VIO2, step=1.6)
    for x, r in ((9, 28), (14.6, -24)):
        B(m, (x - 2.8, 17.6, -10.6), (x + 2.8, 20.6, -9.8), ('leaf', '#4c9a3e'), (0, 0, r), (x, 19, -10))
    return m


def main():
    args = sys.argv[1:]
    prev = None
    if '--preview' in args:
        i = args.index('--preview')
        prev = Path(args[i + 1])
        prev.mkdir(parents=True, exist_ok=True)
        args = args[:i] + args[i + 2:]
    shapes = json.loads(S.OUT.read_text(encoding='utf-8'))
    langs, rows = {}, []
    for key, (f, fr, en, shape, light) in MODELS.items():
        langs[f'block.mmorpg.{key}'] = (fr, en)
        rows.append((key, shape, light))
        if args and key not in args:
            continue
        m = f()
        tex, _ = m.build([])
        data = L.to_bbmodel(m, tex, [])
        runtime, img = L.bbmodel_to_runtime(data)
        runtime['texture'] = f'mmorpg:textures/imported/props/{key}.png'
        (ROOT / 'bbmodels' / f'{key}.bbmodel').write_text(json.dumps(data, separators=(',', ':')), encoding='utf-8')
        (RES / f'bbmodels/props/{key}.json').write_text(json.dumps(runtime, separators=(',', ':')), encoding='utf-8')
        tex.save(RES / f'textures/imported/props/{key}.png', optimize=True)
        L.render(m, tex, -35, -14, 64).save(RES / f'textures/item/{key}.png')
        (RES / f'models/item/{key}.json').write_text(json.dumps({'parent': 'minecraft:item/generated', 'textures': {'layer0': f'mmorpg:item/{key}'}}, indent=2), encoding='utf-8')
        (RES / f'items/{key}.json').write_text(json.dumps({'model': {'type': 'minecraft:model', 'model': f'mmorpg:item/{key}'}}, indent=2), encoding='utf-8')
        (RES / f'blockstates/{key}.json').write_text(json.dumps({'variants': {f'facing={d}': {'model': 'mmorpg:block/coffre_donjon'} for d in ('north', 'east', 'south', 'west')}}, separators=(',', ':')), encoding='utf-8')
        loot = {'type': 'minecraft:block', 'pools': [{'rolls': 1, 'entries': [{'type': 'minecraft:item', 'name': f'mmorpg:{key}'}], 'conditions': [{'condition': 'minecraft:survives_explosion'}]}], 'random_sequence': f'mmorpg:blocks/{key}'}
        (ROOT / f'src/main/resources/data/mmorpg/loot_table/blocks/{key}.json').write_text(json.dumps(loot, separators=(',', ':')), encoding='utf-8')
        cells = S.model_cells(runtime, 1.0)
        shapes[key] = ';'.join(f'{x},{y},{z}:' + '|'.join(' '.join(S.fnum(v * S.STEP) for v in b) for b in bs) for (x, y, z), bs in cells.items())
        print(f'{key}: {len(m.boxes)} cubes, densite {m.density:.1f}, {len(cells)} cellules')
        if prev:
            for name, (yaw, pit) in {'a': (-35, -14), 'b': (35, -8)}.items():
                L.render(m, tex, yaw, pit).save(prev / f'{key}_{name}.png')
    S.OUT.write_text(json.dumps(shapes, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    D.lang_update(langs)
    out = ['package com.mmorpg.registry;', '', 'import java.util.List;', '',
           '/** Genere par tools/gen_enseignes.py : enseignes 3D du spawn (cle, forge, etable, banque, poste, auberge). */',
           'public final class DecorEnseigneList {', '    private DecorEnseigneList() {', '    }', '',
           '    public static final List<DecorCitadelList.Entry> ALL = List.of(']
    for i, (key, s, light) in enumerate(rows):
        out.append(f'            new DecorCitadelList.Entry("{key}", {", ".join(map(str, s))}, {light})' + (',' if i < len(rows) - 1 else ');'))
    out.append('}')
    (ROOT / 'src/main/java/com/mmorpg/registry/DecorEnseigneList.java').write_text('\n'.join(out) + '\n', encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
