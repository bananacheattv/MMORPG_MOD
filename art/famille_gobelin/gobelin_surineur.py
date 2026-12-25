# -*- coding: utf-8 -*-
"""Gobelin surineur : l'assassin de la tribu. Capuche de cuir noir, foulard violet sur le nez, bandouliere de couteaux,
deux dagues courbes enduites de poison violet lumineux (couleur d'effet : ombre violette).
Portee MOYENNE : volee de dagues en eventail (jusqu'a 12 blocs), ruee a travers sa cible (6 blocs), bombe fumigene
(nuage aveuglant, il disparait et reapparait dans le dos de sa cible pour la poignarder)."""
import entity_kit as ek
from entity_kit import pal, stamp, border
from style import (CUIR, CUIR_SOMBRE, FER, OS, TISSU, P_CUIR, P_FER, P_OS, Mat, glow_mat, stitches, wraps)
import corps
from corps import P, M, SC

KEY = 'gobelin_surineur'
TITLE = 'Gobelin surineur'
CLS = 'GobelinSurineur'
ENTITY_CLASS = 'GobelinSurineurEntity'
VISIBLE_BOX = (1.0, 1.3, 0)
VIEW_SCALE = 6.0
SHEET_SCALE = 3.5
GIF_SCALE = 3.5
FRAPPES = {'lancer': 0.5, 'ruee': 0.4, 'fumee': 0.45}

P_POISON = pal('#2a0c4a', '#4a1a80', '#7232c2', '#9a5cf0', '#c69aff', '#ecdcff')
POISON = glow_mat(P_POISON)
P_NOIR = pal('#0e0d12', '#18161e', '#22202a', '#2e2b38', '#3c3848')
NOIR = Mat(P_NOIR, level=0.5, noise=0.3, scale=(2, 3), grad=0.25, rim=0.15)
FOULARD = Mat(pal('#24103a', '#341852', '#46226a', '#5a2e84'), level=0.55, noise=0.3, scale=(1.5, 2), grad=0.2)
ACIER = Mat(pal('#3c3f46', '#555962', '#70757f', '#8f949e', '#b2b7c0', '#d4d8de'), level=0.6, noise=0.15, scale=(4, 1), grad=0.3, rim=0.2)


def blade(f):
    """Dague : fil lumineux violet (poison) sur le tranchant, dos d'acier."""
    if f.name in ('east', 'west'):
        for x in range(f.w):
            f.px(x, f.h - 1, P_POISON[4], glow=True)
            if x % 3 == 0:
                f.px(x, f.h - 2, P_POISON[3], glow=True)
    if f.name == 'down':
        for x in range(f.w):
            for y in range(f.h):
                f.px(x, y, P_POISON[3], glow=True)


def knives(f):
    """Bandouliere : couteaux glisses dans des passants."""
    if not f.side:
        return
    for x in range(1, f.w - 1, 2):
        for y in range(f.h):
            f.px(x, y, P_FER[4] if y < f.h - 1 else P_POISON[3], glow=y == f.h - 1)


def build():
    rest = {'avant_bras_droit': (38, 0, 0), 'avant_bras_gauche': (38, 0, 0), 'bras_droit': (6, 0, 14), 'bras_gauche': (6, 0, -14),
            'torse': (-18, 0, 0), 'tete': (14, 0, 0), 'jambe_droite': (-10, 0, 4), 'jambe_gauche': (-10, 0, -4),
            'tibia_droit': (-14, 0, 0), 'tibia_gauche': (-14, 0, 0), 'pied_droit': (24, 0, -4), 'pied_gauche': (24, 0, 4)}
    m = corps.body(ek.Model(KEY, TITLE), rest=rest, ears=1.15)
    # capuche (les oreilles sortent par deux fentes), foulard, bandouliere
    m.cube('tete', 'capuche', (-6.5, 32, -9.5), (13, 5, 11), NOIR, inflate=0.25, deco={'north': [border(P_NOIR[0], 'b')]})
    m.cube('tete', 'capuche_bord', (-6.5, 31.5, -10.3), (13, 2, 1), NOIR, deco={'north': [border(P_NOIR[0], 'b')]})
    for sx in (1, -1):
        m.cube('tete', f'capuche_cote_{"d" if sx > 0 else "g"}', (6.3 if sx > 0 else -7.3, 26, -8), (1, 7, 9), NOIR, share='capuche_cote')
    m.cube('tete', 'capuche_pointe', (-3, 34, 1), (6, 3, 4), NOIR)
    m.cube('tete', 'foulard', (-6.5, 26, -9.8), (13, 3, 4), FOULARD, inflate=0.15)
    m.cube('torse', 'cape', (-6.5, 16, 4.2), (13, 10, 1), NOIR, deco={'sides': [ek.tatter(3, seed=2.1)]})
    m.cube('torse', 'gilet', (-6.4, 17, -5), (13, 8, 1), CUIR_SOMBRE, deco={'*': [stitches]})
    sb = m.bone('bandouliere', (0, 20, 0), 'torse', rot=(0, 0, 35))
    m.cube(sb, 'bandouliere_sangle', (-1.5, 12, -5.6), (3, 16, 1), CUIR, deco={'*': [knives]})
    m.cube('bassin', 'ceinture', (-6.5, 13, -4.5), (13, 2, 9), CUIR_SOMBRE, inflate=0.1)
    m.cube('bassin', 'bourse', (4, 10, -5.5), (3, 3, 2), CUIR, deco={'*': [border(P_CUIR[0], 't')]})
    for side, sx in (('droite', 1), ('gauche', -1)):
        main = 'main_droite' if sx > 0 else 'main_gauche'
        dg = m.bone(f'dague_{side}', (8 * sx, 8.5, -1), main, rot=(20, 0, 0))
        m.cube(dg, f'dague_{side}_garde', (8 * sx - 1.5, 7.5, -4), (3, 2, 1), FER, share='dague_garde')
        m.cube(dg, f'dague_{side}_manche', (8 * sx - 0.5, 8, -3), (1, 1, 4), CUIR, share='dague_manche')
        m.cube(dg, f'dague_{side}_lame', (8 * sx - 0.5, 7.5, -12), (1, 2, 8), ACIER, deco={'*': [blade]}, share='dague_lame')
        m.cube(dg, f'dague_{side}_pointe', (8 * sx - 0.5, 8, -14), (1, 1, 2), POISON, share='dague_pointe')
        m.cube(f'avant_bras_{"droit" if sx > 0 else "gauche"}', f'brassard_{side}', (6 if sx > 0 else -10, 12, -3), (4, 5, 4), NOIR,
               inflate=0.15, deco={'sides': [wraps]}, share='brassard', mirror=sx < 0)
    return m


COLORS = {'racine': 0, 'bassin': 3, 'torse': 1, 'tete': 2, 'bras_droit': 4, 'bras_gauche': 4, 'jambe_droite': 6, 'jambe_gauche': 6,
          'dague_droite': 7, 'dague_gauche': 7}


def animations(m):
    L = 'linear'
    a = corps.repos(m, 1.6, extra={'torse': (2, 0, 0), 'dague_droite': (6, 0, 0), 'dague_gauche': (-6, 0, 0)},
                    extra_bones=['dague_droite', 'dague_gauche'])
    P(a, [(0, {}), (0.4, {'bassin': (0, -0.8, 0)}), (0.8, {}), (1.2, {'bassin': (0, -0.8, 0)}), (1.6, {})], 'position', bones=['bassin'])
    # course basse, bras tendus en arriere, dagues pointees vers l'arriere
    corps.course(m, 0.5, leg=36, lean=-14, bob=1.0, arms=False,
                 extra={'bras_droit': (-60, 0, 16), 'bras_gauche': (-60, 0, -16), 'avant_bras_droit': (-30, 0, 0), 'avant_bras_gauche': (-30, 0, 0)})

    # --- lancer (1,0 s, frappe 0,5) : bras croises sur la poitrine, puis les deux bras s'ouvrent et lancent en eventail
    a = m.anim('lancer', 1.0, 'once')
    arme = {'torse': (8, 0, 0), 'bras_droit': (60, 50, -30), 'bras_gauche': (60, -50, 30), 'avant_bras_droit': (40, 0, 0),
            'avant_bras_gauche': (40, 0, 0), 'dague_droite': (-30, 0, 0), 'dague_gauche': (-30, 0, 0), 'tete': (-6, 0, 0),
            'oreille_droite': (0, 0, 10), 'oreille_gauche': (0, 0, -10)}
    lance = {'torse': (-16, 0, 0), 'bras_droit': (95, -30, 30), 'bras_gauche': (95, 30, -30), 'avant_bras_droit': (-30, 0, 0),
             'avant_bras_gauche': (-30, 0, 0), 'dague_droite': (40, 0, 0), 'dague_gauche': (40, 0, 0), 'tete': (8, 0, 0),
             'machoire': (-16, 0, 0), 'jambe_droite': (16, 0, 0), 'jambe_gauche': (-10, 0, 0)}
    P(a, [(0, {}), (0.36, arme), (0.44, arme, L), (0.5, lance, L), (0.62, lance), (1.0, {})])
    P(a, [(0, {}), (0.4, {'dague_droite': SC(1.0)}), (0.5, {'dague_droite': SC(0.0), 'dague_gauche': SC(0.0)}, L),
          (0.8, {'dague_droite': SC(0.0), 'dague_gauche': SC(0.0)}), (0.9, {}), (1.0, {})], 'scale',
      bones=['dague_droite', 'dague_gauche'])

    # --- ruee (1,2 s, frappe 0,4, ruee 0,3 -> 0,65) : se tasse, puis fonce dagues croisees en X, frappe en cisaille
    a = m.anim('ruee', 1.2, 'once')
    tasse = M(ek.crouch(3.5, 4), {'torse': (-20, 0, 0), 'tete': (14, 0, 0), 'bras_droit': (-40, 0, 20), 'bras_gauche': (-40, 0, -20),
                                 'avant_bras_droit': (-20, 0, 0), 'avant_bras_gauche': (-20, 0, 0)})
    fonce = {'torse': (-30, 0, 0), 'tete': (22, 0, 0), 'bras_droit': (80, 30, 0), 'bras_gauche': (80, -30, 0), 'avant_bras_droit': (-10, 0, 0),
             'avant_bras_gauche': (-10, 0, 0), 'dague_droite': (30, 0, 0), 'dague_gauche': (30, 0, 0), 'jambe_droite': (40, 0, 0),
             'jambe_gauche': (-50, 0, 0), 'tibia_droit': (-30, 0, 0), 'tibia_gauche': (-10, 0, 0), 'pagne': (-30, 0, 0),
             'oreille_droite': (0, -30, -20), 'oreille_gauche': (0, 30, 20)}
    cisaille = M(fonce, {'bras_droit': (-10, -70, 0), 'bras_gauche': (-10, 70, 0), 'torse': (6, 0, 0), 'machoire': (-20, 0, 0)})
    P(a, [(0, {}), (0.28, tasse), (0.34, fonce, L), (0.4, cisaille, L), (0.65, cisaille), (0.8, M(tasse, {'torse': (10, 0, 0)})), (1.2, {})])
    P(a, [(0, {}), (0.28, {'bassin': (0, -3.5, 0)}), (0.34, {'bassin': (0, -1.5, 0)}, L), (0.65, {'bassin': (0, -1.5, 0)}),
          (0.8, {'bassin': (0, -3, 0)}), (1.2, {})], 'position', bones=['bassin'])

    # --- fumee (1,6 s, bombe au sol 0,45) : jette une bombe a ses pieds, se recroqueville (il disparait dans la fumee),
    #     reapparait (1,05 s) et poignarde des deux mains vers le bas (1,15 s)
    a = m.anim('fumee', 1.6, 'once')
    jette = {'torse': (-10, 0, 0), 'bras_droit': (40, 0, 10), 'avant_bras_droit': (10, 0, 0), 'tete': (10, 0, 0), 'machoire': (-14, 0, 0)}
    leve_bras = {'torse': (6, 0, 0), 'bras_droit': (120, 0, 10), 'avant_bras_droit': (-20, 0, 0), 'tete': (-4, 0, 0)}
    roule = M(ek.crouch(5.5, 6), {'torse': (-40, 0, 0), 'tete': (20, 0, 0), 'bras_droit': (-20, 0, 30), 'bras_gauche': (-20, 0, -30),
                                 'oreille_droite': (0, 0, -30), 'oreille_gauche': (0, 0, 30)})
    dague_haut = {'torse': (10, 0, 0), 'tete': (-6, 0, 0), 'bras_droit': (165, 0, 10), 'bras_gauche': (165, 0, -10), 'avant_bras_droit': (-20, 0, 0),
                  'avant_bras_gauche': (-20, 0, 0), 'dague_droite': (-100, 0, 0), 'dague_gauche': (-100, 0, 0), 'machoire': (-24, 0, 0)}
    plante = M(ek.crouch(3.0, 3), {'torse': (-36, 0, 0), 'tete': (18, 0, 0), 'bras_droit': (40, 0, 6), 'bras_gauche': (40, 0, -6),
                                  'avant_bras_droit': (-30, 0, 0), 'avant_bras_gauche': (-30, 0, 0), 'dague_droite': (-60, 0, 0),
                                  'dague_gauche': (-60, 0, 0), 'machoire': (-20, 0, 0)})
    P(a, [(0, {}), (0.3, leve_bras), (0.45, jette, L), (0.6, roule), (1.0, roule), (1.05, dague_haut, L), (1.15, plante, L), (1.3, plante), (1.6, {})])
    P(a, [(0, {}), (0.45, {'bassin': (0, 0, 0)}), (0.6, {'bassin': (0, -5.5, 0)}), (1.0, {'bassin': (0, -5.5, 0)}),
          (1.05, {'bassin': (0, 1, 0)}, L), (1.15, {'bassin': (0, -3, 0)}, L), (1.3, {'bassin': (0, -3, 0)}), (1.6, {})], 'position', bones=['bassin'])

    corps.degats(m, 0.4)
    corps.mort(m, 1.5, drop={'dague_droite': (60, 0, 0), 'dague_gauche': (-40, 30, 0)})


NOMS = ('Gobelin surineur', 'Goblin Cutthroat')
SONS = {
    'lancer': (1, 'Des dagues sifflent', 'Daggers whistle'),
    'impact': (2, 'Une dague se plante', 'Dagger sticks'),
    'ruee': (1, 'Le gobelin surineur fonce', 'Goblin Cutthroat dashes'),
    'entaille': (1, 'Des lames tranchent', 'Blades slash'),
    'fumee': (1, 'Une bombe fumigène éclate', 'Smoke bomb bursts'),
    'surprise': (1, 'Le gobelin surineur surgit', 'Goblin Cutthroat appears'),
    'cri': (2, 'Le gobelin surineur est blessé', 'Goblin Cutthroat hurts'),
    'mort': (1, 'Le gobelin surineur meurt', 'Goblin Cutthroat dies'),
    'ambiance': (2, 'Le gobelin surineur chuchote', 'Goblin Cutthroat whispers'),
}
