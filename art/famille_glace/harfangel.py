# -*- coding: utf-8 -*-
"""Harfangel : harfang des neiges geant de la famille des glaces (creature originale). Corps rond au plumage blanc barre de
petites taches d'ardoise, grosse tete ronde au disque facial, yeux de givre lumineux, bec crochu sombre, couronne de cristaux
de glace en guise d'aigrettes, larges ailes arrondies dont les remiges se terminent par des pointes de givre, pattes
emplumees aux serres de glace. Vole. Attaques : pique serres en avant (moyenne portee), bourrasque (claque des ailes vers
l'avant : rafale de neige qui repousse et glace, courte et moyenne portee), regard boreal (tourne la tete, ses yeux
s'embrasent et un voile d'aurore se deploie : quiconque le regarde a l'eclat est pris dans la glace, longue portee)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import (C, GLOW, P_FOURRURE_SOMBRE, FOURRURE, FOURRURE_DOS, FOURRURE_SOMBRE, PEAU, GLACE, GIVRE,
                   fur, fringe, frost_top, crystal, frost_tip)

KEY = 'harfangel'
TITLE = 'Harfangel'
CLS = 'Harfangel'
ENTITY_CLASS = 'HarfangelEntity'
VISIBLE_BOX = (3.0, 1.4, 0)
VIEW_SCALE = 4.5
SHEET_SCALE = 2.6
GIF_SCALE = 2.6
NOMS = ('Harfangel', 'Harfangel')
SONS = {
    'battement': (4, 'Des ailes battent', 'Wings flap'),
    'hululement': (2, 'Le Harfangel hulule', 'Harfangel hoots'),
    'pique': (1, 'Le Harfangel pique', 'Harfangel dives'),
    'serres': (2, 'Des serres de glace frappent', 'Ice talons strike'),
    'bourrasque': (1, 'Une bourrasque de neige souffle', 'A snow gust blows'),
    'regard': (1, 'Les yeux du Harfangel s\'embrasent', 'Harfangel\'s eyes flare'),
    'gel': (1, 'Quelque chose est pris dans la glace', 'Something is frozen solid'),
    'cri': (2, 'Le Harfangel crie', 'Harfangel screeches'),
    'mort': (1, 'Le Harfangel s\'abat', 'Harfangel crashes'),
    'ambiance': (2, 'Le Harfangel hulule doucement', 'Harfangel hoots softly'),
}
FRAPPES = {'plongeon': 0.9, 'bourrasque': 0.7, 'regard': 1.5}

AILES = ['aile_d', 'aile_g', 'avant_aile_d', 'avant_aile_g', 'main_d', 'main_g']
JAMBES = ['jambe_d', 'jambe_g', 'serre_d', 'serre_g']
YEUX = stamp(['GGGG', 'GKKG', 'GKKG', 'GGGG'], C, glow=GLOW)
BEC = stamp(['k', 'K'], C, ay='b', dy=0)


def bars(seed=0, dense=11):
    """Plumage de harfang : petites taches d'ardoise en rangees decalees sur les grandes faces et les flancs."""
    def d(f):
        for j in range(f.h):
            for i in range(f.w):
                if (i * 3 + (j // 2) * 5 + seed) % dense == 0 and j % 3 != 2:
                    f.px(i, j, P_FOURRURE_SOMBRE[3])
                    if i + 1 < f.w:
                        f.px(i + 1, j, P_FOURRURE_SOMBRE[4])
    return d


def feather(tip_z, seed=0, spots=True):
    """Plume plate : bout arrondi et effile (texels decoupes vers tip_z), taches d'ardoise, rachis clair."""
    def d(f):
        if f.side:
            return
        for j in range(f.h):
            for i in range(f.w):
                _, _, z = f.world(i, j)
                left = abs(tip_z - z)
                edge = min(i, f.w - 1 - i)
                if left < 1.0 + (1.2 if edge == 0 else 0.0) + (0.8 if (i + seed) % 3 == 0 else 0.0):
                    f.clear(i, j)
                elif spots and (i * 5 + j * 3 + seed) % 13 == 0:
                    f.px(i, j, P_FOURRURE_SOMBRE[2])
                elif i == f.w // 2:
                    f.px(i, j, (236, 243, 250))
    return d


def facial(f):
    """Disque facial : anneau de plumes plus sombres autour du visage, front tachete."""
    if f.name != 'north':
        return
    cx, cy = (f.w - 1) / 2, f.h * 0.58
    for j in range(f.h):
        for i in range(f.w):
            r = math.hypot((i - cx) / (f.w * 0.5), (j - cy) / (f.h * 0.55))
            if 0.86 < r < 1.02:
                f.px(i, j, P_FOURRURE_SOMBRE[4])
            elif j < 3 and (i * 3 + j) % 5 == 0:
                f.px(i, j, P_FOURRURE_SOMBRE[3])


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 18, 0), 'racine')
    m.cube(co, 'ventre_bas', (-7.5, 7, -6.5), (15, 6, 13), FOURRURE, deco={'sides': [bars(0, 19), fringe(2)]})
    m.cube(co, 'tronc', (-9.5, 12, -8), (19, 10, 16), FOURRURE, deco={'sides': [bars(2, 17), fur()]})
    m.cube(co, 'epaules', (-8.5, 21, -7.5), (17, 6, 15), FOURRURE_DOS, deco={'*': [bars(3, 13)]})
    m.cube(co, 'poitrail', (-7, 9, -9.5), (14, 15, 2), FOURRURE, deco={'sides': [fur(), fringe(2)]})
    # queue : eventail de cinq plumes
    q = m.bone('queue', (0, 11, 7), co, rot=(-12, 0, 0))
    for i, a in enumerate((-28, -14, 0, 14, 28)):
        m.cube(q, f'plume_queue_{i}', (-2.5, 10.5, 7), (5, 1, 12), FOURRURE, deco={'*': [feather(19, i)]}, rot=(0, a, 0), origin=(0, 11, 7))
    # tete ronde, disque facial, yeux de givre, bec, couronne de cristaux
    te = m.bone('tete', (0, 26, -1), co)
    m.cube(te, 'crane', (-9.5, 26, -8.5), (19, 12, 15), FOURRURE, deco={'north': [facial], 'sides': [bars(5, 19)], 'up': [frost_top]})
    m.cube(te, 'calotte', (-8, 38, -7), (16, 2, 12), FOURRURE, deco={'*': [bars(1, 11)], 'up': [frost_top]})
    m.cube(te, 'joues', (-8.5, 26, -9.5), (17, 5, 1), FOURRURE, deco={'north': [fur()]})
    m.cube(te, 'bec', (-1.5, 28, -11), (3, 4, 2), PEAU, deco={'north': [BEC]})
    m.cube(te, 'bec_crochet', (-1, 27, -11.5), (2, 2, 1), PEAU)
    m.cube(te, 'sourcils', (-7, 35, -9.1), (14, 1, 1), GIVRE, deco={'*': [frost_tip]})
    ye = m.bone('yeux', (0, 33, -9), te)
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(ye, f'oeil_{side}', (2 * sx - (0 if sx > 0 else 4), 31, -9.7), (4, 4, 1), GIVRE, deco={'north': [YEUX]}, share='oeil')
    ai = m.bone('aigrettes', (0, 39, -2), te)
    for i, (x, h, rz, rx) in enumerate(((-5, 6, 28, -12), (-2.5, 4, 12, -20), (2.5, 4, -12, -20), (5, 6, -28, -12), (0, 3, 0, -30))):
        m.cube(ai, f'aigrette_{i}', (x - 1, 38.5, -4), (2, h, 2), GLACE, deco={'*': [crystal]}, rot=(rx, 0, rz), origin=(x, 39, -3))
    # ailes : bras, avant-bras, main ; couvertures tachetees, secondaires larges, primaires a pointe de givre
    for side, sx in (('d', 1), ('g', -1)):
        x0 = 8 * sx
        a = m.bone(f'aile_{side}', (x0, 23, -3), co, rot=(0, 0, 4 * sx))
        m.cube(a, f'bras_{side}', ((x0 if sx > 0 else x0 - 12), 21.5, -5.5), (12, 3, 5), FOURRURE, deco={'*': [bars(2, 7)]}, share='bras_h', mirror=sx < 0)
        m.cube(a, f'couverture_{side}', ((x0 if sx > 0 else x0 - 12), 22, -2), (12, 1, 13), FOURRURE, deco={'*': [feather(11.5, 2)]},
               share=None, mirror=sx < 0)
        x1 = x0 + 12 * sx
        b = m.bone(f'avant_aile_{side}', (x1, 23, -3), a, rot=(0, 0, -6 * sx))
        m.cube(b, f'avant_bras_{side}', ((x1 if sx > 0 else x1 - 14), 22, -5), (14, 2, 4), FOURRURE, deco={'*': [bars(4, 7)]}, share='avbras_h', mirror=sx < 0)
        m.cube(b, f'couverture2_{side}', ((x1 if sx > 0 else x1 - 14), 22.5, -2), (14, 1, 9), FOURRURE_DOS, deco={'*': [feather(7.5, 6)]},
               share=None, mirror=sx < 0)
        for i in range(5):
            xf = x1 + (0.3 + 2.8 * i) * sx
            m.cube(b, f'secondaire_{side}_{i}', ((xf if sx > 0 else xf - 3), 22, -2), (3, 1, 21 - i), FOURRURE,
                   deco={'*': [feather(19 - i, i + 3)]}, share=None, mirror=sx < 0)
        x2 = x1 + 14 * sx
        h = m.bone(f'main_{side}', (x2, 23, -3), b, rot=(0, 0, 4 * sx))
        m.cube(h, f'main_{side}_os', ((x2 if sx > 0 else x2 - 9), 22, -4.5), (9, 2, 3), FOURRURE, share='main_h', mirror=sx < 0)
        for i in range(5):
            xp = x2 + (1 + 2.0 * i) * sx
            ang = (4 + 12 * i) * sx
            m.cube(h, f'primaire_{side}_{i}', (xp - 1.5, 22, -3), (3, 1, 20), FOURRURE, deco={'*': [feather(17.5, i + 7)]},
                   rot=(0, ang, 0), origin=(xp, 22.5, -3), share=None)
            m.cube(h, f'primaire_{side}_{i}_givre', (xp - 1, 22, 16), (2, 1, 3), GIVRE, deco={'*': [frost_tip]},
                   rot=(0, ang, 0), origin=(xp, 22.5, -3), share='remige_givre')
    # pattes emplumees, serres de glace
    for side, sx in (('d', 1), ('g', -1)):
        x = 4 * sx
        j = m.bone(f'jambe_{side}', (x, 9, 1), co)
        m.cube(j, f'jambe_{side}_cube', (x - 2.5, 3, -1.5), (5, 6, 5), FOURRURE, deco={'sides': [fur(), fringe(1)]}, share='jambe_h', mirror=sx < 0)
        s = m.bone(f'serre_{side}', (x, 3, 1), j)
        m.cube(s, f'serre_{side}_pied', (x - 2, 1, -2), (4, 2, 4), FOURRURE_SOMBRE, share='pied_h')
        for k, dx in enumerate((-2, -0.5, 1)):
            m.cube(s, f'serre_{side}_griffe_{k}', (x + dx, -1, -2.5), (1, 3, 1), GIVRE, deco={'*': [frost_tip]}, share='griffe_h')
        m.cube(s, f'serre_{side}_ergot', (x - 0.5, -0.5, 2), (1, 2, 1), GIVRE, deco={'*': [frost_tip]}, share='ergot_h')
    return m


COLORS = {'racine': 0, 'corps': 1, 'tete': 2, 'yeux': 5, 'aigrettes': 5, 'queue': 3, 'aile_d': 4, 'aile_g': 4}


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
    fold = 18 * max(0.0, math.sin(2 * math.pi * ph))
    return wings(mid + amp * c, fold, 0, 12 * (lag - c))


def animations(m):
    P, M, SC = ek.key_poses, ek.M, ek.SC
    L = 'linear'
    WB = AILES + JAMBES + ['corps', 'queue', 'tete']

    # --- repos (1,0 s) : vol stationnaire, battements amples et silencieux, la tete reste immobile (stabilisee), serres pendantes
    a = m.anim('repos', 1.0, 'loop')
    frames = []
    for i in range(9):
        ph = i / 8
        frames.append((1.0 * ph, M(flap(ph, 44, 8), {'corps': (10, 0, 0), 'tete': (-10 + 3 * math.cos(2 * math.pi * ph), 0, 0),
                                                       'jambe_d': (12, 0, 0), 'jambe_g': (12, 0, 0), 'queue': (6 * math.cos(2 * math.pi * ph), 0, 0)}),
                       'catmullrom'))
    P(a, frames, bones=WB)
    P(a, [(1.0 * i / 8, {'corps': (0, -1.8 * math.cos(2 * math.pi * (i / 8 - 0.25)), 0), 'tete': (0, 1.8 * math.cos(2 * math.pi * (i / 8 - 0.25)), 0)},
           'catmullrom') for i in range(9)], 'position', bones=['corps', 'tete'])

    # --- vol (1,6 s) : plane ailes deployees, deux battements souples, regard fixe devant
    a = m.anim('vol', 1.6, 'loop')
    frames = []
    for i in range(17):
        ph = i / 16
        pose = flap(ph * 2, 28, 2) if ph < 0.5 else wings(-2 + 3 * math.sin(2 * math.pi * ph), 0, 0, 4 * math.sin(4 * math.pi * ph))
        frames.append((1.6 * ph, M(pose, {'corps': (-8, 0, 3 * math.sin(2 * math.pi * ph)), 'tete': (8, 0, -3 * math.sin(2 * math.pi * ph)),
                                          'jambe_d': (-50, 0, 0), 'jambe_g': (-50, 0, 0), 'queue': (-6, 0, 0)}), 'catmullrom'))
    P(a, frames, bones=WB)
    P(a, [(1.6 * i / 8, {'corps': (0, 1.0 * math.sin(2 * math.pi * i / 8), 0)}, 'catmullrom') for i in range(9)], 'position', bones=['corps'])

    # --- plongeon (1,6 s, frappe 0,9) : s'eleve, replie les ailes en fleche et pique, lance les serres en avant a l'impact,
    #     rouvre les ailes et remonte
    a = m.anim('plongeon', 1.6, 'once')
    monte = M(wings(55, 10, -10, -10), {'corps': (18, 0, 0), 'tete': (-14, 0, 0), 'jambe_d': (10, 0, 0), 'jambe_g': (10, 0, 0)})
    fleche = M(wings(20, 60, -50, -20), {'corps': (-40, 0, 0), 'tete': (30, 0, 0), 'queue': (-10, 0, 0), 'jambe_d': (-40, 0, 0), 'jambe_g': (-40, 0, 0)})
    serres = M(wings(45, 8, -20, 12), {'corps': (16, 0, 0), 'tete': (-12, 0, 0), 'queue': (20, 0, 0),
                                       'jambe_d': (95, 0, 0), 'jambe_g': (95, 0, 0), 'serre_d': (-40, 0, 0), 'serre_g': (-40, 0, 0)})
    P(a, [(0, {}), (0.2, M(monte, flap(0.5, 30))), (0.4, monte), (0.55, fleche), (0.82, M(fleche, {'corps': (-4, 0, 0)})), (0.9, serres, L),
          (1.0, M(serres, {'serre_d': (40, 0, 0), 'serre_g': (40, 0, 0)})), (1.2, M(flap(0.0, 44, 8), {'corps': (12, 0, 0)})),
          (1.4, M(flap(0.5, 44, 8), {'corps': (10, 0, 0)})), (1.6, {})], bones=WB)
    P(a, [(0, {}), (0.4, {'corps': (0, 4, 0)}), (0.82, {'corps': (0, -2, -4)}), (0.9, {'corps': (0, -3, -2)}, L), (1.6, {})], 'position', bones=['corps'])
    P(a, [(0, {'yeux': SC(1)}), (0.5, {'yeux': SC(1.3)}), (0.9, {'yeux': SC(1.5)}, L), (1.3, {'yeux': SC(1)})], 'scale', bones=['yeux'])

    # --- bourrasque (1,4 s, frappe 0,7) : se cabre, ramene les ailes loin en arriere et en haut, gonfle le plumage,
    #     puis les rabat d'un coup vers l'avant : la rafale part
    a = m.anim('bourrasque', 1.4, 'once')
    arme = M(wings(60, 0, -40, 14), {'corps': (30, 0, 0), 'tete': (-24, 0, 0), 'queue': (-20, 0, 0), 'jambe_d': (40, 0, 0), 'jambe_g': (40, 0, 0)})
    claque = M(wings(-30, 0, 55, -18), {'corps': (-14, 0, 0), 'tete': (10, 0, 0), 'queue': (16, 0, 0), 'jambe_d': (-10, 0, 0), 'jambe_g': (-10, 0, 0)})
    vib = [(0.42 + 0.05 * k, M(arme, wings(0, 0, 0, 6 if k % 2 else -6)), L) for k in range(4)]
    P(a, [(0, {}), (0.4, arme)] + vib + [(0.62, arme), (0.7, claque, L), (0.85, M(claque, wings(10, 0, -10))), (1.05, M(flap(0.5, 30, 6), {'corps': (8, 0, 0)})),
                                         (1.4, {})], bones=WB)
    P(a, [(0, {}), (0.4, {'corps': (0, 2, 3)}), (0.7, {'corps': (0, -1, -4)}, L), (1.4, {})], 'position', bones=['corps'])
    P(a, [(0, {'corps': SC(1)}), (0.4, {'corps': SC(1.06)}), (0.7, {'corps': SC(1)}, L)], 'scale', bones=['corps'])

    # --- regard (2,2 s, frappe 1,5) : fait pivoter sa tete a l'envers (0,15 -> 0,55) et la ramene, deploie les ailes en
    #     voile, les yeux grandissent ; a l'eclat (1,5) la tete jaillit vers l'avant, yeux au maximum
    a = m.anim('regard', 2.2, 'once')
    voile = M(wings(70, 0, 30, -10), {'corps': (30, 0, 0), 'queue': (30, 0, 0), 'jambe_d': (30, 0, 0), 'jambe_g': (30, 0, 0)})
    eclat = M(wings(55, 0, 40, -20), {'corps': (18, 0, 0), 'tete': (14, 0, 0), 'queue': (20, 0, 0), 'jambe_d': (30, 0, 0), 'jambe_g': (30, 0, 0)})
    P(a, [(0, {}), (0.15, M(flap(0.0, 40, 8), {'corps': (12, 0, 0)})), (0.55, M(flap(0.5, 40, 8), {'corps': (12, 0, 0), 'tete': (0, 180, 0)})),
          (0.8, M(flap(0.0, 40, 8), {'corps': (12, 0, 0), 'tete': (0, 180, 0)})), (1.05, M(voile, {'tete': (-10, 0, 0)})),
          (1.25, M(voile, {'tete': (-10, 8, 0)})), (1.4, M(voile, {'tete': (-14, -8, 0)})), (1.5, eclat, L), (1.8, eclat), (2.2, {})], bones=WB)
    P(a, [(0, {}), (1.05, {'tete': (0, 1, 0)}), (1.45, {'tete': (0, 1, 0)}), (1.5, {'tete': (0, 0, -3)}, L), (1.8, {'tete': (0, 0, -2)}), (2.2, {})],
      'position', bones=['tete'])
    P(a, [(0, {'yeux': SC(1)}), (0.9, {'yeux': SC(1.15)}), (1.45, {'yeux': SC(1.6)}), (1.5, {'yeux': SC(2.1)}, L), (1.8, {'yeux': SC(1.7)}),
          (2.2, {'yeux': SC(1)})], 'scale', bones=['yeux'])
    P(a, [(0, {'aigrettes': SC(1)}), (1.0, {'aigrettes': SC(1.2)}), (1.5, {'aigrettes': SC(1.45)}, L), (2.2, {'aigrettes': SC(1)})], 'scale', bones=['aigrettes'])

    # --- degats (0,5 s) : encaisse en plein vol, ailes desordonnees, plumage ebouriffe
    a = m.anim('degats', 0.5, 'once')
    choc = M(wings(30, 20, 0, -20), {'corps': (16, 0, -14), 'tete': (-20, 24, 10), 'queue': (20, 10, 0)})
    P(a, [(0, {}), (0.08, choc, L), (0.22, M(choc, wings(-30), {'corps': (0, 0, 26)})), (0.5, {})], bones=WB)
    P(a, [(0, {'corps': SC(1)}), (0.08, {'corps': SC(1.08)}, L), (0.5, {'corps': SC(1)})], 'scale', bones=['corps'])

    # --- mort (1,8 s, figee) : les ailes se froissent, il bascule sur le flanc et s'ecrase dans la neige, une aile etalee
    a = m.anim('mort', 1.8, 'hold')
    chute = M(wings(60, 40, 10, -20), {'corps': (-20, 0, 30), 'tete': (20, 0, 20)})
    sol = M({'aile_d': (0, 10, 72), 'avant_aile_d': (0, -10, 10), 'main_d': (0, 16, 4), 'aile_g': (0, -8, -50), 'avant_aile_g': (0, 14, -30),
             'main_g': (0, -20, -10)},
            {'corps': (-6, 0, 78), 'tete': (10, 30, -10), 'jambe_d': (-30, 0, 20), 'jambe_g': (-20, 0, -10), 'queue': (10, 20, 0)})
    P(a, [(0, {}), (0.35, chute), (0.8, sol), (0.92, M(sol, {'corps': (0, 0, -8)})), (1.05, sol), (1.8, sol)], bones=WB)
    P(a, [(0, {}), (0.35, {'corps': (0, 2, 0)}), (0.8, {'corps': (0, -10, 0)}), (1.8, {'corps': (0, -10, 0)})], 'position', bones=['corps'])
    P(a, [(0, {'yeux': SC(1)}), (0.4, {'yeux': SC(1.3)}), (1.2, {'yeux': SC(0.5)}), (1.8, {'yeux': SC(0.3)})], 'scale', bones=['yeux'])
