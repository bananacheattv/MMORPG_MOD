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


# ------------------------------------------------------------------------------------------------ Sablarcos
def creak(rng, dur, f0=140, f1=220, gain=1.0):
    """Grincement de l'arc d'os qu'on bande : train d'impulsions qui accelere, filtre en formant boise."""
    n = int(dur * SR)
    rate = np.geomspace(f0, f1, n) * (1 + 0.1 * lp(rng.standard_normal(n), 6))
    ph = np.cumsum(rate) / SR
    pulses = (np.diff(np.floor(ph), prepend=0) > 0).astype(float) * rng.uniform(0.4, 1.0, n)
    return (bp(pulses, 600, 1500) * 5 + bp(pulses, 1800, 3200) * 2) * gain


def twang(rng, f0=None, gain=1.0):
    """Corde qui claque : note grave qui retombe vite + harmoniques + choc sec."""
    d = 0.35
    t = t_(d)
    f0 = f0 or rng.uniform(150, 190)
    f = f0 * (1 + 0.25 * np.exp(-t * 60))
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3.01 * ph)) * np.exp(-t * 14)
    return (tone + clack(rng, 2200, 0.5, dry=True)[:len(t)] if False else tone) * gain + mix(len(t), (0, clack(rng, 2400, 0.5 * gain, dry=True)))


def whistle(rng, dur, f0, f1, gain=1.0):
    """Sifflement de fleche : bruit en bande etroite dont la frequence glisse."""
    n = int(dur * SR)
    x = rng.standard_normal(n)
    out = np.zeros(n)
    seg = 10
    for i in range(seg):
        a, b = i * n // seg, (i + 1) * n // seg
        f = f0 * (f1 / f0) ** (i / (seg - 1))
        out[a:b] = bp(x, f * 0.92, f * 1.08)[a:b]
    return out * np.sin(np.pi * t_(dur) / dur) * gain * 3


def thunk(rng, gain=1.0):
    """Fleche qui se plante : coup sourd court + vibration de la hampe."""
    d = 0.25
    t = t_(d)
    hit = thump(rng, rng.uniform(140, 200), 0.12, 0.8)
    vib = np.sin(2 * np.pi * rng.uniform(380, 460) * t) * np.exp(-t * 25) * (1 + np.sin(2 * np.pi * 38 * t)) * 0.3
    return mix(len(t), (0, hit), (0, vib), (0, sand(rng, 0.1, 0.3) * env(int(0.1 * SR), 0.002, 0.03))) * gain


def sablarcos():
    rng = np.random.default_rng(23)
    m = 'sablarcos'
    # bander (0,6 s) : l'arc d'os grince en se tendant, cliquetis du bras
    d = 0.6
    n = int(d * SR)
    t = t_(d)
    save(m, 'bander', mix(n, (0, creak(rng, d, 90, 260, 0.6) * (0.3 + t / d)), (0.0, rattle(rng, 0.2, 30, gain=0.3, lo=1400, hi=2400))), rng, wet=0.1)
    # tir (0,5 s, 2 variantes) : corde qui claque + sifflement qui s'eloigne
    for v in range(2):
        d = 0.5
        n = int(d * SR)
        save(m, f'tir{v + 1}', mix(n, (0, twang(rng)), (0.01, whistle(rng, 0.4, 2600, 1700, 0.5))), rng, wet=0.12)
    # impact (0,35 s, 2 variantes) : la fleche se plante / l'os se brise
    for v in range(2):
        d = 0.35
        n = int(d * SR)
        save(m, f'impact{v + 1}', mix(n, (0, thunk(rng)), (0.0, rattle(rng, 0.12, 60, gain=0.4, lo=1800, hi=3000))), rng, wet=0.1)
    # volee (1,0 s) : corde, puis trois sifflements qui montent et s'eteignent tres haut
    d = 1.0
    n = int(d * SR)
    parts = [(0, twang(rng, 140, 1.0))] + [(0.02 + 0.04 * k, whistle(rng, 0.9, 1200 + 200 * k, 3600 + 300 * k, 0.45)) for k in range(3)]
    save(m, 'volee', mix(n, *parts), rng, wet=0.2)
    # pluie (1,2 s) : sifflements qui descendent, puis une grele de fleches qui se plantent
    d = 1.2
    n = int(d * SR)
    parts = [(rng.uniform(0, 0.15), whistle(rng, 0.35, rng.uniform(3200, 3800), rng.uniform(1200, 1600), 0.3)) for _ in range(6)]
    parts += [(0.3 + rng.uniform(0, 0.35), thunk(rng, rng.uniform(0.5, 1.0))) for _ in range(12)]
    save(m, 'pluie', mix(n, *parts), rng, wet=0.18)
    # charge (1,3 s) : voix d'ame qui monte en tremblant, l'arc grince fort, souffle qui s'intensifie
    d = 1.3
    n = int(d * SR)
    t = t_(d)
    rise = ghost(rng, d, 300, 900, voices=5, gain=0.7, breath=0.3, vib=9) * (t / d) ** 1.2
    save(m, 'charge', mix(n, (0, rise), (0, creak(rng, d, 60, 200, 0.5)), (0, bp(rng.standard_normal(n), 2000, 6000) * (t / d) ** 2 * 0.15)), rng, wet=0.2)
    # percante (0,9 s) : claquement puissant, deflagration d'ame qui hurle et file
    d = 0.9
    n = int(d * SR)
    scream = shape(ghost(rng, 0.8, 1200, 500, voices=6, gain=0.8, breath=0.4), 0.003, 0.3)
    save(m, 'percante', mix(n, (0, twang(rng, 110, 1.2)), (0, thump(rng, 70, 0.3, 0.7)), (0.01, scream), (0.0, whoosh(rng, 0.7, 3000, 400, 0.7))), rng, wet=0.25)
    # sable (0,6 s) : coup de pied qui balaie le sable (souffle granuleux)
    d = 0.6
    n = int(d * SR)
    t = t_(0.5)
    save(m, 'sable', mix(n, (0, whoosh(rng, 0.35, 600, 2500, 0.6)), (0.05, sand(rng, 0.5, 0.9, 800, 7000) * np.exp(-t * 6))), rng, wet=0.1)
    # pas (0,14 s, 4 variantes) : pied d'os sur le sable
    for v in range(4):
        d = 0.14
        n = int(d * SR)
        save(m, f'pas{v + 1}', mix(n, (0, clack(rng, rng.uniform(1200, 1800), 0.5, dry=True)), (0.0, sand(rng, 0.12, 0.5, 900, 6000) * env(int(0.12 * SR), 0.004, 0.04))),
             rng, wet=0.05)
    # cri (0,5 s, 2 variantes) : rale d'ame bref + os qui s'entrechoquent
    for v in range(2):
        d = 0.5
        n = int(d * SR)
        save(m, f'cri{v + 1}', mix(n, (0, shape(ghost(rng, 0.4, rng.uniform(520, 600), rng.uniform(380, 420), voices=4, gain=0.7, breath=0.4), 0.005, 0.15)),
                                   (0, rattle(rng, 0.3, 45, 10, gain=0.6))), rng, wet=0.15)
    # mort (2,0 s) : soupir d'ame qui s'eteint, l'arc tombe, le corps s'effondre a genoux
    d = 2.0
    n = int(d * SR)
    save(m, 'mort', mix(n, (0, shape(ghost(rng, 1.4, 480, 200, voices=5, gain=0.7, breath=0.35, vib=3), 0.02, 0.7)), (0.45, thunk(rng, 0.7)),
                        (0.5, rattle(rng, 0.5, 30, 6, gain=0.5)), (1.2, rattle(rng, 0.6, 40, 5, gain=0.5))), rng, wet=0.3)
    # ambiance (1,5 s, 2 variantes) : vent dans l'echarpe, chuchotement d'ame, cliquetis
    for v in range(2):
        d = 1.5
        n = int(d * SR)
        t = t_(d)
        wind = bp(rng.standard_normal(n), 700, 2400) * (0.3 + 0.3 * np.sin(np.pi * t / d)) * 0.4
        save(m, f'ambiance{v + 1}', mix(n, (0, wind), (0.3, shape(ghost(rng, 0.8, 330 + 30 * v, 300, voices=3, gain=0.25, breath=0.3), 0.2, 0.4)),
                                        (0.5, rattle(rng, 0.25, 20, gain=0.3, lo=1500, hi=2500))), rng, wet=0.25)


# ------------------------------------------------------------------------------------------------ Scorpios
def gurgle(rng, dur, rate=18, f0=300, f1=900, gain=1.0):
    """Bouillonnement : bulles = petits chirps sinusoidaux montants a intervalles aleatoires."""
    n = int(dur * SR)
    out = np.zeros(n)
    t0 = 0.0
    while t0 < dur - 0.05:
        f = rng.uniform(f0, f1)
        d = rng.uniform(0.02, 0.05)
        t = t_(d)
        ch = np.sin(2 * np.pi * np.cumsum(f * (1 + 1.5 * t / d)) / SR) * np.sin(np.pi * t / d) ** 2
        i = int(t0 * SR)
        out[i:i + len(ch)] += ch[:n - i] * rng.uniform(0.4, 1.0)
        t0 += rng.exponential(1.0 / rate)
    return lp(out, 3000) * gain


def sizzle(rng, dur, gain=1.0, density=0.03):
    """Gresillement : crepitements aigus clairsemes sur un souffle filtre."""
    n = int(dur * SR)
    crack = (rng.random(n) < density / 10).astype(float) * rng.uniform(-1, 1, n)
    return (hp(crack, 3000) * 3 + bp(rng.standard_normal(n), 3000, 9000) * 0.12) * gain


def splat(rng, gain=1.0):
    """Ecrasement gluant : choc mou + bouillie de bulles."""
    d = 0.4
    n = int(d * SR)
    t = t_(d)
    hit = lp(rng.standard_normal(n), 900) * np.exp(-t * 30) * 1.5
    return mix(n, (0, hit), (0, thump(rng, 80, 0.15, 0.6)), (0.02, gurgle(rng, 0.35, 40, 250, 700, 0.5) * np.exp(-t_(0.35) * 6))) * gain


def scorpios():
    rng = np.random.default_rng(31)
    m = 'scorpios'
    # pinces (0,4 s, 2 variantes) : deux claquements d'os secs presque simultanes + frottement
    for v in range(2):
        d = 0.4
        n = int(d * SR)
        save(m, f'pinces{v + 1}', mix(n, (0, whoosh(rng, 0.12, 800, 2000, 0.3)), (0.08, clack(rng, rng.uniform(700, 900), 1.0, dry=True)),
                                     (0.095, clack(rng, rng.uniform(1000, 1300), 0.9, dry=True)), (0.1, rattle(rng, 0.15, 50, gain=0.3))), rng, wet=0.1)
    # dard (0,6 s) : fouet de queue (souffle qui monte) puis piqure seche et giclee
    d = 0.6
    n = int(d * SR)
    save(m, 'dard', mix(n, (0, whoosh(rng, 0.3, 400, 3000, 0.8)), (0.25, clack(rng, 2200, 1.0, dry=True)), (0.26, thump(rng, 120, 0.12, 0.5)),
                        (0.27, splat(rng, 0.4)), (0.0, rattle(rng, 0.3, 40, 70, gain=0.3, lo=1500, hi=3000))), rng, wet=0.12)
    # charge (1,0 s) : la glande bouillonne de plus en plus fort, souffle d'ame
    d = 1.0
    n = int(d * SR)
    t = t_(d)
    save(m, 'charge', mix(n, (0, gurgle(rng, d, 25, 250, 800, 0.9) * (0.3 + t / d)), (0, ghost(rng, d, 200, 420, voices=3, gain=0.3, breath=0.4) * (t / d))),
         rng, wet=0.15)
    # crachat (0,5 s) : expulsion gluante + sifflement du glob qui part
    d = 0.5
    n = int(d * SR)
    save(m, 'crachat', mix(n, (0, lp(rng.standard_normal(int(0.12 * SR)), 1800) * env(int(0.12 * SR), 0.004, 0.06) * 1.5),
                           (0.02, gurgle(rng, 0.15, 60, 300, 900, 0.6)), (0.05, whoosh(rng, 0.4, 1500, 600, 0.5))), rng, wet=0.12)
    # flaque (1,4 s) : eclaboussure puis gresillement et bulles qui decroissent
    d = 1.4
    n = int(d * SR)
    t = t_(1.2)
    save(m, 'flaque', mix(n, (0, splat(rng, 1.0)), (0.1, sizzle(rng, 1.2, 0.6) * np.exp(-t * 1.5)), (0.15, gurgle(rng, 1.2, 12, 200, 600, 0.5) * np.exp(-t * 1.2))),
         rng, wet=0.15)
    # tourbillon (1,0 s) : rotation rapide, souffle tournant (modulation), os qui cliquettent, sable
    d = 1.0
    n = int(d * SR)
    t = t_(d)
    w = whoosh(rng, d, 300, 1200, 1.0) * (0.6 + 0.4 * np.sin(2 * np.pi * 6 * t))
    save(m, 'tourbillon', mix(n, (0, w), (0, sand(rng, d, 0.4) * np.sin(np.pi * t / d)), (0.1, rattle(rng, 0.7, 35, 15, gain=0.5))), rng, wet=0.15)
    # pas (0,1 s, 4 variantes) : pointes d'os qui piquent le sable (2-3 tics rapides)
    for v in range(4):
        d = 0.12
        n = int(d * SR)
        parts = [(k * rng.uniform(0.018, 0.03), clack(rng, rng.uniform(1800, 2600), rng.uniform(0.3, 0.6), dry=True)) for k in range(3)]
        save(m, f'pas{v + 1}', mix(n, *parts), rng, wet=0.04)
    # cri (0,5 s, 2 variantes) : sifflement d'insecte (souffle aigu module) + cliquetis
    for v in range(2):
        d = 0.5
        n = int(d * SR)
        t = t_(d)
        hiss = bp(rng.standard_normal(n), 2500 + 500 * v, 6000) * (1 + 0.6 * np.sin(2 * np.pi * 30 * t)) * np.sin(np.pi * t / d) ** 0.5 * 0.6
        save(m, f'cri{v + 1}', mix(n, (0, hiss), (0, rattle(rng, 0.3, 60, 30, gain=0.5, lo=1500, hi=3000))), rng, wet=0.12)
    # mort (2,0 s) : long sifflement qui s'eteint, pattes qui cliquettent en se repliant, ame qui soupire
    d = 2.0
    n = int(d * SR)
    t = t_(1.0)
    hiss = bp(rng.standard_normal(int(1.0 * SR)), 1800, 5000) * np.exp(-t * 3) * 0.6
    save(m, 'mort', mix(n, (0, hiss), (0.2, rattle(rng, 0.8, 45, 8, gain=0.6)), (0.4, shape(ghost(rng, 1.3, 380, 160, voices=4, gain=0.5, breath=0.4), 0.05, 0.6)),
                        (1.1, thump(rng, 90, 0.2, 0.5)), (1.15, rattle(rng, 0.5, 30, 6, gain=0.4))), rng, wet=0.3)
    # ambiance (1,2 s, 2 variantes) : cliquetis de pinces au repos, glande qui gargouille doucement
    for v in range(2):
        d = 1.2
        n = int(d * SR)
        parts = [(rng.uniform(0, 0.8), clack(rng, rng.uniform(800, 1200), 0.35, dry=True)) for _ in range(3)]
        save(m, f'ambiance{v + 1}', mix(n, *parts, (0.2, gurgle(rng, 0.8, 8, 200, 500, 0.3))), rng, wet=0.2)


# ------------------------------------------------------------------------------------------------ Vautros
def flapw(rng, gain=1.0, d=0.35):
    """Battement d'aile : souffle grave qui enfle et retombe, claquement de lin, os qui grincent."""
    n = int(d * SR)
    t = t_(d)
    air = lp(rng.standard_normal(n), 700) * np.sin(np.pi * t / d) ** 2 * 1.4
    cloth = bp(rng.standard_normal(n), 1500, 4000) * np.exp(-((t - d * 0.45) / 0.03) ** 2) * 0.5
    return mix(n, (0, air + cloth), (d * 0.4, rattle(rng, 0.1, 50, gain=0.2, lo=1200, hi=2200))) * gain


def screech(rng, dur, f0, f1, gain=1.0):
    """Cri de rapace osseux : bruit rauque filtre sur une fondamentale qui chute + voix d'ame."""
    n = int(dur * SR)
    t = t_(dur)
    f = np.geomspace(f0, f1, n)
    ph = 2 * np.pi * np.cumsum(f) / SR
    buzz = np.sign(np.sin(ph)) * 0.3 + np.sin(2 * ph) * 0.3
    rough = bp(rng.standard_normal(n), 1800, 4500) * (0.6 + 0.4 * np.sin(2 * np.pi * 55 * t))
    x = bp(buzz, 600, 5000) + rough * 0.7
    return shape(x, 0.01, dur * 0.4) * gain


def vautros():
    rng = np.random.default_rng(41)
    m = 'vautros'
    for v in range(4):
        save(m, f'battement{v + 1}', flapw(rng, 1.0, rng.uniform(0.3, 0.42)), rng, wet=0.08)
    for v in range(2):
        d = 0.55
        n = int(d * SR)
        save(m, f'cri{v + 1}', mix(n, (0, screech(rng, 0.5, rng.uniform(1400, 1700), rng.uniform(700, 900), 0.9)),
                                   (0, rattle(rng, 0.25, 50, gain=0.3, lo=1500, hi=2600))), rng, wet=0.15)
    # appel (1,3 s) : long cri qui monte puis s'effondre, souffle d'ame dessous
    d = 1.3
    n = int(d * SR)
    save(m, 'appel', mix(n, (0, screech(rng, 0.5, 900, 1800, 0.8)), (0.45, screech(rng, 0.8, 1800, 600, 1.0)),
                         (0.2, shape(ghost(rng, 1.0, 300, 500, voices=5, gain=0.5, breath=0.4), 0.2, 0.4))), rng, wet=0.3)
    # plongeon (1,0 s) : sifflement de l'air qui monte, ailes plaquees qui vibrent
    d = 1.0
    n = int(d * SR)
    t = t_(d)
    hiss = bp(rng.standard_normal(n), 1500, 5000) * (t / d) ** 2 * 0.8
    save(m, 'plongeon', mix(n, (0, hiss), (0, whistle(rng, 0.9, 700, 2400, 0.6)), (0, whoosh(rng, 0.9, 300, 1200, 0.5) * (t[:int(0.9 * SR)] / d))),
         rng, wet=0.1)
    # serres (0,5 s) : choc lourd, griffes qui raclent, claquement d'os
    d = 0.5
    n = int(d * SR)
    scrape = bp(rng.standard_normal(int(0.2 * SR)), 2500, 7000) * env(int(0.2 * SR), 0.005, 0.12) * 0.6
    save(m, 'serres', mix(n, (0, thump(rng, 70, 0.3, 1.0)), (0, clack(rng, 1300, 0.9, dry=True)), (0.02, scrape), (0.05, rattle(rng, 0.2, 40, gain=0.4))),
         rng, wet=0.12)
    # plumes (0,8 s) : grand battement claque puis volee de sifflements
    d = 0.8
    n = int(d * SR)
    parts = [(0, flapw(rng, 1.2, 0.3))] + [(0.15 + 0.03 * k, whistle(rng, 0.5, rng.uniform(2400, 3000), rng.uniform(1400, 1800), 0.35)) for k in range(5)]
    save(m, 'plumes', mix(n, *parts), rng, wet=0.15)
    for v in range(2):
        d = 0.3
        n = int(d * SR)
        save(m, f'impact{v + 1}', mix(n, (0, thunk(rng, 0.8)), (0, clack(rng, rng.uniform(1800, 2400), 0.4, dry=True))), rng, wet=0.08)
    # tempete (2,0 s) : rugissement de vent qui enfle, sable qui crepite, souffle tournant
    d = 2.0
    n = int(d * SR)
    t = t_(d)
    roar = lp(rng.standard_normal(n), 500) * 1.2 + bp(rng.standard_normal(n), 600, 2000) * 0.5 * (1 + 0.5 * np.sin(2 * np.pi * 3 * t))
    envl = np.minimum(1.0, t / 0.3) * np.minimum(1.0, (d - t) / 0.6)
    save(m, 'tempete', mix(n, (0, roar * envl), (0, sand(rng, d, 0.6, 1500, 8000) * envl)), rng, wet=0.2)
    # mort (2,0 s) : cri qui s'etrangle, chute (sifflement), fracas d'os au sol
    d = 2.0
    n = int(d * SR)
    save(m, 'mort', mix(n, (0, screech(rng, 0.6, 1500, 500, 0.9)), (0.3, whoosh(rng, 0.5, 2000, 500, 0.5)), (0.8, thump(rng, 60, 0.35, 1.0)),
                        (0.82, rattle(rng, 0.7, 50, 6, gain=0.7)), (1.0, shape(ghost(rng, 0.9, 300, 150, voices=4, gain=0.4, breath=0.4), 0.05, 0.5))),
         rng, wet=0.3)
    for v in range(2):
        d = 1.5
        n = int(d * SR)
        save(m, f'ambiance{v + 1}', mix(n, (0.1, screech(rng, 0.35, 1100 + 100 * v, 800, 0.4)), (0.6, flapw(rng, 0.5)),
                                        (0.9, rattle(rng, 0.3, 25, gain=0.3, lo=1200, hi=2200))), rng, wet=0.35)


# ------------------------------------------------------------------------------------------------ Embaumos
def cloth(rng, dur, gain=1.0, f0=800, f1=3000):
    """Lin qui claque / se deroule : bruit filtre en rafales rapides."""
    n = int(dur * SR)
    t = t_(dur)
    flutter = 0.5 + 0.5 * np.sin(2 * np.pi * (18 + 10 * t / dur) * t) ** 2
    return bp(rng.standard_normal(n), f0, f1) * flutter * np.sin(np.pi * t / dur) * gain


def chant(rng, dur, notes, gain=1.0):
    """Psalmodie d'ame : voix fantome sur une suite de notes graves (bourdon + melisme)."""
    n = int(dur * SR)
    out = np.zeros(n)
    seg = dur / len(notes)
    for i, f in enumerate(notes):
        g = shape(ghost(rng, seg * 1.15, f, f * 1.02, voices=5, gain=1.0, breath=0.25, vib=4, formant=(500, 1200)), 0.05, seg * 0.4)
        j = int(i * seg * SR)
        out[j:j + len(g)] += g[:n - j]
    drone = np.sin(2 * np.pi * notes[0] / 2 * t_(dur)) * 0.25 * np.sin(np.pi * t_(dur) / dur)
    return (out + drone) * gain


def embaumos():
    rng = np.random.default_rng(53)
    m = 'embaumos'
    for v in range(2):
        d = 0.6
        n = int(d * SR)
        save(m, f'crosse{v + 1}', mix(n, (0, whoosh(rng, 0.3, 500, 1800, 0.8)), (0.22, clack(rng, rng.uniform(500, 700), 1.0, dry=False)),
                                      (0.22, thump(rng, 90, 0.2, 0.6)), (0.25, sand(rng, 0.25, 0.4))), rng, wet=0.12)
    d = 0.7
    n = int(d * SR)
    save(m, 'bandelettes', mix(n, (0, cloth(rng, 0.25, 0.6)), (0.2, cloth(rng, 0.45, 1.0, 1200, 5000)), (0.2, whistle(rng, 0.4, 1600, 900, 0.3))), rng, wet=0.12)
    d = 0.8
    n = int(d * SR)
    save(m, 'entrave', mix(n, (0, cloth(rng, 0.5, 0.9, 600, 2500)), (0.1, rattle(rng, 0.3, 40, gain=0.3)),
                           (0.05, shape(ghost(rng, 0.6, 250, 220, voices=3, gain=0.4, breath=0.4), 0.05, 0.3))), rng, wet=0.15)
    d = 0.6
    n = int(d * SR)
    save(m, 'jarre', mix(n, (0, whoosh(rng, 0.5, 700, 300, 0.7)), (0, gurgle(rng, 0.4, 15, 200, 500, 0.3))), rng, wet=0.12)
    d = 1.2
    n = int(d * SR)
    t = t_(1.0)
    shards = [(rng.uniform(0, 0.08), clack(rng, rng.uniform(2500, 4500), rng.uniform(0.3, 0.8), dry=True)) for _ in range(10)]
    hiss = bp(rng.standard_normal(int(1.0 * SR)), 300, 1500) * np.exp(-t * 2.5) * 0.6
    save(m, 'eclat', mix(n, (0, thump(rng, 140, 0.15, 0.6)), *shards, (0.05, hiss),
                         (0.1, shape(ghost(rng, 0.9, 200, 140, voices=4, gain=0.5, breath=0.5), 0.05, 0.5))), rng, wet=0.2)
    d = 2.2
    n = int(d * SR)
    save(m, 'rituel', mix(n, (0, chant(rng, 2.0, [146, 165, 146, 196, 175, 220], 0.8)), (1.1, whoosh(rng, 0.6, 300, 2500, 0.5))), rng, wet=0.35)
    d = 1.4
    n = int(d * SR)
    t = t_(1.2)
    shimmer = sum(np.sin(2 * np.pi * f * t) for f in (660, 880, 990, 1320)) * np.exp(-t * 2.2) * 0.15
    save(m, 'soin', mix(n, (0, shimmer), (0, shape(ghost(rng, 1.2, 440, 660, voices=5, gain=0.6, breath=0.2), 0.05, 0.6)),
                        (0.2, rattle(rng, 0.6, 30, 60, gain=0.35, lo=1200, hi=2600))), rng, wet=0.4)
    for v in range(4):
        d = 0.25
        n = int(d * SR)
        save(m, f'pas{v + 1}', mix(n, (0, clack(rng, rng.uniform(1000, 1500), 0.35, dry=True)), (0.0, cloth(rng, 0.2, 0.4, 400, 1800)),
                                   (0.0, sand(rng, 0.15, 0.3))), rng, wet=0.05)
    for v in range(2):
        d = 0.7
        n = int(d * SR)
        save(m, f'cri{v + 1}', mix(n, (0, shape(ghost(rng, 0.6, rng.uniform(260, 300), rng.uniform(180, 200), voices=4, gain=0.8, breath=0.45), 0.01, 0.3)),
                                   (0, rattle(rng, 0.3, 40, gain=0.4))), rng, wet=0.18)
    d = 2.4
    n = int(d * SR)
    save(m, 'mort', mix(n, (0, shape(ghost(rng, 1.8, 280, 110, voices=5, gain=0.8, breath=0.45, vib=3), 0.02, 1.0)), (0.3, cloth(rng, 0.8, 0.5, 400, 1500)),
                        (0.6, rattle(rng, 0.6, 35, 6, gain=0.5)), (1.3, thump(rng, 70, 0.3, 0.7)), (1.35, rattle(rng, 0.7, 30, 5, gain=0.5))), rng, wet=0.3)
    for v in range(2):
        d = 2.0
        n = int(d * SR)
        save(m, f'ambiance{v + 1}', mix(n, (0, chant(rng, 1.6, [130 + 10 * v, 146, 130 + 10 * v], 0.35)), (1.2, cloth(rng, 0.5, 0.3))), rng, wet=0.35)


# ------------------------------------------------------------------------------------------------ Pharaos (boss)
def royal_roar(rng, dur, f0, f1, gain=1.0):
    """Rugissement du roi : grondement grave rauque + choeur fantome + souffle de sable."""
    g = growl(rng, dur, f0, f1, formants=((250, 500), (700, 1100)), gain=1.0, rough=0.7)
    choir = shape(ghost(rng, dur, f0 * 2.2, f1 * 2.0, voices=6, gain=0.6, breath=0.4, vib=3, formant=(400, 1100)), 0.05, dur * 0.4)
    return (g + choir + 0.3 * sand(rng, dur, 0.6, 300, 3000)) * gain


def pharaos():
    rng = np.random.default_rng(71)
    m = 'pharaos'
    d = 2.6
    n = int(d * SR)
    save(m, 'rugissement', mix(n, (0, royal_roar(rng, 2.0, 70, 55, 1.0)), (0.1, rattle(rng, 1.2, 30, 10, gain=0.5)), (0.0, thump(rng, 50, 0.5, 0.7))), rng, wet=0.35)
    for v in range(2):
        d = 0.8
        n = int(d * SR)
        ring = sum(np.sin(2 * np.pi * f * t_(0.6)) for f in (1250 + 90 * v, 2010, 3320)) * np.exp(-t_(0.6) * 7) * 0.12
        save(m, f'khopesh{v + 1}', mix(n, (0, whoosh(rng, 0.4, 300, 2600, 1.0)), (0.24, ring), (0.22, clack(rng, 900, 0.5, dry=False)),
                                         (0.25, sand(rng, 0.3, 0.3))), rng, wet=0.15)
    d = 1.3
    n = int(d * SR)
    save(m, 'choc', mix(n, (0, thump(rng, 45, 0.6, 1.0)), (0, thump(rng, 90, 0.3, 0.6)), (0.02, sand(rng, 0.9, 0.8, 200, 4000)),
                        (0.05, rattle(rng, 0.6, 30, 5, gain=0.4))), rng, wet=0.3)
    d = 1.6
    n = int(d * SR)
    save(m, 'tourbillon', mix(n, *[(0.15 * k, whoosh(rng, 0.35, 500, 2200, 0.8)) for k in range(8)], (0, sand(rng, 1.4, 0.6, 400, 5000))), rng, wet=0.2)
    d = 1.4
    n = int(d * SR)
    save(m, 'cranes', mix(n, *[(0.15 * k, shape(ghost(rng, 0.9, 700 + 80 * k, 400, voices=3, gain=0.6, breath=0.5), 0.02, 0.4)) for k in range(3)],
                          (0, whistle(rng, 1.0, 1800, 900, 0.3))), rng, wet=0.3)
    d = 1.0
    n = int(d * SR)
    save(m, 'explosion', mix(n, (0, thump(rng, 110, 0.25, 0.8)), (0, whoosh(rng, 0.5, 3000, 400, 0.8)), (0.02, rattle(rng, 0.4, 40, 10, gain=0.5)),
                             (0.05, shape(ghost(rng, 0.6, 600, 200, voices=3, gain=0.4, breath=0.6), 0.01, 0.3))), rng, wet=0.25)
    d = 2.0
    n = int(d * SR)
    save(m, 'sables', mix(n, (0, sand(rng, 1.9, 1.0, 150, 2500, grain=120)), (0, lp(rng.standard_normal(int(1.9 * SR)), 180) * 0.6 * np.sin(np.pi * t_(1.9) / 1.9)),
                          (0.3, gurgle(rng, 1.2, 8, 120, 300, 0.3))), rng, wet=0.25)
    d = 0.8
    n = int(d * SR)
    save(m, 'obelisques', mix(n, (0, thump(rng, 70, 0.3, 0.8)), (0.02, clack(rng, 600, 0.9, dry=False)), (0.03, rattle(rng, 0.3, 50, 10, gain=0.6)),
                              (0.0, sand(rng, 0.5, 0.6, 300, 4000))), rng, wet=0.2)
    d = 2.4
    n = int(d * SR)
    save(m, 'reveil', mix(n, (0, chant(rng, 2.0, [110, 98, 110, 131], 0.8)), (1.2, sand(rng, 1.0, 0.8, 200, 3000)), (1.3, rattle(rng, 1.0, 40, 15, gain=0.6)),
                          (1.3, thump(rng, 55, 0.4, 0.6))), rng, wet=0.35)
    d = 2.6
    n = int(d * SR)
    t = t_(2.4)
    swell = sum(np.sin(2 * np.pi * f * t) for f in (220, 330, 440, 660)) * np.minimum(1, t / 1.2) * np.exp(-np.maximum(0, t - 1.3) * 3) * 0.12
    save(m, 'jugement', mix(n, (0, swell), (0, chant(rng, 2.2, [147, 196, 220, 294], 0.6)), (1.15, whoosh(rng, 0.8, 400, 4000, 0.6))), rng, wet=0.45)
    for v in range(2):
        d = 1.2
        n = int(d * SR)
        t = t_(1.0)
        zap = sum(np.sin(2 * np.pi * f * t) for f in (880 + 60 * v, 1320, 1760)) * np.exp(-t * 4) * 0.15
        save(m, f'rayon{v + 1}', mix(n, (0, whoosh(rng, 0.3, 4000, 600, 0.7)), (0.25, thump(rng, 80, 0.3, 0.8)), (0.25, zap),
                                     (0.25, sand(rng, 0.5, 0.5))), rng, wet=0.3)
    for v in range(4):
        d = 0.35
        n = int(d * SR)
        save(m, f'pas{v + 1}', mix(n, (0, thump(rng, rng.uniform(60, 80), 0.2, 0.8)), (0.0, clack(rng, rng.uniform(700, 1000), 0.4, dry=True)),
                                   (0.0, sand(rng, 0.25, 0.5))), rng, wet=0.08)
    for v in range(2):
        d = 0.9
        n = int(d * SR)
        save(m, f'cri{v + 1}', mix(n, (0, royal_roar(rng, 0.7, 95 + 10 * v, 70, 0.8)), (0, rattle(rng, 0.3, 40, gain=0.4))), rng, wet=0.2)
    d = 3.2
    n = int(d * SR)
    save(m, 'mort', mix(n, (0, royal_roar(rng, 1.6, 80, 40, 0.9)), (0.4, shape(ghost(rng, 2.2, 400, 120, voices=6, gain=0.6, breath=0.5, vib=3), 0.05, 1.2)),
                        (1.0, thump(rng, 60, 0.4, 0.7)), (1.1, rattle(rng, 1.0, 35, 5, gain=0.5)), (1.6, sand(rng, 1.4, 0.8, 200, 3000))), rng, wet=0.35)
    for v in range(2):
        d = 2.4
        n = int(d * SR)
        save(m, f'ambiance{v + 1}', mix(n, (0, chant(rng, 2.0, [98 + 8 * v, 110, 98 + 8 * v], 0.4)), (0.5, sand(rng, 1.4, 0.25, 200, 2000))), rng, wet=0.4)


ALL = {'commun': commun, 'chacalos': chacalos, 'sablarcos': sablarcos, 'scorpios': scorpios, 'vautros': vautros, 'embaumos': embaumos,
       'pharaos': pharaos}

if __name__ == '__main__':
    for k in (sys.argv[1:] or list(ALL)):
        ALL[k]()
        print('ok', k)
