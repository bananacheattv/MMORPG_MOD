# -*- coding: utf-8 -*-
"""Cloche de brume de Morvran : point faible de l'appel des noyes. Potence de bois noye plantee dans le pont, chaines,
et une vieille cloche de navire en bronze verdi couverte de runes, dont la bouche luit de la lueur des noyes. Tant qu'il en
reste une qui sonne, Morvran est protege. Pas d'oeuf ni de nom propre (RESSOURCES = False). Clips : repos, surgit, degats,
mort (bris)."""
import entity_kit as ek
from entity_kit import pal, Mat, stamp, rivets
from style import BOIS_NOYE, FER, SPECTRE, ALGUE, P_SPECTRE, runes_spectrales, barnacles

KEY = 'cloche_brume'
TITLE = 'Cloche de brume'
CLS = 'ClocheBrume'
ENTITY_CLASS = 'DungeonWeakPoint'
VISIBLE_BOX = (1.4, 3, 0)
VIEW_SCALE = 5.0
SHEET_SCALE = 3.0
GIF_SCALE = 3.0
RESSOURCES = False
FRAPPES = {}
COLORS = {'racine': 0, 'cloche': 5, 'battant': 3}

P_BRONZE = pal('#1c2a22', '#2c4434', '#3e5e46', '#5a7a4e', '#7e8a4a', '#a89448', '#d0b66a')
BRONZE = Mat(P_BRONZE, level=0.5, noise=0.3, scale=1.5, grad=0.35, up=0.2, rim=0.25, decos=[runes_spectrales, barnacles(0.6)])


def bouche(f):
    """Bouche de la cloche vue d'en dessous : lueur des noyes."""
    cx, cy = (f.w - 1) / 2, (f.h - 1) / 2
    for y in range(f.h):
        for x in range(f.w):
            d = max(abs(x - cx) / max(1, cx), abs(y - cy) / max(1, cy))
            f.px(x, y, P_SPECTRE[5] if d < 0.4 else P_SPECTRE[4] if d < 0.75 else P_BRONZE[1], glow=d < 0.75)


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    po = m.bone('potence', (0, 0, 0), 'racine')
    m.cube(po, 'socle', (-12, 0, -12), (24, 5, 24), BOIS_NOYE)
    for sx in (1, -1):
        m.cube(po, f'montant_{sx}', (13 * sx - 2.5, 0, -2.5), (5, 72, 5), BOIS_NOYE, share='montant')
    m.cube(po, 'traverse', (-17, 70, -3), (34, 6, 6), BOIS_NOYE, deco={'sides': [rivets((120, 120, 120), (30, 30, 30), every=8)]})
    for k, x in enumerate((-15, 12)):
        m.cube(po, f'algue_{k}', (x, 44, -3.5), (3, 26, 1), ALGUE, deco={'sides': [ek.tatter(3, seed=k + 1.0)]}, share='algue_p')
    cl = m.bone('cloche', (0, 70, 0), 'racine')
    m.cube(cl, 'chaine', (-1.5, 60, -1.5), (3, 10, 3), FER)
    m.cube(cl, 'couronne', (-5, 56, -5), (10, 5, 10), BRONZE)
    m.cube(cl, 'epaule', (-8, 48, -8), (16, 8, 16), BRONZE)
    m.cube(cl, 'robe', (-10, 32, -10), (20, 16, 20), BRONZE)
    m.cube(cl, 'levre', (-12, 28, -12), (24, 5, 24), BRONZE, deco={'down': [bouche]})
    m.cube(cl, 'coeur', (-8, 28.5, -8), (16, 1, 16), SPECTRE, deco={'*': [bouche]})
    ba = m.bone('battant', (0, 46, 0), cl)
    m.cube(ba, 'battant_tige', (-1, 24, -1), (2, 22, 2), FER)
    m.cube(ba, 'battant_boule', (-3, 20, -3), (6, 6, 6), SPECTRE)
    return m


def animations(m):
    L = 'linear'
    P = ek.key_poses
    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, {'cloche': (0, 0, 8), 'battant': (0, 0, -6)}), (0.75, {'cloche': (4, 0, 0), 'battant': (-4, 0, 0)}),
          (1.5, {'cloche': (0, 0, -8), 'battant': (0, 0, 6)}), (2.25, {'cloche': (-4, 0, 0), 'battant': (4, 0, 0)}),
          (3.0, {'cloche': (0, 0, 8), 'battant': (0, 0, -6)})], bones=['cloche', 'battant'])
    # surgit (1 s) : la potence monte du pont, la cloche tombe au bout de sa chaine et sonne
    a = m.anim('surgit', 1.0, 'once')
    P(a, [(0, {'potence': (0, -76, 0), 'cloche': (0, -76, 0)}), (0.5, {'potence': (0, 2, 0), 'cloche': (0, 12, 0)}), (0.7, {'cloche': (0, -3, 0)}),
          (1.0, {})], 'position', bones=['potence', 'cloche'])
    P(a, [(0, {}), (0.7, {'cloche': (0, 0, 30), 'battant': (0, 0, -30)}), (0.85, {'cloche': (0, 0, -16)}), (1.0, {'cloche': (0, 0, 8)})],
      bones=['cloche', 'battant'])
    a = m.anim('degats', 0.5, 'once')
    P(a, [(0, {}), (0.08, {'cloche': (0, 0, 34), 'battant': (0, 0, -40)}, L), (0.25, {'cloche': (0, 0, -18), 'battant': (0, 0, 20)}), (0.5, {})],
      bones=['cloche', 'battant'])
    # mort (1 s) : la chaine casse, la cloche tombe, se fend et s'enfonce ; la potence s'effondre
    a = m.anim('mort', 1.0, 'hold')
    P(a, [(0, {}), (0.35, {'cloche': (0, -34, 0)}, L), (0.45, {'cloche': (0, -30, 0)}), (1.0, {'cloche': (0, -60, 0), 'potence': (0, -40, 0)})],
      'position', bones=['cloche', 'potence'])
    P(a, [(0, {}), (0.35, {'cloche': (20, 0, 30)}), (1.0, {'cloche': (30, 0, 70), 'potence': (0, 0, 20)})], bones=['cloche', 'potence'])
    P(a, [(0, {}), (0.45, {'cloche': (1.1, 0.9, 1.1)}), (1.0, {'cloche': (0.001, 0.001, 0.001)}, L)], 'scale', bones=['cloche'])
