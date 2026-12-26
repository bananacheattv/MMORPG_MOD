# -*- coding: utf-8 -*-
"""3e passe « niveau pro » de la famille des squelettes du desert (Chacalos, Sablarcos, Scorpios, Vautros, Embaumos,
Pharaos, effondrement commun).

Ce qui sonnait faux avant (mesure a l'oreille automatique, ear.py) : la resonance « cage d'os » de synthese (body + sat)
et surtout les cliquetis d'os disperses un par un, qui forment un rythme (reconnu « musique / beatbox »). Ici : vraies
voix animales (chiens, coyotes, vautours...) a peine transposees, vrais os secoues en une seule prise continue, vrai
sable, vraie toile. Instants cles = ceux du code (ex. Chacalos : saut a 0,6 s du grognement).
"""
import numpy as np

from engine import cut, env, fade, hp, layer, lowshelf, lp, semis, src, swell, write
from fsbank import event, take

BFH = '75-cc0-breaking-falling-hit-sfx/*/'
SAND = 'water-splash-and-sand-footsteps/*sand_footsteps_0.mp3'


def bones(t, d, st=0.0, sid=202102):
    """Vrais os secoues (prise continue : pas de cliquetis disperses, qui font « boite a rythmes »)."""
    return take('desert_bones', sid, t, d, st, 0.01, min(0.15, d / 3))


def crack(v=0):
    """Vrai os qui casse."""
    return [take('desert_bone_crack', 869107, 0.0, 0.3, 0, 0.001, 0.1), take('desert_bones', 473526, 3.0, 0.35, 0, 0.002, 0.12),
            take('desert_bone_crack', 414505, 0.0, 0.4, 0, 0.002, 0.15)][v % 3]


def sand_pour(t, d, st=0.0):
    return take('acide_sand_pour', 326304, t, d, st, 0.02, min(0.3, d / 3))


# vrais pas dans le sable (prises de bruitage : un evenement = un pas)
STEPS = [('desert3_sand_steps', 182869, 0), ('desert3_sand_steps', 182869, 1), ('desert_sand_steps', 695981, 0), ('desert3_sand_steps', 816794, 1),
         ('desert3_sand_steps', 182869, 3), ('desert_sand_steps', 695981, 1), ('desert_sand_steps', 695981, 5), ('desert3_sand_steps', 655366, 0)]


def step(v, st=0.0, maxlen=0.3):
    g, sid, i = STEPS[v % len(STEPS)]
    return event(g, sid, i, maxlen, st)


# ------------------------------------------------------------------------------------------------ commun

def commun(rng):
    # effondrement : le squelette s'ecroule (vrais os qui tombent en une cascade continue), le sable s'ecoule
    x = layer((0, crack(1), 0), (0.03, bones(1.5, 1.2), -2), (0.1, src(BFH + 'bfh1_falling_01.ogg'), -8),
              (0.2, env(sand_pour(0.5, 1.2), 0.1, 0.3, 0.8), -10))
    write('desert', 'effondrement', x, 'mort')


# ------------------------------------------------------------------------------------------------ Chacalos (chacal)
# Voix = vrais chiens et vrais coyotes (un chacal EST un canide), a peine plus graves pour le gabarit.

def chacalos(rng):
    m = 'chacalos'
    growl = lambda t, d, st=-1.0, sid=829986: take('desert_dog_growl', sid, t, d, st, 0.02, min(0.2, d / 3))   # noqa: E731
    snarl = lambda t, d, st=-1.0, sid=439535: take('desert_dog_snarl', sid, t, d, st, 0.005, min(0.15, d / 3))  # noqa: E731

    # morsure (2, au claquement) : les machoires d'os claquent (vrai os qui casse) sur un bref grondement
    for v in range(2):
        x = layer((0, crack([1, 0][v]), 0), (0.01, snarl([6.2, 8.9][v], 0.35), -4))
        write(m, f'morsure{v + 1}', x, 'attaque')

    # grognement (au debut du bond ; le saut part a 0,6 s) : grondement sourd de chien, les os fremissent
    write(m, 'grognement', layer((0, growl(0.0, 1.0), 0), (0.1, env(bones(4.35, 0.6), 0.1, 0.2, 0.3), -14)), 'voix')

    # bond (au saut) : effort (bref grondement), le sable gicle sous les pattes
    x = layer((0, snarl(6.2, 0.3), 0), (0, take('acide_sand_pour', 326304, 0.4, 0.3, 0, 0.005, 0.15), -8))
    write(m, 'bond', x, 'attaque')

    # atterrissage (2) : il retombe dans le sable (vrai corps qui tombe), les os s'entrechoquent
    for v in range(2):
        x = layer((0, src(BFH + ['bfh1_falling_01.ogg', 'bfh1_rock_falling_03.ogg'][v]), -4),
                  (0, take('acide_sand_pour', 326304, 0.4 + 0.4 * v, 0.35, 0, 0.003, 0.2), -2), (0.02, bones([3.0, 1.6][v], 0.35), -6))
        write(m, f'atterrissage{v + 1}', x, 'impact')

    # hurlement (2 s) : vrai hurlement de coyote, la meute lui repond au loin
    x = layer((0, take('desert_coyote', 855576, 23.75, 2.0, -1, 0.05, 0.5), 0), (0.4, lp(take('desert_coyote', 378334, 2.25, 1.6, -1, 0.2, 0.6), 4000), -10))
    write(m, 'hurlement', x, 'voix')

    # cri (2) : bref aboiement de douleur (vrais chiens), os secoues
    for v in range(2):
        bark = take('desert_dog_bark', [483176, 467258][v], [0.55, 0.8][v], 0.35, 0, 0.003, 0.12)
        write(m, f'cri{v + 1}', layer((0, bark, 0), (0.02, bones(1.5, 0.3), -12)), 'voix')

    # mort : dernier grondement qui s'eteint, le squelette s'effondre (vrais os), sable
    x = layer((0, env(growl(9.4, 0.9, -1.5, 401820), 0.02, 0.3, 0.5), 0), (0.55, crack(1), -4), (0.58, bones(1.5, 1.0), -4),
              (0.7, env(sand_pour(0.5, 0.8), 0.05, 0.2, 0.5), -12))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : grondement doux et souffle de chien (vraie prise), un os qui bouge
    for v in range(2):
        x = layer((0, env(growl([9.0, 10.25][v], 1.2, -1, 337167), 0.1, 0.6, 0.5), 0), (0.6, env(bones(4.35, 0.3), 0.05, 0.1, 0.2), -16))
        write(m, f'ambiance{v + 1}', x, 'ambiance')
    # pas : inchanges (vrai sable + petit os, deja justes)


# ------------------------------------------------------------------------------------------------ Vautros (vautour volant)
# Voix = vrai vautour (croassement rauque) + vrais grands corbeaux, appel = vraie buse qui crie (plus grave d'un ton) ;
# ailes = vraies grandes ailes (un battement par son, pris dans une longue prise de battements).

def vautros(rng):
    m = 'vautros'
    vulture = lambda t, d, st=-1.5: take('desert_vulture', 188041, t, d, st, 0.005, min(0.2, d / 3))     # noqa: E731
    raven = lambda t, d, st=-2.0: take('desert_raven', 716962, t, d, st, 0.005, min(0.2, d / 3))         # noqa: E731
    flap = lambda i, st=-1.0: event('desert_big_wings', 670509, i, 0.45, st)                              # noqa: E731

    # battement (4) : un coup d'aile lourd
    for v in range(4):
        write(m, f'battement{v + 1}', flap([18, 20, 1, 7][v], -1.0 - 0.5 * (v % 2)), 'detail')

    # appel (tempete, 1,3 s) : long cri de rapace (vraie buse, un ton plus grave) que reprend un croassement
    x = layer((0, take('desert_vulture', 770032, 0.7, 1.3, -2, 0.01, 0.4), 0), (0.7, raven(2.4, 0.6), -5))
    write(m, 'appel', x, 'voix')

    # plongeon (1 s) : il replie les ailes, l'air siffle de plus en plus fort, les plumes vibrent
    rush = swell(take('acide_swoop', 877978, 0.0, 1.0, -3, 0.02, 0.3), 0.7)
    write(m, 'plongeon', rush, 'attaque')

    # serres (impact du pique) : choc lourd, os qui craquent
    write(m, 'serres', layer((0, src(BFH + 'bfh1_falling_01.ogg'), 0), (0, crack(1), -3)), 'attaque')

    # plumes (volee de plumes) : grand battement qui claque puis plumes qui sifflent en partant
    whist = layer(*[(0.08 + k * rng.uniform(0.06, 0.09), hp(take('acide_swoop', 877978, 0.1, 0.45, 3 + k, 0.005, 0.2), 1200), -6 - 2 * k) for k in range(3)])
    write(m, 'plumes', layer((0, flap(18, -2), 0), (0, whist, 0)), 'attaque')

    # tempete (2 s) : le vent se leve et tourbillonne (vraie toile qui claque au vent), le sable crepite
    wind = env(take('acide_fabric_flap', 701647, 6.0, 2.0, -3, 0.5, 0.6), 0.6, 0.8, 0.6)
    grit = env(hp(take('desert_sand_pour', 516920, 5.0, 1.8, 0, 0.3, 0.5), 1500), 0.4, 0.8, 0.6)
    write(m, 'tempete', layer((0, wind, 0), (0.2, grit, -6)), 'attaque', wet_db=-7)

    # cri (2) : croassement rauque bref
    write(m, 'cri1', vulture(0.0, 0.6), 'voix')
    write(m, 'cri2', take('desert_raven', 528871, 5.5, 0.6, -2, 0.005, 0.2), 'voix')

    # impact (2, plume qui se plante) : choc sec, frisson de plumes
    for v in range(2):
        x = layer((0, take('desert_arrow_hit', [205938, 534956][v], [0.15, 0.05][v], 0.3, 0, 0.002, 0.12), 0),
                  (0.01, take('desert_feathers', 494797, 0.0, 0.25, 1, 0.005, 0.1), -8))
        write(m, f'impact{v + 1}', x, 'impact')

    # mort (2 s) : cri qui s'etrangle, chute (l'air siffle), fracas d'os dans le sable a 0,85 s
    fall = env(take('acide_swoop', 575836, 2.7, 0.6, -2, 0.05, 0.2), 0.05, 0.2, 0.3)
    crash = layer((0, crack(1), 0), (0.02, bones(1.5, 0.9), -3), (0, take('desert_sand_pour', 841852, 0.0, 0.8, 0, 0.002, 0.3), -4))
    x = layer((0, env(vulture(0.3, 0.9, -2.5), 0.01, 0.3, 0.5), 0), (0.35, fall, -6), (0.85, crash, 0))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : croassement lointain dans le vent (pas de battements en serie : ca fait un rythme)
    for v in range(2):
        far = lp([take('desert_raven', 528871, 5.5, 0.7, -2.5, 0.02, 0.25), vulture(0.3, 0.8, -2.5)][v], 3500)
        breeze = env(take('acide_fabric_flap', 701647, 10.8 - 4 * v, 1.4, -3, 0.3, 0.5), 0.4, 0.4, 0.6)
        write(m, f'ambiance{v + 1}', layer((0, breeze, -10), (0.2, far, 0)), 'ambiance')


# ------------------------------------------------------------------------------------------------ Sablarcos (archer)
# Arc = vrai arc qu'on bande (bois qui grince), vrai lacher, vraies fleches qui passent et se plantent ; voix = vrais
# rales (comediens), secs et souffles ; vent dans la toile pour l'ambiance.

def sablarcos(rng):
    m = 'sablarcos'
    release = lambda: layer((0, take('desert2_arrow_thud', 536068, 0.0, 0.2, 0, 0.001, 0.08), 0),                      # noqa: E731
                            (0, take('desert2_bow_shot', 384919, 0.0, 0.3, 0, 0.001, 0.12), -4))
    flyby = lambda d=0.6, st=0.0: env(take('desert2_arrow_fly', 789389, 0.0, d, st, 0.005, d / 2), 0.005, d * 0.3, d * 0.6)  # noqa: E731
    draw = lambda d, st=0.0: take('desert2_bow_shot', 443817, 0.0, d, st, 0.02, min(0.2, d / 3))                       # noqa: E731
    groan = lambda sid, t, d, st=-1.0: take('desert_zombie', sid, t, d, st, 0.01, min(0.25, d / 3))                    # noqa: E731

    # bander (avant le tir, 0,55 s ; aussi avant la volee, joue plus grave) : le bois de l'arc grince, la corde se tend
    write(m, 'bander', layer((0, swell(take('desert2_bow_draw', 490556, 0.2, 0.6, 0, 0.02, 0.15), 0.4), 0), (0.05, swell(draw(0.5), 0.4), -6)), 'charge')

    # tir (2) : lacher sec, la fleche file
    for v in range(2):
        write(m, f'tir{v + 1}', layer((0, release(), 0), (0.02, flyby(0.45, 1.0 * v), -6)), 'attaque')

    # impact (2) : la fleche se plante (vrai bois / vraie cible), un peu de sable
    for v in range(2):
        hitx = [take('desert2_arrow_thud', 675820, 3.8, 0.3, 0, 0.001, 0.12), take('desert2_arrow_thud', 708223, 0.35, 0.3, 0, 0.001, 0.12)][v]
        write(m, f'impact{v + 1}', layer((0, hitx, 0), (0.01, take('acide_sand_pour', 326304, 0.4 + 0.3 * v, 0.25, 0, 0.003, 0.15), -10)), 'impact')

    # volee : un lacher, trois fleches qui partent vers le ciel
    write(m, 'volee', layer((0, release(), 0), *[(0.02 + 0.07 * k, flyby(0.7, 1.5 + k), -4 - 2 * k) for k in range(3)]), 'attaque')

    # pluie (zone de fleches) : les fleches sifflent en retombant puis se plantent tout autour (vraie prise de fleches)
    x = layer((0, flyby(0.6, -1.0), -4), (0.08, flyby(0.6, -0.5), -7), (0.45, take('desert2_arrow_thud', 675820, 1.5, 1.6, 0, 0.01, 0.4), 0))
    write(m, 'pluie', x, 'attaque')

    # charge (percante, 1,3 s) : l'arc se bande au maximum (grincement grave qui monte), souffle d'ame dessous
    x = layer((0, swell(draw(1.3, -1.5), 1.1), 0), (0.3, swell(lp(groan(754438, 0.0, 1.0, -3), 2500), 0.8), -12))
    write(m, 'charge', fade(x[:int(1.3 * 44100)], 0.01, 0.02), 'charge')

    # percante : lacher puissant (coup sourd), longue fleche qui dechire l'air
    x = layer((0, release(), 2), (0, lowshelf(lp(semis(src('80-cc0-creture-sfx-2/*/stomp_01.ogg'), 1), 1500), 100, 4), -8),
              (0.02, flyby(0.9, -2), -2), (0.03, take('acide_swoop', 877978, 0.0, 0.8, -2, 0.01, 0.3), -8))
    write(m, 'percante', x, 'attaque')

    # sable (coup de pied qui projette du sable) : le pied fouette, le sable gicle
    x = layer((0, take('desert_arrow', 420670, 0.0, 0.35, -3, 0.002, 0.15), -4), (0.03, env(take('desert_sand_pour', 516920, 3.0, 0.6), 0.005, 0.15, 0.4), 0))
    write(m, 'sable', x, 'attaque')

    # cri (2) : rale sec, les os s'entrechoquent
    for v in range(2):
        voice = [groan(754441, 0.0, 0.6), groan(754438, 0.1, 0.6, -2)][v]
        write(m, f'cri{v + 1}', layer((0, voice, 0), (0.02, bones(1.5 + 2.8 * v, 0.3), -12)), 'voix')

    # mort (2 s) : long rale qui s'eteint, l'arc tombe (bois), le corps s'effondre (vrais os) a 0,8 s
    x = layer((0, env(groan(559558, 0.5, 1.2, -2), 0.02, 0.5, 0.6), 0), (0.55, src(BFH + 'bfh1_wood_hit_02.ogg'), -8),
              (0.8, crack(1), -3), (0.82, bones(1.5, 1.0), -4), (0.9, env(sand_pour(0.5, 0.8), 0.05, 0.2, 0.5), -12))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : le vent fait claquer la toile, souffle discret
    for v in range(2):
        wind = env(take('acide_fabric_flap', 701647, [0.0, 6.3][v], 1.4, -2, 0.3, 0.5), 0.3, 0.5, 0.6)
        x = layer((0, wind, 0), (0.5, env(lp(groan(754438, 0.0, 0.8, -4), 2000), 0.1, 0.2, 0.4), -12))
        write(m, f'ambiance{v + 1}', x, 'ambiance')

    # pas (4) : vrai pas dans le sable + petit choc d'os
    for v in range(4):
        write(m, f'pas{v + 1}', layer((0, step(v), 0), (0.01, bones(1.5 + 0.7 * v, 0.08, 2), -12)), 'pas', room=None)


# ------------------------------------------------------------------------------------------------ Scorpios (scorpion)
# Pinces = vrais claquements secs (os, coque de noix, pince de crabe), voix = vraie blatte siffleuse (passages courts),
# venin = vraies matieres visqueuses, vraie friture, vraie boue qui bouillonne.

def scorpios(rng):
    from pro_acide import slime, splash
    m = 'scorpios'
    roach = lambda t, d, st=0: take('acide_cockroach', 811205, t, d, st, 0.02, min(0.15, d / 3))      # noqa: E731
    boil = lambda t, d, st=-2: take('pallastre_mud', 352904, t, d, st, 0.1, min(0.4, d / 3))          # noqa: E731
    swoosh = lambda t, d, st=0: take('acide_swoop', 575836, t, d, st, 0.01, min(0.25, d / 2))         # noqa: E731

    # pinces (2, au coup) : deux claquements secs presque simultanes
    for v in range(2):
        x = layer((0, crack(v * 2), 0), (0.035, take('acide2_nut_crack', 378288, 2.5 + 1.0 * v, 0.25, 1, 0.001, 0.1), -3),
                  (0.0, take('acide2_crab_click', 738462, 0.0, 0.13, -2 * v, 0.001, 0.05), -2))
        write(m, f'pinces{v + 1}', x, 'attaque')

    # dard (a la piqure) : le dard perce (vrai coup de lame dans la matiere), giclee de venin
    x = layer((0, take('acide_stab', 395373, 0.0, 0.4, 0, 0.001, 0.15), 0), (0.0, crack(0), -6), (0.02, cut(slime(4), 0, 0.25), -8))
    write(m, 'dard', x, 'attaque')

    # charge (venin, 0,8 s) : la glande bouillonne de plus en plus fort, sifflement qui monte
    x = layer((0, swell(boil(8.4, 0.8), 0.7), 0), (0.2, swell(roach(3.1, 0.6), 0.5), -8))
    write(m, 'charge', fade(x[:int(0.8 * 44100)], 0.01, 0.02), 'charge')

    # crachat : expulsion gluante du venin, petit sifflement
    x = layer((0, take('pallastre_spit_mouth', 331384, 4.2, 0.3, -2, 0.002, 0.1), 0), (0.0, cut(semis(splash(5), -1), 0, 0.3), -6))
    write(m, 'crachat', x, 'attaque')

    # flaque (1,4 s) : le venin s'etale et gresille, bulles qui s'eteignent
    x = layer((0, cut(splash(11), 0, 0.5), 0), (0.05, env(take('pallastre_sizzle', 563213, 3.0, 1.3, 0, 0.05, 0.4), 0.05, 0.4, 0.8), -8),
              (0.1, env(boil(11.3, 1.2), 0.1, 0.4, 0.7), -8))
    write(m, 'flaque', x, 'impact')

    # tourbillon (commence 0,4 s apres le debut ; coup a 0,75 s) : la queue tournoie (vrais fouettements d'air), sable
    x = layer((0, swoosh(0.3, 0.5, -2), 0), (0.25, swoosh(2.75, 0.5, -1), -2), (0.5, swoosh(0.3, 0.5, -3), -4),
              (0.1, env(take('desert_sand_pour', 516920, 8.0, 0.9), 0.1, 0.3, 0.5), -10))
    write(m, 'tourbillon', x, 'attaque')

    # cri (2) : sifflement d'insecte (vraie blatte siffleuse)
    write(m, 'cri1', roach(3.8, 0.5, 0.5), 'voix')
    write(m, 'cri2', roach(3.1, 0.6), 'voix')

    # mort (1,8 s) : sifflement qui s'eteint, la carapace s'effondre (vrais os) dans le sable
    x = layer((0, roach(3.8, 0.55, -1), 0), (0.45, crack(1), -3), (0.48, bones(1.5, 1.0), -4), (0.6, env(sand_pour(0.5, 0.8), 0.05, 0.2, 0.5), -12))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : la glande bouillonne doucement, les pattes grattent le sable
    for v in range(2):
        x = layer((0, env(boil(3.0 + 4 * v, 1.2), 0.2, 0.5, 0.5), -2), (0.3, env(lp(take('acide_claws', 830466, 7.0, 0.8, -1, 0.05, 0.2), 6000), 0.1, 0.3, 0.3), -8))
        write(m, f'ambiance{v + 1}', x, 'ambiance')
    # pas : inchanges


# ------------------------------------------------------------------------------------------------ Embaumos (pretre embaumeur)
# Psalmodie = vraie psalmodie humaine (moine), graves ; bandelettes = vraie toile qui claque et se dechire ;
# jarre = vraie poterie qui casse ; voix = vrais rales etouffes (filtres : sous les bandes).

def embaumos(rng):
    from pro_acide import splash
    m = 'embaumos'
    cloth = lambda sid, t, d, st=0: take('desert_fabric' if sid in (850704, 850705, 566193, 235243) else 'desert_cloth_tear', sid, t, d, st,  # noqa: E731
                                         0.005, min(0.15, d / 3))
    chant = lambda t, d: take('desert_chant', 139666, t, d, 0, 0.1, min(0.4, d / 3))                 # noqa: E731
    # (psalmodie jamais transposee : deux demi-tons plus bas, elle devient « musique d'ambiance »)
    groan = lambda sid, t, d, st=-1.5: lp(take('desert_zombie', sid, t, d, st, 0.01, min(0.25, d / 3)), 3000)  # noqa: E731
    stick = lambda st=0: take('gob_heavy_whoosh', 485279, 0.0, 0.4, st, 0.002, 0.15)                 # noqa: E731

    # crosse (2, au coup) : coup de crosse (vrai baton qui fend l'air + vrai bois qui frappe)
    for v in range(2):
        knock = [take('desert_arrow_hit', 364932, 3.25, 0.35, -3, 0.001, 0.15), src(BFH + 'bfh1_wood_hit_01.ogg')][v]
        write(m, f'crosse{v + 1}', layer((0, stick(-2 - v), -8), (0.03, knock, 0)), 'attaque')

    # bandelettes (au lancer) : les bandes fouettent l'air et claquent (vraie toile)
    write(m, 'bandelettes', layer((0, cloth(566193, 4.2, 0.5), 0), (0.05, stick(2), -8)), 'attaque')

    # entrave (bande qui touche) : les bandes s'enroulent et serrent (vraie toile qui crisse), os qui craquent
    write(m, 'entrave', layer((0, cloth(591527, 2.1, 0.7), 0), (0.05, cloth(850705, 8.9, 0.5), -4), (0.2, crack(0), -10)), 'attaque')

    # jarre (au lancer) : la jarre part (souffle), le liquide clapote dedans
    write(m, 'jarre', layer((0, stick(-3), 0), (0.03, cut(semis(splash(14), -4), 0, 0.4), -8)), 'attaque')

    # eclat (la jarre se brise) : vraie poterie qui eclate, liquide maudit qui gicle
    x = layer((0, take('desert_pottery', 810043, 0.6, 0.9, 0, 0.002, 0.4), 0), (0.01, cut(semis(splash(11), -3), 0, 0.5), -6))
    write(m, 'eclat', x, 'impact')

    # rituel (2,2 s ; le sort part a 1,2 s) : psalmodie qui monte (vrai moine), le sable se souleve quand le sort part
    x = layer((0, swell(chant(20.5, 2.2), 1.1), 0), (1.15, env(sand_pour(0.4, 0.9), 0.01, 0.2, 0.6), -8))
    write(m, 'rituel', x, 'charge', wet_db=-7)

    # soin (au sort) : le sable s'ecoule et les bandelettes se resserrent doucement sur les momies soignees
    x = layer((0, env(hp(sand_pour(0.5, 1.2), 1500), 0.2, 0.4, 0.6), 0), (0, env(take('desert_fabric', 850705, 8.9, 1.2, 0, 0.05, 0.3), 0.1, 0.5, 0.6), -4))
    write(m, 'soin', x, 'charge')

    # cri (2) : rale etouffe sous les bandelettes, la toile bouge
    for v in range(2):
        voice = [groan(754438, 0.1, 0.6, -1.0), groan(559558, 1.5, 0.6, -2)][v]
        write(m, f'cri{v + 1}', layer((0, voice, 0), (0.03, cloth(850704, 1.1 + 4 * v, 0.3), -10)), 'voix')

    # mort (2 s) : long gemissement etouffe, les bandes retombent, le corps s'effondre a 1,1 s
    x = layer((0, env(groan(559558, 0.5, 1.3, -2.5), 0.02, 0.6, 0.6), 0), (0.4, cloth(591527, 1.7, 0.8, -2), -8),
              (1.1, crack(1), -4), (1.12, bones(1.5, 0.9), -5), (1.15, env(sand_pour(0.5, 0.8), 0.05, 0.2, 0.5), -12))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : murmure de priere (psalmodie seule : avec un froissement de toile dessous, elle sonne « musique »)
    for v in range(2):
        write(m, f'ambiance{v + 1}', env(chant([20.5, 10.5][v], 1.8), 0.3, 0.8, 0.6), 'ambiance')

    # pas (4) : vrai pas dans le sable, la toile des bandes frotte
    for v in range(4):
        x = layer((0, step(v, -1), 0), (0.02, take('desert_fabric', 850705, 2.9 + 1.3 * v, 0.25, -2, 0.01, 0.1), -10))
        write(m, f'pas{v + 1}', x, 'pas', room=None)


# ------------------------------------------------------------------------------------------------ Pharaos (boss, roi momifie)

def pharaos(rng):
    """Le roi momifie : un vrai lion tres grave pour la voix royale, un moine « zombie » (chant de gorge) pour l'appel aux
    morts, de vrais sifflets de la mort azteques pour les cranes hurlants, du vrai tonnerre pour les rayons du soleil."""
    m = 'pharaos'
    lion = lambda t, d, st=-3.5: take('acide_lion', 559600, t, d, st, 0.01, min(0.5, d / 3))                 # noqa: E731
    dino = lambda st=-2, d=1.2: take('acide2_heavy_impact', 457531, 2.85, d, st, 0.005, 0.3)              # noqa: E731
    quake = lambda st=-2, d=1.4: lp(take('acide2_earthquake', 524307, 0.9, d, st, 0.01, 0.6), 900)       # noqa: E731
    burst = lambda d=0.9: env(sand_pour(1.5, d, -2), 0.005, d * 0.22, d * 0.66)                         # noqa: E731
    swoop = lambda t, st=-2: take('acide_swoop', 575836, t, 0.55, st, 0.005, 0.18)                       # noqa: E731

    # rugissement (au reveil du roi) : vrai lion, 3,5 demi-tons plus grave, seul (du sable par-dessus sonne « chasse d'eau »)
    write(m, 'rugissement', lion(7.92, 2.3), 'voix', wet_db=-7)

    # khopesh (2, au coup) : vraie lame lourde qui fend l'air + vrai tranchant d'epee qui chante
    for v in range(2):
        swing = [take('acide_sword_swing', 471097, 1.8, 0.6, -2, 0.005, 0.2), swoop(2.7, -3)][v]
        ring = [take('desert_sword_slash', 441666, 0.1, 0.7, -3, 0.005, 0.23), take('desert2_sword_clash', 326868, 0.0, 0.7, -3, 0.005, 0.23)][v]
        write(m, f'khopesh{v + 1}', layer((0, swing, -8), (0.06, ring, 0)), 'attaque')

    # choc (sables, obelisques) : le roi frappe le sol : vraie chute tres lourde, pierre, tremblement de terre, sable projete
    x = layer((0, src(BFH + 'bfh1_rock_hit_01.ogg'), -4), (0, dino(), 0), (0.02, burst(), -8), (0, quake(), -6))
    write(m, 'choc', x, 'impact', wet_db=-7)

    # tourbillon (joue 3 fois, toutes les 0,3 s) : un tour de lame lourde
    write(m, 'tourbillon', take('acide_swoop', 575836, 0.3, 0.6, -3, 0.005, 0.2), 'attaque')

    # cranes (les cranes partent a 0,5 / 0,65 / 0,8 s) : le roi aspire les ames, puis trois cranes hurlent
    # (vrai sifflet de la mort azteque : un crane d'argile qui hurle quand on souffle dedans)
    inhale = swell(take('desert2_monster_breath', 689240, 4.25, 0.6, -1, 0.1, 0.1), 0.5)
    shots = [(0.5 + 0.15 * k, layer((0, take('desert3_death_whistle', 876650, [0.2, 1.4, 2.1][k], 0.6, 0, 0.02, 0.25), 0),
                                    (0, swoop([0.3, 2.7, 0.3][k]), -8)), -2 * k) for k in range(3)]
    write(m, 'cranes', layer((0, inhale, -4), *shots), 'attaque')

    # explosion (le crane eclate) : vraie terre cuite qui eclate + os qui casse + sable
    x = layer((0, take('desert2_ceramic', 583310, 0.0, 0.7, -3, 0.005, 0.23), 0), (0, crack(0), -4),
              (0.02, env(sand_pour(2.5, 0.6, -2), 0.005, 0.15, 0.4), -10))
    write(m, 'explosion', x, 'impact')

    # sables (au coup, puis en boucle dans les sables mouvants) : vrai sable qui s'ecoule, grondement sourd dessous
    x = layer((0, take('desert_sand_pour', 320489, 0.25, 2.2, -2, 0.2, 0.7), 0), (0, lp(take('acide_rumble', 885638, 0.5, 2.2, 0, 0.3, 0.8), 500), -4))
    write(m, 'sables', x, 'ambiance', wet_db=-8)

    # obelisques (chaque pic d'os qui jaillit) : vraie roche qui eclate, vrai os qui craque, sable projete
    x = layer((0, take('desert2_rock_impact', 385938, 0.0, 0.6, -2, 0.005, 0.2), 0), (0.02, take('desert2_bone_snap', 192146, 0.1, 0.5, 0, 0.005, 0.17), -4),
              (0.03, env(sand_pour(1.5, 0.5, -2), 0.005, 0.15, 0.3), -10))
    write(m, 'obelisques', x, 'impact')

    # reveil (les morts sortent a 1,3 s) : le roi les appelle (moine « zombie », chant de gorge), puis le sol se souleve
    x = layer((0, swell(take('desert_throat_sing', 445981, 0.0, 1.4, -1, 0.02, 0.4), 1.1), 0), (1.3, dino(-3, 1.0), -2), (1.3, quake(-3, 1.2), -4),
              (1.32, env(sand_pour(1.5, 1.0, -2), 0.005, 0.3, 0.6), -8), (1.35, bones(4.35, 0.9, -1), -10))
    write(m, 'reveil', x, 'charge', wet_db=-6)

    # jugement (le soleil s'abat a 1,2 s) : psalmodie et voix grave qui montent, puis le ciel craque (vrai tonnerre)
    x = layer((0, swell(take('desert_chant', 139666, 20.5, 1.3, 0, 0.1, 0.3), 1.1), 0),
              (0.1, swell(take('desert_chant', 533203, 2.5, 1.1, 0, 0.1, 0.3), 1.0), -6),
              (1.2, take('gob_lightning', 427417, 0.4, 1.2, 0, 0.002, 0.7), -2))
    write(m, 'jugement', x, 'charge', wet_db=-5)

    # rayon (2, chaque colonne de lumiere) : vrai coup de tonnerre tout proche
    for v in range(2):
        g, sid, t = [('gob_thunder', 354023, 4.4), ('gob_lightning', 394959, 11.0)][v]
        write(m, f'rayon{v + 1}', take(g, sid, t, 1.4, 0, 0.002, 0.8), 'impact')

    # cri (2) : grognement de douleur (moine « zombie » ; vrai grognement de lion)
    for v in range(2):
        x = [take('desert_throat_sing', 445981, 0.0, 0.8, -2, 0.005, 0.3), take('desert3_lion_growl', 699928, 0.0, 0.8, -2, 0.005, 0.3)][v]
        write(m, f'cri{v + 1}', x, 'voix')

    # mort (3,2 s) : long rale (vrai chameau, tres grave), puis le roi s'effondre en os et en sable
    x = layer((0, env(take('desert3_camel', 385912, 6.8, 2.0, -3, 0.01, 0.8), 0.01, 0.6, 1.0), 0), (1.6, dino(), -2), (1.62, bones(1.5, 1.2, -1), -6),
              (1.65, env(sand_pour(1.0, 1.6, -2), 0.01, 0.4, 1.0), -8), (1.6, crack(1), -6))
    write(m, 'mort', x[:int(3.4 * 44100)], 'mort', wet_db=-6)

    # ambiance (2) : respiration lourde et rauque du roi sous ses bandes, un peu de sable qui coule
    write(m, 'ambiance1', layer((0, lp(take('desert2_monster_breath', 689240, 5.25, 2.0, -2, 0.3, 0.6), 3000), 0),
                                (0.4, env(hp(sand_pour(2.0, 1.2), 1500), 0.4, 0.3, 0.5), -14)), 'ambiance')
    write(m, 'ambiance2', lp(take('desert2_monster_breath', 722983, 0.25, 2.0, -1, 0.3, 0.6), 3000), 'ambiance')

    # pas (4) : pas lourds dans le sable (vrai pas, plus grave, un peu de poids dans le bas)
    for v in range(4):
        write(m, f'pas{v + 1}', lowshelf(step(v, -3, 0.35), 120, 4), 'pas', room=None)


MOBS = {'desert': commun, 'chacalos': chacalos, 'vautros': vautros, 'sablarcos': sablarcos, 'scorpios': scorpios, 'embaumos': embaumos,
        'pharaos': pharaos}
