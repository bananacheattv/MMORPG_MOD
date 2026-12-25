# -*- coding: utf-8 -*-
"""Scorpios : scorpion squelette de la famille des squelettes du desert. Carapace d'os fendue, cage ventrale ajouree ou
bat un coeur d'ame, huit pattes effilees, deux grandes pinces d'os aux doigts incandescents, queue de vertebres recourbee
au-dessus du dos, glande a venin d'ame (vert turquoise) et aiguillon. Attaques : coup de pinces (saisit et ralentit),
coup de dard (empoisonne), crachat de venin (flaque toxique au sol), tourbillon (pivote sur lui-meme, la queue balaie tout
autour)."""
import math

import entity_kit as ek
from entity_kit import pal, Mat, stamp
from style import (P_OS, C, GLOW, OS, OS_FENDU, OS_SOMBRE, BRONZE, AME, gold_band, soul_tip, vertebra)

KEY = 'scorpios'
TITLE = 'Scorpios'
CLS = 'Scorpios'
ENTITY_CLASS = 'ScorpiosEntity'
VISIBLE_BOX = (1.4, 1.0, 0)
VIEW_SCALE = 6.0
SHEET_SCALE = 3.5
GIF_SCALE = 3.5
NOMS = ('Scorpios', 'Scorpios')
SONS = {
    'pinces': (2, 'Le Scorpios claque des pinces', 'Scorpios snaps its claws'),
    'dard': (1, 'Le Scorpios frappe du dard', 'Scorpios stings'),
    'charge': (1, 'Le venin du Scorpios bouillonne', 'Scorpios venom gurgles'),
    'crachat': (1, 'Le Scorpios crache du venin', 'Scorpios spits venom'),
    'flaque': (1, 'Le venin grésille', 'Venom sizzles'),
    'tourbillon': (1, 'Le Scorpios tournoie', 'Scorpios spins'),
    'pas': (4, 'Des pattes d\'os cliquettent', 'Bone legs click'),
    'cri': (2, 'Le Scorpios siffle', 'Scorpios hisses'),
    'mort': (1, 'Le Scorpios se recroqueville', 'Scorpios curls up'),
    'ambiance': (2, 'Le Scorpios cliquette', 'Scorpios clicks'),
}
FRAPPES = {'pinces': 0.4, 'dard': 0.65, 'venin': 0.8, 'tourbillon': 0.75}

P_VENIN = pal('#0c331c', '#185f30', '#2f9a48', '#62d06a', '#b4f59a', '#eafed8')
VENIN = Mat(P_VENIN, level=0.6, noise=0.45, scale=1.5, grad=0.3, glow=True)

YEUX = stamp(['K.KK.K', 'g.gg.g'], C, glow=GLOW, ay='t', dy=1)

SIDES = ('d', 'g')
PATTES = [f'{s}{i}' for s in SIDES for i in range(1, 5)]
FEMURS = [f'femur_{k}' for k in PATTES]
TIBIAS = [f'tibia_{k}' for k in PATTES]
QUEUE = ['queue_1', 'queue_2', 'queue_3', 'queue_4', 'queue_5']
BRAS = ['bras_d', 'bras_g', 'avant_bras_d', 'avant_bras_g', 'pince_d', 'pince_g', 'doigt_d', 'doigt_g']
LEG_Z = (-11, -6, -1, 4)
LEG_YAW = (32, 12, -10, -30)
LEG_LIFT = 38


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 10, 0), 'racine')
    # cephalothorax : carapace d'os fendue, yeux d'ame sur le front, cheliceres
    m.cube(co, 'carapace', (-7, 9, -15), (14, 6, 11), OS_FENDU, deco={'north': [YEUX], 'up': [stamp(['K..K', '.KK.'], C)]})
    m.cube(co, 'front', (-5, 9.5, -17), (10, 4, 2), OS, deco={'north': [stamp(['W.W.W.W.W.'], C, ay='b')]})
    ch = m.bone('cheliceres', (0, 10.5, -17), co)
    m.cube(ch, 'chelicere_d', (0.5, 9, -20), (3, 3, 3), OS_SOMBRE, share='chelicere')
    m.cube(ch, 'chelicere_g', (-3.5, 9, -20), (3, 3, 3), OS_SOMBRE, share='chelicere', mirror=True)
    # mesosome : plaques dorsales (tergites) sur une cage ajouree, coeur d'ame visible entre les cotes
    for i in range(6):
        w = 15 - i
        m.cube(co, f'tergite_{i}', (-w / 2, 13, -4 + 3 * i), (w, 2, 3), OS if i % 2 else OS_FENDU, deco={'*': [vertebra]})
        for side, sx in (('d', 1), ('g', -1)):
            x = sx * (w / 2 - 1)
            m.cube(co, f'cote_{i}_{side}', (x - 0.5, 8.5, -3.5 + 3 * i), (1, 5, 2), OS_SOMBRE, share='cote_scorp', mirror=sx < 0)
    m.cube(co, 'sternum', (-1.5, 8, -4), (3, 2, 17), OS_SOMBRE)
    m.cube(co, 'collier', (-7.5, 12.5, -5.5), (15, 3, 2), BRONZE, deco={'sides': [gold_band]})
    am = m.bone('ame', (0, 11, 3), co)
    m.cube(am, 'ame_coeur', (-3, 9, -1), (6, 4, 9), AME)
    # pinces : bras, avant-bras, main d'os a doigt fixe (exterieur) et doigt mobile (interieur)
    for side, sx in (('d', 1), ('g', -1)):
        x0 = 6 * sx
        b = m.bone(f'bras_{side}', (x0, 11.5, -13), co, rot=(0, -38 * sx, 0))
        m.cube(b, f'bras_{side}_cube', (x0 - 1.5, 10, -21), (3, 3, 8), OS, deco={'*': [vertebra]}, share='bras_scorp', mirror=sx < 0)
        ab = m.bone(f'avant_bras_{side}', (x0, 11.5, -21), b, rot=(0, 62 * sx, 0))
        m.cube(ab, f'avant_bras_{side}_cube', (x0 - 2, 9.5, -27), (4, 4, 6), OS, share='avant_bras_scorp', mirror=sx < 0)
        m.cube(ab, f'avant_bras_{side}_bague', (x0 - 2.5, 9, -24.5), (5, 5, 2), BRONZE, deco={'sides': [gold_band]}, share='bague_scorp')
        p = m.bone(f'pince_{side}', (x0, 11.5, -27), ab)
        m.cube(p, f'paume_{side}', (x0 - 3, 9, -34), (6, 5, 7), OS_FENDU, share='paume_scorp', mirror=sx < 0)
        xf = x0 + 0.5 * sx - (0 if sx > 0 else 3)
        m.cube(p, f'doigt_fixe_{side}', (xf, 9.5, -40), (3, 3, 6), OS, share='doigt_fixe', mirror=sx < 0)
        m.cube(p, f'griffe_fixe_{side}', (xf + 0.5, 10, -42), (2, 2, 2), AME, deco={'*': [soul_tip]}, share='griffe_scorp')
        xm = x0 - 1.5 * sx
        d = m.bone(f'doigt_{side}', (xm, 11, -34), p)
        m.cube(d, f'doigt_{side}_cube', (xm - 1, 9.5, -39), (2, 3, 5), OS_SOMBRE, share='doigt_mobile', mirror=sx < 0)
        m.cube(d, f'griffe_{side}', (xm - 0.5, 10, -41), (1, 2, 2), AME, deco={'*': [soul_tip]}, share='griffe_mobile')
    # pattes : femur leve vers l'exterieur, tibia qui redescend au sol, pointe d'ame
    for side, sx in (('d', 1), ('g', -1)):
        for i, (z, yaw) in enumerate(zip(LEG_Z, LEG_YAW)):
            k = f'{side}{i + 1}'
            x0 = 6 * sx
            f = m.bone(f'femur_{k}', (x0, 10, z), co, rot=(0, yaw * sx, LEG_LIFT * sx))
            m.cube(f, f'femur_{k}_cube', ((x0 if sx > 0 else x0 - 8), 9, z - 1), (8, 2, 2), OS, share='femur_scorp', mirror=sx < 0)
            xk = x0 + 8 * sx
            t = m.bone(f'tibia_{k}', (xk, 10, z), f, rot=(0, 0, -(LEG_LIFT - 18) * sx))
            m.cube(t, f'tibia_{k}_cube', (xk - 1, -3, z - 1), (2, 13, 2), OS_SOMBRE, share='tibia_scorp', mirror=sx < 0)
            m.cube(t, f'tibia_{k}_pointe', (xk - 0.5, -5, z - 0.5), (1, 2, 1), AME, deco={'*': [soul_tip]}, share='pointe_scorp')
    # queue : cinq vertebres recourbees au-dessus du dos, glande a venin d'ame et aiguillon
    parent = co
    widths = (5, 5, 4, 4, 3)
    rests = (-52, -32, -30, -28, -24)
    for i in range(5):
        z = 11 + 5 * i
        w = widths[i]
        q = m.bone(f'queue_{i + 1}', (0, 13, z), parent, rot=(rests[i], 0, 0))
        m.cube(q, f'queue_{i + 1}_cube', (-w / 2, 11.5, z), (w, 3, 5), OS_FENDU if i % 2 else OS, deco={'*': [vertebra]})
        m.cube(q, f'queue_{i + 1}_epine', (-0.5, 14.5, z + 1.5), (1, 2, 2), OS_SOMBRE, share='epine_queue')
        parent = q
    da = m.bone('dard', (0, 13, 36), parent, rot=(-18, 0, 0))
    m.cube(da, 'glande', (-2.5, 10.5, 36), (5, 5, 6), VENIN)
    m.cube(da, 'glande_bague', (-3, 10, 36), (6, 6, 1), BRONZE, deco={'sides': [gold_band]})
    ai = m.bone('aiguillon', (0, 11.5, 42), da, rot=(40, 0, 0))
    m.cube(ai, 'aiguillon_cube', (-1, 10.5, 42), (2, 2, 4), OS, deco={'*': [soul_tip]})
    m.cube(ai, 'aiguillon_pointe', (-0.5, 11, 46), (1, 1, 2), VENIN)
    return m


COLORS = {'racine': 0, 'corps': 1, 'ame': 5, 'queue_1': 4, 'dard': 3, 'bras_d': 2, 'bras_g': 2}


def leg_pose(k, swing=0.0, lift=0.0):
    """Pas d'une patte : swing > 0 = vers l'avant (degres), lift > 0 = femur leve (degres)."""
    sx = 1 if k[0] == 'd' else -1
    return {f'femur_{k}': (0, swing * sx, lift * sx), f'tibia_{k}': (0, 0, -lift * 0.6 * sx)}


def curl(k, swing):
    """Patte repliee sous le corps (mort) : femur releve, tibia ramene vers le ventre."""
    sx = 1 if k[0] == 'd' else -1
    return {f'femur_{k}': (0, swing * sx, 14 * sx), f'tibia_{k}': (0, 0, -62 * sx)}


def animations(m):
    P, M, SC = ek.key_poses, ek.M, ek.SC
    L = 'linear'
    LEGS = FEMURS + TIBIAS

    def claws(open_=0.0, raise_=0.0, spread=0.0, reach=0.0):
        """Pinces : open_ ouvre les doigts, raise_ leve les mains, spread ecarte les coudes, reach tend les bras."""
        out = {}
        for s, sx in (('d', 1), ('g', -1)):
            out[f'doigt_{s}'] = (0, open_ * sx, 0)
            out[f'bras_{s}'] = (raise_, (-spread + reach * 0.5) * sx, 0)
            out[f'avant_bras_{s}'] = (raise_ * 0.4, (-reach) * sx, 0)
            out[f'pince_{s}'] = (-raise_ * 0.5, 0, 0)
        return out

    def tail(dx, last=0.0, sting=0.0):
        out = {q: (dx, 0, 0) for q in QUEUE}
        out['dard'] = (last, 0, 0)
        out['aiguillon'] = (sting, 0, 0)
        return out

    # --- repos (3 s) : respire, pinces qui s'entrouvrent, queue qui ondule, cheliceres qui grignotent
    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, {}), (1.5, {'corps': (0, 0.5, 0)}), (3.0, {})], 'position', bones=['corps'])
    P(a, [(0, claws()), (0.9, claws(18, 6)), (1.3, claws(0, 4)), (2.2, claws(10, 2)), (2.5, claws()), (3.0, claws())], bones=BRAS)
    ek.sway(a, QUEUE, 3.0, 4.0, axis=0, phase_step=0.2)
    P(a, [(0, {}), (0.5, {'cheliceres': (8, 0, 0)}), (0.7, {}), (0.9, {'cheliceres': (8, 0, 0)}), (1.1, {}), (3.0, {})], bones=['cheliceres'], interp=L)
    P(a, [(0, {'ame': SC(1.0)}), (0.5, {'ame': SC(1.12)}), (0.7, {'ame': SC(1.0)}), (2.0, {'ame': SC(1.0)}), (2.5, {'ame': SC(1.12)}),
          (2.7, {'ame': SC(1.0)}), (3.0, {'ame': SC(1.0)})], 'scale', bones=['ame'])

    # --- marche (0,8 s) : pas en tetrapode (d1 g2 d3 g4 / g1 d2 g3 d4), corps qui roule, queue qui balance
    a = m.anim('marche', 0.8, 'loop')
    grp = {'d1': 0.0, 'g2': 0.0, 'd3': 0.0, 'g4': 0.0, 'g1': 0.5, 'd2': 0.5, 'g3': 0.5, 'd4': 0.5}
    frames = []
    for i in range(9):
        ph = i / 8
        fr = {}
        for k, off in grp.items():
            s = math.sin(2 * math.pi * (ph + off))
            c = math.cos(2 * math.pi * (ph + off))
            fr = M(fr, leg_pose(k, 14 * s, 14 * max(0.0, c)))
        fr = M(fr, {'corps': (0, 0, 2.5 * math.sin(4 * math.pi * ph))}, tail(4 * math.sin(2 * math.pi * ph)), claws(4, 4))
        frames.append((0.8 * ph, fr, 'catmullrom'))
    P(a, frames, bones=LEGS + ['corps'] + QUEUE + ['dard', 'aiguillon'] + BRAS)

    # --- pinces (0,8 s, frappe 0,4) : arme les pinces grandes ouvertes, les projette et les referme d'un coup sec
    a = m.anim('pinces', 0.8, 'once')
    arme = M(claws(40, 16, 34, -14), {'corps': (6, 0, 0)}, tail(-6))
    frappe = M(claws(-4, 4, -14, 44), {'corps': (-4, 0, 0)}, tail(4))
    P(a, [(0, {}), (0.28, arme), (0.4, frappe, L), (0.5, M(frappe, claws(4))), (0.8, {})], bones=BRAS + ['corps'] + QUEUE + ['dard', 'aiguillon'])
    P(a, [(0, {}), (0.28, {'corps': (0, 0.5, 2)}), (0.4, {'corps': (0, 0, -3)}, L), (0.55, {'corps': (0, 0, -2)}), (0.8, {})], 'position', bones=['corps'])

    # --- dard (1,2 s, frappe 0,65) : se cabre, la queue se deroule en arriere en tremblant, puis fouette par-dessus la tete
    a = m.anim('dard', 1.2, 'once')
    cabre = M({'corps': (10, 0, 0)}, tail(14, 10, -10), claws(20, 10, 14), leg_pose('d1', 0, 14), leg_pose('g1', 0, 14))
    fouet = M({'corps': (-10, 0, 0)}, tail(-14, -40, -30), claws(10, -4, 18))
    vib = [(0.4 + 0.05 * k, M(cabre, {'queue_1': ((3 if k % 2 else -3), 0, 0)}), L) for k in range(4)]
    P(a, [(0, {}), (0.35, cabre)] + vib + [(0.58, cabre), (0.65, fouet, L), (0.8, M(fouet, tail(4, 10, 10))), (1.2, {})],
      bones=['corps'] + QUEUE + ['dard', 'aiguillon'] + BRAS + LEGS)
    P(a, [(0, {}), (0.35, {'corps': (0, 1.5, 2)}), (0.58, {'corps': (0, 1.5, 2)}), (0.65, {'corps': (0, -1, -3)}, L), (0.9, {'corps': (0, -0.5, -2)}),
          (1.2, {})], 'position', bones=['corps'])

    # --- venin (1,4 s, frappe 0,8) : dresse la queue, la glande enfle et palpite, crache d'un coup de queue vers l'avant
    a = m.anim('venin', 1.4, 'once')
    dresse = M(tail(10, 16, 0), {'corps': (6, 0, 0)}, claws(26, 18, 18))
    crache = M(tail(-6, -26, -10), {'corps': (-6, 0, 0)}, claws(10, 6, 14))
    P(a, [(0, {}), (0.4, dresse), (0.7, M(dresse, tail(3, 6, 4))), (0.8, crache, L), (0.95, M(crache, tail(3, 8))), (1.4, {})],
      bones=['corps'] + QUEUE + ['dard', 'aiguillon'] + BRAS)
    P(a, [(0, {'dard': SC(1)}), (0.4, {'dard': SC(1.1)}), (0.5, {'dard': SC(1.25)}), (0.58, {'dard': SC(1.12)}), (0.66, {'dard': SC(1.35)}),
          (0.74, {'dard': SC(1.4)}), (0.8, {'dard': SC(0.85)}, L), (1.0, {'dard': SC(1.0)}), (1.4, {'dard': SC(1)})], 'scale', bones=['dard'])
    P(a, [(0, {}), (0.4, {'corps': (0, 1, 1)}), (0.75, {'corps': (0, 1, 1.5)}), (0.8, {'corps': (0, 0, -1.5)}, L), (1.4, {})], 'position', bones=['corps'])

    # --- tourbillon (1,5 s, frappe 0,75) : s'ancre, deroule la queue a l'horizontale et pivote d'un tour complet
    a = m.anim('tourbillon', 1.5, 'once')
    ancre = M(tail(20, 30, 10), claws(30, -6, 34), *[leg_pose(k, 0, 10) for k in PATTES])
    spin = []
    for i, t in enumerate((0.45, 0.58, 0.71, 0.84, 0.97)):
        spin.append((t, M(ancre, tail(4, 6, 6), claws(4, 2, 6), {'corps': (0, -90 * i, 0)}), L))
    P(a, [(0, {}), (0.35, M(ancre, {'corps': (0, 18, 0)}))] + spin + [(1.1, M(ancre, {'corps': (0, -360, 0)})), (1.5, {'corps': (0, -360, 0)})],
      bones=['corps'] + QUEUE + ['dard', 'aiguillon'] + BRAS + LEGS)
    P(a, [(0, {}), (0.35, {'corps': (0, -2, 0)}), (0.97, {'corps': (0, -1.5, 0)}), (1.2, {'corps': (0, 0, 0)}), (1.5, {})], 'position', bones=['corps'])

    # --- degats (0,45 s) : encaisse, pinces repliees, queue qui tressaute
    a = m.anim('degats', 0.45, 'once')
    choc = M({'corps': (8, 0, -8)}, tail(10, 14), claws(-6, 14, -10))
    P(a, [(0, {}), (0.07, choc, L), (0.2, M(choc, {'corps': (-4, 0, 10)}, tail(-6))), (0.45, {})], bones=['corps'] + QUEUE + ['dard', 'aiguillon'] + BRAS)
    P(a, [(0, {'ame': SC(1)}), (0.07, {'ame': SC(0.7)}, L), (0.2, {'ame': SC(1.2)}), (0.45, {'ame': SC(1)})], 'scale', bones=['ame'])

    # --- mort (1,8 s, figee) : les pattes se replient sous lui, la queue s'abat au sol, les pinces retombent, l'ame s'eteint
    a = m.anim('mort', 1.8, 'hold')
    cede = M(tail(10, 10), claws(20, 10, 10), *[leg_pose(k, 0, 8) for k in PATTES])
    sol = M(tail(36, 20, 10), claws(30, -10, 30, 10), {'corps': (0, 0, 6)}, *[curl(k, (-1) ** i * 8) for i, k in enumerate(PATTES)])
    P(a, [(0, {}), (0.4, cede), (0.9, sol), (1.0, M(sol, tail(-4), {'corps': (2, 0, 4)})), (1.15, sol), (1.8, sol)],
      bones=['corps'] + QUEUE + ['dard', 'aiguillon'] + BRAS + LEGS)
    P(a, [(0, {}), (0.4, {'corps': (0, -2, 0)}), (0.9, {'corps': (0, -6, 0)}), (1.8, {'corps': (0, -6, 0)})], 'position', bones=['corps'])
    P(a, [(0, {'ame': SC(1)}), (0.3, {'ame': SC(1.3)}), (1.2, {'ame': SC(0.35)}), (1.8, {'ame': SC(0.2)})], 'scale', bones=['ame'])
