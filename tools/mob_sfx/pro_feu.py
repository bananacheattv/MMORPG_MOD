# -*- coding: utf-8 -*-
"""Famille de feu, 3e passe « sound designer senior » : djinnar, magmasaure, corbrase, serpyre, molossard, boss volcarion.

Ce qui sonnait faux avant : des flammes et des grondements de synthese (bruit filtre, « four » en peigne) qui faisaient
« musique », des voix ralenties qui devenaient des bourdons. Ici chaque son part de vraies prises CC0 (Freesound) : vrais
feux de camp, vraies torches agitees, vrais lance-flammes, vraies fusees et boules de feu, vrai volcan (Yasur), vraie lave
qui bout, vraie vapeur, vrais fouets, vrais corbeaux, vrais chiens, vrais serpents, vrais lions et ours, vrais comediens.
Peu de couches (1 a 3), voix jamais baissees de plus d'un ton et demi.
"""
from engine import env, layer, lowshelf, lp, hp, reverse, swell, write
from fsbank import event, take


def T(g, sid, t, d, st=0.0, a=0.005, r=None):
    """Une prise coupee proprement (relache par defaut : un tiers de la duree, 0,25 s au plus)."""
    return take(g, sid, t, d, st, a, min(0.25, d / 3) if r is None else r)


# ------------------------------------------------------------------------------------------------ briques de feu

def campfire(t, d, st=0.0):
    return T('feu3_campfire', 400900, t, d, st, 0.2, 0.4)            # vrai feu de camp (ronflement + crepitement)


def fireplace(t, d, st=0.0):
    return T('feu3_campfire', 852107, t, d, st, 0.2, 0.4)            # vraie cheminee


def flame_whoosh(v, st=0.0, d=0.7):
    """Vraie flamme qui passe : lance-flammes (2 prises), boule de feu lancee, torche agitee."""
    g, sid, t = [('feu3_flamethrower', 459884, 1.6), ('feu3_flamethrower', 447941, 0.9),
                 ('feu4_fireball', 346917, 0.6), ('feu4_fireball', 867421, 1.4)][v % 4]
    return T(g, sid, t, d, st, 0.01)


def torch_wave(t, d, st=0.0):
    return T('feu3_torch', 249809, t, d, st, 0.02)                   # vraie torche qu'on fait tourner


def ignite(st=0.0, d=0.75):
    return T('feu3_torch', 386385, 0.0, d, st, 0.002, 0.3)           # vraie torche qui s'embrase (« whoomp »)


def blast(st=0.0, d=1.0):
    return T('feu3_flamethrower', 447941, 0.0, d, st, 0.003, 0.4)    # vraie bouffee de lance-flammes


def fire_burst(t=2.0, d=1.0, st=0.0):
    return T('desert3_fire_burst', 186932, t, d, st, 0.003, 0.35)    # vraie explosion de flammes


def volcano(t, d, st=0.0, sid=710561):
    return T('feu3_volcano', sid, t, d, st, 0.005, 0.5)              # vrai volcan (Yasur, Tanna) / explosion volcanique


def lava(t, d, st=0.0, sid=474850):
    return T('feu3_lava', sid, t, d, st, 0.1, 0.4)                   # vraie lave qui bout


def sizzle(t, d, st=0.0, sid=798038):
    return T('pallastre_sizzle', sid, t, d, st, 0.02, 0.3)           # vrai gresillement


def steam(t, d, st=0.0, sid=365071):
    return T('feu4_steam', sid, t, d, st, 0.02, 0.4)                 # vraie vapeur qui fuse


def quake(d, st=-3.0):
    return lp(T('acide2_earthquake', 524307, 0.9, d, st, 0.01, 0.6), 900)


def crack(st=0.0):
    return T('desert_stone_crack', 703247, 0.0, 0.6, st, 0.005, 0.2)


def rubble(t, d, st=0.0, sid=608957):
    return T('feu3_rock_slide', sid, t, d, st, 0.01, 0.4)            # vrai eboulement


def rock(st=-2.0):
    return T('desert2_rock_impact', 385938, 0.0, 0.6, st, 0.005, 0.2)


def dino(st=-3.0, d=1.3):
    return T('acide2_heavy_impact', 457531, 2.85, d, st, 0.005, 0.3)   # vraie chute tres lourde


def crunch(i=0, st=0.0):
    return event('feu4_bite', 717619, i, 0.25, st)                   # vraie machoire qui croque


def dirt(v, st=0.0):
    sid, t = [(319229, 0.2), (319222, 0.0)][v % 2]
    return T('acide2_dirt_hit', sid, t, 0.5, st, 0.002, 0.2)


# ------------------------------------------------------------------------------------------------ commun

def commun(rng):
    # extinction : la flamme s'etouffe (vraie torche soufflee), la vapeur fuse, dernieres braises
    x = layer((0, T('feu3_torch', 491178, 4.6, 1.2, 0, 0.02, 0.5), 0), (0.1, steam(1.25, 0.9, 0, 234782), -8))
    write('feu', 'extinction', x, 'impact')


# ------------------------------------------------------------------------------------------------ Djinnar

def djinnar(rng):
    """Djinn de flammes : voix humaine (comediens), fouet de feu, boules de feu, colonnes qui crevent le sol."""
    m = 'djinnar'
    # fouet (2) (son a 0,35 s, le coup claque 0,15 s plus tard) : vrai fouet (siffle puis claque) + flamme qui suit
    for v, (sid, st) in enumerate([(615761, -1), (529925, -1)]):
        write(m, f'fouet{v + 1}', T('feu4_whip', sid, 0.0, 0.6, st, 0.002, 0.2), 'attaque')

    # orbes (1,1 s, les boules partent a 1,0 s) : la flamme s'allume, la torche tourne autour de lui
    write(m, 'orbes', layer((0, ignite(0), 0), (0.25, torch_wave(0.6, 0.9), -3), (0, campfire(4.0, 1.1), -12)), 'charge')

    # tir (3) : la boule de feu part (vraie flamme qui file, trois prises)
    write(m, 'tir1', flame_whoosh(1, -1, 0.6), 'attaque')
    write(m, 'tir2', flame_whoosh(3, 0, 0.6), 'attaque')
    write(m, 'tir3', flame_whoosh(1, 1, 0.6), 'attaque')

    # explosion (2) : la boule eclate (vraie explosion de flammes / vraie boule de feu qui eclate)
    write(m, 'explosion1', volcano(12.8, 1.0, 0, 675740), 'impact')
    write(m, 'explosion2', T('feu4_fireball', 522705, 1.8, 1.0, 0, 0.003, 0.4), 'impact')

    # colonne (1,1 s) : le sol se fend sous la cible, la lave monte en grondant
    x = layer((0, swell(T('feu3_volcano', 531699, 2.7, 1.1, 0, 0.05, 0.3), 0.6), 0), (0, crack(-1), -3))
    write(m, 'colonne', x, 'charge')

    # eruption : jaillissement de flammes (vraie bouffee de lance-flammes) et pierres projetees
    write(m, 'eruption', layer((0, blast(0, 1.2), 0), (0.02, rubble(1.0, 0.8), -10)), 'impact')

    # mirage (0,8 s) : il se dissout : grande inspiration, sa flamme est soufflee (vraie torche qu'on souffle)
    x = layer((0, swell(T('desert2_monster_breath', 689240, 4.25, 0.7, 0, 0.05, 0.1), 0.5), 0), (0.45, T('feu3_torch', 491178, 4.6, 0.5), -3))
    write(m, 'mirage', x, 'attaque')

    # retour (0,7 s) : il se rallume d'un coup (vraie torche) + souffle
    write(m, 'retour', layer((0, ignite(0, 0.7), 0), (0.1, campfire(4.0, 0.6), -8)), 'attaque')

    # rire (2) : vrais rires de comediens, sur un lit de flammes
    write(m, 'rire1', layer((0, T('gob3_man_roar', 840341, 0.6, 1.5), 0), (0, campfire(8.0, 1.5), -14)), 'voix')
    write(m, 'rire2', layer((0, T('feu3_evil_laugh', 401332, 0.3, 1.6), 0), (0, campfire(12.0, 1.6), -14)), 'voix')

    # cri (2) : cri de douleur (vrais rugissements humains)
    write(m, 'cri1', T('gob3_man_roar', 528839, 0.2, 0.6), 'voix')
    write(m, 'cri2', T('gob3_man_roar', 528838, 0.1, 0.6), 'voix')

    # mort : long cri qui s'etouffe, la flamme se meurt (vraie torche soufflee), vapeur
    x = layer((0, T('gob3_man_roar', 884375, 1.0, 1.2, 0, 0.005, 0.6), 0), (0.8, T('feu3_torch', 491178, 4.6, 1.0), -4))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : le feu du djinn ronfle et crepite
    write(m, 'ambiance1', campfire(4.0, 2.4), 'ambiance')
    write(m, 'ambiance2', fireplace(0.0, 2.4), 'ambiance')


# ------------------------------------------------------------------------------------------------ Magmasaure

def beast(sid, t, d, st=0.0, g='acide_bear'):
    return T(g, sid, t, d, st)


def magmasaure(rng):
    """Gros lezard de lave : voix de grand fauve et d'ours (vrais), pierre, lave qui bout, vapeur."""
    m = 'magmasaure'
    # morsure (2) : grognement court, machoires qui croquent, braises
    write(m, 'morsure1', layer((0, beast(342204, 0.6, 0.6, -1), 0), (0.1, crunch(0, -3), -4)), 'attaque')
    write(m, 'morsure2', layer((0, beast(811790, 0.0, 0.6, -1, 'acide_tiger'), 0), (0.1, crunch(1, -3), -4)), 'attaque')

    # queue (son a 0,45 s, le coup a 0,65 s) : la massue de pierre fend l'air (vrai souffle lourd) en raclant
    x = layer((0, T('gob_heavy_whoosh', 234547, 1.5, 0.7, -3), 0), (0.05, T('desert2_stone_grind', 743236, 0.0, 0.45, -3), -10))
    write(m, 'queue', x, 'attaque')

    # impact (2) : la massue frappe (vraie roche + terre)
    for v in range(2):
        write(m, f'impact{v + 1}', layer((0, rock(-2 - v), 0), (0, dirt(v, -3), -4)), 'impact')

    # gorge (0,9 s) : la lave monte dans la gorge (vraie lave qui bout qui enfle) et le fauve rale
    x = layer((0, swell(T('feu3_volcano', 531699, 2.7, 0.9, 0, 0.05, 0.3), 0.5), 0), (0.2, beast(342204, 0.6, 0.7, -1), -6))
    write(m, 'gorge', x, 'charge')

    # crachat : expulsion (bouffee de flamme) et la boule de lave part
    write(m, 'crachat', layer((0, beast(342204, 0.0, 0.4, -1), 0), (0.08, flame_whoosh(1, -1, 0.6), -3)), 'attaque')

    # flaque : la lave s'ecrase et gresille, vapeur (vraie « boule de lave chaude »)
    write(m, 'flaque', layer((0, T('feu3_lava', 737659, 0.0, 1.0, 0, 0.003, 0.4), 0), (0.05, sizzle(2.0, 0.9), -8)), 'impact')

    # cabre (1,2 s) : il se dresse, long rugissement
    write(m, 'cabre', T('desert3_lion_growl', 270383, 3.0, 1.3, -1, 0.01, 0.4), 'voix')

    # eruption : il retombe, le sol creve (vraie explosion volcanique + chute lourde + eboulement)
    x = layer((0, dino(-3, 1.2), 0), (0, volcano(3.0, 1.4, 0, 675740), -3), (0.05, rubble(1.0, 0.9), -10))
    write(m, 'eruption', x, 'impact')

    # pas (4) : pas lourds sur la pierre (vraie pierre sur la terre, gravier)
    for v in range(4):
        x = lowshelf(T('acide2_dirt_hit', [319229, 640204, 640204, 319229][v], [0.2, 0.0, 0.0, 0.25][v], 0.35, [-3, -2, -4, -4][v], 0.002, 0.15), 120, 3)
        write(m, f'pas{v + 1}', x, 'pas')

    # cri (2) : rugissement de douleur (vrais grands fauves)
    write(m, 'cri1', T('desert3_lion_growl', 516829, 0.9, 0.7, -1), 'voix')
    write(m, 'cri2', T('desert3_lion_growl', 270383, 0.0, 0.7, -1), 'voix')

    # mort : long rugissement qui retombe, la lave se fige en sifflant
    x = layer((0, T('acide_lion', 469123, 0.9, 2.0, -1, 0.01, 0.8), 0), (1.3, steam(1.25, 1.0), -8))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : souffle de gorge et lave qui bout doucement
    write(m, 'ambiance1', layer((0, lava(0.9, 2.2), 0), (0.3, T('desert2_monster_breath', 689240, 5.25, 1.6), -6)), 'ambiance')
    write(m, 'ambiance2', layer((0, lava(6.0, 2.2), 0), (0.2, beast(342204, 0.6, 1.2, -1), -8)), 'ambiance')


# ------------------------------------------------------------------------------------------------ Corbrase

def caw(sid, t, d=0.55, st=0.0, g='feu3_crow'):
    return T(g, sid, t, d, st, 0.003, 0.15)


def flap(i, st=0.0):
    g, sid, k, s0 = [('desert_big_wings', 670509, 18, 2), ('desert_big_wings', 386706, 1, 0), ('acide_bird_wings', 655322, 5, 0),
                     ('desert_big_wings', 670509, 1, 2)][i % 4]          # vrais coups d'ailes
    return event(g, sid, k, 0.35, s0 + st)


def corbrase(rng):
    """Corbeaux de braise : vrais corbeaux, vraies ailes, vraies flammes."""
    m = 'corbrase'
    # croa (3) : vrais croassements
    for v, (sid, t) in enumerate([(741366, 2.0), (813115, 0.0), (75162, 0.5)]):
        write(m, f'croa{v + 1}', caw(sid, t), 'voix')

    # battement (4) : vrais coups d'ailes
    for v in range(4):
        write(m, f'battement{v + 1}', flap(v), 'detail')

    # pique : croassement bref, ailes repliees qui sifflent en descendant
    write(m, 'pique', layer((0, caw(855095, 0.0, 0.4), 0), (0.15, T('acide_swoop', 575836, 0.3, 0.6, 1), -3)), 'attaque')

    # bec (2) : coup de bec sec (vrai bois qui toque)
    for v in range(2):
        write(m, f'bec{v + 1}', layer((0, T('desert_arrow_hit', 364932, 3.25, 0.25, 4 + v, 0.001, 0.1), 0),
                                      (0, caw(361470, 0.0, 0.3, 0), -10)), 'attaque')

    # plumes : coup d'ailes puis trois plumes qui filent en flammes
    x = layer((0, flap(1), 0), (0.25, flame_whoosh(2, 3, 0.4), -4), (0.38, flame_whoosh(0, 4, 0.4), -6), (0.5, flame_whoosh(3, 3, 0.4), -8))
    write(m, 'plumes', x, 'attaque')

    # impact (2) : la plume se plante et gresille
    for v in range(2):
        x = layer((0, T('desert_arrow_hit', 364932, [3.35, 0.75][v], 0.25, 2 + v, 0.001, 0.1), 0), (0.02, sizzle([2.0, 10.25][v], 0.6), -8))
        write(m, f'impact{v + 1}', x, 'impact')

    # embrasement : cri aigu et le corbeau prend feu d'un coup (vraie torche)
    write(m, 'embrasement', layer((0, caw(855096, 0.0, 0.4), 0), (0.2, ignite(2), -2)), 'charge')

    # comete : la boule de feu file et passe (vraie boule de feu qui passe vite)
    write(m, 'comete', T('feu4_fireball', 522705, 0.6, 1.0, 0, 0.01, 0.4), 'attaque')

    # cri (2) : croassement de douleur
    write(m, 'cri1', caw(855096, 0.0, 0.4, 1), 'voix')
    write(m, 'cri2', caw(741366, 3.2, 0.5, 1), 'voix')

    # mort : dernier croassement, ailes qui battent mal, la flamme s'eteint
    x = layer((0, caw(813115, 0.0, 0.6, -1), 0), (0.4, flap(2, -2), -4), (0.6, flap(3, -3), -6), (0.7, steam(1.25, 0.7, 0, 234782), -10))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : vrais corbeaux qui jacassent
    write(m, 'ambiance1', T('desert_raven', 528871, 0.5, 2.0), 'ambiance')
    write(m, 'ambiance2', T('desert_raven', 528871, 5.4, 2.0), 'ambiance')


# ------------------------------------------------------------------------------------------------ Serpyre

def hiss(t, d, st=0.0, sid=406089):
    return T('acide_snake_hiss', sid, t, d, st, 0.01, 0.3)          # vrai serpent qui siffle


def serpyre(rng):
    """Cobra de feu : vrais serpents, vrai lance-flammes, vraie roche qui creve."""
    m = 'serpyre'
    # sifflement (2)
    write(m, 'sifflement1', hiss(1.8, 1.0), 'voix')
    write(m, 'sifflement2', hiss(0.2, 1.0, 0, 553374), 'voix')

    # capuchon : le capuchon de flammes se deploie (vraie torche qui s'embrase) + sifflement court
    write(m, 'capuchon', layer((0, ignite(-1), 0), (0.1, hiss(1.8, 0.6), -4)), 'charge')

    # morsure (2) : detente qui siffle, machoires qui claquent
    for v in range(2):
        x = layer((0, hiss([1.8, 3.4][v], 0.35), 0), (0.12, crunch(v + 2, -1), -3), (0.05, T('acide_swoop', 877978, 0.0, 0.3, 2), -10))
        write(m, f'morsure{v + 1}', x, 'attaque')

    # souffle (1,1 s) : jet de flammes continu (vrai lance-flammes)
    write(m, 'souffle', layer((0, T('feu3_flamethrower', 459884, 0.3, 1.2, 0, 0.02, 0.4), 0), (0, hiss(1.8, 0.4), -8)), 'attaque')

    # fouir : la terre s'ouvre (roche qui craque, eboulement) et il s'y enfonce en sifflant
    x = layer((0, crack(0), 0), (0.05, T('acide_sand_pour', 326304, 1.0, 0.9, 0, 0.05, 0.3), -4), (0.3, hiss(1.8, 0.6), -8))
    write(m, 'fouir', x, 'attaque')

    # grondement (1 s) : sous la cible, le sol gronde et la vapeur fuse (alerte)
    write(m, 'grondement', layer((0, swell(quake(1.0, -2), 0.4), 0), (0.4, steam(1.75, 0.6, 0, 569451), -8)), 'charge')

    # jaillir : il creve le sol (chute lourde + roche projetee + flammes) et siffle
    x = layer((0, dino(-2, 1.0), 0), (0, rubble(1.0, 0.8), -6), (0.05, blast(0, 0.8), -6), (0.3, hiss(1.8, 0.6), -8))
    write(m, 'jaillir', x, 'impact')

    # rampe (4) : ecailles qui glissent sur la pierre et le sable
    for v in range(4):
        x = T('acide_sand_pour', 437567, [1.4, 2.0, 3.2, 6.0][v], 0.45, -2, 0.08, 0.2)
        write(m, f'rampe{v + 1}', x, 'pas')

    # cri (2) : crachement de douleur (vrai feulement, vrai serpent)
    write(m, 'cri1', T('acide_hiss_throat', 874259, 0.0, 0.6, 0, 0.003, 0.2), 'voix')
    write(m, 'cri2', hiss(0.2, 0.6, 1, 553374), 'voix')

    # mort : long sifflement qui s'eteint en vapeur, le corps s'affaisse
    x = layer((0, hiss(1.8, 1.6, -1), 0), (0.6, steam(1.25, 1.2), -6), (0.9, T('acide2_body_fall', 417994, 0.2, 0.6, 0, 0.003, 0.25), -8))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : souffle du serpent et braises
    write(m, 'ambiance1', layer((0, hiss(3.4, 1.4, -1), 0), (0, campfire(16.0, 1.6), -6)), 'ambiance')
    write(m, 'ambiance2', layer((0, campfire(20.0, 2.0), 0), (0.5, hiss(0.2, 0.8, 0, 553374), -6)), 'ambiance')


# ------------------------------------------------------------------------------------------------ Molossard

def dog(g, sid, t, d, st=-1.0):
    return T(g, sid, t, d, st, 0.003, 0.15)


def molossard(rng):
    """Molosse de feu : vrais gros chiens (aboiements, grognements, gemissements), vraies flammes."""
    m = 'molossard'
    # aboiement (2) : vrais aboiements de gros chien
    write(m, 'aboiement1', dog('feu3_big_dog', 420449, 0.0, 0.8), 'voix')
    write(m, 'aboiement2', dog('desert_dog_bark', 483176, 0.4, 0.7), 'voix')

    # grognement (2) : vrais grognements graves
    write(m, 'grognement1', dog('desert_dog_growl', 829986, 0.0, 1.0, -1), 'voix')
    write(m, 'grognement2', dog('desert_dog_growl', 401820, 7.0, 1.0, -1), 'voix')

    # crocs (2) : claquement de machoires (vraies dents qui claquent) + grondement
    write(m, 'crocs1', layer((0, dog('desert_dog_snarl', 439535, 6.2, 0.45), 0), (0.08, crunch(0, -2), -2)), 'attaque')
    write(m, 'crocs2', layer((0, dog('desert_dog_growl', 829986, 0.0, 0.4), 0), (0.08, crunch(1, -2), -2)), 'attaque')

    # ruee : aboiement, pattes qui grattent, puis la charge
    x = layer((0, dog('feu3_big_dog', 420452, 0.0, 0.7), 0), (0.25, T('feu4_paws', 208654, 0.0, 1.0, -2, 0.01, 0.3), -4))
    write(m, 'ruee', x, 'attaque')

    # choc : gros impact (vraie chute lourde + flammes qui eclatent)
    write(m, 'choc', layer((0, T('acide2_body_fall', 504626, 0.0, 1.0, -2, 0.002, 0.4), 0), (0.03, fire_burst(2.0, 0.8), -6)), 'impact')

    # embrasement (a 0,4 s) : la criniere prend feu d'un coup, grondement enorme
    write(m, 'embrasement', layer((0, ignite(-2), 0), (0.1, dog('desert_dog_growl', 823544, 4.2, 1.0, -1), -3)), 'charge')

    # anneau : le mur de flammes part de lui (vraie grosse bouffee de flammes)
    write(m, 'anneau', layer((0, blast(-1, 1.2), 0), (0.1, flame_whoosh(0, -2, 0.8), -6)), 'impact')

    # pas (4) : vraies pattes de chien qui grattent le sol
    for v in range(4):
        write(m, f'pas{v + 1}', T('feu4_paws', 208654, [0.0, 0.33, 2.27, 3.0][v], 0.35, -2, 0.005, 0.1), 'pas')

    # cri (2) : glapissement (vrais gemissements de chien)
    write(m, 'cri1', dog('feu3_dog_whine', 752093, 2.8, 0.6), 'voix')
    write(m, 'cri2', dog('feu3_dog_whine', 276085, 0.4, 0.6), 'voix')

    # mort : long hurlement qui retombe, la flamme s'etouffe
    write(m, 'mort', layer((0, dog('feu3_dog_whine', 155322, 0.2, 1.8, -1), 0), (1.1, T('feu3_torch', 491178, 4.6, 1.0), -6)), 'mort')

    # ambiance (2) : grondement sourd et braises de la criniere
    write(m, 'ambiance1', layer((0, dog('desert_dog_growl', 401820, 5.8, 1.6, -1), 0), (0, campfire(2.0, 1.8), -8)), 'ambiance')
    write(m, 'ambiance2', layer((0, campfire(10.0, 2.0), 0), (0.4, dog('desert_dog_growl', 829986, 0.0, 1.0, -1), -6)), 'ambiance')


# ------------------------------------------------------------------------------------------------ Volcarion (boss)

def volcarion(rng):
    """Titan de lave au marteau : vrai volcan, vrais lions, vraies chutes de pierre, vraies explosions volcaniques."""
    m = 'volcarion'
    # eveil (3 s) : le volcan se rallume (vrai volcan qui gronde et crache), la lave bout, la flamme prend
    x = layer((0, swell(volcano(9.5, 3.0), 1.2), 0), (0.3, lava(3.0, 2.4), -6), (1.9, ignite(-3), -4))
    write(m, 'eveil', x, 'charge')

    # rugissement (2) : rugissement enorme (vrais lions)
    write(m, 'rugissement1', T('acide_lion', 469123, 0.0, 2.2, -1, 0.01, 0.6), 'voix')
    write(m, 'rugissement2', T('acide_tiger', 410343, 0.6, 2.2, -1, 0.01, 0.6), 'voix')

    # marteau : le marteau se leve (souffle lourd, pierre qui racle, effort)
    write(m, 'marteau', T('gob_heavy_whoosh', 877977, 0.3, 0.8, -3), 'attaque')

    # fracas (2) : impact enorme (chute tres lourde, beton qui eclate, eboulement, flammes)
    for v in range(2):
        x = layer((0, dino(-3 - v, 1.4), 0), (0, T('feu3_boulder', 522098, 0.0, 0.9, -2 - v, 0.002, 0.3), -3),
                  (0.05, rubble([1.0, 5.0][v], 1.0), -8), (0.05, fire_burst(2.0, 0.9, -1), -8))
        write(m, f'fracas{v + 1}', x, 'impact')

    # balayage : le marteau fend l'air en grand arc (vrai souffle lourd) dans un ronflement de flammes
    write(m, 'balayage', layer((0, T('acide_swoop', 575836, 0.3, 0.8, -5), 0), (0.2, campfire(4.0, 0.8), -8)), 'attaque')

    # meteores : il appelle le ciel (le volcan gronde et crache)
    write(m, 'meteores', layer((0, swell(volcano(11.0, 1.8), 0.8), 0), (0.2, quake(1.6, -3), -6)), 'charge')

    # meteore (3) : la boule tombe et explose (vraie boule de feu qui passe + vraie explosion volcanique)
    for v in range(3):
        x = layer((0, T('feu4_fireball', 522705, 0.7, 0.7, -v, 0.05, 0.1), -4),
                  (0.55, volcano([11.6, 12.8, 3.0][v], 1.2, -v * 0.5, [710561, 675740, 675740][v]), 0))
        write(m, f'meteore{v + 1}', x, 'impact')

    # coulee : la lave file sous terre (grondement qui avance, lave qui bout, flammes qui sortent)
    x = layer((0, quake(1.6, -3), 0), (0, lava(8.0, 1.6), -4), (0.6, flame_whoosh(3, -2, 0.8), -8))
    write(m, 'coulee', x, 'attaque')

    # poitrine : trois coups sourds sur la poitrine de pierre
    hits = [(t, T('feu4_chest', 832267, 0.0, 0.4, -4, 0.002, 0.2), g) for t, g in [(0, 0), (0.32, -1), (0.62, -2)]]
    write(m, 'poitrine', layer(*hits), 'attaque')

    # cataclysme : le coeur explose (double detonation volcanique, eboulement)
    x = layer((0, volcano(12.8, 1.6, 0, 675740), 0), (0.45, volcano(3.0, 1.8, -1, 675740), -2), (0.2, rubble(6.0, 1.8), -8))
    write(m, 'cataclysme', x, 'impact')

    # pas (4) : pas de titan (chute lourde amortie, gravier)
    for v in range(4):
        x = lowshelf(T('acide2_dirt_hit', 640204, 0.0, 0.5, [-4, -5, -3.5, -4.5][v], 0.002, 0.2), 100, 4)
        write(m, f'pas{v + 1}', x, 'pas')

    # cri (2) : grondement de douleur (vrais fauves)
    write(m, 'cri1', T('desert3_lion_growl', 270383, 0.0, 0.8, -1), 'voix')
    write(m, 'cri2', T('acide_tiger', 410343, 0.6, 0.8, -1), 'voix')

    # mort (3 s) : long rugissement qui s'eteint, la roche se fige, vapeur
    x = layer((0, T('acide_lion', 559600, 0.9, 2.4, -1.5, 0.01, 1.0), 0), (1.5, rubble(8.0, 1.4), -8), (1.8, steam(1.25, 1.2), -8))
    write(m, 'mort', x, 'mort')

    # ambiance (2) : le volcan gronde, la lave bout
    write(m, 'ambiance1', layer((0, volcano(2.0, 2.4), 0), (0, lava(12.0, 2.4), -6)), 'ambiance')
    write(m, 'ambiance2', layer((0, lava(14.0, 2.4, 0, 474850), 0), (0, volcano(20.0, 2.4), -4)), 'ambiance')


MOBS = {'feu': commun, 'djinnar': djinnar, 'magmasaure': magmasaure, 'corbrase': corbrase, 'serpyre': serpyre,
        'molossard': molossard, 'volcarion': volcarion}
