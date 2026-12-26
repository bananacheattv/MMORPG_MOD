# -*- coding: utf-8 -*-
"""Sons des competences du joueur (assets/mmorpg/sounds/competence/, evenements « competence.<nom> »).

Montage d'enregistrements reels CC0 (lames et chocs metalliques, roche qui eclate, vrais feux, glace, electricite, cloches,
cor de guerre, arcs...). Chaque son suit le geste de l'animation : elan (souffle), contact (transitoire sec), corps (matiere),
queue (debris, resonance). Les partitions (a quel tick chaque son part) sont dans SkillSounds.java.
"""
from desert import arrow_fly, arrow_hit, bow_release  # noqa: F401
from engine import (body, cut, env, glide, hit, hp, layer, lowshelf, lp, peak, region, reverse, sat, scatter, seg, semis,  # noqa: F401
                    speed, src, swell, transient, tremolo, write)
from gobelin import crackle, thunder, zap
import engine

M = 'competence'
MAXDUR = {'eclair': 2.2, 'rage': 2.2, 'teleport': 1.6, 'fracas_sol': 2.6, 'feu_explosion': 2.4, 'meteore_impact': 3.2, 'tempete': 3.0,
          'souffle_vital': 2.0, 'givre_lance': 1.4, 'vampire': 1.4, 'implosion': 1.9, 'meditation': 2.4, 'entrave': 1.0}
RPG = 'rpg-sound-pack/*/'
SWORD = '20-sword-sound-effects-attacks-and-clashes/*/'
BFH = '75-cc0-breaking-falling-hit-sfx/*/'
SFX = '100-cc0-sfx/*/'
STAFF = 'fire-staff-sound-effects/*Fire_Staff %d-Audio.wav'
RPGF = '80-cc0-rpg-sfx/*spell_fire_0%d.ogg'
MAGIC = 'magic-spell-sfx/*magical_%s.ogg'
SHIELD = '10-impactshield-blocks/*impact.%d.ogg'
BANG = '25-cc0-bang-firework-sfx/*/bang_%02d.ogg'
TINY = 'fantasy-sound-effects-tinysized-sfx/*/'


# ------------------------------------------------------------------------------------------------ briques

def swish(i, rate=1.0, f=180):
    return hp(speed(src('swishes-sound-pack/*swish-%d.wav' % (1 + i % 13)), rate), f)


def air(rng, dur=0.5, rise=False, f=250):
    w = hp(region('air-whoosh/*whoosh2_0.wav', rng.uniform(0.3, 3.0), dur), f)
    w = glide(w, 0.85, 1.2) if rise else glide(w, 1.2, 0.8)
    return env(w, 0.01, dur * 0.25, dur * 0.65)


def blade(i):
    """Lame qui touche : tranchant metallique sec."""
    return src(SWORD + 'sword.%d.ogg' % (1 + i % 10))


def clash(i):
    return src(SWORD + 'sword_clash.%d.ogg' % (1 + i % 10))


def thud(i, st=0.0, f=3000):
    """Coup sourd (poing / corps), passe-bas : le poids."""
    return lp(semis(seg('37-hitspunches/hit.mp3', i), st), f)


def rock_hit(i):
    return src(BFH + ['bfh1_rock_hit_01.ogg', 'bfh1_hit_03.ogg', 'bfh1_hit_08.ogg'][i % 3])


def rock_break(i):
    return src(BFH + 'bfh1_rock_breaking_0%d.ogg' % (1 + i % 3))


def rock_fall(i):
    return src(BFH + 'bfh1_rock_falling_0%d.ogg' % (1 + i % 6))


def pebbles(rng, dur, rate=14, g=-8, start=0.0):
    stones = [cut(semis(src('80-cc0-rpg-sfx/*item_stone_0%d.ogg' % k), rng.uniform(-3, 2)), 0, 0.2) for k in (2, 3, 4)]
    return scatter(rng, dur, stones, rate, g, start=start, accel=0.4)


def boom(i=0, st=0.0):
    """Explosion reelle, grave."""
    x = [src('chunky-explosion/*'), src('explosion-0/*explosion.wav'), src('synthesized-explosion/*.flac')][i % 3]
    return semis(x, st)


def bang(i, st=0.0):
    return semis(src(BANG % (1 + i % 10)), st)


def fire(i, st=0.0):
    return semis(src(RPGF % (1 + i % 7)), st)


def staff(i, st=0.0):
    return semis(src(STAFF % (1 + i % 22)), st)


def magic(i, st=0.0):
    names = ['1', '2_1', '3', '3_1', '4', '4_1', '5', '5_1', '6', '6_0', '7', '7_0']
    return semis(src(MAGIC % names[i % len(names)]), st)


def chime(i, st=0.0):
    return semis(src(SFX + 'bell_0%d.ogg' % (1 + i % 3)), st)


def chimes(dur, start=0.0):
    return env(region('wind-chimes/*wind_chimes_loop_1.ogg', start, dur), 0.05, dur * 0.4, dur * 0.5)


def bell():
    return src('pleasing-bell-sound-effect/*pleasing-bell.ogg')


def metal(i):
    return src(RPG + ['metal-ringing.wav', 'metal-small1.wav', 'metal-small2.wav', 'metal-small3.wav', 'chainmail1.wav', 'chainmail2.wav',
                      'armor-light.wav'][i % 7])


def shield_hit(i):
    return src(SHIELD % (1 + i % 10))


def rumble(dur, start=0.0):
    return env(lp(region('low-rumbling/*low-rumbling-176033.mp3', start, dur), 400), 0.08, dur * 0.4, dur * 0.5)


def wind(dur, start=0.0, f=3000):
    return env(lp(region('wind-whoosh-loop/*wind woosh loop.ogg', start, dur), f), 0.08, dur * 0.3, dur * 0.6)


def ice_break(i):
    return src('ice-breakingshattering/LedasLuzta*.ogg', i)


def tinkles(rng, n=8):
    return [cut(semis(src(SFX + 'glass_0%d.ogg' % (1 + k % 5)), rng.uniform(2, 7)), 0, 0.08, 0.0005, 0.04) for k in range(n)]


def holy_pad(dur, st=0.0):
    """Nappe lumineuse : soin reel etire, adouci."""
    x = speed(src('spell-sounds/*healing.ogg'), 0.8)
    return env(lp(semis(cut(x, 0, dur), st), 7000), 0.15, dur * 0.4, dur * 0.5)


def thump_low(i=0):
    """Basse d'impact (le corps du coup dans la poitrine)."""
    return lowshelf(lp(thud(i, -8), 900), 90, 6)


# ------------------------------------------------------------------------------------------------ armes

def armes(rng):
    for v in range(3):
        x = layer((0, swish(2 + v * 4, 1.05 + 0.08 * v), 0), (0.02, hp(speed(src(RPG + ['swing.wav', 'swing2.wav', 'swing3.wav'][v]), 1.1), 400), -6))
        write(M, f'souffle{v + 1}', x, 'detail')
    # arme lourde : souffle grave et long, frottement de l'air autour d'une masse
    x = layer((0, swish(5, 0.72, 90), 0), (0.0, lp(air(rng, 0.45, False, 120), 2500), -4), (0.05, cut(metal(6), 0, 0.25), -14))
    write(M, 'souffle_lourd', x, 'detail')
    # lame qui touche : tranchant + chair + petit metal
    x = layer((0, transient(blade(2), 1.2), 0), (0.0, thud(4, 2), -6), (0.01, cut(clash(3), 0, 0.2), -12))
    write(M, 'impact_lame', x, 'impact')
    # coup lourd : choc metal + corps + basse + petits debris
    x = layer((0, transient(clash(6), 1.5), -2), (0.0, thump_low(2), 0), (0.0, src('misc-sfx-pack/HeavyHit.ogg'), -4),
              (0.03, pebbles(rng, 0.35, 16, -14), 0))
    write(M, 'impact_lourd', x, 'impact')
    # vrille : quatre passages de lame de plus en plus rapides, sifflement continu qui monte, cliquetis d'armure
    parts = [(0, wind(1.1, 2.0, 2500), -10)]
    t = 0.0
    for k in range(5):
        parts.append((t, swish(k * 3 + 1, 1.0 + 0.1 * k), -1 - k * 0.5))
        t += 0.24 - 0.025 * k
    parts.append((0.05, scatter(rng, 0.9, [cut(metal(4 + k % 3), 0, 0.12) for k in range(3)], 6, -18), 0))
    write(M, 'vrille', layer(*parts), 'attaque')
    # fracas au sol : basse + roche qui eclate + cave qui gronde + gravats qui retombent
    x = layer((0, thump_low(5), 0), (0, transient(rock_hit(1), 1.5), -2), (0.02, boom(0, -6), -6), (0.04, rock_break(2), -4),
              (0.1, cut(src('cave-in/*cave_in_-_starninjas.ogg'), 0.0, 1.4), -8), (0.25, pebbles(rng, 1.0, 12, -10), 0),
              (0.05, rumble(1.3, 1.0), -6))
    write(M, 'fracas_sol', x, 'impact')


# ------------------------------------------------------------------------------------------------ guerrier

def guerrier(rng):
    # cri de guerre : cor de guerre grave + frappe de bouclier + armure qui tremble
    horn = cut(src('war-horns/war_horns.wav'), 0.0, 2.2, 0.01, 0.6)
    x = layer((0, lowshelf(horn, 150, 3), 0), (0.0, shield_hit(3), -6), (0.05, thump_low(7), -4), (0.1, cut(metal(4), 0, 0.5), -12))
    write(M, 'cor_guerre', x, 'voix')
    # rage : souffle de feu qui monte, battements graves (coeur), grondement
    beats = layer(*[(0.12 + k * 0.32, thump_low(10 + k), -2 - k) for k in range(4)])
    x = layer((0, beats, 0), (0.0, swell(staff(4, -5), 0.4), -6), (0.0, rumble(1.6, 3.0), -4), (0.2, lp(fire(2, -4), 3000), -9))
    write(M, 'rage', x, 'voix')
    # ruee : pas lourds qui accelerent + souffle d'air + armure
    steps = [lp(cut(src('50-rpg-sound-effects/*footstep0%d.ogg' % (1 + k % 8)), 0, 0.2), 4000) for k in range(8)]
    x = layer((0, scatter(rng, 0.6, steps, 9, -3, accel=1.8), 0), (0.0, air(rng, 0.7, True, 150), -3), (0.05, scatter(rng, 0.6, [metal(4), metal(5)], 5, -14), 0))
    write(M, 'ruee', x, 'attaque')
    # execution : hache qui tombe, os qui cede, coup sourd
    x = layer((0, transient(blade(7), 1.5), 0), (0.0, src(BFH + 'bfh1_breaking_02.ogg'), -6), (0.0, thump_low(12), 0),
              (0.01, cut(src('fleshy-bone-breaksnap-sfx/*'), 0, 0.5), -5))
    write(M, 'execution', x, 'impact')
    # second souffle : grande inspiration lumineuse (soin reel) + cloche douce
    x = layer((0, holy_pad(1.3, 2), 0), (0.05, src('magic-words-healing-sound-effect/health_restore.wav'), -4), (0.3, chime(1, 3), -14))
    write(M, 'souffle_vital', x, 'charge')
    # fureur divine : envol (souffle qui monte, ailes) puis impact sacre (boom + cloche + roche)
    x = layer((0, air(rng, 0.9, True, 120), 0), (0.05, cut(src('large-wings-flap/*', 0), 0, 0.6), -6), (0.2, swell(magic(4, 3), 0.3), -8))
    write(M, 'fureur_envol', x, 'charge')
    x = layer((0, thump_low(3), 0), (0, boom(1, -3), -2), (0.0, bell(), -6), (0.02, rock_break(0), -6), (0.2, pebbles(rng, 0.9, 12, -10), 0),
              (0.0, holy_pad(1.4, 4), -8))
    write(M, 'fureur_impact', x, 'impact')
    # frappe fragilisante : coup de lame + armure qui se fend (metal fele)
    x = layer((0, transient(blade(4), 1.2), 0), (0.02, semis(metal(0), -3), -5), (0.05, cut(src(BFH + 'bfh1_metal_hit_02.ogg'), 0, 0.4), -6))
    write(M, 'fragilise', x, 'impact')
    # impact vampirique : coup + aspiration sombre (energie drainee a l'envers)
    x = layer((0, transient(blade(9), 1.2), 0), (0.0, thud(6), -5), (0.05, speed(src('energy-drain/*'), 1.2), -4), (0.25, reverse(cut(magic(8, -5), 0, 0.5)), -9))
    write(M, 'vampire', x, 'impact')


# ------------------------------------------------------------------------------------------------ mage

def mage(rng):
    # incantation : energie qui se rassemble (scintillement qui monte)
    x = layer((0, swell(cut(magic(2, 2), 0, 0.6), 0.25), 0), (0.0, hp(air(rng, 0.5, True, 800), 1200), -10))
    write(M, 'incantation', x, 'detail')
    # boule de feu lancee : allumage + souffle de flamme qui part
    x = layer((0, src('flare-ignition/*ignition.flac'), -2), (0.0, staff(6), 0), (0.05, air(rng, 0.6, False, 200), -6))
    write(M, 'feu_lancer', x, 'attaque')
    # explosion de feu : boom + flamme qui s'embrase + braises
    x = layer((0, boom(0), 0), (0.0, transient(bang(3, -4), 1.2), -4), (0.03, src('catching-fire/flame.ogg'), -5), (0.1, crackle_fire(rng, 1.0), -10))
    write(M, 'feu_explosion', x, 'impact')
    # nova de givre : souffle glace + glace qui eclate tout autour + eclats
    x = layer((0, src('ice-spells/*coldsnap.wav'), -2), (0.05, ice_break(1), -3), (0.1, ice_break(3), -6), (0.1, scatter(rng, 0.8, tinkles(rng), 22, -10, accel=0.4), 0),
              (0.0, hp(wind(0.9, 4.0, 6000), 500), -10))
    write(M, 'givre_nova', x, 'impact')
    # lance de givre : sifflement + cristallisation
    x = layer((0, src('freeze-spell-0/freeze.wav'), -3), (0.05, hp(air(rng, 0.5, False, 600), 900), -4), (0.12, scatter(rng, 0.4, tinkles(rng), 16, -12), 0))
    write(M, 'givre_lance', x, 'attaque')
    # eclair en chaine : decharge + crepitement + tonnerre proche
    x = layer((0, zap(0), 0), (0.03, zap(1, 2), -3), (0.06, zap(3, -2), -5), (0.0, crackle(0.6), -8), (0.1, thunder(rng, 1.4), -4),
              (0.0, src('spell-sounds/*electricspell.ogg'), -6))
    write(M, 'eclair', x, 'attaque')
    # teleportation : aspiration puis claquement d'air
    x = layer((0, reverse(cut(src('teleport-spell/teleport.wav'), 0, 0.5)), -4), (0.25, src('spell-sounds/*teleport.ogg'), 0), (0.3, transient(thud(14, 6), 1.0), -8))
    write(M, 'teleport', x, 'attaque')
    # bouclier de mana : bourdonnement d'energie (sabre de lumiere adouci) + cristal
    hum = lp(cut(src('light-sabre-sounds/light_sabre1.mp3'), 0, 1.2), 3000)
    x = layer((0, swell(hum, 0.2), -2), (0.0, magic(6, 2), -4), (0.1, chime(2, 5), -12))
    write(M, 'mana_bouclier', x, 'charge')
    # appel du meteore : grondement du ciel qui grossit
    x = layer((0, swell(rumble(2.0, 6.0), 1.2), 0), (0.2, swell(lp(staff(10, -6), 2500), 1.0), -4), (0.0, swell(air(rng, 1.8, True, 80), 1.2), -6))
    write(M, 'meteore_appel', x, 'charge')
    # impact du meteore : enorme boom, roche, feu, gravats
    x = layer((0, thump_low(0), 0), (0.0, boom(0, -4), 0), (0.02, boom(2, -7), -4), (0.03, rock_break(1), -3), (0.1, src('catching-fire/flame.ogg'), -6),
              (0.2, pebbles(rng, 1.4, 14, -8), 0), (0.0, rumble(2.0, 8.0), -3))
    write(M, 'meteore_impact', x, 'impact')
    # souffle draconique : souffle de flamme continu, grave
    x = layer((0, staff(13, -3), 0), (0.1, staff(15, -5), -3), (0.0, swell(lp(air(rng, 1.4, False, 80), 1500), 0.2), -4), (0.2, crackle_fire(rng, 1.2), -8))
    write(M, 'souffle_dragon', x, 'attaque')
    # implosion : aspiration a l'envers puis boom etouffe
    x = layer((0, reverse(cut(boom(1), 0, 0.9)), -4), (0.75, lp(boom(2, -3), 1500), 0), (0.75, thump_low(9), -2))
    write(M, 'implosion', x, 'impact')
    # meditation : carillon lointain + souffle calme
    x = layer((0, chimes(2.4, 1.0), -2), (0.2, holy_pad(2.0, -2), -6), (0.0, lp(wind(2.4, 10.0, 1500), 1200), -14))
    write(M, 'meditation', x, 'ambiance')


def crackle_fire(rng, dur):
    return env(lp(region('fire-crackling/fire-1.ogg', rng.uniform(0.5, 4.0), dur), 6000), 0.05, dur * 0.4, dur * 0.5)


# ------------------------------------------------------------------------------------------------ archer

def archer(rng):
    # invocation (chimere) : tourbillon magique + grondement de bete lointain
    x = layer((0, swell(magic(10, -2), 0.3), 0), (0.1, src('portal-sound/porta.ogg'), -5), (0.4, lp(cut(src('cc0-deep-monster-roar/monster_roar.wav'), 0, 0.9), 2500), -10))
    write(M, 'invocation', x, 'charge')
    # arc bande : bois qui grince + corde
    x = layer((0, cut(src(TINY + 'quiver-leather-squeeze-01.wav'), 0, 0.4), -4), (0.05, speed(cut(src('80-cc0-rpg-sfx/*wood_05.ogg'), 0, 0.5), 0.7), -4),
              (0.0, cut(src(TINY + 'arrow-grab-from-quiver-01.wav'), 0, 0.3), -10))
    write(M, 'arc_tension', x, 'detail')
    x = layer((0, bow_release(rng, 0), 0), (0.03, arrow_fly(rng, False, 0.55), -6))
    write(M, 'arc_tir', x, 'attaque')
    write(M, 'fleche_impact', layer((0, arrow_hit(rng, 1), 0), (0, thud(16, 3), -8)), 'impact')
    # pluie de fleches : nuee de fleches qui sifflent
    whistles = [arrow_fly(rng, False, 0.4 + 0.1 * (k % 3)) for k in range(6)]
    x = layer((0, scatter(rng, 1.2, whistles, 10, -4, accel=0.6), 0), (0.4, scatter(rng, 1.0, [arrow_hit(rng, k) for k in range(3)], 8, -8), 0))
    write(M, 'pluie_fleches', x, 'attaque')
    # petite explosion (fleche explosive)
    x = layer((0, bang(1), 0), (0.0, lp(boom(1, 2), 3000), -6), (0.05, src('catching-fire/flame.ogg'), -9))
    write(M, 'explosion_petite', x, 'impact')
    # tempete divine : tonnerre + vent + cloche
    x = layer((0, thunder(rng, 2.0), 0), (0.0, wind(2.0, 6.0, 3000), -6), (0.3, zap(2, 1), -6), (0.05, bell(), -12))
    write(M, 'tempete', x, 'impact')
    # saut / esquive / pas leger : cuir + souffle + reception
    x = layer((0, cut(src(TINY + 'boots-leather-jump-01.wav'), 0, 0.4), 0), (0.0, air(rng, 0.45, True, 300), -4), (0.4, cut(src('jump-landing/Jump 2.wav'), 0, 0.3), -6))
    write(M, 'saut', x, 'detail')
    x = layer((0, swish(9, 1.25, 400), 0), (0.0, cut(src(RPG + 'cloth-heavy.wav'), 0, 0.35), -5), (0.02, cut(src(TINY + 'boots-leather-step-01.wav'), 0, 0.2), -8))
    write(M, 'esquive', x, 'detail')
    x = layer((0, hp(wind(1.0, 12.0, 6000), 900), 0), (0.1, chime(0, 7), -14), (0.0, cut(src(RPG + 'cloth.wav'), 0, 0.4), -8))
    write(M, 'pas_leger', x, 'detail')
    # tir entravant : fleche qui part + filet magique qui claque
    x = layer((0, magic(5, 3), -2), (0.05, cut(src(TINY + 'handcuffs-metal-lock-01.wav'), 0, 0.3), -4))
    write(M, 'entrave', x, 'attaque')
    # tir de recul : souffle d'air qui repousse
    x = layer((0, lp(thud(18, -3), 2000), 0), (0.0, air(rng, 0.5, False, 150), -2), (0.05, cut(src(RPG + 'cloth-heavy.wav'), 0, 0.3), -8))
    write(M, 'recul', x, 'attaque')


# ------------------------------------------------------------------------------------------------ paladin

def paladin(rng):
    # coup de bouclier : choc metal plat + corps + resonance
    x = layer((0, transient(shield_hit(1), 1.5), 0), (0.0, thump_low(20), -2), (0.02, cut(metal(0), 0, 0.6), -10))
    write(M, 'bouclier_choc', x, 'impact')
    # bouclier leve (garde partagee) : metal + bourdonnement protecteur + cloche
    x = layer((0, cut(metal(6), 0, 0.4), -2), (0.05, shield_hit(5), -8), (0.1, holy_pad(1.2, 3), -4), (0.2, chime(1, 4), -12))
    write(M, 'bouclier_leve', x, 'charge')
    # benediction (souffle du gardien) : cloche claire + soin + carillon
    x = layer((0, bell(), 0), (0.05, holy_pad(1.6, 0), -4), (0.2, chimes(1.4, 3.0), -10))
    write(M, 'benediction', x, 'charge')
    # forteresse : armure lourde qui se referme, pierre, basse
    x = layer((0, cut(metal(4), 0, 0.5), 0), (0.08, cut(metal(5), 0, 0.5), -3), (0.15, thump_low(22), 0), (0.15, rock_hit(2), -6), (0.2, rumble(1.0, 4.0), -8))
    write(M, 'forteresse', x, 'charge')
    # provocation : deux coups d'arme sur le bouclier + cor bref
    x = layer((0, transient(shield_hit(2), 1.3), 0), (0.32, transient(shield_hit(7), 1.3), 0), (0.1, cut(src('war-horns/war_horns.wav'), 0.0, 1.0, 0.01, 0.4), -10),
              (0.0, thump_low(24), -6))
    write(M, 'provocation', x, 'voix')
    # aura sacree : nappe montante + cloches
    x = layer((0, swell(holy_pad(1.8, 0), 0.6), 0), (0.3, bell(), -8), (0.0, chimes(1.8, 5.0), -10), (0.1, magic(7, 4), -10))
    write(M, 'aura_sacree', x, 'charge')
    # rempart du titan : coup de pied dans le sol, roche, grondement, metal
    x = layer((0, thump_low(1), 0), (0.0, boom(2, -6), -4), (0.02, rock_break(0), -4), (0.1, rumble(1.8, 12.0), -2), (0.1, cut(metal(4), 0, 0.6), -8),
              (0.3, pebbles(rng, 0.8, 10, -12), 0))
    write(M, 'titan', x, 'impact')
    # crochet du gardien : lancer + chaine qui file + croc qui mord
    chain = [cut(metal(4 + k % 2), 0, 0.12) for k in range(2)]
    x = layer((0, swish(11, 1.1), 0), (0.05, scatter(rng, 0.45, chain, 22, -6), 0), (0.45, transient(blade(5), 1.3), -2), (0.47, thud(26), -6))
    write(M, 'crochet', x, 'attaque')
    # jugement : coup sacre au sol (cloche + choc + lumiere)
    x = layer((0, thump_low(4), 0), (0.0, transient(clash(8), 1.3), -4), (0.0, bell(), -4), (0.02, rock_break(1), -6), (0.0, holy_pad(1.2, 5), -8),
              (0.2, pebbles(rng, 0.7, 12, -12), 0))
    write(M, 'jugement', x, 'impact')


def write(mob, name, x, cat, **kw):  # noqa: F811  (plafonne la duree puis ecrit)
    d = MAXDUR.get(name)
    if d:
        x = cut(x, 0, d, 0.0005, min(0.6, d * 0.3))
    return engine.write(mob, name, x, cat, **kw)


def tous(rng):
    for f in (armes, guerrier, mage, archer, paladin):
        f(rng)


MOBS = {'competence': tous}
