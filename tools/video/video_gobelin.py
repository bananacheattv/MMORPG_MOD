#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Monte la video MP4 d'un gobelin a partir de la vitrine (une image par tick) et du journal des sons.

Le client de capture (Xvfb) n'a pas de sortie audio : la vitrine ecrit chaque son joue par le gobelin dans le journal
([GOBSND] f=<image> <son> <volume> <hauteur>) ; ce script replace les fichiers OGG du mod aux bons instants.

Usage : JAVA_TOOL_OPTIONS="$JAVA_TOOL_OPTIONS -Dmmorpg.gobelin.frames=true" tools/screens/capture.sh gob_<cle>
        python tools/video/video_gobelin.py <cle> [journal] [sortie.mp4]
Defauts : journal /tmp/screens-client-gob_<cle>.log, images docs/screens/gob_<cle>/showcase_<cle>_f*.png,
sortie /mnt/project-files/gobelins/<cle>.mp4. Dependances : numpy, scipy, soundfile, ffmpeg."""
import glob
import json
import os
import re
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf
from scipy.signal import resample

RACINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
ASSETS = os.path.join(RACINE, 'src', 'main', 'resources', 'assets', 'mmorpg')
SR = 44100
FPS = 20


def main(key, log=None, out=None):
    log = log or f'/tmp/screens-client-gob_{key}.log'
    out = out or f'/mnt/project-files/gobelins/{key}.mp4'
    frames = sorted(glob.glob(os.path.join(RACINE, 'docs', 'screens', f'gob_{key}', f'showcase_{key}_f*.png')))
    assert frames, 'aucune image : relancer la vitrine avec -Dmmorpg.gobelin.frames=true'
    first = int(re.search(r'_f(\d+)\.png$', frames[0]).group(1))
    n = len(frames)
    sounds = json.load(open(os.path.join(ASSETS, 'sounds.json'), encoding='utf-8'))
    track = np.zeros(int((n / FPS + 3) * SR))
    rng = np.random.default_rng(1)
    count = 0
    seen = set()
    for line in open(log, encoding='utf-8', errors='replace'):
        m = re.search(r'\[GOBSND\] f=(\d+) mmorpg:(\S+) ([\d.]+) ([\d.]+)', line)
        if not m:
            continue
        f, ev, vol, pitch = int(m.group(1)) - first, m.group(2), float(m.group(3)), float(m.group(4))
        if f < 0 or ev not in sounds or (f, ev) in seen:          # le meme son peut etre journalise deux fois
            continue
        seen.add((f, ev))
        name = rng.choice([s['name'] for s in sounds[ev]['sounds']]).split(':', 1)[1]
        x, sr = sf.read(os.path.join(ASSETS, 'sounds', name + '.ogg'))
        if x.ndim > 1:
            x = x.mean(axis=1)
        x = resample(x, int(len(x) * SR / sr / max(0.5, pitch)))          # hauteur : lecture plus rapide
        x *= min(1.0, vol) * 0.8
        i = int(f / FPS * SR)
        j = min(len(track), i + len(x))
        track[i:j] += x[:j - i]
        count += 1
    peak = np.max(np.abs(track)) or 1.0
    track = np.tanh(track / peak * 1.4) * 0.9
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, 'sons.wav')
        sf.write(wav, track[:int(n / FPS * SR)].astype(np.float32), SR)
        lst = os.path.join(tmp, 'images.txt')
        with open(lst, 'w') as fh:
            for p in frames:
                fh.write(f"file '{os.path.abspath(p)}'\nduration {1 / FPS}\n")
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-i', wav,
                        '-vf', 'fps=30,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20',
                        '-c:a', 'aac', '-b:a', '160k', '-shortest', out], check=True)
    print(f'{out} : {n} images, {count} sons')


if __name__ == '__main__':
    main(sys.argv[1], *(sys.argv[2:4]))
