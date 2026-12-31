# -*- coding: utf-8 -*-
"""Valseur : deux invites du dernier bal, enlaces, qui n'ont jamais cesse de tourner. Lui en redingote noire, elle en
grande robe prune ; tous deux flottent au ras du parquet, visages de porcelaine et yeux d'ectoplasme.

Attaques : tourbillon (la valse s'emballe et fauche tout autour), reverence (ils saluent : une ronde de petales
spectraux s'etend au sol), elan (grand pas glisse a travers la proie)."""
import entity_kit as ek
from entity_kit import stamp
from style import (P_SPECTRE, P_NOIR, PRUNE, NOIR, BLANC, SPECTRE, PALE, OR, poser, S, hauteur)

KEY = 'valseur'
TITLE = 'Valseurs'
CLS = 'Valseur'
ENTITY_CLASS = 'ValseurEntity'
VISIBLE_BOX = (1.6, 2.2, 0)
VIEW_SCALE = 3.8
SHEET_SCALE = 2.6
GIF_SCALE = 2.6
NOMS = ('Valseurs', 'Waltzers')
SONS = {
    'pas': (4, 'Une étoffe glisse sur le parquet', 'Fabric glides over the floor'),
    'soupir': (2, 'Les Valseurs soupirent', 'The Waltzers sigh'),
    'tourne': (1, 'La valse s’emballe', 'The waltz spins faster'),
    'salut': (1, 'Les Valseurs saluent', 'The Waltzers bow'),
    'ronde': (1, 'Une ronde de pétales s’ouvre', 'A ring of petals opens'),
    'elan': (1, 'Les Valseurs s’élancent', 'The Waltzers sweep forward'),
    'touche': (1, 'Un froid traverse', 'A chill passes through'),
    'cri': (2, 'Les Valseurs gémissent', 'The Waltzers moan'),
    'mort': (1, 'La valse s’achève', 'The waltz ends'),
    'ambiance': (2, 'Un air de valse lointain', 'A distant waltz'),
}
FRAPPES = {'tourbillon': 0.6, 'reverence': 0.95, 'elan': 0.55}

C = {'K': P_NOIR[0], 'V': P_SPECTRE[5], 'v': P_SPECTRE[3]}
YEUX = stamp(['KK..KK', 'VK..KV', '......', '.KKKK.'], C, glow='Vv')


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('couple', (0, 14, 0), 'racine')
    # elle : robe a volants (cote gauche), buste, tete couronnee d'un chignon
    ro = m.bone('robe', (-4, 14, 0), co)
    m.cube(ro, 'jupon_haut', (-8, 10, -4), (8, 5, 8), PRUNE)
    m.cube(ro, 'jupon_milieu', (-10, 6, -6), (12, 4, 12), PRUNE)
    m.cube(ro, 'jupon_bas', (-12, 3, -8), (16, 3, 16), PRUNE)
    m.cube(ro, 'volant', (-13, 2, -9), (18, 1, 18), PALE)
    ch = m.bone('corps', (-4, 15, 0), co)
    m.cube(ch, 'corsage', (-7, 15, -3), (6, 8, 6), PRUNE)
    m.cube(ch, 'ceinture', (-7.5, 14.5, -3.5), (7, 2, 7), OR)
    m.cube(ch, 'gorge', (-6, 22, -2), (4, 2, 4), PALE)
    te = m.bone('tete', (-4, 24, 0), ch)
    m.cube(te, 'visage_f', (-7, 24, -3), (6, 6, 6), BLANC, deco={'north': [YEUX]})
    m.cube(te, 'cheveux_f', (-7.5, 28, -2.5), (7, 3, 6), NOIR)
    m.cube(te, 'chignon', (-6, 30, 0), (4, 3, 4), NOIR)
    m.cube(te, 'peigne', (-5.5, 31, -0.5), (3, 2, 1), OR)
    bf = m.bone('bras_fg', (-7, 22, 0), ch)
    m.cube(bf, 'bras_ext_f', (-9, 15, -1), (2, 8, 2), PALE)
    bfd = m.bone('bras_fd', (-1, 22, 0), ch)
    m.cube(bfd, 'bras_int_f', (-1.5, 16, -4), (2, 7, 2), PALE)
    # lui : redingote, jabot, haut-de-forme (cote droit), jambes qui s'effilent
    lui = m.bone('cavalier', (5, 15, 0), co)
    m.cube(lui, 'redingote', (1, 14, -3.5), (8, 10, 7), NOIR)
    m.cube(lui, 'jabot', (3.5, 18, -4), (3, 6, 1), BLANC)
    m.cube(lui, 'basques', (1.5, 8, 1), (7, 6, 3), NOIR)
    m.cube(lui, 'col', (3, 24, -2), (4, 1, 4), BLANC)
    tl = m.bone('tete_cavalier', (5, 25, 0), lui)
    m.cube(tl, 'visage_m', (2, 25, -3), (6, 6, 6), BLANC, deco={'north': [YEUX]})
    m.cube(tl, 'bord', (1, 31, -4), (8, 1, 8), NOIR)
    m.cube(tl, 'calotte', (2.5, 32, -2.5), (5, 6, 5), NOIR)
    m.cube(tl, 'ruban', (2, 32, -3), (6, 1, 6), PRUNE)
    bm = m.bone('bras_d', (9, 23, 0), lui)
    m.cube(bm, 'bras_ext_m', (8.5, 15, -1.5), (3, 9, 3), NOIR)
    m.cube(bm, 'gant_d', (8.5, 13, -1.5), (3, 3, 3), BLANC)
    bmg = m.bone('bras_g', (1, 22, -1), lui)
    m.cube(bmg, 'bras_int_m', (-0.5, 15, -5), (3, 8, 3), NOIR)
    for side, sx in (('d', 1), ('g', -1)):
        j = m.bone(f'jambe_{side}', (5 + 2 * sx, 14, 0), lui)
        m.cube(j, f'cuisse_{side}', (5 + 2 * sx - 1.5, 7, -1.5), (3, 7, 3), NOIR, share='cuisse')
        m.cube(j, f'vapeur_{side}', (5 + 2 * sx - 1, 3, -1), (2, 4, 2), SPECTRE, share='vapeur')
    return m


COLORS = {'racine': 0, 'couple': 1, 'robe': 2, 'corps': 3, 'tete': 4, 'cavalier': 5, 'tete_cavalier': 6}


def animations(m):
    M = ek.M
    L = 'linear'
    ALL = ['couple', 'robe', 'corps', 'tete', 'bras_fg', 'bras_fd', 'cavalier', 'tete_cavalier', 'bras_d', 'bras_g', 'jambe_d', 'jambe_g']
    P = poser(('corps', 'cavalier', 'tete', 'tete_cavalier'))
    garde = {'corps': (-4, 0, -4), 'tete': (-4, 0, -12), 'cavalier': (4, 0, 4), 'tete_cavalier': (6, 0, 10), 'bras_fg': (30, 0, -55),
             'bras_fd': (55, 0, 30), 'bras_d': (25, 0, 40), 'bras_g': (60, 0, -30)}

    a = m.anim('repos', 3.2, 'loop')                  # balancement de valse : un, deux, trois
    g = M(garde, {'couple': (0, 10, -4), 'robe': (0, 0, 4), 'jambe_d': (6, 0, 0)})
    d = M(garde, {'couple': (0, -10, 4), 'robe': (0, 0, -4), 'jambe_g': (6, 0, 0)})
    P(a, [(0, g), (0.8, garde), (1.6, d), (2.4, garde), (3.2, g)], bones=ALL)
    hauteur(P, a, 'couple', [(0, 1), (0.53, 2.2), (1.06, 1.2), (1.6, 1), (2.13, 2.2), (2.66, 1.2), (3.2, 1)])

    a = m.anim('marche', 1.6, 'loop')                  # ils avancent en tournant sur eux-memes
    P(a, [(t / 4 * 1.6, M(garde, {'couple': (6, -90 * t, 0), 'robe': (-8, 0, 6 if t % 2 else -6), 'jambe_d': (20 if t % 2 else -14, 0, 0),
                                  'jambe_g': (-14 if t % 2 else 20, 0, 0)}), L) for t in range(5)], bones=ALL)
    hauteur(P, a, 'couple', [(0, 1), (0.4, 2.5), (0.8, 1), (1.2, 2.5), (1.6, 1)])

    # tourbillon : se ramassent, puis trois tours rapides, bras ouverts
    a = m.anim('tourbillon', 1.7, 'once')
    elan = S(garde, {'couple': (0, -50, 0), 'corps': (8, 0, -8), 'cavalier': (10, 0, 8), 'robe': (0, 0, -8)})
    vol = S(garde, {'couple': (0, 0, 0), 'corps': (-16, 0, -14), 'tete': (-16, 0, -20), 'cavalier': (-12, 0, 14), 'bras_fg': (20, 0, -95),
                    'bras_d': (20, 0, 95), 'bras_fd': (70, 0, 20), 'jambe_d': (-30, 0, 8), 'jambe_g': (-40, 0, -8)})
    P(a, [(0, garde), (0.35, elan), (0.5, M(elan, {'couple': (0, -20, 0)}))] + [(0.6 + i * 0.1, M(vol, {'couple': (0, i * 120, 0)}), L) for i in range(9)]
      + [(1.5, M(vol, {'couple': (0, 1080, 0)})), (1.7, M(garde, {'couple': (0, 1080, 0)}))], bones=ALL)
    hauteur(P, a, 'couple', [(0, 1), (0.4, -1), (0.6, 4), (1.4, 4), (1.7, 1)])

    # reverence : ils se separent d'un pas et s'inclinent profondement
    a = m.anim('reverence', 1.9, 'once')
    leve = S(garde, {'corps': (-14, 0, -6), 'cavalier': (-10, 0, 6), 'bras_fg': (10, 0, -110), 'bras_d': (10, 0, 110), 'bras_fd': (90, 0, 0), 'bras_g': (90, 0, 0)})
    salut = S(garde, {'corps': (34, 0, -10), 'tete': (18, 0, -8), 'cavalier': (48, 0, 8), 'tete_cavalier': (14, 0, 6), 'bras_fg': (-30, 0, -60),
                      'bras_d': (-25, 0, 65), 'bras_fd': (20, 0, 20), 'bras_g': (20, 0, -20), 'jambe_d': (-20, 0, 0), 'jambe_g': (24, 0, 0)})
    P(a, [(0, garde), (0.55, leve), (0.75, M(leve, {'corps': (-4, 0, 0)})), (0.95, salut, L), (1.35, salut), (1.9, garde)], bones=ALL)
    hauteur(P, a, 'couple', [(0, 1), (0.55, 4), (0.95, -1.5), (1.35, -1.5), (1.9, 1)])

    # elan : recul cambre, puis grand pas glisse penche en avant
    a = m.anim('elan', 1.5, 'once')
    recul = S(garde, {'couple': (-14, 30, 0), 'corps': (-10, 0, -6), 'cavalier': (-8, 0, 6), 'jambe_d': (26, 0, 0), 'jambe_g': (-10, 0, 0)})
    glisse = S(garde, {'couple': (26, -20, 0), 'robe': (-22, 0, 0), 'corps': (14, 0, -10), 'cavalier': (20, 0, 10), 'bras_fg': (90, 0, -30),
                       'bras_d': (95, 0, 20), 'jambe_d': (-30, 0, 0), 'jambe_g': (-46, 0, 0)})
    P(a, [(0, garde), (0.4, recul), (0.55, glisse, L), (1.0, M(glisse, {'couple': (0, 40, 0)})), (1.5, garde)], bones=ALL)

    a = m.anim('degats', 0.5, 'once')
    choc = M(garde, {'couple': (-10, 16, 8), 'corps': (-12, 0, 8), 'cavalier': (-10, 0, -8), 'tete': (-10, 0, 10), 'tete_cavalier': (-10, 0, -10)})
    P(a, [(0, garde), (0.07, choc, L), (0.24, M(choc, {'couple': (6, -10, -4)})), (0.5, garde)], bones=ALL)

    # mort : la derniere mesure : un tour lent, puis ils s'affaissent l'un contre l'autre
    a = m.anim('mort', 2.6, 'hold')
    tour = S(garde, {'couple': (0, 200, 0), 'corps': (6, 0, -18), 'cavalier': (6, 0, 18)})
    fin = S(garde, {'couple': (8, 360, 0), 'corps': (20, 0, -34), 'tete': (24, 0, -20), 'cavalier': (20, 0, 32), 'tete_cavalier': (26, 0, 16),
                    'bras_fg': (6, 0, -10), 'bras_d': (6, 0, 10), 'bras_fd': (20, 0, 10), 'bras_g': (20, 0, -10), 'jambe_d': (-50, 0, 0),
                    'jambe_g': (-60, 0, 0)})
    P(a, [(0, garde), (0.9, tour), (1.7, fin), (2.6, fin)], bones=ALL)
    hauteur(P, a, 'couple', [(0, 1), (0.9, 4), (1.7, -7), (2.6, -8)])
