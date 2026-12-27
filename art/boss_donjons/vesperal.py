# -*- coding: utf-8 -*-
"""Vesperal, l'Organiste des Morts : boss des Catacombes de la Liche. Dans la rotonde sous la cathedrale, les morts tiennent
encore l'orgue : Vesperal, une grande liche-chantre qui flotte dans une soutane violette brodee d'or, dechiree en lambeaux.
Sa cage thoracique ouverte laisse voir l'ame qui y brule ; sur son dos, un eventail de sept tuyaux d'orgue de bronze verdi
dont les bouches luisent quand il chante. Son crane porte une couronne de cierges aux flammes d'ame ; sa machoire s'ouvre
pour chanter. De sa main droite pend un encensoir de bronze au bout d'une chaine ; sa main gauche, aux longs doigts d'os,
dirige le choeur des morts.

Attaques : encensoir (balance l'encensoir en arc devant lui, une fumee d'ame reste au sol), accord (ouvre les bras, l'orgue
tonne : trois ondes d'accord a sauter), glas (leve la main et sonne le glas : des colonnes d'ame tombent sous ses cibles),
fugue (dirige : des lignes de son balaient la salle en tournant), notes (joue dans le vide : une pluie de notes funebres),
dies irae (s'eleve, la salle entiere sonne, sauf la lumiere des cierges), requiem (au changement de phase : joue le grand
requiem, invulnerable ; les tuyaux d'orgue de la rotonde chantent l'un apres l'autre et seul celui qui chante peut etre
brise)."""
import entity_kit as ek
from entity_kit import stamp
from style import (C_VES, GLOW_VES, OS, OS_SOMBRE, SOUTANE, SOUTANE_NUE, OR, BRONZE, BRONZE_NU, CAGE, FLAMME, AME_V, CIRE, CHAINE)

KEY = 'vesperal'
TITLE = "Vesperal, l'Organiste des Morts"
CLS = 'Vesperal'
ENTITY_CLASS = 'VesperalEntity'
VISIBLE_BOX = (2.0, 4.4, 0)
VIEW_SCALE = 2.4
SHEET_SCALE = 1.4
GIF_SCALE = 1.5
NOMS = ("Vespéral, l'Organiste des Morts", 'Vesperal, the Organist of the Dead')
SONS = {
    'eveil': (1, 'L’orgue des morts s’éveille', 'The organ of the dead awakens'),
    'cri': (2, 'Vespéral râle', 'Vesperal rasps'),
    'rugissement': (2, 'Vespéral hurle', 'Vesperal howls'),
    'encensoir': (1, 'L’encensoir siffle', 'The censer swings'),
    'accord': (1, 'Un accord d’orgue tonne', 'An organ chord thunders'),
    'glas': (1, 'Le glas sonne', 'The death knell tolls'),
    'tombe': (3, 'Une colonne d’âme s’abat', 'A soul pillar falls'),
    'fugue': (1, 'Une fugue déchire l’air', 'A fugue tears the air'),
    'notes': (1, 'Une pluie de notes funèbres', 'A rain of funeral notes'),
    'note': (3, 'Une note éclate', 'A note bursts'),
    'dies_irae': (1, 'Dies irae', 'Dies irae'),
    'requiem': (1, 'Le grand requiem commence', 'The great requiem begins'),
    'tuyau_brise': (1, 'Un tuyau d’orgue se brise', 'An organ pipe shatters'),
    'final': (1, 'Le requiem s’achève', 'The requiem ends'),
    'pas': (4, 'La soutane frôle les dalles', 'The cassock brushes the flagstones'),
    'mort': (1, 'Vespéral tombe en poussière', 'Vesperal crumbles to dust'),
    'ambiance': (2, 'Un orgue lointain, des chaînes', 'A distant organ, chains'),
}
FRAPPES = {'eveil': 3.0, 'encensoir': 0.6, 'accord': 0.8, 'glas': 0.7, 'fugue': 0.6, 'notes': 0.8, 'dies_irae': 1.4, 'requiem': 1.2}

YEUX = stamp(['.KKK....KKK.', 'KvaAK..KAavK', 'KvaaK..KaavK', '.KKK....KKK.'], C_VES, glow=GLOW_VES, ay='t', dy=5)
NEZ = stamp(['.K.', 'KkK'], C_VES, ay='c', dy=2)
DENTS = stamp(['owowowowo', 'OkOkOkOkO'], C_VES, ay='b', dy=-1)
DENTS_B = stamp(['OkOkOkOkO', 'owowowowo'], C_VES, ay='t', dy=0)

TUYAUX = [f'tuyau_{k}' for k in range(7)]
LAMBEAUX = [f'lambeau_{k}' for k in range(10)]
FLAMMES = [f'flamme_{k}' for k in range(5)]
CHAINE_OS = ['chaine_0', 'chaine_1', 'chaine_2', 'encensoir']
DOIGTS_G = [f'doigt_g_{k}' for k in range(4)]
DOIGTS_D = [f'doigt_d_{k}' for k in range(4)]
BRAS_D = ['bras_d', 'avant_bras_d', 'main_d'] + DOIGTS_D
BRAS_G = ['bras_g', 'avant_bras_g', 'main_g'] + DOIGTS_G
HAUT = ['torse', 'cou', 'tete', 'machoire', 'couronne', 'orgue']


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    ro = m.bone('robe', (0, 44, 0), 'racine')
    # robe : grande cloche de soutane qui flotte, trois etages qui s'evasent, lambeaux qui pendent
    m.cube(ro, 'robe_haut', (-12, 30, -9), (24, 14, 18), SOUTANE)
    m.cube(ro, 'robe_mid', (-15, 17, -11), (30, 14, 22), SOUTANE, deco={'sides': [ek.tatter(2, seed=1.2)]})
    m.cube(ro, 'robe_bas', (-18, 6, -13), (36, 12, 26), SOUTANE_NUE, deco={'sides': [ek.tatter(4, seed=2.7, holes=0.06)]})
    m.cube(ro, 'robe_dedans', (-15, 4, -10), (30, 4, 20), AME_V)
    for k in range(10):
        a = k * 36 + (8 if k % 2 else 0)
        lb = m.bone(f'lambeau_{k}', (0, 9, 0), ro, rot=(0, a, 0))
        ln = 12 if k % 2 else 15
        m.cube(lb, f'lambeau_{k}_c', (-3.5, 9 - ln, -15), (7, ln, 1), SOUTANE_NUE, rot=(10, 0, 0), origin=(0, 9, -14),
               share=f'lambeau_{ln}', deco={'sides': [ek.tatter(3, seed=0.7 * k)]})
    # ceinture de corde d'or et chapelets d'os
    m.cube(ro, 'ceinture', (-13, 42, -10), (26, 3, 20), OR)
    for s, sx in (('d', 1), ('g', -1)):
        ch = m.bone(f'chapelet_{s}', (6 * sx, 42, -10), ro)
        m.cube(ch, f'chapelet_{s}_c', (6 * sx - 1, 24, -11), (2, 18, 2), OS, share='chapelet')
        m.cube(ch, f'chapelet_{s}_croix', (6 * sx - 3, 22, -11.5), (6, 2, 1), OR, share='croix_h')
        m.cube(ch, f'chapelet_{s}_croix_v', (6 * sx - 1, 18, -11.5), (2, 7, 1), OR, share='croix_v')
    # torse : cage thoracique ouverte sur l'ame, dos de soutane, etole brodee, haut col
    to = m.bone('torse', (0, 44, 0), ro)
    m.cube(to, 'cage', (-11, 45, -9), (22, 21, 14), CAGE)
    m.cube(to, 'colonne', (-3, 45, 3), (6, 22, 4), OS_SOMBRE)
    m.cube(to, 'dos', (-12, 45, 4), (24, 22, 7), SOUTANE)
    for s, sx in (('d', 1), ('g', -1)):
        m.cube(to, f'pan_{s}', (8 * sx - 4, 44, -10), (8, 22, 18), SOUTANE_NUE, share='pan', mirror=sx < 0)
        m.cube(to, f'etole_{s}', (6 * sx - 2, 30, -11.5), (4, 36, 1), OR, rot=(0, 0, 4 * sx), origin=(6 * sx, 66, -11), share='etole',
               mirror=sx < 0)
    m.cube(to, 'col', (-14, 64, -10), (28, 6, 21), SOUTANE)
    m.cube(to, 'col_or', (-14.5, 69, -10.5), (29, 2, 22), OR)
    # epaulieres d'os (omoplates de geant), petites pointes
    for s, sx in (('d', 1), ('g', -1)):
        e = m.bone(f'epaule_{s}', (15 * sx, 66, 0), to, rot=(0, 0, -18 * sx))
        m.cube(e, f'epaule_{s}_c', (15 * sx - 7, 63, -8), (14, 7, 16), OS, share='epaule', mirror=sx < 0)
        for k, z in enumerate((-5, 0, 5)):
            m.cube(e, f'epaule_{s}_p{k}', (15 * sx - 1, 70, z - 1), (2, 5, 2), OS_SOMBRE, rot=(0, 0, -20 * sx), origin=(15 * sx, 70, z),
                   share='epaule_p')
    # orgue dorsal : sommier brode, eventail de sept tuyaux de bronze, flammes d'ame aux bouches
    og = m.bone('orgue', (0, 56, 12), to)
    m.cube(og, 'sommier', (-25, 50, 9), (50, 8, 10), BRONZE_NU)
    m.cube(og, 'sommier_or', (-25.5, 57, 8.5), (51, 2, 11), OR)
    for k, (x, h, w) in enumerate(((-21, 22, 6), (-14, 30, 7), (-7, 38, 8), (0, 46, 9), (7, 38, 8), (14, 30, 7), (21, 22, 6))):
        tb = m.bone(f'tuyau_{k}', (x, 58, 14), og, rot=(0, 0, -x * 0.45))
        m.cube(tb, f'tuyau_{k}_c', (x - w / 2, 58, 14 - w / 2), (w, h, w), BRONZE, share=f'tuyau_{h}')
        m.cube(tb, f'tuyau_{k}_pied', (x - w / 2 - 0.5, 56, 13.5 - w / 2), (w + 1, 3, w + 1), OR, share=f'tuyau_pied_{w}')
        m.cube(tb, f'tuyau_{k}_ame', (x - w / 2 + 1, 58 + h, 14 - w / 2 + 1), (w - 2, 3, w - 2), FLAMME, share=f'tuyau_ame_{w}')
    # cou de vertebres, crane, machoire qui s'ouvre, couronne de cierges
    cou = m.bone('cou', (0, 69, 0), to)
    m.cube(cou, 'vertebres', (-3, 68, -3), (6, 7, 6), OS_SOMBRE)
    te = m.bone('tete', (0, 74, -2), cou)
    m.cube(te, 'crane', (-9, 76, -11), (18, 15, 16), OS, deco={'north': [YEUX, NEZ]})
    m.cube(te, 'pommettes', (-10, 77, -11.5), (20, 4, 5), OS, inflate=0.1)
    m.cube(te, 'maxillaire', (-7, 73, -11.5), (14, 3, 9), OS, deco={'north': [DENTS]})
    ma = m.bone('machoire', (0, 75, -2), te)
    m.cube(ma, 'machoire_c', (-6.5, 69, -11), (13, 4, 9), OS, deco={'north': [DENTS_B]})
    co = m.bone('couronne', (0, 91, -2), te)
    m.cube(co, 'couronne_c', (-10, 91, -11.5), (20, 3, 18), OR)
    for k, (x, z, h) in enumerate(((-6, -7, 6), (-3, -9, 9), (3, -9, 8), (6, -7, 5), (0, 3, 7))):
        m.cube(co, f'cierge_{k}', (x - 1.5, 94, z - 1.5), (3, h, 3), CIRE, share=f'cierge_{h}')
        fl = m.bone(f'flamme_{k}', (x, 94 + h, z), co)
        m.cube(fl, f'flamme_{k}_c', (x - 1, 94 + h, z - 1), (2, 4, 2), FLAMME, share='flamme')
    # bras : manches de soutane evasees, avant-bras d'os (radius et cubitus), longues mains
    for s, sx in (('d', 1), ('g', -1)):
        x = 18 * sx
        b = m.bone(f'bras_{s}', (x, 64, 0), to, rot=(0, 0, 10 * sx))
        m.cube(b, f'manche_{s}', (x - 5, 47, -5), (10, 19, 10), SOUTANE_NUE, share='manche', mirror=sx < 0)
        m.cube(b, f'poignet_{s}', (x - 6.5, 44, -6.5), (13, 5, 13), SOUTANE, share='poignet', mirror=sx < 0,
               deco={'sides': [ek.tatter(2, seed=1.5 + sx)]})
        m.cube(b, f'poignet_or_{s}', (x - 7, 48, -7), (14, 1, 14), OR, share='poignet_or')
        ab = m.bone(f'avant_bras_{s}', (x, 47, 0), b, rot=(0, 0, -6 * sx))
        m.cube(ab, f'radius_{s}', (x - 2.5, 30, -1.5), (2, 18, 2), OS, share='radius')
        m.cube(ab, f'cubitus_{s}', (x + 0.5, 30, -1.5), (2, 18, 2), OS_SOMBRE, share='cubitus')
        mn = m.bone(f'main_{s}', (x, 30, 0), ab)
        m.cube(mn, f'paume_{s}', (x - 3.5, 25, -3), (7, 6, 5), OS, share='paume')
        for k, dz in enumerate((-2.5, -0.8, 0.8, 2.5)):
            dg = m.bone(f'doigt_{s}_{k}', (x, 25, dz), mn)
            ln = 11 if k in (1, 2) else 9
            m.cube(dg, f'doigt_{s}_{k}_a', (x - 1, 25 - ln, dz - 1), (2, ln, 2), OS, share=f'doigt_a_{ln}')
            m.cube(dg, f'doigt_{s}_{k}_b', (x - 0.5, 25 - ln - 6, dz - 0.5), (1, 6, 1), OS_SOMBRE, rot=(-16, 0, 0), origin=(x, 25 - ln, dz),
                   share='doigt_b')
    # encensoir : chaine de trois maillons qui pend de la main droite, encensoir de bronze ajoure, ame qui fume
    p = 'main_d'
    y = 22
    for k in range(3):
        c = m.bone(f'chaine_{k}', (18, y, 0), p)
        m.cube(c, f'chaine_{k}_c', (17, y - 8, -1), (2, 8, 2), CHAINE, share='chaine')
        p, y = c, y - 8
    en = m.bone('encensoir', (18, y, 0), p)
    m.cube(en, 'encensoir_couvercle', (15, y - 5, -3), (6, 5, 6), BRONZE_NU)
    m.cube(en, 'encensoir_coeur', (14, y - 12, -4), (8, 7, 8), AME_V)
    m.cube(en, 'encensoir_cage', (13.5, y - 12.5, -4.5), (9, 8, 9), BRONZE_NU, inflate=0.1)
    m.cube(en, 'encensoir_pied', (15.5, y - 14, -2.5), (5, 2, 5), OR)
    m.cube(en, 'encensoir_croix', (17.5, y, -0.5), (1, 3, 1), OR)
    return m


COLORS = {'racine': 0, 'robe': 0, 'torse': 1, 'tete': 2, 'machoire': 2, 'couronne': 3, 'orgue': 5, 'bras_d': 4, 'bras_g': 4, 'encensoir': 3}


def animations(m):
    import math
    SC = ek.SC

    def M(*ds):                                     # poses absolues : la derniere valeur de chaque os l'emporte
        out = {}
        for d in ds:
            out.update(d)
        return out
    L = 'linear'
    P = ek.key_poses
    ALL = HAUT + BRAS_D + BRAS_G + ['chaine_0']
    ALLC = ALL + ['chaine_1', 'chaine_2']
    # garde : buste penche, tete basse et menacante, encensoir qui pend, main gauche levee comme pour diriger
    pose = {'torse': (-6, 0, 0), 'tete': (-8, 0, 0), 'machoire': (6, 0, 0), 'bras_d': (6, 0, 12), 'avant_bras_d': (26, 0, 0),
            'main_d': (-20, 0, 0), 'chaine_0': (-6, 0, 0), 'bras_g': (30, 0, -18), 'avant_bras_g': (50, 0, 0), 'main_g': (10, 0, 0),
            'doigt_g_0': (10, 0, 0), 'doigt_g_1': (16, 0, 0), 'doigt_g_2': (22, 0, 0), 'doigt_g_3': (28, 0, 0),
            'doigt_d_0': (30, 0, 0), 'doigt_d_1': (34, 0, 0), 'doigt_d_2': (34, 0, 0), 'doigt_d_3': (30, 0, 0)}

    def hem(a, dur, amp=6):
        ek.sway(a, LAMBEAUX, dur, amp, axis=0, phase_step=0.19)

    def candles(a, dur):
        for k, f in enumerate(FLAMMES):
            t0 = (k * 0.37) % 1.0
            ek.cycle(a, f, 'scale', [0, dur * 0.25, dur * 0.5, dur * 0.75, dur],
                     [SC(1.0 + 0.2 * math.sin(6.28 * (t0 + j / 4))) for j in range(5)])

    def pipes(a, frames):
        P(a, frames, 'scale', bones=TUYAUX)

    def swing(a, dur, amp=10):
        ek.sway(a, ['chaine_1', 'chaine_2', 'encensoir'], dur, amp, axis=0, phase_step=0.12)

    # --- repos (4 s) : flotte, se balance doucement, l'encensoir oscille, les cierges vacillent, la machoire claque
    a = m.anim('repos', 4.0, 'loop')
    P(a, [(0, pose), (1.0, M(pose, {'torse': (-4, 6, 2), 'tete': (-6, -8, 2), 'machoire': (14, 0, 0)})),
          (1.4, M(pose, {'torse': (-4, 5, 2), 'tete': (-6, -7, 2), 'machoire': (2, 0, 0)})),
          (2.0, M(pose, {'torse': (-8, 0, 0), 'doigt_g_0': (30, 0, 0), 'doigt_g_1': (36, 0, 0), 'doigt_g_2': (40, 0, 0), 'doigt_g_3': (44, 0, 0)})),
          (3.0, M(pose, {'torse': (-4, -6, -2), 'tete': (-6, 8, -2)})), (4.0, pose)], bones=ALL)
    P(a, [(0, {}), (2.0, {'robe': (0, 2.5, 0)}), (4.0, {})], 'position', bones=['robe'])
    swing(a, 4.0, 8)
    hem(a, 4.0, 6)
    candles(a, 1.0)

    # --- marche (2 s) : glisse en avant, penche, la soutane flotte derriere, l'encensoir traine
    a = m.anim('marche', 2.0, 'loop')
    fr, pr = [], []
    for i in range(9):
        ph = i / 8
        s, c = math.sin(2 * math.pi * ph), math.cos(2 * math.pi * ph)
        fr.append((2.0 * ph, M(pose, {'torse': (-14, 5 * s, 2 * s), 'tete': (-4, -4 * s, 0), 'bras_d': (-4 - 6 * s, 0, 12),
                                      'chaine_0': (-20, 0, 0), 'chaine_1': (-10 + 8 * s, 0, 0), 'bras_g': (24 + 8 * s, 0, -18)}), 'catmullrom'))
        pr.append((2.0 * ph, {'robe': (0, 2.0 * c, 0)}, 'catmullrom'))
    P(a, fr, bones=ALLC)
    P(a, pr, 'position', bones=['robe'])
    P(a, [(0, {k: (-14, 0, 0) for k in LAMBEAUX}), (2.0, {k: (-14, 0, 0) for k in LAMBEAUX})], bones=LAMBEAUX)
    candles(a, 0.8)

    # --- eveil (4,4 s, frappe 3,0) : la soutane vide se gonfle, le crane se dresse, les cierges s'allument, il ouvre les bras :
    #     l'orgue tonne
    a = m.anim('eveil', 4.4, 'once')
    affale = M(pose, {'torse': (-70, 0, 0), 'tete': (-30, 0, 0), 'machoire': (2, 0, 0), 'bras_d': (-30, 0, 30), 'bras_g': (-30, 0, -30),
                      'avant_bras_d': (60, 0, 0), 'avant_bras_g': (60, 0, 0)})
    dresse = M(pose, {'torse': (10, 0, 0), 'tete': (14, 0, 0), 'machoire': (10, 0, 0), 'bras_d': (20, 0, 50), 'bras_g': (20, 0, -50),
                      'avant_bras_d': (10, 0, 0), 'avant_bras_g': (10, 0, 0)})
    tonne = M(dresse, {'torse': (18, 0, 0), 'tete': (30, 0, 0), 'machoire': (40, 0, 0), 'bras_d': (60, 0, 90), 'bras_g': (60, 0, -90),
                       'avant_bras_d': (-10, 0, 0), 'avant_bras_g': (-10, 0, 0), 'main_g': (-30, 0, 0),
                       'doigt_g_0': (-30, 0, 0), 'doigt_g_1': (-30, 0, 0), 'doigt_g_2': (-30, 0, 0), 'doigt_g_3': (-30, 0, 0)})
    P(a, [(0, affale), (1.2, M(affale, {'torse': (-55, 0, 0)})), (2.2, dresse), (2.8, M(tonne, {'machoire': (20, 0, 0)})), (3.0, tonne, L)] +
      [(3.0 + 0.1 * k, M(tonne, {'tete': (30, 0, 3 if k % 2 else -3)}), L) for k in range(1, 7)] + [(3.8, tonne), (4.4, pose)], bones=ALL)
    P(a, [(0, {'robe': SC(0.3)}), (1.0, {'robe': SC(0.5)}), (2.0, {'robe': SC(1.05)}), (2.3, {'robe': SC(1)})], 'scale', bones=['robe'])
    P(a, [(0, {'robe': (0, -26, 0)}), (1.0, {'robe': (0, -20, 0)}), (2.2, {'robe': (0, 3, 0)}), (2.6, {})], 'position', bones=['robe'])
    P(a, [(0, {k: SC(0.01) for k in FLAMMES}), (2.2, {k: SC(0.01) for k in FLAMMES}), (2.5, {k: SC(1.6) for k in FLAMMES}),
          (2.8, {k: SC(1) for k in FLAMMES})], 'scale', bones=FLAMMES)
    pipes(a, [(0, {k: SC(1) for k in TUYAUX}), (2.8, {k: SC(1) for k in TUYAUX}), (3.0, {k: SC(1.12) for k in TUYAUX}, L),
              (3.6, {k: SC(1.06) for k in TUYAUX}), (4.0, {k: SC(1) for k in TUYAUX})])
    hem(a, 1.1, 12)

    # --- encensoir (1,2 s, frappe 0,6) : arme l'encensoir en arriere et le balance en grand arc devant lui
    a = m.anim('encensoir', 1.2, 'once')
    arme = M(pose, {'torse': (4, 34, 0), 'tete': (-4, -20, 0), 'bras_d': (-50, 0, 40), 'avant_bras_d': (10, 0, 0), 'chaine_0': (-40, 0, 0),
                    'chaine_1': (-30, 0, 0), 'chaine_2': (-20, 0, 0), 'bras_g': (20, 0, -40)})
    balance = M(pose, {'torse': (-16, -36, 0), 'tete': (-10, 20, 0), 'bras_d': (100, 0, -30), 'avant_bras_d': (0, 0, 0), 'chaine_0': (30, 0, 0),
                       'chaine_1': (20, 0, 0), 'chaine_2': (10, 0, 0), 'bras_g': (-10, 0, -30)})
    P(a, [(0, pose), (0.45, arme), (0.6, balance, L), (0.72, M(balance, {'chaine_1': (50, 0, 0), 'chaine_2': (40, 0, 0)}), L), (0.95, balance),
          (1.2, pose)], bones=ALLC)
    hem(a, 0.6, 10)

    # --- accord (1,6 s, frappe 0,8) : se cambre, ouvre les bras, la machoire grande ouverte : l'orgue tonne trois fois
    a = m.anim('accord', 1.6, 'once')
    inspire = M(pose, {'torse': (-20, 0, 0), 'tete': (-14, 0, 0), 'bras_d': (-20, 0, 30), 'bras_g': (-20, 0, -30), 'avant_bras_g': (90, 0, 0)})
    chante = M(pose, {'torse': (16, 0, 0), 'tete': (26, 0, 0), 'machoire': (44, 0, 0), 'bras_d': (40, 0, 80), 'bras_g': (40, 0, -80),
                      'avant_bras_d': (-10, 0, 0), 'avant_bras_g': (-10, 0, 0)})
    P(a, [(0, pose), (0.6, inspire), (0.8, chante, L)] + [(0.8 + 0.1 * k, M(chante, {'torse': (16 + (3 if k % 2 else -3), 0, 0)}), L)
                                                         for k in range(1, 6)] + [(1.3, chante), (1.6, pose)], bones=ALL)
    pipes(a, [(0, {k: SC(1) for k in TUYAUX}), (0.6, {k: SC(0.94) for k in TUYAUX}), (0.8, {k: SC(1.18) for k in TUYAUX}, L),
              (1.0, {k: SC(1.04) for k in TUYAUX}), (1.1, {k: SC(1.16) for k in TUYAUX}, L), (1.3, {k: SC(1.03) for k in TUYAUX}),
              (1.6, {k: SC(1) for k in TUYAUX})])
    hem(a, 0.4, 14)

    # --- glas (1,4 s, frappe 0,7) : leve la main gauche tres haut et l'abat comme on tire la corde d'une cloche
    a = m.anim('glas', 1.4, 'once')
    haut = M(pose, {'torse': (12, -10, 0), 'tete': (18, 0, 0), 'bras_g': (170, 0, -10), 'avant_bras_g': (10, 0, 0), 'main_g': (-20, 0, 0),
                    'doigt_g_0': (60, 0, 0), 'doigt_g_1': (70, 0, 0), 'doigt_g_2': (70, 0, 0), 'doigt_g_3': (60, 0, 0)})
    tire = M(pose, {'torse': (-28, 8, 0), 'tete': (-10, 0, 0), 'machoire': (30, 0, 0), 'bras_g': (30, 0, -10), 'avant_bras_g': (20, 0, 0),
                    'main_g': (10, 0, 0), 'doigt_g_0': (70, 0, 0), 'doigt_g_1': (80, 0, 0), 'doigt_g_2': (80, 0, 0), 'doigt_g_3': (70, 0, 0)})
    P(a, [(0, pose), (0.5, haut), (0.7, tire, L), (0.8, M(tire, {'torse': (-24, 8, 0)}), L), (1.1, tire), (1.4, pose)], bones=ALL)
    P(a, [(0, {}), (0.5, {'robe': (0, 4, 0)}), (0.7, {'robe': (0, -3, 0)}, L), (1.1, {'robe': (0, -2, 0)}), (1.4, {})], 'position', bones=['robe'])
    swing(a, 0.7, 16)

    # --- fugue (1,4 s, frappe 0,6) : dirige a deux mains, balaie l'air de gauche a droite
    a = m.anim('fugue', 1.4, 'once')
    ga = M(pose, {'torse': (4, 30, 0), 'tete': (6, -10, 0), 'machoire': (24, 0, 0), 'bras_g': (80, 0, -60), 'bras_d': (70, 0, 20),
                  'avant_bras_g': (10, 0, 0), 'avant_bras_d': (10, 0, 0)})
    dr = M(pose, {'torse': (4, -30, 0), 'tete': (6, 10, 0), 'machoire': (36, 0, 0), 'bras_g': (70, 0, -20), 'bras_d': (80, 0, 60),
                  'avant_bras_g': (10, 0, 0), 'avant_bras_d': (10, 0, 0)})
    P(a, [(0, pose), (0.4, ga), (0.6, dr, L), (0.8, ga, L), (1.0, dr, L), (1.4, pose)], bones=ALL)
    swing(a, 0.4, 14)

    # --- notes (1,8 s, frappe 0,8) : joue dans le vide d'un clavier invisible, doigts qui courent, tete renversee
    a = m.anim('notes', 1.8, 'once')
    joue = M(pose, {'torse': (8, 0, 0), 'tete': (22, 0, 0), 'machoire': (30, 0, 0), 'bras_d': (70, 0, 20), 'bras_g': (70, 0, -20),
                    'avant_bras_d': (20, 0, 0), 'avant_bras_g': (20, 0, 0), 'main_d': (20, 0, 0), 'main_g': (20, 0, 0)})
    fr = [(0, pose), (0.6, joue)]
    for k in range(10):
        t = 0.65 + 0.09 * k
        odd = k % 2
        fr.append((t, M(joue, {f'doigt_{s}_{j}': (60 if (j + k + (s == 'g')) % 2 else 10, 0, 0) for s in 'dg' for j in range(4)} |
                         {'main_d': (20 + (8 if odd else 0), 0, 0), 'main_g': (20 + (0 if odd else 8), 0, 0)}), L))
    fr += [(1.5, joue), (1.8, pose)]
    P(a, fr, bones=ALL)
    pipes(a, [(0, {k: SC(1) for k in TUYAUX})] + [(0.7 + 0.12 * j, {k: SC(1.1 if (i + j) % 3 == 0 else 1) for i, k in enumerate(TUYAUX)}, L)
                                                 for j in range(7)] + [(1.8, {k: SC(1) for k in TUYAUX})])

    # --- dies irae (2,6 s, frappe 1,4) : s'eleve tres haut, bras en croix, hurle ; tout l'orgue tonne
    a = m.anim('dies_irae', 2.6, 'once')
    croix = M(pose, {'torse': (20, 0, 0), 'tete': (34, 0, 0), 'machoire': (50, 0, 0), 'bras_d': (90, 0, 90), 'bras_g': (90, 0, -90),
                     'avant_bras_d': (0, 0, 0), 'avant_bras_g': (0, 0, 0), 'main_d': (0, 0, 0), 'main_g': (-20, 0, 0),
                     'doigt_g_0': (-20, 0, 0), 'doigt_g_1': (-20, 0, 0), 'doigt_g_2': (-20, 0, 0), 'doigt_g_3': (-20, 0, 0)})
    vib = [(1.4 + 0.08 * k, M(croix, {'tete': (34, 3 if k % 2 else -3, 0), 'torse': (20, 0, 2 if k % 2 else -2)}), L) for k in range(10)]
    P(a, [(0, pose), (0.8, M(croix, {'machoire': (10, 0, 0), 'tete': (10, 0, 0)})), (1.4, croix, L)] + vib + [(2.3, croix), (2.6, pose)],
      bones=ALL)
    P(a, [(0, {}), (1.0, {'robe': (0, 20, 0)}), (1.4, {'robe': (0, 24, 0)}), (2.3, {'robe': (0, 22, 0)}), (2.6, {})], 'position', bones=['robe'])
    pipes(a, [(0, {k: SC(1) for k in TUYAUX}), (1.3, {k: SC(0.92) for k in TUYAUX}), (1.4, {k: SC(1.24) for k in TUYAUX}, L),
              (2.0, {k: SC(1.12) for k in TUYAUX}), (2.6, {k: SC(1) for k in TUYAUX})])
    P(a, [(0, {k: SC(1) for k in FLAMMES}), (1.4, {k: SC(2.0) for k in FLAMMES}, L), (2.6, {k: SC(1) for k in FLAMMES})], 'scale', bones=FLAMMES)
    hem(a, 0.5, 18)

    # --- requiem (2,6 s, frappe 1,2) : se tourne vers l'orgue de la rotonde, joue a deux mains, la tete renversee chante
    a = m.anim('requiem', 2.6, 'once')
    orgue = M(pose, {'torse': (10, 0, 0), 'tete': (28, 0, 0), 'machoire': (36, 0, 0), 'bras_d': (60, 0, 30), 'bras_g': (60, 0, -30),
                     'avant_bras_d': (30, 0, 0), 'avant_bras_g': (30, 0, 0), 'main_d': (30, 0, 0), 'main_g': (30, 0, 0)})
    fr = [(0, pose), (0.8, orgue), (1.2, M(orgue, {'torse': (14, 0, 0)}), L)]
    for k in range(10):
        fr.append((1.25 + 0.1 * k, M(orgue, {'main_d': (30 + (14 if k % 2 else 0), 0, 0), 'main_g': (30 + (0 if k % 2 else 14), 0, 0),
                                             'machoire': (36 + (8 if k % 3 == 0 else 0), 0, 0)}), L))
    fr += [(2.6, orgue)]
    P(a, fr, bones=ALL)
    pipes(a, [(0, {k: SC(1) for k in TUYAUX}), (1.2, {k: SC(1.2) for k in TUYAUX}, L), (1.6, {k: SC(1.08) for k in TUYAUX}),
              (2.0, {k: SC(1.16) for k in TUYAUX}), (2.6, {k: SC(1.1) for k in TUYAUX})])
    hem(a, 0.6, 12)

    # --- degats (0,5 s) : encaisse, le crane part en arriere, la machoire claque
    a = m.anim('degats', 0.5, 'once')
    choc = M(pose, {'torse': (12, 8, 0), 'tete': (18, -10, 6), 'machoire': (24, 0, 0), 'bras_g': (40, 0, -30), 'bras_d': (20, 0, 24)})
    P(a, [(0, pose), (0.08, choc, L), (0.25, M(choc, {'torse': (-4, -6, 0), 'machoire': (2, 0, 0)})), (0.5, pose)], bones=ALL)

    # --- mort (3,6 s, figee) : hurle une derniere fois, les cierges s'eteignent, il s'effondre : la soutane retombe vide
    a = m.anim('mort', 3.6, 'hold')
    hurle = M(pose, {'torse': (20, 0, 0), 'tete': (36, 0, 0), 'machoire': (50, 0, 0), 'bras_d': (60, 0, 70), 'bras_g': (60, 0, -70)})
    tombe = M(pose, {'torse': (-70, 0, -10), 'tete': (-30, 20, 0), 'machoire': (40, 0, 0), 'bras_d': (-40, 0, 40), 'bras_g': (-40, 0, -40),
                     'avant_bras_d': (40, 0, 0), 'avant_bras_g': (40, 0, 0), 'chaine_0': (60, 0, 0)})
    P(a, [(0, pose), (0.6, hurle), (1.2, M(hurle, {'tete': (30, 0, 0)})), (2.0, tombe, L), (2.15, M(tombe, {'torse': (-64, 0, -10)})), (3.6, tombe)],
      bones=ALL)
    P(a, [(0, {}), (1.2, {'robe': (0, 4, 0)}), (2.0, {'robe': (0, -16, 0)}, L), (3.6, {'robe': (0, -22, 0)})], 'position', bones=['robe'])
    P(a, [(0, {'robe': SC(1)}), (2.0, {'robe': SC(0.9)}), (3.6, {'robe': SC(0.55)})], 'scale', bones=['robe'])
    P(a, [(0, {k: SC(1) for k in FLAMMES}), (1.0, {k: SC(1.5) for k in FLAMMES}), (1.6, {k: SC(0.01) for k in FLAMMES}), (3.6, {k: SC(0.01) for k in FLAMMES})],
      'scale', bones=FLAMMES)
    P(a, [(0, {k: (0, 0, 0) for k in TUYAUX}), (2.0, {k: (0, 0, 0) for k in TUYAUX}),
          (2.6, {k: (-20 - 6 * i, 0, (i - 3) * 8) for i, k in enumerate(TUYAUX)}, L), (3.6, {k: (-34 - 4 * i, 0, (i - 3) * 10) for i, k in enumerate(TUYAUX)})],
      bones=TUYAUX)
