# -*- coding: utf-8 -*-
"""Mantaflore : mante orchidee geante des Jardins Suspendus. Tout son corps imite une fleur : abdomen large comme un
petale nacre lave de rose, lobes en petales sur les quatre pattes de marche, long prothorax dresse, tete triangulaire aux
yeux coniques roses, deux antennes fines ; deux grandes faux vert tendre herissees d'epines roses, repliees en priere.
Elle se balance doucement comme une fleur dans le vent.

Attaques : fauchage (deplie les faux et frappe deux fois en croix), eclosion (ouvre tous ses petales : une couronne de
petales tranchants part en etoile), saisie (se tasse, bondit sur sa proie et l'enserre dans ses faux)."""
import math

import entity_kit as ek
from style import PETALE, NACRE, VENTRE_FLEUR, OEIL_MANTE, FAUX, FUCHSIA, POLLEN

KEY = 'mantaflore'
TITLE = 'Mantaflore'
CLS = 'Mantaflore'
ENTITY_CLASS = 'MantafloreEntity'
VISIBLE_BOX = (1.3, 2.1, 0)
VIEW_SCALE = 4.0
SHEET_SCALE = 2.6
GIF_SCALE = 2.6
NOMS = ('Mantaflore', 'Orchid Mantis')
SONS = {
    'pas': (4, 'Des pattes fines tapotent', 'Thin legs tap'),
    'cliquette': (3, 'La Mantaflore cliquette', 'The Orchid Mantis clicks'),
    'deplie': (1, 'Des faux se deplient', 'Scythes unfold'),
    'faux': (2, 'Des faux tranchent', 'Scythes slash'),
    'touche': (1, 'Les faux entaillent', 'The scythes cut'),
    'eclot': (1, 'La Mantaflore eclot', 'The Orchid Mantis blooms'),
    'petale': (3, 'Un petale tranche', 'A petal slices'),
    'bond': (1, 'La Mantaflore bondit', 'The Orchid Mantis pounces'),
    'saisit': (1, 'Les faux se referment', 'The scythes snap shut'),
    'cri': (2, 'La Mantaflore stridule', 'The Orchid Mantis stridulates'),
    'mort': (1, 'La Mantaflore se fane', 'The Orchid Mantis wilts'),
    'ambiance': (2, 'Un froissement de petales', 'Petals rustle'),
}
FRAPPES = {'fauchage': 0.45, 'eclosion': 0.75, 'saisie': 0.7}

FAUXB = ['coxa_d', 'femur_d', 'faux_d', 'coxa_g', 'femur_g', 'faux_g']
PATTES = [f'{p}_{k}{s}' for p in ('cuisse', 'tibia') for k in 'ma' for s in 'dg']
LOBES = [f'lobe_{k}' for k in range(4)]
DOS = ['corps', 'prothorax', 'tete']


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 12, 0), 'racine')
    # thorax et abdomen large en petale nacre (bords fuchsia, ventre au pollen), releve vers l'arriere
    m.cube(co, 'thorax', (-1.5, 11, -3), (3, 3, 5), NACRE)
    ab = m.bone('abdomen', (0, 12.5, 2), co, rot=(-14, 0, 0))
    m.cube(ab, 'abdo_c', (-3, 11, 2), (6, 3, 10), PETALE)
    m.cube(ab, 'abdo_ventre', (-2.5, 10, 3), (5, 1, 8), VENTRE_FLEUR)
    m.cube(ab, 'abdo_pointe', (-2, 11.5, 12), (4, 2, 3), PETALE)
    for k, (sx, z) in enumerate(((1, 4), (-1, 4), (1, 9), (-1, 9))):
        lb = m.bone(f'lobe_{k}', (sx * 3, 13, z), ab, rot=(0, 0, -20 * sx))
        m.cube(lb, f'lobe_{k}_c', (sx * 3 if sx > 0 else -6, 12.5, z - 2), (3, 1, 5), PETALE, share='lobe_abdo')
    # prothorax long et dresse, penche vers l'avant
    pr = m.bone('prothorax', (0, 13.5, -2.5), co, rot=(-24, 0, 0))
    m.cube(pr, 'prothorax_c', (-1, 13, -3.5), (2, 10, 2), NACRE)
    m.cube(pr, 'collerette', (-2, 21, -4), (4, 1, 3), PETALE)
    # tete triangulaire : yeux coniques aux coins, antennes, pieces buccales
    te = m.bone('tete', (0, 23, -2.5), pr)
    m.cube(te, 'tete_c', (-2.5, 22.5, -4.5), (5, 3, 3), NACRE)
    m.cube(te, 'front', (-1.5, 25.5, -4), (3, 1, 2), FUCHSIA)
    m.cube(te, 'bouche', (-1, 20.5, -4.5), (2, 2, 2), NACRE)
    m.cube(te, 'mandibules', (-1, 19.5, -4.5), (2, 1, 1), FUCHSIA)
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'oeil_{side}', (sx * 3 - 1, 24, -4.5), (2, 3, 3), OEIL_MANTE, share='oeil', rot=(0, 0, -18 * sx), origin=(sx * 2.5, 24, -3))
        an = m.bone(f'antenne_{side}', (sx * 1, 26, -4), te, rot=(-30, 20 * sx, 0))
        m.cube(an, f'antenne_{side}_c', (sx * 1 - 0.5, 26, -11), (1, 1, 7), FAUX, share='antenne')
    # faux : hanche longue, femur epais a epines, tibia (lame) replie contre le femur ; position de priere
    for side, sx in (('d', 1), ('g', -1)):
        cx = m.bone(f'coxa_{side}', (sx * 1.5, 21, -3), pr)
        m.cube(cx, f'coxa_{side}_c', (sx * 1.5 - 1, 16, -4), (2, 5, 2), NACRE, share='coxa')
        fe = m.bone(f'femur_{side}', (sx * 1.5, 16, -3), cx)
        m.cube(fe, f'femur_{side}_c', (sx * 1.5 - 1, 16, -12), (2, 2, 9), FAUX, share='femur')
        m.cube(fe, f'femur_{side}_lobe', (sx * 1.5 - 0.5, 18, -10), (1, 1, 5), PETALE, share='femur_lobe')
        fa = m.bone(f'faux_{side}', (sx * 1.5, 17, -12), fe)
        m.cube(fa, f'faux_{side}_lame', (sx * 1.5 - 0.5, 15, -12), (1, 2, 9), FAUX, share='faux_lame')
        m.cube(fa, f'faux_{side}_crochet', (sx * 1.5 - 0.5, 14, -4), (1, 2, 1), FUCHSIA, share='crochet')
    # quatre pattes de marche fines, cuisses a lobe de petale
    for k, (z, ry) in (('m', (0.5, -20)), ('a', (2.0, 30))):
        for side, sx in (('d', 1), ('g', -1)):
            cu = m.bone(f'cuisse_{k}{side}', (sx * 1.5, 12, z), co, rot=(0, ry * sx, -50 * sx))
            m.cube(cu, f'cuisse_{k}{side}_c', (sx * 1.5 if sx > 0 else -9.5, 11.5, z - 0.5), (8, 1, 1), NACRE, share='cuisse')
            m.cube(cu, f'cuisse_{k}{side}_lobe', (sx * 3.5 if sx > 0 else -8.5, 11.5, z + 0.5), (5, 1, 2), PETALE, share='cuisse_lobe')
            ti = m.bone(f'tibia_{k}{side}', (sx * 9.5, 12, z), cu, rot=(0, 0, 95 * sx))
            m.cube(ti, f'tibia_{k}{side}_c', (sx * 9.5 if sx > 0 else -19.5, 11.5, z - 0.5), (10, 1, 1), NACRE, share='tibia')
    m.cube(co, 'pollen', (-1, 10.5, -1), (2, 1, 2), POLLEN)
    return m


COLORS = {'racine': 0, 'corps': 1, 'prothorax': 1, 'tete': 2, 'abdomen': 3, 'coxa_d': 4, 'coxa_g': 4}


def animations(m):
    M, SC = ek.M, ek.SC
    L = 'linear'
    ALL = FAUXB + PATTES + LOBES + DOS + ['abdomen', 'antenne_d', 'antenne_g']

    def S(base, d):
        out = dict(base)
        out.update(d)
        return out

    def P(a, frames, channel='rotation', interp=None, bones=None):
        if channel == 'rotation':
            frames = [(f[0], {k: ((-v[0], v[1], v[2]) if k in DOS else v) for k, v in f[1].items()}) + tuple(f[2:]) for f in frames]
        return ek.key_poses(a, frames, channel, interp, bones)

    def arms(cx, fe, fa, spread=0.0):
        """Faux : cx = hanche (x > 0 vers l'avant), fe = femur (x > 0 leve), fa = lame (x > 0 se replie), spread = ecart."""
        out = {}
        for s, sx in (('d', 1), ('g', -1)):
            out[f'coxa_{s}'] = (cx, -spread * sx, 4 * sx)
            out[f'femur_{s}'] = (fe, 0, 0)
            out[f'faux_{s}'] = (fa, 0, 0)
        return out

    priere = S(arms(35, 55, 6), {'prothorax': (0, 0, 0), 'tete': (6, 0, 0), 'antenne_d': (0, 0, 0), 'antenne_g': (0, 0, 0)})

    # --- repos (2,4 s) : se balance d'avant en arriere comme une fleur dans le vent, la tete pivote, antennes qui vibrent
    a = m.anim('repos', 2.4, 'loop')
    fr = []
    for i in range(9):
        w = 2 * math.pi * i / 8
        fr.append((2.4 * i / 8, S(priere, {'corps': (0, 0, 4 * math.sin(w)), 'prothorax': (3 * math.sin(w), 0, -5 * math.sin(w)),
                                            'tete': (6, 14 * math.sin(w + 1.2), 0), 'abdomen': (2 * math.sin(w), 0, 0),
                                            'antenne_d': (6 * math.sin(3 * w), 0, 0), 'antenne_g': (-6 * math.sin(3 * w), 0, 0),
                                            **arms(35 + 3 * math.sin(w), 55 + 4 * math.sin(w), 6)}), 'catmullrom'))
    P(a, fr, bones=ALL)

    # --- marche (0,8 s) : pas alternes des quatre pattes, le corps tangue, les faux restent jointes
    a = m.anim('marche', 0.8, 'loop')
    fr = []
    for i in range(9):
        w = 2 * math.pi * i / 8
        s1, s2 = math.sin(w), math.sin(w + math.pi)
        legs = {}
        for k, ph in (('m', 0), ('a', math.pi)):
            for side, sx in (('d', 1), ('g', -1)):
                sw = math.sin(w + ph + (0 if sx > 0 else math.pi))
                legs[f'cuisse_{k}{side}'] = (0, (-20 if k == 'm' else 30) * sx + 22 * sw, (-50 + 12 * max(0, math.cos(w + ph))) * sx)
        fr.append((0.8 * i / 8, S(priere, {**legs, 'corps': (0, 4 * s1, 3 * s2), 'prothorax': (2 * s1, 0, 0), 'tete': (6, -4 * s1, 0)}), 'catmullrom'))
    P(a, fr, bones=ALL)
    P(a, [(0.8 * i / 8, {'corps': (0, 0.5 * abs(math.cos(2 * math.pi * i / 8)), 0)}, 'catmullrom') for i in range(9)], 'position', bones=['corps'])

    # --- fauchage (1,2 s, frappes 0,45 et 0,6) : se redresse, deplie les faux grandes ouvertes, frappe la droite puis la
    #     gauche en croix, puis les replie en priere
    a = m.anim('fauchage', 1.2, 'once')
    ouvre = S(priere, {'corps': (14, 0, 0), 'prothorax': (-16, 0, 0), 'tete': (-6, 0, 0), 'abdomen': (10, 0, 0),
                       'coxa_d': (60, -30, 30), 'femur_d': (70, 0, 0), 'faux_d': (110, 0, 0),
                       'coxa_g': (60, 30, -30), 'femur_g': (70, 0, 0), 'faux_g': (110, 0, 0)})
    frappe_d = S(ouvre, {'corps': (-10, -16, 0), 'prothorax': (14, 0, 0), 'tete': (8, 0, 0), 'coxa_d': (10, 20, 10), 'femur_d': (-30, 0, 0), 'faux_d': (165, 0, 0)})
    frappe_g = S(frappe_d, {'corps': (-12, 16, 0), 'coxa_g': (10, -20, -10), 'femur_g': (-30, 0, 0), 'faux_g': (165, 0, 0),
                            'coxa_d': (30, 0, 4), 'femur_d': (20, 0, 0), 'faux_d': (40, 0, 0)})
    P(a, [(0, priere), (0.3, ouvre), (0.4, S(ouvre, {'coxa_d': (75, -36, 36), 'femur_d': (85, 0, 0)})), (0.45, frappe_d, L), (0.52, S(frappe_d, {'coxa_g': (75, 36, -36), 'femur_g': (85, 0, 0)})),
          (0.6, frappe_g, L), (0.75, frappe_g), (1.2, priere)], bones=ALL)

    # --- eclosion (1,6 s, frappe 0,75) : se ramasse en bouton (faux serrees, lobes rabattus), puis s'ouvre d'un coup en
    #     grande fleur : faux ecartees, lobes et abdomen deployes, petales qui partent
    a = m.anim('eclosion', 1.6, 'once')
    bouton = S(priere, {'corps': (-10, 0, 0), 'prothorax': (20, 0, 0), 'tete': (20, 0, 0), 'abdomen': (-20, 0, 0),
                        **arms(20, 70, 0), **{f'lobe_{k}': (0, 0, (40 if k % 2 == 0 else -40)) for k in range(4)}})
    fleur = S(priere, {'corps': (16, 0, 0), 'prothorax': (-24, 0, 0), 'tete': (-20, 0, 0), 'abdomen': (30, 0, 0),
                       'coxa_d': (40, -60, 60), 'femur_d': (80, 0, 0), 'faux_d': (130, 0, 0),
                       'coxa_g': (40, 60, -60), 'femur_g': (80, 0, 0), 'faux_g': (130, 0, 0),
                       **{f'lobe_{k}': (0, 0, (-60 if k % 2 == 0 else 60)) for k in range(4)},
                       'antenne_d': (-30, 20, 0), 'antenne_g': (-30, -20, 0)})
    vib = [(0.5 + 0.04 * k, S(bouton, {'corps': (-10, 0, 3 * (-1) ** k)}), L) for k in range(5)]
    P(a, [(0, priere), (0.4, bouton)] + vib + [(0.75, fleur, L), (0.85, S(fleur, {'corps': (20, 0, 0)})), (1.1, fleur), (1.6, priere)], bones=ALL)
    P(a, [(0, {'corps': SC(1)}), (0.4, {'corps': (0.95, 0.92, 0.95)}), (0.7, {'corps': (0.92, 0.9, 0.92)}), (0.75, {'corps': (1.08, 1.08, 1.08)}, L),
          (0.95, {'corps': SC(1)}), (1.6, {'corps': SC(1)})], 'scale', bones=['corps'])

    # --- saisie (1,4 s, frappe 0,7) : se tasse ailes... faux armees, bondit (0,45 -> 0,7), referme les faux sur sa proie,
    #     la tient en la secouant, la relache
    a = m.anim('saisie', 1.4, 'once')
    tasse = S(priere, {'corps': (-6, 0, 0), 'prothorax': (10, 0, 0), 'tete': (-6, 0, 0), 'abdomen': (10, 0, 0), **arms(40, 60, 90, 20)})
    vol = S(priere, {'corps': (-20, 0, 0), 'prothorax': (-10, 0, 0), 'tete': (-10, 0, 0), 'abdomen': (-10, 0, 0), **arms(60, 20, 150, 30),
                     **{f'cuisse_{k}{s}': (0, (-60 if k == 'm' else 60) * sx, -10 * sx) for k in 'ma' for s, sx in (('d', 1), ('g', -1))}})
    serre = S(priere, {'corps': (-14, 0, 0), 'prothorax': (16, 0, 0), 'tete': (10, 0, 0), **arms(40, 10, 8, -6)})
    P(a, [(0, priere), (0.3, tasse), (0.45, vol, L), (0.6, S(vol, arms(70, 10, 165, 34))), (0.7, serre, L),
          (0.8, S(serre, {'corps': (-14, 0, 8)})), (0.9, S(serre, {'corps': (-14, 0, -8)})), (1.0, S(serre, {'corps': (-14, 0, 6)})), (1.1, serre), (1.4, priere)], bones=ALL)
    P(a, [(0, {'corps': (0, 0, 0)}), (0.3, {'corps': (0, -2.5, 0)}), (0.45, {'corps': (0, 3, 0)}), (0.6, {'corps': (0, 6, 0)}), (0.7, {'corps': (0, 0, 0)}, L),
          (1.4, {'corps': (0, 0, 0)})], 'position', bones=['corps'])

    # --- degats (0,4 s)
    a = m.anim('degats', 0.4, 'once')
    choc = S(priere, {'corps': (-14, 10, 10), 'prothorax': (-18, 0, 0), 'tete': (-20, -16, 0), **arms(20, 0, 60, 20)})
    P(a, [(0, priere), (0.06, choc, L), (0.4, priere)], bones=ALL)

    # --- mort (2,0 s, figee) : chancelle, les faux retombent, s'effondre sur le flanc, petales fanes
    a = m.anim('mort', 2.0, 'hold')
    chancelle = S(priere, {'corps': (10, 0, 20), 'prothorax': (-30, 0, 20), 'tete': (-30, 20, 0), **arms(40, 0, 80, 30)})
    sol = S(priere, {'corps': (0, 0, 80), 'prothorax': (30, 0, 10), 'tete': (20, 20, 0), 'abdomen': (-10, 0, 10), **arms(60, -10, 120, 20),
                     **{f'lobe_{k}': (0, 0, (30 if k % 2 == 0 else -30)) for k in range(4)}, 'antenne_d': (40, 0, 0), 'antenne_g': (40, 0, 0)})
    P(a, [(0, priere), (0.3, chancelle), (0.7, S(chancelle, {'corps': (14, 0, 40)})), (1.0, sol, L), (1.15, S(sol, {'corps': (0, 0, 74)})), (1.3, sol), (2.0, sol)], bones=ALL)
    P(a, [(0, {'corps': (0, 0, 0)}), (1.0, {'corps': (0, -6, 0)}, L), (2.0, {'corps': (0, -6, 0)})], 'position', bones=['corps'])
