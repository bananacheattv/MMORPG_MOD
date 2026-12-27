# -*- coding: utf-8 -*-
"""Tuyau d'orgue de Vesperal : point faible du grand requiem. Un grand tuyau de bronze verdi plante sur un socle d'ossements
(crane et tibias), bague d'or, bouche du tuyau ou chante une ame violette, flamme d'ame au sommet, deux petits tuyaux a ses
cotes. Muet, un volet de fer ferme sa bouche et on ne peut pas le blesser ; seul celui qui chante peut etre brise.
Pas d'oeuf ni de nom propre (RESSOURCES = False). Clips : repos (il chante), muet, degats, mort."""
import entity_kit as ek
from entity_kit import stamp
from style import BRONZE, BRONZE_NU, OR, OS, OS_SOMBRE, FLAMME, AME_V, CHAINE, C_VES, GLOW_VES

KEY = 'tuyau_orgue'
TITLE = "Tuyau d'orgue"
CLS = 'TuyauOrgue'
ENTITY_CLASS = 'DungeonWeakPoint'
VISIBLE_BOX = (1.2, 2.9, 0)
VIEW_SCALE = 5.0
SHEET_SCALE = 3.0
GIF_SCALE = 3.0
RESSOURCES = False
FRAPPES = {}
COLORS = {'racine': 0, 'tuyau': 5, 'volet': 3, 'flamme': 2}
YEUX = stamp(['KK..KK', 'Kv..vK'], C_VES, glow=GLOW_VES, ay='c', dy=-1)


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    so = m.bone('socle', (0, 0, 0), 'racine')
    m.cube(so, 'dalle', (-10, 0, -10), (20, 3, 20), OS_SOMBRE)
    m.cube(so, 'ossuaire', (-8, 3, -8), (16, 8, 16), OS)
    m.cube(so, 'crane', (-4, 4, -10), (8, 7, 4), OS, deco={'north': [YEUX]})
    for k, (rx, ry) in enumerate(((0, 40), (0, -40))):
        m.cube(so, f'tibia_{k}', (-9, 6, -9.5), (18, 2, 2), OS_SOMBRE, rot=(0, 0, ry * 0.5), origin=(0, 7, -9), share='tibia')
    tu = m.bone('tuyau', (0, 11, 0), 'racine')
    m.cube(tu, 'pied', (-6, 11, -6), (12, 6, 12), OR)
    m.cube(tu, 'corps', (-5, 17, -5), (10, 62, 10), BRONZE)
    m.cube(tu, 'bague', (-5.5, 50, -5.5), (11, 2, 11), OR, inflate=0.1)
    m.cube(tu, 'levre', (-6, 79, -6), (12, 2, 12), OR)
    m.cube(tu, 'ame', (-4, 26, -5.5), (8, 6, 1), AME_V)
    for s, sx in (('d', 1), ('g', -1)):
        m.cube(tu, f'petit_{s}', (8 * sx - 3, 11, -3), (6, 38, 6), BRONZE, share='petit', mirror=sx < 0)
        m.cube(tu, f'petit_{s}_levre', (8 * sx - 3.5, 49, -3.5), (7, 2, 7), OR, share='petit_levre')
        m.cube(tu, f'petit_{s}_ame', (8 * sx - 2, 51, -2), (4, 3, 4), FLAMME, share='petit_ame')
    vo = m.bone('volet', (0, 34, -6), tu)
    m.cube(vo, 'volet_c', (-5, 34, -7), (10, 8, 1), CHAINE)
    fl = m.bone('flamme', (0, 81, 0), tu)
    m.cube(fl, 'flamme_c', (-3, 81, -3), (6, 8, 6), FLAMME)
    m.cube(fl, 'flamme_pointe', (-1.5, 89, -1.5), (3, 4, 3), FLAMME)
    return m


def animations(m):
    L = 'linear'
    P = ek.key_poses
    SC = ek.SC
    # repos (il chante) : la flamme danse, le tuyau vibre, le volet est leve
    a = m.anim('repos', 1.0, 'loop')
    P(a, [(0, {'flamme': SC(1)}), (0.25, {'flamme': (1.15, 1.3, 1.15)}), (0.5, {'flamme': SC(1)}), (0.75, {'flamme': (1.1, 1.2, 1.1)}),
          (1.0, {'flamme': SC(1)})], 'scale', bones=['flamme'])
    P(a, [(0, {'tuyau': SC(1)}), (0.25, {'tuyau': (1.03, 1.0, 1.03)}), (0.5, {'tuyau': SC(1)}), (0.75, {'tuyau': (1.03, 1.0, 1.03)}),
          (1.0, {'tuyau': SC(1)})], 'scale', bones=['tuyau'])
    P(a, [(0, {'volet': (0, 9, 0)}), (1.0, {'volet': (0, 9, 0)})], 'position', bones=['volet'])
    # muet (boucle) : le volet de fer ferme la bouche, la flamme n'est plus qu'une braise
    a = m.anim('muet', 2.0, 'loop')
    P(a, [(0, {'volet': (0, 0, 0)}), (2.0, {'volet': (0, 0, 0)})], 'position', bones=['volet'])
    P(a, [(0, {'flamme': (0.4, 0.3, 0.4)}), (1.0, {'flamme': (0.45, 0.36, 0.45)}), (2.0, {'flamme': (0.4, 0.3, 0.4)})], 'scale', bones=['flamme'])
    a = m.anim('degats', 0.5, 'once')
    P(a, [(0, {}), (0.06, {'tuyau': (8, 0, 10)}, L), (0.25, {'tuyau': (-3, 0, -4)}), (0.5, {})], bones=['tuyau'])
    P(a, [(0, {'flamme': SC(1)}), (0.06, {'flamme': SC(1.6)}, L), (0.5, {'flamme': SC(1)})], 'scale', bones=['flamme'])
    # mort (1 s) : la flamme jaillit, le tuyau se fend et bascule, l'ame s'echappe
    a = m.anim('mort', 1.0, 'hold')
    P(a, [(0, {'flamme': SC(1)}), (0.2, {'flamme': SC(2.2)}, L), (0.32, {'flamme': SC(0.001)}, L), (1.0, {'flamme': SC(0.001)})], 'scale',
      bones=['flamme'])
    P(a, [(0, {}), (0.3, {'tuyau': (0, 0, 8)}), (1.0, {'tuyau': (50, 0, 30)})], bones=['tuyau'])
    P(a, [(0, {}), (0.3, {}), (1.0, {'tuyau': (0, -8, 0)})], 'position', bones=['tuyau'])
