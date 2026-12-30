# -*- coding: utf-8 -*-
"""Fossoyeur : goule a pelle de la Crypte Gobeline. Les gobelins lui laissent creuser leurs tombes ; il y mange ce qu'il
trouve. Grand, voute, la chair gris-vert pleine de terre, une chemise de lin en loques, un tablier de cuir, un vieux chapeau
de feutre cabosse ; une lanterne verdatre pend a sa ceinture et il traine une pelle rouillee plus haute que lui.

Attaques : pelletee (plante la pelle et jette une gerbe de terre et d'os au visage : aveugle et ralentit), coup de pelle
(abat le plat de la pelle a deux mains : la dalle sonne comme une cloche, on reste etourdi), terrier (s'enfonce dans le sol,
file sous la terre vers sa proie, un sillon trahit sa route, et jaillit dessous)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import C, CHAIR, CHAIR_SOMBRE, LIN, TABLIER, FEUTRE, MANCHE, ROUILLE, FER, OS, CUIR, FLAMME, DENT_M

KEY = 'fossoyeur'
TITLE = 'Fossoyeur'
CLS = 'Fossoyeur'
ENTITY_CLASS = 'FossoyeurEntity'
VISIBLE_BOX = (1.0, 2.1, 0)
VIEW_SCALE = 5.0
SHEET_SCALE = 3.2
GIF_SCALE = 3.2
NOMS = ('Fossoyeur', 'Gravedigger')
SONS = {
    'pas': (4, 'Des pieds nus traînent sur la pierre', 'Bare feet shuffle'),
    'racle': (2, 'La pelle racle la dalle', 'The shovel scrapes the floor'),
    'creuse': (3, 'La pelle s’enfonce dans la terre', 'The shovel digs in'),
    'jette': (1, 'Une pelletée de terre est jetée', 'A shovelful of dirt is flung'),
    'gong': (2, 'La pelle sonne sur la dalle', 'The shovel clangs on the floor'),
    'terrier': (1, 'Le Fossoyeur s’enfonce dans le sol', 'The Gravedigger burrows'),
    'sous_terre': (1, 'Quelque chose creuse sous vos pieds', 'Something digs beneath you'),
    'jaillit': (1, 'Le Fossoyeur jaillit du sol', 'The Gravedigger bursts out'),
    'rale': (2, 'Le Fossoyeur râle', 'The Gravedigger groans'),
    'cri': (2, 'Le Fossoyeur hurle', 'The Gravedigger howls'),
    'mort': (1, 'Le Fossoyeur s’effondre', 'The Gravedigger collapses'),
    'ambiance': (2, 'La lanterne grince, il renifle la terre', 'The lantern creaks, he sniffs the dirt'),
}
FRAPPES = {'pelletee': 0.6, 'frappe': 0.6, 'terrier': 1.7}

BRAS = ['bras_droit', 'avant_bras_droit', 'main_droit', 'bras_gauche', 'avant_bras_gauche', 'main_gauche']
JAMBES = ['cuisse_droite', 'jambe_droite', 'cuisse_gauche', 'jambe_gauche']
VISAGE = stamp(['kk.kk', 'xk.kx', '.....', '..K..', 'kkkkk'], C, glow='x', ay='t', dy=1)
DENTS = stamp(['o.oo.o', '......'], C, ay='t')


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 24, 0), 'racine')
    m.cube(co, 'bassin', (-5, 21, -3), (10, 6, 6), CUIR)
    m.cube(co, 'ceinture', (-5.5, 25, -3.5), (11, 2, 7), FER)
    ta = m.bone('tablier', (0, 26, -3.5), co)
    m.cube(ta, 'tablier_c', (-4.5, 12, -4.5), (9, 14, 1), TABLIER)
    la = m.bone('lanterne', (-5.5, 24, -1), co)
    m.cube(la, 'lanterne_anse', (-6, 21, -1.5), (1, 3, 1), FER)
    m.cube(la, 'lanterne_haut', (-8, 20, -3), (4, 1, 4), FER, share='lanterne_plaque')
    m.cube(la, 'lanterne_coeur', (-7.5, 16, -2.5), (3, 4, 3), FLAMME)
    m.cube(la, 'lanterne_bas', (-8, 15, -3), (4, 1, 4), FER, share='lanterne_plaque')
    for side, sx in (('droite', 1), ('gauche', -1)):
        cu = m.bone(f'cuisse_{side}', (3 * sx, 22, 0), co)
        m.cube(cu, f'cuisse_{side}_c', (3 * sx - 2, 12, -2), (4, 11, 4), CUIR, share='cuisse')
        ja = m.bone(f'jambe_{side}', (3 * sx, 13, 0), cu)
        m.cube(ja, f'jambe_{side}_c', (3 * sx - 1.5, 3, -1.5), (3, 10, 3), CHAIR_SOMBRE, share='jambe')
        m.cube(ja, f'jambe_{side}_pied', (3 * sx - 2, 0, -5), (4, 3, 7), CHAIR_SOMBRE, share='pied')
        for j, ox in enumerate((-1.5, 0.5)):
            m.cube(ja, f'jambe_{side}_griffe_{j}', (3 * sx + ox, 0, -7), (1, 1, 2), OS, share='griffe_pied')
    # buste voute, chemise en loques, bosse
    to = m.bone('torse', (0, 27, 0), co)
    m.cube(to, 'ventre', (-4.5, 26, -3), (9, 7, 6), CHAIR)
    m.cube(to, 'poitrine', (-6.5, 32, -4), (13, 9, 8), LIN)
    m.cube(to, 'bosse', (-5.5, 36, 0), (11, 6, 6), LIN)
    m.cube(to, 'col', (-3.5, 40, -3), (7, 2, 5), CHAIR)
    for k, (x, y, h) in enumerate(((-6, 30, 4), (2, 29, 5), (5.5, 31, 3))):
        m.cube(to, f'loque_{k}', (x, y - h + 2, -4.5), (2, h, 1), LIN, share=f'loque_{h}')
    # tete allongee, orbites vertes, machoire pendante, oreilles pointues, chapeau cabosse
    te = m.bone('tete', (0, 41, -2), to)
    m.cube(te, 'crane', (-3.5, 41, -9), (7, 8, 7), CHAIR, deco={'north': [VISAGE]})
    m.cube(te, 'nez', (-0.5, 44, -10), (1, 2, 1), CHAIR)
    for side, sx in (('droite', 1), ('gauche', -1)):
        m.cube(te, f'oreille_{side}', (3.5 * sx - (0 if sx > 0 else 1), 45, -5), (1, 3, 2), CHAIR, share='oreille')
    ma = m.bone('machoire', (0, 42, -6), te)
    m.cube(ma, 'machoire_c', (-3, 38, -9.5), (6, 3, 5), CHAIR, deco={'north': [DENTS]})
    ch = m.bone('chapeau', (0, 49, -5.5), te, rot=(0, 0, -8))
    m.cube(ch, 'chapeau_bord', (-7, 49, -12), (14, 1, 13), FEUTRE)
    m.cube(ch, 'chapeau_calotte', (-4, 50, -9), (8, 4, 7), FEUTRE)
    m.cube(ch, 'chapeau_creux', (-2, 54, -7), (4, 1, 3), FEUTRE)
    m.cube(ch, 'chapeau_ruban', (-4.5, 50, -9.5), (9, 1, 8), CUIR)
    # bras longs ; le droit tient la pelle, le gauche a de longues griffes
    for side, sx in (('droit', 1), ('gauche', -1)):
        b = m.bone(f'bras_{side}', (7.5 * sx, 39, -1), to)
        m.cube(b, f'bras_{side}_epaule', (7.5 * sx - 2, 36, -3), (4, 5, 4), LIN, share='epaule')
        m.cube(b, f'bras_{side}_haut', (7.5 * sx - 1.5, 29, -2.5), (3, 8, 3), CHAIR, share='bras_haut')
        ab = m.bone(f'avant_bras_{side}', (7.5 * sx, 30, -1), b)
        m.cube(ab, f'avant_bras_{side}_c', (7.5 * sx - 1.5, 19, -2.5), (3, 11, 3), CHAIR, share='avant_bras')
        mn = m.bone(f'main_{side}', (7.5 * sx, 20, -1), ab)
        m.cube(mn, f'main_{side}_paume', (7.5 * sx - 2, 16, -3), (4, 4, 4), CHAIR_SOMBRE, share='paume')
        if sx < 0:
            for j, oz in enumerate((-3, -1, 1)):
                m.cube(mn, f'main_{side}_griffe_{j}', (7.5 * sx - 0.5, 11, oz - 0.5), (1, 5, 1), OS, share='griffe_main')
    pe = m.bone('pelle', (7.5, 18, -1), 'main_droit')
    m.cube(pe, 'pelle_poignee', (5.5, 35, -2), (4, 2, 2), MANCHE)
    m.cube(pe, 'pelle_manche', (6.5, 9, -2), (2, 26, 2), MANCHE)
    m.cube(pe, 'pelle_douille', (6, 7, -2.5), (3, 3, 3), FER)
    m.cube(pe, 'pelle_fer', (4, -1, -2.5), (7, 9, 1), ROUILLE)
    m.cube(pe, 'pelle_pointe', (5.5, -2, -2.5), (4, 1, 1), ROUILLE)
    return m


COLORS = {'racine': 0, 'corps': 1, 'torse': 1, 'tete': 2, 'pelle': 3, 'chapeau': 4, 'lanterne': 5}


def animations(m):
    M, SC = ek.M, ek.SC
    L = 'linear'
    ALL = BRAS + JAMBES + ['corps', 'torse', 'tete', 'machoire', 'pelle', 'tablier', 'lanterne', 'chapeau']
    DOS = ('corps', 'torse', 'tete')

    def S(base, d):
        out = dict(base)
        out.update(d)
        return out

    def P(a, frames, channel='rotation', interp=None, bones=None):
        if channel == 'rotation':
            frames = [(f[0], {k: ((-v[0], v[1], v[2]) if k in DOS else v) for k, v in f[1].items()}) + tuple(f[2:]) for f in frames]
        return ek.key_poses(a, frames, channel, interp, bones)

    # garde : voute, la tete en avant, appuye sur sa pelle plantee devant lui
    garde = {'torse': (22, 0, 0), 'tete': (-14, 0, 0), 'machoire': (8, 0, 0), 'bras_droit': (24, 0, 4), 'avant_bras_droit': (20, 0, 0),
             'pelle': (-44, 0, 0), 'bras_gauche': (10, 0, -6), 'avant_bras_gauche': (14, 0, 0), 'cuisse_droite': (-8, 0, 0),
             'cuisse_gauche': (-8, 0, 0), 'jambe_droite': (12, 0, 0), 'jambe_gauche': (12, 0, 0), 'chapeau': (0, 0, -8)}

    # --- repos (3,2 s) : appuye sur la pelle, renifle l'air, la tete pivote, la lanterne se balance
    a = m.anim('repos', 3.2, 'loop')
    P(a, [(0, garde), (0.9, M(garde, {'tete': (-10, 14, 0), 'machoire': (6, 0, 0)})), (1.2, M(garde, {'tete': (-14, 18, 0)})),
          (1.35, M(garde, {'tete': (-10, 16, 0), 'machoire': (-6, 0, 0)})), (1.5, M(garde, {'tete': (-14, 18, 0)})),
          (2.3, M(garde, {'tete': (-4, -16, 6), 'torse': (4, 0, 0)})), (3.2, garde)], bones=ALL)
    ek.sway(a, ['lanterne', 'tablier'], 3.2, 6, axis=0)

    # --- marche (1,3 s) : il traine les pieds et la pelle derriere lui
    a = m.anim('marche', 1.3, 'loop')
    tire = S(garde, {'bras_droit': (-14, 0, 10), 'avant_bras_droit': (10, 0, 0), 'pelle': (-70, 0, 0)})
    fr = []
    for i in range(9):
        s, c = math.sin(2 * math.pi * i / 8), math.cos(2 * math.pi * i / 8)
        fr.append((1.3 * i / 8, S(tire, {'cuisse_droite': (-8 - 24 * s, 0, 0), 'jambe_droite': (12 + max(0, 26 * c) * (s > 0), 0, 0),
                                          'cuisse_gauche': (-8 + 24 * s, 0, 0), 'jambe_gauche': (12 + max(0, 26 * -c) * (s < 0), 0, 0),
                                          'bras_gauche': (10 + 20 * s, 0, -6), 'bras_droit': (-14 - 6 * s, 0, 10),
                                          'corps': (0, 0, 4 * s), 'torse': (24, 6 * s, 0), 'tete': (-16, -5 * s, 0),
                                          'lanterne': (-16 * s, 0, 0), 'tablier': (10 * abs(s), 0, 0)}), 'catmullrom'))
    P(a, fr, bones=ALL)
    P(a, [(1.3 * i / 8, {'corps': (0, -0.8 * abs(math.cos(2 * math.pi * i / 8)) + 0.3, 0)}, 'catmullrom') for i in range(9)], 'position', bones=['corps'])

    # --- pelletee (1,2 s, jet 0,6) : plante la pelle a ses pieds, la charge, et jette la terre en un grand arc vers l'avant
    a = m.anim('pelletee', 1.2, 'once')
    plante = S(garde, {'torse': (44, -14, 0), 'tete': (-20, 0, 0), 'bras_droit': (60, 0, -10), 'avant_bras_droit': (10, 0, 0), 'pelle': (-30, 0, 0),
                       'bras_gauche': (70, 0, 20), 'avant_bras_gauche': (20, 0, 0), 'cuisse_gauche': (-34, 0, 0), 'jambe_gauche': (30, 0, 0)})
    charge = S(plante, {'torse': (36, -24, 0), 'bras_droit': (40, 0, -6), 'pelle': (-10, 0, 0)})
    jette = S(garde, {'torse': (4, 22, 0), 'tete': (-20, 10, 0), 'machoire': (30, 0, 0), 'bras_droit': (150, 0, -14), 'avant_bras_droit': (-10, 0, 0),
                      'pelle': (20, 0, 0), 'bras_gauche': (60, 0, 26), 'cuisse_droite': (-30, 0, 0), 'jambe_droite': (24, 0, 0)})
    P(a, [(0, garde), (0.25, plante), (0.33, M(plante, {'torse': (4, 0, 0)})), (0.48, charge), (0.6, jette, L), (0.72, M(jette, {'bras_droit': (10, 0, 0)})),
          (1.2, garde)], bones=ALL)

    # --- frappe (1,3 s, frappe 0,6) : leve la pelle a deux mains tres haut, et l'abat a plat devant lui de tout son poids
    a = m.anim('frappe', 1.3, 'once')
    leve = S(garde, {'torse': (-8, 0, 0), 'tete': (-10, 0, 0), 'machoire': (24, 0, 0), 'bras_droit': (170, 0, -16), 'avant_bras_droit': (10, 0, 0), 'pelle': (0, 0, 0),
                     'bras_gauche': (165, 0, 26), 'avant_bras_gauche': (16, 0, 0), 'cuisse_droite': (-14, 0, 0), 'cuisse_gauche': (-14, 0, 0)})
    abat = S(garde, {'torse': (46, 0, 0), 'tete': (-30, 0, 0), 'machoire': (20, 0, 0), 'bras_droit': (80, 0, -14), 'avant_bras_droit': (0, 0, 0), 'pelle': (10, 0, 0),
                     'bras_gauche': (78, 0, 28), 'avant_bras_gauche': (6, 0, 0), 'cuisse_droite': (-36, 0, 0), 'jambe_droite': (36, 0, 0),
                     'cuisse_gauche': (6, 0, 0), 'jambe_gauche': (10, 0, 0), 'chapeau': (-12, 0, -8)})
    P(a, [(0, garde), (0.42, leve), (0.5, M(leve, {'torse': (-4, 0, 0)})), (0.6, abat, L), (0.68, M(abat, {'torse': (4, 0, 0), 'pelle': (4, 0, 0)})),
          (0.95, abat), (1.3, garde)], bones=ALL)
    P(a, [(0, {}), (0.6, {}), (0.62, {'corps': (0, -1.5, 0)}, L), (0.95, {'corps': (0, -1.5, 0)}), (1.3, {})], 'position', bones=['corps'])

    # --- terrier (2,4 s, jaillit 1,7) : creuse a grands coups en s'enfoncant, disparait, puis jaillit du sol pelle levee
    a = m.anim('terrier', 2.4, 'once')
    creuse_a = S(garde, {'torse': (50, 0, 0), 'tete': (-24, 0, 0), 'bras_droit': (70, 0, -10), 'bras_gauche': (70, 0, 22), 'pelle': (-10, 0, 0),
                         'avant_bras_droit': (10, 0, 0), 'avant_bras_gauche': (20, 0, 0), 'cuisse_droite': (-40, 0, 0), 'cuisse_gauche': (-40, 0, 0),
                         'jambe_droite': (50, 0, 0), 'jambe_gauche': (50, 0, 0)})
    creuse_b = S(creuse_a, {'bras_droit': (20, 0, -10), 'bras_gauche': (20, 0, 22), 'pelle': (-50, 0, 0), 'torse': (40, 0, 0)})
    sort = S(garde, {'torse': (-14, 0, 0), 'tete': (-24, 0, 0), 'machoire': (40, 0, 0), 'bras_droit': (175, 0, -20), 'avant_bras_droit': (0, 0, 0), 'pelle': (0, 0, 0),
                     'bras_gauche': (150, 0, 40), 'avant_bras_gauche': (0, 0, 0), 'cuisse_droite': (0, 0, 0), 'cuisse_gauche': (0, 0, 0),
                     'jambe_droite': (0, 0, 0), 'jambe_gauche': (0, 0, 0), 'tablier': (-30, 0, 0), 'lanterne': (-50, 0, 0)})
    P(a, [(0, garde), (0.2, creuse_a), (0.35, creuse_b), (0.5, creuse_a), (0.65, creuse_b), (0.8, creuse_a), (1.55, creuse_a), (1.7, sort, L),
          (1.85, M(sort, {'torse': (6, 0, 0)})), (2.4, garde)], bones=ALL)
    P(a, [(0, {}), (0.2, {'corps': (0, -6, 0)}), (0.5, {'corps': (0, -20, 0)}), (0.85, {'corps': (0, -48, 0)}, L), (1.55, {'corps': (0, -48, 0)}),
          (1.7, {'corps': (0, 6, 0)}, L), (1.85, {'corps': (0, 2, 0)}), (2.1, {})], 'position', bones=['corps'])

    # --- degats (0,45 s)
    a = m.anim('degats', 0.45, 'once')
    choc = M(garde, {'torse': (-14, 14, -6), 'tete': (-12, -16, 0), 'machoire': (20, 0, 0), 'bras_gauche': (-10, 0, -16), 'chapeau': (-14, 0, 6)})
    P(a, [(0, garde), (0.06, choc, L), (0.2, M(choc, {'torse': (4, -8, 6)})), (0.45, garde)], bones=ALL)

    # --- mort (2,2 s, figee) : lache la pelle, tombe a genoux puis s'abat face contre terre ; le chapeau roule
    a = m.anim('mort', 2.2, 'hold')
    genoux = S(garde, {'cuisse_droite': (-85, 0, 6), 'jambe_droite': (95, 0, 0), 'cuisse_gauche': (-85, 0, -6), 'jambe_gauche': (95, 0, 0),
                       'torse': (30, 0, 0), 'tete': (10, 0, 16), 'machoire': (36, 0, 0), 'bras_droit': (30, 0, 14), 'bras_gauche': (30, 0, -14),
                       'pelle': (-90, 0, 30), 'chapeau': (20, 0, -20)})
    face = S(genoux, {'torse': (80, 0, 0), 'tete': (20, 0, 30), 'bras_droit': (150, 0, 30), 'bras_gauche': (120, 0, -40), 'chapeau': (60, 0, -50)})
    P(a, [(0, garde), (0.2, M(garde, {'torse': (-12, 0, 0), 'tete': (-16, 0, 0), 'machoire': (20, 0, 0)})), (0.55, genoux),
          (0.65, M(genoux, {'torse': (6, 0, 0)})), (1.1, face, L), (1.2, M(face, {'torse': (-6, 0, 0)})), (1.3, face), (2.2, face)], bones=ALL)
    P(a, [(0, {}), (0.2, {}), (0.55, {'corps': (0, -11, 0)}, L), (1.1, {'corps': (0, -15, -6)}, L), (2.2, {'corps': (0, -15, -6)})], 'position', bones=['corps'])
