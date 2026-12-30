# -*- coding: utf-8 -*-
"""Enclume runique de Fornax : point faible de la forge. Une grande enclume naine de fonte posee sur un billot de pierre
grave de runes ; au-dessus flotte un marteau runique que plus aucune main ne tient. Le marteau leve, l'enclume est froide et
protegee ; quand il s'abat, l'enclume rougit (braise, runes vives) : c'est le moment de la frapper.
Pas d'oeuf ni de nom propre (RESSOURCES = False). Clips : repos (rouge, marteau retombe), garde (marteau leve), degats, mort."""
import entity_kit as ek
from style import FONTE, FONTE_NUE, FONTE_RUNES, CUIVRE, CUIVRE_BAGUES, BRAISE, PIERRE_FORGE

KEY = 'enclume_runique'
TITLE = 'Enclume runique'
CLS = 'EnclumeRunique'
ENTITY_CLASS = 'DungeonWeakPoint'
VISIBLE_BOX = (1.6, 2.6, 0)
VIEW_SCALE = 4.4
SHEET_SCALE = 2.8
GIF_SCALE = 2.8
RESSOURCES = False
FRAPPES = {}
COLORS = {'racine': 0, 'enclume': 3, 'marteau': 5, 'braise': 2}


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    so = m.bone('socle', (0, 0, 0), 'racine')
    m.cube(so, 'billot', (-11, 0, -9), (22, 14, 18), PIERRE_FORGE)
    m.cube(so, 'billot_cercle', (-11.5, 10, -9.5), (23, 2, 19), CUIVRE)
    en = m.bone('enclume', (0, 14, 0), 'racine')
    m.cube(en, 'pied', (-7, 14, -6), (14, 5, 12), FONTE_NUE)
    m.cube(en, 'taille', (-5, 19, -4), (10, 5, 8), FONTE)
    m.cube(en, 'table', (-12, 24, -7), (24, 7, 14), FONTE_RUNES)
    m.cube(en, 'bigorne', (-20, 25, -4), (8, 5, 8), FONTE_NUE)
    m.cube(en, 'bigorne_pointe', (-25, 26, -2.5), (5, 3, 5), FONTE_NUE)
    m.cube(en, 'talon', (12, 25, -5), (5, 6, 10), FONTE_NUE)
    br = m.bone('braise', (0, 31, 0), en)
    m.cube(br, 'braise_c', (-11, 31, -6), (22, 1, 12), BRAISE)
    ma = m.bone('marteau', (0, 40, 0), 'racine')
    m.cube(ma, 'manche', (-1.5, 40, -1.5), (3, 26, 3), CUIVRE_BAGUES)
    m.cube(ma, 'tete', (-9, 32, -5), (18, 9, 10), FONTE_RUNES)
    m.cube(ma, 'tete_bande', (-2, 31.5, -5.5), (4, 10, 11), CUIVRE)
    return m


def animations(m):
    L = 'linear'
    P = ek.key_poses
    SC = ek.SC
    # repos (vulnerable) : le marteau vient de frapper et repose sur l'enclume, la table est rouge, la braise palpite
    a = m.anim('repos', 1.0, 'loop')
    P(a, [(0, {'marteau': (0, 0, 0)}), (1.0, {'marteau': (0, 0, 0)})], 'position', bones=['marteau'])
    P(a, [(0, {'marteau': (0, 0, 8)}), (0.5, {'marteau': (0, 0, 10)}), (1.0, {'marteau': (0, 0, 8)})], bones=['marteau'])
    P(a, [(0, {'braise': SC(1)}), (0.5, {'braise': (1.0, 2.2, 1.0)}), (1.0, {'braise': SC(1)})], 'scale', bones=['braise'])
    # garde (boucle) : le marteau flotte tres haut, tourne lentement ; la braise est presque eteinte
    a = m.anim('garde', 2.0, 'loop')
    P(a, [(0, {'marteau': (0, 30, 0)}), (1.0, {'marteau': (0, 33, 0)}), (2.0, {'marteau': (0, 30, 0)})], 'position', bones=['marteau'])
    P(a, [(0, {'marteau': (0, 0, -20)}), (1.0, {'marteau': (0, 180, -24)}), (2.0, {'marteau': (0, 360, -20)})], bones=['marteau'])
    P(a, [(0, {'braise': (1, 0.2, 1)}), (2.0, {'braise': (1, 0.2, 1)})], 'scale', bones=['braise'])
    a = m.anim('degats', 0.5, 'once')
    P(a, [(0, {}), (0.06, {'enclume': (0, 0, 6)}, L), (0.25, {'enclume': (0, 0, -2)}), (0.5, {})], bones=['enclume'])
    P(a, [(0, {'braise': SC(1)}), (0.06, {'braise': (1.1, 3.0, 1.1)}, L), (0.5, {'braise': SC(1)})], 'scale', bones=['braise'])
    # mort (1 s) : la braise jaillit, l'enclume se fend et bascule, le marteau tombe a cote
    a = m.anim('mort', 1.0, 'hold')
    P(a, [(0, {'braise': SC(1)}), (0.15, {'braise': (1.2, 4.0, 1.2)}, L), (0.3, {'braise': SC(0.001)}, L), (1.0, {'braise': SC(0.001)})], 'scale',
      bones=['braise'])
    P(a, [(0, {}), (0.3, {'enclume': (0, 0, 6)}), (1.0, {'enclume': (20, 0, 34)})], bones=['enclume'])
    P(a, [(0, {}), (0.3, {}), (1.0, {'enclume': (4, -6, 0)})], 'position', bones=['enclume'])
    P(a, [(0, {}), (0.4, {'marteau': (0, 6, 0)}), (1.0, {'marteau': (16, -26, 0)}, L)], 'position', bones=['marteau'])
    P(a, [(0, {}), (1.0, {'marteau': (0, 0, 90)}, L)], bones=['marteau'])
