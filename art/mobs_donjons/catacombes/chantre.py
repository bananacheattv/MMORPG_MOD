# -*- coding: utf-8 -*-
"""Chantre : spectre chanteur des Catacombes. Le maitre de chapelle de l'ossuaire, mort en plein office et qui n'a jamais
cesse de chanter : soutane noire et surplis de lin jauni a dentelle, etole violette brodee d'argent, capuchon rabattu sur
un crane dont la machoire se decroche pour tenir les notes. Pas de jambes : sous la soutane il n'y a plus qu'une brume
d'ame bleu pale. De la main gauche il tient ouvert l'antiphonaire des morts (cuir sang-de-boeuf, portees rouges, neumes
carres) ; de la main droite, longs doigts d'os, il bat la mesure.

Attaques : psaume (inspire, se penche et chante a pleine voix : une onde sonore en cone le renverse devant lui), neumes
(tourne la page, trois notes d'ame s'en echappent et poursuivent la cible), requiem (bras au ciel, tient la note : trois
visages de choristes morts sortent du sol autour de la cible et hurlent, ralentissent et affaiblissent)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import (C, SOUTANE, SOUTANE_BAS, SURPLIS, SURPLIS_DENTELLE, ETOLE, CRANE, OS, CAPUCHON, ARGENT, AME, GORGE, CUIR,
                   PAGES, SIGNET)

KEY = 'chantre'
TITLE = 'Chantre'
CLS = 'Chantre'
ENTITY_CLASS = 'ChantreEntity'
VISIBLE_BOX = (0.9, 1.9, 0)
VIEW_SCALE = 4.6
SHEET_SCALE = 3.0
GIF_SCALE = 3.0
NOMS = ('Chantre', 'Cantor')
SONS = {
    'flotte': (2, 'La soutane bruisse', 'The cassock rustles'),
    'chant': (3, 'Le Chantre psalmodie', 'The Cantor chants'),
    'inspire': (1, 'Le Chantre inspire', 'The Cantor draws breath'),
    'psaume': (1, 'Le Chantre chante à pleine voix', 'The Cantor sings out'),
    'onde': (1, 'Une onde sonore renverse tout', 'A sound wave bursts'),
    'page': (2, 'Une page tourne', 'A page turns'),
    'neume': (1, 'Des notes s’échappent du livre', 'Notes fly from the book'),
    'touche': (2, 'Une note frappe', 'A note strikes'),
    'requiem': (1, 'Le Chantre entonne le requiem', 'The Cantor intones the requiem'),
    'hurle': (1, 'Le chœur des morts hurle', 'The choir of the dead screams'),
    'cri': (2, 'Le Chantre gémit', 'The Cantor moans'),
    'mort': (1, 'Le chant s’éteint', 'The chant fades'),
    'ambiance': (2, 'Un chant lointain', 'A distant chant'),
}
FRAPPES = {'psaume': 0.6, 'neumes': 0.7, 'requiem': 1.0}

Y = 8                                                              # il flotte : la brume du bas ne touche pas le sol
VISAGE = stamp(['.ooooo.', 'ooooooo', 'oKKoKKo', 'oKVoVKo', 'odoKodo', 'dooKood', 'OdOdOdO'], C, glow='V')
DENTS = stamp(['OdOdOd', 'dooood'], C)
CREUX = stamp(['KKKKKKKKK'] * 10, C)


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 22 + Y, 0), 'racine')
    # buste : surplis de lin sur la soutane, col noir, reliquaire d'argent sur la poitrine
    m.cube(co, 'buste', (-5, 23 + Y, -4), (10, 9, 8), SURPLIS)
    m.cube(co, 'epaules', (-6.5, 31 + Y, -4.5), (13, 3, 9), SURPLIS)
    m.cube(co, 'col', (-3, 34 + Y, -3), (6, 2, 6), SOUTANE)
    m.cube(co, 'reliquaire', (-1, 28 + Y, -5), (2, 3, 1), ARGENT)
    # etole violette : deux pans brodes qui tombent du cou jusque sous le surplis
    et = m.bone('etole', (0, 34 + Y, -5), co)
    m.cube(et, 'etole_g', (-3.5, 13 + Y, -5.5), (2, 21, 1), ETOLE, share='etole')
    m.cube(et, 'etole_d', (1.5, 13 + Y, -5.5), (2, 21, 1), ETOLE, share='etole', mirror=True)
    # bas du surplis (dentelle) puis soutane qui s'effiloche en brume d'ame
    pa = m.bone('pans', (0, 23 + Y, 0), co)
    m.cube(pa, 'pans_c', (-6, 14 + Y, -4.5), (12, 9, 9), SURPLIS_DENTELLE)
    so = m.bone('soutane', (0, 23 + Y, 0), co)
    m.cube(so, 'soutane_c', (-5, 8 + Y, -3.5), (10, 15, 7), SOUTANE)
    sb = m.bone('soutane_bas', (0, 8 + Y, 0), so)
    m.cube(sb, 'soutane_bas_c', (-4.5, 2 + Y, -3), (9, 6, 6), SOUTANE_BAS)
    tr = m.bone('traine', (0, 2 + Y, 0), sb)
    m.cube(tr, 'traine_c', (-3.5, -2 + Y, -2.5), (7, 4, 5), AME)
    t1 = m.bone('traine_1', (0, -2 + Y, 0), tr)
    m.cube(t1, 'traine_1c', (-1.5, -7 + Y, -1), (3, 5, 2), AME)
    # tete : crane sous le capuchon, machoire qui se decroche, gorge de lumiere d'ame
    te = m.bone('tete', (0, 36 + Y, -0.5), co)
    m.cube(te, 'crane', (-3.5, 37 + Y, -4.5), (7, 7, 7), CRANE, deco={'north': [VISAGE]})
    m.cube(te, 'gorge', (-2.5, 35 + Y, -4), (5, 2, 4), GORGE)
    m.cube(te, 'capuchon', (-4.5, 36 + Y, -3.5), (9, 10, 8), CAPUCHON, deco={'north': [CREUX]})
    m.cube(te, 'rabat', (-5, 44 + Y, -5.5), (10, 2, 2), CAPUCHON)
    mc = m.bone('machoire', (0, 37.5 + Y, 0.5), te)
    m.cube(mc, 'machoire_c', (-3, 35 + Y, -4.5), (6, 2, 6), OS, deco={'north': [DENTS]})
    po = m.bone('pointe', (0, 45 + Y, 4), te, rot=(30, 0, 0))
    m.cube(po, 'pointe_c', (-2.5, 42 + Y, 4), (5, 3, 4), CAPUCHON)
    m.cube(po, 'pointe_bout', (-1, 41 + Y, 8), (2, 2, 3), CAPUCHON)
    # bras : manches de surplis en cloche a dentelle, avant-bras et mains d'os
    for side, sx in (('d', 1), ('g', -1)):
        b = m.bone(f'bras_{side}', (6.5 * sx, 33 + Y, -0.5), co)
        m.cube(b, f'manche_{side}', (6.5 * sx - 2.5, 26 + Y, -3), (5, 8, 5), SURPLIS, share='manche')
        m.cube(b, f'manche_bas_{side}', (6.5 * sx - 3, 22 + Y, -3.5), (6, 4, 6), SURPLIS_DENTELLE, share='manche_bas')
        ab = m.bone(f'avant_bras_{side}', (6.5 * sx, 27 + Y, -0.5), b)
        m.cube(ab, f'radius_{side}', (6.5 * sx - 1, 19 + Y, -1.5), (2, 8, 2), OS, share='radius')
        mn = m.bone(f'main_{side}', (6.5 * sx, 19 + Y, -0.5), ab)
        m.cube(mn, f'paume_{side}', (6.5 * sx - 1.5, 16 + Y, -2), (3, 3, 3), OS, share='paume')
    # main droite : longs doigts d'os qui battent la mesure
    for k, (x, z) in enumerate(((5, -2), (6, -2.5), (7, -2))):
        m.cube('main_d', f'doigt_{k}', (x, 11 + Y + (k == 1), z), (1, 5 - (k == 1), 1), OS, share=None if k == 1 else 'doigt',
               rot=(-8, 0, 8 * (k - 1)), origin=(x + 0.5, 16 + Y, z + 0.5))
    m.cube('main_d', 'pouce', (4, 14 + Y, -2.5), (1, 3, 1), OS, rot=(0, 0, -25), origin=(4.5, 16.5 + Y, -2))
    # main gauche : l'antiphonaire ouvert (reliure de cuir, portees rouges), une page qui tourne, le signet violet
    li = m.bone('livre', (-6.5, 16 + Y, -0.5), 'main_g')
    m.cube(li, 'plat_g', (-13.5, 15 + Y, -5), (7, 1, 9), CUIR)
    m.cube(li, 'plat_d', (-6.5, 15 + Y, -5), (7, 1, 9), CUIR)
    m.cube(li, 'dos', (-7, 14 + Y, -5), (1, 1, 9), CUIR)
    m.cube(li, 'pages_g', (-13, 16 + Y, -4.5), (6, 1, 8), PAGES)
    m.cube(li, 'pages_d', (-6, 16 + Y, -4.5), (6, 1, 8), PAGES)
    m.cube(li, 'signet', (-7, 11 + Y, -3.5), (1, 4, 1), SIGNET)
    pg = m.bone('page', (-6.5, 17 + Y, -0.5), li)
    m.cube(pg, 'feuille', (-6, 17 + Y, -4.5), (6, 1, 8), PAGES)
    return m


COLORS = {'racine': 0, 'corps': 1, 'tete': 2, 'pans': 3, 'bras_d': 4, 'livre': 5, 'traine': 6}


def animations(m):
    M = ek.M
    L = 'linear'
    ALL = ['corps', 'etole', 'pans', 'soutane', 'soutane_bas', 'traine', 'traine_1', 'tete', 'machoire', 'pointe', 'bras_d', 'avant_bras_d', 'main_d',
           'bras_g', 'avant_bras_g', 'main_g', 'livre', 'page']
    DOS = ('corps', 'tete', 'pointe')

    def S(base, d):
        out = dict(base)
        out.update(d)
        return out

    def P(a, frames, channel='rotation', interp=None, bones=None):
        if channel == 'rotation':
            frames = [(f[0], {k: ((-v[0], v[1], v[2]) if k in DOS else v) for k, v in f[1].items()}) + tuple(f[2:]) for f in frames]
        return ek.key_poses(a, frames, channel, interp, bones)

    def tient(pose, tilt=15):
        """Le livre reste a plat devant lui, incline vers son visage, quoi que fasse le bras gauche ; l'etole reste
        pendue malgre le buste penche."""
        arm = pose.get('bras_g', (0, 0, 0))[0] + pose.get('avant_bras_g', (0, 0, 0))[0] + pose.get('main_g', (0, 0, 0))[0]
        out = dict(pose)
        lv = pose.get('livre', (0, 0, 0))
        out['livre'] = (lv[0] - arm - tilt, lv[1], lv[2])
        out['etole'] = (pose.get('corps', (0, 0, 0))[0] * 0.7 + pose.get('etole', (0, 0, 0))[0], 0, 0)
        return out

    garde = tient({'corps': (4, 0, 0), 'tete': (-6, 0, 0), 'bras_d': (22, 0, 12), 'avant_bras_d': (34, 0, 0), 'main_d': (10, 0, 0),
                   'bras_g': (30, 0, 4), 'avant_bras_g': (62, -40, 0), 'main_g': (0, 0, 0), 'livre': (0, 0, 0),
                   'pans': (-2, 0, 0), 'soutane': (-2, 0, 0), 'soutane_bas': (-2, 0, 0), 'machoire': (0, 0, 0), 'traine': (-5, 0, 0),
                   'traine_1': (-8, 0, 0)})

    def flotte(a, length, amp=1.0, n=8):
        P(a, [(length * k / n, {'corps': (0, amp * math.sin(2 * math.pi * k / n), 0)}, 'catmullrom') for k in range(n + 1)], 'position', bones=['corps'])

    def drape(a, length, amp=3.0, n=8, base=None):
        base = base or garde
        P(a, [(length * k / n, {'soutane_bas': (base['soutane_bas'][0] + amp * math.sin(2 * math.pi * k / n), 0, amp * 0.5 * math.cos(2 * math.pi * k / n)),
                                'traine': (base['traine'][0] + amp * 1.5 * math.sin(2 * math.pi * k / n - 1), 0, amp * math.cos(2 * math.pi * k / n - 1)),
                                'traine_1': (base['traine_1'][0] + amp * 2 * math.sin(2 * math.pi * k / n - 2), 0, amp * 1.5 * math.cos(2 * math.pi * k / n - 2))},
                'catmullrom')
               for k in range(n + 1)], bones=['soutane_bas', 'traine', 'traine_1'])

    # --- repos (2,4 s) : flotte, fredonne (la machoire bat doucement), bat la mesure de la main droite, lit son livre
    a = m.anim('repos', 2.4, 'loop')
    fr = []
    for k in range(5):
        t = 2.4 * k / 4
        up = k % 2 == 1
        fr.append((t, S(garde, {'main_d': (10 + (24 if up else 0), 0, 0), 'avant_bras_d': (34 + (14 if up else 0), 0, 0), 'machoire': (-9 if up else -3, 0, 0),
                                'tete': (-6 + (4 if up else 0), (6 if k == 1 else -6 if k == 3 else 0), 0)}), 'catmullrom'))
    P(a, fr, bones=['corps', 'tete', 'machoire', 'bras_d', 'avant_bras_d', 'main_d', 'bras_g', 'avant_bras_g', 'main_g', 'livre', 'etole', 'pans', 'soutane'])
    flotte(a, 2.4)
    drape(a, 2.4)
    ek.sway(a, ['pointe'], 2.4, 4, axis=0, base={'pointe': (0, 0, 0)})

    # --- marche (1,6 s) : glisse en avant, penche, la soutane et la brume trainent derriere ; il chante toujours
    a = m.anim('marche', 1.6, 'loop')
    glisse = tient(S(garde, {'corps': (12, 0, 0), 'pans': (-10, 0, 0), 'soutane': (-10, 0, 0), 'soutane_bas': (-10, 0, 0), 'tete': (-12, 0, 0),
                             'bras_d': (-6, 0, 14), 'avant_bras_d': (24, 0, 0)}))
    P(a, [(0, S(glisse, {'machoire': (-4, 0, 0)})), (0.8, tient(M(glisse, {'corps': (-4, 0, 0), 'bras_d': (10, 0, 0), 'machoire': (-6, 0, 0)}))),
          (1.6, S(glisse, {'machoire': (-4, 0, 0)}))], bones=ALL[:-1])
    flotte(a, 1.6, 1.4)
    drape(a, 1.6, 4.0, base=glisse)

    # --- psaume (1,2 s, onde 0,6) : se redresse et inspire (buste et capuchon en arriere, bras droit ouvert), puis se jette en
    #     avant, machoire grande ouverte, bras droit tendu vers la cible : l'onde part ; il tient la note puis se referme
    a = m.anim('psaume', 1.2, 'once')
    inspire = tient(S(garde, {'corps': (-14, 0, 0), 'tete': (-22, 0, 0), 'bras_d': (40, 0, 60), 'avant_bras_d': (20, 0, 0), 'main_d': (-10, 0, 0),
                              'machoire': (-6, 0, 0), 'pans': (8, 0, 0), 'soutane': (8, 0, 0)}))
    chante = tient(S(garde, {'corps': (14, 0, 0), 'tete': (-6, 0, 0), 'bras_d': (96, 0, 10), 'avant_bras_d': (6, 0, 0), 'main_d': (-20, 0, 0),
                             'machoire': (-38, 0, 0), 'pans': (-16, 0, 0), 'soutane': (-16, 0, 0), 'soutane_bas': (-14, 0, 0)}))
    P(a, [(0, garde), (0.35, inspire), (0.45, M(inspire, {'corps': (-2, 0, 0)})), (0.6, chante, L), (0.72, M(chante, {'corps': (4, 0, 0)})),
          (0.95, M(chante, {'corps': (-2, 0, 0), 'machoire': (6, 0, 0)})), (1.2, garde)], bones=ALL)
    P(a, [(0, {'pans': ek.SC(1)}), (0.4, {'pans': (1.05, 1.0, 1.05)}), (0.62, {'pans': (0.95, 1.0, 0.95)}), (1.2, {'pans': ek.SC(1)})], 'scale', bones=['pans'])
    flotte(a, 1.2, 0.6)

    # --- neumes (1,4 s, notes 0,7 / 0,8 / 0,9) : la main droite passe au-dessus du livre et tourne la page (0,3 a 0,6) ; il
    #     leve le livre et chante trois notes, un coup de menton pour chacune
    a = m.anim('neumes', 1.4, 'once')
    tourne = tient(S(garde, {'bras_d': (40, 0, -20), 'avant_bras_d': (60, -30, 0), 'main_d': (20, 0, 0), 'tete': (6, 0, 0), 'corps': (8, 0, 0)}))
    leve = tient(S(garde, {'bras_g': (60, 0, -10), 'avant_bras_g': (50, 20, 0), 'bras_d': (60, 0, 40), 'avant_bras_d': (20, 0, 0), 'main_d': (-10, 0, 0),
                           'tete': (-14, 0, 0), 'corps': (-6, 0, 0)}), tilt=35)
    fr = [(0, garde), (0.3, S(tourne, {'page': (0, 0, 0)})), (0.55, S(tourne, {'page': (0, 0, -170)}), L), (0.62, leve)]
    for k, t in enumerate((0.7, 0.8, 0.9)):
        fr.append((t, M(leve, {'machoire': (-30, 0, 0), 'tete': (8, (k - 1) * 10, 0), 'main_d': (20, 0, 0)}), L))
        fr.append((t + 0.06, M(leve, {'machoire': (-10, 0, 0)})))
    fr += [(1.4, S(garde, {'page': (0, 0, -170)}))]
    P(a, fr, bones=ALL)
    flotte(a, 1.4, 0.8)

    # --- requiem (2,0 s, hurlement 1,0) : ouvre les bras au ciel (livre leve haut dans la gauche), tete renversee, machoire
    #     ouverte au maximum : il tient une longue note ; tout le corps vibre ; se referme lentement
    a = m.anim('requiem', 2.0, 'once')
    ciel = tient(S(garde, {'corps': (-18, 0, 0), 'tete': (-34, 0, 0), 'bras_d': (140, 0, -34), 'avant_bras_d': (14, 0, 0), 'main_d': (-10, 0, 0),
                           'bras_g': (140, 0, 34), 'avant_bras_g': (14, 0, 0), 'machoire': (-44, 0, 0), 'pans': (14, 0, 0), 'soutane': (14, 0, 0),
                           'soutane_bas': (10, 0, 0)}), tilt=20)
    fr = [(0, garde), (0.45, S(ciel, {'machoire': (-16, 0, 0)})), (0.7, ciel)]
    for k in range(6):
        t = 0.8 + k * 0.1
        fr.append((t, M(ciel, {'corps': (0, 0, 2 if k % 2 else -2), 'tete': (0, 0, -3 if k % 2 else 3)}), L))
    fr += [(1.45, ciel), (2.0, garde)]
    P(a, fr, bones=ALL)
    P(a, [(0, {'pans': ek.SC(1)}), (0.7, {'pans': (1.1, 1.0, 1.1)}), (1.4, {'pans': (1.14, 1.0, 1.14)}), (2.0, {'pans': ek.SC(1)})], 'scale', bones=['pans'])
    P(a, [(0, {'corps': (0, 0, 0)}), (0.7, {'corps': (0, 3, 0)}), (1.45, {'corps': (0, 4, 0)}), (2.0, {'corps': (0, 0, 0)})], 'position', bones=['corps'])

    # --- degats (0,45 s) : rejete en arriere, la machoire claque, les bras battent
    a = m.anim('degats', 0.45, 'once')
    choc = tient(M(garde, {'corps': (-22, 8, 0), 'tete': (-16, -10, 0), 'bras_d': (-20, 0, 20), 'bras_g': (-10, 0, -10), 'pans': (18, 0, 0),
                           'machoire': (-20, 0, 0)}))
    P(a, [(0, garde), (0.06, choc, L), (0.2, tient(M(choc, {'corps': (8, -6, 0), 'machoire': (14, 0, 0)}))), (0.45, garde)], bones=ALL)

    # --- mort (2,4 s, figee) : derniere note, bras au ciel ; la machoire tombe ; la soutane s'effondre, vide, sur le sol ;
    #     le livre tombe a plat ; le crane roule a cote ; la brume d'ame se dissipe
    a = m.anim('mort', 2.4, 'hold')
    tord = tient(S(garde, {'corps': (-26, 16, 0), 'tete': (-36, 10, 0), 'bras_d': (145, 0, -30), 'bras_g': (140, 0, 30), 'machoire': (-40, 0, 0),
                           'pans': (16, 0, 0)}), tilt=20)
    tas = {'corps': (84, 0, 6), 'tete': (40, 30, 20), 'machoire': (-50, 0, 0), 'pointe': (20, 0, 0), 'bras_d': (30, 0, 60), 'avant_bras_d': (20, 0, 0),
           'bras_g': (20, 0, -70), 'avant_bras_g': (10, 0, 0), 'livre': (0, 0, 80), 'pans': (-70, 0, 0), 'soutane': (-70, 0, 0), 'soutane_bas': (-30, 0, 0),
           'etole': (20, 0, 0)}
    P(a, [(0, garde), (0.5, tord), (0.7, M(tord, {'corps': (-6, 0, 0)})), (1.3, tas, L), (1.42, M(tas, {'corps': (-6, 0, 0)})), (1.55, tas), (2.4, tas)],
      bones=ALL)
    P(a, [(0, {}), (0.5, {'corps': (0, 3, 0)}), (1.3, {'corps': (0, -24, 4)}, L), (1.42, {'corps': (0, -22.5, 4)}), (1.55, {'corps': (0, -24, 4)}),
          (2.4, {'corps': (0, -24, 4)})], 'position', bones=['corps'])
    P(a, [(0, {'traine': ek.SC(1)}), (0.6, {'traine': ek.SC(1)}), (1.5, {'traine': ek.SC(0.01)}), (2.4, {'traine': ek.SC(0.01)})], 'scale', bones=['traine'])
