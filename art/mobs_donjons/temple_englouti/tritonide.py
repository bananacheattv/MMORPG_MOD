# -*- coding: utf-8 -*-
"""Tritonide : homme-poisson gardien du temple, trident de bronze. Attaques : estoc, harpon (trident d'eau), maree (lame de fond)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'tritonide', 'Tritonide', 'Tritonide'
ENTITY_CLASS = 'TritonideEntity'
VISIBLE_BOX = (2.4, 2.6, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.6, 2.0, 2.0
NOMS = ('Tritonide', 'Tritonide')
SONS = {'pas': (3, 'Des pieds palmés claquent', 'Webbed feet slap'), 'gronde': (2, 'Le Tritonide gargouille', 'The Tritonide gurgles'),
        'estoc': (1, 'Un trident siffle', 'A trident stabs'), 'harpon': (1, "Un trait d'eau fuse", 'A water spear flies'),
        'maree': (1, 'Une lame de fond gronde', 'A surge roars'), 'eclat': (1, "De l'eau éclate", 'Water bursts'),
        'cri': (2, 'Le Tritonide croasse', 'The Tritonide croaks'), 'mort': (1, "Le Tritonide s'effondre", 'The Tritonide falls'),
        'ambiance': (2, 'Le Tritonide marmonne', 'The Tritonide mutters')}
FRAPPES = {'estoc': 0.45, 'harpon': 0.65, 'maree': 0.8}


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 14, 0), 'racine')
    m.cube(co, 'bassin', (-4, 13, -2.5), (8, 4, 5), ABYSSE)
    m.cube(co, 'ventre', (-4, 17, -3), (8, 5, 6), VENTRE)
    m.cube(co, 'torse', (-6, 22, -3.5), (12, 8, 8), PEAU)
    m.cube(co, 'ceinture', (-4.5, 15, -3), (9, 2, 6), BRONZE)
    m.cube(co, 'pagne', (-3, 9, -3.4), (6, 6, 1), CORAIL)
    m.cube(co, 'amulette', (-1.5, 24, -4), (3, 3, 0.5), LUEUR)
    m.cube(co, 'dorsale', (-0.5, 17, 4.5), (1, 14, 4), CORAIL)
    te = m.bone('tete', (0, 30, -1), co)
    m.cube(te, 'crane', (-4.5, 30, -5.5), (9, 8, 9), PEAU)
    m.cube(te, 'bouche', (-3.5, 30, -8), (7, 3, 3), VENTRE)
    m.cube(te, 'crete', (-0.5, 38, -4), (1, 6, 8), CORAIL)
    m.cube(te, 'diademe', (-5, 35.5, -6), (10, 1.5, 10), BRONZE)
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'oeil_{side}', (3 * sx - 1.5, 33, -6.5), (3, 3, 1), YEUX, share='oeil')
        m.cube(te, f'ouie_{side}', (6 * sx - 2, 31, -1), (4, 6, 0.5), CORAIL, share='ouie')
        m.cube(te, f'barbe_{side}', (2.5 * sx - 0.5, 26, -7.5), (1, 4, 1), TACHES, share='barbe')
    for side, sx in (('d', 1), ('g', -1)):
        br = m.bone(f'bras_{side}', (7.5 * sx, 28, 0), co)
        m.cube(br, f'ep_{side}', (7.5 * sx - 2.5, 27, -3), (5, 4, 6), NACRE, share='ep')
        m.cube(br, f'haut_{side}', (7.5 * sx - 1.5, 20, -1.5), (3, 8, 3), PEAU, share='haut')
        av = m.bone(f'avant_{side}', (7.5 * sx, 20.5, 0), br)
        m.cube(av, f'av_{side}', (7.5 * sx - 2, 13, -2), (4, 8, 4), TACHES, share='av')
        m.cube(av, f'aileron_{side}', (9.8 * sx - 0.5, 15, 0), (1, 6, 4), CORAIL, share='aileron')
        m.cube(av, f'main_{side}', (7.5 * sx - 2, 10, -2.5), (4, 3, 5), PEAU, share='main')
        j = m.bone(f'jambe_{side}', (2.5 * sx, 14, 0), 'racine')
        m.cube(j, f'cuisse_{side}', (2.5 * sx - 2, 7, -2), (4, 8, 4), PEAU, share='cuisse')
        b = m.bone(f'mollet_{side}', (2.5 * sx, 7.5, 0), j)
        m.cube(b, f'mol_{side}', (2.5 * sx - 1.5, 1, -1.5), (3, 7, 3), TACHES, share='mol')
        m.cube(b, f'palme_{side}', (2.5 * sx - 2.5, 0, -6), (5, 1, 8), CORAIL, share='palme')
    tr = m.bone('trident', (7.5, 11, 0), 'avant_d')
    m.cube(tr, 'manche', (7, 10.5, -14), (1, 1, 28), BRONZE)
    m.cube(tr, 'traverse', (4, 10.5, -15), (7, 1, 1), BRONZE)
    for i, x in enumerate((4, 7, 10)):
        m.cube(tr, f'dent{i}', (x, 10.5, -20), (1, 1, 5), LUEUR, share='dent')
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2}


def animations(m):
    M = ek.M
    L = 'linear'
    ALL = ['corps', 'tete', 'bras_d', 'bras_g', 'avant_d', 'avant_g', 'jambe_d', 'jambe_g', 'mollet_d', 'mollet_g']
    P = poser(('corps', 'tete'))
    g = {'corps': (8, 0, 0), 'tete': (-6, 0, 0), 'bras_d': (16, 0, 10), 'avant_d': (30, 0, 0), 'bras_g': (6, 0, -12), 'avant_g': (26, 0, 0),
         'jambe_d': (10, 0, 0), 'jambe_g': (10, 0, 0), 'mollet_d': (-18, 0, 0), 'mollet_g': (-18, 0, 0)}
    a = m.anim('repos', 2.6, 'loop')
    P(a, [(0, g), (0.65, M(g, {'corps': (4, 0, 0), 'tete': (0, 18, 6), 'bras_g': (8, 0, -4)})), (1.3, g),
          (1.95, M(g, {'corps': (4, 0, 0), 'tete': (0, -18, -6), 'bras_d': (6, 0, 4)})), (2.6, g)], 'rotation', 'catmullrom', bones=ALL)
    a = m.anim('marche', 1.0, 'loop')
    p1 = M(g, {'jambe_d': (32, 0, 0), 'jambe_g': (-32, 0, 0), 'mollet_g': (-34, 0, 0), 'bras_g': (32, 0, 0), 'corps': (6, 8, 0), 'tete': (0, -8, 0)})
    p2 = M(g, {'jambe_g': (32, 0, 0), 'jambe_d': (-32, 0, 0), 'mollet_d': (-34, 0, 0), 'bras_g': (-32, 0, 0), 'corps': (6, -8, 0), 'tete': (0, 8, 0)})
    P(a, [(0, p1), (0.5, p2), (1.0, p1)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.25, 1.4), (0.5, 0), (0.75, 1.4), (1.0, 0)])
    a = m.anim('estoc', 1.1, 'once')
    arme = S(g, {'corps': (-8, 38, 0), 'bras_d': (-36, 0, 20), 'avant_d': (96, 0, 0), 'bras_g': (64, 0, -24)})
    estoc = S(g, {'corps': (26, -24, 0), 'bras_d': (84, 0, 0), 'avant_d': (4, 0, 0), 'bras_g': (-30, 0, -36), 'jambe_d': (34, 0, 0), 'mollet_d': (-30, 0, 0), 'jambe_g': (-20, 0, 0)})
    P(a, [(0, g), (0.3, arme), (0.45, estoc, L), (0.75, estoc), (1.1, g)], bones=ALL)
    a = m.anim('harpon', 1.5, 'once')
    leve = S(g, {'corps': (-18, 30, 0), 'tete': (0, -24, 0), 'bras_d': (158, 0, 16), 'avant_d': (60, 0, 0), 'bras_g': (86, 0, -12), 'avant_g': (0, 0, 0)})
    jet = S(g, {'corps': (30, -30, 0), 'bras_d': (70, 0, 0), 'avant_d': (0, 0, 0), 'bras_g': (-30, 0, -34), 'jambe_d': (36, 0, 0), 'mollet_d': (-34, 0, 0), 'jambe_g': (-24, 0, 0)})
    P(a, [(0, g), (0.5, leve), (0.65, jet, L), (1.05, jet), (1.5, g)], bones=ALL)
    a = m.anim('maree', 1.9, 'once')
    haut = S(g, {'corps': (-20, 0, 0), 'tete': (-22, 0, 0), 'bras_d': (164, 0, 14), 'bras_g': (164, 0, -14), 'avant_d': (16, 0, 0), 'avant_g': (16, 0, 0)})
    sol = S(g, {'corps': (34, 0, 0), 'tete': (-20, 0, 0), 'bras_d': (46, 0, 8), 'bras_g': (46, 0, -8), 'avant_d': (0, 0, 0), 'avant_g': (0, 0, 0),
                'jambe_d': (48, 0, 0), 'jambe_g': (48, 0, 0), 'mollet_d': (-86, 0, 0), 'mollet_g': (-86, 0, 0)})
    P(a, [(0, g), (0.6, haut), (0.8, sol, L), (1.4, sol), (1.9, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.6, 1.5), (0.8, -4.5), (1.4, -4.5), (1.9, 0)])
    a = m.anim('degats', 0.45, 'once')
    c = M(g, {'corps': (-24, 12, 6), 'tete': (-18, -18, 12), 'bras_g': (30, 0, -28), 'bras_d': (20, 0, 20)})
    P(a, [(0, g), (0.07, c, L), (0.45, g)], bones=ALL)
    a = m.anim('mort', 2.2, 'hold')
    genoux = S(g, {'jambe_d': (30, 0, 0), 'jambe_g': (30, 0, 0), 'mollet_d': (-120, 0, 0), 'mollet_g': (-120, 0, 0), 'tete': (-24, 0, 18)})
    face = S(genoux, {'corps': (82, 0, 0), 'tete': (-36, 30, 24), 'bras_d': (118, 0, 30), 'bras_g': (118, 0, -30), 'avant_d': (0, 0, 0), 'avant_g': (0, 0, 0)})
    P(a, [(0, g), (0.65, genoux), (1.25, face, L), (2.2, face)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.65, -6.5), (1.25, -10), (2.2, -10)])
