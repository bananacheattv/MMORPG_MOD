# -*- coding: utf-8 -*-
"""Style commun des boss de donjon. Chaque boss a sa palette (ci-dessous, par donjon) ; les modeles sont construits a
l'echelle 2 (32 texels par bloc) et rendus a 0,5, comme les familles de monstres."""
import math

import entity_kit as ek
from entity_kit import pal, Mat, stamp, cracks, blotches

# ================================================================================================ Mine d'Amethyste (Geodrax)
P_ROCHE = pal('#1c1719', '#2b2426', '#3c3335', '#504547', '#685b5b', '#857775', '#a39490')
P_AME = pal('#250b45', '#431a72', '#6a2aa8', '#9150d6', '#ba84f2', '#e8cbff')
P_QUARTZ = pal('#4f4266', '#7d6e9c', '#a99bc8', '#d2c8ea', '#f3eeff')
P_CALCITE = pal('#2c2040', '#56447a', '#8c78b8', '#c4b4e6', '#f6eeff')
P_CREUX = pal('#050308', '#0c0812', '#16101e')


def strata(every=5, glow_rate=0.0):
    """Strates de la roche : lignes horizontales sombres irregulieres, eclats de quartz pris dans la pierre."""
    def d(f):
        if not f.side or f.h < every:
            return
        for y0 in range(every - 1, f.h, every):
            for x in range(f.w):
                y = y0 + (1 if (x * 7 + y0) % 11 < 3 else 0)
                f.px(x, y, P_ROCHE[0])
                if (x * 13 + y0 * 3) % 17 == 0:
                    f.px(x, y - 1, P_QUARTZ[2])
    return d


def geode_cracks(n=0.9):
    """Fissures d'ou perce la lueur de l'amethyste."""
    return cracks(P_AME[2:4], n=n, length=(3, 8), glow=True, core=P_AME[4], side_only=True)


def facets(f):
    """Prisme d'amethyste : arete claire a gauche, arete sombre a droite, lueur qui monte de la base vers la pointe,
    veines de quartz obliques."""
    if not f.side:
        for y in range(f.h):
            for x in range(f.w):
                f.px(x, y, P_AME[5] if (x + y) % 3 else P_AME[4], glow=True)
        return
    for y in range(f.h):
        t = y / max(1, f.h - 1)               # 0 = haut (pointe), 1 = base
        for x in range(f.w):
            if x == 0:
                c, g = P_AME[5] if t < 0.5 else P_AME[4], t < 0.6
            elif x == f.w - 1 and f.w > 2:
                c, g = P_AME[1], False
            else:
                k = 4 if t < 0.25 else 3 if t < 0.6 else 2
                if (x + y * 2) % 9 == 0:
                    k = min(5, k + 1)
                c, g = P_AME[k], t < 0.35 or (x + y) % 7 == 0
            f.px(x, y, c, glow=g)


def geode_inside(f):
    """Interieur de geode vu par une ouverture : bandes concentriques de calcite puis forets de pointes d'amethyste
    lumineuses au centre."""
    cx, cy = (f.w - 1) / 2, (f.h - 1) / 2
    for y in range(f.h):
        for x in range(f.w):
            d = math.hypot((x - cx) / max(1, cx + 0.5), (y - cy) / max(1, cy + 0.5))
            if d > 0.92:
                f.px(x, y, P_ROCHE[1])
            elif d > 0.78:
                f.px(x, y, P_CALCITE[3 if (x + y) % 2 else 2])
            elif d > 0.66:
                f.px(x, y, P_CALCITE[1])
            else:
                k = 5 if (x * 5 + y * 3) % 7 == 0 else 4 if (x + y) % 3 == 0 else 3
                f.px(x, y, P_AME[k], glow=True)


def heart(f):
    """Coeur de la geode : noyau blanc, couronnes d'amethyste, pulsation sombre au bord."""
    cx, cy = (f.w - 1) / 2, (f.h - 1) / 2
    for y in range(f.h):
        for x in range(f.w):
            d = math.hypot((x - cx) / max(1, cx), (y - cy) / max(1, cy))
            c = P_AME[5] if d < 0.3 else P_AME[4] if d < 0.6 else P_AME[3] if d < 0.85 else P_AME[2]
            f.px(x, y, c, glow=True)


def claw(f):
    """Griffe de quartz : pointe claire, base sombre."""
    for y in range(f.h):
        for x in range(f.w):
            f.px(x, y, P_QUARTZ[4] if y < f.h / 3 else P_QUARTZ[3] if y < 2 * f.h / 3 else P_QUARTZ[1], glow=y < 2)


ROCHE = Mat(P_ROCHE, level=0.5, noise=0.32, scale=2.5, grad=0.25, up=0.2, down=-0.35, rim=0.16, speck=0.05, decos=[strata(6)])
ROCHE_FENDUE = Mat(P_ROCHE, level=0.48, noise=0.32, scale=2.5, grad=0.25, up=0.2, down=-0.35, rim=0.16, speck=0.05,
                   decos=[strata(6), geode_cracks(0.8)])
ROCHE_SOMBRE = Mat(P_ROCHE, level=0.3, noise=0.28, scale=2.0, grad=0.2, down=-0.3, rim=0.12, speck=0.04)
ROCHE_CLAIRE = Mat(P_ROCHE, level=0.68, noise=0.3, scale=2.0, grad=0.2, up=0.15, rim=0.1, speck=0.05)
AME = Mat(P_AME, level=0.55, noise=0.25, scale=1.5, grad=0.4, up=0.3, rim=0.2, decos=[facets])
AME_SOMBRE = Mat(P_AME, level=0.35, noise=0.25, scale=1.5, grad=0.35, up=0.3, rim=0.2)
QUARTZ = Mat(P_QUARTZ, level=0.6, noise=0.2, scale=1.5, grad=0.35, up=0.25, rim=0.2)
CALCITE = Mat(P_CALCITE, level=0.55, noise=0.3, scale=1.5, grad=0.3, up=0.2, rim=0.15)
CREUX = Mat(P_CREUX, level=0.5, noise=0.2, grad=0.0, up=0.0, down=0.0)

C_GEO = {'K': (6, 4, 9), 'k': P_CREUX[1], 'A': P_AME[5], 'a': P_AME[4], 'm': P_AME[3], 'M': P_AME[2], 'q': P_QUARTZ[4], 'Q': P_QUARTZ[2],
         'r': P_ROCHE[4], 'R': P_ROCHE[1]}
GLOW_GEO = 'Aam'

# ================================================================================================ Galion des Brumes (Morvran)
P_MANTEAU = pal('#070b12', '#0d1520', '#14202f', '#1d2d40', '#283d54', '#365069', '#4a6682')
P_NOYE = pal('#1d2a2a', '#2c3e3c', '#3f5753', '#57716a', '#728d83', '#93ab9e', '#b9cdbf')
P_LAITON = pal('#2e2008', '#4e3810', '#735418', '#987222', '#bf9533', '#dfbb5a', '#f4dc94')
P_FER = pal('#121416', '#1e2124', '#2c3034', '#3c4146', '#51575d', '#6c737a', '#8e959c')
P_ROUILLE = pal('#3a1c0c', '#5a2c12', '#7a3e18', '#9a5420')
P_SPECTRE = pal('#03262a', '#064c52', '#0d7a80', '#21aab0', '#5cdcda', '#b4fff6')
P_ALGUE = pal('#0a1a0e', '#123018', '#1c4622', '#285e2c', '#387838', '#4f9446')
P_BOIS_NOYE = pal('#120c08', '#1e150e', '#2c2016', '#3c2d1f', '#4e3c2a', '#645036')
P_CORAIL = pal('#3e3530', '#6a5c54', '#958676', '#c0b29e', '#e6dccb')
P_CORAIL_ROUGE = pal('#4a1612', '#7a2a20', '#a8453a', '#d06a58')
P_FEUTRE = pal('#06070a', '#0c0e13', '#14171e', '#1e222b', '#2a2f3a')


def barnacles(n=1.0):
    """Anatifes et balanes : petits cones gris clair au coeur sombre, en grappes."""
    def d(f):
        r = f.rng
        for _ in range(max(0, int(n * f.w * f.h / 140.0 + 0.4))):
            cx, cy = r.randrange(f.w), r.randrange(f.h)
            for k in range(r.randint(1, 4)):
                x, y = cx + r.randint(-2, 2), cy + r.randint(-2, 2)
                f.px(x, y, P_CORAIL[3])
                f.px(x + 1, y, P_CORAIL[2])
                f.px(x, y + 1, P_CORAIL[1])
                if r.random() < 0.5:
                    f.px(x, y, P_CORAIL[0])
    return d


def coulures(n=0.8, colors=None):
    """Coulures d'algues et de vase depuis le haut des faces laterales."""
    cols = colors or (P_ALGUE[1], P_ALGUE[2], P_ALGUE[3])
    def d(f):
        if not f.side:
            return
        r = f.rng
        for _ in range(max(0, int(n * f.w / 6.0 + 0.4))):
            x = r.randrange(f.w)
            for y in range(r.randint(2, max(3, f.h // 2))):
                f.px(x, y, cols[min(len(cols) - 1, y // 3)])
                if r.random() < 0.2:
                    x = max(0, min(f.w - 1, x + r.choice((-1, 1))))
    return d


def runes_spectrales(f):
    """Runes de noyes gravees qui luisent (ancre, cloche)."""
    if not f.side or f.w < 3 or f.h < 4:
        return
    for y in range(2, f.h - 2, 4):
        x = (y * 5 + 1) % max(1, f.w - 2) + 1
        f.px(x, y, P_SPECTRE[4], glow=True)
        f.px(x, y + 1, P_SPECTRE[3], glow=True)
        f.px(max(0, x - 1), y + 2, P_SPECTRE[3], glow=True)


def cage_spectrale(f):
    """Poitrail creve : cotes d'os sur la lueur des noyes qui l'habite."""
    for y in range(f.h):
        for x in range(f.w):
            cx = abs(x - (f.w - 1) / 2) / max(1, f.w / 2)
            f.px(x, y, P_SPECTRE[5] if cx < 0.2 and y % 5 in (1, 2) else P_SPECTRE[4] if cx < 0.45 else P_SPECTRE[3], glow=True)
    for y in range(1, f.h - 1, 4):
        for x in range(f.w):
            if abs(x - (f.w - 1) / 2) > 1.2:
                f.px(x, y, P_CORAIL[4] if y % 8 == 1 else P_CORAIL[3])
                if y + 1 < f.h:
                    f.px(x, y + 1, P_CORAIL[2])
    for y in range(f.h):                                       # sternum
        f.px(f.w // 2, y, P_CORAIL[3])
        f.px(f.w // 2 - 1, y, P_CORAIL[2])


def flamme_spectrale(f):
    """Flamme froide de la lanterne : coeur blanc, bord cyan."""
    cx = (f.w - 1) / 2
    for y in range(f.h):
        for x in range(f.w):
            d = abs(x - cx) / max(1, cx) + (1 - y / max(1, f.h - 1)) * 0.35
            f.px(x, y, P_SPECTRE[5] if d < 0.35 else P_SPECTRE[4] if d < 0.7 else P_SPECTRE[3], glow=True)


MANTEAU = Mat(P_MANTEAU, level=0.5, noise=0.3, scale=(2, 4), grad=0.3, up=0.15, rim=0.18, decos=[barnacles(0.6), coulures(0.5)])
MANTEAU_CLAIR = Mat(P_MANTEAU, level=0.72, noise=0.25, scale=2, grad=0.25, rim=0.2)
NOYE = Mat(P_NOYE, level=0.5, noise=0.32, scale=1.5, grad=0.25, up=0.1, rim=0.15, decos=[blotches(0.8, (P_NOYE[2], P_NOYE[1]), (1, 2))])
LAITON = Mat(P_LAITON, level=0.55, noise=0.22, scale=2, grad=0.35, up=0.2, rim=0.3, decos=[blotches(0.5, ((60, 110, 90), (40, 90, 80)), (0.6, 1.2))])
FER = Mat(P_FER, level=0.5, noise=0.25, scale=2, grad=0.25, rim=0.25, decos=[blotches(1.0, P_ROUILLE, (0.8, 1.8))])
FER_ANCRE = Mat(P_FER, level=0.48, noise=0.25, scale=2, grad=0.25, rim=0.25, decos=[blotches(0.9, P_ROUILLE, (0.8, 1.8)), barnacles(0.8),
                                                                                    runes_spectrales])
SPECTRE = Mat(P_SPECTRE, level=0.6, noise=0.2, scale=1.5, grad=0.3, glow=True)
ALGUE = Mat(P_ALGUE, level=0.5, noise=0.3, scale=(1, 3), grad=0.3)
BOIS_NOYE = Mat(P_BOIS_NOYE, level=0.5, noise=0.3, scale=(1, 4), grad=0.2, rim=0.15, decos=[coulures(0.6), barnacles(0.4)])
CORAIL = Mat(P_CORAIL, level=0.55, noise=0.3, scale=1, grad=0.3, up=0.2, rim=0.2)
CORAIL_ROUGE = Mat(P_CORAIL_ROUGE, level=0.55, noise=0.3, scale=1, grad=0.3, up=0.2)
FEUTRE = Mat(P_FEUTRE, level=0.5, noise=0.25, scale=(2, 3), grad=0.25, up=0.15, rim=0.2, decos=[coulures(0.4)])
CUIR_NOYE = Mat(pal('#100b08', '#1c140e', '#2a1e15', '#3a2a1e', '#4c3828'), level=0.5, noise=0.25, scale=2, grad=0.25, rim=0.2,
                decos=[barnacles(0.4)])
PANTALON = Mat(pal('#0e0f10', '#181a1c', '#24272a', '#30353a', '#3e444a'), level=0.5, noise=0.3, scale=(2, 3), grad=0.2,
               decos=[coulures(0.4)])

C_GAL = {'K': (4, 8, 10), 'k': P_NOYE[0], 'C': P_SPECTRE[5], 'c': P_SPECTRE[4], 'm': P_SPECTRE[3], 'w': (196, 186, 150), 'W': (150, 140, 108),
         'o': P_LAITON[5], 'O': P_LAITON[3], 'n': P_NOYE[1], 'a': P_ALGUE[3], 'A': P_ALGUE[2]}
GLOW_GAL = 'Ccm'


# ================================================================================================ Grotte Mycelienne (Mycorhize)

P_PIED = pal('#231d1a', '#3e342c', '#5e5042', '#827260', '#a8987e', '#cbbea2', '#e8dfc8')
P_CHAPEAU = pal('#080e18', '#0f1d2e', '#152d44', '#1a4458', '#1f5e6a', '#2a7c80', '#45a49a', '#7ccfb8')
P_LAMELLE = pal('#14081f', '#271138', '#3e1b58', '#5a287c', '#7c3aa4', '#a85fd0', '#d49af0')
P_BIOLUM = pal('#132e0c', '#255a14', '#3f8a1e', '#6abb2c', '#a2e44e', '#dcff9a')
P_RACINE = pal('#0e0906', '#1b120b', '#2a1d12', '#3c2a1a', '#503a24', '#684d30')
P_MYCELIUM = pal('#38323a', '#5a5262', '#82788c', '#aaa2b4', '#d4cede', '#f2eef6')
P_TERRE = pal('#120c08', '#1f150e', '#2f2116', '#402e1f', '#54402c')


def spots(n=1.0, big=True):
    """Taches bioluminescentes du chapeau : disques jaune-vert au coeur clair (bonnet des champignons des profondeurs)."""
    def d(f):
        r = f.rng
        for _ in range(max(1, int(n * f.w * f.h / (90.0 if big else 50.0) + 0.5))):
            cx, cy, rr = r.randrange(f.w), r.randrange(f.h), r.choice((1, 1, 2) if big else (1,))
            for y in range(cy - rr, cy + rr + 1):
                for x in range(cx - rr, cx + rr + 1):
                    q = math.hypot(x - cx, y - cy)
                    if q <= rr + 0.2:
                        f.px(x, y, P_BIOLUM[5] if q < 0.6 else P_BIOLUM[4] if q < rr else P_BIOLUM[3], glow=True)
    return d


def lamelles(f):
    """Dessous du chapeau : lamelles rayonnantes violettes qui luisent, sombres entre elles."""
    cx, cy = (f.w - 1) / 2, (f.h - 1) / 2
    for y in range(f.h):
        for x in range(f.w):
            a = math.atan2(y - cy, x - cx)
            q = math.hypot((x - cx) / max(1, cx), (y - cy) / max(1, cy))
            g = (int((a + math.pi) * 14 / math.pi) % 2) == 0
            if q < 0.28:
                f.px(x, y, P_PIED[2])
            elif g:
                f.px(x, y, P_LAMELLE[6] if q < 0.55 else P_LAMELLE[5] if q < 0.8 else P_LAMELLE[4], glow=True)
            else:
                f.px(x, y, P_LAMELLE[2] if q < 0.8 else P_LAMELLE[1])


def veines(n=0.9, colors=None):
    """Filaments de mycelium luisants qui courent sur le pied et les racines (verticaux, ramifies)."""
    cols = colors or (P_BIOLUM[3], P_BIOLUM[4])
    def d(f):
        if not f.side:
            return
        r = f.rng
        for _ in range(max(0, int(n * f.w / 7.0 + 0.4))):
            x = r.randrange(f.w)
            y0 = r.randrange(max(1, f.h // 3))
            for y in range(y0, min(f.h, y0 + r.randint(f.h // 2, f.h))):
                f.px(x, y, cols[1] if r.random() < 0.25 else cols[0], glow=True)
                if r.random() < 0.18:
                    x = max(0, min(f.w - 1, x + r.choice((-1, 1))))
    return d


def ecorce(f):
    """Pied du champignon fibreux : stries verticales sombres irregulieres (chair fibreuse), anneaux d'ecailles."""
    if not f.side:
        return
    for x in range(f.w):
        if (x * 7 + 3) % 5 == 0:
            for y in range(f.h):
                if (y * 3 + x) % 9 != 0:
                    f.px(x, y, P_PIED[1] if (x + y) % 4 else P_PIED[2])
    for y in range(4, f.h, 9):
        for x in range(f.w):
            if (x + y) % 3 == 0:
                f.px(x, y, P_PIED[5])
                f.px(x, y + 1, P_PIED[2])


def coeur_spore(f):
    """Coeur du Mycelium : noyau violet-blanc qui palpite, couronnes vertes, nervures sombres."""
    cx, cy = (f.w - 1) / 2, (f.h - 1) / 2
    for y in range(f.h):
        for x in range(f.w):
            q = math.hypot((x - cx) / max(1, cx), (y - cy) / max(1, cy))
            c = P_LAMELLE[6] if q < 0.3 else P_LAMELLE[5] if q < 0.55 else P_BIOLUM[4] if q < 0.8 else P_BIOLUM[3]
            if (x * 3 + y * 5) % 11 == 0 and q > 0.35:
                c = P_LAMELLE[3]
            f.px(x, y, c, glow=True)


def cage_racines(f):
    """Cage thoracique de racines sur le coeur : barreaux noueux horizontaux, lueur entre eux."""
    for y in range(f.h):
        for x in range(f.w):
            cx = abs(x - (f.w - 1) / 2) / max(1, f.w / 2)
            f.px(x, y, P_LAMELLE[6] if cx < 0.22 and y % 5 in (1, 2) else P_LAMELLE[5] if cx < 0.5 else P_BIOLUM[3], glow=True)
    for y in range(1, f.h - 1, 4):
        for x in range(f.w):
            if abs(x - (f.w - 1) / 2) > 1.2:
                f.px(x, y, P_RACINE[4] if (x + y) % 5 else P_RACINE[5])
                if y + 1 < f.h:
                    f.px(x, y + 1, P_RACINE[2])
    for y in range(f.h):
        f.px(f.w // 2, y, P_RACINE[4])
        f.px(f.w // 2 - 1, y, P_RACINE[2])


def poussieres(n=0.6):
    """Spores claires poudrees sur le chapeau (points pales non lumineux)."""
    def d(f):
        r = f.rng
        for _ in range(int(n * f.w * f.h / 12.0)):
            f.px(r.randrange(f.w), r.randrange(f.h), P_MYCELIUM[4] if r.random() < 0.5 else P_MYCELIUM[3])
    return d


PIED = Mat(P_PIED, level=0.56, noise=0.28, scale=(1, 3), grad=0.3, up=0.15, down=-0.25, rim=0.16, decos=[ecorce, veines(0.22, (P_BIOLUM[2], P_BIOLUM[3]))])
PIED_SOMBRE = Mat(P_PIED, level=0.36, noise=0.3, scale=(1, 3), grad=0.25, down=-0.3, rim=0.14, decos=[ecorce, veines(0.3, (P_BIOLUM[2], P_BIOLUM[3]))])
CHAPEAU = Mat(P_CHAPEAU, level=0.5, noise=0.3, scale=2, grad=0.35, up=0.25, down=-0.3, rim=0.2, decos=[spots(1.0), poussieres(0.3)])
CHAPEAU_PETIT = Mat(P_CHAPEAU, level=0.58, noise=0.25, scale=1, grad=0.3, up=0.25, rim=0.2, decos=[spots(1.4, big=False)])
LAMELLE = Mat(P_LAMELLE, level=0.5, noise=0.15, grad=0.0, decos=[lamelles])
BIOLUM = Mat(P_BIOLUM, level=0.65, noise=0.2, scale=1, grad=0.3, glow=True)
RACINE = Mat(P_RACINE, level=0.5, noise=0.32, scale=(1, 3), grad=0.25, up=0.15, rim=0.18, decos=[veines(0.3, (P_BIOLUM[2], P_BIOLUM[3]))])
RACINE_CLAIRE = Mat(P_RACINE, level=0.7, noise=0.3, scale=(1, 3), grad=0.25, up=0.15, rim=0.18, decos=[veines(0.2, (P_BIOLUM[2], P_BIOLUM[3]))])
MYCELIUM = Mat(P_MYCELIUM, level=0.55, noise=0.3, scale=(1, 2), grad=0.25, up=0.15, rim=0.12,
               decos=[blotches(0.6, (P_MYCELIUM[2], P_MYCELIUM[1]), (1, 2))])
TERRE = Mat(P_TERRE, level=0.5, noise=0.35, scale=2, grad=0.2, rim=0.1, speck=0.06, decos=[veines(0.3)])
COEUR = Mat(P_LAMELLE, level=0.6, noise=0.1, grad=0.0, glow=True, decos=[coeur_spore])
CAGE_RACINES = Mat(P_LAMELLE, level=0.6, noise=0.1, grad=0.0, glow=True, decos=[cage_racines])

P_VESSE = pal('#2e2630', '#4c4050', '#6e6072', '#958598', '#bcaebc', '#ded2dc')
VESSE = Mat(P_VESSE, level=0.6, noise=0.3, scale=1.5, grad=0.35, up=0.25, down=-0.3, rim=0.22, decos=[spots(1.2, big=False), poussieres(0.5)])

C_MYC = {'K': (6, 4, 10), 'k': P_RACINE[0], 'G': P_BIOLUM[5], 'g': P_BIOLUM[4], 'v': P_BIOLUM[3], 'L': P_LAMELLE[6], 'l': P_LAMELLE[5],
         'p': P_PIED[1], 'P': P_PIED[3], 'w': P_MYCELIUM[4], 'W': P_MYCELIUM[3]}
GLOW_MYC = 'GgvLl'


# ================================================================================================ Jardins Suspendus (Ronceraine)
P_LIANE = pal('#0d1209', '#192312', '#28361a', '#3a4c22', '#4e632b', '#667c36', '#839645')
P_FEUILLE = pal('#08160a', '#102a14', '#1a421e', '#265c28', '#357a32', '#4c9840', '#72ba58', '#a2da7c')
P_ROSE = pal('#1a0308', '#340712', '#560c1e', '#7c142c', '#a41f3c', '#c83652', '#e66a7e', '#ffacb6')
P_POLLEN = pal('#3a2604', '#6a4608', '#a06c10', '#d29a1e', '#f4c840', '#fff0a0')
P_EPINE = pal('#0a0505', '#190c0a', '#2a1610', '#3e2218', '#563222')
P_MASQUE = pal('#26201a', '#463a2e', '#6a5c48', '#928266', '#b8aa8c', '#d8ceb2', '#f2ead4')


def epines(n=1.0, color=None):
    """Epines de ronce : petits crocs sombres a pointe claire, alternes le long des faces laterales."""
    def d(f):
        if not f.side:
            return
        r = f.rng
        for _ in range(max(1, int(n * f.w * f.h / 26.0 + 0.5))):
            x, y = r.randrange(f.w), r.randrange(f.h)
            f.px(x, y, P_EPINE[1])
            if y + 1 < f.h:
                f.px(x, y + 1, P_EPINE[3])
            if r.random() < 0.5 and x + 1 < f.w:
                f.px(x + 1, y, color or P_ROSE[2])
    return d


def torsade(f):
    """Lianes tressees : bandes obliques claires et sombres qui s'enroulent autour du membre."""
    if not f.side:
        return
    for y in range(f.h):
        for x in range(f.w):
            k = (x + y * 2) % 7
            if k == 0:
                f.px(x, y, P_LIANE[1])
            elif k == 1:
                f.px(x, y, P_LIANE[5])


def nervures(f):
    """Feuille : nervure centrale claire, nervures secondaires obliques, bord sombre."""
    cx = (f.w - 1) / 2
    for y in range(f.h):
        f.px(int(round(cx)), y, P_FEUILLE[6])
        if y % 3 == 0:
            for d in range(1, max(2, f.w // 2)):
                xx = int(round(cx)) + d
                yy = y + d // 2
                if yy < f.h:
                    f.px(xx, yy, P_FEUILLE[5])
                    f.px(int(round(cx)) - d, yy, P_FEUILLE[5])
    for x in range(f.w):
        f.px(x, f.h - 1, P_FEUILLE[1])


def petale(f):
    """Petale de rose : base sombre veloutee, cramoisi au milieu, liseré clair et ourle au bord haut."""
    for y in range(f.h):
        t = y / max(1, f.h - 1)                       # 0 = haut (bord du petale), 1 = base
        for x in range(f.w):
            e = abs(x - (f.w - 1) / 2) / max(1, f.w / 2)
            k = 6 if t < 0.12 else 5 if t < 0.35 else 4 if t < 0.65 else 3 if t < 0.85 else 2
            if e > 0.8 and t > 0.12:
                k -= 1
            if (x * 5 + y * 3) % 13 == 0 and 0.2 < t < 0.8:
                k = min(7, k + 1)
            f.px(x, y, P_ROSE[max(0, k)])


def coeur_rose(f):
    """Coeur de la rose : pistil de pollen dore qui luit, etamines plus claires."""
    cx, cy = (f.w - 1) / 2, (f.h - 1) / 2
    for y in range(f.h):
        for x in range(f.w):
            q = math.hypot((x - cx) / max(1, cx), (y - cy) / max(1, cy))
            c = P_POLLEN[5] if q < 0.3 else P_POLLEN[4] if q < 0.6 else P_POLLEN[3]
            if (x * 3 + y * 7) % 5 == 0 and q > 0.3:
                c = P_POLLEN[5]
            f.px(x, y, c, glow=True)


def ruche(f):
    """Ruche du torse : alveoles hexagonales d'or luisant, cloisons de cire sombre, quelques abeilles."""
    for y in range(f.h):
        for x in range(f.w):
            row = y // 3
            xx = (x + (2 if row % 2 else 0)) % 4
            wall = (y % 3 == 2) or xx == 3
            if wall:
                f.px(x, y, P_POLLEN[1])
            else:
                f.px(x, y, P_POLLEN[4] if (x + y) % 5 else P_POLLEN[5], glow=True)
    r = f.rng
    for _ in range(max(1, f.w * f.h // 40)):
        x, y = r.randrange(f.w), r.randrange(f.h)
        f.px(x, y, P_EPINE[0])
        if x + 1 < f.w:
            f.px(x + 1, y, P_POLLEN[3])


def lierre(n=1.0):
    """Petites feuilles de lierre a trois lobes semees sur l'ecorce."""
    def d(f):
        r = f.rng
        for _ in range(max(0, int(n * f.w * f.h / 40.0))):
            x, y = r.randrange(f.w), r.randrange(f.h)
            c = P_FEUILLE[5] if r.random() < 0.5 else P_FEUILLE[4]
            for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                f.px(x + dx, y + dy, c)
            f.px(x, y, P_FEUILLE[6])
    return d


def grain_bois(f):
    """Masque de bois pale : fil du bois vertical, noeuds sombres."""
    if not f.side:
        return
    for x in range(f.w):
        if (x * 5 + 2) % 4 == 0:
            for y in range(f.h):
                if (y + x) % 6:
                    f.px(x, y, P_MASQUE[3])
    r = f.rng
    for _ in range(max(0, f.w * f.h // 90)):
        x, y = r.randrange(f.w), r.randrange(f.h)
        f.px(x, y, P_MASQUE[1])
        f.px(x + 1, y, P_MASQUE[2])


LIANE = Mat(P_LIANE, level=0.52, noise=0.3, scale=(1, 2), grad=0.25, up=0.15, down=-0.25, rim=0.16, decos=[torsade, epines(0.7), lierre(0.35)])
LIANE_SOMBRE = Mat(P_LIANE, level=0.34, noise=0.32, scale=(1, 2), grad=0.25, down=-0.3, rim=0.14, decos=[torsade, epines(1.0)])
VRILLE = Mat(P_LIANE, level=0.46, noise=0.25, scale=(1, 3), grad=0.3, up=0.15, rim=0.15, decos=[epines(1.3)])
FEUILLE = Mat(P_FEUILLE, level=0.52, noise=0.2, scale=2, grad=0.25, up=0.2, down=-0.2, rim=0.15, decos=[nervures])
FEUILLE_SOMBRE = Mat(P_FEUILLE, level=0.36, noise=0.2, scale=2, grad=0.25, up=0.2, down=-0.25, rim=0.15, decos=[nervures])
PETALE = Mat(P_ROSE, level=0.55, noise=0.12, scale=2, grad=0.0, decos=[petale])
PETALE_SOMBRE = Mat(P_ROSE, level=0.35, noise=0.15, scale=2, grad=0.2, up=0.1, rim=0.12)
BOUTON = Mat(P_ROSE, level=0.45, noise=0.2, scale=1, grad=0.3, up=0.2, rim=0.15)
POLLEN = Mat(P_POLLEN, level=0.7, noise=0.15, grad=0.0, glow=True, decos=[coeur_rose])
POLLEN_VIF = Mat(P_POLLEN, level=0.75, noise=0.2, scale=1, grad=0.2, glow=True)
RUCHE = Mat(P_POLLEN, level=0.6, noise=0.1, grad=0.0, glow=True, decos=[ruche])
EPINE = Mat(P_EPINE, level=0.5, noise=0.2, scale=1, grad=0.4, up=0.3, rim=0.1)
MASQUE = Mat(P_MASQUE, level=0.66, noise=0.18, scale=(1, 3), grad=0.25, up=0.15, down=-0.3, rim=0.18, decos=[grain_bois])

C_RON = {'K': (8, 4, 4), 'k': P_EPINE[1], 'G': P_POLLEN[5], 'g': P_POLLEN[4], 'o': P_POLLEN[3], 'r': P_ROSE[3], 'R': P_ROSE[5],
         'm': P_MASQUE[2], 'M': P_MASQUE[4], 'w': P_MASQUE[6]}
GLOW_RON = 'Ggo'

P_LYS = pal('#3e300c', '#6c561c', '#a08632', '#ccb658', '#ecdc90', '#fff6cc', '#ffffff')


def petale_lys(f):
    """Petale de lys solaire : creme dore, nervure centrale claire et lumineuse, pointe qui luit, gorge orangee."""
    cx = (f.w - 1) / 2
    for y in range(f.h):
        t = y / max(1, f.h - 1)                       # 0 = pointe, 1 = gorge
        for x in range(f.w):
            e = abs(x - cx) / max(1, f.w / 2)
            k = 6 if t < 0.15 else 5 if t < 0.5 else 4 if t < 0.8 else 3
            if e > 0.75:
                k -= 1
            g = t < 0.3 or abs(x - cx) < 0.6
            f.px(x, y, P_LYS[max(0, k)] if t < 0.85 else P_POLLEN[3], glow=g)


LYS = Mat(P_LYS, level=0.7, noise=0.1, grad=0.0, decos=[petale_lys])


# ================================================================================================ Catacombes de la Liche (Vesperal)
P_OS = pal('#221c12', '#3e3524', '#5e523a', '#837556', '#a99a78', '#cdc09c', '#ece2c4')
P_SOUTANE = pal('#07040a', '#100818', '#1a0d26', '#261436', '#331c48', '#43265c', '#583274')
P_OR = pal('#2e1e06', '#56380c', '#865a16', '#b68424', '#dcac3c', '#f4d170', '#fff0b4')
P_BRONZE = pal('#1e1408', '#3a2810', '#5c4018', '#7e5a22', '#a07830', '#c09a44', '#dcbc66', '#f4dc98')
P_VERDET = pal('#16261e', '#244034', '#3a5e4c', '#5a8270')
P_AME_V = pal('#16062a', '#2e0c56', '#521a8e', '#7a34c6', '#a466ee', '#d2a8ff', '#f6ecff')
P_CIRE = pal('#3c3428', '#665a48', '#968a72', '#c4baa0', '#e8e0cc', '#fbf8ee')


def fissures_os(n=1.0):
    """Os ancien : fines fissures sombres et taches de terre de crypte."""
    def d(f):
        r = f.rng
        for _ in range(max(0, int(n * f.w * f.h / 60.0 + 0.5))):
            x, y = r.randrange(f.w), r.randrange(f.h)
            for k in range(r.randint(2, 5)):
                f.px(x, y, P_OS[1] if k % 2 else P_OS[2])
                x += r.choice((-1, 0, 1))
                y += 1
                if not (0 <= x < f.w and 0 <= y < f.h):
                    break
        for _ in range(max(0, int(n * f.w * f.h / 140.0))):
            x, y = r.randrange(f.w), r.randrange(f.h)
            f.px(x, y, P_OS[2])
    return d


def broderie(f):
    """Soutane brodee : liseres d'or au bas et sur les cotes, croix et fleurons d'or."""
    if not f.side:
        return
    for x in range(f.w):
        if f.h > 4:
            f.px(x, f.h - 2, P_OR[4])
            f.px(x, f.h - 3, P_OR[2])
    for y in range(f.h):
        if f.w > 6:
            f.px(1, y, P_OR[3])
            f.px(f.w - 2, y, P_OR[3])
    if f.w >= 14 and f.h >= 12 and f.name in ('north', 'south'):
        cx, cy = f.w // 2, f.h // 2
        for k in range(-3, 4):
            f.px(cx, cy + k, P_OR[5])
        for k in range(-2, 3):
            f.px(cx + k, cy - 1, P_OR[5])
        for dx, dy in ((-1, -4), (1, -4), (-1, 4), (1, 4)):
            f.px(cx + dx, cy + dy, P_OR[3])


def tuyau(f):
    """Tuyau d'orgue de bronze : reflet vertical, bagues, verdet qui coule, bouche du tuyau qui luit."""
    if not f.side:
        return
    hx = max(0, f.w // 3)
    for y in range(f.h):
        f.px(hx, y, P_BRONZE[6])
        if f.w > 3:
            f.px(hx + 1, y, P_BRONZE[5])
        f.px(f.w - 1, y, P_BRONZE[2])
    for y in range(3, f.h, 9):
        for x in range(f.w):
            f.px(x, y, P_BRONZE[7] if x == hx else P_BRONZE[4])
    r = f.rng
    for _ in range(max(1, f.w // 3)):
        x, y = r.randrange(f.w), r.randrange(max(1, f.h // 2))
        for k in range(r.randint(3, 8)):
            if y + k < f.h:
                f.px(x, y + k, P_VERDET[2] if k % 3 else P_VERDET[3])
    if f.name == 'north' and f.h >= 14 and f.w >= 4:          # bouche : fente qui laisse voir l'ame qui chante
        my = f.h - 9
        for y in range(my, my + 3):
            for x in range(1, f.w - 1):
                f.px(x, y, P_AME_V[5] if y == my + 1 else P_AME_V[4], glow=True)
        for x in range(f.w):
            f.px(x, my - 1, P_BRONZE[1])


def cotes(f):
    """Cage thoracique : cotes d'os sur l'ame violette qui y brule, sternum."""
    cx = (f.w - 1) / 2
    for y in range(f.h):
        for x in range(f.w):
            e = abs(x - cx) / max(1, f.w / 2)
            f.px(x, y, P_AME_V[5] if e < 0.18 and y % 5 in (1, 2) else P_AME_V[4] if e < 0.5 else P_AME_V[3], glow=True)
    if not f.side:
        return
    for y in range(1, f.h - 1, 4):
        for x in range(f.w):
            if abs(x - cx) > 1.2:
                f.px(x, y, P_OS[5] if abs(x - cx) < f.w * 0.35 else P_OS[4])
                if y + 1 < f.h:
                    f.px(x, y + 1, P_OS[2])
    for y in range(f.h):
        f.px(int(cx), y, P_OS[5])
        f.px(int(cx) + 1, y, P_OS[3])


def flamme_ame(f):
    """Flamme d'ame des cierges : coeur blanc, bord lilas."""
    cx = (f.w - 1) / 2
    for y in range(f.h):
        for x in range(f.w):
            d = abs(x - cx) / max(1, cx + 0.5) + (1 - y / max(1, f.h - 1)) * 0.4
            f.px(x, y, P_AME_V[6] if d < 0.35 else P_AME_V[5] if d < 0.7 else P_AME_V[4], glow=True)


def cire(f):
    """Cire des cierges : coulures figees le long des cotes."""
    if not f.side:
        return
    r = f.rng
    for x in range(f.w):
        if r.random() < 0.5:
            ln = r.randint(1, max(1, f.h // 2))
            for y in range(ln):
                f.px(x, y, P_CIRE[5] if y == 0 else P_CIRE[4])


OS = Mat(P_OS, level=0.62, noise=0.22, scale=(1, 2), grad=0.25, up=0.2, down=-0.3, rim=0.18, decos=[fissures_os(1.0)])
OS_SOMBRE = Mat(P_OS, level=0.44, noise=0.25, scale=(1, 2), grad=0.25, down=-0.3, rim=0.15, decos=[fissures_os(1.2)])
SOUTANE = Mat(P_SOUTANE, level=0.55, noise=0.25, scale=(2, 4), grad=0.3, up=0.15, down=-0.2, rim=0.2, decos=[broderie])
SOUTANE_NUE = Mat(P_SOUTANE, level=0.5, noise=0.28, scale=(2, 4), grad=0.3, up=0.15, down=-0.2, rim=0.18)
OR = Mat(P_OR, level=0.6, noise=0.18, scale=1, grad=0.35, up=0.25, rim=0.3)
BRONZE = Mat(P_BRONZE, level=0.55, noise=0.2, scale=(1, 3), grad=0.3, up=0.2, rim=0.25, decos=[tuyau])
BRONZE_NU = Mat(P_BRONZE, level=0.5, noise=0.22, scale=2, grad=0.3, up=0.2, rim=0.25, decos=[blotches(0.6, (P_VERDET[2], P_VERDET[1]), (0.6, 1.4))])
CAGE = Mat(P_AME_V, level=0.6, noise=0.1, grad=0.0, glow=True, decos=[cotes])
FLAMME = Mat(P_AME_V, level=0.7, noise=0.1, grad=0.0, glow=True, decos=[flamme_ame])
AME_V = Mat(P_AME_V, level=0.62, noise=0.2, scale=1.5, grad=0.3, glow=True)
CIRE = Mat(P_CIRE, level=0.62, noise=0.12, scale=(1, 2), grad=0.3, up=0.2, rim=0.15, decos=[cire])
CHAINE = Mat(P_FER, level=0.5, noise=0.25, scale=1, grad=0.3, rim=0.3, decos=[blotches(0.8, P_ROUILLE, (0.5, 1.0))])

C_VES = {'K': (4, 2, 8), 'k': P_OS[1], 'A': P_AME_V[6], 'a': P_AME_V[5], 'v': P_AME_V[4], 'o': P_OS[5], 'O': P_OS[3], 'w': P_OS[6],
         'g': P_OR[4]}
GLOW_VES = 'Aav'


# ================================================================================================ Forge des Profondeurs (Fornax)
P_FONTE = pal('#0e0c0c', '#1a1716', '#262220', '#35302c', '#47403a', '#5c534b', '#786d62', '#988b7d')
P_CUIVRE = pal('#2a1006', '#4a1e0c', '#6e3014', '#94461e', '#b8602a', '#d6823e', '#eca85e', '#ffd090')
P_BRAISE = pal('#3a0802', '#6e1404', '#a82806', '#e04a0c', '#ff7a1c', '#ffae3c', '#ffdc78', '#fff6d0')
P_CUIR = pal('#140a06', '#24120a', '#361c10', '#4a2816', '#5e361e', '#764628', '#905a36')
P_SUIE = pal('#060505', '#0c0a0a', '#141111', '#1c1818')


def rivets_forge(f):
    """Plaques de fonte rivetees : rangee de gros rivets de cuivre en haut et en bas, joint sombre au milieu des grandes faces."""
    if not f.side or f.w < 6 or f.h < 6:
        return
    for y in (1, f.h - 2):
        for x in range(2, f.w - 1, 4):
            f.px(x, y, P_CUIVRE[6])
            f.px(x + 1, y, P_CUIVRE[4])
            f.px(x, y + 1, P_CUIVRE[3])
            f.px(x + 1, y + 1, P_FONTE[1])
    if f.w >= 16:
        cx = f.w // 2
        for y in range(3, f.h - 3):
            f.px(cx, y, P_FONTE[1])
            f.px(cx + 1, y, P_FONTE[4])


def suie(n=1.0):
    """Suie et coulures de chauffe : taches noires qui montent, bleuissement du metal chauffe."""
    def d(f):
        if not f.side:
            return
        r = f.rng
        for _ in range(max(0, int(n * f.w / 5))):
            x = r.randrange(f.w)
            y = r.randrange(f.h)
            for k in range(r.randint(3, 9)):
                if 0 <= y - k < f.h:
                    f.px(x, y - k, P_SUIE[k % 4])
                if k % 3 == 0 and 0 <= x + 1 < f.w and 0 <= y - k < f.h:
                    f.px(x + 1, y - k, P_SUIE[2])
    return d


def runes_naines(f):
    """Runes naines gravees qui rougeoient : glyphes anguleux en braise sur les faces assez grandes."""
    if not f.side or f.w < 8 or f.h < 8:
        return
    glyphs = [((0, 0), (0, 1), (0, 2), (0, 3), (1, 1), (2, 0)), ((0, 0), (1, 1), (2, 2), (2, 3), (0, 3), (1, 3)),
              ((1, 0), (0, 1), (2, 1), (1, 2), (1, 3)), ((0, 0), (2, 0), (1, 1), (1, 2), (0, 3), (2, 3))]
    n = max(1, (f.w - 2) // 6)
    y0 = f.h // 2 - 2
    for k in range(n):
        g = glyphs[(k + f.rng.randrange(4)) % 4]
        x0 = 2 + k * 6
        for dx, dy in g:
            if x0 + dx < f.w - 1:
                f.px(x0 + dx, y0 + dy, P_BRAISE[5], glow=True)


def grille_four(f):
    """Grille de foyer : barreaux de fonte verticaux devant les braises (les braises luisent entre les barreaux)."""
    if f.name != 'north':
        return
    for x in range(f.w):
        if x % 3 == 0:
            for y in range(f.h):
                f.px(x, y, P_FONTE[2] if x % 6 else P_FONTE[4])
    for y in (0, f.h - 1):
        for x in range(f.w):
            f.px(x, y, P_FONTE[3])


def plis_cuir(f):
    """Soufflet de cuir : plis horizontaux (arete claire, creux sombre), coutures."""
    if not f.side:
        return
    for y in range(1, f.h, 3):
        for x in range(f.w):
            f.px(x, y, P_CUIR[5])
            if y + 1 < f.h:
                f.px(x, y + 1, P_CUIR[1])
    for y in range(f.h):
        if y % 2 == 0:
            f.px(0, y, P_CUIR[6])


def bagues_cuivre(f):
    """Manche de marteau / pistons : bagues de cuivre regulieres avec reflet."""
    if not f.side:
        return
    for y in range(2, f.h, 7):
        for x in range(f.w):
            f.px(x, y, P_CUIVRE[5])
            if y + 1 < f.h:
                f.px(x, y + 1, P_CUIVRE[3])
        f.px(0, y, P_CUIVRE[7])


FONTE = Mat(P_FONTE, level=0.5, noise=0.25, scale=2, grad=0.3, up=0.2, down=-0.3, rim=0.22, decos=[rivets_forge, suie(1.0)])
FONTE_NUE = Mat(P_FONTE, level=0.46, noise=0.28, scale=2, grad=0.3, up=0.2, down=-0.3, rim=0.2, decos=[suie(0.7)])
FONTE_RUNES = Mat(P_FONTE, level=0.42, noise=0.22, scale=2, grad=0.3, up=0.2, down=-0.3, rim=0.2, decos=[runes_naines, suie(0.5)])
CUIVRE = Mat(P_CUIVRE, level=0.55, noise=0.2, scale=(1, 2), grad=0.35, up=0.25, rim=0.3, decos=[blotches(0.5, (P_VERDET[2], P_VERDET[1]), (0.5, 1.1))])
CUIVRE_BAGUES = Mat(P_FONTE, level=0.4, noise=0.2, scale=(1, 3), grad=0.3, rim=0.25, decos=[bagues_cuivre])
BRAISE = Mat(P_BRAISE, level=0.62, noise=0.3, scale=1.5, grad=0.3, glow=True)
FOYER = Mat(P_BRAISE, level=0.66, noise=0.35, scale=1.2, grad=-0.3, glow=True, decos=[grille_four])
CUIR = Mat(P_CUIR, level=0.5, noise=0.2, scale=(2, 1), grad=0.2, up=0.1, rim=0.15, decos=[plis_cuir])
CUIR_NU = Mat(P_CUIR, level=0.45, noise=0.25, scale=2, grad=0.2, up=0.1, rim=0.15)
PIERRE_FORGE = Mat(P_ROCHE, level=0.42, noise=0.3, scale=2, grad=0.25, up=0.15, down=-0.3, rim=0.15, decos=[runes_naines])

C_FOR = {'K': (6, 3, 2), 'k': P_FONTE[1], 'F': P_BRAISE[7], 'f': P_BRAISE[6], 'b': P_BRAISE[4], 'c': P_CUIVRE[5], 'C': P_CUIVRE[3]}
GLOW_FOR = 'Ffb'


# ================================================================================================ Manoir des Soupirs (Ysolde)
P_SOIE = pal('#0e030a', '#1c0614', '#2e0a20', '#42102e', '#5a183e', '#74224f', '#902e64', '#ae447e')
P_DENTELLE = pal('#2a3240', '#4a5668', '#728096', '#9eacc0', '#c6d2e2', '#e8f0fa', '#ffffff')
P_ARGENT = pal('#1c1e24', '#363a44', '#565c6a', '#7c8494', '#a6aebc', '#ccd4de', '#eef2f8')
P_SPECTRE = pal('#04161a', '#082e34', '#0e4e56', '#1a7a82', '#36aab0', '#72d6d6', '#b8f4f0', '#effffc')
P_PEAU_S = pal('#2e3644', '#4a5462', '#6a7482', '#8c96a4', '#b0b8c4', '#d4dae2', '#eef2f6')
P_PERRUQUE = pal('#3a3642', '#58545f', '#78747f', '#9a96a2', '#bcb8c4', '#dcd8e2', '#f4f0f8')
P_VELOURS = pal('#040306', '#09070d', '#110e17', '#1a1622', '#25202f', '#332c40')
P_GLACE = pal('#0a0e14', '#141c26', '#202c3a', '#304052', '#465a70', '#64788e', '#90a4b8', '#c8d6e4')


def brocart(f):
    """Soie brochee : damas en losanges (fleurons plus clairs), semis de perles d'argent, galon d'argent en bas."""
    if not f.side:
        return
    for y in range(f.h):
        for x in range(f.w):
            u, v = (x + (y // 6) * 3) % 6, y % 6
            if (u == 3 and v in (1, 4)) or (v in (2, 3) and u in (2, 4)):
                f.px(x, y, P_SOIE[6])
            elif u == 3 and v in (2, 3):
                f.px(x, y, P_ARGENT[5])
    if f.h > 5:
        for x in range(f.w):
            f.px(x, f.h - 1, P_ARGENT[3])
            f.px(x, f.h - 2, P_ARGENT[5] if x % 2 else P_ARGENT[4])
            f.px(x, f.h - 3, P_SOIE[1])


def volants(f):
    """Volants de soie : bandes plissees (pli clair, creux sombre), bordure de dentelle festonnee."""
    if not f.side:
        return
    for y in range(f.h):
        for x in range(f.w):
            k = x % 4
            f.px(x, y, P_SOIE[6] if k == 0 else P_SOIE[5] if k == 1 else P_SOIE[3] if k == 2 else P_SOIE[2])
    for x in range(f.w):
        f.px(x, f.h - 1, P_DENTELLE[5] if x % 3 else P_DENTELLE[3])
        if f.h > 2 and x % 3 == 1:
            f.px(x, f.h - 2, P_DENTELLE[4])


def dentelle(f):
    """Dentelle fantome : resille de mailles claires sur fond bleute, motifs de fleurs, feston en bas."""
    for y in range(f.h):
        for x in range(f.w):
            if (x + y) % 4 == 0 or (x - y) % 4 == 0:
                f.px(x, y, P_DENTELLE[5])
            elif (x // 4 + y // 4) % 2 == 0 and x % 4 == 2 and y % 4 == 2:
                f.px(x, y, P_DENTELLE[6])
    if f.side:
        for x in range(f.w):
            if x % 4 in (1, 2):
                f.px(x, f.h - 1, P_DENTELLE[6])


def corset(f):
    """Corset : baleines verticales, laçage croise d'argent sur le devant, noeud de velours."""
    if not f.side:
        return
    for x in range(1, f.w, 4):
        for y in range(f.h):
            f.px(x, y, P_SOIE[6])
    if f.name == 'north':
        cx = f.w // 2
        for y in range(1, f.h - 1):
            f.px(cx, y, P_VELOURS[2])
            d = (y % 4) - 1.5
            for s in (-1, 1):
                xx = int(cx + s * (1 + abs(d)))
                if 0 <= xx < f.w:
                    f.px(xx, y, P_ARGENT[6] if y % 2 else P_ARGENT[4])


def plumes(f):
    """Plumes noires : rachis clair, barbes obliques, reflet bleu-vert."""
    cx = f.w // 2
    for y in range(f.h):
        for x in range(f.w):
            f.px(x, y, P_VELOURS[3] if (x + y) % 3 else P_VELOURS[5])
        f.px(cx, y, P_DENTELLE[2])
        if y % 3 == 0 and f.w > 2:
            f.px(0, y, P_SPECTRE[2])


def boucles(f):
    """Perruque poudree : rouleaux de boucles (bandes claires et sombres), poudre qui scintille."""
    for y in range(f.h):
        for x in range(f.w):
            k = y % 4
            f.px(x, y, P_PERRUQUE[5] if k == 0 else P_PERRUQUE[4] if k == 1 else P_PERRUQUE[3] if k == 2 else P_PERRUQUE[1])
    r = f.rng
    for _ in range(max(1, f.w * f.h // 30)):
        f.px(r.randrange(f.w), r.randrange(f.h), P_PERRUQUE[6])


def brume_spectre(f):
    """Ourlet qui se defait en brume : le bas du tissu devient une lueur spectrale dechiquetee."""
    if not f.side:
        return
    r = f.rng
    for x in range(f.w):
        top = f.h - 1 - r.randint(max(1, f.h // 3), max(2, f.h * 2 // 3))
        for y in range(max(0, top), f.h):
            t = (y - top) / max(1, f.h - top)
            f.px(x, y, P_SPECTRE[5] if t > 0.75 else P_SPECTRE[4] if t > 0.4 else P_SPECTRE[3], glow=t > 0.25)


def dorure(f):
    """Cadre dore : moulure (filet clair, gorge sombre), volutes et perles."""
    for y in range(f.h):
        for x in range(f.w):
            e = min(x, y, f.w - 1 - x, f.h - 1 - y)
            if e == 0:
                f.px(x, y, P_OR[2])
            elif e == 1:
                f.px(x, y, P_OR[5])
    if f.side and f.h >= 8:
        for y in range(3, f.h - 2, 5):
            cx = f.w // 2
            f.px(cx, y, P_OR[6])
            if cx + 1 < f.w:
                f.px(cx + 1, y + 1, P_OR[3])
            if cx - 1 >= 0:
                f.px(cx - 1, y + 1, P_OR[3])


def glace_miroir(f):
    """Glace ancienne : tain sombre, reflets obliques, piqures du tain."""
    for y in range(f.h):
        for x in range(f.w):
            d = (x + y * 0.6) % 14
            f.px(x, y, P_GLACE[6] if d < 1 else P_GLACE[5] if d < 2.5 else P_GLACE[3] if (x * 7 + y * 3) % 11 else P_GLACE[2])
    r = f.rng
    for _ in range(max(1, f.w * f.h // 40)):
        f.px(r.randrange(f.w), r.randrange(f.h), P_GLACE[1])


SOIE = Mat(P_SOIE, level=0.42, noise=0.2, scale=(2, 4), grad=0.3, up=0.18, down=-0.25, rim=0.2, decos=[brocart])
SOIE_NUE = Mat(P_SOIE, level=0.38, noise=0.22, scale=(2, 4), grad=0.3, up=0.18, down=-0.25, rim=0.18)
SOIE_VOLANTS = Mat(P_SOIE, level=0.45, noise=0.15, scale=(1, 3), grad=0.25, up=0.15, rim=0.2, decos=[volants])
SOIE_BRUME = Mat(P_SOIE, level=0.38, noise=0.22, scale=(2, 4), grad=0.3, up=0.18, down=-0.1, rim=0.18, decos=[brocart, brume_spectre])
CORSET = Mat(P_SOIE, level=0.48, noise=0.15, scale=(1, 3), grad=0.3, up=0.2, rim=0.22, decos=[corset])
DENTELLE = Mat(P_DENTELLE, level=0.45, noise=0.12, scale=1, grad=0.2, up=0.15, rim=0.2, decos=[dentelle])
DENTELLE_NUE = Mat(P_DENTELLE, level=0.55, noise=0.12, scale=1, grad=0.2, up=0.15, rim=0.2)
ARGENT = Mat(P_ARGENT, level=0.62, noise=0.15, scale=1, grad=0.35, up=0.25, rim=0.3)
SPECTRE = Mat(P_SPECTRE, level=0.66, noise=0.2, scale=1.5, grad=0.25, glow=True)
PEAU_S = Mat(P_PEAU_S, level=0.62, noise=0.1, scale=2, grad=0.25, up=0.15, down=-0.2, rim=0.15)
PERRUQUE = Mat(P_PERRUQUE, level=0.6, noise=0.15, scale=1, grad=0.25, up=0.2, rim=0.15, decos=[boucles])
PLUME = Mat(P_VELOURS, level=0.6, noise=0.1, scale=1, grad=0.2, rim=0.2, decos=[plumes])
VELOURS = Mat(P_VELOURS, level=0.6, noise=0.2, scale=(2, 3), grad=0.3, up=0.2, rim=0.2)
VELOURS_VOILE = Mat(P_VELOURS, level=0.55, noise=0.22, scale=(2, 4), grad=0.3, up=0.15, rim=0.18)
DORURE = Mat(P_OR, level=0.6, noise=0.18, scale=1, grad=0.35, up=0.25, rim=0.3, decos=[dorure])
GLACE = Mat(P_GLACE, level=0.5, noise=0.05, grad=0.2, decos=[glace_miroir])

C_YSO = {'K': (4, 3, 6), 'k': P_VELOURS[3], 'S': P_SPECTRE[7], 's': P_SPECTRE[5], 'e': P_SPECTRE[4], 'g': P_OR[4], 'G': P_OR[6],
         'l': P_SOIE[4], 'L': P_SOIE[6], 'p': P_PEAU_S[3], 'w': P_DENTELLE[6]}
GLOW_YSO = 'Sse'


# ================================================================================================ Temple de Jade (Jadeon)
P_JADE = pal('#03140c', '#062418', '#0b3a26', '#125436', '#1c7048', '#2a8e5c', '#43ad74', '#6ccb92', '#a4e8bc')
P_JADE_PALE = pal('#1e2e26', '#344a3e', '#4e6a5a', '#6c8c7a', '#8eae9a', '#b2ccba', '#d4e8d8', '#f0faf0')
P_SOIE_J = pal('#030c09', '#061612', '#0a221b', '#0f3026', '#153f32', '#1d5040', '#27644f')
P_CRAMOISI = pal('#1e0306', '#3a070c', '#5a0c14', '#7e141c', '#a42026', '#c83a34', '#e8604c')
P_ESPRIT_J = pal('#06301e', '#0e5a36', '#1c8e54', '#38c47a', '#7aeaaa', '#c4ffde', '#f2fff8')


def veines_jade(f):
    """Jade veine : longues veines claires sinueuses et nuages plus sombres dans la pierre, eclats translucides."""
    r = f.rng
    for _ in range(max(1, (f.w + f.h) // 9)):
        x, y = r.uniform(0, f.w), r.uniform(0, f.h)
        ang = r.uniform(0, math.pi)
        for k in range(r.randint(5, 14)):
            ang += r.uniform(-0.5, 0.5)
            x += math.cos(ang)
            y += math.sin(ang)
            xi, yi = int(x), int(y)
            if 0 <= xi < f.w and 0 <= yi < f.h:
                f.px(xi, yi, P_JADE[7] if k % 3 else P_JADE[8])
    for _ in range(max(0, f.w * f.h // 60)):
        f.px(r.randrange(f.w), r.randrange(f.h), P_JADE[2])


def veines_pales(f):
    """Jade blanc (nephrite) : veines vert d'eau tres douces, quelques points verts."""
    r = f.rng
    for _ in range(max(1, (f.w + f.h) // 12)):
        x, y = r.uniform(0, f.w), r.uniform(0, f.h)
        ang = r.uniform(0, math.pi)
        for k in range(r.randint(4, 10)):
            ang += r.uniform(-0.4, 0.4)
            x += math.cos(ang)
            y += math.sin(ang)
            if 0 <= int(x) < f.w and 0 <= int(y) < f.h:
                f.px(int(x), int(y), P_JADE[6] if k % 4 == 0 else P_JADE_PALE[6])


def ecailles_jade(f):
    """Armure de lamelles de jade : rangees d'ecailles arrondies (bord clair, ombre dessous), rivets d'or."""
    if not f.side:
        return
    for y in range(f.h):
        for x in range(f.w):
            row = y // 3
            u = (x + (2 if row % 2 else 0)) % 4
            v = y % 3
            if v == 2:
                f.px(x, y, P_JADE[1])
            elif v == 0 and u in (1, 2):
                f.px(x, y, P_JADE[7])
            elif u == 0:
                f.px(x, y, P_JADE[2])
    for x in range(2, f.w - 1, 6):
        f.px(x, 0, P_OR[5])


def nuages(f):
    """Soie imperiale : nuages porte-bonheur brodes d'or (spirales doubles) en semis, fond de damas."""
    if not f.side or f.w < 6 or f.h < 6:
        return
    cloud = ('.gg.gg.', 'g..g..g', 'g.gg.gg', '.g....g', '..gggg.')
    for oy in range(1, f.h - 5, 9):
        for ox in range(1 + (4 if (oy // 9) % 2 else 0), f.w - 6, 11):
            for dy, row in enumerate(cloud):
                for dx, ch in enumerate(row):
                    if ch == 'g':
                        f.px(ox + dx, oy + dy, P_OR[5] if (dx + dy) % 3 else P_OR[4])


def grecque(f):
    """Galon d'or a la grecque (meandre) sur l'ourlet, filet cramoisi au-dessus."""
    if not f.side or f.h < 6:
        return
    y0 = f.h - 4
    for x in range(f.w):
        f.px(x, y0 - 1, P_CRAMOISI[4])
        for dy in range(4):
            f.px(x, y0 + dy, P_OR[2])
        u = x % 6
        if u in (0, 1, 2, 3):
            f.px(x, y0, P_OR[5])
        if u == 3:
            for dy in range(4):
                f.px(x, y0 + dy, P_OR[5])
        if u in (3, 4, 5):
            f.px(x, y0 + 3, P_OR[5])
        if u == 0:
            f.px(x, y0 + 1, P_OR[5])
            f.px(x, y0 + 2, P_OR[5])
        if u == 1:
            f.px(x, y0 + 2, P_OR[5])


def perles_jade(f):
    """Cordon de perles : perles de jade et d'or en alternance, reflet sur chaque perle."""
    for y in range(f.h):
        k = y // 2
        c = (P_JADE[6], P_JADE[4]) if k % 3 else (P_OR[5], P_OR[3])
        for x in range(f.w):
            f.px(x, y, c[0] if y % 2 == 0 else c[1])
        if y % 2 == 0 and f.w > 1:
            f.px(0, y, P_JADE[8] if k % 3 else P_OR[6])


def petale_lotus(f):
    """Petale de lotus taille dans le jade : nervure centrale claire, pointe rosee, base sombre."""
    cx = f.w // 2
    for y in range(f.h):
        t = y / max(1, f.h - 1)
        for x in range(f.w):
            if abs(x - cx) <= 0 and f.side:
                f.px(x, y, P_JADE[7])
        if f.side and t < 0.25:
            for x in range(f.w):
                f.px(x, y, P_JADE_PALE[6] if (x + y) % 2 else P_CRAMOISI[6])


def disque_bi(f):
    """Disque bi : anneaux concentriques graves, semis de grains en relief, trou central sombre."""
    if f.side and f.name not in ('north', 'south'):
        return
    cx, cy = (f.w - 1) / 2, (f.h - 1) / 2
    R = min(f.w, f.h) / 2
    for y in range(f.h):
        for x in range(f.w):
            d = math.hypot(x - cx, y - cy) / R
            if d < 0.3:
                f.px(x, y, P_JADE[0])
            elif d < 0.38:
                f.px(x, y, P_OR[5])
            elif abs(d - 0.7) < 0.06 or d > 0.92:
                f.px(x, y, P_JADE[7])
            elif (x + y) % 3 == 0 and 0.45 < d < 0.88:
                f.px(x, y, P_JADE[6])


def cachet(f):
    """Dessous du sceau : caracteres graves qui luisent d'un vert d'esprit dans le jade rouge sombre."""
    if f.name != 'down':
        return
    for y in range(f.h):
        for x in range(f.w):
            e = min(x, y, f.w - 1 - x, f.h - 1 - y)
            if e == 1:
                f.px(x, y, P_ESPRIT_J[4], glow=True)
    glyphs = [((0, 0), (1, 0), (2, 0), (1, 1), (1, 2), (0, 3), (1, 3), (2, 3)), ((0, 0), (0, 1), (0, 2), (1, 1), (2, 1), (2, 2), (2, 3)),
              ((0, 1), (1, 0), (2, 1), (1, 2), (0, 3), (2, 3)), ((0, 0), (2, 0), (0, 1), (1, 1), (2, 1), (1, 2), (1, 3))]
    k = 0
    for oy in range(3, f.h - 5, 5):
        for ox in range(3, f.w - 4, 5):
            for dx, dy in glyphs[k % 4]:
                f.px(ox + dx, oy + dy, P_ESPRIT_J[5], glow=True)
            k += 1


JADE = Mat(P_JADE, level=0.55, noise=0.25, scale=2, grad=0.3, up=0.2, down=-0.25, rim=0.25, decos=[veines_jade])
JADE_SOMBRE = Mat(P_JADE, level=0.38, noise=0.25, scale=2, grad=0.3, up=0.2, down=-0.25, rim=0.22, decos=[veines_jade])
JADE_PALE = Mat(P_JADE_PALE, level=0.6, noise=0.12, scale=2, grad=0.25, up=0.15, down=-0.2, rim=0.18, decos=[veines_pales])
JADE_ECAILLES = Mat(P_JADE, level=0.52, noise=0.15, scale=(1, 2), grad=0.3, up=0.2, rim=0.22, decos=[ecailles_jade])
SOIE_JADE = Mat(P_SOIE_J, level=0.5, noise=0.2, scale=(2, 4), grad=0.3, up=0.18, down=-0.25, rim=0.2, decos=[nuages, grecque])
SOIE_JADE_NUE = Mat(P_SOIE_J, level=0.48, noise=0.22, scale=(2, 4), grad=0.3, up=0.18, down=-0.25, rim=0.18, decos=[nuages])
CRAMOISI = Mat(P_CRAMOISI, level=0.55, noise=0.18, scale=(1, 3), grad=0.3, up=0.2, rim=0.22)
PERLES_JADE = Mat(P_JADE, level=0.6, noise=0.0, grad=0.0, decos=[perles_jade])
LOTUS = Mat(P_JADE, level=0.56, noise=0.15, scale=(1, 2), grad=-0.35, up=0.2, rim=0.22, decos=[petale_lotus, veines_jade])
DISQUE_BI = Mat(P_JADE, level=0.5, noise=0.12, scale=1, grad=0.0, up=0.15, rim=0.25, decos=[disque_bi])
ESPRIT_J = Mat(P_ESPRIT_J, level=0.62, noise=0.2, scale=1.5, grad=0.25, glow=True)
SCEAU = Mat(P_JADE, level=0.5, noise=0.25, scale=2, grad=0.3, up=0.2, down=-0.6, rim=0.25, decos=[veines_jade, cachet])

C_JAD = {'K': (2, 8, 5), 'k': P_JADE[1], 'G': P_OR[6], 'g': P_OR[4], 'E': P_ESPRIT_J[6], 'e': P_ESPRIT_J[4], 'j': P_JADE[3],
         'J': P_JADE_PALE[3], 'r': P_CRAMOISI[4]}
GLOW_JAD = 'GEe'


# ================================================================================================ Laboratoire Corrompu (Alchimere)
P_VITRIOL = pal('#0c1802', '#1c3408', '#325a10', '#4e8416', '#74b41e', '#a2dc34', '#ccf466', '#f2ffb4')
P_BASE_V = pal('#10041c', '#22083a', '#3a1060', '#581c8a', '#7a32b4', '#a058d6', '#c890f0', '#eed2ff')
P_CHAIR = pal('#181214', '#2a2024', '#3e3034', '#544246', '#6e585a', '#8a726e', '#a88e86', '#c8b0a2')
P_VERRE = pal('#081214', '#10201f', '#1a302f', '#274644', '#38605c', '#507e78', '#7ca8a0', '#c0e0d8')


def bulles(f):
    """Liquide qui bout : bulles (anneau clair, coeur sombre) de tailles diverses, plus nombreuses vers le haut."""
    r = f.rng
    for _ in range(max(1, f.w * f.h // 26)):
        x, y = r.randrange(f.w), r.randrange(f.h)
        if r.random() > 0.35 + 0.65 * (1 - y / max(1, f.h)):
            continue
        big = r.random() < 0.3
        f.px(x, y, P_VITRIOL[7], glow=True)
        if big:
            for dx, dy in ((1, 0), (0, 1), (1, 1)):
                f.px(x + dx, y + dy, P_VITRIOL[6], glow=True)
            f.px(x + 2, y + 2, P_VITRIOL[3], glow=True)


def bulles_base(f):
    """Base violette qui bouillonne : memes bulles, en violet."""
    r = f.rng
    for _ in range(max(1, f.w * f.h // 26)):
        x, y = r.randrange(f.w), r.randrange(f.h)
        f.px(x, y, P_BASE_V[7], glow=True)
        if r.random() < 0.3:
            f.px(x + 1, y, P_BASE_V[6], glow=True)
            f.px(x, y + 1, P_BASE_V[6], glow=True)


def reflets_verre(f):
    """Verre de cuve : deux reflets obliques nets sur les faces de cote, bord du verre plus clair, graduations blanches a gauche."""
    if not f.side:
        return
    for k, off in enumerate((f.w // 5, f.w // 5 + 3)):
        for y in range(f.h):
            x = off + y // 3
            if 0 <= x < f.w and (k == 0 or y % 4 != 3):
                f.px(x, y, P_VERRE[7] if k == 0 else P_VERRE[6], a=255)
    for y in range(0, f.h):
        f.px(0, y, P_VERRE[6])
        f.px(f.w - 1, y, P_VERRE[3])


def graduations(f):
    """Graduations d'alchimiste sur le verre : traits courts tous les 2 texels, longs tous les 6, petit chiffre en point."""
    if f.name not in ('north', 'west') or f.h < 8:
        return
    x0 = f.w - 3
    for y in range(2, f.h - 1, 2):
        ln = 3 if y % 6 == 2 else 1
        for dx in range(ln):
            f.px(x0 + dx - ln + 1, y, P_VERRE[7], glow=True)


def embryon(f):
    """Ombre de l'homoncule recroqueville dans la cuve (face avant) : silhouette sombre, oeil qui luit."""
    if f.name != 'north' or f.w < 16:
        return
    rows = ['......kkkk......', '....kkkkkkkk....', '...kkkkkkkkkk...', '..kkkkkkYYkkkk..', '..kkkkkkYYkkkk..', '..kkkkkkkkkkk...',
            '...kkkkkkkkk....', '....kkkkkkkkk...', '...kkkkkkkkkkk..', '..kkkk..kkkkkkk.', '..kkk....kkkkkk.', '..kkk.....kkkkk.',
            '...kkk....kkkk..', '....kkkkkkkkk...', '.....kkkkkkk....', '.......kkk......']
    x0, y0 = (f.w - 16) // 2, max(1, (f.h - 16) // 2)
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == 'k':
                f.px(x0 + i, y0 + j, P_VITRIOL[2], glow=True)
            elif ch == 'Y':
                f.px(x0 + i, y0 + j, P_VITRIOL[7], glow=True)


def rivets(f):
    """Bandes de laiton rivetees : rivets clairs (ombre dessous) le long des bords haut et bas."""
    if not f.side:
        return
    for x in range(1, f.w - 1, 3):
        for y in (1, f.h - 2):
            if 0 < y < f.h - 1:
                f.px(x, y, P_LAITON[6])
                f.px(x, y + 1, P_LAITON[1])


def symboles(f):
    """Symboles alchimiques graves qui luisent d'un vert acide : soufre, mercure, sel, triangle de l'eau, en frise."""
    if not f.side or f.h < 7 or f.w < 7:
        return
    glyphs = [('..g..', '.g.g.', 'ggggg', '..g..', '.ggg.', '..g..'), ('g...g', '.ggg.', 'g...g', 'g...g', '.ggg.', '..g..'),
              ('.ggg.', 'g...g', 'ggggg', 'g...g', '.ggg.', '.....'), ('ggggg', '.g.g.', '.g.g.', '..g..', '..g..', '.....')]
    y0 = (f.h - 6) // 2
    k = 0
    for x0 in range(1, f.w - 5, 8):
        for j, row in enumerate(glyphs[k % 4]):
            for i, ch in enumerate(row):
                if ch == 'g':
                    f.px(x0 + i, y0 + j, P_VITRIOL[6], glow=True)
        k += 1


def veines_chair(f):
    """Chair d'homoncule : veines vert acide qui luisent sous la peau translucide, pustules."""
    r = f.rng
    for _ in range(max(1, (f.w + f.h) // 14)):
        x, y = r.uniform(0, f.w), r.uniform(0, f.h)
        ang = r.uniform(0, math.pi * 2)
        for k in range(r.randint(3, 9)):
            ang += r.uniform(-0.7, 0.7)
            x += math.cos(ang)
            y += math.sin(ang)
            f.px(int(x), int(y), P_VITRIOL[4] if k % 3 else P_VITRIOL[5], glow=k % 3 == 0)
    for _ in range(max(0, f.w * f.h // 70)):
        x, y = r.randrange(f.w), r.randrange(f.h)
        f.px(x, y, P_CHAIR[7])
        f.px(x, y + 1, P_CHAIR[1])


def coulures_acide(f):
    """Coulures d'acide : filets verts luisants qui descendent depuis le haut, goutte plus claire au bout."""
    if not f.side:
        return
    r = f.rng
    for _ in range(max(1, f.w // 3)):
        x = r.randrange(f.w)
        ln = r.randint(2, max(3, f.h * 2 // 3))
        for y in range(ln):
            f.px(x, y, P_VITRIOL[4], glow=y % 3 == 0)
        f.px(x, ln, P_VITRIOL[6], glow=True)


def jauge(f):
    """Jauge de reservoir (face avant) : cadran de laiton, aiguille dans le rouge."""
    if f.name != 'north' or f.w < 7 or f.h < 7:
        return
    cx, cy = f.w // 2, f.h // 3
    for a in range(0, 360, 20):
        x, y = cx + round(math.cos(math.radians(a)) * 2.6), cy + round(math.sin(math.radians(a)) * 2.6)
        f.px(x, y, P_LAITON[5])
    for k in range(3):
        f.px(cx + k, cy - k, (220, 40, 30))
    f.px(cx, cy, P_LAITON[6])


def etiquettes(f):
    """Fioles : verre colore (acide, base, sang, mercure) en bandes, etiquettes de papier jauni, bouchon de liege."""
    cols = (P_VITRIOL[5], P_BASE_V[5], (190, 40, 40), (200, 210, 220))
    for y in range(f.h):
        for x in range(f.w):
            c = cols[(x // 2) % 4]
            if y < 2:
                f.px(x, y, (130, 92, 54))
            elif y in (4, 5) and x % 2 == 0:
                f.px(x, y, (226, 212, 170))
            else:
                f.px(x, y, c, glow=y > 5)


VITRIOL = Mat(P_VITRIOL, level=0.55, noise=0.25, scale=2, grad=0.35, up=0.25, glow=True, decos=[bulles])
VITRIOL_CUVE = Mat(P_VITRIOL, level=0.5, noise=0.22, scale=2, grad=0.4, up=0.25, glow=True, decos=[bulles, embryon, reflets_verre, graduations])
BASE_V = Mat(P_BASE_V, level=0.55, noise=0.25, scale=2, grad=0.35, up=0.25, glow=True, decos=[bulles_base, reflets_verre])
CHAIR = Mat(P_CHAIR, level=0.58, noise=0.25, scale=2, grad=0.3, up=0.2, down=-0.25, rim=0.15, decos=[veines_chair])
CHAIR_SOMBRE = Mat(P_CHAIR, level=0.42, noise=0.3, scale=2, grad=0.3, up=0.2, down=-0.25, rim=0.12, decos=[veines_chair])
VERRE = Mat(P_VERRE, level=0.45, noise=0.06, scale=2, grad=0.3, up=0.2, rim=0.25, decos=[reflets_verre])
LAITON_RIVETS = Mat(P_LAITON, level=0.52, noise=0.2, scale=2, grad=0.35, up=0.2, rim=0.3,
                    decos=[blotches(0.4, ((60, 110, 90), (40, 90, 80)), (0.5, 1.1)), rivets])
LAITON_SYMBOLES = Mat(P_LAITON, level=0.5, noise=0.2, scale=2, grad=0.35, up=0.2, rim=0.3, decos=[symboles, rivets])
LAITON_SALE = Mat(P_LAITON, level=0.45, noise=0.25, scale=2, grad=0.35, up=0.2, rim=0.28,
                  decos=[blotches(0.8, ((60, 110, 90), (40, 90, 80), P_VITRIOL[3]), (0.6, 1.4)), coulures_acide])
FER_ALC = Mat(P_FER, level=0.48, noise=0.22, scale=2, grad=0.3, rim=0.25, decos=[blotches(0.6, (P_VITRIOL[2], P_VITRIOL[3]), (0.6, 1.4)), coulures_acide])
RESERVOIR_A = Mat(P_VITRIOL, level=0.52, noise=0.2, scale=2, grad=0.35, up=0.25, glow=True, decos=[bulles, reflets_verre, jauge])
RESERVOIR_B = Mat(P_BASE_V, level=0.52, noise=0.2, scale=2, grad=0.35, up=0.25, glow=True, decos=[bulles_base, reflets_verre, jauge])
FIOLES = Mat(P_VITRIOL, level=0.5, noise=0.0, grad=0.0, decos=[etiquettes])
LENTILLE = Mat(P_VITRIOL, level=0.8, noise=0.1, scale=1, grad=0.3, glow=True)

C_ALC = {'K': (6, 10, 4), 'k': P_LAITON[1], 'L': P_LAITON[6], 'l': P_LAITON[4], 'Y': P_VITRIOL[7], 'y': P_VITRIOL[5], 'v': P_VITRIOL[3],
         'r': (200, 40, 30), 'c': P_CHAIR[2], 'C': P_CHAIR[5], 'w': (230, 236, 220)}
GLOW_ALC = 'Yyv'


# ================================================================================================ Temple Englouti (Thalassar)
P_ABYSSE = pal('#020a12', '#04141f', '#08202f', '#0e3042', '#164358', '#205870', '#2e7088', '#4890a6')
P_VENTRE = pal('#1a2a2c', '#2e4446', '#46605e', '#647e78', '#86a096', '#aac2b2', '#d0e2d0')
P_BIOLUM = pal('#022a30', '#05505a', '#0a8090', '#1ab4c4', '#52e2ee', '#a8fcff', '#ecffff')
P_NAGEOIRE = pal('#06121c', '#0c2232', '#14364a', '#1e4c64', '#2c6680', '#40849c', '#64a8bc')
P_DENT = pal('#4a4636', '#7a7460', '#aaa48c', '#d2ccb2', '#f2eedc')


def ecailles_abysse(f):
    """Ecailles de leviathan : ecailles imbriquees (arc clair en haut, ombre en croissant dessous), semis rare de points
    bioluminescents."""
    if not f.side:
        return
    for y in range(f.h):
        for x in range(f.w):
            row = y // 3
            u = (x + (2 if row % 2 else 0)) % 4
            v = y % 3
            c = f.get(x, y)
            if v == 0 and u in (1, 2):
                f.px(x, y, ek.mul(c, 1.28))
            elif (v == 2 and u in (0, 3)) or (v == 1 and u == 0):
                f.px(x, y, ek.mul(c, 0.72))
    r = f.rng
    for _ in range(f.w * f.h // 160):
        f.px(r.randrange(f.w), r.randrange(f.h), P_BIOLUM[4], glow=True)


def lignes_laterales(f):
    """Ligne laterale : rangee de points lumineux cyan le long du flanc (comme les poissons des abysses)."""
    if not f.side or f.name in ('north', 'south'):
        return
    y = f.h // 2
    for x in range(1, f.w - 1, 4):
        f.px(x, y, P_BIOLUM[4], glow=True)


def ventre_plaques(f):
    """Ventre : plaques transversales claires (comme un serpent), striees."""
    for y in range(f.h):
        if y % 4 == 3:
            for x in range(f.w):
                f.px(x, y, P_VENTRE[1])
        elif y % 4 == 0:
            for x in range(f.w):
                f.px(x, y, P_VENTRE[5])


def rayons_nageoire(f):
    """Nageoire : rayons osseux un peu plus sombres, membrane translucide entre eux, liseré luminescent sur le seul bord
    exterieur (face du haut)."""
    if not f.side:
        if f.name == 'up':
            for x in range(f.w):
                for y in range(f.h):
                    f.px(x, y, P_BIOLUM[3], glow=True)
        return
    for x in range(f.w):
        if x % 3 == 0:
            for y in range(f.h):
                f.px(x, y, ek.mul(f.get(x, y), 0.7))


def dents(f):
    """Rangee de crocs : pointes claires sur fond sombre."""
    for x in range(f.w):
        for y in range(f.h):
            if (x % 3 == 1 and y < f.h) or (x % 3 != 1 and y < f.h // 2):
                f.px(x, y, P_DENT[4 if y < f.h // 2 else 3])
            else:
                f.px(x, y, (8, 4, 6))


def gueule(f):
    """Interieur de la gueule : chair sombre rouge, lueur au fond."""
    for y in range(f.h):
        for x in range(f.w):
            f.px(x, y, (60, 12, 20) if (x + y) % 3 else (90, 20, 30))
    f.px(f.w // 2, f.h // 2, P_BIOLUM[5], glow=True)


def gravures_temple(f):
    """Or du temple englouti : frise de vagues gravee, perles de nacre, vert-de-gris dans les creux."""
    if not f.side or f.h < 5:
        return
    for x in range(f.w):
        y = 2 + round(math.sin(x * 0.9) * 1.2)
        f.px(x, y, P_OR[2])
        f.px(x, y + 1, P_OR[6])
    for x in range(1, f.w - 1, 5):
        f.px(x, f.h - 2, (226, 236, 232))
    for x in range(0, f.w, 7):
        f.px(x, f.h - 1, (60, 120, 100))


ABYSSE = Mat(P_ABYSSE, level=0.55, noise=0.2, scale=(1, 2), grad=0.35, up=0.25, down=-0.3, rim=0.25, decos=[ecailles_abysse, lignes_laterales])
ABYSSE_DOS = Mat(P_ABYSSE, level=0.42, noise=0.22, scale=(1, 2), grad=0.3, up=0.25, down=-0.3, rim=0.22, decos=[ecailles_abysse, barnacles(0.5)])
VENTRE = Mat(P_VENTRE, level=0.55, noise=0.15, scale=(1, 2), grad=0.25, up=0.15, rim=0.15, decos=[ventre_plaques])
NAGEOIRE = Mat(P_NAGEOIRE, level=0.55, noise=0.15, scale=(1, 3), grad=0.4, up=0.2, rim=0.25, decos=[rayons_nageoire])
BIOLUM_T = Mat(P_BIOLUM, level=0.62, noise=0.2, scale=1.5, grad=0.25, glow=True)
DENTS = Mat(P_DENT, level=0.6, noise=0.0, grad=0.0, decos=[dents])
GUEULE = Mat(P_DENT, level=0.5, noise=0.0, grad=0.0, decos=[gueule])
OR_TEMPLE = Mat(P_OR, level=0.58, noise=0.18, scale=1, grad=0.35, up=0.25, rim=0.3, decos=[gravures_temple, blotches(0.4, ((60, 120, 100), (40, 96, 84)), (0.5, 1.0))])
CORAIL_T = Mat(P_CORAIL_ROUGE, level=0.6, noise=0.3, scale=1, grad=0.3, up=0.25, rim=0.2)

C_THA = {'K': (2, 6, 10), 'k': P_ABYSSE[1], 'E': P_BIOLUM[6], 'e': P_BIOLUM[4], 'b': P_BIOLUM[2], 'G': P_OR[6], 'g': P_OR[4], 'w': P_DENT[4]}
GLOW_THA = 'Eeb'


def remous(f):
    """Bulle d'abysse : volutes d'eau sombre qui tournent, ecume claire, points lumineux en suspension."""
    for y in range(f.h):
        for x in range(f.w):
            v = math.sin(x * 0.55 + y * 0.35) + math.sin(y * 0.8 - x * 0.2)
            if v > 1.55:
                f.px(x, y, P_BIOLUM[4], glow=True)
            elif v > 1.25:
                f.px(x, y, P_BIOLUM[2], glow=True)
    r = f.rng
    for _ in range(max(1, f.w * f.h // 90)):
        f.px(r.randrange(f.w), r.randrange(f.h), P_BIOLUM[6], glow=True)


EAU_ABYSSE = Mat(P_ABYSSE, level=0.65, noise=0.25, scale=2, grad=0.3, up=0.25, rim=0.35, decos=[remous])
COEUR_ABYSSE = Mat(P_BIOLUM, level=0.75, noise=0.15, scale=1.5, grad=0.2, glow=True)


# ================================================================================================ Bibliotheque Arcanique (Palimpseste)
P_RELIURE = pal('#12061c', '#220c32', '#34144a', '#4a1e64', '#60307e', '#7a4698', '#9864b2')
P_RELIURE_B = pal('#060a1c', '#0c1434', '#16224e', '#22346a', '#304886', '#4460a2', '#6080bc')
P_RELIURE_R = pal('#1a0606', '#320c0c', '#4c1414', '#661e1c', '#822c26', '#9e3e34', '#ba5848')
P_PAGE = pal('#4a3e2a', '#6e604a', '#958668', '#b8a986', '#d4c7a4', '#e8dec2', '#f6f0de')
P_ARCANE = pal('#0a0a30', '#16185e', '#2a2c96', '#4a4ccc', '#7080ff', '#a8b8ff', '#e4ecff')
P_ENCRE = pal('#020208', '#06061a', '#0c0e2c', '#161a42', '#22285c')


def tranche_pages(f):
    """Tranche d'un livre : feuillets serres (lignes fines claires et sombres), bords un peu jaunis."""
    if not f.side:
        return
    horiz = f.name in ('north', 'south', 'east', 'west')
    for y in range(f.h):
        for x in range(f.w):
            c = f.get(x, y)
            if y % 2 == 1:
                f.px(x, y, ek.mul(c, 0.82))
    for x in range(f.w):
        f.px(x, 0, P_PAGE[2])
        f.px(x, f.h - 1, P_PAGE[2])


def reliure_or(f):
    """Plat de reliure : cuir grene, filet d'or a 1 px du bord, fleurons d'or aux coins."""
    if f.w < 5 or f.h < 4:
        return
    for x in range(1, f.w - 1):
        f.px(x, 1, P_OR[4])
        f.px(x, f.h - 2, P_OR[3])
    for y in range(1, f.h - 1):
        f.px(1, y, P_OR[4])
        f.px(f.w - 2, y, P_OR[3])
    for (x, y) in ((0, 0), (f.w - 1, 0), (0, f.h - 1), (f.w - 1, f.h - 1), (1, 0), (0, 1), (f.w - 2, 0), (f.w - 1, 1), (0, f.h - 2), (1, f.h - 1),
                   (f.w - 1, f.h - 2), (f.w - 2, f.h - 1)):
        f.px(x, y, P_OR[5])


def dos_livre(f):
    """Dos de livre : nerfs d'or en relief, petite piece de titre."""
    if not f.side:
        return
    for y in range(f.h):
        for x in range(f.w):
            if x % 6 in (0,):
                f.px(x, y, P_OR[4] if y % 2 else P_OR[3])
    if f.w > 10 and f.h > 4:
        for x in range(f.w // 2 - 3, f.w // 2 + 3):
            for y in range(1, f.h - 1):
                f.px(x, y, P_RELIURE_R[3])
            f.px(x, f.h // 2, P_OR[5])


def lignes_texte(f):
    """Page ecrite : lignes de texte a l'encre (traits courts irreguliers), lettrine rouge, quelques runes qui luisent."""
    r = f.rng
    for y in range(1, f.h - 1, 2):
        x = 1
        while x < f.w - 1:
            ln = r.randrange(1, 4)
            for k in range(ln):
                if x + k < f.w - 1:
                    f.px(x + k, y, P_ENCRE[3] if r.random() < 0.8 else P_PAGE[1])
            x += ln + 1
    if f.w > 4 and f.h > 4:
        f.px(1, 1, P_RELIURE_R[5])
        f.px(2, 1, P_RELIURE_R[4])
    for _ in range(max(1, f.w * f.h // 120)):
        f.px(r.randrange(f.w), r.randrange(f.h), P_ARCANE[5], glow=True)


def runes_arcanes(f):
    """Runes arcanes gravees qui luisent (petits glyphes)."""
    if not f.side or f.w < 5:
        return
    r = f.rng
    for gx in range(1, f.w - 3, 5):
        gy = r.randrange(0, max(1, f.h - 3))
        pts = r.choice([[(0, 0), (1, 0), (2, 0), (1, 1), (1, 2)], [(0, 0), (0, 1), (0, 2), (1, 1), (2, 0), (2, 2)], [(1, 0), (0, 1), (2, 1), (1, 2)],
                        [(0, 0), (1, 1), (2, 2), (0, 2), (2, 0)]])
        for (dx, dy) in pts:
            f.px(gx + dx, gy + dy, P_ARCANE[5], glow=True)


def ruban(f):
    """Signet de soie rouge : brillance au milieu, bout fourchu."""
    for y in range(f.h):
        for x in range(f.w):
            f.px(x, y, P_RELIURE_R[5] if x == f.w // 2 else P_RELIURE_R[4])
    if f.h > 2:
        f.clear(f.w // 2, f.h - 1)


def encre_coulures(f):
    """Encre qui coule : traits noirs-bleus qui descendent, gouttes qui brillent un peu."""
    if not f.side:
        return
    r = f.rng
    for _ in range(max(1, f.w // 3)):
        x = r.randrange(f.w)
        ln = r.randrange(1, max(2, f.h // 2))
        for y in range(ln):
            f.px(x, y, P_ENCRE[2])
        f.px(x, ln, P_ARCANE[3], glow=True)


def flamme_arcane(f):
    """Flamme arcane des chandelles : coeur blanc bleute, bord bleu-violet."""
    cx = (f.w - 1) / 2
    for y in range(f.h):
        for x in range(f.w):
            f.px(x, y, P_ARCANE[6] if abs(x - cx) < 0.6 and y > f.h // 3 else P_ARCANE[4], glow=True)


RELIURE = Mat(P_RELIURE, level=0.5, noise=0.25, scale=1, grad=0.3, up=0.2, rim=0.25, decos=[reliure_or])
RELIURE_B = Mat(P_RELIURE_B, level=0.5, noise=0.25, scale=1, grad=0.3, up=0.2, rim=0.25, decos=[reliure_or])
RELIURE_R = Mat(P_RELIURE_R, level=0.5, noise=0.25, scale=1, grad=0.3, up=0.2, rim=0.25, decos=[reliure_or])
RELIURE_DOS = Mat(P_RELIURE, level=0.5, noise=0.25, scale=1, grad=0.3, up=0.2, rim=0.25, decos=[dos_livre])
RELIURE_RUNES = Mat(P_RELIURE_B, level=0.45, noise=0.25, scale=1, grad=0.3, up=0.2, rim=0.25, decos=[runes_arcanes, encre_coulures])
PAGES = Mat(P_PAGE, level=0.62, noise=0.12, scale=(1, 2), grad=0.25, up=0.2, rim=0.1, decos=[tranche_pages])
PAGE_ECRITE = Mat(P_PAGE, level=0.7, noise=0.1, scale=2, grad=0.2, up=0.1, decos=[lignes_texte])
ARCANE = Mat(P_ARCANE, level=0.65, noise=0.2, scale=1.5, grad=0.25, glow=True)
ENCRE = Mat(P_ENCRE, level=0.6, noise=0.2, scale=1, grad=0.2, rim=0.2, decos=[encre_coulures])
RUBAN = Mat(P_RELIURE_R, level=0.6, noise=0.0, grad=0.0, decos=[ruban])
FLAMME_ARC = Mat(P_ARCANE, level=0.7, noise=0.1, grad=0.0, glow=True, decos=[flamme_arcane])

C_PAL = {'K': (4, 4, 12), 'E': P_ARCANE[6], 'e': P_ARCANE[4], 'b': P_ARCANE[2], 'G': P_OR[6], 'g': P_OR[4], 'r': P_RELIURE_R[4], 'w': P_PAGE[6]}
GLOW_PAL = 'Eeb'


# ================================================================================================ Colisee de Marbre (Invictus)
P_MARBRE = pal('#3e3a36', '#625c56', '#87807a', '#aba49c', '#c9c2b8', '#e0dad0', '#f0ece4', '#fbf8f2')
P_MARBRE_V = pal('#5a5450', '#7a726c', '#9a928a')
P_KINTSUGI = pal('#5a3a08', '#a06c14', '#e0a830', '#ffd860', '#fff4c0')
P_POURPRE = pal('#1c0406', '#34080c', '#520e14', '#741a1e', '#962a28', '#b84034', '#d65c48')
P_SABLE = pal('#5a4628', '#7e6640', '#a08458', '#c0a476', '#dcc494')


def veines_marbre(f):
    """Marbre de Carrare : veines grises qui serpentent, certaines doublees, quelques points plus sombres."""
    r = f.rng
    for _ in range(max(1, (f.w + f.h) // 10)):
        x, y = r.uniform(0, f.w), r.uniform(0, f.h)
        ang = r.uniform(0, math.pi)
        col = P_MARBRE_V[r.randrange(3)]
        for k in range(r.randint(5, 14)):
            ang += r.uniform(-0.45, 0.45)
            x += math.cos(ang)
            y += math.sin(ang)
            if 0 <= int(x) < f.w and 0 <= int(y) < f.h:
                f.px(int(x), int(y), col)


def kintsugi(n=1.0):
    """Felures du marbre recousues d'or qui luit (l'ichor du champion) : traits brises en zigzag, eclats aux noeuds."""
    def deco(f):
        r = f.rng
        for _ in range(int(max(0, (f.w * f.h) / 130 * n + r.random()))):
            x, y = r.randrange(f.w), r.randrange(f.h)
            dx, dy = r.choice(((1, 0), (0, 1), (1, 1), (1, -1)))
            for k in range(r.randint(3, 9)):
                if not (0 <= x < f.w and 0 <= y < f.h):
                    break
                f.px(x, y, P_KINTSUGI[3] if k % 3 else P_KINTSUGI[4], glow=True)
                if r.random() < 0.35:
                    dx, dy = (dy, dx) if r.random() < 0.5 else (dx, -dy if dy else 1)
                x += dx
                y += dy
    return deco


def muscles(f):
    """Torse sculpte : sillons des pectoraux et des abdominaux (ombre sous chaque relief, arete claire au-dessus)."""
    if f.name != 'north' or f.w < 12 or f.h < 12:
        return
    cx = f.w // 2
    for y in range(f.h):
        f.px(cx, y, P_MARBRE[3])
    py = f.h // 3
    for x in range(2, f.w - 2):
        f.px(x, py, P_MARBRE[3])
        f.px(x, py - 1, P_MARBRE[6])
    for k in range(3):
        y = py + 4 + k * 4
        if y < f.h - 2:
            for x in list(range(cx - 6, cx - 1)) + list(range(cx + 2, cx + 7)):
                if 0 <= x < f.w:
                    f.px(x, y, P_MARBRE[3])


def lamelles_bronze(f):
    """Manica : brassard de lamelles de bronze qui se chevauchent (bord clair, ombre dessous), rivets."""
    if not f.side:
        return
    for y in range(f.h):
        v = y % 3
        for x in range(f.w):
            if v == 2:
                f.px(x, y, P_BRONZE[1])
            elif v == 0:
                f.px(x, y, P_BRONZE[6])
    for y in range(0, f.h, 3):
        for x in range(1, f.w, 4):
            f.px(x, y + 1 if y + 1 < f.h else y, P_BRONZE[7])


def crin(f):
    """Cimier de crin teint en pourpre : meches verticales, pointes plus claires."""
    r = f.rng
    for x in range(f.w):
        tone = r.choice((3, 4, 4, 5))
        for y in range(f.h):
            f.px(x, y, P_POURPRE[tone - (1 if y > f.h * 0.7 else 0)])
        if r.random() < 0.4:
            f.px(x, 0, P_POURPRE[6])


def grille_casque(f):
    """Visiere a grille du casque de murmillon : barreaux de bronze, trous sombres, deux yeux d'or qui brulent."""
    if f.name != 'north':
        return
    for y in range(f.h):
        for x in range(f.w):
            if x % 3 == 0 or y % 3 == 0:
                f.px(x, y, P_BRONZE[5])
            else:
                f.px(x, y, (12, 8, 6))
    ey = f.h // 2 - 1
    for cx in (f.w // 2 - 3, f.w // 2 + 2):
        for dx in (0, 1):
            f.px(cx + dx, ey, P_KINTSUGI[4], glow=True)
            f.px(cx + dx, ey + 1, P_KINTSUGI[3], glow=True)


def bouclier_lion(f):
    """Scutum : planches peintes de pourpre, bordure de bronze, eclairs d'or croises et rivets (le blason est un tampon)."""
    if f.name not in ('north', 'south'):
        return
    for x in range(f.w):
        for y in (0, 1, f.h - 2, f.h - 1):
            f.px(x, y, P_BRONZE[5] if y in (0, f.h - 1) else P_BRONZE[3])
    for y in range(f.h):
        for x in (0, 1, f.w - 2, f.w - 1):
            f.px(x, y, P_BRONZE[5] if x in (0, f.w - 1) else P_BRONZE[3])
    if f.name == 'north' and f.h > 16:
        for y in (5, f.h - 6):                                         # bandes d'or en travers, haut et bas
            for x in range(2, f.w - 2):
                f.px(x, y, P_OR[4])
                f.px(x, y + 1, P_OR[2])


def drape(f):
    """Cape pourpre dechiree : plis verticaux, ourlet effiloche (quelques pixels retires en bas)."""
    r = f.rng
    for x in range(f.w):
        if x % 4 == 0:
            for y in range(f.h):
                f.px(x, y, ek.mul(f.get(x, y), 0.8))
    for x in range(f.w):
        for y in range(f.h - r.choice((0, 0, 1, 2, 3)), f.h):
            f.clear(x, y)


def lanieres(f):
    """Lanieres de cuir (sandales, bracelets) : bandes croisees, coutures claires."""
    if not f.side:
        return
    for y in range(f.h):
        for x in range(f.w):
            if (x + y) % 4 == 0 or (x - y) % 4 == 0:
                f.px(x, y, P_CUIR[5])


MARBRE = Mat(P_MARBRE, level=0.66, noise=0.12, scale=3, grad=0.3, up=0.15, rim=0.2, decos=[veines_marbre, kintsugi(0.8)])
MARBRE_TORSE = Mat(P_MARBRE, level=0.66, noise=0.12, scale=3, grad=0.3, up=0.15, rim=0.2, decos=[veines_marbre, muscles, kintsugi(1.2)])
MARBRE_LISSE = Mat(P_MARBRE, level=0.7, noise=0.1, scale=3, grad=0.25, up=0.15, rim=0.2, decos=[veines_marbre])
BRONZE_LAM = Mat(P_BRONZE, level=0.55, noise=0.18, scale=2, grad=0.3, up=0.2, rim=0.3, decos=[lamelles_bronze])
BRONZE_POLI = Mat(P_BRONZE, level=0.6, noise=0.15, scale=2, grad=0.35, up=0.25, rim=0.35)
CASQUE_GRILLE = Mat(P_BRONZE, level=0.55, noise=0.15, scale=2, grad=0.3, up=0.2, rim=0.3, decos=[grille_casque])
CRIN = Mat(P_POURPRE, level=0.55, noise=0.1, grad=0.2, decos=[crin])
POURPRE = Mat(P_POURPRE, level=0.5, noise=0.2, scale=(1, 3), grad=0.25, up=0.15, rim=0.2, decos=[drape])
SCUTUM = Mat(P_POURPRE, level=0.52, noise=0.18, scale=(4, 1), grad=0.2, up=0.15, rim=0.2, decos=[bouclier_lion])
CUIR_SANGLE = Mat(P_CUIR, level=0.5, noise=0.2, scale=(2, 1), grad=0.2, up=0.1, rim=0.15, decos=[lanieres])
LAME = Mat(pal('#3a3c42', '#5e626a', '#8c9098', '#b8bcc4', '#dfe2e8', '#f6f8fc'), level=0.62, noise=0.08, scale=(1, 4), grad=0.35, up=0.3, rim=0.35)
KINTSUGI = Mat(P_KINTSUGI, level=0.7, noise=0.15, grad=0.2, glow=True)

C_INV = {'K': (10, 6, 4), 'G': P_OR[6], 'g': P_OR[4], 'd': P_OR[2], 'L': P_KINTSUGI[4], 'l': P_KINTSUGI[3], 'r': P_POURPRE[4], 'w': P_MARBRE[7]}
GLOW_INV = 'Ll'


# ================================================================================================ Tour de l'Horloge (le Grand Cadran)
P_NOYER = pal('#140a06', '#22120a', '#341c10', '#482818', '#5e3620', '#76482a', '#8e5c36')
P_EMAIL = pal('#7e7664', '#a29a84', '#c4bca4', '#ded6be', '#efe8d2', '#fbf6e6')
P_AMBRE = pal('#5a1c02', '#a03a06', '#e06a10', '#ff9a28', '#ffc85a', '#fff0b0')


def marqueterie(f):
    """Caisse d'horloge en noyer laque : veinage vertical, filet de laiton incruste a 2 px du bord (faces laterales)."""
    r = f.rng
    for x in range(f.w):
        if r.random() < 0.3:
            for y in range(f.h):
                if r.random() < 0.8:
                    f.px(x, y, ek.mul(f.get(x, y), 0.86))
    if f.side and f.w >= 8 and f.h >= 8:
        for x in range(2, f.w - 2):
            f.px(x, 2, P_LAITON[5])
            f.px(x, f.h - 3, P_LAITON[4])
        for y in range(2, f.h - 2):
            f.px(2, y, P_LAITON[5])
            f.px(f.w - 3, y, P_LAITON[4])


def cadran_email(f):
    """Cadran d'email ivoire : cercle des minutes, douze index des heures (doubles a XII, III, VI, IX), petit cadran des
    secondes en bas, deux yeux de braise qui brulent dans les guichets des phases de lune."""
    if f.name != 'north':
        return
    cx, cy = (f.w - 1) / 2, (f.h - 1) / 2
    R = min(f.w, f.h) / 2 - 0.6
    for y in range(f.h):
        for x in range(f.w):
            d = math.hypot(x - cx, y - cy)
            if d > R + 0.4:
                f.px(x, y, P_LAITON[3])
            elif d > R - 0.8:
                f.px(x, y, (34, 26, 20))
            elif abs(d - (R - 2.4)) < 0.45:
                f.px(x, y, P_EMAIL[1])
    for k in range(12):
        a = math.radians(k * 30 - 90)
        big = k % 3 == 0
        for t in ([R - 2.0, R - 3.0, R - 4.0, R - 5.0] if big else [R - 2.0, R - 3.0]):
            x, y = cx + math.cos(a) * t, cy + math.sin(a) * t
            f.px(round(x), round(y), (28, 22, 18))
            if big:
                ox, oy = -math.sin(a), math.cos(a)
                f.px(round(x + ox), round(y + oy), (28, 22, 18))
    sx, sy = cx, cy + R * 0.48
    for k in range(16):
        a = k / 16 * math.pi * 2
        f.px(round(sx + math.cos(a) * 2.2), round(sy + math.sin(a) * 2.2), P_EMAIL[1])
    for ex in (cx - R * 0.42, cx + R * 0.42):
        ey = cy - R * 0.22
        for dx in (-1, 0, 1):
            for dy in (-1, 0):
                f.px(round(ex + dx), round(ey + dy), P_AMBRE[4] if dy == 0 and dx == 0 else P_AMBRE[3], glow=True)
        f.px(round(ex - 2), round(ey - 1), (40, 28, 20))
        f.px(round(ex + 2), round(ey - 1), (40, 28, 20))


def dents_engrenage(f):
    """Laiton d'engrenage : bord des dents plus sombre, traces d'usure claires."""
    r = f.rng
    if f.side:
        for x in range(f.w):
            f.px(x, 0, P_LAITON[6])
            f.px(x, f.h - 1, P_LAITON[1])
    for _ in range(max(1, f.w * f.h // 40)):
        f.px(r.randrange(f.w), r.randrange(f.h), P_LAITON[6])


def braises(f):
    """Ouies de la chaudiere : fentes horizontales ou rougeoie le feu qui fait tourner le mecanisme."""
    if not f.side or f.h < 6:
        return
    for y in range(3, f.h - 3, 3):
        for x in range(2, f.w - 2):
            f.px(x, y, P_AMBRE[3] if (x + y) % 5 else P_AMBRE[4], glow=True)
            f.px(x, y + 1, (20, 10, 6))


def anneaux(f):
    """Tube de laiton cercle de bagues sombres tous les 3 px."""
    if not f.side:
        return
    for y in range(1, f.h, 3):
        for x in range(f.w):
            f.px(x, y, P_FER[2])
            if y + 1 < f.h:
                f.px(x, y - 1 if y else y, P_LAITON[6])


def cloche_bronze(f):
    """Bronze de cloche : deux filets en relief, patine verte par taches."""
    r = f.rng
    if f.side:
        for y in (1, f.h - 2):
            if 0 <= y < f.h:
                for x in range(f.w):
                    f.px(x, y, P_BRONZE[7])
    for _ in range(max(1, f.w * f.h // 18)):
        f.px(r.randrange(f.w), r.randrange(f.h), (74, 120, 96))


NOYER = Mat(P_NOYER, level=0.5, noise=0.2, scale=(1, 4), grad=0.25, up=0.15, rim=0.2, decos=[marqueterie])
NOYER_BRAISES = Mat(P_NOYER, level=0.5, noise=0.2, scale=(1, 4), grad=0.25, up=0.15, rim=0.2, decos=[marqueterie, braises])
EMAIL = Mat(P_EMAIL, level=0.75, noise=0.06, scale=3, grad=0.1, up=0.1, rim=0.0, decos=[cadran_email])
LAITON = Mat(P_LAITON, level=0.62, noise=0.15, scale=2, grad=0.35, up=0.25, rim=0.35)
LAITON_DENTS = Mat(P_LAITON, level=0.6, noise=0.12, scale=2, grad=0.3, up=0.2, rim=0.25, decos=[dents_engrenage])
LAITON_TUBE = Mat(P_LAITON, level=0.6, noise=0.12, scale=2, grad=0.3, up=0.25, rim=0.3, decos=[anneaux])
FER_NOIR = Mat(P_FER, level=0.45, noise=0.18, scale=2, grad=0.3, up=0.2, rim=0.3)
CLOCHE = Mat(P_BRONZE, level=0.58, noise=0.15, scale=2, grad=0.4, up=0.25, rim=0.3, decos=[cloche_bronze])
AMBRE = Mat(P_AMBRE, level=0.7, noise=0.15, grad=0.2, glow=True)

C_CAD = {'K': (24, 16, 10), 'G': P_OR[6], 'g': P_OR[4], 'd': P_OR[2], 'A': P_AMBRE[5], 'a': P_AMBRE[3], 'w': P_EMAIL[5]}
GLOW_CAD = 'Aa'


# ================================================================================================ Temple des Tempetes (l'Oeil du Cyclone)
P_ORAGE = pal('#20262e', '#323a46', '#48525e', '#606c78', '#7a8692', '#96a2ac', '#b6c0c8', '#d6dee4')
P_NUAGE = pal('#4a5260', '#646c7a', '#808896', '#9ca4b0', '#b8bec8', '#d2d6dc', '#e6e9ee', '#f8f9fb')
P_FOUDRE = pal('#0a2a6a', '#1a52c0', '#3a8aff', '#7cc0ff', '#bfe4ff', '#f4fbff')


def fissures_foudre(n=1.0):
    """Marbre d'orage fendu : la foudre court dans les felures (traits brises en zigzag d'un bleu qui luit)."""
    def deco(f):
        r = f.rng
        for _ in range(int(max(0, (f.w * f.h) / 120 * n + r.random()))):
            x, y = r.randrange(f.w), r.randrange(f.h)
            for k in range(r.randint(4, 10)):
                if not (0 <= x < f.w and 0 <= y < f.h):
                    break
                f.px(x, y, P_FOUDRE[3] if k % 3 else P_FOUDRE[4], glow=True)
                x += r.choice((-1, 0, 1))
                y += 1 if r.random() < 0.7 else 0
    return deco


def volutes(f):
    """Nuage d'orage : volutes claires sur le dessus, ventre sombre, quelques eclairs qui couvent dedans."""
    r = f.rng
    if f.name == 'up':
        for _ in range(max(1, f.w * f.h // 10)):
            f.px(r.randrange(f.w), r.randrange(f.h), P_NUAGE[7])
    elif f.name == 'down':
        for y in range(f.h):
            for x in range(f.w):
                f.px(x, y, ek.mul(f.get(x, y), 0.6))
    else:
        for y in range(f.h):
            k = y / max(1, f.h - 1)
            for x in range(f.w):
                f.px(x, y, ek.mul(f.get(x, y), 1.08 - 0.4 * k))
        if r.random() < 0.12 and f.w > 3 and f.h > 3:
            x, y = r.randrange(1, f.w - 1), r.randrange(f.h // 2, f.h)
            for k in range(3):
                if 0 <= x < f.w and 0 <= y < f.h:
                    f.px(x, y, P_FOUDRE[4], glow=True)
                x += r.choice((-1, 1))
                y -= 1


def oeil_cyclone(f):
    """L'Oeil : un seul grand oeil au milieu du front, iris en spirale de cyclone d'un bleu qui luit, pupille noire."""
    if f.name != 'north':
        return
    cx, cy = (f.w - 1) / 2, (f.h - 1) / 2
    R = min(f.w, f.h) / 2
    for y in range(f.h):
        for x in range(f.w):
            dx, dy = x - cx, y - cy
            d = math.hypot(dx, dy) / R
            if d > 1.0:
                continue
            if d > 0.86:
                f.px(x, y, P_ORAGE[1])
            elif d > 0.3:
                a = math.atan2(dy, dx) + d * 5.0
                band = 0.5 + 0.5 * math.sin(a * 3)
                f.px(x, y, P_FOUDRE[2 + int(band * 2.5)], glow=True)
            elif d > 0.16:
                f.px(x, y, (6, 10, 20))
            else:
                f.px(x, y, P_FOUDRE[5], glow=True)


def vents(f):
    """Bronze de l'epauliere : une tete de dieu des vents en relief, joues gonflees, souffle en volutes (face exterieure)."""
    if f.name not in ('east', 'west') or f.w < 6 or f.h < 5:
        return
    cx, cy = f.w // 2, f.h // 2
    for (x, y) in ((cx - 1, cy - 1), (cx + 1, cy - 1)):
        f.px(x, y, (20, 14, 8))
    for x in range(cx - 2, cx + 3):
        f.px(x, cy + 1, P_BRONZE[6])
    for k in range(min(4, f.w - cx - 3)):
        f.px(cx + 3 + k, cy + 1 - (k % 2), P_VERDET[3])


MARBRE_ORAGE = Mat(P_ORAGE, level=0.62, noise=0.12, scale=3, grad=0.3, up=0.18, rim=0.2, decos=[veines_marbre, fissures_foudre(1.0)])
MARBRE_ORAGE_CLAIR = Mat(P_ORAGE, level=0.75, noise=0.1, scale=3, grad=0.25, up=0.2, rim=0.2, decos=[veines_marbre, fissures_foudre(0.5)])
NUAGE = Mat(P_NUAGE, level=0.86, noise=0.08, scale=3, grad=0.45, up=0.3, rim=0.05, decos=[volutes])
NUAGE_SOMBRE = Mat(P_NUAGE, level=0.55, noise=0.1, scale=3, grad=0.45, up=0.25, rim=0.05, decos=[volutes])
FOUDRE = Mat(P_FOUDRE, level=0.7, noise=0.12, grad=0.2, glow=True)
OEIL = Mat(P_ORAGE, level=0.5, noise=0.05, scale=3, decos=[oeil_cyclone])
BRONZE_VENTS = Mat(P_BRONZE, level=0.55, noise=0.18, scale=2, grad=0.35, up=0.25, rim=0.3,
                   decos=[blotches(0.6, (P_VERDET[2], P_VERDET[1]), (0.5, 1.2)), vents])

C_CYC = {'K': (6, 10, 20), 'B': P_FOUDRE[5], 'b': P_FOUDRE[3], 'd': P_FOUDRE[1], 'G': P_BRONZE[6], 'g': P_BRONZE[4], 'w': P_ORAGE[7]}
GLOW_CYC = 'Bbd'


# ================================================================================================ Cite du Silence (le Coeur du Silence)
P_BASALTE = pal('#0a0f11', '#121a1d', '#1b262a', '#263439', '#33444a', '#43575d', '#586e74', '#748a8e')
P_SILENCE = pal('#022624', '#044a46', '#0a7470', '#1ea69c', '#58d6c8', '#b4fff2')
P_LINCEUL = pal('#16191b', '#262a2d', '#383d40', '#4e5457', '#686e71', '#868c8e', '#a8adae', '#cbcfcf')
P_MASQUE_S = pal('#3a3c3a', '#5a5d5a', '#7c7f7b', '#9ea19c', '#bfc1bb', '#dcddd6', '#f2f2ec')


def fissures_silence(n=1.0):
    """Basalte de la cite engloutie : fines felures ou couve une lueur sarcelle (quelques traits brises)."""
    def deco(f):
        r = f.rng
        for _ in range(int(max(0, (f.w * f.h) / 160 * n + r.random()))):
            x, y = r.randrange(f.w), r.randrange(f.h)
            for k in range(r.randint(3, 8)):
                if not (0 <= x < f.w and 0 <= y < f.h):
                    break
                f.px(x, y, P_SILENCE[2] if k % 2 else P_SILENCE[3], glow=True)
                x += r.choice((-1, 0, 1))
                y += r.choice((0, 1, 1))
    return deco


def plis_linceul(f):
    """Linceul : longs plis verticaux (ombre + lumiere), ourlet effiloche en bas des faces laterales."""
    if f.name in ('up', 'down'):
        return
    r = f.rng
    x = r.randrange(0, 3)
    while x < f.w:
        for y in range(f.h):
            f.px(x, y, ek.mul(f.get(x, y), 0.72))
            if x + 1 < f.w:
                f.px(x + 1, y, ek.mul(f.get(x + 1, y), 1.12))
        x += r.randint(3, 5)
    for xx in range(f.w):
        if r.random() < 0.35:
            f.px(xx, f.h - 1, P_LINCEUL[0])


def masque_silence(f):
    """Masque de pierre lisse : deux fentes d'yeux vides d'ou coulent deux larmes de lueur sarcelle, bouche cousue (couture
    sarcelle aux points croises)."""
    if f.name != 'north':
        return
    w, h = f.w, f.h
    for y in range(h):                                       # ovale : coins assombris
        for x in range(w):
            if (x in (0, w - 1)) and (y < 2 or y > h - 3):
                f.px(x, y, P_MASQUE_S[1])
    ey = 3
    for x0 in (1, w - 3):
        f.px(x0, ey, (4, 8, 8))
        f.px(x0 + 1, ey, (4, 8, 8))
        f.px(x0, ey - 1, P_MASQUE_S[3])
        f.px(x0 + 1, ey - 1, P_MASQUE_S[3])
        xl = x0 + (1 if x0 < w // 2 else 0)
        for k in range(1, 4):
            if ey + k < h:
                f.px(xl, ey + k, P_SILENCE[4 if k == 1 else 3], glow=True)
    my = h - 3
    for x in range(2, w - 2):
        f.px(x, my, P_MASQUE_S[1])
    for x in range(2, w - 2, 2):
        f.px(x, my - 1, P_SILENCE[4], glow=True)
        f.px(x, my + 1, P_SILENCE[4], glow=True)
        f.px(x, my, P_SILENCE[5], glow=True)


def signes_etole(f):
    """Etole : bande sombre sarcelle, signes muets brodes (petites croix qui luisent) et liseres clairs."""
    if f.name not in ('north', 'south'):
        return
    for y in range(f.h):
        f.px(0, y, P_SILENCE[2])
        f.px(f.w - 1, y, P_SILENCE[2])
    for y in range(2, f.h - 1, 4):
        cx = f.w // 2
        f.px(cx, y, P_SILENCE[4], glow=True)
        f.px(cx, y - 1, P_SILENCE[3], glow=True)
        f.px(cx, y + 1, P_SILENCE[3], glow=True)


def coeur_silence(f):
    """Coeur de cristal : facettes sarcelle qui luisent, eclat blanc au centre."""
    cx, cy = (f.w - 1) / 2, (f.h - 1) / 2
    for y in range(f.h):
        for x in range(f.w):
            d = abs(x - cx) + abs(y - cy)
            k = 5 if d < 0.8 else 4 if d < 1.8 else 3 if (x + y) % 2 else 2
            f.px(x, y, P_SILENCE[k], glow=True)


BASALTE = Mat(P_BASALTE, level=0.5, noise=0.16, scale=3, grad=0.3, up=0.15, rim=0.25, decos=[fissures_silence(1.0)])
BASALTE_CLAIR = Mat(P_BASALTE, level=0.72, noise=0.12, scale=3, grad=0.25, up=0.2, rim=0.2, decos=[fissures_silence(0.5)])
LINCEUL = Mat(P_LINCEUL, level=0.66, noise=0.1, scale=4, grad=0.4, up=0.2, rim=0.1, decos=[plis_linceul])
LINCEUL_SOMBRE = Mat(P_LINCEUL, level=0.36, noise=0.1, scale=4, grad=0.4, up=0.2, rim=0.1, decos=[plis_linceul])
MASQUE_S = Mat(P_MASQUE_S, level=0.68, noise=0.06, scale=4, grad=0.2, up=0.15, rim=0.25, decos=[masque_silence])
PIERRE_PALE = Mat(P_MASQUE_S, level=0.6, noise=0.1, scale=3, grad=0.25, up=0.15, rim=0.2)
COTE = Mat(P_OS, level=0.72, noise=0.12, scale=2, grad=0.2, up=0.2, rim=0.2, decos=[fissures_os(0.5)])
COEUR_S = Mat(P_SILENCE, level=0.7, noise=0.05, decos=[coeur_silence], glow=True)
SILENCE_GLOW = Mat(P_SILENCE, level=0.75, noise=0.1, grad=0.2, glow=True)
CREUX_S = Mat(P_CREUX, level=0.4, noise=0.1)
BRONZE_CLOCHE = Mat(P_BRONZE, level=0.5, noise=0.2, scale=2, grad=0.4, up=0.25, rim=0.3, decos=[blotches(0.9, (P_VERDET[2], P_VERDET[1]), (0.5, 1.4))])
ETOLE = Mat(P_SILENCE, level=0.12, noise=0.08, scale=3, grad=0.2, decos=[signes_etole])
FER_CHAINE = Mat(P_FER, level=0.4, noise=0.15, scale=2, grad=0.2, rim=0.2)

C_SIL = {'K': (4, 8, 8), 'T': P_SILENCE[5], 't': P_SILENCE[3], 'd': P_SILENCE[1], 'w': P_MASQUE_S[6]}
GLOW_SIL = 'Ttd'
