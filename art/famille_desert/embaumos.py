# -*- coding: utf-8 -*-
"""Embaumos : pretre embaumeur squelette de la famille des squelettes du desert. Squelette voute, emmaillote de bandelettes
de lin sali, longue robe dechiquetee, coiffe rayee de lapis et de bronze dont les pans tombent sur les epaules, crosse de
bronze a crochet coiffee d'une gemme d'ame, vase canope dans la main gauche. Soutien de la famille. Attaques : coup de
crosse (le crochet ramene la cible vers lui), bandelettes (projectile qui entrave), vase canope (lance en cloche, eclate
en nuage de poussiere maudite), rituel d'embaumement (cercle de glyphes : soigne et protege les squelettes proches)."""
import math

import entity_kit as ek
from entity_kit import stamp, tatter
from style import (C, GLOW, OS, OS_FENDU, OS_SOMBRE, BRONZE, BRONZE_SOMBRE, LIN, AME, LAPIS, teeth, gold_band, soul_tip, vertebra, wraps)

KEY = 'embaumos'
TITLE = 'Embaumos'
CLS = 'Embaumos'
ENTITY_CLASS = 'EmbaumosEntity'
VISIBLE_BOX = (0.9, 2.1, 0)
VIEW_SCALE = 5.5
SHEET_SCALE = 3.2
GIF_SCALE = 3.2
NOMS = ('Embaumos', 'Embaumos')
SONS = {
    'crosse': (2, "L'Embaumos frappe de sa crosse", 'Embaumos swings its crook'),
    'bandelettes': (1, 'Des bandelettes fusent', 'Bandages lash out'),
    'entrave': (1, 'Des bandelettes enserrent', 'Bandages bind'),
    'jarre': (1, "L'Embaumos lance un vase canope", 'Embaumos throws a canopic jar'),
    'eclat': (1, 'Un vase canope se brise', 'A canopic jar shatters'),
    'rituel': (1, "L'Embaumos psalmodie", 'Embaumos chants'),
    'soin': (1, 'Les os se ressoudent', 'Bones mend'),
    'pas': (4, 'Une robe de lin traîne', 'Linen robes drag'),
    'cri': (2, "L'Embaumos gémit", 'Embaumos moans'),
    'mort': (1, "L'Embaumos se défait", 'Embaumos unravels'),
    'ambiance': (2, "L'Embaumos murmure", 'Embaumos murmurs'),
}
FRAPPES = {'crochet': 0.45, 'bandelettes': 0.6, 'jarre': 0.75, 'rituel': 1.2}

YEUX = stamp(['KK..KK', 'Kg..gK', 'KK..KK'], C, glow=GLOW, ay='t', dy=2)
NEZ = stamp(['.KK.', '..K.'], C, ay='t', dy=5)
BOUCHE = stamp(['WwWwWw', 'KKKKKK'], C, ay='b', dy=0)
COIFFE_FACE = stamp(['bbbbbbbbbb'] + ['b________b'] * 8, C, ay='t')


def stripes(f):
    """Coiffe rayee : bandes horizontales alternees lapis / bronze (sauf la face avant)."""
    if f.name == 'north':
        return
    for y in range(f.h):
        for x in range(f.w):
            f.px(x, y, (52, 89, 176) if (y // 2) % 2 == 0 else (208, 166, 58))


BRAS = ['bras_droit', 'avant_bras_droit', 'main_droite', 'bras_gauche', 'avant_bras_gauche', 'main_gauche']
JAMBES = ['jambe_droite', 'tibia_droit', 'pied_droit', 'jambe_gauche', 'tibia_gauche', 'pied_gauche']
TISSUS = ['robe_avant', 'robe_arriere', 'pan_droit', 'pan_gauche', 'bande_droite', 'bande_gauche']
HIDE_JAR = {'jarre': (0.01, 0.01, 0.01)}


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    ba = m.bone('bassin', (0, 30, 0), 'racine')
    m.cube(ba, 'bassin_cube', (-5, 28, -3), (10, 5, 6), OS_SOMBRE)
    m.cube(ba, 'ceinture', (-5.5, 31, -3.5), (11, 2, 7), BRONZE, deco={'sides': [gold_band]})
    ra = m.bone('robe_avant', (0, 31, -3.5), ba)
    m.cube(ra, 'robe_avant_cube', (-4.5, 6, -4), (9, 25, 1), LIN, deco={'*': [tatter(4, 2)], 'north': [wraps(4)]})
    m.cube(ra, 'robe_avant_bande', (-1.5, 18, -4.5), (3, 13, 1), LAPIS, deco={'north': [stamp(['b.b', '...', '.b.'], C)]})
    rr = m.bone('robe_arriere', (0, 31, 3.5), ba)
    m.cube(rr, 'robe_arriere_cube', (-5, 4, 3), (10, 27, 1), LIN, deco={'*': [tatter(4, 6)]})
    # torse voute, cage thoracique a demi emmaillotee, coeur d'ame
    to = m.bone('torse', (0, 33, 0), ba, rot=(12, 0, 0))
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
    m.cube(to, 'emmaillotage', (-5.5, 36, -5), (11, 5, 9), LIN, deco={'sides': [wraps(3)], 'up': [stamp(['_' * 11] * 9, C)]})
    m.cube(to, 'echarpe', (-6, 46, -5), (12, 2, 9), LIN, deco={'sides': [wraps(2)]}, inflate=0.1)
    m.cube(to, 'clavicules', (-6.5, 50, -2.5), (13, 2, 4), OS_FENDU)
    m.cube(to, 'pectoral', (-4, 47, -5.5), (8, 4, 1), BRONZE, deco={'north': [stamp(['bLLLLb', '.bLLb.', '..bb..'], C, ay='t')]})
    am = m.bone('ame', (0, 44, -1), to)
    m.cube(am, 'ame_coeur', (-2.5, 41.5, -3), (5, 5, 4), AME)
    # tete : crane, coiffe rayee a pans, cobra-gemme d'ame au front
    cou = m.bone('cou', (0, 51, 0), to, rot=(-10, 0, 0))
    m.cube(cou, 'cou_cube', (-1.5, 51, -1.5), (3, 3, 3), OS, deco={'*': [vertebra]})
    te = m.bone('tete', (0, 54, 0), cou)
    m.cube(te, 'crane', (-4, 54, -4.5), (8, 9, 8), OS_FENDU, deco={'north': [YEUX, NEZ]})
    m.cube(te, 'machoire', (-3, 52, -4.5), (6, 2, 6), OS_SOMBRE, deco={'north': [BOUCHE], 'sides': [teeth]})
    m.cube(te, 'coiffe', (-5, 57, -5), (10, 8, 10), LAPIS, deco={'sides': [stripes], 'north': [COIFFE_FACE]}, inflate=0.2)
    m.cube(te, 'coiffe_dos', (-4.5, 49, 3), (9, 9, 2), LAPIS, deco={'sides': [stripes]})
    m.cube(te, 'diademe', (-5.5, 60, -5.5), (11, 2, 1), BRONZE, deco={'north': [stamp(['b.b.bLb.b.b'], C)]})
    m.cube(te, 'gemme_front', (-1, 61, -6.5), (2, 3, 1), AME, deco={'*': [soul_tip]})
    for side, sx in (('droit', 1), ('gauche', -1)):
        p = m.bone(f'pan_{side}', (4 * sx, 57, -2), te)
        m.cube(p, f'pan_{side}_cube', ((3 if sx > 0 else -6), 45, -4), (3, 12, 4), LAPIS, deco={'sides': [stripes]}, share='pan_coiffe', mirror=sx < 0)
    # bras : bandelettes qui pendent des avant-bras ; main droite : crosse ; main gauche : vase canope
    for side, sx in (('droit', 1), ('gauche', -1)):
        fem = 'droite' if sx > 0 else 'gauche'
        b = m.bone(f'bras_{side}', (6.5 * sx, 49, 0), to)
        m.cube(b, f'bras_{side}_cube', (6.5 * sx - 1, 38, -1), (2, 11, 2), OS, share='bras', mirror=sx < 0)
        m.cube(b, f'bras_{side}_epaulette', (6.5 * sx - 2, 46, -2), (4, 4, 4), BRONZE_SOMBRE, deco={'sides': [gold_band]}, share='epaulette')
        ab = m.bone(f'avant_bras_{side}', (6.5 * sx, 38, 0), b)
        m.cube(ab, f'avant_bras_{side}_cube', (6.5 * sx - 1, 28, -1), (2, 10, 2), OS, share='avant_bras', mirror=sx < 0)
        m.cube(ab, f'avant_bras_{side}_bandes', (6.5 * sx - 1.5, 29, -1.5), (3, 8, 3), LIN, deco={'sides': [wraps(2)]}, share='bandes_bras')
        bd = m.bone(f'bande_{fem}', (6.5 * sx, 31, 1.5), ab)
        m.cube(bd, f'bande_{fem}_cube', (6.5 * sx - 1, 18, 1.5), (2, 13, 1), LIN, deco={'*': [tatter(3, 3 + sx)]}, share='bande_pendante', mirror=sx < 0)
        mn = m.bone(f'main_{fem}', (6.5 * sx, 28, 0), ab)
        m.cube(mn, f'main_{fem}_cube', (6.5 * sx - 1.5, 24, -1.5), (3, 4, 3), OS_SOMBRE, share='main', mirror=sx < 0)
    # crosse de bronze : hampe, crochet, gemme d'ame
    cr = m.bone('crosse', (6.5, 26, 0), 'main_droite')
    m.cube(cr, 'crosse_hampe', (6, 2, -0.5), (1, 40, 1), BRONZE_SOMBRE, deco={'sides': [gold_band]})
    m.cube(cr, 'crosse_poignee', (5.5, 22, -1), (2, 6, 2), LIN, deco={'sides': [wraps(2)]})
    m.cube(cr, 'crosse_haut', (5.5, 42, -1), (2, 3, 2), BRONZE)
    m.cube(cr, 'crosse_crochet', (5.5, 45, -1), (2, 2, 6), BRONZE)
    m.cube(cr, 'crosse_bout', (5.5, 41, 3), (2, 4, 2), BRONZE)
    m.cube(cr, 'crosse_gemme', (5, 46.5, -2.5), (3, 3, 3), AME)
    # vase canope (main gauche) : panse d'albatre, couvercle tete de chacal stylisee (bronze), lueur d'ame
    ja = m.bone('jarre', (-6.5, 25, -1), 'main_gauche')
    m.cube(ja, 'jarre_panse', (-9, 18, -3.5), (5, 7, 5), OS, deco={'sides': [stamp(['.....', 'LLLLL', '.b.b.'], C, ay='t', dy=1)]})
    m.cube(ja, 'jarre_col', (-8.5, 25, -3), (4, 1, 4), BRONZE)
    m.cube(ja, 'jarre_couvercle', (-8.5, 26, -3), (4, 3, 4), BRONZE, deco={'north': [stamp(['K..K', '.gg.'], C, glow=GLOW)]})
    m.cube(ja, 'jarre_oreilles', (-8.5, 29, -1.5), (4, 2, 1), BRONZE_SOMBRE)
    # jambes (sous la robe)
    for side, sx in (('droit', 1), ('gauche', -1)):
        fem = 'droite' if sx > 0 else 'gauche'
        j = m.bone(f'jambe_{fem}', (3 * sx, 29, 0), ba)
        m.cube(j, f'jambe_{fem}_cube', (3 * sx - 1.5, 16, -1.5), (3, 13, 3), OS, share='cuisse', mirror=sx < 0)
        t = m.bone(f'tibia_{side}', (3 * sx, 16, 0), j)
        m.cube(t, f'tibia_{side}_cube', (3 * sx - 1, 3, -1), (2, 13, 2), OS, share='tibia', mirror=sx < 0)
        m.cube(t, f'tibia_{side}_bandes', (3 * sx - 1.5, 3, -1.5), (3, 9, 3), LIN, deco={'sides': [wraps(2)]}, share='bandes_jambe')
        p = m.bone(f'pied_{side}', (3 * sx, 3, 0), t)
        m.cube(p, f'pied_{side}_cube', (3 * sx - 1.5, 0, -5), (3, 3, 7), OS_SOMBRE, share='pied', mirror=sx < 0)
    return m


COLORS = {'racine': 0, 'bassin': 1, 'torse': 1, 'ame': 5, 'tete': 2, 'cou': 2, 'crosse': 3, 'jarre': 3}


def animations(m):
    P, M, SC = ek.key_poses, ek.M, ek.SC
    L = 'linear'
    legs = ek.legs
    ALL = BRAS + JAMBES + ['torse', 'tete', 'crosse'] + TISSUS
    tient = {'bras_droit': (8, 0, 0), 'avant_bras_droit': (30, 0, 0), 'crosse': (-30, 0, 0), 'bras_gauche': (10, 0, 0), 'avant_bras_gauche': (40, 0, 0),
             'main_gauche': (-40, 0, 0)}

    # --- repos (3,2 s) : voute, respire, la crosse bat la mesure, il murmure (machoire de la tete), bandelettes au vent
    a = m.anim('repos', 3.2, 'loop')
    P(a, [(0, tient), (0.8, M(tient, {'torse': (3, 0, 2), 'tete': (6, 10, 0)})), (1.6, M(tient, {'tete': (-4, 0, 0), 'bras_droit': (4, 0, 0)})),
          (2.4, M(tient, {'torse': (3, 0, -2), 'tete': (6, -10, 0)})), (3.2, tient)], bones=ALL)
    ek.sway(a, ['bande_droite', 'bande_gauche', 'robe_arriere', 'pan_droit', 'pan_gauche'], 1.6, (12, 10, 4, 5, 5), axis=0, phase_step=0.2)
    P(a, [(0, {'ame': SC(1)}), (0.8, {'ame': SC(1.12)}), (1.6, {'ame': SC(1)}), (2.4, {'ame': SC(1.12)}), (3.2, {'ame': SC(1)})], 'scale', bones=['ame'])

    # --- marche (1,2 s) : pas traines, s'appuie sur la crosse, robe et bandelettes qui balancent
    a = m.anim('marche', 1.2, 'loop')
    frames = []
    for i in range(9):
        ph = i / 8
        s = math.sin(2 * math.pi * ph)
        c = math.cos(2 * math.pi * ph)
        fr = M(tient, legs((22 * s, -20 * max(0.0, -c) - 4, -6 * s), (-22 * s, -20 * max(0.0, c) - 4, 6 * s)),
               {'bras_droit': (-16 * s, 0, 0), 'bras_gauche': (10 * s, 0, 0), 'torse': (4, 5 * s, 0), 'tete': (-2, -5 * s, 0),
                'robe_avant': (-12 * s, 0, 0), 'robe_arriere': (10 * s + 8, 0, 0), 'bande_droite': (20 + 8 * s, 0, 0), 'bande_gauche': (20 + 8 * c, 0, 0),
                'crosse': (16 * s, 0, 0)})
        frames.append((1.2 * ph, fr, 'catmullrom'))
    P(a, frames, bones=ALL)
    P(a, [(1.2 * i / 8, {'bassin': (0, 0.8 * abs(math.sin(2 * math.pi * i / 8)), 0)}, 'catmullrom') for i in range(9)], 'position', bones=['bassin'])

    # --- crochet (0,9 s, frappe 0,45) : leve la crosse a deux mains, l'abat devant lui et tire le crochet vers soi
    a = m.anim('crochet', 0.9, 'once')
    leve = M({'bras_droit': (150, 0, -10), 'avant_bras_droit': (20, 0, 0), 'crosse': (20, 0, 0), 'bras_gauche': (130, 0, 20), 'torse': (-10, -20, 0),
              'tete': (-6, 20, 0)}, legs((-20, 10, 10), (16, -10, -6)))
    abat = M({'bras_droit': (60, 0, -10), 'avant_bras_droit': (10, 0, 0), 'crosse': (40, 0, 0), 'bras_gauche': (50, 0, 20), 'torse': (24, 14, 0),
              'tete': (10, -10, 0)}, legs((-30, 20, 10), (24, -14, -6)))
    tire = M({'bras_droit': (30, 0, -10), 'avant_bras_droit': (50, 0, 0), 'crosse': (-10, 0, 0), 'bras_gauche': (20, 0, 10), 'torse': (6, 20, 0)},
             legs((-10, 6, 4), (10, -6, -4)))
    P(a, [(0, tient), (0.3, leve), (0.45, abat, L), (0.6, tire), (0.9, tient)], bones=ALL)

    # --- bandelettes (1,2 s, frappe 0,6) : tend la main gauche, les bandelettes de son bras se deroulent et fusent
    a = m.anim('bandelettes', 1.2, 'once')
    arme = M(tient, {'bras_gauche': (40, 0, -30), 'avant_bras_gauche': (60, 0, 0), 'torse': (-6, 24, 0), 'tete': (0, -20, 0), 'bande_gauche': (60, 0, -30)})
    lance = M(tient, {'bras_gauche': (95, -20, 0), 'avant_bras_gauche': (0, 0, 0), 'main_gauche': (0, 0, 0), 'torse': (14, -20, 0), 'tete': (-6, 18, 0),
                      'bande_gauche': (-90, 0, 0)}, legs((-20, 10, 10), (20, -10, -6)))
    vib = [(0.32 + 0.06 * k, M(arme, {'bande_gauche': (60 + (10 if k % 2 else -10), 0, -30)}), L) for k in range(4)]
    P(a, [(0, tient), (0.3, arme)] + vib + [(0.55, arme), (0.6, lance, L), (0.8, lance), (1.2, tient)], bones=ALL)

    # --- jarre (1,3 s, frappe 0,75) : souleve le vase au-dessus de sa tete (l'ame bouillonne dedans) et le lance en cloche
    a = m.anim('jarre', 1.3, 'once')
    haut = M(tient, {'bras_gauche': (170, 0, -10), 'avant_bras_gauche': (20, 0, 0), 'main_gauche': (-20, 0, 0), 'torse': (-14, 0, 0), 'tete': (-20, 0, 0)},
             legs((10, -6, -4), (-20, 10, 10)))
    jet = M(tient, {'bras_gauche': (60, 0, -10), 'avant_bras_gauche': (0, 0, 0), 'main_gauche': (0, 0, 0), 'torse': (18, 0, 0), 'tete': (6, 0, 0)},
            legs((-24, 14, 10), (20, -10, -6)))
    P(a, [(0, tient), (0.45, haut), (0.65, M(haut, {'torse': (-6, 0, 0)})), (0.75, jet, L), (0.95, jet), (1.3, tient)], bones=ALL)
    P(a, [(0, {}), (0.74, {}), (0.75, HIDE_JAR, L), (1.15, HIDE_JAR), (1.3, {})], 'scale', bones=['jarre'])
    P(a, [(0, {'jarre': (0, 0, 0)}), (0.45, {'jarre': (0, 0, 0)}), (0.55, {'jarre': (0, 0.6, 0)}), (0.6, {'jarre': (0, 0, 0)}), (0.65, {'jarre': (0, 0.6, 0)}),
          (0.7, {'jarre': (0, 0, 0)}), (1.3, {'jarre': (0, 0, 0)})], 'position', bones=['jarre'])

    # --- rituel (2,2 s, frappe 1,2) : plante la crosse, ecarte les bras et psalmodie en se balancant ; au paroxysme il leve
    #     les bras au ciel, l'ame flamboie et le cercle s'embrase
    a = m.anim('rituel', 2.2, 'once')
    plante = M({'bras_droit': (60, 0, -10), 'avant_bras_droit': (20, 0, 0), 'crosse': (-80, 0, 0), 'bras_gauche': (20, 0, 50), 'avant_bras_gauche': (30, 0, 0),
                'torse': (16, 0, 0), 'tete': (10, 0, 0)})
    psalmodie = M({'bras_droit': (40, 0, -10), 'avant_bras_droit': (10, 0, 0), 'crosse': (-50, 0, 0), 'bras_gauche': (10, 0, 80), 'avant_bras_gauche': (0, 0, 0),
                   'torse': (-4, 0, 0), 'tete': (-10, 0, 0)}, legs((0, 0, 8), (0, 0, -8)))
    ciel = M({'bras_droit': (170, 0, -20), 'avant_bras_droit': (0, 0, 0), 'crosse': (0, 0, 0), 'bras_gauche': (170, 0, 20), 'avant_bras_gauche': (0, 0, 0),
              'torse': (-20, 0, 0), 'tete': (-30, 0, 0), 'bande_droite': (-40, 0, 20), 'bande_gauche': (-40, 0, -20), 'pan_droit': (-20, 0, 0),
              'pan_gauche': (-20, 0, 0)}, legs((0, 0, 10), (0, 0, -10)))
    sway = [(0.45 + 0.17 * k, M(psalmodie, {'torse': (0, 0, 8 if k % 2 else -8), 'tete': (0, 0, -8 if k % 2 else 8)})) for k in range(4)]
    P(a, [(0, tient), (0.3, plante)] + sway + [(1.1, M(ciel, {'torse': (6, 0, 0)})), (1.2, ciel, L), (1.6, ciel), (2.2, tient)], bones=ALL)
    P(a, [(0, {'ame': SC(1)}), (0.4, {'ame': SC(1.15)}), (1.1, {'ame': SC(1.4)}), (1.2, {'ame': SC(1.6)}, L), (1.6, {'ame': SC(1.3)}), (2.2, {'ame': SC(1)})],
      'scale', bones=['ame'])

    # --- degats (0,45 s)
    a = m.anim('degats', 0.45, 'once')
    choc = M(tient, {'torse': (-16, 8, 6), 'tete': (-18, -10, 8), 'bras_gauche': (-10, 0, -20), 'bras_droit': (-14, 0, 24), 'bande_droite': (30, 0, 0)})
    P(a, [(0, tient), (0.07, choc, L), (0.2, M(choc, {'torse': (6, 0, -4)})), (0.45, tient)], bones=ALL)
    P(a, [(0, {'ame': SC(1)}), (0.07, {'ame': SC(0.7)}, L), (0.2, {'ame': SC(1.2)}), (0.45, {'ame': SC(1)})], 'scale', bones=['ame'])

    # --- mort (2,0 s, figee) : laisse tomber le vase, se cramponne a sa crosse, s'affaisse a genoux puis s'effondre sur le cote
    a = m.anim('mort', 2.0, 'hold')
    genoux = M(legs((-90, 90, 0), (-90, 90, 0)), {'torse': (20, 0, 0), 'tete': (24, 0, 0), 'bras_droit': (60, 0, -10), 'crosse': (-60, 0, 0),
                                                  'bras_gauche': (10, 0, -10), 'robe_avant': (80, 0, 0), 'robe_arriere': (-55, 0, 0)})
    affale = M(legs((-90, 90, 0), (-90, 90, 0)), {'torse': (60, 0, 30), 'tete': (20, 30, 20), 'bras_droit': (140, 0, 10), 'crosse': (60, 0, 40),
                                                  'bras_gauche': (150, 0, -40), 'robe_avant': (80, 0, 0), 'robe_arriere': (-60, 0, 0), 'bande_droite': (-30, 0, 0)})
    P(a, [(0, tient), (0.5, genoux), (0.8, M(genoux, {'torse': (-4, 0, 0)})), (1.3, affale), (1.45, M(affale, {'tete': (10, 20, 10)})), (1.6, affale),
          (2.0, affale)], bones=ALL)
    P(a, [(0, {}), (0.5, {'bassin': (0, -16, 0)}), (1.3, {'bassin': (0, -18, -2)}), (2.0, {'bassin': (0, -18, -2)})], 'position', bones=['bassin'])
    P(a, [(0, {}), (0.2, {}), (0.3, HIDE_JAR, L), (2.0, HIDE_JAR)], 'scale', bones=['jarre'])
    P(a, [(0, {'ame': SC(1)}), (0.4, {'ame': SC(1.3)}), (1.4, {'ame': SC(0.3)}), (2.0, {'ame': SC(0.15)})], 'scale', bones=['ame'])
