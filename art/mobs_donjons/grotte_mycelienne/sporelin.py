# -*- coding: utf-8 -*-
"""Sporelin : vesse-de-loup flottante de la Grotte Mycelienne. Une grosse vesse perlee, creme, qui a appris a flotter sur ses
propres spores : peau couverte de petits aiguillons, sommet qui brunit, pore (ostiole) au sommet d'ou s'echappent des
bouffees vert-olive, une fente sous la calotte qui s'ouvre comme une bouche sur la glebe luisante. Deux petits yeux verts
sous la fente ; une touffe de filaments de mycelium aux bouts lumineux pend sous elle, et deux minuscules vesses lui poussent
sur le pied.

Attaques : bouffee (se gonfle puis se vide d'un coup : jet de spores en cone devant elle), semis (ouvre sa bouche et crache trois
petites vesses qui prennent racine au sol, gonflent et eclatent), chute (monte, se gonfle, puis se laisse tomber sur sa cible :
onde de spores et rebond)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import (C, PERIDIE, PERIDIE_HAUT, PERIDIE_BAS, OSTIOLE, GLEBE, FILAMENT, BIOLUM, CREUX)

KEY = 'sporelin'
TITLE = 'Sporelin'
CLS = 'Sporelin'
ENTITY_CLASS = 'SporelinEntity'
VISIBLE_BOX = (1.2, 2.2, 0)
VIEW_SCALE = 5.0
SHEET_SCALE = 3.2
GIF_SCALE = 3.2
NOMS = ('Sporelin', 'Sporeling')
SONS = {
    'flotte': (2, 'Le Sporelin flotte', 'The Sporeling drifts'),
    'siffle': (3, 'Le Sporelin siffle', 'The Sporeling wheezes'),
    'gonfle': (2, 'Le Sporelin se gonfle', 'The Sporeling inflates'),
    'bouffee': (2, 'Une bouffée de spores', 'A burst of spores'),
    'crache': (1, 'Le Sporelin crache', 'The Sporeling spits'),
    'germe': (2, 'Une vesse prend racine', 'A puffball takes root'),
    'eclate': (3, 'Une vesse éclate', 'A puffball bursts'),
    'chute': (1, 'Le Sporelin tombe', 'The Sporeling drops'),
    'impact': (1, 'Le Sporelin s’écrase', 'The Sporeling slams'),
    'cri': (2, 'Le Sporelin couine', 'The Sporeling squeaks'),
    'mort': (1, 'Le Sporelin se vide', 'The Sporeling deflates'),
    'ambiance': (2, 'Le Sporelin respire', 'The Sporeling breathes'),
}
FRAPPES = {'bouffee': 0.55, 'semis': 0.8, 'chute': 1.0}

FILS = [f'fil_{k}' for k in range(6)] + [f'fil_{k}_b' for k in range(6)]
YEUX = stamp(['kGk.kGk', '.k...k.'], C, glow='G', ax='c', ay='t', dx=0, dy=0)


def sphere(m, bone, name, cx, cz, y, levels, mat, deco=None):
    """Paliers fins en plaques croisees (coins coupes -> octogone) ; deco sur la face avant du palier voulu."""
    for k, (w, d, cut, h) in enumerate(levels):
        mt = mat[k] if isinstance(mat, list) else mat
        m.cube(bone, f'{name}_{k}a', (cx - w / 2, y, cz - (d - 2 * cut) / 2), (w, h, d - 2 * cut), mt)
        kw = {'deco': deco[1]} if deco and deco[0] == k else {}
        m.cube(bone, f'{name}_{k}b', (cx - (w - 2 * cut) / 2, y, cz - d / 2), (w - 2 * cut, h, d), mt, **kw)
        c2 = cut // 2
        if c2 >= 1:
            m.cube(bone, f'{name}_{k}c', (cx - (w - 2 * c2) / 2, y, cz - (d - 2 * c2) / 2), (w - 2 * c2, h, d - 2 * c2), mt)
        y += h
    return y


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 18, 0), 'racine')
    # bulbe : la moitie basse de la vesse, les yeux sous la fente
    sphere(m, co, 'bulbe', 0, 0, 12, [(8, 8, 2, 1), (12, 12, 3, 2), (15, 15, 4, 2), (17, 17, 5, 3), (18, 18, 5, 2)], PERIDIE,
           deco=(3, {'north': [YEUX]}))
    # la glebe luisante sous la calotte (visible quand la bouche s'ouvre)
    m.cube(co, 'glebe', (-7, 21, -7), (14, 1, 14), GLEBE)
    # pied sterile, ride, et deux minuscules vesses
    m.cube(co, 'pied', (-3, 9, -3), (6, 3, 6), PERIDIE_BAS)
    m.cube(co, 'pied_b', (-2, 7, -2), (4, 2, 4), PERIDIE_BAS)
    for k, (x, y, z, s) in enumerate(((4, 9, 1, 3), (-4.5, 10, -2, 2))):
        m.cube(co, f'petit_{k}', (x - s / 2, y, z - s / 2), (s, s, s), PERIDIE, share=f'petit_{s}')
        m.cube(co, f'petit_{k}_haut', (x - (s - 1) / 2, y + s, z - (s - 1) / 2), (s - 1, 1, s - 1), PERIDIE_HAUT, share=f'petit_h_{s}')
    # filaments de mycelium qui pendent, bouts lumineux
    for k in range(6):
        a = k / 6 * 2 * math.pi + 0.3
        x, z = round(2.6 * math.cos(a) * 2) / 2, round(2.6 * math.sin(a) * 2) / 2
        L1, L2 = (6, 5, 7, 5, 6, 4)[k], (5, 4, 4, 6, 3, 5)[k]
        f1 = m.bone(f'fil_{k}', (x, 8, z), co, rot=(-26 * math.sin(a), 0, 26 * math.cos(a)))
        m.cube(f1, f'fil_{k}_c', (x - 0.5, 8 - L1, z - 0.5), (1, L1, 1), FILAMENT, share=f'fil_{L1}')
        f2 = m.bone(f'fil_{k}_b', (x, 8 - L1, z), f1)
        m.cube(f2, f'fil_{k}_b_c', (x - 0.5, 8 - L1 - L2, z - 0.5), (1, L2, 1), FILAMENT, share=f'fil_{L2}')
        m.cube(f2, f'fil_{k}_bout', (x - 0.5, 7 - L1 - L2, z - 0.5), (1, 1, 1), BIOLUM, share='fil_bout')
    # calotte : charniere a l'arriere (elle s'ouvre comme une bouche), brunit vers le sommet, l'ostiole au sommet
    ca = m.bone('calotte', (0, 22, 7), co)
    m.cube(ca, 'palais', (-7, 22, -7), (14, 1, 14), GLEBE)
    y = sphere(m, ca, 'dome', 0, 0, 22, [(18, 18, 5, 2), (17, 17, 5, 2), (15, 15, 4, 2), (12, 12, 3, 2), (8, 8, 2, 1)],
               [PERIDIE, PERIDIE, PERIDIE_HAUT, PERIDIE_HAUT, PERIDIE_HAUT])
    m.cube(ca, 'ostiole', (-2.5, y, -2.5), (5, 1, 5), OSTIOLE)
    # quelques gros aiguillons en relief
    for k, (x, yy, z) in enumerate(((5, 28, -3), (-4, 28, 4), (2, 30, -4), (-3, 30, -2), (4, 30, 2), (-6, 26, -2), (6, 26, 3), (0, 28, 6), (-1, 28, -6))):
        m.cube(ca, f'aiguillon_{k}', (x - 0.5, yy, z - 0.5), (1, 1, 1), PERIDIE_HAUT, share='aiguillon')
    return m


COLORS = {'racine': 0, 'corps': 1, 'calotte': 2}


def animations(m):
    M, SC = ek.M, ek.SC
    L = 'linear'
    ALL = ['corps', 'calotte'] + FILS

    def S(base, d):
        out = dict(base)
        out.update(d)
        return out

    def P(a, frames, channel='rotation', interp=None, bones=None):
        return ek.key_poses(a, frames, channel, interp, bones)

    # corps (os debout) : x>0 = penche en ARRIERE ; filaments (pendants) : x>0 = bout vers l'avant ; calotte x>0 = bouche ouverte
    garde = {}

    def trail(k):                                                   # filaments rejetes vers l'arriere
        return {f'fil_{i}': (-k, 0, 0) for i in range(6)} | {f'fil_{i}_b': (-k * 0.8, 0, 0) for i in range(6)}

    def fils_sway(a, amp, period):
        for i in range(6):
            ek.sway(a, [f'fil_{i}'], period * (1 + 0.07 * i), amp, axis=0 if i % 2 else 2)
            ek.sway(a, [f'fil_{i}_b'], period * (0.8 + 0.05 * i), amp * 1.3, axis=2 if i % 2 else 0)

    # --- repos (2,0 s) : flotte, monte et descend, respire
    a = m.anim('repos', 2.0, 'loop')
    P(a, [(0, {'corps': (0, 0, -2)}), (1.0, {'corps': (2, 0, 2)}), (2.0, {'corps': (0, 0, -2)})], bones=['corps'], interp='catmullrom')
    P(a, [(0, {'corps': (0, 0, 0)}), (1.0, {'corps': (0, 1.2, 0)}), (2.0, {'corps': (0, 0, 0)})], 'position', bones=['corps'], interp='catmullrom')
    P(a, [(0, {'corps': SC(1), 'calotte': SC(1)}), (0.6, {'corps': (1.03, 0.98, 1.03), 'calotte': (1.0, 1.04, 1.0)}),
          (1.3, {'corps': SC(1), 'calotte': (1.0, 0.99, 1.0)}), (2.0, {'corps': SC(1), 'calotte': SC(1)})], 'scale', bones=['corps', 'calotte'],
      interp='catmullrom')
    fils_sway(a, 8, 1.0)

    # --- marche (1,2 s) : penche vers l'avant, filaments qui trainent
    a = m.anim('marche', 1.2, 'loop')
    av = S(trail(16), {'corps': (-10, 0, 0)})
    P(a, [(0, M(av, {'corps': (0, 0, -3)})), (0.6, M(av, {'corps': (-2, 0, 3)})), (1.2, M(av, {'corps': (0, 0, -3)}))], bones=ALL, interp='catmullrom')
    P(a, [(0, {'corps': (0, 0, 0)}), (0.6, {'corps': (0, 1.0, 0)}), (1.2, {'corps': (0, 0, 0)})], 'position', bones=['corps'], interp='catmullrom')
    fils_sway(a, 6, 0.6)

    # --- bouffee (1,2 s, jet 0,55) : se gonfle, se penche vers la cible et se vide d'un coup par l'ostiole
    a = m.anim('bouffee', 1.2, 'once')
    gonfle = S(trail(-10), {'corps': (6, 0, 0), 'calotte': (-3, 0, 0)})
    vide = S(trail(24), {'corps': (-38, 0, 0), 'calotte': (-4, 0, 0)})
    P(a, [(0, garde), (0.42, gonfle), (0.55, vide, L), (0.75, M(vide, {'corps': (8, 0, 0)})), (1.2, garde)], bones=ALL)
    P(a, [(0, {'corps': SC(1)}), (0.42, {'corps': (1.2, 1.16, 1.2)}), (0.48, {'corps': (1.23, 1.18, 1.23)}), (0.56, {'corps': (0.84, 0.78, 0.84)}, L),
          (0.7, {'corps': (0.92, 0.9, 0.92)}), (1.2, {'corps': SC(1)})], 'scale', bones=['corps'])
    P(a, [(0, {}), (0.42, {'corps': (0, 1.5, 1.0)}), (0.56, {'corps': (0, -0.5, 2.5)}, L), (1.2, {})], 'position', bones=['corps'])

    # --- semis (1,4 s, crachat 0,8) : recule, ouvre grand la bouche et crache trois petites vesses
    a = m.anim('semis', 1.4, 'once')
    ouvre = S(trail(-8), {'corps': (14, 0, 0), 'calotte': (42, 0, 0)})
    crache = S(trail(14), {'corps': (-14, 0, 0), 'calotte': (30, 0, 0)})
    P(a, [(0, garde), (0.5, ouvre), (0.68, M(ouvre, {'calotte': (6, 0, 0)})), (0.8, crache, L), (0.92, M(crache, {'calotte': (10, 0, 0)})),
          (1.05, M(crache, {'corps': (6, 0, 0)})), (1.4, garde)], bones=ALL)
    P(a, [(0, {'corps': SC(1)}), (0.5, {'corps': (1.06, 1.06, 1.06)}), (0.8, {'corps': (0.94, 0.92, 0.94)}, L), (1.4, {'corps': SC(1)})], 'scale',
      bones=['corps'])

    # --- chute (1,8 s, impact 1,0) : monte et se gonfle, se laisse tomber, s'ecrase, rebondit
    a = m.anim('chute', 1.8, 'once')
    haut = S(trail(-14), {'corps': (4, 0, 0)})
    tombe = S(trail(-40), {'corps': (0, 0, 0)})
    ecrase = S(trail(-70), {'corps': (0, 0, 0)})
    P(a, [(0, garde), (0.6, haut), (0.85, tombe), (1.0, ecrase, L), (1.2, S(trail(20), {'corps': (-4, 0, 0)})), (1.8, garde)], bones=ALL)
    P(a, [(0, {'corps': SC(1)}), (0.6, {'corps': (1.3, 1.25, 1.3)}), (0.85, {'corps': (1.15, 1.35, 1.15)}), (1.0, {'corps': (1.45, 0.58, 1.45)}, L),
          (1.12, {'corps': (0.92, 1.2, 0.92)}), (1.3, {'corps': (1.06, 0.95, 1.06)}), (1.8, {'corps': SC(1)})], 'scale', bones=['corps'])
    P(a, [(0, {}), (0.6, {'corps': (0, 3, 0)}), (1.0, {'corps': (0, -4, 0)}, L), (1.12, {'corps': (0, 1, 0)}), (1.8, {})], 'position', bones=['corps'])
    P(a, [(0, {'calotte': (0, 0, 0)}), (0.95, {'calotte': (0, 0, 0)}), (1.02, {'calotte': (18, 0, 0)}, L), (1.3, {'calotte': (0, 0, 0)}), (1.8, {'calotte': (0, 0, 0)})],
      bones=['calotte'])

    # --- degats (0,4 s) : s'ecrase sous le coup
    a = m.anim('degats', 0.4, 'once')
    P(a, [(0, garde), (0.06, S(trail(-12), {'corps': (12, 0, -6), 'calotte': (12, 0, 0)}), L), (0.4, garde)], bones=ALL)
    P(a, [(0, {'corps': SC(1)}), (0.06, {'corps': (1.14, 0.82, 1.14)}, L), (0.2, {'corps': (0.96, 1.06, 0.96)}), (0.4, {'corps': SC(1)})], 'scale', bones=['corps'])

    # --- mort (2,0 s, figee) : tremble, la calotte s'affaisse, il se degonfle et tombe, une peau vide
    a = m.anim('mort', 2.0, 'hold')
    fr = [(0, garde)]
    for i in range(6):
        fr.append((0.08 + 0.07 * i, {'corps': (6 * (-1) ** i, 0, 8 * (-1) ** i), 'calotte': (8, 0, 0)}, L))
    fr += [(0.7, S(trail(-30), {'corps': (0, 0, 10), 'calotte': (16, 0, 0)})), (1.2, S(trail(-60), {'corps': (-6, 0, 16), 'calotte': (26, 0, 0)}), L),
           (2.0, S(trail(-70), {'corps': (-6, 0, 16), 'calotte': (30, 0, 0)}))]
    P(a, fr, bones=ALL)
    P(a, [(0, {'corps': SC(1)}), (0.45, {'corps': (1.12, 1.1, 1.12)}), (1.2, {'corps': (1.25, 0.5, 1.25)}, L), (2.0, {'corps': (1.3, 0.42, 1.3)})], 'scale',
      bones=['corps'])
    P(a, [(0, {}), (0.45, {'corps': (0, 1, 0)}), (1.2, {'corps': (0, -6, 0)}, L), (2.0, {'corps': (0, -6, 0)})], 'position', bones=['corps'])
