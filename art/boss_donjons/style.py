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
