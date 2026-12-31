# -*- coding: utf-8 -*-
"""Astrolabe : planetaire de laiton vivant, anneaux autour d'un astre. Volant. Attaques : orbite (onde), comete (astres chercheurs), alignement (colonnes)."""
import math
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'astrolabe', 'Astrolabe', 'Astrolabe'
ENTITY_CLASS = 'AstrolabeEntity'
VISIBLE_BOX = (2.8, 2.8, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.4, 1.8, 1.8
NOMS = ('Astrolabe', 'Astrolabe')
SONS = {'pas': (3, 'Des rouages cliquettent', 'Gears click'), 'voix': (2, "L'Astrolabe murmure", 'The Astrolabe whispers'), 'orbite': (1, 'Des anneaux sifflent', 'Rings whirl'), 'comete': (1, 'Une comète fuse', 'A comet streaks'), 'alignement': (1, 'Les astres tombent', 'Stars crash down'), 'eclat': (1, 'Une étoile éclate', 'A star bursts'), 'cri': (2, "L'Astrolabe crie", 'The Astrolabe cries'), 'mort': (1, "L'Astrolabe se défait", 'The Astrolabe falls apart'), 'ambiance': (2, 'Des pages bruissent', 'Pages rustle')}
FRAPPES = {'orbite': 0.6, 'comete': 0.65, 'alignement': 0.7}
L = 'linear'


def anneau(m, bone, name, r, t, mat):
    y = 22
    m.cube(bone, name + 'n', (-r, y - t / 2, -r - 0), (2 * r, t, 1), mat)
    m.cube(bone, name + 's', (-r, y - t / 2, r - 1), (2 * r, t, 1), mat)
    m.cube(bone, name + 'e', (r - 1, y - t / 2, -r + 1), (1, t, 2 * r - 2), mat)
    m.cube(bone, name + 'w', (-r, y - t / 2, -r + 1), (1, t, 2 * r - 2), mat)


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 22, 0), 'racine')
    ast = m.bone('astre', (0, 22, 0), co)
    m.cube(ast, 'coeur', (-4, 18, -4), (8, 8, 8), LUEUR)
    m.cube(ast, 'cage1', (-4.5, 21, -4.5), (9, 2, 9), OR)
    m.cube(co, 'oeil', (-1.5, 20.5, -5.2), (3, 3, 1), YEUX)
    for k, (r, t, mat) in enumerate(((7, 1, OR), (11, 2, OR), (15, 1, OR))):
        a = m.bone(f'anneau{k}', (0, 22, 0), co)
        anneau(m, a, f'a{k}', r, t, mat)
        m.cube(a, f'planete{k}', (r - 2.5, 20, -2), (4, 4, 4), (BLEU, CUIR, VERT)[k])
        m.cube(a, f'etoile{k}', (-r - 0.5, 21, -1), (2, 2, 2), LUEUR, share='et')
    so = m.bone('socle', (0, 14, 0), co)
    m.cube(so, 'axe', (-1, 8, -1), (2, 7, 2), OR)
    m.cube(so, 'pied', (-4, 6, -4), (8, 2, 8), CUIR)
    m.cube(so, 'pendule', (-1.5, 2, -1.5), (3, 3, 3), LUEUR)
    ha = m.bone('couronne', (0, 34, 0), co)
    m.cube(ha, 'fleche', (-0.5, 31, -0.5), (1, 8, 1), OR)
    m.cube(ha, 'croissant', (-3, 39, -0.5), (6, 1, 1), OR)
    m.cube(ha, 'corne_d', (3, 39, -0.5), (1, 3, 1), OR, share='corne')
    m.cube(ha, 'corne_g', (-4, 39, -0.5), (1, 3, 1), OR, share='corne')
    return m


COLORS = {"racine": 0, "corps": 1, "astre": 2, "anneau0": 3, "anneau1": 4, "anneau2": 5}


def animations(m):
    ALL = ['corps', 'astre', 'anneau0', 'anneau1', 'anneau2', 'socle', 'couronne']
    P = poser(('corps',))

    def pose(t, extra=None):
        # t : tours accomplis (les anneaux tournent sur des axes differents, boucle sur un entier)
        d = {'corps': (0, 0, 0), 'astre': (0, 360 * t, 0), 'anneau0': (20 + 360 * t, 0, 0), 'anneau1': (0, 360 * t, 28), 'anneau2': (-14, -360 * t, -360 * t * 0)}
        d.update(extra or {})
        return d
    a = m.anim('repos', 4.0, 'loop')
    P(a, [(k * 0.5, pose(k / 8.0, {'socle': (0, 0, 8 * (k % 2) * (2 - k % 4))})) for k in range(9)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (1, 1.5), (2, 0), (3, -1.5), (4, 0)])
    a = m.anim('vol', 2.0, 'loop')
    P(a, [(k * 0.25, pose(k / 8.0, {'corps': (18, 0, 0), 'socle': (30, 0, 0)})) for k in range(9)], bones=ALL)
    a = m.anim('orbite', 2.0, 'once')
    g = pose(0)
    cles = [(0, g)]
    plat = {'anneau0': (0, 0, 0), 'anneau1': (0, 0, 0), 'anneau2': (0, 0, 0)}
    cles += [(k * 0.2, pose((k / 6.0) ** 2 * 1.0, None if k < 4 else dict(plat, anneau0=(0, 360 * k / 3, 0), anneau1=(0, -360 * k / 3, 0), anneau2=(0, 360 * k / 2, 0))), L) for k in range(1, 9)]
    cles += [(2.0, pose(2), L)]
    P(a, cles, bones=ALL)
    P(a, [(t, {f'anneau{k}': (s, 1, s) for k in range(3)}) for t, s in ((0, 1), (0.9, 0.7), (1.2, 1.65), (1.5, 1.5), (2.0, 1))], 'scale', bones=['anneau0', 'anneau1', 'anneau2'])
    hauteur(P, a, 'corps', [(0, 0), (0.9, 4), (1.2, -5), (1.5, -5), (2.0, 0)])
    a = m.anim('comete', 1.5, 'once')
    P(a, [(0, g), (0.7, pose(0.5, {'corps': (-30, 0, 0), 'couronne': (-20, 0, 0)})), (0.98, pose(1, {'corps': (28, 0, 0), 'couronne': (30, 0, 0)}), L), (1.5, pose(1), L)], bones=ALL)
    P(a, [(t, {'astre': (s, s, s)}) for t, s in ((0, 1), (0.7, 1.5), (0.98, 0.7), (1.5, 1))], 'scale', bones=['astre'])
    a = m.anim('alignement', 2.2, 'once')
    droit = {'anneau0': (90, 0, 0), 'anneau1': (90, 0, 0), 'anneau2': (90, 0, 0), 'astre': (0, 720, 0)}
    P(a, [(0, g), (0.9, pose(1, droit)), (1.54, pose(1, dict(droit, corps=(-18, 0, 0))), L), (1.75, pose(1, dict(droit, corps=(14, 0, 0))), L), (2.2, pose(1), L)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.9, 6), (1.54, 7), (1.75, 1), (2.2, 0)])
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, g), (0.08, pose(0, {'corps': (-24, 0, 24), 'anneau1': (30, 0, 60), 'socle': (-30, 0, 0)}), L), (0.45, g)], bones=ALL)
    a = m.anim('mort', 2.4, 'hold')
    tombe = pose(0, {'anneau0': (0, 0, 8), 'anneau1': (0, 30, -10), 'anneau2': (6, -20, 4), 'corps': (10, 0, 16), 'socle': (0, 0, 70), 'couronne': (0, 0, -80)})
    P(a, [(0, g), (0.6, pose(0.6, {'corps': (-20, 0, -20)})), (1.4, tombe, L), (2.4, tombe)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.6, 5), (1.4, -18), (2.4, -18.5)])
    for k in range(3):
        P(a, [(t, {f'anneau{k}': (0, y, 0)}) for t, y in ((0, 0), (0.6, 1 + k), (1.4, -1.5 * k), (2.4, -1.5 * k))], 'position', bones=[f'anneau{k}'])
