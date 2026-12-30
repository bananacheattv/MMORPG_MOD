# -*- coding: utf-8 -*-
"""Crabesque : bernard-l'ermite geant du Galion des Brumes. Faute de coquillage a sa taille, il s'est loge dans un baril
de poudre tombe de la sainte-barbe : douelles noires, cercles rouilles, une tete de mort a la chaux sur le fond, des
balanes et des algues partout. Devant, une carapace rouge brique, deux yeux noirs sur pedoncules, de longues antennes et
une pince broyeuse enorme (l'autre, petite, sert a se nourrir).

Attaques : pince (se dresse, la pince ouverte, et la referme d'un coup : lourd), toupie (rentre dans son baril qui tournoie
et fonce droit devant : renverse tout sur son passage), ecume (souffle une gerbe de bulles qui derivent vers la cible et
eclatent : ralentissent)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import C, CARAPACE, PATTE, NACRE, TONNEAU, TONNEAU_FOND, FER, ALGUE, BALANE, CREUX

KEY = 'crabesque'
TITLE = 'Crabesque'
CLS = 'Crabesque'
ENTITY_CLASS = 'CrabesqueEntity'
VISIBLE_BOX = (1.5, 1.3, 0)
VIEW_SCALE = 5.5
SHEET_SCALE = 3.6
GIF_SCALE = 3.6
NOMS = ('Crabesque', 'Barrel Crab')
SONS = {
    'pas': (4, 'Des pattes de crabe cliquettent', 'Crab legs clatter'),
    'clac': (3, 'La pince claque', 'A claw clacks'),
    'pince': (2, 'La pince broie', 'The claw crushes'),
    'rentre': (1, 'Le Crabesque rentre dans son baril', 'The Barrel Crab withdraws'),
    'toupie': (1, 'Le baril tournoie', 'The barrel spins'),
    'choc': (2, 'Le baril percute', 'The barrel slams'),
    'souffle': (1, 'Le Crabesque souffle des bulles', 'The Barrel Crab blows bubbles'),
    'bulle': (3, 'Une bulle éclate', 'A bubble pops'),
    'siffle': (2, 'Le Crabesque siffle', 'The Barrel Crab hisses'),
    'cri': (2, 'Le Crabesque crisse', 'The Barrel Crab screeches'),
    'mort': (1, 'Le Crabesque s’effondre', 'The Barrel Crab collapses'),
    'ambiance': (2, 'Le baril grince', 'The barrel creaks'),
}
FRAPPES = {'pince': 0.5, 'toupie': 0.5, 'ecume': 0.7}

PATTES = [f'{p}_{s}{i}' for i in range(3) for s in 'dg' for p in ('hanche', 'tibia')]
OEIL = stamp(['kk', 'kB'], C, glow='B')


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 12, 0), 'racine')
    # baril couche le long du corps, ouverture devant (le crabe en sort), fond peint a l'arriere
    to = m.bone('tonneau', (0, 15, 2), co)
    m.cube(to, 'baril', (-9, 6, -3), (18, 18, 20), TONNEAU)
    m.cube(to, 'baril_flanc', (-10, 8, -2), (20, 14, 18), TONNEAU)
    m.cube(to, 'baril_ventre', (-7, 5, -2), (14, 20, 18), TONNEAU)
    m.cube(to, 'baril_fond', (-8, 7, 17), (16, 16, 1), TONNEAU_FOND)
    for k, z in enumerate((-3.5, 6, 15)):
        m.cube(to, f'cercle_{k}', (-10.5, 7.5, z), (21, 15, 2), FER, share='cercle')
    m.cube(to, 'ouverture', (-7, 8, -3.2), (14, 14, 1), CREUX)
    m.cube(to, 'balanes_dos', (-5, 24, 1), (8, 2, 9), BALANE)
    m.cube(to, 'balanes_flanc', (8.5, 18, 8), (2, 5, 6), BALANE)
    for k, (x, z, h) in enumerate(((-6, 0, 6), (4, 4, 8), (-1, 10, 5), (7, 12, 7))):
        m.cube(to, f'algue_{k}', (x, 24 - h, z), (1, h, 1), ALGUE, share=f'algue_{h}')
    # carapace qui depasse du baril, ventre nacre
    ce = m.bone('cephalo', (0, 13, -3), co)
    m.cube(ce, 'carapace', (-7, 9, -12), (14, 9, 10), CARAPACE)
    m.cube(ce, 'front', (-6, 11, -13), (12, 6, 1), CARAPACE)
    m.cube(ce, 'ventre', (-6, 7, -11), (12, 2, 8), NACRE)
    bo = m.bone('bouche', (0, 11, -13), ce)
    m.cube(bo, 'maxilles', (-2, 9, -14), (4, 3, 1), PATTE)
    # yeux sur pedoncules, antennes
    ye = m.bone('yeux', (0, 17, -11), ce)
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(ye, f'pedoncule_{side}', (3 * sx - 1, 17, -12), (2, 6, 2), PATTE, share='pedoncule')
        m.cube(ye, f'oeil_{side}', (3 * sx - 1.5, 23, -12.5), (3, 3, 3), CREUX, deco={'north': [OEIL]}, share='oeil')
        an = m.bone(f'antenne_{side}', (1.5 * sx, 16, -13), ce, rot=(-30, 15 * sx, 0))
        m.cube(an, f'antenne_{side}_c', (1.5 * sx - 0.5, 15.5, -27), (1, 1, 14), PATTE, share='antenne')
    # trois paires de pattes : hanche vers l'exterieur, tibia pointu jusqu'au sol
    for i, z in enumerate((-10, -6.5, -3)):
        for side, sx in (('d', 1), ('g', -1)):
            h = m.bone(f'hanche_{side}{i}', (6 * sx, 11, z), ce)
            x0 = 6 if sx > 0 else -13
            m.cube(h, f'hanche_{side}{i}_c', (x0, 10, z - 1), (7, 3, 2), PATTE, share='hanche')
            t = m.bone(f'tibia_{side}{i}', (12.5 * sx, 11.5, z), h)
            m.cube(t, f'tibia_{side}{i}_c', (12.5 * sx - 1, 1, z - 1), (2, 11, 2), PATTE, share='tibia')
            m.cube(t, f'tibia_{side}{i}_pointe', (12.5 * sx - 0.5, -1, z - 0.5), (1, 2, 1), NACRE, share='pointe')
    # grosse pince broyeuse (droite) : bras, main, doigt fixe dessous, doigt mobile dessus
    bd = m.bone('bras_d', (7, 12, -11), ce)
    m.cube(bd, 'bras_d_c', (6, 10, -18), (4, 4, 8), CARAPACE)
    md = m.bone('main_d', (8, 12, -18), bd)
    m.cube(md, 'main_d_c', (4.5, 8, -26), (8, 8, 8), CARAPACE)
    m.cube(md, 'main_d_doigt', (5.5, 7, -34), (6, 4, 8), CARAPACE)
    m.cube(md, 'main_d_dents', (6, 10.5, -33), (5, 1, 6), NACRE)
    dd = m.bone('doigt_d', (8, 14.5, -26), md)
    m.cube(dd, 'doigt_d_c', (5.5, 12, -35), (6, 4, 9), CARAPACE)
    m.cube(dd, 'doigt_d_dents', (6, 11.5, -34), (5, 1, 7), NACRE)
    # petite pince (gauche)
    bg = m.bone('bras_g', (-7, 11, -11), ce)
    m.cube(bg, 'bras_g_c', (-9, 10, -16), (3, 3, 6), CARAPACE)
    mg = m.bone('main_g', (-7.5, 11.5, -16), bg)
    m.cube(mg, 'main_g_c', (-10, 9, -21), (5, 5, 5), CARAPACE)
    m.cube(mg, 'main_g_doigt', (-9.5, 9, -25), (4, 2, 4), CARAPACE)
    dg = m.bone('doigt_g', (-7.5, 13, -21), mg)
    m.cube(dg, 'doigt_g_c', (-9.5, 11, -25), (4, 2, 4), CARAPACE)
    return m


COLORS = {'racine': 0, 'corps': 1, 'cephalo': 7, 'tonneau': 2, 'yeux': 3, 'bras_d': 4, 'main_d': 4, 'doigt_d': 5, 'bras_g': 6}


def animations(m):
    M, SC = ek.M, ek.SC
    L = 'linear'
    RETRAIT = ['cephalo']
    ALL = PATTES + ['bras_d', 'bras_g', 'yeux', 'antenne_d', 'antenne_g', 'cephalo', 'corps', 'tonneau', 'main_d', 'doigt_d', 'main_g', 'doigt_g', 'bouche']

    def S(base, d):
        out = dict(base)
        out.update(d)
        return out

    P = ek.key_poses
    garde = {'bras_d': (10, -10, 0), 'main_d': (-14, 0, 0), 'doigt_d': (4, 0, 0), 'bras_g': (16, 14, 0), 'main_g': (-20, 0, 0)}
    for i in range(3):
        for s, sx in (('d', 1), ('g', -1)):
            garde[f'hanche_{s}{i}'] = (0, (i - 1) * 18 * sx, 22 * sx)
            garde[f'tibia_{s}{i}'] = (0, 0, -22 * sx)

    # --- repos (3 s) : les yeux pivotent, la petite pince porte a la bouche, la grosse claque une fois
    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, garde), (0.6, M(garde, {'yeux': (-6, 14, 0), 'main_g': (-30, 0, 0), 'doigt_g': (20, 0, 0)})), (0.8, M(garde, {'yeux': (-6, 14, 0), 'main_g': (-34, 0, 0)})),
          (1.2, M(garde, {'yeux': (4, -16, 0), 'bouche': (10, 0, 0)})), (1.6, M(garde, {'doigt_d': (26, 0, 0), 'bras_d': (6, 0, 0)})),
          (1.7, M(garde, {'doigt_d': (-4, 0, 0)}), L), (2.3, M(garde, {'yeux': (0, 6, 0)})), (3.0, garde)], bones=ALL)
    ek.sway(a, ['antenne_d', 'antenne_g'], 1.5, 8, axis=1)

    # --- marche (0,6 s) : trepied alterne, la carapace dodeline
    a = m.anim('marche', 0.6, 'loop')
    fr = []
    for k in range(9):
        ph = 2 * math.pi * k / 8
        pose = S(garde, {'corps': (0, 0, 3 * math.sin(ph)), 'tonneau': (0, 3 * math.sin(ph), 0)})
        for i in range(3):
            for s, sx in (('d', 1), ('g', -1)):
                grp = (i + (s == 'g')) % 2
                q = ph + math.pi * grp
                lift = max(0, math.cos(q)) * 24
                pose[f'hanche_{s}{i}'] = (0, (i - 1) * 18 * sx + 22 * math.sin(q) * sx, (22 + lift) * sx)
                pose[f'tibia_{s}{i}'] = (0, 0, (-22 - lift * 0.6) * sx)
        fr.append((0.6 * k / 8, pose, 'catmullrom'))
    P(a, fr, bones=ALL)
    P(a, [(0.6 * k / 8, {'corps': (0, 0.6 * abs(math.sin(2 * math.pi * k / 8)), 0)}, 'catmullrom') for k in range(9)], 'position', bones=['corps'])

    # --- pince (1,1 s, frappe 0,5) : se cabre, la grosse pince grande ouverte, s'abat et broie
    a = m.anim('pince', 1.1, 'once')
    leve = S(garde, {'corps': (-14, 0, 0), 'bras_d': (44, -6, 0), 'main_d': (16, 0, 0), 'doigt_d': (55, 0, 0), 'yeux': (14, 0, 0),
                     'bras_g': (-10, 20, 0), 'bouche': (14, 0, 0)})
    broie = S(garde, {'corps': (10, 0, 0), 'bras_d': (-22, -4, 0), 'main_d': (-12, 0, 0), 'doigt_d': (-6, 0, 0), 'yeux': (-10, 0, 0), 'bras_g': (20, 10, 0)})
    P(a, [(0, garde), (0.36, leve), (0.42, M(leve, {'corps': (-3, 0, 0), 'doigt_d': (6, 0, 0)})), (0.5, broie, L), (0.58, M(broie, {'corps': (3, 0, 0)})),
          (0.8, M(broie, {'doigt_d': (2, 0, 0)})), (1.1, garde)], bones=ALL)
    P(a, [(0, {}), (0.36, {'corps': (0, 2.5, 2)}), (0.5, {'corps': (0, -1, -3)}, L), (0.8, {'corps': (0, 0, -2)}), (1.1, {})], 'position', bones=['corps'])

    # --- toupie (2,4 s, frappe 0,5) : rentre tout dans le baril, le baril se dresse et tournoie, puis il ressort
    a = m.anim('toupie', 2.4, 'once')
    P(a, [(0, {k: SC(1) for k in RETRAIT}), (0.3, {k: SC(1) for k in RETRAIT}), (0.42, {k: SC(0.01) for k in RETRAIT}, L),
          (2.0, {k: SC(0.01) for k in RETRAIT}), (2.15, {k: SC(1) for k in RETRAIT}, L), (2.4, {k: SC(1) for k in RETRAIT})], 'scale', bones=RETRAIT)
    cache = S(garde, {'corps': (-90, 0, 0)})
    fr = [(0, garde), (0.3, S(garde, {'corps': (-20, 0, 0)})), (0.45, cache, L)]
    for k in range(1, 13):
        t = 0.45 + k * 0.125
        fr.append((t, S(cache, {'corps': (-90, -k * 120.0, 6 * math.sin(k * 1.7))}), L))
    fr += [(2.05, S(garde, {'corps': (-30, -1440, 0)}), L), (2.4, S(garde, {'corps': (0, -1440, 0)}))]
    P(a, fr, bones=ALL)
    P(a, [(0, {}), (0.45, {'corps': (0, 4, 6)}, L), (2.0, {'corps': (0, 4, 6)}), (2.4, {})], 'position', bones=['corps'])

    # --- ecume (1,3 s, frappe 0,7) : se dresse, la bouche s'ouvre, gonfle et souffle ses bulles
    a = m.anim('ecume', 1.3, 'once')
    gonfle = S(garde, {'corps': (-22, 0, 0), 'bouche': (30, 0, 0), 'yeux': (18, 0, 0), 'bras_d': (-10, -30, 0), 'bras_g': (-10, 40, 0), 'doigt_d': (30, 0, 0)})
    souffle = S(gonfle, {'corps': (-8, 0, 0), 'bouche': (45, 0, 0), 'yeux': (6, 0, 0)})
    P(a, [(0, garde), (0.55, gonfle), (0.7, souffle, L), (0.95, M(souffle, {'corps': (-3, 4, 0)})), (1.3, garde)], bones=ALL)
    P(a, [(0, {}), (0.55, {'corps': (0, 2, 2)}), (1.0, {'corps': (0, 1, 1)}), (1.3, {})], 'position', bones=['corps'])

    # --- degats (0,4 s)
    a = m.anim('degats', 0.4, 'once')
    choc = M(garde, {'corps': (-10, 8, 4), 'yeux': (-20, 0, 0), 'bras_d': (-16, 0, 0)})
    P(a, [(0, garde), (0.06, choc, L), (0.18, M(choc, {'corps': (4, -6, -4)})), (0.4, garde)], bones=ALL)
    P(a, [(0, {k: SC(1) for k in ['yeux']}), (0.06, {'yeux': SC(0.6)}, L), (0.3, {'yeux': SC(1)})], 'scale', bones=['yeux'])

    # --- mort (2,0 s, figee) : les pattes cedent, il bascule sur le cote, les pattes se replient
    a = m.anim('mort', 2.0, 'hold')
    plie = S(garde, {'corps': (0, 0, 70), 'yeux': (40, 0, 0), 'bras_d': (40, 0, 20), 'doigt_d': (40, 0, 0), 'bras_g': (40, 0, -20)})
    for i in range(3):
        for s, sx in (('d', 1), ('g', -1)):
            plie[f'hanche_{s}{i}'] = (0, 0, -30 * sx)
            plie[f'tibia_{s}{i}'] = (0, 0, -70 * sx)
    P(a, [(0, garde), (0.3, M(garde, {'corps': (10, 0, 0)})), (0.8, S(plie, {'corps': (0, 0, 80)}), L), (0.95, plie), (2.0, plie)], bones=ALL)
    P(a, [(0, {}), (0.3, {'corps': (0, -2, 0)}), (0.8, {'corps': (-4, -3, 0)}, L), (2.0, {'corps': (-4, -3, 0)})], 'position', bones=['corps'])
