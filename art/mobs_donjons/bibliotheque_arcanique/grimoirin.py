# -*- coding: utf-8 -*-
"""Grimoirin : grimoire volant qui bat de la couverture. Attaques : claque, pages (volee), sort (rune sous la proie)."""
import math
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'grimoirin', 'Grimoirin', 'Grimoirin'
ENTITY_CLASS = 'GrimoirinEntity'
VISIBLE_BOX = (2.6, 1.8, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 3.0, 2.2, 2.2
NOMS = ('Grimoirin', 'Gnashtome')
SONS = {'pas': (3, 'Des pages battent', 'Pages flap'), 'voix': (2, 'Le Grimoirin murmure', 'The Gnashtome whispers'), 'claque': (1, 'Un livre claque', 'A book slams shut'), 'pages': (1, 'Des pages fusent', 'Pages fly'), 'sort': (1, 'Une incantation résonne', 'A spell echoes'), 'eclat': (1, 'Une rune éclate', 'A rune bursts'), 'cri': (2, 'Le Grimoirin crie', 'The Gnashtome cries'), 'mort': (1, 'Le Grimoirin se défait', 'The Gnashtome falls apart'), 'ambiance': (2, 'Des pages bruissent', 'Pages rustle')}
FRAPPES = {'claque': 0.5, 'pages': 0.6, 'sort': 0.75}
L = 'linear'


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 16, 0), 'racine')
    m.cube(co, 'dos', (-2, 13, -7), (4, 4, 14), CUIR)
    for i, z in enumerate((-5, 0, 4)):
        m.cube(co, f'nerf{i}', (-2.5, 12.5, z), (5, 5, 1), OR, share='nerf')
    m.cube(co, 'oeil', (-2, 17, -5), (4, 3, 4), YEUX)
    m.cube(co, 'paupiere', (-2.5, 20, -5), (5, 1, 5), CUIR)
    la = m.bone('langue', (0, 15, -6), co)
    m.cube(la, 'l1', (-1.5, 14, -13), (3, 1, 7), CUIR)
    m.cube(la, 'l2', (-2, 14, -16), (4, 1, 3), OR)
    for side, sx in (('d', 1), ('g', -1)):
        a = m.bone(f'aile_{side}', (2 * sx, 15, 0), co)
        x = lambda x0, w: x0 if sx > 0 else -x0 - w
        m.cube(a, f'couv_{side}', (x(2, 13), 14, -8), (13, 2, 16), CUIR, share='couv')
        m.cube(a, f'pages_{side}', (x(2, 12), 16, -7), (12, 2, 14), ECRIT, share='pg')
        for k, z in enumerate((-8, 6)):
            m.cube(a, f'coin_{side}{k}', (x(12, 3), 13.5, z), (3, 3, 2), OR, share='coin')
        for k, z in enumerate((-6, -2, 2, 5)):
            m.cube(a, f'dent_{side}{k}', (x(13, 1), 18, z), (1, 3, 1), PARCH, share='dent')
        f = m.bone(f'feuille_{side}', (2 * sx, 18, 0), a)
        m.cube(f, f'f_{side}', (x(2, 10), 18, -6), (10, 1, 12), PARCH, share='feuille')
    q = m.bone('signet', (0, 14, 7), co)
    m.cube(q, 's1', (-1, 8, 7), (2, 7, 1), BLEU)
    m.cube(q, 's2', (-1.5, 5, 7), (3, 3, 1), LUEUR)
    return m


COLORS = {"racine": 0, "corps": 1, "langue": 2}


def animations(m):
    ALL = ['corps', 'langue', 'aile_d', 'aile_g', 'feuille_d', 'feuille_g', 'signet']
    P = poser(('corps',))

    def ail(v, f=0, extra=None):
        d = {'aile_d': (0, 0, v), 'aile_g': (0, 0, -v), 'feuille_d': (0, 0, f), 'feuille_g': (0, 0, -f), 'corps': (0, 0, 0)}
        d.update(extra or {})
        return d
    g = ail(18, 8)
    a = m.anim('repos', 1.2, 'loop')
    P(a, [(0, ail(30, 14, {'signet': (10, 0, 0)})), (0.3, ail(8, 30)), (0.6, ail(-14, 4, {'signet': (-10, 0, 0)})), (0.9, ail(10, -6)), (1.2, ail(30, 14, {'signet': (10, 0, 0)}))], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, -1), (0.3, 0), (0.6, 1.5), (0.9, 0), (1.2, -1)])
    a = m.anim('vol', 0.6, 'loop')
    P(a, [(0, ail(48, 20, {'corps': (22, 0, 0), 'signet': (40, 0, 0)})), (0.3, ail(-28, -4, {'corps': (16, 0, 0), 'signet': (60, 0, 0)})), (0.6, ail(48, 20, {'corps': (22, 0, 0), 'signet': (40, 0, 0)}))], bones=ALL)
    hauteur(P, a, 'corps', [(0, -1.5), (0.3, 1.5), (0.6, -1.5)])
    a = m.anim('claque', 1.1, 'once')
    ouvre = ail(-30, -10, {'corps': (-34, 0, 0), 'langue': (-20, 0, 0)})
    ferme = ail(84, 0, {'corps': (30, 0, 0)})
    P(a, [(0, g), (0.4, ouvre), (0.55, ferme, L), (0.7, ail(74, 0, {'corps': (26, 0, 0)})), (1.1, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.4, 3), (0.55, -2), (1.1, 0)])
    a = m.anim('pages', 1.6, 'once')
    cles = [(0, g), (0.6, ail(-36, -20, {'corps': (-24, 0, 0)}))]
    for i in range(7):
        cles.append((0.8 + 0.1 * i, ail(10 if i % 2 else -6, 70 if i % 2 else -30, {'corps': (16, 0, 0), 'langue': (0, 12 if i % 2 else -12, 0)}), L))
    cles.append((1.6, g))
    P(a, cles, bones=ALL)
    a = m.anim('sort', 2.0, 'once')
    haut = ail(-8, 0, {'corps': (-56, 0, 0), 'langue': (30, 0, 0), 'signet': (-30, 0, 0)})
    P(a, [(0, g), (0.6, haut), (0.9, S(haut, {'feuille_d': (0, 0, 80), 'feuille_g': (0, 0, -80)}), L), (1.2, haut, L), (1.5, ail(46, 10, {'corps': (24, 0, 0)}), L), (2.0, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.6, 4), (1.4, 5), (1.5, -1), (2.0, 0)])
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, g), (0.08, ail(70, 40, {'corps': (-30, 14, 22)}), L), (0.45, g)], bones=ALL)
    a = m.anim('mort', 2.0, 'hold')
    plat = ail(2, -2, {'corps': (0, 40, 8), 'langue': (20, 0, 0), 'signet': (80, 0, 0)})
    P(a, [(0, g), (0.35, ail(80, 40, {'corps': (-40, 0, -20)})), (1.1, plat, L), (2.0, plat)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.35, 4), (1.1, -13), (2.0, -13.5)])
