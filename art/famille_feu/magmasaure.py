# -*- coding: utf-8 -*-
"""Magmasaure : grand saurien de basalte de la famille de feu. Corps massif bas sur pattes, cuirasse de plaques de basalte
fendues de veines de magma, rangee de cheminees dorsales d'ou suinte la lave, ventre incandescent, lourde tete cornue a la
gueule pleine de braises, longue queue terminee par une massue d'obsidienne. Tank de la famille, corps a corps. Attaques :
morsure, coup de queue (balaie tout autour de lui, repousse), crachat de lave (en cloche, flaque brulante), eruption
(se cabre et retombe : onde de choc et geysers de magma en anneau)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import (C, GLOW, BASALTE, BASALTE_PLEIN, BASALTE_SOMBRE, MAGMA, MAGMA_SOMBRE, OBSI, CENDRE, P_MAGMA, P_BASALTE,
                   eyes, ember_tip, scales, veins)

KEY = 'magmasaure'
TITLE = 'Magmasaure'
CLS = 'Magmasaure'
ENTITY_CLASS = 'MagmasaureEntity'
VISIBLE_BOX = (1.8, 1.5, 0)
VIEW_SCALE = 3.6
SHEET_SCALE = 2.2
GIF_SCALE = 2.2
NOMS = ('Magmasaure', 'Magmasaur')
SONS = {
    'morsure': (2, 'Le Magmasaure mord', 'Magmasaur bites'),
    'queue': (1, 'Une queue de pierre balaie', 'A stone tail sweeps'),
    'impact': (2, 'La massue de pierre frappe', 'A stone club hits'),
    'gorge': (1, 'La gorge du Magmasaure bouillonne', "Magmasaur's throat bubbles"),
    'crachat': (1, 'Le Magmasaure crache de la lave', 'Magmasaur spits lava'),
    'flaque': (1, 'La lave grésille', 'Lava sizzles'),
    'cabre': (1, 'Le Magmasaure se cabre', 'Magmasaur rears up'),
    'eruption': (1, 'Le sol entre en éruption', 'The ground erupts'),
    'pas': (4, 'Des pas lourds font trembler le sol', 'Heavy footsteps shake the ground'),
    'cri': (2, 'Le Magmasaure mugit', 'Magmasaur bellows'),
    'mort': (1, 'Le Magmasaure se fige en pierre', 'Magmasaur turns to stone'),
    'ambiance': (2, 'Le Magmasaure gronde', 'Magmasaur rumbles'),
}
FRAPPES = {'morsure': 0.45, 'queue': 0.65, 'crachat': 0.9, 'eruption': 1.25}

YEUX = stamp(['KK.....KK', 'WYy...yYW', '.yo...oy.'], C, glow=GLOW, ay='t', dy=1)
NARINES = stamp(['r.r'], C, glow=GLOW, ay='t', dy=1)
LEGS = ['avd', 'avg', 'ard', 'arg']
CUISSES = [f'cuisse_{k}' for k in LEGS]
TIBIAS = [f'tibia_{k}' for k in LEGS]
PATTES = [f'patte_{k}' for k in LEGS]
QUEUE = ['queue_1', 'queue_2', 'queue_3', 'queue_4']
CHEMINEES = [f'cheminee_{i}' for i in range(4)]


def lava_mouth(f):
    """Interieur de gueule : braises, dents d'obsidienne sur le bord."""
    for y in range(f.h):
        for x in range(f.w):
            f.px(x, y, P_MAGMA[4] if (x + y) % 3 else P_MAGMA[5], glow=True)


def belly(f):
    """Ventre incandescent : plaques sombres separees de fentes de magma."""
    if f.name != 'down':
        return
    for y in range(f.h):
        for x in range(f.w):
            if y % 4 == 0 or (x in (0, f.w - 1)):
                f.px(x, y, P_MAGMA[3], glow=True)
            elif y % 4 == 1:
                f.px(x, y, P_MAGMA[2], glow=True)


def plate_rows(f):
    """Plaques de cuirasse : joints sombres horizontaux et rivets de magma."""
    if not f.side or f.h < 4:
        return
    for y in range(3, f.h, 5):
        for x in range(f.w):
            f.px(x, y, P_BASALTE[0])
        for x in range(2, f.w - 1, 6):
            f.px(x, y - 1, P_MAGMA[3], glow=True)


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 24, 0), 'racine')
    m.cube(co, 'torse', (-11, 15, -19), (22, 18, 22), BASALTE, deco={'sides': [plate_rows, veins(1.0)], 'down': [belly], 'up': [scales(3)]})
    m.cube(co, 'bassin', (-10, 16, 3), (20, 16, 17), BASALTE, deco={'sides': [plate_rows, veins(1.0)], 'down': [belly], 'up': [scales(3)]})
    m.cube(co, 'epaules', (-12, 27, -17), (24, 7, 13), BASALTE_PLEIN, deco={'sides': [plate_rows], 'up': [scales(3)]})
    for side, sx in (('d', 1), ('g', -1)):
        # fente de magma le long du bas du flanc (le ventre rougeoie vu de cote)
        m.cube(co, f'flanc_{side}', ((10.5 if sx > 0 else -11.5), 15.5, -16), (1, 3, 34), MAGMA_SOMBRE, deco={'*': [veins(0.5)]}, share='flanc', mirror=sx < 0)
        # rangees d'osteodermes de cendre claire sur le dos
        for i in range(6):
            z = -16 + 6 * i
            m.cube(co, f'ecaille_{side}_{i}', ((5.5 if sx > 0 else -9.5), 33 if i < 3 else 32, z), (4, 2, 4), CENDRE, deco={'sides': [ember_tip] if i % 2 else []},
                   share='ecaille' if i % 2 == 0 else 'ecaille_b', mirror=sx < 0)
    # cheminees dorsales : petits volcans de basalte a bouche de magma (la lave en deborde), de la nuque a la croupe
    for i in range(4):
        z = -13 + 8 * i
        h = (4, 6, 6, 4)[i]
        y0 = 34 if i < 2 else 32
        b = m.bone(f'cheminee_{i}', (0, y0, z + 3), co)
        m.cube(b, f'cheminee_{i}_base', (-3.5, y0, z), (7, h, 7), BASALTE_PLEIN, deco={'sides': [veins(2.4, (2, 5))]}, share=f'cheminee_base_{h}')
        m.cube(b, f'cheminee_{i}_col', (-2.5, y0 + h, z + 1), (5, 2, 5), BASALTE_SOMBRE, deco={'sides': [ember_tip]}, share='cheminee_col')
        m.cube(b, f'cheminee_{i}_bouche', (-1.5, y0 + h + 1.5, z + 2), (3, 1, 3), MAGMA, deco={'*': [ember_tip]}, share='bouche_cheminee')
    # cou et tete : crane plat et large, cornes d'obsidienne vers l'arriere, gueule de braise
    cou = m.bone('cou', (0, 26, -18), co, rot=(6, 0, 0))
    m.cube(cou, 'cou_cube', (-7, 18, -28), (14, 13, 11), BASALTE, deco={'sides': [plate_rows], 'down': [belly]})
    te = m.bone('tete', (0, 25, -27), cou, rot=(-4, 0, 0))
    m.cube(te, 'crane', (-8, 20, -41), (16, 11, 15), BASALTE, deco={'north': [YEUX], 'up': [scales(3)], 'sides': [veins(1.2)]})
    m.cube(te, 'museau', (-6, 20, -49), (12, 8, 8), BASALTE_PLEIN, deco={'north': [NARINES]})
    m.cube(te, 'gueule_haut', (-5.5, 19, -48.5), (11, 1, 14), MAGMA, deco={'*': [lava_mouth]})
    m.cube(te, 'crete', (-2, 31, -39), (4, 3, 11), OBSI)
    for side, sx in (('droite', 1), ('gauche', -1)):
        c = m.bone(f'corne_{side}', (6 * sx, 29, -30), te, rot=(30, 20 * sx, 0))
        m.cube(c, f'corne_{side}_base', (6 * sx - 2, 27, -30), (4, 4, 7), OBSI, share='corne', mirror=sx < 0)
        m.cube(c, f'corne_{side}_pointe', (6 * sx - 1, 28, -23), (2, 2, 5), MAGMA, deco={'*': [ember_tip]}, share='corne_pointe', mirror=sx < 0)
        m.cube(te, f'joue_{side}', ((8 if sx > 0 else -10), 21, -39), (2, 7, 8), OBSI, share='joue', mirror=sx < 0)
    ma = m.bone('machoire', (0, 21, -36), te)
    m.cube(ma, 'machoire_cube', (-6, 16, -48), (12, 4, 13), BASALTE_PLEIN, deco={'down': [belly]})
    m.cube(ma, 'gueule_bas', (-5.5, 19.5, -47.5), (11, 1, 12), MAGMA, deco={'*': [lava_mouth]})
    m.cube(ma, 'dents', (-5.5, 20, -48), (11, 2, 1), OBSI, deco={'north': [stamp(['v.v.v.v.v.v'], C)]})
    # queue : quatre segments, massue d'obsidienne herissee au bout
    q = m.bone('queue_1', (0, 26, 18), co, rot=(10, 0, 0))
    m.cube(q, 'queue_1_cube', (-7, 19, 18), (14, 12, 12), BASALTE, deco={'sides': [plate_rows], 'down': [belly], 'up': [scales(3)]})
    q2 = m.bone('queue_2', (0, 25, 30), q, rot=(6, 0, 0))
    m.cube(q2, 'queue_2_cube', (-5.5, 20, 30), (11, 10, 11), BASALTE, deco={'sides': [veins(1.4)], 'up': [scales(3)]})
    q3 = m.bone('queue_3', (0, 25, 41), q2, rot=(-6, 0, 0))
    m.cube(q3, 'queue_3_cube', (-4, 21, 41), (8, 8, 10), BASALTE, deco={'sides': [veins(1.4)]})
    q4 = m.bone('queue_4', (0, 25, 51), q3, rot=(-6, 0, 0))
    m.cube(q4, 'massue', (-6, 19, 51), (12, 12, 11), OBSI, deco={'sides': [veins(1.0)]})
    for i, (dx, dy, dz) in enumerate(((6, 5, 3), (-8, 5, 3), (-1.5, 12, 3), (-1.5, -2, 3))):
        size = (2, 3, 3) if abs(dx) > 2 else (3, 2, 3)
        m.cube(q4, f'massue_pointe_{i}', (dx, 20 + dy, 51 + dz), size, MAGMA, deco={'*': [ember_tip]})
    # pattes : cuisse epaisse, tibia, patte griffue a plat (coudes ecartes)
    for k in LEGS:
        sx = 1 if k.endswith('d') else -1
        front = k.startswith('av')
        z = -10 if front else 10
        x = 11 * sx
        j = m.bone(f'cuisse_{k}', (x, 22, z), co, rot=(0, 0, -6 * sx))
        m.cube(j, f'cuisse_{k}_cube', (x - 4, 11, z - 4.5), (8, 13, 9), BASALTE, deco={'sides': [plate_rows]}, share='cuisse', mirror=sx < 0)
        t = m.bone(f'tibia_{k}', (x, 11, z), j, rot=(0, 0, 6 * sx))
        m.cube(t, f'tibia_{k}_cube', (x - 3, 3, z - 3), (6, 8, 6), BASALTE_PLEIN, deco={'sides': [veins(1.5)]}, share='tibia', mirror=sx < 0)
        p = m.bone(f'patte_{k}', (x, 3, z), t)
        m.cube(p, f'patte_{k}_cube', (x - 3.5, 0, z - 6), (7, 3, 9), BASALTE_SOMBRE, share='patte', mirror=sx < 0)
        m.cube(p, f'patte_{k}_griffes', (x - 3.5, 0, z - 8), (7, 2, 2), OBSI, deco={'north': [stamp(['v.v.v.v'], C)], 'up': [ember_tip]}, share='griffes')
    return m


COLORS = {'racine': 0, 'corps': 1, 'cou': 3, 'tete': 2, 'machoire': 2, 'queue_1': 4, 'cheminee_2': 5}


def animations(m):
    P, M, SC = ek.key_poses, ek.M, ek.SC
    L = 'linear'
    FL = ('cuisse_avd', 'tibia_avd', 'patte_avd', 'cuisse_avg', 'tibia_avg', 'patte_avg')
    BL = ('cuisse_ard', 'tibia_ard', 'patte_ard', 'cuisse_arg', 'tibia_arg', 'patte_arg')
    legs = ek.legs
    BODY = ['corps', 'cou', 'tete', 'machoire'] + QUEUE
    ALL = CUISSES + TIBIAS + PATTES + BODY

    # --- repos (3,2 s) : respire lourdement, la tete balance, la queue ondule au ras du sol, les cheminees pulsent
    a = m.anim('repos', 3.2, 'loop')
    P(a, [(0, {}), (0.8, {'tete': (-4, 10, 0), 'cou': (2, 4, 0)}), (1.6, {'tete': (4, 0, 0), 'machoire': (-8, 0, 0)}), (2.4, {'tete': (-4, -10, 0), 'cou': (2, -4, 0)}),
          (3.2, {})], bones=['tete', 'cou', 'machoire'])
    P(a, [(0, {}), (1.6, {'corps': (0, 0.8, 0)}), (3.2, {})], 'position', bones=['corps'])
    ek.sway(a, QUEUE, 3.2, (4, 6, 9, 12), axis=1, phase_step=0.12)
    P(a, [(0, {c: SC(1) for c in CHEMINEES})] + [(0.4 + 0.5 * i, M({c: SC(1) for c in CHEMINEES}, {CHEMINEES[i]: (0.25, 0.25, 0.25)})) for i in range(4)] +
      [(3.2, {c: SC(1) for c in CHEMINEES})], 'scale', bones=CHEMINEES)

    # --- marche (1,4 s) : pas lourds en diagonale, epaules qui roulent, tete basse, queue qui balance
    a = m.anim('marche', 1.4, 'loop')
    frames = []
    for i in range(9):
        ph = i / 8
        out = {}
        for k, off in (('avd', 0.0), ('arg', 0.0), ('avg', 0.5), ('ard', 0.5)):
            s = math.sin(2 * math.pi * (ph + off))
            c = math.cos(2 * math.pi * (ph + off))
            out[f'cuisse_{k}'] = (24 * s, 0, 0)
            out[f'tibia_{k}'] = (-18 * max(0.0, c) if k.startswith('av') else 16 * max(0.0, c), 0, 0)
            out[f'patte_{k}'] = (-12 * s, 0, 0)
        s2 = math.sin(4 * math.pi * ph)
        out.update({'corps': (0, 0, 3 * math.sin(2 * math.pi * ph)), 'cou': (-4, 6 * math.sin(2 * math.pi * ph), 0), 'tete': (2, -4 * math.sin(2 * math.pi * ph), 0),
                    'queue_1': (0, -8 * math.sin(2 * math.pi * ph), 0), 'queue_2': (0, -10 * math.sin(2 * math.pi * ph - 0.6), 0),
                    'queue_3': (0, -12 * math.sin(2 * math.pi * ph - 1.2), 0), 'queue_4': (0, -12 * math.sin(2 * math.pi * ph - 1.8), 0), 'machoire': (0, 0, 0)})
        frames.append((1.4 * ph, out, 'catmullrom'))
    P(a, frames, bones=ALL)
    P(a, [(1.4 * i / 8, {'corps': (0, 0.8 * abs(math.sin(2 * math.pi * i / 8)), 0)}, 'catmullrom') for i in range(9)], 'position', bones=['corps'])

    # --- morsure (1,0 s, frappe 0,45) : recule la tete gueule grande ouverte, puis la projette et claque
    a = m.anim('morsure', 1.0, 'once')
    arme = M({'cou': (16, 0, 0), 'tete': (10, 0, 0), 'machoire': (-40, 0, 0), 'corps': (4, 0, 0)}, legs((-8, 6, 0), (-8, 6, 0), names=FL))
    claque = M({'cou': (-14, 0, 0), 'tete': (-8, 0, 0), 'machoire': (-2, 0, 0), 'corps': (-4, 0, 0)}, legs((16, -8, -6), (16, -8, -6), names=FL))
    P(a, [(0, {}), (0.32, arme), (0.45, claque, L), (0.55, M(claque, {'tete': (0, 0, 8)})), (1.0, {})], bones=ALL)
    P(a, [(0, {}), (0.32, {'corps': (0, 0, 3)}), (0.45, {'corps': (0, -1, -5)}, L), (0.6, {'corps': (0, -1, -4)}), (1.0, {})], 'position', bones=['corps'])

    # --- queue (1,3 s, frappe 0,65) : pivote sur ses pattes avant et fouette tout autour de lui avec la massue
    a = m.anim('queue', 1.3, 'once')
    arme = M({'corps': (0, 30, 0), 'queue_1': (0, 30, 0), 'queue_2': (0, 25, 0), 'queue_3': (0, 20, 0), 'queue_4': (0, 15, 0), 'cou': (0, -20, 0), 'tete': (0, -10, 0)},
             legs((10, -6, 0), (-10, 6, 0), names=FL))
    fouette = M({'corps': (0, -60, 0), 'queue_1': (0, -40, 0), 'queue_2': (0, -35, 0), 'queue_3': (0, -30, 0), 'queue_4': (0, -25, 0), 'cou': (0, 20, 0),
                 'tete': (0, 10, 0)}, legs((-10, 6, 0), (10, -6, 0), names=BL))
    suite = M(fouette, {'corps': (0, -25, 0), 'queue_2': (0, -15, 0), 'queue_3': (0, -20, 0), 'queue_4': (0, -25, 0)})
    P(a, [(0, {}), (0.45, arme), (0.65, fouette, L), (0.8, suite), (1.3, {})], bones=ALL)

    # --- crachat (1,6 s, frappe 0,9) : la gorge enfle et rougeoie, il releve la tete et crache une boule de lave en cloche
    a = m.anim('crachat', 1.6, 'once')
    gonfle = M({'cou': (-10, 0, 0), 'tete': (-6, 0, 0), 'machoire': (-6, 0, 0), 'corps': (-4, 0, 0)}, legs((-12, 10, 0), (-12, 10, 0), names=FL))
    leve = M({'cou': (24, 0, 0), 'tete': (14, 0, 0), 'machoire': (-36, 0, 0), 'corps': (6, 0, 0)}, legs((8, -6, 0), (8, -6, 0), names=FL))
    vib = [(0.3 + 0.08 * k, M(gonfle, {'tete': (0, 0, 3 if k % 2 else -3), 'cou': (0, 0, 2 if k % 2 else -2)}), L) for k in range(5)]
    P(a, [(0, {}), (0.25, gonfle)] + vib + [(0.75, M(gonfle, {'cou': (-14, 0, 0)})), (0.9, leve, L), (1.1, leve), (1.6, {})], bones=ALL)
    P(a, [(0, {'cou': SC(1)}), (0.25, {'cou': SC(1.05)}), (0.75, {'cou': SC(1.18)}), (0.9, {'cou': SC(0.95)}, L), (1.2, {'cou': SC(1)}), (1.6, {'cou': SC(1)})],
      'scale', bones=['cou'])

    # --- eruption (2,0 s, frappe 1,25) : se cabre sur ses pattes arriere, rugit (les cheminees crachent), retombe de tout son
    #     poids sur ses pattes avant
    a = m.anim('eruption', 2.0, 'once')
    cabre = M({'corps': (30, 0, 0), 'cou': (10, 0, 0), 'tete': (16, 0, 0), 'machoire': (-34, 0, 0), 'queue_1': (-24, 0, 0), 'queue_2': (-6, 0, 0)},
              legs((-50, 40, 20), (-50, 40, 20), names=FL), legs((-30, 20, 10), (-30, 20, 10), names=BL))
    rugit = M(cabre, {'corps': (6, 0, 0), 'tete': (10, 0, 0), 'machoire': (-44, 0, 0)})
    tombe = M({'corps': (-8, 0, 0), 'cou': (-12, 0, 0), 'tete': (-6, 0, 0), 'machoire': (-14, 0, 0), 'queue_1': (10, 0, 0), 'queue_2': (8, 0, 0)},
              legs((20, -30, 10), (20, -30, 10), names=FL), legs((10, -8, 0), (10, -8, 0), names=BL))
    vib = [(0.75 + 0.07 * k, M(rugit, {'tete': (0, 0, 4 if k % 2 else -4), 'corps': (0, 0, 1.5 if k % 2 else -1.5)}), L) for k in range(5)]
    P(a, [(0, {}), (0.6, cabre)] + vib + [(1.12, M(rugit, {'corps': (4, 0, 0)})), (1.25, tombe, L), (1.4, M(tombe, {'corps': (2, 0, 0)})), (1.55, tombe),
                                         (2.0, {})], bones=ALL)
    P(a, [(0, {}), (0.6, {'corps': (0, 6, 4)}), (1.12, {'corps': (0, 8, 4)}), (1.25, {'corps': (0, -3, -2)}, L), (1.4, {'corps': (0, -1, -2)}), (2.0, {})],
      'position', bones=['corps'])
    P(a, [(0, {c: SC(1) for c in CHEMINEES}), (0.7, {c: SC(1.15) for c in CHEMINEES}), (1.1, {c: SC(1.3) for c in CHEMINEES}),
          (1.25, {c: SC(0.85) for c in CHEMINEES}, L), (1.6, {c: SC(1) for c in CHEMINEES}), (2.0, {c: SC(1) for c in CHEMINEES})], 'scale', bones=CHEMINEES)

    # --- degats (0,5 s)
    a = m.anim('degats', 0.5, 'once')
    choc = {'corps': (-4, 0, -6), 'cou': (10, 12, 0), 'tete': (12, 10, 6), 'machoire': (-20, 0, 0), 'queue_1': (0, 14, 0), 'queue_2': (0, 10, 0)}
    P(a, [(0, {}), (0.08, choc, L), (0.22, M(choc, {'tete': (-8, -16, -8), 'corps': (2, 0, 8)})), (0.5, {})], bones=BODY)

    # --- mort (2,2 s, figee) : chancelle, les pattes cedent, s'effondre sur le ventre, la tete tombe, la lave se fige
    a = m.anim('mort', 2.2, 'hold')
    chancelle = M({'corps': (0, 0, 8), 'cou': (6, 0, 0), 'tete': (10, 0, 10), 'machoire': (-24, 0, 0), 'queue_1': (0, 10, 0)},
                  legs((-10, 20, 0), (0, 0, 0), names=FL))
    couche = M({'corps': (0, 0, 4), 'cou': (-14, 0, 6), 'tete': (-10, 20, 12), 'machoire': (-16, 0, 0), 'queue_1': (6, 16, 0), 'queue_2': (4, 14, 0),
                'queue_3': (0, 10, 0)},
               legs((-70, 80, 0), (-70, 80, 0), names=FL), legs((60, -70, 10), (60, -70, 10), names=BL))
    P(a, [(0, {}), (0.4, chancelle), (0.7, M(chancelle, {'corps': (0, 0, -6)})), (1.3, couche), (1.45, M(couche, {'tete': (6, 0, 0), 'corps': (2, 0, 0)})),
          (1.6, couche), (2.2, couche)], bones=ALL)
    P(a, [(0, {}), (0.4, {'corps': (0, -1, 0)}), (1.3, {'corps': (0, -10, 0)}), (2.2, {'corps': (0, -10, 0)})], 'position', bones=['corps'])
    P(a, [(0, {c: SC(1) for c in CHEMINEES}), (0.5, {c: SC(1.15) for c in CHEMINEES}), (2.0, {c: SC(0.8) for c in CHEMINEES}),
          (2.2, {c: SC(0.8) for c in CHEMINEES})], 'scale', bones=CHEMINEES)
