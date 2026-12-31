#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Taurebrase : taureau infernal de roche fissuree, criniere de braise et cornes geantes. Champion du donjon.
Attaques : cornes (coup de tete qui souleve), charge (fonce en laissant une trainee de feu), pietinement (onde de feu)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'taurebrase', 'Taurebrase', 'Taurebrase'
ENTITY_CLASS = 'TaurebraseEntity'
VISIBLE_BOX = (3.6, 3.0, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.0, 1.6, 1.6
NOMS = ('Taurebrase', 'Emberbull')
SONS = {'pas': (3, 'Des sabots martèlent', 'Hooves pound'), 'souffle': (2, 'Le Taurebrase renâcle', 'The Emberbull snorts'),
        'cornes': (1, 'Des cornes éventrent', 'Horns gore'), 'charge': (1, 'Le Taurebrase charge', 'The Emberbull charges'),
        'pietine': (1, 'Le sol éclate', 'The ground erupts'), 'cri': (2, 'Le Taurebrase mugit', 'The Emberbull bellows'),
        'mort': (1, "Le Taurebrase s'effondre", 'The Emberbull falls'), 'ambiance': (2, 'Le Taurebrase meugle', 'The Emberbull lows')}
FRAPPES = {'cornes': 0.6, 'charge': 0.9, 'pietinement': 0.9}


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 18, 4), 'racine')
    m.cube(co, 'poitrail', (-10, 13, -9), (20, 17, 13), ROCHE)
    m.cube(co, 'bosse', (-8, 28, -7), (16, 6, 10), ROCHE)
    m.cube(co, 'arriere', (-8, 14, 4), (16, 13, 13), SOMBRE)
    m.cube(co, 'ventre', (-6, 12, -4), (12, 2, 18), BRAISE)
    for i, (z, h) in enumerate(((-7, 6), (-2, 8), (3, 5))):
        m.cube(co, f'criniere{i}', (-1.5, 33, z), (3, h, 4), BRAISE)
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(co, f'plaque_{side}', (10.5 * sx - 1.5, 20, -8), (3, 11, 10), FER_R, share='plaque')
    te = m.bone('tete', (0, 24, -9), co)
    m.cube(te, 'crane', (-7, 17, -20), (14, 12, 11), SOMBRE)
    m.cube(te, 'chanfrein', (-4, 26, -21), (8, 4, 6), FER)
    m.cube(te, 'mufle', (-5, 14, -25), (10, 8, 6), PEAU)
    m.cube(te, 'anneau', (-3, 12, -26), (6, 4, 1), LAITON)
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'narine_{side}', (2.5 * sx - 1, 18, -25.6), (2, 2, 1), BRAISE, share='narine')
        m.cube(te, f'oeil_{side}', (4.5 * sx - 1.5, 23, -20.6), (3, 2, 1), YEUX, share='oeil')
        m.cube(te, f'corne_{side}', (10.5 * sx - 4, 25, -16), (8, 4, 4), CORNE, share='corne')
        m.cube(te, f'corne2_{side}', (15.5 * sx - 2, 26, -20), (4, 4, 6), CORNE, share='corne2')
        m.cube(te, f'pointe_{side}', (15.5 * sx - 1.5, 27, -25), (3, 3, 5), FER, share='pointe')
        m.cube(te, f'oreille_{side}', (9 * sx - 2, 21, -13), (4, 2, 3), SOMBRE, share='oreille')
    for nom, x, z, w in (('patte_ad', 8, -4, 8), ('patte_ag', -8, -4, 8), ('patte_rd', 6, 13, 6), ('patte_rg', -6, 13, 6)):
        h = m.bone(nom, (x, 17, z), 'racine')
        m.cube(h, f'cuisse_{nom}', (x - w / 2, 8, z - w / 2), (w, 11, w), ROCHE, share='cuisse' + str(w))
        b = m.bone(f'bas_{nom[6:]}', (x, 8, z), h)
        m.cube(b, f'canon_{nom}', (x - 2.5, 3, z - 2.5), (5, 6, 5), SOMBRE, share='canon')
        m.cube(b, f'sabot_{nom}', (x - 3.5, 0, z - 4), (7, 3, 7), FER, share='sabot')
    q = m.bone('queue', (0, 25, 17), co)
    m.cube(q, 'q1', (-1, 14, 16), (2, 12, 2), SOMBRE)
    m.cube(q, 'touffe', (-2, 9, 15), (4, 6, 4), BRAISE)
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2, "machoire": 3, "queue": 4}


def animations(m):
    M = ek.M
    L = 'linear'
    ALL = ['corps', 'tete', 'queue', 'patte_ad', 'patte_ag', 'patte_rd', 'patte_rg', 'bas_ad', 'bas_ag', 'bas_rd', 'bas_rg']
    P = poser(('corps', 'tete'))
    g = {'tete': (8, 0, 0)}
    a = m.anim('repos', 2.6, 'loop')
    P(a, [(0, g), (0.65, M(g, {'tete': (10, 14, 0), 'queue': (0, 0, 24)})), (1.3, g), (1.95, M(g, {'tete': (-8, -12, 0), 'queue': (0, 0, -24)})), (2.6, g)], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.65, 0.8), (1.3, 0), (1.95, 0.8), (2.6, 0)])
    a = m.anim('marche', 0.9, 'loop')
    p1 = M(g, {'patte_ad': (30, 0, 0), 'patte_rg': (30, 0, 0), 'patte_ag': (-30, 0, 0), 'patte_rd': (-30, 0, 0), 'bas_ad': (-20, 0, 0), 'corps': (0, 0, 3), 'tete': (6, 0, 0), 'queue': (0, 0, 20)})
    p2 = M(g, {'patte_ag': (30, 0, 0), 'patte_rd': (30, 0, 0), 'patte_ad': (-30, 0, 0), 'patte_rg': (-30, 0, 0), 'bas_ag': (-20, 0, 0), 'corps': (0, 0, -3), 'queue': (0, 0, -20)})
    P(a, [(0, p1), (0.45, p2), (0.9, p1)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.22, 1.5), (0.45, 0), (0.67, 1.5), (0.9, 0)])
    a = m.anim('cornes', 1.4, 'once')
    bas = S(g, {'corps': (12, 0, 0), 'tete': (36, -16, 0), 'patte_ad': (18, 0, 0), 'patte_ag': (18, 0, 0), 'bas_ad': (-30, 0, 0), 'bas_ag': (-30, 0, 0)})
    haut = S(g, {'corps': (-16, 0, 0), 'tete': (-40, 16, 0), 'queue': (40, 0, 0)})
    P(a, [(0, g), (0.45, bas), (0.6, haut, L), (0.9, haut), (1.4, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.45, -3), (0.6, 2.5), (1.4, 0)])
    a = m.anim('charge', 2.0, 'once')
    gratte = S(g, {'corps': (8, 0, 0), 'tete': (30, 0, 0), 'patte_ad': (36, 0, 0), 'bas_ad': (-70, 0, 0), 'queue': (50, 0, 0)})
    course1 = S(gratte, {'patte_ad': (50, 0, 0), 'patte_ag': (40, 0, 0), 'patte_rd': (-44, 0, 0), 'patte_rg': (-36, 0, 0), 'bas_ad': (-20, 0, 0)})
    course2 = S(gratte, {'patte_ad': (-36, 0, 0), 'patte_ag': (-44, 0, 0), 'patte_rd': (40, 0, 0), 'patte_rg': (50, 0, 0), 'bas_ad': (-20, 0, 0)})
    P(a, [(0, g), (0.35, gratte), (0.55, M(gratte, {'patte_ad': (-40, 0, 0)}), L), (0.75, gratte), (0.9, course1, L), (1.02, course2, L), (1.14, course1, L), (1.26, course2, L), (1.4, course1, L), (1.55, gratte), (2.0, g)], bones=ALL)
    a = m.anim('pietinement', 1.9, 'once')
    cabre = S(g, {'corps': (-30, 0, 0), 'tete': (-20, 0, 0), 'patte_ad': (70, 0, 0), 'patte_ag': (70, 0, 0), 'bas_ad': (-90, 0, 0), 'bas_ag': (-90, 0, 0), 'patte_rd': (-30, 0, 0), 'patte_rg': (-30, 0, 0)})
    abat = S(g, {'corps': (10, 0, 0), 'tete': (30, 0, 0), 'patte_ad': (-10, 0, 0), 'patte_ag': (-10, 0, 0), 'queue': (60, 0, 0)})
    P(a, [(0, g), (0.65, cabre), (0.75, cabre), (0.9, abat, L), (1.35, abat), (1.9, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.65, 8), (0.9, -3), (1.35, -3), (1.9, 0)])
    a = m.anim('degats', 0.45, 'once')
    c = M(g, {'corps': (-8, 6, 6), 'tete': (-22, -18, 8), 'queue': (40, 0, 20)})
    P(a, [(0, g), (0.07, c, L), (0.45, g)], bones=ALL)
    a = m.anim('mort', 2.4, 'hold')
    plie = S(g, {'patte_ad': (20, 0, 0), 'patte_ag': (20, 0, 0), 'bas_ad': (-110, 0, 0), 'bas_ag': (-110, 0, 0), 'corps': (16, 0, 0), 'tete': (20, 0, 0)})
    flanc = S(g, {'corps': (0, 0, 78), 'tete': (30, -20, -10), 'patte_ad': (30, 0, 78), 'patte_ag': (50, 0, 78), 'patte_rd': (-30, 0, 78), 'patte_rg': (-50, 0, 78)})
    P(a, [(0, g), (0.6, plie), (1.3, flanc, L), (2.4, flanc)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.6, -5), (1.3, -8), (2.4, -9)])
