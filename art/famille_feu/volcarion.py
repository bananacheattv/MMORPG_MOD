# -*- coding: utf-8 -*-
"""Volcarion, le Coeur du Volcan : boss de la famille de feu (Djinnar, Magmasaure, Corbrase, Serpyre, Molossard). Titan de
basalte dresse, epaules massives couronnees de deux petits volcans qui crachent des flammes, cheminees dans le dos, coeur de
magma a nu dans une cage d'obsidienne au milieu de la poitrine, avant-bras enormes fendus de veines de lave, poings a terre
comme un gorille. Il tient dans la main droite un marteau d'obsidienne a tete de magma. Tete basse aux yeux blancs,
machoire de braise, deux grandes cornes d'obsidienne et une couronne de flammes ; barbe de feu.
Attaques : marteau (abat le marteau devant lui, le sol se fend), balayage (fauche tout autour de lui), meteores (leve le
poing au ciel : des boules de lave tombent sur des cercles annonces), coulee (poing au sol : une ligne de colonnes de feu
file vers la cible), appel (se frappe la poitrine et rugit : la famille de feu accourt), cataclysme (le coeur s'embrase,
il abat les deux poings : trois murs de flammes en anneau et des colonnes sous les joueurs)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import (C, GLOW, BASALTE, BASALTE_PLEIN, BASALTE_SOMBRE, MAGMA, MAGMA_SOMBRE, FLAMME, OBSI, LAITON, LAITON_SOMBRE,
                   CENDRE, P_MAGMA, P_BASALTE, ember_tip, flame_grad, brass_band, veins, scales, ember_edge)

KEY = 'volcarion'
TITLE = 'Volcarion, le Cœur du Volcan'
CLS = 'Volcarion'
ENTITY_CLASS = 'VolcarionEntity'
VISIBLE_BOX = (2.6, 4.8, 0)
VIEW_SCALE = 2.2
SHEET_SCALE = 1.3
GIF_SCALE = 1.4
NOMS = ('Volcarion, le Cœur du Volcan', 'Volcarion, Heart of the Volcano')
SONS = {
    'eveil': (1, 'Volcarion se réveille', 'Volcarion awakens'),
    'rugissement': (2, 'Volcarion rugit', 'Volcarion roars'),
    'marteau': (1, 'Le marteau de Volcarion s’abat', "Volcarion's hammer falls"),
    'fracas': (2, 'Le sol se fend', 'The ground cracks'),
    'balayage': (1, 'Le marteau fauche l’air', 'The hammer sweeps'),
    'meteores': (1, 'Volcarion appelle les météores', 'Volcarion calls meteors'),
    'meteore': (3, 'Un météore s’écrase', 'A meteor crashes'),
    'coulee': (1, 'Une coulée de feu file', 'A fire flow surges'),
    'poitrine': (1, 'Volcarion se frappe la poitrine', 'Volcarion beats its chest'),
    'cataclysme': (1, 'Le cœur du volcan explose', 'The volcano heart erupts'),
    'pas': (4, 'Des pas de titan font trembler le sol', 'Titanic footsteps shake the ground'),
    'cri': (2, 'Volcarion gronde de douleur', 'Volcarion growls in pain'),
    'mort': (1, 'Volcarion s’effondre et se fige', 'Volcarion collapses and cools'),
    'ambiance': (2, 'Le volcan gronde', 'The volcano rumbles'),
}
FRAPPES = {'eveil': 2.0, 'marteau': 0.8, 'balayage': 0.75, 'meteores': 1.1, 'coulee': 0.95, 'appel': 1.3, 'cataclysme': 1.6}

YEUX = stamp(['KKK....KKK', 'WWy....yWW', '.yo....oy.'], C, glow=GLOW, ay='t', dy=4)
BOUCHE = stamp(['K.K.K.K.K'], C, ay='b', dy=0)
CAGE = stamp(['v.v.v.v', 'v.v.v.v', 'v.v.v.v', 'v.v.v.v'], C, ay='c')

JAMBES = ['cuisse_d', 'tibia_d', 'pied_d', 'cuisse_g', 'tibia_g', 'pied_g']
BRAS = ['bras_d', 'avant_bras_d', 'main_d', 'bras_g', 'avant_bras_g', 'main_g']
CHEMINEES = ['cheminee_0', 'cheminee_1', 'cheminee_2']
FLAMMES = ['couronne', 'barbe', 'volcan_d', 'volcan_g']


def lava_mouth(f):
    for y in range(f.h):
        for x in range(f.w):
            f.px(x, y, P_MAGMA[4] if (x + y) % 3 else P_MAGMA[5], glow=True)


def core(f):
    """Coeur de magma : centre blanc, couronnes jaune puis orange, pulsations sombres."""
    cx, cy = (f.w - 1) / 2, (f.h - 1) / 2
    for y in range(f.h):
        for x in range(f.w):
            d = math.hypot((x - cx) / max(1, cx), (y - cy) / max(1, cy))
            c = P_MAGMA[6] if d < 0.35 else P_MAGMA[5] if d < 0.65 else P_MAGMA[4] if d < 0.9 else P_MAGMA[3]
            f.px(x, y, c, glow=True)


def plates(f):
    """Plaques de basalte : joints sombres et rivets de magma."""
    if not f.side or f.h < 5:
        return
    for y in range(4, f.h, 6):
        for x in range(f.w):
            f.px(x, y, P_BASALTE[0])
        for x in range(3, f.w - 1, 7):
            f.px(x, y - 1, P_MAGMA[3], glow=True)


def knuckles(f):
    """Phalanges : quatre bosses separees de fentes de lave."""
    if f.w < 8:
        return
    for x in range(f.w):
        if x % 4 == 0:
            for y in range(f.h):
                f.px(x, y, P_MAGMA[3], glow=True)


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 40, 0), 'racine')
    m.cube(co, 'bassin', (-12, 34, -8), (24, 12, 16), BASALTE, deco={'sides': [plates, veins(1.0)]})
    m.cube(co, 'ceinture', (-13, 40, -9), (26, 4, 18), LAITON, deco={'sides': [brass_band]})
    m.cube(co, 'boucle', (-3, 39.5, -10), (6, 5, 1), LAITON, deco={'north': [stamp(['bbbb', 'bYYb', 'bYYb', 'bbbb'], C, glow=GLOW, ay='c')]})
    m.cube(co, 'pagne', (-6, 26, -9.5), (12, 14, 2), OBSI, deco={'sides': [ember_edge]})
    # jambes : cuisse epaisse, genouillere d'obsidienne, tibia fendu de lave, pied large griffu
    for s, sx in (('d', 1), ('g', -1)):
        x = 8 * sx
        cu = m.bone(f'cuisse_{s}', (x, 38, 0), co)
        m.cube(cu, f'cuisse_{s}_cube', (x - 7, 22, -7), (14, 18, 14), BASALTE, deco={'sides': [plates]}, share='cuisse', mirror=sx < 0)
        ti = m.bone(f'tibia_{s}', (x, 23, 0), cu)
        m.cube(ti, f'tibia_{s}_cube', (x - 6, 7, -6), (12, 17, 12), BASALTE, deco={'sides': [veins(1.6)]}, share='tibia', mirror=sx < 0)
        m.cube(ti, f'genou_{s}', (x - 4, 19, -8), (8, 7, 3), OBSI, deco={'up': [ember_tip]}, share='genou', mirror=sx < 0)
        pi = m.bone(f'pied_{s}', (x, 7, 0), ti)
        m.cube(pi, f'pied_{s}_cube', (x - 7, 0, -10), (14, 7, 17), BASALTE_SOMBRE, deco={'sides': [veins(0.8)]}, share='pied', mirror=sx < 0)
        m.cube(pi, f'pied_{s}_griffes', (x - 7, 0, -12), (14, 3, 2), OBSI, deco={'north': [stamp(['vv..vv..vv..vv'], C)], 'up': [ember_tip]}, share='griffes_pied')
    # torse : ventre, poitrine enorme a plaques, coeur de magma dans sa cage d'obsidienne
    to = m.bone('torse', (0, 46, 0), co)
    m.cube(to, 'ventre', (-13, 46, -9), (26, 11, 18), BASALTE, deco={'sides': [plates, veins(1.2)]})
    m.cube(to, 'poitrine', (-19, 57, -12), (38, 21, 24), BASALTE, deco={'sides': [plates, veins(0.8)], 'up': [scales(3)]})
    m.cube(to, 'plastron_d', (6, 59, -13), (11, 16, 2), OBSI, deco={'north': [ember_edge]}, share='plastron')
    m.cube(to, 'plastron_g', (-17, 59, -13), (11, 16, 2), OBSI, deco={'north': [ember_edge]}, share='plastron', mirror=True)
    cc = m.bone('coeur', (0, 66, -13), to)
    m.cube(cc, 'coeur_cube', (-5, 61, -14), (10, 10, 2), MAGMA, deco={'*': [core]})
    m.cube(to, 'cage', (-6, 60, -15), (12, 12, 1), OBSI, deco={'north': [CAGE], 'south': [CAGE]})
    # cheminees dans le dos : petits volcans qui fument et crachent des flammes
    for i, (cx, h) in enumerate(((-9, 6), (0, 9), (9, 6))):
        b = m.bone(f'cheminee_{i}', (cx, 72, 13), to)
        m.cube(b, f'cheminee_{i}_base', (cx - 4, 70, 10), (8, h, 7), BASALTE_PLEIN, deco={'sides': [veins(2.0, (2, 5))]}, share=f'chem_base_{h}')
        m.cube(b, f'cheminee_{i}_bouche', (cx - 2.5, 70 + h, 11.5), (5, 2, 4), MAGMA, deco={'*': [ember_tip]}, share='chem_bouche')
    # cou et tete : tete basse et large, machoire de braise, cornes, couronne et barbe de flammes
    cou = m.bone('cou', (0, 77, -5), to)
    m.cube(cou, 'cou_cube', (-7, 75, -12), (14, 6, 12), BASALTE_PLEIN)
    te = m.bone('tete', (0, 80, -9), cou)
    m.cube(te, 'crane', (-8, 80, -19), (16, 14, 15), BASALTE, deco={'north': [YEUX], 'sides': [veins(1.4)], 'up': [scales(3)]})
    m.cube(te, 'front', (-9, 89, -20), (18, 3, 4), OBSI, deco={'north': [ember_edge]})
    m.cube(te, 'gueule_haut', (-6.5, 79.5, -19.5), (13, 1, 12), MAGMA, deco={'*': [lava_mouth]})
    ma = m.bone('machoire', (0, 81, -10), te)
    m.cube(ma, 'machoire_cube', (-7, 74, -20), (14, 6, 13), BASALTE_PLEIN, deco={'north': [BOUCHE]})
    m.cube(ma, 'gueule_bas', (-6.5, 79.5, -19.5), (13, 1, 11), MAGMA, deco={'*': [lava_mouth]})
    m.cube(ma, 'crocs', (-6.5, 80, -20.5), (13, 2, 1), OBSI, deco={'north': [stamp(['v.v.v.v.v.v.v'], C)]})
    ba = m.bone('barbe', (0, 75, -17), ma, rot=(10, 0, 0))
    m.cube(ba, 'barbe_cube', (-5, 67, -19), (10, 8, 4), FLAMME, deco={'sides': [flame_grad]})
    m.cube(ba, 'barbe_pointe', (-2, 62, -18.5), (4, 5, 3), FLAMME, deco={'*': [ember_tip]})
    for s, sx in (('d', 1), ('g', -1)):
        c = m.bone(f'corne_{s}', (7 * sx, 91, -12), te, rot=(-25, 0, -35 * sx))
        m.cube(c, f'corne_{s}_base', (7 * sx - 3, 91, -15), (6, 7, 6), OBSI, share='corne_base', mirror=sx < 0)
        m.cube(c, f'corne_{s}_milieu', (7 * sx - 2, 98, -14), (4, 7, 4), OBSI, deco={'sides': [veins(0.8, (2, 4))]}, share='corne_milieu', mirror=sx < 0)
        m.cube(c, f'corne_{s}_pointe', (7 * sx - 1, 105, -13), (2, 5, 2), MAGMA, deco={'*': [ember_tip]}, share='corne_pointe', mirror=sx < 0)
    cr = m.bone('couronne', (0, 94, -11), te)
    m.cube(cr, 'couronne_cube', (-6, 94, -16), (12, 5, 10), FLAMME, deco={'sides': [flame_grad]})
    m.cube(cr, 'couronne_haut', (-3, 99, -13), (6, 6, 6), FLAMME, deco={'sides': [flame_grad]})
    m.cube(cr, 'couronne_pointe', (-1, 105, -11), (2, 5, 2), FLAMME, deco={'*': [ember_tip]})
    # bras : epauliere-volcan, biceps, avant-bras enorme a bracelet de laiton, poing ; marteau dans la main droite
    for s, sx in (('d', 1), ('g', -1)):
        x = 23 * sx
        b = m.bone(f'bras_{s}', (x, 72, 0), to)
        m.cube(b, f'epauliere_{s}', (x - 9, 67, -10), (18, 12, 20), BASALTE_PLEIN, deco={'sides': [plates], 'up': [scales(3)]}, share='epauliere', mirror=sx < 0)
        m.cube(b, f'epauliere_{s}_bord', (x - 9.5, 66, -10.5), (19, 2, 21), OBSI, deco={'sides': [ember_edge]}, share='epauliere_bord')
        vo = m.bone(f'volcan_{s}', (x, 79, 0), b)
        m.cube(vo, f'volcan_{s}_cone', (x - 5, 79, -5), (10, 4, 10), BASALTE_SOMBRE, deco={'sides': [veins(2.0, (2, 4))]}, share='volcan_cone')
        m.cube(vo, f'volcan_{s}_bouche', (x - 3, 82.5, -3), (6, 1, 6), MAGMA, deco={'*': [ember_tip]}, share='volcan_bouche')
        m.cube(vo, f'volcan_{s}_flamme', (x - 2, 83, -2), (4, 6, 4), FLAMME, deco={'sides': [flame_grad]}, share='volcan_flamme')
        m.cube(b, f'biceps_{s}', (x - 6, 50, -6), (12, 18, 12), BASALTE, deco={'sides': [veins(1.0)]}, share='biceps', mirror=sx < 0)
        ab = m.bone(f'avant_bras_{s}', (x, 51, 0), b)
        m.cube(ab, f'avant_bras_{s}_cube', (x - 7, 33, -7), (14, 19, 14), BASALTE, deco={'sides': [veins(1.8)]}, share='avant_bras', mirror=sx < 0)
        m.cube(ab, f'bracelet_{s}', (x - 7.5, 44, -7.5), (15, 4, 15), LAITON_SOMBRE, deco={'sides': [brass_band]}, share='bracelet')
        mn = m.bone(f'main_{s}', (x, 33, 0), ab)
        m.cube(mn, f'poing_{s}', (x - 8, 20, -8), (16, 13, 16), BASALTE_SOMBRE, deco={'sides': [veins(0.6)]}, share='poing', mirror=sx < 0)
        m.cube(mn, f'phalanges_{s}', (x - 8, 20, -9), (16, 5, 2), OBSI, deco={'north': [knuckles], 'down': [ember_tip]}, share='phalanges')
    # marteau : manche d'obsidienne cercle de laiton, tete de basalte a coeur de magma, pointe arriere
    ma = m.bone('marteau', (23, 26, -2), 'main_d')
    m.cube(ma, 'manche', (21.5, 24.5, -40), (3, 3, 46), OBSI, deco={'sides': [veins(0.5, (2, 4))]})
    m.cube(ma, 'manche_bague', (21, 24, -12), (4, 4, 3), LAITON, share='bague')
    m.cube(ma, 'manche_bague_2', (21, 24, -30), (4, 4, 3), LAITON, share='bague')
    m.cube(ma, 'tete_marteau', (15, 16, -52), (16, 20, 13), BASALTE_PLEIN, deco={'sides': [plates, veins(1.4)]})
    m.cube(ma, 'tete_marteau_magma', (14.5, 22, -52.5), (17, 8, 14), MAGMA_SOMBRE, deco={'*': [veins(1.0)]})
    m.cube(ma, 'tete_marteau_frappe', (14, 15, -53), (18, 2, 14), OBSI, deco={'sides': [ember_edge], 'down': [ember_tip]})
    m.cube(ma, 'tete_marteau_haut', (17, 36, -50), (12, 3, 9), OBSI, deco={'up': [ember_tip]})
    return m


COLORS = {'racine': 0, 'corps': 1, 'torse': 1, 'coeur': 5, 'tete': 2, 'cou': 2, 'machoire': 2, 'marteau': 4, 'couronne': 3, 'barbe': 3,
          'cheminee_1': 5}


def animations(m):
    M, SC = ek.M, ek.SC
    L = 'linear'
    up = {'torse', 'tete', 'corps', 'cou', 'couronne'}      # os dresses : +X les penche en arriere ; poses ecrites en +X = en avant

    def P(a, frames, channel='rotation', **kw):
        if channel == 'rotation':
            frames = [(fr[0], {b: ((-v[0], v[1], v[2]) if b in up else v) for b, v in fr[1].items()}) + tuple(fr[2:]) for fr in frames]
        ek.key_poses(a, frames, channel, **kw)

    HEAD = ['cou', 'tete', 'machoire']
    ALL = JAMBES + BRAS + ['corps', 'torse', 'marteau'] + HEAD + FLAMMES
    # garde : penche en avant, bras pendants un peu ecartes, marteau tenu devant lui pointe vers le bas
    pose = {'torse': (10, 0, 0), 'tete': (-8, 0, 0), 'bras_d': (8, 0, 8), 'avant_bras_d': (28, 0, 0), 'main_d': (-30, 0, 0),
            'bras_g': (8, 0, -8), 'avant_bras_g': (20, 0, 0), 'cuisse_d': (-6, 0, 4), 'tibia_d': (-8, 0, 0), 'pied_d': (14, 0, 0),
            'cuisse_g': (-6, 0, -4), 'tibia_g': (-8, 0, 0), 'pied_g': (14, 0, 0)}

    def flames(a, dur):
        ek.sway(a, FLAMMES, dur / max(1, round(dur / 0.6)), (6, 8, 5, 5), axis=0, phase_step=0.25)
        P(a, [(0, {c: SC(1) for c in CHEMINEES})] + [(dur * (0.15 + 0.3 * i), M({c: SC(1) for c in CHEMINEES}, {CHEMINEES[i]: (0.25, 0.25, 0.25)}))
                                                     for i in range(3)] + [(dur, {c: SC(1) for c in CHEMINEES})], 'scale', bones=CHEMINEES)

    # --- repos (3,0 s) : respire lourdement (le coeur pulse), la tete balaie l'arene, les flammes dansent
    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, pose), (0.75, M(pose, {'tete': (4, 14, 0), 'torse': (-3, 4, 0)})), (1.5, M(pose, {'torse': (-4, 0, 0), 'machoire': (8, 0, 0)})),
          (2.25, M(pose, {'tete': (4, -14, 0), 'torse': (-3, -4, 0)})), (3.0, pose)], bones=ALL)
    P(a, [(0, {}), (1.5, {'corps': (0, 1.0, 0)}), (3.0, {})], 'position', bones=['corps'])
    P(a, [(0, {'coeur': SC(1)}), (0.4, {'coeur': SC(1.25)}), (0.7, {'coeur': SC(1)}), (1.9, {'coeur': SC(1.25)}), (2.2, {'coeur': SC(1)}),
          (3.0, {'coeur': SC(1)})], 'scale', bones=['coeur'])
    ek.sway(a, FLAMMES, 0.6, (6, 8, 5, 5), axis=0, phase_step=0.25)

    # --- marche (1,6 s) : pas de titan, le buste roule, les bras balancent, le marteau traine devant lui
    a = m.anim('marche', 1.6, 'loop')
    frames = []
    for i in range(9):
        ph = i / 8
        s, c = math.sin(2 * math.pi * ph), math.cos(2 * math.pi * ph)
        out = M(pose, {'cuisse_d': (-26 * s, 0, 0), 'tibia_d': (-26 * max(0.0, -c), 0, 0), 'pied_d': (10 * s, 0, 0),
                       'cuisse_g': (26 * s, 0, 0), 'tibia_g': (-26 * max(0.0, c), 0, 0), 'pied_g': (-10 * s, 0, 0),
                       'bras_d': (18 * s, 0, 0), 'bras_g': (-18 * s, 0, 0), 'torse': (0, 8 * s, 3 * s), 'tete': (0, -6 * s, -2 * s),
                       'corps': (0, -5 * s, 0)})
        frames.append((1.6 * ph, out, 'catmullrom'))
    P(a, frames, bones=ALL)
    P(a, [(1.6 * i / 8, {'corps': (0, -1.2 * abs(math.sin(2 * math.pi * i / 8)), 0)}, 'catmullrom') for i in range(9)], 'position', bones=['corps'])
    ek.sway(a, FLAMMES, 0.8, (6, 8, 5, 5), axis=0, phase_step=0.25)

    # --- eveil (3,0 s, frappe 2,0) : agenouille, eteint, tete basse ; le coeur se rallume, il se releve, ecarte les bras et
    #     rugit vers le ciel (les volcans des epaules et les cheminees crachent)
    a = m.anim('eveil', 3.0, 'once')
    dort = M(pose, {'corps': (20, 0, 0), 'torse': (30, 0, 0), 'tete': (30, 0, 0), 'cuisse_d': (-80, 0, 4), 'tibia_d': (-90, 0, 0), 'pied_d': (60, 0, 0),
                    'cuisse_g': (-20, 0, -4), 'tibia_g': (-100, 0, 0), 'pied_g': (30, 0, 0), 'bras_d': (30, 0, 10), 'avant_bras_d': (10, 0, 0),
                    'bras_g': (30, 0, -10), 'avant_bras_g': (10, 0, 0)})
    leve = M(pose, {'torse': (-10, 0, 0), 'tete': (-10, 0, 0)})
    rugit = M(pose, {'torse': (-24, 0, 0), 'tete': (-30, 0, 0), 'machoire': (40, 0, 0), 'bras_d': (40, 0, 70), 'avant_bras_d': (30, 0, 0),
                     'bras_g': (40, 0, -70), 'avant_bras_g': (30, 0, 0), 'corps': (-6, 0, 0)})
    vib = [(2.0 + 0.1 * k, M(rugit, {'torse': (0, 0, 2 if k % 2 else -2), 'tete': (0, 4 if k % 2 else -4, 0)}), L) for k in range(6)]
    P(a, [(0, dort), (0.8, dort), (1.5, leve), (1.85, M(rugit, {'machoire': (10, 0, 0)}))] + vib + [(2.7, rugit), (3.0, pose)], bones=ALL)
    P(a, [(0, {'corps': (0, -15, 2)}), (0.8, {'corps': (0, -15, 2)}), (1.5, {'corps': (0, 0, 0)}), (3.0, {})], 'position', bones=['corps'])
    P(a, [(0, {'coeur': SC(0.3), 'couronne': SC(0.1), 'barbe': SC(0.1), 'volcan_d': SC(0.2), 'volcan_g': SC(0.2)}),
          (0.8, {'coeur': SC(0.4), 'couronne': SC(0.1), 'barbe': SC(0.1), 'volcan_d': SC(0.2), 'volcan_g': SC(0.2)}),
          (1.6, {'coeur': SC(1.2), 'couronne': SC(0.8), 'barbe': SC(0.8), 'volcan_d': SC(0.9), 'volcan_g': SC(0.9)}),
          (2.0, {'coeur': SC(1.6), 'couronne': SC(1.5), 'barbe': SC(1.3), 'volcan_d': SC(1.6), 'volcan_g': SC(1.6)}),
          (2.7, {'coeur': SC(1.2), 'couronne': SC(1.2), 'barbe': SC(1.1), 'volcan_d': SC(1.2), 'volcan_g': SC(1.2)}),
          (3.0, {'coeur': SC(1), 'couronne': SC(1), 'barbe': SC(1), 'volcan_d': SC(1), 'volcan_g': SC(1)})], 'scale',
      bones=['coeur', 'couronne', 'barbe', 'volcan_d', 'volcan_g'])

    # --- marteau (1,4 s, frappe 0,8) : leve le marteau a deux mains au-dessus de la tete, cambre, puis l'abat devant lui
    a = m.anim('marteau', 1.4, 'once')
    leve = M(pose, {'bras_d': (165, -10, 10), 'avant_bras_d': (30, 0, 0), 'main_d': (10, 0, 0), 'bras_g': (160, 20, -10), 'avant_bras_g': (40, 0, 0),
                    'torse': (-18, 0, 0), 'tete': (-14, 0, 0), 'corps': (-4, 0, 0), 'cuisse_d': (-20, 0, 4), 'tibia_d': (-10, 0, 0),
                    'cuisse_g': (10, 0, -4), 'tibia_g': (-10, 0, 0)})
    abat = M(pose, {'bras_d': (75, -10, 6), 'avant_bras_d': (10, 0, 0), 'main_d': (-50, 0, 0), 'bras_g': (75, 20, -6), 'avant_bras_g': (20, 0, 0),
                    'torse': (24, 0, 0), 'tete': (-4, 0, 0), 'corps': (4, 0, 0), 'machoire': (24, 0, 0), 'cuisse_d': (-30, 0, 4), 'tibia_d': (-24, 0, 0),
                    'pied_d': (24, 0, 0), 'cuisse_g': (16, 0, -4), 'tibia_g': (-16, 0, 0)})
    P(a, [(0, pose), (0.5, leve), (0.65, M(leve, {'torse': (-6, 0, 0)})), (0.8, abat, L), (0.95, M(abat, {'torse': (4, 0, 0)})), (1.1, abat), (1.4, pose)],
      bones=ALL)
    P(a, [(0, {}), (0.5, {'corps': (0, 1, 2)}), (0.8, {'corps': (0, -4, -3)}, L), (1.1, {'corps': (0, -4, -3)}), (1.4, {})], 'position', bones=['corps'])
    flames(a, 1.4)

    # --- balayage (1,5 s, frappe 0,75) : tord le buste vers la droite, le marteau en arriere, puis fauche en grand arc
    a = m.anim('balayage', 1.5, 'once')
    arme = M(pose, {'torse': (0, -50, 0), 'corps': (0, -20, 0), 'tete': (0, 30, 0), 'bras_d': (80, 0, 60), 'avant_bras_d': (20, 0, 0), 'main_d': (-80, 0, 0),
                    'bras_g': (50, 0, -20), 'cuisse_d': (-10, 0, 10), 'cuisse_g': (10, 0, -10)})
    fauche = M(pose, {'torse': (10, 70, 0), 'corps': (0, 30, 0), 'tete': (0, -40, 0), 'bras_d': (80, 0, -30), 'avant_bras_d': (10, 0, 0), 'main_d': (-80, 0, 0),
                      'bras_g': (30, 0, -60), 'machoire': (20, 0, 0), 'cuisse_d': (10, 0, 6), 'cuisse_g': (-14, 0, -6)})
    P(a, [(0, pose), (0.5, arme), (0.62, M(arme, {'torse': (0, -10, 0)})), (0.75, M(fauche, {'torse': (0, -40, 0)}), L), (0.9, fauche, L),
          (1.1, fauche), (1.5, pose)], bones=ALL)
    flames(a, 1.5)

    # --- meteores (1,8 s, frappe 1,1) : leve le poing gauche au ciel, le coeur et les volcans s'embrasent, puis il rabat le
    #     bras vers le sol en rugissant
    a = m.anim('meteores', 1.8, 'once')
    ciel = M(pose, {'bras_g': (175, 0, -10), 'avant_bras_g': (5, 0, 0), 'main_g': (0, 0, 0), 'torse': (-20, 10, 0), 'tete': (-30, 0, 0),
                    'machoire': (20, 0, 0), 'bras_d': (20, 0, 30), 'corps': (-4, 0, 0)})
    rabat = M(pose, {'bras_g': (60, 0, -30), 'avant_bras_g': (0, 0, 0), 'torse': (20, -10, 0), 'tete': (0, 0, 0), 'machoire': (36, 0, 0),
                     'bras_d': (20, 0, 40), 'corps': (6, 0, 0)})
    vib = [(0.55 + 0.08 * k, M(ciel, {'bras_g': (0, 0, 3 if k % 2 else -3), 'torse': (0, 0, 2 if k % 2 else -2)}), L) for k in range(6)]
    P(a, [(0, pose), (0.45, ciel)] + vib + [(1.0, M(ciel, {'bras_g': (5, 0, 0)})), (1.1, rabat, L), (1.35, rabat), (1.8, pose)], bones=ALL)
    P(a, [(0, {'coeur': SC(1), 'volcan_d': SC(1), 'volcan_g': SC(1)}), (0.5, {'coeur': SC(1.3), 'volcan_d': SC(1.3), 'volcan_g': SC(1.3)}),
          (1.0, {'coeur': SC(1.6), 'volcan_d': SC(1.8), 'volcan_g': SC(1.8)}), (1.15, {'coeur': SC(0.9), 'volcan_d': SC(1.0), 'volcan_g': SC(1.0)}, L),
          (1.8, {'coeur': SC(1), 'volcan_d': SC(1), 'volcan_g': SC(1)})], 'scale', bones=['coeur', 'volcan_d', 'volcan_g'])

    # --- coulee (1,6 s, frappe 0,95) : arme le poing gauche en arriere, pose un genou et l'enfonce dans le sol devant lui
    a = m.anim('coulee', 1.6, 'once')
    arme = M(pose, {'bras_g': (-40, 0, -20), 'avant_bras_g': (40, 0, 0), 'torse': (0, 30, 0), 'tete': (0, -20, 0), 'corps': (0, 10, 0)})
    frappe = M(pose, {'bras_g': (80, 10, -6), 'avant_bras_g': (0, 0, 0), 'main_g': (-20, 0, 0), 'torse': (28, -20, 0), 'tete': (-14, 10, 0),
                      'machoire': (30, 0, 0), 'corps': (8, -10, 0), 'cuisse_d': (-70, 0, 6), 'tibia_d': (-60, 0, 0), 'pied_d': (50, 0, 0),
                      'cuisse_g': (30, 0, -6), 'tibia_g': (-90, 0, 0), 'pied_g': (40, 0, 0), 'bras_d': (30, 0, 40)})
    P(a, [(0, pose), (0.6, arme), (0.8, M(arme, {'bras_g': (-10, 0, 0)})), (0.95, frappe, L), (1.15, M(frappe, {'torse': (4, 0, 0)})), (1.3, frappe),
          (1.6, pose)], bones=ALL)
    P(a, [(0, {}), (0.6, {'corps': (0, 1, 0)}), (0.95, {'corps': (0, -9, -3)}, L), (1.3, {'corps': (0, -9, -3)}), (1.6, {})], 'position', bones=['corps'])
    flames(a, 1.6)

    # --- appel (2,2 s, frappe 1,3) : se frappe trois fois la poitrine des deux poings, puis rugit au ciel bras ouverts
    a = m.anim('appel', 2.2, 'once')
    frappe_g = M(pose, {'bras_d': (70, -50, 0), 'avant_bras_d': (90, 0, 0), 'bras_g': (40, 30, -30), 'torse': (-8, 0, 0), 'tete': (-10, 0, 0)})
    frappe_d = M(pose, {'bras_g': (70, 50, 0), 'avant_bras_g': (90, 0, 0), 'bras_d': (40, -30, 30), 'torse': (-8, 0, 0), 'tete': (-10, 0, 0)})
    rugit = M(pose, {'torse': (-26, 0, 0), 'tete': (-34, 0, 0), 'machoire': (44, 0, 0), 'bras_d': (60, 0, 80), 'avant_bras_d': (20, 0, 0),
                     'bras_g': (60, 0, -80), 'avant_bras_g': (20, 0, 0), 'corps': (-6, 0, 0)})
    vib = [(1.3 + 0.1 * k, M(rugit, {'torse': (0, 0, 2 if k % 2 else -2), 'tete': (0, 5 if k % 2 else -5, 0)}), L) for k in range(6)]
    P(a, [(0, pose), (0.25, frappe_g, L), (0.45, frappe_d, L), (0.65, frappe_g, L), (0.85, frappe_d, L), (1.15, M(rugit, {'machoire': (10, 0, 0)}))]
      + vib + [(2.0, rugit), (2.2, pose)], bones=ALL)
    P(a, [(0, {'coeur': SC(1)}), (0.25, {'coeur': SC(1.3)}), (0.35, {'coeur': SC(1)}), (0.45, {'coeur': SC(1.3)}), (0.55, {'coeur': SC(1)}),
          (0.65, {'coeur': SC(1.3)}), (0.75, {'coeur': SC(1)}), (1.3, {'coeur': SC(1.5)}), (2.2, {'coeur': SC(1)})], 'scale', bones=['coeur'])
    flames(a, 2.2)

    # --- cataclysme (2,6 s, frappe 1,6) : leve les deux poings, le coeur s'embrase (il tremble), et les abat sur le sol en
    #     s'accroupissant ; reste plie un instant pendant que les anneaux partent
    a = m.anim('cataclysme', 2.6, 'once')
    leve = M(pose, {'bras_d': (170, 0, 20), 'avant_bras_d': (30, 0, 0), 'bras_g': (170, 0, -20), 'avant_bras_g': (30, 0, 0), 'torse': (-22, 0, 0),
                    'tete': (-26, 0, 0), 'machoire': (30, 0, 0), 'corps': (-6, 0, 0)})
    abat = M(pose, {'bras_d': (70, 0, 10), 'avant_bras_d': (0, 0, 0), 'main_d': (-40, 0, 0), 'bras_g': (70, 0, -10), 'avant_bras_g': (0, 0, 0),
                    'torse': (30, 0, 0), 'tete': (-10, 0, 0), 'machoire': (40, 0, 0), 'corps': (8, 0, 0), 'cuisse_d': (-60, 0, 10), 'tibia_d': (-60, 0, 0),
                    'pied_d': (40, 0, 0), 'cuisse_g': (-60, 0, -10), 'tibia_g': (-60, 0, 0), 'pied_g': (40, 0, 0)})
    vib = [(0.7 + 0.1 * k, M(leve, {'torse': (0, 0, 3 if k % 2 else -3), 'bras_d': (0, 0, 4 if k % 2 else -4), 'bras_g': (0, 0, -4 if k % 2 else 4)}), L)
           for k in range(8)]
    P(a, [(0, pose), (0.6, leve)] + vib + [(1.5, M(leve, {'torse': (-6, 0, 0)})), (1.6, abat, L), (1.8, M(abat, {'torse': (4, 0, 0)})), (2.2, abat),
                                         (2.6, pose)], bones=ALL)
    P(a, [(0, {}), (0.6, {'corps': (0, 2, 0)}), (1.5, {'corps': (0, 3, 0)}), (1.6, {'corps': (0, -10, -2)}, L), (2.2, {'corps': (0, -10, -2)}), (2.6, {})],
      'position', bones=['corps'])
    P(a, [(0, {'coeur': SC(1), 'couronne': SC(1), 'volcan_d': SC(1), 'volcan_g': SC(1)}),
          (0.7, {'coeur': SC(1.4), 'couronne': SC(1.3), 'volcan_d': SC(1.4), 'volcan_g': SC(1.4)}),
          (1.5, {'coeur': SC(2.0), 'couronne': SC(1.7), 'volcan_d': SC(2.0), 'volcan_g': SC(2.0)}),
          (1.65, {'coeur': SC(0.9), 'couronne': SC(1.0), 'volcan_d': SC(1.0), 'volcan_g': SC(1.0)}, L),
          (2.6, {'coeur': SC(1), 'couronne': SC(1), 'volcan_d': SC(1), 'volcan_g': SC(1)})], 'scale', bones=['coeur', 'couronne', 'volcan_d', 'volcan_g'])

    # --- degats (0,5 s) : encaisse, le buste recule, le coeur vacille
    a = m.anim('degats', 0.5, 'once')
    choc = M(pose, {'torse': (-14, 8, 6), 'tete': (-16, -12, 6), 'bras_d': (-10, 0, 20), 'bras_g': (-10, 0, -20), 'corps': (-4, 0, 0), 'machoire': (20, 0, 0)})
    P(a, [(0, pose), (0.08, choc, L), (0.22, M(choc, {'torse': (6, 0, -4)})), (0.5, pose)], bones=ALL)
    P(a, [(0, {'coeur': SC(1)}), (0.08, {'coeur': SC(0.6)}, L), (0.25, {'coeur': SC(1.2)}), (0.5, {'coeur': SC(1)})], 'scale', bones=['coeur'])

    # --- mort (3,0 s, figee) : rugit de douleur, tombe a genoux, lache le marteau, s'effondre en avant sur les poings ;
    #     le coeur et les flammes s'eteignent, il se fige en pierre
    a = m.anim('mort', 3.0, 'hold')
    cri = M(pose, {'torse': (-26, 0, 0), 'tete': (-34, 0, 0), 'machoire': (44, 0, 0), 'bras_d': (60, -30, 40), 'avant_bras_d': (70, 0, 0),
                   'bras_g': (60, 30, -40), 'avant_bras_g': (70, 0, 0)})
    genoux = M(pose, {'corps': (10, 0, 0), 'torse': (10, 0, 6), 'tete': (20, 0, 0), 'cuisse_d': (-90, 0, 6), 'tibia_d': (-90, 0, 0), 'pied_d': (60, 0, 0),
                      'cuisse_g': (-90, 0, -6), 'tibia_g': (-90, 0, 0), 'pied_g': (60, 0, 0), 'bras_d': (10, 0, 30), 'main_d': (40, 0, 0),
                      'bras_g': (10, 0, -20)})
    tombe = M(genoux, {'corps': (40, 0, 0), 'torse': (36, 0, 8), 'tete': (14, 16, 10), 'bras_d': (70, 0, 30), 'avant_bras_d': (10, 0, 0), 'main_d': (60, 0, 0),
                       'bras_g': (80, 0, -20), 'avant_bras_g': (10, 0, 0), 'machoire': (20, 0, 0)})
    P(a, [(0, pose), (0.4, cri), (0.6, M(cri, {'torse': (0, 0, 6)})), (0.8, M(cri, {'torse': (0, 0, -6)})), (1.3, genoux), (1.45, M(genoux, {'torse': (8, 0, 0)})),
          (2.2, tombe), (2.35, M(tombe, {'torse': (-6, 0, 0)})), (2.5, tombe), (3.0, tombe)], bones=ALL)
    P(a, [(0, {}), (0.4, {'corps': (0, 1, 0)}), (1.3, {'corps': (0, -16, 0)}), (2.2, {'corps': (0, -20, -4)}), (3.0, {'corps': (0, -20, -4)})], 'position',
      bones=['corps'])
    P(a, [(0, {'coeur': SC(1), 'couronne': SC(1), 'barbe': SC(1), 'volcan_d': SC(1), 'volcan_g': SC(1)}),
          (0.5, {'coeur': SC(1.5), 'couronne': SC(1.3), 'barbe': SC(1.2), 'volcan_d': SC(1.4), 'volcan_g': SC(1.4)}),
          (2.0, {'coeur': SC(0.5), 'couronne': SC(0.4), 'barbe': SC(0.4), 'volcan_d': SC(0.4), 'volcan_g': SC(0.4)}),
          (3.0, {'coeur': SC(0.2), 'couronne': SC(0.05), 'barbe': SC(0.05), 'volcan_d': SC(0.05), 'volcan_g': SC(0.05)})], 'scale',
      bones=['coeur', 'couronne', 'barbe', 'volcan_d', 'volcan_g'])
