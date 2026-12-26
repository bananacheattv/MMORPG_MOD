# -*- coding: utf-8 -*-
"""Corbrase : corbeau de braise de la famille de feu, chasse en bande. Plumage noir de suie aux liseres de braise, poitrail
fendu ou rougeoie un coeur de charbon, bec d'obsidienne cercle de laiton, yeux de magma, remiges et queue dont les pointes
brulent, serres incandescentes. Vole. Attaques : pique (fond sur sa proie bec en avant), plumes de braise (eventail de trois
plumes enflammees), comete (s'embrase tout entier et traverse sa cible en ligne droite, laissant une trainee de feu au sol)."""
import math

import entity_kit as ek
from entity_kit import stamp
from entity_kit import Mat
from style import (C, GLOW, PLUME, OBSI, LAITON, MAGMA, MAGMA_SOMBRE, FLAMME, BASALTE_SOMBRE, eyes, ember_tip, ember_edge, brass_band,
                   feathers, P_PLUME, P_MAGMA)

KEY = 'corbrase'
TITLE = 'Corbrase'
CLS = 'Corbrase'
ENTITY_CLASS = 'CorbraseEntity'
VISIBLE_BOX = (1.8, 0.9, 0)
VIEW_SCALE = 6.5
SHEET_SCALE = 3.6
GIF_SCALE = 3.6
NOMS = ('Corbrase', 'Embercrow')
SONS = {
    'battement': (4, "Des ailes de suie battent", 'Sooty wings flap'),
    'croa': (3, 'Le Corbrase croasse', 'Embercrow caws'),
    'pique': (1, 'Le Corbrase fond sur sa proie', 'Embercrow dives'),
    'bec': (2, 'Un bec frappe', 'A beak strikes'),
    'plumes': (1, 'Le Corbrase projette des plumes de braise', 'Embercrow flings ember feathers'),
    'impact': (2, 'Une plume de braise se plante', 'An ember feather sticks'),
    'embrasement': (1, "Le Corbrase s'embrase", 'Embercrow bursts into flame'),
    'comete': (1, 'Une comète de feu file', 'A fire comet streaks'),
    'cri': (2, 'Le Corbrase glapit', 'Embercrow shrieks'),
    'mort': (1, "Le Corbrase s'abat en cendres", 'Embercrow falls in ashes'),
    'ambiance': (2, 'Le Corbrase jacasse', 'Embercrow chatters'),
}
FRAPPES = {'pique': 0.85, 'plumes': 0.55, 'comete': 0.6}

AILES = ['aile_d', 'aile_g', 'avant_aile_d', 'avant_aile_g', 'main_d', 'main_g']
JAMBES = ['jambe_d', 'jambe_g', 'serre_d', 'serre_g']
COU = ['cou', 'tete']

YEUX = stamp(['KyK'], C, glow=GLOW, ay='t', dy=1)
PLUME_CORB = Mat(P_PLUME, level=0.78, noise=0.3, scale=(1, 2), grad=0.35, up=0.3, rim=0.25, speck=0.05)
POITRAIL = stamp(['..r..', '.ryr.', 'ryWyr', '.ryr.', '..r..'], C, glow=GLOW, ay='c')


def remige(tip_z, seed=0, hot=True):
    """Plume plate : rachis plus clair, bout dechiquete ; les derniers texels vers tip_z brulent (braise)."""
    def d(f):
        if f.side:
            return
        for j in range(f.h):
            for i in range(f.w):
                _, _, z = f.world(i, j)
                left = abs(tip_z - z)
                jag = 0.8 + 1.0 * math.sin(i * 2.3 + seed) + (0.8 if (i + j + seed) % 3 == 0 else 0.0)
                if left < jag:
                    f.clear(i, j)
                elif hot and left < jag + 1.6:
                    f.px(i, j, P_MAGMA[4] if left < jag + 0.8 else P_MAGMA[2], glow=True)
                elif i == f.w // 2:
                    f.px(i, j, P_PLUME[5])
    return d


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 12, 0), 'racine')
    # corps fusele de corbeau : dos de plumes, poitrail fendu ou rougeoie un coeur de charbon, ventre sombre
    m.cube(co, 'dos', (-3, 11, -6), (6, 5, 12), PLUME_CORB, deco={'sides': [feathers(2)], 'up': [stamp(['k.k.k', '.k.k.'], C)]})
    m.cube(co, 'poitrail', (-3.5, 8, -7), (7, 5, 7), PLUME_CORB, deco={'north': [POITRAIL], 'down': [stamp(['.r.', 'ryr', '.r.'], C, glow=GLOW, ay='c')]})
    m.cube(co, 'ventre', (-2.5, 8.5, 0), (5, 3, 6), BASALTE_SOMBRE)
    co2 = m.bone('coeur', (0, 10.5, -4), co)
    m.cube(co2, 'coeur_braise', (-1.5, 9, -7.5), (3, 3, 2), MAGMA)
    # queue : eventail de cinq plumes aux pointes brulantes
    q = m.bone('queue', (0, 13, 6), co, rot=(-8, 0, 0))
    m.cube(q, 'croupion', (-2, 12, 5), (4, 3, 3), PLUME_CORB)
    for i, a in enumerate((-24, -12, 0, 12, 24)):
        m.cube(q, f'plume_queue_{i}', (-1, 13, 7), (2, 1, 9), PLUME_CORB, deco={'*': [remige(16, i)]}, rot=(0, a, 0), origin=(0, 13.5, 7), share=None)
    # cou court et tete : bec d'obsidienne cercle de laiton, yeux de magma, huppe de braises
    c1 = m.bone('cou', (0, 14, -6), co, rot=(-20, 0, 0))
    m.cube(c1, 'cou_cube', (-2, 12.5, -9), (4, 4, 4), PLUME_CORB, deco={'sides': [feathers(2)]})
    te = m.bone('tete', (0, 15, -9), c1, rot=(10, 0, 0))
    m.cube(te, 'crane', (-2.5, 13, -14), (5, 5, 5), PLUME_CORB, deco={'east': [YEUX], 'west': [YEUX], 'up': [stamp(['k.k'], C)]})
    m.cube(te, 'bec', (-1, 13.5, -19), (2, 2, 5), OBSI)
    m.cube(te, 'bec_anneau', (-1.5, 13, -15), (3, 3, 1), LAITON, deco={'sides': [brass_band]})
    m.cube(te, 'bec_pointe', (-0.5, 13, -20), (1, 2, 1), OBSI, deco={'*': [ember_tip]})
    m.cube(te, 'huppe', (-0.5, 18, -12), (1, 1, 3), FLAMME, deco={'*': [ember_tip]})
    ma = m.bone('machoire', (0, 13.5, -14), te)
    m.cube(ma, 'machoire_cube', (-1, 12.5, -18), (2, 1, 4), OBSI)
    # ailes : bras, avant-bras, main ; couvertures noires et remiges dont les pointes brulent
    for side, sx in (('d', 1), ('g', -1)):
        x0 = 3 * sx
        a = m.bone(f'aile_{side}', (x0, 15, -3), co, rot=(0, 0, 4 * sx))
        m.cube(a, f'bras_{side}', ((x0 if sx > 0 else x0 - 6), 14, -4.5), (6, 2, 4), PLUME_CORB, share='bras_c', mirror=sx < 0)
        m.cube(a, f'couverture_{side}', ((x0 if sx > 0 else x0 - 6), 14.5, -1), (6, 1, 6), PLUME_CORB, deco={'*': [remige(5, 2, False)]},
               share=None, mirror=sx < 0)
        x1 = x0 + 6 * sx
        b = m.bone(f'avant_aile_{side}', (x1, 15, -3), a, rot=(0, 0, -6 * sx))
        m.cube(b, f'avant_bras_{side}', ((x1 if sx > 0 else x1 - 6), 14, -4), (6, 2, 3), PLUME_CORB, share='avbras_c', mirror=sx < 0)
        for i in range(3):
            xf = x1 + (0.5 + 2.0 * i) * sx
            m.cube(b, f'secondaire_{side}_{i}', ((xf if sx > 0 else xf - 2), 14.5, -1.5), (2, 1, 9 - i), PLUME_CORB,
                   deco={'*': [remige(7.5 - i, i + 3)]}, share=None, mirror=sx < 0)
        x2 = x1 + 6 * sx
        h = m.bone(f'main_{side}', (x2, 15, -3), b, rot=(0, 0, 4 * sx))
        m.cube(h, f'main_{side}_os', ((x2 if sx > 0 else x2 - 4), 14, -4), (4, 2, 2), PLUME_CORB, share='main_c', mirror=sx < 0)
        for i in range(5):
            xp = x2 + (0.6 + 1.0 * i) * sx
            ang = (6 + 11 * i) * sx
            m.cube(h, f'primaire_{side}_{i}', (xp - 1, 14.5, -2.5), (2, 1, 9), PLUME_CORB, deco={'*': [remige(6.5, i + 7)]},
                   rot=(0, ang, 0), origin=(xp, 15, -3), share=None)
    # pattes repliees, serres incandescentes
    for side, sx in (('d', 1), ('g', -1)):
        x = 1.5 * sx
        j = m.bone(f'jambe_{side}', (x, 9, 1), co, rot=(-50, 0, 0))
        m.cube(j, f'jambe_{side}_cube', (x - 0.5, 4, 0.5), (1, 5, 1), OBSI, share='jambe_c')
        s = m.bone(f'serre_{side}', (x, 4, 1), j, rot=(30, 0, 0))
        m.cube(s, f'serre_{side}_pied', (x - 1, 3, -1), (2, 1, 3), OBSI, share='pied_c', mirror=sx < 0)
        for k, dx in enumerate((-1, 0)):
            m.cube(s, f'serre_{side}_griffe_{k}', (x + dx, 1.5, -1.5), (1, 2, 1), MAGMA_SOMBRE, deco={'*': [ember_tip]}, share='griffe_c')
    return m


COLORS = {'racine': 0, 'corps': 1, 'coeur': 5, 'cou': 3, 'tete': 2, 'aile_d': 4, 'aile_g': 4}


def wings(up, fold=0.0, sweep=0.0, tip=0.0):
    """Pose des ailes : up > 0 leve (degres), fold replie coude/poignet, sweep > 0 balaye vers l'avant, tip = retard du bout."""
    out = {}
    for s, sx in (('d', 1), ('g', -1)):
        out[f'aile_{s}'] = (0, sweep * sx, up * sx)
        out[f'avant_aile_{s}'] = (0, -fold * 0.8 * sx, (tip - fold) * sx)
        out[f'main_{s}'] = (0, fold * 1.2 * sx, (tip * 1.4 + fold * 0.6) * sx)
    return out


def flap(ph, amp=40, mid=4):
    """Battement : phase 0..1 (0 = haut). Le bout d'aile suit avec retard (fouet)."""
    c = math.cos(2 * math.pi * ph)
    lag = math.cos(2 * math.pi * (ph - 0.12))
    fold = 22 * max(0.0, math.sin(2 * math.pi * ph))
    return wings(mid + amp * c, fold, 0, 14 * (lag - c))


def animations(m):
    P, M, SC = ek.key_poses, ek.M, ek.SC
    L = 'linear'
    WB = AILES + ['corps', 'queue'] + COU + JAMBES

    # --- repos (0,6 s) : vol stationnaire nerveux, battements rapides, la tete regarde de cote, serres pendantes
    a = m.anim('repos', 0.6, 'loop')
    frames = []
    for i in range(9):
        ph = i / 8
        frames.append((0.6 * ph, M(flap(ph, 46, 8), {'corps': (10, 0, 0), 'cou': (-6, 0, 0), 'tete': (4 * math.sin(2 * math.pi * ph), 0, 0),
                                                       'jambe_d': (35, 0, 0), 'jambe_g': (35, 0, 0), 'queue': (10 * math.cos(2 * math.pi * ph), 0, 0)}),
                       'catmullrom'))
    P(a, frames, bones=WB)
    P(a, [(0.6 * i / 8, {'corps': (0, -1.2 * math.cos(2 * math.pi * (i / 8 - 0.25)), 0)}, 'catmullrom') for i in range(9)], 'position', bones=['corps'])

    # --- vol (1,0 s) : battements vifs puis courte glissade, tete tendue, serres repliees
    a = m.anim('vol', 1.0, 'loop')
    frames = []
    for i in range(17):
        ph = i / 16
        pose = flap(ph * 1.5 % 1.0, 34, 2) if ph < 0.66 else wings(-2 + 3 * math.sin(2 * math.pi * ph), 0, 0, 4 * math.sin(4 * math.pi * ph))
        frames.append((ph, M(pose, {'corps': (-6, 0, 4 * math.sin(2 * math.pi * ph)), 'cou': (10, 0, 0), 'tete': (-6, 0, 0), 'queue': (-4, 0, 0)}),
                       'catmullrom'))
    P(a, frames, bones=WB)
    P(a, [(i / 8, {'corps': (0, 0.8 * math.sin(2 * math.pi * i / 8), 0)}, 'catmullrom') for i in range(9)], 'position', bones=['corps'])

    # --- pique (1,5 s, frappe 0,85) : remonte en battant, replie les ailes en fleche, fond bec en avant, coup de bec et de
    #     serres a l'impact, puis rouvre les ailes et remonte
    a = m.anim('pique', 1.5, 'once')
    monte = M(wings(55, 10, -10, -10), {'corps': (18, 0, 0), 'cou': (-12, 0, 0), 'jambe_d': (30, 0, 0), 'jambe_g': (30, 0, 0)})
    fleche = M(wings(15, 60, -50, -20), {'corps': (-40, 0, 0), 'cou': (20, 0, 0), 'tete': (-12, 0, 0), 'queue': (-12, 0, 0)})
    bec = M(wings(40, 10, -20, 12), {'corps': (-10, 0, 0), 'cou': (26, 0, 0), 'tete': (-20, 0, 0), 'machoire': (-35, 0, 0),
                                     'jambe_d': (110, 0, 0), 'jambe_g': (110, 0, 0), 'serre_d': (-45, 0, 0), 'serre_g': (-45, 0, 0)})
    P(a, [(0, {}), (0.18, M(monte, flap(0.5, 30))), (0.36, monte), (0.5, fleche), (0.78, M(fleche, {'corps': (-6, 0, 0)})), (0.85, bec, L),
          (0.95, M(bec, {'machoire': (30, 0, 0), 'serre_d': (30, 0, 0), 'serre_g': (30, 0, 0)})), (1.1, M(flap(0.0, 44, 6), {'corps': (12, 0, 0)})),
          (1.3, M(flap(0.5, 44, 6), {'corps': (10, 0, 0)})), (1.5, {})], bones=WB + ['machoire'])
    P(a, [(0, {}), (0.36, {'corps': (0, 4, 0)}), (0.78, {'corps': (0, -2, -4)}), (0.85, {'corps': (0, -3, -3)}, L), (1.5, {})], 'position', bones=['corps'])

    # --- plumes (1,1 s, frappe 0,55) : ouvre les ailes en arriere en se gonflant (le coeur s'aviva), puis les claque vers
    #     l'avant et projette trois plumes de braise
    a = m.anim('plumes', 1.1, 'once')
    arme = M(wings(32, 0, -38, 10), {'corps': (16, 0, 0), 'cou': (-22, 0, 0), 'tete': (10, 0, 0), 'machoire': (-28, 0, 0), 'queue': (-16, 0, 0)})
    claque = M(wings(-12, 0, 42, -14), {'corps': (-8, 0, 0), 'cou': (16, 0, 0), 'tete': (-8, 0, 0)})
    vib = [(0.28 + 0.05 * k, M(arme, wings(0, 0, 0, 6 if k % 2 else -6)), L) for k in range(4)]
    P(a, [(0, {}), (0.26, arme)] + vib + [(0.48, arme), (0.55, claque, L), (0.7, M(claque, wings(6, 0, -6))), (1.1, {})], bones=WB + ['machoire'])
    P(a, [(0, {}), (0.26, {'corps': (0, 1, 2)}), (0.55, {'corps': (0, -1, -3)}, L), (1.1, {})], 'position', bones=['corps'])
    P(a, [(0, {'coeur': SC(1)}), (0.3, {'coeur': SC(1.4)}), (0.5, {'coeur': SC(1.6)}), (0.56, {'coeur': SC(0.8)}, L), (1.1, {'coeur': SC(1)})],
      'scale', bones=['coeur'])

    # --- comete (1,6 s, frappe 0,6 = depart) : se cabre en battant (il s'embrase), replie tout contre lui et file en fleche
    #     pendant 0,5 s (la trainee de feu), puis freine ailes grandes ouvertes
    a = m.anim('comete', 1.6, 'once')
    cabre = M(wings(50, 0, 10, -10), {'corps': (30, 0, 0), 'cou': (-24, 0, 0), 'tete': (-10, 0, 0), 'machoire': (-30, 0, 0), 'queue': (16, 0, 0),
                                      'jambe_d': (50, 0, 0), 'jambe_g': (50, 0, 0)})
    trait = M(wings(6, 70, -60, -10), {'corps': (-14, 0, 0), 'cou': (16, 0, 0), 'tete': (-8, 0, 0), 'queue': (-6, 0, 0)})
    frames = [(0, {}), (0.16, M(cabre, wings(-30))), (0.3, cabre), (0.44, M(cabre, wings(-34))), (0.56, cabre)]
    frames += [(0.6, trait, L), (0.85, M(trait, {'corps': (0, 0, 8)})), (1.1, M(trait, {'corps': (0, 0, -8)}))]
    frames += [(1.22, M(wings(60, 0, -10, 20), {'corps': (36, 0, 0), 'cou': (-20, 0, 0), 'jambe_d': (60, 0, 0), 'jambe_g': (60, 0, 0)})),
               (1.38, M(flap(0.5, 40, 6), {'corps': (14, 0, 0)})), (1.6, {})]
    P(a, frames, bones=WB + ['machoire'])
    P(a, [(0, {}), (0.3, {'corps': (0, 3, 2)}), (0.56, {'corps': (0, 4, 2)}), (0.6, {'corps': (0, 1, -4)}, L), (1.1, {'corps': (0, 1, -4)}),
          (1.22, {'corps': (0, 2, 1)}), (1.6, {})], 'position', bones=['corps'])
    P(a, [(0, {'coeur': SC(1)}), (0.3, {'coeur': SC(1.5)}), (0.56, {'coeur': SC(1.8)}), (1.1, {'coeur': SC(1.6)}), (1.4, {'coeur': SC(1)})],
      'scale', bones=['coeur'])

    # --- degats (0,45 s) : encaisse en plein vol, ailes desordonnees, tete rejetee
    a = m.anim('degats', 0.45, 'once')
    choc = M(wings(30, 24, 0, -20), {'corps': (16, 0, -16), 'cou': (-20, 0, 0), 'tete': (20, 16, 0), 'machoire': (-24, 0, 0)})
    P(a, [(0, {}), (0.07, choc, L), (0.2, M(choc, wings(-30), {'corps': (0, 0, 26)})), (0.45, {})], bones=WB + ['machoire'])
    P(a, [(0, {'coeur': SC(1)}), (0.07, {'coeur': SC(0.7)}, L), (0.2, {'coeur': SC(1.3)}), (0.45, {'coeur': SC(1)})], 'scale', bones=['coeur'])

    # --- mort (1,6 s, figee) : les ailes se froissent, il tournoie et s'ecrase sur le flanc, le coeur s'eteint
    a = m.anim('mort', 1.6, 'hold')
    chute = M(wings(60, 44, 10, -20), {'corps': (-24, 0, 40), 'cou': (20, 0, 0), 'tete': (20, 0, 24), 'machoire': (-34, 0, 0)})
    sol = M({'aile_d': (0, 12, -34), 'avant_aile_d': (0, -14, 4), 'main_d': (0, 20, 2), 'aile_g': (0, -6, -14), 'avant_aile_g': (0, 10, -4),
             'main_g': (0, -16, -2)},
            {'corps': (-8, 0, 70), 'cou': (24, 26, 0), 'tete': (10, 0, -30), 'machoire': (-28, 0, 0),
             'jambe_d': (-30, 0, 20), 'jambe_g': (-20, 0, -10), 'queue': (10, 20, 0)})
    P(a, [(0, {}), (0.3, chute), (0.7, sol), (0.8, M(sol, {'corps': (0, 0, -8)})), (0.92, sol), (1.6, sol)], bones=WB + ['machoire'])
    P(a, [(0, {}), (0.3, {'corps': (0, 2, 0)}), (0.7, {'corps': (0, -8, 0)}), (1.6, {'corps': (0, -8, 0)})], 'position', bones=['corps'])
    P(a, [(0, {'coeur': SC(1)}), (0.3, {'coeur': SC(1.3)}), (1.1, {'coeur': SC(0.4)}), (1.6, {'coeur': SC(0.2)})], 'scale', bones=['coeur'])
