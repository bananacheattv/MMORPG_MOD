# -*- coding: utf-8 -*-
"""Lys solaire de Ronceraine : point faible de la communion. Un grand lys dore sur une haute tige feuillue, six petales
creme a pointe lumineuse, un coeur de pollen qui capte le soleil et le renvoie a la reine. Il se referme par moments : ferme,
on ne peut pas le blesser. Pas d'oeuf ni de nom propre (RESSOURCES = False). Clips : repos (ouvert), ferme, degats, mort."""
import entity_kit as ek
from style import LYS, FEUILLE, FEUILLE_SOMBRE, VRILLE, LIANE_SOMBRE, POLLEN, POLLEN_VIF, EPINE

KEY = 'lys_solaire'
TITLE = 'Lys solaire'
CLS = 'LysSolaire'
ENTITY_CLASS = 'DungeonWeakPoint'
VISIBLE_BOX = (1.2, 2.8, 0)
VIEW_SCALE = 5.0
SHEET_SCALE = 3.0
GIF_SCALE = 3.0
RESSOURCES = False
FRAPPES = {}
COLORS = {'racine': 0, 'fleur': 5, 'tige': 3}
PETALES = [f'petale_{k}' for k in range(6)]


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    ti = m.bone('tige', (0, 0, 0), 'racine')
    m.cube(ti, 'motte', (-9, 0, -9), (18, 4, 18), LIANE_SOMBRE)
    m.cube(ti, 'tige_c', (-2, 2, -2), (4, 56, 4), VRILLE)
    for k, (y, yaw, ln) in enumerate(((8, 0, 22), (8, 180, 20), (20, 90, 18), (20, 270, 18), (34, 45, 14), (34, 225, 14), (46, 135, 10))):
        fb = m.bone(f'feuille_{k}', (0, y, 0), ti, rot=(0, yaw, 0))
        m.cube(fb, f'feuille_{k}_c', (-3, y, -ln - 1), (6, 1, ln), FEUILLE if k % 2 else FEUILLE_SOMBRE, rot=(28, 0, 0), origin=(0, y, -1),
               share=f'feuille_{ln}_{k % 2}')
    for k, yaw in enumerate((30, 150, 270)):
        m.cube(ti, f'epine_{k}', (-1, 26 + k * 9, -5), (2, 2, 4), EPINE, rot=(0, yaw, 0), origin=(0, 26 + k * 9, 0), share='epine')
    fl = m.bone('fleur', (0, 58, 0), 'racine')
    m.cube(fl, 'calice', (-5, 56, -5), (10, 5, 10), FEUILLE)
    m.cube(fl, 'coeur', (-3, 60, -3), (6, 5, 6), POLLEN)
    for k, (x, z) in enumerate(((-2, -2), (2, -1), (0, 2), (-2, 1), (2, 2))):
        m.cube(fl, f'etamine_{k}', (x - 0.5, 63, z - 0.5), (1, 9, 1), FEUILLE, share='etamine')
        m.cube(fl, f'antheres_{k}', (x - 1, 72, z - 1), (2, 2, 2), POLLEN_VIF, share='anthere')
    for k in range(6):
        pb = m.bone(f'petale_{k}', (0, 60, 0), fl, rot=(0, k * 60, 0))
        m.cube(pb, f'petale_{k}_c', (-4, 60, -5), (8, 22, 2), LYS, rot=(-48, 0, 0), origin=(0, 60, -3), share='petale')
        m.cube(pb, f'petale_{k}_bout', (-2, 81, -6), (4, 5, 2), LYS, rot=(-48, 0, 0), origin=(0, 60, -3), share='petale_bout')
    return m


def animations(m):
    L = 'linear'
    P = ek.key_poses
    SC = ek.SC
    ouvert = {k: (0, 0, 0) for k in PETALES}
    ferme = {k: (40, 0, 0) for k in PETALES}
    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, ouvert), (1.5, {k: (-6, 0, 0) for k in PETALES}), (3.0, ouvert)], bones=PETALES)
    P(a, [(0, {'fleur': (0, 0, 3)}), (1.5, {'fleur': (0, 0, -3)}), (3.0, {'fleur': (0, 0, 3)})], bones=['fleur'])
    P(a, [(0, {'fleur': SC(1)}), (1.5, {'fleur': SC(1.05)}), (3.0, {'fleur': SC(1)})], 'scale', bones=['fleur'])
    # ferme (boucle) : petales replies en bouton, la fleur se balance a peine
    a = m.anim('ferme', 2.0, 'loop')
    P(a, [(0, ferme), (1.0, {k: (37, 0, 0) for k in PETALES}), (2.0, ferme)], bones=PETALES)
    P(a, [(0, {'fleur': SC(0.92)}), (2.0, {'fleur': SC(0.92)})], 'scale', bones=['fleur'])
    a = m.anim('degats', 0.5, 'once')
    P(a, [(0, {}), (0.06, {'fleur': (12, 0, 14)}, L), (0.25, {'fleur': (-4, 0, -6)}), (0.5, {})], bones=['fleur'])
    P(a, [(0, {'fleur': SC(1)}), (0.06, {'fleur': (1.12, 0.9, 1.12)}, L), (0.5, {'fleur': SC(1)})], 'scale', bones=['fleur'])
    # mort (1 s) : la fleur flamboie, eclate en petales, la tige se couche
    a = m.anim('mort', 1.0, 'hold')
    P(a, [(0, {'fleur': SC(1)}), (0.2, {'fleur': SC(1.35)}, L), (0.3, {'fleur': SC(0.001)}, L), (1.0, {'fleur': SC(0.001)})], 'scale', bones=['fleur'])
    P(a, [(0, {}), (0.3, {'tige': (0, 0, 10)}), (1.0, {'tige': (40, 0, 60)})], bones=['tige'])
    P(a, [(0, {}), (0.3, {}), (1.0, {'tige': (0, -30, 0)})], 'position', bones=['tige'])
