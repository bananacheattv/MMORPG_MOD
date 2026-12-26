# -*- coding: utf-8 -*-
"""Cristal d'ancrage du Nihilarque : point faible de l'egide. Socle d'obsidienne cercle d'or d'ou s'eleve un grand cristal
de chorus veine de neant qui flotte et tourne, deux anneaux d'eclats en orbite. Tant qu'il en reste un debout, l'egide de
l'Archonte tient. Pas d'oeuf ni de nom propre : les sons et le nom sont ceux du boss (RESSOURCES = False)."""
import math

import entity_kit as ek
from style import OBSI, OBSI_FENDUE, CHORUS, VIDE, OR, void_tip, void_veins, crystal, gold_trim, rune_band

KEY = 'ancre_neant'
TITLE = "Cristal d'ancrage du Néant"
CLS = 'AncreNeant'
ENTITY_CLASS = 'NihilarqueWeakPoint'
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
    m.cube(so, 'socle_c', (-11, 0, -11), (22, 6, 22), OBSI_FENDUE, deco={'sides': [rune_band]})
    m.cube(so, 'socle_or', (-12, 5, -12), (24, 2, 24), OR, deco={'sides': [gold_trim]})
    m.cube(so, 'socle_haut', (-7, 7, -7), (14, 4, 14), OBSI)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        x, z = round(10 * math.cos(a)), round(10 * math.sin(a))
        p = m.bone(f'pointe_{k}', (x, 7, z), so, rot=(-20 * math.sin(a), 0, 20 * math.cos(a)))
        m.cube(p, f'pointe_{k}_c', (x - 1.5, 7, z - 1.5), (3, 12, 3), CHORUS, deco={'sides': [crystal], 'up': [void_tip]}, share='pointe')
    cr = m.bone('cristal', (0, 40, 0), 'racine')
    m.cube(cr, 'cristal_c', (-6, 22, -6), (12, 34, 12), CHORUS, deco={'sides': [crystal, void_veins(4)]})
    m.cube(cr, 'cristal_haut', (-4, 56, -4), (8, 8, 8), CHORUS, deco={'sides': [crystal], 'up': [void_tip]})
    m.cube(cr, 'cristal_pointe', (-2, 64, -2), (4, 6, 4), VIDE, deco={'*': [void_tip]})
    m.cube(cr, 'cristal_bas', (-4, 16, -4), (8, 6, 8), CHORUS, deco={'down': [void_tip]})
    m.cube(cr, 'cristal_coeur', (-3, 36, -7), (6, 6, 1), VIDE)
    for i, (r, y, n) in enumerate(((16, 30, 6), (12, 50, 5))):
        an = m.bone(f'anneau_{i}', (0, y, 0), 'racine')
        for k in range(n):
            a = 2 * math.pi * k / n
            x, z = round(r * math.cos(a)), round(r * math.sin(a))
            m.cube(an, f'anneau_{i}_{k}', (x - 1.5, y - 1.5, z - 1.5), (3, 3, 3), VIDE if k % 2 else OR, deco={'*': [void_tip]} if k % 2 else {},
                   share=f'anneau_{k % 2}')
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
    a = m.anim('vol', 2.0, 'loop')
    spin(a, 2.0, 1.0, 3.0)
    # surgit (1 s) : le cristal monte du socle en tournoyant
    a = m.anim('surgit', 1.0, 'once')
    ek.key_poses(a, [(0, {'cristal': (0, -30, 0)}), (0.7, {'cristal': (0, 4, 0)}), (1.0, {})], 'position', bones=['cristal'])
    ek.key_poses(a, [(0, {'cristal': (0.1, 0.1, 0.1), 'anneau_0': (0.1, 0.1, 0.1), 'anneau_1': (0.1, 0.1, 0.1)}), (0.7, {'cristal': (1.15, 1.15, 1.15)}),
                     (1.0, {})], 'scale', bones=['cristal', 'anneau_0', 'anneau_1'])
    spin(a, 1.0, 1.0, pos=False)
    a = m.anim('degats', 0.4, 'once')
    ek.key_poses(a, [(0, {}), (0.08, {'cristal': (14, 0, -10)}, L), (0.4, {})], bones=['cristal'])
    ek.key_poses(a, [(0, {}), (0.08, {'cristal': (1.12, 0.9, 1.12)}, L), (0.4, {})], 'scale', bones=['cristal'])
    # mort (1 s) : le cristal se fend, enfle et vole en eclats ; les anneaux se dispersent
    a = m.anim('mort', 1.0, 'hold')
    ek.key_poses(a, [(0, {}), (0.4, {'cristal': (1.3, 1.1, 1.3)}), (0.55, {'cristal': (0.001, 0.001, 0.001), 'anneau_0': (1.8, 1.8, 1.8),
                                                                            'anneau_1': (1.8, 1.8, 1.8)}, L),
                     (1.0, {'cristal': (0.001, 0.001, 0.001), 'anneau_0': (0.001, 0.001, 0.001), 'anneau_1': (0.001, 0.001, 0.001)})], 'scale',
                 bones=['cristal', 'anneau_0', 'anneau_1'])
    ek.key_poses(a, [(0, {}), (0.4, {'cristal': (0, 0, 25)})], bones=['cristal'])
