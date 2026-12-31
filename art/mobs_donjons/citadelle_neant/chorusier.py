# -*- coding: utf-8 -*-
"""Chorusier : creature de chorus. Attaques : fruits (tirs en cloche), racines (eruptions), floraison (mare de spores)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'chorusier', 'Chorusier', 'Chorusier'
ENTITY_CLASS = 'ChorusierEntity'
VISIBLE_BOX = (3.4, 3.6, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.0, 1.6, 1.6
NOMS = ('Chorusier', 'Chorus Creeper')
SONS = {'pas': (3, 'Des racines glissent', 'Roots drag'), 'voix': (2, 'Le chorus craque', 'Chorus creaks'), 'fruits': (1, 'Des fruits sont lancés', 'Fruits are hurled'), 'racines': (1, 'Des racines percent le sol', 'Roots pierce the ground'), 'floraison': (1, 'Une fleur éclot', 'A flower blooms'), 'eclat': (1, 'Un fruit éclate', 'A fruit bursts'), 'cri': (2, 'Le chorus grince', 'The chorus screeches'), 'mort': (1, 'Le chorus se brise', 'The chorus snaps'), 'ambiance': (2, 'Un bois creux résonne', 'Hollow wood echoes')}
FRAPPES = {'fruits': 0.6, 'racines': 0.75, 'floraison': 0.7}
L = 'linear'
PIEDS = [('pied_a', 1, -1), ('pied_b', -1, -1), ('pied_c', 1, 1), ('pied_e', -1, 1)]


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    for name, sx, sz in PIEDS:
        p = m.bone(name, (3 * sx, 10, 3 * sz), 'racine')
        m.cube(p, f'{name}_a', (3 * sx - 2, 4, 3 * sz - 2), (4, 7, 4), CHORUS, share='pa')
        m.cube(p, f'{name}_b', (6 * sx - 1.5, 0, 6 * sz - 1.5), (3, 5, 3), OBSI, share='pb')
    co = m.bone('corps', (0, 10, 0), 'racine')
    m.cube(co, 'tronc', (-4, 9, -4), (8, 12, 8), CHORUS)
    m.cube(co, 'noeud', (-5, 21, -5), (10, 7, 10), CHORUS)
    m.cube(co, 'fente', (-1, 12, -4.6), (2, 9, 1), FEU)
    te = m.bone('tete', (0, 28, 0), co)
    m.cube(te, 'tige', (-2.5, 28, -2.5), (5, 4, 5), CHORUS)
    m.cube(te, 'bulbe', (-6, 31, -6), (12, 10, 12), END)
    m.cube(te, 'coeur', (-3, 33, -6.6), (6, 6, 1), NOIR)
    m.cube(te, 'oeil', (-1.5, 34.5, -7), (3, 3, 1), YEUX)
    for k, (dx, dz) in enumerate(((-8, -3), (6, -3), (-3, -8), (-3, 6))):
        flat = (2, 8, 6) if k < 2 else (6, 8, 2)
        m.cube(te, f'petale{k}', (dx, 36, dz), flat, PURPUR)
    for side, sx in (('d', 1), ('g', -1)):
        x = lambda x0, w: x0 if sx > 0 else -x0 - w
        br = m.bone(f'bras_{side}', (5 * sx, 24, 0), co)
        m.cube(br, f'branche_{side}', (x(5, 8), 22.5, -1.5), (8, 3, 3), CHORUS, share='br')
        av = m.bone(f'avant_{side}', (13 * sx, 24, 0), br)
        m.cube(av, f'tombe_{side}', (x(11.5, 3), 13, -1.5), (3, 11, 3), CHORUS, share='tb')
        m.cube(av, f'fruit_{side}', (x(10, 6), 8, -3), (6, 6, 6), PURPUR, share='fr')
        m.cube(av, f'lueur_{side}', (x(12, 2), 10, -3.6), (2, 2, 1), FEU, share='lu')
        m.cube(br, f'bourgeon_{side}', (x(8, 4), 25, -2), (4, 5, 4), END, share='bg')
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2}


def animations(m):
    M = ek.M
    ALL = ['corps', 'tete', 'bras_d', 'bras_g', 'avant_d', 'avant_g'] + [n for n, _, _ in PIEDS]
    P = poser(('corps', 'tete'))
    g = {'corps': (4, 0, 0), 'tete': (0, 0, 0), 'bras_d': (0, 0, 16), 'bras_g': (0, 0, -16), 'avant_d': (10, 0, -10), 'avant_g': (10, 0, 10)}
    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, g), (0.75, M(g, {'corps': (0, 0, 5), 'tete': (0, 14, -10), 'bras_d': (0, 0, 8)})), (1.5, g), (2.25, M(g, {'corps': (0, 0, -5), 'tete': (0, -14, 10), 'bras_g': (0, 0, -8)})), (3.0, g)], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (1.5, 0.8), (3.0, 0)])
    a = m.anim('marche', 0.9, 'loop')

    def pas(s):
        d = {n: (26 * s * sx * sz, 0, 0) for n, sx, sz in PIEDS}
        return M(g, d, {'corps': (6, 8 * s, 5 * s), 'tete': (0, -10 * s, -6 * s), 'bras_d': (20 * s, 0, 0), 'bras_g': (-20 * s, 0, 0)})
    P(a, [(0, pas(1)), (0.45, pas(-1)), (0.9, pas(1))], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.22, 1.2), (0.45, 0), (0.67, 1.2), (0.9, 0)])
    a = m.anim('fruits', 1.6, 'once')
    arme = S(g, {'corps': (-20, 0, 0), 'bras_d': (-40, 0, 90), 'bras_g': (-40, 0, -90), 'avant_d': (60, 0, 0), 'avant_g': (60, 0, 0)})
    jet = S(g, {'corps': (28, 0, 0), 'tete': (10, 0, 0), 'bras_d': (100, 0, 30), 'bras_g': (100, 0, -30), 'avant_d': (0, 0, 0), 'avant_g': (0, 0, 0)})
    P(a, [(0, g), (0.46, arme), (0.61, jet, L), (1.05, jet), (1.6, g)], bones=ALL)
    a = m.anim('racines', 2.0, 'once')
    haut = S(g, {'corps': (-14, 0, 0), 'tete': (-24, 0, 0), 'bras_d': (20, 0, 110), 'bras_g': (20, 0, -110)})
    plante = S(g, {'corps': (44, 0, 0), 'tete': (20, 0, 0), 'bras_d': (60, 0, 10), 'bras_g': (60, 0, -10), 'avant_d': (0, 0, 0), 'avant_g': (0, 0, 0)})
    P(a, [(0, g), (0.55, haut), (0.76, plante, L), (1.5, plante), (2.0, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.55, 3), (0.76, -4), (1.5, -4), (2.0, 0)])
    a = m.anim('floraison', 1.8, 'once')
    ferme = S(g, {'corps': (20, 0, 0), 'tete': (30, 0, 0), 'bras_d': (60, 0, -30), 'bras_g': (60, 0, 30)})
    eclot = S(g, {'corps': (-18, 0, 0), 'tete': (-30, 0, 0), 'bras_d': (0, 0, 80), 'bras_g': (0, 0, -80)})
    P(a, [(0, g), (0.55, ferme), (0.71, eclot, L), (1.25, eclot), (1.8, g)], bones=ALL)
    P(a, [(0, {'tete': (1, 1, 1)}), (0.55, {'tete': (0.75, 0.75, 0.75)}), (0.71, {'tete': (1.35, 1.2, 1.35)}), (1.25, {'tete': (1.25, 1.15, 1.25)}), (1.8, {'tete': (1, 1, 1)})], 'scale', bones=['tete'])
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, g), (0.08, M(g, {'corps': (-14, 10, 8), 'tete': (-18, -12, 12)}), L), (0.45, g)], bones=ALL)
    a = m.anim('mort', 2.0, 'hold')
    plie = S(g, {'corps': (30, 0, 20), 'tete': (40, 0, 30), 'bras_d': (0, 0, -20), 'bras_g': (0, 0, -60)})
    tas = S(plie, {'corps': (84, 0, 14), 'tete': (30, 40, 40), 'pied_a': (-40, 0, 0), 'pied_b': (-40, 0, 0), 'pied_c': (50, 0, 0), 'pied_e': (50, 0, 0)})
    P(a, [(0, g), (0.6, plie), (1.3, tas, L), (2.0, tas)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.6, -2), (1.3, -8), (2.0, -8.5)])
