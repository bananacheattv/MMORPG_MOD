# -*- coding: utf-8 -*-
"""Sons de la famille des glaces : Cervigel + eclatement commun.

Signature de la famille : vraies voix animales (chameau, ours, gorille, rapaces) peu transformees pour rester animales,
neige reelle qui crisse sous les pas, glace reelle qui craque et se brise, et une couche de « givre » (sorts de glace reels,
souffle de vent filtre) pour le surnaturel, discrete.
"""
from engine import (body, cut, doubler, env, glide, hit, hp, layer, lp, peak, region, reverse, sat, scatter, seg, semis,  # noqa: F401
                    speed, src, swell, transient, write)

SNOW = '4-dry-snow-steps/ssd.mp3'
SNOW2 = 'walking-on-snow-sound/SnowWalk*.ogg'
WIND = 'mild-wind-background-noise/wind background noise 2.wav'


def snow_step(i):
    return hit(SNOW, i, maxlen=0.25, delta=0.1, decay=0.14) if i % 2 == 0 else hit(SNOW2, i, maxlen=0.25, delta=0.1, decay=0.14)


def ice_break(i):
    return src('ice-breakingshattering/LedasLuzta*.ogg', i)


def tinkles(rng, n=8):
    """Petits eclats de glace (debut des bris de verre/glace, aigus)."""
    return [cut(semis(src('100-cc0-sfx/*/glass_0*.ogg', k), rng.uniform(2, 7)), 0, 0.08, 0.0005, 0.04) for k in range(n)]


def frost(dur, st=0, i=0):
    """Couche de givre : sort de glace reel, filtre (scintillement froid)."""
    x = src('ice-spells/icespells/coldsnap.wav') if i % 2 == 0 else src('freeze-spell-0/freeze.wav')
    return hp(cut(semis(x, st), 0, dur, 0.01, dur * 0.5), 900)


def gust(start, dur, f=2500):
    return env(lp(region(WIND, start, dur), f), 0.15, dur * 0.3, dur * 0.5)


def camel(i, start, dur, st=0.0):
    x = src('camel-groan/camel_0*.ogg', i)
    return cut(semis(x, st), start, dur, 0.01, min(0.2, dur * 0.4))


# ------------------------------------------------------------------------------------------------ commun

def commun(rng):
    # eclatement : le corps gele se brise (gros bris de glace + cascade d'eclats + bouffee de neige et souffle froid)
    x = layer((0, ice_break(2), 0), (0.03, cut(src('75-cc0-breaking-falling-hit-sfx/*/bfh1_glass_breaking_0*.ogg', 2), 0, 1.0), -5),
              (0.1, scatter(rng, 0.7, tinkles(rng), 20, -10, accel=0.3), 0), (0.0, cut(snow_step(1), 0, 0.2), -6),
              (0.05, gust(5.0, 0.9), -12))
    write('glace', 'eclatement', x, 'mort')


# ------------------------------------------------------------------------------------------------ Cervigel

def cervigel(rng):
    m = 'cervigel'
    # bois (2) : la ramure fend l'air et claque (bois sec + tintement de glace)
    for v in range(2):
        sw = hp(speed(src('swishes-sound-pack/*swish-%d.wav' % (6 + v * 3)), 0.8), 180)
        clack = layer((0, transient(cut(seg('37-hitspunches/hit.mp3', 12 + v * 5), 0, 0.15), 1.2), -3),
                      (0.005, cut(semis(src('bones-rattle/*%d.ogg' % (3 + v)), -3), 0, 0.09), -2))
        write(m, f'bois{v + 1}', layer((0, sw, -3), (0.12, clack, 0), (0.13, scatter(rng, 0.25, tinkles(rng), 22, -12), 0)), 'attaque')

    # grattement : le sabot racle la neige deux fois, souffle par les naseaux
    x = layer((0, cut(snow_step(0), 0, 0.25), 0), (0.08, cut(snow_step(2), 0, 0.2), -3), (0.15, env(hp(gust(12.0, 0.5, 5000), 600), 0.02, 0.1, 0.3), -8),
              (0.0, cut(semis(src('ghost-breath/*'), 3), 0, 0.5), -10))
    write(m, 'grattement', x, 'detail')

    # charge : brame bref, galop qui s'emballe dans la neige
    gallop = speed(cut(src('horse-trotting/Trot.ogg'), 1.0, 2.6), 1.7)
    x = layer((0, camel(0, 0.3, 0.6, 3), -2), (0.15, lp(gallop, 6000), -3), (0.2, scatter(rng, 1.0, [snow_step(k) for k in range(6)], 9, -6, accel=1.5), 0),
              (0.1, gust(20.0, 1.1, 3000), -12))
    write(m, 'charge', x, 'attaque')

    # choc (2) : percussion lourde, os qui encaissent, glace qui eclate
    for v in range(2):
        x = layer((0, transient(cut(seg('37-hitspunches/hit.mp3', 3 + v * 7), 0, 0.3), 1.5), 0),
                  (0.0, lowshelf_boost(cut(src('5-break-crunch-impacts/*', v), 0, 0.35)), -4),
                  (0.03, cut(ice_break(v), 0, 0.4), -6), (0.02, cut(snow_step(3 + v), 0, 0.2), -6))
        write(m, f'choc{v + 1}', x, 'impact')

    # cabre : cri aigu tire de la gorge (hennissement de cervide) et sabots qui grattent l'air
    x = layer((0, glide(camel(1, 0.0, 0.9, 4), 1.0, 1.15), 0), (0.05, doubler(camel(1, 0.0, 0.9, 6.5), rng, gain_db=-9), 0),
              (0.2, cut(snow_step(4), 0, 0.2), -9))
    write(m, 'cabre', x, 'voix')

    # pics : la glace craque sous terre puis jaillit (craquement inverse + bris + givre)
    x = layer((0, reverse(cut(ice_break(3), 0, 0.5)), -4), (0.25, ice_break(4), 0), (0.25, frost(0.6, -2), -6),
              (0.22, lp(cut(src('low-rumbling/*176033.mp3'), 3.0, 0.5, 0.01, 0.3), 400), -4))
    write(m, 'pics', x, 'impact')

    # brame : long cri rauque et grave qui roule, souffle de givre dessous
    b = cut(semis(src('camel-groan/camel_0*.ogg', 1), -3), 0.4, 1.7, 0.05, 0.4)
    x = layer((0, b, 0), (0.02, doubler(b, rng, voices=2, cents=25, gain_db=-8), 0), (0.3, frost(1.2, -5, 1), -12), (0.0, gust(30.0, 1.6, 2000), -14))
    write(m, 'brame', x, 'voix')

    # pas (4) : sabots dans la neige
    for v in range(4):
        write(m, f'pas{v + 1}', layer((0, snow_step(v * 2 + 1), 0), (0.0, cut(semis(src('bones-rattle/*%d.ogg' % v), -6), 0, 0.04), -14)), 'pas')

    # cri (2) : bramement bref et etrangle
    for v in range(2):
        write(m, f'cri{v + 1}', layer((0, camel(v, 0.2 + v * 0.6, 0.45, 5 + v), 0), (0.0, cut(snow_step(v), 0, 0.15), -10)), 'voix')

    # mort : long gemissement qui s'eteint pendant que le givre le gagne
    x = layer((0, glide(camel(1, 1.5, 1.6, 2), 1.0, 0.8), 0), (0.4, frost(1.4, -4, 1), -8), (0.6, scatter(rng, 1.0, tinkles(rng), 8, -14), 0))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : souffle par les naseaux, grognement de gorge discret
    for v in range(2):
        x = layer((0, cut(semis(src('ghost-breath/*'), 2 + v), 0, 0.7), 0), (0.25, camel(0, 1.8 + v, 0.35, -2), -8))
        write(m, f'ambiance{v + 1}', x, 'ambiance')


def lowshelf_boost(x):
    from engine import lowshelf
    return lowshelf(x, 160, 5)


MOBS = {'glace': commun, 'cervigel': cervigel}
