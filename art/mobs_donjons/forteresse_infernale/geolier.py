#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Geolier : colosse a tete encagee, trousseau de cles et boulet enchaine. Brute.
Attaques : boulet (abattement), grappin (chaine qui ramene la proie), cage (barreaux de feu qui jaillissent autour de la proie)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'geolier', 'Geôlier', 'Geolier'
ENTITY_CLASS = 'GeolierEntity'
VISIBLE_BOX = (3.0, 3.2, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.2, 1.7, 1.7
NOMS = ('Geôlier', 'Jailer')
SONS = {'pas': (3, 'Des pas lourds tintent', 'Heavy clanking steps'), 'gronde': (2, 'Le Geôlier gronde', 'The Jailer growls'),
        'boulet': (1, 'Le boulet fracasse le sol', 'The ball smashes down'), 'chaine': (1, 'Une chaîne fuse', 'A chain lashes out'),
        'accroche': (1, 'Le crochet mord', 'The hook bites'), 'cage': (1, 'Des barreaux jaillissent', 'Bars burst out'),
        'cri': (2, 'Le Geôlier grogne', 'The Jailer grunts'), 'mort': (1, "Le Geôlier s'écroule", 'The Jailer collapses'),
        'ambiance': (2, 'Des clés tintent', 'Keys jingle')}
FRAPPES = {'boulet': 0.8, 'grappin': 0.6, 'cage': 0.9}


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 16, 0), 'racine')
    m.cube(co, 'bassin', (-7, 14, -4), (14, 5, 9), CUIR)
    m.cube(co, 'ventre', (-8, 19, -5.5), (16, 8, 11), PEAU)
    m.cube(co, 'torse', (-10, 27, -6), (20, 11, 12), SOMBRE)
    m.cube(co, 'ceinture', (-8.5, 18, -6), (17, 2, 12), FER)
    m.cube(co, 'boucle', (-2, 17, -6.6), (4, 4, 1), LAITON)
    for i, x in enumerate((-8, 4)):
        m.cube(co, f'sangle{i}', (x, 27, -6.5), (4, 11, 1), CUIR, share='sangle')
    m.cube(co, 'forge', (-3, 30, -6.8), (6, 5, 1), BRAISE)
    for i, x in enumerate((-2, 0, 2)):
        m.cube(co, f'grille{i}', (x - 0.5, 30, -7.2), (1, 5, 0.5), FER, share='grille')
    cl = m.bone('cles', (7, 18, -5), co)
    m.cube(cl, 'anneau', (5, 15, -7), (4, 3, 1), LAITON)
    for i, x in enumerate((5, 6.5, 8)):
        m.cube(cl, f'cle{i}', (x, 10, -7), (1, 5, 1), LAITON, share='cle')
    te = m.bone('tete', (0, 38, -2), co)
    m.cube(te, 'crane', (-5, 38, -7), (10, 9, 9), PEAU)
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'oeil_{side}', (2 * sx - 1, 43, -7.6), (2, 1, 1), YEUX, share='oeil')
    for i, x in enumerate((-6, -3, 0, 3, 5)):
        m.cube(te, f'barreau{i}', (x, 38, -8.5), (1, 10, 1), FER, share='barreau')
    m.cube(te, 'haut_cage', (-6, 48, -8.5), (12, 2, 12), FER_R)
    m.cube(te, 'col', (-6.5, 37, -8.5), (13, 2, 12), FER)
    m.cube(te, 'pic', (-1, 50, -3), (2, 4, 2), FER)
    for side, sx in (('d', 1), ('g', -1)):
        br = m.bone(f'bras_{side}', (12 * sx, 35, 0), co)
        m.cube(br, f'epaule_{side}', (13 * sx - 5, 33, -5.5), (10, 6, 11), FER_R, share='epaule')
        m.cube(br, f'haut_{side}', (13 * sx - 3, 23, -3), (6, 11, 6), PEAU, share='haut')
        av = m.bone(f'avant_{side}', (13 * sx, 23, 0), br)
        m.cube(av, f'av_{side}', (13 * sx - 3.5, 13, -3.5), (7, 11, 7), SOMBRE, share='av')
        m.cube(av, f'fers_{side}', (13 * sx - 4, 17, -4), (8, 3, 8), FER, share='fers')
        m.cube(av, f'poing_{side}', (13 * sx - 3.5, 8, -4), (7, 6, 8), PEAU, share='poing')
        j = m.bone(f'jambe_{side}', (4.5 * sx, 15, 0), 'racine')
        m.cube(j, f'cuisse_{side}', (4.5 * sx - 3, 7, -3), (6, 9, 6), CUIR, share='cuisse')
        b = m.bone(f'mollet_{side}', (4.5 * sx, 8, 0), j)
        m.cube(b, f'mol_{side}', (4.5 * sx - 3, 3, -3), (6, 6, 6), FER, share='mol')
        m.cube(b, f'pied_{side}', (4.5 * sx - 3.5, 0, -6), (7, 4, 10), FER_R, share='pied')
    ch = m.bone('chaine', (13, 10, 0), 'avant_d')
    for i in range(4):
        m.cube(ch, f'maillon{i}', (12, 7 - 2.5 * i + 0.0, -1 if i % 2 else -0.5), (2, 3, 1 + (i % 2)), FER, share=None)
    bo = m.bone('boulet', (13, 0, 0), ch)
    m.cube(bo, 'boule', (9, -7, -4), (8, 8, 8), FER_R)
    for i, (o, s) in enumerate((((12, -10, -1), (2, 3, 2)), ((6, -4, -1), (3, 2, 2)), ((17, -4, -1), (3, 2, 2)), ((12, -4, -7), (2, 2, 3)), ((12, -4, 4), (2, 2, 3)))):
        m.cube(bo, f'pointe{i}', o, s, BRAISE)
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2, "machoire": 3, "queue": 4}


def animations(m):
    M = ek.M
    L = 'linear'
    ALL = ['corps', 'tete', 'cles', 'bras_d', 'bras_g', 'avant_d', 'avant_g', 'chaine', 'boulet', 'jambe_d', 'jambe_g', 'mollet_d', 'mollet_g']
    P = poser(('corps', 'tete'))
    g = {'corps': (6, 0, 0), 'bras_d': (4, 0, 8), 'bras_g': (4, 0, -8), 'avant_d': (16, 0, 0), 'avant_g': (16, 0, 0)}
    a = m.anim('repos', 2.6, 'loop')
    P(a, [(0, g), (0.65, M(g, {'corps': (3, 0, 0), 'tete': (0, 14, 0), 'cles': (16, 0, 8), 'chaine': (8, 0, 0)})), (1.3, g),
          (1.95, M(g, {'corps': (3, 0, 0), 'tete': (0, -14, 0), 'cles': (-16, 0, -8), 'chaine': (-8, 0, 0)})), (2.6, g)], 'rotation', 'catmullrom', bones=ALL)
    a = m.anim('marche', 1.2, 'loop')
    p1 = M(g, {'jambe_d': (28, 0, 0), 'jambe_g': (-28, 0, 0), 'mollet_g': (-30, 0, 0), 'bras_d': (-22, 0, 0), 'bras_g': (22, 0, 0), 'corps': (4, 8, -4), 'cles': (30, 0, 0), 'chaine': (20, 0, 0)})
    p2 = M(g, {'jambe_g': (28, 0, 0), 'jambe_d': (-28, 0, 0), 'mollet_d': (-30, 0, 0), 'bras_g': (-22, 0, 0), 'bras_d': (22, 0, 0), 'corps': (4, -8, 4), 'cles': (-30, 0, 0), 'chaine': (-20, 0, 0)})
    P(a, [(0, p1), (0.6, p2), (1.2, p1)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.3, 1.2), (0.6, 0), (0.9, 1.2), (1.2, 0)])
    a = m.anim('boulet', 1.7, 'once')
    leve = S(g, {'corps': (-18, 20, 0), 'bras_d': (170, 0, 10), 'avant_d': (20, 0, 0), 'chaine': (-60, 0, 0), 'boulet': (-30, 0, 0), 'bras_g': (60, 0, -30)})
    frap = S(g, {'corps': (34, -14, 0), 'bras_d': (60, 0, -6), 'avant_d': (0, 0, 0), 'chaine': (30, 0, 0), 'bras_g': (-20, 0, -30), 'jambe_d': (30, 0, 0), 'mollet_d': (-30, 0, 0)})
    P(a, [(0, g), (0.6, leve), (0.8, frap, L), (1.15, frap), (1.7, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.6, 1.5), (0.8, -3), (1.15, -3), (1.7, 0)])
    a = m.anim('grappin', 1.5, 'once')
    arme = S(g, {'corps': (-6, 40, 0), 'bras_d': (-60, 0, 30), 'avant_d': (60, 0, 0), 'chaine': (50, 0, 0), 'bras_g': (70, 0, -20)})
    jette = S(g, {'corps': (18, -30, 0), 'bras_d': (90, 0, 0), 'avant_d': (0, 0, 0), 'chaine': (-90, 0, 0), 'bras_g': (-30, 0, -30)})
    P(a, [(0, g), (0.45, arme), (0.6, jette, L), (0.95, jette), (1.15, S(arme, {'corps': (-14, 24, 0)}), L), (1.5, g)], bones=ALL)
    a = m.anim('cage', 2.0, 'once')
    haut = S(g, {'corps': (-20, 0, 0), 'tete': (-16, 0, 0), 'bras_d': (150, 0, 24), 'bras_g': (150, 0, -24), 'avant_d': (30, 0, 0), 'avant_g': (30, 0, 0)})
    sol = S(g, {'corps': (40, 0, 0), 'bras_d': (50, 0, 10), 'bras_g': (50, 0, -10), 'avant_d': (0, 0, 0), 'avant_g': (0, 0, 0), 'jambe_d': (36, 0, 0), 'jambe_g': (36, 0, 0), 'mollet_d': (-60, 0, 0), 'mollet_g': (-60, 0, 0)})
    P(a, [(0, g), (0.65, haut), (0.9, sol, L), (1.45, sol), (2.0, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.65, 1.5), (0.9, -4), (1.45, -4), (2.0, 0)])
    a = m.anim('degats', 0.5, 'once')
    c = M(g, {'corps': (-18, 8, 6), 'tete': (-16, -16, 8), 'bras_d': (24, 0, 20), 'bras_g': (24, 0, -20), 'cles': (30, 0, 0)})
    P(a, [(0, g), (0.08, c, L), (0.25, M(c, {'corps': (8, -8, -4)})), (0.5, g)], bones=ALL)
    a = m.anim('mort', 2.4, 'hold')
    genoux = S(g, {'jambe_d': (10, 0, 0), 'jambe_g': (10, 0, 0), 'mollet_d': (-90, 0, 0), 'mollet_g': (-90, 0, 0), 'tete': (30, 0, 10), 'bras_d': (0, 0, 20), 'bras_g': (0, 0, -20)})
    face = S(genoux, {'corps': (74, 0, 0), 'bras_d': (120, 0, 30), 'bras_g': (120, 0, -30), 'tete': (-30, 20, 0), 'chaine': (-60, 0, 0)})
    P(a, [(0, g), (0.7, genoux), (1.4, face, L), (2.4, face)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.7, -7), (1.4, -9), (2.4, -9)])
