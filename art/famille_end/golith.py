# -*- coding: utf-8 -*-
"""Golith : golem de l'End. Colosse de blocs de pierre de l'End cercles d'obsidienne etoilee, fendus de veines de
neant ; enorme buste, petite tete enfoncee entre les epaules (un seul visage de pierre aux yeux de neant), coeur de
neant enchasse dans la poitrine derriere une grille d'obsidienne, bras immenses qui touchent presque le sol termines par
des poings-blocs, jambes courtes et massives, forets de cristaux de chorus sur le dos et les epaules.
Lent et lourd. Attaques : double poing (abat les deux poings devant lui : onde de choc courte), ligne de pics (frappe
le sol : une ligne de pointes d'obsidienne court vers la cible), rocher (arrache un bloc du sol et le lance en cloche)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import (C, OBSI, OBSI_FENDUE, OBSI_SOMBRE, PIERRE, PIERRE_FENDUE, CHORUS, VIDE, P_PIERRE,
                   eyes, void_tip, void_veins, crystal, plates, masonry)

KEY = 'golith'
TITLE = 'Golith'
CLS = 'Golith'
ENTITY_CLASS = 'GolithEntity'
VISIBLE_BOX = (2.2, 2.8, 0)
VIEW_SCALE = 4.0
SHEET_SCALE = 2.5
GIF_SCALE = 2.5
NOMS = ('Golith', 'Golith')
SONS = {
    'pas': (3, 'Un golem marche lourdement', 'Heavy golem steps'),
    'poings': (2, 'Des poings de pierre frappent le sol', 'Stone fists slam'),
    'onde': (1, 'Une onde de choc roule', 'A shockwave rolls'),
    'arrache': (1, 'Le Golith arrache un rocher', 'Golith tears out a boulder'),
    'lancer': (1, 'Un rocher est lancé', 'A boulder is thrown'),
    'rocher': (2, 'Un rocher se fracasse', 'A boulder shatters'),
    'pics': (2, "Des pics d'obsidienne jaillissent", 'Obsidian spikes erupt'),
    'grondement': (1, 'Le Golith gronde', 'Golith rumbles'),
    'degats': (2, 'La pierre du Golith se fend', 'Golith cracks'),
    'mort': (1, "Le Golith s'écroule", 'Golith collapses'),
    'ambiance': (2, 'Le Golith craque', 'Golith creaks'),
}
FRAPPES = {'poings': 0.75, 'pics': 0.95, 'rocher': 1.15}

BRAS = ['bras_droit', 'avant_bras_droit', 'poing_droit', 'bras_gauche', 'avant_bras_gauche', 'poing_gauche']
JAMBES = ['cuisse_droite', 'jambe_droite', 'cuisse_gauche', 'jambe_gauche']
GRILLE = stamp(['K.K.K.K', 'KKKKKKK', 'K.K.K.K', 'KKKKKKK', 'K.K.K.K'], C, ay='c')
BOUCHE = stamp(['KKKKKK', 'K.KK.K'], C, ay='b', dy=1)


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 36, 0), 'racine')
    # bassin
    m.cube(co, 'bassin', (-11, 30, -7), (22, 10, 14), OBSI_FENDUE)
    m.cube(co, 'bassin_plaque', (-8, 28, -8), (16, 6, 2), PIERRE, deco={'sides': [plates]})
    # jambes courtes et massives
    for side, sx in (('droite', 1), ('gauche', -1)):
        cu = m.bone(f'cuisse_{side}', (8 * sx, 32, 0), co)
        m.cube(cu, f'cuisse_{side}_bloc', (8 * sx - 5.5, 18, -5.5), (11, 14, 11), PIERRE_FENDUE, share='cuisse', mirror=sx < 0)
        ja = m.bone(f'jambe_{side}', (8 * sx, 19, 0), cu)
        m.cube(ja, f'jambe_{side}_bloc', (8 * sx - 6.5, 4, -6.5), (13, 16, 13), PIERRE, deco={'sides': [masonry(6)]}, share='jambe', mirror=sx < 0)
        m.cube(ja, f'jambe_{side}_pied', (8 * sx - 7.5, 0, -9.5), (15, 5, 16), OBSI, share='pied', mirror=sx < 0)
        m.cube(ja, f'jambe_{side}_genou', (8 * sx - 4, 14, -8), (8, 6, 2), OBSI_SOMBRE, share='genou')
    # buste enorme
    to = m.bone('torse', (0, 40, 0), co)
    m.cube(to, 'ventre', (-12, 38, -8), (24, 12, 16), PIERRE_FENDUE)
    m.cube(to, 'poitrine', (-16, 48, -10), (32, 18, 20), PIERRE, deco={'sides': [masonry(8)]})
    m.cube(to, 'dos_bloc', (-13, 50, 8), (26, 16, 5), OBSI_FENDUE)
    m.cube(to, 'grille', (-5.5, 50, -12), (11, 10, 2), OBSI, deco={'north': [GRILLE]})
    cr = m.bone('coeur', (0, 55, -10), to)
    m.cube(cr, 'coeur_neant', (-4, 51, -11), (8, 8, 2), VIDE)
    m.cube(to, 'clavicule', (-14, 64, -6), (28, 4, 14), OBSI)
    # forets de cristaux sur le dos et les epaules
    for k, (x, z, h, w, rx, rz) in enumerate(((-9, 10, 12, 3, -20, 10), (-3, 11, 16, 4, -14, 0), (4, 10, 13, 3, -20, -8), (10, 9, 9, 3, -10, -18),
                                              (-1, 13, 9, 2, -40, 5), (6, 13, 8, 2, -36, -10))):
        cb = m.bone(f'cristal_dos_{k}', (x, 62, z), to, rot=(rx, 0, rz))
        m.cube(cb, f'cristal_dos_{k}_c', (x - w / 2, 62, z - w / 2), (w, h, w), CHORUS, deco={'sides': [crystal], 'up': [void_tip]},
               share=f'cristal_{h}_{w}')
    # tete enfoncee entre les epaules
    te = m.bone('tete', (0, 64, -6), to)
    m.cube(te, 'tete_bloc', (-6.5, 63, -19), (13, 12, 12), PIERRE_FENDUE, deco={'north': [eyes(3, 2, 3, 2), BOUCHE]})
    m.cube(te, 'front', (-7.5, 72, -20), (15, 3, 5), OBSI, deco={'north': [stamp(['.KKKKKKKKKKKK.'], C, ay='b')]})
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'tete_cristal_{side}', ((4 if sx > 0 else -6), 75, -15), (2, 5, 2), CHORUS, deco={'sides': [crystal], 'up': [void_tip]},
               share='tete_cristal')
    # bras immenses
    for side, sx in (('droit', 1), ('gauche', -1)):
        b = m.bone(f'bras_{side}', (20 * sx, 60, 0), to)
        m.cube(b, f'bras_{side}_epaule', (20 * sx - 8, 56, -9), (16, 13, 18), OBSI_FENDUE, share='epaule', mirror=sx < 0)
        m.cube(b, f'bras_{side}_cristal', (20 * sx + (2 if sx > 0 else -5), 68, -3), (3, 8, 3), CHORUS, deco={'sides': [crystal], 'up': [void_tip]},
               share='epaule_cristal')
        m.cube(b, f'bras_{side}_haut', (20 * sx - 5, 40, -5), (10, 17, 10), PIERRE, deco={'sides': [masonry(6)]}, share='bras_haut', mirror=sx < 0)
        ab = m.bone(f'avant_bras_{side}', (20 * sx, 41, 0), b)
        m.cube(ab, f'avant_bras_{side}_bloc', (20 * sx - 6, 23, -6), (12, 19, 12), PIERRE_FENDUE, share='avant_bras', mirror=sx < 0)
        m.cube(ab, f'avant_bras_{side}_bracelet', (20 * sx - 6.5, 25, -6.5), (13, 4, 13), OBSI, share='bracelet')
        po = m.bone(f'poing_{side}', (20 * sx, 24, 0), ab)
        m.cube(po, f'poing_{side}_bloc', (20 * sx - 7.5, 9, -8), (15, 15, 15), OBSI, share='poing', mirror=sx < 0)
        m.cube(po, f'poing_{side}_phalanges', (20 * sx - 7, 9, -9), (14, 5, 2), PIERRE, share='phalanges')
    # rocher arrache (cache sauf pendant l'attaque), tenu au-dessus de la tete
    ro = m.bone('rocher', (0, 96, -4), 'racine')
    m.cube(ro, 'rocher_bloc', (-14, 82, -18), (28, 28, 28), PIERRE_FENDUE)
    m.cube(ro, 'rocher_eclat', (-7, 109, -11), (12, 3, 12), PIERRE)
    m.cube(ro, 'rocher_cristal', (8, 104, -15), (3, 8, 3), CHORUS, deco={'sides': [crystal], 'up': [void_tip]})
    return m


COLORS = {'racine': 0, 'corps': 1, 'torse': 1, 'coeur': 5, 'tete': 2, 'rocher': 3}


def animations(m):
    M, SC = ek.M, ek.SC
    L = 'linear'
    ALL = BRAS + JAMBES + ['corps', 'torse', 'tete']
    # Les poses ci-dessous sont ecrites avec x > 0 = pencher en AVANT pour le buste, la tete et le corps ; dans le modele
    # (os au-dessus de leur pivot), une rotation x > 0 les penche en arriere : P inverse x pour ces trois os.
    DOS = ('corps', 'torse', 'tete')

    def P(a, frames, channel='rotation', interp=None, bones=None):
        if channel == 'rotation':
            frames = [(f[0], {k: ((-v[0], v[1], v[2]) if k in DOS else v) for k, v in f[1].items()}) + tuple(f[2:]) for f in frames]
        return ek.key_poses(a, frames, channel, interp, bones)
    garde = {'bras_droit': (6, 0, 6), 'bras_gauche': (6, 0, -6), 'avant_bras_droit': (14, 0, 0), 'avant_bras_gauche': (14, 0, 0),
             'torse': (8, 0, 0), 'tete': (-8, 0, 0)}
    cache = {'rocher': SC(0.001)}

    def hide(a, T):
        P(a, [(0, cache), (T, cache)], 'scale', bones=['rocher'])

    def heart(a, T, beats=((0.0, 1.0),)):
        P(a, [(t, {'coeur': SC(v)}) for t, v in beats] + [(T, {'coeur': SC(1)})], 'scale', bones=['coeur'])

    # --- repos (3 s) : respire lourdement (le buste monte), les poings se balancent, le coeur palpite, la tete pivote
    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, garde), (0.8, M(garde, {'tete': (2, 14, 0), 'torse': (-2, 0, 0)})), (1.5, M(garde, {'torse': (-4, 0, 0), 'bras_droit': (-4, 0, 0),
          'bras_gauche': (-4, 0, 0)})), (2.3, M(garde, {'tete': (2, -14, 0)})), (3.0, garde)], bones=ALL)
    P(a, [(0, {}), (1.5, {'torse': (0, 1.0, 0)}), (3.0, {})], 'position', bones=['torse'])
    P(a, [(0, {'coeur': SC(1)}), (0.3, {'coeur': SC(1.2)}), (0.6, {'coeur': SC(1)}), (1.8, {'coeur': SC(1)}), (2.1, {'coeur': SC(1.2)}),
          (2.4, {'coeur': SC(1)}), (3.0, {'coeur': SC(1)})], 'scale', bones=['coeur'])
    hide(a, 3.0)

    # --- marche (1,6 s) : pas lourds, tout le corps tangue de cote, les bras balancent a l'oppose des jambes
    a = m.anim('marche', 1.6, 'loop')
    frames = []
    for i in range(9):
        s = math.sin(2 * math.pi * i / 8)
        c = math.cos(2 * math.pi * i / 8)
        frames.append((1.6 * i / 8, M(garde, {'cuisse_droite': (-26 * s, 0, 0), 'jambe_droite': (max(0, 24 * c) * (s > 0), 0, 0),
                                               'cuisse_gauche': (26 * s, 0, 0), 'jambe_gauche': (max(0, 24 * -c) * (s < 0), 0, 0),
                                               'bras_droit': (20 * s, 0, 0), 'bras_gauche': (-20 * s, 0, 0), 'corps': (0, 0, 4 * s),
                                               'torse': (0, 6 * s, 0), 'tete': (0, -4 * s, 0)}), 'catmullrom'))
    P(a, frames, bones=ALL)
    P(a, [(1.6 * i / 8, {'corps': (0, -1.5 * abs(math.cos(2 * math.pi * i / 8)) + 0.5, 0)}, 'catmullrom') for i in range(9)], 'position',
      bones=['corps'])
    hide(a, 1.6)

    # --- poings (1,5 s, frappe 0,75) : leve les deux poings au-dessus de la tete en se cabrant, puis les abat devant lui
    a = m.anim('poings', 1.5, 'once')
    haut = M(garde, {'bras_droit': (175, 0, -14), 'bras_gauche': (175, 0, 14), 'avant_bras_droit': (20, 0, 0), 'avant_bras_gauche': (20, 0, 0),
                     'torse': (-20, 0, 0), 'tete': (-14, 0, 0), 'corps': (-4, 0, 0), 'cuisse_droite': (6, 0, 0), 'cuisse_gauche': (6, 0, 0)})
    abat = M(garde, {'bras_droit': (60, 0, -10), 'bras_gauche': (60, 0, 10), 'avant_bras_droit': (10, 0, 0), 'avant_bras_gauche': (10, 0, 0),
                     'torse': (30, 0, 0), 'tete': (-20, 0, 0), 'corps': (6, 0, 0), 'cuisse_droite': (-24, 0, 0), 'cuisse_gauche': (-24, 0, 0),
                     'jambe_droite': (24, 0, 0), 'jambe_gauche': (24, 0, 0)})
    P(a, [(0, garde), (0.5, haut), (0.62, M(haut, {'torse': (-4, 0, 0)})), (0.75, abat, L), (0.85, M(abat, {'torse': (4, 0, 0)})), (1.05, abat),
          (1.5, garde)], bones=ALL)
    P(a, [(0, {}), (0.5, {'corps': (0, 2, 0)}), (0.75, {'corps': (0, -4, -1)}, L), (1.05, {'corps': (0, -4, -1)}), (1.5, {})], 'position',
      bones=['corps'])
    P(a, [(0, {'coeur': SC(1)}), (0.55, {'coeur': SC(1.4)}), (0.75, {'coeur': SC(0.9)}, L), (1.5, {'coeur': SC(1)})], 'scale', bones=['coeur'])
    hide(a, 1.5)

    # --- pics (1,8 s, frappe 0,95) : arme le poing droit en arriere, s'accroupit, et le plante dans le sol devant lui
    a = m.anim('pics', 1.8, 'once')
    arme = M(garde, {'bras_droit': (-60, 0, 20), 'avant_bras_droit': (50, 0, 0), 'bras_gauche': (40, 0, -20), 'torse': (-10, -30, 0),
                     'tete': (0, 20, 0), 'corps': (0, -10, 0), 'cuisse_droite': (14, 0, 0), 'cuisse_gauche': (-20, 0, 0), 'jambe_gauche': (20, 0, 0)})
    plante = M(garde, {'bras_droit': (95, 0, 4), 'avant_bras_droit': (5, 0, 0), 'bras_gauche': (-10, 0, -40), 'torse': (40, 20, 0), 'tete': (-30, -10, 0),
                       'corps': (8, 6, 0), 'cuisse_droite': (-40, 0, 0), 'jambe_droite': (40, 0, 0), 'cuisse_gauche': (-30, 0, 0), 'jambe_gauche': (50, 0, 0)})
    P(a, [(0, garde), (0.6, arme), (0.82, M(arme, {'torse': (-4, -6, 0)})), (0.95, plante, L), (1.05, M(plante, {'torse': (4, 0, 0)})),
          (1.35, plante), (1.8, garde)], bones=ALL)
    P(a, [(0, {}), (0.6, {'corps': (0, -2, 1)}), (0.95, {'corps': (0, -8, -2)}, L), (1.35, {'corps': (0, -8, -2)}), (1.8, {})], 'position',
      bones=['corps'])
    P(a, [(0, {'coeur': SC(1)}), (0.8, {'coeur': SC(1.45)}), (0.95, {'coeur': SC(0.85)}, L), (1.8, {'coeur': SC(1)})], 'scale', bones=['coeur'])
    hide(a, 1.8)

    # --- rocher (2,0 s, frappe 1,15) : se baisse, arrache un bloc du sol a deux mains, le hisse au-dessus de sa tete, et
    #     le jette en avant de tout son buste
    a = m.anim('rocher', 2.0, 'once')
    baisse = M(garde, {'bras_droit': (70, 0, -18), 'bras_gauche': (70, 0, 18), 'avant_bras_droit': (10, 0, 0), 'avant_bras_gauche': (10, 0, 0),
                       'torse': (40, 0, 0), 'tete': (-30, 0, 0), 'cuisse_droite': (-40, 0, 0), 'cuisse_gauche': (-40, 0, 0), 'jambe_droite': (50, 0, 0),
                       'jambe_gauche': (50, 0, 0)})
    porte = M(garde, {'bras_droit': (170, 0, -24), 'bras_gauche': (170, 0, 24), 'avant_bras_droit': (24, 0, 0), 'avant_bras_gauche': (24, 0, 0),
                      'torse': (-16, 0, 0), 'tete': (-10, 0, 0), 'cuisse_droite': (8, 0, 0), 'cuisse_gauche': (-4, 0, 0)})
    jette = M(garde, {'bras_droit': (100, 0, -8), 'bras_gauche': (100, 0, 8), 'avant_bras_droit': (4, 0, 0), 'avant_bras_gauche': (4, 0, 0),
                      'torse': (26, 0, 0), 'tete': (-16, 0, 0), 'cuisse_droite': (-30, 0, 0), 'jambe_droite': (20, 0, 0), 'cuisse_gauche': (16, 0, 0)})
    P(a, [(0, garde), (0.4, baisse), (0.55, M(baisse, {'torse': (-6, 0, 0)})), (0.9, porte), (1.05, M(porte, {'torse': (-8, 0, 0)})),
          (1.15, jette, L), (1.4, jette), (2.0, garde)], bones=ALL)
    P(a, [(0, {}), (0.4, {'corps': (0, -10, -1)}), (0.9, {'corps': (0, 1, 0)}), (1.15, {'corps': (0, -3, -2)}, L), (1.4, {'corps': (0, -3, -2)}),
          (2.0, {})], 'position', bones=['corps'])
    # le rocher : sort du sol devant lui (0,45 s), suit les mains au-dessus de la tete, part a la frappe
    P(a, [(0, cache), (0.42, cache), (0.48, {'rocher': SC(0.9)}, L), (0.6, {'rocher': SC(1)}), (1.13, {'rocher': SC(1)}), (1.16, cache, L), (2.0, cache)],
      'scale', bones=['rocher'])
    P(a, [(0, {'rocher': (0, -80, -24)}), (0.45, {'rocher': (0, -80, -24)}), (0.6, {'rocher': (0, -70, -22)}), (0.9, {'rocher': (0, 2, 4)}),
          (1.05, {'rocher': (0, 4, 8)}), (1.15, {'rocher': (0, -14, -26)}, L), (2.0, {'rocher': (0, -14, -26)})], 'position', bones=['rocher'])
    P(a, [(0, {}), (0.6, {'rocher': (20, 0, 10)}), (0.9, {'rocher': (0, 0, 0)}), (1.15, {'rocher': (-40, 0, 0)}, L), (2.0, {})], bones=['rocher'])
    P(a, [(0, {'coeur': SC(1)}), (0.9, {'coeur': SC(1.35)}), (1.15, {'coeur': SC(0.9)}, L), (2.0, {'coeur': SC(1)})], 'scale', bones=['coeur'])

    # --- degats (0,5 s) : encaisse, le buste recule, la tete se tourne
    a = m.anim('degats', 0.5, 'once')
    choc = M(garde, {'torse': (-14, 10, 0), 'tete': (-10, -16, 0), 'bras_droit': (-20, 0, 20), 'bras_gauche': (-14, 0, -24), 'corps': (-4, 0, 0)})
    P(a, [(0, garde), (0.1, choc, L), (0.25, M(choc, {'torse': (4, 0, 0)})), (0.5, garde)], bones=ALL)
    P(a, [(0, {'coeur': SC(1)}), (0.1, {'coeur': SC(0.6)}, L), (0.3, {'coeur': SC(1.2)}), (0.5, {'coeur': SC(1)})], 'scale', bones=['coeur'])
    hide(a, 0.5)

    # --- mort (2,2 s, figee) : le coeur s'eteint, il tombe a genoux, puis s'abat face contre terre, bras ecartes
    a = m.anim('mort', 2.2, 'hold')
    genoux = M(garde, {'cuisse_droite': (-80, 0, 0), 'jambe_droite': (90, 0, 0), 'cuisse_gauche': (-80, 0, 0), 'jambe_gauche': (90, 0, 0),
                       'torse': (10, 0, 0), 'bras_droit': (-10, 0, 20), 'bras_gauche': (-10, 0, -20), 'tete': (20, 0, 0)})
    face = M(genoux, {'corps': (80, 0, 0), 'torse': (6, 0, 0), 'bras_droit': (150, 0, 40), 'bras_gauche': (150, 0, -40), 'tete': (-10, 20, 0),
                      'cuisse_droite': (60, 0, 0), 'cuisse_gauche': (60, 0, 0), 'jambe_droite': (-40, 0, 0), 'jambe_gauche': (-40, 0, 0)})
    P(a, [(0, garde), (0.3, M(garde, {'torse': (-20, 0, 0), 'tete': (-30, 0, 0)})), (0.8, genoux, L), (0.95, M(genoux, {'torse': (6, 0, 0)})),
          (1.25, genoux), (1.75, face, L), (1.9, M(face, {'corps': (-4, 0, 0)})), (2.2, face)], bones=ALL)
    P(a, [(0, {}), (0.8, {'corps': (0, -14, 0)}, L), (1.25, {'corps': (0, -14, 0)}), (1.75, {'corps': (0, -24, -10)}, L), (2.2, {'corps': (0, -24, -10)})],
      'position', bones=['corps'])
    P(a, [(0, {'coeur': SC(1)}), (0.3, {'coeur': SC(1.5)}), (1.0, {'coeur': SC(0.4)}), (2.2, {'coeur': SC(0.05)})], 'scale', bones=['coeur'])
    hide(a, 2.2)
