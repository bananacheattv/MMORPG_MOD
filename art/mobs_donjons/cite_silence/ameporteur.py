# -*- coding: utf-8 -*-
"""Ameporteur : porteur de lanterne d'ames. Attaques : balancier (lanterne), ames (tirs chercheurs), veillee (colonnes d'ame)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'ameporteur', 'Âmeporteur', 'Ameporteur'
ENTITY_CLASS = 'AmeporteurEntity'
VISIBLE_BOX = (3.2, 3.6, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 1.9, 1.5, 1.5
NOMS = ('Âmeporteur', 'Soulbearer')
SONS = {'pas': (3, 'Un pas traînant', 'A dragging step'), 'voix': (2, 'Le porteur soupire', 'The bearer sighs'), 'balancier': (1, 'La lanterne fend l’air', 'The lantern swings'), 'ames': (1, "Des âmes s'échappent", 'Souls escape'), 'veillee': (1, "Les âmes s'élèvent", 'Souls rise'), 'eclat': (1, 'Une âme éclate', 'A soul bursts'), 'cri': (2, 'Le porteur geint', 'The bearer groans'), 'mort': (1, 'La lanterne se brise', 'The lantern shatters'), 'ambiance': (2, 'La lanterne grince', 'The lantern creaks')}
FRAPPES = {'balancier': 0.65, 'ames': 0.7, 'veillee': 0.85}
L = 'linear'


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 16, 0), 'racine')
    m.cube(co, 'robe_bas', (-6, 6, -4), (12, 10, 8), TOILE)
    m.cube(co, 'torse', (-5, 16, -3.5), (10, 11, 7), ARDOISE)
    m.cube(co, 'ceinture', (-5.5, 15, -4.5), (11, 2, 9), BRONZE)
    m.cube(co, 'etole', (-2, 8, -4.6), (4, 18, 1), VOILE)
    m.cube(co, 'sceau', (-1, 21, -5), (2, 3, 1), AME)
    m.cube(co, 'bosse', (-5, 21, 2), (10, 9, 6), TOILE)
    m.cube(co, 'cage', (-3, 30, 3), (6, 5, 4), BRONZE)
    m.cube(co, 'captive', (-2, 31, 7), (4, 3, 1), AME)
    te = m.bone('tete', (0, 27, -2), co)
    m.cube(te, 'crane', (-3.5, 27, -6), (7, 7, 7), OS)
    m.cube(te, 'orbites', (-3, 30, -6.4), (6, 2, 1), NOIR)
    m.cube(te, 'machoire', (-2.5, 26, -6.5), (5, 2, 3), OS)
    m.cube(te, 'capuche', (-4.5, 34, -6.5), (9, 2, 9), ARDOISE)
    m.cube(te, 'nuque', (-4.5, 27, 1), (9, 7, 2), ARDOISE)
    for side, sx in (('d', 1), ('g', -1)):
        x = lambda x0, w: x0 if sx > 0 else -x0 - w
        m.cube(te, f'oeil_{side}', (x(1, 2), 30, -6.8), (2, 2, 1), YEUX, share='oeil')
        m.cube(te, f'joue_{side}', (x(3.5, 1), 27, -6), (1, 7, 7), ARDOISE, share='joue')
        br = m.bone(f'bras_{side}', (6.5 * sx, 26, 0), co)
        m.cube(br, f'manche_{side}', (x(5, 4), 17, -2), (4, 10, 4), TOILE, share='manche')
        av = m.bone(f'avant_{side}', (7 * sx, 18, 0), br)
        m.cube(av, f'poignet_{side}', (x(5.5, 3), 11, -1.5), (3, 7, 3), OS, share='poignet')
        j = m.bone(f'jambe_{side}', (3 * sx, 8, 0), 'racine')
        m.cube(j, f'pied_{side}', (x(1.5, 4), 0, -4), (4, 8, 6), ARDOISE, share='pied')
    # la lanterne pend a la main droite au bout d'une chaine
    ch = m.bone('chaine', (7, 11, 0), 'avant_d')
    for k in range(3):
        m.cube(ch, f'maillon{k}', (6.5, 9 - 2 * k, -0.5), (1, 2, 1), FER, share='maillon')
    la = m.bone('lanterne', (7, 5, 0), ch)
    m.cube(la, 'toit', (4, 4, -3), (6, 1, 6), BRONZE)
    m.cube(la, 'flamme', (5.5, -1, -1.5), (3, 4, 3), AME)
    m.cube(la, 'fond', (4, -3, -3), (6, 1, 6), BRONZE)
    for k, (dx, dz) in enumerate(((4, -3), (9, -3), (4, 2), (9, 2))):
        m.cube(la, f'barreau{k}', (dx, -2, dz), (1, 6, 1), FER, share='barreau')
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2}


def animations(m):
    M = ek.M
    ALL = ['corps', 'tete', 'bras_d', 'bras_g', 'avant_d', 'avant_g', 'jambe_d', 'jambe_g', 'chaine', 'lanterne']
    P = poser(('corps', 'tete'))
    g = {'corps': (10, 0, 0), 'tete': (-6, 0, 0), 'bras_d': (30, 0, 14), 'bras_g': (6, 0, -8), 'avant_d': (40, 0, 0), 'avant_g': (16, 0, 0), 'chaine': (-78, 0, -8), 'lanterne': (6, 0, 0)}
    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, M(g, {'chaine': (10, 0, 0)})), (0.75, M(g, {'tete': (0, 18, 6), 'lanterne': (0, 20, 0)})), (1.5, M(g, {'chaine': (-10, 0, 0), 'corps': (4, 0, 0)})),
          (2.25, M(g, {'tete': (0, -18, -6), 'lanterne': (0, -20, 0)})), (3.0, M(g, {'chaine': (10, 0, 0)}))], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (1.5, 0.7), (3.0, 0)])
    a = m.anim('marche', 1.3, 'loop')
    mk = lambda s: M(g, {'jambe_d': (26 * s, 0, 0), 'jambe_g': (-26 * s, 0, 0), 'bras_g': (20 * s, 0, 0), 'chaine': (18 * s, 0, 0), 'lanterne': (10 * s, 0, 0), 'corps': (2, 5 * s, 4 * s)})
    P(a, [(0, mk(1)), (0.65, mk(-1)), (1.3, mk(1))], bones=ALL)
    hauteur(P, a, 'corps', [(0, -0.4), (0.33, 0.9), (0.65, -0.4), (0.98, 0.9), (1.3, -0.4)])
    a = m.anim('balancier', 1.5, 'once')
    arme = S(g, {'corps': (-8, -46, 0), 'bras_d': (30, 0, 110), 'avant_d': (10, 0, 0), 'chaine': (-20, 0, 40), 'lanterne': (0, 0, 20)})
    coup = S(g, {'corps': (18, 56, 0), 'bras_d': (96, 0, -20), 'avant_d': (0, 0, 0), 'chaine': (-10, 0, -30), 'lanterne': (0, 0, -20)})
    P(a, [(0, g), (0.52, arme), (0.66, coup, L), (1.0, coup), (1.5, g)], bones=ALL)
    a = m.anim('ames', 1.8, 'once')
    tend = S(g, {'corps': (-10, 0, 0), 'tete': (-16, 0, 0), 'bras_d': (100, 0, 6), 'avant_d': (20, 0, 0), 'chaine': (-100, 0, -8), 'bras_g': (80, 0, -30), 'avant_g': (30, 0, 0)})
    ouvre = S(tend, {'corps': (16, 0, 0), 'lanterne': (30, 0, 0), 'bras_g': (60, 0, -70)})
    P(a, [(0, g), (0.55, tend), (0.71, ouvre, L), (1.2, ouvre), (1.8, g)], bones=ALL)
    P(a, [(0, {'lanterne': (1, 1, 1)}), (0.71, {'lanterne': (1.5, 1.5, 1.5)}), (1.2, {'lanterne': (1, 1, 1)}), (1.8, {'lanterne': (1, 1, 1)})], 'scale', bones=['lanterne'])
    a = m.anim('veillee', 2.2, 'once')
    leve = S(g, {'corps': (-18, 0, 0), 'tete': (-28, 0, 0), 'bras_d': (175, 0, 6), 'avant_d': (0, 0, 0), 'chaine': (-165, 0, -8), 'bras_g': (140, 0, -30), 'avant_g': (20, 0, 0)})
    pose = S(g, {'corps': (30, 0, 0), 'tete': (10, 0, 0), 'bras_d': (50, 0, 0), 'avant_d': (0, 0, 0), 'chaine': (-50, 0, 0), 'bras_g': (50, 0, -20)})
    P(a, [(0, g), (0.65, leve), (0.86, pose, L), (1.6, pose), (2.2, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.65, 1.5), (0.86, -2.5), (1.6, -2.5), (2.2, 0)])
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, g), (0.08, M(g, {'corps': (-14, 8, 6), 'tete': (-12, -10, 8), 'chaine': (30, 0, 20)}), L), (0.45, g)], bones=ALL)
    a = m.anim('mort', 2.2, 'hold')
    genoux = S(g, {'corps': (24, 0, 0), 'tete': (30, 0, 0), 'jambe_d': (-50, 0, 0), 'jambe_g': (-50, 0, 0), 'chaine': (-40, 0, 20)})
    tas = S(genoux, {'corps': (82, 0, 10), 'tete': (30, 40, 30), 'bras_d': (120, 0, 40), 'bras_g': (80, 0, -46), 'chaine': (-110, 0, 30), 'lanterne': (40, 0, 40)})
    P(a, [(0, g), (0.7, genoux), (1.5, tas, L), (2.2, tas)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.7, -5), (1.5, -10), (2.2, -10.5)])
