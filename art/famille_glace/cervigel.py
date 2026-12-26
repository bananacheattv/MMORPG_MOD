# -*- coding: utf-8 -*-
"""Cervigel : cerf de givre de la famille des glaces. Grand cerf elance a la fourrure blanche bleutee, epaisse collerette
de meches au poitrail, raie dorsale sombre, cristaux de glace qui percent les epaules, ramure de bois sombre qui se change
en glace vive vers les pointes (andouillers de givre lumineux), yeux de givre, sabots fendus. Attaques : coup de bois en
arc (courte portee), charge tete baissee (moyenne portee, renverse), ruade de givre : il se cabre et frappe le sol, une
ligne de pics de glace jaillit vers la cible (longue portee)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import (P_GIVRE, C, GLOW, FOURRURE, FOURRURE_DOS, FOURRURE_SOMBRE, PEAU, GLACE, GIVRE, CORNE, SABOT, ARGENT,
                   eyes, fur, fringe, frost_top, crystal, frost_tip, silver_band, hoof)

KEY = 'cervigel'
TITLE = 'Cervigel'
CLS = 'Cervigel'
ENTITY_CLASS = 'CervigelEntity'
VISIBLE_BOX = (1.2, 2.4, 0)
VIEW_SCALE = 5.0
SHEET_SCALE = 3.0
GIF_SCALE = 3.0
NOMS = ('Cervigel', 'Cervigel')
# son : (variantes, sous-titre fr, sous-titre en)
SONS = {
    'bois': (2, 'Le Cervigel frappe de ses bois', 'Cervigel strikes with its antlers'),
    'grattement': (1, 'Le Cervigel gratte le sol', 'Cervigel paws the ground'),
    'charge': (1, 'Le Cervigel charge', 'Cervigel charges'),
    'choc': (2, 'Le Cervigel percute', 'Cervigel rams'),
    'cabre': (1, 'Le Cervigel se cabre', 'Cervigel rears'),
    'pics': (1, 'Des pics de glace jaillissent', 'Ice spikes erupt'),
    'brame': (1, 'Le Cervigel brame', 'Cervigel bellows'),
    'pas': (4, 'Des sabots crissent dans la neige', 'Hooves crunch in the snow'),
    'cri': (2, 'Le Cervigel gemit', 'Cervigel bleats'),
    'mort': (1, 'Le Cervigel se fige en glace', 'Cervigel freezes over'),
    'ambiance': (2, 'Le Cervigel souffle', 'Cervigel snorts'),
}
FRAPPES = {'coup_bois': 0.45, 'charge': 0.75, 'ruade': 0.95}

NARINES = stamp(['P.P', 'k.k'], C, ay='t', dy=1)

LEGS = ['avd', 'avg', 'ard', 'arg']
CUISSES = [f'jambe_{k}' for k in LEGS]
TIBIAS = [f'tibia_{k}' for k in LEGS]
PATTES = [f'patte_{k}' for k in LEGS]
OREILLES = ['oreille_droite', 'oreille_gauche']
BOIS = ['bois_droit', 'bois_gauche']
AV = ('jambe_avd', 'tibia_avd', 'patte_avd', 'jambe_avg', 'tibia_avg', 'patte_avg')
AR = ('jambe_ard', 'tibia_ard', 'patte_ard', 'jambe_arg', 'tibia_arg', 'patte_arg')


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    y = lambda v: v - 6          # corps abaisse de 6 px (pattes moins hautes)
    co = m.bone('corps', (0, y(40), 0), 'racine')
    # tronc, ventre, croupe, collerette du poitrail, raie dorsale
    m.cube(co, 'tronc', (-6, y(33), -14), (12, 13, 24), FOURRURE, deco={'sides': [fur()], 'up': [frost_top]})
    m.cube(co, 'ventre', (-5, y(31), -11), (10, 3, 18), FOURRURE_SOMBRE, deco={'sides': [fringe(2)]})
    m.cube(co, 'croupe', (-6.5, y(34), 8), (13, 12, 9), FOURRURE, deco={'sides': [fur()], 'up': [frost_top]})
    m.cube(co, 'raie', (-2, y(46), -13), (4, 1, 28), FOURRURE_DOS, deco={'up': [frost_top]})
    m.cube(co, 'collerette', (-7, y(30), -19), (14, 16, 8), FOURRURE, deco={'sides': [fur(), fringe(3)], 'up': [frost_top]})
    # cristaux de glace qui percent les epaules et le dos
    cr = m.bone('cristaux', (0, y(46), -6), co)
    for i, (x, z, w, h, rz) in enumerate(((-4, -11, 3, 7, 18), (1.5, -12, 3, 9, -12), (-1, -7, 2, 6, 6), (3, -6, 2, 5, -24), (-5, -4, 2, 4, 30))):
        m.cube(cr, f'cristal_{i}', (x, y(45), z), (w, h, w), GLACE, deco={'*': [crystal]}, rot=(8 if i % 2 else -8, 0, rz),
               origin=(x + w / 2, y(45), z + w / 2))
    # queue courte relevee, dessous blanc pur
    q = m.bone('queue', (0, y(45), 17), co, rot=(-35, 0, 0))
    m.cube(q, 'queue_cube', (-2, y(41), 16), (4, 5, 4), FOURRURE, deco={'sides': [fringe(1)]})
    # cou (penche en avant), criniere de givre, tete
    cou = m.bone('cou', (0, y(44), -16), co, rot=(-28, 0, 0))
    m.cube(cou, 'cou_cube', (-3.5, y(42), -20), (7, 16, 7), FOURRURE, deco={'sides': [fur()]})
    m.cube(cou, 'criniere', (-4.5, y(40), -22), (9, 11, 6), FOURRURE, deco={'sides': [fur(), fringe(3)]})
    m.cube(cou, 'collier', (-4, y(51), -20.5), (8, 2, 8), ARGENT, deco={'sides': [silver_band]}, inflate=0.1)
    te = m.bone('tete', (0, y(57), -17), cou, rot=(28, 0, 0))
    m.cube(te, 'crane', (-4.5, y(55), -25), (9, 8, 9), FOURRURE, deco={'north': [eyes(2, 3, 2)], 'up': [frost_top]})
    m.cube(te, 'museau', (-3, y(54), -33), (6, 6, 8), FOURRURE, deco={'north': [NARINES]})
    m.cube(te, 'truffe', (-2, y(57), -34), (4, 3, 1), PEAU)
    ma = m.bone('machoire', (0, y(54), -26), te)
    m.cube(ma, 'machoire_cube', (-2.5, y(52), -32.5), (5, 2, 7), FOURRURE_SOMBRE)
    for side, sx in (('droite', 1), ('gauche', -1)):
        b = m.bone(f'oreille_{side}', (4.5 * sx, y(61), -21), te, rot=(0, 0, -55 * sx))
        m.cube(b, f'oreille_{side}_cube', (4.5 * sx - 1.5, y(61), -21.5), (3, 6, 1), FOURRURE, share='oreille', mirror=sx < 0)
    # ramure : bois sombre a la base, glace vive vers les pointes, andouillers de givre
    for side, sx in (('droit', 1), ('gauche', -1)):
        b1 = m.bone(f'bois_{side}', (2.5 * sx, y(62), -21), te, rot=(14, 0, -18 * sx))
        m.cube(b1, f'bois_{side}_meule', (2.5 * sx - 1.5, y(62), -22.5), (3, 2, 3), CORNE, share='meule')
        m.cube(b1, f'bois_{side}_merrain', (2.5 * sx - 1, y(63), -22), (2, 9, 2), CORNE, share='merrain', mirror=sx < 0)
        m.cube(b1, f'bois_{side}_andouiller', (2.5 * sx - 0.5, y(65), -28), (1, 1, 6), CORNE, share='andouiller')
        m.cube(b1, f'bois_{side}_andouiller_pointe', (2.5 * sx - 0.5, y(65), -30), (1, 1, 2), GIVRE, deco={'*': [frost_tip]}, share='pointe_av')
        b2 = m.bone(f'bois2_{side}', (2.5 * sx, y(72), -21), b1, rot=(24, 0, -16 * sx))
        m.cube(b2, f'bois2_{side}_cube', (2.5 * sx - 1, y(72), -22), (2, 8, 2), GLACE, deco={'*': [crystal]}, share='bois2', mirror=sx < 0)
        m.cube(b2, f'bois2_{side}_dague', (2.5 * sx - 0.5, y(74), -27), (1, 1, 5), GLACE, share='dague')
        m.cube(b2, f'bois2_{side}_dague_pointe', (2.5 * sx - 0.5, y(74), -29), (1, 1, 2), GIVRE, deco={'*': [frost_tip]}, share='pointe_av')
        m.cube(b2, f'bois2_{side}_epois', (2.5 * sx + 0.5 * sx - 0.5, y(76), -21.5), (1, 5, 1), GLACE, rot=(0, 0, -30 * sx),
               origin=(2.5 * sx + 0.5 * sx, y(76), -21), deco={'*': [crystal]}, share='epois')
        b3 = m.bone(f'bois3_{side}', (2.5 * sx, y(80), -21), b2, rot=(-30, 0, 8 * sx))
        m.cube(b3, f'bois3_{side}_cube', (2.5 * sx - 1, y(80), -22), (2, 6, 2), GLACE, deco={'*': [crystal]}, share='bois3', mirror=sx < 0)
        m.cube(b3, f'bois3_{side}_pointe', (2.5 * sx - 0.5, y(86), -21.5), (1, 3, 1), GIVRE, deco={'*': [frost_tip]}, share='pointe_haut')
        m.cube(b3, f'bois3_{side}_fourche', (2.5 * sx - 0.5, y(83), -20), (1, 1, 4), GIVRE, deco={'*': [frost_tip]}, share='fourche')
    # pattes fines : cuisse, canon, paturon et sabot fendu (avant sous le poitrail, arriere sous la croupe, jarret replie)
    for k in LEGS:
        sx = 1 if k.endswith('d') else -1
        front = k.startswith('av')
        z = -11 if front else 11
        x = 4 * sx
        if front:
            j = m.bone(f'jambe_{k}', (x, 28, z), co)
            m.cube(j, f'jambe_{k}_cube', (x - 2, 16, z - 2), (4, 12, 4), FOURRURE, deco={'sides': [fur()]}, share='cuisse_av', mirror=sx < 0)
            t = m.bone(f'tibia_{k}', (x, 16, z), j)
            m.cube(t, f'tibia_{k}_cube', (x - 1, 5, z - 1), (2, 11, 2), FOURRURE_SOMBRE, share='canon', mirror=sx < 0)
            m.cube(t, f'tibia_{k}_bracelet', (x - 1.5, 12, z - 1.5), (3, 2, 3), ARGENT, deco={'sides': [silver_band]}, share='bracelet')
        else:
            j = m.bone(f'jambe_{k}', (x + 0.5 * sx, 32, z), co, rot=(-14, 0, 0))
            m.cube(j, f'jambe_{k}_cube', (x + 0.5 * sx - 2.5, 20, z - 3), (5, 12, 6), FOURRURE, deco={'sides': [fur()]}, share='cuisse_ar', mirror=sx < 0)
            t = m.bone(f'tibia_{k}', (x + 0.5 * sx, 20, z), j, rot=(30, 0, 0))
            m.cube(t, f'tibia_{k}_cube', (x + 0.5 * sx - 1, 6, z - 1), (2, 14, 2), FOURRURE_SOMBRE, share='canon_ar', mirror=sx < 0)
        px = x if front else x + 0.5 * sx
        p = m.bone(f'patte_{k}', (px, 5 if front else 6, z), t, rot=(0, 0, 0) if front else (-16, 0, 0))
        top = 5 if front else 6
        m.cube(p, f'patte_{k}_paturon', (px - 1, 3, z - 1), (2, top - 3, 2), FOURRURE_SOMBRE, share=f'paturon_{top}')
        m.cube(p, f'patte_{k}_sabot', (px - 1.5, 0, z - 2.5), (3, 3, 4), SABOT, deco={'sides': [hoof]}, share='sabot')
    return m


COLORS = {'racine': 0, 'corps': 1, 'cristaux': 5, 'cou': 3, 'tete': 2, 'machoire': 2, 'queue': 4, 'bois_droit': 5, 'bois_gauche': 5}


def animations(m):
    P, M, SC = ek.key_poses, ek.M, ek.SC
    L = 'linear'
    TOUT = CUISSES + TIBIAS + PATTES + ['corps', 'cou', 'tete', 'machoire', 'queue'] + OREILLES

    # --- repos (4 s) : respire, tourne la tete aux aguets, une oreille pivote, la queue tressaille, souffle par les naseaux
    a = m.anim('repos', 4.0, 'loop')
    P(a, [(0, {}), (1.0, {'tete': (4, 14, 0), 'cou': (2, 6, 0)}), (1.8, {'tete': (-6, 0, 0), 'cou': (-4, 0, 0)}),
          (2.6, {'tete': (4, -16, 2), 'cou': (2, -6, 0)}), (3.4, {'tete': (2, 0, 0)}), (4.0, {})], bones=['tete', 'cou'])
    P(a, [(0, {}), (2.0, {'corps': (0, 0.5, 0)}), (4.0, {})], 'position', bones=['corps'])
    P(a, [(0, {}), (0.9, {}), (1.0, {'oreille_droite': (0, -30, 10)}), (1.4, {'oreille_droite': (0, -30, 10)}), (1.6, {}),
          (2.9, {}), (3.0, {'oreille_gauche': (0, 30, -10)}), (3.3, {}), (4.0, {})], bones=OREILLES, interp=L)
    P(a, [(0, {}), (2.2, {}), (2.3, {'queue': (-20, 0, 0)}), (2.4, {}), (2.5, {'queue': (-15, 0, 0)}), (2.6, {}), (4.0, {})], bones=['queue'], interp=L)
    P(a, [(0, {}), (2.0, {'corps': (-1, 0, 0)}), (4.0, {})], bones=['corps'])

    # --- marche (0,8 s, boucle) : trot, pattes en diagonale, tete qui accompagne, cou tendu
    a = m.anim('marche', 0.8, 'loop')

    def gait(ph):
        out = {}
        for k, off in (('avd', 0.0), ('arg', 0.0), ('avg', 0.5), ('ard', 0.5)):
            s = math.sin(2 * math.pi * (ph + off))
            c = math.cos(2 * math.pi * (ph + off))
            front = k.startswith('av')
            out[f'jambe_{k}'] = (26 * s if front else 24 * s, 0, 0)
            out[f'tibia_{k}'] = ((-34 * max(0.0, c) if front else 30 * max(0.0, c)), 0, 0)
            out[f'patte_{k}'] = ((-12 * s if front else -10 * s), 0, 0)
        return out
    frames = []
    for i in range(9):
        ph = i / 8
        fr = M(gait(ph), {'corps': (1.5 * math.sin(4 * math.pi * ph), 0, 0), 'cou': (4 + 3 * math.sin(4 * math.pi * ph), 0, 0),
                          'tete': (-3 * math.sin(4 * math.pi * ph), 0, 0), 'queue': (-6, 0, 0)})
        frames.append((0.8 * ph, fr, 'catmullrom'))
    P(a, frames, bones=CUISSES + TIBIAS + PATTES + ['corps', 'cou', 'tete', 'queue'])
    P(a, [(0.8 * i / 8, {'corps': (0, 1.0 * abs(math.sin(2 * math.pi * i / 8)), 0)}, 'catmullrom') for i in range(9)], 'position', bones=['corps'])

    # --- coup de bois (0,9 s, frappe 0,45) : baisse la tete ramure en avant, l'arme sur le cote, balaie en arc et releve
    a = m.anim('coup_bois', 0.9, 'once')
    arme = M({'cou': (-12, 0, 0), 'tete': (-24, 28, -18), 'corps': (2, 10, 0), 'oreille_droite': (0, -30, 30), 'oreille_gauche': (0, 30, -30)},
             ek.legs((14, -10, 0), (-10, 6, 0), names=AV))
    balaie = M({'cou': (-16, 0, 0), 'tete': (-28, -36, 22), 'corps': (2, -12, 0), 'oreille_droite': (0, -30, 30), 'oreille_gauche': (0, 30, -30)},
               ek.legs((-12, 6, 0), (16, -12, 0), names=AV))
    P(a, [(0, {}), (0.3, arme), (0.45, balaie, L), (0.55, M(balaie, {'tete': (8, -6, 4)}), L), (0.9, {})], bones=TOUT)
    P(a, [(0, {}), (0.3, {'corps': (1, -1, 1)}), (0.45, {'corps': (-1, -1, -2)}, L), (0.9, {})], 'position', bones=['corps'])

    # --- charge (2,2 s, frappe 0,75 = depart) : gratte le sol deux fois, baisse la tete ramure pointee, galop, derapage
    a = m.anim('charge', 2.2, 'once')
    garde = {'cou': (-24, 0, 0), 'tete': (-30, 0, 0), 'corps': (-4, 0, 0), 'oreille_droite': (40, 0, 20), 'oreille_gauche': (40, 0, -20), 'queue': (-30, 0, 0)}
    gratte1 = M(garde, {'jambe_avd': (30, 0, 0), 'tibia_avd': (-50, 0, 0)})
    gratte2 = M(garde, {'jambe_avd': (-18, 0, 0), 'tibia_avd': (-10, 0, 0)})
    keys = [(0, {}), (0.18, gratte1), (0.3, gratte2, L), (0.45, gratte1), (0.57, gratte2, L), (0.72, garde)]
    for i in range(8):                                  # galop (0,75 -> 1,75)
        ph = i / 4
        g = gait(ph % 1.0)
        g = {k: (v[0] * 1.5, v[1], v[2]) for k, v in g.items()}
        keys.append((0.75 + 0.125 * i, M(garde, g, {'corps': (4 * math.sin(2 * math.pi * ph), 0, 0)}), L))
    derape = M(garde, ek.legs((-36, 10, 20), (-36, 10, 20), names=AV), ek.legs((30, -20, 0), (30, -20, 0), names=AR),
               {'corps': (-10, 0, 0), 'cou': (6, 0, 0), 'tete': (10, 0, 0)})
    keys += [(1.82, derape), (1.95, M(derape, {'corps': (-4, 0, 0)})), (2.2, {})]
    P(a, keys, bones=TOUT)
    P(a, [(0, {}), (0.72, {'corps': (0, -2, 0)}), (1.0, {'corps': (0, 0.5, -1)}), (1.75, {'corps': (0, 0.5, -1)}), (1.82, {'corps': (0, -3, 1)}),
          (2.2, {})], 'position', bones=['corps'])

    # --- ruade (1,8 s, frappe 0,95) : se cabre tres haut, pattes avant qui battent l'air, brame, puis abat les sabots ;
    #     le givre des cristaux s'embrase pendant la montee
    a = m.anim('ruade', 1.8, 'once')
    cabre = M({'corps': (42, 0, 0), 'cou': (-30, 0, 0), 'tete': (-8, 0, 0), 'machoire': (20, 0, 0), 'queue': (10, 0, 0),
               'oreille_droite': (30, 0, 20), 'oreille_gauche': (30, 0, -20)},
              ek.legs((60, -80, 10), (40, -60, 0), names=AV), ek.legs((-40, 10, 30), (-40, 10, 30), names=AR))
    bat = M(cabre, ek.legs((-30, 50, -10), (-20, 40, -10), names=AV))
    abat = M({'corps': (-10, 0, 0), 'cou': (-18, 0, 0), 'tete': (-20, 0, 0), 'machoire': (6, 0, 0), 'queue': (-20, 0, 0)},
             ek.legs((-24, 10, 14), (-24, 10, 14), names=AV), ek.legs((18, -14, 0), (18, -14, 0), names=AR))
    P(a, [(0, {}), (0.45, cabre), (0.6, bat), (0.75, cabre), (0.85, M(cabre, {'corps': (6, 0, 0)})), (0.95, abat, L),
          (1.1, M(abat, {'corps': (4, 0, 0), 'tete': (8, 0, 0)})), (1.8, {})], bones=TOUT)
    P(a, [(0, {}), (0.45, {'corps': (0, 8, 6)}), (0.85, {'corps': (0, 10, 7)}), (0.95, {'corps': (0, -3, -1)}, L), (1.1, {'corps': (0, -2, -1)}),
          (1.8, {})], 'position', bones=['corps'])
    P(a, [(0, {'cristaux': SC(1)}), (0.5, {'cristaux': SC(1.15)}), (0.9, {'cristaux': SC(1.3)}), (0.95, {'cristaux': SC(0.95)}, L),
          (1.3, {'cristaux': SC(1.05)}), (1.8, {'cristaux': SC(1)})], 'scale', bones=['cristaux'])

    # --- degats (0,45 s) : encaisse, rejette la tete, oreilles plaquees
    a = m.anim('degats', 0.45, 'once')
    choc = {'corps': (4, 0, -6), 'cou': (12, 0, 0), 'tete': (10, 14, 8), 'oreille_droite': (40, 0, 20), 'oreille_gauche': (40, 0, -20), 'queue': (-30, 0, 0)}
    P(a, [(0, {}), (0.07, choc, L), (0.2, M(choc, {'tete': (-12, -20, -10), 'corps': (0, 0, 8)})), (0.45, {})],
      bones=['corps', 'cou', 'tete', 'queue'] + OREILLES)

    # --- mort (2,0 s, figee) : les pattes avant flechissent, il s'agenouille, bascule sur le flanc, la tete retombe
    a = m.anim('mort', 2.0, 'hold')
    genoux = M(ek.legs((-10, 110, -20), (-10, 110, -20), names=AV), {'corps': (-16, 0, 0), 'cou': (-14, 0, 0), 'tete': (-10, 0, 0), 'machoire': (10, 0, 0)})
    flanc = M({'jambe_avd': (-40, 0, -10), 'jambe_ard': (50, 0, -10), 'jambe_avg': (-20, 0, 10), 'jambe_arg': (30, 0, 10),
               'tibia_avd': (40, 0, 0), 'tibia_ard': (-30, 0, 0), 'tibia_avg': (20, 0, 0), 'tibia_arg': (-20, 0, 0)},
              {'corps': (0, 0, 80), 'cou': (30, 0, -10), 'tete': (-20, 0, -20), 'machoire': (14, 0, 0), 'queue': (10, 20, 0),
               'oreille_droite': (40, 0, 10), 'oreille_gauche': (40, 0, -10)})
    P(a, [(0, {}), (0.5, genoux), (1.0, flanc), (1.15, M(flanc, {'tete': (8, 0, 0), 'corps': (0, 0, -5)})), (1.3, flanc), (2.0, flanc)], bones=TOUT)
    P(a, [(0, {}), (0.5, {'corps': (0, -12, 0)}), (1.0, {'corps': (-8, -24, 0)}), (2.0, {'corps': (-8, -24, 0)})], 'position', bones=['corps'])
    P(a, [(0, {'cristaux': SC(1)}), (0.6, {'cristaux': SC(1.2)}), (2.0, {'cristaux': SC(1.25)})], 'scale', bones=['cristaux'])
