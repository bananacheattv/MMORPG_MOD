# -*- coding: utf-8 -*-
"""Cumulon : nuage d'orage vivant. Attaques : pluie (flaque), foudre (frappe annoncee), rafale (onde)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'cumulon', 'Cumulon', 'Cumulon'
ENTITY_CLASS = 'CumulonEntity'
VISIBLE_BOX = (3.0, 2.8, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.3, 1.8, 1.8
NOMS = ('Cumulon', 'Stormcloud')
SONS = {'pas': (3, 'Une brise passe', 'A breeze passes'), 'voix': (2, 'Le nuage gronde', 'The cloud rumbles'), 'pluie': (1, "Une averse s'abat", 'A downpour falls'), 'foudre': (1, 'La foudre tombe', 'Lightning strikes'), 'rafale': (1, 'Une rafale souffle', 'A gale blows'), 'eclat': (1, 'Un coup de tonnerre', 'A thunderclap'), 'cri': (2, 'Le nuage crépite', 'The cloud crackles'), 'mort': (1, "L'orage se dissipe", 'The storm clears'), 'ambiance': (2, 'Un tonnerre lointain', 'Distant thunder')}
FRAPPES = {'pluie': 0.7, 'foudre': 0.65, 'rafale': 0.75}
L = 'linear'


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 16, 0), 'racine')
    m.cube(co, 'masse', (-8, 11, -6), (16, 11, 12), NUAGE)
    m.cube(co, 'dessus', (-5, 22, -4), (10, 4, 9), BLANC)
    m.cube(co, 'devant', (-6, 9, -7), (12, 4, 4), NUAGE)
    m.cube(co, 'arriere', (-5, 14, 6), (10, 8, 3), NUAGE)
    for side, sx in (('d', 1), ('g', -1)):
        x = lambda x0, w: x0 if sx > 0 else -x0 - w
        b = m.bone(f'bosse_{side}', (8 * sx, 17, 0), co)
        m.cube(b, f'flanc_{side}', (x(7, 5), 13, -5), (5, 8, 9), NUAGE, share='flanc')
        m.cube(b, f'boule_{side}', (x(5, 6), 20, -5), (6, 5, 7), BLANC, share='boule')
        m.cube(co, f'oeil_{side}', (x(2, 4), 17, -6.6), (4, 3, 1), YEUX, share='oeil')
        m.cube(co, f'sourcil_{side}', (x(1.5, 5), 20, -7), (5, 2, 1), NUIT, share='sourcil')
        br = m.bone(f'bras_{side}', (11 * sx, 14, -2), co)
        m.cube(br, f'poing_{side}', (x(11, 6), 8, -5), (6, 6, 6), NUAGE, share='poing')
        m.cube(br, f'etin_{side}', (x(13, 2), 5, -3), (2, 3, 2), FOUDRE, share='etin')
    bo = m.bone('bouche', (0, 14, -6), co)
    m.cube(bo, 'gueule', (-3, 12.5, -7.4), (6, 2, 1), FOUDRE)
    ec = m.bone('eclairs', (0, 10, 0), co)
    for k, (x0, z0) in enumerate(((-6, -2), (3, 1), (-1, -4))):
        m.cube(ec, f'z{k}a', (x0, 6, z0), (2, 4, 2), FOUDRE, share='za')
        m.cube(ec, f'z{k}b', (x0 + 1, 4, z0), (3, 2, 2), FOUDRE, share='zb')
        m.cube(ec, f'z{k}c', (x0 + 3, 0, z0), (1, 4, 1), FOUDRE, share='zc')
    cu = m.bone('couronne', (0, 27, 0), co)
    for k, (x0, z0, h) in enumerate(((-6, -1, 2), (-1, -5, 3), (4, -1, 2), (-1, 3, 2))):
        m.cube(cu, f'pic{k}', (x0, 27, z0), (2, h, 2), OR, share=f'pic{h}')
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2}


def animations(m):
    M = ek.M
    ALL = ['corps', 'bosse_d', 'bosse_g', 'bras_d', 'bras_g', 'bouche']
    P = poser(('corps',))
    g = {'corps': (0, 0, 0), 'bras_d': (0, 0, 8), 'bras_g': (0, 0, -8)}

    def tourne(a, dur, deg):
        P(a, [(0, {'couronne': (0, 0, 0)}), (dur / 2, {'couronne': (0, deg / 2, 0)}), (dur, {'couronne': (0, deg, 0)})], bones=['couronne'])

    def zig(a, dur, pas=0.15):
        n = int(dur / pas) + 1
        P(a, [(min(dur, i * pas), {'eclairs': (0, (i * 130) % 360, 0)}) for i in range(n)], bones=['eclairs'])
    a = m.anim('repos', 2.4, 'loop')
    P(a, [(0, g), (0.6, M(g, {'bosse_d': (0, 0, 8), 'bosse_g': (0, 0, 6), 'bras_d': (16, 0, 6), 'corps': (3, 6, 0)})), (1.2, M(g, {'bosse_d': (0, 0, -4), 'bosse_g': (0, 0, -6)})),
          (1.8, M(g, {'bosse_g': (0, 0, -8), 'bras_g': (16, 0, -6), 'corps': (3, -6, 0)})), (2.4, g)], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, -1), (1.2, 1.5), (2.4, -1)])
    tourne(a, 2.4, 360)
    zig(a, 2.4, 0.3)
    a = m.anim('vol', 1.0, 'loop')
    v = S(g, {'corps': (16, 0, 0), 'bras_d': (-36, 0, 18), 'bras_g': (-36, 0, -18)})
    P(a, [(0, M(v, {'bosse_d': (0, 0, 8), 'bosse_g': (0, 0, -8)})), (0.5, M(v, {'bosse_d': (0, 0, -6), 'bosse_g': (0, 0, 6), 'corps': (4, 0, 0)})), (1.0, M(v, {'bosse_d': (0, 0, 8), 'bosse_g': (0, 0, -8)}))], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, -0.8), (0.5, 1), (1.0, -0.8)])
    tourne(a, 1.0, 360)
    zig(a, 1.0, 0.2)
    a = m.anim('pluie', 1.8, 'once')
    enfle = S(g, {'corps': (-22, 0, 0), 'bosse_d': (0, 0, 24), 'bosse_g': (0, 0, -24), 'bras_d': (120, 0, 40), 'bras_g': (120, 0, -40)})
    verse = S(g, {'corps': (24, 0, 0), 'bosse_d': (0, 0, -16), 'bosse_g': (0, 0, 16), 'bras_d': (50, 0, -10), 'bras_g': (50, 0, 10)})
    P(a, [(0, g), (0.55, enfle), (0.72, verse, L), (1.3, verse), (1.8, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.55, 3), (0.72, -2), (1.8, 0)])
    tourne(a, 1.8, 540)
    zig(a, 1.8, 0.1)
    a = m.anim('foudre', 1.7, 'once')
    leve = S(g, {'corps': (-14, 0, 0), 'bras_d': (170, 0, 20), 'bras_g': (30, 0, -40), 'bosse_d': (0, 0, 18)})
    abat = S(g, {'corps': (30, 0, 0), 'bras_d': (60, 0, -10), 'bras_g': (60, 0, 10), 'bouche': (20, 0, 0)})
    P(a, [(0, g), (0.5, leve), (0.66, abat, L), (1.2, abat), (1.7, g)], bones=ALL)
    tourne(a, 1.7, 720)
    zig(a, 1.7, 0.1)
    a = m.anim('rafale', 1.8, 'once')
    inspire = S(g, {'corps': (-30, 0, 0), 'bosse_d': (0, 0, 30), 'bosse_g': (0, 0, -30), 'bras_d': (-30, 0, 60), 'bras_g': (-30, 0, -60)})
    souffle = S(g, {'corps': (22, 0, 0), 'bosse_d': (0, -20, -12), 'bosse_g': (0, 20, 12), 'bras_d': (90, 0, 30), 'bras_g': (90, 0, -30)})
    P(a, [(0, g), (0.6, inspire), (0.76, souffle, L), (1.3, M(souffle, {'corps': (4, 0, 0)})), (1.8, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.6, 2), (0.76, -1), (1.8, 0)])
    tourne(a, 1.8, 720)
    zig(a, 1.8, 0.15)
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, g), (0.08, M(g, {'corps': (-24, 14, 14), 'bosse_d': (0, 0, -20), 'bosse_g': (0, 0, 20), 'bras_d': (0, 0, 40), 'bras_g': (0, 0, -40)}), L), (0.45, g)], bones=ALL)
    a = m.anim('mort', 2.0, 'hold')
    eclate = S(g, {'corps': (-20, 0, 0), 'bosse_d': (0, 0, 40), 'bosse_g': (0, 0, -40), 'bras_d': (40, 0, 100), 'bras_g': (40, 0, -100)})
    mou = S(g, {'corps': (20, 30, 12), 'bosse_d': (0, 0, -50), 'bosse_g': (0, 0, 50), 'bras_d': (20, 0, -10), 'bras_g': (20, 0, 10)})
    P(a, [(0, g), (0.45, eclate), (1.3, mou, L), (2.0, mou)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.45, 4), (1.3, -8), (2.0, -9)])
    P(a, [(0, {'eclairs': (1, 1, 1)}), (0.5, {'eclairs': (1.4, 1.6, 1.4)}), (1.0, {'eclairs': (0, 0, 0)}), (2.0, {'eclairs': (0, 0, 0)})], 'scale', bones=['eclairs'])
