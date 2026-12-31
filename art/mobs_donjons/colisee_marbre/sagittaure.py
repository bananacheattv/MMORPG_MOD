# -*- coding: utf-8 -*-
"""Sagittaure : centaure archer. Attaques : fleche, pluie de fleches (zones annoncees), ruade."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'sagittaure', 'Sagittaure', 'Sagittaure'
ENTITY_CLASS = 'SagittaureEntity'
VISIBLE_BOX = (3.6, 3.8, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 1.9, 1.5, 1.5
NOMS = ('Sagittaure', 'Sagittaur')
SONS = {'pas': (3, 'Des sabots claquent', 'Hooves clatter'), 'voix': (2, 'Le Sagittaure souffle', 'The Sagittaur snorts'), 'fleche': (1, 'Un arc claque', 'A bow twangs'), 'pluie': (1, 'Des flèches pleuvent', 'Arrows rain down'), 'ruade': (1, 'Des sabots frappent', 'Hooves kick'), 'eclat': (1, 'Une flèche se plante', 'An arrow hits'), 'cri': (2, 'Le Sagittaure hennit', 'The Sagittaur neighs'), 'mort': (1, "Le Sagittaure s'abat", 'The Sagittaur falls'), 'ambiance': (2, 'Un cheval renâcle', 'A horse snorts')}
FRAPPES = {'fleche': 0.65, 'pluie': 0.6, 'ruade': 0.55}
L = 'linear'


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 20, 4), 'racine')
    m.cube(co, 'tronc', (-6, 14, -8), (12, 12, 26), CRIN)
    m.cube(co, 'poitrail', (-6.5, 15, -10), (13, 12, 4), BRONZE)
    m.cube(co, 'caparacon', (-6.5, 18, 2), (13, 9, 9), POURPRE)
    m.cube(co, 'frange', (-7, 17, 2), (14, 1, 9), BRONZE)
    bu = m.bone('buste', (0, 26, -6), co)
    m.cube(bu, 'ventre', (-4, 25, -10), (8, 6, 6), PEAU)
    m.cube(bu, 'ceinture', (-5, 24, -10.5), (10, 3, 7), BRONZE)
    m.cube(bu, 'torse', (-6, 31, -10.5), (12, 9, 7), PEAU)
    m.cube(bu, 'baudrier', (-6.5, 33, -11), (13, 2, 8), CUIR)
    m.cube(bu, 'carquois', (1, 30, -3.5), (5, 13, 4), CUIR)
    for k, x in enumerate((1.5, 3.5, 5)):
        m.cube(bu, f'empenne{k}', (x, 43, -2.5 + k % 2), (1, 4, 2), BLANC, share='emp')
    te = m.bone('tete', (0, 40, -7), bu)
    m.cube(te, 'visage', (-3.5, 40, -10.5), (7, 7, 7), PEAU)
    m.cube(te, 'barbe', (-3, 37, -11), (6, 4, 2), CRIN)
    m.cube(te, 'cheveux', (-4, 45, -9), (8, 3, 8), CRIN)
    m.cube(te, 'criniere', (-2, 33, -3.5), (4, 14, 2), CRIN)
    m.cube(te, 'laurier', (-4.5, 45, -11), (9, 1, 9), BRONZE)
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'oeil_{side}', (1.8 * sx - 1, 44, -11), (2, 1, 1), YEUX, share='oeil')
        br = m.bone(f'bras_{side}', (7 * sx, 38, -7), bu)
        m.cube(br, f'haut_{side}', (8 * sx - 2, 31, -9), (4, 9, 4), PEAU, share='haut')
        av = m.bone(f'avant_{side}', (8 * sx, 32, -7), br)
        m.cube(av, f'av_{side}', (8 * sx - 2, 24, -9), (4, 8, 4), PEAU, share='av')
        m.cube(av, f'brassard_{side}', (8 * sx - 2.5, 25, -9.5), (5, 5, 5), BRONZE, share='brassard')
    arc = m.bone('arc', (-8, 25, -7), 'avant_g')
    m.cube(arc, 'poignee', (-9, 24, -9), (2, 2, 4), CUIR)
    m.cube(arc, 'branche_h', (-8.5, 24.5, -19), (1, 1, 10), BRONZE)
    m.cube(arc, 'branche_b', (-8.5, 24.5, -5), (1, 1, 10), BRONZE)
    m.cube(arc, 'bout_h', (-8.5, 26, -21), (1, 1, 3), MARBRE)
    m.cube(arc, 'bout_b', (-8.5, 26, 4), (1, 1, 3), MARBRE)
    m.cube(arc, 'corde', (-8.5, 27, -20), (1, 1, 26), BLANC)
    for side, sx in (('d', 1), ('g', -1)):
        for nom, z in (('av', -5), ('ar', 15)):
            p = m.bone(f'patte_{nom}_{side}', (4.5 * sx, 17, z), 'racine')
            m.cube(p, f'cuisse_{nom}_{side}', (4.5 * sx - 2.5, 9, z - 3), (5, 10, 6), CRIN, share='cuisse')
            b = m.bone(f'bas_{nom}_{side}', (4.5 * sx, 9, z), p)
            m.cube(b, f'canon_{nom}_{side}', (4.5 * sx - 1.5, 3, z - 1.5), (3, 7, 3), CRIN, share='canon')
            m.cube(b, f'fanon_{nom}_{side}', (4.5 * sx - 2, 3, z - 2), (4, 2, 4), BLANC, share='fanon')
            m.cube(b, f'sabot_{nom}_{side}', (4.5 * sx - 2.5, 0, z - 3), (5, 3, 5), OMBRE, share='sabot')
    q = m.bone('queue', (0, 25, 18), co)
    m.cube(q, 'q1', (-2, 19, 18), (4, 7, 5), CRIN)
    m.cube(q, 'q2', (-2.5, 8, 21), (5, 12, 4), CRIN)
    return m


COLORS = {"racine": 0, "corps": 1, "buste": 2, "tete": 3}


def animations(m):
    M = ek.M
    ALL = ['corps', 'buste', 'tete', 'bras_d', 'bras_g', 'avant_d', 'avant_g', 'arc', 'queue'] + [f'{p}_{n}_{s}' for p in ('patte', 'bas') for n in ('av', 'ar') for s in 'dg']
    P = poser(('corps', 'buste', 'tete', 'queue'))
    g = {'bras_g': (34, 0, -10), 'avant_g': (44, 0, 0), 'arc': (-74, 0, 0), 'bras_d': (6, 0, 10), 'avant_d': (20, 0, 0), 'queue': (10, 0, 0)}

    def pattes(ad, ag, rd, rg, bad=0, bag=0, brd=0, brg=0):
        return {'patte_av_d': (ad, 0, 0), 'patte_av_g': (ag, 0, 0), 'patte_ar_d': (rd, 0, 0), 'patte_ar_g': (rg, 0, 0),
                'bas_av_d': (bad, 0, 0), 'bas_av_g': (bag, 0, 0), 'bas_ar_d': (brd, 0, 0), 'bas_ar_g': (brg, 0, 0)}
    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, g), (0.75, M(g, {'tete': (0, 18, 0), 'queue': (0, 0, 20), 'patte_av_d': (30, 0, 0), 'bas_av_d': (-60, 0, 0)})), (1.5, g),
          (2.25, M(g, {'tete': (0, -18, 0), 'queue': (0, 0, -20), 'buste': (0, -10, 0)})), (3.0, g)], 'rotation', 'catmullrom', bones=ALL)
    a = m.anim('marche', 0.8, 'loop')
    p1 = M(g, pattes(36, -28, -28, 36, -20, -60, -40, -10), {'queue': (16, 0, 10)})
    p2 = M(g, pattes(-28, 36, 36, -28, -60, -20, -10, -40), {'queue': (16, 0, -10)})
    P(a, [(0, p1), (0.4, p2), (0.8, p1)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.2, 1.5), (0.4, 0), (0.6, 1.5), (0.8, 0)])
    a = m.anim('fleche', 1.4, 'once')
    bande = S(g, {'buste': (0, -36, 0), 'tete': (0, 34, 0), 'bras_g': (92, -30, 0), 'avant_g': (0, 0, 0), 'arc': (-92, 0, 0), 'bras_d': (86, -36, 0), 'avant_d': (116, 0, 0)})
    tire = S(bande, {'bras_d': (80, 40, 30), 'avant_d': (40, 0, 0), 'arc': (-64, 0, 0), 'buste': (-6, -30, 0)})
    P(a, [(0, g), (0.55, bande), (0.9, bande), (0.98, tire, L), (1.15, tire), (1.4, g)], bones=ALL)
    a = m.anim('pluie', 2.0, 'once')
    ciel = S(g, M(pattes(-12, -12, 22, 22, 10, 10, -40, -40), {'corps': (-8, 0, 0), 'buste': (-30, -26, 0), 'tete': (-22, 26, 0), 'bras_g': (150, -16, 0), 'avant_g': (0, 0, 0), 'arc': (-92, 0, 0), 'bras_d': (142, -20, 0), 'avant_d': (100, 0, 0)}))
    cles = [(0, g), (0.7, ciel)]
    for i in range(3):
        cles.append((0.95 + 0.25 * i, S(ciel, {'avant_d': (30, 0, 0), 'bras_d': (120, 30, 20)}), L))
        cles.append((1.1 + 0.25 * i, ciel, L))
    cles.append((2.0, g))
    P(a, cles, bones=ALL)
    a = m.anim('ruade', 1.4, 'once')
    cabre = S(g, M(pattes(86, 70, -8, -8, -104, -90, 0, 0), {'corps': (-34, 0, 0), 'buste': (16, 0, 0), 'queue': (-20, 0, 0), 'patte_ar_d': (-34, 0, 0), 'patte_ar_g': (-34, 0, 0), 'bras_d': (60, 0, 30)}))
    frappe = S(g, M(pattes(30, 30, 0, 0, 0, 0, 0, 0), {'corps': (6, 0, 0), 'buste': (14, 0, 0)}))
    P(a, [(0, g), (0.55, cabre), (0.77, frappe, L), (1.0, frappe), (1.4, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.55, 7), (0.77, -1), (1.4, 0)])
    for s in 'dg':
        hauteur(P, a, f'patte_av_{s}', [(0, 0), (0.55, 13), (0.77, 0), (1.4, 0)])
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, g), (0.08, M(g, pattes(20, -10, 0, 0, -40, 0, 0, 0), {'corps': (-8, 0, 6), 'buste': (-16, 10, 0), 'tete': (-14, -12, 8)}), L), (0.45, g)], bones=ALL)
    a = m.anim('mort', 2.4, 'hold')
    plie = S(g, M(pattes(-40, -40, 40, 40, 110, 110, -104, -104), {'buste': (20, 0, 0), 'tete': (20, 0, 10), 'arc': (-20, 0, -40)}))
    couche = S(plie, M({'corps': (0, 0, 16), 'buste': (30, 0, 26), 'tete': (30, 0, 20), 'bras_d': (30, 0, 50), 'bras_g': (30, 0, -30), 'queue': (40, 0, 0)}, pattes(70, 60, -60, -68, 10, 20, -14, -10)))
    P(a, [(0, g), (0.45, cabre), (1.1, plie, L), (1.8, couche, L), (2.4, couche)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.45, 4), (1.1, -10), (1.8, -14), (2.4, -14.5)])
    for s in 'dg':
        for n in ('av', 'ar'):
            hauteur(P, a, f'patte_{n}_{s}', [(0, 0), (1.1, -10), (1.8, -14), (2.4, -14.5)])
