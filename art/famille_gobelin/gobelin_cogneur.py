# -*- coding: utf-8 -*-
"""Gobelin cogneur : la brute de la tribu. Trapu, casque de fer cabosse a cornes d'os, epauliere rouillee, plastron de
cuir cousu, collier de crocs ; enorme massue cloutee fendue de braises lumineuses (couleur d'effet : braise orange).
Portee COURTE : coup de massue (cone devant lui), tourbillon (cercle autour de lui), bond ecrasant (saute sur une
cible a 4-9 blocs, onde de choc a l'atterrissage)."""
import entity_kit as ek
from entity_kit import pal, Mat, stamp, border, rivets
from style import (PEAU, CUIR, CUIR_SOMBRE, FER, FER_ROUILLE, OS, BOIS, P_FER, P_CUIR, P_OS, glow_mat, stitches, wraps, teeth_band)
import corps
from corps import P, M, SC

KEY = 'gobelin_cogneur'
TITLE = 'Gobelin cogneur'
CLS = 'GobelinCogneur'
ENTITY_CLASS = 'GobelinCogneurEntity'
VISIBLE_BOX = (1.2, 1.4, 0)
VIEW_SCALE = 6.0
SHEET_SCALE = 3.5
GIF_SCALE = 3.5
FRAPPES = {'coup': 0.55, 'tourbillon': 0.6, 'bond': 0.85}

P_BRAISE = pal('#5a1606', '#8f2a08', '#c9480e', '#f47a1c', '#ffb14a', '#ffe09a')
BRAISE = glow_mat(P_BRAISE)


def nails(f):
    """Clous de fer plantes dans le bois + fentes de braise lumineuse."""
    for y in range(1, f.h - 1, 3):
        for x in range(1 + (y // 3) % 2, f.w - 1, 3):
            f.px(x, y, P_FER[4])
            f.px(x, y + 1, P_FER[1])
    if f.side:
        for y in range(f.h):
            x = (y * 2 + f.w // 3) % max(1, f.w)
            if y % 5 in (1, 2):
                f.px(x, y, P_BRAISE[4], glow=True)
                if x + 1 < f.w:
                    f.px(x + 1, y, P_BRAISE[3], glow=True)


def build():
    rest = {'avant_bras_droit': (42, 0, 0), 'main_droite': (0, 0, 0), 'bras_droit': (8, 0, 10)}
    m = corps.body(ek.Model(KEY, TITLE), rest=rest)
    # casque cabosse a cornes d'os
    m.cube('tete', 'casque', (-6.5, 33, -9.5), (13, 4, 11), FER_ROUILLE, inflate=0.2,
           deco={'sides': [rivets(P_FER[5], P_FER[0], every=3, rows=('b',))]})
    m.cube('tete', 'casque_crete', (-1, 37, -9), (2, 2, 9), FER)
    m.cube('tete', 'nasal', (-1, 29, -10.6), (2, 5, 1), FER)
    for sx, side in ((1, 'd'), (-1, 'g')):
        b = m.bone(f'corne_{side}', (6 * sx, 35, -4), 'tete', rot=(0, 0, -35 * sx))
        m.cube(b, f'corne_{side}_base', (6 * sx - 1 + (0 if sx > 0 else -2), 34, -5), (3, 3, 3), OS, share='corne_base')
        m.cube(b, f'corne_{side}_pointe', (6 * sx + (2 if sx > 0 else -4), 35, -4.5), (2, 5, 2), OS, share='corne_pointe')
    # plastron cousu, sangle, collier de crocs, ceinture a boucle d'os
    m.cube('torse', 'plastron', (-6.5, 16, -5.2), (13, 8, 1), CUIR, deco={'*': [stitches]})
    m.cube('torse', 'sangle', (-6.5, 15, 4.3), (13, 10, 1), CUIR_SOMBRE, deco={'sides': [stitches]})
    m.cube('torse', 'collier', (-5, 23.5, -5.5), (10, 3, 1), CUIR_SOMBRE, deco={'north': [teeth_band]})
    m.cube('bassin', 'ceinture', (-6.5, 13, -4.5), (13, 2, 9), CUIR_SOMBRE, inflate=0.1)
    m.cube('bassin', 'boucle', (-1.5, 12.5, -5.2), (3, 3, 1), OS, deco={'north': [stamp(['k.k', '...', '.k.'], {'k': (50, 40, 30)})]})
    # epauliere rouillee a pointes (gauche), brassard (droit)
    m.cube('bras_gauche', 'epauliere', (-11, 22, -4), (6, 4, 7), FER_ROUILLE, inflate=0.2, deco={'sides': [rivets(P_FER[5], P_FER[0], rows=('b',))]})
    for i, z in enumerate((-3, 0.5)):
        m.cube('bras_gauche', f'epauliere_pointe_{i}', (-9.5, 26, z), (1, 2, 1), OS, share='petite_pointe')
    m.cube('avant_bras_droit', 'brassard', (6, 13, -3), (4, 4, 4), CUIR, inflate=0.2, deco={'sides': [wraps]})
    # massue cloutee fendue de braises
    cl = m.bone('massue', (8, 8.5, -1), 'main_droite', rot=(30, 0, 0))
    m.cube(cl, 'manche', (7, 7.5, -12), (2, 2, 15), BOIS, deco={'sides': [wraps]})
    m.cube(cl, 'pommeau', (6.5, 7, 3), (3, 3, 2), FER)
    m.cube(cl, 'tete_massue', (5, 5.5, -23), (6, 6, 11), BOIS, deco={'*': [nails]})
    m.cube(cl, 'bout_massue', (5.5, 6, -24), (5, 5, 1), BOIS, deco={'*': [nails]})
    m.cube(cl, 'cercle_fer', (4.5, 5, -15), (7, 7, 2), FER, deco={'sides': [rivets(P_FER[5], P_FER[0], every=2, rows=('t',))]})
    for i, (x, y, z) in enumerate(((11, 7.5, -21), (11, 7.5, -17), (4, 7.5, -19), (7.5, 11.5, -21), (7.5, 4.5, -18.5), (4, 7.5, -22))):
        m.cube(cl, f'pique_{i}', (x, y, z), (1, 1, 1), FER, share='pique')
    m.cube(cl, 'braise_coeur', (6.5, 7, -22.6), (3, 3, 1), BRAISE)
    return m


COLORS = {'racine': 0, 'bassin': 3, 'torse': 1, 'tete': 2, 'bras_droit': 4, 'bras_gauche': 4, 'jambe_droite': 6, 'jambe_gauche': 6,
          'massue': 7}


def animations(m):
    L = 'linear'
    corps.repos(m, 2.6, extra={'massue': (4, 0, 0)}, extra_bones=['massue'])
    corps.course(m, 0.62, leg=30, arm=22, lean=-12, extra={'bras_droit': (10, 0, 0)})

    # --- coup (1,1 s, frappe 0,55) : massue levee au-dessus de la tete, s'abat devant lui en se penchant
    a = m.anim('coup', 1.1, 'once')
    leve = {'torse': (14, 6, 0), 'tete': (-8, -4, 0), 'bras_droit': (150, 0, 4), 'avant_bras_droit': (-30, 0, 0), 'massue': (-20, 0, 0),
            'bras_gauche': (30, 0, -30), 'machoire': (-16, 0, 0), 'jambe_droite': (-10, 0, 0), 'jambe_gauche': (14, 0, 0),
            'oreille_droite': (0, 0, 14), 'oreille_gauche': (0, 0, -14)}
    abat = {'torse': (-30, -4, 0), 'tete': (18, 0, 0), 'bras_droit': (20, 0, 0), 'avant_bras_droit': (-40, 0, 0), 'massue': (20, 0, 0),
            'bras_gauche': (-20, 0, -20), 'machoire': (-24, 0, 0), 'jambe_droite': (24, 0, 0), 'jambe_gauche': (-18, 0, 0),
            'tibia_droit': (-24, 0, 0), 'pied_droit': (0, 0, 0), 'oreille_droite': (0, 0, -16), 'oreille_gauche': (0, 0, 16), 'pagne': (-20, 0, 0)}
    P(a, [(0, {}), (0.4, leve), (0.47, leve, L), (0.55, abat, L), (0.62, M(abat, {'torse': (4, 0, 0)}), L), (0.8, abat), (1.1, {})])
    P(a, [(0, {}), (0.4, {'bassin': (0, 0.8, 0)}), (0.55, {'bassin': (0, -2.2, -1.5)}, L), (0.8, {'bassin': (0, -2.2, -1.5)}), (1.1, {})],
      'position', bones=['bassin'])

    # --- tourbillon (1,6 s, coups de 0,6 a 1,2) : se ramasse, bras tendus, deux tours sur lui-meme
    a = m.anim('tourbillon', 1.6, 'once')
    ramasse = M(ek.crouch(2.5, 6), {'torse': (-14, -40, 0), 'tete': (6, 30, 0), 'bras_droit': (30, -60, 70), 'avant_bras_droit': (-35, 0, 0),
                                   'massue': (-30, 0, 0), 'bras_gauche': (10, 0, -50), 'machoire': (-10, 0, 0)})
    tourne = M(ek.crouch(1.5, 8), {'torse': (-8, 20, 0), 'tete': (4, -16, 0), 'bras_droit': (10, 0, 80), 'avant_bras_droit': (-38, 0, 0),
                                  'massue': (-40, 0, 0), 'bras_gauche': (0, 0, -80), 'machoire': (-22, 0, 0),
                                  'oreille_droite': (0, -20, -10), 'oreille_gauche': (0, 20, 10), 'pagne': (-30, 0, 0)})
    P(a, [(0, {}), (0.45, ramasse), (0.55, ramasse, L), (0.65, tourne, L), (1.2, tourne), (1.6, {})])
    a.rot('racine', [(0, 0, 0, 0, L), (0.45, 0, -30, 0, L), (0.55, 0, -30, 0, L), (1.2, 0, 700, 0, L), (1.32, 0, 720, 0, L), (1.6, 0, 720, 0, L)])
    P(a, [(0, {}), (0.45, {'bassin': (0, -2.5, 0)}), (1.2, {'bassin': (0, -1.5, 0)}), (1.6, {})], 'position', bones=['bassin'])

    # --- bond (1,5 s, atterrissage 0,85) : s'accroupit, saute massue levee, s'ecrase massue en avant, onde de choc
    a = m.anim('bond', 1.5, 'once')
    accroupi = M(ek.crouch(4.5, 4), {'torse': (-24, 0, 0), 'tete': (16, 0, 0), 'bras_droit': (-30, 0, 20), 'bras_gauche': (-30, 0, -20),
                                    'machoire': (-8, 0, 0), 'oreille_droite': (0, 0, -16), 'oreille_gauche': (0, 0, 16)})
    envol = {'torse': (16, 0, 0), 'tete': (-10, 0, 0), 'bras_droit': (170, 0, 6), 'avant_bras_droit': (-30, 0, 0), 'massue': (-30, 0, 0),
             'bras_gauche': (150, 0, -10), 'jambe_droite': (-14, 0, 0), 'jambe_gauche': (20, 0, 0), 'tibia_droit': (-10, 0, 0),
             'tibia_gauche': (-30, 0, 0), 'pied_droit': (30, 0, 0), 'pied_gauche': (20, 0, 0), 'machoire': (-26, 0, 0),
             'oreille_droite': (0, 0, 24), 'oreille_gauche': (0, 0, -24), 'pagne': (24, 0, 0)}
    groupe = M(envol, {'jambe_droite': (60, 0, 0), 'jambe_gauche': (50, 0, 0), 'tibia_droit': (-70, 0, 0), 'tibia_gauche': (-50, 0, 0),
                       'torse': (6, 0, 0)})
    impact = M(ek.crouch(5.0, 6), {'torse': (-34, 0, 0), 'tete': (22, 0, 0), 'bras_droit': (10, 0, 0), 'avant_bras_droit': (-40, 0, 0),
                                  'massue': (26, 0, 0), 'bras_gauche': (-10, 0, -40), 'machoire': (-28, 0, 0),
                                  'oreille_droite': (0, 0, -24), 'oreille_gauche': (0, 0, 24), 'pagne': (-24, 0, 0)})
    P(a, [(0, {}), (0.3, accroupi), (0.38, envol, L), (0.6, groupe), (0.78, M(groupe, {'bras_droit': (-30, 0, 0)})), (0.85, impact, L),
          (0.92, M(impact, {'torse': (4, 0, 0)}), L), (1.15, impact), (1.5, {})])
    P(a, [(0, {}), (0.3, {'bassin': (0, -4.5, 0)}), (0.38, {'bassin': (0, 1.5, 0)}, L), (0.6, {'racine': (0, 10, 0)}),
          (0.85, {'bassin': (0, -5, -1)}, L), (1.15, {'bassin': (0, -5, -1)}), (1.5, {})], 'position', bones=['bassin', 'racine'])

    corps.degats(m, 0.45, extra={'massue': (-10, 0, 0)})
    corps.mort(m, 1.6, drop={'massue': (40, 30, 0), 'avant_bras_droit': (-30, 0, 0)})


NOMS = ('Gobelin cogneur', 'Goblin Basher')
# nom du son : (variantes, sous-titre fr, sous-titre en)
SONS = {
    'coup': (1, 'Le gobelin cogneur abat sa massue', 'Goblin Basher swings'),
    'impact': (2, 'La massue frappe le sol', 'Club smashes'),
    'tourbillon': (1, 'Le gobelin cogneur tournoie', 'Goblin Basher spins'),
    'bond': (1, 'Le gobelin cogneur bondit', 'Goblin Basher leaps'),
    'atterrissage': (1, 'Le sol tremble', 'Ground shakes'),
    'cri': (2, 'Le gobelin cogneur est blessé', 'Goblin Basher hurts'),
    'mort': (1, 'Le gobelin cogneur meurt', 'Goblin Basher dies'),
    'ambiance': (2, 'Le gobelin cogneur ricane', 'Goblin Basher cackles'),
}
