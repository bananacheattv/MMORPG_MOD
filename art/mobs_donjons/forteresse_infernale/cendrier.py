#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cendrier : pyromancien a capuche flottante de cendre, urne ardente tenue par une chaine et baton. Distance.
Attaques : cendres (souffle en cone), pluie (braises qui tombent sur la proie), embrasement (anneau de feu autour de lui)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'cendrier', 'Cendrier', 'Cendrier'
ENTITY_CLASS = 'CendrierEntity'
VISIBLE_BOX = (2.2, 2.6, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.6, 2.0, 2.0
NOMS = ('Cendrier', 'Ashcaller')
SONS = {'pas': (3, 'Une robe traîne', 'A robe drags'), 'incante': (2, 'Le Cendrier incante', 'The Ashcaller chants'),
        'souffle': (1, 'Un souffle de cendres', 'A blast of ash'), 'pluie': (1, 'Des braises tombent', 'Embers rain down'),
        'eclat': (1, 'Une braise explose', 'An ember bursts'), 'embrase': (1, 'Le feu se déchaîne', 'Fire erupts'),
        'cri': (2, 'Le Cendrier siffle', 'The Ashcaller hisses'), 'mort': (1, 'Le Cendrier tombe en cendres', 'The Ashcaller turns to ash'),
        'ambiance': (2, 'Des braises crépitent', 'Embers crackle')}
FRAPPES = {'cendres': 0.7, 'pluie': 1.0, 'embrasement': 1.2}


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 14, 0), 'racine')
    ro = m.bone('robe', (0, 14, 0), co)
    m.cube(ro, 'jupe_haut', (-5, 9, -4), (10, 6, 8), TOILE)
    m.cube(ro, 'jupe_milieu', (-6, 4, -5), (12, 6, 10), TOILE)
    m.cube(ro, 'jupe_bas', (-7, 1, -6), (14, 3, 12), ROCHE)
    for i, x in enumerate((-6, -1, 4)):
        m.cube(ro, f'lambeau{i}', (x, -0.5, -6.3), (2, 3, 0.5), BRAISE, share='lambeau')
    m.cube(co, 'taille', (-4.5, 15, -3), (9, 3, 6), LAITON)
    m.cube(co, 'torse', (-5, 18, -3.5), (10, 9, 7), TOILE)
    m.cube(co, 'etole', (-2, 9, -4.6), (4, 18, 1), PEAU)
    m.cube(co, 'glyphe', (-1, 19, -5), (2, 4, 0.5), BRAISE)
    te = m.bone('tete', (0, 27, 0), co)
    m.cube(te, 'visage', (-4, 27, -4), (8, 8, 7), ROCHE)
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'oeil_{side}', (1.8 * sx - 1, 31, -4.6), (2, 1, 1), YEUX, share='oeil')
        m.cube(te, f'cote_{side}', (4.5 * sx - 1, 27, -5), (2, 10, 9), TOILE, share='cote')
    m.cube(te, 'capuche', (-5, 35, -5.5), (10, 3, 10), TOILE)
    m.cube(te, 'nuque', (-5, 27, 3), (10, 8, 2), TOILE)
    m.cube(te, 'couronne', (-3, 38, -2), (6, 2, 5), LAITON)
    m.cube(te, 'flamme', (-1, 40, -0.5), (2, 4, 2), BRAISE)
    for side, sx in (('d', 1), ('g', -1)):
        br = m.bone(f'bras_{side}', (6 * sx, 25, 0), co)
        m.cube(br, f'epaule_{side}', (6.5 * sx - 2.5, 23, -3), (5, 4, 6), LAITON, share='epaule')
        m.cube(br, f'haut_{side}', (6.5 * sx - 2, 17, -2), (4, 7, 4), TOILE, share='haut')
        av = m.bone(f'avant_{side}', (6.5 * sx, 17.5, 0), br)
        m.cube(av, f'manche_{side}', (6.5 * sx - 2.5, 12, -2.5), (5, 6, 5), TOILE, share='manche')
        m.cube(av, f'main_{side}', (6.5 * sx - 1.5, 9, -1.5), (3, 4, 3), ROCHE, share='main')
    ur = m.bone('urne', (-6.5, 9, -1), 'avant_g')
    m.cube(ur, 'chaine', (-7, 5, -1.5), (1, 5, 1), FER)
    m.cube(ur, 'vase', (-9.5, -1, -4), (6, 6, 6), FER_R)
    m.cube(ur, 'levre', (-10, 5, -4.5), (7, 1, 7), LAITON)
    m.cube(ur, 'cendre', (-8.5, 6, -3), (4, 2, 4), BRAISE)
    ba = m.bone('baton', (6.5, 10, 0), 'avant_d')
    m.cube(ba, 'hampe', (6, -2, -3), (1, 30, 1), CUIR)
    m.cube(ba, 'fourche', (4, 28, -3), (5, 1, 1), FER)
    for i, x in enumerate((4, 8)):
        m.cube(ba, f'dent{i}', (x, 29, -3), (1, 4, 1), FER, share='dent')
    m.cube(ba, 'orbe', (5, 29, -4), (3, 3, 3), BRAISE)
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2, "machoire": 3, "queue": 4}


def animations(m):
    M = ek.M
    L = 'linear'
    ALL = ['corps', 'robe', 'tete', 'bras_d', 'bras_g', 'avant_d', 'avant_g', 'urne', 'baton']
    P = poser(('corps', 'robe', 'tete'))
    g = {'bras_d': (14, 0, 10), 'avant_d': (20, 0, 0), 'baton': (-30, 0, 0), 'bras_g': (20, 0, -18), 'avant_g': (40, 0, 0), 'urne': (-54, 0, 14)}
    a = m.anim('repos', 2.6, 'loop')
    P(a, [(0, g), (0.65, M(g, {'tete': (0, 12, 0), 'urne': (16, 0, 0), 'bras_g': (6, 0, 0)})), (1.3, g),
          (1.95, M(g, {'tete': (4, -12, 0), 'urne': (-16, 0, 0), 'bras_d': (4, 0, 4)})), (2.6, g)], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, 0.5), (1.3, 2), (2.6, 0.5)])
    a = m.anim('marche', 1.0, 'loop')
    p1 = M(g, {'corps': (8, 6, 0), 'robe': (8, 0, 4), 'urne': (22, 0, 0)})
    p2 = M(g, {'corps': (8, -6, 0), 'robe': (8, 0, -4), 'urne': (-22, 0, 0)})
    P(a, [(0, p1), (0.5, p2), (1.0, p1)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 1), (0.25, 2), (0.5, 1), (0.75, 2), (1.0, 1)])
    a = m.anim('cendres', 1.5, 'once')
    arme = S(g, {'corps': (-12, -30, 0), 'bras_g': (-30, 0, -40), 'avant_g': (60, 0, 0), 'urne': (30, 0, 0)})
    jet = S(g, {'corps': (18, 16, 0), 'bras_g': (96, 0, 10), 'avant_g': (0, 0, 0), 'urne': (-110, 0, 0), 'tete': (8, 0, 0)})
    P(a, [(0, g), (0.55, arme), (0.7, jet, L), (1.1, M(jet, {'corps': (0, -16, 0)})), (1.5, g)], bones=ALL)
    a = m.anim('pluie', 1.9, 'once')
    leve = S(g, {'corps': (-14, 0, 0), 'tete': (-22, 0, 0), 'bras_d': (170, 0, 14), 'avant_d': (10, 0, 0), 'baton': (-20, 0, 0), 'bras_g': (60, 0, -50)})
    abat = S(g, {'corps': (20, 0, 0), 'bras_d': (70, 0, 0), 'avant_d': (0, 0, 0), 'baton': (20, 0, 0), 'bras_g': (20, 0, -50)})
    P(a, [(0, g), (0.6, leve), (0.85, M(leve, {'bras_d': (0, 0, 12)})), (1.0, abat, L), (1.4, abat), (1.9, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.6, 3), (1.0, 0), (1.9, 0)])
    a = m.anim('embrasement', 2.2, 'once')
    ramasse = S(g, {'corps': (30, 0, 0), 'tete': (20, 0, 0), 'bras_d': (60, 0, -30), 'bras_g': (60, 0, 30), 'avant_d': (80, 0, 0), 'avant_g': (80, 0, 0)})
    ouvre = S(g, {'corps': (-18, 0, 0), 'tete': (-24, 0, 0), 'bras_d': (30, 0, 110), 'bras_g': (30, 0, -110), 'avant_d': (10, 0, 0), 'avant_g': (10, 0, 0), 'urne': (30, 0, 60)})
    P(a, [(0, g), (0.7, ramasse), (1.05, ramasse), (1.2, ouvre, L), (1.6, ouvre), (2.2, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.7, -2), (1.2, 5), (1.6, 4), (2.2, 0)])
    a = m.anim('degats', 0.45, 'once')
    c = M(g, {'corps': (-22, 10, 6), 'tete': (-18, -16, 10), 'bras_g': (30, 0, -30), 'urne': (40, 0, 0)})
    P(a, [(0, g), (0.07, c, L), (0.22, M(c, {'corps': (8, -8, -4)})), (0.45, g)], bones=ALL)
    a = m.anim('mort', 2.2, 'hold')
    plie = S(g, {'corps': (30, 0, 0), 'tete': (40, 0, 0), 'bras_d': (30, 0, 30), 'bras_g': (30, 0, -30)})
    tas = S(plie, {'corps': (78, 0, 10), 'robe': (-60, 0, 0), 'tete': (10, 20, 30), 'bras_d': (100, 0, 50), 'bras_g': (100, 0, -50), 'urne': (60, 0, 80), 'baton': (60, 0, 0)})
    P(a, [(0, g), (0.6, plie), (1.3, tas, L), (2.2, tas)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.6, -3), (1.3, -10), (2.2, -11)])
