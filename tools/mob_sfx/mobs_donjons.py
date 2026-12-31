# -*- coding: utf-8 -*-
"""Mobs exclusifs des donjons (cinq par donjon), niveau « sound designer senior » : uniquement de vraies prises CC0
(Freesound, groupes mdj_* et geo_* de tools/fetch_freesound_cc0.py), 1 a 3 couches, voix jamais baissees de plus d'un ton et
demi. Les instants forts tombent la ou le jeu les attend (frappe des attaques : voir les classes des mobs).

Mine d'Amethyste
  Picassier (golem mineur) : vraie pioche sur la roche, vraie pierre qui se fend et tombe, vrai cristal qui tinte, vraie
  porte de pierre qui frotte pour la voix (un golem n'a pas de gorge), un vrai ours tres bas par-dessous dans le grondement.

Crypte Gobeline
  Mousserain (gisant de pierre moussu) : voir sa recette.
"""
import donjons as dj
from engine import glide, layer, lowshelf, lp, hp, space, swell, write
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


# ------------------------------------------------------------------------------------------------ Cristalope

def marbles(t, d, st=0.0):
    return T('mdj_mine_cri_marble', 707547, t, d, st, 0.004, 0.08)        # vraies billes de verre remuees dans la main


def shell(t, d, st=0.0):
    return T('mdj_mine_cri_shell', 846441, t, d, st, 0.003, 0.06)         # vraies coques de pistaches (craquant sec)


def crunch(st=0.0):
    return T('mdj_mine_cri_shell', 878762, 0.0, 0.3, st, 0.001, 0.1)      # vraie coquille qui se brise


def eggshell(t, st=0.0, d=0.35):
    return T('mdj_mine_cri_shell', 272224, t, d, st, 0.002, 0.1)          # vraie coquille d'oeuf qui craque


def shards(st=0.0, d=0.9):
    return T('mdj_mine_cri_scrape', 778593, 0.0, d, st, 0.004, 0.25)      # vrais tessons de verre remues


def glass_slide(st=0.0, d=0.8, t=0.2):
    return T('mdj_mine_cri_scrape', 323422, t, d, st, 0.01, 0.25)         # vrai verre qui glisse sur le verre (crissement)


def scrape(t, d, st=0.0):
    return T('mdj_mine_cri_scrape', 828862, t, d, st, 0.02, 0.3)          # vrai verre racle


def quartz_tap(t, d, st=0.0):
    return T('mdj_mine_cri_scrape', 800114, t, d, st, 0.002, 0.12)        # vrai cristal de quartz tapote


def roll_ball(d=1.6, st=0.0, t=0.2):
    return T('mdj_mine_cri_bowling', 682867, t, d, st, 0.06, 0.3)         # vraie boule de bowling qui roule


def marbles_wood(t, d, st=0.0):
    return T('mdj_mine_cri_marble', 661650, t, d, st, 0.02, 0.2)          # vraies billes de verre qui roulent sur le bois


def shatter(sid=825803, st=0.0, d=0.9, t=0.0):
    return T('mdj_mine_cri_shatter', sid, t, d, st, 0.001, 0.3)           # vrai verre qui eclate


def beetle(st=0.0, d=0.5):
    return T('mdj_mine_cri_beetle', 502211, 0.0, d, st, 0.003, 0.12)      # vrai scarabee qui stridule


def cristalope(rng):
    m = 'cristalope'
    # pas (4) : quatorze pattes de quartz : un passage de billes de verre remuees (le crepitement), un craquant de coque dessous
    for v, (t, st) in enumerate([(0.4, 0.0), (1.3, 0.5), (2.2, -0.5), (3.6, 1.0)]):
        write(m, f'pas{v + 1}', layer((0, hp(marbles(t, 0.32, st), 900), 0), (0.02, hp(shell(0.5 + v * 0.7, 0.25, 1.0), 1500), -8)), 'pas')

    # morsure (2) : les mandibules claquent : coquille qui se brise, petit craquant
    write(m, 'morsure1', layer((0, crunch(1.0), 0), (0.0, eggshell(0.6, 2.0, 0.25), -6)), 'attaque')
    write(m, 'morsure2', layer((0, crunch(2.0), 0), (0.03, hp(shell(2.0, 0.2, 2.0), 1200), -6)), 'attaque')

    # enroule (2) : les plaques de cristal coulissent l'une sur l'autre
    write(m, 'enroule1', layer((0, shards(-1.0, 0.8), 0), (0.1, hp(shell(3.0, 0.4, -1.0), 800), -8)), 'detail')
    write(m, 'enroule2', layer((0, shards(-2.0, 0.7), 0), (0.0, quartz_tap(1.2, 0.3, 0.0), -9)), 'detail')

    # roule : une boule lourde roule sur la pierre, les cristaux cliquettent dedans
    write(m, 'roule', layer((0, lowshelf(roll_ball(1.6, -1.0), 140, 4), 0), (0.0, hp(marbles_wood(0.6, 1.5, 0.0), 1200), -10)), 'attaque')

    # choc (2) : la boule percute : pierre, cristal qui eclate en partie
    write(m, 'choc1', layer((0, lowshelf(rock(-2, 0.6), 120, 4), 0), (0.0, shatter(686849, 0.0, 0.7), -5), (0.02, chip(0), -9)), 'impact')
    write(m, 'choc2', layer((0, lowshelf(thud(-2, 0.6), 120, 4), 0), (0.0, shatter(825803, -1.0, 0.8), -6)), 'impact')

    # herisse : les cristaux poussent en crissant, des eclats tintent
    write(m, 'herisse', layer((0, swell(scrape(0.3, 0.9, 0.0), 0.5), 0), (0.25, quartz_tap(2.0, 0.6, 1.0), -7), (0.5, ting(1, 0.6), -10)), 'charge')

    # eclats (2) : les cristaux eclatent tout autour
    write(m, 'eclats1', layer((0, shatter(758207, 0.0, 1.2), 0), (0.0, glass(1, 0.5), -6), (0.03, chip(2), -10)), 'impact')
    write(m, 'eclats2', layer((0, shatter(825803, 1.0, 1.0), 0), (0.02, ting(2, 0.7), -9)), 'impact')

    # cri (2) : stridulation de scarabee, crissement de verre
    write(m, 'cri1', layer((0, beetle(0.0, 0.5), 0), (0.0, glass_slide(1.0, 0.4), -8)), 'voix')
    write(m, 'cri2', layer((0, glass_slide(0.5, 0.5, 0.6), 0), (0.05, beetle(1.0, 0.4), -6)), 'voix')

    # mort (2 s) : il bascule (plaques qui coulissent), la carapace craque, le cristal se brise, des eclats roulent
    x = layer((0, shards(-1.5, 0.7), 0), (0.55, crunch(-1.0), -2), (0.6, shatter(349905, -1.0, 1.4, 0.3), -4), (0.9, hp(marbles_wood(2.5, 0.9, 0.0), 1000), -12))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : cliquetis de pattes, mandibules qui grattent
    write(m, 'ambiance1', layer((0, hp(marbles(4.5, 0.6, 1.0), 1000), -2), (0.3, hp(shell(4.0, 0.3, 1.5), 1200), -8)), 'ambiance')
    write(m, 'ambiance2', layer((0, quartz_tap(0.3, 0.5, 0.0), -3), (0.4, hp(beetle(2.0, 0.3), 900), -12)), 'ambiance')


# ------------------------------------------------------------------------------------------------ Drusier

def scuttle(t, d, st=0.0):
    return T('mdj_mine_dru_legs', 175226, t, d, st, 0.004, 0.08)          # vraies pattes qui trottinent


def insect(st=0.0, d=0.3):
    return T('mdj_mine_dru_spider', 760564, 0.0, d, st, 0.002, 0.1)       # vrai insecte (stridulation)


def tinkle(t, d, st=0.0):
    return T('mdj_mine_dru_shard', 611674, t, d, st, 0.01, 0.2)           # vrais eclats de verre qui tintent


def glass_hit(sid=560767, st=0.0, d=0.4):
    return T('geo_glass_break', sid, 0.0, d, st, 0.001, 0.15)             # vrai verre qui casse


def drusier(rng):
    m = 'drusier'
    # pas (4) : huit pattes de pierre : fenetres d'une vraie course de pattes, plus un tic de pierre
    for v, (t, st) in enumerate([(0.5, 1.0), (1.7, 1.5), (2.9, 0.5), (4.4, 2.0)]):
        write(m, f'pas{v + 1}', layer((0, hp(scuttle(t, 0.3, st), 600), 0), (0.0, hp(step(1 + v, 3.0), 1200), -12)), 'pas')

    # morsure (2) : stridulation breve, crochets qui claquent
    write(m, 'morsure1', layer((0, insect(0.0, 0.3), -2), (0.06, crunch(1.5), -3)), 'attaque')
    write(m, 'morsure2', layer((0, insect(1.0, 0.25), -2), (0.05, crunch(0.5), -4), (0.05, chip(3), -12)), 'attaque')

    # ouvre : les valves de pierre glissent, la druse tinte
    write(m, 'ouvre', layer((0, grind(1.0), 0), (0.1, tinkle(0.8, 0.6, 0.0), -6), (0.25, ting(3, 0.6), -12)), 'charge')

    # tir (3) : trois eclats fendent l'air (vrai sifflement de baton, transpose vers l'aigu), un tintement de cristal
    write(m, 'tir1', layer((0, hp(swing(4.0, 0.35), 500), 0), (0.0, chip(2), -6), (0.02, tinkle(2.0, 0.3, 2.0), -12)), 'attaque')
    write(m, 'tir2', layer((0, hp(swoosh(5.0, 0.4), 600), -1), (0.0, chip(3), -7)), 'attaque')
    write(m, 'tir3', layer((0, hp(swing(3.0, 0.35), 500), 0), (0.01, glass_hit(267889, 3.0, 0.25), -10)), 'attaque')

    # impact (3) : un eclat se brise
    write(m, 'impact1', layer((0, glass_hit(560767, 2.0, 0.35), 0), (0.0, chip(1), -6)), 'impact')
    write(m, 'impact2', layer((0, glass_hit(861043, 1.0, 0.4), 0), (0.0, chip(2), -8)), 'impact')
    write(m, 'impact3', layer((0, glass_hit(267889, 1.5, 0.35), 0), (0.01, tinkle(3.2, 0.3, 1.0), -9)), 'impact')

    # crache : une boule de fils jaillit des filieres (stridulation tiree, souffle)
    write(m, 'crache', layer((0, insect(-1.0, 0.3), -3), (0.03, hp(swoosh(1.0, 0.5), 400), -2), (0.05, tinkle(1.5, 0.4, 0.0), -10)), 'attaque')

    # toile (2) : la toile se tend et tinte en retombant
    write(m, 'toile1', layer((0, tinkle(2.4, 0.9, 0.0), 0), (0.0, shards(1.0, 0.6), -8)), 'impact')
    write(m, 'toile2', layer((0, tinkle(3.6, 0.9, -1.0), 0), (0.05, hp(shell(1.2, 0.3, 0.0), 1500), -10)), 'impact')

    # bond (2) : pattes qui poussent, reception sur la pierre
    write(m, 'bond1', layer((0, hp(scuttle(1.2, 0.25, 0.0), 500), 0), (0.0, hp(swing(1.0, 0.4), 300), -4), (0.05, rubble(2, 0.3, 398698), -10)), 'detail')
    write(m, 'bond2', layer((0, hp(step(3, 0.0), 300), 0), (0.0, rubble(1, 0.35, 398698), -6), (0.0, hp(scuttle(3.3, 0.2, 0.5), 600), -6)), 'detail')

    # cri (2) : stridulation et crissement de verre
    write(m, 'cri1', layer((0, insect(0.5, 0.3), 0), (0.0, glass_slide(2.0, 0.35), -8)), 'voix')
    write(m, 'cri2', layer((0, insect(-0.5, 0.3), 0), (0.04, chip(1), -8)), 'voix')

    # mort : les pattes battent, la coque craque, la druse se brise
    x = layer((0, hp(scuttle(2.2, 0.8, -0.5), 500), 0), (0.6, crunch(-0.5), -2), (0.65, shatter(349905, 1.0, 1.2, 0.4), -6))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : pattes qui tatent la pierre, la druse tinte
    write(m, 'ambiance1', layer((0, hp(scuttle(5.2, 0.5, 1.0), 600), -4), (0.2, tinkle(4.0, 0.5, 1.0), -12)), 'ambiance')
    write(m, 'ambiance2', layer((0, insect(1.5, 0.25), -6), (0.15, hp(scuttle(0.1, 0.4, 0.0), 600), -6)), 'ambiance')


# ------------------------------------------------------------------------------------------------ Lanterneux

def whoosh(sid=260555, t=0.0, d=1.0, st=0.0):
    return T('mdj_mine_lan_fire', sid, t, d, st, 0.005, min(0.3, d / 2))   # vrai souffle de feu


def torch(sid=347447, t=0.0, d=1.0, st=0.0):
    return T('mdj_mine_lan_flame', sid, t, d, st, 0.01, min(0.3, d / 2))   # vraie torche / chalumeau


def whisper(sid=570851, t=0.0, d=0.6, st=0.0):
    return T('mdj_mine_lan_whisper', sid, t, d, st, 0.02, min(0.25, d / 2))  # vrai chuchotement


def clink(sid=837691, st=0.0, d=0.45):
    return T('mdj_mine_lan_glass', sid, 0.0, d, st, 0.001, 0.15)           # vrai verre qui tinte


def lanterneux(rng):
    m = 'lanterneux'
    # flotte (2) : la lanterne se balance : anse de fer qui grince doucement, vitre qui tinte
    write(m, 'flotte1', layer((0, hp(chain(0.35, 2.0), 700), 0), (0.08, clink(837692, 2.0, 0.3), -10)), 'detail')
    write(m, 'flotte2', layer((0, hp(chain(0.3, 3.0), 700), -2), (0.02, clink(135039, 1.0, 0.35), -8)), 'detail')

    # charge : la flamme enfle (vrai chalumeau qui monte), les vitres vibrent, un murmure aspire
    x = layer((0, swell(torch(347447, 1.0, 1.1, 0.0), 0.8), 0), (0.2, swell(whisper(234044, 0.85, 0.7, 1.0), 0.5), -6),
              (0.55, clink(837690, 3.0, 0.45), -10))
    write(m, 'charge', x, 'charge')

    # eclair : la flamme jaillit d'un coup (vrai embrasement) et les vitres sonnent
    x = layer((0, whoosh(412558, 0.35, 0.9, 1.0), 0), (0.0, clink(837691, 1.5, 0.5), -5), (0.02, torch(872960, 6.2, 0.6, 0.0), -8))
    write(m, 'eclair', space(x, 'cave', -12), 'attaque')

    # follets : trois flammes partent (allumettes / briquet), un rire chuchote
    x = layer((0, torch(676471, 0.0, 0.16, 2.0), 0), (0.08, torch(676471, 0.0, 0.16, 3.0), -2), (0.16, torch(676471, 0.0, 0.16, 1.0), -3),
              (0.05, whisper(832744, 0.1, 0.6, 1.5), -7))
    write(m, 'follets', x, 'attaque')

    # follet (2) : un follet s'eteint en touchant (petit souffle de feu, verre)
    write(m, 'follet1', layer((0, whoosh(530355, 0.0, 0.5, 2.0), 0), (0.0, clink(837694, 2.0, 0.3), -10)), 'impact')
    write(m, 'follet2', layer((0, whoosh(178886, 0.6, 0.45, 3.0), 0), (0.02, clink(837692, 4.0, 0.3), -12)), 'impact')

    # souffle : vrai jet de chalumeau, souffle de feu par-dessus
    x = layer((0, torch(668375, 0.5, 1.7, 0.0), 0), (0.0, whoosh(244926, 0.3, 1.6, 0.0), -3), (0.0, whisper(444449, 0.2, 0.5, 0.0), -9))
    write(m, 'souffle', x, 'attaque')

    # murmure (2) : la voix de la lanterne, de vrais chuchotements dans une grotte
    write(m, 'murmure1', space(whisper(570851, 1.3, 0.75, 0.0), 'cave', -8), 'voix')
    write(m, 'murmure2', space(whisper(832743, 0.0, 0.75, 1.0), 'cave', -8), 'voix')

    # cri (2) : le verre se fele et la voix siffle
    write(m, 'cri1', layer((0, whisper(444449, 0.2, 0.45, 2.0), 0), (0.0, clink(837690, 1.0, 0.4), -5)), 'voix')
    write(m, 'cri2', layer((0, whisper(832744, 0.25, 0.4, 1.5), 0), (0.0, glass_hit(560767, 2.0, 0.3), -8)), 'voix')

    # mort : la flamme s'etouffe (souffle qui ralentit), la lanterne tombe, la vitre se brise, dernier murmure
    x = layer((0, glide(whoosh(260555, 0.2, 1.2, 0.0), 1.0, 0.75), 0), (0.25, whisper(234044, 2.9, 0.9, 0.0), -6),
              (0.75, glass_hit(861043, 0.0, 0.45), -2), (0.75, hp(chain(0.4, 0.0), 400), -6))
    write(m, 'mort', space(x, 'cave', -10), 'mort')

    # ambiance (2) : la flamme ronronne doucement, la vitre tinte
    write(m, 'ambiance1', layer((0, lp(torch(347447, 2.5, 1.2, -1.0), 2500), 0), (0.4, clink(837694, 3.0, 0.3), -14)), 'ambiance')
    write(m, 'ambiance2', layer((0, lp(whoosh(244926, 1.0, 1.0, -1.0), 2000), 0), (0.3, whisper(570851, 4.4, 0.5, 0.0), -9)), 'ambiance')


# ------------------------------------------------------------------------------------------------ Chauvelame

def wing(sid=386706, i=0, st=0.0):
    return event('mdj_mine_chv_wings', sid, i, 0.35, st)                    # vrai battement d'ailes


def squeak(sid=154381, t=0.0, d=0.3, st=0.0):
    return T('mdj_mine_chv_mouse', sid, t, d, st, 0.002, min(0.1, d / 3))   # vraie souris / vrai rat qui couine


def screech(sid=436572, t=0.0, d=0.5, st=0.0):
    return T('mdj_mine_chv_screech', sid, t, d, st, 0.004, min(0.15, d / 3))  # vrai cri (oiseau, voix)


def shriek(t=1.5, d=1.3, st=0.0):
    return T('mdj_mine_chv_colony', 621004, t, d, st, 0.01, 0.3)           # vrais hurlements dans une grotte


def glass_rub(sid=338730, t=4.5, d=1.0, st=0.0):
    return T('mdj_mine_chv_wineglass', sid, t, d, st, 0.05, 0.3)           # vrai verre frotte (resonance)


def knife(sid=389690, t=0.35, d=0.5, st=0.0):
    return T('mdj_mine_chv_knife', sid, t, d, st, 0.003, min(0.2, d / 2))   # vraie lame qui fend l'air


def chauvelame(rng):
    m = 'chauvelame'
    # aile (3) : battements de cuir, plus aigus qu'un oiseau (petite bete)
    write(m, 'aile1', hp(wing(386706, 0, 2.0), 300), 'detail')
    write(m, 'aile2', hp(wing(386706, 1, 3.0), 300), 'detail')
    write(m, 'aile3', hp(T('mdj_mine_chv_wings', 389633, 0.1, 0.3, 2.0, 0.003, 0.1), 300), 'detail')

    # piaille (2) : couinements de vrai rongeur, un brin plus aigus
    write(m, 'piaille1', layer((0, squeak(154381, 0.0, 0.32, 1.5), 0), (0.05, screech(394638, 0.0, 0.25, 3.0), -12)), 'voix')
    write(m, 'piaille2', layer((0, squeak(536753, 0.25, 0.4, 2.0), 0)), 'voix')

    # pique : la lame d'air, les ailes repliees qui claquent
    write(m, 'pique', layer((0, knife(389690, 0.3, 0.6, -2.0), 0), (0.0, hp(T('mdj_mine_chv_wings', 561009, 0.1, 0.5, 1.0, 0.01, 0.2), 400), -6)), 'attaque')

    # morsure (2) : couinement, crocs de quartz qui claquent
    write(m, 'morsure1', layer((0, squeak(684866, 0.0, 0.2, 1.0), -2), (0.03, crunch(2.0), 0), (0.03, chip(3), -10)), 'attaque')
    write(m, 'morsure2', layer((0, squeak(536753, 0.45, 0.25, 2.0), -3), (0.04, eggshell(0.1, 2.0), 0)), 'attaque')

    # inspire : le verre se met a chanter (vrai verre frotte qui monte), un couinement retenu
    write(m, 'inspire', layer((0, swell(glass_rub(338730, 4.6, 0.95, 0.0), 0.7), 0), (0.5, squeak(154381, 0.0, 0.3, 0.0), -10)), 'charge')

    # resonance : vrais hurlements en grotte, un cri aigu par-dessus, le verre qui vibre
    x = layer((0, shriek(1.5, 1.3, 1.0), 0), (0.0, screech(580775, 1.0, 0.9, 2.0), -5), (0.0, glass_rub(198403, 0.9, 1.1, 1.0), -7))
    write(m, 'resonance', space(x, 'cave', -8), 'attaque')

    # lames : deux lames fendent l'air, le cristal tinte
    write(m, 'lames', layer((0, knife(475136, 0.1, 0.35, 0.0), 0), (0.06, knife(471097, 1.8, 0.4, 2.0), -3), (0.05, tinkle(2.0, 0.4, 2.0), -10)), 'attaque')

    # lame (2) : une lame se brise
    write(m, 'lame1', layer((0, glass_hit(560767, 3.0, 0.3), 0), (0.0, chip(2), -6)), 'impact')
    write(m, 'lame2', layer((0, glass_hit(267889, 2.0, 0.3), 0), (0.01, tinkle(3.0, 0.3, 2.0), -9)), 'impact')

    # cri (2) : vrai cri d'oiseau releve, couinement
    write(m, 'cri1', layer((0, screech(436572, 0.3, 0.4, 3.0), 0), (0.0, squeak(684866, 0.0, 0.2, 2.0), -6)), 'voix')
    write(m, 'cri2', layer((0, screech(459458, 0.25, 0.35, 2.0), 0), (0.02, squeak(154381, 0.0, 0.25, 2.0), -8)), 'voix')

    # mort : cri, ailes qui battent en vain, chute sur la pierre, les cristaux se brisent
    x = layer((0, screech(459458, 0.2, 0.55, 1.5), 0), (0.3, hp(T('mdj_mine_chv_wings', 395242, 0.5, 0.6, 1.0, 0.02, 0.2), 300), -6),
              (0.95, thud(2.0, 0.5), -2), (0.95, shatter(758207, 1.0, 0.6), -6))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : hurlements lointains dans les galeries, couinements, cristaux qui tintent
    write(m, 'ambiance1', layer((0, lp(shriek(4.4, 1.2, 1.0), 2500), 0), (0.4, tinkle(4.0, 0.5, 1.0), -10)), 'ambiance')
    write(m, 'ambiance2', layer((0, squeak(536753, 0.6, 0.35, 1.0), 0), (0.25, squeak(154381, 0.0, 0.3, 2.5), -4), (0.5, tinkle(1.0, 0.4, 2.0), -12)), 'ambiance')



# ------------------------------------------------------------------------------------------------ Crypte Gobeline : Mousserain
#   Gisant de pierre leve par la mousse : vraie pierre lourde (pas, dalle qui tombe, couvercle de sarcophage qui frotte pour la
#   voix), vraie lame qui fend l'air et frappe la pierre, vraie bouffee d'air et vrai aerosol pour les spores, vraie mousse
#   mouillee qui chuinte, vraies gouttes dans une grotte pour l'ambiance.

def sarco(d=1.0, st=0.0, t=0.6):
    return T('mdj_crypte_tomb', 457529, t, d, st, 0.03, 0.3)                # vrai couvercle de sarcophage qui frotte


def scrape(d=0.8, st=0.0, t=0.0):
    return T('mdj_crypte_tomb', 669449, t, d, st, 0.01, 0.25)               # vraie pierre massive qui racle


def slab(st=0.0, d=0.8):
    return T('mdj_crypte_slab', 429402, 0.72, d, st, 0.002, 0.3)            # vraie brique lachee sur des briques


def push(d=0.6, st=0.0, t=0.0):
    return T('mdj_crypte_slab', 558254, t, d, st, 0.003, 0.2)               # vraie lourde pierre poussee


def stone_hit(st=0.0, d=0.35):
    return T('mdj_crypte_sword_stone', 431019, 0.0, d, st, 0.001, 0.12)     # vraie pierre frappee


def metal_rock(t=0.37, d=0.4, st=0.0):
    return T('mdj_crypte_sword_stone', 109358, t, d, st, 0.001, 0.15)       # vrai rocher qui tombe sur du metal


def collide(st=0.0, d=0.6):
    return T('mdj_crypte_sword_stone', 332058, 0.0, d, st, 0.001, 0.2)


def low_swoosh(st=0.0, d=0.7):
    return T('mdj_crypte_sword', 475135, 0.0, d, st, 0.01, 0.25)            # vraie lame lourde qui fend l'air


def smash(st=0.0, d=0.5):
    return T('mdj_crypte_bash', 632511, 0.0, d, st, 0.001, 0.2)             # vrai choc ecrasant


def punch(st=0.0, d=0.6):
    return T('mdj_crypte_bash', 266823, 0.0, d, st, 0.001, 0.2)             # vrai coup de poing


def puff(st=0.0, d=0.7, sid=817695, t=0.0):
    return T('mdj_crypte_puff', sid, t, d, st, 0.003, 0.25)                 # vraie bouffee d'air


def hiss(d=0.8, st=0.0, sid=464428, t=0.0):
    return T('mdj_crypte_spray', sid, t, d, st, 0.02, 0.3)                  # vrai aerosol qui chuinte


def squelch(st=0.0, d=0.5, sid=734836, t=0.0):
    return T('mdj_crypte_squelch', sid, t, d, st, 0.004, 0.18)              # vraie matiere mouillee ecrasee


def drips(t=2.3, d=3.0, st=0.0, sid=607071):
    return T('mdj_crypte_drip', sid, t, d, st, 0.2, 0.6)                    # vraies gouttes dans une grotte


def mousserain(rng):
    m = 'mousserain'
    # pas (4) : soleret de pierre sur la dalle, sourd et lourd ; la mousse ecrasee chuinte dessous
    for v, st in enumerate([-3.5, -4.0, -3.0, -4.5]):
        x = layer((0, lowshelf(lp(step(2 + v, st), 2200), 110, 6), 0), (0.0, lp(thud(-4 - v * 0.5, 0.35), 1500), -8),
                  (0.02, lp(squelch(-2 - v * 0.5, 0.3, (734836, 649982, 536765, 840618)[v]), 5000), -15))
        write(m, f'pas{v + 1}', x, 'pas')

    # leve (2) : l'epee monte, la pierre de l'epaule racle
    write(m, 'leve1', layer((0, low_swoosh(-2, 0.7), 0), (0.0, grind(-2), -9)), 'attaque')
    write(m, 'leve2', layer((0, swoosh(-2, 0.7), -1), (0.05, scrape(0.4, -1, 0.2), -10)), 'attaque')

    # taille (2) : la lame de pierre fend l'air et s'abat sur la dalle
    write(m, 'taille1', layer((0, lowshelf(stone_hit(-3, 0.4), 120, 5), 0), (0.0, lowshelf(rock(-4, 0.6), 110, 6), -3), (0.02, crack(-1, 0.6), -9)), 'impact')
    write(m, 'taille2', layer((0, lowshelf(smash(-3, 0.5), 120, 4), 0), (0.0, lowshelf(thud(-4, 0.6), 110, 6), -3), (0.03, rubble(-1, 0.5), -11)), 'impact')

    # onde : la dalle se fend, une vague de gravats roule
    write(m, 'onde', layer((0, crack(-2, 1.0), 0), (0.05, rubble(-2, 0.9, 336023, 0.4), -4), (0.0, quake(1.0, -2, 6.0), -9)), 'attaque')

    # garde : la dalle du tombeau plantee au sol de tout son poids
    write(m, 'garde', layer((0, lowshelf(slab(-3, 0.8), 110, 6), 0), (0.0, lowshelf(thud(-5, 0.6), 100, 6), -3), (0.0, push(0.4, -2, 0.6), -10)), 'attaque')

    # bloque (3) : un coup ricoche sur la dalle (metal sur pierre, pierre frappee)
    write(m, 'bloque1', layer((0, metal_rock(0.37, 0.45, 0.0), 0), (0.0, stone_hit(1, 0.3), -6)), 'impact')
    write(m, 'bloque2', layer((0, collide(1, 0.5), 0), (0.0, chip(-1), -8)), 'impact')
    write(m, 'bloque3', layer((0, metal_rock(0.88, 0.45, 1.0), 0), (0.0, stone_hit(-1, 0.3), -5)), 'impact')

    # charge : la pierre racle dans sa gorge, il s'arrache du sol
    write(m, 'charge', layer((0, sarco(0.8, -1.0, 1.4), 0), (0.0, lp(bear(0.8, -1.5), 1800), -9), (0.25, push(0.5, -2, 0.0), -6)), 'attaque')

    # bouclier (2) : la dalle percute (choc ecrasant, pierre lourde)
    write(m, 'bouclier1', layer((0, lowshelf(smash(-2, 0.5), 120, 5), 0), (0.0, lowshelf(slab(-4, 0.6), 110, 6), -4)), 'impact')
    write(m, 'bouclier2', layer((0, lowshelf(punch(-3, 0.6), 120, 5), 0), (0.0, lowshelf(rock(-5, 0.6), 100, 6), -3)), 'impact')

    # spores : les champignons crevent (bouffees d'air), le nuage chuinte, la mousse mouillee gicle
    write(m, 'spores', layer((0, puff(-2, 0.8), 0), (0.04, puff(-3, 0.9, 442873), -3), (0.08, hiss(0.9, -2), -8), (0.0, squelch(-2, 0.4, 649982), -10)), 'attaque')

    # nuage (2) : le tapis de spores gresille doucement
    write(m, 'nuage1', layer((0, lp(hiss(1.0, -3, 267709, 0.1), 5000), 0), (0.2, lp(puff(-3, 0.4, 215850), 4000), -8)), 'detail')
    write(m, 'nuage2', layer((0, lp(hiss(0.9, -2, 592421, 0.2), 4500), 0), (0.1, lp(squelch(-3, 0.4, 536765), 4000), -10)), 'detail')

    # grondement (2) : le couvercle du sarcophage frotte dans sa gorge, un ours tres bas par-dessous
    write(m, 'grondement1', layer((0, sarco(1.3, -1.5, 0.6), 0), (0.1, lp(bear(1.0, -1.5), 1800), -10)), 'voix')
    write(m, 'grondement2', layer((0, door(1.2, -1.0, 3.0), 0), (0.1, sarco(1.0, -2.0, 3.6), -6)), 'voix')

    # cri (2) : la pierre se fend, la mousse s'arrache
    write(m, 'cri1', layer((0, crack(1, 0.5, 0.0), 0), (0.0, scrape(0.4, 0, 0.35), -6), (0.0, squelch(0, 0.3, 840618), -11)), 'voix')
    write(m, 'cri2', layer((0, stone_hit(0, 0.35), -2), (0.0, sarco(0.5, -0.5, 5.0), -4)), 'voix')

    # mort (2,4 s) : la pierre gronde, il tombe a genou (choc), s'appuie, puis bascule et s'eboule ; la mousse s'affaisse
    x = layer((0, sarco(1.0, -1.5, 2.2), 0), (0.5, lowshelf(rock(-5, 0.7), 100, 6), -2), (1.5, slide(1.2, -2), -3),
              (1.6, lowshelf(slab(-5, 0.8), 100, 6), -2), (1.7, squelch(-3, 0.5, 649982), -10))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : gouttes dans la crypte, la pierre craque, la mousse suinte
    write(m, 'ambiance1', layer((0, lp(drips(2.3, 3.0), 6000), 0), (0.6, scrape(0.5, -1, 1.2), -9)), 'ambiance')
    write(m, 'ambiance2', layer((0, lp(drips(0.9, 2.6, 0.0, 696438), 6000), 0), (0.3, squelch(-2, 0.4, 536765), -9), (1.2, grind(-3), -12)), 'ambiance')



# ------------------------------------------------------------------------------------------------ Crypte Gobeline : Ratelier
#   Rat des cryptes gros comme un loup : vrais rats (couinements, nid, rongement), vrai chat qui feule pour la menace (un rat
#   de cette taille siffle), vraies griffes qui grattent, vraie bete qui detale, vrais os broyes, vraie chaine.

def rat(i, st=-1.0, sid=288941, maxlen=0.4):
    return event('mdj_crypte_rats' if sid == 143125 else 'mdj_crypte_rat', sid, i, maxlen, st)                    # vrai rat qui couine


def babies(t=0.0, d=1.2, st=-1.0):
    return T('mdj_crypte_rat', 841571, t, d, st, 0.01, 0.25)                # vraie portee de rats qui piaille


def nest(t=0.3, d=2.0, st=0.0, sid=585835):
    return T('mdj_crypte_rats', sid, t, d, st, 0.05, 0.4)                   # vrai nid de rats


def nibble(t=0.0, d=0.8, st=0.0):
    return T('mdj_crypte_rats', 154477, t, d, st, 0.01, 0.2)                # vrai rat qui ronge


def feule(d=0.7, st=-1.0, sid=826834, t=0.0):
    return T('mdj_crypte_rat_hiss', sid, t, d, st, 0.01, 0.2)               # vrai chat qui feule


def scurry(t=2.15, d=1.0, st=0.0):
    return T('mdj_crypte_scurry', 872940, t, d, st, 0.01, 0.25)             # vraie bete qui detale


def claws(i, st=0.0):
    return event('mdj_crypte_claws', 844109, i, 0.3, st)                   # vraies griffes qui grattent


def sniff(t=0.0, d=0.8, st=0.0, sid=389803):
    return T('mdj_crypte_sniff', sid, t, d, st, 0.005, 0.15)                # vrai reniflement


def bone_crunch(t=0.0, d=0.4, st=0.0, sid=392883):
    return T('mdj_crypte_crunch', sid, t, d, st, 0.001, 0.15)               # vrais os broyes


def ratelier(rng):
    m = 'ratelier'
    # pas (4) : griffes qui grattent la pierre, galop leger
    for v in range(4):
        x = layer((0, hp(claws(v * 2 + 1, -1.0 - v * 0.3), 200), 0), (0.04, lp(claws(v * 2 + 2, -2.0), 6000), -6))
        write(m, f'pas{v + 1}', x, 'pas')

    # couine (3) : vrais rats, un ton plus bas (une grosse bete)
    write(m, 'couine1', layer((0, rat(0, -1.2), 0)), 'voix')
    write(m, 'couine2', layer((0, rat(2, -1.0), 0), (0.12, rat(4, -1.4), -5)), 'voix')
    write(m, 'couine3', layer((0, rat(3, -1.3, 134791, 0.5), 0)), 'voix')

    # siffle (2) : feulement de chat, couinement mele
    write(m, 'siffle1', layer((0, feule(0.7, -1.0), 0), (0.05, rat(1, -1.0), -8)), 'voix')
    write(m, 'siffle2', layer((0, feule(0.9, -1.2, 679954, 0.0), 0), (0.1, rat(5, -1.4), -9)), 'voix')

    # morsure (2) : claquement de crocs, os broye, couinement
    write(m, 'morsure1', layer((0, bone_crunch(0.0, 0.35, -1.0), 0), (0.0, rat(6, -1.0), -6)), 'attaque')
    write(m, 'morsure2', layer((0, bone_crunch(0.0, 0.4, -1.5, 680329), 0), (0.02, bone_crunch(0.2, 0.3, 0.0, 355052), -6)), 'attaque')

    # ruee : la bete detale (griffes en rafale), couinement aigu
    write(m, 'ruee', layer((0, scurry(2.15, 1.1, -1.0), 0), (0.0, rat(1, -0.5), -6), (0.3, claws(5, -1.0), -8)), 'attaque')

    # nuee : il couine a pleine gorge, la portee repond de partout
    write(m, 'nuee', layer((0, rat(0, -1.4, 143125, 0.7), 0), (0.15, babies(0.0, 1.3, -0.5), -4), (0.0, feule(0.5, -1.0), -10)), 'attaque')

    # horde (2) : le nid entier deferle : couinements, griffes, piaillements
    write(m, 'horde1', layer((0, nest(0.3, 2.2), 0), (0.0, babies(1.0, 1.6, 0.0), -5), (0.2, scurry(2.5, 1.0, 1.0), -6)), 'attaque')
    write(m, 'horde2', layer((0, babies(2.2, 2.0, 0.0), 0), (0.0, nest(2.7, 1.8), -3), (0.1, scurry(2.2, 0.9, 0.0), -8)), 'attaque')

    # chaine (2) : le bout de chaine du collier cliquette
    write(m, 'chaine1', layer((0, chain(0.4, 1.0), 0)), 'detail')
    write(m, 'chaine2', layer((0, chain(0.35, 2.0), 0)), 'detail')

    # cri (2) : glapissement de douleur
    write(m, 'cri1', layer((0, rat(5, -0.8), 0), (0.0, feule(0.3, -1.0), -10)), 'voix')
    write(m, 'cri2', layer((0, rat(7, -0.6), 0)), 'voix')

    # mort : long couinement qui retombe, griffes qui raclent, la chaine tombe
    x = layer((0, glide(rat(2, -1.0, 143125, 0.9), 1.0, 0.85), 0), (0.5, claws(8, -2.0), -8), (0.8, chain(0.4, -2.0), -6))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : il renifle, il ronge un os
    write(m, 'ambiance1', layer((0, sniff(0.0, 1.0, -1.0), 0), (0.6, rat(4, -1.2), -8)), 'ambiance')
    write(m, 'ambiance2', layer((0, nibble(0.0, 1.2, -1.0), 0), (0.3, sniff(0.0, 0.6, -1.0, 416863), -6)), 'ambiance')


# ------------------------------------------------------------------------------------------------ Chandeleur (goule de cire)
def snuff(i=0, d=1.0, st=0.0):
    sid, t = ((656818, 0.0), (242867, 0.15), (406648, 0.1))[i]
    return T('mdj_crypte_snuff', sid, t, d, st, 0.005, 0.3)                 # vraie bougie qu'on souffle


def fire_burst(i=0, d=1.6, st=0.0):
    sid, t = ((260555, 0.0), (244926, 0.2), (530355, 0.0))[i]
    return T('mdj_crypte_fireburst', sid, t, d, st, 0.004, 0.5)              # vrai feu qui s'embrase d'un coup


def ignite(st=0.0, d=0.6):
    return T('mdj_crypte_ignite', 398448, 0.0, d, st, 0.002, 0.25)          # vraie allumette qui prend


def fry(i=0, t=0.6, d=1.2, st=0.0):
    return T('mdj_crypte_fry', (620441, 460306)[i], t, d, st, 0.06, 0.35)   # vraie graisse qui frit


def hot_oil(t=0.0, d=1.0, st=0.0):
    return T('mdj_crypte_hotoil', 540080, t, d, st, 0.01, 0.3)              # vraie poele brulante


def glop(i=0, t=0.0, d=0.6, st=0.0):
    return T('mdj_crypte_glop', (221089, 433840)[i], t, d, st, 0.003, 0.2)  # vraie pate epaisse qui gicle


def ghoul(i=0, d=1.0, st=0.0, t=None):
    sid, t0 = ((754438, 0.1), (754441, 0.08), (594010, 0.0), (463721, 0.6))[i]
    return T('mdj_crypte_ghoul', sid, t0 if t is None else t, d, st, 0.01, 0.3)   # vrai rale de goule


def moan(i=0, d=2.0, st=0.0, t=0.0):
    return T('mdj_crypte_moan', (319186, 329519, 204966)[i], t, d, st, 0.05, 0.5)  # vraie plainte d'outre-tombe


def shriek(i=0, d=0.8, st=0.0):
    sid, t = ((751817, 0.0), (320247, 0.15), (556273, 0.1))[i]
    return T('mdj_crypte_shriek', sid, t, d, st, 0.005, 0.3)                # vrai hurlement


def tear(st=0.0, d=0.5, sid=30931, t=0.0):
    return T('mdj_crypte_tear', sid, t, d, st, 0.002, 0.15)                 # vraie chair dechiree


def swipe(st=0.0, d=0.5):
    return T('mdj_crypte_swipe', 886416, 0.0, d, st, 0.002, 0.2)            # vrai geste qui fend l'air


def crackle(i=0, t=0.0, d=2.4, st=0.0):
    return T('mdj_crypte_crackle', (469966, 437547)[i], t, d, st, 0.2, 0.6)  # vraies flammes qui crepitent


def chandeleur(rng):
    m = 'chandeleur'
    # pas (4) : pied de cire qui colle et se decolle de la dalle, os qui touche la pierre dessous
    for v in range(4):
        x = layer((0, lp(squelch(-3.0 - v * 0.5, 0.32, (734836, 649982, 536765, 840618)[v]), 4200), 0), (0.01, lp(step(2 + v, -3.0), 2400), -9))
        write(m, f'pas{v + 1}', x, 'pas')

    # griffe (2) : le bras fend l'air, la cire brulante dechire, une langue de feu
    write(m, 'griffe1', layer((0, swipe(-1.0), 0), (0.08, tear(-1.0), -3), (0.06, fire_burst(2, 0.5, 0.0), -9)), 'attaque')
    write(m, 'griffe2', layer((0, low_swoosh(1.0, 0.5), -1), (0.1, tear(-2.0, 0.6, 762900, 0.05), -4), (0.08, fire_burst(2, 0.5, -1.0), -10)), 'attaque')

    # puise : la main s'enfonce dans la poitrine de cire, ca colle et ca grésille
    write(m, 'puise', layer((0, glop(0, 0.0, 0.8, -2.0), 0), (0.15, hot_oil(0.0, 0.7, -1.0), -8)), 'attaque')

    # jet : le bras jette la poignee, elle part en filant et en fumant
    write(m, 'jet', layer((0, swoosh(-1.0, 0.7), 0), (0.02, glop(1, 0.0, 0.4, -1.0), -4), (0.05, fire_burst(2, 0.6, 1.0), -10)), 'attaque')

    # flaque (2) : la cire s'ecrase et frit au sol
    write(m, 'flaque1', layer((0, glop(1, 0.38, 0.4, -2.0), 0), (0.03, fry(0, 0.6, 1.3, 0.0), -2)), 'attaque')
    write(m, 'flaque2', layer((0, fry(1, 1.0, 1.4, 0.0), 0), (0.0, hot_oil(1.1, 0.8, -1.0), -6)), 'attaque')

    # souffle : il souffle toutes ses bougies, les meches fument
    write(m, 'souffle', layer((0, snuff(0, 1.1, -2.0), 0), (0.1, snuff(1, 0.6, -1.0), -3), (0.35, moan(2, 1.0, -3.0), -14)), 'attaque')

    # embrase : tout se rallume d'un coup, un souffle de feu deferle, il rugit
    write(m, 'embrase', layer((0, fire_burst(0, 2.0, -1.0), 0), (0.0, ignite(-2.0), -4), (0.15, ghoul(2, 1.4, -2.0), -6)), 'attaque')

    # gemit (2) : rale de goule, plainte qui traine
    write(m, 'gemit1', layer((0, ghoul(0, 1.0, -2.0), 0)), 'voix')
    write(m, 'gemit2', layer((0, moan(0, 2.0, -1.5), 0), (0.2, crackle(0, 0.8, 1.2, 0.0), -14)), 'voix')

    # cri (2) : hurlement rauque, la cire craque
    write(m, 'cri1', layer((0, shriek(0, 0.8, -2.0), 0), (0.0, glop(0, 0.4, 0.3, -2.0), -8)), 'voix')
    write(m, 'cri2', layer((0, ghoul(1, 0.8, -1.5), 0), (0.02, tear(-3.0, 0.4), -9)), 'voix')

    # mort : longue plainte qui retombe pendant qu'il fond et frit, les flammes s'eteignent
    x = layer((0, glide(moan(1, 2.6, -1.5), 1.0, 0.85), 0), (0.6, fry(1, 1.0, 2.2, -1.0), -4), (1.6, snuff(2, 0.8, -2.0), -6))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : les cierges crepitent, la cire goutte ; une plainte lointaine
    write(m, 'ambiance1', layer((0, crackle(0, 0.0, 2.6, 0.0), 0), (0.4, drips(2.3, 2.0, 0.0), -8)), 'ambiance')
    write(m, 'ambiance2', layer((0, crackle(1, 1.6, 2.2, -1.0), 0), (0.5, moan(2, 1.6, -3.0, 0.2), -13)), 'ambiance')


# ------------------------------------------------------------------------------------------------ Malletier (malle mimique)
def creak(i=0, t=None, d=0.7, st=0.0):
    sid, t0 = ((647646, 0.0), (377552, 0.02), (647648, 0.2))[i]
    return T('mdj_crypte_creak', sid, t0 if t is None else t, d, st, 0.01, 0.2)     # vraie charniere qui grince


def lid(i=0, d=0.5, st=0.0):
    sid, t = ((707341, 0.55), (573650, 0.12), (647645, 0.0), (707341, 1.09))[i]
    return T('mdj_crypte_lid', sid, t, d, st, 0.002, 0.2)                   # vrai couvercle de coffre qui claque


def coins(i=0, t=0.0, d=0.8, st=0.0):
    sid, t0 = ((324760, 0.0), (510735, 0.25), (233410, 0.18), (211447, 0.64))[i]
    return T('mdj_crypte_coins', sid, t0 + t, d, st, 0.002, 0.25)           # vraies pieces qui tombent


def coin_pour(t=0.0, d=1.6, st=0.0, sid=334969):
    return T('mdj_crypte_coinpour', sid, t, d, st, 0.01, 0.4)               # vrai tas de pieces deverse


def jingle(i=0, t=None, d=1.0, st=0.0):
    sid, t0 = ((713447, 0.3), (336585, 0.05), (336580, 0.08))[i]
    return T('mdj_crypte_jingle', sid, t0 if t is None else t, d, st, 0.02, 0.3)   # vraies pieces qui tintent


def bones(t=0.0, d=0.3, st=0.0):
    return T('mdj_crypte_bones', 473526, t, d, st, 0.002, 0.1)              # vrais os qui s'entrechoquent


def slurp(i=0, d=0.5, st=0.0):
    sid, t = ((617417, 0.0), (426324, 0.0), (326467, 0.0))[i]
    return T('mdj_crypte_slurp', sid, t, d, st, 0.002, 0.15)                # vraie bouche qui aspire


def whip(st=0.0, d=0.5):
    return T('mdj_crypte_whip', 707014, 0.0, d, st, 0.002, 0.2)             # vrai fouet qui fend l'air


def growl(i=0, t=None, d=1.0, st=0.0):
    sid, t0 = ((262431, 0.0), (686721, 0.0), (722985, 0.0))[i]
    return T('mdj_crypte_growl', sid, t0 if t is None else t, d, st, 0.02, 0.3)    # vrai grognement de bete


def wood_crash(i=0, d=1.0, st=0.0):
    sid, t = ((372877, 0.0), (343164, 0.0), (553886, 0.0))[i]
    return T('mdj_crypte_woodcrash', sid, t, d, st, 0.002, 0.3)             # vrai bois qui s'ecrase


def malletier(rng):
    m = 'malletier'
    # pas (4) : os de jambe qui tapent la dalle, les pieces tintent dans la malle
    for v in range(4):
        x = layer((0, hp(bones(0.05 + v * 0.37, 0.22, -1.0 - v * 0.4), 300), 0), (0.0, lp(step(2 + v, -1.0), 3500), -8), (0.02, jingle(2, 0.08 + v * 0.25, 0.25, 0.0), -16))
        write(m, f'pas{v + 1}', x, 'pas')

    # grince (2) : le couvercle s'entrouvre
    write(m, 'grince1', layer((0, creak(0, d=0.9, st=-2.0), 0)), 'detail')
    write(m, 'grince2', layer((0, creak(2, d=1.0, st=-1.0), 0), (0.2, jingle(1, d=0.5), -14)), 'detail')

    # morsure (2) : crocs qui broient, grondement
    write(m, 'morsure1', layer((0, bone_crunch(0.0, 0.35, -2.0), 0), (0.0, growl(0, 0.05, 0.5, 0.0), -6)), 'attaque')
    write(m, 'morsure2', layer((0, bone_crunch(0.0, 0.4, -2.5, 680329), 0), (0.0, growl(1, None, 0.5, -1.0), -6)), 'attaque')

    # claque (2) : le couvercle se referme d'un coup, les pieces sautent
    write(m, 'claque1', layer((0, lid(0, 0.5, -2.0), 0), (0.0, lowshelf(lid(1, 0.4, -3.0), 120, 5), -4), (0.04, coins(0, 0.0, 0.5, 0.0), -10)), 'attaque')
    write(m, 'claque2', layer((0, lid(3, 0.5, -2.5), 0), (0.02, jingle(1, d=0.5), -10)), 'attaque')

    # langue : fouet mouille qui part
    write(m, 'langue', layer((0, whip(-1.0, 0.5), 0), (0.03, slurp(0, 0.4, -3.0), -3)), 'attaque')

    # happe : la langue ramene sa proie en aspirant
    write(m, 'happe', layer((0, slurp(2, 0.9, -3.0), 0), (0.0, slurp(1, 0.5, -2.0), -5)), 'attaque')

    # tresor : la malle vomit son or, grondement
    write(m, 'tresor', layer((0, coin_pour(0.0, 1.8, 0.0), 0), (0.0, growl(2, None, 1.2, -1.0), -5), (0.1, creak(1, d=0.6, st=-3.0), -8)), 'attaque')

    # pieces (3) : une piece qui tombe sur la dalle
    write(m, 'pieces1', layer((0, coins(0, 0.0, 0.7, 0.0), 0)), 'detail')
    write(m, 'pieces2', layer((0, coins(2, 0.0, 0.6, 1.0), 0)), 'detail')
    write(m, 'pieces3', layer((0, coins(1, 0.0, 0.8, -1.0), 0)), 'detail')

    # grogne (2)
    write(m, 'grogne1', layer((0, growl(0, None, 1.2, 0.0), 0), (0.1, creak(1, d=0.6, st=-2.0), -12)), 'voix')
    write(m, 'grogne2', layer((0, growl(1, None, 1.0, 1.0), 0)), 'voix')

    # cri (2) : glapissement, le bois craque
    write(m, 'cri1', layer((0, growl(2, 1.5, 0.6, 3.0), 0), (0.0, creak(0, 0.3, 0.4, 0.0), -6)), 'voix')
    write(m, 'cri2', layer((0, growl(0, 1.1, 0.5, 2.0), 0), (0.0, wood_crash(0, 0.3, 2.0), -10)), 'voix')

    # mort : la malle s'effondre sur le flanc, le couvercle s'ouvre, l'or se repand
    x = layer((0, glide(growl(1, None, 1.0, 0.0), 1.0, 0.8), 0), (0.55, wood_crash(1, 1.2, -2.0), -2), (0.7, coin_pour(0.4, 1.5, 0.0), -4))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : les pieces tintent a l'interieur, la charniere grince
    write(m, 'ambiance1', layer((0, jingle(0, d=1.4, st=0.0), 0)), 'ambiance')
    write(m, 'ambiance2', layer((0, creak(2, d=1.2, st=-3.0), 0), (0.5, jingle(2, d=0.6), -8)), 'ambiance')


# ------------------------------------------------------------------------------------------------ Fossoyeur (goule a pelle)
def dig(i=0, d=0.6, st=0.0):
    sid, t = ((849840, 0.0), (651293, 0.0), (560957, 0.0), (213005, 0.25))[i]
    return T('mdj_crypte_dig', sid, t, d, st, 0.003, 0.2)                   # vraie pelle qui s'enfonce dans la terre


def dirt_throw(d=0.8, st=0.0):
    return T('mdj_crypte_dig', 213005, 0.78, d, st, 0.003, 0.3)             # vraie pelletee de terre jetee


def clang(i=0, d=1.2, st=0.0):
    sid, t = ((718750, 0.0), (583271, 0.1), (845939, 0.08))[i]
    return T('mdj_crypte_clang', sid, t, d, st, 0.001, 0.5)                 # vraie pelle qui sonne


def shovel_scrape(t=0.0, d=0.6, st=0.0):
    return T('mdj_crypte_shovel_scrape', 540274, t, d, st, 0.01, 0.2)       # vraie pelle qui racle la pierre


def barefoot(i=0, st=0.0):
    return T('mdj_crypte_barefoot', 759613, (0.08, 0.62, 1.16, 1.69)[i], 0.32, st, 0.003, 0.12)   # vrai pied nu sur la pierre


def rumble(t=0.0, d=1.6, st=0.0, sid=431527):
    return T('geo_cave_rumble', sid, t, d, st, 0.15, 0.5)                   # vrai grondement sourd


def rockslide(t=0.0, d=1.2, st=0.0, sid=489646):
    return T('geo_rockslide', sid, t, d, st, 0.002, 0.5)                    # vrais gravats qui s'effondrent


def fossoyeur(rng):
    m = 'fossoyeur'
    # pas (4) : pieds nus qui trainent sur la dalle
    for v in range(4):
        x = layer((0, lp(barefoot(v, -2.0 - v * 0.3), 5000), 0), (0.0, lp(step(2 + v, -2.0), 2500), -10))
        write(m, f'pas{v + 1}', x, 'pas')

    # racle (2) : le fer de la pelle traine sur la pierre
    write(m, 'racle1', layer((0, shovel_scrape(0.0, 0.6, -1.0), 0)), 'detail')
    write(m, 'racle2', layer((0, shovel_scrape(0.5, 0.7, -2.0), 0)), 'detail')

    # creuse (3) : la pelle s'enfonce
    write(m, 'creuse1', layer((0, dig(0, 0.6, -1.0), 0)), 'attaque')
    write(m, 'creuse2', layer((0, dig(1, 0.6, -2.0), 0), (0.0, dig(2, 0.4, -1.0), -6)), 'attaque')
    write(m, 'creuse3', layer((0, dig(3, 0.6, -1.5), 0)), 'attaque')

    # jette : la gerbe de terre part
    write(m, 'jette', layer((0, low_swoosh(0.0, 0.5), -2), (0.05, dirt_throw(0.9, -1.0), 0), (0.25, dig(2, 0.5, 1.0), -8)), 'attaque')

    # gong (2) : le plat de la pelle sonne sur la dalle
    write(m, 'gong1', layer((0, clang(0, 1.6, -1.5), 0), (0.0, lp(thud(-4, 0.4), 1500), -5)), 'attaque')
    write(m, 'gong2', layer((0, clang(2, 1.4, -2.0), 0), (0.0, clang(1, 0.4, -1.0), -6)), 'attaque')

    # terrier : il s'enfonce, la terre s'effondre sur lui
    write(m, 'terrier', layer((0, dig(3, 0.6, -2.5), 0), (0.15, rockslide(0.3, 1.2, -2.0), -4), (0.2, rumble(0.0, 1.2, -1.0), -6)), 'attaque')

    # sous_terre : quelque chose creuse sous vos pieds
    write(m, 'sous_terre', layer((0, rumble(0.2, 1.6, -2.0), 0), (0.2, dig(1, 0.5, -4.0), -10), (0.6, dig(0, 0.5, -4.0), -10)), 'attaque')

    # jaillit : la dalle eclate, il hurle
    write(m, 'jaillit', layer((0, rockslide(0.0, 1.4, -1.0), 0), (0.0, ghoul(2, 1.2, -2.5), -3), (0.0, lp(thud(-3, 0.5), 1800), -4)), 'attaque')

    # rale (2)
    write(m, 'rale1', layer((0, ghoul(3, 1.4, -2.0), 0)), 'voix')
    write(m, 'rale2', layer((0, ghoul(0, 1.0, -3.0), 0), (0.3, sniff(0.0, 0.6, -2.0, 416863), -8)), 'voix')

    # cri (2)
    write(m, 'cri1', layer((0, ghoul(1, 0.8, -2.0), 0)), 'voix')
    write(m, 'cri2', layer((0, shriek(1, 0.7, -3.0), 0)), 'voix')

    # mort : long rale, il tombe, la pelle sonne en tombant
    x = layer((0, glide(ghoul(2, 1.8, -2.0), 1.0, 0.85), 0), (0.55, lp(thud(-4, 0.5), 1500), -4), (0.7, clang(1, 0.6, -3.0), -6), (1.1, lp(thud(-5, 0.6), 1400), -5))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : il renifle la terre ; la lanterne grince
    write(m, 'ambiance1', layer((0, sniff(0.0, 1.2, -2.0, 446826), 0), (0.6, ghoul(0, 0.6, -4.0), -12)), 'ambiance')
    write(m, 'ambiance2', layer((0, creak(1, d=0.8, st=3.0), 0), (0.5, creak(1, 0.3, 0.6, 4.0), -4)), 'ambiance')


# ------------------------------------------------------------------------------------------------ Galion des Brumes

def wetstep(i=0, st=0.0):
    return T('gal_footsteps_wet', 326543, (0.02, 0.38, 0.78, 1.11)[i], 0.34, st, 0.002, 0.12)   # vrai pied mouille qui claque


def drip(i=0, d=0.6, st=0.0):
    sid, t = ((424845, 0.0), (506074, 0.05), (424845, 0.55))[i]
    return T('mdj_galion_drip', sid, t, d, st, 0.002, 0.2)                  # vraies gouttes qui tombent


def splash(i=0, d=0.8, st=0.0):
    sid, g, t = ((442773, 'mdj_galion_bigsplash', 0.0), (469608, 'mdj_galion_bigsplash', 0.0), (676380, 'mdj_galion_bigsplash', 0.0),
                 (867462, 'mdj_galion_splash', 0.0), (867498, 'mdj_galion_splash', 0.05))[i]
    return T(g, sid, t, d, st, 0.002, 0.3)                                  # vraie eau qui gicle


def surf(t=6.4, d=1.6, st=0.0):
    return T('gal_ocean', 587098, t, d, st, 0.04, 0.6)                     # vraie vague qui deferle


def gurgle(i=0, d=1.0, st=0.0):
    sid, t = ((726516, 0.0), (167454, 1.0), (720820, 0.0), (167454, 3.3))[i]
    return T('gal_gurgle', sid, t, d, st, 0.02, 0.3)                        # vrai gargouillis


def drowned(i=0, d=1.0, st=0.0):
    sid, t = ((754438, 0.1), (754441, 0.08), (463721, 0.6), (244320, 5.0), (244320, 2.6))[i]
    return T('gal_zombie', sid, t, d, st, 0.01, 0.3)                        # vrai rale de noye


def stab(d=0.5, st=0.0):
    return T('mdj_galion_stab', 199796, 0.0, d, st, 0.001, 0.2)             # vraie lame qui perce


def swish(i=0, d=0.5, st=0.0):
    sid, t = ((877976, 0.0), (367182, 0.05))[i]
    return T('gal_sword_whoosh', sid, t, d, st, 0.002, 0.2)                 # vrai fouet d'air


def knife_throw(d=0.6, st=0.0):
    return T('gob_knife_throw', 196562, 0.1, d, st, 0.002, 0.2)             # vrai lancer


def rope_run(d=0.6, st=0.0):
    return T('mdj_galion_ropetaut', 391946, 0.0, d, st, 0.01, 0.2)          # vraie corde qui file


def rope_snatch(d=0.6, st=0.0):
    return T('mdj_galion_ropetaut', 802697, 1.25, d, st, 0.002, 0.25)       # vraie corde qui se tend d'un coup


def wood_hit(i=0, d=0.5, st=0.0):
    sid, t = ((569723, 0.0), (381617, 0.08))[i]
    return T('mdj_galion_woodhit', sid, t, d, st, 0.001, 0.2)               # vrai bois qui cogne


def noyeur(rng):
    m = 'noyeur'
    # pas (4) : pieds nus gorges d'eau qui claquent sur le pont
    for v in range(4):
        write(m, f'pas{v + 1}', layer((0, lp(wetstep(v, -1.0 - v * 0.3), 6000), 0)), 'pas')

    # goutte (2) : il ruisselle
    write(m, 'goutte1', layer((0, drip(0, 0.6, -1.0), 0)), 'detail')
    write(m, 'goutte2', layer((0, drip(1, 0.7, -2.0), 0)), 'detail')

    # estoc (2) : le harpon fend l'air et perce, l'eau gicle de la pointe
    write(m, 'estoc1', layer((0, swish(0, 0.45, -2.0), 0), (0.06, stab(0.45, -1.0), -2), (0.08, splash(4, 0.3, 0.0), -6)), 'attaque')
    write(m, 'estoc2', layer((0, swish(1, 0.45, -3.0), 0), (0.05, stab(0.45, -2.5), -2), (0.07, splash(3, 0.4, 1.0), -7)), 'attaque')

    # lance : le harpon part, la corde file derriere
    write(m, 'lance', layer((0, knife_throw(0.6, -4.0), 0), (0.04, swish(1, 0.5, -5.0), -4), (0.1, rope_run(0.6, 0.0), -6)), 'attaque')

    # touche : le fer se plante, l'eau gicle
    write(m, 'touche', layer((0, stab(0.5, -3.0), 0), (0.0, splash(3, 0.6, -1.0), -3), (0.02, wood_hit(1, 0.4, -2.0), -6)), 'attaque')

    # corde : la corde se tend d'un coup et ramene
    write(m, 'corde', layer((0, rope_snatch(0.5, -1.0), 0), (0.1, rope_run(0.7, -2.0), -4)), 'attaque')

    # deferlante : le harpon frappe le pont, une lame d'eau jaillit et deferle
    write(m, 'deferlante', layer((0, wood_hit(0, 0.4, -4.0), 0), (0.02, splash(0, 1.4, -2.0), -1), (0.12, surf(6.4, 1.6, -1.0), -2)), 'attaque')

    # gerbe (3) : l'eau retombe
    write(m, 'gerbe1', layer((0, splash(0, 1.0, 0.0), 0)), 'attaque')
    write(m, 'gerbe2', layer((0, splash(1, 1.0, -1.0), 0)), 'attaque')
    write(m, 'gerbe3', layer((0, splash(2, 1.0, -0.5), 0)), 'attaque')

    # gargouille (2) : il recrache de l'eau en grognant
    write(m, 'gargouille1', layer((0, gurgle(0, 1.0, -1.0), 0), (0.1, drowned(0, 0.8, -1.5), -5)), 'voix')
    write(m, 'gargouille2', layer((0, gurgle(1, 1.1, -1.0), 0), (0.2, drowned(1, 0.7, -1.0), -6)), 'voix')

    # cri (2)
    write(m, 'cri1', layer((0, drowned(1, 0.8, -1.5), 0), (0.0, gurgle(0, 0.6, 1.0), -7)), 'voix')
    write(m, 'cri2', layer((0, drowned(2, 0.9, -1.0), 0)), 'voix')

    # mort : long rale noye, il s'affale dans une gerbe d'eau
    x = layer((0, glide(drowned(4, 1.6, -1.0), 1.0, 0.9), 0), (0.3, gurgle(3, 1.0, -1.5), -5), (1.05, splash(1, 1.0, -2.0), -2), (1.1, wood_hit(1, 0.4, -4.0), -6))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : l'eau gargouille dans sa gorge ; il ruisselle et rale
    write(m, 'ambiance1', layer((0, gurgle(2, 1.2, -1.0), 0), (0.3, drip(2, 0.6, -1.0), -8)), 'ambiance')
    write(m, 'ambiance2', layer((0, drowned(3, 1.2, -1.0), 0), (0.2, gurgle(1, 0.8, -2.0), -8)), 'ambiance')



def crab_legs(i=0, st=0.0):
    sid, t = ((761559, 0.14), (761559, 0.8), (321604, 0.03), (761559, 1.04))[i]
    return T('mdj_galion_crabwalk', sid, t, 0.28, st, 0.002, 0.1)            # vraies pattes de crabe qui cliquettent


def snap(i=0, st=0.0):
    sid, t = ((364730, 0.25), (559973, 0.57), (733174, 0.0))[i]
    return T('mdj_galion_snap', sid, t, 0.3, st, 0.001, 0.15)                 # vrai claquement sec


def shell_crack(i=0, d=0.5, st=0.0):
    sid, t = ((627927, 0.0), (150479, 0.0), (390321, 0.46))[i]
    return T('mdj_galion_crack', sid, t, d, st, 0.001, 0.2)                  # vraie coquille qui craque


def barrel_smash(d=0.8, st=0.0):
    return T('mdj_galion_woodroll', 66772, 0.03, d, st, 0.002, 0.3)          # vrai baril qui se fracasse


def drum(d=0.6, st=0.0):
    return T('mdj_galion_barrelhit', 524817, 0.0, d, st, 0.002, 0.3)         # vrai fut qui resonne sourdement


def spin_whoosh(i=0, d=1.0, st=0.0):
    sid, t = ((719638, 0.0), (877983, 0.0))[i]
    return T('mdj_galion_spin', sid, t, d, st, 0.02, 0.3)                    # vrai tournoiement


def bubbling(i=0, d=0.8, st=0.0):
    sid = (398031, 398028, 398025)[i]
    return T('mdj_galion_blow', sid, 0.0, d, st, 0.01, 0.2)                  # vraies bulles soufflees


def pop(i=0, st=0.0):
    sid, t, d = ((683587, 0.0, 0.3), (411462, 0.13, 0.3), (253956, 0.0, 0.22))[i]
    return T('mdj_galion_pop', sid, t, d, st, 0.001, 0.1)                    # vraie bulle qui eclate


def crabesque(rng):
    m = 'crabesque'
    # pas (4) : six pattes pointues qui cliquettent sur le pont
    for v in range(4):
        write(m, f'pas{v + 1}', layer((0, crab_legs(v, -1.0 - v * 0.4), 0)), 'pas')

    # clac (3) : la grosse pince claque a vide
    write(m, 'clac1', layer((0, snap(0, -3.0), 0), (0.0, shell_crack(2, 0.3, -2.0), -6)), 'detail')
    write(m, 'clac2', layer((0, snap(1, -4.0), 0), (0.01, wood_hit(1, 0.3, 2.0), -8)), 'detail')
    write(m, 'clac3', layer((0, snap(2, -2.0), 0), (0.04, snap(0, -1.0), -4)), 'detail')

    # pince (2) : la pince se referme et broie
    write(m, 'pince1', layer((0, snap(1, -5.0), 0), (0.0, shell_crack(0, 0.5, -3.0), -2), (0.0, wood_hit(0, 0.4, -5.0), -5)), 'attaque')
    write(m, 'pince2', layer((0, snap(0, -5.0), 0), (0.0, shell_crack(1, 0.5, -2.0), -3), (0.02, drum(0.4, 2.0), -7)), 'attaque')

    # rentre : tout rentre dans le baril, le bois resonne
    write(m, 'rentre', layer((0, crab_legs(0, 2.0), -2), (0.05, crab_legs(1, 3.0), -3), (0.15, drum(0.6, 0.0), 0), (0.2, creak(1, d=0.5, st=-2.0), -6)), 'attaque')

    # toupie : le baril tournoie
    write(m, 'toupie', layer((0, spin_whoosh(0, 1.2, -2.0), 0), (0.0, spin_whoosh(1, 0.9, -3.0), -5)), 'attaque')

    # choc (2) : le baril percute
    write(m, 'choc1', layer((0, drum(0.6, -2.0), 0), (0.0, wood_hit(0, 0.4, -3.0), -3)), 'attaque')
    write(m, 'choc2', layer((0, barrel_smash(0.6, -1.0), 0), (0.0, drum(0.5, -4.0), -4)), 'attaque')

    # souffle : il gonfle et souffle ses bulles
    write(m, 'souffle', layer((0, bubbling(0, 1.1, -1.0), 0), (0.1, bubbling(1, 1.0, 1.0), -5)), 'attaque')

    # bulle (3)
    for v in range(3):
        write(m, f'bulle{v + 1}', layer((0, pop(v, -1.0 - v), 0)), 'attaque')

    # siffle (2) : crachotement d'ecume, sifflement de la bouche
    write(m, 'siffle1', layer((0, hiss(0.7, -2.0), 0), (0.0, bubbling(2, 0.6, 0.0), -4)), 'voix')
    write(m, 'siffle2', layer((0, bubbling(1, 0.8, 2.0), 0), (0.15, hiss(0.5, -3.0), -6)), 'voix')

    # cri (2) : crissement de carapace et bulles
    write(m, 'cri1', layer((0, shell_crack(2, 0.4, 0.0), 0), (0.0, bubbling(0, 0.5, 2.0), -4)), 'voix')
    write(m, 'cri2', layer((0, crab_legs(2, 2.0), 0), (0.0, hiss(0.4, 0.0), -6)), 'voix')

    # mort : le baril bascule et cogne, les pattes s'agitent puis plus rien, dernieres bulles
    x = layer((0, crab_legs(2, 1.0), 0), (0.3, drum(0.6, -3.0), 0), (0.35, wood_hit(0, 0.4, -4.0), -4), (0.8, bubbling(2, 1.0, -1.0), -6))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : le baril grince ; quelques bulles
    write(m, 'ambiance1', layer((0, creak(0, d=0.8, st=-3.0), 0), (0.4, crab_legs(3, 0.0), -8)), 'ambiance')
    write(m, 'ambiance2', layer((0, bubbling(2, 1.0, -1.0), 0), (0.5, pop(2, -2.0), -6)), 'ambiance')



def cannon(i=0, d=1.2, st=0.0):
    sid, g, t = ((184651, 'gal_cannon', 0.0), (621003, 'gal_cannon_real', 0.0))[i]
    return T(g, sid, t, d, st, 0.001, 0.5)                                   # vrai coup de canon


def blast(i=0, d=1.5, st=0.0):
    sid, g, t = ((563010, 'gal_cannon_real', 0.75), (372086, 'gal_explosion', 0.0), (132861, 'gal_explosion', 0.1))[i]
    return T(g, sid, t, d, st, 0.002, 0.6)                                   # vraie explosion


def bomb_whistle(d=1.25, st=0.0):
    return T('mdj_galion_whistle', 882286, 2.0, d, st, 0.05, 0.03)           # vraie bombe qui siffle en tombant


def fuse(i=0, d=0.8, st=0.0):
    sid, t = ((237407, 0.0), (372186, 0.3), (237402, 0.2))[i]
    return T('mdj_galion_fuse', sid, t, d, st, 0.01, 0.2)                    # vraie meche qui grésille


def fire_whoosh(i=0, d=0.6, st=0.0):
    sid, t = ((244926, 0.2), (530355, 0.0))[i]
    return T('mdj_crypte_fireburst', sid, t, d, st, 0.005, 0.25)             # vraie flamme qui fouette l'air


def match_burn(d=0.8, st=0.0):
    return T('mdj_crypte_crackle', 437547, 0.0, d, st, 0.02, 0.25)           # vraies allumettes qui brulent


def ghost(i=0, d=1.0, st=0.0):
    sid, g, t = ((329519, 'gal_ghost', 0.0), (643741, 'gal_ghost', 0.0), (204962, 'gal_ghost', 0.8), (204966, 'mdj_crypte_moan', 0.0),
                 (204965, 'gal_ghost', 0.0), (204963, 'gal_ghost', 0.8))[i]
    return T(g, sid, t, d, st, 0.03, 0.4)                                    # vraie plainte de spectre


def ghost_laugh(t=0.3, d=1.2, st=0.0):
    return T('gal_man_growl', 840341, t, d, st, 0.02, 0.3)                    # vrai ricanement d'outre-tombe


def wind(d=0.9, st=0.0):
    return T('gal_wind_howl', 673323, 2.1, d, st, 0.1, 0.3)                  # vrai vent qui siffle


def mortier(rng):
    m = 'mortier'
    # flotte (2) : la brume siffle sous lui
    write(m, 'flotte1', layer((0, wind(0.9, -1.0), 0)), 'pas')
    write(m, 'flotte2', layer((0, ghost(5, 0.9, 0.0), 0)), 'pas')

    # meche (2)
    write(m, 'meche1', layer((0, fuse(0, 0.8, 0.0), 0)), 'detail')
    write(m, 'meche2', layer((0, fuse(1, 0.9, -1.0), 0)), 'detail')

    # tir (3) : le mortier tonne
    write(m, 'tir1', layer((0, cannon(0, 1.3, 0.0), 0), (0.0, blast(2, 0.8, 2.0), -8)), 'attaque')
    write(m, 'tir2', layer((0, cannon(1, 1.3, 0.0), 0)), 'attaque')
    write(m, 'tir3', layer((0, cannon(0, 1.3, -1.5), 0), (0.0, cannon(1, 0.8, 1.0), -6)), 'attaque')

    # sifflement (2) : la bombe tombe
    write(m, 'sifflement1', layer((0, bomb_whistle(1.25, 0.0), 0)), 'attaque')
    write(m, 'sifflement2', layer((0, bomb_whistle(1.25, 1.0), 0)), 'attaque')

    # explosion (3)
    write(m, 'explosion1', layer((0, blast(0, 1.6, 0.0), 0)), 'attaque')
    write(m, 'explosion2', layer((0, blast(1, 1.5, -1.0), 0), (0.0, cannon(1, 0.5, -2.0), -6)), 'attaque')
    write(m, 'explosion3', layer((0, cannon(1, 1.4, -3.0), 0), (0.05, blast(2, 1.0, 0.0), -4)), 'attaque')

    # fauche (2) : la meche ardente fend l'air
    write(m, 'fauche1', layer((0, fire_whoosh(0, 0.6, 0.0), 0), (0.0, swish(0, 0.4, -2.0), -6)), 'attaque')
    write(m, 'fauche2', layer((0, fire_whoosh(1, 0.6, -1.0), 0), (0.0, swish(1, 0.4, -3.0), -6)), 'attaque')

    # brule
    write(m, 'brule', layer((0, match_burn(0.8, 0.0), 0), (0.1, fuse(2, 0.6, 0.0), -5)), 'attaque')

    # ricane (2)
    write(m, 'ricane1', layer((0, ghost_laugh(0.3, 1.2, 1.0), 0)), 'voix')
    write(m, 'ricane2', layer((0, ghost_laugh(1.5, 1.0, 1.5), 0)), 'voix')

    # cri (2)
    write(m, 'cri1', layer((0, ghost(0, 0.8, 1.0), 0)), 'voix')
    write(m, 'cri2', layer((0, ghost(1, 0.8, 0.5), 0)), 'voix')

    # mort : long gemissement qui s'eteint dans le vent
    write(m, 'mort', layer((0, glide(ghost(2, 1.8, 0.0), 1.0, 0.85), 0), (0.5, wind(1.4, -1.0), -6)), 'mort')

    # ambiance (2)
    write(m, 'ambiance1', layer((0, ghost(3, 1.4, 0.0), 0)), 'ambiance')
    write(m, 'ambiance2', layer((0, ghost(4, 1.5, 0.0), 0), (0.4, fuse(0, 0.5, 0.0), -10)), 'ambiance')


# ---------------------------------------------------------------------------------------------- Galion : Goelande
def gull(i=0, d=0.6, st=0.0):
    sid, g, t = ((263786, 'mdj_galion_gull', 0.0), (496203, 'mdj_galion_gull', 0.45), (73497, 'mdj_galion_gullcall', 1.85),
                 (75195, 'mdj_galion_gull', 1.18), (496203, 'mdj_galion_gull', 1.85), (496203, 'mdj_galion_gull', 2.8),
                 (73497, 'mdj_galion_gullcall', 2.92), (75195, 'mdj_galion_gull', 0.1))[i]
    return T(g, sid, t, d, st, 0.005, min(0.2, d / 3))                    # vrai goeland qui crie


def gulls(i=0, t=0.0, d=1.2, st=0.0):
    sid, g = ((561797, 'mdj_galion_gulls'), (468836, 'mdj_galion_gull'), (510204, 'mdj_galion_gulls'))[i]
    return T(g, sid, t, d, st, 0.03, 0.3)                                   # vraie colonie de mouettes


def big_wing(i=0, d=0.4, st=0.0):
    sid, t = ((651753, 0.7), (362405, 1.22), (651753, 1.32), (362405, 2.1))[i]
    return T('mdj_galion_bigwings', sid, t, d, st, 0.004, 0.12)             # vrai battement de grandes ailes


def flutter(d=1.2, st=0.0):
    return T('mdj_galion_bigwings', 651753, 0.7, d, st, 0.01, 0.3)          # vraies ailes qui froufroutent


def gust_wind(i=0, t=0.0, d=1.2, st=0.0):
    sid, t0 = ((688085, 0.1), (738085, 0.0), (381853, 0.0))[i]
    return T('mdj_galion_gust', sid, t0 + t, d, st, 0.01, 0.3)             # vraie rafale


def pass_by(i=0, d=1.0, st=0.0):
    sid, g, t = ((877978, 'mdj_galion_whoosh', 0.0), (164207, 'mdj_galion_feathers', 0.0), (164201, 'mdj_galion_feathers', 0.0))[i]
    return T(g, sid, t, d, st, 0.004, 0.25)                                 # vrai oiseau qui passe en piqué


def feathers(i=0, d=0.5, st=0.0):
    sid, t = ((594517, 1.55), (688554, 0.08), (494797, 0.0))[i]
    return T('mdj_galion_feathers', sid, t, d, st, 0.003, 0.15)             # vraies plumes, vrai tissu


def goelande(rng):
    m = 'goelande'
    # aile (3) : grandes ailes qui battent
    write(m, 'aile1', layer((0, big_wing(0, 0.35, 0.0), 0)), 'detail')
    write(m, 'aile2', layer((0, big_wing(1, 0.4, 1.5), 0)), 'detail')
    write(m, 'aile3', layer((0, big_wing(2, 0.32, 0.5), 0)), 'detail')

    # piaule (3) : vrais goelands, a peine assombris
    write(m, 'piaule1', layer((0, gull(0, 0.4, -0.5), 0)), 'voix')
    write(m, 'piaule2', layer((0, gull(1, 0.65, 0.0), 0)), 'voix')
    write(m, 'piaule3', layer((0, gull(7, 0.9, -1.0), 0)), 'voix')

    # plonge : piqué qui passe, un cri bref par-dessus
    write(m, 'plonge', layer((0, pass_by(0, 1.0, 0.0), 0), (0.05, gull(0, 0.4, 0.5), -9)), 'attaque')

    # griffe (2) : serres qui lacerent
    write(m, 'griffe1', layer((0, claws(0), 0), (0.0, tear(0.0, 0.4), -4), (0.0, swipe(1.0, 0.35), -6)), 'attaque')
    write(m, 'griffe2', layer((0, claws(2, -1.0), 0), (0.0, tear(-1.0, 0.4), -4)), 'attaque')

    # sillage : brume qui siffle derriere elle
    write(m, 'sillage', layer((0, pass_by(1, 0.9, 0.0), 0), (0.0, gust_wind(2, 0.0, 0.8, 0.0), -8)), 'attaque')

    # cri : le grand cri de la nuee, une plainte de spectre tres bas dessous
    write(m, 'cri', layer((0, gull(6, 0.8, -1.0), 0), (0.0, gull(2, 0.9, -1.5), -5), (0.05, ghost(1, 1.0, 0.0), -12)), 'voix')

    # nuee (2) : mouettes qui fondent en criant, froissement d'ailes
    write(m, 'nuee1', layer((0, gulls(0, 0.0, 1.3, 0.0), 0), (0.0, flutter(1.2, 1.0), -5)), 'attaque')
    write(m, 'nuee2', layer((0, gulls(1, 0.2, 1.3, 0.0), 0), (0.1, big_wing(3, 0.6, 1.0), -6)), 'attaque')

    # touche (2) : une mouette de brume eclate en plumes
    write(m, 'touche1', layer((0, feathers(0, 0.5, 0.0), 0), (0.0, pass_by(2, 0.4, 2.0), -6)), 'attaque')
    write(m, 'touche2', layer((0, feathers(1, 0.45, 0.0), 0), (0.0, feathers(2, 0.3, 0.0), -4)), 'attaque')

    # bourrasque : coup d'ailes et rafale
    write(m, 'bourrasque', layer((0, big_wing(1, 0.45, 0.0), 0), (0.03, gust_wind(0, 0.0, 1.3, 0.0), -1), (0.05, gust_wind(1, 0.0, 1.0, 0.0), -6)),
          'attaque')

    # blesse (2) : glapissements
    write(m, 'blesse1', layer((0, gull(3, 0.6, 0.0), 0)), 'voix')
    write(m, 'blesse2', layer((0, gull(4, 0.7, 1.0), 0)), 'voix')

    # mort : long cri qui retombe, plumes, le vent l'emporte
    write(m, 'mort', layer((0, glide(gull(5, 0.95, 0.0), 1.0, 0.88), 0), (0.3, feathers(0, 0.5, -1.0), -6), (0.4, wind(1.2, -1.0), -8)), 'mort')

    # ambiance (2) : mouettes au loin dans le vent
    write(m, 'ambiance1', layer((0, lp(gulls(2, 2.0, 2.5, 0.0), 3500), 0), (0.0, wind(2.0, -1.0), -10)), 'ambiance')
    write(m, 'ambiance2', layer((0, lp(gulls(0, 3.0, 2.0, 0.0), 3000), 0)), 'ambiance')


# ---------------------------------------------------------------------------------------------- Galion : Brumelin
def ship_bell(i=0, d=2.0, st=0.0):
    sid, t = ((353233, 0.05), (468847, 0.5), (665100, 0.0), (468847, 2.05), (353232, 0.33))[i]
    return T('mdj_galion_bell', sid, t, d, st, 0.002, min(0.6, d / 3))       # vraie cloche de navire


def bell_drop(d=1.2, st=0.0):
    return T('mdj_galion_handbell', 396551, 1.95, d, st, 0.004, 0.3)       # vraie cloche qui tombe et roule


def whisper(i=0, t=None, d=1.4, st=0.0):
    sid, t0 = ((489897, 0.1), (234044, 0.25), (570851, 2.2), (211872, 1.05))[i]
    return T('mdj_galion_whisper', sid, t0 if t is None else t, d, st, 0.03, 0.3)   # vrais chuchotements


def cloth(i=0, d=0.7, st=0.0):
    sid, t = ((391945, 0.0), (877979, 0.0), (494797, 0.0))[i]
    return T('mdj_galion_cloth', sid, t, d, st, 0.003, 0.15)                # vraie toile qui claque


def ghost_woosh(t=0.0, d=1.2, st=0.0):
    return T('mdj_galion_ghostwoosh', 856169, t, d, st, 0.02, 0.3)         # vrai souffle de brume


def brumelin(rng):
    m = 'brumelin'
    # flotte (2) : le linceul bruisse
    write(m, 'flotte1', layer((0, cloth(0, 0.7, -1.0), 0)), 'pas')
    write(m, 'flotte2', layer((0, cloth(1, 0.8, -2.0), 0)), 'pas')

    # griffe (3) : griffes d'os qui fendent l'air
    write(m, 'griffe1', layer((0, swipe(0.0, 0.45), 0), (0.0, T('mdj_galion_ghostwoosh', 803773, 0.0, 0.22, 0.0, 0.002, 0.08), -6)), 'attaque')
    write(m, 'griffe2', layer((0, swish(0, 0.45, -1.0), 0)), 'attaque')
    write(m, 'griffe3', layer((0, swipe(-1.5, 0.45), 0), (0.0, swish(1, 0.35, 1.0), -5)), 'attaque')

    # touche (2)
    write(m, 'touche1', layer((0, tear(0.0, 0.4), 0), (0.0, claws(1), -4)), 'attaque')
    write(m, 'touche2', layer((0, tear(-1.5, 0.45), 0)), 'attaque')

    # dissout : se dechire en brume ; surgit : s'en reforme
    write(m, 'dissout', layer((0, ghost_woosh(0.0, 1.2, 0.0), 0), (0.15, cloth(1, 0.8, 0.0), -6)), 'attaque')
    write(m, 'surgit', layer((0, ghost_woosh(1.3, 0.9, 1.0), 0), (0.0, whisper(1, 0.0, 0.6, 0.0), -6), (0.05, cloth(0, 0.6, 0.0), -4)), 'attaque')

    # cloche (3) : la cloche de brume du galion
    write(m, 'cloche1', layer((0, ship_bell(0, 2.2, 0.0), 0)), 'attaque')
    write(m, 'cloche2', layer((0, ship_bell(1, 1.5, 0.0), 0)), 'attaque')
    write(m, 'cloche3', layer((0, ship_bell(2, 2.0, -1.0), 0)), 'attaque')

    # brouillard : le banc monte, souffle sourd et vent
    write(m, 'brouillard', layer((0, lp(wind(1.8, -2.0), 2500), 0), (0.0, gust_wind(1, 0.0, 1.2, -2.0), -5), (0.2, ghost(4, 1.6, 0.0), -11)), 'attaque')

    # murmure (2)
    write(m, 'murmure1', layer((0, whisper(0, None, 1.6, 0.0), 0)), 'voix')
    write(m, 'murmure2', layer((0, whisper(1, None, 1.4, 0.0), 0)), 'voix')

    # cri (2)
    write(m, 'cri1', layer((0, ghost(0, 0.8, 0.0), 0), (0.0, whisper(3, None, 0.6, 0.0), -9)), 'voix')
    write(m, 'cri2', layer((0, ghost(5, 0.9, -1.0), 0)), 'voix')

    # mort : long gemissement, le linceul retombe, la cloche tombe et roule
    write(m, 'mort', layer((0, glide(ghost(2, 1.6, 0.0), 1.0, 0.9), 0), (0.9, cloth(0, 0.6, -2.0), -4), (1.2, bell_drop(1.2, 0.0), -3)), 'mort')

    # ambiance (2) : une cloche au loin dans la brume, des chuchotements
    write(m, 'ambiance1', layer((0, lp(ship_bell(3, 2.4, 0.0), 2500), 0), (0.0, wind(2.2, -1.0), -10)), 'ambiance')
    write(m, 'ambiance2', layer((0, lp(whisper(2, None, 2.0, 0.0), 4000), 0)), 'ambiance')



# ------------------------------------------------------------------------------------------------ Grotte Mycelienne : Sporgeon
# Brute champignon qui marche sur les poings : vraie creature en colere (rugissement profond), vrai ours, vrai halètement de
# chien pour le souffle ; vrais corps lourds qui tombent dans la terre, vrais coups sourds pour les poings et le torse (un
# coeur « dumpf » pour le creux du tambour), vraie boue sous les pas, vraie terre qu'on creuse et vraie chair mouillee qui
# gicle quand les champignons jaillissent, vraies bouffees d'air et vrai aerosol pour les spores.

def creature(t=0.2, d=1.0, st=0.0):
    return T('mdj_grotte_breath', 546400, t, d, st, 0.02, 0.3)              # vraie creature en colere (rugissement)


def groan(d=0.8, st=0.0, t=0.8):
    return T('mdj_grotte_gorilla', 460031, t, d, st, 0.02, 0.25)            # vrai grognement-soupir de grand singe


def pant(t=2.1, d=1.0, st=0.0):
    return T('mdj_grotte_breath', 483702, t, d, st, 0.02, 0.25)             # vrai souffle lourd de bete


def body_fall(t=0.0, d=0.9, st=0.0):
    return T('mdj_grotte_ground', 504626, t, d, st, 0.002, 0.3)             # vrai corps tres lourd qui tombe dans la terre


def dirt_hit(t=0.27, d=0.4, st=0.0):
    return T('mdj_grotte_ground', 319222, t, d, st, 0.002, 0.15)            # vraie pierre qui frappe la terre


def knuckle(t=0.06, d=0.28, st=0.0):
    return T('mdj_grotte_ground', 536766, t, d, st, 0.001, 0.1)             # vrai coup sourd au sol


def slam_hit(d=0.8, st=0.0):
    return T('mdj_grotte_thump', 879268, 0.0, d, st, 0.001, 0.3)            # vrai impact lourd


def body_hit(d=0.6, st=0.0):
    return T('mdj_grotte_thump', 685204, 0.04, d, st, 0.001, 0.2)           # vrai coup dans un corps


def dumpf(t=0.0, d=0.3, st=0.0):
    return T('mdj_grotte_chest', 540985, t, d, st, 0.001, 0.1)              # vrai battement sourd (creux de la poitrine)


def mud(t=0.15, d=0.42, st=0.0):
    return T('mdj_grotte_mudstep', 488069, t, d, st, 0.003, 0.12)           # vrai pas dans la boue


def gsquelch(sid=649982, t=0.0, d=0.5, st=0.0):
    return T('mdj_grotte_squelch', sid, t, d, st, 0.002, 0.15)              # vraie chair mouillee qui gicle


def dig(t=0.27, d=0.6, st=0.0):
    return T('mdj_grotte_roots', 82722, t, d, st, 0.003, 0.2)               # vraie terre qu'on creuse


def smash(t=0.34, d=0.7, st=0.0):
    return T('mdj_grotte_crumble', 512243, t, d, st, 0.003, 0.25)           # vraie pierre qui eclate et s'ecroule


def squish_step(t=0.02, d=0.38, st=0.0):
    return T('geo_heavy_steps', 866957, t, d, st, 0.002, 0.12)              # vrai pas lourd qui ecrase la terre molle


def deep_whoosh(d=0.9, st=0.0):
    return T('geo_whoosh_heavy', 877977, 0.0, d, st, 0.02, 0.3)             # vrai souffle grave


def sporgeon(rng):
    m = 'sporgeon'
    # pas (4) : un poing lourd dans la terre humide
    for k, (t, st) in enumerate(((0.15, -2.0), (0.99, -1.0), (1.35, -2.5), (1.75, -1.5))):
        write(m, f'pas{k + 1}', layer((0, squish_step((0.02, 0.42, 0.76, 1.0)[k], 0.36, st), 0), (0.0, lp(mud(t, 0.35, st), 2500), -7)), 'pas')

    # grogne (3) : souffle de bete et grognement court
    write(m, 'grogne1', layer((0, creature(0.2, 0.6, -1.0), 0)), 'voix')
    write(m, 'grogne2', layer((0, groan(0.8, -1.0), 0), (0.0, pant(0.2, 0.6, -1.0), -8)), 'voix')
    write(m, 'grogne3', layer((0, groan(0.6, 0.5, 0.75), 0), (0.0, creature(0.2, 0.4, 0.0), -9)), 'voix')

    # leve : il inspire en levant les poings, l'air fend
    write(m, 'leve', layer((0, swell(deep_whoosh(0.8, -1.0), 0.4), 0), (0.0, pant(2.1, 0.7, -1.0), -5)), 'attaque')

    # martele (2) : les poings s'abattent, la terre encaisse et retombe
    write(m, 'martele1', layer((0, slam_hit(0.8, -2.0), 0), (0.0, body_fall(0.0, 0.9, -1.5), -2), (0.05, dirt_hit(0.71, 0.5, -1.0), -5)), 'attaque')
    write(m, 'martele2', layer((0, body_fall(0.0, 1.0, -2.0), 0), (0.0, slam_hit(0.7, -1.0), -3), (0.12, smash(1.08, 0.7, -1.0), -8)), 'attaque')

    # jaillit (3) : les champignons percent la terre et giclent
    write(m, 'jaillit1', layer((0, dig(0.27, 0.5, 1.0), 0), (0.03, gsquelch(649982, 0.0, 0.5, 0.0), -3)), 'attaque')
    write(m, 'jaillit2', layer((0, dig(0.75, 0.45, 0.5), 0), (0.02, gsquelch(536765, 0.0, 0.5, 1.0), -3)), 'attaque')
    write(m, 'jaillit3', layer((0, dig(1.19, 0.5, 0.0), 0), (0.0, gsquelch(734835, 0.0, 0.45, 0.5), -2), (0.08, smash(2.65, 0.5, 1.0), -10)), 'attaque')

    # ruee : rugissement de charge et souffle
    write(m, 'ruee', layer((0, creature(1.5, 1.0, 0.0), 0), (0.1, deep_whoosh(0.9, 0.0), -8)), 'attaque')

    # galop (4) : poings et pieds qui martelent au galop
    for k, (t, st) in enumerate(((1.75, -2.0), (2.22, -1.5), (2.55, -2.5), (2.89, -1.0))):
        write(m, f'galop{k + 1}', layer((0, squish_step((0.42, 0.02, 1.0, 0.76)[k], 0.3, st - 1.0), 0), (0.0, lp(body_fall(0.0, 0.3, -2.0), 1500), -6)), 'pas')

    # choc : il percute
    write(m, 'choc', layer((0, body_hit(0.6, -2.0), 0), (0.0, slam_hit(0.6, -1.0), -3), (0.02, gsquelch(840618, 0.0, 0.4, -1.0), -8)), 'attaque')

    # tambour (3) : coups sur la poitrine creuse
    write(m, 'tambour1', layer((0, dumpf(0.0, 0.3, -2.0), 0), (0.0, lp(slam_hit(0.4, -3.0), 1400), -5)), 'attaque')
    write(m, 'tambour2', layer((0, dumpf(0.26, 0.3, -1.5), 0), (0.0, lp(slam_hit(0.4, -2.5), 1400), -5)), 'attaque')
    write(m, 'tambour3', layer((0, dumpf(0.12, 0.35, -3.0), 0), (0.0, lp(slam_hit(0.5, -3.5), 1200), -3), (0.0, lp(body_fall(0.0, 0.5, -2.0), 1500), -6)), 'attaque')

    # rugit : grand rugissement, l'ours gronde dessous
    write(m, 'rugit', layer((0, creature(0.2, 1.4, -1.0), 0), (0.1, bear(1.2, -1.0), -10)), 'voix')

    # spores (2) : le chapeau crache ses spores
    write(m, 'spores1', layer((0, puff(-2, 0.8), 0), (0.05, hiss(0.9, -2), -6)), 'attaque')
    write(m, 'spores2', layer((0, puff(-3, 0.9, 442873), 0), (0.04, hiss(1.0, -3, 267709, 0.5), -7)), 'attaque')

    # cri (2)
    write(m, 'cri1', layer((0, creature(0.2, 0.5, 1.0), 0)), 'voix')
    write(m, 'cri2', layer((0, groan(0.7, 1.0), 0), (0.0, bear(0.5, 0.0), -8)), 'voix')

    # mort : long rale qui retombe, il s'abat dans la terre, les spores s'echappent
    write(m, 'mort', layer((0, glide(creature(1.5, 1.4, 0.0), 1.0, 0.88), 0), (0.85, body_fall(0.0, 1.1, -2.5), -1), (1.3, puff(-3, 0.9, 442873), -6)), 'mort')

    # ambiance (2) : souffle lourd, bouffee de spores
    write(m, 'ambiance1', layer((0, pant(2.1, 1.2, -1.0), 0), (0.3, puff(-2, 0.8), -10)), 'ambiance')
    write(m, 'ambiance2', layer((0, groan(0.9, -1.5), 0), (0.0, pant(0.2, 1.0, -1.5), -6)), 'ambiance')


def pig(sid=233181, t=0.2, d=0.6, st=-1.5):
    g = {233181: 'mdj_grotte_squeal', 620080: 'mdj_grotte_squeal', 233182: 'mdj_grotte_snort'}.get(sid, 'mdj_grotte_pig')
    return T(g, sid, t, d, st, 0.01, 0.15)                                  # vrai cochon qui grogne


def pig_scream(sid=365141, t=0.02, d=0.6, st=-1.0):
    return T('mdj_grotte_scream', sid, t, d, st, 0.005, 0.2)                # vrai cochon qui crie


def sniff(t=1.5, d=0.8, st=-1.0):
    return T('mdj_grotte_sniff', 446826, t, d, st, 0.02, 0.15)              # vrai museau qui renifle


def fork_dig(t=0.48, d=0.4, st=0.0):
    return T('mdj_grotte_dig', 707538, t, d, st, 0.003, 0.12)               # vraie terre fouillee


def shovel(d=0.6, st=0.0):
    return T('mdj_grotte_dig', 849840, 0.0, d, st, 0.003, 0.15)             # vraie pelletee de terre


def splat(sid=495117, t=0.0, d=0.5, st=0.0):
    return T('mdj_grotte_splat', sid, t, d, st, 0.002, 0.15)                # vraie chose molle qui s'ecrase


def bamboo(sid=850168, d=0.5, st=0.0):
    return T('mdj_grotte_swish', sid, 0.0, d, st, 0.002, 0.15)              # vraie baguette qui fend l'air


def rustle(t=0.66, d=0.6, st=0.0):
    return T('mdj_grotte_rustle', 734230, t, d, st, 0.01, 0.2)              # vraies herbes seches froissees


def truffard(rng):
    m = 'truffard'
    # pas (4) : sabots dans la terre molle (fenetres d'une vraie marche dans la boue)
    for k, (t, st) in enumerate(((0.16, 2.0), (0.69, 1.0), (1.59, 2.5), (2.51, 1.5))):
        write(m, f'pas{k + 1}', layer((0, T('mdj_grotte_mudstep', 488068, t, 0.36, st, 0.003, 0.12), 0)), 'pas')

    # grogne (3) : vrais grognements de cochon, un peu plus graves
    write(m, 'grogne1', layer((0, pig(233169, 0.4, 0.55, -1.5), 0)), 'voix')
    write(m, 'grogne2', layer((0, pig(233170, 0.4, 0.6, -2.0), 0)), 'voix')
    write(m, 'grogne3', layer((0, pig(442907, 0.0, 0.38, -2.0), 0), (0.2, pig(233182, 0.4, 0.5, -1.5), -4)), 'voix')

    # renifle (2) : il flaire la terre en ronflant
    write(m, 'renifle1', layer((0, pig(233181, 0.2, 0.8, -1.5), 0), (0.1, sniff(1.5, 0.7, -1.0), -14)), 'voix')
    write(m, 'renifle2', layer((0, pig(233181, 2.1, 0.75, -1.5), 0)), 'voix')

    # boutoir (2) : la hure fend l'air vers le haut, un grognement sec
    write(m, 'boutoir1', layer((0, bamboo(877976, 0.5, -3.0), 0), (0.0, pig(473519, 0.1, 0.4, -1.5), -5)), 'attaque')
    write(m, 'boutoir2', layer((0, bamboo(850167, 0.5, -4.0), 0), (0.0, pig(442907, 0.0, 0.35, -1.0), -6)), 'attaque')

    # touche (2) : les defenses cognent dans le corps
    write(m, 'touche1', layer((0, body_fall(0.0, 0.45, 0.5), 0), (0.0, dirt_hit(0.27, 0.3, 1.0), -6)), 'attaque')
    write(m, 'touche2', layer((0, body_fall(0.0, 0.45, -0.5), 0), (0.0, dirt_hit(0.71, 0.3, 0.0), -7)), 'attaque')

    # fouille (2) : coups de groin dans la terre
    write(m, 'fouille1', layer((0, fork_dig(0.48, 0.35, 0.0), 0), (0.0, pig(233181, 1.9, 0.3, -1.0), -8)), 'attaque')
    write(m, 'fouille2', layer((0, fork_dig(1.86, 0.35, -0.5), 0), (0.0, pig(233182, 0.4, 0.3, -1.5), -9)), 'attaque')

    # lance : la tete se releve, la terre et les truffes volent
    write(m, 'lance', layer((0, shovel(0.6, 0.0), 0), (0.0, pig(620080, 1.2, 0.5, -1.5), -5), (0.05, bamboo(850165, 0.5, -2.0), -9)), 'attaque')

    # creve (3) : la truffe s'ecrase et crache son nuage
    write(m, 'creve1', layer((0, splat(495117, 0.0, 0.5, -1.0), 0), (0.03, puff(-2, 0.7), -5)), 'attaque')
    write(m, 'creve2', layer((0, splat(515620, 0.0, 0.5, -1.0), 0), (0.03, puff(-3, 0.8, 442873), -6)), 'attaque')
    write(m, 'creve3', layer((0, splat(719131, 0.0, 0.5, -0.5), 0), (0.02, hiss(0.7, -3), -7)), 'attaque')

    # herisse : la crete se dresse dans un froissement, il gronde
    write(m, 'herisse', layer((0, rustle(0.66, 0.8, -1.0), 0), (0.0, pig(620080, 0.8, 0.8, -2.0), -3)), 'attaque')

    # soies : la crete se vide, les soies sifflent en eventail
    write(m, 'soies', layer((0, rustle(1.18, 0.6, 1.0), 0), (0.03, bamboo(850168, 0.6, 1.0), -2), (0.09, bamboo(850166, 0.4, 2.5), -6)), 'attaque')

    # cri (2) : il couine de douleur
    write(m, 'cri1', layer((0, pig_scream(365141, 0.02, 0.55, -1.0), 0)), 'voix')
    write(m, 'cri2', layer((0, pig_scream(233153, 0.05, 0.6, -1.5), 0)), 'voix')

    # mort : long cri qui retombe, il tombe sur le flanc
    write(m, 'mort', layer((0, glide(pig_scream(365141, 0.02, 0.85, -1.0), 1.0, 0.9), 0), (0.65, pig(620080, 1.2, 0.8, -2.5), -6),
                           (0.9, body_fall(0.0, 0.8, -1.0), -3)), 'mort')

    # ambiance (2) : il fouine en grognant
    write(m, 'ambiance1', layer((0, pig(620080, 1.6, 1.0, -1.5), 0), (0.2, sniff(1.5, 0.6, -1.0), -10)), 'ambiance')
    write(m, 'ambiance2', layer((0, pig(233181, 2.2, 0.6, -1.5), 0), (0.5, pig(536746, 0.5, 0.6, -2.0), -4)), 'ambiance')


def g(grp, sid, t=0.0, d=0.6, st=0.0, a=0.005, r=0.15):
    return T('mdj_grotte_' + grp, sid, t, d, st, a, r)                     # vraie prise de la grotte (groupe court)


def sporelin(rng):
    m = 'sporelin'
    # flotte (2) : souffle d'air doux qui s'echappe du pore
    write(m, 'flotte1', layer((0, lp(g('wheeze', 514794, 1.77, 0.8, -2.0, 0.1, 0.3), 2500), 0)), 'ambiance')
    write(m, 'flotte2', layer((0, lp(g('inflate', 760346, 4.21, 0.8, -5.0, 0.08, 0.3), 1600), 0)), 'ambiance')

    # siffle (3) : respiration sifflante de la vesse (voix)
    write(m, 'siffle1', layer((0, g('wheeze', 514793, 0.17, 0.6, 1.0, 0.01, 0.15), 0)), 'voix')
    write(m, 'siffle2', layer((0, g('wheeze', 610950, 0.03, 0.7, 2.0, 0.01, 0.2), 0)), 'voix')
    write(m, 'siffle3', layer((0, g('wheeze', 514793, 0.86, 0.5, 2.0, 0.01, 0.15), 0), (0.1, g('wheeze', 514794, 1.77, 0.5, 1.0), -8)), 'voix')

    # gonfle (2) : la peau se tend, l'air entre
    write(m, 'gonfle1', layer((0, swell(g('inflate', 760346, 1.14, 0.75, -3.0, 0.05, 0.1), 0.5), 0), (0.2, g('rubber', 528419, 0.33, 0.3, -2.0), -10)), 'attaque')
    write(m, 'gonfle2', layer((0, swell(g('inflate', 760346, 3.23, 0.7, -2.0, 0.05, 0.1), 0.5), 0), (0.25, g('rubber', 528419, 0.73, 0.25, -1.0), -10)), 'attaque')

    # bouffee (2) : la vesse se vide d'un coup
    write(m, 'bouffee1', layer((0, puff(-4, 0.8), 0), (0.0, g('airpuff', 532234, 0.03, 0.6, -2.0), -3), (0.04, hiss(0.9, -4), -9)), 'attaque')
    write(m, 'bouffee2', layer((0, puff(-5, 0.9, 442873), 0), (0.0, g('airpuff', 817695, 0.05, 0.6, -3.0), -3), (0.05, hiss(1.0, -5, 267709, 0.5), -10)), 'attaque')

    # crache : bruit mouille, la petite vesse part
    write(m, 'crache', layer((0, g('spit', 676317, 0.06, 0.5, 0.0), 0), (0.05, g('pop', 622150, 0.05, 0.3, -3.0), -6)), 'attaque')

    # germe (2) : la vesse se plante dans la terre
    write(m, 'germe1', layer((0, dirt_hit(0.27, 0.3, 2.0), 0), (0.02, g('pop', 202230, 0.15, 0.3, -5.0), -6)), 'attaque')
    write(m, 'germe2', layer((0, dirt_hit(0.71, 0.3, 2.5), 0), (0.02, g('pop', 622150, 0.05, 0.3, -6.0), -6)), 'attaque')

    # eclate (3) : la petite vesse creve
    write(m, 'eclate1', layer((0, g('pop', 202230, 0.15, 0.4, -3.0), 0), (0.01, puff(-2, 0.7), -2)), 'attaque')
    write(m, 'eclate2', layer((0, g('pop', 622150, 0.05, 0.3, -4.0), 0), (0.01, puff(-3, 0.8, 442873), -2)), 'attaque')
    write(m, 'eclate3', layer((0, splat(495118, 0.05, 0.4, 1.0), -2), (0.0, puff(-2, 0.8), 0)), 'attaque')

    # chute : elle se laisse tomber, l'air siffle
    write(m, 'chute', layer((0, swell(g('inflate', 760346, 0.26, 0.6, 2.0, 0.05, 0.1), 0.6), 0), (0.0, deep_whoosh(0.7, 2.0), -9)), 'attaque')

    # impact : elle s'ecrase molle et crache tout son air
    write(m, 'impact', layer((0, body_fall(0.0, 0.7, 1.0), 0), (0.0, puff(-6, 1.0), -1), (0.03, splat(495118, 0.05, 0.4, -2.0), -6)), 'attaque')

    # cri (2) : couinement de caoutchouc et sifflement
    write(m, 'cri1', layer((0, g('wheeze', 610950, 0.03, 0.45, 3.0), 0), (0.0, g('rubber', 187343, 0.03, 0.3, 1.0), -12)), 'voix')
    write(m, 'cri2', layer((0, g('wheeze', 610950, 0.03, 0.5, 4.0), 0)), 'voix')

    # mort : elle se degonfle en sifflant, s'affale et creve
    write(m, 'mort', layer((0, g('deflate', 65617, 0.02, 1.4, -2.0, 0.01, 0.3), 0), (0.0, g('wheeze', 514793, 0.17, 0.6, 0.0), -6),
                           (1.3, puff(-6, 1.0), 0), (1.3, body_fall(0.0, 0.6, 2.0), -6)), 'mort')

    # ambiance (2) : respiration lente et sifflante
    write(m, 'ambiance1', layer((0, g('wheeze', 514794, 1.77, 1.0, 0.0, 0.05, 0.3), 0)), 'ambiance')
    write(m, 'ambiance2', layer((0, g('wheeze', 514793, 0.39, 0.8, -1.0, 0.03, 0.25), 0), (0.4, lp(g('inflate', 760346, 2.25, 0.6, -4.0, 0.08, 0.3), 1500), -8)), 'ambiance')


def filandre(rng):
    m = 'filandre'
    # pas (4) : ongles sur la pierre, une rafale breve de pattes
    for k, (t, st) in enumerate(((0.1, 0.0), (0.47, -1.0), (0.69, 0.5), (0.95, -0.5))):
        write(m, f'pas{k + 1}', layer((0, g('tap', 431535, t, 0.3, st - 3.0, 0.002, 0.08), 0)), 'pas')

    # siffle (3) : sifflement de chat remonte (souffle d'araignee) et cliquetis
    write(m, 'siffle1', layer((0, g('shiss', 826834, 0.05, 0.6, 2.0, 0.01, 0.15), 0), (0.05, g('click', 467700, 0.28, 0.4, 0.0), -8)), 'voix')
    write(m, 'siffle2', layer((0, g('shiss', 146963, 0.23, 0.7, 2.5, 0.02, 0.2), 0)), 'voix')
    write(m, 'siffle3', layer((0, g('shiss', 485952, 0.03, 0.6, 3.0, 0.01, 0.2), 0), (0.1, g('click', 467700, 0.86, 0.4, 1.0), -6)), 'voix')

    # cabre : elle se dresse en sifflant
    write(m, 'cabre', layer((0, swell(g('shiss', 826834, 0.05, 0.6, 1.5, 0.05, 0.15), 0.3), 0), (0.0, g('click', 467700, 0.6, 0.4, 0.0), -10)), 'attaque')

    # morsure (2) : claquement des crochets
    write(m, 'morsure1', layer((0, g('crunch', 528962, 0.02, 0.35, 1.0, 0.001, 0.1), 0), (0.0, bamboo(850166, 0.35, -2.0), -8)), 'attaque')
    write(m, 'morsure2', layer((0, g('crunch', 816237, 0.02, 0.35, 0.0, 0.001, 0.1), 0), (0.0, bamboo(850167, 0.35, -3.0), -8)), 'attaque')

    # touche : les crochets entrent
    write(m, 'touche', layer((0, g('crunch', 543559, 0.02, 0.35, -1.0, 0.001, 0.1), 0), (0.02, gsquelch(649982, 0.0, 0.35, 1.0), -5)), 'attaque')

    # file : la soie sort des filieres
    write(m, 'file', layer((0, rustle(1.5, 0.7, 2.0), 0), (0.0, g('shiss', 146963, 0.6, 0.6, 4.0, 0.05, 0.2), -12)), 'attaque')

    # toile : la boule de soie part
    write(m, 'toile', layer((0, gsquelch(734835, 0.0, 0.45, 1.0), 0), (0.0, rustle(1.18, 0.45, 2.0), -7)), 'attaque')

    # colle (2) : la toile se plaque au sol
    write(m, 'colle1', layer((0, gsquelch(536765, 0.0, 0.5, -1.0), 0), (0.02, rustle(0.98, 0.4, 1.0), -8)), 'attaque')
    write(m, 'colle2', layer((0, gsquelch(536765, 0.0, 0.5, 1.0), 0), (0.02, rustle(1.84, 0.4, 0.0), -10)), 'attaque')

    # bond : detente, l'air fend
    write(m, 'bond', layer((0, g('tap', 431535, 0.35, 0.4, -2.0), 0), (0.0, rustle(0.66, 0.45, 1.0), -4)), 'attaque')

    # reception : elle retombe, toutes pattes dehors
    write(m, 'reception', layer((0, body_fall(0.0, 0.6, 2.0), 0), (0.0, g('tap', 431535, 0.56, 0.4, -3.0), -3), (0.03, rustle(0.34, 0.5, 0.0), -8)), 'attaque')

    # cri (2) : stridulation aigue
    write(m, 'cri1', layer((0, g('shiss', 485952, 0.03, 0.5, 4.0, 0.005, 0.15), 0)), 'voix')
    write(m, 'cri2', layer((0, g('shiss', 826834, 0.05, 0.5, 5.0, 0.005, 0.15), 0), (0.0, g('screech', 502211, 0.02, 0.3, -2.0), -12)), 'voix')

    # mort : long sifflement qui s'eteint, les pattes se replient en craquant
    write(m, 'mort', layer((0, g('shiss', 146963, 0.23, 1.1, 1.5, 0.02, 0.4), 0), (0.7, g('crunch', 682877, 0.88, 0.6, -2.0), -5),
                           (0.9, g('tap', 406662, 0.51, 0.5, -3.0), -6)), 'mort')

    # ambiance (2) : cliquetis d'insecte
    write(m, 'ambiance1', layer((0, g('click', 467700, 1.2, 0.9, 0.0, 0.02, 0.2), 0)), 'ambiance')
    write(m, 'ambiance2', layer((0, g('click', 467700, 2.5, 0.9, -1.0, 0.02, 0.2), 0), (0.3, g('shiss', 146963, 0.23, 0.5, 3.0), -10)), 'ambiance')

def morillon(rng):
    m = 'morillon'
    # pas (4) : pas traines d'un vieux, la robe d'ecorce frotte
    for k, (sid, t, st) in enumerate(((816018, 0.7, -1.0), (816018, 4.0, -2.0), (816018, 0.0, -1.5), (816018, 1.5, -2.5))):
        write(m, f'pas{k + 1}', layer((0, g('shuffle', sid, t, 0.42, st, 0.005, 0.12), 0)), 'pas')

    # murmure (3) : raclement de gorge, soupir rauque, souffle qui ronfle
    write(m, 'murmure1', layer((0, g('mumble', 711358, 3.8, 0.8, -2.0, 0.02, 0.2), 0)), 'voix')
    write(m, 'murmure2', layer((0, T('gal_zombie', 754438, 0.1, 0.8, -1.5, 0.02, 0.2), 0)), 'voix')
    write(m, 'murmure3', layer((0, g('whisper', 234044, 1.7, 0.9, -1.0, 0.03, 0.25), 0)), 'voix')

    # balaye : le baton fend l'air
    write(m, 'balaye', layer((0, swish(0, 0.45, -4.0), 0), (0.02, rustle(1.2, 0.35, -1.0), -10)), 'attaque')

    # coup (2) : le bois frappe
    write(m, 'coup1', layer((0, g('woodhit', 735436, 0.0, 0.3, -3.0, 0.001, 0.1), 0), (0.0, T('mdj_galion_woodhit', 349273, 1.1, 0.4, -2.0, 0.001, 0.15), -4)), 'impact')
    write(m, 'coup2', layer((0, g('woodhit', 735436, 0.0, 0.3, -5.0, 0.001, 0.1), 0), (0.01, g('thump', 816469, 0.0, 0.4, -1.0), -6)), 'impact')

    # incante : murmure qui monte, souffle rauque
    write(m, 'incante', layer((0, swell(g('whisper', 832739, 1.9, 1.2, -2.0, 0.05, 0.3), 0.4), 0), (0.1, g('whisper', 234044, 1.2, 0.9, -2.0, 0.05, 0.3), -6)), 'attaque')

    # plante : le baton s'enfonce en terre
    write(m, 'plante', layer((0, g('woodhit', 735435, 0.1, 0.45, -4.0, 0.001, 0.15), 0), (0.0, dirt_hit(0.27, 0.4, -2.0), -3), (0.03, shovel(0.5, -2.0), -8)), 'impact')

    # pousse : les champignons forcent la terre en craquant et en suintant
    write(m, 'pousse', layer((0, g('creak', 618085, 1.1, 0.7, -3.0, 0.02, 0.2), 0), (0.08, g('crumble', 512243, 0.0, 0.8, 0.0, 0.02, 0.3), -6),
                             (0.25, gsquelch(649982, 0.0, 0.45, -2.0), -8)), 'attaque')

    # referme : le rond se resserre et crache ses spores
    write(m, 'referme', layer((0, puff(-5, 0.9, 442873), 0), (0.0, swell(g('airpuff', 730488, 0.0, 0.7, -3.0), 0.3), -6), (0.05, splat(495117, 0.0, 0.4, -3.0), -6)), 'impact')

    # appel : souffle qui tourne, chuchotement
    write(m, 'appel', layer((0, swell(g('airpuff', 532234, 0.03, 0.6, -1.0, 0.1, 0.2), 0.5), 0), (0.0, g('whisper', 832739, 2.4, 0.7, 0.0, 0.05, 0.25), -6)), 'attaque')

    # follet (3) : la boule file en sifflant doucement
    write(m, 'follet1', layer((0, g('airpuff', 532234, 0.03, 0.45, 3.0), 0), (0.0, hiss(0.4, 2.0), -10)), 'attaque')
    write(m, 'follet2', layer((0, g('airpuff', 817695, 0.05, 0.45, 2.0), 0), (0.0, hiss(0.4, 3.0), -10)), 'attaque')
    write(m, 'follet3', layer((0, g('airpuff', 878239, 0.0, 0.45, 2.0), 0), (0.0, hiss(0.4, 1.0), -10)), 'attaque')

    # cri (2) : gemissement de vieillard, grognement
    write(m, 'cri1', layer((0, g('groan', 508582, 0.0, 0.65, -0.5, 0.01, 0.2), 0)), 'voix')
    write(m, 'cri2', layer((0, T('mdj_crypte_ghoul', 594010, 0.1, 0.6, -2.0, 0.01, 0.2), 0)), 'voix')

    # mort : long gemissement, il s'effondre, la terre et les champignons s'ecrasent
    write(m, 'mort', layer((0, T('gal_zombie', 754438, 0.0, 0.9, -2.0, 0.01, 0.3), 0), (0.75, body_fall(0.0, 0.8, 3.0), -4), (0.85, g('crumble', 512243, 0.0, 0.9, 0.0, 0.02, 0.3), -7),
                           (0.95, gsquelch(649982, 0.0, 0.45, -3.0), -9)), 'mort')

    # ambiance (2) : raclement de gorge, souffle
    write(m, 'ambiance1', layer((0, g('mumble', 711358, 3.8, 0.8, -3.0, 0.02, 0.2), 0)), 'ambiance')
    write(m, 'ambiance2', layer((0, g('whisper', 234044, 1.2, 1.0, -2.0, 0.05, 0.3), 0)), 'ambiance')


# ------------------------------------------------------------------------------------------------ Jardins Suspendus

def gj(grp, sid, t=0.0, d=0.6, st=0.0, a=0.005, r=0.15):
    return T('mdj_jardins_' + grp, sid, t, d, st, a, r)                    # vraie prise des jardins (groupe court)


def topiaire(rng):
    m = 'topiaire'
    # pas (4) : lourd pas dans la terre, le feuillage frissonne
    for k, st in enumerate((-1.0, -2.0, -1.5, -2.5)):
        write(m, f'pas{k + 1}', layer((0, mud(0.15 + 0.45 * k, 0.42, st), 0), (0.03, rustle(0.66 + 0.25 * k, 0.35, 0.0), -9)), 'pas')

    # bruisse (3) : la haie remue
    write(m, 'bruisse1', layer((0, gj('bush', 106114, 1.3, 0.8, 0.0, 0.03, 0.25), 0)), 'voix')
    write(m, 'bruisse2', layer((0, gj('bush', 560261, 1.9, 0.7, 0.0, 0.03, 0.25), 0), (0.15, gj('tree', 848982, 1.2, 0.5, -1.0, 0.03, 0.2), -10)), 'voix')
    write(m, 'bruisse3', layer((0, rustle(0.3, 0.8, -1.5), 0), (0.2, gj('tree', 848982, 1.2, 0.6, -1.0, 0.03, 0.2), -9)), 'voix')

    # ouvre : la grande cisaille s'ouvre en grincant
    write(m, 'ouvre', layer((0, gj('scissors', 436768, 1.2, 0.35, -6.0, 0.005, 0.12), 0), (0.0, gj('tree', 848983, 0.7, 0.4, 3.0, 0.02, 0.15), -10)), 'attaque')

    # cisaille (2) : les lames claquent
    write(m, 'cisaille1', layer((0, gj('scissors', 436768, 1.5, 0.35, -6.0, 0.002, 0.15), 0), (0.0, gj('shears', 822426, 0.0, 0.35, -4.0, 0.002, 0.1), -4)), 'attaque')
    write(m, 'cisaille2', layer((0, gj('scissors', 669297, 0.6, 0.35, -5.0, 0.002, 0.15), 0), (0.0, gj('shears', 822426, 0.0, 0.35, -5.0, 0.002, 0.1), -4)), 'attaque')

    # touche : les lames tranchent
    write(m, 'touche', layer((0, gj('bush', 327894, 0.0, 0.45, -2.0, 0.002, 0.15), 0), (0.02, gsquelch(649982, 0.0, 0.35, 1.0), -8)), 'attaque')

    # frappe : le poing de buis s'abat dans le sol
    write(m, 'frappe', layer((0, body_fall(0.0, 0.7, 1.0), 0), (0.0, dirt_hit(0.27, 0.4, -2.0), -3), (0.02, gj('branch', 452109, 0.4, 0.5, -3.0), -6)), 'impact')

    # jaillit (3) : les haies crevent la terre en craquant
    for k, t in enumerate((2.2, 1.2, 2.2)):
        write(m, f'jaillit{k + 1}', layer((0, fork_dig(0.48, 0.45, -1.0 + 0.5 * k), 0), (0.02, rustle(0.66 + 0.3 * k, 0.45, 0.0), -3),
                                         (0.04, gj('branch', 354103, t, 0.35, -2.0, 0.005, 0.15), -10)), 'attaque')

    # tonte : il tournoie, l'air siffle dans la cisaille
    write(m, 'tonte', layer((0, gj('leaves', 459999, 0.0, 1.0, -2.0, 0.05, 0.3), 0), (0.05, deep_whoosh(0.9, 1.0), -6)), 'attaque')

    # feuilles : tourbillon de feuilles taillees
    write(m, 'feuilles', layer((0, gj('bush', 764900, 0.5, 1.1, 0.0, 0.08, 0.35), 0), (0.0, gj('bush', 560261, 0.5, 1.0, 1.0, 0.08, 0.3), -4)), 'attaque')

    # cri (2) : le bois de l'armature gemit
    write(m, 'cri1', layer((0, gj('tree', 848982, 1.2, 0.7, 0.0, 0.01, 0.2), 0)), 'voix')
    write(m, 'cri2', layer((0, gj('tree', 848983, 0.7, 0.6, -3.0, 0.01, 0.2), 0), (0.0, gj('bush', 178615, 0.0, 0.5, -2.0), -8)), 'voix')

    # mort : l'armature se fend, la haie s'ecrase au sol
    write(m, 'mort', layer((0, gj('tree', 354104, 1.9, 0.9, -2.0, 0.005, 0.3), 0), (0.7, body_fall(0.0, 0.8, 1.0), -3), (0.75, gj('bush', 560261, 1.9, 0.9, -2.0, 0.02, 0.3), -6)), 'mort')

    # ambiance (2) : grincement lent de l'armature, feuillage
    write(m, 'ambiance1', layer((0, gj('tree', 848982, 1.2, 0.8, -3.0, 0.05, 0.3), 0), (0.1, rustle(1.2, 0.6, -2.0), -8)), 'ambiance')
    write(m, 'ambiance2', layer((0, gj('tree', 848983, 0.7, 0.7, -5.0, 0.05, 0.3), 0), (0.2, gj('bush', 106114, 1.3, 0.6, -2.0, 0.05, 0.25), -6)), 'ambiance')


def ronceline(rng):
    m = 'ronceline'
    # pas (4) : pas legers dans la terre, les feuilles de la jupe frolent le sol
    for k, st in enumerate((1.0, 0.0, 1.5, 0.5)):
        write(m, f'pas{k + 1}', layer((0, squish_step(0.02, 0.3, st + 1.5), -2), (0.02, rustle(0.66 + 0.3 * k, 0.3, 2.0), -8)), 'pas')

    # souffle (3) : souffle sifflant de la dryade avant l'attaque
    write(m, 'souffle1', layer((0, gj('witch', 553374, 0.3, 0.6, 1.0, 0.02, 0.2), 0)), 'voix')
    write(m, 'souffle2', layer((0, gj('sigh', 318089, 1.2, 0.6, 2.0, 0.02, 0.2), 0)), 'voix')
    write(m, 'souffle3', layer((0, gj('sigh', 318089, 0.1, 0.5, 3.0, 0.02, 0.2), 0), (0.05, gj('witch', 241562, 0.1, 0.5, 2.0, 0.02, 0.2), -6)), 'voix')

    # fouet (2) : le fouet de ronce fend l'air et claque
    write(m, 'fouet1', layer((0, swish(0, 0.4, 2.0), 0), (0.12, gj('whip', 399183, 0.1, 0.35, 0.0, 0.002, 0.15), 0)), 'attaque')
    write(m, 'fouet2', layer((0, swish(1, 0.4, 3.0), 0), (0.12, gj('whip', 615761, 0.2, 0.35, 0.0, 0.002, 0.15), 0)), 'attaque')

    # touche : les epines du fouet accrochent et tirent
    write(m, 'touche', layer((0, gj('bush', 327894, 0.0, 0.45, 1.0, 0.002, 0.15), 0), (0.0, gsquelch(649982, 0.0, 0.3, 3.0), -6)), 'attaque')

    # lance : gerbe d'epines lancee d'un revers
    write(m, 'lance', layer((0, gj('throw', 394873, 0.0, 0.4, 1.0, 0.002, 0.15), 0), (0.04, gj('throw', 523230, 0.0, 0.35, 3.0, 0.002, 0.15), -5)), 'attaque')

    # epine (3) : une epine se plante
    for k, (sid, t, st) in enumerate(((205938, 0.1, 1.0), (205938, 0.1, 3.0), (534956, 0.1, 0.0))):
        write(m, f'epine{k + 1}', layer((0, gj('dart', sid, t, 0.3, st, 0.002, 0.12), 0)), 'impact')

    # entrave : elle plaque les mains au sol en sifflant
    write(m, 'entrave', layer((0, gj('witch', 553374, 0.3, 0.8, 1.0, 0.02, 0.3), 0), (0.25, dirt_hit(0.27, 0.4, 2.0), -4), (0.3, gj('vine', 538152, 0.0, 0.6, 0.0, 0.02, 0.2), -6)), 'attaque')

    # jaillit : les ronces crevent la terre
    write(m, 'jaillit', layer((0, fork_dig(0.48, 0.45, 1.0), 0), (0.0, gj('branch', 354103, 2.2, 0.35, 1.0, 0.005, 0.15), -4), (0.03, gj('vine', 635053, 0.0, 0.6, 0.0, 0.02, 0.2), -4)), 'attaque')

    # serre : les tiges se resserrent en grincant
    write(m, 'serre', layer((0, gj('tree', 848982, 1.2, 0.7, 4.0, 0.02, 0.2), 0), (0.05, gj('vine', 106114, 1.3, 0.6, 1.0, 0.03, 0.2), -6)), 'attaque')

    # cri (2) : halete de douleur
    write(m, 'cri1', layer((0, gj('sigh', 491813, 0.2, 0.45, 3.0, 0.005, 0.15), 0), (0.0, gj('bush', 327894, 0.0, 0.3, 2.0), -10)), 'voix')
    write(m, 'cri2', layer((0, gj('sigh', 446651, 0.1, 0.45, 2.0, 0.005, 0.15), 0)), 'voix')

    # mort : long soupir, le bois se fend, les ronces se couchent
    write(m, 'mort', layer((0, gj('sigh', 663651, 0.7, 1.0, 1.0, 0.01, 0.35), 0), (0.5, gj('tree', 354104, 1.9, 0.8, 2.0, 0.005, 0.3), -5), (0.7, gj('vine', 538152, 0.0, 0.9, -2.0, 0.02, 0.3), -6)), 'mort')

    # ambiance (2) : murmure sifflant, frisson des feuilles
    write(m, 'ambiance1', layer((0, gj('sigh', 384992, 0.0, 0.8, 3.0, 0.05, 0.3), 0), (0.1, gj('vine', 364712, 0.0, 0.8, 0.0, 0.05, 0.3), -8)), 'ambiance')
    write(m, 'ambiance2', layer((0, gj('sigh', 491813, 0.6, 0.6, 4.0, 0.03, 0.3), 0), (0.15, gj('vine', 635053, 0.5, 0.8, -1.0, 0.05, 0.3), -8)), 'ambiance')


def libellame(rng):
    m = 'libellame'
    # bourdon (3) : battement d'ailes grave de grosse libellule
    for k, (sid, t, st) in enumerate(((846433, 0.3, -1.5), (846433, 1.4, -0.5), (846433, 1.9, -1.0))):
        write(m, f'bourdon{k + 1}', layer((0, gj('buzz', sid, t, 0.7, st, 0.05, 0.25), 0)), 'ambiance')

    # crisse (2) : cliquetis sec de mandibules et d'ailes
    write(m, 'crisse1', layer((0, gj('dragonfly', 570203, 0.4, 0.5, 3.0, 0.01, 0.15), 0), (0.05, gj('buzz', 390733, 0.0, 0.4, 2.0, 0.02, 0.15), -8)), 'voix')
    write(m, 'crisse2', layer((0, gj('dragonfly', 570203, 0.4, 0.45, 6.0, 0.01, 0.15), 0)), 'voix')

    # fonce : elle part d'un trait, l'air siffle dans les ailes
    write(m, 'fonce', layer((0, swish(0, 0.45, 0.0), 0), (0.0, gj('buzz', 642010, 2.1, 0.5, 1.0, 0.02, 0.2), -3)), 'attaque')

    # tranche (2) : les ailes-lames entaillent
    write(m, 'tranche1', layer((0, gj('shing', 107589, 0.2, 0.45, 0.0, 0.002, 0.2), 0), (0.0, swish(0, 0.3, 3.0), -6)), 'attaque')
    write(m, 'tranche2', layer((0, gj('shing', 468695, 0.1, 0.45, 1.0, 0.002, 0.2), 0), (0.0, swish(1, 0.3, 3.0), -6)), 'attaque')

    # vibre : bourdonnement qui monte et s'emballe
    write(m, 'vibre', layer((0, gj('buzz', 642010, 2.1, 0.9, 3.0, 0.15, 0.2), 0), (0.1, gj('buzz', 846433, 1.4, 0.8, 5.0, 0.15, 0.2), -4)), 'attaque')

    # lames : les eclats s'arrachent et tournoient
    write(m, 'lames', layer((0, gj('shing', 276872, 0.3, 0.6, 2.0, 0.002, 0.3), 0), (0.0, swish(1, 0.4, 2.0), -5),
                            (0.08, gj('glass', 825803, 0.5, 0.4, 3.0, 0.005, 0.2), -10)), 'attaque')

    # touche (2) : un eclat se plante
    write(m, 'touche1', layer((0, gj('clink', 489767, 0.5, 0.35, 0.0, 0.002, 0.15), 0)), 'impact')
    write(m, 'touche2', layer((0, gj('clink', 682152, 0.4, 0.35, 2.0, 0.002, 0.15), 0)), 'impact')

    # pique : elle tombe, l'air hurle
    write(m, 'pique', layer((0, deep_whoosh(0.7, 0.0), 0), (0.0, gj('buzz', 846433, 0.3, 0.6, -1.5, 0.02, 0.2), -6)), 'attaque')

    # impact : le dard frappe le sol
    write(m, 'impact', layer((0, dirt_hit(0.27, 0.45, 0.0), 0), (0.0, gj('clink', 682152, 0.4, 0.4, -3.0, 0.002, 0.2), -4), (0.02, rustle(0.66, 0.4, 0.0), -8)), 'impact')

    # cri (2) : grincement aigu
    write(m, 'cri1', layer((0, gj('dragonfly', 570203, 0.4, 0.4, 8.0, 0.005, 0.15), 0), (0.0, gj('shing', 468695, 0.4, 0.3, 4.0, 0.002, 0.15), -12)), 'voix')
    write(m, 'cri2', layer((0, gj('dragonfly', 570203, 0.45, 0.4, 7.0, 0.005, 0.15), 0), (0.0, gj('buzz', 390733, 0.0, 0.4, 3.0, 0.005, 0.15), -8)), 'voix')

    # mort : les ailes se brisent, le bourdonnement retombe
    write(m, 'mort', layer((0, gj('glass', 221528, 0.1, 1.0, 2.0, 0.002, 0.4), 0), (0.0, gj('buzz', 846433, 1.9, 0.8, -3.0, 0.02, 0.4), -8)), 'mort')

    # ambiance (2) : bourdonnement lointain
    write(m, 'ambiance1', layer((0, gj('buzz', 443059, 2.3, 1.0, -1.0, 0.1, 0.4), 0)), 'ambiance')
    write(m, 'ambiance2', layer((0, gj('buzz', 846433, 1.4, 1.0, -2.0, 0.1, 0.4), 0)), 'ambiance')


def mantaflore(rng):
    m = 'mantaflore'
    # pas (4) : pointes de pattes fines qui tapotent
    for k, (t, st) in enumerate(((0.1, 2.0), (0.47, 1.0), (0.69, 2.5), (0.95, 1.5))):
        write(m, f'pas{k + 1}', layer((0, g('tap', 431535, t, 0.25, st, 0.002, 0.08), 0)), 'pas')

    # cliquette (3) : cliquetis sec de mante, froissement de petales
    write(m, 'cliquette1', layer((0, g('click', 467700, 0.28, 0.4, 2.0, 0.005, 0.12), 0), ), 'voix')
    write(m, 'cliquette2', layer((0, g('click', 467700, 0.86, 0.4, 3.0, 0.005, 0.12), 0)), 'voix')
    write(m, 'cliquette3', layer((0, g('click', 467700, 1.2, 0.45, 1.5, 0.005, 0.12), 0), ), 'voix')

    # deplie : les faux se deplient en raclant
    write(m, 'deplie', layer((0, g('click', 467700, 0.6, 0.35, 0.0, 0.002, 0.1), 0), (0.05, gj('shing', 466216, 0.1, 0.4, 2.0, 0.002, 0.2), -10)), 'attaque')

    # faux (2) : la faux fend l'air
    write(m, 'faux1', layer((0, swish(0, 0.4, 1.0), 0), (0.02, gj('shing', 107589, 0.2, 0.35, 3.0, 0.002, 0.15), -12)), 'attaque')
    write(m, 'faux2', layer((0, swish(1, 0.4, 2.0), 0), (0.02, gj('shing', 468695, 0.1, 0.35, 4.0, 0.002, 0.15), -12)), 'attaque')

    # touche : les faux entaillent
    write(m, 'touche', layer((0, g('crunch', 528962, 0.02, 0.35, 2.0, 0.001, 0.1), 0), (0.0, gj('bush', 327894, 0.0, 0.35, 2.0), -6)), 'attaque')

    # eclot : la fleur s'ouvre d'un coup, souffle et froissement de petales
    write(m, 'eclot', layer((0, gj('leaves', 459999, 0.0, 0.9, 2.0, 0.02, 0.3), 0), (0.0, deep_whoosh(0.8, 3.0), -6), (0.05, gj('bush', 764900, 0.5, 0.8, 2.0, 0.02, 0.3), -4)), 'attaque')

    # petale (3) : un petale tranchant se plante
    for k, st in enumerate((3.0, 5.0, 4.0)):
        write(m, f'petale{k + 1}', layer((0, gj('shing', 107589, 0.2, 0.25, st + 2, 0.002, 0.1), -4), (0.0, gj('dart', 205938, 0.1, 0.25, st, 0.002, 0.1), 0)), 'impact')

    # bond : detente des pattes
    write(m, 'bond', layer((0, g('tap', 431535, 0.35, 0.35, 0.0), 0), (0.0, swipe(1.0, 0.45), -4), (0.0, gj('bush', 560261, 1.9, 0.4, 2.0, 0.02, 0.2), -8)), 'attaque')

    # saisit : les faux claquent sur la proie
    write(m, 'saisit', layer((0, g('crunch', 816237, 0.02, 0.35, 1.0, 0.001, 0.1), 0), (0.0, gj('scissors', 669297, 0.6, 0.3, 0.0, 0.002, 0.1), -4)), 'attaque')

    # cri (2) : stridulation aigue
    write(m, 'cri1', layer((0, g('shiss', 485952, 0.03, 0.45, 3.0, 0.005, 0.15), 0), (0.0, g('click', 467700, 0.28, 0.3, 4.0), -8)), 'voix')
    write(m, 'cri2', layer((0, g('shiss', 826834, 0.05, 0.45, 5.0, 0.005, 0.15), 0), (0.0, g('click', 467700, 0.6, 0.3, 3.0), -8)), 'voix')

    # mort : stridulation qui s'eteint, petales qui tombent
    write(m, 'mort', layer((0, g('shiss', 146963, 0.23, 0.9, 4.0, 0.02, 0.4), 0), (0.5, gj('bush', 106114, 1.3, 0.8, 0.0, 0.02, 0.4), -6),
                           (0.8, g('tap', 406662, 0.51, 0.4, 0.0), -8)), 'mort')

    # ambiance (2) : petales dans le vent, cliquetis lointain
    write(m, 'ambiance1', layer((0, gj('bush', 764900, 0.5, 1.0, 3.0, 0.1, 0.4), 0), (0.3, g('click', 467700, 2.5, 0.5, 2.0), -10)), 'ambiance')
    write(m, 'ambiance2', layer((0, gj('bush', 106114, 1.3, 1.0, 1.0, 0.1, 0.4), 0), (0.4, g('click', 467700, 0.86, 0.4, 2.0), -10)), 'ambiance')


def fontainier(rng):
    m = 'fontainier'
    # pas (4) : lourd pas de marbre, l'eau clapote dans la vasque
    for k in range(4):
        write(m, f'pas{k + 1}', layer((0, step(k, -6.0), 0), (0.0, thud(-4.0 - k * 0.5, 0.5), -6), (0.06, drip(k % 3, 0.4, -2.0), -14)), 'pas')

    # ruisselle (3) : l'eau coule de la vasque
    write(m, 'ruisselle1', layer((0, gj('pour', 151895, 0.6, 1.0, 0.0, 0.1, 0.3), 0)), 'ambiance')
    write(m, 'ruisselle2', layer((0, gj('pour', 151895, 1.1, 1.0, 0.0, 0.1, 0.3), 0)), 'ambiance')
    write(m, 'ruisselle3', layer((0, gj('fountain', 790041, 4.4, 1.2, 0.0, 0.15, 0.4), 0)), 'ambiance')

    # gronde : la pierre grince, l'eau bouillonne dans le mascaron
    write(m, 'gronde', layer((0, rumble(0.0, 1.0, 2.0), 0), (0.0, grind(-6.0), -4), (0.1, gj('fountain', 153349, 0.1, 0.8, -2.0, 0.05, 0.3), -4)), 'voix')

    # jet : jet d'eau sous pression
    write(m, 'jet', layer((0, gj('fountain', 156093, 0.7, 1.2, 0.0, 0.01, 0.4), 0), (0.0, splash(3, 0.6, -2.0), -4), (0.0, deep_whoosh(0.8, 2.0), -8)), 'attaque')

    # eclabousse (2) : l'eau gicle sur la cible
    write(m, 'eclabousse1', layer((0, splash(3, 0.7, 0.0), 0)), 'impact')
    write(m, 'eclabousse2', layer((0, splash(4, 0.7, -1.0), 0)), 'impact')

    # poings : les poings de bronze s'abattent
    write(m, 'poings', layer((0, stone(-3.0, 0.9), 0), (0.0, body_fall(0.0, 0.7, 0.0), -3), (0.02, splash(1, 0.6, 2.0), -8)), 'impact')

    # geyser (3) : l'eau creve le sol
    for k in range(3):
        write(m, f'geyser{k + 1}', layer((0, splash(k, 0.9, 1.0 - k), 0), (0.0, gj('fountain', 156093, (1.5, 2.0, 0.7)[k], 0.9, 2.0, 0.005, 0.4), 0),
                                         (0.0, dirt_hit(0.27, 0.35, 0.0), -6)), 'attaque')

    # raz : la vague deferle autour de lui
    write(m, 'raz', layer((0, surf(6.4, 1.6, 2.0), 0), (0.0, splash(0, 1.0, -2.0), -2), (0.0, body_fall(0.0, 0.6, -1.0), -6)), 'attaque')

    # cri (2) : le marbre se fend
    write(m, 'cri1', layer((0, crack(0.0, 0.6), 0), (0.05, gj('fountain', 153349, 0.6, 0.4, 2.0, 0.02, 0.2), -6)), 'voix')
    write(m, 'cri2', layer((0, crack(-2.0, 0.6), 0), (0.0, rock(-2.0, 0.4), -6)), 'voix')

    # mort : la statue s'ecroule, la vasque se vide
    write(m, 'mort', layer((0, rockslide(0.0, 1.2, -1.0), 0), (0.5, splash(0, 1.0, -3.0), -2), (0.9, gj('pour', 510302, 1.7, 1.2, -2.0, 0.05, 0.5), -6)), 'mort')

    # ambiance (2) : une fontaine murmure
    write(m, 'ambiance1', layer((0, gj('fountain', 790041, 6.0, 1.4, 0.0, 0.2, 0.5), 0)), 'ambiance')
    write(m, 'ambiance2', layer((0, gj('fountain', 790041, 3.9, 1.4, -1.0, 0.2, 0.5), 0), (0.3, drip(1, 0.6, 0.0), -8)), 'ambiance')


# ================================================================================================ Tombeau des Sables

def gt(grp, sid, t=0.0, d=0.6, st=0.0, a=0.005, r=0.15):
    return T('mdj_tombeau_' + grp, sid, t, d, st, a, r)                    # vraie prise du tombeau (groupe court)


def scarabor(rng):
    m = 'scarabor'
    # pas (4) : pattes qui griffent le sable
    for k in range(4):
        write(m, f'pas{k + 1}', layer((0, fork_dig(0.48 + 0.02 * k, 0.22, 3.0 + k * 0.6), 0), (0.0, squish_step(0.02, 0.2, 6.0 + k), -8)), 'pas')
    # cliquette (2) : mecanique de chitine, petits clics secs
    write(m, 'cliquette1', layer((0, gt('shell', 732981, 0.0, 0.5, 2.0, 0.002, 0.15), 0), (0.1, gt('beetle', 467700, 0.7, 0.3, 4.0, 0.005, 0.1), -6)), 'voix')
    write(m, 'cliquette2', layer((0, gt('shell', 434519, 0.0, 0.45, 3.0, 0.002, 0.15), 0)), 'voix')
    # pelle : le chaperon racle le sable ; projette : coup de carapace + gerbe de sable
    write(m, 'pelle', layer((0, fork_dig(0.48, 0.45, -1.0), 0), (0.05, gt('sand', 362024, 3.5, 0.3, 0.0, 0.005, 0.1), -4)), 'attaque')
    write(m, 'projette', layer((0, gt('beetle', 467700, 3.9, 0.4, 0.0, 0.002, 0.15), 0), (0.0, rubble(2.0, 0.6), -3), (0.02, fork_dig(0.48, 0.4, 1.0), -4)), 'impact')
    # ratisse : quatre coups de rateau dans le sable
    write(m, 'ratisse', layer(*[(0.13 * k, fork_dig(0.48 + 0.03 * k, 0.25, 1.0 * k), 0 if k == 0 else -2)
                                for k in range(4)]), 'attaque')
    # roule : la boule de sable roule (pierre qui roule sur le sable)
    write(m, 'roule', layer((0, gt('roll', 398516, 1.4, 1.2, 0.0, 0.05, 0.4), 0), (0.0, rockslide(0.0, 1.0, 2.0), -8)), 'attaque')
    # eclate (2) : la boule eclate en gerbe de sable
    write(m, 'eclate1', layer((0, gt('pour', 536803, 0.0, 0.7, 0.0, 0.002, 0.3), 0), (0.0, rubble(2.0, 0.6), -2), (0.0, dirt_hit(0.27, 0.4, 0.0), -4)), 'impact')
    write(m, 'eclate2', layer((0, gt('pour', 536803, 0.0, 0.7, -2.0, 0.002, 0.3), 0), (0.0, rubble(0.0, 0.7), -2)), 'impact')
    # elytres : la carapace s'ouvre (craquement sec) et les ailes partent
    write(m, 'elytres', layer((0, gt('beetle', 467700, 3.9, 0.35, 1.0, 0.002, 0.15), 0), (0.1, gj('buzz', 846433, 1.4, 0.5, 4.0, 0.05, 0.2), -5)), 'attaque')
    # tempete : vrombissement d'ailes + rafale de sable
    write(m, 'tempete', layer((0, gust_wind(0, 0.0, 1.3, 0.0), 0), (0.0, gj('buzz', 642010, 2.1, 1.0, 1.0, 0.08, 0.3), -5), (0.1, gt('pour', 467301, 1.3, 1.0, 0.0, 0.1, 0.3), -6)), 'attaque')
    # cri (2) : la carapace crisse sous le coup
    write(m, 'cri1', layer((0, gt('beetle', 467700, 0.2, 0.35, 2.0, 0.002, 0.12), 0), (0.0, gt('shell', 732981, 0.0, 0.3, 4.0, 0.002, 0.1), -6)), 'voix')
    write(m, 'cri2', layer((0, gt('beetle', 467700, 3.9, 0.35, 3.0, 0.002, 0.12), 0)), 'voix')
    # mort : se retourne (carapace qui heurte le sol), pattes qui grattent puis plus rien
    write(m, 'mort', layer((0, gt('beetle', 467700, 3.9, 0.5, -3.0, 0.002, 0.2), 0), (0.25, body_fall(0.0, 0.6, 2.0), -3),
                           (0.6, gt('dig', 515087, 1.3, 0.6, 3.0, 0.02, 0.3), -8)), 'mort')
    # ambiance (2) : cliquetis et sable qui glisse
    write(m, 'ambiance1', layer((0, gt('shell', 732981, 0.0, 0.8, 1.0, 0.05, 0.3), 0), (0.3, gt('sand', 362024, 1.3, 0.4, 4.0, 0.02, 0.2), -8)), 'ambiance')
    write(m, 'ambiance2', layer((0, gt('beetle', 467700, 0.7, 0.8, 1.0, 0.05, 0.3), 0)), 'ambiance')


def sphinxet(rng):
    m = 'sphinxet'
    chime_t = lambda d=1.2, st=0.0, t=0.0, sid=398496: T('jad_chimes', sid, t, d, st, 0.002, 0.5)     # vrais carillons
    bowl_t = lambda d=2.0, st=0.0, sid=271370, t=0.0: T('jad_bowl', sid, t, d, st, 0.003, 1.0)       # vrai bol chantant
    # pas (4) : pattes de pierre sur la dalle, un peu de sable
    for k in range(4):
        write(m, f'pas{k + 1}', layer((0, step(k, -1.0 + k * 0.5), 0), (0.02, gt('sand', 362024, (1.3, 3.0, 3.5, 1.6)[k], 0.2, 4.0, 0.005, 0.1), -10)), 'pas')
    # gronde (2) : vrai lion qui gronde, la pierre vibre
    write(m, 'gronde1', layer((0, gt('growl', 63668, 0.5, 1.0, 3.0, 0.03, 0.3), 0), (0.0, grind(-4.0), -12)), 'voix')
    write(m, 'gronde2', layer((0, gt('growl', 63668, 1.3, 0.9, 4.0, 0.03, 0.3), 0)), 'voix')
    # griffe (2) : la patte fend l'air ; touche (2) : griffes de pierre qui dechirent
    write(m, 'griffe1', layer((0, swish(0, 0.35, 1.0), 0), (0.0, gt('hiss', 559270, 0.1, 0.4, 4.0, 0.01, 0.15), -8)), 'attaque')
    write(m, 'griffe2', layer((0, swish(1, 0.35, 2.0), 0)), 'attaque')
    write(m, 'touche1', layer((0, rock(2.0, 0.4), 0), (0.0, swipe(2.0, 0.35), -4)), 'impact')
    write(m, 'touche2', layer((0, chip(1.0), 0), (0.0, swipe(0.0, 0.35), -4)), 'impact')
    # rugit : vrai rugissement de lion, plus clair (petit sphinx), echo de pierre
    write(m, 'rugit', layer((0, gt('growl', 516829, 0.9, 1.4, 2.0, 0.02, 0.4), 0), (0.0, gt('growl', 270383, 3.3, 1.2, 3.0, 0.02, 0.4), -6), (0.1, rumble(0.0, 1.0, 4.0), -14)), 'voix')
    # onde : l'onde de sable part en sifflant
    write(m, 'onde', layer((0, gust_wind(1, 0.0, 1.0, 2.0), 0), (0.0, gt('pour', 467301, 1.3, 0.9, 2.0, 0.05, 0.3), -4)), 'attaque')
    # sceau : le sceau se grave en tintant ; colonne : la lumiere jaillit
    write(m, 'sceau', layer((0, chime_t(1.2, 0.0), 0), (0.0, bowl_t(1.4, 0.0), -4)), 'attaque')
    write(m, 'colonne', layer((0, bowl_t(1.6, 5.0), 0), (0.0, deep_whoosh(0.9, 2.0), -2), (0.05, crack(2.0, 0.6), -6)), 'impact')
    # cri (2) : la pierre se fend, grondement bref
    write(m, 'cri1', layer((0, gt('growl', 270383, 0.3, 0.45, 4.0, 0.01, 0.15), 0), (0.0, crack(1.0, 0.4), -8)), 'voix')
    write(m, 'cri2', layer((0, gt('growl', 516829, 0.4, 0.45, 4.5, 0.01, 0.15), 0), (0.0, rock(1.0, 0.4), -8)), 'voix')
    # mort : dernier grondement, la statue s'effondre en sable
    write(m, 'mort', layer((0, gt('growl', 63668, 1.8, 1.0, 2.0, 0.02, 0.5), 0), (0.6, rockslide(0.0, 1.0, 2.0), -2), (0.9, gt('pour', 467301, 0.9, 1.2, 0.0, 0.05, 0.6), -4)), 'mort')
    # ambiance (2) : ronronnement de pierre (vrai chat, plus grave)
    write(m, 'ambiance1', layer((0, gt('purr', 528949, 0.7, 1.4, -4.0, 0.1, 0.4), 0)), 'ambiance')
    write(m, 'ambiance2', layer((0, gt('purr', 575933, 4.3, 1.4, -1.0, 0.1, 0.4), 0)), 'ambiance')


def ushabti(rng):
    m = 'ushabti'
    knock = lambda sid=368614, st=0.0, d=0.35: gt('pottery', sid, 0.0, d, st, 0.002, 0.12)       # vraie poterie qui cogne
    clink = lambda sid=128286, t=0.0, d=0.45, st=0.0: gt('pottery' if sid == 756421 else 'ceramic', sid, t, d, st, 0.002, 0.15)  # vraie faience qui tinte
    shatter = lambda sid=148036, t=0.0, d=1.6, st=0.0: gt('ceramic', sid, t, d, st, 0.002, 0.5)  # vraie ceramique qui eclate
    # pas (4) : petit saut raide, la faience cogne la dalle, un peu de sable
    for k in range(4):
        write(m, f'pas{k + 1}', layer((0, knock((368614, 368613)[k % 2], -3.0 + k * 0.7), 0), (0.0, dirt_hit(0.27, 0.3, -2.0 + k), -8),
                                     (0.02, gt('sand', 362024, (1.3, 3.0, 3.5, 1.6)[k], 0.2, 2.0, 0.005, 0.1), -14)), 'pas')
    # tinte (2) : la faience tinte (quand il se met en branle)
    write(m, 'tinte1', layer((0, clink(128286, 0.0, 0.45, 0.0), 0)), 'attaque')
    write(m, 'tinte2', layer((0, clink(756421, 0.2, 0.4, -1.0), 0)), 'attaque')
    # houe (2) : les houes fendent l'air
    write(m, 'houe1', layer((0, swish(0, 0.4, -1.0), 0), (0.0, deep_whoosh(0.5, 3.0), -6)), 'attaque')
    write(m, 'houe2', layer((0, swish(1, 0.4, 0.0), 0), (0.0, swipe(-2.0, 0.4), -6)), 'attaque')
    # fend (2) : les lames frappent, la dalle se fend
    write(m, 'fend1', layer((0, crack(0.0, 0.8), 0), (0.0, dirt_hit(0.27, 0.4, -2.0), -2), (0.0, gt('ceramic', 534534, 0.4, 0.5, -2.0, 0.002, 0.2), -6)), 'impact')
    write(m, 'fend2', layer((0, crack(1.5, 0.7), 0), (0.0, rock(-1.0, 0.5), -2), (0.0, dirt_hit(0.27, 0.4, 0.0), -4)), 'impact')
    # sillon : la houe plantee laboure, la terre s'ouvre en filant
    write(m, 'sillon', layer((0, gt('dig', 515087, 1.3, 0.8, 0.0, 0.02, 0.3), 0), (0.0, rubble(0.0, 0.9), -4), (0.1, gt('pour', 536803, 0.0, 0.7, -1.0, 0.002, 0.3), -6)), 'attaque')
    # epis : les epis surgissent (herbes seches froissees)
    write(m, 'epis', layer((0, rustle(0.3, 0.6, 0.0), 0), (0.1, rustle(0.9, 0.5, 1.0), -5)), 'attaque')
    # saut : il s'arrache du sol
    write(m, 'saut', layer((0, swish(0, 0.5, -3.0), 0), (0.0, dirt_hit(0.27, 0.4, -2.0), -2), (0.0, knock(368614, -2.0, 0.35), -6)), 'attaque')
    # eclats : il retombe, la faience eclate en couronne
    write(m, 'eclats', layer((0, body_fall(0.0, 0.7, 2.0), 0), (0.0, shatter(148036, 0.0, 1.4, 0.0), -1), (0.05, gt('ceramic', 583310, 0.0, 0.7, 1.0, 0.002, 0.2), -5)), 'impact')
    # cri (2) : la glacure se fele
    write(m, 'cri1', layer((0, clink(565642, 0.1, 0.4, 0.0), 0), (0.0, crack(3.0, 0.3), -6)), 'voix')
    write(m, 'cri2', layer((0, gt('ceramic', 534534, 0.4, 0.4, 1.0, 0.002, 0.15), 0), (0.0, clink(128286, 0.0, 0.4, 2.0), -6)), 'voix')
    # mort : il tombe face contre terre et se brise
    write(m, 'mort', layer((0, clink(756421, 0.2, 0.4, -2.0), -4), (0.5, body_fall(0.0, 0.8, 1.0), 0), (0.52, shatter(148036, 0.0, 2.4, -1.0), 0),
                           (0.6, gt('ceramic', 583310, 0.0, 0.7, -2.0, 0.002, 0.2), -4)), 'mort')
    # ambiance (2) : cliquetis de faience, a peine
    write(m, 'ambiance1', layer((0, clink(756421, 0.2, 0.4, -3.0), 0), (0.25, knock(368613, -4.0, 0.3), -8)), 'ambiance')
    write(m, 'ambiance2', layer((0, clink(128286, 0.0, 0.45, -4.0), 0), (0.3, knock(368614, -3.0, 0.3), -8)), 'ambiance')


def uraeus(rng):
    m = 'uraeus'
    hiss = lambda d=0.7, st=0.0, t=1.4: gt('hiss', 819958, t, d, st, 0.01, min(0.3, d / 2))     # vrai serpent qui siffle
    bowl_t = lambda d=2.0, st=0.0, sid=271370, t=0.0: T('jad_bowl', sid, t, d, st, 0.003, 1.0)       # vrai bol chantant
    # pas (4) : les anneaux glissent sur le sable
    for k in range(4):
        write(m, f'pas{k + 1}', layer((0, gt('sand', 362024, (1.3, 3.0, 3.5, 1.6)[k], 0.3, 3.0 + k, 0.02, 0.15), 0), (0.0, rustle(0.66, 0.3, -2.0 + k), -10)), 'pas')
    # siffle (2)
    write(m, 'siffle1', layer((0, hiss(0.7, 0.0), 0)), 'voix')
    write(m, 'siffle2', layer((0, hiss(0.6, 1.5), 0)), 'voix')
    # morsure (2) : la gueule claque
    write(m, 'morsure1', layer((0, swish(0, 0.3, 2.0), -2), (0.06, rock(3.0, 0.3), 0), (0.0, hiss(0.25, 3.0), -6)), 'impact')
    write(m, 'morsure2', layer((0, swipe(2.0, 0.3), -2), (0.06, chip(0.0), 0), (0.0, hiss(0.25, 4.0), -6)), 'impact')
    # crache : un globe de feu jaillit de la gueule
    write(m, 'crache', layer((0, fire_burst(1, 0.8, 2.0), 0), (0.0, hiss(0.3, 2.0), -6)), 'attaque')
    # embrase (2) : le globe s'ecrase et le sol s'embrase
    write(m, 'embrase1', layer((0, fire_burst(0, 1.0, 0.0), 0), (0.0, dirt_hit(0.27, 0.3, 0.0), -8)), 'impact')
    write(m, 'embrase2', layer((0, fire_burst(2, 1.0, -1.0), 0), (0.0, dirt_hit(0.27, 0.3, -2.0), -8)), 'impact')
    # capuchon : le capuchon claque en s'ouvrant, long sifflement
    write(m, 'capuchon', layer((0, swish(1, 0.4, -4.0), -4), (0.05, hiss(1.0, -1.0, 1.35), 0)), 'attaque')
    # regard : resonance hypnotique (vrai bol chantant), souffle grave
    write(m, 'regard', layer((0, bowl_t(1.8, -3.0), 0), (0.0, hiss(1.0, -2.0, 1.35), -10)), 'attaque')
    # cri (2) : sifflement aigu, il se tord
    write(m, 'cri1', layer((0, hiss(0.35, 3.0), 0), (0.0, swish(0, 0.3, 3.0), -10)), 'voix')
    write(m, 'cri2', layer((0, hiss(0.35, 4.5), 0)), 'voix')
    # mort : long sifflement qui retombe, le cou s'abat sur le sable
    write(m, 'mort', layer((0, hiss(1.2, -2.0, 1.35), 0), (0.7, body_fall(0.0, 0.6, 3.0), -4), (0.8, gt('pour', 467301, 1.3, 0.8, 1.0, 0.05, 0.4), -6)), 'mort')
    # ambiance (2) : sifflements tenus, a peine
    write(m, 'ambiance1', layer((0, hiss(0.9, -1.0, 1.35), 0)), 'ambiance')
    write(m, 'ambiance2', layer((0, gt('snake', 553374, 2.1, 0.8, 0.0, 0.05, 0.3), 0)), 'ambiance')


def horakhet(rng):
    m = 'horakhet'
    eagle = lambda t=0.2, d=0.8, st=0.0: gt('eagle', 381200, t, d, st, 0.005, min(0.25, d / 3))      # vrai aigle qui glatit
    falcon = lambda t=2.4, d=0.7, st=0.0: gt('falcon', 351715, t, d, st, 0.005, min(0.25, d / 3))    # vrai faucon
    bowl_t = lambda d=2.0, st=0.0, sid=271370, t=0.0: T('jad_bowl', sid, t, d, st, 0.003, 1.0)       # vrai bol chantant
    chime_t = lambda d=1.2, st=0.0, t=0.0, sid=398496: T('jad_chimes', sid, t, d, st, 0.002, 0.5)    # vrais carillons
    # aile (3) : grandes ailes qui battent
    for k in range(3):
        write(m, f'aile{k + 1}', layer((0, big_wing(k, 0.4, (0.0, -0.8, 0.6)[k]), 0)), 'detail')
    # cri (3)
    write(m, 'cri1', layer((0, eagle(0.2, 0.8, 0.0), 0)), 'voix')
    write(m, 'cri2', layer((0, eagle(1.2, 0.7, 1.0), 0)), 'voix')
    write(m, 'cri3', layer((0, falcon(2.4, 0.7, 0.0), 0)), 'voix')
    # plonge : il replie les ailes et fend l'air
    write(m, 'plonge', layer((0, deep_whoosh(0.9, 0.0), 0), (0.1, swish(1, 0.6, -3.0), -3), (0.0, eagle(0.2, 0.5, 2.0), -8)), 'attaque')
    # serre (2) : les serres lacerent
    write(m, 'serre1', layer((0, swipe(1.0, 0.35), 0), (0.04, rock(3.0, 0.3), -2)), 'impact')
    write(m, 'serre2', layer((0, swipe(-1.0, 0.35), 0), (0.04, chip(1.0), -2)), 'impact')
    # charge : le disque solaire se charge (resonance qui monte)
    write(m, 'charge', layer((0, swell(bowl_t(1.4, 2.0), 0.9), 0), (0.2, chime_t(1.0, 2.0), -6)), 'attaque')
    # rayon : le rayon brulant part du disque
    write(m, 'rayon', layer((0, fire_burst(1, 1.0, 3.0), 0), (0.0, deep_whoosh(0.9, 3.0), -4), (0.0, bowl_t(1.2, 5.0), -13)), 'attaque')
    # brule : le sol s'embrase sous le rayon
    write(m, 'brule', layer((0, fire_burst(0, 1.2, 0.0), 0), (0.0, crack(1.0, 0.6), -6)), 'impact')
    # plumes : les ailes rabattues, les plumes fusent
    write(m, 'plumes', layer((0, big_wing(3, 0.4, 0.0), 0), (0.05, swish(0, 0.35, 2.0), -2), (0.1, swish(1, 0.35, 3.0), -4), (0.15, swish(0, 0.35, 4.0), -6)), 'attaque')
    # touche (2) : une plume d'or se plante
    write(m, 'touche1', layer((0, chip(2.0), 0), (0.0, swish(1, 0.2, 5.0), -8)), 'impact')
    write(m, 'touche2', layer((0, rock(4.0, 0.25), 0), (0.0, swish(0, 0.2, 5.0), -8)), 'impact')
    # blesse (2)
    write(m, 'blesse1', layer((0, eagle(0.2, 0.4, 2.0), 0)), 'voix')
    write(m, 'blesse2', layer((0, falcon(2.4, 0.4, 2.5), 0)), 'voix')
    # mort : dernier cri, il s'abat
    write(m, 'mort', layer((0, eagle(1.2, 0.9, -2.0), 0), (0.9, body_fall(0.0, 0.6, 4.0), -4), (0.3, big_wing(1, 0.35, -2.0), -6)), 'mort')
    # ambiance (2) : cris de rapace au loin
    write(m, 'ambiance1', layer((0, lp(eagle(0.2, 0.8, 0.0), 3500), 0)), 'ambiance')
    write(m, 'ambiance2', layer((0, lp(falcon(2.4, 0.7, -1.0), 3500), 0)), 'ambiance')


# ================================================================================================ Catacombes

def gc(grp, sid, t=0.0, d=0.6, st=0.0, a=0.005, r=0.15):
    return T('mdj_cata_' + grp, sid, t, d, st, a, r)                       # vraie prise des catacombes (groupe court)


def gregorian(i=0, d=1.6, st=0.0):
    t = (0.2, 3.6, 7.7)[i]
    return gc('gregorian', 787598, t, d, st, 0.04, min(0.5, d / 3))       # vrai chant gregorien dans une eglise


def choir_ah(i=0, d=1.4, st=0.0):
    t = (1.7, 2.6, 6.4)[i]
    return gc('aah', 763910, t, d, st, 0.03, min(0.5, d / 3))             # vrai choeur qui tient un « ah »


def female_choir(i=0, d=1.2, st=0.0):
    t = (0.7, 1.6, 2.2)[i]
    return gc('soprano2', 207809, t, d, st, 0.03, min(0.4, d / 3))        # vrai choeur de femmes


def deep_chant(i=0, d=1.4, st=0.0):
    t = (0.3, 3.1, 6.4)[i]
    return gc('monk', 533203, t, d, st, 0.04, min(0.4, d / 3))            # vraie voix grave qui psalmodie


def chantre(rng):
    m = 'chantre'
    # flotte (2) : la soutane bruisse
    write(m, 'flotte1', layer((0, cloth(0, 0.6, -2.0), 0)), 'pas')
    write(m, 'flotte2', layer((0, cloth(2, 0.6, -3.0), 0)), 'pas')
    # chant (3) : bribes de l'office des morts
    write(m, 'chant1', space(layer((0, gregorian(0, 1.6), 0)), 'cave', -8), 'voix')
    write(m, 'chant2', space(layer((0, gregorian(1, 1.5, -1.0), 0)), 'cave', -8), 'voix')
    write(m, 'chant3', space(layer((0, deep_chant(1, 1.4), 0), (0.2, female_choir(0, 1.0, -12.0), -12)), 'cave', -8), 'voix')
    # inspire : grande inspiration avant le psaume
    write(m, 'inspire', layer((0, gc('inhale', 352398, 0.0, 0.75, 0.0, 0.02, 0.2), 0), (0.0, cloth(1, 0.5, 2.0), -10)), 'voix')
    # psaume : le choeur entier chante a pleine voix
    write(m, 'psaume', space(layer((0, choir_ah(0, 1.3, 0.0), 0), (0.0, female_choir(1, 1.1, 0.0), -3), (0.0, deep_chant(1, 1.2, 0.0), -4)), 'cave', -6),
          'attaque')
    # onde : la voix frappe (souffle grave)
    write(m, 'onde', layer((0, deep_whoosh(0.9, -2.0), 0), (0.0, ghost_woosh(0.0, 0.9, 0.0), -4)), 'impact')
    # page (2)
    write(m, 'page1', layer((0, gc('page', 397550, 0.0, 0.8, 0.0, 0.003, 0.15), 0)), 'detail')
    write(m, 'page2', layer((0, gc('page', 840192, 0.0, 0.8, 0.0, 0.003, 0.15), 0)), 'detail')
    # neume : notes chantees qui s'echappent du livre
    write(m, 'neume', space(layer((0, glide(choir_ah(2, 0.6, 3.0), 0.95, 1.15), 0), (0.0, ghost_woosh(0.3, 0.5, 4.0), -9)), 'cave', -8), 'attaque')
    # touche (2) : une note frappe et eclate
    write(m, 'touche1', layer((0, female_choir(0, 0.3, 5.0), 0), (0.0, ghost_woosh(0.0, 0.35, 5.0), -4)), 'impact')
    write(m, 'touche2', layer((0, female_choir(1, 0.3, 4.0), 0), (0.0, ghost_woosh(0.2, 0.35, 6.0), -4)), 'impact')
    # requiem : il entonne et tient la note, le choeur des morts monte
    write(m, 'requiem', space(layer((0, swell(choir_ah(1, 2.0, -2.0), 0.6), 0), (0.0, swell(deep_chant(2, 2.0, -2.0), 0.6), -4),
                                    (0.3, swell(female_choir(0, 1.6, 0.0), 0.8), -6)), 'cave', -5), 'attaque')
    # hurle : les visages hurlent
    write(m, 'hurle', layer((0, gc('wail', 718952, 0.0, 0.7, 0.0, 0.01, 0.2), 0), (0.0, ghost(4, 0.8, 1.0), -4)), 'impact')
    # cri (2)
    write(m, 'cri1', space(layer((0, gc('groan', 754438, 0.2, 0.6, 0.0, 0.01, 0.15), 0)), 'cave', -10), 'voix')
    write(m, 'cri2', space(layer((0, gc('inhale', 252225, 0.0, 0.5, 1.0, 0.01, 0.15), 0)), 'cave', -10), 'voix')
    # mort : derniere note qui descend, le livre tombe, les os s'entrechoquent
    write(m, 'mort', space(layer((0, glide(choir_ah(2, 1.4, 0.0), 1.0, 0.7), 0), (1.1, gc('book', 319809, 0.0, 0.4, 0.0, 0.002, 0.1), -2),
                                 (1.25, gc('bones', 623701, 0.6, 0.6, 0.0, 0.005, 0.2), -4)), 'cave', -8), 'mort')
    # ambiance (2) : chant lointain sous les voutes
    write(m, 'ambiance1', space(layer((0, lp(gregorian(2, 1.8, -1.0), 2600), 0)), 'cave', -4), 'ambiance')
    write(m, 'ambiance2', space(layer((0, lp(female_choir(1, 1.6, -1.0), 2600), 0)), 'cave', -4), 'ambiance')


def gargoyle(i=0, d=0.9, st=0.0):
    sid, t = ((449820, 0.0), (686721, 0.8), (718009, 1.8))[i]
    return gc('gargoyle', sid, t, d, st, 0.02, 0.3)                       # vraie bete qui rugit (grondement de gargouille)


def stone_scrape(d=0.5, st=0.0):
    return gc('stone_grind', 743239, 0.0, d, st, 0.004, 0.15)            # vraie pierre qui racle la pierre


def gargouillard(rng):
    m = 'gargouillard'
    # pas (4) : griffes de pierre sur la dalle
    for k in range(4):
        write(m, f'pas{k + 1}', layer((0, lp(step(k, -4.0 + k * 0.5), 3500), 0), (0.0, lp(chip(-6.0 - k), 3000), -12)), 'pas')
    # gronde (2)
    write(m, 'gronde1', space(layer((0, gargoyle(0, 1.0, -2.0), 0), (0.0, stone_scrape(0.8, -6.0), -12)), 'cave', -9), 'voix')
    write(m, 'gronde2', space(layer((0, lowshelf(gargoyle(1, 0.9, -3.0), 200, 4), 0), (0.0, stone_scrape(0.6, -5.0), -12)), 'cave', -9), 'voix')
    # griffe (2) : griffes de pierre qui fendent l'air
    write(m, 'griffe1', layer((0, swipe(-1.0, 0.4), 0), (0.0, stone_scrape(0.3, 3.0), -8)), 'attaque')
    write(m, 'griffe2', layer((0, swipe(-2.0, 0.4), 0), (0.0, stone_scrape(0.3, 1.0), -8)), 'attaque')
    # touche (2) : la pierre lacere
    write(m, 'touche1', layer((0, swipe(-1.0, 0.35), -2), (0.03, rock(1.0, 0.35), 0), (0.03, chip(-3.0), -6)), 'impact')
    write(m, 'touche2', layer((0, swipe(-2.0, 0.35), -2), (0.03, rock(-1.0, 0.35), 0), (0.03, chip(-5.0), -6)), 'impact')
    # ailes (2) : de lourdes ailes de pierre battent
    write(m, 'ailes1', layer((0, big_wing(0, 0.45, -3.0), 0), (0.0, stone_scrape(0.35, -4.0), -10)), 'detail')
    write(m, 'ailes2', layer((0, big_wing(1, 0.45, -2.0), 0), (0.0, stone_scrape(0.35, -3.0), -10)), 'detail')
    # bond : il se detend d'un coup
    write(m, 'bond', layer((0, gargoyle(2, 0.5, -1.0), 0), (0.0, deep_whoosh(0.7, -2.0), -4)), 'attaque')
    # impact : il retombe de tout son poids, la dalle eclate
    write(m, 'impact', space(layer((0, rock(-4.0, 0.8), 0), (0.0, quake(1.0), -3), (0.0, thud(-3.0, 0.9), -2), (0.02, crack(-1.0, 0.9), -4), (0.05, rubble(-2.0, 0.8), -6)), 'cave', -8),
          'impact')
    # gargouille : il vomit l'eau croupie
    write(m, 'gargouille', space(layer((0, gargoyle(0, 0.5, -6.0), -4), (0.1, T('mdj_jardins_pour', 151895, 0.7, 1.2, -3.0, 0.03, 0.3), 0),
                                       (0.1, T('mdj_galion_bigsplash', 666549, 0.2, 1.0, -2.0, 0.02, 0.3), -4)), 'cave', -9), 'attaque')
    # flaque : l'eau croupie gicle au sol
    write(m, 'flaque', layer((0, splash(3, 0.7, -2.0), 0), (0.0, T('mdj_galion_bigsplash', 666549, 0.2, 0.6, -1.0, 0.002, 0.2), -4)), 'impact')
    # cri (2) : la pierre se fend, il grogne
    write(m, 'cri1', layer((0, crack(1.0, 0.5), 0), (0.0, gargoyle(2, 0.4, 1.0), -4)), 'voix')
    write(m, 'cri2', layer((0, crack(0.0, 0.5, 0.3), 0), (0.0, gargoyle(0, 0.4, -1.0), -4)), 'voix')
    # mort : dernier grondement, il s'ecroule en gravats
    write(m, 'mort', space(layer((0, glide(gargoyle(0, 1.0, -3.0), 1.0, 0.8), 0), (0.7, crack(-2.0, 1.0), -2), (0.75, rubble(-1.0, 0.9), -4), (0.8, quake(1.2), -4),
                                 (0.7, thud(-4.0, 0.8), -2)), 'cave', -8), 'mort')
    # ambiance (2) : la pierre craque, l'eau goutte du goulot
    write(m, 'ambiance1', space(layer((0, lp(stone_scrape(0.8, -8.0), 2500), 0), (0.3, drip(0, 0.5, 0.0), -8)), 'cave', -6), 'ambiance')
    write(m, 'ambiance2', space(layer((0, lp(gargoyle(1, 0.8, -6.0), 1800), 0), (0.5, drip(1, 0.5, 0.0), -8)), 'cave', -6), 'ambiance')


def chains(i=0, d=0.6, st=0.0):
    sid, t = ((235960, 0.1), (235960, 1.3), (593458, 0.2), (831768, 0.4), (831768, 2.2))[i]
    return gc('chains', sid, t, d, st, 0.005, min(0.25, d / 3))         # vraies chaines qui cliquettent


def whip_crack(i=0, st=0.0):
    sid, t, d = ((615761, 0.15, 0.5), (529925, 0.0, 0.5), (885624, 0.0, 0.33))[i]
    return gc('whip', sid, t, d, st, 0.001, 0.15)                        # vrai fouet qui claque


def mantra(i=0, d=1.6, st=0.0):
    t = (0.3, 3.1, 6.0)[i]
    return gc('monk', 533203, t, d, st, 0.05, min(0.5, d / 3))           # vraie voix grave qui psalmodie


def flagellant(rng):
    m = 'flagellant'
    # pas (4) : un pied nu sur la dalle, le boulet qui traine
    for k in range(4):
        write(m, f'pas{k + 1}', layer((0, lp(step(k, -5.0 + k * 0.4), 3200), 0), (0.05, lp(chains(k % 2, 0.35, -2.0 - k), 4000), -18)), 'pas')
    # prie (3) : il marmonne sa penitence sous la cagoule
    for k in range(3):
        write(m, f'prie{k + 1}', space(lp(mantra(k, 1.5, -1.0 + k * 0.5), 2600), 'cave', -9), 'voix')
    # fouet (2) : les chainettes sifflent et claquent
    write(m, 'fouet1', layer((0, swipe(1.0, 0.35), -4), (0.08, whip_crack(0, 0.0), 0), (0.08, chains(1, 0.3, 2.0), -10)), 'attaque')
    write(m, 'fouet2', layer((0, swipe(0.0, 0.35), -4), (0.06, whip_crack(1, -1.0), 0), (0.06, chains(2, 0.3, 1.0), -10)), 'attaque')
    # touche (2) : les crochets dechirent la chair
    write(m, 'touche1', layer((0, gc('whip', 399183, 0.05, 0.4, 0.0, 0.001, 0.15), 0), (0.0, whip_crack(2, 1.0), -6)), 'impact')
    write(m, 'touche2', layer((0, gc('whip', 399183, 0.05, 0.4, -2.0, 0.001, 0.15), 0), (0.0, whip_crack(0, -1.0), -6)), 'impact')
    # chaine : la chaine a grappin file en se deroulant
    write(m, 'chaine', layer((0, chains(0, 0.9, 0.0), 0), (0.0, swipe(-2.0, 0.5), -6)), 'attaque')
    # harpon : le grappin mord
    write(m, 'harpon', layer((0, whip_crack(0, -2.0), 0), (0.02, punch(-3.0, 0.4), -2), (0.0, chains(0, 0.5, -1.0), -6)), 'impact')
    # penitence : il tombe a genoux dans ses chaines
    write(m, 'penitence', space(layer((0, body_fall(0.0, 0.6, 1.0), 0), (0.0, chains(0, 0.8, -2.0), -2), (0.15, gc('groan', 754438, 0.1, 0.8, -3.0, 0.02, 0.3), -5)),
                                'cave', -9), 'attaque')
    # jaillit : des chaines surgissent de la dalle fendue
    write(m, 'jaillit', space(layer((0, chains(0, 1.1, -3.0), 0), (0.05, chains(2, 0.9, -1.0), -2), (0.0, crack(-1.0, 0.7), -9), (0.0, rubble(-2.0, 0.7), -9)),
                              'cave', -8), 'impact')
    # cri (2) : il gemit sous la cagoule
    write(m, 'cri1', layer((0, gc('groan', 196723, 1.2, 0.6, 0.0, 0.01, 0.2), 0), (0.0, chains(1, 0.3, 0.0), -12)), 'voix')
    write(m, 'cri2', layer((0, gc('groan', 196723, 0.6, 0.7, 1.0, 0.01, 0.2), 0), (0.0, chains(0, 0.3, -1.0), -12)), 'voix')
    # mort : un long soupir, il s'abat dans le fracas de ses chaines
    write(m, 'mort', space(layer((0, gc('groan', 754438, 0.0, 1.0, -3.0, 0.02, 0.4), 0), (0.8, body_fall(0.0, 0.7, -1.0), -2), (0.8, chains(0, 1.2, -2.0), -2),
                                 (1.1, chains(3, 0.8, -4.0), -6)), 'cave', -8), 'mort')
    # ambiance (2) : des chaines cliquettent dans le noir, une priere lointaine
    write(m, 'ambiance1', space(layer((0, lp(chains(0, 1.2, -3.0), 3500), 0), (0.2, gc('whisper', 234044, 1.1, 1.0, -2.0, 0.05, 0.3), -6)), 'cave', -6), 'ambiance')
    write(m, 'ambiance2', space(layer((0, gc('groan', 754438, 0.1, 1.0, -5.0, 0.03, 0.3), 0), (0.4, lp(chains(2, 0.6, -4.0), 3500), -6)), 'cave', -6), 'ambiance')


def bone_crunch(i=0, d=0.4, st=0.0):
    t = (3.3, 3.7, 2.6)[i]
    return gc('bones', 473526, t, d, st, 0.003, 0.12)                     # vrais os qui craquent et s'ecrasent


def bone_clack(i=0, d=0.3, st=0.0):
    t = (0.3, 0.6, 0.9)[i]
    return gc('bones', 623701, t, d, st, 0.002, 0.1)                      # vrais os qui s'entrechoquent


def bone_snap(st=0.0, d=0.4):
    return gc('bone_crack', 869107, 0.0, d, st, 0.002, 0.12)              # vrai os qui casse


def ossecolosse(rng):
    m = 'ossecolosse'
    # pas (4) : lourds poings et pieds d'os sur la dalle, os qui cliquettent
    for k in range(4):
        write(m, f'pas{k + 1}', layer((0, lp(thud(-5.0 + k * 0.6, 0.5), 2400), 0), (0.03, bone_clack(k % 3, 0.25, -2.0 + k), -8)), 'pas')
    # gronde (2) : une voix caverneuse sort de la cage
    write(m, 'gronde1', space(layer((0, lowshelf(gargoyle(2, 0.9, -6.0), 200, 5), 0), (0.2, bone_clack(0, 0.3, -3.0), -10)), 'cave', -8), 'voix')
    write(m, 'gronde2', space(layer((0, lowshelf(gargoyle(1, 0.9, -6.0), 200, 5), 0), (0.3, bone_clack(1, 0.3, -4.0), -10)), 'cave', -8), 'voix')
    # rugit : le grand cri de l'ossuaire
    write(m, 'rugit', space(layer((0, lowshelf(gargoyle(2, 1.2, -4.0), 180, 6), 0), (0.0, gc('groan', 196723, 0.6, 1.2, -5.0, 0.02, 0.4), -4),
                                  (0.3, bone_clack(2, 0.4, -2.0), -8)), 'cave', -7), 'voix')
    # frappe : les poings de cranes s'abattent
    write(m, 'frappe', space(layer((0, thud(-4.0, 0.9), 0), (0.0, rock(-3.0, 0.7), -2), (0.0, bone_crunch(0, 0.45, -2.0), -2), (0.02, quake(1.0), -4)),
                             'cave', -8), 'impact')
    # onde : les os roulent en anneau
    write(m, 'onde', layer((0, rubble(-1.0, 0.8), 0), (0.05, bone_clack(0, 0.3, 0.0), -3), (0.2, bone_clack(1, 0.3, 1.0), -4), (0.35, bone_clack(2, 0.3, 2.0), -5)),
          'impact')
    # arrache : il s'arrache des os de la cage
    write(m, 'arrache', layer((0, bone_crunch(1, 0.4, 0.0), 0), (0.1, bone_snap(-1.0, 0.35), -2)), 'attaque')
    # lance : les os sifflent en l'air
    write(m, 'lance', layer((0, swipe(-2.0, 0.45), 0), (0.0, bone_clack(1, 0.3, 2.0), -6)), 'attaque')
    # touche (2) : un os frappe et se brise
    write(m, 'touche1', layer((0, bone_snap(0.0, 0.35), 0), (0.0, bone_clack(0, 0.25, 1.0), -4)), 'impact')
    write(m, 'touche2', layer((0, bone_crunch(2, 0.35, 1.0), 0), (0.0, bone_clack(2, 0.25, 2.0), -4)), 'impact')
    # cage : les cotes surgissent de la dalle et se referment
    write(m, 'cage', space(layer((0, crack(-1.0, 0.7), -2), (0.0, bone_crunch(0, 0.45, -3.0), 0), (0.08, bone_crunch(1, 0.4, -1.0), -2),
                                 (0.15, bone_clack(0, 0.3, -2.0), -4), (0.0, rubble(-2.0, 0.6), -8)), 'cave', -8), 'impact')
    # cri (2) : les os s'entrechoquent sous le coup
    write(m, 'cri1', layer((0, bone_clack(0, 0.3, -1.0), 0), (0.0, bone_crunch(2, 0.3, -2.0), -4), (0.0, lowshelf(gargoyle(0, 0.4, -4.0), 200, 4), -6)), 'voix')
    write(m, 'cri2', layer((0, bone_clack(1, 0.3, -2.0), 0), (0.0, bone_snap(-2.0, 0.3), -5), (0.0, lowshelf(gargoyle(1, 0.4, -5.0), 200, 4), -6)), 'voix')
    # mort : dernier grondement, il s'effondre en un tas d'os qui roulent
    write(m, 'mort', space(layer((0, lowshelf(gargoyle(2, 1.1, -4.0), 180, 5), 0), (0.9, thud(-4.0, 0.8), -2), (0.9, bone_crunch(0, 0.45, -2.0), -2),
                                 (1.0, rubble(-1.0, 0.9), -4), (1.0, bone_clack(0, 0.3, -1.0), -4), (1.2, bone_clack(1, 0.3, 0.0), -6),
                                 (1.4, bone_clack(2, 0.3, 1.0), -8)), 'cave', -8), 'mort')
    # ambiance (2) : des os cliquettent, l'ame souffle dans la cage
    write(m, 'ambiance1', space(layer((0, bone_crunch(1, 0.4, -4.0), -2), (0.3, stone_scrape(0.6, -6.0), -6)), 'cave', -6), 'ambiance')
    write(m, 'ambiance2', space(layer((0, lp(stone_scrape(0.8, -8.0), 2500), 0), (0.4, bone_crunch(2, 0.35, -3.0), -4)), 'cave', -6), 'ambiance')


def encensier(rng):
    m = 'encensier'
    # pas (4) : la chape traine, la chaine tinte
    for k in range(4):
        write(m, f'pas{k + 1}', layer((0, lp(step(k, -6.0 + k * 0.4), 2000), -2), (0.02, lp(chains(k % 2, 0.3, 3.0 + k * 0.5), 5000), -16)), 'pas')
    # prie (3) : le choeur grave
    for k in range(3):
        write(m, f'prie{k + 1}', space(lp(mantra(k, 1.5, -2.0 + k * 0.5), 2800), 'cave', -10), 'voix')
    # balance (2) : l'encensoir fend l'air au bout de sa chaine
    write(m, 'balance1', layer((0, swipe(-3.0, 0.5), 0), (0.0, chains(1, 0.45, 2.0), -8)), 'attaque')
    write(m, 'balance2', layer((0, swipe(-4.0, 0.5), 0), (0.0, chains(2, 0.45, 1.0), -8)), 'attaque')
    # touche (2) : le bronze sonne sur la chair
    write(m, 'touche1', layer((0, punch(-3.0, 0.4), 0), (0.0, chains(0, 0.4, -2.0), -5)), 'impact')
    write(m, 'touche2', layer((0, punch(-1.0, 0.4), 0), (0.0, chains(3, 0.4, -3.0), -5)), 'impact')
    # fume : une bouffee d'encens se repand
    write(m, 'fume', space(layer((0, puff(-4.0, 0.9), 0), (0.1, puff(-7.0, 1.1), -4), (0.0, chains(1, 0.4, 2.0), -12)), 'cave', -9), 'attaque')
    # benit : le choeur des morts repond a la benediction
    write(m, 'benit', space(layer((0, choir_ah(0, 1.6, -4.0), 0), (0.0, mantra(0, 1.6, -2.0), -5), (0.45, deep_whoosh(0.8, -2.0), -6),
                                  (0.0, chains(4, 0.7, 2.0), -10)), 'cave', -6), 'attaque')
    # cri (2)
    write(m, 'cri1', layer((0, gc('groan', 754438, 0.1, 0.6, -3.0, 0.01, 0.2), 0), (0.0, chains(1, 0.3, 2.0), -12)), 'voix')
    write(m, 'cri2', layer((0, gc('groan', 196723, 0.6, 0.6, -1.0, 0.01, 0.2), 0), (0.0, chains(0, 0.3, 1.0), -12)), 'voix')
    # mort : un long soupir, l'encensoir tombe et se vide
    write(m, 'mort', space(layer((0, gc('groan', 754438, 0.0, 1.0, -4.0, 0.02, 0.4), 0), (0.7, body_fall(0.0, 0.6, 0.0), -3), (0.75, chains(3, 0.9, -2.0), -2),
                                 (0.8, punch(-5.0, 0.4), -4), (0.9, puff(-6.0, 1.0), -8)), 'cave', -7), 'mort')
    # ambiance (2)
    write(m, 'ambiance1', space(layer((0, lp(chains(0, 0.8, 4.0), 5000), -4), (0.3, lp(mantra(1, 1.4, -5.0), 1600), -4)), 'cave', -6), 'ambiance')
    write(m, 'ambiance2', space(layer((0, lp(female_choir(0), 2000), -2), (0.2, lp(chains(2, 0.6, 3.0), 5000), -10)), 'cave', -6), 'ambiance')


# ------------------------------------------------------------------------------------------------ Forge des Profondeurs

def enclumier(rng):
    m = 'enclumier'
    for k in range(4):
        write(m, f'pas{k + 1}', layer((0, lp(dj.struck(k, -9.0 + k * 0.5, 0.35), 2200), -6), (0, thud(-5.0 + k * 0.4, 0.45), 0)), 'pas')
    write(m, 'gronde1', space(layer((0, lp(T('for_creak', 828392, 0.2, 1.1, -5, 0.03, 0.4), 3000), 0), (0.1, dj.furnace(1.0, -3), -5)), 'cave', -8), 'voix')
    write(m, 'gronde2', space(layer((0, lp(T('for_creak', 882559, 1.0, 1.0, -5, 0.05, 0.4), 3000), 0), (0.0, dj.furnace(1.0, -4), -5)), 'cave', -8), 'voix')
    write(m, 'leve', layer((0, T('for_creak', 828392, 0.2, 0.7, 2, 0.02, 0.3), -3), (0.15, swipe(-4.0, 0.5), 0)), 'attaque')
    write(m, 'frappe', space(layer((0, T('for_clang', 614062, 0.0, 1.0, -4, 0.001, 0.4), -2), (0.0, thud(-5.0, 0.9), 0),
                                   (0.0, rock(-3.0, 0.7), -3), (0.02, quake(1.0), -5)), 'cave', -8), 'impact')
    write(m, 'enclume', space(layer((0, dj.anvil(0, -3, 1.4), 0), (0.0, dj.struck(1, -5, 1.2), -8)), 'cave', -8), 'impact')
    write(m, 'etincelles', layer((0, dj.sparks(1.1, 0), 0), (0.0, dj.flame(1, -2, 0.9), -4), (0.0, dj.anvil(1, -4, 1.0), -8)), 'attaque')
    write(m, 'charge', layer((0, T('for_creak', 882559, 2.0, 0.8, 0, 0.02, 0.3), -5), (0.05, deep_whoosh(0.9, -2.0), -2), (0.0, dj.flame(2, -3, 0.9), -5)), 'attaque')
    write(m, 'choc', layer((0, T('for_clang', 614062, 0.0, 1.0, -2, 0.001, 0.4), 0), (0.0, punch(-4.0, 0.5), 0), (0.02, thud(-3.0, 0.6), -4)), 'impact')
    write(m, 'cri1', layer((0, dj.struck(2, -3, 0.6), 0), (0.0, punch(-4.0, 0.4), -6)), 'voix')
    write(m, 'cri2', layer((0, dj.struck(3, -4, 0.6), 0), (0.0, T('for_creak', 828392, 0.4, 0.5, -3, 0.02, 0.2), -6)), 'voix')
    write(m, 'mort', space(layer((0, T('for_creak', 828392, 0.2, 1.2, -5, 0.02, 0.4), 0), (0.9, dj.crash(-3, 1.6), 0), (0.95, thud(-5.0, 0.9), -2),
                                 (1.1, dj.anvil(2, -6, 1.3), -6), (0.6, dj.hiss(1.4, -3), -10)), 'cave', -8), 'mort')
    write(m, 'ambiance1', space(layer((0, dj.furnace(2.2, -2), 0), (0.6, lp(dj.anvil(3, -8, 0.9), 2000), -12)), 'cave', -6), 'ambiance')
    write(m, 'ambiance2', space(layer((0, dj.furnace(2.0, -5), 0), (0.4, lp(T('for_creak', 882559, 0.4, 1.0, -4, 0.1, 0.4), 2500), -8)), 'cave', -6), 'ambiance')


def soufflet(rng):
    m = 'soufflet'
    for k in range(4):
        write(m, f'pas{k + 1}', layer((0, lp(dj.struck(k, -1.0 + k, 0.18), 4000), -4), (0, thud(-1.0 + k * 0.5, 0.2), -6)), 'pas')
    write(m, 'halete1', space(layer((0, lp(dj.bellows(1.1, 0, 1.9), 4500), 0), (0.3, T('for_creak', 828392, 0.4, 0.5, 4, 0.02, 0.2), -10)), 'cave', -9), 'voix')
    write(m, 'halete2', space(layer((0, lp(dj.bellows(1.0, 2, 1.9), 4500), 0), (0.0, dj.hiss(0.8, 3), -12)), 'cave', -9), 'voix')
    write(m, 'gonfle', layer((0, dj.bellows(0.9, -2, 1.9), 0), (0.0, T('for_creak', 828392, 0.2, 0.7, 2, 0.02, 0.3), -8)), 'attaque')
    write(m, 'flamme', space(layer((0, dj.flame(0, -2, 1.2), 0), (0.1, dj.flame(1, -1, 1.0), -3), (0.0, dj.bellows(1.1, -3, 1.9), -5)), 'cave', -10), 'attaque')
    write(m, 'rafale', space(layer((0, deep_whoosh(0.9, 2.0), 0), (0.0, puff(-3.0, 0.9), -2), (0.0, dj.hiss(0.6, -2), -6), (0.0, punch(-5.0, 0.4), -8)), 'cave', -9), 'impact')
    write(m, 'crache', layer((0, puff(2.0, 0.4), 0), (0.0, dj.flame(2, 3, 0.5), -5), (0.0, dj.struck(1, 3, 0.25), -14)), 'attaque')
    write(m, 'braise1', layer((0, dj.flame(1, 1, 0.6), 0), (0.0, thud(-1.0, 0.4), -5)), 'impact')
    write(m, 'braise2', layer((0, dj.flame(2, 0, 0.6), 0), (0.0, rock(2.0, 0.3), -8)), 'impact')
    write(m, 'cri1', layer((0, T('for_creak', 882559, 1.0, 0.45, 5, 0.01, 0.2), 0), (0.0, puff(0.0, 0.4), -5)), 'voix')
    write(m, 'cri2', layer((0, T('for_creak', 828392, 0.4, 0.45, 6, 0.01, 0.2), 0), (0.0, dj.hiss(0.4, 2), -7)), 'voix')
    write(m, 'mort', space(layer((0, dj.bellows(1.6, -4, 1.9), 0), (0.1, T('for_creak', 828392, 0.2, 1.0, -2, 0.02, 0.4), -5), (0.9, dj.hiss(1.3, -4), -6),
                                 (1.1, dj.crash(1, 1.1), -5), (1.15, thud(-2.0, 0.6), -5)), 'cave', -8), 'mort')
    write(m, 'ambiance1', space(layer((0, lp(dj.bellows(1.6, -3, 1.9), 3000), 0)), 'cave', -7), 'ambiance')
    write(m, 'ambiance2', space(layer((0, dj.furnace(1.8, 2), -2), (0.3, lp(dj.bellows(1.2, 0, 1.9), 3000), -3)), 'cave', -7), 'ambiance')


def rivetier(rng):
    m = 'rivetier'
    for k in range(4):
        write(m, f'pas{k + 1}', layer((0, dj.struck(k, 1.0 + k * 0.5, 0.2), -3), (0, thud(0.0, 0.2), -6)), 'pas')
    write(m, 'cliquete1', layer((0, T('for_drop', 693582, 0.0, 0.3, 7, 0.001, 0.1), 0), (0.18, T('for_drop', 693582, 0.0, 0.3, 9, 0.001, 0.1), -3)), 'voix')
    write(m, 'cliquete2', space(layer((0, T('for_creak', 882559, 1.0, 0.5, 7, 0.01, 0.2), -2), (0.3, T('for_drop', 693582, 0.0, 0.3, 8, 0.001, 0.1), -4)), 'cave', -10), 'voix')
    write(m, 'arme', layer((0, T('for_creak', 828392, 0.2, 0.55, 5, 0.01, 0.2), -2), (0.4, T('for_drop', 693582, 0.0, 0.25, 6, 0.001, 0.1), -3)), 'attaque')
    write(m, 'tir1', space(layer((0, T('for_clang', 614062, 0.0, 0.4, 7, 0.001, 0.15), -4), (0.0, swipe(3.0, 0.4), 0), (0.0, punch(2.0, 0.25), -5)), 'cave', -11), 'attaque')
    write(m, 'tir2', space(layer((0, T('for_clang', 614062, 0.0, 0.4, 9, 0.001, 0.15), -4), (0.0, swipe(4.0, 0.4), 0), (0.0, punch(1.0, 0.25), -5)), 'cave', -11), 'attaque')
    write(m, 'touche1', layer((0, dj.anvil(0, 6, 0.4), -3), (0.0, rock(3.0, 0.3), -4)), 'impact')
    write(m, 'touche2', layer((0, dj.struck(1, 4, 0.4), 0), (0.0, rock(2.0, 0.3), -4)), 'impact')
    write(m, 'plante', space(layer((0, T('for_clang', 614062, 0.0, 0.8, 0, 0.001, 0.3), -2), (0.0, rock(-2.0, 0.6), 0), (0.0, thud(-2.0, 0.6), -2)), 'cave', -9), 'impact')
    write(m, 'jaillit', layer((0, dj.anvil(1, 3, 0.5), -5), (0.0, crack(3.0, 0.4), 0), (0.0, dj.struck(2, 2, 0.4), -6)), 'impact')
    write(m, 'cri1', layer((0, T('for_creak', 882559, 2.0, 0.45, 4, 0.01, 0.2), 0), (0.0, dj.struck(2, 1, 0.3), -5)), 'voix')
    write(m, 'cri2', layer((0, T('for_creak', 828392, 0.4, 0.45, 3, 0.01, 0.2), 0), (0.0, dj.struck(3, 0, 0.3), -5)), 'voix')
    write(m, 'mort', space(layer((0, T('for_creak', 828392, 0.2, 1.0, 1, 0.02, 0.4), 0), (0.7, dj.crash(2, 1.3), -1), (0.9, dj.struck(0, 3, 0.6), -5),
                                 (1.15, T('for_drop', 693582, 0.0, 0.6, 2, 0.001, 0.2), -4), (1.35, T('for_drop', 693582, 0.0, 0.5, 6, 0.001, 0.2), -8)), 'cave', -8), 'mort')
    write(m, 'ambiance1', space(layer((0, lp(T('for_creak', 882559, 0.4, 1.0, 6, 0.1, 0.4), 4000), 0), (0.7, T('for_drop', 693582, 0.0, 0.3, 10, 0.001, 0.1), -10)), 'cave', -7), 'ambiance')
    write(m, 'ambiance2', space(layer((0, lp(T('for_creak', 828392, 0.2, 1.0, 7, 0.1, 0.4), 4000), 0), (0.5, T('for_drop', 693582, 0.0, 0.3, 11, 0.001, 0.1), -10)), 'cave', -7), 'ambiance')


def fondeur(rng):
    m = 'fondeur'
    for k in range(4):
        write(m, f'glisse{k + 1}', layer((0, dj.lava(0.5, -3.0 + k, 5.4 + k * 0.4), 0), (0.0, thud(-5.0 + k * 0.4, 0.3), -8)), 'pas')
    write(m, 'bouillonne1', space(layer((0, dj.lava(1.2, -4.0, 5.4), 0), (0.1, dj.furnace(1.0, -3), -5)), 'cave', -8), 'voix')
    write(m, 'bouillonne2', space(layer((0, dj.lava(1.1, -2.0, 6.8), 0), (0.2, dj.hiss(0.7, -3), -10)), 'cave', -8), 'voix')
    write(m, 'louche', space(layer((0, swipe(-4.0, 0.5), 0), (0.05, dj.flame(1, -2, 0.8), -2), (0.1, dj.lava(0.9, 0.0, 6.0), -4), (0.3, dj.hiss(0.6, 0), -8)), 'cave', -9), 'attaque')
    write(m, 'verse', space(layer((0, dj.lava(2.0, -2.0, 5.4), 0), (0.0, dj.flame(0, -3, 1.2), -3), (0.2, dj.hiss(1.5, -2), -6)), 'cave', -9), 'attaque')
    write(m, 'enfonce', layer((0, dj.lava(1.1, -5.0, 6.4), 0), (0.0, deep_whoosh(0.9, -5.0), -5), (0.4, dj.hiss(0.6, -4), -8)), 'attaque')
    write(m, 'irruption', space(layer((0, dj.boom(2.0, -2), -2), (0.0, dj.flame(0, -2, 1.4), 0), (0.02, dj.flame(2, 0, 1.2), -3), (0.05, rock(-4.0, 0.8), -3),
                                      (0.1, dj.lava(1.4, 0.0, 5.4), -5)), 'cave', -8), 'impact')
    write(m, 'brule1', layer((0, dj.hiss(0.9, 1), 0), (0.0, dj.flame(2, 2, 0.6), -6)), 'impact')
    write(m, 'brule2', layer((0, dj.hiss(0.9, -1), 0), (0.0, dj.lava(0.7, 1.0, 6.2), -5)), 'impact')
    write(m, 'cri1', layer((0, dj.lava(0.6, -5.0, 5.6), 0), (0.0, dj.flame(1, -5, 0.6), -5), (0.0, punch(-5.0, 0.4), -4)), 'voix')
    write(m, 'cri2', layer((0, dj.lava(0.6, -4.0, 7.0), 0), (0.0, dj.hiss(0.5, -4), -6), (0.0, punch(-4.0, 0.4), -4)), 'voix')
    write(m, 'mort', space(layer((0, dj.lava(2.0, -6.0, 5.4), 0), (0.2, dj.hiss(2.0, -3), -3), (1.2, crack(-4.0, 1.0), -4), (1.3, rubble(-3.0, 0.9), -7)), 'cave', -8), 'mort')
    write(m, 'ambiance1', space(layer((0, dj.lava(2.2, -3.0, 5.4), 0)), 'cave', -7), 'ambiance')
    write(m, 'ambiance2', space(layer((0, dj.lava(1.8, -5.0, 6.6), 0), (0.4, dj.furnace(1.4, -4), -8)), 'cave', -7), 'ambiance')


def runegarde(rng):
    m = 'runegarde'
    for k in range(4):
        write(m, f'flotte{k + 1}', space(layer((0, lp(dj.anvil(k, 7.0 - k, 0.45), 5000), -6), (0.0, lp(chains(k % 2, 0.35, 1.0 + k * 0.5), 4500), -4)), 'cave', -9), 'pas')
    write(m, 'murmure1', space(lp(mantra(0, 1.3, -4.0), 2600), 'cave', -4), 'voix')
    write(m, 'murmure2', space(lp(mantra(2, 1.3, -3.0), 2600), 'cave', -4), 'voix')
    write(m, 'taille', space(layer((0, swipe(-4.0, 0.6), 0), (0.0, deep_whoosh(0.8, 0.0), -5), (0.1, dj.anvil(1, -1, 1.0), -7)), 'cave', -8), 'attaque')
    write(m, 'trace', space(layer((0, dj.anvil(2, 5, 1.1), -6), (0.0, mantra(1, 1.1, 0.0), -2), (0.1, swell(dj.hiss(0.8, 4), 1.2), -14)), 'cave', -5), 'attaque')
    write(m, 'rune', space(layer((0, dj.anvil(0, 3, 1.3), -2), (0.0, deep_whoosh(1.0, 3.0), 0), (0.0, crack(2.0, 0.5), -4), (0.0, thud(-4.0, 0.7), -3)), 'cave', -6), 'impact')
    write(m, 'serment', space(layer((0, mantra(0, 1.8, -5.0), 0), (0.0, choir_ah(1, 1.8, -5.0), -6), (0.0, dj.anvil(3, -5, 1.6), -5), (0.0, thud(-6.0, 0.9), -4)),
                              'cave', -5), 'attaque')
    write(m, 'cri1', space(layer((0, mantra(1, 0.45, -1.0), 0), (0.0, dj.struck(2, -2, 0.45), -6)), 'cave', -8), 'voix')
    write(m, 'cri2', space(layer((0, mantra(2, 0.45, 0.0), 0), (0.0, dj.struck(3, -3, 0.45), -6)), 'cave', -8), 'voix')
    write(m, 'mort', space(layer((0, mantra(0, 2.0, -6.0), 0), (0.3, choir_ah(0, 1.8, -7.0), -5), (1.1, dj.crash(-4, 1.3), -5), (1.3, dj.anvil(2, -7, 1.5), -8)), 'cave', -4), 'mort')
    write(m, 'ambiance1', space(lp(mantra(1, 2.0, -7.0), 1500), 'cave', -3), 'ambiance')
    write(m, 'ambiance2', space(layer((0, lp(choir_ah(2, 1.8, -8.0), 1500), -3), (0.5, lp(chains(2, 0.6, -2.0), 3000), -10)), 'cave', -4), 'ambiance')


# ------------------------------------------------------------------------------------------------ Manoir des Soupirs

def mw(sid=269722, t=0.6, d=0.8, st=0.0):
    return T('mdj_manoir_wood', sid, t, d, st, 0.01, 0.25)                  # vrai bois qui craque


def ding(st=0.0, d=1.2):
    return T('mdj_manoir_handbell', 332518, 0.0, d, st, 0.001, 0.5)         # vrai tintement de sonnette


def handbell(d=1.6, st=0.0, t=0.1):
    return T('mdj_manoir_handbell', 396551, t, d, st, 0.003, 0.3)           # vraie cloche a main


def chime(st=0.0, d=1.2):
    return T('mdj_manoir_crystal', 611674, 0.2, d, st, 0.005, 0.4)          # vrai verre qui tinte


def sigh(st=0.0, d=1.2):
    return T('mdj_manoir_sigh', 152721, 0.2, d, st, 0.05, 0.4)              # vrai souffle d'esprit


def moan(st=0.0, d=1.0):
    return T('mdj_manoir_sigh', 507451, 0.0, d, st, 0.03, 0.3)              # vrai soupir fantome


def blade(i=0, st=0.0, d=0.7):
    return T('mdj_manoir_sword', (840716, 840717, 547041, 522701)[i % 4], 0.0, d, st, 0.002, 0.2)   # vraie epee


def heel(t=0.0, d=0.3, st=0.0):
    return T('mdj_manoir_heels', 405115, t, d, st, 0.002, 0.1)              # vrai soulier sur parquet


def waltz(notes, st=0.0):
    """Air de valse « boite a musique » : la vraie sonnette accordee note par note (instant, demi-tons)."""
    return layer(*[(t, ding(n + st, 0.8), 0 if k % 3 == 0 else -5) for k, (t, n) in enumerate(notes)])


AIR = ((0.0, -5), (0.3, 0), (0.55, 3), (0.8, -7), (1.1, 2), (1.35, 5), (1.6, -5))


def valseur(rng):
    m = 'valseur'
    for k in range(4):
        write(m, f'pas{k + 1}', layer((0, lp(swipe(-7.0 + k, 0.35), 2500), -3), (0.05, lp(heel(k * 0.4, 0.25, -2), 3000), -8)), 'pas')
    write(m, 'soupir1', space(sigh(-1, 1.2), 'cave', -6), 'voix')
    write(m, 'soupir2', space(moan(-3, 1.0), 'cave', -6), 'voix')
    write(m, 'tourne', space(layer((0, waltz(((0, 0), (0.12, 4), (0.24, 7), (0.36, 12), (0.48, 7), (0.6, 4)), 2), -6), (0.0, swipe(-3, 0.5), 0),
                                   (0.35, swipe(-1, 0.5), -2), (0.7, swipe(1, 0.5), -3)), 'cave', -7), 'attaque')
    write(m, 'salut', space(layer((0, waltz(((0, -5), (0.25, -1), (0.5, 2))), -4), (0.0, sigh(2, 1.0), -4)), 'cave', -6), 'attaque')
    write(m, 'ronde', space(layer((0, deep_whoosh(0.9, 3.0), 0), (0.0, chime(-4, 1.1), -5), (0.0, female_choir(0, 1.0, 0), -8)), 'cave', -6), 'impact')
    write(m, 'elan', space(layer((0, deep_whoosh(0.8, 5.0), 0), (0.0, swipe(-5, 0.6), -3), (0.0, sigh(5, 0.7), -8)), 'cave', -8), 'attaque')
    write(m, 'touche', layer((0, punch(-3, 0.4), -3), (0.0, chime(3, 0.6), -5)), 'impact')
    write(m, 'cri1', space(moan(2, 0.6), 'cave', -7), 'voix')
    write(m, 'cri2', space(moan(4, 0.5), 'cave', -7), 'voix')
    write(m, 'mort', space(layer((0, waltz(((0, 3), (0.45, 0), (1.0, -5), (1.7, -12))), -4), (0.2, sigh(-5, 2.0), -2)), 'cave', -4), 'mort')
    write(m, 'ambiance1', space(lp(waltz(AIR, -2), 4000), 'cave', -2), 'ambiance')
    write(m, 'ambiance2', space(layer((0, sigh(-4, 2.0), -2), (0.5, lp(waltz(AIR[:4], -7), 2500), -8)), 'cave', -3), 'ambiance')


def lustrelle(rng):
    m = 'lustrelle'
    for k in range(3):
        write(m, f'vol{k + 1}', space(layer((0, chime(k * 2.0 - 1, 0.8), 0)), 'cave', -8), 'pas')
    write(m, 'rire1', space(layer((0, female_choir(1, 0.3, 9), -3), (0.22, female_choir(1, 0.25, 7), -4), (0.42, female_choir(1, 0.3, 4), -5), (0.0, chime(6, 0.8), -6)), 'cave', -5), 'voix')
    write(m, 'rire2', space(layer((0, female_choir(2, 0.25, 8), -3), (0.2, female_choir(2, 0.35, 5), -4), (0.0, chime(3, 0.8), -6)), 'cave', -5), 'voix')
    write(m, 'secoue', layer((0, chime(2, 0.7), 0), (0.15, chime(5, 0.6), -2), (0.3, chime(0, 0.7), -2), (0.0, chains(0, 0.6, 3), -7)), 'attaque')
    write(m, 'volee', space(layer((0, swipe(5.0, 0.4), 0), (0.0, glass_hit(560767, 6, 0.4), -6), (0.05, ding(9, 0.6), -8)), 'cave', -9), 'attaque')
    write(m, 'eclat1', layer((0, glass_hit(560767, 4, 0.4), 0), (0.0, ding(12, 0.4), -10)), 'impact')
    write(m, 'eclat2', layer((0, glass_hit(560767, 7, 0.35), 0), (0.0, chime(8, 0.4), -8)), 'impact')
    write(m, 'monte', space(layer((0, chains(1, 1.1, -3), 0), (0.0, mw(845753, 1.0, 1.0, 2), -6), (0.4, chime(-3, 0.7), -7)), 'cave', -8), 'attaque')
    write(m, 'fracas', space(layer((0, glass_hit(560767, -3, 1.0), 0), (0.0, dj.crash(2, 1.4), -2), (0.0, thud(-4, 0.9), -1), (0.05, chime(-5, 1.4), -4),
                                   (0.15, chains(0, 0.8, -2), -8)), 'cave', -7), 'impact')
    write(m, 'lueur', space(layer((0, dj.flame(1, 3, 1.0), -2), (0.0, ding(0, 1.5), -4), (0.0, ding(7, 1.5), -6), (0.0, chime(-7, 1.2), -3), (0.0, deep_whoosh(0.8, 4.0), -3)), 'cave', -5), 'impact')
    write(m, 'cri1', layer((0, chime(9, 0.5), 0), (0.0, female_choir(0, 0.4, 10), -6)), 'voix')
    write(m, 'cri2', layer((0, chime(6, 0.5), 0), (0.0, glass_hit(560767, 9, 0.2), -6)), 'voix')
    write(m, 'mort', space(layer((0, female_choir(1, 1.0, -2), -5), (0.0, chime(4, 1.0), -4), (0.5, glass_hit(560767, -2, 1.0), 0), (0.55, dj.crash(4, 1.2), -5),
                                 (0.7, chime(-8, 2.0), -4)), 'cave', -5), 'mort')
    write(m, 'ambiance1', space(layer((0, chime(-5, 2.0), 0), (0.8, ding(4, 1.0), -12)), 'cave', -4), 'ambiance')
    write(m, 'ambiance2', space(layer((0, chime(-9, 2.0), 0), (0.3, mw(367053, 0.3, 1.0, 3), -12)), 'cave', -4), 'ambiance')


def majordome(rng):
    m = 'majordome'
    for k in range(4):
        write(m, f'pas{k + 1}', space(heel(k * 0.55, 0.3, -1 + k * 0.4), 'cave', -12), 'pas')
    write(m, 'hum1', space(lp(deep_chant(0, 0.5, 2), 2500), 'cave', -8), 'voix')
    write(m, 'hum2', space(layer((0, lp(deep_chant(1, 0.3, 4), 2500), 0), (0.3, lp(deep_chant(1, 0.35, 2), 2500), -2)), 'cave', -8), 'voix')
    write(m, 'arme', layer((0, T('for_drop', 693582, 0.0, 0.4, 4, 0.001, 0.15), -5), (0.05, swipe(-3, 0.5), 0)), 'attaque')
    write(m, 'lance', space(layer((0, swipe(2.0, 0.5), 0), (0.0, ding(-5, 0.8), -9)), 'cave', -9), 'attaque')
    write(m, 'fracas', space(layer((0, T('for_clang', 614062, 0.0, 0.8, 3, 0.001, 0.3), 0), (0.02, T('for_drop', 693582, 0.0, 0.6, 1, 0.001, 0.2), -4)), 'cave', -9), 'impact')
    write(m, 'cloche', space(layer((0, handbell(1.0, 0), 0), (0.0, ding(2, 1.0), -5)), 'cave', -6), 'impact')
    write(m, 'revers', space(layer((0, swipe(-2.0, 0.5), 0), (0.0, dj.flame(2, 4, 0.5), -7), (0.05, punch(-1, 0.3), -8)), 'cave', -9), 'attaque')
    write(m, 'cri1', layer((0, glass_hit(560767, 1, 0.3), -5), (0.0, lp(deep_chant(0, 0.4, 5), 3000), 0)), 'voix')
    write(m, 'cri2', layer((0, mw(367053, 0.5, 0.4, 7), -2), (0.0, lp(deep_chant(1, 0.4, 3), 3000), 0)), 'voix')
    write(m, 'mort', space(layer((0, lp(deep_chant(0, 1.4, -2), 2500), 0), (0.9, T('for_clang', 614062, 0.0, 0.8, 1, 0.001, 0.3), -3), (1.1, handbell(1.4, -2, 1.6), -2),
                                 (1.2, thud(-3, 0.6), -5)), 'cave', -6), 'mort')
    write(m, 'ambiance1', space(lp(layer((0, ding(0, 0.8), 0), (0.35, ding(0, 0.8), -4)), 3500), 'cave', -1), 'ambiance')
    write(m, 'ambiance2', space(lp(deep_chant(2, 1.6, -3), 1500), 'cave', -2), 'ambiance')


def cadrevif(rng):
    m = 'cadrevif'
    for k, sid in enumerate((269722, 845753, 367053, 642953)):
        write(m, f'pas{k + 1}', layer((0, lp(thud(-2 + k * 0.4, 0.3), 2500), 0), (0.0, mw(sid, 0.5, 0.3, 0), -5)), 'pas')
    write(m, 'craque1', space(mw(269722, 1.6, 1.1, -3), 'cave', -8), 'voix')
    write(m, 'craque2', space(mw(845754, 1.2, 1.0, -2), 'cave', -8), 'voix')
    write(m, 'ouvre', space(layer((0, mw(642953, 0.3, 0.8, -4), -2), (0.1, sigh(-3, 0.8), 0)), 'cave', -6), 'attaque')
    write(m, 'regard', space(layer((0, deep_whoosh(1.0, 4.0), -2), (0.0, female_choir(0, 1.0, -3), 0), (0.0, chime(-9, 1.0), -6)), 'cave', -6), 'impact')
    write(m, 'plonge', layer((0, mw(845753, 2.0, 0.8, 3), -2), (0.0, puff(-4, 0.6), -4), (0.2, swipe(-5, 0.5), -3)), 'attaque')
    write(m, 'mains', space(layer((0, mw(269722, 2.4, 0.9, -5), 0), (0.0, splat(495117, 0.0, 0.5, -4), -4), (0.25, splat(495117, 0.0, 0.5, 0), -6), (0.0, moan(-6, 0.9), -7)), 'cave', -7), 'impact')
    write(m, 'crache', layer((0, puff(1.0, 0.5), 0), (0.0, splat(495117, 0.0, 0.4, 3), -4)), 'attaque')
    write(m, 'splatch', layer((0, splat(495117, 0.0, 0.6, -2), 0), (0.0, thud(-2, 0.3), -9)), 'impact')
    write(m, 'cri1', layer((0, mw(367053, 1.0, 0.5, 2), 0), (0.0, moan(-2, 0.5), -5)), 'voix')
    write(m, 'cri2', layer((0, mw(269722, 3.2, 0.5, 4), 0), (0.0, moan(0, 0.4), -5)), 'voix')
    write(m, 'mort', space(layer((0, moan(-7, 1.4), -3), (0.1, mw(845754, 2.0, 1.2, -4), 0), (1.1, dj.crash(-2, 1.3), -3), (1.15, thud(-4, 0.8), -1),
                                 (1.3, glass_hit(560767, -1, 0.8), -10)), 'cave', -6), 'mort')
    write(m, 'ambiance1', space(lp(layer((0, moan(-8, 1.2), 0), (0.7, moan(-5, 0.9), -6)), 2500), 'cave', -2), 'ambiance')
    write(m, 'ambiance2', space(mw(642953, 0.2, 1.8, -6), 'cave', -5), 'ambiance')


def heaumevide(rng):
    m = 'heaumevide'
    for k in range(4):
        write(m, f'pas{k + 1}', space(layer((0, lp(dj.struck(k, -4.0 + k * 0.5, 0.35), 3500), -3), (0, thud(-4.0 + k * 0.4, 0.4), 0)), 'cave', -12), 'pas')
    write(m, 'echo1', space(lp(deep_chant(0, 0.9, -5), 1800), 'cave', 0), 'voix')
    write(m, 'echo2', space(layer((0, lp(moan(-9, 1.0), 2000), 0), (0.0, dj.struck(2, -7, 1.0), -12)), 'cave', 0), 'voix')
    write(m, 'leve', layer((0, blade(3, -3, 0.9), -3), (0.0, T('for_creak', 882559, 1.0, 0.6, 3, 0.02, 0.2), -7), (0.2, dj.struck(1, -1, 0.4), -8)), 'attaque')
    write(m, 'taille', space(layer((0, blade(0, -5, 0.9), 0), (0.0, deep_whoosh(0.8, -1.0), -2), (0.05, blade(2, -4, 0.9), -4)), 'cave', -8), 'attaque')
    write(m, 'plante', space(layer((0, T('for_clang', 614062, 0.0, 1.0, -2, 0.001, 0.4), 0), (0.0, rock(-3, 0.7), -2), (0.0, thud(-5, 0.9), -1)), 'cave', -7), 'impact')
    write(m, 'lames', layer((0, blade(1, 2, 0.5), 0), (0.0, chime(5, 0.4), -8), (0.0, rock(2, 0.3), -9)), 'impact')
    write(m, 'jette', space(layer((0, deep_whoosh(0.8, 3.0), 0), (0.0, dj.struck(0, 0, 0.6), -5), (0.1, lp(moan(-3, 0.7), 3000), -6)), 'cave', -8), 'attaque')
    write(m, 'morsure', layer((0, T('for_clang', 614062, 0.0, 0.6, 2, 0.001, 0.2), 0), (0.0, dj.struck(1, 2, 0.4), -4)), 'impact')
    write(m, 'cri1', space(layer((0, dj.struck(2, -4, 0.6), 0), (0.0, lp(moan(-7, 0.5), 2000), -6)), 'cave', -8), 'voix')
    write(m, 'cri2', space(layer((0, dj.struck(3, -5, 0.6), 0), (0.0, punch(-4, 0.4), -6)), 'cave', -8), 'voix')
    write(m, 'mort', space(layer((0, lp(moan(-10, 1.4), 2500), -2), (0.6, dj.crash(-3, 1.6), 0), (0.9, T('for_drop', 693582, 0.0, 0.6, -3, 0.001, 0.2), -3),
                                 (1.2, dj.struck(0, -3, 0.7), -4), (1.5, T('for_drop', 693582, 0.0, 0.5, 2, 0.001, 0.2), -7)), 'cave', -5), 'mort')
    write(m, 'ambiance1', space(mw(845754, 0.3, 1.8, -7), 'cave', -4), 'ambiance')
    write(m, 'ambiance2', space(layer((0, lp(deep_chant(1, 1.8, -8), 900), 0), (0.6, dj.struck(1, -8, 1.0), -14)), 'cave', -2), 'ambiance')



# ------------------------------------------------------------------------------------------------ Temple de Jade

def jfox(sid, t=0.0, d=0.6, st=0.0):
    return T('mdj_jade_fox', sid, t, d, st, 0.005, 0.15)                    # vrai renard


def jfish(sid=507094, d=1.0, st=0.0, t=0.0):
    return T('mdj_jade_fish', sid, t, d, st, 0.005, 0.3)                    # vrai poisson qui eclabousse


def jflop(sid=570208, t=0.0, d=0.5, st=0.0):
    return T('mdj_jade_flop', sid, t, d, st, 0.003, 0.15)                   # vrai poisson hors de l'eau


def jpaper(sid=353125, t=0.0, d=0.6, st=0.0):
    return T('mdj_jade_paper', sid, t, d, st, 0.003, 0.15)                  # vrai papier


def lionjade(rng):
    m = 'lionjade'
    for k in range(4):
        write(m, f'pas{k + 1}', layer((0, lp(dj.rock(k % 3, -5.0 + k * 0.4, 0.35), 2200), -2), (0.02, dj.grind(k, -4.0, 0.2), -12)), 'pas')
    write(m, 'gronde1', space(layer((0, dj.lion(1.1, -1.5), 0), (0.0, lp(dj.grind(0, -5.0, 0.4), 1800), -10)), 'cave', -9), 'voix')
    write(m, 'gronde2', space(dj.growl(1.2, -1.0), 'cave', -9), 'voix')
    write(m, 'morsure', layer((0, dj.grunt(0.45, -1.0), 0), (0.0, dj.jade_break(0, -3.0, 0.4), -5), (0.02, dj.rock(1, -1.0, 0.4), -6)), 'attaque')
    write(m, 'rugit', space(layer((0, dj.lion(1.9, -1.0), 0), (0.0, dj.gong(1, -4.0, 2.2), -9), (0.1, dj.rumble(0, -2.0, 1.6), -7)), 'cave', -7), 'attaque')
    write(m, 'bond', layer((0, dj.jwhoosh(0, -3.0, 0.7), 0), (0.0, dj.grunt(0.5, -1.5), -4)), 'attaque')
    write(m, 'choc', space(layer((0, dj.rock(0, -4.0, 1.0), 0), (0.0, dj.taiko(0, -3.0, 1.2), -3), (0.04, dj.stone_crack(0, -2.0, 0.8), -5)), 'cave', -8), 'impact')
    write(m, 'cri1', layer((0, dj.stone_crack(1, 0.0, 0.5), 0), (0.0, dj.grunt(0.45, 0.0), -5)), 'voix')
    write(m, 'cri2', layer((0, dj.stone_crack(0, 1.0, 0.5), 0), (0.0, dj.grunt(0.45, -1.0), -5)), 'voix')
    write(m, 'mort', space(layer((0, dj.lion(1.4, -1.5), -2), (0.9, dj.jade_break(1, -3.0, 1.2), 0), (1.0, dj.rock(2, -4.0, 1.0), -3), (1.25, dj.jade_break(2, -1.0, 0.9), -5)), 'cave', -6), 'mort')
    write(m, 'ambiance1', space(lp(dj.lion(1.6, -1.5), 1100), 'cave', -5), 'ambiance')
    write(m, 'ambiance2', space(lp(layer((0, dj.grind(2, -5.0, 0.4), 0), (0.3, dj.growl(1.0, -1.5), -4)), 1600), 'cave', -5), 'ambiance')


def vulpenne(rng):
    m = 'vulpenne'
    for k in range(4):
        write(m, f'pas{k + 1}', lp(dj.bamboo(k, 2.0 + k, 0.12), 2600), 'pas')
    write(m, 'glapit1', jfox(173208, 0.0, 0.8), 'voix')
    write(m, 'glapit2', space(jfox(445658, 0.4, 0.8), 'cave', -10), 'voix')
    write(m, 'griffes', layer((0, dj.jwhoosh(2, 4.0, 0.35), 0), (0.25, dj.jwhoosh(1, 5.0, 0.3), -1), (0.0, jfox(445658, 1.6, 0.35, 1.0), -8)), 'attaque')
    write(m, 'feux', space(layer((0, dj.flame(), 0), (0.1, dj.chime(1.2, 3.0), -7), (0.7, dj.jwhoosh(0, 2.0, 0.5), -3)), 'cave', -9), 'attaque')
    write(m, 'brule1', layer((0, dj.flame(), 0), (0.0, dj.chime(0.4, 5.0), -10))[:22050], 'impact')
    write(m, 'brule2', layer((0, dj.flame(), 0), (0.0, dj.chime(0.4, 7.0), -10))[:19000], 'impact')
    write(m, 'mirage', space(layer((0, dj.jwhoosh(1, 1.0, 0.7), 0), (0.0, dj.chime(1.0, -2.0), -6), (0.4, jfox(445654, 0.5, 0.5, 1.5), -6)), 'cave', -7), 'attaque')
    write(m, 'cri1', jfox(445654, 2.0, 0.45, 1.0), 'voix')
    write(m, 'cri2', jfox(445659, 1.0, 0.45, 1.5), 'voix')
    write(m, 'mort', space(layer((0, jfox(445658, 3.0, 1.2, -1.0), 0), (0.8, dj.chime(1.4, -3.0), -5), (0.9, dj.jwhoosh(0, -2.0, 0.8), -7)), 'cave', -5), 'mort')
    write(m, 'ambiance1', space(lp(jfox(445659, 0.2, 1.4, -0.5), 3500), 'cave', -4), 'ambiance')
    write(m, 'ambiance2', space(lp(jfox(173208, 0.0, 1.0, -1.5), 2500), 'cave', -3), 'ambiance')


def carpelong(rng):
    m = 'carpelong'
    for k in range(3):
        write(m, f'pas{k + 1}', layer((0, lp(jflop(846432, 0.2 + k * 0.7, 0.25, 1.0), 3500), 0), (0.0, dj.bubbles(0.25, 3.0, 0.5 + k), -10)), 'pas')
    write(m, 'bulle1', space(dj.bubbles(0.9, -3.0, 0.5), 'cave', -10), 'voix')
    write(m, 'bulle2', space(dj.bubbles(0.8, -5.0, 1.5), 'cave', -10), 'voix')
    write(m, 'jet', layer((0, jfish(591348, 1.0, -1.0), 0), (0.0, dj.jwhoosh(2, 0.0, 0.5), -5)), 'attaque')
    write(m, 'eclabousse1', jfish(507094, 0.9), 'impact')
    write(m, 'eclabousse2', jfish(445913, 0.8, -1.0), 'impact')
    write(m, 'queue', layer((0, dj.jwhoosh(0, -2.0, 0.7), 0), (0.2, jflop(570208, 0.3, 0.6, -3.0), -2), (0.25, jfish(507093, 0.9, -2.0), -5)), 'attaque')
    write(m, 'torrent', space(layer((0, dj.bubbles(1.4, -4.0, 0.5), 0), (0.5, jfish(679400, 1.2, -4.0), -2), (0.0, dj.rumble(1, 0.0, 1.4), -10)), 'cave', -9), 'attaque')
    write(m, 'geyser', layer((0, jfish(507093, 0.8, -3.0), 0), (0.0, dj.jwhoosh(1, -1.0, 0.5), -6)), 'impact')
    write(m, 'cri1', jflop(570208, 1.0, 0.45, 1.0), 'voix')
    write(m, 'cri2', jflop(679389, 1.0, 0.45, 0.0), 'voix')
    write(m, 'mort', space(layer((0, jfish(507093, 1.2, -4.0), 0), (0.7, jflop(679389, 0.4, 1.5, -1.0), -3), (1.3, dj.bubbles(0.8, -6.0, 2.0), -8)), 'cave', -8), 'mort')
    write(m, 'ambiance1', space(lp(jfish(679400, 1.6, -2.0), 3000), 'cave', -4), 'ambiance')
    write(m, 'ambiance2', space(dj.bubbles(1.6, -4.0, 2.0), 'cave', -5), 'ambiance')


def jademoine(rng):
    m = 'jademoine'
    for k in range(4):
        write(m, f'pas{k + 1}', lp(dj.bamboo(k, -6.0 + k * 0.5, 0.18), 1800), 'pas')
    write(m, 'mantra1', space(dj.om(1.6, 0.0, 0.5), 'cave', -6), 'voix')
    write(m, 'mantra2', space(dj.om(1.3, 1.0, 2.0), 'cave', -6), 'voix')
    write(m, 'paume', layer((0, dj.jwhoosh(0, 0.0, 0.5), 0), (0.0, dj.emp_grunt(1, 0.0, 0.5), -3), (0.1, dj.taiko(1, 0.0, 0.8), -4)), 'attaque')
    write(m, 'chapelet', space(layer((0, dj.bamboo(0, 3.0, 0.4), 0), (0.08, dj.bamboo(1, 5.0, 0.4), -3), (0.0, dj.jwhoosh(1, 2.0, 0.7), -5), (0.0, dj.chime(1.0, 0.0), -9)), 'cave', -9), 'attaque')
    write(m, 'perle1', layer((0, dj.jade_break(0, 4.0, 0.35), 0), (0.0, dj.bamboo(0, 2.0, 0.3), -5)), 'impact')
    write(m, 'perle2', layer((0, dj.jade_break(1, 3.0, 0.35), 0), (0.0, dj.bamboo(1, 3.0, 0.3), -5)), 'impact')
    write(m, 'gong', space(layer((0, dj.gong(0, -1.0, 2.6), 0), (0.0, dj.om(1.4, -1.0, 0.5), -7)), 'cave', -7), 'attaque')
    write(m, 'sceau', space(layer((0, dj.taiko(0, -1.0, 0.9), 0), (0.0, dj.jade_break(2, -2.0, 0.8), -4), (0.0, dj.rock(1, -2.0, 0.6), -6)), 'cave', -9), 'impact')
    write(m, 'cri1', dj.emp_grunt(0, 0.0, 0.6), 'voix')
    write(m, 'cri2', dj.emp_grunt(2, 0.0, 0.6), 'voix')
    write(m, 'mort', space(layer((0, dj.om(1.8, -1.0, 1.0), 0), (0.9, dj.grind(0, -3.0, 0.4), -5), (1.2, dj.stone_crack(0, -2.0, 0.8), -5), (1.3, dj.bowl(2.0, -2.0), -6)), 'cave', -5), 'mort')
    write(m, 'ambiance1', space(dj.bowl(2.6, 0.0), 'cave', -5), 'ambiance')
    write(m, 'ambiance2', space(lp(dj.om(2.2, -1.0, 0.5), 2000), 'cave', -4), 'ambiance')


def lampion(rng):
    m = 'lampion'
    for k in range(3):
        write(m, f'pas{k + 1}', jpaper(181774, 0.3 + k * 1.1, 0.3, 1.0), 'pas')
    write(m, 'rire1', space(layer((0, dj.emp_laugh(1.5, 1.0), 0), (0.0, jpaper(353125, 0.0, 0.5), -8)), 'cave', -8), 'voix')
    write(m, 'rire2', space(layer((0, dj.emp_laugh(1.0, 0.8), 0), (0.0, dj.bamboo(1, 4.0, 0.2), -8)), 'cave', -8), 'voix')
    write(m, 'flamme', layer((0, dj.flame(), 0), (0.0, dj.jwhoosh(2, -1.0, 0.6), -4)), 'attaque')
    write(m, 'brule1', layer((0, dj.flame(), 0), (0.0, jpaper(398898, 0.2, 0.3), -8))[:24000], 'impact')
    write(m, 'brule2', layer((0, dj.flame(), 0), (0.0, jpaper(693592, 0.2, 0.3), -8))[:21000], 'impact')
    write(m, 'pluie', space(layer((0, dj.jwhoosh(1, -2.0, 0.9), 0), (0.2, dj.flame(), -3), (0.3, jpaper(507941, 0.5, 0.7), -7)), 'cave', -9), 'attaque')
    write(m, 'gonfle', layer((0, swell(jpaper(181774, 0.5, 1.2, -3.0), 1.0), 0), (0.3, swell(dj.hiss(0.9, 0.0), 0.9), -7)), 'attaque')
    write(m, 'eclat', space(layer((0, dj.flame(), 0), (0.0, dj.taiko(0, -2.0, 1.0), -3), (0.0, dj.jwhoosh(0, -4.0, 0.9), -3)), 'cave', -8), 'impact')
    write(m, 'cri1', jpaper(398898, 0.0, 0.5, 1.0), 'voix')
    write(m, 'cri2', jpaper(693592, 0.0, 0.5, 0.0), 'voix')
    write(m, 'mort', space(layer((0, jpaper(398898, 0.3, 1.0, -2.0), 0), (0.4, dj.flame(), -2), (1.0, jpaper(507941, 1.5, 1.2, -4.0), -5), (1.1, dj.bamboo(0, -3.0, 0.4), -8)), 'cave', -7), 'mort')
    write(m, 'ambiance1', space(lp(dj.flame(), 3000), 'cave', -5), 'ambiance')
    write(m, 'ambiance2', space(layer((0, jpaper(181774, 2.0, 1.4, -1.0), 0), (0.6, lp(dj.flame(), 2500), -6)), 'cave', -5), 'ambiance')


# ------------------------------------------------------------------------------------------------ Laboratoire Corrompu

def lslime(sid=442772, t=0.0, d=0.5, st=0.0):
    return T('mdj_labo_slime', sid, t, d, st, 0.003, 0.15)                  # vraie gelee ecrasee


def lsplat(sid=495118, st=0.0, d=0.6):
    return T('mdj_labo_splat', sid, 0.0, d, st, 0.002, 0.2)                 # vraie eclaboussure


def lbub(sid=875132, t=0.3, d=1.2, st=0.0):
    return T('mdj_labo_bubble', sid, t, d, st, 0.02, 0.35)                  # vraies bulles


def lacid(d=1.2, st=0.0):
    return T('mdj_labo_sizzle', 202094, 0.1, d, st, 0.02, 0.4)              # vrai acide qui bout


def lglass(sid=861044, st=0.0, d=0.8):
    return T('mdj_labo_glass', sid, 0.0, d, st, 0.001, 0.25)                # vrai verre brise


def lclink(sid=828849, st=0.0, d=0.5):
    return T('mdj_labo_clink', sid, 0.0, d, st, 0.002, 0.2)                 # vraie fiole qui tinte


def lrat(sid=288941, t=0.0, d=0.7, st=0.0):
    return T('mdj_labo_rat', sid, t, d, st, 0.005, 0.2)                     # vrai rat


def lbeast(sid=345734, t=0.0, d=1.2, st=0.0):
    return T('mdj_labo_creature', sid, t, d, st, 0.01, 0.35)                # vraie voix gutturale


def lsteam(sid=398077, t=0.2, d=1.2, st=0.0):
    return T('mdj_labo_steam', sid, t, d, st, 0.02, 0.4)                    # vraie vapeur


def lmetal(sid=171246, st=0.0, d=0.5):
    return T('mdj_labo_metal', sid, 0.0, d, st, 0.001, 0.2)                 # vrai metal


def lstep(i=0, st=0.0, d=0.35):
    return T('mdj_labo_wet_step', 703678, 0.1 + i * 0.6, d, st, 0.003, 0.12)  # vrai pas mouille


def lwhoosh(st=0.0, d=0.45):
    return lsteam(569451, 1.0, d, st + 3.0)                             # souffle bref (vapeur montee)


def homoncule(rng):
    m = 'homoncule'
    for k in range(3):
        write(m, f'pas{k + 1}', hp(lstep(k, 3.0, 0.2), 250), 'pas')
    write(m, 'griffes', layer((0, lwhoosh(4.0, 0.25), 0), (0.08, lsplat(515621, 3.0, 0.3), -6)), 'attaque')
    write(m, 'bond', layer((0, lbeast(108927, 0.1, 0.5, 6.0), 0), (0.05, lwhoosh(2.0, 0.4), -5)), 'attaque')
    write(m, 'choc', layer((0, lsplat(719131, 0.0, 0.5), 0), (0.0, lslime(433840, 0.0, 0.5), -4)), 'impact')
    write(m, 'cri_aigu', space(layer((0, lbeast(715405, 0.3, 1.0, 7.0), 0), (0.0, lrat(536753, 0.0, 0.9, -2.0), -5)), 'cave', -7), 'attaque')
    write(m, 'cri1', lbeast(108927, 0.2, 0.45, 5.0), 'voix')
    write(m, 'cri2', lbeast(108927, 0.7, 0.45, 6.0), 'voix')
    write(m, 'mort', space(layer((0, lbeast(715405, 0.8, 1.2, 3.0), 0), (0.7, lsplat(495118, -1.0, 0.7), -3), (0.8, lglass(560768, 3.0, 0.6), -8)), 'cave', -8), 'mort')
    write(m, 'ambiance1', space(lbeast(108927, 0.0, 1.2, 3.0), 'cave', -5), 'ambiance')
    write(m, 'ambiance2', space(lp(lbeast(715405, 1.2, 1.2, 4.0), 3500), 'cave', -5), 'ambiance')


def cuvard(rng):
    m = 'cuvard'
    for k in range(3):
        write(m, f'pas{k + 1}', layer((0, lstep(k, -6.0, 0.4), 0), (0.0, lp(lmetal(402384, -6.0, 0.5), 1500), -10)), 'pas')
    write(m, 'gronde1', space(lbeast(435149, 0.3, 1.3, -1.5), 'cave', -9), 'voix')
    write(m, 'gronde2', space(lbeast(345734, 0.1, 1.3, -1.5), 'cave', -9), 'voix')
    write(m, 'ecrase', space(layer((0, lp(lmetal(429235, -10.0, 0.6), 2000), 0), (0.0, lsplat(495117, -5.0, 0.7), -2), (0.02, lslime(495116, 0.0, 0.8, -4.0), -5)), 'cave', -8), 'impact')
    write(m, 'vomi', layer((0, T('mdj_labo_gurgle', 720820, 0.3, 1.0, -1.5, 0.01, 0.3), 0), (0.2, lsplat(495118, -3.0, 0.9), -2), (0.1, lacid(1.1, -2.0), -6)), 'attaque')
    write(m, 'flaque', lacid(1.4, 0.0), 'impact')
    write(m, 'cuve', layer((0, swell(lbub(539823, 0.5, 1.2, -3.0), 1.0), 0), (0.2, lbeast(345734, 0.3, 1.0, -1.0), -5)), 'attaque')
    write(m, 'eclat', space(layer((0, lglass(199906, -4.0, 1.5), 0), (0.0, lsplat(495117, -4.0, 0.8), -2), (0.05, lacid(1.2, -3.0), -6)), 'cave', -7), 'impact')
    write(m, 'cri1', lbeast(620083, 0.2, 0.6, -4.0), 'voix')
    write(m, 'cri2', lbeast(435149, 1.4, 0.6, -1.0), 'voix')
    write(m, 'mort', space(layer((0, lbeast(435149, 0.2, 2.0, -2.0), 0), (1.0, lglass(212698, -4.0, 1.3), -3), (1.4, lsplat(495117, -6.0, 1.0), -2), (1.5, lacid(1.4, -3.0), -8)), 'cave', -6), 'mort')
    write(m, 'ambiance1', space(lp(lbeast(345734, 0.0, 1.8, -1.5), 1400), 'cave', -5), 'ambiance')
    write(m, 'ambiance2', space(lbub(521392, 2.0, 2.0, -5.0), 'cave', -6), 'ambiance')


def alambique(rng):
    m = 'alambique'
    for k in range(3):
        write(m, f'pas{k + 1}', lmetal((171246, 362506, 429235)[k], -2.0, 0.3), 'pas')
    write(m, 'lance', layer((0, lwhoosh(3.0, 0.4), 0), (0.0, lclink(789460, 2.0, 0.4), -6)), 'attaque')
    write(m, 'brise1', layer((0, lglass(560767, 1.0, 0.6), 0), (0.02, lacid(0.8, 1.0), -7)), 'impact')
    write(m, 'brise2', layer((0, lglass(861044, 0.0, 0.7), 0), (0.02, lacid(0.8, 2.0), -7)), 'impact')
    write(m, 'vapeur', layer((0, lsteam(398077, 0.2, 1.4), 0), (0.0, lmetal(362506, 0.0, 0.3), -6)), 'attaque')
    write(m, 'distille', space(layer((0, swell(lbub(875132, 0.2, 1.3, 1.0), 1.0), 0), (0.2, swell(lsteam(569451, 0.8, 1.1, 0.0), 0.9), -8)), 'cave', -9), 'attaque')
    write(m, 'soin', space(layer((0, lbub(533147, 0.2, 1.2, 4.0), 0), (0.0, lclink(828850, 7.0, 0.8), -7), (0.25, lclink(828852, 10.0, 0.7), -10)), 'cave', -7), 'attaque')
    write(m, 'cri1', layer((0, lclink(135039, -2.0, 0.6), 0), (0.0, lmetal(734264, 0.0, 0.3), -5)), 'voix')
    write(m, 'cri2', layer((0, lclink(828849, -3.0, 0.6), 0), (0.0, lmetal(361210, 0.0, 0.3), -5)), 'voix')
    write(m, 'mort', space(layer((0, lmetal(402384, -3.0, 1.6), 0), (0.5, lglass(199906, -1.0, 1.4), -2), (0.6, lsteam(881270, 0.1, 1.6, -3.0), -5), (1.1, lmetal(171246, -5.0, 0.6), -4)), 'cave', -7), 'mort')
    write(m, 'ambiance1', space(T('mdj_labo_gurgle', 726516, 0.0, 1.4, 0.0, 0.02, 0.3), 'cave', -7), 'ambiance')
    write(m, 'ambiance2', space(lbub(844241, 0.0, 1.0, -2.0), 'cave', -7), 'ambiance')


def chimerat(rng):
    m = 'chimerat'
    for k in range(3):
        write(m, f'pas{k + 1}', hp(lstep(k + 1, 5.0, 0.15), 500), 'pas')
    write(m, 'couine1', lrat(288941, 0.0, 0.8, -3.0), 'voix')
    write(m, 'couine2', space(lrat(536753, 0.1, 0.8, -4.0), 'cave', -9), 'voix')
    write(m, 'morsure', layer((0, lbeast(620083, 0.3, 0.45, 2.0), 0), (0.1, lsplat(515621, 0.0, 0.35), -4), (0.12, lmetal(734264, 4.0, 0.2), -12)), 'attaque')
    write(m, 'dard', layer((0, lwhoosh(6.0, 0.3), 0), (0.0, lrat(445958, 0.0, 0.35, -5.0), -6)), 'attaque')
    write(m, 'pique', layer((0, lsplat(515621, 4.0, 0.3), 0), (0.02, lacid(0.5, 4.0), -7)), 'impact')
    write(m, 'charge', layer((0, lrat(536753, 0.0, 0.9, -5.0), 0), (0.0, lwhoosh(-2.0, 0.8), -4)), 'attaque')
    write(m, 'cri1', lrat(288941, 0.6, 0.45, -1.0), 'voix')
    write(m, 'cri2', lrat(288941, 0.3, 0.45, -5.0), 'voix')
    write(m, 'mort', space(layer((0, lrat(288941, 0.0, 1.3, -7.0), 0), (0.7, lsplat(134710, -3.0, 0.6), -5)), 'cave', -6), 'mort')
    write(m, 'ambiance1', space(lrat(536753, 0.0, 1.0, -2.0), 'cave', -5), 'ambiance')
    write(m, 'ambiance2', space(lp(lbeast(620083, 0.1, 1.2, 1.0), 3000), 'cave', -5), 'ambiance')


def gelatide(rng):
    m = 'gelatide'
    for k in range(3):
        write(m, f'pas{k + 1}', lslime((442772, 433840, 495116)[k], 0.0, 0.4, -2.0), 'pas')
    write(m, 'bond', layer((0, lslime(811858, 0.2, 0.7, -2.0), 0), (0.0, lwhoosh(-3.0, 0.5), -7)), 'attaque')
    write(m, 'choc', space(layer((0, lsplat(495117, -4.0, 0.9), 0), (0.0, lslime(811858, 0.0, 0.9, -5.0), -3)), 'cave', -9), 'impact')
    write(m, 'crache', layer((0, lsplat(515621, -2.0, 0.5), 0), (0.0, lbub(533147, 1.0, 0.5, -3.0), -5)), 'attaque')
    write(m, 'colle1', lsplat(495118, 0.0, 0.6), 'impact')
    write(m, 'colle2', lsplat(719131, -1.0, 0.6), 'impact')
    write(m, 'divise', space(layer((0, lslime(495116, 0.0, 1.1, -4.0), 0), (0.3, T('mdj_labo_splat', 683100, 0.0, 0.9, -2.0, 0.005, 0.3), -2), (0.8, lsplat(495117, -2.0, 0.7), -3)), 'cave', -9), 'attaque')
    write(m, 'cri1', lslime(442772, 0.0, 0.45, 3.0), 'voix')
    write(m, 'cri2', lslime(433840, 0.2, 0.45, 2.0), 'voix')
    write(m, 'mort', space(layer((0, lslime(495116, 0.0, 1.2, -6.0), 0), (0.5, lsplat(495117, -7.0, 1.2), -1), (0.9, lacid(1.4, -4.0), -9)), 'cave', -7), 'mort')
    write(m, 'ambiance1', space(T('mdj_labo_gurgle', 720820, 1.2, 1.4, -3.0, 0.02, 0.3), 'cave', -6), 'ambiance')
    write(m, 'ambiance2', space(lbub(521392, 4.0, 1.6, -4.0), 'cave', -6), 'ambiance')


# ------------------------------------------------------------------------------------------------ Forteresse Infernale

def diablotin(rng):
    m = 'diablotin'
    for k in range(3):
        write(m, f'pas{k + 1}', hp(lstep(k, 6.0, 0.15), 600), 'pas')
    write(m, 'rire1', space(dj.emp_laugh(1.5, 1.0), 'cave', -8), 'voix')
    write(m, 'rire2', space(dj.emp_laugh(1.0, 0.8), 'cave', -8), 'voix')
    write(m, 'estoc', layer((0, lwhoosh(3.0, 0.3), 0), (0.08, lmetal(734264, 3.0, 0.25), -7)), 'attaque')
    write(m, 'boule', layer((0, dj.flame(), 0), (0.0, lwhoosh(-1.0, 0.45), -4)), 'attaque')
    write(m, 'eclat', space(layer((0, dj.flame(), 0), (0.0, dj.taiko(0, 0.0, 0.7), -4)), 'cave', -9), 'impact')
    write(m, 'bond', layer((0, lwhoosh(0.0, 0.45), 0), (0.0, lbeast(108927, 0.2, 0.4, 7.0), -5)), 'attaque')
    write(m, 'cri1', lbeast(108927, 0.7, 0.45, 7.0), 'voix')
    write(m, 'cri2', lbeast(108927, 0.2, 0.45, 8.0), 'voix')
    write(m, 'mort', space(layer((0, lbeast(715405, 0.3, 1.0, 8.0), 0), (0.6, dj.flame(), -3)), 'cave', -7), 'mort')
    write(m, 'ambiance1', space(lbeast(108927, 0.0, 1.2, 6.0), 'cave', -5), 'ambiance')
    write(m, 'ambiance2', space(dj.emp_laugh(2.0, 0.8), 'cave', -5), 'ambiance')


def geolier(rng):
    m = 'geolier'
    for k in range(3):
        write(m, f'pas{k + 1}', layer((0, lstep(k, -6.0, 0.4), 0), (0.0, lp(lmetal(402384, -4.0, 0.5), 2500), -7)), 'pas')
    write(m, 'gronde1', space(lbeast(435149, 0.3, 1.2, -1.5), 'cave', -9), 'voix')
    write(m, 'gronde2', space(lbeast(345734, 0.1, 1.2, -1.5), 'cave', -9), 'voix')
    write(m, 'boulet', space(layer((0, lp(lmetal(429235, -10.0, 0.6), 2500), 0), (0.0, dj.taiko(0, -4.0, 1.0), -3), (0.02, dj.chain(-4.0, 0.7), -6)), 'cave', -8), 'impact')
    write(m, 'chaine', layer((0, dj.chain(0.0, 0.8), 0), (0.0, lwhoosh(-2.0, 0.6), -5)), 'attaque')
    write(m, 'accroche', layer((0, lmetal(734264, -3.0, 0.3), 0), (0.02, dj.chain(2.0, 0.5), -5)), 'impact')
    write(m, 'cage', space(layer((0, lmetal(402384, -5.0, 1.0), 0), (0.0, dj.flame(), -4), (0.05, dj.chain(-3.0, 0.9), -5)), 'cave', -7), 'impact')
    write(m, 'cri1', lbeast(620083, 0.2, 0.6, -4.0), 'voix')
    write(m, 'cri2', lbeast(435149, 1.4, 0.6, -1.0), 'voix')
    write(m, 'mort', space(layer((0, lbeast(435149, 0.2, 2.0, -2.0), 0), (1.0, dj.chain(-5.0, 1.2), -3), (1.3, dj.taiko(0, -6.0, 1.0), -3), (1.4, lmetal(402384, -6.0, 1.0), -6)), 'cave', -6), 'mort')
    write(m, 'ambiance1', space(dj.chain(3.0, 1.4), 'cave', -7), 'ambiance')
    write(m, 'ambiance2', space(lp(lbeast(345734, 0.0, 1.6, -1.5), 1600), 'cave', -5), 'ambiance')


def balistar(rng):
    m = 'balistar'
    for k in range(3):
        write(m, f'pas{k + 1}', lmetal((171246, 362506, 429235)[k], -4.0, 0.3), 'pas')
    write(m, 'treuil', layer((0, dj.creak(0.9, 0.0), 0), (0.3, dj.chain(5.0, 0.5), -9)), 'attaque')
    write(m, 'tire', space(layer((0, dj.whip(-5.0, 0.4), 0), (0.0, lmetal(429235, -3.0, 0.4), -5), (0.03, lwhoosh(1.0, 0.45), -4)), 'cave', -10), 'attaque')
    write(m, 'impact', space(layer((0, dj.taiko(0, 1.0, 0.6), 0), (0.0, dj.flame(), -3)), 'cave', -9), 'impact')
    write(m, 'ruade', layer((0, lmetal(402384, -2.0, 0.6), 0), (0.0, dj.creak(0.6, -3.0), -4)), 'attaque')
    write(m, 'cri1', dj.creak(0.5, 3.0), 'voix')
    write(m, 'cri2', layer((0, dj.creak(0.5, -2.0), 0), (0.0, lmetal(734264, -4.0, 0.3), -6)), 'voix')
    write(m, 'mort', space(layer((0, dj.creak(1.4, -4.0), 0), (0.6, lmetal(402384, -5.0, 1.4), -2), (1.0, dj.taiko(0, -4.0, 0.9), -5), (1.1, dj.chain(-3.0, 0.8), -7)), 'cave', -7), 'mort')
    write(m, 'ambiance1', space(dj.creak(1.4, -1.0), 'cave', -7), 'ambiance')
    write(m, 'ambiance2', space(lp(lbeast(345734, 0.3, 1.4, 0.0), 1800), 'cave', -6), 'ambiance')


def cendrier(rng):
    m = 'cendrier'
    for k in range(3):
        write(m, f'pas{k + 1}', jpaper(181774, 0.3 + k * 1.1, 0.35, -3.0), 'pas')
    write(m, 'incante1', space(dj.om(1.2, -1.0, 1.0), 'cave', -6), 'voix')
    write(m, 'incante2', space(dj.om(1.2, 1.0, 1.0), 'cave', -6), 'voix')
    write(m, 'souffle', layer((0, lsteam(398077, 0.2, 1.3, -4.0), 0), (0.0, dj.flame(), -3)), 'attaque')
    write(m, 'pluie', space(layer((0, lwhoosh(-3.0, 0.9), 0), (0.2, dj.flame(), -3)), 'cave', -9), 'attaque')
    write(m, 'eclat', layer((0, dj.flame(), 0), (0.0, dj.taiko(0, 2.0, 0.5), -6))[:28000], 'impact')
    write(m, 'embrase', space(layer((0, dj.flame(), 0), (0.0, dj.taiko(0, -3.0, 1.0), -3), (0.0, lwhoosh(-4.0, 0.9), -3)), 'cave', -8), 'impact')
    write(m, 'cri1', hp(lsteam(881270, 0.1, 0.5, 2.0), 500), 'voix')
    write(m, 'cri2', hp(lsteam(398077, 0.3, 0.5, 4.0), 500), 'voix')
    write(m, 'mort', space(layer((0, lsteam(881270, 0.1, 1.6, -3.0), 0), (0.3, dj.om(1.6, -1.5, 1.0), -4), (0.8, dj.flame(), -3)), 'cave', -7), 'mort')
    write(m, 'ambiance1', space(lp(dj.flame(), 3000), 'cave', -5), 'ambiance')
    write(m, 'ambiance2', space(lp(dj.om(1.8, -1.0, 0.6), 2000), 'cave', -5), 'ambiance')


def taurebrase(rng):
    m = 'taurebrase'
    for k in range(3):
        write(m, f'pas{k + 1}', layer((0, dj.taiko(0, -3.0 + k, 0.35), 0), (0.0, lstep(k, -7.0, 0.4), -5)), 'pas')
    write(m, 'souffle1', layer((0, lsteam(398077, 0.2, 0.6, -5.0), 0), (0.0, lbeast(435149, 0.3, 0.6, -1.5), -6)), 'voix')
    write(m, 'souffle2', layer((0, lsteam(881270, 0.1, 0.6, -4.0), 0), (0.0, lbeast(345734, 0.1, 0.6, -1.5), -6)), 'voix')
    write(m, 'cornes', layer((0, lwhoosh(-3.0, 0.45), 0), (0.08, dj.taiko(0, -2.0, 0.7), -3), (0.08, lsplat(495117, -5.0, 0.5), -7)), 'attaque')
    write(m, 'charge', space(layer((0, lbeast(435149, 0.2, 1.4, -1.5), 0), (0.0, dj.flame(), -4), (0.2, dj.taiko(0, -3.0, 0.5), -5), (0.45, dj.taiko(0, -2.0, 0.5), -5), (0.7, dj.taiko(0, -3.0, 0.5), -5)), 'cave', -8), 'attaque')
    write(m, 'pietine', space(layer((0, dj.taiko(0, -6.0, 1.4), 0), (0.0, dj.flame(), -3), (0.05, dj.stone_crack(0, -3.0, 0.9), -4)), 'cave', -7), 'impact')
    write(m, 'cri1', lbeast(620083, 0.2, 0.7, -1.5), 'voix')
    write(m, 'cri2', lbeast(345734, 0.3, 0.7, -1.5), 'voix')
    write(m, 'mort', space(layer((0, lbeast(435149, 0.2, 2.2, -1.5), 0), (1.2, dj.taiko(0, -6.0, 1.3), -2), (1.3, dj.flame(), -6)), 'cave', -6), 'mort')
    write(m, 'ambiance1', space(lp(lbeast(345734, 0.0, 1.7, -1.5), 1500), 'cave', -5), 'ambiance')
    write(m, 'ambiance2', space(lsteam(398077, 0.2, 1.2, -6.0), 'cave', -6), 'ambiance')



# ------------------------------------------------------------------------------------------------ Temple Englouti

def murenoir(rng):
    m = 'murenoir'
    for k in range(3):
        write(m, f'pas{k + 1}', layer((0, lslime(442772, 0.0, 0.3, -2.0 + k), 0), (0.0, wetstep(k, -3.0), -5)), 'pas')
    write(m, 'siffle1', space(lsteam(881270, 0.1, 0.8, -1.0), 'cave', -8), 'voix')
    write(m, 'siffle2', space(lsteam(398077, 0.3, 0.7, 1.0), 'cave', -8), 'voix')
    write(m, 'morsure', layer((0, lbeast(108927, 0.2, 0.35, -1.0), -4), (0.02, snap(0, -3.0), 0), (0.03, splash(3, 0.4, 2.0), -7)), 'attaque')
    write(m, 'ruee', layer((0, splash(0, 1.0, -1.0), 0), (0.0, lwhoosh(-3.0, 0.5), -5), (0.05, lbeast(108927, 0.7, 0.5, -1.0), -6)), 'attaque')
    write(m, 'decharge', space(layer((0, dj.flame(), -8), (0.0, lacid(1.1, 7.0), 0), (0.0, dj.taiko(0, -3.0, 0.9), -3)), 'cave', -8), 'impact')
    write(m, 'cri1', lbeast(108927, 0.2, 0.5, -1.5), 'voix')
    write(m, 'cri2', lbeast(620083, 0.2, 0.45, 1.5), 'voix')
    write(m, 'mort', space(layer((0, lbeast(108927, 0.7, 1.2, -1.5), 0), (0.5, jflop(), -2), (1.1, splash(1, 0.9, -2.0), -5)), 'cave', -7), 'mort')
    write(m, 'ambiance1', space(gurgle(0, 1.3, -1.0), 'cave', -6), 'ambiance')
    write(m, 'ambiance2', space(bubbling(0, 1.0, -1.0), 'cave', -6), 'ambiance')


def tritonide(rng):
    m = 'tritonide'
    for k in range(3):
        write(m, f'pas{k + 1}', wetstep(k, -2.0), 'pas')
    write(m, 'gronde1', space(layer((0, lbeast(345734, 0.1, 0.9, 1.0), 0), (0.0, gurgle(1, 0.9, 0.0), -6)), 'cave', -9), 'voix')
    write(m, 'gronde2', space(layer((0, lbeast(435149, 0.3, 0.9, 1.0), 0), (0.0, gurgle(2, 0.9, 0.0), -6)), 'cave', -9), 'voix')
    write(m, 'estoc', layer((0, lwhoosh(2.0, 0.35), 0), (0.08, lmetal(734264, 1.0, 0.3), -7)), 'attaque')
    write(m, 'harpon', layer((0, splash(3, 0.6, 1.0), 0), (0.0, lwhoosh(0.0, 0.5), -3)), 'attaque')
    write(m, 'maree', space(layer((0, surf(6.4, 1.6, -1.0), 0), (0.0, splash(0, 1.1, -3.0), -3), (0.0, dj.taiko(0, -4.0, 1.0), -5)), 'cave', -8), 'impact')
    write(m, 'eclat', space(splash(4, 0.8, 0.0), 'cave', -9), 'impact')
    write(m, 'cri1', lbeast(345734, 0.3, 0.6, 1.5), 'voix')
    write(m, 'cri2', lbeast(620083, 0.2, 0.55, -1.0), 'voix')
    write(m, 'mort', space(layer((0, lbeast(435149, 0.2, 1.8, 0.5), 0), (0.3, gurgle(3, 1.2, -2.0), -5), (1.1, splash(1, 0.9, -3.0), -4), (1.15, lmetal(402384, -2.0, 0.8), -8)), 'cave', -7), 'mort')
    write(m, 'ambiance1', space(gurgle(1, 1.4, -2.0), 'cave', -6), 'ambiance')
    write(m, 'ambiance2', space(lp(lbeast(345734, 0.0, 1.5, 0.0), 1800), 'cave', -5), 'ambiance')


def medusel(rng):
    m = 'medusel'
    write(m, 'pas', drip(0, 0.4, 0.0), 'pas')
    write(m, 'chant1', space(dj.om(1.3, 1.5, 1.0), 'cave', -5), 'voix')
    write(m, 'chant2', space(dj.om(1.3, 0.5, 1.0), 'cave', -5), 'voix')
    write(m, 'fouet', layer((0, dj.whip(-2.0, 0.4), 0), (0.05, lslime(442772, 0.0, 0.3, 3.0), -5)), 'attaque')
    write(m, 'bulles', layer((0, bubbling(1, 1.0, 2.0), 0), (0.0, lwhoosh(3.0, 0.4), -8)), 'attaque')
    write(m, 'eclat', pop(0, 0.0), 'impact')
    write(m, 'foudre', space(layer((0, dj.stone_crack(0, 4.0, 0.7), 0), (0.0, lacid(1.0, 9.0), -3), (0.0, dj.taiko(0, -5.0, 1.3), -2)), 'cave', -7), 'impact')
    write(m, 'cri1', layer((0, lslime(442772, 0.0, 0.45, 4.0), 0), (0.0, dj.om(0.6, 3.0, 0.5), -6)), 'voix')
    write(m, 'cri2', layer((0, lsplat(495118, 3.0, 0.4), 0), (0.0, dj.om(0.6, 4.0, 0.5), -6)), 'voix')
    write(m, 'mort', space(layer((0, dj.om(1.8, -1.5, 1.0), 0), (0.4, lslime(442772, 0.0, 0.9, -5.0), -3), (1.1, lsplat(495118, -4.0, 1.0), -3), (1.2, bubbling(2, 0.9, -2.0), -7)), 'cave', -7), 'mort')
    write(m, 'ambiance1', space(bubbling(0, 1.4, 1.0), 'cave', -5), 'ambiance')
    write(m, 'ambiance2', space(lp(dj.om(1.8, 1.0, 0.6), 2500), 'cave', -5), 'ambiance')


def nautilame(rng):
    m = 'nautilame'
    for k in range(3):
        write(m, f'pas{k + 1}', layer((0, crab_legs(k, -4.0), 0), (0.0, wetstep(k, -5.0), -8)), 'pas')
    write(m, 'claque1', layer((0, snap(0, -4.0), 0), (0.12, snap(1, -5.0), -4)), 'voix')
    write(m, 'claque2', layer((0, snap(1, -3.0), 0), (0.1, shell_crack(0, 0.35, -2.0), -8)), 'voix')
    write(m, 'lames', layer((0, lwhoosh(1.0, 0.3), 0), (0.05, lmetal(734264, 4.0, 0.3), -5)), 'attaque')
    write(m, 'roulade', space(layer((0, barrel_smash(0.9, -2.0), -6), (0.0, dj.taiko(0, -3.0, 0.5), -2), (0.2, dj.taiko(0, -2.0, 0.5), -3), (0.4, dj.taiko(0, -3.0, 0.5), -3), (0.0, lmetal(429235, -7.0, 0.9), -6)), 'cave', -8), 'attaque')
    write(m, 'encre', layer((0, splash(2, 1.0, -4.0), 0), (0.0, lsteam(398077, 0.2, 0.9, -5.0), -5), (0.1, bubbling(1, 0.8, -3.0), -6)), 'attaque')
    write(m, 'cri1', shell_crack(1, 0.5, -3.0), 'voix')
    write(m, 'cri2', layer((0, snap(0, -6.0), 0), (0.0, lbeast(620083, 0.2, 0.45, -2.0), -6)), 'voix')
    write(m, 'mort', space(layer((0, shell_crack(0, 0.8, -5.0), 0), (0.5, barrel_smash(1.0, -3.0), -3), (1.1, shell_crack(1, 0.8, -6.0), -3), (1.2, splash(1, 0.9, -2.0), -7)), 'cave', -7), 'mort')
    write(m, 'ambiance1', space(lp(dj.om(1.8, -1.5, 0.6), 1500), 'cave', -4), 'ambiance')
    write(m, 'ambiance2', space(layer((0, crab_legs(1, -6.0), 0), (0.4, crab_legs(2, -7.0), -3), (0.7, drip(1, 0.6, -2.0), -4)), 'cave', -6), 'ambiance')


def abyssin(rng):
    m = 'abyssin'
    for k in range(3):
        write(m, f'pas{k + 1}', layer((0, dj.taiko(0, -5.0 + k, 0.4), 0), (0.0, wetstep(k, -7.0), -4)), 'pas')
    write(m, 'gronde1', space(layer((0, lbeast(435149, 0.3, 1.4, -1.5), 0), (0.0, gurgle(1, 1.2, -4.0), -7)), 'cave', -8), 'voix')
    write(m, 'gronde2', space(layer((0, lbeast(345734, 0.1, 1.4, -1.5), 0), (0.0, gurgle(2, 1.2, -4.0), -7)), 'cave', -8), 'voix')
    write(m, 'gueule', space(layer((0, dj.taiko(0, -4.0, 1.0), 0), (0.0, snap(0, -9.0), -2), (0.02, splash(0, 0.9, -3.0), -5)), 'cave', -8), 'impact')
    write(m, 'leurre', space(layer((0, dj.om(1.0, 2.0, 1.0), -3), (0.0, dj.flame(), -5), (0.0, lmetal(734264, 6.0, 0.6), -4)), 'cave', -6), 'impact')
    write(m, 'aspire', space(layer((0, surf(6.4, 2.0, -5.0), 0), (0.0, lsteam(398077, 0.2, 1.8, -8.0), -4), (0.2, gurgle(3, 1.6, -5.0), -5)), 'cave', -9), 'attaque')
    write(m, 'recrache', space(layer((0, splash(0, 1.2, -4.0), 0), (0.0, lbeast(435149, 0.2, 1.2, -1.5), -4), (0.0, dj.taiko(0, -6.0, 1.2), -3)), 'cave', -8), 'impact')
    write(m, 'cri1', lbeast(620083, 0.2, 0.7, -1.5), 'voix')
    write(m, 'cri2', lbeast(345734, 0.3, 0.7, -1.5), 'voix')
    write(m, 'mort', space(layer((0, lbeast(435149, 0.2, 2.4, -1.5), 0), (0.8, gurgle(0, 1.6, -5.0), -5), (1.4, dj.taiko(0, -7.0, 1.4), -2), (1.45, splash(1, 1.1, -4.0), -5)), 'cave', -6), 'mort')
    write(m, 'ambiance1', space(lp(lbeast(345734, 0.0, 1.8, -1.5), 1200), 'cave', -4), 'ambiance')
    write(m, 'ambiance2', space(lp(gurgle(1, 1.8, -6.0), 2000), 'cave', -5), 'ambiance')


def bk(grp, sid, t=0.0, d=0.6, st=0.0):
    return T('mdj_biblio_' + grp, sid, t, d, st, 0.003, 0.15)                # prises de la Bibliotheque Arcanique


def flip(i=0, st=0.0, d=0.35):
    return bk('pageflip', (397549, 215743, 484968, 119128)[i % 4], 0.0, d, st)


def slam(st=0.0, d=0.45, i=0):
    return bk('bookclose', (319809, 732669, 573198)[i], 0.0, d, st)


def murmure(i, st=0.0, d=0.8):
    return bk('whisper', (832742, 832743, 832744)[i], 0.0, d, st)


def commun_biblio(m, grave):
    write(m, 'ambiance1', space(bk('paper', 390863, 0.5, 1.6, grave), 'cave', -7), 'ambiance')
    write(m, 'ambiance2', space(layer((0, flip(3, grave - 2.0, 0.6), 0), (0.5, flip(1, grave, 0.4), -4)), 'cave', -6), 'ambiance')


def grimoirin(rng):
    m = 'grimoirin'
    for k in range(3):
        write(m, f'pas{k + 1}', flip(k, 1.0 - k, 0.25), 'pas')
    write(m, 'voix1', space(layer((0, murmure(0, -2.0), 0), (0.0, flip(1, -3.0), -8)), 'cave', -7), 'voix')
    write(m, 'voix2', space(murmure(1, -3.0), 'cave', -7), 'voix')
    write(m, 'claque', layer((0, slam(-2.0, 0.5, 0), 0), (0.0, bk('wood', 381609, 0.0, 0.5, 2.0), -7)), 'attaque')
    write(m, 'pages', layer((0, bk('pages', 484912, 0.0, 1.0, 1.0), 0), (0.0, bk('whoosh', 877978, 0.0, 0.8, 2.0), -6)), 'attaque')
    write(m, 'sort', space(layer((0, bk('magic', 442774, 0.0, 1.4, -2.0), 0), (0.0, murmure(2, -5.0), -5)), 'cave', -7), 'impact')
    write(m, 'eclat', layer((0, flip(2, 3.0, 0.3), 0), (0.0, bk('chime', 880771, 0.0, 0.5, 4.0), -9)), 'impact')
    write(m, 'cri1', layer((0, bk('tear', 366909, 0.2, 0.5, 2.0), 0), (0.0, murmure(0, 4.0, 0.4), -4)), 'voix')
    write(m, 'cri2', layer((0, slam(3.0, 0.3, 1), -3), (0.0, murmure(1, 5.0, 0.4), 0)), 'voix')
    write(m, 'mort', space(layer((0, bk('tear', 620181, 0.3, 1.2, -2.0), 0), (0.4, bk('pages', 630003, 0.0, 1.2, -1.0), -3), (1.2, bk('bookdrop', 836521, 0.0, 0.8, -2.0), -2)), 'cave', -7), 'mort')
    commun_biblio(m, 0.0)


def encrelin(rng):
    m = 'encrelin'
    for k in range(3):
        write(m, f'pas{k + 1}', bk('splat', (495117, 515621, 719131)[k], 0.0, 0.3, -3.0), 'pas')
    write(m, 'voix1', space(layer((0, bk('gurgle', 720820, 0.2, 1.0, -2.0), 0), (0.0, murmure(0, -7.0), -8)), 'cave', -8), 'voix')
    write(m, 'voix2', space(bk('gurgle', 726516, 0.1, 1.0, -4.0), 'cave', -8), 'voix')
    write(m, 'gifle', layer((0, bk('whoosh', 886840, 0.0, 0.5, -3.0), -3), (0.08, bk('splat', 495118, 0.0, 0.6, -2.0), 0)), 'attaque')
    write(m, 'crachat', layer((0, bk('gurgle', 720820, 0.8, 0.5, 3.0), -3), (0.15, bk('splat', 515621, 0.0, 0.4, 2.0), 0)), 'attaque')
    write(m, 'deferlante', space(layer((0, bk('gurgle', 720820, 0.0, 1.5, -8.0), 0), (0.0, bk('splat', 495118, 0.0, 0.7, -6.0), -2), (0.1, bk('gurgle', 726516, 0.0, 1.2, -5.0), -5)), 'cave', -8), 'impact')
    write(m, 'eclat', layer((0, bk('splat', 719131, 0.0, 0.55, -4.0), 0), (0.05, bk('splat', 683100, 0.0, 0.9, -3.0), -8)), 'impact')
    write(m, 'cri1', layer((0, bk('splat', 495117, 0.0, 0.4, 3.0), 0), (0.0, bk('gurgle', 720820, 1.2, 0.5, 4.0), -4)), 'voix')
    write(m, 'cri2', bk('splat', 683100, 0.0, 0.6, 1.0), 'voix')
    write(m, 'mort', space(layer((0, bk('gurgle', 726516, 0.0, 1.5, -6.0), 0), (0.5, bk('splat', 495118, 0.0, 0.9, -7.0), -2), (1.1, bk('splat', 683100, 0.0, 1.0, -6.0), -6)), 'cave', -7), 'mort')
    write(m, 'ambiance1', space(bk('gurgle', 720820, 0.0, 1.6, -5.0), 'cave', -6), 'ambiance')
    write(m, 'ambiance2', space(bk('splat', 683100, 0.0, 1.2, -5.0), 'cave', -6), 'ambiance')


def relieur(rng):
    m = 'relieur'
    for k in range(3):
        write(m, f'pas{k + 1}', layer((0, bk('wood', (693581, 743678, 693582)[k], 0.0, 0.5, -5.0), 0), (0.0, flip(k, -6.0, 0.3), -9)), 'pas')
    write(m, 'voix1', space(layer((0, bk('creak', 506665, 0.0, 1.0, -7.0), 0), (0.0, murmure(2, -9.0, 1.2), -5)), 'cave', -8), 'voix')
    write(m, 'voix2', space(layer((0, bk('creak', 778462, 0.0, 1.1, -9.0), 0), (0.0, murmure(0, -10.0, 1.0), -6)), 'cave', -8), 'voix')
    write(m, 'ecrasement', space(layer((0, dj.taiko(0, -5.0, 1.2), 0), (0.0, bk('wood', 529396, 0.0, 1.0, -4.0), -1), (0.03, slam(-9.0, 0.8, 0), -3), (0.1, bk('bookdrop', 178611, 0.0, 1.0, -3.0), -6)), 'cave', -8), 'impact')
    write(m, 'lancer', layer((0, bk('whoosh', 877978, 0.0, 0.9, -4.0), 0), (0.0, bk('pages', 630003, 0.3, 0.7, -2.0), -7)), 'attaque')
    write(m, 'rayonnage', space(layer((0, bk('bookdrop', 178611, 0.0, 1.3, -4.0), 0), (0.0, bk('creak', 647646, 0.0, 1.1, -8.0), -4), (0.25, slam(-6.0, 0.6, 1), -3), (0.6, bk('wood', 693581, 0.0, 0.8, -7.0), -3), (0.95, slam(-7.0, 0.6, 0), -4)), 'cave', -8), 'impact')
    write(m, 'eclat', layer((0, bk('bookdrop', 351374, 0.0, 0.8, -2.0), 0), (0.0, bk('pages', 484912, 0.3, 0.8, 0.0), -5)), 'impact')
    write(m, 'cri1', space(bk('creak', 506665, 0.0, 0.6, -3.0), 'cave', -9), 'voix')
    write(m, 'cri2', layer((0, slam(-8.0, 0.5, 2), 0), (0.0, bk('creak', 778462, 0.0, 0.5, -5.0), -4)), 'voix')
    write(m, 'mort', space(layer((0, bk('creak', 647646, 0.0, 1.2, -10.0), 0), (0.7, bk('bookdrop', 178611, 0.0, 1.3, -6.0), -1), (1.3, bk('bookdrop', 836521, 0.0, 1.0, -6.0), -2), (1.4, dj.taiko(0, -7.0, 1.4), -3), (1.7, bk('pages', 630003, 0.0, 1.0, -4.0), -8)), 'cave', -6), 'mort')
    commun_biblio(m, -6.0)


def plumacier(rng):
    m = 'plumacier'
    for k in range(3):
        write(m, f'pas{k + 1}', bk('quill', 856167, 0.3 + 1.7 * k, 0.22, 2.0), 'pas')
    write(m, 'voix1', space(layer((0, bk('quill', 856167, 1.0, 0.8, 4.0), 0), (0.0, murmure(1, 6.0, 0.6), -5)), 'cave', -8), 'voix')
    write(m, 'voix2', space(murmure(2, 7.0, 0.6), 'cave', -8), 'voix')
    write(m, 'estoc', layer((0, bk('whoosh', 683101, 0.0, 0.4, 5.0), 0), (0.12, bk('metalring' if False else 'bell', 515643, 0.0, 0.35, 3.0), -8)), 'attaque')
    write(m, 'rature', layer((0, bk('quill', 856167, 2.0, 1.0, -3.0), 0), (0.0, bk('whoosh', 886840, 0.0, 0.9, 2.0), -3)), 'attaque')
    write(m, 'calligraphie', space(layer((0, bk('whoosh', 877978, 0.0, 1.0, 4.0), 0), (0.0, bk('pages', 484912, 0.0, 0.9, 5.0), -5), (0.05, bk('shimmer', 877981, 0.0, 1.0, 2.0), -9)), 'cave', -9), 'attaque')
    write(m, 'eclat', bk('wood', 536736, 0.0, 0.3, 7.0), 'impact')
    write(m, 'cri1', layer((0, bk('quill', 856167, 3.0, 0.45, 8.0), 0), (0.0, flip(2, 6.0, 0.3), -5)), 'voix')
    write(m, 'cri2', bk('tear', 366909, 0.5, 0.45, 6.0), 'voix')
    write(m, 'mort', space(layer((0, bk('tear', 464113, 0.3, 0.9, 3.0), 0), (0.5, bk('quill', 856167, 4.0, 0.9, -6.0), -3), (1.15, bk('bell', 452379, 0.0, 0.9, -3.0), -9), (1.2, flip(3, 1.0, 0.5), -2)), 'cave', -7), 'mort')
    commun_biblio(m, 4.0)


def astrolabe(rng):
    m = 'astrolabe'
    write(m, 'pas', bk('gears', 275802, 0.2, 0.3, -3.0), 'pas')
    write(m, 'voix1', space(layer((0, bk('gears', 275802, 0.5, 1.0, -7.0), 0), (0.0, bk('chime', 161316, 0.0, 1.2, -5.0), -5)), 'cave', -7), 'voix')
    write(m, 'voix2', space(bk('bell', 553214, 0.0, 1.3, -7.0), 'cave', -7), 'voix')
    write(m, 'orbite', space(layer((0, bk('whoosh', 877978, 0.0, 1.0, -2.0), 0), (0.25, bk('whoosh', 886840, 0.0, 0.9, -4.0), -2), (0.0, bk('bell', 452379, 0.0, 1.0, -8.0), -6)), 'cave', -8), 'impact')
    write(m, 'comete', layer((0, bk('shimmer', 877981, 0.0, 1.1, 0.0), 0), (0.0, bk('magic', 876167, 0.0, 0.9, 0.0), -3)), 'attaque')
    write(m, 'alignement', space(layer((0, dj.taiko(0, -5.0, 1.0), -3), (0.0, bk('chime', 880771, 0.0, 1.2, -3.0), 0), (0.0, bk('wood', 381609, 0.0, 0.8, -6.0), -6)), 'cave', -7), 'impact')
    write(m, 'eclat', bk('chime', 879801, 0.0, 0.8, 5.0), 'impact')
    write(m, 'cri1', layer((0, bk('bell', 452379, 0.0, 0.7, -2.0), 0), (0.0, bk('gears', 275802, 1.5, 0.4, 4.0), -5)), 'voix')
    write(m, 'cri2', bk('bell', 553214, 0.0, 0.7, -3.0), 'voix')
    write(m, 'mort', space(layer((0, bk('chime', 879801, 0.0, 1.8, -7.0), 0), (0.3, bk('gears', 275802, 2.0, 1.2, -9.0), -3), (1.35, bk('bookdrop', 351374, 0.0, 0.8, -1.0), -5), (1.4, bk('bell', 553214, 0.0, 1.4, -10.0), -5)), 'cave', -6), 'mort')
    write(m, 'ambiance1', space(bk('gears', 275802, 0.0, 1.8, -5.0), 'cave', -6), 'ambiance')
    write(m, 'ambiance2', space(bk('shimmer', 844398, 0.0, 1.8, -4.0), 'cave', -5), 'ambiance')


def ck(grp, sid, t=0.0, d=0.6, st=0.0):
    return T('mdj_colisee_' + grp, sid, t, d, st, 0.003, 0.12)                # prises du Colisee


def two(a, b, at=0.0, gain=-5):
    return layer((0, a, 0), (at, b, gain))


def voix_colisee(m, a, b, mort, amb1, amb2):
    write(m, 'voix1', space(a, 'cave', -9), 'voix')
    write(m, 'voix2', space(b, 'cave', -9), 'voix')
    write(m, 'mort', space(mort, 'cave', -8), 'mort')
    write(m, 'ambiance1', space(amb1, 'cave', -6), 'ambiance')
    write(m, 'ambiance2', space(amb2, 'cave', -6), 'ambiance')


def sk(grp, sid, t=0.0, d=0.6, st=0.0):
    return T('mdj_sanctuaire_' + grp, sid, t, d, st, 0.003, 0.12)             # prises du Sanctuaire


def sanct_commun(m, pas, voix, cri, mort, amb):
    for k, x in enumerate(pas):
        write(m, f'pas{k + 1}', x, 'pas')
    for k, x in enumerate(voix):
        write(m, f'voix{k + 1}', space(x, 'cave', -8), 'voix')
    for k, x in enumerate(cri):
        write(m, f'cri{k + 1}', x, 'voix')
    write(m, 'mort', space(mort, 'cave', -8), 'mort')
    for k, x in enumerate(amb):
        write(m, f'ambiance{k + 1}', space(x, 'cave', -6), 'ambiance')


def givrelame(rng):
    m = 'givrelame'
    write(m, 'taille', two(sk('whoosh', 886840, 0.0, 0.5, -2.0), sk('sword', 625658, 0.0, 0.6, -2.0), 0.08), 'attaque')
    write(m, 'percee', two(sk('armor', 616492, 0.0, 1.0, -3.0), sk('whoosh', 877978, 0.0, 1.0, -4.0), 0.0, -3), 'attaque')
    write(m, 'crocs', space(layer((0, sk('ice_break', 719973, 0.0, 1.2, -3.0), 0), (0.0, dj.taiko(0, -5.0, 1.0), -4), (0.15, sk('ice_crack', 624169, 0.0, 1.0, -2.0), -4)), 'cave', -8), 'impact')
    write(m, 'eclat', sk('ice_break', 764657, 0.0, 0.7, 0.0), 'impact')
    sanct_commun(m, [two(sk('ice_step', s, 0.0, 0.35, -3.0), sk('armor', 616492, 0.1 + 0.4 * k, 0.3, -1.0), 0.02, -6) for k, s in enumerate((263905, 263918, 263919))],
                 [sk('grunt', 670857, 0.0, 0.8, -4.0), sk('grunt', 670857, 0.1, 0.7, -6.0)],
                 [sk('grunt', 670857, 0.0, 0.5, -2.0), two(sk('ice_break', 422633, 0.0, 0.4, 2.0), sk('grunt', 670857, 0.0, 0.5, -5.0), 0.0, -2)],
                 layer((0, sk('grunt', 670857, 0.0, 1.0, -7.0), 0), (0.5, sk('ice_break', 668786, 0.0, 1.4, -4.0), -2), (0.9, sk('armor', 616492, 0.0, 1.0, -5.0), -4)),
                 [sk('ice_crack', 262635, 0.0, 1.5, -3.0), sk('ice_crack', 559253, 0.0, 1.5, -2.0)])


def aurorine(rng):
    m = 'aurorine'
    write(m, 'lueurs', two(sk('spell', 241809, 0.0, 0.9, 2.0), sk('chime', 376748, 0.0, 0.8, 3.0), 0.05), 'attaque')
    write(m, 'colonne', space(two(sk('spell', 563540, 0.0, 1.4, -2.0), sk('chime', 878614, 0.0, 1.4, -3.0), 0.3), 'cave', -7), 'impact')
    write(m, 'voile', space(two(sk('wind', 379471, 0.0, 1.6, 2.0), sk('chime', 879801, 0.0, 1.4, 0.0), 0.2), 'cave', -7), 'impact')
    write(m, 'eclat', sk('chime', 351408, 0.0, 0.6, 4.0), 'impact')
    sanct_commun(m, [sk('veil', 877979, 0.1 * k, 0.3, 3.0 + k) for k in range(3)],
                 [sk('voice', 170380, 0.0, 1.2, 2.0), sk('voice', 241470, 0.0, 1.2, 2.0)],
                 [sk('voice', 336401, 0.0, 0.6, 5.0), sk('voice', 536839, 0.0, 0.6, 5.0)],
                 two(sk('voice', 242659, 0.0, 1.8, -2.0), sk('chime', 880771, 0.0, 1.6, -5.0), 0.2, -3),
                 [sk('chime', 817466, 0.0, 1.8, -1.0), sk('voice', 592950, 0.0, 2.0, 1.0)])


def vitrailline(rng):
    m = 'vitrailline'
    write(m, 'eclats', two(sk('whoosh', 683101, 0.0, 0.5, 2.0), sk('glass_chink', 560297, 0.0, 0.6, 0.0), 0.04), 'attaque')
    write(m, 'rosace', space(two(sk('glass_break', 221528, 0.0, 1.3, -3.0), sk('spell', 786291, 0.0, 1.0, -3.0), 0.0), 'cave', -7), 'impact')
    write(m, 'tournoi', two(sk('whoosh', 886840, 0.0, 0.9, -1.0), sk('glass_chink', 573157, 0.0, 0.9, -3.0), 0.12), 'attaque')
    write(m, 'eclat', sk('glass_break', 174750, 0.0, 0.6, 2.0), 'impact')
    sanct_commun(m, [sk('glass_chink', s, 0.0, 0.3, -2.0) for s in (104815, 560298, 842180)],
                 [sk('glass_sing', 448939, 0.0, 1.0, -2.0), sk('glass_sing', 548211, 0.0, 1.0, -3.0)],
                 [sk('glass_break', 554570, 0.0, 0.5, 3.0), sk('glass_break', 336425, 0.0, 0.5, 2.0)],
                 layer((0, sk('glass_break', 686849, 0.0, 1.6, -4.0), 0), (0.3, sk('glass_break', 825803, 0.0, 1.2, -1.0), -3), (0.6, sk('glass_break', 758207, 0.0, 1.0, 0.0), -5)),
                 [sk('glass_sing', 448939, 0.3, 1.8, -5.0), sk('glass_chink', 868468, 0.0, 1.2, -5.0)])


def cryolithe(rng):
    m = 'cryolithe'
    write(m, 'crocs', two(sk('spider', 269111, 0.0, 0.6, 2.0), sk('ice_break', 764657, 0.0, 0.4, 3.0), 0.12, -4), 'attaque')
    write(m, 'jet', two(sk('spit', 147017, 0.0, 0.6, -2.0), sk('freeze', 683180, 0.0, 0.9, 0.0), 0.08, -3), 'attaque')
    write(m, 'bond', two(sk('spider', 320345, 0.0, 0.8, 0.0), sk('whoosh', 877978, 0.0, 0.8, -2.0), 0.1, -4), 'attaque')
    write(m, 'eclat', two(sk('freeze', 752234, 0.0, 0.8, 0.0), sk('ice_break', 422633, 0.0, 0.6, -2.0), 0.0, -3), 'impact')
    sanct_commun(m, [sk('ice_crack', 665084, 0.15 * k, 0.16, 5.0 + k) for k in range(3)],
                 [sk('spider', 673425, 0.0, 0.9, -1.0), sk('spider', 719670, 0.0, 0.9, 0.0)],
                 [sk('spider', 760827, 0.0, 0.5, 5.0), sk('spider', 874259, 0.0, 0.5, 4.0)],
                 two(sk('spider', 320345, 0.0, 1.5, -5.0), sk('ice_break', 668786, 0.0, 1.0, -2.0), 0.7, -5),
                 [sk('ice_crack', 624169, 0.0, 1.4, 4.0), sk('spider', 269111, 0.0, 1.2, -4.0)])


def glasonneur(rng):
    m = 'glasonneur'
    write(m, 'battant', two(sk('bell_hit', 337875, 0.0, 1.0, -7.0), sk('thud', 447922, 0.0, 0.6, -3.0), 0.0, -4), 'impact')
    write(m, 'glas', space(sk('bell', 424821, 0.0, 3.0, -4.0), 'cave', -6), 'impact')
    write(m, 'carillon', space(layer((0, sk('handbell', 332518, 0.0, 1.6, -3.0), 0), (0.25, sk('handbell', 396551, 0.0, 1.5, -5.0), -2), (0.5, sk('bell_hit', 406346, 0.0, 1.2, -2.0), -4)), 'cave', -7), 'impact')
    write(m, 'eclat', sk('ice_break', 719973, 0.0, 0.7, 2.0), 'impact')
    sanct_commun(m, [two(sk('thud', 673424, 0.0, 0.4, -4.0 - k), sk('chain', 593458, 0.1 + 0.3 * k, 0.4, -4.0), 0.02, -7) for k in range(3)],
                 [sk('groan', 508582, 0.0, 1.2, -4.0), sk('groan', 508582, 0.4, 1.0, -6.0)],
                 [sk('groan', 508582, 0.0, 0.5, -1.0), sk('grunt', 670857, 0.0, 0.6, -7.0)],
                 layer((0, sk('groan', 508582, 0.0, 1.5, -7.0), 0), (0.8, sk('bell_hit', 549897, 0.0, 2.0, -9.0), -2), (0.8, sk('thud', 502553, 0.0, 0.8, -4.0), -3)),
                 [sk('bell', 511681, 0.0, 2.5, -3.0), sk('chain', 873305, 0.0, 1.5, -5.0)])


def hk(grp, sid, t=0.0, d=0.6, st=0.0):
    return T('mdj_horloge_' + grp, sid, t, d, st, 0.003, 0.12)              # prises de la Tour de l'Horloge


def rouagier(rng):
    m = 'rouagier'
    write(m, 'dents', two(hk('slam', 850040, 0.0, 0.9, -3.0), hk('clank', 345080, 0.0, 0.8, -4.0), 0.03, -3), 'attaque')
    write(m, 'roulade', two(hk('gear', 275802, 0.3, 1.2, -4.0), hk('whoosh', 877978, 0.0, 1.0, -5.0), 0.05, -4), 'attaque')
    write(m, 'engrenages', two(hk('whoosh', 886840, 0.0, 0.5, -1.0), hk('clank', 741355, 0.0, 0.9, 0.0), 0.08, -3), 'attaque')
    write(m, 'eclat', hk('clank', 171246, 0.0, 0.6, -2.0), 'impact')
    sanct_commun(m, [two(hk('step', 802575, 0.0, 0.35, -5.0 - k), hk('clank', 361210, 0.0, 0.3, -5.0 + k), 0.02, -6) for k in range(3)],
                 [hk('gear', 275802, 1.6, 0.9, -6.0), hk('gear', 275802, 3.2, 0.9, -4.0)],
                 [hk('ting', 337875, 0.0, 0.5, -5.0), hk('clank', 362506, 0.0, 0.4, -6.0)],
                 layer((0, hk('collapse', 703248, 0.0, 1.8, -3.0), 0), (0.3, hk('gear', 275802, 4.0, 1.4, -8.0), -3), (0.8, hk('ting', 406492, 0.0, 1.0, -6.0), -5)),
                 [hk('creak', 590171, 0.0, 1.6, -5.0), hk('gear', 275802, 2.4, 1.2, -9.0)])


def pendulier(rng):
    m = 'pendulier'
    write(m, 'balance', two(hk('whoosh', 886840, 0.0, 0.8, -4.0), hk('sword', 625658, 0.0, 0.5, -4.0), 0.1), 'attaque')
    write(m, 'pendule', two(hk('sword', 441666, 0.0, 1.0, -3.0), hk('slam', 693582, 0.0, 1.0, -2.0), 0.15, -4), 'attaque')
    write(m, 'minuit', space(layer((0, hk('bell', 424821, 0.0, 3.0, -5.0), 0), (0.0, hk('slam', 703247, 0.0, 1.2, -5.0), -4), (0.5, hk('chime', 196569, 0.0, 2.0, -5.0), -5)), 'cave', -7), 'impact')
    write(m, 'eclat', hk('ting', 278173, 0.0, 0.7, -3.0), 'impact')
    sanct_commun(m, [two(hk('step', 812363, 0.0, 0.35, -4.0 - k), hk('tick', 42139, 0.5 + k, 0.2, -5.0), 0.02, -5) for k in range(3)],
                 [hk('tick', 429112, 0.0, 1.1, -5.0), hk('creak', 618084, 0.0, 1.2, -4.0)],
                 [hk('creak', 618083, 0.0, 0.55, -2.0), hk('break', 536777, 0.0, 0.6, -2.0)],
                 layer((0, hk('break', 788380, 0.0, 1.6, -4.0), 0), (0.3, hk('bell', 511681, 0.0, 2.2, -8.0), -4), (0.9, hk('collapse', 530209, 0.0, 1.2, -3.0), -3)),
                 [hk('tick', 412751, 0.0, 2.0, -4.0), hk('tick', 704582, 1.0, 2.0, -6.0)])


def coucoulame(rng):
    m = 'coucoulame'
    write(m, 'plumes', two(hk('whoosh', 683101, 0.0, 0.5, 3.0), hk('sword', 868049, 0.0, 0.3, 2.0), 0.05), 'attaque')
    write(m, 'pique', two(hk('cuckoo', 478670, 0.0, 0.7, 2.0), hk('whoosh', 877978, 0.0, 0.9, 0.0), 0.15, -3), 'attaque')
    write(m, 'coucou', space(layer((0, hk('cuckoo', 265577, 0.0, 2.0, -2.0), 0), (0.0, hk('spring', 882274, 0.0, 1.2, -2.0), -6)), 'cave', -7), 'impact')
    write(m, 'eclat', hk('sword', 442903, 0.0, 0.3, 4.0), 'impact')
    sanct_commun(m, [two(hk('flap', f, 0.0, 0.35, 2.0), hk('ting', 801734, 0.0, 0.2, 5.0), 0.01, -12) for f in (240469, 405552, 414671)],
                 [hk('cuckoo', 265577, 0.0, 0.9, 3.0), hk('cuckoo', 371784, 0.0, 1.0, 4.0)],
                 [hk('cuckoo', 478670, 0.0, 0.45, 7.0), hk('cuckoo', 265577, 0.0, 0.45, 8.0)],
                 layer((0, hk('cuckoo', 371784, 0.0, 1.8, -6.0), 0), (0.6, hk('spring', 882274, 0.0, 1.2, -4.0), -3), (1.0, hk('clank', 734264, 0.0, 0.6, 2.0), -4)),
                 [hk('wind', 445966, 0.0, 0.75, 3.0), hk('wind', 83873, 0.0, 1.5, 4.0)])


def remontoir(rng):
    m = 'remontoir'
    write(m, 'baionnette', two(hk('whoosh', 19307, 0.0, 0.5, 0.0), hk('sword', 574821, 0.0, 0.7, -1.0), 0.08), 'attaque')
    write(m, 'salve', space(layer((0, hk('musket', 234869, 0.0, 1.6, -1.0), 0), (0.0, hk('musket', 347647, 0.0, 1.2, -4.0), -5)), 'cave', -8), 'impact')
    write(m, 'ressort', two(hk('spring', 882274, 0.0, 1.0, -3.0), hk('whoosh', 877978, 0.0, 0.8, -2.0), 0.15, -4), 'attaque')
    write(m, 'eclat', two(hk('slam', 693581, 0.0, 0.8, -1.0), hk('clank', 429235, 0.0, 0.3, 0.0), 0.0, -3), 'impact')
    sanct_commun(m, [two(hk('step', 504020, 0.1 * k, 0.3, -1.0), hk('clank', 429235, 0.0, 0.25, 2.0 + k), 0.02, -9) for k in range(3)],
                 [hk('wind', 184842, 0.0, 1.2, 0.0), hk('wind', 344222, 0.5, 1.2, -1.0)],
                 [hk('clank', 362506, 0.0, 0.4, 3.0), hk('clank', 734264, 0.0, 0.4, 2.0)],
                 layer((0, hk('wind', 651867, 0.0, 1.6, -7.0), 0), (0.9, hk('collapse', 452670, 0.0, 1.6, 2.0), -2), (1.1, hk('spring', 882274, 0.0, 1.0, -6.0), -5)),
                 [hk('wind', 346185, 0.0, 1.6, -2.0), hk('tick', 511967, 0.0, 1.4, 2.0)])


def chronophage(rng):
    m = 'chronophage'
    write(m, 'aiguilles', two(hk('magic', 442774, 0.0, 1.0, 0.0), hk('whoosh', 683101, 0.0, 0.5, 2.0), 0.05, -3), 'attaque')
    write(m, 'sablier', space(two(hk('sand', 536803, 0.0, 2.0, -3.0), hk('magic', 876167, 0.0, 1.2, -5.0), 0.1, -4), 'cave', -8), 'impact')
    write(m, 'arret', space(layer((0, hk('magic', 241809, 0.0, 2.4, -7.0), 0), (0.0, hk('chime', 879803, 0.0, 3.0, -7.0), -3), (0.0, hk('tick', 42139, 0.0, 1.0, -3.0), -5)), 'cave', -6), 'impact')
    write(m, 'eclat', hk('ting', 405665, 0.0, 0.7, 2.0), 'impact')
    sanct_commun(m, [sk('veil', 877979, 0.1 * k, 0.35, -4.0 - k) for k in range(3)],
                 [hk('whisper', 234044, 0.0, 1.4, -4.0), hk('whisper', 489897, 0.5, 1.4, -5.0)],
                 [hk('growl', 77637, 0.0, 0.6, -2.0), hk('growl', 483796, 0.0, 0.6, -3.0)],
                 layer((0, hk('whisper', 570851, 0.0, 2.0, -7.0), 0), (0.4, hk('growl', 315775, 0.0, 1.6, -7.0), -3), (1.0, hk('chime', 724058, 0.0, 1.8, -9.0), -4)),
                 [hk('tick', 704582, 3.0, 2.2, -10.0), hk('whisper', 489897, 2.0, 2.0, -6.0)])


def tp(grp, sid, d=0.6, st=0.0):
    return loudest('mdj_tempetes_' + grp, sid, d, st, 0.004, min(0.2, d / 3), 0.0)    # prises du Temple des Tempetes


def cn(grp, sid, d=0.6, st=0.0):
    return loudest('mdj_citadelle_' + grp, sid, d, st, 0.004, min(0.2, d / 3), 0.0)    # prises de la Citadelle du Neant


def purpurgarde(rng):
    m = 'purpurgarde'
    write(m, 'poing', two(cn('stone', 513694, 1.0, -3), cn('boom', 630030, 1.4, -3), 0, -5), 'attaque')
    write(m, 'piliers', space(two(cn('rubble', 426318, 2.0, -2), cn('crystal', 728699, 1.2, -7), 0.1, -6), 'cave', -8), 'attaque')
    write(m, 'rempart', space(two(cn('boom', 449696, 2.0, -4), cn('rubble', 567250, 1.8, -3), 0.05, -5), 'cave', -7), 'impact')
    write(m, 'eclat', cn('stone', 703248, 0.6, 3), 'impact')
    sanct_commun(m, [two(cn('thud', 342535, 0.3, -5), cn('grind', 743256, 0.3, -3), 0, -9), two(cn('thud', 653370, 0.3, -5), cn('grind', 743250, 0.3, -3), 0, -9), two(cn('thud', 879272, 0.3, -5), cn('grind', 743236, 0.3, -3), 0, -9)],
                 [cn('growl', 389617, 1.4, -6), cn('growl', 559957, 1.2, -7)],
                 [two(cn('crack', 422623, 0.7, -5), cn('stone', 513694, 0.6, 2), 0, -5), two(cn('crack', 669457, 0.7, -6), cn('grind', 743246, 0.4, -4), 0, -5)],
                 layer((0, cn('rubble', 567249, 2.2, -3), 0), (0.2, cn('growl', 171178, 1.6, -8), -5), (1.1, cn('stone', 703247, 1.2, -4), -2)),
                 [cn('void', 442825, 1.2, -9), cn('boom', 856174, 2.4, -2)])


def chorusier(rng):
    m = 'chorusier'
    write(m, 'fruits', two(cn('whoosh', 715784, 0.7, -3), cn('wood', 506665, 0.8, 2), 0, -6), 'attaque')
    write(m, 'racines', space(two(cn('wood', 456814, 1.8, -4), cn('rubble', 389618, 1.2, -2), 0.1, -6), 'cave', -8), 'attaque')
    write(m, 'floraison', space(two(cn('portal', 714261, 1.8, -4), cn('slime', 433840, 0.9, -2), 0, -5), 'cave', -8), 'impact')
    write(m, 'eclat', two(cn('slime', 447929, 0.5, 2), cn('crack', 875588, 0.4, 4), 0, -6), 'impact')
    sanct_commun(m, [two(cn('wood', 618083, 0.25, 3), cn('thud', 443844, 0.2, 2), 0, -8), two(cn('wood', 572645, 0.25, 4), cn('thud', 443845, 0.2, 2), 0, -8), two(cn('wood', 618082, 0.25, 5), cn('thud', 215162, 0.2, 2), 0, -8)],
                 [cn('wood', 618085, 1.4, -5), cn('wood', 618084, 1.4, -6)],
                 [cn('crack', 853277, 0.6, 0), cn('crack', 403646, 0.6, -2)],
                 layer((0, cn('crack', 669457, 1.6, -3), 0), (0.3, cn('wood', 590171, 1.8, -5), -4), (1.0, cn('slime', 447930, 0.8, -4), -4)),
                 [cn('wood', 590171, 2.2, -8), cn('wood', 456814, 2.0, -7)])


def abymite(rng):
    m = 'abymite'
    write(m, 'dard', two(cn('buzz', 398487, 1.0, 2), cn('cloth', 877979, 0.9, 0), 0.1, -6), 'attaque')
    write(m, 'essaim', two(cn('buzz', 390733, 0.9, -2), cn('crystal', 614833, 1.0, 3), 0.1, -8), 'attaque')
    write(m, 'abime', space(two(cn('portal', 877983, 2.2, -5), cn('boom', 856174, 2.0, -2), 0, -5), 'cave', -6), 'impact')
    write(m, 'eclat', cn('crystal', 879786, 0.45, 4), 'impact')
    sanct_commun(m, [cn('buzz', 466795, 0.3, 3), cn('buzz', 352075, 0.3, 4), cn('buzz', 872856, 0.3, 2)],
                 [cn('chitter', 417299, 1.2, -3), cn('chitter', 800277, 1.2, 2)],
                 [cn('hiss', 874259, 0.6, 5), cn('screech', 580775, 0.6, 3)],
                 layer((0, cn('screech', 580775, 1.4, -2), 0), (0.3, cn('buzz', 466795, 1.6, -6), -4), (1.1, cn('shatter', 560767, 0.6, 2), -5)),
                 [cn('buzz', 872856, 2.4, -5), cn('buzz', 466795, 2.2, -4)])


def oracline(rng):
    m = 'oracline'
    write(m, 'orbes', two(cn('whoosh', 876167, 1.0, 0), cn('crystal', 614832, 1.0, -2), 0, -6), 'attaque')
    write(m, 'presage', space(two(cn('bell', 131348, 2.8, -4), cn('void', 880765, 2.0, -3), 0, -6), 'cave', -6), 'attaque')
    write(m, 'regard', space(two(cn('void', 455207, 1.6, -3), cn('portal', 735062, 1.0, -2), 0.1, -5), 'cave', -8), 'attaque')
    write(m, 'eclat', two(cn('bell', 148849, 0.8, 3), cn('whoosh', 715784, 0.4, 3), 0, -7), 'impact')
    sanct_commun(m, [cn('cloth', 443466, 0.35, -4), cn('cloth', 494797, 0.3, -3), cn('cloth', 496188, 0.35, -4)],
                 [two(cn('void', 659597, 1.4, -6), cn('crystal', 562196, 1.2, -5), 0, -7), two(cn('void', 659595, 1.3, -6), cn('crystal', 735168, 1.2, -6), 0, -7)],
                 [cn('screech', 542007, 0.7, 3), cn('screech', 413826, 0.6, 4)],
                 layer((0, cn('void', 657542, 2.2, -3), 0), (0.4, cn('shatter', 199906, 1.4, -2), -5), (1.0, cn('bell', 337048, 1.6, -7), -5)),
                 [cn('bell', 368821, 2.4, -8), cn('bell', 271627, 2.4, -9)])


def vidaraigne(rng):
    m = 'vidaraigne'
    write(m, 'morsure', two(cn('spider', 672710, 0.5, -3), cn('crack', 164472, 0.4, 2), 0.05, -5), 'attaque')
    write(m, 'fil', two(cn('slime', 445109, 0.4, 3), cn('whoosh', 422730, 0.9, 2), 0, -6), 'attaque')
    write(m, 'faille', space(two(cn('portal', 747183, 1.8, -5), cn('boom', 539968, 1.6, -3), 0.3, -4), 'cave', -7), 'impact')
    write(m, 'eclat', cn('slime', 445117, 0.45, -2), 'impact')
    sanct_commun(m, [cn('spider', 408572, 0.2, -2), cn('spider', 403966, 0.2, -2), cn('spider', 408572, 0.2, 1)],
                 [cn('spider', 737273, 1.2, -5), cn('spider', 785379, 1.2, -4)],
                 [cn('spider', 255694, 0.6, -5), cn('spider', 672712, 0.6, -4)],
                 layer((0, cn('spider', 737273, 1.8, -7), 0), (0.5, cn('void', 523204, 1.3, -6), -5), (1.1, cn('thud', 342535, 0.9, -4), -3)),
                 [cn('spider', 250519, 2.2, -6), cn('spider', 785379, 1.6, -7)])


def cs(grp, sid, d=0.6, st=0.0):
    return loudest('mdj_silence_' + grp, sid, d, st, 0.004, min(0.2, d / 3), 0.0)    # prises de la Cite du Silence


def ecouteur(rng):
    m = 'ecouteur'
    write(m, 'frappe', two(cs('thud', 215162, 1.0, -3), cs('rock', 390771, 1.0, -2), 0, -5), 'attaque')
    write(m, 'echo', space(two(cs('boom', 339437, 1.6, 0), cs('shriek', 427412, 1.0, -6), 0.05, -7), 'cave', -8), 'attaque')
    write(m, 'secousse', space(two(cs('boom', 449696, 2.0, -3), cs('rubble', 232137, 1.6, -1), 0.05, -5), 'cave', -7), 'impact')
    write(m, 'eclat', cs('boom', 539968, 0.6, 4), 'impact')
    sanct_commun(m, [two(cs('thud', 342535, 0.3, -4), cs('heartbeat', 384662, 0.3, 0), 0, -9), two(cs('thud', 443844, 0.3, -4), cs('heartbeat', 384662, 0.3, 0), 0, -9), two(cs('thud', 443845, 0.3, -4), cs('heartbeat', 384662, 0.3, 0), 0, -9)],
                 [cs('growl', 171178, 1.4, -3), cs('growl', 235177, 1.4, -4)],
                 [cs('shriek', 442564, 0.6, -4), cs('growl', 262431, 0.6, 0)],
                 layer((0, cs('growl', 389617, 2.0, -5), 0), (0.5, cs('rubble', 389618, 1.6, -2), -5), (1.1, cs('thud', 641040, 1.0, -5), -2)),
                 [cs('heartbeat', 410378, 2.0, -2), cs('heartbeat', 524936, 2.0, -3)])


def chuchoteur(rng):
    m = 'chuchoteur'
    write(m, 'murmures', space(two(cs('whisper', 120675, 1.2, 0), cs('whoosh', 369011, 0.6, -3), 0.1, -9), 'cave', -8), 'attaque')
    write(m, 'plainte', space(two(cs('wail', 585678, 2.2, 0), cs('whisper', 255805, 1.6, -3), 0, -5), 'cave', -6), 'attaque')
    write(m, 'suaire', space(two(cs('breath', 152721, 2.0, -3), cs('wail', 639426, 1.6, -6), 0.1, -8), 'cave', -8), 'impact')
    write(m, 'eclat', two(cs('soul', 484991, 0.6, 4), cs('breath', 204966, 0.4, 2), 0, -5), 'impact')
    sanct_commun(m, [cs('cloth', 443466, 0.35, -3), cs('cloth', 494797, 0.35, -3), cs('cloth', 496188, 0.35, -3)],
                 [cs('whisper', 362333, 1.6, -2), cs('whisper', 369913, 1.6, -4)],
                 [cs('wail', 639426, 0.7, 2), cs('wail', 718952, 0.7, 1)],
                 layer((0, cs('wail', 718952, 2.0, -4), 0), (0.6, cs('whisper', 438989, 1.4, -5), -4), (1.2, cs('breath', 368615, 1.0, -5), -5)),
                 [cs('whisper', 444449, 2.2, -4), cs('breath', 427693, 2.0, -4)])


def ameporteur(rng):
    m = 'ameporteur'
    write(m, 'balancier', two(cs('whoosh', 403973, 0.7, -3), cs('chain', 344585, 0.9, 0), 0.05, -5), 'attaque')
    write(m, 'ames', space(two(cs('soul', 484991, 1.2, 0), cs('whisper', 620041, 1.0, 1), 0.1, -8), 'cave', -8), 'attaque')
    write(m, 'veillee', space(two(cs('soul', 484992, 2.2, -4), cs('wail', 585678, 2.0, -3), 0.1, -8), 'cave', -6), 'impact')
    write(m, 'eclat', two(cs('soul', 484992, 0.7, 3), cs('glass', 199906, 0.4, 3), 0, -10), 'impact')
    sanct_commun(m, [two(cs('thud', 653370, 0.25, 0), cs('chain', 536737, 0.25, 2), 0.02, -10), two(cs('thud', 878235, 0.25, 0), cs('chain', 536737, 0.25, 2), 0.02, -10), two(cs('thud', 879272, 0.25, 0), cs('chain', 536737, 0.25, 2), 0.02, -10)],
                 [cs('breath', 473525, 1.4, -4), cs('breath', 626085, 1.4, -5)],
                 [cs('growl', 559953, 0.6, 3), cs('growl', 559957, 0.6, 2)],
                 layer((0, cs('glass', 321143, 1.4, 0), 0), (0.15, cs('soul', 484991, 1.8, -5), -3), (0.6, cs('chain', 593458, 1.2, -3), -5), (1.1, cs('thud', 215162, 0.9, -2), -3)),
                 [cs('chain', 829013, 1.6, -4), cs('chain', 873305, 1.6, -5)])


def tisselaine(rng):
    m = 'tisselaine'
    write(m, 'morsure', two(cs('chitter', 417299, 0.5, 0), cs('spider', 250519, 0.6, -1), 0.05, -4), 'attaque')
    write(m, 'pelotes', two(cs('whoosh', 405553, 0.6, 2), cs('rope', 330250, 0.6, 3), 0, -6), 'attaque')
    write(m, 'toile', two(cs('rope', 391946, 1.4, -2), cs('cloth', 802490, 0.8, -4), 0.1, -4), 'impact')
    write(m, 'eclat', cs('cloth', 877979, 0.45, 3), 'impact')
    sanct_commun(m, [two(cs('spider', 255694, 0.2, 3), cs('cloth', 494797, 0.2, 5), 0, -6), two(cs('spider', 403966, 0.2, 3), cs('cloth', 496188, 0.2, 5), 0, -6), two(cs('spider', 408572, 0.2, 3), cs('cloth', 802490, 0.2, 5), 0, -6)],
                 [cs('spider', 672710, 1.0, 0), cs('chitter', 800277, 1.0, -2)],
                 [cs('squeak', 288941, 0.5, 3), cs('squeak', 344037, 0.5, 2)],
                 layer((0, cs('squeak', 442564, 1.2, -1), 0), (0.4, cs('rope', 472287, 1.4, -2), -4), (1.0, cs('cloth', 443466, 0.8, -3), -4)),
                 [cs('spider', 672712, 1.6, -1), cs('rope', 676988, 1.4, 2)])


def taciturne(rng):
    m = 'taciturne'
    write(m, 'taille', two(cs('sword', 441666, 0.8, -3), cs('whoosh', 449996, 0.7, -4), 0, -5), 'attaque')
    write(m, 'estoc', two(cs('whoosh', 459941, 0.9, -5), cs('clang', 56251, 0.8, -4), 0.25, -6), 'attaque')
    write(m, 'baillon', space(two(cs('boom', 630030, 2.4, -5), cs('clang', 56252, 1.8, -7), 0, -6), 'cave', -6), 'impact')
    write(m, 'eclat', two(cs('sword', 442903, 0.6, -2), cs('clang', 56253, 0.5, 0), 0, -5), 'impact')
    sanct_commun(m, [two(cs('thud', 342535, 0.25, -2), cs('clang', 125404, 0.2, -2), 0.02, -14), two(cs('thud', 641040, 0.25, -2), cs('clang', 125404, 0.2, -2), 0.02, -14), two(cs('thud', 878235, 0.25, -2), cs('clang', 125404, 0.2, -2), 0.02, -14)],
                 [cs('clang', 416921, 0.9, -8), cs('chain', 874471, 1.0, -5)],
                 [cs('clang', 488954, 0.5, -3), cs('clang', 801734, 0.5, -4)],
                 layer((0, cs('clang', 842171, 1.6, -5), 0), (0.45, cs('clang', 56251, 1.0, -7), -3), (0.9, cs('thud', 443844, 1.0, -4), -1), (1.1, cs('chain', 344585, 1.0, -4), -6)),
                 [cs('breath', 204966, 2.0, -7), cs('chain', 593458, 1.6, -7)])


def foudrelin(rng):
    m = 'foudrelin'
    write(m, 'griffes', two(tp('whoosh', 650564, 0.4, 4.0), tp('zap', 536741, 0.5, 2.0), 0.08, -3), 'attaque')
    write(m, 'eclairs', two(tp('zap', 512471, 0.7, 0.0), tp('spark', 94132, 0.6, 2.0), 0.05, -4), 'attaque')
    write(m, 'bond', two(tp('puff', 714257, 0.6, 2.0), tp('zap', 881280, 0.7, 3.0), 0.0, -5), 'attaque')
    write(m, 'eclat', tp('spark', 643860, 0.35, 3.0), 'impact')
    sanct_commun(m, [two(tp('step', 390764, 0.18, 6.0 + k), tp('spark', 189630, 0.15, 4.0), 0.0, -10) for k in range(3)],
                 [tp('imp', 205751, 0.9, 2.0), tp('imp', 202096, 0.9, 2.0)],
                 [tp('squeal', 288941, 0.4, -1.0), tp('squeal', 442564, 0.45, 5.0)],
                 layer((0, tp('squeal', 442564, 1.0, 2.0), 0), (0.45, tp('zap', 160421, 0.9, -2.0), -3), (0.9, tp('puff', 532234, 0.6, 0.0), -4)),
                 [tp('buzz', 582631, 1.2, 2.0), tp('spark', 51269, 1.0, 1.0)])


def cumulon(rng):
    m = 'cumulon'
    write(m, 'pluie', two(tp('rain', 788147, 2.2, 0.0), tp('thunder', 778374, 2.0, 0.0), 0.0, -6), 'attaque')
    write(m, 'foudre', space(two(tp('crack', 840628, 1.6, 0.0), tp('thunder', 436794, 1.8, -1.0), 0.02, -4), 'cave', -8), 'impact')
    write(m, 'rafale', two(tp('wind', 688085, 1.4, 0.0), tp('wind', 555246, 1.4, -2.0), 0.1, -4), 'attaque')
    write(m, 'eclat', tp('thunder', 683420, 0.9, 2.0), 'impact')
    sanct_commun(m, [tp('wind', f, 0.45, 3.0) for f in (146932, 738085, 726319)],
                 [tp('thunder', 744722, 1.4, 1.0), tp('thunder', 696550, 1.3, 1.0)],
                 [tp('buzz', 582631, 0.5, -1.0), two(tp('zap', 661677, 0.5, -1.0), tp('puff', 817695, 0.4, -3.0), 0.0, -4)],
                 layer((0, tp('thunder', 795412, 2.2, -1.0), 0), (0.3, tp('wind', 536776, 1.8, 0.0), -4), (0.9, tp('rain', 683249, 1.2, 0.0), -6)),
                 [tp('thunder', 511348, 2.2, -1.0), tp('wind', 379472, 2.0, -1.0)])


def tonnerrolithe(rng):
    m = 'tonnerrolithe'
    write(m, 'poing', two(tp('stone', 513694, 1.0, -1.0), tp('metal', 244983, 0.9, -1.0), 0.0, -6), 'attaque')
    write(m, 'paratonnerre', space(two(tp('metal', 405665, 1.6, -1.0), tp('buzz', 641335, 1.4, 1.0), 0.1, -4), 'cave', -8), 'attaque')
    write(m, 'decharge', space(layer((0, tp('crack', 840628, 1.8, -1.0), 0), (0.0, tp('zap', 853286, 1.4, -1.0), -3), (0.05, tp('stone', 569510, 1.2, -1.0), -5)), 'cave', -7), 'impact')
    write(m, 'eclat', two(tp('zap', 265247, 0.6, -1.0), tp('thunder', 683420, 0.8, 0.0), 0.0, -4), 'impact')
    sanct_commun(m, [two(tp('stone', s, 0.35, -1.0), tp('metal', 369137, 0.3, -1.0), 0.02, -12) for s in (476117, 390771, 843547)],
                 [tp('rock', 389618, 1.2, -1.0), tp('rock', 232137, 1.2, -1.0)],
                 [tp('stone', 711657, 0.6, 1.0), tp('rock', 567251, 0.6, 1.0)],
                 layer((0, tp('rock', 426318, 2.2, -1.0), 0), (0.2, tp('zap', 160421, 1.0, -1.0), -6), (0.9, tp('stone', 513694, 1.0, -1.0), -2)),
                 [tp('buzz', 789762, 1.8, 0.0), tp('buzz', 877444, 1.8, -1.0)])


def griffoudre(rng):
    m = 'griffoudre'
    write(m, 'plumes', two(tp('whoosh', 733905, 0.5, 2.0), tp('zap', 536741, 0.4, 1.0), 0.05, -6), 'attaque')
    write(m, 'serres', two(tp('eagle', 697363, 1.1, 0.0), tp('whoosh', 459941, 0.9, -1.0), 0.2, -3), 'attaque')
    write(m, 'tornade', space(two(tp('wind', 381853, 2.0, -1.0), tp('flap', 596541, 1.4, -1.0), 0.0, -3), 'cave', -8), 'impact')
    write(m, 'eclat', tp('zap', 512471, 0.35, 3.0), 'impact')
    sanct_commun(m, [tp('flap', f, 0.4, -1.0) for f in (389633, 389634, 386706)],
                 [tp('eagle', 697363, 0.9, 1.0), tp('eagle', 697363, 0.8, -1.5)],
                 [tp('squeal', 442564, 0.5, -1.5), tp('eagle', 697363, 0.45, 2.0)],
                 layer((0, tp('eagle', 697363, 1.8, -1.5), 0), (0.6, tp('flap', 395242, 1.2, -1.0), -3), (1.1, tp('stone', 569510, 0.8, -1.0), -6)),
                 [tp('eagle', 697363, 1.4, -0.5), tp('flap', 719107, 1.2, -1.0)])


def tempestaire(rng):
    m = 'tempestaire'
    write(m, 'orbes', two(tp('magic', 455206, 1.0, 0.0), tp('spark', 398274, 0.7, 1.0), 0.05, -5), 'attaque')
    write(m, 'colonnes', space(two(tp('magic', 659597, 1.4, -1.0), tp('thunder', 436794, 1.2, 0.0), 0.35, -4), 'cave', -8), 'impact')
    write(m, 'tempete', space(layer((0, tp('thunder', 795412, 2.6, 0.0), 0), (0.0, tp('wind', 688085, 2.0, -1.0), -3), (0.0, tp('chant', 319253, 1.8, 0.0), -5)), 'cave', -6), 'impact')
    write(m, 'eclat', two(tp('zap', 661677, 0.6, 1.0), tp('magic', 455207, 0.5, 2.0), 0.0, -5), 'impact')
    sanct_commun(m, [tp('cloth', c, 0.35, -1.0) for c in (494797, 496188, 877979)],
                 [tp('chant', 319253, 1.6, 0.0), tp('chant', 319254, 1.5, -1.5)],
                 [tp('grunt', 464677, 0.5, 0.0), tp('grunt', 464678, 0.5, 0.0)],
                 layer((0, tp('grunt', 795468, 1.0, -1.0), 0), (0.4, tp('thunder', 778374, 2.0, -1.0), -5), (1.0, tp('metal', 689549, 0.9, -1.0), -6)),
                 [tp('chant', 319253, 2.4, -1.5), tp('wind', 379472, 2.0, 0.0)])


def retiaire(rng):
    m = 'retiaire'
    for k, s in enumerate(('464699', '693590', '854621')):
        write(m, f'pas{k + 1}', ck('sand', int(s), 0.0, 0.3, 0.0), 'pas')
    write(m, 'estoc', two(ck('whoosh', 683101, 0.0, 0.4, 2.0), ck('sword', 441666, 0.0, 0.5, -2.0), 0.08), 'attaque')
    write(m, 'filet', two(ck('whoosh', 877978, 0.0, 0.9, -3.0), ck('chain', 593458, 0.0, 0.8, 2.0), 0.1, -7), 'attaque')
    write(m, 'moulinet', two(ck('whoosh', 886840, 0.0, 0.8, -3.0), ck('sword', 625658, 0.0, 0.6, -3.0), 0.15), 'attaque')
    write(m, 'eclat', two(ck('chain', 874471, 0.0, 0.8, 0.0), ck('thud', 447922, 0.0, 0.5, 2.0), 0.0), 'impact')
    write(m, 'cri1', ck('yell', 187359, 0.0, 0.8, -1.0), 'voix')
    write(m, 'cri2', ck('yell', 800874, 0.0, 0.8, 0.0), 'voix')
    voix_colisee(m, ck('grunt', 670857, 0.0, 0.8, -1.0), ck('yell', 800875, 0.0, 0.7, -3.0),
                 two(ck('death', 243382, 0.0, 1.6, -1.0), ck('thud', 502553, 0.0, 0.8, -2.0), 0.9, -3),
                 ck('chain', 536737, 0.0, 1.5, -3.0), ck('chain', 829013, 0.0, 1.5, -2.0))


def myrmillon(rng):
    m = 'myrmillon'
    for k in range(3):
        write(m, f'pas{k + 1}', two(ck('thud', 673424, 0.0, 0.35, -3.0 - k), ck('armor', 616492, 0.1 + 0.4 * k, 0.35, -2.0), 0.02, -6), 'pas')
    write(m, 'taille', two(ck('whoosh', 886840, 0.0, 0.5, -1.0), ck('sword', 574820, 0.0, 0.6, -4.0), 0.08), 'attaque')
    write(m, 'ruee', two(ck('armor', 616492, 0.0, 1.0, -4.0), ck('whoosh', 877978, 0.0, 1.0, -5.0), 0.0, -3), 'attaque')
    write(m, 'fracas', space(layer((0, ck('slam', 703248, 0.0, 1.2, -5.0), 0), (0.0, dj.taiko(0, -5.0, 1.2), -2), (0.03, ck('shield', 337875, 0.0, 1.0, -4.0), -4)), 'cave', -8), 'impact')
    write(m, 'eclat', ck('shield', 636103, 0.0, 0.7, -1.0), 'impact')
    write(m, 'cri1', ck('yell', 800876, 0.0, 0.7, -4.0), 'voix')
    write(m, 'cri2', two(ck('shield', 370203, 0.0, 0.5, -3.0), ck('yell', 187359, 0.0, 0.6, -5.0), 0.02, -2), 'voix')
    voix_colisee(m, ck('grunt', 670857, 0.0, 0.9, -5.0), ck('yell', 800874, 0.0, 0.8, -6.0),
                 layer((0, ck('death', 396801, 0.0, 1.6, -5.0), 0), (0.9, ck('slam', 850040, 0.0, 0.9, -5.0), -3), (1.2, ck('shield', 653750, 0.0, 1.0, -6.0), -5)),
                 ck('armor', 616492, 0.0, 1.4, -6.0), ck('chain', 873305, 0.0, 1.5, -7.0))


def fauvarene(rng):
    m = 'fauvarene'
    for k, s in enumerate((464699, 693590, 854621)):
        write(m, f'pas{k + 1}', lp(ck('sand', s, 0.0, 0.25, -5.0), 2500), 'pas')
    write(m, 'griffes', two(ck('whoosh', 683101, 0.0, 0.4, -1.0), ck('growl', 63668, 0.0, 0.6, 1.0), 0.0, -4), 'attaque')
    write(m, 'bond', two(ck('growl', 536761, 0.0, 0.8, 0.0), ck('whoosh', 877978, 0.0, 0.8, -3.0), 0.1, -5), 'attaque')
    write(m, 'rugissement', space(ck('lion', 757589, 0.0, 2.2, -1.0), 'cave', -6), 'impact')
    write(m, 'eclat', two(ck('thud', 504626, 0.0, 0.7, -3.0), ck('sand', 693590, 0.0, 0.5, -4.0), 0.02), 'impact')
    write(m, 'cri1', ck('growl', 699928, 0.0, 0.7, 3.0), 'voix')
    write(m, 'cri2', ck('growl', 270383, 0.0, 0.7, 2.0), 'voix')
    voix_colisee(m, ck('growl', 676477, 0.0, 1.2, -1.0), ck('growl', 516829, 0.0, 1.2, -2.0),
                 two(ck('lion', 567803, 0.0, 1.8, -4.0), ck('thud', 346695, 0.0, 0.8, -4.0), 1.1, -4),
                 lp(ck('lion', 420466, 0.0, 1.8, -3.0), 1800), lp(ck('growl', 63668, 0.0, 1.8, -5.0), 1500))


def sagittaure(rng):
    m = 'sagittaure'
    for k in range(3):
        write(m, f'pas{k + 1}', two(ck('thud', 673424, 0.0, 0.2, 5.0 + k), ck('sand', 854621, 0.0, 0.25, -2.0), 0.02, -6), 'pas')
    write(m, 'fleche', two(ck('bow', 443817, 0.0, 0.7, 0.0), ck('whoosh', 683101, 0.0, 0.4, 4.0), 0.08, -8), 'attaque')
    write(m, 'pluie', layer((0, ck('bow', 443818, 0.0, 0.7, -2.0), 0), (0.12, ck('bow', 410751, 0.0, 0.7, 0.0), -2), (0.24, ck('bow', 474121, 0.0, 0.7, -1.0), -3), (0.35, ck('whoosh', 877978, 0.0, 0.9, 5.0), -7)), 'attaque')
    write(m, 'ruade', two(ck('slam', 693581, 0.0, 0.7, -2.0), ck('neigh', 521246, 0.0, 0.8, 0.0), 0.0, -4), 'impact')
    write(m, 'eclat', ck('arrow', 464839, 0.0, 0.5, 0.0), 'impact')
    write(m, 'cri1', ck('neigh', 269571, 0.0, 0.8, -1.0), 'voix')
    write(m, 'cri2', ck('neigh', 448090, 0.0, 0.8, -2.0), 'voix')
    voix_colisee(m, ck('snort', 397236, 0.0, 0.9, -2.0), ck('snort', 475483, 0.0, 0.9, -3.0),
                 two(ck('neigh', 826753, 0.0, 1.8, -4.0), ck('thud', 447922, 0.0, 0.9, -5.0), 1.2, -3),
                 ck('snort', 529463, 0.0, 1.4, -2.0), lp(ck('neigh', 868304, 0.0, 1.6, -2.0), 2000))


def aquilin(rng):
    m = 'aquilin'
    for k, s in enumerate((244982, 330967, 409647)):
        write(m, f'pas{k + 1}', ck('wing', s, 0.0, 0.45, -3.0), 'pas')
    write(m, 'serres', two(ck('eagle', 697363, 0.0, 0.9, 0.0), ck('whoosh', 886840, 0.0, 0.8, 0.0), 0.1, -4), 'attaque')
    write(m, 'plumes', two(ck('wing', 414671, 0.0, 0.8, -1.0), ck('arrow', 205938, 0.0, 0.5, 3.0), 0.15, -7), 'attaque')
    write(m, 'tempete', space(layer((0, ck('wind', 379471, 0.0, 2.2, -2.0), 0), (0.0, ck('wing', 561009, 0.0, 1.0, -5.0), -4), (0.5, ck('wing', 619091, 0.0, 1.0, -5.0), -4)), 'cave', -8), 'impact')
    write(m, 'eclat', ck('arrow', 259563, 0.0, 0.35, 5.0), 'impact')
    write(m, 'cri1', ck('eagle', 697363, 0.0, 0.6, 3.0), 'voix')
    write(m, 'cri2', ck('eagle', 697363, 0.2, 0.6, 1.0), 'voix')
    voix_colisee(m, ck('eagle', 697363, 0.0, 1.2, -1.0), ck('eagle', 697363, 0.0, 1.0, -3.0),
                 two(ck('eagle', 697363, 0.0, 1.6, -6.0), ck('thud', 502553, 0.0, 0.8, 0.0), 1.0, -4),
                 lp(ck('eagle', 697363, 0.0, 1.5, 0.0), 2500), ck('wind', 688085, 0.0, 1.8, 0.0))


MOBS = {'picassier': picassier, 'cristalope': cristalope, 'drusier': drusier, 'lanterneux': lanterneux, 'chauvelame': chauvelame,
        'mousserain': mousserain, 'ratelier': ratelier, 'chandeleur': chandeleur, 'malletier': malletier, 'fossoyeur': fossoyeur,
        'noyeur': noyeur, 'crabesque': crabesque, 'mortier': mortier, 'goelande': goelande, 'brumelin': brumelin,
        'sporgeon': sporgeon, 'truffard': truffard, 'sporelin': sporelin, 'filandre': filandre, 'morillon': morillon,
        'topiaire': topiaire, 'ronceline': ronceline, 'libellame': libellame, 'mantaflore': mantaflore, 'fontainier': fontainier, 'scarabor': scarabor, 'sphinxet': sphinxet, 'ushabti': ushabti, 'uraeus': uraeus, 'horakhet': horakhet, 'chantre': chantre, 'gargouillard': gargouillard, 'flagellant': flagellant, 'ossecolosse': ossecolosse, 'encensier': encensier,
        'enclumier': enclumier,
        'soufflet': soufflet,
        'rivetier': rivetier,
        'fondeur': fondeur, 'runegarde': runegarde,
        'valseur': valseur, 'lustrelle': lustrelle, 'majordome': majordome, 'cadrevif': cadrevif, 'heaumevide': heaumevide,
        'lionjade': lionjade, 'vulpenne': vulpenne, 'carpelong': carpelong, 'jademoine': jademoine, 'lampion': lampion,
        'homoncule': homoncule, 'cuvard': cuvard, 'alambique': alambique, 'chimerat': chimerat, 'gelatide': gelatide,
        'diablotin': diablotin, 'geolier': geolier, 'balistar': balistar, 'cendrier': cendrier, 'taurebrase': taurebrase,
        'murenoir': murenoir, 'tritonide': tritonide, 'medusel': medusel, 'nautilame': nautilame, 'abyssin': abyssin,
        'grimoirin': grimoirin, 'encrelin': encrelin, 'relieur': relieur, 'plumacier': plumacier, 'astrolabe': astrolabe,
        'givrelame': givrelame, 'aurorine': aurorine, 'vitrailline': vitrailline, 'cryolithe': cryolithe, 'glasonneur': glasonneur,
        'rouagier': rouagier, 'pendulier': pendulier, 'coucoulame': coucoulame, 'remontoir': remontoir, 'chronophage': chronophage,
        'foudrelin': foudrelin, 'cumulon': cumulon, 'tonnerrolithe': tonnerrolithe, 'griffoudre': griffoudre, 'tempestaire': tempestaire,
        'ecouteur': ecouteur, 'chuchoteur': chuchoteur, 'ameporteur': ameporteur, 'tisselaine': tisselaine, 'taciturne': taciturne,
        'purpurgarde': purpurgarde, 'chorusier': chorusier, 'abymite': abymite, 'oracline': oracline, 'vidaraigne': vidaraigne,
        'retiaire': retiaire, 'myrmillon': myrmillon, 'fauvarene': fauvarene, 'sagittaure': sagittaure, 'aquilin': aquilin}
