# -*- coding: utf-8 -*-
"""Encrelin : elementaire d'encre qui glisse. Attaques : gifle, crachat (flaque qui ralentit), deferlante (onde a sauter)."""
import math
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'encrelin', 'Encrelin', 'Encrelin'
ENTITY_CLASS = 'EncrelinEntity'
VISIBLE_BOX = (2.2, 2.4, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.6, 2.0, 2.0
NOMS = ('Encrelin', 'Inkling')
SONS = {'pas': (3, "L'encre clapote", 'Ink squelches'), 'voix': (2, "L'Encrelin murmure", 'The Inkling whispers'), 'gifle': (1, "Une gifle d'encre claque", 'Ink slaps'), 'crachat': (1, "De l'encre est crachée", 'Ink is spat'), 'deferlante': (1, "L'encre déferle", 'Ink surges'), 'eclat': (1, "Une tache s'écrase", 'A blot splatters'), 'cri': (2, "L'Encrelin crie", 'The Inkling cries'), 'mort': (1, "L'Encrelin se défait", 'The Inkling falls apart'), 'ambiance': (2, 'Des pages bruissent', 'Pages rustle')}
FRAPPES = {'gifle': 0.5, 'crachat': 0.6, 'deferlante': 0.75}
L = 'linear'


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    ba = m.bone('base', (0, 0, 0), 'racine')
    m.cube(ba, 'flaque', (-10, 0, -10), (20, 1, 20), ENCRE)
    m.cube(ba, 'bourrelet', (-7, 1, -7), (14, 3, 14), ENCRE)
    for i, (x, z, s) in enumerate(((9, -3, 3), (-11, 4, 2), (4, 9, 4), (-8, -10, 3))):
        m.cube(ba, f'goutte{i}', (x, 1, z), (s, s - 1, s), TACHES)
    co = m.bone('corps', (0, 4, 0), 'racine')
    m.cube(co, 'bas', (-5, 4, -4), (10, 7, 9), ENCRE)
    m.cube(co, 'torse', (-7, 11, -5), (14, 9, 10), TACHES)
    m.cube(co, 'coeur', (-2, 13, -5.6), (4, 4, 1), LUEUR)
    te = m.bone('tete', (0, 20, 0), co)
    m.cube(te, 'crane', (-5, 20, -5), (10, 9, 9), ENCRE)
    m.cube(te, 'meche', (-3, 29, -3), (5, 3, 5), ENCRE)
    m.cube(te, 'meche2', (-1, 32, -1), (2, 3, 2), TACHES)
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'oeil_{side}', (2.5 * sx - 1.5, 24, -5.6), (3, 3, 1), YEUX, share='oeil')
    mc = m.bone('bouche', (0, 22, -4), te)
    m.cube(mc, 'levre', (-3, 19.5, -6), (6, 2, 3), TACHES)
    pl = m.bone('plume', (3, 28, 2), te)
    m.cube(pl, 'tige', (3, 28, 2), (1, 9, 1), OR)
    m.cube(pl, 'barbe', (3.2, 32, 0), (1, 10, 6), PLUME)
    for side, sx in (('d', 1), ('g', -1)):
        br = m.bone(f'bras_{side}', (8 * sx, 18, 0), co)
        m.cube(br, f'haut_{side}', (8.5 * sx - 2, 11, -2), (4, 8, 4), ENCRE, share='haut')
        av = m.bone(f'avant_{side}', (8.5 * sx, 11.5, 0), br)
        m.cube(av, f'av_{side}', (9 * sx - 2.5, 4, -2.5), (5, 8, 5), TACHES, share='av')
        m.cube(av, f'poing_{side}', (9 * sx - 3.5, 0.5, -3.5), (7, 5, 7), ENCRE, share='poing')
    return m


COLORS = {"racine": 0, "base": 1, "corps": 2, "tete": 3, "bouche": 4}


def animations(m):
    M = ek.M
    ALL = ['base', 'corps', 'tete', 'bouche', 'plume', 'bras_d', 'bras_g', 'avant_d', 'avant_g']
    P = poser(('corps', 'tete'))
    g = {'corps': (6, 0, 0), 'bras_d': (8, 0, 12), 'bras_g': (8, 0, -12), 'avant_d': (26, 0, 0), 'avant_g': (26, 0, 0)}

    def vol(a, keys):
        P(a, [(t, {'corps': (x, y, x)}) for t, y, x in keys], 'scale', bones=['corps'])
    a = m.anim('repos', 2.4, 'loop')
    P(a, [(0, g), (0.6, M(g, {'corps': (4, 0, 6), 'tete': (0, 14, -8), 'plume': (0, 0, 12)})), (1.2, g),
          (1.8, M(g, {'corps': (4, 0, -6), 'tete': (0, -14, 8), 'plume': (0, 0, -12), 'bouche': (14, 0, 0)})), (2.4, g)], 'rotation', 'catmullrom', bones=ALL)
    vol(a, [(0, 1, 1), (0.6, 0.93, 1.06), (1.2, 1, 1), (1.8, 1.06, 0.96), (2.4, 1, 1)])
    a = m.anim('marche', 0.9, 'loop')
    p1 = M(g, {'corps': (10, 8, 8), 'bras_d': (30, 0, 0), 'bras_g': (-30, 0, 0), 'plume': (-20, 0, 10)})
    p2 = M(g, {'corps': (10, -8, -8), 'bras_g': (30, 0, 0), 'bras_d': (-30, 0, 0), 'plume': (-20, 0, -10)})
    P(a, [(0, p1), (0.45, p2), (0.9, p1)], bones=ALL)
    vol(a, [(0, 1.08, 0.92), (0.22, 0.92, 1.08), (0.45, 1.08, 0.92), (0.67, 0.92, 1.08), (0.9, 1.08, 0.92)])
    a = m.anim('gifle', 1.2, 'once')
    arme = S(g, {'corps': (-8, 50, 0), 'bras_d': (-20, 0, 86), 'avant_d': (60, 0, 0), 'bouche': (20, 0, 0)})
    coup = S(g, {'corps': (24, -44, 0), 'bras_d': (86, -20, 20), 'avant_d': (6, 0, 0), 'bras_g': (-30, 0, -40)})
    P(a, [(0, g), (0.35, arme), (0.6, coup, L), (0.85, coup), (1.2, g)], bones=ALL)
    P(a, [(t, {'bras_d': (s, s2, s)}) for t, s, s2 in ((0, 1, 1), (0.35, 1.2, 1), (0.6, 1.5, 1.6), (0.85, 1.3, 1.3), (1.2, 1, 1))], 'scale', bones=['bras_d'])
    a = m.anim('crachat', 1.5, 'once')
    gonfle = S(g, {'corps': (-24, 0, 0), 'tete': (-24, 0, 0), 'bouche': (0, 0, 0), 'bras_d': (-30, 0, 40), 'bras_g': (-30, 0, -40)})
    crache = S(g, {'corps': (28, 0, 0), 'tete': (-10, 0, 0), 'bouche': (44, 0, 0), 'bras_d': (-50, 0, 20), 'bras_g': (-50, 0, -20)})
    P(a, [(0, g), (0.7, gonfle), (0.9, crache, L), (1.15, crache), (1.5, g)], bones=ALL)
    vol(a, [(0, 1, 1), (0.7, 1.15, 1.2), (0.9, 0.9, 0.85), (1.5, 1, 1)])
    a = m.anim('deferlante', 2.0, 'once')
    haut = S(g, {'corps': (-16, 0, 0), 'bras_d': (168, 0, 22), 'bras_g': (168, 0, -22), 'avant_d': (10, 0, 0), 'avant_g': (10, 0, 0), 'bouche': (36, 0, 0)})
    bas = S(g, {'corps': (40, 0, 0), 'bras_d': (50, 0, 30), 'bras_g': (50, 0, -30), 'avant_d': (0, 0, 0), 'avant_g': (0, 0, 0)})
    P(a, [(0, g), (0.7, haut), (0.95, haut), (1.0, bas, L), (1.5, bas), (2.0, g)], bones=ALL)
    vol(a, [(0, 1, 1), (0.9, 1.35, 0.85), (1.0, 0.55, 1.45), (1.5, 0.6, 1.4), (2.0, 1, 1)])
    P(a, [(t, {'base': (s, 1, s)}) for t, s in ((0, 1), (0.9, 0.8), (1.05, 1.6), (2.0, 1))], 'scale', bones=['base'])
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, g), (0.08, M(g, {'corps': (-22, 10, 10), 'tete': (-14, -14, 10), 'bras_g': (20, 0, -34), 'bras_d': (20, 0, 34)}), L), (0.45, g)], bones=ALL)
    vol(a, [(0, 1, 1), (0.08, 0.82, 1.2), (0.45, 1, 1)])
    a = m.anim('mort', 2.2, 'hold')
    mou = S(g, {'corps': (20, 0, 10), 'tete': (30, 0, 22), 'bras_d': (0, 0, 60), 'bras_g': (0, 0, -60), 'plume': (-70, 0, 30)})
    P(a, [(0, g), (0.6, mou), (2.2, mou)], bones=ALL)
    vol(a, [(0, 1, 1), (0.6, 0.85, 1.15), (1.6, 0.14, 1.7), (2.2, 0.1, 1.75)])
    P(a, [(t, {'base': (s, 1, s)}) for t, s in ((0, 1), (0.6, 1), (1.6, 1.5), (2.2, 1.55))], 'scale', bones=['base'])
