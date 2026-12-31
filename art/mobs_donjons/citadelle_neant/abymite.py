# -*- coding: utf-8 -*-
"""Abymite : essaim volant autour d'un noyau du vide. Attaques : dard (pique), essaim (eclats chercheurs), abime (puits qui aspire)."""
import math
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'abymite', 'Abymite', 'Abymite'
ENTITY_CLASS = 'AbymiteEntity'
VISIBLE_BOX = (3.4, 3.0, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.0, 1.6, 1.6
NOMS = ('Abymite', 'Abyssite Swarm')
SONS = {'pas': (3, 'Des ailes vrombissent', 'Wings buzz'), 'voix': (2, "L'essaim crépite", 'The swarm crackles'), 'dard': (1, "L'essaim fonce", 'The swarm lunges'), 'essaim': (1, 'Des éclats jaillissent', 'Shards burst out'), 'abime': (1, "Un abîme s'ouvre", 'An abyss opens'), 'eclat': (1, 'Un éclat claque', 'A shard snaps'), 'cri': (2, "L'essaim siffle", 'The swarm hisses'), 'mort': (1, "L'essaim se disperse", 'The swarm scatters'), 'ambiance': (2, 'Un bourdonnement creux', 'A hollow buzzing')}
FRAPPES = {'dard': 0.55, 'essaim': 0.65, 'abime': 0.75}
L = 'linear'
N = 8


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 14, 0), 'racine')
    m.cube(co, 'noyau', (-4, 10, -4), (8, 8, 8), OBSI)
    m.cube(co, 'fente', (-3, 13, -4.6), (6, 2, 1), FEU)
    te = m.bone('tete', (0, 14, -4), co)
    m.cube(te, 'oeil', (-1.5, 12.5, -5), (3, 3, 1), YEUX)
    for k, (x, y, z) in enumerate(((-1, 18, -1), (-1, 7, -1), (4, 13, -1), (-6, 13, -1))):
        m.cube(co, f'pointe{k}', (x, y, z), (2, 3, 2), PURPUR, share='pointe')
    anneau = m.bone('anneau', (0, 14, 0), co)
    for i in range(N):
        a = i / N * 2 * math.pi
        cx, cz, cy = round(math.cos(a) * 11), round(math.sin(a) * 11), 14 + (4 if i % 2 else -4)
        b = m.bone(f'mite{i}', (cx, cy, cz), anneau)
        m.cube(b, f'mite{i}_c', (cx - 2, cy - 1.5, cz - 2), (4, 3, 4), PURPUR if i % 2 else CHORUS, share=f'c{i % 2}')
        m.cube(b, f'mite{i}_o', (cx - 1, cy - 0.5, cz - 2.6), (2, 1, 1), YEUX, share='o')
        for side, sx in (('d', 1), ('g', -1)):
            w = m.bone(f'aile{i}{side}', (cx + 2 * sx, cy + 1, cz), b)
            m.cube(w, f'aile{i}{side}_c', (cx + 2 if sx > 0 else cx - 6, cy + 1, cz - 1), (4, 1, 3), VOILE, share='aile')
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2}


def animations(m):
    ALL = ['corps', 'tete', 'anneau'] + [f'mite{i}' for i in range(N)] + [f'aile{i}{s}' for i in range(N) for s in 'dg']
    P = poser(('corps', 'tete'))

    def pose(tour=0, aile=0, corps=(0, 0, 0)):
        d = {'corps': corps, 'anneau': (0, tour, 0)}
        for i in range(N):
            s = 1 if i % 2 else -1
            d[f'aile{i}d'] = (0, 0, aile * s)
            d[f'aile{i}g'] = (0, 0, -aile * s)
        return d

    def rayon(a, keys):
        for i in range(N):
            ang = i / N * 2 * math.pi
            cx, cz = math.cos(ang) * 11, math.sin(ang) * 11
            P(a, [(t, {f'mite{i}': (cx * (r - 1), 0, cz * (r - 1))}) for t, r in keys], 'position', bones=[f'mite{i}'])

    def tourne(name, length, tours, corps, loop='loop'):
        a = m.anim(name, length, loop)
        n = int(round(length / 0.1))
        P(a, [(round(k * length / n, 3), pose(360 * tours * k / n, 46 if k % 2 else -46, corps(k / n))) for k in range(n + 1)], bones=ALL)
        return a
    a = tourne('repos', 2.4, 1, lambda u: (0, 0, 0))
    hauteur(P, a, 'corps', [(0, 0), (1.2, 2), (2.4, 0)])
    a = tourne('vol', 1.2, 1, lambda u: (20, 0, 0))
    hauteur(P, a, 'corps', [(0, -0.6), (0.6, 0.8), (1.2, -0.6)])
    a = tourne('dard', 1.4, 2, lambda u: (-30, 0, 0) if u < 0.35 else (50, 0, 0) if u < 0.7 else (0, 0, 0), 'once')
    rayon(a, [(0, 1), (0.45, 1.4), (0.55, 0.45), (0.95, 0.45), (1.4, 1)])
    a = tourne('essaim', 1.6, 2, lambda u: (0, 0, 0), 'once')
    rayon(a, [(0, 1), (0.5, 0.4), (0.66, 1.7), (1.0, 1.5), (1.6, 1)])
    a = tourne('abime', 1.9, 4, lambda u: (-20, 0, 0) if u < 0.4 else (24, 0, 0) if u < 0.8 else (0, 0, 0), 'once')
    rayon(a, [(0, 1), (0.6, 1.6), (0.76, 0.6), (1.4, 1.3), (1.9, 1)])
    P(a, [(0, {'corps': (1, 1, 1)}), (0.6, {'corps': (0.6, 0.6, 0.6)}), (0.76, {'corps': (1.6, 1.6, 1.6)}), (1.9, {'corps': (1, 1, 1)})], 'scale', bones=['corps'])
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, pose()), (0.08, pose(30, 40, (-30, 20, 20))), (0.45, pose())], bones=ALL)
    rayon(a, [(0, 1), (0.08, 1.5), (0.45, 1)])
    a = tourne('mort', 2.0, 2, lambda u: (70 * u, 0, 40 * u), 'hold')
    rayon(a, [(0, 1), (0.8, 2.2), (2.0, 2.6)])
    hauteur(P, a, 'corps', [(0, 0), (0.6, 4), (2.0, -11)])
    P(a, [(0, {'corps': (1, 1, 1)}), (1.2, {'corps': (0.9, 0.9, 0.9)}), (2.0, {'corps': (0.2, 0.2, 0.2)})], 'scale', bones=['corps'])
