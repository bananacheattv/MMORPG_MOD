# -*- coding: utf-8 -*-
"""Ronceraine, la Reine des Ronces : boss des Jardins Suspendus. Les serres royales, abandonnees aux ronces, ont couronne
leur reine : un grand corps de lianes tressees et herissees d'epines qui sort d'un noeud de ronces, huit vrilles epineuses
rampant autour d'elle comme une traine. Un masque de bois pale aux yeux d'or, une chevelure de lierre, et pour couronne une
immense rose cramoisie dont le coeur de pollen luit. Dans sa poitrine, derriere des barreaux de lianes, bourdonne une ruche
doree. Son bras droit finit en fouet de ronce, le gauche en serre de quatre longues epines ; deux boutons de rose poussent
dans son dos et crachent des graines.

Attaques : fouet (balaye devant elle d'un fouet de ronce), etreinte (abat ses bras : des ronces jaillissent en cercle sous
ses cibles et les enserrent), graines (ses boutons de rose crachent des cosses qui eclatent en roncier), essaim (ouvre sa
poitrine : un essaim sort de la ruche et pourchasse un joueur), petales (tourbillonne : une spirale de petales tranchants
s'abat autour d'elle), saisie (lance sa serre, agrippe le joueur le plus loin et le ramene a elle), communion (leve les bras
vers le ciel : le soleil la nourrit par les lys solaires du jardin)."""
import entity_kit as ek
from entity_kit import stamp
from style import (C_RON, GLOW_RON, LIANE, LIANE_SOMBRE, VRILLE, FEUILLE, FEUILLE_SOMBRE, PETALE, PETALE_SOMBRE, BOUTON, POLLEN,
                   POLLEN_VIF, RUCHE, EPINE, MASQUE)

KEY = 'ronceraine'
TITLE = 'Ronceraine, la Reine des Ronces'
CLS = 'Ronceraine'
ENTITY_CLASS = 'RonceraineEntity'
VISIBLE_BOX = (2.0, 4.6, 0)
VIEW_SCALE = 2.4
SHEET_SCALE = 1.4
GIF_SCALE = 1.5
NOMS = ('Ronceraine, la Reine des Ronces', 'Ronceraine, the Bramble Queen')
SONS = {
    'eveil': (1, 'Les ronces se nouent et s’ouvrent', 'The brambles knot and open'),
    'cri': (2, 'Ronceraine siffle', 'Ronceraine hisses'),
    'rugissement': (2, 'Ronceraine hurle', 'Ronceraine shrieks'),
    'fouet': (1, 'Le fouet de ronce claque', 'The bramble whip cracks'),
    'etreinte': (1, 'Les ronces jaillissent du sol', 'Brambles burst from the ground'),
    'ronce': (3, 'Une ronce se referme', 'A bramble snaps shut'),
    'graines': (1, 'Les boutons de rose crachent leurs graines', 'The rosebuds spit their seeds'),
    'cosse': (3, 'Une cosse éclate', 'A seed pod bursts'),
    'essaim': (1, 'Un essaim jaillit de la ruche', 'A swarm bursts from the hive'),
    'bourdon': (2, 'L’essaim bourdonne', 'The swarm buzzes'),
    'petales': (1, 'Un tourbillon de pétales', 'A whirl of petals'),
    'saisie': (1, 'La serre de ronce agrippe', 'The bramble claw grabs'),
    'communion': (1, 'Le soleil nourrit Ronceraine', 'The sun feeds Ronceraine'),
    'lys_brise': (1, 'Un lys solaire se brise', 'A sun lily breaks'),
    'eclosion': (1, 'Une éclosion solaire aveuglante', 'A blinding solar bloom'),
    'pas': (4, 'Les ronces rampent', 'Brambles creep'),
    'mort': (1, 'Ronceraine se fane', 'Ronceraine withers'),
    'ambiance': (2, 'Les feuilles bruissent, l’essaim bourdonne', 'Leaves rustle, the swarm hums'),
}
FRAPPES = {'eveil': 3.0, 'fouet': 0.6, 'etreinte': 0.8, 'graines': 0.7, 'essaim': 0.8, 'petales': 0.9, 'saisie': 0.5, 'communion': 1.4}

YEUX = stamp(['KK........KK', 'KgGK....KGgK', '.KooK..KooK.', '..KK....KK..'], C_RON, glow=GLOW_RON, ay='t', dy=5)
BOUCHE = stamp(['..kKKKKk..', '.K.k..k.K.', 'K........K'], C_RON, ay='b', dy=-3)

N_VRILLES = 8
VRILLES = [f'vrille_{k}' for k in range(N_VRILLES)]
VRILLES_B = [f'vrille_{k}_b' for k in range(N_VRILLES)]
LIERRE = [f'lierre_{k}' for k in range(6)]
FOUET = ['fouet_0', 'fouet_1', 'fouet_2']
GRIFFES = ['griffe_0', 'griffe_1', 'griffe_2', 'griffe_3']
PETALES = [f'petale{r}_{k}' for r, n in ((1, 5), (2, 7), (3, 9)) for k in range(n)]
BRAS_D = ['bras_d', 'avant_bras_d'] + FOUET
BRAS_G = ['bras_g', 'avant_bras_g', 'main_g'] + GRIFFES
HAUT = ['torse', 'tete', 'couronne', 'cou']
DOS = ['bouton_d', 'bouton_g', 'bouton_d_b', 'bouton_g_b']


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    so = m.bone('socle', (0, 0, 0), 'racine')
    m.cube(so, 'noeud', (-20, 0, -16), (40, 12, 32), LIANE_SOMBRE)
    m.cube(so, 'noeud_haut', (-15, 10, -12), (30, 8, 24), LIANE)
    for k, (x, z, rx, rz) in enumerate(((-16, -12, -20, 30), (16, -12, -20, -30), (-17, 12, 20, 30), (17, 12, 20, -30), (0, -16, -34, 0), (0, 15, 34, 0))):
        m.cube(so, f'boucle_{k}', (x - 2, 6, z - 2), (4, 14, 4), VRILLE, rot=(rx, 0, rz), origin=(x, 6, z), share='boucle')
    # vrilles : huit traines epineuses qui rampent autour du noeud (os au centre, tournes en etoile)
    for k in range(N_VRILLES):
        yaw = k * 360 / N_VRILLES + (11 if k % 2 else 0)
        ln = 22 if k % 2 == 0 else 18
        v = m.bone(f'vrille_{k}', (0, 4, 0), so, rot=(0, yaw, 0))
        m.cube(v, f'vrille_{k}_a', (-3, 0, -14 - ln), (6, 5, ln), VRILLE, share=f'vrille_a_{ln}')
        vb = m.bone(f'vrille_{k}_b', (0, 2, -12 - ln), v)
        m.cube(vb, f'vrille_{k}_c', (-2, 0, -28 - ln), (4, 4, 16), VRILLE, share='vrille_c')
        m.cube(vb, f'vrille_{k}_p', (-1, 0, -34 - ln), (2, 3, 6), EPINE, share='vrille_p')
        if k % 2 == 0:
            m.cube(v, f'vrille_{k}_f', (-5, 4, -10 - ln), (10, 1, 8), FEUILLE, rot=(0, 30, 0), origin=(0, 4, -6 - ln), share='vrille_f')
    # taille : colonne de lianes tressees, jupe de sepales qui s'evase
    ba = m.bone('bassin', (0, 18, 0), so)
    m.cube(ba, 'taille', (-9, 16, -7), (18, 28, 14), LIANE)
    for k in range(7):
        s = m.bone(f'sepale_{k}', (0, 42, 0), ba, rot=(0, k * 360 / 7, 0))
        m.cube(s, f'sepale_{k}_c', (-7, 18, -12), (14, 24, 2), FEUILLE if k % 2 else FEUILLE_SOMBRE, rot=(24, 0, 0), origin=(0, 42, -10),
               share=f'sepale_{k % 2}', deco={'sides': [ek.tatter(3, seed=0.8 + k)]})
    # torse : buste de lianes, corsage de feuilles, ruche doree derriere des barreaux, collerette d'epines
    to = m.bone('torse', (0, 44, 0), ba)
    m.cube(to, 'buste', (-13, 44, -9), (26, 24, 18), LIANE)
    m.cube(to, 'ventre', (-10, 40, -8), (20, 6, 16), LIANE_SOMBRE)
    ru = m.bone('ruche', (0, 54, -10), to)
    m.cube(ru, 'ruche_c', (-6, 48, -12), (12, 12, 3), RUCHE)
    for k, y in enumerate((49.5, 53.5, 57.5)):
        m.cube(to, f'barreau_{k}', (-8, y, -13.5), (16, 2, 2), LIANE_SOMBRE, share='barreau')
    m.cube(to, 'barreau_v', (-1, 47, -13.6), (2, 14, 2), LIANE_SOMBRE)
    for s, sx in (('d', 1), ('g', -1)):
        m.cube(to, f'corsage_{s}', (-6 + 6 * sx, 42, -11), (12, 20, 2), FEUILLE, rot=(0, 0, -16 * sx), origin=(6 * sx, 42, -10), share='corsage',
               mirror=sx < 0)
    m.cube(to, 'collerette', (-15, 66, -11), (30, 4, 22), LIANE_SOMBRE, inflate=0.2)
    for k, x in enumerate((-12, -6, 0, 6, 12)):
        m.cube(to, f'epine_col_{k}', (x - 1, 70, -10), (2, 6, 2), EPINE, rot=(-20, 0, x * 2), origin=(x, 70, -9), share='epine_col')
    # epaulieres : grandes feuilles
    for s, sx in (('d', 1), ('g', -1)):
        e = m.bone(f'epaule_{s}', (14 * sx, 66, 0), to, rot=(0, 0, -24 * sx))
        m.cube(e, f'epaule_{s}_f', (14 * sx - 9, 66, -11), (18, 3, 22), FEUILLE, share='epaule', mirror=sx < 0,
               deco={'sides': [ek.tatter(2, seed=2.0 + sx)]})
        m.cube(e, f'epaule_{s}_b', (14 * sx - 7, 68, -9), (14, 2, 18), FEUILLE_SOMBRE, share='epaule_b', mirror=sx < 0)
    # boutons de rose dorsaux (os pour les gonfler)
    for s, sx in (('d', 1), ('g', -1)):
        b = m.bone(f'bouton_{s}', (9 * sx, 62, 8), to, rot=(26, 0, -14 * sx))
        m.cube(b, f'bouton_{s}_tige', (9 * sx - 1.5, 62, 6.5), (3, 22, 3), VRILLE, share='tige_bouton')
        m.cube(b, f'bouton_{s}_feuille', (9 * sx - 6, 72, 4), (12, 1, 8), FEUILLE, rot=(0, 0, 20 * sx), origin=(9 * sx, 72, 8), share='feuille_bouton',
               mirror=sx < 0)
        bb = m.bone(f'bouton_{s}_b', (9 * sx, 84, 8), b)
        m.cube(bb, f'bouton_{s}_sepales', (9 * sx - 5, 82, 3), (10, 4, 10), FEUILLE, share='sepales_bouton')
        m.cube(bb, f'bouton_{s}_c', (9 * sx - 4, 85, 4), (8, 10, 8), BOUTON, share='bouton')
        m.cube(bb, f'bouton_{s}_pointe', (9 * sx - 2, 95, 6), (4, 3, 4), PETALE_SOMBRE, share='pointe_bouton')
    # tete : masque de bois pale aux yeux d'or, diademe d'epines, chevelure de lierre
    cou = m.bone('cou', (0, 68, 0), to)
    m.cube(cou, 'cou_c', (-4, 68, -4), (8, 8, 8), LIANE)
    te = m.bone('tete', (0, 74, -1), cou)
    m.cube(te, 'masque', (-8, 75, -11), (16, 17, 13), MASQUE, deco={'north': [YEUX, BOUCHE]})
    m.cube(te, 'menton', (-5, 71, -10), (10, 5, 10), MASQUE)
    m.cube(te, 'pommettes', (-9, 79, -10), (18, 4, 6), MASQUE, inflate=0.1)
    m.cube(te, 'arriere', (-7, 76, 2), (14, 15, 6), LIANE_SOMBRE)
    for k, (x, ln) in enumerate(((-6, 4), (-3, 6), (0, 8), (3, 6), (6, 4))):
        m.cube(te, f'diademe_{k}', (x - 1, 92, -10), (2, ln, 2), EPINE, rot=(-12, 0, -x * 3), origin=(x, 92, -9), share=f'diademe_{ln}')
    for k, (x, z, ln) in enumerate(((-8, -2, 26), (-6, 5, 30), (-2, 7, 34), (2, 7, 32), (6, 5, 28), (8, -2, 24))):
        li = m.bone(f'lierre_{k}', (x, 90, z), te)
        m.cube(li, f'lierre_{k}_c', (x - 1.5, 90 - ln, z - 1), (3, ln, 2), FEUILLE_SOMBRE, share=f'lierre_{ln}',
               deco={'sides': [ek.tatter(2, seed=0.3 * k)]})
        m.cube(li, f'lierre_{k}_f', (x - 3, 90 - ln + 4, z - 2), (6, 5, 1), FEUILLE, share='lierre_f')
    # couronne : immense rose cramoisie (trois couronnes de petales), coeur de pollen, sepales
    co = m.bone('couronne', (0, 92, 2), te)
    m.cube(co, 'coeur_rose', (-5, 92, -3), (10, 8, 10), POLLEN)
    m.cube(co, 'pistil', (-2, 100, 0), (4, 3, 4), POLLEN_VIF)
    for r, (n, w, h, ry, rx, dz, y0) in enumerate(((5, 9, 12, 0, -14, 6, 93), (7, 13, 15, 26, -34, 10, 92), (9, 17, 17, 9, -56, 14, 91)), start=1):
        for k in range(n):
            pb = m.bone(f'petale{r}_{k}', (0, y0, 2), co, rot=(0, k * 360 / n + ry, 0))
            m.cube(pb, f'petale{r}_{k}_c', (-w / 2, y0, 2 - dz - 2), (w, h, 2), PETALE, rot=(rx, 0, 0), origin=(0, y0, 2 - dz),
                   share=f'petale_{r}')
    for k in range(5):
        sb = m.bone(f'sepale_rose_{k}', (0, 91, 2), co, rot=(0, k * 72 + 36, 0))
        m.cube(sb, f'sepale_rose_{k}_c', (-3, 90, -16), (6, 2, 16), FEUILLE, rot=(-14, 0, 0), origin=(0, 91, -2), share='sepale_rose')
    # bras droit : liane, avant-bras de ronce, fouet epineux en trois segments
    for s, sx in (('d', 1), ('g', -1)):
        x = 19 * sx
        b = m.bone(f'bras_{s}', (x, 64, 0), to, rot=(0, 0, 14 * sx))
        m.cube(b, f'epaule_noeud_{s}', (x - 5, 58, -5), (10, 7, 10), LIANE_SOMBRE, share='epaule_noeud', mirror=sx < 0)
        m.cube(b, f'bras_{s}_c', (x - 4, 46, -4), (8, 20, 8), LIANE, share='bras', mirror=sx < 0)
        ab = m.bone(f'avant_bras_{s}', (x, 47, 0), b, rot=(0, 0, -10 * sx))
        m.cube(ab, f'coude_{s}', (x - 4.5, 44, -4.5), (9, 5, 9), LIANE_SOMBRE, share='coude', mirror=sx < 0)
        m.cube(ab, f'avant_bras_{s}_c', (x - 3.5, 30, -3.5), (7, 16, 7), VRILLE, share='avant_bras', mirror=sx < 0)
        m.cube(ab, f'brassard_{s}', (x - 5, 36, -5), (10, 3, 10), FEUILLE, share='brassard', mirror=sx < 0)
    f0 = m.bone('fouet_0', (19, 30, 0), 'avant_bras_d')
    m.cube(f0, 'fouet_0_c', (16.5, 18, -2.5), (5, 13, 5), VRILLE)
    m.cube(f0, 'fouet_0_rose', (14, 27, -5), (10, 5, 10), BOUTON)
    f1 = m.bone('fouet_1', (19, 18, 0), f0)
    m.cube(f1, 'fouet_1_c', (17, 6, -2), (4, 13, 4), VRILLE)
    f2 = m.bone('fouet_2', (19, 6, 0), f1)
    m.cube(f2, 'fouet_2_c', (17.5, -5, -1.5), (3, 12, 3), EPINE)
    m.cube(f2, 'fouet_2_p', (17, -9, -2), (4, 4, 4), PETALE_SOMBRE)
    mg = m.bone('main_g', (-19, 30, 0), 'avant_bras_g')
    m.cube(mg, 'paume', (-23.5, 23, -4.5), (9, 8, 9), LIANE_SOMBRE)
    for k, (dx, dz) in enumerate(((-3, -3), (2, -3), (-3, 3), (2, 3))):
        g = m.bone(f'griffe_{k}', (-19 + dx, 24, dz), mg)
        m.cube(g, f'griffe_{k}_a', (-20 + dx, 11, dz - 1), (2, 14, 2), EPINE, share='griffe_a')
        m.cube(g, f'griffe_{k}_b', (-19.5 + dx, 3, dz - 0.5), (1, 9, 1), EPINE, rot=(-20, 0, 0), origin=(-19 + dx, 11, dz), share='griffe_b')
    return m


COLORS = {'racine': 0, 'socle': 0, 'bassin': 1, 'torse': 1, 'tete': 2, 'couronne': 3, 'bras_d': 4, 'bras_g': 4, 'ruche': 5, 'bouton_d': 3,
          'bouton_g': 3}


def animations(m):
    M, SC = ek.M, ek.SC
    L = 'linear'
    P = ek.key_poses
    ALL = HAUT + BRAS_D + BRAS_G + ['bouton_d', 'bouton_g']
    # garde : port de reine, tete haute, fouet qui pend en boucle, serre entrouverte
    pose = {'torse': (-4, 0, 0), 'tete': (4, 0, 0), 'couronne': (-6, 0, 0), 'bras_d': (8, 0, 14), 'avant_bras_d': (24, 0, 0),
            'fouet_0': (16, 0, 0), 'fouet_1': (22, 0, 0), 'fouet_2': (26, 0, 0), 'bras_g': (10, 0, -14), 'avant_bras_g': (30, 0, 0),
            'main_g': (-10, 0, 0), 'griffe_0': (14, 0, 0), 'griffe_1': (14, 0, 0), 'griffe_2': (-14, 0, 0), 'griffe_3': (-14, 0, 0)}

    def trail(a, dur, amp=6, step=0.17):
        ek.sway(a, VRILLES, dur, amp, axis=1, phase_step=step)
        ek.sway(a, VRILLES_B, dur, amp * 1.6, axis=1, phase_step=step, offset=0.2)

    def hair(a, dur, amp=6):
        ek.sway(a, LIERRE, dur, amp, axis=0, phase_step=0.21)

    def bloom(a, frames):
        P(a, frames, 'scale', bones=['couronne'])

    def hive(a, frames):
        P(a, frames, 'scale', bones=['ruche'])

    # --- repos (4 s) : souffle lent, la rose ondule, la ruche palpite, les vrilles rampent, le lierre flotte
    a = m.anim('repos', 4.0, 'loop')
    P(a, [(0, pose), (1.0, M(pose, {'torse': (-2, 6, 2), 'tete': (2, -8, 2), 'couronne': (-8, 0, 3), 'fouet_2': (36, 0, 0)})),
          (2.0, M(pose, {'torse': (-6, 0, 0), 'griffe_0': (24, 0, 0), 'griffe_1': (24, 0, 0), 'griffe_2': (-24, 0, 0), 'griffe_3': (-24, 0, 0)})),
          (3.0, M(pose, {'torse': (-2, -6, -2), 'tete': (2, 8, -2), 'couronne': (-8, 0, -3), 'fouet_2': (18, 0, 0)})), (4.0, pose)], bones=ALL)
    P(a, [(0, {}), (2.0, {'torse': (0, 1.2, 0)}), (4.0, {})], 'position', bones=['torse'])
    hive(a, [(0, {'ruche': SC(1)}), (0.5, {'ruche': SC(1.12)}), (1.0, {'ruche': SC(1)}), (2.0, {'ruche': SC(1)}), (2.5, {'ruche': SC(1.12)}),
             (3.0, {'ruche': SC(1)}), (4.0, {'ruche': SC(1)})])
    bloom(a, [(0, {'couronne': SC(1)}), (2.0, {'couronne': SC(1.04)}), (4.0, {'couronne': SC(1)})])
    trail(a, 4.0, 5)
    hair(a, 4.0, 7)

    # --- marche (2 s) : glisse sur ses ronces, les vrilles ondulent vite, le buste se balance
    import math
    a = m.anim('marche', 2.0, 'loop')
    fr, pr = [], []
    for i in range(9):
        ph = i / 8
        s, c = math.sin(2 * math.pi * ph), math.cos(2 * math.pi * ph)
        fr.append((2.0 * ph, M(pose, {'torse': (-8, 6 * s, 3 * s), 'tete': (6, -4 * s, -2 * s), 'couronne': (-6, 0, -4 * s),
                                      'bras_d': (8 - 10 * s, 0, 8), 'fouet_1': (22 + 10 * s, 0, 0), 'fouet_2': (26 + 14 * s, 0, 0),
                                      'bras_g': (10 + 10 * s, 0, -8)}), 'catmullrom'))
        pr.append((2.0 * ph, {'bassin': (0, 1.5 * c, 0)}, 'catmullrom'))
    P(a, fr, bones=ALL)
    P(a, pr, 'position', bones=['bassin'])
    trail(a, 1.0, 12, 0.13)
    hair(a, 1.0, 10)

    # --- eveil (4,4 s, frappe 3,0) : le noeud de ronces s'ouvre, elle se deploie, la rose eclot, elle hurle et fait claquer son fouet
    a = m.anim('eveil', 4.4, 'once')
    replie = M(pose, {'torse': (-60, 0, 0), 'tete': (30, 0, 0), 'couronne': (20, 0, 0), 'bras_d': (-20, 0, 40), 'bras_g': (-20, 0, -40),
                      'avant_bras_d': (80, 0, 0), 'avant_bras_g': (80, 0, 0), 'fouet_0': (60, 0, 0), 'fouet_1': (60, 0, 0)})
    deploie = M(pose, {'torse': (14, 0, 0), 'tete': (16, 0, 0), 'couronne': (-14, 0, 0), 'bras_d': (30, 0, 70), 'bras_g': (30, 0, -70),
                       'avant_bras_d': (-10, 0, 0), 'avant_bras_g': (-10, 0, 0), 'fouet_0': (-10, 0, 0), 'fouet_1': (-20, 0, 0), 'fouet_2': (-20, 0, 0),
                       'griffe_0': (-20, 0, 0), 'griffe_1': (-20, 0, 0), 'griffe_2': (20, 0, 0), 'griffe_3': (20, 0, 0)})
    hurle = M(deploie, {'torse': (20, 0, 0), 'tete': (24, 0, 0), 'bras_d': (150, 0, 30), 'avant_bras_d': (-20, 0, 0), 'fouet_0': (-40, 0, 0),
                        'fouet_1': (-50, 0, 0), 'fouet_2': (-40, 0, 0)})
    claque = M(pose, {'torse': (-20, -20, 0), 'tete': (6, 10, 0), 'bras_d': (60, 0, -20), 'avant_bras_d': (0, 0, 0), 'fouet_0': (10, 0, 0),
                      'fouet_1': (0, 0, 0), 'fouet_2': (0, 0, 0), 'bras_g': (20, 0, -40)})
    P(a, [(0, replie), (1.4, M(replie, {'torse': (-40, 0, 0)})), (2.2, deploie), (2.7, hurle), (3.0, claque, L), (3.15, M(claque, {'fouet_2': (30, 0, 0)})),
          (3.7, claque), (4.4, pose)], bones=ALL)
    P(a, [(0, {'bassin': SC(0.12)}), (0.8, {'bassin': SC(0.2)}), (1.8, {'bassin': SC(0.9)}), (2.2, {'bassin': SC(1.04)}), (2.5, {'bassin': SC(1)})],
      'scale', bones=['bassin'])
    P(a, [(0, {'bassin': (0, -10, 0)}), (1.8, {'bassin': (0, -2, 0)}), (2.2, {'bassin': (0, 2, 0)}), (2.6, {})], 'position', bones=['bassin'])
    bloom(a, [(0, {'couronne': SC(0.1)}), (2.0, {'couronne': SC(0.2)}), (2.45, {'couronne': SC(1.2)}), (2.7, {'couronne': SC(0.95)}),
              (3.0, {'couronne': SC(1)})])
    P(a, [(0, {k: (-50, 0, 0) for k in VRILLES}), (1.0, {k: (-40, 0, 0) for k in VRILLES}), (2.0, {k: (-10, 0, 0) for k in VRILLES}),
          (2.3, {k: (4, 0, 0) for k in VRILLES}), (2.6, {k: (0, 0, 0) for k in VRILLES})], bones=VRILLES)
    hair(a, 1.1, 14)

    # --- fouet (1,2 s, frappe 0,6) : arme le fouet par-dessus l'epaule et le fait claquer en arc devant elle
    a = m.anim('fouet', 1.2, 'once')
    arme = M(pose, {'torse': (6, 40, 0), 'tete': (4, -20, 0), 'bras_d': (130, 0, 60), 'avant_bras_d': (-20, 0, 0), 'fouet_0': (-50, 0, 0),
                    'fouet_1': (-50, 0, 0), 'fouet_2': (-40, 0, 0), 'bras_g': (20, 0, -30)})
    balaie = M(pose, {'torse': (-14, -36, 0), 'tete': (6, 18, 0), 'bras_d': (80, 0, -40), 'avant_bras_d': (-4, 0, 0), 'fouet_0': (0, 0, 0),
                      'fouet_1': (0, 0, 0), 'fouet_2': (0, 0, 0), 'bras_g': (-10, 0, -30)})
    P(a, [(0, pose), (0.45, arme), (0.6, balaie, L), (0.7, M(balaie, {'fouet_1': (30, 0, 0), 'fouet_2': (40, 0, 0)}), L), (0.9, balaie),
          (1.2, pose)], bones=ALL)
    trail(a, 0.6, 10)

    # --- etreinte (1,6 s, frappe 0,8) : leve les deux bras, les abat ; les vrilles plongent dans le sol
    a = m.anim('etreinte', 1.6, 'once')
    leve = M(pose, {'torse': (16, 0, 0), 'tete': (16, 0, 0), 'couronne': (-10, 0, 0), 'bras_d': (160, 0, 20), 'bras_g': (160, 0, -20),
                    'avant_bras_d': (-20, 0, 0), 'avant_bras_g': (-20, 0, 0), 'griffe_0': (-30, 0, 0), 'griffe_1': (-30, 0, 0),
                    'griffe_2': (30, 0, 0), 'griffe_3': (30, 0, 0)})
    abat = M(pose, {'torse': (-34, 0, 0), 'tete': (10, 0, 0), 'bras_d': (50, 0, 30), 'bras_g': (50, 0, -30), 'avant_bras_d': (10, 0, 0),
                    'avant_bras_g': (10, 0, 0), 'griffe_0': (30, 0, 0), 'griffe_1': (30, 0, 0), 'griffe_2': (-30, 0, 0), 'griffe_3': (-30, 0, 0)})
    P(a, [(0, pose), (0.6, leve), (0.8, abat, L), (0.9, M(abat, {'torse': (-30, 0, 0)}), L), (1.25, abat), (1.6, pose)], bones=ALL)
    P(a, [(0, {k: (0, 0, 0) for k in VRILLES}), (0.6, {k: (-14, 0, 0) for k in VRILLES}), (0.8, {k: (16, 0, 0) for k in VRILLES}, L),
          (1.25, {k: (12, 0, 0) for k in VRILLES}), (1.6, {k: (0, 0, 0) for k in VRILLES})], bones=VRILLES)
    P(a, [(0, {}), (0.6, {'bassin': (0, 2, 0)}), (0.8, {'bassin': (0, -5, -2)}, L), (1.25, {'bassin': (0, -5, -2)}), (1.6, {})], 'position', bones=['bassin'])

    # --- graines (1,6 s, frappe 0,7) : se cambre, les boutons de rose enflent, elle se plie : ils crachent
    a = m.anim('graines', 1.6, 'once')
    cambre = M(pose, {'torse': (18, 0, 0), 'tete': (14, 0, 0), 'bras_d': (20, 0, 40), 'bras_g': (20, 0, -40), 'bouton_d': (10, 0, 0),
                      'bouton_g': (10, 0, 0)})
    plie = M(pose, {'torse': (-26, 0, 0), 'tete': (8, 0, 0), 'bras_d': (-20, 0, 30), 'bras_g': (-20, 0, -30), 'bouton_d': (-30, 0, 0),
                    'bouton_g': (-30, 0, 0)})
    P(a, [(0, pose), (0.55, cambre), (0.7, plie, L), (0.8, M(plie, {'torse': (-22, 0, 0)}), L), (1.2, plie), (1.6, pose)], bones=ALL)
    P(a, [(0, {'bouton_d_b': SC(1), 'bouton_g_b': SC(1)}), (0.55, {'bouton_d_b': SC(1.6), 'bouton_g_b': SC(1.6)}),
          (0.68, {'bouton_d_b': SC(1.75), 'bouton_g_b': SC(1.75)}, L), (0.76, {'bouton_d_b': SC(0.8), 'bouton_g_b': SC(0.8)}, L),
          (1.2, {'bouton_d_b': SC(0.9), 'bouton_g_b': SC(0.9)}), (1.6, {'bouton_d_b': SC(1), 'bouton_g_b': SC(1)})], 'scale', bones=['bouton_d_b', 'bouton_g_b'])

    # --- essaim (1,8 s, frappe 0,8) : ouvre grand la poitrine et les bras, la ruche flamboie, l'essaim jaillit
    a = m.anim('essaim', 1.8, 'once')
    ouvre = M(pose, {'torse': (22, 0, 0), 'tete': (24, 0, 0), 'couronne': (-12, 0, 0), 'bras_d': (40, 0, 80), 'bras_g': (40, 0, -80),
                     'avant_bras_d': (-10, 0, 0), 'avant_bras_g': (-10, 0, 0)})
    P(a, [(0, pose), (0.6, M(ouvre, {'torse': (10, 0, 0)})), (0.8, ouvre, L)] +
      [(0.8 + 0.1 * k, M(ouvre, {'torse': (22 + (3 if k % 2 else -3), 0, 0)}), L) for k in range(1, 7)] + [(1.5, ouvre), (1.8, pose)], bones=ALL)
    hive(a, [(0, {'ruche': SC(1)}), (0.6, {'ruche': SC(1.3)}), (0.8, {'ruche': SC(1.6)}, L), (1.1, {'ruche': SC(1.2)}), (1.5, {'ruche': SC(1.25)}),
             (1.8, {'ruche': SC(1)})])
    hair(a, 0.5, 12)

    # --- petales (2 s, frappe 0,9) : bras en croix, elle tourbillonne sur ses ronces, la rose s'ouvre et lache ses petales
    a = m.anim('petales', 2.0, 'once')
    croix = M(pose, {'torse': (4, 0, 0), 'tete': (10, 0, 0), 'couronne': (-14, 0, 0), 'bras_d': (0, 0, 90), 'bras_g': (0, 0, -90),
                     'avant_bras_d': (0, 0, 0), 'avant_bras_g': (0, 0, 0), 'fouet_0': (0, 0, -20), 'fouet_1': (0, 0, -20), 'fouet_2': (0, 0, -20)})
    P(a, [(0, pose), (0.5, croix), (1.6, croix), (2.0, pose)], bones=ALL)
    P(a, [(0, {'bassin': (0, 0, 0)}), (0.5, {'bassin': (0, -30, 0)}), (0.9, {'bassin': (0, -200, 0)}, L), (1.3, {'bassin': (0, -330, 0)}, L),
          (1.6, {'bassin': (0, -360, 0)}), (2.0, {'bassin': (0, -360, 0)})], bones=['bassin'])
    bloom(a, [(0, {'couronne': SC(1)}), (0.5, {'couronne': SC(1.15)}), (0.9, {'couronne': SC(1.25)}, L), (1.6, {'couronne': SC(1.1)}),
              (2.0, {'couronne': SC(1)})])
    trail(a, 0.5, 14)

    # --- saisie (1,4 s, frappe 0,5) : projette sa serre en avant, agrippe, ramene violemment
    a = m.anim('saisie', 1.4, 'once')
    lance = M(pose, {'torse': (-20, -30, 0), 'tete': (6, 20, 0), 'bras_g': (96, 0, 0), 'avant_bras_g': (0, 0, 0), 'main_g': (0, 0, 0),
                     'griffe_0': (-40, 0, 0), 'griffe_1': (-40, 0, 0), 'griffe_2': (40, 0, 0), 'griffe_3': (40, 0, 0), 'bras_d': (-10, 0, 30)})
    serre = M(lance, {'griffe_0': (30, 0, 0), 'griffe_1': (30, 0, 0), 'griffe_2': (-30, 0, 0), 'griffe_3': (-30, 0, 0)})
    ramene = M(pose, {'torse': (14, 30, 0), 'tete': (8, -16, 0), 'bras_g': (40, 0, -50), 'avant_bras_g': (90, 0, 0), 'main_g': (-20, 0, 0),
                      'griffe_0': (30, 0, 0), 'griffe_1': (30, 0, 0), 'griffe_2': (-30, 0, 0), 'griffe_3': (-30, 0, 0), 'bras_d': (60, 0, 20)})
    P(a, [(0, pose), (0.3, M(pose, {'torse': (10, 20, 0), 'bras_g': (20, 0, -40), 'avant_bras_g': (80, 0, 0)})), (0.5, lance, L), (0.62, serre, L),
          (1.0, ramene), (1.4, pose)], bones=ALL)

    # --- communion (2,6 s, frappe 1,4) : leve les bras vers le soleil, tete renversee, la rose s'ouvre grand ; les vrilles s'ancrent
    a = m.anim('communion', 2.6, 'once')
    ciel = M(pose, {'torse': (14, 0, 0), 'tete': (30, 0, 0), 'couronne': (-18, 0, 0), 'bras_d': (170, 0, 24), 'bras_g': (170, 0, -24),
                    'avant_bras_d': (-10, 0, 0), 'avant_bras_g': (-10, 0, 0), 'fouet_0': (-10, 0, 0), 'fouet_1': (-10, 0, 0),
                    'griffe_0': (-30, 0, 0), 'griffe_1': (-30, 0, 0), 'griffe_2': (30, 0, 0), 'griffe_3': (30, 0, 0)})
    vib = [(1.0 + 0.1 * k, M(ciel, {'tete': (30, 3 if k % 2 else -3, 0), 'couronne': (-18, 0, 2 if k % 2 else -2)}), L) for k in range(13)]
    P(a, [(0, pose), (0.9, ciel)] + vib + [(2.3, ciel), (2.6, pose)], bones=ALL)
    bloom(a, [(0, {'couronne': SC(1)}), (0.9, {'couronne': SC(1.15)}), (1.4, {'couronne': SC(1.3)}, L), (2.3, {'couronne': SC(1.2)}),
              (2.6, {'couronne': SC(1)})])
    P(a, [(0, {k: (0, 0, 0) for k in VRILLES}), (0.9, {k: (14, 0, 0) for k in VRILLES}), (2.3, {k: (14, 0, 0) for k in VRILLES}),
          (2.6, {k: (0, 0, 0) for k in VRILLES})], bones=VRILLES)
    hive(a, [(0, {'ruche': SC(1)}), (1.4, {'ruche': SC(1.3)}), (2.6, {'ruche': SC(1)})])
    hair(a, 0.7, 12)

    # --- degats (0,5 s) : encaisse, recule, la rose tressaute
    a = m.anim('degats', 0.5, 'once')
    choc = M(pose, {'torse': (10, 10, 0), 'tete': (10, -10, 6), 'couronne': (-2, 0, 8), 'bras_g': (20, 0, -20), 'bras_d': (20, 0, 20)})
    P(a, [(0, pose), (0.08, choc, L), (0.25, M(choc, {'torse': (-4, -6, 0)})), (0.5, pose)], bones=ALL)

    # --- mort (3,6 s, figee) : chancelle, la rose s'affaisse et se fane, elle s'effondre dans son noeud de ronces
    a = m.anim('mort', 3.6, 'hold')
    chancelle = M(pose, {'torse': (12, 0, 14), 'tete': (20, 10, 0), 'couronne': (-4, 0, 10), 'bras_g': (40, 0, -50), 'bras_d': (-10, 0, 40)})
    affaisse = M(pose, {'torse': (-60, 0, -8), 'tete': (30, -10, 0), 'couronne': (40, 0, -10), 'bras_d': (-30, 0, 20), 'bras_g': (-30, 0, -20),
                        'avant_bras_d': (40, 0, 0), 'avant_bras_g': (40, 0, 0), 'fouet_0': (40, 0, 0), 'fouet_1': (40, 0, 0)})
    P(a, [(0, pose), (0.5, chancelle), (0.8, M(chancelle, {'torse': (0, 0, -16)})), (1.6, affaisse, L), (1.75, M(affaisse, {'torse': (-54, 0, 0)})),
          (2.2, affaisse), (3.6, M(affaisse, {'torse': (-70, 0, 0), 'couronne': (60, 0, 0)}))], bones=ALL)
    P(a, [(0, {}), (1.6, {'bassin': (0, -6, 0)}, L), (3.6, {'bassin': (0, -14, 0)})], 'position', bones=['bassin'])
    P(a, [(0, {'bassin': SC(1)}), (2.2, {'bassin': SC(0.95)}), (3.6, {'bassin': SC(0.5)})], 'scale', bones=['bassin'])
    bloom(a, [(0, {'couronne': SC(1)}), (0.5, {'couronne': SC(1.1)}), (1.6, {'couronne': SC(0.85)}), (3.6, {'couronne': SC(0.45)})])
    P(a, [(0, {k: (0, 0, 0) for k in VRILLES}), (1.6, {k: (-12, 0, 0) for k in VRILLES}), (2.2, {k: (6, 0, 0) for k in VRILLES}),
          (3.6, {k: (8, 0, 0) for k in VRILLES})], bones=VRILLES)
