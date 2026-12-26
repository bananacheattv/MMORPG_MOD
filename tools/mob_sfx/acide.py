# -*- coding: utf-8 -*-
"""Sons de la famille du Pallastre (acide) : Pallastre, Veneflore, Ailestre, Bourdastre, Scolastre.

Chaque son est un montage d'enregistrements reels (voir engine.py). Les noms et durees suivent les anciens sons
(sounds.json inchange) et les instants cles collent aux animations (ex. claquement de la morsure du Scolastre a 0,5 s).
"""
import numpy as np

from engine import (add, body, bp, cut, doubler, env, fade, glide, hit, hp, layer, lowshelf, lp, norm, nseg, peak, region,
                    reverse, sat, scatter, seg, semis, speed, src, swell, transient, tremolo, write, write_loop)

# ------------------------------------------------------------------------------------------------ matieres communes
CREA = '80-cc0-creature-sfx/*/'
CREA2 = '80-cc0-creture-sfx-2/*/'
WATER = '40-cc0-water-splash-slime-sfx/*/'
MUD = '25-cc0-mud-sfx/*/'
BFH = '75-cc0-breaking-falling-hit-sfx/*/'
SFX = '100-cc0-sfx/*/'
SFX2 = '100-cc0-sfx-2/*/'


def slime(i):
    return src(WATER + f'slime_{i:02d}.ogg')


def splash(i):
    return src(WATER + f'splash_{i:02d}.ogg')


def mud(i):
    return src(MUD + f'mud_{i:02d}.ogg')


def steam(i=0, dur=0.6):
    """Sifflement de vapeur reel, assombri (gresillement de l'acide)."""
    x = src('steam-release-sounds/*Marker #%d.wav' % (1 + i % 5))
    return lp(hp(cut(x, 0.0, dur, 0.01, dur * 0.6), 1200), 7000)


def boil(start, dur, i=0):
    """Bouillonnement reel (casserole) : la flaque d'acide qui ronge."""
    return region('boiling-water-loops/cooking_without_cover_01.ogg', start, dur) if i == 0 else \
        region('swamp-environment-audio/*bubbling_%d.ogg' % (1 + i % 4), start, dur)


def pops(rng, n=4):
    """Petites bulles reelles qui eclatent."""
    base = [src(WATER + 'bubble_0%d.ogg' % k) for k in (1, 2, 3)] + [src('bubbles-pop/pop.ogg')]
    return [cut(semis(base[rng.integers(len(base))], rng.uniform(-5, 4)), 0, 0.18, 0.001, 0.08) for _ in range(n)]


def wet_squish(i):
    return seg('8-wet-squish-slurp-impacts/im.mp3', i)


def rustle(i, dur=None):
    x = seg('20-rustles-dry-leaves/*.mp3', i)
    return x if dur is None else cut(x, 0, dur, 0.005, min(0.15, dur / 2))


def crack_wood(i):
    return src(BFH + 'bfh1_wood_breaking_0%d.ogg' % (1 + i % 5))


def rock_break(i):
    return src(BFH + 'bfh1_rock_breaking_0%d.ogg' % (1 + i % 3))


def rock_fall(i):
    return src(BFH + 'bfh1_rock_falling_0%d.ogg' % (1 + i % 6))


def glass_tick(rng):
    g = src(SFX2 + 'sfx100v2_glass_0%d.ogg' % rng.integers(1, 7))
    return hp(cut(semis(g, rng.uniform(2, 7)), 0, 0.12, 0.0005, 0.08), 2500)


def clicks(rng):
    """Cliquetis de chitine : os et petits chocs secs, tres courts."""
    out = []
    for k in range(10):
        b = src('bones-rattle/*%d.ogg' % k)
        out.append(hp(cut(semis(b, rng.uniform(4, 10)), 0, 0.05, 0.0005, 0.03), 1500))
    return out


def flap(i, rate=1.0):
    """Un battement d'aile reel (grandes ailes) acceleree pour une petite creature."""
    x = hit('dragon-flap-0/*dragonflap.wav', i, maxlen=0.4, delta=0.08)
    return hp(speed(x, rate), 180)


def buzz(rng, dur, st=-9.0, start=None, var=0):
    """Bourdonnement : vraies mouches enregistrees, transposees vers le grave (insecte de la taille d'un chien)."""
    f = 'swamp-environment-audio/*fly_%d.ogg' % (2 + var % 2)
    raw = region(f, rng.uniform(0.5, 3.5) if start is None else start, dur * 2 ** (-st / 12) + 0.1)
    x = semis(raw, st)
    x = doubler(x, rng, voices=2, cents=25, spread_ms=9, gain_db=-4)
    return lowshelf(peak(x, 230, 4, 1.2), 200, 3)[:int(dur * 44100)]


# ------------------------------------------------------------------------------------------------ Pallastre

def pallastre(rng):
    m = 'pallastre'
    # charge (1,05 s) : aspiration (eclaboussures inversees), gorge qui gronde et gargouillis qui accelere jusqu'au crachat
    inhale = add(reverse(cut(splash(7), 0, 0.9)), (0.25, reverse(cut(slime(9), 0, 0.6)), -4))
    throat = swell(lp(semis(src(CREA2 + 'grunt_07.ogg'), -6), 900), 0.8)
    gurg = swell(boil(2.0, 1.0), 0.9)
    gargle = scatter(rng, 0.8, pops(rng, 8), 6, -6, start=0.15, accel=4)
    x = layer((0, swell(inhale, 0.95), -2), (0.05, throat, -5), (0.0, gurg, -9), (0, gargle, -4))[:int(1.08 * 44100)]
    write(m, 'charge', fade(swell(x, 1.0), 0.002, 0.03), 'charge')          # tension jusqu'au crachat, coupe nette

    # crachat (3) : vrai crachat + paquet de bave + petit coup sourd dans la gorge
    for v, (sp, sl, md) in enumerate(((1, 5, 14), (2, 8, 16), (3, 10, 4))):
        jet = transient(src(CREA + 'spit_0%d.ogg' % sp), 0.8)
        glob_ = semis(slime(sl), rng.uniform(-4, -2))
        thump = lp(semis(mud(md), -5), 400)
        write(m, f'crachat{v + 1}', layer((0, jet, 0), (0.02, glob_, -4), (0, thump, -6)), 'attaque')

    # impact (2) : flaque qui s'ecrase, bave, et la vapeur d'acide qui siffle en retombant
    for v, (sp, sl) in enumerate(((4, 3), (13, 15))):
        x = layer((0, semis(splash(sp), -3), 0), (0.01, slime(sl), -4), (0.04, steam(v, 0.8), -12),
                  (0.03, scatter(rng, 0.4, pops(rng, 6), 14, -10), 0))
        write(m, f'impact{v + 1}', x, 'impact')

    # flaque (boucle 2 s) : bouillonnement reel + petites bulles epaisses + vapeur tres discrete
    x = layer((0, boil(3.0, 2.3), -2), (0, boil(1.0, 2.3, 3), -8), (0, lp(steam(2, 2.3), 4000), -22))
    write_loop(m, 'flaque', x[:int(2.25 * 44100)])

    # bulle (4) : grosse bulle qui crève + bave
    for v in range(4):
        b = semis(src(WATER + 'bubble_0%d.ogg' % (1 + v % 3)), -3 - 2 * v)
        write(m, f'bulle{v + 1}', layer((0, cut(b, 0, 0.35), 0), (0.03, cut(semis(slime(12 + v % 4), -4), 0, 0.2), -10)), 'detail')

    # mort : rale qui retombe, gorge pleine d'acide, corps qui s'affaisse dans un bruit de bave
    rale = glide(semis(src(CREA2 + 'die_03.ogg'), -5), 1.0, 0.75)
    gurg = env(boil(5.0, 1.2, 1), 0.05, 0.4, 0.6)
    exhale = env(semis(src(CREA + 'breath.ogg'), -6), 0.1, 0.2, 0.4)
    collapse = semis(mud(17), -4)
    write(m, 'mort', layer((0, sat(rale, 1.6), 0), (0.2, gurg, -8), (0.55, collapse, -4), (0.8, exhale, -10)), 'mort')

    # cri (2) : grognement de douleur grave et humide
    for v, h in enumerate(('hurt_04', 'hurt_05')):
        voice = sat(semis(src(CREA + h + '.ogg'), -5 - v), 1.4)
        write(m, f'cri{v + 1}', layer((0, voice, 0), (0.02, cut(slime(6 + v), 0, 0.3), -9)), 'voix')

    # ambiance (2) : souffle mineral et gargouillis paisibles
    for v in range(2):
        sn = semis(src(CREA + ('snore.ogg' if v == 0 else 'burble_01.ogg')), -7)
        x = layer((0, lp(sn, 2500), 0), (0.2, env(boil(7.0 + v, 1.0), 0.2, 0.3, 0.5), -10))
        write(m, f'ambiance{v + 1}', x, 'ambiance')


# ------------------------------------------------------------------------------------------------ Veneflore

def veneflore(rng):
    m = 'veneflore'
    # graines (0,5 s) : la corolle crache 5 graines (petits crachats secs) dans un froissement de petales
    puffs = [cut(semis(src(CREA + 'spit_03.ogg'), rng.uniform(2, 5)), 0, 0.15, 0.001, 0.07) for _ in range(5)]
    x = layer((0, rustle(4, 0.45), -8), *[(0.02 + k * rng.uniform(0.05, 0.08), puffs[k], -2 - k) for k in range(5)],
              (0, cut(src(SFX2 + 'sfx100v2_air_02.ogg'), 0, 0.3), -10))
    write(m, 'graines', x, 'attaque')

    # impact (2, joue a 0,6 de hauteur) : la coque de la graine claque et eclate dans un peu de bave
    for v in range(2):
        x = layer((0, hp(semis(src(SFX2 + 'sfx100v2_wood_hit_0%d.ogg' % (1 + v)), 6), 300), 0), (0.01, semis(slime(1 + v), 5), -6))
        write(m, f'impact{v + 1}', x, 'impact')

    # charge (1,2 s) : la tige se tend (grincement de bois), les feuilles fremissent, la gueule gargouille
    creak = swell(semis(src(SFX + 'wooden_0%d.ogg' % 2), -3), 1.0)
    x = layer((0, swell(rustle(2, 1.2), 1.1), -6), (0.1, creak, -8),
              (0.3, swell(semis(src(CREA + 'burble_02.ogg'), -6), 0.7), -7))
    write(m, 'charge', x, 'charge')

    # spores (1,3 s) : le bouton eclate (bouffee d'air etouffee + « pof » humide) puis le nuage retombe en chuchotant
    pof = layer((0, lp(semis(mud(3), -6), 500), 0), (0, lp(src(SFX2 + 'sfx100v2_air_01.ogg'), 3000), -3))
    cloud = env(lp(hp(region('wind-whoosh-loop/*wind woosh loop.ogg', 1.0, 1.2), 300), 5000), 0.05, 0.15, 0.8)
    write(m, 'spores', layer((0, pof, 0), (0.03, cloud, -8), (0.05, env(rustle(9, 1.1), 0.02, 0.2, 0.7), -12))[:int(1.35 * 44100)], 'attaque')

    # racines (1,1 s) : le sol se fend, les racines arrachent la terre (bois humide qui craque), gravats
    x = layer((0, lowshelf(rock_break(0), 150, 4), 0), (0.08, src('fleshy-bone-breaksnap-sfx/*Wet Break 4.wav'), -5),
              (0.12, crack_wood(1), -6), (0.25, rock_fall(2), -9), (0, lp(semis(src(CREA2 + 'stomp_01.ogg'), -3), 300), -4))
    write(m, 'racines', x, 'attaque')

    # cri (2) : cri vegetal (voix etrange aigue) dans un claquement de feuilles
    for v, c in enumerate(('misc_13', 'misc_18')):
        voice = semis(src(CREA2 + c + '.ogg'), 1 + v)
        write(m, f'cri{v + 1}', layer((0, voice, 0), (0, rustle(11 + v, 0.4), -8)), 'voix')

    # mort : la tige grince et casse, les feuilles s'affaissent, dernier souffle humide
    x = layer((0, semis(crack_wood(3), -3), 0), (0.15, rustle(5, 1.3), -6), (0.3, env(semis(src(CREA2 + 'breath_02.ogg'), -6), 0.05, 0.2, 0.6), -7),
              (0.7, semis(wet_squish(2), -3), -8))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : bruissement et souffle humide de la corolle
    for v in range(2):
        x = layer((0, env(rustle(14 + v), 0.2, 0.4, 0.6), -2), (0.25, lp(semis(src(CREA2 + 'snore_02.ogg'), -4 - 2 * v), 1800), -6))
        write(m, f'ambiance{v + 1}', x, 'ambiance')


# ------------------------------------------------------------------------------------------------ Ailestre

def ailestre(rng):
    m = 'ailestre'
    # poudre (1,4 s) : fremissement d'ailes qui accelere, puis un grand battement qui projette la poudre (pluie de grains)
    flutter = scatter(rng, 0.8, [flap(k, 1.9) for k in range(8)], 7, -6, accel=2.2)
    big = semis(hit('large-wings-flap/*wings_flap_large.flac', 1, maxlen=0.7), 3)
    dust = env(hp(rustle(7, 0.7), 2500), 0.01, 0.1, 0.5)
    sparkle = scatter(rng, 0.5, [glass_tick(rng) for _ in range(6)], 18, -16, start=0.85)
    write(m, 'poudre', layer((0, swell(flutter, 0.7), 0), (0.82, big, 0), (0.86, dust, -6), (0, sparkle, 0)), 'attaque')

    # ecailles (2) : coup d'aile sec + ecailles projetees (cliquetis vitreux)
    for v in range(2):
        sw = speed(src('swishes-sound-pack/*swish-%d.wav' % (3 + v * 4)), 1.3)
        x = layer((0, hp(sw, 400), 0), (0.03, scatter(rng, 0.15, [glass_tick(rng) for _ in range(4)], 30, -10), 0))
        write(m, f'ecailles{v + 1}', x, 'attaque')

    # impact (2) : eclats d'ecailles cristallines qui se brisent, petite bouffee de poudre
    for v in range(2):
        g = hp(speed(src(BFH + 'bfh1_glass_breaking_0%d.ogg' % (2 + v * 3)), 1.25), 900)
        write(m, f'impact{v + 1}', layer((0, cut(g, 0, 0.45), 0), (0.0, cut(src(SFX2 + 'sfx100v2_air_03.ogg'), 0, 0.3), -10)), 'impact')

    # plongeon (1,8 s) : battements qui s'accelerent, puis le pique (souffle qui monte et passe), redressement
    beats = scatter(rng, 0.7, [flap(k, 1.6) for k in range(8)], 5, -3, accel=2.5)
    dive = glide(hp(region('air-whoosh/*whoosh2_0.wav', 1.0, 1.3), 250), 0.8, 1.35, 1.5)
    dive = env(swell(dive, 0.6), 0.01, 0.55, 0.35)
    write(m, 'plongeon', layer((0, beats, 0), (0.62, dive, -2), (1.35, flap(3, 1.3), -4)), 'attaque')

    # cri (2) : stridulation d'insecte reel
    for v in range(2):
        s = src('insect-sounds/*insect%d.ogg' % (2 + v * 2))
        write(m, f'cri{v + 1}', layer((0, cut(semis(s, -2), 0, 0.5), 0), (0, flap(v, 1.8), -8)), 'voix')

    # mort : battements desordonnes qui ralentissent, cri qui retombe, chute legere dans les feuilles
    flaps = add(np.zeros(1), *[(t, flap(k, 1.8 - 0.12 * k), -2 - 2 * k) for k, t in enumerate((0, 0.13, 0.3, 0.52, 0.8))])
    scream = glide(src('insect-or-alien-scream/*insectoralien.flac'), 1.05, 0.7)
    write(m, 'mort', layer((0, flaps, 0), (0.05, env(scream, 0.01, 0.4, 0.6), -6), (1.1, rustle(16, 0.45), -6)), 'mort')

    # ambiance (2) : battements paisibles, etouffes
    for v in range(2):
        x = add(np.zeros(1), *[(0.15 + k * rng.uniform(0.28, 0.4), lp(flap(k + v * 3, 1.7), 3500), -3 - rng.uniform(0, 5)) for k in range(4)])
        write(m, f'ambiance{v + 1}', x, 'ambiance')


# ------------------------------------------------------------------------------------------------ Bourdastre

def bourdastre(rng):
    m = 'bourdastre'
    # dard (1,1 s) : le bourdonnement monte en tension, elan (souffle) et coup de dard sec a 0,85 s
    tense = swell(glide(buzz(rng, 1.4, -10), 0.85, 1.25), 0.75)[:int(0.95 * 44100)]
    stab = layer((0, transient(seg('37-hitspunches/hit.mp3', 12), 1.5), 0), (0.005, cut(src('fleshy-bone-breaksnap-sfx/*Wet Break 9.wav'), 0, 0.25), -6))
    swoosh = speed(src('swishes-sound-pack/*swish-9.wav'), 0.9)
    write(m, 'dard', layer((0, fade(tense, 0.01, 0.06), 0), (0.66, swoosh, -4), (0.85, stab, 0)), 'attaque')

    # tir (2) : dard projete, sifflement bref
    for v in range(2):
        sw = hp(speed(src('swishes-sound-pack/*swish-%d.wav' % (2 + v * 5)), 1.6), 900)
        write(m, f'tir{v + 1}', layer((0, sw, 0), (0, cut(src('bones-rattle/*%d.ogg' % (3 + v)), 0, 0.05), -10)), 'attaque')

    # impact (2) : piqure (choc sec) + petite giclee
    for v in range(2):
        x = layer((0, cut(seg('37-hitspunches/hit.mp3', 20 + v * 3), 0, 0.2), 0), (0.01, cut(semis(slime(11 + v), 3), 0, 0.2), -6))
        write(m, f'impact{v + 1}', x, 'impact')

    # bombe (1,6 s) : bourdonnement force qui monte, l'abdomen se remplit de miel (gargouillis epais)
    strain = swell(glide(buzz(rng, 1.9, -11, var=1), 0.8, 1.15), 1.2)[:int(1.5 * 44100)]
    honey = swell(semis(src(CREA + 'burble_01.ogg'), -8), 0.6)
    write(m, 'bombe', layer((0, fade(strain, 0.01, 0.2), 0), (0.45, honey, -5), (0.9, semis(slime(9), -6), -8)), 'charge')

    # miel (1 s) : eclaboussure epaisse, succion collante, bulles lentes
    x = layer((0, semis(splash(4), -5), 0), (0.03, semis(wet_squish(4), -2), -3), (0.25, semis(mud(19), -3), -8),
              (0.3, scatter(rng, 0.6, [semis(p, -4) for p in pops(rng, 5)], 6, -10), 0))
    write(m, 'miel', x, 'impact')

    # cri (2) : bourdonnement saccade (l'aile se bloque) + cliquetis
    for v in range(2):
        b = tremolo(buzz(rng, 0.42, -6 + v, var=v), 17 + 4 * v, 0.85, rng)
        write(m, f'cri{v + 1}', layer((0, env(b, 0.005, 0.2, 0.2), 0), (0.05, scatter(rng, 0.2, clicks(rng), 20, -12), 0)), 'voix')

    # mort : le bourdonnement s'essouffle et chute, l'insecte tombe au sol
    fall = env(glide(buzz(rng, 1.4, -9), 1.05, 0.45, 0.8), 0.01, 0.6, 0.5)
    thud = layer((0, lp(semis(src(CREA2 + 'stomp_01.ogg'), 2), 1500), 0), (0, cut(rustle(17), 0, 0.3), -8))
    write(m, 'mort', layer((0, fall, 0), (1.05, thud, -3)), 'mort')

    # ambiance (2) : bourdonnement qui passe (s'approche puis s'eloigne, leger Doppler)
    for v in range(2):
        b = glide(buzz(rng, 1.7, -10 + v, var=v), 1.04, 0.96)
        b = b * np.sin(np.linspace(0, np.pi, len(b))) ** 1.5
        write(m, f'ambiance{v + 1}', b, 'ambiance')


# ------------------------------------------------------------------------------------------------ Scolastre

def scolastre(rng):
    m = 'scolastre'
    ck = clicks(rng)
    hiss = lambda i, d: hp(steam(i, d), 2500)                       # noqa: E731
    # morsure (1,1 s) : il se dresse en sifflant, les pinces cliquettent, claquement a 0,5 s
    snap = layer((0, transient(cut(src('deep-bone-crackbreak-sfx/*Deep Break 9.wav'), 0, 0.3), 1.2), 0),
                 (0, cut(semis(src('bones-rattle/*6.ogg'), 3), 0, 0.08), -3))
    x = layer((0, swell(hiss(1, 0.5), 0.45), -10), (0.05, scatter(rng, 0.4, ck, 18, -6, accel=2), 0), (0.5, snap, 0),
              (0.52, cut(semis(src(CREA2 + 'attack_03.ogg'), -4), 0, 0.35), -9))
    write(m, 'morsure', x, 'attaque')

    # impact (2) : les crochets percent (craquement humide), petite giclee
    for v in range(2):
        x = layer((0, cut(src('fleshy-bone-breaksnap-sfx/*Wet Break %d.wav' % (2 + v * 4)), 0, 0.3), 0), (0.01, cut(slime(4 + v), 0, 0.25), -7))
        write(m, f'impact{v + 1}', x, 'impact')

    # charge (0,8 s) : il s'enroule, cliquetis qui s'accelere, sifflement qui monte
    x = layer((0, scatter(rng, 0.75, ck, 10, -4, accel=4), 0), (0, swell(hiss(2, 0.8), 0.75), -9),
              (0.1, swell(lp(semis(src(CREA2 + 'bug_10.ogg'), -5), 2500), 0.6), -8))
    write(m, 'charge', x, 'charge')

    # gerbe (0,8 s) : jet d'acide sous pression et pluie de glaviots
    jet = layer((0, cut(steam(4, 0.6), 0, 0.6), -4), (0, transient(src(CREA + 'spit_02.ogg'), 0.6), 0))
    rain = scatter(rng, 0.45, [cut(semis(slime(k), 3), 0, 0.18) for k in (1, 2, 7, 12)], 14, -9, start=0.2)
    write(m, 'gerbe', layer((0, jet, 0), (0, rain, 0)), 'attaque')

    # eclabousse (2) : glaviot qui s'ecrase et gresille
    for v in range(2):
        write(m, f'eclabousse{v + 1}', layer((0, semis(slime(13 + v), -1), 0), (0.03, steam(v + 2, 0.45), -14)), 'impact')

    # fouir (2 s) : il gratte (terre et gravier), plonge (terre qui s'effondre), grondement sous terre qui s'eloigne
    scratch = scatter(rng, 0.7, [hit('different-steps-on-wood-stone-leaves-gravel-and-mud/*gravel.ogg', k) for k in range(6)] +
                      [cut(mud(k), 0, 0.2) for k in (6, 8, 11)], 9, -4)
    plunge = layer((0, semis(mud(4), -4), 0), (0.05, rock_fall(4), -6))
    rumble = env(lp(semis(rock_fall(5), -12), 400), 0.05, 0.4, 0.6)
    write(m, 'fouir', layer((0, scratch, 0), (0.75, plunge, 0), (0.95, rumble, -2)), 'attaque')

    # surgir (1 s) : le sol eclate (craquement grave), terre et cailloux projetes, sifflement
    x = layer((0, lowshelf(rock_break(1), 120, 5), 0), (0, semis(src('deep-bone-crackbreak-sfx/*Deep Break 4.wav'), -3), -4),
              (0.1, rock_fall(0), -6), (0.12, cut(src(SFX2 + 'sfx100v2_stones_02.ogg'), 0, 0.6), -8), (0.15, hiss(3, 0.5), -12))
    write(m, 'surgir', x, 'attaque')

    # cri (2) : sifflement strident hache et cliquetis
    for v in range(2):
        s = cut(semis(src(CREA2 + ('bug_05.ogg' if v == 0 else 'bug_08.ogg')), -3), 0, 0.42)
        write(m, f'cri{v + 1}', layer((0, s, 0), (0, scatter(rng, 0.3, ck, 25, -9), 0)), 'voix')

    # mort : convulsions (cliquetis frenetiques qui ralentissent), long sifflement qui s'eteint, carapace qui retombe
    spasm = scatter(rng, 1.0, ck, 28, -3, accel=0.2)
    x = layer((0, spasm, 0), (0, env(semis(src(CREA2 + 'die_04.ogg'), -4), 0.01, 0.3, 0.8), -5),
              (0.2, env(hiss(0, 1.4), 0.05, 0.2, 1.1), -14), (1.2, cut(src(BFH + 'bfh1_rock_hit_01.ogg'), 0, 0.4), -8))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : pattes qui crapahutent et mandibules
    for v in range(2):
        x = layer((0, scatter(rng, 1.3, ck, 9, -6), 0), (0.4 + 0.3 * v, cut(semis(src(CREA2 + 'bug_0%d.ogg' % (6 + v)), -6), 0, 0.35), -9))
        write(m, f'ambiance{v + 1}', x, 'ambiance')


MOBS = {'pallastre': pallastre, 'veneflore': veneflore, 'ailestre': ailestre, 'bourdastre': bourdastre, 'scolastre': scolastre}


# ------------------------------------------------------------------------------------------------ Matriastre (boss)

def matriastre(rng):
    m = 'matriastre'
    RPG = 'rpg-sound-pack/*/'
    roar_bed = lambda st: semis(src('cc0-deep-monster-roar/*monster_roar.wav'), st)          # noqa: E731
    # rugissement (2,6 s) : grondement qui enfle, rugissement rauque a double voix, gorge pleine d'acide
    main_ = doubler(sat(semis(src(CREA2 + 'roar_05.ogg'), -4), 1.8), rng, voices=2, cents=30, spread_ms=18)
    x = layer((0, swell(cut(roar_bed(0), 0.0, 2.5, 0.05, 0.6), 0.6), -2), (0.45, main_, 0), (0.5, semis(src(RPG + 'giant2.wav'), -5), -5),
              (0.6, env(boil(4.0, 1.6, 2), 0.1, 0.6, 0.8), -12))
    write(m, 'rugissement', x, 'voix', wet_db=-7)

    # faux (0,7 s) : les faux d'os se levent (raclement), fauche qui siffle a 0,55 s
    scrape = layer((0, semis(src('50-rpg-sound-effects/*drawKnife3.ogg'), -6), 0), (0.05, cut(src('bones-2/*bones-2.wav'), 0, 0.4), -6))
    sweep = lp(speed(src('swishes-sound-pack/*swish-13.wav'), 0.7), 6000)
    write(m, 'faux', layer((0, scrape, -2), (0.42, sweep, 0)), 'attaque')

    # choc (2) : impact lourd (coup sourd, sol qui craque, eclaboussure)
    for v in range(2):
        boom = lowshelf(lp(semis(src(CREA2 + 'stomp_01.ogg'), -4 - v), 900), 90, 6)
        x = layer((0, boom, 0), (0, src('deep-bone-crackbreak-sfx/*Deep Break %d.wav' % (1 + v * 2)), -3), (0.02, rock_break(v + 1), -5),
                  (0.04, semis(splash(13 - v * 9), -4), -7), (0.15, rock_fall(v + 1), -10))
        write(m, f'choc{v + 1}', x, 'impact', wet_db=-7)

    # charge (0,7 s) : la gorge se remplit d'acide, grondement qui monte
    x = layer((0, swell(boil(6.0, 0.75), 0.65), -4), (0, swell(lp(semis(src(CREA2 + 'grunt_09.ogg'), -7), 700), 0.6), -2),
              (0.2, scatter(rng, 0.5, pops(rng, 6), 10, -8, accel=3), 0))
    write(m, 'charge', fade(x[:int(0.72 * 44100)], 0.002, 0.03), 'charge')

    # crachat (2) : jet epais d'acide
    for v in range(2):
        x = layer((0, transient(semis(src(CREA + 'spit_0%d.ogg' % (2 - v)), -4), 0.8), 0), (0.02, semis(src('80-cc0-rpg-sfx/*creature_slime_0%d.ogg' % (1 + v)), -3), -3),
                  (0, lp(semis(mud(14 + v), -7), 350), -4))
        write(m, f'crachat{v + 1}', x, 'attaque')

    # queue (1,1 s) : les anneaux cliquettent en se dressant, puis plongee du dard (souffle)
    rings = scatter(rng, 0.65, [semis(c, -6) for c in clicks(rng)], 9, -3, accel=3)
    dive = speed(src('swishes-sound-pack/*swish-10.wav'), 0.6)
    write(m, 'queue', layer((0, rings, 0), (0.68, lp(dive, 5000), 0), (0.9, cut(src('fleshy-bone-breaksnap-sfx/*Wet Break 1.wav'), 0, 0.3), -6)), 'attaque')

    # ailes (1,8 s) : trois battements lourds a 0,7 / 1,1 / 1,5 s
    flaps = [semis(hit('large-wings-flap/*wings_flap_large.flac', k, maxlen=0.6), -3 + k) for k in range(3)]
    write(m, 'ailes', layer((0.66, flaps[0], 0), (1.06, flaps[1], -1), (1.46, flaps[2], 0), (0.0, swell(buzz(rng, 0.7, -14), 0.6), -16)), 'attaque')

    # ponte (1,8 s) : le sac a oeufs gonfle (gargouillis, succions) et eclate a 1,3 s
    swell_ = layer((0, swell(semis(src(CREA + 'burble_02.ogg'), -9), 1.0), 0), (0.3, semis(wet_squish(1), -4), -5), (0.7, semis(wet_squish(5), -5), -4))
    burst = layer((0, src('fleshy-bone-breaksnap-sfx/*Wet Break 8.wav'), 0), (0.01, semis(splash(1), -3), -2), (0.05, scatter(rng, 0.4, pops(rng, 6), 14, -8), 0))
    write(m, 'ponte', layer((0, swell_, -2), (1.28, burst, 0)), 'attaque')

    # pluie (2,2 s) : la couronne s'embrase (verre frotte qui monte), eclat a 1,2 s, gouttes d'acide qui tombent et gresillent
    rise = lp(reverse(src(BFH + 'bfh1_glass_breaking_03.ogg')), 9000)
    rise = add(rise, (0, reverse(src(BFH + 'bfh1_glass_breaking_05.ogg')), -3))[-int(1.2 * 44100):]
    rise = swell(rise, len(rise) / 44100)
    shatter = src(BFH + 'bfh1_glass_breaking_06.ogg')
    drops = scatter(rng, 0.9, [cut(semis(slime(k), 4), 0, 0.15) for k in (1, 2, 7, 11, 12)], 12, -8, start=1.3)
    hum = swell(cut(semis(src(SFX + 'gong_02.ogg'), -10), 0, 1.25, 0.2, 0.05), 1.2)      # la couronne vibre de plus en plus fort
    write(m, 'pluie', layer((0, hp(hum, 300), -3), (1.2 - len(rise) / 44100, rise, -4), (1.2, shatter, 0), (1.25, steam(1, 0.9), -14), (0, drops, 0)), 'attaque')

    # cri (2) : hurlement strident et grave (deux voix)
    for v in range(2):
        g = sat(semis(src(CREA2 + ('roar_04.ogg' if v == 0 else 'roar_06.ogg')), -3), 1.6)
        x = layer((0, g, 0), (0.02, cut(semis(src('insect-or-alien-scream/*insectoralien.flac'), -5), 0, 0.5), -9))
        write(m, f'cri{v + 1}', x, 'voix')

    # mort (3 s) : long rugissement brise, chute lourde a 2,1 s, gresillement et bulles qui s'eteignent
    roar = env(glide(cut(roar_bed(-2), 0.3, 2.4), 1.0, 0.7), 0.05, 0.9, 1.2)
    fall = layer((0, lowshelf(lp(semis(src(CREA2 + 'stomp_01.ogg'), -6), 800), 80, 6), 0), (0.02, rock_fall(3), -4), (0.03, semis(splash(4), -5), -5))
    x = layer((0, roar, 0), (0.1, semis(src(CREA2 + 'die_02.ogg'), -6), -4), (2.1, fall, 0), (2.2, env(boil(9.0, 0.9), 0.05, 0.3, 0.5), -12))
    write(m, 'mort', x, 'mort', wet_db=-7)

    # ambiance (2) : respiration grondante et cliquetis de mandibules
    for v in range(2):
        br = lp(semis(src(CREA2 + 'snore_02.ogg'), -8 - v), 1500)
        x = layer((0, br, 0), (0.95, br * 0.9, -2), (0.5, scatter(rng, 0.8, [semis(c, -5) for c in clicks(rng)], 5, -10), 0))
        write(m, f'ambiance{v + 1}', x, 'ambiance')


MOBS['matriastre'] = matriastre
