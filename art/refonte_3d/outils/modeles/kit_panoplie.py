#!/usr/bin/env python3
"""Panoplies d'armure reelles (objets ItemDefs.SETS), version detaillee : un modele Blockbench par set, decoupe en quatre pieces.

Chaque cube appartient a une piece (casque 'head', plastron 'chest', jambieres 'legs', bottes 'feet') : p.slot avant de poser les cubes.
construire_panoplies.py ecrit un modele par piece (bbmodels/armor_sets/<set>_<piece>.json) et une texture commune (textures/imported/armor_sets/<set>.png).
Squelette du joueur (voir kit_armure_skin) : +x = cote droit du joueur, face vers -z, casque a 1 unite de la peau, le reste a 0,5 ou plus.
Repartition des pieces (comme le jeu de base) : casque = os de la tete ; plastron = torse, cape, tabard et bras ;
jambieres = ceinture, tassettes et jambe au-dessus du tibia ; bottes = tibia et pied."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from aeloria3d import Project
from kit_armure_skin import squelette
from materiaux import RAMPS, stamp

PIECES = ('head', 'chest', 'legs', 'feet')


class Panoplie(Project):
    def __init__(self, name, seed, description=''):
        super().__init__(name, density=4, kind='armor_sets', seed=seed, description=description)
        self.meta['y_corps'] = (0, 33)
        self.meta['pieces'] = {}
        self.slot = None
        squelette(self)

    def cube(self, bone, name, frm, to, mat, rot=None, pivot=None, hide=None, **opts):
        if self.slot not in PIECES:
            raise ValueError(f'{self.name}/{name} : piece inconnue ({self.slot})')
        if isinstance(mat, tuple) and isinstance(mat[-1], dict):         # reglages de la matiere (liseret...) : le cube peut les surcharger
            opts = {**mat[-1], **opts}
            mat = mat[:-1]
        c = super().cube(bone, name, frm, to, mat, rot, pivot, hide, **opts)
        self.meta['pieces'][name] = self.slot
        return c

    def cull(self):
        """Faces cachees retirees piece par piece : une piece portee seule ne doit pas avoir de trou."""
        tous, total = self.cubes, 0
        for piece in PIECES:
            self.cubes = [c for c in tous if self.meta['pieces'][c.name] == piece]
            if self.cubes:
                super().cull()
                total += self.culled
        self.cubes = tous
        self.culled = total

    def embleme(self, cube, face, rows, pal, cx, cy):
        """Decalque centre sur (cx, cy) : x (ou z sur les cotes) et y du centre du motif, en unites du modele."""
        w, h = max(len(r) for r in rows) / self.density, len(rows) / self.density
        along = {'north': cx + w / 2, 'south': cx - w / 2, 'east': cx + w / 2, 'west': cx - w / 2}[face]
        self.decal(cube, face, stamp(rows, pal, along, cy + h / 2))


# ------------------------------------------------------------------ palettes de decalques
def hexa(c):
    return '#%02x%02x%02x' % tuple(int(v) for v in c[:3])


def palette(metal='or', accent='rouge', lueur=None, fond=None):
    """1-6 : rampe du metal (sombre -> clair) ; r R : accent sombre / clair ; l L : lueur ; f F : fond ; k noir ; w blanc."""
    m = RAMPS[metal]
    pal = {str(i + 1): hexa(m[min(i, len(m) - 1)]) for i in range(6)}
    a = RAMPS[accent]
    pal.update({'r': hexa(a[1]), 'R': hexa(a[3]), 'k': '#0c0a0e', 'w': '#f4f1e8'})
    l = RAMPS[lueur or metal]
    pal.update({'l': hexa(l[-3]), 'L': hexa(l[-1])})
    f = RAMPS[fond or accent]
    pal.update({'f': hexa(f[1]), 'F': hexa(f[2])})
    return pal


# ------------------------------------------------------------------ motifs (1 caractere = 1 texel)
def grille(w, h):
    return [['.'] * w for _ in range(h)]


def texte(g):
    return [''.join(r) for r in g]


def ecu(w, h, bord='2', fond='R', charge=None, cc='5'):
    """Ecu (bouclier en amande) : bord metal, champ colore, charge centree (motif) en cc."""
    g = grille(w, h)
    cx = (w - 1) / 2
    for y in range(h):
        t = y / (h - 1)
        hw = w / 2 if t < .55 else w / 2 * math.sqrt(max(0, 1 - ((t - .55) / .45) ** 2))
        for x in range(w):
            d = abs(x - cx)
            if d <= hw - .5:
                g[y][x] = bord if (d > hw - 1.5 or y == 0 or (t >= .55 and d > hw - 1.7)) else fond
    if charge:
        ch = len(charge)
        cw = max(len(r) for r in charge)
        x0, y0 = (w - cw) // 2, max(2, (h - ch) // 2 - 1)
        for j, r in enumerate(charge):
            for i, c in enumerate(r):
                if c != '.' and 0 <= y0 + j < h and 0 <= x0 + i < w and g[y0 + j][x0 + i] != '.':
                    g[y0 + j][x0 + i] = cc if c == '#' else c
    return texte(g)


def croix(n, epais=2, patee=True, c='5', bord=None):
    """Croix (patee : branches evasees vers l'exterieur)."""
    g = grille(n, n)
    m = (n - 1) / 2
    for y in range(n):
        for x in range(n):
            dx, dy = abs(x - m), abs(y - m)
            lx = epais / 2 + (max(0, dy - epais) / max(1, m - epais) * epais * .75 if patee else 0)
            ly = epais / 2 + (max(0, dx - epais) / max(1, m - epais) * epais * .75 if patee else 0)
            if dx <= lx - .01 or dy <= ly - .01:
                g[y][x] = c
    if bord:
        out = grille(n, n)
        for y in range(n):
            for x in range(n):
                if g[y][x] != '.':
                    edge = any(not (0 <= x + a < n and 0 <= y + b < n) or g[y + b][x + a] == '.' for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                    out[y][x] = bord if edge else c
        g = out
    return texte(g)


def etoile(n, branches=8, creux=.42, c='5', coeur='L'):
    """Etoile a n branches, coeur clair."""
    g = grille(n, n)
    m = (n - 1) / 2
    R = n / 2 - .2
    for y in range(n):
        for x in range(n):
            dx, dy = x - m, y - m
            d = math.hypot(dx, dy)
            a = (math.atan2(dy, dx) - math.pi / 2) % (2 * math.pi / branches) / (2 * math.pi / branches)
            r = R * (creux + (1 - creux) * abs(1 - 2 * a) ** 1.4)
            if d <= r:
                g[y][x] = coeur if d < R * .22 else c
    return texte(g)


TOUR = ['##.##.##.##', '###########', '.#########.', '.#########.', '.####o####.', '.####o####.', '.#########.',
        '.#########.', '.###ooo###.', '.##ooooo##.', '.##ooooo##.', '.##ooooo##.', '###########']


def tour(c='5', o='k'):
    """Tour crenelee 11 x 13, porte et meurtriere sombres."""
    return [r.replace('#', c).replace('o', o) for r in TOUR]


LYS = ['.....#.....', '....###....', '....###....', '.#..###..#.', '##..###..##', '##.#####.##', '.#########.', '..#######..',
       '###########', '..#.###.#..', '.##.###.##.', '.#...#...#.', '...........']


def lys(c='5'):
    return [r.replace('#', c) for r in LYS]


FLAMME = ['....#....', '...##....', '...###...', '..####.#.', '.##oo#.#.', '.#oooo#..', '##ooLoo#.', '##ooLLo##', '.#oLLLo#.', '..#LLL#..', '...###...']


def flamme(c='3', o='5'):
    return [r.replace('#', c).replace('o', o) for r in FLAMME]


def anneau(w, h, r_ext, r_int):
    """Masque d'anneau (aureole) : '#' entre deux rayons, en fraction de la demi-largeur."""
    g = grille(w, h)
    cx, cy = (w - 1) / 2, (h - 1) / 2
    for y in range(h):
        for x in range(w):
            d = math.hypot((x - cx) / (w / 2), (y - cy) / (h / 2))
            if r_int <= d <= r_ext:
                g[y][x] = '#'
    return texte(g)


def rayons_aureole(w, h, r_int, n=12):
    """Aureole rayonnante : anneau epais et n rayons pointus, alternes longs et courts, le premier vers le haut."""
    g = grille(w, h)
    cx, cy = (w - 1) / 2, (h - 1) / 2
    r0 = r_int + .2
    for y in range(h):
        for x in range(w):
            dx, dy = (x - cx) / (w / 2), (cy - y) / (h / 2)
            d = math.hypot(dx, dy)
            if r_int <= d <= r0:
                g[y][x] = '#'
                continue
            a = math.atan2(dx, dy)
            for i in range(n):
                th = 2 * math.pi * i / n
                L = 1 if i % 2 == 0 else .82
                da = abs((a - th + math.pi) % (2 * math.pi) - math.pi)
                if r0 < d <= L and da < (math.pi / n) * .7 * (1 - (d - r0) / (L - r0)):
                    g[y][x] = '#'
    return texte(g)


def fentes(w, h, rangs, x0, x1, c='k', pas=1):
    """Fentes horizontales (respirations, grilles) : rangs = indices de ligne."""
    g = grille(w, h)
    for y in rangs:
        for x in range(x0, x1, pas):
            g[y][x] = c
    return texte(g)


def trous(w, h, pas=3, c='k', marge=1):
    g = grille(w, h)
    for y in range(marge, h - marge, pas):
        for x in range(marge + (y // pas) % 2, w - marge, pas):
            g[y][x] = c
    return texte(g)


def superpose(*couches):
    """Superpose des motifs de meme taille (le dernier gagne)."""
    h = max(len(c) for c in couches)
    w = max(max(len(r) for r in c) for c in couches)
    g = grille(w, h)
    for c in couches:
        for y, r in enumerate(c):
            for x, ch in enumerate(r):
                if ch != '.':
                    g[y][x] = ch
    return texte(g)


def cadre(rows, c='2'):
    """Entoure un motif d'un liseret d'un texel."""
    h, w = len(rows), max(len(r) for r in rows)
    g = grille(w + 2, h + 2)
    for y in range(h + 2):
        for x in range(w + 2):
            if x in (0, w + 1) or y in (0, h + 1):
                g[y][x] = c
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != '.':
                g[y + 1][x + 1] = ch
    return texte(g)


def runes(w, h, c='l', graine=3):
    """Rangee de runes anguleuses (traits verticaux, diagonales, crochets)."""
    import random
    rnd = random.Random(graine)
    g = grille(w, h)
    x = 1
    while x + 3 <= w:
        g_ = rnd.randrange(5)
        for y in range(1, h - 1):
            g[y][x] = c
        if g_ == 0:
            g[1][x + 1] = g[2][x + 2] = c
        elif g_ == 1:
            g[h // 2][x + 1] = g[h // 2 - 1][x + 2] = c
        elif g_ == 2:
            g[1][x + 1] = g[h - 2][x + 1] = c
        elif g_ == 3:
            g[h // 2][x + 1] = g[h // 2 + 1][x + 2] = g[h // 2 - 1][x + 2] = c
        else:
            g[2][x + 1] = g[3][x + 2] = g[4 if h > 5 else 3][x + 1] = c
        x += 4
    return texte(g)
