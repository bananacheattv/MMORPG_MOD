# -*- coding: utf-8 -*-
"""Sons de la famille de l'End : Dracith + dissipation commune.

Signature de la famille : vraies voix et matieres (cris de betes, battements d'ailes, feu, roche, verre) auxquelles
s'ajoute une couche de « neant » : sorts et portails reels transposes, souvent joues a l'envers (aspiration), passes dans
une resonance haute et cristalline (body aigu) qui leur donne un eclat d'etoile froid.
"""
import numpy as np

from engine import (add, body, cut, doubler, env, glide, hit, hp, layer, lowshelf, lp, peak, region, reverse, sat, scatter, seg,
                    semis, speed, src, swell, transient, write)  # noqa: F401

RPG = '80-cc0-rpg-sfx/*/'
CREA = '80-cc0-creature-sfx/*/'
CREA2 = '80-cc0-creture-sfx-2/*/'
FLAP = 'dragon-flap-0/dragonflap.wav'
FLAP2 = 'large-wings-flap/wings_flap_large.ogg'
TELEPORT = 'teleport-spell/teleport.wav'
PORTAL = 'portal-sound/porta.ogg'
ROAR = 'cc0-deep-monster-roar/monster_roar.wav'


def cristal(x, f=2600):
    """Eclat d'etoile : resonance haute et etroite, grain retire du bas."""
    return hp(body(x, f, q=10, gain_db=6, harmonics=2), 300)


def neant(dur, st=0.0, rev=True, i=0):
    """Couche de neant : teleportation / portail reels transposes, a l'envers (aspiration) ou a l'endroit (expulsion)."""
    x = [src(TELEPORT), src(PORTAL), src(RPG + 'spell_01.ogg'), src(RPG + 'spell_02.ogg')][i % 4]
    x = semis(x, st)
    if rev:
        x = reverse(x)
    return env(cut(x, 0, dur, 0.01, dur * 0.4), 0.01, dur * 0.4, dur * 0.6)


def feu(i, dur, st=-3.0):
    """Feu de sort reel (souffle, embrasement) : grave et assombri pour une flamme de neant."""
    x = src(RPG + 'spell_fire_%02d.ogg' % (1 + i % 7))
    return lp(semis(cut(x, 0, dur, 0.005, dur * 0.3), st), 7000)


def voix(i, st=4.0):
    """Petite voix de dragon : cris / rugissements reels transposes vers l'aigu (bete de la taille d'un loup)."""
    x = [src(CREA + 'roar_01.ogg'), src(CREA + 'roar_02.ogg'), src(CREA + 'scream_01.ogg'), src(RPG + 'creature_roar_01.ogg'),
         src(RPG + 'creature_roar_02.ogg'), src(CREA + 'roar_03.ogg'), src(CREA + 'scream_02.ogg'), src(RPG + 'creature_hurt_01.ogg')][i % 8]
    return semis(x, st)


# ------------------------------------------------------------------------------------------------ commun

def commun(rng):
    # dissipation : le corps se fend en eclats d'obsidienne (verre, cailloux), le neant s'echappe en aspiration inversee
    glass = layer((0, cut(src('100-cc0-sfx/*/glass_03.ogg'), 0, 0.6), -4), (0.05, cut(semis(src('100-cc0-sfx/*/glass_05.ogg'), -5), 0, 0.6), -6))
    stones = scatter(rng, 0.6, [cut(src(RPG + 'stones_%02d.ogg' % k), 0, 0.15) for k in (1, 2, 3, 4)], 14, -10, accel=0.4)
    x = layer((0, glass, 0), (0.04, stones, 0), (0.1, cristal(neant(1.2, -5, False, 0)), -6), (0.0, lp(neant(1.0, -12, True, 1), 2500), -10))
    write('end', 'dissipation', x, 'mort')


# ------------------------------------------------------------------------------------------------ Dracith

def dracith(rng):
    m = 'dracith'
    # battement (4) : vrais battements de grandes ailes, un peu plus vifs (dragon de taille moyenne), claquement de membrane
    for v in range(4):
        f = hit(FLAP if v % 2 == 0 else FLAP2, v, maxlen=0.45, decay=0.3)
        f = semis(f, 2.0 + rng.uniform(-0.6, 0.6))
        write(m, f'battement{v + 1}', layer((0, lowshelf(f, 200, 3), 0)), 'pas')

    # cri (2) : glapissement aigu et rauque, une pointe d'eclat de neant
    for v in range(2):
        x = layer((0, sat(voix(2 + v * 4, 5.0 + v), 1.4), 0), (0.02, cristal(neant(0.4, 3, False, 2 + v)), -12))
        write(m, f'cri{v + 1}', cut(x, 0, 0.8, 0.002, 0.2), 'voix')

    # inspire (0,75 s) : grande aspiration : souffle de bete a l'envers + neant aspire qui monte (glissando)
    breath = reverse(cut(src(CREA + 'breath.ogg'), 0, 0.9, 0.01, 0.2))
    x = layer((0, swell(cut(breath, 0, 0.75), 0.5), 0), (0, swell(glide(neant(0.9, -4, True, 0), 0.8, 1.2), 0.6), -6),
              (0.3, swell(lp(feu(2, 0.5, -10), 1800), 0.3), -10))
    write(m, 'inspire', env(x, 0.01, 0.6, 0.15), 'charge')

    # souffle (0,7 s) : jet de flammes de neant : deux feux reels superposes, grondement de gorge, eclat cristallin
    fire = layer((0, feu(3, 0.9, -4), 0), (0.03, feu(5, 0.9, -7), -3), (0.0, transient(cut(feu(0, 0.3, -2), 0, 0.3), 1.2), -4))
    growl = lp(sat(voix(3, -1.0), 1.6), 2500)
    x = layer((0, fire, 0), (0, cut(growl, 0, 0.8, 0.01, 0.3), -6), (0.05, cristal(neant(0.7, 0, False, 1), 3200), -10))
    write(m, 'souffle', env(x, 0.003, 0.5, 0.35), 'attaque')

    # boule (0,5 s) : crachat sec (bouche), boule qui part en sifflant
    spit = cut(src(CREA + 'spit_02.ogg'), 0, 0.3)
    x = layer((0, spit, -2), (0.02, feu(6, 0.5, -6), -4), (0.05, cristal(neant(0.45, 2, False, 3)), -8))
    write(m, 'boule', x, 'attaque')

    # eclat (2) : la boule eclate : souffle de feu bref, verre d'etoile, souffle grave
    for v in range(2):
        boom = transient(cut(feu(1 + v * 3, 0.6, -6), 0, 0.6), 1.5)
        glass = cut(semis(src('100-cc0-sfx/*/glass_0%d.ogg' % (3 + 2 * v)), 3), 0, 0.5)
        x = layer((0, boom, 0), (0.0, cristal(glass, 3000), -8), (0, lp(neant(0.8, -8, False, v), 1500), -6))
        write(m, f'eclat{v + 1}', x, 'impact')

    # nappe (1,4 s) : le neant gresille au sol : feu tres bas et etouffe, petillements d'etoile
    sizzle = lp(feu(4, 1.4, -12), 1400)
    pops = scatter(rng, 1.3, [cristal(cut(semis(src(RPG + 'item_gem_0%d.ogg' % k), 6), 0, 0.12), 3500) for k in (1, 2, 3, 4)], 7, -16)
    write(m, 'nappe', layer((0, env(sizzle, 0.05, 0.8, 0.5), 0), (0.05, pops, 0)), 'detail')

    # ruee (0,7 s) : vrille : ailes repliees qui fendent l'air (deux sifflements croises), cri de charge
    w1 = cut(hp(speed(src('swishes-sound-pack/*swish-11.wav'), 0.75), 150), 0, 0.5, 0.005, 0.2)
    w2 = cut(hp(speed(src('air-whoosh/whoosh2_0.wav'), 1.1), 200), 0, 0.6, 0.005, 0.25)
    x = layer((0, w2, -2), (0.12, w1, -3), (0.25, w1, -6), (0.0, cut(voix(0, 3.0), 0, 0.6, 0.01, 0.2), -5),
              (0.05, glide(neant(0.6, 0, False, 0), 1.0, 1.25), -10))
    write(m, 'ruee', x, 'attaque')

    # morsure (2) : crocs qui claquent sur la cible
    for v in range(2):
        clack = transient(cut(seg('37-hitspunches/hit.mp3', 22 + v * 3), 0, 0.2), 1.5)
        snap = cut(semis(src(CREA + 'eat_0%d.ogg' % (1 + v)), 1), 0, 0.25)
        write(m, f'morsure{v + 1}', layer((0, clack, 0), (0.01, snap, -3), (0.02, cut(voix(4 + v, 4.0), 0, 0.3, 0.005, 0.15), -8)), 'attaque')

    # mort (1,6 s) : long cri qui se brise, ailes qui s'affaissent, le neant s'eteint
    cry = glide(cut(voix(1, 3.0), 0, 1.3, 0.01, 0.5), 1.0, 0.7)
    x = layer((0, cry, 0), (0.6, hit(FLAP, 2, maxlen=0.4, decay=0.3), -6), (0.3, lp(neant(1.2, -10, False, 1), 2000), -8))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : grondement de gorge sourd, souffle par les naseaux, crepitement de neant
    for v in range(2):
        g = lp(semis(cut(src(CREA + 'grunt_0%d.ogg' % (2 + v)), 0, 0.9, 0.01, 0.3), 1.0), 3500)
        x = layer((0, g, 0), (0.3, cut(src(CREA + 'nose.ogg'), 0, 0.5), -8), (0.1, cristal(neant(0.6, 5, False, 2 + v)), -16))
        write(m, f'ambiance{v + 1}', x, 'ambiance')


MOBS = {'end_commun': commun, 'dracith': dracith}


# ------------------------------------------------------------------------------------------------ Necrith

GHOST = 'ghost-monster-voice-moaning-growling/qubodup-GhostMoans/*/wav/qubodup-GhostMoan0%d.wav'
ZOMB = 'zombie-skeleton-monster-voice-effects/*/*/zombie%s.wav'
DARK = '3-dark-magic-spells/dm.mp3'
SPACE = '4-space-portal-sounds/tts/%d.mp3'


def spectre(i, st=0.0):
    """Voix de liche : vraies plaintes de fantome, un peu de rale de mort-vivant, resonance creuse de crane."""
    x = semis(src(GHOST % (1 + i % 5)), st)
    return body(x, 900, q=6, gain_db=4, harmonics=2)


def necrith(rng):
    m = 'necrith'
    # orbe (3) : le cristal crache une orbe : sort sombre reel (attaque), sifflement d'etoile qui part
    for v in range(3):
        spell = cut(seg(DARK, v % 2), 0, 0.5, 0.003, 0.2)
        x = layer((0, semis(spell, 2 + v), 0), (0.0, cristal(neant(0.45, 4 + v, False, 2 + v % 2), 3200), -6),
                  (0.0, transient(cut(src(RPG + 'spell_0%d.ogg' % (1 + v % 2)), 0, 0.25), 1.3), -6))
        write(m, f'orbe{v + 1}', x, 'attaque')
    # impact (2) : l'orbe eclate : verre d'etoile, souffle de neant bref
    for v in range(2):
        glass = cut(semis(src('100-cc0-sfx/*/glass_0%d.ogg' % (2 + 2 * v)), 4), 0, 0.4)
        x = layer((0, transient(cut(feu(2 + v, 0.4, -2), 0, 0.4), 1.4), -2), (0, cristal(glass, 3400), -4), (0, lp(neant(0.5, -6, False, v), 2000), -8))
        write(m, f'impact{v + 1}', x, 'impact')
    # incantation (1,2 s) : murmure spectral qui monte, aspiration de neant, petillement du cristal
    chant = cut(glide(spectre(1, 3.0), 0.9, 1.1), 0, 1.2, 0.05, 0.4)
    gems = scatter(rng, 1.0, [cristal(cut(semis(src(RPG + 'item_gem_0%d.ogg' % k), 7), 0, 0.12), 3600) for k in (1, 2, 3, 4)], 6, -14, accel=1.6)
    x = layer((0, swell(chant, 0.5), 0), (0, swell(neant(1.2, 0, True, 1), 0.8), -6), (0.15, gems, 0))
    write(m, 'incantation', env(x, 0.02, 0.9, 0.3), 'charge')
    # faille (1,0 s) : le cercle s'ouvre sous la cible : portail reel, grondement de roche sourd
    rumble = lp(region('rumbling-sound-effects/rumbling17.wav', 0.2, 1.0), 900)
    x = layer((0, cut(src(SPACE % 2), 0, 1.0, 0.01, 0.4), 0), (0, rumble, -4), (0.05, cristal(neant(0.9, 3, True, 0)), -10))
    write(m, 'faille', env(x, 0.02, 0.6, 0.4), 'attaque')
    # pointes (0,7 s) : les pointes d'obsidienne jaillissent : pierres qui eclatent, verre, coup sourd
    stones = layer((0, transient(cut(src(RPG + 'stones_01.ogg'), 0, 0.4), 1.5), 0), (0.03, cut(semis(src(RPG + 'stones_03.ogg'), -3), 0, 0.4), -3))
    crack = cut(seg('5-break-crunch-impacts/*', 2), 0, 0.4)
    glass = cut(semis(src('100-cc0-sfx/*/glass_05.ogg'), -2), 0, 0.5)
    x = layer((0, stones, 0), (0, crack, -3), (0.02, cristal(glass, 2800), -6), (0, lp(neant(0.6, -8, False, 1), 1500), -6))
    write(m, 'pointes', x, 'impact')
    # disparition (0,6 s) : le corps s'effiloche : teleportation reelle a l'envers, souffle spectral
    x = layer((0, cut(reverse(src(TELEPORT)), 0, 0.6, 0.02, 0.2), 0), (0, cut(src('ghost-breath/ghostbreath.flac'), 0, 0.6, 0.02, 0.3), -6))
    write(m, 'disparition', glide(x, 1.0, 1.25), 'attaque')
    # apparition (0,6 s) : il se reforme ailleurs : teleportation a l'endroit, eclat cristallin
    x = layer((0, cut(src(TELEPORT), 0, 0.6, 0.005, 0.25), 0), (0.05, cristal(neant(0.5, 6, False, 3), 3000), -6))
    write(m, 'apparition', x, 'attaque')
    # nova (1,0 s) : explosion de neant qui souffle tout autour : drain d'energie reel, souffle de feu, grave
    drain = cut(semis(src('energy-drain/*.ogg'), -4), 0, 1.0, 0.003, 0.4)
    x = layer((0, transient(feu(0, 0.8, -6), 1.6), 0), (0, drain, -4), (0, lowshelf(lp(neant(1.0, -10, False, 0), 1500), 120, 5), -4))
    write(m, 'nova', env(x, 0.003, 0.4, 0.5), 'impact')
    # flottement (2) : la robe glisse sur l'air : souffle doux, frottement de tissu
    for v in range(2):
        w = lp(cut(region('wind-whoosh-loop/*', 0.5 + v, 0.9), 0, 0.9, 0.2, 0.4), 1600)
        cloth = cut(src('20-rustles-dry-leaves/*', 3 + v), 0, 0.5, 0.05, 0.2)
        write(m, f'flottement{v + 1}', layer((0, w, 0), (0.15, lp(cloth, 2500), -10)), 'pas')
    # cri (2) : coup recu : rale de crane, plainte coupee
    for v in range(2):
        x = layer((0, cut(sat(semis(src(ZOMB % ('Yell%d' % (3 + v * 4))), 3), 1.3), 0, 0.6, 0.005, 0.2), 0),
                  (0, cut(spectre(3 + v, 4), 0, 0.5), -8))
        write(m, f'cri{v + 1}', x, 'voix')
    # mort (1,8 s) : longue plainte qui s'eteint, le crane se fend, le neant s'echappe
    x = layer((0, glide(cut(spectre(0, 1.0), 0, 1.7, 0.02, 0.6), 1.0, 0.75), 0), (0.1, cut(src(ZOMB % 'Death2'), 0, 1.0), -4),
              (0.9, cut(semis(src('100-cc0-sfx/*/glass_03.ogg'), -4), 0, 0.5), -8), (0.4, lp(neant(1.3, -6, False, 1), 2200), -8))
    write(m, 'mort', x, 'mort')
    # ambiance (2) : murmure spectral grave, crissement de cristal
    for v in range(2):
        x = layer((0, lp(cut(spectre(2 + v * 2, -3.0), 0, 1.2, 0.1, 0.5), 3000), 0), (0.3, cristal(neant(0.6, 6, False, v)), -14))
        write(m, f'ambiance{v + 1}', x, 'ambiance')


MOBS['necrith'] = necrith


# ------------------------------------------------------------------------------------------------ Golith

BFH = '75-cc0-breaking-falling-hit-sfx/*/bfh1_%s.ogg'


def roche(name, st=0.0):
    """Roche reelle (coups, chutes, eclatements) transposee vers le grave pour un corps de golem."""
    return semis(src(BFH % name), st)


def golith(rng):
    m = 'golith'
    # pas (3) : pied de pierre qui ecrase le sol : pas sur pierre transpose tres bas, coup sourd, gravier
    for v in range(3):
        step = lowshelf(lp(semis(cut(src('different-steps-on-wood-stone-leaves-gravel-and-mud/*/stone01.ogg'), 0, 0.4), -7 - v), 2500), 120, 6)
        thud = lp(cut(roche('rock_hit_01', -10 + v), 0, 0.3), 900)
        grav = cut(semis(src('different-steps-on-wood-stone-leaves-gravel-and-mud/*/gravel.ogg'), -3), 0, 0.3)
        write(m, f'pas{v + 1}', layer((0, thud, 0), (0, step, -3), (0.02, grav, -12)), 'pas')
    # poings (2) : deux blocs qui s'abattent : impacts de roche lourds, grave appuye, eclats
    for v in range(2):
        x = layer((0, transient(lowshelf(roche('rock_hit_01', -8), 100, 6), 1.5), 0), (0.02, roche('rock_breaking_0%d' % (1 + v), -4), -3),
                  (0.0, lp(seg('5-break-crunch-impacts/*', v), 1800), -4), (0.05, cut(src(RPG + 'stones_0%d.ogg' % (2 + v)), 0, 0.5), -8))
        write(m, f'poings{v + 1}', cut(x, 0, 1.0, 0.002, 0.4), 'impact')
    # onde : la pierre roule autour de lui : grondement reel, pluie de cailloux
    rumble = lp(region('rumbling-sound-effects/rumbling18.wav', 0.3, 1.2), 1200)
    pebbles = scatter(rng, 1.0, [cut(src(RPG + 'stones_%02d.ogg' % k), 0, 0.15) for k in (1, 2, 3, 4)], 12, -10, accel=0.5)
    write(m, 'onde', env(layer((0, rumble, 0), (0.05, pebbles, 0)), 0.01, 0.5, 0.6), 'impact')
    # arrache : le bloc s'arrache du sol : roche qui craque et se fend, terre qui tombe, effort grave
    x = layer((0, roche('rock_breaking_03', -6), 0), (0.1, roche('rock_falling_03', -3), -4), (0, lp(sat(semis(src(ROAR), -6), 1.3), 900), -10))
    write(m, 'arrache', cut(x, 0, 1.0, 0.01, 0.4), 'attaque')
    # lancer : souffle d'effort et rocher qui fend l'air
    whoosh = cut(lp(speed(src('air-whoosh/whoosh2_0.wav'), 0.6), 1500), 0, 0.8, 0.01, 0.3)
    grunt = cut(lp(semis(src(CREA + 'grunt_02.ogg'), -9), 1200), 0, 0.5, 0.01, 0.2)
    write(m, 'lancer', layer((0, whoosh, 0), (0, grunt, -4)), 'attaque')
    # rocher (2) : le rocher se fracasse : eclatement de roche, chute de gravats
    for v in range(2):
        x = layer((0, transient(roche('rock_breaking_0%d' % (1 + v), -3), 1.4), 0), (0.04, roche('rock_falling_0%d' % (5 + v), -2), -3),
                  (0, lowshelf(lp(roche('hit_0%d' % (3 + v), -8), 800), 90, 5), -3))
        write(m, f'rocher{v + 1}', cut(x, 0, 1.1, 0.002, 0.4), 'impact')
    # pics (2) : une pointe d'obsidienne perce le sol : craquement sec, verre sombre, petit eclat de neant
    for v in range(2):
        x = layer((0, transient(cut(roche('rock_hit_01', 2 + v * 2), 0, 0.3), 1.5), 0), (0.0, cut(semis(src('100-cc0-sfx/*/glass_0%d.ogg' % (2 + v)), -5), 0, 0.35), -6),
                  (0.02, cristal(neant(0.3, 2 + v, False, v)), -14))
        write(m, f'pics{v + 1}', x, 'impact')
    # grondement : le golem gronde en s'armant : roche qui frotte, grave de bete
    x = layer((0, lp(region('rumbling-sound-effects/rumbling20.wav', 0.2, 1.0), 900), 0), (0, lp(sat(semis(src(ROAR), -8), 1.2), 700), -6))
    write(m, 'grondement', env(x, 0.05, 0.5, 0.4), 'charge')
    # degats (2) : la pierre se fend : coup, craquelure, gravier
    for v in range(2):
        x = layer((0, cut(roche('rock_hit_01', -4 + v * 2), 0, 0.3), 0), (0.02, cut(roche('breaking_0%d' % (1 + v), 0), 0, 0.4), -4),
                  (0.05, cut(src(RPG + 'stones_0%d.ogg' % (1 + v)), 0, 0.3), -8))
        write(m, f'degats{v + 1}', x, 'voix')
    # mort : il s'ecroule en blocs : grand grondement, chute de rochers, le neant s'eteint
    fall = layer((0, roche('rock_falling_08', -4), 0), (0.5, roche('rock_falling_09', -6), -2), (1.0, transient(lowshelf(roche('rock_hit_01', -10), 90, 6), 1.4), 0))
    x = layer((0, lp(region('rumbling-sound-effects/rumbling22.wav', 0.1, 2.0), 1000), -4), (0.1, fall, 0), (0.2, lp(neant(1.4, -10, False, 1), 1800), -10))
    write(m, 'mort', cut(x, 0, 2.2, 0.01, 0.6), 'mort')
    # ambiance (2) : craquements de pierre lents, souffle grave du coeur
    for v in range(2):
        x = layer((0, cut(roche('misc_0%d' % (2 + v), -6), 0, 0.6), -2), (0.2, lp(region('rumbling-sound-effects/rumbling2%d.wav' % (3 + v), 0.2, 0.9), 800), -6),
                  (0.3, cristal(neant(0.5, 3, False, v)), -16))
        write(m, f'ambiance{v + 1}', cut(x, 0, 1.2, 0.02, 0.4), 'ambiance')


MOBS['golith'] = golith
