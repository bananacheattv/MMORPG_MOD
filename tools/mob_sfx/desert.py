# -*- coding: utf-8 -*-
"""Sons de la famille des squelettes du desert : Chacalos + effondrement commun.

Signature de la famille : vraies voix animales passees dans une resonance de cage d'os creuse (body), cliquetis d'os
reels, sable reel, et une couche d'« ame » (gemissements fantomes reels, tres filtres) pour le surnaturel.
"""
import numpy as np

from engine import (add, body, cut, doubler, env, glide, hit, hp, layer, lowshelf, lp, peak, region, sat, scatter, seg,
                    semis, speed, src, swell, transient, write)

CREA = '80-cc0-creature-sfx/*/'
CREA2 = '80-cc0-creture-sfx-2/*/'
SAND = 'water-splash-and-sand-footsteps/*sand_footsteps_0.mp3'
FANTOZZI = 'fantozzis-footsteps-grasssand-stone/*fallfantozi.ogg'


def bones(rng, n=10, st=(0, 4)):
    return [cut(semis(src('bones-rattle/*%d.ogg' % (k % 10)), rng.uniform(*st)), 0, 0.09, 0.0005, 0.04) for k in range(n)]


def rattle(rng, dur, rate=18, g=-6, accel=1.0, start=0.0):
    return scatter(rng, dur, bones(rng), rate, g, accel=accel, start=start)


def hollow(x, f=420):
    """Voix passee dans une cage thoracique d'os : creux resonant, bas-medium retire, grain sec."""
    y = body(x, f, q=6, gain_db=7, harmonics=3)
    y = peak(y, 180, -6, 0.8)
    return sat(y, 1.5)


def soul(i, dur, st=7):
    """Couche d'ame : gemissement fantome reel, transpose vers l'aigu et filtre (souffle surnaturel discret)."""
    x = src('ghost-monster-voice-moaning-growling/*qubodup-GhostMoan0%d.wav' % (1 + i % 5))
    return hp(lp(cut(semis(x, st), 0.05, dur, 0.05, dur * 0.5), 6000), 500)


def sand_step(i):
    return hit(SAND, i, maxlen=0.22, delta=0.1, decay=0.12)


def growl(i):
    """Grognement reel de chien / bete."""
    return [src('dog-growl/*dog-growl.ogg'), seg('monster-snarls/*monster-snarl-5.ogg', i), seg('monster-snarls/*monster-snarl-attack.ogg', i),
            src('wolf-monster-sound/*wolf_monster_5.mp3')][i % 4]


# ------------------------------------------------------------------------------------------------ commun

def commun(rng):
    # effondrement : le squelette s'ecroule en cascade d'os, le sable s'ecoule, l'ame s'eteint dans un soupir
    collapse = src('skeletonsfxshortpack/*skeleton2sfx_0.wav')
    x = layer((0, collapse, 0), (0.08, cut(src('bones-2/*bones-2.wav'), 0, 1.0), -3), (0.15, rattle(rng, 0.7, 22, -8, accel=0.3), 0),
              (0.2, env(lp(region('wind-whoosh-loop/*wind woosh loop.ogg', 2.0, 1.0), 3000), 0.1, 0.2, 0.6), -14),
              (0.05, env(soul(4, 1.2, 5), 0.05, 0.2, 0.8), -10))
    write('desert', 'effondrement', x, 'mort')


# ------------------------------------------------------------------------------------------------ Chacalos

def chacalos(rng):
    m = 'chacalos'
    # morsure (2) : machoires d'os qui claquent (double choc), craquement, bref grognement
    for v in range(2):
        clack = layer((0, transient(cut(seg('37-hitspunches/hit.mp3', 26 + v), 0, 0.15), 1.5), -2),
                      (0, cut(semis(src('bones-rattle/*%d.ogg' % (5 + v)), 2), 0, 0.08), 0),
                      (0.07, cut(semis(src('bones-rattle/*%d.ogg' % (1 + v)), 4), 0, 0.06), -5))
        crunch = cut(src('deep-bone-crackbreak-sfx/*Deep Break %d.wav' % (2 + v * 5)), 0, 0.3)
        snarl = hollow(cut(semis(growl(1 + v), 2), 0, 0.3, 0.01, 0.12))
        write(m, f'morsure{v + 1}', layer((0, clack, 0), (0.03, crunch, -7), (0.04, snarl, -6)), 'attaque')

    # grognement (1,1 s) : grondement rauque qui fait vibrer la cage thoracique, dents qui claquent
    g = hollow(cut(src('dog-growl/*dog-growl.ogg'), 0, 0.6), 380)
    g2 = hollow(semis(cut(seg('monster-snarls/*monster-snarls-2.ogg', 0), 0.2, 0.9), -1), 380)
    write(m, 'grognement', layer((0, g, 0), (0.25, g2, -4), (0.1, rattle(rng, 0.8, 7, -12), 0)), 'voix')

    # bond (0,5 s) : detente (os qui craquent sous l'effort) + souffle du saut
    x = layer((0, cut(src('bones-2/*bones-2.wav'), 0.0, 0.25), 0), (0.02, cut(sand_step(3), 0, 0.2), -4),
              (0.08, hp(speed(src('swishes-sound-pack/*swish-11.wav'), 0.85), 200), -5))
    write(m, 'bond', x, 'attaque')

    # atterrissage (2) : coup sourd dans le sable, gerbe de sable, os qui s'entrechoquent
    for v in range(2):
        thud = lowshelf(lp(semis(src(CREA2 + 'stomp_01.ogg'), -2 + v), 1500), 120, 3)
        x = layer((0, thud, -3), (0, sand_step(6 + v * 4), 0), (0.02, sand_step(9 + v * 3), -5), (0.04, rattle(rng, 0.3, 30, -6, accel=0.4), 0))
        write(m, f'atterrissage{v + 1}', x, 'impact')

    # hurlement (2 s) : appel qui monte, tient en tremblant puis retombe ; double voix d'ame ; le corps cliquette
    howl = hollow(glide(semis(src(CREA + 'howl.ogg'), -3), 0.95, 0.75), 520)
    wolf = hollow(semis(src('wolf-monster-sound/*wolf_monster_5.mp3'), -1), 450)
    x = layer((0, swell(wolf, 0.25), -2), (0.35, howl, -1), (0.2, env(soul(1, 1.7, 9), 0.3, 0.6, 0.8), -6),
              (0.1, env(lp(region('short-wind-sound/*.wav', 0.3, 1.8), 4000), 0.3, 0.5, 0.9), -16),
              (0.0, rattle(rng, 0.5, 14, -12), 0), (1.4, rattle(rng, 0.4, 10, -14), 0))
    write(m, 'hurlement', x, 'voix')

    # pas (4) : griffes et os sur le sable
    for v in range(4):
        x = layer((0, sand_step(v * 2 + 1), 0), (0.005, cut(semis(src('bones-rattle/*%d.ogg' % (v + 2)), 5), 0, 0.05), -11))
        write(m, f'pas{v + 1}', x, 'pas', room=None)

    # cri (2) : jappement de douleur aigu + os secoues
    for v, c in enumerate(('hurt_03', 'barking_01')):
        yelp = hollow(semis(src(CREA + c + '.ogg'), -1 - v), 600)
        write(m, f'cri{v + 1}', layer((0, yelp, 0), (0.02, rattle(rng, 0.3, 24, -7), 0)), 'voix')

    # mort : long gemissement qui s'eteint, le corps s'effondre en cliquetis qui ralentissent, l'ame s'echappe
    whine = hollow(env(glide(semis(src(CREA2 + 'die_03.ogg'), -1), 1.0, 0.7), 0.01, 0.4, 0.7), 500)
    x = layer((0, whine, 0), (0.45, src('skeletonsfxshortpack/*skeleton2sfx_0.wav'), -5), (0.3, env(soul(2, 1.5, 8), 0.2, 0.4, 0.9), -8))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : halètement creux et petits claquements de dents
    for v in range(2):
        pant = hollow(lp(semis(src(CREA + ('breath.ogg' if v == 0 else 'nose.ogg')), -2), 3000), 450)
        x = layer((0, pant, 0), (0.45, pant * 0.8, -2), (0.2, scatter(rng, 0.9, bones(rng, 6, (2, 6)), 4, -10), 0))
        write(m, f'ambiance{v + 1}', x, 'ambiance')


MOBS = {'chacalos': chacalos, 'desert': commun}
