# -*- coding: utf-8 -*-
"""Drusier : araignee des geodes de la Mine d'Amethyste. Elle pond dans les geodes creuses, et a force d'y vivre son
abdomen en est devenu une : une boule de roche fendue en deux valves qui s'ouvrent comme une coquille sur une druse
d'amethyste lumineuse. Huit pattes de roche aux articulations de cristal, huit yeux violets, crochets de quartz.

Elle se bat de loin : ouvre sa geode et tire une salve d'eclats en eventail, crache une toile de fils de cristal qui
englue le sol, et bondit en arriere quand on la serre (des cristaux jaillissent la ou elle etait). De pres, elle mord."""
import math

import entity_kit as ek
from style import (AME, QUARTZ, ROCHE_SOMBRE, ROCHE_FENDUE, COQUE, COQUE_BORD, GEODE, TETE_ARAIGNEE, PATTE_ROCHE, PATTE_BOUT, LISERE,
                   glow_tip)

KEY = 'drusier'
TITLE = 'Drusier'
CLS = 'Drusier'
ENTITY_CLASS = 'DrusierEntity'
VISIBLE_BOX = (1.4, 0.9, 0)
VIEW_SCALE = 5.0
SHEET_SCALE = 3.6
GIF_SCALE = 3.6
NOMS = ('Drusier', 'Druseweaver')
SONS = {
    'pas': (4, 'Des pattes de pierre trottinent', 'Stone legs patter'),
    'morsure': (2, 'Le Drusier mord', 'Druseweaver bites'),
    'ouvre': (1, 'La géode du Drusier s\'ouvre', 'Druseweaver\'s geode opens'),
    'tir': (3, 'Des éclats de cristal fusent', 'Crystal shards fly'),
    'impact': (3, 'Un éclat se brise', 'A shard shatters'),
    'crache': (1, 'Le Drusier crache sa toile', 'Druseweaver spits silk'),
    'toile': (2, 'Une toile de cristal se tend', 'A crystal web spreads'),
    'bond': (2, 'Le Drusier bondit', 'Druseweaver leaps'),
    'cri': (2, 'Le Drusier siffle', 'Druseweaver hisses'),
    'mort': (1, 'Le Drusier se recroqueville', 'Druseweaver curls up'),
    'ambiance': (2, 'Le Drusier cliquette', 'Druseweaver clicks'),
}
FRAPPES = {'morsure': 0.38, 'salve': 0.62, 'toile': 0.7, 'bond': 0.3}

# pattes d'avant en arriere : position z de la hanche, ouverture (degres vers l'avant)
HANCHES = [(-8, 38), (-4, 12), (0, -12), (4, -36)]
FEMURS = [f'patte_{k + 1}_{s}' for k in range(4) for s in ('droite', 'gauche')]
TIBIAS = [f'tibia_{k + 1}_{s}' for k in range(4) for s in ('droite', 'gauche')]
CRISTAUX = []


def crystal(m, name, parent, x, y, z, h, w, rx=0, rz=0):
    b = m.bone(name, (x, y, z), parent, rot=(rx, 0, rz))
    m.cube(b, f'{name}_c', (x - w / 2, y, z - w / 2), (w, h, w), AME, deco={'up': [glow_tip]}, share=f'cr_{h}_{w}')
    CRISTAUX.append(name)
    return b


def build():
    CRISTAUX.clear()
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 12, 0), 'racine')
    # cephalothorax de roche sombre, plaque fendue, tete basse aux huit yeux, crochets de quartz, palpes
    m.cube(co, 'thorax', (-7, 8, -10), (14, 7, 14), ROCHE_SOMBRE)
    m.cube(co, 'thorax_plaque', (-6, 15, -9), (12, 2, 11), ROCHE_FENDUE)
    m.cube(co, 'thorax_lueur', (-1, 15.5, -9.5), (2, 2, 11), LISERE)
    te = m.bone('tete', (0, 12, -10), co)
    m.cube(te, 'tete_bloc', (-6, 8, -15), (12, 7, 5), TETE_ARAIGNEE)
    m.cube(te, 'tete_front', (-5, 14, -14), (10, 2, 4), ROCHE_FENDUE)
    for side, sx in (('droit', 1), ('gauche', -1)):
        cr = m.bone(f'croc_{side}', (sx * 3, 10, -15), te)
        m.cube(cr, f'croc_{side}_base', (sx * 3 - 1.5, 6, -17), (3, 5, 3), ROCHE_SOMBRE, share='croc_base')
        m.cube(cr, f'croc_{side}_pointe', (sx * 3 - 1, 3, -16.5), (2, 3, 2), ek.Mat(QUARTZ.pal, level=0.75, noise=0.15, grad=0.3),
               deco={'down': [glow_tip]}, share='croc_pointe')
        pa = m.bone(f'palpe_{side}', (sx * 5.5, 10, -14), te, rot=(0, -sx * 20, 0))
        m.cube(pa, f'palpe_{side}_tige', (sx * 5.5 - 1, 9, -20), (2, 2, 6), PATTE_ROCHE, share='palpe')
        m.cube(pa, f'palpe_{side}_bout', (sx * 5.5 - 1, 6, -21), (2, 4, 2), ROCHE_SOMBRE, share='palpe_bout')
    # abdomen : une geode. Coque basse, deux valves qui s'ouvrent sur la druse, filieres de quartz a l'arriere
    ab = m.bone('abdomen', (0, 14, 3), co, rot=(-14, 0, 0))
    m.cube(ab, 'abdomen_pedicelle', (-3, 11, 2), (6, 5, 4), ROCHE_SOMBRE)
    m.cube(ab, 'abdomen_coeur', (-9, 9, 6), (18, 8, 18), COQUE)
    m.cube(ab, 'abdomen_ventre', (-7, 7, 8), (14, 2, 14), COQUE)
    m.cube(ab, 'abdomen_avant', (-7, 10, 4), (14, 7, 2), COQUE)
    m.cube(ab, 'abdomen_arriere', (-7, 10, 24), (14, 7, 2), COQUE)
    for side, sx in (('droite', 1), ('gauche', -1)):
        va = m.bone(f'valve_{side}', (sx * 9, 17, 15), ab)
        m.cube(va, f'valve_{side}_coque', (1 if sx > 0 else -9, 17, 6.5), (8, 4, 17), COQUE, share='valve', mirror=sx < 0)
        m.cube(va, f'valve_{side}_dome', (1 if sx > 0 else -7, 21, 8.5), (6, 2, 13), COQUE, share='valve_dome', mirror=sx < 0)
        m.cube(va, f'valve_{side}_crete', (1 if sx > 0 else -4, 23, 11), (3, 1, 8), COQUE, share='valve_crete', mirror=sx < 0)
        m.cube(va, f'valve_{side}_bord', (1 if sx > 0 else -2, 17, 7), (1, 6, 16), COQUE_BORD, share='valve_bord')
        crystal(m, f'cristal_valve_{side}_0', va, sx * 6, 22, 10, 4, 2, -20, -sx * 40)
        crystal(m, f'cristal_valve_{side}_1', va, sx * 5, 22, 19, 3, 2, 24, -sx * 30)
    dr = m.bone('druse', (0, 18, 15), ab)
    m.cube(dr, 'druse_lit', (-8, 17, 7.5), (16, 1, 15), GEODE)
    for args in (('cristal_druse_0', 0, 18, 15, 5, 2, 0, 0), ('cristal_druse_1', -4, 18, 11, 4, 2, -10, 18), ('cristal_druse_2', 4, 18, 12, 4, 2, -8, -16),
                 ('cristal_druse_3', -4, 18, 19, 3, 2, 12, 14), ('cristal_druse_4', 4, 18, 19, 4, 2, 14, -12), ('cristal_druse_5', 0, 18, 10, 3, 2, -18, 0),
                 ('cristal_druse_6', 0, 18, 20, 3, 2, 20, 0)):
        n, x, y, z, h, w, rx, rz = args
        crystal(m, n, dr, x, y, z, h, w, rx, rz)
    m.cube(ab, 'filiere', (-2, 10, 26), (4, 3, 2), ek.Mat(QUARTZ.pal, level=0.6, noise=0.15, grad=0.3))
    # huit pattes : femur qui monte (genou de cristal), tibia qui plonge vers le sol, griffe de quartz
    for k, (z, spread) in enumerate(HANCHES):
        for side, sx in (('droite', 1), ('gauche', -1)):
            fe = m.bone(f'patte_{k + 1}_{side}', (sx * 7, 13, z), co, rot=(0, sx * spread, sx * 40))
            x0 = sx * 7
            m.cube(fe, f'patte_{k + 1}_{side}_femur', (x0 if sx > 0 else x0 - 12, 11.5, z - 1.5), (12, 3, 3), PATTE_ROCHE, share='femur', mirror=sx < 0)
            kx = x0 + sx * 12
            m.cube(fe, f'patte_{k + 1}_{side}_genou', (kx - 1.5, 11.5, z - 1.5), (3, 3, 3), AME, deco={'*': [glow_tip]}, share='genou')
            ti = m.bone(f'tibia_{k + 1}_{side}', (kx, 13, z), fe, rot=(0, 0, -sx * 112))
            m.cube(ti, f'tibia_{k + 1}_{side}_os', (kx if sx > 0 else kx - 21, 12, z - 1), (21, 2, 2), PATTE_ROCHE, share='tibia', mirror=sx < 0)
            m.cube(ti, f'tibia_{k + 1}_{side}_griffe', (kx + 21 if sx > 0 else kx - 23, 12.5, z - 0.5), (2, 1, 1), PATTE_BOUT, share='griffe')
    return m


COLORS = {'racine': 0, 'corps': 1, 'tete': 2, 'abdomen': 3, 'druse': 5, 'patte_1_droite': 4}


# ------------------------------------------------------------------------------------------------ animations

PAIRS_A = [('patte_1_droite', 1), ('patte_2_gauche', -1), ('patte_3_droite', 1), ('patte_4_gauche', -1)]
PAIRS_B = [('patte_1_gauche', -1), ('patte_2_droite', 1), ('patte_3_gauche', -1), ('patte_4_droite', 1)]


def gait(phase, swing=16.0, lift=14.0):
    """Marche alternee en tetrapode : quatre pattes au sol pendant que les quatre autres avancent."""
    d = {}
    for group, off in ((PAIRS_A, 0.0), (PAIRS_B, 0.5)):
        for b, sx in group:
            p = 2 * math.pi * (phase + off)
            d[b] = (0, sx * swing * math.sin(p), sx * lift * max(0.0, math.cos(p)))
    return d


def legs_up(f=1.0, front=(1, 2)):
    """Pattes de devant levees (menace)."""
    d = {}
    for k in front:
        for side, sx in (('droite', 1), ('gauche', -1)):
            d[f'patte_{k}_{side}'] = (0, sx * 14 * f, sx * 38 * f)
            d[f'tibia_{k}_{side}'] = (0, 0, sx * 30 * f)
    return d


def open_geode(f=1.0):
    return {'valve_droite': (0, 0, -62 * f), 'valve_gauche': (0, 0, 62 * f)}


def curl_legs(f=1.0):
    d = {}
    for k in range(4):
        for side, sx in (('droite', 1), ('gauche', -1)):
            d[f'patte_{k + 1}_{side}'] = (0, 0, sx * 20 * f)
            d[f'tibia_{k + 1}_{side}'] = (0, 0, -sx * 50 * f)
    return d


def animations(m):
    M, SC = ek.M, ek.SC
    L = 'linear'
    BODY = ['corps', 'tete', 'abdomen', 'croc_droit', 'croc_gauche', 'palpe_droit', 'palpe_gauche', 'valve_droite', 'valve_gauche'] + FEMURS + TIBIAS

    def P(a, frames, channel='rotation', interp=None, bones=None):
        return ek.key_poses(a, frames, channel, interp, bones)

    def pos(a, frames):
        P(a, frames, 'position', bones=['corps'])

    # --- repos (3,2 s) : tapie, l'abdomen palpite, les palpes tatent, la geode s'entrouvre et luit puis se referme
    a = m.anim('repos', 3.2, 'loop')
    P(a, [(0, {}), (0.8, {'palpe_droit': (14, 8, 0), 'palpe_gauche': (-6, -4, 0), 'abdomen': (-4, 0, 0)}),
          (1.6, M(open_geode(0.12), {'abdomen': (-8, 0, 0), 'palpe_droit': (-4, 0, 0), 'palpe_gauche': (12, 6, 0), 'patte_1_droite': (0, 0, 10)})),
          (2.4, {'tete': (0, 8, 0), 'abdomen': (-3, 0, 0)}), (3.2, {})], bones=BODY)
    pos(a, [(0, {'corps': (0, 0, 0)}), (1.6, {'corps': (0, 0.6, 0)}), (3.2, {'corps': (0, 0, 0)})])
    ek.sway(a, CRISTAUX, 3.2, 1.0, axis=2, phase_step=0.15)

    # --- marche (0,7 s) : tetrapode alterne, le corps rebondit a peine, l'abdomen se balance
    a = m.anim('marche', 0.7, 'loop')
    P(a, [(0.7 * i / 8, M(gait(i / 8), {'abdomen': (0, 4 * math.sin(2 * math.pi * i / 8), 0), 'tete': (0, -3 * math.sin(2 * math.pi * i / 8), 0)}),
           'catmullrom') for i in range(9)], bones=BODY)
    pos(a, [(0.7 * i / 8, {'corps': (0, 0.6 * abs(math.sin(2 * math.pi * i / 8)), 0)}, 'catmullrom') for i in range(9)])

    # --- morsure (0,8 s, frappe 0,38) : leve les pattes avant, se cabre, plonge crochets en avant
    a = m.anim('morsure', 0.8, 'once')
    cabre = M(legs_up(1.0), {'corps': (16, 0, 0), 'tete': (14, 0, 0), 'abdomen': (-10, 0, 0), 'croc_droit': (0, -28, 0), 'croc_gauche': (0, 28, 0),
                             'palpe_droit': (30, 0, 0), 'palpe_gauche': (30, 0, 0)})
    plonge = {'corps': (-14, 0, 0), 'tete': (-18, 0, 0), 'abdomen': (10, 0, 0), 'croc_droit': (-30, 16, 0), 'croc_gauche': (-30, -16, 0),
              'palpe_droit': (-20, 0, 0), 'palpe_gauche': (-20, 0, 0)}
    P(a, [(0, {}), (0.28, cabre), (0.38, plonge, L), (0.52, M(plonge, {'tete': (6, 0, 0)})), (0.8, {})], bones=BODY)
    pos(a, [(0, {'corps': (0, 0, 0)}), (0.28, {'corps': (0, 3, 3)}), (0.38, {'corps': (0, -1.5, -6)}, L), (0.52, {'corps': (0, -1, -5)}),
            (0.8, {'corps': (0, 0, 0)})])

    # --- salve (1,3 s, tir 0,62) : redresse l'abdomen vers la cible par-dessus son dos, ouvre la geode (les cristaux
    #     grandissent et luisent), tire, encaisse le recul, referme
    a = m.anim('salve', 1.3, 'once')
    vise = M(open_geode(1.0), {'abdomen': (-58, 0, 0), 'corps': (-8, 0, 0), 'tete': (10, 0, 0), 'patte_4_droite': (0, 0, -14), 'patte_4_gauche': (0, 0, 14),
                                'patte_1_droite': (0, 0, 10), 'patte_1_gauche': (0, 0, -10)})
    recul = M(vise, {'abdomen': (14, 0, 0), 'corps': (6, 0, 0)})
    P(a, [(0, {}), (0.2, M(open_geode(0.3), {'abdomen': (-20, 0, 0)})), (0.5, vise), (0.58, M(vise, {'abdomen': (-6, 0, 0)})), (0.62, recul, L),
          (0.8, vise), (1.05, M(open_geode(0.4), {'abdomen': (-24, 0, 0)})), (1.3, {})], bones=BODY)
    pos(a, [(0, {'corps': (0, 0, 0)}), (0.5, {'corps': (0, 1.5, 1)}), (0.62, {'corps': (0, 0.5, 3)}, L), (0.9, {'corps': (0, 1, 1)}), (1.3, {'corps': (0, 0, 0)})])
    P(a, [(0, {'druse': SC(1)}), (0.45, {'druse': SC(1.35)}), (0.62, {'druse': SC(1.5)}, L), (0.7, {'druse': SC(1.2)}), (1.3, {'druse': SC(1)})], 'scale',
      bones=['druse'])

    # --- toile (1,4 s, crachat 0,7) : se tasse, leve l'abdomen haut et en arriere, puis le fouette par-dessus sa tete :
    #     les filieres lancent une boule de fils de cristal
    a = m.anim('toile', 1.4, 'once')
    arme = M(legs_up(0.6, (1,)), {'abdomen': (34, 0, 0), 'corps': (10, 0, 0), 'tete': (-6, 0, 0), 'patte_4_droite': (0, 0, -12), 'patte_4_gauche': (0, 0, 12)})
    fouet = {'abdomen': (-70, 0, 0), 'corps': (-12, 0, 0), 'tete': (8, 0, 0), 'patte_1_droite': (0, 0, -8), 'patte_1_gauche': (0, 0, 8)}
    P(a, [(0, {}), (0.45, arme), (0.6, M(arme, {'abdomen': (8, 0, 0)})), (0.7, fouet, L), (0.85, M(fouet, {'abdomen': (16, 0, 0)})), (1.4, {})], bones=BODY)
    pos(a, [(0, {'corps': (0, 0, 0)}), (0.45, {'corps': (0, -2, 1)}), (0.7, {'corps': (0, 1.5, -2)}, L), (1.4, {'corps': (0, 0, 0)})])

    # --- bond (1,0 s, saut 0,3) : se ramasse, bondit en arriere (les pattes s'etendent en l'air), se recoit et glisse
    a = m.anim('bond', 1.0, 'once')
    ramasse = M(curl_legs(0.5), {'corps': (-6, 0, 0), 'abdomen': (8, 0, 0)})
    vol = {}
    for k in range(4):
        for side, sx in (('droite', 1), ('gauche', -1)):
            vol[f'patte_{k + 1}_{side}'] = (0, 0, -sx * 18)
            vol[f'tibia_{k + 1}_{side}'] = (0, 0, sx * 24)
    vol.update({'corps': (12, 0, 0), 'abdomen': (-14, 0, 0), 'tete': (8, 0, 0)})
    recoit = M(curl_legs(0.45), {'corps': (-8, 0, 0), 'abdomen': (10, 0, 0)})
    P(a, [(0, {}), (0.22, ramasse), (0.3, vol, L), (0.62, vol), (0.72, recoit, L), (1.0, {})], bones=BODY)
    pos(a, [(0, {'corps': (0, 0, 0)}), (0.22, {'corps': (0, -3, 0)}), (0.3, {'corps': (0, 4, 0)}, L), (0.46, {'corps': (0, 12, 0)}), (0.62, {'corps': (0, 4, 0)}),
            (0.72, {'corps': (0, -3, 0)}, L), (1.0, {'corps': (0, 0, 0)})])

    # --- degats (0,45 s) : sursaute, l'abdomen se referme et tressaille
    a = m.anim('degats', 0.45, 'once')
    choc = M(curl_legs(0.3), {'corps': (-10, 8, 0), 'abdomen': (12, -10, 0), 'tete': (-10, 0, 0), 'croc_droit': (0, -20, 0), 'croc_gauche': (0, 20, 0)})
    P(a, [(0, {}), (0.07, choc, L), (0.2, M(choc, {'corps': (4, -12, 0)})), (0.45, {})], bones=BODY)
    pos(a, [(0, {'corps': (0, 0, 0)}), (0.07, {'corps': (0, 1, 2)}, L), (0.45, {'corps': (0, 0, 0)})])

    # --- mort (2,0 s, figee) : se cabre, tombe sur le dos, les pattes se replient en tremblant (l'araignee morte),
    #     la geode s'entrouvre et s'eteint
    a = m.anim('mort', 2.0, 'hold')
    dos = M(curl_legs(1.0), open_geode(0.25), {'corps': (0, 0, 180)})
    twitch = [(0.9 + 0.12 * k, M(dos, curl_legs(0.15 if k % 2 else -0.1))) for k in range(5)]
    P(a, [(0, {}), (0.3, M(legs_up(1.0, (1, 2, 3)), {'corps': (20, 0, 0)})), (0.7, M(curl_legs(0.6), {'corps': (10, 0, 120)}))] + twitch + [(2.0, dos)],
      bones=BODY)
    pos(a, [(0, {'corps': (0, 0, 0)}), (0.3, {'corps': (0, 2, 0)}), (0.7, {'corps': (0, 10, 0)}), (0.85, {'corps': (0, 12, 0)}), (2.0, {'corps': (0, 12, 0)})])
    P(a, [(0, {c: SC(1) for c in CRISTAUX}), (1.0, {c: SC(1) for c in CRISTAUX}), (2.0, {c: SC(0.6) for c in CRISTAUX})], 'scale', bones=CRISTAUX)
