# -*- coding: utf-8 -*-
"""« Oreille » automatique : ecoute chaque son avec YAMNet (classifieur AudioSet de Google, 521 classes) et dit ce qu'il
y reconnait. Sert de controle objectif quand on ne peut pas ecouter : un son de bourdon doit etre reconnu « Bee, wasp »
ou « Insect », pas « Synthesizer » ; un grognement doit etre « Growling », pas « Sine wave ».

    pip install ai-edge-litert
    python tools/mob_sfx/ear.py <dossier|fichier.ogg> ...        # top 5 par son + score « synthetique »
    python tools/mob_sfx/ear.py --cherche "Bee, wasp, etc." ...   # score d'une classe donnee

Modele : storage.googleapis.com/mediapipe-models/audio_classifier/yamnet (telecharge une fois dans tools/_sfx_cache/ear).
"""
import glob
import io
import os
import sys
import urllib.request
import zipfile

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(HERE, '..', '_sfx_cache', 'ear')
URL = 'https://storage.googleapis.com/mediapipe-models/audio_classifier/yamnet/float32/latest/yamnet.tflite'
# classes qui trahissent un son fabrique : musique (tonalite / rythme artificiels), synthese, effets, bruit pur.
# (toute la plage « Music » .. « Scary music » d'AudioSet, sauf les objets reels : cloches, gong, hochets, bois)
REAL_IN_MUSIC = {'Gong', 'Bell', 'Church bell', 'Jingle bell', 'Bicycle bell', 'Chime', 'Wind chime', 'Tubular bells', 'Singing bowl',
                 'Rattle (instrument)', 'Maraca', 'Wood block', 'Change ringing (campanology)', 'Tuning fork', 'Cowbell'}
SYNTH = ['Synthesizer', 'Sine wave', 'Harmonic', 'Chirp tone', 'Pulse', 'Beep, bleep', 'Electronic tuner', 'Effects unit',
         'Chorus effect', 'Distortion', 'Theremin', 'Static', 'White noise', 'Pink noise', 'Hum', 'Mains hum', 'Throbbing', 'Sidetone',
         'Speech synthesizer', 'Synthetic singing', 'Sound effect']

_it = None
LABELS = []


def _model():
    global _it, LABELS
    if _it is None:
        from ai_edge_litert.interpreter import Interpreter
        os.makedirs(DIR, exist_ok=True)
        p = os.path.join(DIR, 'yamnet.tflite')
        if not os.path.exists(p):
            open(p, 'wb').write(urllib.request.urlopen(URL, timeout=120).read())
        LABELS = zipfile.ZipFile(io.BytesIO(open(p, 'rb').read())).read('yamnet_label_list.txt').decode().split('\n')
        LABELS = [s.strip() for s in LABELS if s.strip()]
        _it = Interpreter(model_path=p)
        _it.allocate_tensors()
    return _it


def scores(x, sr):
    """Moyenne des scores sur des fenetres de 0,975 s (pas de 0,25 s) ; un son court est centre dans du silence."""
    it = _model()
    if x.ndim > 1:
        x = x.mean(1)
    if sr != 16000:
        x = resample_poly(x, 160, sr // 100)
    x = x.astype(np.float32)
    n = 15600
    if len(x) < n:
        pad = (n - len(x)) // 2
        x = np.pad(x, (pad, n - len(x) - pad))
    out = []
    for a in range(0, len(x) - n + 1, 4000):
        it.set_tensor(it.get_input_details()[0]['index'], x[a:a + n])
        it.invoke()
        out.append(it.get_tensor(it.get_output_details()[0]['index'])[0])
    s = np.array(out)
    return 0.5 * s.mean(0) + 0.5 * s.max(0)


def fake_classes():
    _model()
    a, b = LABELS.index('Music'), LABELS.index('Scary music')
    return [c for c in LABELS[a:b + 1] if c not in REAL_IN_MUSIC] + SYNTH


def synth_score(s):
    """Part « fabrique » du son (0 = rien de suspect ; > 0,3 = sonne musique / synthese / effet de jeu)."""
    return float(min(1.0, sum(s[LABELS.index(c)] for c in fake_classes())))


def top(s, k=5):
    i = np.argsort(s)[::-1][:k]
    return [(LABELS[j], float(s[j])) for j in i]


def listen(path):
    x, sr = sf.read(path)
    return scores(x, sr)


def main(args):
    want = None
    if args and args[0] == '--cherche':
        want, args = args[1], args[2:]
    paths = []
    for a in args:
        paths += sorted(glob.glob(os.path.join(a, '*.ogg'))) if os.path.isdir(a) else [a]
    for p in paths:
        s = listen(p)
        name = os.path.relpath(p).replace('src/main/resources/assets/mmorpg/sounds/', '')
        if want:
            print('%-34s %-22s %.3f' % (name, want, s[LABELS.index(want)]))
        else:
            print('%-34s synth %.2f | %s' % (name, synth_score(s), ', '.join('%s %.2f' % t for t in top(s))))


def rank(paths, want, sr=None):
    """Classe des prises selon une liste de classes voulues (somme des scores) moins la part « fabriquee »."""
    import engine
    res = []
    for p in paths:
        x = engine._decode(p)
        s = scores(x, engine.SR)
        res.append((sum(s[LABELS.index(c)] for c in want) - 0.5 * synth_score(s), p, top(s, 3)))
    return sorted(res, reverse=True)


def scan(x, dur, want, step=0.1, sr=44100, k=5):
    """Cherche dans une prise les meilleures fenetres de dur secondes pour les classes voulues (moins la part fabriquee).
    Renvoie [(score, debut_s, top3)]. Sert a choisir le bon passage d'une longue prise de terrain."""
    n, h = int(dur * sr), int(step * sr)
    res = []
    for a in range(0, max(1, len(x) - n + 1), h):
        w = x[a:a + n]
        if np.sqrt(np.mean(w ** 2)) < 1e-3:
            continue
        s = scores(w, sr)
        res.append((sum(s[LABELS.index(c)] for c in want) - 0.5 * synth_score(s), a / sr, top(s, 3)))
    res.sort(key=lambda r: -r[0])
    out = []
    for r in res:                                   # fenetres distinctes (pas deux debuts a moins de dur/2)
        if all(abs(r[1] - o[1]) >= dur / 2 for o in out):
            out.append(r)
        if len(out) == k:
            break
    return out


if __name__ == '__main__':
    main(sys.argv[1:])
