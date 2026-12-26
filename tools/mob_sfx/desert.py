# -*- coding: utf-8 -*-
"""Sons de la famille des squelettes du desert : Chacalos + effondrement commun.

Signature de la famille : vraies voix animales passees dans une resonance de cage d'os creuse (body), cliquetis d'os
reels, sable reel, et une couche d'« ame » (gemissements fantomes reels, tres filtres) pour le surnaturel.
"""
import numpy as np

from engine import (add, body, cut, doubler, env, glide, hit, hp, layer, lowshelf, lp, peak, region, sat, scatter, secs, seg,
                    reverse, semis, speed, src, swell, transient, tremolo, write)  # noqa: F401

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


# ------------------------------------------------------------------------------------------------ Sablarcos (archer)

RPG = 'rpg-sound-pack/*/'


def shade(i, st=0.0):
    """Voix d'ombre reelle (rale, souffle) : la voix d'ame des squelettes."""
    return semis(src(RPG + 'shade%d.wav' % (1 + i % 15)), st)


def bow_release(rng, v=0):
    """Lacher de corde : claquement sec du bois + bruissement de la corde + depart de la fleche."""
    click = hp(cut(semis(src('80-cc0-rpg-sfx/*wood_0%d.ogg' % (1 + v % 3)), 2), 0, 0.12), 300)
    thump = lp(cut(semis(seg('37-hitspunches/hit.mp3', 30 + v), 3), 0, 0.12), 2500)
    whoosh = hp(speed(src(RPG + 'swing%s.wav' % ('' if v == 0 else '2')), 1.15), 600)
    return layer((0, click, 0), (0, thump, -6), (0.01, whoosh, -3))


def arrow_fly(rng, rise=True, dur=0.5):
    w = hp(region('air-whoosh/*whoosh2_0.wav', rng.uniform(0.5, 3.0), dur), 1500)
    w = glide(w, 0.9, 1.3) if rise else glide(w, 1.25, 0.85)
    return env(w, 0.02, dur * 0.3, dur * 0.6)


def arrow_hit(rng, v=0):
    return layer((0, cut(src(SFX2_ + 'sfx100v2_wood_hit_0%d.ogg' % (1 + v % 3)), 0, 0.25), 0), (0, cut(sand_step(v * 3 + 2), 0, 0.15), -6))


SFX2_ = '100-cc0-sfx-2/*/'


def sablarcos(rng):
    m = 'sablarcos'
    # tir (2) : corde qui claque + fleche qui file
    for v in range(2):
        write(m, f'tir{v + 1}', layer((0, bow_release(rng, v), 0), (0.03, arrow_fly(rng, False, 0.45), -8)), 'attaque')

    # impact (2) : la fleche se plante (bois) / l'os se brise
    for v in range(2):
        x = arrow_hit(rng, v) if v == 0 else layer((0, arrow_hit(rng, v), 0), (0, cut(src('deep-bone-crackbreak-sfx/*Deep Break 5.wav'), 0, 0.25), -6))
        write(m, f'impact{v + 1}', x, 'impact')

    # bander (0,8 s) : l'arc se bande (bois qui grince), la corde se tend
    x = layer((0, swell(semis(src('50-rpg-sound-effects/*creak1.ogg'), -2), 0.6), 0), (0.1, cut(src('50-rpg-sound-effects/*handleSmallLeather.ogg'), 0, 0.3), -8),
              (0.2, rattle(rng, 0.3, 8, -14), 0))
    write(m, 'bander', x, 'charge')

    # volee (1 s) : corde, puis trois sifflements qui montent et s'eteignent tres haut
    x = layer((0, bow_release(rng, 0), 0), *[(0.05 + k * 0.09, arrow_fly(rng, True, 0.75), -5 - 2 * k) for k in range(3)])
    write(m, 'volee', x, 'attaque')

    # pluie (1,2 s) : sifflements qui descendent, puis une grele de fleches qui se plantent
    whist = layer(*[(k * 0.08, arrow_fly(rng, False, 0.6), -6 - k) for k in range(4)])
    hail = scatter(rng, 0.5, [arrow_hit(rng, k) for k in range(3)], 14, -6, start=0.6)
    write(m, 'pluie', layer((0, whist, 0), (0, hail, 0)), 'attaque')

    # charge (1,3 s) : voix d'ame qui monte en tremblant, l'arc grince fort, souffle qui s'intensifie
    x = layer((0, swell(hp(shade(7, 3), 300), 1.1), -3), (0.1, swell(semis(src('50-rpg-sound-effects/*creak2.ogg'), -3), 0.9), -2),
              (0.2, swell(lp(region('short-wind-sound/*.wav', 0.4, 1.1), 5000), 1.0), -12))
    write(m, 'charge', x, 'charge')

    # percante (0,9 s) : lacher puissant, deflagration d'ame qui hurle et file
    blast = env(hp(shade(12, 2), 400), 0.005, 0.25, 0.5)
    x = layer((0, bow_release(rng, 1), 2), (0, lowshelf(lp(semis(src(CREA2 + 'stomp_01.ogg'), 1), 1500), 100, 4), -6), (0.03, blast, -2),
              (0.04, arrow_fly(rng, False, 0.8), -3))
    write(m, 'percante', x, 'attaque')

    # sable (0,6 s) : coup de pied qui balaie le sable
    x = layer((0, sand_step(5), 0), (0.03, hp(speed(src('swishes-sound-pack/*swish-6.wav'), 0.9), 300), -4),
              (0.05, env(hp(rustle_sand(rng), 1500), 0.01, 0.1, 0.35), -6))
    write(m, 'sable', x, 'attaque')

    # pas (4) : pied d'os sur le sable
    for v in range(4):
        x = layer((0, sand_step(v * 3 + 4), 0), (0.01, cut(semis(src('bones-rattle/*%d.ogg' % (9 - v)), 3), 0, 0.05), -10))
        write(m, f'pas{v + 1}', x, 'pas', room=None)

    # cri (2) : rale d'ame bref + os qui s'entrechoquent
    for v in range(2):
        write(m, f'cri{v + 1}', layer((0, cut(shade(1 + v * 3, 1), 0, 0.55, 0.005, 0.2), 0), (0.02, rattle(rng, 0.3, 22, -7), 0)), 'voix')

    # mort (2 s) : soupir d'ame qui s'eteint, l'arc tombe, le corps s'effondre a genoux
    x = layer((0, env(shade(8, 0), 0.02, 0.5, 1.0), 0), (0.55, cut(src(SFX2_ + 'sfx100v2_wood_hit_02.ogg'), 0, 0.4), -6),
              (0.8, src('skeletonsfxshortpack/*skeleton2sfx_0.wav'), -4), (0.3, env(soul(3, 1.5, 6), 0.1, 0.4, 0.9), -9))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : vent dans l'echarpe, chuchotement d'ame, cliquetis
    for v in range(2):
        cloth = cut(src('50-rpg-sound-effects/*cloth%d.ogg' % (1 + v)), 0, 0.6)
        x = layer((0, env(lp(region('wind-whoosh-loop/*wind woosh loop.ogg', 1.5 + v, 1.4), 2500), 0.3, 0.4, 0.6), -6), (0.2, cloth, -8),
                  (0.4, env(hp(src('ghost-breath/*ghostbreath.flac'), 800), 0.1, 0.3, 0.5), -12), (0.1, rattle(rng, 1.0, 3, -14), 0))
        write(m, f'ambiance{v + 1}', x, 'ambiance')


def rustle_sand(rng):
    return region(SAND, rng.uniform(0.5, 6.0), 0.4)


# ------------------------------------------------------------------------------------------------ Scorpios

def scorpios(rng):
    import acide
    m = 'scorpios'
    # pinces (2) : deux claquements d'os secs presque simultanes + frottement
    for v in range(2):
        c1 = transient(cut(semis(src('bones-rattle/*%d.ogg' % (2 + v)), 1), 0, 0.1), 1.5)
        c2 = transient(cut(semis(src('bones-rattle/*%d.ogg' % (6 + v)), -1), 0, 0.1), 1.5)
        rub = cut(semis(src('50-rpg-sound-effects/*drawKnife%d.ogg' % (1 + v)), -4), 0, 0.25)
        write(m, f'pinces{v + 1}', layer((0, c1, 0), (0.035, c2, -2), (0.05, rub, -12), (0, cut(seg('37-hitspunches/hit.mp3', 8 + v), 0, 0.12), -9)), 'attaque')

    # dard (0,6 s) : fouet de queue (souffle qui monte) puis piqure seche et giclee
    whip = glide(hp(speed(src('swishes-sound-pack/*swish-12.wav'), 0.8), 300), 0.85, 1.2)
    stab = layer((0, transient(cut(src('fleshy-bone-breaksnap-sfx/*Wet Break 3.wav'), 0, 0.3), 1.2), 0), (0.02, cut(acide.slime(5), 0, 0.25), -6))
    write(m, 'dard', layer((0, whip, -2), (0.3, stab, 0)), 'attaque')

    # charge (1 s) : la glande bouillonne de plus en plus fort, souffle d'ame
    x = layer((0, swell(acide.boil(4.5, 1.0, 1), 0.95), -3), (0.2, scatter(rng, 0.75, acide.pops(rng, 6), 8, -8, accel=3), 0),
              (0.1, swell(hp(shade(4, 2), 400), 0.8), -10))
    write(m, 'charge', x, 'charge')

    # crachat (0,5 s) : expulsion gluante + sifflement du glob qui part
    x = layer((0, transient(semis(src(CREA + 'spit_01.ogg'), -2), 0.6), 0), (0.01, semis(src('80-cc0-rpg-sfx/*creature_slime_03.ogg'), -1), -4),
              (0.08, arrow_fly(rng, False, 0.4), -12))
    write(m, 'crachat', x, 'attaque')

    # flaque (1,4 s) : eclaboussure puis gresillement et bulles qui decroissent
    x = layer((0, semis(acide.splash(13), -2), 0), (0.05, env(acide.steam(3, 1.3), 0.05, 0.3, 0.9), -10),
              (0.1, env(scatter(rng, 1.2, acide.pops(rng, 6), 9, -8), 0.01, 0.4, 0.8), 0))
    write(m, 'flaque', x, 'impact')

    # tourbillon (1 s) : rotation rapide (souffles qui tournent), os qui cliquettent, sable
    spins = layer(*[(k * 0.24, hp(speed(src('swishes-sound-pack/*swish-%d.wav' % (4 + k)), 1.0 + 0.05 * k), 250), -k) for k in range(4)])
    x = layer((0, spins, 0), (0, rattle(rng, 0.9, 20, -8), 0), (0.1, env(rustle_sand(rng), 0.05, 0.3, 0.5), -8))
    write(m, 'tourbillon', x, 'attaque')

    # pas (4) : pointes d'os qui piquent le sable (2-3 tics rapides)
    for v in range(4):
        ticks = layer(*[(k * rng.uniform(0.025, 0.04), cut(semis(src('bones-rattle/*%d.ogg' % ((v * 3 + k) % 10)), 5), 0, 0.04), -k * 3) for k in range(2 + v % 2)])
        write(m, f'pas{v + 1}', layer((0, ticks, 0), (0, cut(sand_step(v * 2 + 7), 0, 0.1), -6)), 'pas', room=None)

    # cri (2) : sifflement d'insecte + cliquetis
    for v in range(2):
        s = cut(semis(src(CREA2 + ('bug_09.ogg' if v == 0 else 'bug_12.ogg')), -2), 0, 0.45)
        write(m, f'cri{v + 1}', layer((0, s, 0), (0, rattle(rng, 0.35, 26, -8), 0)), 'voix')

    # mort (2 s) : long sifflement qui s'eteint, pattes qui cliquettent en se repliant, ame qui soupire
    x = layer((0, env(semis(src(CREA2 + 'die_04.ogg'), -5), 0.01, 0.3, 0.7), 0), (0.1, env(hp(acide.steam(0, 1.6), 2500), 0.05, 0.3, 1.2), -14),
              (0.3, rattle(rng, 1.0, 16, -6, accel=0.25), 0), (0.6, env(soul(0, 1.3, 7), 0.1, 0.3, 0.9), -9))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : pinces au repos, glande qui gargouille doucement
    for v in range(2):
        x = layer((0, env(acide.boil(8.0 + v, 1.1, 2), 0.2, 0.4, 0.5), -6), (0.3, rattle(rng, 0.7, 5, -8), 0))
        write(m, f'ambiance{v + 1}', x, 'ambiance')


# ------------------------------------------------------------------------------------------------ Vautros (vautour volant)

def vflap(i, st=-2.0):
    """Battement d'aile reel (grandes ailes), sec et plumeux."""
    return semis(hit('dragon-flap-0/*dragonflap.wav', i, maxlen=0.5, delta=0.08), st)


def screech(i, st=0.0):
    """Cri de rapace / charognard reel (vautour, corbeau) passe dans la cage d'os."""
    x = [src('vulture-imitation/*vulture-1.wav'), src('crow-caw/*crow_caw.wav'), src('crow/*crow.ogg')][i % 3]
    return hollow(semis(x, st), 700)


def vautros(rng):
    m = 'vautros'
    # battement (4) : un coup d'aile lourd, plumes et os
    for v in range(4):
        x = layer((0, vflap(v * 2, -3 + v * 0.5), 0), (0.02, cut(semis(src('bones-rattle/*%d.ogg' % v), 2), 0, 0.06), -14))
        write(m, f'battement{v + 1}', x, 'detail')

    # appel (1,3 s) : long cri qui monte puis s'effondre, souffle d'ame dessous
    x = layer((0, glide(screech(0, -2), 0.92, 1.05), 0), (0.55, glide(screech(1, -4), 1.05, 0.8), -2), (0.1, env(soul(2, 1.2, 8), 0.1, 0.4, 0.7), -9))
    write(m, 'appel', x, 'voix')

    # plongeon (1 s) : l'air siffle de plus en plus fort, ailes plaquees qui vibrent
    dive = glide(hp(region('air-whoosh/*whoosh2_0.wav', 0.6, 1.2), 300), 0.8, 1.3, 1.4)
    flutter = scatter(rng, 0.6, [hp(vflap(k, 4), 600) for k in range(6)], 16, -12, start=0.3)
    write(m, 'plongeon', layer((0, swell(dive, 0.85), 0), (0, flutter, 0)), 'attaque')

    # serres (0,5 s) : choc lourd, griffes qui raclent, claquement d'os
    x = layer((0, lowshelf(lp(semis(src(CREA2 + 'stomp_01.ogg'), -1), 1500), 100, 4), 0), (0, cut(src('deep-bone-crackbreak-sfx/*Deep Break 8.wav'), 0, 0.3), -4),
              (0.02, cut(semis(src('50-rpg-sound-effects/*drawKnife2.ogg'), -3), 0, 0.3), -8), (0.05, rattle(rng, 0.2, 30, -8), 0))
    write(m, 'serres', x, 'attaque')

    # plumes (0,8 s) : grand battement qui claque puis volee de plumes qui sifflent
    big = semis(hit('large-wings-flap/*wings_flap_large.flac', 0, maxlen=0.6), 0)
    whist = layer(*[(0.12 + k * rng.uniform(0.05, 0.08), hp(speed(src('rpg-sound-pack/*/swing%s.wav' % ('', '2', '3')[k % 3]), 1.4), 1200), -4 - k) for k in range(5)])
    write(m, 'plumes', layer((0, big, 0), (0, whist, 0)), 'attaque')

    # tempete (2 s) : vent qui enfle et tourne, sable qui crepite
    wind = region('wind-whoosh-loop/*wind woosh loop.ogg', 0.5, 2.1)
    wind = tremolo(swell(wind, 0.9), 2.2, 0.35, rng)
    grit = env(hp(region(SAND, 2.0, 2.0), 2500), 0.4, 0.8, 0.6)
    write(m, 'tempete', layer((0, wind, 0), (0.1, grit, -8), (0.3, env(lp(region('short-wind-sound/*.wav', 0.2, 1.7), 3000), 0.3, 0.6, 0.6), -6)), 'attaque', wet_db=-7)

    # cri (2) : croassement rauque bref
    for v in range(2):
        write(m, f'cri{v + 1}', layer((0, cut(screech(1 + v, -3), 0, 0.6, 0.003, 0.2), 0), (0.03, rattle(rng, 0.25, 20, -9), 0)), 'voix')

    # impact (2) : coup de bec / de serre (choc sec + os)
    for v in range(2):
        x = layer((0, cut(seg('37-hitspunches/hit.mp3', 14 + v * 4), 0, 0.25), 0), (0, cut(semis(src('bones-rattle/*%d.ogg' % (4 + v)), 1), 0, 0.08), -4))
        write(m, f'impact{v + 1}', x, 'impact')

    # mort (2 s) : cri qui s'etrangle, chute (sifflement), fracas d'os au sol
    fall = glide(hp(region('air-whoosh/*whoosh2_0.wav', 2.5, 0.7), 400), 1.2, 0.8)
    crash = layer((0, src('skeletonsfxshortpack/*skeleton2sfx_0.wav'), 0), (0, lowshelf(lp(semis(src(CREA2 + 'stomp_01.ogg'), -2), 1200), 90, 5), -3),
                  (0.03, sand_step(12), -4))
    x = layer((0, env(glide(screech(0, -3), 1.0, 0.7), 0.01, 0.3, 0.5), 0), (0.35, env(fall, 0.05, 0.3, 0.3), -6), (0.85, crash, 0))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : cri lointain et quelques battements
    for v in range(2):
        x = layer((0.1, lp(cut(screech(v, -2 - v), 0, 0.6), 3500), -4), (0.65, vflap(v + 3, -3), -2), (1.1, vflap(v + 6, -3.5), -4))
        write(m, f'ambiance{v + 1}', x, 'ambiance')


# ------------------------------------------------------------------------------------------------ Embaumos (pretre embaumeur)

def wrap(rng, i, dur=None, st=0.0):
    """Bandelettes : tissu reel qui claque et frotte."""
    x = semis(src('50-rpg-sound-effects/*cloth%d.ogg' % (1 + i % 4)), st)
    return x if dur is None else cut(x, 0, dur)


def chant(rng, dur, st=-3.0):
    """Psalmodie : voix d'ombre reelles enchainees, graves et doublees (choeur discret)."""
    out, t = np.zeros(1), 0.0
    k = 0
    while t < dur - 0.3:
        v = env(hp(shade(5 + k * 2, st + rng.uniform(-1, 1)), 120), 0.06, 0.3, 0.4)
        out = add(out, (t, v[:int(0.8 * 44100)], -rng.uniform(0, 3)))
        t += min(secs(v), 0.76) * rng.uniform(0.45, 0.6)              # syllabes qui se chevauchent : psalmodie continue
        k += 1
    return doubler(out, rng, voices=2, cents=22, spread_ms=25, gain_db=-6)


def embaumos(rng):
    m = 'embaumos'
    # crosse (2) : coup de crosse (bois lourd + os)
    for v in range(2):
        x = layer((0, swish(rng, 8 + v), -6), (0.18, cut(src(SFX2_ + 'sfx100v2_wood_hit_0%d.ogg' % (2 + v)), 0, 0.35), 0),
                  (0.18, lowshelf(lp(semis(src(CREA2 + 'stomp_01.ogg'), 1), 1500), 100, 3), -6), (0.2, rattle(rng, 0.25, 20, -10), 0))
        write(m, f'crosse{v + 1}', x, 'attaque')

    # bandelettes (0,7 s) : les bandes fouettent l'air et claquent
    x = layer((0, wrap(rng, 0, 0.3), -4), (0.18, hp(speed(src('swishes-sound-pack/*swish-3.wav'), 0.95), 300), -2), (0.25, wrap(rng, 3, 0.4, 2), 0))
    write(m, 'bandelettes', x, 'attaque')

    # entrave (0,8 s) : les bandes s'enroulent et serrent, os qui craquent, souffle d'ame
    x = layer((0, wrap(rng, 1, 0.6, -2), 0), (0.15, wrap(rng, 2, 0.5, -3), -3), (0.1, rattle(rng, 0.35, 26, -8), 0),
              (0.05, env(hp(shade(3, 2), 300), 0.05, 0.2, 0.4), -10))
    write(m, 'entrave', x, 'attaque')

    # jarre (0,6 s) : la jarre maudite est lancee (souffle) et le liquide clapote dedans
    slosh = cut(semis(src('40-cc0-water-splash-slime-sfx/*/slime_09.ogg'), -4), 0, 0.4)
    write(m, 'jarre', layer((0, swish(rng, 11, 0.75), 0), (0.05, slosh, -8), (0.0, cut(src('100-cc0-sfx/*/pot_01.ogg'), 0, 0.2), -12)), 'attaque')

    # eclat (1,2 s) : la jarre eclate (terre cuite), la malediction s'echappe en un souffle grave
    shatter = layer((0, src(BFH_ + 'bfh1_breaking_03.ogg'), 0), (0.01, cut(src('100-cc0-sfx/*/dishes_02.ogg'), 0, 0.6), -4),
                    (0.02, semis(src('40-cc0-water-splash-slime-sfx/*/splash_10.ogg'), -3), -8))
    curse = env(lp(shade(13, -4), 3000), 0.08, 0.3, 0.6)
    write(m, 'eclat', layer((0, shatter, 0), (0.1, curse, -5), (0.15, env(soul(4, 0.9, 3), 0.1, 0.2, 0.5), -10)), 'impact')

    # rituel (2,2 s) : psalmodie grave qui monte, puis le souffle du sort part
    x = layer((0, swell(chant(rng, 2.0), 1.4), 0), (1.15, hp(speed(src('swishes-sound-pack/*swish-13.wav'), 0.55), 250), -4),
              (1.2, env(soul(0, 0.9, 5), 0.05, 0.3, 0.5), -8))
    write(m, 'rituel', x, 'charge', wet_db=-7)

    # soin (1,4 s) : souffle d'ame bienfaisant (voix aigues douces) et sable qui s'ecoule
    x = layer((0, env(soul(3, 1.3, 10), 0.2, 0.6, 0.6), 0), (0.1, env(hp(shade(10, 4), 600), 0.15, 0.4, 0.6), -6),
              (0.2, env(hp(region(SAND, 3.0, 1.2), 2000), 0.3, 0.4, 0.5), -12))
    write(m, 'soin', x, 'charge')

    # pas (4) : pied bande qui frotte le sable
    for v in range(4):
        x = layer((0, sand_step(v * 3 + 3), 0), (0.01, wrap(rng, v, 0.25, 2), -10))
        write(m, f'pas{v + 1}', x, 'pas', room=None)

    # cri (2) : rale etouffe sous les bandelettes
    for v in range(2):
        write(m, f'cri{v + 1}', layer((0, lp(cut(shade(2 + v * 4, -2), 0, 0.7, 0.005, 0.25), 2800), 0), (0.03, wrap(rng, v + 1, 0.3), -9)), 'voix')

    # mort (2,4 s) : long gemissement qui s'eteint, les bandes retombent, le corps s'effondre
    x = layer((0, env(glide(lp(shade(9, -3), 3000), 1.0, 0.75), 0.02, 0.8, 1.0), 0), (0.4, wrap(rng, 3, None, -3), -6),
              (1.1, src('skeletonsfxshortpack/*skeleton2sfx_0.wav'), -5), (1.15, sand_step(10), -5), (0.3, env(soul(1, 1.8, 6), 0.1, 0.6, 1.0), -9))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : murmure de priere et bandes qui frottent
    for v in range(2):
        x = layer((0, lp(chant(rng, 1.8, -5), 2500), -4), (0.5, wrap(rng, v, 0.4, -2), -10))
        write(m, f'ambiance{v + 1}', x, 'ambiance')


def swish(rng, i, rate=1.0):
    return hp(speed(src('swishes-sound-pack/*swish-%d.wav' % (1 + i % 13)), rate), 150)


BFH_ = '75-cc0-breaking-falling-hit-sfx/*/'

# ------------------------------------------------------------------------------------------------ Pharaos (boss, roi momifie)

ROAR = 'cc0-deep-monster-roar/monster_roar.wav'
METAL = '100-cc0-sfx/*/'


def royal_roar(rng, dur, st=-2.0, start=0.1):
    """Rugissement royal : vrai rugissement grave dans une cage d'os creuse, double, avec un souffle d'ame dessus."""
    r = cut(semis(region(ROAR, start, dur + 0.4), st), 0, dur, 0.01, dur * 0.45)
    r = doubler(hollow(r, 300), rng, voices=2, cents=25, spread_ms=20, gain_db=-5)
    return layer((0, r, 0), (0.05, env(soul(2, dur * 0.9, 3), 0.1, dur * 0.3, dur * 0.5), -9))


def heavy_thud(st=-4.0):
    return lowshelf(lp(semis(src(CREA2 + 'stomp_01.ogg'), st), 1100), 80, 6)


def sand_burst(rng, dur=0.8, g=0.0):
    grains = env(hp(region(SAND, rng.uniform(1.0, 4.0), dur), 400), 0.005, dur * 0.2, dur * 0.7)
    return layer((0, grains, g), (0.02, lp(cut(src(BFH_ + 'bfh1_rock_falling_05.ogg'), 0, dur), 2500), g - 8))


def gong_rise(dur):
    """Gong frappe a l'envers (montee) : charge royale."""
    g = reverse(cut(semis(src(METAL + 'gong_01.ogg'), -5), 0, dur, 0.002, 0.3))
    return env(g, 0.2, dur, 0.02)


def pharaos(rng):
    from engine import reverse  # noqa: F401
    m = 'pharaos'
    # rugissement (2,6 s) : reveil du roi, rugissement royal + os qui claquent + coup sourd
    x = layer((0, royal_roar(rng, 2.3), 0), (0, heavy_thud(-5), -4), (0.1, rattle(rng, 1.2, 24, -10, accel=0.5), 0),
              (0.0, env(semis(src(METAL + 'gong_02.ogg'), -7), 0.005, 0.4, 1.4), -14))
    write(m, 'rugissement', x, 'voix', wet_db=-7)

    # khopesh (2) : la lame courbe tranche (souffle lourd + acier) avec un sillage d'ame
    for v in range(2):
        blade = cut(src(SWORD_ + 'sword.%d.ogg' % (3 + v * 4)), 0, 0.5)
        ring = env(semis(src(RPG + 'metal-ringing.wav'), -3 + v), 0.002, 0.05, 0.5)
        x = layer((0, swish(rng, 6 + v, 0.75), 0), (0.0, blade, -3), (0.02, ring, -16), (0.05, env(soul(v, 0.6, 9), 0.05, 0.1, 0.4), -12),
                  (0.08, sand_burst(rng, 0.35), -12))
        write(m, f'khopesh{v + 1}', x, 'attaque')

    # choc (1,5 s) : le roi frappe le sol, le desert tremble
    x = layer((0, heavy_thud(-6), 0), (0, src('deep-bone-crackbreak-sfx/*Deep Break 4.wav'), -6), (0.01, src(BFH_ + 'bfh1_rock_hit_01.ogg'), -6),
              (0.02, sand_burst(rng, 1.1), -2), (0.05, rattle(rng, 0.6, 22, -10, accel=0.4), 0),
              (0.03, env(lp(semis(src(BFH_ + 'bfh1_rock_falling_04.ogg'), -9), 300), 0.05, 0.3, 0.8), -3))
    write(m, 'choc', x, 'impact', wet_db=-7)

    # tourbillon (1 s) : un tour de lame (joue 3 fois de suite) : souffle circulaire, sable souleve
    x = layer((0, glide(swish(rng, 9, 0.7), 0.95, 1.1), 0), (0.25, swish(rng, 4, 0.8), -3), (0.05, sand_burst(rng, 0.8), -8),
              (0.1, env(lp(region('wind-whoosh-loop/*wind woosh loop.ogg', 1.0, 0.8), 3000), 0.15, 0.2, 0.4), -10))
    write(m, 'tourbillon', x, 'attaque')

    # cranes (1,4 s) : l'ankh se charge de gemissements, puis trois cranes hurlants partent (0,5 / 0,65 / 0,8 s)
    charge = swell(layer((0, soul(3, 0.6, 5), 0), (0, hp(cut(shade(8, 3), 0, 0.6), 300), -4)), 0.5)
    shots = [(0.5 + 0.15 * k, layer((0, hp(speed(src(RPG + 'swing%s.wav' % ('', '2', '3')[k]), 0.8), 300), 0),
                                    (0, env(glide(soul(k + 1, 0.6, 8), 1.0, 1.15), 0.01, 0.1, 0.45), -4)), -2 * k) for k in range(3)]
    write(m, 'cranes', layer((0, charge, -4), *shots, (0.5, rattle(rng, 0.3, 24, -12), 0)), 'attaque')

    # explosion (1 s) : le crane eclate (os fracasse + souffle d'ame qui s'echappe)
    x = layer((0, src('deep-bone-crackbreak-sfx/*Deep Break 6.wav'), -2), (0, cut(src(BFH_ + 'bfh1_breaking_03.ogg'), 0, 0.5), -4),
              (0.01, rattle(rng, 0.4, 30, -6, accel=0.3), 0), (0.03, env(glide(lp(soul(4, 0.8, 4), 4000), 1.0, 0.8), 0.01, 0.15, 0.6), -6),
              (0.02, sand_burst(rng, 0.5), -10))
    write(m, 'explosion', x, 'impact')

    # sables (2,2 s) : le sol se liquefie : sable qui s'ecoule et aspire, grondement, glouglous etouffes
    flow = layer(*[(0.15 * k, env(lp(region(SAND, rng.uniform(1.0, 5.0), 0.7), 3500), 0.1, 0.2, 0.4), -3 - k % 3) for k in range(10)])
    rumble = env(lowshelf(lp(semis(src(BFH_ + 'bfh1_rock_falling_05.ogg'), -12), 250), 70, 6), 0.1, 0.8, 1.0)
    gulp = layer(*[(0.4 + 0.35 * k, lp(semis(src('25-cc0-mud-sfx/*/mud_0%d.ogg' % (1 + k % 3)), -9), 700), -8) for k in range(4)])
    write(m, 'sables', env(layer((0, flow, 0), (0, rumble, -2), (0, gulp, 0)), 0.01, 1.4, 0.7), 'ambiance', wet_db=-8)

    # obelisques (0,9 s) : un pic d'os jaillit du sol (pierre qui eclate, os qui craque, sable projete)
    x = layer((0, cut(src(BFH_ + 'bfh1_rock_breaking_02.ogg'), 0, 0.5), 0), (0.0, cut(semis(src('deep-bone-crackbreak-sfx/*Deep Break 2.wav'), 2), 0, 0.5), -4),
              (0.01, sand_burst(rng, 0.6), -4), (0.03, rattle(rng, 0.25, 30, -10), 0))
    write(m, 'obelisques', x, 'impact')

    # reveil (2,6 s) : psalmodie royale qui monte, a 1,3 s les morts sortent du sable (eruption, os, gong)
    x = layer((0, swell(chant(rng, 1.5, -6), 1.2), 0), (0, gong_rise(1.3), -6), (1.3, heavy_thud(-5), -3), (1.3, sand_burst(rng, 1.2), 0),
              (1.32, rattle(rng, 1.0, 26, -6, accel=0.5), 0), (1.3, env(semis(src(METAL + 'gong_02.ogg'), -6), 0.002, 0.3, 1.0), -10))
    write(m, 'reveil', x, 'charge', wet_db=-6)

    # jugement (2,8 s) : le soleil d'ame se charge (choeur, gong qui monte, cloche), a 1,2 s il se dechaine
    choir = doubler(swell(chant(rng, 1.4, -2), 1.1), rng, voices=2, cents=30, spread_ms=30, gain_db=-4)
    x = layer((0, choir, 0), (0, gong_rise(1.2), -3), (0.0, env(semis(src(METAL + 'bell_03.ogg'), -5), 0.3, 0.6, 0.6), -12),
              (1.15, hp(speed(src('swishes-sound-pack/*swish-13.wav'), 0.5), 200), -3), (1.2, env(semis(src(METAL + 'bell_01.ogg'), -3), 0.002, 0.3, 1.2), -6),
              (1.2, env(soul(0, 1.4, 6), 0.02, 0.4, 0.9), -6))
    write(m, 'jugement', x, 'charge', wet_db=-5)

    # rayon (2) : la colonne de lumiere s'abat (claquement, cloche, souffle d'ame, sable brule)
    for v in range(2):
        crack = cut(hp(src(SFX2_ + 'sfx100v2_thunder_01.ogg'), 300), 0, 0.35, 0.001, 0.15)
        x = layer((0, crack, -2), (0, env(semis(src(METAL + 'bell_0%d.ogg' % (1 + 2 * v)), 2), 0.002, 0.15, 0.8), -6),
                  (0.01, env(soul(v + 2, 0.9, 10), 0.01, 0.2, 0.6), -6), (0.02, sand_burst(rng, 0.6), -6), (0.0, heavy_thud(-2), -8))
        write(m, f'rayon{v + 1}', x, 'impact')

    # pas (4) : pas lourds du roi (pied bande sur le sable, cliquetis d'or et d'os)
    for v in range(4):
        x = layer((0, heavy_thud(-3 - v * 0.5), -4), (0, sand_step(v * 2 + 1), 0), (0.02, cut(semis(src('80-cc0-rpg-sfx/*item_coins_0%d.ogg' % (1 + v % 3)), -2), 0, 0.15), -16),
                  (0.01, wrap(rng, v, 0.2, -3), -12))
        write(m, f'pas{v + 1}', x, 'pas', room=None)

    # cri (2) : rugissement bref de douleur
    for v in range(2):
        r = hollow(cut(semis(src(CREA2 + 'roar_0%d.ogg' % (4 + v)), -3), 0, 0.85, 0.005, 0.3), 320)
        write(m, f'cri{v + 1}', layer((0, r, 0), (0.02, rattle(rng, 0.3, 24, -12), 0)), 'voix')

    # mort (3,2 s) : long rugissement qui s'eteint, choeur d'ames qui s'echappe, le roi s'effondre en os et sable
    x = layer((0, env(glide(royal_roar(rng, 1.8, -3, 0.3), 1.0, 0.8), 0.01, 0.6, 1.2), 0), (0.4, env(chant(rng, 2.0, 2), 0.3, 0.8, 1.0), -10),
              (0.5, env(soul(1, 2.2, 5), 0.2, 0.8, 1.2), -8), (1.1, src('skeletonsfxshortpack/*skeleton2sfx_0.wav'), -3),
              (1.1, heavy_thud(-6), -4), (1.15, rattle(rng, 1.0, 22, -6, accel=0.3), 0), (1.6, sand_burst(rng, 1.4), -4),
              (1.12, cut(semis(src(METAL + 'metal_04.ogg'), -3), 0, 0.6), -12))
    write(m, 'mort', x[:int(3.4 * 44100)], 'mort', wet_db=-6)

    # ambiance (2) : murmure de priere royale, sable qui s'ecoule, or qui tinte
    for v in range(2):
        x = layer((0, lp(chant(rng, 2.0, -6 + v), 2500), -3), (0.4, env(hp(region(SAND, 2.0 + v, 1.4), 1500), 0.4, 0.4, 0.6), -14),
                  (1.2, cut(src('80-cc0-rpg-sfx/*item_coins_0%d.ogg' % (2 + v)), 0, 0.3), -18))
        write(m, f'ambiance{v + 1}', x, 'ambiance')


SWORD_ = '20-sword-sound-effects-attacks-and-clashes/*/'


MOBS = {'chacalos': chacalos, 'desert': commun, 'sablarcos': sablarcos, 'scorpios': scorpios, 'vautros': vautros, 'embaumos': embaumos, 'pharaos': pharaos}
