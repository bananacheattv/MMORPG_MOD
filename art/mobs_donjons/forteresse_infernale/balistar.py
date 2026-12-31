#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Balistar : baliste demoniaque vivante, sur quatre pattes de fer, tete cornue et grand arc. Lanceur.
Attaques : carreau (gros trait enflamme), salve (trois traits en eventail), ruade (coup de l'affut quand on le serre)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'balistar', 'Balistar', 'Balistar'
ENTITY_CLASS = 'BalistarEntity'
VISIBLE_BOX = (3.2, 2.4, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.6, 2.0, 2.0
NOMS = ('Balistar', 'Ballistar')
SONS = {'pas': (3, 'Des pattes de fer claquent', 'Iron legs clatter'), 'treuil': (1, "Un treuil se tend", 'A winch tightens'),
        'tire': (1, 'La baliste claque', 'The ballista fires'), 'impact': (1, 'Un carreau explose', 'A bolt explodes'),
        'ruade': (1, "L'affût rue", 'The frame bucks'), 'cri': (2, 'Le Balistar grince', 'The Ballistar creaks'),
        'mort': (1, 'La baliste se disloque', 'The ballista falls apart'), 'ambiance': (2, 'Du bois grince', 'Wood creaks')}
FRAPPES = {'carreau': 1.0, 'salve': 1.1, 'ruade': 0.5}


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 12, 2), 'racine')
    m.cube(co, 'affut', (-5, 10, -6), (10, 5, 20), CUIR)
    m.cube(co, 'bandeau1', (-5.5, 9.5, -3), (11, 6, 2), FER)
    m.cube(co, 'bandeau2', (-5.5, 9.5, 8), (11, 6, 2), FER)
    m.cube(co, 'foyer', (-3, 8, 2), (6, 3, 5), BRAISE)
    fu = m.bone('fut', (0, 17, 2), co)
    m.cube(fu, 'rail', (-2, 16, -14), (4, 3, 28), FER)
    m.cube(fu, 'gorge', (-1, 19, -14), (2, 0.5, 26), LAITON)
    m.cube(fu, 'treuil', (-5, 16, 10), (10, 4, 4), LAITON)
    for side, sx in (('d', 1), ('g', -1)):
        ar = m.bone(f'arc_{side}', (2 * sx, 18, -11), fu)
        m.cube(ar, f'branche_{side}', (8 * sx - 6, 17, -12), (12, 3, 3), FER_R, share='branche')
        m.cube(ar, f'bout_{side}', (16 * sx - 3, 17, -10), (6, 3, 3), CORNE, share='bout')
        m.cube(ar, f'corde_{side}', (9.5 * sx - 9.5, 18.5, -7.5), (19, 0.5, 0.5), BRAISE, share='corde')
    tr = m.bone('trait', (0, 20, 0), fu)
    m.cube(tr, 'hampe', (-0.5, 19.5, -15), (1, 1, 22), CUIR)
    m.cube(tr, 'fer', (-1.5, 18.5, -20), (3, 3, 5), BRAISE)
    m.cube(tr, 'empennage', (-2, 20, 4), (4, 0.5, 4), PEAU)
    te = m.bone('tete', (0, 13, -6), co)
    m.cube(te, 'crane', (-5, 7, -14), (10, 8, 8), PEAU)
    m.cube(te, 'museau', (-3, 7, -17), (6, 4, 4), SOMBRE)
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'oeil_{side}', (3 * sx - 1, 12, -14.5), (2, 2, 1), YEUX, share='oeil')
        m.cube(te, f'corne_{side}', (6 * sx - 1.5, 12, -12), (3, 3, 3), CORNE, share='corne')
        m.cube(te, f'pointe_{side}', (8 * sx - 1, 13, -14), (2, 2, 5), CORNE, share='pointe')
    mc = m.bone('machoire', (0, 8, -8), te)
    m.cube(mc, 'menton', (-4, 5, -15), (8, 2, 8), SOMBRE)
    for i, x in enumerate((-3, 3)):
        m.cube(mc, f'croc{i}', (x - 0.5, 7, -15), (1, 2, 1), CORNE, share='croc')
    for nom, x, z in (('patte_ad', 7, -4), ('patte_ag', -7, -4), ('patte_rd', 7, 11), ('patte_rg', -7, 11)):
        sx = 1 if x > 0 else -1
        h = m.bone(nom, (5 * sx, 12, z), 'racine')
        m.cube(h, f'cuisse_{nom}', (x - 2.5, 7, z - 2.5), (5, 7, 5), FER_R, share='cuisse')
        b = m.bone(f'bas_{nom[6:]}', (x, 7, z), h)
        m.cube(b, f'canon_{nom}', (x - 1.5 + sx, 2, z - 1.5), (3, 6, 3), FER, share='canon')
        m.cube(b, f'pied_{nom}', (x - 2.5 + sx, 0, z - 3.5), (5, 3, 6), FER, share='pied')
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2, "machoire": 3, "queue": 4}


def animations(m):
    M = ek.M
    L = 'linear'
    ALL = ['corps', 'fut', 'arc_d', 'arc_g', 'trait', 'tete', 'machoire', 'patte_ad', 'patte_ag', 'patte_rd', 'patte_rg', 'bas_ad', 'bas_ag', 'bas_rd', 'bas_rg']
    P = poser(('corps', 'fut', 'tete', 'machoire'))
    g = {}
    a = m.anim('repos', 2.4, 'loop')
    P(a, [(0, g), (0.6, {'tete': (6, 18, 0), 'machoire': (16, 0, 0), 'fut': (-3, 0, 0)}), (1.2, g), (1.8, {'tete': (6, -18, 0), 'fut': (3, 0, 0)}), (2.4, g)], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.6, 0.5), (1.2, 0), (1.8, 0.5), (2.4, 0)])
    a = m.anim('marche', 0.8, 'loop')
    p1 = {'patte_ad': (26, 0, 0), 'patte_rg': (26, 0, 0), 'patte_ag': (-26, 0, 0), 'patte_rd': (-26, 0, 0), 'bas_ad': (-20, 0, 0), 'bas_rg': (-20, 0, 0), 'corps': (0, 4, 3)}
    p2 = {'patte_ag': (26, 0, 0), 'patte_rd': (26, 0, 0), 'patte_ad': (-26, 0, 0), 'patte_rg': (-26, 0, 0), 'bas_ag': (-20, 0, 0), 'bas_rd': (-20, 0, 0), 'corps': (0, -4, -3)}
    P(a, [(0, p1), (0.4, p2), (0.8, p1)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.2, 1), (0.4, 0), (0.6, 1), (0.8, 0)])
    tendu = {'arc_d': (0, -24, 0), 'arc_g': (0, 24, 0), 'patte_ad': (20, 0, 0), 'patte_ag': (20, 0, 0), 'bas_ad': (-34, 0, 0), 'bas_ag': (-34, 0, 0), 'tete': (14, 0, 0)}
    lache = {'arc_d': (0, 16, 0), 'arc_g': (0, -16, 0), 'fut': (-12, 0, 0), 'corps': (-8, 0, 0), 'machoire': (40, 0, 0)}
    a = m.anim('carreau', 1.8, 'once')
    P(a, [(0, g), (0.85, tendu), (1.0, lache, L), (1.25, {'arc_d': (0, -6, 0), 'arc_g': (0, 6, 0), 'fut': (-4, 0, 0)}), (1.8, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.85, -2), (1.0, -1), (1.8, 0)])
    a = m.anim('salve', 2.0, 'once')
    P(a, [(0, g), (0.9, M(tendu, {'fut': (-6, 0, 0)})), (1.1, lache, L), (1.25, tendu, L), (1.4, lache, L), (2.0, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.9, -2.5), (1.1, -1), (2.0, 0)])
    a = m.anim('ruade', 1.2, 'once')
    cabre = {'corps': (-26, 0, 0), 'patte_ad': (50, 0, 0), 'patte_ag': (50, 0, 0), 'bas_ad': (-60, 0, 0), 'bas_ag': (-60, 0, 0), 'machoire': (36, 0, 0), 'tete': (-10, 0, 0)}
    P(a, [(0, g), (0.35, cabre), (0.5, {'corps': (14, 0, 0), 'patte_ad': (-20, 0, 0), 'patte_ag': (-20, 0, 0)}, L), (0.8, {'corps': (8, 0, 0)}), (1.2, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.35, 4), (0.5, -2), (1.2, 0)])
    a = m.anim('degats', 0.45, 'once')
    c = {'corps': (-10, 8, 8), 'tete': (-20, -20, 10), 'fut': (6, -8, 0), 'machoire': (30, 0, 0)}
    P(a, [(0, g), (0.07, c, L), (0.45, g)], bones=ALL)
    a = m.anim('mort', 2.0, 'hold')
    plat = {'corps': (6, 0, 14), 'fut': (10, 30, 0), 'arc_d': (0, -40, -30), 'arc_g': (0, 10, 20), 'tete': (30, 20, 16), 'machoire': (44, 0, 0),
            'patte_ad': (-60, 0, -40), 'patte_ag': (-50, 0, 40), 'patte_rd': (60, 0, -40), 'patte_rg': (50, 0, 40), 'trait': (20, 40, 0)}
    P(a, [(0, g), (0.3, {'corps': (-20, 0, 0), 'machoire': (40, 0, 0)}), (1.0, plat, L), (2.0, plat)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.3, 3), (1.0, -7), (2.0, -7.5)])
