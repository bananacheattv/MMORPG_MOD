#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cuvard : abomination recousue qui porte sur le dos la cuve dont elle est sortie ; un bras enorme, l'autre atrophie. Brute, champion du donjon.
Attaques : ecrasement (poing geant), vomi (jet d'acide et flaque), cuve (la cuve eclate en onde a sauter)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'cuvard', 'Cuvard', 'Cuvard'
ENTITY_CLASS = 'CuvardEntity'
VISIBLE_BOX = (2.6, 3.0, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.6, 2.2, 2.2
NOMS = ('Cuvard', 'Vat Horror')
SONS = {'pas': (3, 'Des pas lourds (Le Cuvard)', 'Vat Horror footsteps'), 'cri': (2, 'Le Cuvard gémit', 'Vat Horror groans'), 'mort': (1, "Le Cuvard s'effondre", 'Vat Horror collapses'), 'ambiance': (2, 'Le Cuvard grogne', 'Vat Horror grumbles'), 'gronde': (2, 'Le Cuvard gronde', 'The Vat Horror growls'), 'ecrase': (1, 'Un poing écrase le sol', 'A fist slams down'), 'vomi': (1, "Le Cuvard vomit de l'acide", 'The Vat Horror spews acid'), 'flaque': (1, "L'acide grésille", 'Acid sizzles'), 'cuve': (1, 'La cuve bouillonne', 'The vat boils'), 'eclat': (1, 'La cuve éclate', 'The vat bursts')}
FRAPPES = {'ecrasement': 0.8, 'vomi': 0.7, 'cuve': 1.2}

def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 14, 1), 'racine')
    m.cube(co, 'bassin', (-7, 12, -4), (14, 6, 10), CUIR)
    m.cube(co, 'ventre', (-10, 17, -7), (20, 11, 14), CHAIR)
    m.cube(co, 'poitrine', (-12, 27, -7), (24, 10, 14), PALE)
    m.cube(co, 'couture_v', (-0.7, 18, -7.6), (1.5, 18, 1), CUIR)
    for i, y in enumerate((20, 25, 31)):
        m.cube(co, f'point{i}', (-3, y, -7.8), (6, 1, 1), CUIR, share='point')
    m.cube(co, 'sangle', (-12.3, 29, -7.5), (24.6, 2, 15), CUIR)
    cu = m.bone('cuve', (0, 30, 8), co)
    m.cube(cu, 'socle', (-9, 21, 7), (18, 3, 12), CUIVRE)
    m.cube(cu, 'verre', (-8, 24, 8), (16, 17, 10), ACIDE)
    m.cube(cu, 'cercle_b', (-8.5, 29, 7.5), (17, 2, 11), LAITON)
    m.cube(cu, 'cercle_h', (-9, 41, 7), (18, 3, 12), CUIVRE)
    m.cube(cu, 'valve', (-2, 44, 11), (4, 3, 4), LAITON)
    m.cube(cu, 'tuyau_d', (7, 38, 4), (3, 3, 5), CUIVRE, share='tuyau')
    m.cube(cu, 'tuyau_g', (-10, 38, 4), (3, 3, 5), CUIVRE, share='tuyau')
    te = m.bone('tete', (0, 36, -6), co)
    m.cube(te, 'crane', (-5, 33, -15), (10, 10, 9), PALE_T)
    m.cube(te, 'plaque', (-5.3, 41, -15.3), (6, 2.5, 8), CUIVRE)
    m.cube(te, 'oeil_d', (1, 38, -15.6), (3, 3, 1), YEUX)
    m.cube(te, 'oeil_g', (-4, 37.5, -15.6), (2, 2, 1), YEUX)
    mc = m.bone('machoire', (0, 36, -8), te)
    m.cube(mc, 'menton', (-5.5, 31, -16), (11, 4, 9), CHAIR)
    for i, x in enumerate((-4, -1, 2)):
        m.cube(mc, f'dent{i}', (x, 35, -16), (2, 2.5, 1), IVOIRE, share='dent')
    # bras droit enorme (+x), bras gauche maigre
    br = m.bone('bras_d', (14, 34, 0), co)
    m.cube(br, 'epaule_d', (11, 29, -5), (9, 9, 10), PALE_T)
    m.cube(br, 'haut_d', (13, 20, -3.5), (7, 10, 7), CHAIR)
    av = m.bone('avant_d', (16.5, 21, 0), br)
    m.cube(av, 'avant_bras_d', (11.5, 9, -5.5), (11, 13, 11), PALE)
    m.cube(av, 'bracelet_d', (11, 17, -6), (12, 3, 12), CUIVRE)
    m.cube(av, 'poing_d', (11, 1, -6), (12, 9, 12), CHAIR)
    for i, x in enumerate((12, 16, 20)):
        m.cube(av, f'doigt{i}', (x, 1, -7.5), (2.5, 4, 2), PALE_T, share='doigt')
    br = m.bone('bras_g', (-13, 33, 0), co)
    m.cube(br, 'haut_g', (-17, 23, -2.5), (5, 11, 5), PALE)
    av = m.bone('avant_g', (-14.5, 23, 0), br)
    m.cube(av, 'avant_bras_g', (-16.5, 13, -2), (4, 11, 4), CHAIR)
    m.cube(av, 'main_g', (-17, 9, -3), (5, 5, 5), PALE_T)
    for side, sx in (('d', 1), ('g', -1)):
        j = m.bone(f'jambe_{side}', (5.5 * sx, 13, 1), 'racine')
        m.cube(j, f'cuisse_{side}', (5.5 * sx - 3.5, 6, -2.5), (7, 8, 7), CHAIR, share='cuisse')
        b = m.bone(f'mollet_{side}', (5.5 * sx, 6, 1), j)
        m.cube(b, f'mollet_{side}', (5.5 * sx - 3, 2, -2), (6, 5, 6), PALE, share='mollet')
        m.cube(b, f'pied_{side}', (5.5 * sx - 4, 0, -5), (8, 3, 10), PALE_T, share='pied')
    return m


COLORS = {'racine': 0, 'corps': 1, 'tete': 2, 'machoire': 3, 'cuve': 4}


def animations(m):
    M = ek.M
    L = 'linear'
    ALL = ['corps', 'tete', 'machoire', 'cuve', 'bras_d', 'bras_g', 'avant_d', 'avant_g', 'jambe_d', 'jambe_g', 'mollet_d', 'mollet_g']
    P = poser(('corps', 'tete', 'machoire'))
    g = {'corps': (8, 0, 0), 'tete': (-6, 0, 0), 'bras_d': (4, 0, 8), 'bras_g': (6, 0, -12), 'avant_d': (14, 0, 0), 'avant_g': (24, 0, 0)}

    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, g), (0.75, M(g, {'corps': (4, 0, 0), 'tete': (6, 10, 6), 'machoire': (16, 0, 0), 'avant_g': (30, 0, 0)})), (1.5, g),
          (2.25, M(g, {'corps': (4, 0, 0), 'tete': (0, -12, -8), 'machoire': (8, 0, 0)})), (3.0, g)], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.75, -0.8), (1.5, 0), (2.25, -0.8), (3.0, 0)])

    a = m.anim('marche', 1.4, 'loop')
    p1 = M(g, {'jambe_d': (28, 0, 0), 'jambe_g': (-28, 0, 0), 'mollet_g': (-20, 0, 0), 'bras_d': (-16, 0, 0), 'bras_g': (34, 0, 0), 'corps': (4, 6, 6)})
    p2 = M(g, {'jambe_g': (28, 0, 0), 'jambe_d': (-28, 0, 0), 'mollet_d': (-20, 0, 0), 'bras_d': (22, 0, 0), 'bras_g': (-30, 0, 0), 'corps': (4, -6, -6)})
    P(a, [(0, p1), (0.7, p2), (1.4, p1)], bones=ALL)
    hauteur(P, a, 'corps', [(0, -1), (0.35, 1.4), (0.7, -1), (1.05, 1.4), (1.4, -1)])

    a = m.anim('ecrasement', 1.7, 'once')
    leve = S(g, {'corps': (-20, 16, 0), 'bras_d': (165, 0, 16), 'avant_d': (36, 0, 0), 'bras_g': (-20, 0, -30), 'machoire': (36, 0, 0)})
    frappe = S(g, {'corps': (36, -10, 0), 'bras_d': (60, 0, -6), 'avant_d': (4, 0, 0), 'bras_g': (30, 0, -20), 'machoire': (20, 0, 0), 'jambe_g': (20, 0, 0), 'jambe_d': (-14, 0, 0)})
    P(a, [(0, g), (0.55, leve), (0.68, M(leve, {'corps': (-4, 0, 0)})), (0.8, frappe, L), (1.2, frappe), (1.7, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.55, 2), (0.8, -4), (1.2, -3), (1.7, 0)])

    a = m.anim('vomi', 1.6, 'once')
    gorge = S(g, {'corps': (-18, 0, 0), 'tete': (-24, 0, 0), 'machoire': (8, 0, 0), 'bras_d': (-20, 0, 20), 'bras_g': (-20, 0, -30)})
    jet = S(g, {'corps': (26, 0, 0), 'tete': (-10, 0, 0), 'machoire': (56, 0, 0), 'bras_d': (30, 0, 16), 'bras_g': (30, 0, -20)})
    P(a, [(0, g), (0.5, gorge), (0.7, jet, L), (0.85, M(jet, {'tete': (0, 14, 0)})), (1.0, M(jet, {'tete': (0, -14, 0)})), (1.2, jet), (1.6, g)], bones=ALL)

    a = m.anim('cuve', 2.2, 'once')
    charge = S(g, {'corps': (20, 0, 0), 'tete': (14, 0, 0), 'bras_d': (30, 0, 30), 'bras_g': (30, 0, -40)})
    eclate = S(g, {'corps': (-18, 0, 0), 'tete': (-20, 0, 0), 'machoire': (55, 0, 0), 'bras_d': (-10, 0, 70), 'bras_g': (-10, 0, -80)})
    P(a, [(0, g), (0.3, charge)] + [(0.4 + 0.1 * i, M(charge, {'corps': (0, 0, 4 * (-1) ** i)}), L) for i in range(7)] + [(1.2, eclate, L), (1.6, eclate), (2.2, g)], bones=ALL)
    P(a, [(0, {'cuve': (1, 1, 1)}), (1.1, {'cuve': (1.22, 1.14, 1.22)}), (1.2, {'cuve': (0.92, 0.95, 0.92)}, L), (1.5, {'cuve': (1, 1, 1)}), (2.2, {'cuve': (1, 1, 1)})], 'scale', bones=['cuve'])

    a = m.anim('degats', 0.5, 'once')
    c = M(g, {'corps': (-14, 8, 6), 'tete': (-20, -16, 10), 'machoire': (26, 0, 0)})
    P(a, [(0, g), (0.08, c, L), (0.24, M(c, {'corps': (6, -6, -4)})), (0.5, g)], bones=ALL)

    a = m.anim('mort', 2.6, 'hold')
    genoux = S(g, {'corps': (-10, 0, 0), 'tete': (-30, 0, 0), 'machoire': (50, 0, 0), 'jambe_d': (20, 0, 8), 'jambe_g': (20, 0, -8), 'mollet_d': (-90, 0, 0), 'mollet_g': (-90, 0, 0)})
    sol = S(genoux, {'corps': (70, 0, 10), 'tete': (30, 20, 20), 'bras_d': (80, 0, 40), 'bras_g': (80, 0, -40), 'avant_d': (0, 0, 0), 'avant_g': (0, 0, 0)})
    P(a, [(0, g), (0.4, genoux), (1.0, genoux), (1.5, sol, L), (2.6, sol)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.4, -5), (1.0, -5), (1.5, -9), (2.6, -9.5)])
