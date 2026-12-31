#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chimerat : gros rat de laboratoire a deux tetes, queue de scorpion greffee, tubes d'acide dans l'echine. Rapide.
Attaques : morsure (les deux tetes), dard (la queue crache un dard empoisonne), charge (fonce et renverse)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'chimerat', 'Chimérat', 'Chimerat'
ENTITY_CLASS = 'ChimeratEntity'
VISIBLE_BOX = (2.4, 1.8, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 3.0, 2.2, 2.2
NOMS = ('Chimérat', 'Chimera Rat')
SONS = {'pas': (3, 'Des griffes trottinent', 'Claws skitter'), 'cri': (2, 'Le Chimérat couine', 'The Chimera Rat squeals'), 'mort': (1, 'Le Chimérat expire', 'The Chimera Rat dies'), 'ambiance': (2, 'Le Chimérat couine', 'The Chimera Rat squeaks'), 'couine': (2, 'Le Chimérat siffle', 'The Chimera Rat hisses'), 'morsure': (1, 'Deux mâchoires claquent', 'Two jaws snap'), 'dard': (1, 'Un dard fuse', 'A stinger flies'), 'pique': (1, 'Le dard se plante', 'The stinger strikes'), 'charge': (1, 'Le Chimérat charge', 'The Chimera Rat charges')}
FRAPPES = {'morsure': 0.5, 'dard': 0.7, 'charge': 0.6}

def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 11, 2), 'racine')
    m.cube(co, 'poitrail', (-7, 6, -7), (14, 11, 10), POIL)
    m.cube(co, 'arriere', (-6, 7, 3), (12, 10, 10), POIL)
    m.cube(co, 'ventre', (-5, 5.5, -5), (10, 2, 15), ROSE)
    m.cube(co, 'couture', (-6.3, 7, 2.5), (12.6, 10.5, 1), CUIR)
    for i, z in enumerate((-3, 2, 7)):
        m.cube(co, f'tube{i}', (-1.5, 17, z), (3, 5, 3), ACIDE, share='tube')
        m.cube(co, f'capuchon{i}', (-2, 21.5, z - 0.5), (4, 1.5, 4), LAITON, share='capuchon')
    for side, sx in (('d', 1), ('g', -1)):
        te = m.bone(f'tete_{side}', (4 * sx, 14, -6), co)
        m.cube(te, f'crane_{side}', (4.5 * sx - 3.5, 11, -13), (7, 7, 8), POIL, share='crane')
        m.cube(te, f'museau_{side}', (4.5 * sx - 2, 11.5, -18), (4, 4, 5), ROSE, share='museau')
        m.cube(te, f'oreille_{side}', (4.5 * sx - 2.5 + 2 * sx, 17, -9), (5, 5, 1), ROSE, share='oreille')
        m.cube(te, f'oeil_{side}', (4.5 * sx - 1 + 2 * sx, 14.5, -13.5), (2, 2, 1), YEUX, share='oeil')
        m.cube(te, f'incisive_{side}', (4.5 * sx - 1, 9.5, -17.8), (2, 2.5, 1), IVOIRE, share='incisive')
        mc = m.bone(f'machoire_{side}', (4.5 * sx, 11.5, -9), te)
        m.cube(mc, f'menton_{side}', (4.5 * sx - 2, 9, -16), (4, 2, 8), CHAIR, share='menton')
    for nom, x, z in (('patte_ad', 7, -4), ('patte_ag', -7, -4), ('patte_rd', 6.5, 9), ('patte_rg', -6.5, 9)):
        h = m.bone(nom, (x, 9, z), 'racine')
        m.cube(h, f'cuisse_{nom}', (x - 2, 4, z - 2.5), (4, 7, 5), POIL, share='cuisse')
        b = m.bone(f'bas_{nom[6:]}', (x, 4, z), h)
        m.cube(b, f'canon_{nom}', (x - 1.5, 1, z - 1.5), (3, 4, 3), CHAIR, share='canon')
        m.cube(b, f'pied_{nom}', (x - 2, 0, z - 4), (4, 2, 6), ROSE, share='pied')
    q1 = m.bone('queue', (0, 14, 13), co)
    m.cube(q1, 'q1', (-2.5, 13, 12), (5, 5, 8), CHAIR)
    q2 = m.bone('queue2', (0, 16, 20), q1)
    m.cube(q2, 'q2', (-2, 15, 19), (4, 11, 4), CUIR)
    q3 = m.bone('queue3', (0, 26, 21), q2)
    m.cube(q3, 'q3', (-2, 25, 13), (4, 4, 10), CUIR)
    m.cube(q3, 'poche', (-3, 24, 8), (6, 6, 6), ACIDE)
    m.cube(q3, 'dard', (-1, 25, 3), (2, 2, 5), IVOIRE)
    return m


COLORS = {'racine': 0, 'corps': 1, 'tete_d': 2, 'tete_g': 3, 'queue': 4}


def animations(m):
    M = ek.M
    L = 'linear'
    ALL = ['corps', 'tete_d', 'tete_g', 'machoire_d', 'machoire_g', 'queue', 'queue2', 'queue3', 'patte_ad', 'patte_ag', 'patte_rd', 'patte_rg', 'bas_ad', 'bas_ag', 'bas_rd', 'bas_rg']
    P = poser(('corps', 'tete_d', 'tete_g', 'machoire_d', 'machoire_g'))
    g = {'tete_d': (0, -12, 0), 'tete_g': (0, 12, 0)}

    a = m.anim('repos', 2.0, 'loop')
    P(a, [(0, g), (0.5, M(g, {'tete_d': (-10, -12, 8), 'machoire_d': (20, 0, 0), 'queue': (0, 10, 0), 'queue3': (10, 0, 0)})), (1.0, g),
          (1.5, M(g, {'tete_g': (-10, 12, -8), 'machoire_g': (20, 0, 0), 'queue': (0, -10, 0), 'queue3': (-6, 0, 0)})), (2.0, g)], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.5, 0.5), (1.0, 0), (1.5, 0.5), (2.0, 0)])

    a = m.anim('marche', 0.5, 'loop')
    p1 = M(g, {'patte_ad': (40, 0, 0), 'patte_ag': (40, 0, 0), 'patte_rd': (-40, 0, 0), 'patte_rg': (-40, 0, 0), 'bas_ad': (-20, 0, 0), 'bas_ag': (-20, 0, 0), 'corps': (-6, 0, 0), 'queue': (10, 0, 0)})
    p2 = M(g, {'patte_ad': (-30, 0, 0), 'patte_ag': (-30, 0, 0), 'patte_rd': (30, 0, 0), 'patte_rg': (30, 0, 0), 'bas_rd': (-30, 0, 0), 'bas_rg': (-30, 0, 0), 'corps': (8, 0, 0), 'queue': (-10, 0, 0)})
    P(a, [(0, p1), (0.25, p2), (0.5, p1)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 1.5), (0.25, 0), (0.5, 1.5)])

    a = m.anim('morsure', 1.1, 'once')
    arme = S(g, {'corps': (-14, 0, 0), 'tete_d': (-24, -36, 0), 'tete_g': (-24, 36, 0), 'machoire_d': (46, 0, 0), 'machoire_g': (46, 0, 0)})
    happe = S(g, {'corps': (14, 0, 0), 'tete_d': (14, 8, 0), 'tete_g': (14, -8, 0), 'patte_rd': (-22, 0, 0), 'patte_rg': (-22, 0, 0)})
    P(a, [(0, g), (0.35, arme), (0.5, happe, L), (0.75, M(happe, {'corps': (0, 12, 0)})), (1.1, g)], bones=ALL)

    a = m.anim('dard', 1.4, 'once')
    arme = S(g, {'corps': (10, 0, 0), 'queue': (30, 0, 0), 'queue2': (16, 0, 0), 'queue3': (20, 0, 0)})
    tire = S(g, {'corps': (16, 0, 0), 'queue': (-30, 0, 0), 'queue2': (-22, 0, 0), 'queue3': (-20, 0, 0)})
    P(a, [(0, g), (0.55, arme), (0.7, tire, L), (0.95, tire), (1.4, g)], bones=ALL)

    a = m.anim('charge', 1.6, 'once')
    ramasse = S(g, {'corps': (16, 0, 0), 'patte_ad': (30, 0, 0), 'patte_ag': (30, 0, 0), 'bas_ad': (-50, 0, 0), 'bas_ag': (-50, 0, 0), 'tete_d': (16, -10, 0), 'tete_g': (16, 10, 0), 'queue': (-20, 0, 0)})
    P(a, [(0, g), (0.45, ramasse), (0.6, M(ramasse, p1), L), (0.72, M(ramasse, p2), L), (0.84, M(ramasse, p1), L), (0.96, M(ramasse, p2), L), (1.1, ramasse), (1.6, g)], bones=ALL)

    a = m.anim('degats', 0.45, 'once')
    c = M(g, {'corps': (-14, 8, 8), 'tete_d': (-20, -16, 0), 'tete_g': (-20, 16, 0), 'machoire_d': (30, 0, 0), 'machoire_g': (30, 0, 0)})
    P(a, [(0, g), (0.07, c, L), (0.22, M(c, {'corps': (6, -8, -4)})), (0.45, g)], bones=ALL)

    a = m.anim('mort', 2.0, 'hold')
    flanc = S(g, {'corps': (0, 0, 80), 'tete_d': (30, -20, 0), 'tete_g': (40, 20, 0), 'machoire_d': (30, 0, 0), 'machoire_g': (30, 0, 0), 'patte_ad': (30, 0, 80), 'patte_ag': (50, 0, 80),
                  'patte_rd': (-30, 0, 80), 'patte_rg': (-50, 0, 80), 'queue2': (-60, 0, 0), 'queue3': (-30, 0, 0)})
    P(a, [(0, g), (0.3, M(g, {'corps': (-24, 0, 0), 'machoire_d': (40, 0, 0), 'machoire_g': (40, 0, 0)})), (0.9, flanc, L), (2.0, flanc)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.3, 3), (0.9, -4), (2.0, -4.5)])
