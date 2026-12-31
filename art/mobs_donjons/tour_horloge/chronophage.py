# -*- coding: utf-8 -*-
"""Chronophage : horloger spectral. Attaques : aiguilles (eventail), sablier (zone qui ralentit), arret (onde qui fige)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'chronophage', 'Chronophage', 'Chronophage'
ENTITY_CLASS = 'ChronophageEntity'
VISIBLE_BOX = (3.2, 3.4, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.0, 1.6, 1.6
NOMS = ('Chronophage', 'Time Eater')
SONS = {'pas': (3, 'Une robe frôle le sol', 'A robe brushes the floor'), 'voix': (2, 'Le Chronophage murmure', 'The time eater whispers'), 'aiguilles': (1, 'Des aiguilles filent', 'Clock hands dart'), 'sablier': (1, 'Le sable s’écoule', 'Sand pours'), 'arret': (1, "Le temps s'arrête", 'Time stops'), 'eclat': (1, 'Une aiguille se plante', 'A hand sticks'), 'cri': (2, 'Le spectre grogne', 'The wraith snarls'), 'mort': (1, "Le temps s'échappe", 'Time escapes'), 'ambiance': (2, 'Des tic-tac lointains', 'Distant ticking')}
FRAPPES = {'aiguilles': 0.65, 'sablier': 0.8, 'arret': 0.95}
L = 'linear'


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 14, 0), 'racine')
    m.cube(co, 'robe_bas', (-6, 2, -4), (12, 7, 8), NUIT)
    m.cube(co, 'robe', (-5, 9, -3.5), (10, 8, 7), NUIT)
    m.cube(co, 'buste', (-5.5, 17, -3.5), (11, 10, 7), NOYER)
    m.cube(co, 'ceinture', (-6, 16, -4), (12, 2, 8), LAITON)
    m.cube(co, 'montre', (-2.5, 19, -4.4), (5, 5, 1), EMAIL)
    m.cube(co, 'montre_c', (-1, 20.5, -5), (2, 2, 1), TEMPS)
    for k, x in enumerate((-5, -1, 3)):
        m.cube(co, f'lambeau{k}', (x, -1, -3.5), (2, 3, 1), NUIT, share='lb')
    m.cube(co, 'col', (-7, 26, -4), (14, 3, 9), NUIT)
    au = m.bone('aureole', (0, 33, 5), co)
    engrenage_z = [((-1, 40, 5), (2, 4, 1)), ((-1, 22, 5), (2, 4, 1)), ((7, 32, 5), (4, 2, 1)), ((-11, 32, 5), (4, 2, 1)), ((5, 38, 5), (2, 2, 1)), ((-7, 38, 5), (2, 2, 1)), ((5, 26, 5), (2, 2, 1)), ((-7, 26, 5), (2, 2, 1))]
    for k, (o, s) in enumerate(engrenage_z):
        m.cube(au, f'rayon{k}', o, s, LAITON)
    te = m.bone('tete', (0, 29, 0), co)
    m.cube(te, 'capuche', (-4.5, 29, -3.5), (9, 9, 8), NUIT)
    m.cube(te, 'masque', (-3, 30, -4.2), (6, 7, 1), EMAIL)
    m.cube(te, 'oeil_d', (0.8, 33, -4.8), (2, 2, 1), TEMPS, share='oeil')
    m.cube(te, 'oeil_g', (-2.8, 33, -4.8), (2, 2, 1), TEMPS, share='oeil')
    m.cube(te, 'monocle', (0.5, 32.5, -5.0), (3, 1, 1), LAITON)
    m.cube(te, 'haut_de_forme', (-3.5, 39, -2.5), (7, 7, 6), NOIR)
    m.cube(te, 'bord', (-5, 38, -4), (10, 1, 9), NOIR)
    m.cube(te, 'ruban', (-4, 40, -3), (8, 2, 7), LAITON)
    for side, sx in (('d', 1), ('g', -1)):
        x = lambda x0, w: x0 if sx > 0 else -x0 - w
        br = m.bone(f'bras_{side}', (6.5 * sx, 25, 0), co)
        m.cube(br, f'manche_{side}', (x(5, 4), 16, -2), (4, 11, 4), NOYER, share='manche')
        av = m.bone(f'avant_{side}', (7 * sx, 17, 0), br)
        m.cube(av, f'poignet_{side}', (x(4.5, 5), 12, -2.5), (5, 5, 5), NUIT, share='poignet')
        m.cube(av, f'main_{side}', (x(5.5, 3), 8, -1.5), (3, 4, 3), TEMPS, share='main')
    ca = m.bone('canne', (7, 10, 0), 'avant_d')
    m.cube(ca, 'hampe', (6.5, -1, -1), (1, 26, 1), LAITON)
    m.cube(ca, 'sablier_h', (5.5, 27, -2), (3, 3, 3), TEMPS)
    m.cube(ca, 'sablier_b', (5.5, 24, -2), (3, 2, 3), EMAIL)
    m.cube(ca, 'calotte', (5, 30, -2.5), (4, 1, 4), LAITON)
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2}


def animations(m):
    M = ek.M
    ALL = ['corps', 'tete', 'bras_d', 'bras_g', 'avant_d', 'avant_g', 'canne']
    P = poser(('corps', 'tete'))
    g = {'corps': (4, 0, 0), 'bras_d': (22, 0, 14), 'avant_d': (40, 0, 0), 'bras_g': (30, 0, -18), 'avant_g': (50, 0, 0), 'canne': (-62, 0, 0)}

    def halo(a, keys):
        P(a, [(t, {'aureole': (0, 0, v)}) for t, v in keys], bones=['aureole'])
    a = m.anim('repos', 2.8, 'loop')
    P(a, [(0, g), (0.9, M(g, {'corps': (4, 0, 0), 'tete': (0, 18, 6), 'bras_g': (10, 0, -8)})), (1.9, M(g, {'tete': (0, -18, -6), 'avant_g': (14, 0, 0)})), (2.8, g)], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (1.4, 2), (2.8, 0)])
    halo(a, [(0, 0), (1.4, 45), (2.8, 90)])
    a = m.anim('marche', 1.2, 'loop')
    mk = lambda s: M(g, {'corps': (10, 5 * s, 3 * s), 'tete': (-6, -5 * s, 0), 'bras_g': (14 * s, 0, 0)})
    P(a, [(0, mk(1)), (0.6, mk(-1)), (1.2, mk(1))], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, 0.5), (0.3, 2), (0.6, 0.5), (0.9, 2), (1.2, 0.5)])
    halo(a, [(0, 0), (0.6, 22), (1.2, 45)])
    a = m.anim('aiguilles', 1.5, 'once')
    arme = S(g, {'corps': (-8, -36, 0), 'tete': (0, 30, 0), 'bras_g': (60, 40, -60), 'avant_g': (100, 0, 0)})
    jet = S(g, {'corps': (14, 30, 0), 'tete': (-8, -24, 0), 'bras_g': (96, -30, 4), 'avant_g': (0, 0, 0)})
    P(a, [(0, g), (0.5, arme), (0.66, jet, L), (1.1, jet), (1.5, g)], bones=ALL)
    halo(a, [(0, 0), (0.5, -90), (0.66, 180), (1.5, 360)])
    a = m.anim('sablier', 1.9, 'once')
    leve = S(g, {'corps': (-14, 0, 0), 'tete': (14, 0, 0), 'bras_d': (164, 0, 20), 'avant_d': (0, 0, 0), 'canne': (20, 0, 0), 'bras_g': (60, 0, -70)})
    pointe = S(g, {'corps': (22, 0, 0), 'tete': (-14, 0, 0), 'bras_d': (80, 0, 0), 'avant_d': (0, 0, 0), 'canne': (-130, 0, 0), 'bras_g': (-20, 0, -50)})
    P(a, [(0, g), (0.62, leve), (0.8, pointe, L), (1.4, pointe), (1.9, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.62, 4), (0.8, 0), (1.9, 0)])
    halo(a, [(0, 0), (0.8, 270), (1.9, 360)])
    a = m.anim('arret', 2.2, 'once')
    croise = S(g, {'corps': (20, 0, 0), 'tete': (20, 0, 0), 'bras_d': (80, 0, -40), 'bras_g': (80, 0, 40), 'avant_d': (60, 0, 0), 'avant_g': (60, 0, 0), 'canne': (-90, 0, 0)})
    fige = S(g, {'corps': (-18, 0, 0), 'tete': (-10, 0, 0), 'bras_d': (20, 0, 96), 'bras_g': (20, 0, -96), 'avant_d': (0, 0, 0), 'avant_g': (0, 0, 0), 'canne': (0, 0, -80)})
    P(a, [(0, g), (0.75, croise), (0.96, fige, L), (1.7, fige), (2.2, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.75, -2), (0.96, 6), (1.7, 6), (2.2, 0)])
    halo(a, [(0, 0), (0.75, -360), (0.96, 0), (1.7, 0), (2.2, 90)])
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, g), (0.08, M(g, {'corps': (-18, 12, 8), 'tete': (-16, -14, 10), 'bras_d': (0, 0, 24), 'bras_g': (0, 0, -24)}), L), (0.45, g)], bones=ALL)
    halo(a, [(0, 0), (0.45, -60)])
    a = m.anim('mort', 2.2, 'hold')
    cri = S(g, {'corps': (-24, 0, 0), 'tete': (30, 0, 0), 'bras_d': (130, 0, 50), 'bras_g': (130, 0, -50)})
    sol = S(g, {'corps': (44, 0, 10), 'tete': (34, 0, -16), 'bras_d': (30, 0, 10), 'bras_g': (30, 0, -10), 'canne': (-90, 0, 40)})
    P(a, [(0, g), (0.7, cri), (1.5, sol, L), (2.2, sol)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.7, 5), (1.5, -9), (2.2, -11)])
    halo(a, [(0, 0), (0.7, 480), (1.5, 600), (2.2, 610)])
