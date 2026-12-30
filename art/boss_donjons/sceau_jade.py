# -*- coding: utf-8 -*-
"""Sceau imperial de Jadeon : point faible du Regard de l'Empereur. Un grand sceau de jade flotte dans le dos de l'empereur
pendant sa meditation : socle carre, dessous grave de caracteres qui luisent, poignee en dragon enroule, gland cramoisi.
On ne peut le frapper qu'en restant hors du regard de l'empereur. Pas d'oeuf ni de nom propre (RESSOURCES = False).
Clips (ordre des points faibles) : repos (flotte et tourne doucement), apparition (jaillit en tournoyant),
degats (frappe : il tremble, se fend), mort (eclate)."""
import entity_kit as ek
from style import JADE, JADE_SOMBRE, JADE_PALE, CRAMOISI, ESPRIT_J, OR, SCEAU

KEY = 'sceau_jade'
TITLE = 'Sceau impérial de jade'
CLS = 'SceauJade'
ENTITY_CLASS = 'DungeonWeakPoint'
VISIBLE_BOX = (1.4, 2.2, 0)
VIEW_SCALE = 4.0
SHEET_SCALE = 2.6
GIF_SCALE = 3.0
RESSOURCES = False
FRAPPES = {}
COLORS = {'racine': 0, 'sceau': 1, 'dragon': 2, 'gland': 3}


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    s = m.bone('sceau', (0, 22, 0), 'racine')
    m.cube(s, 'socle', (-9, 10, -9), (18, 12, 18), SCEAU)
    m.cube(s, 'socle_or', (-9.5, 20, -9.5), (19, 2, 19), OR)
    m.cube(s, 'socle_bas', (-9.5, 10, -9.5), (19, 2, 19), OR)
    m.cube(s, 'socle_esprit', (-7, 9, -7), (14, 1, 14), ESPRIT_J)
    m.cube(s, 'plateau', (-7, 22, -7), (14, 3, 14), JADE_SOMBRE)
    # poignee : dragon enroule sur lui-meme (corps en anneau, tete dressee, crete d'or)
    d = m.bone('dragon', (0, 25, 0), s)
    for k, (x, z, a) in enumerate(((-4, -4, 0), (4, -4, 90), (4, 4, 180), (-4, 4, 270))):
        m.cube(d, f'anneau_{k}', (x - 3, 25, z - 3), (6, 5, 6), JADE, rot=(0, a, 0), origin=(x, 27, z), share='anneau')
    m.cube(d, 'corps_haut', (-3, 29, -3), (6, 6, 6), JADE)
    m.cube(d, 'cou', (-2, 34, -5), (4, 7, 4), JADE, rot=(-20, 0, 0), origin=(0, 34, -3))
    m.cube(d, 'tete', (-3, 39, -10), (6, 5, 8), JADE_PALE, rot=(-10, 0, 0), origin=(0, 40, -5))
    m.cube(d, 'machoire', (-2.5, 37, -11), (5, 2, 5), JADE_PALE, rot=(-10, 0, 0), origin=(0, 40, -5))
    m.cube(d, 'yeux', (-3.5, 41, -8), (7, 1, 2), ESPRIT_J, rot=(-10, 0, 0), origin=(0, 40, -5))
    m.cube(d, 'crete', (-0.5, 43, -7), (1, 4, 9), OR, rot=(-10, 0, 0), origin=(0, 40, -5))
    for sx in (1, -1):
        m.cube(d, f'corne_{sx}', (2 * sx - 0.5, 43, -4), (1, 4, 1), OR, rot=(-30, 0, 20 * sx), origin=(2 * sx, 43, -4), share='corne')
    m.cube(d, 'queue', (2, 26, 5), (3, 3, 7), JADE, rot=(0, 40, 0), origin=(3, 27, 6))
    # gland cramoisi qui pend d'un cote
    g = m.bone('gland', (9, 18, 0), s)
    m.cube(g, 'cordon', (9.5, 6, -0.5), (1, 12, 1), CRAMOISI)
    m.cube(g, 'noeud', (8.5, 6, -1.5), (3, 3, 3), OR)
    m.cube(g, 'gland_c', (8.5, 0, -1.5), (3, 6, 3), CRAMOISI)
    return m


def animations(m):
    SC = ek.SC
    L = 'linear'
    P = ek.key_poses
    # --- repos (3 s) : flotte, tourne doucement sur lui-meme, le gland balance
    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, {'sceau': (0, 0, 0)}, 'catmullrom'), (1.5, {'sceau': (0, 3, 0)}, 'catmullrom'), (3.0, {'sceau': (0, 0, 0)}, 'catmullrom')],
      'position', bones=['sceau'])
    P(a, [(0, {'sceau': (0, 0, 0)}, L), (3.0, {'sceau': (0, 90, 0)}, L)], bones=['sceau'])
    ek.sway(a, ['gland'], 1.5, 10, axis=2)
    # --- apparition (1,0 s) : jaillit du sol en tournoyant
    a = m.anim('apparition', 1.0, 'once')
    P(a, [(0, {'racine': SC(0.05)}), (0.6, {'racine': SC(1.15)}), (1.0, {'racine': SC(1)})], 'scale', bones=['racine'])
    P(a, [(0, {'racine': (0, 0, 0)}, L), (1.0, {'racine': (0, 360, 0)})], bones=['racine'])
    # --- degats (0,5 s) : tremble violemment, le dragon se cabre
    a = m.anim('degats', 0.5, 'once')
    P(a, [(0, {'sceau': (0, 0, 0)}), (0.05, {'sceau': (8, 0, 6)}, L), (0.15, {'sceau': (-6, 0, -5)}, L), (0.25, {'sceau': (4, 0, 3)}, L),
          (0.5, {'sceau': (0, 0, 0)})], bones=['sceau'])
    P(a, [(0, {'dragon': (0, 0, 0)}), (0.08, {'dragon': (-20, 0, 0)}, L), (0.5, {'dragon': (0, 0, 0)})], bones=['dragon'])
    P(a, [(0, {'racine': SC(1)}), (0.06, {'racine': SC(1.12)}, L), (0.5, {'racine': SC(1)})], 'scale', bones=['racine'])
    # --- mort (0,8 s, figee) : gonfle puis eclate
    a = m.anim('mort', 0.8, 'hold')
    P(a, [(0, {'racine': SC(1)}), (0.3, {'racine': SC(1.25)}), (0.45, {'racine': SC(0.01)}, L), (0.8, {'racine': SC(0.01)})], 'scale',
      bones=['racine'])
    P(a, [(0, {'sceau': (0, 0, 0)}), (0.3, {'sceau': (0, 120, 0)})], bones=['sceau'])
