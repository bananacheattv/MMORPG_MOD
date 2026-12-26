# -*- coding: utf-8 -*-
"""Famille des glaces, 3e passe « sound designer senior » : cervigel, yetigel, oursigel, hermigel, harfangel, boss borealis.

Ce qui sonnait faux avant : des souffles de synthese, des « scintillements » glisses vers l'aigu, des voix doublees et
ralenties qui devenaient des nappes. Ici chaque son part de vraies prises CC0 (Freesound) : vrai lac gele qui chante et
craque, vraie glace et vrais glacons qui cassent, vraies boules de neige, vrais pas dans la neige par -20 degres, vrai
blizzard, vrais rennes et vrais chevaux qui s'ebrouent, vrais gorilles, vrais ours, vrais rats et ecureuils, vrais chats qui
crachent, vrais hiboux et vraie effraie, vrais elephants. Peu de couches (1 a 3), voix jamais baissees de plus d'un ton.
"""
from engine import layer, lowshelf, lp, hp, swell, write
from fsbank import event, take


def T(g, sid, t, d, st=0.0, a=0.005, r=None):
    return take(g, sid, t, d, st, a, min(0.25, d / 3) if r is None else r)


# ------------------------------------------------------------------------------------------------ briques de glace et neige

def shatter(v, st=0.0, d=0.8):
    """Vraie glace qui eclate (4 prises)."""
    g, sid, t = [('glace4_ice_shatter', 422633, 0.15), ('glace4_ice_shatter', 719973, 0.0), ('glace4_ice_shatter', 668786, 0.0),
                 ('glace4_ice_shatter', 764657, 0.45)][v % 4]
    return T(g, sid, t, d, st, 0.002, 0.3)


def lake(t, d, st=0.0, sid=316603):
    return T('glace4_lake_ice', sid, t, d, st, 0.01, 0.3)            # vrai lac gele qui craque (et « chante »)


def icicles(t, d, st=0.0, sid=114253):
    return T('glace3_icicle', sid, t, d, st, 0.005, 0.3)             # vrais glacons qui cassent


def snowball(v, st=0.0):
    g, sid, t, d = [('glace4_snowball', 167076, 0.35, 0.6), ('glace4_snowball', 560961, 0.0, 0.6), ('glace4_snowball', 378059, 0.0, 0.6)][v % 3]
    return T(g, sid, t, d, st, 0.002, 0.2)                           # vraie neige qui s'ecrase


STEPS = [('glace3_snow_crunch', 842553, 4.95), ('glace3_snow_crunch', 842553, 6.05), ('glace3_snow_crunch', 842553, 6.6),
         ('glace3_snow_steps', 614052, 6.9), ('glace3_snow_crunch', 842553, 5.4), ('glace3_snow_steps', 614052, 9.4)]


def snow_step(i, st=0.0):
    g, sid, t = STEPS[i % len(STEPS)]
    return T(g, sid, t, 0.45, st, 0.005, 0.15)                       # vrai pas dans la neige (marche, neige crissante)


def crunch_step(i, st=0.0):
    return event('glace3_snow_crunch', 586989, i, 0.4, st)           # vraie neige tassee qui crisse


def wind(t, d, st=0.0, sid=263478):
    return T('glace3_blizzard', sid, t, d, st, 0.2, 0.5)             # vrai blizzard


def gust(t, d, st=0.0):
    return T('glace4_wind_howl', 767148, t, d, st, 0.1, 0.4)        # vrai vent qui hurle


def thud(st=-3.0, d=0.6):
    return T('acide2_heavy_impact', 457531, 2.85, d, st, 0.005, 0.25)  # vraie chute tres lourde


def quake(d, st=-3.0):
    return lp(T('acide2_earthquake', 524307, 0.9, d, st, 0.01, 0.6), 900)


def swoop(t, st=0.0, d=0.55):
    return T('acide_swoop', 575836, t, d, st, 0.005, min(0.18, d / 3))


def heavy_whoosh(st=-3.0, d=0.8):
    return T('gob_heavy_whoosh', 877977, 0.3, d, st)


def body_fall(st=0.0):
    return T('acide2_body_fall', 417994, 0.2, 0.6, st, 0.003, 0.25)


def snort(v, st=0.0):
    g, sid, t, d = [('glace5_horse_snort', 475483, 0.0, 1.2), ('glace5_horse_snort', 397236, 0.0, 1.2), ('glace5_horse_snort', 868302, 0.0, 0.7)][v % 3]
    return T(g, sid, t, d, st, 0.005, 0.3)                           # vrai cheval qui s'ebroue (naseaux)


# ------------------------------------------------------------------------------------------------ commun

def commun(rng):
    # eclatement : le corps gele se brise (vraie glace qui eclate, vraie vitre, neige)
    x = layer((0, shatter(0, -2, 1.0), 0), (0.02, T('end3_glass_shatter', 758207, 0.0, 1.2, -3, 0.002, 0.4), -6), (0.03, snowball(0, -2), -8))
    write('glace', 'eclatement', x, 'mort')


# ------------------------------------------------------------------------------------------------ Cervigel

def reindeer(t, d, st=0.0):
    return T('glace4_reindeer', 758377, t, d, st, 0.01, 0.25)        # vrai renne male (grognements de rut)


def cervigel(rng):
    """Cerf des glaces : vrai renne, vraie biche (aboiement d'alarme), vrais sabots, vraie neige, vraie glace."""
    m = 'cervigel'
    # bois (2) : la ramure fend l'air et cogne (vrai bois qui toque) avec un tintement de glacons
    for v in range(2):
        x = layer((0, swoop([0.3, 2.7][v], -2, 0.4), -2), (0.12, T('desert_arrow_hit', 364932, [3.35, 0.75][v], 0.25, -2, 0.001, 0.12), 0),
                  (0.14, icicles(0.5 + v, 0.4), -10))
        write(m, f'bois{v + 1}', x, 'attaque')

    # grattement : le sabot racle la neige deux fois, le cerf s'ebroue
    write(m, 'grattement', layer((0, crunch_step(1, 1), 0), (0.3, crunch_step(4, 1), -2), (0.45, snort(2), -4)), 'detail')

    # charge : bref grognement, galop qui s'emballe
    x = layer((0, reindeer(6.0, 0.5), 0), (0.2, T('glace3_hooves', 571296, 4.8, 1.2, 0, 0.02, 0.3), -2))
    write(m, 'charge', x, 'attaque')

    # choc (2) : percussion lourde, la glace eclate, la neige gicle
    write(m, 'choc1', layer((0, T('acide2_dirt_hit', 504626, 0.0, 0.7, -2, 0.002, 0.3), 0), (0.02, shatter(0, -1, 0.6), -6)), 'impact')
    write(m, 'choc2', layer((0, T('acide2_dirt_hit', 640204, 0.0, 0.5, -3, 0.002, 0.2), 0), (0.02, snowball(1, -1), -3)), 'impact')

    # cabre : cri tire de la gorge, sabots qui frappent l'air
    write(m, 'cabre', layer((0, T('desert3_camel', 385912, 6.2, 0.9), 0), (0.3, T('glace3_hooves', 708542, 0.0, 0.8), -6)), 'voix')

    # pics : la glace craque sous terre puis jaillit (vrai lac qui craque + vraie glace qui eclate)
    write(m, 'pics', layer((0, lake(1.0, 0.5), 0), (0.3, shatter(0, 0, 0.8), 0)), 'impact')

    # brame : long cri rauque (vrai renne en rut)
    write(m, 'brame', reindeer(5.4, 1.6), 'voix')

    # pas (4) : sabots dans la neige qui crisse
    for v in range(4):
        write(m, f'pas{v + 1}', snow_step([2, 0, 3, 1][v], 1), 'pas')

    # cri (2) : brame bref et etrangle
    write(m, 'cri1', T('glace3_deer', 696776, 0.0, 0.6, 1, 0.003, 0.2), 'voix')
    write(m, 'cri2', T('desert3_camel', 385912, 7.8, 0.6), 'voix')

    # mort : long gemissement qui s'eteint, il s'effondre dans la neige
    x = layer((0, T('desert3_camel', 385912, 6.2, 1.5, 0, 0.01, 0.6), 0), (1.0, body_fall(-1), -4), (1.05, snowball(0, -2), -8))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : il s'ebroue, souffle par les naseaux
    write(m, 'ambiance1', T('desert2_monster_breath', 689240, 1.0, 1.4, 0, 0.05, 0.3), 'ambiance')
    write(m, 'ambiance2', reindeer(5.4, 1.2), 'ambiance')


# ------------------------------------------------------------------------------------------------ Yetigel

def gorilla(sid, t, d, st=0.0, g='glace3_gorilla'):
    return T(g, sid, t, d, st, 0.005, 0.25)


def yetigel(rng):
    """Yeti : vrais gorilles et chimpanzes, vraie neige tassee, vraie glace."""
    m = 'yetigel'
    # poings (2) : deux poings qui s'abattent dans la neige tassee (chute lourde, neige qui gicle, glace qui craque)
    fist = lambda st: T('acide2_dirt_hit', 504626, 0.0, 0.7, st, 0.002, 0.3)        # noqa: E731
    write(m, 'poings1', layer((0, fist(-2), 0), (0.02, snowball(0, -1), -4)), 'impact')
    write(m, 'poings2', layer((0, fist(-3), 0), (0.02, snowball(1, -1), -4), (0.05, shatter(3, -2, 0.4), -12)), 'impact')

    # arrache : les mains plongent dans la neige, la glace craque puis cede
    x = layer((0, T('glace4_snow_shovel', 560957, 0.0, 0.8, -1, 0.005, 0.3), 0), (0.25, lake(3.0, 0.6), -2), (0.55, shatter(1, -2, 0.6), -3))
    write(m, 'arrache', x, 'attaque')

    # lancer : han d'effort, la masse fend l'air
    write(m, 'lancer', layer((0, T('gob_chimp', 400084, 1.4, 0.5), 0), (0.2, swoop(0.3, -4, 0.6), -3)), 'attaque')

    # fracas (2) : le bloc se fracasse (vraie glace + vraie vitre qui eclatent, neige)
    for v in range(2):
        x = layer((0, shatter(v, -2, 0.9), 0), (0.02, T('end3_glass_shatter', [758207, 825803][v], 0.0, 1.0, -3, 0.002, 0.4), -6),
                  (0, thud(-4, 0.5), -6))
        write(m, f'fracas{v + 1}', x, 'impact')

    # bond : grognement, appel d'air, neige projetee
    write(m, 'bond', layer((0, gorilla(460031, 0.8, 0.5), 0), (0.2, swoop(0.3, -3, 0.6), -4), (0.1, snowball(1, 0), -10)), 'attaque')

    # onde : le sol gele tremble et la glace craque en anneau
    write(m, 'onde', layer((0, quake(1.2, -2), 0), (0.05, lake(0.5, 1.1), -2)), 'impact')

    # rugissement : vrai ours enorme et cri de grand singe dessus
    write(m, 'rugissement', layer((0, T('glace3_bear', 763026, 2.2, 1.4), 0), (0.1, T('gob_chimp', 678059, 7.4, 1.0), -8)), 'voix')

    # pas (4) : pas lourds qui ecrasent la neige
    for v in range(4):
        write(m, f'pas{v + 1}', lowshelf(snow_step([4, 5, 0, 2][v], -3), 110, 4), 'pas')

    # cri (2) : grognement de douleur
    write(m, 'cri1', T('gob_chimp', 400084, 1.4, 0.6, -1), 'voix')
    write(m, 'cri2', gorilla(205891, 0.0, 0.7, -1), 'voix')

    # mort : long rale qui s'eteint, chute lourde dans la neige
    x = layer((0, gorilla(460031, 0.6, 1.5), 0), (1.0, thud(-4, 0.6), -3), (1.02, snowball(0, -3), -6))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : grommellement, souffle
    write(m, 'ambiance1', gorilla(460031, 2.6, 1.6, 0), 'ambiance')
    write(m, 'ambiance2', T('gob_chimp', 400085, 5.8, 1.6), 'ambiance')


# ------------------------------------------------------------------------------------------------ Oursigel

def bear(sid, t, d, st=0.0, g='glace3_bear'):
    return T(g, sid, t, d, st, 0.005, 0.25)


def oursigel(rng):
    """Ours des glaces : vrais ours, vrai blizzard, vrais glacons."""
    m = 'oursigel'
    # griffes (2) : la patte fend l'air, les griffes labourent la neige gelee
    write(m, 'griffes1', layer((0, swoop(2.7, -3, 0.5), 0), (0.25, T('glace3_snow_crunch', 842553, 6.05, 0.4, -1, 0.005, 0.15), -3)), 'attaque')
    write(m, 'griffes2', layer((0, swoop(0.3, -3, 0.5), 0), (0.25, T('glace3_snow_crunch', 842553, 6.6, 0.4, -1, 0.005, 0.15), -3)), 'attaque')

    # inspire : longue inspiration rauque
    write(m, 'inspire', swell(T('desert2_monster_breath', 689240, 4.25, 0.8, 0, 0.05, 0.15), 0.5), 'detail')

    # souffle : rugissement d'ours porte par le blizzard
    write(m, 'souffle', layer((0, bear(763026, 2.2, 1.3), 0), (0.1, wind(2.0, 1.4), -4)), 'voix')

    # gratte : griffes qui raclent la glace deux fois
    write(m, 'gratte', layer((0, lake(6.0, 0.3), 0), (0.3, lake(8.0, 0.3), -2)), 'detail')

    # rafale : balayage puissant, gerbe de glacons
    write(m, 'rafale', layer((0, heavy_whoosh(-2, 0.7), 0), (0.2, icicles(1.0, 0.9), -3)), 'attaque')

    # eclat (2) : un glacon se brise
    write(m, 'eclat1', T('glace4_ice_shatter', 422633, 0.35, 0.5, 1, 0.002, 0.2), 'impact')
    write(m, 'eclat2', icicles(3.3, 0.5, 1, 368620), 'impact')

    # grognement : menace sourde
    write(m, 'grognement', bear(771873, 1.0, 1.2), 'voix')

    # pas (4) : larges pattes dans la neige
    for v in range(4):
        write(m, f'pas{v + 1}', lowshelf(snow_step(v, -2), 120, 3), 'pas')

    # cri (2) : grognement de douleur
    write(m, 'cri1', bear(763026, 3.0, 0.7), 'voix')
    write(m, 'cri2', bear(342204, 0.4, 0.7), 'voix')

    # mort : long rale grave, chute lourde dans la neige
    x = layer((0, bear(763026, 3.0, 1.6), 0), (1.1, thud(-4, 0.6), -3), (1.12, snowball(0, -3), -6))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : reniflements, souffle
    write(m, 'ambiance1', T('desert2_monster_breath', 689240, 5.25, 1.8, 0, 0.05, 0.4), 'ambiance')
    write(m, 'ambiance2', bear(771873, 2.4, 1.2, 0), 'ambiance')


# ------------------------------------------------------------------------------------------------ Hermigel

def squeak(sid, t, d, st=0.0, g='glace5_rat'):
    return T(g, sid, t, d, st, 0.003, 0.15)


def hermigel(rng):
    """Hermine des neiges : vrais rats et ecureuils (cris de petit mustelide), vrais chats qui crachent, vraie neige."""
    m = 'hermigel'
    # morsure (2) : petit claquement sec de machoires, couinement
    for v in range(2):
        x = layer((0, event('feu4_bite', 717619, 3 - v, 0.2, 3), 0), (0.02, squeak(536753, [0.5, 0.2][v], 0.4, 0), -4))
        write(m, f'morsure{v + 1}', x, 'attaque')

    # plonge : la neige avale l'hermine d'un coup
    write(m, 'plonge', T('glace4_snowball', 238895, 0.4, 0.6, 0, 0.002, 0.2), 'attaque')

    # creuse : grattement etouffe qui file sous la neige
    write(m, 'creuse', lp(T('acide_sand_pour', 437566, 7.6, 1.0, 0, 0.05, 0.3), 3000), 'detail')

    # surgit : explosion de neige, cri aigu
    write(m, 'surgit', layer((0, snowball(1, 1), 0), (0.1, squeak(536753, 0.2, 0.5), -2)), 'impact')

    # vrille : sifflement tournoyant (vraies lames d'air de plus en plus aigues)
    write(m, 'vrille', layer((0, swoop(0.3, 1, 0.4), -2), (0.3, swoop(2.7, 3, 0.4), -1), (0.6, swoop(0.3, 5, 0.4), 0)), 'attaque')

    # entaille (2) : griffes qui tranchent, givre
    for v in range(2):
        ice = icicles(0.5, 0.3, 2) if v == 0 else icicles(3.3, 0.3, 2, 368620)
        x = layer((0, T('gob_knife_slash', 573297, 0.15, 0.3, 3 - v, 0.002, 0.12), 0), (0.05, ice, -10))
        write(m, f'entaille{v + 1}', x, 'attaque')

    # feulement : vrai chat qui crache
    write(m, 'feulement', T('glace5_cat_hiss', 485952, 0.0, 0.7, 0, 0.003, 0.2), 'voix')

    # pas (4) : petites pattes legeres dans la neige
    snow = lambda t: hp(T('glace3_snow_crunch', 842553, t, 0.4, 2, 0.004, 0.12), 250)      # noqa: E731
    paw = lambda t: T('feu4_paws', 208654, t, 0.3, 2, 0.003, 0.1)                        # noqa: E731
    for v, x in enumerate([snow(5.4), paw(2.64), snow(4.95), paw(1.57)]):
        write(m, f'pas{v + 1}', x, 'pas')

    # cri (2) : glapissement (vrais rats)
    write(m, 'cri1', squeak(288941, 0.0, 0.5), 'voix')
    write(m, 'cri2', squeak(841571, 1.0, 0.6), 'voix')

    # mort : long glapissement qui retombe, le givre crepite
    write(m, 'mort', layer((0, squeak(841571, 2.0, 1.3), 0), (0.8, icicles(2.0, 0.6, 2), -10)), 'mort')

    # ambiance (2) : vrai ecureuil qui jacasse, reniflements
    write(m, 'ambiance1', T('glace5_squirrel', 852386, 0.5, 1.6, 0), 'ambiance')
    write(m, 'ambiance2', T('glace5_guinea_pig', 435748, 0.0, 1.4, 0), 'ambiance')


# ------------------------------------------------------------------------------------------------ Harfangel

def hoot(sid, t, d, st=0.0, g='glace3_owl'):
    return T(g, sid, t, d, st, 0.01, 0.3)


def owl_flap(i, st=0.0):
    g, sid, k = [('acide_bird_wings', 572216, 3), ('desert_big_wings', 670509, 18), ('acide_bird_wings', 572216, 6), ('desert_big_wings', 670509, 20)][i % 4]
    return lp(event(g, sid, k, 0.45, st), 3500)                       # grandes ailes feutrees (vol silencieux)


def harfangel(rng):
    """Harfang des neiges : vrais hiboux, vraie effraie, vrai lac gele qui chante, vrai blizzard."""
    m = 'harfangel'
    # battement (4)
    for v in range(4):
        x = lp(T('acide_bird_wings', 445259, 2.45, 0.45, 0, 0.003, 0.12), 3500) if v == 2 else owl_flap(v)
        write(m, f'battement{v + 1}', x, 'detail')

    # hululement (2) : vrais hululements
    write(m, 'hululement1', hoot(558396, 1.0, 1.0), 'voix')
    write(m, 'hululement2', hoot(479588, 4.4, 1.4, 0, 'glace4_great_owl'), 'voix')

    # pique : l'air siffle sur les ailes repliees
    write(m, 'pique', swoop(2.7, 0, 0.7), 'attaque')

    # serres (2) : impact sec, la glace craque sous les griffes
    for v in range(2):
        ice = shatter(3, 1, 0.5) if v == 0 else T('glace4_ice_shatter', 422633, 0.35, 0.5, 1, 0.002, 0.2)
        x = layer((0, T('desert_arrow_hit', 364932, [3.35, 0.75][v], 0.25, 0, 0.001, 0.12), 0), (0.02, ice, -4))
        write(m, f'serres{v + 1}', x, 'attaque')

    # bourrasque : deux ailes qui claquent l'air, rafale chargee de neige
    x = layer((0, lp(T('acide_bird_wings', 445259, 2.45, 0.45, 0, 0.003, 0.12), 3500), 0), (0.15, swoop(2.7, 0, 0.7), -2),
              (0.2, T('desert2_wind_howl', 327771, 13.2, 1.2, 0, 0.1, 0.4), -4))
    write(m, 'bourrasque', x, 'attaque')

    # regard : la glace du lac gele « chante » (vrai lac gele frappe par une pierre) sous un hululement
    write(m, 'regard', layer((0, T('glace4_lake_ice', 591152, 0.0, 0.9, 0, 0.002, 0.4), 0), (0.2, hoot(558397, 1.0, 1.0), -8)), 'attaque')

    # gel : la glace se referme d'un coup sur la victime
    write(m, 'gel', layer((0, lake(0.2, 0.8, 0, 377484), 0), (0.05, shatter(1, 1, 0.5), -6)), 'impact')

    # cri (2) : vraie effraie qui crie
    write(m, 'cri1', T('glace3_barn_owl', 181134, 2.2, 0.8, 0, 0.005, 0.25), 'voix')
    write(m, 'cri2', T('glace3_barn_owl', 181134, 3.5, 0.8, 0, 0.005, 0.25), 'voix')

    # mort : long cri qui retombe, chute dans la neige, la glace se fendille
    x = layer((0, T('glace3_barn_owl', 181134, 1.9, 1.3, 0, 0.005, 0.5), 0), (0.9, snowball(2, 0), -4), (1.0, lake(4.0, 0.6), -8))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : hululement doux et lointain
    write(m, 'ambiance1', hoot(159726, 0.8, 1.5), 'ambiance')
    write(m, 'ambiance2', hoot(558398, 3.0, 1.4), 'ambiance')


# ------------------------------------------------------------------------------------------------ Borealis (boss)

def elephant(sid, t, d, st=0.0, g='glace3_elephant'):
    return T(g, sid, t, d, st, 0.01, 0.4)


def borealis(rng):
    """Mammouth des glaces : vrais elephants, vrai lac gele, vrai blizzard, vraies chutes enormes."""
    m = 'borealis'
    # eveil (2 s, puis le barrissement) : la glace craque autour du colosse, souffle profond
    write(m, 'eveil', layer((0, lake(2.0, 2.0, 0, 779044), 0), (0.6, T('desert2_monster_breath', 689240, 4.25, 1.2, -1, 0.1, 0.3), -4)), 'voix')

    # barrissement (2) : vrais elephants
    write(m, 'barrissement1', elephant(819668, 1.0, 1.8), 'voix')
    write(m, 'barrissement2', elephant(819668, 4.75, 1.8), 'voix')

    # defenses : deux defenses qui fendent l'air, choc sourd
    write(m, 'defenses', layer((0, swoop(2.7, -4, 0.6), 0), (0.25, swoop(0.3, -5, 0.6), -2), (0.5, thud(-4, 0.5), -4)), 'attaque')

    # fracas (2) : le sol gele se fend sous le poids
    for v in range(2):
        x = layer((0, thud(-3 - v, 1.0), 0), (0, lake([0.5, 4.5][v], 1.0), -2), (0.05, quake(1.2, -3), -6))
        write(m, f'fracas{v + 1}', x, 'impact')

    # souffle : le blizzard deferle
    write(m, 'souffle', swell(T('desert2_wind_howl', 327771, 9.0, 1.8, 0, 0.2, 0.5), 0.3), 'attaque')

    # charge : galop colossal et barrissement court
    x = layer((0, elephant(507467, 0.75, 0.8), 0), (0.3, T('glace3_hooves', 328819, 0.0, 1.2, -4, 0.02, 0.3), -2), (0.3, quake(1.2, -3), -6))
    write(m, 'charge', x, 'attaque')

    # grele : les cristaux crepitent et se detachent (vrais glacons)
    write(m, 'grele', icicles(0.0, 1.6, 0, 368620), 'attaque')

    # bloc (3) : bloc de glace qui s'ecrase
    for v, (sid, t, st) in enumerate([(422633, 0.35, -2), (608685, 0.05, -1), (422633, 0.05, -2)]):
        write(m, f'bloc{v + 1}', layer((0, T('glace4_ice_shatter', sid, t, 0.8, st, 0.002, 0.3), 0), (0, thud(-4, 0.5), -5)), 'impact')

    # hiver : tout le sol se fend en etoile, grondement, vent glace
    x = layer((0, quake(2.2, -2), 0), (0, lake(6.0, 2.0, 0, 779044), -2), (0.5, gust(2.0, 1.8), -6))
    write(m, 'hiver', x, 'impact')

    # pas (4) : pas colossal dans la neige tassee
    for v, st in enumerate([-4, -5, -3.5, -4.5]):
        x = layer((0, lowshelf(T('acide2_dirt_hit', 640204, 0.0, 0.5, st, 0.002, 0.2), 100, 4), 0), (0, snow_step(v, -2), -8))
        write(m, f'pas{v + 1}', x, 'pas')

    # cri (2) : bref barrissement etouffe
    write(m, 'cri1', elephant(819668, 2.0, 0.7), 'voix')
    write(m, 'cri2', T('glace5_elephant', 139052, 0.0, 0.8, 0, 0.005, 0.3), 'voix')

    # mort (3 s) : long barrissement qui s'eteint, chute colossale, la glace se fige
    x = layer((0, elephant(819668, 4.75, 2.2), 0), (1.6, thud(-3, 1.2), 0), (1.65, lake(8.0, 1.2), -4))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : souffle par la trompe, grondement
    write(m, 'ambiance1', layer((0, snort(1, -2), 0), (0, quake(1.4, -4), -8)), 'ambiance')
    write(m, 'ambiance2', elephant(819668, 0.0, 1.6), 'ambiance')


MOBS = {'glace': commun, 'cervigel': cervigel, 'yetigel': yetigel, 'oursigel': oursigel, 'hermigel': hermigel,
        'harfangel': harfangel, 'borealis': borealis}
