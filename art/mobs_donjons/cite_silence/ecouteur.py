# -*- coding: utf-8 -*-
"""Ecouteur : brute de sculk aveugle. Attaques : frappe (deux bras), echo (ligne sonique), secousse (onde au sol)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'ecouteur', 'Écouteur', 'Ecouteur'
ENTITY_CLASS = 'EcouteurEntity'
VISIBLE_BOX = (3.8, 3.6, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.0, 1.6, 1.6
NOMS = ('Écouteur', 'Listener')
SONS = {'pas': (3, 'Un pas sourd', 'A dull step'), 'voix': (2, "L'Écouteur gronde", 'The Listener growls'), 'frappe': (1, "Deux bras s'abattent", 'Two arms slam down'), 'echo': (1, 'Un écho file', 'An echo darts'), 'secousse': (1, 'Le sol bat', 'The ground throbs'), 'eclat': (1, "L'écho frappe", 'The echo hits'), 'cri': (2, "L'Écouteur siffle", 'The Listener shrieks'), 'mort': (1, "L'Écouteur s'effondre", 'The Listener collapses'), 'ambiance': (2, 'Un battement sourd', 'A dull heartbeat')}
FRAPPES = {'frappe': 0.7, 'echo': 0.8, 'secousse': 0.85}
L = 'linear'


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 16, 0), 'racine')
    m.cube(co, 'bassin', (-5, 15, -3), (10, 5, 7), ARDOISE)
    m.cube(co, 'torse', (-9, 20, -5), (18, 13, 11), SCULK)
    m.cube(co, 'coeur', (-3, 24, -6), (6, 6, 1), NOIR)
    for k in range(3):
        m.cube(co, f'cote_d{k}', (2, 23 + 3 * k, -6.2), (5, 1, 1), OS, share='cote')
        m.cube(co, f'cote_g{k}', (-7, 23 + 3 * k, -6.2), (5, 1, 1), OS, share='cote')
    m.cube(co, 'ame', (-2, 25, -6.4), (4, 4, 1), AME)
    m.cube(co, 'dos', (-6, 33, -1), (12, 3, 6), ARDOISE)
    te = m.bone('tete', (0, 33, -5), co)
    m.cube(te, 'crane', (-5, 31, -11), (10, 8, 8), ARDOISE)
    m.cube(te, 'gueule', (-4, 32, -11.6), (8, 3, 1), NOIR)
    for k in range(4):
        m.cube(te, f'croc{k}', (-3.5 + 2 * k, 34, -12), (1, 2, 1), OS, share='croc')
    for side, sx in (('d', 1), ('g', -1)):
        x = lambda x0, w: x0 if sx > 0 else -x0 - w
        o = m.bone(f'ouie_{side}', (5 * sx, 37, -7), te)
        m.cube(o, f'tige_{side}', (x(5, 6), 36, -7.5), (6, 2, 1), BRONZE, share='tige')
        m.cube(o, f'pavillon_{side}', (x(10, 2), 34, -8), (2, 11, 2), SCULK, share='pav')
        m.cube(o, f'pointe_{side}', (x(9, 4), 45, -8), (4, 3, 2), AME, share='pointe')
        br = m.bone(f'bras_{side}', (11 * sx, 30, 0), co)
        m.cube(br, f'epaule_{side}', (x(9, 7), 27, -4), (7, 8, 8), ARDOISE, share='ep')
        m.cube(br, f'mousse_{side}', (x(9.5, 6), 35, -3), (6, 2, 6), SCULK, share='mousse')
        m.cube(br, f'haut_{side}', (x(11, 4), 18, -2), (4, 10, 4), SCULK, share='haut')
        av = m.bone(f'avant_{side}', (13 * sx, 19, 0), br)
        m.cube(av, f'fort_{side}', (x(10, 7), 6, -3.5), (7, 13, 7), ARDOISE, share='fort')
        m.cube(av, f'veine_{side}', (x(12.5, 2), 8, -4), (2, 9, 1), AME, share='veine')
        for k in range(3):
            m.cube(av, f'griffe_{side}{k}', (x(10 + 2.5 * k, 2), 3, -3), (2, 3, 3), OS, share='griffe')
        j = m.bone(f'jambe_{side}', (4.5 * sx, 16, 0), 'racine')
        m.cube(j, f'cuisse_{side}', (x(2, 5), 8, -2.5), (5, 8, 5), SCULK, share='cuisse')
        t = m.bone(f'tibia_{side}', (4.5 * sx, 9, 0), j)
        m.cube(t, f'pied_{side}', (x(1.5, 6), 0, -4), (6, 9, 7), ARDOISE, share='pied')
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2}


def animations(m):
    M = ek.M
    ALL = ['corps', 'tete', 'ouie_d', 'ouie_g', 'bras_d', 'bras_g', 'avant_d', 'avant_g', 'jambe_d', 'jambe_g', 'tibia_d', 'tibia_g']
    P = poser(('corps', 'tete'))
    g = {'corps': (18, 0, 0), 'tete': (-16, 0, 0), 'bras_d': (-6, 0, 6), 'bras_g': (-6, 0, -6), 'avant_d': (18, 0, 0), 'avant_g': (18, 0, 0)}
    a = m.anim('repos', 3.2, 'loop')
    P(a, [(0, g), (0.8, M(g, {'tete': (4, 30, 12), 'ouie_d': (0, 0, -18), 'ouie_g': (0, 0, -6)})), (1.6, M(g, {'corps': (3, 0, 0)})),
          (2.4, M(g, {'tete': (4, -30, -12), 'ouie_g': (0, 0, 18), 'ouie_d': (0, 0, 6)})), (3.2, g)], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (1.6, 0.7), (3.2, 0)])
    a = m.anim('marche', 1.2, 'loop')
    mk = lambda s: M(g, {'jambe_d': (30 * s, 0, 0), 'jambe_g': (-30 * s, 0, 0), 'bras_d': (-26 * s, 0, 0), 'bras_g': (26 * s, 0, 0), 'corps': (6, 7 * s, 4 * s), 'tete': (0, -10 * s, 0)})
    P(a, [(0, mk(1)), (0.6, mk(-1)), (1.2, mk(1))], bones=ALL)
    hauteur(P, a, 'corps', [(0, -0.6), (0.3, 1.2), (0.6, -0.6), (0.9, 1.2), (1.2, -0.6)])
    a = m.anim('frappe', 1.6, 'once')
    arme = S(g, {'corps': (-20, 0, 0), 'tete': (-24, 0, 0), 'bras_d': (165, 0, 22), 'bras_g': (165, 0, -22), 'avant_d': (30, 0, 0), 'avant_g': (30, 0, 0)})
    coup = S(g, {'corps': (48, 0, 0), 'tete': (-30, 0, 0), 'bras_d': (50, 0, -10), 'bras_g': (50, 0, 10), 'avant_d': (0, 0, 0), 'avant_g': (0, 0, 0)})
    P(a, [(0, g), (0.55, arme), (0.71, coup, L), (1.1, coup), (1.6, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.55, 1.5), (0.71, -3.5), (1.1, -3.5), (1.6, 0)])
    a = m.anim('echo', 1.9, 'once')
    inspire = S(g, {'corps': (-20, 0, 0), 'tete': (-24, 0, 0), 'bras_d': (-30, 0, 30), 'bras_g': (-30, 0, -30), 'ouie_d': (0, 0, 24), 'ouie_g': (0, 0, -24)})
    hurle = S(g, {'corps': (34, 0, 0), 'tete': (-34, 0, 0), 'bras_d': (-40, 0, 46), 'bras_g': (-40, 0, -46), 'ouie_d': (0, 0, -22), 'ouie_g': (0, 0, 22)})
    P(a, [(0, g), (0.66, inspire), (0.81, hurle, L), (0.95, M(hurle, {'tete': (0, 8, 0)})), (1.1, M(hurle, {'tete': (0, -8, 0)})), (1.4, hurle), (1.9, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.66, 1.5), (0.81, -2), (1.4, -2), (1.9, 0)])
    a = m.anim('secousse', 2.2, 'once')
    leve = S(g, {'corps': (-12, 0, 0), 'bras_d': (30, 0, 100), 'bras_g': (30, 0, -100), 'avant_d': (20, 0, 0), 'avant_g': (20, 0, 0), 'jambe_d': (50, 0, 0), 'tibia_d': (-50, 0, 0)})
    tape = S(g, {'corps': (50, 0, 0), 'tete': (-30, 0, 0), 'bras_d': (60, 0, 30), 'bras_g': (60, 0, -30), 'avant_d': (0, 0, 0), 'avant_g': (0, 0, 0)})
    P(a, [(0, g), (0.65, leve), (0.86, tape, L), (1.55, tape), (2.2, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.65, 3), (0.86, -4), (1.55, -4), (2.2, 0)])
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, g), (0.08, M(g, {'corps': (-12, 8, 6), 'tete': (-14, -10, 10), 'bras_d': (0, 0, 16), 'bras_g': (0, 0, -16)}), L), (0.45, g)], bones=ALL)
    a = m.anim('mort', 2.2, 'hold')
    genoux = S(g, {'corps': (24, 0, 0), 'tete': (30, 0, 0), 'jambe_d': (-30, 0, 0), 'jambe_g': (40, 0, 0), 'tibia_d': (-60, 0, 0), 'bras_d': (30, 0, 20), 'bras_g': (30, 0, -20)})
    tas = S(genoux, {'corps': (80, 0, -8), 'tete': (30, -30, -20), 'bras_d': (90, 0, 46), 'bras_g': (84, 0, -46), 'ouie_d': (0, 0, -40), 'ouie_g': (0, 0, 40)})
    P(a, [(0, g), (0.7, genoux), (1.5, tas, L), (2.2, tas)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.7, -5), (1.5, -12), (2.2, -12.5)])
