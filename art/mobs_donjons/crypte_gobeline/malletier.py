# -*- coding: utf-8 -*-
"""Malletier : malle mimique de la Crypte Gobeline. Une malle de voyage gobeline, planches cerclees de fer, cadenas,
un chiffon rouge coince sous le couvercle ; elle attend parmi le butin. Mais sous le couvercle il y a des crocs jaunes, une
langue, deux yeux d'or poses sur un tas de pieces, et elle se dresse sur quatre os de jambe voles a l'ossuaire.

Attaques : morsure (bondit, le couvercle claque), langue (fouette a 6 blocs et ramene sa proie), tresor (se cabre et vomit
une gerbe de pieces brulantes qui retombent en pluie autour d'elle)."""
import entity_kit as ek
from entity_kit import stamp
from style import C, BOIS_MALLE, FER, OS, DENT_M as DENT, LANGUE, GENCIVE, OR, OEIL_M, TOILE_ROUGE, CUIR

KEY = 'malletier'
TITLE = 'Malletier'
CLS = 'Malletier'
ENTITY_CLASS = 'MalletierEntity'
VISIBLE_BOX = (1.0, 1.2, 0)
VIEW_SCALE = 6.0
SHEET_SCALE = 4.0
GIF_SCALE = 4.0
NOMS = ('Malletier', 'Trunk Mimic')
SONS = {
    'pas': (4, 'Des os de jambe claquent sur la pierre', 'Bony legs clatter'),
    'grince': (2, 'Le couvercle de la malle grince', 'The trunk lid creaks'),
    'morsure': (2, 'Le Malletier mord', 'The Trunk Mimic bites'),
    'claque': (2, 'Le couvercle claque', 'The lid slams'),
    'langue': (1, 'Une langue fouette l’air', 'A tongue lashes out'),
    'happe': (1, 'La langue ramene sa proie', 'The tongue reels its prey in'),
    'tresor': (1, 'Le Malletier vomit son trésor', 'The Trunk Mimic spews its hoard'),
    'pieces': (3, 'Des pièces pleuvent', 'Coins rain down'),
    'grogne': (2, 'Le Malletier grogne', 'The Trunk Mimic growls'),
    'cri': (2, 'Le Malletier glapit', 'The Trunk Mimic yelps'),
    'mort': (1, 'La malle s’effondre', 'The trunk collapses'),
    'ambiance': (2, 'Des pièces tintent dans la malle', 'Coins jingle inside the trunk'),
}
FRAPPES = {'morsure': 0.45, 'langue': 0.55, 'tresor': 0.8}

PATTES = ['cuisse_ad', 'tibia_ad', 'cuisse_ag', 'tibia_ag', 'cuisse_pd', 'tibia_pd', 'cuisse_pg', 'tibia_pg']
LANGUE_OS = ['langue_0', 'langue_1', 'langue_2', 'langue_3']
SERRURE = stamp(['iii', 'iki', 'iki', 'iii'], C)
PUPILLE = stamp(['.EE.', 'EnnE', 'eEEe', '.ee.'], C, glow='Ee')


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 14, 0), 'racine')
    # caisse : fond plein, quatre parois (la gueule est l'interieur), bandes et coins de fer, serrure
    m.cube(co, 'fond', (-12, 13, -8), (24, 11, 16), BOIS_MALLE)
    m.cube(co, 'paroi_avant', (-12, 24, -8), (24, 3, 2), BOIS_MALLE)
    m.cube(co, 'paroi_arriere', (-12, 24, 6), (24, 3, 2), BOIS_MALLE)
    m.cube(co, 'paroi_droite', (-12, 24, -6), (2, 3, 12), BOIS_MALLE)
    m.cube(co, 'paroi_gauche', (10, 24, -6), (2, 3, 12), BOIS_MALLE)
    for k, x in enumerate((-8.5, 6.5)):
        m.cube(co, f'bande_{k}', (x, 12.5, -8.5), (2, 14, 17), FER, share='bande')
    for k, (x, z) in enumerate(((-12.5, -8.5), (9.5, -8.5), (-12.5, 5.5), (9.5, 5.5))):
        m.cube(co, f'coin_{k}', (x, 12.5, z), (3, 3, 3), FER, share='coin')
    m.cube(co, 'serrure', (-2, 20, -8.6), (4, 5, 1), FER, deco={'north': [SERRURE]})
    m.cube(co, 'sangle', (-12.5, 17, -8.6), (25, 2, 1), CUIR)
    # gueule : gencives, crocs du bas, tas de pieces, langue, deux yeux d'or sur pedoncules
    m.cube(co, 'gencive_bas', (-10, 25, -6.5), (20, 1, 2), GENCIVE)
    for k, x in enumerate((-9.5, -5.5, -1.5, 2.5, 6.5)):
        h = 4 if k in (0, 4) else 3
        m.cube(co, f'croc_bas_{k}', (x, 26, -7.5), (2, h, 1), DENT, share=f'croc_{h}')
    for k, (x, z) in enumerate(((-11.5, -3), (-11.5, 2), (10.5, -3), (10.5, 2))):
        m.cube(co, f'croc_cote_{k}', (x, 26, z), (1, 3, 2), DENT, share='croc_cote')
    m.cube(co, 'tas', (-10, 24, -5), (20, 2, 11), OR)
    m.cube(co, 'tas_haut', (-6, 26, 0), (12, 1, 6), OR)
    ye = m.bone('yeux', (0, 26, 3), co)
    for side, x in (('droit', -6), ('gauche', 2)):
        m.cube(ye, f'pedoncule_{side}', (x + 1.5, 26, 3.5), (1, 2, 1), GENCIVE, share='pedoncule')
        m.cube(ye, f'oeil_{side}', (x, 28, 2), (4, 4, 4), OEIL_M, deco={'north': [PUPILLE]}, share='oeil')
    lp = co
    for i, (w, h, ln) in enumerate(((6, 2, 5), (5, 2, 5), (4, 2, 5), (3, 1, 4))):
        z0 = 2 - 5 * i
        b = m.bone(f'langue_{i}', (0, 25.5, z0), lp)
        m.cube(b, f'langue_{i}_c', (-w / 2, 25, z0 - ln), (w, h, ln), LANGUE)
        lp = b
    # couvercle (pivot a l'arriere) : bombe, cercle de fer, crocs du haut, poignee, cadenas qui pend, chiffon coince
    cv = m.bone('couvercle', (0, 27, 8), co)
    m.cube(cv, 'couvercle_bloc', (-12.5, 27, -8.5), (25, 6, 17), BOIS_MALLE)
    m.cube(cv, 'couvercle_dome', (-11.5, 33, -7.5), (23, 2, 15), BOIS_MALLE)
    for k, x in enumerate((-8.5, 6.5)):
        m.cube(cv, f'bande_couvercle_{k}', (x, 26.5, -9), (2, 9, 18), FER, share='bande_couvercle')
    m.cube(cv, 'gencive_haut', (-10, 26, -6.5), (20, 1, 2), GENCIVE)
    for k, x in enumerate((-7.5, -3.5, 0.5, 4.5)):
        h = 4 if k in (1, 2) else 3
        m.cube(cv, f'croc_haut_{k}', (x, 27 - h, -7.5), (2, h, 1), DENT, share=f'croc_{h}')
    m.cube(cv, 'poignee', (-2, 30, -9.5), (4, 1, 1), FER)
    ca = m.bone('cadenas', (0, 28, -9.5), cv)
    m.cube(ca, 'cadenas_anse', (-1, 26, -10), (2, 2, 1), FER)
    m.cube(ca, 'cadenas_corps', (-1.5, 23, -10.5), (3, 3, 2), FER)
    ch = m.bone('chiffon', (9, 27, -8.5), cv)
    m.cube(ch, 'chiffon_c', (7, 22, -9), (4, 5, 1), TOILE_ROUGE)
    # quatre os de jambe : cuisse qui part en dehors, tibia qui redescend, genou noueux
    for name, sx, z in (('ad', -1, -5), ('ag', 1, -5), ('pd', -1, 5), ('pg', 1, 5)):
        x = 9 * sx
        cu = m.bone(f'cuisse_{name}', (x, 15, z), co, rot=(0, 0, -38 * sx))
        m.cube(cu, f'cuisse_{name}_os', (x - 1, 7, z - 1), (2, 8, 2), OS, share='femur')
        m.cube(cu, f'cuisse_{name}_tete', (x - 1.5, 13, z - 1.5), (3, 3, 3), OS, share='tete_femur')
        ti = m.bone(f'tibia_{name}', (x, 8, z), cu, rot=(0, 0, 66 * sx))
        m.cube(ti, f'tibia_{name}_genou', (x - 1.5, 6.5, z - 1.5), (3, 3, 3), OS, share='genou')
        m.cube(ti, f'tibia_{name}_os', (x - 1, -1, z - 1), (2, 8, 2), OS, share='tibia')
        m.cube(ti, f'tibia_{name}_pied', (x - 1.5, -2, z - 2), (3, 1, 3), OS, share='pied')
    return m


COLORS = {'racine': 0, 'corps': 1, 'couvercle': 2, 'langue_0': 3, 'yeux': 4, 'cuisse_ad': 5}


def animations(m):
    M, SC = ek.M, ek.SC
    L = 'linear'
    ALL = PATTES + LANGUE_OS + ['corps', 'couvercle', 'yeux', 'cadenas', 'chiffon']

    def S(base, d):
        out = dict(base)
        out.update(d)
        return out

    P = ek.key_poses
    # langue roulee au repos sur le tas de pieces
    roulee = {'langue_0': (8, 0, 0), 'langue_1': (30, 0, 0), 'langue_2': (50, 0, 0), 'langue_3': (60, 0, 0)}
    garde = S(roulee, {'couvercle': (0, 0, 0)})
    ferme = S(garde, {'cuisse_ad': (0, 0, -18), 'cuisse_ag': (0, 0, 18), 'cuisse_pd': (0, 0, -18), 'cuisse_pg': (0, 0, 18),
                      'tibia_ad': (0, 0, -20), 'tibia_ag': (0, 0, 20), 'tibia_pd': (0, 0, -20), 'tibia_pg': (0, 0, 20)})

    # --- repos (3 s) : accroupie comme une simple malle ; le couvercle s'entrouvre, les yeux epient, puis il se referme
    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, ferme), (1.3, ferme), (1.5, S(ferme, {'couvercle': (14, 0, 0), 'yeux': (-10, 8, 0)})), (1.9, S(ferme, {'couvercle': (12, 0, 0), 'yeux': (-10, -14, 0)})),
          (2.25, S(ferme, {'couvercle': (13, 0, 0), 'yeux': (-6, 6, 0)})), (2.4, ferme, L), (2.47, S(ferme, {'couvercle': (2, 0, 0)})), (3.0, ferme)], bones=ALL)
    P(a, [(0, {}), (1.3, {}), (2.4, {}), (2.47, {'corps': (0, -0.6, 0)}), (2.6, {}), (3.0, {})], 'position', bones=['corps'])
    ek.sway(a, ['cadenas'], 3.0, 5, axis=0)

    # --- marche (0,7 s) : trotte sur ses quatre os en diagonale, le couvercle bat, la langue pend
    a = m.anim('marche', 0.7, 'loop')
    fr = []
    import math
    for i in range(9):
        ph = 2 * math.pi * i / 8
        s1, s2 = math.sin(ph), math.sin(ph + math.pi)
        lift1, lift2 = max(0, math.cos(ph)) * 18, max(0, math.cos(ph + math.pi)) * 18
        fr.append((0.7 * i / 8, S(garde, {
            'cuisse_ad': (32 * s1, 0, -lift1), 'cuisse_pg': (32 * s1, 0, lift1), 'cuisse_ag': (32 * s2, 0, lift2), 'cuisse_pd': (32 * s2, 0, -lift2),
            'tibia_ad': (0, 0, -lift1 * 0.8), 'tibia_pg': (0, 0, lift1 * 0.8), 'tibia_ag': (0, 0, lift2 * 0.8), 'tibia_pd': (0, 0, -lift2 * 0.8),
            'couvercle': (10 + 8 * abs(math.sin(ph)), 0, 0), 'corps': (0, 0, 4 * math.sin(ph)), 'langue_0': (-10, 0, 0), 'langue_1': (12, 0, 0),
            'langue_2': (24 + 10 * math.sin(ph), 0, 0), 'langue_3': (20, 0, 0), 'cadenas': (-20 * math.sin(ph), 0, 0)}), 'catmullrom'))
    P(a, fr, bones=ALL)
    P(a, [(0.7 * i / 8, {'corps': (0, 1.0 * abs(math.sin(2 * math.pi * i / 8)), 0)}, 'catmullrom') for i in range(9)], 'position', bones=['corps'])

    # --- morsure (0,9 s, frappe 0,45) : se ramasse, la gueule s'ouvre en grand, bondit et claque
    a = m.anim('morsure', 0.9, 'once')
    ramasse = S(ferme, {'couvercle': (75, 0, 0), 'corps': (14, 0, 0), 'langue_0': (-20, 0, 0), 'langue_1': (-10, 0, 0), 'langue_2': (10, 0, 0), 'yeux': (-20, 0, 0),
                        'cuisse_pd': (-20, 0, -26), 'cuisse_pg': (-20, 0, 26)})
    bond = S(garde, {'couvercle': (0, 0, 0), 'corps': (-16, 0, 0), 'cuisse_ad': (40, 0, -10), 'cuisse_ag': (40, 0, 10), 'cuisse_pd': (-40, 0, -10), 'cuisse_pg': (-40, 0, 10),
                     'cadenas': (40, 0, 0)})
    P(a, [(0, garde), (0.3, ramasse), (0.38, S(ramasse, {'couvercle': (88, 0, 0)})), (0.45, bond, L), (0.52, S(bond, {'couvercle': (6, 0, 0)})), (0.62, S(bond, {'corps': (-4, 0, 0)})),
          (0.9, garde)], bones=ALL)
    P(a, [(0, {}), (0.3, {'corps': (0, -1.5, 2)}), (0.45, {'corps': (0, 3, -9)}, L), (0.6, {'corps': (0, 0, -10)}), (0.9, {})], 'position', bones=['corps'])

    # --- langue (1,3 s, frappe 0,55) : gueule ouverte, la langue jaillit droite, se tend, puis ramene en s'enroulant
    a = m.anim('langue', 1.3, 'once')
    ouvre = S(ferme, {'couvercle': (70, 0, 0), 'corps': (8, 0, 0), 'yeux': (-16, 0, 0), 'langue_0': (-14, 0, 0), 'langue_1': (0, 0, 0), 'langue_2': (0, 0, 0), 'langue_3': (0, 0, 0)})
    jaillit = S(ouvre, {'langue_0': (-4, 0, 0), 'couvercle': (80, 0, 0), 'corps': (2, 0, 0)})
    ramene = S(ouvre, {'langue_0': (-30, 0, 0), 'langue_1': (-40, 0, 0), 'langue_2': (-50, 0, 0), 'langue_3': (-40, 0, 0), 'corps': (14, 0, 0)})
    P(a, [(0, garde), (0.35, ouvre), (0.5, M(ouvre, {'corps': (4, 0, 0)})), (0.55, jaillit, L), (0.75, jaillit), (0.95, ramene), (1.08, S(garde, {'couvercle': (4, 0, 0)}), L),
          (1.3, garde)], bones=ALL)
    P(a, [(0, {}), (0.5, {'langue_0': (0, 0, 2)}), (0.55, {'langue_0': (0, 0, -6)}, L), (0.75, {'langue_0': (0, 0, -6)}), (0.95, {}), (1.3, {})], 'position', bones=['langue_0'])

    # --- tresor (1,6 s, frappe 0,8) : se cabre sur les pattes arriere, le couvercle s'ouvre a la volee, vomit sa gerbe de pieces
    a = m.anim('tresor', 1.6, 'once')
    cabre = S(ferme, {'corps': (38, 0, 0), 'couvercle': (40, 0, 0), 'cuisse_ad': (50, 0, -30), 'cuisse_ag': (50, 0, 30), 'tibia_ad': (0, 0, -30), 'tibia_ag': (0, 0, 30),
                      'cuisse_pd': (-30, 0, -20), 'cuisse_pg': (-30, 0, 20), 'yeux': (-30, 0, 0)})
    vomit = S(cabre, {'corps': (50, 0, 0), 'couvercle': (115, 0, 0), 'langue_0': (-40, 0, 0), 'langue_1': (-20, 0, 0), 'langue_2': (-10, 0, 0), 'langue_3': (10, 0, 0),
                      'yeux': (-40, 0, 0), 'cadenas': (60, 0, 0)})
    P(a, [(0, garde), (0.55, cabre), (0.7, S(cabre, {'corps': (32, 0, 0), 'couvercle': (20, 0, 0)})), (0.8, vomit, L)]
      + [(0.85 + 0.07 * k, M(vomit, {'corps': ((-1) ** k * 4, 0, (-1) ** k * 3)})) for k in range(5)]
      + [(1.3, S(ferme, {'couvercle': (30, 0, 0), 'corps': (-6, 0, 0)})), (1.42, S(ferme, {'couvercle': (2, 0, 0)}), L), (1.6, garde)], bones=ALL)
    P(a, [(0, {}), (0.55, {'corps': (0, 3, 3)}), (0.8, {'corps': (0, 5, 4)}), (1.2, {'corps': (0, 4, 3)}), (1.32, {'corps': (0, -1, 0)}, L), (1.6, {})], 'position', bones=['corps'])

    # --- degats (0,45 s) : le couvercle saute, la malle recule d'un pas
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, garde), (0.06, S(garde, {'couvercle': (28, 0, 0), 'corps': (-10, 0, 8), 'yeux': (10, 0, 0), 'cadenas': (-40, 0, 0)}), L), (0.2, S(garde, {'couvercle': (10, 0, 0)})),
          (0.27, garde, L), (0.45, garde)], bones=ALL)

    # --- mort (2 s, figee) : les jambes se derobent, la malle tombe sur le flanc, le couvercle pend, la langue sort
    a = m.anim('mort', 2.0, 'hold')
    flanc = S(garde, {'corps': (0, 0, 70), 'couvercle': (95, 0, 0), 'langue_0': (-40, 0, 0), 'langue_1': (20, 0, 0), 'langue_2': (30, 0, 0), 'langue_3': (20, 0, 0),
                      'yeux': (40, 0, 0), 'cuisse_ad': (20, 0, -70), 'cuisse_pd': (-20, 0, -70), 'cuisse_ag': (30, 0, 30), 'cuisse_pg': (-30, 0, 30),
                      'tibia_ag': (0, 0, -40), 'tibia_pg': (0, 0, -40), 'cadenas': (0, 0, -70), 'chiffon': (0, 0, -60)})
    P(a, [(0, garde), (0.25, S(garde, {'couvercle': (50, 0, 0), 'corps': (-10, 0, 0), 'yeux': (-30, 0, 0)})), (0.7, flanc, L), (0.8, M(flanc, {'corps': (0, 0, -6), 'couvercle': (10, 0, 0)})),
          (0.95, flanc), (2.0, flanc)], bones=ALL)
    P(a, [(0, {}), (0.25, {'corps': (0, 1, 0)}), (0.7, {'corps': (0, -6, 0)}, L), (2.0, {'corps': (0, -6, 0)})], 'position', bones=['corps'])
