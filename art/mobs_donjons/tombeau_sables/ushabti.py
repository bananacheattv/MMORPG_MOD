# -*- coding: utf-8 -*-
"""Ushabti : serviteur funeraire de faience turquoise du Tombeau des Sables, reveille pour faire a la place du mort le
travail des champs d'Iarou. Corps momiforme (jambes prises dans la gaine, il avance a petits sauts raides), bras croises
sur la poitrine serrant deux houes de bronze, panier de corde dans le dos, perruque tripartite noire bleutee, collier
ousekh peint ; la formule « Me voici » court en hieroglyphes noirs sur ses jambes. Glacure craquelee, yeux qui luisent.

Attaques : houes (les deux houes levees au-dessus de la tete, abattues ensemble : la dalle se fend devant lui), sillon
(plante une houe et tire : un sillon file vers sa proie, la terre jaillit et des epis d'orge dores surgissent, ralentit),
« me voici » (repond a l'appel : bondit tres haut et retombe de tout son poids ; la faience eclate en anneau, des eclats
turquoise volent autour de lui)."""
import math

import entity_kit as ek
from style import FAIENCE, FAIENCE_INSCRITE, VISAGE_USH, COLLIER_USH, PERRUQUE, BRONZE, MANCHE, PANIER

KEY = 'ushabti'
TITLE = 'Ushabti'
CLS = 'Ushabti'
ENTITY_CLASS = 'UshabtiEntity'
VISIBLE_BOX = (0.8, 1.9, 0)
VIEW_SCALE = 4.0
SHEET_SCALE = 3.0
GIF_SCALE = 3.0
NOMS = ('Ushabti', 'Ushabti')
SONS = {
    'pas': (4, 'Un saut de faience', 'A faience hop'),
    'tinte': (2, 'La faience tinte', 'Faience clinks'),
    'houe': (2, 'Des houes fendent l\'air', 'Hoes swing'),
    'fend': (2, 'La dalle se fend', 'The flagstone cracks'),
    'sillon': (1, 'Un sillon se creuse', 'A furrow is dug'),
    'epis': (1, 'Des epis surgissent', 'Ears of barley burst up'),
    'saut': (1, 'L\'Ushabti bondit', 'The Ushabti leaps'),
    'eclats': (1, 'La faience eclate', 'Faience shatters'),
    'cri': (2, 'La glacure se fele', 'The glaze cracks'),
    'mort': (1, 'L\'Ushabti se brise', 'The Ushabti shatters'),
    'ambiance': (2, 'Un cliquetis de faience', 'A rattle of faience'),
}
FRAPPES = {'houes': 0.6, 'sillon': 0.7, 'appel': 0.9}


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    ba = m.bone('base', (0, 0, -4), 'racine')
    co = m.bone('corps', (0, 8, 0), ba)
    # gaine momiforme : pieds joints, jambes prises dans le linceul de faience, formule peinte sur l'avant
    m.cube(co, 'pieds', (-3, 0, -4.5), (6, 3, 7), FAIENCE)
    m.cube(co, 'gaine', (-3.5, 3, -3), (7, 11, 6), FAIENCE_INSCRITE)
    m.cube(co, 'genoux', (-3, 7, -3.5), (6, 3, 1), FAIENCE)
    to = m.bone('torse', (0, 14, 0), co)
    m.cube(to, 'poitrine', (-4, 14, -3), (8, 8, 6), FAIENCE)
    m.cube(to, 'collier', (-4.5, 19, -3.5), (9, 3, 7), COLLIER_USH)
    # panier de corde dans le dos (pour porter la terre des champs)
    m.cube(to, 'panier', (-3, 14, 3), (6, 6, 3), PANIER)
    m.cube(to, 'panier_bord', (-3.5, 19.5, 2.5), (7, 1, 4), MANCHE)
    # tete : visage serein, perruque tripartite (dos + deux pans sur la poitrine), barbe postiche
    te = m.bone('tete', (0, 22, -0.5), to)
    m.cube(te, 'visage', (-3, 22, -3.5), (6, 6, 5), VISAGE_USH)
    m.cube(te, 'perruque_dos', (-4, 21, -1), (8, 8, 4), PERRUQUE)
    m.cube(te, 'perruque_haut', (-4, 27, -4), (8, 2, 6), PERRUQUE)
    for k, sx in enumerate((1, -1)):
        m.cube(te, f'pan_{k}', (3 if sx > 0 else -5, 19, -3.5), (2, 8, 3), PERRUQUE, share='pan')
    m.cube(te, 'barbe', (-1, 19, -4), (2, 3, 2), PERRUQUE)
    # bras croises : bras le long du corps, avant-bras en travers de la poitrine, poings serrant les houes
    for side, sx in (('d', 1), ('g', -1)):
        br = m.bone(f'bras_{side}', (4.5 * sx, 21, 0), to)
        m.cube(br, f'bras_{side}_c', (4.5 * sx - 1, 15, -1.5), (2, 6, 3), FAIENCE, share='bras')
        av = m.bone(f'avb_{side}', (4.5 * sx, 15.5, 0), br)
        m.cube(av, f'avb_{side}_c', (4.5 * sx - 1, 14.5, -5), (2, 2, 6), FAIENCE, share='avb')
        m.cube(av, f'poing_{side}', (4.5 * sx - 1.5, 14, -6.5), (3, 3, 2), FAIENCE, share='poing')
        ho = m.bone(f'houe_{side}', (4.5 * sx, 15.5, -5.5), av)
        m.cube(ho, f'manche_{side}', (4.5 * sx - 0.5, 12, -6), (1, 13, 1), MANCHE, share='manche')
        m.cube(ho, f'lame_{side}', (4.5 * sx - 1, 23, -9), (2, 1, 4), BRONZE, share='lame')
        m.cube(ho, f'lame_bout_{side}', (4.5 * sx - 1.5, 20, -10), (3, 3, 1), BRONZE, share='lame_bout')
        m.cube(ho, f'lien_{side}', (4.5 * sx - 1, 23.5, -6.5), (2, 1, 1), MANCHE, share='lien')
    return m


COLORS = {'racine': 0, 'base': 0, 'corps': 1, 'torse': 1, 'tete': 2, 'bras_d': 3, 'bras_g': 3, 'avb_d': 4, 'avb_g': 4, 'houe_d': 5, 'houe_g': 5}

BRAS = [f'{p}_{s}' for p in ('bras', 'avb', 'houe') for s in 'dg']


def animations(m):
    M = ek.M
    L = 'linear'
    ALL = BRAS + ['base', 'corps', 'torse', 'tete']

    def S(base, d):
        out = dict(base)
        out.update(d)
        return out

    P = ek.key_poses
    # garde : bras croises sur la poitrine, houes dressees contre les epaules
    garde = {'bras_d': (14, 0, 6), 'bras_g': (14, 0, -6), 'avb_d': (20, 52, 0), 'avb_g': (20, -52, 0), 'houe_d': (55, -30, -32), 'houe_g': (55, 30, 32)}

    # --- repos (2,4 s) : immobile comme une statuette, la tete pivote, la glacure respire a peine
    a = m.anim('repos', 2.4, 'loop')
    P(a, [(0, garde), (0.8, S(garde, {'tete': (2, 10, 0), 'torse': (1, 2, 0)})), (1.6, S(garde, {'tete': (2, -8, 0), 'torse': (1, -2, 0)})), (2.4, garde)],
      bones=ALL)

    # --- marche (0,6 s) : momiforme, il avance a petits sauts raides en se dandinant (pivote sur les pieds joints)
    a = m.anim('marche', 0.6, 'loop')
    fr, po = [], []
    for i in range(9):
        u = i / 8
        half = (u * 2) % 1.0
        sgn = 1 if u < 0.5 else -1
        h = math.sin(math.pi * half)
        fr.append((0.6 * u, S(garde, {'corps': (-4 * h, 8 * sgn * h, 3 * sgn * h), 'tete': (2 * h, -4 * sgn * h, 0),
                                       'bras_d': (14 + 6 * h, 0, 6 + 4 * h), 'bras_g': (14 + 6 * h, 0, -6 - 4 * h)}), 'catmullrom'))
        po.append((0.6 * u, {'corps': (0, 2.2 * h - 0.4 * (1 - h), 0)}, 'catmullrom'))
    P(a, fr, bones=ALL)
    P(a, po, 'position', bones=['corps'])

    # --- houes (1,3 s, frappe 0,6) : decroise les bras, leve les deux houes derriere la tete (se cambre), les abat
    #     ensemble devant lui, le buste plonge ; reste plante, puis se redresse et recroise les bras
    a = m.anim('houes', 1.3, 'once')
    leve = {'torse': (12, 0, 0), 'tete': (10, 0, 0), 'bras_d': (165, 0, 8), 'bras_g': (165, 0, -8), 'avb_d': (-50, 0, 0), 'avb_g': (-50, 0, 0),
            'houe_d': (-90, 0, 0), 'houe_g': (-90, 0, 0), 'corps': (4, 0, 0)}
    abat = {'torse': (-24, 0, 0), 'tete': (-10, 0, 0), 'bras_d': (60, 0, 6), 'bras_g': (60, 0, -6), 'avb_d': (-70, 0, 0), 'avb_g': (-70, 0, 0),
            'houe_d': (-100, 0, 0), 'houe_g': (-100, 0, 0), 'corps': (-6, 0, 0)}
    P(a, [(0, garde), (0.2, S(leve, {'bras_d': (120, 0, 8), 'bras_g': (120, 0, -8)})), (0.45, leve), (0.52, S(leve, {'torse': (16, 0, 0)})),
          (0.6, abat, L), (0.85, abat), (1.3, garde)], bones=ALL)
    P(a, [(0, {'corps': (0, 0, 0)}), (0.45, {'corps': (0, 0.6, 0.5)}), (0.6, {'corps': (0, -0.8, -1)}, L), (0.85, {'corps': (0, -0.8, -1)}), (1.3, {'corps': (0, 0, 0)})],
      'position', bones=['corps'])

    # --- sillon (1,6 s, frappe 0,7) : leve la houe droite, la plante dans la dalle devant lui et tire vers lui en reculant
    a = m.anim('sillon', 1.6, 'once')
    arme = S(garde, {'torse': (8, -14, 0), 'tete': (0, 10, 0), 'bras_d': (155, 0, 10), 'avb_d': (-50, 0, 0), 'houe_d': (-90, 0, 0)})
    plante = S(garde, {'torse': (-28, 10, 0), 'tete': (-8, 0, 0), 'bras_d': (55, 0, 4), 'avb_d': (-60, 0, 0), 'houe_d': (-110, 0, 0), 'corps': (-6, 0, 0)})
    tire = S(plante, {'torse': (-14, 6, 0), 'bras_d': (25, 0, 4), 'avb_d': (-70, 0, 0), 'houe_d': (-120, 0, 0), 'corps': (-2, 0, 0)})
    P(a, [(0, garde), (0.4, arme), (0.55, plante, L), (0.62, plante), (0.9, tire), (1.15, tire), (1.6, garde)], bones=ALL)
    P(a, [(0, {'corps': (0, 0, 0)}), (0.55, {'corps': (0, -0.6, -1)}, L), (0.62, {'corps': (0, -0.6, -1)}), (0.9, {'corps': (0, -0.4, 2)}),
          (1.15, {'corps': (0, 0, 2)}), (1.6, {'corps': (0, 0, 0)})], 'position', bones=['corps'])

    # --- appel (1,8 s, frappe 0,9) : « me voici » : ecarte les houes en V au-dessus de la tete, s'accroupit, bondit tres
    #     haut et retombe de tout son poids, ecrase sur ses pieds, puis se redresse et recroise les bras
    a = m.anim('appel', 1.8, 'once')
    voici = {'tete': (16, 0, 0), 'torse': (8, 0, 0), 'bras_d': (165, 0, -30), 'bras_g': (165, 0, 30), 'avb_d': (-20, 0, 0), 'avb_g': (-20, 0, 0),
             'houe_d': (-80, 0, 0), 'houe_g': (-80, 0, 0)}
    tasse = S(voici, {'tete': (-6, 0, 0), 'torse': (-14, 0, 0), 'corps': (-6, 0, 0), 'bras_d': (140, 0, -40), 'bras_g': (140, 0, 40)})
    vol = S(voici, {'corps': (4, 0, 0), 'bras_d': (175, 0, -20), 'bras_g': (175, 0, 20)})
    choc = S(voici, {'tete': (-14, 0, 0), 'torse': (-26, 0, 0), 'corps': (-8, 0, 0), 'bras_d': (80, 0, -50), 'bras_g': (80, 0, 50),
                     'avb_d': (-60, 0, 0), 'avb_g': (-60, 0, 0), 'houe_d': (-110, 0, 0), 'houe_g': (-110, 0, 0)})
    P(a, [(0, garde), (0.3, voici), (0.45, tasse), (0.55, vol, L), (0.82, vol), (0.9, choc, L), (1.15, choc), (1.8, garde)], bones=ALL)
    P(a, [(0, {'corps': (0, 0, 0)}), (0.3, {'corps': (0, 0.5, 0)}), (0.45, {'corps': (0, -1.5, 0)}), (0.55, {'corps': (0, 4, 0)}, L),
          (0.68, {'corps': (0, 11, 0)}), (0.82, {'corps': (0, 6, 0)}), (0.9, {'corps': (0, -1.8, 0)}, L), (1.15, {'corps': (0, -1.2, 0)}),
          (1.8, {'corps': (0, 0, 0)})], 'position', bones=['corps'])

    # --- degats (0,4 s) : le choc le fait basculer en arriere sur ses pieds joints, la tete part
    a = m.anim('degats', 0.4, 'once')
    coup = S(garde, {'corps': (10, 0, 4), 'tete': (14, 10, 0), 'torse': (6, 0, 0), 'bras_d': (30, 0, 14), 'bras_g': (30, 0, -14)})
    P(a, [(0, garde), (0.06, coup, L), (0.2, S(coup, {'corps': (-4, 0, -2)})), (0.4, garde)], bones=ALL)

    # --- mort (2,0 s, figee) : se fige, oscille sur ses pieds joints puis tombe raide face contre terre, comme une
    #     statuette renversee ; les houes lui echappent
    a = m.anim('mort', 2.0, 'hold')
    raide = S(garde, {'tete': (10, 0, 0)})
    tombe = S(garde, {'base': (-90, 0, 0), 'tete': (14, 0, 0), 'bras_d': (170, 0, 12), 'bras_g': (170, 0, -12), 'avb_d': (-80, 0, 0), 'avb_g': (-80, 0, 0),
                      'houe_d': (-70, 0, 20), 'houe_g': (-70, 0, -20)})
    P(a, [(0, garde), (0.2, S(raide, {'base': (8, 0, 0)})), (0.45, S(raide, {'base': (-6, 0, 0)})), (0.6, S(raide, {'base': (2, 0, 0)})),
          (1.05, S(tombe, {'base': (-75, 0, 0)}), L), (1.15, S(tombe, {'base': (-92, 0, 0)}), L), (1.25, tombe), (2.0, tombe)], bones=ALL)
