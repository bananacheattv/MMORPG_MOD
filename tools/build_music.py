# -*- coding: utf-8 -*-
"""Musiques d'ambiance : un morceau propre a chaque donjon, compose par un musicien (OpenGameArt, licences CC0 / CC-BY, voir CREDITS_MUSIQUES.md).

Les sources sont recuperees par fetch_music.py (tools/_sfx_cache/music/<page>/). Chaque morceau est debarrasse de ses silences de bord,
ramene a un niveau d'ecoute commun (les passages calmes restent calmes : seul le niveau moyen des passages joues est vise), mis en boucle
(entree et queue faibles retirees, fin fondue sur le debut) et ecrit en OGG stereo dans assets/mmorpg/sounds/music/donjon_<donjon>.ogg ; sounds.json recoit les evenements `mmorpg:dungeon.<donjon>`.
En jeu, DungeonMusicClient le joue en boucle, sans arret.
Chaque antre de boss a aussi son theme epique (donjon_boss_<donjon>.ogg), joue en boucle ; l'ancienne piste commune donjon_boss.ogg
(repli) n'est refaite que si sa source est dans le cache.
Dependances : numpy, scipy, soundfile (libsndfile 1.1 ou plus pour lire le MP3).

usage : python tools/fetch_music.py && python tools/build_music.py [nom | boss_<donjon> ...]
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
# antre du boss : un theme de combat epique propre a chaque donjon (piste « boss_<donjon> », jouee en boucle avec fondu enchaine)
BOSS_TRACKS = {
    'mine_amethyste': ('battle-theme-a', 'battleThemeA.mp3', 0, None),                       # cordes et cors epiques
    'crypte_gobeline': ('theme-of-agrual', 'Theme of Agrual_0.mp3', 0, None),                # percussions tribales et orchestre
    'galion_brumes': ('blackmoor-tides-epic-pirate-battle-theme', 'Blackmoor Tides Loop.wav', 0, None),   # combat de pirates
    'grotte_mycelienne': ('finalbosslair', 'Final_Boss_Lair.ogg', 0, None),                  # antre de boss inquietant
    'jardins_suspendus': ('heroic-demise-updated-version', 'Heroic Demise (New)_0.mp3', 0, None),  # choeurs et orchestre heroiques
    'tombeau_sables': ('fantasy-music-the-eternal-sands', 'the_eternal_sands.ogg', 0, None), # combat aux percussions orientales
    'catacombes': ('colossal-boss-battle-theme', 'Blackmoor Colossus Loop.wav', 0, None), # choeurs et chants sombres
    'forge_naine': ('ironbound', 'Zander Noriega - Ironbound.wav', 30, None),                 # metal lourd, guitares d'acier
    'manoir_hante': ('monstervania-ghost-land', 'MonsterVania - Ghost Land.mp3', 0, None),   # chateau hante facon Castlevania
    'temple_jade': ('blackmoor-ninjas-battle-theme', 'Blackmoor Ninjas (No Vocals).mp3', 0, None),  # taikos et orchestre
    'laboratoire_acide': ('countdown-0', 'Countdown.ogg', 0, None),                          # industriel, metal et machines
    'forteresse_infernale': ('dragged-through-hellfire', 'Zander Noriega - Dragged Through Hellfire.wav', 0, None),  # metal brutal
    'temple_englouti': ('dream-raid-cinematic-action-soundtrack', 'Dream Raid Part I.mp3', 40, None),  # action orchestrale intense
    'bibliotheque_arcanique': ('war-of-the-arcane-18-rpg-tracks', '12 - Sketchy Logic - Duel with the Angel Slayer.mp3', 0, None),
    'colisee_marbre': ('defying-commodus', 'Defying Commodus_0.mp3', 0, None),               # defier l'empereur des gladiateurs
    'sanctuaire_glace': ('epic-endgame-cinematic', 'ChoirChordsBassMaster.wav', 0, None),    # voix de femme, choeurs et cors
    'tour_horloge': ('determined-pursuit-epic-orchestra-loop', 'determined_pursuit_loop.wav', 0, None),  # cordes frenetiques
    'temple_tempetes': ('arclight-epic-orchestralrock-soundtrack', 'ArcLight (192 Kbps).mp3', 0, 228),  # orchestre et rock eclatants
    'cite_silence': ('black-drought', 'Zander Noriega - Black Drought.wav', 110, None),        # cinematique sombre et pesante
    'citadelle_neant': ('wasteland-showdown-battle-music', 'Wasteland Showdown_0.mp3', 0, None),  # combat final colossal
}
# ancienne piste commune de l'antre (repli quand le donjon est inconnu) : source de l'ancien cache des bruitages (fetch_sfx_sources.py)
BOSS = os.path.join(HERE, '_sfx_cache', 'node_55649')
LOOP_FADE = 3.0             # fondu enchaine de la boucle (ambiances et themes de boss)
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


def trim_quiet(x, ratio=0.35, step=0.25):
    """Retire l'entree et la queue trop faibles (intro qui monte, note qui s'eteint) : dans une boucle elles s'entendraient comme un arret."""
    w = int(step * SR)
    rms = np.array([np.sqrt((x[i:i + w] ** 2).mean()) for i in range(0, len(x) - w + 1, w)])
    on = np.nonzero(rms > ratio * np.median(rms))[0]
    return x if len(on) == 0 else x[on[0] * w: (on[-1] + 1) * w]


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


def make_loop(x, fade=LOOP_FADE):
    """Fondu enchaine de la fin sur le debut (puissance constante) : la boucle ne claque pas et ne s'arrete jamais."""
    n = int(fade * SR)
    if n <= 0 or len(x) < 4 * n:
        return x
    t = np.linspace(0, np.pi / 2, n)[:, None]
    return np.concatenate([x[:n] * np.sin(t) + x[-n:] * np.cos(t), x[n:-n]])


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
        write(name, normalise(make_loop(trim_quiet(trim(load(p, t0, t1))))), data)
    for name, (slug, fn, t0, t1) in BOSS_TRACKS.items():
        if names and f'boss_{name}' not in names:
            continue
        p = os.path.join(CACHE, slug, fn)
        if not os.path.exists(p):
            raise FileNotFoundError(f'source introuvable : {p} (lancez fetch_music.py)')
        write(f'boss_{name}', normalise(make_loop(trim_quiet(trim(load(p, t0, t1))))), data)
    import glob
    boss = sorted(glob.glob(os.path.join(BOSS, '*Seamlessly Looping*.wav')))
    if boss and (not names or 'boss' in names):
        write('boss', normalise(load(boss[0])), data)
    with open(os.path.join(ROOT, 'sounds.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, indent=2)


if __name__ == '__main__':
    generate(set(sys.argv[1:]))
