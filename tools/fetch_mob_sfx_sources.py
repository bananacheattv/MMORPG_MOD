# -*- coding: utf-8 -*-
"""Telecharge les enregistrements libres (CC0) utilises par tools/mob_sfx/ pour les sons des monstres.

Meme regle que fetch_sfx_sources.py : seule une page OpenGameArt dont la licence affichee est « CC0 » est telechargee.
Cache : tools/_sfx_cache/ (ignore par git), un dossier par page, archives zip decompressees.
La liste des sources est ecrite dans CREDITS_SONS.md, section « Sons des monstres » (le reste du fichier est garde).

usage : python tools/fetch_mob_sfx_sources.py [dossier_de_cache]
"""
import io
import os
import re
import sys
import urllib.parse
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_sfx_sources import BASE, EXT, ROOT, get, licence_ok, meta  # noqa: E402

PAGES = [
    # voix de creatures (grognements, rales, cris, souffles)
    '80-cc0-creature-sfx', '80-cc0-creture-sfx-2', 'monster-sound-effects-pack', 'monster-sound-effects-2', 'monster-sound-pack-volume-1',
    'cc0-deep-monster-roar', '16-monster-growls', '6-monstrous-growls', 'dog-growl', 'dog-growls', 'dog-snarl-grunt-grumble',
    'wolf-monster-sound', 'animal-or-beast-sounds', 'monster-snarls', 'insect-sounds', 'insect-or-alien-scream', 'zombie-spider-and-monster',
    'single-bee-sound', 'large-wings-flap', 'dragon-flap-0', 'ghost-breath', 'ghost-monster-voice-moaning-growling',
    'zombie-skeleton-monster-voice-effects', 'undead-sound-effects', 'dog-running-0',
    # matieres humides (acide, bave, miel, flaques)
    '40-cc0-water-splash-slime-sfx', '25-cc0-mud-sfx', '8-wet-squish-slurp-impacts', 'bubbles-pop', 'boiling-water-loops',
    'steam-release-sounds', 'fly-swatter-squish-sound', 'swamp-environment-audio',
    # os, chocs, craquements
    'a-lotta-bones-sound-fx', 'bones-rattle', 'bones-2', 'skeletonsfxshortpack', 'walking-skeleton', 'deep-bone-crackbreak-sfx',
    'fleshy-bone-breaksnap-sfx', 'crunching-bones', '75-cc0-breaking-falling-hit-sfx', '5-break-crunch-impacts', '37-hitspunches',
    # bruitages (feuilles, sable, terre, souffles d'air)
    '20-rustles-dry-leaves', 'leaves-cracking-and-crumbling', 'growth-spell', 'sand-step-movement-sounds-yo-frankie',
    'water-splash-and-sand-footsteps', 'fantozzis-footsteps-grasssand-stone', 'different-steps-on-wood-stone-leaves-gravel-and-mud',
    'swishes-sound-pack', 'air-whoosh',
    # gobelins, armes, arcs
    'goblins-sound-pack', 'goblin-cackle', 'goblin-scream', 'goblin-death', 'goblin-breathing', '20-sword-sound-effects-attacks-and-clashes',
    '3-melee-sounds', '80-cc0-rpg-sfx', '50-rpg-sound-effects', 'rpg-sound-pack', 'archers-shooting', 'arrow-hit-twang', 'bow-arrow-shot',
    'fleshy-fight-sounds',
    # electricite, orage, rapaces
    'electric-buzz', 'electricity-game-sound-pack', 'electricity-sound-effects-0', 'force-field-electric-hum', 'sfx-circuit-breaker',
    'thunder', 'thunder-very-close-rain-01', 'rain-long-thunder', 'bald-eagle-screams', 'osprey-sound', 'crow-caw', 'crow', 'vulture-imitation', 'medieval-sound-effects-weapon-textures', 'knife-sharpening-slice-1', 'knife-sharpening-slice-2', 'short-wind-sound', 'wind-whoosh-loop', '100-cc0-sfx', '100-cc0-sfx-2',
    # famille de feu (flammes, lave, roche, rires, corbeaux, reptiles, molosses)
    'fireplace-sound-loop', 'fire-crackling', 'catching-fire', 'flare-ignition', 'fire-staff-sound-effects', 'fireball-1',
    'chunky-explosion', 'explosion-0', 'muffled-distant-explosion', 'bubble-sound-effects', 'sand-spell', 'alien-sounds-0',
    'breaking-rock', 'cave-in', 'moving-boulder', 'evil-laugh', 'sinister-laugh', 'evil-laughter', 'crows-singing',
    't-rex-calls', 'small-dino-raspy-calls', 'big-scary-troll-sounds', 'retro-monster-roar', 'dog-sounds', 'dog-barking-mono',
    'bear-growls', 'gorilla-sounds',
    # famille des glaces (neige, glace, vent, cerf, yeti, ours, rapaces)
    '4-dry-snow-steps', '41-snow-shoe-steps', '9-wet-snow-steps', 'walking-on-snow-sound', 'freeze-spell-0', 'ice-breakingshattering',
    'ice-spells', '25-sounds-from-avalanche-minigame', 'mild-wind-background-noise', 'space-winds', 'low-rumbling', 'horse-trotting',
    'camel-groan', 'birdcricketfrog-and-mosquito-sounds', 'bat-screeches',
    # famille de l'End : magie du neant, portails, cristaux, roche
    '3-dark-magic-spells', '8-magic-attacks', 'magic-sfx-sample', 'energy-drain', 'fire-evil-spell', 'teleport-spell', '4-space-portal-sounds',
    'portal-sound', 'crystal-voices', 'magic-smite', 'magic-missiles', 'big-monster-moan', 'space-creature-sfx-pack', 'rumbling-sound-effects',
    'earth-element-magic-spell', 'torch-fire-spell', 'synthesized-fire-sound-effect', 'shimmer-glitter-magic', 'explosions-4', 'scary-echoey-horn-esque-sound', 'time-magic',
    'gravity-inverter', 'dreamscape-drone', '4-atmospheric-ghostly-loops', 'spell-4-fire', 'wall-impact',
    # competences du joueur (sorts, chocs d'armes, bouclier, soins, teleportation, terre, electricite)
    'magic-spell-sfx', 'energy-drain', 'teleport-spell', 'cure-magic', 'flight-or-spell-sound', 'portal-sound', '10-impactshield-blocks',
    'war-horns', 'pleasing-bell-sound-effect', 'wind-chimes', 'grunts-male-death-and-pain', 'jump-landing', 'misc-sfx-pack',
    'magic-words-healing-sound-effect', 'spell-sounds', 'earth-element-magic-spell', 'atmospheric-interaction-sound-pack',
    '25-cc0-bang-firework-sfx', 'fantasy-sound-effects-tinysized-sfx', 'light-sabre-sounds', 'synthesized-explosion', 'random-sfx',
]
SECTION = '## Sons des monstres'


def fetch(cache):
    credits = []
    for slug in PAGES:
        out = os.path.join(cache, slug)
        url = f'{BASE}/content/{slug}'
        try:
            page = get(url).decode('utf-8', 'replace')
        except Exception as e:                                   # noqa: BLE001
            print('ECHEC page', slug, e)
            continue
        if not licence_ok(page):
            print('IGNORE (licence non CC0)', slug)
            continue
        credits.append(meta(page, slug) + (url,))
        if os.path.isdir(out) and os.listdir(out):
            continue
        urls = []
        for u in re.findall(r'https?://opengameart\.org/sites/default/files/[^"\'<> ]+', page):
            low = u.lower().split('?')[0]
            if low.endswith(EXT) and '/audio_preview/' not in low and '/styles/' not in low and u not in urls:
                urls.append(u)
        os.makedirs(out, exist_ok=True)
        for u in urls:
            name = urllib.parse.unquote(u.split('/')[-1])
            try:
                data = get(u)
            except Exception as e:                               # noqa: BLE001
                print('  echec', u, e)
                continue
            if name.lower().endswith('.zip'):
                try:
                    zipfile.ZipFile(io.BytesIO(data)).extractall(os.path.join(out, name[:-4]))
                except zipfile.BadZipFile:
                    print('  zip invalide', name)
            else:
                with open(os.path.join(out, name), 'wb') as f:
                    f.write(data)
        print('ok', slug, len(urls), 'fichier(s)')
    return credits


def write_credits(credits):
    path = os.path.join(ROOT, 'CREDITS_SONS.md')
    text = open(path, encoding='utf-8').read() if os.path.exists(path) else '# Sources des effets sonores\n'
    text, _, after = text.partition('\n' + SECTION)
    m = re.search(r'\n## ', after)                      # sections suivantes (ex. prises Freesound) : gardees
    tail = after[m.start():] if m else ''
    text = text.rstrip('\n') + '\n\n'
    text += (SECTION + '\n\nLes sons des monstres (`sounds/<monstre>/`) et des competences (`sounds/competence/`) sont montes par `tools/mob_sfx/` (decoupe, couches, hauteur, '
             'filtres, espace) a partir de ces enregistrements **CC0** (domaine public) d\'OpenGameArt.org. Aucune attribution n\'est exigee.\n\n')
    for title, author, url in credits:
        text += f'- **{title}** — {author} — <{url}>\n'
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text + tail)
    print('credits ecrits :', path)


if __name__ == '__main__':
    cache = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '_sfx_cache')
    os.makedirs(cache, exist_ok=True)
    write_credits(fetch(cache))
