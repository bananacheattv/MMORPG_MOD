# -*- coding: utf-8 -*-
"""Gobelins, 3e passe « sound designer senior » : cogneur, surineur, archer, chaman, artificier.

Ce qui sonnait faux avant : des voix de pack de jeu (canards, oies, « parole ») passees dans saturation et trémolo, des
clics disperses en rythme regulier (lus comme une boite a rythmes), des explosions et des arcs synthetiques. Ici chaque son
part de vraies prises CC0 (Freesound) : comediens qui jouent des gobelins (grognements, cris, ricanements), vrais cochons et
chimpanzes pour le grain animal, vrais couteaux lances et tranches, vrai arc, vraie glace, vrai tonnerre, vraie meche, vrais
petards et vraies explosions. Peu de couches (2 ou 3), peu de traitement, une seule voix a la fois.
Le chef de guerre (boss) : vraie voix de monstre (cochon infernal) doublee d'un vrai rugissement humain, vraie hache, vrai
cor de guerre, vraies fusees sifflantes pour les bombes qui tombent, vraie course sur la terre en cotte de mailles.
"""
import numpy as np
from scipy.ndimage import uniform_filter1d

from engine import env, glide, layer, lowshelf, lp, hp, space, swell, write
from fsbank import event, take
from pro_desert import BFH  # noqa: F401  (meme banque de chutes / chocs)


def voice(sid, t, d, st=0.0, g='gob_goblin'):
    """Une phrase de comedien « gobelin » (ou d'animal), juste coupee proprement."""
    return take(g, sid, t, d, st, 0.005, min(0.25, d / 3))


def growl(st=0.0, d=0.7):
    return voice(442817, 0.0, d, st)                        # « Goblin Growl » : grognement court


def scream(st=0.0, d=0.6):
    return voice(442816, 0.1, d, st)                        # « Goblin Scream » : cri bref


def yell(st=0.0, d=0.9):
    return voice(643655, 0.0, d, st)                        # « Goblin Yell » : cri de guerre


def wail(st=0.0, d=1.0):
    return voice(202100, 0.8, d, st)                        # « Goblin Scream » long : rale de mort


def swoop(t, st=0.0, d=0.55):
    return take('acide_swoop', 575836, t, d, st, 0.005, min(0.18, d / 3))


def fast(st=0.0, d=0.6):
    return take('acide_swoop', 877978, 0.0, d, st, 0.005, min(0.2, d / 3))


def body_fall(st=0.0):
    return take('acide2_body_fall', 417994, 0.2, 0.6, st, 0.003, 0.25)


def dirt(v, st=0.0):
    sid, t = [(319229, 0.2), (319222, 0.0)][v % 2]
    return take('acide2_dirt_hit', sid, t, 0.5, st, 0.002, 0.2)


def knock(st=0.0):
    return take('desert_arrow_hit', 364932, 3.25, 0.35, st, 0.001, 0.15)


# ------------------------------------------------------------------------------------------------ Gobelin cogneur

def gobelin_cogneur(rng):
    """Brute a massue : voix plus grave (grognements reels baisses de 2-3 demi-tons, vrai cochon pour le grain)."""
    m = 'gobelin_cogneur'
    # coup (le coup tombe a 0,55 s) : grognement d'effort, la massue fend l'air
    write(m, 'coup', layer((0, growl(-2), 0), (0.25, swoop(0.3, -4), -2)), 'attaque')

    # impact (2) : la massue frappe la terre (vraie pierre sur la terre + bois qui cogne + mottes)
    for v in range(2):
        x = layer((0, dirt(v, -2), 0), (0, knock(-4 - v), -4), (0.02, event('gob_debris', 593897, 0, 0.25, -2), -10))
        write(m, f'impact{v + 1}', x, 'impact')

    # tourbillon (tourne de 0,6 a 1,2 s) : cri de guerre, puis trois tours de massue (espaces irreguliers)
    x = layer((0, yell(-3), 0), (0.55, swoop(0.3, -4), -2), (0.8, swoop(2.7, -4), -4), (1.03, swoop(0.3, -5), -7))
    write(m, 'tourbillon', x, 'attaque')

    # bond (saut a 0,35 s) : cri qui part, souffle du saut
    write(m, 'bond', layer((0, wail(-3, 0.8), 0), (0.3, fast(-3), -6)), 'attaque')

    # atterrissage : gros corps qui retombe, la terre encaisse (vraie chute lourde + terre + roche)
    x = layer((0, take('acide2_heavy_impact', 457531, 2.85, 1.2, -3, 0.005, 0.3), 0), (0, dirt(1, -4), -3), (0.02, body_fall(-3), -4),
              (0, lp(take('acide2_earthquake', 524307, 0.9, 1.3, -3, 0.01, 0.6), 900), -8))
    write(m, 'atterrissage', x, 'impact', wet_db=-7)

    # cri (2), mort, ambiance
    write(m, 'cri1', growl(-3), 'voix')
    write(m, 'cri2', scream(-3), 'voix')
    write(m, 'mort', layer((0, env(wail(-3, 1.1), 0.005, 0.5, 0.6), 0), (0.75, body_fall(-3), -4), (0.78, dirt(0, -4), -10)), 'mort')
    write(m, 'ambiance1', voice(202095, 0.8, 1.3, -2), 'ambiance')                   # souffle lourd de la brute
    write(m, 'ambiance2', voice(581442, 3.1, 1.0, -2, 'gob_pig'), 'ambiance')        # grognements (vrai cochon, plus grave)


# ------------------------------------------------------------------------------------------------ Gobelin surineur

def gobelin_surineur(rng):
    """Assassin aux dagues : voix aigue et nerveuse, ricanements (vrai rire de creature, vrai chimpanze), vrais couteaux."""
    m = 'gobelin_surineur'
    # lancer (au lancer) : petit souffle d'effort, cinq dagues qui sifflent (vrais sifflements de projectile, plus aigus)
    fly = lambda sid, st: take('desert2_arrow_fly', sid, 0.0, 0.45, st, 0.005, 0.15)                     # noqa: E731
    x = layer((0, growl(2, 0.4), -8), (0.02, fly(789389, 2), 0), (0.09, fly(394186, 3), -3), (0.21, fly(855248, 2), -6))
    write(m, 'lancer', x, 'attaque')

    # impact (2) : la dague se plante (claquement sec dans le bois, plus aigu qu'une fleche)
    for v in range(2):
        write(m, f'impact{v + 1}', knock(3 - 2 * v), 'impact')

    # ruee : course eclair (vrai souffle rapide)
    write(m, 'ruee', swoop(0.3, 1), 'attaque')

    # entaille : deux lames qui tranchent (vrais couteaux)
    x = layer((0, take('gob_knife_slash', 573297, 0.15, 0.4, 0, 0.002, 0.15), 0), (0.14, take('gob_knife_slash', 766480, 0.25, 0.4, 0, 0.002, 0.15), -2))
    write(m, 'entaille', x, 'attaque')

    # fumee : la bombe fumigene eclate, la fumee s'etale en chuintant
    x = layer((0, take('gob_smoke', 332602, 0.0, 1.3, 0, 0.003, 0.4), 0), (0.15, env(take('gob_gas_hiss', 406089, 1.6, 1.3, 0, 0.1, 0.5), 0.1, 0.4, 0.8), -14))
    write(m, 'fumee', x, 'attaque')

    # surprise (dans le dos) : ricanement tout proche + dague tiree
    x = layer((0, voice(522114, 0.3, 0.8, 1, 'gob_imp_laugh'), 0), (0.0, take('gob_dagger_draw', 175953, 0.05, 0.45, 0, 0.002, 0.15), -8))
    write(m, 'surprise', x, 'voix', room=None)

    # cri (2), mort, ambiance (ricanements)
    write(m, 'cri1', scream(1, 0.5), 'voix')
    write(m, 'cri2', voice(868445, 2.6, 0.5, 1), 'voix')
    write(m, 'mort', layer((0, env(wail(1, 1.0), 0.005, 0.45, 0.5), 0), (0.6, body_fall(1), -6),
                           (0.65, take('gob_knife_throw', 472503, 0.05, 0.4, 0, 0.002, 0.15), -12)), 'mort')
    write(m, 'ambiance1', voice(400087, 3.6, 1.0, 1, 'gob_chimp'), 'ambiance')
    write(m, 'ambiance2', voice(202096, 0.6, 1.2, 1), 'ambiance')


# ------------------------------------------------------------------------------------------------ Gobelin archer

def gobelin_archer(rng):
    m = 'gobelin_archer'
    # bander : le bois de l'arc grince, la corde se tend (vrai arc)
    x = layer((0, swell(take('desert2_bow_draw', 490556, 0.2, 0.8, 0, 0.01, 0.2), 0.6), 0), (0.05, take('desert2_wood_creak', 618082, 0.0, 0.6, 1, 0.02, 0.2), -10))
    write(m, 'bander', x, 'charge')

    # tir (2) : vraie corde qui claque + vraie fleche qui part
    for v in range(2):
        rel = layer((0, take('desert2_arrow_thud', 536068, 0.0, 0.3, v, 0.001, 0.1), 0), (0, take('desert2_bow_shot', 384919, 0.0, 0.4, v, 0.001, 0.15), -4))
        x = layer((0, rel, 0), (0.03, take('desert2_arrow_fly', [789389, 394186][v], 0.0, 0.45, v, 0.005, 0.15), -6))
        write(m, f'tir{v + 1}', x, 'attaque')

    # impact (2) : la fleche se plante (vraie fleche dans le bois / la cible)
    for v in range(2):
        sid, t = [(675820, 3.8), (321799, 0.0)][v]
        write(m, f'impact{v + 1}', take('desert2_arrow_thud', sid, t, 0.4, 0, 0.001, 0.15), 'impact')

    # pluie (rejoue toutes les 0,15 s : les sifflements se chevauchent d'eux-memes) : une fleche qui siffle en tombant
    write(m, 'pluie', take('desert2_arrow_fly', 706676, 0.0, 0.6, -1, 0.005, 0.2), 'attaque')

    # saut (en arriere) : petit grognement d'effort, les habits fouettent l'air
    write(m, 'saut', layer((0, growl(1, 0.45), 0), (0.05, take('desert2_cloth_whoosh', 443466, 0.0, 0.5, 0, 0.005, 0.15), -6)), 'attaque')

    # entrave : la fleche part, la glace craque et se fige autour de la cible
    rel = layer((0, take('desert2_arrow_thud', 536068, 0.0, 0.3, 0, 0.001, 0.1), 0), (0, take('desert2_bow_shot', 384919, 0.0, 0.4, 0, 0.001, 0.15), -4))
    x = layer((0, rel, -3), (0.25, take('gob_ice_crack', 342546, 1.0, 0.9, 0, 0.002, 0.3), 0), (0.3, take('gob_ice_crack', 665084, 0.0, 0.8, 0, 0.002, 0.3), -6))
    write(m, 'entrave', x, 'attaque')

    # cri (2), mort, ambiance
    write(m, 'cri1', voice(442816, 0.6, 0.5, 0), 'voix')
    write(m, 'cri2', scream(0, 0.55), 'voix')
    write(m, 'mort', layer((0, env(wail(0, 1.0), 0.005, 0.45, 0.5), 0), (0.55, body_fall(0), -6), (0.6, src_wood(), -10)), 'mort')
    write(m, 'ambiance1', voice(868445, 2.6, 1.0, 0), 'ambiance')
    write(m, 'ambiance2', voice(202095, 3.6, 1.2, 0), 'ambiance')


def src_wood():
    from engine import src
    return src(BFH + 'bfh1_wood_hit_02.ogg')


# ------------------------------------------------------------------------------------------------ Gobelin chaman

def arc(t, d, st=0.0, sid=871766):
    """Vrai arc electrique (prise d'etincelles) ; jamais de bourdonnement de synthese."""
    return take('gob_arc', sid, t, d, st, 0.005, min(0.2, d / 3))


def gobelin_chaman(rng):
    m = 'gobelin_chaman'
    # incantation (2) : le chaman psalmodie (vrai chant, 2-3 demi-tons plus aigu : petite voix), le baton crepite de plus en plus
    for v in range(2):
        chant = take('desert_chant', 139666, [10.5, 0.5][v], 1.4, [3, 2][v], 0.1, 0.4)
        write(m, f'incantation{v + 1}', layer((0, chant, 0), (0.3, swell(arc(1.0, 1.0, 0, 396240), 0.8), -14)), 'charge')

    # eclair : la foudre tombe sur la zone marquee (vrai tonnerre tout proche, vraie etincelle avant)
    x = layer((0, take('gob_spark', 189630, 0.0, 0.2, 0, 0.001, 0.08), -4), (0.02, take('gob_lightning', 840628, 0.0, 1.7, 0, 0.002, 0.8), 0))
    write(m, 'eclair', x, 'impact', wet_db=-6)

    # totem : le pieu de bois est plante dans la terre, l'electricite monte dedans
    x = layer((0, knock(-3), 0), (0, dirt(1, -2), -4), (0.15, swell(hp(arc(6.0, 0.9), 1500), 0.7), -12))
    write(m, 'totem', x, 'attaque')

    # decharge (2) : arc electrique bref (vraies etincelles)
    # (les etincelles tres courtes, en rafale, sonnent « boite a rythmes » : une seule etincelle franche)
    write(m, 'decharge1', take('gob_spark', 643861, 0.0, 0.35, 0, 0.001, 0.1), 'impact')
    write(m, 'decharge2', arc(2.0, 0.35, 0, 396240), 'impact')

    # orbe : l'orbe part en crepitant
    write(m, 'orbe', env(arc(1.0, 0.9, 0, 396240), 0.02, 0.3, 0.4), 'attaque')

    # explosion : l'orbe eclate (claquement d'arc + vraie petite explosion)
    x = layer((0, take('gob_arc', 396240, 1.0, 0.3, 0, 0.001, 0.1), -3), (0.0, take('gob_explosion', 609588, 0.25, 0.9, 2, 0.001, 0.4), 0))
    write(m, 'explosion', x, 'impact')

    # cri (2), mort, ambiance (marmonnements)
    write(m, 'cri1', scream(0.5, 0.5), 'voix')
    write(m, 'cri2', voice(868445, 2.6, 0.5, 0.5), 'voix')
    write(m, 'mort', layer((0, env(voice(202100, 0.6, 1.3, 0), 0.005, 0.6, 0.6), 0), (0.95, body_fall(0), -10)), 'mort')
    write(m, 'ambiance1', lp(voice(868445, 2.6, 1.0, -1), 3500), 'ambiance')
    write(m, 'ambiance2', lp(voice(868445, 0.1, 1.2, 0), 3500), 'ambiance')


# ------------------------------------------------------------------------------------------------ Gobelin artificier

def fuse(t, d, st=0.0):
    return take('gob_fuse', 45650, t, d, st, 0.01, min(0.2, d / 3))


def gobelin_artificier(rng):
    m = 'gobelin_artificier'
    # meche : l'allumette craque, la meche crepite (vraie meche)
    write(m, 'meche', layer((0, take('gob_fuse', 237402, 0.0, 0.35, 0, 0.002, 0.15), -4), (0.1, fuse(1.0, 1.0), 0)), 'detail')

    # lancer (2) : souffle d'effort, la bombe part (la meche siffle en s'eloignant)
    for v in range(2):
        x = layer((0, growl(1.5 + v, 0.4), -2), (0.12, swoop([0.3, 2.7][v], 0, 0.5), -3), (0.18, env(fuse(2.0 + v, 0.5), 0.01, 0.05, 0.4), -12))
        write(m, f'lancer{v + 1}', x, 'attaque')

    # explosion (2) : vraie grosse explosion
    write(m, 'explosion1', take('gob_explosion', 165910, 0.5, 1.6, 0, 0.001, 0.7), 'impact', wet_db=-6)
    x = layer((0, take('gob_explosion', 446625, 0.9, 1.7, -2, 0.001, 0.7), 0), (0.05, take('gob_debris', 843339, 0.5, 1.0, 0, 0.005, 0.5), -10))
    write(m, 'explosion2', x, 'impact', wet_db=-6)

    # petard (2) : bombettes de la grappe (vrais petards)
    for v in range(2):
        write(m, f'petard{v + 1}', take('gob_firecracker', 752625, [4.6, 2.7][v], 0.6, 0, 0.001, 0.3), 'impact')

    # fiole : la fiole se brise, le liquide eclabousse et commence a fumer
    from pro_acide import splash
    x = layer((0, take('gob_bottle_break', 407431, 0.0, 0.6, 0, 0.001, 0.25), 0), (0.02, splash(1), -6),
              (0.25, env(take('gob_gas_hiss', 615667, 1.5, 0.6, 0, 0.05, 0.2), 0.08, 0.1, 0.4), -12))
    write(m, 'fiole', x, 'impact')

    # gaz : nuage corrosif qui s'etale en chuintant et bouillonne
    x = layer((0, swell(take('pallastre_hiss', 438641, 3.4, 1.8, 0, 0.1, 0.5), 0.3), 0), (0.15, take('pallastre_mud', 352904, 8.4, 1.6, 2, 0.2, 0.5), -8))
    write(m, 'gaz', x, 'boucle')

    # cri (2), mort (le gobelin tombe et sa derniere bombette eclate), ambiance (rire de fou : vrai chimpanze, vrai rire de creature)
    write(m, 'cri1', scream(1.5, 0.5), 'voix')
    write(m, 'cri2', voice(868445, 2.6, 0.5, 1.5), 'voix')
    write(m, 'mort', layer((0, env(wail(1, 1.0), 0.005, 0.45, 0.5), 0), (0.62, body_fall(1), -6),
                           (0.85, take('gob_firecracker', 140711, 0.0, 0.6, 0, 0.001, 0.3), -6)), 'mort')
    write(m, 'ambiance1', voice(400086, 3.75, 1.1, 0, 'gob_chimp'), 'ambiance')
    write(m, 'ambiance2', voice(522114, 0.9, 1.1, 1, 'gob_imp_laugh'), 'ambiance')


# ------------------------------------------------------------------------------------------------ Chef de guerre (boss)

def chef_voice(d=2.0, st=0.0):
    """Voix du chef : vrai rugissement de « cochon infernal » (comedien) double d'un vrai rugissement humain en dessous."""
    return layer((0, voice(607202, 0.0, d, st, 'gob2_ogre'), 0), (0, voice(265554, 0.0, d + 0.2, st - 1, 'gob2_war_cry'), -6))


def axe_cut(st=-2.0):
    return take('gob2_axe_chop', 712103, 0.0, 0.4, st, 0.001, 0.15)   # vraie hache qui mord


def falling_whistle(sid, r=0.8, rise=18.0):
    """Bombe qui tombe : vraie fusee sifflante (le sifflement descend tout seul), ralentie et qui GROSSIT en approchant."""
    x = take('gob2_whistle_fall', sid, 0.1, 0.85, 0, 0.01, 0.02)
    e = np.sqrt(uniform_filter1d(x ** 2, int(0.05 * 44100)))
    x = x / np.maximum(e, e.max() * 0.01) * e.max()                  # niveau rendu constant...
    x = glide(x, r, r)
    return x * 10 ** (-rise * (1 - np.linspace(0, 1, len(x)) ** (1 / 1.5)) / 20)   # ...puis crescendo


def gobelin_chef_de_guerre(rng):
    m = 'gobelin_chef_de_guerre'
    # rugissement (eveil, debut du fracas et de la charge) : le monstre et l'homme rugissent ensemble
    write(m, 'rugissement', chef_voice(2.0), 'voix')

    # hache (2) (le coup tombe a 0,6 s) : grognement d'effort, la lourde lame fend l'air
    write(m, 'hache1', layer((0, growl(-4, 0.6), 0), (0.3, swoop(0.3, -5, 0.6), -2)), 'attaque')
    write(m, 'hache2', layer((0, voice(342204, 0.6, 0.6, -2, 'acide_bear'), 0), (0.3, swoop(2.7, -5, 0.6), -2)), 'attaque')

    # impact (2) : la hache mord l'armure (vrai tintement d'acier) ou la chair (vraie hache + terre)
    write(m, 'impact1', layer((0, axe_cut(), 0), (0, take('desert2_sword_clash', 471095, 0.85, 0.5, -3, 0.002, 0.2), -10)), 'impact')
    write(m, 'impact2', layer((0, axe_cut(), 0), (0, dirt(0, -3), -10)), 'impact')

    # fracas : la hache fend le sol (vraie chute de dinosaure, grondement de terre, roche qui craque)
    x = layer((0, take('acide2_heavy_impact', 457531, 2.85, 1.5, -4, 0.005, 0.3), 0),
              (0, lp(take('acide2_earthquake', 524307, 0.9, 1.6, -4, 0.01, 0.6), 900), -3),
              (0, take('desert_stone_crack', 703247, 0.0, 0.6, 0, 0.005, 0.2), -4))
    write(m, 'fracas', x, 'impact')

    # eruption (2) : colonne de feu qui jaillit du sol (vraie explosion de flammes, deux passages)
    write(m, 'eruption1', take('desert3_fire_burst', 186932, 2.0, 1.0, 0, 0.003, 0.35), 'impact')
    write(m, 'eruption2', take('desert3_fire_burst', 186932, 2.0, 1.0, 1, 0.003, 0.35), 'impact')

    # charge (a 0,45 s) : course lourde sur la terre, cotte de mailles qui sonne
    run = take('gob3_run_dirt', 637549, 1.4, 1.2, -2, 0.01, 0.3)
    x = layer((0, run, 0), (0.1, take('gob3_chainmail', 384890, 0.0, 0.5, -2, 0.002, 0.15), -4),
              (0.42, take('gob3_chainmail', 384901, 0.0, 0.5, -2, 0.002, 0.15), -5))
    write(m, 'charge', x, 'attaque')

    # cor (souffle a 0,9 s) : vrai cor de guerre, en plein air
    write(m, 'cor', space(take('gob2_war_horn', 539956, 0.75, 2.4, -1, 0.05, 0.6), 'exterieur', -6), 'voix')

    # bombardement : ordre hurle (vrai cri d'homme des cavernes)
    write(m, 'bombardement', voice(884375, 0.6, 1.2, 0, 'gob3_man_roar'), 'voix')

    # sifflement (2) : bombe qui tombe (vol de 1,1 s)
    write(m, 'sifflement1', falling_whistle(186933), 'attaque')
    write(m, 'sifflement2', falling_whistle(140726), 'attaque')

    # bond : grognement d'effort, souffle du saut
    write(m, 'bond', layer((0, voice(607202, 1.4, 0.6, 0, 'gob2_ogre'), 0), (0.25, fast(-3), -6)), 'attaque')

    # atterrissage : le chef retombe de tout son poids (chute de dinosaure, corps tres lourd sur la terre, grondement)
    x = layer((0, take('acide2_heavy_impact', 457531, 2.85, 1.3, -3, 0.005, 0.3), 0),
              (0, take('acide2_dirt_hit', 504626, 0.0, 1.4, -2, 0.003, 0.4), -3),
              (0, lp(take('acide2_earthquake', 524307, 0.9, 1.4, -3, 0.01, 0.6), 900), -6))
    write(m, 'atterrissage', x, 'impact')

    # cri (2), mort, ambiance
    write(m, 'cri1', voice(607202, 1.4, 0.6, 0, 'gob2_ogre'), 'voix')
    write(m, 'cri2', voice(265554, 1.1, 0.7, -1, 'gob2_war_cry'), 'voix')
    # mort : dernier rugissement vaincu, le corps s'abat (a 0,9 s), la hache tombe sur la terre
    x = layer((0, voice(607202, 0.0, 2.1, 0, 'gob2_ogre'), 0), (0.9, take('acide2_dirt_hit', 504626, 0.0, 1.4, -2, 0.003, 0.4), -4),
              (0.98, take('gob3_metal_drop', 815415, 0.0, 1.0, -2, 0.002, 0.3), -6))
    write(m, 'mort', x, 'mort')
    write(m, 'ambiance1', voice(444445, 0.5, 2.0, 0, 'gob2_ogre'), 'ambiance')
    write(m, 'ambiance2', voice(444445, 2.25, 2.0, 0, 'gob2_ogre'), 'ambiance')


MOBS = {'gobelin_cogneur': gobelin_cogneur, 'gobelin_surineur': gobelin_surineur, 'gobelin_archer': gobelin_archer,
        'gobelin_chaman': gobelin_chaman, 'gobelin_artificier': gobelin_artificier,
        'gobelin_chef_de_guerre': gobelin_chef_de_guerre}
