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


MOBS = {'veneflore': veneflore}

if __name__ == '__main__':
    for name in (sys.argv[1:] or MOBS):
        MOBS[name]()
        print('sons ecrits :', name)
