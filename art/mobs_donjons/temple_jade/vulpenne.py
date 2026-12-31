# -*- coding: utf-8 -*-
"""Vulpenne : renarde-esprit blanche a trois queues, masque peint de vermillon, grelot d'or, flammes follettes turquoise.
Attaques : griffes (double coup), feux follets (trois orbes chercheurs), mirage (disparait et ressurgit)."""
import entity_kit as ek
from style import BLANC, PALE, ROUGE, OR, NOIR, FEU, YEUX_OR, poser, S, hauteur

KEY, TITLE, CLS = 'vulpenne', 'Vulpenne', 'Vulpenne'
ENTITY_CLASS = 'VulpenneEntity'
VISIBLE_BOX = (1.8, 1.8, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 3.8, 2.6, 2.6
NOMS = ('Vulpenne', 'Spirit Vixen')
SONS = {
    'pas': (4, 'Des pattes légères trottinent', 'Light paws patter'),
    'glapit': (2, 'La Vulpenne glapit', 'The Spirit Vixen yelps'),
    'griffes': (1, 'Des griffes fendent l’air', 'Claws slash the air'),
    'feux': (1, 'Des feux follets s’allument', 'Foxfires ignite'),
    'brule': (2, 'Un feu follet éclate', 'A foxfire bursts'),
    'mirage': (1, 'La renarde s’évapore', 'The vixen vanishes'),
    'cri': (2, 'La Vulpenne couine', 'The Spirit Vixen whines'),
    'mort': (1, 'L’esprit s’éteint', 'The spirit fades'),
    'ambiance': (2, 'Un rire de renarde', 'A fox laughs'),
}
FRAPPES = {'griffes': 0.45, 'feux': 0.8, 'mirage': 0.6}


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 11, 1), 'racine')
    m.cube(co, 'poitrine', (-4.5, 8, -7), (9, 9, 8), BLANC)
    m.cube(co, 'reins', (-3.5, 9, 1), (7, 7, 8), BLANC)
    m.cube(co, 'plastron', (-3, 8, -8), (6, 7, 1), PALE)
    m.cube(co, 'cordon', (-5, 15, -7.5), (10, 1.5, 9), ROUGE)
    m.cube(co, 'grelot', (-1.5, 12.5, -9.5), (3, 3, 2), OR)
    te = m.bone('tete', (0, 17, -6), co)
    m.cube(te, 'crane', (-5, 15, -13), (10, 8, 7), BLANC)
    m.cube(te, 'museau', (-2, 16, -18), (4, 3, 5), BLANC)
    m.cube(te, 'truffe', (-1, 18, -18.6), (2, 1.5, 1), NOIR)
    m.cube(te, 'marque', (-1, 21, -13.4), (2, 3, 0.6), ROUGE)
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'oeil_{side}', (2.6 * sx - 1.4, 19.5, -13.3), (2.8, 1.2, 0.5), YEUX_OR, share='oeil')
        m.cube(te, f'fard_{side}', (3 * sx - 1.5, 20.8, -13.2), (3, 0.8, 0.4), ROUGE, share='fard')
        m.cube(te, f'joue_{side}', (5.5 * sx - 1.5, 15, -11), (3, 4, 3), PALE, share='joue')
        o = m.bone(f'oreille_{side}', (3.5 * sx, 23, -8), te)
        m.cube(o, f'pavillon_{side}', (3.5 * sx - 2, 22.5, -9), (4, 6, 2), BLANC, share='pavillon')
        m.cube(o, f'interieur_{side}', (3.5 * sx - 1, 23, -9.4), (2, 4, 0.5), ROUGE, share='interieur')
    for nom, x, z in (('patte_ad', 3, -5), ('patte_ag', -3, -5), ('patte_rd', 3, 7), ('patte_rg', -3, 7)):
        h = m.bone(nom, (x, 10, z), 'racine')
        m.cube(h, f'jambe_{nom}', (x - 1.5, 2, z - 1.5), (3, 9, 3), BLANC, share='jambe')
        m.cube(h, f'pied_{nom}', (x - 2, 0, z - 3), (4, 2.5, 4.5), ROUGE, share='pied')
    for i, (x, nom) in enumerate(((-3, 'queue_g'), (0, 'queue_c'), (3, 'queue_d'))):
        q = m.bone(nom, (x, 13, 8), co)
        m.cube(q, f'base_{nom}', (x - 1.5, 11.5, 8), (3, 3, 6), BLANC, share='qbase')
        b = m.bone(f'{nom}_b', (x, 13, 14), q)
        m.cube(b, f'panache_{nom}', (x - 3, 10, 13), (6, 6, 9), BLANC, share='panache')
        m.cube(b, f'pointe_{nom}', (x - 2, 11, 22), (4, 4, 4), FEU, share='qpointe')
    return m


COLORS = {'racine': 0, 'corps': 1, 'tete': 2, 'queue_c': 3, 'queue_g': 4, 'queue_d': 5}


def animations(m):
    M = ek.M
    L = 'linear'
    QS = ['queue_g', 'queue_c', 'queue_d', 'queue_g_b', 'queue_c_b', 'queue_d_b']
    ALL = ['corps', 'tete', 'oreille_d', 'oreille_g', 'patte_ad', 'patte_ag', 'patte_rd', 'patte_rg'] + QS
    P = poser(('corps', 'tete'))
    g = {'queue_g': (30, -30, 0), 'queue_c': (48, 0, 0), 'queue_d': (30, 30, 0), 'queue_g_b': (24, -10, 0), 'queue_c_b': (28, 0, 0), 'queue_d_b': (24, 10, 0)}

    def vague(k):
        return {'queue_g': (0, 14 * k, 0), 'queue_c': (8 * k, 0, 0), 'queue_d': (0, 14 * k, 0), 'queue_g_b': (-6 * k, 16 * k, 0), 'queue_d_b': (6 * k, 16 * k, 0), 'queue_c_b': (-10 * k, 8 * k, 0)}

    a = m.anim('repos', 2.8, 'loop')
    P(a, [(0, M(g, vague(1))), (0.7, M(g, {'tete': (-4, 14, 8)})), (1.4, M(g, vague(-1))), (2.1, M(g, {'tete': (2, -14, -8), 'oreille_d': (-14, 0, 0)})), (2.8, M(g, vague(1)))],
      'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.7, 0.5), (1.4, 0), (2.1, 0.5), (2.8, 0)])

    a = m.anim('marche', 0.8, 'loop')
    p1 = M(g, vague(0.8), {'patte_ad': (36, 0, 0), 'patte_ag': (26, 0, 0), 'patte_rd': (-36, 0, 0), 'patte_rg': (-26, 0, 0), 'corps': (6, 0, 0), 'tete': (-4, 0, 0)})
    p2 = M(g, vague(-0.8), {'patte_ad': (-36, 0, 0), 'patte_ag': (-26, 0, 0), 'patte_rd': (36, 0, 0), 'patte_rg': (26, 0, 0), 'corps': (-6, 0, 0), 'tete': (4, 0, 0)})
    P(a, [(0, p1), (0.4, p2), (0.8, p1)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.2, 2), (0.4, 0), (0.6, 2), (0.8, 0)])

    a = m.anim('griffes', 1.1, 'once')
    leve = S(g, {'corps': (-24, 0, 0), 'tete': (14, 0, 0), 'patte_ad': (100, 0, 10), 'patte_ag': (60, 0, -10)})
    c1 = S(leve, {'patte_ad': (30, 0, -30), 'patte_ag': (110, 0, -10), 'corps': (6, 16, 0)})
    c2 = S(leve, {'patte_ag': (30, 0, 30), 'patte_ad': (50, 0, 0), 'corps': (8, -16, 0)})
    P(a, [(0, g), (0.3, leve), (0.45, c1, L), (0.7, c2, L), (1.1, g)], bones=ALL)

    a = m.anim('feux', 1.7, 'once')
    charge = S(g, {'corps': (-26, 0, 0), 'tete': (-24, 0, 0), 'patte_ad': (40, 0, 0), 'patte_ag': (40, 0, 0), 'queue_g': (80, -46, 0), 'queue_c': (96, 0, 0), 'queue_d': (80, 46, 0),
                   'queue_g_b': (30, 0, 0), 'queue_c_b': (30, 0, 0), 'queue_d_b': (30, 0, 0)})
    lance = S(charge, {'corps': (14, 0, 0), 'tete': (6, 0, 0), 'patte_ad': (0, 0, 0), 'patte_ag': (0, 0, 0), 'queue_g': (50, -20, 0), 'queue_c': (60, 0, 0), 'queue_d': (50, 20, 0)})
    P(a, [(0, g), (0.65, charge), (0.8, lance, L), (1.2, lance), (1.7, g)], bones=ALL)

    a = m.anim('mirage', 1.4, 'once')
    boule = S(g, {'corps': (20, 0, 0), 'tete': (26, 0, 0), 'queue_g': (80, -60, 0), 'queue_c': (110, 0, 0), 'queue_d': (80, 60, 0)})
    P(a, [(0, g), (0.45, boule), (0.6, M(boule, {'corps': (0, 180, 0)}), L), (1.0, M(boule, {'corps': (-30, 360, 0)})), (1.4, M(g, {'corps': (0, 360, 0)}))], bones=ALL)
    P(a, [(0, {'racine': (1, 1, 1)}), (0.4, {'racine': (1, 1, 1)}), (0.6, {'racine': (0.05, 1.3, 0.05)}, L), (0.8, {'racine': (0.05, 1.3, 0.05)}), (0.95, {'racine': (1, 1, 1)}),
          (1.4, {'racine': (1, 1, 1)})], 'scale', bones=['racine'])

    a = m.anim('degats', 0.45, 'once')
    c = M(g, {'corps': (-14, 12, 8), 'tete': (-20, -16, 10), 'oreille_d': (40, 0, 0), 'oreille_g': (40, 0, 0)})
    P(a, [(0, g), (0.07, c, L), (0.22, M(c, {'corps': (8, -8, -4)})), (0.45, g)], bones=ALL)

    a = m.anim('mort', 2.2, 'hold')
    hurle = S(g, {'corps': (-30, 0, 0), 'tete': (-42, 0, 0), 'patte_rd': (30, 0, 0), 'patte_rg': (30, 0, 0)})
    couche = S(g, {'corps': (4, 0, 74), 'tete': (30, 0, 14), 'patte_ad': (40, 0, 0), 'patte_ag': (50, 0, 0), 'patte_rd': (-40, 0, 0), 'patte_rg': (-50, 0, 0),
                   'queue_g': (-10, -10, 0), 'queue_c': (0, 0, 0), 'queue_d': (-10, 10, 0), 'queue_g_b': (0, 0, 0), 'queue_c_b': (0, 0, 0), 'queue_d_b': (0, 0, 0)})
    P(a, [(0, g), (0.6, hurle), (1.3, couche, L), (2.2, couche)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.6, 2), (1.3, -6), (2.2, -7)])
