# -*- coding: utf-8 -*-
"""Lanterneux : esprit de lanterne de la Mine d'Amethyste. Les mineurs brulaient de la poudre de geode dans leurs lampes ;
une lanterne oubliee au fond d'une galerie a garde sa flamme, et la flamme a garde quelqu'un. Lanterne de fer a quatre
vitres (la flamme d'amethyste les eclaire de l'interieur), chapeau a trois etages, anse ; un visage de spectre luit dans
la vitre avant ; deux bras d'ectoplasme aux doigts crochus et une queue de fumee qui se tord sous la lanterne.

Attaques : eblouissement (la flamme enfle, puis un eclair aveugle ceux qui la regardent), feux follets (trois petites
flammes qui cherchent leur cible), souffle (penche la lanterne et crache un jet de flamme d'amethyste)."""
import math

import entity_kit as ek
from style import (C, FER, FER_SOMBRE, FLAMME, VITRE, ECTO, ghost_face)

KEY = 'lanterneux'
TITLE = 'Lanterneux'
CLS = 'Lanterneux'
ENTITY_CLASS = 'LanterneuxEntity'
VISIBLE_BOX = (0.8, 1.5, 0)
VIEW_SCALE = 4.6
SHEET_SCALE = 3.2
GIF_SCALE = 3.2
NOMS = ('Lanterneux', 'Lanternwight')
SONS = {
    'flotte': (2, 'Une lanterne grince', 'A lantern creaks'),
    'charge': (1, 'La flamme du Lanterneux enfle', 'Lanternwight\'s flame swells'),
    'eclair': (1, 'Un éclair aveuglant', 'A blinding flash'),
    'follets': (1, 'Des feux follets s\'envolent', 'Wisps take flight'),
    'follet': (2, 'Un feu follet frappe', 'A wisp strikes'),
    'souffle': (1, 'Le Lanterneux crache sa flamme', 'Lanternwight breathes flame'),
    'murmure': (2, 'Le Lanterneux murmure', 'Lanternwight whispers'),
    'cri': (2, 'Le Lanterneux gémit', 'Lanternwight wails'),
    'mort': (1, 'La lanterne s\'éteint', 'The lantern goes out'),
    'ambiance': (2, 'Une flamme chuinte', 'A flame hisses'),
}
FRAPPES = {'eblouir': 1.0, 'follets': 0.7, 'souffle': 0.55}

QUEUE = ['queue_1', 'queue_2', 'queue_3', 'queue_4']
BRAS = ['bras_droit', 'avant_bras_droit', 'main_droit', 'bras_gauche', 'avant_bras_gauche', 'main_gauche']
VISAGE = ghost_face(['KKK....KKK', 'KAK....KAK', '.K......K.', '..........'])
BOUCHE = ghost_face(['KKKK', 'KkkK'])
Y = 12                                                             # tout est hausse : la queue ne passe pas sous les pieds


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 20 + Y, 0), 'racine')
    # la lanterne : socle, quatre montants, quatre vitres eclairees, chapeau a trois etages, cheminee, anse
    la = m.bone('lanterne', (0, 20 + Y, 0), co)
    m.cube(la, 'socle_bas', (-7, 8 + Y, -7), (14, 2, 14), FER_SOMBRE)
    m.cube(la, 'socle', (-9, 10 + Y, -9), (18, 2, 18), FER, deco={'sides': [ek.rivets(ek.hexc('#aeb2b5'), ek.hexc('#1f2023'), every=4, rows=('b',))]})
    for i, (x, z) in enumerate(((-9, -9), (7, -9), (-9, 7), (7, 7))):
        m.cube(la, f'montant_{i}', (x, 12 + Y, z), (2, 16, 2), FER, share='montant')
    m.cube(la, 'vitre_avant', (-7, 12 + Y, -8.5), (14, 16, 1), VITRE, share='vitre_z')
    m.cube(la, 'vitre_arriere', (-7, 12 + Y, 7.5), (14, 16, 1), VITRE, share='vitre_z')
    m.cube(la, 'vitre_droite', (7.5, 12 + Y, -7), (1, 16, 14), VITRE, share='vitre_x')
    m.cube(la, 'vitre_gauche', (-8.5, 12 + Y, -7), (1, 16, 14), VITRE, share='vitre_x')
    m.cube(la, 'coeur', (-3, 14 + Y, -3), (6, 10, 6), FLAMME)
    m.cube(la, 'chapeau', (-10, 28 + Y, -10), (20, 2, 20), FER)
    m.cube(la, 'chapeau_2', (-8, 30 + Y, -8), (16, 2, 16), FER_SOMBRE)
    m.cube(la, 'chapeau_3', (-5, 32 + Y, -5), (10, 2, 10), FER)
    m.cube(la, 'cheminee', (-2, 34 + Y, -2), (4, 3, 4), FER_SOMBRE, deco={'sides': [ek.stamp(['W.W', '...'], C, glow='W', ay='t')]})
    an = m.bone('anse', (0, 37 + Y, 0), la)
    m.cube(an, 'anse_g', (-6, 37 + Y, -1), (2, 5, 2), FER, share='anse_montant')
    m.cube(an, 'anse_d', (4, 37 + Y, -1), (2, 5, 2), FER, share='anse_montant')
    m.cube(an, 'anse_haut', (-6, 42 + Y, -1), (12, 2, 2), FER)
    # le visage du spectre, juste devant la vitre avant ; la bouche s'ouvre a part
    vi = m.bone('visage', (0, 20 + Y, -9), la)
    m.cube(vi, 'yeux', (-5, 19 + Y, -9.5), (10, 4, 1), FER, deco={'*': [VISAGE]})
    bo = m.bone('bouche', (0, 16 + Y, -9.6), la)
    m.cube(bo, 'bouche_lueur', (-2, 15 + Y, -9.6), (4, 2, 1), FER, deco={'*': [BOUCHE]})
    # bras d'ectoplasme : sortent des flancs, tombent vers l'avant, doigts crochus
    for side, sx in (('droit', 1), ('gauche', -1)):
        b = m.bone(f'bras_{side}', (sx * 9, 20 + Y, -1), la, rot=(-20, 0, -sx * 40))
        m.cube(b, f'bras_{side}_epaule', (sx * 9 if sx > 0 else -15, 18.5 + Y, -2.5), (6, 3, 3), ECTO, share='ecto_bras', mirror=sx < 0)
        ab = m.bone(f'avant_bras_{side}', (sx * 15, 20 + Y, -1), b, rot=(-30, 0, -sx * 20))
        m.cube(ab, f'avant_bras_{side}_ecto', (sx * 15 if sx > 0 else -20, 19 + Y, -2), (5, 2, 2), ECTO, share='ecto_avant', mirror=sx < 0)
        mn = m.bone(f'main_{side}', (sx * 20, 20 + Y, -1), ab)
        for j, oz in enumerate((-2.5, -0.5, 1.5)):
            m.cube(mn, f'main_{side}_doigt_{j}', (sx * 20 if sx > 0 else -23, 19.5 + Y, oz), (3, 1, 1), ECTO, share='ecto_doigt')
    # queue de fumee : quatre volutes qui s'amincissent
    parent = co
    for k, (w, h, y) in enumerate(((10, 5, 3), (7, 5, -2), (4, 5, -7), (2, 4, -11))):
        q = m.bone(QUEUE[k], (0, y + h + Y, 0), parent)
        m.cube(q, f'{QUEUE[k]}_volute', (-w / 2, y + Y, -w / 2), (w, h, w), ECTO)
        parent = q
    return m


COLORS = {'racine': 0, 'corps': 1, 'lanterne': 2, 'visage': 5, 'bras_droit': 4, 'queue_1': 3}


def animations(m):
    M, SC = ek.M, ek.SC
    L = 'linear'
    ALL = ['corps', 'lanterne', 'anse', 'visage', 'bouche'] + BRAS + QUEUE

    def P(a, frames, channel='rotation', interp=None, bones=None):
        return ek.key_poses(a, frames, channel, interp, bones)

    def tail(a, T, amp=12.0, speed=1):
        frames = []
        it = 'catmullrom' if a.loop == 'loop' else 'linear'
        for i in range(9):
            ph = 2 * math.pi * i / 8 * speed
            frames.append((T * i / 8, {q: (amp * math.sin(ph - k * 0.9), 0, amp * 0.6 * math.cos(ph - k * 0.9)) for k, q in enumerate(QUEUE)}, it))
        P(a, frames, bones=QUEUE)

    def bob(a, T, h=1.5):
        P(a, [(T * i / 8, {'corps': (0, h * math.sin(2 * math.pi * i / 8), 0)}, 'catmullrom') for i in range(9)], 'position', bones=['corps'])

    # --- repos (2,4 s) : flotte, la lanterne se balance, l'anse grince, la queue se tord, les doigts s'agitent
    a = m.anim('repos', 2.4, 'loop')
    P(a, [(2.4 * i / 8, {'lanterne': (3 * math.sin(2 * math.pi * i / 8), 0, 4 * math.cos(2 * math.pi * i / 8)),
                         'anse': (0, 0, -10 * math.cos(2 * math.pi * i / 8)),
                         'bras_droit': (6 * math.sin(2 * math.pi * i / 8), 0, 8 * math.cos(2 * math.pi * i / 8)),
                         'bras_gauche': (-6 * math.sin(2 * math.pi * i / 8), 0, 8 * math.cos(2 * math.pi * i / 8)),
                         'avant_bras_droit': (10 * math.sin(2 * math.pi * i / 8 + 1), 0, 0), 'avant_bras_gauche': (10 * math.sin(2 * math.pi * i / 8 + 2), 0, 0)},
           'catmullrom') for i in range(9)], bones=['lanterne', 'anse', 'bras_droit', 'bras_gauche', 'avant_bras_droit', 'avant_bras_gauche'])
    tail(a, 2.4)
    bob(a, 2.4)
    P(a, [(0, {'visage': SC(1)}), (1.5, {'visage': SC(1)}), (1.58, {'visage': (1, 0.1, 1)}, L), (1.66, {'visage': SC(1)}, L), (2.4, {'visage': SC(1)})],
      'scale', bones=['visage'])

    # --- alerte (1,2 s) : agite, penche vers la cible, griffes en avant, la queue fouette
    a = m.anim('alerte', 1.2, 'loop')
    P(a, [(1.2 * i / 8, {'lanterne': (10 + 4 * math.sin(2 * math.pi * i / 8), 6 * math.sin(2 * math.pi * i / 4), 0),
                         'bras_droit': (30 + 8 * math.sin(2 * math.pi * i / 8), 0, 14), 'bras_gauche': (30 - 8 * math.sin(2 * math.pi * i / 8), 0, -14),
                         'avant_bras_droit': (20, 0, 0), 'avant_bras_gauche': (20, 0, 0), 'anse': (0, 0, 14 * math.sin(2 * math.pi * i / 8))},
           'catmullrom') for i in range(9)], bones=['lanterne', 'bras_droit', 'bras_gauche', 'avant_bras_droit', 'avant_bras_gauche', 'anse'])
    tail(a, 1.2, 20)
    bob(a, 1.2, 1.0)

    # --- eblouir (1,6 s, eclair 1,0) : se recroqueville, les bras couvrent les vitres, la flamme enfle (la lanterne gonfle,
    #     tremble) ; puis s'ouvre d'un coup, bras jetes en arriere, bouche ouverte : l'eclair
    a = m.anim('eblouir', 1.6, 'once')
    couvre = {'lanterne': (-14, 0, 0), 'bras_droit': (70, 0, 40), 'bras_gauche': (70, 0, -40), 'avant_bras_droit': (60, 0, 0),
              'avant_bras_gauche': (60, 0, 0), 'queue_1': (-20, 0, 0), 'queue_2': (-20, 0, 0)}
    ouvre = {'lanterne': (18, 0, 0), 'bras_droit': (-40, 0, -60), 'bras_gauche': (-40, 0, 60), 'avant_bras_droit': (-20, 0, 0),
             'avant_bras_gauche': (-20, 0, 0), 'queue_1': (30, 0, 0), 'queue_2': (20, 0, 0), 'anse': (0, 0, 30)}
    shake = [(0.45 + 0.07 * k, M(couvre, {'lanterne': (0, (-1) ** k * 6, (-1) ** k * 4)}), L) for k in range(7)]
    P(a, [(0, {}), (0.4, couvre)] + shake + [(0.95, couvre), (1.0, ouvre, L), (1.2, ouvre), (1.6, {})], bones=ALL)
    P(a, [(0, {'lanterne': SC(1), 'bouche': SC(1)}), (0.4, {'lanterne': SC(1), 'bouche': SC(1)}), (0.95, {'lanterne': SC(1.12), 'bouche': SC(1)}),
          (1.0, {'lanterne': SC(1.2), 'bouche': (1.6, 2.4, 1)}, L), (1.25, {'lanterne': SC(1.05), 'bouche': (1.3, 2.0, 1)}),
          (1.6, {'lanterne': SC(1), 'bouche': SC(1)})], 'scale', bones=['lanterne', 'bouche'])
    P(a, [(0, {'corps': (0, 0, 0)}), (0.4, {'corps': (0, 2, 2)}), (0.95, {'corps': (0, 2.5, 3)}), (1.0, {'corps': (0, 0, -3)}, L), (1.6, {'corps': (0, 0, 0)})],
      'position', bones=['corps'])

    # --- follets (1,4 s, lancer 0,7) : les mains plongent dans la flamme, en tirent trois feux, les lancent en eventail
    a = m.anim('follets', 1.4, 'once')
    puise = {'lanterne': (-8, 0, 0), 'bras_droit': (40, 0, 60), 'bras_gauche': (40, 0, -60), 'avant_bras_droit': (70, 0, 0), 'avant_bras_gauche': (70, 0, 0)}
    lance = {'lanterne': (12, 0, 0), 'bras_droit': (60, 0, -30), 'bras_gauche': (60, 0, 30), 'avant_bras_droit': (-10, 0, 0), 'avant_bras_gauche': (-10, 0, 0),
             'main_droit': (0, -20, 0), 'main_gauche': (0, 20, 0)}
    P(a, [(0, {}), (0.45, puise), (0.6, M(puise, {'lanterne': (-4, 0, 0)})), (0.7, lance, L), (0.9, lance), (1.4, {})], bones=ALL)
    P(a, [(0, {'bouche': SC(1)}), (0.6, {'bouche': SC(1)}), (0.7, {'bouche': (1.3, 1.8, 1)}, L), (1.0, {'bouche': SC(1)})], 'scale', bones=['bouche'])
    tail(a, 1.4, 16)

    # --- souffle (1,8 s, jet 0,55 -> 1,4) : plonge vers la cible, penche la lanterne (la vitre avant vers elle), bouche
    #     grande ouverte, le jet de flamme ; les bras retiennent la lanterne
    a = m.anim('souffle', 1.8, 'once')
    penche = {'lanterne': (42, 0, 0), 'bras_droit': (50, 0, 20), 'bras_gauche': (50, 0, -20), 'avant_bras_droit': (40, 0, 0),
              'avant_bras_gauche': (40, 0, 0), 'queue_1': (-30, 0, 0), 'queue_2': (-20, 0, 0)}
    jet = [(0.55 + 0.1 * k, M(penche, {'lanterne': (4 * (-1) ** k, 3 * (-1) ** k, 0)}), L) for k in range(9)]
    P(a, [(0, {}), (0.4, M(penche, {'lanterne': (-16, 0, 0)})), (0.55, penche, L)] + jet + [(1.4, penche), (1.8, {})], bones=ALL)
    P(a, [(0, {'bouche': SC(1)}), (0.45, {'bouche': SC(1)}), (0.55, {'bouche': (1.8, 2.6, 1)}, L), (1.4, {'bouche': (1.8, 2.6, 1)}), (1.6, {'bouche': SC(1)})],
      'scale', bones=['bouche'])
    P(a, [(0, {'corps': (0, 0, 0)}), (0.4, {'corps': (0, 2, 1)}), (0.55, {'corps': (0, -6, -2)}, L), (1.4, {'corps': (0, -6, -2)}), (1.8, {'corps': (0, 0, 0)})],
      'position', bones=['corps'])

    # --- degats (0,45 s) : la lanterne valse, le visage se brouille
    a = m.anim('degats', 0.45, 'once')
    choc = {'lanterne': (-20, 14, 10), 'bras_droit': (-30, 0, -20), 'bras_gauche': (-30, 0, 20), 'queue_1': (24, 0, 0), 'anse': (0, 0, 30)}
    P(a, [(0, {}), (0.06, choc, L), (0.2, M(choc, {'lanterne': (10, -20, -14)})), (0.45, {})], bones=ALL)
    P(a, [(0, {'visage': SC(1)}), (0.06, {'visage': (1.3, 0.4, 1)}, L), (0.25, {'visage': SC(1)})], 'scale', bones=['visage'])

    # --- mort (2,0 s, figee) : la flamme vacille, le spectre s'effiloche (bras et queue se dissipent), la lanterne tombe,
    #     rebondit et se couche sur le flanc
    a = m.anim('mort', 2.0, 'hold')
    P(a, [(0, {}), (0.35, {'lanterne': (-16, 0, 10), 'bras_droit': (-40, 0, -40), 'bras_gauche': (-40, 0, 40), 'bouche': (0, 0, 0)}),
          (0.9, {'lanterne': (10, 0, -20)}), (1.15, {'lanterne': (0, 0, 70)}, L), (1.3, {'lanterne': (0, 0, 84)}), (1.45, {'lanterne': (0, 0, 78)}), (2.0, {'lanterne': (0, 0, 80)})],
      bones=ALL)
    P(a, [(0, {'corps': (0, 0, 0)}), (0.35, {'corps': (0, 3, 0)}), (0.9, {'corps': (0, -24, 0)}, L), (1.05, {'corps': (0, -21, 0)}), (1.15, {'corps': (0, -26, 0)}, L),
          (2.0, {'corps': (0, -26, 0)})], 'position', bones=['corps'])
    sc = {b: SC(1) for b in BRAS[:1] + BRAS[3:4] + QUEUE[:1]}
    P(a, [(0, sc), (0.4, sc), (1.0, {b: SC(0.05) for b in sc}), (2.0, {b: SC(0.05) for b in sc})], 'scale', bones=list(sc))
