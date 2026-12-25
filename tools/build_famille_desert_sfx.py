# -*- coding: utf-8 -*-
"""Sons de la famille des squelettes du desert, entierement synthetises (aucune source externe, aucun droit).
Signature commune : cliquetis d'os (impulsions resonantes), souffle de sable (bruit granuleux), voix d'ame (choeur
desaccorde, vibrato, souffle) ; un vocabulaire propre a chaque mob.

usage : python tools/build_famille_desert_sfx.py [commun|mob ...]      (sans argument : tout)
Sorties : OGG Vorbis mono dans assets/mmorpg/sounds/<mob>/ (et sounds/desert/ pour les sons communs)."""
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


# ------------------------------------------------------------------------------------------------ briques
def clack(rng, f0=None, gain=1.0, dry=False):
    """Choc d'os : impulsion seche + deux modes resonants courts (bois creux), pas de queue grave."""
    d = 0.09
    n = int(d * SR)
    f0 = f0 or rng.uniform(900, 1800)
    t = t_(d)
    click = hp(rng.standard_normal(n), 2500) * env(n, 0.0003, 0.004) * 1.2
    body = (np.sin(2 * np.pi * f0 * t) + 0.6 * np.sin(2 * np.pi * f0 * 2.37 * t + 1.0)) * env(n, 0.0005, 0.012 if dry else 0.022)
    return (click + body * 0.8) * gain


def rattle(rng, dur, rate0, rate1=None, gain=1.0, lo=700, hi=2000):
    """Cliquetis d'os : suite de chocs irreguliers (rate = chocs par seconde)."""
    n = int(dur * SR)
    rate1 = rate1 or rate0
    out = np.zeros(n)
    pos = rng.uniform(0, 0.01)
    while pos < dur:
        k = pos / dur
        out += mix(n, (pos, clack(rng, rng.uniform(lo, hi), gain * rng.uniform(0.35, 1.0), dry=rng.random() < 0.5)))
        pos += 1.0 / (rate0 + (rate1 - rate0) * k) * rng.uniform(0.4, 1.6)
    return out


def sand(rng, dur, gain=1.0, lo=600, hi=6000, grain=60):
    """Sable qui ruisselle / gicle : bruit filtre module par des grains fins."""
    n = int(dur * SR)
    grains = lp(np.abs(rng.standard_normal(n)) ** 2, grain) * 3
    return bp(rng.standard_normal(n), lo, hi) * grains * gain


def whoosh(rng, dur, f0=400, f1=2500, gain=1.0):
    """Deplacement d'air rapide : bruit dont la bande monte puis l'enveloppe retombe."""
    n = int(dur * SR)
    t = t_(dur)
    x = rng.standard_normal(n)
    out = np.zeros(n)
    seg = 8
    for i in range(seg):
        a, b = i * n // seg, (i + 1) * n // seg
        f = f0 * (f1 / f0) ** (i / (seg - 1))
        out[a:b] = bp(x, f * 0.7, min(f * 1.6, 15000))[a:b]
    return out * np.sin(np.pi * t / dur) ** 1.5 * gain


def ghost(rng, dur, f0, f1, voices=4, gain=1.0, breath=0.35, vib=5.5, formant=(600, 1800)):
    """Voix d'ame : choeur de sinus desaccordes (vibrato lent) qui glisse de f0 a f1, souffle filtre en formant."""
    t = t_(dur)
    n = len(t)
    curve = np.geomspace(f0, f1, n) if f0 > 0 and f1 > 0 else np.linspace(f0, f1, n)
    out = np.zeros(n)
    for v in range(voices):
        det = 1 + rng.uniform(-0.012, 0.012)
        ph = 2 * np.pi * np.cumsum(curve * det * (1 + 0.012 * np.sin(2 * np.pi * (vib + rng.uniform(-1, 1)) * t + rng.uniform(0, 6)))) / SR
        out += (np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.1 * np.sin(3 * ph)) / voices
    air = bp(rng.standard_normal(n), *formant) * breath
    return (out + air) * gain


def thump(rng, f0=90, d=0.25, gain=1.0):
    """Coup sourd au sol."""
    t = t_(d)
    f = f0 * np.exp(-t * 12) + f0 * 0.5
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.002, d / 4) * gain


def shape(x, a, r):
    return x * env(len(x), a, r)


# ------------------------------------------------------------------------------------------------ commun
def commun():
    rng = np.random.default_rng(101)
    m = 'desert'
    # effondrement (1,3 s) : le squelette s'ecroule en cascade d'os + sable + soupir d'ame qui s'eteint
    d = 1.3
    n = int(d * SR)
    t = t_(d)
    casc = rattle(rng, 0.9, 45, 8, gain=0.9) * np.exp(-t[:int(0.9 * SR)] * 2.5)
    save(m, 'effondrement', mix(n, (0, casc), (0.02, thump(rng, 80, 0.3, 0.6)), (0.05, sand(rng, 1.0, 0.25) * np.exp(-t[:SR] * 3)),
                                (0.1, shape(ghost(rng, 1.1, 520, 260, gain=0.25), 0.05, 0.4))), rng, wet=0.22)


# ------------------------------------------------------------------------------------------------ Chacalos
def chacalos():
    rng = np.random.default_rng(11)
    m = 'chacalos'
    # morsure (0,4 s, 2 variantes) : machoires qui claquent (double choc), craquement, glapissement d'ame bref
    for v in range(2):
        d = 0.4
        n = int(d * SR)
        snap = clack(rng, rng.uniform(1300, 1600), 1.0, dry=True)
        snap2 = clack(rng, rng.uniform(1700, 2000), 0.7, dry=True)
        crunch = hp(rng.standard_normal(int(0.08 * SR)), 1800) * env(int(0.08 * SR), 0.001, 0.02) * 0.8
        yip = shape(ghost(rng, 0.25, 900, 620, voices=3, gain=0.35, breath=0.2), 0.01, 0.08)
        save(m, f'morsure{v + 1}', mix(n, (0, snap), (0.025, snap2), (0.02, crunch), (0.05, yip)), rng, wet=0.1)
    # grognement (1,1 s) : grondement sec et rauque (cage thoracique qui vibre) + dents qui claquent
    d = 1.1
    n = int(d * SR)
    t = t_(d)
    g = growl(rng, d, 95, 120, formants=((500, 900), (1300, 2200)), gain=0.7, rough=0.8) * np.minimum(1, t / 0.15) * np.exp(-np.maximum(0, t - 0.8) * 8)
    save(m, 'grognement', mix(n, (0, g), (0, rattle(rng, d, 14, 30, gain=0.35, lo=1500, hi=2600))), rng)
    # bond (0,5 s) : detente (os qui craquent) + souffle d'air
    d = 0.5
    n = int(d * SR)
    save(m, 'bond', mix(n, (0, rattle(rng, 0.12, 60, gain=0.6)), (0.03, whoosh(rng, 0.42, 500, 3200, 0.8))), rng, wet=0.1)
    # atterrissage (0,7 s, 2 variantes) : coup sourd, gerbe de sable, os qui s'entrechoquent
    for v in range(2):
        d = 0.7
        n = int(d * SR)
        t = t_(0.6)
        save(m, f'atterrissage{v + 1}', mix(n, (0, thump(rng, rng.uniform(70, 95), 0.3, 1.0)), (0.005, sand(rng, 0.6, 0.5) * np.exp(-t * 6)),
                                            (0.01, rattle(rng, 0.25, 50, 10, gain=0.5))), rng, wet=0.15)
    # hurlement (2 s) : appel d'ame qui monte, tient en tremblant puis retombe ; vent sifflant ; cliquetis du corps
    d = 2.0
    n = int(d * SR)
    t = t_(d)
    rise = ghost(rng, 0.5, 300, 640, voices=5, gain=0.9, breath=0.3)
    hold = ghost(rng, 0.9, 640, 700, voices=6, gain=1.0, breath=0.35, vib=7)
    fall = ghost(rng, 0.6, 700, 380, voices=5, gain=0.9, breath=0.3)
    voice = mix(n, (0, shape(rise, 0.05, 2.0)), (0.48, hold), (1.36, shape(fall, 0.005, 0.25)))
    xf = np.convolve(voice, np.ones(400) / 400, mode='same')
    wind = bp(rng.standard_normal(n), 1800, 4200) * (0.08 + 0.12 * np.sin(np.pi * t / d)) * (1 + 0.5 * np.sin(2 * np.pi * 0.7 * t))
    save(m, 'hurlement', mix(n, (0, xf), (0, wind), (0.45, rattle(rng, 1.1, 25, gain=0.15, lo=1200, hi=2400))), rng, wet=0.35)
    # pas (0,12 s, 4 variantes) : griffes et os sur le sable
    for v in range(4):
        d = 0.12
        n = int(d * SR)
        save(m, f'pas{v + 1}', mix(n, (0, clack(rng, rng.uniform(1800, 2600), 0.6, dry=True)), (0.0, sand(rng, 0.1, 0.4, 1500, 7000) * env(int(0.1 * SR), 0.003, 0.03))),
             rng, wet=0.05)
    # cri (0,45 s, 2 variantes) : jappement d'ame aigu + os secoues
    for v in range(2):
        d = 0.45
        n = int(d * SR)
        yelp = shape(ghost(rng, 0.35, rng.uniform(950, 1100), rng.uniform(600, 700), voices=4, gain=0.8, breath=0.25), 0.005, 0.12)
        save(m, f'cri{v + 1}', mix(n, (0, yelp), (0.0, rattle(rng, 0.3, 40, 10, gain=0.5))), rng, wet=0.15)
    # mort (1,8 s) : long gemissement d'ame qui s'eteint, cliquetis qui ralentit
    d = 1.8
    n = int(d * SR)
    whine = shape(ghost(rng, 1.6, 720, 220, voices=5, gain=0.8, breath=0.3, vib=4), 0.02, 0.8)
    save(m, 'mort', mix(n, (0, whine), (0.1, rattle(rng, 1.2, 30, 4, gain=0.4))), rng, wet=0.3)
    # ambiance (1,4 s, 2 variantes) : halètement d'ame, souffle et petits claquements de dents
    for v in range(2):
        d = 1.4
        n = int(d * SR)
        t = t_(d)
        pant = bp(rng.standard_normal(n), 500, 1600) * (0.5 + 0.5 * np.sin(2 * np.pi * 3.2 * t - 1.5)) ** 3 * 0.5
        moan = shape(ghost(rng, 0.9, 420, 360, voices=3, gain=0.25, breath=0.15), 0.2, 0.4)
        save(m, f'ambiance{v + 1}', mix(n, (0, pant), (0.3, moan), (0.2 + 0.3 * v, rattle(rng, 0.3, 18, gain=0.3, lo=1600, hi=2600))), rng, wet=0.25)


ALL = {'commun': commun, 'chacalos': chacalos}

if __name__ == '__main__':
    for k in (sys.argv[1:] or list(ALL)):
        ALL[k]()
        print('ok', k)
