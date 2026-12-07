# -*- coding: utf-8 -*-
"""Musique de bande-annonce (29,6 s) composee pour le montage TikTok d'Aeloria, calee sur ses coupes.
Synthese pure numpy : ostinato de cordes, cuivres « braam », tambours de guerre, choeur, impacts, reverb.
usage : python compose.py sortie.wav"""
import sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve

SR = 44100
DUR = 29.6
N = int(SR * DUR)
BEAT = 0.4875
T0 = 0.38 - BEAT          # grille : les coupes tombent sur 0.38 + k*BEAT
rng = np.random.default_rng(7)
L = np.zeros(N); R = np.zeros(N)

def t_of(beat): return T0 + beat * BEAT
def hz(m): return 440.0 * 2 ** ((m - 69) / 12)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x)

def put(sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N: return
    if i < 0: sig = sig[-i:]; i = 0
    n = min(len(sig), N - i)
    l = np.cos((pan + 1) * np.pi / 4); r = np.sin((pan + 1) * np.pi / 4)
    L[i:i + n] += sig[:n] * gain * l * 1.414; R[i:i + n] += sig[:n] * gain * r * 1.414

def env(n, a, d, s_lvl=1.0, rel=None):
    e = np.ones(n) * s_lvl
    na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na)
    if rel:
        nr = min(n, int(rel * SR)); e[-nr:] *= np.linspace(1, 0, nr)
    if d: e *= np.exp(-np.arange(n) / (d * SR))
    return e

def saw(f, n, detune=0.0, phase=None):
    t = np.arange(n) / SR
    ph = rng.random() if phase is None else phase
    return 2 * ((f * (1 + detune) * t + ph) % 1) - 1

def supersaw(f, n, voices=5, spread=0.012):
    return sum(saw(f, n, (v - (voices - 1) / 2) * spread / voices) for v in range(voices)) / voices

# ---------------------------------------------------------------- instruments
def string_note(m, dur, vel=1.0, bright=2400):
    n = int(dur * SR)
    t = np.arange(n) / SR
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * t) * np.clip(t / .25, 0, 1)
    f = hz(m)
    ph = np.cumsum(f * vib) / SR
    x = sum((2 * ((ph * (1 + d) + rng.random()) % 1) - 1) for d in (-.006, 0, .007)) / 3
    x = lp(x, bright)
    return x * env(n, .012, dur * .55, rel=.03) * vel

def brass(ms, dur, vel=1.0, sweep=(300, 2600)):
    n = int(dur * SR)
    x = sum(supersaw(hz(m), n, 7, .02) for m in ms) / len(ms)
    # filtre qui s'ouvre (braam) : traite par blocs
    out = np.zeros(n); blk = 2048
    for i in range(0, n, blk):
        u = i / n
        fc = sweep[0] + (sweep[1] - sweep[0]) * min(1, u * 3) * (1 - .5 * u)
        out[i:i + blk] = lp(x[i:i + blk], fc)
    out = np.tanh(out * 2.2) / np.tanh(2.2)
    return out * env(n, .06, None, rel=min(.6, dur * .4)) * vel

def choir(ms, dur, vel=1.0):
    n = int(dur * SR)
    x = sum(supersaw(hz(m), n, 5, .015) for m in ms) / len(ms)
    v = bp(x, 500, 900, 2) * 1.2 + bp(x, 1000, 1400, 2) * .7 + bp(x, 2400, 3000, 2) * .25   # voyelle « ah »
    return v * 3.2 * env(n, .35, None, rel=.8) * vel

def pad(ms, dur, vel=1.0):
    n = int(dur * SR)
    x = sum(supersaw(hz(m), n, 5, .01) for m in ms) / len(ms)
    return lp(x, 1400) * env(n, .3, None, rel=.5) * vel

def kick(vel=1.0):
    n = int(.5 * SR); t = np.arange(n) / SR
    f = 42 + 110 * np.exp(-t * 28)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6)
    x += lp(rng.standard_normal(n), 3000) * np.exp(-t * 90) * .3
    return np.tanh(x * 1.6) * vel

def tom(pitch=90, vel=1.0, dec=5):
    n = int(.9 * SR); t = np.arange(n) / SR
    f = pitch * (1 + .6 * np.exp(-t * 18))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * dec)
    x += bp(rng.standard_normal(n), 150, 900) * np.exp(-t * 30) * .5
    return np.tanh(x * 1.4) * vel

def snare(vel=1.0):
    n = int(.4 * SR); t = np.arange(n) / SR
    x = bp(rng.standard_normal(n), 1200, 7000) * np.exp(-t * 16)
    x += np.sin(2 * np.pi * 190 * t) * np.exp(-t * 25) * .6
    return x * vel

def hat(vel=1.0):
    n = int(.08 * SR); t = np.arange(n) / SR
    return hp(rng.standard_normal(n), 7000) * np.exp(-t * 60) * vel

def crash(vel=1.0, dur=2.6):
    n = int(dur * SR); t = np.arange(n) / SR
    return hp(rng.standard_normal(n), 4500) * np.exp(-t * 1.6) * vel

def impact(vel=1.0):
    """Gros impact de bande-annonce : sub + bruit grave + queue."""
    n = int(3.5 * SR); t = np.arange(n) / SR
    f = 30 + 70 * np.exp(-t * 9)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.4)
    body = lp(rng.standard_normal(n), 600) * np.exp(-t * 5) * 1.2
    x = np.tanh((sub * 1.3 + body) * 1.5)
    return x * vel

def riser(dur, vel=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; u = t / dur
    noise = rng.standard_normal(n)
    out = np.zeros(n); blk = 1024
    for i in range(0, n, blk):
        fc = 400 + 9000 * (i / n) ** 2
        out[i:i + blk] = bp(noise[i:i + blk], fc * .6, min(fc * 1.4, 20000))
    f = 200 + 1400 * u ** 2
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * .25
    return (out + tone) * u ** 2.2 * vel

def whoosh_rev(dur, vel=1.0):
    """Souffle inverse (aspiration avant une coupe)."""
    return riser(dur, vel)[::1]

# ---------------------------------------------------------------- partition
# re mineur. accords par mesure (4 temps) : nom -> notes
CH = {'Dm': [50, 53, 57], 'Bb': [46, 50, 53], 'F': [41, 45, 48], 'C': [48, 52, 55], 'Gm': [43, 46, 50], 'A': [45, 49, 52]}
PROG = ['Dm', 'Bb', 'F', 'C', 'Dm', 'Bb', 'Gm', 'A', 'Dm', 'Bb', 'F', 'C', 'Dm', 'Gm', 'A', 'A']
DROP = 8.16; LIFT = 13.5; FULL2 = 16.45; UI = 21.77; LOGO = 25.3
TOTAL_BEATS = int((DUR - T0) / BEAT) + 1

def chord_at(b):
    return PROG[(b // 4) % len(PROG)]

for b in range(TOTAL_BEATS):
    t = t_of(b)
    if t < 0 or t >= DUR: continue
    ch = CH[chord_at(b)]
    sec = ('intro' if t < 3.79 else 'build' if t < DROP else 'full' if t < LIFT else 'lift' if t < FULL2 else 'full2' if t < UI else 'ui' if t < LOGO - .3 else 'end')
    # ---- ostinato de cordes en doubles croches (2 notes par temps en intro, 4 ensuite)
    if sec != 'end':
        sub = 2 if sec in ('intro',) else 4
        pat = [0, 2, 1, 2] if sub == 4 else [0, 2]
        for k in range(sub):
            if sec == 'build' and t + k * BEAT / sub > DROP - .25: break           # silence avant le drop
            if sec == 'ui' and t + k * BEAT / sub > LOGO - .35: break
            m = ch[pat[k % len(pat)]] + 12
            vel = (.4 if sec == 'intro' else .26 if sec == 'build' else .2 if sec == 'lift' else .3) * (1.15 if k == 0 else 1)
            put(string_note(m, BEAT / sub * .95, vel, 1800 if sec == 'intro' else 3200), t + k * BEAT / sub, pan=-.35)
            put(string_note(m + 12, BEAT / sub * .9, vel * .45, 3800), t + k * BEAT / sub + .004, pan=.35)
    # ---- basse
    if sec in ('build', 'full', 'full2', 'ui') and b % 2 == 0:
        if not (sec == 'build' and t > DROP - .3):
            put(lp(supersaw(hz(ch[0] - 12), int(BEAT * 1.9 * SR), 3, .008), 260) * env(int(BEAT * 1.9 * SR), .01, .9), t, .55)
    # ---- percussions
    if sec == 'intro' and b % 4 == 0:
        put(tom(70, .7, 3), t, .9)
    if sec == 'build':
        if t <= DROP - .3:
            put(tom(80, .55), t, .8, -.2)
            if b % 2: put(tom(110, .45), t + BEAT / 2, .7, .2)
            if t > 6.0: put(tom(130, .35), t + BEAT * .25, .6, .3); put(tom(130, .35), t + BEAT * .75, .6, -.3)
    if sec in ('full', 'full2'):
        put(kick(1.0), t, .9)
        if b % 2 == 1: put(snare(.8), t, .55)
        put(tom(75, .6), t + BEAT * .5, .6, -.25)
        if b % 4 == 3: put(tom(120, .5), t + BEAT * .75, .5, .25)
        for k in range(2): put(hat(.25), t + k * BEAT / 2 + BEAT / 4, .5, .4)
    if sec == 'lift':
        if b % 2 == 0: put(kick(.8), t, .8)
        if b % 4 == 2: put(snare(.6), t, .45)
    if sec == 'ui':
        put(kick(.9), t, .85)
        put(hat(.3), t + BEAT / 2, .5, .4)
        if b % 2: put(snare(.7), t, .5)

# ---- nappes, cuivres, choeur
for bar in range(TOTAL_BEATS // 4 + 1):
    t = t_of(bar * 4)
    if t >= DUR: break
    ch = CH[chord_at(bar * 4)]
    d = BEAT * 4
    if t < 3.79:
        put(pad([n - 12 for n in ch], d + .6, .7), max(t, 0)); put(choir([n for n in ch], d + .6, .35), max(t, 0))
    elif DROP <= t < LIFT or FULL2 <= t < UI:
        put(brass([n - 12 for n in ch] + [ch[0]], d * .95, .42), t, pan=0)
    if LIFT - .2 <= t < FULL2:
        put(choir([n + 12 for n in ch], d + .4, .55), t)
        put(pad([n - 12 for n in ch], d + .4, .4), t)

# drone grave pendant l'intro et la montee
put(lp(supersaw(hz(38), int(DROP * SR), 5, .01), 180) * env(int(DROP * SR), 1.2, None, rel=.2), 0, .35)
# braams et impacts sur les moments forts
for t, v in ((0.0, .75), (DROP, 1.0), (FULL2, .7), (LOGO, 1.0)):
    put(impact(v), t, .95)
    put(brass([26, 38, 45], 2.4, .7 * v, (200, 1800)), t, .9)
    put(crash(.5), t, .5)
# montees
put(riser(3.0, .35), DROP - 3.0 - .12)
put(riser(1.4, .25), LIFT - 1.4)
put(riser(1.4, .25), FULL2 - 1.4)
put(riser(2.6, .35), LOGO - 2.6 - .05)
# accents des cartes d'interface
for k in range(6):
    put(string_note(74 + [0, 3, 5, 7, 10, 12][k], .35, .25, 5000), UI + k * .49, pan=(-.4 if k % 2 else .4))
# fin : accord tenu en re majeur, choeur
put(choir([62, 66, 69, 74], DUR - LOGO, .7), LOGO)
put(pad([38, 50, 54, 57], DUR - LOGO, 1.0), LOGO)
put(brass([38, 50, 54, 57], DUR - LOGO, .35, (300, 1200)), LOGO + .1)
for k in range(4): put(tom(70, .6, 3), LOGO + 1.95 * (k + 1) * .5, .6)

# ---------------------------------------------------------------- reverb + master
def reverb(x, secs=2.2, mix=.22):
    n = int(secs * SR); t = np.arange(n) / SR
    ir = rng.standard_normal(n) * np.exp(-t * 3.2)
    ir = lp(ir, 6000); ir /= np.sqrt(np.sum(ir ** 2))
    return x + fftconvolve(x, ir)[:len(x)] * mix

L2, R2 = reverb(L), reverb(R * 1.0)
mx = np.stack([L2, R2], 1)
mx = hp(mx.T, 28).T
mx /= np.max(np.abs(mx)) + 1e-9
mx = np.tanh(mx * 1.6) / np.tanh(1.6)                 # compression douce
fade = int(.9 * SR); mx[-fade:] *= np.linspace(1, 0, fade)[:, None]
sf.write(sys.argv[1], (mx * .95).astype(np.float32), SR)
print('ok', sys.argv[1])
