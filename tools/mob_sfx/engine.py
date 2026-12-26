# -*- coding: utf-8 -*-
"""Moteur de montage des sons de monstres a partir d'enregistrements reels (CC0, voir tools/fetch_mob_sfx_sources.py).

Principe (methode d'un sound designer) : chaque son est un montage de 2 a 5 couches d'enregistrements reels
(voix animales, bave, os, terre, ailes...) decoupes, transposes (vitesse variable, comme un magnetophone), filtres et places au
milliseme pres ; aucune onde synthetique comme matiere principale. Chaque variante tire d'autres prises et d'autres reglages
(pas seulement une hauteur differente). Le mastering final est commun a tous les monstres : coupe des graves inutiles,
espace exterieur court (reflet du sol + petite queue amortie), normalisation en sonie (LUFS) par categorie, limiteur,
debut sans silence (le son colle a l'animation) et fin propre.

Dependances : numpy, scipy, soundfile, pyloudnorm ; ffmpeg pour les sources mp3.
"""
import fnmatch
import functools
import os
import subprocess
from fractions import Fraction

import numpy as np
import pyloudnorm
import soundfile as sf
from scipy.signal import butter, fftconvolve, lfilter, resample_poly, sosfilt

SR = 44100
TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(TOOLS, '_sfx_cache')
SOUNDS = os.path.join(TOOLS, '..', 'src', 'main', 'resources', 'assets', 'mmorpg', 'sounds')

# sonie cible (LUFS integres) par categorie : les attaques et impacts portent, les ambiances et pas restent discrets
LOUDNESS = {'attaque': -15.0, 'impact': -15.0, 'voix': -16.0, 'mort': -16.0, 'charge': -17.0, 'pas': -21.0,
            'ambiance': -21.0, 'boucle': -22.0, 'detail': -19.0}


# ------------------------------------------------------------------------------------------------ banque de sources

@functools.lru_cache(maxsize=None)
def _decode(path):
    try:
        x, sr = sf.read(path, always_2d=True)
        x = x.mean(axis=1)
    except Exception:                                            # noqa: BLE001  (mp3 : ffmpeg)
        raw = subprocess.run(['ffmpeg', '-v', 'quiet', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                             capture_output=True, check=True).stdout
        return np.frombuffer(raw, np.float32).astype(np.float64)
    if sr != SR:
        f = Fraction(SR, sr).limit_denominator(1000)
        x = resample_poly(x, f.numerator, f.denominator)
    return x - np.mean(x)


@functools.lru_cache(maxsize=1)
def _all_files():
    out = []
    for root, _, files in os.walk(CACHE):
        for f in files:
            if f.startswith('._') or not f.lower().endswith(('.wav', '.ogg', '.mp3', '.flac')):
                continue
            out.append(os.path.relpath(os.path.join(root, f), CACHE).replace(os.sep, '/'))
    return sorted(out)


def files(pattern):
    """Fichiers de la banque dont le chemin relatif correspond au motif (fnmatch), ex. '40-cc0-*/*/slime_*.ogg'."""
    hits = [f for f in _all_files() if fnmatch.fnmatch(f, pattern)]
    if not hits:
        raise FileNotFoundError(f'aucune source pour {pattern!r} (lancer tools/fetch_mob_sfx_sources.py)')
    return hits


def src(pattern, i=0):
    """Une prise, coupee de ses silences, crete a 1. i choisit parmi les fichiers correspondants (modulo)."""
    hits = files(pattern)
    return trim(_decode(os.path.join(CACHE, hits[i % len(hits)])), -45) * 1.0


@functools.lru_cache(maxsize=None)
def _segments(path, thresh_db, min_gap, min_len):
    x = _decode(path)
    hop = 256
    n = len(x) // hop
    rms = np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)
    on = 20 * np.log10(rms / (rms.max() + 1e-12)) > thresh_db
    segs, start, gap = [], None, 0
    for i, v in enumerate(on):
        if v:
            if start is None:
                start = i
            gap = 0
        elif start is not None:
            gap += 1
            if gap * hop / SR >= min_gap:
                end = i - gap + 1
                if (end - start) * hop / SR >= min_len:
                    segs.append((start * hop, end * hop))
                start, gap = None, 0
    if start is not None and (n - start) * hop / SR >= min_len:
        segs.append((start * hop, n * hop))
    return tuple(segs)


def seg(pattern, i=0, thresh_db=-38, min_gap=0.12, min_len=0.05, pad=0.01):
    """Le i-eme evenement d'un enregistrement « montage » (plusieurs sons separes par des silences)."""
    path = os.path.join(CACHE, files(pattern)[0])
    segs = _segments(path, thresh_db, min_gap, min_len)
    a, b = segs[i % len(segs)]
    x = _decode(path)
    p = int(pad * SR)
    return norm(fade(x[max(0, a - p):b + p], 0.002, 0.02))


def nseg(pattern, thresh_db=-38, min_gap=0.12, min_len=0.05):
    return len(_segments(os.path.join(CACHE, files(pattern)[0]), thresh_db, min_gap, min_len))


def region(pattern, start, dur, i=0):
    """Extrait [start, start+dur] (s) d'une prise longue (boucles, ambiances)."""
    hits = files(pattern)
    x = _decode(os.path.join(CACHE, hits[i % len(hits)]))
    a = int(start * SR) % max(1, len(x) - int(dur * SR))
    return norm(fade(x[a:a + int(dur * SR)], 0.01, 0.01))


# ------------------------------------------------------------------------------------------------ traitements

def secs(x):
    return len(x) / SR


def norm(x, peak=1.0):
    return x / (np.max(np.abs(x)) + 1e-12) * peak


def db(g):
    return 10 ** (g / 20)


def trim(x, thresh_db=-50):
    a = np.abs(x)
    th = a.max() * db(thresh_db)
    idx = np.nonzero(a > th)[0]
    if len(idx) == 0:
        return x
    x = x[max(0, idx[0] - 32):idx[-1] + 1]
    return fade(x, 0.001, 0.008)


def fade(x, a=0.002, r=0.02):
    x = np.array(x, dtype=np.float64)
    na, nr = min(len(x), int(a * SR)), min(len(x), int(r * SR))
    if na:
        x[:na] *= np.linspace(0, 1, na) ** 2
    if nr:
        x[len(x) - nr:] *= np.linspace(1, 0, nr) ** 2
    return x


def cut(x, start=0.0, dur=None, a=0.003, r=0.03):
    s = int(start * SR)
    e = len(x) if dur is None else s + int(dur * SR)
    return fade(x[s:e], a, r)


def speed(x, ratio):
    """Lecture plus rapide (ratio > 1 : plus aigu et plus court) ou plus lente, comme une bande : garde le naturel des voix."""
    if abs(ratio - 1) < 1e-3:
        return x
    f = Fraction(1 / ratio).limit_denominator(200)
    return resample_poly(x, f.numerator, f.denominator)


def semis(x, st):
    return speed(x, 2 ** (st / 12))


def _sos(kind, f, order=2, q=None):
    nyq = SR / 2 * 0.999
    if kind == 'band':
        lo, hi = max(20, f[0]), min(nyq, f[1])
        return butter(order, [lo, hi], 'bandpass', fs=SR, output='sos')
    return butter(order, min(nyq, max(20, f)), kind, fs=SR, output='sos')


def hp(x, f, order=2):
    return sosfilt(_sos('highpass', f, order), x)


def lp(x, f, order=2):
    return sosfilt(_sos('lowpass', f, order), x)


def bp(x, lo, hi, order=2):
    return sosfilt(_sos('band', (lo, hi), order), x)


def _biquad(x, f, gain_db, q, kind):
    a_ = db(gain_db / 2)
    w = 2 * np.pi * f / SR
    al = np.sin(w) / (2 * q)
    c = np.cos(w)
    if kind == 'peak':
        b = [1 + al * a_, -2 * c, 1 - al * a_]
        a = [1 + al / a_, -2 * c, 1 - al / a_]
    else:                                                        # plateau (low / high), pente 1
        sq = 2 * np.sqrt(a_) * al
        if kind == 'low':
            b = [a_ * ((a_ + 1) - (a_ - 1) * c + sq), 2 * a_ * ((a_ - 1) - (a_ + 1) * c), a_ * ((a_ + 1) - (a_ - 1) * c - sq)]
            a = [(a_ + 1) + (a_ - 1) * c + sq, -2 * ((a_ - 1) + (a_ + 1) * c), (a_ + 1) + (a_ - 1) * c - sq]
        else:
            b = [a_ * ((a_ + 1) + (a_ - 1) * c + sq), -2 * a_ * ((a_ - 1) + (a_ + 1) * c), a_ * ((a_ + 1) + (a_ - 1) * c - sq)]
            a = [(a_ + 1) - (a_ - 1) * c + sq, 2 * ((a_ - 1) - (a_ + 1) * c), (a_ + 1) - (a_ - 1) * c - sq]
    return lfilter(np.array(b) / a[0], np.array(a) / a[0], x)


def peak(x, f, gain_db, q=1.0):
    return _biquad(x, f, gain_db, q, 'peak')


def lowshelf(x, f, gain_db):
    return _biquad(x, f, gain_db, 0.707, 'low')


def highshelf(x, f, gain_db):
    return _biquad(x, f, gain_db, 0.707, 'high')


def sat(x, drive=2.0):
    """Saturation douce (chaleur, grain de gorge), compense le niveau."""
    p = np.max(np.abs(x)) + 1e-12
    return np.tanh(x / p * drive) / np.tanh(drive) * p


def env(x, a=0.005, hold=0.0, r=0.2, curve=2.0):
    """Applique une enveloppe attaque / maintien / declin (s) a un son (pour raccourcir une prise de facon naturelle)."""
    t = np.arange(len(x)) / SR
    e = np.minimum(1, t / max(a, 1e-4))
    rel = np.clip((t - a - hold) / max(r, 1e-4), 0, 1)
    return x * e * (1 - rel) ** curve


def swell(x, a=0.3):
    """Montee progressive (son qui s'approche / se charge)."""
    t = np.arange(len(x)) / SR
    return x * np.minimum(1, t / max(a, 1e-4)) ** 1.6


def transient(x, amount=1.0, ms=6):
    """Renforce (amount > 0) ou adoucit (< 0) l'attaque : difference entre enveloppe rapide et lente."""
    a = np.abs(x)
    fast = lfilter([1 - np.exp(-1 / (SR * 0.0008))], [1, -np.exp(-1 / (SR * 0.0008))], a)
    slow = lfilter([1 - np.exp(-1 / (SR * ms / 1000))], [1, -np.exp(-1 / (SR * ms / 1000))], a)
    g = 1 + amount * np.clip((fast - slow) / (slow + 1e-4), -0.9, 4)
    return x * g


def body(x, f, q=8, gain_db=6, harmonics=3):
    """Resonance de corps creux (cage thoracique d'os, carapace, corolle) : pics harmoniques etroits."""
    y = x
    for k in range(1, harmonics + 1):
        y = peak(y, f * k, gain_db / k, q)
    return y


def doubler(x, rng, voices=2, cents=18, spread_ms=14, gain_db=-5):
    """Epaissit une voix (creature plus massive) : copies tres legerement desaccordees et decalees."""
    out = np.array(x)
    for _ in range(voices):
        y = semis(x, rng.uniform(-cents, cents) / 100)
        out = add(out, (rng.uniform(2, spread_ms) / 1000, y, gain_db))
    return out


def tremolo(x, rate, depth, rng=None):
    t = np.arange(len(x)) / SR
    ph = 0 if rng is None else rng.uniform(0, 6.28)
    return x * (1 - depth * (0.5 + 0.5 * np.sin(2 * np.pi * rate * t + ph)))


def reverse(x):
    return fade(x[::-1], 0.02, 0.004)


def loop_xfade(x, xf=0.25):
    """Rend une prise bouclable : la fin est fondue dans le debut (fondu a puissance constante)."""
    n = int(xf * SR)
    a, b = x[:n], x[-n:]
    w = np.linspace(0, np.pi / 2, n)
    head = b * np.cos(w) + a * np.sin(w)
    return np.concatenate([head, x[n:-n]])


def add(base, *items):
    """Superpose des couches : items = (debut_s, son, gain_db). Allonge la base si besoin."""
    out = np.array(base, dtype=np.float64)
    for start, y, g in items:
        i = int(start * SR)
        end = i + len(y)
        if end > len(out):
            out = np.pad(out, (0, end - len(out)))
        out[i:end] += y * db(g)
    return out


def layer(*items):
    return add(np.zeros(1), *items)


def scatter(rng, dur, sounds, rate, gain_db=0.0, jitter_db=4.0, start=0.0, accel=1.0):
    """Disperse des petits evenements reels (cliquetis, gouttes, cailloux) ; rate en evenements/s, accel > 1 : de plus en plus serres."""
    out = np.zeros(int((start + dur) * SR) + 1)
    t = start
    while t < start + dur:
        k = (t - start) / dur
        y = sounds[rng.integers(len(sounds))]
        y = semis(y, rng.uniform(-2.5, 2.5))
        out = add(out, (t, y, gain_db + rng.uniform(-jitter_db, 0)))
        t += rng.exponential(1.0 / (rate * (1 + (accel - 1) * k)))
    return out


# ------------------------------------------------------------------------------------------------ espace et mastering

@functools.lru_cache(maxsize=None)
def _ir(kind, seed=7):
    rng = np.random.default_rng(seed)
    if kind == 'cave':
        rt, er, damp = 1.1, [(0.011, -6), (0.019, -8), (0.031, -9), (0.047, -11)], 3500
    elif kind == 'foret':
        rt, er, damp = 0.45, [(0.006, -5), (0.023, -14), (0.041, -16)], 5000
    else:                                                        # exterieur : reflet du sol + diffusion courte et sombre
        rt, er, damp = 0.32, [(0.004, -4), (0.017, -15), (0.029, -18)], 4500
    n = int(rt * SR * 1.2)
    t = np.arange(n) / SR
    tail = rng.standard_normal(n) * np.exp(-6.9 * t / rt)
    tail = lp(tail, damp) * np.minimum(1, t / 0.012)              # la queue s'installe apres les premiers reflets
    ir = tail * db(-14)
    ir[0] = 1.0
    for d, g in er:
        ir[int(d * SR)] += db(g) * (1 if rng.random() > 0.5 else -1)
    return ir


def space(x, kind='exterieur', wet_db=-9.0):
    """Place le son dans un lieu : signal direct + reflets precoces + queue diffuse (pas de « reverb de salle de bain »)."""
    ir = _ir(kind)
    wet = fftconvolve(x, ir[1:])
    out = np.pad(x, (0, len(wet) - len(x))) + wet * db(wet_db)
    return out


_METER = pyloudnorm.Meter(SR, block_size=0.200)


def loudness(x):
    pad = max(0, int(0.45 * SR) - len(x))
    y = np.pad(x, (0, pad))
    v = _METER.integrated_loudness(y)
    return -70.0 if not np.isfinite(v) else v


def limiter(x, ceiling_db=-1.0, look_ms=3.0, release_ms=60.0):
    c = db(ceiling_db)
    a = np.abs(x)
    la = int(look_ms / 1000 * SR)
    # crete maximale sur la fenetre d'anticipation
    from scipy.ndimage import maximum_filter1d
    pk = maximum_filter1d(a, size=2 * la + 1)
    g = np.minimum(1.0, c / (pk + 1e-12))
    rel = np.exp(-1 / (release_ms / 1000 * SR))
    out = np.empty_like(g)
    cur = 1.0
    for i, v in enumerate(g):
        cur = v if v < cur else v + (cur - v) * rel
        out[i] = cur
    return np.clip(x * out, -c, c)


def master(x, cat, room='exterieur', wet_db=-9.0, tail_db=-55.0, hpf=35.0):
    x = hp(np.asarray(x, dtype=np.float64), hpf, 2)
    x = fade(x, 0.0005, 0.0)                                     # pas de coupe du debut : les instants cles restent a leur place
    if room:
        x = space(x, room, wet_db)
    g = LOUDNESS[cat] - loudness(x)
    x = limiter(x * db(g), -1.0)
    # fin : coupe ce qui reste sous tail_db de la crete, fondu de 25 ms
    a = np.abs(x)
    idx = np.nonzero(a > a.max() * db(tail_db))[0]
    x = x[:idx[-1] + 1] if len(idx) else x
    return fade(x, 0.0005, 0.025)


def write(mob, name, x, cat, **kw):
    d = os.path.join(SOUNDS, mob)
    os.makedirs(d, exist_ok=True)
    y = master(x, cat, **kw)
    sf.write(os.path.join(d, name + '.ogg'), y.astype(np.float32), SR, format='OGG', subtype='VORBIS')
    return y


def write_loop(mob, name, x, cat='boucle', xf=0.2):
    """Boucle : pas de coupe de silence ni de queue, raccord fondu, sonie normalisee."""
    d = os.path.join(SOUNDS, mob)
    os.makedirs(d, exist_ok=True)
    x = hp(np.asarray(x, dtype=np.float64), 35.0, 2)
    x = loop_xfade(x, xf)
    x = limiter(x * db(LOUDNESS[cat] - loudness(x)), -1.0)
    sf.write(os.path.join(d, name + '.ogg'), x.astype(np.float32), SR, format='OGG', subtype='VORBIS')
    return x


def glide(x, r0, r1, curve=1.0):
    """Vitesse de lecture qui varie de r0 a r1 (montee en tension, effet Doppler, souffle qui s'eteint)."""
    n_out = int(len(x) / ((r0 + r1) / 2))
    k = np.linspace(0, 1, max(2, n_out)) ** curve
    pos = np.cumsum(r0 + (r1 - r0) * k)
    pos = pos[pos < len(x) - 1]
    return np.interp(pos, np.arange(len(x)), x)


@functools.lru_cache(maxsize=None)
def _onsets(path, delta, min_gap):
    import librosa
    x = _decode(path)
    on = librosa.onset.onset_detect(y=x.astype(np.float32), sr=SR, hop_length=256, backtrack=True, delta=delta, units='samples',
                                    wait=int(min_gap * SR / 256))
    return tuple(int(v) for v in on)


def hit(pattern, i=0, maxlen=0.35, delta=0.12, min_gap=0.08, decay=None):
    """Le i-eme coup (attaque detectee) d'une prise continue : pas, battements d'ailes, cliquetis ; coupe a l'attaque suivante."""
    path = os.path.join(CACHE, files(pattern)[0])
    on = _onsets(path, delta, min_gap)
    x = _decode(path)
    a = on[i % len(on)]
    nxt = on[(i % len(on)) + 1] if (i % len(on)) + 1 < len(on) else len(x)
    b = min(nxt, a + int(maxlen * SR))
    y = fade(x[max(0, a - 64):b], 0.001, min(0.03, (b - a) / SR / 3))
    if decay:
        y = env(y, 0.001, 0, decay)
    return norm(y)


def nhits(pattern, delta=0.12, min_gap=0.08):
    return len(_onsets(os.path.join(CACHE, files(pattern)[0]), delta, min_gap))
