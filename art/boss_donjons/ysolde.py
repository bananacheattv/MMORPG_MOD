# -*- coding: utf-8 -*-
"""Ysolde, la Comtesse des Soupirs : boss du Manoir des Soupirs. Au Theatre des Ombres, la maitresse de maison donne encore
son dernier bal : une grande comtesse spectrale qui flotte dans une robe a paniers de soie lie-de-vin brochee d'argent ; le
bas de la robe se defait en brume bleu-vert, une longue traine glisse derriere elle. Corset lace d'argent, medaillon ou brule
son ame, grand col de dentelle en eventail ; visage blafard sous un loup de velours noir ou luisent deux yeux spectraux ;
haute perruque poudree, ruban d'or et trois plumes noires. Gants d'opera noirs ; un eventail de dentelle dans la main droite,
un candelabre a trois flammes fantomes dans la gauche.

Attaques : eventail (un coup d'eventail en arc devant elle), valse (tournoie et traverse la salle en laissant une brume
glacee), lustres (leve le candelabre : les lustres du theatre tombent sur ses invites), danseurs (fait la reverence : des
couples de danseurs fantomes s'envolent et poursuivent les joueurs), soupir (un long soupir : onde a sauter), rideau (le
rideau tombe : des rangees de rideaux d'ombre s'abattent une a une), bal (au changement de phase : invulnerable, elle valse
parmi ses doubles spectraux, identiques ; seule la vraie soupire : il faut la trouver et la frapper ; tourne = sa valse)."""
import entity_kit as ek
from entity_kit import stamp
from style import (C_YSO, GLOW_YSO, SOIE, SOIE_NUE, SOIE_VOLANTS, SOIE_BRUME, CORSET, DENTELLE, DENTELLE_NUE, ARGENT, SPECTRE, PEAU_S,
                   PERRUQUE, PLUME, VELOURS, OR, CIRE)

KEY = 'ysolde'
TITLE = 'Ysolde, la Comtesse des Soupirs'
CLS = 'Ysolde'
ENTITY_CLASS = 'YsoldeEntity'
VISIBLE_BOX = (2.2, 4.6, 0)
VIEW_SCALE = 2.4
SHEET_SCALE = 1.4
GIF_SCALE = 1.5
NOMS = ('Ysolde, la Comtesse des Soupirs', 'Ysolde, the Countess of Sighs')
SONS = {
    'eveil': (1, 'Une valse fantôme s’élève', 'A ghostly waltz rises'),
    'cri': (2, 'Ysolde gémit', 'Ysolde moans'),
    'rugissement': (2, 'Ysolde hurle', 'Ysolde shrieks'),
    'rire': (2, 'Ysolde rit', 'Ysolde laughs'),
    'eventail': (1, 'L’éventail claque', 'The fan snaps'),
    'valse': (1, 'Ysolde tournoie', 'Ysolde whirls'),
    'lustres': (1, 'Les lustres tremblent', 'The chandeliers shake'),
    'lustre': (3, 'Un lustre s’écrase', 'A chandelier crashes'),
    'danseurs': (1, 'Les danseurs fantômes s’envolent', 'The ghost dancers take flight'),
    'danseur': (3, 'Un danseur fantôme frappe', 'A ghost dancer strikes'),
    'soupir': (1, 'Un long soupir', 'A long sigh'),
    'rideau': (1, 'Le rideau tombe', 'The curtain falls'),
    'bal': (1, 'Le bal masqué commence', 'The masked ball begins'),
    'double': (2, 'Un double se déchire en hurlant', 'A double tears apart, shrieking'),
    'trouvee': (1, 'La vraie comtesse est démasquée', 'The real countess is unmasked'),
    'brume': (1, 'Les danseurs s’effacent dans la brume', 'The dancers fade into the mist'),
    'pas': (4, 'Une robe de soie frôle le parquet', 'A silk gown brushes the floor'),
    'mort': (1, 'Ysolde s’évanouit', 'Ysolde fades away'),
    'ambiance': (2, 'Une valse lointaine, des murmures', 'A distant waltz, whispers'),
}
FRAPPES = {'eveil': 3.0, 'eventail': 0.5, 'valse': 0.6, 'lustres': 0.7, 'danseurs': 0.8, 'soupir': 0.7, 'rideau': 0.8, 'bal': 1.2}

# loup de velours noir, yeux spectraux, bouche sombre
LOUP = stamp(['.KKKKKKKKKKK.', 'KkkKKkkkKKkkK', 'KkSsKkgkKsSkK', '.KKKk...kKKK.'], C_YSO, glow=GLOW_YSO, ay='t', dy=3)
BOUCHE = stamp(['.lLl.', 'lKKKl', '.lll.'], C_YSO, ay='b', dy=1)
CAMEE = stamp(['.g.', 'gwg', '.g.'], C_YSO, ay='c')

VOILES = [f'voile_{k}' for k in range(10)]
PLUMES = [f'plume_{k}' for k in range(3)]
FLAMMES = [f'flamme_{k}' for k in range(3)]
LAMES = [f'lame_{k}' for k in range(7)]
LAME_ANG = [(k - 3) * 22 for k in range(7)]
BRAS_D = ['bras_d', 'avant_bras_d', 'main_d', 'eventail']
BRAS_G = ['bras_g', 'avant_bras_g', 'main_g', 'candelabre']
HAUT = ['torse', 'cou', 'tete', 'menton', 'coiffure', 'col']


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    ju = m.bone('jupe', (0, 40, 0), 'racine')
    # robe a paniers : trois etages qui s'evasent (larges sur les cotes), coins coupes par des plaques a 45 degres,
    # volants de soie a chaque etage, tablier de dentelle devant ; le bas se defait en brume spectrale
    tiers = ((33, 8, 24, 18, SOIE), (26, 7, 30, 22, SOIE), (19, 7, 35, 26, SOIE), (12, 7, 40, 29, SOIE), (3, 9, 44, 32, SOIE_BRUME))
    for k, (y, h, w, d, mat) in enumerate(tiers):
        m.cube(ju, f'jupe_{k}', (-w / 2, y, -(d - 6) / 2), (w, h, d - 6), mat)
        m.cube(ju, f'jupe_{k}_b', (-(w - 6) / 2, y, -d / 2), (w - 6, h, d), mat)
    for k, (y, w, d) in enumerate(((25, 32, 24), (11, 42, 31))):
        m.cube(ju, f'volant_{k}', (-w / 2, y, -(d - 6) / 2), (w, 3, d - 6), SOIE_VOLANTS)
        m.cube(ju, f'volant_{k}_b', (-(w - 6) / 2, y, -d / 2), (w - 6, 3, d), SOIE_VOLANTS)
    m.cube(ju, 'jupe_dedans', (-18, 2, -12), (36, 2, 24), SPECTRE)
    m.cube(ju, 'tablier', (-5, 10, -15), (10, 30, 1), DENTELLE, rot=(-18, 0, 0), origin=(0, 40, -9))
    for k, y in enumerate((30, 22, 15)):
        m.cube(ju, f'noeud_{k}', (-3, y, -16), (6, 3, 1), VELOURS, share='noeud', rot=(-18, 0, 0), origin=(0, 40, -9))
    # voiles de brume qui pendent sous l'ourlet (balancent), longue traine qui glisse derriere
    for k in range(10):
        a = k * 36 + (10 if k % 2 else 0)
        vb = m.bone(f'voile_{k}', (0, 4, 0), ju, rot=(0, a, 0))
        ln = 9 if k % 2 else 12
        m.cube(vb, f'voile_{k}_c', (-4, 4 - ln, -18), (8, ln, 1), SPECTRE, rot=(12, 0, 0), origin=(0, 4, -17), share=f'voile_{ln}',
               deco={'sides': [ek.tatter(3, seed=0.9 * k)]})
    tr = m.bone('traine', (0, 8, 14), ju)
    m.cube(tr, 'traine_c', (-11, 4, 14), (22, 3, 22), SOIE_BRUME, rot=(-12, 0, 0), origin=(0, 8, 14))
    m.cube(tr, 'traine_volant', (-12, 1, 34), (24, 3, 3), SOIE_VOLANTS, rot=(-12, 0, 0), origin=(0, 8, 14))
    # buste : corset lace, gorge de soie, medaillon de l'ame, rubans
    to = m.bone('torse', (0, 41, 0), ju)
    m.cube(to, 'taille', (-8, 40, -6), (16, 8, 12), CORSET)
    m.cube(to, 'corset', (-9, 47, -6.5), (18, 9, 13), CORSET)
    m.cube(to, 'buste', (-10, 55, -7), (20, 5, 14), SOIE)
    m.cube(to, 'gorge', (-7, 59, -5), (14, 3, 9), PEAU_S)
    m.cube(to, 'decollete', (-10.5, 58, -7.5), (21, 2, 15), DENTELLE_NUE)
    me = m.bone('medaillon', (0, 56, -7.5), to)
    m.cube(me, 'medaillon_c', (-2, 52, -8.5), (4, 5, 1), SPECTRE)
    m.cube(me, 'medaillon_cadre', (-2.5, 51.5, -8), (5, 6, 1), ARGENT, inflate=0.05)
    m.cube(to, 'dos', (-9, 46, 5), (18, 12, 3), SOIE_NUE)
    for k, y in enumerate((45, 49, 53)):
        m.cube(to, f'ruban_{k}', (-2, y, 6.5), (4, 2, 1), VELOURS, share='ruban')
    # col Medicis : cinq lames de dentelle en eventail derriere la tete
    cb = m.bone('col', (0, 60, 3), to)
    for k in range(5):
        a = (k - 2) * 24
        m.cube(cb, f'col_{k}', (-4, 60, 3), (8, 22, 1), DENTELLE, rot=(-16, 0, a), origin=(0, 60, 3.5), share='col',
               deco={'sides': [ek.tatter(2, seed=0.4 + k)]})
    m.cube(cb, 'col_bord', (-11, 59, 2), (22, 3, 3), ARGENT)
    # cou, ras-de-cou de velours au camee, visage sous le loup, menton (la bouche s'ouvre pour soupirer)
    cou = m.bone('cou', (0, 61, -1), to)
    m.cube(cou, 'cou_c', (-3, 61, -4), (6, 6, 6), PEAU_S)
    m.cube(cou, 'ras_de_cou', (-3.5, 62, -4.5), (7, 2, 7), VELOURS, deco={'north': [CAMEE]})
    te = m.bone('tete', (0, 66, -1), cou)
    m.cube(te, 'visage', (-6, 68, -7), (12, 11, 11), PEAU_S, deco={'north': [LOUP]})
    m.cube(te, 'loup_bord', (-7, 74, -7.5), (14, 1, 1), OR)
    mn = m.bone('menton', (0, 69, -2), te)
    m.cube(mn, 'menton_c', (-4.5, 65.5, -6.5), (9, 3, 8), PEAU_S, deco={'north': [BOUCHE]})
    # haute perruque poudree : chignon a trois etages, rouleaux de boucles, ruban d'or, trois plumes noires
    co = m.bone('coiffure', (0, 79, -1), te)
    m.cube(co, 'perruque', (-8, 77, -6), (16, 9, 11), PERRUQUE)
    m.cube(co, 'perruque_b', (-6, 77, -8), (12, 9, 15), PERRUQUE)
    m.cube(co, 'perruque_haut', (-6, 86, -4.5), (12, 9, 9), PERRUQUE)
    m.cube(co, 'perruque_haut_b', (-4.5, 86, -6), (9, 9, 12), PERRUQUE)
    m.cube(co, 'chignon', (-4, 95, -4), (8, 5, 8), PERRUQUE)
    m.cube(co, 'ruban_or', (-6.5, 89, -6.5), (13, 2, 13), OR)
    for s, sx in (('d', 1), ('g', -1)):
        for k, y in enumerate((77, 82)):
            m.cube(co, f'boucle_{s}_{k}', (8 * sx - 2, y, -5), (4, 4, 10), PERRUQUE, share='boucle', mirror=sx < 0)
    for k in range(3):
        pl = m.bone(f'plume_{k}', ((k - 1) * 3, 96, 2), co, rot=(-14, 0, (1 - k) * 18))
        m.cube(pl, f'plume_{k}_c', ((k - 1) * 3 - 1.5, 96, 1.5), (3, 18 if k == 1 else 14, 1), PLUME, share=f'plume_{18 if k == 1 else 14}')
    # bras : epaules bouffantes, manches de soie, manchettes de dentelle, longs gants d'opera noirs
    for s, sx in (('d', 1), ('g', -1)):
        x = 12 * sx
        b = m.bone(f'bras_{s}', (x, 57, 0), to, rot=(0, 0, 8 * sx))
        m.cube(b, f'epaule_{s}', (x - 5, 50, -5), (10, 9, 10), SOIE_VOLANTS, share='epaule', mirror=sx < 0)
        m.cube(b, f'manche_{s}', (x - 3, 41, -3), (6, 10, 6), SOIE, share='manche', mirror=sx < 0)
        m.cube(b, f'manchette_{s}', (x - 4.5, 38, -4.5), (9, 4, 9), DENTELLE, share='manchette', mirror=sx < 0,
               deco={'sides': [ek.tatter(2, seed=1.1 + sx)]})
        ab = m.bone(f'avant_bras_{s}', (x, 41, 0), b, rot=(0, 0, -4 * sx))
        m.cube(ab, f'gant_{s}', (x - 2, 27, -2), (4, 14, 4), VELOURS, share='gant')
        mb = m.bone(f'main_{s}', (x, 27, 0), ab)
        m.cube(mb, f'main_{s}_c', (x - 2, 21, -2.5), (4, 6, 5), VELOURS, share='main')
        m.cube(mb, f'doigts_{s}', (x - 1.5, 17, -2.5), (3, 4, 5), VELOURS, share='doigts', rot=(-10, 0, 0), origin=(x, 21, 0))
        m.cube(mb, f'bague_{s}', (x - 2.5, 20, -3), (5, 1, 6), ARGENT, share='bague')
    # eventail (main droite) : sept lames de dentelle et de soie, ouvert vers le bas
    ev = m.bone('eventail', (12, 20, -1), 'main_d')
    m.cube(ev, 'eventail_rivet', (11, 18, -2), (2, 2, 2), ARGENT)
    for k, a in enumerate(LAME_ANG):
        lm = m.bone(f'lame_{k}', (12, 19, -1), ev, rot=(0, 0, a))
        m.cube(lm, f'lame_{k}_c', (10.5, 4, -1), (3, 15, 1), DENTELLE if k % 2 else SOIE_VOLANTS, share=f'lame_{k % 2}')
    # candelabre (main gauche) : tige d'argent tendue vers l'avant (dressee quand l'avant-bras se leve), trois bras,
    # trois cierges aux flammes fantomes
    ca = m.bone('candelabre', (-12, 20, -2), 'main_g')
    m.cube(ca, 'tige', (-13, 19, -16), (2, 2, 14), ARGENT)
    m.cube(ca, 'noeud_tige', (-14, 18, -10), (4, 4, 3), ARGENT)
    m.cube(ca, 'traverse', (-20, 19, -17), (16, 2, 2), ARGENT)
    for k, x in enumerate((-19, -12, -5)):
        dz = -1 if k == 1 else 0
        m.cube(ca, f'bobeche_{k}', (x - 2, 18, -20 + dz), (4, 4, 2), ARGENT, share='bobeche')
        m.cube(ca, f'cierge_{k}', (x - 1, 19, -26 + dz), (2, 2, 6), CIRE, share='cierge')
        fl = m.bone(f'flamme_{k}', (x, 20, -26 + dz), ca)
        m.cube(fl, f'flamme_{k}_c', (x - 1, 19, -29 + dz), (2, 2, 3), SPECTRE, share='flamme')
    return m


COLORS = {'racine': 0, 'jupe': 0, 'torse': 1, 'tete': 2, 'coiffure': 3, 'col': 5, 'bras_d': 4, 'bras_g': 4, 'eventail': 3, 'candelabre': 3}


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
    ALL = HAUT + BRAS_D + BRAS_G
    ferme = {k: (0, 0, -a) for k, a in zip(LAMES, LAME_ANG)}          # eventail ferme (lames ramenees)
    ouvert = {k: (0, 0, 0) for k in LAMES}
    # garde : port de tete altier, eventail ouvert contre la poitrine, candelabre leve devant elle
    pose = {'torse': (2, 0, 0), 'tete': (6, 0, 0), 'bras_d': (34, 0, -14), 'avant_bras_d': (70, 0, 0), 'main_d': (-10, 0, 0),
            'eventail': (0, 0, 0), 'bras_g': (16, 0, -8), 'avant_bras_g': (78, 0, 0), 'main_g': (4, 0, 0), 'candelabre': (0, 0, 0)}

    def veils(a, dur, amp=8):
        ek.sway(a, VOILES, dur, amp, axis=0, phase_step=0.17)

    def feathers(a, dur, amp=6):
        ek.sway(a, PLUMES, dur, amp, axis=2, phase_step=0.3)

    def flames(a, dur):
        for k, f in enumerate(FLAMMES):
            t0 = (k * 0.41) % 1.0
            ek.cycle(a, f, 'scale', [0, dur * 0.25, dur * 0.5, dur * 0.75, dur],
                     [SC(1.0 + 0.25 * math.sin(6.28 * (t0 + j / 4))) for j in range(5)])

    def fan(a, frames):
        P(a, frames, bones=LAMES)

    def train(a, dur, amp=5):
        ek.sway(a, ['traine'], dur, amp, axis=0, phase_step=0.0)

    # --- repos (4 s) : flotte en se balancant, s'evente lentement, la tete s'incline, le medaillon palpite
    a = m.anim('repos', 4.0, 'loop')
    P(a, [(0, pose), (1.0, M(pose, {'torse': (2, 6, 2), 'tete': (8, -10, 4), 'main_d': (-24, 0, 0)})),
          (1.5, M(pose, {'torse': (2, 5, 2), 'tete': (8, -8, 4), 'main_d': (6, 0, 0)})),
          (2.0, M(pose, {'main_d': (-24, 0, 0), 'menton': (6, 0, 0)})), (2.5, M(pose, {'main_d': (4, 0, 0)})),
          (3.0, M(pose, {'torse': (2, -6, -2), 'tete': (4, 10, -4)})), (4.0, pose)], bones=ALL)
    P(a, [(0, {}), (2.0, {'jupe': (0, 2.5, 0)}), (4.0, {})], 'position', bones=['jupe'])
    P(a, [(0, {'medaillon': SC(1)}), (1.0, {'medaillon': SC(1.25)}), (2.0, {'medaillon': SC(1)}), (3.0, {'medaillon': SC(1.25)}),
          (4.0, {'medaillon': SC(1)})], 'scale', bones=['medaillon'])
    veils(a, 4.0, 7)
    feathers(a, 2.0, 5)
    flames(a, 1.0)
    train(a, 4.0, 3)

    # --- marche (2 s) : glisse comme on danse, penchee en avant, la traine flotte, les voiles fouettent
    a = m.anim('marche', 2.0, 'loop')
    fr, pr = [], []
    for i in range(9):
        ph = i / 8
        s, c = math.sin(2 * math.pi * ph), math.cos(2 * math.pi * ph)
        fr.append((2.0 * ph, M(pose, {'torse': (-6, 6 * s, 2 * s), 'tete': (8, -5 * s, 0), 'bras_d': (30 - 4 * s, 0, -14),
                                      'bras_g': (14 + 4 * s, 0, -8)}), 'catmullrom'))
        pr.append((2.0 * ph, {'jupe': (0, 2.0 * c, 0)}, 'catmullrom'))
    P(a, fr, bones=ALL)
    P(a, pr, 'position', bones=['jupe'])
    P(a, [(0, {k: (-16, 0, 0) for k in VOILES}), (2.0, {k: (-16, 0, 0) for k in VOILES})], bones=VOILES)
    P(a, [(0, {'traine': (10, 0, 0)}), (1.0, {'traine': (14, 0, 0)}), (2.0, {'traine': (10, 0, 0)})], bones=['traine'])
    flames(a, 0.8)

    # --- eveil (4,4 s, frappe 3,0) : une robe vide affaissee se gonfle, la comtesse se dresse, ouvre l'eventail d'un coup sec
    #     et leve le candelabre : les flammes s'allument
    a = m.anim('eveil', 4.4, 'once')
    affale = M(pose, {'torse': (-60, 0, 0), 'tete': (-30, 0, 0), 'bras_d': (-20, 0, 20), 'bras_g': (-20, 0, -20),
                      'avant_bras_d': (20, 0, 0), 'avant_bras_g': (20, 0, 0)})
    dresse = M(pose, {'torse': (8, 0, 0), 'tete': (16, 0, 0), 'bras_d': (60, 0, 40), 'bras_g': (60, 0, -40), 'avant_bras_d': (30, 0, 0),
                      'avant_bras_g': (90, 0, 0)})
    salue = M(dresse, {'torse': (12, 0, 0), 'tete': (20, 0, 0), 'menton': (14, 0, 0), 'bras_d': (110, 0, 60), 'avant_bras_d': (10, 0, 0),
                       'main_d': (-30, 0, 0), 'bras_g': (40, 0, -30), 'avant_bras_g': (100, 0, 0)})
    P(a, [(0, affale), (1.2, M(affale, {'torse': (-46, 0, 0)})), (2.2, dresse), (2.8, M(salue, {'main_d': (10, 0, 0)})), (3.0, salue, L),
          (3.6, salue), (4.4, pose)], bones=ALL)
    P(a, [(0, {'jupe': SC(0.3)}), (1.0, {'jupe': SC(0.55)}), (2.0, {'jupe': SC(1.06)}), (2.3, {'jupe': SC(1)})], 'scale', bones=['jupe'])
    P(a, [(0, {'jupe': (0, -24, 0)}), (1.0, {'jupe': (0, -18, 0)}), (2.2, {'jupe': (0, 4, 0)}), (2.6, {})], 'position', bones=['jupe'])
    fan(a, [(0, ferme), (2.8, ferme), (3.0, ouvert, L), (4.4, ouvert)])
    P(a, [(0, {k: SC(0.01) for k in FLAMMES}), (2.9, {k: SC(0.01) for k in FLAMMES}), (3.1, {k: SC(1.7) for k in FLAMMES}),
          (3.4, {k: SC(1) for k in FLAMMES})], 'scale', bones=FLAMMES)
    veils(a, 1.1, 12)

    # --- eventail (1,0 s, frappe 0,5) : arme l'eventail ferme derriere l'epaule, l'ouvre d'un coup en balayant devant elle
    a = m.anim('eventail', 1.0, 'once')
    arme = M(pose, {'torse': (0, 30, 0), 'tete': (6, -14, 0), 'bras_d': (60, 0, 70), 'avant_bras_d': (40, 0, 0), 'main_d': (-20, 0, 0)})
    coup = M(pose, {'torse': (-8, -34, 0), 'tete': (4, 18, 0), 'bras_d': (90, 0, -40), 'avant_bras_d': (0, 0, 0), 'main_d': (10, 0, 0)})
    P(a, [(0, pose), (0.38, arme), (0.5, coup, L), (0.75, coup), (1.0, pose)], bones=ALL)
    fan(a, [(0, ouvert), (0.25, ferme), (0.45, ferme), (0.5, ouvert, L), (1.0, ouvert)])
    veils(a, 0.5, 10)

    # --- valse (1,6 s, frappe 0,6) : se cambre, bras ouverts comme tenue par un cavalier invisible, et tournoie
    a = m.anim('valse', 1.6, 'once')
    tenue = M(pose, {'torse': (8, 0, -6), 'tete': (12, 14, -6), 'bras_d': (80, 0, 70), 'avant_bras_d': (10, 0, 0),
                     'bras_g': (70, 0, -60), 'avant_bras_g': (60, 0, 0)})
    P(a, [(0, pose), (0.45, tenue), (0.6, M(tenue, {'torse': (10, 0, -8)}), L), (1.3, tenue), (1.6, pose)], bones=ALL)
    P(a, [(0, {'jupe': (0, 0, 0)}), (0.5, {'jupe': (0, -20, 0)}), (0.6, {'jupe': (0, 0, 0)}, L), (0.9, {'jupe': (0, 180, 0)}, L),
          (1.2, {'jupe': (0, 360, 0)}, L), (1.6, {'jupe': (0, 360, 0)})], bones=['jupe'])
    P(a, [(0, {k: (0, 0, 0) for k in VOILES}), (0.6, {k: (-40, 0, 0) for k in VOILES}, L), (1.2, {k: (-44, 0, 0) for k in VOILES}),
          (1.6, {k: (0, 0, 0) for k in VOILES})], bones=VOILES)
    P(a, [(0, {'traine': (0, 0, 0)}), (0.6, {'traine': (30, 0, 0)}, L), (1.2, {'traine': (34, 0, 0)}), (1.6, {'traine': (0, 0, 0)})],
      bones=['traine'])

    # --- lustres (1,4 s, frappe 0,7) : leve le candelabre tres haut, les flammes grandissent, l'abaisse d'un coup
    a = m.anim('lustres', 1.4, 'once')
    leve = M(pose, {'torse': (14, 10, 0), 'tete': (28, 0, 0), 'menton': (10, 0, 0), 'bras_g': (160, 0, -10), 'avant_bras_g': (20, 0, 0),
                    'main_g': (-20, 0, 0)})
    abat = M(pose, {'torse': (-14, -6, 0), 'tete': (-4, 0, 0), 'bras_g': (60, 0, -20), 'avant_bras_g': (40, 0, 0)})
    P(a, [(0, pose), (0.55, leve), (0.7, abat, L), (1.0, abat), (1.4, pose)], bones=ALL)
    P(a, [(0, {k: SC(1) for k in FLAMMES}), (0.55, {k: SC(2.2) for k in FLAMMES}), (0.7, {k: SC(0.6) for k in FLAMMES}, L),
          (1.4, {k: SC(1) for k in FLAMMES})], 'scale', bones=FLAMMES)
    P(a, [(0, {}), (0.55, {'jupe': (0, 5, 0)}), (0.7, {'jupe': (0, -2, 0)}, L), (1.4, {})], 'position', bones=['jupe'])
    veils(a, 0.7, 10)

    # --- danseurs (1,6 s, frappe 0,8) : profonde reverence, puis ouvre grand les bras : les danseurs s'envolent
    a = m.anim('danseurs', 1.6, 'once')
    reverence = M(pose, {'torse': (-34, 0, 0), 'tete': (-20, 0, 0), 'bras_d': (-10, 0, 50), 'avant_bras_d': (20, 0, 0), 'bras_g': (-10, 0, -50),
                         'avant_bras_g': (60, 0, 0)})
    envol = M(pose, {'torse': (14, 0, 0), 'tete': (26, 0, 0), 'menton': (16, 0, 0), 'bras_d': (110, 0, 80), 'avant_bras_d': (0, 0, 0),
                     'bras_g': (110, 0, -80), 'avant_bras_g': (40, 0, 0)})
    P(a, [(0, pose), (0.55, reverence), (0.65, reverence), (0.8, envol, L), (1.3, envol), (1.6, pose)], bones=ALL)
    P(a, [(0, {}), (0.55, {'jupe': (0, -6, 0)}), (0.8, {'jupe': (0, 4, 0)}, L), (1.6, {})], 'position', bones=['jupe'])
    veils(a, 0.8, 12)

    # --- soupir (1,4 s, frappe 0,7) : porte la main a son coeur, renverse la tete, la bouche s'ouvre : un long soupir
    a = m.anim('soupir', 1.4, 'once')
    coeur = M(pose, {'torse': (-10, 0, 0), 'tete': (-10, 0, 0), 'bras_d': (40, 0, -30), 'avant_bras_d': (100, 0, 0), 'main_d': (20, 0, 0)})
    soupire = M(pose, {'torse': (16, 0, 0), 'tete': (34, 0, 0), 'menton': (30, 0, 0), 'bras_d': (60, 0, 50), 'avant_bras_d': (10, 0, 0),
                       'bras_g': (40, 0, -40)})
    P(a, [(0, pose), (0.5, coeur), (0.7, soupire, L)] + [(0.7 + 0.08 * k, M(soupire, {'tete': (34, 0, 3 if k % 2 else -3)}), L)
                                                       for k in range(1, 6)] + [(1.1, soupire), (1.4, pose)], bones=ALL)
    P(a, [(0, {'medaillon': SC(1)}), (0.7, {'medaillon': SC(1.8)}, L), (1.4, {'medaillon': SC(1)})], 'scale', bones=['medaillon'])
    veils(a, 0.4, 14)

    # --- rideau (1,6 s, frappe 0,8) : leve les deux bras comme on ouvre un rideau de scene, puis les abat
    a = m.anim('rideau', 1.6, 'once')
    ouvre = M(pose, {'torse': (10, 0, 0), 'tete': (18, 0, 0), 'bras_d': (150, 0, 30), 'avant_bras_d': (10, 0, 0), 'bras_g': (150, 0, -30),
                     'avant_bras_g': (30, 0, 0)})
    tombe = M(pose, {'torse': (-20, 0, 0), 'tete': (-8, 0, 0), 'menton': (12, 0, 0), 'bras_d': (30, 0, 40), 'avant_bras_d': (10, 0, 0),
                     'bras_g': (30, 0, -40), 'avant_bras_g': (40, 0, 0)})
    P(a, [(0, pose), (0.6, ouvre), (0.8, tombe, L), (1.2, tombe), (1.6, pose)], bones=ALL)
    fan(a, [(0, ouvert), (0.6, ferme), (0.8, ouvert, L), (1.6, ouvert)])
    veils(a, 0.8, 10)

    # --- bal (2,4 s, frappe 1,2) : tourne sur elle-meme, eventail devant le visage, et s'efface dans un rire
    a = m.anim('bal', 2.4, 'once')
    cache = M(pose, {'torse': (6, 0, 0), 'tete': (10, 0, 0), 'bras_d': (80, 0, -30), 'avant_bras_d': (70, 0, 0), 'main_d': (-30, 0, 0),
                     'bras_g': (80, 0, -50), 'avant_bras_g': (60, 0, 0)})
    rit = M(cache, {'tete': (30, 0, 0), 'menton': (24, 0, 0), 'torse': (14, 0, 0), 'bras_d': (130, 0, 60), 'avant_bras_d': (10, 0, 0)})
    P(a, [(0, pose), (0.6, cache), (1.1, cache), (1.2, rit, L)] + [(1.2 + 0.1 * k, M(rit, {'torse': (14 + (3 if k % 2 else -3), 0, 0)}), L)
                                                             for k in range(1, 7)] + [(2.0, rit), (2.4, rit)], bones=ALL)
    P(a, [(0, {'jupe': (0, 0, 0)}), (0.6, {'jupe': (0, 180, 0)}), (1.2, {'jupe': (0, 360, 0)}, L), (2.4, {'jupe': (0, 360, 0)})], bones=['jupe'])
    P(a, [(0, {}), (1.2, {'jupe': (0, 6, 0)}), (2.4, {'jupe': (0, 8, 0)})], 'position', bones=['jupe'])
    veils(a, 0.6, 14)

    # --- tourne (2,4 s, boucle) : la valse du bal des spectres ; tenue par un cavalier invisible, elle tournoie sans fin, la
    #     robe et les voiles s'envolent (les doubles dansent la meme)
    a = m.anim('tourne', 2.4, 'once')
    tenue = M(pose, {'torse': (8, 0, -6), 'tete': (12, 14, -6), 'bras_d': (80, 0, 70), 'avant_bras_d': (10, 0, 0),
                     'bras_g': (70, 0, -60), 'avant_bras_g': (60, 0, 0)})
    fr = []
    for i in range(7):
        ph = i / 6
        s = math.sin(2 * math.pi * ph)
        fr.append((2.4 * ph, M(tenue, {'torse': (8 + 3 * s, 0, -6 - 3 * s), 'tete': (12, 14 + 6 * s, -6)}), 'catmullrom'))
    P(a, fr, bones=ALL)
    P(a, [(0, {'jupe': (0, 0, 0)}, L), (0.8, {'jupe': (0, 120, 0)}, L), (1.6, {'jupe': (0, 240, 0)}, L), (2.4, {'jupe': (0, 360, 0)}, L)],
      bones=['jupe'])
    P(a, [(0, {}), (0.6, {'jupe': (0, 2.5, 0)}), (1.2, {}), (1.8, {'jupe': (0, 2.5, 0)}), (2.4, {})], 'position', bones=['jupe'])
    P(a, [(0, {k: (-36, 0, 0) for k in VOILES}), (1.2, {k: (-42, 0, 0) for k in VOILES}), (2.4, {k: (-36, 0, 0) for k in VOILES})],
      bones=VOILES)
    P(a, [(0, {'traine': (28, 0, 0)}), (1.2, {'traine': (34, 0, 0)}), (2.4, {'traine': (28, 0, 0)})], bones=['traine'])
    flames(a, 0.8)

    # --- degats (0,5 s) : sursaute, la tete part de cote, l'eventail se referme a moitie
    a = m.anim('degats', 0.5, 'once')
    choc = M(pose, {'torse': (14, 10, 0), 'tete': (20, -16, 8), 'menton': (16, 0, 0), 'bras_d': (20, 0, 30), 'bras_g': (30, 0, -30)})
    P(a, [(0, pose), (0.08, choc, L), (0.25, M(choc, {'torse': (-4, -6, 0)})), (0.5, pose)], bones=ALL)
    fan(a, [(0, ouvert), (0.08, {k: (0, 0, -a * 0.5) for k, a in zip(LAMES, LAME_ANG)}, L), (0.5, ouvert)])

    # --- mort (3,6 s, figee) : porte la main au medaillon qui se brise, se cambre, s'effondre : la robe retombe vide
    a = m.anim('mort', 3.6, 'hold')
    brise = M(pose, {'torse': (18, 0, 0), 'tete': (36, 0, 0), 'menton': (30, 0, 0), 'bras_d': (40, 0, -30), 'avant_bras_d': (100, 0, 0),
                     'bras_g': (90, 0, -70), 'avant_bras_g': (10, 0, 0)})
    tombe = M(pose, {'torse': (-64, 0, 10), 'tete': (-30, -20, 0), 'menton': (20, 0, 0), 'bras_d': (-30, 0, 40), 'bras_g': (-30, 0, -40),
                     'avant_bras_d': (30, 0, 0), 'avant_bras_g': (30, 0, 0)})
    P(a, [(0, pose), (0.6, brise), (1.2, M(brise, {'tete': (30, 0, 0)})), (2.0, tombe, L), (2.15, M(tombe, {'torse': (-58, 0, 10)})), (3.6, tombe)],
      bones=ALL)
    P(a, [(0, {}), (1.2, {'jupe': (0, 4, 0)}), (2.0, {'jupe': (0, -16, 0)}, L), (3.6, {'jupe': (0, -22, 0)})], 'position', bones=['jupe'])
    P(a, [(0, {'jupe': SC(1)}), (2.0, {'jupe': SC(0.9)}), (3.6, {'jupe': SC(0.55)})], 'scale', bones=['jupe'])
    P(a, [(0, {'medaillon': SC(1)}), (1.0, {'medaillon': SC(2.0)}), (1.2, {'medaillon': SC(0.01)}, L), (3.6, {'medaillon': SC(0.01)})], 'scale',
      bones=['medaillon'])
    P(a, [(0, {k: SC(1) for k in FLAMMES}), (1.0, {k: SC(1.4) for k in FLAMMES}), (1.6, {k: SC(0.01) for k in FLAMMES}), (3.6, {k: SC(0.01) for k in FLAMMES})],
      'scale', bones=FLAMMES)
    fan(a, [(0, ouvert), (2.0, ouvert), (2.3, ferme, L), (3.6, ferme)])
