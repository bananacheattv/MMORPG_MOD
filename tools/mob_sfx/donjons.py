# -*- coding: utf-8 -*-
"""Boss des donjons (un par donjon), niveau « sound designer senior » : uniquement de vraies prises CC0 (Freesound, groupes
de tools/fetch_freesound_cc0.py), 1 a 3 couches, voix jamais baissees de plus d'un ton et demi.

Geodrax, le Coeur de la Geode (Mine d'Amethyste) : vraie roche (impacts, eboulements, seisme en grotte, pierre qui frotte),
vrai verre et vrai cristal (eclats, bris, pioche sur cristal), vrai bol chantant pour le chant de la geode, et pour la
voix un vrai hippopotame, un vrai lion et un vrai grognement d'ours (une bete de pierre enorme, pas un monstre de synthe).
Les instants forts tombent la ou le jeu les attend (frappe des attaques : voir GeodraxEntity).
"""
from engine import layer, lowshelf, lp, hp, swell, write
from fsbank import event, loudest, take


def T(g, sid, t, d, st=0.0, a=0.005, r=None):
    return take(g, sid, t, d, st, a, min(0.25, d / 3) if r is None else r)


# ------------------------------------------------------------------------------------------------ briques Geodrax

def rock(st=0.0, d=0.6):
    return T('geo_rock_impact', 385938, 0.0, d, st, 0.002, 0.2)         # vraie pierre qui frappe et se fend


def stone(st=0.0, d=1.0):
    return T('geo_debris', 105287, 0.0, d, st, 0.002, 0.3)              # vrai caillou lache, longue resonance


def slide(d=1.2, st=0.0, sid=489646, t=0.0):
    return T('geo_rockslide', sid, t, d, st, 0.01, 0.4)                 # vrai eboulement


def quake(d=1.5, st=-2.0, t=1.0):
    return lp(T('geo_cave_rumble', 524307, t, d, st, 0.02, 0.6), 1100)  # vrai seisme dans une grotte


def grind(st=0.0, sid=743257):
    return T('geo_stone_grind', sid, 0.0, 0.4, st, 0.01, 0.12)          # vraie pierre taillee / frottee


def glass(v=0, st=0.0, d=0.8):
    sid = [267889, 861043, 560767][v % 3]
    return T('geo_glass_break', sid, 0.0, d, st, 0.002, 0.3)            # vrai verre qui se brise


def chip(st=0.0):
    return T('geo_crystal_hit', 760566, 0.0, 0.25, st, 0.001, 0.08)     # vraie pioche sur cristal


def ring(st=0.0, d=1.4):
    return T('geo_singing_bowl', 841989, 0.0, d, st, 0.002, 0.5)        # vrai bol chantant frappe


def bowl(d=2.0, st=0.0, t=2.0):
    return T('geo_singing_bowl', 616335, t, d, st, 0.15, 0.6)           # vrai bol chantant frotte (tenue)


def swing(st=0.0, d=0.5):
    return T('geo_whoosh_heavy', 485279, 0.0, d, st, 0.003, 0.2)        # vrai baton qui fend l'air


def swoosh(st=0.0, d=0.9):
    return T('geo_whoosh_heavy', 475135, 0.0, d, st, 0.01, 0.3)


def hippo(d=1.6, st=0.0):
    return loudest('geo_hippo', 759858, d, st, 0.02, 0.35)              # vrai hippopotame : la voix de la bete


def lion(d=1.4, st=-1.0):
    return loudest('geo_lion_roar', 567803, d, st, 0.02, 0.3)


def grunt(d=0.6, st=-1.0):
    return loudest('geo_bear_roar', 445983, d, st, 0.01, 0.2)           # vrai grognement bref


def geodrax(rng):
    m = 'geodrax'
    # eveil (2,5 s) : la geode se fend : grondement de grotte, pierres qui craquent et tombent, le cristal sonne
    write(m, 'eveil', layer((0, quake(2.5, -2), 0), (0.3, slide(1.6, -2), -4), (0.9, rock(-3, 0.6), -2), (1.6, ring(-2, 1.0), -12)), 'charge')

    # rugissement (2) : la bete leve la tete et rugit (vrai hippopotame, le lion par-dessous), la grotte gronde
    write(m, 'rugissement1', layer((0, hippo(1.8, -1), 0), (0.05, lp(lion(1.4, -1.5), 3000), -9), (0.1, quake(1.6, -3), -10)), 'voix')
    write(m, 'rugissement2', layer((0, hippo(1.6, 0), 0), (0.1, quake(1.4, -3, 4.0), -10)), 'voix')

    # griffes : souffle de la patte puis coup de pierre au sol (impact a 0,3 s)
    write(m, 'griffes', layer((0, swing(-3, 0.45), -4), (0.3, rock(-4, 0.6), 0), (0.32, slide(0.8, 0, 608957, 1.0), -8)), 'attaque')

    # queue : la masse de cristaux fend l'air (passage a 0,35 s) et tinte
    write(m, 'queue', layer((0, swoosh(-2, 0.9), 0), (0.3, chip(-2), -8), (0.35, glass(2, -3, 0.5), -12)), 'attaque')

    # eclats : le dos crepite puis crache la gerbe (0,25 s)
    write(m, 'eclats', layer((0, chip(0), -6), (0.1, chip(2), -8), (0.22, glass(1, 2, 0.6), 0), (0.25, swing(3, 0.4), -6)), 'attaque')

    # eclat_impact (3) : un eclat se brise
    write(m, 'eclat_impact1', glass(0, 3, 0.5), 'detail')
    write(m, 'eclat_impact2', layer((0, chip(1), 0), (0.01, glass(2, 4, 0.4), -6)), 'detail')
    write(m, 'eclat_impact3', glass(1, 5, 0.45), 'detail')

    # stalactite (3) : une stalactite s'ecrase : pierre lourde, gravats, eclat de cristal
    write(m, 'stalactite1', layer((0, rock(-3, 0.6), 0), (0.02, slide(0.9), -6), (0.01, chip(-1), -10)), 'impact')
    write(m, 'stalactite2', layer((0, stone(-4, 0.9), 0), (0.02, rock(-2, 0.5), -4)), 'impact')
    write(m, 'stalactite3', layer((0, rock(-1, 0.5), 0), (0.03, slide(0.8, 0, 608957, 3.0), -6), (0, glass(0, -2, 0.4), -12)), 'impact')

    # eruption : le poing frappe (0,65 s : instant de la frappe), la roche se fend, les cristaux jaillissent
    write(m, 'eruption', layer((0.0, grind(-2), -8), (0.62, rock(-4, 0.6), 0), (0.66, slide(1.2, -1), -4), (0.72, glass(1, -1, 0.6), -8)), 'attaque')

    # roulade : la geode devale (eboulement tenu, seisme)
    write(m, 'roulade', layer((0, slide(1.8, -1, 489646, 0.5), 0), (0.4, lowshelf(rock(-5, 0.5), 110, 4), -4), (1.0, lowshelf(rock(-6, 0.5), 110, 4), -5)), 'attaque')

    # rebond (2) : la boule frappe le sol
    write(m, 'rebond1', layer((0, lowshelf(rock(-5, 0.5), 110, 5), 0), (0.01, chip(-3), -12)), 'impact')
    write(m, 'rebond2', layer((0, lowshelf(stone(-5, 0.6), 110, 5), 0), (0.02, slide(0.5, 0, 608957, 5.0), -8)), 'impact')

    # chant (2,2 s) : la geode chante : vrai bol chantant frotte qui enfle, frappe du bol, grondement sourd dessous
    write(m, 'chant', layer((0, swell(bowl(2.2, -2, 3.0), 1.0), 0), (0.95, ring(-2, 1.2), -4), (0, quake(2.2, -4, 9.0), -12)), 'charge')

    # pylone : un cristal resonnant surgit du sol : pierre qui se fend, le cristal sonne
    write(m, 'pylone', layer((0, rock(-2, 0.5), 0), (0.05, slide(0.8, 0, 489646, 2.0), -6), (0.15, ring(0, 1.2), -6)), 'attaque')

    # pylone_brise : le cristal vole en eclats
    write(m, 'pylone_brise', layer((0, glass(0, -1, 0.9), 0), (0.0, glass(1, 1, 0.7), -4), (0.02, ring(1, 0.8), -10)), 'impact')

    # pas (4) : pied de pierre enorme : caillou lourd transpose, coup sourd appuye, gravier
    for v, st in enumerate([-4, -5, -3.5, -4.5]):
        x = layer((0, lowshelf(lp(event('geo_heavy_steps', 383731, 1 + v, 0.5, st), 1600), 90, 6), 0), (0.0, lp(quake(0.5, -3, 3.0 + v), 600), -8))
        write(m, f'pas{v + 1}', x, 'pas')

    # cri (2) : gronde de douleur (vrai grognement), la pierre craque
    write(m, 'cri1', layer((0, grunt(0.7, -1), 0), (0.02, grind(-1, 743232), -10)), 'voix')
    write(m, 'cri2', layer((0, hippo(0.8, 1), 0), (0.0, rock(0, 0.3), -12)), 'voix')

    # mort (3 s) : longue plainte, la geode s'effondre, les cristaux se brisent, la grotte gronde
    x = layer((0, hippo(1.6, -1.5), 0), (1.0, slide(1.8, -2), -2), (1.2, glass(0, -3, 0.9), -6), (1.1, quake(1.9, -2, 12.0), -6))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : bourdonnement cristallin lointain, roche qui craque
    write(m, 'ambiance1', layer((0, lp(grind(-3), 2500), 0), (0.25, lp(slide(1.0, -2, 489646, 3.0), 2200), -6), (0.5, lp(chip(-4), 3000), -14)), 'ambiance')
    write(m, 'ambiance2', layer((0, lp(slide(1.2, -3, 608957, 7.0), 2200), 0), (0.2, lp(ring(-3, 1.0), 3000), -12)), 'ambiance')


MOBS = {'geodrax': geodrax}
