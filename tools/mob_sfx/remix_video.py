# -*- coding: utf-8 -*-
"""Monte une video de vitrine (une image par tick, tournee sous Xvfb) avec la vraie bande son du jeu.

Le client lance avec -Dmmorpg.sndlog=true ecrit une ligne [SNDLOG] par son joue (voir DevSoundLog.java) : tick, fichier,
volume, hauteur, position, portee, camera. Ce script remet chaque son au bon instant avec l'attenuation lineaire de
Minecraft (gain = volume x (1 - distance / portee)) et la hauteur (vitesse de lecture), puis encode en MP4 (H.264 + AAC).

usage : python tools/mob_sfx/remix_video.py <log_client> <dossier_images> <prefixe_images> <premier_tick> <sortie.mp4> [images/s]
  images/s : 20 (une image par tick, defaut) ou 20 x SUB pour une vitrine filmee au ralenti (DevDungeonMobShowcase : 40) ;
  les trous de numerotation (rendu trop lent) sont combles par l'image precedente.
  ex.   ... run/logs/latest.log run/screenshots showcase_bourdastre_f 795 bourdastre.mp4
"""
import glob
import json
import os
import re
import subprocess
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import SR, limiter, speed  # noqa: E402

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src', 'main', 'resources', 'assets')
LINE = re.compile(r'\[SNDLOG\] (\d+) (\S+) ([\d.]+) ([\d.]+) (-?[\d.]+) (-?[\d.]+) (-?[\d.]+) ([\d.]+|Infinity) (rel|abs) (-?[\d.]+) (-?[\d.]+) (-?[\d.]+)')


def vanilla_index():
    """Sons vanilla (pas, ambiance) : objets du cache d'assets de Minecraft, s'il existe."""
    for idx in glob.glob(os.path.expanduser('~/.gradle/caches/**/assets/indexes/*.json'), recursive=True) + \
            glob.glob(os.path.expanduser('~/.minecraft/assets/indexes/*.json')):
        objs = os.path.join(os.path.dirname(os.path.dirname(idx)), 'objects')
        data = json.load(open(idx)).get('objects', {})
        return {k: os.path.join(objs, v['hash'][:2], v['hash']) for k, v in data.items()}
    return {}


def sound_file(loc, vidx):
    ns, path = loc.split(':', 1) if ':' in loc else ('minecraft', loc)
    if ns != 'minecraft':
        f = os.path.join(ASSETS, ns, 'sounds', path + '.ogg')
        return f if os.path.exists(f) else None
    return vidx.get(f'minecraft/sounds/{path}.ogg')


def fill_gaps(frames_dir, prefix):
    """Comble les numeros manquants (copie de l'image precedente) pour une suite continue."""
    import shutil
    nums = sorted(int(re.search(r'(\d+)\.png$', f).group(1)) for f in glob.glob(os.path.join(frames_dir, prefix + '*.png')))
    have, filled = set(nums), 0
    for k in range(nums[0], nums[-1]):
        if k + 1 not in have:
            shutil.copyfile(os.path.join(frames_dir, f'{prefix}{k:04d}.png'), os.path.join(frames_dir, f'{prefix}{k + 1:04d}.png'))
            have.add(k + 1)
            filled += 1
    return filled


def main(log, frames_dir, prefix, first_tick, out, fps=20):
    frames = sorted(glob.glob(os.path.join(frames_dir, prefix + '*.png')))
    if not frames:
        raise SystemExit('aucune image ' + prefix)
    filled = fill_gaps(frames_dir, prefix)
    frames = sorted(glob.glob(os.path.join(frames_dir, prefix + '*.png')))
    dur = len(frames) / fps + 2
    mix = np.zeros(int(dur * SR))
    vidx = vanilla_index()
    cache, n, missing = {}, 0, set()
    for line in open(log, encoding='utf-8', errors='replace'):
        m = LINE.search(line)
        if not m:
            continue
        tick, loc = int(m.group(1)), m.group(2)
        if '/music/' in loc or loc.startswith('mmorpg:music/') or m.group(8) == 'Infinity':
            continue                                             # musique et sons d'interface : hors sujet
        vol, pitch = min(1.0, float(m.group(3))), min(2.0, max(0.5, float(m.group(4))))
        p = np.array([float(m.group(i)) for i in (5, 6, 7)])
        cam = np.array([float(m.group(i)) for i in (10, 11, 12)])
        rng = float(m.group(8))
        t = (tick - first_tick) / 20
        if t < 0 or t > dur - 0.1:
            continue
        gain = vol if m.group(9) == 'rel' else vol * max(0.0, 1 - np.linalg.norm(p - cam) / max(rng, 1e-3))
        if gain <= 0.001:
            continue
        f = sound_file(loc, vidx)
        if f is None:
            missing.add(loc)
            continue
        if f not in cache:
            x, sr = sf.read(f, always_2d=True)
            x = x.mean(axis=1)
            if sr != SR:
                x = speed(x, sr / SR)
            cache[f] = x
        y = speed(cache[f], pitch) * gain
        i = int(t * SR)
        e = min(len(mix), i + len(y))
        mix[i:e] += y[:e - i]
        n += 1
    mix = limiter(mix * 0.9, -1.0)
    wav = out[:-4] + '_audio.wav'
    sf.write(wav, np.stack([mix, mix], 1).astype(np.float32), SR)
    pat = os.path.join(frames_dir, prefix + '%04d.png')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(fps), '-start_number', re.search(r'(\d+)\.png$', frames[0]).group(1).lstrip('0') or '0',
                    '-i', pat, '-i', wav, '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-c:a', 'aac', '-b:a', '192k', '-shortest', out],
                   check=True)
    os.remove(wav)
    print(f'{out} : {len(frames)} images ({filled} combles), {fps} images/s, {n} sons poses' + (f', introuvables : {sorted(missing)}' if missing else ''))


if __name__ == '__main__':
    if len(sys.argv) not in (6, 7):
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5], int(sys.argv[6]) if len(sys.argv) == 7 else 20)
