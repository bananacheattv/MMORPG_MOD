# -*- coding: utf-8 -*-
"""Lustrelle : le grand lustre de la salle de bal, devenu vivant. Une colonne d'or terni, un coeur de cristal en guise
de visage, six bras courbes portant des bougies a flamme spectrale et des rangees de pampilles qui tintent.

Attaques : pampilles (secoue ses bras : une volee d'eclats de cristal), chute (monte, puis s'ecrase sur sa proie dans un
fracas de verre), eclat (toutes les bougies flambent : une onde de lumiere glacee aveugle)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import (P_SPECTRE, P_NOIR, OR, CRISTAL, CIRE, FLAMME, SPECTRE, NOIR, poser, S, hauteur)

KEY = 'lustrelle'
TITLE = 'Lustrelle'
CLS = 'Lustrelle'
ENTITY_CLASS = 'LustrelleEntity'
VISIBLE_BOX = (2.0, 2.2, 0)
VIEW_SCALE = 3.6
SHEET_SCALE = 2.4
GIF_SCALE = 2.4
NOMS = ('Lustrelle', 'Chandelier Wraith')
SONS = {
    'vol': (3, 'Des pampilles tintent', 'Crystal drops tinkle'),
    'rire': (2, 'La Lustrelle ricane', 'The Chandelier Wraith snickers'),
    'secoue': (1, 'Le lustre se secoue', 'The chandelier shakes'),
    'volee': (1, 'Des éclats de cristal volent', 'Crystal shards fly'),
    'eclat': (2, 'Un éclat de verre se brise', 'A shard shatters'),
    'monte': (1, 'La chaîne grince', 'The chain creaks'),
    'fracas': (1, 'Le lustre s’écrase', 'The chandelier crashes'),
    'lueur': (1, 'Les bougies flambent', 'The candles flare'),
    'cri': (2, 'Le cristal gémit', 'The crystal whines'),
    'mort': (1, 'Le lustre vole en éclats', 'The chandelier shatters'),
    'ambiance': (2, 'Un tintement de cristal', 'A crystal chime'),
}
FRAPPES = {'pampilles': 0.7, 'chute': 1.0, 'eclat': 0.9}

C = {'K': P_NOIR[0], 'V': P_SPECTRE[5], 'v': P_SPECTRE[3]}
VISAGE = stamp(['KK....KK', 'KVK..KVK', '.VV..VV.', '........', 'K.KKKK.K', '.K.KK.K.'], C, glow='Vv')
BRAS = 6


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 18, 0), 'racine')
    m.cube(co, 'chaine_1', (-1, 34, -1), (2, 4, 2), NOIR)
    m.cube(co, 'chaine_2', (-2, 37, -0.5), (4, 3, 1), NOIR)
    m.cube(co, 'couronne', (-5, 31, -5), (10, 3, 10), OR)
    m.cube(co, 'fut_haut', (-2, 24, -2), (4, 7, 4), OR)
    m.cube(co, 'coupe', (-6, 13, -6), (12, 3, 12), OR)
    m.cube(co, 'culot', (-3, 10, -3), (6, 3, 6), OR)
    for k, (x, z) in enumerate(((-5, -5), (4, -5), (-5, 4), (4, 4))):
        m.cube(co, f'gemme_{k}', (x, 28, z), (1, 3, 1), CRISTAL, share='gemme')
    te = m.bone('tete', (0, 20, 0), co)
    m.cube(te, 'coeur', (-4, 16, -4), (8, 8, 8), SPECTRE, deco={'north': [VISAGE]})
    pa = m.bone('pendeloque', (0, 10, 0), co)
    m.cube(pa, 'fil', (-0.5, 5, -0.5), (1, 5, 1), OR)
    m.cube(pa, 'goutte', (-2, 1, -2), (4, 4, 4), CRISTAL)
    for k in range(BRAS):
        yaw = k * 60 + 30
        # le bras part vers -z puis est tourne autour du fut
        ax = m.bone(f'axe_{k}', (0, 15, 0), co, rot=(0, yaw, 0))
        b = m.bone(f'bras_{k}', (0, 15, -5), ax)
        m.cube(b, f'branche_{k}', (-1, 13, -12), (2, 2, 7), OR, share='branche')
        m.cube(b, f'montee_{k}', (-1, 14, -14), (2, 4, 2), OR, share='montee')
        m.cube(b, f'bobeche_{k}', (-2.5, 18, -15.5), (5, 1, 5), OR, share='bobeche')
        m.cube(b, f'cire_{k}', (-1, 19, -14), (2, 5, 2), CIRE, share='cire')
        m.cube(b, f'flamme_{k}', (-1, 24, -14), (2, 3, 2), FLAMME, share='flamme')
        p = m.bone(f'pampille_{k}', (0, 18, -15), b)
        m.cube(p, f'perle_{k}', (-0.5, 13, -15.5), (1, 4, 1), CRISTAL, share='perle')
        m.cube(p, f'larme_{k}', (-1, 9, -16), (2, 4, 2), CRISTAL, share='larme')
    return m


COLORS = {'racine': 0, 'corps': 1, 'tete': 2, 'pendeloque': 3}


def animations(m):
    M = ek.M
    L = 'linear'
    ALL = ['corps', 'tete', 'pendeloque'] + [f'{n}_{k}' for k in range(BRAS) for n in ('bras', 'pampille')]
    P = poser(())

    def bras(x, px=0, onde=0.0, phase=0.0):
        """Tous les bras leves de x degres (x > 0 = vers le haut), pampilles ecartees de px, ondulation entre voisins."""
        d = {}
        for k in range(BRAS):
            w = math.sin(phase + k * 2.1) * onde
            d[f'bras_{k}'] = (x + w, 0, 0)
            d[f'pampille_{k}'] = (px + w * 1.5, 0, w)
        return d

    a = m.anim('repos', 3.0, 'loop')
    P(a, [(i * 0.5, M(bras(0, 0, 6, i * math.pi / 3), {'corps': (0, 0, 3 * math.sin(i * math.pi / 3)), 'pendeloque': (0, 0, -8 * math.sin(i * math.pi / 3))}))
          for i in range(7)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 4), (0.75, 6), (1.5, 4), (2.25, 2), (3.0, 4)])

    a = m.anim('vol', 1.6, 'loop')
    P(a, [(i * 0.4, M(bras(-6, -24, 7, i * math.pi / 2), {'corps': (-14, 30 * i, 0), 'pendeloque': (-30, 0, 0)}), L) for i in range(5)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 4), (0.4, 6), (0.8, 4), (1.2, 2), (1.6, 4)])

    a = m.anim('pampilles', 1.5, 'once')
    charge = M(bras(-22, 0), {'corps': (10, -60, 0), 'tete': (8, 0, 0)})
    jet = M(bras(28, 55), {'corps': (-18, 60, 0), 'tete': (-6, 0, 0), 'pendeloque': (40, 0, 0)})
    P(a, [(0, bras(0)), (0.45, charge), (0.55, M(charge, {'corps': (0, -12, 0)})), (0.7, jet, L), (0.95, M(jet, {'corps': (6, 30, 0)})), (1.5, bras(0))], bones=ALL)
    hauteur(P, a, 'corps', [(0, 4), (0.45, 1), (0.7, 7), (1.5, 4)])

    a = m.anim('chute', 2.2, 'once')
    monte = M(bras(-32, -10), {'corps': (0, 90, 0)})
    tombe = M(bras(40, 30), {'corps': (0, 450, 0), 'pendeloque': (0, 0, 0)})
    ecrase = M(bras(-44, -60), {'corps': (0, 450, 0), 'tete': (14, 0, 0), 'pendeloque': (80, 0, 0)})
    P(a, [(0, bras(0)), (0.6, monte), (0.85, M(monte, {'corps': (0, 90, 0)})), (1.0, ecrase, L), (1.15, M(tombe, {'corps': (0, 0, 6)})), (1.5, ecrase),
          (2.2, M(bras(0), {'corps': (0, 360, 0)}))], bones=ALL)

    a = m.anim('eclat', 1.8, 'once')
    ferme = M(bras(55, -20), {'corps': (0, -40, 0), 'tete': (0, 0, 0)})
    ouvre = M(bras(-8, 70), {'corps': (0, 40, 0), 'tete': (-12, 0, 0), 'pendeloque': (0, 0, 30)})
    P(a, [(0, bras(0)), (0.6, ferme), (0.75, M(ferme, {'corps': (0, -16, 0)})), (0.9, ouvre, L), (1.25, M(ouvre, {'corps': (0, 20, 0)})), (1.8, bras(0))], bones=ALL)
    P(a, [(0, {'tete': (1, 1, 1)}), (0.6, {'tete': (0.7, 0.7, 0.7)}), (0.9, {'tete': (1.5, 1.5, 1.5)}, L), (1.8, {'tete': (1, 1, 1)})], 'scale', bones=['tete'])
    hauteur(P, a, 'corps', [(0, 4), (0.6, 2), (0.9, 8), (1.8, 4)])

    a = m.anim('degats', 0.5, 'once')
    choc = M(bras(-16, 36, 14, 1.0), {'corps': (-18, 14, 12), 'pendeloque': (30, 0, 20)})
    P(a, [(0, bras(0)), (0.07, choc, L), (0.24, M(bras(8, -14), {'corps': (8, -6, -6)})), (0.5, bras(0))], bones=ALL)

    a = m.anim('mort', 2.4, 'hold')
    lache = M(bras(16, 40, 18, 0.5), {'corps': (10, 40, -10)})
    sol = M(bras(-30, 70, 24, 2.0), {'corps': (22, 80, 34), 'tete': (20, 0, 0), 'pendeloque': (0, 0, 80)})
    P(a, [(0, bras(0)), (0.5, lache), (1.0, sol, L), (1.2, M(sol, {'corps': (-6, 0, -8)})), (1.35, sol), (2.4, sol)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 4), (0.5, 6), (1.0, -12), (1.2, -9), (1.35, -12), (2.4, -12)])
    P(a, [(0, {'tete': (1, 1, 1)}), (1.0, {'tete': (1, 1, 1)}), (2.4, {'tete': (0.2, 0.2, 0.2)})], 'scale', bones=['tete'])
