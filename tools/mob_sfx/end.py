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


# ------------------------------------------------------------------------------------------------ Javelith

RPGP = 'rpg-sound-pack/rpg_sound_pack/RPG Sound Pack/%s.wav'
KEN = '50-rpg-sound-effects/RPGsounds_Kenney/OGG/%s.ogg'
SWISH = 'swishes-sound-pack/*swish-%d.wav'


def javelith(rng):
    m = 'javelith'
    # javelot (2) : lancer : sifflement tendu (deux swishs reels accelerees), cliquetis d'armure, souffle de neant
    for v in range(2):
        w = cut(hp(speed(src(SWISH % (3 + v * 4)), 1.25), 300), 0, 0.45, 0.003, 0.2)
        arm = cut(src(RPGP % 'inventory/chainmail1'), 0, 0.3, 0.003, 0.1)
        x = layer((0, w, 0), (0, arm, -10), (0.05, glide(cristal(neant(0.5, 6, False, v)), 1.0, 1.3), -9))
        write(m, f'javelot{v + 1}', x, 'attaque')
    # impact (2) : le javelot se plante : coup sec de lame, eclat de verre sombre
    for v in range(2):
        x = layer((0, transient(cut(src('20-sword-sound-effects-attacks-and-clashes/*sword.%d.ogg' % (3 + v * 3)), 0, 0.35), 1.4), 0),
                  (0, cut(roche('rock_hit_01', 3 + v), 0, 0.25), -6), (0.01, cristal(cut(semis(src('100-cc0-sfx/*/glass_0%d.ogg' % (3 + v)), 3), 0, 0.3)), -10))
        write(m, f'impact{v + 1}', x, 'impact')
    # eventail : les eclats fusent : balayage d'air large, gerbe de cristal qui tinte
    sweep = cut(hp(speed(src(SWISH % 11), 0.9), 200), 0, 0.6, 0.005, 0.25)
    gems = scatter(rng, 0.35, [cristal(cut(semis(src(RPG + 'item_gem_0%d.ogg' % k), 5), 0, 0.15), 3400) for k in (1, 2, 3, 4)], 16, -6)
    write(m, 'eventail', layer((0, sweep, 0), (0.02, gems, 0), (0, cristal(neant(0.5, 4, False, 1)), -10)), 'attaque')
    # eclat (2) : un eclat se brise : verre fin aigu
    for v in range(2):
        g = cut(semis(src('100-cc0-sfx/*/glass_0%d.ogg' % (2 + v * 2)), 7 + v), 0, 0.3)
        write(m, f'eclat{v + 1}', layer((0, cristal(g, 3800), 0), (0, cut(neant(0.25, 8, False, v), 0, 0.25), -12)), 'detail')
    # balise : lancer en cloche : swish lent qui monte, ronronnement de neant
    w = cut(glide(hp(src(SWISH % 6), 200), 0.8, 1.15), 0, 0.6, 0.01, 0.25)
    write(m, 'balise', layer((0, w, 0), (0.05, glide(neant(0.7, 0, False, 2), 0.9, 1.2), -6)), 'attaque')
    # saut : teleportation : sort de teleportation reel a l'envers puis a l'endroit
    x = layer((0, cut(reverse(src(TELEPORT)), 0, 0.35, 0.01, 0.05), 0), (0.3, cut(semis(src(TELEPORT), 2), 0, 0.4, 0.003, 0.2), -2))
    write(m, 'saut', x, 'attaque')
    # reception : retombe accroupi en frappant le sol : coup sourd, armure, souffle de neant
    x = layer((0, transient(lowshelf(cut(roche('rock_hit_01', -5), 0, 0.4), 100, 5), 1.4), 0), (0, cut(src(RPGP % 'inventory/armor-light'), 0, 0.4), -6),
              (0, lp(neant(0.8, -6, False, 0), 2200), -6))
    write(m, 'reception', x, 'impact')
    # pas (3) : pas en armure legere : pas reels + cotte qui tinte
    for v in range(3):
        st = cut(src(KEN % ('footstep0%d' % (2 + v * 2))), 0, 0.3)
        mail = cut(src(RPGP % 'inventory/chainmail1'), 0.05 * v, 0.2, 0.005, 0.1)
        write(m, f'pas{v + 1}', layer((0, st, 0), (0.01, mail, -12)), 'pas')
    # cri (2) : grognement etouffe par le heaume (resonance metallique)
    for v in range(2):
        g = cut(src('zombie-skeleton-monster-voice-effects/*/*/humanYell%d.wav' % (2 + v * 2)), 0, 0.6, 0.005, 0.2)
        write(m, f'cri{v + 1}', body(lp(g, 3500), 700, q=7, gain_db=6, harmonics=3), 'voix')
    # mort : rale dans le heaume, armure qui tombe, le neant s'echappe
    death = body(lp(cut(src('zombie-skeleton-monster-voice-effects/*/*/humanDeath1.wav'), 0, 1.2, 0.01, 0.4), 3500), 700, q=7, gain_db=5)
    x = layer((0, death, 0), (0.8, cut(src(RPGP % 'inventory/armor-light'), 0, 0.5), -2), (1.0, cut(roche('rock_hit_01', -3), 0, 0.3), -6),
              (0.5, lp(neant(1.0, -6, False, 1), 2200), -8))
    write(m, 'mort', x, 'mort')
    # ambiance (2) : souffle lent sous le heaume, cliquetis d'armure
    for v in range(2):
        br = body(lp(cut(src('ghost-breath/ghostbreath.flac'), 0.4 * v, 1.0, 0.1, 0.4), 2500), 650, q=6, gain_db=5, harmonics=2)
        x = layer((0, br, 0), (0.5, cut(src(RPGP % 'inventory/chainmail1'), 0, 0.3), -12))
        write(m, f'ambiance{v + 1}', x, 'ambiance')


MOBS['javelith'] = javelith


# ------------------------------------------------------------------------------------------------ Fendith

SWORD = '20-sword-sound-effects-attacks-and-clashes/*sword.%d.ogg'
CLASH = '20-sword-sound-effects-attacks-and-clashes/*sword_clash.%d.ogg'


def fendith(rng):
    m = 'fendith'
    # taillade (3) : lame qui fend l'air : vrais coups d'epee, sifflement aigu, fil de neant qui chante
    for v in range(3):
        sw = cut(src(SWORD % (1 + v * 3)), 0, 0.45, 0.003, 0.2)
        wh = cut(hp(speed(src(SWISH % (2 + v * 3)), 1.15), 400), 0, 0.35, 0.003, 0.15)
        x = layer((0, sw, 0), (0, wh, -4), (0.02, cristal(neant(0.35, 7 + v, False, v), 3600), -12))
        write(m, f'taillade{v + 1}', x, 'attaque')
    # touche (2) : la lame mord : choc de lame reel, coup sourd
    for v in range(2):
        x = layer((0, cut(src(CLASH % (2 + v * 4)), 0, 0.4, 0.002, 0.2), -2), (0, transient(cut(seg('37-hitspunches/hit.mp3', 12 + v * 5), 0, 0.2), 1.3), 0))
        write(m, f'touche{v + 1}', x, 'impact')
    # disparition : s'evanouit : teleportation reelle a l'envers, courte
    write(m, 'disparition', layer((0, cut(reverse(semis(src(TELEPORT), 3)), 0, 0.4, 0.01, 0.1), 0),
                                  (0.3, cut(semis(src(TELEPORT), 5), 0, 0.3, 0.003, 0.15), -4)), 'attaque')
    # estoc : fente : lame qui perce (choc + glissement metallique), souffle de neant qui jaillit
    x = layer((0, cut(src(SWORD % 8), 0, 0.5, 0.002, 0.2), 0), (0.02, cut(src(CLASH % 9), 0.05, 0.4, 0.002, 0.2), -6),
              (0, glide(cristal(neant(0.5, 3, False, 2)), 1.0, 1.4), -8))
    write(m, 'estoc', x, 'attaque')
    # tourbillon : deux tours de lames : sifflements qui se repetent en accelerant, vent de neant
    whirl = np.zeros(1)
    for k, t in enumerate((0.0, 0.16, 0.3, 0.42, 0.53, 0.63)):
        w = cut(hp(speed(src(SWISH % (1 + k % 5)), 1.2 + 0.05 * k), 300), 0, 0.3, 0.003, 0.12)
        whirl = layer((0, whirl, 0), (t, w, -2 - k * 0.3))
    x = layer((0.15, whirl, 0), (0, swell(lp(neant(1.0, -2, True, 3), 2600), 0.4), -8))
    write(m, 'tourbillon', x, 'attaque')
    # pas (3) : pas legers et rapides
    for v in range(3):
        write(m, f'pas{v + 1}', semis(cut(src(KEN % ('footstep0%d' % (1 + v * 2))), 0, 0.25), 2), 'pas')
    # cri (2) : sifflement rauque derriere le masque
    for v in range(2):
        g = cut(src('zombie-skeleton-monster-voice-effects/*/*/zombieYell%d.wav' % (6 + v * 2)), 0, 0.5, 0.005, 0.2)
        write(m, f'cri{v + 1}', body(hp(semis(g, 4), 250), 1200, q=6, gain_db=4, harmonics=2), 'voix')
    # mort : rale, lames qui tombent au sol, neant qui s'echappe
    death = body(cut(semis(src('zombie-skeleton-monster-voice-effects/*/*/zombieDeath3.wav'), 3), 0, 1.0, 0.01, 0.4), 1100, q=6, gain_db=4)
    x = layer((0, death, 0), (0.7, cut(src(CLASH % 3), 0, 0.4), -6), (0.85, cut(src(CLASH % 5), 0, 0.4), -8), (0.4, lp(neant(1.0, -6, False, 0), 2200), -8))
    write(m, 'mort', x, 'mort')
    # ambiance (2) : lames qui tintent l'une contre l'autre, souffle bref
    for v in range(2):
        x = layer((0, cut(semis(src(CLASH % (7 + v)), 3), 0, 0.5), -6), (0.2, cut(lp(src('ghost-breath/ghostbreath.flac'), 3000), 0.5, 0.7, 0.1, 0.3), -4))
        write(m, f'ambiance{v + 1}', x, 'ambiance')


MOBS['fendith'] = fendith


# ------------------------------------------------------------------------------------------------ Nihilarque (boss)

def nihilarque(rng):
    m = 'nihilarque'
    # eveil (2,4 s) : le titan se deplie : grondement de roche, longue aspiration de neant qui monte, plainte spectrale grave
    rumble = lp(region('rumbling-sound-effects/rumbling17.wav', 0.0, 2.4), 1000)
    x = layer((0, rumble, -2), (0, swell(glide(neant(2.2, -8, True, 1), 0.85, 1.15), 1.6), -4),
              (0.4, lp(cut(spectre(0, -6.0), 0, 2.0, 0.2, 0.6), 2400), -6), (1.6, cristal(neant(0.8, 2, False, 3)), -10))
    write(m, 'eveil', env(x, 0.1, 1.6, 0.6), 'charge')
    # rugissement (2,0 s) : rugissement de monstre profond transpose, double voix spectrale, souffle de neant expulse
    roar = cut(semis(src(ROAR), -3), 0, 2.0, 0.005, 0.7)
    x = layer((0, sat(lowshelf(roar, 120, 4), 1.3), 0), (0.05, cut(spectre(2, -4.0), 0, 1.6, 0.05, 0.6), -6),
              (0.0, lp(neant(1.6, -10, False, 0), 2500), -6), (0.1, cristal(neant(0.9, 4, False, 2)), -12))
    write(m, 'rugissement', x, 'voix', wet_db=-7)
    # fauchage : la glaive fend l'air : grand sifflement grave, lame de neant qui chante
    sw = cut(lp(speed(src(SWISH % 3), 0.7), 5000), 0, 0.7, 0.003, 0.3)
    x = layer((0, sw, 0), (0.05, cut(semis(src(SWORD % 5), -6), 0, 0.6, 0.002, 0.3), -4), (0, cristal(neant(0.6, 0, False, 2), 2200), -8),
              (0.0, cut(lp(speed(src('air-whoosh/whoosh2_0.wav'), 0.55), 1600), 0, 0.8, 0.01, 0.3), -4))
    write(m, 'fauchage', x, 'attaque')
    # orbes (1,0 s) : l'orbe se forme : aspiration de neant, petillement de gemmes, sort sombre qui part
    gems = scatter(rng, 0.8, [cristal(cut(semis(src(RPG + 'item_gem_0%d.ogg' % k), 5), 0, 0.12), 3600) for k in (1, 2, 3, 4)], 7, -14, accel=1.4)
    x = layer((0, swell(neant(0.9, -2, True, 1), 0.7), 0), (0.1, gems, 0), (0.85, semis(cut(seg(DARK, 1), 0, 0.5, 0.003, 0.2), -3), -2))
    write(m, 'orbes', env(x, 0.02, 0.9, 0.3), 'charge')
    # failles (1,4 s) : les paumes s'abattent : coup sourd de roche, portails qui s'ouvrent en chapelet
    x = layer((0.85, transient(lowshelf(roche('rock_hit_01', -9), 100, 6), 1.5), 0), (0.0, swell(cut(src(SPACE % 3), 0, 1.0, 0.05, 0.3), 0.8), -6),
              (0.9, cut(src(SPACE % 2), 0, 1.0, 0.01, 0.4), -2), (0.9, lp(region('rumbling-sound-effects/rumbling18.wav', 0.2, 1.0), 900), -4))
    write(m, 'failles', cut(x, 0, 2.0, 0.01, 0.5), 'attaque')
    # pics : la glaive se plante : choc de pierre, craquement qui file, verre sombre
    x = layer((0, transient(roche('rock_breaking_02', -5), 1.4), 0), (0.02, cut(roche('rock_hit_01', -8), 0, 0.4), -2),
              (0.05, cut(semis(src('100-cc0-sfx/*/glass_05.ogg'), -5), 0, 0.5), -6), (0.0, lp(neant(0.8, -8, False, 1), 1800), -6))
    write(m, 'pics', cut(x, 0, 1.2, 0.002, 0.4), 'impact')
    # appel (1,6 s) : cri de ralliement : rugissement court + plainte qui monte, cloche de cristal
    x = layer((0, cut(sat(semis(src(CREA + 'roar_02.ogg'), -6), 1.3), 0, 1.2, 0.005, 0.4), 0), (0.1, glide(cut(spectre(4, -2.0), 0, 1.4, 0.05, 0.5), 0.9, 1.2), -6),
              (0.2, cristal(neant(1.2, 5, False, 3), 3000), -8))
    write(m, 'appel', x, 'voix')
    # singularite (1,8 s) : trou noir : aspiration enorme a l'envers, grave qui enfle, vent qui tourne
    wind = lp(cut(region('wind-whoosh-loop/*', 0.2, 1.8), 0, 1.8, 0.3, 0.3), 1800)
    x = layer((0, swell(lowshelf(lp(neant(1.8, -14, True, 0), 1600), 100, 6), 1.5), 0), (0, swell(wind, 1.2), -4),
              (0, swell(glide(cristal(neant(1.8, 0, True, 2)), 0.8, 1.3), 1.4), -10))
    write(m, 'singularite', env(x, 0.2, 1.4, 0.2), 'charge')
    # implosion : tout eclate : drain d'energie, souffle de feu grave, verre et pierres qui volent
    drain = cut(semis(src('energy-drain/*.ogg'), -6), 0, 1.2, 0.003, 0.5)
    stones = scatter(rng, 0.8, [cut(src(RPG + 'stones_%02d.ogg' % k), 0, 0.15) for k in (1, 2, 3, 4)], 12, -10, accel=0.4)
    x = layer((0, transient(feu(0, 1.0, -9), 1.7), 0), (0, drain, -3), (0, lowshelf(roche('rock_breaking_03', -8), 90, 6), -3),
              (0.05, cut(semis(src('100-cc0-sfx/*/glass_03.ogg'), -6), 0, 0.6), -6), (0.1, stones, 0))
    write(m, 'implosion', cut(env(x, 0.002, 0.6, 0.6), 0, 1.6), 'impact')
    # flottement (2) : la robe immense glisse : souffle lent, tissu
    for v in range(2):
        w = lp(cut(region('wind-whoosh-loop/*', 0.3 + v, 1.1), 0, 1.1, 0.25, 0.5), 1200)
        cloth = cut(semis(src('20-rustles-dry-leaves/*', 2 + v), -4), 0, 0.6, 0.05, 0.3)
        write(m, f'flottement{v + 1}', layer((0, w, 0), (0.2, lp(cloth, 2000), -10)), 'pas')
    # cri (2) : coup recu : grondement bref de bete profonde, plainte coupee
    for v in range(2):
        x = layer((0, cut(sat(semis(src(ROAR), -1 + 2 * v), 1.3), 0.1, 0.7, 0.005, 0.25), 0), (0, cut(spectre(1 + v, -2.0), 0, 0.5), -8))
        write(m, f'cri{v + 1}', x, 'voix')
    # mort (3,0 s) : longue plainte qui s'eteint, la couronne se brise, le corps s'effondre, le neant s'echappe
    x = layer((0, glide(cut(spectre(0, -4.0), 0, 2.6, 0.02, 0.9), 1.0, 0.7), 0), (0.05, cut(semis(src(ROAR), -5), 0, 1.4, 0.01, 0.6), -4),
              (0.5, cut(semis(src('100-cc0-sfx/*/glass_03.ogg'), -3), 0, 0.6), -4), (1.6, roche('rock_falling_08', -6), -4),
              (0.6, lp(neant(2.2, -8, False, 1), 2000), -6))
    write(m, 'mort', cut(x, 0, 3.2, 0.01, 0.8), 'mort')
    # ambiance (2) : murmure grave dans le vide, eclats qui tintent en orbite
    for v in range(2):
        x = layer((0, lp(cut(spectre(3 + v, -6.0), 0, 1.6, 0.2, 0.6), 2200), 0), (0.4, cristal(neant(0.7, 7, False, v), 3400), -12))
        write(m, f'ambiance{v + 1}', x, 'ambiance')

    # ---- boss final (26/12) : nouvelles attaques et mecaniques
    # rayon (3,0 s) : le troisieme oeil se charge (aspiration montante) puis crache un rayon : souffle de feu grave tenu + crepitement
    charge = swell(glide(cristal(neant(1.0, -2, True, 2)), 0.8, 1.4), 0.9)
    jet = layer((0, lowshelf(lp(feu(3, 2.0, -8), 2600), 100, 5), 0), (0, lp(cut(region('wind-whoosh-loop/*', 0.1, 2.0), 0, 2.0, 0.05, 0.4), 2000), -6),
                (0, cristal(neant(1.8, 3, False, 3), 3200), -10))
    write(m, 'rayon', cut(layer((0, charge, -2), (0.95, jet, 0)), 0, 3.0, 0.01, 0.6), 'attaque')
    # meteores (1,6 s) : le ciel se dechire : portail spatial a l'endroit, carillon d'etoiles qui monte
    gems = scatter(rng, 1.2, [cristal(cut(semis(src(RPG + 'item_gem_0%d.ogg' % k), 2), 0, 0.15), 3000) for k in (1, 2, 3, 4)], 10, -12, accel=1.2)
    x = layer((0, swell(cut(src(SPACE % 1), 0, 1.6, 0.05, 0.5), 1.0), 0), (0.3, gems, 0), (0.6, lp(neant(1.0, -10, False, 1), 2200), -6))
    write(m, 'meteores', env(x, 0.05, 1.2, 0.4), 'charge')
    # impact_etoile (2) : une etoile s'ecrase : choc de roche grave, verre, feu qui souffle
    for v in range(2):
        x = layer((0, transient(lowshelf(roche('rock_hit_01', -7 - v), 100, 6), 1.5), 0), (0, transient(feu(v, 0.7, -9), 1.3), -3),
                  (0.02, cut(semis(src('100-cc0-sfx/*/glass_0%d.ogg' % (3 + 2 * v)), -4), 0, 0.5), -8))
        write(m, f'impact_etoile{v + 1}', cut(x, 0, 1.0, 0.002, 0.4), 'impact')
    # egide (2,0 s) : l'egide se ferme : grand portail a l'envers qui enfle, cloche de cristal grave, souffle qui tourne
    x = layer((0, swell(lowshelf(lp(neant(2.0, -12, True, 1), 1800), 100, 5), 1.4), 0), (0.2, cristal(neant(1.6, -3, False, 2), 1800), -6),
              (0.0, swell(lp(cut(region('wind-whoosh-loop/*', 0.4, 2.0), 0, 2.0, 0.3, 0.6), 1500), 1.2), -6))
    write(m, 'egide', env(x, 0.1, 1.6, 0.4), 'charge')
    # egide_coup (2) : un coup glisse sur l'egide : tintement de cristal etouffe
    for v in range(2):
        x = layer((0, cristal(cut(semis(src(RPG + 'item_gem_0%d.ogg' % (1 + v)), -6), 0, 0.3), 1600), 0), (0, cut(semis(src(SWORD % (3 + v)), -9), 0, 0.3), -10))
        write(m, f'egide_coup{v + 1}', cut(x, 0, 0.4, 0.002, 0.2), 'impact')
    # ancre (1,4 s) : des cristaux surgissent du sol : roche qui se fend, portail montant
    x = layer((0, lowshelf(roche('rock_breaking_02', -6), 100, 4), 0), (0.1, swell(cristal(neant(1.2, 0, True, 3), 2400), 0.9), -4))
    write(m, 'ancre', cut(x, 0, 1.4, 0.005, 0.5), 'attaque')
    # ancre_brisee (1,2 s) : un cristal vole en eclats : verre, pierres, neant qui s'echappe
    stones = scatter(rng, 0.6, [cut(src(RPG + 'stones_%02d.ogg' % k), 0, 0.15) for k in (1, 2, 3, 4)], 10, -8, accel=0.4)
    x = layer((0, cut(src('100-cc0-sfx/*/glass_03.ogg'), 0, 0.7), 0), (0.02, cut(semis(src('100-cc0-sfx/*/glass_05.ogg'), -3), 0, 0.6), -3),
              (0.05, stones, 0), (0.05, cristal(neant(1.0, 2, False, 0)), -6))
    write(m, 'ancre_brisee', cut(x, 0, 1.2, 0.002, 0.5), 'impact')
    # effondrement (2,0 s) : le colosse s'ecrase : rugissement de douleur, grosse chute de roche, la cuirasse qui s'ouvre (metal)
    x = layer((0, cut(sat(semis(src(ROAR), -4), 1.3), 0, 1.0, 0.005, 0.5), 0), (0.45, transient(lowshelf(roche('rock_falling_08', -6), 90, 6), 1.5), 0),
              (0.5, lp(region('rumbling-sound-effects/rumbling17.wav', 0.0, 1.4), 900), -2), (1.0, cut(semis(src(SWORD % 2), -10), 0, 0.8), -6))
    write(m, 'effondrement', cut(x, 0, 2.2, 0.005, 0.6), 'impact')
    # coeur (2) : le coeur est frappe : battement sourd enorme, eclat de neant
    for v in range(2):
        x = layer((0, transient(lowshelf(lp(roche('rock_hit_01', -12 + v), 700), 80, 8), 1.6), 0), (0.0, cristal(neant(0.5, 6 + v, False, v + 1), 3000), -6))
        write(m, f'coeur{v + 1}', cut(x, 0, 0.7, 0.002, 0.3), 'impact')
    # cataclysme (2,4 s) : tout explose : souffle de feu enorme, drain, roche qui s'effondre partout
    drain = cut(semis(src('energy-drain/*.ogg'), -8), 0, 1.6, 0.003, 0.6)
    x = layer((0, transient(feu(4, 1.6, -11), 1.8), 0), (0, drain, -3), (0, lowshelf(roche('rock_breaking_03', -9), 90, 6), -2),
              (0.3, lp(region('rumbling-sound-effects/rumbling18.wav', 0.0, 2.0), 900), -3))
    write(m, 'cataclysme', cut(env(x, 0.002, 1.0, 1.0), 0, 2.4), 'impact')
    # transformation (3,6 s) : il se replie (aspiration immense), puis eclate : rugissement double, explosion de cristal
    x = layer((0, swell(lowshelf(lp(neant(2.4, -14, True, 0), 1600), 100, 6), 2.0), 0), (0.2, swell(glide(cristal(neant(2.2, -2, True, 2)), 0.7, 1.5), 1.8), -8),
              (2.35, cut(sat(semis(src(ROAR), -5), 1.4), 0, 1.2, 0.005, 0.6), 0), (2.4, cut(src('100-cc0-sfx/*/glass_03.ogg'), 0, 0.7), -4),
              (2.4, transient(feu(5, 1.0, -10), 1.6), -3))
    write(m, 'transformation', cut(x, 0, 3.6, 0.01, 0.8), 'voix')
    # ultime (3,4 s) : les etoiles convergent (vent et carillon qui montent) puis la glaive s'abat : choc titanesque
    gems2 = scatter(rng, 2.0, [cristal(cut(semis(src(RPG + 'item_gem_0%d.ogg' % k), 0), 0, 0.15), 3000) for k in (1, 2, 3, 4)], 16, -14, accel=2.0)
    x = layer((0, swell(lp(cut(region('wind-whoosh-loop/*', 0.0, 2.6), 0, 2.6, 0.3, 0.2), 2200), 2.2), -2), (0.4, gems2, 0),
              (0.2, swell(glide(neant(2.3, -6, True, 1), 0.8, 1.3), 2.1), -6),
              (2.55, transient(lowshelf(roche('rock_breaking_02', -9), 90, 7), 1.7), 0), (2.55, transient(feu(6, 0.8, -10), 1.5), -3))
    write(m, 'ultime', cut(x, 0, 3.4, 0.01, 0.6), 'impact')


MOBS['nihilarque'] = nihilarque
