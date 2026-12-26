# -*- coding: utf-8 -*-
"""Djinnar : djinn de la famille de feu. Torse puissant a la peau de braise tatouee de runes incandescentes, epaulieres et
bracelets de laiton bruni, ceinture de laiton a pans de soie pourpre, tete aux yeux blancs de chaleur, cornes d'obsidienne
a pointe rougeoyante, barbe et crete de flammes. Pas de jambes : le bas du corps est un tourbillon de flammes qui se
recourbe jusqu'au sol (il flotte). Lanceur de sorts de la famille. Attaques : fouet de flammes (arc devant lui, portee
moyenne), orbes de feu (trois boules qui tournent autour de lui puis le poursuivent), colonne de feu (le sol s'embrase sous
la cible puis jaillit), mirage (il se dissout en fumee et reapparait dans le dos de la cible)."""
import math

import entity_kit as ek
from entity_kit import stamp, tatter
from style import (C, GLOW, PEAU, PEAU_SOMBRE, LAITON, LAITON_SOMBRE, OBSI, SOIE, FLAMME, MAGMA, CENDRE, BASALTE_PLEIN,
                   eyes, ember_tip, flame_grad, brass_band, runes, ember_edge)

KEY = 'djinnar'
TITLE = 'Djinnar'
CLS = 'Djinnar'
ENTITY_CLASS = 'DjinnarEntity'
VISIBLE_BOX = (1.0, 2.5, 0)
VIEW_SCALE = 5.0
SHEET_SCALE = 3.0
GIF_SCALE = 3.0
NOMS = ('Djinnar', 'Djinnar')
SONS = {
    'fouet': (2, 'Un fouet de flammes claque', 'A flame whip cracks'),
    'orbes': (1, 'Le Djinnar invoque des orbes de feu', 'Djinnar conjures fire orbs'),
    'tir': (3, 'Une orbe de feu file', 'A fire orb flies'),
    'explosion': (2, 'Une orbe de feu explose', 'A fire orb bursts'),
    'colonne': (1, 'Le sol rougeoie', 'The ground glows'),
    'eruption': (1, 'Une colonne de feu jaillit', 'A fire pillar erupts'),
    'mirage': (1, 'Le Djinnar se dissipe en fumée', 'Djinnar dissolves into smoke'),
    'retour': (1, 'Le Djinnar surgit des flammes', 'Djinnar reappears'),
    'rire': (2, 'Le Djinnar ricane', 'Djinnar laughs'),
    'cri': (2, 'Le Djinnar rugit de douleur', 'Djinnar roars in pain'),
    'mort': (1, "Le Djinnar s'éteint", 'Djinnar burns out'),
    'ambiance': (2, 'Des flammes ronflent', 'Flames roar softly'),
}
FRAPPES = {'fouet': 0.5, 'orbes': 1.0, 'colonne': 1.1, 'mirage': 0.6}

YEUX = eyes(w=2, gap=2, dy=2)
NEZ = stamp(['.pp.', '..p.'], C, ay='t', dy=4)
BOUCHE = stamp(['KyyK', '.KK.'], C, glow=GLOW, ay='t', dy=6)
TORSE_FACE = stamp(['..o....o..', '.o.o..o.o.', '....yy....', '...yWWy...', '....yy....'], C, glow=GLOW, ay='t', dy=1)

BRAS = ['bras_droit', 'avant_bras_droit', 'main_droite', 'bras_gauche', 'avant_bras_gauche', 'main_gauche']
QUEUE = ['queue_1', 'queue_2', 'queue_3', 'queue_4', 'queue_5']
PANS = ['pan_avant', 'pan_arriere']
FLAMMES = ['barbe', 'crete']


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 30, 0), 'racine')
    m.cube(co, 'ceinture', (-6, 28, -4), (12, 4, 8), LAITON, deco={'sides': [brass_band]})
    m.cube(co, 'boucle', (-2, 28.5, -5), (4, 3, 1), LAITON, deco={'north': [stamp(['bYb'], C, glow=GLOW, ay='c')]})
    pa = m.bone('pan_avant', (0, 28, -4.5), co)
    m.cube(pa, 'pan_avant_cube', (-3.5, 17, -5), (7, 11, 1), SOIE, deco={'*': [tatter(3, 1)], 'north': [ember_edge]})
    pr = m.bone('pan_arriere', (0, 28, 4), co)
    m.cube(pr, 'pan_arriere_cube', (-4.5, 15, 3.5), (9, 13, 1), SOIE, deco={'*': [tatter(4, 5)], 'south': [ember_edge]})
    # tourbillon de flammes : segments de plus en plus fins, qui se recourbent vers l'arriere jusqu'au sol
    q1 = m.bone('queue_1', (0, 29, 0), co)
    m.cube(q1, 'queue_1_cube', (-5, 20, -4), (10, 9, 8), FLAMME, deco={'sides': [flame_grad]})
    m.cube(q1, 'queue_1_fumee', (-5.5, 26, -4.5), (11, 2, 9), CENDRE, deco={'sides': [ember_edge]})
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(q1, f'queue_1_langue_{side}', ((5 if sx > 0 else -7), 21, -1), (2, 5, 2), FLAMME, deco={'*': [ember_tip]}, share='langue', mirror=sx < 0)
    q2 = m.bone('queue_2', (0, 20, 0.5), q1, rot=(-6, 0, 0))
    m.cube(q2, 'queue_2_cube', (-4, 13, -2.5), (8, 7, 6), FLAMME, deco={'sides': [flame_grad]})
    m.cube(q2, 'queue_2_langue', (-1, 14, -4), (2, 4, 2), FLAMME, deco={'*': [ember_tip]})
    q3 = m.bone('queue_3', (0, 13, 1.5), q2, rot=(-12, 0, 0))
    m.cube(q3, 'queue_3_cube', (-3, 7, -1), (6, 6, 5), FLAMME, deco={'sides': [flame_grad]})
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(q3, f'queue_3_langue_{side}', ((3 if sx > 0 else -4), 8, 0), (1, 3, 2), FLAMME, deco={'*': [ember_tip]}, share='langue_3', mirror=sx < 0)
    q4 = m.bone('queue_4', (0, 7, 2.5), q3, rot=(-16, 0, 0))
    m.cube(q4, 'queue_4_cube', (-2, 2.5, 0.5), (4, 5, 4), FLAMME, deco={'sides': [flame_grad]})
    q5 = m.bone('queue_5', (0, 2.5, 3), q4, rot=(-20, 0, 0))
    m.cube(q5, 'queue_5_cube', (-1, -1, 2), (2, 4, 3), MAGMA, deco={'*': [ember_tip]})
    # torse : ventre, poitrine large tatouee, coeur de magma (pendentif), collier de laiton
    to = m.bone('torse', (0, 32, 0), co)
    m.cube(to, 'ventre', (-5, 32, -3.5), (10, 7, 7), PEAU, deco={'north': [stamp(['.p..p.', '......', '.p..p.'], C, ay='c')], 'sides': [runes]})
    m.cube(to, 'poitrine', (-7, 39, -4.5), (14, 10, 9), PEAU, deco={'north': [TORSE_FACE], 'sides': [runes]})
    m.cube(to, 'collier', (-5, 47, -5), (10, 2, 9), LAITON, deco={'sides': [brass_band]}, inflate=0.1)
    ce = m.bone('coeur', (0, 44, -5), to)
    m.cube(ce, 'coeur_gemme', (-1.5, 42.5, -6.5), (3, 3, 2), MAGMA, deco={'*': [ember_tip]})
    m.cube(ce, 'coeur_serti', (-2, 45.5, -6), (4, 1, 1), LAITON)
    # tete : visage de braise, yeux blancs, cornes d'obsidienne, oreilles pointues, diademe, barbe et crete de flammes
    cou = m.bone('cou', (0, 49, 0), to)
    m.cube(cou, 'cou_cube', (-2.5, 49, -2.5), (5, 2, 5), PEAU_SOMBRE)
    te = m.bone('tete', (0, 51, -0.5), cou)
    m.cube(te, 'crane', (-4, 51, -4.5), (8, 9, 8), PEAU, deco={'north': [YEUX, NEZ, BOUCHE]})
    m.cube(te, 'diademe', (-4.5, 57, -5), (9, 2, 1), LAITON, deco={'north': [stamp(['b.b.Y.b.b'], C, glow=GLOW)]})
    m.cube(te, 'machoire', (-3.5, 50, -4.8), (7, 2, 6), PEAU_SOMBRE)
    for side, sx in (('droite', 1), ('gauche', -1)):
        m.cube(te, f'oreille_{side}', ((4 if sx > 0 else -7), 55, -1), (3, 2, 2), PEAU, share='oreille', mirror=sx < 0)
        m.cube(te, f'oreille_{side}_pointe', ((7 if sx > 0 else -8), 56, -0.5), (1, 2, 1), PEAU_SOMBRE, share='oreille_pointe', mirror=sx < 0)
        c = m.bone(f'corne_{side}', (3 * sx, 59, -1), te, rot=(-20, 0, -25 * sx))
        m.cube(c, f'corne_{side}_base', (3 * sx - 1.5, 59, -2.5), (3, 4, 3), OBSI, share='corne_base', mirror=sx < 0)
        m.cube(c, f'corne_{side}_milieu', (3 * sx - 1, 62.5, -1.5), (2, 4, 2), OBSI, share='corne_milieu', mirror=sx < 0)
        m.cube(c, f'corne_{side}_pointe', (3 * sx - 0.5, 66, -0.5), (1, 3, 1), MAGMA, deco={'*': [ember_tip]}, share='corne_pointe', mirror=sx < 0)
    ba = m.bone('barbe', (0, 50, -4), te, rot=(12, 0, 0))
    m.cube(ba, 'barbe_cube', (-2.5, 44, -5.5), (5, 6, 3), FLAMME, deco={'sides': [flame_grad]})
    m.cube(ba, 'barbe_pointe', (-1, 40, -5), (2, 4, 2), FLAMME, deco={'*': [ember_tip]})
    cr = m.bone('crete', (0, 60, 0.5), te, rot=(-15, 0, 0))
    m.cube(cr, 'crete_cube', (-2, 60, -1.5), (4, 5, 4), FLAMME, deco={'sides': [flame_grad]})
    m.cube(cr, 'crete_pointe', (-1, 65, -0.5), (2, 5, 2), FLAMME, deco={'*': [ember_tip]})
    # bras : epauliere de laiton, biceps, avant-bras a bracelet, main
    for side, sx in (('droit', 1), ('gauche', -1)):
        fem = 'droite' if sx > 0 else 'gauche'
        b = m.bone(f'bras_{side}', (8.5 * sx, 46, 0), to)
        m.cube(b, f'bras_{side}_epauliere', (8.5 * sx - 3, 44, -3), (6, 5, 6), LAITON, deco={'sides': [brass_band], 'up': [stamp(['.bb.', 'bYYb', '.bb.'], C, glow=GLOW)]},
               share='epauliere', mirror=sx < 0)
        m.cube(b, f'bras_{side}_cube', (8.5 * sx - 2, 36, -2), (4, 9, 4), PEAU, deco={'sides': [runes]}, share='biceps', mirror=sx < 0)
        ab = m.bone(f'avant_bras_{side}', (8.5 * sx, 36, 0), b)
        m.cube(ab, f'avant_bras_{side}_cube', (8.5 * sx - 2, 28, -2), (4, 8, 4), PEAU, share='avant_bras', mirror=sx < 0)
        m.cube(ab, f'avant_bras_{side}_bracelet', (8.5 * sx - 2.5, 28.5, -2.5), (5, 4, 5), LAITON_SOMBRE, deco={'sides': [brass_band]}, share='bracelet')
        mn = m.bone(f'main_{fem}', (8.5 * sx, 28, 0), ab)
        m.cube(mn, f'main_{fem}_cube', (8.5 * sx - 2, 24, -2), (4, 4, 4), PEAU_SOMBRE, deco={'down': [stamp(['oo', 'oo'], C, glow=GLOW)]}, share='main', mirror=sx < 0)
        m.cube(mn, f'main_{fem}_doigts', (8.5 * sx - 1.5, 22, -2.5), (3, 2, 2), PEAU_SOMBRE, share='doigts')
    return m


COLORS = {'racine': 0, 'corps': 1, 'torse': 1, 'coeur': 5, 'tete': 2, 'cou': 2, 'queue_1': 4, 'barbe': 3, 'crete': 3}


def animations(m):
    M, SC = ek.M, ek.SC
    L = 'linear'
    up = {'torse', 'tete', 'corps', 'cou', 'crete'}       # os dresses : +X les penche en arriere ; poses ecrites en +X = en avant

    def P(a, frames, channel='rotation', **kw):
        if channel == 'rotation':
            frames = [(fr[0], {b: ((-v[0], v[1], v[2]) if b in up else v) for b, v in fr[1].items()}) + tuple(fr[2:]) for fr in frames]
        ek.key_poses(a, frames, channel, **kw)
    ALL = BRAS + ['torse', 'tete', 'corps', 'cou'] + QUEUE + PANS + FLAMMES
    pose = {'bras_droit': (10, 0, 12), 'avant_bras_droit': (24, 0, 0), 'bras_gauche': (10, 0, -12), 'avant_bras_gauche': (24, 0, 0),
            'queue_2': (0, 0, 0), 'torse': (-4, 0, 0)}

    # --- repos (2,4 s) : flotte en ondulant, le tourbillon tourne, bras croises a demi, la barbe et la crete flambent
    a = m.anim('repos', 2.4, 'loop')
    P(a, [(0, pose), (0.6, M(pose, {'tete': (4, 12, 0), 'torse': (2, 4, 0)})), (1.2, M(pose, {'tete': (-4, 0, 0), 'bras_droit': (6, 0, 4)})),
          (1.8, M(pose, {'tete': (4, -12, 0), 'torse': (2, -4, 0)})), (2.4, pose)], bones=BRAS + ['torse', 'tete'])
    P(a, [(0, {}), (1.2, {'corps': (0, 1.5, 0)}), (2.4, {})], 'position', bones=['corps'])
    ek.sway(a, QUEUE, 2.4, (6, 10, 14, 18, 22), axis=1, phase_step=0.12)
    ek.sway(a, FLAMMES + PANS, 0.6, (5, 8, 6, 4), axis=0, phase_step=0.25)
    P(a, [(0, {'coeur': SC(1)}), (0.6, {'coeur': SC(1.2)}), (0.8, {'coeur': SC(1)}), (1.8, {'coeur': SC(1.2)}), (2.0, {'coeur': SC(1)}), (2.4, {'coeur': SC(1)})],
      'scale', bones=['coeur'])

    # --- vol (1,0 s) : se penche en avant, bras ramenes en arriere, le tourbillon s'etire derriere lui
    a = m.anim('vol', 1.0, 'loop')
    vol = {'corps': (22, 0, 0), 'torse': (6, 0, 0), 'tete': (-20, 0, 0), 'bras_droit': (-30, 0, 18), 'avant_bras_droit': (20, 0, 0),
           'bras_gauche': (-30, 0, -18), 'avant_bras_gauche': (20, 0, 0), 'queue_1': (-10, 0, 0), 'queue_2': (-14, 0, 0), 'queue_3': (-16, 0, 0),
           'queue_4': (-14, 0, 0), 'queue_5': (-10, 0, 0), 'pan_avant': (-30, 0, 0), 'pan_arriere': (-40, 0, 0), 'barbe': (-30, 0, 0), 'crete': (-40, 0, 0)}
    frames = []
    for i in range(9):
        ph = i / 8
        s = math.sin(2 * math.pi * ph)
        frames.append((ph, M(vol, {'queue_2': (0, 10 * s, 0), 'queue_3': (0, 14 * s, 0), 'queue_4': (0, 18 * s, 0), 'queue_5': (0, 20 * s, 0),
                                   'pan_arriere': (8 * s, 0, 0), 'barbe': (0, 0, 6 * s), 'crete': (0, 0, -6 * s), 'torse': (0, 4 * s, 0)}), 'catmullrom'))
    P(a, frames, bones=ALL)
    P(a, [(0, {}), (0.5, {'corps': (0, 1.2, 0)}), (1.0, {})], 'position', bones=['corps'])

    # --- fouet (1,0 s, frappe 0,5) : la main droite s'embrase, il arme le bras derriere la tete et cingle devant lui
    a = m.anim('fouet', 1.0, 'once')
    arme = M(pose, {'bras_droit': (150, 30, 30), 'avant_bras_droit': (40, 0, 0), 'main_droite': (30, 0, 0), 'torse': (-12, 30, 0), 'tete': (-6, -24, 0),
                    'bras_gauche': (40, 0, -30), 'corps': (-8, 20, 0), 'queue_2': (0, -20, 0)})
    cingle = M(pose, {'bras_droit': (40, -30, -10), 'avant_bras_droit': (0, 0, 0), 'main_droite': (-20, 0, 0), 'torse': (18, -30, 0), 'tete': (0, 20, 0),
                      'bras_gauche': (-20, 0, -30), 'corps': (10, -20, 0), 'queue_2': (0, 20, 0), 'barbe': (-30, 0, 0)})
    P(a, [(0, pose), (0.38, arme), (0.5, cingle, L), (0.62, M(cingle, {'bras_droit': (-10, 0, 0)})), (1.0, pose)], bones=ALL)

    # --- orbes (1,6 s, frappe 1,0) : ouvre les bras, trois orbes naissent et tournent autour de lui ; il les rassemble au-dessus
    #     de sa tete puis les jette d'un geste des deux mains
    a = m.anim('orbes', 1.6, 'once')
    ouvre = M(pose, {'bras_droit': (60, 0, 70), 'avant_bras_droit': (10, 0, 0), 'bras_gauche': (60, 0, -70), 'avant_bras_gauche': (10, 0, 0), 'torse': (-10, 0, 0),
                     'tete': (-14, 0, 0)})
    haut = M(pose, {'bras_droit': (170, 0, 15), 'avant_bras_droit': (20, 0, 0), 'bras_gauche': (170, 0, -15), 'avant_bras_gauche': (20, 0, 0), 'torse': (-16, 0, 0),
                    'tete': (-24, 0, 0), 'corps': (-6, 0, 0)})
    jette = M(pose, {'bras_droit': (80, 0, 10), 'avant_bras_droit': (0, 0, 0), 'bras_gauche': (80, 0, -10), 'avant_bras_gauche': (0, 0, 0), 'torse': (22, 0, 0),
                     'tete': (6, 0, 0), 'corps': (12, 0, 0), 'barbe': (-30, 0, 0)})
    P(a, [(0, pose), (0.35, ouvre), (0.6, M(ouvre, {'torse': (0, 14, 0)})), (0.85, haut), (0.95, M(haut, {'torse': (-4, 0, 0)})), (1.0, jette, L), (1.2, jette),
          (1.6, pose)], bones=ALL)
    P(a, [(0, {'coeur': SC(1)}), (0.85, {'coeur': SC(1.5)}), (1.0, {'coeur': SC(0.8)}, L), (1.6, {'coeur': SC(1)})], 'scale', bones=['coeur'])

    # --- colonne (1,8 s, frappe 1,1) : joint les mains devant la poitrine (le feu s'y concentre), les eleve au ciel puis
    #     plonge les poings vers le sol ; le tourbillon se ramasse sous lui
    a = m.anim('colonne', 1.8, 'once')
    joint = M(pose, {'bras_droit': (70, -40, 0), 'avant_bras_droit': (60, 0, 0), 'bras_gauche': (70, 40, 0), 'avant_bras_gauche': (60, 0, 0), 'torse': (6, 0, 0),
                     'tete': (14, 0, 0)})
    ciel = M(pose, {'bras_droit': (175, -10, 0), 'avant_bras_droit': (0, 0, 0), 'bras_gauche': (175, 10, 0), 'avant_bras_gauche': (0, 0, 0), 'torse': (-20, 0, 0),
                    'tete': (-26, 0, 0), 'queue_1': (8, 0, 0), 'queue_2': (14, 0, 0), 'queue_3': (16, 0, 0)})
    plonge = M(pose, {'bras_droit': (40, -10, 20), 'avant_bras_droit': (-10, 0, 0), 'bras_gauche': (40, 10, -20), 'avant_bras_gauche': (-10, 0, 0),
                      'torse': (34, 0, 0), 'tete': (10, 0, 0), 'corps': (8, 0, 0), 'queue_1': (-10, 0, 0), 'barbe': (-30, 0, 0)})
    vib = [(0.4 + 0.07 * k, M(joint, {'torse': (0, 0, 2 if k % 2 else -2)}), L) for k in range(5)]
    P(a, [(0, pose), (0.35, joint)] + vib + [(0.8, ciel), (1.0, M(ciel, {'torse': (-6, 0, 0)})), (1.1, plonge, L), (1.35, plonge), (1.8, pose)], bones=ALL)
    P(a, [(0, {}), (0.8, {'corps': (0, 4, 0)}), (1.0, {'corps': (0, 5, 0)}), (1.1, {'corps': (0, -2, 0)}, L), (1.35, {'corps': (0, -2, 0)}), (1.8, {})],
      'position', bones=['corps'])
    P(a, [(0, {'coeur': SC(1)}), (0.4, {'coeur': SC(1.3)}), (0.75, {'coeur': SC(1.6)}), (1.1, {'coeur': SC(0.8)}, L), (1.8, {'coeur': SC(1)})], 'scale',
      bones=['coeur'])

    # --- mirage (1,2 s, frappe 0,6) : s'enroule sur lui-meme en se ratatinant dans son tourbillon (disparait a 0,6), puis
    #     reapparait ailleurs en se deroulant, bras ecartes, et ricane
    a = m.anim('mirage', 1.2, 'once')
    enroule = M(pose, {'bras_droit': (30, 0, -30), 'avant_bras_droit': (90, 0, 0), 'bras_gauche': (30, 0, 30), 'avant_bras_gauche': (90, 0, 0), 'torse': (20, 0, 0),
                       'tete': (20, 0, 0), 'corps': (0, 180, 0)})
    deroule = M(pose, {'bras_droit': (40, 0, 80), 'bras_gauche': (40, 0, -80), 'torse': (-14, 0, 0), 'tete': (-20, 0, 0), 'corps': (0, 0, 0)})
    P(a, [(0, pose), (0.3, M(enroule, {'corps': (0, 90, 0)})), (0.58, enroule, L), (0.62, M(enroule, {'corps': (0, -180, 0)}), L),
          (0.9, deroule), (1.05, M(deroule, {'tete': (-10, 10, 0)})), (1.2, pose)], bones=ALL)
    P(a, [(0, {'racine': SC(1)}), (0.3, {'racine': SC(0.75)}), (0.58, {'racine': SC(0.02)}, L), (0.62, {'racine': SC(0.02)}, L),
          (0.9, {'racine': SC(1.08)}), (1.2, {'racine': SC(1)})], 'scale', bones=['racine'])

    # --- degats (0,45 s) : recule, les flammes vacillent
    a = m.anim('degats', 0.45, 'once')
    choc = M(pose, {'torse': (-18, 10, 6), 'tete': (-20, -12, 8), 'bras_droit': (-20, 0, 30), 'bras_gauche': (-10, 0, -30), 'corps': (-10, 0, 0),
                    'queue_2': (16, 0, 0), 'barbe': (30, 0, 0), 'crete': (30, 0, 0)})
    P(a, [(0, pose), (0.07, choc, L), (0.2, M(choc, {'torse': (8, 0, -4)})), (0.45, pose)], bones=ALL)
    P(a, [(0, {'coeur': SC(1)}), (0.07, {'coeur': SC(0.6)}, L), (0.25, {'coeur': SC(1.2)}), (0.45, {'coeur': SC(1)})], 'scale', bones=['coeur'])

    # --- mort (2,0 s, figee) : se tord, porte les mains a sa gorge, le tourbillon s'eteint et se tasse, il s'affaisse en avant
    #     sur un tas de cendres
    a = m.anim('mort', 2.0, 'hold')
    tord = M(pose, {'bras_droit': (120, -40, 0), 'avant_bras_droit': (90, 0, 0), 'bras_gauche': (120, 40, 0), 'avant_bras_gauche': (90, 0, 0),
                    'torse': (-24, 0, 0), 'tete': (-30, 0, 0), 'queue_2': (10, 0, 0), 'queue_3': (10, 0, 0)})
    affale = M(pose, {'bras_droit': (20, 0, 40), 'avant_bras_droit': (10, 0, 0), 'bras_gauche': (30, 0, -50), 'avant_bras_gauche': (10, 0, 0),
                      'torse': (50, 0, 10), 'tete': (30, 20, 10), 'corps': (14, 0, 0), 'barbe': (40, 0, 0), 'crete': (40, 0, 0)})
    P(a, [(0, pose), (0.4, tord), (0.55, M(tord, {'torse': (0, 0, 8)})), (0.7, M(tord, {'torse': (0, 0, -8)})), (1.3, affale),
          (1.45, M(affale, {'torse': (-8, 0, 0)})), (1.6, affale), (2.0, affale)], bones=ALL)
    P(a, [(0, {}), (0.4, {'corps': (0, 2, 0)}), (1.3, {'corps': (0, -16, 0)}), (2.0, {'corps': (0, -17, 0)})], 'position', bones=['corps'])
    P(a, [(0, {}), (0.6, {}), (1.3, {'queue_1': SC(0.55), 'barbe': SC(0.4), 'crete': SC(0.4)}), (2.0, {'queue_1': SC(0.4), 'barbe': SC(0.15), 'crete': SC(0.15)})],
      'scale', bones=['queue_1', 'barbe', 'crete'])
    P(a, [(0, {'coeur': SC(1)}), (0.4, {'coeur': SC(1.4)}), (1.4, {'coeur': SC(0.4)}), (2.0, {'coeur': SC(0.2)})], 'scale', bones=['coeur'])
