# -*- coding: utf-8 -*-
"""Plumacier : grande plume animee qui sautille sur sa pointe d'or. Rapide. Attaques : estoc, rature (ruee), calligraphie (couronne de plumes)."""
import math
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'plumacier', 'Plumacier', 'Plumacier'
ENTITY_CLASS = 'PlumacierEntity'
VISIBLE_BOX = (2.0, 2.8, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.6, 2.0, 2.0
NOMS = ('Plumacier', 'Quillblade')
SONS = {'pas': (3, 'Une plume gratte', 'A quill scratches'), 'voix': (2, 'Le Plumacier murmure', 'The Quillblade whispers'), 'estoc': (1, 'Une pointe perce', 'A nib stabs'), 'rature': (1, 'Une plume raye le sol', 'A quill slashes'), 'calligraphie': (1, 'Des plumes jaillissent', 'Feathers burst out'), 'eclat': (1, 'Une plume se plante', 'A feather sticks'), 'cri': (2, 'Le Plumacier crie', 'The Quillblade cries'), 'mort': (1, 'Le Plumacier se défait', 'The Quillblade falls apart'), 'ambiance': (2, 'Des pages bruissent', 'Pages rustle')}
FRAPPES = {'estoc': 0.45, 'rature': 0.55, 'calligraphie': 0.7}
L = 'linear'


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 10, 0), 'racine')
    m.cube(co, 'pointe', (-0.5, 0, -0.5), (1, 4, 1), LUEUR)
    m.cube(co, 'bec', (-2, 4, -1), (4, 4, 2), OR)
    m.cube(co, 'bec2', (-3, 8, -1.5), (6, 3, 3), OR)
    m.cube(co, 'bague', (-2.5, 11, -2.5), (5, 2, 5), CUIR)
    m.cube(co, 'hampe', (-1.5, 13, -1.5), (3, 16, 3), PARCH)
    te = m.bone('tete', (0, 29, 0), co)
    m.cube(te, 'masque', (-4, 27, -3), (8, 8, 6), BLEU)
    m.cube(te, 'front', (-4.5, 34, -3.5), (9, 2, 7), OR)
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'oeil_{side}', (2 * sx - 1, 30, -3.6), (2, 3, 1), YEUX, share='oeil')
    pa = m.bone('panache', (0, 36, 0), te)
    m.cube(pa, 'rachis', (-0.5, 36, -0.5), (1, 14, 1), OR)
    for i, (y, w) in enumerate(((36, 5), (40, 6), (44, 5), (48, 3))):
        m.cube(pa, f'barbeg{i}', (-w - 0.5, y + 1, 0), (w, 3, 1), PLUME)
        m.cube(pa, f'barbed{i}', (0.5, y, 0), (w, 3, 1), PLUME)
    m.cube(pa, 'cime', (-1.5, 50, 0), (3, 4, 1), LUEUR)
    for side, sx in (('d', 1), ('g', -1)):
        a = m.bone(f'aile_{side}', (2 * sx, 24, 0), co)
        x = lambda x0, w: x0 if sx > 0 else -x0 - w
        for k, (dx, y, h) in enumerate(((2, 18, 8), (5, 15, 10), (8, 13, 9))):
            m.cube(a, f'pl_{side}{k}', (x(dx, 3), y, 0.5 + 0.2 * k), (3, h, 1), PLUME, share=f'pl{k}')
            m.cube(a, f'pt_{side}{k}', (x(dx + 1, 1), y - 3, 0.5 + 0.2 * k), (1, 3, 1), OR, share='pt')
    r = m.bone('ruban', (0, 12, 2), co)
    m.cube(r, 'r1', (-1, 5, 2.5), (2, 7, 1), CUIR)
    m.cube(r, 'r2', (-1.5, 3, 2.5), (3, 2, 1), CUIR)
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2, "panache": 3}


def animations(m):
    M = ek.M
    ALL = ['corps', 'tete', 'panache', 'aile_d', 'aile_g', 'ruban']
    P = poser(('corps', 'tete', 'panache'))
    g = {'aile_d': (0, 0, 22), 'aile_g': (0, 0, -22)}
    a = m.anim('repos', 2.2, 'loop')
    P(a, [(0, g), (0.55, M(g, {'corps': (4, 30, 7), 'panache': (-6, 0, -8), 'aile_d': (0, 0, 14), 'aile_g': (0, 0, -14)})), (1.1, g),
          (1.65, M(g, {'corps': (4, -30, -7), 'panache': (-6, 0, 8), 'ruban': (18, 0, 0)})), (2.2, g)], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.55, 1.2), (1.1, 0), (1.65, 1.2), (2.2, 0)])
    a = m.anim('marche', 0.6, 'loop')
    p1 = M(g, {'corps': (18, 0, 6), 'panache': (-26, 0, -6), 'aile_d': (30, 0, 30), 'aile_g': (30, 0, -30), 'ruban': (44, 0, 0)})
    p2 = M(g, {'corps': (10, 0, -6), 'panache': (-10, 0, 6), 'aile_d': (-10, 0, 0), 'aile_g': (-10, 0, 0), 'ruban': (20, 0, 0)})
    P(a, [(0, p1), (0.3, p2), (0.6, p1)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.15, 4), (0.3, 0), (0.45, 4), (0.6, 0)])
    a = m.anim('estoc', 1.0, 'once')
    arme = S(g, {'corps': (-38, 0, 0), 'tete': (30, 0, 0), 'aile_d': (-40, 0, 60), 'aile_g': (-40, 0, -60)})
    pique = S(g, {'corps': (92, 0, 0), 'tete': (-60, 0, 0), 'panache': (-16, 0, 0), 'aile_d': (80, 0, 10), 'aile_g': (80, 0, -10)})
    P(a, [(0, g), (0.3, arme), (0.45, pique, L), (0.7, pique), (1.0, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.3, 5), (0.45, 2), (0.7, 2), (1.0, 0)])
    a = m.anim('rature', 1.6, 'once')
    bande = S(g, {'corps': (-22, -70, 0), 'aile_d': (-30, 0, 90), 'aile_g': (-30, 0, -90)})
    cles = [(0, g), (0.7, bande), (0.85, bande)]
    for i in range(5):
        cles.append((0.9 + 0.08 * i, S(g, {'corps': (58, 90 * (i + 1), 0), 'aile_d': (60, 0, 60), 'aile_g': (60, 0, -60), 'panache': (-30, 0, 0)}), L))
    cles.append((1.6, S(g, {'corps': (0, 360, 0)}), L))
    P(a, cles, bones=ALL)
    a = m.anim('calligraphie', 1.8, 'once')
    ramasse = S(g, {'corps': (20, 0, 0), 'tete': (16, 0, 0), 'aile_d': (0, 0, -6), 'aile_g': (0, 0, 6)})
    ecarte = S(g, {'corps': (-14, 360, 0), 'tete': (-22, 0, 0), 'aile_d': (0, 0, 128), 'aile_g': (0, 0, -128), 'panache': (16, 0, 0)})
    P(a, [(0, g), (0.7, ramasse), (1.26, ecarte, L), (1.5, ecarte), (1.8, S(g, {'corps': (0, 360, 0)}))], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.7, -1), (1.26, 8), (1.5, 8), (1.8, 0)])
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, g), (0.08, M(g, {'corps': (-34, 0, 18), 'panache': (-30, 0, 20), 'aile_d': (0, 0, 40), 'aile_g': (0, 0, -40)}), L), (0.45, g)], bones=ALL)
    a = m.anim('mort', 2.0, 'hold')
    sol = S(g, {'corps': (0, 40, 90), 'tete': (10, 0, 12), 'panache': (20, 0, 6), 'aile_d': (30, 0, 20), 'aile_g': (-30, 0, -20), 'ruban': (50, 0, 0)})
    P(a, [(0, g), (0.5, S(g, {'corps': (-10, 220, -16)})), (1.2, sol, L), (2.0, sol)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.5, 5), (1.2, -8), (2.0, -8)])
