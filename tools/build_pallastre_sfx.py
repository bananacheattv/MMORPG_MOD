# -*- coding: utf-8 -*-
"""Sons du Pallastre, entierement synthetises (aucune source externe, aucun droit) : un son par phase d'attaque.

  charge   : aspiration montante + gargouillis qui accelere (telegraphe du gros crachat)
  crachat  : jet humide court (3 variantes)
  impact   : eclaboussure + bulles (2 variantes)
  flaque   : gresillement d'acide (boucle de 2 s, rejouee pendant la vie de la flaque)
  bulle    : bulle qui eclate (4 variantes)
  mort     : grognement grave qui retombe + gargouillis
  cri      : grognement court + tintement de cristal (degats, 2 variantes)
  ambiance : ronronnement mineral (2 variantes)

OGG Vorbis mono dans assets/mmorpg/sounds/pallastre/. Dependances : numpy, scipy, soundfile.
usage : python tools/build_pallastre_sfx.py"""
import os

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt

SR = 44100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'main', 'resources', 'assets', 'mmorpg', 'sounds', 'pallastre')


def t_(d):
    return np.arange(int(d * SR)) / SR


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], 'bandpass', fs=SR, output='sos'), x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, 'lowpass', fs=SR, output='sos'), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, 'highpass', fs=SR, output='sos'), x)


def env(n, a, r, sustain=None):
    """Enveloppe attaque lineaire / declin exponentiel (a, r en secondes)."""
    t = np.arange(n) / SR
    e = np.minimum(1.0, t / max(a, 1e-4))
    return e * np.exp(-np.maximum(0, t - a) / max(r, 1e-4))


def fade(x, a=0.003, r=0.03):
    x = x.copy()
    na, nr = int(a * SR), int(r * SR)
    x[:na] *= np.linspace(0, 1, na)
    x[len(x) - nr:] *= np.linspace(1, 0, nr)
    return x


def mix(n, *parts):
    out = np.zeros(n)
    for start, x in parts:
        i = int(start * SR)
        if i >= n:
            continue
        m = min(len(x), n - i)
        out[i:i + m] += x[:m]
    return out


def reverb(x, rng, size=0.35, wet=0.18):
    ir = rng.standard_normal(int(size * SR)) * np.exp(-np.arange(int(size * SR)) / (size * SR / 5))
    ir = lp(ir, 5000)
    y = fftconvolve(x, ir)[:len(x) + int(size * SR * 0.6)]
    y /= np.max(np.abs(y)) + 1e-9
    x = np.pad(x, (0, len(y) - len(x)))
    return (1 - wet) * x + wet * y * np.max(np.abs(x))


def bubble(rng, f0=None, d=None, gain=1.0):
    """Bulle qui eclate : sinus dont la hauteur monte pendant le declin (modele de Minnaert simplifie)."""
    f0 = f0 or rng.uniform(260, 900)
    d = d or rng.uniform(0.03, 0.09)
    t = t_(d * 3)
    f = f0 * (1 + 2.2 * t / d * 0.3)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * env(len(t), 0.002, d) * gain


def gargle(rng, dur, rate0, rate1, f_lo=180, f_hi=700, gain=1.0):
    """Suite de bulles de plus en plus rapprochees (rate en bulles/s)."""
    n = int(dur * SR)
    out = np.zeros(n)
    pos = 0.0
    while pos < dur:
        k = pos / dur
        out += mix(n, (pos, bubble(rng, rng.uniform(f_lo, f_hi) * (1 + 0.6 * k), gain=gain * rng.uniform(0.5, 1.0))))
        pos += 1.0 / (rate0 + (rate1 - rate0) * k) * rng.uniform(0.6, 1.4)
    return out


def sizzle(rng, dur, density=900, gain=1.0):
    """Gresillement : bruit aigu module + crepitements."""
    n = int(dur * SR)
    noise = lp(hp(rng.standard_normal(n), 3000, 4), 9000, 2) * 0.07
    mod = lp(np.abs(rng.standard_normal(n)), 18) * 4
    crack = np.zeros(n)
    idx = rng.integers(0, n, int(density * dur))
    crack[idx] = rng.uniform(-1, 1, len(idx))
    crack = lp(hp(crack, 1800, 2), 10000, 2) * 2.2
    return (noise * mod + crack) * gain


def growl(rng, dur, f0, f1, formants=((420, 700), (900, 1400)), gain=1.0, rough=0.4):
    t = t_(dur)
    f = np.geomspace(f0, f1, len(t)) * (1 + 0.03 * np.sin(2 * np.pi * 7 * t)) * (1 + rough * 0.05 * lp(rng.standard_normal(len(t)), 40))
    ph = np.cumsum(f) / SR
    saw = 2 * (ph % 1.0) - 1
    voice = sum(bp(saw, lo, hi) for lo, hi in formants) + 0.4 * lp(saw, 300)
    am = 1 + rough * lp(rng.standard_normal(len(t)), 25) * 4
    return voice * am * gain


def chime(rng, dur=0.6, base=None, gain=1.0):
    base = base or rng.uniform(2200, 3200)
    t = t_(dur)
    out = np.zeros(len(t))
    for ratio, g in ((1.0, 1.0), (1.47, 0.6), (2.09, 0.4), (2.76, 0.25)):
        out += np.sin(2 * np.pi * base * ratio * t) * g * np.exp(-t / (dur / (3 + ratio)))
    return out * gain


def norm(x, peak=0.9):
    return x / (np.max(np.abs(x)) + 1e-9) * peak


def save(name, x, rng, wet=0.15, peak=0.9):
    x = norm(fade(reverb(x, rng, wet=wet)), peak)
    sf.write(os.path.join(OUT, name + '.ogg'), x.astype(np.float32), SR, format='OGG', subtype='VORBIS')


def build():
    os.makedirs(OUT, exist_ok=True)
    rng = np.random.default_rng(42)

    # charge (1,05 s) : aspiration montante (bruit dont le filtre monte) + gargouillis qui accelere + grondement qui monte
    d = 1.05
    n = int(d * SR)
    t = t_(d)
    noise = rng.standard_normal(n)
    sweep = np.zeros(n)
    for k in range(12):
        a, b = k * n // 12, (k + 1) * n // 12
        f = 400 + 3800 * (k / 11) ** 1.5
        sweep[a:b] = bp(noise, f, f * 1.8)[a:b]
    inhale = sweep * (t / d) ** 2 * 0.6
    rumble = np.sin(2 * np.pi * np.cumsum(np.geomspace(55, 170, n)) / SR) * (0.3 + 0.7 * t / d) * 0.5
    save('charge', mix(n, (0, inhale), (0, rumble), (0.05, gargle(rng, d - 0.05, 6, 40, gain=0.5))), rng)

    # crachat (0,45 s) : jet humide (bruit passe-bande, attaque seche) + coup grave + gouttelettes
    for v in range(3):
        d = 0.45
        n = int(d * SR)
        burst = bp(rng.standard_normal(n), 700 + v * 150, 4200, 2) * env(n, 0.004, 0.07)
        thump = np.sin(2 * np.pi * np.cumsum(np.geomspace(160, 70, n)) / SR) * env(n, 0.002, 0.05) * 0.8
        drops = sum(mix(n, (rng.uniform(0.03, 0.2), bubble(rng, rng.uniform(600, 1500), 0.02, 0.35))) for _ in range(4))
        save(f'crachat{v + 1}', burst + thump + drops, rng)

    # impact (0,9 s) : eclaboussure large bande + gerbe de bulles + debut de gresillement
    for v in range(2):
        d = 0.9
        n = int(d * SR)
        splash = lp(rng.standard_normal(n), 6000) * env(n, 0.003, 0.12) * 1.2
        low = np.sin(2 * np.pi * np.cumsum(np.geomspace(120, 45, n)) / SR) * env(n, 0.002, 0.1)
        pops = sum(mix(n, (rng.uniform(0.02, 0.45), bubble(rng, gain=0.5))) for _ in range(10 + v * 3))
        hiss = sizzle(rng, d, 500, 0.3) * np.minimum(1, t_(d) / 0.15) * np.exp(-t_(d) / 0.35)
        save(f'impact{v + 1}', splash + low + pops + hiss, rng)

    # flaque (2 s) : gresillement continu + quelques bulles graves, debut et fin raccordes
    d = 2.0
    n = int(d * SR)
    x = sizzle(rng, d, 1400, 0.5) + sum(mix(n, (rng.uniform(0.1, 1.8), bubble(rng, rng.uniform(150, 320), 0.08, 0.6))) for _ in range(5))
    x = norm(fade(x, 0.15, 0.15), 0.8)
    sf.write(os.path.join(OUT, 'flaque.ogg'), x.astype(np.float32), SR, format='OGG', subtype='VORBIS')

    # bulle (4 variantes) : bulle grave qui eclate + petit crepitement
    for v in range(4):
        d = 0.35
        n = int(d * SR)
        x = mix(n, (0, bubble(rng, rng.uniform(140, 300), rng.uniform(0.06, 0.1))), (0.05, sizzle(rng, 0.2, 400, 0.2) * env(int(0.2 * SR), 0.01, 0.06)))
        save(f'bulle{v + 1}', x, rng, wet=0.1)

    # mort (1,5 s) : grognement qui retombe, gargouillis, dernier souffle
    d = 1.5
    n = int(d * SR)
    g = growl(rng, 1.1, 95, 42, gain=1.0) * env(int(1.1 * SR), 0.04, 0.5)
    exhale = bp(rng.standard_normal(n), 300, 1800) * env(n, 0.3, 0.35) * 0.25
    save('mort', mix(n, (0, g), (0.25, gargle(rng, 1.0, 20, 4, 120, 400, 0.5)), (0.6, exhale), (0, chime(rng, 0.9, 1900, 0.3))), rng, wet=0.25)

    # cri (degats, 0,5 s) : grognement court + tintement de cristal
    for v in range(2):
        d = 0.5
        n = int(d * SR)
        g = growl(rng, 0.35, 130 + 30 * v, 85, gain=1.0) * env(int(0.35 * SR), 0.01, 0.12)
        save(f'cri{v + 1}', mix(n, (0, g), (0, chime(rng, 0.45, gain=0.35))), rng)

    # ambiance (1,3 s) : ronronnement mineral + legers tintements
    for v in range(2):
        d = 1.3
        n = int(d * SR)
        g = growl(rng, d, 62 + 6 * v, 55, formants=((300, 500), (700, 1000)), gain=0.6, rough=0.8) * np.sin(np.pi * t_(d) / d) ** 1.5
        save(f'ambiance{v + 1}', mix(n, (0, g), (0.3, chime(rng, 0.5, gain=0.12)), (0.75, chime(rng, 0.4, gain=0.08)), (0.2, gargle(rng, 0.8, 5, 8, gain=0.25))), rng)


if __name__ == '__main__':
    build()
    print('sons du Pallastre ecrits dans', os.path.normpath(OUT))
