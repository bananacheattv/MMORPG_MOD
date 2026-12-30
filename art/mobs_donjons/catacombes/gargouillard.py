# -*- coding: utf-8 -*-
"""Gargouillard : gargouille des Catacombes. Une des gargouilles qui crachaient l'eau de pluie des toits de la cathedrale
engloutie, descendue de sa corniche quand la cathedrale a sombre sous la terre : pierre grise rongee de lichen et striee
de coulures, ailes de chauve-souris sculptees, cornes rabattues, gueule de crapaud ou ressort encore le goulot de plomb
vert-de-gris par ou passait l'eau ; une gouttiere creusee court le long de son echine. Ses yeux luisent de la meme lueur
d'ame que les morts de l'ossuaire.

Attaques : griffes (se dresse et lacere des deux pattes avant), bond (deploie les ailes, saute de tout son poids et
retombe griffes en avant : la dalle eclate), gargouille (se cabre et vomit un long jet d'eau croupie qui forme une
mare : ralentit et empoisonne)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import (P_ROCHE, P_OS, P_SPECTRE, PIERRE, PIERRE_TETE, PIERRE_SOMBRE, AILE_PIERRE, PLOMB, CROC, GRIFFE_P)

KEY = 'gargouillard'
TITLE = 'Gargouillard'
CLS = 'Gargouillard'
ENTITY_CLASS = 'GargouillardEntity'
VISIBLE_BOX = (1.2, 1.5, 0)
VIEW_SCALE = 4.4
SHEET_SCALE = 3.0
GIF_SCALE = 3.0
NOMS = ('Gargouillard', 'Gargoyle')
SONS = {
    'pas': (4, 'Des griffes de pierre raclent la dalle', 'Stone claws scrape'),
    'gronde': (2, 'Le Gargouillard gronde', 'The Gargoyle growls'),
    'griffe': (2, 'Des griffes de pierre fendent l’air', 'Stone claws slash'),
    'touche': (2, 'Des griffes de pierre lacèrent', 'Stone claws rend'),
    'ailes': (2, 'Des ailes de pierre battent', 'Stone wings beat'),
    'bond': (1, 'Le Gargouillard bondit', 'The Gargoyle leaps'),
    'impact': (1, 'La dalle éclate sous la gargouille', 'The flagstone shatters'),
    'gargouille': (1, 'Le Gargouillard vomit un jet d’eau croupie', 'The Gargoyle spews foul water'),
    'flaque': (1, 'L’eau croupie gicle', 'Foul water splashes'),
    'cri': (2, 'La pierre se fend', 'Stone cracks'),
    'mort': (1, 'Le Gargouillard s’écroule en gravats', 'The Gargoyle crumbles'),
    'ambiance': (2, 'La pierre craque', 'Stone creaks'),
}
FRAPPES = {'griffes': 0.45, 'bond': 0.95, 'gargouille': 0.6}

G = {'k': P_ROCHE[0], 'K': (6, 6, 9), 'd': P_ROCHE[2], 'l': P_ROCHE[6], 'v': P_SPECTRE[4], 'V': P_SPECTRE[6], 'O': P_OS[5], 'o': P_OS[3]}
FACE = stamp(['.........', 'ddd...ddd', 'dKKKdKKKd', 'KVvKdKvVK', 'dKKd.dKKd', '...dld...', '..d...d..', '.........'], G, glow='vV')
NARINES = stamp(['.......', '.kK.Kk.', '..d.d..', '.......'], G)
DENTS = stamp(['O.Oo.oO.O'[:8], '........', '........'], G)


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    ba = m.bone('bassin', (0, 13, 5), 'racine')
    m.cube(ba, 'hanches', (-5, 9, 1), (10, 8, 9), PIERRE)
    co = m.bone('corps', (0, 15, 3), ba)
    m.cube(co, 'torse', (-6, 13, -7), (12, 11, 10), PIERRE)
    m.cube(co, 'poitrail', (-5, 12, -8.5), (10, 7, 3), PIERRE)
    m.cube(co, 'gouttiere', (-1, 24, -6), (2, 1, 9), PLOMB)
    for k, z in enumerate((-5, -1.5, 2)):
        m.cube(co, f'epine_{k}', (-0.5, 25, z), (1, 2, 1), PIERRE_SOMBRE, share='epine')
    # cou et tete grotesque : arcades lourdes, yeux d'ame, museau ride, goulot de plomb dans la gueule, cornes rabattues
    cu = m.bone('cou', (0, 21, -6), co)
    m.cube(cu, 'cou_c', (-3, 18, -10), (6, 6, 5), PIERRE)
    te = m.bone('tete', (0, 21, -10), cu)
    m.cube(te, 'crane', (-4.5, 19, -17), (9, 8, 8), PIERRE_TETE, deco={'north': [FACE]})
    m.cube(te, 'arcade', (-5, 25, -18), (10, 2, 2), PIERRE_TETE)
    m.cube(te, 'museau', (-3.5, 19, -20), (7, 4, 3), PIERRE_TETE, deco={'north': [NARINES]})
    m.cube(te, 'goulot', (-1.5, 17.5, -23), (3, 2, 4), PLOMB)
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'croc_h_{side}', (2.5 * sx - 0.5, 17, -19.5), (1, 2, 1), CROC, share='croc')
        m.cube(te, f'oreille_{side}', (4.5 * sx - (0 if sx > 0 else 3), 23, -12), (3, 3, 1), PIERRE_TETE, share='oreille',
               rot=(0, 0, -25 * sx), origin=(4.5 * sx, 24, -11.5))
        cn = m.bone(f'corne_{side}', (3 * sx, 27, -12), te, rot=(-40, 0, -18 * sx))
        m.cube(cn, f'corne_{side}_c', (3 * sx - 1, 27, -13), (2, 5, 2), PIERRE_SOMBRE, share='corne')
        m.cube(cn, f'corne_{side}_p', (3 * sx - 0.5, 32, -12.5), (1, 3, 1), PIERRE_SOMBRE, share='corne_p')
    mc = m.bone('machoire', (0, 19.5, -11), te)
    m.cube(mc, 'machoire_c', (-4, 16, -20), (8, 3, 9), PIERRE_TETE, deco={'north': [DENTS]})
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(mc, f'croc_b_{side}', (3 * sx - 0.5, 19, -19.5), (1, 2, 1), CROC, share='croc')
    # pattes avant : longs bras de singe, mains a trois griffes posees sur la dalle
    for side, sx in (('d', 1), ('g', -1)):
        b = m.bone(f'bras_{side}', (6.5 * sx, 21, -4), co)
        m.cube(b, f'bras_{side}_c', (6.5 * sx - 2, 11, -6), (4, 10, 4), PIERRE, share='bras')
        ab = m.bone(f'avant_bras_{side}', (6.5 * sx, 12, -4), b)
        m.cube(ab, f'avant_bras_{side}_c', (6.5 * sx - 1.5, 3, -5.5), (3, 9, 3), PIERRE, share='avant_bras')
        mn = m.bone(f'main_{side}', (6.5 * sx, 3, -4), ab)
        m.cube(mn, f'main_{side}_c', (6.5 * sx - 2, 0, -7), (4, 3, 5), PIERRE, share='main')
        for k in range(3):
            m.cube(mn, f'griffe_{side}{k}', (6.5 * sx - 2 + k * 1.5, 0, -9), (1, 2, 2), GRIFFE_P, share='griffe')
    # pattes arriere : cuisse repliee, jarret, pied a ergots
    for side, sx in (('d', 1), ('g', -1)):
        c = m.bone(f'cuisse_{side}', (5 * sx, 13, 6), ba)
        m.cube(c, f'cuisse_{side}_c', (5 * sx - 2.5, 6, 0), (5, 9, 7), PIERRE, share='cuisse')
        j = m.bone(f'jarret_{side}', (5 * sx, 7, 2.5), c)
        m.cube(j, f'tibia_{side}', (5 * sx - 1.5, 1, 1), (3, 7, 3), PIERRE, share='tibia')
        p = m.bone(f'pied_{side}', (5 * sx, 1.5, 2.5), j)
        m.cube(p, f'pied_{side}_c', (5 * sx - 2, 0, -3), (4, 2, 6), PIERRE, share='pied')
        for k in range(2):
            m.cube(p, f'ergot_{side}{k}', (5 * sx - 1.5 + k * 2, 0, -5), (1, 1, 2), GRIFFE_P, share='ergot')
    # ailes de chauve-souris sculptees, repliees contre le dos
    for side, sx in (('d', 1), ('g', -1)):
        a = m.bone(f'aile_{side}', (5.5 * sx, 24, 1), co)
        m.cube(a, f'membrane_{side}', (5.5 * sx - 0.5, 16, -2), (1, 12, 12), AILE_PIERRE)
        m.cube(a, f'nervure_{side}', (5.5 * sx - 1, 28, -3), (2, 2, 13), PIERRE_SOMBRE, share='nervure')
        m.cube(a, f'ergot_aile_{side}', (5.5 * sx - 0.5, 30, -3), (1, 3, 1), GRIFFE_P, share='ergot_aile')
    # queue a pointe de fleche
    q1 = m.bone('queue1', (0, 11, 10), ba)
    m.cube(q1, 'queue1_c', (-1.5, 9.5, 9.5), (3, 3, 6), PIERRE)
    q2 = m.bone('queue2', (0, 11, 15.5), q1)
    m.cube(q2, 'queue2_c', (-1, 10, 15.5), (2, 2, 6), PIERRE)
    q3 = m.bone('queue3', (0, 11, 21.5), q2)
    m.cube(q3, 'fleche', (-2, 10, 21.5), (4, 2, 3), PIERRE_SOMBRE)
    m.cube(q3, 'fleche_p', (-1, 10, 24.5), (2, 2, 2), PIERRE_SOMBRE)
    return m


COLORS = {'racine': 0, 'bassin': 1, 'corps': 2, 'tete': 3, 'aile_d': 4, 'bras_d': 5, 'queue1': 6}


def animations(m):
    M = ek.M
    L = 'linear'
    ARMS = ['bras_d', 'avant_bras_d', 'main_d', 'bras_g', 'avant_bras_g', 'main_g']
    LEGS = ['cuisse_d', 'jarret_d', 'pied_d', 'cuisse_g', 'jarret_g', 'pied_g']
    TAIL = ['queue1', 'queue2', 'queue3']
    ALL = ['bassin', 'corps', 'cou', 'tete', 'machoire', 'aile_d', 'aile_g'] + ARMS + LEGS + TAIL
    DOS = ('corps', 'cou', 'tete', 'bassin')

    def S(base, d):
        out = dict(base)
        out.update(d)
        return out

    def P(a, frames, channel='rotation', interp=None, bones=None):
        if channel == 'rotation':
            frames = [(f[0], {k: ((-v[0], v[1], v[2]) if k in DOS else v) for k, v in f[1].items()}) + tuple(f[2:]) for f in frames]
        return ek.key_poses(a, frames, channel, interp, bones)

    garde = {'corps': (6, 0, 0), 'cou': (-6, 0, 0), 'tete': (-4, 0, 0), 'queue1': (24, 0, 0), 'queue2': (14, 0, 0), 'queue3': (-10, 0, 0),
             'aile_d': (0, 0, 0), 'aile_g': (0, 0, 0)}

    def tail(a, length, amp=10, n=8, base=None):
        base = base or garde
        P(a, [(length * k / n, {b: (base.get(b, (0, 0, 0))[0], amp * (1 + i * 0.5) * math.sin(2 * math.pi * k / n - i * 0.9), 0)
                                for i, b in enumerate(TAIL)}, 'catmullrom') for k in range(n + 1)], bones=TAIL)

    # --- repos (2,4 s) : accroupi, respire lentement (la pierre craque), tourne la tete, les ailes fremissent
    a = m.anim('repos', 2.4, 'loop')
    inspire = M(garde, {'corps': (-3, 0, 0), 'aile_d': (0, 0, -4), 'aile_g': (0, 0, 4), 'machoire': (-4, 0, 0)})
    P(a, [(0, garde), (0.8, S(inspire, {'tete': (-8, 18, 6), 'cou': (-6, 8, 0)}), 'catmullrom'), (1.4, S(garde, {'tete': (-2, -16, -4), 'cou': (-6, -6, 0)}), 'catmullrom'),
          (2.4, garde, 'catmullrom')], bones=['corps', 'cou', 'tete', 'machoire', 'aile_d', 'aile_g'])
    tail(a, 2.4)

    # --- marche (1,2 s) : galop lourd de singe : pattes avant et arriere en diagonale, epaules qui roulent
    a = m.anim('marche', 1.2, 'loop')
    pas1 = S(garde, {'corps': (4, 6, 0), 'bras_d': (-26, 0, 0), 'avant_bras_d': (10, 0, 0), 'main_d': (16, 0, 0), 'bras_g': (24, 0, 0), 'avant_bras_g': (-6, 0, 0),
                     'main_g': (-18, 0, 0), 'cuisse_d': (18, 0, 0), 'jarret_d': (-10, 0, 0), 'cuisse_g': (-20, 0, 0), 'jarret_g': (14, 0, 0), 'pied_g': (6, 0, 0),
                     'tete': (-2, -6, 0)})
    pas2 = S(garde, {'corps': (4, -6, 0), 'bras_g': (-26, 0, 0), 'avant_bras_g': (10, 0, 0), 'main_g': (16, 0, 0), 'bras_d': (24, 0, 0), 'avant_bras_d': (-6, 0, 0),
                     'main_d': (-18, 0, 0), 'cuisse_g': (18, 0, 0), 'jarret_g': (-10, 0, 0), 'cuisse_d': (-20, 0, 0), 'jarret_d': (14, 0, 0), 'pied_d': (6, 0, 0),
                     'tete': (-2, 6, 0)})
    P(a, [(0, pas1), (0.6, pas2), (1.2, pas1)], bones=['corps', 'tete'] + ARMS + LEGS)
    P(a, [(0, {'bassin': (0, 0, 0)}), (0.3, {'bassin': (0, 1.2, 0)}), (0.6, {'bassin': (0, 0, 0)}), (0.9, {'bassin': (0, 1.2, 0)}), (1.2, {'bassin': (0, 0, 0)})],
      'position', bones=['bassin'])
    tail(a, 1.2, 14)

    # --- griffes (1,0 s, frappes 0,45 puis 0,65) : se dresse sur les pattes arriere, griffe droite haute puis lacere en
    #     diagonale ; revers de la gauche ; retombe a quatre pattes
    a = m.anim('griffes', 1.0, 'once')
    dresse = S(garde, {'bassin': (-26, 0, 0), 'corps': (-14, 10, 0), 'cou': (6, 0, 0), 'tete': (6, -8, 0), 'machoire': (-26, 0, 0),
                       'bras_d': (150, 0, 30), 'avant_bras_d': (40, 0, 0), 'main_d': (20, 0, 0), 'bras_g': (60, 0, -20), 'avant_bras_g': (50, 0, 0),
                       'cuisse_d': (-30, 0, 0), 'cuisse_g': (-30, 0, 0), 'jarret_d': (24, 0, 0), 'jarret_g': (24, 0, 0), 'aile_d': (0, 0, -30), 'aile_g': (0, 0, 30)})
    taille = S(dresse, {'corps': (10, -24, 0), 'bras_d': (30, 0, -30), 'avant_bras_d': (10, 0, 0), 'main_d': (-10, 0, 0), 'tete': (14, 10, 0)})
    revers = S(taille, {'corps': (14, 22, 0), 'bras_g': (110, 0, 40), 'avant_bras_g': (20, 0, 0), 'bras_d': (20, 0, 10), 'tete': (10, -10, 0)})
    revers2 = S(revers, {'bras_g': (20, 0, -30), 'corps': (18, -10, 0)})
    P(a, [(0, garde), (0.3, dresse), (0.45, taille, L), (0.55, revers), (0.65, revers2, L), (0.8, M(revers2, {'bassin': (14, 0, 0)})), (1.0, garde)], bones=ALL)
    P(a, [(0, {'bassin': (0, 0, 0)}), (0.3, {'bassin': (0, 4, 1)}), (0.65, {'bassin': (0, 3, -2)}), (1.0, {'bassin': (0, 0, 0)})], 'position', bones=['bassin'])

    # --- bond (1,5 s, reception 0,95) : se tasse (0,35), deploie les ailes et bondit (0,45 a 0,95 : en l'air, bras en
    #     avant, ailes grandes ouvertes qui battent une fois), retombe de tout son poids griffes dans la dalle, se redresse
    a = m.anim('bond', 1.5, 'once')
    tasse = S(garde, {'bassin': (10, 0, 0), 'corps': (20, 0, 0), 'tete': (-20, 0, 0), 'cuisse_d': (26, 0, 0), 'cuisse_g': (26, 0, 0), 'jarret_d': (-30, 0, 0),
                      'jarret_g': (-30, 0, 0), 'bras_d': (-10, 0, 10), 'bras_g': (-10, 0, -10), 'avant_bras_d': (30, 0, 0), 'avant_bras_g': (30, 0, 0),
                      'aile_d': (-10, 0, -40), 'aile_g': (-10, 0, 40), 'queue1': (40, 0, 0)})
    vol = S(garde, {'bassin': (-14, 0, 0), 'corps': (-6, 0, 0), 'tete': (-10, 0, 0), 'machoire': (-30, 0, 0), 'bras_d': (110, 0, 20), 'bras_g': (110, 0, -20),
                    'avant_bras_d': (10, 0, 0), 'avant_bras_g': (10, 0, 0), 'main_d': (-30, 0, 0), 'main_g': (-30, 0, 0), 'cuisse_d': (-50, 0, 0),
                    'cuisse_g': (-50, 0, 0), 'jarret_d': (50, 0, 0), 'jarret_g': (50, 0, 0), 'aile_d': (0, -10, -95), 'aile_g': (0, 10, 95),
                    'queue1': (-10, 0, 0), 'queue2': (-10, 0, 0)})
    bat = S(vol, {'aile_d': (0, 20, -40), 'aile_g': (0, -20, 40)})
    recoit = S(garde, {'bassin': (16, 0, 0), 'corps': (26, 0, 0), 'tete': (-24, 0, 0), 'machoire': (-36, 0, 0), 'bras_d': (60, 0, 26), 'bras_g': (60, 0, -26),
                       'avant_bras_d': (-20, 0, 0), 'avant_bras_g': (-20, 0, 0), 'main_d': (30, 0, 0), 'main_g': (30, 0, 0), 'cuisse_d': (30, 0, 0),
                       'cuisse_g': (30, 0, 0), 'jarret_d': (-36, 0, 0), 'jarret_g': (-36, 0, 0), 'aile_d': (0, 0, -70), 'aile_g': (0, 0, 70), 'queue1': (40, 0, 0)})
    P(a, [(0, garde), (0.35, tasse), (0.45, vol, L), (0.6, bat), (0.75, vol), (0.95, recoit, L), (1.05, M(recoit, {'corps': (6, 0, 0)})), (1.5, garde)], bones=ALL)
    P(a, [(0, {'bassin': (0, 0, 0)}), (0.35, {'bassin': (0, -2, 0)}), (0.45, {'bassin': (0, 1, 0)}), (0.95, {'bassin': (0, -1.5, 0)}, L), (1.05, {'bassin': (0, -2, 0)}),
          (1.5, {'bassin': (0, 0, 0)})], 'position', bones=['bassin'])

    # --- gargouille (1,6 s, jet 0,6 a 1,2) : se cabre, gonfle la gorge, ouvre grand la gueule et vomit l'eau croupie en
    #     balayant un peu de la tete ; le jet s'epuise, il crache les dernieres gouttes
    a = m.anim('gargouille', 1.6, 'once')
    gonfle = S(garde, {'bassin': (-10, 0, 0), 'corps': (-18, 0, 0), 'cou': (-14, 0, 0), 'tete': (-16, 0, 0), 'machoire': (-6, 0, 0),
                       'aile_d': (0, 0, -24), 'aile_g': (0, 0, 24), 'bras_d': (-8, 0, 6), 'bras_g': (-8, 0, -6)})
    crache = S(garde, {'bassin': (-4, 0, 0), 'corps': (4, 0, 0), 'cou': (10, 0, 0), 'tete': (8, 0, 0), 'machoire': (-40, 0, 0),
                       'aile_d': (0, 0, -40), 'aile_g': (0, 0, 40), 'bras_d': (6, 0, 10), 'bras_g': (6, 0, -10)})
    P(a, [(0, garde), (0.45, gonfle), (0.6, crache, L), (0.8, M(crache, {'tete': (0, 10, 0), 'cou': (0, 6, 0)})), (1.0, M(crache, {'tete': (0, -10, 0), 'cou': (0, -6, 0)})),
          (1.2, M(crache, {'machoire': (12, 0, 0)})), (1.3, M(crache, {'machoire': (24, 0, 0), 'tete': (4, 0, 0)})), (1.6, garde)], bones=ALL)
    P(a, [(0, {'corps': ek.SC(1)}), (0.45, {'corps': (1.04, 1.03, 1.04)}), (0.65, {'corps': ek.SC(1)}), (1.6, {'corps': ek.SC(1)})], 'scale', bones=['corps'])
    tail(a, 1.6, 6)

    # --- degats (0,45 s) : choc, recule, ailes qui claquent
    a = m.anim('degats', 0.45, 'once')
    choc = M(garde, {'corps': (-16, 8, 0), 'tete': (-14, -10, 0), 'machoire': (-20, 0, 0), 'aile_d': (0, 0, -20), 'aile_g': (0, 0, 20)})
    P(a, [(0, garde), (0.06, choc, L), (0.2, M(choc, {'corps': (8, -6, 0)})), (0.45, garde)], bones=ALL)

    # --- mort (2,4 s, figee) : se cabre, se fige, puis s'effondre sur le flanc ; une aile se brise et retombe, la tete heurte
    #     la dalle
    a = m.anim('mort', 2.4, 'hold')
    cabre = S(garde, {'bassin': (-20, 0, 0), 'corps': (-20, 0, 0), 'tete': (-30, 0, 0), 'machoire': (-40, 0, 0), 'aile_d': (0, 0, -70), 'aile_g': (0, 0, 70),
                      'bras_d': (60, 0, 30), 'bras_g': (60, 0, -30)})
    tas = S(garde, {'bassin': (0, 0, 80), 'corps': (10, 0, 6), 'tete': (20, 0, 10), 'machoire': (-20, 0, 0), 'aile_d': (0, 0, -100), 'aile_g': (30, 0, 20),
                    'bras_d': (40, 0, 40), 'bras_g': (20, 0, -20), 'cuisse_d': (40, 0, 0), 'queue1': (0, 30, 0)})
    P(a, [(0, garde), (0.5, cabre), (0.8, cabre), (1.3, tas, L), (1.42, M(tas, {'tete': (-8, 0, 0)})), (1.55, tas), (2.4, tas)], bones=ALL)
    P(a, [(0, {}), (0.5, {'bassin': (0, 2, 0)}), (0.8, {'bassin': (0, 2, 0)}), (1.3, {'bassin': (0, -6, 0)}, L), (1.42, {'bassin': (0, -5, 0)}), (1.55, {'bassin': (0, -6, 0)}),
          (2.4, {'bassin': (0, -6, 0)})], 'position', bones=['bassin'])
