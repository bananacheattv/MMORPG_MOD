#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gelatide : un cube de gelee corrosive autour d'un noyau, avec les restes de ce qu'il a avale. Special.
Attaques : ecrasement (bondit et s'affale), crachat (boule de gelee gluante), division (se fend et lance des gouttes chercheuses)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'gelatide', 'Gélatide', 'Gelatide'
ENTITY_CLASS = 'GelatideEntity'
VISIBLE_BOX = (2.0, 1.8, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 3.2, 2.2, 2.2
NOMS = ('Gélatide', 'Gelatide')
SONS = {'pas': (3, 'Une gelée clapote', 'Jelly slops'), 'cri': (2, 'La Gélatide tremblote', 'The Gelatide quivers'), 'mort': (1, 'La Gélatide se répand', 'The Gelatide splashes apart'), 'ambiance': (2, 'La Gélatide gargouille', 'The Gelatide gurgles'), 'bond': (1, 'La Gélatide bondit', 'The Gelatide leaps'), 'choc': (1, "La gelée s'écrase", 'Jelly slams down'), 'crache': (1, 'La Gélatide crache', 'The Gelatide spits'), 'colle': (2, 'De la gelée éclabousse', 'Jelly splatters'), 'divise': (1, 'La Gélatide se divise', 'The Gelatide splits')}
FRAPPES = {'ecrasement': 0.55, 'crachat': 0.7, 'division': 1.0}

def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 0, 0), 'racine')
    m.cube(co, 'base', (-13, 0, -13), (26, 4, 26), GELEE)
    m.cube(co, 'masse', (-11, 4, -11), (22, 14, 22), GELEE)
    m.cube(co, 'dome', (-8, 18, -8), (16, 5, 16), GELEE)
    m.cube(co, 'bosse', (3, 22, -5), (5, 4, 5), GELEE)
    m.cube(co, 'gueule', (-6, 6, -11.6), (12, 3, 1), NOIR_B)
    for i, x in enumerate((-4, 0, 3)):
        m.cube(co, f'dent{i}', (x, 8, -12), (1.5, 2, 1), IVOIRE, share='dent')
    for side, sx in (('d', 1), ('g', -1)):
        y = m.bone(f'oeil_{side}', (4.5 * sx, 14, -11), co)
        m.cube(y, f'blanc_{side}', (4.5 * sx - 2.5, 11.5, -12.4), (5, 5, 2), IVOIRE, share='blanc')
        m.cube(y, f'pupille_{side}', (4.5 * sx - 1, 13, -13), (2, 2, 1), NOIR_B, share='pupille')
    no = m.bone('noyau', (0, 11, 0), co)
    m.cube(no, 'crane', (-4, 23, -4), (8, 6, 8), IVOIRE)
    m.cube(no, 'orbite_d', (0.8, 24.5, -4.5), (2, 2, 1), YEUX, share='orbite')
    m.cube(no, 'orbite_g', (-2.8, 24.5, -4.5), (2, 2, 1), YEUX, share='orbite')
    m.cube(co, 'os', (-12.5, 9, 2), (3, 2, 9), IVOIRE)
    m.cube(co, 'fiole', (10, 13, -3), (4, 7, 4), VERRE)
    m.cube(co, 'lame', (6, 16, 7), (2, 12, 2), CUIVRE)
    m.cube(co, 'garde', (4, 24, 6.5), (6, 2, 3), LAITON)
    return m


COLORS = {'racine': 0, 'corps': 1, 'noyau': 2, 'oeil_d': 3, 'oeil_g': 4}


def animations(m):
    M = ek.M
    L = 'linear'
    ALL = ['corps', 'noyau', 'oeil_d', 'oeil_g']
    P = poser(('corps',))
    g = {}

    def sc(a, keys):
        P(a, [(t, {'corps': v}) for t, v in keys], 'scale', bones=['corps'])

    a = m.anim('repos', 2.0, 'loop')
    P(a, [(0, {}), (0.5, {'noyau': (0, 20, 8)}), (1.0, {}), (1.5, {'noyau': (0, -20, -8)}), (2.0, {})], 'rotation', 'catmullrom', bones=ALL)
    sc(a, [(0, (1, 1, 1)), (0.5, (1.05, 0.94, 1.05)), (1.0, (1, 1, 1)), (1.5, (0.96, 1.05, 0.96)), (2.0, (1, 1, 1))])

    a = m.anim('marche', 0.8, 'loop')
    P(a, [(0, {}), (0.2, {'corps': (-8, 0, 0)}), (0.5, {'corps': (8, 0, 0)}), (0.8, {})], bones=ALL)
    sc(a, [(0, (1.14, 0.82, 1.14)), (0.2, (0.9, 1.14, 0.9)), (0.45, (0.94, 1.08, 0.94)), (0.6, (1.18, 0.8, 1.18)), (0.8, (1.14, 0.82, 1.14))])
    hauteur(P, a, 'corps', [(0, 0), (0.2, 2), (0.35, 5), (0.6, 0), (0.8, 0)])

    a = m.anim('ecrasement', 1.4, 'once')
    P(a, [(0, {}), (0.3, {'corps': (-10, 0, 0)}), (0.55, {'corps': (10, 0, 0)}, L), (1.4, {})], bones=ALL)
    sc(a, [(0, (1, 1, 1)), (0.3, (1.28, 0.66, 1.28)), (0.45, (0.8, 1.35, 0.8)), (0.95, (0.9, 1.18, 0.9)), (1.05, (1.45, 0.5, 1.45)), (1.4, (1, 1, 1))])

    a = m.anim('crachat', 1.4, 'once')
    P(a, [(0, {}), (0.5, {'corps': (-18, 0, 0)}), (0.7, {'corps': (20, 0, 0)}, L), (0.95, {'corps': (10, 0, 0)}), (1.4, {})], bones=ALL)
    sc(a, [(0, (1, 1, 1)), (0.5, (1.14, 1.04, 0.86)), (0.7, (0.86, 0.92, 1.28)), (1.0, (1.04, 0.98, 1.0)), (1.4, (1, 1, 1))])

    a = m.anim('division', 2.0, 'once')
    P(a, [(0, {})] + [(0.2 + 0.1 * i, {'corps': (0, 0, (3 + i) * (-1) ** i), 'noyau': (0, 40 * i, 0)}, L) for i in range(7)] + [(1.0, {'noyau': (0, 360, 0), 'oeil_d': (0, 0, 40), 'oeil_g': (0, 0, -40)}, L), (2.0, {'noyau': (0, 360, 0)})], bones=ALL)
    sc(a, [(0, (1, 1, 1)), (0.6, (0.85, 1.2, 0.85)), (0.85, (1.1, 1.25, 1.1)), (1.0, (1.45, 0.62, 1.45)), (1.3, (0.9, 1.1, 0.9)), (2.0, (1, 1, 1))])

    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, {}), (0.07, {'corps': (-18, 0, 8), 'noyau': (0, 40, 20)}, L), (0.22, {'corps': (10, 0, -6)}), (0.45, {})], bones=ALL)
    sc(a, [(0, (1, 1, 1)), (0.07, (1.2, 0.82, 1.2)), (0.22, (0.9, 1.1, 0.9)), (0.45, (1, 1, 1))])

    a = m.anim('mort', 2.2, 'hold')
    P(a, [(0, {}), (0.6, {'noyau': (30, 60, 40)}), (1.4, {'noyau': (80, 120, 90)}), (2.2, {'noyau': (80, 120, 90)})], bones=ALL)
    sc(a, [(0, (1, 1, 1)), (0.3, (0.85, 1.25, 0.85)), (0.55, (1.25, 0.7, 1.25)), (1.4, (1.7, 0.22, 1.7)), (2.2, (1.85, 0.12, 1.85))])
    hauteur(P, a, 'noyau', [(0, 0), (0.55, 0), (1.4, -18), (2.2, -20)])
