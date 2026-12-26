# -*- coding: utf-8 -*-
"""Serpyre : serpent de feu de la famille de feu. Long corps d'ecailles de basalte aux joints de magma, ventre de magma
sombre, crete dorsale de braises, cou dresse en cobra sous un capuchon de flammes qui s'ouvre quand il attaque, tete
plate aux yeux de magma, crochets incandescents, langue de flamme, queue en pointe d'obsidienne. Rampe en ondulant.
Attaques : morsure (detente du cou, portee moyenne), souffle de flammes (cone devant lui pendant une seconde), fouir
(plonge dans le sol, file sous terre et jaillit sous sa cible en gerbe de feu)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import (C, GLOW, BASALTE, BASALTE_SOMBRE, MAGMA, MAGMA_SOMBRE, FLAMME, OBSI, LAITON, eyes, ember_tip, ember_edge, scales,
                   flame_grad, brass_band)

KEY = 'serpyre'
TITLE = 'Serpyre'
CLS = 'Serpyre'
ENTITY_CLASS = 'SerpyreEntity'
VISIBLE_BOX = (1.0, 1.1, 0)
VIEW_SCALE = 4.2
SHEET_SCALE = 2.6
GIF_SCALE = 2.6
NOMS = ('Serpyre', 'Pyresnake')
SONS = {
    'sifflement': (2, 'Le Serpyre siffle', 'Pyresnake hisses'),
    'capuchon': (1, 'Un capuchon de flammes se déploie', 'A flame hood flares'),
    'morsure': (2, 'Le Serpyre mord', 'Pyresnake bites'),
    'souffle': (1, 'Le Serpyre crache des flammes', 'Pyresnake breathes fire'),
    'fouir': (1, 'Le Serpyre plonge sous terre', 'Pyresnake burrows'),
    'grondement': (1, 'Le sol gronde', 'The ground rumbles'),
    'jaillir': (1, 'Le Serpyre jaillit du sol', 'Pyresnake bursts out'),
    'rampe': (4, 'Des écailles glissent', 'Scales slither'),
    'cri': (2, 'Le Serpyre crisse de douleur', 'Pyresnake shrieks'),
    'mort': (1, "Le Serpyre s'éteint", 'Pyresnake burns out'),
    'ambiance': (2, 'Le Serpyre gronde doucement', 'Pyresnake rumbles'),
}
FRAPPES = {'morsure': 0.55, 'souffle': 0.6, 'fouir': 2.1}

N = 7                       # anneaux du corps couche (derriere le cou)
SEG = 8
COU = ['cou_1', 'cou_2', 'cou_3']
SEGS = [f'anneau_{k}' for k in range(1, N + 1)]
QUEUE = ['queue_1', 'queue_2']
CAPUCHON = ['capuchon_d', 'capuchon_g']

YEUX = stamp(['KyK'], C, glow=GLOW, ay='t', dy=1)
JOINT = stamp(['oyo'], C, glow=GLOW, ay='c')


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 4, 0), 'racine')
    # cou dresse en cobra (vers l'avant, -z) : trois anneaux qui montent, capuchon de flammes sur le dernier
    parent, z, y = co, 0.0, 4.0
    raise_ = (46, 38, -26)
    for i, name in enumerate(COU):
        b = m.bone(name, (0, y, z), parent, rot=(raise_[i], 0, 0))
        w = 9 - i
        m.cube(b, f'{name}_ecailles', (-w / 2, y - 3.5, z - SEG), (w, 7, SEG), BASALTE, deco={'sides': [scales(3)], 'up': [scales(2)]})
        m.cube(b, f'{name}_gorge', (-w / 2 + 1, y - 4, z - SEG + 1), (w - 2, 1, SEG - 2), MAGMA_SOMBRE)
        m.cube(b, f'{name}_crete', (-1, y + 3.5, z - SEG + 2), (2, 2, 4), FLAMME, deco={'*': [ember_tip]})
        parent, z = name, z - SEG
    for side, sx in (('d', 1), ('g', -1)):
        h = m.bone(f'capuchon_{side}', (3 * sx, y, z + SEG / 2), 'cou_3', rot=(0, 0, -18 * sx))
        m.cube(h, f'capuchon_{side}_voile', ((3 if sx > 0 else -11), y - 3, z + 1), (8, 9, 1), MAGMA, deco={'*': [flame_grad]}, mirror=sx < 0)
        m.cube(h, f'capuchon_{side}_bord', ((10 if sx > 0 else -11), y - 2, z + 1.5), (1, 8, 1), FLAMME, deco={'*': [ember_tip]}, mirror=sx < 0)
    te = m.bone('tete', (0, y, z), 'cou_3', rot=(-56, 0, 0))
    m.cube(te, 'crane', (-4.5, y - 3, z - 8), (9, 5, 8), BASALTE, deco={'east': [YEUX], 'west': [YEUX], 'up': [scales(2)]})
    m.cube(te, 'museau', (-3, y - 2.5, z - 11), (6, 3, 3), BASALTE_SOMBRE)
    m.cube(te, 'cornes', (-4, y + 2, z - 3), (8, 2, 2), OBSI, deco={'*': [ember_tip]})
    m.cube(te, 'bandeau', (-5, y - 1, z - 6), (10, 1, 2), LAITON, deco={'sides': [brass_band]})
    ma = m.bone('machoire', (0, y - 3, z - 1), te)
    m.cube(ma, 'machoire_cube', (-4, y - 5, z - 10), (8, 2, 9), BASALTE_SOMBRE, deco={'up': [stamp(['.oyyo.', 'oyWWyo', '.oyyo.'], C, glow=GLOW, ay='c')]})
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'crochet_{side}', (2 * sx - 0.5, y - 4.5, z - 10), (1, 2, 1), MAGMA, deco={'*': [ember_tip]}, share='crochet_s')
    la = m.bone('langue', (0, y - 3.5, z - 10), ma)
    m.cube(la, 'langue_flamme', (-0.5, y - 3.5, z - 15), (1, 1, 5), FLAMME, deco={'*': [ember_tip]})
    # corps couche (vers l'arriere, +z) : anneaux d'ecailles aux joints de magma, crete de braises
    parent, z = co, 0.0
    for k in range(N):
        b = m.bone(SEGS[k], (0, 4, z), parent)
        w = 10 - (k * 4) // N
        m.cube(b, f'{SEGS[k]}_ecailles', (-w / 2, 0.5, z), (w, 7, SEG), BASALTE, deco={'sides': [scales(3)], 'up': [scales(2)]})
        m.cube(b, f'{SEGS[k]}_joint', (-w / 2 - 0.5, 1, z), (w + 1, 6, 1), MAGMA_SOMBRE, deco={'*': [JOINT]})
        m.cube(b, f'{SEGS[k]}_ventre', (-w / 2 + 1, 0, z + 1), (w - 2, 1, SEG - 2), MAGMA_SOMBRE)
        if k % 2 == 0:
            m.cube(b, f'{SEGS[k]}_crete', (-1, 7.5, z + 2), (2, 2, 4), FLAMME, deco={'*': [ember_tip]})
        parent, z = SEGS[k], z + SEG
    q1 = m.bone('queue_1', (0, 4, z), parent)
    m.cube(q1, 'queue_1_cube', (-2.5, 1, z), (5, 5, 7), BASALTE_SOMBRE, deco={'sides': [scales(2)]})
    q2 = m.bone('queue_2', (0, 3.5, z + 7), q1)
    m.cube(q2, 'queue_2_pointe', (-1, 2, z + 7), (2, 3, 7), OBSI, deco={'*': [ember_edge]})
    m.cube(q2, 'queue_2_dard', (-0.5, 2.5, z + 14), (1, 2, 2), MAGMA, deco={'*': [ember_tip]})
    return m


COLORS = {'racine': 0, 'corps': 1, 'tete': 2, 'cou_1': 3, 'capuchon_d': 5, 'capuchon_g': 5}


def body_wave(a, T, amp, phase=0.13, samples=8, extra=None, tail_amp=1.4):
    """Ondulation laterale qui court du cou vers la queue (chaque anneau suit le precedent avec un retard)."""
    chain = SEGS + QUEUE
    for k, name in enumerate(chain):
        keys = []
        for s in range(samples + 1):
            t = T * s / samples
            ph = 2 * math.pi * (t / T - k * phase)
            g = amp * (1.0 + (tail_amp - 1.0) * k / len(chain))
            ex = extra.get(name, (0, 0, 0)) if extra else (0, 0, 0)
            keys.append((round(t, 4), ex[0], ex[1] + g * math.sin(ph) * (1.6 if k == 0 else 1.0), ex[2]))
        a.key(name, 'rotation', keys)


def animations(m):
    P, M, SC = ek.key_poses, ek.M, ek.SC
    L = 'linear'
    HEAD = COU + ['tete', 'machoire', 'langue'] + CAPUCHON

    # --- repos (2,8 s) : cou dresse qui oscille comme un cobra, langue qui sort deux fois, corps qui ondule doucement
    a = m.anim('repos', 2.8, 'loop')
    body_wave(a, 2.8, 4, phase=0.1)
    frames = []
    for i in range(9):
        t = 2.8 * i / 8
        ph = 2 * math.pi * i / 8
        frames.append((t, {'cou_1': (2 * math.sin(ph), 6 * math.sin(ph), 0), 'cou_2': (0, -4 * math.sin(ph + 0.6), 0),
                           'cou_3': (-2 * math.sin(ph), -3 * math.sin(ph + 1.2), 0), 'tete': (0, 4 * math.sin(ph + 1.8), 0)}, 'catmullrom'))
    P(a, frames, bones=COU + ['tete'])
    P(a, [(0, {}), (0.7, {}), (0.8, {'langue': (0, 0, 0)}), (1.6, {})], bones=['langue'])
    P(a, [(0, {'langue': SC(0.2)}), (0.7, {'langue': SC(0.2)}), (0.8, {'langue': SC(1)}), (0.95, {'langue': SC(0.3)}), (1.05, {'langue': SC(1)}),
          (1.2, {'langue': SC(0.2)}), (2.8, {'langue': SC(0.2)})], 'scale', bones=['langue'])

    # --- ramper (1,0 s) : grande ondulation, cou un peu abaisse et tendu, tete stable
    a = m.anim('ramper', 1.0, 'loop')
    body_wave(a, 1.0, 16, phase=0.14)
    P(a, [(0, {'cou_1': (-14, 10, 0), 'cou_2': (-8, -6, 0), 'cou_3': (6, -4, 0), 'tete': (14, 0, 0)}),
          (0.5, {'cou_1': (-14, -10, 0), 'cou_2': (-8, 6, 0), 'cou_3': (6, 4, 0), 'tete': (14, 0, 0)}),
          (1.0, {'cou_1': (-14, 10, 0), 'cou_2': (-8, -6, 0), 'cou_3': (6, -4, 0), 'tete': (14, 0, 0)})], bones=COU + ['tete'])

    # --- morsure (1,1 s, frappe 0,55) : recule le cou en S (capuchon ouvert, gueule beante), puis detente : le cou se
    #     projette a l'horizontale, machoire qui claque
    a = m.anim('morsure', 1.1, 'once')
    arme = {'cou_1': (14, 0, 0), 'cou_2': (22, 0, 0), 'cou_3': (-30, 0, 0), 'tete': (-10, 0, 0), 'machoire': (40, 0, 0),
            'capuchon_d': (0, 0, -30), 'capuchon_g': (0, 0, 30)}
    detente = {'cou_1': (-30, 0, 0), 'cou_2': (-28, 0, 0), 'cou_3': (22, 0, 0), 'tete': (34, 0, 0), 'machoire': (36, 0, 0),
               'capuchon_d': (0, 0, -20), 'capuchon_g': (0, 0, 20)}
    claque = M(detente, {'machoire': (-36, 0, 0)})
    vib = [(0.3 + 0.05 * k, M(arme, {'tete': (-10, 3 if k % 2 else -3, 0)}), L) for k in range(4)]
    P(a, [(0, {}), (0.28, arme)] + vib + [(0.5, arme), (0.55, detente, L), (0.62, claque, L), (0.8, M(claque, {'cou_1': (-10, 0, 0)})), (1.1, {})],
      bones=HEAD)
    P(a, [(0, {}), (0.28, {'corps': (0, 0, 3)}), (0.55, {'corps': (0, 0, -6)}, L), (0.8, {'corps': (0, 0, -4)}), (1.1, {})], 'position', bones=['corps'])
    body_wave(a, 1.1, 3, phase=0.1)

    # --- souffle (1,8 s, frappe 0,6 = debut) : se dresse tres haut, capuchon grand ouvert, gorge qui rougeoie, puis crache
    #     un jet de flammes (0,6-1,6 s) en balayant un peu de gauche a droite
    a = m.anim('souffle', 1.8, 'once')
    dresse = {'cou_1': (16, 0, 0), 'cou_2': (8, 0, 0), 'cou_3': (-4, 0, 0), 'tete': (-24, 0, 0), 'machoire': (10, 0, 0),
              'capuchon_d': (0, 0, -38), 'capuchon_g': (0, 0, 38)}
    jet = {'cou_1': (4, 0, 0), 'cou_2': (-6, 0, 0), 'cou_3': (6, 0, 0), 'tete': (14, 0, 0), 'machoire': (48, 0, 0),
           'capuchon_d': (0, 0, -40), 'capuchon_g': (0, 0, 40)}
    frames = [(0, {}), (0.45, dresse), (0.6, jet, L)]
    for k, t in enumerate((0.85, 1.1, 1.35)):
        frames.append((t, M(jet, {'cou_1': (0, 10 if k % 2 == 0 else -10, 0), 'tete': (0, -6 if k % 2 == 0 else 6, 0)})))
    frames += [(1.6, jet), (1.8, {})]
    P(a, frames, bones=HEAD)
    P(a, [(0, {'cou_3': SC(1)}), (0.45, {'cou_3': (1.15, 1.15, 1)}), (0.6, {'cou_3': SC(1)}, L), (1.8, {'cou_3': SC(1)})], 'scale', bones=['cou_3'])
    body_wave(a, 1.8, 3, phase=0.1)

    # --- fouir (2,8 s, frappe 2,1 = surgissement) : se dresse, plonge tete la premiere (0,3-0,9), reste sous terre, puis
    #     jaillit a la verticale (2,1 s), capuchon ouvert, et retombe en se lovant
    a = m.anim('fouir', 2.8, 'once')
    plonge = {'cou_1': (-60, 0, 0), 'cou_2': (-20, 0, 0), 'cou_3': (10, 0, 0), 'tete': (30, 0, 0)}
    plonge.update({s: (2, 0, 0) for s in SEGS})
    cache = {s: (0, 0, 0) for s in SEGS}
    cache.update({'cou_1': (-60, 0, 0)})
    jaillit = {'cou_1': (52, 0, 0), 'cou_2': (10, 0, 0), 'cou_3': (6, 0, 0), 'tete': (-40, 0, 0), 'machoire': (44, 0, 0),
               'capuchon_d': (0, 0, -40), 'capuchon_g': (0, 0, 40)}
    jaillit.update({s: (0, 0, 0) for s in SEGS})
    jaillit.update({'anneau_1': (60, 0, 0)})
    retombe = {'cou_1': (-6, 0, 0), 'tete': (8, 0, 0), 'machoire': (10, 0, 0)}
    P(a, [(0, {}), (0.3, {'cou_1': (14, 0, 0), 'tete': (-20, 0, 0)}), (0.9, plonge), (1.0, cache), (2.05, cache), (2.1, jaillit, L),
          (2.35, jaillit), (2.55, retombe, L), (2.8, {})], bones=HEAD + SEGS)
    P(a, [(0, {}), (0.3, {'corps': (0, 1, 0)}), (0.9, {'corps': (0, -22, -8)}), (1.0, {'corps': (0, -60, 0)}), (2.05, {'corps': (0, -60, 0)}),
          (2.1, {'corps': (0, 6, 0)}, L), (2.2, {'corps': (0, 24, 0)}), (2.35, {'corps': (0, 22, 0)}), (2.55, {'corps': (0, 0, 0)}, L), (2.8, {})],
      'position', bones=['corps'])

    # --- degats (0,5 s) : le cou se rejette en arriere, capuchon qui tressaille
    a = m.anim('degats', 0.5, 'once')
    choc = {'cou_1': (16, 0, 0), 'cou_2': (14, 12, 0), 'cou_3': (-12, 0, 0), 'tete': (-24, 10, 0), 'machoire': (24, 0, 0),
            'capuchon_d': (0, 0, -24), 'capuchon_g': (0, 0, 24)}
    choc.update({s: (0, 8 if i % 2 else -8, 0) for i, s in enumerate(SEGS)})
    P(a, [(0, {}), (0.07, choc, L), (0.22, M(choc, {'tete': (16, 0, 0)})), (0.5, {})], bones=HEAD + SEGS)

    # --- mort (2,0 s, figee) : se tord, le cou s'effondre au sol, le corps se love en spirale, la tete retombe sur le cote
    a = m.anim('mort', 2.0, 'hold')
    tord = {s: (0, 16 if i % 2 else -16, 0) for i, s in enumerate(SEGS)}
    tord.update({'cou_1': (10, 20, 0), 'tete': (-20, 0, 20), 'machoire': (30, 0, 0)})
    spirale = {s: (0, 28 + i * 3, 0) for i, s in enumerate(SEGS + QUEUE)}
    spirale.update({'cou_1': (-38, -30, 0), 'cou_2': (-30, -10, 0), 'cou_3': (20, 0, 0), 'tete': (40, 0, 60), 'machoire': (20, 0, 0),
                    'langue': (0, 0, 0), 'capuchon_d': (0, 0, 20), 'capuchon_g': (0, 0, -20)})
    P(a, [(0, {}), (0.2, tord), (0.4, M(tord, {s: (0, -24 if i % 2 else 24, 0) for i, s in enumerate(SEGS)})), (1.2, spirale),
          (1.35, M(spirale, {'tete': (-8, 0, 0)})), (1.5, spirale), (2.0, spirale)], bones=HEAD + SEGS + QUEUE)
