# -*- coding: utf-8 -*-
"""Rivetier : automate arbaletrier de la Forge des Profondeurs. Il rivetait les portes des halls ; faute de portes, il
rivete les intrus. Maigre et haut sur pattes : heaume de bronze a une seule lentille rouge, torse en caisse a rouages,
bras droit transforme en grosse arbalete a rivets avec son arc d'acier, hotte de rivets dans le dos.

Attaques : rivet (un tir rapide et lourd), rafale (trois rivets en eventail), clouage (plante l'arbalete au sol : une
ligne de rivets jaillit sous la cible et la cloue)."""
import entity_kit as ek
from entity_kit import stamp
from style import P_FER, P_BRAISE, P_BRONZE, P_ACIER, FER, FER_RIVE, ACIER, BRONZE, CUIR

KEY = 'rivetier'
TITLE = 'Rivetier'
CLS = 'Rivetier'
ENTITY_CLASS = 'RivetierEntity'
VISIBLE_BOX = (1.4, 2.2, 0)
VIEW_SCALE = 3.8
SHEET_SCALE = 2.6
GIF_SCALE = 2.6
NOMS = ('Rivetier', 'Rivet Gunner')
SONS = {
    'pas': (4, 'Des pattes de métal claquent', 'Metal legs clank'),
    'cliquete': (2, 'Le Rivetier cliquette', 'The Rivet Gunner clicks'),
    'arme': (1, 'Une arbalète se tend', 'A crossbow winds up'),
    'tir': (2, 'Un rivet part', 'A rivet fires'),
    'touche': (2, 'Un rivet se plante', 'A rivet hits'),
    'plante': (1, 'L’arbalète se plante au sol', 'The crossbow strikes the floor'),
    'jaillit': (1, 'Des rivets jaillissent', 'Rivets burst out'),
    'cri': (2, 'Des rouages grincent', 'Gears grind'),
    'mort': (1, 'Le Rivetier se désassemble', 'The Rivet Gunner comes apart'),
    'ambiance': (2, 'Des rouages tournent', 'Gears turn'),
}
FRAPPES = {'rivet': 0.7, 'rafale': 0.75, 'clouage': 0.8}

C = {'K': P_FER[0], 'V': P_BRAISE[6], 'v': P_BRAISE[4], 'r': P_BRAISE[2], 'b': P_BRONZE[5], 'd': P_BRONZE[1], 'a': P_ACIER[4], 'A': P_ACIER[6]}
LENTILLE = stamp(['.bbbb.', 'bKrrKb', 'brvVrb', 'brVvrb', 'bKrrKb', '.dddd.'], C, glow='Vvr')
ROUAGE = stamp(['...bb...', '.b.bb.b.', '..bbbb..', 'bbbKKbbb', 'bbbKKbbb', '..bbbb..', '.b.bb.b.', '...bb...'], C)


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    ba = m.bone('bassin', (0, 15, 0), 'racine')
    m.cube(ba, 'pelvis', (-4, 13, -2), (8, 4, 5), FER_RIVE)
    for side, sx in (('d', 1), ('g', -1)):
        c = m.bone(f'cuisse_{side}', (4 * sx, 15, 0), ba)
        m.cube(c, f'femur_{side}', (4 * sx - 1, 8, -1), (2, 7, 2), ACIER, share='femur')
        m.cube(c, f'genou_{side}', (4 * sx - 1.5, 7, -2), (3, 3, 3), BRONZE, share='genou')
        t = m.bone(f'tibia_{side}', (4 * sx, 8, 0), c)
        m.cube(t, f'canon_{side}', (4 * sx - 1.5, 2, -1), (3, 6, 3), FER, share='canon')
        m.cube(t, f'pied_{side}', (4 * sx - 2, 0, -4), (4, 2, 6), FER_RIVE, share='pied')
    co = m.bone('corps', (0, 17, 0), ba)
    m.cube(co, 'colonne', (-1.5, 16, -1), (3, 4, 3), ACIER)
    m.cube(co, 'caisse', (-6, 20, -4), (12, 10, 8), FER_RIVE, deco={'north': [ROUAGE]})
    m.cube(co, 'col', (-4, 30, -3), (8, 2, 6), BRONZE)
    m.cube(co, 'hotte', (-4, 19, 4), (8, 11, 4), CUIR)
    for k, (x, z) in enumerate(((-3, 4.5), (-1, 6), (1.5, 5), (-0.5, 4.5))):
        m.cube(co, f'trait_{k}', (x, 29, z), (1, 5 - k % 2, 1), ACIER, share='trait' if k % 2 == 0 else None)
    te = m.bone('tete', (0, 32, 0), co)
    m.cube(te, 'heaume', (-4, 32, -4), (8, 7, 8), BRONZE, deco={'north': [LENTILLE]})
    m.cube(te, 'crete', (-1, 39, -4), (2, 3, 8), FER)
    m.cube(te, 'bavette', (-3, 30.5, -4.5), (6, 2, 2), FER)
    # bras droit = arbalete ; bras gauche = pince qui arme
    bd = m.bone('bras_d', (7.5, 28, 0), co)
    m.cube(bd, 'epaule_d', (6, 26, -2.5), (4, 4, 5), BRONZE)
    m.cube(bd, 'humerus_d', (7, 21, -1), (2, 6, 2), ACIER)
    ar = m.bone('avant_bras_d', (8, 21, 0), bd)
    m.cube(ar, 'fut', (6, 18, -10), (4, 4, 13), FER_RIVE)
    m.cube(ar, 'rail', (7, 22, -11), (2, 1, 13), ACIER)
    m.cube(ar, 'rivet_charge', (7.5, 23, -13), (1, 1, 7), ACIER)
    for side, sx in (('a', 1), ('b', -1)):
        br = m.bone(f'arc_{side}', (8 + 1.5 * sx, 21, -9), ar, rot=(0, -28 * sx, 0))
        m.cube(br, f'branche_{side}', (8 + 1.5 * sx if sx > 0 else 0.5, 20, -10), (6, 2, 2), BRONZE, share='branche')
    bg = m.bone('bras_g', (-7.5, 28, 0), co)
    m.cube(bg, 'epaule_g', (-10, 26, -2.5), (4, 4, 5), BRONZE, share=None)
    m.cube(bg, 'humerus_g', (-9, 20, -1), (2, 7, 2), ACIER)
    ag = m.bone('avant_bras_g', (-8, 20, 0), bg)
    m.cube(ag, 'radius_g', (-9.5, 13, -1.5), (3, 7, 3), FER)
    for k, z in enumerate((-2.5, 1)):
        m.cube(ag, f'doigt_{k}', (-9, 10, z), (2, 4, 1), ACIER, share='doigt')
    return m


COLORS = {'racine': 0, 'bassin': 1, 'corps': 2, 'tete': 3, 'bras_d': 4, 'avant_bras_d': 5, 'bras_g': 6}


def animations(m):
    M = ek.M
    L = 'linear'
    LEGS = ['cuisse_d', 'tibia_d', 'cuisse_g', 'tibia_g']
    ALL = ['bassin', 'corps', 'tete', 'bras_d', 'avant_bras_d', 'bras_g', 'avant_bras_g'] + LEGS
    DOS = ('corps', 'tete', 'bassin')

    def S(base, d):
        out = dict(base)
        out.update(d)
        return out

    def P(a, frames, channel='rotation', interp=None, bones=None):
        if channel == 'rotation':
            frames = [(f[0], {k: ((-v[0], v[1], v[2]) if k in DOS else v) for k, v in f[1].items()}) + tuple(f[2:]) for f in frames]
        return ek.key_poses(a, frames, channel, interp, bones)

    garde = {'corps': (4, 0, 0), 'bras_d': (10, 0, 6), 'avant_bras_d': (-6, 0, 0), 'bras_g': (6, 0, -8), 'avant_bras_g': (20, 0, 0),
             'cuisse_d': (-10, 0, 3), 'tibia_d': (18, 0, 0), 'cuisse_g': (-10, 0, -3), 'tibia_g': (18, 0, 0)}
    vise = S(garde, {'corps': (4, -18, 0), 'tete': (0, 18, 0), 'bras_d': (86, 0, -8), 'avant_bras_d': (-86, 0, 0), 'bras_g': (70, 0, 34),
                     'avant_bras_g': (24, 0, 0)})
    vise = S(vise, {'bras_d': (36, 0, 4), 'avant_bras_d': (-30, 0, 0)})

    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, garde), (0.7, M(garde, {'tete': (0, 28, 0)})), (1.1, M(garde, {'tete': (0, 28, 0)})), (1.6, garde), (2.3, M(garde, {'tete': (4, -26, 0)})),
          (2.6, M(garde, {'tete': (4, -26, 0)})), (3.0, garde)], 'rotation', 'catmullrom', bones=ALL)

    a = m.anim('marche', 1.0, 'loop')
    p1 = S(garde, {'cuisse_d': (30, 0, 3), 'tibia_d': (8, 0, 0), 'cuisse_g': (-40, 0, -3), 'tibia_g': (52, 0, 0), 'corps': (8, 6, 0), 'bras_g': (30, 0, -8)})
    p2 = S(garde, {'cuisse_g': (30, 0, -3), 'tibia_g': (8, 0, 0), 'cuisse_d': (-40, 0, 3), 'tibia_d': (52, 0, 0), 'corps': (8, -6, 0), 'bras_g': (-20, 0, -8)})
    P(a, [(0, p1), (0.5, p2), (1.0, p1)], bones=ALL)
    P(a, [(0, {'bassin': (0, 0, 0)}), (0.25, {'bassin': (0, 1.0, 0)}), (0.5, {'bassin': (0, 0, 0)}), (0.75, {'bassin': (0, 1.0, 0)}), (1.0, {'bassin': (0, 0, 0)})],
      'position', bones=['bassin'])

    a = m.anim('rivet', 1.3, 'once')
    recul = M(vise, {'corps': (-12, -6, 0), 'bras_d': (18, 0, 0), 'tete': (-4, 0, 0)})
    P(a, [(0, garde), (0.3, vise), (0.62, M(vise, {'bras_g': (-10, 0, 0)})), (0.7, vise), (0.77, recul, L), (1.0, vise), (1.3, garde)], bones=ALL)

    a = m.anim('rafale', 1.7, 'once')
    large = S(vise, {'cuisse_d': (-22, 0, 10), 'tibia_d': (34, 0, 0), 'cuisse_g': (-22, 0, -10), 'tibia_g': (34, 0, 0)})
    rec = M(large, {'corps': (-10, 0, 0), 'bras_d': (16, 0, 0)})
    P(a, [(0, garde), (0.45, large), (0.68, large), (0.75, M(rec, {'corps': (0, 12, 0)}), L), (0.86, large), (0.92, rec, L), (1.02, large),
          (1.08, M(rec, {'corps': (0, -12, 0)}), L), (1.3, large), (1.7, garde)], bones=ALL)

    a = m.anim('clouage', 1.6, 'once')
    leve = S(garde, {'corps': (-12, 0, 0), 'bras_d': (130, 0, 8), 'avant_bras_d': (-40, 0, 0), 'bras_g': (110, 0, 20), 'tete': (-6, 0, 0)})
    plante = S(garde, {'corps': (40, 0, 0), 'tete': (-22, 0, 0), 'bras_d': (46, 0, 0), 'avant_bras_d': (-96, 0, 0), 'bras_g': (60, 0, 20),
                       'cuisse_d': (-48, 0, 8), 'tibia_d': (80, 0, 0), 'cuisse_g': (-48, 0, -8), 'tibia_g': (80, 0, 0)})
    P(a, [(0, garde), (0.5, leve), (0.66, leve), (0.8, plante, L), (0.9, M(plante, {'corps': (4, 0, 0)})), (1.25, plante), (1.6, garde)], bones=ALL)
    P(a, [(0, {'bassin': (0, 0, 0)}), (0.5, {'bassin': (0, 1, 0)}), (0.8, {'bassin': (0, -4, 0)}, L), (1.25, {'bassin': (0, -4, 0)}), (1.6, {'bassin': (0, 0, 0)})],
      'position', bones=['bassin'])

    a = m.anim('degats', 0.5, 'once')
    P(a, [(0, garde), (0.07, M(garde, {'corps': (-18, 14, 6), 'tete': (-8, -30, 0), 'bras_g': (-16, 0, -10)}), L), (0.25, M(garde, {'corps': (8, -5, 0)})),
          (0.5, garde)], bones=ALL)

    a = m.anim('mort', 2.4, 'hold')
    genoux = S(garde, {'corps': (10, 0, 0), 'tete': (24, 30, 0), 'bras_d': (0, 0, 24), 'bras_g': (0, 0, -30), 'cuisse_d': (16, 0, 10),
                       'tibia_d': (-96, 0, 0), 'cuisse_g': (10, 0, -10), 'tibia_g': (-96, 0, 0)})
    tas = S(genoux, {'corps': (78, 20, 14), 'tete': (40, 60, 40), 'bras_d': (70, 0, 60), 'bras_g': (110, 0, -40), 'avant_bras_g': (-30, 0, 0)})
    P(a, [(0, garde), (0.45, genoux), (0.8, M(genoux, {'tete': (-30, -50, 0)})), (1.3, tas, L), (1.45, M(tas, {'corps': (-6, 0, 0)})), (1.6, tas), (2.4, tas)],
      bones=ALL)
    P(a, [(0, {'bassin': (0, 0, 0)}), (0.45, {'bassin': (0, -7, 0)}), (1.3, {'bassin': (0, -9, 0)}, L), (2.4, {'bassin': (0, -9, 0)})], 'position', bones=['bassin'])
