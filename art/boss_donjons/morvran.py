# -*- coding: utf-8 -*-
"""Morvran, le Capitaine Noye : boss du Galion des Brumes. Le capitaine du galion echoue n'a jamais quitte son navire : la mer
l'a garde, gonfle et verdi, couvert de balanes, et la brume le ramene chaque nuit sur le pont. Colosse vouté dans un long
manteau de capitaine detrempe aux basques dechirees, tricorne ruisselant d'algues, barbe de varech, poitrail creve d'ou
luit la froide lueur des noyes. Il traine dans la main droite une ancre enorme couverte de balanes et de runes ; sa main
gauche est un crochet ou pend une lanterne a flamme spectrale.

Attaques : ancre (leve l'ancre et l'abat devant lui), chaine (fait tournoyer l'ancre autour de lui), harpon (lance l'ancre
au bout de sa chaine et ramene ce qu'elle accroche), bordee (leve la lanterne : les canons du vaisseau fantome tirent sur
des cercles annonces), lame (abat l'ancre a deux mains : une lame de fond balaie le pont), brume (se fond dans la brume et
reparait sur le flanc de sa cible : coup de crochet), cloche (appelle les noyes : les cloches de brume sonnent et le
protegent tant qu'on ne les brise pas)."""
import entity_kit as ek
from entity_kit import stamp, border, rivets
from style import (C_GAL, GLOW_GAL, P_LAITON, P_SPECTRE, P_ALGUE, P_CORAIL, MANTEAU, MANTEAU_CLAIR, NOYE, LAITON, FER, FER_ANCRE,
                   SPECTRE, ALGUE, BOIS_NOYE, CORAIL, CORAIL_ROUGE, FEUTRE, CUIR_NOYE, PANTALON, cage_spectrale, flamme_spectrale,
                   runes_spectrales, barnacles)

KEY = 'morvran'
TITLE = 'Morvran, le Capitaine Noyé'
CLS = 'Morvran'
ENTITY_CLASS = 'MorvranEntity'
VISIBLE_BOX = (1.8, 4.3, 0)
VIEW_SCALE = 2.6
SHEET_SCALE = 1.5
GIF_SCALE = 1.6
NOMS = ('Morvran, le Capitaine Noyé', 'Morvran, the Drowned Captain')
SONS = {
    'eveil': (1, 'Morvran remonte des flots', 'Morvran rises from the waves'),
    'rugissement': (2, 'Morvran rugit', 'Morvran roars'),
    'ancre': (1, "L'ancre s'abat", 'The anchor slams down'),
    'chaine': (1, "La chaîne de l'ancre siffle", 'The anchor chain whirls'),
    'harpon': (1, "Morvran lance son ancre", 'Morvran hurls his anchor'),
    'ancre_retour': (1, "L'ancre revient en raclant", 'The anchor drags back'),
    'bordee': (1, 'Morvran ordonne la bordée', 'Morvran orders a broadside'),
    'canon': (3, 'Un canon fantôme tonne', 'A ghost cannon booms'),
    'boulet': (3, 'Un boulet s’écrase', 'A cannonball crashes'),
    'lame': (1, 'Une lame de fond déferle', 'A ground swell crashes'),
    'brume': (1, 'Morvran se fond dans la brume', 'Morvran fades into the mist'),
    'crochet': (1, 'Le crochet fend l’air', 'The hook slashes'),
    'cloche': (1, 'Les cloches de brume sonnent', 'The mist bells toll'),
    'cloche_brise': (1, 'Une cloche de brume se brise', 'A mist bell shatters'),
    'pas': (4, 'Des bottes détrempées martèlent le pont', 'Soaked boots pound the deck'),
    'cri': (2, 'Morvran gronde de douleur', 'Morvran growls in pain'),
    'mort': (1, 'Morvran sombre dans les flots', 'Morvran sinks into the waves'),
    'ambiance': (2, 'Le galion craque dans la brume', 'The galleon creaks in the mist'),
}
FRAPPES = {'eveil': 2.6, 'ancre': 0.7, 'chaine': 0.8, 'harpon': 0.6, 'bordee': 1.0, 'lame': 0.8, 'brume': 0.5, 'crochet': 0.45, 'cloche': 1.2}

YEUX = stamp(['..KKKKK........KKKKK..', '.KkmCckK......KkcCmkK.', '.KkcCmkK......KkmCckK.', '..KKKKK........KKKKK..'], C_GAL, glow=GLOW_GAL,
             ay='t', dy=6)
BOUCHE = stamp(['..KKKKKKKKKKKK..', '.KwKWKwKKwKWKwK.', '..KKKKKKKKKKKK..'], C_GAL, ay='b', dy=-1)
BOUTONS = stamp(['o.', 'O.', '..', '..', 'o.', 'O.', '..', '..', 'o.', 'O.', '..', '..', 'o.', 'O.'], C_GAL, ax='r', ay='t', dx=-2, dy=3)
EMBLEME = stamp(['..o..', '.ooo.', '..o..', '..o..', 'o.o.o', '.ooo.'], C_GAL, ay='c', dy=1)
ALGUES = ['algue_ep_d', 'algue_ep_g', 'algue_ch_0', 'algue_ch_1', 'algue_ch_2', 'algue_br_d', 'algue_br_g']
BRAS_D = ['bras_d', 'avant_bras_d', 'main_d', 'ancre']
BRAS_G = ['bras_g', 'avant_bras_g', 'main_g', 'lanterne']
JAMBES = ['jambe_d', 'tibia_d', 'pied_d', 'jambe_g', 'tibia_g', 'pied_g']
HAUT = ['torse', 'tete', 'machoire', 'barbe', 'chapeau']
TISSU = ['basque', 'pan_d', 'pan_g']


def strand(m, name, parent, top, length, w=2):
    """Algue qui pend : os au point d'accroche, lanieres de varech."""
    x, y, z = top
    b = m.bone(name, top, parent)
    m.cube(b, f'{name}_c', (x - w / 2, y - length, z - 0.5), (w, length, 1), ALGUE, share=f'algue_{w}_{length}',
           deco={'sides': [ek.tatter(2, seed=len(name))]})
    return b


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    ba = m.bone('bassin', (0, 58, 0), 'racine')
    m.cube(ba, 'hanches', (-18, 50, -11), (36, 12, 22), MANTEAU)
    m.cube(ba, 'ceinture', (-19, 57, -12), (38, 7, 24), CUIR_NOYE, inflate=0.1)
    m.cube(ba, 'boucle', (-5, 56.5, -13.2), (10, 8, 1), LAITON, deco={'north': [border(P_LAITON[1], 'tblr')]})
    # basques du manteau (dos) et pans avant, dechires, alourdis d'eau
    bq = m.bone('basque', (0, 58, 10), ba)
    m.cube(bq, 'basque_c', (-20, 12, 9.5), (40, 46, 3), MANTEAU, deco={'sides': [ek.tatter(7, seed=1.3, holes=0.03)]})
    for s, sx in (('d', 1), ('g', -1)):
        p = m.bone(f'pan_{s}', (10 * sx, 58, -12), ba)
        m.cube(p, f'pan_{s}_c', (10 * sx - 8.5, 20, -13.5), (17, 38, 2), MANTEAU, share='pan', mirror=sx < 0,
               deco={'sides': [ek.tatter(5, seed=2.0 + sx)]})
    # jambes : pantalon sombre, grandes bottes a revers, semelles epaisses
    for s, sx in (('d', 1), ('g', -1)):
        x = 10 * sx
        j = m.bone(f'jambe_{s}', (x, 54, 0), ba)
        m.cube(j, f'cuisse_{s}', (x - 7, 32, -7), (14, 24, 14), PANTALON, share='cuisse', mirror=sx < 0)
        t = m.bone(f'tibia_{s}', (x, 32, 0), j)
        m.cube(t, f'botte_{s}', (x - 8, 6, -8), (16, 26, 16), CUIR_NOYE, share='botte', mirror=sx < 0)
        m.cube(t, f'revers_{s}', (x - 9, 27, -9), (18, 8, 18), CUIR_NOYE, inflate=0.2, share='revers_botte', mirror=sx < 0,
               deco={'sides': [border((40, 30, 22), 'b')]})
        pi = m.bone(f'pied_{s}', (x, 7, -1), t)
        m.cube(pi, f'pied_{s}_c', (x - 9, 0, -16), (18, 8, 22), CUIR_NOYE, share='pied', mirror=sx < 0)
        m.cube(pi, f'semelle_{s}', (x - 9.5, 0, -16.5), (19, 2, 23), BOIS_NOYE, share='semelle', mirror=sx < 0)
    # torse : buste voute, revers a boutons de laiton, poitrail creve (lueur des noyes), baudrier, col haut, bosse
    to = m.bone('torse', (0, 62, 0), ba)
    m.cube(to, 'buste', (-23, 62, -14), (46, 38, 28), MANTEAU)
    m.cube(to, 'cage', (-13, 63, -15.2), (26, 19, 2), SPECTRE, deco={'north': [cage_spectrale]})
    for s, sx in (('d', 1), ('g', -1)):
        m.cube(to, f'revers_{s}', ((9 if sx > 0 else -23), 64, -16), (14, 36, 2), MANTEAU_CLAIR, share='revers', mirror=sx < 0,
               deco={'north': [BOUTONS, border(P_LAITON[3], 'l' if sx > 0 else 'r')]})
    m.cube(to, 'baudrier', (-4, 58, -17.4), (7, 50, 2), CUIR_NOYE, rot=(0, 0, -36), origin=(0, 84, -17),
           deco={'north': [rivets(P_LAITON[5], P_LAITON[1], every=6, rows=('t', 'b'))]})
    m.cube(to, 'col', (-22, 92, -4), (44, 16, 18), MANTEAU, rot=(12, 0, 0), origin=(0, 94, 4))
    m.cube(to, 'bosse', (-21, 86, 3), (42, 14, 13), MANTEAU)
    for k, (x, y, z, w) in enumerate(((-16, 70, 13.5, 5), (12, 80, 13.5, 4), (-4, 92, 15.5, 6), (16, 64, 13.5, 3))):
        m.cube(to, f'balane_dos_{k}', (x, y, z), (w, w, 2), CORAIL, share=f'balane_{w}')
    # tete : visage gonfle et verdi, yeux de lueur, barbe de varech, tricorne ruisselant
    te = m.bone('tete', (0, 100, -6), to)
    m.cube(te, 'crane', (-12, 98, -22), (24, 22, 22), NOYE, deco={'north': [YEUX]})
    m.cube(te, 'nez', (-3, 104, -24), (6, 7, 3), NOYE)
    m.cube(te, 'arcade', (-12, 112, -23), (24, 3, 2), NOYE)
    ma = m.bone('machoire', (0, 100, -10), te)
    m.cube(ma, 'machoire_c', (-11, 92, -23), (22, 8, 20), NOYE, deco={'north': [BOUCHE]})
    br = m.bone('barbe', (0, 94, -22), ma)
    m.cube(br, 'barbe_c', (-9, 80, -24), (18, 14, 3), ALGUE, deco={'sides': [ek.tatter(5, seed=4.4)]})
    m.cube(br, 'barbe_cote_d', (6, 80, -22), (5, 14, 6), ALGUE, deco={'sides': [ek.tatter(3, seed=1.1)]}, share='barbe_cote')
    m.cube(br, 'barbe_cote_g', (-11, 80, -22), (5, 14, 6), ALGUE, deco={'sides': [ek.tatter(3, seed=1.1)]}, share='barbe_cote', mirror=True)
    ch = m.bone('chapeau', (0, 120, -10), te)
    m.cube(ch, 'chapeau_bord', (-19, 119, -29), (38, 2, 38), FEUTRE)
    m.cube(ch, 'chapeau_calotte', (-13, 121, -22), (26, 13, 24), FEUTRE, deco={'north': [EMBLEME]})
    m.cube(ch, 'chapeau_ruban', (-13.5, 121, -22.5), (27, 3, 25), LAITON, inflate=0.05)
    for k, yaw in enumerate((0, 120, -120)):                      # trois rabats releves (tricorne), pointe vers l'avant
        b = m.bone(f'rabat_{k}', (0, 120, -10), ch, rot=(0, yaw, 0))
        m.cube(b, f'rabat_{k}_c', (-17, 119, 8), (34, 14, 3), FEUTRE, rot=(28, 0, 0), origin=(0, 120, 8), share='rabat',
               deco={'sides': [border(P_LAITON[4], 't')]})
    strand(m, 'algue_ch_0', ch, (-15, 120, -20), 22)
    strand(m, 'algue_ch_1', ch, (16, 120, -12), 18)
    strand(m, 'algue_ch_2', ch, (-8, 120, 8), 26, 3)
    # bras droit : manche, epaulette a franges couverte de corail, poing qui tient l'ancre
    for s, sx in (('d', 1), ('g', -1)):
        x = 31 * sx
        b = m.bone(f'bras_{s}', (x, 96, 0), to, rot=(0, 0, 8 * sx))
        m.cube(b, f'manche_{s}', (x - 8.5, 72, -9), (17, 28, 18), MANTEAU, share='manche', mirror=sx < 0)
        m.cube(b, f'epaulette_{s}', (x - 11, 96, -11), (22, 6, 22), LAITON, share='epaulette', mirror=sx < 0)
        m.cube(b, f'frange_{s}', (x - 11.5, 90, -11.5), (23, 6, 23), LAITON, inflate=-0.2, share='frange', mirror=sx < 0,
               deco={'sides': [ek.tatter(4, seed=0.7)], 'down': []})
        strand(m, f'algue_ep_{s}', b, (x + 9 * sx, 92, -6), 20)
        strand(m, f'algue_br_{s}', b, (x + 8 * sx, 80, 6), 16)
        ab = m.bone(f'avant_bras_{s}', (x, 73, 0), b, rot=(0, 0, -8 * sx))
        m.cube(ab, f'avant_bras_{s}_c', (x - 7, 50, -8), (14, 25, 16), MANTEAU, share='avant_bras', mirror=sx < 0)
        m.cube(ab, f'manchette_{s}', (x - 8, 48, -9), (16, 8, 18), MANTEAU_CLAIR, inflate=0.1, share='manchette', mirror=sx < 0,
               deco={'sides': [border(P_LAITON[4], 't')]})
    for k, (x, y, z, w, h) in enumerate(((26, 102, -8, 5, 6), (33, 102, -2, 4, 8), (38, 101, 4, 6, 5), (29, 101, 6, 3, 5))):
        m.cube('bras_d', f'corail_{k}', (x, y, z), (w, h, w), CORAIL_ROUGE if k % 2 else CORAIL, share=f'corail_{w}_{h}')
    md = m.bone('main_d', (31, 50, -1), 'avant_bras_d')
    m.cube(md, 'main_d_c', (24, 37, -8), (14, 13, 14), NOYE)
    # l'ancre : anneau dans le poing, jas de bois cercle de fer, verge runique, bras releves a pattes
    an = m.bone('ancre', (31, 40, -1), md)
    m.cube(an, 'ancre_anneau', (27, 36, -3), (8, 9, 4), FER)
    m.cube(an, 'ancre_jas', (17, 28, -3), (28, 5, 4), BOIS_NOYE, deco={'sides': [rivets((120, 120, 120), (30, 30, 30), every=7)]})
    m.cube(an, 'ancre_verge', (27, 6, -5), (8, 30, 8), FER_ANCRE)
    m.cube(an, 'ancre_diamant', (26, 0, -6), (10, 9, 10), FER)
    for sz, nm in ((-1, 'av'), (1, 'ar')):
        z0 = -23 if sz < 0 else -1
        m.cube(an, f'ancre_bras_{nm}', (27.5, 0.5, z0 - (3 if sz < 0 else 0)), (7, 7, 25), FER_ANCRE, rot=(35 * -sz, 0, 0), origin=(31, 4, -1), share='ancre_bras')
        m.cube(an, f'ancre_patte_{nm}', (24, -1, -32 if sz < 0 else 23), (14, 13, 7), FER, rot=(35 * -sz, 0, 0), origin=(31, 4, -1),
               share='ancre_patte', deco={'sides': [barnacles(1.2)]})
    # main gauche : crochet de fer ou pend la lanterne a flamme spectrale
    mg = m.bone('main_g', (-31, 50, -1), 'avant_bras_g')
    m.cube(mg, 'crochet_tige', (-33, 36, -3), (4, 13, 4), FER)
    m.cube(mg, 'crochet_courbe', (-33, 32, -12), (4, 4, 13), FER)
    m.cube(mg, 'crochet_pointe', (-33, 35, -13), (4, 7, 3), FER)
    la = m.bone('lanterne', (-31, 33, -11), mg)
    m.cube(la, 'lanterne_anneau', (-32, 27, -12), (2, 7, 2), LAITON)
    m.cube(la, 'lanterne_toit', (-37, 22, -16), (12, 5, 10), LAITON, deco={'sides': [rivets(P_LAITON[6], P_LAITON[1], every=4, rows=('b',))]})
    m.cube(la, 'lanterne_verre', (-35, 10, -14), (8, 12, 6), SPECTRE, deco={'*': [flamme_spectrale]})
    for k, (dx, dz) in enumerate(((-36, -15), (-27, -15), (-36, -9), (-27, -9))):
        m.cube(la, f'lanterne_barreau_{k}', (dx, 10, dz), (1, 12, 1), LAITON, share='barreau')
    m.cube(la, 'lanterne_socle', (-37, 7, -16), (12, 3, 10), LAITON)
    return m


COLORS = {'racine': 0, 'bassin': 1, 'torse': 1, 'tete': 2, 'chapeau': 3, 'bras_d': 4, 'bras_g': 4, 'ancre': 6, 'lanterne': 5, 'basque': 3}


def animations(m):
    M, SC = ek.M, ek.SC
    L = 'linear'
    P = ek.key_poses
    ALL = HAUT + BRAS_D + BRAS_G + JAMBES + TISSU + ['bassin']
    GLOW = ['lanterne']
    # garde : voute, tete en avant, ancre qui pend, lanterne tenue un peu devant
    pose = {'torse': (-12, 0, 0), 'tete': (10, 0, 0), 'bras_d': (8, 0, 0), 'avant_bras_d': (10, 0, 0), 'ancre': (-18, 40, 0),
            'bras_g': (16, 0, -4), 'avant_bras_g': (30, 0, 0), 'main_g': (-10, 0, 0), 'lanterne': (-34, 0, 0), 'basque': (6, 0, 0)}

    def weed(a, dur, amp=8):
        ek.sway(a, ALGUES, dur, amp, axis=0, phase_step=0.17)

    def lamp(a, frames):
        P(a, frames, 'scale', bones=GLOW)

    # --- repos (3,6 s) : souffle lourd, la tete balaie le pont, la lanterne oscille, les algues ondulent
    a = m.anim('repos', 3.6, 'loop')
    P(a, [(0, pose), (0.9, M(pose, {'torse': (2, 0, 0), 'tete': (-2, 14, 0), 'lanterne': (6, 0, 4)})),
          (1.8, M(pose, {'torse': (-1, 0, 0), 'machoire': (-6, 0, 0), 'lanterne': (0, 0, -4), 'ancre': (4, 0, 0)})),
          (2.7, M(pose, {'torse': (2, 0, 0), 'tete': (-2, -14, 0), 'lanterne': (-6, 0, 3)})), (3.6, pose)], bones=ALL)
    P(a, [(0, {}), (1.8, {'torse': (0, 1.2, 0)}), (3.6, {})], 'position', bones=['torse'])
    lamp(a, [(0, {'lanterne': SC(1)}), (1.2, {'lanterne': SC(1.04)}), (2.4, {'lanterne': SC(0.98)}), (3.6, {'lanterne': SC(1)})])
    weed(a, 3.6, 10)

    # --- marche (1,6 s) : pas lourds et traines, le torse roule, l'ancre balance et racle
    a = m.anim('marche', 1.6, 'loop')
    fr, pr = [], []
    import math
    for i in range(9):
        ph = i / 8
        s, c = math.sin(2 * math.pi * ph), math.cos(2 * math.pi * ph)
        out = M(pose, {'jambe_d': (26 * s, 0, 0), 'tibia_d': (-26 * max(0.0, -c), 0, 0), 'pied_d': (-8 * s, 0, 0),
                       'jambe_g': (-26 * s, 0, 0), 'tibia_g': (-26 * max(0.0, c), 0, 0), 'pied_g': (8 * s, 0, 0),
                       'torse': (0, -8 * s, 3 * s), 'tete': (2 * c, 6 * s, -2 * s), 'bras_d': (-10 * s, 0, 0), 'ancre': (8 * s, 0, 0),
                       'bras_g': (14 * s, 0, 0), 'lanterne': (-10 * s, 0, 0), 'pan_d': (20 * max(0.0, s), 0, 0), 'pan_g': (20 * max(0.0, -s), 0, 0),
                       'basque': (8 + 6 * abs(s), 0, 0)})
        fr.append((1.6 * ph, out, 'catmullrom'))
        pr.append((1.6 * ph, {'bassin': (0, -2.5 * abs(c), 0)}, 'catmullrom'))
    P(a, fr, bones=ALL)
    P(a, pr, 'position', bones=['bassin'])
    weed(a, 0.8, 14)

    # --- eveil (4 s, frappe 2,6) : remonte du fond, tete basse, ruisselant ; se redresse, leve la lanterne, rugit et
    #     abat l'ancre sur le pont
    a = m.anim('eveil', 4.0, 'once')
    noye = M(pose, {'torse': (-40, 0, 0), 'tete': (-20, 0, 0), 'bras_d': (-10, 0, 10), 'bras_g': (-6, 0, -10), 'lanterne': (-10, 0, 0),
                    'basque': (30, 0, 0), 'pan_d': (-20, 0, 0), 'pan_g': (-20, 0, 0)})
    dresse = M(pose, {'torse': (6, 0, 0), 'tete': (-10, 0, 0), 'bras_g': (150, 0, -16), 'avant_bras_g': (-20, 0, 0), 'lanterne': (-150, 0, 0),
                      'bras_d': (30, 0, 20), 'ancre': (-30, 0, 0)})
    rugit = M(dresse, {'torse': (10, 0, 0), 'tete': (-26, 0, 0), 'machoire': (-40, 0, 0), 'barbe': (30, 0, 0),
                       'bras_d': (130, 0, 10), 'avant_bras_d': (-20, 0, 0), 'ancre': (-40, 0, 0)})
    abat = M(pose, {'torse': (-34, 0, 0), 'tete': (6, 0, 0), 'machoire': (-30, 0, 0), 'bras_d': (40, 0, 4), 'avant_bras_d': (-10, 0, 0),
                    'ancre': (10, 0, 0), 'bras_g': (60, 0, -30), 'lanterne': (-60, 0, 0), 'jambe_d': (-20, 0, 0), 'jambe_g': (24, 0, 0),
                    'tibia_g': (-30, 0, 0), 'basque': (-14, 0, 0)})
    P(a, [(0, noye), (1.5, M(noye, {'torse': (14, 0, 0)})), (2.0, dresse), (2.35, rugit), (2.6, abat, L), (2.8, M(abat, {'torse': (4, 0, 0)})),
          (3.3, abat), (4.0, pose)], bones=ALL)
    P(a, [(0, {'bassin': (0, -150, 0)}), (0.4, {'bassin': (0, -120, 0)}), (1.6, {'bassin': (0, -10, 0)}), (2.0, {'bassin': (0, 2, 0)}),
          (2.6, {'bassin': (0, -6, -2)}, L), (3.3, {'bassin': (0, -6, -2)}), (4.0, {})], 'position', bones=['bassin'])
    lamp(a, [(0, {'lanterne': SC(0.2)}), (1.6, {'lanterne': SC(0.6)}), (2.0, {'lanterne': SC(1.2)}), (2.6, {'lanterne': SC(1.1)}),
             (4.0, {'lanterne': SC(1)})])
    weed(a, 1.0, 16)

    # --- ancre (1,4 s, frappe 0,7) : hisse l'ancre au-dessus de l'epaule et l'abat devant lui
    a = m.anim('ancre', 1.4, 'once')
    hisse = M(pose, {'torse': (14, 20, 0), 'tete': (-10, -14, 0), 'bras_d': (175, 0, 12), 'avant_bras_d': (-30, 0, 0), 'ancre': (-60, 0, 0),
                     'jambe_d': (14, 0, 0), 'jambe_g': (-10, 0, 0), 'machoire': (-14, 0, 0), 'bras_g': (-10, 0, -20)})
    frappe = M(pose, {'torse': (-36, -10, 0), 'tete': (10, 6, 0), 'bras_d': (36, 0, 4), 'avant_bras_d': (-6, 0, 0), 'ancre': (20, 0, 0),
                      'machoire': (-30, 0, 0), 'jambe_d': (-22, 0, 0), 'jambe_g': (22, 0, 0), 'tibia_g': (-24, 0, 0), 'basque': (-10, 0, 0),
                      'bras_g': (30, 0, -30)})
    P(a, [(0, pose), (0.5, hisse), (0.6, M(hisse, {'torse': (4, 0, 0)}), L), (0.7, frappe, L), (0.8, M(frappe, {'torse': (4, 0, 0)}), L),
          (1.05, frappe), (1.4, pose)], bones=ALL)
    P(a, [(0, {}), (0.5, {'bassin': (0, 2, 0)}), (0.7, {'bassin': (0, -7, -3)}, L), (1.05, {'bassin': (0, -7, -3)}), (1.4, {})], 'position',
      bones=['bassin'])

    # --- chaine (1,8 s, frappe 0,8) : bras tendu, il pivote d'un tour et demi ; l'ancre fauche tout autour au bout de la chaine
    a = m.anim('chaine', 1.8, 'once')
    tend = M(pose, {'bras_d': (0, 0, 88), 'avant_bras_d': (0, 0, 0), 'ancre': (0, 0, 70), 'torse': (-6, 30, 0), 'tete': (0, -20, 0),
                    'bras_g': (20, 0, -40), 'jambe_d': (-10, 0, 10), 'jambe_g': (10, 0, -10)})
    frames = [(0, pose), (0.4, M(tend, {'torse': (-6, 60, 0)}))]
    for k in range(1, 6):
        frames.append((0.4 + 0.18 * k, M(tend, {'torse': (-6, 60 - 108 * k, 0), 'ancre': (0, 0, 20)}), L))
    frames += [(1.5, M(pose, {'torse': (-6, -480, 0)})), (1.8, M(pose, {'torse': (0, -480, 0)}))]
    P(a, frames, bones=ALL)
    P(a, [(0, {}), (0.4, {'ancre': (0, 0, 0)}), (0.6, {'ancre': (0, -30, 0)}), (1.3, {'ancre': (0, -30, 0)}), (1.5, {})], 'position', bones=['ancre'])

    # --- harpon (1,6 s, frappe 0,6) : arme le bras, lance l'ancre devant lui (elle part au bout de sa chaine), tire la chaine
    a = m.anim('harpon', 1.6, 'once')
    arme = M(pose, {'torse': (6, 34, 0), 'tete': (-6, -24, 0), 'bras_d': (-60, 0, 20), 'avant_bras_d': (30, 0, 0), 'ancre': (-30, 0, 0),
                    'jambe_d': (16, 0, 0), 'jambe_g': (-16, 0, 0), 'bras_g': (40, 0, -20)})
    lance = M(pose, {'torse': (-26, -24, 0), 'tete': (10, 16, 0), 'bras_d': (110, 0, 6), 'avant_bras_d': (-10, 0, 0), 'machoire': (-24, 0, 0),
                     'jambe_d': (-24, 0, 0), 'jambe_g': (20, 0, 0), 'tibia_g': (-20, 0, 0), 'bras_g': (-20, 0, -30)})
    tire = M(pose, {'torse': (10, 10, 0), 'tete': (-4, -6, 0), 'bras_d': (40, 0, 10), 'avant_bras_d': (60, 0, 0), 'jambe_d': (20, 0, 0),
                    'jambe_g': (-14, 0, 0)})
    P(a, [(0, pose), (0.45, arme), (0.6, lance, L), (0.9, lance), (1.1, tire), (1.3, M(tire, {'avant_bras_d': (20, 0, 0)})), (1.6, pose)],
      bones=ALL)
    P(a, [(0, {'ancre': SC(1)}), (0.58, {'ancre': SC(1)}, L), (0.6, {'ancre': SC(0.001)}, L), (1.4, {'ancre': SC(0.001)}, L),
          (1.45, {'ancre': SC(1)}, L), (1.6, {'ancre': SC(1)})], 'scale', bones=['ancre'])

    # --- bordee (2 s, frappe 1,0) : brandit la lanterne au-dessus de sa tete, hurle l'ordre, pointe le crochet vers la cible
    a = m.anim('bordee', 2.0, 'once')
    brandit = M(pose, {'torse': (12, 0, 0), 'tete': (-26, 0, 0), 'machoire': (-36, 0, 0), 'barbe': (20, 0, 0), 'bras_g': (172, 0, -6),
                       'avant_bras_g': (-10, 0, 0), 'lanterne': (-170, 0, 0), 'bras_d': (20, 0, 30)})
    pointe = M(pose, {'torse': (-14, -14, 0), 'tete': (2, 10, 0), 'machoire': (-26, 0, 0), 'bras_g': (92, 0, 0), 'avant_bras_g': (-6, 0, 0),
                      'lanterne': (-90, 0, 0), 'bras_d': (10, 0, 24), 'jambe_g': (-20, 0, 0), 'jambe_d': (16, 0, 0)})
    P(a, [(0, pose), (0.55, brandit), (0.8, M(brandit, {'bras_g': (6, 0, 0), 'lanterne': (12, 0, 0)})), (1.0, pointe, L),
          (1.1, M(pointe, {'torse': (-4, 0, 0)}), L), (1.7, pointe), (2.0, pose)], bones=ALL)
    lamp(a, [(0, {'lanterne': SC(1)}), (0.7, {'lanterne': SC(1.2)}), (1.0, {'lanterne': SC(1.3)}, L), (1.3, {'lanterne': SC(1.2)}),
             (2.0, {'lanterne': SC(1)})])

    # --- lame (1,6 s, frappe 0,8) : leve l'ancre a deux mains (crochet passe dans l'anneau) et l'enfonce dans le pont
    a = m.anim('lame', 1.6, 'once')
    leve = M(pose, {'torse': (16, 0, 0), 'tete': (-14, 0, 0), 'bras_d': (170, 0, -14), 'avant_bras_d': (-20, 0, 0), 'ancre': (-50, 0, 0),
                    'bras_g': (165, 0, 16), 'avant_bras_g': (-30, 0, 0), 'lanterne': (-160, 0, 0), 'machoire': (-20, 0, 0)})
    plonge = M(pose, {'torse': (-44, 0, 0), 'tete': (18, 0, 0), 'bras_d': (60, 0, -10), 'avant_bras_d': (-10, 0, 0), 'ancre': (24, 0, 0),
                      'bras_g': (60, 0, 12), 'avant_bras_g': (-10, 0, 0), 'lanterne': (-60, 0, 0), 'machoire': (-34, 0, 0),
                      'jambe_d': (-30, 0, 6), 'jambe_g': (-30, 0, -6), 'tibia_d': (34, 0, 0), 'tibia_g': (34, 0, 0), 'pied_d': (-4, 0, 0),
                      'pied_g': (-4, 0, 0), 'basque': (-20, 0, 0)})
    P(a, [(0, pose), (0.55, leve), (0.68, M(leve, {'torse': (4, 0, 0)}), L), (0.8, plonge, L), (0.9, M(plonge, {'torse': (4, 0, 0)}), L),
          (1.25, plonge), (1.6, pose)], bones=ALL)
    P(a, [(0, {}), (0.55, {'bassin': (0, 3, 0)}), (0.8, {'bassin': (0, -12, -3)}, L), (1.25, {'bassin': (0, -12, -3)}), (1.6, {})],
      'position', bones=['bassin'])

    # --- brume (1,2 s, frappe 0,5) : s'accroupit, se drape dans son manteau et se dissout dans la brume
    a = m.anim('brume', 1.2, 'once')
    drape = M(pose, {'torse': (-30, 0, 0), 'tete': (20, 0, 0), 'bras_g': (60, 0, 50), 'avant_bras_g': (70, 0, 0), 'bras_d': (30, 0, -10),
                     'jambe_d': (-30, 0, 0), 'jambe_g': (-30, 0, 0), 'tibia_d': (40, 0, 0), 'tibia_g': (40, 0, 0), 'basque': (20, 0, 0)})
    P(a, [(0, pose), (0.4, drape), (0.5, drape), (1.2, drape)], bones=ALL)
    P(a, [(0, {}), (0.4, {'bassin': (0, -10, 0)}), (1.2, {'bassin': (0, -10, 0)})], 'position', bones=['bassin'])
    P(a, [(0, {'bassin': SC(1)}), (0.42, {'bassin': SC(1)}), (0.55, {'bassin': SC(0.001)}, L), (1.2, {'bassin': SC(0.001)})], 'scale',
      bones=['bassin'])

    # --- crochet (1 s, frappe 0,45) : reparait accroupi, se detend et fend l'air d'un revers de crochet
    a = m.anim('crochet', 1.0, 'once')
    replie = M(drape, {'bras_g': (40, 0, 80), 'avant_bras_g': (60, 0, 0)})
    fend = M(pose, {'torse': (-20, 50, 0), 'tete': (6, -30, 0), 'bras_g': (80, 0, -70), 'avant_bras_g': (-10, 0, 0), 'lanterne': (-80, 0, 0),
                    'machoire': (-30, 0, 0), 'jambe_g': (-24, 0, 0), 'jambe_d': (20, 0, 0), 'bras_d': (0, 0, 30)})
    P(a, [(0, replie), (0.3, M(replie, {'torse': (10, -20, 0)})), (0.45, fend, L), (0.55, M(fend, {'torse': (0, 10, 0)}), L), (0.75, fend),
          (1.0, pose)], bones=ALL)
    P(a, [(0, {'bassin': (0, -10, 0)}), (0.3, {'bassin': (0, -6, 0)}), (0.45, {'bassin': (0, -2, -6)}, L), (1.0, {})], 'position', bones=['bassin'])
    P(a, [(0, {'bassin': SC(0.4)}), (0.15, {'bassin': SC(1.0)}), (1.0, {'bassin': SC(1)})], 'scale', bones=['bassin'])

    # --- cloche (2,4 s, frappe 1,2) : plante l'ancre, leve la lanterne, appelle les noyes ; trois sonneries
    a = m.anim('cloche', 2.4, 'once')
    plante = M(pose, {'torse': (8, 0, 0), 'tete': (-30, 0, 0), 'machoire': (-40, 0, 0), 'barbe': (24, 0, 0), 'bras_g': (176, 0, -4),
                      'avant_bras_g': (-6, 0, 0), 'lanterne': (-176, 0, 0), 'bras_d': (16, 0, 16), 'ancre': (-20, 0, 0),
                      'jambe_d': (0, 0, 10), 'jambe_g': (0, 0, -10)})
    vib = [(0.6 + 0.12 * k, M(plante, {'lanterne': (-176 + (10 if k % 2 else -10), 0, 6 if k % 2 else -6), 'tete': (0, 4 if k % 2 else -4, 0)}), L)
           for k in range(12)]
    P(a, [(0, pose), (0.5, plante)] + vib + [(2.1, plante), (2.4, pose)], bones=ALL)
    beats = []
    for t in (1.2, 1.55, 1.9):
        beats += [(t - 0.1, {'lanterne': SC(1.3)}), (t, {'lanterne': SC(1.3)}, L), (t + 0.15, {'lanterne': SC(1.3)})]
    lamp(a, [(0, {'lanterne': SC(1)}), (0.8, {'lanterne': SC(1.3)})] + beats + [(2.4, {'lanterne': SC(1)})])
    weed(a, 0.6, 18)

    # --- degats (0,5 s) : encaisse, recule d'un pas, la tete part en arriere
    a = m.anim('degats', 0.5, 'once')
    choc = M(pose, {'torse': (14, 8, 0), 'tete': (-20, -10, 6), 'machoire': (-20, 0, 0), 'bras_g': (20, 0, -6), 'lanterne': (14, 0, 0),
                    'jambe_d': (10, 0, 0), 'basque': (-10, 0, 0)})
    P(a, [(0, pose), (0.08, choc, L), (0.25, M(choc, {'torse': (-6, -6, 0)})), (0.5, pose)], bones=ALL)

    # --- mort (3,4 s, figee) : chancelle, tombe a genoux, la lanterne s'eteint, il sombre dans les flots
    a = m.anim('mort', 3.4, 'hold')
    chancelle = M(pose, {'torse': (10, 0, 10), 'tete': (-24, 10, 0), 'machoire': (-34, 0, 0), 'bras_g': (40, 0, -40), 'bras_d': (-10, 0, 30)})
    genoux = M(pose, {'torse': (-20, 0, -6), 'tete': (20, -10, 0), 'machoire': (-20, 0, 0), 'bras_d': (-10, 0, 14), 'ancre': (30, 0, 0),
                      'bras_g': (10, 0, -16), 'lanterne': (20, 0, 0), 'jambe_d': (-80, 0, 0), 'tibia_d': (100, 0, 0), 'pied_d': (-20, 0, 0),
                      'jambe_g': (-80, 0, 0), 'tibia_g': (100, 0, 0), 'pied_g': (-20, 0, 0), 'basque': (30, 0, 0)})
    P(a, [(0, pose), (0.5, chancelle), (0.8, M(chancelle, {'torse': (0, 0, -16)})), (1.4, genoux, L), (1.55, M(genoux, {'torse': (6, 0, 0)})),
          (2.0, genoux), (3.4, M(genoux, {'torse': (-20, 0, 0), 'tete': (20, 0, 0)}))], bones=ALL)
    P(a, [(0, {}), (1.4, {'bassin': (0, -28, 0)}, L), (2.0, {'bassin': (0, -28, 0)}), (3.4, {'bassin': (0, -150, 0)})], 'position',
      bones=['bassin'])
    lamp(a, [(0, {'lanterne': SC(1)}), (0.5, {'lanterne': SC(1.4)}), (1.4, {'lanterne': SC(0.8)}), (2.4, {'lanterne': SC(0.3)}),
             (3.4, {'lanterne': SC(0.2)})])
