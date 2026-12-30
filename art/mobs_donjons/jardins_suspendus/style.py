# -*- coding: utf-8 -*-
"""Style des mobs des Jardins Suspendus : serres royales et terrasses de marbre rendues aux ronces, sous un ciel de fin
d'apres-midi. Haies de buis taillees vert profond aux feuilles serrees, fleurs d'azalee roses, terre cuite des jarres et
des pots, bois de treille pale, marbre blanc veine, bronze vert-de-gris des fontaines, eau turquoise, roses rouges.
Lueurs : ambre chaud (yeux, coeurs de fleurs) et turquoise (eau)."""
import math

import entity_kit as ek
from entity_kit import pal, Mat, stamp, tatter, blotches, cracks, only

P_BUIS = pal('#08140a', '#102310', '#183418', '#22481f', '#2f5e27', '#3f7631', '#55903d', '#73ab4f')   # haie taillee
P_TERRE_CUITE = pal('#2a120a', '#47200f', '#673116', '#87441e', '#a75a29', '#c27438', '#d9935a')
P_TREILLE = pal('#2c2418', '#4a3d2a', '#6b5a3e', '#8d7a56', '#ad9a72', '#cbb98f')                     # bois de treille
P_MARBRE = pal('#5c5a58', '#807d7a', '#a6a29d', '#c9c5be', '#e2ded6', '#f4f1ea')
P_ROSE = pal('#2a0710', '#4f0c1c', '#7a1428', '#a51f36', '#cf3448', '#ec6070', '#ff9aa4')
P_AZALEE = pal('#4a1a3a', '#7a2c5e', '#a8457f', '#cf6aa0', '#eb98c0', '#ffc8e0')
P_TERREAU = pal('#0e0805', '#1b110a', '#2a1b10', '#3b2817')
P_AMBRE = pal('#3a1a02', '#6e3606', '#a8580c', '#e08a1c', '#ffc04a', '#ffe8a0')
P_CREUX = pal('#030603', '#070d07', '#0d170c')

C = {'k': P_CREUX[1], 'K': (2, 3, 2), 'A': P_AMBRE[5], 'a': P_AMBRE[4], 'o': P_AMBRE[3], 'r': P_ROSE[4], 'R': P_ROSE[2]}
GLOW = 'Aao'


def feuilles(n=1.0, flowers=0.0):
    """Feuillage de buis : petites feuilles claires (2 texels, en biais) sur fond sombre, ombres serrees entre elles,
    quelques fleurs d'azalee. Dessus plus lumineux (taille fraiche), dessous tres sombre."""
    def d(f):
        r = f.rng
        if f.name == 'down':
            for _ in range(int(f.w * f.h * 0.15)):
                f.px(r.randrange(f.w), r.randrange(f.h), P_BUIS[r.choice((0, 0, 1))])
            return
        hi = (4, 5, 6, 7) if f.name == 'up' else (3, 4, 5, 6)
        for _ in range(int(f.w * f.h * 0.22 * n)):
            x, y = r.randrange(f.w), r.randrange(f.h)
            c = P_BUIS[r.choice(hi)]
            f.px(x, y, c)
            dx, dy = r.choice(((1, 0), (0, 1), (1, 1), (-1, 1)))
            f.px(x + dx, y + dy, P_BUIS[max(0, P_BUIS.index(c) - 1) if c in P_BUIS else 3])
            if r.random() < 0.5:
                f.px(x - dx, y + 1, P_BUIS[1])
        for _ in range(int(f.w * f.h * 0.05)):
            f.px(r.randrange(f.w), r.randrange(f.h), P_BUIS[0])
        for _ in range(int(f.w * f.h * flowers / 30 + r.random() * flowers)):
            x, y = r.randrange(f.w), r.randrange(f.h)
            for ddx, ddy in ((0, 0), (1, 0), (0, 1)):
                f.px(x + ddx, y + ddy, P_AZALEE[r.choice((2, 3, 4))])
            f.px(x, y, P_AZALEE[5])
    return d


def bandeau_jarre(f):
    """Jarre de terre cuite : bandes horizontales (levre claire en haut, frise de petits chevrons), coulures de mousse."""
    r = f.rng
    if not f.side:
        return
    for x in range(f.w):
        f.px(x, 0, P_TERRE_CUITE[6])
        if f.h > 3:
            f.px(x, 1, P_TERRE_CUITE[5])
            yy = f.h // 2
            f.px(x, yy + (1 if (x // 2) % 2 else 0), P_TERRE_CUITE[2])
    for _ in range(max(1, f.w // 5)):
        x = r.randrange(f.w)
        for y in range(r.randint(1, max(1, f.h // 2))):
            f.px(x, y, P_BUIS[r.choice((2, 3))])


def fibres_treille(f):
    """Bois de treille : fil vertical, noeuds sombres, liens d'osier."""
    r = f.rng
    if f.side:
        for x in range(f.w):
            if r.random() < 0.3:
                for y in range(f.h):
                    if r.random() < 0.7:
                        f.px(x, y, P_TREILLE[r.choice((2, 3))])
        if f.h > 4 and r.random() < 0.6:
            y = r.randrange(f.h)
            for x in range(f.w):
                f.px(x, y, P_TREILLE[1])


def visage_haie(f):
    """Creux d'ombre au fond du feuillage et deux yeux d'ambre."""
    if f.name != 'north':
        return
    cx, cy = f.w / 2 - 0.5, f.h / 2
    for y in range(f.h):
        for x in range(f.w):
            q = ((x - cx) / (f.w / 2)) ** 2 + ((y - cy) / (f.h / 2 + 0.5)) ** 2
            if q < 0.95:
                f.px(x, y, P_CREUX[1] if q < 0.6 else P_BUIS[0])
    ex = int(cx)
    for dx in (-2, 2):
        x = ex + dx + (1 if dx > 0 else 0)
        f.px(x, int(cy) - 1, P_AMBRE[5], glow=True)
        f.px(x, int(cy), P_AMBRE[4], glow=True)
        f.px(x + (-1 if dx < 0 else 1) * 0, int(cy) + 1, P_AMBRE[2], glow=True)


def petales_rose(f):
    """Rose : spirale de petales, coeur sombre."""
    r = f.rng
    for y in range(f.h):
        for x in range(f.w):
            f.px(x, y, P_ROSE[r.choice((3, 4, 4, 5))])
    if f.name == 'up' and f.w >= 2:
        f.px(f.w // 2, f.h // 2, P_ROSE[1])
        f.px(f.w // 2 - 1, f.h // 2, P_ROSE[6])


HAIE = Mat(P_BUIS, level=0.42, noise=0.25, scale=2, grad=0.25, up=0.18, down=-0.35, rim=0.08, decos=[feuilles(1.0, 0.0)])
HAIE_FLEURIE = Mat(P_BUIS, level=0.45, noise=0.25, scale=2, grad=0.25, up=0.18, down=-0.35, rim=0.08, decos=[feuilles(1.0, 0.45)])
TETE_HAIE = Mat(P_BUIS, level=0.45, noise=0.2, scale=2, grad=0.2, up=0.2, down=-0.35, rim=0.08, decos=[feuilles(1.0, 0.3), visage_haie])
TERRE_CUITE = Mat(P_TERRE_CUITE, level=0.5, noise=0.2, scale=2, grad=0.3, up=0.1, down=-0.3, rim=0.12, decos=[bandeau_jarre, cracks((P_TERRE_CUITE[1], P_TERRE_CUITE[2]), 1, (2, 4), glow=False, side_only=True)])
TERREAU = Mat(P_TERREAU, level=0.5, noise=0.4, scale=1, grad=0.0)
TREILLE = Mat(P_TREILLE, level=0.55, noise=0.2, scale=(1, 3), grad=0.2, up=0.15, rim=0.15, decos=[fibres_treille])
ROSE = Mat(P_ROSE, level=0.6, noise=0.2, scale=1, grad=0.2, decos=[petales_rose])
FER = Mat(pal('#141618', '#262a2e', '#3c4248', '#58606a', '#7c8692', '#a8b2bc'), level=0.5, noise=0.2, scale=2, grad=0.3, up=0.2, rim=0.2,
          decos=[blotches(3, (pal('#4a2a14')[0], pal('#6e3c1a')[0]), (1, 1))])
LAME = Mat(pal('#3c4248', '#58606a', '#7c8692', '#a8b2bc', '#d2dae2', '#f0f6fa'), level=0.6, noise=0.12, scale=2, grad=0.35, up=0.3, rim=0.25,
           decos=[blotches(2, (pal('#6e3c1a')[0], pal('#8a5024')[0]), (1, 1))])


# ---------------------------------------------------------------------------------------------- Ronceline (dryade de ronces)
P_ECORCE = pal('#1c1612', '#2e251e', '#463a2f', '#5f5142', '#7a6a57', '#978670', '#b3a38a')       # ecorce lisse gris-brun
P_RONCE = pal('#160608', '#2a0c10', '#43161a', '#5c2424', '#743a2c', '#8a5236', '#5c6a2a')        # tige rouge sombre, reflet vert
P_FEUILLE = pal('#0c1a08', '#16300e', '#234a16', '#33661f', '#468529', '#5fa436', '#82c24c')
P_MURE = pal('#08040c', '#160a20', '#281238', '#3e1c52', '#5a2c70', '#8a5aa0')
P_FLEUR = pal('#8a7f86', '#b3a8ad', '#d6cdd0', '#efe8ea', '#fffafa')
P_SEVE = pal('#1a3a06', '#3a7010', '#62a81c', '#9ad83a', '#d0ff7a')


def epines(n=1.0):
    """Epines de ronce : petits crocs clairs (2 texels) qui pointent vers le haut, base sombre."""
    def d(f):
        r = f.rng
        if not f.side:
            return
        for _ in range(int(f.w * f.h * 0.12 * n + r.random())):
            x, y = r.randrange(f.w), r.randrange(f.h)
            f.px(x, y, P_RONCE[1])
            f.px(x, y - 1, P_FLEUR[1])
    return d


def ecorce_lisse(f):
    """Ecorce de dryade : stries verticales fines, lenticelles claires, plaques de mousse."""
    r = f.rng
    if f.side:
        for x in range(f.w):
            if r.random() < 0.25:
                for y in range(f.h):
                    if r.random() < 0.6:
                        f.px(x, y, P_ECORCE[r.choice((1, 2))])
        for _ in range(max(1, f.w * f.h // 18)):
            x, y = r.randrange(f.w), r.randrange(f.h)
            f.px(x, y, P_ECORCE[6])
            f.px(x + 1, y, P_ECORCE[5])
    for _ in range(int(f.w * f.h / 60 + r.random() * 0.8)):
        cx, cy = r.randrange(f.w), r.randrange(f.h)
        for y in range(cy - 1, cy + 2):
            for x in range(cx - 1, cx + 2):
                if r.random() < 0.7:
                    f.px(x, y, P_FEUILLE[r.choice((2, 3, 4))])


def visage_dryade(f):
    """Visage de dryade : ecorce claire, arcades sombres, yeux d'ambre, bouche fine."""
    if f.name != 'north':
        return
    cx = f.w // 2
    for dx in (-2, 1):
        f.px(cx + dx, 2, P_ECORCE[1])
        f.px(cx + dx + 1, 2, P_ECORCE[1])
        f.px(cx + dx, 3, P_AMBRE[5], glow=True)
        f.px(cx + dx + 1, 3, P_AMBRE[4], glow=True)
    f.px(cx - 1, f.h - 2, P_ECORCE[1])
    f.px(cx, f.h - 2, P_ECORCE[1])
    for y in range(4, f.h - 2):
        f.px(cx - 3 if cx >= 3 else 0, y, P_ECORCE[2])


def nervures(f):
    """Feuilles de ronce : nervure centrale claire, bords dentes sombres."""
    r = f.rng
    for x in range(f.w):
        f.px(x, f.h // 2, P_FEUILLE[5])
    for y in range(f.h):
        if r.random() < 0.5:
            f.px(0, y, P_FEUILLE[1])
        if r.random() < 0.5:
            f.px(f.w - 1, y, P_FEUILLE[1])


def drupes(f):
    """Mure : drupeoles brillantes (reflet clair dans chaque grain)."""
    for y in range(f.h):
        for x in range(f.w):
            f.px(x, y, P_MURE[3 if (x + y) % 2 else 2])
    f.px(0, 0, P_MURE[5])


ECORCE = Mat(P_ECORCE, level=0.55, noise=0.2, scale=(1, 3), grad=0.25, up=0.15, down=-0.3, rim=0.12, decos=[ecorce_lisse])
VISAGE_DRYADE = Mat(P_ECORCE, level=0.68, noise=0.1, scale=2, grad=0.15, up=0.1, down=-0.3, rim=0.1, decos=[visage_dryade])
RONCE = Mat(P_RONCE, level=0.45, noise=0.25, scale=(1, 2), grad=0.2, up=0.1, rim=0.1, decos=[epines(1.0)])
FEUILLE = Mat(P_FEUILLE, level=0.55, noise=0.25, scale=1, grad=0.2, up=0.2, down=-0.3, rim=0.1, decos=[nervures])
MURE = Mat(P_MURE, level=0.5, noise=0.1, decos=[drupes])
FLEUR = Mat(P_FLEUR, level=0.75, noise=0.15, scale=1, grad=0.1)
SEVE = Mat(P_SEVE, level=0.6, noise=0.2, glow=True)


# ------------------------------------------------------------------------------------------------ Libellame
# Libellule geante des serres : thorax d'emeraude metallique, abdomen bleu-turquoise annele de noir et tache d'or,
# grands yeux composes turquoise qui luisent, quatre ailes longues comme des lames d'acier (bord d'attaque affute,
# nervures sombres, cellules acier pale irise, pterostigma turquoise).
P_THORAX = pal('#06140f', '#0c2a20', '#134434', '#1b6048', '#2a7f5c', '#46a070', '#78c48a', '#b4e6a8')
P_ABDO = pal('#040c16', '#0a1c30', '#123250', '#1a4c70', '#24688c', '#3a8aa8', '#62b0c4', '#a0dce0')
P_OEIL = pal('#02161a', '#063038', '#0c5058', '#167a80', '#2aa8a8', '#5ad4c8', '#a8f4e8')
P_AILE = pal('#1c2428', '#34424a', '#566a74', '#8ca2aa', '#b8ccd2', '#dce8ea', '#f4fafa')
IRIS = [(96, 170, 178), (132, 186, 200), (110, 178, 160), (150, 196, 214), (120, 160, 196)]   # cellules irisees
P_OR = pal('#3a2a06', '#6a4c0c', '#a07816', '#d0a628', '#f4d45a', '#fff0a8')
P_PATTE = pal('#060606', '#121212', '#1e1e1c', '#2e2c28', '#46423a')


def facettes(f):
    """Oeil compose : petites facettes en quinconce (centre clair, joint sombre), reflet blanc en haut, plus sombre en bas."""
    for y in range(f.h):
        for x in range(f.w):
            k = 4 if (x + (y % 2)) % 2 else 3
            if f.name == 'down' or y >= f.h - 1:
                k -= 2
            f.px(x, y, P_OEIL[k], glow=k >= 3)
    if f.name in ('up', 'north', 'east', 'west'):
        f.px(min(1, f.w - 1), 0, P_OEIL[6], glow=True)


def anneaux(f):
    """Abdomen : anneaux noirs tous les 3 texels (le long de z), tache d'or sur le dos de chaque anneau, flancs bleus."""
    if f.name in ('north', 'south'):
        return
    for j in range(f.h):
        for i in range(f.w):
            _, _, z = f.world(i, j)
            if int(round(z)) % 3 == 0:
                f.px(i, j, P_ABDO[1])
            elif f.name == 'up' and int(round(z)) % 3 == 1 and f.w > 1 and i in (f.w // 2 - 1, f.w // 2):
                f.px(i, j, P_OR[4])


def ecailles_thorax(f):
    """Thorax : bandes obliques claires (sutures) et reflets metalliques."""
    r = f.rng
    for j in range(f.h):
        for i in range(f.w):
            if (i + j) % 4 == 0 and r.random() < 0.6:
                f.px(i, j, P_THORAX[6])
    if f.name == 'up':
        for j in range(f.h):
            f.px(f.w // 2, j, P_OR[3])


def aile_lame(shape):
    """Aile-lame (plaque d'un texel) : hors du contour shape(ax, z) transparent ; bord d'attaque (cote -z) affute presque
    blanc, nervures longitudinales sombres, nervures transverses en echelle, cellules acier pale irise (bleu -> vert),
    pterostigma turquoise lumineux pres du bout. Tranches transparentes."""
    def d(f):
        if f.side:
            for y in range(f.h):
                for x in range(f.w):
                    f.clear(x, y)
            return
        for j in range(f.h):
            for i in range(f.w):
                x, _, z = f.world(i, j)
                ax = abs(x)
                inside, lead, trail, u = shape(ax, z)
                if not inside:
                    f.clear(i, j)
                    continue
                chord = lead + trail
                cell = int(ax) // 3 + (2 if lead > chord * 0.55 else 0)
                c = IRIS[cell % len(IRIS)]
                k = min(1.0, u * 1.3)
                c = tuple(int(c[n] * (1 - k) + P_AILE[5][n] * k) for n in range(3))
                if (i + 2 * j) % 7 == 0:
                    c = tuple(min(255, v + 18) for v in c)
                f.px(i, j, c)
                if lead < 1.0:
                    f.px(i, j, P_AILE[6])
                elif lead < 2.0 and chord > 3:
                    f.px(i, j, P_AILE[1])
                elif trail < 1.0:
                    f.px(i, j, P_AILE[2])
                elif abs(lead - chord * 0.55) < 0.5:
                    f.px(i, j, P_AILE[2])
                elif int(ax) % 3 == 0 and chord > 2.5:
                    f.px(i, j, P_AILE[2])
                if 0.78 < u < 0.88 and 1.0 <= lead < 2.6:
                    f.px(i, j, P_OEIL[5], glow=True)
    return d


THORAX = Mat(P_THORAX, level=0.55, noise=0.2, scale=1, grad=0.3, up=0.25, down=-0.35, rim=0.2, decos=[ecailles_thorax])
ABDO = Mat(P_ABDO, level=0.6, noise=0.15, scale=1, grad=0.25, up=0.25, down=-0.35, rim=0.15, decos=[anneaux])
OEIL = Mat(P_OEIL, level=0.6, noise=0.1, decos=[facettes])
PATTE = Mat(P_PATTE, level=0.5, noise=0.2, scale=1, grad=0.2, rim=0.2)
OR = Mat(P_OR, level=0.6, noise=0.15, scale=1, grad=0.2, up=0.2, rim=0.2)
DARD = Mat(pal('#3c4248', '#58606a', '#7c8692', '#a8b2bc', '#d2dae2', '#f0f6fa'), level=0.65, noise=0.1, scale=1, grad=0.3, up=0.3, rim=0.3)


# ------------------------------------------------------------------------------------------------ Mantaflore
# Mante orchidee : tout le corps imite une fleur d'orchidee. Blanc nacre lave de rose, nervures roses, bords des petales
# fuchsia, lobes des cuisses en petales, yeux coniques roses a pupille sombre, faux epineuses vert tendre a pointes roses.
P_ORCHIDEE = pal('#6a4458', '#9a7088', '#c69ab2', '#e2bfd2', '#f4dfea', '#fcf0f6', '#fffafd')
P_FUCHSIA = pal('#3e0a26', '#6a1440', '#9a225e', '#c8387e', '#e862a2', '#f89cc8')
P_TIGE = pal('#1e3410', '#2e5018', '#447024', '#5e9234', '#82b44c', '#b0d878')
P_POLLEN = pal('#6a5208', '#a88a14', '#dcbc2a', '#f6e060', '#fff4a8')


def nervures_petale(f):
    """Petale d'orchidee : nervures roses qui partent de la base en eventail, bord fuchsia, coeur nacre."""
    r = f.rng
    for x in range(f.w):
        for y in range(f.h):
            if (x * 3 + y) % 5 == 0 and r.random() < 0.7:
                f.px(x, y, P_ORCHIDEE[3])
    if f.side:
        for x in range(f.w):
            if (x + f.h) % 3:
                f.px(x, 0, P_ORCHIDEE[3])
    else:
        for x in range(f.w):
            f.px(x, 0, P_ORCHIDEE[3])
            f.px(x, f.h - 1, P_ORCHIDEE[3])
        for y in range(f.h):
            f.px(0, y, P_ORCHIDEE[3])
            f.px(f.w - 1, y, P_ORCHIDEE[3])
        for _ in range(max(1, f.w * f.h // 14)):
            f.px(r.randrange(f.w), r.randrange(f.h), P_FUCHSIA[4])


def taches_pollen(f):
    """Ventre de la mante : quelques points de pollen dores (le coeur de la fleur)."""
    r = f.rng
    if f.name not in ('up', 'down'):
        return
    for _ in range(max(1, f.w * f.h // 10)):
        f.px(r.randrange(f.w), r.randrange(f.h), P_POLLEN[r.choice((2, 3, 4))], glow=r.random() < 0.3)


def yeux_mante(f):
    """Oeil conique de mante : rose nacre, pupille sombre (pseudopupille) au centre, reflet."""
    for y in range(f.h):
        for x in range(f.w):
            f.px(x, y, P_ORCHIDEE[4] if (x + y) % 2 else P_ORCHIDEE[5])
    f.px(f.w // 2, f.h // 2, P_FUCHSIA[1])
    if f.w > 1:
        f.px(0, 0, P_ORCHIDEE[6])


def epines_faux(f):
    """Faux de la mante : rangee d'epines roses sur l'arete interieure."""
    for x in range(f.w):
        if x % 2 == 0:
            f.px(x, f.h - 1, P_FUCHSIA[4])


PETALE = Mat(P_ORCHIDEE, level=0.74, noise=0.12, scale=1, grad=0.3, up=0.2, down=-0.25, rim=0.1, decos=[nervures_petale])
NACRE = Mat(P_ORCHIDEE, level=0.72, noise=0.1, scale=1, grad=0.25, up=0.2, down=-0.3, rim=0.1)
VENTRE_FLEUR = Mat(P_ORCHIDEE, level=0.6, noise=0.15, scale=1, grad=0.2, decos=[taches_pollen])
OEIL_MANTE = Mat(P_ORCHIDEE, level=0.7, noise=0.05, decos=[yeux_mante])
FAUX = Mat(P_TIGE, level=0.6, noise=0.15, scale=1, grad=0.3, up=0.2, rim=0.2, decos=[epines_faux])
FUCHSIA = Mat(P_FUCHSIA, level=0.6, noise=0.1, scale=1, grad=0.2, rim=0.1)
POLLEN = Mat(P_POLLEN, level=0.7, noise=0.1, glow=True)


# ------------------------------------------------------------------------------------------------ Fontainier
# Fontaine de marbre animee : corps de marbre blanc veine de gris, ceintures et masque de bronze vert-de-gris, vasque sur
# les epaules qui deborde ; filets d'eau turquoise qui ruissellent sur le corps ; yeux et coeur d'eau qui luisent.
P_BRONZE = pal('#0e2420', '#18392f', '#25503f', '#356a50', '#4c8a62', '#6aa878', '#98c89a')
P_EAU = pal('#0a3a48', '#126272', '#1e8c98', '#3fc0b8', '#7ae0d4', '#c0f6ee', '#f0fffc')
P_MOUSSE_F = pal('#14200c', '#223614', '#34501c', '#4a6c26')


def veines_marbre(f):
    """Marbre blanc : veines grises fines et sinueuses, quelques taches de mousse dans les creux."""
    r = f.rng
    for _ in range(max(1, (f.w + f.h) // 6)):
        x, y = r.randrange(f.w), r.randrange(f.h)
        for _ in range(r.randrange(3, 8)):
            f.px(x, y, P_MARBRE[1] if r.random() < 0.3 else P_MARBRE[2])
            x += r.choice((-1, 0, 1))
            y += 1
            if not (0 <= x < f.w and 0 <= y < f.h):
                break
    if f.name != 'up':
        for _ in range(max(0, f.w * f.h // 40)):
            f.px(r.randrange(f.w), f.h - 1 - r.randrange(max(1, f.h // 3)), P_MOUSSE_F[r.choice((2, 3))])


def vert_de_gris(f):
    """Bronze patine : fond vert-de-gris, aretes plus claires usees, coulures sombres."""
    r = f.rng
    for x in range(f.w):
        if r.random() < 0.35:
            for y in range(r.randrange(1, max(2, f.h))):
                f.px(x, y, P_BRONZE[2])
    for x in range(f.w):
        f.px(x, 0, P_BRONZE[5])


def ruisselle(f):
    """Filet d'eau : bandes claires qui descendent, ecume blanche en haut, reflets."""
    for y in range(f.h):
        for x in range(f.w):
            k = 3 + ((y + x * 2) % 4 == 0) + (y % 5 == 0)
            f.px(x, y, P_EAU[min(6, k)], glow=k >= 4)
    for x in range(f.w):
        f.px(x, 0, P_EAU[6], glow=True)


def mascaron(f):
    """Masque de lion en bronze : arcades lourdes, yeux d'eau lumineux, gueule ouverte sombre ou l'eau jaillit."""
    if f.name != 'north':
        return
    cx = f.w // 2
    for dx in (-3, -2, 1, 2):
        f.px(cx + dx, 1, P_BRONZE[1])
    for dx in (-3, 2):
        f.px(cx + dx, 2, P_EAU[5], glow=True)
        f.px(cx + dx + 1 if dx < 0 else cx + dx - 1, 2, P_EAU[4], glow=True)
    for dx in range(-1, 1):
        f.px(cx + dx, 3, P_BRONZE[4])
    for dx in range(-2, 2):
        f.px(cx + dx, f.h - 2, P_BRONZE[0])
        f.px(cx + dx, f.h - 1, P_EAU[4], glow=True)
    for y in range(0, f.h):
        f.px(0, y, P_BRONZE[2])
        f.px(f.w - 1, y, P_BRONZE[2])


MARBRE = Mat(P_MARBRE, level=0.62, noise=0.15, scale=2, grad=0.3, up=0.2, down=-0.35, rim=0.12, decos=[veines_marbre])
BRONZE = Mat(P_BRONZE, level=0.55, noise=0.2, scale=1, grad=0.3, up=0.25, down=-0.3, rim=0.2, decos=[vert_de_gris])
MASQUE = Mat(P_BRONZE, level=0.55, noise=0.15, scale=1, grad=0.3, up=0.2, rim=0.15, decos=[vert_de_gris, mascaron])
EAU = Mat(P_EAU, level=0.6, noise=0.1, glow=True, decos=[ruisselle])
EAU_CALME = Mat(P_EAU, level=0.55, noise=0.15, scale=2, glow=True)
