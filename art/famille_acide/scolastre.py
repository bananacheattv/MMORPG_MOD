# -*- coding: utf-8 -*-
"""Scolastre : mille-pattes geant de la famille du Pallastre. Huit anneaux de plaques cuirassees (roche et gris-bleu
alternes), une epine de cristal lumineuse sur chaque anneau, seize pattes rayees, tete a grandes pinces d'os,
antennes minerales, cerques en queue. Rampe en ondulant. Attaques : morsure bondissante, gerbe d'acide en couronne,
enfouissement puis surgissement sous la cible."""
import math

import entity_kit as ek
from entity_kit import Mat, stamp, border
from style import (P_ROCHE, P_ACIDE, P_ARMURE, NAVY, C, GLOW, ROCHE, ROCHE_CLAIRE, ARMURE, ARMURE_CLAIRE, ARMURE_SOMBRE, VENTRE,
                   CRISTAL, ACIDE, OS, stripes, tip, bands)

KEY = 'scolastre'
TITLE = 'Scolastre'
CLS = 'Scolastre'
ENTITY_CLASS = 'ScolastreEntity'
VISIBLE_BOX = (1.2, 0.7, 0)
VIEW_SCALE = 5.0
SHEET_SCALE = 3.0
GIF_SCALE = 3.0
FRAPPES = {'morsure': 0.5, 'gerbe': 0.75, 'fouir': 0.9}
N = 8
SEG = 9
Z0 = -34

YEUX = stamp(['GK......KG', 'aK......Ka'], C, glow=GLOW, ay='t', dy=1)
SEGS = [f'anneau_{k}' for k in range(1, N + 1)]
PATTES_D = [f'patte_{k}_droite' for k in range(1, N + 1)]
PATTES_G = [f'patte_{k}_gauche' for k in range(1, N + 1)]
EPINES = [f'epine_{k}' for k in range(1, N + 1)]


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    parent = 'racine'
    for k in range(1, N + 1):
        z = Z0 + SEG * (k - 1)
        w = 12 if k < N - 1 else (10 if k == N - 1 else 8)
        b = m.bone(SEGS[k - 1], (0, 5, z), parent)
        mat = ARMURE if k % 2 else ROCHE
        m.cube(b, f'{SEGS[k - 1]}_plaque', (-w / 2, 2, z), (w, 7, SEG), mat, deco={'sides': [border(P_ACIDE[1], 'b', glow=True)]})
        m.cube(b, f'{SEGS[k - 1]}_ventre', (-w / 2 + 1, 1, z + 1), (w - 2, 1, SEG - 2), VENTRE)
        m.cube(b, f'{SEGS[k - 1]}_crete', (-w / 2 + 1.5, 9, z + 1.5), (w - 3, 1, SEG - 3), ROCHE_CLAIRE if k % 2 else ARMURE_CLAIRE)
        e = m.bone(EPINES[k - 1], (0, 10, z + SEG / 2), b, rot=(18, 0, 0))
        h = 6 if k % 2 else 4
        m.cube(e, f'{EPINES[k - 1]}_cristal', (-1, 10, z + SEG / 2 - 1), (2, h, 2), CRISTAL, deco={'*': [tip]})
        for side, sx, names in (('droite', 1, PATTES_D), ('gauche', -1, PATTES_G)):
            p = m.bone(names[k - 1], (w / 2 * sx, 4, z + SEG / 2), b, rot=(0, 0, -8 * sx))
            x0 = w / 2 if sx > 0 else -w / 2 - 6
            m.cube(p, f'{names[k - 1]}_femur', (x0, 3, z + SEG / 2 - 1), (6, 2, 2), ARMURE_SOMBRE, deco={'*': [bands(3)]},
                   share='femur', mirror=sx < 0)
            xt = w / 2 + 5 if sx > 0 else -w / 2 - 6
            m.cube(p, f'{names[k - 1]}_tibia', (xt, -1, z + SEG / 2 - 0.5), (1, 5, 1), ARMURE, deco={'*': [tip]}, share='tibia', mirror=sx < 0)
        parent = SEGS[k - 1]
    # tete et pinces (enfant du premier anneau)
    t = m.bone('tete', (0, 5, Z0), SEGS[0])
    m.cube(t, 'tete_cube', (-6, 2, Z0 - 9), (12, 8, 9), ARMURE_CLAIRE, deco={'north': [YEUX]})
    m.cube(t, 'tete_front', (-5, 10, Z0 - 8), (10, 2, 7), ROCHE)
    for side, sx in (('droite', 1), ('gauche', -1)):
        pn = m.bone(f'pince_{side}', (3.5 * sx, 4, Z0 - 8), t, rot=(0, -20 * sx, 0))
        m.cube(pn, f'pince_{side}_base', (3.5 * sx - 1.5, 3, Z0 - 13), (3, 3, 5), OS, share='pince_base', mirror=sx < 0)
        m.cube(pn, f'pince_{side}_crochet', (3.5 * sx - 1 - 1.5 * sx, 3.5, Z0 - 17), (2, 2, 4), ACIDE, share='pince_crochet', mirror=sx < 0)
        an = m.bone(f'antenne_{side}', (3 * sx, 10, Z0 - 7), t, rot=(-30, -25 * sx, 0))
        m.cube(an, f'antenne_{side}_tige', (3 * sx - 0.5, 10, Z0 - 21), (1, 1, 14), Mat(P_ROCHE, level=0.25), deco={'*': [bands(3)]},
               share='antenne_s', mirror=sx < 0)
    # cerques en queue (enfant du dernier anneau)
    zq = Z0 + SEG * N
    for side, sx in (('droite', 1), ('gauche', -1)):
        cq = m.bone(f'cerque_{side}', (2 * sx, 5, zq), SEGS[-1], rot=(-10, 25 * sx, 0))
        m.cube(cq, f'cerque_{side}_tige', (2 * sx - 0.5, 4.5, zq), (1, 1, 10), Mat(P_ARMURE, level=0.3), deco={'*': [stripes]},
               share='cerque', mirror=sx < 0)
    return m


COLORS = {'racine': 0, 'tete': 3}
PINCES = ['pince_droite', 'pince_gauche']
ANTENNES = ['antenne_droite', 'antenne_gauche']


def legs_wave(a, T, amp_y, lift, phase_per_seg=0.11, samples=8, extra=None):
    """Onde metachronale : chaque paire de pattes balance (y) et se leve (z) avec un retard d'un anneau a l'autre."""
    for k in range(N):
        for names, sx, off in ((PATTES_D, 1, 0.0), (PATTES_G, -1, 0.5)):
            keys = []
            for s in range(samples + 1):
                t = T * s / samples
                ph = 2 * math.pi * (t / T + k * phase_per_seg + off)
                keys.append((round(t, 4), 0, amp_y * math.sin(ph) * sx, -lift * max(0.0, math.cos(ph)) * sx))
            a.key(names[k], 'rotation', keys)


def body_wave(a, T, amp, phase_per_seg=0.12, samples=8, pitch=None):
    for k in range(N):
        keys = []
        for s in range(samples + 1):
            t = T * s / samples
            ph = 2 * math.pi * (t / T - k * phase_per_seg)
            px = pitch[k] if pitch else 0.0
            keys.append((round(t, 4), px, amp * math.sin(ph), 0))
        a.key(SEGS[k], 'rotation', keys)


def animations(m):
    P, M, SC = ek.key_poses, ek.M, ek.SC
    L = 'linear'

    # --- repos (2,4 s) : ondulation lente, pattes qui tatonnent, antennes, pinces qui claquent
    a = m.anim('repos', 2.4, 'loop')
    body_wave(a, 2.4, 2.5)
    legs_wave(a, 2.4, 5, 4, phase_per_seg=0.06)
    ek.sway(a, ANTENNES, 2.4, 10.0, axis=0, phase_step=0.3)
    P(a, [(0, {}), (1.0, {}), (1.15, {'pince_droite': (0, 18, 0), 'pince_gauche': (0, -18, 0)}), (1.3, {}), (2.4, {})], bones=PINCES)

    # --- marche (0,8 s) : ondulation laterale et onde de pattes rapide
    a = m.anim('marche', 0.8, 'loop')
    body_wave(a, 0.8, 7)
    legs_wave(a, 0.8, 26, 22)
    ek.sway(a, ANTENNES, 0.8, 12.0, axis=1, phase_step=0.5)

    # --- morsure (1,1 s, frappe 0,5) : se dresse pinces ouvertes, puis bondit et referme les pinces
    a = m.anim('morsure', 1.1, 'once')
    dresse = {'anneau_1': (32, 0, 0), 'anneau_2': (18, 0, 0), 'anneau_3': (-12, 0, 0), 'anneau_4': (-10, 0, 0), 'tete': (-24, 0, 0),
              'pince_droite': (0, 38, 0), 'pince_gauche': (0, -38, 0)}
    bond = {'anneau_1': (-6, 0, 0), 'anneau_2': (-4, 0, 0), 'tete': (8, 0, 0), 'pince_droite': (0, -16, 0), 'pince_gauche': (0, 16, 0)}
    P(a, [(0, {}), (0.4, dresse), (0.5, bond, L), (0.65, bond), (1.1, {})], bones=SEGS[:4] + ['tete'] + PINCES)
    P(a, [(0, {}), (0.4, {'racine': (0, 0, 4)}), (0.5, {'racine': (0, 0, -6)}, L), (0.7, {'racine': (0, 0, -6)}), (1.1, {})], 'position', bones=['racine'])

    # --- gerbe (1,4 s, frappe 0,75) : s'enroule, les epines enflent, puis se cambre et projette l'acide en couronne
    a = m.anim('gerbe', 1.4, 'once')
    enroule = {s: (0, 14, 0) for s in SEGS}
    enroule.update({'tete': (10, -10, 0)})
    cambre = {s: (0, 4, 0) for s in SEGS}
    cambre.update({'anneau_1': (14, 4, 0), 'tete': (-20, 0, 0), 'pince_droite': (0, 30, 0), 'pince_gauche': (0, -30, 0)})
    cambre.update({e: (-30, 0, 0) for e in EPINES})
    vib = [(0.45 + 0.06 * k, M(enroule, {'anneau_4': (0, 0, 3 if k % 2 else -3)}), L) for k in range(4)]
    P(a, [(0, {}), (0.4, enroule)] + vib + [(0.69, enroule), (0.75, cambre, L), (0.95, cambre), (1.4, {})], bones=SEGS + ['tete'] + PINCES + EPINES)
    P(a, [(0, {e: SC(1) for e in EPINES}), (0.4, {e: (1.3, 1.5, 1.3) for e in EPINES}), (0.7, {e: (1.5, 1.8, 1.5) for e in EPINES}),
          (0.75, {e: (0.8, 0.7, 0.8) for e in EPINES}, L), (1.1, {e: SC(1) for e in EPINES}), (1.4, {e: SC(1) for e in EPINES})], 'scale', bones=EPINES)

    # --- fouir (3 s, frappe 0,9) : se dresse, plonge tete la premiere dans le sol (0,3-0,9), reste cache, puis surgit
    #     a la verticale (2,1 s) et retombe
    a = m.anim('fouir', 3.0, 'once')
    plonge = {s: (-14, 0, 0) for s in SEGS[:4]}
    plonge.update({'anneau_1': (-40, 0, 0), 'tete': (-30, 0, 0)})
    cache = {s: (-10, 0, 0) for s in SEGS}
    jaillit = {s: (0, 0, 0) for s in SEGS}
    jaillit.update({'anneau_1': (70, 0, 0), 'anneau_2': (10, 0, 0), 'tete': (-30, 0, 0), 'pince_droite': (0, 40, 0), 'pince_gauche': (0, -40, 0)})
    retombe = {'anneau_1': (-12, 0, 0), 'tete': (10, 0, 0)}
    P(a, [(0, {}), (0.3, {'anneau_1': (24, 0, 0), 'anneau_2': (12, 0, 0), 'tete': (-10, 0, 0)}), (0.9, plonge), (1.0, cache),
          (2.05, cache), (2.1, jaillit, L), (2.45, jaillit), (2.65, retombe, L), (3.0, {})], bones=SEGS + ['tete'] + PINCES)
    P(a, [(0, {}), (0.3, {'racine': (0, 1, 0)}), (0.9, {'racine': (0, -24, -10)}), (1.0, {'racine': (0, -60, 0)}), (2.05, {'racine': (0, -60, 0)}),
          (2.1, {'racine': (0, 8, 0)}, L), (2.25, {'racine': (0, 46, 0)}), (2.45, {'racine': (0, 44, 0)}), (2.65, {'racine': (0, 0, 0)}, L), (3.0, {})], 'position', bones=['racine'])

    # --- degats (0,5 s) : recroquevillement bref, pattes crispees
    a = m.anim('degats', 0.5, 'once')
    choc = {s: (0, -6 if i % 2 else 6, 0) for i, s in enumerate(SEGS)}
    choc.update({'tete': (16, 0, 0), 'pince_droite': (0, 28, 0), 'pince_gauche': (0, -28, 0)})
    P(a, [(0, {}), (0.07, choc, L), (0.22, M(choc, {'tete': (-20, 0, 0)})), (0.5, {})], bones=SEGS + ['tete'] + PINCES)

    # --- mort (1,8 s, figee) : convulsions, s'enroule sur le flanc en spirale, pattes qui se replient
    a = m.anim('mort', 1.8, 'hold')
    spirale = {s: (0, 34 + i * 2, 0) for i, s in enumerate(SEGS)}
    spirale['anneau_1'] = (0, 20, 80)
    spirale.update({'tete': (20, 20, 0), 'pince_droite': (0, 30, 0), 'pince_gauche': (0, -30, 0)})
    spirale.update({p: (0, 0, -50) for p in PATTES_D})
    spirale.update({p: (0, 0, 50) for p in PATTES_G})
    conv1 = {s: (0, 12 if i % 2 else -12, 0) for i, s in enumerate(SEGS)}
    conv2 = {s: (0, -12 if i % 2 else 12, 0) for i, s in enumerate(SEGS)}
    P(a, [(0, {}), (0.15, conv1), (0.3, conv2), (0.45, conv1), (1.1, spirale), (1.25, M(spirale, {'anneau_1': (0, 0, -6)})), (1.4, spirale),
          (1.8, spirale)], bones=SEGS + ['tete'] + PINCES + PATTES_D + PATTES_G)
