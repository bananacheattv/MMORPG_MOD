# -*- coding: utf-8 -*-
"""Vautros : vautour squelette de la famille des squelettes du desert. Cage thoracique a brechet saillant ou brule un coeur
d'ame, long cou nu de vertebres sortant d'une collerette de lin dechiquete, crane au bec crochu cercle de bronze, grandes
ailes d'os aux plumes de lin effilochees dont les remiges flambent d'ame, serres incandescentes. Vole. Attaques :
plongeon serres en avant, rafale de plumes d'os (eventail de projectiles), tempete de sable (tourbillon au sol qui aspire
et aveugle)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import (C, GLOW, OS, OS_FENDU, OS_SOMBRE, BRONZE, LIN, AME, gold_band, soul_tip, vertebra, sockets)

KEY = 'vautros'
TITLE = 'Vautros'
CLS = 'Vautros'
ENTITY_CLASS = 'VautrosEntity'
VISIBLE_BOX = (2.6, 1.2, 0)
VIEW_SCALE = 4.5
SHEET_SCALE = 2.6
GIF_SCALE = 2.6
NOMS = ('Vautros', 'Vautros')
SONS = {
    'battement': (4, 'Des ailes d\'os battent', 'Bone wings flap'),
    'cri': (2, 'Le Vautros glatit', 'Vautros screeches'),
    'appel': (1, 'Le Vautros hurle au vent', 'Vautros calls the wind'),
    'plongeon': (1, 'Le Vautros pique', 'Vautros dives'),
    'serres': (1, 'Des serres frappent', 'Talons strike'),
    'plumes': (1, 'Le Vautros projette ses plumes', 'Vautros flings feathers'),
    'impact': (2, 'Une plume d\'os se plante', 'A bone feather sticks'),
    'tempete': (1, 'Une tempête de sable se lève', 'A sandstorm rises'),
    'mort': (1, 'Le Vautros s\'abat', 'Vautros crashes'),
    'ambiance': (2, 'Le Vautros grince', 'Vautros creaks'),
}
FRAPPES = {'plongeon': 0.9, 'plumes': 0.6, 'tempete': 0.9}

AILES = ['aile_d', 'aile_g', 'avant_aile_d', 'avant_aile_g', 'main_d', 'main_g']
JAMBES = ['jambe_d', 'jambe_g', 'serre_d', 'serre_g']
COU = ['cou_1', 'cou_2', 'tete']


def feather(tip_z, seed=0, shaft=True):
    """Plume plate : rachis clair au milieu des grandes faces, bout effiloche (texels decoupes vers tip_z)."""
    def d(f):
        if f.side:
            return
        for j in range(f.h):
            for i in range(f.w):
                _, _, z = f.world(i, j)
                left = abs(tip_z - z)
                jag = 1.5 + 1.5 * math.sin(i * 2.1 + seed) + (1.0 if (i + j + seed) % 3 == 0 else 0.0)
                if left < jag:
                    f.clear(i, j)
                elif shaft and i == f.w // 2:
                    f.px(i, j, (152, 135, 105))
    return d


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 16, 0), 'racine')
    # cage thoracique d'oiseau : colonne, brechet, cotes, bassin, coeur d'ame
    m.cube(co, 'colonne', (-1.5, 21, -10), (3, 3, 20), OS, deco={'*': [vertebra]})
    m.cube(co, 'brechet', (-1, 8, -8), (2, 6, 12), OS_FENDU)
    m.cube(co, 'sternum', (-4, 12, -9), (8, 2, 12), OS_SOMBRE)
    for i in range(4):
        z = -8 + 4 * i
        for side, sx in (('d', 1), ('g', -1)):
            m.cube(co, f'cote_{i}_{side}', (5 * sx - 0.5, 13, z), (1, 8, 2), OS, share='cote_vautour', mirror=sx < 0)
            m.cube(co, f'cote_{i}_{side}_haut', ((1.5 if sx > 0 else -5.5), 21, z), (4, 1, 2), OS, share='cote_haut_v', mirror=sx < 0)
    m.cube(co, 'bassin', (-4, 17, 5), (8, 4, 7), OS_SOMBRE, deco={'up': [stamp(['K..K'], C)]})
    am = m.bone('ame', (0, 17, -3), co)
    m.cube(am, 'ame_coeur', (-3, 14, -7), (6, 6, 7), AME)
    # queue : eventail de cinq plumes
    q = m.bone('queue', (0, 19, 11), co, rot=(-6, 0, 0))
    m.cube(q, 'croupion', (-2, 18, 10), (4, 3, 4), OS, deco={'*': [vertebra]})
    for i, a in enumerate((-30, -15, 0, 15, 30)):
        m.cube(q, f'plume_queue_{i}', (-1.5, 19, 13), (3, 1, 13), LIN, deco={'*': [feather(26, i)]}, rot=(0, a, 0), origin=(0, 19.5, 13),
               share=None)
    # cou nu en S sortant d'une collerette de lin, crane au bec crochu
    m.cube(co, 'collerette', (-6, 15, -13), (12, 9, 5), LIN, deco={'*': [ek.tatter(3, 1)]})
    m.cube(co, 'collier', (-4.5, 18, -12), (9, 4, 2), BRONZE, deco={'sides': [gold_band]})
    c1 = m.bone('cou_1', (0, 21, -11), co, rot=(-35, 0, 0))
    m.cube(c1, 'cou_1_cube', (-1.5, 19.5, -18), (3, 3, 7), OS, deco={'*': [vertebra]})
    c2 = m.bone('cou_2', (0, 21, -18), c1, rot=(55, 0, 0))
    m.cube(c2, 'cou_2_cube', (-1.5, 19.5, -24), (3, 3, 6), OS, deco={'*': [vertebra]})
    te = m.bone('tete', (0, 21, -24), c2, rot=(-12, 0, 0))
    m.cube(te, 'crane', (-3.5, 18, -31), (7, 6, 7), OS_FENDU, deco={'north': [sockets(2, 1, 1, 2)], 'up': [stamp(['K.K'], C)]})
    m.cube(te, 'bec', (-1.5, 18.5, -37), (3, 4, 6), OS_SOMBRE)
    m.cube(te, 'bec_anneau', (-2, 18, -33), (4, 5, 1), BRONZE, deco={'sides': [gold_band]})
    m.cube(te, 'bec_crochet', (-1, 16.5, -38), (2, 3, 2), BRONZE)
    ma = m.bone('machoire', (0, 18.5, -31), te)
    m.cube(ma, 'machoire_cube', (-1.5, 17, -36), (3, 1.0, 5), OS)
    # ailes : humerus, radius, main ; couvertures et remiges de lin, remiges primaires a pointe d'ame
    for side, sx in (('d', 1), ('g', -1)):
        x0 = 5 * sx
        a = m.bone(f'aile_{side}', (x0, 21, -6), co, rot=(0, 0, 4 * sx))
        m.cube(a, f'humerus_{side}', ((x0 if sx > 0 else x0 - 14), 20, -7.5), (14, 2, 3), OS, deco={'*': [vertebra]}, share='humerus_v', mirror=sx < 0)
        m.cube(a, f'couverture_{side}', ((x0 + 1 if sx > 0 else x0 - 13), 20.5, -5), (12, 1, 9), LIN, deco={'*': [feather(4.5, 2, False)]},
               share=None, mirror=sx < 0)
        x1 = x0 + 14 * sx
        b = m.bone(f'avant_aile_{side}', (x1, 21, -6), a, rot=(0, 0, -6 * sx))
        m.cube(b, f'radius_{side}', ((x1 if sx > 0 else x1 - 14), 20, -7), (14, 2, 2), OS, share='radius_v', mirror=sx < 0)
        m.cube(b, f'couverture2_{side}', ((x1 if sx > 0 else x1 - 13), 21, -5.5), (13, 1, 6), LIN, deco={'*': [feather(0.5, 5, False)]},
               share=None, mirror=sx < 0)
        for i in range(5):
            xf = x1 + (0.5 + 2.6 * i) * sx
            m.cube(b, f'secondaire_{side}_{i}', ((xf if sx > 0 else xf - 3), 20.5, -5), (3, 1, 15 - i), LIN,
                   deco={'*': [feather(10 - i, i + 3)]}, share=None, mirror=sx < 0)
        x2 = x1 + 14 * sx
        h = m.bone(f'main_{side}', (x2, 21, -6), b, rot=(0, 0, 4 * sx))
        m.cube(h, f'main_{side}_os', ((x2 if sx > 0 else x2 - 10), 20, -7), (10, 2, 2), OS_FENDU, share='main_v', mirror=sx < 0)
        for i in range(5):
            xp = x2 + (1 + 2.2 * i) * sx
            ang = (8 + 13 * i) * sx
            m.cube(h, f'primaire_{side}_{i}', (xp - 1.5, 20.5, -5), (3, 1, 16), LIN, deco={'*': [feather(11, i + 7)]},
                   rot=(0, ang, 0), origin=(xp, 21, -6), share=None)
            m.cube(h, f'primaire_{side}_{i}_ame', (xp - 1, 20.5, 9), (2, 1, 3), AME, deco={'*': [soul_tip]},
                   rot=(0, ang, 0), origin=(xp, 21, -6), share='remige_ame')
    # pattes repliees sous le ventre, serres d'ame
    for side, sx in (('d', 1), ('g', -1)):
        x = 3 * sx
        j = m.bone(f'jambe_{side}', (x, 13, 3), co, rot=(-55, 0, 0))
        m.cube(j, f'jambe_{side}_cube', (x - 1, 5, 2), (2, 8, 2), OS, share='jambe_v', mirror=sx < 0)
        m.cube(j, f'jambe_{side}_bague', (x - 1.5, 9, 1.5), (3, 2, 3), BRONZE, share='bague_v')
        s = m.bone(f'serre_{side}', (x, 5, 3), j, rot=(30, 0, 0))
        m.cube(s, f'serre_{side}_pied', (x - 1.5, 3, 0), (3, 2, 4), OS_SOMBRE, share='pied_v', mirror=sx < 0)
        for k, dx in enumerate((-1.5, 0.5)):
            m.cube(s, f'serre_{side}_griffe_{k}', (x + dx, 1, -1), (1, 3, 1), AME, deco={'*': [soul_tip]}, share='griffe_v')
        m.cube(s, f'serre_{side}_ergot', (x - 0.5, 1.5, 4), (1, 2, 1), AME, deco={'*': [soul_tip]}, share='ergot_v')
    return m


COLORS = {'racine': 0, 'corps': 1, 'ame': 5, 'cou_1': 3, 'tete': 2, 'aile_d': 4, 'aile_g': 4}


def wings(up, fold=0.0, sweep=0.0, tip=0.0):
    """Pose des ailes : up > 0 leve (degres), fold replie coude/poignet, sweep > 0 balaye vers l'avant, tip = retard du bout."""
    out = {}
    for s, sx in (('d', 1), ('g', -1)):
        out[f'aile_{s}'] = (0, sweep * sx, up * sx)
        out[f'avant_aile_{s}'] = (0, -fold * 0.8 * sx, (tip - fold) * sx)
        out[f'main_{s}'] = (0, fold * 1.2 * sx, (tip * 1.4 + fold * 0.6) * sx)
    return out


def flap(ph, amp=38, mid=4):
    """Battement : phase 0..1 (0 = haut). Le bout d'aile suit avec retard (fouet)."""
    c = math.cos(2 * math.pi * ph)
    lag = math.cos(2 * math.pi * (ph - 0.12))
    fold = 18 * max(0.0, math.sin(2 * math.pi * ph))      # remontee : aile un peu repliee
    return wings(mid + amp * c, fold, 0, 12 * (lag - c))


def animations(m):
    P, M, SC = ek.key_poses, ek.M, ek.SC
    L = 'linear'
    WB = AILES + ['corps', 'queue'] + COU + JAMBES

    # --- repos (0,9 s) : vol stationnaire, grands battements, le corps monte et descend, serres pendantes
    a = m.anim('repos', 0.9, 'loop')
    frames = []
    for i in range(9):
        ph = i / 8
        frames.append((0.9 * ph, M(flap(ph, 42, 6), {'corps': (8, 0, 0), 'cou_1': (-6, 0, 0), 'tete': (6 * math.sin(2 * math.pi * ph), 0, 0),
                                                       'jambe_d': (35, 0, 0), 'jambe_g': (35, 0, 0), 'queue': (8 * math.cos(2 * math.pi * ph), 0, 0)}),
                       'catmullrom'))
    P(a, frames, bones=WB)
    P(a, [(0.9 * i / 8, {'corps': (0, -1.5 * math.cos(2 * math.pi * (i / 8 - 0.25)), 0)}, 'catmullrom') for i in range(9)], 'position', bones=['corps'])

    # --- vol (1,6 s) : plane ailes deployees, deux battements souples, tete tendue, serres repliees
    a = m.anim('vol', 1.6, 'loop')
    frames = []
    for i in range(17):
        t = 1.6 * i / 16
        ph = i / 16
        if ph < 0.5:
            pose = flap(ph * 2, 26, 0)
        else:
            pose = wings(-4 + 3 * math.sin(2 * math.pi * ph), 0, 0, 4 * math.sin(4 * math.pi * ph))
        frames.append((t, M(pose, {'corps': (-6, 0, 3 * math.sin(2 * math.pi * ph)), 'cou_1': (12, 0, 0), 'cou_2': (-14, 0, 0),
                                   'queue': (-4, 0, 0)}), 'catmullrom'))
    P(a, frames, bones=WB)
    P(a, [(1.6 * i / 8, {'corps': (0, 1.0 * math.sin(2 * math.pi * i / 8), 0)}, 'catmullrom') for i in range(9)], 'position', bones=['corps'])

    # --- plongeon (1,6 s, frappe 0,9) : s'eleve en battant, replie les ailes en fleche, pique tete la premiere, lance les
    #     serres en avant a l'impact, puis rouvre les ailes et remonte
    a = m.anim('plongeon', 1.6, 'once')
    monte = M(wings(50, 10, -10, -10), {'corps': (16, 0, 0), 'cou_1': (-10, 0, 0), 'jambe_d': (30, 0, 0), 'jambe_g': (30, 0, 0)})
    fleche = M(wings(18, 55, -45, -20), {'corps': (-38, 0, 0), 'cou_1': (24, 0, 0), 'cou_2': (-30, 0, 0), 'tete': (-10, 0, 0), 'queue': (-10, 0, 0)})
    serres = M(wings(40, 10, -15, 10), {'corps': (10, 0, 0), 'cou_1': (-14, 0, 0), 'tete': (14, 0, 0), 'machoire': (-30, 0, 0),
                                        'jambe_d': (115, 0, 0), 'jambe_g': (115, 0, 0), 'serre_d': (-50, 0, 0), 'serre_g': (-50, 0, 0)})
    P(a, [(0, {}), (0.2, M(monte, flap(0.5, 30))), (0.4, monte), (0.55, fleche), (0.82, M(fleche, {'corps': (-4, 0, 0)})), (0.9, serres, L),
          (1.0, M(serres, {'serre_d': (30, 0, 0), 'serre_g': (30, 0, 0)})), (1.2, M(flap(0.0, 40, 6), {'corps': (10, 0, 0)})),
          (1.4, M(flap(0.5, 40, 6), {'corps': (8, 0, 0)})), (1.6, {})], bones=WB + ['machoire'])
    P(a, [(0, {}), (0.4, {'corps': (0, 4, 0)}), (0.82, {'corps': (0, -2, -4)}), (0.9, {'corps': (0, -3, -2)}, L), (1.6, {})], 'position', bones=['corps'])

    # --- plumes (1,2 s, frappe 0,6) : ouvre grand les ailes en arriere, gonfle la collerette, puis claque les ailes vers
    #     l'avant et projette un eventail de plumes d'os
    a = m.anim('plumes', 1.2, 'once')
    arme = M(wings(30, 0, -35, 10), {'corps': (14, 0, 0), 'cou_1': (-20, 0, 0), 'tete': (10, 0, 0), 'machoire': (-25, 0, 0), 'queue': (-15, 0, 0)})
    claque = M(wings(-10, 0, 40, -14), {'corps': (-8, 0, 0), 'cou_1': (16, 0, 0), 'tete': (-8, 0, 0)})
    vib = [(0.32 + 0.05 * k, M(arme, wings(0, 0, 0, 5 if k % 2 else -5)), L) for k in range(4)]
    P(a, [(0, {}), (0.3, arme)] + vib + [(0.52, arme), (0.6, claque, L), (0.75, M(claque, wings(6, 0, -6))), (1.2, {})], bones=WB + ['machoire'])
    P(a, [(0, {}), (0.3, {'corps': (0, 1, 2)}), (0.6, {'corps': (0, -1, -3)}, L), (1.2, {})], 'position', bones=['corps'])

    # --- tempete (1,8 s, frappe 0,9) : se redresse a la verticale et bat des ailes de toutes ses forces vers le sol ;
    #     au troisieme battement il hurle et la tempete se leve
    a = m.anim('tempete', 1.8, 'once')
    debout = {'corps': (42, 0, 0), 'cou_1': (-30, 0, 0), 'cou_2': (-10, 0, 0), 'tete': (-30, 0, 0), 'jambe_d': (60, 0, 0), 'jambe_g': (60, 0, 0),
              'queue': (20, 0, 0)}
    frames = [(0, {}), (0.25, M(debout, wings(50, 0, 10)))]
    for k, t in enumerate((0.42, 0.6, 0.76, 0.9, 1.08, 1.24, 1.4)):
        down = k % 2 == 0
        pose = M(debout, wings(-45 if down else 55, 0 if down else 20, 20 if down else 0, 15 if down else -15))
        if t == 0.9:
            pose = M(pose, {'machoire': (-38, 0, 0), 'tete': (-10, 0, 0)})
        frames.append((t, pose, L if down else 'ease'))
    frames += [(1.55, M(debout, wings(10))), (1.8, {})]
    P(a, frames, bones=WB + ['machoire'])
    P(a, [(0, {}), (0.25, {'corps': (0, 3, 0)}), (0.42, {'corps': (0, 5, 0)}), (0.6, {'corps': (0, 3, 0)}), (0.76, {'corps': (0, 6, 0)}),
          (0.9, {'corps': (0, 4, 0)}), (1.4, {'corps': (0, 5, 0)}), (1.8, {})], 'position', bones=['corps'])
    P(a, [(0, {'ame': SC(1)}), (0.4, {'ame': SC(1.2)}), (0.85, {'ame': SC(1.45)}), (0.9, {'ame': SC(0.8)}, L), (1.2, {'ame': SC(1.1)}),
          (1.8, {'ame': SC(1)})], 'scale', bones=['ame'])

    # --- degats (0,5 s) : encaisse en plein vol, ailes desordonnees, cou rejete
    a = m.anim('degats', 0.5, 'once')
    choc = M(wings(30, 20, 0, -20), {'corps': (14, 0, -14), 'cou_1': (-20, 0, 0), 'tete': (20, 14, 0), 'machoire': (-20, 0, 0)})
    P(a, [(0, {}), (0.08, choc, L), (0.22, M(choc, wings(-30), {'corps': (0, 0, 24)})), (0.5, {})], bones=WB + ['machoire'])
    P(a, [(0, {'ame': SC(1)}), (0.08, {'ame': SC(0.7)}, L), (0.22, {'ame': SC(1.2)}), (0.5, {'ame': SC(1)})], 'scale', bones=['ame'])

    # --- mort (1,8 s, figee) : les ailes se froissent, il bascule sur le flanc et s'ecrase au sol, une aile ecrasee
    a = m.anim('mort', 1.8, 'hold')
    chute = M(wings(60, 40, 10, -20), {'corps': (-20, 0, 30), 'cou_1': (20, 0, 0), 'tete': (20, 0, 20), 'machoire': (-30, 0, 0)})
    sol = M({'aile_d': (0, 12, -30), 'avant_aile_d': (0, -14, 4), 'main_d': (0, 20, 2), 'aile_g': (0, -6, -12), 'avant_aile_g': (0, 10, -4),
             'main_g': (0, -16, -2)},
            {'corps': (-10, 0, 20), 'cou_1': (30, 30, 0), 'cou_2': (-20, 0, 0), 'tete': (10, 0, -30), 'machoire': (-26, 0, 0),
             'jambe_d': (-30, 0, 20), 'jambe_g': (-20, 0, -10), 'queue': (10, 20, 0)})
    P(a, [(0, {}), (0.35, chute), (0.8, sol), (0.92, M(sol, {'corps': (0, 0, -8)})), (1.05, sol), (1.8, sol)], bones=WB + ['machoire'])
    P(a, [(0, {}), (0.35, {'corps': (0, 2, 0)}), (0.8, {'corps': (0, -9, 0)}), (1.8, {'corps': (0, -9, 0)})], 'position', bones=['corps'])
    P(a, [(0, {'ame': SC(1)}), (0.3, {'ame': SC(1.3)}), (1.2, {'ame': SC(0.35)}), (1.8, {'ame': SC(0.2)})], 'scale', bones=['ame'])
