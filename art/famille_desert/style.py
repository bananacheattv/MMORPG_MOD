# -*- coding: utf-8 -*-
"""Style commun de la famille des squelettes du desert : os blanchis par le soleil, fissures et orbites ou brule un feu
d'ame turquoise, bijoux de bronze dore, bandelettes de lin sali, gres sculpte. Tous les mobs de la famille sont construits
a l'echelle 2 (32 texels par bloc) et rendus a 0,5."""
import entity_kit as ek
from entity_kit import pal, Mat, stamp, cracks, blotches

P_OS = pal('#3e3226', '#5f4f3a', '#857155', '#a99373', '#c9b693', '#e4d6b4', '#f6eed6')
P_SABLE = pal('#4f3721', '#70502f', '#94693e', '#b88751', '#d6a76a', '#ecc98d')
P_BRONZE = pal('#33220e', '#563a15', '#7f5a1d', '#a87d27', '#d0a63a', '#f0d27a')
P_LIN = pal('#2e271e', '#463b2e', '#615340', '#7d6c54', '#988769')
P_AME = pal('#0b3a42', '#11626a', '#1a958f', '#3cc9bb', '#8af0e2', '#dcfff8')
P_LAPIS = pal('#101a3c', '#18295e', '#233e88', '#3459b0')
P_CREUX = pal('#0d0a08', '#1a1410', '#2a2018')

OS = Mat(P_OS, level=0.72, noise=0.26, scale=2.5, grad=0.3, up=0.2, down=-0.35, rim=0.12, speck=0.05,
         decos=[cracks(P_OS[1:3], n=0.6, length=(2, 5), glow=False)])
OS_FENDU = Mat(P_OS, level=0.68, noise=0.32, scale=2, grad=0.3, up=0.2, down=-0.35, rim=0.12, speck=0.05,
               decos=[cracks(P_AME[2:4], n=0.9, length=(3, 6), glow=True, core=P_AME[4], side_only=True)])
OS_SOMBRE = Mat(P_OS, level=0.5, noise=0.3, scale=2, grad=0.25, down=-0.3, speck=0.04)
SABLE = Mat(P_SABLE, level=0.5, noise=0.35, scale=2.5, grad=0.2, speck=0.06)
BRONZE = Mat(P_BRONZE, level=0.55, noise=0.25, scale=2, grad=0.35, up=0.25, rim=0.25, speck=0.04)
BRONZE_SOMBRE = Mat(P_BRONZE, level=0.35, noise=0.25, scale=2, grad=0.3, rim=0.2)
LIN = Mat(P_LIN, level=0.5, noise=0.25, scale=(1, 3), grad=0.15, speck=0.05)
AME = Mat(P_AME, level=0.6, noise=0.4, scale=1.5, grad=0.3, glow=True)
CREUX = Mat(P_CREUX, level=0.5, noise=0.2, grad=0.0, up=0.0, down=0.0)
LAPIS = Mat(P_LAPIS, level=0.55, noise=0.25, scale=1.5, grad=0.3, rim=0.2)

C = {'K': (10, 8, 6), 'k': P_CREUX[1], 'G': P_AME[5], 'g': P_AME[4], 'a': P_AME[3], 'A': P_AME[2],
     'W': P_OS[6], 'w': P_OS[5], 'o': P_OS[3], 'O': P_OS[2], 'B': P_BRONZE[5], 'b': P_BRONZE[3], 'L': P_LAPIS[3], 'l': P_LAPIS[1]}
GLOW = 'Gga'


def sockets(w=2, gap=2, dy=1, h=2):
    """Deux orbites creuses ou flotte une flamme d'ame (point lumineux au centre)."""
    row_top = 'K' * w + '.' * gap + 'K' * w
    core = ('Kg' if w == 2 else 'K' + 'g' * (w - 2) + 'G') if w > 1 else 'g'
    row_mid = (('K' + 'G' + 'g' * (w - 2)) if w > 2 else 'gK') + '.' * gap + (('g' * (w - 2) + 'G' + 'K') if w > 2 else 'Kg')
    rows = [row_top] + [row_mid] * max(1, h - 1)
    return stamp(rows, C, glow=GLOW, ay='t', dy=dy)


def teeth(f):
    """Rangee de dents claires sur le bord bas d'une face, interstices sombres."""
    if not f.side:
        return
    for x in range(f.w):
        f.px(x, f.h - 1, P_OS[6] if x % 2 else P_CREUX[0])
        if f.h > 2 and x % 2:
            f.px(x, f.h - 2, P_OS[5])


def ribs(every=3):
    """Cotes : bandes claires separees de creux sombres (cage thoracique vue de cote)."""
    def d(f):
        if not f.side:
            return
        for y in range(f.h):
            if y % every == every - 1:
                for x in range(f.w):
                    f.px(x, y, P_CREUX[1] if (x + y) % 4 else P_CREUX[0])
    return d


def wraps(every=3):
    """Bandelettes de lin enroulees en biais, bords effiloches."""
    def d(f):
        if not f.side:
            return
        for y in range(f.h):
            for x in range(f.w):
                if (x + 2 * y) % (every * 2) == 0:
                    f.px(x, y, P_LIN[0])
                elif (x + 2 * y) % (every * 2) == 1:
                    f.px(x, y, P_LIN[4])
    return d


def gold_band(f):
    """Bande de bronze dore gravee (colliers, bracelets) : liseres clairs et petites gemmes de lapis."""
    if not f.side:
        return
    for x in range(f.w):
        f.px(x, 0, P_BRONZE[5])
        f.px(x, f.h - 1, P_BRONZE[1])
        if f.h >= 4 and x % 4 == 1:
            f.px(x, f.h // 2, P_LAPIS[3])
            if x + 1 < f.w:
                f.px(x + 1, f.h // 2, P_LAPIS[1])


def soul_tip(f):
    """Bout incandescent d'ame (griffes, pointes, dard)."""
    if f.name == 'up' or f.name == 'down':
        for x in range(f.w):
            for y in range(f.h):
                f.px(x, y, P_AME[4], glow=True)
    elif f.side:
        for y in range(min(3, f.h)):
            for x in range(f.w):
                f.px(x, y, P_AME[3] if y else P_AME[4], glow=True)


def vertebra(f):
    """Vertebre : bloc d'os avec un creux sombre au milieu (vue de cote) et un noyau d'ame en haut."""
    if f.side and f.h >= 3:
        for x in range(f.w):
            f.px(x, f.h // 2, P_OS[1])
    if f.name == 'up' and f.w >= 2:
        f.px(f.w // 2, f.h // 2, P_AME[4], glow=True)
