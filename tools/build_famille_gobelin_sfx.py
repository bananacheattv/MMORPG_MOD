# -*- coding: utf-8 -*-
"""Sons de la famille des gobelins, entierement synthetises (aucune source externe, aucun droit).
Briques communes : voix de gobelin (grognement nasillard aigu, ricanement), souffle d'arme, choc sourd, eboulis.

usage : python tools/build_famille_gobelin_sfx.py [mob ...]      (sans argument : tous)
Sorties : OGG Vorbis mono dans assets/mmorpg/sounds/<mob>/. Dependances : numpy, scipy, soundfile."""
import os
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_pallastre_sfx import SR, t_, bp, lp, hp, env, mix, growl, norm, fade, reverb  # noqa: E402

SOUNDS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'main', 'resources', 'assets', 'mmorpg', 'sounds')


def save(mob, name, x, rng, wet=0.15, peak=0.9):
    d = os.path.join(SOUNDS, mob)
    os.makedirs(d, exist_ok=True)
    x = norm(fade(reverb(x, rng, wet=wet)), peak)
    sf.write(os.path.join(d, name + '.ogg'), x.astype(np.float32), SR, format='OGG', subtype='VORBIS')


def voice(rng, dur, f0, f1, gain=1.0, rough=0.6, nasal=1.0):
    """Voix de gobelin : grognement aigu et nasillard (formants hauts)."""
    v = growl(rng, dur, f0, f1, formants=((600, 1000), (1500 * nasal, 2400 * nasal)), gain=gain, rough=rough)
    n = len(v)
    return v * env(n, min(0.03, dur * 0.2), dur * 0.5)


def cackle(rng, dur, f0=320, rate=9.0, gain=1.0):
    """Ricanement : syllabes rapides qui montent et descendent."""
    n = int(dur * SR)
    out = np.zeros(n)
    k, t = 0, 0.0
    while t < dur - 0.06:
        d = 1.0 / rate * rng.uniform(0.8, 1.2)
        f = f0 * (1.25 if k % 2 == 0 else 1.0) * rng.uniform(0.95, 1.08) * (1 - 0.25 * t / dur)
        out += mix(n, (t, voice(rng, d * 0.85, f, f * 0.85, gain=1.0, rough=0.8)))
        t += d
        k += 1
    return out * gain


def whoosh(rng, dur, lo=300, hi=2400, gain=1.0, peak_at=0.5):
    """Souffle d'arme qui fend l'air (bruit filtre, enveloppe en cloche)."""
    n = int(dur * SR)
    t = np.arange(n) / n
    e = np.exp(-((t - peak_at) / 0.22) ** 2)
    sweep = bp(rng.standard_normal(n), lo, hi) * e
    return (sweep + 0.4 * lp(rng.standard_normal(n), lo) * e) * gain


def thud(rng, f0=70, dur=0.5, gain=1.0):
    """Choc sourd au sol : coup grave qui descend + claquement."""
    n = int(dur * SR)
    f = np.geomspace(f0 * 1.8, f0 * 0.6, n)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, dur * 0.25)
    crack = hp(rng.standard_normal(n), 1500) * env(n, 0.001, 0.02) * 0.8
    dust = lp(rng.standard_normal(n), 1200) * env(n, 0.005, dur * 0.3) * 0.5
    return (body * 1.4 + crack + dust) * gain


def rubble(rng, dur, count=14, gain=1.0):
    """Eboulis : petits cailloux qui retombent."""
    n = int(dur * SR)
    out = np.zeros(n)
    for _ in range(count):
        st = rng.uniform(0.0, dur * 0.85) ** 1.3
        m = int(0.03 * SR)
        c = bp(rng.standard_normal(m), rng.uniform(1500, 4500), 7000) * env(m, 0.0005, 0.008) * rng.uniform(0.3, 1.0)
        out += mix(n, (st, c))
    return out * gain


def wood_knock(rng, gain=1.0):
    """Bois creux qui cogne (massue)."""
    n = int(0.25 * SR)
    f = rng.uniform(180, 240)
    tone = (np.sin(2 * np.pi * f * t_(0.25)) + 0.5 * np.sin(2 * np.pi * f * 2.7 * t_(0.25))) * env(n, 0.001, 0.05)
    return (tone + bp(rng.standard_normal(n), 400, 2000) * env(n, 0.001, 0.02)) * gain


def gobelin_cogneur():
    rng = np.random.default_rng(11)
    m = 'gobelin_cogneur'
    # coup : grognement d'effort + souffle lourd de la massue
    d = 0.7
    n = int(d * SR)
    save(m, 'coup', mix(n, (0, voice(rng, 0.35, 230, 170, 0.8)), (0.1, whoosh(rng, 0.45, 150, 1400, 1.0, 0.75))), rng)
    # impact : choc de bois et de terre + cailloux (2 variantes)
    for v in range(2):
        d = 0.6
        n = int(d * SR)
        save(m, f'impact{v + 1}', mix(n, (0, thud(rng, rng.uniform(60, 80), 0.55)), (0, wood_knock(rng, 0.6)), (0.02, rubble(rng, 0.5, 10, 0.5))), rng, wet=0.12)
    # tourbillon : deux souffles circulaires + cri de guerre
    d = 1.0
    n = int(d * SR)
    save(m, 'tourbillon', mix(n, (0, whoosh(rng, 0.45, 250, 2200, 1.0)), (0.38, whoosh(rng, 0.45, 280, 2400, 1.0)),
                              (0.0, voice(rng, 0.7, 300, 380, 0.5, nasal=1.1))), rng)
    # bond : cri aigu qui monte + appel d'air
    d = 0.7
    n = int(d * SR)
    save(m, 'bond', mix(n, (0, voice(rng, 0.6, 260, 420, 1.0, rough=0.9)), (0.15, whoosh(rng, 0.5, 400, 3000, 0.5, 0.3))), rng)
    # atterrissage : gros boum + eboulis long + grondement
    d = 1.3
    n = int(d * SR)
    rumble = lp(rng.standard_normal(n), 120) * env(n, 0.01, 0.5) * 2.5
    save(m, 'atterrissage', mix(n, (0, thud(rng, 50, 0.9, 1.4)), (0, rumble), (0.03, rubble(rng, 1.2, 30, 0.8))), rng, wet=0.25)
    # cri (degats, 2 variantes), mort, ambiance (ricanements, grognements)
    for v in range(2):
        d = 0.35
        save(m, f'cri{v + 1}', voice(rng, d, rng.uniform(320, 380), rng.uniform(220, 260), 1.0, rough=0.9), rng)
    d = 1.2
    n = int(d * SR)
    save(m, 'mort', mix(n, (0, voice(rng, 0.9, 300, 120, 1.0, rough=1.0)), (0.75, thud(rng, 55, 0.45, 0.6))), rng)
    for v in range(2):
        d = 0.9
        n = int(d * SR)
        x = cackle(rng, 0.7, rng.uniform(260, 300), 8.5) if v == 0 else voice(rng, 0.8, 190, 150, 0.9, rough=0.7)
        save(m, f'ambiance{v + 1}', mix(n, (0, x)), rng)


MOBS = {'gobelin_cogneur': gobelin_cogneur}

if __name__ == '__main__':
    for k in (sys.argv[1:] or MOBS):
        MOBS[k]()
        print('sons', k)
