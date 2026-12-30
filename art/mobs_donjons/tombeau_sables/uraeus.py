# -*- coding: utf-8 -*-
"""Uraeus : cobra royal du Tombeau des Sables, l'oeil brulant qui garde le front du roi. Grand cobra dresse sur ses
anneaux : ecailles de lapis serties d'or, ventre de plaques d'or et de cornaline, capuchon cloisonne (lapis, faience,
cornaline) qu'il deploie, tete d'or aux yeux de cornaline qui brulent ; crochets d'ivoire, langue fourchue.

Attaques : morsure (se rejette en arriere, puis se detend et mord ; empoisonne), crachat solaire (deploie le capuchon et
crache trois globes de feu d'or qui embrasent le sol), regard (capuchon grand ouvert, il se balance : des anneaux
hypnotiques d'or et de lapis partent devant lui ; ralentit et aveugle)."""
import math

import entity_kit as ek
from style import ECAILLES, PLAQUES, CAPUCHON, TETE_CO, CROC, LANGUE

KEY = 'uraeus'
TITLE = 'Uraeus'
CLS = 'Uraeus'
ENTITY_CLASS = 'UraeusEntity'
VISIBLE_BOX = (1.2, 1.8, 0)
VIEW_SCALE = 4.0
SHEET_SCALE = 3.0
GIF_SCALE = 3.0
NOMS = ('Uraeus', 'Uraeus')
SONS = {
    'pas': (4, 'Des anneaux glissent', 'Coils slither'),
    'siffle': (2, 'L\'Uraeus siffle', 'The Uraeus hisses'),
    'morsure': (2, 'L\'Uraeus mord', 'The Uraeus bites'),
    'crache': (1, 'L\'Uraeus crache le feu', 'The Uraeus spits fire'),
    'embrase': (2, 'Le sol s\'embrase', 'The ground bursts into flame'),
    'capuchon': (1, 'Le capuchon se deploie', 'The hood flares'),
    'regard': (1, 'Un regard hypnotique', 'A hypnotic gaze'),
    'cri': (2, 'L\'Uraeus se tord', 'The Uraeus writhes'),
    'mort': (1, 'L\'Uraeus s\'effondre', 'The Uraeus collapses'),
    'ambiance': (2, 'Un sifflement', 'A faint hiss'),
}
FRAPPES = {'morsure': 0.55, 'crachat': 0.75, 'regard': 0.7}

QUEUE = [f'queue{i}' for i in range(1, 6)]
COU = ['cou1', 'cou2', 'cou3']


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 3, 2), 'racine')
    m.cube(co, 'anneau', (-3.5, 0, -1), (7, 6, 7), ECAILLES)
    m.cube(co, 'anneau_ventre', (-3, 0, -1.5), (6, 4, 1), PLAQUES)
    # queue : anneaux qui s'enroulent au sol derriere lui (chaine d'os, de plus en plus fins)
    par, z = co, 6
    for i, (w, h, l) in enumerate(((6, 5, 7), (5, 4, 7), (4, 4, 6), (3, 3, 6), (2, 2, 5))):
        q = m.bone(f'queue{i + 1}', (0, 2.5, z), par)
        m.cube(q, f'queue{i + 1}_c', (-w / 2, 0 + (5 - h) / 2 * 0.6, z), (w, h, l), ECAILLES)
        par, z = q, z + l
    # cou dresse : trois segments, plaques ventrales d'or sur l'avant
    c1 = m.bone('cou1', (0, 5, 0), co)
    m.cube(c1, 'cou1_c', (-2.5, 5, -2.5), (5, 7, 5), ECAILLES)
    m.cube(c1, 'cou1_v', (-2, 5, -3), (4, 7, 1), PLAQUES)
    c2 = m.bone('cou2', (0, 12, 0), c1)
    m.cube(c2, 'cou2_c', (-2, 12, -2), (4, 7, 4), ECAILLES)
    m.cube(c2, 'cou2_v', (-1.5, 12, -2.5), (3, 7, 1), PLAQUES)
    c3 = m.bone('cou3', (0, 19, 0), c2)
    m.cube(c3, 'cou3_c', (-2, 19, -2), (4, 6, 4), ECAILLES)
    m.cube(c3, 'cou3_v', (-1.5, 19, -2.5), (3, 6, 1), PLAQUES)
    # capuchon : deux grandes ailes cloisonnees de part et d'autre du cou (repliees au repos, deployees en attaque)
    for side, sx in (('d', 1), ('g', -1)):
        h = m.bone(f'capuchon_{side}', (2 * sx, 15, 0), c2)
        m.cube(h, f'capuchon_{side}_c', (2 * sx if sx > 0 else -6.5, 11, -0.5), (5, 13, 1), CAPUCHON, share='capuchon')
        m.cube(h, f'capuchon_{side}_bord', (6.5 * sx if sx > 0 else -7.5, 14, -0.5), (1, 7, 1), PLAQUES, share='capuchon_bord')
        m.cube(h, f'capuchon_{side}_haut', (2 * sx if sx > 0 else -5, 24, -0.5), (3, 2, 1), CAPUCHON, share='capuchon_haut')
        m.cube(h, f'capuchon_{side}_bas', (2 * sx if sx > 0 else -4, 9, -0.5), (2, 2, 1), CAPUCHON, share='capuchon_bas')
    # tete d'or horizontale, machoire, crochets, langue
    te = m.bone('tete', (0, 25, -1), c3)
    m.cube(te, 'crane', (-2.5, 24, -7), (5, 3, 7), TETE_CO)
    m.cube(te, 'museau', (-2, 24, -9), (4, 2, 2), TETE_CO)
    ma = m.bone('machoire', (0, 24, -2), te)
    m.cube(ma, 'machoire_c', (-2, 23, -8.5), (4, 1, 7), PLAQUES)
    for k, sx in enumerate((1, -1)):
        m.cube(te, f'croc_{k}', (sx * 1.2 - 0.5, 22.5, -8.5), (1, 2, 1), CROC, share='croc')
    la = m.bone('langue', (0, 23.5, -8.5), ma)
    m.cube(la, 'langue_c', (-0.5, 23.5, -12), (1, 0, 4), LANGUE)
    return m


COLORS = {'racine': 0, 'corps': 1, 'cou1': 2, 'cou2': 2, 'cou3': 2, 'tete': 3, 'machoire': 4, 'langue': 5, 'capuchon_d': 4, 'capuchon_g': 4}


def animations(m):
    L = 'linear'
    ALL = QUEUE + COU + ['corps', 'tete', 'machoire', 'langue', 'capuchon_d', 'capuchon_g']

    def S(base, d):
        out = dict(base)
        out.update(d)
        return out

    P = ek.key_poses
    # anneaux enroules (chaque segment tourne en y pour boucler derriere lui), cou dresse, tete a l'horizontale,
    # capuchon a demi replie
    coil = {'queue1': (0, 40, 0), 'queue2': (0, 55, 0), 'queue3': (0, 60, 0), 'queue4': (0, 65, 0), 'queue5': (0, 70, 0)}
    garde = S(coil, {'cou1': (-8, 0, 0), 'cou2': (4, 0, 0), 'cou3': (6, 0, 0), 'tete': (0, 0, 0),
                     'capuchon_d': (0, -45, 0), 'capuchon_g': (0, 45, 0), 'langue': (0, 0, 0)})
    ouvert = {'capuchon_d': (0, -5, -8), 'capuchon_g': (0, 5, 8)}

    # --- repos (2,4 s) : se balance lentement, la langue sort par saccades
    a = m.anim('repos', 2.4, 'loop')
    fr = []
    for i in range(9):
        u = i / 8
        s, c = math.sin(2 * math.pi * u), math.cos(2 * math.pi * u)
        fr.append((2.4 * u, S(garde, {'cou1': (-8 + 2 * c, 0, 4 * s), 'cou2': (4, 0, -3 * s), 'cou3': (6 - 2 * c, 0, -2 * s), 'tete': (0, 0, 2 * s)}), 'catmullrom'))
    P(a, fr, bones=ALL)
    P(a, [(0, {'langue': (0, 0, 0)}), (0.9, {'langue': (0, 0, 0)}), (1.0, {'langue': (0, 0, 0)}), (1.1, {'langue': (0, 0, 0)})], 'position', bones=['langue'])
    P(a, [(0, {'langue': (0, 0, 0)}), (0.9, {'langue': (0, 0, 0)}), (0.95, {'langue': (0, 0, 3)}), (1.05, {'langue': (0, 0, 0)}), (1.12, {'langue': (0, 0, 3)}),
          (1.2, {'langue': (0, 0, 0)}), (2.4, {'langue': (0, 0, 0)})], 'position', bones=['langue'])

    # --- marche (0,8 s) : ondulation laterale qui court le long des anneaux, cou stable
    a = m.anim('marche', 0.8, 'loop')
    fr = []
    for i in range(9):
        u = i / 8
        d = {f'queue{k + 1}': (0, 28 * math.sin(2 * math.pi * (u - 0.14 * k)) + (12 if k else 0), 0) for k in range(5)}
        d.update({'corps': (0, 10 * math.sin(2 * math.pi * (u + 0.14)), 0), 'cou1': (-14, -6 * math.sin(2 * math.pi * u), 0), 'cou2': (6, 0, 0), 'cou3': (8, 0, 0)})
        fr.append((0.8 * u, S(garde, d), 'catmullrom'))
    P(a, fr, bones=ALL)

    # --- morsure (1,1 s, frappe 0,55) : se rejette en arriere en ouvrant la gueule, capuchon deploye, puis se detend
    a = m.anim('morsure', 1.1, 'once')
    arme = S(garde, {'cou1': (16, 0, 0), 'cou2': (14, 0, 0), 'cou3': (-10, 0, 0), 'tete': (14, 0, 0), 'machoire': (40, 0, 0)}, )
    arme.update(ouvert)
    frappe = S(garde, {'cou1': (-50, 0, 0), 'cou2': (-20, 0, 0), 'cou3': (10, 0, 0), 'tete': (-10, 0, 0), 'machoire': (0, 0, 0)})
    frappe.update(ouvert)
    P(a, [(0, garde), (0.35, arme), (0.45, S(arme, {'cou1': (20, 0, 0)})), (0.55, frappe, L), (0.7, frappe), (1.1, garde)], bones=ALL)
    P(a, [(0, {'corps': (0, 0, 0)}), (0.45, {'corps': (0, 0, 2)}), (0.55, {'corps': (0, 0, -4)}, L), (0.7, {'corps': (0, 0, -4)}), (1.1, {'corps': (0, 0, 0)})],
      'position', bones=['corps'])

    # --- crachat (1,5 s, frappe 0,75 ; globes a 0,75 / 0,9 / 1,05) : deploie le capuchon, se dresse, crache trois fois
    a = m.anim('crachat', 1.5, 'once')
    dresse = S(garde, {'cou1': (6, 0, 0), 'cou2': (8, 0, 0), 'cou3': (4, 0, 0), 'tete': (10, 0, 0), 'machoire': (10, 0, 0)})
    dresse.update(ouvert)
    def crache(k):
        return S(dresse, {'cou1': (-12, (-8, 0, 8)[k], 0), 'cou3': (12, 0, 0), 'tete': (-2, (-6, 0, 6)[k], 0), 'machoire': (45, 0, 0)})
    keys = [(0, garde), (0.4, dresse), (0.65, S(dresse, {'cou1': (12, 0, 0), 'tete': (16, 0, 0)}))]
    for k, t in enumerate((0.75, 0.9, 1.05)):
        keys += [(t, crache(k), L), (t + 0.08, S(dresse, {'cou1': (4, (-8, 0, 8)[k] * 0.5, 0), 'machoire': (15, 0, 0)}))]
    keys += [(1.5, garde)]
    P(a, keys, bones=ALL)

    # --- regard (1,8 s, frappe 0,7) : capuchon grand ouvert, se dresse tres haut et se balance en huit ; la tete fixe
    a = m.anim('regard', 1.8, 'once')
    haut = S(garde, {'cou1': (0, 0, 0), 'cou2': (0, 0, 0), 'cou3': (0, 0, 0), 'tete': (0, 0, 0), 'machoire': (8, 0, 0)})
    haut.update({'capuchon_d': (0, 10, -14), 'capuchon_g': (0, -10, 14)})
    keys = [(0, garde), (0.45, haut)]
    for i in range(1, 9):
        t = 0.45 + i * 0.13
        s = math.sin(i * math.pi / 2)
        keys.append((t, S(haut, {'cou1': (0, 0, 10 * s), 'cou2': (0, 0, -6 * s), 'cou3': (0, 0, -8 * s), 'tete': (0, 0, 4 * s)}), 'catmullrom'))
    keys += [(1.8, garde)]
    P(a, keys, bones=ALL)
    P(a, [(0, {'corps': (0, 0, 0)}), (0.45, {'corps': (0, 1.5, 0)}), (1.5, {'corps': (0, 1.5, 0)}), (1.8, {'corps': (0, 0, 0)})], 'position', bones=['corps'])

    # --- degats (0,4 s) : le cou se tord, le capuchon se referme
    a = m.anim('degats', 0.4, 'once')
    coup = S(garde, {'cou1': (14, 0, 14), 'cou2': (10, 0, -10), 'tete': (20, 14, 0), 'machoire': (30, 0, 0), 'capuchon_d': (0, -70, 0), 'capuchon_g': (0, 70, 0)})
    P(a, [(0, garde), (0.06, coup, L), (0.2, S(coup, {'cou1': (6, 0, -6)})), (0.4, garde)], bones=ALL)

    # --- mort (2,0 s, figee) : se tord, puis le cou s'abat de cote et s'etale sur ses anneaux
    a = m.anim('mort', 2.0, 'hold')
    tord = S(garde, {'cou1': (20, 0, 20), 'cou2': (10, 0, -20), 'tete': (30, 0, 0), 'machoire': (50, 0, 0)})
    abat = S(coil, {'cou1': (-30, 0, 80), 'cou2': (-10, 0, 10), 'cou3': (-6, 0, 6), 'tete': (0, 0, -20), 'machoire': (25, 0, 0),
                    'capuchon_d': (0, -60, 0), 'capuchon_g': (0, 60, 0)})
    P(a, [(0, garde), (0.3, tord), (0.5, S(tord, {'cou1': (10, 0, -10)})), (0.95, abat, L), (1.1, S(abat, {'cou1': (-30, 0, 74)})), (1.25, abat), (2.0, abat)], bones=ALL)
