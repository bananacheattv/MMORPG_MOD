# -*- coding: utf-8 -*-
"""Scarabor : scarabee sacre geant du Tombeau des Sables, garde des chambres funeraires. Carapace d'or bruni incrustee
de lapis-lazuli comme un pectoral royal (elytres bombes, pronotum large), points de faience turquoise qui luisent ;
dessous et pattes de chitine noire bleutee ; chaperon en eventail dentele d'or qui fouille le sable ; yeux de cornaline.
Sous les elytres, deux ailes membraneuses ambrees qu'il deploie pour soulever le sable.

Attaques : coup de pelle (baisse le chaperon puis le releve d'un coup sous sa proie et la projette en l'air), boule
solaire (ratisse le sable de ses pattes avant en une boule doree qu'il pousse vers la cible ; elle roule et eclate),
tempete (ouvre les elytres, ailes qui vrombissent : un cone de sable aveuglant part devant lui)."""
import math

import entity_kit as ek
from style import OR, ELYTRE, PRONOTUM, CHITINE, PATTE, LAPIS, CORNALINE, AILE

KEY = 'scarabor'
TITLE = 'Scarabor'
CLS = 'Scarabor'
ENTITY_CLASS = 'ScaraborEntity'
VISIBLE_BOX = (1.4, 1.0, 0)
VIEW_SCALE = 4.0
SHEET_SCALE = 2.8
GIF_SCALE = 2.8
NOMS = ('Scarabor', 'Scarabor')
SONS = {
    'pas': (4, 'Des pattes griffent le sable', 'Legs scratch the sand'),
    'cliquette': (2, 'Le Scarabor cliquette', 'The Scarabor clicks'),
    'pelle': (1, 'Le chaperon fouille le sable', 'The shovel head digs'),
    'projette': (1, 'Le Scarabor projette sa proie', 'The Scarabor tosses its prey'),
    'ratisse': (1, 'Le Scarabor ratisse le sable', 'The Scarabor rakes sand'),
    'roule': (1, 'Une boule de sable roule', 'A sand ball rolls'),
    'eclate': (2, 'La boule de sable eclate', 'The sand ball bursts'),
    'elytres': (1, 'Les elytres s\'ouvrent', 'Elytra open'),
    'tempete': (1, 'Une tempete de sable', 'A sandstorm'),
    'cri': (2, 'La carapace crisse', 'The carapace grinds'),
    'mort': (1, 'Le Scarabor se retourne', 'The Scarabor flips over'),
    'ambiance': (2, 'Un cliquetis dans le sable', 'A clicking in the sand'),
}
FRAPPES = {'pelle': 0.45, 'boule': 0.8, 'tempete': 0.6}

ELYTRES = ['elytre_d', 'elytre_g']
AILES = ['aile_d', 'aile_g']
PATTES = [f'patte_{s}{k}' for s in 'dg' for k in range(3)]
TIBIAS = [f'tibia_{s}{k}' for s in 'dg' for k in range(3)]
LEG_Z = (-10.0, -4.0, 3.0)
LEG_YAW = (-38, -4, 34)                     # pattes avant vers l'avant, arriere vers l'arriere
FEMUR, TIBIA = 28, -50                       # femur releve vers l'exterieur, tibia qui redescend en biais


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 6, 0), 'racine')
    # dessous de chitine (abdomen), plaques sternales
    m.cube(co, 'ventre', (-6, 2.5, -8), (12, 3, 21), CHITINE)
    m.cube(co, 'ventre_ar', (-4, 3, 13), (8, 2, 2), CHITINE)
    # pronotum : grand bouclier d'or bombe en trois paliers, bord avant echancre
    m.cube(co, 'pronotum', (-8, 4, -15), (16, 5, 9), PRONOTUM)
    m.cube(co, 'pronotum_haut', (-7, 9, -14.5), (14, 1, 8), PRONOTUM)
    m.cube(co, 'pronotum_dos', (-5, 10, -13.5), (10, 1, 6), PRONOTUM)
    m.cube(co, 'pronotum_av', (-6, 4.5, -16), (12, 3, 1), OR)
    m.cube(co, 'scutellum', (-1.5, 9.5, -6.5), (3, 1, 2), OR)
    # elytres : deux demi-coques bombees (paliers) d'or et lapis, qui s'ouvrent en pivotant sur la charniere avant
    for side, sx in (('d', 1), ('g', -1)):
        def X(a, w):
            return a if sx > 0 else -a - w
        el = m.bone(f'elytre_{side}', (sx * 0.5, 10, -6), co)
        m.cube(el, f'elytre_{side}_c', (X(0.5, 8), 4, -6.5), (8, 4, 20), ELYTRE)
        m.cube(el, f'elytre_{side}_mi', (X(0.5, 7), 8, -6), (7, 2, 18), ELYTRE)
        m.cube(el, f'elytre_{side}_dos', (X(0.5, 5), 10, -4.5), (5, 1, 14), ELYTRE)
        m.cube(el, f'elytre_{side}_bout', (X(0.5, 6), 4.5, 13.5), (6, 4, 2), ELYTRE)
        m.cube(el, f'elytre_{side}_pointe', (X(0.5, 4), 5, 15.5), (4, 3, 1), OR)
        m.cube(el, f'elytre_{side}_bord', (X(8.5, 1), 4, -5.5), (1, 2, 18), OR)
        # aile membraneuse repliee sous l'elytre (pointe vers l'arriere) ; se deploie de cote
        ai = m.bone(f'aile_{side}', (sx * 2.5, 9, -4), co)
        m.cube(ai, f'aile_{side}_c', (X(1, 6), 8.5, -4), (6, 1, 20), AILE)
    # tete : chaperon en eventail dentele, yeux de cornaline, antennes en massue
    te = m.bone('tete', (0, 6.5, -15), co)
    m.cube(te, 'crane', (-4, 3.5, -19), (8, 4, 4), CHITINE)
    m.cube(te, 'chaperon', (-6.5, 3, -23), (13, 2, 5), OR)
    m.cube(te, 'chaperon_dos', (-5, 5, -22), (10, 1, 3), OR)
    for k in range(6):
        m.cube(te, f'dent_{k}', (-5.5 + 2 * k, 3, -24), (1, 1, 1), OR, share='dent')
    for k, sx in enumerate((1, -1)):
        m.cube(te, f'oeil_{k}', (sx * 4 - (0 if sx > 0 else 1), 5, -18.5), (1, 2, 2), CORNALINE, share='oeil')
        an = m.bone(f'antenne_{"dg"[k]}', (sx * 3, 6.5, -19), te)
        m.cube(an, f'antenne_{k}_tige', (sx * 3 - 0.5, 6.5, -22), (1, 1, 3), PATTE, share='antenne_tige', rot=(-20, 20 * sx, 0), origin=(sx * 3, 6.5, -19))
        m.cube(an, f'antenne_{k}_massue', (sx * 3.5 - 1, 7.5, -24), (2, 2, 2), LAPIS, share='massue', rot=(-20, 20 * sx, 0), origin=(sx * 3, 6.5, -19))
    # six pattes ecartees : hanche (lacet) -> femur qui monte vers l'exterieur -> tibia dente qui descend en biais ;
    # les avant en rateaux
    for side, sx in (('d', 1), ('g', -1)):
        def X(a, w):
            return a if sx > 0 else -a - w
        for k, z in enumerate(LEG_Z):
            p = m.bone(f'patte_{side}{k}', (sx * 6, 4, z), co, rot=(0, LEG_YAW[k] * sx, FEMUR * sx))
            m.cube(p, f'femur_{side}{k}', (X(5.5, 7), 3, z - 1), (7, 2, 2), PATTE, share='femur')
            m.cube(p, f'femur_or_{side}{k}', (X(8, 4), 5, z - 0.5), (4, 1, 1), OR, share='femur_or')
            ti = m.bone(f'tibia_{side}{k}', (sx * 12, 4, z), p, rot=(0, 0, TIBIA * sx))
            m.cube(ti, f'tibia_{side}{k}_c', (X(11, 2), -5, z - 1), (2, 9, 2), PATTE, share='tibia')
            m.cube(ti, f'tarse_{side}{k}', (X(11.5, 1), -7, z - 0.5), (1, 2, 1), PATTE, share='tarse')
            if k == 0:                                                                         # rateau : grosses dents
                for j in range(3):
                    m.cube(ti, f'rateau_{side}{j}', (X(13, 1), -3.5 + 2.5 * j, z - 0.5), (1, 1, 1), OR, share='rateau')
            else:
                m.cube(ti, f'epine_{side}{k}', (X(13, 1), -2, z - 0.5), (1, 1, 1), PATTE, share='epine')
    return m


COLORS = {'racine': 0, 'corps': 1, 'tete': 2, 'elytre_d': 3, 'elytre_g': 3, 'aile_d': 4, 'aile_g': 4}


def legs(spread=0.0, lift=None, swing=None, knee=0.0):
    """Pattes : spread = ecartees (z) ; lift[i] = levee (z, degres) ; swing[i] = balancier (lacet) ; knee = tibias plies."""
    out = {}
    i = 0
    for s, sx in (('d', 1), ('g', -1)):
        for k in range(3):
            l = lift[i] if lift else 0.0
            w = swing[i] if swing else 0.0
            out[f'patte_{s}{k}'] = (0, w * sx, (spread + l) * sx)
            out[f'tibia_{s}{k}'] = (0, 0, (-l * 0.6 - knee) * sx)
            i += 1
    return out


def shell(open_=0.0, wing=0.0, flap=0.0):
    """Elytres ouvertes (degres) et ailes deployees (0..1, + battement)."""
    out = {}
    for s, sx in (('d', 1), ('g', -1)):
        out[f'elytre_{s}'] = (-open_ * 0.35, 0, open_ * sx)
        out[f'aile_{s}'] = (-10 * wing, -sx * 80 * wing, (20 * wing + flap) * sx)
    return out


def gait(ph, amp=22, lift=18):
    """Marche en tripode : (d0, g1, d2) en opposition de (g0, d1, g2)."""
    sw, li = [], []
    for i in range(6):
        g = (0, 1, 0, 1, 0, 1)[i] if i < 3 else (1, 0, 1)[i - 3]
        p = 2 * math.pi * (ph + 0.5 * g)
        sw.append(amp * math.sin(p))
        li.append(lift * max(0.0, math.cos(p)))
    return legs(0, li, sw)


def animations(m):
    P, M = ek.key_poses, ek.M
    L = 'linear'
    ALL = ELYTRES + AILES + PATTES + TIBIAS + ['corps', 'tete', 'antenne_d', 'antenne_g']

    def ant(ph, a=12):
        return {'antenne_d': (a * math.sin(2 * math.pi * ph), 8 * math.sin(4 * math.pi * ph), 0),
                'antenne_g': (a * math.sin(2 * math.pi * ph + 1.3), -8 * math.sin(4 * math.pi * ph + 0.7), 0)}

    # --- repos (1,6 s) : respire (elytres qui se soulevent a peine), antennes qui fouillent l'air, une patte avant gratte
    a = m.anim('repos', 1.6, 'loop')
    fr = []
    for i in range(9):
        u = i / 8
        scratch = 14 * max(0.0, math.sin(2 * math.pi * u * 2)) if u > 0.5 else 0.0
        fr.append((1.6 * u, M(shell(3 + 3 * math.sin(2 * math.pi * u)), ant(u), legs(0, [scratch, 0, 0, 0, 0, 0], [-scratch, 0, 0, 0, 0, 0]),
                              {'tete': (3 * math.sin(2 * math.pi * u), 6 * math.sin(2 * math.pi * u), 0)}), 'catmullrom'))
    P(a, fr, bones=ALL)
    P(a, [(1.6 * i / 8, {'corps': (0, 0.3 * math.sin(2 * math.pi * i / 8), 0)}, 'catmullrom') for i in range(9)], 'position', bones=['corps'])

    # --- marche (0,5 s) : tripode rapide, le corps tangue a peine
    a = m.anim('marche', 0.5, 'loop')
    P(a, [(0.5 * i / 8, M(gait(i / 8), ant(i / 8, 6), {'corps': (0, 3 * math.sin(2 * math.pi * i / 8), 2 * math.sin(2 * math.pi * i / 8))}), 'catmullrom')
          for i in range(9)], bones=ALL)
    P(a, [(0.5 * i / 8, {'corps': (0, 0.4 * abs(math.sin(2 * math.pi * i / 8)), 0)}, 'catmullrom') for i in range(9)], 'position', bones=['corps'])

    # --- pelle (1,0 s, frappe 0,45) : pique du nez, chaperon au ras du sol (pattes arriere tendues), puis se cabre d'un
    #     coup en relevant la tete : la proie est projetee
    a = m.anim('pelle', 1.0, 'once')
    baisse = M(legs(-6, [0, 0, -14, 0, 0, -14], [10, 0, -10, 10, 0, -10]), {'corps': (-12, 0, 0), 'tete': (-26, 0, 0)}, ant(0.2, 20))
    leve = M(legs(4, [20, 0, 0, 20, 0, 0], [-20, 0, 0, -20, 0, 0]), shell(10), {'corps': (24, 0, 0), 'tete': (40, 0, 0)}, ant(0.5, 20))
    P(a, [(0, {}), (0.3, baisse), (0.38, M(baisse, {'corps': (-2, 0, 0)})), (0.45, leve, L), (0.6, M(leve, {'corps': (4, 0, 0)})), (1.0, {})], bones=ALL)
    P(a, [(0, {'corps': (0, 0, 0)}), (0.3, {'corps': (0, -1.5, -1)}), (0.45, {'corps': (0, 2, -2)}, L), (0.6, {'corps': (0, 1.5, -1.5)}), (1.0, {'corps': (0, 0, 0)})],
      'position', bones=['corps'])

    # --- boule (1,6 s, frappe 0,8) : ratisse le sable des pattes avant (quatre coups rapides), puis pousse la boule du
    #     chaperon en avancant d'un pas, pattes arriere arc-boutees
    a = m.anim('boule', 1.6, 'once')
    fr = [(0, {})]
    for i in range(4):
        t = 0.1 + 0.13 * i
        fr.append((t, M(legs(0, [30, 0, 0, 0, 0, 0] if i % 2 == 0 else [0, 0, 0, 30, 0, 0], [-34, 0, 0, 0, 0, 0] if i % 2 == 0 else [0, 0, 0, -34, 0, 0]),
                        {'corps': (-8, 0, 0), 'tete': (-12, 0, 0)}, ant(i / 4, 16))))
        fr.append((t + 0.065, M(legs(0, [0, 0, 0, 0, 0, 0], [24, 0, 0, 24, 0, 0]), {'corps': (-8, 0, 0), 'tete': (-12, 0, 0)}, ant(i / 4 + 0.1, 16))))
    pousse = M(legs(0, [0, 10, 0, 0, 10, 0], [10, -10, -30, 10, -10, -30], 10), {'corps': (-6, 0, 0), 'tete': (-8, 0, 0)}, ant(0.5, 10))
    fr += [(0.7, M(pousse, {'corps': (-4, 0, 0)})), (0.8, pousse, L), (0.95, M(pousse, {'tete': (8, 0, 0)})), (1.6, {})]
    P(a, fr, bones=ALL)
    P(a, [(0, {'corps': (0, 0, 0)}), (0.7, {'corps': (0, -0.5, 1)}), (0.8, {'corps': (0, 0, -3)}, L), (1.0, {'corps': (0, 0, -3)}), (1.6, {'corps': (0, 0, 0)})],
      'position', bones=['corps'])

    # --- tempete (1,6 s, frappe 0,6, souffle jusqu'a 1,2) : ouvre grand les elytres, deplie les ailes, se cabre ; les ailes
    #     vrombissent tres vite
    a = m.anim('tempete', 1.6, 'once')
    fr = [(0, {}), (0.2, M(shell(40, 0.3), {'corps': (6, 0, 0)}, ant(0.2, 20))), (0.4, M(shell(62, 1.0), {'corps': (14, 0, 0), 'tete': (10, 0, 0)}))]
    for i in range(16):
        t = 0.45 + 0.05 * i
        fr.append((t, M(shell(64, 1.0, 26 * (-1) ** i), legs(4), {'corps': (16 + 2 * (-1) ** i, 0, 0), 'tete': (12, 0, 0)}, ant(i / 6, 24)), L))
    fr += [(1.35, M(shell(40, 0.4), {'corps': (6, 0, 0)})), (1.6, {})]
    P(a, fr, bones=ALL)

    # --- degats (0,4 s) : se ramasse, elytres claquent, une patte se replie
    a = m.anim('degats', 0.4, 'once')
    choc = M(shell(14), legs(-10, [0, 20, 0, 0, 20, 0], None, 20), {'corps': (8, 10, 10), 'tete': (14, -10, 0)}, ant(0.3, 30))
    P(a, [(0, {}), (0.06, choc, L), (0.2, M(choc, {'corps': (-4, -12, -8)})), (0.4, {})], bones=ALL)

    # --- mort (2,0 s, figee) : se cabre, bascule sur le dos ; pattes qui s'agitent puis se replient sur le ventre
    a = m.anim('mort', 2.0, 'hold')
    dos = {'corps': (0, 0, 180), 'tete': (20, 0, 0)}
    agite = [(0.7 + 0.1 * i, M(dos, legs(-30, [20 * (-1) ** (i + j) for j in range(6)], [20 * (-1) ** (i + j + 1) for j in range(6)], 30)), L) for i in range(6)]
    fin = M(dos, legs(-50, None, [20, 0, -20, 20, 0, -20], 70), shell(8), ant(0.0, 0), {'antenne_d': (30, 0, 0), 'antenne_g': (30, 0, 0)})
    P(a, [(0, {}), (0.2, M({'corps': (30, 0, 20)}, shell(20))), (0.45, M({'corps': (10, 0, 120)}, shell(20)), L), (0.6, M(dos, shell(10)), L)] + agite +
      [(1.5, fin), (2.0, fin)], bones=ALL)
    P(a, [(0, {'corps': (0, 0, 0)}), (0.2, {'corps': (0, 3, 0)}), (0.45, {'corps': (0, 6, 0)}, L), (0.6, {'corps': (0, 1.0, 0)}, L), (0.7, {'corps': (0, 1.0, 0)}),
          (2.0, {'corps': (0, 1.0, 0)})], 'position', bones=['corps'])
