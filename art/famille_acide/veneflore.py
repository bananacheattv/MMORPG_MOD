# -*- coding: utf-8 -*-
"""Veneflore : fleur carnivore de la famille du Pallastre. Bulbe de roche fendue d'acide enracine au sol, tige cuirassee
annelee de vert, corolle de petales-cristaux lumineux autour d'une gueule dentee, sepales rayes navy / vert.
Ne se deplace pas : tourne vers sa cible. Attaques : volee de graines (eventail), nuage de spores (autour d'elle),
racines qui jaillissent sous la cible apres un telegraphe au sol."""
import entity_kit as ek
from entity_kit import Mat, stamp, border
from style import (P_ROCHE, P_ACIDE, C, GLOW, ROCHE, ROCHE_CLAIRE, ARMURE, ARMURE_CLAIRE, ARMURE_SOMBRE, CRISTAL, ACIDE,
                   stripes, bands, veins, tip)

KEY = 'veneflore'
TITLE = 'Veneflore'
CLS = 'Veneflore'
ENTITY_CLASS = 'VenefloreEntity'
VISIBLE_BOX = (1.2, 2.2, 0)
VIEW_SCALE = 6.0
SHEET_SCALE = 3.5
GIF_SCALE = 3.5
FRAPPES = {'graines': 0.5, 'spores': 1.25, 'racines': 0.6}

YEUX = stamp(['KK......KK', 'KGg....gGK'], C, glow=GLOW, ay='t', dy=1)
GUEULE = stamp([
    'KWwWWwWK',
    'W......W',
    'w......w',
    'W......W',
    'W......W',
    'w......w',
    'W......W',
    'KWwWWwWK',
], C, glow=GLOW)
FEUILLE = Mat(ek.pal('#1d2a14', '#2b3d1a', '#3a5222', '#4c6a2a', '#5f8232'), level=0.45, noise=0.3, scale=2, grad=0.25, rim=0.15)

PETALES = [f'petale_{i}' for i in range(6)]
SEPALES = [f'sepale_{i}' for i in range(4)]
FEUILLES = [f'feuille_{i}' for i in range(4)]
RACINES = [f'racine_{i}' for i in range(4)]
TIGE = ['tige_1', 'tige_2', 'tige_3']


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    bu = m.bone('bulbe', (0, 0, 0), 'racine')
    m.cube(bu, 'socle', (-12, 0, -12), (24, 8, 24), ROCHE)
    m.cube(bu, 'dome', (-9, 8, -9), (18, 7, 18), ROCHE_CLAIRE)
    m.cube(bu, 'col', (-5, 15, -5), (10, 4, 10), ARMURE)
    for i, (x, z, h, rot) in enumerate(((9, -9, 9, (12, 0, -18)), (-10, -7, 7, (16, 0, 20)), (8, 9, 8, (-14, 0, -16)), (-9, 9, 10, (-18, 0, 14)))):
        b = m.bone(f'cristal_{i}', (x, 6, z), bu, rot=rot)
        m.cube(b, f'cristal_{i}_corps', (x - 1.5, 5, z - 1.5), (3, h, 3), CRISTAL)
        m.cube(b, f'cristal_{i}_pointe', (x - 0.5, 5 + h, z - 0.5), (1, 2, 1), CRISTAL)
    # racines rampantes en diagonale (bout cristallin lumineux) : elles se levent et frappent le sol
    for i in range(4):
        b = m.bone(RACINES[i], (0, 2, 0), bu, rot=(0, 45 + 90 * i, 0))
        m.cube(b, f'{RACINES[i]}_base', (-2.5, 0, -22), (5, 4, 12), ARMURE_SOMBRE, deco={'sides': [bands(4)]}, share='racine_base')
        m.cube(b, f'{RACINES[i]}_bout', (-1.5, 0, -29), (3, 3, 7), ARMURE, deco={'*': [tip]}, share='racine_bout')
    # grandes feuilles nervurees
    for i in range(4):
        b = m.bone(FEUILLES[i], (0, 15, 0), bu, rot=(18, 90 * i, 0))
        m.cube(b, f'{FEUILLES[i]}_petiole', (-2, 15, -14), (4, 2, 9), FEUILLE, share='petiole')
        m.cube(b, f'{FEUILLES[i]}_limbe', (-5, 15.5, -30), (10, 2, 16), FEUILLE, deco={'caps': [veins()]}, share='limbe')
        m.cube(b, f'{FEUILLES[i]}_pointe', (-2, 15.5, -35), (4, 2, 5), FEUILLE, deco={'caps': [veins()]}, share='pointe_feuille')
    # tige articulee
    t1 = m.bone('tige_1', (0, 18, 0), bu)
    m.cube(t1, 'tige_1_cube', (-3.5, 18, -3.5), (7, 12, 7), ARMURE, deco={'sides': [bands(5)]})
    t2 = m.bone('tige_2', (0, 30, 0), t1)
    m.cube(t2, 'tige_2_cube', (-3, 30, -3), (6, 10, 6), ARMURE, deco={'sides': [bands(5)]})
    for side, sx in (('droite', 1), ('gauche', -1)):
        m.cube(t2, f'epine_{side}', (3 * sx - 0.5, 33, -0.5), (1, 9, 1), Mat(P_ROCHE, level=0.3), deco={'*': [stripes]},
               rot=(0, 0, -50 * sx), origin=(3 * sx, 33, 0), share='epine_tige', mirror=sx < 0)
    t3 = m.bone('tige_3', (0, 40, 0), t2)
    m.cube(t3, 'tige_3_cube', (-2.5, 40, -2.5), (5, 8, 5), ARMURE_CLAIRE, deco={'sides': [bands(4)]})
    # tete : calice, coeur et gueule, corolle
    h = m.bone('tete', (0, 48, 0), t3)
    m.cube(h, 'calice', (-5, 49, -1), (10, 10, 4), ARMURE, deco={'sides': [border(P_ACIDE[1], 'b', glow=True)]})
    co = m.bone('coeur', (0, 54, -4), h)
    m.cube(co, 'coeur_cube', (-6, 48, -7), (12, 12, 6), ROCHE_CLAIRE, deco={'north': [YEUX]})
    m.cube(co, 'gueule', (-4, 50, -9), (8, 8, 2), ACIDE, deco={'north': [GUEULE]})
    pi = m.bone('pistils', (0, 54, -9), co)
    for k, (x, y) in enumerate(((0, 56), (-2, 52.5), (2, 52.5))):
        m.cube(pi, f'pistil_{k}', (x - 0.5, y - 0.5, -14), (1, 1, 5), CRISTAL, deco={'*': [tip]})
    for i in range(4):
        b = m.bone(SEPALES[i], (0, 54, -1), h, rot=(25, 0, 45 + 90 * i))
        m.cube(b, f'{SEPALES[i]}_cube', (-1.5, 57, -1), (3, 11, 2), Mat(P_ROCHE, level=0.3), deco={'*': [stripes]}, share='sepale')
    for i in range(6):
        b = m.bone(PETALES[i], (0, 54, -5), h, rot=(-15, 0, 30 + 60 * i))
        m.cube(b, f'{PETALES[i]}_corps', (-3, 58, -6), (6, 12, 2), CRISTAL, share='petale')
        m.cube(b, f'{PETALES[i]}_pointe', (-2, 70, -6), (4, 2, 2), CRISTAL, share='petale_pointe')
    return m


COLORS = {'racine': 0, 'bulbe': 1, 'tige_1': 3, 'tige_2': 3, 'tige_3': 3, 'tete': 2, 'coeur': 5, 'pistils': 5}


def animations(m):
    P, M, SC = ek.key_poses, ek.M, ek.SC
    L = 'linear'
    open_ = {p: (12, 0, 0) for p in PETALES}

    # --- repos (3 s) : la tige ondule, la tete hoche, la corolle respire, les feuilles bercent
    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, {}), (0.75, {'tige_1': (0, 0, 3), 'tige_2': (2, 0, 3), 'tige_3': (0, 0, 2), 'tete': (-4, 6, 0)}),
          (1.5, {'tige_1': (-2, 0, 0), 'tige_2': (-2, 0, 0), 'tete': (5, 0, 0)}),
          (2.25, {'tige_1': (0, 0, -3), 'tige_2': (2, 0, -3), 'tige_3': (0, 0, -2), 'tete': (-4, -6, 0)}), (3.0, {})], bones=TIGE + ['tete'])
    ek.sway(a, PETALES, 3.0, 4.0, axis=0, phase_step=1 / 6)
    ek.sway(a, FEUILLES, 3.0, 4.0, axis=0, phase_step=0.25)
    ek.sway(a, SEPALES, 3.0, 3.0, axis=0, phase_step=0.25)
    P(a, [(0, {'coeur': SC(1.0)}), (1.5, {'coeur': SC(1.08)}), (3.0, {'coeur': SC(1.0)})], 'scale', bones=['coeur'])

    # --- alerte (1,6 s, boucle) : ondule en S comme un serpent, corolle grande ouverte
    a = m.anim('alerte', 1.6, 'loop')
    s1 = {'tige_1': (-4, 0, 6), 'tige_2': (-4, 0, -9), 'tige_3': (0, 0, -8), 'tete': (4, 10, 9)}
    s2 = {'tige_1': (-4, 0, -6), 'tige_2': (-4, 0, 9), 'tige_3': (0, 0, 8), 'tete': (4, -10, -9)}
    P(a, [(0, M(s1, open_)), (0.8, M(s2, open_)), (1.6, M(s1, open_))], bones=TIGE + ['tete'] + PETALES)
    ek.sway(a, FEUILLES, 0.8, 6.0, axis=0, phase_step=0.25)
    P(a, [(0, {'coeur': SC(1.05)}), (0.4, {'coeur': SC(1.12)}), (0.8, {'coeur': SC(1.05)}), (1.2, {'coeur': SC(1.12)}), (1.6, {'coeur': SC(1.05)})],
      'scale', bones=['coeur'])

    # --- graines (1,2 s, frappe 0,5) : se cabre en arriere, corolle evasee, detente seche vers l'avant
    a = m.anim('graines', 1.2, 'once')
    cabre = M({'tige_1': (10, 0, 0), 'tige_2': (14, 0, 0), 'tige_3': (10, 0, 0), 'tete': (16, 0, 0)}, {p: (28, 0, 0) for p in PETALES})
    tir = M({'tige_1': (-10, 0, 0), 'tige_2': (-14, 0, 0), 'tige_3': (-8, 0, 0), 'tete': (-16, 0, 0)}, {p: (-12, 0, 0) for p in PETALES})
    P(a, [(0, {}), (0.4, cabre), (0.5, tir, L), (0.62, M(tir, {'tete': (4, 0, 0)}), L), (1.2, {})], bones=TIGE + ['tete'] + PETALES)
    P(a, [(0, {'coeur': SC(1)}), (0.4, {'coeur': SC(1.25)}), (0.5, {'coeur': SC(0.8)}, L), (0.7, {'coeur': SC(0.9)}), (1.2, {'coeur': SC(1)})],
      'scale', bones=['coeur'])
    P(a, [(0, {}), (0.4, {'pistils': (0, 0, 2)}), (0.5, {'pistils': (0, 0, -3)}, L), (1.2, {})], 'position', bones=['pistils'])

    # --- spores (2 s, frappe 1,25) : la corolle se referme en bouton, le coeur gonfle et tremble, eclatement
    a = m.anim('spores', 2.0, 'once')
    bouton = M({'tige_1': (4, 0, 0), 'tige_2': (6, 0, 0), 'tete': (-6, 0, 0)}, {p: (-62, 0, 0) for p in PETALES},
               {f: (-8, 0, 0) for f in FEUILLES})
    vib = [(0.65 + 0.09 * k, M(bouton, {'tete': (0, 0, 3 if k % 2 else -3), 'tige_2': (0, 0, 2 if k % 2 else -2)}), L) for k in range(6)]
    eclat = M({'tige_1': (-4, 0, 0), 'tige_2': (-8, 0, 0), 'tete': (-12, 0, 0)}, {p: (48, 0, 0) for p in PETALES},
              {f: (16, 0, 0) for f in FEUILLES})
    P(a, [(0, {}), (0.55, bouton)] + vib + [(1.15, bouton), (1.25, eclat, L), (1.45, M(eclat, {'tete': (4, 0, 0)}), L), (2.0, {})],
      bones=TIGE + ['tete'] + PETALES + FEUILLES)
    P(a, [(0, {'coeur': SC(1)}), (0.55, {'coeur': SC(1.25)}), (1.15, {'coeur': SC(1.45)}), (1.25, {'coeur': SC(0.75)}, L),
          (1.5, {'coeur': SC(0.9)}), (2.0, {'coeur': SC(1)})], 'scale', bones=['coeur'])

    # --- racines (1,6 s, frappe 0,6) : se dresse, racines levees, puis fouette le sol (tete et racines frappent ensemble)
    a = m.anim('racines', 1.6, 'once')
    dresse = M({'tige_1': (6, 0, 0), 'tige_2': (8, 0, 0), 'tige_3': (6, 0, 0), 'tete': (14, 0, 0)}, {r: (22, 0, 0) for r in RACINES},
               {f: (26, 0, 0) for f in FEUILLES}, open_)
    frappe = M({'tige_1': (-14, 0, 0), 'tige_2': (-22, 0, 0), 'tige_3': (-16, 0, 0), 'tete': (-24, 0, 0)}, {r: (-6, 0, 0) for r in RACINES},
               {f: (-14, 0, 0) for f in FEUILLES}, {p: (-20, 0, 0) for p in PETALES})
    P(a, [(0, {}), (0.45, dresse), (0.6, frappe, L), (0.72, M(frappe, {'tete': (4, 0, 0)}), L), (0.95, frappe), (1.6, {})],
      bones=TIGE + ['tete'] + RACINES + FEUILLES + PETALES)
    P(a, [(0, {}), (0.45, {'racine': (0, 0.5, 0)}), (0.6, {'racine': (0, -0.8, 0)}, L), (0.8, {}), (1.6, {})], 'position', bones=['racine'])

    # --- degats (0,5 s) : la tige encaisse en arriere, la corolle se crispe, les feuilles sursautent
    a = m.anim('degats', 0.5, 'once')
    choc = M({'tige_1': (6, 0, 0), 'tige_2': (10, 0, 4), 'tige_3': (8, 0, 0), 'tete': (14, 0, -6)}, {p: (-28, 0, 0) for p in PETALES},
             {f: (12, 0, 0) for f in FEUILLES})
    P(a, [(0, {}), (0.08, choc, L), (0.2, M(choc, {'tete': (-6, 0, 8)})), (0.5, {})], bones=TIGE + ['tete'] + PETALES + FEUILLES)

    # --- mort (1,8 s, figee) : la corolle fane et retombe, la tige s'affaisse sur le cote, la tete touche le sol
    a = m.anim('mort', 1.8, 'hold')
    sec = M({'tige_1': (0, 0, 6), 'tige_2': (6, 0, 8), 'tete': (14, 0, 6)}, {p: (30, 0, 0) for p in PETALES})
    fane = M({'tige_1': (0, 0, 34), 'tige_2': (10, 0, 38), 'tige_3': (10, 0, 22), 'tete': (30, 0, 10)}, {p: (70, 0, 0) for p in PETALES},
             {f: (-16, 0, 0) for f in FEUILLES}, {r: (-4, 0, 0) for r in RACINES})
    P(a, [(0, {}), (0.4, sec), (1.1, fane), (1.25, M(fane, {'tige_1': (0, 0, -4)})), (1.4, fane), (1.8, fane)],
      bones=TIGE + ['tete'] + PETALES + FEUILLES + RACINES)
    P(a, [(0, {'coeur': SC(1)}), (1.1, {'coeur': SC(0.85)}), (1.8, {'coeur': SC(0.85)})], 'scale', bones=['coeur'])
