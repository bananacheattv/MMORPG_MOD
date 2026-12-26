# -*- coding: utf-8 -*-
"""3e passe « niveau pro » de la famille acide (Bourdastre, Ailestre, Veneflore, Scolastre, Matriastre).

Methode (celle d'un sound designer) : chaque son = 2 a 4 couches de VRAIES prises (Freesound CC0 triees a l'oreille
automatique + foley OpenGameArt qui marchait deja sur le Pallastre), chacune a un role (poids grave, caractere,
detail aigu). Transpositions moderees (une creature plus grosse = quelques demi-tons, pas une octave), pas de
doublage / chorus / resonance artificielle / glissando force (c'est ce qui faisait « synthe » et « IA »).
Chaque son est controle par ear.py : il doit etre reconnu comme ce qu'il represente, pas comme de la musique.
Instants cles = ceux du code (ex. Bourdastre : ruee du dard a 0,45 s, bombe larguee a 0,8 s).
"""
import numpy as np

from engine import add, cut, env, fade, hp, layer, lowshelf, lp, peak, scatter, seg, semis, src, swell, write
from fsbank import event, loudest, raw, take

WATER = '40-cc0-water-splash-slime-sfx/*/'
MUD = '25-cc0-mud-sfx/*/'


def slime(i):
    return src(WATER + f'slime_{i:02d}.ogg')


def splash(i):
    return src(WATER + f'splash_{i:02d}.ogg')


def mud(i):
    return src(MUD + f'mud_{i:02d}.ogg')


def xfade(a, b, at, dur):
    """Fondu enchaine de a vers b a l'instant at (s), sur dur (s)."""
    n = max(len(a), len(b))
    a = np.pad(a, (0, n - len(a)))
    b = np.pad(b, (0, n - len(b)))
    t = np.arange(n) / 44100
    g = np.clip((t - at) / max(dur, 1e-3), 0, 1)
    return a * np.cos(g * np.pi / 2) + b * np.sin(g * np.pi / 2)


# ------------------------------------------------------------------------------------------------ Bourdastre (abeille)
# Bourdonnement : vraies abeilles / guepes / bourdons enregistres de pres. Passages choisis a l'oreille automatique
# (reconnus « Insect / Bee » sans rien de « Moo / Vehicle / Whistle ») ; transposition de -1,5 demi-ton au plus : un
# bourdon transpose plus bas devient une vache ou un moteur. La taille vient du niveau et de la proximite, pas de la hauteur.
BEE_SEGS = [('acide_bee', 462875, 0.9), ('acide_wasp', 825705, 14.0), ('acide_bumblebee', 54514, 15.0), ('acide_bumblebee', 528935, 8.2),
            ('acide_bee', 543163, 6.7), ('acide_bee', 736263, 9.2), ('acide_bumblebee', 466795, 2.5), ('acide_bumblebee', 512663, 1.4),
            ('acide_bee', 134813, 0.0)]


def bee(rng, dur, st=-1.5, var=0):
    """Bourdonnement continu : passages reels enchaines en fondu (variation naturelle, pas de boucle mecanique)."""
    out, t, k = np.zeros(1), 0.0, var
    while t < dur:
        g, sid, a = BEE_SEGS[k % len(BEE_SEGS)]
        length = max(0.45, min(1.0, dur - t + 0.15))
        piece = take(g, sid, a, length, st, 0.08, 0.08)
        out = add(out, (max(0.0, t - 0.08), piece, 0))
        t += length - 0.15
        k += 3
    return out[:int(dur * 44100)]


def flyby(st=-1.5, var=0):
    """Passage reel (Doppler naturel de la prise) : abeille qui fonce et s'eloigne."""
    return [take('acide_bee', 570986, 0.25, 1.6, st, 0.01, 0.4), take('acide_fly_window', 642010, 0.9, 1.6, st, 0.02, 0.4)][var % 2]


def whoosh(i, rate=1.0):
    return hp(semis(src('swishes-sound-pack/*swish-%d.wav' % (1 + i % 13)), 12 * np.log2(rate)), 150)


def bourdastre(rng):
    m = 'bourdastre'
    # dard (0,9 s) : elle recule en bourdonnant de plus en plus fort, puis fonce (0,45 s) : ruee + bourdon qui passe
    windup = swell(xfade(bee(rng, 0.6, -1.5, 0), bee(rng, 0.6, 0.0, 1), 0.15, 0.3), 0.45)
    rush = layer((0, flyby(-1.5, 0), 0), (0.0, whoosh(9, 0.85), -6))
    write(m, 'dard', layer((0, fade(windup, 0.01, 0.06), -2), (0.42, rush, 0)), 'attaque')

    # tir (2, un dard toutes les 3 ticks) : sifflement court et sec du dard qui part
    for v in range(2):
        thwip = cut(whoosh((8, 3)[v], 1.0), 0, 0.32, 0.002, 0.12)
        click = cut(semis(src('80-cc0-rpg-sfx/*wood_0%d.ogg' % (1 + v)), 7), 0, 0.04, 0.0005, 0.03)
        write(m, f'tir{v + 1}', layer((0, thwip, 0), (0, hp(click, 1500), -14)), 'attaque')

    # impact (2, joue a 0,8 de hauteur) : le dard perce (claque seche + petite giclee de venin)
    for v in range(2):
        hitx = [cut(seg('37-hitspunches/hit.mp3', 20), 0, 0.22), cut(event('acide_punch', 564230, 1, 0.3), 0, 0.25)][v]
        x = layer((0, hitx, 0), (0.005, cut(semis(slime(11 + v), 2), 0, 0.25), -8))
        write(m, f'impact{v + 1}', x, 'impact')

    # bombe (1,6 s) : elle force sur place (bourdon tendu), l'abdomen se gonfle de miel, largage a 0,8 s, puis soulagement
    strain = swell(bee(rng, 0.85, 0.0, 2), 0.8)
    relief = env(bee(rng, 0.8, -1.5, 4), 0.02, 0.2, 0.55)
    fill = swell(semis(src('80-cc0-creature-sfx/*/burble_01.ogg'), -6), 0.6)
    drop = layer((0, semis(slime(9), -5), 0), (0.0, cut(whoosh(4, 0.7), 0, 0.4), -8))
    write(m, 'bombe', layer((0, fade(strain, 0.01, 0.05), 0), (0.8, relief, -3), (0.25, fill, -9), (0.8, drop, -2)), 'charge')

    # miel (1 s) : la boule de miel s'ecrase (eclaboussure epaisse), fils collants, bulles lentes
    x = layer((0, semis(splash(4), -5), 0), (0.02, semis(slime(3), -4), -4), (0.2, cut(event('acide_squelch', 734836, 0), 0, 0.5), -9),
              (0.3, scatter(rng, 0.5, [semis(src(WATER + 'bubble_0%d.ogg' % k), -6) for k in (1, 2, 3)], 5, -12), 0))
    write(m, 'miel', x, 'impact')

    # cri (2) : coup de bourdon furieux et saccade (vraie abeille qui se debat), petit claquement de chitine
    for v in range(2):
        burst = [take('acide_bee', 134813, 1.25, 0.5, 0, 0.003, 0.15), take('acide_fly_window', 717567, 0.15, 0.5, -1.5, 0.003, 0.15)][v]
        write(m, f'cri{v + 1}', layer((0, burst, 0), (0, bee(rng, 0.4, 0.0, 5 + v), -8)), 'voix')

    # mort (1,6 s) : le bourdon s'emballe puis cale (vraie mouche qui se cogne), chute au sol a 1,05 s
    dying = layer((0, take('acide_fly_window', 717567, 0.1, 1.0, -1.5, 0.005, 0.3), 0), (0, env(bee(rng, 0.9, -1.5, 6), 0.01, 0.3, 0.55), -4))
    thud = layer((0, lp(semis(src('80-cc0-creture-sfx-2/*/stomp_01.ogg'), 3), 2000), 0),
                 (0, cut(src('20-rustles-dry-leaves/*.mp3') if False else seg('20-rustles-dry-leaves/*.mp3', 17), 0, 0.3), -8))
    write(m, 'mort', layer((0, dying, 0), (1.05, thud, -2)), 'mort')

    # ambiance (2) : un passage de bourdon (s'approche, passe, s'eloigne)
    for v in range(2):
        b = bee(rng, 1.7, -1.5 + v, 2 * v + 1)
        b = b * np.sin(np.linspace(0, np.pi, len(b))) ** 1.2
        write(m, f'ambiance{v + 1}', b, 'ambiance')


MOBS = {'bourdastre': bourdastre}


# ------------------------------------------------------------------------------------------------ Ailestre (papillon)
# Ailes : vraies volees d'ailes (pigeons qui s'envolent, prises continues), un peu plus graves et adoucies pour une
# grande aile souple. Des battements isoles coupes a l'attaque sonnaient « coup de feu » a l'oreille automatique :
# on garde donc des volees naturelles, faconnees par des enveloppes douces. Ecailles = vrais eclats de verre fins.
FLURRY = [('acide_pigeon', 701283, 0.05), ('acide_pigeon', 528250, 0.6), ('acide_pigeon', 532180, 1.0), ('acide_pigeon', 701283, 0.6)]


def flurry(k, dur, st=-2.5, soft=0.0):
    g, sid, a = FLURRY[k % len(FLURRY)]
    return lp(take(g, sid, a, dur, st, 0.02, min(0.25, dur / 3)), 7000 - 2500 * soft)


def ailestre(rng):
    m = 'ailestre'
    # poudre (au largage) : volee d'ailes puissante qui projette la poudre (vrai sable fin qui ruisselle), scintillement
    dust = env(hp(take('acide_sand_pour', 326304, 0.6, 1.1), 1800), 0.04, 0.2, 0.8)
    sparkle = env(hp(take('acide_glass_tinkle', 377989, 2.0, 0.9), 3500), 0.05, 0.2, 0.6)
    burst = env(flurry(0, 0.75, -2), 0.005, 0.25, 0.45)
    write(m, 'poudre', layer((0, burst, 0), (0.05, dust, -9), (0.15, sparkle, -20)), 'attaque')

    # ecailles (2, trois tirs) : coup d'aile sec, ecailles cristallines qui partent
    for v in range(2):
        flick = env(flurry(1 + v, 0.3, -1.5), 0.005, 0.05, 0.2)
        shards = cut(event('acide_glass_shards', 883996, 0, 0.4), 0, 0.3)
        write(m, f'ecailles{v + 1}', layer((0, flick, -2), (0.03, hp(shards, 1500), -6)), 'attaque')

    # impact (2, joue a 0,8) : les ecailles se brisent contre la cible
    for v in range(2):
        g = [cut(event('acide_glass_shards', 778608, 0, 0.8), 0, 0.7), cut(event('acide_glass_shards', 861044, 0, 0.7), 0, 0.6)][v]
        write(m, f'impact{v + 1}', layer((0, g, 0), (0.01, env(hp(take('acide_sand_pour', 326304, 1.5, 0.4), 1500), 0.01, 0.05, 0.3), -14)), 'impact')

    # plongeon : elle reprend de la hauteur (volee qui s'intensifie), pique a 0,7 s (vrai passage d'air), redressement
    climb = swell(flurry(1, 0.72, -2.5), 0.6)
    dive = env(take('acide_swoop', 877978, 0.0, 1.0, -1.0, 0.01, 0.3), 0.01, 0.5, 0.4)
    write(m, 'plongeon', layer((0, climb, -2), (0.66, dive, 0), (1.45, env(flurry(2, 0.4, -3, 0.5), 0.02, 0.1, 0.25), -6)), 'attaque')

    # cri (2) : stridulation d'insecte reelle (grillon / cigale de pres) et frisson d'ailes
    for v in range(2):
        chirr = [take('acide_cricket', 400663, 0.0, 0.55, -1, 0.005, 0.15), take('acide_cicada', 422048, 3.0, 0.5, -1, 0.01, 0.15)][v]
        write(m, f'cri{v + 1}', layer((0, chirr, 0), (0.02, env(flurry(3 + v, 0.3, -2, 0.6), 0.01, 0.05, 0.2), -12)), 'voix')

    # mort : volee desordonnee qui faiblit, derniere stridulation, chute dans les feuilles
    flaps = env(flurry(2, 1.0, -3, 0.3), 0.01, 0.2, 0.8)
    chirr = env(take('acide_cicada', 422048, 6.0, 0.8, -1.5), 0.01, 0.2, 0.6)
    leaves = cut(event('acide_leaves', 489941, 0, 0.45), 0, 0.45)
    write(m, 'mort', layer((0, flaps, 0), (0.05, chirr, -10), (1.1, leaves, -3)), 'mort')

    # ambiance (2) : breves volees feutrees
    for v in range(2):
        x = layer((0.05, env(flurry(v, 0.55, -3, 0.7), 0.06, 0.15, 0.3), 0), (0.75, env(flurry(v + 2, 0.45, -3, 0.7), 0.06, 0.1, 0.3), -3))
        write(m, f'ambiance{v + 1}', x, 'ambiance')


MOBS['ailestre'] = ailestre


# ------------------------------------------------------------------------------------------------ Veneflore (fleur)
# Plante carnivore : tiges = vrais craquements de celeri / concombre (le bruitage classique des vegetaux qui cassent),
# feuillage = vraies feuilles et roseaux, gueule = vraie gorge qui gargouille et vrai sifflement d'animal, graines =
# vrais petits crachats. Racines = vrai bois qui craque + vraie terre pelletee.


def veneflore(rng):
    m = 'veneflore'
    rustle = lambda a, d: take('acide_leaves', 483123, a, d, 0, 0.03, min(0.2, d / 3))      # noqa: E731
    # graines : la corolle crache 5 graines (vrais « plops » de bouche et de matiere humide), petit souffle, feuilles
    pops = [('pallastre_spit_mouth', 331384, 4.25), ('acide_squelch', 30449, 0.15), ('pallastre_spit', 520960, 0.6)]
    pops = [take(g, sid, t, 0.2, 0, 0.001, 0.08) for g, sid, t in (pops[k % 3] for k in range(5))]
    x = layer(*[(0.02 + k * rng.uniform(0.045, 0.06), pops[k], -1 - 0.8 * k) for k in range(5)],
              (0, take('acide_puff', 714257, 0.0, 0.45), -14), (0, env(rustle(2.0, 0.4), 0.005, 0.1, 0.25), -12))
    write(m, 'graines', x, 'attaque')

    # impact (2, graine qui eclate ; aussi joue a 0,6 au lancer des racines) : la coque craque dans un peu d'acide
    for v in range(2):
        snap = [take('acide_celery', 862075, 0.52, 0.35, 0, 0.002, 0.15), take('acide_celery', 862076, 0.75, 0.35, 0, 0.002, 0.15)][v]
        write(m, f'impact{v + 1}', layer((0, snap, 0), (0.01, cut(semis(slime(1 + v), 2), 0, 0.3), -9)), 'impact')

    # charge (jusqu'a 1,25 s, largage des spores) : la tige se tend et grince, le feuillage fremit, la poche gargouille
    inhale = swell(take('pallastre_gargle', 363150, 0.1, 1.2, -3, 0.05, 0.05), 1.1)
    gurg = swell(take('pallastre_gurgle', 190580, 0.0, 0.95, -3, 0.05, 0.1), 0.8)
    x = layer((0, swell(rustle(4.0, 1.25), 1.0), -4), (0, inhale, -9), (0.3, gurg, -8))
    write(m, 'charge', fade(x[:int(1.25 * 44100)], 0.01, 0.03), 'charge')

    # spores (au largage) : le bouton eclate (vrai « pof » d'air + claquement humide de vegetal), le nuage retombe
    pof = layer((0, take('acide_puff', 714257, 0.0, 0.45, -3), 0), (0.0, take('acide_vegetable', 862083, 2.28, 0.4, -2, 0.002, 0.2), -5))
    cloud = env(lp(take('acide_sand_pour', 326304, 0.5, 1.2), 5000), 0.08, 0.2, 0.8)
    write(m, 'spores', layer((0, pof, 0), (0.05, cloud, -10), (0.1, env(rustle(6.0, 1.0), 0.05, 0.2, 0.7), -12)), 'attaque')

    # racines (eruption) : le sol se fend, les racines arrachent la terre (vrai bois qui craque, fibres qui se dechirent)
    x = layer((0, take('acide_wood_crack', 183452, 0.15, 0.9, -2, 0.002, 0.3), 0), (0.05, take('acide_vegetable', 862085, 0.3, 0.5, -3, 0.003, 0.2), -6),
              (0.08, take('acide_roots', 353907, 0.25, 0.8, -1, 0.005, 0.3), -5), (0.2, take('acide_ground_crack', 157804, 0.15, 0.7, -2, 0.005, 0.3), -9))
    write(m, 'racines', x, 'attaque')

    # cri (2) : la gueule gronde (vrai petit animal qui grogne) et siffle (vrai serpent) ; cri2 = sifflement d'abord
    hiss = take('acide_snake_hiss', 406089, 3.9, 0.65, 0, 0.02, 0.2)
    growl = take('acide_hiss_throat', 719670, 3.45, 0.6, 2, 0.01, 0.15)
    write(m, 'cri1', layer((0, growl, 0), (0.03, hiss, -14)), 'voix')
    write(m, 'cri2', layer((0, hiss, 0), (0.08, take('acide_hiss_throat', 719670, 3.6, 0.5, 4, 0.01, 0.15), -5),
                           (0, env(rustle(8.0, 0.4), 0.005, 0.1, 0.25), -14)), 'voix')

    # mort : la tige casse (vrai celeri), le feuillage s'affaisse, dernier souffle humide
    x = layer((0, take('acide_celery', 862073, 0.3, 0.7, -3, 0.002, 0.3), 0), (0.15, env(rustle(8.0, 1.3), 0.02, 0.4, 0.8), -6),
              (0.3, env(take('acide_hiss_throat', 673425, 1.2, 1.0, -2), 0.1, 0.3, 0.6), -8), (0.75, cut(semis(slime(5), -3), 0, 0.4), -9))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : feuillage qui bruisse et respiration humide de la corolle
    for v in range(2):
        breath = lp(take('acide_hiss_throat', 673425, 1.4 + 1.5 * v, 1.3, -3, 0.2, 0.4), 2500)
        x = layer((0, env(rustle(1.0 + 4.5 * v, 1.5), 0.2, 0.5, 0.6), -3), (0.2, breath, -6))
        write(m, f'ambiance{v + 1}', x, 'ambiance')


MOBS['veneflore'] = veneflore


# ------------------------------------------------------------------------------------------------ Scolastre (mille-pattes)
# Voix = vraie blatte siffleuse de Madagascar (un insecte qui siffle vraiment, reconnu « serpent / insecte »), cliquetis
# = vraie sauterelle qui crisse, pattes = vraies griffes qui grattent, mandibules = vrai craquement (celeri croque).
# Fouir / surgir = vraie terre grattee et pelletee, vraie terre qui croule, vrai grondement de seisme.

BFH = '75-cc0-breaking-falling-hit-sfx/*/'


def scolastre(rng):
    m = 'scolastre'
    roach = lambda t, d, st=0: take('acide_cockroach', 811205, t, d, st, 0.02, min(0.15, d / 3))      # noqa: E731
    claws = lambda t, d, st=0: take('acide_claws', 830466, t, d, st, 0.01, min(0.1, d / 3))            # noqa: E731
    bug = lambda t, d, st=0: take('acide2_centipede', 266014, t, d, st, 0.02, min(0.15, d / 3))        # noqa: E731
    crunch = lambda t, d: take('acide_bite', 435357, t, d, 0, 0.002, min(0.12, d / 3))                 # noqa: E731
    rb = lambda i: src(BFH + f'bfh1_rock_breaking_0{i}.ogg')                                           # noqa: E731
    rf = lambda i: src(BFH + f'bfh1_rock_falling_0{i}.ogg')                                            # noqa: E731
    # (la blatte siffle par bouffees : au-dela d'un passage de ~0,6 s elle sonne « maracas », on garde des passages courts)

    # morsure (1,1 s, ruee a 0,5 s) : il se dresse en sifflant, les mandibules claquent a 0,5 s (vrai craquement)
    write(m, 'morsure', layer((0, swell(roach(3.8, 0.5, 1), 0.45), -3), (0.48, crunch(0.4, 0.35), 0)), 'attaque')

    # impact (2, morsure qui touche) : les crochets percent (vrai craquement), petite giclee
    for v in range(2):
        bite = [crunch(3.0, 0.3), take('acide_bite', 682877, 0.8, 0.3, 0, 0.002, 0.1)][v]
        write(m, f'impact{v + 1}', layer((0, bite, 0), (0.01, cut([slime(3), splash(12)][v], 0, 0.3), -8)), 'impact')

    # charge (0,75 s, la gerbe part a la fin) : il s'enroule en sifflant de plus en plus fort, l'acide gargouille
    x = layer((0, swell(roach(3.1, 0.75), 0.6), 0), (0.2, swell(take('pallastre_gurgle', 190580, 0.0, 0.55, -2, 0.05, 0.05), 0.4), -11))
    write(m, 'charge', fade(x[:int(0.75 * 44100)], 0.005, 0.02), 'charge')

    # gerbe : jet d'acide sous pression (vraie vapeur qui fuse), eclaboussure, pluie de glaviots qui retombent
    jet = env(take('pallastre_hiss', 438641, 3.4, 0.5, 0, 0.005, 0.2), 0.005, 0.1, 0.35)
    rain = scatter(rng, 0.45, [cut(semis(splash(k), 3), 0, 0.2) for k in (2, 3, 5, 12, 14)], 14, -11, start=0.25)
    write(m, 'gerbe', layer((0, jet, -2), (0, cut(splash(11), 0, 0.4), -2), (0, rain, 0)), 'attaque')

    # eclabousse (2, glaviot au sol) : il s'ecrase et gresille (vraie friture)
    for v in range(2):
        write(m, f'eclabousse{v + 1}', layer((0, cut([splash(2), slime(3)][v], 0, 0.4), 0),
                                              (0.03, take('pallastre_sizzle', 563213, 3.3, 0.5, 0, 0.02, 0.3), -10)), 'impact')

    # fouir (2 s ; disparait a 1 s, file sous terre jusqu'a 2,1 s) : il gratte et creuse, plonge, grondement sous terre
    dig = layer((0, take('acide_ground_crack', 624169, 1.25, 0.9, 0, 0.01, 0.1), 0), (0, claws(9.6, 0.9), -4))
    plunge = layer((0, env(take('acide_sand_pour', 326304, 0.3, 0.8, -2, 0.01, 0.3), 0.01, 0.2, 0.5), 0), (0.02, rf(3), -6))
    rumble = env(lp(take('acide_rumble', 885638, 2.0, 1.2, 0, 0.05, 0.4), 600), 0.1, 0.4, 0.6)
    write(m, 'fouir', layer((0, dig, 0), (0.85, plunge, -1), (0.95, rumble, -3)), 'attaque')

    # surgir : le sol eclate (vraie roche qui casse), terre et cailloux qui retombent
    x = layer((0, rb(1), 0), (0.02, rb(3), -3), (0.1, rf(9), -6), (0.12, env(take('acide_sand_pour', 326304, 0.5, 0.8), 0.01, 0.2, 0.5), -10))
    write(m, 'surgir', x, 'attaque')

    # cri (2) : sifflement de blatte (le vrai « cri » d'un insecte)
    write(m, 'cri1', roach(3.8, 0.5, 1), 'voix')
    write(m, 'cri2', roach(3.1, 0.6), 'voix')

    # mort : dernier sifflement, les pattes s'agitent encore (prise continue : des cliquetis disperses font « boite a
    # rythmes »), la carapace s'affaisse a 1 s (vrais debris qui tombent)
    x = layer((0, roach(3.8, 0.55), 0), (0.3, env(bug(0.3, 0.8), 0.01, 0.2, 0.6), -6), (1.0, src(BFH + 'bfh1_falling_01.ogg'), -6))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : pattes qui crapahutent (vrai bruitage d'insecte qui court), petit sifflement
    for v in range(2):
        x = layer((0, env(bug([0.3, 1.0][v], 1.3), 0.15, 0.6, 0.5), 0), (0.5 - 0.1 * v, env([roach(3.1, 0.5), roach(3.8, 0.5, 1)][v], 0.05, 0.1, 0.3), -8))
        write(m, f'ambiance{v + 1}', x, 'ambiance')


MOBS['scolastre'] = scolastre


# ------------------------------------------------------------------------------------------------ Matriastre (reine, boss)
# Voix = vrais fauves (rugissement de tigre + lion en dessous, deux vrais animaux plutot qu'un doublage artificiel),
# transposes de 2 a 3 demi-tons seulement, avec un vrai serpent qui siffle et une vraie gorge qui gargouille (l'acide).
# Ailes = vrais bourdons ralentis a peine + vrais battements d'ailes. Chocs = vraie roche qui casse + vrai coup sourd.

def matriastre(rng):
    m = 'matriastre'
    tiger = lambda t, d, st=-2.5: take('acide_tiger', 410343, t, d, st, 0.02, min(0.4, d / 3))         # noqa: E731
    lion = lambda t, d, st=-3.5: take('acide_lion', 469123, t, d, st, 0.02, min(0.4, d / 3))           # noqa: E731
    snake = lambda t, d: take('acide_snake_hiss', 406089, t, d, 0, 0.02, min(0.15, d / 3))             # noqa: E731
    gurgle = lambda d, st=-2: take('pallastre_gurgle', 190580, 0.0, d, st, 0.05, min(0.3, d / 3))      # noqa: E731
    rb = lambda i: src(BFH + f'bfh1_rock_breaking_0{i}.ogg')                                           # noqa: E731
    thump = lambda st=-4: lowshelf(lp(semis(src('80-cc0-creture-sfx-2/*/stomp_01.ogg'), st), 1500), 90, 4)  # noqa: E731

    # rugissement (2,6 s ; reveil et bond) : le tigre rugit, le lion double en dessous, sifflement et gorge pleine d'acide
    x = layer((0, tiger(0.75, 2.0), 0), (0.05, lion(0.0, 2.0), -5), (0, snake(3.9, 0.8), -14), (1.3, gurgle(0.9), -12))
    write(m, 'rugissement', x, 'voix', wet_db=-7)

    # cri (2) : rugissement bref
    for v in range(2):
        x = [layer((0, lion(0.45, 0.7, -1.5), 0), (0.02, snake(3.9, 0.5), -14)), tiger(2.85, 0.7, -1.5)][v]
        write(m, f'cri{v + 1}', x, 'voix')

    # mort (3 s) : long rugissement qui s'epuise, rale, la reine s'effondre a 1,9 s (carapace, roche), dernier souffle
    roar = env(take('acide_lion', 559600, 4.65, 2.0, -2, 0.02, 0.5), 0.02, 0.8, 1.0)
    fall = layer((0, thump(-5), 0), (0, rb(2), -4), (0.05, src(BFH + 'bfh1_falling_01.ogg'), -8), (0.1, cut(splash(11), 0, 0.5), -10))
    x = layer((0, roar, 0), (1.9, fall, -1))
    write(m, 'mort', x, 'mort', wet_db=-7)

    # ambiance (2) : souffle de fauve tres grave, l'acide bouillonne dans le ventre, un petit sifflement
    for v in range(2):
        breath = lp(take('acide_tiger', 676477, 0.0, 0.8, -4 - v, 0.05, 0.3), 2500)
        boil = env(take('pallastre_mud', 352904, 8.0 + 3 * v, 1.6, -2, 0.2, 0.5), 0.2, 0.6, 0.7)
        write(m, f'ambiance{v + 1}', layer((0, boil, -4), (0.3, breath, 0), (1.0, env(snake(3.9, 0.5), 0.1, 0.1, 0.3), -16)), 'ambiance')

    # faux (fauche a 0,55 s) : les faux d'os raclent en se levant, puis fendent l'air (vrai baton qui fouette l'air)
    swoop = lambda t, st, d: take('acide_swoop', 575836, t, d, st, 0.01, 0.25)                         # noqa: E731
    scrape = env(take('acide_claws', 830466, 9.6, 0.5, -3, 0.02, 0.2), 0.1, 0.2, 0.2)
    write(m, 'faux', layer((0, scrape, -6), (0.4, swoop(2.77, -2, 0.5), 0)), 'attaque')

    # choc (2) : coup lourd au sol (vraie roche qui casse + coup sourd grave), terre, acide qui gicle
    for v in range(2):
        x = layer((0, thump([-4, -6][v]), 0), (0, semis(rb([2, 3][v]), -3), -2), (0.04, src(BFH + ['bfh1_falling_01.ogg', 'bfh1_rock_falling_09.ogg'][v]), -8),
                  (0.06, cut(splash([11, 2][v]), 0, 0.5), -9))
        write(m, f'choc{v + 1}', x, 'impact')

    # charge (crachat ; 1re salve a 0,6 s) : la gorge se remplit (gargouillis qui monte) et gronde
    x = layer((0, swell(take('pallastre_gargle', 363150, 0.1, 0.65, -3, 0.05, 0.05), 0.5), 0), (0.05, swell(lion(1.35, 0.6, -4), 0.5), -6))
    write(m, 'charge', fade(x[:int(0.62 * 44100)], 0.01, 0.02), 'charge')

    # crachat (2, chaque salve de 5 glaviots) : gros crachat humide (vrai crachat + vraie eclaboussure), souffle
    for v in range(2):
        spit = [take('pallastre_spit_mouth', 331384, 4.2, 0.3, -3, 0.002, 0.1), take('pallastre_spit', 520960, 0.55, 0.3, -3, 0.002, 0.1)][v]
        x = layer((0, spit, 0), (0.0, cut(semis(splash([5, 3][v]), -2), 0, 0.35), -6), (0, env(snake(1.4, 0.3), 0.005, 0.05, 0.2), -12))
        write(m, f'crachat{v + 1}', x, 'attaque')

    # queue (coup a 0,95 s) : la queue se dresse (la carapace grince : vrai bois qui craque, grave), puis balaie l'air
    creak = env(take('acide_wood_crack', 501302, 0.0, 0.7, -4, 0.02, 0.2), 0.1, 0.3, 0.3)
    write(m, 'queue', layer((0, creak, -6), (0.6, swoop(0.34, -4, 0.6), 0)), 'attaque')

    # ailes (spores : souffle a 0,8 s ; bond : decollage) : grandes ailes d'insecte (vrais bourdons, un peu plus graves)
    wings = layer((0, bee(rng, 1.3, -1.5, 5), 0), (0, take('acide_wasp', 825705, 11.23, 1.3, -1.5, 0.05, 0.4), -4),
                  (0.05, take('acide_bumblebee', 528934, 1.83, 1.2, -1.5, 0.05, 0.4), -6))
    write(m, 'ailes', swell(wings, 0.25), 'attaque')

    # ponte (oeufs a 1,3 s) : le sac se contracte (vrais bruits de matiere visqueuse), effort, les oeufs tombent
    strain = layer((0, swell(take('acide_squelch', 825806, 5.0, 1.2, -2, 0.05, 0.1), 0.9), 0), (0.2, swell(lion(1.35, 1.0, -5), 0.8), -9))
    drop = layer((0, take('acide_squelch', 734836, 0.0, 0.6, -3, 0.002, 0.2), 0), (0.05, cut(splash(11), 0, 0.5), -4), (0.15, take('acide_honey', 456653, 0.8, 0.6, -2, 0.01, 0.3), -8))
    write(m, 'ponte', layer((0, strain, 0), (1.25, drop, 0)), 'attaque')

    # pluie (salve a 1,2 s) : la reine hurle vers le ciel, l'acide jaillit puis retombe en pluie qui gresille
    shout = env(tiger(0.75, 1.1, -2), 0.02, 0.6, 0.4)
    burst = layer((0, take('pallastre_hiss', 438641, 3.4, 0.6, -2, 0.005, 0.3), 0), (0, cut(splash(11), 0, 0.5), -3))
    rain = scatter(rng, 1.3, [cut(semis(splash(k), 2), 0, 0.25) for k in (2, 3, 5, 7, 12, 14)], 12, -10, start=0.25)
    sizz = env(take('pallastre_sizzle', 563213, 3.0, 1.6, 0, 0.2, 0.5), 0.3, 0.6, 0.7)
    write(m, 'pluie', layer((0, shout, 0), (1.15, burst, -2), (1.15, rain, 0), (1.4, sizz, -10)), 'attaque')


MOBS['matriastre'] = matriastre
