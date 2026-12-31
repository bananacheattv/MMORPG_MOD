# -*- coding: utf-8 -*-
"""Majordome : le maitre d'hotel qui sert encore des invites disparus. Tres grand, tres droit, queue-de-pie, masque de
porcelaine a monocle ; un plateau d'argent dans la main gauche, une clochette de service dans la droite.

Attaques : plateau (lance le plateau, qui file en tournoyant), clochette (sonne le service : trois ondes glaciales),
revers (gifle de gant blanc et coup de candelabre en arc)."""
import entity_kit as ek
from entity_kit import stamp
from style import (P_SPECTRE, P_NOIR, P_OR, NOIR, BLANC, PALE, OR, ACIER, PRUNE, SPECTRE, FLAMME, CIRE, poser, S, hauteur)

KEY = 'majordome'
TITLE = 'Majordome'
CLS = 'Majordome'
ENTITY_CLASS = 'MajordomeEntity'
VISIBLE_BOX = (1.4, 2.6, 0)
VIEW_SCALE = 3.4
SHEET_SCALE = 2.4
GIF_SCALE = 2.4
NOMS = ('Majordome', 'Spectral Butler')
SONS = {
    'pas': (4, 'Des souliers vernis claquent', 'Polished shoes click'),
    'hum': (2, 'Le Majordome toussote', 'The Butler clears his throat'),
    'arme': (1, 'Le plateau se lève', 'The tray rises'),
    'lance': (1, 'Le plateau file', 'The tray flies'),
    'fracas': (1, 'Le plateau sonne', 'The tray clangs'),
    'cloche': (1, 'La clochette sonne', 'The service bell rings'),
    'revers': (1, 'Le candélabre fend l’air', 'The candelabra cuts the air'),
    'cri': (2, 'La porcelaine craque', 'Porcelain cracks'),
    'mort': (1, 'Le Majordome s’effondre', 'The Butler collapses'),
    'ambiance': (2, 'Une clochette tinte au loin', 'A bell tinkles far away'),
}
FRAPPES = {'plateau': 0.7, 'clochette': 0.85, 'revers': 0.65}

C = {'K': P_NOIR[0], 'V': P_SPECTRE[5], 'v': P_SPECTRE[3], 'o': P_OR[5]}
MASQUE = stamp(['......', 'KK.ooo', 'VK.oVo', '...ooo', '......', '.KKKK.'], C, glow='V')
BOUTONS = stamp(['o..o', '....', 'o..o', '....', 'o..o'], C)


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    ba = m.bone('bassin', (0, 18, 0), 'racine')
    m.cube(ba, 'hanches', (-4, 17, -2.5), (8, 3, 5), NOIR)
    for side, sx in (('d', 1), ('g', -1)):
        c = m.bone(f'cuisse_{side}', (2 * sx, 18, 0), ba)
        m.cube(c, f'femur_{side}', (2 * sx - 1.5, 9, -1.5), (3, 9, 3), NOIR, share='femur')
        t = m.bone(f'tibia_{side}', (2 * sx, 9, 0), c)
        m.cube(t, f'jambe_{side}', (2 * sx - 1.5, 2, -1.5), (3, 7, 3), NOIR, share='jambe')
        m.cube(t, f'soulier_{side}', (2 * sx - 2, 0, -4), (4, 2, 6), NOIR, share='soulier')
    co = m.bone('corps', (0, 20, 0), ba)
    m.cube(co, 'buste', (-5, 20, -3), (10, 12, 6), NOIR)
    m.cube(co, 'gilet', (-2.5, 20.5, -3.5), (5, 9, 1), PRUNE, deco={'north': [BOUTONS]})
    m.cube(co, 'plastron', (-2, 27, -4), (4, 5, 1), BLANC)
    m.cube(co, 'noeud', (-2.5, 30.5, -4.5), (5, 2, 1), NOIR)
    m.cube(co, 'epaules', (-6, 29, -3), (12, 3, 6), NOIR)
    qu = m.bone('queue', (0, 20, 2), co)
    for side, x in (('d', 0.5), ('g', -3.5)):
        m.cube(qu, f'pan_{side}', (x, 8, 2), (3, 12, 1), NOIR, share='pan')
    te = m.bone('tete', (0, 32, 0), co)
    m.cube(te, 'cou', (-1.5, 32, -1.5), (3, 2, 3), PALE)
    m.cube(te, 'masque', (-3, 34, -3), (6, 8, 6), BLANC, deco={'north': [MASQUE]})
    m.cube(te, 'cheveux', (-3.5, 40, -2.5), (7, 3, 6), NOIR)
    m.cube(te, 'favori', (-3.5, 35, 0), (1, 5, 3), PALE)
    m.cube(te, 'favori_d', (2.5, 35, 0), (1, 5, 3), PALE, share=None)
    for side, sx in (('d', 1), ('g', -1)):
        b = m.bone(f'bras_{side}', (7 * sx, 30, 0), co)
        m.cube(b, f'humerus_{side}', (7 * sx - 1.5, 22, -1.5), (3, 9, 3), NOIR, share='humerus')
        ab = m.bone(f'avant_bras_{side}', (7 * sx, 22, 0), b)
        m.cube(ab, f'radius_{side}', (7 * sx - 1.5, 15, -1.5), (3, 7, 3), NOIR, share='radius')
        mn = m.bone(f'main_{side}', (7 * sx, 15, 0), ab)
        m.cube(mn, f'gant_{side}', (7 * sx - 1.5, 12, -2), (3, 3, 4), BLANC, share='gant')
        if side == 'd':   # clochette de service
            m.cube(mn, 'manche', (6.5, 9, -0.5), (1, 3, 1), NOIR)
            m.cube(mn, 'cloche_haut', (5.5, 7, -1.5), (3, 2, 3), OR)
            m.cube(mn, 'cloche_bas', (4.5, 4, -2.5), (5, 3, 5), OR)
        else:             # plateau et chandelle
            pl = m.bone('plateau', (-7, 12, -2), mn)
            m.cube(pl, 'disque', (-13, 10, -8), (12, 1, 12), ACIER)
            m.cube(pl, 'bord', (-14, 11, -7), (1, 1, 10), OR)
            m.cube(pl, 'bord_d', (-1, 11, -7), (1, 1, 10), OR)
            m.cube(pl, 'bougeoir', (-9, 11, -4), (4, 2, 4), OR)
            m.cube(pl, 'chandelle', (-8, 13, -3), (2, 4, 2), CIRE)
            m.cube(pl, 'flamme', (-8, 17, -3), (2, 3, 2), FLAMME)
    return m


COLORS = {'racine': 0, 'bassin': 1, 'corps': 2, 'tete': 3, 'bras_d': 4, 'bras_g': 5, 'plateau': 6}


def animations(m):
    M = ek.M
    L = 'linear'
    ALL = ['bassin', 'corps', 'tete', 'queue', 'bras_d', 'avant_bras_d', 'main_d', 'bras_g', 'avant_bras_g', 'main_g', 'plateau',
           'cuisse_d', 'tibia_d', 'cuisse_g', 'tibia_g']
    P = poser(('corps', 'tete', 'bassin'))
    # tres droit : le plateau tenu a plat devant lui (avant-bras a l'equerre, main compensee), la clochette le long du corps
    garde = {'bras_g': (15, 0, -8), 'avant_bras_g': (75, 0, 0), 'main_g': (-90, 0, 0), 'bras_d': (6, 0, 6), 'avant_bras_d': (20, 0, 0)}

    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, garde), (0.75, M(garde, {'corps': (-1.5, 0, 0), 'tete': (0, 14, 8)})), (1.5, garde),
          (2.25, M(garde, {'corps': (-1.5, 0, 0), 'tete': (0, -14, -6), 'bras_d': (6, 0, 3)})), (3.0, garde)], 'rotation', 'catmullrom', bones=ALL)

    a = m.anim('marche', 1.4, 'loop')                  # pas glisses et compasses
    p1 = M(garde, {'cuisse_d': (24, 0, 0), 'tibia_d': (-6, 0, 0), 'cuisse_g': (-18, 0, 0), 'tibia_g': (-22, 0, 0), 'corps': (3, 4, 0), 'bras_d': (-16, 0, 0),
                   'queue': (-10, 0, 3)})
    p2 = M(garde, {'cuisse_g': (24, 0, 0), 'tibia_g': (-6, 0, 0), 'cuisse_d': (-18, 0, 0), 'tibia_d': (-22, 0, 0), 'corps': (3, -4, 0), 'bras_d': (20, 0, 0),
                   'queue': (-10, 0, -3)})
    P(a, [(0, p1), (0.7, p2), (1.4, p1)], bones=ALL)
    hauteur(P, a, 'bassin', [(0, -0.4), (0.35, 0.6), (0.7, -0.4), (1.05, 0.6), (1.4, -0.4)])

    # plateau : l'arme comme un disque sur le cote, puis le lance
    a = m.anim('plateau', 1.6, 'once')
    arme = S(garde, {'corps': (4, -55, 0), 'tete': (0, 50, 0), 'bras_g': (60, 0, -70), 'avant_bras_g': (60, 0, 40), 'main_g': (-60, 0, 0),
                     'bras_d': (30, 0, 30), 'cuisse_d': (20, 0, 0), 'cuisse_g': (-18, 0, 0)})
    jet = S(garde, {'corps': (16, 40, 0), 'tete': (-8, -30, 0), 'bras_g': (92, 0, -6), 'avant_bras_g': (6, 0, 0), 'main_g': (-20, 0, 0),
                    'bras_d': (-30, 0, 20), 'queue': (-20, 0, 0)})
    P(a, [(0, garde), (0.5, arme), (0.62, M(arme, {'corps': (0, -8, 0)})), (0.7, jet, L), (1.1, M(jet, {'corps': (4, 8, 0)})), (1.6, garde)], bones=ALL)
    P(a, [(0, {'plateau': (1, 1, 1)}), (0.68, {'plateau': (1, 1, 1)}), (0.7, {'plateau': (0, 0, 0)}, L), (1.35, {'plateau': (0, 0, 0)}),
          (1.45, {'plateau': (1, 1, 1)}), (1.6, {'plateau': (1, 1, 1)})], 'scale', bones=['plateau'])

    # clochette : leve haut la cloche et la secoue
    a = m.anim('clochette', 2.0, 'once')
    leve = S(garde, {'corps': (-8, 0, 0), 'tete': (-10, -10, -8), 'bras_d': (150, 0, 24), 'avant_bras_d': (24, 0, 0)})
    keys = [(0, garde), (0.6, leve)]
    for i in range(6):
        keys.append((0.85 + i * 0.13, M(leve, {'main_d': (40 if i % 2 == 0 else -40, 0, 0), 'corps': (6 if i % 2 == 0 else 0, 0, 0)}), L))
    keys += [(1.65, leve), (2.0, garde)]
    P(a, keys, bones=ALL)

    # revers : grand coup du bras droit en arc
    a = m.anim('revers', 1.4, 'once')
    charge = S(garde, {'corps': (0, -60, 0), 'tete': (0, 50, 0), 'bras_d': (80, 0, 90), 'avant_bras_d': (30, 0, 0), 'cuisse_d': (18, 0, 0)})
    fend = S(garde, {'corps': (12, 56, 0), 'tete': (-6, -44, 0), 'bras_d': (90, 0, -50), 'avant_bras_d': (6, 0, 0), 'cuisse_g': (22, 0, 0),
                     'tibia_g': (-20, 0, 0), 'queue': (-14, 0, -12)})
    P(a, [(0, garde), (0.45, charge), (0.55, M(charge, {'corps': (0, -8, 0)})), (0.65, fend, L), (0.95, M(fend, {'corps': (0, 6, 0)})), (1.4, garde)], bones=ALL)

    a = m.anim('degats', 0.5, 'once')
    choc = M(garde, {'corps': (-14, 10, 0), 'tete': (-12, -20, 16), 'bras_d': (-10, 0, 16)})
    P(a, [(0, garde), (0.07, choc, L), (0.22, M(choc, {'corps': (8, -6, 0)})), (0.5, garde)], bones=ALL)

    # mort : une derniere reverence, puis il tombe a genoux et le masque pique vers le sol
    a = m.anim('mort', 2.6, 'hold')
    salut = S(garde, {'corps': (50, 0, 0), 'tete': (10, 0, 0), 'bras_d': (60, 0, -30), 'avant_bras_d': (90, 0, 0)})
    genoux = S(garde, {'corps': (16, 0, 6), 'tete': (30, 0, 14), 'bras_d': (6, 0, 16), 'bras_g': (10, 0, -30), 'avant_bras_g': (10, 0, 0),
                       'main_g': (0, 0, 0), 'cuisse_d': (10, 0, 6), 'tibia_d': (-100, 0, 0), 'cuisse_g': (14, 0, -6), 'tibia_g': (-100, 0, 0)})
    fin = S(genoux, {'corps': (66, 0, 12), 'tete': (44, 16, 24), 'bras_d': (80, 0, 34)})
    P(a, [(0, garde), (0.7, salut), (1.1, salut), (1.6, genoux, L), (2.1, fin), (2.6, fin)], bones=ALL)
    hauteur(P, a, 'bassin', [(0, 0), (1.1, 0), (1.6, -9), (2.6, -9)])
    P(a, [(0, {'plateau': (1, 1, 1)}), (1.5, {'plateau': (1, 1, 1)}), (1.6, {'plateau': (0, 0, 0)}), (2.6, {'plateau': (0, 0, 0)})], 'scale', bones=['plateau'])
