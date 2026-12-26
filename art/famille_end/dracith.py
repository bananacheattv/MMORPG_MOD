# -*- coding: utf-8 -*-
"""Dracith : petit dragon du Neant, de la famille de l'End. Corps fuselé d'ecailles d'obsidienne constellees d'etoiles,
ventre de plaques de pierre de l'End, crete de cristaux de chorus le long du dos, cornes de chorus a pointe de neant,
yeux en fente magenta, gorge-sac qui s'illumine avant de cracher, grandes ailes de membrane violette aux veines de neant,
longue queue terminee par un cristal. Vole. Attaques : souffle du neant (jet conique court), boule du neant (projectile
lent qui eclate en nappe de neant au sol), ruee en vrille (traverse la cible en tournoyant)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import (C, GLOW, OBSI, OBSI_FENDUE, OBSI_SOMBRE, PIERRE, CHORUS, VIDE, MEMBRANE, P_VIDE, P_PIERRE,
                   eyes, void_tip, void_veins, scales, crystal)

KEY = 'dracith'
TITLE = 'Dracith'
CLS = 'Dracith'
ENTITY_CLASS = 'DracithEntity'
VISIBLE_BOX = (2.2, 1.2, 0)
VIEW_SCALE = 5.0
SHEET_SCALE = 3.0
GIF_SCALE = 3.0
NOMS = ('Dracith', 'Dracith')
SONS = {
    'battement': (4, "Des ailes de membrane battent", 'Membrane wings flap'),
    'cri': (2, 'Le Dracith glapit', 'Dracith shrieks'),
    'inspire': (1, 'Le Dracith inspire', 'Dracith inhales'),
    'souffle': (1, 'Le Dracith crache le néant', 'Dracith breathes void'),
    'boule': (1, 'Le Dracith crache une boule de néant', 'Dracith spits a void orb'),
    'eclat': (2, 'Une boule de néant éclate', 'A void orb bursts'),
    'nappe': (1, 'Le néant grésille au sol', 'Void sizzles on the ground'),
    'ruee': (1, 'Le Dracith fond en vrille', 'Dracith spirals in'),
    'morsure': (2, 'Le Dracith mord', 'Dracith bites'),
    'mort': (1, "Le Dracith s'écrase", 'Dracith crashes'),
    'ambiance': (2, 'Le Dracith gronde', 'Dracith rumbles'),
}
FRAPPES = {'souffle': 0.75, 'boule': 0.7, 'ruee': 0.6}

AILES = ['aile_d', 'aile_g', 'avant_aile_d', 'avant_aile_g', 'main_d', 'main_g']
PATTES = ['patte_avd', 'patte_avg', 'cuisse_d', 'cuisse_g', 'pied_d', 'pied_g']
COU = ['cou_1', 'cou_2', 'tete']
QUEUE = ['queue_1', 'queue_2', 'queue_3', 'queue_4']
NARINES = stamp(['a..a'], C, glow=GLOW, ay='t', dy=0)


def membrane(z0, z1, span, x0, seed=0):
    """Membrane plate : bord de fuite festonne entre les doigts (texels decoupes au-dela du feston), veines de neant."""
    def d(f):
        if f.side:
            return
        for j in range(f.h):
            for i in range(f.w):
                x, _, z = f.world(i, j)
                k = abs(x - x0) / max(1.0, span)
                edge = z1 - 3.2 * abs(math.sin(math.pi * k * 2.0 + seed)) - 2.0 * k
                if z > edge:
                    f.clear(i, j)
                elif (i + seed) % 5 == 2 and z > z0 + 1:
                    f.px(i, j, P_VIDE[2] if (j % 4) else P_VIDE[3], glow=True)
    return d


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 16, 0), 'racine')
    # tronc d'ecailles, ventre de plaques de pierre de l'End, crete de cristaux
    m.cube(co, 'tronc', (-4.5, 12, -9), (9, 8, 17), OBSI, deco={'sides': [scales], 'up': [scales]})
    m.cube(co, 'ventre', (-3.5, 10.5, -8), (7, 2, 15), PIERRE, deco={'*': [lambda f: [f.px(x, y, P_PIERRE[1]) for y in range(f.h) for x in range(f.w) if y % 3 == 0 and not f.side]]})
    m.cube(co, 'poitrail', (-4, 11.5, -10), (8, 7, 3), OBSI_FENDUE)
    for i, (z, h) in enumerate(((-7, 4), (-3, 5), (1, 4), (5, 3))):
        m.cube(co, f'crete_{i}', (-1, 20, z), (2, h, 2), CHORUS, deco={'sides': [crystal], 'up': [void_tip]}, share=f'crete_{h}')
    gl = m.bone('coeur', (0, 16, -2), co)
    m.cube(gl, 'coeur_neant', (-2, 13.5, -5), (4, 4, 5), VIDE)
    # cou en S, gorge-sac lumineuse, tete cornue
    c1 = m.bone('cou_1', (0, 17, -9), co, rot=(-25, 0, 0))
    m.cube(c1, 'cou_1_cube', (-2.5, 14.5, -15), (5, 5, 6), OBSI, deco={'sides': [scales]})
    m.cube(c1, 'cou_1_crete', (-0.5, 19.5, -14), (1, 2, 4), CHORUS, deco={'*': [void_tip]})
    go = m.bone('gorge', (0, 15, -13), c1)
    m.cube(go, 'gorge_sac', (-2, 13.5, -16), (4, 2, 6), VIDE)
    c2 = m.bone('cou_2', (0, 17, -15), c1, rot=(30, 0, 0))
    m.cube(c2, 'cou_2_cube', (-2, 15, -20), (4, 4, 6), OBSI, deco={'sides': [scales]})
    te = m.bone('tete', (0, 17, -20), c2, rot=(-6, 0, 0))
    m.cube(te, 'crane', (-3.5, 14.5, -27), (7, 6, 8), OBSI_FENDUE, deco={'north': [eyes(2, 3, 1)]})
    m.cube(te, 'museau', (-2.5, 14.5, -32), (5, 4, 5), OBSI, deco={'north': [NARINES], 'up': [scales]})
    m.cube(te, 'arcade', (-4, 19.5, -27.5), (8, 2, 3), OBSI_SOMBRE)
    for side, sx in (('d', 1), ('g', -1)):
        cb = m.bone(f'corne_{side}', (2.5 * sx, 20, -22), te, rot=(-40, 0, 18 * sx))
        m.cube(cb, f'corne_{side}_base', (2.5 * sx - 1, 20, -23), (2, 5, 2), CHORUS, deco={'sides': [crystal]}, share='corne_base', mirror=sx < 0)
        m.cube(cb, f'corne_{side}_pointe', (2.5 * sx - 0.5, 25, -22.5), (1, 3, 1), VIDE, deco={'*': [void_tip]}, share='corne_pointe')
        m.cube(te, f'joue_{side}', ((3 if sx > 0 else -5), 15, -25), (2, 3, 3), CHORUS, deco={'*': [crystal]}, share='joue', mirror=sx < 0)
    ma = m.bone('machoire', (0, 15, -26), te)
    m.cube(ma, 'machoire_cube', (-2, 13, -32), (4, 2, 6), OBSI_SOMBRE,
           deco={'up': [stamp(['W.W.', '....', '.W.W', '....', 'W.W.'], C, ay='b')], 'north': [stamp(['WWWW'], C, ay='t')]})
    m.cube(ma, 'machoire_langue', (-1, 14.6, -30), (2, 1, 4), VIDE)
    # queue : quatre segments, cristal de neant au bout
    parent, z = co, 8
    for i, (w, ln, r) in enumerate(((4, 6, 10), (3, 6, -8), (2, 6, -8), (2, 5, -6))):
        q = m.bone(f'queue_{i + 1}', (0, 16.5, z), parent, rot=(r, 0, 0))
        m.cube(q, f'queue_{i + 1}_cube', (-w / 2, 16.5 - w / 2, z), (w, w, ln), OBSI, deco={'up': [scales]} if w > 2 else None)
        if i < 3:
            m.cube(q, f'queue_{i + 1}_pic', (-0.5, 16.5 + w / 2, z + 1), (1, 2, 2), CHORUS, deco={'*': [void_tip]}, share='queue_pic')
        parent, z = q, z + ln
    m.cube(parent, 'queue_cristal', (-1.5, 15, z), (3, 3, 4), CHORUS, deco={'sides': [crystal]})
    m.cube(parent, 'queue_cristal_bout', (-1, 15.5, z + 4), (2, 2, 2), VIDE, deco={'*': [void_tip]})
    # ailes : humerus, avant-bras, doigts ; membranes festonnees aux veines de neant ; griffe du pouce
    for side, sx in (('d', 1), ('g', -1)):
        x0 = 4.5 * sx
        a = m.bone(f'aile_{side}', (x0, 19, -5), co, rot=(0, 0, 6 * sx))
        m.cube(a, f'humerus_{side}', ((x0 if sx > 0 else x0 - 10), 18, -6), (10, 2, 2), OBSI, share='humerus_d', mirror=sx < 0)
        m.cube(a, f'membrane1_{side}', ((x0 if sx > 0 else x0 - 10), 18.5, -4), (10, 1, 11), MEMBRANE,
               deco={'*': [membrane(-4, 7, 10, x0, 0.3)]}, share=None, mirror=sx < 0)
        x1 = x0 + 10 * sx
        b = m.bone(f'avant_aile_{side}', (x1, 19, -5), a, rot=(0, 0, -4 * sx))
        m.cube(b, f'avant_bras_{side}', ((x1 if sx > 0 else x1 - 10), 18, -6), (10, 2, 2), OBSI, share='avant_bras_d', mirror=sx < 0)
        m.cube(b, f'membrane2_{side}', ((x1 if sx > 0 else x1 - 10), 18.5, -4), (10, 1, 13), MEMBRANE,
               deco={'*': [membrane(-4, 9, 10, x1, 1.1)]}, share=None, mirror=sx < 0)
        m.cube(b, f'pouce_{side}', (x1 + (8 if sx > 0 else -9), 19.5, -7), (1, 2, 2), VIDE, deco={'*': [void_tip]}, share='pouce')
        x2 = x1 + 10 * sx
        h = m.bone(f'main_{side}', (x2, 19, -5), b, rot=(0, 0, 4 * sx))
        for k, ang in enumerate((10, 32, 56)):
            m.cube(h, f'doigt_{side}_{k}', (x2 - 1, 18.5, -5.5), (2, 1, 12 - 2 * k), OBSI_SOMBRE,
                   rot=(0, ang * sx, 0), origin=(x2, 19, -5), share=f'doigt_{k}')
            m.cube(h, f'griffe_{side}_{k}', (x2 - 0.5, 18.5, 6.5 - 2 * k), (1, 1, 2), VIDE, rot=(0, ang * sx, 0), origin=(x2, 19, -5),
                   share='griffe_doigt')
        m.cube(h, f'membrane3_{side}', ((x2 if sx > 0 else x2 - 9), 18.6, -4), (9, 1, 11), MEMBRANE,
               deco={'*': [membrane(-4, 7, 9, x2, 2.0)]}, share=None, mirror=sx < 0)
    # pattes avant repliees, pattes arriere puissantes, griffes de neant
    for side, sx in (('d', 1), ('g', -1)):
        pa = m.bone(f'patte_av{side}', (3 * sx, 12.5, -6), co, rot=(-40, 0, 0))
        m.cube(pa, f'patte_av{side}_cube', (3 * sx - 1, 7.5, -7), (2, 5, 2), OBSI, share='patte_av', mirror=sx < 0)
        m.cube(pa, f'patte_av{side}_griffes', (3 * sx - 1, 6.5, -7.5), (2, 1, 2), VIDE, deco={'*': [void_tip]}, share='griffe_av')
        cu = m.bone(f'cuisse_{side}', (3.5 * sx, 13, 5), co, rot=(-30, 0, 0))
        m.cube(cu, f'cuisse_{side}_cube', (3.5 * sx - 1.5, 8, 3.5), (3, 6, 4), OBSI, deco={'sides': [scales]}, share='cuisse', mirror=sx < 0)
        pi = m.bone(f'pied_{side}', (3.5 * sx, 8.5, 5), cu, rot=(50, 0, 0))
        m.cube(pi, f'pied_{side}_cube', (3.5 * sx - 1, 4, 4), (2, 5, 2), OBSI_SOMBRE, share='pied', mirror=sx < 0)
        m.cube(pi, f'pied_{side}_griffes', (3.5 * sx - 1.5, 3, 2.5), (3, 1, 3), VIDE, deco={'*': [void_tip]}, share='griffe_ar')
    return m


COLORS = {'racine': 0, 'corps': 1, 'coeur': 5, 'cou_1': 3, 'tete': 2, 'aile_d': 4, 'aile_g': 4, 'queue_1': 6}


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
    fold = 16 * max(0.0, math.sin(2 * math.pi * ph))
    return wings(mid + amp * c, fold, 0, 14 * (lag - c))


def tail_wave(ph, amp=10, axis=1):
    out = {}
    for i, b in enumerate(QUEUE):
        v = amp * math.sin(2 * math.pi * (ph - 0.12 * i))
        out[b] = (0, v, 0) if axis == 1 else (v, 0, 0)
    return out


def animations(m):
    P, M, SC = ek.key_poses, ek.M, ek.SC
    L = 'linear'
    WB = AILES + ['corps'] + COU + QUEUE + PATTES

    # --- repos (0,8 s) : vol stationnaire nerveux, battements rapides, queue qui ondule, gorge qui palpite
    a = m.anim('repos', 0.8, 'loop')
    frames = []
    for i in range(9):
        ph = i / 8
        frames.append((0.8 * ph, M(flap(ph, 40, 8), tail_wave(ph * 0.5, 8, 0), {'corps': (6, 0, 0), 'cou_1': (-4, 0, 0), 'cou_2': (4, 0, 0),
                       'tete': (4 * math.sin(2 * math.pi * ph), 6 * math.sin(math.pi * ph), 0), 'cuisse_d': (20, 0, 0), 'cuisse_g': (20, 0, 0),
                       'pied_d': (10, 0, 0), 'pied_g': (10, 0, 0)}), 'catmullrom'))
    P(a, frames, bones=WB)
    P(a, [(0.8 * i / 8, {'corps': (0, -1.4 * math.cos(2 * math.pi * (i / 8 - 0.25)), 0)}, 'catmullrom') for i in range(9)], 'position', bones=['corps'])
    P(a, [(0, {'gorge': SC(1)}), (0.4, {'gorge': SC(1.12)}), (0.8, {'gorge': SC(1)})], 'scale', bones=['gorge'])

    # --- vol (1,2 s) : vol rapide, ailes amples, corps tendu, la queue ondule en serpent, pattes repliees
    a = m.anim('vol', 1.2, 'loop')
    frames = []
    for i in range(13):
        ph = i / 12
        frames.append((1.2 * ph, M(flap(ph, 34, 0), tail_wave(ph, 12, 1), {'corps': (-8, 0, 4 * math.sin(2 * math.pi * ph)), 'cou_1': (10, 0, 0),
                       'cou_2': (-12, 0, 0), 'tete': (-4, 0, 0), 'cuisse_d': (40, 0, 0), 'cuisse_g': (40, 0, 0), 'pied_d': (40, 0, 0),
                       'pied_g': (40, 0, 0), 'patte_avd': (30, 0, 0), 'patte_avg': (30, 0, 0)}), 'catmullrom'))
    P(a, frames, bones=WB)
    P(a, [(1.2 * i / 8, {'corps': (0, 1.2 * math.sin(2 * math.pi * i / 8), 0)}, 'catmullrom') for i in range(9)], 'position', bones=['corps'])

    # --- souffle (1,7 s, frappe 0,75) : se cabre, gonfle la gorge (le neant monte), bat des ailes en arriere pour freiner,
    #     puis tend le cou et crache un jet de neant qui balaie de gauche a droite
    a = m.anim('souffle', 1.7, 'once')
    cabre = M(wings(40, 6, -20, 10), {'corps': (24, 0, 0), 'cou_1': (-30, 0, 0), 'cou_2': (-10, 0, 0), 'tete': (-14, 0, 0),
                                      'machoire': (-8, 0, 0), 'queue_1': (20, 0, 0), 'queue_2': (10, 0, 0)})
    jet = M(wings(10, 0, 10, -6), {'corps': (-4, 0, 0), 'cou_1': (16, 0, 0), 'cou_2': (8, 0, 0), 'tete': (6, 0, 0), 'machoire': (-42, 0, 0),
                                   'queue_1': (-8, 0, 0)})
    vib = [(0.32 + 0.06 * k, M(cabre, wings(0, 0, 0, 4 if k % 2 else -4), {'tete': (0, 0, 3 if k % 2 else -3)}), L) for k in range(6)]
    P(a, [(0, {}), (0.3, cabre)] + vib + [(0.68, cabre), (0.75, jet, L), (0.95, M(jet, {'cou_1': (0, -14, 0), 'tete': (0, -10, 0)})),
          (1.2, M(jet, {'cou_1': (0, 14, 0), 'tete': (0, 10, 0)})), (1.4, M(jet, {'machoire': (30, 0, 0)})), (1.7, {})],
      bones=WB + ['machoire'])
    P(a, [(0, {}), (0.3, {'corps': (0, 2, 2)}), (0.75, {'corps': (0, 0, -1)}, L), (1.7, {})], 'position', bones=['corps'])
    P(a, [(0, {'gorge': SC(1)}), (0.3, {'gorge': SC(1.3)}), (0.7, {'gorge': SC(1.7)}), (0.78, {'gorge': SC(0.9)}, L), (1.4, {'gorge': SC(0.8)}),
          (1.7, {'gorge': SC(1)})], 'scale', bones=['gorge'])
    P(a, [(0, {'coeur': SC(1)}), (0.7, {'coeur': SC(1.4)}), (0.78, {'coeur': SC(1)}, L), (1.7, {'coeur': SC(1)})], 'scale', bones=['coeur'])

    # --- boule (1,3 s, frappe 0,7) : recule la tete, la boule de neant se forme dans la gueule, coup de tete en avant
    a = m.anim('boule', 1.3, 'once')
    recul = M(wings(30, 10, -10, 0), {'corps': (10, 0, 0), 'cou_1': (-34, 0, 0), 'cou_2': (28, 0, 0), 'tete': (-24, 0, 0), 'machoire': (-30, 0, 0),
                                      'queue_1': (10, 0, 0)})
    crache = M(wings(-8, 0, 16, -10), {'corps': (-10, 0, 0), 'cou_1': (24, 0, 0), 'cou_2': (-6, 0, 0), 'tete': (16, 0, 0), 'machoire': (-36, 0, 0),
                                       'queue_1': (-14, 0, 0), 'queue_2': (-10, 0, 0)})
    P(a, [(0, {}), (0.35, recul), (0.62, M(recul, {'cou_1': (-6, 0, 0), 'tete': (-6, 0, 0)})), (0.7, crache, L), (0.85, M(crache, {'tete': (6, 0, 0)})),
          (1.3, {})], bones=WB + ['machoire'])
    P(a, [(0, {}), (0.35, {'corps': (0, 1, 2)}), (0.7, {'corps': (0, -1, -3)}, L), (1.3, {})], 'position', bones=['corps'])
    P(a, [(0, {'gorge': SC(1)}), (0.35, {'gorge': SC(1.5)}), (0.7, {'gorge': SC(0.8)}, L), (1.3, {'gorge': SC(1)})], 'scale', bones=['gorge'])

    # --- ruee (1,4 s, frappe 0,6) : replie les ailes, se met en vrille (tonneau complet) et fonce gueule ouverte, puis
    #     rouvre les ailes en freinant
    a = m.anim('ruee', 1.4, 'once')
    replie = M(wings(25, 60, -50, -20), {'corps': (-14, 0, 0), 'cou_1': (16, 0, 0), 'cou_2': (-14, 0, 0), 'tete': (-6, 0, 0), 'machoire': (-20, 0, 0),
                                         'cuisse_d': (60, 0, 0), 'cuisse_g': (60, 0, 0), 'patte_avd': (50, 0, 0), 'patte_avg': (50, 0, 0)})
    frames = [(0, {}), (0.25, M(wings(50, 10, -10), {'corps': (12, 0, 0), 'cou_1': (-16, 0, 0)})), (0.4, M(replie, {'corps': (0, 0, 0)}))]
    for k in range(5):
        t = 0.45 + 0.09 * k
        frames.append((t, M(replie, {'corps': (0, 0, -90 * (k + 1)), 'machoire': (-36, 0, 0)}), L))
    frames += [(0.95, M(wings(60, 0, 20, 20), {'corps': (20, 0, -360), 'cou_1': (-20, 0, 0), 'machoire': (-10, 0, 0)})),
               (1.15, M(flap(0.5, 40, 6), {'corps': (10, 0, -360)})), (1.4, {'corps': (0, 0, -360)})]
    P(a, frames, bones=WB + ['machoire'])
    P(a, [(0, {}), (0.25, {'corps': (0, 2, 2)}), (0.4, {'corps': (0, 0, 0)}), (0.6, {'corps': (0, -1, -6)}, L), (0.95, {'corps': (0, 1, -2)}),
          (1.4, {})], 'position', bones=['corps'])

    # --- degats (0,5 s) : encaisse, ailes desordonnees, cou rejete, glapit
    a = m.anim('degats', 0.5, 'once')
    choc = M(wings(34, 20, 0, -20), {'corps': (16, 0, -14), 'cou_1': (-22, 0, 0), 'tete': (22, 16, 0), 'machoire': (-26, 0, 0), 'queue_1': (20, 0, 0)})
    P(a, [(0, {}), (0.08, choc, L), (0.22, M(choc, wings(-30), {'corps': (0, 0, 26)})), (0.5, {})], bones=WB + ['machoire'])
    P(a, [(0, {'coeur': SC(1)}), (0.08, {'coeur': SC(0.7)}, L), (0.22, {'coeur': SC(1.2)}), (0.5, {'coeur': SC(1)})], 'scale', bones=['coeur'])

    # --- mort (1,8 s, figee) : ailes froissees, il vrille, s'ecrase sur le flanc, la queue retombe, le neant s'eteint
    a = m.anim('mort', 1.8, 'hold')
    chute = M(wings(60, 40, 10, -20), {'corps': (-20, 0, 40), 'cou_1': (20, 0, 0), 'tete': (20, 0, 24), 'machoire': (-34, 0, 0)})
    sol = M({'aile_d': (0, 14, -26), 'avant_aile_d': (0, -12, 6), 'main_d': (0, 22, 4), 'aile_g': (0, -6, -14), 'avant_aile_g': (0, 10, -6),
             'main_g': (0, -18, -2)},
            {'corps': (-6, 0, 84), 'cou_1': (24, 30, 0), 'cou_2': (-16, 10, 0), 'tete': (8, 0, -20), 'machoire': (-24, 0, 0),
             'queue_1': (0, 24, 0), 'queue_2': (0, 20, 0), 'queue_3': (0, 14, 0), 'cuisse_d': (-30, 0, 20), 'cuisse_g': (-20, 0, -10)})
    P(a, [(0, {}), (0.35, chute), (0.8, sol), (0.92, M(sol, {'corps': (0, 0, -8)})), (1.05, sol), (1.8, sol)], bones=WB + ['machoire'])
    P(a, [(0, {}), (0.35, {'corps': (0, 2, 0)}), (0.8, {'corps': (-4, -11, 0)}), (1.8, {'corps': (-4, -11, 0)})], 'position', bones=['corps'])
    P(a, [(0, {'coeur': SC(1)}), (0.3, {'coeur': SC(1.3)}), (1.2, {'coeur': SC(0.35)}), (1.8, {'coeur': SC(0.2)})], 'scale', bones=['coeur'])
    P(a, [(0, {'gorge': SC(1)}), (1.0, {'gorge': SC(0.5)}), (1.8, {'gorge': SC(0.4)})], 'scale', bones=['gorge'])
