# -*- coding: utf-8 -*-
"""Molossard : molosse de feu de la famille de feu. Dogue massif au poitrail enorme, pelage ras de cendre et de basalte
fendu de magma, criniere de flammes sur la nuque et les epaules, collier de laiton a pointes ou pend un bout de chaine,
machoire lourde qui bave de la lave, yeux de magma, oreilles coupees, queue en panache de flammes. Chasse au corps a
corps. Attaques : crocs (double morsure rapide), ruee (charge en ligne droite tete baissee, renverse ce qu'elle percute),
embrasement (se dresse, la criniere s'embrase : anneau de feu autour de lui puis aura brulante quelques secondes)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import (C, GLOW, CENDRE, BASALTE, BASALTE_SOMBRE, MAGMA, MAGMA_SOMBRE, FLAMME, LAITON, OBSI, ember_tip, brass_band,
                   flame_grad, veins)

KEY = 'molossard'
TITLE = 'Molossard'
CLS = 'Molossard'
ENTITY_CLASS = 'MolossardEntity'
VISIBLE_BOX = (1.2, 1.3, 0)
VIEW_SCALE = 6.0
SHEET_SCALE = 3.4
GIF_SCALE = 3.4
NOMS = ('Molossard', 'Blazehound')
SONS = {
    'crocs': (2, 'Le Molossard mord', 'Blazehound bites'),
    'grognement': (2, 'Le Molossard gronde', 'Blazehound growls'),
    'aboiement': (2, 'Le Molossard aboie', 'Blazehound barks'),
    'ruee': (1, 'Le Molossard charge', 'Blazehound charges'),
    'choc': (1, 'Le Molossard percute', 'Blazehound rams'),
    'embrasement': (1, "La crinière du Molossard s'embrase", "Blazehound's mane flares"),
    'anneau': (1, 'Un anneau de feu se propage', 'A ring of fire spreads'),
    'pas': (4, 'De lourdes pattes frappent le sol', 'Heavy paws pound'),
    'cri': (2, 'Le Molossard glapit', 'Blazehound yelps'),
    'mort': (1, "Le Molossard s'éteint", 'Blazehound burns out'),
    'ambiance': (2, 'Le Molossard halète', 'Blazehound pants'),
}
FRAPPES = {'crocs': 0.3, 'ruee': 0.55, 'embrasement': 0.95}

YEUX = stamp(['KK..KK', 'Ky..yK'], C, glow=GLOW, ay='t', dy=1)
TRUFFE = stamp(['KKK', 'K.K'], C, ay='t', dy=0)
BAVE = stamp(['o..o', 'y..y'], C, glow=GLOW, ay='b')

LEGS = ['avd', 'avg', 'ard', 'arg']
CUISSES = [f'jambe_{k}' for k in LEGS]
TIBIAS = [f'tibia_{k}' for k in LEGS]
PATTES = [f'patte_{k}' for k in LEGS]
QUEUE = ['queue_1', 'queue_2']
CRINIERE = ['criniere_1', 'criniere_2', 'criniere_3']
OREILLES = ['oreille_droite', 'oreille_gauche']
AV = ('jambe_avd', 'tibia_avd', 'patte_avd', 'jambe_avg', 'tibia_avg', 'patte_avg')
AR = ('jambe_ard', 'tibia_ard', 'patte_ard', 'jambe_arg', 'tibia_arg', 'patte_arg')


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 16, 0), 'racine')
    # poitrail enorme, dos qui descend vers une croupe plus etroite, ventre fendu de magma
    m.cube(co, 'poitrail', (-6, 11, -12), (12, 12, 10), BASALTE, deco={'sides': [veins(1.0)], 'north': [veins(1.4)]})
    m.cube(co, 'dos', (-5, 13, -2), (10, 9, 9), CENDRE, deco={'sides': [veins(0.8)]})
    m.cube(co, 'croupe', (-4.5, 13, 7), (9, 8, 6), BASALTE, deco={'up': [stamp(['K.K'], C)]})
    m.cube(co, 'ventre', (-3.5, 11, -2), (7, 2, 10), MAGMA_SOMBRE)
    # criniere de flammes : trois touffes sur la nuque et les epaules
    for i, (z, h, w) in enumerate(((-12, 7, 10), (-7, 6, 9), (-2, 4, 7))):
        c = m.bone(CRINIERE[i], (0, 22, z + 2), co, rot=(-20, 0, 0))
        m.cube(c, f'{CRINIERE[i]}_flamme', (-w / 2, 22, z), (w, h, 4), FLAMME, deco={'*': [flame_grad], 'up': [ember_tip]})
    # cou court et epais, collier de laiton a pointes, chaine
    cou = m.bone('cou', (0, 20, -12), co, rot=(-10, 0, 0))
    m.cube(cou, 'cou_cube', (-4.5, 14, -17), (9, 9, 6), BASALTE, deco={'sides': [veins(0.8)]})
    m.cube(cou, 'collier', (-5, 15, -16), (10, 4, 4), LAITON, deco={'sides': [brass_band]})
    for k, x in enumerate((-4, 0, 4)):
        m.cube(cou, f'collier_pointe_{k}', (x - 0.5, 19, -15), (1, 2, 1), LAITON, deco={'up': [ember_tip]}, share='pointe_collier')
    m.cube(cou, 'chaine', (-0.5, 11, -16), (1, 4, 1), OBSI)
    # tete carree, machoire lourde qui bave de la lave, oreilles coupees
    te = m.bone('tete', (0, 20, -17), cou, rot=(8, 0, 0))
    m.cube(te, 'crane', (-5, 15, -25), (10, 9, 8), CENDRE, deco={'north': [YEUX], 'up': [stamp(['k.k'], C)]})
    m.cube(te, 'museau', (-3.5, 15, -30), (7, 5, 5), BASALTE, deco={'north': [TRUFFE]})
    m.cube(te, 'babines', (-4, 14, -30), (8, 2, 6), BASALTE_SOMBRE, deco={'north': [BAVE]})
    for side, sx in (('droite', 1), ('gauche', -1)):
        b = m.bone(f'oreille_{side}', (3.5 * sx, 24, -21), te, rot=(-15, 0, -20 * sx))
        m.cube(b, f'oreille_{side}_cube', (3.5 * sx - 1, 24, -22), (2, 3, 2), BASALTE_SOMBRE, share='oreille_m', mirror=sx < 0)
    ma = m.bone('machoire', (0, 15, -24), te)
    m.cube(ma, 'machoire_cube', (-4, 12, -30), (8, 3, 7), BASALTE_SOMBRE,
           deco={'up': [stamp(['W.W..W.W', '........', '.oyyyyo.'], C, glow=GLOW, ay='b')], 'north': [stamp(['y..y'], C, glow=GLOW, ay='t')]})
    m.cube(ma, 'langue_lave', (-2, 13, -28), (4, 1, 4), MAGMA)
    # queue : panache de flammes
    q = m.bone('queue_1', (0, 20, 13), co, rot=(-35, 0, 0))
    m.cube(q, 'queue_1_cube', (-1.5, 18.5, 13), (3, 3, 5), BASALTE)
    q2 = m.bone('queue_2', (0, 20, 18), q, rot=(-20, 0, 0))
    m.cube(q2, 'queue_2_flamme', (-2, 18, 18), (4, 4, 6), FLAMME, deco={'*': [flame_grad], 'south': [ember_tip]})
    # pattes epaisses : cuisse, tibia, patte aux griffes de magma
    for k in LEGS:
        sx = 1 if k.endswith('d') else -1
        front = k.startswith('av')
        z = -8 if front else 9
        x = (5 if front else 4) * sx
        j = m.bone(f'jambe_{k}', (x, 14, z), co, rot=(0, 0, 0) if front else (-14, 0, 0))
        m.cube(j, f'jambe_{k}_cube', (x - 2, 7, z - 2), (4, 8, 4), BASALTE if front else CENDRE, share=f'cuisse_{"av" if front else "ar"}', mirror=sx < 0)
        t = m.bone(f'tibia_{k}', (x, 7, z), j, rot=(0, 0, 0) if front else (24, 0, 0))
        m.cube(t, f'tibia_{k}_cube', (x - 1.5, 2, z - 1.5), (3, 6, 3), BASALTE_SOMBRE, share='tibia_m', mirror=sx < 0)
        p = m.bone(f'patte_{k}', (x, 2, z), t, rot=(0, 0, 0) if front else (-10, 0, 0))
        m.cube(p, f'patte_{k}_cube', (x - 2, 0, z - 3), (4, 2, 5), BASALTE, share='patte_m', mirror=sx < 0)
        m.cube(p, f'patte_{k}_griffes', (x - 2, 0, z - 4), (4, 1, 1), MAGMA, deco={'*': [ember_tip]}, share='griffes_m')
    return m


COLORS = {'racine': 0, 'corps': 1, 'cou': 3, 'tete': 2, 'machoire': 2, 'queue_1': 4, 'criniere_1': 5}


def gait(ph, amp=1.0):
    out = {}
    for k, off in (('avd', 0.0), ('avg', 0.12), ('ard', 0.5), ('arg', 0.62)):     # galop : les paires presque ensemble
        s = math.sin(2 * math.pi * (ph + off))
        c = math.cos(2 * math.pi * (ph + off))
        front = k.startswith('av')
        out[f'jambe_{k}'] = ((36 if front else 32) * s * amp, 0, 0)
        out[f'tibia_{k}'] = (((-30 if front else 28) * max(0.0, c)) * amp, 0, 0)
        out[f'patte_{k}'] = ((-18 if front else -14) * s * amp, 0, 0)
    return out


def animations(m):
    P, M, SC = ek.key_poses, ek.M, ek.SC
    L = 'linear'
    BODY = CUISSES + TIBIAS + PATTES + ['corps', 'cou', 'tete', 'machoire'] + QUEUE + OREILLES

    # --- repos (2,4 s) : halete gueule entrouverte (la lave goutte), criniere qui danse, queue qui balance
    a = m.anim('repos', 2.4, 'loop')
    frames = []
    for i in range(13):
        t = 2.4 * i / 12
        pant = math.sin(2 * math.pi * i / 3)
        frames.append((t, {'machoire': (-8 - 5 * pant, 0, 0), 'tete': (2 * pant, 6 * math.sin(2 * math.pi * i / 12), 0), 'cou': (1.5 * pant, 0, 0)},
                       'catmullrom'))
    P(a, frames, bones=['machoire', 'tete', 'cou'])
    P(a, [(0, {}), (1.2, {'corps': (0, 0.5, 0)}), (2.4, {})], 'position', bones=['corps'])
    ek.sway(a, CRINIERE, 0.8, 7.0, axis=0, phase_step=0.3)
    ek.sway(a, QUEUE, 1.2, 10.0, axis=1, phase_step=0.2)

    # --- course (0,5 s) : galop lourd, tete basse, criniere couchee par le vent
    a = m.anim('course', 0.5, 'loop')
    frames = []
    for i in range(9):
        ph = i / 8
        fr = M(gait(ph), {'corps': (4 * math.sin(2 * math.pi * ph), 0, 0), 'tete': (-6 - 4 * math.sin(2 * math.pi * ph), 0, 0), 'cou': (-8, 0, 0),
                          'machoire': (-14, 0, 0), 'queue_1': (-20, 0, 0), 'oreille_droite': (-20, 0, 0), 'oreille_gauche': (-20, 0, 0),
                          'criniere_1': (-25, 0, 0), 'criniere_2': (-25, 0, 0), 'criniere_3': (-25, 0, 0)})
        frames.append((0.5 * ph, fr, 'catmullrom'))
    P(a, frames, bones=BODY + CRINIERE)
    P(a, [(0.5 * i / 8, {'corps': (0, 1.4 * abs(math.sin(2 * math.pi * i / 8)), 0)}, 'catmullrom') for i in range(9)], 'position', bones=['corps'])

    # --- crocs (1,0 s, frappe 0,3 puis 0,6) : grogne, se jette deux fois de suite, machoires qui claquent
    a = m.anim('crocs', 1.0, 'once')
    arme = M({'cou': (10, 0, 0), 'tete': (10, 0, 0), 'machoire': (-34, 0, 0), 'corps': (4, 0, 0)}, ek.legs((14, -14, 0), (14, -14, 0), names=AR))
    mord = M({'cou': (-16, 0, 0), 'tete': (-8, 0, 0), 'machoire': (-2, 0, 0), 'corps': (-6, 0, 0)}, ek.legs((24, -8, -12), (24, -8, -12), names=AV))
    P(a, [(0, {}), (0.2, arme), (0.3, mord, L), (0.42, M(arme, {'tete': (0, 14, 0)})), (0.6, M(mord, {'tete': (0, -12, 6)}), L),
          (0.72, M(mord, {'machoire': (-20, 0, 0)})), (1.0, {})], bones=BODY)
    P(a, [(0, {}), (0.2, {'corps': (0, -1.5, 2)}), (0.3, {'corps': (0, 0, -4)}, L), (0.42, {'corps': (0, -1, -1)}), (0.6, {'corps': (0, 0, -6)}, L),
          (1.0, {})], 'position', bones=['corps'])

    # --- ruee (1,6 s, frappe 0,55 = depart) : gratte le sol, baisse la tete, puis fonce au galop tete basse ; freine a la fin
    a = m.anim('ruee', 1.6, 'once')
    gratte = M({'corps': (6, 0, 0), 'cou': (14, 0, 0), 'tete': (16, 0, 0), 'machoire': (-10, 0, 0), 'queue_1': (10, 0, 0)},
               ek.legs((10, -16, 0), (10, -16, 0), names=AR))
    frames = [(0, {}), (0.15, M(gratte, {'jambe_avd': (-30, 0, 0), 'tibia_avd': (-20, 0, 0)})), (0.3, M(gratte, {'jambe_avd': (20, 0, 0)})),
              (0.45, M(gratte, {'jambe_avd': (-30, 0, 0), 'tibia_avd': (-20, 0, 0)})), (0.55, gratte, L)]
    for i in range(1, 9):
        ph = i / 4
        frames.append((0.55 + 0.1 * i, M(gait(ph % 1.0, 1.2), {'corps': (-4, 0, 0), 'cou': (20, 0, 0), 'tete': (18, 0, 0), 'queue_1': (-30, 0, 0),
                                                             'criniere_1': (-35, 0, 0), 'criniere_2': (-35, 0, 0), 'criniere_3': (-35, 0, 0)})))
    frames += [(1.4, M(ek.legs((-40, 20, 10), (-40, 20, 10), names=AV), {'corps': (10, 0, 0), 'tete': (-10, 0, 0)})), (1.6, {})]
    P(a, frames, bones=BODY + CRINIERE)
    P(a, [(0, {}), (0.55, {'corps': (0, -1.5, 0)}), (1.35, {'corps': (0, 0, 0)}), (1.4, {'corps': (0, -1, 2)}), (1.6, {})], 'position', bones=['corps'])

    # --- embrasement (1,8 s, frappe 0,95) : se dresse sur les pattes arriere, la criniere enfle, puis retombe de tout son
    #     poids et rugit, criniere et queue embrasees (grandes flammes)
    a = m.anim('embrasement', 1.8, 'once')
    dresse = M(ek.legs((-50, 30, 10), (-50, 30, 10), names=AV), ek.legs((40, -60, 20), (40, -60, 20), names=AR),
               {'corps': (38, 0, 0), 'cou': (-14, 0, 0), 'tete': (-16, 0, 0), 'machoire': (-30, 0, 0), 'queue_1': (-20, 0, 0)})
    rugit = M(ek.legs((26, -10, -16), (26, -10, -16), names=AV), {'corps': (8, 0, 0), 'cou': (-10, 0, 0), 'tete': (-24, 0, 0), 'machoire': (-40, 0, 0),
                                                               'queue_1': (-40, 0, 0)})
    vib = [(1.05 + 0.08 * k, M(rugit, {'tete': (0, 0, 3 if k % 2 else -3)}), L) for k in range(6)]
    P(a, [(0, {}), (0.6, dresse), (0.85, M(dresse, {'corps': (4, 0, 0)})), (0.95, rugit, L)] + vib + [(1.6, M(rugit, {'machoire': (-10, 0, 0)})), (1.8, {})],
      bones=BODY)
    P(a, [(0, {}), (0.6, {'corps': (0, 3, 4)}), (0.85, {'corps': (0, 4, 5)}), (0.95, {'corps': (0, -2, 0)}, L), (1.1, {'corps': (0, -1, 0)}), (1.8, {})],
      'position', bones=['corps'])
    big = {c: (1.5, 1.8, 1.4) for c in CRINIERE}
    big['queue_2'] = (1.4, 1.4, 1.6)
    P(a, [(0, {c: SC(1) for c in CRINIERE + ['queue_2']}), (0.6, {c: (1.2, 1.3, 1.2) for c in CRINIERE + ['queue_2']}), (0.95, big, L),
          (1.5, big), (1.8, {c: SC(1) for c in CRINIERE + ['queue_2']})], 'scale', bones=CRINIERE + ['queue_2'])

    # --- degats (0,45 s) : encaisse de cote en grondant
    a = m.anim('degats', 0.45, 'once')
    choc = {'corps': (6, 0, -8), 'tete': (14, 12, 6), 'cou': (6, 0, 0), 'machoire': (-20, 0, 0), 'queue_1': (10, 0, 0),
            'oreille_droite': (-30, 0, 0), 'oreille_gauche': (-30, 0, 0)}
    P(a, [(0, {}), (0.07, choc, L), (0.18, M(choc, {'tete': (-10, -16, -8), 'corps': (0, 0, 10)})), (0.45, {})], bones=BODY)

    # --- mort (1,8 s, figee) : les pattes cedent, il s'effondre sur le flanc, la criniere s'eteint
    a = m.anim('mort', 1.8, 'hold')
    cede = M(ek.legs((-20, 40, 0), (-20, 40, 0), names=AV), ek.legs((30, -50, 0), (30, -50, 0), names=AR),
             {'corps': (0, 0, 10), 'tete': (20, 0, 0), 'cou': (10, 0, 0), 'machoire': (-20, 0, 0)})
    flanc = M({'jambe_avd': (-50, 0, -20), 'jambe_ard': (60, 0, -20), 'jambe_avg': (-30, 0, 10), 'jambe_arg': (40, 0, 10),
               'tibia_avd': (30, 0, 0), 'tibia_ard': (-20, 0, 0), 'tibia_avg': (20, 0, 0), 'tibia_arg': (-30, 0, 0)},
              {'corps': (0, 0, 80), 'tete': (-10, 0, -30), 'cou': (6, 0, -10), 'machoire': (-26, 0, 0), 'queue_1': (10, 30, 0)})
    P(a, [(0, {}), (0.35, cede), (0.8, flanc), (0.95, M(flanc, {'tete': (8, 0, 0), 'corps': (0, 0, -6)})), (1.1, flanc), (1.8, flanc)], bones=BODY)
    P(a, [(0, {}), (0.35, {'corps': (0, -5, 0)}), (0.8, {'corps': (-8, -11, 0)}), (1.8, {'corps': (-8, -11, 0)})], 'position', bones=['corps'])
    P(a, [(0, {c: SC(1) for c in CRINIERE + ['queue_2']}), (0.5, {c: SC(1.2) for c in CRINIERE + ['queue_2']}),
          (1.4, {c: SC(0.3) for c in CRINIERE + ['queue_2']}), (1.8, {c: SC(0.15) for c in CRINIERE + ['queue_2']})], 'scale', bones=CRINIERE + ['queue_2'])
