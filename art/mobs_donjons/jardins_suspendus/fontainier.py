# -*- coding: utf-8 -*-
"""Fontainier : fontaine de marbre des Jardins Suspendus, animee par l'eau qui y coule encore. Un colosse de marbre blanc
veine de gris, cercle de bronze vert-de-gris ; sur ses epaules une grande vasque qui deborde et dont l'eau turquoise
ruisselle le long de son dos et de ses bras ; sa tete est un mascaron de lion en bronze dont la gueule crache l'eau ; au
milieu de la poitrine, derriere une fissure, un coeur d'eau qui luit. Mousse dans les creux, poings de bronze.

Attaques : jet (rejette la tete en arriere puis crache un jet d'eau sous pression qui repousse loin), geysers (abat les
deux poings : trois geysers jaillissent l'un apres l'autre sous sa cible), raz (ouvre les bras et les rabat : une vague
circulaire part de ses pieds et renverse tout autour de lui)."""
import math

import entity_kit as ek
from style import MARBRE, BRONZE, MASQUE, EAU, EAU_CALME, HAIE

KEY = 'fontainier'
TITLE = 'Fontainier'
CLS = 'Fontainier'
ENTITY_CLASS = 'FontainierEntity'
VISIBLE_BOX = (1.5, 2.7, 0)
VIEW_SCALE = 4.0
SHEET_SCALE = 2.6
GIF_SCALE = 2.6
NOMS = ('Fontainier', 'Fountain Colossus')
SONS = {
    'pas': (4, 'Des pas de pierre', 'Stone footsteps'),
    'ruisselle': (3, "L'eau ruisselle", 'Water trickles'),
    'gronde': (1, 'Le Fontainier gronde', 'The Fountain Colossus rumbles'),
    'jet': (1, "Un jet d'eau puissant", 'A powerful water jet'),
    'eclabousse': (2, "L'eau eclabousse", 'Water splashes'),
    'poings': (1, 'Des poings de bronze frappent le sol', 'Bronze fists strike the ground'),
    'geyser': (3, 'Un geyser jaillit', 'A geyser erupts'),
    'raz': (1, 'Une vague deferle', 'A wave crashes'),
    'cri': (2, 'Le marbre se fend', 'Marble cracks'),
    'mort': (1, "Le Fontainier s'effondre", 'The Fountain Colossus collapses'),
    'ambiance': (2, "Une fontaine murmure", 'A fountain murmurs'),
}
FRAPPES = {'jet': 0.6, 'geysers': 0.8, 'raz': 0.9}

BRAS = ['bras_droit', 'avant_bras_droit', 'main_droit', 'bras_gauche', 'avant_bras_gauche', 'main_gauche']
JAMBES = ['cuisse_droite', 'jambe_droite', 'cuisse_gauche', 'jambe_gauche']


def ball(m, bone, name, cx, cz, y, levels, mat, share=None):
    """Volume arrondi en plaques croisees : levels = [(largeur, profondeur, coin coupe, hauteur), ...] de bas en haut."""
    for k, (w, d, cut, h) in enumerate(levels):
        sh = f'{share}_{k}' if share else None
        m.cube(bone, f'{name}_{k}a', (cx - w / 2, y, cz - (d - 2 * cut) / 2), (w, h, d - 2 * cut), mat, share=sh and sh + 'a')
        m.cube(bone, f'{name}_{k}b', (cx - (w - 2 * cut) / 2, y, cz - d / 2), (w - 2 * cut, h, d), mat, share=sh and sh + 'b')
        y += h
    return y


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 20, 0), 'racine')
    # bassin : socle de fontaine octogonal, ceinture de bronze
    ball(m, co, 'socle', 0, 0, 16, [(12, 9, 2, 2), (13, 10, 2, 3)], MARBRE)
    m.cube(co, 'ceinture', (-6.5, 20.5, -5), (13, 1, 10), BRONZE)
    # jambes : colonnes de marbre baguees de bronze, pieds en plinthes
    for side, sx in (('droite', 1), ('gauche', -1)):
        cu = m.bone(f'cuisse_{side}', (3.5 * sx, 17, 0), co)
        m.cube(cu, f'cuisse_{side}_c', (3.5 * sx - 2, 9, -2), (4, 8, 4), MARBRE, share='cuisse')
        m.cube(cu, f'genou_{side}', (3.5 * sx - 2.5, 8, -2.5), (5, 2, 5), BRONZE, share='genou')
        ja = m.bone(f'jambe_{side}', (3.5 * sx, 9, 0), cu)
        m.cube(ja, f'jambe_{side}_c', (3.5 * sx - 2, 2, -2), (4, 6, 4), MARBRE, share='jambe')
        m.cube(ja, f'pied_{side}', (3.5 * sx - 3, 0, -3.5), (6, 2, 7), MARBRE, share='pied')
    # torse : tonneau de marbre, fissure du coeur d'eau, vasque debordante sur les epaules
    to = m.bone('torse', (0, 22, 0), co)
    ball(m, to, 'tronc', 0, 0, 21, [(12, 9, 2, 2), (16, 11, 3, 8), (18, 11, 3, 3)], MARBRE)
    m.cube(to, 'coeur', (-1.5, 26, -6), (3, 4, 1), EAU)
    m.cube(to, 'fissure', (-2.5, 25, -5.8), (5, 1, 1), BRONZE)
    ball(m, to, 'vasque', 0, 1, 34, [(16, 12, 3, 1), (22, 15, 4, 2)], BRONZE)
    m.cube(to, 'vasque_eau', (-9.5, 36.5, -5), (19, 1, 12), EAU_CALME)
    for k, (x, z, h, w) in enumerate(((-10.5, 2, 10, 2), (9.5, -1, 8, 1), (-4, 8.5, 14, 3), (3, 8.5, 11, 2), (10.5, 5, 12, 1))):
        m.cube(to, f'cascade_{k}', (x - w / 2, 37 - h, z - 0.5), (w, h, 1), EAU, share=f'cascade_{w}_{h}')
    # tete : mascaron de lion en bronze, criniere, gueule qui crache
    te = m.bone('tete', (0, 36, -3), to)
    m.cube(te, 'criniere', (-5.5, 33.5, -6), (11, 9, 3), BRONZE)
    m.cube(te, 'masque', (-4, 34, -9), (8, 8, 4), MASQUE)
    m.cube(te, 'museau', (-2, 34.5, -10.5), (4, 3, 2), BRONZE)
    m.cube(te, 'filet_gueule', (-1, 31, -10.5), (2, 4, 1), EAU)
    for k, sx in enumerate((1, -1)):
        m.cube(te, f'oreille_{k}', (sx * 3.5 - 1, 41.5, -7), (2, 2, 2), BRONZE, share='oreille')
    # bras : colonnes, epaules rondes, poings de bronze ; un filet d'eau coule le long de chaque bras
    for side, sx in (('droit', 1), ('gauche', -1)):
        b = m.bone(f'bras_{side}', (10.5 * sx, 32, 0), to)
        ball(m, b, f'epaule_{side}', 10.5 * sx, 0, 29, [(6, 6, 1, 1), (7, 7, 2, 3), (6, 6, 1, 1)], MARBRE, share='epaule')
        m.cube(b, f'bras_{side}_c', (10.5 * sx - 2, 21, -2), (4, 8, 4), MARBRE, share='bras')
        m.cube(b, f'bras_{side}_eau', (10.5 * sx + (2 if sx > 0 else -3), 21, -1), (1, 8, 2), EAU, share='bras_eau')
        ab = m.bone(f'avant_bras_{side}', (10.5 * sx, 21, 0), b)
        m.cube(ab, f'coude_{side}', (10.5 * sx - 2.5, 19, -2.5), (5, 2, 5), BRONZE, share='coude')
        m.cube(ab, f'avant_bras_{side}_c', (10.5 * sx - 2, 13, -2), (4, 6, 4), MARBRE, share='avant_bras')
        mn = m.bone(f'main_{side}', (10.5 * sx, 13, 0), ab)
        m.cube(mn, f'poing_{side}', (10.5 * sx - 3, 7, -3), (6, 6, 6), BRONZE, share='poing')
        m.cube(mn, f'poing_{side}_mousse', (10.5 * sx - 3, 12.5, -3), (6, 1, 6), HAIE, share='poing_mousse')
    return m


COLORS = {'racine': 0, 'corps': 1, 'torse': 1, 'tete': 2}


def animations(m):
    M, SC = ek.M, ek.SC
    L = 'linear'
    ALL = BRAS + JAMBES + ['corps', 'torse', 'tete']
    DOS = ('corps', 'torse', 'tete')

    def S(base, d):
        out = dict(base)
        out.update(d)
        return out

    def P(a, frames, channel='rotation', interp=None, bones=None):
        if channel == 'rotation':
            frames = [(f[0], {k: ((-v[0], v[1], v[2]) if k in DOS else v) for k, v in f[1].items()}) + tuple(f[2:]) for f in frames]
        return ek.key_poses(a, frames, channel, interp, bones)

    T = 6
    garde = {'torse': (T, 0, 0), 'tete': (-4, 0, 0), 'bras_droit': (T + 6, 0, 8), 'avant_bras_droit': (16, 0, 0),
             'bras_gauche': (T + 6, 0, -8), 'avant_bras_gauche': (16, 0, 0)}

    # --- repos (3 s) : respiration lente et lourde, la tete pivote
    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, garde), (1.5, S(garde, {'torse': (T + 3, 0, 0), 'tete': (-6, 12, 0), 'bras_droit': (T + 8, 0, 9), 'bras_gauche': (T + 8, 0, -9)})),
          (3.0, garde)], bones=ALL)

    # --- marche (1,4 s) : pas lourds, le torse roule, les bras balancent peu
    a = m.anim('marche', 1.4, 'loop')
    fr = []
    for i in range(9):
        s, c = math.sin(2 * math.pi * i / 8), math.cos(2 * math.pi * i / 8)
        fr.append((1.4 * i / 8, S(garde, {'cuisse_droite': (22 * s, 0, 0), 'jambe_droite': (-max(0, 26 * c) * (s < 0), 0, 0),
                                           'cuisse_gauche': (-22 * s, 0, 0), 'jambe_gauche': (-max(0, -26 * c) * (s > 0), 0, 0),
                                           'corps': (0, 5 * s, 2 * c), 'torse': (T + 2, -5 * s, 0),
                                           'bras_droit': (T + 6 - 14 * s, 0, 8), 'bras_gauche': (T + 6 + 14 * s, 0, -8)}), 'catmullrom'))
    P(a, fr, bones=ALL)
    P(a, [(1.4 * i / 8, {'corps': (0, 0.8 * abs(math.cos(2 * math.pi * i / 8)) - 0.4, 0)}, 'catmullrom') for i in range(9)], 'position', bones=['corps'])

    # --- jet (1,4 s, frappe 0,6) : rejette la tete et le torse en arriere, puis projette le mascaron en avant, bras arc-boutes
    a = m.anim('jet', 1.4, 'once')
    arme = S(garde, {'torse': (-14, 0, 0), 'tete': (-30, 0, 0), 'bras_droit': (-20, 0, 30), 'avant_bras_droit': (30, 0, 0),
                     'bras_gauche': (-20, 0, -30), 'avant_bras_gauche': (30, 0, 0), 'cuisse_droite': (-16, 0, 0), 'cuisse_gauche': (16, 0, 0)})
    crache = S(garde, {'torse': (22, 0, 0), 'tete': (16, 0, 0), 'bras_droit': (22 - 30, 0, 26), 'avant_bras_droit': (40, 0, 0),
                       'bras_gauche': (22 - 30, 0, -26), 'avant_bras_gauche': (40, 0, 0), 'cuisse_droite': (-24, 0, 0), 'jambe_droite': (20, 0, 0),
                       'cuisse_gauche': (20, 0, 0)})
    vib = [(0.62 + 0.07 * k, S(crache, {'tete': (16 + 3 * (-1) ** k, 2 * (-1) ** k, 0)}), L) for k in range(6)]
    P(a, [(0, garde), (0.45, arme), (0.6, crache, L)] + vib + [(1.4, garde)], bones=ALL)

    # --- geysers (1,6 s, frappe 0,8) : leve les deux poings au-dessus de la tete, les abat dans le sol en se penchant
    a = m.anim('geysers', 1.6, 'once')
    haut = S(garde, {'torse': (-10, 0, 0), 'tete': (-14, 0, 0), 'bras_droit': (-10 + 170, 0, 10), 'avant_bras_droit': (20, 0, 0),
                     'bras_gauche': (-10 + 170, 0, -10), 'avant_bras_gauche': (20, 0, 0)})
    frappe = S(garde, {'torse': (36, 0, 0), 'tete': (10, 0, 0), 'bras_droit': (36 + 50, 0, 10), 'avant_bras_droit': (10, 0, 0),
                       'bras_gauche': (36 + 50, 0, -10), 'avant_bras_gauche': (10, 0, 0), 'cuisse_droite': (-30, 0, 0), 'jambe_droite': (30, 0, 0),
                       'cuisse_gauche': (-30, 0, 0), 'jambe_gauche': (30, 0, 0)})
    P(a, [(0, garde), (0.55, haut), (0.68, S(haut, {'torse': (-14, 0, 0)})), (0.8, frappe, L), (1.1, frappe), (1.6, garde)], bones=ALL)
    P(a, [(0, {'corps': (0, 0, 0)}), (0.55, {'corps': (0, 1, 0)}), (0.8, {'corps': (0, -3, 0)}, L), (1.1, {'corps': (0, -3, 0)}), (1.6, {'corps': (0, 0, 0)})],
      'position', bones=['corps'])

    # --- raz (1,8 s, frappe 0,9) : se ramasse, ouvre grand les bras vers le ciel, puis les rabat de chaque cote en pliant
    #     les genoux (la vague part de ses pieds)
    a = m.anim('raz', 1.8, 'once')
    ramasse = S(garde, {'torse': (24, 0, 0), 'tete': (10, 0, 0), 'bras_droit': (24 + 30, 0, 10), 'avant_bras_droit': (60, 0, 0),
                        'bras_gauche': (24 + 30, 0, -10), 'avant_bras_gauche': (60, 0, 0)})
    ouvre = S(garde, {'torse': (-16, 0, 0), 'tete': (-24, 0, 0), 'bras_droit': (-16 + 20, 0, 120), 'avant_bras_droit': (10, 0, 0),
                      'bras_gauche': (-16 + 20, 0, -120), 'avant_bras_gauche': (10, 0, 0)})
    rabat = S(garde, {'torse': (14, 0, 0), 'tete': (6, 0, 0), 'bras_droit': (14 + 10, 0, 30), 'avant_bras_droit': (10, 0, 0),
                      'bras_gauche': (14 + 10, 0, -30), 'avant_bras_gauche': (10, 0, 0), 'cuisse_droite': (-36, 0, 10), 'jambe_droite': (40, 0, 0),
                      'cuisse_gauche': (-36, 0, -10), 'jambe_gauche': (40, 0, 0)})
    P(a, [(0, garde), (0.35, ramasse), (0.7, ouvre), (0.78, S(ouvre, {'bras_droit': (-16 + 20, 0, 130), 'bras_gauche': (-16 + 20, 0, -130)})),
          (0.9, rabat, L), (1.25, rabat), (1.8, garde)], bones=ALL)
    P(a, [(0, {'corps': (0, 0, 0)}), (0.35, {'corps': (0, -1.5, 0)}), (0.7, {'corps': (0, 1, 0)}), (0.9, {'corps': (0, -4, 0)}, L), (1.25, {'corps': (0, -4, 0)}),
          (1.8, {'corps': (0, 0, 0)})], 'position', bones=['corps'])

    # --- degats (0,45 s) : le marbre encaisse, recul du torse
    a = m.anim('degats', 0.45, 'once')
    choc = S(garde, {'torse': (-12, 10, 0), 'tete': (-14, -12, 0), 'bras_droit': (-10, 0, 24), 'bras_gauche': (0, 0, -20)})
    P(a, [(0, garde), (0.08, choc, L), (0.45, garde)], bones=ALL)

    # --- mort (2,4 s, figee) : tombe a genoux, la vasque bascule, s'effondre face contre terre
    a = m.anim('mort', 2.4, 'hold')
    genoux = S(garde, {'torse': (20, 0, 6), 'tete': (20, 0, 0), 'bras_droit': (20, 0, 14), 'bras_gauche': (24, 0, -12),
                       'cuisse_droite': (-90, 0, 4), 'jambe_droite': (90, 0, 0), 'cuisse_gauche': (-80, 0, -4), 'jambe_gauche': (85, 0, 0)})
    face = S(genoux, {'corps': (80, 0, 0), 'torse': (10, 0, 0), 'tete': (-20, 10, 0), 'bras_droit': (150, 0, 20), 'bras_gauche': (150, 0, -24),
                      'cuisse_droite': (-60, 0, 4), 'jambe_droite': (40, 0, 0), 'cuisse_gauche': (-50, 0, -4), 'jambe_gauche': (40, 0, 0)})
    P(a, [(0, garde), (0.5, genoux), (0.9, genoux), (1.4, face, L), (1.55, S(face, {'corps': (76, 0, 0)})), (1.7, face), (2.4, face)], bones=ALL)
    P(a, [(0, {'corps': (0, 0, 0)}), (0.5, {'corps': (0, -7, 0)}, L), (0.9, {'corps': (0, -7, 0)}), (1.4, {'corps': (0, -14, -6)}, L),
          (2.4, {'corps': (0, -14, -6)})], 'position', bones=['corps'])
