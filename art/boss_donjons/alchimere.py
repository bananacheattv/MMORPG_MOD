# -*- coding: utf-8 -*-
"""Alchimere, l'Experience Reussie : boss du Laboratoire Corrompu. « L'experience a reussi ; les alchimistes, eux, ont
fondu. » Au coeur du reacteur, l'homoncule du Grand OEuvre a grandi dans sa cuve jusqu'a la faire marcher : une grande cuve
de verre cerclee de laiton, pleine de vitriol vert qui bout, montee sur quatre longues pattes d'acier et de laiton comme un
alambic araignee. Du haut de la cuve emerge le torse de l'homoncule, chair translucide veinee d'acide, harnais de laiton,
coeur de vitriol qui luit dans la poitrine ; sa tete porte le masque des alchimistes (lunettes rondes qui luisent, filtre
respiratoire relie au dos) et son crane ouvert laisse voir une cervelle de vitriol sous des arceaux de laiton. Son bras droit
est une enorme masse de chair gonflee qui degouline, griffes d'os ; le gauche une prothese de laiton a piston terminee par une
pince. Dans son dos, deux reservoirs : l'acide (vert) et la base (violette), relies a la cuve par des tuyaux de cuivre, et une
cheminee qui fume. Un bandoulier de fioles pend autour du chassis.

Attaques : pince (la pince s'abat devant lui), jet (un jet d'acide balaye devant lui), fioles (il lance des fioles qui eclatent
en flaques), geysers (l'acide jaillit du sol sous les joueurs, plusieurs fois), reaction (il remue la cuve : une reaction en
chaine de bulles qui eclatent en spirale), deluge (les reservoirs debordent : vagues d'acide a sauter), neutralisation (au
changement de phase : il se retire dans sa cuve, invulnerable, enveloppe d'acide ou de base ; il faut s'enduire du reactif
oppose dans les bains de la salle et le frapper pour le neutraliser, quatre fois ; il change de pH a chaque fois)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import (C_ALC, GLOW_ALC, VITRIOL, VITRIOL_CUVE, BASE_V, CHAIR, CHAIR_SOMBRE, VERRE, LAITON_RIVETS, LAITON_SYMBOLES,
                   LAITON_SALE, FER_ALC, RESERVOIR_A, RESERVOIR_B, FIOLES, LENTILLE, LAITON, CUIVRE, FER, OS)

KEY = 'alchimere'
TITLE = 'Alchimère, l’Expérience Réussie'
CLS = 'Alchimere'
ENTITY_CLASS = 'AlchimereEntity'
VISIBLE_BOX = (3.0, 4.2, 0)
VIEW_SCALE = 2.2
SHEET_SCALE = 1.3
GIF_SCALE = 1.4
NOMS = ('Alchimère, l’Expérience Réussie', 'Alchimera, the Successful Experiment')
SONS = {
    'eveil': (1, 'L’homoncule s’éveille dans sa cuve', 'The homunculus awakens in its vat'),
    'cri': (2, 'Alchimère gargouille', 'Alchimera gurgles'),
    'rugissement': (2, 'Alchimère hurle', 'Alchimera howls'),
    'rire': (1, 'Alchimère ricane', 'Alchimera cackles'),
    'pince': (1, 'La pince de laiton s’abat', 'The brass claw slams'),
    'jet': (1, 'Un jet d’acide jaillit', 'A jet of acid sprays'),
    'fioles': (1, 'Alchimère lance des fioles', 'Alchimera throws flasks'),
    'fiole': (3, 'Une fiole éclate', 'A flask shatters'),
    'geyser': (3, 'Un geyser d’acide jaillit', 'An acid geyser erupts'),
    'reaction': (1, 'La cuve entre en réaction', 'The vat starts reacting'),
    'bulle': (3, 'Une bulle d’acide éclate', 'An acid bubble bursts'),
    'deluge': (1, 'Les réservoirs débordent', 'The tanks overflow'),
    'bouillon': (1, 'La cuve bouillonne', 'The vat bubbles'),
    'enduit': (1, 'Un réactif enduit l’arme', 'A reagent coats the weapon'),
    'neutralise': (3, 'L’acide est neutralisé', 'The acid is neutralized'),
    'explosion': (1, 'Réaction violente', 'Violent reaction'),
    'cuve_brisee': (1, 'La cuve se fend', 'The vat cracks'),
    'pas': (4, 'Des pattes de métal claquent', 'Metal legs clank'),
    'mort': (1, 'Alchimère se dissout', 'Alchimera dissolves'),
    'ambiance': (2, 'Bouillonnements et vapeurs', 'Bubbling and fumes'),
}
FRAPPES = {'eveil': 3.0, 'pince': 0.6, 'jet': 0.7, 'fioles': 0.8, 'geysers': 0.9, 'reaction': 1.0, 'deluge': 1.1, 'neutralisation': 1.0}

# masque d'alchimiste : lunettes rondes qui luisent cerclees de laiton, rivets, filtre respiratoire
MASQUE = stamp(['.LLL...LLL.', 'LyYyL.LyYyL', 'LYvYL.LYvYL', 'LyYyL.LyYyL', '.LLL.k.LLL.', '....kLk....', '...kLLLk...'],
               C_ALC, glow=GLOW_ALC, ay='c')
COEUR = stamp(['.y.', 'yYy', '.y.'], C_ALC, glow=GLOW_ALC, ay='c')
LEGS = [(f'hanche_{k}', f'cuisse_{k}', f'tibia_{k}') for k in range(4)]
CUISSES = [l[1] for l in LEGS]
TIBIAS = [l[2] for l in LEGS]
GOUTTES = [f'goutte_{k}' for k in range(6)]
FIOLES_B = [f'fiole_{k}' for k in range(6)]
BRAS_D = ['bras_d', 'avant_bras_d', 'main_d']
BRAS_G = ['bras_g', 'avant_bras_g', 'pince_g']
HAUT = ['corps', 'torse', 'tete', 'cuve', 'dos']
ALLB = HAUT + BRAS_D + BRAS_G + ['pince_a', 'pince_b'] + CUISSES + TIBIAS

HIP_Y, HIP_R = 27.0, 11.0
THIGH, THIGH_A = 20.0, 42.0
FOOT_R = 34.0


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 26, 0), 'racine')
    # chassis : plateau octogonal de laiton grave de symboles, dessous de fer, bec de vidange qui goutte
    m.cube(co, 'chassis', (-14, 22, -14), (28, 6, 28), LAITON_SYMBOLES)
    for k in range(4):
        a = k * 90 + 45
        m.cube(co, f'chassis_coin_{k}', (-5, 22.5, -20), (10, 5, 4), LAITON_RIVETS, rot=(0, a, 0), origin=(0, 25, 0), share='chassis_coin')
    m.cube(co, 'chassis_bas', (-10, 17, -10), (20, 5, 20), FER_ALC)
    m.cube(co, 'vidange', (-2, 12, -2), (4, 5, 4), CUIVRE)
    m.cube(co, 'vidange_goutte', (-1, 9, -1), (2, 3, 2), VITRIOL)
    # quatre pattes d'araignee : hanche (lacet), cuisse d'acier qui monte vers l'exterieur, genou de cuivre, long tibia de
    # laiton qui redescend, verin le long du tibia, pied en pointe
    kz = -HIP_R - THIGH * math.cos(math.radians(THIGH_A))
    ky = HIP_Y + THIGH * math.sin(math.radians(THIGH_A))
    tib_len = math.hypot(ky, FOOT_R + kz)
    tib_a = math.degrees(math.atan2(FOOT_R + kz, ky))
    for k, (hb, cb, tb) in enumerate(LEGS):
        yaw = 45 + 90 * k
        h = m.bone(hb, (0, HIP_Y, 0), co, rot=(0, yaw, 0))
        m.cube(h, f'{hb}_rotule', (-4, HIP_Y - 4, -HIP_R - 4), (8, 8, 8), CUIVRE, share='rotule')
        c = m.bone(cb, (0, HIP_Y, -HIP_R), h)
        m.cube(c, f'{cb}_c', (-3, HIP_Y - 3, -HIP_R - THIGH), (6, 6, int(THIGH)), FER_ALC, rot=(THIGH_A, 0, 0), origin=(0, HIP_Y, -HIP_R), share='cuisse')
        m.cube(c, f'{cb}_tige', (-1, HIP_Y + 3, -HIP_R - THIGH + 3), (2, 2, int(THIGH) - 6), LAITON, rot=(THIGH_A, 0, 0), origin=(0, HIP_Y, -HIP_R),
               share='tige')
        t = m.bone(tb, (0, ky, kz), c)
        m.cube(t, f'{tb}_genou', (-4, ky - 4, kz - 4), (8, 8, 8), CUIVRE, share='genou')
        L = int(round(tib_len))
        m.cube(t, f'{tb}_c', (-2.5, ky - L, kz - 2.5), (5, L, 5), LAITON_RIVETS, rot=(tib_a, 0, 0), origin=(0, ky, kz), share='tibia')
        m.cube(t, f'{tb}_verin', (-1.5, ky - 18, kz - 5.5), (3, 14, 3), FER, rot=(tib_a, 0, 0), origin=(0, ky, kz), share='verin')
        m.cube(t, f'{tb}_pied', (-2, ky - L - 5, kz - 2), (4, 6, 4), FER, rot=(tib_a, 0, 0), origin=(0, ky, kz), share='pied')
    # cuve : vitriol qui bout (l'homoncule recroqueville s'y devine), cerclages de laiton rivetes, montants
    cu = m.bone('cuve', (0, 28, 0), co)
    m.cube(cu, 'cuve_liquide', (-12, 28, -12), (24, 26, 24), VITRIOL_CUVE)
    m.cube(cu, 'cuve_bague_b', (-13, 27, -13), (26, 4, 26), LAITON_RIVETS)
    m.cube(cu, 'cuve_bague_m', (-12.5, 40, -12.5), (25, 2, 25), LAITON)
    m.cube(cu, 'cuve_bague_h', (-13, 52, -13), (26, 3, 26), LAITON_RIVETS)
    for k, (sx, sz) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
        m.cube(cu, f'montant_{k}', (12 * sx - 1.5, 30, 12 * sz - 1.5), (3, 23, 3), LAITON_SALE, share='montant')
    # debordement : le vitriol deborde de la cuve, gouttes qui pendent par-dessus le bord
    m.cube(cu, 'debord', (-11, 55, -11), (22, 2, 22), VITRIOL)
    for k in range(6):
        a = math.radians(k * 60 + 15)
        x, z = math.sin(a) * 12.5, -math.cos(a) * 12.5
        g = m.bone(f'goutte_{k}', (x, 55, z), cu)
        ln = (7, 4, 9, 5, 6, 3)[k]
        m.cube(g, f'goutte_{k}_c', (x - 1, 55 - ln, z - 1), (2, ln, 2), VITRIOL, share=f'goutte_{ln}')
    # fioles du bandoulier, pendues au chassis
    for k in range(6):
        a = math.radians(-50 + k * 20 if k < 3 else 130 + (k - 3) * 20)
        a = math.radians([-70, -40, -10, 100, 140, 170][k])
        x, z = math.sin(a) * 15, -math.cos(a) * 15
        f = m.bone(f'fiole_{k}', (x, 22, z), co)
        m.cube(f, f'fiole_{k}_c', (x - 1.5, 15, z - 1.5), (3, 6, 3), FIOLES, share='fiole')
        m.cube(f, f'fiole_{k}_col', (x - 0.5, 21, z - 0.5), (1, 1, 1), LAITON, share='fiole_col')
    # torse de l'homoncule qui emerge de la cuve : chair translucide veinee, harnais de laiton, coeur de vitriol
    to = m.bone('torse', (0, 55, 0), cu)
    m.cube(to, 'ventre', (-8, 54, -6), (16, 8, 12), CHAIR_SOMBRE)
    m.cube(to, 'poitrine', (-10, 61, -7), (20, 11, 14), CHAIR)
    m.cube(to, 'coeur', (-3, 64, -8), (6, 5, 1), LENTILLE, deco={'north': [COEUR]})
    for s, sx in (('d', 1), ('g', -1)):
        m.cube(to, f'sangle_{s}', (-1, 58, -8), (2, 16, 1), LAITON, rot=(0, 0, 24 * sx), origin=(0, 66, -8), share='sangle')
    m.cube(to, 'colonne', (-2, 58, 6), (4, 15, 3), LAITON_RIVETS)
    m.cube(to, 'bosse', (-9, 63, 3), (18, 8, 6), CHAIR_SOMBRE)
    for k in range(3):
        m.cube(to, f'pustule_{k}', ((-8, 3, 6)[k], (66, 62, 69)[k], -8), (3, 3, 2), VITRIOL, share='pustule')
    # epaule droite : enorme masse de chair ; epaule gauche : epauliere de laiton a manometre
    m.cube(to, 'epaule_d', (8, 66, -6), (10, 8, 12), CHAIR)
    m.cube(to, 'epaule_g', (-18, 67, -6), (10, 6, 12), LAITON_RIVETS)
    m.cube(to, 'manometre', (-15, 73, -3), (5, 3, 5), CUIVRE)
    # tete : crane de chair, masque d'alchimiste, filtre, cervelle de vitriol sous des arceaux de laiton
    te = m.bone('tete', (0, 72, -1), to)
    m.cube(te, 'cou', (-3.5, 71, -4), (7, 3, 7), CHAIR_SOMBRE)
    m.cube(te, 'crane', (-6, 73, -7), (12, 10, 12), CHAIR)
    m.cube(te, 'masque', (-6.5, 73, -8.5), (13, 8, 3), LAITON_RIVETS, deco={'north': [MASQUE]})
    m.cube(te, 'filtre', (-2.5, 71, -11), (5, 4, 4), FER)
    m.cube(te, 'filtre_grille', (-2, 71.5, -11.5), (4, 3, 1), LAITON)
    m.cube(te, 'cervelle', (-5, 82, -6), (10, 4, 10), VITRIOL)
    for k in range(2):
        m.cube(te, f'arceau_{k}', (-6, 82, -1.5 + (k * 2 - 1) * 3), (12, 5, 1), LAITON, share='arceau')
    m.cube(te, 'arceau_x', (-0.5, 82, -7), (1, 5, 12), LAITON)
    m.cube(te, 'tuyau_tete', (-1, 70, -11), (2, 2, 3), CUIVRE)
    # bras droit : masse de chair gonflee, pustules, main griffue d'os
    for s, sx in (('d', 1),):
        b = m.bone('bras_d', (14, 69, 0), to)
        m.cube(b, 'bras_d_c', (11, 56, -4), (8, 14, 8), CHAIR)
        ab = m.bone('avant_bras_d', (15, 57, 0), b)
        m.cube(ab, 'avant_bras_d_c', (9, 41, -6), (12, 17, 12), CHAIR)
        m.cube(ab, 'avant_bras_d_pustule', (19, 48, -4), (3, 4, 4), VITRIOL)
        m.cube(ab, 'avant_bras_d_pustule2', (12, 52, -7), (4, 3, 2), VITRIOL)
        mb = m.bone('main_d', (15, 42, 0), ab)
        m.cube(mb, 'main_d_c', (10, 35, -5), (10, 7, 10), CHAIR_SOMBRE)
        for k in range(3):
            m.cube(mb, f'griffe_d_{k}', (10.5 + k * 3.5, 28, -6), (2, 8, 2), OS, rot=(-18, 0, 0), origin=(15, 35, -5), share='griffe')
        m.cube(mb, 'pouce_d', (9, 31, 1), (2, 6, 2), OS, rot=(0, 0, -20), origin=(10, 36, 2))
    # bras gauche : prothese de laiton a piston, coude de cuivre, pince a deux machoires
    b = m.bone('bras_g', (-14, 69, 0), to)
    m.cube(b, 'bras_g_c', (-17.5, 57, -3.5), (7, 12, 7), LAITON_RIVETS)
    m.cube(b, 'bras_g_piston', (-19, 56, 2), (2, 12, 2), FER)
    ab = m.bone('avant_bras_g', (-14, 58, 0), b)
    m.cube(ab, 'coude_g', (-18, 55, -4), (8, 6, 8), CUIVRE)
    m.cube(ab, 'avant_bras_g_c', (-17.5, 44, -3.5), (7, 12, 7), FER_ALC)
    m.cube(ab, 'avant_bras_g_tuyau', (-11, 44, -1), (2, 12, 2), CUIVRE)
    pg = m.bone('pince_g', (-14, 44, 0), ab)
    m.cube(pg, 'pince_g_base', (-18, 41, -4), (8, 4, 8), LAITON_RIVETS)
    pa = m.bone('pince_a', (-14, 42, -2), pg)
    m.cube(pa, 'pince_a_c', (-17, 31, -5), (6, 11, 3), LAITON)
    m.cube(pa, 'pince_a_dent', (-16.5, 30, -3), (5, 3, 2), FER)
    pb = m.bone('pince_b', (-14, 42, 2), pg)
    m.cube(pb, 'pince_b_c', (-17, 31, 2), (6, 11, 3), LAITON)
    m.cube(pb, 'pince_b_dent', (-16.5, 30, 1), (5, 3, 2), FER)
    # dos : reservoirs d'acide (vert) et de base (violet), tuyaux de cuivre vers la cuve, cheminee
    do = m.bone('dos', (0, 44, 12), cu)
    for name, x, mat in (('reservoir_a', -11, RESERVOIR_A), ('reservoir_b', 2, RESERVOIR_B)):
        m.cube(do, name, (x, 36, 12), (9, 20, 9), mat)
        m.cube(do, f'{name}_chapeau', (x - 0.5, 56, 11.5), (10, 3, 10), LAITON_RIVETS, share='chapeau')
        m.cube(do, f'{name}_pied', (x - 0.5, 34, 11.5), (10, 3, 10), LAITON, share='pied_res')
        m.cube(do, f'{name}_tuyau', (x + 3.5, 46, 6), (2, 2, 7), CUIVRE, share='tuyau_res')
        m.cube(do, f'{name}_vanne', (x + 2.5, 58, 15), (4, 3, 4), CUIVRE, share='vanne')
    m.cube(do, 'cheminee', (-2, 54, 14), (4, 16, 4), FER)
    m.cube(do, 'cheminee_chapeau', (-3, 70, 13), (6, 2, 6), FER)
    m.cube(do, 'tuyau_dos', (-1, 58, 10), (2, 14, 2), CUIVRE, rot=(-30, 0, 0), origin=(0, 58, 10))
    return m


COLORS = {'racine': 0, 'corps': 0, 'cuve': 5, 'torse': 1, 'tete': 2, 'dos': 3, 'bras_d': 4, 'bras_g': 4}


def animations(m):
    SC = ek.SC

    def M(*ds):
        out = {}
        for d in ds:
            out.update(d)
        return out
    L = 'linear'
    P = ek.key_poses
    pose = {k: (0, 0, 0) for k in ALLB}
    pose.update({'bras_d': (10, 0, 8), 'avant_bras_d': (20, 0, 0), 'bras_g': (14, 0, -8), 'avant_bras_g': (30, 0, 0)})

    def body(a, frames):
        P(a, frames, 'position', bones=['corps'])

    def drips(a, dur, amp=0.35):
        for i, g in enumerate(GOUTTES):
            ph = i * 0.17
            ks = []
            for j in range(5):
                t = dur * j / 4
                s = 1 + amp * math.sin((j / 4 + ph) * 2 * math.pi)
                ks.append((t, {g: (1, s, 1)}, 'catmullrom'))
            P(a, ks, 'scale', bones=[g])
        ek.sway(a, FIOLES_B, dur / 2, 8, axis=0, phase_step=0.21)

    def boil(a, dur, n=2, amp=0.03):
        ks = []
        for j in range(2 * n + 1):
            t = dur * j / (2 * n)
            ks.append((t, {'cuve': SC(1 + (amp if j % 2 else 0))}, 'catmullrom'))
        P(a, ks, 'scale', bones=['cuve'])

    def legs(frames):
        """frames : [(t, [lever cuisse k] x4, [plier tibia k] x4)]."""
        return frames

    def legs(c=(0, 0, 0, 0), t=(0, 0, 0, 0)):
        """Pattes (0 avant gauche, 1 arriere gauche, 2 arriere droite, 3 avant droite) : cuisse + = leve, tibia + = pied vers l'exterieur."""
        out = {}
        for k in range(4):
            out[f'cuisse_{k}'] = (c[k], 0, 0)
            out[f'tibia_{k}'] = (t[k], 0, 0)
        return out

    def sink(a, frames):
        P(a, frames, 'position', bones=['torse'])

    # --- repos (3 s) : la cuve bout, l'homoncule respire, la tete scrute, les pattes trepignent un peu
    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, pose), (0.75, M(pose, {'tete': (4, -14, 0), 'torse': (3, 0, 0)}, legs((4, 0, 0, 0), (-3, 0, 0, 0)))),
          (1.5, M(pose, {'torse': (-2, 0, 0), 'pince_a': (12, 0, 0), 'pince_b': (-12, 0, 0)})),
          (2.25, M(pose, {'tete': (4, 14, 0), 'torse': (3, 0, 0)}, legs((0, 0, 0, 4), (0, 0, 0, -3)))), (3.0, pose)], bones=ALLB)
    body(a, [(0, {'corps': (0, 0, 0)}), (1.5, {'corps': (0, -1.2, 0)}), (3.0, {'corps': (0, 0, 0)})])
    drips(a, 3.0)
    boil(a, 3.0, 3)

    # --- marche (1,2 s) : pattes en diagonale (0-2 puis 1-3), la cuve tangue, les bras balancent
    a = m.anim('marche', 1.2, 'loop')
    up_a = legs((20, 0, 20, 0), (-14, 0, -14, 0))
    up_b = legs((0, 20, 0, 20), (0, -14, 0, -14))
    P(a, [(0, pose), (0.3, M(pose, up_a, {'torse': (4, 6, 0), 'bras_d': (24, 0, 8), 'bras_g': (0, 0, -8)})), (0.6, pose),
          (0.9, M(pose, up_b, {'torse': (4, -6, 0), 'bras_d': (0, 0, 8), 'bras_g': (28, 0, -8)})), (1.2, pose)], bones=ALLB)
    body(a, [(0, {'corps': (0, 0, 0)}), (0.3, {'corps': (0, 1.5, 0)}), (0.6, {'corps': (0, 0, 0)}), (0.9, {'corps': (0, 1.5, 0)}),
             (1.2, {'corps': (0, 0, 0)})])
    drips(a, 1.2, 0.5)
    boil(a, 1.2, 2)

    # --- eveil (4,4 s, frappe 3,0) : il remonte de la flaque d'acide, pattes repliees ; les pattes se deplient et se plantent,
    #     l'homoncule affale dans la cuve se redresse, ouvre les bras et hurle
    a = m.anim('eveil', 4.4, 'once')
    replie = M(pose, legs((70, 70, 70, 70), (60, 60, 60, 60)), {'torse': (34, 0, 0), 'tete': (40, 0, 0), 'bras_d': (-10, 0, 20), 'avant_bras_d': (10, 0, 0),
                                                               'bras_g': (-10, 0, -20), 'avant_bras_g': (10, 0, 0)})
    plante = M(pose, legs((-8, -8, -8, -8), (6, 6, 6, 6)), {'torse': (24, 0, 0), 'tete': (30, 0, 0)})
    hurle = M(pose, {'torse': (-22, 0, 0), 'tete': (-30, 0, 0), 'bras_d': (150, 0, 50), 'avant_bras_d': (20, 0, 0), 'bras_g': (150, 0, -50),
                     'avant_bras_g': (20, 0, 0), 'pince_a': (35, 0, 0), 'pince_b': (-35, 0, 0)})
    P(a, [(0, replie), (1.4, replie), (2.2, plante), (2.7, M(hurle, {'bras_d': (110, 0, 40), 'bras_g': (110, 0, -40)})), (3.0, hurle, L),
          (3.8, hurle), (4.4, pose)], bones=ALLB)
    body(a, [(0, {'corps': (0, -40, 0)}), (1.4, {'corps': (0, -14, 0)}), (2.2, {'corps': (0, 1, 0)}), (3.0, {'corps': (0, 3, 0)}, L), (4.4, {'corps': (0, 0, 0)})])
    sink(a, [(0, {'torse': (0, -10, 0)}), (2.0, {'torse': (0, -10, 0)}), (2.8, {'torse': (0, 1, 0)}), (4.4, {'torse': (0, 0, 0)})])
    P(a, [(0, {'cuve': SC(1)}), (2.6, {'cuve': SC(1)}), (3.0, {'cuve': SC(1.1)}, L), (3.4, {'cuve': SC(1)})], 'scale', bones=['cuve'])
    drips(a, 1.1, 0.6)

    # --- pince (1,2 s, frappe 0,6) : leve la pince grande ouverte et l'abat devant lui
    a = m.anim('pince', 1.2, 'once')
    leve = M(pose, {'torse': (-8, 18, 0), 'tete': (-6, -10, 0), 'bras_g': (160, 0, -14), 'avant_bras_g': (30, 0, 0), 'pince_a': (35, 0, 0), 'pince_b': (-35, 0, 0)},
             legs((0, 0, 6, 6), (0, 0, -4, -4)))
    abat = M(pose, {'corps': (8, 0, 0), 'torse': (14, -16, 0), 'tete': (6, 8, 0), 'bras_g': (75, 0, -2), 'avant_bras_g': (5, 0, 0), 'pince_a': (-4, 0, 0),
                    'pince_b': (4, 0, 0)}, legs((10, 0, 0, 10), (-6, 0, 0, -6)))
    P(a, [(0, pose), (0.4, leve), (0.6, abat, L), (0.75, M(abat, {'torse': (10, -16, 0)}), L), (0.95, abat), (1.2, pose)], bones=ALLB)
    body(a, [(0, {}), (0.4, {'corps': (0, 2, 0)}), (0.6, {'corps': (0, -3, 0)}, L), (0.95, {'corps': (0, -2, 0)}), (1.2, {})])
    drips(a, 0.6, 0.6)

    # --- jet (1,6 s, frappe 0,7) : tend le bras de chair paume ouverte et balaie devant lui d'un jet d'acide
    a = m.anim('jet', 1.6, 'once')
    vise = M(pose, {'torse': (6, -30, 0), 'tete': (6, -20, 0), 'bras_d': (85, -20, 0), 'avant_bras_d': (5, 0, 0), 'main_d': (-50, 0, 0)})
    fin = M(vise, {'torse': (6, 30, 0), 'tete': (6, 24, 0), 'bras_d': (85, 20, -6)})
    P(a, [(0, pose), (0.5, M(vise, {'bras_d': (60, -20, 10), 'main_d': (10, 0, 0)})), (0.7, vise, L), (1.3, fin), (1.6, pose)], bones=ALLB)
    body(a, [(0, {}), (0.7, {'corps': (0, -1.5, 0)}), (1.3, {'corps': (0, -1.5, 0)}), (1.6, {})])
    drips(a, 0.8, 0.6)
    boil(a, 1.6, 4, 0.05)

    # --- fioles (1,6 s, frappe 0,8) : la main de chair prend des fioles au bandoulier et les lance par-dessus l'epaule
    a = m.anim('fioles', 1.6, 'once')
    prend = M(pose, {'torse': (10, 20, 0), 'tete': (14, 10, 0), 'bras_d': (-20, 0, -10), 'avant_bras_d': (40, 0, 0), 'main_d': (20, 0, 0)})
    arme = M(pose, {'torse': (-12, 26, 0), 'tete': (-8, 0, 0), 'bras_d': (175, 0, 10), 'avant_bras_d': (60, 0, 0)})
    lance = M(pose, {'corps': (6, 0, 0), 'torse': (12, -20, 0), 'tete': (4, -8, 0), 'bras_d': (100, 0, -10), 'avant_bras_d': (0, 0, 0), 'main_d': (-30, 0, 0)})
    P(a, [(0, pose), (0.35, prend), (0.62, arme), (0.8, lance, L), (1.15, M(lance, {'bras_d': (50, 0, -20)})), (1.6, pose)], bones=ALLB)
    body(a, [(0, {}), (0.62, {'corps': (0, 1.5, 0)}), (0.8, {'corps': (0, -2, 0)}, L), (1.6, {})])
    drips(a, 0.8, 0.5)

    # --- geysers (1,8 s, frappe 0,9) : se dresse sur ses pattes, leve les deux bras et frappe la cuve et le sol
    a = m.anim('geysers', 1.8, 'once')
    dresse = M(pose, {'torse': (-18, 0, 0), 'tete': (-20, 0, 0), 'bras_d': (165, 0, 16), 'avant_bras_d': (30, 0, 0), 'bras_g': (165, 0, -16),
                      'avant_bras_g': (30, 0, 0)}, legs((-12, -12, -12, -12), (8, 8, 8, 8)))
    frappe = M(pose, {'corps': (10, 0, 0), 'torse': (24, 0, 0), 'tete': (14, 0, 0), 'bras_d': (40, 0, 20), 'avant_bras_d': (10, 0, 0),
                      'bras_g': (40, 0, -20), 'avant_bras_g': (10, 0, 0), 'pince_a': (30, 0, 0), 'pince_b': (-30, 0, 0)},
               legs((16, 16, 16, 16), (-10, -10, -10, -10)))
    P(a, [(0, pose), (0.6, dresse), (0.9, frappe, L), (1.3, frappe), (1.8, pose)], bones=ALLB)
    body(a, [(0, {}), (0.6, {'corps': (0, 6, 0)}), (0.9, {'corps': (0, -6, 0)}, L), (1.3, {'corps': (0, -5, 0)}), (1.8, {})])
    P(a, [(0, {'cuve': SC(1)}), (0.85, {'cuve': SC(1)}), (0.95, {'cuve': SC(1.08)}, L), (1.3, {'cuve': SC(1)})], 'scale', bones=['cuve'])
    drips(a, 0.9, 0.6)

    # --- reaction (2 s, frappe 1,0) : plonge la pince dans la cuve et remue ; la cuve bouillonne de plus en plus, puis
    #     la reaction le repousse en arriere
    a = m.anim('reaction', 2.0, 'once')
    remue = M(pose, {'torse': (16, 10, 0), 'tete': (24, 0, 0), 'bras_g': (40, 0, 40), 'avant_bras_g': (60, 0, 0), 'bras_d': (30, 0, 10)})
    recul = M(pose, {'torse': (-24, 0, 0), 'tete': (-24, 0, 0), 'bras_d': (60, 0, 70), 'bras_g': (60, 0, -70), 'avant_bras_g': (10, 0, 0),
                     'pince_a': (30, 0, 0), 'pince_b': (-30, 0, 0)}, legs((-6, 12, 12, -6), (4, -8, -8, 4)))
    P(a, [(0, pose), (0.3, remue), (0.5, M(remue, {'bras_g': (40, 30, 40)})), (0.7, M(remue, {'bras_g': (40, -30, 40)})),
          (0.9, M(remue, {'bras_g': (40, 30, 40)})), (1.0, recul, L), (1.5, recul), (2.0, pose)], bones=ALLB)
    body(a, [(0, {}), (0.9, {'corps': (0, -1, 0)}), (1.0, {'corps': (0, 2, 2)}, L), (1.5, {'corps': (0, 1, 1)}), (2.0, {})])
    P(a, [(0, {'cuve': SC(1)}), (0.3, {'cuve': SC(1.03)}), (0.45, {'cuve': SC(0.99)}), (0.6, {'cuve': SC(1.05)}), (0.75, {'cuve': SC(0.99)}),
          (0.9, {'cuve': SC(1.07)}), (1.0, {'cuve': SC(1.14)}, L), (1.3, {'cuve': SC(1)})], 'scale', bones=['cuve'])
    drips(a, 0.5, 0.7)

    # --- deluge (2,2 s, frappe 1,1) : se cabre sur ses pattes arriere, pattes avant en l'air, puis retombe de tout son poids :
    #     les reservoirs debordent
    a = m.anim('deluge', 2.2, 'once')
    cabre = M(pose, {'corps': (-22, 0, 0), 'torse': (-10, 0, 0), 'tete': (-16, 0, 0), 'bras_d': (150, 0, 40), 'bras_g': (150, 0, -40)},
              legs((44, -6, -6, 44), (-30, 10, 10, -30)))
    chute = M(pose, {'corps': (10, 0, 0), 'torse': (20, 0, 0), 'tete': (10, 0, 0), 'bras_d': (60, 0, 20), 'bras_g': (60, 0, -20)},
              legs((-10, 14, 14, -10), (8, -8, -8, 8)))
    P(a, [(0, pose), (0.8, cabre), (1.1, chute, L), (1.6, chute), (2.2, pose)], bones=ALLB)
    body(a, [(0, {}), (0.8, {'corps': (0, 8, 4)}), (1.1, {'corps': (0, -5, 0)}, L), (1.6, {'corps': (0, -4, 0)}), (2.2, {})])
    P(a, [(0, {'cuve': SC(1)}), (1.05, {'cuve': SC(1)}), (1.15, {'cuve': SC(1.1)}, L), (1.5, {'cuve': SC(1)})], 'scale', bones=['cuve'])
    drips(a, 1.1, 0.7)

    # --- neutralisation (2 s, boucle) : accroupi, l'homoncule se retire a demi dans sa cuve, bras serres, la cuve bout fort
    a = m.anim('neutralisation', 2.0, 'loop')
    abri = M(pose, {'torse': (10, 0, 0), 'tete': (20, 0, 0), 'bras_d': (50, 0, -34), 'avant_bras_d': (70, 0, 0), 'bras_g': (50, 0, 34),
                    'avant_bras_g': (70, 0, 0)}, legs((-14, -14, -14, -14), (12, 12, 12, 12)))
    P(a, [(0, abri), (1.0, M(abri, {'tete': (14, 10, 0), 'torse': (8, 4, 0)})), (2.0, abri)], bones=ALLB)
    body(a, [(0, {'corps': (0, -5, 0)}), (1.0, {'corps': (0, -6, 0)}), (2.0, {'corps': (0, -5, 0)})])
    sink(a, [(0, {'torse': (0, -7, 0)}), (1.0, {'torse': (0, -8, 0)}), (2.0, {'torse': (0, -7, 0)})])
    boil(a, 2.0, 4, 0.04)
    drips(a, 1.0, 0.6)

    # --- degats (0,5 s) : encaisse, la cuve tremble
    a = m.anim('degats', 0.5, 'once')
    choc = M(pose, {'torse': (-16, 10, 0), 'tete': (-20, -10, 6), 'bras_d': (30, 0, 30), 'bras_g': (40, 0, -30)}, legs((6, -4, -4, 6), (-4, 2, 2, -4)))
    P(a, [(0, pose), (0.08, choc, L), (0.25, M(choc, {'torse': (-4, -4, 0)})), (0.5, pose)], bones=ALLB)
    P(a, [(0, {'cuve': SC(1)}), (0.08, {'cuve': SC(1.06)}, L), (0.3, {'cuve': SC(1)})], 'scale', bones=['cuve'])

    # --- mort (3,6 s, figee) : les pattes cedent et s'ecartent, la cuve tombe au sol, l'homoncule s'affale par-dessus le bord
    #     et fond
    a = m.anim('mort', 3.6, 'hold')
    spasme = M(pose, {'torse': (-24, 0, 0), 'tete': (-30, 0, 0), 'bras_d': (120, 0, 50), 'bras_g': (120, 0, -50)}, legs((10, 10, 10, 10), (-6, -6, -6, -6)))
    effondre = M(pose, {'corps': (6, 0, 4), 'torse': (60, 0, 8), 'tete': (40, 10, 0), 'bras_d': (-10, 0, 40), 'avant_bras_d': (10, 0, 0),
                        'bras_g': (-10, 0, -40), 'avant_bras_g': (10, 0, 0), 'pince_a': (30, 0, 0), 'pince_b': (-30, 0, 0)},
                 legs((-40, -36, -40, -36), (40, 34, 40, 34)))
    P(a, [(0, pose), (0.4, spasme, L), (1.2, spasme), (2.0, effondre), (3.6, effondre)], bones=ALLB)
    body(a, [(0, {}), (0.4, {'corps': (0, 3, 0)}), (1.2, {'corps': (0, 3, 0)}), (2.0, {'corps': (0, -14, 0)}), (3.6, {'corps': (0, -16, 0)})])
    sink(a, [(0, {}), (2.0, {}), (3.6, {'torse': (0, -6, 0)})])
    P(a, [(0, {'torse': SC(1)}), (2.0, {'torse': SC(1)}), (3.6, {'torse': (1.15, 0.6, 1.15)})], 'scale', bones=['torse'])
    drips(a, 1.2, 0.8)
    return m
