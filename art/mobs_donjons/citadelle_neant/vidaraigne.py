# -*- coding: utf-8 -*-
"""Vidaraigne : araignee du vide. Attaques : morsure, fil (crachat qui tisse une mare), faille (bond qui dechire le sol)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'vidaraigne', 'Vidaraigne', 'Vidaraigne'
ENTITY_CLASS = 'VidaraigneEntity'
VISIBLE_BOX = (3.8, 2.6, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.0, 1.6, 1.6
NOMS = ('Vidaraigne', 'Voidspider')
SONS = {'pas': (3, 'Des griffes cliquettent', 'Claws click'), 'voix': (2, "L'araignée du vide stridule", 'The void spider stridulates'), 'morsure': (1, 'Des crocs claquent', 'Fangs snap'), 'fil': (1, 'Un fil du vide gicle', 'Void silk sprays'), 'faille': (1, 'Une faille se déchire', 'A rift tears open'), 'eclat': (1, 'Le fil éclate', 'The silk bursts'), 'cri': (2, "L'araignée du vide hurle", 'The void spider shrieks'), 'mort': (1, "L'araignée du vide s'effondre", 'The void spider collapses'), 'ambiance': (2, 'Un crissement lointain', 'A distant chittering')}
FRAPPES = {'morsure': 0.5, 'fil': 0.65, 'faille': 0.6}
L = 'linear'
PATTES = [(f'patte_{s}{k}', sx, k) for s, sx in (('d', 1), ('g', -1)) for k in range(4)]


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 10, 0), 'racine')
    m.cube(co, 'thorax', (-5, 8, -5), (10, 6, 9), OBSI)
    m.cube(co, 'crete', (-1, 14, -4), (2, 2, 7), FEU)
    ab = m.bone('abdomen', (0, 11, 4), co)
    m.cube(ab, 'sac', (-7, 7, 4), (14, 12, 14), OBSI)
    m.cube(ab, 'oeil_neant', (-3, 19, 8), (6, 1, 6), FEU)
    for k, (x, z, h) in enumerate(((-6, 7, 5), (3, 6, 4), (-5, 13, 4), (3, 13, 6))):
        m.cube(ab, f'cristal{k}', (x, 19, z), (3, h, 3), PURPUR)
    te = m.bone('tete', (0, 11, -5), co)
    m.cube(te, 'face', (-4, 7, -11), (8, 7, 6), PURPUR)
    for k, (dx, dy, s) in enumerate(((-3, 11, 2), (1, 11, 2), (-1, 13, 1), (0, 13, 1), (-4, 9, 1), (3, 9, 1))):
        m.cube(te, f'oeil{k}', (dx, dy, -11.6), (s, s, 1), YEUX, share=f'oeil{s}')
    for side, sx in (('d', 1), ('g', -1)):
        x = lambda x0, w: x0 if sx > 0 else -x0 - w
        c = m.bone(f'croc_{side}', (2 * sx, 8, -11), te)
        m.cube(c, f'base_{side}', (x(1, 2), 4, -12), (2, 4, 2), NOIR, share='base')
        m.cube(c, f'dard_{side}', (x(1.5, 1), 1, -12), (1, 3, 1), FEU, share='dard')
    for name, sx, k in PATTES:
        x = lambda x0, w: x0 if sx > 0 else -x0 - w
        z = -4 + 2.6 * k
        h = m.bone(name, (5 * sx, 11, z), co)
        m.cube(h, f'{name}_a', (x(5, 10), 10, z - 1), (10, 2, 2), PURPUR, share='seg_a')
        b = m.bone(f'{name}_bas', (15 * sx, 11, z), h)
        m.cube(b, f'{name}_b', (x(14, 2), 0, z - 1), (2, 12, 2), OBSI, share='seg_b')
        m.cube(b, f'{name}_c', (x(14.5, 1), 0, z - 0.5), (1, 3, 1), FEU, share='seg_c')
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2}


def animations(m):
    M = ek.M
    ALL = ['corps', 'abdomen', 'tete', 'croc_d', 'croc_g'] + [n for n, _, _ in PATTES] + [n + '_bas' for n, _, _ in PATTES]
    P = poser(('corps', 'abdomen', 'tete'))
    ang = (38, 14, -14, -40)
    g = {}
    for name, sx, k in PATTES:
        g[name] = (0, ang[k] * sx, -26 * sx)
        g[name + '_bas'] = (0, 0, 26 * sx)

    def pas(phase, lever=18, balai=16):
        d = {}
        for name, sx, k in PATTES:
            s = phase if (k + (0 if sx > 0 else 1)) % 2 == 0 else -phase
            d[name] = (0, balai * s * sx, -lever * max(0, s) * sx)
        return M(g, d)
    a = m.anim('repos', 2.6, 'loop')
    P(a, [(0, g), (0.65, M(g, {'abdomen': (5, 0, 0), 'croc_d': (0, 0, 14), 'croc_g': (0, 0, -14)})), (1.3, M(g, {'tete': (0, 14, 0), 'patte_d0': (0, 0, -22)})),
          (1.95, M(g, {'abdomen': (-4, 0, 0), 'tete': (0, -14, 0), 'patte_g0': (0, 0, 22)})), (2.6, g)], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (1.3, 0.6), (2.6, 0)])
    a = m.anim('marche', 0.7, 'loop')
    P(a, [(0, pas(1)), (0.175, pas(0.2)), (0.35, pas(-1)), (0.525, pas(-0.2)), (0.7, pas(1))], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.175, 0.8), (0.35, 0), (0.525, 0.8), (0.7, 0)])
    a = m.anim('morsure', 1.2, 'once')
    cabre = S(g, {'corps': (-28, 0, 0), 'patte_d0': (0, 38, -64), 'patte_g0': (0, -38, 64), 'croc_d': (-40, 0, 20), 'croc_g': (-40, 0, -20)})
    mord = S(g, {'corps': (20, 0, 0), 'tete': (14, 0, 0), 'patte_d0': (0, 60, -10), 'patte_g0': (0, -60, 10), 'croc_d': (30, 0, -10), 'croc_g': (30, 0, 10)})
    P(a, [(0, g), (0.38, cabre), (0.51, mord, L), (0.8, mord), (1.2, g)], bones=ALL)
    a = m.anim('fil', 1.6, 'once')
    vise = S(g, {'corps': (24, 0, 0), 'abdomen': (-44, 0, 0), 'tete': (-20, 0, 0)})
    tire = S(vise, {'abdomen': (-66, 0, 0), 'corps': (30, 0, 0)})
    P(a, [(0, g), (0.5, vise), (0.66, tire, L), (1.0, vise), (1.6, g)], bones=ALL)
    P(a, [(0, {'abdomen': (1, 1, 1)}), (0.5, {'abdomen': (1.15, 1.15, 1.15)}), (0.66, {'abdomen': (0.9, 0.9, 1.1)}), (1.6, {'abdomen': (1, 1, 1)})], 'scale', bones=['abdomen'])
    a = m.anim('faille', 1.7, 'once')
    ram = S(g, {n: (0, ang[k] * sx, -52 * sx) for n, sx, k in PATTES})
    saut = S(g, {n: (0, ang[k] * sx, 6 * sx) for n, sx, k in PATTES})
    P(a, [(0, g), (0.45, ram), (0.6, saut, L), (1.1, ram), (1.7, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.45, -3), (0.6, 9), (0.95, -2), (1.7, 0)])
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, g), (0.08, M(g, {'corps': (-12, 10, 8), 'abdomen': (10, 0, 0), 'tete': (-10, -12, 0)}), L), (0.45, g)], bones=ALL)
    a = m.anim('mort', 2.0, 'hold')
    plie = dict(g)
    for name, sx, k in PATTES:
        plie[name] = (0, ang[k] * sx, -56 * sx)
        plie[name + '_bas'] = (0, 0, -40 * sx)
    plie.update({'corps': (0, 0, 180)})
    P(a, [(0, g), (0.5, M(g, {'corps': (0, 0, 40)})), (1.1, plie, L), (2.0, plie)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.5, 7), (1.1, 1), (2.0, 0)])
