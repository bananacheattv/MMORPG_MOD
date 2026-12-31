# -*- coding: utf-8 -*-
"""Glasonneur : sonneur voute portant une cloche givree. Attaques : battant (coup de cloche), glas (onde), carillon (glacons qui tombent)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur, humain, HUM, pas

KEY, TITLE, CLS = 'glasonneur', 'Glasonneur', 'Glasonneur'
ENTITY_CLASS = 'GlasonneurEntity'
VISIBLE_BOX = (3.2, 3.4, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.2, 1.6, 1.6
NOMS = ('Glasonneur', 'Knell Ringer')
SONS = {'pas': (3, 'Des pas lourds et une chaîne', 'Heavy steps and a chain'), 'voix': (2, 'Le Glasonneur marmonne', 'The ringer mutters'), 'battant': (1, 'Une cloche frappe', 'A bell strikes'), 'glas': (1, 'Le glas sonne', 'The knell tolls'), 'carillon': (1, 'Un carillon résonne', 'A carillon rings'), 'eclat': (1, 'Un glaçon se brise', 'An icicle breaks'), 'cri': (2, 'Le Glasonneur grogne', 'The ringer groans'), 'mort': (1, 'La cloche tombe', 'The bell falls'), 'ambiance': (2, 'Une cloche tinte au loin', 'A distant bell chimes')}
FRAPPES = {'battant': 0.65, 'glas': 0.85, 'carillon': 0.8}
L = 'linear'


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co, te, bd, bg, ad, ag = humain(m, 16, BURE, BURE, BURE, BURE)
    m.cube(co, 'bosse', (-5, 27, 1), (10, 8, 6), BURE)
    m.cube(co, 'etole', (-5, 14, -4), (3, 19, 1), NUIT)
    m.cube(co, 'etole_g', (2, 14, -4), (3, 19, 1), NUIT)
    m.cube(co, 'robe', (-5.5, 7, -3.5), (11, 10, 7), BURE)
    m.cube(co, 'col', (-6.5, 31, -4), (13, 3, 8), NEIGE)
    m.cube(co, 'clochette', (-2, 18, -5.2), (3, 4, 2), BRONZE)
    m.cube(te, 'visage', (-3, 31, -6), (6, 6, 5), ACIER)
    m.cube(te, 'capuche', (-4.5, 35, -6.5), (9, 4, 9), BURE)
    m.cube(te, 'cote_d', (3, 30, -6), (2, 6, 8), BURE)
    m.cube(te, 'cote_g', (-5, 30, -6), (2, 6, 8), BURE)
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'oeil_{side}', (1.5 * sx - 0.5, 34, -6.4), (1, 1, 1), YEUX, share='oeil')
    for k, (x, h) in enumerate(((-3, 4), (-1, 6), (1, 3), (2, 5))):
        m.cube(te, f'stalactite{k}', (x, 31 - h, -5.5), (1, h, 1), GIVRE)
    cl = m.bone('cloche', (8, 18, 0), ad)
    m.cube(cl, 'anse', (6.5, 15, -1), (3, 3, 2), ACIER)
    m.cube(cl, 'cerveau', (4.5, 12, -3.5), (7, 3, 7), BRONZE)
    m.cube(cl, 'robe_cloche', (3.5, 6, -4.5), (9, 6, 9), BRONZE)
    m.cube(cl, 'levre', (2.5, 3, -5.5), (11, 3, 11), BRONZE)
    m.cube(cl, 'givre', (3, 6, -5), (10, 1, 10), GIVRE)
    m.cube(cl, 'battant', (7, 1, -1), (2, 3, 2), ACIER)
    for k, (x, z) in enumerate(((3, -5), (12, -3), (4, 4), (11, 4))):
        m.cube(cl, f'glacon{k}', (x, 0 + k % 2, z), (1, 3, 1), GIVRE)
    ch = m.bone('chaine', (-8, 18, 0), ag)
    for k in range(4):
        m.cube(ch, f'maillon{k}', (-9, 15 - 3 * k, -1 + (k % 2) * 0.5), (2, 3, 1), ARGENT, share='maillon')
    m.cube(ch, 'crochet', (-10, 2, -2), (4, 3, 3), ACIER)
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2}


def animations(m):
    M = ek.M
    ALL = HUM + ['cloche', 'chaine']
    P = poser(('corps', 'tete'))
    g = {'corps': (24, 0, 0), 'tete': (-16, 0, 0), 'bras_d': (26, 0, 18), 'avant_d': (30, 0, 0), 'bras_g': (20, 0, -14), 'avant_g': (26, 0, 0),
         'cloche': (-52, 0, -10), 'chaine': (-40, 0, 6), 'jambe_d': (-6, 0, 6), 'jambe_g': (8, 0, -6), 'tibia_g': (-8, 0, 0), 'tibia_d': (-6, 0, 0)}
    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, g), (1.0, M(g, {'tete': (0, 16, 8), 'cloche': (10, 0, 6), 'chaine': (0, 0, 10)})), (2.0, M(g, {'tete': (0, -16, -8), 'cloche': (-10, 0, -6), 'corps': (4, 0, 0), 'chaine': (0, 0, -10)})), (3.0, g)], 'rotation', 'catmullrom', bones=ALL)
    a = m.anim('marche', 1.2, 'loop')
    P(a, [(0, pas(g, 1, M, 26)), (0.6, pas(g, -1, M, 26)), (1.2, pas(g, 1, M, 26))], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.3, 1), (0.6, -0.5), (0.9, 1), (1.2, 0)])
    a = m.anim('battant', 1.5, 'once')
    arme = S(g, {'corps': (-12, -40, 0), 'tete': (0, 34, 0), 'bras_d': (160, 0, 30), 'avant_d': (30, 0, 0), 'cloche': (-10, 0, 0)})
    coup = S(g, {'corps': (44, 24, 0), 'tete': (-30, -18, 0), 'bras_d': (60, 0, -10), 'avant_d': (10, 0, 0), 'cloche': (-70, 0, 0), 'jambe_d': (30, 0, 0), 'jambe_g': (-20, 0, 0)})
    P(a, [(0, g), (0.5, arme), (0.68, coup, L), (1.05, coup), (1.5, g)], bones=ALL)
    a = m.anim('glas', 2.2, 'once')
    leve = S(g, {'corps': (-10, 0, 0), 'tete': (14, 0, 0), 'bras_d': (150, 0, -10), 'avant_d': (20, 0, 0), 'cloche': (-140, 0, 0), 'bras_g': (60, 0, -30)})
    cles = [(0, g), (0.6, leve)]
    for i in range(6):
        cles.append((0.85 + 0.18 * i, S(leve, {'cloche': (-140, 0, 38 if i % 2 == 0 else -38), 'tete': (14, 12 if i % 2 == 0 else -12, 0), 'corps': (-10, 0, 6 if i % 2 == 0 else -6)}), L))
    cles.append((2.2, g))
    P(a, cles, bones=ALL)
    a = m.anim('carillon', 2.0, 'once')
    haut = S(g, {'corps': (-22, 0, 0), 'tete': (24, 0, 0), 'bras_d': (140, 0, 46), 'bras_g': (150, 0, -46), 'avant_d': (20, 0, 0), 'avant_g': (20, 0, 0), 'cloche': (-120, 0, 0), 'chaine': (-120, 0, 0)})
    bas = S(g, {'corps': (50, 0, 0), 'tete': (-30, 0, 0), 'bras_d': (50, 0, 10), 'bras_g': (50, 0, -10), 'cloche': (-40, 0, 0), 'jambe_d': (20, 0, 0), 'jambe_g': (20, 0, 0), 'tibia_d': (-44, 0, 0), 'tibia_g': (-44, 0, 0)})
    P(a, [(0, g), (0.65, haut), (0.82, bas, L), (1.45, bas), (2.0, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.65, 2), (0.82, -5), (1.45, -5), (2.0, 0)])
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, g), (0.08, M(g, {'corps': (-20, 12, 8), 'tete': (-12, -12, 10), 'bras_g': (10, 0, -28), 'cloche': (20, 0, 20)}), L), (0.45, g)], bones=ALL)
    a = m.anim('mort', 2.2, 'hold')
    genoux = S(g, {'corps': (34, 0, 0), 'tete': (20, 0, 0), 'jambe_d': (10, 0, 0), 'jambe_g': (10, 0, 0), 'tibia_d': (-100, 0, 0), 'tibia_g': (-100, 0, 0), 'cloche': (-20, 0, 0)})
    sol = S(genoux, {'corps': (82, 0, 14), 'bras_d': (60, 0, 50), 'jambe_d': (-68, 0, 0), 'jambe_g': (-64, 0, 0), 'tibia_d': (-18, 0, 0), 'tibia_g': (-22, 0, 0)})
    P(a, [(0, g), (0.6, genoux), (1.4, sol, L), (2.2, sol)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.6, -7), (1.4, -12), (2.2, -12.5)])
    hauteur(P, a, 'jambe_d', [(0, 0), (0.6, -7), (1.4, -13), (2.2, -13)])
    hauteur(P, a, 'jambe_g', [(0, 0), (0.6, -7), (1.4, -13), (2.2, -13)])
