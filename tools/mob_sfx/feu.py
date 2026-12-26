# -*- coding: utf-8 -*-
"""Sons de la famille de feu : extinction commune, Djinnar, Magmasaure, Corbrase, Serpyre, Molossard, boss Volcarion.

Signature de la famille : vrai feu enregistre (cheminee, torche, baton de feu, boule de feu), souffles d'air graves pour la
masse des flammes, craquements de braises, et des voix reelles (rires, rugissements) passees dans un « four » : resonance
grave et chaude, aigus ternis, legere saturation. Aucune onde synthetique comme matiere principale.
"""
import numpy as np

from engine import (body, cut, env, glide, hit, hp, layer, lowshelf, lp, peak, region, sat, scatter, seg, semis, speed, src, swell,
                    transient, write)  # noqa: F401

STAFF = 'fire-staff-sound-effects/*Fire_Staff %d-Audio.wav'
RPGF = '80-cc0-rpg-sfx/*spell_fire_0%d.ogg'
CREA = '80-cc0-creature-sfx/*/'
CREA2 = '80-cc0-creture-sfx-2/*/'
FIREPLACE = 'fireplace-sound-loop/fire.wav'


def staff(i):
    return src(STAFF % i)


def crackle(rng, dur, start=None):
    """Crepitement reel de cheminee (extrait au hasard de la prise longue)."""
    s = rng.uniform(0.5, 26.0) if start is None else start
    return region(FIREPLACE, s, dur)


def roar_fire(dur, rng, f0=0.8, f1=1.0):
    """Masse de flammes qui ronfle : souffle d'air grave + crepitement, glisse de hauteur."""
    w = lowshelf(lp(region('wind-whoosh-loop/*wind woosh loop.ogg', rng.uniform(0, 3), dur), 1800), 150, 5)
    return layer((0, glide(w, f0, f1), 0), (0, hp(crackle(rng, dur), 900), -8))


def oven(x, f=260):
    """Voix passee dans un four : resonance grave et chaude, aigus ternis, grain."""
    y = body(x, f, q=4, gain_db=6, harmonics=2)
    y = lp(y, 5200)
    y = peak(y, 2400, -4, 1.0)
    return sat(y, 1.8)


def whoosh(rng, dur=0.5, rise=False, hpf=250):
    w = hp(region('air-whoosh/*whoosh2_0.wav', rng.uniform(0.3, 3.0), dur), hpf)
    w = glide(w, 0.85, 1.2) if rise else glide(w, 1.2, 0.8)
    return env(w, 0.01, dur * 0.25, dur * 0.65)


def ember_pops(rng, dur, rate=10, g=-10):
    """Braises qui eclatent : petits craquements secs tires du crepitement."""
    pops = [cut(hp(crackle(rng, 0.08), 1500), 0, 0.06, 0.001, 0.03) for _ in range(8)]
    return scatter(rng, dur, pops, rate, g)


# ------------------------------------------------------------------------------------------------ commun

def commun(rng):
    # extinction : la flamme s'etouffe dans un souffle grave, braises qui crepitent, cendres qui retombent (sable fin)
    puff = env(lowshelf(lp(semis(src('catching-fire/flame.ogg'), -6), 1200), 120, 4), 0.01, 0.1, 0.4)
    hiss = env(hp(src('steam-release-sounds/steam_hisses/steam hisses - Marker #2.wav'), 1500), 0.01, 0.2, 0.6)
    x = layer((0, puff, 0), (0.05, hiss, -9), (0.1, ember_pops(rng, 0.8, 14, -8), 0),
              (0.25, env(lp(src('sand-spell/sand-spell.flac'), 3500), 0.05, 0.3, 0.5), -12))
    write('feu', 'extinction', x, 'mort')


# ------------------------------------------------------------------------------------------------ Djinnar

def djinnar(rng):
    m = 'djinnar'
    # fouet (2) : sifflement qui monte, claquement sec de la flamme (fouet), gerbe de braises
    for v in range(2):
        crack = transient(cut(staff(7 if v == 0 else 11), 0, 0.5), 1.3)
        x = layer((0, whoosh(rng, 0.35, rise=True, hpf=400), -4), (0.18, crack, 0), (0.2, cut(src(RPGF % (6 if v == 0 else 2)), 0, 0.6), -5),
                  (0.22, ember_pops(rng, 0.4, 16, -10), 0))
        write(m, f'fouet{v + 1}', x, 'attaque')

    # orbes (1,1 s) : trois allumages de flamme qui tournent (montee), le feu ronfle
    x = layer((0, swell(roar_fire(1.1, rng, 0.7, 1.05), 0.8), -4), (0.05, cut(src('catching-fire/flame.ogg'), 0, 0.45), -3),
              (0.3, semis(cut(src('catching-fire/flame.ogg'), 0, 0.45), 2), -4), (0.55, semis(cut(src('catching-fire/flame.ogg'), 0, 0.45), 4), -5),
              (0.1, swell(cut(staff(10), 0, 1.0), 0.6), -6))
    write(m, 'orbes', x, 'charge')

    # tir (3) : la boule de feu part (souffle + flamme qui file)
    for v in range(3):
        fb = cut(src('fireball-1/*.wav'), 0.35, 0.9, 0.005, 0.3)
        x = layer((0, semis(fb, -1 + v), 0), (0, cut(src(RPGF % (1 + v)), 0, 0.7), -5), (0.02, whoosh(rng, 0.45), -9))
        write(m, f'tir{v + 1}', x, 'attaque')

    # explosion (2) : deflagration courte, souffle de flammes, braises
    for v in range(2):
        boom = lowshelf(cut(src('explosion-0/explosion.wav' if v == 0 else '100-cc0-sfx/*/explosion.ogg'), 0, 0.8), 90, 4)
        x = layer((0, boom, 0), (0.01, cut(staff(8 if v == 0 else 6), 0, 0.7), -4), (0.05, ember_pops(rng, 0.6, 14, -9), 0))
        write(m, f'explosion{v + 1}', x, 'impact')

    # colonne (1,1 s) : le sol se fend (roche qui craque), grondement qui monte, le magma siffle
    x = layer((0, cut(src('breaking-rock/rock_break.ogg'), 0, 0.4), -2), (0.1, swell(lowshelf(lp(cut(src('cave-in/cave_in_-_starninjas.ogg'), 0.2, 1.0), 900), 90, 5), 0.8), -3),
              (0.3, swell(hp(src('steam-release-sounds/steam_hisses/steam hisses - Marker #4.wav'), 1200), 0.6), -10),
              (0.5, ember_pops(rng, 0.6, 18, -9), 0))
    write(m, 'colonne', x, 'charge')

    # eruption (1,2 s) : jaillissement massif de flammes (souffle grave + feu), roche projetee
    x = layer((0, cut(staff(16), 0, 1.2), 0), (0, lowshelf(cut(src('explosion-0/explosion.wav'), 0, 0.6), 80, 5), -4),
              (0.02, env(roar_fire(1.1, rng, 1.15, 0.8), 0.01, 0.3, 0.7), -2), (0.1, cut(src('moving-boulder/boulder_drop.ogg'), 0, 0.6), -10),
              (0.15, ember_pops(rng, 0.9, 16, -8), 0))
    write(m, 'eruption', x, 'impact')

    # mirage (0,8 s) : aspiration (souffle inverse qui monte) et la flamme se referme sur elle-meme
    suck = env(glide(hp(region('air-whoosh/*whoosh2_0.wav', 1.0, 0.7), 300), 0.8, 1.4), 0.3, 0.2, 0.15)
    x = layer((0, suck, -2), (0.05, semis(cut(staff(9), 0, 0.7), 3), -5),
              (0.55, env(lp(semis(src('catching-fire/flame.ogg'), -4), 1500), 0.005, 0.05, 0.2), -4))
    write(m, 'mirage', x, 'attaque')

    # retour (0,7 s) : la flamme s'embrase d'un coup (allumage de torche) + souffle
    x = layer((0, cut(src('flare-ignition/ignition.flac'), 0.3, 0.8), 0), (0, cut(src('catching-fire/flame.ogg'), 0, 0.45), -3),
              (0.02, whoosh(rng, 0.5, rise=False, hpf=200), -6))
    write(m, 'retour', x, 'attaque')

    # rire (2) : rire grave de djinn passe dans le four, flammes en fond
    for v, (p, st) in enumerate((('evil-laugh/laugh-evil-1.ogg', -3), ('sinister-laugh/evil_laugh3-filtered.ogg', -4))):
        voice = oven(cut(semis(seg(p, 0), st), 0, 1.6, 0.005, 0.3))
        write(m, f'rire{v + 1}', layer((0, voice, 0), (0, env(roar_fire(1.4, rng), 0.1, 0.6, 0.6), -12)), 'voix')

    # cri (2) : rugissement de douleur grave (voix reelle dans le four) + flamme qui vacille
    for v, c in enumerate(('roar_02', 'hurt_04')):
        roar = oven(semis(cut(src(CREA + c + '.ogg'), 0, 0.7, 0.005, 0.25), -4))
        write(m, f'cri{v + 1}', layer((0, roar, 0), (0.02, cut(staff(6), 0, 0.5), -10)), 'voix')

    # mort : long rugissement qui s'etouffe, la flamme se meurt dans un souffle, braises
    roar = oven(env(glide(semis(src(CREA2 + 'die_03.ogg'), -5), 1.0, 0.75), 0.01, 0.6, 0.8))
    x = layer((0, roar, 0), (0.3, env(roar_fire(1.6, rng, 1.0, 0.6), 0.05, 0.4, 1.1), -6), (0.6, ember_pops(rng, 1.0, 10, -10), 0))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : flammes qui ronflent doucement, souffle grave du djinn
    for v in range(2):
        x = layer((0, env(roar_fire(1.6, rng, 0.75 + 0.1 * v, 0.8), 0.3, 0.6, 0.6), 0),
                  (0.4, oven(lp(semis(src(CREA + 'breath.ogg'), -5 - v), 2500)), -6))
        write(m, f'ambiance{v + 1}', x, 'ambiance')


# ------------------------------------------------------------------------------------------------ Magmasaure

TREX = 't-rex-calls/t-rex_calls.mp3'
TROLL = 'big-scary-troll-sounds/troll-roars.ogg'
STONE = 'different-steps-on-wood-stone-leaves-gravel-and-mud/*stone01.ogg'


def cavern(x, f=140):
    """Voix de saurien de pierre : poitrine creuse tres grave, grain de roche, aigus ternis."""
    y = body(x, f, q=3, gain_db=7, harmonics=2)
    y = lowshelf(lp(y, 3800), 110, 4)
    return sat(y, 2.2)


def rock_hit(rng, i=0):
    """Choc de pierre : rocher qui tombe + craquement sec."""
    return layer((0, lowshelf(cut(src('moving-boulder/boulder_drop.ogg', i % 2), 0, 0.6), 90, 5), 0),
                 (0.005, cut(src('breaking-rock/rock_break.ogg', i % 2), 0, 0.35), -5))


def lava_bubbles(rng, dur, g=-6):
    """Lave qui bouillonne : bulles reelles ralenties (epaisses) + gresillement."""
    b = lp(speed(region('bubble-sound-effects/bubbles-loop1-amp.wav', rng.uniform(0, 2.5), dur * 0.6), 0.6), 2200)
    return layer((0, lowshelf(b, 150, 5), g), (0, hp(crackle(rng, dur), 1800), g - 6))


def magmasaure(rng):
    m = 'magmasaure'
    # morsure (2) : grognement court, machoires de pierre qui claquent, braises
    for v in range(2):
        snap = transient(rock_hit(rng, v), 1.4)
        growl = cavern(semis(cut(seg(TROLL, v * 2), 0, 0.5, 0.005, 0.2), -3))
        x = layer((0, growl, -3), (0.12, snap, 0), (0.14, ember_pops(rng, 0.35, 14, -11), 0))
        write(m, f'morsure{v + 1}', x, 'attaque')

    # queue : la massue fend l'air (souffle grave) en pivotant, grondement de pierre qui frotte
    x = layer((0, whoosh(rng, 0.6, rise=True, hpf=120), 0), (0, lp(cut(src('moving-boulder/move_boulder.ogg'), 0, 0.7), 1500), -6),
              (0.25, whoosh(rng, 0.4, rise=False, hpf=180), -4))
    write(m, 'queue', x, 'attaque')

    # impact (2) : la massue frappe (rocher + coup de poing sourd)
    for v in range(2):
        x = layer((0, rock_hit(rng, v + 1), 0), (0, lowshelf(cut(seg('37-hitspunches/*', 4 + v * 7), 0, 0.3), 120, 5), -3),
                  (0.02, cut(src('5-break-crunch-impacts/*'), 0.0, 0.4), -9))
        write(m, f'impact{v + 1}', x, 'impact')

    # gorge (0,9 s) : la lave monte dans la gorge (bouillonnement qui enfle) + rale grave
    x = layer((0, swell(lava_bubbles(rng, 1.0, -2), 0.6), 0), (0.1, swell(cavern(semis(cut(seg(TREX, 1), 0, 0.9), -6)), 0.5), -6))
    write(m, 'gorge', x, 'charge')

    # crachat : expulsion (souffle + toux de roche), la boule part en grondant
    x = layer((0, cavern(semis(cut(seg(TREX, 0), 0, 0.45, 0.003, 0.2), -2)), -2), (0.02, cut(src('fireball-1/*.wav'), 0.35, 0.8, 0.005, 0.3), -3),
              (0.04, lowshelf(cut(src('8-wet-squish-slurp-impacts/*'), 0, 0.3), 200, 4), -8), (0.05, whoosh(rng, 0.5), -8))
    write(m, 'crachat', x, 'attaque')

    # flaque : la lave s'ecrase et gresille (vapeur), bulles epaisses
    x = layer((0, cut(src('8-wet-squish-slurp-impacts/*', 1), 0, 0.35), -2),
              (0.02, env(hp(src('steam-release-sounds/steam_hisses/steam hisses - Marker #2.wav'), 1300), 0.01, 0.3, 0.6), -6),
              (0.05, env(lava_bubbles(rng, 1.2, -3), 0.05, 0.6, 0.5), 0))
    write(m, 'flaque', x, 'impact')

    # cabre (1,2 s) : il se dresse, long mugissement qui monte, roches qui roulent
    roar = cavern(env(glide(semis(seg(TREX, 4), -4), 0.9, 1.05), 0.05, 0.9, 0.5))
    x = layer((0, cut(roar, 0, 1.4), 0), (0.1, lp(cut(src('moving-boulder/move_boulder.ogg'), 0, 1.0), 1200), -10))
    write(m, 'cabre', x, 'voix')

    # eruption : il retombe, le sol se fend (explosion sourde + eboulement + jets de flammes)
    x = layer((0, lowshelf(cut(src('muffled-distant-explosion/*.wav'), 0, 1.4), 70, 6), 0), (0, rock_hit(rng, 0), -2),
              (0.05, lowshelf(lp(cut(src('cave-in/cave_in_-_starninjas.ogg'), 0.1, 1.4), 1400), 90, 4), -4),
              (0.15, cut(staff(16), 0, 1.1), -6), (0.2, ember_pops(rng, 1.0, 16, -9), 0))
    write(m, 'eruption', x, 'impact')

    # pas (4) : pas lourds de pierre (grave, sourd), un peu de gravier
    for v in range(4):
        thud = lowshelf(lp(semis(cut(seg(STONE, v), 0, 0.3), -9 - v), 1200), 100, 6)
        x = layer((0, thud, 0), (0.01, cut(src('moving-boulder/boulder_drop.ogg', v % 2), 0, 0.25), -12))
        write(m, f'pas{v + 1}', x, 'pas', room=None)

    # cri (2) : mugissement de douleur (vrai rugissement ralenti dans la poitrine de pierre)
    for v in range(2):
        roar = cavern(semis(cut(seg(TROLL, 1 + v * 2), 0, 0.8, 0.005, 0.25), -5))
        write(m, f'cri{v + 1}', layer((0, roar, 0), (0.02, ember_pops(rng, 0.4, 10, -12), 0)), 'voix')

    # mort : long mugissement qui retombe, la roche se fige en craquant, vapeur
    roar = cavern(env(glide(semis(seg(TREX, 6), -5), 1.0, 0.7), 0.01, 1.2, 1.0))
    x = layer((0, cut(roar, 0, 2.2), 0), (0.9, rock_hit(rng, 1), -5),
              (1.2, env(hp(src('steam-release-sounds/steam_hisses/steam hisses - Marker #4.wav'), 1200), 0.05, 0.6, 0.8), -10),
              (1.0, ember_pops(rng, 1.0, 8, -11), 0))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : grondement de gorge et lave qui bouillonne doucement
    for v in range(2):
        rumble = cavern(lp(semis(cut(seg('big-scary-troll-sounds/troll-idle-noises.ogg', 2 + v * 3), 0, 1.6), -6), 1800))
        x = layer((0, env(rumble, 0.1, 0.8, 0.6), 0), (0.2, env(lava_bubbles(rng, 1.4, -8), 0.2, 0.6, 0.6), 0))
        write(m, f'ambiance{v + 1}', x, 'ambiance')


# ------------------------------------------------------------------------------------------------ Corbrase

CAWS = ('crow-caw/crow_caw.wav', 'crow/crow.ogg', 'crow/crow_0.ogg')


def ember_voice(x):
    """Voix de corbeau rauque et brulee : grain sature, medium un peu creuse, souffle de braise."""
    y = sat(peak(hp(x, 300), 1800, 3, 1.2), 2.4)
    return lp(y, 7000)


def cflap(i, st=4.0):
    """Battement d'aile vif (plus petit qu'un vautour : remonte)."""
    return hp(semis(hit('dragon-flap-0/*dragonflap.wav', i, maxlen=0.4, delta=0.08), st), 250)


def corbrase(rng):
    m = 'corbrase'
    for v in range(4):
        x = layer((0, cflap(v * 2, 3 + v * 0.7), 0), (0.01, ember_pops(rng, 0.15, 12, -16), 0))
        write(m, f'battement{v + 1}', x, 'detail')

    # croa (3) : vrais croassements, rendus rauques
    for v, c in enumerate(CAWS):
        write(m, f'croa{v + 1}', layer((0, ember_voice(semis(src(c), -1 - v * 0.5)), 0)), 'voix')

    # pique : croassement bref, ailes repliees qui sifflent en descendant
    dive = glide(hp(region('air-whoosh/*whoosh2_0.wav', 0.6, 0.6), 500), 1.3, 0.8)
    x = layer((0, ember_voice(cut(src(CAWS[0]), 0, 0.3)), -3), (0.1, env(dive, 0.05, 0.3, 0.25), 0))
    write(m, 'pique', x, 'attaque')

    # bec (2) : coup de bec sec (claquement) + braises
    for v in range(2):
        snap = transient(hp(cut(seg('37-hitspunches/*', 2 + v * 9), 0, 0.15), 900), 1.5)
        x = layer((0, snap, 0), (0.005, cut(staff(7 + v * 4), 0, 0.3), -9), (0.02, ember_pops(rng, 0.25, 18, -10), 0))
        write(m, f'bec{v + 1}', x, 'impact')

    # plumes : claquement d'ailes puis trois plumes qui sifflent en s'embrasant
    big = cflap(0, 1.0)
    whist = layer(*[(0.08 + k * 0.05, hp(speed(src('rpg-sound-pack/*/swing%s.wav' % ('', '2', '3')[k % 3]), 1.6), 1400), -4 - k) for k in range(3)])
    x = layer((0, big, 0), (0, whist, 0), (0.06, cut(src(RPGF % 3), 0, 0.5), -8))
    write(m, 'plumes', x, 'attaque')

    # impact (2) : la plume se plante et gresille
    for v in range(2):
        x = layer((0, transient(cut(src(RPGF % (4 + v)), 0, 0.35), 1.2), -2), (0.02, ember_pops(rng, 0.3, 16, -9), 0))
        write(m, f'impact{v + 1}', x, 'impact')

    # embrasement : cri aigu et le corbeau prend feu d'un coup (torche)
    x = layer((0, ember_voice(semis(src(CAWS[1]), 1)), -2), (0.1, cut(src('flare-ignition/ignition.flac'), 0.3, 0.8), 0),
              (0.12, cut(src('catching-fire/flame.ogg'), 0, 0.5), -3))
    write(m, 'embrasement', x, 'charge')

    # comete : la boule de feu file (souffle de flammes rapide qui passe)
    x = layer((0, cut(src('fireball-1/*.wav'), 0.3, 0.9, 0.005, 0.3), 0), (0, env(roar_fire(0.8, rng, 1.2, 0.9), 0.02, 0.3, 0.45), -3),
              (0.02, whoosh(rng, 0.6, rise=False, hpf=300), -4))
    write(m, 'comete', x, 'attaque')

    # cri (2) : croassement de douleur (plus aigu, etrangle)
    for v in range(2):
        write(m, f'cri{v + 1}', ember_voice(semis(cut(src(CAWS[v + 1]), 0, 0.4), 3 + v)), 'voix')

    # mort : dernier croassement qui retombe, ailes qui battent mal, s'eteint en souffle
    x = layer((0, ember_voice(glide(semis(src(CAWS[0]), 0), 1.0, 0.75)), 0), (0.2, scatter(rng, 0.4, [cflap(k, 6) for k in range(3)], 8, -6), 0),
              (0.5, cut(src('catching-fire/flame.ogg'), 0, 0.5), -10), (0.6, ember_pops(rng, 0.6, 10, -12), 0))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : jacassement de corbeaux (prise reelle) et braises
    for v in range(2):
        chat = ember_voice(semis(region('crows-singing/Crows.ogg', 1.0 + v * 4.0, 1.4), -1))
        write(m, f'ambiance{v + 1}', layer((0, env(chat, 0.02, 1.0, 0.3), 0), (0, ember_pops(rng, 1.3, 6, -16), 0)), 'ambiance')


# ------------------------------------------------------------------------------------------------ Serpyre

HISS = 'alien-sounds-0/alien_hiss.mp3'
STEAM = 'steam-release-sounds/steam_hisses/steam hisses - Marker #%d.wav'


def hiss(rng, st=0.0, dur=0.9):
    """Sifflement de serpent : vrai sifflement (souffle aigu) + vapeur, un peu de crepitement."""
    h = cut(semis(src(HISS), st), 0, dur, 0.01, 0.25)
    return layer((0, hp(h, 1200), 0), (0.02, env(hp(region(STEAM % 3, rng.uniform(0, 0.4), dur), 2500), 0.05, dur * 0.4, dur * 0.4), -9),
                 (0, ember_pops(rng, dur, 8, -16), 0))


def serpyre(rng):
    m = 'serpyre'
    for v in range(2):
        write(m, f'sifflement{v + 1}', hiss(rng, v * 1.5 - 1, 0.8 + 0.2 * v), 'voix')

    # capuchon : le capuchon de flammes se deploie (flamme qui s'embrase en eventail) + sifflement court
    x = layer((0, cut(src('catching-fire/flame.ogg'), 0, 0.6), 0), (0.03, whoosh(rng, 0.4, rise=True, hpf=500), -6), (0.05, hiss(rng, 1, 0.5), -5))
    write(m, 'capuchon', x, 'charge')

    # morsure (2) : detente qui siffle, claquement de machoires, braises
    for v in range(2):
        snap = transient(hp(cut(seg('37-hitspunches/*', 6 + v * 8), 0, 0.2), 500), 1.4)
        x = layer((0, whoosh(rng, 0.25, rise=True, hpf=600), -6), (0.12, snap, 0), (0.13, cut(staff(7 + v), 0, 0.35), -8),
                  (0.14, ember_pops(rng, 0.3, 16, -11), 0))
        write(m, f'morsure{v + 1}', x, 'attaque')

    # souffle (1,1 s) : jet de flammes continu (ronflement + lance-flammes du baton de feu)
    x = layer((0, cut(staff(16), 0, 1.1), 0), (0, env(roar_fire(1.1, rng, 1.25, 1.0), 0.03, 0.7, 0.35), -2),
              (0.05, hp(cut(region(STEAM % 1, 0.0, 1.0), 0, 1.0), 1800), -10), (0.2, ember_pops(rng, 0.9, 14, -10), 0))
    write(m, 'souffle', x, 'attaque')

    # fouir : la terre s'ouvre (roche qui craque, eboulement) et le serpent s'y enfonce en sifflant
    x = layer((0, cut(src('breaking-rock/rock_break.ogg'), 0, 0.4), -2), (0.05, lowshelf(lp(cut(src('cave-in/cave_in_-_starninjas.ogg'), 0.2, 0.9), 1500), 90, 4), -4),
              (0.0, hiss(rng, -2, 0.5), -6), (0.3, env(lp(region('water-splash-and-sand-footsteps/*sand_footsteps_0.mp3', 1.0, 0.5), 3000), 0.02, 0.2, 0.25), -6))
    write(m, 'fouir', x, 'attaque')

    # grondement (1 s) : sous la cible, le sol gronde et le magma siffle (l'alerte)
    x = layer((0, swell(lowshelf(lp(cut(src('cave-in/cave_in_-_starninjas_0.ogg'), 0.0, 1.0), 700), 80, 6), 0.7), 0),
              (0.4, swell(hp(src(STEAM % 4), 1500), 0.5), -12), (0.5, ember_pops(rng, 0.5, 12, -12), 0))
    write(m, 'grondement', x, 'charge')

    # jaillir : il creve le sol (explosion sourde, roche projetee, flammes) et siffle
    x = layer((0, lowshelf(cut(src('explosion-0/explosion.wav'), 0, 0.7), 80, 5), -2), (0, cut(src('moving-boulder/boulder_drop.ogg'), 0, 0.5), -5),
              (0.03, cut(staff(16), 0, 0.9), -5), (0.15, hiss(rng, 1, 0.6), -3), (0.1, ember_pops(rng, 0.8, 16, -9), 0))
    write(m, 'jaillir', x, 'impact')

    # rampe (4) : ecailles qui glissent sur la pierre et le sable
    for v in range(4):
        sl = lp(hp(region('water-splash-and-sand-footsteps/*sand_footsteps_0.mp3', 0.4 + v * 1.1, 0.35), 400), 4000)
        write(m, f'rampe{v + 1}', env(semis(sl, -3 + v), 0.06, 0.12, 0.15), 'pas', room=None)

    # cri (2) : crissement de douleur (rugissement aigu passe dans le sifflement)
    for v in range(2):
        cr = sat(hp(semis(cut(src('retro-monster-roar/Skeleton Roar.mp3'), 0.1 + v * 0.3, 0.6, 0.005, 0.2), 5 + v * 2), 400), 2.0)
        write(m, f'cri{v + 1}', layer((0, cr, 0), (0.05, hiss(rng, 2, 0.4), -6)), 'voix')

    # mort : long sifflement qui s'eteint en vapeur, corps qui s'affaisse, braises
    x = layer((0, env(glide(hiss(rng, 0, 1.6), 1.0, 0.7), 0.01, 0.8, 0.8), 0), (0.4, env(hp(src(STEAM % 5), 1200), 0.05, 0.6, 0.8), -6),
              (0.7, lp(cut(src('moving-boulder/move_boulder.ogg'), 0, 0.6), 1200), -10), (0.8, ember_pops(rng, 1.0, 8, -12), 0))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : souffle grave de braise et sifflement lointain
    for v in range(2):
        x = layer((0, env(roar_fire(1.5, rng, 0.7 + 0.1 * v, 0.75), 0.3, 0.6, 0.6), -2), (0.5, hiss(rng, -3 - v, 0.6), -10))
        write(m, f'ambiance{v + 1}', x, 'ambiance')



# ------------------------------------------------------------------------------------------------ Molossard

DOGS = 'dog-sounds/montage*'
BARK = 'dog-barking-mono/dog_barking_mono.wav'


def molossard(rng):
    m = 'molossard'
    # crocs (2) : grondement court, claquement de machoires, braises de la gueule
    for v in range(2):
        snap = transient(hp(cut(seg('37-hitspunches/*', 3 + v * 9), 0, 0.18), 600), 1.5)
        x = layer((0, oven(cut(src('dog-snarl-grunt-grumble/*'), 0.1 + v * 0.6, 0.45), 300), -3), (0.12, snap, 0),
                  (0.13, cut(staff(5 + v), 0, 0.3), -10), (0.14, ember_pops(rng, 0.3, 14, -12), 0))
        write(m, f'crocs{v + 1}', x, 'attaque')

    # grognement (2) : vrai grognement de chien, plus grave, passe dans le four
    for v in range(2):
        g = oven(semis(src('dog-growl/*', v), -3 - v), 220)
        x = layer((0, g, 0), (0.05, lowshelf(lp(semis(src('bear-growls/*bear_0*', v), -2), 1500), 120, 3), -9))
        write(m, f'grognement{v + 1}', x, 'voix')

    # aboiement (2) : aboiement reel, un peu plus grave, chaleur et souffle de flammes
    for v in range(2):
        b = oven(semis(hit(BARK, v * 2, maxlen=0.5), -3), 320)
        write(m, f'aboiement{v + 1}', layer((0, b, 0), (0.02, env(roar_fire(0.5, rng, 1.0, 0.8), 0.01, 0.1, 0.3), -9)), 'voix')

    # ruee : aboiement, grattement de pattes, puis la charge (souffle qui monte, flammes)
    x = layer((0, oven(semis(hit(BARK, 1, maxlen=0.45), -4), 300), -2), (0.25, env(lp(region('fantozzis-footsteps-grasssand-stone/*', 1.0, 0.3), 2500), 0.01, 0.1, 0.15), -6),
              (0.35, whoosh(rng, 0.7, rise=True, hpf=300), -3), (0.4, env(roar_fire(0.8, rng, 0.9, 1.3), 0.05, 0.4, 0.35), -4))
    write(m, 'ruee', x, 'attaque')

    # choc : gros impact sourd (coup + rocher), flammes qui eclatent
    x = layer((0, transient(lowshelf(cut(seg('37-hitspunches/*', 20), 0, 0.3), 90, 6), 1.3), 0), (0.01, cut(src('moving-boulder/boulder_drop.ogg'), 0, 0.4), -6),
              (0.02, cut(staff(12), 0, 0.6), -6), (0.05, ember_pops(rng, 0.5, 16, -10), 0))
    write(m, 'choc', x, 'impact')

    # embrasement : la criniere s'embrase (flamme qui prend), rugissement de chien enorme
    howl = oven(semis(seg(DOGS, 12), -5), 200)
    x = layer((0, cut(src('catching-fire/flame.ogg'), 0, 0.8), -2), (0.05, env(roar_fire(1.3, rng, 0.8, 1.2), 0.1, 0.6, 0.5), -3), (0.1, howl, -4))
    write(m, 'embrasement', x, 'charge')

    # anneau : le mur de flammes part de lui (grosse bouffee, ronflement qui s'eloigne)
    x = layer((0, lowshelf(cut(src('explosion-0/explosion.wav'), 0, 0.5), 80, 4), -6), (0, cut(staff(16), 0, 1.0), -2),
              (0.02, whoosh(rng, 0.9, rise=False, hpf=200), -2), (0.05, env(roar_fire(1.2, rng, 1.3, 0.7), 0.02, 0.4, 0.7), -2),
              (0.2, ember_pops(rng, 0.9, 16, -10), 0))
    write(m, 'anneau', x, 'impact')

    # pas (4) : pattes lourdes et griffes sur la pierre
    for v in range(4):
        st = lowshelf(lp(hit('fantozzis-footsteps-grasssand-stone/*', v * 3, maxlen=0.25), 3000), 120, 3)
        write(m, f'pas{v + 1}', semis(st, -3 + v % 2), 'pas', room=None)

    # cri (2) : glapissement de douleur (vrai jappement de chien, un peu plus grave)
    for v in range(2):
        y = oven(cut(seg(DOGS, 31 + v * 3), 0, 0.55), 340)
        write(m, f'cri{v + 1}', semis(y, -2), 'voix')

    # mort : long gemissement qui descend, la flamme s'etouffe, braises
    x = layer((0, env(glide(oven(seg(DOGS, 32), 300), 1.0, 0.75), 0.01, 0.5, 0.5), 0), (0.5, env(lp(semis(src('catching-fire/flame.ogg'), -6), 1200), 0.05, 0.3, 0.6), -6),
              (0.8, ember_pops(rng, 0.8, 8, -12), 0))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : grondement sourd et braises de la criniere
    for v in range(2):
        x = layer((0, env(oven(semis(src('dog-growl/*', v + 1), -6), 200), 0.1, 0.2, 0.3), -4), (0, env(roar_fire(1.2, rng, 0.7, 0.8), 0.3, 0.4, 0.5), -6))
        write(m, f'ambiance{v + 1}', x, 'ambiance')



# ------------------------------------------------------------------------------------------------ Volcarion (boss)

TROLL = 'big-scary-troll-sounds/troll-roars.ogg'
TREX = 't-rex-calls/t-rex_calls.mp3'


def titan(x, f=110):
    """Voix de titan de basalte : poitrine immense, grondement de roche, aigus ternis, grain de braise."""
    y = body(x, f, q=3, gain_db=8, harmonics=2)
    y = lowshelf(lp(y, 3200), 90, 5)
    return sat(y, 2.4)


def volcarion(rng):
    m = 'volcarion'
    # eveil (3 s) : le volcan se rallume (grondement de terre, magma qui bouillonne, flamme qui prend), souffle qui monte
    x = layer((0, swell(lowshelf(lp(cut(src('cave-in/cave_in_-_starninjas_0.ogg'), 0.0, 1.8), 600), 70, 6), 1.2), 0),
              (0.4, lava_bubbles(rng, 1.6, -8), 0), (1.2, cut(src('catching-fire/flame.ogg'), 0, 1.0), -4),
              (1.4, env(roar_fire(1.6, rng, 0.7, 1.1), 0.4, 0.6, 0.6), -3))
    write(m, 'eveil', x, 'charge')

    # rugissement (2) : rugissement enorme (troll + t-rex ralentis dans une poitrine de pierre) et souffle de feu
    for v in range(2):
        r1 = titan(semis(seg(TROLL, 4 * v), -5), 100)
        r2 = titan(semis(seg(TREX, 3 + v), -4), 130)
        x = layer((0, r1, 0), (0.05, cut(r2, 0, 2.0), -5), (0.1, env(roar_fire(1.8, rng, 0.8, 1.0), 0.2, 0.8, 0.8), -6),
                  (0.0, lowshelf(lp(cut(src('muffled-distant-explosion/*.wav'), 0, 1.4), 400), 60, 6), -10))
        write(m, f'rugissement{v + 1}', x, 'voix')

    # marteau : le marteau se leve (souffle lourd, raclement de pierre, braises)
    x = layer((0, whoosh(rng, 0.7, rise=True, hpf=120), -2), (0.05, lp(cut(src('moving-boulder/move_boulder.ogg'), 0, 0.6), 1500), -6),
              (0.1, titan(semis(seg(TROLL, 1), -7), 120), -10), (0.2, ember_pops(rng, 0.5, 12, -12), 0))
    write(m, 'marteau', x, 'attaque')

    # fracas (2) : impact enorme, le sol se fend (explosion sourde, rocher, eboulement, flammes)
    for v in range(2):
        x = layer((0, lowshelf(cut(src('muffled-distant-explosion/*.wav', v), 0, 1.5), 60, 7), 0), (0, rock_hit(rng, v), -1),
                  (0.03, transient(lowshelf(cut(seg('37-hitspunches/*', 20 + v), 0, 0.3), 80, 6), 1.3), -3),
                  (0.08, lowshelf(lp(cut(src('cave-in/cave_in_-_starninjas.ogg'), 0.2 + v * 0.5, 1.2), 1400), 90, 4), -5),
                  (0.1, cut(staff(16), 0, 0.9), -8), (0.15, ember_pops(rng, 0.9, 16, -10), 0))
        write(m, f'fracas{v + 1}', x, 'impact')

    # balayage : le marteau fend l'air en grand arc (souffle grave qui passe, ronflement de flammes)
    x = layer((0, whoosh(rng, 0.9, rise=False, hpf=90), 0), (0.05, env(roar_fire(0.9, rng, 1.1, 0.7), 0.1, 0.3, 0.4), -4),
              (0.3, lp(cut(src('moving-boulder/move_boulder.ogg'), 0.3, 0.5), 1200), -10))
    write(m, 'balayage', x, 'attaque')

    # meteores : il appelle le ciel (grondement qui monte, sifflement lointain, flammes)
    x = layer((0, swell(lowshelf(lp(cut(src('cave-in/cave_in_-_starninjas_0.ogg'), 0.3, 1.4), 800), 80, 6), 1.0), -2),
              (0.2, titan(semis(seg(TREX, 5), -5), 120), -6), (0.6, glide(whoosh(rng, 0.9, rise=True, hpf=400), 0.9, 1.3), -6),
              (0.8, env(roar_fire(1.0, rng, 0.9, 1.3), 0.3, 0.3, 0.4), -5))
    write(m, 'meteores', x, 'charge')

    # meteore (3) : sifflement de chute puis explosion de lave (eclats, rocher, gresillement)
    for v in range(3):
        fall = glide(whoosh(rng, 0.5, rise=True, hpf=600), 1.3, 0.8)
        x = layer((0, fall, -6), (0.4, lowshelf(cut(src('explosion-0/explosion.wav'), 0, 1.0), 70, 5), 0), (0.42, rock_hit(rng, v), -4),
                  (0.45, cut(staff(12 + v), 0, 0.7), -6), (0.5, lava_bubbles(rng, 0.8, -12), 0), (0.5, ember_pops(rng, 0.8, 18, -9), 0))
        write(m, f'meteore{v + 1}', x, 'impact')

    # coulee : la lave file sous terre (grondement qui avance, bouillonnement, souffles de flammes)
    x = layer((0, lowshelf(lp(cut(src('cave-in/cave_in_-_starninjas.ogg'), 0.0, 1.6), 900), 80, 5), 0), (0.1, lava_bubbles(rng, 1.4, -6), 0),
              (0.2, env(roar_fire(1.4, rng, 0.8, 1.2), 0.2, 0.6, 0.6), -4))
    write(m, 'coulee', x, 'attaque')

    # poitrine : trois coups sourds sur la poitrine de pierre
    hits = [(0.0 + 0.2 * k, lowshelf(transient(lp(cut(seg('37-hitspunches/*', 10 + k), 0, 0.3), 1800), 1.2), 80, 8), 0) for k in range(4)]
    write(m, 'poitrine', layer(*hits, (0.0, ember_pops(rng, 0.9, 10, -14), 0)), 'attaque')

    # cataclysme : le coeur explose (double detonation, eboulement, ronflement immense)
    x = layer((0, lowshelf(cut(src('explosion-0/explosion.wav'), 0, 1.2), 60, 7), 0), (0.05, lowshelf(cut(src('muffled-distant-explosion/*.wav'), 0, 1.8), 50, 6), -2),
              (0.1, rock_hit(rng, 1), -3), (0.15, cut(staff(16), 0, 1.1), -4), (0.1, env(roar_fire(2.0, rng, 1.2, 0.6), 0.05, 0.8, 1.0), -2),
              (0.3, ember_pops(rng, 1.5, 18, -9), 0))
    write(m, 'cataclysme', x, 'impact')

    # pas (4) : pas de titan (sourd, roche, petit eboulis)
    for v in range(4):
        thud = lowshelf(lp(semis(cut(seg(STONE, v), 0, 0.35), -12 - v), 900), 70, 8)
        x = layer((0, thud, 0), (0.01, cut(src('moving-boulder/boulder_drop.ogg', v % 2), 0, 0.35), -8))
        write(m, f'pas{v + 1}', x, 'pas', room=None)

    # cri (2) : grondement de douleur
    for v in range(2):
        write(m, f'cri{v + 1}', titan(cut(semis(seg(TROLL, 2 + v), -3), 0, 0.8), 130), 'voix')

    # mort : long rugissement qui s'eteint, la roche se fige (vapeur, eboulement, braises)
    x = layer((0, env(glide(titan(semis(seg(TROLL, 4), -4), 110), 1.0, 0.7), 0.01, 0.8, 1.0), 0),
              (0.9, lowshelf(lp(cut(src('cave-in/cave_in_-_starninjas.ogg'), 0.4, 1.6), 1200), 90, 4), -4),
              (1.2, env(hp(src(STEAM % 5), 1000), 0.05, 0.8, 1.0), -6), (1.4, ember_pops(rng, 1.2, 8, -12), 0))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : le volcan gronde, magma qui bouillonne
    for v in range(2):
        x = layer((0, env(lowshelf(lp(region('big-scary-troll-sounds/troll-idle-noises.ogg', 2.0 + 7 * v, 1.8), 1500), 90, 5), 0.3, 0.8, 0.6), -3),
                  (0, lava_bubbles(rng, 1.8, -10), 0))
        write(m, f'ambiance{v + 1}', titan(x, 100) if v else x, 'ambiance')


MOBS = {'feu': commun, 'djinnar': djinnar, 'magmasaure': magmasaure, 'corbrase': corbrase, 'serpyre': serpyre, 'molossard': molossard, 'volcarion': volcarion}
