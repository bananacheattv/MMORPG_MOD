# -*- coding: utf-8 -*-
"""Morillon : chaman morille de la Grotte Mycelienne. Un petit vieux voute, tout en ecorce et en mousse, dont la tete est une
grande morille conique aux alveoles brunes ; dessous, un visage d'ombre ou luisent deux yeux verts et une barbe de mycelium aux
bouts lumineux. Bras de racine aux longs doigts ; il s'appuie sur un baton de racine noueuse couronne de petits champignons qui
luisent. Deux consoles d'amadou lui poussent dans le dos.

Attaques : coup de baton (balaye devant lui), rond de sorciere (plante son baton : un cercle de champignons sort de terre
autour de sa cible et se referme), salve (leve la main : trois feux follets de spores se rassemblent et filent vers la cible)."""
import math

import entity_kit as ek
from style import (MORILLE, ROBE, ROBE_HAUT, MOUSSE, VISAGE, BOIS_RACINE, RACINE, BARBE_MAT, BIOLUM, CHAPEAU_PETIT, PIED, AMADOU)

KEY = 'morillon'
TITLE = 'Morillon'
CLS = 'Morillon'
ENTITY_CLASS = 'MorillonEntity'
VISIBLE_BOX = (1.0, 2.3, 0)
VIEW_SCALE = 4.0
SHEET_SCALE = 2.6
GIF_SCALE = 2.6
NOMS = ('Morillon', 'Morel Shaman')
SONS = {
    'pas': (4, 'Des pas traînants', 'Shuffling steps'),
    'murmure': (3, 'Le Morillon murmure', 'The Morel Shaman mutters'),
    'balaye': (1, 'Le bâton fend l’air', 'The staff whooshes'),
    'coup': (2, 'Le bâton frappe', 'The staff strikes'),
    'incante': (1, 'Le Morillon incante', 'The Morel Shaman chants'),
    'plante': (1, 'Le bâton se plante', 'The staff is planted'),
    'pousse': (1, 'Des champignons poussent', 'Mushrooms sprout'),
    'referme': (1, 'Le rond se referme', 'The ring closes'),
    'appel': (1, 'Les feux follets s’assemblent', 'Wisps gather'),
    'follet': (3, 'Un feu follet file', 'A wisp streaks'),
    'cri': (2, 'Le Morillon gémit', 'The Morel Shaman groans'),
    'mort': (1, 'Le Morillon s’effondre en champignons', 'The Morel Shaman crumbles into mushrooms'),
    'ambiance': (2, 'Le Morillon chantonne', 'The Morel Shaman hums'),
}
FRAPPES = {'baton': 0.5, 'rond': 0.9, 'salve': 0.7}

BRAS = ['bras_droit', 'avant_bras_droit', 'main_droit', 'bras_gauche', 'avant_bras_gauche', 'main_gauche']
JAMBES = ['cuisse_droite', 'jambe_droite', 'cuisse_gauche', 'jambe_gauche']
BARBE = [f'barbe_{k}' for k in range(5)]


def cone(m, bone, name, cx, cz, y, levels, mat):
    for k, (w, d, cut, h) in enumerate(levels):
        m.cube(bone, f'{name}_{k}a', (cx - w / 2, y, cz - (d - 2 * cut) / 2), (w, h, d - 2 * cut), mat)
        if cut > 0:
            m.cube(bone, f'{name}_{k}b', (cx - (w - 2 * cut) / 2, y, cz - d / 2), (w - 2 * cut, h, d), mat)
        c2 = cut // 2
        if c2 >= 1:
            m.cube(bone, f'{name}_{k}c', (cx - (w - 2 * c2) / 2, y, cz - (d - 2 * c2) / 2), (w - 2 * c2, h, d - 2 * c2), mat)
        y += h
    return y


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 16, 0), 'racine')
    m.cube(co, 'bassin', (-5, 13, -3.5), (10, 5, 7), ROBE_HAUT)
    # robe d'ecorce jusqu'au sol (ourlet effiloche) ; les pieds de racine depassent devant
    ro = m.bone('robe', (0, 15, 0), co)
    m.cube(ro, 'robe_c', (-6, 1, -4.5), (12, 13, 9), ROBE)
    m.cube(ro, 'robe_bas', (-6.5, 0, -5), (13, 4, 10), ROBE)
    for side, sx in (('droite', 1), ('gauche', -1)):
        cu = m.bone(f'cuisse_{side}', (2.5 * sx, 13, 0), co)
        m.cube(cu, f'cuisse_{side}_c', (2.5 * sx - 2, 6, -2), (4, 7, 4), ROBE, share='cuisse')
        ja = m.bone(f'jambe_{side}', (2.5 * sx, 6, 0), cu)
        m.cube(ja, f'jambe_{side}_c', (2.5 * sx - 1.5, 1, -1.5), (3, 5, 3), RACINE, share='jambe')
        m.cube(ja, f'pied_{side}', (2.5 * sx - 2, 0, -6.5), (4, 1, 6), RACINE, share='pied')
        m.cube(ja, f'orteil_{side}', (2.5 * sx - 1.5, 0, -8.5), (1, 1, 2), RACINE, share='orteil')
        m.cube(ja, f'orteil_{side}_b', (2.5 * sx + 0.5, 0, -8), (1, 1, 2), RACINE, share='orteil')
    # torse voute, mantelet de mousse, consoles d'amadou dans le dos, ceinture a bourses
    to = m.bone('torse', (0, 18, 0), co)
    m.cube(to, 'torse_c', (-5, 18, -4), (10, 10, 7), ROBE_HAUT)
    m.cube(to, 'bosse', (-4, 22, 1), (8, 6, 4), ROBE_HAUT)
    m.cube(to, 'mantelet', (-7, 26, -4.5), (14, 3, 9), MOUSSE)
    m.cube(to, 'mantelet_b', (-6, 25, -5), (12, 1, 10), MOUSSE)
    m.cube(to, 'ceinture', (-5.5, 17.5, -4.5), (11, 2, 8), RACINE)
    m.cube(to, 'bourse', (2, 14.5, -5), (3, 3, 2), AMADOU)
    for k, (x, y, w) in enumerate(((-2, 24, 7), (1.5, 20, 5))):
        m.cube(to, f'amadou_{k}', (x - w / 2, y, 4.5), (w, 2, 3), AMADOU, share=f'amadou_{w}')
    # tete : visage d'ombre, barbe de mycelium, grande morille conique
    te = m.bone('tete', (0, 29, -2), to)
    m.cube(te, 'visage', (-3.5, 29, -6.5), (7, 6, 6), VISAGE)
    for k, (x, h) in enumerate(((-2.5, 5), (-1, 7), (0.5, 8), (2, 6), (3, 4))):
        b = m.bone(f'barbe_{k}', (x, 29, -6), te)
        m.cube(b, f'barbe_{k}_c', (x - 0.5, 29 - h, -6.5), (1, h, 1), BARBE_MAT, share=f'barbe_{h}')
        m.cube(b, f'barbe_{k}_bout', (x - 0.5, 28 - h, -6.5), (1, 1, 1), BIOLUM, share='barbe_bout')
    ch = m.bone('chapeau', (0, 34, -3), te)
    cone(m, ch, 'morille', 0, -3.5, 34, [(11, 11, 3, 2), (10, 10, 3, 3), (9, 9, 2, 3), (8, 8, 2, 3), (7, 7, 2, 3), (5, 5, 1, 3), (3, 3, 0, 2)], MORILLE)
    m.cube(ch, 'morille_pointe', (-0.5, 53, -4), (1, 1, 1), MORILLE)
    # bras de racine, longs doigts
    for side, sx in (('droit', 1), ('gauche', -1)):
        b = m.bone(f'bras_{side}', (6.5 * sx, 27, -1), to)
        m.cube(b, f'bras_{side}_manche', (6.5 * sx - 2, 20, -3), (4, 8, 4), ROBE_HAUT, share='manche')
        ab = m.bone(f'avant_bras_{side}', (6.5 * sx, 21, -1), b)
        m.cube(ab, f'avant_bras_{side}_c', (6.5 * sx - 1.5, 14, -2.5), (3, 7, 3), BOIS_RACINE, share='avant_bras')
        mn = m.bone(f'main_{side}', (6.5 * sx, 14, -1), ab)
        m.cube(mn, f'main_{side}_c', (6.5 * sx - 1.5, 11, -2.5), (3, 3, 3), RACINE, share='main')
        for k, dz in enumerate((-2.5, -1, 0.5)):
            m.cube(mn, f'doigt_{side}_{k}', (6.5 * sx - 0.5 - 0.5 * sx, 8, dz - 0.5), (1, 3, 1), RACINE, share='doigt')
    # baton de racine noueuse tenu dans la main droite, couronne de petits champignons lumineux
    bt = m.bone('baton', (6.5, 12.5, -1), 'main_droit')
    m.cube(bt, 'baton_hampe', (5.5, 0, -2), (2, 34, 2), BOIS_RACINE)
    m.cube(bt, 'baton_noeud', (5, 18, -2.5), (3, 3, 3), BOIS_RACINE)
    m.cube(bt, 'baton_noeud_b', (5, 28, -2.5), (3, 2, 3), BOIS_RACINE)
    m.cube(bt, 'baton_tete', (4.5, 33, -3), (4, 3, 4), BOIS_RACINE)
    m.cube(bt, 'baton_lueur', (5, 36, -2.5), (3, 3, 3), BIOLUM)
    for k, (x, z, h, w) in enumerate(((6.5, -1, 3, 4), (4.5, -3, 2, 3), (8, -2.5, 1, 3))):
        m.cube(bt, f'baton_champi_{k}_pied', (x - 0.5, 36, z - 0.5), (1, h, 1), PIED, share=f'bc_pied_{h}')
        m.cube(bt, f'baton_champi_{k}', (x - w / 2, 36 + h, z - w / 2), (w, 1, w), CHAPEAU_PETIT, share=f'bc_cap_{w}')
    return m


COLORS = {'racine': 0, 'corps': 1, 'torse': 1, 'tete': 2, 'chapeau': 3, 'baton': 4, 'robe': 1}


def animations(m):
    M, SC = ek.M, ek.SC
    L = 'linear'
    ALL = BRAS + JAMBES + BARBE + ['corps', 'torse', 'tete', 'chapeau', 'baton', 'robe']
    DOS = ('corps', 'torse', 'tete', 'chapeau')

    def S(base, d):
        out = dict(base)
        out.update(d)
        return out

    def P(a, frames, channel='rotation', interp=None, bones=None):
        if channel == 'rotation':
            frames = [(f[0], {k: ((-v[0], v[1], v[2]) if k in DOS else v) for k, v in f[1].items()}) + tuple(f[2:]) for f in frames]
        return ek.key_poses(a, frames, channel, interp, bones)

    # torse (P) : x > 0 = penche en avant ; bras pendants : x > 0 = vers l'avant (+ inclinaison du torse pour rester vertical)
    T = 16
    garde = {'torse': (T, 0, 0), 'tete': (-12, 0, 0), 'bras_droit': (T + 14, 0, 4), 'avant_bras_droit': (16, 0, 0), 'baton': (-(T + 30), 0, -4),
             'bras_gauche': (T + 6, 0, -8), 'avant_bras_gauche': (30, 0, 0)}

    # --- repos (3 s) : respire, la morille oscille, la barbe ondule, les doigts de la main gauche remuent
    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, garde), (1.0, M(garde, {'torse': (-3, 0, 0), 'tete': (4, 8, 0), 'chapeau': (0, 0, 4)})), (1.8, M(garde, {'avant_bras_gauche': (20, 0, 0), 'main_gauche': (20, 0, 0)})),
          (2.2, M(garde, {'tete': (-2, -6, 0), 'chapeau': (0, 0, -3)})), (3.0, garde)], bones=ALL)
    for k, bn in enumerate(BARBE):
        ek.sway(a, [bn], 1.5 * (1 + 0.1 * k), 7, axis=0)

    # --- marche (1,2 s) : pas traines, il s'appuie sur le baton
    a = m.anim('marche', 1.2, 'loop')
    fr = []
    for i in range(9):
        s, c = math.sin(2 * math.pi * i / 8), math.cos(2 * math.pi * i / 8)
        fr.append((1.2 * i / 8, S(garde, {'cuisse_droite': (22 * s, 0, 0), 'jambe_droite': (-max(0, 24 * c) * (s < 0), 0, 0),
                                           'cuisse_gauche': (-22 * s, 0, 0), 'jambe_gauche': (-max(0, -24 * c) * (s > 0), 0, 0),
                                           'robe': (6 * s, 0, 0), 'torse': (T + 2, 6 * s, 3 * s), 'tete': (-12, -5 * s, 0),
                                           'bras_droit': (T + 14 + 10 * s, 0, 4), 'baton': (-(T + 30) - 10 * s, 0, -4),
                                           'bras_gauche': (T + 6 - 14 * s, 0, -8)}), 'catmullrom'))
    P(a, fr, bones=ALL)
    P(a, [(1.2 * i / 8, {'corps': (0, 0.6 * abs(math.cos(2 * math.pi * i / 8)) - 0.3, 0)}, 'catmullrom') for i in range(9)], 'position', bones=['corps'])

    # --- baton (1,0 s, frappe 0,5) : arme le baton par-dessus l'epaule droite, balaye devant lui de droite a gauche
    a = m.anim('baton', 1.0, 'once')
    arme = S(garde, {'torse': (T - 6, -34, 0), 'tete': (-10, 20, 0), 'bras_droit': (150, 0, 30), 'avant_bras_droit': (20, 0, 0), 'baton': (-60, 0, 0),
                     'bras_gauche': (40, 0, -20), 'cuisse_droite': (10, 0, 0), 'cuisse_gauche': (-16, 0, 0)})
    balaye = S(garde, {'torse': (T + 12, 40, 0), 'tete': (-16, -20, 0), 'bras_droit': (80, 0, -50), 'avant_bras_droit': (10, 0, 0), 'baton': (-10, 0, 0),
                       'bras_gauche': (30, 0, -30), 'cuisse_droite': (-24, 0, 0), 'jambe_droite': (20, 0, 0), 'robe': (-8, 0, 0)})
    P(a, [(0, garde), (0.36, arme), (0.5, balaye, L), (0.62, M(balaye, {'torse': (0, 6, 0)})), (1.0, garde)], bones=ALL)
    P(a, [(0, {}), (0.36, {'corps': (0, 0, 1)}), (0.5, {'corps': (0, -0.5, -2)}, L), (1.0, {})], 'position', bones=['corps'])

    # --- rond (1,6 s, frappe 0,9) : leve le baton a deux mains, le plante en terre devant lui, reste penche dessus
    a = m.anim('rond', 1.6, 'once')
    leve = S(garde, {'torse': (-8, 0, 0), 'tete': (-24, 0, 0), 'bras_droit': (165, 0, -12), 'avant_bras_droit': (10, 0, 0), 'baton': (-170, 0, 0),
                     'bras_gauche': (165, 0, 26), 'avant_bras_gauche': (20, 0, 0)})
    plante = S(garde, {'torse': (T + 24, 0, 0), 'tete': (-30, 0, 0), 'bras_droit': (T + 64, 0, -14), 'avant_bras_droit': (0, 0, 0), 'baton': (-44, 0, 0),
                       'bras_gauche': (T + 60, 0, 30), 'avant_bras_gauche': (6, 0, 0), 'cuisse_droite': (-20, 0, 0), 'jambe_droite': (24, 0, 0), 'robe': (-10, 0, 0)})
    P(a, [(0, garde), (0.55, leve), (0.7, M(leve, {'torse': (-4, 0, 0)})), (0.9, plante, L), (1.0, M(plante, {'torse': (4, 0, 0)})), (1.3, plante), (1.6, garde)], bones=ALL)
    P(a, [(0, {}), (0.55, {'corps': (0, 1, 0)}), (0.9, {'corps': (0, -1.5, -1)}, L), (1.3, {'corps': (0, -1.5, -1)}), (1.6, {})], 'position', bones=['corps'])
    P(a, [(0, {'chapeau': SC(1)}), (0.9, {'chapeau': SC(1)}), (0.96, {'chapeau': (1.08, 0.92, 1.08)}, L), (1.1, {'chapeau': SC(1)}), (1.6, {'chapeau': SC(1)})], 'scale', bones=['chapeau'])

    # --- salve (1,3 s, jet 0,7) : leve la main gauche ouverte, le baton haut ; les feux follets s'assemblent puis filent
    a = m.anim('salve', 1.3, 'once')
    appel = S(garde, {'torse': (-4, 14, 0), 'tete': (-20, -8, 0), 'bras_gauche': (120, 0, -20), 'avant_bras_gauche': (30, 0, 0), 'main_gauche': (-20, 0, 0),
                      'bras_droit': (60, 0, 10), 'baton': (-80, 0, 0)})
    pousse = S(garde, {'torse': (T + 10, -16, 0), 'tete': (-18, 10, 0), 'bras_gauche': (T + 90, 0, 6), 'avant_bras_gauche': (0, 0, 0), 'main_gauche': (-40, 0, 0),
                       'bras_droit': (40, 0, 10), 'baton': (-60, 0, 0), 'cuisse_gauche': (-20, 0, 0), 'jambe_gauche': (20, 0, 0)})
    fr = [(0, garde), (0.3, appel)]
    for k in range(4):
        fr.append((0.35 + 0.08 * k, M(appel, {'main_gauche': (6 * (-1) ** k, 0, 0), 'tete': (0, 3 * (-1) ** k, 0)})))
    fr += [(0.7, pousse, L), (0.85, M(pousse, {'torse': (-4, 0, 0)})), (1.3, garde)]
    P(a, fr, bones=ALL)

    # --- degats (0,45 s)
    a = m.anim('degats', 0.45, 'once')
    choc = M(garde, {'torse': (-16, 10, -6), 'tete': (-10, -14, 6), 'chapeau': (-8, 0, 8), 'bras_gauche': (-10, 0, -20)})
    P(a, [(0, garde), (0.06, choc, L), (0.2, M(choc, {'torse': (4, -6, 4)})), (0.45, garde)], bones=ALL)

    # --- mort (2,2 s, figee) : lache le baton, tombe a genoux, s'affaisse en avant, la morille roule
    a = m.anim('mort', 2.2, 'hold')
    genoux = S(garde, {'cuisse_droite': (85, 0, 6), 'jambe_droite': (-95, 0, 0), 'cuisse_gauche': (85, 0, -6), 'jambe_gauche': (-95, 0, 0), 'robe': (50, 0, 0),
                       'torse': (30, 0, 0), 'tete': (10, 0, 0), 'bras_droit': (20, 0, 20), 'bras_gauche': (20, 0, -20), 'baton': (-20, 0, 70)})
    affale = S(genoux, {'torse': (80, 0, 0), 'tete': (30, 0, 0), 'chapeau': (20, 0, 30), 'bras_droit': (120, 0, 30), 'bras_gauche': (120, 0, -30), 'baton': (-20, 0, 90)})
    P(a, [(0, garde), (0.3, M(garde, {'torse': (-14, 0, 0), 'tete': (-20, 0, 0)})), (0.7, genoux, L), (0.8, M(genoux, {'torse': (6, 0, 0)})), (1.3, affale, L),
          (1.4, M(affale, {'torse': (-6, 0, 0)})), (1.5, affale), (2.2, affale)], bones=ALL)
    P(a, [(0, {}), (0.3, {}), (0.7, {'corps': (0, -7, 0)}, L), (1.3, {'corps': (0, -9, -3)}, L), (2.2, {'corps': (0, -9, -3)})], 'position', bones=['corps'])
    P(a, [(0, {'robe': SC(1)}), (0.3, {'robe': SC(1)}), (0.7, {'robe': (1.1, 0.55, 1.1)}, L), (2.2, {'robe': (1.1, 0.55, 1.1)})], 'scale', bones=['robe'])
