# -*- coding: utf-8 -*-
"""Mobs exclusifs des donjons (cinq par donjon), niveau « sound designer senior » : uniquement de vraies prises CC0
(Freesound, groupes mdj_* et geo_* de tools/fetch_freesound_cc0.py), 1 a 3 couches, voix jamais baissees de plus d'un ton et
demi. Les instants forts tombent la ou le jeu les attend (frappe des attaques : voir les classes des mobs).

Mine d'Amethyste
  Picassier (golem mineur) : vraie pioche sur la roche, vraie pierre qui se fend et tombe, vrai cristal qui tinte, vraie
  porte de pierre qui frotte pour la voix (un golem n'a pas de gorge), un vrai ours tres bas par-dessous dans le grondement.
"""
from engine import layer, lowshelf, lp, hp, swell, write
from fsbank import event, loudest, take


def T(g, sid, t, d, st=0.0, a=0.005, r=None):
    return take(g, sid, t, d, st, a, min(0.25, d / 3) if r is None else r)


# ------------------------------------------------------------------------------------------------ briques de la mine

def pick(st=0.0, d=0.6):
    return T('mdj_mine_pickaxe', 233630, 0.0, d, st, 0.001, 0.2)            # vraie pioche dans la roche


def pick_hit(st=0.0, d=0.35):
    return T('mdj_mine_pick_hit', 431019, 0.0, d, st, 0.001, 0.12)          # vrai coup sec sur la pierre


def chip(st=0.0):
    return T('geo_crystal_hit', 760566, 0.0, 0.2, st, 0.001, 0.07)          # vraie pioche sur cristal


def rock(st=0.0, d=0.7):
    return T('geo_rock_impact', 385938, 0.0, d, st, 0.002, 0.2)             # vraie pierre qui frappe


def thud(st=0.0, d=0.8):
    return T('geo_rock_impact', 319229, 0.0, d, st, 0.002, 0.25)            # vrai caillou qui tombe sur la terre


def stone(st=0.0, d=1.1):
    return T('geo_debris', 105287, 0.0, d, st, 0.002, 0.35)                 # vrai caillou lache, longue resonance


def crack(st=0.0, d=1.1, t=0.0):
    return T('mdj_mine_rock_crack', 489904, t, d, st, 0.003, 0.3)           # vraie roche qui se fend


def rubble(st=0.0, d=0.7, sid=232137, t=0.0):
    return T('mdj_mine_rubble', sid, t, d, st, 0.004, 0.25)                 # vrais gravats qui roulent


def slide(d=1.4, st=0.0, t=0.0):
    return T('geo_rockslide', 489646, t, d, st, 0.01, 0.4)                  # vrai eboulement


def quake(d=1.5, st=-2.0, t=1.0):
    return lp(T('geo_cave_rumble', 524307, t, d, st, 0.02, 0.6), 1100)      # vrai seisme dans une grotte


def glass(st=0.0, d=0.5):
    return T('geo_glass_break', 560767, 0.0, d, st, 0.002, 0.2)             # vrai verre qui casse


def ting(st=0.0, d=0.9):
    return T('geo_crystal_hit', 865789, 0.0, d, st, 0.001, 0.4)             # vrai verre frappe (resonance)


def swing(st=0.0, d=0.5):
    return T('mdj_mine_swing', 485279, 0.0, d, st, 0.003, 0.2)              # vrai baton qui fend l'air


def swoosh(st=0.0, d=0.9):
    return T('mdj_mine_swing', 475135, 0.0, d, st, 0.01, 0.3)


def door(d=1.2, st=0.0, t=1.0):
    return T('mdj_mine_grind', 578491, t, d, st, 0.05, 0.35)                # vraie lourde porte de pierre qui frotte


def grind(st=0.0, sid=743257):
    return T('mdj_mine_grind', sid, 0.0, 0.4, st, 0.01, 0.12)               # vraie pierre taillee


def bear(d=0.9, st=-1.0):
    return loudest('geo_bear_roar', 439441, d, st, 0.02, 0.25)              # vrai ours en colere


def step(i, st=-3.0):
    return event('mdj_mine_stone_steps', 813622, i, 0.4, st)                # vrai pas sur la pierre


def chain(d=0.5, st=0.0):
    return T('mdj_mine_chain', 536737, 0.0, d, st, 0.005, 0.15)             # vraie chaine


# ------------------------------------------------------------------------------------------------ Picassier

def picassier(rng):
    m = 'picassier'
    # pas (4) : pied de pierre : vrai pas sur la pierre, plus bas et plus sourd, un caillou qui roule sous le poids
    for v, st in enumerate([-3.0, -3.5, -2.5, -4.0]):
        x = layer((0, lowshelf(lp(step(2 + v, st), 2400), 110, 6), 0), (0.0, lp(thud(-4 - v * 0.5, 0.35), 1500), -9), (0.03, lp(rubble(2, 0.25, 398698), 4000), -16))
        write(m, f'pas{v + 1}', x, 'pas')

    # leve (2) : la pioche monte : le bois et le fer fendent l'air, la pierre de l'epaule frotte
    write(m, 'leve1', layer((0, swing(-3, 0.5), 0), (0.0, grind(-2), -8)), 'attaque')
    write(m, 'leve2', layer((0, swoosh(-2, 0.7), -2), (0.05, grind(-3, 743232), -9)), 'attaque')

    # coup (2) : le fer mord la roche, la pierre se fend, un eclat de cristal saute
    write(m, 'coup1', layer((0, pick(-2, 0.6), 0), (0.0, lowshelf(rock(-3, 0.6), 120, 5), -4), (0.02, chip(1), -12)), 'impact')
    write(m, 'coup2', layer((0, pick_hit(-2, 0.4), 0), (0.0, lowshelf(thud(-3, 0.6), 120, 5), -3), (0.04, rubble(0, 0.5), -12)), 'impact')

    # fendage : la pioche plantee de tout son poids, la roche se fend en long
    write(m, 'fendage', layer((0, pick(-3, 0.6), 0), (0.0, lowshelf(rock(-4, 0.7), 110, 6), -2), (0.05, crack(-1, 1.2), -4),
                              (0.1, quake(1.0, -2, 4.0), -10)), 'attaque')

    # cristaux (2) : une grappe de cristaux crève le sol : la pierre cede, le cristal tinte
    write(m, 'cristaux1', layer((0, crack(0, 0.45, 2.0), -2), (0.02, glass(2, 0.45), -6), (0.05, ting(-2, 0.8), -10)), 'detail')
    write(m, 'cristaux2', layer((0, rock(1, 0.4), -4), (0.0, glass(4, 0.4), -6), (0.06, chip(2), -8)), 'detail')

    # voute : le fer frappe la voute, la mine gronde, les premiers gravats tombent
    write(m, 'voute', layer((0, pick_hit(-1, 0.4), 0), (0.0, quake(1.8, -2, 2.0), -2), (0.25, rubble(-1, 1.0, 336023, 0.5), -6)), 'attaque')

    # rocher (3) : un rocher s'ecrase : pierre lourde, gravats, grondement court
    write(m, 'rocher1', layer((0, lowshelf(stone(-4, 1.1), 100, 6), 0), (0.02, rubble(-1, 0.7), -6)), 'impact')
    write(m, 'rocher2', layer((0, lowshelf(rock(-5, 0.7), 100, 6), 0), (0.01, crack(-2, 0.8, 1.0), -6), (0.03, rubble(0, 0.6, 336023, 2.0), -10)), 'impact')
    write(m, 'rocher3', layer((0, lowshelf(thud(-5, 0.8), 100, 6), 0), (0.0, stone(-2, 0.9), -5)), 'impact')

    # grondement (2) : la pierre frotte dans la gorge du golem, un ours tres bas par-dessous
    write(m, 'grondement1', layer((0, door(1.4, -1.5, 1.5), 0), (0.1, lp(bear(1.1, -1.5), 1800), -9)), 'voix')
    write(m, 'grondement2', layer((0, door(1.2, -1.0, 5.0), 0), (0.0, quake(1.2, -3, 9.0), -10)), 'voix')

    # cri (2) : la pierre se fend, grognement bref
    write(m, 'cri1', layer((0, crack(1, 0.5, 0.0), 0), (0.0, lp(bear(0.5, -1), 2200), -8)), 'voix')
    write(m, 'cri2', layer((0, rock(1, 0.4), -2), (0.0, door(0.5, -0.5, 8.0), -4)), 'voix')

    # mort (2,4 s) : la pierre gronde, il tombe a genoux (choc), puis s'eboule face contre terre, les cristaux se brisent
    x = layer((0, door(1.0, -1.5, 3.0), 0), (0.45, lowshelf(rock(-5, 0.7), 100, 6), -2), (1.1, slide(1.3, -2), -2),
              (1.15, glass(-2, 0.7), -9), (1.15, lowshelf(stone(-5, 1.0), 100, 6), -3))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : la pierre craque doucement, une chaine de la ceinture tinte, la lampe chuinte
    write(m, 'ambiance1', layer((0, lp(door(1.2, -2, 10.0), 2200), 0), (0.5, lp(rubble(2, 0.35, 398698), 3500), -10)), 'ambiance')
    write(m, 'ambiance2', layer((0, lp(grind(-3, 743232), 2500), -2), (0.3, lp(crack(-2, 0.7, 3.0), 2200), -6), (0.6, lp(chain(0.4, -2), 4000), -14)), 'ambiance')


MOBS = {'picassier': picassier}
