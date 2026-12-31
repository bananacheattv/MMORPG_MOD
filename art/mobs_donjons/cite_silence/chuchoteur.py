# -*- coding: utf-8 -*-
"""Chuchoteur : spectre sans pieds. Attaques : murmures (ames chercheuses), plainte (onde), suaire (brume qui englue)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'chuchoteur', 'Chuchoteur', 'Chuchoteur'
ENTITY_CLASS = 'ChuchoteurEntity'
VISIBLE_BOX = (3.2, 3.4, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.0, 1.6, 1.6
NOMS = ('Chuchoteur', 'Whisperer')
SONS = {'pas': (3, "Un voile qui frôle", 'A brushing veil'), 'voix': (2, 'Un chuchotement', 'A whisper'), 'murmures': (1, 'Des murmures filent', 'Murmurs fly'), 'plainte': (1, 'Une plainte étouffée', 'A muffled wail'), 'suaire': (1, 'Un suaire se répand', 'A shroud spreads'), 'eclat': (1, 'Un murmure éclate', 'A murmur bursts'), 'cri': (2, 'Le spectre gémit', 'The wraith moans'), 'mort': (1, 'Le spectre se dissout', 'The wraith fades'), 'ambiance': (2, 'Des voix basses', 'Low voices')}
FRAPPES = {'murmures': 0.6, 'plainte': 0.75, 'suaire': 0.7}
L = 'linear'


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 20, 0), 'racine')
    m.cube(co, 'torse', (-5, 18, -3), (10, 10, 6), VOILE)
    m.cube(co, 'cotes', (-3.5, 20, -3.6), (7, 5, 1), OS)
    m.cube(co, 'ame', (-1.5, 21, -4), (3, 3, 1), AME)
    m.cube(co, 'col', (-6, 27, -4), (12, 3, 8), TOILE)
    q = m.bone('traine', (0, 18, 0), co)
    m.cube(q, 't1', (-4, 11, -2.5), (8, 7, 5), VOILE)
    q2 = m.bone('traine2', (0, 11, 0), q)
    m.cube(q2, 't2', (-3, 5, -1.5), (6, 6, 4), TOILE)
    q3 = m.bone('traine3', (0, 5, 1), q2)
    m.cube(q3, 't3', (-1.5, 0, 0), (3, 5, 2), VOILE)
    m.cube(q3, 'braise', (-0.5, -2, 0.5), (1, 2, 1), AME)
    te = m.bone('tete', (0, 30, 0), co)
    m.cube(te, 'visage', (-3.5, 29, -4), (7, 8, 6), NOIR)
    m.cube(te, 'masque', (-3, 30, -4.6), (6, 6, 1), OS)
    m.cube(te, 'bouche', (-1, 30.5, -5), (2, 2, 1), NOIR)
    m.cube(te, 'capuche_h', (-4.5, 37, -5), (9, 2, 9), TOILE)
    m.cube(te, 'capuche_a', (-4.5, 29, 2), (9, 8, 2), TOILE)
    for side, sx in (('d', 1), ('g', -1)):
        x = lambda x0, w: x0 if sx > 0 else -x0 - w
        m.cube(te, f'oeil_{side}', (x(1, 1.5), 33, -5), (2, 1, 1), YEUX, share='oeil')
        m.cube(te, f'bord_{side}', (x(3.5, 1), 29, -5), (1, 8, 7), TOILE, share='bord')
        br = m.bone(f'bras_{side}', (6 * sx, 27, 0), co)
        m.cube(br, f'manche_{side}', (x(5, 4), 19, -2), (4, 9, 4), VOILE, share='manche')
        av = m.bone(f'avant_{side}', (7 * sx, 20, 0), br)
        m.cube(av, f'large_{side}', (x(4.5, 5), 13, -2.5), (5, 7, 5), TOILE, share='large')
        m.cube(av, f'main_{side}', (x(6, 2), 10, -1), (2, 3, 2), OS, share='main')
        for k in range(3):
            m.cube(av, f'doigt_{side}{k}', (x(5 + 1.5 * k, 1), 7, -1.5), (1, 4, 1), OS, share='doigt')
        la = m.bone(f'lambeau_{side}', (6 * sx, 28, 3), co)
        m.cube(la, f'pan_{side}', (x(3, 5), 12, 3), (5, 16, 1), VOILE, share='pan')
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2}


def animations(m):
    M = ek.M
    ALL = ['corps', 'tete', 'traine', 'traine2', 'traine3', 'bras_d', 'bras_g', 'avant_d', 'avant_g', 'lambeau_d', 'lambeau_g']
    P = poser(('corps', 'tete'))
    g = {'corps': (8, 0, 0), 'tete': (-4, 0, 0), 'bras_d': (30, 0, 14), 'bras_g': (30, 0, -14), 'avant_d': (26, 0, 0), 'avant_g': (26, 0, 0),
         'traine': (-10, 0, 0), 'traine2': (-14, 0, 0), 'traine3': (-18, 0, 0), 'lambeau_d': (-8, 0, 0), 'lambeau_g': (-8, 0, 0)}
    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, g), (0.75, M(g, {'tete': (0, 10, 14), 'traine2': (6, 0, 8), 'bras_d': (8, 0, 6)})), (1.5, M(g, {'traine': (8, 0, 0), 'traine3': (14, 0, 0), 'lambeau_d': (-10, 0, 0)})),
          (2.25, M(g, {'tete': (0, -10, -14), 'traine2': (6, 0, -8), 'bras_g': (8, 0, -6)})), (3.0, g)], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (1.5, 2.2), (3.0, 0)])
    a = m.anim('vol', 1.2, 'loop')
    v = S(g, {'corps': (24, 0, 0), 'tete': (-20, 0, 0), 'bras_d': (-20, 0, 24), 'bras_g': (-20, 0, -24), 'traine': (-30, 0, 0), 'traine2': (-28, 0, 0), 'traine3': (-24, 0, 0), 'lambeau_d': (-34, 0, 0), 'lambeau_g': (-34, 0, 0)})
    P(a, [(0, M(v, {'traine2': (0, 0, 10), 'traine3': (0, 0, 14)})), (0.6, M(v, {'traine2': (0, 0, -10), 'traine3': (0, 0, -14)})), (1.2, M(v, {'traine2': (0, 0, 10), 'traine3': (0, 0, 14)}))], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, -0.6), (0.6, 0.8), (1.2, -0.6)])
    a = m.anim('murmures', 1.6, 'once')
    levres = S(g, {'corps': (-10, 0, 0), 'tete': (18, 0, 0), 'bras_d': (110, 0, -20), 'bras_g': (110, 0, 20), 'avant_d': (70, 0, 0), 'avant_g': (70, 0, 0)})
    jette = S(g, {'corps': (26, 0, 0), 'tete': (-20, 0, 0), 'bras_d': (80, 0, 30), 'bras_g': (80, 0, -30), 'avant_d': (0, 0, 0), 'avant_g': (0, 0, 0)})
    P(a, [(0, g), (0.48, levres), (0.61, jette, L), (1.1, jette), (1.6, g)], bones=ALL)
    a = m.anim('plainte', 2.0, 'once')
    replie = S(g, {'corps': (36, 0, 0), 'tete': (28, 0, 0), 'bras_d': (60, 0, -40), 'bras_g': (60, 0, 40), 'avant_d': (90, 0, 0), 'avant_g': (90, 0, 0)})
    crie = S(g, {'corps': (-24, 0, 0), 'tete': (-30, 0, 0), 'bras_d': (-10, 0, 100), 'bras_g': (-10, 0, -100), 'avant_d': (0, 0, 0), 'avant_g': (0, 0, 0), 'lambeau_d': (-60, 0, 0), 'lambeau_g': (-60, 0, 0)})
    P(a, [(0, g), (0.55, replie), (0.76, crie, L), (1.4, crie), (2.0, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.55, -2.5), (0.76, 3), (1.4, 3), (2.0, 0)])
    a = m.anim('suaire', 1.8, 'once')
    haut = S(g, {'corps': (-14, 0, 0), 'bras_d': (150, 0, 26), 'bras_g': (150, 0, -26), 'avant_d': (20, 0, 0), 'avant_g': (20, 0, 0)})
    bas = S(g, {'corps': (34, 0, 0), 'bras_d': (30, 0, 40), 'bras_g': (30, 0, -40), 'avant_d': (0, 0, 0), 'avant_g': (0, 0, 0)})
    P(a, [(0, g), (0.55, haut), (0.71, bas, L), (1.3, bas), (1.8, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.55, 3), (0.71, -2), (1.8, 0)])
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, g), (0.08, M(g, {'corps': (-16, 12, 8), 'tete': (-12, -12, 14), 'traine': (20, 0, 0)}), L), (0.45, g)], bones=ALL)
    a = m.anim('mort', 2.0, 'hold')
    haut = S(g, {'corps': (-30, 40, 0), 'tete': (-36, 0, 0), 'bras_d': (20, 0, 120), 'bras_g': (20, 0, -120), 'traine': (16, 30, 0)})
    fond = S(g, {'corps': (50, 160, 20), 'tete': (40, 0, 30), 'bras_d': (0, 0, 20), 'bras_g': (0, 0, -20), 'traine': (30, 60, 0), 'traine2': (40, 60, 0)})
    P(a, [(0, g), (0.7, haut), (2.0, fond)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.7, 5), (2.0, -16)])
    P(a, [(0, {'corps': (1, 1, 1)}), (0.9, {'corps': (1.1, 1.1, 1.1)}), (2.0, {'corps': (0.2, 0.2, 0.2)})], 'scale', bones=['corps'])
