# -*- coding: utf-8 -*-
"""Sons de la famille du Pallastre, entierement synthetises (aucune source externe, aucun droit).
Reprend les briques de tools/build_pallastre_sfx.py (bulles, gresillement, grognement, cristal) pour garder la meme
signature sonore, avec un vocabulaire propre a chaque mob.

usage : python tools/build_famille_acide_sfx.py [mob ...]      (sans argument : tous)
Sorties : OGG Vorbis mono dans assets/mmorpg/sounds/<mob>/."""
import os
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_pallastre_sfx as b  # noqa: E402
from build_pallastre_sfx import SR, t_, bp, lp, hp, env, mix, bubble, gargle, sizzle, growl, chime, norm, fade, reverb  # noqa: E402

SOUNDS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'main', 'resources', 'assets', 'mmorpg', 'sounds')


def save(mob, name, x, rng, wet=0.15, peak=0.9):
    d = os.path.join(SOUNDS, mob)
    os.makedirs(d, exist_ok=True)
    x = norm(fade(reverb(x, rng, wet=wet)), peak)
    sf.write(os.path.join(d, name + '.ogg'), x.astype(np.float32), SR, format='OGG', subtype='VORBIS')


def rustle(rng, dur, density=1.0, lo=1800, hi=8000, gain=1.0):
    """Froissement vegetal : bruit aigu module par des grains irreguliers."""
    n = int(dur * SR)
    grains = lp(np.abs(rng.standard_normal(n)) ** 3, 35 * density) * 6
    return bp(rng.standard_normal(n), lo, hi) * grains * gain


def creak(rng, dur, r0, r1, lo=500, hi=1600, gain=1.0):
    """Grincement de bois / tige : train d'impulsions dont la cadence varie, filtre en formant."""
    n = int(dur * SR)
    rate = np.geomspace(r0, r1, n) * (1 + 0.15 * lp(rng.standard_normal(n), 8))
    ph = np.cumsum(rate) / SR
    pulses = (np.diff(np.floor(ph), prepend=0) > 0).astype(float) * rng.uniform(0.5, 1.0, n)
    return (bp(pulses, lo, hi, 2) * 6 + bp(pulses, lo * 2.3, hi * 2.3, 2) * 3) * gain


def thwip(rng, f0=None, gain=1.0):
    """Projection seche (graine) : souffle court + clic qui descend."""
    d = 0.12
    n = int(d * SR)
    f0 = f0 or rng.uniform(900, 1400)
    puff = bp(rng.standard_normal(n), 1200, 6000) * env(n, 0.002, 0.025)
    click = np.sin(2 * np.pi * np.cumsum(np.geomspace(f0, f0 * 0.4, n)) / SR) * env(n, 0.001, 0.02) * 0.7
    return (puff + click) * gain


def veneflore():
    rng = np.random.default_rng(7)
    m = 'veneflore'
    # graines (0,5 s) : 5 projections presque simultanees + bouffee d'air
    d = 0.5
    n = int(d * SR)
    parts = [(0.0 + k * 0.018 + rng.uniform(0, 0.01), thwip(rng, gain=rng.uniform(0.6, 1.0))) for k in range(5)]
    air = lp(rng.standard_normal(n), 2500) * env(n, 0.01, 0.08) * 0.5
    save(m, 'graines', mix(n, *parts, (0, air)), rng)
    # impact (0,35 s, 2 variantes) : petite eclaboussure + coque qui craque
    for v in range(2):
        d = 0.35
        n = int(d * SR)
        splat = lp(rng.standard_normal(n), 5000) * env(n, 0.002, 0.04)
        crack = hp(rng.standard_normal(n), 3000) * env(n, 0.0005, 0.008) * 1.5
        pops = sum(mix(n, (rng.uniform(0.01, 0.15), bubble(rng, rng.uniform(500, 1200), 0.025, 0.4))) for _ in range(3))
        save(m, f'impact{v + 1}', splat + crack + pops, rng, wet=0.1)
    # charge (1,2 s) : froissement qui monte, bourdonnement qui monte, gargouillis
    d = 1.2
    n = int(d * SR)
    t = t_(d)
    hum = np.sin(2 * np.pi * np.cumsum(np.geomspace(90, 240, n)) / SR) * (t / d) ** 1.5 * 0.45
    save(m, 'charge', mix(n, (0, rustle(rng, d, 1.5, gain=0.7) * (0.2 + (t / d) ** 2)), (0, hum), (0.1, gargle(rng, d - 0.1, 4, 26, 300, 900, 0.35))), rng)
    # spores (1,3 s) : eclatement feutre (coup grave + souffle qui se referme) + traine d'air
    d = 1.3
    n = int(d * SR)
    t = t_(d)
    thump = np.sin(2 * np.pi * np.cumsum(np.geomspace(110, 40, n)) / SR) * env(n, 0.003, 0.12)
    whoosh = rustle(rng, d, 3.0, 300, 5000, 1.0) * env(n, 0.01, 0.35) + lp(rng.standard_normal(n), 1200) * env(n, 0.005, 0.25) * 0.8
    hiss = bp(rng.standard_normal(n), 3000, 9000) * env(n, 0.15, 0.5) * 0.15
    save(m, 'spores', thump + whoosh + hiss, rng, wet=0.3)
    # racines (1,1 s) : craquement du sol, gravats, grondement, tintement de cristal
    d = 1.1
    n = int(d * SR)
    crack = (hp(rng.standard_normal(n), 800) * env(n, 0.0008, 0.03) * 1.6)
    debris = np.zeros(n)
    for _ in range(40):
        i = int(rng.uniform(0.01, 0.6) * SR)
        g = int(0.008 * SR)
        debris[i:i + g] += lp(rng.standard_normal(g), rng.uniform(1500, 4000)) * rng.uniform(0.2, 0.6) * np.exp(-(i / SR) / 0.3)
    rumble = lp(rng.standard_normal(n), 120) * env(n, 0.01, 0.4) * 3 + np.sin(2 * np.pi * np.cumsum(np.geomspace(70, 35, n)) / SR) * env(n, 0.005, 0.3)
    save(m, 'racines', mix(n, (0, crack), (0, debris), (0, rumble), (0.02, creak(rng, 0.5, 40, 15, gain=0.4) * env(int(0.5 * SR), 0.01, 0.2)),
                           (0.05, chime(rng, 0.8, 2600, 0.35))), rng, wet=0.2)
    # cri (0,55 s, 2 variantes) : cri aigu feuillu
    for v in range(2):
        d = 0.55
        n = int(d * SR)
        g = growl(rng, 0.4, 420 + 60 * v, 300, formants=((900, 1600), (2000, 3200)), gain=0.8, rough=0.6) * env(int(0.4 * SR), 0.01, 0.12)
        save(m, f'cri{v + 1}', mix(n, (0, g), (0, rustle(rng, 0.4, 2, gain=0.5) * env(int(0.4 * SR), 0.005, 0.12)), (0, chime(rng, 0.4, gain=0.2))), rng)
    # mort (1,8 s) : la tige grince et plie, froissement, soupir, cristal qui s'eteint
    d = 1.8
    n = int(d * SR)
    cr = creak(rng, 1.2, 12, 45, gain=0.8) * env(int(1.2 * SR), 0.05, 0.5)
    sigh = bp(rng.standard_normal(n), 400, 2200) * env(n, 0.4, 0.4) * 0.3
    save(m, 'mort', mix(n, (0, cr), (0.1, rustle(rng, 1.4, 1.2, gain=0.6) * env(int(1.4 * SR), 0.1, 0.5)), (0.5, sigh),
                        (0.9, b.growl(rng, 0.6, 160, 70, gain=0.4) * env(int(0.6 * SR), 0.05, 0.25)), (0, chime(rng, 1.2, 2000, 0.25))), rng, wet=0.25)
    # ambiance (1,6 s, 2 variantes) : froissement doux, souffle humide, bulles
    for v in range(2):
        d = 1.6
        n = int(d * SR)
        breath = bp(rng.standard_normal(n), 300, 1500) * np.sin(np.pi * t_(d) / d) ** 2 * 0.25
        save(m, f'ambiance{v + 1}', mix(n, (0, rustle(rng, d, 0.8, gain=0.35) * np.sin(np.pi * t_(d) / d)), (0, breath),
                                         (0.4, gargle(rng, 0.8, 3, 6, 250, 600, 0.25))), rng)


def flutter(rng, dur, r0, r1=None, gain=1.0, lo=150, hi=1100):
    """Battements d'ailes : bouffees d'air sourdes a la cadence r0 -> r1 (battements par seconde)."""
    r1 = r1 or r0
    n = int(dur * SR)
    out = np.zeros(n)
    pos = 0.0
    while pos < dur:
        k = pos / dur
        bl = int(0.05 * SR)
        beat = bp(rng.standard_normal(bl), lo, hi) * env(bl, 0.008, 0.018) * rng.uniform(0.7, 1.0)
        out += mix(n, (pos, beat))
        pos += 1.0 / (r0 + (r1 - r0) * k)
    return out * gain


def glitter(rng, dur, count, gain=1.0, lo=3000, hi=6500):
    """Scintillement : petits tintements aigus epars."""
    n = int(dur * SR)
    return sum(mix(n, (rng.uniform(0, dur * 0.8), chime(rng, rng.uniform(0.08, 0.25), rng.uniform(lo, hi), rng.uniform(0.2, 0.6)))) for _ in range(count)) * gain


def chitter(rng, dur, f0, f1, gain=1.0):
    """Stridulation aigue : voix nasale hachee par un trille rapide."""
    t = t_(dur)
    v = growl(rng, dur, f0, f1, formants=((1100, 1900), (2600, 3800)), gain=1.0, rough=0.3)
    trill = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * rng.uniform(28, 40) * t))
    return lp(v * trill, 7000) * gain


def ailestre():
    rng = np.random.default_rng(11)
    m = 'ailestre'
    # poudre (1,4 s) : fremissement qui monte + scintillement, puis grand battement souffle + pluie d'eclats
    d = 1.4
    n = int(d * SR)
    trem = flutter(rng, 0.62, 18, 34, 0.6) * np.linspace(0.4, 1.0, int(0.62 * SR))
    whoosh = lp(rng.standard_normal(int(0.6 * SR)), 1400) * env(int(0.6 * SR), 0.015, 0.15) * 1.6
    sweep = np.sin(2 * np.pi * np.cumsum(np.geomspace(260, 70, int(0.4 * SR))) / SR) * env(int(0.4 * SR), 0.005, 0.12) * 0.7
    save(m, 'poudre', mix(n, (0, trem), (0.1, glitter(rng, 0.55, 10, 0.4)), (0.62, whoosh), (0.62, sweep), (0.66, glitter(rng, 0.7, 26, 0.7))), rng, wet=0.25)
    # ecailles (0,45 s, 2 variantes) : souffle court + tintement de verre + transitoire aigu
    for v in range(2):
        d = 0.45
        n = int(d * SR)
        puff = bp(rng.standard_normal(n), 1500, 7000) * env(n, 0.003, 0.05) * 0.8
        tick = hp(rng.standard_normal(n), 5000) * env(n, 0.0005, 0.006)
        save(m, f'ecailles{v + 1}', mix(n, (0, puff), (0, tick), (0.01, chime(rng, 0.35, 3400 + 400 * v, 0.6))), rng)
    # impact (0,45 s, 2 variantes) : eclat de cristal
    for v in range(2):
        d = 0.45
        n = int(d * SR)
        click = hp(rng.standard_normal(n), 2500) * env(n, 0.0005, 0.01) * 1.2
        save(m, f'impact{v + 1}', mix(n, (0, click), (0, glitter(rng, 0.35, 7, 0.9, 2500, 6000)), (0, lp(rng.standard_normal(n), 3000) * env(n, 0.002, 0.03) * 0.5)), rng)
    # plongeon (1,8 s) : battements qui accelerent, sifflement du pique (montee puis chute), souffle
    d = 1.8
    n = int(d * SR)
    t = t_(0.7)
    whistle = np.sin(2 * np.pi * np.cumsum(np.concatenate([np.geomspace(700, 1500, len(t) // 2), np.geomspace(1500, 600, len(t) - len(t) // 2)])) / SR)
    whistle *= np.sin(np.pi * t / 0.7) ** 1.5 * 0.35
    air = bp(rng.standard_normal(len(t)), 600, 3500) * np.sin(np.pi * t / 0.7) ** 2 * 0.8
    save(m, 'plongeon', mix(n, (0, flutter(rng, 0.65, 8, 20, 0.8)), (0.6, whistle + air), (1.25, flutter(rng, 0.5, 9, 6, 0.7))), rng, wet=0.2)
    # cri (0,5 s, 2 variantes) : stridulation
    for v in range(2):
        d = 0.5
        n = int(d * SR)
        save(m, f'cri{v + 1}', mix(n, (0, chitter(rng, 0.35, 700 + 120 * v, 520) * env(int(0.35 * SR), 0.01, 0.12)), (0, flutter(rng, 0.3, 22, gain=0.4))), rng)
    # mort (1,7 s) : battements desordonnes qui ralentissent, stridulation qui retombe, eclats qui tombent
    d = 1.7
    n = int(d * SR)
    save(m, 'mort', mix(n, (0, flutter(rng, 1.1, 22, 4, 0.8) * np.linspace(1, 0.3, int(1.1 * SR))),
                        (0.05, chitter(rng, 0.7, 640, 260, 0.7) * env(int(0.7 * SR), 0.02, 0.3)), (0.5, glitter(rng, 1.0, 14, 0.4, 1800, 4200)),
                        (1.0, lp(rng.standard_normal(int(0.3 * SR)), 900) * env(int(0.3 * SR), 0.003, 0.06))), rng, wet=0.25)
    # ambiance (1,4 s, 2 variantes) : battements doux + scintillement leger
    for v in range(2):
        d = 1.4
        n = int(d * SR)
        save(m, f'ambiance{v + 1}', mix(n, (0, flutter(rng, d, 10 + 2 * v, gain=0.6) * np.sin(np.pi * t_(d) / d) ** 1.2),
                                         (0.3, glitter(rng, 0.9, 4, 0.2))), rng)


def buzzing(rng, dur, f0, f1=None, gain=1.0, rough=0.3):
    """Bourdonnement : dent de scie grave a vibrato rapide, filtree en formants (ailes vibrantes)."""
    f1 = f1 or f0
    t = t_(dur)
    f = np.geomspace(f0, f1, len(t)) * (1 + 0.04 * np.sin(2 * np.pi * 11 * t)) * (1 + rough * 0.03 * lp(rng.standard_normal(len(t)), 30))
    ph = np.cumsum(f) / SR
    saw = 2 * (ph % 1.0) - 1
    am = 1 + 0.35 * np.sin(2 * np.pi * rng.uniform(70, 90) * t)
    return (bp(saw, 250, 900) + 0.6 * bp(saw, 1200, 2600) + 0.3 * lp(saw, 220)) * am * gain


def bourdastre():
    rng = np.random.default_rng(23)
    m = 'bourdastre'
    # dard (1,1 s) : bourdonnement qui monte en tension, puis elan (souffle) et coup sec
    d = 1.1
    n = int(d * SR)
    tense = buzzing(rng, 0.55, 170, 300, 0.8) * np.linspace(0.5, 1.0, int(0.55 * SR))
    rush = bp(rng.standard_normal(int(0.25 * SR)), 800, 5000) * env(int(0.25 * SR), 0.01, 0.08)
    stab = hp(rng.standard_normal(int(0.05 * SR)), 2500) * env(int(0.05 * SR), 0.0005, 0.01) * 1.5
    save(m, 'dard', mix(n, (0, tense), (0.5, rush), (0.55, stab), (0.55, buzzing(rng, 0.5, 300, 200, 0.5) * env(int(0.5 * SR), 0.005, 0.2))), rng)
    # tir (0,25 s, 2 variantes) : dard projete, sifflement bref
    for v in range(2):
        d = 0.25
        n = int(d * SR)
        whiz = np.sin(2 * np.pi * np.cumsum(np.geomspace(2600 + 300 * v, 1400, n)) / SR) * env(n, 0.002, 0.04) * 0.4
        puff = bp(rng.standard_normal(n), 2000, 8000) * env(n, 0.001, 0.02)
        save(m, f'tir{v + 1}', whiz + puff, rng, wet=0.08)
    # impact (0,3 s, 2 variantes) : piqure (clic + petite eclaboussure)
    for v in range(2):
        d = 0.3
        n = int(d * SR)
        tick = hp(rng.standard_normal(n), 3000) * env(n, 0.0005, 0.006) * 1.4
        save(m, f'impact{v + 1}', tick + lp(rng.standard_normal(n), 4000) * env(n, 0.002, 0.03) * 0.6 + mix(n, (0.02, bubble(rng, 900, 0.02, 0.4))), rng, wet=0.1)
    # bombe (1,6 s) : bourdonnement force qui monte, gargouillis epais (le miel)
    d = 1.6
    n = int(d * SR)
    strain = buzzing(rng, 0.85, 150, 240, 0.9) * np.linspace(0.6, 1.0, int(0.85 * SR))
    save(m, 'bombe', mix(n, (0, strain), (0.15, gargle(rng, 0.65, 4, 14, 120, 320, 0.6)), (0.8, buzzing(rng, 0.8, 240, 180, 0.6) * env(int(0.8 * SR), 0.01, 0.3))), rng)
    # miel (1 s) : eclaboussure epaisse, succion collante, bulles graves
    d = 1.0
    n = int(d * SR)
    splat = lp(rng.standard_normal(n), 1800) * env(n, 0.003, 0.08) * 1.3
    thud = np.sin(2 * np.pi * np.cumsum(np.geomspace(140, 50, n)) / SR) * env(n, 0.002, 0.08)
    squelch = sum(mix(n, (rng.uniform(0.1, 0.6), lp(rng.standard_normal(int(0.06 * SR)), 900) * env(int(0.06 * SR), 0.01, 0.02) * 0.6)) for _ in range(5))
    save(m, 'miel', splat + thud + squelch + sum(mix(n, (rng.uniform(0.1, 0.8), bubble(rng, rng.uniform(110, 220), 0.1, 0.5))) for _ in range(4)), rng)
    # cri (0,4 s, 2 variantes) : bourdonnement aigu et saccade
    for v in range(2):
        d = 0.4
        n = int(d * SR)
        x = buzzing(rng, 0.3, 380 + 60 * v, 300, 1.0) * env(int(0.3 * SR), 0.005, 0.1) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 25 * t_(0.3))))
        save(m, f'cri{v + 1}', x, rng)
    # mort (1,4 s) : le bourdonnement s'essouffle et chute, chute au sol
    d = 1.4
    n = int(d * SR)
    die = buzzing(rng, 1.0, 240, 60, 1.0) * np.linspace(1, 0, int(1.0 * SR)) ** 1.3
    save(m, 'mort', mix(n, (0, die), (0.95, lp(rng.standard_normal(int(0.2 * SR)), 1200) * env(int(0.2 * SR), 0.002, 0.04)), (0.2, chime(rng, 0.9, 2200, 0.2))), rng, wet=0.2)
    # ambiance (1,5 s, 2 variantes) : bourdonnement qui passe (monte et descend)
    for v in range(2):
        d = 1.5
        n = int(d * SR)
        save(m, f'ambiance{v + 1}', buzzing(rng, d, 175 + 15 * v, 165, 0.7) * np.sin(np.pi * t_(d) / d) ** 1.5, rng)


def patter(rng, dur, rate, gain=1.0, lo=2500, hi=7000):
    """Cliquetis de pattes chitineuses : petits clics secs et irreguliers."""
    n = int(dur * SR)
    out = np.zeros(n)
    k = int(dur * rate)
    for _ in range(k):
        i = int(rng.uniform(0, max(1, n - 400)))
        m = int(rng.uniform(0.003, 0.008) * SR)
        out[i:i + m] += bp(rng.standard_normal(m), lo, hi) * env(m, 0.0003, 0.003) * rng.uniform(0.4, 1.0)
    return out * gain


def rumble(rng, dur, f0=45, f1=70, gain=1.0):
    """Grondement de terre remuee : bruit tres grave module + craquements."""
    n = int(dur * SR)
    base = lp(rng.standard_normal(n), 220, order=3) * 3.0
    am = 0.6 + 0.4 * np.sin(2 * np.pi * np.cumsum(np.linspace(f0, f1, n) / 10.0) / SR)
    crack = patter(rng, dur, 18, 0.5, 300, 1600)
    return (base * am + crack) * gain


def scolastre():
    rng = np.random.default_rng(31)
    m = 'scolastre'
    # morsure (1,1 s) : sifflement qui monte (il se dresse), cliquetis des pinces, claquement sec a 0,5 s
    d = 1.1
    n = int(d * SR)
    hiss = bp(rng.standard_normal(int(0.48 * SR)), 2500, 7000) * np.linspace(0.1, 0.7, int(0.48 * SR))
    snap = (hp(rng.standard_normal(int(0.04 * SR)), 1500) * env(int(0.04 * SR), 0.0003, 0.008) * 1.6
            + np.sin(2 * np.pi * np.cumsum(np.geomspace(420, 120, int(0.04 * SR))) / SR) * env(int(0.04 * SR), 0.0005, 0.02))
    save(m, 'morsure', mix(n, (0, hiss), (0.1, patter(rng, 0.35, 40, 0.8)), (0.5, snap), (0.52, patter(rng, 0.3, 30, 0.6, 600, 3000))), rng)
    # impact (0,35 s, 2 variantes) : crochets qui percent, petite giclee d'acide
    for v in range(2):
        d = 0.35
        n = int(d * SR)
        crunch = bp(rng.standard_normal(n), 800, 4000) * env(n, 0.001, 0.03) * 1.2
        save(m, f'impact{v + 1}', crunch + mix(n, (0.02, bubble(rng, 700 + 150 * v, 0.05, 0.5)), (0.05, sizzle(rng, 0.25, 600, 0.3))), rng, wet=0.1)
    # charge (0,8 s) : bourdonnement cristallin qui monte, cliquetis qui s'accelere (il s'enroule)
    d = 0.8
    n = int(d * SR)
    f = np.geomspace(300, 900, n)
    hum = (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.4 * np.sin(2 * np.pi * np.cumsum(f * 2.01) / SR)) * np.linspace(0.05, 0.4, n)
    save(m, 'charge', hum + patter(rng, d, 70, 0.6) * np.linspace(0.3, 1.0, n) + mix(n, (0, chime(rng, d, 1800, 0.2))), rng)
    # gerbe (0,8 s) : jet d'acide sous pression (souffle) et pluie de glaviots
    d = 0.8
    n = int(d * SR)
    blast = bp(rng.standard_normal(n), 600, 5000) * env(n, 0.003, 0.35) * 1.2
    gl = gargle(rng, 0.5, 10, 4, 200, 600, 0.6)
    save(m, 'gerbe', blast + mix(n, (0.0, gl), (0.05, sizzle(rng, 0.6, 900, 0.4))), rng)
    # eclabousse (0,4 s, 2 variantes) : glaviot qui s'ecrase et gresille
    for v in range(2):
        d = 0.4
        n = int(d * SR)
        splat = lp(rng.standard_normal(n), 2500) * env(n, 0.002, 0.04) * 1.1
        save(m, f'eclabousse{v + 1}', splat + mix(n, (0.03, sizzle(rng, 0.35, 700, 0.35)), (0.02, bubble(rng, 500 + 100 * v, 0.06, 0.4))), rng, wet=0.1)
    # fouir (2 s) : il gratte puis plonge (terre), grondement sous terre qui file
    d = 2.0
    n = int(d * SR)
    scrape = patter(rng, 0.9, 90, 1.0, 400, 2500) * np.linspace(0.4, 1.0, int(0.9 * SR))
    dig = rumble(rng, 1.4, gain=0.9) * env(int(1.4 * SR), 0.2, 0.4)
    save(m, 'fouir', mix(n, (0, scrape), (0.45, dig), (0.3, sizzle(rng, 0.6, 500, 0.2))), rng, wet=0.2)
    # surgir (1 s) : le sol eclate (craquement grave), terre projetee, sifflement
    d = 1.0
    n = int(d * SR)
    boom = np.sin(2 * np.pi * np.cumsum(np.geomspace(90, 35, n)) / SR) * env(n, 0.002, 0.25) * 1.2
    burst = lp(rng.standard_normal(n), 3000) * env(n, 0.001, 0.12) * 1.1
    save(m, 'surgir', boom + burst + mix(n, (0.02, patter(rng, 0.6, 60, 0.7, 300, 2000)), (0.05, bp(rng.standard_normal(int(0.5 * SR)), 2500, 7000) * env(int(0.5 * SR), 0.05, 0.3) * 0.5)), rng, wet=0.22)
    # cri (0,45 s, 2 variantes) : sifflement strident hache et cliquetis
    for v in range(2):
        d = 0.45
        n = int(d * SR)
        x = bp(rng.standard_normal(n), 3000 + 500 * v, 8000) * env(n, 0.005, 0.15) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 18 * t_(d))))
        save(m, f'cri{v + 1}', x + patter(rng, d, 50, 0.7), rng)
    # mort (1,8 s) : convulsions (cliquetis frenetiques), long sifflement qui s'eteint, carapace qui retombe
    d = 1.8
    n = int(d * SR)
    conv = patter(rng, 1.0, 140, 1.0, 600, 5000) * np.linspace(1.0, 0.2, int(1.0 * SR))
    sigh = bp(rng.standard_normal(int(1.3 * SR)), 2000, 6000) * np.linspace(0.6, 0, int(1.3 * SR)) ** 1.5
    thud = lp(rng.standard_normal(int(0.25 * SR)), 900) * env(int(0.25 * SR), 0.002, 0.05)
    save(m, 'mort', mix(n, (0, conv), (0.1, sigh), (1.1, thud), (0.3, chime(rng, 1.0, 1500, 0.15))), rng, wet=0.2)
    # ambiance (1,5 s, 2 variantes) : pattes qui crapahutent et petit cliquetis de mandibules
    for v in range(2):
        d = 1.5
        n = int(d * SR)
        save(m, f'ambiance{v + 1}', patter(rng, d, 45 + 10 * v, 0.8) * np.sin(np.pi * t_(d) / d) + mix(n, (0.6, patter(rng, 0.15, 120, 0.6, 1200, 4000))), rng)


MOBS = {'veneflore': veneflore, 'ailestre': ailestre, 'bourdastre': bourdastre, 'scolastre': scolastre}

if __name__ == '__main__':
    for name in (sys.argv[1:] or MOBS):
        MOBS[name]()
        print('sons ecrits :', name)
