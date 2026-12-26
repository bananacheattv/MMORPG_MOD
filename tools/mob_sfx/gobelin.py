# -*- coding: utf-8 -*-
"""Sons de la famille des gobelins : Gobelin cogneur (massue) et Gobelin surineur (dagues).

Voix : vraies voix de gobelin enregistrees (goblins-sound-pack) et voix d'ogre / de monstre (rpg-sound-pack), transposees
selon le gabarit (cogneur plus grave et massif, surineur plus aigu et nerveux). Armes : vrais souffles, lames, bois, terre.
"""
import numpy as np  # noqa: F401

from engine import (cut, doubler, env, glide, hp, layer, lowshelf, lp, region, sat, scatter, seg, semis, speed, src, swell,  # noqa: F401
                    transient, tremolo, write)

GOB = 'goblins-sound-pack/*/'
RPG = 'rpg-sound-pack/*/'
RPG50 = '50-rpg-sound-effects/*/'
SWORD = '20-sword-sound-effects-attacks-and-clashes/*/'
BFH = '75-cc0-breaking-falling-hit-sfx/*/'
SFX2 = '100-cc0-sfx-2/*/'


def gob(i, st=0.0):
    return semis(src(GOB + 'goblin-%d.wav' % (1 + i % 15)), st)


def swish(i, rate=1.0):
    return hp(speed(src('swishes-sound-pack/*swish-%d.wav' % (1 + i % 13)), rate), 150)


def pebbles(rng, dur, rate=14, g=-8, start=0.0):
    stones = [cut(semis(src('80-cc0-rpg-sfx/*item_stone_0%d.ogg' % k), rng.uniform(-3, 2)), 0, 0.2) for k in (2, 3, 4)]
    return scatter(rng, dur, stones, rate, g, start=start, accel=0.4)


def body_thud(st=-3.0):
    return lowshelf(lp(semis(src('80-cc0-creture-sfx-2/*/stomp_01.ogg'), st), 1200), 90, 5)


# ------------------------------------------------------------------------------------------------ Gobelin cogneur

def gobelin_cogneur(rng):
    m = 'gobelin_cogneur'
    # coup (0,9 s) : grognement d'effort, la massue fend l'air lourdement
    x = layer((0, sat(gob(3, -3), 1.4), 0), (0.25, swish(12, 0.62), -1), (0.3, lp(speed(src(RPG + 'swing.wav'), 0.6), 3000), -6))
    write(m, 'coup', x, 'attaque')

    # impact (2) : bois de la massue sur la terre + cailloux
    for v in range(2):
        x = layer((0, body_thud(-2 - v), 0), (0, cut(src('80-cc0-rpg-sfx/*wood_0%d.ogg' % (3 + v * 2)), 0, 0.3), -4),
                  (0.01, cut(src(BFH + 'bfh1_rock_hit_01.ogg'), 0, 0.4), -6), (0.05, pebbles(rng, 0.4), 0))
        write(m, f'impact{v + 1}', x, 'impact')

    # tourbillon (1,2 s) : deux souffles circulaires de la massue + cri de guerre
    x = layer((0, swish(9, 0.7), 0), (0.38, swish(4, 0.68), -1), (0.05, sat(gob(12, -2), 1.3), -3), (0.75, swish(7, 0.75), -4))
    write(m, 'tourbillon', x, 'attaque')

    # bond (0,9 s) : cri aigu qui monte + appel d'air
    x = layer((0, glide(gob(15, -1), 0.95, 1.1), 0), (0.15, swish(2, 0.55), -5), (0.05, cut(src(RPG50 + 'cloth1.ogg'), 0, 0.4), -10))
    write(m, 'bond', x, 'attaque')

    # atterrissage (1,5 s) : gros boum, eboulis, grondement
    boom = layer((0, body_thud(-5), 0), (0, src('deep-bone-crackbreak-sfx/*Deep Break 6.wav'), -6), (0.01, src(BFH + 'bfh1_rock_falling_04.ogg'), -5))
    rumble = env(lp(semis(src(BFH + 'bfh1_rock_falling_05.ogg'), -10), 300), 0.05, 0.3, 0.8)
    write(m, 'atterrissage', layer((0, boom, 0), (0.05, pebbles(rng, 0.9, 10), 0), (0.02, rumble, -2)), 'impact', wet_db=-7)

    # cri (2), mort, ambiance (ricanements, grognements)
    for v in range(2):
        write(m, f'cri{v + 1}', sat(gob(5 + v * 5, -4), 1.3), 'voix')
    death = env(glide(semis(src(RPG + 'ogre3.wav'), 1), 1.0, 0.8), 0.01, 0.35, 0.5)
    write(m, 'mort', layer((0, death, 0), (0.1, gob(9, -5), -6), (0.75, body_thud(-4), -3), (0.78, pebbles(rng, 0.3, 10, -12), 0)), 'mort')
    for v in range(2):
        x = gob(12, -3) if v == 0 else layer((0, lp(semis(src(RPG + 'ogre%d.wav' % (1 + v)), 2), 3500), 0), (0.45, gob(1, -3), -6))
        write(m, f'ambiance{v + 1}', x, 'ambiance')


# ------------------------------------------------------------------------------------------------ Gobelin surineur

def gobelin_surineur(rng):
    m = 'gobelin_surineur'
    # lancer (0,8 s) : souffle d'effort + 5 dagues qui sifflent
    knives = layer(*[(0.08 + k * rng.uniform(0.07, 0.1), hp(speed(src(RPG + 'swing%s.wav' % ('', '2', '3')[k % 3]), rng.uniform(1.2, 1.5)), 900), -2 - k)
                     for k in range(5)])
    write(m, 'lancer', layer((0, gob(6, 1), -4), (0, knives, 0)), 'attaque')

    # impact (2) : la lame se plante (claquement metallique + vibration)
    for v in range(2):
        x = layer((0, cut(src('80-cc0-rpg-sfx/*blade_0%d.ogg' % (2 + v)), 0, 0.35), 0), (0, cut(src(SFX2 + 'sfx100v2_wood_hit_0%d.ogg' % (1 + v)), 0, 0.25), -5),
                  (0.01, env(cut(src(RPG + 'metal-ringing.wav'), 0, 0.45), 0.002, 0.05, 0.35), -14))
        write(m, f'impact{v + 1}', x, 'impact')

    # ruee (0,7 s) : souffle aigu et rapide
    write(m, 'ruee', layer((0, swish(0, 1.25), 0), (0.05, glide(hp(region('air-whoosh/*whoosh2_0.wav', 2.0, 0.5), 800), 0.9, 1.3), -6)), 'attaque')

    # entaille (0,66 s) : deux lames qui tranchent
    x = layer((0, src(RPG50 + 'knifeSlice.ogg'), 0), (0.14, src(RPG50 + 'knifeSlice2.ogg'), -1), (0.02, cut(src(SWORD + 'sword.6.ogg'), 0, 0.4), -9))
    write(m, 'entaille', x, 'attaque')

    # fumee (1,8 s) : pouf sourd puis la fumee qui s'etale en chuintant
    pof = layer((0, lp(semis(src('25-cc0-mud-sfx/*/mud_03.ogg'), -8), 400), 0), (0, lp(src(SFX2 + 'sfx100v2_air_01.ogg'), 2500), -2))
    hiss = env(lp(src('steam-release-sounds/*Marker #2.wav'), 5000), 0.08, 0.5, 1.0)
    write(m, 'fumee', layer((0, pof, 0), (0.05, hiss, -9), (0.1, env(lp(region('wind-whoosh-loop/*wind woosh loop.ogg', 3.0, 1.5), 2000), 0.2, 0.4, 0.8), -12)), 'attaque')

    # surprise (0,8 s) : ricanement court et proche (dans le dos)
    write(m, 'surprise', layer((0, gob(3, 2), 0), (0.0, cut(src(RPG50 + 'drawKnife1.ogg'), 0, 0.35), -8)), 'voix', room=None)

    # cri (2), mort, ambiance
    for v in range(2):
        write(m, f'cri{v + 1}', gob(7 + v * 6, 1), 'voix')
    death = env(glide(gob(4, 1), 1.0, 0.75), 0.01, 0.35, 0.45)
    write(m, 'mort', layer((0, death, 0), (0.6, body_thud(0), -6), (0.65, cut(src('80-cc0-rpg-sfx/*blade_01.ogg'), 0, 0.3), -9)), 'mort')
    for v in range(2):
        x = gob(15 if v == 0 else 9, 2) if v == 0 else layer((0, gob(9, 2), 0), (0.3, cut(src(RPG50 + 'handleSmallLeather2.ogg'), 0, 0.3), -10))
        write(m, f'ambiance{v + 1}', x, 'ambiance')


# ------------------------------------------------------------------------------------------------ Gobelin archer

def gobelin_archer(rng):
    from desert import arrow_fly, arrow_hit, bow_release
    m = 'gobelin_archer'
    # bander (0,9 s) : l'arc grince en se tendant, friction de la corde qui monte
    x = layer((0, swell(semis(src(RPG50 + 'creak2.ogg'), 1), 0.7), 0), (0.05, cut(src(RPG50 + 'handleSmallLeather.ogg'), 0, 0.3), -9),
              (0.3, gob(14, 2), -12))
    write(m, 'bander', x, 'charge')

    # tir (2) : claquement de corde + fleche qui siffle en partant
    for v in range(2):
        write(m, f'tir{v + 1}', layer((0, bow_release(rng, v), 0), (0.03, arrow_fly(rng, False, 0.55), -6)), 'attaque')

    # impact (2) : la fleche se plante (bois et terre), vibration du fut
    for v in range(2):
        x = layer((0, arrow_hit(rng, v + 1), 0), (0.01, env(cut(semis(src('80-cc0-rpg-sfx/*wood_04.ogg'), 3), 0, 0.3), 0.002, 0.04, 0.25), -10))
        write(m, f'impact{v + 1}', x, 'impact')

    # pluie (1,1 s) : nuee de sifflements qui tombent, puis la grele de fleches
    whist = layer(*[(k * 0.07, arrow_fly(rng, False, 0.55), -5 - k) for k in range(5)])
    hail = scatter(rng, 0.45, [arrow_hit(rng, k) for k in range(3)], 16, -6, start=0.55)
    write(m, 'pluie', layer((0, whist, 0), (0, hail, 0)), 'attaque')

    # saut (0,7 s) : petit cri d'effort + souffle du saut en arriere
    write(m, 'saut', layer((0, gob(10, 2), 0), (0.05, swish(5, 0.9), -5), (0.0, cut(src(RPG50 + 'cloth2.ogg'), 0, 0.35), -10)), 'attaque')

    # entrave (1,2 s) : la fleche entravante : lacher, givre qui craque et se fige autour de la cible
    frost = layer((0, src(BFH + 'bfh1_glass_breaking_04.ogg'), 0), (0.05, cut(semis(src('100-cc0-sfx/*/glass_02.ogg'), -3), 0, 0.6), -6))
    creak = env(semis(src('different-steps-on-wood-stone-leaves-gravel-and-mud/*/stone01.ogg'), -6), 0.002, 0.1, 0.4)
    write(m, 'entrave', layer((0, bow_release(rng, 1), 0), (0.25, frost, -2), (0.28, creak, -8), (0.3, env(semis(src(RPG + 'metal-ringing.wav'), -5), 0.01, 0.2, 0.6), -16)), 'attaque')

    # cri (2), mort, ambiance
    for v in range(2):
        write(m, f'cri{v + 1}', cut(gob(2 + v * 9, 0.5), 0, 0.55, 0.003, 0.15), 'voix')
    death = env(glide(gob(3, 0), 1.0, 0.75), 0.01, 0.35, 0.45)
    write(m, 'mort', layer((0, death, 0), (0.55, body_thud(-1), -6), (0.6, cut(src('80-cc0-rpg-sfx/*wood_02.ogg'), 0, 0.25), -8)), 'mort')
    for v in range(2):
        x = layer((0, gob(13 if v == 0 else 8, 0.5), 0), (0.35, cut(src(RPG50 + 'creak3.ogg'), 0, 0.3), -14))
        write(m, f'ambiance{v + 1}', x, 'ambiance')


# ------------------------------------------------------------------------------------------------ Gobelin chaman

ELEC = 'electricity-game-sound-pack/*'


def zap(i, st=0.0):
    """Decharge electrique reelle (arc, etincelle)."""
    x = [src('electricity-sound-effects-0/*spark.wav'), src(ELEC + 'hit.wav'), src(ELEC + 'shieldhit.wav'), src(ELEC + 'groundhit.wav')][i % 4]
    return semis(x, st)


def crackle(dur, start=0.0):
    x = src(ELEC + 'crackleelectricityloop.wav')
    reps = int(dur / max(0.1, len(x) / 44100)) + 1
    import numpy as _np
    return cut(_np.tile(x, reps), start, dur, 0.02, 0.05)


def thunder(rng, dur=1.7):
    """Coup de tonnerre reel (orage enregistre) : craquement proche puis roulement."""
    roll = cut(region('rain-long-thunder/*rain-thunder.ogg', 22.0, dur + 0.3), 0, dur, 0.002, 0.5)
    crack = src(SFX2 + 'sfx100v2_thunder_01.ogg')
    return layer((0, hp(crack, 60), 0), (0.05, lowshelf(roll, 120, 4), -3))


def gobelin_chaman(rng):
    m = 'gobelin_chaman'
    # incantation (2) : psalmodie nasillarde chevrotante + crepitement qui monte dans le baton
    for v in range(2):
        chant_ = layer((0, gob(11 + v, -1), 0), (0.25, gob(2 + v * 2, -1.5), -2), (0.55, gob(14, -1), -4))
        x = layer((0, tremolo(chant_, 6.5, 0.25, rng), 0), (0.2, swell(crackle(0.9), 0.8), -12))
        write(m, f'incantation{v + 1}', x, 'charge')

    # eclair (1,7 s) : la foudre tombe sur la zone marquee (tonnerre reel + arc electrique)
    write(m, 'eclair', env(layer((0, zap(1, -2), 0), (0.02, thunder(rng, 1.6), -1)), 0.001, 0.5, 1.2)[:int(1.8 * 44100)], 'impact', wet_db=-6)

    # totem : le totem de bois est plante, puis bourdonnement electrique qui monte
    hum = swell(lp(region('electric-buzz/*buzz.ogg', 0.0, 1.0), 3000), 0.8)
    x = layer((0, cut(src('80-cc0-rpg-sfx/*wood_05.ogg'), 0, 0.3), 0), (0, body_thud(-1), -4), (0.1, hum, -10), (0.5, crackle(0.6), -14))
    write(m, 'totem', x, 'attaque')

    # decharge (2) : arc electrique bref
    for v in range(2):
        write(m, f'decharge{v + 1}', layer((0, env(zap(v * 2, 0), 0.001, 0.1, 0.35), 0), (0.01, cut(crackle(0.3), 0, 0.25), -8)), 'impact')

    # orbe : l'orbe part en vrombissant et crepite
    whirr = glide(lp(region('electric-buzz/*buzz.ogg', 0.2, 0.9), 4000), 0.9, 1.25)
    write(m, 'orbe', layer((0, env(whirr, 0.02, 0.3, 0.4), 0), (0, cut(crackle(0.7), 0, 0.7), -8), (0, zap(0, 3), -6)), 'attaque')

    # explosion : l'orbe eclate (decharge + souffle)
    x = layer((0, zap(3, -1), 0), (0, env(lp(semis(src(ELEC + 'deathboom.wav'), -2), 5000), 0.001, 0.15, 0.6), -3), (0.02, cut(crackle(0.5), 0, 0.5), -10))
    write(m, 'explosion', x[:int(0.95 * 44100)], 'impact')

    # cri (2), mort, ambiance (marmonnements)
    for v in range(2):
        write(m, f'cri{v + 1}', cut(gob(5 + v * 3, 0.5), 0, 0.5, 0.003, 0.15), 'voix')
    death = env(glide(gob(12, 0), 1.0, 0.7), 0.01, 0.4, 0.5)
    write(m, 'mort', layer((0, death, 0), (0.2, cut(zap(0, -3), 0, 0.2), -10), (0.9, cut(src('80-cc0-rpg-sfx/*wood_01.ogg'), 0, 0.3), -6),
                           (0.92, body_thud(0), -8)), 'mort')
    for v in range(2):
        x = layer((0, lp(tremolo(gob(14 if v == 0 else 4, -1.5), 6, 0.2, rng), 3500), 0), (0.4, cut(crackle(0.4), 0, 0.4), -18))
        write(m, f'ambiance{v + 1}', x, 'ambiance')


MOBS = {'gobelin_cogneur': gobelin_cogneur, 'gobelin_surineur': gobelin_surineur, 'gobelin_archer': gobelin_archer, 'gobelin_chaman': gobelin_chaman}
