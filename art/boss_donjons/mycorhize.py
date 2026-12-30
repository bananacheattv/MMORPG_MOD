# -*- coding: utf-8 -*-
"""Mycorhize, le Coeur du Mycelium : boss de la Grotte Myceliennne. Le reseau de mycelium qui court sous toute la grotte
s'est donne un corps : un colosse de chair de champignon fibreuse, monte sur deux souches de racines, coiffe d'un immense
chapeau bleu-vert aux taches luisantes, dont les lamelles violettes eclairent un visage creux aux yeux verts. Au milieu du
torse, une cage de racines enserre le Coeur qui palpite. Le bras droit finit en massue de mycelium herissee de champignons,
le gauche en trois longues racines griffues ; deux vesses-de-loup gonflees pendent dans son dos, des filaments pales
tombent du bord de son chapeau.

Attaques : massue (leve la massue et l'abat), spores (souffle un nuage de spores devant lui), racines (plonge ses doigts de
racines dans le sol : des lignes de racines jaillissent vers ses cibles), vesses (ses vesses-de-loup crachent des boules de
spores qui eclatent en nuages), onde (abat ses deux bras : une onde de mycelium court sur le sol), enfouir / jaillit
(s'enfonce dans le sol, file sous sa cible et jaillit sous elle), floraison (s'enracine et fait eclore les bulbes a spores
qui le protegent)."""
import entity_kit as ek
from entity_kit import stamp
from style import (C_MYC, GLOW_MYC, P_MYCELIUM, PIED, PIED_SOMBRE, CHAPEAU, CHAPEAU_PETIT, LAMELLE, BIOLUM, RACINE, RACINE_CLAIRE,
                   MYCELIUM, TERRE, COEUR, VESSE, spots)
from entity_kit import Mat

KEY = 'mycorhize'
TITLE = 'Mycorhize, le Cœur du Mycélium'
CLS = 'Mycorhize'
ENTITY_CLASS = 'MycorhizeEntity'
VISIBLE_BOX = (2.2, 4.4, 0)
VIEW_SCALE = 2.4
SHEET_SCALE = 1.4
GIF_SCALE = 1.5
NOMS = ('Mycorhize, le Cœur du Mycélium', 'Mycorhize, Heart of the Mycelium')
SONS = {
    'eveil': (1, 'Mycorhize jaillit de la terre', 'Mycorhize bursts from the earth'),
    'rugissement': (2, 'Mycorhize rugit', 'Mycorhize roars'),
    'massue': (1, 'La massue de mycélium s’abat', 'The mycelium club slams down'),
    'spores': (1, 'Mycorhize souffle ses spores', 'Mycorhize breathes spores'),
    'racines': (1, 'Les racines déchirent le sol', 'Roots tear through the ground'),
    'racine': (3, 'Une racine jaillit', 'A root bursts out'),
    'vesses': (1, 'Les vesses-de-loup se gonflent', 'The puffballs swell'),
    'vesse': (3, 'Une vesse-de-loup éclate', 'A puffball bursts'),
    'onde': (1, 'Une onde parcourt le mycélium', 'A pulse runs through the mycelium'),
    'enfouir': (1, 'Mycorhize s’enfonce dans le sol', 'Mycorhize sinks into the ground'),
    'jaillit': (1, 'Mycorhize jaillit du sol', 'Mycorhize erupts from the ground'),
    'floraison': (1, 'Le Cœur du Mycélium palpite', 'The Heart of the Mycelium throbs'),
    'bulbe_brise': (1, 'Un bulbe à spores éclate', 'A spore bulb bursts'),
    'sporee': (1, 'Une immense sporée envahit la grotte', 'A huge spore cloud fills the cave'),
    'pas': (4, 'Des racines lourdes martèlent le sol', 'Heavy roots pound the ground'),
    'cri': (2, 'Mycorhize gémit', 'Mycorhize groans'),
    'mort': (1, 'Mycorhize se flétrit et s’effondre', 'Mycorhize withers and collapses'),
    'ambiance': (2, 'Le mycélium craque et gargouille', 'The mycelium creaks and gurgles'),
}
FRAPPES = {'eveil': 3.0, 'massue': 0.7, 'spores': 0.8, 'racines': 0.7, 'vesses': 0.9, 'onde': 0.9, 'enfouir': 0.6, 'jaillit': 0.35,
           'floraison': 1.4}

YEUX = stamp(['.KKKK......KKKK.', 'KgGGvK....KvGGgK', 'KvggvK....KvggvK', '.KKKK......KKKK.'], C_MYC, glow=GLOW_MYC, ay='t', dy=4)
BOUCHE = stamp(['K.K.K.K.K.K', 'vKvKvKvKvKv', 'K.K.K.K.K.K'], C_MYC, glow=GLOW_MYC, ay='b', dy=-2)
DENTS = stamp(['w.W.w.W.w.W.w', 'w.w.w.w.w.w.w'], C_MYC, ay='t', dy=0)
FILS = ['fil_0', 'fil_1', 'fil_2', 'fil_3', 'fil_4', 'fil_5', 'voile']
POUSSES = ['pousse_d', 'pousse_g', 'pousse_dos']
BRAS_D = ['bras_d', 'avant_bras_d', 'massue']
BRAS_G = ['bras_g', 'avant_bras_g', 'main_g', 'doigt_0', 'doigt_1', 'doigt_2']
JAMBES = ['jambe_d', 'tibia_d', 'pied_d', 'jambe_g', 'tibia_g', 'pied_g']
HAUT = ['torse', 'tete', 'mandibule', 'chapeau']


def fil(m, name, parent, top, length, w=1):
    """Filament de mycelium qui pend (os a l'accroche)."""
    x, y, z = top
    b = m.bone(name, top, parent)
    m.cube(b, f'{name}_c', (x - w / 2, y - length, z - 0.5), (w, length, 1), MYCELIUM, share=f'fil_{w}_{length}',
           deco={'sides': [ek.tatter(2, seed=len(name) * 0.7)]})
    return b


def pousse(m, name, parent, base, h, r, lean=(0, 0, 0)):
    """Petit champignon qui pousse sur le colosse : pied clair, chapeau tachete."""
    x, y, z = base
    b = m.bone(name, base, parent, rot=lean)
    m.cube(b, f'{name}_pied', (x - 2, y, z - 2), (4, h, 4), PIED, share=f'pousse_pied_{h}')
    m.cube(b, f'{name}_lam', (x - r + 1, y + h - 1, z - r + 1), (2 * r - 2, 1, 2 * r - 2), LAMELLE, share=f'pousse_lam_{r}')
    m.cube(b, f'{name}_chap', (x - r, y + h, z - r), (2 * r, 4, 2 * r), CHAPEAU_PETIT, share=f'pousse_chap_{r}')
    m.cube(b, f'{name}_dome', (x - r + 2, y + h + 4, z - r + 2), (2 * r - 4, 2, 2 * r - 4), CHAPEAU_PETIT, share=f'pousse_dome_{r}')
    return b


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    ba = m.bone('bassin', (0, 50, 0), 'racine')
    m.cube(ba, 'souche', (-20, 40, -14), (40, 16, 28), PIED_SOMBRE)
    # jupe de racines qui retombe autour de la souche
    for k, (x, z, yaw, ln) in enumerate(((-18, -10, 30, 20), (18, -10, -30, 18), (-20, 8, 150, 22), (20, 8, -150, 20), (0, 13, 180, 18),
                                         (0, -14, 0, 14))):
        r = m.bone(f'jupe_{k}', (x, 46, z), ba, rot=(0, yaw, 0))
        m.cube(r, f'jupe_{k}_c', (x - 3, 46 - ln, z - 3), (6, ln, 6), RACINE, rot=(-24, 0, 0), origin=(x, 46, z), share=f'jupe_{ln}')
    # jambes : deux souches de racines tordues, pieds evases en racines a trois orteils
    for s, sx in (('d', 1), ('g', -1)):
        x = 13 * sx
        j = m.bone(f'jambe_{s}', (x, 46, 0), ba)
        m.cube(j, f'cuisse_{s}', (x - 8, 26, -8), (16, 22, 16), RACINE, share='cuisse', mirror=sx < 0)
        m.cube(j, f'noeud_{s}', (x - 9, 34, -9), (18, 6, 18), RACINE_CLAIRE, share='noeud', mirror=sx < 0)
        t = m.bone(f'tibia_{s}', (x, 27, 0), j)
        m.cube(t, f'tibia_{s}_c', (x - 7, 6, -7), (14, 22, 14), RACINE, share='tibia', mirror=sx < 0)
        pi = m.bone(f'pied_{s}', (x, 6, -1), t)
        m.cube(pi, f'pied_{s}_c', (x - 10, 0, -12), (20, 7, 20), RACINE, share='pied', mirror=sx < 0)
        for k, yaw in enumerate((-28, 0, 28)):
            m.cube(pi, f'orteil_{s}_{k}', (x - 2.5, 0, -24), (5, 4, 14), RACINE_CLAIRE, rot=(0, yaw, 0), origin=(x, 0, -10), share='orteil')
        m.cube(pi, f'talon_{s}', (x - 3, 0, 6), (6, 4, 10), RACINE_CLAIRE, rot=(0, 20 * sx, 0), origin=(x, 0, 6), share='talon')
    # torse : tronc de chair fibreuse qui s'evase en epaules massives ; cage de racines sur le Coeur
    to = m.bone('torse', (0, 54, 0), ba)
    m.cube(to, 'tronc', (-17, 54, -13), (34, 32, 26), PIED)
    m.cube(to, 'epaules_masse', (-25, 84, -15), (50, 16, 30), PIED)
    m.cube(to, 'collerette', (-21, 80, -16), (42, 5, 32), PIED_SOMBRE, inflate=0.2, deco={'sides': [ek.tatter(3, seed=3.3)]})
    co = m.bone('coeur', (0, 72, -12), to)
    m.cube(co, 'coeur_c', (-7, 65, -15), (14, 14, 4), COEUR)
    for k, y in enumerate((65, 69.5, 74, 78.5)):
        m.cube(to, f'cote_{k}', (-12, y, -16.5), (24, 2, 3), RACINE_CLAIRE, share='cote')
    m.cube(to, 'sternum', (-1.5, 63, -17), (3, 19, 3), RACINE)
    m.cube(to, 'clavicule_d', (2, 81, -16.5), (14, 3, 3), RACINE, rot=(0, 0, 12), origin=(2, 82, -15), share='clavicule')
    m.cube(to, 'clavicule_g', (-16, 81, -16.5), (14, 3, 3), RACINE, rot=(0, 0, -12), origin=(-2, 82, -15), share='clavicule', mirror=True)
    # vesses-de-loup dans le dos (os pour les gonfler)
    for s, sx in (('d', 1), ('g', -1)):
        sa = m.bone(f'sac_{s}', (11 * sx, 76, 15), to)
        m.cube(sa, f'sac_{s}_c', (11 * sx - 8, 70, 13), (16, 12, 14), VESSE, share='sac', mirror=sx < 0)
        m.cube(sa, f'sac_{s}_h', (11 * sx - 6, 82, 15), (12, 3, 10), VESSE, share='sac_h', mirror=sx < 0)
        m.cube(sa, f'sac_{s}_b', (11 * sx - 6, 67, 15), (12, 3, 10), VESSE, share='sac_b', mirror=sx < 0)
        m.cube(sa, f'sac_{s}_pore', (11 * sx - 2, 85, 18), (4, 2, 4), BIOLUM, share='pore')
    pd = pousse(m, 'pousse_dos', to, (4, 92, 14), 10, 6, (-30, 0, 0))
    m.cube(pd, 'pousse_dos_b', (-9, 94, 14), (3, 7, 3), PIED, rot=(-40, 0, 20), origin=(-8, 94, 15))
    m.cube(pd, 'pousse_dos_bc', (-12, 99, 12), (8, 3, 8), CHAPEAU_PETIT, rot=(-40, 0, 20), origin=(-8, 94, 15))
    # tete : visage creux sous le chapeau, yeux verts, fentes branchiales ; machoire a dents de racine
    te = m.bone('tete', (0, 100, -4), to)
    m.cube(te, 'visage', (-12, 98, -27), (24, 16, 22), PIED, deco={'north': [YEUX]})
    m.cube(te, 'arcade', (-13, 109, -28), (26, 3, 3), PIED_SOMBRE)
    md = m.bone('mandibule', (0, 100, -8), te)
    m.cube(md, 'mandibule_c', (-11, 92, -28), (22, 8, 18), PIED_SOMBRE, deco={'north': [BOUCHE]})
    m.cube(md, 'dents', (-9, 99, -29), (18, 2, 2), MYCELIUM, deco={'north': [DENTS]})
    # chapeau : dome tache en paliers, bord epais, dessous a lamelles lumineuses, filaments et voile de mycelium
    ch = m.bone('chapeau', (0, 116, -4), te)
    m.cube(ch, 'lamelles', (-33, 115, -28), (66, 2, 48), LAMELLE)
    m.cube(ch, 'lamellesx', (-24, 115, -37), (48, 2, 66), LAMELLE)
    m.cube(ch, 'chapeau_bord', (-35, 117, -29), (70, 4, 50), CHAPEAU, deco={'down': []})
    m.cube(ch, 'chapeau_bordx', (-25, 117, -39), (50, 4, 70), CHAPEAU, deco={'down': []})
    for nm, frm, size, rot, org in (('av', (-26, 111, -40), (52, 7, 3), (28, 0, 0), (0, 118, -38)),
                                    ('ar', (-26, 111, 37), (52, 7, 3), (-28, 0, 0), (0, 118, 38)),
                                    ('d', (33, 111, -30), (3, 7, 52), (0, 0, 28), (34, 118, -4)),
                                    ('g', (-36, 111, -30), (3, 7, 52), (0, 0, -28), (-34, 118, -4))):
        m.cube(ch, f'rebord_{nm}', frm, size, CHAPEAU, rot=rot, origin=org, deco={'down': []})
    # dome arrondi : paliers fins (3 px) qui se resserrent de plus en plus vite vers le sommet
    # chaque palier = deux plaques croisees aux coins coupes (contour octogonal, plus rond qu'un carre)
    for k, (w, h, c) in enumerate(((64, 3, 10), (60, 3, 10), (54, 3, 10), (46, 3, 8), (36, 3, 8), (24, 2, 6))):
        y = 121 + 3 * k
        m.cube(ch, f'chapeau_dome{k}', (-w // 2, y, -4 - w // 2 + c), (w, h, w - 2 * c), CHAPEAU)
        m.cube(ch, f'chapeau_dome{k}x', (-w // 2 + c, y, -4 - w // 2), (w - 2 * c, h, w), CHAPEAU)
    m.cube(ch, 'anneau', (-11, 112, -15), (22, 4, 22), MYCELIUM, deco={'sides': [ek.tatter(2, seed=0.4)]})
    vo = m.bone('voile', (0, 115, 12), ch)
    m.cube(vo, 'voile_dos', (-26, 93, 24), (52, 22, 1), MYCELIUM, deco={'sides': [ek.tatter(6, seed=2.2, holes=0.12)]})
    m.cube(vo, 'voile_d', (25, 95, -14), (1, 20, 38), MYCELIUM, deco={'sides': [ek.tatter(5, seed=1.4, holes=0.12)]})
    m.cube(vo, 'voile_g', (-26, 95, -14), (1, 20, 38), MYCELIUM, deco={'sides': [ek.tatter(5, seed=3.1, holes=0.12)]})
    for k, (x, z, ln, w) in enumerate(((-30, -34, 22, 1), (-14, -38, 16, 1), (12, -38, 26, 1), (30, -30, 18, 2), (33, 6, 24, 1), (-33, 10, 20, 2))):
        fil(m, f'fil_{k}', ch, (x, 117, z), ln, w)
    # bras droit : epaule de chair, avant-bras de racines, massue de mycelium herissee de champignons
    for s, sx in (('d', 1), ('g', -1)):
        x = 32 * sx
        b = m.bone(f'bras_{s}', (x, 94, 0), to, rot=(0, 0, 10 * sx))
        m.cube(b, f'bras_{s}_c', (x - 9, 68, -9), (18, 28, 18), PIED, share='bras', mirror=sx < 0)
        m.cube(b, f'epaule_{s}', (x - 11, 88, -11), (22, 9, 22), PIED_SOMBRE, share='epaule', mirror=sx < 0,
               deco={'sides': [ek.tatter(3, seed=1.7 + sx)]})
        ab = m.bone(f'avant_bras_{s}', (x, 69, 0), b, rot=(0, 0, -10 * sx))
        m.cube(ab, f'avant_bras_{s}_c', (x - 8, 46, -8), (16, 24, 16), RACINE, share='avant_bras', mirror=sx < 0)
        m.cube(ab, f'coude_{s}', (x - 9, 64, -9), (18, 6, 18), RACINE_CLAIRE, share='coude', mirror=sx < 0)
    pousse(m, 'pousse_d', 'bras_d', (40, 96, 2), 6, 6, (0, 0, -30))
    pousse(m, 'pousse_g', 'bras_g', (-40, 96, 0), 7, 7, (6, 0, 30))
    mz = m.bone('massue', (32, 46, 0), 'avant_bras_d')
    m.cube(mz, 'massue_c', (21, 18, -11), (22, 28, 22), PIED_SOMBRE)
    m.cube(mz, 'massue_bout', (23, 12, -9), (18, 6, 18), MYCELIUM)
    # amadouviers (champignons en console) etages autour de la massue, dessous a lamelles
    for k, (x, y, z, w, d, yaw) in enumerate(((43, 36, -7, 14, 7, 0), (43, 24, 0, 12, 6, 0), (14, 30, -6, 12, 7, 180), (16, 40, 2, 10, 5, 180),
                                               (25, 28, -18, 12, 7, 90), (28, 38, 11, 12, 6, -90), (26, 18, 11, 10, 5, -90))):
        p = m.bone(f'massue_pousse_{k}', (32, y, 0), mz, rot=(0, yaw, 0))
        m.cube(p, f'mp_{k}_lam', (43, y - 1, -w / 2), (d, 1, w), LAMELLE, share=f'mp_lam_{w}_{d}')
        m.cube(p, f'mp_{k}_chap', (43, y, -w / 2 - 1), (d + 1, 3, w + 2), CHAPEAU_PETIT, share=f'mp_chap_{w}_{d}')
    # main gauche : paume noueuse, trois doigts de racine griffus (os pour les animer)
    mg = m.bone('main_g', (-32, 46, 0), 'avant_bras_g')
    m.cube(mg, 'paume', (-39, 36, -7), (14, 11, 14), RACINE_CLAIRE)
    for k, (dz, yaw) in enumerate(((-5, 14), (0, 0), (5, -14))):
        d = m.bone(f'doigt_{k}', (-32, 37, dz), mg, rot=(0, yaw, 0))
        m.cube(d, f'doigt_{k}_a', (-34, 22, dz - 2), (4, 15, 4), RACINE, share='doigt_a')
        m.cube(d, f'doigt_{k}_b', (-33.5, 8, dz - 3), (3, 15, 3), RACINE, rot=(-24, 0, 0), origin=(-32, 23, dz), share='doigt_b')
        m.cube(d, f'doigt_{k}_g', (-33.5, 4, dz - 8), (3, 6, 3), MYCELIUM, rot=(-40, 0, 0), origin=(-32, 10, dz - 6), share='griffe')
    m.cube(mg, 'pouce', (-27, 33, -10), (4, 10, 4), RACINE, rot=(-30, 0, -30), origin=(-26, 40, -6))
    return m


COLORS = {'racine': 0, 'bassin': 1, 'torse': 1, 'tete': 2, 'chapeau': 3, 'bras_d': 4, 'bras_g': 4, 'massue': 6, 'coeur': 5, 'voile': 3}


def animations(m):
    M, SC = ek.M, ek.SC
    L = 'linear'
    P = ek.key_poses
    ALL = HAUT + BRAS_D + BRAS_G + JAMBES + ['bassin', 'sac_d', 'sac_g']
    # garde : voute, chapeau penche en avant, massue qui pend, doigts de racines entrouverts
    pose = {'torse': (-10, 0, 0), 'tete': (8, 0, 0), 'chapeau': (4, 0, 0), 'bras_d': (6, 0, 0), 'avant_bras_d': (14, 0, 0),
            'bras_g': (10, 0, -4), 'avant_bras_g': (22, 0, 0), 'main_g': (-6, 0, 0), 'doigt_0': (10, 0, 0), 'doigt_2': (10, 0, 0)}

    def threads(a, dur, amp=7):
        ek.sway(a, FILS, dur, amp, axis=0, phase_step=0.19)

    def heart(a, frames):
        P(a, frames, 'scale', bones=['coeur'])

    def beat(dur, n, big=1.25):
        out = []
        for k in range(n):
            t = dur * k / n
            out += [(t, {'coeur': SC(1)}), (t + dur / n * 0.15, {'coeur': SC(big)}), (t + dur / n * 0.32, {'coeur': SC(1.05)}),
                    (t + dur / n * 0.45, {'coeur': SC(big * 0.95)})]
        return out + [(dur, {'coeur': SC(1)})]

    # --- repos (4 s) : souffle lent, le chapeau ondule, le Coeur bat, les filaments flottent
    a = m.anim('repos', 4.0, 'loop')
    P(a, [(0, pose), (1.0, M(pose, {'torse': (-7, 0, 0), 'tete': (-2, 12, 0), 'chapeau': (2, 0, 4)})),
          (2.0, M(pose, {'torse': (-11, 0, 0), 'mandibule': (-8, 0, 0), 'doigt_0': (24, 0, 0), 'doigt_1': (14, 0, 0), 'doigt_2': (24, 0, 0)})),
          (3.0, M(pose, {'torse': (-7, 0, 0), 'tete': (-2, -12, 0), 'chapeau': (2, 0, -4)})), (4.0, pose)], bones=ALL)
    P(a, [(0, {}), (2.0, {'torse': (0, 1.4, 0)}), (4.0, {})], 'position', bones=['torse'])
    heart(a, beat(4.0, 4))
    P(a, [(0, {'sac_d': SC(1), 'sac_g': SC(1)}), (2.0, {'sac_d': SC(1.08), 'sac_g': SC(0.96)}), (4.0, {'sac_d': SC(1), 'sac_g': SC(1)})],
      'scale', bones=['sac_d', 'sac_g'])
    threads(a, 4.0, 9)
    ek.sway(a, POUSSES, 4.0, 5, axis=2, phase_step=0.3)

    # --- marche (1,8 s) : pas enracines et lourds, le chapeau tangue, la massue balance
    a = m.anim('marche', 1.8, 'loop')
    import math
    fr, pr = [], []
    for i in range(9):
        ph = i / 8
        s, c = math.sin(2 * math.pi * ph), math.cos(2 * math.pi * ph)
        out = M(pose, {'jambe_d': (24 * s, 0, 0), 'tibia_d': (-24 * max(0.0, -c), 0, 0), 'pied_d': (-8 * s, 0, 0),
                       'jambe_g': (-24 * s, 0, 0), 'tibia_g': (-24 * max(0.0, c), 0, 0), 'pied_g': (8 * s, 0, 0),
                       'torse': (-10, -7 * s, 3 * s), 'tete': (8 + 2 * c, 5 * s, -2 * s), 'chapeau': (4, 0, -4 * s), 'bras_d': (6 - 12 * s, 0, 0),
                       'massue': (8 * s, 0, 0), 'bras_g': (10 + 14 * s, 0, -4), 'avant_bras_g': (22 + 6 * s, 0, 0)})
        fr.append((1.8 * ph, out, 'catmullrom'))
        pr.append((1.8 * ph, {'bassin': (0, -3 * abs(c), 0)}, 'catmullrom'))
    P(a, fr, bones=ALL)
    P(a, pr, 'position', bones=['bassin'])
    threads(a, 0.9, 12)

    # --- eveil (4,4 s, frappe 3,0) : jaillit de la terre, chapeau replie qui se deploie, ecarte les bras, rugit, abat la massue
    a = m.anim('eveil', 4.4, 'once')
    terre = M(pose, {'torse': (-50, 0, 0), 'tete': (-10, 0, 0), 'chapeau': (20, 0, 0), 'bras_d': (-30, 0, 20), 'bras_g': (-30, 0, -20),
                     'avant_bras_d': (40, 0, 0), 'avant_bras_g': (40, 0, 0)})
    deploie = M(pose, {'torse': (8, 0, 0), 'tete': (10, 0, 0), 'chapeau': (6, 0, 0), 'bras_d': (20, 0, 60), 'bras_g': (20, 0, -60),
                       'avant_bras_d': (-10, 0, 0), 'avant_bras_g': (-10, 0, 0), 'doigt_0': (-20, 0, 0), 'doigt_1': (-20, 0, 0), 'doigt_2': (-20, 0, 0)})
    rugit = M(deploie, {'torse': (14, 0, 0), 'tete': (18, 0, 0), 'mandibule': (-40, 0, 0), 'bras_d': (160, 0, 20), 'avant_bras_d': (-30, 0, 0),
                        'massue': (-20, 0, 0)})
    abat = M(pose, {'torse': (-36, 0, 0), 'tete': (10, 0, 0), 'chapeau': (10, 0, 0), 'mandibule': (-30, 0, 0), 'bras_d': (46, 0, 4),
                    'avant_bras_d': (-6, 0, 0), 'massue': (14, 0, 0), 'bras_g': (50, 0, -30), 'jambe_d': (-20, 0, 0), 'jambe_g': (22, 0, 0),
                    'tibia_g': (-26, 0, 0)})
    P(a, [(0, terre), (1.6, M(terre, {'torse': (-20, 0, 0)})), (2.3, deploie), (2.7, rugit), (3.0, abat, L), (3.2, M(abat, {'torse': (4, 0, 0)})),
          (3.7, abat), (4.4, pose)], bones=ALL)
    P(a, [(0, {'bassin': (0, -150, 0)}), (0.4, {'bassin': (0, -128, 0)}), (1.8, {'bassin': (0, -8, 0)}), (2.3, {'bassin': (0, 3, 0)}),
          (3.0, {'bassin': (0, -7, -2)}, L), (3.7, {'bassin': (0, -7, -2)}), (4.4, {})], 'position', bones=['bassin'])
    P(a, [(0, {'chapeau': SC(0.35)}), (1.6, {'chapeau': SC(0.4)}), (2.1, {'chapeau': SC(1.12)}), (2.4, {'chapeau': SC(0.96)}), (2.7, {'chapeau': SC(1)})],
      'scale', bones=['chapeau'])
    heart(a, [(0, {'coeur': SC(0.4)}), (1.8, {'coeur': SC(0.8)})] + [(t + 1.8, v) for t, v in beat(2.6, 3, 1.4)[1:]])
    threads(a, 1.1, 16)

    # --- massue (1,4 s, frappe 0,7) : leve la massue par-dessus le chapeau et l'abat
    a = m.anim('massue', 1.4, 'once')
    leve = M(pose, {'torse': (12, 18, 0), 'tete': (8, -12, 0), 'bras_d': (172, 0, 10), 'avant_bras_d': (-30, 0, 0), 'massue': (-30, 0, 0),
                    'jambe_d': (14, 0, 0), 'jambe_g': (-10, 0, 0), 'mandibule': (-14, 0, 0), 'bras_g': (-10, 0, -24)})
    frappe = M(pose, {'torse': (-38, -10, 0), 'tete': (10, 6, 0), 'chapeau': (10, 0, 0), 'bras_d': (40, 0, 4), 'avant_bras_d': (-6, 0, 0),
                      'massue': (16, 0, 0), 'mandibule': (-30, 0, 0), 'jambe_d': (-22, 0, 0), 'jambe_g': (22, 0, 0), 'tibia_g': (-24, 0, 0),
                      'bras_g': (30, 0, -30)})
    P(a, [(0, pose), (0.5, leve), (0.6, M(leve, {'torse': (4, 0, 0)}), L), (0.7, frappe, L), (0.8, M(frappe, {'torse': (4, 0, 0)}), L),
          (1.05, frappe), (1.4, pose)], bones=ALL)
    P(a, [(0, {}), (0.5, {'bassin': (0, 2, 0)}), (0.7, {'bassin': (0, -7, -3)}, L), (1.05, {'bassin': (0, -7, -3)}), (1.4, {})], 'position',
      bones=['bassin'])

    # --- spores (2 s, frappe 0,8) : se penche, le chapeau bascule en avant et souffle les spores, gueule grande ouverte
    a = m.anim('spores', 2.0, 'once')
    inspire = M(pose, {'torse': (10, 0, 0), 'tete': (14, 0, 0), 'chapeau': (8, 0, 0), 'bras_d': (20, 0, 30), 'bras_g': (20, 0, -30)})
    souffle = M(pose, {'torse': (-32, 0, 0), 'tete': (-6, 0, 0), 'chapeau': (26, 0, 0), 'mandibule': (-44, 0, 0), 'bras_d': (-20, 0, 24),
                       'bras_g': (-20, 0, -24), 'jambe_d': (-14, 0, 0), 'jambe_g': (14, 0, 0)})
    P(a, [(0, pose), (0.6, inspire), (0.8, souffle, L)] + [(0.8 + 0.1 * k, M(souffle, {'chapeau': (26 + (4 if k % 2 else -4), 0, 0)}), L)
                                                          for k in range(1, 8)] + [(1.7, souffle), (2.0, pose)], bones=ALL)
    P(a, [(0, {'chapeau': SC(1)}), (0.6, {'chapeau': SC(1.08)}), (0.8, {'chapeau': SC(0.95)}, L), (1.7, {'chapeau': SC(0.97)}), (2.0, {'chapeau': SC(1)})],
      'scale', bones=['chapeau'])
    threads(a, 0.5, 14)

    # --- racines (1,6 s, frappe 0,7) : s'accroupit et plonge ses doigts de racines dans le sol
    a = m.anim('racines', 1.6, 'once')
    arme = M(pose, {'torse': (8, -24, 0), 'tete': (6, 18, 0), 'bras_g': (150, 0, -10), 'avant_bras_g': (-20, 0, 0),
                    'doigt_0': (-40, 0, 0), 'doigt_1': (-40, 0, 0), 'doigt_2': (-40, 0, 0), 'bras_d': (-10, 0, 30)})
    plonge = M(pose, {'torse': (-46, 14, 0), 'tete': (16, -10, 0), 'chapeau': (10, 0, 0), 'bras_g': (70, 0, 6), 'avant_bras_g': (-6, 0, 0),
                      'main_g': (20, 0, 0), 'doigt_0': (40, 0, 0), 'doigt_1': (40, 0, 0), 'doigt_2': (40, 0, 0), 'mandibule': (-24, 0, 0),
                      'jambe_d': (-30, 0, 6), 'jambe_g': (-30, 0, -6), 'tibia_d': (36, 0, 0), 'tibia_g': (36, 0, 0), 'bras_d': (20, 0, 30)})
    P(a, [(0, pose), (0.5, arme), (0.7, plonge, L), (0.8, M(plonge, {'torse': (4, 0, 0)}), L), (1.2, plonge), (1.6, pose)], bones=ALL)
    P(a, [(0, {}), (0.5, {'bassin': (0, 3, 0)}), (0.7, {'bassin': (0, -14, -3)}, L), (1.2, {'bassin': (0, -14, -3)}), (1.6, {})], 'position',
      bones=['bassin'])

    # --- vesses (1,8 s, frappe 0,9) : se voute, les vesses-de-loup enflent, il se redresse d'un coup : elles crachent
    a = m.anim('vesses', 1.8, 'once')
    voute = M(pose, {'torse': (-34, 0, 0), 'tete': (16, 0, 0), 'bras_d': (10, 0, 40), 'bras_g': (10, 0, -40), 'avant_bras_d': (40, 0, 0),
                     'avant_bras_g': (40, 0, 0)})
    crache = M(pose, {'torse': (18, 0, 0), 'tete': (16, 0, 0), 'chapeau': (6, 0, 0), 'mandibule': (-36, 0, 0), 'bras_d': (30, 0, 50),
                      'bras_g': (30, 0, -50)})
    P(a, [(0, pose), (0.7, voute), (0.9, crache, L), (1.0, M(crache, {'torse': (-4, 0, 0)}), L), (1.4, crache), (1.8, pose)], bones=ALL)
    P(a, [(0, {'sac_d': SC(1), 'sac_g': SC(1)}), (0.7, {'sac_d': SC(1.5), 'sac_g': SC(1.5)}), (0.88, {'sac_d': SC(1.6), 'sac_g': SC(1.6)}, L),
          (0.95, {'sac_d': SC(0.7), 'sac_g': SC(0.7)}, L), (1.4, {'sac_d': SC(0.8), 'sac_g': SC(0.8)}), (1.8, {'sac_d': SC(1), 'sac_g': SC(1)})],
      'scale', bones=['sac_d', 'sac_g'])

    # --- onde (1,8 s, frappe 0,9) : leve les deux bras et les abat au sol ; le Coeur flamboie
    a = m.anim('onde', 1.8, 'once')
    hausse = M(pose, {'torse': (16, 0, 0), 'tete': (14, 0, 0), 'mandibule': (-30, 0, 0), 'bras_d': (170, 0, -12), 'bras_g': (170, 0, 12),
                      'avant_bras_d': (-20, 0, 0), 'avant_bras_g': (-20, 0, 0), 'massue': (-30, 0, 0)})
    sol = M(pose, {'torse': (-48, 0, 0), 'tete': (18, 0, 0), 'chapeau': (12, 0, 0), 'bras_d': (64, 0, -6), 'bras_g': (64, 0, 6),
                   'avant_bras_d': (-8, 0, 0), 'avant_bras_g': (-8, 0, 0), 'doigt_0': (30, 0, 0), 'doigt_1': (30, 0, 0), 'doigt_2': (30, 0, 0),
                   'jambe_d': (-30, 0, 8), 'jambe_g': (-30, 0, -8), 'tibia_d': (36, 0, 0), 'tibia_g': (36, 0, 0)})
    P(a, [(0, pose), (0.65, hausse), (0.78, M(hausse, {'torse': (4, 0, 0)}), L), (0.9, sol, L), (1.0, M(sol, {'torse': (4, 0, 0)}), L),
          (1.4, sol), (1.8, pose)], bones=ALL)
    P(a, [(0, {}), (0.65, {'bassin': (0, 3, 0)}), (0.9, {'bassin': (0, -14, -3)}, L), (1.4, {'bassin': (0, -14, -3)}), (1.8, {})], 'position',
      bones=['bassin'])
    heart(a, [(0, {'coeur': SC(1)}), (0.65, {'coeur': SC(1.3)}), (0.9, {'coeur': SC(1.6)}, L), (1.1, {'coeur': SC(1.1)}), (1.8, {'coeur': SC(1)})])

    # --- enfouir (1,2 s, frappe 0,6) : se replie et s'enfonce dans le sol, le chapeau se referme
    a = m.anim('enfouir', 1.2, 'once')
    replie = M(pose, {'torse': (-40, 0, 0), 'tete': (10, 0, 0), 'chapeau': (16, 0, 0), 'bras_d': (-20, 0, 24), 'bras_g': (-20, 0, -24),
                      'avant_bras_d': (50, 0, 0), 'avant_bras_g': (50, 0, 0), 'jambe_d': (-30, 0, 0), 'jambe_g': (-30, 0, 0),
                      'tibia_d': (40, 0, 0), 'tibia_g': (40, 0, 0)})
    P(a, [(0, pose), (0.4, replie), (1.2, replie)], bones=ALL)
    P(a, [(0, {}), (0.4, {'bassin': (0, -12, 0)}), (0.6, {'bassin': (0, -40, 0)}, L), (1.0, {'bassin': (0, -150, 0)}), (1.2, {'bassin': (0, -150, 0)})],
      'position', bones=['bassin'])
    P(a, [(0, {'chapeau': SC(1)}), (0.4, {'chapeau': SC(0.9)}), (1.0, {'chapeau': SC(0.4)}), (1.2, {'chapeau': SC(0.4)})], 'scale', bones=['chapeau'])

    # --- jaillit (1,2 s, frappe 0,35) : creve le sol sous sa cible, massue en uppercut, chapeau qui se rouvre
    a = m.anim('jaillit', 1.2, 'once')
    sort = M(pose, {'torse': (10, 20, 0), 'tete': (14, -10, 0), 'mandibule': (-36, 0, 0), 'bras_d': (150, 0, 30), 'avant_bras_d': (-30, 0, 0),
                    'massue': (-40, 0, 0), 'bras_g': (60, 0, -50)})
    P(a, [(0, replie), (0.35, sort, L), (0.5, M(sort, {'torse': (4, 0, 0)})), (0.8, sort), (1.2, pose)], bones=ALL)
    P(a, [(0, {'bassin': (0, -150, 0)}), (0.25, {'bassin': (0, -20, 0)}, L), (0.35, {'bassin': (0, 6, 0)}, L), (0.5, {'bassin': (0, 0, 0)}),
          (1.2, {})], 'position', bones=['bassin'])
    P(a, [(0, {'chapeau': SC(0.4)}), (0.3, {'chapeau': SC(0.6)}), (0.45, {'chapeau': SC(1.12)}), (0.6, {'chapeau': SC(1)}), (1.2, {'chapeau': SC(1)})],
      'scale', bones=['chapeau'])
    threads(a, 0.6, 16)

    # --- floraison (2,6 s, frappe 1,4) : s'enracine jambes ecartees, ouvre les bras, le chapeau s'evase ; le Coeur bat fort
    a = m.anim('floraison', 2.6, 'once')
    racine = M(pose, {'torse': (10, 0, 0), 'tete': (10, 0, 0), 'chapeau': (4, 0, 0), 'mandibule': (-40, 0, 0), 'bras_d': (60, 0, 80),
                      'bras_g': (60, 0, -80), 'avant_bras_d': (-20, 0, 0), 'avant_bras_g': (-20, 0, 0), 'doigt_0': (-30, 0, 0),
                      'doigt_1': (-30, 0, 0), 'doigt_2': (-30, 0, 0), 'jambe_d': (0, 0, 16), 'jambe_g': (0, 0, -16), 'pied_d': (0, 0, -16),
                      'pied_g': (0, 0, 16)})
    vib = [(0.9 + 0.1 * k, M(racine, {'tete': (10, 4 if k % 2 else -4, 0), 'chapeau': (4, 0, 3 if k % 2 else -3)}), L) for k in range(14)]
    P(a, [(0, pose), (0.8, racine)] + vib + [(2.3, racine), (2.6, pose)], bones=ALL)
    P(a, [(0, {'chapeau': SC(1)}), (0.8, {'chapeau': SC(1.1)}), (1.4, {'chapeau': SC(1.18)}, L), (2.3, {'chapeau': SC(1.1)}), (2.6, {'chapeau': SC(1)})],
      'scale', bones=['chapeau'])
    heart(a, [(0, {'coeur': SC(1)})] + [(t + 0.6, v) for t, v in beat(2.0, 4, 1.6)[1:]])
    threads(a, 0.6, 18)

    # --- degats (0,5 s) : encaisse, recule, le chapeau tressaute
    a = m.anim('degats', 0.5, 'once')
    choc = M(pose, {'torse': (8, 8, 0), 'tete': (6, -10, 6), 'chapeau': (2, 0, 6), 'mandibule': (-22, 0, 0), 'bras_g': (20, 0, -10),
                    'jambe_d': (10, 0, 0)})
    P(a, [(0, pose), (0.08, choc, L), (0.25, M(choc, {'torse': (-6, -6, 0)})), (0.5, pose)], bones=ALL)

    # --- mort (3,6 s, figee) : chancelle, le chapeau s'affaisse, tombe a genoux, se fletrit et retourne a la terre
    a = m.anim('mort', 3.6, 'hold')
    chancelle = M(pose, {'torse': (10, 0, 12), 'tete': (16, 10, 0), 'chapeau': (6, 0, 10), 'mandibule': (-34, 0, 0), 'bras_g': (40, 0, -40),
                         'bras_d': (-10, 0, 30)})
    genoux = M(pose, {'torse': (-30, 0, -6), 'tete': (24, -10, 0), 'chapeau': (30, 0, -10), 'mandibule': (-20, 0, 0), 'bras_d': (-10, 0, 16),
                      'massue': (30, 0, 0), 'bras_g': (10, 0, -16), 'jambe_d': (-80, 0, 0), 'tibia_d': (100, 0, 0), 'pied_d': (-20, 0, 0),
                      'jambe_g': (-80, 0, 0), 'tibia_g': (100, 0, 0), 'pied_g': (-20, 0, 0)})
    P(a, [(0, pose), (0.5, chancelle), (0.8, M(chancelle, {'torse': (0, 0, -16)})), (1.4, genoux, L), (1.55, M(genoux, {'torse': (6, 0, 0)})),
          (2.0, genoux), (3.6, M(genoux, {'torse': (-36, 0, 0), 'tete': (30, 0, 0), 'chapeau': (40, 0, 0)}))], bones=ALL)
    P(a, [(0, {}), (1.4, {'bassin': (0, -28, 0)}, L), (2.2, {'bassin': (0, -30, 0)}), (3.6, {'bassin': (0, -150, 0)})], 'position', bones=['bassin'])
    P(a, [(0, {'chapeau': SC(1)}), (1.4, {'chapeau': SC(0.95)}), (2.4, {'chapeau': SC(0.8)}), (3.6, {'chapeau': SC(0.5)})], 'scale', bones=['chapeau'])
    heart(a, [(0, {'coeur': SC(1)}), (0.4, {'coeur': SC(1.5)}), (1.4, {'coeur': SC(0.8)}), (2.4, {'coeur': SC(0.3)}), (3.6, {'coeur': SC(0.1)})])
