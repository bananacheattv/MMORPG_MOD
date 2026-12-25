# -*- coding: utf-8 -*-
"""Bourdastre : abeille-bourdon cuirassee de la famille du Pallastre. Thorax de roche herisse de touffes cristallines,
abdomen raye navy / vert acide lumineux, grand dard de cristal, mandibules d'os, quatre ailes vitreuses nervurees.
Vole, agressive. Attaques : coup de dard (charge courte), salve de dards, bombe de miel acide (flaque collante)."""
import math

import entity_kit as ek
from entity_kit import Mat, stamp
from style import (P_ROCHE, P_ACIDE, P_CRISTAL, P_ARMURE, NAVY, C, GLOW, ROCHE, ROCHE_CLAIRE, ARMURE, ARMURE_CLAIRE, ARMURE_SOMBRE,
                   CRISTAL, ACIDE, OS, tip)

KEY = 'bourdastre'
TITLE = 'Bourdastre'
CLS = 'Bourdastre'
ENTITY_CLASS = 'BourdastreEntity'
VISIBLE_BOX = (1.2, 1.0, 0)
VIEW_SCALE = 7.0
SHEET_SCALE = 4.0
GIF_SCALE = 4.0
FRAPPES = {'dard': 0.55, 'salve': 0.4, 'bombe': 0.8}

YEUX = stamp(['KK......KK', 'GgK....KgG', 'agK....Kga', 'KaK....KaK'], C, glow=GLOW, ay='t', dy=1)
VITRE = Mat(ek.pal('#5b7a3a', '#86a85a', '#b8d890', '#dff4c4'), level=0.55, noise=0.25, scale=2, grad=0.0, up=0.1, down=-0.1)


def raye(f):
    """Bandes navy / vert acide lumineux sur l'abdomen (larges, regulieres, comme une guepe)."""
    if f.name == 'down':
        return
    period = 4
    for y in range(f.h):
        for x in range(f.w):
            yy = y if f.side else x
            if (yy // 2) % 2 == 0:
                f.px(x, y, P_ACIDE[2] if (x + y) % 3 else P_ACIDE[3], glow=True)
            else:
                f.px(x, y, NAVY if (x * 3 + y) % 5 else P_ARMURE[1])


def touffe(f):
    """Touffes cristallines : points lumineux epars sur le dessus du thorax."""
    if f.name in ('up', 'north', 'south', 'east', 'west'):
        for y in range(f.h):
            for x in range(f.w):
                if (x * 5 + y * 3) % 7 == 0 and (f.name == 'up' or y < 3):
                    f.px(x, y, P_CRISTAL[3], glow=True)


def _wing(kind):
    L, W = (18.0, 7.5) if kind == 'avant' else (13.0, 5.5)

    def shape(u, z, z0):
        k = u / L
        half = W * math.sqrt(max(0.0, 1 - (2 * k - 1) ** 2)) if 0 <= k <= 1 else -1
        c = z0 + 0.8 * k * W
        return None if half < 0 or abs(z - c) > half else min(half - abs(z - c), u, L - u)

    def d(f):
        if f.side:
            for j in range(f.h):
                for i in range(f.w):
                    f.clear(i, j)
            return
        x0, _, zc = f.cube.frm[0], 0, f.cube.frm[2] + f.cube.size[2] / 2
        for j in range(f.h):
            for i in range(f.w):
                x, _, z = f.world(i, j)
                u = x - f.cube.frm[0]
                e = shape(u, z, zc - 1.5)
                if e is None:
                    f.clear(i, j)
                elif e < 0.9:
                    f.px(i, j, P_ACIDE[3], glow=True)
                elif abs(z - (zc - 1.5 + 0.35 * u / L * W)) < 0.5 or (int(u) % 5 == 0 and u > 2):
                    f.px(i, j, P_ACIDE[2], glow=True)
    return d


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 12, -2), 'racine')
    m.cube(co, 'thorax', (-6, 7, -8), (12, 11, 11), ROCHE_CLAIRE, deco={'*': [touffe]})
    m.cube(co, 'collier', (-6.5, 13, -9), (13, 5, 3), ARMURE, deco={'sides': [ek.border(P_ACIDE[2], 'b', glow=True)]})
    ab = m.bone('abdomen', (0, 12, 3), co, rot=(-14, 0, 0))
    m.cube(ab, 'abdomen_1', (-7, 5, 3), (14, 12, 8), Mat(P_ARMURE, level=0.3), deco={'*': [raye]})
    m.cube(ab, 'abdomen_2', (-6, 6, 11), (12, 10, 6), Mat(P_ARMURE, level=0.3), deco={'*': [raye]})
    m.cube(ab, 'abdomen_3', (-4, 7.5, 17), (8, 7, 4), ARMURE_SOMBRE)
    da = m.bone('dard', (0, 11, 21), ab, rot=(8, 0, 0))
    m.cube(da, 'dard_base', (-1.5, 9.5, 21), (3, 3, 3), ARMURE)
    m.cube(da, 'dard_pointe', (-0.5, 10.5, 24), (1, 1, 6), CRISTAL, deco={'*': [tip]})
    h = m.bone('tete', (0, 12, -8), co)
    m.cube(h, 'tete_cube', (-5, 7.5, -15), (10, 9, 7), ARMURE, deco={'north': [YEUX]})
    m.cube(h, 'front', (-4, 16.5, -14), (8, 2, 5), ROCHE)
    for side, sx in (('droite', 1), ('gauche', -1)):
        md = m.bone(f'mandibule_{side}', (2.5 * sx, 8.5, -15), h, rot=(0, -12 * sx, 0))
        m.cube(md, f'mandibule_{side}_cube', (2.5 * sx - 1, 7, -19), (2, 2, 4), OS, share='mandibule', mirror=sx < 0)
        an = m.bone(f'antenne_{side}', (2.5 * sx, 16.5, -13), h, rot=(-40, 0, -18 * sx))
        m.cube(an, f'antenne_{side}_tige', (2.5 * sx - 0.5, 16.5, -13.5), (1, 8, 1), Mat(P_ROCHE, level=0.25), deco={'*': [tip]},
               share='antenne', mirror=sx < 0)
    for side, sx in (('droite', 1), ('gauche', -1)):
        wa = m.bone(f'aile_avant_{side}', (5 * sx, 18, -5), co, rot=(0, -18 * sx, 22 * sx))
        m.cube(wa, f'aile_avant_{side}_vitre', (5 if sx > 0 else -23, 18, -10), (18, 1, 10), VITRE, deco={'*': [_wing('avant')]},
               share='aile_avant', mirror=sx < 0)
        wh = m.bone(f'aile_arriere_{side}', (5 * sx, 17.5, -1), co, rot=(0, -32 * sx, 14 * sx))
        m.cube(wh, f'aile_arriere_{side}_vitre', (5 if sx > 0 else -18, 17.5, -4), (13, 1, 8), VITRE, deco={'*': [_wing('arriere')]},
               share='aile_arriere', mirror=sx < 0)
    for k, z in enumerate((-6, -3, 0)):
        for side, sx in (('droite', 1), ('gauche', -1)):
            p = m.bone(f'patte_{k}_{side}', (4 * sx, 7.5, z), co, rot=(18 - 14 * k, 0, 24 * sx))
            m.cube(p, f'patte_{k}_{side}_cuisse', (4 * sx - 1, 3, z - 1), (2, 5, 2), ARMURE_SOMBRE, share='cuisse_b', mirror=sx < 0)
            m.cube(p, f'patte_{k}_{side}_pied', (4 * sx - 0.5, 0, z - 0.5), (1, 3, 1), ARMURE, deco={'*': [tip]}, share='pied_b', mirror=sx < 0)
    return m


COLORS = {'racine': 0, 'corps': 1, 'abdomen': 1, 'dard': 5, 'tete': 3}
AILES_D = ['aile_avant_droite', 'aile_arriere_droite']
AILES_G = ['aile_avant_gauche', 'aile_arriere_gauche']
ANTENNES = ['antenne_droite', 'antenne_gauche']
MANDIBULES = ['mandibule_droite', 'mandibule_gauche']
PATTES = [f'patte_{k}_{s}' for k in range(3) for s in ('droite', 'gauche')]


def buzz(a, T, cycles, up, down, back=0.0):
    """Battement tres rapide : `cycles` battements sur la duree de l'animation (ailes vibrantes)."""
    for bd, bg in zip(AILES_D, AILES_G):
        kd, kg = [], []
        n = cycles * 2
        for k in range(n + 1):
            t = round(T * k / n, 4)
            z = up if k % 2 == 0 else -down
            kd.append((t, 0, -back, z, 'linear'))
            kg.append((t, 0, back, -z, 'linear'))
        a.key(bd, 'rotation', kd)
        a.key(bg, 'rotation', kg)


def wings(z, back=0.0):
    out = {}
    for bd, bg in zip(AILES_D, AILES_G):
        out[bd] = (0, -back, z)
        out[bg] = (0, back, -z)
    return out


def animations(m):
    P, M, SC = ek.key_poses, ek.M, ek.SC
    L = 'linear'

    # --- repos (0,6 s) : vol stationnaire, ailes vibrantes, corps qui flotte, dard qui oscille
    a = m.anim('repos', 0.6, 'loop')
    buzz(a, 0.6, 6, 30, 30)
    P(a, [(0, {'racine': (0, -0.8, 0)}), (0.3, {'racine': (0, 0.8, 0)}), (0.6, {'racine': (0, -0.8, 0)})], 'position', bones=['racine'])
    P(a, [(0, {'abdomen': (4, 0, 0), 'dard': (4, 0, 0)}), (0.3, {'abdomen': (-3, 0, 0), 'dard': (-4, 0, 0)}), (0.6, {'abdomen': (4, 0, 0), 'dard': (4, 0, 0)})],
      bones=['abdomen', 'dard'])
    ek.sway(a, ANTENNES, 0.6, 6.0, axis=0, phase_step=0.25)
    ek.sway(a, PATTES, 0.6, 6.0, axis=0, phase_step=0.15)

    # --- vol (0,4 s) : corps penche, abdomen en arriere, pattes repliees
    a = m.anim('vol', 0.4, 'loop')
    buzz(a, 0.4, 5, 36, 36, back=8)
    P(a, [(0, {'corps': (14, 0, 0), 'abdomen': (10, 0, 0)}), (0.2, {'corps': (12, 0, 0), 'abdomen': (6, 0, 0)}), (0.4, {'corps': (14, 0, 0), 'abdomen': (10, 0, 0)})],
      bones=['corps', 'abdomen'])
    P(a, [(0, {p: (40, 0, 0) for p in PATTES}), (0.4, {p: (40, 0, 0) for p in PATTES})], bones=PATTES)

    # --- dard (1,2 s, frappe 0,55) : recule, abdomen recourbe sous le corps (dard en avant), charge et pique
    a = m.anim('dard', 1.2, 'once')
    buzz(a, 1.2, 12, 34, 34)
    arme = {'corps': (-16, 0, 0), 'abdomen': (62, 0, 0), 'dard': (30, 0, 0), 'tete': (-10, 0, 0)}
    arme.update({md: (0, 22 * (1 if 'droite' in md else -1), 0) for md in MANDIBULES})
    pique = {'corps': (24, 0, 0), 'abdomen': (78, 0, 0), 'dard': (16, 0, 0), 'tete': (8, 0, 0)}
    P(a, [(0, {}), (0.4, arme), (0.55, pique, L), (0.75, pique), (1.2, {})], bones=['corps', 'abdomen', 'dard', 'tete'] + MANDIBULES)
    P(a, [(0, {}), (0.4, {'racine': (0, 1, 3)}), (0.55, {'racine': (0, -1, -4)}, L), (0.75, {'racine': (0, -1, -4)}), (1.2, {})], 'position', bones=['racine'])

    # --- salve (1,4 s, frappes 0,4 puis toutes les 0,15 s) : abdomen braque vers l'avant, recul a chaque tir
    a = m.anim('salve', 1.4, 'once')
    buzz(a, 1.4, 14, 30, 30)
    vise = {'corps': (-8, 0, 0), 'abdomen': (70, 0, 0), 'dard': (20, 0, 0)}
    frames = [(0, {}), (0.3, vise)]
    for k in range(5):
        s = 0.4 + 0.15 * k
        frames += [(s, M(vise, {'abdomen': (-8, 0, 0), 'corps': (-4, 0, 0)}), L), (s + 0.07, vise, L)]
    frames += [(1.4, {})]
    P(a, frames, bones=['corps', 'abdomen', 'dard'])

    # --- bombe (1,6 s, frappe 0,8) : monte, abdomen gonfle et palpite, lache la goutte de miel acide
    a = m.anim('bombe', 1.6, 'once')
    buzz(a, 1.6, 16, 34, 34)
    gonfle = {'corps': (-10, 0, 0), 'abdomen': (-24, 0, 0), 'dard': (-20, 0, 0)}
    P(a, [(0, {}), (0.5, gonfle), (0.8, M(gonfle, {'abdomen': (40, 0, 0)}), L), (1.0, {'abdomen': (10, 0, 0)}), (1.6, {})], bones=['corps', 'abdomen', 'dard'])
    P(a, [(0, {'abdomen': SC(1)}), (0.4, {'abdomen': (1.1, 1.15, 1.05)}), (0.55, {'abdomen': (1.05, 1.08, 1.02)}), (0.7, {'abdomen': (1.14, 1.2, 1.08)}),
          (0.8, {'abdomen': (0.92, 0.9, 0.95)}, L), (1.1, {'abdomen': SC(1)}), (1.6, {'abdomen': SC(1)})], 'scale', bones=['abdomen'])

    # --- degats (0,4 s) : secousse, ailes qui se figent une fraction de seconde
    a = m.anim('degats', 0.4, 'once')
    choc = M(wings(60), {'corps': (-18, 0, 14), 'abdomen': (-14, 0, 0), 'tete': (14, 0, 0)})
    P(a, [(0, {}), (0.05, choc, L), (0.2, M(wings(-20), {'corps': (6, 0, -6)})), (0.4, {})], bones=AILES_D + AILES_G + ['corps', 'abdomen', 'tete'])
    P(a, [(0, {}), (0.05, {'racine': (0, 1.5, 2)}, L), (0.4, {})], 'position', bones=['racine'])

    # --- mort (1,6 s, figee) : ailes qui s'arretent, se recroqueville (pattes repliees), retombe sur le dos
    a = m.anim('mort', 1.6, 'hold')
    recro = M(wings(-10, 30), {'corps': (0, 0, 170), 'abdomen': (36, 0, 0), 'dard': (20, 0, 0), 'tete': (20, 0, 0)},
              {p: (70, 0, 0) for p in PATTES}, {an: (30, 0, 0) for an in ANTENNES})
    P(a, [(0, {}), (0.2, M(wings(50), {'corps': (0, 0, 30)})), (0.45, M(wings(-30), {'corps': (0, 0, 80)})), (0.9, recro),
          (1.05, M(recro, {'abdomen': (-10, 0, 0)})), (1.2, recro), (1.6, recro)], bones=AILES_D + AILES_G + ['corps', 'abdomen', 'dard', 'tete'] + PATTES + ANTENNES)
    P(a, [(0, {}), (0.9, {'racine': (0, 6, 0)}), (1.6, {'racine': (0, 6, 0)})], 'position', bones=['racine'])
