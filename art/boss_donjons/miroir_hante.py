# -*- coding: utf-8 -*-
"""Miroir hante d'Ysolde : point faible du bal masque. Une grande psyche au cadre dore sur pieds griffus, la glace piquee
par le temps ; un voile de velours noir la couvre. Quand le reflet de la comtesse y passe, le voile se releve et sa
silhouette spectrale apparait dans la glace : c'est le seul miroir qu'on peut briser.
Pas d'oeuf ni de nom propre (RESSOURCES = False). Clips : repos (voile releve, reflet), garde (voile baisse), degats, mort."""
import entity_kit as ek
from entity_kit import stamp
from style import DORURE, OR, GLACE, SPECTRE, VELOURS_VOILE, ARGENT, C_YSO, GLOW_YSO

KEY = 'miroir_hante'
TITLE = 'Miroir hanté'
CLS = 'MiroirHante'
ENTITY_CLASS = 'DungeonWeakPoint'
VISIBLE_BOX = (1.4, 2.6, 0)
VIEW_SCALE = 4.4
SHEET_SCALE = 2.8
GIF_SCALE = 2.8
RESSOURCES = False
FRAPPES = {}
COLORS = {'racine': 0, 'cadre': 3, 'glace': 5, 'reflet': 2, 'voile': 1}

SILHOUETTE = stamp(['....ssss....', '...sSSSSs...', '...sSSSSs...', '...sSSSSs...', '....sSSs....', '..ss.ee.ss..', '.sSs.ss.sSs.', '.sSSssssSSs.', '..sSSSSSSs..', '...sSSSSs...', '...sSSSSs...', '....sSSs....', '....sSSs....', '...sSSSSs...', '..sSSSSSSs..', '..sSSSSSSs..', '.sSSSSSSSSs.', '.sSSSSSSSSs.', 'sSSSSSSSSSSs', 'sSSSSSSSSSSs', 'sSSSSSSSSSSs', 'sSSSSSSSSSSs', 'sSSSSSSSSSSs', 'eSSSSSSSSSSe', '.eSeSSeSSeS.', '..e.e..e.e..'], C_YSO, glow=GLOW_YSO, ay='c')


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    ca = m.bone('cadre', (0, 0, 0), 'racine')
    for s, sx in (('d', 1), ('g', -1)):
        m.cube(ca, f'pied_{s}', (9 * sx - 2, 0, -7), (4, 3, 14), DORURE, share='pied')
        m.cube(ca, f'griffe_{s}', (9 * sx - 2.5, 0, -8), (5, 2, 2), OR, share='griffe')
        m.cube(ca, f'montant_{s}', (11 * sx - 1.5, 3, -1.5), (3, 44, 3), DORURE, share='montant')
        m.cube(ca, f'volute_{s}', (11 * sx - 2.5, 44, -2), (5, 5, 4), OR, share='volute')
    m.cube(ca, 'cadre_g', (-10, 6, -2), (3, 40, 4), DORURE)
    m.cube(ca, 'cadre_d', (7, 6, -2), (3, 40, 4), DORURE)
    m.cube(ca, 'cadre_bas', (-10, 4, -2), (20, 3, 4), DORURE)
    m.cube(ca, 'cadre_haut', (-10, 45, -2), (20, 3, 4), DORURE)
    m.cube(ca, 'fronton', (-7, 48, -2), (14, 4, 4), DORURE)
    m.cube(ca, 'cimier', (-3, 52, -2), (6, 5, 4), OR)
    m.cube(ca, 'perle', (-1, 57, -1), (2, 2, 2), ARGENT)
    gl = m.bone('glace', (0, 26, 0), ca)
    m.cube(gl, 'glace_c', (-7, 7, -1), (14, 38, 2), GLACE)
    rf = m.bone('reflet', (0, 26, -1.2), gl)
    m.cube(rf, 'reflet_c', (-6, 9, -1.6), (12, 34, 1), GLACE, deco={'north': [SILHOUETTE]})
    m.cube(rf, 'reflet_halo', (-7, 8, -1.3), (14, 36, 1), SPECTRE, inflate=-0.45)
    vo = m.bone('voile', (0, 50, 0), 'racine')
    m.cube(vo, 'voile_c', (-12, 6, -4), (24, 44, 1), VELOURS_VOILE, deco={'sides': [ek.tatter(3, seed=2.2)]})
    m.cube(vo, 'voile_tringle', (-13, 49, -4.5), (26, 2, 2), OR)
    return m


def animations(m):
    L = 'linear'
    P = ek.key_poses
    SC = ek.SC
    # repos (vulnerable) : le voile est roule en haut, le reflet de la comtesse palpite dans la glace
    a = m.anim('repos', 1.6, 'loop')
    P(a, [(0, {'voile': (1, 0.08, 1)}), (1.6, {'voile': (1, 0.08, 1)})], 'scale', bones=['voile'])
    P(a, [(0, {'reflet': SC(1)}), (0.8, {'reflet': (1.06, 1.03, 1)}), (1.6, {'reflet': SC(1)})], 'scale', bones=['reflet'])
    P(a, [(0, {}), (0.8, {'reflet': (0, 1, 0)}), (1.6, {})], 'position', bones=['reflet'])
    # garde : le voile tombe et couvre la glace, le reflet s'efface
    a = m.anim('garde', 2.0, 'loop')
    P(a, [(0, {'voile': SC(1)}), (2.0, {'voile': SC(1)})], 'scale', bones=['voile'])
    P(a, [(0, {'voile': (2, 0, 0)}), (1.0, {'voile': (-2, 0, 0)}), (2.0, {'voile': (2, 0, 0)})], bones=['voile'])
    P(a, [(0, {'reflet': SC(0.01)}), (2.0, {'reflet': SC(0.01)})], 'scale', bones=['reflet'])
    a = m.anim('degats', 0.5, 'once')
    P(a, [(0, {}), (0.06, {'cadre': (0, 0, 4)}, L), (0.25, {'cadre': (0, 0, -2)}), (0.5, {})], bones=['cadre'])
    P(a, [(0, {'reflet': SC(1)}), (0.06, {'reflet': (1.3, 1.1, 1)}, L), (0.5, {'reflet': SC(1)})], 'scale', bones=['reflet'])
    P(a, [(0, {'voile': (1, 0.08, 1)}), (0.5, {'voile': (1, 0.08, 1)})], 'scale', bones=['voile'])
    # mort (1 s) : le reflet hurle et se disperse, la glace vole en eclats, le cadre bascule
    a = m.anim('mort', 1.0, 'hold')
    P(a, [(0, {'reflet': SC(1)}), (0.15, {'reflet': (1.4, 1.2, 1)}, L), (0.3, {'reflet': SC(0.01)}, L), (1.0, {'reflet': SC(0.01)})], 'scale',
      bones=['reflet'])
    P(a, [(0, {'glace': SC(1)}), (0.3, {'glace': SC(1)}), (0.4, {'glace': (1.1, 1.05, 3)}, L), (0.5, {'glace': SC(0.01)}, L),
          (1.0, {'glace': SC(0.01)})], 'scale', bones=['glace'])
    P(a, [(0, {}), (0.4, {'cadre': (0, 0, 4)}), (1.0, {'cadre': (-24, 0, 16)})], bones=['cadre'])
    P(a, [(0, {'voile': (1, 0.08, 1)}), (1.0, {'voile': (1, 0.08, 1)})], 'scale', bones=['voile'])
