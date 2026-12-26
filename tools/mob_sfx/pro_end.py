# -*- coding: utf-8 -*-
"""Famille de l'End, 3e passe « sound designer senior » : dracith, necrith, golith, javelith, fendith, boss nihilarque.

Ce qui sonnait faux avant : des sorts « magiques » de banque de jeu, joues a l'envers et passes dans une resonance
cristalline : l'oreille entend une nappe de synthe (Music). Ici tout part de vraies prises CC0 (Freesound) : le neant, ce
sont de vrais tubes d'aspiration et de vrais souffles profonds ; l'obsidienne et les etoiles, du vrai verre et du vrai cristal qui tintent et se brisent ; la roche, de vraies pierres et de vrais
eboulements ; les voix, de vrais tigres, lions, ours, rapaces, de vraies plaintes et de vrais rales humains. Peu de
couches (1 a 3), voix jamais baissees de plus d'un ton.
"""
from engine import layer, lowshelf, lp, hp, swell, write
from fsbank import event, take


def T(g, sid, t, d, st=0.0, a=0.005, r=None):
    return take(g, sid, t, d, st, a, min(0.25, d / 3) if r is None else r)


# ------------------------------------------------------------------------------------------------ briques communes

def suction(t=0.2, d=1.0, st=0.0):
    return T('end3_suction', 855977, t, d, st, 0.05, 0.3)               # vrai tube d'aspiration : le neant qui aspire


def deep(t=0.0, d=1.0, st=0.0, sid=569427):
    return T('end3_whoosh_deep', sid, t, d, st, 0.01, 0.3)              # vrai souffle profond (bouche d'aeration)


def crystal(v, st=0.0, d=0.5):
    g, sid, t = [('end3_crystal', 560163, 4.9), ('end3_crystal', 417981, 0.0), ('end3_crystal', 178178, 0.0),
                 ('acide_glass_tinkle', 382982, 1.8), ('acide_glass_tinkle', 377989, 3.3)][v % 5]
    return T(g, sid, t, d, st, 0.002, min(0.25, d / 2))                 # vrai cristal / vrai verre qui tinte


def glass(v, st=0.0, d=0.8):
    g, sid, t = [('end3_glass_shatter', 758207, 0.0), ('end3_glass_shatter', 453499, 1.3), ('end3_glass_shatter', 349905, 2.6),
                 ('end3_glass_shatter', 686849, 0.0), ('acide_glass_shards', 883996, 0.0)][v % 5]
    return T(g, sid, t, d, st, 0.002, 0.3)                               # vrai verre qui se brise (obsidienne)


def shards(v, st=0.0, d=0.4):
    g, sid, t = [('acide_glass_shards', 883996, 0.0), ('acide_glass_shards', 778608, 0.9), ('acide_glass_shards', 611674, 0.8)][v % 3]
    return T(g, sid, t, d, st, 0.002, 0.15)


def swoop(t, st=0.0, d=0.55):
    return T('acide_swoop', 575836, t, d, st, 0.005, min(0.18, d / 3))


def cloth(st=0.0, d=0.5):
    return T('desert2_cloth_whoosh', 443466, 0.0, d, st, 0.005, 0.15)  # vraie etoffe qui fend l'air


def thud(st=-3.0, d=0.6):
    return T('acide2_heavy_impact', 457531, 2.85, d, st, 0.005, 0.25)


def dirt(st=0.0, d=0.6, sid=504626):
    return T('acide2_dirt_hit', sid, 0.0, d, st, 0.002, 0.25)


def quake(d, st=-3.0):
    return lp(T('acide2_earthquake', 524307, 0.9, d, st, 0.01, 0.6), 900)


def rock(st=0.0, d=0.5):
    return T('desert2_rock_impact', 385938, 0.0, d, st, 0.002, 0.2)    # vraie pierre qui frappe


def crack(st=0.0, d=0.6):
    return T('desert2_rock_impact', 385938, 0.1, d, st, 0.002, 0.25)   # vraie pierre qui eclate et se fend


def rubble(d=1.2, st=0.0, sid=608957):
    return T('feu3_rock_slide', sid, 0.0, d, st, 0.01, 0.4)            # vrai eboulement


def boulder(st=0.0, d=1.0):
    return T('feu3_boulder', 522098, 0.0, d, st, 0.003, 0.35)


def grind(t=0.0, d=1.0, st=0.0):
    return T('desert2_stone_grind', 743236, t, d, st, 0.05, 0.3)       # vraie pierre qui frotte


def fire_burst(st=0.0, d=1.0):
    return T('desert3_fire_burst', 186932, 2.0, d, st, 0.003, 0.3)


def flamethrower(t=0.3, d=1.0, st=0.0):
    return T('feu3_flamethrower', 459884, t, d, st, 0.01, 0.3)


def fireball(t=0.6, d=0.7, st=0.0):
    return T('feu4_fireball', 522705, t, d, st, 0.005, 0.25)


def ignite(st=0.0, d=0.6):
    return T('feu3_torch', 386385, 0.0, d, st, 0.002, 0.2)            # vraie torche qui s'embrase


def body_fall(st=0.0):
    return T('acide2_body_fall', 417994, 0.2, 0.6, st, 0.003, 0.25)


def chain(v, st=0.0, d=0.35):
    sid, t = [(384890, 0.1), (384901, 0.42)][v % 2]
    return T('gob3_chainmail', sid, t, d, st, 0.003, 0.12)             # vraie cotte de mailles


def metal_drop(st=0.0, d=0.8):
    return T('gob3_metal_drop', 815415, 0.98, d, st, 0.003, 0.3)


def groan(sid, t, d, st=0.0):
    g = 'desert3_death_rattle' if sid in (516766, 151710) else 'desert2_groan'
    return T(g, sid, t, d, st, 0.01, min(0.3, d / 3))                  # vraies plaintes / vrais rales humains


# ------------------------------------------------------------------------------------------------ commun

def commun(rng):
    # dissipation : le corps se fend en eclats d'obsidienne, le neant s'echappe en soufflant
    x = layer((0, glass(2, 0, 1.0), 0), (0.05, rubble(0.9, 0, 489647), -10), (0.1, suction(0.2, 1.0), -10))
    write('end', 'dissipation', x, 'mort')


# ------------------------------------------------------------------------------------------------ Dracith

def wing(i, st=1.0):
    k, d = [(18, 0), (20, 0), (18, 1), (20, 1)][i % 4]
    return event('desert_big_wings', 670509, k, 0.4, st + d)             # vraies grandes ailes


def dracith(rng):
    """Petit dragon du neant (taille d'un loup) : vrais tigres, vrai rapace, vraies grandes ailes, vrai feu, vrai verre."""
    m = 'dracith'
    for v in range(4):
        write(m, f'battement{v + 1}', lowshelf(wing(v), 200, 2), 'pas')

    # cri (2) : glapissement aigu et rauque : vrai rapace par-dessus un vrai feulement de tigre
    write(m, 'cri1', layer((0, T('desert_vulture', 770032, 0.75, 0.7), 0), (0, T('acide_tiger', 410343, 0.6, 0.6, 1), -6)), 'voix')
    write(m, 'cri2', layer((0, T('acide_hiss_throat', 719670, 3.45, 0.7, 1), 0), (0.05, T('desert_vulture', 770032, 1.8, 0.5), -8)), 'voix')

    # inspire : vraie grande aspiration de bete, le neant aspire avec
    write(m, 'inspire', T('desert2_monster_breath', 689240, 4.25, 0.75, 0, 0.05, 0.1), 'charge')

    # souffle : vraie bouffee de lance-flammes
    write(m, 'souffle', T('feu3_flamethrower', 447941, 0.9, 0.8, 0, 0.005, 0.25), 'attaque')

    # boule : crachat, la boule part en sifflant
    write(m, 'boule', layer((0, T('pallastre_spit_mouth', 365537, 0.0, 0.3, 1, 0.002, 0.1), -2), (0.03, fireball(0.6, 0.7), 0)), 'attaque')

    # eclat (2) : la boule eclate : vrai souffle de feu, vrai verre qui se brise
    write(m, 'eclat1', T('feu3_volcano', 675740, 12.8, 0.8, 0, 0.003, 0.3), 'impact')
    write(m, 'eclat2', layer((0, fire_burst(0, 0.8), 0), (0.01, glass(2, 0, 0.6), -10)), 'impact')

    # nappe : le neant gresille au sol (vraie lave, vraie friture)
    write(m, 'nappe', layer((0, lp(T('feu3_lava', 474850, 0.0, 1.4, 0, 0.1, 0.4), 3000), 0), (0, T('pallastre_sizzle', 798038, 0.0, 1.4, 0, 0.1, 0.4), -10)), 'detail')

    # ruee : ailes repliees qui fendent l'air, battement
    write(m, 'ruee', swoop(2.7, 0, 0.6), 'attaque')

    # morsure (2) : vrais crocs qui claquent, petit grognement
    for v in range(2):
        write(m, f'morsure{v + 1}', layer((0, event('feu4_bite', 717619, v, 0.3, 1), 0), (0.02, T('acide_tiger', 410343, 0.6, 0.3, 1), -8)), 'attaque')

    # mort : long cri de fauve qui retombe, le corps s'abat
    write(m, 'mort', layer((0, T('desert3_lion_growl', 516829, 0.9, 1.0, 1, 0.01, 0.4), 0), (0.7, body_fall(-1), -4)), 'mort')

    # ambiance (2) : grondement de gorge sourd, souffle par les naseaux
    write(m, 'ambiance1', T('acide_hiss_throat', 719670, 2.7, 0.8, 0, 0.02, 0.3), 'ambiance')
    write(m, 'ambiance2', lp(T('desert2_monster_breath', 689240, 5.25, 0.8, 1, 0.05, 0.3), 3500), 'ambiance')


# ------------------------------------------------------------------------------------------------ Necrith

def necrith(rng):
    """Liche : vraies plaintes et vrais rales, vraie etoffe, vrai feu qui s'allume, vrai cristal, vrai tube d'aspiration."""
    m = 'necrith'
    # orbe (3) : le cristal crache une orbe : vraie flamme qui s'allume, tintement de cristal
    for v in range(3):
        write(m, f'orbe{v + 1}', layer((0, ignite(v - 1, 0.6), 0), (0.02, crystal([2, 1, 2][v], 0, 0.4), -10)), 'attaque')

    # impact (2) : l'orbe eclate : vrai verre, petit souffle de feu
    for v in range(2):
        write(m, f'impact{v + 1}', layer((0, glass([1, 4][v], 0, 0.6), 0), (0, fire_burst(-1, 0.5), -10)), 'impact')

    # incantation : murmure qui monte, plainte
    write(m, 'incantation', layer((0, swell(T('desert2_whisper', 832744, 0.0, 0.8, 0, 0.05, 0.2), 0.6), 0),
                                  (0.4, lp(groan(363589, 1.75, 0.9), 3000), -6)), 'charge')

    # faille : le cercle s'ouvre : vrai tube d'aspiration, pierre qui frotte
    write(m, 'faille', layer((0, suction(0.2, 1.1), 0), (0.1, grind(0.0, 0.9), -6)), 'attaque')

    # pointes : les pointes d'obsidienne jaillissent : pierre qui se fend, verre
    write(m, 'pointes', layer((0, crack(0, 0.5), 0), (0.02, glass(1, 0, 0.5), -8)), 'impact')

    # disparition / apparition : la robe claque et le neant aspire / expulse
    write(m, 'disparition', layer((0, cloth(0, 0.6), 0), (0.1, lp(suction(0.8, 0.7), 3000), -6)), 'attaque')
    write(m, 'apparition', layer((0, cloth(1, 0.5), 0), (0.05, crystal(2, 0, 0.5), -10)), 'attaque')

    # nova : explosion de neant qui souffle tout autour
    write(m, 'nova', layer((0, fire_burst(-1, 0.9), 0), (0, deep(0.8, 0.9, 0, 523978), -4)), 'impact')

    # flottement (2) : la robe glisse sur l'air (vraie etoffe)
    for v in range(2):
        write(m, f'flottement{v + 1}', lp(T('acide_fabric_flap', 701647, [6.0, 10.8][v], 1.0, 0, 0.1, 0.4), 2500), 'pas')

    # cri (2) : coup recu : vraies plaintes
    write(m, 'cri1', groan(103072, 0.25, 0.7), 'voix')
    write(m, 'cri2', groan(786286, 0.0, 0.7), 'voix')

    # mort : long rale qui s'eteint, les os tombent, le cristal se brise
    x = layer((0, groan(516766, 0.75, 1.5), 0), (1.0, T('desert_bones', 473526, 3.0, 0.6, 0, 0.002, 0.3), -6), (1.1, glass(2, 0, 0.8), -12))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : murmure grave dans le vide
    write(m, 'ambiance1', lp(T('desert2_whisper', 832744, 0.0, 0.8, 0, 0.1, 0.3), 3000), 'ambiance')
    write(m, 'ambiance2', lp(groan(636270, 3.0, 1.2, 0), 2500), 'ambiance')


# ------------------------------------------------------------------------------------------------ Golith

def golith(rng):
    """Golem d'obsidienne : vraies pierres, vrais eboulements, vrais seismes, vrai verre."""
    m = 'golith'
    for v, st in enumerate([-4, -5, -3.5]):
        x = layer((0, lowshelf(dirt(st, 0.5, 640204), 100, 4), 0), (0.01, rock(-2 - v, 0.3), -12))
        write(m, f'pas{v + 1}', x, 'pas')

    # poings (2) : deux blocs qui s'abattent
    write(m, 'poings1', layer((0, rock(-2, 0.6), 0), (0, dirt(-3, 0.6), -4)), 'impact')
    write(m, 'poings2', layer((0, crack(-2, 0.6), 0), (0, dirt(-3, 0.6, 640204), -3)), 'impact')

    # onde : la pierre roule autour de lui
    write(m, 'onde', layer((0, quake(1.2, -2), 0), (0.05, rubble(1.1), -4)), 'impact')

    # arrache : le bloc s'arrache du sol
    write(m, 'arrache', layer((0, crack(-1, 0.8), 0), (0.2, rubble(0.9, 0, 489647), -4)), 'attaque')

    # lancer : le rocher fend l'air
    write(m, 'lancer', swoop(2.7, -3, 0.8), 'attaque')

    # rocher (2) : le rocher se fracasse
    write(m, 'rocher1', crack(0, 0.5), 'impact')
    write(m, 'rocher2', layer((0, boulder(0, 1.0), 0), (0.1, rubble(0.9), -6)), 'impact')

    # pics (2) : une pointe d'obsidienne perce le sol
    write(m, 'pics1', layer((0, crack(0, 0.5), 0), (0.02, glass(1, 0, 0.5), -8)), 'impact')
    write(m, 'pics2', layer((0, crack(-2, 0.5), 0), (0.02, shards(1, 0, 0.4), -8)), 'impact')

    # grondement : la roche frotte, le sol gronde
    write(m, 'grondement', layer((0, grind(0.0, 1.0), 0), (0, quake(1.0, -3), -6)), 'charge')

    # degats (2) : la pierre se fend
    write(m, 'degats1', crack(-1, 0.5), 'voix')
    write(m, 'degats2', layer((0, T('acide_ground_crack', 157804, 0.1, 0.5, -1, 0.002, 0.2), 0), (0.01, crack(-1, 0.4), -8)), 'voix')

    # mort : il s'ecroule en blocs
    write(m, 'mort', layer((0, rubble(2.0), 0), (0, quake(2.0, -2), -6), (0.3, boulder(-2, 1.0), -4)), 'mort')

    # ambiance (2) : craquements lents
    write(m, 'ambiance1', lp(rubble(1.1, -2), 2000), 'ambiance')
    write(m, 'ambiance2', layer((0, lp(rubble(1.2, -2, 489647), 2000), 0)), 'ambiance')


# ------------------------------------------------------------------------------------------------ Javelith

def javelith(rng):
    """Guerrier a distance : vrais lancers (lames qui sifflent), vraies fleches qui se plantent, vraie cotte de mailles."""
    m = 'javelith'
    for v in range(2):
        write(m, f'javelot{v + 1}', layer((0, T('end3_sword_swing', 840717, 0.0, 0.6, 1 - v, 0.003, 0.2), 0), (0, chain(v), -12)), 'attaque')

    # impact (2) : le javelot se plante
    for v in range(2):
        write(m, f'impact{v + 1}', T('desert_arrow_hit', 364932, [3.35, 0.75][v], 0.4, 0, 0.001, 0.15), 'impact')

    # eventail : les eclats fusent
    write(m, 'eventail', layer((0, swoop(0.3, 1, 0.5), 0), (0.05, crystal(3, 0, 0.5), -8)), 'attaque')

    # eclat (2) : un eclat se brise
    for v in range(2):
        write(m, f'eclat{v + 1}', shards(v, 1, 0.4), 'detail')

    # balise : lancer en cloche, tintement
    write(m, 'balise', layer((0, swoop(2.7, -1, 0.6), 0), (0.1, crystal(0, 0, 0.5), -10)), 'attaque')

    # saut : il disparait et reapparait
    write(m, 'saut', layer((0, cloth(0, 0.5), 0), (0.3, suction(0.2, 0.6), -8)), 'attaque')

    # reception : retombe en frappant le sol
    write(m, 'reception', body_fall(0), 'impact')

    # pas (3) : pas reels, cotte qui tinte
    for v, (sid, t) in enumerate([(684454, 1.3), (684454, 0.55), (637549, 4.55)]):
        write(m, f'pas{v + 1}', layer((0, T('gob3_run_dirt', sid, t, 0.4, -v % 2, 0.003, 0.12), 0), (0.01, chain(v, 2, 0.25), -14)), 'pas')

    # cri (2) : grognement etouffe par le heaume
    write(m, 'cri1', lp(groan(786286, 0.0, 0.5), 3000), 'voix')
    write(m, 'cri2', lp(groan(103072, 1.0, 0.5), 3000), 'voix')

    # mort : rale, l'armure tombe
    write(m, 'mort', layer((0, lp(groan(516766, 1.25, 1.0), 3500), 0), (0.6, metal_drop(0, 0.7), -6)), 'mort')

    # ambiance (2) : souffle lent, cotte qui tinte
    write(m, 'ambiance1', layer((0, chain(0, 0, 0.35), 0), (0.4, chain(1, 0, 0.35), -2)), 'ambiance')
    write(m, 'ambiance2', lp(T('desert2_breath_rasp', 484721, 1.5, 1.0, 0, 0.05, 0.3), 3000), 'ambiance')


# ------------------------------------------------------------------------------------------------ Fendith

def fendith(rng):
    """Lame du neant : vraies epees qui fendent l'air et s'entrechoquent, vraie etoffe, vrais pas legers."""
    m = 'fendith'
    write(m, 'taillade1', swoop(0.3, 2, 0.45), 'attaque')
    write(m, 'taillade2', T('end3_sword_swing', 840717, 0.0, 0.45, 0, 0.003, 0.15), 'attaque')
    write(m, 'taillade3', swoop(2.7, 2, 0.45), 'attaque')

    # touche (2) : la lame mord
    write(m, 'touche1', layer((0, T('desert2_sword_clash', 471095, 0.85, 0.4, 1), 0), (0, T('gob3_flesh_hit', 321810, 0.0, 0.3, 0, 0.002, 0.12), -8)), 'impact')
    write(m, 'touche2', layer((0, T('desert2_sword_clash', 326868, 0.0, 0.4, 0, 0.002, 0.15), 0), (0.01, dirt(0, 0.3, 640204), -6)), 'impact')

    # disparition : s'evanouit
    write(m, 'disparition', layer((0, cloth(1, 0.5), 0), (0.1, lp(suction(0.8, 0.7), 3000), -6)), 'attaque')

    # estoc : la lame perce
    write(m, 'estoc', layer((0, T('end3_sword_swing', 840717, 0.0, 0.4, 0, 0.003, 0.15), 0), (0.1, T('acide_stab', 395373, 0.0, 0.4, 0, 0.002, 0.2), -4)), 'attaque')

    # tourbillon : deux tours de lames
    x = layer((0, T('end3_sword_swing', 840716, 0.0, 0.5, 0, 0.003, 0.15), 0), (0.3, T('end3_sword_swing', 840717, 0.0, 0.5, 1, 0.003, 0.15), 0),
              (0.6, T('end3_sword_swing', 840716, 0.0, 0.5, 2, 0.003, 0.15), 0))
    write(m, 'tourbillon', x, 'attaque')

    # pas (3) : pas legers et rapides
    for v, (sid, t) in enumerate([(684454, 0.55), (684454, 1.3), (637549, 4.55)]):
        write(m, f'pas{v + 1}', T('gob3_run_dirt', sid, t, 0.35, 1, 0.003, 0.1), 'pas')

    # cri (2) : sifflement rauque derriere le masque
    write(m, 'cri1', groan(103072, 0.25, 0.35, 1), 'voix')
    write(m, 'cri2', lp(groan(151710, 0.5, 0.45, 1), 3500), 'voix')

    # mort : rale, les lames tombent au sol
    write(m, 'mort', layer((0, lp(groan(151710, 0.0, 1.0), 3500), 0), (0.6, metal_drop(1, 0.7), -6)), 'mort')

    # ambiance (2) : lames qui tintent, souffle bref
    write(m, 'ambiance1', T('desert2_sword_clash', 326868, 0.4, 0.9, 0, 0.003, 0.4), 'ambiance')
    write(m, 'ambiance2', lp(T('desert2_breath_rasp', 484721, 1.5, 0.9, 1, 0.05, 0.3), 3000), 'ambiance')


# ------------------------------------------------------------------------------------------------ Nihilarque (boss)

def lion(t, d, st=0.0, sid=469123, g='acide_lion'):
    return T(g, sid, t, d, st, 0.01, min(0.5, d / 3))


def nihilarque(rng):
    """Archonte du neant : vrais lions, ours et tigres, vraie aspiration, vrais seismes et eboulements, vrai verre."""
    m = 'nihilarque'
    # eveil (2,4 s) : le titan se deplie : grondement de roche, longue aspiration, plainte grave
    write(m, 'eveil', layer((0, quake(2.3, -2), 0), (0.2, swell(suction(0.2, 1.6), 1.2), -4), (1.0, lp(groan(363589, 0.0, 1.3), 2500), -6)), 'charge')

    # rugissement (2 s) : vrai lion enorme
    write(m, 'rugissement', lion(0.0, 2.0, 0), 'voix')

    # fauchage : la glaive fend l'air
    write(m, 'fauchage', swoop(0.3, -4, 0.8), 'attaque')

    # orbes : aspiration, la flamme part, tintement
    write(m, 'orbes', layer((0, swell(suction(0.2, 0.9), 0.7), 0), (0.85, ignite(-1, 0.5), 0), (0.9, crystal(1, 0, 0.5), -10)), 'charge')

    # failles : les paumes s'abattent, la roche se fend en chapelet
    write(m, 'failles', layer((0, thud(-3, 0.8), 0), (0.05, crack(-1, 0.6), -4), (0.5, crack(0, 0.6), -6), (0.9, rubble(1.0), -8)), 'attaque')

    # pics : la glaive se plante, la roche se fend, le verre eclate
    write(m, 'pics', layer((0, thud(-3, 0.6), 0), (0.02, crack(0, 0.6), -4), (0.05, glass(1, -1, 0.9), -8)), 'impact')

    # appel : cri de ralliement
    write(m, 'appel', T('desert3_lion_growl', 270383, 3.0, 1.4, 0, 0.01, 0.4), 'voix')

    # singularite : trou noir : aspiration enorme qui enfle, grave
    write(m, 'singularite', layer((0, swell(suction(0.2, 1.9), 1.5), 0), (0.3, swell(deep(0.0, 1.6), 1.2), -4), (0, quake(1.9, -4), -6)), 'charge')

    # implosion : tout eclate
    write(m, 'implosion', layer((0, fire_burst(-2, 1.1), 0), (0.02, glass(2, 0, 1.0), -6), (0.05, rubble(1.0), -8)), 'impact')

    # flottement (2) : la robe immense glisse
    for v in range(2):
        write(m, f'flottement{v + 1}', lp(T('acide_fabric_flap', 701647, [6.0, 10.8][v], 1.2, -1, 0.1, 0.4), 2000), 'pas')

    # cri (2) : coup recu : grondement bref de bete profonde
    write(m, 'cri1', T('glace3_bear', 771873, 1.0, 0.8, 0, 0.005, 0.3), 'voix')
    write(m, 'cri2', T('desert3_lion_growl', 270383, 0.0, 0.8, -1, 0.005, 0.3), 'voix')

    # mort (3 s) : longue plainte qui s'eteint, la couronne se brise, le corps s'effondre
    x = layer((0, lion(0.9, 2.0, 0, 559600), 0), (1.4, rubble(1.4), -4), (1.5, quake(1.3, -3), -8))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : souffle grave, grondement de bete au repos
    write(m, 'ambiance1', lp(T('desert2_monster_breath', 689240, 5.25, 1.6, -1, 0.2, 0.5), 3000), 'ambiance')
    write(m, 'ambiance2', lp(T('glace3_bear', 771873, 2.4, 1.6, 0, 0.1, 0.5), 3000), 'ambiance')

    # ---- boss final : nouvelles attaques et mecaniques
    # rayon (3 s) : le troisieme oeil se charge (aspiration montante) puis crache un rayon (vraie torche qui ronfle, tenue)
    write(m, 'rayon', layer((0, swell(suction(0.2, 1.0), 0.8), 0), (0.95, T('feu3_torch', 491178, 4.0, 1.9, 0, 0.01, 0.5), 0)), 'attaque')

    # meteores : le ciel se dechire, les etoiles tombent en sifflant
    write(m, 'meteores', layer((0, swell(deep(0.0, 1.6), 1.0), 0), (0.6, fireball(0.6, 1.0), -2)), 'charge')

    # impact_etoile (2) : une etoile s'ecrase
    for v in range(2):
        write(m, f'impact_etoile{v + 1}', layer((0, boulder(-v, 0.9), 0), (0.01, fire_burst(-1, 0.8), -4), (0.02, glass(v, 0, 0.6), -10)), 'impact')

    # egide (2 s) : l'egide se ferme : souffle qui tourne, cristal
    write(m, 'egide', layer((0, swell(deep(0.0, 2.0, 0, 569427), 1.4), 0), (1.3, crystal(0, 0, 0.7), -8)), 'charge')

    # egide_coup (2) : un coup glisse sur l'egide (cristal etouffe)
    for v in range(2):
        write(m, f'egide_coup{v + 1}', lp(crystal(1 + v, 0, 0.45), 4000), 'impact')

    # ancre : des cristaux surgissent du sol
    write(m, 'ancre', layer((0, crack(-1, 0.7), 0), (0.05, rubble(1.0, 0, 489647), -6), (0.3, crystal(3, 0, 0.6), -10)), 'attaque')

    # ancre_brisee : un cristal vole en eclats
    write(m, 'ancre_brisee', layer((0, glass(1, 0, 0.9), 0), (0.02, crack(1, 0.5), -6)), 'impact')

    # effondrement : le colosse s'ecrase, rugissement de douleur, la cuirasse s'ouvre
    x = layer((0, lion(0.0, 1.2, -1), 0), (0.6, boulder(-2, 1.2), 0), (0.65, rubble(1.2), -4), (0.8, metal_drop(-2, 0.8), -8))
    write(m, 'effondrement', x, 'impact')

    # coeur (2) : le coeur est frappe : battement sourd enorme
    for v in range(2):
        write(m, f'coeur{v + 1}', lowshelf(dirt(-4 - v, 0.4, 640204), 90, 6), 'impact')

    # cataclysme : tout explose
    write(m, 'cataclysme', layer((0, fire_burst(-2, 1.0), 0), (0.2, boulder(-2, 1.0), -2), (0.4, rubble(1.6), -4), (0, quake(2.0, -2), -6)), 'impact')

    # transformation (3,6 s) : il se replie (aspiration immense), puis eclate : rugissement de grand fauve, cristal qui explose
    x = layer((0, swell(suction(0.2, 1.6), 1.3), 0), (1.5, T('acide_tiger', 410343, 0.6, 2.0, -1, 0.01, 0.6), 0), (1.5, glass(1, -1, 1.0), -6))
    write(m, 'transformation', x, 'voix')

    # ultime (3,4 s) : les etoiles convergent (souffle qui monte) puis la glaive s'abat : choc titanesque
    x = layer((0, swell(deep(0.0, 2.2), 1.8), 0), (2.0, thud(-2, 1.0), 0), (2.02, boulder(-2, 1.2), -2), (2.05, glass(2, -1, 1.0), -8), (2.1, rubble(1.3), -6))
    write(m, 'ultime', x, 'impact')


MOBS = {'end_commun': commun, 'dracith': dracith, 'necrith': necrith, 'golith': golith, 'javelith': javelith,
        'fendith': fendith, 'nihilarque': nihilarque}
