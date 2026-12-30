# -*- coding: utf-8 -*-
"""Sporgeon : brute champignon de la Grotte Mycelienne. Un champignon geant qui s'est arrache du sol et marche sur les
poings comme un grand singe : un pied enorme de chair fibreuse pour torse, bossu, coiffe d'un large chapeau bleu-vert
aux taches luisantes qui lui sert de tete et de casque ; sous le bord, un visage creux aux yeux verts et une gueule ou
brillent les lamelles. L'anneau du champignon lui fait une collerette dechiree, la volve un pagne de membrane ; des
consoles d'amadou rouille lui couvrent les epaules comme des epaulieres, d'autres lui arment les poings. Des champignons
plus petits poussent sur sa bosse, des filaments de mycelium pendent du bord de son chapeau.

Attaques : martelement (joint les poings au-dessus du chapeau et les abat devant lui : le sol eclate, des champignons
jaillissent en couronne), ruee (baisse le chapeau et charge au galop sur les poings, renverse tout sur son passage),
tambour (se dresse et se bat la poitrine : a chaque coup une onde de spores part de lui, la derniere plus grande)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import (C, PIED, PIED_SOMBRE, PIED_TERRE, CHAPEAU, CHAPEAU_DOME, CHAPEAU_PETIT, RACINE, MYCELIUM, FILAMENT, AMADOU,
                   VOLVE, CREUX, BIOLUM)

KEY = 'sporgeon'
TITLE = 'Sporgeon'
CLS = 'Sporgeon'
ENTITY_CLASS = 'SporgeonEntity'
VISIBLE_BOX = (1.6, 2.4, 0)
VIEW_SCALE = 4.0
SHEET_SCALE = 2.6
GIF_SCALE = 2.6
NOMS = ('Sporgeon', 'Sporebrute')
SONS = {
    'pas': (4, 'Des poings lourds frappent le sol', 'Heavy fists pound the ground'),
    'grogne': (3, 'Le Sporgeon grogne', 'The Sporebrute grunts'),
    'leve': (1, 'Le Sporgeon lève les poings', 'The Sporebrute raises its fists'),
    'martele': (2, 'Des poings s’abattent sur le sol', 'Fists slam the ground'),
    'jaillit': (3, 'Des champignons jaillissent du sol', 'Mushrooms burst from the ground'),
    'ruee': (1, 'Le Sporgeon charge', 'The Sporebrute charges'),
    'galop': (4, 'Des poings martèlent au galop', 'Galloping fists'),
    'choc': (1, 'Le Sporgeon percute', 'The Sporebrute rams'),
    'tambour': (3, 'Le Sporgeon se frappe la poitrine', 'The Sporebrute beats its chest'),
    'rugit': (1, 'Le Sporgeon rugit', 'The Sporebrute roars'),
    'spores': (2, 'Une onde de spores', 'A wave of spores'),
    'cri': (2, 'Le Sporgeon gronde de douleur', 'The Sporebrute growls in pain'),
    'mort': (1, 'Le Sporgeon s’écroule', 'The Sporebrute collapses'),
    'ambiance': (2, 'Le Sporgeon souffle des spores', 'The Sporebrute puffs spores'),
}
FRAPPES = {'martelement': 0.65, 'ruee': 0.5, 'tambour': 1.15}

BRAS = ['bras_d', 'avant_bras_d', 'main_d', 'bras_g', 'avant_bras_g', 'main_g']
JAMBES = ['cuisse_d', 'jambe_d', 'cuisse_g', 'jambe_g']
# visage creux sous le chapeau : arcades sombres, deux yeux verts, joues de chair ; gueule aux lamelles luisantes
VISAGE = stamp(['pppppppppppp', 'pkkkkppkkkkp', 'kkGgkkkkgGkk', 'kkggkkkkggkk', 'pkkkkppkkkkp', 'ppkkppppkkpp', 'pppppppppppp'],
               C, glow='Gg', ay='t', dy=1)
GUEULE = stamp(['kkkkkkkkkk', 'kLlLkkLlLk', 'kkkkkkkkkk', '.kkkkkkkk.'], C, glow='Ll', ay='t')
POINGS = stamp(['.v..v..v..', 'vgv.vgv.vg', '.v..v..v..'], C, glow='vg', ay='t', dy=1)


def dome(m, bone, name, cx, cz, y, levels, mat):
    """Dome de chapeau en paliers fins : chaque palier = deux plaques croisees (coins coupes -> octogone)."""
    for k, (w, d, cut, h) in enumerate(levels):
        m.cube(bone, f'{name}_{k}a', (cx - w / 2, y, cz - (d - 2 * cut) / 2), (w, h, d - 2 * cut), mat)
        m.cube(bone, f'{name}_{k}b', (cx - (w - 2 * cut) / 2, y, cz - d / 2), (w - 2 * cut, h, d), mat)
        c2 = cut // 2
        if c2 >= 1:
            m.cube(bone, f'{name}_{k}c', (cx - (w - 2 * c2) / 2, y, cz - (d - 2 * c2) / 2), (w - 2 * c2, h, d - 2 * c2), mat)
        y += h


def mushroom(m, bone, name, x, y, z, stem_h, cap_w, cap_h=2, stem_w=2):
    m.cube(bone, f'{name}_pied', (x - stem_w / 2, y, z - stem_w / 2), (stem_w, stem_h, stem_w), PIED, share=f'pousse_pied_{stem_w}_{stem_h}')
    m.cube(bone, f'{name}_chapeau', (x - cap_w / 2, y + stem_h, z - cap_w / 2), (cap_w, cap_h, cap_w), CHAPEAU_PETIT, share=f'pousse_chap_{cap_w}_{cap_h}')
    if cap_w >= 6:
        m.cube(bone, f'{name}_dome', (x - cap_w / 2 + 1, y + stem_h + cap_h, z - cap_w / 2 + 1), (cap_w - 2, 1, cap_w - 2), CHAPEAU_DOME,
               share=f'pousse_dome_{cap_w}')


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 20, 0), 'racine')
    # bassin trapu, pagne de volve dechiree
    m.cube(co, 'bassin', (-8, 15, -6), (16, 9, 12), PIED_SOMBRE)
    m.cube(co, 'volve', (-9, 13, -7), (18, 5, 14), VOLVE)
    m.cube(co, 'volve_bas', (-10, 9, -8), (20, 5, 16), VOLVE)
    # jambes courtes et massives, pieds en bulbe terreux, orteils de racines
    for side, sx in (('d', 1), ('g', -1)):
        cu = m.bone(f'cuisse_{side}', (5 * sx, 16, 0), co)
        m.cube(cu, f'cuisse_{side}_c', (5 * sx - 3.5, 8, -3.5), (7, 9, 7), PIED_SOMBRE, share='cuisse')
        ja = m.bone(f'jambe_{side}', (5 * sx, 9, 0), cu)
        m.cube(ja, f'jambe_{side}_c', (5 * sx - 3, 3, -3), (6, 7, 6), PIED_TERRE, share='jambe')
        m.cube(ja, f'pied_{side}', (5 * sx - 4.5, 0, -5.5), (9, 4, 10), PIED_TERRE, share='pied')
        for k, dx in enumerate((-3, 0, 3)):
            m.cube(ja, f'orteil_{side}_{k}', (5 * sx + dx - 1, 0, -8), (2, 2, 3), RACINE, share='orteil')
    # torse : un pied de champignon enorme, bossu, collerette de l'anneau
    to = m.bone('torse', (0, 24, 0), co)
    m.cube(to, 'ventre', (-8.5, 23, -6), (17, 10, 12), PIED)
    m.cube(to, 'ventre_b', (-7, 23, -7.5), (14, 9, 15), PIED)
    m.cube(to, 'poitrine', (-11, 32, -6.5), (22, 11, 13), PIED)
    m.cube(to, 'poitrine_b', (-9, 31, -8), (18, 12, 16), PIED)
    m.cube(to, 'bosse', (-8, 34, 5), (16, 9, 6), PIED_SOMBRE)
    m.cube(to, 'bosse_b', (-6, 35, 10), (12, 6, 2), PIED_SOMBRE)
    m.cube(to, 'anneau', (-12, 41, -8.5), (24, 3, 18), MYCELIUM)
    m.cube(to, 'anneau_pan', (-11, 37, -9), (22, 4, 1), VOLVE)
    # pousses sur la bosse et dans le dos
    po = m.bone('pousses', (0, 38, 9), to)
    mushroom(m, po, 'pousse_a', -5, 38, 10, 6, 8, 2, 3)
    mushroom(m, po, 'pousse_b', 3, 40, 10.5, 4, 6)
    mushroom(m, po, 'pousse_c', 7, 36, 11, 3, 4)
    mushroom(m, po, 'pousse_d', -1, 30, 12, 3, 5)
    mushroom(m, po, 'pousse_e', 5, 28, 12, 2, 4)
    # tete : visage creux enfonce entre les epaules, gueule
    te = m.bone('tete', (0, 43, -4), to)
    m.cube(te, 'visage', (-6, 41, -12), (12, 8, 9), PIED_SOMBRE, deco={'north': [VISAGE]})
    ma = m.bone('machoire', (0, 42, -6), te)
    m.cube(ma, 'machoire_c', (-5, 38, -11.5), (10, 4, 7), PIED_SOMBRE, deco={'north': [GUEULE]})
    # chapeau : large, plat dessous (lamelles), dome en paliers, filaments qui pendent du bord
    ch = m.bone('chapeau', (0, 48, -4), te)
    m.cube(ch, 'chapeau_bord', (-17, 47, -17), (34, 3, 26), CHAPEAU)
    m.cube(ch, 'chapeau_bord_b', (-13, 47, -21), (26, 3, 34), CHAPEAU)
    m.cube(ch, 'chapeau_bord_c', (-15.5, 47, -19.5), (31, 3, 31), CHAPEAU)
    dome(m, ch, 'chapeau_dome', 0, -4, 50, [(32, 32, 6, 2), (29, 29, 6, 2), (26, 26, 6, 2), (22, 22, 5, 2), (17, 17, 4, 1), (11, 11, 3, 1)],
         CHAPEAU_DOME)
    for k, (x, z, h) in enumerate(((-15, -17, 6), (-9, -18.5, 4), (-2, -18.5, 7), (6, -18.5, 3), (12, -18, 5), (15, -9, 8), (15, 2, 4),
                                   (-15, -6, 5), (-15, 5, 7), (-6, 10, 5), (7, 10, 6))):
        m.cube(ch, f'filament_{k}', (x - 0.5, 47 - h, z - 0.5), (1, h, 1), FILAMENT, share=f'filament_{h}')
    # bras de gorille : epaules d'amadou, avant-bras enormes, poings armes de consoles et de petites pousses
    for side, sx in (('d', 1), ('g', -1)):
        cx = 14.5 * sx
        b = m.bone(f'bras_{side}', (12 * sx, 40, -1), to)
        m.cube(b, f'bras_{side}_c', (cx - 3.5, 28, -4.5), (7, 14, 7), PIED, share='bras_haut')
        m.cube(b, f'epaule_{side}_c', (cx - 4.5, 36, -5.5), (9, 7, 9), PIED, share='epaule')
        # consoles d'amadou : demi-disques en paliers (deux plaques croisees), qui sortent de l'epaule en biais
        ep = m.bone(f'amadou_{side}', (cx + 3 * sx, 41, -1), b, rot=(0, 0, -14 * sx))
        for k, (w, d, y, dx) in enumerate(((10, 13, 41, 2), (8, 10, 38.5, 4), (6, 7, 36, 5))):
            x0 = cx + sx * dx - w / 2
            m.cube(ep, f'amadou_{side}_{k}a', (x0, y, -1 - d / 2), (w, 2, d), AMADOU, share=f'amadou_{k}a')
            m.cube(ep, f'amadou_{side}_{k}b', (x0 + (1 if sx > 0 else -1) * 2 + (0 if sx > 0 else 0), y, -1 - d / 2 + 2), (w, 2, d - 4), AMADOU,
                   share=f'amadou_{k}b')
        ab = m.bone(f'avant_bras_{side}', (cx, 29, -1), b)
        m.cube(ab, f'avant_bras_{side}_c', (cx - 5, 15, -5.5), (10, 15, 9), PIED, share='avant_bras')
        m.cube(ab, f'avant_bras_{side}_b', (cx - 4, 15, -6.5), (8, 14, 11), PIED, share='avant_bras_b')
        m.cube(ab, f'coude_{side}', (cx - 3.5 + 3 * sx, 22, 2.5), (7, 3, 6), AMADOU, share='amadou_coude')
        mn = m.bone(f'main_{side}', (cx, 15, -1), ab)
        m.cube(mn, f'poing_{side}', (cx - 5.5, 5, -7), (11, 10, 11), PIED_SOMBRE, deco={'north': [POINGS]}, share='poing')
        m.cube(mn, f'poing_{side}_amadou', (cx - 4.5 + 4 * sx, 9, -6), (9, 2, 9), AMADOU, share='amadou_poing')
    mushroom(m, 'avant_bras_d', 'pousse_bras_d', 19.5, 20, 0, 3, 5)
    mushroom(m, 'avant_bras_g', 'pousse_bras_g', -19.5, 23, -2, 2, 4)
    return m


COLORS = {'racine': 0, 'corps': 1, 'torse': 1, 'tete': 2, 'chapeau': 3, 'pousses': 4}


def animations(m):
    M, SC = ek.M, ek.SC
    L = 'linear'
    ALL = BRAS + JAMBES + ['corps', 'torse', 'tete', 'machoire', 'chapeau', 'pousses']
    DOS = ('corps', 'torse', 'tete')

    def S(base, d):
        out = dict(base)
        out.update(d)
        return out

    def P(a, frames, channel='rotation', interp=None, bones=None):
        if channel == 'rotation':
            frames = [(f[0], {k: ((-v[0], v[1], v[2]) if k in DOS or k in JAMBES else v) for k, v in f[1].items()}) + tuple(f[2:]) for f in frames]
        return ek.key_poses(a, frames, channel, interp, bones)

    # garde : penche en avant, poings au sol devant lui (marche sur les poings), tete relevee sous le chapeau
    T = 40
    garde = {'corps': (6, 0, 0), 'torse': (T, 0, 0), 'tete': (-34, 0, 0), 'machoire': (6, 0, 0),
             'bras_d': (T + 6 + 12, 0, 8), 'avant_bras_d': (-12, 0, 0), 'main_d': (-14, 0, 0),
             'bras_g': (T + 6 + 12, 0, -8), 'avant_bras_g': (-12, 0, 0), 'main_g': (-14, 0, 0),
             'cuisse_d': (-40, 0, 4), 'jambe_d': (40, 0, 0), 'cuisse_g': (-40, 0, -4), 'jambe_g': (40, 0, 0)}
    LOW = -3.0

    # --- repos (2,8 s) : il respire lourdement, le chapeau oscille, il gratte le sol d'un poing
    a = m.anim('repos', 2.8, 'loop')
    P(a, [(0, garde), (0.7, M(garde, {'torse': (-3, 0, 0), 'tete': (2, 4, 0), 'chapeau': (-2, 0, 2)})),
          (1.4, M(garde, {'torse': (2, 0, 0), 'tete': (-2, -6, 0), 'machoire': (8, 0, 0), 'chapeau': (2, 0, -2)})),
          (1.75, M(garde, {'bras_g': (14, 0, 0), 'main_g': (10, 0, 0)})), (2.0, M(garde, {'bras_g': (2, 0, 0)})), (2.8, garde)], bones=ALL)
    P(a, [(0, {'corps': (0, LOW, 0)}), (1.4, {'corps': (0, LOW - 0.8, 0)}), (2.8, {'corps': (0, LOW, 0)})], 'position', bones=['corps'])
    ek.sway(a, ['pousses'], 2.8, 3, axis=2)

    # --- marche (1,2 s) : galop lourd sur les poings, epaules qui roulent
    a = m.anim('marche', 1.2, 'loop')
    fr, po = [], []
    for i in range(9):
        ph = 2 * math.pi * i / 8
        s, c = math.sin(ph), math.cos(ph)
        fr.append((1.2 * i / 8, S(garde, {
            'bras_d': (T + 18 + 22 * s, 0, 8), 'avant_bras_d': (-12 - max(0, 20 * c) * (s > 0), 0, 0),
            'bras_g': (T + 18 - 22 * s, 0, -8), 'avant_bras_g': (-12 - max(0, 20 * -c) * (s < 0), 0, 0),
            'cuisse_d': (-40 - 18 * s, 0, 4), 'jambe_d': (40 + max(0, 22 * -c) * (s < 0), 0, 0),
            'cuisse_g': (-40 + 18 * s, 0, -4), 'jambe_g': (40 + max(0, 22 * c) * (s > 0), 0, 0),
            'torse': (T + 3 * c, 8 * s, -5 * s), 'tete': (-28 - 3 * c, -6 * s, 4 * s), 'chapeau': (2 * c, 0, 3 * s)}), 'catmullrom'))
        po.append((1.2 * i / 8, {'corps': (0, LOW - 1.2 * abs(c) + 0.4, 0)}, 'catmullrom'))
    P(a, fr, bones=ALL)
    P(a, po, 'position', bones=['corps'])

    # --- martelement (1,4 s, frappe 0,65) : se dresse, poings joints au-dessus du chapeau, les abat devant lui
    a = m.anim('martelement', 1.4, 'once')
    haut = S(garde, {'corps': (-4, 0, 0), 'torse': (-12, 0, 0), 'tete': (-4, 0, 0), 'machoire': (22, 0, 0), 'chapeau': (6, 0, 0),
                     'bras_d': (172, 0, -14), 'avant_bras_d': (-30, 0, 0), 'main_d': (-10, 0, 0),
                     'bras_g': (172, 0, 14), 'avant_bras_g': (-30, 0, 0), 'main_g': (-10, 0, 0),
                     'cuisse_d': (-8, 0, 6), 'jambe_d': (6, 0, 0), 'cuisse_g': (-8, 0, -6), 'jambe_g': (6, 0, 0)})
    frappe = S(garde, {'corps': (14, 0, 0), 'torse': (52, 0, 0), 'tete': (-30, 0, 0), 'machoire': (30, 0, 0), 'chapeau': (-8, 0, 0),
                       'bras_d': (112, 0, -12), 'avant_bras_d': (-8, 0, 0), 'main_d': (-30, 0, 0),
                       'bras_g': (112, 0, 12), 'avant_bras_g': (-8, 0, 0), 'main_g': (-30, 0, 0),
                       'cuisse_d': (-44, 0, 8), 'jambe_d': (40, 0, 0), 'cuisse_g': (-44, 0, -8), 'jambe_g': (40, 0, 0)})
    P(a, [(0, garde), (0.42, haut), (0.52, M(haut, {'torse': (-4, 0, 0), 'bras_d': (6, 0, 0), 'bras_g': (6, 0, 0)})), (0.65, frappe, L),
          (0.72, M(frappe, {'torse': (4, 0, 0), 'chapeau': (-6, 0, 0)})), (0.82, M(frappe, {'chapeau': (4, 0, 0)})), (1.05, frappe), (1.4, garde)], bones=ALL)
    P(a, [(0, {'corps': (0, LOW, 0)}), (0.42, {'corps': (0, 2, 1)}), (0.65, {'corps': (0, -5, -2)}, L), (1.05, {'corps': (0, -5, -2)}),
          (1.4, {'corps': (0, LOW, 0)})], 'position', bones=['corps'])

    # --- ruee (1,8 s, depart 0,5) : baisse le chapeau, gratte le sol, charge au galop puis freine des poings
    a = m.anim('ruee', 1.8, 'once')
    baisse = S(garde, {'corps': (10, 0, 0), 'torse': (T + 14, 0, 0), 'tete': (-6, 0, 0), 'chapeau': (-6, 0, 0), 'machoire': (18, 0, 0),
                       'bras_d': (T + 32, 0, 12), 'bras_g': (T + 32, 0, -12), 'cuisse_d': (-40, 0, 4), 'jambe_d': (44, 0, 0),
                       'cuisse_g': (-40, 0, -4), 'jambe_g': (44, 0, 0)})
    fr = [(0, garde), (0.25, baisse), (0.35, M(baisse, {'bras_d': (-30, 0, 0), 'main_d': (20, 0, 0)})), (0.45, baisse)]
    po = [(0, {'corps': (0, LOW, 0)}), (0.25, {'corps': (0, LOW - 2, 2)}), (0.45, {'corps': (0, LOW - 2, 2)})]
    for i in range(9):                                            # deux foulees de galop (0,5 -> 1,3)
        t = 0.5 + 0.8 * i / 8
        ph = 2 * math.pi * i / 4
        s, c = math.sin(ph), math.cos(ph)
        fr.append((t, S(baisse, {'bras_d': (T + 40 + 36 * s, 0, 10), 'bras_g': (T + 40 + 30 * s, 0, -10),
                                 'avant_bras_d': (-20 - 16 * max(0, c), 0, 0), 'avant_bras_g': (-20 - 16 * max(0, c), 0, 0),
                                 'cuisse_d': (-40 - 30 * s, 0, 4), 'cuisse_g': (-40 - 26 * s, 0, -4), 'jambe_d': (44 + 10 * c, 0, 0),
                                 'jambe_g': (44 + 10 * c, 0, 0), 'torse': (T + 14 + 6 * c, 0, 0), 'chapeau': (-6 + 4 * c, 0, 0)}), 'catmullrom'))
        po.append((t, {'corps': (0, LOW - 1 + 2.5 * abs(s), 0)}, 'catmullrom'))
    freine = S(garde, {'corps': (-6, 0, 0), 'torse': (T - 16, 0, 0), 'tete': (-20, 0, 0), 'chapeau': (6, 0, 0), 'machoire': (20, 0, 0),
                       'bras_d': (T + 40, 0, 14), 'avant_bras_d': (0, 0, 0), 'bras_g': (T + 40, 0, -14), 'avant_bras_g': (0, 0, 0),
                       'cuisse_d': (-10, 0, 4), 'jambe_d': (10, 0, 0), 'cuisse_g': (-10, 0, -4), 'jambe_g': (10, 0, 0)})
    fr += [(1.42, freine), (1.55, M(freine, {'torse': (6, 0, 0)})), (1.8, garde)]
    po += [(1.42, {'corps': (0, LOW + 1, 0)}), (1.8, {'corps': (0, LOW, 0)})]
    P(a, fr, bones=ALL)
    P(a, po, 'position', bones=['corps'])

    # --- tambour (2,0 s, coups 0,55 / 0,85, frappe 1,15) : se dresse et se bat la poitrine, rugit, le chapeau tremble
    a = m.anim('tambour', 2.0, 'once')
    dresse = S(garde, {'corps': (-8, 0, 0), 'torse': (-14, 0, 0), 'tete': (-8, 0, 0), 'machoire': (10, 0, 0), 'chapeau': (4, 0, 0),
                       'bras_d': (0, 0, 40), 'avant_bras_d': (90, 0, 0), 'main_d': (0, 0, 0),
                       'bras_g': (0, 0, -40), 'avant_bras_g': (90, 0, 0), 'main_g': (0, 0, 0),
                       'cuisse_d': (-6, 0, 10), 'jambe_d': (6, 0, 0), 'cuisse_g': (-6, 0, -10), 'jambe_g': (6, 0, 0)})
    coup_d = S(dresse, {'bras_d': (12, 0, 12), 'avant_bras_d': (104, 0, 0), 'torse': (-10, 6, 0), 'machoire': (18, 0, 0)})
    coup_g = S(dresse, {'bras_g': (12, 0, -12), 'avant_bras_g': (104, 0, 0), 'torse': (-10, -6, 0), 'machoire': (18, 0, 0)})
    deux = S(dresse, {'bras_d': (12, 0, 10), 'avant_bras_d': (106, 0, 0), 'bras_g': (12, 0, -10), 'avant_bras_g': (106, 0, 0)})
    rugit = S(dresse, {'torse': (-24, 0, 0), 'tete': (-30, 0, 0), 'machoire': (44, 0, 0), 'chapeau': (12, 0, 0),
                       'bras_d': (40, 0, 70), 'avant_bras_d': (40, 0, 0), 'bras_g': (40, 0, -70), 'avant_bras_g': (40, 0, 0)})
    P(a, [(0, garde), (0.35, dresse), (0.45, S(dresse, {'bras_d': (-10, 0, 46), 'avant_bras_d': (110, 0, 0)})), (0.55, coup_d, L), (0.7, S(dresse, {'bras_g': (-10, 0, -46), 'avant_bras_g': (110, 0, 0)})),
          (0.85, coup_g, L), (0.97, M(dresse, {'bras_d': (-10, 0, 8), 'bras_g': (-10, 0, -8), 'avant_bras_d': (-16, 0, 0), 'avant_bras_g': (-16, 0, 0)})), (1.15, deux, L),
          (1.3, rugit), (1.38, M(rugit, {'chapeau': (-6, 0, 4)})), (1.46, M(rugit, {'chapeau': (4, 0, -4)})), (1.54, M(rugit, {'chapeau': (-4, 0, 3)})),
          (1.62, rugit), (2.0, garde)], bones=ALL)
    P(a, [(0, {'corps': (0, LOW, 0)}), (0.35, {'corps': (0, 2, 2)}), (1.15, {'corps': (0, 1.5, 2)}), (1.3, {'corps': (0, 2.5, 2)}),
          (1.62, {'corps': (0, 2.5, 2)}), (2.0, {'corps': (0, LOW, 0)})], 'position', bones=['corps'])
    P(a, [(0, {'chapeau': SC(1)}), (1.15, {'chapeau': SC(1)}), (1.22, {'chapeau': SC(1.08)}, L), (1.34, {'chapeau': SC(0.97)}),
          (1.46, {'chapeau': SC(1.04)}), (1.6, {'chapeau': SC(1)}), (2.0, {'chapeau': SC(1)})], 'scale', bones=['chapeau'])

    # --- degats (0,45 s)
    a = m.anim('degats', 0.45, 'once')
    choc = M(garde, {'torse': (-14, 10, -6), 'tete': (-10, -14, 0), 'machoire': (18, 0, 0), 'chapeau': (8, 0, 6), 'bras_g': (-14, 0, -10)})
    P(a, [(0, garde), (0.06, choc, L), (0.2, M(choc, {'torse': (4, -6, 4)})), (0.45, garde)], bones=ALL)
    P(a, [(0, {'corps': (0, LOW, 0)}), (0.06, {'corps': (0, LOW, 1.5)}, L), (0.45, {'corps': (0, LOW, 0)})], 'position', bones=['corps'])

    # --- mort (2,4 s, figee) : se dresse en titubant, tombe a genoux puis s'abat face contre terre ; le chapeau glisse de cote
    a = m.anim('mort', 2.4, 'hold')
    titube = S(garde, {'corps': (-6, 0, 0), 'torse': (-10, 0, 8), 'tete': (-20, 0, -8), 'machoire': (40, 0, 0), 'chapeau': (8, 0, 6),
                       'bras_d': (20, 0, 30), 'avant_bras_d': (-20, 0, 0), 'bras_g': (20, 0, -30), 'avant_bras_g': (-20, 0, 0),
                       'cuisse_d': (-4, 0, 6), 'jambe_d': (4, 0, 0), 'cuisse_g': (-4, 0, -6), 'jambe_g': (4, 0, 0)})
    genoux = S(titube, {'corps': (10, 0, 0), 'torse': (20, 0, 4), 'tete': (10, 0, 0), 'cuisse_d': (-80, 0, 8), 'jambe_d': (90, 0, 0),
                        'cuisse_g': (-80, 0, -8), 'jambe_g': (90, 0, 0), 'bras_d': (10, 0, 20), 'bras_g': (10, 0, -20)})
    face = S(genoux, {'corps': (36, 0, 0), 'torse': (34, 0, 0), 'tete': (6, 0, 10), 'machoire': (30, 0, 0), 'chapeau': (-14, 0, 22),
                      'cuisse_d': (-50, 0, 8), 'jambe_d': (50, 0, 0), 'cuisse_g': (-50, 0, -8), 'jambe_g': (50, 0, 0),
                      'bras_d': (150, 0, 30), 'avant_bras_d': (-10, 0, 0), 'bras_g': (120, 0, -40), 'avant_bras_g': (-20, 0, 0)})
    P(a, [(0, garde), (0.35, titube), (0.5, M(titube, {'torse': (0, 0, -10)})), (0.85, genoux, L), (0.95, M(genoux, {'torse': (6, 0, 0)})),
          (1.4, face, L), (1.5, M(face, {'torse': (-6, 0, 0), 'chapeau': (6, 0, 4)})), (1.62, face), (2.4, face)], bones=ALL)
    P(a, [(0, {'corps': (0, LOW, 0)}), (0.35, {'corps': (0, 1, 1)}), (0.85, {'corps': (0, -9, 0)}, L), (1.4, {'corps': (0, -14, -6)}, L),
          (2.4, {'corps': (0, -14, -6)})], 'position', bones=['corps'])
    P(a, [(0, {'chapeau': (0, 0, 0)}), (1.4, {'chapeau': (0, 0, 0)}), (1.62, {'chapeau': (5, -2, -2)}, L), (2.4, {'chapeau': (5, -2, -2)})],
      'position', bones=['chapeau'])
