# -*- coding: utf-8 -*-
"""Le Grand Cadran : boss de la Tour de l'Horloge. « Chaque rouage est un piege, chaque heure une porte. » L'horloge maitresse
de la tour s'est remontee toute seule et ne s'est plus jamais arretee : un automate d'horlogerie qui flotte au coeur de la tour,
une haute caisse de noyer laque cerclee de laiton (colonnes torses, corniche, ouies ou rougeoie la chaudiere qui fait tourner
le mecanisme). Son visage est le cadran d'email ivoire : douze index, deux aiguilles qui tournent vraiment, deux yeux de braise
dans les guichets des phases de lune. Sur la caisse, un clocheton de noyer abrite sa cloche de bronze ; dans son dos tourne un
grand engrenage de laiton. Sous lui battent le balancier au soleil d'or et deux poids de fonte en pomme de pin, comme sous une
horloge a coucou. Bras de tubes de laiton et de fer aux coudes d'engrenage ; la main droite brandit l'aiguille des heures comme
une lame, la gauche tient un sablier dont le sable luit.

Attaques : aiguille (il arme l'aiguille-lame et taille devant lui), pendule (il se penche, le balancier fauche en grand arc
devant lui), engrenages (il lance trois roues dentees qui roulent sur le sol), carillon (phase 2 : la cloche sonne trois fois,
trois ondes de son a sauter), arret (phase 2 : il retourne le sablier, des cadrans figent le temps sous les joueurs), rembobine
(phase 3 : il fonce sur un joueur, frappe, puis le temps se rembobine et le ramene a sa place, frappant encore), cadran (au
changement de phase : il monte au centre, invulnerable ; un cadran geant s'allume au sol avec ses deux aiguilles couchees, son
propre cadran montre une heure : il faut trainer les aiguilles du sol jusqu'a cette heure ; quand l'horloge est a l'heure, le
mecanisme se grippe et il est expose ; la trotteuse balaie le sol pendant ce temps, a sauter)."""
import entity_kit as ek
from entity_kit import stamp
from style import (C_CAD, GLOW_CAD, NOYER, NOYER_BRAISES, EMAIL, LAITON, LAITON_DENTS, LAITON_TUBE, FER_NOIR, CLOCHE, AMBRE, OR, CHAINE,
                   VERRE)

KEY = 'cadran'
TITLE = 'Le Grand Cadran'
CLS = 'Cadran'
ENTITY_CLASS = 'CadranEntity'
VISIBLE_BOX = (3.2, 6.4, 0)
VIEW_SCALE = 1.9
SHEET_SCALE = 1.2
GIF_SCALE = 1.3
NOMS = ('Le Grand Cadran', 'The Great Clockface')
SONS = {
    'eveil': (1, 'Le Grand Cadran se remonte', 'The Great Clockface winds itself up'),
    'cri': (2, 'Le mécanisme grince', 'The mechanism grinds'),
    'rugissement': (2, 'Le Grand Cadran sonne la charge', 'The Great Clockface sounds the charge'),
    'tictac': (2, 'Tic-tac', 'Ticking'),
    'aiguille': (1, 'L’aiguille tranche', 'The clock hand slashes'),
    'pendule': (1, 'Le balancier fauche', 'The pendulum sweeps'),
    'engrenages': (1, 'Des roues dentées sont lancées', 'Cogwheels are thrown'),
    'rouage': (3, 'Une roue dentée roule', 'A cogwheel rolls'),
    'carillon': (1, 'Le carillon sonne', 'The chime rings'),
    'glas': (3, 'Une onde de son', 'A sound wave'),
    'arret': (1, 'Le sablier se retourne', 'The hourglass turns over'),
    'fige': (2, 'Le temps se fige', 'Time freezes'),
    'rembobine': (1, 'Le temps se rembobine', 'Time rewinds'),
    'cadran': (1, 'L’horloge se dérègle', 'The clock goes awry'),
    'clac': (1, 'Une aiguille s’enclenche', 'A hand locks in place'),
    'minuit': (1, 'Minuit sonne', 'Midnight strikes'),
    'trotteuse': (1, 'La trotteuse balaie le sol', 'The second hand sweeps the floor'),
    'touche': (3, 'Le Grand Cadran est touché', 'The Great Clockface is hit'),
    'pas': (4, 'Le mécanisme cliquette', 'The mechanism clicks'),
    'mort': (1, 'L’horloge s’arrête', 'The clock stops'),
    'ambiance': (2, 'Rouages de la tour', 'Gears of the tower'),
}
FRAPPES = {'eveil': 3.2, 'aiguille': 0.6, 'pendule': 0.8, 'engrenages': 0.7, 'carillon': 0.9, 'arret': 0.8, 'rembobine': 0.6}

SOLEIL = stamp(['...g.g.g...', '..gGgGgGg..', '.gGddddGg.', 'gGdAAAAdGg', '.gdAaaaAdg.', 'gGdAaKaAdGg', '.gdAaaaAdg.', 'gGdAAAAdGg', '.gGddddGg.',
                '..gGgGgGg..', '...g.g.g...'], C_CAD, glow=GLOW_CAD, ay='c')

GEARS = ['engrenage', 'engrenage_d', 'engrenage_g']
HANDS = ['aiguille_h', 'aiguille_m']
SWING = ['pendule', 'chaine_d', 'chaine_g', 'cloche']
ALLB = ['corps', 'tete', 'bras_d', 'avant_bras_d', 'main_d', 'lame', 'bras_g', 'avant_bras_g', 'main_g', 'sablier'] + GEARS + HANDS + SWING
BODY = ['corps', 'tete', 'bras_d', 'avant_bras_d', 'main_d', 'lame', 'bras_g', 'avant_bras_g', 'main_g', 'sablier']


def gear(m, b, name, cx, cy, z, r, depth, teeth_w=4, mat=LAITON_DENTS):
    """Roue dentee dans le plan XY : disque octogonal (deux carres croises) et huit dents (quatre barres croisees)."""
    s = r * 1.45
    for k, a in enumerate((0, 45)):
        m.cube(b, f'{name}_disque_{k}', (cx - s / 2, cy - s / 2, z), (s, s, depth), mat, rot=(0, 0, a), origin=(cx, cy, z), share=f'{name}_disque')
    for k, a in enumerate((22.5, 67.5, 112.5, 157.5)):
        m.cube(b, f'{name}_dent_{k}', (cx - r - 1.5, cy - teeth_w / 2, z + 0.25), (2 * r + 3, teeth_w, depth - 0.5), mat, rot=(0, 0, a), origin=(cx, cy, z),
               share=f'{name}_dent')
    m.cube(b, f'{name}_moyeu', (cx - 2, cy - 2, z - 0.5), (4, 4, depth + 1), FER_NOIR, share='moyeu')


def build():
    m = ek.Model(KEY, TITLE)
    cube = m.cube
    m.cube = lambda b, n, frm, size, mat, **kw: cube(b, n, frm, tuple(max(1, int(v + 0.5)) for v in size), mat, **kw)   # box UV : tailles entieres
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 40, 0), 'racine')
    # balancier au soleil d'or et poids de fonte (horloge a coucou) sous la caisse
    pe = m.bone('pendule', (0, 31, 1), co)
    m.cube(pe, 'pendule_tige', (-0.5, 9, 0.5), (1, 22, 1), LAITON)
    m.cube(pe, 'pendule_disque_a', (-6, 1, -0.5), (12, 8, 2.5), OR)
    m.cube(pe, 'pendule_disque_b', (-4, -1, -0.5), (8, 12, 2.5), OR)
    m.cube(pe, 'pendule_soleil', (-5.5, -0.5, -1), (11, 11, 1), OR, deco={'north': [SOLEIL]})
    for s, sx, ln in (('d', 1, 18), ('g', -1, 13)):
        ch = m.bone(f'chaine_{s}', (sx * 8, 31, 3), co)
        m.cube(ch, f'chaine_{s}_c', (sx * 8 - 0.5, 31 - ln, 2.5), (1, ln, 1), CHAINE)
        y = 31 - ln
        m.cube(ch, f'poids_{s}_cap', (sx * 8 - 2, y - 2, 1), (4, 2, 4), OR, share='poids_cap')
        m.cube(ch, f'poids_{s}', (sx * 8 - 1.5, y - 10, 1.5), (3, 8, 3), FER_NOIR, share='poids')
        m.cube(ch, f'poids_{s}_pointe', (sx * 8 - 1, y - 12, 2), (2, 2, 2), FER_NOIR, share='poids_pointe')
    # caisse de noyer, moulures et colonnes torses de laiton
    m.cube(co, 'socle', (-16, 29, -6), (32, 3, 12), LAITON)
    m.cube(co, 'caisse', (-15, 32, -5), (30, 30, 10), NOYER_BRAISES)
    m.cube(co, 'corniche', (-17, 62, -6.5), (34, 3, 13), LAITON)
    m.cube(co, 'fronton', (-13, 65, -5.5), (26, 2, 11), NOYER)
    for k, x in enumerate((-16.5, 14.5)):
        m.cube(co, f'colonne_{k}', (x, 32, -7), (2, 30, 2), LAITON_TUBE, share='colonne')
        m.cube(co, f'colonne_{k}_chap', (x - 0.5, 60, -7.5), (3, 2, 3), OR, share='colonne_chap')
    for k, x in enumerate((-10, -3, 4)):
        m.cube(co, f'pampille_{k}', (x + 2, 26, -4.5), (2, 3, 2), OR, share='pampille')
    # cadran : email ivoire, lunette de laiton, aiguilles qui tournent
    m.cube(co, 'cadran', (-12, 35, -6), (24, 24, 1), EMAIL)
    for k, (frm, size) in enumerate((((-13, 59, -6.8), (26, 1.5, 1.8)), ((-13, 33.5, -6.8), (26, 1.5, 1.8)), ((-13.5, 33.5, -6.8), (1.5, 27, 1.8)),
                                     ((12, 33.5, -6.8), (1.5, 27, 1.8)))):
        m.cube(co, f'lunette_{k}', frm, size, OR)
    ah = m.bone('aiguille_h', (0, 47, -6.6), co)
    m.cube(ah, 'aiguille_h_tige', (-1, 47, -7.2), (2, 6, 0.8), FER_NOIR)
    m.cube(ah, 'aiguille_h_pique', (-1.5, 52.5, -7.2), (3, 3, 0.8), FER_NOIR, rot=(0, 0, 45), origin=(0, 54, -7))
    am = m.bone('aiguille_m', (0, 47, -6.6), co)
    m.cube(am, 'aiguille_m_tige', (-0.5, 46, -7.9), (1, 11, 0.7), FER_NOIR)
    m.cube(am, 'aiguille_m_pointe', (-1, 56, -7.9), (2, 1.5, 0.7), OR)
    m.cube(co, 'moyeu_cadran', (-1.5, 45.5, -8.4), (3, 3, 1), OR)
    # grand engrenage dans le dos, petits engrenages aux epaules
    eg = m.bone('engrenage', (0, 47, 6), co)
    gear(m, eg, 'engrenage', 0, 47, 5, 15, 2.5, teeth_w=5)
    for s, sx in (('d', 1), ('g', -1)):
        e = m.bone(f'engrenage_{s}', (sx * 17, 57, 0), co)
        gear(m, e, f'engrenage_{s}', sx * 17, 57, -1.5, 5, 3, teeth_w=2.5)
    # clocheton : socle, piliers, cloche qui se balance, toit en paliers et fleche d'or
    te = m.bone('tete', (0, 67, 0), co)
    m.cube(te, 'clocheton_socle', (-9, 67, -6), (18, 3, 12), NOYER)
    for k, (x, z) in enumerate(((-8, -5), (6, -5), (-8, 3), (6, 3))):
        m.cube(te, f'pilier_{k}', (x, 70, z), (2, 10, 2), LAITON_TUBE, share='pilier')
    cl = m.bone('cloche', (0, 79, -1), te)
    m.cube(cl, 'cloche_corps', (-4, 72, -5), (8, 6, 8), CLOCHE)
    m.cube(cl, 'cloche_levre', (-5, 71, -6), (10, 1.5, 10), CLOCHE)
    m.cube(cl, 'cloche_tete', (-2.5, 78, -3.5), (5, 1.5, 5), CLOCHE)
    m.cube(cl, 'cloche_battant', (-1, 69.5, -2), (2, 2.5, 2), FER_NOIR)
    for k, (w, y) in enumerate(((22, 80), (18, 82), (14, 84), (10, 86), (6, 88))):
        d = w * 0.68
        m.cube(te, f'toit_{k}', (-w / 2, y, -d / 2 - 1), (w, 2, d), NOYER if k < 4 else LAITON, share=f'toit_{k}')
    m.cube(te, 'fleche', (-1, 90, -2), (2, 4, 2), OR)
    m.cube(te, 'fleche_pointe', (-0.5, 94, -1.5), (1, 4, 1), OR)
    # bras : tubes de laiton, coudes d'engrenage de fer ; aiguille-lame a droite, sablier a gauche
    for s, sx in (('d', 1), ('g', -1)):
        x = sx * 20
        ba = m.bone(f'bras_{s}', (x, 57, 0), co, rot=(0, 0, 8 * sx))
        m.cube(ba, f'bras_{s}_epaule', (x - 3, 54, -3), (6, 6, 6), LAITON, share='epaule')
        m.cube(ba, f'bras_{s}_tube', (x - 2, 43, -2), (4, 11, 4), LAITON_TUBE, share='bras_tube')
        m.cube(ba, f'bras_{s}_coude', (x - 3, 40, -3), (6, 3, 6), FER_NOIR, share='coude')
        ab = m.bone(f'avant_bras_{s}', (x, 41, 0), ba)
        m.cube(ab, f'avant_bras_{s}_tube', (x - 1.5, 30, -1.5), (3, 11, 3), FER_NOIR, share='avant_bras_tube')
        m.cube(ab, f'avant_bras_{s}_bague', (x - 2, 33, -2), (4, 2, 4), LAITON, share='bague')
        mn = m.bone(f'main_{s}', (x, 30, 0), ab)
        m.cube(mn, f'main_{s}_poignet', (x - 2.5, 27, -2.5), (5, 3, 5), LAITON, share='poignet')
        for k, (dx, dz) in enumerate(((-1.5, -2.5), (0.5, -2.5), (-0.5, 1.5))):
            m.cube(mn, f'main_{s}_doigt_{k}', (x + dx, 24, dz), (1, 3, 1), FER_NOIR, share='doigt')
    lm = m.bone('lame', (20, 26, 0), 'main_d')                       # l'aiguille des heures, en lame (style Breguet)
    m.cube(lm, 'lame_tige', (18.5, -2, -1), (3, 28, 2), FER_NOIR)
    m.cube(lm, 'lame_bague', (18, 23, -1.5), (4, 3, 3), OR)
    m.cube(lm, 'lame_anneau_h', (16, 16, -1.2), (8, 1, 2), OR)
    m.cube(lm, 'lame_anneau_b', (16, 9, -1.2), (8, 1, 2), OR)
    m.cube(lm, 'lame_anneau_g', (16, 9, -1.2), (1, 8, 2), OR)
    m.cube(lm, 'lame_anneau_dr', (23, 9, -1.2), (1, 8, 2), OR)
    m.cube(lm, 'lame_pique', (17, -7, -1), (6, 6, 2), FER_NOIR, rot=(0, 0, 45), origin=(20, -4, 0))
    m.cube(lm, 'lame_fil', (19.5, -13, -1.2), (1, 4, 2), OR)
    sb = m.bone('sablier', (-20, 24, -1), 'main_g')
    m.cube(sb, 'sablier_haut', (-23.5, 31, -4.5), (7, 1.5, 7), LAITON, share='sablier_plateau')
    m.cube(sb, 'sablier_bas', (-23.5, 21, -4.5), (7, 1.5, 7), LAITON, share='sablier_plateau')
    for k, (x, z) in enumerate(((-23, -4), (-18, -4), (-20.5, 1))):
        m.cube(sb, f'sablier_montant_{k}', (x, 22.5, z), (1, 8.5, 1), LAITON, share='sablier_montant')
    m.cube(sb, 'sablier_verre_h', (-22.5, 27, -3.5), (5, 4, 5), VERRE, share='sablier_verre')
    m.cube(sb, 'sablier_verre_b', (-22.5, 22.5, -3.5), (5, 4, 5), VERRE, share='sablier_verre')
    m.cube(sb, 'sablier_sable', (-21.5, 22.5, -2.5), (3, 2, 3), AMBRE)
    m.cube(sb, 'sablier_filet', (-20.5, 24.5, -1.5), (1, 4, 1), AMBRE)
    return m


COLORS = {'racine': 0, 'corps': 0, 'tete': 2, 'cloche': 5, 'pendule': 1, 'engrenage': 3, 'bras_d': 4, 'bras_g': 4, 'lame': 1, 'sablier': 5,
          'aiguille_h': 2, 'aiguille_m': 2}


def animations(m):
    SC = ek.SC
    L = 'linear'
    P = ek.key_poses

    def M(*ds):
        out = {}
        for d in ds:
            out.update(d)
        return out
    pose = {k: (0, 0, 0) for k in BODY}
    pose.update({'bras_d': (14, 0, 6), 'avant_bras_d': (55, 0, 0), 'bras_g': (14, 0, -6), 'avant_bras_g': (34, 0, 0), 'main_g': (-20, 0, 0)})

    def float_(a, dur, amp=1.2, n=1):
        ks = []
        for j in range(4 * n + 1):
            t = dur * j / (4 * n)
            ks.append((t, {'corps': (0, amp * (1 if j % 4 == 1 else -1 if j % 4 == 3 else 0), 0)}, 'catmullrom'))
        P(a, ks, 'position', bones=['corps'])

    def clockwork(a, dur, turns=1.0, speed=1.0):
        """Les aiguilles et les engrenages tournent (lineaire, tours entiers pour boucler)."""
        P(a, [(0, {'aiguille_m': (0, 0, 0)}, L), (dur, {'aiguille_m': (0, 0, -360 * turns)}, L)], bones=['aiguille_m'])
        P(a, [(0, {'aiguille_h': (0, 0, 0)}, L), (dur, {'aiguille_h': (0, 0, -360 * turns / 12 if turns < 12 else -360)}, L)], bones=['aiguille_h'])
        P(a, [(0, {'engrenage': (0, 0, 0)}, L), (dur, {'engrenage': (0, 0, 45 * round(2 * speed))}, L)], bones=['engrenage'])
        P(a, [(0, {'engrenage_d': (0, 0, 0), 'engrenage_g': (0, 0, 0)}, L),
              (dur, {'engrenage_d': (0, 0, -90 * round(2 * speed)), 'engrenage_g': (0, 0, 90 * round(2 * speed))}, L)], bones=['engrenage_d', 'engrenage_g'])

    def swing(a, dur, amp=14, n=1):
        """Le balancier bat (gauche-droite), les poids et la cloche suivent avec retard."""
        ks = []
        for j in range(2 * n + 1):
            t = dur * j / (2 * n)
            s = amp * (1 if j % 2 == 0 else -1)
            ks.append((t, {'pendule': (0, 0, s), 'chaine_d': (0, 0, -s * 0.3), 'chaine_g': (0, 0, s * 0.25), 'cloche': (0, 0, s * 0.2)}, 'catmullrom'))
        P(a, ks, bones=SWING)

    # --- repos (2 s) : il flotte, le balancier bat la seconde, les aiguilles tournent
    a = m.anim('repos', 2.0, 'loop')
    P(a, [(0, pose), (1.0, M(pose, {'bras_d': (18, 0, 8), 'bras_g': (18, 0, -8), 'tete': (0, 4, 0)})), (2.0, pose)], bones=BODY)
    float_(a, 2.0)
    clockwork(a, 2.0, 1, 1)
    swing(a, 2.0, 14, 1)

    # --- marche (2 s) : il glisse en avant, penche, balancier qui s'emballe
    a = m.anim('marche', 2.0, 'loop')
    av = M(pose, {'corps': (10, 0, 0), 'bras_d': (-6, 0, 10), 'bras_g': (-6, 0, -10)})
    P(a, [(0, av), (1.0, M(av, {'corps': (8, 0, 0)})), (2.0, av)], bones=BODY)
    float_(a, 2.0, 0.8, 2)
    clockwork(a, 2.0, 2, 2)
    swing(a, 2.0, 22, 2)

    # --- eveil (4,4 s, frappe 3,2) : l'horloge est arretee, eteinte ; les aiguilles se mettent a tourner a toute vitesse, il se
    # deplie, la cloche sonne a la volee et il leve l'aiguille-lame
    a = m.anim('eveil', 4.4, 'once')
    arrete = M(pose, {'bras_d': (-10, 0, 2), 'bras_g': (-10, 0, -2), 'avant_bras_d': (60, 0, 0), 'avant_bras_g': (70, 0, 0), 'tete': (14, 0, 0),
                      'corps': (12, 0, 0), 'lame': (40, 0, 0)})
    deplie = M(pose, {'bras_d': (150, 0, 40), 'avant_bras_d': (10, 0, 0), 'bras_g': (60, 0, -60), 'avant_bras_g': (20, 0, 0), 'tete': (-10, 0, 0),
                      'corps': (-8, 0, 0), 'main_g': (-30, 0, 0)})
    P(a, [(0, arrete), (1.4, arrete), (2.6, M(deplie, {'bras_d': (90, 0, 30)})), (3.2, deplie, L), (3.8, deplie), (4.4, pose)], bones=BODY)
    P(a, [(0, {'corps': (0, -14, 0)}), (1.4, {'corps': (0, -14, 0)}), (2.8, {'corps': (0, 3, 0)}), (3.4, {'corps': (0, 0, 0)})], 'position', bones=['corps'])
    P(a, [(0, {'aiguille_m': (0, 0, 0)}), (1.2, {'aiguille_m': (0, 0, 0)}), (3.2, {'aiguille_m': (0, 0, -1440)}, L), (4.4, {'aiguille_m': (0, 0, -1440)})],
      bones=['aiguille_m'])
    P(a, [(0, {'aiguille_h': (0, 0, 0)}), (1.2, {'aiguille_h': (0, 0, 0)}), (3.2, {'aiguille_h': (0, 0, -360)}, L), (4.4, {'aiguille_h': (0, 0, -360)})],
      bones=['aiguille_h'])
    P(a, [(0, {'engrenage': (0, 0, 0), 'engrenage_d': (0, 0, 0), 'engrenage_g': (0, 0, 0)}), (1.2, {'engrenage': (0, 0, 0)}),
          (4.4, {'engrenage': (0, 0, 270), 'engrenage_d': (0, 0, -540), 'engrenage_g': (0, 0, 540)}, L)], bones=GEARS)
    P(a, [(0, {'pendule': (0, 0, 0), 'cloche': (0, 0, 0)}), (2.2, {'pendule': (0, 0, 0), 'cloche': (0, 0, 0)}), (2.7, {'pendule': (0, 0, 20), 'cloche': (0, 0, 30)}),
          (3.2, {'pendule': (0, 0, -18), 'cloche': (0, 0, -34)}), (3.7, {'pendule': (0, 0, 14), 'cloche': (0, 0, 26)}), (4.4, {'pendule': (0, 0, -10), 'cloche': (0, 0, -8)})],
      bones=['pendule', 'cloche'])

    # --- aiguille (1,2 s, frappe 0,6) : il arme l'aiguille-lame au-dessus de l'epaule et taille en travers devant lui
    a = m.anim('aiguille', 1.2, 'once')
    arme = M(pose, {'bras_d': (160, 30, 30), 'avant_bras_d': (30, 0, 0), 'corps': (-4, 20, 0), 'lame': (20, 0, 0)})
    taille = M(pose, {'bras_d': (70, -60, -20), 'avant_bras_d': (0, 0, 0), 'corps': (8, -26, 0), 'lame': (70, 0, 0)})
    P(a, [(0, pose), (0.45, arme), (0.6, taille, L), (0.9, taille), (1.2, pose)], bones=BODY)
    clockwork(a, 1.2, 1, 1)
    swing(a, 1.2, 18, 1)

    # --- pendule (1,6 s, frappe 0,8) : il se penche en avant, le balancier part loin derriere puis fauche devant lui
    a = m.anim('pendule', 1.6, 'once')
    pen = M(pose, {'corps': (24, 0, 0), 'bras_d': (40, 0, 40), 'bras_g': (40, 0, -40)})
    P(a, [(0, pose), (0.5, pen), (1.2, pen), (1.6, pose)], bones=BODY)
    P(a, [(0, {'pendule': (0, 0, 0)}), (0.5, {'pendule': (70, 0, 0)}), (0.8, {'pendule': (-85, 0, 0)}, L), (1.1, {'pendule': (-40, 0, 0)}), (1.6, {'pendule': (0, 0, 0)})],
      bones=['pendule'])
    P(a, [(0, {'pendule': SC(1)}), (0.5, {'pendule': SC(1.25)}), (1.2, {'pendule': SC(1.25)}), (1.6, {'pendule': SC(1)})], 'scale', bones=['pendule'])

    # --- engrenages (1,4 s, frappe 0,7) : il arrache les engrenages d'epaule et les lance en eventail, d'un revers des deux bras
    a = m.anim('engrenages', 1.4, 'once')
    prend = M(pose, {'bras_d': (100, 0, 90), 'bras_g': (100, 0, -90), 'avant_bras_d': (60, 0, 0), 'avant_bras_g': (60, 0, 0), 'corps': (-6, 0, 0)})
    lance = M(pose, {'bras_d': (80, 0, 10), 'bras_g': (80, 0, -10), 'avant_bras_d': (0, 0, 0), 'avant_bras_g': (0, 0, 0), 'corps': (10, 0, 0)})
    P(a, [(0, pose), (0.5, prend), (0.7, lance, L), (1.0, lance), (1.4, pose)], bones=BODY)
    P(a, [(0, {'engrenage_d': (0, 0, 0), 'engrenage_g': (0, 0, 0)}), (1.4, {'engrenage_d': (0, 0, -720), 'engrenage_g': (0, 0, 720)}, L)], bones=['engrenage_d', 'engrenage_g'])
    swing(a, 1.4, 16, 1)

    # --- carillon (1,8 s, frappe 0,9) : il se redresse, la cloche sonne a la volee trois fois, bras ecartes
    a = m.anim('carillon', 1.8, 'once')
    redresse = M(pose, {'tete': (-14, 0, 0), 'corps': (-12, 0, 0), 'bras_d': (60, 0, 70), 'bras_g': (60, 0, -70), 'avant_bras_d': (0, 0, 0),
                        'avant_bras_g': (0, 0, 0)})
    P(a, [(0, pose), (0.6, redresse), (1.4, redresse), (1.8, pose)], bones=BODY)
    P(a, [(0, {'cloche': (0, 0, 0)}), (0.7, {'cloche': (0, 0, 40)}), (0.9, {'cloche': (0, 0, -40)}), (1.1, {'cloche': (0, 0, 38)}), (1.3, {'cloche': (0, 0, -36)}),
          (1.5, {'cloche': (0, 0, 30)}), (1.8, {'cloche': (0, 0, 0)})], bones=['cloche'])
    clockwork(a, 1.8, 1, 1)

    # --- arret (1,6 s, frappe 0,8) : il leve le sablier et le retourne d'un coup, tout se fige
    a = m.anim('arret', 1.6, 'once')
    leve = M(pose, {'bras_g': (150, 0, -20), 'avant_bras_g': (10, 0, 0), 'main_g': (0, 0, 0), 'tete': (-8, 0, 0)})
    retourne = M(leve, {'main_g': (0, 0, 180), 'bras_g': (140, 0, -24)})
    P(a, [(0, pose), (0.5, leve), (0.8, retourne, L), (1.3, retourne), (1.6, pose)], bones=BODY)
    P(a, [(0, {'aiguille_m': (0, 0, 0)}), (0.8, {'aiguille_m': (0, 0, -40)}), (1.6, {'aiguille_m': (0, 0, -40)})], bones=['aiguille_m'])
    P(a, [(0, {'pendule': (0, 0, 14)}), (0.8, {'pendule': (0, 0, 20)}), (1.6, {'pendule': (0, 0, 20)})], bones=['pendule'])

    # --- rembobine (1,2 s, frappe 0,6) : il se ramasse, aiguille-lame tendue, et fonce ; les aiguilles tournent a l'envers
    a = m.anim('rembobine', 1.2, 'once')
    ramasse = M(pose, {'corps': (20, 0, 0), 'bras_d': (80, 0, 10), 'avant_bras_d': (0, 0, 0), 'lame': (90, 0, 0), 'bras_g': (-20, 0, -20)})
    estoc = M(ramasse, {'corps': (30, 0, 0), 'bras_d': (95, 0, 0)})
    P(a, [(0, pose), (0.4, ramasse), (0.6, estoc, L), (0.95, estoc), (1.2, pose)], bones=BODY)
    P(a, [(0, {'aiguille_m': (0, 0, 0)}, L), (1.2, {'aiguille_m': (0, 0, 720)}, L)], bones=['aiguille_m'])
    P(a, [(0, {'aiguille_h': (0, 0, 0)}, L), (1.2, {'aiguille_h': (0, 0, 120)}, L)], bones=['aiguille_h'])
    P(a, [(0, {'pendule': (0, 0, 0)}), (0.6, {'pendule': (40, 0, 0)}), (1.2, {'pendule': (0, 0, 0)})], bones=['pendule'])

    # --- cadran (2 s, boucle) : il plane au centre, bras ouverts, les aiguilles s'affolent, la cloche tinte
    a = m.anim('cadran', 2.0, 'loop')
    plane = M(pose, {'bras_d': (60, 0, 60), 'bras_g': (60, 0, -60), 'avant_bras_d': (20, 0, 0), 'avant_bras_g': (20, 0, 0), 'tete': (-6, 0, 0),
                     'corps': (-6, 0, 0)})
    P(a, [(0, plane), (1.0, M(plane, {'bras_d': (66, 0, 64), 'bras_g': (66, 0, -64)})), (2.0, plane)], bones=BODY)
    P(a, [(0, {'corps': (0, 8, 0)}), (1.0, {'corps': (0, 10, 0)}), (2.0, {'corps': (0, 8, 0)})], 'position', bones=['corps'])
    clockwork(a, 2.0, 3, 2)
    swing(a, 2.0, 24, 1)

    # --- degats (0,5 s) : il recule, les aiguilles sautent
    a = m.anim('degats', 0.5, 'once')
    choc = M(pose, {'corps': (-12, 6, 0), 'tete': (-10, -8, 6)})
    P(a, [(0, pose), (0.08, choc, L), (0.25, M(choc, {'tete': (-4, -4, 0)})), (0.5, pose)], bones=BODY)
    P(a, [(0, {'aiguille_m': (0, 0, 0)}), (0.1, {'aiguille_m': (0, 0, 30)}, L), (0.5, {'aiguille_m': (0, 0, 0)})], bones=['aiguille_m'])

    # --- mort (3,6 s, figee) : les aiguilles tournent a vide puis se figent, le balancier s'arrete, il tombe en avant au sol
    a = m.anim('mort', 3.6, 'hold')
    cri = M(pose, {'tete': (-20, 0, 0), 'bras_d': (130, 0, 50), 'bras_g': (130, 0, -50), 'corps': (-10, 0, 0)})
    tombe = M(pose, {'corps': (80, 0, 6), 'tete': (20, 0, 10), 'bras_d': (-30, 0, 50), 'bras_g': (-20, 0, -60), 'avant_bras_d': (0, 0, 0),
                     'avant_bras_g': (0, 0, 0)})
    P(a, [(0, pose), (0.4, cri, L), (1.4, cri), (2.4, tombe), (3.6, tombe)], bones=BODY)
    P(a, [(0, {}), (1.4, {}), (2.4, {'corps': (0, -16, 0)}, L), (2.7, {'corps': (0, -14, 0)}), (3.6, {'corps': (0, -15, 0)})], 'position', bones=['corps'])
    P(a, [(0, {'aiguille_m': (0, 0, 0)}), (1.6, {'aiguille_m': (0, 0, -900)}), (2.2, {'aiguille_m': (0, 0, -1000)}), (3.6, {'aiguille_m': (0, 0, -1000)})],
      bones=['aiguille_m'])
    P(a, [(0, {'pendule': (0, 0, 0)}), (0.4, {'pendule': (0, 0, 20)}), (1.0, {'pendule': (0, 0, -14)}), (1.6, {'pendule': (0, 0, 8)}), (2.4, {'pendule': (40, 0, 0)}),
          (3.6, {'pendule': (40, 0, 0)})], bones=['pendule'])
    return m
