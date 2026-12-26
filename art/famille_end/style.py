# -*- coding: utf-8 -*-
"""Style commun de la famille de l'End (le Neant) : obsidienne noire aux reflets violets et constellee d'etoiles, pierre
de l'End creme poreuse, purpur sculpte, cristaux de chorus lilas, et l'energie du neant (magenta-violet lumineux) qui
coule dans des fissures et brule dans les yeux. Tous les mobs de la famille sont construits a l'echelle 2 (32 texels par
bloc) et rendus a 0,5."""
import entity_kit as ek
from entity_kit import pal, Mat, stamp, cracks, blotches

P_OBSI = pal('#07050c', '#110b1c', '#1c1230', '#2a1b45', '#3c2862', '#56398a')
P_PIERRE = pal('#5d5838', '#7f7a4f', '#a29d6a', '#c4bf86', '#dcd8a0', '#f0edc4')
P_PURPUR = pal('#3a1f45', '#5a3168', '#7a4a8c', '#9a68aa', '#b98cc6', '#d6b4e0')
P_CHORUS = pal('#3b2150', '#5a3478', '#7d4fa0', '#a173c4', '#c69ce0', '#e6cdf5')
P_VIDE = pal('#2a0640', '#4f0e78', '#7f22b4', '#b04ee6', '#d88cff', '#f6dcff')
P_CREUX = pal('#030205', '#0a0610', '#140c1e')
P_OR = pal('#3a2a10', '#5e4718', '#8a6c22', '#b8952e', '#dcc04a', '#f6e48a')


def stars(n=0.04, glow=True):
    """Ciel etoile sur l'obsidienne : points blancs ou lilas isoles (quelques-uns lumineux)."""
    def d(f):
        for y in range(f.h):
            for x in range(f.w):
                if f.rng.random() < n:
                    bright = f.rng.random() < 0.35
                    f.px(x, y, P_VIDE[5] if bright else P_CHORUS[4], glow=glow and bright)
    return d


OBSI = Mat(P_OBSI, level=0.52, noise=0.3, scale=2.5, grad=0.3, up=0.2, down=-0.3, rim=0.18, speck=0.03, decos=[stars(0.025)])
OBSI_FENDUE = Mat(P_OBSI, level=0.42, noise=0.32, scale=2, grad=0.3, up=0.2, down=-0.3, rim=0.18,
                  decos=[stars(0.02), cracks(P_VIDE[2:4], n=0.9, length=(3, 7), glow=True, core=P_VIDE[4], side_only=True)])
OBSI_SOMBRE = Mat(P_OBSI, level=0.28, noise=0.25, scale=2, grad=0.2, down=-0.3, rim=0.12)
PIERRE = Mat(P_PIERRE, level=0.55, noise=0.35, scale=2.0, grad=0.25, up=0.2, down=-0.3, rim=0.1, speck=0.08,
             decos=[blotches(1.2, P_PIERRE[1:3], rad=(1, 1))])
PIERRE_FENDUE = Mat(P_PIERRE, level=0.5, noise=0.35, scale=2.0, grad=0.25, up=0.2, down=-0.3, rim=0.1, speck=0.08,
                    decos=[cracks(P_VIDE[2:4], n=0.8, length=(3, 6), glow=True, core=P_VIDE[4], side_only=True)])
PURPUR = Mat(P_PURPUR, level=0.55, noise=0.22, scale=2, grad=0.35, up=0.25, rim=0.25, speck=0.03)
PURPUR_SOMBRE = Mat(P_PURPUR, level=0.32, noise=0.22, scale=2, grad=0.3, rim=0.2)
CHORUS = Mat(P_CHORUS, level=0.42, noise=0.3, scale=1.5, grad=0.35, up=0.25, rim=0.2)
VIDE = Mat(P_VIDE, level=0.6, noise=0.4, scale=1.5, grad=0.3, glow=True)
CREUX = Mat(P_CREUX, level=0.5, noise=0.2, grad=0.0, up=0.0, down=0.0)
OR = Mat(P_OR, level=0.55, noise=0.25, scale=2, grad=0.35, up=0.25, rim=0.25, speck=0.04)
# membrane d'aile : peau violet sombre translucide aux veines lumineuses
MEMBRANE = Mat(P_PURPUR, level=0.25, noise=0.3, scale=2.5, grad=0.15, up=0.0, down=0.0, alpha=235)

C = {'K': (6, 4, 10), 'k': P_CREUX[1], 'G': P_VIDE[5], 'g': P_VIDE[4], 'a': P_VIDE[3], 'A': P_VIDE[2],
     'W': P_PIERRE[5], 'w': P_PIERRE[4], 'o': P_OBSI[4], 'O': P_OBSI[2], 'P': P_PURPUR[4], 'p': P_PURPUR[2],
     'C': P_CHORUS[5], 'c': P_CHORUS[3], 'B': P_OR[5], 'b': P_OR[3]}
GLOW = 'Gga'


def eyes(w=2, gap=2, dy=1, h=1):
    """Deux yeux en fente qui brulent de neant (coeur blanc, bord magenta)."""
    row = 'a' + 'g' * max(0, w - 2) + 'G' if w > 1 else 'G'
    rowl = 'G' + 'g' * max(0, w - 2) + 'a' if w > 1 else 'G'
    rows = [row + '.' * gap + rowl] * h
    return stamp(rows, C, glow=GLOW, ay='t', dy=dy)


def void_tip(f):
    """Bout incandescent de neant (griffes, cornes, pointes de cristal)."""
    if f.name in ('up', 'down'):
        for x in range(f.w):
            for y in range(f.h):
                f.px(x, y, P_VIDE[4], glow=True)
    elif f.side:
        for y in range(min(3, f.h)):
            for x in range(f.w):
                f.px(x, y, P_VIDE[3] if y else P_VIDE[4], glow=True)


def void_veins(every=4):
    """Veines de neant verticales lumineuses (membranes, cristaux)."""
    def d(f):
        if f.side and f.name not in ('north', 'south'):
            return
        for x in range(f.w):
            if x % every == every // 2:
                for y in range(f.h):
                    if (y + x) % 5 != 0:
                        f.px(x, y, P_VIDE[2] if y % 3 else P_VIDE[3], glow=True)
    return d


def masonry(size=7, glow_rate=0.18):
    """Appareil de blocs (golem) : joints sombres en quinconce ; quelques joints laissent passer la lueur du neant."""
    def d(f):
        if f.w < size or f.h < size:
            return
        for y in range(f.h):
            row = y // size
            for x in range(f.w):
                off = (size // 2) * (row % 2)
                joint_h = y % size == size - 1
                joint_v = (x + off) % size == size - 1
                if joint_h or joint_v:
                    cell = (row * 31 + (x + off) // size * 17 + len(f.name)) % 100
                    if cell < glow_rate * 100:
                        f.px(x, y, P_VIDE[3], glow=True)
                    else:
                        f.px(x, y, P_PIERRE[0])
    return d


def scales(f):
    """Ecailles en rangees decalees : arc clair en haut, ombre en bas."""
    if f.w < 3 or f.h < 3:
        return
    for y in range(0, f.h, 3):
        off = (y // 3) % 2
        for x in range(off, f.w, 3):
            f.px(x, y, P_OBSI[5])
            if y + 2 < f.h:
                f.px(x, y + 2, P_OBSI[0])


def plates(f):
    """Plaques d'armure purpur : liseres clairs en haut, rivets dores aux coins."""
    if not f.side:
        return
    for x in range(f.w):
        f.px(x, 0, P_PURPUR[5])
        f.px(x, f.h - 1, P_PURPUR[0])
    if f.w >= 4 and f.h >= 4:
        for x, y in ((1, 1), (f.w - 2, 1), (1, f.h - 2), (f.w - 2, f.h - 2)):
            f.px(x, y, P_OR[4])


def gold_trim(f):
    """Bande d'or gravee (couronnes, colliers, bracelets) avec gemmes de neant."""
    if not f.side:
        return
    for x in range(f.w):
        f.px(x, 0, P_OR[5])
        f.px(x, f.h - 1, P_OR[1])
        if f.h >= 3 and x % 4 == 1:
            f.px(x, f.h // 2, P_VIDE[4], glow=True)


def rune_band(f):
    """Runes du neant gravees en ligne (lumineuses)."""
    if not f.side or f.h < 3:
        return
    y = f.h // 2
    for x in range(1, f.w - 1):
        k = (x * 7 + y) % 5
        if k in (0, 2):
            f.px(x, y, P_VIDE[4], glow=True)
        if k == 0 and y > 0:
            f.px(x, y - 1, P_VIDE[3], glow=True)
        if k == 2 and y + 1 < f.h:
            f.px(x, y + 1, P_VIDE[3], glow=True)


def crystal(f):
    """Cristal de chorus : arete claire, coeur de neant qui luit a la base."""
    if f.side:
        for y in range(f.h):
            f.px(0, y, P_CHORUS[4])
            if f.w > 2:
                f.px(f.w - 1, y, P_CHORUS[1])
        for x in range(f.w):
            if f.h > 3:
                f.px(x, f.h - 1, P_VIDE[3], glow=True)
