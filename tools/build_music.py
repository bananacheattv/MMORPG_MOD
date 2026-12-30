# -*- coding: utf-8 -*-
"""Musiques d'ambiance : un morceau propre a chaque donjon, compose par un musicien (OpenGameArt, licences CC0 / CC-BY, voir CREDITS_MUSIQUES.md).

Les sources sont recuperees par fetch_music.py (tools/_sfx_cache/music/<page>/). Chaque morceau est debarrasse de ses silences de bord,
ramene a un niveau d'ecoute commun (les passages calmes restent calmes : seul le niveau moyen des passages joues est vise), fondu en
sortie et ecrit en OGG stereo dans assets/mmorpg/sounds/music/donjon_<donjon>.ogg ; sounds.json recoit les evenements `mmorpg:dungeon.<donjon>`.
En jeu, DungeonMusicClient joue le morceau en entier puis laisse 15 a 35 s de silence avant de le reprendre.
La piste de l'antre du boss (donjon_boss.ogg) n'est refaite que si sa source est dans le cache.
Dependances : numpy, scipy, soundfile (libsndfile 1.1 ou plus pour lire le MP3).

usage : python tools/fetch_music.py && python tools/build_music.py [nom ...]
"""
import json
import os
import sys

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', 'src', 'main', 'resources', 'assets', 'mmorpg')
OUT = os.path.join(ROOT, 'sounds', 'music')
CACHE = os.path.join(HERE, '_sfx_cache', 'music')

# donjon -> (page OpenGameArt, fichier, debut en s, fin en s ou None) ; pourquoi ce morceau colle au donjon
TRACKS = {
    # gobelins dans une mine ou « la pierre chante » : textures de pierre, cloches et arpeges cristallins
    'mine_amethyste': ('crystal-cave-song18', 'song18_0.mp3', 0, None),
    # tertre royal pille devenu repaire : percussions tribales sourdes
    'crypte_gobeline': ('tribal-music', 'green_forests_1.ogg', 0, None),
    # navire echoue dans une grotte marine : exploration marine sombre, orgue et cordes
    'galion_brumes': ('ocean-music-pack', '01_exploring_the_ocean.wav', 0, None),
    # foret de champignons lumineux : nappe mysterieuse et magique
    'grotte_mycelienne': ('magical-forest', 'Magical Forest.mp3', 0, None),
    # serres royales rendues aux ronces : harpe, pizzicati et cordes d'un jardin ensorcele
    'jardins_suspendus': ('loop-lonely-witch', 'Lonely Witch_0.ogg', 0, None),
    # tombeau d'un roi du desert : cordes et percussions orientales
    'tombeau_sables': ('shifting-sands-of-ma-kali', 'Shifting Sands of Ma-Kali.ogg', 0, None),
    # cathedrale souterraine « ou les morts tiennent l'orgue » : fugue baroque pour orgue
    'catacombes': ('specters-of-the-enclave', 'Specters of the Enclave.mp3', 0, None),
    # forge profonde ou les marteaux battent seuls : musique sombre de forge
    'forge_naine': ('forging-flames-cinematic-dark', 'forging_flames.mp3', 0, None),
    # « les invites du dernier bal » : valse orchestrale dissonante de maison hantee
    'manoir_hante': ('dissonant-waltz', 'DissonantWaltz.ogg', 0, None),
    # temple de jade aux mille marches : erhu et cordes d'Asie
    'temple_jade': ('views-from-atop-the-jade-kings-throne', 'Views From Atop the Jade Kings Throne.ogg', 0, None),
    # laboratoire d'alchimistes fondus : orgue gothique et cordes de savant fou
    'laboratoire_acide': ('the-mad-scientist', 'mad scientist_0.mp3', 0, None),
    # citadelle de braise au-dessus de la fournaise : orchestre lourd, chaud et volcanique
    'forteresse_infernale': ('theme-of-com-mecha', 'Welcome to Com-Mecha.mp3', 0, None),
    # temple sous la mer : ambiance sous-marine lente
    'temple_englouti': ('underwater-theme-ii', 'Underwater Theme II.ogg', 0, None),
    # livres qui se lisent entre eux : theme mystique
    'bibliotheque_arcanique': ('mystical-theme', 'мистичная тема.mp3', 0, None),
    # colisee ou les jeux continuent : choeurs et orchestre epiques
    'colisee_marbre': ('fantasy-choir-3-orchestral-pieces', 'Fantasy Choir 2.wav', 0, None),
    # palais de givre « ou le rayon de lune sert de cle » : lune montante, vent froid, piano
    'sanctuaire_glace': ('fantasy-rising-moon', 'Rising_Moon_0.mp3', 0, None),
    # tour de rouages pieges : cordes victoriennes etranges, facon steampunk
    'tour_horloge': ('victoriana-loop', 'Victoriana Loop_2.mp3', 0, None),
    # iles de marbre tenues par la foudre : choeur, timbales et orchestre sombres
    'temple_tempetes': ('dark-descent-extended-cut', 'Dark Descent (Extended Cut)_0.mp3', 0, None),
    # cite engloutie ou personne ne parle : nappe solitaire, presque rien
    'cite_silence': ('lonelyhood', 'Lonelyhood.ogg', 0, None),
    # couronne au-dessus du vide : drone spatial froid et inquietant
    'citadelle_neant': ('background-space-track', 'MyVeryOwnDeadShip.ogg', 0, None),
}
# antre du boss (commune a tous les donjons) : source de l'ancien cache des bruitages (fetch_sfx_sources.py)
BOSS = os.path.join(HERE, '_sfx_cache', 'node_55649')
TARGET_RMS = 0.075          # niveau moyen des passages joues
SILENCE = 10 ** (-55 / 20)  # en dessous : silence de bord, retire


def load(path, t0=0, t1=None):
    x, sr = sf.read(path, always_2d=True)
    if sr != SR:
        g = np.gcd(sr, SR)
        x = resample_poly(x, SR // g, sr // g, axis=0)
    if x.shape[1] == 1:
        x = np.repeat(x, 2, axis=1)
    x = x[:, :2]
    return x[int(t0 * SR): len(x) if t1 is None else int(t1 * SR)]


def trim(x):
    """Retire le silence du debut et de la fin (un morceau qui demarre apres 3 s de vide parait casse en jeu)."""
    env = np.abs(x).max(1)
    on = np.nonzero(env > SILENCE)[0]
    return x if len(on) == 0 else x[max(0, on[0] - 441): on[-1] + 4410]


def fades(x, fin=0.03, fout=2.0):
    n_in, n_out = int(fin * SR), min(int(fout * SR), len(x) // 4)
    y = x.copy()
    y[:n_in] *= np.linspace(0, 1, n_in)[:, None]
    y[-n_out:] *= np.cos(np.linspace(0, np.pi / 2, n_out))[:, None]
    return y


def normalise(x):
    """Vise le niveau moyen des passages joues (fenetres de 0,4 s au-dessus de -40 dB) : un morceau aux longs silences n'est pas pousse a fond."""
    w = int(0.4 * SR)
    blocks = [x[i:i + w] for i in range(0, len(x) - w, w)]
    rms = np.array([np.sqrt((b ** 2).mean()) for b in blocks]) if blocks else np.array([np.sqrt((x ** 2).mean())])
    loud = rms[rms > 0.01]
    level = np.sqrt((loud ** 2).mean()) if len(loud) else rms.max()
    y = x * (TARGET_RMS / (level + 1e-9))
    peak = np.abs(y).max()
    if peak > 0.95:                                  # limiteur doux
        y = np.tanh(y / peak * 1.2) / np.tanh(1.2) * 0.95
    return y


def write(name, x, data):
    fn = f'donjon_{name}.ogg'
    # ecriture par blocs : l'encodeur Vorbis de libsndfile deborde de sa pile sur un long morceau ecrit d'un coup (Windows)
    with sf.SoundFile(os.path.join(OUT, fn), 'w', SR, 2, format='OGG', subtype='VORBIS', compression_level=0.55) as out:
        for i in range(0, len(x), 8192):
            out.write(x[i:i + 8192].astype(np.float32))
    data[f'dungeon.{name}'] = {'category': 'music', 'sounds': [{'name': f'mmorpg:music/donjon_{name}', 'stream': True}]}
    print(f'{fn:36s} {len(x) / SR:6.1f} s  {os.path.getsize(os.path.join(OUT, fn)) // 1024} Ko')


def generate(names):
    os.makedirs(OUT, exist_ok=True)
    data = json.load(open(os.path.join(ROOT, 'sounds.json'), encoding='utf-8'))
    for name, (slug, fn, t0, t1) in TRACKS.items():
        if names and name not in names:
            continue
        p = os.path.join(CACHE, slug, fn)
        if not os.path.exists(p):
            raise FileNotFoundError(f'source introuvable : {p} (lancez fetch_music.py)')
        write(name, normalise(fades(trim(load(p, t0, t1)))), data)
    import glob
    boss = sorted(glob.glob(os.path.join(BOSS, '*Seamlessly Looping*.wav')))
    if boss and (not names or 'boss' in names):
        write('boss', normalise(load(boss[0])), data)
    with open(os.path.join(ROOT, 'sounds.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, indent=2)


if __name__ == '__main__':
    generate(set(sys.argv[1:]))
