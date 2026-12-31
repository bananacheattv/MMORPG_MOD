#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Diablotin : petit demon ailé et cornu a trident, rapide. Attaques : trident (double estoc), boule (boule de feu), bond."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'diablotin', 'Diablotin', 'Diablotin'
ENTITY_CLASS = 'DiablotinEntity'
VISIBLE_BOX = (2.0, 1.7, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 3.4, 2.4, 2.4
NOMS = ('Diablotin', 'Imp')
SONS = {'pas': (3, 'Des sabots trottinent', 'Hooves patter'), 'rire': (2, 'Le Diablotin ricane', 'The Imp cackles'),
        'estoc': (1, 'Un trident siffle', 'A trident stabs'), 'boule': (1, 'Une boule de feu fuse', 'A fireball flies'),
        'eclat': (1, 'Le feu explose', 'Fire bursts'), 'bond': (1, 'Des ailes claquent', 'Wings flap'),
        'cri': (2, 'Le Diablotin glapit', 'The Imp yelps'), 'mort': (1, 'Le Diablotin se consume', 'The Imp burns out'),
        'ambiance': (2, 'Le Diablotin marmonne', 'The Imp mutters')}
FRAPPES = {'trident': 0.45, 'boule': 0.65, 'bond': 0.45}


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 9, 0), 'racine')
    m.cube(co, 'bassin', (-3, 8, -2), (6, 3, 5), CUIR)
    m.cube(co, 'torse', (-4, 11, -3), (8, 7, 6), PEAU)
    m.cube(co, 'ceinture', (-3.3, 10, -2.3), (6.6, 1, 5.6), LAITON)
    m.cube(co, 'coeur', (-1.5, 13, -3.4), (3, 3, 0.5), BRAISE)
    te = m.bone('tete', (0, 18, -1), co)
    m.cube(te, 'crane', (-5, 18, -6), (10, 9, 9), PEAU)
    m.cube(te, 'front', (-5.5, 24, -6.5), (11, 2, 4), SOMBRE)
    m.cube(te, 'nez', (-1, 21, -7.5), (2, 2, 2), SOMBRE)
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'oeil_{side}', (2.5 * sx - 1, 22, -6.6), (2, 2, 1), YEUX, share='oeil')
        m.cube(te, f'corne_{side}', (3.5 * sx - 1, 26, -3), (2, 4, 2), CORNE, share='corne')
        m.cube(te, f'pointe_{side}', (4.5 * sx - 0.5, 29, -2), (1, 4, 1), CORNE, share='pointe')
        m.cube(te, f'oreille_{side}', (6 * sx - 1.5, 21, -1), (3, 2, 1), PEAU, share='oreille')
    mc = m.bone('machoire', (0, 20, -2), te)
    m.cube(mc, 'menton', (-3.5, 17.5, -6.5), (7, 2, 5), SOMBRE)
    for i, x in enumerate((-2.5, 2.5)):
        m.cube(mc, f'croc{i}', (x - 0.5, 19, -6.5), (1, 2, 1), CORNE, share='croc')
    for side, sx in (('d', 1), ('g', -1)):
        br = m.bone(f'bras_{side}', (5 * sx, 16.5, 0), co)
        m.cube(br, f'haut_{side}', (5 * sx - 1.5, 10, -1.5), (3, 7, 3), PEAU, share='haut')
        av = m.bone(f'avant_{side}', (5 * sx, 10.5, 0), br)
        m.cube(av, f'av_{side}', (5 * sx - 1.5, 5, -1.5), (3, 6, 3), SOMBRE, share='av')
        m.cube(av, f'poing_{side}', (5 * sx - 1.5, 3, -2), (3, 3, 4), PEAU, share='poing')
        ai = m.bone(f'aile_{side}', (2 * sx, 16, 3), co)
        m.cube(ai, f'os_{side}', (6 * sx - 4, 19, 3), (8, 2, 1), SOMBRE, share='os')
        m.cube(ai, f'voile_{side}', (6 * sx - 4, 12, 3.2), (8, 7, 0.5), TOILE, share='voile')
        m.cube(ai, f'griffe_{side}', (10 * sx - 0.5, 16, 3), (1, 6, 1), CORNE, share='griffe')
        j = m.bone(f'jambe_{side}', (2 * sx, 9, 0), 'racine')
        m.cube(j, f'cuisse_{side}', (2 * sx - 1.5, 4.5, -1.5), (3, 5, 4), PEAU, share='cuisse')
        b = m.bone(f'mollet_{side}', (2 * sx, 4.5, 0), j)
        m.cube(b, f'mol_{side}', (2 * sx - 1, 1, 0), (2, 4, 2), SOMBRE, share='mol')
        m.cube(b, f'sabot_{side}', (2 * sx - 1.5, 0, -2), (3, 2, 4), FER, share='sabot')
    tr = m.bone('trident', (5, 4, 0), 'avant_d')
    m.cube(tr, 'manche', (4.5, 3.5, -10), (1, 1, 20), FER)
    m.cube(tr, 'traverse', (2, 3.5, -11), (6, 1, 1), FER_R)
    for i, x in enumerate((2, 4.5, 7)):
        m.cube(tr, f'dent{i}', (x, 3.5, -15), (1, 1, 4), BRAISE, share='dent')
    q = m.bone('queue', (0, 9, 3), co)
    m.cube(q, 'q1', (-1, 8, 3), (2, 2, 7), SOMBRE)
    q2 = m.bone('queue2', (0, 9, 10), q)
    m.cube(q2, 'q2', (-0.5, 8.5, 10), (1, 1, 6), SOMBRE)
    m.cube(q2, 'fleche', (-2, 8.5, 16), (4, 1, 3), BRAISE)
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2, "machoire": 3, "queue": 4}


def animations(m):
    M = ek.M
    L = 'linear'
    ALL = ['corps', 'tete', 'machoire', 'bras_d', 'bras_g', 'avant_d', 'avant_g', 'aile_d', 'aile_g', 'jambe_d', 'jambe_g', 'mollet_d', 'mollet_g', 'queue', 'queue2']
    P = poser(('corps', 'tete', 'machoire'))
    g = {'corps': (10, 0, 0), 'tete': (-8, 0, 0), 'bras_d': (20, 0, 12), 'avant_d': (20, 0, 0), 'bras_g': (8, 0, -14), 'avant_g': (30, 0, 0),
         'aile_d': (0, -24, 0), 'aile_g': (0, 24, 0), 'jambe_d': (18, 0, 0), 'jambe_g': (18, 0, 0), 'mollet_d': (-34, 0, 0), 'mollet_g': (-34, 0, 0)}
    bat = {'aile_d': (0, -30, 0), 'aile_g': (0, 30, 0)}
    a = m.anim('repos', 2.0, 'loop')
    P(a, [(0, g), (0.5, M(g, {'aile_d': (0, 22, 0), 'aile_g': (0, -22, 0), 'tete': (0, 16, 8), 'queue': (0, 18, 0)})), (1.0, g),
          (1.5, M(g, {'aile_d': (0, 22, 0), 'aile_g': (0, -22, 0), 'tete': (6, -16, -8), 'queue': (0, -18, 0), 'machoire': (20, 0, 0)})), (2.0, g)], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.5, 0.8), (1.0, 0), (1.5, 0.8), (2.0, 0)])
    a = m.anim('marche', 0.6, 'loop')
    p1 = M(g, {'jambe_d': (38, 0, 0), 'jambe_g': (-38, 0, 0), 'mollet_g': (-30, 0, 0), 'bras_g': (40, 0, 0), 'corps': (10, 8, 0), 'aile_d': (0, 30, 0), 'aile_g': (0, -30, 0), 'queue': (0, 14, 0)})
    p2 = M(g, {'jambe_g': (38, 0, 0), 'jambe_d': (-38, 0, 0), 'mollet_d': (-30, 0, 0), 'bras_g': (-40, 0, 0), 'corps': (10, -8, 0), 'queue': (0, -14, 0)})
    P(a, [(0, p1), (0.3, p2), (0.6, p1)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.15, 1.6), (0.3, 0), (0.45, 1.6), (0.6, 0)])
    a = m.anim('trident', 1.0, 'once')
    arme = S(g, {'corps': (-10, 36, 0), 'bras_d': (-30, 0, 20), 'avant_d': (90, 0, 0), 'bras_g': (60, 0, -30), 'machoire': (30, 0, 0)})
    estoc = S(g, {'corps': (28, -22, 0), 'bras_d': (80, 0, 0), 'avant_d': (6, 0, 0), 'bras_g': (-30, 0, -40), 'machoire': (30, 0, 0)})
    P(a, [(0, g), (0.3, arme), (0.45, estoc, L), (0.56, arme), (0.72, estoc, L), (1.0, g)], bones=ALL)
    a = m.anim('boule', 1.4, 'once')
    insp = S(g, {'corps': (-18, 0, 0), 'tete': (-20, 0, 0), 'bras_g': (150, 0, -20), 'avant_g': (30, 0, 0), 'aile_d': (0, 36, 0), 'aile_g': (0, -36, 0)})
    jet = S(g, {'corps': (26, 0, 0), 'bras_g': (80, 0, 0), 'avant_g': (0, 0, 0), 'machoire': (44, 0, 0), **bat})
    P(a, [(0, g), (0.5, insp), (0.65, jet, L), (0.95, jet), (1.4, g)], bones=ALL)
    a = m.anim('bond', 1.2, 'once')
    ram = S(g, {'corps': (36, 0, 0), 'jambe_d': (70, 0, 0), 'jambe_g': (70, 0, 0), 'mollet_d': (-110, 0, 0), 'mollet_g': (-110, 0, 0), **bat})
    vol = S(g, {'corps': (30, 0, 0), 'bras_d': (100, 0, 0), 'avant_d': (0, 0, 0), 'aile_d': (0, 40, 20), 'aile_g': (0, -40, -20), 'jambe_d': (-30, 0, 0), 'jambe_g': (-10, 0, 0), 'machoire': (40, 0, 0)})
    bas = S(ram, {'bras_d': (50, 0, 0), 'avant_d': (0, 0, 0)})
    P(a, [(0, g), (0.3, ram), (0.45, vol, L), (0.75, vol), (0.9, bas, L), (1.2, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.3, -3), (0.55, 2), (0.9, -3), (1.2, 0)])
    a = m.anim('degats', 0.45, 'once')
    c = M(g, {'corps': (-26, 10, 6), 'tete': (-20, -20, 14), 'machoire': (30, 0, 0), 'bras_g': (30, 0, -30), 'aile_d': (0, 30, 0), 'aile_g': (0, -30, 0)})
    P(a, [(0, g), (0.07, c, L), (0.22, M(c, {'corps': (10, -10, -6)})), (0.45, g)], bones=ALL)
    a = m.anim('mort', 2.0, 'hold')
    genoux = S(g, {'jambe_d': (60, 0, 0), 'jambe_g': (60, 0, 0), 'mollet_d': (-130, 0, 0), 'mollet_g': (-130, 0, 0), 'tete': (-20, 0, 20), 'machoire': (50, 0, 0)})
    sol = S(genoux, {'corps': (86, 0, 0), 'tete': (-40, 30, 30), 'bras_d': (110, 0, 30), 'bras_g': (110, 0, -30), 'avant_d': (0, 0, 0), 'aile_d': (0, -60, -40), 'aile_g': (0, 60, 40)})
    P(a, [(0, g), (0.55, genoux), (1.1, sol, L), (2.0, sol)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.55, -5), (1.1, -6.5), (2.0, -6.5)])
