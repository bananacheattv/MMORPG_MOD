# -*- coding: utf-8 -*-
"""Enclumier : golem-enclume de la Forge des Profondeurs. Quand les nains s'enfuirent, la plus vieille enclume de la
forge, qui avait recu dix mille coups par jour, se leva pour continuer le travail. Trapu et massif : une enclume geante
lui sert de tete et d'epaules (les yeux de braise sous la table), son ventre est un foyer ferme d'une grille, son bras
droit finit en marteau de forge, le gauche en grandes tenailles.

Attaques : marteau (abat la masse devant lui : la dalle eclate), forge (frappe sa propre enclume : une couronne
d'etincelles brulantes s'etend au sol), charge (baisse la corne de l'enclume et fonce)."""
import entity_kit as ek
from entity_kit import stamp
from style import (P_FER, P_BRAISE, P_BRONZE, FER, FER_RIVE, ACIER, BRONZE, CUIR, BASALTE, BRAISE)

KEY = 'enclumier'
TITLE = 'Enclumier'
CLS = 'Enclumier'
ENTITY_CLASS = 'EnclumierEntity'
VISIBLE_BOX = (1.6, 2.2, 0)
VIEW_SCALE = 3.8
SHEET_SCALE = 2.6
GIF_SCALE = 2.6
NOMS = ('Enclumier', 'Anvil Golem')
SONS = {
    'pas': (4, 'Des pieds de fer martèlent la dalle', 'Iron feet stomp the floor'),
    'gronde': (2, 'L’Enclumier grince', 'The Anvil Golem grinds'),
    'leve': (1, 'Le marteau se lève', 'The hammer rises'),
    'frappe': (1, 'Le marteau s’abat', 'The hammer slams down'),
    'enclume': (1, 'L’enclume résonne', 'The anvil rings'),
    'etincelles': (1, 'Des étincelles jaillissent', 'Sparks burst out'),
    'charge': (1, 'L’Enclumier charge', 'The Anvil Golem charges'),
    'choc': (1, 'Un choc de fer', 'Iron crashes'),
    'cri': (2, 'Le fer sonne sous le coup', 'Iron clangs under the blow'),
    'mort': (1, 'L’Enclumier se disloque', 'The Anvil Golem falls apart'),
    'ambiance': (2, 'Un feu couve dans le fer', 'A fire smoulders in iron'),
}
FRAPPES = {'marteau': 0.8, 'forge': 0.95, 'charge': 0.6}

C = {'K': P_FER[0], 'V': P_BRAISE[6], 'v': P_BRAISE[4], 'b': P_BRONZE[5], 'd': P_BRONZE[1], 'r': P_BRAISE[2]}
YEUX = stamp(['KKKKKKKKKK', 'KVVvKKvVVK', 'KvVrKKrVvK', 'KKKKKKKKKK'], C, glow='Vvr')
GRILLE = stamp(['dbbbbbbbbd', 'bKvKvKvKKb', 'bKVKVKVKvb', 'bKVKVKVKVb', 'bKvKVKvKvb', 'dbbbbbbbbd'], C, glow='Vv')
RUNE = stamp(['r.r.r', '.rVr.', '..V..', '.rVr.', '..r..'], C, glow='Vr')


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    ba = m.bone('bassin', (0, 12, 0), 'racine')
    m.cube(ba, 'pelvis', (-6, 10, -4), (12, 4, 8), FER_RIVE)
    m.cube(ba, 'ceinture', (-7, 13, -5), (14, 2, 10), BRONZE)
    m.cube(ba, 'tablier', (-4, 5, -5.5), (8, 8, 1), CUIR)
    for side, sx in (('d', 1), ('g', -1)):
        c = m.bone(f'cuisse_{side}', (4.5 * sx, 12, 0), ba)
        m.cube(c, f'femur_{side}', (4.5 * sx - 2.5, 5, -2.5), (5, 7, 5), FER, share='femur')
        t = m.bone(f'tibia_{side}', (4.5 * sx, 5, 0), c)
        m.cube(t, f'botte_{side}', (4.5 * sx - 3, 0, -4), (6, 5, 8), FER_RIVE, share='botte')
    co = m.bone('corps', (0, 15, 0), ba)
    m.cube(co, 'foyer', (-8, 15, -6), (16, 11, 12), BASALTE, deco={'north': [GRILLE]})
    m.cube(co, 'cerclage', (-9, 18, -7), (18, 2, 14), FER_RIVE)
    m.cube(co, 'col', (-6, 26, -5), (12, 3, 10), FER_RIVE)
    # l'enclume : tete et epaules (pied etroit, table large, corne devant-droite, talon carre)
    te = m.bone('tete', (0, 29, 0), co)
    m.cube(te, 'pied_enclume', (-7, 29, -5), (14, 5, 10), FER, deco={'north': [YEUX]})
    m.cube(te, 'table', (-11, 34, -6), (22, 7, 12), ACIER)
    m.cube(te, 'runes', (-3, 34.5, -6.5), (6, 6, 1), FER, deco={'north': [RUNE]})
    m.cube(te, 'talon', (11, 36, -5), (4, 5, 10), ACIER)
    m.cube(te, 'corne', (-16, 36, -4), (5, 5, 8), ACIER)
    m.cube(te, 'corne_pointe', (-20, 37, -2), (4, 3, 4), ACIER)
    m.cube(te, 'lingot', (2, 41, -2), (6, 2, 4), BRAISE)
    # cheminee dans le dos
    m.cube(co, 'tuyau', (3, 24, 6), (4, 12, 4), FER_RIVE)
    m.cube(co, 'bouche', (2, 36, 5), (6, 2, 6), BRONZE)
    m.cube(co, 'braise_tuyau', (3, 37.5, 6), (4, 1, 4), BRAISE)
    # bras droit : marteau ; bras gauche : tenailles
    for side, sx in (('d', 1), ('g', -1)):
        b = m.bone(f'bras_{side}', (11 * sx, 26, 0), co)
        m.cube(b, f'epaule_{side}', (11 * sx - 3.5, 23, -4), (7, 6, 8), BRONZE, share='epaule')
        m.cube(b, f'humerus_{side}', (11.5 * sx - 2.5, 17, -2.5), (5, 7, 5), FER, share='humerus')
        ab = m.bone(f'avant_bras_{side}', (11.5 * sx, 17, 0), b)
        m.cube(ab, f'radius_{side}', (11.5 * sx - 3, 9, -3), (6, 8, 6), FER_RIVE, share='radius')
        mn = m.bone(f'main_{side}', (11.5 * sx, 9, 0), ab)
        if side == 'd':
            m.cube(mn, 'manche', (10.5, 4, -1), (2, 6, 2), CUIR)
            m.cube(mn, 'masse', (7, -1, -7), (9, 8, 14), ACIER)
            m.cube(mn, 'frette', (6.5, -1.5, -2), (10, 9, 4), BRONZE)
        else:
            m.cube(mn, 'pivot', (-14, 6, -2), (5, 4, 4), BRONZE)
            for k, z in enumerate((-4, 2)):
                m.cube(mn, f'mors_{k}', (-13, -1, z), (3, 8, 2), FER)
                m.cube(mn, f'bec_{k}', (-13, -1, z + (2 if z < 0 else -2)), (3, 2, 2), ACIER)
    return m


COLORS = {'racine': 0, 'bassin': 1, 'corps': 2, 'tete': 3, 'bras_d': 4, 'main_d': 5, 'bras_g': 6}


def animations(m):
    M = ek.M
    L = 'linear'
    ARMS = ['bras_d', 'avant_bras_d', 'main_d', 'bras_g', 'avant_bras_g', 'main_g']
    LEGS = ['cuisse_d', 'tibia_d', 'cuisse_g', 'tibia_g']
    ALL = ['bassin', 'corps', 'tete'] + ARMS + LEGS
    DOS = ('corps', 'tete', 'bassin')                       # x > 0 = se penche en avant

    def S(base, d):
        out = dict(base)
        out.update(d)
        return out

    def P(a, frames, channel='rotation', interp=None, bones=None):
        if channel == 'rotation':
            frames = [(f[0], {k: ((-v[0], v[1], v[2]) if k in DOS else v) for k, v in f[1].items()}) + tuple(f[2:]) for f in frames]
        return ek.key_poses(a, frames, channel, interp, bones)

    garde = {'corps': (6, 0, 0), 'tete': (-4, 0, 0), 'bras_d': (8, 0, 8), 'avant_bras_d': (14, 0, 0), 'bras_g': (8, 0, -8),
             'avant_bras_g': (20, 0, 0), 'cuisse_d': (0, 0, 3), 'cuisse_g': (0, 0, -3)}

    a = m.anim('repos', 3.0, 'loop')
    up = M(garde, {'corps': (-3, 0, 0), 'tete': (2, 5, 0), 'bras_d': (3, 0, 2), 'bras_g': (3, 0, -2)})
    up2 = M(garde, {'corps': (-3, 0, 0), 'tete': (2, -5, 0), 'avant_bras_g': (16, 0, 0)})
    P(a, [(0, garde), (0.75, up), (1.5, garde), (2.25, up2), (3.0, garde)], 'rotation', 'catmullrom', bones=ALL)

    a = m.anim('marche', 1.6, 'loop')
    p1 = S(garde, {'cuisse_d': (30, 0, 3), 'tibia_d': (-10, 0, 0), 'cuisse_g': (-24, 0, -3), 'tibia_g': (-18, 0, 0), 'corps': (8, 7, -5),
                   'tete': (-6, -5, 3), 'bras_d': (-12, 0, 10), 'bras_g': (30, 0, -10)})
    p2 = S(garde, {'cuisse_g': (30, 0, -3), 'tibia_g': (-10, 0, 0), 'cuisse_d': (-24, 0, 3), 'tibia_d': (-18, 0, 0), 'corps': (8, -7, 5),
                   'tete': (-6, 5, -3), 'bras_d': (28, 0, 10), 'bras_g': (-12, 0, -10)})
    P(a, [(0, p1), (0.8, p2), (1.6, p1)], bones=ALL)
    P(a, [(0, {'bassin': (0, -0.5, 0)}), (0.4, {'bassin': (0, 1.0, 0)}), (0.8, {'bassin': (0, -0.5, 0)}), (1.2, {'bassin': (0, 1.0, 0)}),
          (1.6, {'bassin': (0, -0.5, 0)})], 'position', bones=['bassin'])

    # marteau : leve la masse haut derriere, puis l'abat devant lui
    a = m.anim('marteau', 1.5, 'once')
    leve = S(garde, {'corps': (-12, -20, 0), 'tete': (-4, 14, 0), 'bras_d': (170, 0, 14), 'avant_bras_d': (30, 0, 0), 'bras_g': (50, 0, -30)})
    abat = S(garde, {'corps': (34, 10, 0), 'tete': (-14, -6, 0), 'bras_d': (62, 0, -6), 'avant_bras_d': (4, 0, 0), 'main_d': (-10, 0, 0),
                     'bras_g': (-20, 0, -30), 'cuisse_d': (-14, 0, 6), 'cuisse_g': (26, 0, -6), 'tibia_g': (-24, 0, 0)})
    P(a, [(0, garde), (0.5, leve), (0.66, M(leve, {'corps': (-4, -3, 0)})), (0.8, abat, L), (0.95, M(abat, {'corps': (4, 0, 0)})), (1.15, abat), (1.5, garde)],
      bones=ALL)
    P(a, [(0, {'bassin': (0, 0, 0)}), (0.5, {'bassin': (0, 1.5, 0)}), (0.8, {'bassin': (0, -2.5, 0)}, L), (1.15, {'bassin': (0, -2.5, 0)}), (1.5, {'bassin': (0, 0, 0)})],
      'position', bones=['bassin'])

    # forge : incline l'enclume et la frappe deux fois de son propre marteau (etincelles au 2e coup)
    a = m.anim('forge', 1.8, 'once')
    haut = S(garde, {'corps': (6, 0, 0), 'tete': (12, 0, 8), 'bras_d': (150, 0, 46), 'avant_bras_d': (40, 0, 0), 'bras_g': (60, 0, -40),
                     'cuisse_d': (0, 0, 10), 'cuisse_g': (0, 0, -10)})
    coup = S(haut, {'corps': (14, 0, 0), 'tete': (18, 0, 12), 'bras_d': (158, 0, -22), 'avant_bras_d': (64, 0, 0), 'main_d': (0, 0, -20)})
    P(a, [(0, garde), (0.35, haut), (0.48, coup, L), (0.68, M(haut, {'bras_d': (8, 0, 10)})), (0.95, coup, L), (1.15, M(coup, {'corps': (4, 0, 0)})),
          (1.4, coup), (1.8, garde)], bones=ALL)
    P(a, [(0, {'bassin': (0, 0, 0)}), (0.48, {'bassin': (0, -1.5, 0)}), (0.68, {'bassin': (0, 0, 0)}), (0.95, {'bassin': (0, -3, 0)}, L),
          (1.4, {'bassin': (0, -3, 0)}), (1.8, {'bassin': (0, 0, 0)})], 'position', bones=['bassin'])

    # charge : se ramasse (0,6), puis court tete baissee
    a = m.anim('charge', 1.7, 'once')
    ramasse = S(garde, {'corps': (20, 0, 0), 'tete': (14, 0, 0), 'bras_d': (-50, 0, 20), 'bras_g': (-50, 0, -20), 'avant_bras_d': (40, 0, 0),
                        'avant_bras_g': (40, 0, 0), 'cuisse_d': (20, 0, 6), 'tibia_d': (-30, 0, 0), 'cuisse_g': (-30, 0, -6), 'tibia_g': (-20, 0, 0)})
    c1 = S(ramasse, {'corps': (38, 8, 0), 'tete': (8, -6, 0), 'cuisse_d': (42, 0, 4), 'tibia_d': (-16, 0, 0), 'cuisse_g': (-34, 0, -4), 'tibia_g': (-30, 0, 0)})
    c2 = S(ramasse, {'corps': (38, -8, 0), 'tete': (8, 6, 0), 'cuisse_g': (42, 0, -4), 'tibia_g': (-16, 0, 0), 'cuisse_d': (-34, 0, 4), 'tibia_d': (-30, 0, 0)})
    P(a, [(0, garde), (0.35, ramasse), (0.5, M(ramasse, {'corps': (4, 0, 0)})), (0.6, c1), (0.75, c2), (0.9, c1), (1.05, c2), (1.2, c1), (1.35, ramasse),
          (1.7, garde)], bones=ALL)

    a = m.anim('degats', 0.5, 'once')
    choc = M(garde, {'corps': (-14, 6, 0), 'tete': (-10, -8, 4), 'bras_d': (-14, 0, 12), 'bras_g': (-10, 0, -12)})
    P(a, [(0, garde), (0.07, choc, L), (0.22, M(choc, {'corps': (7, -4, 0)})), (0.5, garde)], bones=ALL)

    # mort : le foyer s'eteint, il tombe a genoux, l'enclume l'emporte en avant
    a = m.anim('mort', 2.6, 'hold')
    genoux = S(garde, {'corps': (-8, 0, 4), 'tete': (-14, 0, 0), 'bras_d': (10, 0, 18), 'bras_g': (10, 0, -18), 'cuisse_d': (14, 0, 10),
                       'tibia_d': (-90, 0, 0), 'cuisse_g': (10, 0, -10), 'tibia_g': (-90, 0, 0)})
    chute = S(genoux, {'corps': (62, 0, 8), 'tete': (34, 10, 14), 'bras_d': (86, 0, 46), 'bras_g': (80, 0, -46), 'avant_bras_d': (10, 0, 0)})
    P(a, [(0, garde), (0.5, genoux), (0.95, M(genoux, {'corps': (-6, 0, 0)})), (1.45, chute, L), (1.6, M(chute, {'corps': (-6, 0, 0)})), (1.72, chute),
          (2.6, chute)], bones=ALL)
    P(a, [(0, {'bassin': (0, 0, 0)}), (0.5, {'bassin': (0, -5, 0)}), (1.45, {'bassin': (0, -6, -1)}, L), (2.6, {'bassin': (0, -6, -1)})], 'position', bones=['bassin'])
