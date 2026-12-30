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
