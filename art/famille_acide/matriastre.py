# -*- coding: utf-8 -*-
"""Matriastre, la Mere-Couvee : boss de la famille du Pallastre, la reine dont naissent tous les autres. Elle reunit leurs
traits : quatre pattes trapues et carapace de roche fendue d'acide (Pallastre), couronne de petales-cristaux (Veneflore),
grandes ailes de phalene (Ailestre), abdomen raye et sac a oeufs lumineux (Bourdastre), queue annelee a dard (Scolastre),
et deux faux d'os. Attaques : faux, crachat, queue (eruption en ligne), ponte (renforts), spores, bond, pluie acide."""
import math

import entity_kit as ek
from entity_kit import Mat, stamp, border
from style import (veins, P_ROCHE, P_ACIDE, P_CRISTAL, P_ARMURE, P_AILE, NAVY, C, GLOW, ROCHE, ROCHE_CLAIRE, ARMURE, ARMURE_CLAIRE,
                   ARMURE_SOMBRE, VENTRE, CRISTAL, ACIDE, OS, stripes, tip, bands)

KEY = 'matriastre'
TITLE = 'Matriastre'
CLS = 'Matriastre'
ENTITY_CLASS = 'MatriastreEntity'
VISIBLE_BOX = (3.0, 2.8, 0)
VIEW_SCALE = 2.6
SHEET_SCALE = 1.5
GIF_SCALE = 1.6
FRAPPES = {'eveil': 2.2, 'faux': 0.55, 'crachat': 0.6, 'queue': 0.95, 'ponte': 1.3, 'spores': 0.8, 'bond': 1.0, 'pluie': 1.2}

YEUX = stamp(['KKK..............KKK',
              'KGgK............KgGK',
              'KggaK..........KaggK',
              '.KaaK..K....K..KaaK.',
              '..KK..KgK..KgK..KK..',
              '.......KK..KK.......'], C, glow=GLOW, ay='t', dy=3)
GUEULE = stamp(['W.w.W.w.W', 'aaaaaaaaa', 'GgGgGgGgG', 'aaaaaaaaa', 'w.W.w.W.w'], C, glow=GLOW)
SAC = Mat(ek.pal('#3d6410', '#5c8f17', '#86bd22', '#b0e03a', '#d6f86a'), level=0.55, noise=0.5, scale=2, grad=0.2, glow=True,
          decos=[ek.blotches(1.5, [P_ACIDE[4], P_ACIDE[5]], rad=(0.8, 1.8))])
AILE = Mat(P_AILE, level=0.5, noise=0.3, scale=2.5, grad=0.0, up=0.0, down=0.0)

PATTES = ['patte_avant_droite', 'patte_avant_gauche', 'patte_arriere_droite', 'patte_arriere_gauche']
TIBIAS = [p.replace('patte', 'tibia') for p in PATTES]
QUEUE = [f'queue_{k}' for k in range(1, 5)]
PETALES = [f'petale_{i}' for i in range(6)]
FAUX = ['faux_droite', 'faux_gauche']
LAMES = ['lame_droite', 'lame_gauche']
AILES = ['aile_droite', 'aile_gauche']
MANDIBULES = ['mandibule_droite', 'mandibule_gauche']
EPINES = [f'epine_{i}' for i in range(5)]


def raye(f):
    """Bandes navy / vert acide lumineux (abdomen)."""
    if f.name == 'down':
        return
    for y in range(f.h):
        for x in range(f.w):
            yy = y if f.side else x
            if yy % 6 == 0:
                f.px(x, y, P_ACIDE[2] if (x + y) % 3 else P_ACIDE[3], glow=True)
            elif yy % 6 == 1:
                f.px(x, y, P_ACIDE[0])
            else:
                f.px(x, y, NAVY if (x * 3 + y) % 5 else P_ARMURE[2])


def aile(f):
    """Aile de phalene : deux lobes arrondis, bord vert lumineux, nervures, ocelle (oeil) lumineuse."""
    if f.side:
        for j in range(f.h):
            for i in range(f.w):
                f.clear(i, j)
        return
    fx, fz = f.cube.frm[0], f.cube.frm[2]
    L, W = f.cube.size[0], f.cube.size[2]
    for j in range(f.h):
        for i in range(f.w):
            x, _, z = f.world(i, j)
            u = abs(x - (fx if x >= fx and f.cube.frm[0] >= 0 else fx + L)) / L        # 0 a l'attache, 1 au bout
            v = (z - fz) / W                                                           # 0 devant, 1 derriere
            # lobe avant (grand) et lobe arriere (petit) : rayon selon u
            front = 0.55 * math.sqrt(max(0.0, 1 - ((u - 0.5) / 0.52) ** 2)) if u <= 1.02 else -1
            back = 0.42 * math.sqrt(max(0.0, 1 - ((u - 0.3) / 0.33) ** 2)) if u <= 0.63 else -1
            inside = (v <= 0.55 and 0.55 - v <= front * 1.0 + 0.02 and v >= 0.55 - front) or (v > 0.55 and v - 0.55 <= back)
            if not inside:
                f.clear(i, j)
                continue
            edge_f = 0.55 - v > front - 0.06 if v <= 0.55 else v - 0.55 > back - 0.06
            oc = math.hypot((u - 0.62) * L, (v - 0.3) * W)
            if edge_f or u > 0.97:
                f.px(i, j, P_ACIDE[3], glow=True)
            elif oc < 3.2:
                f.px(i, j, P_ACIDE[5] if oc < 1.3 else (NAVY if oc < 2.2 else P_ACIDE[2]), glow=oc < 1.3 or oc >= 2.2)
            elif abs(v - 0.55) < 0.025 or (int(u * L) % 7 == 0 and u > 0.1):
                f.px(i, j, P_ACIDE[1], glow=True)


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 40, 0), 'racine')
    m.cube(co, 'thorax', (-20, 28, -20), (40, 28, 38), ROCHE_CLAIRE)
    m.cube(co, 'carapace', (-18, 56, -18), (36, 6, 34), ARMURE, deco={'sides': [border(P_ACIDE[2], 'b', glow=True)]})
    m.cube(co, 'ventre', (-16, 25, -16), (32, 3, 30), VENTRE)
    m.cube(co, 'collier', (-21, 40, -22), (42, 14, 4), ARMURE_SOMBRE, deco={'sides': [bands(4)]})
    for i, (x, z, h, rot) in enumerate(((0, -10, 18, (-18, 0, 0)), (10, 0, 13, (-10, 0, -22)), (-10, 0, 13, (-10, 0, 22)),
                                         (6, 10, 10, (12, 0, -18)), (-6, 10, 10, (12, 0, 18)))):
        b = m.bone(EPINES[i], (x, 62, z), co, rot=rot)
        m.cube(b, f'{EPINES[i]}_corps', (x - 2, 62, z - 2), (4, h, 4), CRISTAL, deco={'*': [tip]})
        m.cube(b, f'{EPINES[i]}_base', (x - 3.5, 61, z - 3.5), (7, 3, 7), ARMURE)
    # tete, gueule, mandibules, couronne de petales
    t = m.bone('tete', (0, 46, -20), co)
    m.cube(t, 'tete_cube', (-13, 34, -40), (26, 22, 20), ARMURE_CLAIRE, deco={'north': [YEUX]})
    m.cube(t, 'front', (-11, 56, -38), (22, 4, 16), ROCHE)
    m.cube(t, 'gueule', (-6, 35, -41), (12, 7, 1), ACIDE, deco={'north': [GUEULE]})
    for side, sx in (('droite', 1), ('gauche', -1)):
        md = m.bone(f'mandibule_{side}', (8 * sx, 38, -40), t, rot=(0, -14 * sx, 0))
        m.cube(md, f'mandibule_{side}_base', (8 * sx - 2.5, 35, -51), (5, 5, 11), OS, share='mandibule_base', mirror=sx < 0)
        m.cube(md, f'mandibule_{side}_crochet', (8 * sx - 1.5 - 2 * sx, 35.5, -57), (3, 3, 6), ACIDE, share='mandibule_crochet', mirror=sx < 0)
    cr = m.bone('couronne', (0, 60, -30), t)
    m.cube(cr, 'couronne_socle', (-7, 60, -36), (14, 4, 12), ARMURE)
    m.cube(cr, 'pistil', (-2, 64, -32), (4, 12, 4), CRISTAL, deco={'*': [tip]})
    for i in range(6):
        b = m.bone(PETALES[i], (0, 62, -30), cr, rot=(-42, 60 * i, 0))
        m.cube(b, f'{PETALES[i]}_corps', (-2.5, 63, -37), (5, 14, 1), CRISTAL, deco={'caps': [veins()]}, share='petale_m')
        m.cube(b, f'{PETALES[i]}_pointe', (-1.5, 77, -37), (3, 3, 1), CRISTAL, share='petale_m_pointe')
    # faux d'os (bras de mante) : bras replie vers l'avant, lame pendante
    for side, sx in (('droite', 1), ('gauche', -1)):
        fa = m.bone(f'faux_{side}', (25 * sx, 50, -16), co, rot=(55, 0, -8 * sx))
        m.cube(fa, f'faux_{side}_bras', (25 * sx - 3, 28, -19), (6, 24, 6), ARMURE, deco={'sides': [bands(6)]}, share='faux_bras', mirror=sx < 0)
        la = m.bone(f'lame_{side}', (25 * sx, 30, -16), fa, rot=(-80, 0, 0))
        m.cube(la, f'lame_{side}_os', (25 * sx - 2, 2, -18), (4, 28, 5), OS, share='lame_os', mirror=sx < 0)
        m.cube(la, f'lame_{side}_fil', (25 * sx - 1, 2, -19), (2, 26, 1), ACIDE, share='lame_fil', mirror=sx < 0)
        m.cube(la, f'lame_{side}_pointe', (25 * sx - 1, -4, -18), (2, 6, 3), CRISTAL, deco={'*': [tip]}, share='lame_pointe', mirror=sx < 0)
    # ailes de phalene (replies vers l'arriere au repos)
    for side, sx in (('droite', 1), ('gauche', -1)):
        al = m.bone(f'aile_{side}', (12 * sx, 61, -6), co, rot=(0, -40 * sx, 14 * sx))
        m.cube(al, f'aile_{side}_voile', (12 if sx > 0 else -58, 61, -16), (46, 1, 40), AILE, deco={'*': [aile]}, share='aile_m', mirror=sx < 0)
    # pattes trapues (cuisse + tibia + griffes)
    for name, sx, z in (('avant_droite', 1, -8), ('avant_gauche', -1, -8), ('arriere_droite', 1, 12), ('arriere_gauche', -1, 12)):
        p = m.bone(f'patte_{name}', (18 * sx, 36, z), co, rot=(0, 0, 25 * sx))
        m.cube(p, f'patte_{name}_cuisse', (18 * sx - 5, 16, z - 5), (10, 24, 10), ROCHE, share='cuisse_m', mirror=sx < 0)
        m.cube(p, f'patte_{name}_plaque', (18 * sx - 5.5, 26, z - 5.5), (11, 6, 11), ARMURE, share='genou_m', mirror=sx < 0)
        ti = m.bone(f'tibia_{name}', (18 * sx, 18, z), p, rot=(0, 0, -35 * sx))
        m.cube(ti, f'tibia_{name}_os', (18 * sx - 3.5, -1, z - 3.5), (7, 20, 7), ARMURE_SOMBRE, deco={'sides': [bands(5)]}, share='tibia_m', mirror=sx < 0)
        m.cube(ti, f'tibia_{name}_griffe', (18 * sx - 3, -2, z - 8), (6, 3, 5), OS, share='griffe_m', mirror=sx < 0)
    # abdomen raye, sac a oeufs lumineux, queue annelee a dard
    ab = m.bone('abdomen', (0, 44, 18), co, rot=(-4, 0, 0))
    m.cube(ab, 'abdomen_cube', (-17, 28, 18), (34, 28, 26), Mat(P_ARMURE, level=0.3), deco={'*': [raye]})
    sa = m.bone('sac', (0, 42, 44), ab)
    m.cube(sa, 'sac_cube', (-11, 31, 44), (22, 20, 14), SAC)
    m.cube(sa, 'sac_cerclage', (-12, 39, 47), (24, 4, 8), ARMURE_SOMBRE)
    parent, z = 'sac', 60
    for k in range(4):
        w, h = 14 - 2 * k, 11 - k
        q = m.bone(QUEUE[k], (0, 38 - 2 * k, z), parent, rot=(5, 0, 0))
        m.cube(q, f'{QUEUE[k]}_anneau', (-w / 2, 38 - 2 * k - h / 2, z), (w, h, 11), ARMURE if k % 2 == 0 else ROCHE,
               deco={'sides': [border(P_ACIDE[2], 'b', glow=True)]})
        m.cube(q, f'{QUEUE[k]}_epine', (-1, 38 - 2 * k + h / 2, z + 4), (2, 5, 2), CRISTAL, deco={'*': [tip]}, share='queue_epine')
        parent, z = QUEUE[k], z + 11
    d = m.bone('dard', (0, 31, z), parent, rot=(14, 0, 0))
    m.cube(d, 'dard_base', (-2.5, 28.5, z), (5, 5, 5), OS)
    m.cube(d, 'dard_pointe', (-1, 30, z + 5), (2, 2, 12), CRISTAL, deco={'*': [tip]})
    return m


COLORS = {'racine': 0, 'corps': 1, 'tete': 3, 'couronne': 5, 'abdomen': 1, 'sac': 5, 'dard': 5}


def walk_legs(a, T, amp, lift):
    """Pas en diagonale : avant droite + arriere gauche, puis l'autre paire."""
    for name, tib, ph in zip(PATTES, TIBIAS, (0.0, 0.5, 0.5, 0.0)):
        kt, kb = [], []
        for s in range(9):
            t = T * s / 8
            w = 2 * math.pi * (t / T + ph)
            kt.append((round(t, 4), amp * math.sin(w), 0, 0))
            kb.append((round(t, 4), -lift * max(0.0, math.cos(w)), 0, 0))
        a.key(name, 'rotation', kt)
        a.key(tib, 'rotation', kb)


def queue_wave(a, T, amp, axis=1, phase=0.18, base=None):
    for k, q in enumerate(QUEUE + ['dard']):
        keys = []
        for s in range(9):
            t = T * s / 8
            v = amp * math.sin(2 * math.pi * (t / T - k * phase))
            r = [0.0, 0.0, 0.0]
            r[axis] = v
            if base:
                r = [r[i] + base[i] for i in range(3)]
            keys.append((round(t, 4), *r))
        a.key(q, 'rotation', keys)


def animations(m):
    P, M, SC = ek.key_poses, ek.M, ek.SC
    L = 'linear'
    open_ = {p: (-14, 0, 0) for p in PETALES}
    closed = {p: (40, 0, 0) for p in PETALES}
    wide = {'aile_droite': (0, 40, 22), 'aile_gauche': (0, -40, -22)}
    raise_f = {'faux_droite': (-70, 0, 10), 'faux_gauche': (-70, 0, -10), 'lame_droite': (70, 0, 0), 'lame_gauche': (70, 0, 0)}

    # --- repos (3 s) : respiration, ailes qui battent lentement, petales qui palpitent, queue qui ondule
    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, {'corps': (0, 0, 0), 'tete': (0, 0, 0)}), (1.5, {'corps': (-2, 0, 0), 'tete': (4, 0, 0)}), (3.0, {})], bones=['corps', 'tete'])
    P(a, [(0, {'corps': (0, 0, 0)}), (1.5, {'corps': (0, 1.2, 0)}), (3.0, {})], 'position', bones=['corps'])
    P(a, [(0, {'aile_droite': (0, 0, 0), 'aile_gauche': (0, 0, 0)}), (1.5, {'aile_droite': (0, 10, 8), 'aile_gauche': (0, -10, -8)}), (3.0, {})], bones=AILES)
    ek.sway(a, PETALES, 3.0, 6.0, axis=0, phase_step=1 / 6)
    ek.sway(a, MANDIBULES, 1.5, 6.0, axis=1, phase_step=0.5)
    queue_wave(a, 3.0, 6)
    P(a, [(0, {'sac': SC(1)}), (1.5, {'sac': SC(1.06)}), (3.0, {'sac': SC(1)})], 'scale', bones=['sac'])

    # --- marche (1,2 s) : pas lourds en diagonale, corps qui tangue, queue qui balaie
    a = m.anim('marche', 1.2, 'loop')
    walk_legs(a, 1.2, 22, 24)
    P(a, [(0, {'corps': (0, 0, 3)}), (0.3, {'corps': (2, 0, 0)}), (0.6, {'corps': (0, 0, -3)}), (0.9, {'corps': (2, 0, 0)}), (1.2, {'corps': (0, 0, 3)})],
      bones=['corps'])
    P(a, [(0, {'corps': (0, 0, 0)}), (0.3, {'corps': (0, 1.5, 0)}), (0.6, {}), (0.9, {'corps': (0, 1.5, 0)}), (1.2, {})], 'position', bones=['corps'])
    queue_wave(a, 1.2, 12)

    # --- eveil (4 s, apparition) : recroquevillee, ailes et petales clos, se deploie, rugit couronne ouverte
    a = m.anim('eveil', 4.0, 'once')
    replie = M({'corps': (24, 0, 0), 'tete': (30, 0, 0), 'aile_droite': (0, -30, -10), 'aile_gauche': (0, 30, 10)}, closed,
               {f: (30, 0, 0) for f in FAUX}, {q: (4, 0, 0) for q in QUEUE})
    rugit = M({'corps': (-14, 0, 0), 'tete': (-30, 0, 0), 'mandibule_droite': (0, 30, 0), 'mandibule_gauche': (0, -30, 0)}, wide, open_,
              {'faux_droite': (-50, 0, 20), 'faux_gauche': (-50, 0, -20)}, {q: (-10, 0, 0) for q in QUEUE})
    bones = ['corps', 'tete'] + AILES + PETALES + FAUX + QUEUE + MANDIBULES
    P(a, [(0, replie), (1.2, replie), (2.0, M(replie, {'corps': (-20, 0, 0), 'tete': (-20, 0, 0)}, open_)), (2.2, rugit, L),
          (2.35, M(rugit, {'tete': (-6, 0, 0)})), (2.5, rugit), (2.65, M(rugit, {'tete': (-6, 0, 0)})), (3.2, rugit), (4.0, {})], bones=bones)
    P(a, [(0, {'corps': (0, -10, 0)}), (1.2, {'corps': (0, -10, 0)}), (2.2, {'corps': (0, 4, 0)}), (3.2, {'corps': (0, 4, 0)}), (4.0, {})], 'position',
      bones=['corps'])
    P(a, [(0, {'couronne': SC(0.6)}), (1.8, {'couronne': SC(0.7)}), (2.2, {'couronne': SC(1.25)}, L), (3.2, {'couronne': SC(1.15)}), (4.0, {'couronne': SC(1)})],
      'scale', bones=['couronne'])

    # --- faux (1,3 s, frappe 0,55) : dresse les deux faux, puis fauche en avant (cone)
    a = m.anim('faux', 1.3, 'once')
    leve = M(raise_f, {'corps': (-12, 0, 0), 'tete': (-10, 0, 0)})
    fauche = {'faux_droite': (40, 30, 0), 'faux_gauche': (40, -30, 0), 'lame_droite': (60, 0, 0), 'lame_gauche': (60, 0, 0),
              'corps': (14, 0, 0), 'tete': (10, 0, 0)}
    P(a, [(0, {}), (0.45, leve), (0.55, fauche, L), (0.75, fauche), (1.3, {})], bones=FAUX + LAMES + ['corps', 'tete'])

    # --- crachat (1,6 s, frappe 0,6 puis 0,85 et 1,1) : tete rejetee en arriere, trois crachats en eventail
    a = m.anim('crachat', 1.6, 'once')
    arr = {'tete': (-34, 0, 0), 'corps': (-8, 0, 0), 'mandibule_droite': (0, 34, 0), 'mandibule_gauche': (0, -34, 0)}
    tir = {'tete': (14, 0, 0), 'corps': (4, 0, 0), 'mandibule_droite': (0, 40, 0), 'mandibule_gauche': (0, -40, 0)}
    P(a, [(0, {}), (0.5, arr), (0.6, tir, L), (0.75, arr), (0.85, M(tir, {'tete': (0, 14, 0)}), L), (1.0, arr), (1.1, M(tir, {'tete': (0, -14, 0)}), L),
          (1.6, {})], bones=['tete', 'corps'] + MANDIBULES)
    P(a, [(0, {'sac': SC(1)}), (0.5, {'sac': SC(1.12)}), (0.6, {'sac': SC(0.95)}, L), (1.6, {'sac': SC(1)})], 'scale', bones=['sac'])

    # --- queue (2 s, frappe 0,95) : la queue se dresse en scorpion au-dessus du dos, puis plonge en avant dans le sol
    a = m.anim('queue', 2.0, 'once')
    dresse = M({'abdomen': (-30, 0, 0), 'sac': (-20, 0, 0)}, {q: (-34, 0, 0) for q in QUEUE}, {'dard': (-30, 0, 0), 'corps': (6, 0, 0)})
    plonge = M({'abdomen': (-44, 0, 0), 'sac': (-30, 0, 0)}, {q: (-40, 0, 0) for q in QUEUE}, {'dard': (-10, 0, 0), 'corps': (16, 0, 0), 'tete': (10, 0, 0)})
    P(a, [(0, {}), (0.8, dresse), (0.95, plonge, L), (1.4, plonge), (2.0, {})], bones=['abdomen', 'sac', 'dard', 'corps', 'tete'] + QUEUE)

    # --- ponte (2,2 s, frappe 1,3) : s'accroupit, le sac a oeufs enfle et pulse, pond (renforts)
    a = m.anim('ponte', 2.2, 'once')
    accroupie = M({'corps': (-8, 0, 0), 'abdomen': (24, 0, 0), 'sac': (14, 0, 0)}, {q: (-6, 0, 0) for q in QUEUE},
                  {'patte_arriere_droite': (0, 0, 12), 'patte_arriere_gauche': (0, 0, -12)})
    P(a, [(0, {}), (0.6, accroupie), (1.3, accroupie), (1.45, M(accroupie, {'sac': (-10, 0, 0)}), L), (2.2, {})],
      bones=['corps', 'abdomen', 'sac', 'patte_arriere_droite', 'patte_arriere_gauche'] + QUEUE)
    pulse = [(0, {'sac': SC(1)}), (0.6, {'sac': SC(1.1)})]
    for k in range(4):
        pulse.append((0.75 + 0.14 * k, {'sac': SC(1.25 + 0.06 * k)}))
        pulse.append((0.82 + 0.14 * k, {'sac': SC(1.15 + 0.06 * k)}))
    pulse += [(1.3, {'sac': SC(1.45)}), (1.42, {'sac': SC(0.85)}, L), (2.2, {'sac': SC(1)})]
    P(a, pulse, 'scale', bones=['sac'])
    P(a, [(0, {'corps': (0, 0, 0)}), (0.6, {'corps': (0, -6, 0)}), (1.3, {'corps': (0, -6, 0)}), (2.2, {})], 'position', bones=['corps'])

    # --- spores (2 s, frappe 0,8) : ailes grandes ouvertes, trois battements puissants, la couronne crache des spores
    a = m.anim('spores', 2.0, 'once')
    up_ = {'aile_droite': (0, 30, 50), 'aile_gauche': (0, -30, -50)}
    down_ = {'aile_droite': (0, 34, -20), 'aile_gauche': (0, -34, 20)}
    P(a, [(0, {}), (0.4, M(wide, open_)), (0.6, M(up_, open_)), (0.8, M(down_, open_), L), (1.0, M(up_, open_)), (1.2, M(down_, open_), L),
          (1.4, M(up_, open_)), (1.6, M(down_, open_), L), (2.0, {})], bones=AILES + PETALES)
    P(a, [(0, {}), (0.6, {'corps': (-8, 0, 0)}), (0.8, {'corps': (4, 0, 0)}, L), (1.6, {'corps': (2, 0, 0)}), (2.0, {})], bones=['corps'])
    P(a, [(0, {'couronne': SC(1)}), (0.6, {'couronne': SC(1.2)}), (0.8, {'couronne': SC(1.35)}, L), (2.0, {'couronne': SC(1)})], 'scale', bones=['couronne'])

    # --- bond (1,8 s, frappe 1,0) : s'accroupit, bondit (ailes ouvertes), retombe : onde de choc
    a = m.anim('bond', 1.8, 'once')
    crouch = M({'corps': (10, 0, 0)}, {p: (0, 0, 14 * (1 if 'droite' in p else -1)) for p in PATTES},
               {t_: (0, 0, -24 * (1 if 'droite' in t_ else -1)) for t_ in TIBIAS})
    vol = M({'corps': (-16, 0, 0)}, wide, {p: (24, 0, 0) for p in PATTES}, raise_f)
    impact = M({'corps': (12, 0, 0), 'tete': (10, 0, 0)}, {p: (0, 0, 20 * (1 if 'droite' in p else -1)) for p in PATTES},
               {'faux_droite': (50, 0, 0), 'faux_gauche': (50, 0, 0)})
    bones = ['corps', 'tete'] + AILES + PATTES + TIBIAS + FAUX + LAMES
    P(a, [(0, {}), (0.4, crouch), (0.5, vol, L), (0.9, vol), (1.0, impact, L), (1.3, impact), (1.8, {})], bones=bones)
    P(a, [(0, {}), (0.4, {'racine': (0, -8, 0)}), (0.7, {'racine': (0, 60, 0)}), (0.9, {'racine': (0, 40, 0)}), (1.0, {'racine': (0, -4, 0)}, L),
          (1.3, {'racine': (0, -4, 0)}), (1.8, {})], 'position', bones=['racine'])

    # --- pluie (3,2 s, frappe 1,2) : se cabre sur ses pattes arriere, ailes en croix, couronne aveuglante, pluie d'acide
    a = m.anim('pluie', 3.2, 'once')
    cabre = M({'corps': (-38, 0, 0), 'tete': (-20, 0, 0), 'patte_avant_droite': (-40, 0, 0), 'patte_avant_gauche': (-40, 0, 0),
               'patte_arriere_droite': (30, 0, 0), 'patte_arriere_gauche': (30, 0, 0), 'abdomen': (30, 0, 0)},
              {'aile_droite': (0, 46, 40), 'aile_gauche': (0, -46, -40)}, open_, raise_f, {q: (14, 0, 0) for q in QUEUE})
    trem = M(cabre, {'corps': (-3, 0, 0), 'aile_droite': (0, 0, -8), 'aile_gauche': (0, 0, 8)})
    bones = ['corps', 'tete', 'abdomen'] + PATTES + AILES + PETALES + FAUX + LAMES + QUEUE
    frames = [(0, {}), (0.9, cabre), (1.2, M(cabre, {'tete': (-14, 0, 0)}), L)]
    for k in range(6):
        frames.append((1.45 + 0.25 * k, trem if k % 2 == 0 else cabre))
    frames += [(3.2, {})]
    P(a, frames, bones=bones)
    P(a, [(0, {}), (0.9, {'corps': (0, 12, 0)}), (2.8, {'corps': (0, 12, 0)}), (3.2, {})], 'position', bones=['corps'])
    P(a, [(0, {'couronne': SC(1)}), (0.9, {'couronne': SC(1.2)}), (1.2, {'couronne': SC(1.45)}, L), (2.8, {'couronne': SC(1.35)}), (3.2, {'couronne': SC(1)})],
      'scale', bones=['couronne'])

    # --- degats (0,5 s)
    a = m.anim('degats', 0.5, 'once')
    choc = {'corps': (8, 0, -4), 'tete': (18, 0, 6), 'aile_droite': (0, 0, 14), 'aile_gauche': (0, 0, -14),
            'mandibule_droite': (0, 26, 0), 'mandibule_gauche': (0, -26, 0)}
    P(a, [(0, {}), (0.08, choc, L), (0.25, M(choc, {'tete': (-24, 0, 0)})), (0.5, {})], bones=['corps', 'tete'] + AILES + MANDIBULES)

    # --- mort (3 s, figee) : chancelle, rugit une derniere fois, s'effondre sur le flanc, ailes et couronne fanent
    a = m.anim('mort', 3.0, 'hold')
    chancelle = M({'corps': (6, 0, 10), 'tete': (-24, 0, 0)}, wide, open_)
    flanc = M({'racine': (0, 0, 72), 'tete': (24, 0, -20), 'aile_droite': (0, -20, -30), 'aile_gauche': (0, 30, 40)}, closed,
              {p: (0, 0, -30 * (1 if 'droite' in p else -1)) for p in PATTES}, {f: (40, 0, 0) for f in FAUX}, {q: (0, 14, 0) for q in QUEUE})
    bones = ['racine', 'corps', 'tete'] + AILES + PETALES + PATTES + FAUX + QUEUE
    P(a, [(0, {}), (0.5, chancelle), (0.9, M(chancelle, {'tete': (-10, 0, 0)})), (1.3, M(chancelle, {'corps': (0, 0, -16)})), (2.1, flanc, L),
          (2.3, M(flanc, {'racine': (0, 0, -6)})), (2.5, flanc), (3.0, flanc)], bones=bones)
    P(a, [(0, {}), (1.3, {}), (2.1, {'racine': (0, 18, 0)}, L), (3.0, {'racine': (0, 18, 0)})], 'position', bones=['racine'])
    P(a, [(0, {'couronne': SC(1)}), (1.0, {'couronne': SC(1.15)}), (2.5, {'couronne': SC(0.6)}), (3.0, {'couronne': SC(0.6)})], 'scale', bones=['couronne'])
