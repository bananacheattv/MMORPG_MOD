# -*- coding: utf-8 -*-
"""Video MP4 d'un mob de la famille des squelettes du desert, a partir de la vitrine en jeu (une image par tick) et des sons
du mod remixes aux instants du journal [DESSND] (Xvfb n'a pas de sortie audio).

1) tournage : JAVA_TOOL_OPTIONS=-Dmmorpg.desert.frames=true tools/screens/capture.sh desert_<cle>
2) montage  : python tools/video/desert_famille.py <cle> <sortie.mp4> [journal]   (journal : /tmp/screens-client-desert_<cle>.log)
Les images _fNNNN sont retirees de docs/screens/desert_<cle>/ (elles ne vont pas dans le depot). Dependances : ffmpeg, numpy, soundfile."""
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf

RACINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
SONS = os.path.join(RACINE, 'src', 'main', 'resources', 'assets', 'mmorpg', 'sounds')
SR = 44100
FIRST_FRAME_TICK = 795          # DevDesertShowcase : premiere image _f0000
START, GAP = 830, 70            # DevDesertShowcase : debut des attaques, ecart entre deux

# Par mob : sons de chaque attaque (indice d'animation -> [(decalage en s, fichier, volume)]), degats, mort, duree de mort (ticks)
MOBS = {
    'chacalos': {
        'attaques': {
            2: [(0.3, 'chacalos/morsure1', 1.0)],
            3: [(0.0, 'chacalos/grognement', 0.8), (0.6, 'chacalos/bond', 0.9), (0.98, 'chacalos/atterrissage1', 1.0), (1.0, 'chacalos/morsure2', 0.8)],
            4: [(0.1, 'chacalos/hurlement', 1.0)],
        },
        'debut': [(0.3, 'chacalos/ambiance1', 0.6)],
        'degats': [(0.0, 'chacalos/cri1', 0.9)],
        'mort': [(0.0, 'chacalos/mort', 0.9)],
        'mort_ticks': 38,
    },
    'sablarcos': {
        'attaques': {
            2: [(0.0, 'sablarcos/bander', 0.8), (0.55, 'sablarcos/tir1', 1.0), (0.75, 'sablarcos/impact1', 0.7)],
            3: [(0.0, 'sablarcos/bander', 0.7), (1.05, 'sablarcos/volee', 1.0), (2.3, 'sablarcos/pluie', 1.0)],
            4: [(0.0, 'sablarcos/charge', 1.0), (1.3, 'sablarcos/percante', 1.0), (1.5, 'sablarcos/impact2', 0.8)],
            5: [(0.35, 'sablarcos/sable', 1.0)],
        },
        'debut': [(0.3, 'sablarcos/ambiance1', 0.6)],
        'degats': [(0.0, 'sablarcos/cri1', 0.9)],
        'mort': [(0.0, 'sablarcos/mort', 0.9)],
        'mort_ticks': 42,
    },
    'scorpios': {
        'attaques': {
            2: [(0.3, 'scorpios/pinces1', 1.0)],
            3: [(0.0, 'scorpios/cri1', 0.7), (0.4, 'scorpios/dard', 1.0)],
            4: [(0.0, 'scorpios/charge', 0.9), (0.8, 'scorpios/crachat', 1.0), (1.3, 'scorpios/flaque', 0.9)],
            5: [(0.4, 'scorpios/tourbillon', 1.0)],
        },
        'debut': [(0.3, 'scorpios/ambiance1', 0.6)],
        'degats': [(0.0, 'scorpios/cri2', 0.9)],
        'mort': [(0.0, 'scorpios/mort', 0.9)],
        'mort_ticks': 40,
    },
    'vautros': {
        'attaques': {
            2: [(0.0, 'vautros/cri1', 0.8), (0.2, 'vautros/battement1', 0.7), (0.55, 'vautros/plongeon', 1.0), (0.9, 'vautros/serres', 1.0),
                (1.2, 'vautros/battement2', 0.7)],
            3: [(0.1, 'vautros/battement3', 0.8), (0.45, 'vautros/plumes', 1.0), (0.95, 'vautros/impact1', 0.7)],
            4: [(0.1, 'vautros/appel', 1.0), (0.4, 'vautros/battement1', 0.8), (0.7, 'vautros/battement2', 0.8), (0.9, 'vautros/tempete', 1.0),
                (1.0, 'vautros/battement4', 0.8)],
        },
        'debut': [(0.0, 'vautros/battement1', 0.5), (0.9, 'vautros/battement2', 0.5), (1.6, 'vautros/ambiance1', 0.6)],
        'degats': [(0.0, 'vautros/cri2', 0.9)],
        'mort': [(0.0, 'vautros/mort', 0.9)],
        'mort_ticks': 40,
    },
    'embaumos': {
        'attaques': {
            2: [(0.23, 'embaumos/crosse1', 1.0)],
            3: [(0.55, 'embaumos/bandelettes', 1.0), (0.95, 'embaumos/entrave', 0.8)],
            4: [(0.7, 'embaumos/jarre', 0.9), (1.3, 'embaumos/eclat', 1.0)],
            5: [(0.0, 'embaumos/rituel', 1.0), (1.2, 'embaumos/soin', 1.0)],
        },
        'debut': [(0.3, 'embaumos/ambiance1', 0.6)],
        'degats': [(0.0, 'embaumos/cri1', 0.9)],
        'mort': [(0.0, 'embaumos/mort', 0.9)],
        'mort_ticks': 42,
    },
    'pharaos': {
        'attaques': {
            2: [(2.0, 'pharaos/rugissement', 1.0)],
            3: [(0.55, 'pharaos/khopesh1', 1.0)],
            4: [(0.6, 'pharaos/tourbillon', 1.0), (0.6, 'pharaos/khopesh2', 0.6)],
            5: [(0.0, 'pharaos/cranes', 1.0), (1.6, 'pharaos/explosion', 0.9), (1.9, 'pharaos/explosion', 0.7)],
            6: [(0.8, 'pharaos/choc', 1.0), (0.8, 'pharaos/sables', 0.9)],
            7: [(0.85, 'pharaos/choc', 1.0), (0.95, 'pharaos/obelisques', 0.8), (1.3, 'pharaos/obelisques', 0.7), (1.7, 'pharaos/obelisques', 0.6)],
            8: [(0.0, 'pharaos/reveil', 1.0)],
            9: [(0.0, 'pharaos/jugement', 1.0), (2.5, 'pharaos/rayon1', 0.9), (2.75, 'pharaos/rayon2', 0.8), (3.0, 'pharaos/rayon1', 0.7)],
        },
        'debut': [(0.2, 'pharaos/ambiance1', 0.6)],
        'degats': [(0.0, 'pharaos/cri1', 0.9)],
        'mort': [(0.0, 'pharaos/mort', 1.0)],
        'mort_ticks': 55,
    },
}


def load(name):
    x, sr = sf.read(os.path.join(SONS, name + '.ogg'), dtype='float32')
    if x.ndim > 1:
        x = x.mean(axis=1)
    if sr != SR:
        idx = np.arange(0, len(x), sr / SR)
        x = np.interp(idx, np.arange(len(x)), x).astype(np.float32)
    return x


def main(key, out, log):
    cfg = MOBS[key]
    events = []
    with open(log, encoding='utf-8', errors='replace') as f:
        for line in f:
            m = re.search(r'\[DESSND\] (\d+) (attaque (\d+)|mort|degats)', line)
            if m:
                events.append((int(m.group(1)), int(m.group(3)) if m.group(3) else -2 if m.group(2) == 'degats' else -1))
    shots = os.path.join(RACINE, 'docs', 'screens', f'desert_{key}')
    frames = sorted(glob.glob(os.path.join(shots, f'showcase_{key}_f*.png')))
    if not frames:
        frames = sorted(glob.glob(os.path.join(RACINE, 'run', 'screenshots', f'showcase_{key}_f*.png')))
    assert frames, 'aucune image : tourner avec -Dmmorpg.desert.frames=true'
    tmp = tempfile.mkdtemp()
    for i, fr in enumerate(frames):
        shutil.move(fr, os.path.join(tmp, f'f{i:05d}.png'))
    dur = len(frames) / 20.0
    track = np.zeros(int((dur + 1) * SR), dtype=np.float32)

    def put(t, name, vol):
        x = load(name) * vol
        i = int(t * SR)
        if 0 <= i < len(track):
            n = min(len(x), len(track) - i)
            track[i:i + n] += x[:n]

    attacks = 0
    hurt = None
    for tick, anim in events:
        t = (tick - FIRST_FRAME_TICK) / 20.0
        if anim == -2:
            hurt = t
        elif anim >= 0:
            attacks += 1
            for off, name, vol in cfg['attaques'].get(anim, []):
                put(t + off, name, vol)
        else:
            for off, name, vol in cfg['mort']:
                put(t + off, name, vol)
            put(t + cfg['mort_ticks'] / 20.0, 'desert/effondrement', 1.0)
    if hurt is None:
        hurt = (START + attacks * GAP - FIRST_FRAME_TICK) / 20.0
    for off, name, vol in cfg['degats']:
        put(hurt + off, name, vol)
    for off, name, vol in cfg['debut']:
        put(off, name, vol)
    peak = float(np.max(np.abs(track))) or 1.0
    track = track / max(peak, 1.0) * 0.95
    wav = os.path.join(tmp, 'son.wav')
    sf.write(wav, track[:int(dur * SR)], SR)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '20', '-i', os.path.join(tmp, 'f%05d.png'), '-i', wav,
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', '30',
                           '-c:a', 'aac', '-b:a', '160k', '-shortest', out])
    shutil.rmtree(tmp)
    print(out, f'{dur:.1f} s')


if __name__ == '__main__':
    k = sys.argv[1]
    main(k, sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else f'/tmp/screens-client-desert_{k}.log')
