# -*- coding: utf-8 -*-
"""Sablarcos : archer squelette des dunes, de la famille des squelettes du desert. Squelette elance drape d'un capuchon et
d'une echarpe de lin sali qui flottent au vent, cage thoracique ou brule l'ame, carquois de bronze sur le dos, grand arc
d'os a lames de bronze. Garde ses distances. Attaques : tir de fleche d'os, volee en cloche (pluie de fleches sur un
cercle annonce au sol), fleche d'ame percante chargee, jet de sable au visage et saut en arriere quand on l'approche."""
import entity_kit as ek
from entity_kit import stamp, tatter
from style import (P_OS, P_AME, P_LIN, C, GLOW, OS, OS_FENDU, OS_SOMBRE, BRONZE, BRONZE_SOMBRE, LIN, AME, CREUX,
                   teeth, gold_band, soul_tip, vertebra, wraps)

KEY = 'sablarcos'
TITLE = 'Sablarcos'
CLS = 'Sablarcos'
ENTITY_CLASS = 'SablarcosEntity'
VISIBLE_BOX = (0.8, 2.0, 0)
VIEW_SCALE = 5.5
SHEET_SCALE = 3.2
GIF_SCALE = 3.2
NOMS = ('Sablarcos', 'Sablarcos')
SONS = {
    'bander': (1, "Le Sablarcos bande son arc", 'Sablarcos draws its bow'),
    'tir': (2, 'Une flèche d\'os siffle', 'A bone arrow whistles'),
    'impact': (2, "Une flèche d'os se brise", 'A bone arrow shatters'),
    'volee': (1, 'Une volée de flèches monte au ciel', 'A volley rises'),
    'pluie': (1, 'Des flèches pleuvent', 'Arrows rain down'),
    'charge': (1, "L'âme se concentre sur la flèche", 'A soul arrow charges'),
    'percante': (1, "Une flèche d'âme fend l'air", 'A soul arrow pierces'),
    'sable': (1, 'Du sable est projeté', 'Sand is thrown'),
    'pas': (4, 'Des os foulent le sable', 'Bones tread on sand'),
    'cri': (2, 'Le Sablarcos est touché', 'Sablarcos hurts'),
    'mort': (1, 'Le Sablarcos tombe en poussière', 'Sablarcos crumbles'),
    'ambiance': (2, 'Le Sablarcos cliquette', 'Sablarcos rattles'),
}
FRAPPES = {'tir': 0.55, 'volee': 1.05, 'percante': 1.3, 'sable': 0.35}

YEUX = stamp(['KK..KK', 'Kg..gK', 'KK..KK'], C, glow=GLOW, ay='t', dy=2)
NEZ = stamp(['.KK.', '..K.'], C, ay='t', dy=5)
BOUCHE = stamp(['WwWwWw', 'KKKKKK'], C, ay='b', dy=0)
# capuchon : face avant ouverte (le visage du crane se voit), lisere de bronze
CAPUCHE_FACE = stamp(['bbbbbbbbbbbb'] + ['b__________b'] * 9 + ['b__________b'], C, ay='t')

BRAS = ['bras_droit', 'avant_bras_droit', 'main_droite', 'bras_gauche', 'avant_bras_gauche', 'main_gauche']
JAMBES = ['jambe_droite', 'tibia_droit', 'pied_droit', 'jambe_gauche', 'tibia_gauche', 'pied_gauche']
TISSUS = ['echarpe_1', 'echarpe_2', 'pagne_avant', 'pagne_arriere']
ARC = ['arc', 'arc_haut', 'arc_bas']


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    ba = m.bone('bassin', (0, 30, 0), 'racine')
    m.cube(ba, 'bassin_cube', (-5, 28, -3), (10, 5, 6), OS_SOMBRE, deco={'north': [stamp(['K..K', '.KK.'], C)]})
    m.cube(ba, 'ceinture', (-5.5, 31, -3.5), (11, 2, 7), BRONZE, deco={'sides': [gold_band]})
    pa = m.bone('pagne_avant', (0, 30, -3.5), ba)
    m.cube(pa, 'pagne_avant_cube', (-3.5, 20, -4), (7, 10, 1), LIN, deco={'*': [tatter(3, 1)], 'sides': [wraps(3)]})
    pr = m.bone('pagne_arriere', (0, 30, 3.5), ba)
    m.cube(pr, 'pagne_arriere_cube', (-4, 18, 3), (8, 12, 1), LIN, deco={'*': [tatter(3, 4)]})
    # torse : colonne lombaire, cage thoracique ajouree (anneaux de cotes), sternum, coeur d'ame
    to = m.bone('torse', (0, 33, 0), ba)
    m.cube(to, 'lombaires', (-1.5, 33, -0.5), (3, 6, 3), OS, deco={'*': [vertebra]})
    m.cube(to, 'colonne', (-1, 39, 1.5), (2, 12, 2), OS, deco={'*': [vertebra]})
    m.cube(to, 'sternum', (-1, 41, -4.5), (2, 9, 1), OS)
    for i in range(4):
        y = 40 + 3 * i
        w = 5 if i in (1, 2) else 4
        m.cube(to, f'cote_{i}_d', (1, y, -4.5), (w, 1, 1), OS, share=f'cote_av_{w}')
        m.cube(to, f'cote_{i}_g', (-1 - w, y, -4.5), (w, 1, 1), OS, share=f'cote_av_{w}', mirror=True)
        m.cube(to, f'cote_{i}_flanc_d', (w + 0.5, y, -4.5), (1, 1, 7), OS, share='cote_flanc')
        m.cube(to, f'cote_{i}_flanc_g', (-w - 1.5, y, -4.5), (1, 1, 7), OS, share='cote_flanc', mirror=True)
        m.cube(to, f'cote_{i}_dos', (-w - 0.5, y, 2.5), (2 * w + 1, 1, 1), OS_SOMBRE, share=f'cote_dos_{w}')
    m.cube(to, 'clavicules', (-6.5, 50, -2.5), (13, 2, 4), OS_FENDU)
    am = m.bone('ame', (0, 45, -1), to)
    m.cube(am, 'ame_coeur', (-2.5, 42.5, -3), (5, 5, 4), AME)
    # carquois de bronze sur le dos, fleches empennees qui depassent
    cq = m.bone('carquois', (0, 44, 4), to, rot=(0, 0, 22))
    m.cube(cq, 'carquois_cube', (-2, 36, 3.5), (4, 13, 4), BRONZE_SOMBRE, deco={'sides': [gold_band]})
    for k, (x, z) in enumerate(((-1, 4.5), (0.5, 5.5), (-0.5, 6))):
        m.cube(cq, f'carquois_fleche_{k}', (x - 0.5, 49, z - 0.5), (1, 4, 1), OS, share='fleche_tige')
        m.cube(cq, f'carquois_plume_{k}', (x - 0.5, 53, z - 1), (1, 3, 2), AME, deco={'*': [soul_tip]}, share='fleche_plume')
    # cou, tete (crane + capuchon de lin + echarpe)
    cou = m.bone('cou', (0, 51, 0), to)
    m.cube(cou, 'cou_cube', (-1.5, 51, -1.5), (3, 3, 3), OS, deco={'*': [vertebra]})
    te = m.bone('tete', (0, 54, 0), cou)
    m.cube(te, 'crane', (-4, 54, -4.5), (8, 9, 8), OS_FENDU, deco={'north': [YEUX, NEZ]})
    m.cube(te, 'machoire', (-3, 52, -4.5), (6, 2, 6), OS_SOMBRE, deco={'north': [BOUCHE], 'sides': [teeth]})
    m.cube(te, 'capuche', (-5, 53.5, -5), (10, 11, 10), LIN, deco={'north': [CAPUCHE_FACE], 'down': [stamp(['_' * 10] * 10, C)],
                                                                  'sides': [wraps(4)]}, inflate=0.2)
    e1 = m.bone('echarpe_1', (2, 54, 4.5), te, rot=(12, 0, 0))
    m.cube(e1, 'echarpe_1_cube', (0.5, 44, 4.5), (4, 10, 1), LIN, deco={'*': [tatter(2, 2)]})
    e2 = m.bone('echarpe_2', (-2.5, 54, 4.5), te, rot=(8, 0, 0))
    m.cube(e2, 'echarpe_2_cube', (-4.5, 47, 4.5), (3, 7, 1), LIN, deco={'*': [tatter(2, 7)]})
    # bras (main gauche : l'arc ; main droite : la fleche qu'on encoche)
    for side, sx in (('droit', 1), ('gauche', -1)):
        fem = 'droite' if sx > 0 else 'gauche'
        b = m.bone(f'bras_{side}', (6.5 * sx, 49, 0), to)
        m.cube(b, f'bras_{side}_cube', (6.5 * sx - 1, 38, -1), (2, 11, 2), OS, share='bras', mirror=sx < 0)
        m.cube(b, f'bras_{side}_epaulette', (6.5 * sx - 2, 47, -2), (4, 3, 4), BRONZE, share='epaulette')
        ab = m.bone(f'avant_bras_{side}', (6.5 * sx, 38, 0), b)
        m.cube(ab, f'avant_bras_{side}_cube', (6.5 * sx - 1, 28, -1), (2, 10, 2), OS, share='avant_bras', mirror=sx < 0)
        m.cube(ab, f'avant_bras_{side}_bandes', (6.5 * sx - 1.5, 30, -1.5), (3, 4, 3), LIN, deco={'sides': [wraps(2)]}, share='bandes_bras')
        mn = m.bone(f'main_{fem}', (6.5 * sx, 28, 0), ab)
        m.cube(mn, f'main_{fem}_cube', (6.5 * sx - 1.5, 24, -1.5), (3, 4, 3), OS_SOMBRE, share='main', mirror=sx < 0)
    # arc d'os tenu a la verticale dans la main gauche (lames de bronze, poignee de lin), bouts d'ame
    arc = m.bone('arc', (-6.5, 26, 0), 'main_gauche')
    m.cube(arc, 'arc_poignee', (-7, 23, -2.5), (1, 6, 2), LIN, inflate=0.25)
    ah = m.bone('arc_haut', (-6.5, 29, -1.5), arc, rot=(-10, 0, 0))
    m.cube(ah, 'arc_haut_cube', (-7, 29, -2), (1, 13, 1), OS, deco={'sides': [vertebra]}, share='branche')
    m.cube(ah, 'arc_haut_lame', (-7, 33, -3), (1, 6, 1), BRONZE, share='lame_arc')
    m.cube(ah, 'arc_haut_bout', (-7, 42, -2), (1, 2, 1), AME, deco={'*': [soul_tip]}, share='bout_arc')
    ab_ = m.bone('arc_bas', (-6.5, 23, -1.5), arc, rot=(10, 0, 0))
    m.cube(ab_, 'arc_bas_cube', (-7, 10, -2), (1, 13, 1), OS, deco={'sides': [vertebra]}, share='branche')
    m.cube(ab_, 'arc_bas_lame', (-7, 13, -3), (1, 6, 1), BRONZE, share='lame_arc')
    m.cube(ab_, 'arc_bas_bout', (-7, 8, -2), (1, 2, 1), AME, deco={'*': [soul_tip]}, share='bout_arc')
    # fleche encochee (main droite) : visible quand il tire (echelle 0 au repos)
    fl = m.bone('fleche', (6.5, 25, 0), 'main_droite')
    m.cube(fl, 'fleche_tige', (6, 25, -15), (1, 1, 16), OS)
    m.cube(fl, 'fleche_pointe', (5.5, 24.5, -18), (2, 2, 3), AME, deco={'*': [soul_tip]})
    # jambes
    for side, sx in (('droit', 1), ('gauche', -1)):
        fem = 'droite' if sx > 0 else 'gauche'
        j = m.bone(f'jambe_{fem}', (3 * sx, 29, 0), ba)
        m.cube(j, f'jambe_{fem}_cube', (3 * sx - 1.5, 16, -1.5), (3, 13, 3), OS, share='cuisse', mirror=sx < 0)
        t = m.bone(f'tibia_{side}', (3 * sx, 16, 0), j)
        m.cube(t, f'tibia_{side}_cube', (3 * sx - 1, 3, -1), (2, 13, 2), OS, share='tibia', mirror=sx < 0)
        m.cube(t, f'tibia_{side}_bandes', (3 * sx - 1.5, 4, -1.5), (3, 5, 3), LIN, deco={'sides': [wraps(2)]}, share='bandes_jambe')
        p = m.bone(f'pied_{side}', (3 * sx, 3, 0), t)
        m.cube(p, f'pied_{side}_cube', (3 * sx - 1.5, 0, -5), (3, 3, 7), OS_SOMBRE, share='pied', mirror=sx < 0)
    return m


COLORS = {'racine': 0, 'bassin': 1, 'torse': 1, 'ame': 5, 'tete': 2, 'cou': 2, 'arc': 3, 'carquois': 3, 'fleche': 5}

HIDE = {'fleche': (0.01, 0.01, 0.01)}


def animations(m):
    P, M, SC = ek.key_poses, ek.M, ek.SC
    L = 'linear'
    legs = ek.legs

    # --- repos (3,2 s) : se balance d'un pied sur l'autre, l'echarpe flotte au vent, la tete scrute l'horizon
    a = m.anim('repos', 3.2, 'loop')
    P(a, [(0, {}), (0.8, {'torse': (2, 0, 2), 'tete': (0, 14, 0), 'bras_gauche': (4, 0, 0)}), (1.6, {'torse': (0, 0, 0), 'tete': (4, 0, 0)}),
          (2.4, {'torse': (2, 0, -2), 'tete': (0, -14, 0), 'bras_droit': (4, 0, 0)}), (3.2, {})], bones=['torse', 'tete', 'bras_gauche', 'bras_droit'])
    ek.sway(a, TISSUS, 1.6, (10, 8, 4, 5), axis=0, phase_step=0.2)
    P(a, [(0, {'fleche': HIDE['fleche']}), (3.2, {'fleche': HIDE['fleche']})], 'scale', bones=['fleche'])
    P(a, [(0, {'ame': SC(1)}), (0.8, {'ame': SC(1.12)}), (1.6, {'ame': SC(1)}), (2.4, {'ame': SC(1.12)}), (3.2, {'ame': SC(1)})], 'scale', bones=['ame'])

    # --- marche (1,0 s, boucle) : pas souple, bras opposes, l'arc oscille, echarpe au vent
    a = m.anim('marche', 1.0, 'loop')
    import math
    frames = []
    for i in range(9):
        ph = i / 8
        s = math.sin(2 * math.pi * ph)
        c = math.cos(2 * math.pi * ph)
        fr = M(legs((26 * s, -24 * max(0.0, -c) - 4, -6 * s), (-26 * s, -24 * max(0.0, c) - 4, 6 * s)),
               {'bras_droit': (-20 * s, 0, 0), 'bras_gauche': (20 * s, 0, 0), 'avant_bras_droit': (10, 0, 0), 'avant_bras_gauche': (10, 0, 0),
                'torse': (4, 4 * s, 0), 'tete': (-4, -4 * s, 0), 'echarpe_1': (24 + 6 * s, 0, 0), 'echarpe_2': (18 + 6 * c, 0, 0),
                'pagne_avant': (-10 * s, 0, 0), 'pagne_arriere': (10 * s + 6, 0, 0)})
        frames.append((ph, fr, 'catmullrom'))
    P(a, frames, bones=JAMBES + ['bras_droit', 'bras_gauche', 'avant_bras_droit', 'avant_bras_gauche', 'torse', 'tete'] + TISSUS)
    P(a, [(i / 8, {'bassin': (0, 1.0 * abs(math.sin(2 * math.pi * i / 8)), 0)}, 'catmullrom') for i in range(9)], 'position', bones=['bassin'])
    P(a, [(0, {'fleche': HIDE['fleche']}), (1.0, {'fleche': HIDE['fleche']})], 'scale', bones=['fleche'])

    # pose de tir (les autres poses de tir s'y AJOUTENT : M() somme les rotations) : bras gauche tendu devant (arc vertical), bras droit tire la corde jusqu'a la joue, buste de trois quarts
    vise = {'torse': (0, -28, 0), 'tete': (0, 28, 0), 'bras_gauche': (88, 28, 0), 'avant_bras_gauche': (0, 0, 0), 'arc': (-88, 0, 0),
            'bras_droit': (82, 34, 0), 'avant_bras_droit': (0, 0, -100), 'main_droite': (0, 0, 0), 'echarpe_1': (20, 0, 0), 'fleche': (-90, 0, 100)}
    tendu = {'arc_haut': (14, 0, 0), 'arc_bas': (-14, 0, 0)}
    jambes_tir = legs((-12, 6, 6), (14, -8, -6))

    # --- tir (1,1 s, frappe 0,55) : encoche, bande, lache ; recul du bras droit
    a = m.anim('tir', 1.1, 'once')
    lache = M(vise, {'bras_droit': (-12, 16, 0), 'avant_bras_droit': (0, 0, 60)})
    P(a, [(0, {}), (0.25, M(vise, jambes_tir, {'avant_bras_droit': (0, 0, -60)})), (0.5, M(vise, jambes_tir, tendu)), (0.55, M(lache, jambes_tir), L),
          (0.75, M(lache, jambes_tir)), (1.1, {})], bones=BRAS + ['torse', 'tete', 'arc', 'arc_haut', 'arc_bas', 'echarpe_1', 'fleche'] + JAMBES)
    P(a, [(0, HIDE), (0.1, HIDE), (0.15, {'fleche': SC(1)}), (0.54, {'fleche': SC(1)}), (0.55, HIDE, L), (1.1, HIDE)], 'scale', bones=['fleche'])

    # --- volee (1,9 s, frappe 1,05) : pointe l'arc vers le ciel, l'ame embrase la fleche, lache vers le haut
    a = m.anim('volee', 1.9, 'once')
    ciel = M(vise, {'torse': (14, 8, 0), 'tete': (30, -8, 0), 'bras_gauche': (62, -8, 0), 'bras_droit': (58, -4, 0)})
    P(a, [(0, {}), (0.4, M(ciel, legs((-14, 8, 6), (16, -10, -6)))), (1.0, M(ciel, tendu, legs((-14, 8, 6), (16, -10, -6)))),
          (1.05, M(ciel, {'bras_droit': (-16, 20, 0), 'avant_bras_droit': (0, 0, 50)}, legs((-14, 8, 6), (16, -10, -6))), L),
          (1.3, M(ciel, legs((-14, 8, 6), (16, -10, -6)))), (1.9, {})],
      bones=BRAS + ['torse', 'tete', 'arc', 'arc_haut', 'arc_bas', 'echarpe_1', 'fleche'] + JAMBES)
    P(a, [(0, HIDE), (0.2, HIDE), (0.3, {'fleche': SC(1)}), (0.8, {'fleche': SC(1.3)}), (1.04, {'fleche': SC(1.3)}), (1.05, HIDE, L), (1.9, HIDE)],
      'scale', bones=['fleche'])
    P(a, [(0, {'ame': SC(1)}), (0.9, {'ame': SC(1.35)}), (1.05, {'ame': SC(0.8)}, L), (1.9, {'ame': SC(1)})], 'scale', bones=['ame'])

    # --- percante (2,0 s, frappe 1,3) : genou a terre, bande tres longtemps (tremble), l'ame afflue, lache ; gros recul
    a = m.anim('percante', 2.0, 'once')
    genou = legs((-70, 100, -30), (60, 20, -70))
    base = M(vise, genou, tendu, {'torse': (10, 0, 0)})
    vib = [(0.6 + 0.1 * k, M(base, {'bras_droit': (0, 2 if k % 2 else -2, 0), 'tete': (0, 0, 2 if k % 2 else -2)}), L) for k in range(7)]
    recul = M(vise, genou, {'torse': (-8, -6, 0), 'bras_droit': (-16, 26, 0), 'avant_bras_droit': (0, 0, 70), 'bras_gauche': (8, 0, 0)})
    P(a, [(0, {}), (0.45, M(vise, genou, {'torse': (10, 0, 0)}))] + vib + [(1.28, base), (1.3, recul, L), (1.5, recul), (2.0, {})],
      bones=BRAS + ['torse', 'tete', 'arc', 'arc_haut', 'arc_bas', 'echarpe_1', 'fleche'] + JAMBES)
    P(a, [(0, {}), (0.45, {'bassin': (0, -9, 0)}), (1.5, {'bassin': (0, -9, 1.5)}), (2.0, {})], 'position', bones=['bassin'])
    P(a, [(0, HIDE), (0.3, HIDE), (0.4, {'fleche': SC(1)}), (1.2, {'fleche': SC(1.6)}), (1.29, {'fleche': SC(1.6)}), (1.3, HIDE, L), (2.0, HIDE)],
      'scale', bones=['fleche'])
    P(a, [(0, {'ame': SC(1)}), (1.2, {'ame': SC(1.5)}), (1.3, {'ame': SC(0.7)}, L), (2.0, {'ame': SC(1)})], 'scale', bones=['ame'])

    # --- sable (0,9 s, frappe 0,35) : pivote, balaie le sable du pied vers l'avant, puis saute en arriere
    a = m.anim('sable', 0.9, 'once')
    arme = M(legs((-30, 10, 0), (10, -20, 0)), {'torse': (-6, 20, 0), 'bras_droit': (-20, 0, 30), 'bras_gauche': (30, 0, -20)})
    coup = M(legs((-10, 0, 0), (70, -10, -20)), {'torse': (14, -10, 0), 'bras_droit': (60, 0, 40), 'avant_bras_droit': (0, 0, -20),
                                                 'bras_gauche': (-30, 0, -30), 'tete': (-10, 0, 0)})
    saut = M(legs((40, -60, 20), (30, -50, 20)), {'torse': (-14, 0, 0), 'bras_droit': (-40, 0, 40), 'bras_gauche': (-40, 0, -40),
                                                  'echarpe_1': (60, 0, 0), 'echarpe_2': (50, 0, 0), 'pagne_avant': (-30, 0, 0)})
    P(a, [(0, {}), (0.25, arme), (0.35, coup, L), (0.5, saut), (0.7, saut), (0.9, {})],
      bones=JAMBES + ['torse', 'tete', 'bras_droit', 'bras_gauche', 'avant_bras_droit'] + TISSUS)
    P(a, [(0, {}), (0.25, {'bassin': (0, -2, 0)}), (0.5, {'bassin': (0, 3, 4)}), (0.7, {'bassin': (0, 1, 2)}), (0.9, {})], 'position', bones=['bassin'])
    P(a, [(0, HIDE), (0.9, HIDE)], 'scale', bones=['fleche'])

    # --- degats (0,45 s) : la cage encaisse, la tete part en arriere, l'arc s'ecarte
    a = m.anim('degats', 0.45, 'once')
    choc = {'torse': (-14, 8, 6), 'tete': (-18, -10, 8), 'bras_gauche': (-10, 0, -20), 'bras_droit': (-14, 0, 24), 'echarpe_1': (30, 0, 0)}
    P(a, [(0, {}), (0.07, choc, L), (0.2, M(choc, {'torse': (6, 0, -4)})), (0.45, {})], bones=['torse', 'tete', 'bras_gauche', 'bras_droit', 'echarpe_1'])
    P(a, [(0, HIDE), (0.45, HIDE)], 'scale', bones=['fleche'])
    P(a, [(0, {'ame': SC(1)}), (0.07, {'ame': SC(0.7)}, L), (0.2, {'ame': SC(1.2)}), (0.45, {'ame': SC(1)})], 'scale', bones=['ame'])

    # --- mort (2,0 s, figee) : lache l'arc, tombe a genoux, puis le buste s'effondre en avant, le crane roule
    a = m.anim('mort', 2.0, 'hold')
    genoux = M(legs((-90, 90, 0), (-90, 90, 0)), {'torse': (10, 0, 0), 'tete': (20, 0, 0), 'bras_droit': (10, 0, 10), 'bras_gauche': (10, 0, -10),
                                                  'arc': (40, 0, 0)})
    affale = M(legs((-90, 90, 0), (-90, 90, 0)), {'torse': (70, 0, 0), 'tete': (30, 30, 20), 'bras_droit': (150, 0, 30), 'bras_gauche': (160, 0, -40),
                                                  'avant_bras_droit': (-20, 0, 0), 'arc': (80, 0, 0), 'echarpe_1': (-40, 0, 0), 'pagne_arriere': (30, 0, 0)})
    P(a, [(0, {}), (0.5, genoux), (0.75, M(genoux, {'torse': (-4, 0, 0)})), (1.3, affale), (1.45, M(affale, {'tete': (24, 40, 30)})), (1.6, affale),
          (2.0, affale)], bones=BRAS + JAMBES + ['torse', 'tete', 'arc'] + TISSUS)
    P(a, [(0, {}), (0.5, {'bassin': (0, -16, 0)}), (1.3, {'bassin': (0, -18, -2)}), (2.0, {'bassin': (0, -18, -2)})], 'position', bones=['bassin'])
    P(a, [(0, HIDE), (2.0, HIDE)], 'scale', bones=['fleche'])
    P(a, [(0, {'ame': SC(1)}), (0.4, {'ame': SC(1.3)}), (1.4, {'ame': SC(0.3)}), (2.0, {'ame': SC(0.15)})], 'scale', bones=['ame'])
