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
