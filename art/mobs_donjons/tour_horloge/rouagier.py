# -*- coding: utf-8 -*-
"""Rouagier : grande roue dentee a tete de lanterne. Attaques : dents (coup), roulade (ruee), engrenages (tirs)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'rouagier', 'Rouagier', 'Rouagier'
ENTITY_CLASS = 'RouagierEntity'
VISIBLE_BOX = (3.0, 3.0, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.2, 1.7, 1.7
NOMS = ('Rouagier', 'Cogwheel Brute')
SONS = {'pas': (3, 'Des rouages cliquettent', 'Gears clatter'), 'voix': (2, 'Le Rouagier grince', 'The brute grinds'), 'dents': (1, 'Des dents de laiton claquent', 'Brass teeth snap'), 'roulade': (1, 'Une roue dévale', 'A wheel rolls'), 'engrenages': (1, 'Des engrenages fusent', 'Cogs fly'), 'eclat': (1, 'Le laiton heurte', 'Brass strikes'), 'cri': (2, 'Le métal proteste', 'Metal shrieks'), 'mort': (1, "Le mécanisme s'effondre", 'The mechanism collapses'), 'ambiance': (2, 'Un ressort se tend', 'A spring creaks')}
FRAPPES = {'dents': 0.55, 'roulade': 0.65, 'engrenages': 0.7}
L = 'linear'


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 15, 0), 'racine')
    ro = m.bone('roue', (0, 15, 0), co)
    engrenage(m, ro, 'grande', (0, 15, 0), 11, LAITON, ep=5, dents=10)
    for sx, side in ((1, 'd'), (-1, 'g')):
        m.cube(ro, f'jante_{side}', (3 * sx - 0.5, 9, -6), (1, 12, 12), CUIVRE, share='jante')
        m.cube(ro, f'clou_{side}', (4 * sx - 1, 13.5, -1.5), (2, 3, 3), YEUX, share='clou')
    te = m.bone('tete', (0, 27, -2), co)
    m.cube(te, 'col', (-2, 25, -3), (4, 3, 4), ACIER)
    m.cube(te, 'crane', (-4, 28, -5), (8, 7, 7), CUIVRE)
    m.cube(te, 'machoire', (-3, 27, -6), (6, 2, 4), ACIER)
    m.cube(te, 'chapeau', (-5, 35, -6), (10, 2, 9), LAITON)
    m.cube(te, 'oeil_d', (1, 31, -5.5), (2, 2, 1), YEUX, share='oeil')
    m.cube(te, 'oeil_g', (-3, 31, -5.5), (2, 2, 1), YEUX, share='oeil')
    m.cube(te, 'cheminee', (-1, 37, -1), (2, 4, 2), ACIER)
    for side, sx in (('d', 1), ('g', -1)):
        x = lambda x0, w: x0 if sx > 0 else -x0 - w
        br = m.bone(f'bras_{side}', (6 * sx, 22, 0), co)
        m.cube(br, f'epaule_{side}', (x(4, 5), 20, -3), (5, 5, 6), CUIVRE, share='epaule')
        av = m.bone(f'avant_{side}', (9 * sx, 21, 0), br)
        m.cube(av, f'piston_{side}', (x(8, 3), 13, -1.5), (3, 8, 3), ACIER, share='piston')
        m.cube(av, f'poing_{side}', (x(7, 6), 7, -3), (6, 6, 6), LAITON, share='poing')
        m.cube(av, f'dent_{side}', (x(8, 4), 8, -5), (4, 2, 2), ACIER, share='dent')
        j = m.bone(f'jambe_{side}', (5 * sx, 8, 3), 'racine')
        m.cube(j, f'tige_{side}', (x(5, 3), 3, 2), (3, 6, 3), ACIER, share='tige')
        m.cube(j, f'pied_{side}', (x(4, 5), 0, -1), (5, 3, 7), CUIVRE, share='pied')
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2}


def animations(m):
    M = ek.M
    ALL = ['corps', 'roue', 'tete', 'bras_d', 'bras_g', 'avant_d', 'avant_g', 'jambe_d', 'jambe_g']
    P = poser(('corps', 'tete'))
    g = {'corps': (0, 0, 0), 'tete': (0, 0, 0), 'bras_d': (14, 0, 16), 'bras_g': (14, 0, -16), 'avant_d': (20, 0, 0), 'avant_g': (20, 0, 0)}

    def roue(a, keys):
        P(a, [(t, {'roue': (v, 0, 0)}) for t, v in keys], bones=['roue'])
    B = [b for b in ALL if b != 'roue']
    a = m.anim('repos', 2.4, 'loop')
    P(a, [(0, g), (0.8, M(g, {'corps': (3, 0, 0), 'tete': (0, 20, 0), 'bras_d': (6, 0, 4)})), (1.6, M(g, {'tete': (0, -20, 0), 'bras_g': (6, 0, -4)})), (2.4, g)], 'rotation', 'catmullrom', bones=B)
    roue(a, [(0, 0), (0.6, 36), (0.75, 30), (1.8, 66), (2.4, 72)])
    a = m.anim('marche', 1.0, 'loop')
    mk = lambda s: M(g, {'jambe_d': (36 * s, 0, 0), 'jambe_g': (-36 * s, 0, 0), 'bras_d': (-30 * s, 0, 0), 'bras_g': (30 * s, 0, 0), 'corps': (8, 0, 4 * s)})
    P(a, [(0, mk(1)), (0.5, mk(-1)), (1.0, mk(1))], bones=B)
    roue(a, [(0, 0), (0.5, 90), (1.0, 180)])
    hauteur(P, a, 'corps', [(0, 0), (0.25, 1.5), (0.5, 0), (0.75, 1.5), (1.0, 0)])
    a = m.anim('dents', 1.2, 'once')
    arme = S(g, {'corps': (-14, 0, 0), 'bras_d': (150, 0, 40), 'bras_g': (150, 0, -40), 'avant_d': (30, 0, 0), 'avant_g': (30, 0, 0)})
    coup = S(g, {'corps': (26, 0, 0), 'tete': (-16, 0, 0), 'bras_d': (80, 0, -20), 'bras_g': (80, 0, 20), 'avant_d': (0, 0, 0), 'avant_g': (0, 0, 0)})
    P(a, [(0, g), (0.42, arme), (0.56, coup, L), (0.85, coup), (1.2, g)], bones=B)
    roue(a, [(0, 0), (0.42, -40), (0.56, 40), (1.2, 0)])
    a = m.anim('roulade', 1.7, 'once')
    boule = S(g, {'corps': (26, 0, 0), 'tete': (-10, 0, 0), 'bras_d': (-60, 0, 30), 'bras_g': (-60, 0, -30), 'jambe_d': (60, 0, 0), 'jambe_g': (60, 0, 0)})
    P(a, [(0, g), (0.55, boule), (1.25, boule), (1.7, g)], bones=B)
    roue(a, [(0, 0), (0.55, -90), (0.75, 270), (0.95, 630), (1.2, 990), (1.7, 1080)])
    hauteur(P, a, 'corps', [(0, 0), (0.55, -3), (1.25, -3), (1.7, 0)])
    a = m.anim('engrenages', 1.6, 'once')
    charge = S(g, {'corps': (-18, 0, 0), 'bras_d': (10, 0, 80), 'bras_g': (10, 0, -80), 'tete': (14, 0, 0)})
    lance = S(g, {'corps': (20, 0, 0), 'bras_d': (96, 0, -8), 'bras_g': (96, 0, 8), 'avant_d': (0, 0, 0), 'avant_g': (0, 0, 0), 'tete': (-10, 0, 0)})
    P(a, [(0, g), (0.55, charge), (0.72, lance, L), (1.2, lance), (1.6, g)], bones=B)
    roue(a, [(0, 0), (0.55, -270), (0.72, 90), (1.6, 360)])
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, g), (0.08, M(g, {'corps': (-16, 8, 8), 'tete': (-14, -14, 10), 'bras_d': (0, 0, 26), 'bras_g': (0, 0, -26)}), L), (0.45, g)], bones=ALL)
    a = m.anim('mort', 2.0, 'hold')
    tombe = S(g, {'corps': (0, 0, 24), 'tete': (30, 0, 20), 'bras_d': (0, 0, 60), 'bras_g': (0, 0, -20), 'avant_d': (0, 0, 0)})
    sol = S(tombe, {'corps': (0, 20, 84), 'tete': (50, 0, 30), 'bras_d': (20, 0, 90), 'bras_g': (40, 0, 10), 'jambe_d': (-50, 0, 30), 'jambe_g': (40, 0, -30)})
    P(a, [(0, g), (0.6, tombe), (1.3, sol, L), (2.0, sol)], bones=B)
    roue(a, [(0, 0), (0.6, 60), (1.3, 96), (2.0, 100)])
    hauteur(P, a, 'corps', [(0, 0), (0.6, -2), (1.3, -10), (2.0, -10.5)])
