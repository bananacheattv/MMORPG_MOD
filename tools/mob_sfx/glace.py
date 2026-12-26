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


# ------------------------------------------------------------------------------------------------ Yetigel

def gorilla(name, st=0.0, start=0.0, dur=None):
    x = semis(src('gorilla-sounds/gorilla_%s.ogg' % name), st)
    return cut(x, start, dur if dur else 9.0, 0.01, 0.2)


def troll(i, start, dur, st=0.0):
    x = src('big-scary-troll-sounds/troll-roars*.ogg', i)
    return cut(semis(x, st), start, dur, 0.02, min(0.3, dur * 0.4))


def heavy_thud(i, gain=1.5):
    return layer((0, transient(cut(seg('37-hitspunches/hit.mp3', 2 + i * 6), 0, 0.35), gain), 0),
                 (0.0, lowshelf_boost(cut(src('5-break-crunch-impacts/*', i), 0, 0.4)), -3),
                 (0.01, lp(cut(src('low-rumbling/*176033.mp3'), 1.0 + i, 0.7, 0.005, 0.4), 300), -2))


def yetigel(rng):
    m = 'yetigel'
    # poings (2) : deux enormes poings qui s'abattent dans la neige tassee (coup sourd, neige qui gicle, glace qui craque)
    for v in range(2):
        x = layer((0, heavy_thud(v), 0), (0.0, cut(snow_step(v + 3), 0, 0.25), -2), (0.02, cut(ice_break(v + 1), 0, 0.35), -9),
                  (0.04, scatter(rng, 0.3, tinkles(rng), 14, -16), 0))
        write(m, f'poings{v + 1}', x, 'impact')

    # arrache : les mains plongent dans la neige, la glace craque puis cede d'un coup
    x = layer((0, cut(snow_step(5), 0, 0.25), 0), (0.08, cut(snow_step(6), 0, 0.25), -3), (0.18, reverse(cut(ice_break(5), 0, 0.35)), -6),
              (0.5, cut(ice_break(6), 0, 0.5), -2), (0.5, gorilla('grunt', -2, 0.2, 0.5), -6))
    write(m, 'arrache', x, 'attaque')

    # lancer : han d'effort et masse qui fend l'air
    sw = lp(speed(src('swishes-sound-pack/*swish-4.wav'), 0.55), 2500)
    x = layer((0, gorilla('snarl_02', -3, 0.0, 0.6), 0), (0.08, sw, -2), (0.1, gust(40.0, 0.7, 1800), -10))
    write(m, 'lancer', x, 'attaque')

    # fracas (2) : le bloc se fracasse au sol (gros bris de glace + cascade d'eclats + neige)
    for v in range(2):
        x = layer((0, ice_break(v + 2), 0), (0.0, heavy_thud(v + 2, 1.2), -5), (0.05, scatter(rng, 0.6, tinkles(rng, 10), 22, -10, accel=0.4), 0),
                  (0.0, cut(snow_step(v), 0, 0.2), -6))
        write(m, f'fracas{v + 1}', x, 'impact')

    # bond : appel d'air et neige projetee au decollage
    x = layer((0, cut(snow_step(7), 0, 0.25), 0), (0.02, heavy_thud(1, 1.0), -8), (0.05, lp(speed(src('air-whoosh/whoosh2_0.wav'), 0.7), 3000), -2),
              (0.0, gorilla('snarl_04', -4, 0.0, 0.5), -5))
    write(m, 'bond', x, 'attaque')

    # onde : le sol gele tremble (grondement grave, glace qui craque en anneau)
    x = layer((0, lp(cut(src('low-rumbling/*176033.mp3'), 5.0, 1.4, 0.005, 0.8), 500), 0),
              (0.0, heavy_thud(0, 1.3), -3), (0.1, scatter(rng, 0.9, [cut(ice_break(k), 0, 0.3) for k in range(4)], 6, -9), 0),
              (0.05, frost(1.0, -6), -10))
    write(m, 'onde', x, 'impact')

    # rugissement : gorille + troll graves, poitrail qui resonne
    x = layer((0, gorilla('roar', -3), 0), (0.03, troll(0, 0.3, 1.4, -4), -6), (0.0, doubler(gorilla('roar', -5), rng, voices=2, cents=20, gain_db=-9), 0),
              (0.2, gust(50.0, 1.2, 1500), -14))
    write(m, 'rugissement', x, 'voix')

    # pas (4) : pas lourds qui ecrasent la neige
    for v in range(4):
        x = layer((0, snow_step(v * 2), 0), (0.0, lp(cut(seg('37-hitspunches/hit.mp3', 20 + v), 0, 0.2), 500), -6))
        write(m, f'pas{v + 1}', x, 'pas')

    # cri (2) : grognement de douleur bref
    for v in range(2):
        write(m, f'cri{v + 1}', layer((0, gorilla('snarl_0%d' % (1 + v * 2), -2, 0.0, 0.7), 0), (0.0, cut(snow_step(v), 0, 0.15), -12)), 'voix')

    # mort : long rale qui s'eteint, chute lourde dans la neige, le givre crepite
    x = layer((0, glide(gorilla('grunt', -3, 0.0, 2.0), 1.0, 0.8), 0), (1.3, heavy_thud(3, 1.2), -3), (1.3, cut(snow_step(2), 0, 0.25), -4),
              (1.5, scatter(rng, 1.0, tinkles(rng), 8, -14), 0))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : grommellement de gorge, souffle
    for v in range(2):
        x = layer((0, gorilla('grunt', -2 - v, 0.5 + v * 1.2, 1.1), 0), (0.0, cut(semis(src('ghost-breath/*'), -2), 0, 0.8), -10))
        write(m, f'ambiance{v + 1}', x, 'ambiance')


def lowshelf_boost(x):
    from engine import lowshelf
    return lowshelf(x, 160, 5)


MOBS = {'glace': commun, 'cervigel': cervigel, 'yetigel': yetigel}


# ------------------------------------------------------------------------------------------------ Oursigel

def bear(i, st=0.0, start=0.0, dur=None):
    x = semis(src('bear-growls/bear_0%d.ogg' % (1 + i % 2)), st)
    return cut(x, start, dur if dur else 9.0, 0.01, 0.15)


def oursigel(rng):
    m = 'oursigel'
    # griffes (2) : patte qui fend l'air, griffes qui labourent (raclement + tintement de givre)
    for v in range(2):
        sw = hp(speed(src('swishes-sound-pack/*swish-%d.wav' % (2 + v * 5)), 0.75), 200)
        rake = cut(semis(src('medieval-sound-effects-weapon-textures/*', 3 + v), -4), 0, 0.25, 0.002, 0.15)
        x = layer((0, sw, -2), (0.08, rake, -4), (0.09, transient(cut(seg('37-hitspunches/hit.mp3', 8 + v * 4), 0, 0.2), 1.1), -4),
                  (0.1, scatter(rng, 0.2, tinkles(rng, 6), 24, -14), 0), (0.0, bear(v, 2, 0.1, 0.4), -10))
        write(m, f'griffes{v + 1}', x, 'attaque')

    # inspire : longue inspiration rauque, l'air froid siffle
    br = reverse(cut(semis(src('ghost-breath/*'), -4), 0, 0.9, 0.05, 0.3))
    x = layer((0, br, 0), (0.1, env(hp(gust(60.0, 0.8, 6000), 900), 0.4, 0.2, 0.2), -6), (0.0, bear(0, -6, 0.0, 0.8), -14))
    write(m, 'inspire', x, 'detail')

    # souffle : rugissement grave d'ours + troll, porte par une tempete de neige
    roar = layer((0, bear(0, -3), 0), (0.25, bear(1, -4), -2), (0.05, troll(1, 0.2, 1.3, -6), -6))
    x = layer((0, roar, 0), (0.0, doubler(bear(0, -5), rng, voices=2, cents=20, gain_db=-9), 0),
              (0.0, env(lp(region(WIND, 3.0, 1.2), 4500), 0.1, 0.6, 0.5), -2), (0.1, frost(1.1, -3), -6),
              (0.2, scatter(rng, 0.9, tinkles(rng, 8), 14, -16), 0))
    write(m, 'souffle', x, 'voix')

    # gratte : griffes qui raclent la glace deux fois
    x = layer((0, reverse(cut(ice_break(7), 0, 0.2)), -4), (0.0, cut(snow_step(4), 0, 0.2), -2), (0.14, cut(snow_step(5), 0, 0.2), -2),
              (0.16, cut(ice_break(8), 0, 0.25), -6))
    write(m, 'gratte', x, 'detail')

    # rafale : balayage puissant, gerbe de glacons qui sifflent
    sw = lp(speed(src('swishes-sound-pack/*swish-4.wav'), 0.6), 3000)
    whist = [hp(cut(speed(src('swishes-sound-pack/*swish-%d.wav' % k), 1.4), 0, 0.3), 1500) for k in (1, 3, 5, 8, 10)]
    x = layer((0, bear(1, -1, 0.0, 0.5), -4), (0.05, sw, 0), (0.1, scatter(rng, 0.25, whist, 22, -8), 0), (0.08, cut(ice_break(9), 0, 0.3), -8))
    write(m, 'rafale', x, 'attaque')

    # eclat (2) : un glacon se brise
    for v in range(2):
        x = layer((0, cut(ice_break(v + 4), 0, 0.35), 0), (0.0, scatter(rng, 0.25, tinkles(rng, 5), 30, -8), 0))
        write(m, f'eclat{v + 1}', x, 'impact')

    # grognement : menace sourde
    write(m, 'grognement', layer((0, bear(1, -4, 0.0, 1.0), 0), (0.0, doubler(bear(1, -6, 0.0, 1.0), rng, gain_db=-10), 0)), 'voix')

    # pas (4) : pattes lourdes et larges dans la neige
    for v in range(4):
        x = layer((0, snow_step(v * 2 + 1), 0), (0.0, lp(cut(seg('37-hitspunches/hit.mp3', 24 + v), 0, 0.15), 400), -9))
        write(m, f'pas{v + 1}', x, 'pas')

    # cri (2) : grognement de douleur
    for v in range(2):
        write(m, f'cri{v + 1}', layer((0, bear(v, 1 + v, 0.0, 0.6), 0), (0.0, cut(snow_step(v), 0, 0.15), -12)), 'voix')

    # mort : long rale grave, chute lourde, le givre crepite
    x = layer((0, glide(bear(0, -2), 1.0, 0.75), 0), (0.25, glide(bear(1, -4), 1.0, 0.7), -4), (1.1, heavy_thud(1, 1.1), -4),
              (1.1, cut(snow_step(3), 0, 0.25), -4), (1.3, scatter(rng, 1.0, tinkles(rng), 8, -14), 0))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : reniflements dans la neige
    for v in range(2):
        sn = [cut(semis(src('ghost-breath/*'), 6 + k), 0.1 * k, 0.15, 0.005, 0.08) for k in range(3)]
        x = layer((0, scatter(rng, 0.6, sn, 6, -2), 0), (0.5, bear(v, -3, 0.5, 0.5), -12))
        write(m, f'ambiance{v + 1}', x, 'ambiance')


MOBS['oursigel'] = oursigel


# ------------------------------------------------------------------------------------------------ Hermigel

RASPY = 'small-dino-raspy-calls/small_dino_raspy_calls.mp3'


def squeak(i, st=4.0, dur=0.35):
    x = semis(src('bat-screeches/bat_0%d.ogg' % (1 + i % 3)), st - 9)
    return cut(x, 0.0, dur, 0.005, dur * 0.4)


def rasp(start, dur, st=3.0):
    return cut(semis(region(RASPY, start, dur), st), 0, dur, 0.01, dur * 0.4)


def hermigel(rng):
    m = 'hermigel'
    # morsure (2) : petit claquement sec de machoires + feulement bref
    for v in range(2):
        snap = layer((0, transient(cut(seg('37-hitspunches/hit.mp3', 14 + v * 3), 0, 0.12), 1.4), -4),
                     (0.0, cut(semis(src('bones-rattle/*%d.ogg' % (1 + v)), 4), 0, 0.06), -4))
        x = layer((0, rasp(0.4 + v * 1.1, 0.3, 5), -4), (0.12, snap, 0), (0.13, scatter(rng, 0.15, tinkles(rng, 4), 30, -14), 0))
        write(m, f'morsure{v + 1}', x, 'attaque')

    # plonge : la neige avale l'hermine d'un coup
    x = layer((0, cut(snow_step(1), 0, 0.25), 0), (0.06, cut(snow_step(3), 0, 0.2), -2), (0.0, lp(speed(src('air-whoosh/whoosh2_0.wav'), 1.2), 4000), -8))
    write(m, 'plonge', x, 'attaque')

    # creuse : grattement etouffe qui file sous la neige
    steps = [lp(cut(snow_step(k), 0, 0.12), 1600) for k in range(8)]
    write(m, 'creuse', layer((0, scatter(rng, 1.0, steps, 14, -2), 0)), 'detail')

    # surgit : explosion de neige, cri aigu
    x = layer((0, cut(ice_break(10), 0, 0.4), -4), (0.0, heavy_thud(2, 0.8), -8), (0.0, cut(snow_step(2), 0, 0.25), 0),
              (0.02, squeak(0, 6, 0.4), -2), (0.05, scatter(rng, 0.5, tinkles(rng, 8), 24, -10), 0))
    write(m, 'surgit', x, 'impact')

    # vrille : sifflement tournoyant (souffles en rafale, de plus en plus aigus)
    whs = [hp(cut(speed(src('swishes-sound-pack/*swish-%d.wav' % k), 1.3 + 0.1 * j), 0, 0.2), 600) for j, k in enumerate((1, 3, 5, 7, 9, 2))]
    x = layer((0, scatter(rng, 0.5, whs, 12, -2, accel=1.5), 0), (0.0, frost(0.6, 3), -10))
    write(m, 'vrille', x, 'attaque')

    # entaille (2) : griffes qui tranchent + givre
    for v in range(2):
        x = layer((0, cut(semis(src('medieval-sound-effects-weapon-textures/*'), 3 + v * 2), 0.4 + v, 0.2, 0.002, 0.1), 0),
                  (0.0, transient(cut(seg('37-hitspunches/hit.mp3', 30 + v), 0, 0.1), 1.2), -6), (0.02, scatter(rng, 0.2, tinkles(rng, 5), 30, -10), 0))
        write(m, f'entaille{v + 1}', x, 'impact')

    # feulement : sifflement rauque de mustelide
    write(m, 'feulement', layer((0, rasp(2.0, 0.6, 2), 0), (0.0, hp(cut(semis(src('ghost-breath/*'), 7), 0, 0.5), 1500), -8)), 'voix')

    # pas (4) : petites pattes legeres
    for v in range(4):
        write(m, f'pas{v + 1}', layer((0, hp(cut(snow_step(v * 2), 0, 0.12), 400), 0)), 'pas')

    # cri (2) : glapissement
    for v in range(2):
        write(m, f'cri{v + 1}', layer((0, squeak(v + 1, 5 + v, 0.3), 0), (0.0, rasp(3.0 + v, 0.2, 6), -6)), 'voix')

    # mort : long glapissement qui retombe, le givre crepite
    x = layer((0, glide(squeak(2, 3, 0.7), 1.0, 0.7), 0), (0.3, rasp(4.0, 0.5, 0), -6), (0.6, scatter(rng, 0.8, tinkles(rng), 8, -14), 0))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : couinements et reniflements
    for v in range(2):
        x = layer((0, squeak(v, 8, 0.15), -2), (0.25, squeak(v + 1, 9, 0.12), -4), (0.4, cut(semis(src('ghost-breath/*'), 9), 0, 0.25), -10))
        write(m, f'ambiance{v + 1}', x, 'ambiance')


MOBS['hermigel'] = hermigel


# ------------------------------------------------------------------------------------------------ Harfangel

OWL = 'birdcricketfrog-and-mosquito-sounds/birdNight.ogg'
FLAPS = 'large-wings-flap/wings_flap_large/wings_flap_large.flac'


def hoot(st=-15.0, dur=0.6):
    """Hululement : cri d'oiseau de nuit reel descendu d'une octave et plus, adouci (ton rond de chouette)."""
    x = semis(src(OWL), st)
    return lp(cut(x, 0.0, dur, 0.03, dur * 0.45), 2200)


def screech(i=0, st=0.0, dur=0.6):
    """Cri de rapace : imitation de vautour reelle, eclaircie."""
    x = semis(src('vulture-imitation/vulture-1.wav'), st)
    return hp(cut(x, 0.05 + i * 0.25, dur, 0.01, dur * 0.4), 500)


def harfangel(rng):
    m = 'harfangel'
    # battement (4) : grandes ailes feutrees (vol silencieux : battement etouffe, peu de claquement)
    for v in range(4):
        x = lp(hit(FLAPS, v, maxlen=0.45, delta=0.1), 2600)
        write(m, f'battement{v + 1}', layer((0, x, 0), (0.02, cut(snow_step(v), 0, 0.08), -20)), 'detail')

    # hululement (2) : deux notes graves, la seconde plus longue
    for v in range(2):
        x = layer((0, hoot(-15 - v, 0.35), 0), (0.45, hoot(-16 - v, 0.6), -1), (0.3, lp(gust(2.0 + v, 0.6), 800), -22))
        write(m, f'hululement{v + 1}', x, 'voix')

    # pique : l'air siffle sur les ailes repliees, de plus en plus fort
    x = layer((0, env(hp(region(WIND, 8.0, 0.9), 700), 0.6, 0.15, 0.15), -2), (0.0, glide(speed(src('air-whoosh/whoosh2_0.wav'), 0.85), 0.9, 1.25), 0),
              (0.25, screech(0, 2, 0.45), -8))
    write(m, 'pique', x, 'attaque')

    # serres (2) : impact sec + glace qui craque sous les griffes
    for v in range(2):
        x = layer((0, transient(cut(seg('37-hitspunches/hit.mp3', 8 + v * 5), 0, 0.15), 1.5), 0), (0.0, cut(ice_break(4 + v * 3), 0, 0.35), -6),
                  (0.0, cut(snow_step(5 + v), 0, 0.2), -4), (0.03, scatter(rng, 0.3, tinkles(rng, 6), 25, -10), 0))
        write(m, f'serres{v + 1}', x, 'impact')

    # bourrasque : deux ailes qui claquent l'air + rafale de vent chargee de neige
    x = layer((0, lp(hit(FLAPS, 6, maxlen=0.5, delta=0.1), 3200), 2), (0.05, env(region('short-wind-sound/short wind sound.wav', 0.6, 1.4), 0.08, 0.5, 0.8), 0),
              (0.1, env(lp(region('wind-whoosh-loop/wind woosh loop.ogg', 1.0, 1.2), 3000), 0.1, 0.3, 0.7), -4),
              (0.15, scatter(rng, 0.8, [lp(cut(snow_step(k), 0, 0.1), 2500) for k in range(6)], 18, -14), 0), (0.2, frost(0.7, 2), -12))
    write(m, 'bourrasque', x, 'attaque')

    # regard : scintillement glace qui monte (sort reel, glisse vers l'aigu) sous un hululement tres grave
    x = layer((0, glide(frost(1.0, -2, 0), 0.8, 1.3), -2), (0.0, glide(hp(cut(src('teleport-spell/teleport.wav'), 0, 0.9, 0.2, 0.3), 400), 0.9, 1.2), -8),
              (0.05, hoot(-22, 0.7), -6), (0.55, cut(src('portal-sound/porta.ogg'), 0, 0.5, 0.01, 0.2), -6))
    write(m, 'regard', x, 'attaque')

    # gel : la glace se referme d'un coup sur la victime
    x = layer((0, cut(src('freeze-spell-0/freeze.wav'), 0, 0.8, 0.005, 0.4), 0), (0.0, cut(ice_break(8), 0, 0.3), -6),
              (0.05, scatter(rng, 0.4, tinkles(rng, 8), 30, -12, accel=0.4), 0))
    write(m, 'gel', x, 'impact')

    # cri (2) : cri strident de rapace
    for v in range(2):
        write(m, f'cri{v + 1}', layer((0, screech(v, 3 + v, 0.4), 0), (0.0, lp(hit(FLAPS, 2 + v, maxlen=0.3), 2500), -10)), 'voix')

    # mort : long cri qui retombe, chute dans la neige, la glace se fendille
    x = layer((0, glide(screech(1, 1, 0.9), 1.0, 0.75), 0), (0.5, lp(hit(FLAPS, 8, maxlen=0.5), 2000), -6), (0.9, heavy_thud(1, 0.9), -6),
              (0.9, cut(snow_step(2), 0, 0.3), -2), (1.0, scatter(rng, 0.8, tinkles(rng), 8, -14), 0))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : hululement doux et lointain
    for v in range(2):
        write(m, f'ambiance{v + 1}', layer((0, hoot(-14 - 2 * v, 0.45), 0), (0.6, hoot(-15 - 2 * v, 0.3), -4)), 'ambiance')


MOBS['harfangel'] = harfangel


# ------------------------------------------------------------------------------------------------ Borealis (boss)

TREX = 't-rex-calls/t-rex_calls.mp3'


def trumpet(rng, i=0, dur=1.2, st=0.0):
    """Barrissement : cri de rapace reel (imitation de vautour) descendu et nasalise, double d'un appel de grand reptile
    pour la masse, epaissi (colosse) ; attaque cuivree, fin qui retombe."""
    nasal = hp(lp(semis(src('vulture-imitation/vulture-1.wav'), -6 + st), 4200), 350)
    nasal = cut(glide(nasal, 1.0, 0.85), 0.05 + 0.15 * i, dur, 0.02, dur * 0.35)
    mass = cut(semis(seg(TREX, 2 + i), -3 + st), 0, dur, 0.03, dur * 0.4)
    return doubler(layer((0, nasal, 0), (0.0, mass, -5), (0.0, lp(troll(i, 0.2, dur, -2 + st), 900), -9)), rng, voices=3, cents=22, gain_db=-4)


def borealis(rng):
    m = 'borealis'
    # eveil : la glace craque autour du colosse, souffle profond, puis le barrissement
    x = layer((0, cut(ice_break(1), 0, 0.8), -2), (0.2, scatter(rng, 1.0, tinkles(rng, 10), 12, -12), 0), (0.6, lp(troll(1, 0.0, 1.4, -6), 700), -4),
              (1.6, trumpet(rng, 0, 1.4, -1), 0), (0.0, lp(region('low-rumbling/*176033.mp3', 2.0, 3.0), 250), -8))
    write(m, 'eveil', x, 'voix')

    # barrissement (2)
    for v in range(2):
        write(m, f'barrissement{v + 1}', layer((0, trumpet(rng, v, 1.3, v * 1.0), 0), (0.0, lp(gust(3.0 + v, 1.0), 1500), -16)), 'voix')

    # defenses : deux defenses de glace qui fendent l'air, choc sourd
    x = layer((0, lp(speed(src('swishes-sound-pack/*swish-8.wav'), 0.55), 2500), 0), (0.05, lp(speed(src('swishes-sound-pack/*swish-4.wav'), 0.6), 2500), -3),
              (0.3, heavy_thud(0, 1.2), -4), (0.3, cut(ice_break(5), 0, 0.4), -8))
    write(m, 'defenses', x, 'attaque')

    # fracas (2) : le sol gele se fend sous le poids
    for v in range(2):
        x = layer((0, heavy_thud(v, 1.8), 0), (0.0, cut(ice_break(2 + v * 4), 0, 1.0), -2), (0.05, lp(cut(src('5-break-crunch-impacts/*', 2 + v), 0, 0.6), 1800), -4),
                  (0.1, scatter(rng, 0.9, tinkles(rng, 10), 16, -10), 0), (0.0, lp(region('low-rumbling/*176033.mp3', 4.0 + v, 1.4), 200), -6))
        write(m, f'fracas{v + 1}', x, 'impact')

    # souffle : blizzard qui deferle
    x = layer((0, env(region('wind-whoosh-loop/wind woosh loop.ogg', 0.5, 1.8), 0.1, 0.8, 0.9), 0), (0.0, env(region('short-wind-sound/short wind sound.wav', 1.0, 1.6), 0.05, 0.6, 0.9), -2),
              (0.1, frost(1.2, -3), -6), (0.2, scatter(rng, 1.2, [lp(cut(snow_step(k), 0, 0.1), 2500) for k in range(8)], 14, -14), 0))
    write(m, 'souffle', x, 'attaque')

    # charge : galop colossal + rugissement court
    steps = [heavy_thud(k % 2, 1.1) for k in range(6)]
    x = layer((0, scatter(rng, 1.2, steps, 5.5, -2, accel=1.4), 0), (0.0, lp(troll(0, 1.0, 0.8, -4), 1200), -4), (0.1, lp(gust(1.0, 1.2), 1200), -10))
    write(m, 'charge', x, 'attaque')

    # grele : les cristaux crepitent et se detachent
    x = layer((0, glide(frost(0.9, -4, 1), 0.8, 1.2), 0), (0.3, scatter(rng, 0.7, tinkles(rng, 12), 26, -8, accel=1.6), 0), (0.7, cut(ice_break(9), 0, 0.5), -4))
    write(m, 'grele', x, 'attaque')

    # bloc (3) : bloc de glace qui s'ecrase
    for v in range(3):
        x = layer((0, heavy_thud(v % 2, 1.2), 0), (0.0, cut(ice_break(3 + v * 2), 0, 0.7), -2), (0.05, scatter(rng, 0.5, tinkles(rng, 8), 22, -12), 0))
        write(m, f'bloc{v + 1}', x, 'impact')

    # hiver : tout le sol se fend en etoile, grondement, vent glace
    x = layer((0, heavy_thud(0, 2.0), 2), (0.02, heavy_thud(1, 1.6), 0), (0.0, cut(ice_break(0), 0, 1.4), 0), (0.1, cut(ice_break(6), 0, 1.0), -3),
              (0.1, scatter(rng, 1.6, tinkles(rng, 14), 18, -8), 0), (0.0, lp(region('low-rumbling/*176033.mp3', 6.0, 2.4), 220), -2),
              (0.3, env(region('wind-whoosh-loop/wind woosh loop.ogg', 2.0, 1.8), 0.2, 0.6, 1.0), -6), (0.2, frost(1.4, -5), -6))
    write(m, 'hiver', x, 'impact')

    # pas (4) : pas colossal dans la neige tassee
    for v in range(4):
        x = layer((0, lp(heavy_thud(v % 2, 0.9), 900), 0), (0.0, lp(cut(snow_step(v), 0, 0.3), 2400), -2))
        write(m, f'pas{v + 1}', x, 'pas')

    # cri (2) : grondement de douleur, bref barrissement etouffe
    for v in range(2):
        write(m, f'cri{v + 1}', layer((0, lp(troll(v, 2.0 + v, 0.6, -5), 1500), 0), (0.1, lp(trumpet(rng, v, 0.4, -2), 2600), -6)), 'voix')

    # mort : long barrissement qui s'eteint, chute colossale, la glace se fige
    x = layer((0, glide(trumpet(rng, 1, 1.8, -2), 1.0, 0.7), 0), (1.6, heavy_thud(0, 2.0), 0), (1.65, heavy_thud(1, 1.6), -2), (1.6, cut(ice_break(4), 0, 1.0), -3),
              (1.8, scatter(rng, 1.5, tinkles(rng, 12), 10, -12), 0))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : souffle bruyant par la trompe, grondement de gorge
    for v in range(2):
        x = layer((0, lp(troll(v, 4.0 + v * 1.5, 0.9, -7), 900), 0), (0.3, hp(cut(semis(src('ghost-breath/*'), -4), 0, 0.7), 300), -8))
        write(m, f'ambiance{v + 1}', x, 'ambiance')


MOBS['borealis'] = borealis
