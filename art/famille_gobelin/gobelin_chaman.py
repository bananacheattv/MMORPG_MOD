# -*- coding: utf-8 -*-
"""Gobelin chaman : le sorcier de la tribu, vieux et voute. Coiffe de cornes et de plumes, collier d'os, robe en
lambeaux, peintures jaunes, baton surmonte d'un crane aux orbites electriques (couleur d'effet : foudre jaune).
Portee MOYENNE/LONGUE, SORTS : eclair qui tombe du ciel sur une zone marquee, totem de foudre (frappe les ennemis
proches, soigne les gobelins), trois orbes electriques qui poursuivent leur cible."""
import entity_kit as ek
from entity_kit import pal, border
from style import (CUIR, CUIR_SOMBRE, OS, BOIS, P_OS, Mat, glow_mat, stitches, wraps, warpaint)
import corps
from corps import P, M, SC

KEY = 'gobelin_chaman'
TITLE = 'Gobelin chaman'
CLS = 'GobelinChaman'
ENTITY_CLASS = 'GobelinChamanEntity'
VISIBLE_BOX = (1.0, 1.6, 0)
VIEW_SCALE = 5.5
SHEET_SCALE = 3.2
GIF_SCALE = 3.2
FRAPPES = {'eclair': 0.75, 'totem': 0.7, 'orbes': 0.7}

P_FOUDRE = pal('#5a3a06', '#9a6a0c', '#d8a01a', '#ffd84a', '#fff08a', '#fffbe0')
FOUDRE = glow_mat(P_FOUDRE)
JAUNE_GUERRE = (214, 170, 30)
ROBE = Mat(pal('#1e2414', '#2a321c', '#384226', '#485432', '#5a683e'), level=0.5, noise=0.32, scale=(1.5, 3), grad=0.25, rim=0.1)
PLUME = Mat(pal('#3a1210', '#5a1a16', '#7e2a1e', '#a8442c', '#cc6a3e'), level=0.55, noise=0.3, scale=(1, 3), grad=0.3, rim=0.2)


def sockets(f):
    """Crane du baton : orbites et rictus lumineux sur la face avant."""
    if f.name != 'north':
        return
    cx = f.w // 2
    for dx in (-2, 1):
        for x in range(cx + dx, cx + dx + 1 + 1):
            for y in range(1, 3):
                if 0 <= x < f.w and y < f.h:
                    f.px(x, y, P_FOUDRE[4], glow=True)
    for x in range(1, f.w - 1):
        if f.h - 1 >= 0 and x % 2 == 0:
            f.px(x, f.h - 1, P_FOUDRE[3], glow=True)


def runes(f):
    """Runes gravees qui brillent le long du baton."""
    if not f.side:
        return
    for y in range(3, f.h, 7):
        f.px(f.w // 2, y, P_FOUDRE[2], glow=True)


def beads(f):
    """Collier : perles d'os et dents."""
    if not f.side:
        return
    for x in range(f.w):
        f.px(x, f.h - 1, P_OS[3] if x % 2 else P_OS[1])


def build():
    rest = {'bras_droit': (10, 0, 10), 'avant_bras_droit': (30, 0, 0), 'bras_gauche': (6, 0, -10), 'avant_bras_gauche': (30, 0, 0),
            'oreille_droite': (0, -20, 0), 'oreille_gauche': (0, 20, 0), 'tete': (18, 0, 0), 'machoire': (6, 0, 0)}
    m = corps.body(ek.Model(KEY, TITLE), rest=rest, war=JAUNE_GUERRE, ears=1.1, hunch=-18)
    # coiffe : bandeau, cornes recourbees et plumes rouges
    m.cube('tete', 'bandeau', (-6.5, 32, -9.5), (13, 2, 11), CUIR, inflate=0.2, deco={'sides': [stitches]})
    for sx in (1, -1):
        s = 'd' if sx > 0 else 'g'
        cr = m.bone(f'corne_{s}', (5 * sx, 34, -4), 'tete', rot=(-20, 0, -30 * sx))
        m.cube(cr, f'corne_{s}_base', (4 * sx - 1, 34, -5), (2, 4, 2), OS, share='corne_base', mirror=sx < 0)
        m.cube(cr, f'corne_{s}_milieu', (4 * sx - 1 + sx, 37, -5), (2, 3, 2), OS, inflate=-0.15, share='corne_milieu', mirror=sx < 0)
        m.cube(cr, f'corne_{s}_pointe', (4 * sx - 0.5 + 2 * sx, 39, -4.5), (1, 3, 1), OS, share='corne_pointe', mirror=sx < 0)
    for i, (x, rz) in enumerate(((-2.5, 12), (0, 0), (2.5, -12))):
        pl = m.bone(f'plume_{i}', (x, 34, 2), 'tete', rot=(-30, 0, rz))
        m.cube(pl, f'plume_{i}_c', (x - 0.5, 34, 1.5), (1, 9, 2), PLUME, inflate=-0.1, share='plume')
    # collier d'os, robe en lambeaux, ceinture de gris-gris
    m.cube('torse', 'collier', (-6.5, 22, -5.3), (13, 3, 10), CUIR_SOMBRE, inflate=0.15, deco={'*': [beads]})
    m.cube('torse', 'croc', (-1, 19.5, -6), (2, 3, 1), OS)
    m.cube('torse', 'robe_haut', (-6.5, 15, -4.8), (13, 7, 9), ROBE, inflate=0.2, deco={'sides': [border((24, 30, 16), 'b')]})
    m.cube('bassin', 'robe_bas', (-6.8, 4, -4.8), (14, 9, 10), ROBE, inflate=0.1, deco={'sides': [ek.tatter(4, seed=3.3)]})
    m.cube('bassin', 'ceinture', (-6.8, 12, -5), (14, 2, 10), CUIR, inflate=0.15)
    m.cube('bassin', 'grigri', (3, 8, -6), (2, 4, 1), OS)
    m.cube('bassin', 'bourse', (-5, 9, -6), (3, 3, 2), CUIR, deco={'*': [border((40, 26, 16), 't')]})
    m.cube('avant_bras_gauche', 'bracelet', (-10, 12, -3), (4, 2, 4), OS, inflate=0.15)

    # baton tenu dans la main droite, devant le poing ; os 'baton' a la main, redresse pour etre vertical au repos
    bt = m.bone('baton', (8, 8.5, -3.5), 'main_droite', rot=(-22, 0, -10))
    m.cube(bt, 'baton_hampe', (7.5, -2, -4), (1, 32, 1), BOIS, inflate=0.15, deco={'*': [runes]})
    m.cube(bt, 'baton_bandes', (7.5, 7, -4), (1, 4, 1), CUIR, inflate=0.35, deco={'sides': [wraps]})
    m.cube(bt, 'baton_crane', (6, 30, -5.5), (4, 4, 4), OS, deco={'*': [sockets]})
    m.cube(bt, 'baton_machoire', (6.5, 29, -5.5), (3, 1, 3), OS)
    m.cube(bt, 'baton_corne_d', (10, 32, -4), (2, 1, 1), OS, share='baton_corne')
    m.cube(bt, 'baton_corne_g', (4, 32, -4), (2, 1, 1), OS, share='baton_corne', mirror=True)
    m.cube(bt, 'baton_coeur', (7.5, 34.5, -4), (1, 1, 1), FOUDRE, inflate=0.3)
    return m


COLORS = {'racine': 0, 'bassin': 3, 'torse': 1, 'tete': 2, 'bras_droit': 4, 'bras_gauche': 4, 'jambe_droite': 6, 'jambe_gauche': 6,
          'baton': 7}


def animations(m):
    L = 'linear'
    corps.repos(m, 2.6, extra={'torse': (3, 0, 0), 'baton': (-3, 0, 0), 'bras_gauche': (6, 0, -6)}, extra_bones=['baton'])
    corps.course(m, 0.6, leg=26, lean=-14, bob=0.9, arms=False,
                 extra={'bras_droit': (20, 0, 8), 'avant_bras_droit': (10, 0, 0), 'baton': (-25, 0, 0),
                        'bras_gauche': (-20, 0, -14), 'avant_bras_gauche': (20, 0, 0)})

    # --- eclair (1,2 s, frappe 0,75) : leve le baton au ciel en tremblant, puis l'abat vers la cible
    a = m.anim('eclair', 1.2, 'once')
    leve = {'torse': (22, 0, 0), 'tete': (-24, 0, 0), 'machoire': (-22, 0, 0), 'bras_droit': (150, 0, 6), 'avant_bras_droit': (-30, 0, 0),
            'baton': (-140, 0, 0), 'bras_gauche': (60, 0, -40), 'avant_bras_gauche': (-10, 0, 0),
            'oreille_droite': (0, 0, 20), 'oreille_gauche': (0, 0, -20)}
    tremble = M(leve, {'torse': (2, 0, 3), 'bras_droit': (4, 0, -4), 'tete': (-2, 4, 0)})
    abat = {'torse': (-10, 0, 0), 'tete': (6, 0, 0), 'machoire': (-26, 0, 0), 'bras_droit': (80, 0, 6), 'avant_bras_droit': (-20, 0, 0),
            'baton': (-80, 0, 0), 'bras_gauche': (-20, 0, -30), 'jambe_droite': (-14, 0, 0), 'jambe_gauche': (14, 0, 0)}
    P(a, [(0, {}), (0.35, leve), (0.5, tremble), (0.6, leve), (0.68, tremble), (0.75, abat, L), (0.95, abat), (1.2, {})])

    # --- totem (1,4 s, frappe 0,7) : souleve le baton a deux mains et le plante devant lui, puis psalmodie
    a = m.anim('totem', 1.4, 'once')
    souleve = {'torse': (14, 0, 0), 'tete': (-10, 0, 0), 'bras_droit': (110, 0, 0), 'avant_bras_droit': (-10, 0, 0), 'baton': (-116, 0, 0),
               'bras_gauche': (110, 0, 0), 'avant_bras_gauche': (-10, 0, 0)}
    plante = M(ek.crouch(3.0, 4), {'torse': (-30, 0, 0), 'tete': (20, 0, 0), 'machoire': (-20, 0, 0), 'bras_droit': (60, 0, 0),
                                  'avant_bras_droit': (-10, 0, 0), 'baton': (-20, 0, 0), 'bras_gauche': (60, 0, 0), 'avant_bras_gauche': (-10, 0, 0)})
    chant = M(plante, {'machoire': (14, 0, 0), 'tete': (-6, 8, 0)})
    P(a, [(0, {}), (0.45, souleve), (0.7, plante, L), (0.9, chant), (1.05, plante), (1.4, {})])
    P(a, [(0, {}), (0.45, {'bassin': (0, 0.5, 0)}), (0.7, {'bassin': (0, -3, 0)}, L), (1.05, {'bassin': (0, -3, 0)}), (1.4, {})], 'position',
      bones=['bassin'])

    # --- orbes (1,5 s, frappe 0,7) : bras gauche leve qui fait tourner l'energie, puis trois poussees de la paume
    a = m.anim('orbes', 1.5, 'once')
    conjure = {'torse': (10, -14, 0), 'tete': (-8, 10, 0), 'bras_gauche': (150, 0, -30), 'avant_bras_gauche': (-30, 0, 0),
               'bras_droit': (40, 0, 10), 'baton': (-46, 0, 0), 'machoire': (-14, 0, 0)}
    conjure2 = M(conjure, {'bras_gauche': (0, 30, 10), 'torse': (2, 4, 0)})
    pousse = {'torse': (-8, 16, 0), 'tete': (6, -10, 0), 'bras_gauche': (90, -20, 0), 'avant_bras_gauche': (-10, 0, 0),
              'bras_droit': (30, 0, 10), 'baton': (-20, 0, 0), 'machoire': (-22, 0, 0)}
    retrait = M(pousse, {'bras_gauche': (-20, 0, 0), 'avant_bras_gauche': (50, 0, 0), 'torse': (4, -6, 0)})
    P(a, [(0, {}), (0.3, conjure), (0.5, conjure2), (0.62, conjure), (0.7, pousse, L), (0.8, retrait), (0.9, pousse, L), (1.0, retrait),
          (1.1, pousse, L), (1.25, retrait), (1.5, {})])

    corps.degats(m, 0.4)
    corps.mort(m, 1.6, drop={'baton': (40, 0, 40)})


NOMS = ('Gobelin chaman', 'Goblin Shaman')
SONS = {
    'incantation': (2, 'Le gobelin chaman psalmodie', 'Goblin Shaman chants'),
    'eclair': (1, 'La foudre tombe', 'Lightning strikes'),
    'totem': (1, 'Un totem de foudre se dresse', 'Lightning totem rises'),
    'decharge': (2, 'Le totem crépite', 'Totem zaps'),
    'orbe': (1, 'Un orbe électrique part', 'Lightning orb flies'),
    'explosion': (1, 'Un orbe éclate', 'Orb bursts'),
    'cri': (2, 'Le gobelin chaman est blessé', 'Goblin Shaman hurts'),
    'mort': (1, 'Le gobelin chaman meurt', 'Goblin Shaman dies'),
    'ambiance': (2, 'Le gobelin chaman marmonne', 'Goblin Shaman mutters'),
}
