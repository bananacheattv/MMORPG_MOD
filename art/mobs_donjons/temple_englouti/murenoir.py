# -*- coding: utf-8 -*-
"""Murenoir : murene des abysses qui rampe, la gueule dressee. Rapide. Attaques : morsure, ruee, decharge."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'murenoir', 'Murénoir', 'Murenoir'
ENTITY_CLASS = 'MurenoirEntity'
VISIBLE_BOX = (2.6, 1.8, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 3.0, 2.2, 2.2
NOMS = ('Murénoir', 'Gloomeel')
SONS = {'pas': (3, 'Un corps visqueux glisse', 'A slick body slithers'), 'siffle': (2, 'Le Murénoir siffle', 'The Gloomeel hisses'),
        'morsure': (1, 'Des mâchoires claquent', 'Jaws snap'), 'ruee': (1, 'Le Murénoir bondit', 'The Gloomeel lunges'),
        'decharge': (1, 'Une décharge crépite', 'A shock crackles'), 'cri': (2, 'Le Murénoir crisse', 'The Gloomeel screeches'),
        'mort': (1, "Le Murénoir s'échoue", 'The Gloomeel flops'), 'ambiance': (2, "De l'eau gargouille", 'Water gurgles')}
FRAPPES = {'morsure': 0.45, 'ruee': 0.6, 'decharge': 0.8}
N = 6


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 3, 0), 'racine')
    m.cube(co, 'tronc', (-4, 0, -4), (8, 8, 8), PEAU)
    m.cube(co, 'vt', (-3, -0.2, -3.5), (6, 2, 7), VENTRE)
    m.cube(co, 'nag', (-0.5, 8, -4), (1, 4, 8), CORAIL)
    cou = m.bone('cou', (0, 4, -4), co)
    m.cube(cou, 'cou1', (-3.5, 3, -8), (7, 10, 7), PEAU)
    m.cube(cou, 'gorge', (-2.5, 3, -9), (5, 9, 2), VENTRE)
    m.cube(cou, 'crinf', (-0.5, 8, -1), (1, 8, 4), CORAIL)
    te = m.bone('tete', (0, 13, -5), cou)
    m.cube(te, 'crane', (-4.5, 12, -11), (9, 7, 9), TACHES)
    m.cube(te, 'museau', (-3.5, 13, -17), (7, 4, 6), PEAU)
    m.cube(te, 'crete', (-0.5, 19, -8), (1, 3, 8), CORAIL)
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'oeil_{side}', (3 * sx - 1.5, 16, -12), (3, 2, 2), YEUX, share='oeil')
        m.cube(te, f'arcade_{side}', (3 * sx - 2, 18, -12), (4, 1, 4), ABYSSE, share='arc')
        m.cube(te, f'ouie_{side}', (5 * sx - 0.5, 12, -5), (1, 6, 4), CORAIL, share='ouie')
    for i, x in enumerate((-3, -1, 1, 2)):
        m.cube(te, f'dh{i}', (x, 11, -16 + (i % 2)), (1, 2, 1), OS, share='dh')
    mc = m.bone('machoire', (0, 13, -6), te)
    m.cube(mc, 'mand', (-3, 9, -16), (6, 2, 10), VENTRE)
    m.cube(mc, 'langue', (-1.5, 11, -14), (3, 0.5, 7), CORAIL)
    for i, x in enumerate((-3, -1, 1, 2)):
        m.cube(mc, f'db{i}', (x, 11, -15.5 + (i % 2)), (1, 2, 1), OS, share='db')
    parent, z = co, 4
    for i in range(N):
        w, h, l = 7 - i, max(2, 7 - i), 7
        q = m.bone(f'q{i}', (0, h / 2, z), parent)
        m.cube(q, f'seg{i}', (-w / 2, 0, z), (w, h, l), TACHES if i % 2 else PEAU)
        m.cube(q, f'fin{i}', (-0.5, h, z), (1, 3 if i < 4 else 2, l), CORAIL)
        if i == 2:
            m.cube(q, 'lum', (-w / 2 - 0.3, h / 2, z + 2), (w + 0.6, 1, 2), LUEUR)
        parent, z = q, z + l
    m.cube(parent, 'voile', (-0.5, -0.5, z), (1, 6, 6), CORAIL)
    return m


COLORS = {"racine": 0, "corps": 1, "cou": 2, "tete": 3, "machoire": 4}


def animations(m):
    M = ek.M
    L = 'linear'
    ALL = ['corps', 'cou', 'tete', 'machoire'] + [f'q{i}' for i in range(N)]
    P = poser(('corps', 'cou', 'tete', 'machoire'))

    def onde(phase, amp):
        import math
        d = {f'q{i}': (0, amp * math.sin(phase - i * 1.3), 0) for i in range(N)}
        d['corps'] = (0, -amp * 0.4 * math.sin(phase), 0)
        return d
    g = S(onde(0, 14), {'cou': (-4, 0, 0), 'tete': (6, 0, 0), 'machoire': (10, 0, 0)})
    a = m.anim('repos', 2.4, 'loop')
    P(a, [(k * 0.6, S(g, M(onde(k * 1.5708, 14), {'cou': (-4, 8 * (k % 2) * (2 - k), 0), 'tete': (6, 0, 0), 'machoire': (10 + 14 * (k % 2), 0, 0)}))) for k in range(5)], 'rotation', 'catmullrom', bones=ALL)
    a = m.anim('marche', 0.8, 'loop')
    P(a, [(k * 0.2, S(g, M(onde(k * 1.5708, 34), {'cou': (6, 0, 0), 'tete': (-4, 0, 0)}))) for k in range(5)], bones=ALL)
    a = m.anim('morsure', 1.0, 'once')
    arme = S(g, {'cou': (-30, 0, 0), 'tete': (-8, 0, 0), 'machoire': (46, 0, 0)})
    snap = S(g, {'cou': (48, 0, 0), 'tete': (-38, 0, 0), 'machoire': (0, 0, 0)})
    P(a, [(0, g), (0.3, arme), (0.45, snap, L), (0.65, snap), (1.0, g)], bones=ALL)
    a = m.anim('ruee', 1.5, 'once')
    lov = S(g, onde(1.57, 62))
    lov.update({'cou': (-34, 0, 0), 'tete': (10, 0, 0), 'machoire': (40, 0, 0)})
    jet = S(g, onde(0, 6))
    jet.update({'cou': (58, 0, 0), 'tete': (-50, 0, 0), 'machoire': (52, 0, 0)})
    P(a, [(0, g), (0.45, lov), (0.6, jet, L), (1.1, jet), (1.5, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.45, 0), (0.75, 5), (1.0, 0), (1.5, 0)])
    a = m.anim('decharge', 1.8, 'once')
    haut = S(g, onde(0, 48))
    haut.update({'cou': (-38, 0, 0), 'tete': (-26, 0, 0), 'machoire': (50, 0, 0)})
    choc = S(haut, onde(3.14, 48))
    choc.update({'cou': (14, 0, 0), 'tete': (-10, 0, 0)})
    P(a, [(0, g), (0.55, haut), (0.8, choc, L), (0.9, haut, L), (1.0, choc, L), (1.1, haut, L), (1.2, choc, L), (1.8, g)], bones=ALL)
    a = m.anim('degats', 0.45, 'once')
    c = S(g, {'cou': (-30, 24, 0), 'tete': (-20, 20, 14), 'machoire': (40, 0, 0), 'q0': (0, -30, 0), 'q1': (0, 30, 0)})
    P(a, [(0, g), (0.07, c, L), (0.45, g)], bones=ALL)
    a = m.anim('mort', 2.2, 'hold')
    spasme = S(g, onde(1.57, 52))
    spasme.update({'cou': (-44, 0, 0), 'tete': (-30, 0, 20), 'machoire': (56, 0, 0)})
    sol = S(g, onde(0.5, 30))
    sol.update({'cou': (78, 0, 20), 'tete': (-70, 30, 50), 'machoire': (34, 0, 0), 'corps': (0, 0, 40)})
    P(a, [(0, g), (0.45, spasme), (0.8, S(spasme, onde(4.7, 52))), (1.4, sol, L), (2.2, sol)], bones=ALL)
