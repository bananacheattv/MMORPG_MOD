# -*- coding: utf-8 -*-
"""Tonnerrolithe : golem de marbre paratonnerre. Attaques : poings (coup), paratonnerre (couronne de foudre), decharge (onde)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'tonnerrolithe', 'Tonnerrolithe', 'Tonnerrolithe'
ENTITY_CLASS = 'TonnerrolitheEntity'
VISIBLE_BOX = (3.6, 3.6, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.0, 1.6, 1.6
NOMS = ('Tonnerrolithe', 'Rod Colossus')
SONS = {'pas': (3, 'Des pas de marbre', 'Marble steps'), 'voix': (2, 'Le colosse gronde', 'The colossus rumbles'), 'poing': (1, 'Deux poings de marbre', 'Marble fists'), 'paratonnerre': (1, 'La foudre est appelée', 'Lightning is called'), 'decharge': (1, 'Une décharge éclate', 'A discharge bursts'), 'eclat': (1, 'La foudre frappe', 'Lightning hits'), 'cri': (2, 'La pierre craque', 'Stone cracks'), 'mort': (1, "Le colosse s'écroule", 'The colossus crumbles'), 'ambiance': (2, 'Une bobine bourdonne', 'A coil hums')}
FRAPPES = {'poing': 0.7, 'paratonnerre': 0.75, 'decharge': 0.85}
L = 'linear'


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 14, 0), 'racine')
    m.cube(co, 'bassin', (-6, 13, -4), (12, 5, 8), BRONZE)
    m.cube(co, 'ventre', (-5, 18, -3), (10, 4, 6), NUIT)
    m.cube(co, 'torse', (-10, 22, -6), (20, 12, 12), MARBRE)
    m.cube(co, 'collier', (-7, 34, -5), (14, 2, 10), OR)
    m.cube(co, 'noyau', (-3, 25, -7), (6, 6, 1), FOUDRE)
    m.cube(co, 'cadre_h', (-4, 31, -7), (8, 1, 1), OR, share='cadre')
    m.cube(co, 'cadre_b', (-4, 24, -7), (8, 1, 1), OR, share='cadre')
    te = m.bone('tete', (0, 34, -4), co)
    m.cube(te, 'crane', (-4, 34, -8), (8, 8, 8), MARBRE)
    m.cube(te, 'fente', (-3, 37, -8.6), (6, 2, 1), YEUX)
    m.cube(te, 'menton', (-3, 33, -8.5), (6, 2, 3), BRONZE)
    ro = m.bone('paratonnerre', (0, 42, -4), te)
    m.cube(ro, 'tige', (-0.5, 42, -4.5), (1, 9, 1), OR)
    for k, y in enumerate((43, 45.5, 48)):
        m.cube(ro, f'anneau{k}', (-2, y, -6), (4, 1, 4), BRONZE, share='anneau')
    m.cube(ro, 'boule', (-1.5, 51, -5.5), (3, 3, 3), FOUDRE)
    for side, sx in (('d', 1), ('g', -1)):
        x = lambda x0, w: x0 if sx > 0 else -x0 - w
        br = m.bone(f'bras_{side}', (11 * sx, 31, 0), co)
        m.cube(br, f'epaule_{side}', (x(9, 9), 29, -5), (9, 8, 10), MARBRE, share='epaule')
        m.cube(br, f'pic_{side}', (x(13, 2), 37, -1), (2, 6, 2), OR, share='pic')
        m.cube(br, f'pic_b_{side}', (x(12.5, 3), 43, -1.5), (3, 2, 3), FOUDRE, share='picb')
        m.cube(br, f'haut_{side}', (x(11, 5), 21, -2.5), (5, 9, 5), BRONZE, share='haut')
        av = m.bone(f'avant_{side}', (13.5 * sx, 22, 0), br)
        m.cube(av, f'poing_{side}', (x(9.5, 8), 8, -4), (8, 14, 8), MARBRE, share='poing')
        m.cube(av, f'bande_{side}', (x(9, 9), 17, -4.5), (9, 2, 9), OR, share='bande')
        m.cube(av, f'veine_{side}', (x(12.5, 2), 9, -4.5), (2, 7, 1), FOUDRE, share='veine')
        j = m.bone(f'jambe_{side}', (4.5 * sx, 14, 0), 'racine')
        m.cube(j, f'cuisse_{side}', (x(2, 5), 7, -2.5), (5, 7, 5), BRONZE, share='cuisse')
        t = m.bone(f'tibia_{side}', (4.5 * sx, 8, 0), j)
        m.cube(t, f'pied_{side}', (x(1.5, 7), 0, -5), (7, 8, 9), MARBRE, share='pied')
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2}


def animations(m):
    M = ek.M
    ALL = ['corps', 'tete', 'paratonnerre', 'bras_d', 'bras_g', 'avant_d', 'avant_g', 'jambe_d', 'jambe_g', 'tibia_d', 'tibia_g']
    P = poser(('corps', 'tete'))
    g = {'corps': (6, 0, 0), 'tete': (-6, 0, 0), 'bras_d': (6, 0, 6), 'bras_g': (6, 0, -6), 'avant_d': (14, 0, 0), 'avant_g': (14, 0, 0)}
    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, g), (1.0, M(g, {'corps': (3, 0, 0), 'tete': (0, 22, 0), 'paratonnerre': (0, 0, 5)})), (2.0, M(g, {'tete': (0, -22, 0), 'paratonnerre': (0, 0, -5)})), (3.0, g)], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (1.5, 0.8), (3.0, 0)])
    a = m.anim('marche', 1.4, 'loop')
    mk = lambda s: M(g, {'jambe_d': (28 * s, 0, 0), 'jambe_g': (-28 * s, 0, 0), 'bras_d': (-22 * s, 0, 0), 'bras_g': (22 * s, 0, 0), 'corps': (6, 6 * s, 5 * s)})
    P(a, [(0, mk(1)), (0.7, mk(-1)), (1.4, mk(1))], bones=ALL)
    hauteur(P, a, 'corps', [(0, -0.5), (0.35, 1.2), (0.7, -0.5), (1.05, 1.2), (1.4, -0.5)])
    a = m.anim('poing', 1.7, 'once')
    arme = S(g, {'corps': (-18, 0, 0), 'bras_d': (165, 0, 16), 'bras_g': (165, 0, -16), 'avant_d': (20, 0, 0), 'avant_g': (20, 0, 0)})
    coup = S(g, {'corps': (38, 0, 0), 'tete': (-22, 0, 0), 'bras_d': (60, 0, -8), 'bras_g': (60, 0, 8), 'avant_d': (0, 0, 0), 'avant_g': (0, 0, 0)})
    P(a, [(0, g), (0.55, arme), (0.71, coup, L), (1.15, coup), (1.7, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.55, 1), (0.71, -3), (1.15, -3), (1.7, 0)])
    a = m.anim('paratonnerre', 2.0, 'once')
    priere = S(g, {'corps': (-14, 0, 0), 'tete': (-20, 0, 0), 'bras_d': (30, 0, 130), 'bras_g': (30, 0, -130), 'avant_d': (40, 0, 0), 'avant_g': (40, 0, 0)})
    P(a, [(0, g), (0.55, priere), (0.75, M(priere, {'tete': (-10, 0, 0), 'paratonnerre': (0, 0, 8)}), L), (0.95, M(priere, {'paratonnerre': (0, 0, -8)})), (1.45, priere), (2.0, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.55, 1.5), (2.0, 0)])
    P(a, [(0, {'paratonnerre': (1, 1, 1)}), (0.75, {'paratonnerre': (1.2, 1.6, 1.2)}), (1.5, {'paratonnerre': (1, 1, 1)}), (2.0, {'paratonnerre': (1, 1, 1)})], 'scale', bones=['paratonnerre'])
    a = m.anim('decharge', 2.2, 'once')
    serre = S(g, {'corps': (28, 0, 0), 'tete': (20, 0, 0), 'bras_d': (60, 0, -30), 'bras_g': (60, 0, 30), 'avant_d': (90, 0, 0), 'avant_g': (90, 0, 0)})
    ouvre = S(g, {'corps': (-22, 0, 0), 'tete': (-20, 0, 0), 'bras_d': (-20, 0, 80), 'bras_g': (-20, 0, -80), 'avant_d': (0, 0, 0), 'avant_g': (0, 0, 0)})
    P(a, [(0, g), (0.6, serre), (0.74, M(serre, {'corps': (0, 6, 0)})), (0.86, ouvre, L), (1.6, ouvre), (2.2, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.6, -3), (0.86, 1.5), (2.2, 0)])
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, g), (0.08, M(g, {'corps': (-10, 8, 6), 'tete': (-12, -10, 8), 'bras_d': (0, 0, 14), 'bras_g': (0, 0, -14)}), L), (0.45, g)], bones=ALL)
    a = m.anim('mort', 2.2, 'hold')
    genoux = S(g, {'corps': (20, 0, 0), 'tete': (30, 0, 0), 'jambe_d': (-30, 0, 0), 'jambe_g': (40, 0, 0), 'tibia_d': (-60, 0, 0), 'bras_d': (30, 0, 20), 'bras_g': (30, 0, -20)})
    tas = S(genoux, {'corps': (78, 0, 8), 'tete': (40, 30, 30), 'bras_d': (90, 0, 46), 'bras_g': (80, 0, -46), 'paratonnerre': (30, 0, 60)})
    P(a, [(0, g), (0.7, genoux), (1.5, tas, L), (2.2, tas)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.7, -5), (1.5, -11), (2.2, -11.5)])
