# -*- coding: utf-8 -*-
"""Telecharge les musiques d'ambiance des donjons (voir build_music.py) depuis OpenGameArt et ecrit leurs credits.

Chaque morceau est l'oeuvre d'un compositeur humain, publie sur OpenGameArt avant 2023 (donc avant les generateurs de musique) et
choisi page par page pour coller au donjon. Seules les licences CC0, CC-BY 3.0 et CC-BY 4.0 sont acceptees ; la licence affichee sur
la page est reverifiee a chaque telechargement. Les fichiers vont dans tools/_sfx_cache/music/<page>/ (ignore par git).
Les credits (obligatoires en CC-BY) sont ecrits dans CREDITS_MUSIQUES.md et dans assets/mmorpg/sounds/music/CREDITS.txt (livre dans le mod).
Aucune dependance externe.

usage : python tools/fetch_music.py [--credits]      (--credits : n'ecrit que les credits, a partir du cache)
"""
import html as htmllib
import io
import json
import os
import re
import sys
import urllib.parse
import urllib.request
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_music import BOSS_TRACKS, TRACKS  # noqa: E402

BASE = 'https://opengameart.org/content/'
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
CACHE = os.path.join(HERE, '_sfx_cache', 'music')
OK_LICENCES = ('CC0', 'CC-BY 3.0', 'CC-BY 4.0')
ALL = {**TRACKS, **{f'boss_{k}': v for k, v in BOSS_TRACKS.items()}}   # ambiance puis theme de l'antre du boss


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Aeloria music fetch)'})
    with urllib.request.urlopen(req, timeout=300) as r:
        return r.read()


def meta(slug):
    page = get(BASE + slug).decode('utf-8', 'replace')

    def f(rx):
        m = re.search(rx, page, re.S)
        return htmllib.unescape(re.sub(r'<[^>]+>', ' ', m.group(1))).strip() if m else ''
    lic = re.findall(r"class='license-name'>([^<]+)<", page)
    return {
        'slug': slug,
        'title': f(r'<title>(.*?) \| OpenGameArt'),
        'author': f(r'field-name-author-submitter.*?<a href="/users/[^"]+">([^<]+)<'),
        'date': f(r'field-name-post-date.*?field-item even">([^<]+)<'),
        'licences': lic,
        'attribution': ' '.join(f(r'Attribution Instructions:.*?field-item even">(.*?)</div>').split()),
        'files': re.findall(r'<a href="(https://opengameart.org/sites/default/files/[^"]+)" type="[^"]*length=\d+', page),
    }


def fetch(slug, wanted):
    out = os.path.join(CACHE, slug)
    os.makedirs(out, exist_ok=True)
    m = meta(slug)
    if not any(l in OK_LICENCES for l in m['licences']) or any('SA' in l or 'GPL' in l for l in m['licences'] if l not in OK_LICENCES):
        raise RuntimeError(f'licence refusee pour {slug} : {m["licences"]}')
    json.dump(m, open(os.path.join(out, '_meta.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if os.path.exists(os.path.join(out, wanted)):
        return m
    for url in m['files']:
        name = urllib.parse.unquote(os.path.basename(url))
        if name == wanted:
            open(os.path.join(out, name), 'wb').write(get(url))
            return m
    for url in m['files']:                                    # le morceau est dans une archive de la page
        if url.lower().endswith('.zip'):
            z = zipfile.ZipFile(io.BytesIO(get(url)))
            for zi in z.infolist():
                if os.path.basename(zi.filename) == wanted:
                    open(os.path.join(out, wanted), 'wb').write(z.read(zi))
                    return m
    raise FileNotFoundError(f'{wanted} introuvable sur {BASE}{slug}')


def credits(metas):
    lines = ['# Crédits des musiques de donjon', '',
             "Une musique d'ambiance et un thème de boss (« boss_… ») par donjon, tous composés par des musiciens (OpenGameArt.org, publiées avant 2023).",
             'Fichiers : `src/main/resources/assets/mmorpg/sounds/music/donjon_<donjon>.ogg` (montés par `tools/build_music.py`).', '']
    txt = ["Musiques d'ambiance des donjons d'Aeloria", '']
    for name, (slug, fn, *_rest) in ALL.items():
        m = metas.get(slug)
        if not m:
            continue
        lic = ', '.join(m['licences'])
        extra = f' — {m["attribution"]}' if m['attribution'] else ''
        lines.append(f'- **{name}** : « {m["title"]} » par {m["author"]} ({lic}) — <{BASE}{slug}>{extra}')
        txt.append(f'{name} : "{m["title"]}" by {m["author"]} ({lic}) - {BASE}{slug}{extra}')
    open(os.path.join(ROOT, 'CREDITS_MUSIQUES.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')
    p = os.path.join(ROOT, 'src', 'main', 'resources', 'assets', 'mmorpg', 'sounds', 'music', 'CREDITS.txt')
    open(p, 'w', encoding='utf-8', newline='\n').write('\n'.join(txt) + '\n')


def main():
    only_credits = '--credits' in sys.argv
    metas = {}
    for name, (slug, fn, *_rest) in ALL.items():
        try:
            if only_credits:
                metas[slug] = json.load(open(os.path.join(CACHE, slug, '_meta.json'), encoding='utf-8'))
            else:
                metas[slug] = fetch(slug, fn)
            print(f'{name:24s} OK  {metas[slug]["author"]} ({", ".join(metas[slug]["licences"])})')
        except Exception as e:                               # noqa: BLE001
            print(f'{name:24s} ECHEC {e}')
    credits(metas)


if __name__ == '__main__':
    main()
