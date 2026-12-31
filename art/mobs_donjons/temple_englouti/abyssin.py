# -*- coding: utf-8 -*-
"""Abyssin : baudroie colossale dressee sur ses nageoires, lanterne au front. Brute. Attaques : gueule, leurre (eblouit), aspiration."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'abyssin', 'Abyssin', 'Abyssin'
ENTITY_CLASS = 'AbyssinEntity'
VISIBLE_BOX = (3.2, 3.2, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.1, 1.6, 1.6
NOMS = ('Abyssin', 'Abyssal Angler')
SONS = {'pas': (3, 'Des nageoires martèlent le sol', 'Heavy fins thud'), 'gronde': (2, "L'Abyssin gronde", 'The Angler rumbles'),
        'gueule': (1, 'Une gueule énorme claque', 'Huge jaws slam'), 'leurre': (1, 'La lanterne éclate de lumière', 'The lure flares'),
        'aspire': (1, "L'eau est aspirée", 'Water is sucked in'), 'recrache': (1, "L'Abyssin recrache un torrent", 'The Angler spews'),
        'cri': (2, "L'Abyssin mugit", 'The Angler bellows'), 'mort': (1, "L'Abyssin s'affaisse", 'The Angler collapses'),
        'ambiance': (2, 'Un grondement des profondeurs', 'A rumble from the deep')}
FRAPPES = {'gueule': 0.75, 'leurre': 1.0, 'aspiration': 0.7}


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 14, 3), 'racine')
    m.cube(co, 'masse', (-12, 16, -8), (24, 20, 20), ABYSSE)
    m.cube(co, 'arriere', (-8, 18, 12), (16, 14, 8), ABYSSE)
    m.cube(co, 'ventre', (-10, 10, -7), (20, 7, 17), VENTRE)
    m.cube(co, 'gosier', (-9, 19, -8.4), (18, 8, 1), CORAIL)
    m.cube(co, 'dorsale', (-0.5, 36, -2), (1, 8, 14), CORAIL)
    for i, z in enumerate((0, 5, 10)):
        m.cube(co, f'epine{i}', (-1, 36, z), (2, 12 - 2 * i, 2), OS)
    for side, sx in (('d', 1), ('g', -1)):
        for j, (y, z) in enumerate(((24, -2), (29, 4), (21, 6))):
            m.cube(co, f'photo_{side}{j}', (12 * sx - 0.5, y, z), (1, 2, 2), LUEUR, share='photo')
    qu = m.bone('queue', (0, 25, 20), co)
    m.cube(qu, 'q', (-4, 21, 20), (8, 8, 8), ABYSSE)
    m.cube(qu, 'voile', (-0.5, 16, 28), (1, 18, 9), CORAIL)
    te = m.bone('tete', (0, 30, -6), co)
    m.cube(te, 'front', (-12.5, 29, -22), (25, 9, 15), ABYSSE)
    m.cube(te, 'levre', (-11.5, 27, -23), (23, 3, 5), PEAU)
    for i in range(8):
        m.cube(te, f'dh{i}', (-11 + 3 * i, 22 + (i % 2) * 2, -22), (2, 5 - (i % 2) * 2, 1), OS, share=f'dh{i % 2}')
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'oeil_{side}', (8 * sx - 2, 33, -23), (4, 4, 2), YEUX, share='oeil')
        m.cube(te, f'sourcil_{side}', (8 * sx - 3, 37, -23), (6, 2, 5), PEAU, share='sourcil')
    l1 = m.bone('tige', (0, 38, -12), te)
    m.cube(l1, 't1', (-1, 38, -13), (2, 12, 2), PEAU)
    l2 = m.bone('tige2', (0, 49, -12), l1)
    m.cube(l2, 't2', (-0.5, 49, -24), (1, 1, 12), PEAU)
    la = m.bone('lanterne', (0, 49, -24), l2)
    m.cube(la, 'fil', (-0.5, 45, -24.5), (1, 4, 1), PEAU)
    m.cube(la, 'lum', (-2.5, 40, -26.5), (5, 5, 5), LUEUR)
    mc = m.bone('machoire', (0, 20, -4), co)
    m.cube(mc, 'mand', (-11.5, 12, -24), (23, 6, 18), PEAU)
    m.cube(mc, 'fond', (-9, 18, -20), (18, 1, 13), CORAIL)
    for i in range(8):
        m.cube(mc, f'db{i}', (-10.5 + 3 * i, 18, -23), (2, 6 - (i % 2) * 2, 1), OS, share=f'db{i % 2}')
    for side, sx in (('d', 1), ('g', -1)):
        br = m.bone(f'nageoire_{side}', (12 * sx, 22, -2), co)
        m.cube(br, f'bras_{side}', (14 * sx - 3, 10, -5), (6, 13, 6), ABYSSE, share='bras')
        m.cube(br, f'main_{side}', (15 * sx - 4, 5, -9), (8, 6, 9), PEAU, share='main')
        for k in range(3):
            m.cube(br, f'gr_{side}{k}', (15 * sx - 4 + 3 * k, 4, -12), (2, 2, 3), OS, share='gr')
        j = m.bone(f'jambe_{side}', (6 * sx, 13, 6), 'racine')
        m.cube(j, f'cuisse_{side}', (7 * sx - 3, 4, 3), (6, 10, 7), ABYSSE, share='cuisse')
        m.cube(j, f'palme_{side}', (7 * sx - 4.5, 0, -3), (9, 4, 13), TACHES, share='palme')
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2, "machoire": 3}


def animations(m):
    M = ek.M
    L = 'linear'
    ALL = ['corps', 'tete', 'machoire', 'tige', 'tige2', 'lanterne', 'queue', 'nageoire_d', 'nageoire_g', 'jambe_d', 'jambe_g']
    P = poser(('corps', 'tete', 'machoire', 'tige', 'tige2'))
    g = {'machoire': (12, 0, 0), 'tete': (-4, 0, 0), 'nageoire_d': (0, 0, 8), 'nageoire_g': (0, 0, -8)}
    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, g), (0.75, M(g, {'machoire': (12, 0, 0), 'tige': (8, 0, 6), 'lanterne': (14, 0, 12), 'queue': (0, 18, 0)})), (1.5, g),
          (2.25, M(g, {'machoire': (8, 0, 0), 'tige': (-6, 0, -6), 'lanterne': (-14, 0, -12), 'queue': (0, -18, 0), 'corps': (3, 0, 0)})), (3.0, g)], 'rotation', 'catmullrom', bones=ALL)
    a = m.anim('marche', 1.2, 'loop')

    def pas(s):
        return M(g, {'jambe_d': (28 * s, 0, 0), 'jambe_g': (-28 * s, 0, 0), 'nageoire_d': (-30 * s, 0, 0), 'nageoire_g': (30 * s, 0, 0),
                     'corps': (6, 7 * s, -7 * s), 'queue': (0, -20 * s, 0), 'lanterne': (20 * s, 0, 0), 'machoire': (6, 0, 0)})
    P(a, [(0, pas(1)), (0.6, pas(-1)), (1.2, pas(1))], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.3, 2), (0.6, 0), (0.9, 2), (1.2, 0)])
    a = m.anim('gueule', 1.8, 'once')
    beant = S(g, {'corps': (-22, 0, 0), 'tete': (-30, 0, 0), 'machoire': (40, 0, 0), 'nageoire_d': (50, 0, 30), 'nageoire_g': (50, 0, -30), 'tige': (-20, 0, 0)})
    snap = S(g, {'corps': (26, 0, 0), 'tete': (8, 0, 0), 'machoire': (-6, 0, 0), 'nageoire_d': (-30, 0, 16), 'nageoire_g': (-30, 0, -16), 'jambe_d': (-24, 0, 0), 'jambe_g': (-24, 0, 0), 'tige': (30, 0, 0)})
    P(a, [(0, g), (0.55, beant), (0.75, snap, L), (1.2, snap), (1.8, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.55, 1), (0.75, -3), (1.2, -3), (1.8, 0)])
    a = m.anim('leurre', 2.0, 'once')
    leve = S(g, {'corps': (-14, 0, 0), 'tige': (-28, 0, 0), 'tige2': (-24, 0, 0), 'machoire': (22, 0, 0), 'nageoire_d': (0, 0, 40), 'nageoire_g': (0, 0, -40)})
    flash = S(g, {'corps': (16, 0, 0), 'tige': (34, 0, 0), 'tige2': (20, 0, 0), 'machoire': (36, 0, 0), 'nageoire_d': (0, 0, 22), 'nageoire_g': (0, 0, -22)})
    P(a, [(0, g), (0.5, leve), (0.65, S(leve, {'lanterne': (0, 180, 24)})), (0.82, S(leve, {'lanterne': (0, 360, -24)})), (1.0, flash, L), (1.45, flash), (2.0, g)], bones=ALL)
    a = m.anim('aspiration', 2.6, 'once')
    ouvre = S(g, {'corps': (8, 0, 0), 'tete': (-34, 0, 0), 'machoire': (46, 0, 0), 'tige': (-30, 0, 0), 'nageoire_d': (36, 0, 24), 'nageoire_g': (36, 0, -24)})
    cles = [(0, g), (0.5, ouvre), (0.7, ouvre)]
    for i in range(1, 6):
        cles.append((0.7 + i * 0.2, S(ouvre, {'corps': (8, 0, 3 if i % 2 else -3), 'machoire': (50 if i % 2 else 42, 0, 0), 'queue': (0, 20 if i % 2 else -20, 0)}), L))
    cles += [(1.9, S(g, {'corps': (-20, 0, 0), 'machoire': (-4, 0, 0)}), L), (2.05, S(ouvre, {'corps': (28, 0, 0)}), L), (2.6, g)]
    P(a, cles, bones=ALL)
    a = m.anim('degats', 0.5, 'once')
    P(a, [(0, g), (0.08, M(g, {'corps': (-16, 8, 8), 'machoire': (24, 0, 0), 'tige': (-24, 0, 14), 'lanterne': (30, 0, 20)}), L), (0.5, g)], bones=ALL)
    a = m.anim('mort', 2.6, 'hold')
    cabre = S(g, {'corps': (-30, 0, 0), 'tete': (-30, 0, 0), 'machoire': (48, 0, 0), 'nageoire_d': (0, 0, 60), 'nageoire_g': (0, 0, -60)})
    sol = S(g, {'corps': (8, 0, 14), 'tete': (6, 0, 0), 'machoire': (6, 0, 0), 'tige': (70, 0, 20), 'tige2': (20, 0, 0), 'nageoire_d': (0, 0, 70), 'nageoire_g': (-20, 0, -70), 'jambe_d': (74, 0, 10), 'jambe_g': (74, 0, -10), 'queue': (0, 24, 0)})
    P(a, [(0, g), (0.7, cabre), (1.5, sol, L), (2.6, sol)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.7, 3), (1.5, -10), (2.6, -10)])
