# -*- coding: utf-8 -*-
"""Bulle d'abysse de Thalassar : point faible de la mecanique « abysses ». Une sphere d'eau des profondeurs, sombre et
tourbillonnante, veinee de lumiere cyan, autour d'un coeur lumineux ; deux anneaux d'ecume tournent autour. Le leviathan la
crache vers un joueur : frappee, elle repart vers lui. Pas d'oeuf ni de nom propre (RESSOURCES = False).
Clips : repos, surgit, degats, mort (eclate)."""
import entity_kit as ek
from style import EAU_ABYSSE, COEUR_ABYSSE

KEY = 'bulle_abysse'
TITLE = 'Bulle d’abysse'
CLS = 'BulleAbysse'
ENTITY_CLASS = 'DungeonWeakPoint'
VISIBLE_BOX = (1.3, 1.3, 0)
VIEW_SCALE = 6.0
SHEET_SCALE = 4.0
GIF_SCALE = 4.0
RESSOURCES = False
FRAPPES = {}
COLORS = {'racine': 0, 'bulle': 5, 'anneaux': 3}


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    bu = m.bone('bulle', (0, 22, 0), 'racine')
    # sphere en voxels : trois paves croises + paliers d'angle (silhouette ronde)
    m.cube(bu, 'b_x', (-13, 13, -9), (26, 18, 18), EAU_ABYSSE)
    m.cube(bu, 'b_y', (-9, 9, -9), (18, 26, 18), EAU_ABYSSE)
    m.cube(bu, 'b_z', (-9, 13, -13), (18, 18, 26), EAU_ABYSSE)
    m.cube(bu, 'b_c', (-11, 11, -11), (22, 22, 22), EAU_ABYSSE)
    m.cube(bu, 'coeur', (-5, 17, -5), (10, 10, 10), COEUR_ABYSSE, inflate=0.0)
    m.cube(bu, 'reflet', (-8, 30.5, -12.5), (5, 3, 1), COEUR_ABYSSE)
    an = m.bone('anneaux', (0, 22, 0), 'bulle')
    for j, rot in enumerate(((22, 0, 12), (-18, 45, -22))):
        for k, (fx, fz, sx, sz) in enumerate(((-16, -16, 32, 2), (-16, 14, 32, 2), (-16, -14, 2, 28), (14, -14, 2, 28))):
            m.cube(an, f'anneau_{j}_{k}', (fx, 21.5, fz), (sx, 1, sz), COEUR_ABYSSE, rot=rot, origin=(0, 22, 0), share=f'anneau_{k}')
    return m


def animations(m):
    L = 'linear'
    P = ek.key_poses
    SC = ek.SC
    a = m.anim('repos', 2.0, 'loop')
    P(a, [(0, {'bulle': SC(1)}), (0.5, {'bulle': (1.06, 0.95, 1.06)}), (1.0, {'bulle': SC(1)}), (1.5, {'bulle': (0.95, 1.06, 0.95)}), (2.0, {'bulle': SC(1)})],
      'scale', bones=['bulle'])
    P(a, [(0, {'bulle': (0, 0, 0), 'anneaux': (0, 0, 0)}), (1.0, {'bulle': (0, 180, 0), 'anneaux': (0, -360, 0)}, L),
          (2.0, {'bulle': (0, 360, 0), 'anneaux': (0, -720, 0)}, L)], bones=['bulle', 'anneaux'])
    a = m.anim('surgit', 0.6, 'once')
    P(a, [(0, {'bulle': SC(0.1)}), (0.35, {'bulle': SC(1.2)}), (0.6, {'bulle': SC(1)})], 'scale', bones=['bulle'])
    a = m.anim('degats', 0.4, 'once')
    P(a, [(0, {'bulle': SC(1)}), (0.05, {'bulle': (1.3, 0.75, 1.3)}, L), (0.2, {'bulle': (0.85, 1.2, 0.85)}), (0.4, {'bulle': SC(1)})], 'scale',
      bones=['bulle'])
    a = m.anim('mort', 0.6, 'hold')
    P(a, [(0, {'bulle': SC(1)}), (0.12, {'bulle': SC(1.5)}, L), (0.18, {'bulle': SC(0.001)}, L), (0.6, {'bulle': SC(0.001)})], 'scale', bones=['bulle'])
