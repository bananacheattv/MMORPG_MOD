# -*- coding: utf-8 -*-
"""Chacalos : chacal squelette de la famille des squelettes du desert. Squelette de canide maigre aux os blanchis, cage
thoracique ajouree ou palpite un coeur d'ame turquoise, crane allonge aux grandes oreilles, collier de bronze dore,
griffes incandescentes. Chasse en courant. Attaques : morsure rapide, bond-morsure (soulève le sable a l'atterrissage),
hurlement d'ame (onde circulaire qui affaiblit et ralentit)."""
import entity_kit as ek
from entity_kit import stamp
from style import (P_OS, P_AME, C, GLOW, OS, OS_FENDU, OS_SOMBRE, BRONZE, AME, CREUX, teeth, gold_band, soul_tip, vertebra)

KEY = 'chacalos'
TITLE = 'Chacalos'
CLS = 'Chacalos'
ENTITY_CLASS = 'ChacalosEntity'
VISIBLE_BOX = (1.0, 1.2, 0)
VIEW_SCALE = 7.0
SHEET_SCALE = 4.0
GIF_SCALE = 4.0
NOMS = ('Chacalos', 'Chacalos')
# son : (variantes, sous-titre fr, sous-titre en)
SONS = {
    'morsure': (2, 'Le Chacalos mord', 'Chacalos bites'),
    'grognement': (1, 'Le Chacalos gronde', 'Chacalos growls'),
    'bond': (1, 'Le Chacalos bondit', 'Chacalos leaps'),
    'atterrissage': (2, 'Le Chacalos retombe', 'Chacalos lands'),
    'hurlement': (1, "Le Chacalos hurle à l'âme", 'Chacalos howls'),
    'pas': (4, 'Des griffes grattent le sable', 'Claws scrape the sand'),
    'cri': (2, 'Le Chacalos glapit', 'Chacalos yelps'),
    'mort': (1, "L'âme du Chacalos s'éteint", 'Chacalos fades'),
    'ambiance': (2, 'Le Chacalos halète', 'Chacalos pants'),
}
FRAPPES = {'morsure': 0.35, 'bond': 1.0, 'hurlement': 1.0}

YEUX = stamp(['KK..KK', 'Kg..gK'], C, glow=GLOW, ay='t', dy=1)
NARINES = stamp(['K.K'], C, ay='t', dy=0)

LEGS = ['avd', 'avg', 'ard', 'arg']
CUISSES = [f'jambe_{k}' for k in LEGS]
TIBIAS = [f'tibia_{k}' for k in LEGS]
PATTES = [f'patte_{k}' for k in LEGS]
QUEUE = ['queue_1', 'queue_2', 'queue_3']
OREILLES = ['oreille_droite', 'oreille_gauche']


def build():
    m = ek.Model(KEY, TITLE)
    y = lambda v: v - 4          # le corps est abaisse de 4 px (pattes plus courtes, silhouette de canide)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, y(21), 0), 'racine')
    # colonne vertebrale (dessus), sternum (dessous), bassin
    for i in range(6):
        m.cube(co, f'vertebre_{i}', (-1.5, y(28), -14 + 4 * i), (3, 3, 3), OS, deco={'*': [vertebra]}, share='vertebre')
    m.cube(co, 'sternum', (-1, y(18), -13), (2, 2, 14), OS_SOMBRE)
    m.cube(co, 'bassin', (-4.5, y(22), 7), (9, 6, 7), OS_SOMBRE, deco={'up': [stamp(['K.K'], C)]})
    # cotes : arcs ajoures (cote, liaison a la colonne, liaison au sternum)
    for i in range(5):
        z = -12 + 4 * i
        h = 9 if i < 4 else 7
        for side, sx in (('d', 1), ('g', -1)):
            m.cube(co, f'cote_{i}_{side}', (5 * sx - 0.5, y(29 - h), z), (1, h, 2), OS, share=f'cote_{h}', mirror=sx < 0)
            m.cube(co, f'cote_{i}_{side}_haut', ((1.5 if sx > 0 else -5.5), y(28), z), (4, 1, 2), OS, share='cote_haut', mirror=sx < 0)
            m.cube(co, f'cote_{i}_{side}_bas', ((1 if sx > 0 else -5), y(19 + (9 - h)), z), (4, 1, 2), OS_SOMBRE, share='cote_bas', mirror=sx < 0)
    am = m.bone('ame', (0, y(24), -4), co)
    m.cube(am, 'ame_coeur', (-2.5, y(21.5), -7), (5, 5, 6), AME)
    # cou, collier, tete
    cou = m.bone('cou', (0, y(28), -13), co, rot=(-8, 0, 0))
    m.cube(cou, 'cou_vertebres', (-1.5, y(27), -20), (3, 3, 7), OS, deco={'*': [vertebra]})
    m.cube(cou, 'collier', (-3.5, y(25), -18), (7, 6, 3), BRONZE, deco={'sides': [gold_band]})
    te = m.bone('tete', (0, y(29), -20), cou, rot=(4, 0, 0))
    m.cube(te, 'crane', (-4, y(26), -29), (8, 8, 9), OS_FENDU, deco={'north': [YEUX]})
    m.cube(te, 'museau', (-2.5, y(26), -36), (5, 4, 7), OS, deco={'north': [NARINES], 'sides': [teeth]})
    m.cube(te, 'diademe', (-4.5, y(32), -29.5), (9, 2, 2), BRONZE, deco={'north': [stamp(['L'], C)]})
    for side, sx in (('droite', 1), ('gauche', -1)):
        b = m.bone(f'oreille_{side}', (2.5 * sx, y(33), -24), te, rot=(-10, 0, -12 * sx))
        m.cube(b, f'oreille_{side}_cube', (2.5 * sx - 1, y(33), -25), (2, 8, 2), OS, share='oreille', mirror=sx < 0)
        m.cube(b, f'oreille_{side}_pointe', (2.5 * sx - 0.5, y(41), -24.5), (1, 2, 1), AME, deco={'*': [soul_tip]}, share='oreille_pointe')
    ma = m.bone('machoire', (0, y(26), -28), te)
    m.cube(ma, 'machoire_cube', (-2, y(24), -35.5), (4, 2, 7), OS_SOMBRE, deco={'sides': [teeth], 'up': [stamp(['W.W.', '....', '.W.W'], C, ay='b')]})
    # queue (pointe d'ame), courbee vers le bas puis relevee
    q = m.bone('queue_1', (0, y(28), 13), co, rot=(-15, 0, 0))
    m.cube(q, 'queue_1_cube', (-1, y(27), 13), (2, 2, 4), OS, deco={'*': [vertebra]})
    q2 = m.bone('queue_2', (0, y(28), 17), q, rot=(20, 0, 0))
    m.cube(q2, 'queue_2_cube', (-1, y(27), 17), (2, 2, 4), OS, deco={'*': [vertebra]})
    q3 = m.bone('queue_3', (0, y(28), 21), q2, rot=(-30, 0, 0))
    m.cube(q3, 'queue_3_cube', (-0.5, y(27.5), 21), (1, 1, 4), OS_FENDU)
    m.cube(q3, 'queue_flamme', (-1, y(27), 25), (2, 2, 2), AME, deco={'*': [soul_tip]})
    # pattes : cuisse, tibia, patte griffue (avant sous le poitrail, arriere sous le bassin, jarret replie)
    for k in LEGS:
        sx = 1 if k.endswith('d') else -1
        front = k.startswith('av')
        z = -9 if front else 10
        x = 4.5 * sx
        j = m.bone(f'jambe_{k}', (x, 17, z), co, rot=(0, 0, 0) if front else (-14, 0, 0))
        m.cube(j, f'jambe_{k}_cube', (x - 1.5, 9, z - 1.5), (3, 8, 3), OS, share='cuisse', mirror=sx < 0)
        t = m.bone(f'tibia_{k}', (x, 9, z), j, rot=(0, 0, 0) if front else (26, 0, 0))
        m.cube(t, f'tibia_{k}_cube', (x - 1, 2, z - 1), (2, 7, 2), OS, share='tibia', mirror=sx < 0)
        if front:
            m.cube(t, f'tibia_{k}_bracelet', (x - 1.5, 6, z - 1.5), (3, 2, 3), BRONZE, share='bracelet')
        p = m.bone(f'patte_{k}', (x, 2, z), t, rot=(0, 0, 0) if front else (-12, 0, 0))
        m.cube(p, f'patte_{k}_cube', (x - 1.5, 0, z - 3), (3, 2, 5), OS_SOMBRE, share='patte', mirror=sx < 0)
        m.cube(p, f'patte_{k}_griffes', (x - 1.5, 0, z - 4), (3, 1, 1), AME, deco={'*': [soul_tip]}, share='griffes')
    return m


COLORS = {'racine': 0, 'corps': 1, 'ame': 5, 'cou': 3, 'tete': 2, 'machoire': 2, 'queue_1': 4}


def animations(m):
    P, M, SC = ek.key_poses, ek.M, ek.SC
    L = 'linear'
    jaw_open = {'machoire': (-28, 0, 0)}

    # --- repos (3 s) : respire, flaire, la queue bat doucement, une oreille tressaille
    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, {}), (0.75, {'tete': (6, 8, 0), 'cou': (3, 0, 0)}), (1.5, {'tete': (-4, 0, 0)}),
          (2.25, {'tete': (6, -8, 0), 'cou': (3, 0, 0)}), (3.0, {})], bones=['tete', 'cou'])
    P(a, [(0, {}), (1.5, {'corps': (0, 0.4, 0)}), (3.0, {})], 'position', bones=['corps'])
    ek.sway(a, QUEUE, 1.5, 8.0, axis=1, phase_step=0.15)
    P(a, [(0, {}), (1.9, {}), (2.0, {'oreille_droite': (-12, 0, -8)}), (2.15, {}), (3.0, {})], bones=OREILLES, interp=L)
    P(a, [(0, {'ame': SC(1.0)}), (0.5, {'ame': SC(1.15)}), (0.7, {'ame': SC(1.0)}), (1.5, {'ame': SC(1.0)}), (2.0, {'ame': SC(1.15)}),
          (2.2, {'ame': SC(1.0)}), (3.0, {'ame': SC(1.0)})], 'scale', bones=['ame'])

    # --- course (0,6 s, boucle) : galop rassemble, pattes en diagonale, dos qui ondule, tete tendue, queue a l'horizontale
    a = m.anim('course', 0.6, 'loop')

    def gait(ph):
        out = {}
        import math
        for k, off in (('avd', 0.0), ('arg', 0.0), ('avg', 0.5), ('ard', 0.5)):
            s = math.sin(2 * math.pi * (ph + off))
            c = math.cos(2 * math.pi * (ph + off))
            front = k.startswith('av')
            out[f'jambe_{k}'] = (34 * s if front else 30 * s, 0, 0)
            out[f'tibia_{k}'] = ((-28 * max(0.0, c) if front else 26 * max(0.0, c)), 0, 0)
            out[f'patte_{k}'] = ((-20 * s if front else -16 * s), 0, 0)
        return out
    frames = []
    for i in range(9):
        ph = i / 8
        import math
        fr = M(gait(ph), {'corps': (3 * math.sin(4 * math.pi * ph), 0, 0), 'tete': (-8 - 3 * math.sin(4 * math.pi * ph), 0, 0),
                          'cou': (-6, 0, 0), 'queue_1': (-8, 6 * math.sin(2 * math.pi * ph), 0), 'queue_2': (-2, 0, 0),
                          'oreille_droite': (-30, 0, -8), 'oreille_gauche': (-30, 0, 8)})
        frames.append((0.6 * ph, fr, 'catmullrom'))
    P(a, frames, bones=CUISSES + TIBIAS + PATTES + ['corps', 'tete', 'cou', 'queue_1', 'queue_2'] + OREILLES)
    P(a, [(0.6 * i / 8, {'corps': (0, 1.2 * abs(math.sin(2 * math.pi * i / 8)), 0)}, 'catmullrom') for i in range(9)], 'position', bones=['corps'])

    # --- morsure (0,8 s, frappe 0,35) : se ramasse, gueule grande ouverte, lance la tete et claque des machoires
    a = m.anim('morsure', 0.8, 'once')
    arme = M({'cou': (10, 0, 0), 'tete': (14, 0, 0), 'corps': (4, 0, 0)}, jaw_open, ek.legs((10, -10, 0), (10, -10, 0),
             names=('jambe_ard', 'tibia_ard', 'patte_ard', 'jambe_arg', 'tibia_arg', 'patte_arg')))
    lance = M({'cou': (-14, 0, 0), 'tete': (-10, 0, 0), 'corps': (-6, 0, 0), 'machoire': (-4, 0, 0)},
              ek.legs((22, -8, -10), (22, -8, -10), names=('jambe_avd', 'tibia_avd', 'patte_avd', 'jambe_avg', 'tibia_avg', 'patte_avg')))
    P(a, [(0, {}), (0.25, arme), (0.35, lance, L), (0.45, M(lance, {'tete': (6, 0, 6)}), L), (0.8, {})],
      bones=['cou', 'tete', 'corps', 'machoire'] + CUISSES + TIBIAS + PATTES)
    P(a, [(0, {}), (0.25, {'corps': (0, -1.5, 2)}), (0.35, {'corps': (0, 0, -4)}, L), (0.5, {'corps': (0, 0, -3)}), (0.8, {})],
      'position', bones=['corps'])

    # --- bond (1,6 s, frappe 1,0 = atterrissage) : s'aplatit (tremble), detente, vole pattes tendues, retombe gueule ouverte
    a = m.anim('bond', 1.6, 'once')
    crouch = M(ek.legs((-30, 50, -20), (-30, 50, -20), names=('jambe_avd', 'tibia_avd', 'patte_avd', 'jambe_avg', 'tibia_avg', 'patte_avg')),
               ek.legs((40, -60, 20), (40, -60, 20), names=('jambe_ard', 'tibia_ard', 'patte_ard', 'jambe_arg', 'tibia_arg', 'patte_arg')),
               {'tete': (6, 0, 0), 'cou': (-4, 0, 0), 'oreille_droite': (-40, 0, -6), 'oreille_gauche': (-40, 0, 6), 'queue_1': (10, 0, 0)})
    vol = M(ek.legs((-60, 10, -10), (-60, 10, -10), names=('jambe_avd', 'tibia_avd', 'patte_avd', 'jambe_avg', 'tibia_avg', 'patte_avg')),
            ek.legs((50, 0, 30), (50, 0, 30), names=('jambe_ard', 'tibia_ard', 'patte_ard', 'jambe_arg', 'tibia_arg', 'patte_arg')),
            {'corps': (-14, 0, 0), 'tete': (8, 0, 0), 'cou': (-4, 0, 0), 'machoire': (-30, 0, 0), 'oreille_droite': (-50, 0, -4),
             'oreille_gauche': (-50, 0, 4), 'queue_1': (-10, 0, 0)})
    terre = M(ek.legs((20, -20, 0), (20, -20, 0), names=('jambe_avd', 'tibia_avd', 'patte_avd', 'jambe_avg', 'tibia_avg', 'patte_avg')),
              ek.legs((-10, 30, -10), (-10, 30, -10), names=('jambe_ard', 'tibia_ard', 'patte_ard', 'jambe_arg', 'tibia_arg', 'patte_arg')),
              {'corps': (8, 0, 0), 'tete': (-16, 0, 0), 'cou': (-8, 0, 0), 'machoire': (0, 0, 0), 'queue_1': (-30, 0, 0)})
    vib = [(0.3 + 0.06 * k, M(crouch, {'corps': (0, 0, 1.5 if k % 2 else -1.5)}), L) for k in range(5)]
    P(a, [(0, {}), (0.28, crouch)] + vib + [(0.55, crouch), (0.62, vol, L), (0.95, M(vol, {'corps': (10, 0, 0)})), (1.02, terre, L),
          (1.15, M(terre, {'tete': (6, 0, 0)})), (1.6, {})],
      bones=CUISSES + TIBIAS + PATTES + ['corps', 'tete', 'cou', 'machoire', 'queue_1'] + OREILLES)
    P(a, [(0, {}), (0.28, {'corps': (0, -6, 2)}), (0.55, {'corps': (0, -6, 2)}), (0.62, {'corps': (0, 4, -4)}, L), (0.95, {'corps': (0, 2, -2)}),
          (1.02, {'corps': (0, -3, -3)}, L), (1.15, {'corps': (0, -1, -2)}), (1.6, {})], 'position', bones=['corps'])

    # --- hurlement (1,9 s, frappe 1,0) : s'assoit sur l'arriere-train, leve le museau au ciel, le coeur d'ame enfle puis
    #     eclate dans le hurlement (gueule grande ouverte, tout le corps vibre)
    a = m.anim('hurlement', 1.9, 'once')
    assis = M(ek.legs((60, -90, 30), (60, -90, 30), names=('jambe_ard', 'tibia_ard', 'patte_ard', 'jambe_arg', 'tibia_arg', 'patte_arg')),
              ek.legs((22, 0, -22), (22, 0, -22), names=('jambe_avd', 'tibia_avd', 'patte_avd', 'jambe_avg', 'tibia_avg', 'patte_avg')),
              {'corps': (-22, 0, 0), 'cou': (18, 0, 0), 'tete': (16, 0, 0), 'queue_1': (20, 0, 0), 'oreille_droite': (-30, 0, -6),
               'oreille_gauche': (-30, 0, 6)})
    cri = M(assis, {'cou': (34, 0, 0), 'tete': (30, 0, 0), 'machoire': (-38, 0, 0), 'oreille_droite': (-50, 0, -16), 'oreille_gauche': (-50, 0, 16)})
    vib = [(1.0 + 0.08 * k, M(cri, {'tete': (0, 0, 3 if k % 2 else -3), 'corps': (0, 0, 1 if k % 2 else -1)}), L) for k in range(7)]
    P(a, [(0, {}), (0.45, assis), (0.9, M(assis, {'cou': (24, 0, 0), 'tete': (20, 0, 0), 'machoire': (-10, 0, 0)})), (1.0, cri, L)] + vib +
      [(1.6, M(cri, {'machoire': (-12, 0, 0)})), (1.9, {})],
      bones=CUISSES + TIBIAS + PATTES + ['corps', 'cou', 'tete', 'machoire', 'queue_1'] + OREILLES)
    P(a, [(0, {}), (0.45, {'corps': (0, -3, 4)}), (1.6, {'corps': (0, -3, 4)}), (1.9, {})], 'position', bones=['corps'])
    P(a, [(0, {'ame': SC(1)}), (0.45, {'ame': SC(1.2)}), (0.95, {'ame': SC(1.55)}), (1.0, {'ame': SC(0.7)}, L), (1.3, {'ame': SC(1.1)}),
          (1.9, {'ame': SC(1)})], 'scale', bones=['ame'])

    # --- degats (0,45 s) : encaisse de cote, les os s'entrechoquent, oreilles plaquees
    a = m.anim('degats', 0.45, 'once')
    choc = {'corps': (6, 0, -8), 'tete': (14, 10, 6), 'cou': (6, 0, 0), 'machoire': (-14, 0, 0), 'oreille_droite': (-50, 0, -4),
            'oreille_gauche': (-50, 0, 4), 'queue_1': (10, 0, 0)}
    P(a, [(0, {}), (0.07, choc, L), (0.18, M(choc, {'tete': (-10, -16, -8), 'corps': (0, 0, 10)})), (0.45, {})],
      bones=['corps', 'tete', 'cou', 'machoire', 'queue_1'] + OREILLES)
    P(a, [(0, {'ame': SC(1)}), (0.07, {'ame': SC(0.7)}, L), (0.2, {'ame': SC(1.2)}), (0.45, {'ame': SC(1)})], 'scale', bones=['ame'])

    # --- mort (1,8 s, figee) : les pattes cedent, le corps s'effondre sur le flanc, la tete retombe, l'ame s'eteint
    a = m.anim('mort', 1.8, 'hold')
    cede = M(ek.legs((-20, 40, 0), (-20, 40, 0), names=('jambe_avd', 'tibia_avd', 'patte_avd', 'jambe_avg', 'tibia_avg', 'patte_avg')),
             ek.legs((30, -50, 0), (30, -50, 0), names=('jambe_ard', 'tibia_ard', 'patte_ard', 'jambe_arg', 'tibia_arg', 'patte_arg')),
             {'corps': (0, 0, 10), 'tete': (20, 0, 0), 'cou': (10, 0, 0), 'machoire': (-20, 0, 0)})
    flanc = M({'jambe_avd': (-50, 0, -20), 'jambe_ard': (60, 0, -20), 'jambe_avg': (-30, 0, 10), 'jambe_arg': (40, 0, 10),
               'tibia_avd': (30, 0, 0), 'tibia_ard': (-20, 0, 0), 'tibia_avg': (20, 0, 0), 'tibia_arg': (-30, 0, 0)},
              {'corps': (0, 0, 78), 'tete': (-10, 0, -30), 'cou': (6, 0, -10), 'machoire': (-26, 0, 0), 'queue_1': (10, 30, 0),
               'oreille_droite': (-10, 0, -30), 'oreille_gauche': (-10, 0, 30)})
    P(a, [(0, {}), (0.35, cede), (0.8, flanc), (0.95, M(flanc, {'tete': (8, 0, 0), 'corps': (0, 0, -6)})), (1.1, flanc), (1.8, flanc)],
      bones=CUISSES + TIBIAS + PATTES + ['corps', 'tete', 'cou', 'machoire', 'queue_1'] + OREILLES)
    P(a, [(0, {}), (0.35, {'corps': (0, -5, 0)}), (0.8, {'corps': (-8, -15, 0)}), (1.8, {'corps': (-8, -15, 0)})], 'position', bones=['corps'])
    P(a, [(0, {'ame': SC(1)}), (0.3, {'ame': SC(1.3)}), (1.2, {'ame': SC(0.35)}), (1.8, {'ame': SC(0.2)})], 'scale', bones=['ame'])


import math  # noqa: E402  (utilise par les cycles)
