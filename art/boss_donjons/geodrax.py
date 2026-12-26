# -*- coding: utf-8 -*-
"""Geodrax, le Coeur de la Geode : boss de la Mine d'Amethyste. Les gobelins ont creuse trop loin, la ou la pierre chante :
c'est lui qu'ils ont reveille. Enorme bete de roche a quatre pattes, mi-tatou mi-basilic : dos en dome de geode herisse de
grandes grappes d'amethyste qui resonnent, flancs fendus sur l'interieur cristallin, coeur de geode qui bat au milieu du
poitrail, tete basse et cuirassee aux yeux violets, cornes de cristal, machoire a dents de quartz, longue queue terminee par
une masse de cristaux. Il peut se rouler en boule (une geode qui devale l'arene).

Attaques : griffes (abat les pattes avant), queue (tourne sur lui-meme, la masse fauche tout autour), eclats (le dos
s'embrase et crache un eventail d'eclats d'amethyste), stalactites (rugit vers la voute : des stalactites tombent sur des
cercles annonces), eruption (frappe le sol : une ligne de cristaux jaillit vers la cible), roulade (se met en boule et
charge en rebondissant), chant (le chant de la geode : ses cristaux grandissent, des ondes de resonance partent de lui et des
cristaux resonnants le protegent tant qu'on ne les brise pas)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import (C_GEO, GLOW_GEO, P_AME, P_QUARTZ, ROCHE, ROCHE_FENDUE, ROCHE_SOMBRE, ROCHE_CLAIRE, AME, AME_SOMBRE, QUARTZ, CALCITE,
                   CREUX, facets, geode_inside, heart, claw, strata, geode_cracks)

KEY = 'geodrax'
TITLE = 'Géodrax, le Cœur de la Géode'
CLS = 'Geodrax'
ENTITY_CLASS = 'GeodraxEntity'
VISIBLE_BOX = (3.4, 4.8, 0)
VIEW_SCALE = 2.2
SHEET_SCALE = 1.3
GIF_SCALE = 1.4
NOMS = ('Géodrax, le Cœur de la Géode', 'Geodrax, Heart of the Geode')
SONS = {
    'eveil': (1, 'La géode se fend : Géodrax s’éveille', 'The geode cracks: Geodrax awakens'),
    'rugissement': (2, 'Géodrax rugit', 'Geodrax roars'),
    'griffes': (1, 'Les griffes de Géodrax s’abattent', "Geodrax's claws slam down"),
    'queue': (1, 'La queue de cristal fauche', 'The crystal tail sweeps'),
    'eclats': (1, 'Géodrax crache des éclats d’améthyste', 'Geodrax spits amethyst shards'),
    'eclat_impact': (3, 'Un éclat se brise', 'A shard shatters'),
    'stalactite': (3, 'Une stalactite s’écrase', 'A stalactite crashes'),
    'eruption': (1, 'Des cristaux jaillissent du sol', 'Crystals burst from the ground'),
    'roulade': (1, 'Géodrax roule comme une avalanche', 'Geodrax rolls like an avalanche'),
    'rebond': (2, 'La géode rebondit', 'The geode bounces'),
    'chant': (1, 'La géode chante', 'The geode sings'),
    'pylone': (1, 'Un cristal résonnant surgit', 'A resonant crystal rises'),
    'pylone_brise': (1, 'Un cristal résonnant se brise', 'A resonant crystal shatters'),
    'pas': (4, 'Des pas de pierre font trembler la mine', 'Stone footsteps shake the mine'),
    'cri': (2, 'Géodrax gronde de douleur', 'Geodrax growls in pain'),
    'mort': (1, 'Géodrax s’effondre et se fige', 'Geodrax collapses and goes still'),
    'ambiance': (2, 'La géode bourdonne', 'The geode hums'),
}
FRAPPES = {'eveil': 2.5, 'griffes': 0.6, 'queue': 0.75, 'eclats': 0.75, 'rugissement': 1.0, 'eruption': 0.8, 'roulade': 0.6, 'chant': 1.2}

YEUX = stamp(['.KKKKKK..............KKKKKK.', 'KAAAamMK............KMmaAAAK', 'KAAamMMK............KMMmaAAK', '.KamMMK..............KMMmaK.',
              '..KKKK................KKKK..'], C_GEO, glow=GLOW_GEO, ay='t', dy=4)
DENTS = stamp(['q.q.q.q.q.q'], C_GEO, ay='t')
PATTES_AV = ['epaule_d', 'avant_bras_d', 'patte_d', 'epaule_g', 'avant_bras_g', 'patte_g']
PATTES_AR = ['cuisse_d', 'jarret_d', 'pied_d', 'cuisse_g', 'jarret_g', 'pied_g']
QUEUE = ['queue_0', 'queue_1', 'queue_2', 'masse']
CRISTAUX = ['cristal_0', 'cristal_1', 'cristal_2', 'cristal_d0', 'cristal_d1', 'cristal_d2', 'cristal_g0', 'cristal_g1', 'cristal_g2']
TETE = ['cou', 'tete', 'machoire']


def cluster(m, name, parent, base, h, w, tilt, small=2):
    """Grappe d'amethyste : grand prisme (pointe lumineuse) et petits prismes penches autour, sur un os incline."""
    x, y, z = base
    b = m.bone(name, (x, y, z), parent, rot=tilt)
    m.cube(b, f'{name}_prisme', (x - w / 2, y, z - w / 2), (w, h, w), AME, share=f'prisme_{w}_{h}')
    tw = max(2, w - 4)
    m.cube(b, f'{name}_pointe', (x - tw / 2, y + h, z - tw / 2), (tw, max(3, w // 2), tw), AME, deco={'*': [facets]}, share=f'pointe_{tw}')
    for k in range(small):
        a = (k * 2.3 + len(name)) % (2 * math.pi)
        sw = max(2, w // 2 - (k % 2) * 2)
        sh = int(h * (0.45 + 0.15 * (k % 2)))
        ox, oz = math.cos(a) * (w / 2 + 1), math.sin(a) * (w / 2 + 1)
        m.cube(b, f'{name}_petit_{k}', (x + ox - sw / 2, y - 1, z + oz - sw / 2), (sw, sh, sw), AME, share=f'petit_{sw}_{sh}',
               rot=(math.sin(a) * 28, 0, -math.cos(a) * 28), origin=(x + ox, y, z + oz))
    return b


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 56, -4), 'racine')
    # ---- corps : tronc massif et bas, ventre clair, poitrail cuirasse, flancs ouverts sur la geode
    m.cube(co, 'tronc', (-32, 32, -44), (64, 40, 82), ROCHE, deco={'sides': [geode_cracks(0.5)]})
    m.cube(co, 'ventre', (-27, 26, -38), (54, 8, 70), ROCHE_CLAIRE, deco={'sides': [strata(3)]})
    m.cube(co, 'poitrail', (-27, 30, -54), (54, 36, 11), ROCHE_FENDUE)
    for s, sx in (('d', 1), ('g', -1)):
        m.cube(co, f'flanc_{s}', (31 * sx - (4 if sx > 0 else 0), 40, -26), (4, 26, 44), CALCITE, deco={'east' if sx > 0 else 'west': [geode_inside]},
               share='flanc', mirror=sx < 0)
        m.cube(co, f'flanc_{s}_levre', (32 * sx - (3 if sx > 0 else 0), 37, -29), (3, 4, 50), ROCHE_SOMBRE, share='levre', mirror=sx < 0)
    cc = m.bone('coeur', (0, 48, -56), co)
    m.cube(cc, 'coeur_noyau', (-8, 40, -58), (16, 16, 3), AME, deco={'*': [heart]})
    m.cube(co, 'coeur_cage', (-11, 37, -57), (22, 22, 2), QUARTZ, deco={'north': [stamp(['q.........q', 'Q.........Q'], C_GEO, ay='t'),
                                                                                    stamp(['q.........q'], C_GEO, ay='b')]}, inflate=0.01)
    # ---- carapace : dome de geode en trois etages, grappes d'amethyste
    ca = m.bone('carapace', (0, 72, -4), co)
    m.cube(ca, 'dome_1', (-37, 70, -44), (74, 12, 84), ROCHE_FENDUE, deco={'up': [geode_cracks(1.2)]})
    m.cube(ca, 'dome_2', (-30, 82, -37), (60, 10, 70), ROCHE, deco={'up': [geode_cracks(1.0)]})
    m.cube(ca, 'dome_3', (-20, 92, -27), (40, 6, 50), ROCHE_SOMBRE)
    m.cube(ca, 'bord_avant', (-38, 68, -47), (76, 6, 5), ROCHE_SOMBRE,
           deco={'north': [stamp(['M..m..' * 12 + 'M'], C_GEO, glow=GLOW_GEO, ay='b')]})
    cluster(m, 'cristal_0', ca, (0, 97, -16), 46, 14, (-12, 0, 0), small=3)
    cluster(m, 'cristal_1', ca, (0, 97, 8), 36, 12, (12, 0, 0), small=3)
    cluster(m, 'cristal_2', ca, (0, 92, 28), 26, 8, (26, 0, 0), small=2)
    for s, sx in (('d', 1), ('g', -1)):
        cluster(m, f'cristal_{s}0', ca, (24 * sx, 86, -28), 28, 10, (-16, 0, -30 * sx), small=2)
        cluster(m, f'cristal_{s}1', ca, (27 * sx, 84, 2), 32, 10, (6, 0, -38 * sx), small=2)
        cluster(m, f'cristal_{s}2', ca, (21 * sx, 82, 28), 20, 8, (26, 0, -38 * sx), small=1)
    # ---- cou et tete : grosse tete basse et cuirassee, mufle de pierre, machoire a dents de quartz, cornes de cristal
    cou = m.bone('cou', (0, 52, -48), co)
    m.cube(cou, 'cou_cube', (-15, 38, -72), (30, 26, 26), ROCHE, deco={'sides': [strata(4)]})
    te = m.bone('tete', (0, 52, -70), cou)
    m.cube(te, 'crane', (-19, 44, -102), (38, 24, 32), ROCHE_CLAIRE, deco={'north': [YEUX], 'sides': [strata(5)]})
    m.cube(te, 'front', (-20, 66, -105), (40, 6, 18), QUARTZ, deco={'north': [stamp(['M.m.' * 10], C_GEO, glow=GLOW_GEO, ay='b')]})
    m.cube(te, 'mufle', (-14, 38, -114), (28, 16, 14), ROCHE_CLAIRE, deco={'north': [stamp(['KK........KK', 'Km........mK', 'KM........MK'], C_GEO, glow=GLOW_GEO, ay='t', dy=2)]})
    m.cube(te, 'gueule_haut', (-12, 37, -112), (24, 2, 36), CREUX, inflate=-0.01)
    m.cube(te, 'dents_haut', (-12, 35, -114), (24, 3, 2), QUARTZ, deco={'north': [DENTS]})
    ma = m.bone('machoire', (0, 42, -78), te)
    m.cube(ma, 'machoire_cube', (-15, 28, -112), (30, 10, 34), ROCHE_SOMBRE, deco={'sides': [strata(4)]})
    m.cube(ma, 'dents_bas', (-12, 37, -112), (24, 3, 2), QUARTZ, deco={'north': [stamp(['.q.q.q.q.q.q.'], C_GEO, ay='b')]})
    m.cube(ma, 'menton', (-8, 24, -108), (16, 5, 12), ROCHE, deco={'down': [geode_cracks(0.5)]})
    for s, sx in (('d', 1), ('g', -1)):                                  # defenses de cristal qui remontent de la machoire
        b = m.bone(f'defense_{s}', (13 * sx, 36, -108), ma, rot=(-28, 0, -30 * sx))
        m.cube(b, f'defense_{s}_base', (13 * sx - 3, 34, -111), (6, 10, 6), AME_SOMBRE, share='defense_base', mirror=sx < 0)
        m.cube(b, f'defense_{s}_pointe', (13 * sx - 2, 44, -110), (4, 9, 4), AME, deco={'*': [facets]}, share='defense_pointe', mirror=sx < 0)
    for s, sx in (('d', 1), ('g', -1)):
        b = m.bone(f'corne_{s}', (15 * sx, 68, -94), te, rot=(-34, 0, -36 * sx))
        m.cube(b, f'corne_{s}_base', (15 * sx - 6, 66, -100), (12, 18, 12), AME_SOMBRE, share='corne_base', mirror=sx < 0)
        m.cube(b, f'corne_{s}_milieu', (15 * sx - 4, 84, -98), (8, 16, 8), AME, share='corne_milieu', mirror=sx < 0)
        m.cube(b, f'corne_{s}_pointe', (15 * sx - 2, 100, -96), (4, 12, 4), AME, deco={'*': [facets]}, share='corne_pointe', mirror=sx < 0)
        m.cube(te, f'joue_{s}', (18 * sx - (6 if sx > 0 else 0), 40, -98), (6, 16, 20), ROCHE_FENDUE, share='joue', mirror=sx < 0)
    for k, (x, z, h) in enumerate(((-8, -94, 11), (0, -92, 15), (8, -94, 11))):
        b = m.bone(f'couronne_{k}', (x, 72, z), te, rot=(-24, 0, -x * 3))
        m.cube(b, f'couronne_{k}_cube', (x - 2, 72, z - 2), (5, h, 5), AME, share=f'couronne_{h}')
    # ---- pattes avant : epaule cuirassee ecartee, avant-bras epais, patte large a trois griffes de quartz
    for s, sx in (('d', 1), ('g', -1)):
        x = 36 * sx
        ep = m.bone(f'epaule_{s}', (x, 56, -32), co, rot=(0, 0, 18 * sx))
        m.cube(ep, f'epaule_{s}_cube', (x - 10, 30, -42), (20, 30, 20), ROCHE, deco={'sides': [strata(5)]}, share='epaule', mirror=sx < 0)
        m.cube(ep, f'epauliere_{s}', (x - 13, 52, -46), (26, 12, 28), ROCHE_FENDUE, share='epauliere', mirror=sx < 0)
        cluster(m, f'eclat_epaule_{s}', ep, (x + 5 * sx, 64, -34), 14, 6, (0, 0, -30 * sx), small=1)
        ab = m.bone(f'avant_bras_{s}', (x, 32, -34), ep, rot=(0, 0, -18 * sx))
        m.cube(ab, f'avant_bras_{s}_cube', (x - 9, 10, -43), (18, 24, 18), ROCHE, deco={'sides': [geode_cracks(0.7)]}, share='avant_bras', mirror=sx < 0)
        pa = m.bone(f'patte_{s}', (x, 10, -36), ab)
        m.cube(pa, f'patte_{s}_cube', (x - 12, 0, -52), (24, 11, 26), ROCHE_SOMBRE, share='patte', mirror=sx < 0)
        for k, dx in enumerate((-8, 0, 8)):
            m.cube(pa, f'griffe_{s}_{k}', (x + dx - 2, 0, -59), (5, 8, 8), QUARTZ, deco={'*': [claw]}, share='griffe',
                   rot=(-14, 0, 0), origin=(x + dx, 0, -52))
    # ---- pattes arriere : cuisse puissante ecartee, jarret, pied
    for s, sx in (('d', 1), ('g', -1)):
        x = 33 * sx
        cu = m.bone(f'cuisse_{s}', (x, 54, 22), co, rot=(0, 0, 14 * sx))
        m.cube(cu, f'cuisse_{s}_cube', (x - 12, 28, 9), (24, 30, 28), ROCHE, deco={'sides': [strata(5)]}, share='cuisse', mirror=sx < 0)
        ja = m.bone(f'jarret_{s}', (x, 30, 28), cu, rot=(0, 0, -14 * sx))
        m.cube(ja, f'jarret_{s}_cube', (x - 8, 9, 20), (16, 22, 16), ROCHE, deco={'sides': [geode_cracks(0.6)]}, share='jarret', mirror=sx < 0)
        pi = m.bone(f'pied_{s}', (x, 9, 26), ja)
        m.cube(pi, f'pied_{s}_cube', (x - 11, 0, 11), (22, 10, 24), ROCHE_SOMBRE, share='pied', mirror=sx < 0)
        for k, dx in enumerate((-6, 6)):
            m.cube(pi, f'griffe_ar_{s}_{k}', (x + dx - 2, 0, 6), (5, 7, 6), QUARTZ, deco={'*': [claw]}, share='griffe_ar')
    # ---- queue : trois segments qui s'affinent, cretes de cristal, masse de cristaux au bout
    q0 = m.bone('queue_0', (0, 52, 36), co)
    m.cube(q0, 'queue_0_cube', (-14, 38, 34), (28, 24, 30), ROCHE, deco={'sides': [strata(4)]})
    cluster(m, 'crete_0', q0, (0, 62, 48), 14, 6, (30, 0, 0), small=1)
    q1 = m.bone('queue_1', (0, 48, 62), q0)
    m.cube(q1, 'queue_1_cube', (-11, 36, 60), (22, 19, 28), ROCHE, deco={'sides': [geode_cracks(0.6)]})
    cluster(m, 'crete_1', q1, (0, 55, 74), 11, 4, (36, 0, 0), small=1)
    q2 = m.bone('queue_2', (0, 44, 86), q1)
    m.cube(q2, 'queue_2_cube', (-8, 34, 86), (16, 15, 24), ROCHE_SOMBRE)
    ms = m.bone('masse', (0, 41, 108), q2)
    m.cube(ms, 'masse_coeur', (-12, 29, 106), (24, 24, 24), ROCHE_FENDUE, deco={'sides': [geode_cracks(1.4)]})
    for k, (rx, rz, h) in enumerate(((0, 0, 22), (60, 0, 18), (-60, 0, 18), (0, 60, 18), (0, -60, 18), (90, 0, 15), (35, 40, 14), (35, -40, 14))):
        m.cube(ms, f'masse_pic_{k}', (-4, 52, 114), (8, h, 8), AME, deco={'up': [facets]}, share=f'masse_pic_{h}', rot=(rx, 0, rz), origin=(0, 41, 118))
    return m


COLORS = {'racine': 0, 'corps': 1, 'carapace': 1, 'coeur': 5, 'tete': 2, 'cou': 2, 'machoire': 2, 'masse': 4}


def animations(m):
    M, SC = ek.M, ek.SC
    L = 'linear'
    P = ek.key_poses
    ALL = PATTES_AV + PATTES_AR + QUEUE + TETE + ['corps', 'carapace']
    GLOW = ['coeur'] + CRISTAUX
    # garde : tete basse, epaules un peu ecartees, queue qui traine
    pose = {'tete': (-6, 0, 0), 'cou': (-4, 0, 0), 'queue_0': (-6, 0, 0), 'queue_1': (6, 0, 0), 'queue_2': (8, 0, 0), 'masse': (4, 0, 0),
            'epaule_d': (0, 0, 4), 'epaule_g': (0, 0, -4), 'patte_d': (0, 0, -4), 'patte_g': (0, 0, 4)}

    def tail_sway(a, dur, amp=10):
        ek.sway(a, QUEUE, dur, (amp * 0.6, amp, amp * 1.2, amp * 1.3), axis=1, phase_step=0.12, base=pose)

    def glow(a, frames):
        P(a, frames, 'scale', bones=GLOW)

    def all_crystals(v, heart=None):
        d = {c: SC(v) for c in CRISTAUX}
        d['coeur'] = SC(heart if heart is not None else v)
        return d

    # --- repos (3,2 s) : souffle lent (le dos se souleve), la tete balaie la mine, le coeur bat, la queue ondule
    a = m.anim('repos', 3.2, 'loop')
    P(a, [(0, pose), (0.8, M(pose, {'tete': (4, 16, 0), 'cou': (2, 6, 0)})), (1.6, M(pose, {'tete': (-4, 0, 0), 'machoire': (-6, 0, 0)})),
          (2.4, M(pose, {'tete': (4, -16, 0), 'cou': (2, -6, 0)})), (3.2, pose)], bones=TETE)
    P(a, [(0, {}), (1.6, {'carapace': (0, 1.2, 0)}), (3.2, {})], 'position', bones=['carapace'])
    glow(a, [(0, all_crystals(1)), (0.3, all_crystals(1, 1.25)), (0.6, all_crystals(1)), (1.9, all_crystals(1, 1.25)), (2.2, all_crystals(1)),
             (3.2, all_crystals(1))])
    tail_sway(a, 3.2, 8)

    # --- marche (1,6 s) : pas diagonaux lourds, le dos roule, la tete hoche
    a = m.anim('marche', 1.6, 'loop')
    fr, pr = [], []
    for i in range(9):
        ph = i / 8
        s, c = math.sin(2 * math.pi * ph), math.cos(2 * math.pi * ph)
        out = M(pose, {'epaule_d': (22 * s, 0, 0), 'avant_bras_d': (-16 * max(0.0, c), 0, 0), 'patte_d': (-6 * s, 0, 0),
                       'epaule_g': (-22 * s, 0, 0), 'avant_bras_g': (-16 * max(0.0, -c), 0, 0), 'patte_g': (6 * s, 0, 0),
                       'cuisse_d': (-20 * s, 0, 0), 'jarret_d': (14 * max(0.0, -c), 0, 0), 'pied_d': (6 * s, 0, 0),
                       'cuisse_g': (20 * s, 0, 0), 'jarret_g': (14 * max(0.0, c), 0, 0), 'pied_g': (-6 * s, 0, 0),
                       'corps': (0, 0, 3 * s), 'tete': (3 * c, -4 * s, 0), 'queue_0': (0, 8 * s, 0), 'queue_1': (0, 10 * s, 0),
                       'queue_2': (0, 12 * s, 0)})
        fr.append((1.6 * ph, out, 'catmullrom'))
        pr.append((1.6 * ph, {'corps': (0, -1.5 * abs(math.sin(2 * math.pi * ph)), 0)}, 'catmullrom'))
    P(a, fr, bones=ALL)
    P(a, pr, 'position', bones=['corps'])

    # --- eveil (3,6 s, frappe 2,5) : roule en boule a demi enfouie, ternie, cristaux rentres ; la geode se fend (secousses),
    #     les cristaux jaillissent, les pattes se deplient, il se dresse et rugit vers la voute, puis retombe en garde
    a = m.anim('eveil', 3.6, 'once')
    boule = {'corps': (-30, 0, 0), 'tete': (-60, 0, 0), 'cou': (-30, 0, 0), 'machoire': (0, 0, 0),
             'epaule_d': (40, 0, -30), 'avant_bras_d': (-110, 0, 0), 'patte_d': (60, 0, 0), 'epaule_g': (40, 0, 30), 'avant_bras_g': (-110, 0, 0),
             'patte_g': (60, 0, 0), 'cuisse_d': (60, 0, -20), 'jarret_d': (-120, 0, 0), 'pied_d': (60, 0, 0), 'cuisse_g': (60, 0, 20),
             'jarret_g': (-120, 0, 0), 'pied_g': (60, 0, 0), 'queue_0': (50, 30, 0), 'queue_1': (40, 40, 0), 'queue_2': (30, 40, 0), 'masse': (20, 0, 0)}
    tremble = [(0.9 + 0.12 * k, M(boule, {'corps': (0, 0, 3 if k % 2 else -3), 'carapace': (0, 2 if k % 2 else -2, 0)}), L) for k in range(6)]
    dresse = M(pose, {'corps': (24, 0, 0), 'cuisse_d': (-22, 0, 0), 'cuisse_g': (-22, 0, 0), 'jarret_d': (10, 0, 0), 'jarret_g': (10, 0, 0),
                      'epaule_d': (40, 0, 20), 'avant_bras_d': (-30, 0, 0), 'epaule_g': (40, 0, -20), 'avant_bras_g': (-30, 0, 0),
                      'tete': (10, 0, 0), 'cou': (6, 0, 0), 'queue_0': (10, 0, 0)})
    rugit = M(dresse, {'tete': (24, 0, 0), 'cou': (10, 0, 0), 'machoire': (-42, 0, 0), 'corps': (6, 0, 0)})
    vib = [(2.5 + 0.08 * k, M(rugit, {'tete': (0, 5 if k % 2 else -5, 0), 'corps': (0, 0, 1.5 if k % 2 else -1.5)}), L) for k in range(7)]
    P(a, [(0, boule)] + tremble + [(1.7, M(boule, {'corps': (10, 0, 0)})), (2.1, dresse), (2.35, M(rugit, {'machoire': (20, 0, 0)}))]
      + vib + [(3.2, M(pose, {'corps': (-4, 0, 0)}), L), (3.6, pose)], bones=ALL)
    P(a, [(0, {'corps': (0, -34, 0)}), (1.6, {'corps': (0, -30, 0)}), (2.1, {'corps': (0, 4, 4)}), (3.2, {'corps': (0, -2, 0)}, L), (3.6, {})],
      'position', bones=['corps'])
    glow(a, [(0, all_crystals(0.25, 0.4)), (0.9, all_crystals(0.25, 0.6)), (1.6, all_crystals(0.6, 1.0)), (2.1, all_crystals(1.25, 1.4)),
             (2.5, all_crystals(1.35, 1.6)), (3.1, all_crystals(1.0, 1.1)), (3.6, all_crystals(1))])

    # --- griffes (1,2 s, frappe 0,6) : se cabre sur les pattes arriere, ecarte les pattes avant et les abat ensemble
    a = m.anim('griffes', 1.2, 'once')
    cabre = M(pose, {'corps': (26, 0, 0), 'epaule_d': (70, 0, 14), 'avant_bras_d': (-30, 0, 0), 'epaule_g': (70, 0, -14), 'avant_bras_g': (-30, 0, 0),
                     'cuisse_d': (-24, 0, 0), 'cuisse_g': (-24, 0, 0), 'jarret_d': (12, 0, 0), 'jarret_g': (12, 0, 0), 'tete': (10, 0, 0),
                     'machoire': (-20, 0, 0), 'queue_0': (-30, 0, 0)})
    abat = M(pose, {'corps': (-8, 0, 0), 'epaule_d': (-20, 0, 6), 'avant_bras_d': (10, 0, 0), 'epaule_g': (-20, 0, -6), 'avant_bras_g': (10, 0, 0),
                    'cuisse_d': (10, 0, 0), 'cuisse_g': (10, 0, 0), 'tete': (-18, 0, 0), 'machoire': (-30, 0, 0), 'queue_0': (-12, 0, 0)})
    P(a, [(0, pose), (0.45, cabre), (0.6, abat, L), (0.72, M(abat, {'corps': (3, 0, 0)})), (0.9, abat), (1.2, pose)], bones=ALL)
    P(a, [(0, {}), (0.45, {'corps': (0, 10, 6)}), (0.6, {'corps': (0, -4, -6)}, L), (0.9, {'corps': (0, -4, -6)}), (1.2, {})], 'position', bones=['corps'])

    # --- queue (1,5 s, frappe 0,75) : tord le corps, ramene la queue, puis pivote d'un tour complet ; la masse fauche
    a = m.anim('queue', 1.5, 'once')
    arme = M(pose, {'corps': (0, 40, 0), 'tete': (0, -30, 0), 'queue_0': (0, -40, 0), 'queue_1': (0, -30, 0), 'queue_2': (0, -20, 0),
                    'epaule_d': (-10, 0, 0), 'cuisse_g': (14, 0, 0)})
    P(a, [(0, pose), (0.45, arme), (0.6, M(pose, {'corps': (0, -60, 0), 'queue_0': (0, 30, 0), 'queue_1': (0, 25, 0), 'queue_2': (0, 25, 0)}), L),
          (0.75, M(pose, {'corps': (0, -180, 0), 'queue_0': (0, 30, 0), 'queue_1': (0, 25, 0), 'queue_2': (0, 20, 0)}), L),
          (0.95, M(pose, {'corps': (0, -300, 0), 'queue_0': (0, 20, 0), 'queue_1': (0, 15, 0), 'queue_2': (0, 10, 0)}), L),
          (1.15, M(pose, {'corps': (0, -360, 0)}), L), (1.5, M(pose, {'corps': (0, -360, 0)}))], bones=ALL)
    P(a, [(0, {}), (0.45, {'corps': (0, -3, 0)}), (0.75, {'corps': (0, 2, 0)}), (1.15, {}), (1.5, {})], 'position', bones=['corps'])

    # --- eclats (1,3 s, frappe 0,75) : se tasse, le dos s'embrase (cristaux qui gonflent), puis se redresse d'un coup sec et
    #     crache l'eventail d'eclats
    a = m.anim('eclats', 1.3, 'once')
    tasse = M(pose, {'corps': (-10, 0, 0), 'tete': (-10, 0, 0), 'epaule_d': (14, 0, 10), 'epaule_g': (14, 0, -10), 'cuisse_d': (-14, 0, 0),
                     'cuisse_g': (-14, 0, 0)})
    crache = M(pose, {'corps': (8, 0, 0), 'tete': (16, 0, 0), 'machoire': (-46, 0, 0), 'cou': (6, 0, 0)})
    vib = [(0.3 + 0.07 * k, M(tasse, {'carapace': (0, 0, 2 if k % 2 else -2)}), L) for k in range(6)]
    P(a, [(0, pose)] + vib + [(0.75, crache, L), (0.95, M(crache, {'tete': (-4, 0, 0)})), (1.3, pose)], bones=ALL)
    glow(a, [(0, all_crystals(1)), (0.65, all_crystals(1.45, 1.5)), (0.8, all_crystals(0.9, 1.0), L), (1.3, all_crystals(1))])

    # --- rugissement (1,7 s, frappe 1,0) : leve la tete vers la voute, gonfle le poitrail et rugit (la mine tremble)
    a = m.anim('rugissement', 1.7, 'once')
    leve = M(pose, {'corps': (14, 0, 0), 'cou': (20, 0, 0), 'tete': (30, 0, 0), 'machoire': (-10, 0, 0), 'epaule_d': (10, 0, 10), 'epaule_g': (10, 0, -10)})
    rugit = M(leve, {'machoire': (-40, 0, 0), 'tete': (6, 0, 0)})
    vib = [(1.0 + 0.08 * k, M(rugit, {'tete': (0, 4 if k % 2 else -4, 0), 'corps': (0, 0, 2 if k % 2 else -2)}), L) for k in range(6)]
    P(a, [(0, pose), (0.6, leve), (0.9, M(rugit, {'machoire': (16, 0, 0)}))] + vib + [(1.5, rugit), (1.7, pose)], bones=ALL)
    glow(a, [(0, all_crystals(1)), (1.0, all_crystals(1.3, 1.5)), (1.7, all_crystals(1))])

    # --- eruption (1,5 s, frappe 0,8) : leve la patte avant droite tres haut et l'enfonce dans le sol devant lui
    a = m.anim('eruption', 1.5, 'once')
    leve = M(pose, {'corps': (14, -10, 0), 'epaule_d': (95, 0, 6), 'avant_bras_d': (-50, 0, 0), 'tete': (0, 20, 0), 'epaule_g': (10, 0, -10)})
    frappe = M(pose, {'corps': (-10, 8, 0), 'epaule_d': (-10, 0, 0), 'avant_bras_d': (-10, 0, 0), 'patte_d': (20, 0, 0), 'tete': (-20, -10, 0),
                      'machoire': (-30, 0, 0), 'epaule_g': (-10, 0, -10)})
    P(a, [(0, pose), (0.55, leve), (0.8, frappe, L), (0.95, M(frappe, {'corps': (3, 0, 0)})), (1.15, frappe), (1.5, pose)], bones=ALL)
    P(a, [(0, {}), (0.55, {'corps': (0, 6, 0)}), (0.8, {'corps': (0, -5, -4)}, L), (1.15, {'corps': (0, -5, -4)}), (1.5, {})], 'position', bones=['corps'])
    glow(a, [(0, all_crystals(1)), (0.8, all_crystals(1.3)), (1.5, all_crystals(1))])

    # --- roulade (2,4 s, frappe 0,6) : se roule en boule (pattes, tete et queue rentrees) et roule sur lui-meme
    a = m.anim('roulade', 2.4, 'once')
    roule = {k: v for k, v in boule.items() if k != 'corps'}
    frames = [(0, pose), (0.4, M(roule, {'corps': (-40, 0, 0)}))]
    for k in range(1, 8):
        frames.append((0.4 + 0.25 * k, M(roule, {'corps': (-40 - 90 * k, 0, 0)}), L))
    frames += [(2.15, M(pose, {'corps': (-720, 0, 0)}), L), (2.4, M(pose, {'corps': (-720, 0, 0)}))]
    P(a, frames, bones=ALL)
    P(a, [(0, {}), (0.4, {'corps': (0, -26, 0)}), (2.1, {'corps': (0, -26, 0)}), (2.4, {})], 'position', bones=['corps'])
    glow(a, [(0, all_crystals(1)), (0.4, all_crystals(0.8)), (2.1, all_crystals(0.8)), (2.4, all_crystals(1))])

    # --- chant (2,6 s, frappe 1,2) : plante les quatre pattes, baisse la tete, et tous ses cristaux grandissent en vibrant
    #     (le coeur s'embrase) ; trois battements qui envoient les ondes
    a = m.anim('chant', 2.6, 'once')
    plante = M(pose, {'corps': (-6, 0, 0), 'epaule_d': (0, 0, 16), 'epaule_g': (0, 0, -16), 'cuisse_d': (0, 0, 12), 'cuisse_g': (0, 0, -12),
                      'tete': (-24, 0, 0), 'cou': (-10, 0, 0), 'machoire': (-14, 0, 0), 'queue_0': (-10, 0, 0)})
    vib = [(0.5 + 0.1 * k, M(plante, {'carapace': (0, 0, 2.5 if k % 2 else -2.5), 'corps': (0, 0, 1 if k % 2 else -1)}), L) for k in range(18)]
    P(a, [(0, pose), (0.4, plante)] + vib + [(2.4, plante), (2.6, pose)], bones=ALL + ['carapace'])
    beats = []
    for k, t in enumerate((1.2, 1.6, 2.0)):
        beats += [(t - 0.12, all_crystals(1.35, 1.4)), (t, all_crystals(1.7, 2.0), L), (t + 0.15, all_crystals(1.35, 1.4))]
    glow(a, [(0, all_crystals(1)), (0.8, all_crystals(1.3, 1.3))] + beats + [(2.6, all_crystals(1))])

    # --- degats (0,5 s) : encaisse, la tete recule, les cristaux tremblent
    a = m.anim('degats', 0.5, 'once')
    choc = M(pose, {'corps': (6, 6, 3), 'tete': (14, -10, 4), 'machoire': (-20, 0, 0), 'carapace': (0, 0, 3)})
    P(a, [(0, pose), (0.08, choc, L), (0.25, M(choc, {'corps': (-4, -6, 0)})), (0.5, pose)], bones=ALL + ['carapace'])
    glow(a, [(0, all_crystals(1)), (0.08, all_crystals(0.85, 0.6), L), (0.25, all_crystals(1.1)), (0.5, all_crystals(1))])

    # --- mort (3,2 s, figee) : rugit de douleur, les pattes avant cedent, il s'affaisse sur le flanc ; cristaux et coeur
    #     s'eteignent, la roche se fige
    a = m.anim('mort', 3.2, 'hold')
    cri = M(pose, {'corps': (12, 0, 0), 'tete': (30, 0, 0), 'cou': (10, 0, 0), 'machoire': (-44, 0, 0)})
    cede = M(pose, {'corps': (-14, 0, 8), 'epaule_d': (-40, 0, 30), 'avant_bras_d': (60, 0, 0), 'epaule_g': (-40, 0, -20), 'avant_bras_g': (60, 0, 0),
                    'tete': (-20, 10, 0), 'machoire': (-20, 0, 0)})
    flanc = M(cede, {'corps': (-10, 0, 34), 'cuisse_d': (20, 0, 30), 'cuisse_g': (10, 0, 10), 'tete': (-10, 24, 20), 'queue_0': (0, 20, 0),
                     'queue_1': (0, 20, 0), 'queue_2': (0, 20, 0), 'machoire': (-10, 0, 0)})
    P(a, [(0, pose), (0.45, cri), (0.65, M(cri, {'tete': (0, 6, 0)})), (0.85, M(cri, {'tete': (0, -6, 0)})), (1.4, cede), (1.55, M(cede, {'corps': (4, 0, 0)})),
          (2.4, flanc), (2.55, M(flanc, {'corps': (0, 0, -3)})), (2.7, flanc), (3.2, flanc)], bones=ALL)
    P(a, [(0, {}), (0.45, {'corps': (0, 3, 0)}), (1.4, {'corps': (0, -12, -4)}), (2.4, {'corps': (0, -22, 0)}), (3.2, {'corps': (0, -22, 0)})], 'position',
      bones=['corps'])
    glow(a, [(0, all_crystals(1)), (0.5, all_crystals(1.3, 1.6)), (1.6, all_crystals(0.9, 0.7)), (2.6, all_crystals(0.75, 0.3)),
             (3.2, all_crystals(0.7, 0.15))])
