# -*- coding: utf-8 -*-
"""Bulbe a spores de Mycorhize : point faible de la floraison. Une enorme vesse-de-loup gonflee, perchee sur un faisceau de
racines tordues, couverte de pores luisants ; des petits champignons poussent a son pied. Tant qu'il en reste un, le Coeur du
Mycelium est protege. Pas d'oeuf ni de nom propre (RESSOURCES = False). Clips : repos, surgit, degats, mort (eclate)."""
import entity_kit as ek
from style import VESSE, RACINE, RACINE_CLAIRE, BIOLUM, PIED, CHAPEAU_PETIT, LAMELLE, MYCELIUM

KEY = 'bulbe_spore'
TITLE = 'Bulbe à spores'
CLS = 'BulbeSpore'
ENTITY_CLASS = 'DungeonWeakPoint'
VISIBLE_BOX = (1.3, 2.6, 0)
VIEW_SCALE = 5.0
SHEET_SCALE = 3.0
GIF_SCALE = 3.0
RESSOURCES = False
FRAPPES = {}
COLORS = {'racine': 0, 'bulbe': 5, 'tige': 3}


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    ti = m.bone('tige', (0, 0, 0), 'racine')
    m.cube(ti, 'souche', (-10, 0, -10), (20, 5, 20), RACINE)
    for k, (x, z, rx, rz) in enumerate(((-5, -4, -10, 8), (5, -3, -8, -10), (0, 6, 12, 0), (-6, 5, 10, 12), (6, 5, 8, -12))):
        m.cube(ti, f'racine_{k}', (x - 2.5, 2, z - 2.5), (5, 34, 5), RACINE if k % 2 else RACINE_CLAIRE, rot=(rx, 0, rz), origin=(x, 2, z),
               share=f'tige_racine_{k % 2}')
    for k, (x, z, ln, yaw) in enumerate(((-12, -8, 12, 40), (12, -6, 10, -40), (0, 13, 12, 180), (-12, 8, 9, 140), (11, 9, 10, -140))):
        m.cube(ti, f'pied_racine_{k}', (x - 2, 0, z - 2), (4, 3, ln), RACINE_CLAIRE, rot=(0, yaw, 0), origin=(x, 0, z), share=f'pr_{ln}')
    for k, (x, z, h, r) in enumerate(((-11, -11, 5, 4), (12, -9, 4, 3), (9, 12, 6, 4))):
        m.cube(ti, f'petit_pied_{k}', (x - 1, 0, z - 1), (2, h, 2), PIED, share=f'pp_{h}')
        m.cube(ti, f'petit_chap_{k}', (x - r, h, z - r), (2 * r, 2, 2 * r), CHAPEAU_PETIT, share=f'pc_{r}')
    bu = m.bone('bulbe', (0, 34, 0), 'racine')
    m.cube(bu, 'bulbe_c', (-14, 36, -14), (28, 22, 28), VESSE)
    m.cube(bu, 'bulbe_h', (-11, 58, -11), (22, 6, 22), VESSE)
    m.cube(bu, 'bulbe_b', (-11, 32, -11), (22, 4, 22), VESSE)
    m.cube(bu, 'bulbe_sommet', (-6, 64, -6), (12, 3, 12), VESSE)
    m.cube(bu, 'pore', (-3, 66.5, -3), (6, 1, 6), BIOLUM)
    for k, (x, y, z, w) in enumerate(((-15, 44, -4, 3), (14, 48, 2, 3), (-4, 52, -15, 3), (5, 40, 14, 4), (-15, 54, 6, 2), (10, 56, -12, 2))):
        sx = 1 if x > 0 else 0
        m.cube(bu, f'pore_{k}', (x - sx, y, z), (w if abs(x) < 14 else 1, w, w if abs(z) < 14 else 1), BIOLUM, share=f'pore_{k}')
    m.cube(bu, 'collerette', (-12, 33, -12), (24, 2, 24), MYCELIUM, deco={'sides': [ek.tatter(2, seed=1.0)]})
    m.cube(bu, 'lamelle', (-10, 31.5, -10), (20, 1, 20), LAMELLE)
    return m


def animations(m):
    L = 'linear'
    P = ek.key_poses
    SC = ek.SC
    a = m.anim('repos', 2.4, 'loop')
    P(a, [(0, {'bulbe': SC(1)}), (0.3, {'bulbe': SC(1.08)}), (0.6, {'bulbe': SC(1.0)}), (0.8, {'bulbe': SC(1.05)}), (1.2, {'bulbe': SC(1)}),
          (2.4, {'bulbe': SC(1)})], 'scale', bones=['bulbe'])
    P(a, [(0, {'bulbe': (0, 0, 3)}), (1.2, {'bulbe': (0, 0, -3)}), (2.4, {'bulbe': (0, 0, 3)})], bones=['bulbe'])
    # surgit (1 s) : les racines percent le sol, le bulbe monte et se gonfle
    a = m.anim('surgit', 1.0, 'once')
    P(a, [(0, {'tige': (0, -40, 0), 'bulbe': (0, -60, 0)}), (0.5, {'tige': (0, 2, 0), 'bulbe': (0, -6, 0)}), (0.75, {'bulbe': (0, 3, 0)}), (1.0, {})],
      'position', bones=['tige', 'bulbe'])
    P(a, [(0, {'bulbe': SC(0.3)}), (0.6, {'bulbe': SC(0.8)}), (0.8, {'bulbe': SC(1.2)}), (1.0, {'bulbe': SC(1)})], 'scale', bones=['bulbe'])
    a = m.anim('degats', 0.5, 'once')
    P(a, [(0, {'bulbe': SC(1)}), (0.06, {'bulbe': (1.15, 0.85, 1.15)}, L), (0.2, {'bulbe': (0.92, 1.1, 0.92)}), (0.5, {'bulbe': SC(1)})], 'scale',
      bones=['bulbe'])
    P(a, [(0, {}), (0.06, {'bulbe': (10, 0, 12)}, L), (0.25, {'bulbe': (-4, 0, -6)}), (0.5, {})], bones=['bulbe'])
    # mort (1 s) : enfle, eclate, les racines se fletrissent et rentrent dans le sol
    a = m.anim('mort', 1.0, 'hold')
    P(a, [(0, {'bulbe': SC(1)}), (0.25, {'bulbe': SC(1.4)}, L), (0.32, {'bulbe': SC(0.001)}, L), (1.0, {'bulbe': SC(0.001)})], 'scale',
      bones=['bulbe'])
    P(a, [(0, {}), (0.3, {}), (1.0, {'tige': (0, -36, 0)})], 'position', bones=['tige'])
    P(a, [(0, {}), (0.3, {'tige': (0, 0, 6)}), (1.0, {'tige': (14, 0, 20)})], bones=['tige'])
