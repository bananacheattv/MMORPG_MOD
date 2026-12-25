# -*- coding: utf-8 -*-
"""Style commun de la famille du Pallastre : roche sombre fendue d'acide, plaques gris-bleu, cristaux vert acide lumineux,
epines rayees navy / vert. Tous les mobs de la famille sont construits a l'echelle 2 (32 texels par bloc) et rendus a 0,5."""
import entity_kit as ek
from entity_kit import pal, Mat, stamp, cracks, blotches

P_ROCHE = pal('#1c1820', '#2a2430', '#3a3240', '#4b4250', '#5e5462', '#736878')
P_ARMURE = pal('#262c3d', '#343c52', '#465068', '#5b6680', '#77829a', '#9aa4b8')
P_VENTRE = pal('#181630', '#221f42', '#2e2a58', '#3b376c')
P_ACIDE = pal('#3d6410', '#5c8f17', '#86bd22', '#b0e03a', '#d6f86a', '#f2ffb0')
P_CRISTAL = pal('#6f9a1c', '#94c02a', '#b8dc44', '#d8f06c', '#eefca4')
P_OS = pal('#8f866c', '#b3aa8a', '#d4ccae', '#ece6cf')
P_AILE = pal('#14122a', '#1f1c3e', '#2c2856', '#3c3870', '#504a8a')
NAVY = (26, 30, 54)

ROCHE = Mat(P_ROCHE, level=0.45, noise=0.4, scale=2.5, grad=0.25, up=0.15, down=-0.35, speck=0.04,
            decos=[cracks(P_ACIDE[1:4], n=1.2, length=(3, 7), glow=True, core=P_ACIDE[4], side_only=True)])
ROCHE_CLAIRE = Mat(P_ROCHE, level=0.62, noise=0.38, scale=2, grad=0.2, rim=0.15, speck=0.05,
                   decos=[blotches(0.8, [P_ACIDE[1], P_ACIDE[2]], rad=(0.6, 1.2))])
ARMURE = Mat(P_ARMURE, level=0.5, noise=0.3, scale=2.5, grad=0.25, rim=0.2, speck=0.03)
ARMURE_CLAIRE = Mat(P_ARMURE, level=0.68, noise=0.25, scale=2, grad=0.2, rim=0.2)
ARMURE_SOMBRE = Mat(P_ARMURE, level=0.3, noise=0.3, scale=2, grad=0.2)
VENTRE = Mat(P_VENTRE, level=0.55, noise=0.3, scale=(1, 3), grad=0.2, down=-0.1)
CRISTAL = Mat(P_CRISTAL, level=0.55, noise=0.25, scale=(1, 3), grad=0.55, up=0.4, down=-0.3, rim=0.2, glow=True)
ACIDE = Mat(P_ACIDE, level=0.6, noise=0.45, scale=1.5, grad=0.2, glow=True)
OS = Mat(P_OS, level=0.6, noise=0.2, grad=0.35, up=0.2)

C = {'K': (10, 10, 14), 'G': P_ACIDE[5], 'g': P_ACIDE[3], 'a': P_ACIDE[2], 'W': P_OS[3], 'w': P_OS[2], 'n': NAVY}
GLOW = 'Gga'


def stripes(f):
    """Epine rayee : bandes navy / vert acide le long de la tige, pointe claire lumineuse."""
    if not f.side:
        if f.name == 'up':
            for x in range(f.w):
                for y in range(f.h):
                    f.px(x, y, P_ACIDE[4], glow=True)
        return
    for y in range(f.h):
        lime = (y // 2) % 2 == 0 and y < f.h - 2
        for x in range(f.w):
            if y < 2:
                f.px(x, y, P_ACIDE[4], glow=True)
            elif lime:
                f.px(x, y, P_ACIDE[2], glow=True)
            else:
                f.px(x, y, NAVY if (x + y) % 3 else P_ARMURE[2])


def bands(every=4, width=1):
    """Anneaux vert acide lumineux reguliers sur les faces laterales (segments, tiges)."""
    def d(f):
        if not f.side:
            return
        for y in range(f.h):
            if y % every < width:
                for x in range(f.w):
                    f.px(x, y, P_ACIDE[2] if (x + y) % 2 else P_ACIDE[3], glow=True)
    return d


def veins(color_idx=2):
    """Nervure centrale lumineuse + nervures obliques (feuilles, ailes)."""
    def d(f):
        if f.side:
            return
        cx = f.w // 2
        for y in range(f.h):
            f.px(cx, y, P_ACIDE[color_idx + 1], glow=True)
            if y % 4 == 1:
                for k in range(1, max(2, f.w // 2)):
                    if 0 <= y - k < f.h:
                        f.px(cx + k, y - k, P_ACIDE[color_idx], glow=True)
                        f.px(cx - k, y - k, P_ACIDE[color_idx], glow=True)
    return d


def tip(f):
    """Bout lumineux (antenne minerale)."""
    if f.name == 'up':
        for x in range(f.w):
            for y in range(f.h):
                f.px(x, y, P_ACIDE[4], glow=True)
    elif f.side:
        for y in range(min(3, f.h)):
            for x in range(f.w):
                f.px(x, y, P_ACIDE[3] if y else P_ACIDE[4], glow=True)
