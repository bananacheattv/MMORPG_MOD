# -*- coding: utf-8 -*-
"""Filandre : araignee de mycelium de la Grotte Mycelienne. Une grande araignee tissee de mycelium lilas pale, duveteuse ;
l'abdomen enorme et bombe est parcouru de veines vertes qui luisent et porte trois petits champignons ; huit pattes fines et
longues aux articulations sombres, une grappe de huit yeux verts, deux crochets violets.

Attaques : morsure (se cabre sur ses pattes arriere puis plonge, crochets en avant : poison), toile (releve l'abdomen et
projette une boule de soie qui s'etale au sol en toile collante : ralentit fort), bond (se tasse et bondit sur sa cible :
reception qui fait vibrer des fils de mycelium tout autour)."""
import math

import entity_kit as ek
from style import (FIL, FIL_PATTE, ABDOMEN, CHITINE, TETE_ARAIGNEE, CROC, CHAPEAU_PETIT, PIED, BIOLUM, FILAMENT)

KEY = 'filandre'
TITLE = 'Filandre'
CLS = 'Filandre'
ENTITY_CLASS = 'FilandreEntity'
VISIBLE_BOX = (2.4, 1.3, 0)
VIEW_SCALE = 4.0
SHEET_SCALE = 2.6
GIF_SCALE = 2.6
NOMS = ('Filandre', 'Mycelweaver')
SONS = {
    'pas': (4, 'Des pattes grattent', 'Legs skitter'),
    'siffle': (3, 'La Filandre siffle', 'The Mycelweaver hisses'),
    'cabre': (1, 'La Filandre se cabre', 'The Mycelweaver rears'),
    'morsure': (2, 'Des crochets claquent', 'Fangs snap'),
    'touche': (1, 'Les crochets percent', 'Fangs pierce'),
    'file': (1, 'La Filandre file', 'The Mycelweaver spins'),
    'toile': (1, 'Une boule de soie part', 'A silk glob flies'),
    'colle': (2, 'La toile colle', 'The web sticks'),
    'bond': (1, 'La Filandre bondit', 'The Mycelweaver leaps'),
    'reception': (1, 'La Filandre retombe', 'The Mycelweaver lands'),
    'cri': (2, 'La Filandre crie', 'The Mycelweaver shrieks'),
    'mort': (1, 'La Filandre se recroqueville', 'The Mycelweaver curls up'),
    'ambiance': (2, 'La Filandre cliquette', 'The Mycelweaver clicks'),
}
FRAPPES = {'morsure': 0.45, 'toile': 0.7, 'bond': 0.85}

# (cote, indice) : decalage avant/arriere de la hanche, orientation au repos (lacet : > 0 = vers l'avant pour le cote droit)
LEGS = [(0, -9.5, 52), (1, -7.0, 22), (2, -4.5, -12), (3, -2.0, -42)]
LIFT, KNEE, FEMUR, TIBIA = 38, 12, 12, 17
HANCHES = [f'hanche_{s}{i}' for s in 'dg' for i in range(4)]
CUISSES = [f'cuisse_{s}{i}' for s in 'dg' for i in range(4)]
TIBIAS = [f'tibia_{s}{i}' for s in 'dg' for i in range(4)]


def sphere(m, bone, name, cx, cz, y, levels, mat):
    for k, (w, d, cut, h) in enumerate(levels):
        m.cube(bone, f'{name}_{k}a', (cx - w / 2, y, cz - (d - 2 * cut) / 2), (w, h, d - 2 * cut), mat)
        m.cube(bone, f'{name}_{k}b', (cx - (w - 2 * cut) / 2, y, cz - d / 2), (w - 2 * cut, h, d), mat)
        c2 = cut // 2
        if c2 >= 1:
            m.cube(bone, f'{name}_{k}c', (cx - (w - 2 * c2) / 2, y, cz - (d - 2 * c2) / 2), (w - 2 * c2, h, d - 2 * c2), mat)
        y += h
    return y


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 10, -3), 'racine')
    # cephalothorax
    sphere(m, co, 'thorax', 0, -5, 7, [(8, 10, 2, 1), (10, 11, 3, 4), (8, 9, 2, 1)], FIL)
    m.cube(co, 'thorax_dessous', (-3.5, 6, -9), (7, 1, 8), CHITINE)
    te = m.bone('tete', (0, 10, -10), co)
    m.cube(te, 'tete_c', (-3.5, 8, -14), (7, 5, 5), TETE_ARAIGNEE)
    m.cube(te, 'tete_haut', (-2.5, 13, -13), (5, 1, 4), FIL)
    for side, sx in (('d', 1), ('g', -1)):
        cr = m.bone(f'croc_{side}', (1.5 * sx, 9, -14), te)
        m.cube(cr, f'croc_{side}_base', (1.5 * sx - 1, 6, -15), (2, 3, 2), CHITINE, share='croc_base')
        m.cube(cr, f'croc_{side}_pointe', (1.5 * sx - 0.5 - 0.5 * sx, 4, -15.5), (1, 2, 1), CROC, share='croc_pointe')
        pa = m.bone(f'palpe_{side}', (3 * sx, 9, -13), te, rot=(20, 12 * sx, 0))
        m.cube(pa, f'palpe_{side}_c', (3 * sx - 0.5, 9, -19), (1, 1, 6), FIL_PATTE, share='palpe')
        m.cube(pa, f'palpe_{side}_bout', (3 * sx - 0.5, 8, -19), (1, 1, 1), CHITINE, share='palpe_bout')
    # abdomen bombe, veines luisantes, trois petits champignons, filieres
    ab = m.bone('abdomen', (0, 12, 1), co)
    y = sphere(m, ab, 'abdo', 0, 10, 6, [(8, 9, 2, 1), (12, 13, 3, 2), (14, 15, 4, 3), (15, 16, 4, 3), (13, 14, 3, 2), (10, 11, 3, 2), (6, 7, 1, 1)], ABDOMEN)
    for k, (x, z, h, w) in enumerate(((3, 8, 2, 4), (-3.5, 11, 3, 5), (1, 14, 1, 3))):
        top = 19 - abs(z - 10) // 3
        m.cube(ab, f'champi_{k}_pied', (x - 0.5, top, z - 0.5), (1, h, 1), PIED, share=f'ch_pied_{h}')
        m.cube(ab, f'champi_{k}', (x - w / 2, top + h, z - w / 2), (w, 1, w), CHAPEAU_PETIT, share=f'ch_cap_{w}')
    fi = m.bone('filiere', (0, 10, 18), ab)
    m.cube(fi, 'filiere_c', (-1.5, 9, 17), (3, 3, 2), CHITINE)
    m.cube(fi, 'filiere_lueur', (-1, 9.5, 19), (2, 2, 1), BIOLUM)
    # huit pattes : hanche (lacet), cuisse (levee), tibia (genou) ; geometrie le long de +x a droite, -x a gauche
    for side, sx in (('d', 1), ('g', -1)):
        for i, z, yaw in LEGS:
            px = 4.0 * sx
            h = m.bone(f'hanche_{side}{i}', (px, 9, z), co, rot=(0, yaw * sx, 0))
            c = m.bone(f'cuisse_{side}{i}', (px, 9, z), h, rot=(0, 0, LIFT * sx))
            x0 = px if sx > 0 else px - FEMUR
            m.cube(c, f'cuisse_{side}{i}_c', (x0, 8, z - 1), (FEMUR, 2, 2), FIL_PATTE, share='cuisse')
            kx = px + FEMUR * sx
            t = m.bone(f'tibia_{side}{i}', (kx, 9, z), c, rot=(0, 0, (KNEE - LIFT) * sx))
            # le tibia part du genou vers -y dans son repere (il redescend une fois tourne)
            m.cube(t, f'tibia_{side}{i}_a', (kx - 1, 9 - 8, z - 1), (2, 8, 2), FIL_PATTE, share='tibia_a')
            m.cube(t, f'tibia_{side}{i}_b', (kx - 0.5, 9 - TIBIA, z - 0.5), (1, TIBIA - 8, 1), FIL_PATTE, share='tibia_b')
            m.cube(t, f'tibia_{side}{i}_g', (kx - 1, 8, z - 1), (2, 2, 2), CHITINE, share='genou')
    return m


COLORS = {'racine': 0, 'corps': 1, 'tete': 2, 'abdomen': 3}


def animations(m):
    M, SC = ek.M, ek.SC
    L = 'linear'
    ALL = ['corps', 'tete', 'abdomen', 'filiere', 'croc_d', 'croc_g', 'palpe_d', 'palpe_g'] + HANCHES + CUISSES + TIBIAS

    def S(base, d):
        out = dict(base)
        out.update(d)
        return out

    def P(a, frames, channel='rotation', interp=None, bones=None):
        return ek.key_poses(a, frames, channel, interp, bones)

    def leg(side, i, swing=0.0, lift=0.0, knee=0.0):
        """Deltas d'une patte : swing (> 0 = vers l'avant), lift (> 0 = cuisse levee), knee (> 0 = genou plie)."""
        sx = 1 if side == 'd' else -1
        return {f'hanche_{side}{i}': (0, swing * sx, 0), f'cuisse_{side}{i}': (0, 0, lift * sx), f'tibia_{side}{i}': (0, 0, -knee * sx)}

    def legs(fn):
        out = {}
        for s in 'dg':
            for i in range(4):
                out.update(leg(s, i, *fn(s, i)))
        return out

    garde = {}

    # --- repos (2,4 s) : l'abdomen respire, les palpes tatent, une patte tapote
    a = m.anim('repos', 2.4, 'loop')
    P(a, [(0, garde), (0.6, M(garde, {'palpe_d': (10, 0, 0), 'palpe_g': (-6, 0, 0)})), (1.0, M(garde, leg('d', 0, 6, 14, 10))),
          (1.2, M(garde, leg('d', 0, 4, 2, 0))), (1.4, M(garde, leg('d', 0, 6, 14, 10))), (1.7, M(garde, {'palpe_g': (10, 0, 0), 'palpe_d': (-6, 0, 0)})),
          (2.4, garde)], bones=ALL)
    P(a, [(0, {'abdomen': SC(1)}), (1.2, {'abdomen': (1.04, 1.05, 1.03)}), (2.4, {'abdomen': SC(1)})], 'scale', bones=['abdomen'], interp='catmullrom')

    # --- marche (0,6 s) : quatre pattes alternees (L1 R2 L3 R4 / R1 L2 R3 L4)
    a = m.anim('marche', 0.6, 'loop')
    fr, po = [], []
    for k in range(9):
        ph = 2 * math.pi * k / 8

        def g(s, i, ph=ph):
            grp = (i % 2 == 0) == (s == 'g')
            q = ph + (0 if grp else math.pi)
            return (18 * math.sin(q), max(0.0, 22 * math.cos(q)), max(0.0, 14 * math.cos(q)))
        fr.append((0.6 * k / 8, S(legs(g), {'corps': (0, 0, 2 * math.sin(2 * ph)), 'abdomen': (3 * math.sin(2 * ph), 0, 0)}), 'catmullrom'))
        po.append((0.6 * k / 8, {'corps': (0, 0.4 * abs(math.sin(2 * ph)), 0)}, 'catmullrom'))
    P(a, fr, bones=ALL)
    P(a, po, 'position', bones=['corps'])

    # --- morsure (0,9 s, frappe 0,45) : se cabre (pattes avant levees, crochets ouverts), puis plonge et mord
    a = m.anim('morsure', 0.9, 'once')
    cabre = S(legs(lambda s, i: (14, 55, -10) if i == 0 else (6, 30, 0) if i == 1 else (0, -6, -8)),
              {'corps': (-24, 0, 0), 'tete': (-10, 0, 0), 'abdomen': (18, 0, 0), 'croc_d': (0, 0, 30), 'croc_g': (0, 0, -30), 'palpe_d': (-30, 0, 0), 'palpe_g': (-30, 0, 0)})
    plonge = S(legs(lambda s, i: (26, -6, 6) if i == 0 else (12, -4, 4) if i == 1 else (-10, 6, 8)),
               {'corps': (16, 0, 0), 'tete': (14, 0, 0), 'abdomen': (-12, 0, 0), 'croc_d': (0, 0, -16), 'croc_g': (0, 0, 16)})
    P(a, [(0, garde), (0.3, cabre), (0.45, plonge, L), (0.6, M(plonge, {'tete': (-6, 0, 0)})), (0.9, garde)], bones=ALL)
    P(a, [(0, {}), (0.3, {'corps': (0, 2.5, 2)}), (0.45, {'corps': (0, -1.5, -7)}, L), (0.6, {'corps': (0, -1, -6)}), (0.9, {})], 'position', bones=['corps'])

    # --- toile (1,3 s, jet 0,7) : se plante, releve l'abdomen au-dessus du dos (filieres vers l'avant) et projette la soie
    a = m.anim('toile', 1.3, 'once')
    plante = S(legs(lambda s, i: (-4, -12, -6) if i < 2 else (4, 4, 10)), {'corps': (12, 0, 0), 'tete': (-6, 0, 0)})
    leve = S(plante, {'abdomen': (-62, 0, 0), 'filiere': (-30, 0, 0)})
    jet = S(plante, {'abdomen': (-48, 0, 0), 'filiere': (-10, 0, 0), 'corps': (16, 0, 0)})
    P(a, [(0, garde), (0.3, plante), (0.6, leve), (0.7, jet, L), (0.85, M(jet, {'abdomen': (-6, 0, 0)})), (1.3, garde)], bones=ALL)
    P(a, [(0, {'abdomen': SC(1)}), (0.6, {'abdomen': (1.08, 1.12, 1.08)}), (0.7, {'abdomen': (0.94, 0.92, 0.94)}, L), (1.3, {'abdomen': SC(1)})], 'scale', bones=['abdomen'])
    P(a, [(0, {}), (0.3, {'corps': (0, -2, 0)}), (1.0, {'corps': (0, -2, 0)}), (1.3, {})], 'position', bones=['corps'])

    # --- bond (1,4 s, reception 0,85) : se tasse, detend tout d'un coup, pattes ramenees en vol, reception pattes ecartees
    a = m.anim('bond', 1.4, 'once')
    tasse = S(legs(lambda s, i: (0, -20, -22)), {'corps': (6, 0, 0), 'abdomen': (8, 0, 0)})
    detente = S(legs(lambda s, i: (-14 if i > 1 else 18, 12, 30)), {'corps': (-10, 0, 0), 'abdomen': (10, 0, 0), 'croc_d': (0, 0, 24), 'croc_g': (0, 0, -24)})
    vol = S(legs(lambda s, i: (8 if i < 2 else -8, 30, 40)), {'corps': (4, 0, 0), 'abdomen': (-6, 0, 0), 'croc_d': (0, 0, 30), 'croc_g': (0, 0, -30)})
    recep = S(legs(lambda s, i: (0, -24, -28)), {'corps': (8, 0, 0), 'abdomen': (14, 0, 0), 'croc_d': (0, 0, -10), 'croc_g': (0, 0, 10)})
    P(a, [(0, garde), (0.4, tasse), (0.5, detente, L), (0.7, vol), (0.85, recep, L), (1.0, M(recep, {'abdomen': (-8, 0, 0)})), (1.4, garde)], bones=ALL)
    P(a, [(0, {}), (0.4, {'corps': (0, -3, 1)}), (0.5, {'corps': (0, 1, 0)}, L), (0.85, {'corps': (0, -3.5, 0)}, L), (1.0, {'corps': (0, -1, 0)}), (1.4, {})],
      'position', bones=['corps'])

    # --- degats (0,4 s)
    a = m.anim('degats', 0.4, 'once')
    choc = S(legs(lambda s, i: (0, 14, 10)), {'corps': (-10, 0, 6), 'tete': (-8, 0, 0), 'abdomen': (8, 0, 0), 'palpe_d': (-30, 0, 0), 'palpe_g': (-30, 0, 0)})
    P(a, [(0, garde), (0.06, choc, L), (0.4, garde)], bones=ALL)

    # --- mort (2,0 s, figee) : convulse, s'affaisse et replie ses huit pattes sous elle
    a = m.anim('mort', 2.0, 'hold')
    fr = [(0, garde)]
    for k in range(5):
        fr.append((0.1 + 0.09 * k, S(legs(lambda s, i, k=k: (8 * (-1) ** (k + i), 20 + 10 * (k % 2), 20)), {'corps': (0, 0, 6 * (-1) ** k)}), L))
    replie = S(legs(lambda s, i: (-10 if i > 1 else 10, 62, 120)), {'corps': (6, 0, 4), 'tete': (14, 0, 0), 'abdomen': (10, 0, 0), 'croc_d': (0, 0, -16),
                                                                    'croc_g': (0, 0, 16), 'palpe_d': (40, 0, 0), 'palpe_g': (40, 0, 0)})
    fr += [(0.9, replie, L), (1.1, M(replie, legs(lambda s, i: (0, -6, -10)))), (1.4, replie), (2.0, replie)]
    P(a, fr, bones=ALL)
    P(a, [(0, {}), (0.6, {'corps': (0, -1, 0)}), (0.9, {'corps': (0, -6, 0)}, L), (2.0, {'corps': (0, -6, 0)})], 'position', bones=['corps'])
