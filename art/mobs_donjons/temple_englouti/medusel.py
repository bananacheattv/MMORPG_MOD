# -*- coding: utf-8 -*-
"""Medusel : grande meduse luminescente qui flotte. Attaques : fouet (tentacules), bulles (chercheuses), foudre (colonne sur la proie)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur
import math

KEY, TITLE, CLS = 'medusel', 'Médusel', 'Medusel'
ENTITY_CLASS = 'MeduselEntity'
VISIBLE_BOX = (2.2, 2.6, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.6, 2.0, 2.0
NOMS = ('Médusel', 'Jellisle')
SONS = {'pas': (1, "L'eau clapote", 'Water laps'), 'chant': (2, 'La Méduse chante', 'The jellyfish hums'),
        'fouet': (1, 'Des tentacules cinglent', 'Tentacles lash'), 'bulles': (1, 'Des bulles filent', 'Bubbles stream'),
        'eclat': (1, 'Une bulle éclate', 'A bubble pops'), 'foudre': (1, 'La foudre crépite', 'Lightning crackles'),
        'cri': (2, 'La Méduse tressaille', 'The jellyfish shudders'), 'mort': (1, 'La Méduse se dissout', 'The jellyfish melts'),
        'ambiance': (2, 'Des bulles remontent', 'Bubbles rise')}
FRAPPES = {'fouet': 0.5, 'bulles': 0.65, 'foudre': 0.7}
T = [(5, 0), (3.5, 3.5), (0, 5), (-3.5, 3.5), (-5, 0), (-3.5, -3.5), (0, -5), (3.5, -3.5)]


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 20, 0), 'racine')
    cl = m.bone('cloche', (0, 22, 0), co)
    m.cube(cl, 'bord', (-9, 21, -9), (18, 3, 18), GELEE)
    m.cube(cl, 'dome', (-8, 24, -8), (16, 6, 16), GELEE)
    m.cube(cl, 'haut', (-6, 30, -6), (12, 3, 12), GELEE)
    m.cube(cl, 'sommet', (-3, 33, -3), (6, 2, 6), LUEUR)
    for i, (x, z) in enumerate(((-9.3, -9.3), (7.3, -9.3), (-9.3, 7.3), (7.3, 7.3), (-1, -9.6), (-1, 7.6), (-9.6, -1), (7.6, -1))):
        m.cube(cl, f'perle{i}', (x, 21.5, z), (2, 2, 2), LUEUR, share='perle')
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(cl, f'oeil_{side}', (3 * sx - 1.5, 25, -8.6), (3, 3, 1), YEUX, share='oeil')
    co_ = m.bone('coeur', (0, 20, 0), co)
    m.cube(co_, 'noyau', (-3.5, 17, -3.5), (7, 5, 7), LUEUR)
    for k, (x, z) in enumerate(T):
        a = m.bone(f't{k}a', (x, 21, z), co)
        m.cube(a, f'ta{k}', (x - 1, 13, z - 1), (2, 8, 2), GELEE, share='ta')
        b = m.bone(f't{k}b', (x, 13, z), a)
        m.cube(b, f'tb{k}', (x - 0.5, 4, z - 0.5), (1, 9, 1), TACHES if k % 2 else GELEE, share='tbl' if k % 2 else 'tbg')
        m.cube(b, f'bout{k}', (x - 1, 2, z - 1), (2, 2, 2), LUEUR, share='bout')
    return m


COLORS = {"racine": 0, "corps": 1, "cloche": 2, "coeur": 3}


def animations(m):
    L = 'linear'
    ALL = ['corps', 'cloche', 'coeur'] + [f't{k}{s}' for k in range(8) for s in 'ab']
    P = poser(())

    def pose(ecart, ph=0.0, plie=0.0, extra=None):
        d = {'corps': (0, 0, 0)}
        for k, (x, z) in enumerate(T):
            ux, uz = x / 5.0, z / 5.0
            w = 8 * math.sin(ph + k * 0.9)
            d[f't{k}a'] = (-uz * ecart + w, 0, ux * ecart)
            d[f't{k}b'] = (-uz * plie - w * 1.6, 0, ux * plie + w)
        d.update(extra or {})
        return d

    def pulse(a, times, ys):
        a_ = a
        P(a_, [(t, {'cloche': (s, h, s)}) for t, h, s in times], 'scale', bones=['cloche'])
        hauteur(P, a_, 'corps', ys)
    g = pose(10)
    a = m.anim('repos', 2.4, 'loop')
    P(a, [(k * 0.6, pose(10 + 14 * (k % 2), k * 1.5708, -8 * (k % 2))) for k in range(5)], 'rotation', 'catmullrom', bones=ALL)
    pulse(a, [(0, 1, 1), (0.6, 0.85, 1.12), (1.2, 1, 1), (1.8, 0.85, 1.12), (2.4, 1, 1)], [(0, 0), (0.6, -1.5), (1.2, 1), (1.8, -1.5), (2.4, 0)])
    a = m.anim('nage', 1.0, 'loop')
    P(a, [(0, pose(36, 0, 10)), (0.4, pose(2, 2.0, -20)), (1.0, pose(36, 6.28, 10))], bones=ALL)
    pulse(a, [(0, 1.15, 0.88), (0.4, 0.8, 1.18), (1.0, 1.15, 0.88)], [(0, 0), (0.4, 2.5), (1.0, 0)])
    a = m.anim('fouet', 1.3, 'once')
    arme = pose(62, 0, 40, {'corps': (-22, 0, 0)})
    coup = pose(20, 0, 0, {'corps': (26, 0, 0)})
    for k in (5, 6, 7):
        coup[f't{k}a'] = (96, 0, 0)
        coup[f't{k}b'] = (18, 0, 0)
        arme[f't{k}a'] = (-30, 0, 0)
    P(a, [(0, g), (0.35, arme), (0.5, coup, L), (0.8, coup), (1.3, g)], bones=ALL)
    pulse(a, [(0, 1, 1), (0.35, 0.85, 1.15), (0.5, 1.15, 0.9), (1.3, 1, 1)], [(0, 0), (0.35, 2), (0.5, -2), (1.3, 0)])
    a = m.anim('bulles', 1.5, 'once')
    P(a, [(0, g), (0.45, pose(4, 1.0, -30, {'corps': (-30, 0, 0)})), (0.65, pose(52, 2.0, 30, {'corps': (20, 0, 0)}), L), (1.0, pose(44, 3.0, 20)), (1.5, g)], bones=ALL)
    pulse(a, [(0, 1, 1), (0.45, 1.25, 1.2), (0.65, 0.75, 1.0), (1.5, 1, 1)], [(0, 0), (0.45, 1), (0.65, -1), (1.5, 0)])
    a = m.anim('foudre', 1.8, 'once')
    charge = pose(108, 0, 56)
    P(a, [(0, g), (0.55, charge), (0.62, pose(112, 3, 62), L), (0.7, pose(4, 0, -4), L), (1.2, pose(6, 2, -6)), (1.8, g)], bones=ALL)
    P(a, [(t, {'coeur': (0, y, 0)}) for t, y in ((0, 0), (0.55, 540), (0.7, 720), (1.2, 900), (1.8, 1080))], 'rotation', bones=['coeur']) if False else None
    pulse(a, [(0, 1, 1), (0.55, 1.3, 1.25), (0.7, 0.75, 0.9), (1.8, 1, 1)], [(0, 0), (0.55, 5), (0.7, -3), (1.8, 0)])
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, g), (0.08, pose(44, 2, 34, {'corps': (-24, 0, 14)}), L), (0.45, g)], bones=ALL)
    pulse(a, [(0, 1, 1), (0.08, 0.7, 1.25), (0.45, 1, 1)], [(0, 0), (0.45, 0)])
    a = m.anim('mort', 2.0, 'hold')
    plat = pose(84, 0, 6, {'corps': (8, 0, 12)})
    P(a, [(0, g), (0.4, pose(30, 2, -30)), (1.3, plat, L), (2.0, plat)], bones=ALL)
    pulse(a, [(0, 1, 1), (0.4, 1.3, 1.15), (1.3, 0.45, 1.3), (2.0, 0.35, 1.35)], [(0, 0), (0.4, 2), (1.3, -17), (2.0, -18)])
