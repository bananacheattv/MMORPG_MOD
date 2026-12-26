# -*- coding: utf-8 -*-
"""Pharaos, le Roi des Sables : boss de la famille des squelettes du desert, le pharaon momifie qui regne sur le Chacalos,
le Sablarcos, le Scorpios, le Vautros et l'Embaumos. Grand squelette couronne du nemes raye de lapis et d'or, masque
funeraire d'or sur le haut du crane, barbe postiche, large collier ousekh, pagne plisse a tablier d'or, cape de lapis en
lambeaux, disque solaire d'ame dans le dos. Khopesh d'or a la main droite, sceptre ankh a la main gauche.
Attaques : khopesh (fauche), tourbillon (toupie de lames), cranes (cranes d'ame qui traquent), sables mouvants,
obelisques (ligne de pics d'os), reveil (fait sortir la famille des sables) et jugement (rayons du soleil d'ame)."""
import math

import entity_kit as ek
from entity_kit import stamp, tatter
from style import (C, GLOW, OS, OS_FENDU, OS_SOMBRE, BRONZE, BRONZE_SOMBRE, LIN, AME, LAPIS, P_BRONZE, P_LAPIS, P_AME, P_OS,
                   teeth, gold_band, soul_tip, vertebra, wraps)

KEY = 'pharaos'
TITLE = 'Pharaos'
CLS = 'Pharaos'
ENTITY_CLASS = 'PharaosEntity'
VISIBLE_BOX = (1.6, 3.6, 0)
VIEW_SCALE = 3.2
SHEET_SCALE = 1.9
GIF_SCALE = 2.0
NOMS = ('Pharaos, le Roi des Sables', 'Pharaos, the Sand King')
SONS = {
    'rugissement': (1, 'Pharaos rugit', 'Pharaos roars'),
    'khopesh': (2, 'Un khopesh fend l\'air', 'A khopesh cleaves the air'),
    'choc': (1, 'Le sol tremble', 'The ground shakes'),
    'tourbillon': (1, 'Des lames tournoient', 'Blades whirl'),
    'cranes': (1, "Des crânes d'âme hurlent", 'Soul skulls wail'),
    'explosion': (1, "Un crâne d'âme éclate", 'A soul skull bursts'),
    'sables': (1, 'Les sables se mettent à tourner', 'Sands start to churn'),
    'obelisques': (1, "Des pics d'os jaillissent", 'Bone spikes erupt'),
    'reveil': (1, 'Les morts se lèvent', 'The dead rise'),
    'jugement': (1, 'Le soleil d\'âme se lève', 'The soul sun rises'),
    'rayon': (2, "Un rayon d'âme s'abat", 'A soul ray strikes'),
    'pas': (4, 'Pas lourds', 'Heavy footsteps'),
    'cri': (2, 'Pharaos gronde', 'Pharaos growls'),
    'mort': (1, 'Pharaos retombe en poussière', 'Pharaos crumbles to dust'),
    'ambiance': (2, 'Pharaos murmure une malédiction', 'Pharaos whispers a curse'),
}
FRAPPES = {'eveil': 2.0, 'khopesh': 0.55, 'tourbillon': 0.6, 'cranes': 0.5, 'sables': 0.8, 'obelisques': 0.85, 'reveil': 1.3,
           'jugement': 1.2}

OR = ek.Mat(P_BRONZE, level=0.68, noise=0.2, scale=2, grad=0.35, up=0.3, rim=0.3, speck=0.05)
MASQUE = stamp(['bBBBBBBBBBBb',
                'BBBBBBBBBBBB',
                'BLLLBBBBLLLB',
                'LKgKLBBLKgKL',
                'BLLLBBBBLLLB',
                'BBBBBbbBBBBB',
                '.BBBBbbBBBB.',
                '..BBBBBBBB..'], C, glow=GLOW, ay='t')
NEZ = stamp(['.KK.', 'KKKK'], C, ay='b', dy=3)
BOUCHE = stamp(['WwWwWwWw', 'KKKKKKKK'], C, ay='b', dy=0)
SOLEIL = stamp(['....BBBB....',
                '..BB....BB..',
                '.B........B.',
                '.B........B.',
                'B..........B',
                'B..........B',
                'B..........B',
                'B..........B',
                '.B........B.',
                '.B........B.',
                '..BB....BB..',
                '....BBBB....'], C)


def stripes(f):
    """Nemes raye : bandes horizontales alternees lapis / or (sauf la face avant)."""
    if f.name == 'north':
        return
    for y in range(f.h):
        for x in range(f.w):
            f.px(x, y, P_LAPIS[2] if (y // 2) % 2 == 0 else P_BRONZE[4])


def collar(f):
    """Collier ousekh : rangs de perles or / lapis / ame, frange de gouttes en bas."""
    if f.name == 'down':
        return
    rows = [P_BRONZE[5], P_LAPIS[3], P_BRONZE[3], P_AME[3], P_BRONZE[4], P_LAPIS[2]]
    for y in range(f.h):
        for x in range(f.w):
            c = rows[(y if f.side else x) % len(rows)]
            f.px(x, y, c, glow=c == P_AME[3])
            if (x + y) % 3 == 0:
                f.px(x, y, ek.mul(c, 0.75), glow=c == P_AME[3])


def pleats(f):
    """Pagne plisse : plis verticaux de lin clair."""
    if not f.side:
        return
    for x in range(f.w):
        if x % 2 == 0:
            for y in range(f.h):
                f.px(x, y, ek.mul(f.get(x, y), 0.8))


def apron(f):
    """Tablier d'or du pagne : trapeze raye or / lapis."""
    if f.name != 'north':
        return
    for y in range(f.h):
        for x in range(f.w):
            f.px(x, y, P_BRONZE[4] if (y // 2) % 2 == 0 else P_LAPIS[2])
        f.px(0, y, P_BRONZE[1])
        f.px(f.w - 1, y, P_BRONZE[1])


def sun(f):
    """Disque solaire : or, coeur d'ame rayonnant."""
    if f.name not in ('north', 'south'):
        return
    cx, cy = (f.w - 1) / 2, (f.h - 1) / 2
    for y in range(f.h):
        for x in range(f.w):
            d = math.hypot(x - cx, y - cy) / (f.w / 2)
            if d > 1.0:
                f.clear(x, y)
            elif d > 0.82:
                f.px(x, y, P_BRONZE[5] if (x + y) % 2 else P_BRONZE[3])
            elif d > 0.7:
                f.px(x, y, P_BRONZE[1])
            else:
                k = int((1 - d / 0.7) * 4.99)
                f.px(x, y, P_AME[min(5, 2 + k)], glow=True)


def edge(f):
    """Tranchant du khopesh : fil d'ame lumineux en bas."""
    if f.side:
        for x in range(f.w):
            f.px(x, f.h - 1, P_AME[4], glow=True)
            if f.h > 3:
                f.px(x, f.h - 2, P_AME[3], glow=True)


ARMS = ['bras_droit', 'avant_bras_droit', 'main_droite', 'bras_gauche', 'avant_bras_gauche', 'main_gauche']
JAMBES = ['jambe_droite', 'tibia_droit', 'pied_droit', 'jambe_gauche', 'tibia_gauche', 'pied_gauche']
TISSUS = ['pagne_avant', 'pagne_arriere', 'cape', 'cape_bas', 'pan_droit', 'pan_gauche']


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    ba = m.bone('bassin', (0, 50, 0), 'racine')
    m.cube(ba, 'bassin_cube', (-8, 46, -5), (16, 7, 10), OS_SOMBRE)
    m.cube(ba, 'ceinture', (-9, 50, -6), (18, 4, 12), OR, deco={'sides': [gold_band]})
    pa = m.bone('pagne_avant', (0, 51, -6), ba)
    m.cube(pa, 'pagne_avant_cube', (-8, 30, -7), (16, 21, 1), LIN, deco={'sides': [pleats], '*': [tatter(3, 1)]})
    m.cube(pa, 'tablier', (-3, 28, -8), (6, 22, 1), OR, deco={'*': [apron]})
    pr = m.bone('pagne_arriere', (0, 51, 6), ba)
    m.cube(pr, 'pagne_arriere_cube', (-8, 32, 6), (16, 19, 1), LIN, deco={'sides': [pleats], '*': [tatter(3, 2)]})
    # torse : colonne, cage thoracique d'os, coeur d'ame, collier ousekh
    to = m.bone('torse', (0, 54, 0), ba, rot=(6, 0, 0))
    m.cube(to, 'lombaires', (-2, 54, -1), (4, 9, 4), OS, deco={'*': [vertebra]})
    m.cube(to, 'colonne', (-1.5, 63, 2), (3, 20, 3), OS, deco={'*': [vertebra]})
    m.cube(to, 'sternum', (-1.5, 65, -7), (3, 14, 1), OS)
    for i, w in enumerate((6, 8, 8, 7, 6)):
        y = 64 + 3 * i
        m.cube(to, f'cote_{i}_d', (1.5, y, -7), (w, 2, 1), OS, share=f'cote_av_{w}')
        m.cube(to, f'cote_{i}_g', (-1.5 - w, y, -7), (w, 2, 1), OS, share=f'cote_av_{w}', mirror=True)
        m.cube(to, f'cote_{i}_flanc_d', (w + 1.5, y, -7), (1, 2, 10), OS, share='cote_flanc')
        m.cube(to, f'cote_{i}_flanc_g', (-w - 2.5, y, -7), (1, 2, 10), OS, share='cote_flanc', mirror=True)
    am = m.bone('ame', (0, 71, -1), to)
    m.cube(am, 'ame_coeur', (-3.5, 67.5, -4.5), (7, 7, 6), AME)
    m.cube(to, 'clavicules', (-11, 81, -3), (22, 3, 6), OS_FENDU)
    m.cube(to, 'ousekh', (-11, 77, -7.5), (22, 5, 15), OR, deco={'*': [collar]}, inflate=0.2)
    m.cube(to, 'ousekh_frange', (-8, 74, -8), (16, 3, 1), OR, deco={'north': [stamp(['bAbAbAbAbAbAbAbA', '.a.a.a.a.a.a.a.a', '.g...g...g...g..'], C, glow=GLOW)]})
    # cape de lapis en lambeaux (deux segments)
    ca = m.bone('cape', (0, 82, 6), to)
    m.cube(ca, 'cape_haut', (-10, 58, 6), (20, 24, 1), LAPIS, deco={'south': [stamp(['b' * 20, 'B' * 20], C, ay='t')]})
    cb = m.bone('cape_bas', (0, 58, 6.5), ca)
    m.cube(cb, 'cape_bas_cube', (-10, 22, 6), (20, 36, 1), LAPIS, deco={'*': [tatter(6, 9, holes=0.04)]})
    sd = m.bone('disque', (0, 92, 10), to)
    m.cube(sd, 'disque_soleil', (-11, 81, 9), (22, 22, 1), OR, deco={'*': [sun]})
    m.cube(sd, 'disque_cornes_d', (11, 90, 9), (3, 6, 1), OR, share='corne')
    m.cube(sd, 'disque_cornes_g', (-14, 90, 9), (3, 6, 1), OR, share='corne', mirror=True)
    # tete : crane, masque funeraire d'or, nemes raye, uraeus, barbe postiche
    cou = m.bone('cou', (0, 84, 0), to, rot=(-6, 0, 0))
    m.cube(cou, 'cou_cube', (-2, 84, -2), (4, 6, 4), OS, deco={'*': [vertebra]})
    te = m.bone('tete', (0, 90, 0), cou)
    m.cube(te, 'crane', (-6, 91, -7), (12, 13, 12), OS_FENDU, deco={'north': [NEZ]})
    m.cube(te, 'masque', (-6, 94, -8), (12, 8, 1), OR, deco={'north': [MASQUE]})
    m.cube(te, 'machoire', (-5, 88, -7), (10, 3, 9), OS_SOMBRE, deco={'north': [BOUCHE], 'sides': [teeth]})
    m.cube(te, 'nemes', (-7.5, 102, -8.5), (15, 6, 15), LAPIS, deco={'sides': [stripes], 'north': [stamp(['B' * 15, 'b' * 15], C, ay='b')]}, inflate=0.2)
    m.cube(te, 'nemes_dos', (-6.5, 84, 5), (13, 16, 3), LAPIS, deco={'sides': [stripes]})
    m.cube(te, 'nemes_queue', (-2, 76, 7), (4, 8, 2), LAPIS, deco={'sides': [stripes]})
    m.cube(te, 'uraeus_corps', (-1, 105, -10), (2, 5, 2), OR)
    m.cube(te, 'uraeus_tete', (-1.5, 110, -11), (3, 2, 3), AME, deco={'*': [soul_tip]})
    m.cube(te, 'diademe', (-7.5, 102, -9), (15, 2, 1), OR, deco={'north': [stamp(['b.b.b.bLb.b.b.b'], C)]})
    for side, sx in (('droit', 1), ('gauche', -1)):
        p = m.bone(f'pan_{side}', (6.5 * sx, 100, -3), te)
        m.cube(p, f'pan_{side}_cube', ((6 if sx > 0 else -10), 76, -6), (4, 24, 5), LAPIS, deco={'sides': [stripes]}, share='pan_nemes', mirror=sx < 0)
    bb = m.bone('barbe', (0, 88, -6), te)
    m.cube(bb, 'barbe_cube', (-1.5, 79, -7.5), (3, 9, 3), OR, deco={'sides': [stamp(['lll', '...', 'lll', '...', 'lll'], C, ay='t', dy=1)]})
    # bras : epaulettes d'or, bracelets, mains decharnees
    for side, sx in (('droit', 1), ('gauche', -1)):
        fem = 'droite' if sx > 0 else 'gauche'
        b = m.bone(f'bras_{side}', (13 * sx, 80, 0), to)
        m.cube(b, f'bras_{side}_cube', (13 * sx - 2, 62, -2), (4, 18, 4), OS, share='bras', mirror=sx < 0)
        m.cube(b, f'bras_{side}_epaulette', (13 * sx - 3.5, 75, -3.5), (7, 6, 7), OR, deco={'sides': [gold_band]}, share='epaulette')
        m.cube(b, f'bras_{side}_brassard', (13 * sx - 2.5, 66, -2.5), (5, 3, 5), LAPIS, share='brassard')
        ab = m.bone(f'avant_bras_{side}', (13 * sx, 62, 0), b)
        m.cube(ab, f'avant_bras_{side}_radius', (13 * sx - 1.5, 45, -1.5), (3, 17, 3), OS, share='avant_bras', mirror=sx < 0)
        m.cube(ab, f'avant_bras_{side}_bracelet', (13 * sx - 2.5, 46, -2.5), (5, 5, 5), OR, deco={'sides': [gold_band]}, share='bracelet')
        mn = m.bone(f'main_{fem}', (13 * sx, 45, 0), ab)
        m.cube(mn, f'main_{fem}_cube', (13 * sx - 2, 39, -2.5), (4, 6, 5), OS_SOMBRE, share='main', mirror=sx < 0)
    # khopesh d'or (main droite) : poignee horizontale vers l'avant, lame droite puis crochet en faucille, fil d'ame
    kh = m.bone('khopesh', (13, 41.5, 0), 'main_droite')
    m.cube(kh, 'khopesh_pommeau', (11.5, 40, 2), (3, 3, 2), OR)
    m.cube(kh, 'khopesh_poignee', (12, 40.5, -8), (2, 2, 10), LIN, deco={'sides': [wraps(2)]})
    m.cube(kh, 'khopesh_garde', (11, 39.5, -10), (4, 4, 2), OR)
    m.cube(kh, 'khopesh_lame', (12.5, 39.5, -22), (1, 4, 12), OR, deco={'*': [edge]})
    m.cube(kh, 'khopesh_faucille', (12.5, 38.5, -33), (1, 5, 11), OR, deco={'*': [edge]}, rot=(-32, 0, 0), origin=(13, 43.5, -22))
    m.cube(kh, 'khopesh_pointe', (12.5, 34.5, -35), (1, 3, 4), OR, deco={'*': [soul_tip]}, rot=(-75, 0, 0), origin=(13, 37.5, -31.3))
    # sceptre ankh (main gauche) : hampe, croix ansee d'or, coeur d'ame
    sc = m.bone('sceptre', (-13, 42, 0), 'main_gauche')
    m.cube(sc, 'sceptre_hampe', (-14, 8, -1), (2, 58, 2), BRONZE_SOMBRE, deco={'sides': [gold_band]})
    m.cube(sc, 'sceptre_talon', (-14.5, 6, -1.5), (3, 3, 3), OR)
    m.cube(sc, 'ankh_barre', (-19, 66, -1.5), (12, 3, 3), OR)
    m.cube(sc, 'ankh_cote_d', (-12, 69, -1.5), (2, 8, 3), OR, share='ankh_cote')
    m.cube(sc, 'ankh_cote_g', (-16, 69, -1.5), (2, 8, 3), OR, share='ankh_cote', mirror=True)
    m.cube(sc, 'ankh_haut', (-16, 77, -1.5), (6, 2, 3), OR)
    m.cube(sc, 'ankh_ame', (-14, 69, -1), (2, 8, 2), AME)
    # jambes : cuissardes d'os, jambieres d'or, sandales
    for side, sx in (('droit', 1), ('gauche', -1)):
        fem = 'droite' if sx > 0 else 'gauche'
        j = m.bone(f'jambe_{fem}', (4.5 * sx, 47, 0), ba)
        m.cube(j, f'jambe_{fem}_cube', (4.5 * sx - 2.5, 26, -2.5), (5, 21, 5), OS, share='cuisse', mirror=sx < 0)
        t = m.bone(f'tibia_{side}', (4.5 * sx, 26, 0), j)
        m.cube(t, f'tibia_{side}_cube', (4.5 * sx - 2, 4, -2), (4, 22, 4), OS, share='tibia', mirror=sx < 0)
        m.cube(t, f'tibia_{side}_jambiere', (4.5 * sx - 3, 9, -3.5), (6, 12, 6), OR, deco={'sides': [gold_band]}, share='jambiere')
        p = m.bone(f'pied_{side}', (4.5 * sx, 4, 0), t)
        m.cube(p, f'pied_{side}_cube', (4.5 * sx - 3, 0, -8), (6, 4, 11), OS_SOMBRE, share='pied', mirror=sx < 0)
        m.cube(p, f'pied_{side}_sandale', (4.5 * sx - 3.5, 0, -8.5), (7, 1, 12), OR, share='sandale')
    return m


COLORS = {'racine': 0, 'bassin': 1, 'torse': 1, 'ame': 5, 'tete': 2, 'cou': 2, 'khopesh': 3, 'sceptre': 3, 'disque': 4}


def animations(m):
    P, M, SC = ek.key_poses, ek.M, ek.SC
    L = 'linear'
    legs = ek.legs
    ALL = ARMS + JAMBES + ['torse', 'tete', 'khopesh', 'sceptre', 'barbe', 'disque'] + TISSUS
    tient = {'bras_droit': (10, 0, 0), 'avant_bras_droit': (35, 0, 0), 'khopesh': (-25, 0, 0), 'bras_gauche': (8, 0, 0), 'avant_bras_gauche': (30, 0, 0),
             'main_gauche': (-38, 0, 0), 'cape_bas': (6, 0, 0)}

    def disc(a, frames):
        P(a, frames, 'scale', bones=['disque'])

    # --- repos (3 s) : respiration royale, le disque d'ame pulse, cape et pans du nemes au vent
    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, tient), (0.75, M(tient, {'torse': (2, 0, 1), 'tete': (4, 8, 0)})), (1.5, M(tient, {'tete': (-3, 0, 0), 'bras_droit': (4, 0, 0)})),
          (2.25, M(tient, {'torse': (2, 0, -1), 'tete': (4, -8, 0)})), (3.0, tient)], bones=ALL)
    ek.sway(a, ['cape', 'cape_bas', 'pan_droit', 'pan_gauche', 'pagne_arriere'], 1.5, (4, 8, 4, 4, 5), axis=0, phase_step=0.2,
            base=None)
    P(a, [(0, {'ame': SC(1)}), (0.75, {'ame': SC(1.12)}), (1.5, {'ame': SC(1)}), (2.25, {'ame': SC(1.12)}), (3.0, {'ame': SC(1)})], 'scale', bones=['ame'])

    # --- marche (1,4 s) : pas lents et lourds, le sceptre bat le sol, la cape ondule
    a = m.anim('marche', 1.4, 'loop')
    frames = []
    for i in range(9):
        ph = i / 8
        s = math.sin(2 * math.pi * ph)
        c = math.cos(2 * math.pi * ph)
        fr = M(tient, legs((20 * s, -18 * max(0.0, -c) - 3, -5 * s), (-20 * s, -18 * max(0.0, c) - 3, 5 * s)),
               {'bras_droit': (-12 * s, 0, 0), 'bras_gauche': (10 * s, 0, 0), 'torse': (3, 4 * s, 0), 'tete': (-2, -4 * s, 0),
                'pagne_avant': (-12 * s, 0, 0), 'pagne_arriere': (8 * s + 6, 0, 0), 'cape': (8 + 3 * c, 0, 0), 'cape_bas': (6 + 6 * s, 0, 0),
                'pan_droit': (3 * s, 0, 0), 'pan_gauche': (-3 * s, 0, 0)})
        frames.append((1.4 * ph, fr, 'catmullrom'))
    P(a, frames, bones=ALL)
    P(a, [(1.4 * i / 8, {'bassin': (0, 1.0 * abs(math.sin(2 * math.pi * i / 8)), 0)}, 'catmullrom') for i in range(9)], 'position', bones=['bassin'])

    # --- eveil (3 s, frappe 2,0) : agenouille, bras croises sur la poitrine (khopesh et ankh croises), tete basse ; se dresse
    #     lentement, ecarte les bras, le disque s'embrase et il rugit
    a = m.anim('eveil', 3.0, 'once')
    croise = M(legs((0, -90, 70), (80, -80, 0)), {'bras_droit': (60, 0, 50), 'avant_bras_droit': (70, 0, 0), 'khopesh': (-60, 0, 0),
                                                  'bras_gauche': (60, 0, -50), 'avant_bras_gauche': (70, 0, 0), 'main_gauche': (-20, 0, 0),
                                                  'torse': (24, 0, 0), 'tete': (30, 0, 0), 'pagne_avant': (70, 0, 0), 'pagne_arriere': (-50, 0, 0),
                                                  'cape': (-10, 0, 0), 'cape_bas': (-10, 0, 0)})
    debout = M({'bras_droit': (40, 0, 40), 'avant_bras_droit': (40, 0, 0), 'khopesh': (-20, 0, 0), 'bras_gauche': (40, 0, -40), 'avant_bras_gauche': (40, 0, 0),
                'main_gauche': (-20, 0, 0), 'torse': (8, 0, 0), 'tete': (16, 0, 0)})
    rugit = M({'bras_droit': (60, 0, 80), 'avant_bras_droit': (10, 0, 0), 'khopesh': (-30, 0, 0), 'bras_gauche': (60, 0, -80), 'avant_bras_gauche': (10, 0, 0),
               'main_gauche': (-50, 0, 0), 'torse': (-14, 0, 0), 'tete': (-30, 0, 0), 'cape': (10, 0, 0), 'cape_bas': (20, 0, 0), 'pan_droit': (-10, 0, 10),
               'pan_gauche': (-10, 0, -10)}, legs((-10, 6, 4), (10, -6, -4)))
    P(a, [(0, croise), (0.6, croise), (1.3, debout), (1.85, M(debout, {'torse': (6, 0, 0), 'tete': (10, 0, 0)})), (2.0, rugit, L), (2.5, rugit), (3.0, tient)],
      bones=ALL)
    P(a, [(0, {'bassin': (0, -12, 0)}), (0.6, {'bassin': (0, -12, 0)}), (1.3, {'bassin': (0, 0, 0)}), (3.0, {'bassin': (0, 0, 0)})], 'position', bones=['bassin'])
    disc(a, [(0, {'disque': SC(0.4)}), (1.3, {'disque': SC(0.8)}), (1.9, {'disque': SC(0.9)}), (2.0, {'disque': SC(1.35)}, L), (2.6, {'disque': SC(1.1)}),
             (3.0, {'disque': SC(1)})])
    P(a, [(0, {'disque': (0, 0, 0)}), (3.0, {'disque': (0, 0, 180)})], 'rotation', bones=[])

    # --- khopesh (1,1 s, frappe 0,55) : arme le khopesh au-dessus de l'epaule gauche et fauche a l'horizontale vers la droite
    a = m.anim('khopesh', 1.1, 'once')
    arme = M(tient, {'bras_droit': (110, 30, 60), 'avant_bras_droit': (40, 0, 0), 'khopesh': (-30, 0, 0), 'torse': (-6, 35, 0), 'tete': (0, -25, 0),
                     'cape': (8, 0, 0)}, legs((-16, 8, 8), (12, -8, -4)))
    fauche = M(tient, {'bras_droit': (80, -40, -50), 'avant_bras_droit': (5, 0, 0), 'khopesh': (-10, 0, 0), 'torse': (10, -40, 0), 'tete': (0, 25, 0),
                       'cape': (16, 0, 0), 'cape_bas': (10, 0, 0)}, legs((-28, 18, 10), (22, -12, -6)))
    P(a, [(0, tient), (0.4, arme), (0.47, M(arme, {'bras_droit': (8, 0, 6)})), (0.55, fauche, L), (0.72, fauche), (1.1, tient)], bones=ALL)

    # --- tourbillon (1,6 s, frappe 0,6) : bras ecartes, lames tendues, il tourne deux fois sur lui-meme
    a = m.anim('tourbillon', 1.6, 'once')
    bras = M(tient, {'bras_droit': (20, 0, 85), 'avant_bras_droit': (10, 0, 0), 'khopesh': (-10, 0, 0), 'bras_gauche': (20, 0, -85),
                     'avant_bras_gauche': (10, 0, 0), 'main_gauche': (-60, 0, 0), 'torse': (4, 0, 0), 'cape': (30, 0, 0), 'cape_bas': (30, 0, 0),
                     'pan_droit': (0, 0, 25), 'pan_gauche': (0, 0, -25)}, legs((-10, 8, 4), (10, -8, -4)))
    P(a, [(0, tient), (0.35, M(bras, {'torse': (0, 30, 0)})), (0.6, bras, L), (1.25, bras, L), (1.6, tient)], bones=ALL)
    P(a, [(0, {}), (0.4, {}), (0.6, {'racine': (0, -180, 0)}, L), (1.0, {'racine': (0, -540, 0)}, L), (1.25, {'racine': (0, -720, 0)}), (1.6, {'racine': (0, -720, 0)})],
      bones=['racine'])

    # --- cranes (1,3 s, frappe 0,5) : brandit l'ankh devant lui, trois cranes d'ame jaillissent de la boucle
    a = m.anim('cranes', 1.3, 'once')
    brandit = M(tient, {'bras_gauche': (75, 0, -10), 'avant_bras_gauche': (25, 0, 0), 'main_gauche': (-30, 0, 0), 'torse': (-4, -20, 0), 'tete': (-6, 15, 0),
                        'bras_droit': (-10, 0, 20)})
    recul = M(brandit, {'bras_gauche': (-12, 0, 0), 'torse': (-4, 0, 0)})
    P(a, [(0, tient), (0.35, M(brandit, {'bras_gauche': (20, 0, 0)})), (0.5, recul, L), (0.6, brandit), (0.65, recul, L), (0.75, brandit), (0.8, recul, L),
          (0.95, brandit), (1.3, tient)], bones=ALL)

    # --- sables (1,4 s, frappe 0,8) : leve le sceptre a deux mains et en plante le talon dans le sol
    a = m.anim('sables', 1.4, 'once')
    leve = M({'bras_gauche': (160, 0, 15), 'avant_bras_gauche': (20, 0, 0), 'main_gauche': (-10, 0, 0), 'bras_droit': (130, 0, -30),
              'avant_bras_droit': (40, 0, 0), 'khopesh': (-40, 0, 0), 'torse': (-12, 0, 0), 'tete': (-16, 0, 0), 'cape_bas': (10, 0, 0)},
             legs((10, -6, -4), (-20, 10, 10)))
    plante = M({'bras_gauche': (55, 0, 5), 'avant_bras_gauche': (10, 0, 0), 'main_gauche': (-60, 0, 0), 'bras_droit': (40, 0, -20), 'avant_bras_droit': (30, 0, 0),
                'khopesh': (-30, 0, 0), 'torse': (22, 0, 0), 'tete': (14, 0, 0), 'cape': (12, 0, 0), 'pagne_avant': (20, 0, 0)},
               legs((-36, 30, 6), (26, -16, -10)))
    P(a, [(0, tient), (0.55, leve), (0.7, M(leve, {'torse': (-4, 0, 0)})), (0.8, plante, L), (1.0, plante), (1.4, tient)], bones=ALL)
    P(a, [(0, {}), (0.7, {}), (0.8, {'bassin': (0, -4, 0)}, L), (1.0, {'bassin': (0, -4, 0)}), (1.4, {})], 'position', bones=['bassin'])

    # --- obelisques (1,5 s, frappe 0,85) : bondit a demi, les deux poings au ciel, et frappe le sol : des pics d'os jaillissent
    a = m.anim('obelisques', 1.5, 'once')
    haut = M({'bras_droit': (165, 0, -15), 'avant_bras_droit': (10, 0, 0), 'khopesh': (-60, 0, 0), 'bras_gauche': (165, 0, 15), 'avant_bras_gauche': (10, 0, 0),
              'main_gauche': (-10, 0, 0), 'torse': (-16, 0, 0), 'tete': (-20, 0, 0), 'cape': (-10, 0, 0), 'cape_bas': (-10, 0, 0)}, legs((-20, 30, -8), (-20, 30, -8)))
    frappe = M({'bras_droit': (70, 0, -10), 'avant_bras_droit': (10, 0, 0), 'khopesh': (-50, 0, 0), 'bras_gauche': (70, 0, 10), 'avant_bras_gauche': (10, 0, 0),
                'main_gauche': (-70, 0, 0), 'torse': (32, 0, 0), 'tete': (14, 0, 0), 'cape': (30, 0, 0), 'cape_bas': (20, 0, 0), 'pagne_avant': (30, 0, 0),
                'pan_droit': (-20, 0, 0), 'pan_gauche': (-20, 0, 0)}, legs((-50, 60, -10), (-50, 60, -10)))
    P(a, [(0, tient), (0.5, haut), (0.72, M(haut, {'torse': (-4, 0, 0)})), (0.85, frappe, L), (1.1, frappe), (1.5, tient)], bones=ALL)
    P(a, [(0, {}), (0.3, {'bassin': (0, -3, 0)}), (0.6, {'bassin': (0, 6, 0)}), (0.85, {'bassin': (0, -9, 0)}, L), (1.1, {'bassin': (0, -9, 0)}), (1.5, {})],
      'position', bones=['bassin'])

    # --- reveil (2 s, frappe 1,3) : leve les bras vers le ciel, paumes ouvertes ; le disque flamboie, puis il les abaisse d'un coup
    a = m.anim('reveil', 2.0, 'once')
    invoque = M({'bras_droit': (150, 0, 40), 'avant_bras_droit': (10, 0, 0), 'khopesh': (-30, 0, 0), 'bras_gauche': (150, 0, -40), 'avant_bras_gauche': (10, 0, 0),
                 'main_gauche': (-20, 0, 0), 'torse': (-18, 0, 0), 'tete': (-30, 0, 0), 'cape': (10, 0, 0), 'cape_bas': (20, 0, 0)}, legs((-8, 4, 4), (8, -4, -4)))
    abaisse = M({'bras_droit': (40, 0, 60), 'avant_bras_droit': (20, 0, 0), 'khopesh': (-30, 0, 0), 'bras_gauche': (40, 0, -60), 'avant_bras_gauche': (20, 0, 0),
                 'main_gauche': (-50, 0, 0), 'torse': (16, 0, 0), 'tete': (10, 0, 0)}, legs((-16, 12, 4), (16, -8, -8)))
    vib = [(0.6 + 0.15 * k, M(invoque, {'torse': (0, 0, 4 if k % 2 else -4), 'tete': (0, 0, -6 if k % 2 else 6)})) for k in range(4)]
    P(a, [(0, tient), (0.5, invoque)] + vib + [(1.2, M(invoque, {'torse': (-6, 0, 0)})), (1.3, abaisse, L), (1.6, abaisse), (2.0, tient)], bones=ALL)
    disc(a, [(0, {'disque': SC(1)}), (0.5, {'disque': SC(1.15)}), (1.2, {'disque': SC(1.35)}), (1.3, {'disque': SC(1.5)}, L), (1.7, {'disque': SC(1.1)}),
             (2.0, {'disque': SC(1)})])

    # --- jugement (2,4 s, frappe 1,2) : s'eleve dans les airs, ankh brandi au zenith ; le disque solaire grandit et tourne,
    #     les rayons s'abattent ; il redescend lentement
    a = m.anim('jugement', 2.4, 'once')
    zenith = M({'bras_gauche': (170, 0, -5), 'avant_bras_gauche': (5, 0, 0), 'main_gauche': (-5, 0, 0), 'bras_droit': (30, 0, 50), 'avant_bras_droit': (20, 0, 0),
                'khopesh': (-30, 0, 0), 'torse': (-12, 0, 0), 'tete': (-24, 0, 0), 'cape': (16, 0, 0), 'cape_bas': (30, 0, 0), 'pagne_avant': (10, 0, 0),
                'pagne_arriere': (-10, 0, 0)}, legs((10, 20, 30), (-5, 25, 30)))
    P(a, [(0, tient), (0.6, zenith), (1.1, M(zenith, {'bras_gauche': (-6, 0, 0)})), (1.2, zenith, L), (1.8, zenith), (2.4, tient)], bones=ALL)
    P(a, [(0, {}), (0.6, {'bassin': (0, 14, 0)}), (1.8, {'bassin': (0, 16, 0)}), (2.4, {})], 'position', bones=['bassin'])
    disc(a, [(0, {'disque': SC(1)}), (0.6, {'disque': SC(1.4)}), (1.1, {'disque': SC(1.6)}), (1.2, {'disque': SC(1.9)}, L), (1.8, {'disque': SC(1.5)}),
             (2.4, {'disque': SC(1)})])

    # --- degats (0,5 s)
    a = m.anim('degats', 0.5, 'once')
    choc = M(tient, {'torse': (-12, 8, 5), 'tete': (-14, -10, 6), 'bras_gauche': (-10, 0, -15), 'bras_droit': (-12, 0, 20), 'cape': (10, 0, 0)})
    P(a, [(0, tient), (0.08, choc, L), (0.22, M(choc, {'torse': (4, 0, -3)})), (0.5, tient)], bones=ALL)
    P(a, [(0, {'ame': SC(1)}), (0.08, {'ame': SC(0.7)}, L), (0.22, {'ame': SC(1.2)}), (0.5, {'ame': SC(1)})], 'scale', bones=['ame'])

    # --- mort (3 s, figee) : chancelle, lache le khopesh, tombe a genoux, se cramponne a l'ankh puis s'effondre en avant ;
    #     le disque s'eteint
    a = m.anim('mort', 3.0, 'hold')
    chancelle = M(tient, {'torse': (-14, 10, 8), 'tete': (-20, 10, 0), 'bras_droit': (20, 0, 30), 'bras_gauche': (20, 0, -20)}, legs((-10, 10, 0), (10, 0, 0)))
    genoux = M(legs((0, -90, 70), (0, -90, 70)), {'torse': (20, 0, 0), 'tete': (24, 0, 0), 'bras_gauche': (60, 0, -10), 'avant_bras_gauche': (20, 0, 0),
                                                  'main_gauche': (-70, 0, 0), 'bras_droit': (10, 0, 20), 'khopesh': (-90, 0, 0), 'pagne_avant': (70, 0, 0),
                                                  'pagne_arriere': (-50, 0, 0), 'cape_bas': (-15, 0, 0)})
    effondre = M(legs((10, -90, 70), (10, -90, 70)), {'torse': (75, 0, 8), 'tete': (10, 25, 10), 'bras_gauche': (10, 0, -35), 'avant_bras_gauche': (20, 0, 0),
                                                     'main_gauche': (-60, 0, 0), 'bras_droit': (30, 0, 40), 'khopesh': (-90, 0, 0), 'pagne_avant': (0, 0, 0),
                                                     'pagne_arriere': (-30, 0, 0), 'cape': (-12, 0, 0), 'cape_bas': (8, 0, 0), 'pan_droit': (-30, 0, 0), 'pan_gauche': (-30, 0, 0)})
    P(a, [(0, tient), (0.4, chancelle), (1.0, genoux), (1.5, M(genoux, {'torse': (-6, 0, 0)})), (2.2, effondre), (2.35, M(effondre, {'tete': (10, 0, 0)})),
          (2.5, effondre), (3.0, effondre)], bones=ALL)
    P(a, [(0, {}), (0.4, {}), (1.0, {'bassin': (0, -20, 0)}), (2.2, {'bassin': (0, -21, 0)}), (3.0, {'bassin': (0, -21, 0)})], 'position', bones=['bassin'])
    disc(a, [(0, {'disque': SC(1)}), (0.4, {'disque': SC(1.2)}), (1.5, {'disque': SC(0.7)}), (2.5, {'disque': SC(0.15)}), (3.0, {'disque': SC(0.05)})])
    P(a, [(0, {'ame': SC(1)}), (0.4, {'ame': SC(1.3)}), (2.0, {'ame': SC(0.3)}), (3.0, {'ame': SC(0.1)})], 'scale', bones=['ame'])
