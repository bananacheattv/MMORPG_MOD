# -*- coding: utf-8 -*-
"""Le Coeur du Silence : boss de la Cite du Silence. « Personne ne parle dans la cite engloutie sous la roche. » La gardienne
de la cite : une haute silhouette voilee d'un linceul de pierre, sans jambes (la robe tombe jusqu'au sol en lambeaux), le
visage un masque lisse aux yeux vides, la bouche cousue de fils qui luisent. Sa poitrine est ouverte comme un reliquaire :
sous les cotes de pierre pale bat un coeur de cristal sarcelle. Derriere sa tete, une aureole de fer brise ou pendent cinq
cloches muettes, sans battant. Bras longs et maigres dans des manches evasees, mains de pierre aux doigts trop longs ; a
l'eveil, elle porte l'index a son masque : « chut ».

Attaques : frappe (au contact : elle abat sa longue main), cri muet (un cri sans son, en cone : l'air se plisse et repousse),
echos (elle frappe des mains : des ondes d'echo partent la ou sont les joueurs), battement (phase 2 : elle serre son coeur,
trois battements, trois ondes a sauter), mains (phase 2 : elle appuie les mains vers le sol, des mains de pierre jaillissent
sous les joueurs), chape (phase 3 : un geste de l'index, des cloches de silence tombent et etouffent le sol), cocon (au
changement de phase : elle s'agenouille, se replie sur son coeur, le labyrinthe d'echos se dresse autour d'elle : des murs
invisibles que seul son battement revele)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import (C_SIL, GLOW_SIL, BASALTE, BASALTE_CLAIR, LINCEUL, LINCEUL_SOMBRE, MASQUE_S, PIERRE_PALE, COTE, COEUR_S, CREUX_S,
                   BRONZE_CLOCHE, FER_CHAINE, SILENCE_GLOW, ETOLE)

KEY = 'silence'
TITLE = 'Le Cœur du Silence'
CLS = 'Silence'
ENTITY_CLASS = 'SilenceEntity'
VISIBLE_BOX = (2.8, 6.0, 0)
VIEW_SCALE = 1.9
SHEET_SCALE = 1.2
GIF_SCALE = 1.3
NOMS = ('Le Cœur du Silence', 'The Heart of Silence')
SONS = {
    'eveil': (1, 'Le Cœur du Silence s\'éveille', 'The Heart of Silence awakens'),
    'cri': (2, 'Un souffle sous le masque', 'A breath behind the mask'),
    'rugissement': (2, 'Le Cœur du Silence gronde', 'The Heart of Silence rumbles'),
    'frappe': (1, 'Une main de pierre s\'abat', 'A stone hand slams'),
    'cri_muet': (1, 'Un cri muet', 'A silent scream'),
    'echos': (1, 'Des mains qui claquent', 'Hands clap'),
    'echo': (3, 'Un écho résonne', 'An echo rings'),
    'battement': (1, 'Le cœur bat', 'The heart beats'),
    'mains': (1, 'La pierre se soulève', 'The stone heaves'),
    'main': (2, 'Une main de pierre jaillit', 'A stone hand bursts out'),
    'chape': (1, 'Une cloche de silence tombe', 'A bell of silence falls'),
    'cocon': (1, 'Le labyrinthe d\'échos se dresse', 'The maze of echoes rises'),
    'pulsation': (1, 'Le battement révèle les murs', 'The heartbeat reveals the walls'),
    'mur': (2, 'Un mur d\'écho repousse', 'A wall of echoes pushes back'),
    'coup_coeur': (2, 'Le cœur est frappé', 'The heart is struck'),
    'chute': (1, 'Le labyrinthe s\'effondre', 'The maze collapses'),
    'grand_silence': (1, 'Le grand silence', 'The great silence'),
    'touche': (3, 'Le Cœur du Silence est touché', 'The Heart of Silence is hit'),
    'pas': (4, 'Un linceul qui traîne', 'A dragging shroud'),
    'mort': (1, 'Le cœur se brise', 'The heart shatters'),
    'ambiance': (2, 'La cité engloutie', 'The sunken city'),
}
FRAPPES = {'eveil': 3.4, 'frappe': 0.6, 'cri_muet': 0.7, 'echos': 0.9, 'battement': 0.6, 'mains': 0.8, 'chape': 0.8}

BELLS = ['cloche_0', 'cloche_1', 'cloche_2', 'cloche_3', 'cloche_4']
BODY = ['corps', 'robe', 'tete', 'cloches', 'coeur', 'bras_d', 'avant_bras_d', 'main_d', 'doigts_d', 'index_d', 'bras_g', 'avant_bras_g',
        'main_g', 'doigts_g', 'index_g']


def build():
    m = ek.Model(KEY, TITLE)
    cube = m.cube
    m.cube = lambda b, n, frm, size, mat, **kw: cube(b, n, frm, tuple(max(1, int(v + 0.5)) for v in size), mat, **kw)   # box UV : tailles entieres
    m.bone('racine', (0, 0, 0))
    # robe du linceul : quatre paliers qui s'evasent jusqu'au sol, lambeaux effiloches tout autour de l'ourlet
    ro = m.bone('robe', (0, 30, 0), 'racine')
    m.cube(ro, 'robe_1', (-13, 0, -11), (26, 10, 22), LINCEUL_SOMBRE)
    m.cube(ro, 'robe_2', (-11.5, 9, -9.5), (23, 10, 19), LINCEUL_SOMBRE)
    m.cube(ro, 'robe_3', (-9.5, 18, -8), (19, 9, 16), LINCEUL_SOMBRE)
    m.cube(ro, 'robe_4', (-8, 26, -6.5), (16, 6, 13), LINCEUL)
    for j, (x, z, a) in enumerate(((-9, -11.6, 0), (-3, -11.6, 0), (3, -11.6, 0), (9, -11.6, 0), (-8, 10.6, 180), (0, 10.6, 180), (8, 10.6, 180),
                                   (13.6, -5, 90), (13.6, 2, 90), (13.6, 8, 90), (-13.6, -5, 270), (-13.6, 2, 270), (-13.6, 8, 270))):
        m.cube(ro, f'lambeau_{j}', (x - 1.5, -1, z - 0.5), (3, 5 + (j % 3), 1), LINCEUL_SOMBRE, rot=(-12, a, 0), origin=(x, 5, z),
               share=f'lambeau_{j % 3}')
    # etole sarcelle qui pend de la ceinture (deux bandes brodees de signes muets)
    for k, (y0, h, z) in enumerate(((26, 6, -7.2), (18, 8, -8.7), (9, 9, -10.2), (0, 9, -11.7))):
        m.cube(ro, f'etole_{k}', (-1.5, y0, z), (3, h, 1), ETOLE, share=f'etole_{k}')
    # buste : linceul, poitrine ouverte en reliquaire (cotes de pierre pale, creux sombre, coeur de cristal)
    co = m.bone('corps', (0, 32, 0), 'racine')
    m.cube(co, 'ceinture', (-8.5, 31, -7), (17, 3, 14), BRONZE_CLOCHE)
    m.cube(co, 'ventre', (-7.5, 33, -6), (15, 8, 12), LINCEUL)
    m.cube(co, 'torse', (-9.5, 40, -5), (19, 15, 11), LINCEUL)
    m.cube(co, 'cage_fond', (-5.5, 41.5, -5.3), (11, 13, 1), CREUX_S)
    for i in range(5):
        y = 42.5 + i * 2.5
        ln = 6 - abs(i - 1.5) * 0.6
        for s in (1, -1):
            m.cube(co, f'cote_{"d" if s > 0 else "g"}_{i}', ((0.9 if s > 0 else -0.9 - ln), y, -6.6), (ln, 1, 2), COTE, rot=(0, 0, -14 * s),
                   origin=(0, y + 0.5, -6), share=f'cote_{i}')
    m.cube(co, 'sternum', (-1, 42, -7.0), (2, 13, 1), COTE)
    for s, sx in (('d', 1), ('g', -1)):
        m.cube(co, f'pan_{s}', ((5.0 if sx > 0 else -9.5), 39, -7.2), (4.5, 17, 2), LINCEUL, rot=(0, -18 * sx, 0), origin=(sx * 7.5, 48, -6.2),
               share='pan')
        m.cube(co, f'epaule_{s}', ((9 if sx > 0 else -14), 45, -6.5), (5, 10, 13), LINCEUL, rot=(0, 0, 10 * sx), origin=(sx * 11, 55, 0),
               share='epaule')
    m.cube(co, 'mantelet', (-12, 51, -7), (24, 5, 14), LINCEUL)
    m.cube(co, 'mantelet_bord', (-12.5, 50, -7.5), (25, 1, 15), LINCEUL_SOMBRE)
    m.cube(co, 'cou', (-3, 55, -3), (6, 3, 6), PIERRE_PALE)
    ce = m.bone('coeur', (0, 48, -5), co)
    m.cube(ce, 'coeur_cristal', (-3, 45, -7.4), (6, 6, 6), COEUR_S, rot=(0, 0, 45), origin=(0, 48, -4.4))
    m.cube(ce, 'coeur_lueur', (-1, 47, -8.0), (2, 2, 1), SILENCE_GLOW)
    # tete : masque ovale de pierre pale dans le creux sombre d'une grande capuche penchee
    te = m.bone('tete', (0, 57, 0), co)
    m.cube(te, 'capuche_fond', (-5.5, 56.5, -6.2), (11, 12, 2), CREUX_S)
    m.cube(te, 'masque', (-4, 58.5, -6.9), (8, 10, 6), MASQUE_S)
    m.cube(te, 'menton', (-3, 57, -6.6), (6, 2, 5), PIERRE_PALE)
    m.cube(te, 'front', (-4.5, 67.5, -7.1), (9, 1, 3), PIERRE_PALE)
    m.cube(te, 'capuche_haut', (-7.5, 69, -8), (15, 5, 15), LINCEUL)
    m.cube(te, 'capuche_pointe', (-4.5, 72, -6), (9, 3, 11), LINCEUL, rot=(22, 0, 0), origin=(0, 72, 0))
    m.cube(te, 'capuche_d', (5.5, 55, -8), (2, 15, 14), LINCEUL)
    m.cube(te, 'capuche_g', (-7.5, 55, -8), (2, 15, 14), LINCEUL)
    m.cube(te, 'capuche_dos', (-7.5, 54, 4.5), (15, 16, 3), LINCEUL_SOMBRE)
    m.cube(te, 'capuche_bord', (-6.5, 68, -8.6), (13, 2, 1), LINCEUL_SOMBRE)
    for sx in (1, -1):
        m.cube(te, f'capuche_lisiere_{sx}', ((5.5 if sx > 0 else -6.5), 55, -8.6), (1, 13, 1), LINCEUL_SOMBRE, share='lisiere')
    # aureole de fer brise derriere la tete, cinq cloches muettes (sans battant) qui pendent
    cl = m.bone('cloches', (0, 62, 9), co)
    R, CY = 15.0, 62.0
    for j, a in enumerate(range(-80, 81, 20)):
        if a in (-20, 40):                                   # aureole brisee : deux segments manquent
            continue
        x, y = R * math.sin(math.radians(a)), CY + R * math.cos(math.radians(a))
        m.cube(cl, f'aureole_{j}', (x - 2.5, y - 1, 9), (5, 2, 2), FER_CHAINE, rot=(0, 0, -a), origin=(x, y, 10), share='aureole')
    for k, a in enumerate((-60, -30, 0, 30, 60)):
        x, y = R * math.sin(math.radians(a)), CY + R * math.cos(math.radians(a))
        b = m.bone(BELLS[k], (x, y, 10), cl)
        m.cube(b, f'chainette_{k}', (x - 0.5, y - 3, 9.5), (1, 3, 1), FER_CHAINE, share='chainette')
        m.cube(b, f'cloche_{k}_corps', (x - 2, y - 8, 8), (4, 5, 4), BRONZE_CLOCHE, share='cloche_corps')
        m.cube(b, f'cloche_{k}_levre', (x - 2.5, y - 9, 7.5), (5, 2, 5), BRONZE_CLOCHE, share='cloche_levre')
    # bras longs et maigres, manches evasees, mains de pierre aux doigts trop longs (index a part : « chut »)
    for s, sx in (('d', 1), ('g', -1)):
        x = sx * 12
        ba = m.bone(f'bras_{s}', (x, 52, 0), co, rot=(0, 0, 4 * sx))
        m.cube(ba, f'manche_haut_{s}', (x - 3, 41, -3), (6, 13, 6), LINCEUL, share='manche_haut')
        ab = m.bone(f'avant_bras_{s}', (x, 42, 0), ba)
        m.cube(ab, f'manche_bas_{s}', (x - 3.5, 29, -3.5), (7, 13, 7), LINCEUL_SOMBRE, share='manche_bas')
        m.cube(ab, f'poignet_{s}', (x - 2, 27, -2), (4, 3, 4), PIERRE_PALE, share='poignet')
        mn = m.bone(f'main_{s}', (x, 27, 0), ab)
        m.cube(mn, f'paume_{s}', (x - 2, 22, -2), (4, 5, 4), PIERRE_PALE, share='paume')
        dg = m.bone(f'doigts_{s}', (x, 22, 0), mn)
        for k, dx in enumerate((-0.4, 0.9)):
            m.cube(dg, f'doigt_{s}_{k}', (x + dx * sx - 0.5, 15, -1.5 + k * 1.6), (1, 7, 1), PIERRE_PALE, share='doigt')
        m.cube(dg, f'pouce_{s}', (x - 1.8 * sx - 0.5, 18, -1.8), (1, 4, 1), PIERRE_PALE, share='pouce')
        ix = m.bone(f'index_{s}', (x, 22, -1.5), mn)
        m.cube(ix, f'index_{s}_d', (x - 1.4 * sx - 0.5, 14, -2.2), (1, 8, 1), PIERRE_PALE, share='index')
    return m


COLORS = {'racine': 0, 'corps': 0, 'robe': 1, 'tete': 2, 'cloches': 3, 'coeur': 5, 'bras_d': 4, 'bras_g': 4, 'main_d': 1, 'main_g': 1,
          'cloche_0': 5, 'cloche_2': 5, 'cloche_4': 5}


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
    pose.update({'bras_d': (12, 0, 6), 'avant_bras_d': (24, 0, 0), 'bras_g': (10, 0, -6), 'avant_bras_g': (22, 0, 0), 'tete': (6, 0, 0),
                 'doigts_d': (10, 0, 0), 'doigts_g': (10, 0, 0)})

    def bells(a, dur, amp=6, n=1):
        """Les cloches muettes se balancent, chacune en decalage (sans jamais sonner)."""
        for k, b in enumerate(BELLS):
            ks = []
            for j in range(4 * n + 1):
                t = dur * j / (4 * n)
                ph = (j + k) % 4
                ks.append((t, {b: (amp * 0.3 * (1 if ph in (0, 1) else -1), 0, amp * (1 if ph == 1 else -1 if ph == 3 else 0))}, 'catmullrom'))
            P(a, ks, bones=[b])

    def beat(a, times, big=1.35):
        """Battements du coeur (eclat a chaque battement)."""
        ks = [(0, {'coeur': SC(1)})]
        for t in times:
            ks += [(max(0, t - 0.08), {'coeur': SC(1)}), (t, {'coeur': SC(big)}, L), (t + 0.16, {'coeur': SC(0.95)})]
        P(a, ks, 'scale', bones=['coeur'])

    def glide(a, dur, amp=0.8, n=1):
        ks = []
        for j in range(4 * n + 1):
            t = dur * j / (4 * n)
            ks.append((t, {'corps': (0, amp * (1 if j % 4 == 1 else -1 if j % 4 == 3 else 0), 0)}, 'catmullrom'))
        P(a, ks, 'position', bones=['corps'])

    # --- repos (2 s) : elle se tient penchee, les mains pendantes, le coeur bat lentement, les cloches se balancent sans un son
    a = m.anim('repos', 2.0, 'loop')
    P(a, [(0, pose), (1.0, M(pose, {'tete': (9, 3, 0), 'bras_d': (14, 0, 7), 'bras_g': (12, 0, -7), 'robe': (2, 0, 0)})), (2.0, pose)], bones=BODY)
    bells(a, 2.0, 5)
    beat(a, [0.3, 1.3], 1.2)
    glide(a, 2.0, 0.6)

    # --- marche (2 s) : elle glisse, la robe traine, buste penche, bras ballants en arriere
    a = m.anim('marche', 2.0, 'loop')
    av = M(pose, {'corps': (10, 0, 0), 'robe': (-6, 0, 0), 'bras_d': (-14, 0, 8), 'bras_g': (-14, 0, -8), 'tete': (4, 0, 0)})
    P(a, [(0, av), (0.5, M(av, {'corps': (10, 4, 0), 'robe': (-4, -3, 0)})), (1.0, M(av, {'corps': (12, 0, 0)})),
          (1.5, M(av, {'corps': (10, -4, 0), 'robe': (-4, 3, 0)})), (2.0, av)], bones=BODY)
    bells(a, 2.0, 9, 2)
    beat(a, [0.4, 1.4], 1.2)
    glide(a, 2.0, 0.5, 2)

    # --- eveil (4,6 s, frappe 3,4) : agenouillee, repliee sur son coeur ; elle se redresse lentement, le coeur s'allume, puis
    # elle porte l'index a son masque : « chut » (onde de silence)
    a = m.anim('eveil', 4.6, 'once')
    replie = M(pose, {'corps': (40, 0, 0), 'tete': (30, 0, 0), 'bras_d': (10, 0, -20), 'bras_g': (10, 0, 20), 'avant_bras_d': (80, 60, 0),
                      'avant_bras_g': (80, -60, 0), 'robe': (0, 0, 0)})
    debout = M(pose, {'corps': (-6, 0, 0), 'tete': (-8, 0, 0), 'bras_d': (30, 0, 40), 'bras_g': (30, 0, -40)})
    chut = M(pose, {'corps': (-4, 0, 0), 'tete': (-4, 0, 0), 'bras_d': (40, 30, -30), 'avant_bras_d': (110, 0, 0), 'main_d': (10, 0, 0),
                    'doigts_d': (110, 0, 0), 'index_d': (0, 0, 0), 'bras_g': (8, 0, -16)})
    P(a, [(0, replie), (1.4, replie), (2.6, debout), (3.1, M(chut, {'bras_d': (40, -10, -20)})), (3.4, chut, L), (4.0, chut), (4.6, pose)], bones=BODY)
    P(a, [(0, {'corps': (0, -16, 0), 'robe': (0, -10, 0)}), (1.4, {'corps': (0, -15, 0), 'robe': (0, -10, 0)}),
          (2.8, {'corps': (0, 1, 0), 'robe': (0, 0, 0)}), (3.4, {'corps': (0, 0, 0), 'robe': (0, 0, 0)})], 'position', bones=['corps', 'robe'])
    P(a, [(0, {'robe': (1, 0.6, 1)}), (1.4, {'robe': (1, 0.62, 1)}), (2.8, {'robe': SC(1)})], 'scale', bones=['robe'])
    beat(a, [0.6, 1.5, 2.2, 2.8, 3.4], 1.5)
    bells(a, 4.6, 8, 2)

    # --- frappe (1,2 s, frappe 0,6) : elle leve sa longue main droite et l'abat devant elle, doigts tendus
    a = m.anim('frappe', 1.2, 'once')
    leve = M(pose, {'bras_d': (165, 0, 20), 'avant_bras_d': (20, 0, 0), 'corps': (-10, -16, 0), 'tete': (-6, 0, 0), 'doigts_d': (0, 0, 0)})
    abat = M(pose, {'bras_d': (70, 0, 4), 'avant_bras_d': (6, 0, 0), 'main_d': (20, 0, 0), 'doigts_d': (0, 0, 0), 'corps': (24, 12, 0), 'tete': (14, 0, 0)})
    P(a, [(0, pose), (0.42, leve), (0.6, abat, L), (0.9, abat), (1.2, pose)], bones=BODY)
    bells(a, 1.2, 10)

    # --- cri muet (1,4 s, frappe 0,7) : tete rejetee, bras ouverts, la poitrine s'ouvre (cotes ecartees) : l'air se plisse
    a = m.anim('cri_muet', 1.4, 'once')
    inspire = M(pose, {'corps': (16, 0, 0), 'tete': (26, 0, 0), 'bras_d': (20, 0, -10), 'bras_g': (20, 0, 10), 'avant_bras_d': (60, 0, 0),
                       'avant_bras_g': (60, 0, 0)})
    cri = M(pose, {'corps': (-18, 0, 0), 'tete': (-30, 0, 0), 'bras_d': (40, 0, 80), 'bras_g': (40, 0, -80), 'avant_bras_d': (0, 0, 0),
                   'avant_bras_g': (0, 0, 0), 'doigts_d': (0, 0, 0), 'doigts_g': (0, 0, 0)})
    P(a, [(0, pose), (0.5, inspire), (0.7, cri, L), (1.1, cri), (1.4, pose)], bones=BODY)
    beat(a, [0.7], 1.6)
    bells(a, 1.4, 14)

    # --- echos (1,8 s, frappe 0,9) : elle ecarte les mains et les frappe l'une contre l'autre devant son masque
    a = m.anim('echos', 1.8, 'once')
    ouvre = M(pose, {'bras_d': (90, 0, 70), 'bras_g': (90, 0, -70), 'avant_bras_d': (10, 0, 0), 'avant_bras_g': (10, 0, 0), 'corps': (-8, 0, 0),
                     'doigts_d': (0, 0, 0), 'doigts_g': (0, 0, 0)})
    claque = M(pose, {'bras_d': (95, 0, -14), 'bras_g': (95, 0, 14), 'avant_bras_d': (10, 0, 0), 'avant_bras_g': (10, 0, 0), 'corps': (8, 0, 0),
                      'doigts_d': (0, 0, 0), 'doigts_g': (0, 0, 0), 'tete': (10, 0, 0)})
    P(a, [(0, pose), (0.7, ouvre), (0.9, claque, L), (1.3, claque), (1.8, pose)], bones=BODY)
    bells(a, 1.8, 12)

    # --- battement (2 s, battements 0,6 / 1,0 / 1,4) : elle serre son coeur a deux mains, trois battements qui la secouent
    a = m.anim('battement', 2.0, 'once')
    serre = M(pose, {'bras_d': (10, 0, -20), 'bras_g': (10, 0, 20), 'avant_bras_d': (90, 60, 0), 'avant_bras_g': (90, -60, 0), 'corps': (12, 0, 0),
                     'tete': (16, 0, 0)})
    coup = M(serre, {'corps': (-10, 0, 0), 'tete': (-14, 0, 0)})
    P(a, [(0, pose), (0.4, serre), (0.6, coup, L), (0.8, serre), (1.0, coup, L), (1.2, serre), (1.4, coup, L), (1.7, serre), (2.0, pose)], bones=BODY)
    beat(a, [0.6, 1.0, 1.4], 1.7)
    bells(a, 2.0, 12, 2)

    # --- mains (1,6 s, frappe 0,8) : elle se penche et appuie ses deux mains ouvertes vers le sol
    a = m.anim('mains', 1.6, 'once')
    hautm = M(pose, {'bras_d': (150, 0, 30), 'bras_g': (150, 0, -30), 'avant_bras_d': (20, 0, 0), 'avant_bras_g': (20, 0, 0), 'corps': (-10, 0, 0),
                     'doigts_d': (0, 0, 0), 'doigts_g': (0, 0, 0)})
    appuie = M(pose, {'bras_d': (50, 0, 20), 'bras_g': (50, 0, -20), 'avant_bras_d': (0, 0, 0), 'avant_bras_g': (0, 0, 0), 'main_d': (-60, 0, 0),
                      'main_g': (-60, 0, 0), 'doigts_d': (-20, 0, 0), 'doigts_g': (-20, 0, 0), 'corps': (36, 0, 0), 'tete': (10, 0, 0), 'robe': (6, 0, 0)})
    P(a, [(0, pose), (0.5, hautm), (0.8, appuie, L), (1.3, appuie), (1.6, pose)], bones=BODY)
    bells(a, 1.6, 12)

    # --- chape (1,6 s, frappe 0,8) : index leve, elle balaie l'arene d'un geste lent : des cloches de silence tombent
    a = m.anim('chape', 1.6, 'once')
    index = M(pose, {'bras_d': (105, 0, 8), 'avant_bras_d': (0, 0, 0), 'doigts_d': (110, 0, 0), 'index_d': (0, 0, 0), 'corps': (-6, 26, 0),
                     'tete': (-10, 10, 0)})
    balaye = M(index, {'bras_d': (100, 0, -14), 'corps': (-4, -28, 0), 'tete': (-8, -10, 0)})
    P(a, [(0, pose), (0.45, index), (0.8, balaye, L), (1.2, balaye), (1.6, pose)], bones=BODY)
    bells(a, 1.6, 10)

    # --- cocon (2 s, boucle) : agenouillee, enveloppee dans ses bras, le coeur bat fort et seul luit dans le linceul
    a = m.anim('cocon', 2.0, 'loop')
    cocon = M(pose, {'corps': (34, 0, 0), 'tete': (34, 0, 0), 'bras_d': (10, 0, -20), 'bras_g': (10, 0, 20), 'avant_bras_d': (75, 60, 0),
                     'avant_bras_g': (75, -60, 0), 'cloches': (-20, 0, 0)})
    P(a, [(0, cocon), (1.0, M(cocon, {'corps': (31, 0, 0), 'tete': (36, 0, 0)})), (2.0, cocon)], bones=BODY)
    P(a, [(0, {'corps': (0, -12, 0), 'robe': (0, -8, 0)}), (2.0, {'corps': (0, -12, 0), 'robe': (0, -8, 0)})], 'position', bones=['corps', 'robe'])
    P(a, [(0, {'robe': (1.1, 0.7, 1.1)}), (2.0, {'robe': (1.1, 0.7, 1.1)})], 'scale', bones=['robe'])
    beat(a, [0.25, 1.25], 1.5)
    bells(a, 2.0, 4)

    # --- degats (0,5 s) : elle recule, masque rejete, les cloches s'entrechoquent sans bruit
    a = m.anim('degats', 0.5, 'once')
    choc = M(pose, {'corps': (-12, 6, 0), 'tete': (-16, -6, 6)})
    P(a, [(0, pose), (0.08, choc, L), (0.25, M(choc, {'tete': (-6, -3, 0)})), (0.5, pose)], bones=BODY)
    bells(a, 0.5, 14)

    # --- mort (3,8 s, figee) : le coeur se fend et s'eteint, les cloches tombent, elle s'affaisse a genoux puis en avant
    a = m.anim('mort', 3.8, 'hold')
    cri = M(pose, {'tete': (-30, 0, 0), 'bras_d': (60, 0, -30), 'bras_g': (60, 0, 30), 'avant_bras_d': (80, 0, 0), 'avant_bras_g': (80, 0, 0),
                   'corps': (-14, 0, 0)})
    tombe = M(pose, {'corps': (70, 0, 6), 'tete': (24, 0, 10), 'bras_d': (-10, 0, 40), 'bras_g': (-20, 0, -50), 'avant_bras_d': (0, 0, 0),
                     'avant_bras_g': (0, 0, 0), 'cloches': (30, 0, 0)})
    P(a, [(0, pose), (0.4, cri, L), (1.4, cri), (2.6, tombe), (3.8, tombe)], bones=BODY)
    P(a, [(0, {}), (1.4, {'corps': (0, 0, 0), 'robe': (0, 0, 0)}), (2.6, {'corps': (0, -18, 0), 'robe': (0, -9, 0)}, L),
          (2.9, {'corps': (0, -16, 0), 'robe': (0, -9, 0)}), (3.8, {'corps': (0, -17, 0), 'robe': (0, -9, 0)})], 'position', bones=['corps', 'robe'])
    P(a, [(0, {'robe': SC(1)}), (1.4, {'robe': SC(1)}), (2.6, {'robe': (1.15, 0.6, 1.15)}), (3.8, {'robe': (1.15, 0.6, 1.15)})], 'scale', bones=['robe'])
    P(a, [(0, {'coeur': SC(1)}), (0.4, {'coeur': SC(1.6)}, L), (1.4, {'coeur': SC(1.4)}), (2.2, {'coeur': SC(0.05)}), (3.8, {'coeur': SC(0.05)})],
      'scale', bones=['coeur'])
    ks = [(0, {b: (0, 0, 0) for b in BELLS}), (1.4, {b: (0, 0, 0) for b in BELLS})]
    ks.append((2.4, {b: (60 + 15 * k, 0, (-1) ** k * 30) for k, b in enumerate(BELLS)}))
    ks.append((3.8, {b: (70 + 15 * k, 0, (-1) ** k * 34) for k, b in enumerate(BELLS)}))
    P(a, ks, bones=BELLS)
    return m
