#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Alambique : un alambic d'alchimiste monte sur quatre pattes de cuivre : panse de cuivre sur son foyer, cornue de verre pour tete, serpentin. Lanceur / soutien.
Attaques : fiole (flasque d'acide lancee en cloche), vapeur (jet brulant qui aveugle), distillation (soigne ses allies et repousse)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'alambique', 'Alambique', 'Alambique'
ENTITY_CLASS = 'AlambiqueEntity'
VISIBLE_BOX = (1.8, 2.6, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 3.0, 2.2, 2.2
NOMS = ('Alambique', 'Walking Alembic')
SONS = {'pas': (3, 'Des pattes de cuivre cliquettent', 'Copper legs clank'), 'cri': (2, "L'Alambique tinte", 'The Alembic clinks'), 'mort': (1, "L'Alambique vole en éclats", 'The Alembic shatters'), 'ambiance': (2, "L'Alambique glougloute", 'The Alembic gurgles'), 'lance': (1, 'Une fiole siffle', 'A flask whistles'), 'brise': (2, 'Une fiole se brise', 'A flask shatters'), 'vapeur': (1, 'La vapeur jaillit', 'Steam bursts'), 'distille': (1, 'La distillation commence', 'Distilling begins'), 'soin': (1, 'Un élixir se répand', 'An elixir spreads')}
FRAPPES = {'fiole': 0.7, 'vapeur': 0.6, 'distillation': 1.2}

def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 14, 0), 'racine')
    m.cube(co, 'foyer', (-5, 8, -5), (10, 4, 10), CUIR)
    m.cube(co, 'braise', (-3, 9, -5.4), (6, 2, 1), ACIDE)
    m.cube(co, 'panse_b', (-7, 12, -7), (14, 3, 14), CUIVRE)
    m.cube(co, 'panse', (-9, 15, -9), (18, 9, 18), CUIVRE)
    m.cube(co, 'ceinture', (-9.4, 18, -9.4), (18.8, 2, 18.8), LAITON)
    m.cube(co, 'hublot', (-3.5, 16, -10), (7, 7, 1), ACIDE)
    m.cube(co, 'hublot_cadre', (-4.5, 23, -10.2), (9, 1.5, 1), LAITON)
    m.cube(co, 'epaule', (-7, 24, -7), (14, 3, 14), CUIVRE)
    te = m.bone('tete', (0, 27, 0), co)
    m.cube(te, 'col', (-2.5, 27, -2.5), (5, 5, 5), LAITON)
    m.cube(te, 'cornue', (-5, 32, -6), (10, 9, 10), VERRE)
    m.cube(te, 'liqueur', (-4, 32.5, -6.4), (8, 4, 1), ACIDE)
    m.cube(te, 'oeil_d', (1, 37, -6.8), (3, 3, 1), YEUX)
    m.cube(te, 'oeil_g', (-4, 37, -6.8), (3, 3, 1), YEUX)
    m.cube(te, 'bouchon', (-2.5, 41, -3), (5, 3, 5), CUIR)
    bec = m.bone('bec', (0, 38, 3), te)
    m.cube(bec, 'bec1', (-1.5, 37, 4), (3, 3, 7), LAITON)
    m.cube(bec, 'bec2', (-1.5, 30, 10), (3, 8, 3), LAITON)
    m.cube(co, 'serp1', (9, 17, 1), (4, 2, 7), LAITON, share='serp')
    m.cube(co, 'serp2', (9, 21, 1), (4, 2, 7), LAITON, share='serp')
    m.cube(co, 'serp3', (11, 19, 1), (2, 2, 2), LAITON)
    m.cube(co, 'recup', (8.5, 10, 3), (6, 7, 6), VERRE)
    for side, sx in (('d', 1), ('g', -1)):
        br = m.bone(f'bras_{side}', (10 * sx, 23, -2), co)
        m.cube(br, f'tube_{side}', (10 * sx - 1, 15, -3), (2, 9, 2), CUIVRE, share='tube')
        av = m.bone(f'avant_{side}', (10 * sx, 15, -2), br)
        m.cube(av, f'pince_{side}', (10 * sx - 1.5, 13, -8), (3, 3, 7), LAITON, share='pince')
        m.cube(av, f'fiole_{side}', (10 * sx - 2, 9, -10), (4, 5, 4), ACIDE, share='fiole')
    for nom, sx, sz in (('patte_ad', 1, -1), ('patte_ag', -1, -1), ('patte_rd', 1, 1), ('patte_rg', -1, 1)):
        h = m.bone(nom, (6 * sx, 12, 6 * sz), 'racine')
        m.cube(h, f'cuisse_{nom}', (9 * sx - 3.5, 10, 9 * sz - 1.5), (7, 3, 3), LAITON, share='cuisse')
        m.cube(h, f'genou_{nom}', (12 * sx - 2, 9.5, 9 * sz - 2), (4, 4, 4), CUIVRE, share='genou')
        m.cube(h, f'canon_{nom}', (12 * sx - 1, 1, 9 * sz - 1), (2, 9, 2), CUIVRE, share='canon')
        m.cube(h, f'pied_{nom}', (12 * sx - 2, 0, 9 * sz - 2), (4, 2, 4), LAITON, share='pied')
    return m


COLORS = {'racine': 0, 'corps': 1, 'tete': 2, 'bec': 3}


def animations(m):
    M = ek.M
    L = 'linear'
    ALL = ['corps', 'tete', 'bec', 'bras_d', 'bras_g', 'avant_d', 'avant_g', 'patte_ad', 'patte_ag', 'patte_rd', 'patte_rg']
    P = poser(('corps', 'tete'))
    g = {'bras_d': (10, 0, 14), 'bras_g': (10, 0, -14), 'avant_d': (20, 0, 0), 'avant_g': (20, 0, 0)}

    a = m.anim('repos', 2.4, 'loop')
    P(a, [(0, g), (0.6, M(g, {'tete': (4, 16, 6), 'corps': (0, 0, 2), 'avant_d': (16, 0, 0)})), (1.2, g), (1.8, M(g, {'tete': (-4, -16, -6), 'corps': (0, 0, -2), 'avant_g': (16, 0, 0)})), (2.4, g)], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.6, 0.8), (1.2, 0), (1.8, 0.8), (2.4, 0)])

    a = m.anim('marche', 0.8, 'loop')
    p1 = M(g, {'patte_ad': (22, 0, 10), 'patte_rg': (22, 0, 0), 'patte_ag': (-22, 0, 0), 'patte_rd': (-22, 0, 0), 'corps': (0, 4, 4), 'tete': (0, 0, -6)})
    p2 = M(g, {'patte_ag': (22, 0, -10), 'patte_rd': (22, 0, 0), 'patte_ad': (-22, 0, 0), 'patte_rg': (-22, 0, 0), 'corps': (0, -4, -4), 'tete': (0, 0, 6)})
    P(a, [(0, p1), (0.4, p2), (0.8, p1)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.2, 1.2), (0.4, 0), (0.6, 1.2), (0.8, 0)])

    a = m.anim('fiole', 1.4, 'once')
    arme = S(g, {'corps': (-8, 30, 0), 'bras_d': (-70, 0, 30), 'avant_d': (60, 0, 0), 'tete': (-10, -20, 0)})
    jette = S(g, {'corps': (14, -20, 0), 'bras_d': (130, 0, 0), 'avant_d': (10, 0, 0), 'tete': (8, 10, 0)})
    P(a, [(0, g), (0.5, arme), (0.7, jette, L), (0.95, jette), (1.4, g)], bones=ALL)

    a = m.anim('vapeur', 1.6, 'once')
    chauffe = S(g, {'corps': (-14, 0, 0), 'tete': (-18, 0, 0), 'bras_d': (-30, 0, 40), 'bras_g': (-30, 0, -40)})
    jet = S(g, {'corps': (16, 0, 0), 'tete': (22, 0, 0), 'bras_d': (30, 0, 50), 'bras_g': (30, 0, -50), 'patte_ad': (0, 0, 12), 'patte_ag': (0, 0, -12)})
    P(a, [(0, g), (0.45, chauffe), (0.6, jet, L)] + [(0.7 + 0.1 * i, M(jet, {'corps': (0, 0, 3 * (-1) ** i)}), L) for i in range(5)] + [(1.6, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.45, -2), (0.6, 1), (1.2, 1), (1.6, 0)])

    a = m.anim('distillation', 2.2, 'once')
    monte = S(g, {'bras_d': (150, 0, 30), 'bras_g': (150, 0, -30), 'tete': (-16, 0, 0)})
    P(a, [(0, g), (0.4, monte), (0.7, M(monte, {'corps': (0, 120, 0)})), (1.0, M(monte, {'corps': (0, 240, 0)})), (1.2, M(monte, {'corps': (0, 360, 0), 'tete': (20, 0, 0)})), (1.6, M(monte, {'corps': (0, 360, 0)})), (2.2, M(g, {'corps': (0, 360, 0)}))], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.4, -2.5), (1.2, 4), (1.6, 2), (2.2, 0)])
    P(a, [(0, {'corps': (1, 1, 1)}), (1.0, {'corps': (0.92, 1.06, 0.92)}), (1.2, {'corps': (1.14, 0.94, 1.14)}, L), (1.5, {'corps': (1, 1, 1)}), (2.2, {'corps': (1, 1, 1)})], 'scale', bones=['corps'])

    a = m.anim('degats', 0.45, 'once')
    c = M(g, {'corps': (-14, 0, 10), 'tete': (-22, 20, -18)})
    P(a, [(0, g), (0.07, c, L), (0.22, M(c, {'corps': (8, 0, -12), 'tete': (10, -20, 20)})), (0.45, g)], bones=ALL)

    a = m.anim('mort', 2.2, 'hold')
    plat = S(g, {'patte_ad': (0, 0, 55), 'patte_rd': (0, 0, 55), 'patte_ag': (0, 0, -55), 'patte_rg': (0, 0, -55), 'corps': (10, 0, 24), 'tete': (30, 20, 45), 'bras_d': (0, 0, 60), 'bras_g': (0, 0, -20)})
    P(a, [(0, g), (0.2, M(g, {'corps': (0, 0, 12)}), L), (0.4, M(g, {'corps': (0, 0, -12)}), L), (0.6, M(g, {'corps': (0, 0, 10)}), L), (1.1, plat, L), (2.2, plat)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.6, 2), (1.1, -8), (2.2, -8.5)])
