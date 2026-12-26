# -*- coding: utf-8 -*-
"""Hermigel : hermine des neiges geante de la famille des glaces (creature originale). Corps long et souple a la fourrure
blanche, petite tete ronde aux yeux de givre, oreilles rondes, courtes pattes aux griffes de givre, rangee de petits
cristaux le long de l'echine et longue queue terminee par une grappe de cristaux de glace lumineux (a la place du bout noir
des hermines). Attaques : morsure eclair (courte portee), embuscade (plonge dans la neige, file sous la surface et surgit
sous la cible en la projetant en l'air, moyenne et longue portee), vrille (bondit en tournoyant comme une foreuse a travers
la cible, entaillant tout sur son passage, moyenne portee)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import (C, GLOW, FOURRURE, FOURRURE_DOS, FOURRURE_SOMBRE, PEAU, GLACE, GIVRE,
                   eyes, fur, fringe, frost_top, crystal, frost_tip)

KEY = 'hermigel'
TITLE = 'Hermigel'
CLS = 'Hermigel'
ENTITY_CLASS = 'HermigelEntity'
VISIBLE_BOX = (0.9, 0.8, 0)
VIEW_SCALE = 7.0
SHEET_SCALE = 4.5
GIF_SCALE = 4.5
NOMS = ('Hermigel', 'Hermigel')
SONS = {
    'morsure': (2, "L'Hermigel mord", 'Hermigel bites'),
    'plonge': (1, "L'Hermigel plonge dans la neige", 'Hermigel dives into the snow'),
    'creuse': (1, "Quelque chose file sous la neige", 'Something burrows under the snow'),
    'surgit': (1, "L'Hermigel surgit de la neige", 'Hermigel bursts out of the snow'),
    'vrille': (1, "L'Hermigel tournoie", 'Hermigel spins'),
    'entaille': (2, "L'Hermigel entaille", 'Hermigel slashes'),
    'feulement': (1, "L'Hermigel feule", 'Hermigel hisses'),
    'pas': (4, 'De petites pattes trottinent dans la neige', 'Small paws patter in the snow'),
    'cri': (2, "L'Hermigel glapit", 'Hermigel yelps'),
    'mort': (1, "L'Hermigel s'effondre", 'Hermigel collapses'),
    'ambiance': (2, "L'Hermigel couine", 'Hermigel squeaks'),
}
FRAPPES = {'morsure': 0.3, 'embuscade': 1.9, 'vrille': 0.45}

TRUFFE = stamp(['kk'], C, ay='t', dy=0)
CROCS = stamp(['I..I'], C, ay='t', dy=0)

LEGS = ['avd', 'avg', 'ard', 'arg']
JAMBES = [f'jambe_{k}' for k in LEGS]
PATTES = [f'patte_{k}' for k in LEGS]
QUEUE = ['queue', 'queue2', 'queue_bout']
OREILLES = ['oreille_droite', 'oreille_gauche']


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 12, 0), 'racine')
    m.cube(co, 'tronc', (-4.5, 7, -12), (9, 9, 24), FOURRURE, deco={'sides': [fur(), fringe(2)], 'up': [frost_top]})
    m.cube(co, 'poitrail', (-4, 6.5, -13), (8, 8, 5), FOURRURE, deco={'sides': [fringe(2)]})
    m.cube(co, 'echine', (-2, 15.5, -9), (4, 1, 18), FOURRURE_DOS, deco={'up': [frost_top]})
    cr = m.bone('cristaux', (0, 16, 0), co)
    for i, (z, h, rz) in enumerate(((-7, 3, 10), (-3, 4, -8), (1, 4, 12), (5, 3, -10))):
        m.cube(cr, f'cristal_{i}', (-1, 16, z), (2, h, 2), GLACE, deco={'*': [crystal]}, rot=(-20, 0, rz), origin=(0, 16, z + 1))
    # queue : deux segments souples, grappe de cristaux au bout
    q = m.bone('queue', (0, 13, 12), co, rot=(-6, 0, 0))
    m.cube(q, 'queue_cube', (-2, 11, 11), (4, 4, 9), FOURRURE, deco={'sides': [fur()]})
    q2 = m.bone('queue2', (0, 13, 19.5), q, rot=(6, 0, 0))
    m.cube(q2, 'queue2_cube', (-1.5, 11.5, 19), (3, 3, 7), FOURRURE, deco={'sides': [fur()]})
    qb = m.bone('queue_bout', (0, 13, 25.5), q2)
    m.cube(qb, 'queue_bout_cube', (-2, 11, 25), (4, 4, 4), GLACE, deco={'*': [crystal]})
    for i, (x, y, z, rx, rz) in enumerate(((-0.5, 14, 27, 30, 20), (-0.5, 12, 28, -20, -25), (-1, 13, 28.5, 10, 0))):
        m.cube(qb, f'queue_eclat_{i}', (x, y, z), (1, 1, 3), GIVRE, deco={'*': [frost_tip]}, rot=(rx, 0, rz), origin=(0, 13, 27))
    # cou, tete ronde, museau court
    cou = m.bone('cou', (0, 13, -12), co, rot=(-26, 0, 0))
    m.cube(cou, 'cou_cube', (-3, 9, -18), (6, 7, 7), FOURRURE, deco={'sides': [fur()]})
    te = m.bone('tete', (0, 15, -17), cou, rot=(26, 0, 0))
    m.cube(te, 'crane', (-3.5, 12, -23), (7, 6, 7), FOURRURE, deco={'north': [eyes(1, 3, 2)], 'up': [frost_top]})
    m.cube(te, 'museau', (-2, 12, -26), (4, 3, 3), FOURRURE, deco={'north': [TRUFFE]})
    ma = m.bone('machoire', (0, 12.5, -23), te)
    m.cube(ma, 'machoire_cube', (-1.5, 11, -25.5), (3, 1, 3), FOURRURE_SOMBRE)
    m.cube(ma, 'crocs', (-1.5, 12, -25.6), (3, 1, 1), GLACE, deco={'north': [CROCS]})
    for side, sx in (('droite', 1), ('gauche', -1)):
        b = m.bone(f'oreille_{side}', (2.5 * sx, 18, -19), te)
        m.cube(b, f'oreille_{side}_cube', (2.5 * sx - 1, 18, -19.5), (2, 2, 1), FOURRURE, share='oreille', mirror=sx < 0)
    # pattes courtes (avant fines, arriere plus fortes), griffes de givre
    for k in LEGS:
        sx = 1 if k.endswith('d') else -1
        front = k.startswith('av')
        z = -8 if front else 8
        x = 3 * sx
        j = m.bone(f'jambe_{k}', (x, 9, z), co)
        if front:
            m.cube(j, f'jambe_{k}_cube', (x - 1.5, 2, z - 1.5), (3, 7, 3), FOURRURE, deco={'sides': [fur()]}, share='jambe_av', mirror=sx < 0)
        else:
            m.cube(j, f'jambe_{k}_cube', (x - 2, 2, z - 2.5), (4, 8, 5), FOURRURE, deco={'sides': [fur()]}, share='jambe_ar', mirror=sx < 0)
        p = m.bone(f'patte_{k}', (x, 2, z), j)
        m.cube(p, f'patte_{k}_cube', (x - 2, 0, z - 3), (4, 2, 4), FOURRURE_SOMBRE, share='patte')
        m.cube(p, f'patte_{k}_griffes', (x - 1.5, 0, z - 3.5), (3, 1, 1), GIVRE, deco={'*': [frost_tip]}, share='griffes')
    return m


COLORS = {'racine': 0, 'corps': 1, 'cristaux': 5, 'cou': 3, 'tete': 2, 'machoire': 2, 'queue': 4, 'queue2': 4, 'queue_bout': 5}


def animations(m):
    P, M, SC = ek.key_poses, ek.M, ek.SC
    L = 'linear'
    TOUT = JAMBES + PATTES + ['corps', 'cou', 'tete', 'machoire'] + QUEUE + OREILLES
    jb = lambda av, ar, pav=0, par=0: {'jambe_avd': (av, 0, 0), 'jambe_avg': (av, 0, 0), 'jambe_ard': (ar, 0, 0), 'jambe_arg': (ar, 0, 0),
                                        'patte_avd': (pav, 0, 0), 'patte_avg': (pav, 0, 0), 'patte_ard': (par, 0, 0), 'patte_arg': (par, 0, 0)}

    # --- repos (3 s) : se dresse en sentinelle sur ses pattes arriere, regarde a gauche et a droite, la queue ondule
    a = m.anim('repos', 3.0, 'loop')
    debout = M({'corps': (62, 0, 0), 'cou': (-30, 0, 0), 'tete': (-30, 0, 0), 'queue': (-50, 0, 0), 'queue2': (30, 0, 0)},
               jb(-40, -60, 20, 50))
    P(a, [(0, {}), (0.6, {}), (0.85, debout), (1.3, M(debout, {'tete': (0, 35, 0)})), (1.8, M(debout, {'tete': (0, -35, 0)})),
          (2.2, debout), (2.5, {}), (3.0, {})], bones=TOUT)
    P(a, [(0, {}), (0.6, {}), (0.85, {'corps': (0, 2, 4)}), (2.2, {'corps': (0, 2, 4)}), (2.5, {}), (3.0, {})], 'position', bones=['corps'])
    P(a, [(0, {}), (0.3, {'queue': (0, 14, 0), 'queue2': (0, 20, 0)}), (0.6, {})], bones=['queue', 'queue2'])

    # --- course (0,5 s, boucle) : bonds de mustelide, pattes avant puis arriere groupees, dos qui se voute et s'etire
    a = m.anim('course', 0.5, 'loop')
    frames = []
    for i in range(9):
        ph = i / 8
        s, c = math.sin(2 * math.pi * ph), math.cos(2 * math.pi * ph)
        fr = M(jb(40 * s, -40 * s, -20 * s, 20 * s),
               {'corps': (10 * c, 0, 0), 'cou': (-6 * c, 0, 0), 'tete': (-4 * c, 0, 0), 'queue': (-10 - 12 * c, 0, 0), 'queue2': (8 * c, 0, 0)})
        frames.append((0.5 * ph, fr, 'catmullrom'))
    P(a, frames, bones=TOUT)
    P(a, [(0.5 * i / 8, {'corps': (0, 2.5 * max(0.0, math.sin(2 * math.pi * i / 8)), 0)}, 'catmullrom') for i in range(9)], 'position', bones=['corps'])

    # --- morsure (0,6 s, frappe 0,3) : se ramasse, gueule ouverte, se detend comme un ressort et claque des machoires
    a = m.anim('morsure', 0.6, 'once')
    ramasse = M({'corps': (-6, 0, 0), 'cou': (20, 0, 0), 'tete': (10, 0, 0), 'machoire': (40, 0, 0), 'oreille_droite': (40, 0, 0),
                 'oreille_gauche': (40, 0, 0), 'queue': (20, 0, 0)}, jb(-30, 30, 10, -10))
    detente = M({'corps': (8, 0, 0), 'cou': (-30, 0, 0), 'tete': (-10, 0, 0), 'machoire': (0, 0, 0), 'queue': (-30, 0, 0)}, jb(60, -50, -20, 20))
    P(a, [(0, {}), (0.18, ramasse), (0.3, detente, L), (0.38, M(detente, {'tete': (8, 10, 0)})), (0.6, {})], bones=TOUT)
    P(a, [(0, {}), (0.18, {'corps': (0, -1, 4)}), (0.3, {'corps': (0, 1, -7)}, L), (0.38, {'corps': (0, 0, -6)}), (0.6, {})], 'position', bones=['corps'])

    # --- embuscade (2,4 s, frappe 1,9) : plonge tete la premiere dans la neige (0 -> 0,55), file sous la surface (cache),
    #     puis surgit a la verticale, gueule ouverte, et retombe
    a = m.anim('embuscade', 2.4, 'once')
    plonge = M({'corps': (-70, 0, 0), 'cou': (-20, 0, 0), 'tete': (-10, 0, 0), 'queue': (40, 0, 0), 'queue2': (20, 0, 0)}, jb(80, -60, 0, 30))
    surgit = M({'corps': (75, 0, 0), 'cou': (-20, 0, 0), 'tete': (-20, 0, 0), 'machoire': (45, 0, 0), 'queue': (-40, 0, 0), 'queue2': (-20, 0, 0),
                'oreille_droite': (40, 0, 0), 'oreille_gauche': (40, 0, 0)}, jb(-60, -40, 0, 20))
    P(a, [(0, {}), (0.25, M(plonge, {'corps': (40, 0, 0)})), (0.55, plonge, L), (1.85, plonge), (1.9, surgit, L), (2.15, M(surgit, {'corps': (-30, 0, 0)})),
          (2.4, {})], bones=TOUT)
    P(a, [(0, {}), (0.25, {'corps': (0, 4, -4)}), (0.55, {'corps': (0, -34, -8)}, L), (1.85, {'corps': (0, -34, 0)}), (1.9, {'corps': (0, 4, 0)}, L),
          (2.05, {'corps': (0, 14, 0)}), (2.3, {'corps': (0, 0, 0)}, L), (2.4, {})], 'position', bones=['corps'])
    P(a, [(0, {'cristaux': SC(1)}), (1.8, {'cristaux': SC(1)}), (1.9, {'cristaux': SC(1.4)}, L), (2.4, {'cristaux': SC(1)})], 'scale', bones=['cristaux'])

    # --- vrille (1,4 s, frappe 0,45) : se ramasse en vibrant, bondit corps tendu en tournant deux fois sur lui-meme (0,45 -> 0,95),
    #     retombe en derapant
    a = m.anim('vrille', 1.4, 'once')
    ramasse = M({'corps': (-8, 0, 0), 'cou': (14, 0, 0), 'tete': (6, 0, 0), 'machoire': (20, 0, 0), 'queue': (30, 0, 0)}, jb(-40, 40, 10, -20))
    tendu = M({'corps': (0, 0, 0), 'cou': (10, 0, 0), 'tete': (10, 0, 0), 'machoire': (30, 0, 0), 'queue': (-6, 0, 0), 'queue2': (0, 0, 0),
               'oreille_droite': (60, 0, 0), 'oreille_gauche': (60, 0, 0)}, jb(-80, 80, -10, 20))
    vib = [(0.2 + 0.05 * k, M(ramasse, {'corps': (0, 0, 3 if k % 2 else -3)}), L) for k in range(5)]
    spin = [(0.45 + 0.0625 * k, M(tendu, {'corps': (0, 0, 90 * k)}), L) for k in range(9)]
    P(a, [(0, {})] + vib + spin + [(1.05, M(ramasse, {'corps': (0, 20, 0)})), (1.4, {})], bones=TOUT)
    P(a, [(0, {}), (0.2, {'corps': (0, -2, 2)}), (0.45, {'corps': (0, 4, 0)}, L), (0.95, {'corps': (0, 4, 0)}), (1.05, {'corps': (0, -1, 0)}, L),
          (1.4, {})], 'position', bones=['corps'])

    # --- degats (0,4 s) : sursaute, se tord, oreilles plaquees
    a = m.anim('degats', 0.4, 'once')
    choc = M({'corps': (10, 18, -10), 'cou': (10, -20, 0), 'tete': (6, -14, 10), 'machoire': (30, 0, 0), 'queue': (30, 20, 0),
              'oreille_droite': (50, 0, 0), 'oreille_gauche': (50, 0, 0)})
    P(a, [(0, {}), (0.06, choc, L), (0.18, M(choc, {'corps': (-6, -26, 14)})), (0.4, {})], bones=['corps', 'cou', 'tete', 'machoire', 'queue'] + OREILLES)
    P(a, [(0, {}), (0.06, {'corps': (0, 3, 2)}, L), (0.4, {})], 'position', bones=['corps'])

    # --- mort (1,8 s, figee) : bondit de douleur, retombe sur le dos, pattes repliees, la queue retombe
    a = m.anim('mort', 1.8, 'hold')
    saut = M({'corps': (20, 0, 30), 'cou': (10, 0, 0), 'tete': (10, 0, 0), 'machoire': (40, 0, 0)}, jb(-40, 40))
    dos = M({'corps': (0, 0, 170), 'cou': (20, 0, 0), 'tete': (30, 0, 20), 'machoire': (20, 0, 0), 'queue': (10, 30, 0), 'queue2': (0, 20, 0)},
            jb(60, -60, 40, -40))
    P(a, [(0, {}), (0.25, saut), (0.7, dos, L), (0.85, M(dos, {'corps': (0, 0, -10)})), (1.0, dos), (1.8, dos)], bones=TOUT)
    P(a, [(0, {}), (0.25, {'corps': (0, 6, 0)}), (0.7, {'corps': (0, 4, 0)}, L), (1.8, {'corps': (0, 4, 0)})], 'position', bones=['corps'])
    P(a, [(0, {'cristaux': SC(1)}), (0.8, {'cristaux': SC(1.2)}), (1.8, {'cristaux': SC(1.25)})], 'scale', bones=['cristaux'])
