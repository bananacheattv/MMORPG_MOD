# -*- coding: utf-8 -*-
"""Style commun de la famille des glaces : betes du grand nord touchees par le givre. Fourrure blanche aux ombres bleutees,
meches et touffes, peau d'ardoise sombre, cristaux de glace translucides qui poussent sur le dos et les bois et ou brille un
givre bleu pale (couche lumineuse), cornes et sabots fonces, quelques anneaux d'argent runique. Tous les mobs de la famille
sont construits a l'echelle 2 (32 texels par bloc) et rendus a 0,5."""
import entity_kit as ek
from entity_kit import pal, Mat, stamp, cracks

P_FOURRURE = pal('#3b4759', '#59697f', '#7e8fa7', '#a6b7cc', '#cad8e7', '#e7eff7', '#fbfdff')
P_FOURRURE_SOMBRE = pal('#252c38', '#38414f', '#4f5a6a', '#687587', '#8592a3')
P_PEAU = pal('#161b22', '#252c35', '#363f4a', '#4b5562', '#636e7c')
P_GLACE = pal('#123352', '#1c5079', '#2c78aa', '#4ea6d6', '#89d2f2', '#c9effc', '#f2fcff')
P_GIVRE = pal('#1f5f8c', '#3c95c8', '#6cc6ec', '#a8e8fb', '#e2fbff')
P_CORNE = pal('#2f2b27', '#4a443d', '#6b6356', '#8e8574', '#b1a893', '#d2cbb8')
P_ARGENT = pal('#262b31', '#414953', '#66717e', '#94a0ad', '#c4ced8', '#eef3f7')
P_CREUX = pal('#07090c', '#10141a', '#1b2129')
P_NEIGE = pal('#8fa3bb', '#b4c6d9', '#d5e2ee', '#eef4fa', '#ffffff')

FOURRURE = Mat(P_FOURRURE, level=0.8, noise=0.12, scale=(2, 4), grad=0.22, up=0.12, down=-0.35, rim=0.06, speck=0.0)
FOURRURE_DOS = Mat(P_FOURRURE, level=0.45, noise=0.18, scale=(2, 3), grad=0.3, up=0.1, down=-0.35, rim=0.08, speck=0.02)
FOURRURE_SOMBRE = Mat(P_FOURRURE_SOMBRE, level=0.6, noise=0.18, scale=(2, 3), grad=0.3, up=0.15, down=-0.3, speck=0.02)
PEAU = Mat(P_PEAU, level=0.5, noise=0.25, scale=2, grad=0.25, up=0.15, down=-0.3, rim=0.1, speck=0.04)
GLACE = Mat(P_GLACE, level=0.55, noise=0.3, scale=1.5, grad=0.35, up=0.25, rim=0.25, glow=False,
            decos=[cracks(P_GLACE[5:7], n=0.8, length=(2, 4), glow=True, core=P_GIVRE[4])])
GIVRE = Mat(P_GIVRE, level=0.6, noise=0.35, scale=1.5, grad=0.3, glow=True)
CORNE = Mat(P_CORNE, level=0.55, noise=0.25, scale=(1, 2.5), grad=0.3, up=0.2, rim=0.15, speck=0.04)
ARGENT = Mat(P_ARGENT, level=0.55, noise=0.2, scale=2, grad=0.35, up=0.25, rim=0.25, speck=0.03)
SABOT = Mat(P_PEAU, level=0.25, noise=0.2, scale=2, grad=0.3, up=0.1, rim=0.15)
CREUX = Mat(P_CREUX, level=0.5, noise=0.2, grad=0.0, up=0.0, down=0.0)
NEIGE = Mat(P_NEIGE, level=0.6, noise=0.3, scale=2, grad=0.2, speck=0.06)

C = {'K': P_CREUX[0], 'k': P_CREUX[2], 'G': P_GIVRE[4], 'g': P_GIVRE[3], 'a': P_GIVRE[2], 'A': P_GIVRE[1],
     'W': P_FOURRURE[6], 'w': P_FOURRURE[5], 'f': P_FOURRURE[3], 'F': P_FOURRURE[1], 'P': P_PEAU[1], 'p': P_PEAU[3],
     'S': P_ARGENT[5], 's': P_ARGENT[3], 'I': P_GLACE[5], 'i': P_GLACE[3], 'N': P_CORNE[4], 'n': P_CORNE[2]}
GLOW = 'Gga'


def eyes(w=2, gap=2, dy=1):
    """Deux yeux de givre lumineux cernes de peau sombre."""
    top = 'P' * (w + 1) + '.' * max(0, gap - 2) + 'P' * (w + 1)
    mid = 'P' + 'G' + 'g' * (w - 1) + '.' * max(0, gap - 2) + 'g' * (w - 1) + 'G' + 'P'
    return stamp([top, mid], C, glow=GLOW, ay='t', dy=dy)


def fur(every=2, dark=3, light=6):
    """Meches de fourrure : stries verticales alternees (ombre / reflet) qui partent du haut, bout des meches effile."""
    def d(f):
        if not f.side or f.h < 3:
            return
        for x in range(f.w):
            seed = (x * 7 + f.u * 3 + f.v) % 5
            if x % every == 0 and seed == 0:
                for y in range(x % 3, f.h - 1, 6):
                    f.px(x, y, P_FOURRURE[dark])
                    f.px(x, y + 1, P_FOURRURE[dark + 1])
            elif seed == 4:
                for y in range(1, f.h, 4):
                    f.px(x, y, P_FOURRURE[light])
    return d


def fringe(depth=2, color=None):
    """Bas de fourrure en meches pendantes : bord inferieur dechiquete (texels transparents) et pointes plus sombres."""
    def d(f):
        if not f.side or f.h < depth + 2:
            return
        for x in range(f.w):
            k = (x * 5 + f.u) % 3
            for y in range(f.h - depth + (0 if k == 0 else 1), f.h):
                if k == 2 or y == f.h - 1 and k == 1:
                    f.clear(x, y)
                else:
                    f.px(x, y, color or P_FOURRURE[2])
    return d


def frost_top(f):
    """Givre depose sur le dessus : paillettes lumineuses eparses."""
    if f.name != 'up':
        return
    for x in range(f.w):
        for y in range(f.h):
            if (x * 13 + y * 7 + f.u) % 11 == 0:
                f.px(x, y, P_GIVRE[4], glow=True)
            elif (x * 5 + y * 3 + f.v) % 9 == 0:
                f.px(x, y, P_NEIGE[4])


def crystal(f):
    """Cristal de glace : aretes claires, coeur de givre lumineux au milieu de chaque face, base sombre."""
    if f.side:
        mid = f.w // 2
        for y in range(f.h):
            f.px(mid, y, P_GIVRE[3] if y < f.h - 1 else P_GLACE[1], glow=y < f.h - 1)
            f.px(0, y, P_GLACE[5])
        for x in range(f.w):
            f.px(x, f.h - 1, P_GLACE[1])
        if f.h >= 3:
            f.px(mid, 0, P_GIVRE[4], glow=True)
    elif f.name == 'up':
        for x in range(f.w):
            for y in range(f.h):
                f.px(x, y, P_GIVRE[3] if (x + y) % 2 else P_GLACE[5], glow=(x + y) % 2 == 1)


def frost_tip(f):
    """Bout incandescent de givre (pointes des bois, griffes, cornes)."""
    if f.name in ('up', 'down'):
        for x in range(f.w):
            for y in range(f.h):
                f.px(x, y, P_GIVRE[4], glow=True)
    elif f.side:
        for y in range(min(3, f.h)):
            for x in range(f.w):
                f.px(x, y, P_GIVRE[2] if y else P_GIVRE[4], glow=True)


def silver_band(f):
    """Anneau d'argent grave : liseres clair et sombre, petites runes de givre lumineuses."""
    if not f.side:
        return
    for x in range(f.w):
        f.px(x, 0, P_ARGENT[5])
        f.px(x, f.h - 1, P_ARGENT[1])
        if f.h >= 3 and x % 4 == 1:
            f.px(x, f.h // 2, P_GIVRE[3], glow=True)


def hoof(f):
    """Sabot fendu : fente sombre au milieu de la face avant, liseré de givre en haut."""
    if f.side:
        for x in range(f.w):
            f.px(x, 0, P_GIVRE[2], glow=True)
        if f.name == 'north' and f.w >= 3:
            for y in range(1, f.h):
                f.px(f.w // 2, y, P_CREUX[0])
