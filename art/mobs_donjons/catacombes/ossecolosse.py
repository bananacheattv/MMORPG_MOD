# -*- coding: utf-8 -*-
"""Ossecolosse : colosse d'os des Catacombes. Quand on vida les vieux cimetieres dans l'ossuaire, les os de mille morts
furent empiles sans nom ni priere ; une ame unique les a rassembles en un seul corps. Il marche voute sur ses poings
comme un grand singe : une cage thoracique ouverte ou brule l'ame (on la voit par les jours entre les cotes), les epaules
et le dos couverts d'un amas de cranes, des cotes qui saillent du dos comme des eperons, un crane enorme a la machoire
pendante et aux orbites bleues, deux femurs plantes en guise de cornes ; ses bras sont des os longs et ses poings des
grappes de cranes soudes.

Attaques : martelement (se dresse et abat les deux poings devant lui : la dalle eclate, onde d'os), eclats (arrache des
os de sa propre cage et les lance en eventail), ossuaire (rugit bras ouverts puis plaque les poings au sol : une cage de
cotes surgit sous la cible et l'emprisonne)."""
import entity_kit as ek
from entity_kit import stamp
from style import (P_OS, P_SPECTRE, CRANE, OS, OS_LONG, CAGE, VERTEBRE, TAS_CRANES, POING_CRANES, AME_COEUR)

KEY = 'ossecolosse'
TITLE = 'Ossecolosse'
CLS = 'Ossecolosse'
ENTITY_CLASS = 'OssecolosseEntity'
VISIBLE_BOX = (1.6, 2.3, 0)
VIEW_SCALE = 3.8
SHEET_SCALE = 2.6
GIF_SCALE = 2.6
NOMS = ('Ossecolosse', 'Bone Colossus')
SONS = {
    'pas': (4, 'Des os lourds frappent la dalle', 'Heavy bones pound the floor'),
    'gronde': (2, 'L’Ossecolosse gronde', 'The Bone Colossus rumbles'),
    'rugit': (1, 'L’Ossecolosse rugit', 'The Bone Colossus roars'),
    'frappe': (1, 'Les poings de cranes s’abattent', 'Skull fists slam down'),
    'onde': (1, 'Une onde d’os jaillit', 'A wave of bones bursts'),
    'arrache': (1, 'Des os craquent et s’arrachent', 'Bones crack and tear loose'),
    'lance': (1, 'Des os volent', 'Bones fly'),
    'touche': (2, 'Un os frappe', 'A bone strikes'),
    'cage': (1, 'Une cage de côtes surgit', 'A rib cage bursts out'),
    'cri': (2, 'Des os s’entrechoquent', 'Bones clatter'),
    'mort': (1, 'L’Ossecolosse s’effondre en un tas d’os', 'The Bone Colossus collapses into bones'),
    'ambiance': (2, 'Des os cliquettent', 'Bones rattle'),
}
FRAPPES = {'martelement': 0.85, 'eclats': 0.7, 'ossuaire': 1.1}

C = {'o': P_OS[5], 'K': P_OS[0], 'V': P_SPECTRE[6], 'v': P_SPECTRE[4], 'd': P_OS[2], 'O': P_OS[6]}
FACE = stamp(['.ooooooo.', 'ooooooooo', 'oKKKoKKKo', 'oKVvoKVvo', 'oKKKoKKKo', 'ooooKoooo', 'oooKdKooo', 'ddddddddd'], C, glow='Vv')
DENTS = stamp(['OdOdOdOd', 'dooooood', 'dddddddd'], C)


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    ba = m.bone('bassin', (0, 16, 0), 'racine')
    m.cube(ba, 'pelvis', (-6, 14, -4), (12, 5, 8), OS)
    # jambes courtes et massives : femurs, tibias, pieds d'os
    for side, sx in (('d', 1), ('g', -1)):
        c = m.bone(f'cuisse_{side}', (4.5 * sx, 16, 0), ba)
        m.cube(c, f'femur_{side}', (4.5 * sx - 2, 7, -2), (4, 9, 4), OS_LONG, share='femur')
        t = m.bone(f'tibia_{side}', (4.5 * sx, 7, 0), c)
        m.cube(t, f'tibia_{side}_c', (4.5 * sx - 2, 2, -2), (4, 5, 4), OS_LONG, share='tibia')
        m.cube(t, f'pied_{side}', (4.5 * sx - 2.5, 0, -4.5), (5, 2, 7), OS, share='pied')
    # corps : cage thoracique ouverte sur l'ame, colonne, amas de cranes sur les epaules et le dos, eperons de cotes
    co = m.bone('corps', (0, 18, 0), ba)
    m.cube(co, 'cage', (-8, 18, -6), (16, 14, 12), CAGE)
    m.cube(co, 'coeur', (-5, 20, -3), (10, 9, 6), AME_COEUR)
    m.cube(co, 'colonne', (-1.5, 17, 6), (3, 16, 2), VERTEBRE)
    m.cube(co, 'epaules', (-11, 29, -5), (22, 9, 11), TAS_CRANES)
    m.cube(co, 'bosse', (-6, 36, -2), (12, 4, 8), TAS_CRANES)
    for k, (x, y, z, rz) in enumerate(((-5, 34, 5, 25), (0, 38, 4, 0), (5, 34, 5, -25))):
        m.cube(co, f'eperon_{k}', (x - 0.5, y, z), (1, 7, 1), OS_LONG, share='eperon', rot=(-40, 0, rz), origin=(x, y, z + 0.5))
    # tete : crane enorme, machoire pendante, deux femurs en cornes
    te = m.bone('tete', (0, 32, -6), co)
    m.cube(te, 'crane', (-4.5, 30, -14), (9, 8, 8), CRANE, deco={'north': [FACE]})
    mc = m.bone('machoire', (0, 31, -7), te)
    m.cube(mc, 'machoire_c', (-4, 28, -14), (8, 3, 7), OS, deco={'north': [DENTS]})
    for side, sx in (('d', 1), ('g', -1)):
        cn = m.bone(f'corne_{side}', (4 * sx, 37, -10), te, rot=(-20, 0, -55 * sx))
        m.cube(cn, f'corne_{side}_c', (4 * sx - 1.5, 36, -11.5), (3, 7, 3), OS_LONG, share='corne')
        cb = m.bone(f'corne_bout_{side}', (4 * sx, 43, -10), cn, rot=(-25, 0, 25 * sx))
        m.cube(cb, f'corne_bout_{side}_c', (4 * sx - 1, 42.5, -11), (2, 6, 2), OS_LONG, share='corne_bout')
    # bras : os longs, poings de cranes soudes
    for side, sx in (('d', 1), ('g', -1)):
        b = m.bone(f'bras_{side}', (11 * sx, 34, -1), co)
        m.cube(b, f'humerus_{side}', (11 * sx - 2.5, 23, -3.5), (5, 11, 5), OS_LONG, share='humerus')
        m.cube(b, f'coude_{side}', (11 * sx - 3, 21, -4), (6, 4, 6), CRANE, share='coude')
        ab = m.bone(f'avant_bras_{side}', (11 * sx, 23, -1), b)
        m.cube(ab, f'radius_{side}', (11 * sx - 2, 13, -3), (4, 10, 4), OS_LONG, share='radius')
        pg = m.bone(f'poing_{side}', (11 * sx, 13, -1), ab)
        m.cube(pg, f'poing_{side}_c', (11 * sx - 4, 6, -5), (8, 7, 8), POING_CRANES, share='poing')
    return m


COLORS = {'racine': 0, 'bassin': 1, 'corps': 2, 'tete': 3, 'bras_d': 4, 'poing_d': 5, 'machoire': 6}


def animations(m):
    M = ek.M
    L = 'linear'
    ARMS = ['bras_d', 'avant_bras_d', 'poing_d', 'bras_g', 'avant_bras_g', 'poing_g']
    LEGS = ['cuisse_d', 'tibia_d', 'cuisse_g', 'tibia_g']
    ALL = ['bassin', 'corps', 'tete', 'machoire'] + ARMS + LEGS
    DOS = ('corps', 'tete', 'bassin')

    def S(base, d):
        out = dict(base)
        out.update(d)
        return out

    def P(a, frames, channel='rotation', interp=None, bones=None):
        if channel == 'rotation':
            frames = [(f[0], {k: ((-v[0], v[1], v[2]) if k in DOS else v) for k, v in f[1].items()}) + tuple(f[2:]) for f in frames]
        return ek.key_poses(a, frames, channel, interp, bones)

    LEAN = 28
    garde = {'corps': (LEAN, 0, 0), 'tete': (-22, 0, 0), 'machoire': (-6, 0, 0), 'bras_d': (LEAN + 14, 0, 8), 'avant_bras_d': (-6, 0, 0),
             'poing_d': (-10, 0, 0), 'bras_g': (LEAN + 14, 0, -8), 'avant_bras_g': (-6, 0, 0), 'poing_g': (-10, 0, 0),
             'cuisse_d': (-12, 0, 4), 'tibia_d': (12, 0, 0), 'cuisse_g': (-12, 0, -4), 'tibia_g': (12, 0, 0)}

    # --- repos (3,0 s) : il respire (la cage se souleve), tete qui dodeline, machoire qui bat, l'ame pulse
    a = m.anim('repos', 3.0, 'loop')
    up = M(garde, {'corps': (-4, 0, 0), 'tete': (4, 6, 0), 'machoire': (-6, 0, 0), 'bras_d': (-4, 0, 0), 'bras_g': (-4, 0, 0)})
    up2 = M(garde, {'corps': (-4, 0, 0), 'tete': (4, -6, 0), 'machoire': (-4, 0, 0), 'bras_d': (-4, 0, 0), 'bras_g': (-4, 0, 0)})
    P(a, [(0, garde), (0.75, up), (1.5, garde), (2.25, up2), (3.0, garde)], 'rotation', 'catmullrom', bones=ALL)
    P(a, [(0, {'bassin': (0, 0, 0)}), (0.75, {'bassin': (0, 0.6, 0)}), (1.5, {'bassin': (0, 0, 0)}), (2.25, {'bassin': (0, 0.6, 0)}), (3.0, {'bassin': (0, 0, 0)})],
      'position', 'catmullrom', bones=['bassin'])

    # --- marche (1,6 s) : avance sur ses poings comme un grand singe, epaules qui roulent
    a = m.anim('marche', 1.6, 'loop')
    p1 = S(garde, {'bras_d': (LEAN + 40, 0, 8), 'avant_bras_d': (-10, 0, 0), 'bras_g': (LEAN - 10, 0, -8), 'avant_bras_g': (10, 0, 0),
                   'cuisse_d': (10, 0, 4), 'tibia_d': (6, 0, 0), 'cuisse_g': (-30, 0, -4), 'tibia_g': (24, 0, 0), 'corps': (LEAN, 8, -4), 'tete': (-22, -6, 0)})
    p2 = S(garde, {'bras_g': (LEAN + 40, 0, -8), 'avant_bras_g': (-10, 0, 0), 'bras_d': (LEAN - 10, 0, 8), 'avant_bras_d': (10, 0, 0),
                   'cuisse_g': (10, 0, -4), 'tibia_g': (6, 0, 0), 'cuisse_d': (-30, 0, 4), 'tibia_d': (24, 0, 0), 'corps': (LEAN, -8, 4), 'tete': (-22, 6, 0)})
    P(a, [(0, p1), (0.8, p2), (1.6, p1)], bones=ALL)
    P(a, [(0, {'bassin': (0, 0, 0)}), (0.4, {'bassin': (0, 1.0, 0)}), (0.8, {'bassin': (0, 0, 0)}), (1.2, {'bassin': (0, 1.0, 0)}), (1.6, {'bassin': (0, 0, 0)})],
      'position', bones=['bassin'])

    # --- martelement (1,6 s, frappe 0,85) : se dresse, les deux poings au-dessus de la tete, et les abat devant lui
    a = m.anim('martelement', 1.6, 'once')
    dresse = S(garde, {'corps': (-14, 0, 0), 'tete': (-10, 0, 0), 'machoire': (-26, 0, 0), 'bras_d': (175, 0, -14), 'avant_bras_d': (30, 0, 0),
                       'bras_g': (175, 0, 14), 'avant_bras_g': (30, 0, 0), 'poing_d': (20, 0, 0), 'poing_g': (20, 0, 0),
                       'cuisse_d': (-6, 0, 6), 'tibia_d': (4, 0, 0), 'cuisse_g': (-6, 0, -6), 'tibia_g': (4, 0, 0)})
    abat = S(garde, {'corps': (52, 0, 0), 'tete': (-34, 0, 0), 'machoire': (-14, 0, 0), 'bras_d': (84, 0, -6), 'avant_bras_d': (0, 0, 0),
                     'bras_g': (84, 0, 6), 'avant_bras_g': (0, 0, 0), 'poing_d': (-20, 0, 0), 'poing_g': (-20, 0, 0),
                     'cuisse_d': (-30, 0, 6), 'tibia_d': (30, 0, 0), 'cuisse_g': (-30, 0, -6), 'tibia_g': (30, 0, 0)})
    P(a, [(0, garde), (0.55, dresse), (0.68, M(dresse, {'corps': (-4, 0, 0)})), (0.85, abat, L), (1.0, M(abat, {'corps': (4, 0, 0)})), (1.25, abat), (1.6, garde)],
      bones=ALL)
    P(a, [(0, {'bassin': (0, 0, 0)}), (0.55, {'bassin': (0, 3, 0)}), (0.85, {'bassin': (0, -3, 0)}, L), (1.25, {'bassin': (0, -3, 0)}), (1.6, {'bassin': (0, 0, 0)})],
      'position', bones=['bassin'])

    # --- eclats (1,4 s, lancer 0,7) : plonge la main droite dans sa cage, arrache une poignee d'os et la jette en eventail
    a = m.anim('eclats', 1.4, 'once')
    fouille = S(garde, {'corps': (18, -20, 0), 'tete': (-6, 16, 0), 'bras_d': (20, 0, -40), 'avant_bras_d': (100, -30, 0), 'poing_d': (20, 0, 0),
                        'bras_g': (LEAN + 20, 0, -14)})
    arme = S(garde, {'corps': (8, -34, 0), 'tete': (-18, 26, 0), 'bras_d': (150, 0, 50), 'avant_bras_d': (40, 0, 0), 'poing_d': (10, 0, 0),
                     'bras_g': (LEAN + 30, 0, -14), 'machoire': (-20, 0, 0)})
    jete = S(garde, {'corps': (40, 26, 0), 'tete': (-30, -14, 0), 'bras_d': (80, 0, -20), 'avant_bras_d': (-10, 0, 0), 'poing_d': (-20, 0, 0),
                     'bras_g': (LEAN, 0, -14), 'machoire': (-30, 0, 0)})
    P(a, [(0, garde), (0.25, fouille), (0.38, M(fouille, {'avant_bras_d': (10, 0, 0)})), (0.55, arme), (0.7, jete, L), (0.95, M(jete, {'corps': (-4, 0, 0)})),
          (1.4, garde)], bones=ALL)

    # --- ossuaire (1,8 s, cage 1,1) : se cabre bras ouverts et rugit, puis plaque les deux poings au sol
    a = m.anim('ossuaire', 1.8, 'once')
    rugit = S(garde, {'corps': (-18, 0, 0), 'tete': (-16, 0, 0), 'machoire': (-42, 0, 0), 'bras_d': (70, 0, 70), 'avant_bras_d': (20, 0, 0),
                      'bras_g': (70, 0, -70), 'avant_bras_g': (20, 0, 0), 'poing_d': (0, 0, 0), 'poing_g': (0, 0, 0),
                      'cuisse_d': (-4, 0, 8), 'tibia_d': (4, 0, 0), 'cuisse_g': (-4, 0, -8), 'tibia_g': (4, 0, 0)})
    plaque = S(garde, {'corps': (62, 0, 0), 'tete': (-40, 0, 0), 'machoire': (-30, 0, 0), 'bras_d': (70, 0, 24), 'avant_bras_d': (-4, 0, 0),
                       'bras_g': (70, 0, -24), 'avant_bras_g': (-4, 0, 0), 'poing_d': (-30, 0, 0), 'poing_g': (-30, 0, 0),
                       'cuisse_d': (-40, 0, 8), 'tibia_d': (40, 0, 0), 'cuisse_g': (-40, 0, -8), 'tibia_g': (40, 0, 0)})
    P(a, [(0, garde), (0.5, rugit), (0.6, M(rugit, {'tete': (0, 8, 0)})), (0.75, M(rugit, {'tete': (0, -8, 0)})), (0.9, rugit), (1.1, plaque, L),
          (1.2, M(plaque, {'corps': (4, 0, 0)})), (1.5, plaque), (1.8, garde)], bones=ALL)
    P(a, [(0, {'bassin': (0, 0, 0)}), (0.5, {'bassin': (0, 2, 0)}), (1.1, {'bassin': (0, -4, 0)}, L), (1.5, {'bassin': (0, -4, 0)}), (1.8, {'bassin': (0, 0, 0)})],
      'position', bones=['bassin'])

    # --- degats (0,5 s)
    a = m.anim('degats', 0.5, 'once')
    choc = M(garde, {'corps': (-14, 6, 0), 'tete': (-12, -10, 0), 'machoire': (-14, 0, 0), 'bras_d': (-16, 0, 10), 'bras_g': (-10, 0, -10)})
    P(a, [(0, garde), (0.07, choc, L), (0.22, M(choc, {'corps': (8, -4, 0)})), (0.5, garde)], bones=ALL)

    # --- mort (2,6 s, figee) : la lueur vacille, il tombe a genoux, s'abat en avant et se disloque
    a = m.anim('mort', 2.6, 'hold')
    genoux = S(garde, {'corps': (20, 0, 0), 'tete': (0, 0, 0), 'machoire': (-30, 0, 0), 'bras_d': (30, 0, 20), 'bras_g': (30, 0, -20),
                       'cuisse_d': (10, 0, 8), 'tibia_d': (-95, 0, 0), 'cuisse_g': (6, 0, -8), 'tibia_g': (-95, 0, 0)})
    effondre = S(genoux, {'corps': (85, 0, 10), 'tete': (30, 30, 20), 'machoire': (-40, 0, 0), 'bras_d': (150, 20, 60), 'avant_bras_d': (30, 0, 0),
                          'bras_g': (120, -30, -70), 'avant_bras_g': (-20, 0, 0)})
    P(a, [(0, garde), (0.5, genoux), (0.9, M(genoux, {'tete': (-20, 0, 0)})), (1.4, effondre, L), (1.5, M(effondre, {'corps': (-6, 0, 0)})), (1.62, effondre),
          (2.6, effondre)], bones=ALL)
    P(a, [(0, {'bassin': (0, 0, 0)}), (0.5, {'bassin': (0, -5, 0)}), (1.4, {'bassin': (0, -7, -2)}, L), (2.6, {'bassin': (0, -7, -2)})], 'position', bones=['bassin'])
    P(a, [(0, {'tete': ek.SC(1)}), (1.4, {'tete': ek.SC(1)}), (1.5, {'tete': (1.05, 0.95, 1.05)}), (2.6, {'tete': ek.SC(1)})], 'scale', bones=['tete'])
