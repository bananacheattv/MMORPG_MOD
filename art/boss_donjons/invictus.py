# -*- coding: utf-8 -*-
"""Invictus, le Champion Eternel : boss du Colisee des Champions. « Le public est parti depuis des siecles, les jeux
continuent. » Le plus grand champion de l'arene a eu sa statue de marbre au centre du sable ; les jeux ne se sont jamais
arretes, et la statue a fini par combattre a sa place. Murmillon colossal de marbre blanc veine de gris, felures recousues
d'or qui luit (l'ichor du champion), casque a large bord et grille de bronze aux yeux d'or, grand cimier de crin pourpre ;
brassard de lamelles de bronze au bras armé (manica), jambiere de bronze a gauche, pteruges de cuir, cape pourpre dechiree,
fers brises aux poignets. Glaive de fer a la main droite, grand scutum pourpre a lion d'or a la main gauche.

Attaques : taille (il arme le glaive et taille en grand arc devant lui), bouclier (il se ramasse derriere le scutum et charge :
coup de bouclier qui laboure le sable), pilums (il pointe le glaive vers les gradins : les legionnaires fantomes lancent leurs
javelots sur les joueurs), sable (phase 2 : il balaie le sable du bord du scutum et le projette en eventail), lions (phase 2 :
il frappe trois fois le bouclier, les grilles s'ouvrent : des lions spectraux traversent l'arene), saut (phase 3 : il bondit et
retombe glaive plante sur un joueur), spectacle (au changement de phase : invulnerable, il salue la foule fantome ; les jeux
commencent : il designe les joueurs un par un, une epreuve tombe sur eux ; chaque esquive reussie fait rugir la foule, chaque
coup encaisse la fait huer et le soigne ; quand la foule est conquise, elle baisse le pouce : il est expose)."""
import entity_kit as ek
from entity_kit import stamp
from style import (C_INV, GLOW_INV, MARBRE, MARBRE_TORSE, MARBRE_LISSE, BRONZE_LAM, BRONZE_POLI, CASQUE_GRILLE, CRIN, POURPRE, SCUTUM,
                   CUIR_SANGLE, CUIR, LAME, KINTSUGI, OR, CHAINE)

KEY = 'invictus'
TITLE = 'Invictus, le Champion Éternel'
CLS = 'Invictus'
ENTITY_CLASS = 'InvictusEntity'
VISIBLE_BOX = (3.0, 5.6, 0)
VIEW_SCALE = 2.0
SHEET_SCALE = 1.2
GIF_SCALE = 1.3
NOMS = ('Invictus, le Champion Éternel', 'Invictus, the Eternal Champion')
SONS = {
    'eveil': (1, 'Le champion de marbre s’éveille', 'The marble champion awakens'),
    'cri': (2, 'Invictus grogne', 'Invictus grunts'),
    'rugissement': (2, 'Invictus rugit', 'Invictus roars'),
    'foule': (2, 'La foule fantôme acclame', 'The phantom crowd cheers'),
    'huee': (1, 'La foule hue', 'The crowd boos'),
    'taille': (1, 'Le glaive taille', 'The gladius slashes'),
    'bouclier': (1, 'Coup de bouclier', 'Shield bash'),
    'pilum': (3, 'Un javelot se plante', 'A javelin strikes'),
    'appel': (1, 'Il appelle les javelots', 'He calls the javelins'),
    'sable': (1, 'Le sable est projeté', 'Sand is thrown'),
    'lions': (1, 'Les grilles s’ouvrent', 'The gates open'),
    'lion': (2, 'Un lion rugit', 'A lion roars'),
    'saut': (1, 'Le champion retombe', 'The champion lands'),
    'cor': (1, 'Les cors annoncent les jeux', 'Horns announce the games'),
    'epreuve': (1, 'Une épreuve tombe', 'A trial falls'),
    'pouce': (1, 'La foule baisse le pouce', 'The crowd turns thumbs down'),
    'touche': (3, 'Le marbre est frappé', 'The marble is struck'),
    'pas': (4, 'Pas de marbre sur le sable', 'Marble steps on sand'),
    'mort': (1, 'Le champion s’effondre', 'The champion falls'),
    'ambiance': (2, 'Arène et vent', 'Arena and wind'),
}
FRAPPES = {'eveil': 3.0, 'taille': 0.6, 'bouclier': 0.7, 'pilums': 0.8, 'sable': 0.7, 'lions': 0.9, 'saut': 1.1, 'designe': 0.6}

LION = stamp(['...gg.gg.gg...', '..gGgGgGgGg...', '.gGgdddddgGg..', 'gGgdGGGGGdgGg.', 'gGdGKGGGKGdGg.', 'gGdGGGGGGGdGg.', 'gGdGGdGdGGdGg.',
              '.gGdGGLGGdGg..', '.gGgdGGGdgGg..', '..gGgdddgGg...', '...gGgggGg....', '....gGgGg.....'], C_INV, glow=GLOW_INV, ay='c')

HAUT = ['bassin', 'torse', 'tete', 'cimier', 'cape_0', 'cape_1']
BRAS_D = ['bras_d', 'avant_bras_d', 'main_d', 'glaive', 'chaine_d']
BRAS_G = ['bras_g', 'avant_bras_g', 'main_g', 'bouclier', 'chaine_g']
JAMBES = ['jambe_d', 'tibia_d', 'pied_d', 'jambe_g', 'tibia_g', 'pied_g']
SWAY = ['cimier', 'cape_0', 'cape_1', 'chaine_d', 'chaine_g']
ALL = [b for b in HAUT + BRAS_D + BRAS_G + JAMBES if b not in SWAY]


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    ba = m.bone('bassin', (0, 34, 0), 'racine')
    # bassin : ceinture de cuir a boucle d'or, pteruges de cuir, pan pourpre devant
    m.cube(ba, 'bassin_c', (-12, 28, -8), (24, 9, 16), MARBRE_LISSE)
    m.cube(ba, 'ceinture', (-13, 34, -9), (26, 4, 18), CUIR)
    m.cube(ba, 'boucle', (-3, 33, -10), (6, 6, 1), OR)
    m.cube(ba, 'pan', (-5, 20, -9.5), (10, 13, 1), POURPRE)
    for k in range(6):
        x = -12 + k * 4.4 + (2.2 if k >= 3 else 0)
        if -6 < x < 4:
            continue
        m.cube(ba, f'pteruge_av_{k}', (x, 24, -9.5), (3, 11, 1), CUIR_SANGLE, share='pteruge')
    for k in range(6):
        m.cube(ba, f'pteruge_ar_{k}', (-12 + k * 4.4, 24, 8.5), (3, 11, 1), CUIR_SANGLE, share='pteruge')
    # jambes : cuisses de marbre, jambiere de bronze a gauche (cote bouclier), bandes de cuir a droite, sandales
    for s, sx in (('d', 1), ('g', -1)):
        x = 7 * sx
        j = m.bone(f'jambe_{s}', (x, 30, 0), ba)
        m.cube(j, f'cuisse_{s}', (x - 5, 17, -5), (10, 14, 10), MARBRE, share='cuisse', mirror=sx < 0)
        t = m.bone(f'tibia_{s}', (x, 17, 0), j)
        m.cube(t, f'genou_{s}', (x - 4.5, 14, -6), (9, 5, 3), MARBRE_LISSE, share='genou')
        m.cube(t, f'tibia_{s}_c', (x - 4.5, 4, -4.5), (9, 14, 9), MARBRE, share='tibia', mirror=sx < 0)
        if sx < 0:
            m.cube(t, 'ocrea', (x - 5.5, 4, -6), (11, 14, 7), BRONZE_POLI)
            m.cube(t, 'ocrea_genou', (x - 5, 15, -7), (10, 5, 3), BRONZE_POLI)
        else:
            m.cube(t, 'bandes', (x - 5, 6, -5), (10, 6, 10), CUIR_SANGLE)
        p = m.bone(f'pied_{s}', (x, 4, 0), t)
        m.cube(p, f'sandale_{s}', (x - 5, 0, -9), (10, 5, 14), CUIR_SANGLE, share='sandale', mirror=sx < 0)
        m.cube(p, f'orteils_{s}', (x - 4.5, 0, -10), (9, 3, 2), MARBRE_LISSE, share='orteils')
    # torse : abdomen et poitrail sculptes, baudrier de cuir en travers, fibules d'or ; cape pourpre dechiree dans le dos
    to = m.bone('torse', (0, 38, 0), ba)
    m.cube(to, 'abdomen', (-11, 37, -7), (22, 10, 14), MARBRE)
    m.cube(to, 'poitrail', (-14, 46, -9), (28, 20, 17), MARBRE_TORSE)
    m.cube(to, 'baudrier', (-17, 54, -9.8), (34, 4, 1), CUIR, rot=(0, 0, 38), origin=(0, 56, -9.8))
    m.cube(to, 'baudrier_dos', (-17, 54, 7.8), (34, 4, 1), CUIR, rot=(0, 0, -38), origin=(0, 56, 7.8))
    for s, sx in (('d', 1), ('g', -1)):
        m.cube(to, f'fibule_{s}', (11 * sx - 2, 62, 6), (4, 4, 3), OR, share='fibule')
    m.cube(to, 'epauliere', (10, 63, -8), (11, 5, 16), BRONZE_LAM, rot=(0, 0, -22), origin=(14, 65, 0))
    m.cube(to, 'col', (-6, 65, -6), (12, 4, 12), MARBRE_LISSE)
    c0 = m.bone('cape_0', (0, 65, 9), to)
    m.cube(c0, 'cape_0_c', (-13, 49, 8.5), (26, 16, 1), POURPRE)
    c1 = m.bone('cape_1', (0, 49, 9), c0)
    m.cube(c1, 'cape_1_c', (-13, 31, 8.7), (26, 18, 1), POURPRE)
    # tete : casque de murmillon a large bord et grille, cimier de crin pourpre sur une crete d'or
    te = m.bone('tete', (0, 68, -1), to)
    m.cube(te, 'cou', (-5, 66, -5), (10, 5, 10), MARBRE_LISSE)
    m.cube(te, 'casque', (-8, 70, -9), (16, 14, 16), BRONZE_POLI)
    m.cube(te, 'grille', (-7, 70, -10), (14, 11, 1), CASQUE_GRILLE)
    m.cube(te, 'bord', (-11, 70, -12), (22, 2, 22), BRONZE_POLI)
    m.cube(te, 'nuquiere', (-9, 66, 6), (18, 6, 3), BRONZE_POLI, rot=(20, 0, 0), origin=(0, 72, 7))
    for s, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'oreille_{s}', (8.5 * sx - 1, 74, -3), (2, 5, 5), OR, share='oreille')
    m.cube(te, 'crete', (-1.5, 84, -9), (3, 3, 18), OR)
    ci = m.bone('cimier', (0, 86, 0), te)
    m.cube(ci, 'cimier_c', (-2, 86, -11), (4, 9, 22), CRIN)
    m.cube(ci, 'cimier_avant', (-2, 82, -14), (4, 8, 4), CRIN)
    m.cube(ci, 'cimier_arriere', (-2, 78, 10), (4, 14, 4), CRIN, rot=(16, 0, 0), origin=(0, 90, 11))
    # bras : manica de lamelles de bronze au bras arme, bras gauche nu a bracelet de cuir, fers brises aux poignets
    for s, sx in (('d', 1), ('g', -1)):
        x = 18 * sx
        b = m.bone(f'bras_{s}', (x, 62, 0), to, rot=(0, 0, 8 * sx))
        m.cube(b, f'epaule_{s}', (x - 5.5, 56, -5.5), (11, 9, 11), MARBRE if sx < 0 else BRONZE_LAM, share=None)
        m.cube(b, f'bras_{s}_c', (x - 4.5, 46, -4.5), (9, 12, 9), BRONZE_LAM if sx > 0 else MARBRE, share=None, mirror=sx < 0)
        ab = m.bone(f'avant_bras_{s}', (x, 47, 0), b)
        m.cube(ab, f'avant_bras_{s}_c', (x - 4, 34, -4), (8, 14, 8), BRONZE_LAM if sx > 0 else MARBRE, share=None, mirror=sx < 0)
        if sx < 0:
            m.cube(ab, 'bracelet_g', (x - 4.5, 37, -4.5), (9, 6, 9), CUIR_SANGLE)
        m.cube(ab, f'fer_{s}', (x - 5, 34, -5), (10, 3, 10), BRONZE_POLI, share='fer')
        ch = m.bone(f'chaine_{s}', (x, 35, 4), ab)
        m.cube(ch, f'chaine_{s}_c', (x - 1, 26, 3), (2, 9, 2), CHAINE, share='chaine_fer')
        mn = m.bone(f'main_{s}', (x, 34, 0), ab)
        m.cube(mn, f'main_{s}_c', (x - 4, 27, -4), (8, 8, 8), MARBRE_LISSE, share='main', mirror=sx < 0)
    # glaive : poignee de bronze, garde et pommeau d'or, large lame de fer qui part vers l'avant
    gl = m.bone('glaive', (18, 31, 0), 'main_d')
    m.cube(gl, 'poignee', (16.5, 29.5, -8), (3, 3, 9), BRONZE_POLI)
    m.cube(gl, 'pommeau', (16, 29, 0), (4, 4, 3), OR)
    m.cube(gl, 'garde', (14, 28, -10), (8, 5, 2), OR)
    m.cube(gl, 'lame', (17, 27.5, -42), (2, 6, 32), LAME)
    m.cube(gl, 'gorge', (16.5, 30, -40), (3, 1, 28), KINTSUGI)
    m.cube(gl, 'pointe', (17, 28.5, -46), (2, 4, 4), LAME)
    m.cube(gl, 'pointe2', (17, 29.5, -48), (2, 2, 2), LAME)
    # scutum : grand bouclier pourpre bombe (panneaux lateraux replies), umbo et lion d'or
    bo = m.bone('bouclier', (-18, 31, 0), 'main_g')
    m.cube(bo, 'scutum', (-26, 13, -9), (16, 34, 2), SCUTUM, deco={'north': [LION]})
    m.cube(bo, 'scutum_d', (-10, 13, -9), (5, 34, 2), SCUTUM, rot=(0, -28, 0), origin=(-10, 30, -9))
    m.cube(bo, 'scutum_g', (-31, 13, -9), (5, 34, 2), SCUTUM, rot=(0, 28, 0), origin=(-26, 30, -9))
    m.cube(bo, 'poignee_bouclier', (-20, 29, -7), (4, 4, 3), CUIR)
    return m


COLORS = {'racine': 0, 'bassin': 0, 'torse': 1, 'tete': 2, 'cimier': 3, 'bras_d': 4, 'bras_g': 4, 'glaive': 5, 'bouclier': 3, 'cape_0': 5}


def animations(m):
    import math
    SC = ek.SC
    L = 'linear'
    P = ek.key_poses

    def M(*ds):
        out = {}
        for d in ds:
            out.update(d)
        return out
    # garde : pied gauche en avant, scutum leve devant, glaive pret a droite
    pose = {'bassin': (0, 0, 0), 'torse': (-4, -8, 0), 'tete': (2, 8, 0), 'bras_d': (24, 0, 10), 'avant_bras_d': (24, 0, 0), 'main_d': (-18, 0, 0),
            'glaive': (-8, 0, 0), 'bras_g': (40, 10, -6), 'avant_bras_g': (50, 0, 0), 'main_g': (-30, 0, 0), 'bouclier': (-20, 0, 0),
            'jambe_d': (6, 0, 4), 'tibia_d': (10, 0, 0), 'pied_d': (-16, 0, -4), 'jambe_g': (-20, 0, -4), 'tibia_g': (16, 0, 0), 'pied_g': (4, 0, 4)}
    low = {'bassin': (0, -1.5, 0)}

    def sway(a, dur, amp=6):
        ek.sway(a, ['cimier'], dur, amp * 0.6, axis=0, phase_step=0)
        ek.sway(a, ['cape_0', 'cape_1'], dur, amp, axis=0, phase_step=0.2, base={'cape_0': (6, 0, 0), 'cape_1': (4, 0, 0)})
        ek.sway(a, ['chaine_d', 'chaine_g'], dur / 2, amp * 1.5, axis=0, phase_step=0.3)

    def body(a, frames):
        P(a, frames, 'position', bones=['bassin'])

    # --- repos (4 s) : respire, scrute l'arene a gauche puis a droite, fait tourner le glaive au poignet
    a = m.anim('repos', 4.0, 'loop')
    P(a, [(0, pose), (1.0, M(pose, {'torse': (-2, -2, 0), 'tete': (0, 20, 0)})), (2.0, M(pose, {'torse': (-6, -10, 0), 'main_d': (-30, 0, 0)})),
          (3.0, M(pose, {'torse': (-2, -14, 0), 'tete': (0, -8, 0)})), (4.0, pose)], bones=ALL)
    body(a, [(0, low), (1.0, {'bassin': (0, -0.8, 0)}), (2.0, low), (3.0, {'bassin': (0, -0.8, 0)}), (4.0, low)])
    sway(a, 2.0, 4)

    # --- marche (2 s) : pas lourds de statue, bouclier en avant, le corps roule
    a = m.anim('marche', 2.0, 'loop')
    fr, pr = [], []
    for i in range(9):
        ph = i / 8
        s, c = math.sin(2 * math.pi * ph), math.cos(2 * math.pi * ph)
        fr.append((2.0 * ph, M(pose, {'torse': (-8, -6 + 6 * s, 2 * s), 'tete': (4, 6 - 6 * s, 0), 'bras_d': (24 - 12 * s, 0, 10),
                                      'jambe_d': (-6 - 26 * s, 0, 4), 'tibia_d': (14 + 20 * max(0, c), 0, 0), 'pied_d': (-8 + 10 * s, 0, -4),
                                      'jambe_g': (-6 + 26 * s, 0, -4), 'tibia_g': (14 + 20 * max(0, -c), 0, 0), 'pied_g': (-8 - 10 * s, 0, 4)}),
                   'catmullrom'))
        pr.append((2.0 * ph, {'bassin': (0, -1.5 + 1.5 * abs(c), 0)}, 'catmullrom'))
    P(a, fr, bones=ALL)
    P(a, pr, 'position', bones=['bassin'])
    sway(a, 1.0, 8)

    # --- eveil (4,4 s, frappe 3,0) : statue agenouillee, poing au sol, tete baissee ; il se releve, leve le glaive vers la
    #     foule puis l'abat contre son bouclier (frappe) et rugit
    a = m.anim('eveil', 4.4, 'once')
    genou = M(pose, {'torse': (-24, 0, 0), 'tete': (-30, 0, 0), 'bras_d': (30, 0, 14), 'avant_bras_d': (40, 0, 0), 'main_d': (0, 0, 0), 'glaive': (-120, 0, 0),
                     'bras_g': (20, 0, -10), 'avant_bras_g': (30, 0, 0), 'jambe_d': (-80, 0, 6), 'tibia_d': (90, 0, 0), 'pied_d': (-10, 0, 0),
                     'jambe_g': (-10, 0, -6), 'tibia_g': (100, 0, 0), 'pied_g': (0, 0, 0)})
    debout = M(pose, {'torse': (8, 0, 0), 'tete': (14, 0, 0)})
    salut = M(pose, {'torse': (12, -10, 0), 'tete': (20, 0, 0), 'bras_d': (170, 0, 14), 'avant_bras_d': (10, 0, 0), 'main_d': (-10, 0, 0),
                     'glaive': (-80, 0, 0), 'bras_g': (60, 30, -20)})
    frappe = M(pose, {'torse': (-6, 20, 0), 'tete': (10, -10, 0), 'bras_d': (80, 0, -30), 'avant_bras_d': (40, 0, 0), 'glaive': (-30, 0, 0),
                      'bras_g': (60, 30, 0), 'avant_bras_g': (60, 0, 0)})
    P(a, [(0, genou), (1.2, M(genou, {'tete': (-24, 0, 0)})), (2.0, debout), (2.6, salut), (2.85, salut), (3.0, frappe, L), (3.8, frappe), (4.4, pose)],
      bones=ALL)
    body(a, [(0, {'bassin': (0, -12, 0)}), (1.2, {'bassin': (0, -11, 0)}), (2.0, {}), (3.0, {'bassin': (0, -2, 0)}, L), (4.4, low)])
    sway(a, 1.1, 8)

    # --- taille (1,2 s, frappe 0,6) : arme le glaive loin derriere l'epaule et taille en grand arc devant lui
    a = m.anim('taille', 1.2, 'once')
    arme = M(pose, {'torse': (4, -40, 0), 'tete': (0, 30, 0), 'bras_d': (100, 0, 60), 'avant_bras_d': (20, 0, 0), 'glaive': (-20, 0, 0)})
    taille = M(pose, {'torse': (-14, 40, 0), 'tete': (-4, -24, 0), 'bras_d': (80, 0, -50), 'avant_bras_d': (0, 0, 0), 'glaive': (0, 0, 0),
                      'jambe_g': (-30, 0, -4), 'tibia_g': (30, 0, 0)})
    P(a, [(0, pose), (0.42, arme), (0.6, taille, L), (0.9, taille), (1.2, pose)], bones=ALL)
    body(a, [(0, low), (0.6, {'bassin': (0, -3, -2)}, L), (0.9, {'bassin': (0, -3, -2)}), (1.2, low)])
    sway(a, 0.6, 10)

    # --- bouclier (1,4 s, frappe 0,7) : il se ramasse derriere le scutum puis charge d'un bond : coup de bouclier
    a = m.anim('bouclier', 1.4, 'once')
    ramasse = M(pose, {'torse': (-20, 10, 0), 'tete': (-6, -10, 0), 'bras_g': (60, 30, 0), 'avant_bras_g': (60, 0, 0), 'bouclier': (-10, 0, 0),
                       'jambe_d': (-30, 0, 4), 'tibia_d': (50, 0, 0), 'pied_d': (-20, 0, 0), 'jambe_g': (-50, 0, -4), 'tibia_g': (50, 0, 0)})
    charge = M(ramasse, {'torse': (-30, 0, 0), 'bras_g': (80, 0, 0), 'avant_bras_g': (20, 0, 0), 'bouclier': (-40, 0, 0), 'jambe_d': (30, 0, 4),
                         'tibia_d': (10, 0, 0), 'jambe_g': (-50, 0, -4), 'tibia_g': (20, 0, 0)})
    P(a, [(0, pose), (0.5, ramasse), (0.7, charge, L), (1.05, charge), (1.4, pose)], bones=ALL)
    body(a, [(0, low), (0.5, {'bassin': (0, -6, 0)}), (0.7, {'bassin': (0, -3, -14)}, L), (1.05, {'bassin': (0, -3, -14)}), (1.4, low)])
    sway(a, 0.7, 10)

    # --- pilums (1,6 s, frappe 0,8) : il pointe le glaive vers les gradins, puis l'abaisse vers les joueurs
    a = m.anim('pilums', 1.6, 'once')
    ciel = M(pose, {'torse': (14, 0, 0), 'tete': (24, 0, 0), 'bras_d': (170, 0, 20), 'avant_bras_d': (0, 0, 0), 'glaive': (-90, 0, 0), 'main_d': (0, 0, 0)})
    vise = M(pose, {'torse': (-6, 0, 0), 'tete': (-4, 0, 0), 'bras_d': (90, 0, 0), 'avant_bras_d': (0, 0, 0), 'main_d': (0, 0, 0), 'glaive': (0, 0, 0)})
    P(a, [(0, pose), (0.55, ciel), (0.8, vise, L), (1.25, vise), (1.6, pose)], bones=ALL)
    sway(a, 0.8, 6)

    # --- sable (1,4 s, frappe 0,7) : il se baisse, le bord du scutum racle le sable et le projette devant lui
    a = m.anim('sable', 1.4, 'once')
    racle = M(pose, {'torse': (-36, -20, 0), 'tete': (10, 10, 0), 'bras_g': (-10, -30, -30), 'avant_bras_g': (30, 0, 0), 'bouclier': (40, 0, 0),
                     'jambe_d': (-40, 0, 6), 'tibia_d': (50, 0, 0), 'pied_d': (-10, 0, 0), 'jambe_g': (-30, 0, -6), 'tibia_g': (50, 0, 0)})
    jette = M(racle, {'torse': (-10, 30, 0), 'tete': (0, -10, 0), 'bras_g': (110, 20, -40), 'avant_bras_g': (10, 0, 0), 'bouclier': (-40, 0, 0)})
    P(a, [(0, pose), (0.5, racle), (0.7, jette, L), (1.0, jette), (1.4, pose)], bones=ALL)
    body(a, [(0, low), (0.5, {'bassin': (0, -8, 0)}), (0.7, {'bassin': (0, -4, 0)}, L), (1.4, low)])
    sway(a, 0.7, 8)

    # --- lions (1,8 s, frappe 0,9) : il frappe trois fois le glaive contre le scutum, puis le leve vers les grilles
    a = m.anim('lions', 1.8, 'once')
    bat0 = M(pose, {'torse': (0, 24, 0), 'bras_d': (90, 0, -20), 'avant_bras_d': (60, 0, 0), 'glaive': (-40, 0, 0), 'bras_g': (60, 30, 0),
                    'avant_bras_g': (60, 0, 0)})
    bat1 = M(bat0, {'bras_d': (70, 0, -36), 'avant_bras_d': (70, 0, 0)})
    leve = M(pose, {'torse': (14, 0, 0), 'tete': (20, 0, 0), 'bras_d': (160, 0, 40), 'avant_bras_d': (10, 0, 0), 'glaive': (-60, 0, 0)})
    P(a, [(0, pose), (0.25, bat0), (0.35, bat1, L), (0.5, bat0), (0.6, bat1, L), (0.75, bat0), (0.85, bat1, L), (1.1, leve), (1.5, leve), (1.8, pose)],
      bones=ALL)
    sway(a, 0.6, 6)

    # --- saut (2,0 s, frappe 1,1) : il se ramasse, bondit tres haut, retombe glaive plante dans le sable
    a = m.anim('saut', 2.0, 'once')
    accroupi = M(pose, {'torse': (-30, 0, 0), 'tete': (14, 0, 0), 'bras_d': (-20, 0, 30), 'avant_bras_d': (30, 0, 0), 'bras_g': (20, 0, -30),
                        'jambe_d': (-60, 0, 6), 'tibia_d': (90, 0, 0), 'pied_d': (-30, 0, 0), 'jambe_g': (-60, 0, -6), 'tibia_g': (90, 0, 0), 'pied_g': (-30, 0, 0)})
    vol = M(pose, {'torse': (10, 0, 0), 'tete': (6, 0, 0), 'bras_d': (175, 0, 10), 'avant_bras_d': (10, 0, 0), 'glaive': (-150, 0, 0), 'main_d': (0, 0, 0),
                   'bras_g': (60, 0, -50), 'jambe_d': (-30, 0, 4), 'tibia_d': (60, 0, 0), 'jambe_g': (-10, 0, -4), 'tibia_g': (70, 0, 0)})
    plante = M(accroupi, {'torse': (-40, 0, 0), 'bras_d': (60, 0, 0), 'avant_bras_d': (20, 0, 0), 'glaive': (-110, 0, 0), 'bras_g': (30, 0, -60)})
    P(a, [(0, pose), (0.45, accroupi), (0.65, vol, L), (0.95, vol), (1.1, plante, L), (1.6, plante), (2.0, pose)], bones=ALL)
    body(a, [(0, low), (0.45, {'bassin': (0, -12, 0)}), (0.65, {'bassin': (0, 30, 0)}), (0.95, {'bassin': (0, 34, 0)}), (1.1, {'bassin': (0, -12, 0)}, L),
             (1.6, {'bassin': (0, -11, 0)}), (2.0, low)])
    sway(a, 0.5, 12)

    # --- arene (3 s, boucle) : il salue la foule fantome, glaive leve, bouclier ouvert, se tourne vers les gradins
    a = m.anim('arene', 3.0, 'loop')
    acclame = M(pose, {'torse': (10, 0, 0), 'tete': (18, 0, 0), 'bras_d': (165, 0, 24), 'avant_bras_d': (10, 0, 0), 'main_d': (-10, 0, 0),
                       'glaive': (-70, 0, 0), 'bras_g': (60, 0, -50), 'avant_bras_g': (20, 0, 0), 'bouclier': (0, 0, 0)})
    P(a, [(0, acclame), (0.75, M(acclame, {'torse': (12, 20, 0), 'bras_d': (172, 0, 20)})), (1.5, acclame),
          (2.25, M(acclame, {'torse': (12, -20, 0), 'bras_d': (172, 0, 20)})), (3.0, acclame)], bones=ALL)
    body(a, [(0, low), (0.75, {'bassin': (0, 0.5, 0)}), (1.5, low), (2.25, {'bassin': (0, 0.5, 0)}), (3.0, low)])
    sway(a, 1.5, 6)

    # --- designe (1,2 s, frappe 0,6) : il pointe le glaive vers sa victime, l'epreuve tombe sur elle
    a = m.anim('designe', 1.2, 'once')
    pointe = M(pose, {'torse': (-4, 10, 0), 'tete': (-2, -6, 0), 'bras_d': (95, 0, -4), 'avant_bras_d': (0, 0, 0), 'main_d': (0, 0, 0), 'glaive': (0, 0, 0),
                      'bras_g': (60, 0, -50)})
    P(a, [(0, pose), (0.4, M(pointe, {'bras_d': (120, 0, -4)})), (0.6, pointe, L), (1.0, pointe), (1.2, pose)], bones=ALL)
    sway(a, 0.6, 6)

    # --- degats (0,5 s) : le marbre encaisse, il recule d'un pas
    a = m.anim('degats', 0.5, 'once')
    choc = M(pose, {'torse': (10, 10, 0), 'tete': (16, -10, 4), 'bras_d': (10, 0, 20), 'bras_g': (30, 0, -20)})
    P(a, [(0, pose), (0.08, choc, L), (0.25, M(choc, {'torse': (2, 4, 0)})), (0.5, pose)], bones=ALL)

    # --- mort (3,6 s, figee) : il leve une derniere fois le glaive, tombe a genoux, le glaive lui echappe, il redevient statue
    a = m.anim('mort', 3.6, 'hold')
    salut = M(pose, {'torse': (14, 0, 0), 'tete': (26, 0, 0), 'bras_d': (160, 0, 20), 'avant_bras_d': (10, 0, 0), 'glaive': (-60, 0, 0)})
    genou = M(pose, {'torse': (-14, 0, 0), 'tete': (-20, 0, 0), 'bras_d': (10, 0, 30), 'avant_bras_d': (10, 0, 0), 'glaive': (80, 0, 0), 'bras_g': (10, 0, -20),
                     'avant_bras_g': (20, 0, 0), 'bouclier': (30, 0, 0), 'jambe_d': (-80, 0, 6), 'tibia_d': (100, 0, 0), 'pied_d': (-20, 0, 0),
                     'jambe_g': (-80, 0, -6), 'tibia_g': (100, 0, 0), 'pied_g': (-20, 0, 0)})
    fige = M(genou, {'torse': (-34, 0, 0), 'tete': (-36, 0, 0)})
    P(a, [(0, pose), (0.6, salut), (1.4, genou, L), (1.55, M(genou, {'torse': (-10, 0, 0)}), L), (2.6, fige), (3.6, fige)], bones=ALL)
    body(a, [(0, low), (0.6, {}), (1.4, {'bassin': (0, -14, 0)}, L), (3.6, {'bassin': (0, -15, 0)})])
    ek.sway(a, ['cape_0', 'cape_1'], 3.6, 3, axis=0, phase_step=0.2, base={'cape_0': (6, 0, 0), 'cape_1': (4, 0, 0)})
    return m
