# -*- coding: utf-8 -*-
"""Flagellant : penitent enchaine des Catacombes. Un des pelerins qui descendaient expier dans l'ossuaire et ne sont
jamais remontes : cagoule de toile de sac percee de deux trous ou brulent deux braises, corde de pendu au cou, pourpoint
de sac dechire dans le dos sur une chair grise couturee de cicatrices, chaines rouillees croisees sur la poitrine, fers
aux poignets, pieds nus ; un boulet rive a la cheville qu'il traine en boitant. De la main droite il tient le fouet de
penitence aux trois chainettes a crochets ; de la gauche, une longue chaine a grappin.

Attaques : flagellation (deux coups de fouet a chainettes), chaine (lance sa chaine a grappin, harponne sa cible et la
ramene a lui), penitence (tombe a genoux et se fouette trois fois : des chaines jaillissent du sol tout autour de lui,
blessent et entravent)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import (P_SAC, P_BRAISE, SAC, CHAIR_TORSE, MANTELET, SAC_BAS, CAPUCHE_SAC, CHAIR, CHAINE, FER_ROUILLE, CORDE_C, BOIS_C)

KEY = 'flagellant'
TITLE = 'Flagellant'
CLS = 'Flagellant'
ENTITY_CLASS = 'FlagellantEntity'
VISIBLE_BOX = (0.9, 1.9, 0)
VIEW_SCALE = 4.6
SHEET_SCALE = 3.0
GIF_SCALE = 3.0
NOMS = ('Flagellant', 'Flagellant')
SONS = {
    'pas': (4, 'Un pied nu traîne un boulet', 'A bare foot drags a ball and chain'),
    'prie': (3, 'Le Flagellant marmonne une prière', 'The Flagellant mutters a prayer'),
    'fouet': (2, 'Le fouet à chaînettes siffle', 'The chain scourge whistles'),
    'touche': (2, 'Le fouet lacère', 'The scourge rends'),
    'chaine': (1, 'Une chaîne à grappin file', 'A grappling chain flies'),
    'harpon': (1, 'Le grappin accroche', 'The hook catches'),
    'penitence': (1, 'Le Flagellant tombe à genoux', 'The Flagellant falls to his knees'),
    'jaillit': (1, 'Des chaînes jaillissent du sol', 'Chains burst from the ground'),
    'cri': (2, 'Le Flagellant gémit', 'The Flagellant groans'),
    'mort': (1, 'Le Flagellant s’effondre dans ses chaînes', 'The Flagellant collapses in his chains'),
    'ambiance': (2, 'Des chaînes cliquettent', 'Chains rattle'),
}
FRAPPES = {'flagellation': 0.45, 'chaine': 0.6, 'penitence': 1.0}

F = {'K': (8, 5, 3), 'k': P_SAC[0], 'r': P_BRAISE[4], 'R': P_BRAISE[6]}
CAGOULE = stamp(['........', '........', '.KK..KK.', '.KR..RK.', '.Kr..rK.', '........', '...kk...', '...kk...', '........'], F, glow='rR')


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    ba = m.bone('bassin', (0, 24, 0), 'racine')
    # jambes nues, grises, fer a la cheville gauche
    for side, sx in (('d', 1), ('g', -1)):
        c = m.bone(f'cuisse_{side}', (2.5 * sx, 24, 0), ba)
        m.cube(c, f'cuisse_{side}_c', (2.5 * sx - 2, 13, -2), (4, 11, 4), CHAIR, share='cuisse')
        t = m.bone(f'tibia_{side}', (2.5 * sx, 13, 0), c)
        m.cube(t, f'tibia_{side}_c', (2.5 * sx - 1.5, 2, -1.5), (3, 11, 3), CHAIR, share='tibia')
        m.cube(t, f'bande_{side}', (2.5 * sx - 2, 7, -2), (4, 3, 4), SAC, share='bande')
        p = m.bone(f'pied_{side}', (2.5 * sx, 2, 0), t)
        m.cube(p, f'pied_{side}_c', (2.5 * sx - 1.5, 0, -3.5), (3, 2, 5), CHAIR, share='pied')
    m.cube('tibia_g', 'fer_cheville', (-4.5, 3, -2), (4, 2, 4), FER_ROUILLE)
    # le boulet traine derriere lui, rive a la cheville par une chaine
    m.cube('racine', 'chaine_boulet', (-3, 0.5, 2), (1, 1, 8), CHAINE)
    m.cube('racine', 'boulet', (-5, 0, 9.5), (4, 4, 4), FER_ROUILLE)
    # torse nu, decharne, le dos lacere ; chaines croisees sur la poitrine, corde a la taille, pagne de sac
    co = m.bone('corps', (0, 24, 0), ba)
    m.cube(co, 'torse', (-4.5, 24, -2.5), (9, 11, 5), CHAIR_TORSE)
    m.cube(co, 'chaine_x1', (-5, 29.5, -3), (10, 1, 6), CHAINE, rot=(0, 0, 40), origin=(0, 30, 0))
    m.cube(co, 'chaine_x2', (-5, 29.5, -3), (10, 1, 6), CHAINE, rot=(0, 0, -40), origin=(0, 30, 0))
    m.cube(co, 'ceinture', (-5, 24, -3), (10, 2, 6), CORDE_C)
    m.cube(co, 'noeud', (1, 21, -3.5), (2, 3, 1), CORDE_C)
    m.cube(co, 'mantelet', (-6, 32, -3.5), (12, 4, 7), MANTELET)
    pa = m.bone('pans', (0, 25, 0), co)
    m.cube(pa, 'pans_c', (-5, 16, -3), (10, 9, 6), SAC_BAS)
    # tete : cagoule pointue de penitent (capirote) en toile de sac, deux trous ou brulent des braises, corde de pendu
    te = m.bone('tete', (0, 35, -0.5), co)
    m.cube(te, 'cagoule', (-4, 35, -4.5), (8, 9, 8), CAPUCHE_SAC, deco={'north': [CAGOULE]})
    m.cube(te, 'corde_cou', (-4.5, 34.5, -5), (9, 2, 9), CORDE_C)
    m.cube(te, 'pendant', (-0.5, 31, -5.5), (1, 4, 1), CORDE_C)
    m.cube(te, 'croix_v', (-0.5, 26, -6), (1, 5, 1), BOIS_C)
    m.cube(te, 'croix_h', (-1.5, 29, -6), (3, 1, 1), BOIS_C)
    po = m.bone('pointe', (0, 44, 2), te, rot=(35, 0, 0))
    m.cube(po, 'pointe_c', (-2.5, 42, 2), (5, 3, 4), CAPUCHE_SAC)
    m.cube(po, 'pointe_b', (-1, 41, 6), (2, 2, 3), CAPUCHE_SAC)
    # bras nus, fers aux poignets
    for side, sx in (('d', 1), ('g', -1)):
        b = m.bone(f'bras_{side}', (6.5 * sx, 34, -0.5), co)
        m.cube(b, f'epaule_{side}', (6.5 * sx - 2, 31, -2.5), (4, 4, 4), CHAIR, share='epaule')
        m.cube(b, f'bras_{side}_c', (6.5 * sx - 1.5, 25, -2), (3, 7, 3), CHAIR, share='bras')
        ab = m.bone(f'avant_bras_{side}', (6.5 * sx, 25, -0.5), b)
        m.cube(ab, f'avant_bras_{side}_c', (6.5 * sx - 1.5, 16, -2), (3, 9, 3), CHAIR, share='avant_bras')
        m.cube(ab, f'fer_{side}', (6.5 * sx - 2, 17, -2.5), (4, 2, 4), FER_ROUILLE, share='fer')
        mn = m.bone(f'main_{side}', (6.5 * sx, 16, -0.5), ab)
        m.cube(mn, f'main_{side}_c', (6.5 * sx - 1.5, 13, -2), (3, 3, 3), CHAIR, share='main')
    # main droite : le fouet de penitence (manche de bois, trois chainettes a crochets)
    fl = m.bone('fouet', (6.5, 14.5, -0.5), 'main_d')
    m.cube(fl, 'manche', (6, 14, -7.5), (1, 1, 7), BOIS_C)
    m.cube(fl, 'pommeau', (5.5, 13.5, -1.5), (2, 2, 2), FER_ROUILLE)
    for k, dx in enumerate((-1, 0, 1)):
        ln = m.bone(f'lanière_{k}'.replace('è', 'e'), (6.5 + dx * 0.6, 14.5, -7.5), fl)
        m.cube(ln, f'chainette_{k}', (6 + dx * 0.6, 6, -8), (1, 8, 1), CHAINE, share='chainette')
        m.cube(ln, f'crochet_{k}', (6 + dx * 0.6, 5, -9), (1, 1, 2), FER_ROUILLE, share='crochet')
    # main gauche : la chaine a grappin, enroulee puis pendante
    cg = m.bone('chaine', (-6.5, 14.5, -0.5), 'main_g')
    m.cube(cg, 'chaine_c', (-7, 4, -1), (1, 10, 1), CHAINE)
    m.cube(cg, 'grappin', (-8, 1, -2), (3, 3, 3), FER_ROUILLE)
    m.cube(cg, 'grappin_dent', (-8.5, 0, -1), (4, 1, 1), FER_ROUILLE)
    return m


COLORS = {'racine': 0, 'bassin': 1, 'corps': 2, 'tete': 3, 'bras_d': 4, 'fouet': 5, 'chaine': 6}


def animations(m):
    M = ek.M
    L = 'linear'
    LAN = ['laniere_0', 'laniere_1', 'laniere_2']
    ARMS = ['bras_d', 'avant_bras_d', 'main_d', 'bras_g', 'avant_bras_g', 'main_g']
    LEGS = ['cuisse_d', 'tibia_d', 'pied_d', 'cuisse_g', 'tibia_g', 'pied_g']
    ALL = ['bassin', 'corps', 'pans', 'tete', 'pointe', 'fouet', 'chaine'] + ARMS + LEGS + LAN
    DOS = ('corps', 'tete', 'pointe', 'bassin')

    def S(base, d):
        out = dict(base)
        out.update(d)
        return out

    def P(a, frames, channel='rotation', interp=None, bones=None):
        if channel == 'rotation':
            frames = [(f[0], {k: ((-v[0], v[1], v[2]) if k in DOS else v) for k, v in f[1].items()}) + tuple(f[2:]) for f in frames]
        return ek.key_poses(a, frames, channel, interp, bones)

    def pend(pose, lag=0.0):
        """Les chainettes du fouet et la chaine a grappin pendent toujours (avec un retard, lag en degres)."""
        out = dict(pose)
        tr = pose.get('bras_d', (0, 0, 0))[0] + pose.get('avant_bras_d', (0, 0, 0))[0] + pose.get('main_d', (0, 0, 0))[0] + pose.get('fouet', (0, 0, 0))[0]
        lean = pose.get('corps', (0, 0, 0))[0] + pose.get('bassin', (0, 0, 0))[0]
        for i, b in enumerate(LAN):
            out[b] = (lean - tr + lag * (1 + 0.2 * i), 0, (i - 1) * 6)
        tg = pose.get('bras_g', (0, 0, 0))[0] + pose.get('avant_bras_g', (0, 0, 0))[0] + pose.get('main_g', (0, 0, 0))[0]
        out['chaine'] = (lean - tg + pose.get('chaine', (0, 0, 0))[0], 0, 0)
        return out

    garde = pend({'corps': (18, 0, 0), 'tete': (-10, 0, 0), 'bras_d': (20, 0, 8), 'avant_bras_d': (40, 0, 0), 'main_d': (-10, 0, 0), 'fouet': (-30, 0, 0),
                  'bras_g': (6, 0, -8), 'avant_bras_g': (16, 0, 0), 'cuisse_d': (-10, 0, 0), 'tibia_d': (14, 0, 0), 'cuisse_g': (-4, 0, 0), 'tibia_g': (8, 0, 0),
                  'pans': (-10, 0, 0)})

    # --- repos (2,4 s) : voute, il se balance d'avant en arriere en marmonnant, le fouet oscille
    a = m.anim('repos', 2.4, 'loop')
    P(a, [(0, garde), (0.6, pend(M(garde, {'corps': (6, 0, 0), 'tete': (8, 0, 0)}), 6)), (1.2, garde), (1.8, pend(M(garde, {'corps': (6, 0, 0), 'tete': (8, 0, 0)}), 6)),
          (2.4, garde)], 'rotation', 'catmullrom', bones=ALL)

    # --- marche (1,4 s) : il boite, la jambe gauche (celle du boulet) traine
    a = m.anim('marche', 1.4, 'loop')
    p1 = pend(S(garde, {'cuisse_d': (-30, 0, 0), 'tibia_d': (20, 0, 0), 'cuisse_g': (16, 0, 0), 'tibia_g': (6, 0, 0), 'corps': (22, 0, -4),
                        'bras_d': (34, 0, 8), 'bras_g': (-6, 0, -8)}), -8)
    p2 = pend(S(garde, {'cuisse_d': (18, 0, 0), 'tibia_d': (10, 0, 0), 'cuisse_g': (-14, 0, 0), 'tibia_g': (20, 0, 0), 'corps': (16, 0, 6),
                        'bras_d': (6, 0, 8), 'bras_g': (16, 0, -8), 'tete': (-4, 0, 0)}), 8)
    P(a, [(0, p1), (0.5, p2), (0.9, M(p2, {'corps': (4, 0, 0)})), (1.4, p1)], bones=ALL)
    P(a, [(0, {'bassin': (0, 0, 0)}), (0.25, {'bassin': (0, 0.8, 0)}), (0.5, {'bassin': (0, -0.5, 0)}), (0.9, {'bassin': (0, -0.8, 0)}), (1.4, {'bassin': (0, 0, 0)})],
      'position', bones=['bassin'])

    # --- flagellation (1,1 s, coups 0,45 et 0,7) : leve le fouet par-dessus l'epaule, abat en diagonale, revers a plat
    a = m.anim('flagellation', 1.1, 'once')
    leve = pend(S(garde, {'corps': (6, -24, 0), 'tete': (-14, 12, 0), 'bras_d': (165, 0, 20), 'avant_bras_d': (40, 0, 0), 'main_d': (20, 0, 0), 'fouet': (10, 0, 0)}), -40)
    abat = pend(S(garde, {'corps': (30, 24, 0), 'tete': (-6, -10, 0), 'bras_d': (50, 0, -30), 'avant_bras_d': (10, 0, 0), 'main_d': (-20, 0, 0), 'fouet': (-10, 0, 0)}), 40)
    arme2 = pend(S(abat, {'bras_d': (90, 0, -60), 'avant_bras_d': (40, 0, 0), 'corps': (24, 30, 0)}), 10)
    revers = pend(S(garde, {'corps': (24, -30, 0), 'bras_d': (80, 0, 70), 'avant_bras_d': (10, 0, 0), 'main_d': (-10, 0, 0), 'fouet': (-20, 0, 0)}), -50)
    P(a, [(0, garde), (0.3, leve), (0.45, abat, L), (0.58, arme2), (0.7, revers, L), (0.85, pend(M(revers, {'corps': (0, 6, 0)}), -10)), (1.1, garde)], bones=ALL)

    # --- chaine (1,4 s, lancer 0,6) : fait tournoyer la chaine au-dessus de la tete (0,1 a 0,5), la lance bras tendu, puis
    #     tire de toutes ses forces en arriere pour ramener sa prise
    a = m.anim('chaine', 1.4, 'once')
    fr = [(0, garde)]
    for k, cz in enumerate(((60, 0, 0), (0, 0, 60), (-60, 0, 0), (0, 0, -60))):
        po = pend(S(garde, {'corps': (6, 0, 0), 'bras_g': (160, 0, -10), 'avant_bras_g': (10, 0, 0), 'tete': (-16, 0, 0)}))
        po['chaine'] = cz
        fr.append((0.1 + k * 0.1, po))
    lance = pend(S(garde, {'corps': (26, 20, 0), 'bras_g': (100, 0, 4), 'avant_bras_g': (0, 0, 0), 'main_g': (0, 0, 0), 'tete': (-4, 10, 0)}))
    lance['chaine'] = (0, 0, 0)
    tire = pend(S(garde, {'corps': (-8, 26, 0), 'bassin': (-6, 0, 0), 'bras_g': (40, 0, -20), 'avant_bras_g': (80, 0, 0), 'main_g': (0, 0, 0), 'tete': (-10, 14, 0),
                          'cuisse_g': (-30, 0, 0), 'tibia_g': (30, 0, 0), 'cuisse_d': (20, 0, 0)}))
    fr += [(0.6, lance, L), (0.8, lance), (1.0, tire, L), (1.15, tire), (1.4, garde)]
    P(a, [(0, {'chaine': ek.SC(1)}), (0.58, {'chaine': ek.SC(1)}), (0.6, {'chaine': ek.SC(0)}), (1.12, {'chaine': ek.SC(0)}), (1.15, {'chaine': ek.SC(1)}),
          (1.4, {'chaine': ek.SC(1)})], 'scale', 'linear', bones=['chaine'])
    P(a, fr, bones=ALL)

    # --- penitence (1,8 s, chaines 1,0) : tombe a genoux, tete baissee, se fouette trois fois le dos (0,55 / 0,75 / 0,95),
    #     les chaines jaillissent, il se releve
    a = m.anim('penitence', 1.8, 'once')
    genoux = pend(S(garde, {'corps': (30, 0, 0), 'tete': (20, 0, 0), 'cuisse_d': (12, 0, 4), 'tibia_d': (-100, 0, 0), 'pied_d': (20, 0, 0),
                            'cuisse_g': (6, 0, -4), 'tibia_g': (-96, 0, 0), 'pied_g': (20, 0, 0), 'pans': (-60, 0, 0), 'bras_g': (30, 0, -20), 'avant_bras_g': (40, 0, 0)}))
    fr = [(0, garde), (0.35, genoux)]
    for k, t in enumerate((0.55, 0.75, 0.95)):
        haut = pend(S(genoux, {'bras_d': (170, 0, -10), 'avant_bras_d': (60, 0, 0), 'main_d': (30, 0, 0), 'fouet': (40, 0, 0), 'tete': (-10, 0, 0),
                               'corps': (14, 0, 0)}), -30)
        dos = pend(S(genoux, {'bras_d': (190, 0, -30), 'avant_bras_d': (100, 0, 0), 'main_d': (40, 0, 0), 'fouet': (80, 0, 0), 'corps': (40, 0, 0),
                              'tete': (26, 0, 0)}), 30)
        fr += [(t - 0.1, haut), (t, dos, L)]
    fr += [(1.0, pend(M(fr[-1][1], {'corps': (-30, 0, 0), 'tete': (-40, 0, 0)}))), (1.25, pend(S(genoux, {'corps': (-10, 0, 0), 'tete': (-30, 0, 0),
                                                                                                      'bras_d': (60, 0, 50), 'bras_g': (60, 0, -50)}))),
           (1.8, garde)]
    P(a, fr, bones=ALL)
    P(a, [(0, {'bassin': (0, 0, 0)}), (0.35, {'bassin': (0, -10, 0)}), (1.25, {'bassin': (0, -10, 0)}), (1.8, {'bassin': (0, 0, 0)})], 'position', bones=['bassin'])

    # --- degats (0,45 s)
    a = m.anim('degats', 0.45, 'once')
    choc = pend(M(garde, {'corps': (-20, 8, 0), 'tete': (-14, -10, 0), 'bras_d': (-20, 0, 20), 'bras_g': (-10, 0, -10)}), 30)
    P(a, [(0, garde), (0.06, choc, L), (0.2, pend(M(choc, {'corps': (8, -6, 0)}), -10)), (0.45, garde)], bones=ALL)

    # --- mort (2,4 s, figee) : tombe a genoux, les bras en croix, puis s'abat face contre la dalle dans ses chaines
    a = m.anim('mort', 2.4, 'hold')
    croix = pend(S(genoux, {'corps': (-10, 0, 0), 'tete': (-40, 0, 0), 'bras_d': (10, 0, 85), 'bras_g': (10, 0, -85), 'avant_bras_d': (0, 0, 0),
                            'avant_bras_g': (0, 0, 0)}))
    face = pend(S(genoux, {'corps': (80, 0, 0), 'tete': (10, 20, 0), 'bras_d': (150, 0, 30), 'bras_g': (140, 0, -40), 'avant_bras_d': (10, 0, 0)}), 20)
    P(a, [(0, garde), (0.4, genoux), (0.8, croix), (1.1, croix), (1.5, face, L), (1.6, pend(M(face, {'corps': (-6, 0, 0)}))), (1.72, face), (2.4, face)], bones=ALL)
    P(a, [(0, {'bassin': (0, 0, 0)}), (0.4, {'bassin': (0, -10, 0)}), (1.1, {'bassin': (0, -10, 0)}), (1.5, {'bassin': (0, -11, -2)}, L), (2.4, {'bassin': (0, -11, -2)})],
      'position', bones=['bassin'])
