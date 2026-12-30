# -*- coding: utf-8 -*-
"""Style des mobs du Galion des Brumes : un galion gobelin echoue dans une grotte marine noyee de brume. Bois de chene noir
gorge d'eau, cordages goudronnes, ferrures rouillees et bronze vert-de-gris, voiles en loques ; tout est couvert d'algues
et de balanes. Les noyes ont la chair gris-bleu gonflee d'eau, la brume luit d'un bleu-vert froid. Echelle 2 (32 texels
par bloc), rendus a ~0,55."""
import math
import entity_kit as ek
from entity_kit import pal, Mat, stamp, scratches, tatter, blotches

P_CHAIR = pal('#232c29', '#34423c', '#4a5c53', '#62776b', '#7e9485', '#9fb3a2', '#c3d2c1')       # noye : chair gris-bleu
P_RAYURE = pal('#0f1520', '#18222f', '#222f40', '#2e3d52', '#3d4e66')
P_BONNET = pal('#2b100e', '#461a15', '#62261c', '#7e3525', '#9a4a33', '#b4654a')                            # marine delavee
P_LIN = pal('#45463f', '#605f55', '#7e7c6c', '#9b9884', '#b6b39c', '#cfcbb3')                     # lin sale
P_ALGUE = pal('#0d1c12', '#16301b', '#204425', '#2b592d', '#3b7136', '#52893e')
P_BALANE = pal('#34342f', '#55554c', '#787768', '#9d9b8a', '#c2bfac', '#dedbc8')
P_BOIS = pal('#170f0a', '#23170f', '#312116', '#412d1e', '#533a27', '#674a32')                    # chene noir gorge d'eau
P_CORDE = pal('#261d13', '#3a2d1d', '#50412a', '#685538', '#816d47')
P_FER = pal('#121212', '#1e1c1b', '#2d2a27', '#403b36', '#57504a', '#726960')
P_ROUILLE = pal('#2a140c', '#4a2412', '#6e3818', '#8f5122', '#b06d33')
P_BRONZE = pal('#1b332d', '#294f44', '#3a6e5d', '#55907a', '#7cb39b', '#a8d6bf')
P_BRUME = pal('#24485a', '#3f7892', '#5fa8c8', '#96d2ea', '#d6f2fc')
P_CREUX = pal('#040607', '#0a0e10', '#131a1d')
P_OS = pal('#4f4838', '#6e6450', '#8f8468', '#b0a585', '#d1c7a6', '#ebe3c6')

C = {'k': P_CREUX[1], 'K': (3, 4, 5), 'B': P_BRUME[3], 'b': P_BRUME[2], 'o': P_OS[4], 'O': P_OS[2], 'a': P_ALGUE[4], 'A': P_ALGUE[2],
     'l': P_BALANE[4], 'L': P_BALANE[1], 'c': P_CHAIR[5], 'f': P_FER[4], 'r': P_ROUILLE[3], 'w': P_LIN[5], 'n': P_RAYURE[2]}
GLOW = 'Bb'


def algues(drip=4):
    """Algues : touffes sur le dessus, longues meches qui pendent du bord haut des flancs."""
    def d(f):
        r = f.rng
        if f.name == 'up':
            for _ in range(max(1, f.w * f.h // 6)):
                f.px(r.randrange(f.w), r.randrange(f.h), P_ALGUE[r.choice((2, 3, 4))])
            return
        if not f.side:
            return
        for x in range(f.w):
            if r.random() < 0.3:
                n = r.randint(1, min(f.h, drip))
                for y in range(n):
                    f.px(x, y, P_ALGUE[4 if y < n - 1 else 2])
    return d


def balanes(n=3):
    """Balanes : petites coquilles claires en grappes, trou sombre au centre."""
    def d(f):
        r = f.rng
        if f.w < 3 or f.h < 3:
            return
        for _ in range(max(1, n * f.w * f.h // 64)):
            cx, cy = r.randrange(1, f.w - 1), r.randrange(1, f.h - 1)
            for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
                f.px(cx + dx, cy + dy, P_BALANE[r.choice((3, 4))])
            f.px(cx, cy, P_BALANE[0])
    return d


def rayures(f):
    """Tricot de marin : rayures horizontales delavees (une ligne sur trois)."""
    if not f.side and f.name != 'up':
        return
    for y in range(f.h):
        if y % 4 == 1:
            for x in range(f.w):
                f.px(x, y, P_LIN[3] if (x + y) % 5 else P_LIN[2])


def mouille(f):
    """Reflets d'eau : petits traits clairs verticaux."""
    r = f.rng
    if not f.side:
        return
    for _ in range(max(1, f.w * f.h // 24)):
        x, y = r.randrange(f.w), r.randrange(f.h)
        f.px(x, y, P_BRUME[3])
        if y + 1 < f.h:
            f.px(x, y + 1, P_BRUME[2])


def veines_noye(f):
    """Chair de noye : veines violacees, plaques plus pales gonflees."""
    r = f.rng
    if not f.side or f.w < 3:
        return
    for _ in range(max(1, f.w // 4)):
        x, y = r.randrange(f.w), 0
        while y < f.h:
            f.px(x, y, (68, 62, 84))
            y += 1
            if r.random() < 0.45:
                x = max(0, min(f.w - 1, x + r.choice((-1, 1))))
    for _ in range(max(1, f.w * f.h // 20)):
        f.px(r.randrange(f.w), r.randrange(f.h), P_CHAIR[6])


def grain(f):
    """Bois gorge d'eau : veines, clous rouilles."""
    r = f.rng
    for x in range(f.w):
        if x % 3 == 0:
            for y in range(f.h):
                if r.random() < 0.6:
                    f.px(x, y, P_BOIS[1])
    if f.w * f.h > 20:
        f.px(r.randrange(f.w), r.randrange(f.h), P_ROUILLE[2])


def torsade(f):
    """Corde : torons en diagonale."""
    for y in range(f.h):
        for x in range(f.w):
            if (x + y) % 3 == 0:
                f.px(x, y, P_CORDE[1])


CHAIR = Mat(P_CHAIR, level=0.55, noise=0.14, scale=2.5, grad=0.3, up=0.2, down=-0.3, rim=0.12, decos=[veines_noye])
CHAIR_SOMBRE = Mat(P_CHAIR, level=0.4, noise=0.14, scale=2.0, grad=0.3, up=0.15, down=-0.3, rim=0.1, decos=[veines_noye, balanes(2)])
TRICOT = Mat(P_RAYURE, level=0.5, noise=0.18, scale=2.0, grad=0.3, up=0.15, rim=0.1, decos=[rayures, tatter(2, 7, 0.05), algues(3)])
LIN = Mat(P_LIN, level=0.45, noise=0.2, scale=2.0, grad=0.3, up=0.15, rim=0.1, decos=[tatter(2, 3, 0.04), algues(2)])
ALGUE = Mat(P_ALGUE, level=0.5, noise=0.35, scale=1.5, grad=0.35, up=0.2, rim=0.08, speck=0.05)
BALANE = Mat(P_BALANE, level=0.5, noise=0.3, scale=1.0, grad=0.3, up=0.2, rim=0.15, decos=[balanes(5)])
BOIS = Mat(P_BOIS, level=0.55, noise=0.25, scale=(1, 4), grad=0.3, up=0.15, rim=0.15, decos=[grain, algues(2)])
CORDE = Mat(P_CORDE, level=0.55, noise=0.2, scale=1.0, grad=0.25, up=0.15, rim=0.1, decos=[torsade])
FER = Mat(P_FER, level=0.5, noise=0.22, scale=2, grad=0.35, up=0.25, rim=0.22, speck=0.05, decos=[blotches(3, [P_ROUILLE[2], P_ROUILLE[3]], (1, 1))])
ROUILLE = Mat(P_ROUILLE, level=0.5, noise=0.35, scale=1.5, grad=0.3, speck=0.08)
BRONZE = Mat(P_BRONZE, level=0.55, noise=0.25, scale=1.5, grad=0.3, up=0.2, rim=0.18, speck=0.06)
OS = Mat(P_OS, level=0.6, noise=0.2, scale=1.5, grad=0.3, up=0.2, rim=0.12, speck=0.03)
CREUX = Mat(P_CREUX, level=0.5, noise=0.2, grad=0.0, up=0.0, down=0.0)
BRUME = Mat(P_BRUME, level=0.7, noise=0.15, scale=1.0, grad=0.2, glow=True)
BONNET = Mat(P_BONNET, level=0.5, noise=0.2, scale=1.5, grad=0.3, up=0.2, rim=0.1, decos=[rayures, mouille])

# ---------------------------------------------------------------------------------------------- Crabesque
P_CARAPACE = pal('#2a0d08', '#4a170c', '#6e2512', '#93391b', '#b45228', '#cf713b', '#e69a5e')
P_PATTE = pal('#3b130b', '#5f2112', '#86331a', '#a84a25', '#c66a39', '#dd9460')
P_NACRE = pal('#5a4c44', '#7f6e62', '#a6978a', '#c9bdb0', '#e5ddd2', '#f7f2ea')
P_TONNEAU = pal('#1a110b', '#2a1b11', '#3c2717', '#51361f', '#684629', '#7f5833')


def taches(f):
    """Carapace : petites taches sombres et granulations claires."""
    r = f.rng
    for _ in range(max(1, f.w * f.h // 14)):
        f.px(r.randrange(f.w), r.randrange(f.h), P_CARAPACE[1] if r.random() < 0.6 else P_CARAPACE[6])


def douelles(f):
    """Tonneau : douelles (lignes sombres verticales tous les 3 texels), noeuds du bois."""
    r = f.rng
    if f.name in ('up', 'down'):
        for y in range(f.h):
            if y % 3 == 0:
                for x in range(f.w):
                    f.px(x, y, P_TONNEAU[0])
        return
    for x in range(f.w):
        if x % 3 == 0:
            for y in range(f.h):
                f.px(x, y, P_TONNEAU[0])
    for _ in range(max(1, f.w * f.h // 90)):
        f.px(r.randrange(f.w), r.randrange(f.h), P_TONNEAU[1])


def crane_peint(f):
    """Tete de mort a la chaux sur le fond du tonneau (poudre !)."""
    if f.name != 'south' or f.w < 9 or f.h < 9:
        return
    cx, cy = f.w // 2, f.h // 2
    rows = ['.ooooo.', 'ooooooo', 'okoooko', 'okoooko', 'ooo.ooo', '.ooooo.', '.o.o.o.']
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == 'o':
                f.px(cx - 3 + i, cy - 3 + j, P_NACRE[4])
            elif ch == 'k':
                f.px(cx - 3 + i, cy - 3 + j, P_TONNEAU[0])


CARAPACE = Mat(P_CARAPACE, level=0.55, noise=0.2, scale=1.5, grad=0.35, up=0.25, down=-0.35, rim=0.18, speck=0.04, decos=[taches, balanes(1)])
PATTE = Mat(P_PATTE, level=0.55, noise=0.18, scale=1.0, grad=0.35, up=0.25, rim=0.2, decos=[taches])
NACRE = Mat(P_NACRE, level=0.55, noise=0.15, scale=1.5, grad=0.3, up=0.2, rim=0.1)
TONNEAU = Mat(P_TONNEAU, level=0.55, noise=0.2, scale=(1, 4), grad=0.3, up=0.15, rim=0.15, decos=[douelles, algues(3)])
TONNEAU_FOND = Mat(P_TONNEAU, level=0.5, noise=0.2, scale=(1, 4), grad=0.2, up=0.1, rim=0.15, decos=[douelles, crane_peint])

# ---------------------------------------------------------------------------------------------- Mortier
P_SPECTRE = pal('#14262f', '#1f3a47', '#2f5465', '#447485', '#6297a6', '#8cbcc8', '#c0e2ea')
P_CUIR = pal('#1d130c', '#2e1f14', '#43301f', '#5a422c', '#73573a', '#8c6d4b')
P_FEU = pal('#5a1d06', '#a3410e', '#e07a1e', '#ffb347', '#ffe39a')


def spectre(f):
    """Chair de spectre : marbrures plus claires qui ondulent, comme de la brume prise dans la peau."""
    r = f.rng
    for _ in range(max(1, f.w // 3)):
        x, y = r.randrange(f.w), r.randrange(f.h)
        for k in range(r.randint(2, 5)):
            f.px(x, min(f.h - 1, y + k), P_SPECTRE[5])
            x = max(0, min(f.w - 1, x + r.choice((-1, 0, 1))))


def suie(f):
    """Suie de poudre : taches noires."""
    r = f.rng
    for _ in range(max(1, f.w * f.h // 16)):
        f.px(r.randrange(f.w), r.randrange(f.h), (24, 20, 18))


def filets_brume(f):
    """Brume : filets plus clairs qui descendent."""
    r = f.rng
    for x in range(f.w):
        if r.random() < 0.4:
            for y in range(r.randrange(f.h)):
                f.px(x, y, P_BRUME[4])


SPECTRE = Mat(P_SPECTRE, level=0.55, noise=0.15, scale=2.0, grad=0.3, up=0.2, down=-0.25, rim=0.15, decos=[spectre])
CUIR = Mat(P_CUIR, level=0.5, noise=0.2, scale=1.5, grad=0.3, up=0.15, rim=0.1, decos=[suie, tatter(2, 4, 0.04)])
BRONZE_SUIE = Mat(P_BRONZE, level=0.5, noise=0.25, scale=1.5, grad=0.3, up=0.2, rim=0.2, speck=0.06, decos=[suie])
FEU = Mat(P_FEU, level=0.7, noise=0.25, scale=1.0, grad=0.3, glow=True)
BRUME_FILETS = Mat(P_BRUME, level=0.45, noise=0.25, scale=1.5, grad=0.5, glow=True, decos=[filets_brume])

# ---------------------------------------------------------------------------------------------- Goelande
P_PLUME = pal('#3d4c55', '#5f7280', '#8a9ea9', '#b5c7cf', '#d6e3e8', '#eef6f8')                   # blanc de goeland, bleui
P_MANTEAU = pal('#1c2830', '#2a3943', '#3c4e5a', '#536875', '#6f8591', '#90a6b0')                 # manteau gris ardoise
P_POINTE = pal('#07090b', '#0e1317', '#161d22', '#222b31', '#33404a')                               # bout des primaires
P_BEC = pal('#4a3a12', '#7a6020', '#a8862e', '#c9a843', '#e0c868', '#f0e2a0')
P_PALME = pal('#3c2422', '#5e3833', '#835048', '#a66a5c', '#c58a78')


def plumetis(f):
    """Plumage : rangees de petites plumes qui se recouvrent (liseres plus sombres en arc tous les 3 texels), quelques
    plumes ebouriffees qui s'effilochent en brume luisante."""
    r = f.rng
    for y in range(1, f.h, 3):
        off = (y // 3) % 2 * 2
        for x in range(off, f.w, 4):
            f.px(x, y, P_PLUME[2])
            if x + 1 < f.w:
                f.px(x + 1, min(f.h - 1, y + 1), P_PLUME[2])
    for _ in range(max(1, f.w * f.h // 70)):
        f.px(r.randrange(f.w), r.randrange(f.h), P_BRUME[3], glow=True)


def manteau_plumes(f):
    """Manteau : ecailles de plumes grises, liseres clairs."""
    for y in range(1, f.h, 3):
        off = (y // 3) % 2 * 2
        for x in range(off, f.w, 4):
            f.px(x, y, P_MANTEAU[5])


def aile_goeland(shape, mirror_at=(49.0, 3.5), prim=31.0):
    """Aile de goeland (plaque d'un texel) : contour shape(|x|, z) -> (dedans, bord, bord de fuite). Dessus : manteau gris
    en rangees de couvertures, grandes plumes separees par un trait sombre, bord de fuite blanc ; dessous blanc ; primaires
    noires a miroir blanc. Spectre : le bout des plumes s'effiloche en brume luisante, quelques trous dans le vexille.
    Tranches transparentes."""
    def d(f):
        if f.side:
            for y in range(f.h):
                for x in range(f.w):
                    f.clear(x, y)
            return
        top = f.name == 'up'
        for j in range(f.h):
            for i in range(f.w):
                x, _, z = f.world(i, j)
                ax = abs(x)
                inside, edge, trail = shape(ax, z)
                if not inside:
                    f.clear(i, j)
                    continue
                rn = f.rng.random()
                w = 3.0 if ax < prim else 3.5
                u = ((ax - 5) / w) if ax < prim else ((ax - prim) / w)
                fi, fr = int(u), u % 1.0
                tone = (fi * 7 + 3) % 3 - 1                                  # chaque grande plume a sa nuance
                seam = fr < 0.16 and trail < 7
                tip = ax > 39 - (z - 2) * 0.4
                if tip:
                    col = P_POINTE[3] if seam else P_POINTE[1 + (tone > 0)]
                    if math.hypot(ax - mirror_at[0], (z - mirror_at[1]) * 1.3) < 1.9:
                        col = P_PLUME[5]
                    elif trail < 1.6 and not top:
                        col = P_POINTE[4]
                elif top:
                    if trail < 2.2:
                        col = P_PLUME[4] if trail > 1.0 else P_PLUME[5]
                    elif trail < 7:
                        col = P_MANTEAU[1] if seam else P_MANTEAU[3 + (tone > 0)]
                    else:
                        band = ((z + 8) / 3.0) % 1.0
                        col = P_MANTEAU[5] if band < 0.22 else P_MANTEAU[3]
                    if edge < 1.0 and trail > 2:
                        col = P_PLUME[4]
                else:
                    col = P_PLUME[2] if seam else P_PLUME[4 + (tone > 0)]
                    if edge < 1.0 and trail > 2:
                        col = P_PLUME[5]
                if rn < 0.06 and not tip:
                    col = tuple(max(0, c - 14) for c in col)
                f.px(i, j, col)
                if trail < 1.5 and rn < 0.25:
                    f.px(i, j, P_BRUME[3 + (rn < 0.08)], glow=True)
                elif trail < 4.5 and 12 < ax < 44 and rn > 0.988:
                    f.clear(i, j)
    return d


PLUME = Mat(P_PLUME, level=0.62, noise=0.12, scale=2.0, grad=0.3, up=0.2, down=-0.25, rim=0.1, decos=[plumetis])
MANTEAU = Mat(P_MANTEAU, level=0.55, noise=0.14, scale=2.0, grad=0.3, up=0.2, rim=0.12, decos=[manteau_plumes])
POINTE = Mat(P_POINTE, level=0.5, noise=0.15, scale=1.5, grad=0.3, up=0.2, rim=0.15)
BEC = Mat(P_BEC, level=0.6, noise=0.12, scale=1.0, grad=0.35, up=0.25, rim=0.15)
PALME = Mat(P_PALME, level=0.55, noise=0.15, scale=1.0, grad=0.3, up=0.2, rim=0.12)

# ---------------------------------------------------------------------------------------------- Brumelin
P_LINCEUL = pal('#1d2529', '#2c373c', '#3f4d53', '#56666c', '#708187', '#8e9fa4', '#b4c3c6')     # toile a voile delavee, bleuie


def plis(f):
    """Linceul : grands plis verticaux de toile (bandes claires et sombres qui ondulent), une couture, quelques taches de
    sel ; un rare fil de brume luisant qui s'echappe d'un trou."""
    r = f.rng
    if f.side:
        ph = r.uniform(0, 6.28)
        for x in range(f.w):
            v = math.sin(x * 0.85 + ph) + 0.5 * math.sin(x * 2.1 + ph * 2)
            for y in range(f.h):
                w = v + 0.25 * math.sin(y * 0.5 + x)
                if w > 0.9:
                    f.px(x, y, P_LINCEUL[4])
                elif w < -0.9:
                    f.px(x, y, P_LINCEUL[1])
        if f.w > 6:
            cx = f.w // 2 + r.randint(-2, 2)
            for y in range(0, f.h, 2):
                f.px(cx, y, P_LINCEUL[2])
    for _ in range(max(1, f.w * f.h // 70)):
        f.px(r.randrange(f.w), r.randrange(f.h), P_LINCEUL[5])
    if r.random() < 0.5:
        f.px(r.randrange(f.w), r.randrange(f.h), P_BRUME[3], glow=True)


def ourlet_brume(f):
    """Bas du linceul : la toile se defait en brume (texels du bas de plus en plus clairs et luisants)."""
    if not f.side:
        return
    r = f.rng
    for x in range(f.w):
        n = r.randint(1, max(1, f.h // 3))
        for k in range(n):
            if r.random() < 0.6:
                f.px(x, f.h - 1 - k, P_BRUME[2 + (k == 0)], glow=True)


LINCEUL = Mat(P_LINCEUL, level=0.5, noise=0.09, scale=(2, 4), grad=0.35, up=0.2, down=-0.3, rim=0.1, decos=[plis, tatter(3, 5, 0.05)])
LINCEUL_BAS = Mat(P_LINCEUL, level=0.45, noise=0.1, scale=(2, 4), grad=0.35, up=0.15, rim=0.1, decos=[plis, ourlet_brume, tatter(5, 9, 0.08)])
CAPUCHE = Mat(P_LINCEUL, level=0.5, noise=0.08, scale=(2, 3), grad=0.4, up=0.25, down=-0.4, rim=0.12, decos=[plis, tatter(2, 3, 0.03)])
