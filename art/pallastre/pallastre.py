# -*- coding: utf-8 -*-
"""Pallastre : quadrupede trapu cracheur d'acide. Carapace de roche sombre, grappe de cristaux vert acide lumineux sur le dos,
eventail d'epines rayees sur les flancs, tete cuirassee gris-bleu, poche d'acide lumineuse sous la gorge.

Construit a l'echelle 2 (1 bloc = 32 unites) et affiche a l'echelle 0,5 en jeu : 32 texels par bloc, deux fois plus fin
que les autres entites (rendu voxel dense). Environ 1,8 bloc de long, 1,45 bloc avec les cristaux."""
import math

import entity_kit as ek
from entity_kit import pal, Mat, stamp, border, cracks, blotches, vgrad

KEY = 'pallastre'
TITLE = 'Pallastre'
ENTITY_CLASS = 'PallastreEntity'
VISIBLE_BOX = (1.4, 1.2, 0)
VIEW_SCALE = 7.0
SHEET_SCALE = 4.0
GIF_SCALE = 4.0

P_ROCHE = pal('#1c1820', '#2a2430', '#3a3240', '#4b4250', '#5e5462', '#736878')
P_ARMURE = pal('#262c3d', '#343c52', '#465068', '#5b6680', '#77829a', '#9aa4b8')
P_VENTRE = pal('#181630', '#221f42', '#2e2a58', '#3b376c')
P_ACIDE = pal('#3d6410', '#5c8f17', '#86bd22', '#b0e03a', '#d6f86a', '#f2ffb0')
P_CRISTAL = pal('#6f9a1c', '#94c02a', '#b8dc44', '#d8f06c', '#eefca4')
P_OS = pal('#8f866c', '#b3aa8a', '#d4ccae', '#ece6cf')
NAVY = (26, 30, 54)

ROCHE = Mat(P_ROCHE, level=0.45, noise=0.4, scale=2.5, grad=0.25, up=0.15, down=-0.35, speck=0.04,
            decos=[cracks(P_ACIDE[1:4], n=1.2, length=(3, 7), glow=True, core=P_ACIDE[4], side_only=True)])
ROCHE_CLAIRE = Mat(P_ROCHE, level=0.62, noise=0.38, scale=2, grad=0.2, rim=0.15, speck=0.05,
                   decos=[blotches(0.8, [P_ACIDE[1], P_ACIDE[2]], rad=(0.6, 1.2))])
ARMURE = Mat(P_ARMURE, level=0.5, noise=0.3, scale=2.5, grad=0.25, rim=0.2, speck=0.03)
ARMURE_CLAIRE = Mat(P_ARMURE, level=0.68, noise=0.25, scale=2, grad=0.2, rim=0.2)
VENTRE = Mat(P_VENTRE, level=0.55, noise=0.3, scale=(1, 3), grad=0.2, down=-0.1)
CRISTAL = Mat(P_CRISTAL, level=0.55, noise=0.25, scale=(1, 3), grad=0.55, up=0.4, down=-0.3, rim=0.2, glow=True)
ACIDE = Mat(P_ACIDE, level=0.6, noise=0.45, scale=1.5, grad=0.2, glow=True)
OS = Mat(P_OS, level=0.6, noise=0.2, grad=0.35, up=0.2)

C = {'K': (10, 10, 14), 'G': P_ACIDE[5], 'g': P_ACIDE[3], 'a': P_ACIDE[2], 'W': P_OS[3], 'w': P_OS[2], 'n': NAVY}
GLOW = 'Gga'


def stripes(f):
    """Epine rayee : bandes navy / vert acide le long de la tige, pointe claire lumineuse."""
    if not f.side:
        if f.name == 'up':
            for x in range(f.w):
                for y in range(f.h):
                    f.px(x, y, P_ACIDE[4], glow=True)
        return
    for y in range(f.h):
        lime = (y // 2) % 2 == 0 and y < f.h - 2
        for x in range(f.w):
            if y < 2:
                f.px(x, y, P_ACIDE[4], glow=True)
            elif lime:
                f.px(x, y, P_ACIDE[2], glow=True)
            else:
                f.px(x, y, NAVY if (x + y) % 3 else P_ARMURE[2])


def tige(f):
    """Tige sombre avec bout lumineux (antenne minerale)."""
    if f.name == 'up':
        for x in range(f.w):
            for y in range(f.h):
                f.px(x, y, P_ACIDE[4], glow=True)
    elif f.side:
        for y in range(min(3, f.h)):
            for x in range(f.w):
                f.px(x, y, P_ACIDE[3] if y else P_ACIDE[4], glow=True)


YEUX = stamp([
    'KK..........KK',
    'KGg........gGK',
    'Kaa........aaK',
], C, glow=GLOW, ay='t', dy=4)
NARINES = stamp(['..K....K..', '.Ka....aK.'], C, glow=GLOW, ay='t', dy=1)
DENTS_HAUT = stamp(['W.w.W..W.w.W'], C, ay='b')
DENTS_BAS = stamp(['w.W.w..w.W.w'], C, ay='t')
GRIFFES = stamp(['W.W.W', 'w.w.w'], C, ay='b')


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 14, 0), 'racine')
    m.cube(co, 'ventre', (-9, 9, -12), (18, 6, 26), VENTRE)
    m.cube(co, 'tronc', (-11, 13, -14), (22, 12, 30), ROCHE)
    m.cube(co, 'carapace_avant', (-12, 22, -11), (24, 6, 11), ROCHE_CLAIRE)
    m.cube(co, 'carapace_milieu', (-12, 23, 0), (24, 6, 10), ROCHE_CLAIRE)
    m.cube(co, 'carapace_arriere', (-10, 21, 10), (20, 5, 7), ROCHE)
    m.cube(co, 'bosse_droite', (-14, 17, -7), (4, 7, 13), ROCHE_CLAIRE)
    m.cube(co, 'bosse_gauche', (10, 17, -7), (4, 7, 13), ROCHE_CLAIRE)
    m.cube(co, 'col', (-10, 15, -17), (20, 11, 4), ARMURE)

    # grappe de cristaux lumineux (chacun dans son os : ils se dressent pendant la charge)
    cr = m.bone('cristaux', (0, 28, -2), co)
    specs = [  # nom, pivot, taille (l, h, p), rotation
        ('cristal_1', (-1, 28, -3), (5, 20, 5), (-8, 0, 6)),
        ('cristal_2', (4, 28, 0), (3, 15, 3), (-15, 0, -18)),
        ('cristal_3', (-5, 28, 1), (4, 13, 4), (-12, 0, 22)),
        ('cristal_4', (2, 28, -7), (3, 11, 3), (14, 0, -10)),
        ('cristal_5', (-4, 28, -7), (2, 9, 2), (16, 0, 16)),
        ('cristal_6', (1, 28, 5), (3, 10, 3), (-26, 0, 2)),
        ('cristal_7', (7, 27, -4), (2, 8, 2), (6, 0, -32)),
        ('cristal_8', (-8, 27, -2), (3, 9, 3), (-4, 0, 30)),
    ]
    for nom, piv, (w, h, d), rot in specs:
        b = m.bone(nom, piv, cr, rot=rot)
        m.cube(b, nom + '_corps', (piv[0] - w / 2, piv[1] - 1, piv[2] - d / 2), (w, h, d), CRISTAL)
        if w >= 3:
            m.cube(b, nom + '_pointe', (piv[0] - (w - 2) / 2, piv[1] - 1 + h, piv[2] - (d - 2) / 2), (w - 2, 2, d - 2), CRISTAL)
    for nom, piv, h, rot in (('tige_1', (-6, 27, -9), 15, (10, 0, 14)), ('tige_2', (5, 27, 6), 13, (-20, 0, -12)),
                             ('tige_3', (-3, 27, 8), 11, (-28, 0, 8))):
        b = m.bone(nom, piv, cr, rot=rot)
        m.cube(b, nom + '_cube', (piv[0] - 0.5, piv[1] - 1, piv[2] - 0.5), (1, h, 1), Mat(P_ROCHE, level=0.25, noise=0.2), deco={'*': [tige]})

    # eventails d'epines rayees sur les flancs arriere (droite = +X)
    for side, sx in (('droite', 1), ('gauche', -1)):
        e = m.bone(f'epines_{side}', (12 * sx, 21, 4), co)
        for i in range(6):
            ln = 22 - abs(i - 2) * 2
            z = 0 + i * 2.2
            m.cube(e, f'epine_{side}_{i}', (12 * sx - 0.5, 21, z - 0.5), (1, ln, 1), Mat(P_ARMURE, level=0.3), deco={'*': [stripes]},
                   rot=(-20 - i * 9, 0, -(38 + i * 4) * sx), origin=(12 * sx, 21, z), share=f'epine_{i}', mirror=sx < 0)
    # cou, poche d'acide, tete, machoire
    cu = m.bone('cou', (0, 20, -14), co)
    m.cube(cu, 'cou_plaques', (-7, 14, -19), (14, 10, 6), ARMURE)
    po = m.bone('poche', (0, 13, -19), cu)
    m.cube(po, 'poche_acide', (-4, 8, -24), (8, 6, 7), ACIDE)
    h = m.bone('tete', (0, 19, -18), cu)
    m.cube(h, 'crane', (-7, 13, -28), (14, 10, 11), ARMURE, deco={'north': [YEUX], 'sides': [border(P_ARMURE[1], 'b')]})
    m.cube(h, 'museau', (-5, 12, -32), (10, 7, 4), ARMURE_CLAIRE, deco={'north': [NARINES, DENTS_HAUT]})
    m.cube(h, 'front', (-8, 22, -26), (16, 3, 9), ROCHE_CLAIRE)
    cn = m.bone('corne', (0, 19, -30), h, rot=(-24, 0, 0))
    m.cube(cn, 'corne_cristal', (-1.5, 18, -31.5), (3, 6, 3), CRISTAL)
    for side, sx in (('droite', 1), ('gauche', -1)):
        m.cube(h, f'joue_{side}', (7 if sx > 0 else -9, 13, -26), (2, 6, 8),
               ROCHE, share='joue', mirror=sx < 0)
    mc = m.bone('machoire', (0, 14, -20), h)
    m.cube(mc, 'machoire_bas', (-5, 10, -31), (10, 3, 11), ARMURE, deco={'north': [DENTS_BAS], 'up': [vgrad([P_ACIDE[1], P_ACIDE[2]], glow=True)]})

    # pattes trapues (pivot a l'epaule / la hanche)
    for nom, (px, pz) in {'avant_droite': (7, -9), 'avant_gauche': (-7, -9), 'arriere_droite': (7, 9), 'arriere_gauche': (-7, 9)}.items():
        b = m.bone(f'patte_{nom}', (px, 14, pz), co)
        x0 = px - 3
        m.cube(b, f'patte_{nom}_cuisse', (x0, 4, pz - 3.5), (6, 11, 7), ARMURE, share='cuisse', mirror=px < 0)
        m.cube(b, f'patte_{nom}_pied', (x0 - 0.5, 0, pz - 5), (7, 4, 9), ARMURE_CLAIRE, deco={'north': [GRIFFES]},
               share='pied', mirror=px < 0)
        m.cube(b, f'patte_{nom}_ergot', (x0 + 1.5, 9, pz + 3.5), (3, 4, 2), OS, share='ergot', mirror=px < 0)

    q1 = m.bone('queue_1', (0, 18, 16), co, rot=(12, 0, 0))
    m.cube(q1, 'queue_1_cube', (-5, 14, 16), (10, 7, 7), ROCHE)
    q2 = m.bone('queue_2', (0, 17, 22), q1, rot=(10, 0, 0))
    m.cube(q2, 'queue_2_cube', (-3, 14, 22), (6, 5, 6), ROCHE_CLAIRE)
    m.cube(q2, 'queue_2_cristal', (-1, 19, 23), (2, 4, 2), CRISTAL)
    return m


COLORS = {'racine': 0, 'corps': 1, 'cristaux': 2, 'cou': 3, 'tete': 3, 'machoire': 5, 'poche': 2, 'queue_1': 6,
          'epines_droite': 4, 'epines_gauche': 4}

# ============================================================================================== animations
PATTES = ['patte_avant_droite', 'patte_avant_gauche', 'patte_arriere_droite', 'patte_arriere_gauche']
CRISTAUX = [f'cristal_{i}' for i in range(1, 9)]
LONG = 14.0                    # epaule -> sol


def gait(a, T, amp, phases, stance=0.6, lift=1.6, samples=10):
    """Allure a appuis coherents (voir loup_spectral) : la patte d'appui recule a vitesse constante, revient levee."""
    def angle(p, t):
        u = ((t / T) - p) % 1.0
        if u < stance:
            return amp - 2 * amp * u / stance, u, True
        s = (u - stance) / (1 - stance)
        return -amp + 2 * amp * s, u, False

    for b, p in phases.items():
        ts = sorted({0.0, T} | {round(((p + k) % 1.0) * T, 4) for k in (0.0, stance, stance + (1 - stance) / 2)})
        a.key(b, 'rotation', [(t, angle(p, t)[0], 0, 0, 'linear') for t in ts])
        pk = []
        for t in ts:
            ang, u, st = angle(p, t)
            mid = (not st) and abs((u - stance) / (1 - stance) - 0.5) < 1e-3
            pk.append((t, 0, lift if mid else 0, 0, 'linear'))
        a.key(b, 'position', pk)
    keys = []
    for k in range(samples + 1):
        t = T * k / samples
        best = None
        for b, p in phases.items():
            ang, u, st = angle(p, t)
            if st:
                c = math.cos(math.radians(ang))
                best = c if best is None else max(best, c)
        keys.append((t, 0, -LONG * (1 - (best if best else 1.0)), 0, 'linear'))
    a.key('racine', 'position', keys)


def animations(m):
    P, M, SC = ek.key_poses, ek.M, ek.SC
    L = 'linear'

    # --- repos (3 s) : respiration, cristaux qui ondulent, regard, poche qui pulse
    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, {}), (0.75, {'tete': (3, 8, 0), 'queue_1': (0, 8, 0)}), (1.5, {'corps': (-1, 0, 0), 'cou': (2, 0, 0), 'machoire': (-4, 0, 0)}),
          (2.25, {'tete': (2, -8, 2), 'queue_1': (0, -8, 0)}), (3.0, {})])
    P(a, [(0, {}), (1.5, {'corps': (0, 0.5, 0)}), (3.0, {})], 'position', bones=['corps'])
    P(a, [(0, {'poche': SC(1.0)}), (1.5, {'poche': SC(1.12)}), (3.0, {'poche': SC(1.0)})], 'scale', bones=['poche'])
    ek.sway(a, CRISTAUX, 3.0, 2.5, axis=0, phase_step=0.13)
    ek.sway(a, ['epines_droite', 'epines_gauche'], 3.0, 3.0, axis=2, phase_step=0.5)

    # --- marche (1 s) : pas diagonal lourd, tete qui balance, queue
    a = m.anim('marche', 1.0, 'loop')
    gait(a, 1.0, 22, {'patte_avant_droite': 0.0, 'patte_arriere_gauche': 0.0, 'patte_avant_gauche': 0.5, 'patte_arriere_droite': 0.5})
    P(a, [(0, {'tete': (3, 0, 0), 'queue_1': (0, 10, 0), 'corps': (0, 0, 2)}), (0.25, {'tete': (-2, 0, 0)}),
          (0.5, {'tete': (3, 0, 0), 'queue_1': (0, -10, 0), 'corps': (0, 0, -2)}), (0.75, {'tete': (-2, 0, 0)}),
          (1.0, {'tete': (3, 0, 0), 'queue_1': (0, 10, 0), 'corps': (0, 0, 2)})])
    ek.sway(a, CRISTAUX, 0.5, 3.0, axis=2, phase_step=0.1)

    # --- crachat (1,0 s) : recul + poche gonflee (telegraphe), detente de la tete gueule ouverte (impact a 0,42 s), retour
    a = m.anim('crachat', 1.0, 'once')
    recul = {'corps': (4, 0, 0), 'cou': (16, 0, 0), 'tete': (8, 0, 0), 'machoire': (-6, 0, 0), 'queue_1': (10, 0, 0)}
    tir = {'corps': (-5, 0, 0), 'cou': (-14, 0, 0), 'tete': (-10, 0, 0), 'machoire': (-38, 0, 0), 'queue_1': (-8, 0, 0)}
    P(a, [(0, {}), (0.3, recul), (0.42, tir, L), (0.55, M(tir, {'machoire': (8, 0, 0)}), L), (1.0, {})])
    P(a, [(0, {}), (0.3, {'corps': (0, 0, 1.5)}), (0.42, {'corps': (0, -0.5, -2.5)}, L), (0.55, {'corps': (0, -0.5, -2.5)}), (1.0, {})],
      'position', bones=['corps'])
    P(a, [(0, {'poche': SC(1)}), (0.3, {'poche': SC(1.45)}), (0.42, {'poche': SC(0.75)}, L), (0.6, {'poche': SC(0.85)}), (1.0, {'poche': SC(1)})],
      'scale', bones=['poche'])

    # --- crachat charge (1,9 s) : campe, s'abaisse, cristaux dresses et grossis, tete haute, poche enorme qui tremble ;
    #     detente brutale (impact a 1,1 s), recuperation lente (fenetre pour punir)
    a = m.anim('crachat_charge', 1.9, 'once')
    campe = {'corps': (6, 0, 0), 'cou': (26, 0, 0), 'tete': (14, 0, 0), 'machoire': (-10, 0, 0), 'queue_1': (18, 0, 0), 'queue_2': (10, 0, 0),
             'patte_avant_droite': (-10, 0, -6), 'patte_avant_gauche': (-10, 0, 6), 'patte_arriere_droite': (12, 0, -6), 'patte_arriere_gauche': (12, 0, 6),
             'epines_droite': (0, 0, -18), 'epines_gauche': (0, 0, 18)}
    for i, c in enumerate(CRISTAUX):
        campe[c] = (-6 if i % 2 else 6, 0, 0)
    vib = [(0.5 + 0.08 * k, M(campe, {'tete': (0, 0, 2 if k % 2 else -2), 'corps': (0, 0, 1 if k % 2 else -1)}), L) for k in range(5)]
    tir = {'corps': (-8, 0, 0), 'cou': (-22, 0, 0), 'tete': (-14, 0, 0), 'machoire': (-48, 0, 0), 'queue_1': (-10, 0, 0),
           'epines_droite': (0, 0, 10), 'epines_gauche': (0, 0, -10)}
    P(a, [(0, {}), (0.45, campe)] + vib + [(0.95, campe), (1.1, tir, L), (1.3, M(tir, {'machoire': (12, 0, 0)}), L), (1.9, {})])
    P(a, [(0, {}), (0.45, {'corps': (0, -2, 1.5)}), (0.95, {'corps': (0, -2.5, 2)}), (1.1, {'corps': (0, -0.5, -4)}, L),
          (1.3, {'corps': (0, -0.5, -4)}), (1.9, {})], 'position', bones=['corps'])
    sc = {'poche': SC(1), 'cristaux': SC(1)}
    P(a, [(0, sc), (0.45, {'poche': SC(1.5), 'cristaux': (1.05, 1.18, 1.05)}), (0.95, {'poche': SC(1.8), 'cristaux': (1.08, 1.25, 1.08)}),
          (1.1, {'poche': SC(0.7), 'cristaux': (0.96, 0.92, 0.96)}, L), (1.4, {'poche': SC(0.8), 'cristaux': SC(1)}), (1.9, sc)],
      'scale', bones=['poche', 'cristaux'])

    # --- mort (1,6 s, figee a la fin) : titube, pattes qui cedent, s'effondre sur le flanc, cristaux qui retombent
    a = m.anim('mort', 1.6, 'hold')
    titube = {'corps': (0, 0, 8), 'tete': (10, 0, -10), 'machoire': (-20, 0, 0), 'patte_avant_droite': (14, 0, 0), 'patte_avant_gauche': (-6, 0, 0)}
    effondre = {'corps': (0, 0, 78), 'cou': (-10, 0, 0), 'tete': (18, 0, -14), 'machoire': (-26, 0, 0), 'patte_avant_droite': (30, 0, 22),
                'patte_avant_gauche': (-20, 0, -18), 'patte_arriere_droite': (24, 0, 18), 'patte_arriere_gauche': (-16, 0, -22),
                'queue_1': (0, 20, 0), 'epines_droite': (0, 0, -20), 'epines_gauche': (0, 0, 20)}
    for i, c in enumerate(CRISTAUX):
        effondre[c] = (0, 0, 12 + i * 2)
    P(a, [(0, {}), (0.35, titube), (0.9, effondre), (1.05, M(effondre, {'corps': (0, 0, -6)})), (1.25, effondre), (1.6, effondre)])
    P(a, [(0, {}), (0.35, {'racine': (0, -1, 0)}), (0.9, {'racine': (-6, -6, 0)}), (1.05, {'racine': (-6, -5, 0)}), (1.25, {'racine': (-6, -6, 0)}),
          (1.6, {'racine': (-6, -6, 0)})], 'position', bones=['racine'])
