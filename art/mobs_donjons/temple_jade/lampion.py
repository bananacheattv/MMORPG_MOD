# -*- coding: utf-8 -*-
"""Lampion : lanterne de papier hantee : gueule dechiree qui tire la langue, un gros oeil, pampilles de soie ; elle flotte.
Attaques : flamme (boule de feu), pluie (braises qui tombent), eclat (se gonfle et souffle une onde de feu)."""
import entity_kit as ek
from entity_kit import stamp
from style import P_NOIR, P_OR, P_BLANC, PAPIER, ROUGE, OR, NOIR, BLANC, FEU, poser, S, hauteur

KEY, TITLE, CLS = 'lampion', 'Lampion', 'Lampion'
ENTITY_CLASS = 'LampionEntity'
VISIBLE_BOX = (1.4, 2.4, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 3.6, 2.4, 2.4
NOMS = ('Lampion', 'Haunted Lantern')
SONS = {
    'pas': (3, 'Du papier bruisse', 'Paper rustles'),
    'rire': (2, 'Le Lampion ricane', 'The Lantern snickers'),
    'flamme': (1, 'Une flamme jaillit', 'A flame spurts'),
    'brule': (2, 'La flamme éclate', 'The flame bursts'),
    'pluie': (1, 'Les braises montent', 'Embers rise'),
    'gonfle': (1, 'Le papier se tend', 'The paper swells'),
    'eclat': (1, 'Le Lampion flamboie', 'The Lantern flares'),
    'cri': (2, 'Le papier se froisse', 'Paper crumples'),
    'mort': (1, 'La lanterne se consume', 'The lantern burns out'),
    'ambiance': (2, 'Une flamme crépite', 'A flame crackles'),
}
FRAPPES = {'flamme': 0.6, 'pluie': 0.9, 'eclat': 1.25}

C = {'K': P_NOIR[0], 'o': P_OR[5], 'w': P_BLANC[5]}
OEIL = stamp(['.KKKK.', 'KwwwwK', 'KwooKK', 'KwoKwK', 'KwwwwK', '.KKKK.'], C, glow='wo')


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 22, 0), 'racine')
    m.cube(co, 'ventre', (-8, 17, -8), (16, 11, 16), PAPIER)
    m.cube(co, 'epaule', (-6.5, 28, -6.5), (13, 3, 13), PAPIER)
    m.cube(co, 'hanche', (-6.5, 14, -6.5), (13, 3, 13), PAPIER)
    for i, y in enumerate((19.5, 25)):
        m.cube(co, f'cercle{i}', (-8.3, y, -8.3), (16.6, 0.8, 16.6), ROUGE, share='cercle')
    m.cube(co, 'oeil', (-3, 21.5, -8.6), (6, 6, 0.5), PAPIER, deco={'north': [OEIL]})
    m.cube(co, 'gueule', (-6, 16.5, -8.5), (12, 3.5, 0.5), NOIR)
    for i, x in enumerate((-5, -2, 1, 4)):
        m.cube(co, f'dent{i}', (x, 18.5, -9), (1.5, 1.8, 0.5), BLANC, share='dent')
    la = m.bone('langue', (0, 17, -8.5), co)
    m.cube(la, 'langue1', (-2.5, 11, -9.6), (5, 6.5, 1), ROUGE)
    ch = m.bone('chapeau', (0, 31, 0), co)
    m.cube(ch, 'couvercle', (-6, 31, -6), (12, 2.5, 12), NOIR)
    m.cube(ch, 'liseret', (-6.5, 30.5, -6.5), (13, 1, 13), OR)
    m.cube(ch, 'anse', (-4, 33.5, -0.5), (8, 1, 1), OR)
    m.cube(ch, 'anse_d', (3, 33, -0.5), (1, 3, 1), OR, share='anse')
    m.cube(ch, 'anse_g', (-4, 33, -0.5), (1, 3, 1), OR, share='anse')
    m.cube(ch, 'crochet', (-3.5, 36, -0.5), (7, 1, 1), OR)
    ba = m.bone('pampille', (0, 14, 0), co)
    m.cube(ba, 'culot', (-4.5, 12, -4.5), (9, 2, 9), NOIR)
    m.cube(ba, 'noeud', (-1.5, 9.5, -1.5), (3, 2.5, 3), OR)
    m.cube(ba, 'glands', (-2.5, 3, -2.5), (5, 6.5, 5), ROUGE)
    for side, sx in (('d', 1), ('g', -1)):
        r = m.bone(f'ruban_{side}', (7 * sx, 30, 0), co)
        m.cube(r, f'soie_{side}', (7.5 * sx - 0.5, 14, -1.5), (1, 16, 3), ROUGE, share='soie')
        f = m.bone(f'feu_{side}', (13 * sx, 20, 0), co)
        m.cube(f, f'follet_{side}', (13 * sx - 1.5, 18.5, -1.5), (3, 3, 3), FEU, share='follet')
    return m


COLORS = {'racine': 0, 'corps': 1, 'chapeau': 2, 'langue': 3, 'pampille': 4, 'ruban_d': 5, 'ruban_g': 6}


def animations(m):
    M = ek.M
    L = 'linear'
    ALL = ['corps', 'chapeau', 'langue', 'pampille', 'ruban_d', 'ruban_g']
    P = poser(('corps',))
    g = {'ruban_d': (0, 0, 10), 'ruban_g': (0, 0, -10)}

    def bal(k):
        return M(g, {'corps': (0, 0, 7 * k), 'pampille': (10 * k, 0, -14 * k), 'ruban_d': (14 * k, 0, 8 * k), 'ruban_g': (-14 * k, 0, 8 * k), 'langue': (8 + 12 * k, 0, 0)})

    a = m.anim('repos', 2.4, 'loop')
    P(a, [(0, bal(1)), (0.6, bal(0)), (1.2, bal(-1)), (1.8, bal(0)), (2.4, bal(1))], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.6, 2), (1.2, 0), (1.8, -1.5), (2.4, 0)])

    a = m.anim('marche', 1.2, 'loop')
    P(a, [(0, M(bal(1.3), {'corps': (10, 0, 0)})), (0.6, M(bal(-1.3), {'corps': (10, 0, 0)})), (1.2, M(bal(1.3), {'corps': (10, 0, 0)}))], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.3, 2), (0.6, 0), (0.9, 2), (1.2, 0)])

    a = m.anim('flamme', 1.3, 'once')
    recul = S(g, {'corps': (-24, 0, 0), 'langue': (-30, 0, 0), 'pampille': (-30, 0, 0)})
    souffle = S(g, {'corps': (20, 0, 0), 'langue': (70, 0, 0), 'pampille': (36, 0, 0), 'ruban_d': (-30, 0, 20), 'ruban_g': (-30, 0, -20)})
    P(a, [(0, g), (0.45, recul), (0.6, souffle, L), (0.9, souffle), (1.3, g)], bones=ALL)

    a = m.anim('pluie', 1.8, 'once')
    P(a, [(0, g), (0.45, M(g, {'corps': (0, 180, 14), 'ruban_d': (0, 0, 60), 'ruban_g': (0, 0, -60)})), (0.9, M(g, {'corps': (-26, 540, 0), 'ruban_d': (0, 0, 110), 'ruban_g': (0, 0, -110), 'langue': (50, 0, 0)}), L),
          (1.3, M(g, {'corps': (-8, 700, 0), 'ruban_d': (0, 0, 50), 'ruban_g': (0, 0, -50)})), (1.8, M(g, {'corps': (0, 720, 0)}))], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.9, 8), (1.8, 0)])

    a = m.anim('eclat', 2.2, 'once')
    P(a, [(0, g)] + [(0.2 + 0.1 * i, M(g, {'corps': (0, 0, (4 + i) * (-1) ** i), 'pampille': (0, 0, -20 * (-1) ** i)}), L) for i in range(10)]
      + [(1.25, M(g, {'ruban_d': (0, 0, 130), 'ruban_g': (0, 0, -130), 'langue': (80, 0, 0)}), L), (1.6, M(g, {'ruban_d': (0, 0, 80), 'ruban_g': (0, 0, -80)})), (2.2, g)], bones=ALL)
    P(a, [(0, {'corps': (1, 1, 1)}), (1.15, {'corps': (1.3, 1.25, 1.3)}), (1.25, {'corps': (0.85, 0.9, 0.85)}, L), (1.45, {'corps': (1.1, 1.05, 1.1)}), (1.7, {'corps': (1, 1, 1)}),
          (2.2, {'corps': (1, 1, 1)})], 'scale', bones=['corps'])

    a = m.anim('degats', 0.45, 'once')
    c = M(g, {'corps': (-20, 30, 18), 'pampille': (-40, 0, 30), 'chapeau': (0, 0, -16)})
    P(a, [(0, g), (0.07, c, L), (0.22, M(c, {'corps': (10, -40, -24)})), (0.45, g)], bones=ALL)

    a = m.anim('mort', 2.4, 'hold')
    sol = S(g, {'corps': (20, 40, 70), 'chapeau': (30, 0, 40), 'langue': (-40, 0, 0), 'ruban_d': (0, 0, 80), 'ruban_g': (0, 0, -20), 'pampille': (60, 0, 0)})
    P(a, [(0, g), (0.3, bal(2)), (0.5, bal(-2)), (1.2, sol, L), (2.4, sol)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.5, 5), (1.2, -14), (2.4, -15)])
    P(a, [(0, {'corps': (1, 1, 1)}), (1.2, {'corps': (1, 1, 1)}), (2.4, {'corps': (0.8, 0.5, 0.8)})], 'scale', bones=['corps'])
