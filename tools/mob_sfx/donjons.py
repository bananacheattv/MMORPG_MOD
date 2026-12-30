# -*- coding: utf-8 -*-
"""Boss des donjons (un par donjon), niveau « sound designer senior » : uniquement de vraies prises CC0 (Freesound, groupes
de tools/fetch_freesound_cc0.py), 1 a 3 couches, voix jamais baissees de plus d'un ton et demi.

Geodrax, le Coeur de la Geode (Mine d'Amethyste) : vraie roche (impacts, eboulements, seisme en grotte, pierre qui frotte),
vrai verre et vrai cristal (eclats, bris, pioche sur cristal), vrai bol chantant pour le chant de la geode, et pour la
voix un vrai hippopotame, un vrai lion et un vrai grognement d'ours (une bete de pierre enorme, pas un monstre de synthe).
Les instants forts tombent la ou le jeu les attend (frappe des attaques : voir GeodraxEntity).
"""
from engine import layer, lowshelf, lp, hp, space, swell, write
from fsbank import event, loudest, take


def T(g, sid, t, d, st=0.0, a=0.005, r=None):
    return take(g, sid, t, d, st, a, min(0.25, d / 3) if r is None else r)


# ------------------------------------------------------------------------------------------------ briques Geodrax

def rock(st=0.0, d=0.6):
    return T('geo_rock_impact', 385938, 0.0, d, st, 0.002, 0.2)         # vraie pierre qui frappe et se fend


def stone(st=0.0, d=1.0):
    return T('geo_debris', 105287, 0.0, d, st, 0.002, 0.3)              # vrai caillou lache, longue resonance


def slide(d=1.2, st=0.0, sid=489646, t=0.0):
    return T('geo_rockslide', sid, t, d, st, 0.01, 0.4)                 # vrai eboulement


def quake(d=1.5, st=-2.0, t=1.0):
    return lp(T('geo_cave_rumble', 524307, t, d, st, 0.02, 0.6), 1100)  # vrai seisme dans une grotte


def grind(st=0.0, sid=743257):
    return T('geo_stone_grind', sid, 0.0, 0.4, st, 0.01, 0.12)          # vraie pierre taillee / frottee


def glass(v=0, st=0.0, d=0.8):
    sid = [267889, 861043, 560767][v % 3]
    return T('geo_glass_break', sid, 0.0, d, st, 0.002, 0.3)            # vrai verre qui se brise


def chip(st=0.0):
    return T('geo_crystal_hit', 760566, 0.0, 0.25, st, 0.001, 0.08)     # vraie pioche sur cristal


def ring(st=0.0, d=1.4):
    return T('geo_singing_bowl', 841989, 0.0, d, st, 0.002, 0.5)        # vrai bol chantant frappe


def bowl(d=2.0, st=0.0, t=2.0):
    return T('geo_singing_bowl', 616335, t, d, st, 0.15, 0.6)           # vrai bol chantant frotte (tenue)


def swing(st=0.0, d=0.5):
    return T('geo_whoosh_heavy', 485279, 0.0, d, st, 0.003, 0.2)        # vrai baton qui fend l'air


def swoosh(st=0.0, d=0.9):
    return T('geo_whoosh_heavy', 475135, 0.0, d, st, 0.01, 0.3)


def hippo(d=1.6, st=0.0):
    return loudest('geo_hippo', 759858, d, st, 0.02, 0.35)              # vrai hippopotame : la voix de la bete


def lion(d=1.4, st=-1.0):
    return loudest('geo_lion_roar', 567803, d, st, 0.02, 0.3)


def grunt(d=0.6, st=-1.0):
    return loudest('geo_bear_roar', 445983, d, st, 0.01, 0.2)           # vrai grognement bref


def geodrax(rng):
    m = 'geodrax'
    # eveil (2,5 s) : la geode se fend : grondement de grotte, pierres qui craquent et tombent, le cristal sonne
    write(m, 'eveil', layer((0, quake(2.5, -2), 0), (0.3, slide(1.6, -2), -4), (0.9, rock(-3, 0.6), -2), (1.6, ring(-2, 1.0), -12)), 'charge')

    # rugissement (2) : la bete leve la tete et rugit (vrai hippopotame, le lion par-dessous), la grotte gronde
    write(m, 'rugissement1', layer((0, hippo(1.8, -1), 0), (0.05, lp(lion(1.4, -1.5), 3000), -9), (0.1, quake(1.6, -3), -10)), 'voix')
    write(m, 'rugissement2', layer((0, hippo(1.6, 0), 0), (0.1, quake(1.4, -3, 4.0), -10)), 'voix')

    # griffes : souffle de la patte puis coup de pierre au sol (impact a 0,3 s)
    write(m, 'griffes', layer((0, swing(-3, 0.45), -4), (0.3, rock(-4, 0.6), 0), (0.32, slide(0.8, 0, 608957, 1.0), -8)), 'attaque')

    # queue : la masse de cristaux fend l'air (passage a 0,35 s) et tinte
    write(m, 'queue', layer((0, swoosh(-2, 0.9), 0), (0.3, chip(-2), -8), (0.35, glass(2, -3, 0.5), -12)), 'attaque')

    # eclats : le dos crepite puis crache la gerbe (0,25 s)
    write(m, 'eclats', layer((0, chip(0), -6), (0.1, chip(2), -8), (0.22, glass(1, 2, 0.6), 0), (0.25, swing(3, 0.4), -6)), 'attaque')

    # eclat_impact (3) : un eclat se brise
    write(m, 'eclat_impact1', glass(0, 3, 0.5), 'detail')
    write(m, 'eclat_impact2', layer((0, chip(1), 0), (0.01, glass(2, 4, 0.4), -6)), 'detail')
    write(m, 'eclat_impact3', glass(1, 5, 0.45), 'detail')

    # stalactite (3) : une stalactite s'ecrase : pierre lourde, gravats, eclat de cristal
    write(m, 'stalactite1', layer((0, rock(-3, 0.6), 0), (0.02, slide(0.9), -6), (0.01, chip(-1), -10)), 'impact')
    write(m, 'stalactite2', layer((0, stone(-4, 0.9), 0), (0.02, rock(-2, 0.5), -4)), 'impact')
    write(m, 'stalactite3', layer((0, rock(-1, 0.5), 0), (0.03, slide(0.8, 0, 608957, 3.0), -6), (0, glass(0, -2, 0.4), -12)), 'impact')

    # eruption : le poing frappe (0,65 s : instant de la frappe), la roche se fend, les cristaux jaillissent
    write(m, 'eruption', layer((0.0, grind(-2), -8), (0.62, rock(-4, 0.6), 0), (0.66, slide(1.2, -1), -4), (0.72, glass(1, -1, 0.6), -8)), 'attaque')

    # roulade : la geode devale (eboulement tenu, seisme)
    write(m, 'roulade', layer((0, slide(1.8, -1, 489646, 0.5), 0), (0.4, lowshelf(rock(-5, 0.5), 110, 4), -4), (1.0, lowshelf(rock(-6, 0.5), 110, 4), -5)), 'attaque')

    # rebond (2) : la boule frappe le sol
    write(m, 'rebond1', layer((0, lowshelf(rock(-5, 0.5), 110, 5), 0), (0.01, chip(-3), -12)), 'impact')
    write(m, 'rebond2', layer((0, lowshelf(stone(-5, 0.6), 110, 5), 0), (0.02, slide(0.5, 0, 608957, 5.0), -8)), 'impact')

    # chant (2,2 s) : la geode chante : vrai bol chantant frotte qui enfle, frappe du bol, grondement sourd dessous
    write(m, 'chant', layer((0, swell(bowl(2.2, -2, 3.0), 1.0), 0), (0.95, ring(-2, 1.2), -4), (0, quake(2.2, -4, 9.0), -12)), 'charge')

    # pylone : un cristal resonnant surgit du sol : pierre qui se fend, le cristal sonne
    write(m, 'pylone', layer((0, rock(-2, 0.5), 0), (0.05, slide(0.8, 0, 489646, 2.0), -6), (0.15, ring(0, 1.2), -6)), 'attaque')

    # pylone_brise : le cristal vole en eclats
    write(m, 'pylone_brise', layer((0, glass(0, -1, 0.9), 0), (0.0, glass(1, 1, 0.7), -4), (0.02, ring(1, 0.8), -10)), 'impact')

    # pas (4) : pied de pierre enorme : caillou lourd transpose, coup sourd appuye, gravier
    for v, st in enumerate([-4, -5, -3.5, -4.5]):
        x = layer((0, lowshelf(lp(event('geo_heavy_steps', 383731, 1 + v, 0.5, st), 1600), 90, 6), 0), (0.0, lp(quake(0.5, -3, 3.0 + v), 600), -8))
        write(m, f'pas{v + 1}', x, 'pas')

    # cri (2) : gronde de douleur (vrai grognement), la pierre craque
    write(m, 'cri1', layer((0, grunt(0.7, -1), 0), (0.02, grind(-1, 743232), -10)), 'voix')
    write(m, 'cri2', layer((0, hippo(0.8, 1), 0), (0.0, rock(0, 0.3), -12)), 'voix')

    # mort (3 s) : longue plainte, la geode s'effondre, les cristaux se brisent, la grotte gronde
    x = layer((0, hippo(1.6, -1.5), 0), (1.0, slide(1.8, -2), -2), (1.2, glass(0, -3, 0.9), -6), (1.1, quake(1.9, -2, 12.0), -6))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : bourdonnement cristallin lointain, roche qui craque
    write(m, 'ambiance1', layer((0, lp(grind(-3), 2500), 0), (0.25, lp(slide(1.0, -2, 489646, 3.0), 2200), -6), (0.5, lp(chip(-4), 3000), -14)), 'ambiance')
    write(m, 'ambiance2', layer((0, lp(slide(1.2, -3, 608957, 7.0), 2200), 0), (0.2, lp(ring(-3, 1.0), 3000), -12)), 'ambiance')


# ------------------------------------------------------------------------------------------------ briques Morvran
# Morvran, le Capitaine Noye (Galion des Brumes) : vraie ancre et vraie chaine d'acier, vrais canons et vraies
# explosions lointaines, vraie mer (vagues, eclaboussures, bulles), vraie cloche de navire, vrai bois de bateau qui grince,
# et pour la voix un vrai grognement grave, un vrai gemissement et une vraie voix sous l'eau (un noye, pas un synthe).

def clang(st=0.0, d=0.6):
    return T('gal_metal_clang', 693581, 0.0, d, st, 0.001, 0.25)        # vrai objet de fer lourd qui tombe


def crash(st=0.0, d=1.2, sid=703248):
    return T('gal_metal_clang', sid, 0.0, d, st, 0.002, 0.4)            # vrais debris qui s'ecrasent


def chain(d=1.0, st=0.0, sid=593458, t=0.0):
    return T('gal_chain', sid, t, d, st, 0.01, 0.3)                      # vraie chaine qui cliquette


def drag(d=1.2, st=0.0, t=0.0):
    return T('gal_chain_drag', 235959, t, d, st, 0.01, 0.3)              # vraie chaine trainee


def splash(v=0, st=0.0, d=1.2):
    sid = [442773, 469608, 676380][v % 3]
    return T('gal_splash', sid, 0.0, d, st, 0.002, 0.4)                 # vraie grosse eclaboussure


def sea(d=2.0, st=0.0, t=2.0):
    return T('gal_ocean', 619424, t, d, st, 0.1, 0.6)                    # vraie vague qui deferle


def boom(st=0.0, d=1.6):
    return lp(T('gal_explosion', 132861, 0.0, d, st, 0.003, 0.6), 2500)  # vraie explosion lointaine


def cannon(st=0.0, d=1.2):
    return T('gal_cannon', 184651, 0.0, d, st, 0.002, 0.4)              # vrai coup de canon


def bell(st=0.0, d=2.0):
    return T('gal_bell', 665100, 0.0, d, st, 0.002, 0.6)                 # vraie cloche de navire


def bubbles(d=1.5, st=0.0, t=0.5):
    return T('gal_bubbles', 539823, t, d, st, 0.02, 0.4)                 # vraies bulles


def creak(st=0.0, d=1.2, sid=456814, t=0.0):
    return T('gal_ship_creak', sid, t, d, st, 0.05, 0.4)                 # vrai bois de navire qui grince


def whip(st=0.0, d=0.5):
    return T('gal_sword_whoosh', 367182, 0.0, d, st, 0.002, 0.2)         # vraie lame qui fend l'air


def air(st=0.0, d=1.0):
    return T('gal_whoosh', 449996, 0.0, d, st, 0.02, 0.3)


def growl(d=1.6, st=-1.0):
    return loudest('gal_monster_growl', 344903, d, st, 0.02, 0.35)      # vrai grognement grave : la voix du capitaine


def groan(d=0.8, st=0.0, sid=754438):
    return loudest('gal_zombie', sid, d, st, 0.01, 0.25)                 # vrai gemissement


def drowned(d=1.0, st=0.0):
    return loudest('gal_underwater', 470169, d, st, 0.02, 0.3)           # vraie voix sous l'eau


def morvran(rng):
    m = 'morvran'
    # eveil (2,4 s) : la mer bouillonne, le capitaine remonte en ruisselant, grogne sous l'eau puis creve la surface
    write(m, 'eveil', layer((0, sea(2.4, -1, 5.0), 0), (0.1, bubbles(1.4, -1), -8), (1.3, splash(0, -2, 1.1), 0)), 'charge')

    # rugissement (2) : vrai grognement grave, la voix noyee gargouille dessous
    write(m, 'rugissement1', layer((0, growl(1.7, -1), 0), (0.05, lp(drowned(1.2, -1), 2500), -10)), 'voix')
    write(m, 'rugissement2', layer((0, growl(1.5, -0.5), 0), (0.1, lp(bubbles(1.2, -2, 3.0), 2500), -12)), 'voix')

    # ancre : le fer s'abat (impact a 0), l'eau gicle, les planches craquent
    write(m, 'ancre', layer((0, lowshelf(clang(-3, 0.7), 110, 5), 0), (0.0, splash(1, -2, 1.0), -4), (0.02, chain(0.6, -1, 536737), -8)), 'attaque')

    # chaine : la chaine tournoie (vraie chaine secouee, souffle de l'acier)
    write(m, 'chaine', layer((0, chain(1.4, -1, 401622, 1.0), 0), (0.1, air(-3, 1.0), -6), (0.5, air(-2, 0.8), -8)), 'attaque')

    # harpon : l'ancre part (souffle a 0), la chaine se devide derriere elle
    write(m, 'harpon', layer((0, whip(-4, 0.5), 0), (0.05, drag(1.0, 1), -4), (0.1, chain(0.8, 0, 593458, 0.5), -8)), 'attaque')

    # ancre_retour : l'ancre revient en raclant
    write(m, 'ancre_retour', layer((0, drag(1.3, -1, 0.5), 0), (0.0, chain(1.0, -2, 401622, 4.0), -6)), 'attaque')

    # bordee : le capitaine aboie l'ordre, les sabords grincent
    write(m, 'bordee', layer((0, growl(1.0, 0), 0), (0.2, creak(-1, 1.0), -6), (0.7, chain(0.5, -2, 536737), -12)), 'voix')

    # canon (3) : un canon tonne au loin (coup sec + grondement de l'explosion)
    for v, (st, sid) in enumerate([(-2, 132861), (-3, 372086), (-1.5, 132861)]):
        x = layer((0, lp(cannon(st, 1.0), 3500), 0), (0.02, boom(st - 1, 1.6) if sid == 132861 else lp(T('gal_explosion', sid, 0.2, 1.6, st, 0.003, 0.6), 2200), -4))
        write(m, f'canon{v + 1}', x, 'impact')

    # boulet (3) : le boulet s'ecrase : explosion, eclaboussure ou bois qui eclate
    write(m, 'boulet1', layer((0, boom(0, 1.2), 0), (0.0, splash(0, 0, 0.9), -4), (0.0, crash(-1, 0.8), -8)), 'impact')
    write(m, 'boulet2', layer((0, boom(-1, 1.2), 0), (0.0, splash(2, -1, 0.9), -4), (0.0, crash(-1, 0.8), -10)), 'impact')
    write(m, 'boulet3', layer((0, boom(1, 1.0), 0), (0.0, splash(2, 1, 0.8), -5)), 'impact')

    # lame : une lame de fond deferle (vraie vague, grosse eclaboussure)
    write(m, 'lame', layer((0, swell(sea(2.4, -1, 8.0), 0.5), 0), (0.0, splash(1, -2, 1.2), -3)), 'attaque')

    # brume : le capitaine se dissout (ressac etouffe, souffle, bulles)
    write(m, 'brume', layer((0, lp(sea(1.8, -2, 12.0), 1200), 0), (0.0, air(-4, 1.2), -6), (0.3, lp(bubbles(1.2, -1, 2.0), 3000), -10)), 'charge')

    # crochet : le crochet fend l'air puis accroche le fer
    write(m, 'crochet', layer((0, whip(-2, 0.45), 0), (0.05, air(0, 0.4), -8)), 'attaque')

    # cloche : la cloche du navire sonne l'appel des noyes
    write(m, 'cloche', layer((0, bell(-2, 2.2), 0), (0.0, lp(bell(-5, 2.2), 1500), -8)), 'charge')

    # cloche_brise : la cloche se fend et s'effondre
    write(m, 'cloche_brise', layer((0, bell(1, 0.8), -4), (0.0, crash(-1, 1.2, 703247), 0), (0.05, splash(2, 0, 0.8), -10)), 'impact')

    # pas (4) : vraies bottes lourdes sur un pont de bois (fenetres d'une vraie marche), un peu d'eau qui gicle dessous
    for v, (t, st) in enumerate([(10.05, -2), (9.0, -3), (0.95, -1.5), (10.3, -2.5)]):
        x = layer((0, lowshelf(T('gal_boots', 798871, t, 0.42, st, 0.003, 0.12), 110, 4), 0), (0.0, lp(T('gal_footsteps_wet', 326543, 1.25, 0.4, st, 0.003, 0.12), 3500), -10))
        write(m, f'pas{v + 1}', x, 'pas')

    # cri (2) : gemissement de douleur
    write(m, 'cri1', layer((0, groan(0.8, -1), 0), (0.02, lp(bubbles(0.5, 0, 6.0), 2500), -14)), 'voix')
    write(m, 'cri2', groan(0.9, -1, 594010), 'voix')

    # mort (3,4 s) : longue plainte, le capitaine sombre : la mer se referme, bulles, la cloche au loin
    x = layer((0, growl(1.6, -1.5), 0), (1.0, splash(0, -3, 1.2), -4), (1.2, bubbles(2.0, -2, 4.0), -8))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : coque qui grince, eau qui goutte
    write(m, 'ambiance1', layer((0, lp(creak(-2, 1.6, 456814, 0.2), 2500), 0), (0.4, lp(sea(1.4, -2, 14.0), 1000), -10)), 'ambiance')
    write(m, 'ambiance2', layer((0, lp(T('gal_wood_creak', 618084, 0.2, 1.4, -2, 0.05, 0.4), 2500), 0), (0.3, lp(groan(0.6, -2, 754441), 1500), -16)), 'ambiance')


# ------------------------------------------------------------------------------------------------ briques Mycorhize
# Mycorhize, le Coeur du Mycelium (Grotte Mycelienne) : vraie terre et vraie boue (chutes lourdes dans la terre, pas dans la
# boue, creusage, sol qui craque), vrai bois qui craque et vraies racines arrachees, vraie chair qui se dechire et vrais
# bruits mouilles (squelch, bulles qui eclatent), vrai jet de vapeur pour le souffle de spores, vrai coeur humain pour le Coeur
# du Mycelium, et pour la voix un vrai gemissement grave et une vraie respiration roque (une bete vegetale, pas un synthe).

def thud(st=0.0, d=0.9):
    return T('myc_dirt', 504626, 0.0, d, st, 0.002, 0.3)                 # vraie chute tres lourde dans la terre


def dirt(st=0.0, d=1.2):
    return T('myc_dirt', 210867, 0.0, d, st, 0.003, 0.4)                 # vraie terre qui retombe


def clod(st=0.0, d=0.5):
    return T('myc_dirt', 319229, 0.0, d, st, 0.002, 0.15)                # vraie motte qui tombe


def crack(v=0, st=0.0, d=0.8):
    sid = [501303, 378292, 501302][v % 3]
    return T('myc_wood_crack', sid, 0.0, d, st, 0.002, 0.25)             # vrai bois qui craque


def snap(st=0.0, d=0.45):
    return T('myc_wood_crack', 164472, 0.0, d, st, 0.001, 0.15)          # vraie branche qui casse


def uproot(st=0.0, d=1.0):
    return T('myc_roots', 594401, 0.0, d, st, 0.01, 0.3)                 # vraies racines arrachees


def dig(d=1.5, st=-1.0, t=0.5):
    return T('myc_rumble', 82722, t, d, st, 0.03, 0.5)                   # vraie terre qu'on creuse


def quake2(d=1.5, st=-2.0, t=1.0):
    return lp(T('myc_rumble', 222521, t, d, st, 0.05, 0.6), 1500)        # vrai sol qui craque (seisme)


def squelch(v=0, st=0.0, d=0.6):
    sid = [649982, 734836, 536765][v % 3]
    return T('myc_squelch', sid, 0.0, d, st, 0.002, 0.2)                 # vrai bruit mouille


def tear(v=0, st=0.0, d=0.9):
    sid = [704771, 30931, 762900][v % 3]
    return T('myc_flesh', sid, 0.0, d, st, 0.003, 0.3)                   # vraie chair qui se dechire


def plop(st=0.0, d=0.8):
    return T('myc_wet_pop', 683100, 0.0, d, st, 0.002, 0.25)             # vraies bulles qui eclatent


def hiss(st=0.0, d=1.2):
    return T('myc_hiss', 234782, 0.0, d, st, 0.01, 0.4)                  # vrai jet de vapeur


def steam(st=0.0, d=2.0, t=0.5):
    return T('myc_hiss', 398077, t, d, st, 0.05, 0.6)


def bellows(st=0.0, d=1.2, t=0.5):
    return T('myc_bellows', 368498, t, d, st, 0.05, 0.4)                 # vrai soufflet


def beat(st=-2.0, d=1.2, t=2.85):
    return lowshelf(T('myc_heartbeat', 860298, t, d, st, 0.01, 0.3), 120, 6)   # vrai coeur qui bat


def swamp(d=1.5, st=-1.0, t=2.0):
    return T('myc_swamp', 411887, t, d, st, 0.05, 0.5)                   # vraie vase qui bouillonne


def groan2(d=1.6, st=-1.0):
    return loudest('myc_groan', 345734, d, st, 0.02, 0.35)               # vrai gemissement grave : la voix de la bete


def breath(d=1.2, st=-1.0):
    return loudest('myc_groan', 643766, d, st, 0.03, 0.35)               # vraie respiration roque


def croak(d=0.8, st=0.0):
    return loudest('myc_groan', 108927, d, st, 0.01, 0.25)


def mycorhize(rng):
    m = 'mycorhize'
    # eveil (2,6 s) : la terre craque et se souleve, les racines s'arrachent, il creve le sol
    write(m, 'eveil', layer((0, quake2(2.6, -2, 2.0), 0), (0.3, dig(1.8, -2), -4), (1.0, uproot(-2, 1.0), -4), (1.7, thud(-3, 0.9), -2)), 'charge')

    # rugissement (2) : vrai gemissement grave, souffle roque dessous
    write(m, 'rugissement1', layer((0, groan2(1.8, -1), 0), (0.05, lp(breath(1.4, -1), 2500), -9)), 'voix')
    write(m, 'rugissement2', layer((0, groan2(1.5, -0.5), 0), (0.1, lp(swamp(1.2, -2, 4.0), 2500), -12)), 'voix')

    # massue : la masse s'abat dans la terre (impact a 0), mottes, bois qui craque
    write(m, 'massue', layer((0, lowshelf(thud(-2, 0.8), 110, 5), 0), (0.0, dirt(-1, 1.0), -5), (0.02, crack(1, -2, 0.6), -9)), 'attaque')

    # spores (1,5 s) : souffle de vapeur et soufflet, respiration roque
    write(m, 'spores', layer((0, swell(hiss(-3, 1.4), 0.3), 0), (0.0, bellows(-2, 1.3), -6), (0.0, lp(breath(1.0, -2), 2500), -8)), 'attaque')

    # racines : les racines s'arrachent du sol, le bois craque
    write(m, 'racines', layer((0, uproot(-1, 1.1), 0), (0.05, crack(0, -2, 0.9), -4), (0.0, dig(1.0, -2, 2.0), -8)), 'attaque')

    # racine (3) : une racine creve le sol
    write(m, 'racine1', layer((0, snap(-2, 0.4), 0), (0.0, clod(-1, 0.4), -6)), 'impact')
    write(m, 'racine2', layer((0, crack(2, -1, 0.5), 0), (0.0, clod(1, 0.4), -6)), 'impact')
    write(m, 'racine3', layer((0, snap(0, 0.4), 0), (0.02, clod(-3, 0.4), -5)), 'impact')

    # vesses : les vesses-de-loup se gonflent (mouille, soufflet)
    write(m, 'vesses', layer((0, squelch(0, -2, 0.7), 0), (0.2, bellows(-1, 0.9, 1.5), -4), (0.6, squelch(2, -1, 0.5), -6)), 'attaque')

    # vesse (3) : une vesse eclate en bouffee de spores
    write(m, 'vesse1', layer((0, plop(-2, 0.6), 0), (0.0, hiss(-1, 0.7), -4), (0.0, squelch(1, -3, 0.4), -8)), 'impact')
    write(m, 'vesse2', layer((0, squelch(0, -1, 0.5), 0), (0.0, hiss(0, 0.6), -5)), 'impact')
    write(m, 'vesse3', layer((0, plop(0, 0.6), 0), (0.0, hiss(1, 0.6), -5), (0.0, clod(-2, 0.4), -10)), 'impact')

    # onde (2 s) : le Coeur bat un grand coup, le sol craque en onde
    write(m, 'onde', layer((0, beat(-3, 1.2), 0), (0.0, quake2(2.0, -2, 4.0), -2), (0.05, dirt(-2, 1.0), -6)), 'attaque')

    # enfouir : il s'enfonce (terre creusee, chair qui se tord, mouille)
    write(m, 'enfouir', layer((0, dig(1.6, -2, 1.5), 0), (0.0, tear(0, -3, 1.0), -6), (0.3, squelch(0, -3, 0.6), -8)), 'charge')

    # jaillit : il creve le sol sous la cible : bois qui craque, terre qui gicle, grognement
    write(m, 'jaillit', layer((0, crack(1, -2, 0.8), 0), (0.0, dirt(-1, 1.1), -2), (0.05, groan2(0.9, 0), -6)), 'attaque')

    # floraison (2,6 s) : le Coeur bat fort, la vase bouillonne, la bete gemit
    write(m, 'floraison', layer((0, beat(-2, 1.2), 0), (0.75, beat(-2, 1.2, 3.7), -1), (0.2, swamp(2.2, -1, 5.0), -8), (0.5, lp(groan2(1.6, -2), 1800), -10)), 'charge')

    # bulbe_brise : un bulbe eclate (chair dechiree, bulles, jet)
    write(m, 'bulbe_brise', layer((0, tear(1, -1, 0.7), 0), (0.0, plop(-1, 0.8), -3), (0.02, hiss(-2, 0.9), -6)), 'impact')

    # sporee (3 s) : la grande sporee : longue vapeur, soufflet, sol qui gronde
    write(m, 'sporee', layer((0, swell(steam(-3, 2.8), 0.6), 0), (0.0, bellows(-3, 2.0, 0.2), -6), (0.2, quake2(2.6, -2, 7.0), -4)), 'impact')

    # pas (4) : vraies fenetres d'une marche dans la boue, appuyees (souches lourdes)
    for v, (sid, t, st) in enumerate([(488069, 3.45, -3), (488068, 4.15, -3.5), (488068, 3.4, -2.5), (488068, 2.75, -3)]):
        x = layer((0, lowshelf(T('myc_mud_steps', sid, t, 0.45, st, 0.003, 0.12), 110, 5), 0), (0.0, lp(clod(st - 1, 0.35), 1500), -10))
        write(m, f'pas{v + 1}', x, 'pas')

    # cri (2) : gemissement de douleur
    write(m, 'cri1', layer((0, croak(0.8, -1), 0), (0.02, squelch(1, -2, 0.4), -12)), 'voix')
    write(m, 'cri2', layer((0, breath(0.9, 0), 0), (0.0, snap(-3, 0.3), -14)), 'voix')

    # mort (3,6 s) : longue plainte, il se fletrit (bois qui craque), s'effondre dans la terre
    x = layer((0, groan2(1.8, -1.5), 0), (1.2, crack(1, -3, 1.0), -4), (1.5, thud(-4, 0.9), -2), (1.7, dirt(-3, 1.4), -6))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : la vase gargouille, le bois craque doucement
    write(m, 'ambiance1', layer((0, lp(swamp(1.8, -2, 6.0), 2200), 0), (0.6, lp(crack(0, -4, 0.6), 2500), -12)), 'ambiance')
    write(m, 'ambiance2', layer((0, lp(breath(1.4, -3), 1800), 0), (0.3, lp(swamp(1.2, -3, 1.0), 2200), -10)), 'ambiance')



# ------------------------------------------------------------------------------------------------ briques Ronceraine
# Ronceraine, la Reine des Ronces (Jardins Suspendus) : vrais fouets, vraies branches et tiges de celeri qui cassent, vrais
# buissons et feuillages froisses, vraie herbe arrachee, vraies abeilles, vrais bouchons qui sautent (cosses), vrai vent dans
# les arbres ; pour la voix, un vrai feulement de chat et un vrai cri de femme (une reine vegetale, pas un monstre de synthe).

def lash(v=0, st=0.0, d=0.45):
    sid, t = [(529925, 0.0), (615761, 0.0), (885624, 0.08)][v % 3]
    return T('ron_whip', sid, t, d, st, 0.001, 0.15)                  # vrai fouet qui claque


def slap(st=0.0, d=0.6):
    return T('ron_whip', 388034, 0.46, d, st, 0.002, 0.2)              # vraie salade frappee (impact vegetal mouille)


def twig(v=0, st=0.0, d=0.45):
    sid, t = [(452570, 0.0), (164472, 0.0), (364699, 0.0)][v % 3]
    return T('ron_branch', sid, t, d, st, 0.001, 0.15)                 # vraie branche qui casse


def crunch(d=1.2, st=0.0, t=0.1):
    return T('ron_branch', 452109, t, d, st, 0.003, 0.3)               # vraies branches qui craquent en serie


def snapc(v=0, st=0.0, d=0.5):
    sid, t = [(388020, 0.17), (862074, 0.49), (862075, 0.47), (862076, 0.44)][v % 4]
    return T('ron_celery', sid, t, d, st, 0.001, 0.18)                 # vraie tige qui se rompt (celeri)


def rustle(d=1.2, st=0.0, sid=560261, t=0.3):
    return T('ron_bush', sid, t, d, st, 0.02, 0.35)                    # vrai buisson froisse


def leaves(d=1.5, st=0.0, t=0.1, sid=594400):
    return T('ron_leaves', sid, t, d, st, 0.03, 0.4)                   # vraies feuilles


def rip(d=1.2, st=0.0, t=0.1):
    return T('ron_rip', 364697, t, d, st, 0.005, 0.3)                  # vraie herbe et feuillage arraches


def bees(d=1.5, st=0.0, t=2.0, sid=582683):
    return T('ron_bees', sid, t, d, st, 0.08, 0.4)                     # vraies abeilles


def hive(d=1.5, st=0.0, t=3.0):
    return T('ron_hive', 243011, t, d, st, 0.1, 0.4)                   # vraie ruche


def pop(v=0, st=0.0, d=0.4):
    sid, t = [(622150, 0.07), (202230, 0.16), (882264, 0.0), (533740, 1.15)][v % 4]
    return T('ron_pop', sid, t, d, st, 0.001, 0.15)                    # vrai bouchon qui saute (cosse qui eclate)


def flutter(d=1.0, st=0.0, t=0.2, sid=877979):
    return T('ron_flutter', sid, t, d, st, 0.03, 0.3)                  # vrais battements (petales qui tourbillonnent)


def gust(d=1.5, st=0.0, sid=738085, t=0.0):
    return T('ron_gust', sid, t, d, st, 0.02, 0.4)                     # vraie bourrasque


def stretch(st=0.0, d=0.9):
    return T('ron_rope', 676988, 0.1, d, st, 0.005, 0.2)               # vraie corde tendue (liane qui se tend)


def feule(v=0, st=0.0, d=None):
    sid, t, dd = [(146963, 0.55, 0.9), (819958, 1.45, 1.5), (826834, 0.15, 0.6), (485952, 0.0, 0.6)][v % 4]
    return T('ron_cat_hiss', sid, t, d or dd, st, 0.01, 0.2)           # vrai feulement


def hissroar(d=2.0, st=0.0, t=0.2):
    return T('ron_cat_hiss', 559270, t, d, st, 0.01, 0.4)              # vrai feulement rugi


def scream(v=0, st=0.0, d=None):
    sid, t, dd = [(467126, 0.35, 1.7), (235592, 0.12, 2.0), (844114, 0.0, 3.3), (543914, 0.95, 1.6)][v % 4]
    return T('ron_scream', sid, t, d or dd, st, 0.01, 0.35)            # vrai cri de femme


def whisper(v=0, st=0.0, d=0.7):
    return T('ron_whisper', [832742, 832743, 832744][v % 3], 0.0, d, st, 0.01, 0.2)   # vrais chuchotements


def ronceraine(rng):
    m = 'ronceraine'
    # eveil (3,1 s) : le noeud de ronces craque et se froisse de plus en plus fort, puis s'ouvre d'un coup (frappe a 3 s)
    x = layer((0, rustle(2.6, -2, 635053, 0.5), -2), (0.4, crunch(2.0, -2), -6), (1.6, rip(1.4, -1, 1.2), -4), (2.95, twig(0, -2), 0),
              (2.95, slap(-1), -3))
    write(m, 'eveil', x, 'charge')

    # cri (2) : feulement court
    write(m, 'cri1', feule(1, 1, 1.0), 'voix')
    write(m, 'cri2', feule(0, 0, 1.0), 'voix')

    # rugissement (2) : vrai cri de femme, feulement dessous
    write(m, 'rugissement1', layer((0, scream(3, -1), 0), (0.0, hissroar(1.6, -1), -10)), 'voix')
    write(m, 'rugissement2', layer((0, scream(1, -1.5), 0), (0.05, feule(1, -1), -9)), 'voix')

    # fouet : le fouet de ronce claque (claquement a 0,1 s)
    write(m, 'fouet', layer((0.08, lash(0), 0), (0.0, flutter(0.35, 0, 0.45), -8), (0.1, twig(1, 2), -10)), 'attaque')

    # etreinte : les ronces jaillissent du sol (a 0,2 s) : terre, feuillage arrache, branches qui craquent
    write(m, 'etreinte', layer((0.0, rip(1.0, -1, 0.1), -3), (0.18, crunch(0.9, -1, 0.4), 0), (0.2, lowshelf(clod(-2, 0.4), 120, 4), -6)), 'attaque')

    # ronce (3) : une ronce se referme (tige qui casse, feuilles)
    write(m, 'ronce1', layer((0, crunch(0.6, 1, 0.4), 0), (0.0, snapc(1, -1), -6)), 'impact')
    write(m, 'ronce2', layer((0, snapc(1, -1), 0), (0.0, twig(0, 1), -8)), 'impact')
    write(m, 'ronce3', layer((0, crunch(0.6, 0, 0.4), 0), (0.0, snapc(2, 0), -6)), 'impact')

    # graines : les boutons s'ouvrent et crachent (froissement, deux bouchons)
    write(m, 'graines', layer((0, rustle(0.8, 0, 560261, 0.55), -4), (0.25, pop(0, -1), 0), (0.4, pop(1, 1), -3)), 'attaque')

    # cosse (3) : une cosse eclate au sol (bouchon + salade ecrasee)
    write(m, 'cosse1', layer((0, pop(1, -2), 0), (0.01, slap(0, 0.5), -5)), 'impact')
    write(m, 'cosse2', layer((0, pop(0, -1), 0), (0.01, rip(0.5, 0, 1.15), -6)), 'impact')
    write(m, 'cosse3', layer((0, pop(0, -3), 0), (0.02, slap(1, 0.5), -7)), 'impact')

    # essaim : la ruche s'ouvre, l'essaim jaillit (0,3 s)
    write(m, 'essaim', layer((0, hive(1.6, 0, 4.0), -4), (0.25, swell(bees(1.4, 0, 6.0), 0.15), 0), (0.25, gust(0.6, 2, 381853, 0.1), -12)), 'attaque')

    # bourdon (2) : l'essaim qui suit sa cible
    write(m, 'bourdon1', bees(1.1, 0, 9.0), 'ambiance')
    write(m, 'bourdon2', bees(1.1, 0, 8.0, 582684), 'ambiance')

    # petales (1,6 s) : tourbillon de petales (bourrasque + battements), lames qui sifflent
    write(m, 'petales', layer((0, swell(gust(1.6, 0, 146932, 1.2), 0.4), 0), (0.3, flutter(1.2, 1, 0.1), -4), (0.5, leaves(1.0, 1, 0.2), -8)), 'attaque')

    # saisie : la liane se tend et agrippe (0,15 s), on est tire
    write(m, 'saisie', layer((0, lash(1, -2), 0), (0.1, stretch(0), -3), (0.4, rip(0.8, 0, 1.15), -7)), 'attaque')

    # communion (3 s) : le vent tourne dans le jardin, chuchotements, l'essaim s'apaise
    x = layer((0, swell(T('ron_wind_trees', 223640, 2.0, 3.0, -1, 0.3, 0.8), 1.0), 0), (0.6, whisper(0, -1), -6), (1.4, whisper(1, -1.5), -7),
              (2.1, whisper(2, -1), -8))
    write(m, 'communion', x, 'charge')

    # lys_brise : un lys se brise (tige, feuillage qui retombe)
    write(m, 'lys_brise', layer((0, snapc(1, 2), 0), (0.05, leaves(0.8, 1, 0.1, 489940), -6)), 'impact')

    # eclosion (2,4 s) : immense bourrasque, feuillage, onde de choc de vent
    write(m, 'eclosion', layer((0, gust(2.4, -2, 688085, 0.7), 0), (0.0, rustle(2.0, -1, 635053, 2.6), -4), (0.0, slap(-3), -3)), 'impact')

    # pas (4) : vraies fenetres d'une marche dans l'herbe, appuyees
    for v, (sid, t, st) in enumerate([(488074, 0.05, -2), (362249, 0.85, -3), (521587, 0.75, -2.5), (521587, 1.45, -3)]):
        x = layer((0, lowshelf(T('ron_grass_steps', sid, t, 0.42, st, 0.003, 0.12), 110, 4), 0), (0.0, leaves(0.3, st, 0.15, 489940), -14))
        write(m, f'pas{v + 1}', x, 'pas')

    # mort (3,6 s) : long cri qui s'eteint, elle se fletrit (branches qui craquent), s'effondre dans le feuillage
    x = layer((0, scream(1, -1.5), 0), (1.4, crunch(1.5, -2, 1.0), -4), (2.0, rustle(1.6, -2, 59315, 1.0), -4))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : feuillage au vent, oiseaux du jardin au loin
    write(m, 'ambiance1', layer((0, lp(T('ron_wind_trees', 223640, 6.0, 2.0, 0, 0.3, 0.6), 5000), 0), (0.4, lp(leaves(1.2, 0, 3.0), 4000), -8)), 'ambiance')
    write(m, 'ambiance2', layer((0, lp(T('ron_birds', 207120, 4.0, 2.0, 0, 0.3, 0.6), 6000), -2), (0.2, lp(rustle(1.4, -1, 764900, 1.8), 4000), -8)), 'ambiance')


# ------------------------------------------------------------------------------------------------ briques Vesperal
# Vesperal, l'Organiste des Morts (Catacombes) : vrai grand orgue de cathedrale (Stephansdom de Vienne, cathedrales), vraies
# cloches de glas (cloche funebre, cloche du cimetiere Montparnasse), vrai choeur orthodoxe, vraie messe a la Sagrada Familia,
# vrais os, vraies chaines, vraie torche, vrais gemissements et un vrai dernier souffle.

def organ(t=11.0, d=2.2, st=0.0, sid=527206):
    return T('ves_orgue', sid, t, d, st, 0.02, 0.5)                    # vrai grand orgue de cathedrale


def pipe_blow(st=0.0, d=0.8):
    return T('ves_orgue', 672939, 0.1, d, st, 0.01, 0.25)              # vrai souffle dans un tuyau d'orgue


def knell(st=0.0, d=4.5, t=0.0, sid=731272):
    return T('ves_glas', sid, t, d, st, 0.002, 1.2)                    # vraie cloche de glas


def funeral(st=0.0, d=5.0, t=0.0):
    return T('ves_glas', 329324, t, d, st, 0.002, 1.5)                 # vraie cloche funebre


def choir(d=3.0, st=0.0, t=2.0):
    return T('ves_choir2', 869841, t, d, st, 0.15, 0.8)                # vrai choeur orthodoxe


def mass(d=3.0, st=0.0, t=23.0):
    return T('ves_cathedral', 241686, t, d, st, 0.2, 0.8)              # vraie messe chantee dans une cathedrale


def moan(v=0, st=0.0, d=None):
    sid, t, dd = [(643741, 0.0, 2.6), (329519, 0.0, 2.2), (204966, 0.4, 2.6), (204965, 5.5, 2.4)][v % 4]
    return T('gal_ghost', sid, t, d or dd, st, 0.02, 0.4)              # vrais gemissements


def groan(v=0, st=0.0, d=1.4):
    sid, t = [(196723, 0.0), (594010, 0.0), (244320, 4.6)][v % 3]
    return T('ves_groan2' if sid != 244320 else 'gal_zombie', sid, t, d, st, 0.01, 0.3)   # vrais rales


def bones(d=1.2, st=0.0, t=0.2):
    return T('ves_bones', 473526, t, d, st, 0.01, 0.25)                # vrais os qui s'entrechoquent


def crack(v=0, st=0.0):
    sid = [147993, 145363, 774962][v % 3]
    return T('ves_skeleton', sid, 0.0, 0.5, st, 0.002, 0.15)           # vrai os qui craque


def chain(d=1.0, st=0.0, t=0.0, sid=593458):
    return T('ves_chain', sid, t, d, st, 0.005, 0.2)                   # vraie chaine


def thurible(d=1.2, st=0.0, t=0.9):
    return T('ves_thurible', 871608, t, d, st, 0.01, 0.3)              # vraie chaine qui balance


def whoosh(v=0, st=0.0):
    sid = [422513, 876166][v % 2]
    return T('ves_whoosh', sid, 0.0, 0.35, st, 0.002, 0.12)            # vrai baton qui fend l'air


def torch(d=0.9, st=0.0, t=0.6):
    return T('ves_torch', 249809, t, d, st, 0.01, 0.3)                 # vraie torche agitee


def slab(v=0, st=0.0, d=0.9):
    g, sid = [('ves_stone', 513694), ('ves_stone2', 350750), ('ves_stone', 703248)][v % 3]
    t = 0.4 if sid == 350750 else 0.0
    return T(g, sid, t, d, st, 0.002, 0.3)                            # vraie dalle de pierre qui frappe


def breath_last(st=0.0):
    return T('ves_breath2', 843573, 0.0, 3.0, st, 0.01, 0.6)           # vrai dernier souffle


def crypt(d=2.0, t=20.0, sid=524630):
    return hp(T('ves_cathedral', sid, t, d, 0, 0.3, 0.6), 220)         # vraie nef de cathedrale (rumeur, pas, echo)


def vesperal(rng):
    m = 'vesperal'
    # eveil (3 s) : les os s'assemblent sous la soutane, chuchotements, les cierges s'allument d'un souffle (2,3 s) ;
    # l'accord d'orgue est joue a part a 3 s
    x = layer((0, swell(crypt(3.0, 20.0), 1.5), -8), (0.2, bones(1.6, -1, 0.3), -2), (1.3, whisper(0, -1, 1.2), -9),
              (2.25, torch(0.7, -2, 0.9), -1))
    write(m, 'eveil', x, 'charge')

    # cri (2) : rale de gorge seche
    write(m, 'cri1', layer((0, groan(0, 0, 1.1), 0), (0.0, moan(1, 1, 0.9), -10)), 'voix')
    write(m, 'cri2', layer((0, groan(1, -1, 1.2), 0), (0.05, crack(0, -1), -8)), 'voix')

    # rugissement (2) : long gemissement d'outre-tombe, rale dessous
    write(m, 'rugissement1', layer((0, moan(0, -1), 0), (0.0, groan(2, -1, 2.0), -9)), 'voix')
    write(m, 'rugissement2', layer((0, moan(1, -1), 0), (0.1, groan(0, -1, 1.2), -9)), 'voix')

    # encensoir : la chaine balance, l'encensoir fend l'air (0,15 s), braises
    write(m, 'encensoir', layer((0, thurible(0.8, 0, 1.3), -3), (0.1, whoosh(1, -2), 0), (0.15, torch(0.6, 0, 1.6), -6)), 'attaque')

    # accord : grand accord d'orgue de cathedrale
    write(m, 'accord', layer((0, organ(11.0, 2.4), 0), (0.0, lp(organ(47.0, 2.4, 0, 462340), 900), -8)), 'attaque')

    # glas : coup de cloche funebre
    write(m, 'glas', layer((0, T('ves_glas', 454855, 0.0, 4.0, 0, 0.002, 1.2), 0), (0.0, funeral(0, 3.5), -6)), 'attaque')

    # tombe (3) : une colonne d'ame frappe les dalles
    write(m, 'tombe1', layer((0, slab(0), 0), (0.0, crack(1, -2), -9)), 'impact')
    write(m, 'tombe2', layer((0, slab(1, -1), 0), (0.0, crack(0, -2), -8)), 'impact')
    write(m, 'tombe3', layer((0, slab(2, -1, 1.0), 0), (0.0, crack(2, -1), -8)), 'impact')

    # fugue : l'orgue lance une course de notes (passage vif) et le choeur repond
    write(m, 'fugue', layer((0, organ(6.0, 2.0, 0, 544386), 0), (0.3, choir(1.6, 0, 3.0), -8)), 'attaque')

    # notes : l'orgue tonne vers la voute, les notes tombent (debut de la pluie a 1,1 s)
    write(m, 'notes', layer((0, organ(32.0, 2.2), 0), (0.6, pipe_blow(2, 0.8), -6)), 'attaque')

    # note (3) : une note frappe le sol (souffle de tuyau, petit choc de pierre)
    for v, st in enumerate((0, 1, -2)):
        write(m, f'note{v + 1}', layer((0, pipe_blow(st, 0.55), 0), (0.0, T('ves_stone2', 431019, 0.0, 0.3, st, 0.001, 0.1), -6)), 'impact')

    # dies irae (jugement a 0,4 s) : cloche funebre, choeur, les dalles tremblent
    write(m, 'dies_irae', layer((0, swell(moan(3, -1, 0.6), 0.4), -6), (0.38, funeral(0, 4.0, 0.0), 0), (0.4, slab(2, -1, 1.6), -6)), 'impact')

    # requiem : le grand orgue joue a pleins jeux, la messe des morts monte dessous
    write(m, 'requiem', layer((0, organ(47.0, 3.4, 0, 544386), 0), (0.2, swell(mass(3.0, 0, 23.0), 0.8), -6)), 'charge')

    # tuyau_brise : un tuyau d'orgue en bronze s'effondre et se brise (metal, verre, dernier souffle du tuyau)
    write(m, 'tuyau_brise', layer((0, T('ves_pipe', 682736, 0.0, 1.4, 0, 0.002, 0.4), 0), (0.02, T('ves_glass', 336425, 0.5, 1.4, -1, 0.002, 0.4), -6),
                                  (0.0, pipe_blow(-2, 0.7), -9)), 'impact')

    # final (fin du requiem) : accord final a pleins jeux, glas, onde sur toute la salle
    write(m, 'final', layer((0, organ(80.0, 3.2, 0, 462340), 0), (0.0, knell(0, 3.2), -4), (0.0, slab(0, -2, 1.2), -6)), 'impact')

    # pas (4) : vraie marche sur dalles de pierre, os qui cliquettent
    for v, (sid, t) in enumerate([(757207, 0.0), (757207, 1.18), (117631, 0.78), (117631, 2.37)]):
        x = layer((0, lp(lowshelf(T('ves_steps2', sid, t, 0.4, -1, 0.006, 0.14), 120, 3), 2600), 0), (0.0, bones(0.35, 0, 0.6 + v * 0.3), -14))
        write(m, f'pas{v + 1}', x, 'pas')

    # mort (3,6 s) : long gemissement, dernier souffle, les os s'effondrent sous la soutane, l'orgue s'eteint
    x = layer((0, moan(3, -1, 2.0), 0), (1.0, breath_last(-1), -4), (1.6, bones(1.6, -2, 1.5), -3))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : cathedrale souterraine, chuchotements ; messe lointaine
    write(m, 'ambiance1', layer((0, lp(crypt(4.0, 40.0), 5000), 0), (0.8, lp(whisper(1, -1, 1.4), 4000), -12)), 'ambiance')
    write(m, 'ambiance2', layer((0, lp(crypt(4.0, 8.0, 325150), 5000), 0), (0.5, lp(mass(2.0, 0, 6.0), 3000), -16)), 'ambiance')



# ------------------------------------------------------------------------------------------------ briques Fornax

def anvil(v=0, st=0.0, d=1.3):
    t = (0.2, 2.36, 4.14, 7.56)[v % 4]
    return T('for_anvil', 434339, t, d, st, 0.001, 0.5)                  # vrai marteau de forgeron sur une vraie enclume


def struck(v=0, st=0.0, d=1.1):
    t = (0.42, 1.6, 2.82, 5.22)[v % 4]
    return T('for_smith', 727426, t, d, st, 0.001, 0.4)                  # vraie piece de metal frappee (grosse resonance)


def clang(st=0.0, d=1.6, sid=614062):
    return T('for_clang', sid, 0.0, d, st, 0.001, 0.5)                    # vrai impact de metal lourd


def crash(st=0.0, d=1.8):
    return T('for_drop', 859154, 0.98, d, st, 0.001, 0.6)                 # vrai bloc de metal lache dans une benne


def debris_fall(st=0.0, d=1.6, sid=703247):
    return T('for_drop', sid, 0.0, d, st, 0.002, 0.5)                     # vrais gravats qui tombent


def flame(v=0, st=0.0, d=1.0):
    sid, t = ((244926, 0.06), (260555, 0.2), (412558, 0.8))[v % 3]
    return T('for_fire', sid, t, d, st, 0.01, 0.35)                       # vrai souffle de feu


def furnace(d=2.0, st=0.0):
    return lp(T('for_smith', 386149, 1.0, d, st, 0.1, 0.5), 2600)        # vrai foyer de forge (charbon + ventilation) : le coeur du colosse


def boom(d=2.5, st=0.0):
    return lp(T('for_rumble', 879263, 0.0, d, st, 0.002, 0.8), 2000)      # vraie detonation qui roule


def quake2(d=2.0, st=-1.0, t=0.2):
    return lp(T('for_rumble', 222521, t, d, st, 0.03, 0.6), 1800)        # vraie terre qui craque et tremble


def lava(d=1.5, st=-2.0, t=5.4):
    return lp(T('for_lava', 456806, t, d, st, 0.05, 0.4), 3000)          # vraie boue brulante qui bouillonne


def hiss(d=1.2, st=0.0, sid=398077):
    return T('for_steam', sid, 0.2, d, st, 0.02, 0.4)                     # vraie vapeur qui siffle


def bellows(d=1.6, st=0.0, t=1.9):
    return T('for_bellows', 368498, t, d, st, 0.02, 0.35)                 # vrai soufflet de forge


def sparks(d=1.2, st=0.0):
    return T('for_grinder', 453327, 1.36, d, st, 0.002, 0.4)              # vraie meuleuse qui crache des etincelles


def creak(d=1.4, st=-1.0, t=1.0):
    return T('for_creak', 882559, t, d, st, 0.05, 0.4)                    # vraie lourde porte de fer qui grince


def chain(st=0.0, d=0.9):
    return T('for_chain', 561756, 0.0, d, st, 0.002, 0.3)                 # vraie chaine lourde


def fornax(rng):
    m = 'fornax'
    # eveil (3 s) : la chaudiere se reveille, la porte du foyer grince, le feu s'embrase (2,4 s) ; marteau a 3 s
    x = layer((0, swell(furnace(3.0, -1), 1.6), -6), (0.6, T('for_door', 880543, 0.4, 1.4, -3, 0.02, 0.4), -6), (2.3, flame(1, -1, 1.0), 0))
    write(m, 'eveil', x, 'charge')

    # cri (2) : le metal du colosse grince, souffle de vapeur
    write(m, 'cri1', layer((0, creak(0.9, 0, 2.2), 0), (0.05, hiss(0.6, 0, 234782), -8)), 'voix')
    write(m, 'cri2', layer((0, T('for_creak', 828392, 0.2, 1.0, -2, 0.02, 0.3), 0), (0.0, hiss(0.7, -1, 881270), -9)), 'voix')

    # rugissement (2) : un haut fourneau qui rugit (feu force) et une bete enorme dessous
    write(m, 'rugissement1', layer((0, flame(1, -1, 1.5), 0), (0.05, loudest('geo_lion_roar', 567803, 1.5, -1, 0.02, 0.4), -6),
                                   (0.0, furnace(1.6, -2), -9)), 'voix')
    write(m, 'rugissement2', layer((0, flame(0, -1, 1.4), 0), (0.05, loudest('geo_bear_roar', 445983, 1.2, -1, 0.02, 0.4), -5)), 'voix')

    # marteau : joue 0,1 s avant l'impact : le marteau fend l'air, frappe la dalle (enclume + bloc de metal), la pierre se fend
    write(m, 'marteau', layer((0, flame(0, -2, 0.3), -6), (0.1, anvil(0, -3, 1.4), 0),
                              (0.1, crash(-2, 1.4), -4)), 'attaque')

    # tenailles : les machoires de fer claquent, la chaine suit
    write(m, 'tenailles', layer((0, flame(1, -2, 0.5), -4), (0.25, T('for_drop', 693582, 0.0, 0.8, -2, 0.001, 0.3), 0),
                                (0.3, chain(-1), -6)), 'attaque')

    # coulee : la poche bascule (grincement), le metal se deverse en sifflant et bouillonne
    write(m, 'coulee', layer((0, creak(0.6, -1, 3.0), -4), (0.2, flame(2, -2, 1.2), -2), (0.25, lava(2.0, -1), 0)), 'attaque')

    # etincelles : gerbe de rivets chauffes (meuleuse), petit tintement
    write(m, 'etincelles', layer((0, sparks(1.1, 0), 0), (0.0, T('for_anvil', 521972, 0.0, 0.5, 2, 0.001, 0.2), -8)), 'attaque')

    # rivet (3) : un rivet ardent frappe le sol et siffle
    for v, st in enumerate((0, 1.5, -1)):
        write(m, f'rivet{v + 1}', layer((0, T('for_drop', 693582, 0.0, 0.35, st + 5, 0.001, 0.15), 0),
                                       (0.02, hiss(0.4, st, 234782), -10)), 'impact')

    # soufflet : les soufflets aspirent puis expirent (joue 0,2 s avant l'onde), le feu ronfle
    write(m, 'soufflet', layer((0, bellows(1.5, -2), 0), (0.15, flame(0, -2, 1.2), -2), (0.2, furnace(1.2, -3), -8)), 'attaque')

    # enclume (3) : une enclume tombe du plafond et s'ecrase (enclume + metal lourd + gravats)
    for v in range(3):
        write(m, f'enclume{v + 1}', layer((0, struck(v, -2, 1.2), 0), (0.0, crash(-1 - v * 0.5, 1.4), -3),
                                         (0.02, debris_fall(0, 1.0, (703247, 703248, 703247)[v]), -9)), 'impact')

    # fournaise : la montagne tremble (detonation + seisme), le feu jaillit des failles
    write(m, 'fournaise', layer((0, boom(2.6, -1), 0), (0.0, quake2(2.4, -1), -4), (0.1, flame(2, -2, 1.6), -5)), 'impact')

    # forge : les enclumes runiques s'eveillent (grand coup d'enclume, resonance, chaudiere qui monte)
    write(m, 'forge', layer((0, anvil(0, -3, 1.0), 0), (0.0, swell(furnace(3.0, -1), 0.8), -6), (0.7, flame(1, -2, 1.4), -3)), 'charge')

    # frappe runique (3) : le marteau spectral frappe l'enclume
    for v, st in enumerate((0, 1, -1)):
        write(m, f'frappe_runique{v + 1}', layer((0, anvil(v + 1, st, 1.2), 0), (0.0, struck(v + 1, st - 2, 0.9), -8)), 'impact')

    # enclume brisee : l'enclume runique se fend et s'effondre
    write(m, 'enclume_brisee', layer((0, crash(-2, 1.6), 0), (0.05, debris_fall(-1, 1.6, 703247), -4), (0.0, hiss(1.0, -1), -10)), 'impact')

    # pas (4) : vraie marche lourde sur du metal, sol qui encaisse
    for v, t in enumerate((0.66, 1.78, 3.44, 4.62)):
        x = layer((0, lp(lowshelf(T('for_steps', 50724, t, 0.45, -2, 0.004, 0.16), 120, 4), 3000), 0),
                  (0.0, lp(debris_fall(-3, 0.4, 693582), 900), -10))
        write(m, f'pas{v + 1}', x, 'pas')

    # mort (3,6 s) : la chaudiere s'etouffe, la vapeur s'echappe, le colosse s'effondre (gravats a 2,2 s)
    x = layer((0, furnace(1.8, -3), -4), (0.4, hiss(2.0, -2, 365071), -4), (1.8, creak(1.0, -3, 4.0), -6), (2.2, crash(-3, 1.4), 0))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : la forge gronde, marteaux au loin
    write(m, 'ambiance1', layer((0, T('for_smith', 386149, 1.0, 6.0, 0, 0.5, 1.0), 0), (1.2, lp(anvil(1, -1, 1.0), 1500), -16)), 'ambiance')
    write(m, 'ambiance2', layer((0, T('for_smith', 386149, 5.0, 6.0, -1, 0.5, 1.0), 0), (2.8, lp(struck(2, -2, 1.0), 1400), -18)), 'ambiance')

# ------------------------------------------------------------------------------------------------ briques Ysolde

def sigh(v=0, st=0.0, d=None):
    sid, t, dd = ((318089, 0.0, 2.6), (663651, 0.0, 2.2), (491813, 0.0, 1.8), (427722, 0.0, 2.1))[v % 4]
    return T('yso_sigh', sid, t, d or dd, st, 0.02, 0.5)                 # vrai soupir de femme


def laugh(v=0, st=0.0, d=2.4, t=None):
    sid, tt = ((179924, 0.5), (315940, 0.6), (559107, 2.3), (368385, 0.5))[v % 4]
    return T('yso_laugh' if v % 4 < 3 else 'yso_laugh2', sid, tt if t is None else t, d, st, 0.02, 0.5)   # vrai rire de sorciere


def far_laugh(d=3.0, st=0.0):
    return lp(T('yso_laugh2', 241523, 0.0, d, st, 0.1, 0.6), 3500)      # vrai rire lointain


def moan(v=0, st=0.0, d=2.5, t=0.3):
    sid = (884111, 884112, 884113, 377737)[v % 4]
    return T('yso_moan', sid, t, d, st, 0.08, 0.6)                      # vraie plainte de femme fantome


def scream(v=0, st=0.0, d=1.4):
    sid, t = ((721498, 0.0), (673306, 0.9), (670315, 0.0), (721498, 0.7))[v % 4]
    return T('yso_scream', sid, t, d, st, 0.005, 0.4)                   # vrai cri de femme


def gasp(v=0, st=0.0, d=0.9):
    sid, t = ((318078, 0.3), (471875, 0.0), (318078, 0.3))[v % 3]
    return T('yso_gasp', sid, t, d, st, 0.004, 0.25)                    # vrai souffle coupe


def silk(v=0, st=0.0, d=0.6):
    sid = (389170, 667419, 320144)[v % 3]
    return T('yso_silk', sid, 0.0, d, st, 0.003, 0.2)                   # vrai tissu qui fouette l'air


def fan_snap(st=0.0):
    return T('yso_fan', 547710, 0.0, 0.5, st, 0.001, 0.15)              # vrai eventail qui claque


def ghost_whoosh(v=0, st=0.0, d=1.6):
    sid, t = ((856169, 1.9), (856169, 0.2))[v % 2]
    return T('yso_whoosh', sid, t, d, st, 0.02, 0.5)                    # vrai souffle spectral


def ghost_wind(d=3.0, st=0.0, t=10.0, sid=573671):
    return T('gal_wind_howl', sid, t, d, st, 0.2, 0.8)                       # vrai vent de maison hantee


def tinkle(d=1.4, st=0.0, t=0.0):
    return T('yso_crystal', 728699, t, d, st, 0.002, 0.5)               # vraies pampilles de lustre qui tintent


def chandelier_crash(v=0, st=0.0, d=1.8):
    sid, t = ((541601, 0.0), (336425, 0.0), (758207, 0.0))[v % 3]
    return T('yso_chandelier' if v % 3 == 0 else 'yso_glass', sid, t, d, st, 0.001, 0.6)   # vrai lustre / verre qui eclate


def curtain_draw(d=1.6, st=0.0, t=0.4, sid=51140):
    return T('yso_curtain', sid, t, d, st, 0.02, 0.4)                   # vrai rideau qui coulisse


def music_box(d=3.0, st=0.0, t=2.0, sid=344219):
    return lp(T('yso_musicbox', sid, t, d, st, 0.15, 0.8), 5000)        # vraie boite a musique


def whispers(d=3.0, st=0.0, t=1.0, sid=339827):
    return lp(T('yso_whisper', sid, t, d, st, 0.2, 0.6), 4500)          # vrais chuchotements


def heels(v=0, st=0.0):
    t = (0.32, 0.95, 1.6, 2.25)[v % 4]
    return T('yso_heels', 117608, t, 0.4, st, 0.003, 0.14)              # vrais talons sur un parquet


def ysolde(rng):
    m = 'ysolde'
    # eveil (3 s) : le vent froid se leve, chuchotements, une boite a musique s'eveille au loin ; l'eventail claque a 3 s
    x = layer((0, swell(ghost_wind(3.0, 0, 9.0), 1.5), -4), (0.3, whispers(2.6, 0, 0.5), -10), (1.0, music_box(2.0, 0, 1.0), -14),
              (2.3, tinkle(0.8, 0), -10))
    write(m, 'eveil', x, 'charge')

    # cri (2) : souffle coupe, petite plainte
    write(m, 'cri1', layer((0, gasp(0, 0, 0.9), 0), (0.1, moan(0, 0, 0.6, 1.2), -10)), 'voix')
    write(m, 'cri2', layer((0, gasp(1, 0, 0.7), 0), (0.05, silk(0, 0, 0.4), -10)), 'voix')

    # rugissement (2) : un cri de femme dans une grande salle, le vent du bal derriere
    write(m, 'rugissement1', layer((0, space(scream(0, 0, 1.6), 'cave', -6), 0), (0.0, ghost_whoosh(0, 0, 1.6), -10)), 'voix')
    write(m, 'rugissement2', layer((0, space(scream(2, 0, 1.4), 'cave', -6), 0), (0.1, ghost_wind(1.4, 0, 10.4), -14)), 'voix')

    # rire (2) : rire de la comtesse (un rire de vieille dame, un rire possede)
    write(m, 'rire1', space(laugh(0, 0, 2.6), 'cave', -8), 'voix')
    write(m, 'rire2', space(laugh(2, 0, 2.4), 'cave', -8), 'voix')

    # eventail : joue 0,1 s avant la frappe : la soie fouette l'air, l'eventail claque
    write(m, 'eventail', layer((0, silk(1, 0, 0.4), -2), (0.1, fan_snap(0), 0), (0.12, silk(0, 1, 0.4), -8)), 'attaque')

    # valse : joue 0,2 s avant la ruee : la robe tournoie, un souffle spectral traverse la salle
    write(m, 'valse', layer((0, silk(2, 0, 0.8), -2), (0.15, ghost_whoosh(0, 0, 1.4), 0), (0.2, laugh(3, 1, 0.8, 1.2), -14)), 'attaque')

    # lustres : les pampilles tintent, les lustres tremblent au plafond
    write(m, 'lustres', layer((0, tinkle(1.5, 0), 0), (0.1, tinkle(1.2, -1, 0.6), -6), (0.0, ghost_wind(1.4, 0, 11.0), -12)), 'attaque')

    # lustre (3) : un lustre de cristal s'ecrase
    for v in range(3):
        write(m, f'lustre{v + 1}', layer((0, chandelier_crash(v, (0, -1, 1)[v], 1.8), 0), (0.0, tinkle(0.8, 1 + v * 0.5, 0.2), -10)), 'impact')

    # danseurs : une reverence ; la musique s'emballe au loin, les danseurs s'envolent dans un souffle
    write(m, 'danseurs', layer((0, silk(2, 0, 0.6), -4), (0.15, ghost_whoosh(0, 0, 1.1), 0), (0.4, far_laugh(1.6, 0), -10)), 'attaque')

    # danseur (3) : un couple fantome passe en tournoyant
    for v in range(3):
        write(m, f'danseur{v + 1}', layer((0, ghost_whoosh(v % 2, (0, 1, -1)[v], 1.0), 0), (0.1, silk(v, 0, 0.5), -6)), 'impact')

    # soupir : joue 0,3 s avant l'onde : un long soupir, le vent glace suit
    write(m, 'soupir', layer((0, space(sigh(0, 0, 2.2), 'cave', -8), 0), (0.3, ghost_wind(1.6, 0, 10.2), -8)), 'attaque')

    # rideau : les rideaux de velours coulissent, le vent s'engouffre
    write(m, 'rideau', layer((0, curtain_draw(1.6, -1), 0), (0.3, curtain_draw(1.2, 0, 0.2, 532352), -4), (0.2, ghost_wind(1.4, 0, 10.6), -12)), 'attaque')

    # bal : la boite a musique joue, elle rit derriere son eventail, les danseurs surgissent
    write(m, 'bal', layer((0, music_box(2.6, 0, 6.0), -4), (0.8, laugh(1, 0, 1.6), -6), (1.0, ghost_whoosh(0, 0, 1.4), -8)), 'charge')

    # double (2) : un double se dechire en hurlant
    write(m, 'double1', layer((0, space(scream(2, 1, 1.3), 'cave', -6), 0), (0.05, ghost_whoosh(1, 1, 1.0), -6)), 'impact')
    write(m, 'double2', layer((0, space(scream(3, 0, 1.0), 'cave', -6), 0), (0.05, ghost_whoosh(0, 1, 1.0), -6)), 'impact')

    # trouvee : la vraie est demasquee : souffle coupe, le medaillon se fele (cristal)
    write(m, 'trouvee', layer((0, gasp(0, 0, 0.7), 0), (0.05, chandelier_crash(1, 1, 0.9), -4)), 'impact')

    # brume : la ronde s'efface dans la brume
    write(m, 'brume', layer((0, ghost_whoosh(0, -1, 1.4), 0), (0.1, whispers(1.2, 0, 3.0), -10)), 'impact')

    # pas (4) : talons sur le parquet, la soie froisse
    for v in range(4):
        write(m, f'pas{v + 1}', layer((0, heels(v, 0), 0), (0.0, silk(v, -1, 0.3), -12)), 'pas')

    # mort (3,6 s) : longue plainte, le medaillon se brise (1,2 s), un dernier soupir, la robe retombe
    x = layer((0, moan(1, 0, 2.0, 0.5), 0), (1.1, chandelier_crash(2, 1, 1.0), -6), (1.8, sigh(1, 0, 1.8), -2), (2.2, silk(2, -1, 0.8), -10))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : valse lointaine et chuchotements ; vent dans le manoir et rire lointain
    write(m, 'ambiance1', layer((0, music_box(5.0, 0, 1.0, 346182), -6), (0.8, whispers(4.0, 0, 2.0), -10)), 'ambiance')
    write(m, 'ambiance2', layer((0, ghost_wind(5.0, 0, 8.0), 0), (2.0, far_laugh(2.5, 0), -14)), 'ambiance')

# ------------------------------------------------------------------------------------------------ briques Jadeon

def gong(v=0, st=0.0, d=4.0):
    sid, t = ((879271, 0.0), (853153, 0.0), (369428, 0.0))[v % 3]
    return T('jad_gong', sid, t, d, st, 0.002, 1.2)                     # vrai gong de temple


def bowl(d=3.0, st=0.0, sid=271370, t=0.0):
    return T('jad_bowl', sid, t, d, st, 0.003, 1.0)                     # vrai bol chantant


def chime(d=1.2, st=0.0, t=0.0, sid=398496):
    return T('jad_chimes', sid, t, d, st, 0.002, 0.5)                   # vrais carillons a vent


def grind(v=0, st=0.0, d=0.4):
    sid = (743257, 743256, 743250)[v % 3]
    return T('jad_stone', sid, 0.0, d, st, 0.003, 0.1)                  # vraie pierre qui frotte


def stone_crack(v=0, st=0.0, d=0.8):
    sid, t = ((866169, 0.0), (539973, 0.0))[v % 2]
    return T('jad_crack', sid, t, d, st, 0.001, 0.3)                    # vraie pierre qui se fend


def jade_break(v=0, st=0.0, d=1.0):
    sid, t = ((583310, 0.0), (565642, 0.0), (148036, 0.0))[v % 3]
    return T('jad_ceramic', sid, t, d, st, 0.001, 0.4)                  # vraie ceramique / carrelage qui eclate


def dragon_roar(v=0, st=0.0, d=2.0):
    sid, t = ((442964, 0.0), (85568, 0.0), (315823, 0.0))[v % 3]
    return T('jad_dragon', sid, t, d, st, 0.01, 0.6)                    # vrai rugissement de dragon


def rumble(v=0, st=0.0, d=2.0):
    sid, t = ((345732, 0.0), (223539, 0.0))[v % 2]
    return T('jad_growl', sid, t, d, st, 0.02, 0.6)                     # vrai grondement profond


def emp_laugh(st=0.0, d=3.0):
    return T('jad_laugh', 119459, 0.5, d, st, 0.02, 0.6)                # vrai rire d'homme


def emp_grunt(v=0, st=0.0, d=0.8):
    sid = (786287, 536751, 788782)[v % 3]
    return T('jad_grunt', sid, 0.0, d, st, 0.004, 0.25)                 # vrai grognement d'effort


def jwhoosh(v=0, st=0.0, d=0.8):
    sid, t = ((449996, 0.0), (459941, 0.0), (389458, 0.0))[v % 3]
    return T('jad_whoosh', sid, t, d, st, 0.005, 0.3)                   # vrai souffle


def taiko(v=0, st=0.0, d=1.4):
    sid, t = ((347126, 0.0), (486140, 0.0))[v % 2]
    return T('jad_drum', sid, t, d, st, 0.001, 0.5)                     # vrai tambour taiko


def rock(v=0, st=0.0, d=0.8):
    sid = (843548, 385938, 319222)[v % 3]
    return T('jad_rock', sid, 0.0, d, st, 0.001, 0.3)                   # vrai choc de pierre


def om(d=3.0, st=0.0, t=0.5):
    return T('jad_om', 696440, t, d, st, 0.2, 0.8)                      # vrai « aum » chante


def bamboo(v=0, st=0.0, d=0.6):
    sid = (386888, 191766)[v % 2]
    return T('jad_bamboo', sid, 0.0, d, st, 0.002, 0.2)                 # vrai bambou


def jadeon(rng):
    m = 'jadeon'
    # eveil (3 s, le gong de la frappe est a part) : la pierre craque et frotte, un « aum » grave monte, un bol chante
    x = layer((0, grind(0, -2, 0.4), -4), (0.4, stone_crack(0, -2, 0.8), -4), (0.9, grind(2, -3, 0.3), -6), (0.6, swell(om(2.4, -1, 1.0), 1.2), -6),
              (1.8, bowl(1.2, 0), -10))
    write(m, 'eveil', x, 'charge')
    # cri (2) : grognement d'effort, la pierre craque
    write(m, 'cri1', layer((0, emp_grunt(0, -1, 0.7), 0), (0.02, stone_crack(0, 0, 0.5), -8)), 'voix')
    write(m, 'cri2', layer((0, emp_grunt(2, -1, 0.9), 0), (0.02, grind(1, 0, 0.3), -8)), 'voix')
    # rugissement (2) : grondement profond qui resonne dans le temple
    write(m, 'rugissement1', layer((0, space(rumble(0, 0, 2.2), 'cave', -6), 0), (0.05, rock(0, -2, 0.8), -8)), 'voix')
    write(m, 'rugissement2', layer((0, space(rumble(1, 0, 2.4), 'cave', -6), 0), (0.0, taiko(0, 0, 1.2), -8)), 'voix')
    # rire : rire grave de l'empereur
    write(m, 'rire', space(emp_laugh(0, 2.6), 'cave', -8), 'voix')
    # paume (0,15 s avant le choc) : souffle, puis la paume s'abat (pierre + taiko)
    write(m, 'paume', layer((0, jwhoosh(0, -1, 0.5), -2), (0.15, rock(1, -2, 0.8), 0), (0.15, space(rock(0, -3, 1.0), 'cave', -6), -2)), 'attaque')
    # disques : les disques tournoient (souffle), les carillons de jade tintent
    write(m, 'disques', layer((0, jwhoosh(1, 0, 0.9), 0), (0.1, chime(1.2, 0, 0.0), -6), (0.3, jwhoosh(2, 1, 0.6), -4)), 'attaque')
    for v in range(3):
        write(m, f'disque{v + 1}', layer((0, jade_break(0, (0, 2, -1)[v], 0.6), 0), (0.0, bamboo(0, v, 0.4), -6)), 'impact')
    # dragon : le dragon de jade rugit et file
    write(m, 'dragon', layer((0, dragon_roar(0, 0, 2.0), 0), (0.1, jwhoosh(0, -2, 0.8), -6)), 'attaque')
    # portes : un gong voile, la pierre des portes coulisse
    write(m, 'portes', layer((0, gong(2, 0, 2.4), -2), (0.2, grind(0, -3, 0.4), -4), (0.5, grind(1, -3, 0.4), -6)), 'attaque')
    for v in range(3):
        write(m, f'porte{v + 1}', layer((0, rock(v, -1, 0.8), 0), (0.0, taiko(v % 2, 0, 0.9), -6)), 'impact')
    # sceptre (0,1 s avant le choc) : le sceptre fend l'air (bambou) et frappe le sol (taiko + pierre)
    write(m, 'sceptre', layer((0, bamboo(1, 0, 0.5), -2), (0.1, taiko(0, -1, 1.4), 0), (0.1, rock(2, -2, 0.8), -4)), 'attaque')
    # lotus : carillons, souffle des petales, bol chantant
    write(m, 'lotus', layer((0, chime(1.4, 0, 1.0, 879798), -2), (0.15, jwhoosh(1, 2, 0.8), 0), (0.0, bowl(1.6, 0, 841989), -8)), 'attaque')
    # regard : le « aum » et le bol chantant, un gong tres grave
    write(m, 'regard', layer((0, om(3.0, 0, 3.0), 0), (0.0, bowl(3.0, 0, 271370, 0.0), -6), (0.2, gong(0, -2, 2.8), -8)), 'charge')
    # gong : il va se retourner
    write(m, 'gong', gong(1, 0, 3.0), 'charge')
    # petrifie : la pierre gagne (frottement, fissure, cristal)
    write(m, 'petrifie', layer((0, grind(2, -2, 0.3), 0), (0.1, grind(0, -1, 0.4), -2), (0.3, stone_crack(1, 0, 0.6), -2)), 'impact')
    # fissure (3) : le sceau se fend
    for v in range(3):
        write(m, f'fissure{v + 1}', layer((0, stone_crack(v % 2, v * 0.5, 0.7), 0), (0.02, jade_break(1, v, 0.5), -8)), 'impact')
    # sceau brise : le sceau eclate, gong et carillons
    write(m, 'sceau_brise', layer((0, jade_break(2, 0, 1.6), 0), (0.0, gong(1, 2, 2.0), -8), (0.2, chime(1.2, 0, 2.0), -10)), 'impact')
    # pas (4) : il flotte : de petits carillons tintent
    for v in range(4):
        write(m, f'pas{v + 1}', chime(0.45, (0, 1, -1, 2)[v], 0.3 + v * 0.7), 'pas')
    # mort : grondement qui s'eteint, la pierre s'effrite, un dernier bol
    x = layer((0, rumble(1, -1, 2.2), 0), (0.8, T('jad_crack', 703248, 0.0, 2.4, 0, 0.01, 0.6), -4), (1.6, bowl(2.0, 0, 271370), -6))
    write(m, 'mort', x, 'mort')
    # ambiance (2) : vent des cimes et cloche de temple lointaine ; carillons dans le vent
    write(m, 'ambiance1', layer((0, ghost_wind(5.0, 0, 6.0), -2), (1.0, lp(T('jad_bell', 131348, 0.0, 4.0, 0, 0.01, 1.0), 4000), -10)), 'ambiance')
    write(m, 'ambiance2', layer((0, ghost_wind(5.0, 0, 14.0), -2), (0.5, chime(3.0, 0, 2.0, 879798), -12)), 'ambiance')


# ------------------------------------------------------------------------------------------------ Alchimere

def alchimere(rng):
    m = 'alchimere'
    boil = lambda d=2.0, st=0.0, t=0.0, sid=379829: T('alc_boil', sid, t, d, st, 0.05, 0.4)          # vraie marmite qui bout
    bub = lambda sid=844241, d=0.8, st=0.0, t=0.0: T('alc_bubble', sid, t, d, st, 0.004, 0.2)         # vraies bulles
    steam = lambda sid=234782, d=1.2, st=0.0, t=0.0: T('alc_steam' if sid in (234782, 398077, 559380) else 'for_steam', sid, t, d, st, 0.01, 0.4)        # vraie vapeur qui fuse
    glass = lambda sid=861044, d=0.8, st=0.0, t=0.0: T('alc_glass', sid, t, d, st, 0.001, 0.3)       # vrai verre qui eclate
    clank = lambda sid=171246, d=0.5, st=0.0: T('alc_metal', sid, 0.0, d, st, 0.001, 0.15)           # vrai metal qui claque
    servo = lambda sid=568479, d=1.0, st=0.0, t=0.0: T('alc_servo', sid, t, d, st, 0.01, 0.2)        # vrai moteur / verin
    goo = lambda d=0.8, st=0.0: T('alc_goo', 433840, 0.0, d, st, 0.003, 0.2)                          # vraie matiere gluante
    splash = lambda sid=442773, d=1.6, st=0.0, t=0.0: T('gal_splash', sid, t, d, st, 0.002, 0.5)     # vraie eclaboussure
    # eveil : la cuve se met a bouillir, les pattes se deplient (verins, metal), l'homoncule gargouille
    x = layer((0, swell(boil(3.0, 0, 11.0, 456382), 1.2), -4), (1.9, clank(171246, 0.5, -2), -6), (2.2, T('alc_gurgle', 726516, 0.0, 1.0, -1, 0.01, 0.3), -2))
    write(m, 'eveil', x, 'charge')
    write(m, 'cri1', layer((0, T('gal_zombie', 754438, 0.0, 1.0, -1, 0.005, 0.25), 0), (0.05, goo(0.6, 0), -8)), 'voix')
    write(m, 'cri2', layer((0, T('gal_zombie', 594010, 0.0, 1.2, -1, 0.005, 0.3), 0), (0.0, bub(363150, 0.6), -8)), 'voix')
    write(m, 'rugissement1', layer((0, space(T('gal_monster_growl', 222523, 0.5, 2.2, 0, 0.02, 0.6), 'cave', -7), 0), (0.2, bub(533147, 1.2), -10)), 'voix')
    write(m, 'rugissement2', layer((0, space(T('myc_groan', 643766, 0.5, 2.4, 0, 0.02, 0.6), 'cave', -7), 0), (0.3, steam(398077, 1.4), -10)), 'voix')
    write(m, 'rire', space(T('alc_cackle', 223851, 0.0, 2.6, -2, 0.01, 0.5), 'cave', -8), 'voix')
    # pince : le verin siffle, la pince claque sur le sol, eclaboussure
    write(m, 'pince', layer((0, servo(612274, 0.5, 0), -4), (0.15, T('for_clang', 614062, 0.0, 1.2, -1, 0.001, 0.4), 0), (0.17, splash(469608, 0.8), -6)), 'attaque')
    # jet : l'acide gicle et siffle
    write(m, 'jet', layer((0, steam(234782, 1.3), 0), (0.05, splash(469608, 1.2, 1), -4)), 'attaque')
    write(m, 'fioles', layer((0, T('jad_whoosh', 459941, 0.0, 0.8, 0, 0.005, 0.3), -2), (0.0, T('alc_metal', 734264, 0.0, 0.4, 2, 0.001, 0.1), -4)), 'attaque')
    for v, sid in enumerate((861044, 565182, 273647)):
        write(m, f'fiole{v + 1}', layer((0, glass(sid, 0.9, (0, 1, -1)[v], 0.25 if sid == 565182 else 0.0), 0), (0.05, steam(234782, 0.8, v), -8)), 'impact')
    for v, sid in enumerate((442773, 469608, 676380)):
        write(m, f'geyser{v + 1}', layer((0, splash(sid, 1.4, (0, -1, 1)[v]), 0), (0.0, steam(398077, 1.2, 0, 0.5), -6)), 'impact')
    write(m, 'reaction', layer((0, boil(2.2, 0, 0.5, 379829), 0), (0.6, T('alc_gurgle', 720820, 0.0, 1.4, 0, 0.02, 0.3), -4)), 'charge')
    for v, (g, sid) in enumerate((('myc_wet_pop', 683100), ('alc_bubble', 844241), ('alc_bubble', 539823))):
        write(m, f'bulle{v + 1}', T(g, sid, 0.0, 0.8, (0, 1, -1)[v], 0.002, 0.2), 'impact')
    write(m, 'deluge', layer((0, splash(560886, 2.4), 0), (0.0, T('for_drop', 859154, 0.0, 1.6, -1, 0.001, 0.5), -6)), 'attaque')
    write(m, 'bouillon', boil(3.0, 0, 11.0, 456382), 'charge')
    write(m, 'enduit', layer((0, T('alc_pour', 700154, 0.0, 0.9, 0, 0.01, 0.2), 0), (0.2, steam(234782, 0.7, 2), -8)), 'impact')
    for v, sid in enumerate((398077, 365071, 569451)):
        write(m, f'neutralise{v + 1}', layer((0, steam(sid, 1.8, (0, 1, -1)[v], 0.2), 0), (0.0, bub(844241, 0.6), -8)), 'impact')
    write(m, 'explosion', layer((0, T('alc_explosion', 328833, 0.0, 1.1, 0, 0.001, 0.4), 0), (0.0, glass(273647, 1.2), -6)), 'impact')
    write(m, 'cuve_brisee', layer((0, T('alc_crack', 422623, 0.0, 2.4, 0, 0.001, 0.5), 0), (0.2, glass(273647, 1.6), -4), (0.4, steam(365071, 2.0), -8)), 'impact')
    for v, sid in enumerate((171246, 362506, 429235, 241156)):
        write(m, f'pas{v + 1}', clank(sid, 0.4, (0, -1, 1, -2)[v]), 'pas')
    x = layer((0, T('myc_groan', 345734, 0.0, 2.0, -1, 0.02, 0.8), 0), (0.9, glass(273647, 1.6), -6), (1.4, boil(2.4, 0, 11.2, 456382), -8))
    write(m, 'mort', x, 'mort')
    write(m, 'ambiance1', T('alc_lab', 256788, 1.0, 6.0, 0, 0.5, 1.0), 'ambiance')
    write(m, 'ambiance2', layer((0, boil(3.2, 0, 11.0, 456382), 0), (1.0, boil(3.0, 0, 0.25, 415928), -6)), 'ambiance')


def thalassar(rng):
    m = 'thalassar'
    sea_ = lambda d=2.0, st=0.0, t=2.0: T('gal_ocean', 619424, t, d, st, 0.1, 0.6)                     # vraie vague qui deferle
    spl = lambda sid=442773, d=1.4, st=0.0, t=0.0: T('tha_splash', sid, t, d, st, 0.002, 0.4)       # vraies grosses eclaboussures
    bub = lambda d=1.2, st=0.0, t=0.5: T('gal_bubbles', 539823, t, d, st, 0.02, 0.4)                  # vraies bulles
    pop = lambda sid=683587, d=0.5, st=0.0: T('tha_bubble', sid, 0.0, d, st, 0.002, 0.15)            # vraie bulle qui creve
    hiss = lambda sid=553374, d=1.4, st=0.0, t=0.0: T('tha_hiss', sid, t, d, st, 0.01, 0.3)          # vrai serpent qui siffle
    scream = lambda d=2.4, st=0.0, t=0.0: T('tha_roar', 478180, t, d, st, 0.01, 0.6)                  # vrai cri de « monstre marin »
    growl = lambda sid=344903, d=1.6, st=-1.0: loudest('gal_monster_growl', sid, d, st, 0.02, 0.35)  # vrai grognement grave
    dragon = lambda sid=442964, d=2.0, st=0.0, t=0.0: T('jad_dragon', sid, t, d, st, 0.01, 0.6)       # vrai rugissement
    slap = lambda sid=495117, d=0.5, st=0.0: T('tha_slap', sid, 0.0, d, st, 0.002, 0.15)             # vraie claque d'eau
    rock = lambda sid=332058, d=0.9, st=0.0: T('tha_rock', sid, 0.0, d, st, 0.002, 0.3)              # vraie collision de pierre
    deep = lambda d=4.0, st=0.0, t=3.0: T('gal_underwater', 705058, t, d, st, 0.3, 0.8)               # vraie mer, sous l'eau
    # eveil : la mer bouillonne et tourne, le leviathan creve la surface en ruisselant, siffle puis hurle
    x = layer((0, sea_(3.0, -1, 5.0), 0), (0.2, bub(1.6, -1), -8), (1.6, spl(442773, 1.6, -2), 0), (2.2, hiss(553374, 1.4, -1), -4))
    write(m, 'eveil', x, 'charge')
    write(m, 'cri1', layer((0, hiss(540162, 1.0, 0, 0.5), 0), (0.05, slap(495117, 0.4, -1), -10)), 'voix')
    write(m, 'cri2', layer((0, hiss(553374, 1.1, -1, 1.8), 0), (0.0, pop(411462, 0.5, -2), -10)), 'voix')
    write(m, 'rugissement1', layer((0, space(scream(2.6, -1), 'cave', -8), 0), (0.1, lp(bub(1.4, -2, 1.0), 2500), -12)), 'voix')
    write(m, 'rugissement2', layer((0, space(dragon(442964, 2.2, -1), 'cave', -8), 0), (0.2, lp(sea_(1.6, -1, 9.0), 1800), -10)), 'voix')
    write(m, 'chant', layer((0, space(growl(722984, 2.6, -1), 'cave', -6), 0), (0.0, lp(deep(3.0, 0, 6.0), 1500), -6)), 'charge')
    # morsure : souffle, les machoires claquent, gerbe d'eau
    write(m, 'morsure', layer((0, T('jad_whoosh', 459941, 0.0, 0.5, -2, 0.003, 0.2), -4), (0.18, T('tha_bite', 841350, 0.0, 0.5, -2, 0.001, 0.15), 0),
                              (0.2, spl(469608, 1.0, 0), -4)), 'attaque')
    write(m, 'trombe', layer((0, T('tha_slap', 679390, 0.3, 2.0, 0, 0.03, 0.5), 0), (0.0, sea_(2.0, 0, 9.0), -4)), 'attaque')
    write(m, 'tourbillon', layer((0, T('tha_slap', 679390, 0.5, 1.8, -2, 0.05, 0.5), 0), (0.0, lp(bub(1.6, -2, 0.2), 2500), -6)), 'charge')
    for v, (sid, st) in enumerate(((442773, -1), (676380, 0), (469608, -2))):
        write(m, f'queue{v + 1}', layer((0, spl(sid, 1.3, st), 0), (0.02, rock(332058, 0.8, -2), -6)), 'impact')
    for v, (sid, st) in enumerate(((385938, 0), (452622, -1), (489924, 1))):
        write(m, f'corail{v + 1}', layer((0, T('geo_rock_impact', sid, 0.0, 1.0, st, 0.002, 0.3), 0), (0.0, slap(495117, 0.4, st), -8)), 'impact')
    write(m, 'raz', layer((0, swell(sea_(2.6, -1, 8.0), 0.5), 0), (0.0, spl(560886, 2.2, -1), -2)), 'attaque')
    write(m, 'plongee', layer((0, spl(676380, 1.6, -2), 0), (0.3, bub(2.0, -2, 0.5), -4), (0.4, lp(deep(2.0, 0, 3.0), 1500), -8)), 'charge')
    write(m, 'bulle', layer((0, T('tha_gulp', 403935, 0.0, 0.8, -1, 0.005, 0.2), 0), (0.1, bub(0.8, 0, 1.0), -6)), 'attaque')
    for v, (sid, st) in enumerate(((683587, 0), (762781, -1), (411462, 1))):
        write(m, f'renvoi{v + 1}', layer((0, slap(429722, 0.2, st), 0), (0.0, pop(sid, 0.5, st), -2), (0.02, T('jad_whoosh', 459941, 0.0, 0.5, 2, 0.003, 0.2), -8)), 'impact')
    write(m, 'eclate', layer((0, pop(683587, 0.6, -2), 0), (0.0, spl(469608, 1.0, 1), -3)), 'impact')
    for v, (sid, st) in enumerate(((442773, 0), (676380, -1), (469608, 1))):
        write(m, f'touche{v + 1}', layer((0, spl(sid, 1.2, st), 0), (0.05, hiss(343928, 0.8, st), -4)), 'impact')
    write(m, 'carapace', layer((0, spl(560886, 2.4, -1), 0), (0.1, space(scream(2.0, 0, 1.0), 'cave', -8), -4)), 'impact')
    for v, sid in enumerate((679390, 495117, 166986, 429723)):
        write(m, f'pas{v + 1}', T('tha_slap', sid, 0.0 if sid != 679390 else 1.0, 0.4, (0, -1, 1, -2)[v], 0.003, 0.15), 'pas')
    x = layer((0, space(dragon(203105, 2.4, -1), 'cave', -8), 0), (1.2, spl(442773, 2.0, -2), -2), (1.8, bub(2.4, -2, 0.5), -6))
    write(m, 'mort', x, 'mort')
    write(m, 'ambiance1', layer((0, deep(6.0, 0, 3.0), 0), (1.5, T('tha_drip', 607071, 1.0, 4.0, 0, 0.1, 0.5), -6)), 'ambiance')
    write(m, 'ambiance2', layer((0, deep(6.0, 0, 12.0), 0), (0.5, lp(bub(2.0, -1, 2.0), 2500), -10)), 'ambiance')


def palimpseste(rng):
    m = 'palimpseste'
    growl = lambda sid=262431, d=1.6, st=0.0, t=0.0: T('pal_growl', sid, t, d, st, 0.01, 0.4)          # vrai grognement de bete
    slam = lambda sid=573198, d=0.8, st=0.0, t=0.0: T('pal_book_slam', sid, t, d, st, 0.001, 0.2)     # vrai livre qui claque
    drop = lambda sid=641760, d=0.6, st=0.0, t=0.0: T('pal_book_drop', sid, t, d, st, 0.001, 0.2)     # vrai livre qui tombe
    flip = lambda sid=397550, d=0.6, st=0.0, t=0.0: T('pal_page_flip', sid, t, d, st, 0.003, 0.2)     # vraie page tournee
    pages = lambda sid=725433, d=1.6, st=0.0, t=0.5: T('pal_pages', sid, t, d, st, 0.02, 0.4)         # vraies pages feuilletees
    rip = lambda sid=629988, d=0.9, st=0.0, t=0.0: T('pal_paper_tear', sid, t, d, st, 0.002, 0.2)     # vrai papier dechire
    slide = lambda sid=730078, d=0.6, st=0.0, t=0.0: T('pal_paper_whoosh', sid, t, d, st, 0.003, 0.2) # vrai papier qui glisse
    whisper = lambda sid=193818, d=2.5, st=0.0, t=2.0: T('pal_whisper', sid, t, d, st, 0.2, 0.6)      # vraies voix qui chuchotent
    wind = lambda sid=738085, d=1.6, st=0.0, t=0.0: T('pal_wind', sid, t, d, st, 0.05, 0.5)           # vraie bourrasque
    candle = lambda sid=242867, d=0.7, st=0.0, t=0.0: T('pal_candle', sid, t, d, st, 0.005, 0.2)      # vraie flamme soufflee
    chain = lambda sid=368995, d=1.0, st=0.0, t=0.0: T('pal_chain', sid, t, d, st, 0.01, 0.3)         # vraies chaines
    ink = lambda sid=55234, d=0.8, st=0.0, t=0.0: T('pal_ink', sid, t, d, st, 0.002, 0.2)             # vrai liquide qui gicle
    lib = lambda d=5.0, st=0.0, t=2.0: T('pal_library', 186451, t, d, st, 0.3, 0.8)                  # vraie salle de bibliotheque
    # eveil : les pages s'arrachent et tournent dans une bourrasque, le grimoire s'ouvre d'un coup et gronde
    x = layer((0, pages(725433, 2.6, -1, 0.3), 0), (0.6, T('gal_wind_howl', 573671, 1.0, 2.0, -1, 0.3, 0.5), -8), (2.5, slam(573198, 0.9, -3), 0), (2.7, space(growl(722985, 1.6, -1, 0.6), 'cave', -8), -2))
    write(m, 'eveil', x, 'charge')
    write(m, 'cri1', layer((0, growl(686721, 1.0, 0, 0.2), 0), (0.0, flip(457767, 0.5, -1), -10)), 'voix')
    write(m, 'cri2', layer((0, growl(171178, 1.1, -1, 0.3), 0), (0.0, T('pal_leather', 501015, 0.2, 0.8, -2, 0.01, 0.2), -10)), 'voix')
    write(m, 'rugissement1', layer((0, space(growl(722985, 2.4, -1, 0.6), 'cave', -8), 0), (0.1, lp(pages(166193, 1.6, -1, 1.0), 2500), -12)), 'voix')
    write(m, 'rugissement2', layer((0, space(T('jad_dragon', 442964, 0.0, 2.2, -2, 0.01, 0.6), 'cave', -8), 0), (0.0, slam(340310, 0.7, -2), -6)), 'voix')
    write(m, 'murmure', layer((0, space(whisper(193818, 3.0, -1, 3.0), 'cave', -6), 0), (0.3, lp(pages(730910, 2.0, -2, 0.5), 2000), -12)), 'charge')
    # claque : souffle, le livre se referme d'un coup, choc sourd
    write(m, 'claque', layer((0, T('jad_whoosh', 459941, 0.0, 0.5, -3, 0.003, 0.2), -4), (0.14, slam(319809, 0.4, -3), 0), (0.16, slam(732669, 0.45, -5), -6)), 'attaque')
    write(m, 'pages', layer((0, slide(730078, 0.8, 0), 0), (0.05, pages(732601, 1.2, 1, 0.3), -3)), 'attaque')
    for v, (sid, st) in enumerate(((484968, 0), (730078, 1), (730078, -1))):
        write(m, f'page{v + 1}', layer((0, slide(sid, 0.45, st), 0), (0.0, T('pal_pages', 676674, 0.0, 0.35, st, 0.003, 0.15) if v != 1 else flip(457767, 0.35, st), -6)), 'impact')
    write(m, 'encre', layer((0, ink(411034, 1.0, -2), 0), (0.25, ink(55234, 0.9, -3), -3)), 'attaque')
    write(m, 'runes', layer((0, T('pal_quill', 856167, 1.5, 1.8, 0, 0.05, 0.4), 0), (0.0, lp(whisper(193812, 1.8, 0, 4.0), 3000), -10)), 'charge')
    for v, (sid, st) in enumerate(((242867, -2), (803296, -1), (656818, -3))):
        write(m, f'rune{v + 1}', layer((0, candle(sid, 0.6, st), 0), (0.0, T('pal_wind', 688085, 0.0, 0.8, st - 1, 0.002, 0.3), -5)), 'impact')
    write(m, 'rayonnages', layer((0, T('pal_books_fall', 394912, 0.2, 2.4, -1, 0.02, 0.5), 0), (0.0, chain(235960, 1.6, -2), -8)), 'attaque')
    for v, (sid, g) in enumerate((('pal_book_drop', 178611), ('pal_books_fall', 185041), ('pal_books_fall', 563457))):
        write(m, f'livre{v + 1}', T(sid, g, 0.0, 0.7, (0, -1, -2)[v], 0.001, 0.2), 'impact')
    write(m, 'tempete', layer((0, wind(688085, 2.0, -1), 0), (0.1, pages(725433, 1.8, 0, 1.5), -3), (0.3, slide(464302, 1.0, -2), -6)), 'attaque')
    write(m, 'enigme', layer((0, space(whisper(193812, 2.6, -1, 1.0), 'cave', -6), 0), (0.2, flip(840192, 1.2, -1), -4), (0.8, candle(826338, 1.2, -1), -8)), 'charge')
    write(m, 'tic', T('pal_tick', 534094, 0.0, 0.3, -2, 0.001, 0.1), 'impact')
    write(m, 'juste', layer((0, chain(368995, 0.9, 1, 0.3), 0), (0.05, flip(397552, 0.8, 0), -2)), 'impact')
    write(m, 'faux', layer((0, ink(55234, 0.8, -2), 0), (0.1, growl(171178, 1.0, -1, 0.3), -4)), 'impact')
    write(m, 'brise', layer((0, rip(272028, 1.4, -1), 0), (0.1, rip(342541, 0.8, -2), -3)), 'impact')
    for v, (sid, t0) in enumerate(((676674, 0.0), (725433, 3.0), (725433, 2.2), (676674, 0.1))):
        write(m, f'pas{v + 1}', T('pal_pages', sid, t0, 0.4, (0, 1, 1, -2)[v], 0.003, 0.15), 'pas')
    x = layer((0, space(growl(868444, 2.2, -2, 0.0), 'cave', -8), 0), (1.0, T('pal_books_fall', 367064, 0.0, 2.2, -2, 0.01, 0.5), -2), (1.6, pages(166193, 2.0, -2, 1.0), -6))
    write(m, 'mort', x, 'mort')
    write(m, 'ambiance1', layer((0, lib(6.0, 0, 2.0), 0), (1.5, lp(whisper(143902, 3.0, -1, 5.0), 2500), -12)), 'ambiance')
    write(m, 'ambiance2', layer((0, lib(6.0, 0, 4.0), 0), (2.0, pages(725433, 2.0, -2, 3.0), -12)), 'ambiance')


def invictus(rng):
    m = 'invictus'
    L = lambda g, sid, d, st=0.0, a=0.01, r=0.2: loudest(g, sid, d, st, a, r)                         # passage le plus fort d'une prise
    crowd = lambda sid=830415, d=2.5, st=0.0, t=1.0: T('inv_cheer', sid, t, d, st, 0.15, 0.6)        # vraie foule qui acclame
    boo = lambda sid=778104, d=2.2, st=0.0, t=0.0: T('inv_boo', sid, t, d, st, 0.08, 0.5)            # vraie foule qui hue
    horn = lambda sid=539956, d=2.6, st=0.0, t=0.0: T('inv_horn', sid, t, d, st, 0.05, 0.6)          # vrai cor de guerre
    slash = lambda sid=441666, d=0.6, st=0.0, t=0.0: T('inv_slash', sid, t, d, st, 0.002, 0.2)       # vraie lame qui tranche
    sheath = lambda sid=107589, d=0.9, st=0.0, t=0.0: T('inv_unsheath', sid, t, d, st, 0.003, 0.2)   # vraie lame degainee
    thud = lambda sid=325274, d=0.6, st=0.0, t=0.0: T('inv_thud', sid, t, d, st, 0.001, 0.2)         # vrai choc sur bois (scutum)
    clang = lambda sid=614062, d=0.8, st=0.0, t=0.0: T('for_clang', sid, t, d, st, 0.001, 0.3)       # vrai choc de metal
    arrow = lambda sid=205938, d=0.5, st=0.0, t=0.0: T('inv_arrow', sid, t, d, st, 0.001, 0.15)      # vraie fleche qui se fiche
    sand = lambda sid=326304, d=1.4, st=0.0, t=0.3: T('inv_sand', sid, t, d, st, 0.02, 0.4)          # vrai sable qui tombe
    gate = lambda sid=623063, d=2.0, st=0.0, t=0.0: T('inv_gate', sid, t, d, st, 0.02, 0.4)          # vraie grille de fer
    lion = lambda sid=567803, d=1.8, st=0.0: L('geo_lion_roar', sid, d, st, 0.02, 0.3)               # vrai lion
    crack = lambda sid=866169, d=0.7, st=0.0, t=0.0: T('jad_crack', sid, t, d, st, 0.001, 0.2)       # vraie pierre qui se fend
    debris = lambda sid=703248, d=2.0, st=0.0, t=0.0: T('jad_crack', sid, t, d, st, 0.002, 0.5)      # vrais gravats
    rock = lambda sid=385938, d=0.7, st=0.0, t=0.0: T('geo_rock_impact', sid, t, d, st, 0.001, 0.2)  # vrai choc de roche
    grind = lambda d=3.0, st=0.0, t=1.0: T('geo_stone_grind', 578491, t, d, st, 0.1, 0.6)            # vraie porte de pierre qui frotte
    cry = lambda sid=243382, d=1.2, st=0.0, t=0.0: T('inv_scream', sid, t, d, st, 0.02, 0.4)         # vraie voix d'homme
    whoosh = lambda sid=876166, d=0.4, st=0.0, t=0.0: T('gal_sword_whoosh', sid, t, d, st, 0.003, 0.15)
    E = lambda x: space(x, 'exterieur', -10)
    # eveil : la pierre frotte (il se releve), le cor sonne, la foule fantome rugit, choc du scutum
    x = layer((0, E(grind(3.2, -2, 1.0)), -2), (0.4, crack(866169, 0.6, -3), -6), 
              (2.9, E(thud(325274, 0.7, -4)), 0), (2.9, rock(385938, 0.6, -3), -4), (3.0, E(crowd(830415, 2.6, 0, 1.0)), -4))
    write(m, 'eveil', x, 'charge')
    write(m, 'cri1', layer((0, E(cry(720132, 1.2, -3, 0.5)), 0), (0.0, crack(539973, 0.5, -3), -10)), 'voix')
    write(m, 'cri2', layer((0, E(cry(219654, 1.1, -3)), 0), (0.05, rock(385938, 0.5, -3), -10)), 'voix')
    write(m, 'rugissement1', layer((0, E(T('inv_warcry', 620472, 0.0, 1.8, -2, 0.02, 0.5)), 0), (0.3, E(crowd(852097, 2.0, 0, 2.0)), -8)), 'voix')
    write(m, 'rugissement2', layer((0, E(cry(257691, 1.6, -3)), 0), (0.1, rock(385938, 0.6, -3), -8), (0.4, E(crowd(830415, 1.8, 0, 3.0)), -8)), 'voix')
    write(m, 'foule1', E(crowd(830415, 3.0, 0, 1.0)), 'charge')
    write(m, 'foule2', E(T('inv_arena', 397434, 3.0, 3.0, 0, 0.2, 0.7)), 'charge')
    write(m, 'huee', layer((0, E(boo(778104, 2.4, 0)), 0), (0.3, E(boo(130328, 2.0, 0, 0.5)), -5)), 'charge')
    # taille : souffle de la lame, tranchant, sable souleve
    write(m, 'taille', layer((0, whoosh(876166, 0.4, -2), -2), (0.08, slash(441666, 0.6, -2), 0), (0.2, sand(467301, 0.7, 0, 0.5), -10)), 'attaque')
    write(m, 'bouclier', layer((0, thud(325274, 0.6, -3), 0), (0.0, thud(336485, 0.6, -2), -4), (0.1, sand(326304, 1.0, 0, 0.2), -10)), 'attaque')
    for v, (sid, st) in enumerate(((205938, 0), (534956, -1), (534956, 1))):
        write(m, f'pilum{v + 1}', layer((0, arrow(sid, 0.5, st), 0), (0.02, sand(611353, 0.5, st), -8)), 'impact')
    write(m, 'appel', layer((0, E(horn(720204, 2.0, 0, 0.5)), 0), (0.2, sheath(107589, 0.8, -1), -6)), 'charge')
    write(m, 'sable', layer((0, whoosh(367182, 0.5, -3), -3), (0.05, sand(467301, 1.6, 0, 0.4), 0), (0.1, sand(326304, 1.2, 1, 0.6), -4)), 'attaque')
    write(m, 'lions', layer((0, E(gate(623063, 2.0, -1)), 0), (0.9, E(lion(567803, 1.8, -1)), -2)), 'attaque')
    write(m, 'lion1', E(lion(567803, 1.8, 0)), 'impact')
    write(m, 'lion2', E(L('inv_lion', 420466, 1.6, -1, 0.02, 0.3)), 'impact')
    write(m, 'saut', layer((0, rock(385938, 0.7, -3), 0), (0.0, E(debris(703248, 2.0, -2)), -3), (0.05, sand(326304, 1.2, -1, 0.2), -6)), 'impact')
    write(m, 'cor', E(horn(720202, 3.0, 0, 0.4)), 'charge')
    write(m, 'epreuve', layer((0, sheath(107589, 0.9, 0), 0), (0.2, E(T('inv_arena', 494362, 1.0, 1.6, 0, 0.2, 0.5)), -6)), 'charge')
    write(m, 'pouce', layer((0, E(boo(778104, 2.6, 0)), 0), (0.2, E(boo(130328, 2.4, 0, 0.3)), -3)), 'charge')
    for v, (sid, st) in enumerate(((866169, -2), (539973, -3), (385938, -2))):
        write(m, f'touche{v + 1}', layer((0, crack(sid, 0.5, st) if v < 2 else rock(sid, 0.5, st), 0), (0.0, clang(812592, 0.4, st - 2), -10)), 'impact')
    for v, (sid, t0) in enumerate(((580286, 0.5), (580286, 2.1), (580286, 4.0), (682131, 0.6))):
        write(m, f'pas{v + 1}', layer((0, T('inv_gravel_steps', sid, t0, 0.42, -3, 0.003, 0.15), 0), (0.0, rock(843547, 0.3, -4), -12)), 'pas')
    x = layer((0, E(cry(243382, 1.4, -4)), -2), (0.4, crack(866169, 0.7, -3), 0), (0.9, T('gal_metal_clang', 703247, 0.0, 2.6, -2, 0.002, 0.5), 0), (1.6, E(crowd(852097, 3.0, 0, 1.5)), -6))
    write(m, 'mort', x, 'mort')
    write(m, 'ambiance1', lp(E(T('inv_arena', 274516, 1.0, 6.0, 0, 0.5, 1.0)), 3500), 'ambiance')
    write(m, 'ambiance2', lp(E(T('inv_arena', 494362, 2.0, 6.0, 0, 0.5, 1.0)), 3000), 'ambiance')


def cadran(rng):
    m = 'cadran'
    tick = lambda sid=511967, d=2.0, st=0.0, t=0.0: T('cad_tick', sid, t, d, st, 0.01, 0.3)          # vraie horloge qui bat
    wind = lambda sid=125320, d=1.6, st=0.0, t=0.0: T('cad_winding', sid, t, d, st, 0.01, 0.3)       # vrai remontoir
    gears = lambda sid=414260, d=1.8, st=0.0, t=0.0: T('cad_gears', sid, t, d, st, 0.01, 0.3)        # vieux reveil remonte
    chime = lambda sid=196569, d=3.5, st=0.0, t=0.0: T('cad_chime', sid, t, d, st, 0.003, 0.8)       # vrai carillon d'horloge
    bell = lambda sid=378799, d=3.5, st=0.0, t=0.0: T('cad_bell', sid, t, d, st, 0.002, 1.0)         # vraie cloche
    glas = lambda sid=454855, d=3.5, st=0.0, t=0.0: T('ves_glas', sid, t, d, st, 0.002, 1.2)         # vraie cloche de glas
    ratchet = lambda sid=333610, d=0.8, st=0.0, t=0.0: T('cad_ratchet', sid, t, d, st, 0.002, 0.2)   # vrai cliquet
    spring = lambda sid=434335, d=1.2, st=0.0, t=0.0: T('cad_spring', sid, t, d, st, 0.002, 0.3)     # vrai ressort
    click = lambda sid=778444, d=0.5, st=0.0, t=0.0: T('cad_click', sid, t, d, st, 0.001, 0.15)      # vrai declic de metal
    steam = lambda sid=234782, d=1.2, st=0.0, t=0.0: T('for_steam', sid, t, d, st, 0.01, 0.4)        # vraie vapeur
    rewind = lambda sid=679970, d=1.6, st=0.0, t=0.0: T('cad_rewind', sid, t, d, st, 0.01, 0.3)      # vraie bande rembobinee
    scrape = lambda sid=641048, d=1.2, st=0.0, t=0.0: T('cad_metal_scrape', sid, t, d, st, 0.003, 0.3)
    crank = lambda sid=395042, d=2.0, st=0.0, t=0.0: T('cad_machine', sid, t, d, st, 0.02, 0.4)      # vieille manivelle de fer
    creak = lambda sid=506665, d=1.0, st=0.0, t=0.0: T('cad_creak', sid, t, d, st, 0.01, 0.3)        # vrai bois qui grince
    ice = lambda sid=263918, d=1.4, st=0.0, t=0.0: T('cad_ice', sid, t, d, st, 0.002, 0.4)           # vraie glace qui se fend
    swoosh = lambda sid=421094, d=0.6, st=0.0, t=0.0: T('cad_swoosh', sid, t, d, st, 0.003, 0.2)     # vraie barre de metal qui fend l'air
    clang = lambda sid=614062, d=0.8, st=0.0, t=0.0: T('for_clang', sid, t, d, st, 0.001, 0.3)       # vrai choc de metal
    drop = lambda sid=693581, d=0.9, st=0.0, t=0.0: T('for_drop', sid, t, d, st, 0.001, 0.4)         # vrai objet de fer lourd qui tombe
    debris = lambda sid=703248, d=2.4, st=0.0, t=0.0: T('for_drop', sid, t, d, st, 0.002, 0.5)       # vrais debris qui s'ecrasent
    thud = lambda sid=325274, d=0.5, st=0.0, t=0.0: T('inv_thud', sid, t, d, st, 0.001, 0.2)         # vrai choc sur bois
    E = lambda x: space(x, 'interieur', -10)
    # eveil : l'horloge arretee se remonte (remontoir, cliquet), la vapeur fuse, puis la cloche sonne a la volee
    x = layer((0, E(wind(398275, 1.4, -1)), 0), (0.8, ratchet(333613, 1.2, -2), -4), (1.5, E(gears(414260, 1.6, -2, 1.0)), -5),
              (2.3, steam(234782, 1.0, -2), -5), (3.1, E(bell(378799, 3.0, -2)), -2), (3.1, clang(614062, 0.6, -4), -4))
    write(m, 'eveil', x, 'charge')
    write(m, 'cri1', layer((0, steam(234782, 1.0, -1), 0), (0.0, E(creak(506665, 0.9, -2)), -3), (0.1, scrape(877946, 0.8, -2), -8)), 'voix')
    write(m, 'cri2', layer((0, E(creak(590171, 1.2, -2, 0.5)), 0), (0.05, steam(234782, 1.0, -2), -3)), 'voix')
    write(m, 'rugissement1', layer((0, E(crank(395042, 1.8, -3)), -2), (0.2, steam(234782, 1.4, -3), 0)), 'voix')
    write(m, 'rugissement2', layer((0, E(crank(395042, 1.8, -2, 2.0)), -2), (0.1, steam(569451, 1.4, -2, 0.5), 0), (0.0, clang(614062, 0.6, -5), -8)), 'voix')
    write(m, 'tictac1', E(T('cad_cuckoo', 683346, 0.5, 2.0, 0, 0.01, 0.3)), 'charge')
    write(m, 'tictac2', E(T('cad_cuckoo', 265577, 0.0, 2.0, 0, 0.01, 0.3)), 'charge')
    # aiguille-lame : declic, la barre fend l'air, choc
    write(m, 'aiguille', layer((0, click(778444, 0.3, -1), -4), (0.05, swoosh(421094, 0.6, -2), 0), (0.25, clang(614062, 0.5, -2), -4)), 'attaque')
    write(m, 'pendule', layer((0, E(creak(590171, 0.6, -3)), -4), (0.1, swoosh(421094, 0.8, -4), 0), (0.45, drop(693581, 0.8, -3), -2)), 'attaque')
    write(m, 'engrenages', layer((0, ratchet(375708, 1.4, -2), 0), (0.2, E(gears(414260, 1.4, -1)), -3), (0.4, spring(323372, 0.8, -2), -6)), 'attaque')
    for v, (sid, st) in enumerate(((333611, -3), (193058, -2), (333610, -4))):
        write(m, f'rouage{v + 1}', layer((0, ratchet(sid, 0.6, st), 0), (0.02, thud(325274, 0.3, st), -10)), 'impact')
    write(m, 'carillon', E(chime(196569, 4.0, 0)), 'attaque')
    for v, (sid, st) in enumerate(((454855, 0), (329324, -1), (378799, -2))):
        write(m, f'glas{v + 1}', E(glas(sid, 3.0, st) if sid != 378799 else bell(sid, 3.0, st)), 'attaque')
    write(m, 'arret', layer((0, E(wind(96147, 0.9, 0)), 0), (0.4, ice(263921, 1.4, -1), -4)), 'attaque')
    write(m, 'fige1', layer((0, ice(263918, 1.2, -1), 0), (0.0, click(778444, 0.3, -3), -6)), 'impact')
    write(m, 'fige2', layer((0, ice(263913, 1.2, -2), 0), (0.0, click(872341, 0.3, -2), -6)), 'impact')
    write(m, 'rembobine', layer((0, rewind(372876, 1.6, 0), 0), (0.0, T('cad_machine', 840283, 0.0, 1.2, 0, 0.01, 0.3), -4)), 'attaque')
    write(m, 'cadran', layer((0, E(crank(395042, 2.4, -2)), 0), (0.3, E(T('cad_cuckoo', 683346, 2.0, 2.6, 0, 0.01, 0.3)), -3), (1.6, E(bell(378799, 2.4, -3)), -6)), 'charge')
    write(m, 'clac', layer((0, click(778444, 0.4, -4), 0), (0.0, clang(614062, 0.6, -3), -2), (0.05, ratchet(333610, 0.4, -4), -8)), 'impact')
    x = layer(*[(k * 1.0, E(glas(454855, 2.2, -2)), -k * 0.4) for k in range(5)])
    write(m, 'minuit', layer((0, E(T('cad_chime', 462930, 0.0, 4.0, -1, 0.01, 1.0)), -2), (0.4, x, 0)), 'attaque')
    write(m, 'trotteuse', E(T('cad_cuckoo', 683346, 6.0, 1.4, 1, 0.01, 0.3)), 'charge')
    for v, (sid, st) in enumerate(((614062, -3), (693582, -2), (859154, -3))):
        write(m, f'touche{v + 1}', layer((0, clang(sid, 0.5, st) if v == 0 else drop(sid, 0.5, st), 0), (0.0, spring(323372, 0.4, -2), -10)), 'impact')
    for v, st in enumerate((-3, -4, -2, -5)):
        write(m, f'pas{v + 1}', layer((0, T('cad_creak', 618085, 0.3 + v * 0.35, 0.4, st + 2, 0.005, 0.15), -2), (0.0, thud(336485, 0.35, st), 0)), 'pas')
    x = layer((0, E(crank(395042, 1.4, -4)), -2), (0.4, spring(877944, 1.2, -3), -2), (0.9, E(debris(703248, 2.6, -2)), 0), (1.2, steam(234782, 1.4, -3), -6))
    write(m, 'mort', x, 'mort')
    write(m, 'ambiance1', E(T('cad_cuckoo', 683346, 0.0, 6.0, 0, 0.5, 1.0)), 'ambiance')
    write(m, 'ambiance2', E(T('cad_cuckoo', 683346, 3.4, 6.0, -1, 0.5, 1.0)), 'ambiance')


def cyclone(rng):
    m = 'cyclone'
    clap = lambda sid=436790, d=2.5, st=0.0, t=0.0: T('cyc_thunder', sid, t, d, st, 0.002, 0.8)          # vrai coup de tonnerre
    roll = lambda sid=234736, d=3.0, st=0.0, t=0.0: T('cyc_thunder_roll', sid, t, d, st, 0.05, 1.0)      # vrai tonnerre qui roule
    gust = lambda sid=738085, d=1.6, st=0.0, t=0.0: T('cyc_wind', sid, t, d, st, 0.02, 0.5)              # vraie rafale
    wind = lambda sid=379472, d=3.0, st=0.0, t=0.0: T('cyc_wind', sid, t, d, st, 0.2, 0.8)               # vrai vent qui siffle
    whoosh = lambda sid=817959, d=0.4, st=0.0, t=0.0: T('cyc_whoosh', sid, t, d, st, 0.003, 0.15)        # vrai souffle d'air
    hail = lambda sid=334247, d=2.0, st=0.0, t=0.0: T('cyc_hail', sid, t, d, st, 0.05, 0.6)              # vraie grele
    ice = lambda sid=624163, d=0.7, st=0.0, t=0.0: T('cyc_ice', sid, t, d, st, 0.001, 0.2)               # vraie glace qui se brise
    zap = lambda sid=881279, d=0.8, st=0.0, t=0.0: T('cyc_zap', sid, t, d, st, 0.001, 0.25)             # decharge electrique
    rock = lambda sid=385938, d=0.7, st=0.0, t=0.0: T('geo_rock_impact', sid, t, d, st, 0.001, 0.2)      # vrai choc de roche
    grind = lambda d=2.0, st=0.0, t=1.0: T('geo_stone_grind', 578491, t, d, st, 0.1, 0.6)                # vraie pierre qui frotte
    crack = lambda sid=866169, d=0.7, st=0.0, t=0.0: T('jad_crack', sid, t, d, st, 0.001, 0.2)           # vraie pierre qui se fend
    debris = lambda sid=703248, d=2.4, st=0.0, t=0.0: T('for_drop', sid, t, d, st, 0.002, 0.5)           # vrais gravats
    E = lambda x: space(x, 'exterieur', -10)
    # eveil : le vent se leve, la pierre frotte (la statue se deploie), le tonnerre claque sur le javelot
    x = layer((0, E(wind(379472, 3.4, -1)), -3), (2.0, E(gust(688085, 1.6, -1)), -4), (3.0, E(clap(436794, 3.6, 0)), 0))
    write(m, 'eveil', x, 'charge')
    write(m, 'cri1', E(roll(234736, 2.2, 0, 7.0)), 'voix')
    write(m, 'cri2', layer((0, E(roll(234736, 1.8, 1, 4.0)), 0), (0.0, E(gust(381853, 1.2, -2)), -6)), 'voix')
    write(m, 'rugissement1', layer((0, E(clap(436794, 2.6, -1, 0.0)), 0), (0.2, E(gust(738085, 1.6, -2)), -6)), 'voix')
    write(m, 'rugissement2', layer((0, E(roll(234736, 2.4, -2, 6.0)), 0), (0.0, crack(866169, 0.6, -4), -6)), 'voix')
    write(m, 'foudre', layer((0, whoosh(719636, 0.5, -2), -4), (0.12, E(clap(436790, 1.8, 1)), 0), (0.12, zap(881279, 0.6, 0), -4), (0.14, rock(385938, 0.5, -3), -6)), 'attaque')
    write(m, 'rafale', layer((0, E(gust(688085, 1.8, -1)), 0), (0.05, E(gust(738085, 1.6, -2)), -4)), 'attaque')
    write(m, 'eclairs', layer((0, E(clap(436790, 2.6, 0, 0.0)), 0), (0.4, E(roll(234736, 2.0, 0, 2.0)), -6)), 'attaque')
    for v, (sid, st, t0) in enumerate(((436790, 0, 0.0), (436794, -1, 0.0), (436790, 1, 0.3))):
        write(m, f'eclair{v + 1}', layer((0, E(clap(sid, 2.2, st, t0)), 0), (0.0, zap(881279, 0.5, st), -5)), 'impact')
    write(m, 'tornades', layer((0, E(wind(379472, 2.6, -2, 0.5)), 0), (0.0, E(gust(688085, 1.6, -3)), -3), (0.3, E(roll(234736, 2.0, -2, 3.0)), -8)), 'attaque')
    write(m, 'tornade1', E(wind(379472, 1.6, -1, 1.5)), 'impact')
    write(m, 'tornade2', E(wind(379472, 1.6, 0, 2.5)), 'impact')
    write(m, 'grele', layer((0, E(hail(334247, 2.6, 0, 1.0)), 0), (0.0, ice(624163, 0.6, -1), -4), (0.2, ice(554046, 0.6, 0), -6)), 'attaque')
    write(m, 'tonnerre', layer((0, E(clap(436794, 3.0, -2)), 0), (0.0, rock(385938, 0.7, -4), -2), (0.05, E(debris(703248, 2.0, -2)), -6)), 'attaque')
    write(m, 'oeil', layer((0, E(wind(379472, 3.0, -2, 0.0)), 0), (0.5, E(roll(234736, 3.0, -1, 0.0)), -3)), 'charge')
    write(m, 'courant', E(wind(379472, 2.2, 1, 1.0)), 'charge')
    write(m, 'souffle', layer((0, E(gust(688085, 1.6, 0)), 0), (0.0, whoosh(817958, 0.4, -2), -4)), 'attaque')
    write(m, 'coup_oeil1', layer((0, zap(881279, 0.6, 0), 0), (0.0, crack(539973, 0.5, -1), -3)), 'impact')
    write(m, 'coup_oeil2', layer((0, zap(853286, 0.6, 1), 0), (0.0, crack(866169, 0.5, -2), -3)), 'impact')
    write(m, 'chute', layer((0, E(gust(738085, 1.0, -3)), -2), (0.4, rock(385938, 0.8, -5), 0), (0.4, E(debris(703248, 2.6, -2)), -2), (0.45, E(clap(436790, 2.4, -2)), -3)), 'impact')
    write(m, 'orage', layer((0, E(clap(436794, 3.5, -1)), 0), (0.6, E(roll(234736, 3.5, -1, 1.0)), -3), (1.0, E(hail(334247, 2.5, 0, 4.0)), -8)), 'attaque')
    for v, (sid, st) in enumerate(((866169, -2), (539973, -3), (385938, -2))):
        write(m, f'touche{v + 1}', layer((0, crack(sid, 0.5, st) if v < 2 else rock(sid, 0.5, st), 0), (0.0, zap(881279, 0.3, st + 2), -10)), 'impact')
    for v, (t0, st) in enumerate(((0.2, -1), (0.9, -2), (1.5, -1), (2.4, -3))):
        write(m, f'pas{v + 1}', E(T('cyc_wind', 738085, t0 + 0.4, 0.8, st, 0.12, 0.35)), 'pas')
    x = layer((0, E(roll(234736, 2.6, -2, 0.0)), 0), (0.6, crack(866169, 0.7, -3), 0), (1.0, E(debris(703248, 2.6, -2)), 0), (1.4, E(wind(379472, 3.0, -2, 3.0)), -6))
    write(m, 'mort', x, 'mort')
    write(m, 'ambiance1', E(wind(379472, 6.0, -2, 0.0)), 'ambiance')
    write(m, 'ambiance2', layer((0, E(wind(379472, 6.0, -1, 2.0)), 0), (1.5, E(roll(234736, 3.5, -1, 5.0)), -8)), 'ambiance')


def silence(rng):
    m = 'silence'
    beat = lambda sid=276578, d=1.2, st=0.0, t=0.0: T('sil_heartbeat', sid, t, d, st, 0.002, 0.3)        # vrai battement de coeur
    shh = lambda sid=151224, d=0.6, st=0.0, t=0.0: T('sil_shush', sid, t, d, st, 0.01, 0.2)            # vrai « chut »
    wsp = lambda sid=446580, d=1.6, st=0.0, t=0.0: T('sil_whisper', sid, t, d, st, 0.05, 0.5)          # vrais chuchotements
    breath = lambda sid=717167, d=2.0, st=0.0, t=0.0: T('sil_breath', sid, t, d, st, 0.05, 0.5)        # vrai souffle
    bell = lambda d=2.4, st=0.0, t=0.3: T('sil_bell', 235662, t, d, st, 0.002, 1.0)                    # vraie cloche etouffee
    hit = lambda sid=513694, d=0.8, st=0.0, t=0.0: T('sil_stone_hit', sid, t, d, st, 0.001, 0.25)      # vrai choc de pierre
    crumble = lambda sid=391919, d=1.6, st=0.0, t=0.0: T('sil_crumble', sid, t, d, st, 0.01, 0.5)      # vraie pierre qui s'effrite
    rumble = lambda sid=17451, d=3.0, st=0.0, t=0.5: T('sil_rumble', sid, t, d, st, 0.2, 0.8)          # vraie terre qui gronde
    glass = lambda sid=544402, d=1.6, st=0.0, t=0.0: T('sil_glass', sid, t, d, st, 0.01, 0.6)          # vrai verre qui resonne
    drip = lambda sid=348022, d=0.25, st=0.0: T('sil_drip', sid, 0.0, d, st, 0.001, 0.1)               # vraie goutte
    slide = lambda sid=743262, d=0.4, st=0.0, t=0.0: T('sil_stone', sid, t, d, st, 0.005, 0.15)        # vraie pierre qui glisse
    grind = lambda d=2.0, st=0.0, t=1.0: T('geo_stone_grind', 578491, t, d, st, 0.1, 0.6)              # vraie pierre qui frotte
    crack = lambda sid=866169, d=0.6, st=0.0, t=0.0: T('jad_crack', sid, t, d, st, 0.001, 0.2)         # vraie pierre qui se fend
    C = lambda x: space(x, 'cave', -11)
    # eveil : un long souffle sous le linceul, la pierre frotte (il se deploie), puis le « chut » a 3,4 s
    x = layer((0, C(breath(389613, 0.9, -1)), -4), (0.9, C(slide(669449, 1.8, -2, 0.0)), -3), (3.3, C(shh(151224, 0.7, -1)), 0))
    write(m, 'eveil', x, 'charge')
    write(m, 'cri1', layer((0, C(wsp(446580, 1.4, -1, 0.6)), 0), (0.0, C(breath(676298, 1.2, -1)), -6)), 'voix')
    write(m, 'cri2', layer((0, C(wsp(620041, 1.4, -1, 0.4)), 0), (0.1, C(breath(389613, 0.8, 0)), -5)), 'voix')
    write(m, 'rugissement1', layer((0, C(wsp(446580, 2.0, -2, 0.2)), 0), (0.0, C(rumble(17451, 2.0, -1, 1.2)), -4)), 'voix')
    write(m, 'rugissement2', layer((0, C(breath(682949, 2.0, -2)), 0), (0.2, C(wsp(369913, 1.2, -2)), -3), (0.0, C(rumble(17451, 2.2, 0, 2.5)), -6)), 'voix')
    write(m, 'frappe', layer((0, slide(743262, 0.3, -2), -6), (0.18, C(hit(513694, 0.9, -2)), 0), (0.2, C(crumble(391919, 1.4, -1)), -6)), 'attaque')
    write(m, 'cri_muet', layer((0, C(shh(701175, 0.9, -2)), 0), (0.15, C(rumble(17451, 2.6, 0, 1.0)), -3), (0.0, C(breath(682949, 1.6, -2, 0.2)), -6)), 'attaque')
    write(m, 'echos', layer((0, C(wsp(446580, 2.0, 0, 1.0)), 0), (0.3, C(drip(348022)), -6), (0.9, C(drip(349873, 0.2, -2)), -8)), 'attaque')
    for v, (sid, st, t0) in enumerate(((620041, 0, 0.5), (369913, 1, 0.1), (120675, -1, 0.1))):
        write(m, f'echo{v + 1}', layer((0, C(wsp(sid, 0.9, st, t0)), 0), (0.05, C(drip(348022 if v % 2 else 349873, 0.2, st)), -8)), 'impact')
    x = layer((0.4, C(beat(493132, 1.6, -1, 2.0)), 0), (0.3, C(rumble(17451, 1.8, 0, 1.5)), -6))
    write(m, 'battement', x, 'attaque')
    write(m, 'mains', layer((0, C(grind(1.6, 0, 0.5)), -3), (0.9, C(hit(711657, 1.2, -1)), 0), (1.0, C(crumble(262118, 1.4, 0)), -5)), 'attaque')
    write(m, 'main1', layer((0, C(hit(513694, 0.9, -1)), 0), (0.02, C(crumble(391919, 1.2, 0, 0.3)), -6)), 'impact')
    write(m, 'main2', layer((0, C(hit(711657, 1.0, -2)), 0), (0.02, C(crumble(829103, 1.2, 0, 0.2)), -6)), 'impact')
    write(m, 'chape', layer((0, C(bell(2.6, -2)), 0), (0.0, C(hit(569510, 0.8, -2)), -4)), 'attaque')
    write(m, 'cocon', layer((0, C(T('sil_cave', 537792, 0.0, 3.5, 0, 0.5, 1.0)), 0), (0.6, C(beat(688735, 1.4, -1, 3.0)), -4)), 'charge')
    write(m, 'pulsation', layer((0, C(beat(276578, 1.2, -1)), 0), (0.0, C(rumble(17451, 1.2, 0, 2.0)), -10)), 'impact')
    write(m, 'mur1', layer((0, C(glass(544402, 1.0, -1, 0.5)), 0), (0.0, slide(669449, 0.5, -2, 0.3), -5)), 'impact')
    write(m, 'mur2', layer((0, C(glass(544402, 1.2, -3, 0.6)), 0), (0.0, slide(743262, 0.4, -1), -5)), 'impact')
    write(m, 'coup_coeur1', layer((0, C(beat(276578, 0.9, 0)), 0), (0.0, crack(866169, 0.5, -1), -2), (0.02, C(glass(741894, 0.3, -2)), -6)), 'impact')
    write(m, 'coup_coeur2', layer((0, C(beat(493132, 0.9, -1, 1.8)), 0), (0.0, crack(539973, 0.5, -2), -2), (0.02, C(glass(741894, 0.3, -1)), -6)), 'impact')
    write(m, 'chute', layer((0, C(crumble(811070, 2.4, -1)), 0), (0.3, C(hit(476117, 1.2, -2, 1.8)), 0), (0.1, C(rumble(17451, 2.6, 0, 2.6)), -4)), 'impact')
    write(m, 'grand_silence', layer((0, C(shh(701175, 0.9, -2)), -2), (0.3, C(rumble(17451, 3.2, -1, 2.5)), 0), (1.0, C(wsp(446580, 2.0, -2, 0.0)), -6)), 'attaque')
    for v, (sid, st) in enumerate(((866169, -1), (539973, -2), (569510, -1))):
        write(m, f'touche{v + 1}', layer((0, crack(sid, 0.5, st) if v < 2 else hit(sid, 0.5, st), 0), (0.0, C(drip(348022, 0.2, st + 1)), -10)), 'impact')
    for v, (t0, st) in enumerate(((1.0, -1), (2.5, -2), (4.5, -1), (6.0, -2))):
        write(m, f'pas{v + 1}', layer((0, C(T('sil_cloth', 19291, t0 * 0.35, 0.45, st, 0.01, 0.15)), 0), (0.05, slide(743262, 0.3, st - 2), -9)), 'pas')
    x = layer((0, C(beat(688735, 2.2, -1, 2.6)), 0), (0.8, C(crumble(811070, 2.6, -1)), 0), (1.2, C(rumble(17451, 3.2, -1, 2.0)), -3))
    write(m, 'mort', x, 'mort')
    write(m, 'ambiance1', C(T('sil_cave', 392668, 8.0, 6.0, 0, 0.5, 1.0)), 'ambiance')
    write(m, 'ambiance2', layer((0, C(T('sil_cave', 392668, 2.0, 6.0, 0, 0.5, 1.0)), 0), (2.0, C(wsp(446580, 2.0, -2, 1.0)), -12)), 'ambiance')


MOBS = {'geodrax': geodrax, 'morvran': morvran, 'mycorhize': mycorhize, 'ronceraine': ronceraine, 'vesperal': vesperal, 'fornax': fornax, 'ysolde': ysolde, 'jadeon': jadeon, 'alchimere': alchimere, 'thalassar': thalassar, 'palimpseste': palimpseste, 'invictus': invictus, 'cadran': cadran, 'cyclone': cyclone, 'silence': silence}
