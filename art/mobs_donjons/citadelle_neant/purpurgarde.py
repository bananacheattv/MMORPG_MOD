# -*- coding: utf-8 -*-
"""Purpurgarde : golem de purpur. Attaques : poing (marteau), piliers (ligne de pointes), rempart (onde)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'purpurgarde', 'Purpurgarde', 'Purpurgarde'
ENTITY_CLASS = 'PurpurgardeEntity'
VISIBLE_BOX = (3.8, 3.8, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.0, 1.6, 1.6
NOMS = ('Purpurgarde', 'Purpur Warden')
SONS = {'pas': (3, 'Un pas de pierre', 'A stone step'), 'voix': (2, 'La pierre gronde', 'Stone grinds'), 'poing': (1, "Un poing de purpur s'abat", 'A purpur fist slams'), 'piliers': (1, 'Des piliers jaillissent', 'Pillars burst up'), 'rempart': (1, 'Le rempart tremble', 'The rampart quakes'), 'eclat': (1, 'Un pilier éclate', 'A pillar shatters'), 'cri': (2, 'La pierre se fend', 'Stone cracks'), 'mort': (1, "Le gardien s'écroule", 'The warden crumbles'), 'ambiance': (2, 'Un noyau bourdonne', 'A core hums')}
FRAPPES = {'poing': 0.7, 'piliers': 0.8, 'rempart': 0.85}
L = 'linear'


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 16, 0), 'racine')
    m.cube(co, 'taille', (-4, 15, -3), (8, 6, 6), OBSI)
    m.cube(co, 'torse', (-10, 21, -6), (20, 13, 12), PURPUR)
    m.cube(co, 'creux', (-4, 23, -7), (8, 8, 1), NOIR)
    m.cube(co, 'noyau', (-2.5, 24.5, -7.5), (5, 5, 1), FEU)
    m.cube(co, 'ceinture', (-10.5, 20, -6.5), (21, 2, 13), OR)
    for k, (x, h) in enumerate(((-9, 6), (-3, 4), (5, 7))):
        m.cube(co, f'cristal{k}', (x, 34, 1), (3, h, 3), FEU)
    te = m.bone('tete', (0, 34, -3), co)
    m.cube(te, 'crane', (-5, 33, -8), (10, 8, 9), PURPUR)
    m.cube(te, 'visiere', (-4, 35, -8.6), (8, 2, 1), NOIR)
    m.cube(te, 'oeil', (-3, 35.5, -9), (6, 1, 1), YEUX)
    for k, x in enumerate((-6, -1, 4)):
        m.cube(te, f'creneau{k}', (x, 41, -6), (2, 4 if k == 1 else 3, 5), END)
    for side, sx in (('d', 1), ('g', -1)):
        x = lambda x0, w: x0 if sx > 0 else -x0 - w
        br = m.bone(f'bras_{side}', (12 * sx, 31, 0), co)
        m.cube(br, f'epaule_{side}', (x(10, 9), 28, -5), (9, 9, 10), END, share='ep')
        m.cube(br, f'pic_{side}', (x(13, 3), 37, -2), (3, 6, 3), FEU, share='pic')
        m.cube(br, f'haut_{side}', (x(12, 5), 19, -2.5), (5, 10, 5), OBSI, share='haut')
        av = m.bone(f'avant_{side}', (14 * sx, 20, 0), br)
        m.cube(av, f'fort_{side}', (x(11, 8), 7, -4), (8, 13, 8), PURPUR, share='fort')
        m.cube(av, f'bague_{side}', (x(10.5, 9), 14, -4.5), (9, 2, 9), OR, share='bague')
        m.cube(av, f'poing_{side}', (x(10, 10), 1, -5), (10, 7, 10), END, share='poing')
        j = m.bone(f'jambe_{side}', (5 * sx, 16, 0), 'racine')
        m.cube(j, f'cuisse_{side}', (x(2, 6), 8, -3), (6, 8, 6), OBSI, share='cuisse')
        t = m.bone(f'tibia_{side}', (5 * sx, 9, 0), j)
        m.cube(t, f'pied_{side}', (x(1.5, 7), 0, -4.5), (7, 9, 8), PURPUR, share='pied')
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2}


def animations(m):
    M = ek.M
    ALL = ['corps', 'tete', 'bras_d', 'bras_g', 'avant_d', 'avant_g', 'jambe_d', 'jambe_g', 'tibia_d', 'tibia_g']
    P = poser(('corps', 'tete'))
    g = {'corps': (10, 0, 0), 'tete': (-8, 0, 0), 'bras_d': (0, 0, 8), 'bras_g': (0, 0, -8), 'avant_d': (14, 0, 0), 'avant_g': (14, 0, 0)}
    a = m.anim('repos', 3.4, 'loop')
    P(a, [(0, g), (0.85, M(g, {'tete': (0, 24, 0)})), (1.7, M(g, {'corps': (3, 0, 0), 'bras_d': (0, 0, 4), 'bras_g': (0, 0, -4)})), (2.55, M(g, {'tete': (0, -24, 0)})), (3.4, g)], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (1.7, 0.7), (3.4, 0)])
    a = m.anim('marche', 1.3, 'loop')
    mk = lambda s: M(g, {'jambe_d': (28 * s, 0, 0), 'jambe_g': (-28 * s, 0, 0), 'bras_d': (-22 * s, 0, 0), 'bras_g': (22 * s, 0, 0), 'corps': (4, 6 * s, 4 * s), 'tete': (0, -8 * s, 0)})
    P(a, [(0, mk(1)), (0.65, mk(-1)), (1.3, mk(1))], bones=ALL)
    hauteur(P, a, 'corps', [(0, -0.6), (0.33, 1.2), (0.65, -0.6), (0.98, 1.2), (1.3, -0.6)])
    a = m.anim('poing', 1.6, 'once')
    arme = S(g, {'corps': (-18, 20, 0), 'bras_d': (170, 0, 16), 'avant_d': (30, 0, 0), 'bras_g': (-20, 0, -20)})
    coup = S(g, {'corps': (44, -14, 0), 'tete': (-26, 0, 0), 'bras_d': (50, 0, -8), 'avant_d': (0, 0, 0), 'bras_g': (-30, 0, -30)})
    P(a, [(0, g), (0.55, arme), (0.71, coup, L), (1.1, coup), (1.6, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.55, 1.5), (0.71, -3), (1.1, -3), (1.6, 0)])
    a = m.anim('piliers', 1.9, 'once')
    leve = S(g, {'corps': (-16, 0, 0), 'bras_d': (160, 0, 26), 'bras_g': (160, 0, -26), 'avant_d': (30, 0, 0), 'avant_g': (30, 0, 0)})
    frappe = S(g, {'corps': (48, 0, 0), 'tete': (-30, 0, 0), 'bras_d': (56, 0, 4), 'bras_g': (56, 0, -4), 'avant_d': (0, 0, 0), 'avant_g': (0, 0, 0)})
    P(a, [(0, g), (0.62, leve), (0.81, frappe, L), (1.4, frappe), (1.9, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.62, 2), (0.81, -4), (1.4, -4), (1.9, 0)])
    a = m.anim('rempart', 2.2, 'once')
    ouvre = S(g, {'corps': (-20, 0, 0), 'tete': (-20, 0, 0), 'bras_d': (20, 0, 95), 'bras_g': (20, 0, -95), 'jambe_d': (50, 0, 0), 'tibia_d': (-50, 0, 0)})
    ferme = S(g, {'corps': (32, 0, 0), 'bras_d': (80, 0, -20), 'bras_g': (80, 0, 20), 'avant_d': (30, 0, 0), 'avant_g': (30, 0, 0)})
    P(a, [(0, g), (0.65, ouvre), (0.86, ferme, L), (1.55, ferme), (2.2, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.65, 3), (0.86, -4), (1.55, -4), (2.2, 0)])
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, g), (0.08, M(g, {'corps': (-10, 8, 5), 'tete': (-14, -10, 8), 'bras_d': (0, 0, 12), 'bras_g': (0, 0, -12)}), L), (0.45, g)], bones=ALL)
    a = m.anim('mort', 2.2, 'hold')
    genoux = S(g, {'corps': (22, 0, 0), 'tete': (30, 0, 0), 'jambe_d': (-30, 0, 0), 'jambe_g': (40, 0, 0), 'tibia_d': (-60, 0, 0), 'bras_d': (20, 0, 20), 'bras_g': (20, 0, -20)})
    tas = S(genoux, {'corps': (78, 0, -8), 'tete': (44, -30, -20), 'bras_d': (90, 0, 50), 'bras_g': (84, 0, -50)})
    P(a, [(0, g), (0.7, genoux), (1.5, tas, L), (2.2, tas)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.7, -5), (1.5, -12), (2.2, -12.5)])
