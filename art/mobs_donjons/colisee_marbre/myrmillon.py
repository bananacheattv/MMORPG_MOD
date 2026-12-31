# -*- coding: utf-8 -*-
"""Myrmillon : gladiateur lourd au grand bouclier. Attaques : taille, ruee du bouclier, fracas (onde)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur, humain, HUM, pas

KEY, TITLE, CLS = 'myrmillon', 'Myrmillon', 'Myrmillon'
ENTITY_CLASS = 'MyrmillonEntity'
VISIBLE_BOX = (3.4, 3.4, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.2, 1.7, 1.7
NOMS = ('Myrmillon', 'Murmillo')
SONS = {'pas': (3, "Des pas lourds et du métal", 'Heavy armoured steps'), 'voix': (2, 'Le Myrmillon grogne', 'The Murmillo growls'), 'taille': (1, 'Un glaive tranche', 'A gladius slashes'), 'ruee': (1, 'Un bouclier charge', 'A shield charges'), 'fracas': (1, "Un bouclier s'abat", 'A shield slams down'), 'eclat': (1, 'Le métal résonne', 'Metal rings'), 'cri': (2, 'Le Myrmillon crie', 'The Murmillo cries'), 'mort': (1, "Le Myrmillon s'effondre", 'The Murmillo collapses'), 'ambiance': (2, 'Une armure grince', 'Armour creaks')}
FRAPPES = {'taille': 0.55, 'ruee': 0.4, 'fracas': 0.65}
L = 'linear'


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co, te, bd, bg, ad, ag = humain(m, 16, POURPRE, BRONZE, BRONZE)
    m.cube(co, 'cuirasse', (-6.5, 25, -4), (13, 9, 8), BRONZE)
    m.cube(co, 'aigle', (-2, 28, -4.6), (4, 4, 1), MARBRE)
    # casque a grille et grande crete
    m.cube(te, 'casque', (-4.5, 36, -4.5), (9, 6, 9), BRONZE)
    m.cube(te, 'visiere', (-4, 33, -4.8), (8, 3, 1), OMBRE)
    for i, x in enumerate((-3, -1, 1, 3)):
        m.cube(te, f'barre{i}', (x - 0.5, 33, -5.2), (1, 3, 1), BRONZE, share='barre')
    m.cube(te, 'rebord', (-6, 36, -6), (12, 1, 12), BRONZE)
    m.cube(te, 'crete_base', (-1, 42, -4), (2, 2, 9), MARBRE)
    m.cube(te, 'crete', (-1, 44, -3), (2, 5, 10), POURPRE)
    m.cube(te, 'crete_queue', (-1, 38, 6), (2, 8, 3), POURPRE)
    # manica (bras droit) et epaulieres
    m.cube(bd, 'epaule_d', (5.5, 30, -3.5), (6, 4, 7), BRONZE)
    m.cube(bg, 'epaule_g', (-11.5, 30, -3.5), (6, 4, 7), BRONZE)
    gl = m.bone('glaive', (8, 18, 0), ad)
    m.cube(gl, 'poignee', (7.5, 17.5, -2), (1, 1, 5), CUIR)
    m.cube(gl, 'garde', (6, 16.5, -3), (4, 3, 1), BRONZE)
    m.cube(gl, 'lame', (7.5, 16.5, -16), (1, 3, 13), MARBRE)
    m.cube(gl, 'pointe', (7.5, 17, -18), (1, 2, 2), MARBRE)
    # scutum : grand bouclier courbe (main gauche)
    sc = m.bone('bouclier', (-8, 19, 0), ag)
    m.cube(sc, 'planche', (-14, 8, -6), (12, 24, 2), POURPRE)
    for k, x in enumerate((-15, -2)):
        m.cube(sc, f'flanc{k}', (x, 8, -5), (1, 24, 2), BRONZE, share='flanc')
    for k, y in enumerate((7, 32)):
        m.cube(sc, f'bord{k}', (-14, y, -6.5), (12, 1, 3), BRONZE, share='bord')
    m.cube(sc, 'umbo', (-10.5, 17, -8), (5, 6, 2), BRONZE)
    m.cube(sc, 'foudre_v', (-8.5, 9, -6.5), (1, 22, 1), MARBRE)
    m.cube(sc, 'foudre_h', (-13, 19.5, -6.5), (10, 1, 1), MARBRE)
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2}


def animations(m):
    M = ek.M
    ALL = HUM + ['glaive', 'bouclier']
    P = poser(('corps', 'tete'))
    g = {'corps': (10, 12, 0), 'tete': (-6, -12, 0), 'bras_d': (10, 0, 16), 'avant_d': (50, 0, 0), 'bras_g': (38, 0, -8), 'avant_g': (44, 0, 0),
         'bouclier': (-82, -10, 0), 'glaive': (-20, 0, 0), 'jambe_d': (-14, 0, 5), 'jambe_g': (20, 0, -5), 'tibia_g': (-20, 0, 0), 'tibia_d': (-8, 0, 0)}
    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, g), (0.75, M(g, {'corps': (3, 0, 0), 'tete': (0, 18, 0)})), (1.5, M(g, {'bras_g': (6, 0, 0), 'avant_d': (10, 0, 0)})), (2.25, M(g, {'corps': (3, 0, 0), 'tete': (0, -18, 0)})), (3.0, g)], 'rotation', 'catmullrom', bones=ALL)
    a = m.anim('marche', 1.1, 'loop')
    P(a, [(0, pas(g, 1, M, 26)), (0.55, pas(g, -1, M, 26)), (1.1, pas(g, 1, M, 26))], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.27, 1.2), (0.55, -0.4), (0.82, 1.2), (1.1, 0)])
    a = m.anim('taille', 1.2, 'once')
    arme = S(g, {'corps': (-10, -44, 0), 'tete': (0, 36, 0), 'bras_d': (160, 0, 40), 'avant_d': (60, 0, 0), 'glaive': (-30, 0, 0)})
    coup = S(g, {'corps': (26, 40, 0), 'tete': (-12, -30, 0), 'bras_d': (50, -30, -20), 'avant_d': (6, 0, 0), 'glaive': (-50, 0, 0), 'jambe_d': (28, 0, 0)})
    P(a, [(0, g), (0.5, arme), (0.68, coup, L), (0.9, coup), (1.2, g)], bones=ALL)
    a = m.anim('ruee', 1.5, 'once')
    ramasse = S(g, {'corps': (26, 26, 0), 'tete': (-16, -20, 0), 'bras_g': (64, 0, 14), 'avant_g': (30, 0, 0), 'bouclier': (-96, -20, 0), 'jambe_d': (-30, 0, 0), 'jambe_g': (40, 0, 0), 'tibia_g': (-50, 0, 0)})
    cours = S(ramasse, {'corps': (40, 26, 0), 'jambe_d': (40, 0, 0), 'jambe_g': (-36, 0, 0), 'tibia_d': (-40, 0, 0), 'tibia_g': (-10, 0, 0)})
    cours2 = S(ramasse, {'corps': (40, 26, 0), 'jambe_d': (-36, 0, 0), 'jambe_g': (40, 0, 0)})
    P(a, [(0, g), (0.55, ramasse), (0.7, cours, L), (0.85, cours2, L), (1.0, cours, L), (1.2, ramasse, L), (1.5, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.55, -3), (1.2, -2), (1.5, 0)])
    a = m.anim('fracas', 2.0, 'once')
    haut = S(g, {'corps': (-22, 0, 0), 'tete': (-8, 0, 0), 'bras_g': (164, 0, 12), 'avant_g': (20, 0, 0), 'bouclier': (-60, 0, 0), 'bras_d': (140, 0, 30)})
    bas = S(g, {'corps': (38, 0, 0), 'tete': (-22, 0, 0), 'bras_g': (48, 0, 24), 'avant_g': (10, 0, 0), 'bouclier': (-58, 0, 0), 'bras_d': (-20, 0, 40), 'jambe_d': (30, 0, 8), 'jambe_g': (36, 0, -8), 'tibia_d': (-70, 0, 0), 'tibia_g': (-64, 0, 0)})
    P(a, [(0, g), (0.8, haut), (1.1, haut), (1.3, bas, L), (1.6, bas), (2.0, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.8, 3), (1.3, -6), (1.6, -6), (2.0, 0)])
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, g), (0.08, M(g, {'corps': (-14, 8, 4), 'tete': (-12, 0, 8), 'bras_g': (-10, 0, -20)}), L), (0.45, g)], bones=ALL)
    a = m.anim('mort', 2.2, 'hold')
    genoux = S(g, {'corps': (10, 0, 0), 'tete': (26, 0, 0), 'bras_d': (0, 0, 24), 'bras_g': (20, 0, -30), 'jambe_d': (8, 0, 0), 'jambe_g': (8, 0, 0), 'tibia_d': (-100, 0, 0), 'tibia_g': (-100, 0, 0), 'bouclier': (-20, 0, -30)})
    sol = S(genoux, {'corps': (78, 0, -8), 'bras_g': (60, 0, -40), 'jambe_d': (-68, 0, 0), 'jambe_g': (-70, 0, 0), 'tibia_d': (-18, 0, 0), 'tibia_g': (-14, 0, 0), 'bouclier': (0, 0, -80)})
    P(a, [(0, g), (0.7, genoux), (1.1, genoux), (1.6, sol, L), (2.2, sol)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.7, -7), (1.6, -11), (2.2, -11.5)])
    hauteur(P, a, 'jambe_d', [(0, 0), (0.7, -7), (1.6, -13), (2.2, -13)])
    hauteur(P, a, 'jambe_g', [(0, 0), (0.7, -7), (1.6, -13), (2.2, -13)])
