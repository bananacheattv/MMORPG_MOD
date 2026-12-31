# -*- coding: utf-8 -*-
"""Heaumevide : l'armure d'apparat du vestibule, vide. Le heaume flotte au-dessus d'un gorgerin beant ou brule une
lueur froide ; il traine une grande epee a deux mains et une cape en lambeaux.

Attaques : taille (grand arc a deux mains), pieu (plante l'epee : des lames spectrales jaillissent en ligne), heaume
(jette son propre heaume, qui mord puis revient)."""
import entity_kit as ek
from entity_kit import stamp
from style import (P_SPECTRE, P_NOIR, P_OR, ACIER, OR, PRUNE, SPECTRE, NOIR, BOIS, poser, S, hauteur)

KEY = 'heaumevide'
TITLE = 'Heaumevide'
CLS = 'Heaumevide'
ENTITY_CLASS = 'HeaumevideEntity'
VISIBLE_BOX = (1.8, 2.6, 0)
VIEW_SCALE = 3.2
SHEET_SCALE = 2.2
GIF_SCALE = 2.2
NOMS = ('Heaumevide', 'Hollow Armor')
SONS = {
    'pas': (4, 'Des solerets frappent le parquet', 'Armored feet strike the floor'),
    'echo': (2, 'Une voix résonne dans l’armure', 'A voice echoes in the armor'),
    'leve': (1, 'L’épée se lève', 'The sword rises'),
    'taille': (1, 'L’épée fauche', 'The sword sweeps'),
    'plante': (1, 'L’épée se plante', 'The sword is planted'),
    'lames': (1, 'Des lames jaillissent', 'Blades burst out'),
    'jette': (1, 'Le heaume s’envole', 'The helm flies off'),
    'morsure': (1, 'Le heaume claque', 'The helm snaps'),
    'cri': (2, 'L’armure sonne', 'The armor rings'),
    'mort': (1, 'L’armure s’écroule', 'The armor falls to pieces'),
    'ambiance': (2, 'Du métal grince tout seul', 'Metal creaks on its own'),
}
FRAPPES = {'taille': 0.75, 'pieu': 0.9, 'heaume': 0.65}

C = {'K': P_NOIR[0], 'V': P_SPECTRE[5], 'v': P_SPECTRE[3], 'o': P_OR[4]}
VISIERE = stamp(['oooooooo', 'KKKKKKKK', 'KVVKKVVK', 'KKKKKKKK', '.K.K.K..', '.K.K.K..'], C, glow='V')


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    ba = m.bone('bassin', (0, 15, 0), 'racine')
    m.cube(ba, 'braconniere', (-6, 14, -4), (12, 4, 8), ACIER)
    m.cube(ba, 'ceinture', (-6.5, 17, -4.5), (13, 2, 9), OR)
    m.cube(ba, 'tabard', (-3, 8, -5), (6, 9, 1), PRUNE)
    for side, sx in (('d', 1), ('g', -1)):
        c = m.bone(f'cuisse_{side}', (3.5 * sx, 15, 0), ba)
        m.cube(c, f'cuissot_{side}', (3.5 * sx - 2.5, 8, -2.5), (5, 6, 5), ACIER, share='cuissot')
        t = m.bone(f'tibia_{side}', (3.5 * sx, 8, 0), c)
        m.cube(t, f'greve_{side}', (3.5 * sx - 2, 2, -2), (4, 6, 4), ACIER, share='greve')
        m.cube(t, f'genou_{side}', (3.5 * sx - 2.5, 7, -3.5), (5, 3, 2), OR, share='genou')
        m.cube(t, f'soleret_{side}', (3.5 * sx - 2.5, 0, -5), (5, 2, 7), ACIER, share='soleret')
    co = m.bone('corps', (0, 19, 0), ba)
    m.cube(co, 'taille_vide', (-2, 18, -2), (4, 3, 4), SPECTRE)
    m.cube(co, 'plastron', (-7, 21, -5), (14, 11, 10), ACIER)
    m.cube(co, 'arete', (-1, 21, -6), (2, 10, 1), OR)
    m.cube(co, 'gorgerin', (-5, 32, -4), (10, 2, 8), OR)
    m.cube(co, 'braise', (-3, 33.5, -2), (6, 2, 4), SPECTRE)
    ca = m.bone('cape', (0, 31, 5), co)
    m.cube(ca, 'cape_haut', (-7, 19, 5), (14, 13, 1), PRUNE)
    m.cube(ca, 'cape_bas', (-6, 7, 5), (5, 12, 1), PRUNE)
    m.cube(ca, 'cape_lambeau', (1, 11, 5), (5, 8, 1), PRUNE)
    te = m.bone('tete', (0, 39, 0), co)
    m.cube(te, 'heaume', (-4.5, 36, -4.5), (9, 9, 9), ACIER, deco={'north': [VISIERE]})
    m.cube(te, 'nasal', (-0.5, 36, -5.5), (1, 8, 1), OR)
    m.cube(te, 'cimier', (-1, 45, -3), (2, 2, 7), OR)
    m.cube(te, 'plume', (-1, 46, 0), (2, 3, 8), PRUNE)
    for side, sx in (('d', 1), ('g', -1)):
        b = m.bone(f'bras_{side}', (10 * sx, 30, 0), co)
        m.cube(b, f'spaliere_{side}', (10 * sx - 3.5, 27, -4), (7, 6, 8), OR, share='spaliere')
        m.cube(b, f'brassard_{side}', (10 * sx - 2, 21, -2), (4, 6, 4), ACIER, share='brassard')
        ab = m.bone(f'avant_bras_{side}', (10 * sx, 21, 0), b)
        m.cube(ab, f'canon_{side}', (10 * sx - 2.5, 14, -2.5), (5, 6, 5), ACIER, share='canon')
        mn = m.bone(f'main_{side}', (10 * sx, 14, 0), ab)
        m.cube(mn, f'gantelet_{side}', (10 * sx - 2, 10, -2), (4, 4, 4), ACIER, share='gantelet')
        if side == 'd':   # epee : poignee dans la main, lame vers l'avant
            ep = m.bone('epee', (10, 12, 0), mn)
            m.cube(ep, 'poignee', (9, 11, -2), (2, 2, 6), BOIS)
            m.cube(ep, 'pommeau', (8.5, 10.5, 4), (3, 3, 2), OR)
            m.cube(ep, 'garde', (6, 10.5, -4), (8, 3, 2), OR)
            m.cube(ep, 'lame', (8.5, 11.5, -26), (3, 1, 22), ACIER)
            m.cube(ep, 'fil', (9.5, 11, -24), (1, 2, 18), SPECTRE)
            m.cube(ep, 'pointe', (9, 11.5, -29), (2, 1, 3), ACIER)
    return m


COLORS = {'racine': 0, 'bassin': 1, 'corps': 2, 'tete': 3, 'bras_d': 4, 'bras_g': 5, 'epee': 6, 'cape': 7}


def animations(m):
    M = ek.M
    L = 'linear'
    ALL = ['bassin', 'corps', 'tete', 'cape', 'bras_d', 'avant_bras_d', 'main_d', 'epee', 'bras_g', 'avant_bras_g', 'main_g',
           'cuisse_d', 'tibia_d', 'cuisse_g', 'tibia_g']
    P = poser(('corps', 'tete', 'bassin'))
    garde = {'bras_d': (16, 0, 12), 'avant_bras_d': (24, 0, 0), 'epee': (-62, 0, 0), 'bras_g': (8, 0, -12), 'avant_bras_g': (16, 0, 0),
             'cuisse_d': (0, 0, 4), 'cuisse_g': (0, 0, -4)}

    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, garde), (0.75, M(garde, {'corps': (-3, 0, 0), 'tete': (0, 16, 5), 'cape': (-4, 0, 0)})), (1.5, garde),
          (2.25, M(garde, {'corps': (-3, 0, 0), 'tete': (0, -16, -5), 'cape': (-4, 0, 0)})), (3.0, garde)], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'tete', [(0, 0), (0.75, 1.6), (1.5, 0.3), (2.25, 1.6), (3.0, 0)])

    a = m.anim('marche', 1.6, 'loop')
    p1 = M(garde, {'cuisse_d': (30, 0, 0), 'tibia_d': (-8, 0, 0), 'cuisse_g': (-24, 0, 0), 'tibia_g': (-24, 0, 0), 'corps': (8, 7, 0), 'bras_g': (24, 0, 0), 'cape': (-20, 0, 4)})
    p2 = M(garde, {'cuisse_g': (30, 0, 0), 'tibia_g': (-8, 0, 0), 'cuisse_d': (-24, 0, 0), 'tibia_d': (-24, 0, 0), 'corps': (8, -7, 0), 'bras_g': (-20, 0, 0), 'cape': (-20, 0, -4)})
    P(a, [(0, p1), (0.8, p2), (1.6, p1)], bones=ALL)
    hauteur(P, a, 'bassin', [(0, -0.5), (0.4, 1), (0.8, -0.5), (1.2, 1), (1.6, -0.5)])
    hauteur(P, a, 'tete', [(0, 1.5), (0.4, -0.3), (0.8, 1.5), (1.2, -0.3), (1.6, 1.5)])

    # taille : arme a droite, fauche tout devant
    a = m.anim('taille', 1.5, 'once')
    arme = S(garde, {'corps': (-4, -65, 0), 'tete': (0, 55, 0), 'bras_d': (80, 0, 85), 'avant_bras_d': (20, 0, 0), 'epee': (-10, 0, 0),
                     'bras_g': (80, 0, 40), 'cuisse_d': (-16, 0, 8), 'cuisse_g': (22, 0, -6)})
    fauche = S(garde, {'corps': (14, 62, 0), 'tete': (-8, -48, 0), 'bras_d': (86, 0, -44), 'avant_bras_d': (6, 0, 0), 'epee': (0, 0, 0),
                       'bras_g': (60, 0, -50), 'cuisse_d': (24, 0, 6), 'tibia_d': (-22, 0, 0), 'cape': (-30, 0, -20)})
    P(a, [(0, garde), (0.5, arme), (0.65, M(arme, {'corps': (0, -10, 0)})), (0.75, fauche, L), (1.1, M(fauche, {'corps': (0, 8, 0)})), (1.5, garde)], bones=ALL)

    # pieu : leve l'epee a deux mains, pointe en bas, et la plante
    a = m.anim('pieu', 2.0, 'once')
    haut = S(garde, {'corps': (-12, 0, 0), 'tete': (-10, 0, 0), 'bras_d': (150, 0, -14), 'avant_bras_d': (20, 0, 0), 'epee': (100, 0, 0),
                     'bras_g': (150, 0, 14), 'avant_bras_g': (20, 0, 0)})
    plante = S(garde, {'corps': (30, 0, 0), 'tete': (6, 0, 0), 'bras_d': (60, 0, -18), 'avant_bras_d': (20, 0, 0), 'epee': (-168, 0, 0),
                       'bras_g': (60, 0, 18), 'avant_bras_g': (20, 0, 0), 'cuisse_d': (-20, 0, 6), 'tibia_d': (-40, 0, 0), 'cuisse_g': (40, 0, -6),
                       'tibia_g': (-50, 0, 0), 'cape': (-24, 0, 0)})
    P(a, [(0, garde), (0.65, haut), (0.78, M(haut, {'corps': (-5, 0, 0)})), (0.9, plante, L), (1.45, plante), (2.0, garde)], bones=ALL)
    hauteur(P, a, 'bassin', [(0, 0), (0.65, 1), (0.9, -4), (1.45, -4), (2.0, 0)])

    # heaume : saisit son heaume de la main gauche et le jette (il disparait puis revient)
    a = m.anim('heaume', 1.8, 'once')
    saisit = S(garde, {'corps': (-6, 40, 0), 'bras_g': (160, 0, 26), 'avant_bras_g': (46, 0, 0)})
    jette = S(garde, {'corps': (18, -36, 0), 'bras_g': (84, 0, -8), 'avant_bras_g': (4, 0, 0), 'cape': (-22, 0, 10)})
    P(a, [(0, garde), (0.45, saisit), (0.55, M(saisit, {'corps': (0, 8, 0)})), (0.65, jette, L), (1.0, jette), (1.8, garde)], bones=ALL)
    P(a, [(0, {'tete': (1, 1, 1)}), (0.63, {'tete': (1, 1, 1)}), (0.65, {'tete': (0, 0, 0)}, L), (1.45, {'tete': (0, 0, 0)}), (1.55, {'tete': (1, 1, 1)}),
          (1.8, {'tete': (1, 1, 1)})], 'scale', bones=['tete'])

    a = m.anim('degats', 0.5, 'once')
    choc = M(garde, {'corps': (-14, 8, 0), 'tete': (-24, -30, 20), 'bras_d': (-12, 0, 16), 'bras_g': (-12, 0, -16)})
    P(a, [(0, garde), (0.07, choc, L), (0.22, M(choc, {'corps': (8, -6, 0), 'tete': (30, 20, -10)})), (0.5, garde)], bones=ALL)
    hauteur(P, a, 'tete', [(0, 0), (0.07, 3), (0.5, 0)])

    # mort : la magie lache : genoux, bras qui tombent, le heaume roule a terre
    a = m.anim('mort', 2.6, 'hold')
    genoux = S(garde, {'corps': (10, 0, 6), 'bras_d': (8, 0, 28), 'bras_g': (8, 0, -28), 'cuisse_d': (14, 0, 12), 'tibia_d': (-92, 0, 0),
                       'cuisse_g': (10, 0, -12), 'tibia_g': (-92, 0, 0), 'epee': (-30, 0, 0)})
    tas = S(genoux, {'corps': (58, 0, 12), 'bras_d': (60, 0, 60), 'bras_g': (60, 0, -60), 'tete': (96, 40, 0)})
    P(a, [(0, garde), (0.6, genoux, L), (1.0, genoux), (1.5, tas, L), (2.6, tas)], bones=ALL)
    hauteur(P, a, 'bassin', [(0, 0), (0.6, -7), (1.5, -8), (2.6, -8)])
    P(a, [(0, {'tete': (0, 0, 0)}), (0.6, {'tete': (0, 6, 0)}), (1.2, {'tete': (-3, -20, -12)}, L), (1.35, {'tete': (-4, -16, -14)}),
          (1.5, {'tete': (-4, -20, -15)}), (2.6, {'tete': (-4, -20, -15)})], 'position', bones=['tete'])
