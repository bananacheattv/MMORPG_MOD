# -*- coding: utf-8 -*-
"""Cristal resonnant de Geodrax : point faible du chant de la geode. Socle de roche fendue d'ou s'eleve une grande pointe
d'amethyste qui flotte et vibre, entouree d'un anneau d'eclats de quartz. Tant qu'il en reste un debout, Geodrax est
protege. Pas d'oeuf ni de nom propre (RESSOURCES = False). Clips : repos, surgit, degats, mort (bris)."""
import math

import entity_kit as ek
from style import ROCHE_FENDUE, ROCHE_SOMBRE, AME, QUARTZ, facets, geode_inside, heart

KEY = 'pylone_geode'
TITLE = 'Cristal résonnant'
CLS = 'PyloneGeode'
ENTITY_CLASS = 'DungeonWeakPoint'
VISIBLE_BOX = (1.4, 3, 0)
VIEW_SCALE = 5.0
SHEET_SCALE = 3.0
GIF_SCALE = 3.0
RESSOURCES = False
FRAPPES = {}
COLORS = {'racine': 0, 'cristal': 5, 'anneau': 3}


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    so = m.bone('socle', (0, 0, 0), 'racine')
    m.cube(so, 'socle_c', (-13, 0, -13), (26, 7, 26), ROCHE_FENDUE)
    m.cube(so, 'socle_haut', (-9, 7, -9), (18, 4, 18), ROCHE_SOMBRE, deco={'up': [geode_inside]})
    for k in range(5):
        a = k * 2 * math.pi / 5 + 0.4
        x, z = round(11 * math.cos(a)), round(11 * math.sin(a))
        p = m.bone(f'pointe_{k}', (x, 7, z), so, rot=(-24 * math.sin(a), 0, 24 * math.cos(a)))
        m.cube(p, f'pointe_{k}_c', (x - 2, 7, z - 2), (4, 10 + 3 * (k % 2), 4), AME, share=f'pointe_{k % 2}')
    cr = m.bone('cristal', (0, 44, 0), 'racine')
    m.cube(cr, 'cristal_c', (-7, 22, -7), (14, 40, 14), AME)
    m.cube(cr, 'cristal_haut', (-5, 62, -5), (10, 8, 10), AME, deco={'*': [facets]})
    m.cube(cr, 'cristal_pointe', (-2, 70, -2), (4, 7, 4), QUARTZ)
    m.cube(cr, 'cristal_bas', (-5, 15, -5), (10, 7, 10), AME, deco={'*': [facets]})
    m.cube(cr, 'cristal_coeur', (-4, 38, -8), (8, 8, 1), AME, deco={'*': [heart]})
    for i, (r, y, n) in enumerate(((17, 32, 7), (13, 54, 5))):
        an = m.bone(f'anneau_{i}', (0, y, 0), 'racine')
        for k in range(n):
            a = 2 * math.pi * k / n
            x, z = round(r * math.cos(a)), round(r * math.sin(a))
            m.cube(an, f'anneau_{i}_{k}', (x - 1.5, y - 2, z - 1.5), (3, 5, 3), AME if k % 2 else QUARTZ, share=f'anneau_{k % 2}')
    return m


def animations(m):
    L = 'linear'

    def spin(a, T, turns=1.0, bob=2.0, pos=True):
        n = 8
        ek.key_poses(a, [(T * i / n, {'cristal': (0, 360 * turns * i / n, 0), 'anneau_0': (0, -360 * turns * i / n, 8 * math.sin(2 * math.pi * i / n)),
                                      'anneau_1': (0, 540 * turns * i / n, -8 * math.sin(2 * math.pi * i / n))}, L) for i in range(n + 1)],
                     bones=['cristal', 'anneau_0', 'anneau_1'])
        if pos:
            ek.key_poses(a, [(T * i / n, {'cristal': (0, bob * math.sin(2 * math.pi * i / n), 0)}, 'catmullrom') for i in range(n + 1)], 'position',
                         bones=['cristal'])

    a = m.anim('repos', 4.0, 'loop')
    spin(a, 4.0, 1.0)
    # surgit (1 s) : le cristal jaillit du socle en tournoyant
    a = m.anim('surgit', 1.0, 'once')
    ek.key_poses(a, [(0, {'cristal': (0, -36, 0)}), (0.6, {'cristal': (0, 5, 0)}), (1.0, {})], 'position', bones=['cristal'])
    ek.key_poses(a, [(0, {'cristal': (0.1, 0.1, 0.1), 'anneau_0': (0.1, 0.1, 0.1), 'anneau_1': (0.1, 0.1, 0.1)}), (0.6, {'cristal': (1.2, 1.2, 1.2)}),
                     (1.0, {})], 'scale', bones=['cristal', 'anneau_0', 'anneau_1'])
    spin(a, 1.0, 1.0, pos=False)
    a = m.anim('degats', 0.4, 'once')
    ek.key_poses(a, [(0, {}), (0.08, {'cristal': (14, 0, -10)}, L), (0.4, {})], bones=['cristal'])
    ek.key_poses(a, [(0, {}), (0.08, {'cristal': (1.14, 0.88, 1.14)}, L), (0.4, {})], 'scale', bones=['cristal'])
    # mort (1 s) : le cristal se fend, enfle et vole en eclats ; l'anneau se disperse
    a = m.anim('mort', 1.0, 'hold')
    ek.key_poses(a, [(0, {}), (0.4, {'cristal': (1.3, 1.1, 1.3)}), (0.55, {'cristal': (0.001, 0.001, 0.001), 'anneau_0': (1.8, 1.8, 1.8),
                                                                            'anneau_1': (1.8, 1.8, 1.8)}, L),
                     (1.0, {'cristal': (0.001, 0.001, 0.001), 'anneau_0': (0.001, 0.001, 0.001), 'anneau_1': (0.001, 0.001, 0.001)})], 'scale',
                 bones=['cristal', 'anneau_0', 'anneau_1'])
    ek.key_poses(a, [(0, {}), (0.4, {'cristal': (0, 0, 25)})], bones=['cristal'])
