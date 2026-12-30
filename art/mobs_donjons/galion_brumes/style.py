# -*- coding: utf-8 -*-
"""Style des mobs du Galion des Brumes : un galion gobelin echoue dans une grotte marine noyee de brume. Bois de chene noir
gorge d'eau, cordages goudronnes, ferrures rouillees et bronze vert-de-gris, voiles en loques ; tout est couvert d'algues
et de balanes. Les noyes ont la chair gris-bleu gonflee d'eau, la brume luit d'un bleu-vert froid. Echelle 2 (32 texels
par bloc), rendus a ~0,55."""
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
