#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Homoncule : petit etre d'alchimiste a grosse tete recousue, fiole d'acide plantee dans le dos, longues griffes. Rapide.
Attaques : griffes (double coup), bond (saute sur sa proie), cri (hurlement strident en cone)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'homoncule', 'Homoncule', 'Homoncule'
ENTITY_CLASS = 'HomonculeEntity'
VISIBLE_BOX = (1.2, 1.6, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 3.6, 2.4, 2.4
NOMS = ('Homoncule', 'Homunculus')
SONS = {
    'pas': (3, 'Des pas nus', 'Bare footsteps'),
    'griffes': (1, 'Des griffes lacèrent', 'Claws slash'),
    'bond': (1, "L'Homoncule bondit", 'The Homunculus leaps'),
    'choc': (1, 'Un choc mou', 'A wet thud'),
    'cri_aigu': (1, "L'Homoncule hurle", 'The Homunculus shrieks'),
    'cri': (2, 'Homoncule gémit', 'Homunculus whimpers'),
    'mort': (1, 'Homoncule s\'effondre', 'Homunculus collapses'),
    'ambiance': (2, 'Homoncule grogne', 'Homunculus grumbles'),
}
FRAPPES = {'griffes': 0.45, 'bond': 0.5, 'cri': 0.7}


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 9, 0), 'racine')
    m.cube(co, 'bassin', (-3.5, 8, -2.5), (7, 3, 5), CUIR)
    m.cube(co, 'torse', (-4, 11, -3), (8, 7, 6), PALE)
    m.cube(co, 'couture', (-0.5, 11, -3.3), (1, 7, 0.5), CUIR)
    m.cube(co, 'sangle', (-4.3, 15, -3.3), (8.6, 1, 6.6), CUIR)
    fi = m.bone('fiole', (0, 15, 3), co)
    m.cube(fi, 'ventre_fiole', (-3, 12, 3), (6, 6, 5), ACIDE)
    m.cube(fi, 'col_fiole', (-1.5, 18, 4), (3, 4, 3), VERRE)
    m.cube(fi, 'bouchon', (-2, 22, 3.5), (4, 2, 4), CUIR)
    m.cube(fi, 'cerclage', (-3.3, 14, 2.7), (6.6, 1, 5.6), LAITON)
    te = m.bone('tete', (0, 18, -1), co)
    m.cube(te, 'crane', (-6, 18, -7), (12, 11, 11), PALE_T)
    m.cube(te, 'bosse', (-6.5, 26, -4), (6, 5, 6), PALE)
    m.cube(te, 'suture', (-6.3, 25, -7.3), (12.6, 1, 0.5), CUIR)
    m.cube(te, 'oeil_d', (1.5, 21, -7.6), (3, 3, 1), YEUX)
    m.cube(te, 'oeil_g', (-4, 22, -7.6), (2, 2, 1), YEUX)
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'oreille_{side}', (6 * sx - 0.5, 20, -3), (1, 5, 4), ROSE, share='oreille')
    mc = m.bone('machoire', (0, 20, -3), te)
    m.cube(mc, 'menton', (-4, 17, -7.5), (8, 2, 5), CHAIR)
    for i, x in enumerate((-3, -1, 1, 3)):
        m.cube(mc, f'dent{i}', (x - 0.5, 19, -7.5), (1, 1.5, 1), IVOIRE, share='dent')
    for side, sx in (('d', 1), ('g', -1)):
        br = m.bone(f'bras_{side}', (5 * sx, 16.5, 0), co)
        m.cube(br, f'haut_{side}', (5 * sx - 1.5, 10, -1.5), (3, 7, 3), PALE, share='haut')
        av = m.bone(f'avant_{side}', (5 * sx, 10, 0), br)
        m.cube(av, f'avant_{side}', (5 * sx - 1.5, 4, -2), (3, 7, 3), CHAIR, share='avant')
        for k in (-1.5, 0, 1.5):
            m.cube(av, f'griffe_{side}{int(k + 2)}', (5 * sx + k - 0.5, 0.5, -3), (1, 4, 1), IVOIRE, share='griffe')
        j = m.bone(f'jambe_{side}', (2.2 * sx, 9, 0), 'racine')
        m.cube(j, f'cuisse_{side}', (2.2 * sx - 1.5, 4, -1.5), (3, 5, 3), PALE, share='cuisse')
        b = m.bone(f'mollet_{side}', (2.2 * sx, 4.5, 0), j)
        m.cube(b, f'mollet_{side}', (2.2 * sx - 1.5, 1, -1), (3, 4, 3), CHAIR, share='mollet')
        m.cube(b, f'pied_{side}', (2.2 * sx - 2, 0, -4), (4, 2, 6), PALE_T, share='pied')
    return m


COLORS = {'racine': 0, 'corps': 1, 'tete': 2, 'machoire': 3, 'fiole': 4}


def animations(m):
    M = ek.M
    L = 'linear'
    ALL = ['corps', 'tete', 'machoire', 'fiole', 'bras_d', 'bras_g', 'avant_d', 'avant_g', 'jambe_d', 'jambe_g', 'mollet_d', 'mollet_g']
    P = poser(('corps', 'tete', 'machoire'))
    g = {'corps': (16, 0, 0), 'tete': (-10, 0, 0), 'bras_d': (8, 0, 14), 'bras_g': (8, 0, -14), 'avant_d': (30, 0, 0), 'avant_g': (30, 0, 0),
         'jambe_d': (18, 0, 0), 'jambe_g': (18, 0, 0), 'mollet_d': (-34, 0, 0), 'mollet_g': (-34, 0, 0)}

    a = m.anim('repos', 2.0, 'loop')
    P(a, [(0, g), (0.5, M(g, {'tete': (4, 14, 10), 'machoire': (14, 0, 0), 'corps': (3, 0, 0)})), (1.0, g),
          (1.5, M(g, {'tete': (-2, -16, -12), 'corps': (3, 0, 0), 'avant_d': (20, 0, 0)})), (2.0, g)], 'rotation', 'catmullrom', bones=ALL)

    a = m.anim('marche', 0.6, 'loop')
    p1 = M(g, {'jambe_d': (38, 0, 0), 'jambe_g': (-38, 0, 0), 'mollet_g': (-30, 0, 0), 'bras_d': (-40, 0, 0), 'bras_g': (40, 0, 0), 'corps': (10, 8, 0), 'tete': (0, -8, 6)})
    p2 = M(g, {'jambe_g': (38, 0, 0), 'jambe_d': (-38, 0, 0), 'mollet_d': (-30, 0, 0), 'bras_g': (-40, 0, 0), 'bras_d': (40, 0, 0), 'corps': (10, -8, 0), 'tete': (0, 8, -6)})
    P(a, [(0, p1), (0.3, p2), (0.6, p1)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.15, 1.4), (0.3, 0), (0.45, 1.4), (0.6, 0)])

    a = m.anim('griffes', 1.0, 'once')
    arme = S(g, {'corps': (-4, 30, 0), 'bras_d': (110, 0, 40), 'avant_d': (50, 0, 0), 'bras_g': (30, 0, -30), 'machoire': (30, 0, 0)})
    c1 = S(g, {'corps': (30, -30, 0), 'bras_d': (40, 0, -30), 'avant_d': (10, 0, 0), 'bras_g': (110, 0, -40), 'machoire': (30, 0, 0)})
    c2 = S(g, {'corps': (30, 30, 0), 'bras_g': (40, 0, 30), 'avant_g': (10, 0, 0), 'bras_d': (-20, 0, 30)})
    P(a, [(0, g), (0.3, arme), (0.45, c1, L), (0.58, c1), (0.72, c2, L), (1.0, g)], bones=ALL)

    a = m.anim('bond', 1.3, 'once')
    ram = S(g, {'corps': (36, 0, 0), 'tete': (-30, 0, 0), 'jambe_d': (70, 0, 0), 'jambe_g': (70, 0, 0), 'mollet_d': (-110, 0, 0), 'mollet_g': (-110, 0, 0), 'bras_d': (-40, 0, 20), 'bras_g': (-40, 0, -20)})
    vol = S(g, {'corps': (34, 0, 0), 'tete': (-30, 0, 0), 'bras_d': (150, 0, 20), 'bras_g': (150, 0, -20), 'avant_d': (10, 0, 0), 'avant_g': (10, 0, 0), 'jambe_d': (-30, 0, 0), 'jambe_g': (-10, 0, 0), 'machoire': (40, 0, 0)})
    bas = S(g, {'corps': (40, 0, 0), 'bras_d': (50, 0, 30), 'bras_g': (50, 0, -30), 'jambe_d': (60, 0, 0), 'jambe_g': (60, 0, 0), 'mollet_d': (-90, 0, 0), 'mollet_g': (-90, 0, 0)})
    P(a, [(0, g), (0.35, ram), (0.5, vol, L), (0.85, vol), (0.95, bas, L), (1.3, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.35, -3), (0.55, 2), (0.95, -3), (1.3, 0)])

    a = m.anim('cri', 1.6, 'once')
    insp = S(g, {'corps': (-14, 0, 0), 'tete': (-30, 0, 0), 'bras_d': (-20, 0, 40), 'bras_g': (-20, 0, -40)})
    hurl = S(g, {'corps': (26, 0, 0), 'tete': (-20, 0, 0), 'machoire': (60, 0, 0), 'bras_d': (-30, 0, 70), 'bras_g': (-30, 0, -70)})
    P(a, [(0, g), (0.55, insp), (0.7, hurl, L)] + [(0.8 + 0.1 * i, M(hurl, {'tete': (0, 0, 10 * (-1) ** i)}), L) for i in range(4)] + [(1.6, g)], bones=ALL)

    a = m.anim('degats', 0.45, 'once')
    c = M(g, {'corps': (-26, 10, 6), 'tete': (-20, -20, 14), 'machoire': (30, 0, 0), 'bras_d': (30, 0, 30), 'bras_g': (30, 0, -30)})
    P(a, [(0, g), (0.07, c, L), (0.22, M(c, {'corps': (10, -10, -6)})), (0.45, g)], bones=ALL)

    a = m.anim('mort', 2.0, 'hold')
    genoux = S(g, {'jambe_d': (60, 0, 0), 'jambe_g': (60, 0, 0), 'mollet_d': (-130, 0, 0), 'mollet_g': (-130, 0, 0), 'tete': (-20, 0, 20), 'machoire': (50, 0, 0)})
    sol = S(genoux, {'corps': (86, 0, 0), 'tete': (-40, 30, 30), 'bras_d': (110, 0, 30), 'bras_g': (110, 0, -30), 'avant_d': (0, 0, 0), 'avant_g': (0, 0, 0)})
    P(a, [(0, g), (0.55, genoux), (1.1, sol, L), (2.0, sol)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.55, -5), (1.1, -6.5), (2.0, -6.5)])
