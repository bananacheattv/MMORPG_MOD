# -*- coding: utf-8 -*-
"""Lionjade : lion gardien de jade descendu de son socle : poitrail massif, criniere en boucles, perle d'or sous la patte,
collier vermillon. Attaques : morsure, rugissement (onde de jade), bond ecrasant."""
import entity_kit as ek
from style import JADE, JADE_S, PALE, OR, ROUGE, NOIR, BLANC, YEUX_OR, poser, S, hauteur

KEY, TITLE, CLS = 'lionjade', 'Lionjade', 'Lionjade'
ENTITY_CLASS = 'LionjadeEntity'
VISIBLE_BOX = (2.2, 2.0, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 3.4, 2.4, 2.4
NOMS = ('Lionjade', 'Jade Guardian Lion')
SONS = {
    'pas': (4, 'Des pattes de pierre frappent le sol', 'Stone paws hit the ground'),
    'gronde': (2, 'Le Lionjade gronde', 'The Jade Lion growls'),
    'morsure': (1, 'La gueule de jade claque', 'Jade jaws snap'),
    'rugit': (1, 'Le Lionjade rugit', 'The Jade Lion roars'),
    'bond': (1, 'Le Lionjade bondit', 'The Jade Lion leaps'),
    'choc': (1, 'La pierre s’écrase', 'Stone crashes down'),
    'cri': (2, 'Le jade se fêle', 'Jade cracks'),
    'mort': (1, 'La statue se brise', 'The statue shatters'),
    'ambiance': (2, 'Un grondement de pierre', 'A stony rumble'),
}
FRAPPES = {'morsure': 0.6, 'rugissement': 0.95, 'bond': 0.6}


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 13, 2), 'racine')
    m.cube(co, 'poitrail', (-8, 9, -8), (16, 14, 11), JADE)
    m.cube(co, 'ventre', (-6, 10, 3), (12, 10, 10), JADE)
    m.cube(co, 'jabot', (-5, 10, -9), (10, 9, 1), PALE)
    m.cube(co, 'collier', (-8.5, 20, -8.5), (17, 2.5, 10), ROUGE)
    m.cube(co, 'grelot', (-2, 17, -10.5), (4, 4, 3), OR)
    for i, z in enumerate((-2, 3, 8)):
        m.cube(co, f'dos{i}', (-2, 23 - 3 * (i > 0), z), (4, 2, 3), OR, share='dos')
    te = m.bone('tete', (0, 21, -7), co)
    m.cube(te, 'crane', (-6, 20, -17), (12, 11, 10), JADE)
    m.cube(te, 'museau', (-4.5, 21, -21), (9, 5, 4), PALE)
    m.cube(te, 'truffe', (-2, 25, -22), (4, 2, 2), NOIR)
    m.cube(te, 'front', (-6.5, 29, -18), (13, 2.5, 4), JADE_S)
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'oeil_{side}', (3 * sx - 1.5, 26.5, -17.6), (3, 2.5, 1), YEUX_OR, share='oeil')
        m.cube(te, f'oreille_{side}', (6 * sx - 1.5, 30, -12), (3, 4, 2), JADE, share='oreille')
        m.cube(te, f'croc_{side}', (3 * sx - 0.5, 19, -20.5), (1, 2.5, 1), BLANC, share='croc')
    mc = m.bone('machoire', (0, 21, -9), te)
    m.cube(mc, 'menton', (-4.5, 17.5, -20), (9, 2.5, 11), JADE_S)
    m.cube(mc, 'langue', (-2, 19.8, -18), (4, 0.6, 7), ROUGE)
    cr = m.bone('criniere', (0, 25, -7), te)
    for i, (x, y) in enumerate(((-9, 28), (-10, 23), (-9, 18), (5, 28), (6, 23), (5, 18), (-5, 31), (1, 31))):
        m.cube(cr, f'boucle{i}', (x, y, -11 + (i % 2)), (4, 4.5, 5), JADE_S, share='boucle')
        m.cube(cr, f'spire{i}', (x + 1, y + 1, -12 + (i % 2)), (2, 2, 1), OR, share='spire')
    for nom, x, z in (('patte_ad', 6, -6), ('patte_ag', -6, -6), ('patte_rd', 5.5, 10), ('patte_rg', -5.5, 10)):
        h = m.bone(nom, (x, 13, z), 'racine')
        m.cube(h, f'cuisse_{nom}', (x - 3, 6, z - 3), (6, 8, 6), JADE, share='cuisse')
        b = m.bone(f'bas_{nom[6:]}', (x, 6, z), h)
        m.cube(b, f'canon_{nom}', (x - 2.5, 2, z - 2.5), (5, 5, 5), JADE_S, share='canon')
        m.cube(b, f'pied_{nom}', (x - 3, 0, z - 4.5), (6, 3, 7), PALE, share='pied')
    m.cube('bas_ad', 'perle', (3.5, 0, -15), (5, 5, 5), OR)
    qu = m.bone('queue', (0, 18, 12), co)
    m.cube(qu, 'queue_base', (-1.5, 17, 12), (3, 3, 7), JADE)
    qu2 = m.bone('queue_bout', (0, 19, 19), qu)
    m.cube(qu2, 'toupet', (-3.5, 17, 18), (7, 9, 5), JADE_S)
    m.cube(qu2, 'flamme', (-2, 26, 19), (4, 3, 3), OR)
    return m


COLORS = {'racine': 0, 'corps': 1, 'tete': 2, 'criniere': 3, 'machoire': 4, 'queue': 5}


def animations(m):
    M = ek.M
    L = 'linear'
    ALL = ['corps', 'tete', 'machoire', 'queue', 'queue_bout', 'patte_ad', 'patte_ag', 'patte_rd', 'patte_rg', 'bas_ad', 'bas_ag', 'bas_rd', 'bas_rg']
    P = poser(('corps', 'tete', 'machoire'))
    g = {'tete': (0, 0, 0), 'queue': (20, 0, 0), 'queue_bout': (20, 0, 0)}

    a = m.anim('repos', 3.2, 'loop')
    P(a, [(0, g), (0.8, M(g, {'corps': (-2, 0, 0), 'tete': (-4, 12, 0), 'machoire': (8, 0, 0), 'queue': (0, 20, 0)})), (1.6, g),
          (2.4, M(g, {'corps': (-2, 0, 0), 'tete': (-4, -12, 0), 'queue': (0, -20, 0), 'queue_bout': (0, -14, 0)})), (3.2, g)], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.8, 0.6), (1.6, 0), (2.4, 0.6), (3.2, 0)])

    a = m.anim('marche', 1.2, 'loop')
    p1 = M(g, {'patte_ad': (28, 0, 0), 'patte_rg': (28, 0, 0), 'patte_ag': (-28, 0, 0), 'patte_rd': (-28, 0, 0), 'bas_ag': (-30, 0, 0),
               'bas_rd': (-30, 0, 0), 'corps': (2, 4, 0), 'queue': (0, 24, 0)})
    p2 = M(g, {'patte_ag': (28, 0, 0), 'patte_rd': (28, 0, 0), 'patte_ad': (-28, 0, 0), 'patte_rg': (-28, 0, 0), 'bas_ad': (-30, 0, 0),
               'bas_rg': (-30, 0, 0), 'corps': (2, -4, 0), 'queue': (0, -24, 0)})
    P(a, [(0, p1), (0.6, p2), (1.2, p1)], bones=ALL)
    hauteur(P, a, 'corps', [(0, -0.4), (0.3, 1), (0.6, -0.4), (0.9, 1), (1.2, -0.4)])

    a = m.anim('morsure', 1.2, 'once')
    arme = S(g, {'corps': (-10, 0, 0), 'tete': (-30, 0, 0), 'machoire': (46, 0, 0), 'patte_ad': (-14, 0, 0), 'patte_ag': (-14, 0, 0)})
    happe = S(g, {'corps': (14, 0, 0), 'tete': (20, 0, 0), 'machoire': (0, 0, 0), 'patte_rd': (-22, 0, 0), 'patte_rg': (-22, 0, 0)})
    P(a, [(0, g), (0.45, arme), (0.6, happe, L), (0.85, M(happe, {'tete': (0, 14, 8)})), (1.2, g)], bones=ALL)

    a = m.anim('rugissement', 1.9, 'once')
    inspire = S(g, {'corps': (10, 0, 0), 'tete': (30, 0, 0), 'machoire': (6, 0, 0), 'queue': (-10, 0, 0)})
    rugit = S(g, {'corps': (-20, 0, 0), 'tete': (-26, 0, 0), 'machoire': (55, 0, 0), 'queue': (46, 0, 0), 'patte_rd': (24, 0, 0), 'patte_rg': (24, 0, 0),
                  'bas_rd': (-30, 0, 0), 'bas_rg': (-30, 0, 0)})
    P(a, [(0, g), (0.7, inspire), (0.95, rugit, L), (1.1, M(rugit, {'tete': (0, 6, 4)})), (1.25, M(rugit, {'tete': (0, -6, -4)})), (1.45, rugit), (1.9, g)], bones=ALL)

    a = m.anim('bond', 1.5, 'once')
    ramasse = S(g, {'corps': (14, 0, 0), 'tete': (-10, 0, 0), 'patte_ad': (30, 0, 0), 'patte_ag': (30, 0, 0), 'bas_ad': (-60, 0, 0), 'bas_ag': (-60, 0, 0),
                    'patte_rd': (40, 0, 0), 'patte_rg': (40, 0, 0), 'bas_rd': (-70, 0, 0), 'bas_rg': (-70, 0, 0)})
    vol = S(g, {'corps': (-22, 0, 0), 'machoire': (40, 0, 0), 'patte_ad': (70, 0, 0), 'patte_ag': (70, 0, 0), 'patte_rd': (-50, 0, 0), 'patte_rg': (-50, 0, 0), 'queue': (40, 0, 0)})
    choc = S(g, {'corps': (16, 0, 0), 'tete': (14, 0, 0), 'patte_ad': (10, 0, 8), 'patte_ag': (10, 0, -8), 'machoire': (20, 0, 0)})
    P(a, [(0, g), (0.45, ramasse), (0.62, vol, L), (1.0, vol), (1.1, choc, L), (1.5, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.45, -4), (0.7, 2), (1.1, -3), (1.5, 0)])

    a = m.anim('degats', 0.5, 'once')
    c = M(g, {'corps': (-12, 6, 4), 'tete': (-18, -14, 8), 'machoire': (24, 0, 0)})
    P(a, [(0, g), (0.07, c, L), (0.24, M(c, {'corps': (6, -4, -2)})), (0.5, g)], bones=ALL)

    a = m.anim('mort', 2.4, 'hold')
    fige = S(g, {'corps': (-14, 0, 0), 'tete': (-30, 0, 0), 'machoire': (50, 0, 0)})
    tombe = S(g, {'corps': (6, 0, 22), 'tete': (30, 20, 18), 'machoire': (20, 0, 0), 'patte_ad': (50, 0, 20), 'patte_ag': (60, 0, -30),
                  'patte_rd': (-50, 0, 20), 'patte_rg': (-60, 0, -30), 'queue': (-20, 30, 0)})
    P(a, [(0, g), (0.5, fige), (1.0, fige), (1.5, tombe, L), (2.4, tombe)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (1.0, 1), (1.5, -8), (2.4, -8.5)])
