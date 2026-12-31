# -*- coding: utf-8 -*-
"""Retiaire : gladiateur au filet et au trident. Attaques : estoc, filet (lance, entrave), moulinet."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur, humain, HUM, pas

KEY, TITLE, CLS = 'retiaire', 'Rétiaire', 'Retiaire'
ENTITY_CLASS = 'RetiaireEntity'
VISIBLE_BOX = (3.0, 3.0, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.4, 1.8, 1.8
NOMS = ('Rétiaire', 'Retiarius')
SONS = {'pas': (3, 'Des sandales frappent le sable', 'Sandals slap the sand'), 'voix': (2, 'Le Rétiaire grogne', 'The Retiarius grunts'), 'estoc': (1, 'Un trident frappe', 'A trident stabs'), 'filet': (1, 'Un filet est lancé', 'A net is cast'), 'moulinet': (1, 'Un trident fauche', 'A trident sweeps'), 'eclat': (1, 'Un filet retombe', 'A net lands'), 'cri': (2, 'Le Rétiaire crie', 'The Retiarius cries'), 'mort': (1, 'Le Rétiaire tombe', 'The Retiarius falls'), 'ambiance': (2, 'Des chaînes tintent', 'Chains clink')}
FRAPPES = {'estoc': 0.55, 'filet': 0.6, 'moulinet': 0.55}
L = 'linear'


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co, te, bd, bg, ad, ag = humain(m, 16, POURPRE, CUIR, CUIR)
    m.cube(te, 'bandeau', (-4, 38, -4), (8, 2, 8), POURPRE)
    m.cube(te, 'cheveux', (-4, 40, -3.5), (8, 2, 8), CRIN)
    m.cube(te, 'barbe', (-3, 33, -4.2), (6, 3, 1), CRIN)
    m.cube(co, 'sangle', (-6.5, 29, -4), (13, 2, 8), CUIR)
    # galerus : la grande epauliere de bronze du retiaire
    m.cube(bg, 'galerus', (-12, 29, -4), (6, 9, 8), BRONZE)
    m.cube(bg, 'galerus_bord', (-13, 36, -5), (7, 4, 10), BRONZE)
    # trident (main droite)
    tr = m.bone('trident', (8, 18, 0), ad)
    m.cube(tr, 'hampe', (7.5, 17.5, -16), (1, 1, 30), CUIR)
    m.cube(tr, 'garde', (4.5, 17.5, -17), (7, 1, 2), BRONZE)
    for i, x in enumerate((4.5, 7.5, 10.5)):
        m.cube(tr, f'dent{i}', (x, 17.5, -24 if i == 1 else -22), (1, 1, 8 if i == 1 else 6), MARBRE)
    # filet (main gauche) : mailles qui pendent
    fi = m.bone('filet', (-8, 18, 0), ag)
    for i in range(4):
        m.cube(fi, f'corde_v{i}', (-11.5 + 2 * i, 6 + i % 2, -3 + i % 2), (1, 12, 1), CUIR, share='cv')
    for k, y in enumerate((8, 11, 14)):
        m.cube(fi, f'corde_h{k}', (-12, y, -3), (8, 1, 1), CUIR, share='ch')
    for i in range(4):
        m.cube(fi, f'plomb{i}', (-12 + 2 * i, 4 + i % 2 * 2, -3 + i % 2), (2, 2, 2), BRONZE, share='plomb')
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2}


def animations(m):
    M = ek.M
    ALL = HUM + ['trident', 'filet']
    P = poser(('corps', 'tete'))
    g = {'corps': (8, -14, 0), 'tete': (-6, 14, 0), 'bras_d': (30, 0, 14), 'avant_d': (52, 0, 0), 'bras_g': (16, 0, -16), 'avant_g': (30, 0, 0),
         'trident': (-80, 0, 0), 'jambe_d': (-12, 0, 4), 'jambe_g': (18, 0, -4), 'tibia_g': (-16, 0, 0), 'tibia_d': (-6, 0, 0)}
    a = m.anim('repos', 2.4, 'loop')
    P(a, [(0, g), (0.8, M(g, {'corps': (3, 0, 0), 'filet': (0, 0, 12), 'tete': (0, 14, 0)})), (1.6, M(g, {'filet': (0, 0, -10), 'tete': (0, -14, 0), 'avant_d': (8, 0, 0)})), (2.4, g)], 'rotation', 'catmullrom', bones=ALL)
    a = m.anim('marche', 0.9, 'loop')
    P(a, [(0, pas(g, 1, M)), (0.45, pas(g, -1, M)), (0.9, pas(g, 1, M))], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.22, 1.2), (0.45, 0), (0.67, 1.2), (0.9, 0)])
    a = m.anim('estoc', 1.1, 'once')
    arme = S(g, {'corps': (-4, -46, 0), 'tete': (0, 40, 0), 'bras_d': (-30, 0, 24), 'avant_d': (110, 0, 0), 'trident': (-80, 0, 0)})
    coup = S(g, {'corps': (22, 30, 0), 'tete': (-10, -24, 0), 'bras_d': (92, 0, -6), 'avant_d': (4, 0, 0), 'trident': (-96, 0, 0), 'jambe_d': (34, 0, 0), 'jambe_g': (-26, 0, 0), 'bras_g': (-30, 0, -40)})
    P(a, [(0, g), (0.45, arme), (0.6, coup, L), (0.82, coup), (1.1, g)], bones=ALL)
    a = m.anim('filet', 1.5, 'once')
    elan = S(g, {'corps': (-10, 52, 0), 'tete': (0, -46, 0), 'bras_g': (60, 0, -90), 'avant_g': (30, 0, 0), 'filet': (0, 0, -70)})
    jet = S(g, {'corps': (24, -40, 0), 'tete': (-6, 30, 0), 'bras_g': (110, 0, 4), 'avant_g': (0, 0, 0), 'filet': (-80, 0, 0), 'jambe_g': (30, 0, 0), 'jambe_d': (-22, 0, 0)})
    P(a, [(0, g), (0.55, elan), (0.75, S(elan, {'filet': (0, 90, -90)}), L), (0.9, jet, L), (1.15, jet), (1.5, g)], bones=ALL)
    a = m.anim('moulinet', 1.4, 'once')
    charge = S(g, {'corps': (4, -80, 0), 'tete': (0, 60, 0), 'bras_d': (70, 0, 80), 'avant_d': (20, 0, 0), 'trident': (-90, 0, 0), 'bras_g': (30, 0, -60)})
    fauche = S(charge, {'corps': (14, 70, 0), 'tete': (0, -50, 0), 'bras_d': (80, -60, 30)})
    P(a, [(0, g), (0.55, charge), (0.8, fauche, L), (1.0, fauche), (1.4, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.55, -2), (0.8, -2), (1.4, 0)])
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, g), (0.08, M(g, {'corps': (-20, 12, 6), 'tete': (-14, -10, 8), 'bras_g': (10, 0, -30), 'bras_d': (10, 0, 24)}), L), (0.45, g)], bones=ALL)
    a = m.anim('mort', 2.0, 'hold')
    genoux = S(g, {'corps': (16, 0, 0), 'tete': (24, 0, 0), 'bras_d': (0, 0, 20), 'avant_d': (10, 0, 0), 'bras_g': (0, 0, -20), 'jambe_d': (10, 0, 0), 'jambe_g': (10, 0, 0), 'tibia_d': (-100, 0, 0), 'tibia_g': (-100, 0, 0), 'trident': (-20, 0, 0)})
    sol = S(genoux, {'corps': (80, 0, 10), 'jambe_d': (-70, 0, 0), 'jambe_g': (-66, 0, 0), 'tibia_d': (-16, 0, 0), 'tibia_g': (-20, 0, 0)})
    P(a, [(0, g), (0.6, genoux), (1.3, sol, L), (2.0, sol)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.6, -7), (1.3, -12), (2.0, -12.5)])
    hauteur(P, a, 'jambe_d', [(0, 0), (0.6, -7), (1.3, -13), (2.0, -13)])
    hauteur(P, a, 'jambe_g', [(0, 0), (0.6, -7), (1.3, -13), (2.0, -13)])
