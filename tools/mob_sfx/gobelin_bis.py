# -*- coding: utf-8 -*-
"""Sons de la famille des gobelins (suite) : Gobelin artificier (bombes, fioles) et Chef de guerre gobelin (boss).

Meme methode que gobelin.py : vraies voix de gobelin (goblins-sound-pack) et de monstre, explosions, feu, verre, metal et
terre enregistres (CC0), transposes et superposes. Le chef de guerre a une voix tres grave (gobelin + rugissements de
monstre ralentis), une hache lourde (metal + souffle grave) et un cor de guerre (rugissement profond filtre en cuivre)."""
import numpy as np  # noqa: F401

from engine import (bp, cut, env, glide, hp, layer, lowshelf, lp, peak, region, sat, scatter, semis, seg, speed, src, swell, write)
from gobelin import BFH, GOB, RPG, RPG50, SFX2, SWORD, body_thud, gob, pebbles, swish  # noqa: F401

FIRE = '80-cc0-rpg-sfx/*spell_fire_0%d.ogg'
ROAR = '80-cc0-creature-sfx/*/roar_0%d.ogg'


def blast(rng, st=0.0, big=True):
    """Explosion reelle : detonation, grondement, eboulis."""
    x = layer((0, semis(src('100-cc0-sfx/*/explosion.ogg'), st), 0),
              (0.0, lp(semis(src(SFX2 + 'sfx100v2_thunder_01.ogg'), st - 4), 900), -6 if big else -14),
              (0.03, cut(src(BFH + 'bfh1_rock_falling_0%d.ogg' % (3 + int(rng.integers(3)))), 0, 0.9), -8))
    if big:
        x = layer((0, x, 0), (0.06, pebbles(rng, 0.8, 12), -2))
    return lowshelf(x, 90, 4 if big else 0)


def fire(i, st=0.0):
    return semis(src(FIRE % (1 + i % 7)), st)


# ------------------------------------------------------------------------------------------------ Gobelin artificier

def gobelin_artificier(rng):
    m = 'gobelin_artificier'
    # meche (1,2 s) : la meche grésille (vapeur fine + crepitement de feu)
    hiss = env(hp(src('steam-release-sounds/*Marker #3.wav'), 2500), 0.02, 0.6, 0.4)
    write(m, 'meche', layer((0, hiss, -4), (0, cut(fire(4, 4), 0, 1.0), -6)), 'charge')
    # lancer (2) : effort ricanant + souffle de la bombe qui tournoie
    for v in range(2):
        write(m, f'lancer{v + 1}', layer((0, gob(4 + v * 7, 1), -2), (0.12, swish(3 + v * 4, 0.8), 0)), 'attaque')
    # explosion (2), petard (2) : grosse detonation ; petite explosion seche
    for v in range(2):
        write(m, f'explosion{v + 1}', cut(blast(rng, -1.5 * v, True), 0, 2.2, 0.003, 0.8), 'impact', wet_db=-7)
        write(m, f'petard{v + 1}', cut(hp(blast(rng, 5 + 2 * v, False), 180), 0, 0.6), 'impact')
    # fiole (verre qui eclate) et gaz (sifflement corrosif + bouillonnement)
    write(m, 'fiole', layer((0, src(BFH + 'bfh1_glass_breaking_02.ogg'), 0), (0.02, cut(src('100-cc0-sfx/*/glass_03.ogg'), 0, 0.5), -6)), 'impact')
    gas = env(lp(src('steam-release-sounds/*Marker #1.wav'), 6000), 0.1, 0.6, 0.8)
    write(m, 'gaz', layer((0, gas, 0), (0.1, cut(src('boiling-water-loops/*', 0), 0, 1.2), -10)), 'detail')
    for v in range(2):
        write(m, f'cri{v + 1}', gob(1 + v * 6, 1.5), 'voix')
    death = env(glide(gob(10, 1), 1.0, 0.75), 0.01, 0.35, 0.45)
    write(m, 'mort', layer((0, death, 0), (0.55, body_thud(0), -6), (0.6, cut(src('100-cc0-sfx/*/glass_05.ogg'), 0, 0.3), -10)), 'mort')
    for v in range(2):
        write(m, f'ambiance{v + 1}', layer((0, gob(13 - v * 5, 2), 0), (0.3, cut(fire(2), 0, 0.4), -16)), 'ambiance')


# ------------------------------------------------------------------------------------------------ Chef de guerre gobelin

def chef_voice(i, st=-7.0):
    """Voix du chef : gobelin tres grave double d'un rugissement de monstre."""
    return layer((0, sat(gob(i, st), 1.5), 0), (0.02, lp(semis(src(ROAR % (1 + i % 3)), -2), 2500), -7))


def heavy_swing(i, rate=0.5):
    return layer((0, lowshelf(swish(i, rate), 200, 4), 0), (0.05, lp(speed(src(RPG + 'swing.wav'), rate), 2200), -5))


def gobelin_chef_de_guerre(rng):
    m = 'gobelin_chef_de_guerre'
    # rugissement (2 s) : cri de guerre enorme
    roar = layer((0, sat(glide(src('cc0-deep-monster-roar/*monster_roar.wav'), 0.95, 0.85), 1.3), 0), (0.05, chef_voice(12, -6), -3))
    write(m, 'rugissement', cut(roar, 0, 2.3, 0.003, 0.6), 'voix', wet_db=-6)
    # hache (2) : la grande hache fend l'air (souffle lourd, grognement)
    for v in range(2):
        write(m, f'hache{v + 1}', layer((0, heavy_swing(9 + v * 3, 0.5 - v * 0.05), 0), (0, chef_voice(3 + v * 5, -6), -6)), 'attaque')
    # impact (2) : fer contre chair et armure
    for v in range(2):
        x = layer((0, cut(src(SWORD + 'sword.%d.ogg' % (2 + v)), 0, 0.5), -2), (0, seg('37-hitspunches/*', 3 + v), -4),
                  (0, cut(src(BFH + 'bfh1_metal_hit_0%d.ogg' % (1 + v)), 0, 0.4), -6))
        write(m, f'impact{v + 1}', lowshelf(x, 120, 4), 'impact')
    # fracas (1,5 s) : la hache fend le sol (choc sourd, roche qui se brise, grondement)
    split = layer((0, body_thud(-6), 0), (0, src(BFH + 'bfh1_rock_breaking_01.ogg'), -3), (0, src('deep-bone-crackbreak-sfx/*Deep Break 6.wav'), -7),
                  (0.05, env(lp(semis(src(BFH + 'bfh1_rock_falling_05.ogg'), -8), 400), 0.05, 0.4, 0.8), -3), (0.06, pebbles(rng, 0.8, 10), 0))
    write(m, 'fracas', split, 'impact', wet_db=-6)
    # eruption (2) : souffle de feu qui jaillit du sol
    for v in range(2):
        x = layer((0, fire(5 + v, -3 - v), 0), (0, lp(semis(src(SFX2 + 'sfx100v2_air_01.ogg'), -5), 1800), -5), (0.02, pebbles(rng, 0.3, 14, -14), 0))
        write(m, f'eruption{v + 1}', cut(x, 0, 1.3, 0.003, 0.5), 'impact')
    # charge (1 s) : pas lourds qui accelerent + cri de guerre
    steps = layer(*[(k * 0.15, body_thud(-4 + k * 0.3), -2 - (k % 2) * 2) for k in range(6)])
    write(m, 'charge', layer((0, chef_voice(6, -5), 0), (0, steps, -2), (0.1, cut(src(RPG + 'armor-light.wav'), 0, 0.6), -10)), 'attaque')
    # cor (2,4 s) : cor de guerre en corne (rugissement profond filtre en cuivre, long, avec ecart de hauteur)
    horn = bp(sat(semis(src('cc0-deep-monster-roar/*monster_roar.wav'), 2), 3.0), 180, 1600)
    horn = peak(peak(horn, 320, 8, 2.0), 640, 5, 2.5)
    horn = env(glide(horn, 0.8, 0.82), 0.15, 1.2, 0.8)
    write(m, 'cor', layer((0, horn, 0), (0.1, lp(semis(src(ROAR % 1), -8), 700), -10)), 'attaque', wet_db=-4)
    # bombardement (1,2 s) : ordre hurle
    write(m, 'bombardement', layer((0, chef_voice(15, -5), 0), (0.3, heavy_swing(2, 0.6), -5)), 'voix')
    # sifflement (2) : bombe qui tombe en sifflant (souffle aigu qui descend)
    for v in range(2):
        w = glide(hp(region('air-whoosh/*whoosh2_0.wav', 1.0 + v * 0.6, 1.0), 900), 1.4, 0.8)
        write(m, f'sifflement{v + 1}', layer((0, w, 0), (0.1, swell(cut(fire(1 + v), 0, 0.9), 0.6), -12)), 'detail')
    # bond / atterrissage
    write(m, 'bond', layer((0, glide(chef_voice(9, -5), 0.95, 1.08), 0), (0.15, heavy_swing(5, 0.45), -4)), 'attaque')
    boom = layer((0, body_thud(-8), 0), (0, src('deep-bone-crackbreak-sfx/*Deep Break 6.wav'), -5), (0.0, blast(rng, -6, True), -6),
                 (0.02, env(lp(semis(src(BFH + 'bfh1_rock_falling_04.ogg'), -10), 300), 0.05, 0.4, 0.9), -2))
    write(m, 'atterrissage', cut(boom, 0, 2.0, 0.003, 0.7), 'impact', wet_db=-6)
    # cri (2), mort, ambiance
    for v in range(2):
        write(m, f'cri{v + 1}', chef_voice(5 + v * 5, -6), 'voix')
    death = env(glide(chef_voice(14, -6), 1.0, 0.7), 0.01, 0.6, 0.8)
    write(m, 'mort', layer((0, death, 0), (0.9, body_thud(-6), -3), (0.95, cut(src(BFH + 'bfh1_metal_falling_01.ogg'), 0, 0.6), -6),
                           (0.97, pebbles(rng, 0.4, 10, -10), 0)), 'mort')
    for v in range(2):
        x = layer((0, lp(chef_voice(1 + v * 7, -8), 3000), 0), (0.5, cut(src(RPG + 'armor-light.wav'), 0, 0.4), -14))
        write(m, f'ambiance{v + 1}', x, 'ambiance')


MOBS = {'gobelin_artificier': gobelin_artificier, 'gobelin_chef_de_guerre': gobelin_chef_de_guerre}
