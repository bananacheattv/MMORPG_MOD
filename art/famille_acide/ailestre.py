# -*- coding: utf-8 -*-
"""Ailestre : papillon de nuit geant de la famille du Pallastre. Corps de roche cuirasse annele d'acide, gros yeux
lumineux, antennes minerales, quatre ailes de membrane navy nervurees de vert acide avec des ocelles lumineux.
Vole. Attaques : poudre d'ecailles (cone devant lui), rafale d'ecailles a tete chercheuse (3 vagues), plongeon."""
import math

import entity_kit as ek
from entity_kit import Mat, stamp
from style import (P_ROCHE, P_ACIDE, P_AILE, NAVY, C, GLOW, ROCHE, ROCHE_CLAIRE, ARMURE, ARMURE_CLAIRE, ARMURE_SOMBRE, CRISTAL, ACIDE,
                   bands, tip)

KEY = 'ailestre'
TITLE = 'Ailestre'
CLS = 'Ailestre'
ENTITY_CLASS = 'AilestreEntity'
VISIBLE_BOX = (1.8, 1.0, 0)
VIEW_SCALE = 6.0
SHEET_SCALE = 3.5
GIF_SCALE = 3.5
FRAPPES = {'poudre': 0.65, 'rafale': 0.45, 'plongeon': 0.7}

MEMBRANE = Mat(P_AILE, level=0.45, noise=0.25, scale=3, grad=0.0, up=0.1, down=-0.1)
YEUX = stamp(['GgG', 'gaa', 'GgG'], C, glow=GLOW)


def _front(u, z):
    """Aile avant (u = distance a la racine, z) : vrai si dans la membrane, et distance au bord."""
    k = u / 28.0
    zf = -5.5 - 7.5 * k ** 0.7
    zb = 3.0 - 10.5 * k ** 2.2
    if u < 0 or u > 27.5 or z < zf or z > zb:
        return None
    return min(z - zf, zb - z, 27.5 - u, u + 0.5 if z > 0 else 99)


def _hind(u, z):
    k = u / 19.0
    zf = 0.5 + 1.5 * k
    zb = 9.0 + 6.5 * math.sin(math.pi * min(k, 1.0) * 0.85)
    if 7.5 <= u <= 11.5:                                  # queue d'hirondelle
        zb = max(zb, 21.5 - abs(u - 9.5) * 1.2)
    if u < 0 or u > 18.5 or z < zf or z > zb:
        return None
    return min(z - zf, zb - z, 18.5 - u)


def wing(kind):
    """Membrane decoupee (texels hors de l'aile effaces), nervures, bord lumineux, ocelle ; faces laterales invisibles."""
    shape, root, spot, r_spot = (_front, (4, -1.5), (21, -7.0), 3.4) if kind == 'avant' else (_hind, (3, 2.0), (11, 11.5), 2.8)

    def d(f):
        if f.side:
            for j in range(f.h):
                for i in range(f.w):
                    f.clear(i, j)
            return
        for j in range(f.h):
            for i in range(f.w):
                x, _, z = f.world(i, j)
                u = x - root[0]
                e = shape(u, z)
                if e is None:
                    f.clear(i, j)
                    continue
                ds = math.hypot(u - (spot[0] - root[0]), z - spot[1])
                if e < 1.0:
                    f.px(i, j, P_ACIDE[3], glow=True)
                elif ds < r_spot * 0.3:
                    f.px(i, j, P_ACIDE[5], glow=True)
                elif ds < r_spot * 0.62:
                    f.px(i, j, NAVY)
                elif ds < r_spot:
                    f.px(i, j, P_ACIDE[2] if ds < r_spot * 0.82 else P_ACIDE[3], glow=True)
                else:
                    ang = math.atan2(z - root[1], max(u, 0.01))
                    for k in range(6):                     # nervures en eventail depuis la racine
                        a = -1.1 + k * 0.42 if kind == 'avant' else -0.2 + k * 0.38
                        if abs(math.sin(ang - a)) * math.hypot(u, z - root[1]) < 0.55 and u > 2:
                            f.px(i, j, P_ACIDE[1] if u < 10 else P_ACIDE[2], glow=u >= 10)
                            break
                    else:
                        if e < 2.2 and (i * 7 + j * 3) % 5 == 0:
                            f.px(i, j, P_ACIDE[4], glow=True)
    return d


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 12, 0), 'racine')
    m.cube(co, 'thorax', (-5, 8, -7), (10, 9, 11), ARMURE, deco={'sides': [bands(6)]})
    m.cube(co, 'collier', (-5.5, 13, -8), (11, 5, 4), ROCHE_CLAIRE)
    ab = m.bone('abdomen', (0, 12, 4), co, rot=(-8, 0, 0))
    m.cube(ab, 'abdomen_1', (-4.5, 8, 4), (9, 8, 6), ROCHE, deco={'sides': [bands(5, 2)]})
    m.cube(ab, 'abdomen_2', (-3.5, 8.5, 10), (7, 7, 6), ROCHE, deco={'sides': [bands(4, 1)]})
    m.cube(ab, 'abdomen_3', (-2.5, 9.5, 16), (5, 5, 5), ROCHE_CLAIRE)
    m.cube(ab, 'dard', (-1, 10.5, 21), (2, 2, 4), CRISTAL)
    h = m.bone('tete', (0, 13, -7), co)
    m.cube(h, 'tete_cube', (-4, 9.5, -13), (8, 7, 6), ARMURE_CLAIRE)
    for side, sx in (('droite', 1), ('gauche', -1)):
        m.cube(h, f'oeil_{side}', (4 if sx > 0 else -7, 10.5, -12.5), (3, 5, 5), ACIDE, deco={'*': [YEUX]}, share='oeil', mirror=sx < 0)
        a = m.bone(f'antenne_{side}', (2 * sx, 16.5, -12), h, rot=(-35, 0, -22 * sx))
        m.cube(a, f'antenne_{side}_tige', (2 * sx - 0.5, 16.5, -12.5), (1, 12, 1), Mat(P_ROCHE, level=0.25), deco={'*': [tip]},
               share='antenne', mirror=sx < 0)
    m.cube(h, 'trompe', (-0.5, 7.5, -13), (1, 2, 2), ARMURE_SOMBRE)
    # ailes (droite = +X) : membranes d'un texel d'epaisseur, decoupees dans la texture
    for side, sx in (('droite', 1), ('gauche', -1)):
        wa = m.bone(f'aile_avant_{side}', (4 * sx, 15, -3), co, rot=(0, 0, 18 * sx))
        x0 = 4 if sx > 0 else -32
        m.cube(wa, f'aile_avant_{side}_membrane', (x0, 15, -14), (28, 1, 18), MEMBRANE, deco={'*': [wing('avant')]},
               share='aile_avant', mirror=sx < 0)
        wh = m.bone(f'aile_arriere_{side}', (3 * sx, 14, 1), co, rot=(0, 0, 10 * sx))
        x0 = 3 if sx > 0 else -22
        m.cube(wh, f'aile_arriere_{side}_membrane', (x0, 14, 0), (19, 1, 22), MEMBRANE, deco={'*': [wing('arriere')]},
               share='aile_arriere', mirror=sx < 0)
    # six pattes fines repliees sous le thorax
    for k, z in enumerate((-5, -1.5, 2)):
        for side, sx in (('droite', 1), ('gauche', -1)):
            p = m.bone(f'patte_{k}_{side}', (3 * sx, 8.5, z), co, rot=(10 - 12 * k, 0, 28 * sx))
            m.cube(p, f'patte_{k}_{side}_cube', (3 * sx - 0.5, 2, z - 0.5), (1, 7, 1), ARMURE_SOMBRE, deco={'*': [tip]},
                   share='patte', mirror=sx < 0)
    return m


COLORS = {'racine': 0, 'corps': 1, 'abdomen': 1, 'tete': 3}
AILES_D = ['aile_avant_droite', 'aile_arriere_droite']
AILES_G = ['aile_avant_gauche', 'aile_arriere_gauche']
ANTENNES = ['antenne_droite', 'antenne_gauche']
PATTES = [f'patte_{k}_{s}' for k in range(3) for s in ('droite', 'gauche')]


def flap(a, T, up, down, lag=0.06, samples=8, extra=None):
    """Battement d'ailes : z de +up (haut) a -down (bas) ; les ailes arriere suivent avec un leger retard."""
    for i, (bd, bg) in enumerate(zip(AILES_D, AILES_G)):
        keys_d, keys_g = [], []
        for k in range(samples + 1):
            t = T * k / samples
            ph = 2 * math.pi * (t / T - (lag if i else 0))
            z = (up - down) / 2 + (up + down) / 2 * math.cos(ph)
            keys_d.append((round(t, 4), 0, 0, z))
            keys_g.append((round(t, 4), 0, 0, -z))
        a.key(bd, 'rotation', keys_d)
        a.key(bg, 'rotation', keys_g)


def wings(z, back=0.0):
    """Pose des quatre ailes : z (haut +), back : ailes ramenees vers l'arriere (y)."""
    out = {}
    for bd, bg in zip(AILES_D, AILES_G):
        out[bd] = (0, -back, z)
        out[bg] = (0, back, -z)
    return out


def animations(m):
    P, M, SC = ek.key_poses, ek.M, ek.SC
    L = 'linear'

    # --- repos (0,8 s) : vol stationnaire, battements amples, corps qui monte quand les ailes descendent
    a = m.anim('repos', 0.8, 'loop')
    flap(a, 0.8, 42, 22)
    P(a, [(0, {'racine': (0, -1, 0)}), (0.4, {'racine': (0, 1.2, 0)}), (0.8, {'racine': (0, -1, 0)})], 'position', bones=['racine'])
    P(a, [(0, {'abdomen': (4, 0, 0), 'tete': (-2, 0, 0)}), (0.4, {'abdomen': (-4, 0, 0), 'tete': (2, 0, 0)}), (0.8, {'abdomen': (4, 0, 0), 'tete': (-2, 0, 0)})],
      bones=['abdomen', 'tete'])
    ek.sway(a, ANTENNES, 0.8, 6.0, axis=0, phase_step=0.2)
    ek.sway(a, PATTES, 0.8, 5.0, axis=0, phase_step=0.12)

    # --- vol (0,5 s) : battements rapides, corps penche vers l'avant
    a = m.anim('vol', 0.5, 'loop')
    flap(a, 0.5, 55, 30, lag=0.08)
    P(a, [(0, {'corps': (8, 0, 0), 'abdomen': (6, 0, 0)}), (0.25, {'corps': (6, 0, 0), 'abdomen': (-2, 0, 0)}), (0.5, {'corps': (8, 0, 0), 'abdomen': (6, 0, 0)})],
      bones=['corps', 'abdomen'])
    P(a, [(0, {'racine': (0, -1.5, 0)}), (0.25, {'racine': (0, 1.5, 0)}), (0.5, {'racine': (0, -1.5, 0)})], 'position', bones=['racine'])
    ek.sway(a, ANTENNES, 0.5, 10.0, axis=0, phase_step=0.25, base={b: (12, 0, 0) for b in ANTENNES})

    # --- poudre (1,3 s, frappe 0,65) : se cabre ailes dressees qui fremissent, puis grand battement vers l'avant
    a = m.anim('poudre', 1.3, 'once')
    leve = M(wings(78, 10), {'corps': (-24, 0, 0), 'abdomen': (14, 0, 0), 'tete': (10, 0, 0)})
    vib = [(0.32 + 0.06 * k, M(leve, wings(-6 if k % 2 else 6)), L) for k in range(5)]
    coup = M(wings(-48, -18), {'corps': (16, 0, 0), 'abdomen': (-10, 0, 0), 'tete': (-8, 0, 0)})
    P(a, [(0, {}), (0.3, leve)] + vib + [(0.6, leve), (0.65, coup, L), (0.8, M(coup, wings(10)), L), (1.3, {})],
      bones=AILES_D + AILES_G + ['corps', 'abdomen', 'tete'])
    P(a, [(0, {}), (0.3, {'racine': (0, 3, 2)}), (0.6, {'racine': (0, 4, 3)}), (0.65, {'racine': (0, 0, -3)}, L), (1.3, {})],
      'position', bones=['racine'])

    # --- rafale (1,6 s, frappes 0,45 / 0,8 / 1,15) : trois battements secs, l'abdomen se recourbe a chaque tir
    a = m.anim('rafale', 1.6, 'once')
    haut, bas = wings(60), wings(-36)
    frames = [(0, {})]
    for s in (0.45, 0.8, 1.15):
        frames += [(s - 0.17, M(haut, {'abdomen': (-6, 0, 0), 'corps': (-6, 0, 0)})), (s, M(bas, {'abdomen': (22, 0, 0), 'corps': (6, 0, 0)}), L)]
    frames += [(1.6, {})]
    P(a, frames, bones=AILES_D + AILES_G + ['abdomen', 'corps'])

    # --- plongeon (1,8 s, frappe 0,7) : remonte, ailes repliees en fleche, pique nez en bas, puis se redresse
    a = m.anim('plongeon', 1.8, 'once')
    arme = M(wings(70, 0), {'corps': (-18, 0, 0)})
    pique = M(wings(22, 48), {'corps': (38, 0, 0), 'abdomen': (-14, 0, 0), 'tete': (-10, 0, 0)}, {b: (-30, 0, 0) for b in ANTENNES})
    P(a, [(0, {}), (0.45, arme), (0.7, pique, L), (1.1, pique), (1.3, M(wings(-40), {'corps': (-20, 0, 0)})), (1.45, wings(55)),
          (1.6, wings(-30)), (1.8, {})], bones=AILES_D + AILES_G + ['corps', 'abdomen', 'tete'] + ANTENNES)

    # --- degats (0,5 s) : secousse, ailes qui claquent vers le haut, petit decrochage
    a = m.anim('degats', 0.5, 'once')
    choc = M(wings(70), {'corps': (-14, 0, 16), 'abdomen': (18, 0, 0), 'tete': (12, 0, 0)})
    P(a, [(0, {}), (0.06, choc, L), (0.18, M(wings(-30), {'corps': (6, 0, -8)})), (0.32, wings(30)), (0.5, {})],
      bones=AILES_D + AILES_G + ['corps', 'abdomen', 'tete'])
    P(a, [(0, {}), (0.06, {'racine': (0, -2.5, 2)}, L), (0.25, {'racine': (0, -1, 0)}), (0.5, {})], 'position', bones=['racine'])

    # --- mort (1,6 s, figee) : battements desordonnes, ailes qui se referment au-dessus du dos, bascule sur le flanc
    a = m.anim('mort', 1.6, 'hold')
    ferme = M({'aile_avant_droite': (0, 0, 84), 'aile_arriere_droite': (0, 0, 80), 'aile_avant_gauche': (0, 0, -84),
               'aile_arriere_gauche': (0, 0, -80)}, {'corps': (10, 0, 82), 'abdomen': (-12, 0, 0), 'tete': (14, 0, 0)},
              {b: (30, 0, 0) for b in PATTES})
    P(a, [(0, {}), (0.15, wings(40)), (0.3, wings(-20)), (0.42, wings(30)), (0.55, M(wings(-10), {'corps': (0, 0, 30)})), (1.0, ferme),
          (1.15, M(ferme, {'corps': (0, 0, -6)})), (1.3, ferme), (1.6, ferme)], bones=AILES_D + AILES_G + ['corps', 'abdomen', 'tete'] + PATTES)
    P(a, [(0, {}), (1.0, {'racine': (-3, -9, 0)}), (1.6, {'racine': (-3, -9, 0)})], 'position', bones=['racine'])
