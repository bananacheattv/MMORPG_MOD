# -*- coding: utf-8 -*-
"""Cadrevif : un portrait d'ancetre qui a quitte son mur. Un lourd cadre dore sur quatre pieds de lion, la toile
craquelee d'ou le visage se penche, et deux mains peintes qui sortent du tableau.

Attaques : regard (les yeux s'allument : un faisceau glace devant lui), mains (ses bras de peinture courent sous le
sol : des mains jaillissent en ligne), peinture (crache un paquet de couleur qui reste en flaque)."""
import entity_kit as ek
from entity_kit import stamp
from style import (P_SPECTRE, P_NOIR, P_PRUNE, P_BLANC, P_BOIS, NOIR, BLANC, PALE, OR, BOIS, PRUNE, SPECTRE, poser, S, hauteur)

KEY = 'cadrevif'
TITLE = 'Cadrevif'
CLS = 'Cadrevif'
ENTITY_CLASS = 'CadrevifEntity'
VISIBLE_BOX = (1.8, 2.4, 0)
VIEW_SCALE = 3.4
SHEET_SCALE = 2.4
GIF_SCALE = 2.4
NOMS = ('Cadrevif', 'Living Portrait')
SONS = {
    'pas': (4, 'Des pieds de bois cognent', 'Wooden feet knock'),
    'craque': (2, 'La toile craque', 'The canvas creaks'),
    'ouvre': (1, 'Les yeux s’ouvrent', 'The eyes open'),
    'regard': (1, 'Un regard glacé', 'A freezing gaze'),
    'plonge': (1, 'La toile se déchire', 'The canvas rips'),
    'mains': (1, 'Des mains jaillissent', 'Hands burst out'),
    'crache': (1, 'De la peinture gicle', 'Paint spurts'),
    'splatch': (1, 'La peinture s’écrase', 'Paint splatters'),
    'cri': (2, 'Le cadre gémit', 'The frame groans'),
    'mort': (1, 'Le cadre se brise', 'The frame breaks'),
    'ambiance': (2, 'Une voix murmure dans la toile', 'A voice whispers from the canvas'),
}
FRAPPES = {'regard': 0.85, 'mains': 0.8, 'peinture': 0.7}

C = {'K': P_NOIR[0], 'V': P_SPECTRE[5], 'v': P_SPECTRE[3], 'P': P_PRUNE[2], 'p': P_PRUNE[1], 'b': P_BOIS[3], 'w': P_BLANC[2]}
YEUX = stamp(['KKK..KKK', 'KVv..vVK', '........', '...ww...', '..KKKK..', '.K....K.'], C, glow='Vv')
CRAQUELE = stamp(['P...p......b', '.p......P...', '.....b......', 'b.......p...', '...P.......P'], C)


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 8, 0), 'racine')
    m.cube(co, 'toile', (-9, 10, -1), (18, 24, 2), PRUNE, deco={'north': [CRAQUELE]})
    m.cube(co, 'dos', (-10, 9, 1), (20, 26, 1), BOIS)
    m.cube(co, 'cadre_bas', (-12, 7, -3), (24, 4, 6), OR)
    m.cube(co, 'cadre_haut', (-12, 33, -3), (24, 4, 6), OR)
    m.cube(co, 'cadre_g', (-12, 11, -3), (4, 22, 6), OR)
    m.cube(co, 'cadre_d', (8, 11, -3), (4, 22, 6), OR)
    m.cube(co, 'fronton', (-5, 37, -2), (10, 3, 4), OR)
    m.cube(co, 'fleuron', (-2, 40, -2), (4, 3, 4), OR)
    for k, (x, y) in enumerate(((-13, 6), (9, 6), (-13, 34), (9, 34))):
        m.cube(co, f'coin_{k}', (x, y, -4), (4, 4, 2), OR, share='coin')
    te = m.bone('tete', (0, 22, 0), co)
    m.cube(te, 'visage', (-4, 22, -4), (8, 9, 3), PALE, deco={'north': [YEUX]})
    m.cube(te, 'perruque', (-5.5, 29, -4.5), (11, 4, 4), BLANC)
    m.cube(te, 'boucle_g', (-6, 22, -3), (2, 7, 2), BLANC)
    m.cube(te, 'boucle_d', (4, 22, -3), (2, 7, 2), BLANC, share=None)
    m.cube(co, 'fraise', (-5, 19, -3), (10, 3, 2), BLANC)
    m.cube(co, 'habit', (-7, 11, -2), (14, 8, 1), NOIR)
    for side, sx in (('d', 1), ('g', -1)):
        b = m.bone(f'bras_{side}', (6 * sx, 18, -2), co)
        m.cube(b, f'manche_{side}', (6 * sx - 2, 12, -5), (4, 7, 4), NOIR, share='manche')
        mn = m.bone(f'main_{side}', (6 * sx, 12, -3), b)
        m.cube(mn, f'paume_{side}', (6 * sx - 2, 8, -5), (4, 4, 3), PALE, share='paume')
        for i in range(3):
            m.cube(mn, f'doigt_{side}{i}', (6 * sx - 2 + i * 1.5, 4, -4.5), (1, 4, 1), PALE, share='doigt')
    for n, (sx, sz) in enumerate(((1, -1), (-1, -1), (1, 1), (-1, 1))):
        p = m.bone(f'patte_{n}', (9 * sx, 8, 2 * sz), 'racine')
        m.cube(p, f'cuisse_{n}', (9 * sx - 2, 3, 2 * sz - 2 + 2 * sz), (4, 5, 4), BOIS, share='cuisse')
        m.cube(p, f'griffe_{n}', (9 * sx - 3, 0, 2 * sz - 4 + 3 * sz), (6, 3, 6), OR, share='griffe')
    return m


COLORS = {'racine': 0, 'corps': 1, 'tete': 2, 'bras_d': 3, 'bras_g': 4}


def animations(m):
    M = ek.M
    ALL = ['corps', 'tete', 'bras_d', 'main_d', 'bras_g', 'main_g', 'patte_0', 'patte_1', 'patte_2', 'patte_3']
    P = poser(('corps', 'tete'))
    garde = {'bras_d': (12, 0, 10), 'bras_g': (12, 0, -10)}

    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, garde), (0.75, M(garde, {'corps': (2, 0, 1.5), 'tete': (0, 18, 6), 'bras_d': (8, 0, 4)})), (1.5, garde),
          (2.25, M(garde, {'corps': (2, 0, -1.5), 'tete': (0, -18, -6), 'bras_g': (8, 0, -4)})), (3.0, garde)], 'rotation', 'catmullrom', bones=ALL)

    a = m.anim('marche', 1.2, 'loop')                  # demarche en crabe, le cadre chaloupe
    p1 = M(garde, {'corps': (6, 6, 8), 'patte_0': (30, 0, 0), 'patte_3': (30, 0, 0), 'patte_1': (-22, 0, 0), 'patte_2': (-22, 0, 0), 'bras_d': (-12, 0, 6), 'bras_g': (24, 0, 0)})
    p2 = M(garde, {'corps': (6, -6, -8), 'patte_1': (30, 0, 0), 'patte_2': (30, 0, 0), 'patte_0': (-22, 0, 0), 'patte_3': (-22, 0, 0), 'bras_g': (-12, 0, -6), 'bras_d': (24, 0, 0)})
    P(a, [(0, p1), (0.6, p2), (1.2, p1)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.3, 1.5), (0.6, 0), (0.9, 1.5), (1.2, 0)])

    # regard : le visage sort de la toile, les mains s'agrippent au cadre
    a = m.anim('regard', 1.9, 'once')
    fixe = S(garde, {'corps': (-8, 0, 0), 'tete': (-14, 0, 0), 'bras_d': (60, 0, 46), 'bras_g': (60, 0, -46), 'main_d': (40, 0, 0), 'main_g': (40, 0, 0)})
    jet = S(fixe, {'corps': (14, 0, 0), 'tete': (6, 0, 0)})
    P(a, [(0, garde), (0.65, fixe), (0.85, jet, 'linear'), (1.45, jet), (1.9, garde)], bones=ALL)
    P(a, [(0, {'tete': (0, 0, 0)}), (0.65, {'tete': (0, 0, -1)}), (0.85, {'tete': (0, 0, -6)}, 'linear'), (1.45, {'tete': (0, 0, -6)}), (1.9, {'tete': (0, 0, 0)})],
      'position', bones=['tete'])

    # mains : se cabre puis abat le cadre, les bras plongent dans le sol
    a = m.anim('mains', 1.8, 'once')
    cabre = S(garde, {'corps': (-24, 0, 0), 'tete': (-10, 0, 0), 'bras_d': (150, 0, 24), 'bras_g': (150, 0, -24), 'patte_0': (30, 0, 0), 'patte_1': (30, 0, 0)})
    abat = S(garde, {'corps': (42, 0, 0), 'tete': (-20, 0, 0), 'bras_d': (30, 0, 8), 'bras_g': (30, 0, -8), 'patte_2': (-20, 0, 0), 'patte_3': (-20, 0, 0)})
    P(a, [(0, garde), (0.6, cabre), (0.8, abat, 'linear'), (1.25, abat), (1.8, garde)], bones=ALL)
    P(a, [(0, {'bras_d': (1, 1, 1), 'bras_g': (1, 1, 1)}), (0.6, {'bras_d': (1.2, 1.3, 1.2), 'bras_g': (1.2, 1.3, 1.2)}),
          (0.85, {'bras_d': (1.3, 2.0, 1.3), 'bras_g': (1.3, 2.0, 1.3)}), (1.25, {'bras_d': (1.3, 2.0, 1.3), 'bras_g': (1.3, 2.0, 1.3)}),
          (1.8, {'bras_d': (1, 1, 1), 'bras_g': (1, 1, 1)})], 'scale', bones=['bras_d', 'bras_g'])

    # peinture : la tete recule dans la toile puis crache
    a = m.anim('peinture', 1.5, 'once')
    gonfle = S(garde, {'corps': (-14, 10, 0), 'tete': (-24, 0, 8), 'bras_d': (-30, 0, 30), 'bras_g': (-30, 0, -30)})
    crache = S(garde, {'corps': (20, -6, 0), 'tete': (16, 0, 0), 'bras_d': (70, 0, 26), 'bras_g': (70, 0, -26)})
    P(a, [(0, garde), (0.5, gonfle), (0.62, M(gonfle, {'corps': (-4, 0, 0)})), (0.7, crache, 'linear'), (1.0, crache), (1.5, garde)], bones=ALL)
    P(a, [(0, {'tete': (1, 1, 1)}), (0.5, {'tete': (1.25, 1.25, 1)}), (0.7, {'tete': (0.9, 0.9, 1)}, 'linear'), (1.5, {'tete': (1, 1, 1)})], 'scale', bones=['tete'])

    a = m.anim('degats', 0.5, 'once')
    choc = M(garde, {'corps': (-18, 8, 10), 'tete': (-10, -20, 0), 'bras_d': (30, 0, 30), 'bras_g': (30, 0, -30)})
    P(a, [(0, garde), (0.07, choc, 'linear'), (0.22, M(choc, {'corps': (10, -6, -8)})), (0.5, garde)], bones=ALL)

    # mort : il chancelle et s'abat face contre terre, pattes ecartees
    a = m.anim('mort', 2.2, 'hold')
    chancelle = S(garde, {'corps': (-18, 0, 10), 'tete': (-20, 20, 10), 'bras_d': (130, 0, 40), 'bras_g': (120, 0, -40)})
    plat = S(garde, {'corps': (86, 0, 0), 'tete': (10, 0, 0), 'bras_d': (100, 0, 60), 'bras_g': (100, 0, -60), 'patte_0': (0, 0, 50), 'patte_1': (0, 0, -50),
                     'patte_2': (0, 0, 50), 'patte_3': (0, 0, -50)})
    P(a, [(0, garde), (0.6, chancelle), (1.2, plat, 'linear'), (1.35, M(plat, {'corps': (-7, 0, 0)})), (1.5, plat), (2.2, plat)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.6, 1), (1.2, -5), (2.2, -5)])
