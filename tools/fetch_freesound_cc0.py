# -*- coding: utf-8 -*-
"""Banque de vraies prises de son de terrain CC0 (Freesound) pour les sons des monstres.

Pour chaque requete : recherche Freesound filtree sur la licence Creative Commons 0, triee par pertinence,
verification de la licence sur la page de chaque son, puis telechargement de l'apercu haute qualite (mp3 128 kb/s) dans
tools/_sfx_cache/freesound/<groupe>/<id>.mp3 (dossier ignore par git). Les auteurs sont ajoutes a CREDITS_SONS.md.

    python tools/fetch_freesound_cc0.py            # toute la liste QUERIES
    python tools/fetch_freesound_cc0.py pallastre  # seulement les groupes qui commencent par ce prefixe
"""
import html
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, 'tools', '_sfx_cache', 'freesound')
CREDITS = os.path.join(ROOT, 'CREDITS_SONS.md')
UA = {'User-Agent': 'Mozilla/5.0 (sfx-fetch)'}

# groupe -> (requete, nombre de sons, duree max en s)
QUERIES = {
    'pallastre_spit': ('spit', 8, 6),
    'pallastre_spit_mouth': ('spitting mouth', 6, 6),
    'pallastre_slime': ('slime squelch', 8, 6),
    'pallastre_goo': ('goo splat', 8, 6),
    'pallastre_sizzle': ('sizzle', 8, 30),
    'pallastre_frying': ('frying pan sizzle', 4, 40),
    'pallastre_mud': ('mud bubbles', 6, 40),
    'pallastre_gurgle': ('gurgle throat', 8, 10),
    'pallastre_gargle': ('gargle', 6, 10),
    'pallastre_growl': ('creature growl wet', 8, 10),
    'pallastre_groan': ('monster groan', 8, 10),
    'pallastre_hiss': ('steam hiss', 6, 20),
    'pallastre_snore': ('snore', 6, 20),
}


def get(url, tries=5):
    """Requete polie (pause entre les appels ; attente plus longue si le site limite le debit)."""
    for k in range(tries):
        time.sleep(1.5)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read()
        except Exception as e:
            if k == tries - 1 or getattr(e, 'code', 0) == 404:
                raise
            time.sleep(20 * (k + 1) if getattr(e, 'code', 0) in (403, 429) else 3)


def search(q, n, maxdur):
    out, page = [], 1
    while len(out) < n and page <= 3:
        url = 'https://freesound.org/search/?' + urllib.parse.urlencode(
            {'q': q, 'f': 'license:"Creative Commons 0"', 'page': page})
        h = get(url).decode('utf-8', 'replace')
        for blk in re.findall(r'<div\s+class="bw-player"(.*?)tabindex', h, re.S):
            a = dict(re.findall(r'data-([a-z0-9-]+)="([^"]*)"', blk))
            if 'mp3' not in a or float(a.get('duration', 99)) > maxdur:
                continue
            out.append({'id': a['sound-id'], 'user': html.unescape(a['username']), 'title': html.unescape(a.get('title', '')),
                        'dur': float(a['duration']), 'mp3': a['mp3'].replace('-lq.mp3', '-hq.mp3')})
            if len(out) >= n:
                break
        page += 1
    return out


def licence_cc0(s):
    """Confirme sur la page du son que la licence est bien CC0."""
    h = get('https://freesound.org/people/%s/sounds/%s/' % (urllib.parse.quote(s['user']), s['id'])).decode('utf-8', 'replace')
    return 'publicdomain/zero' in h


def main(prefix=''):
    meta_p = os.path.join(CACHE, 'meta.json')
    os.makedirs(CACHE, exist_ok=True)
    meta = json.load(open(meta_p)) if os.path.exists(meta_p) else {}
    for grp, (q, n, maxdur) in QUERIES.items():
        if not grp.startswith(prefix):
            continue
        d = os.path.join(CACHE, grp)
        os.makedirs(d, exist_ok=True)
        got = 0
        for s in search(q, n, maxdur):
            f = os.path.join(d, s['id'] + '.mp3')
            if not os.path.exists(f):
                try:
                    if not licence_cc0(s):
                        print('  licence non CC0, ignore :', s['id'])
                        continue
                    data = get(s['mp3'])
                except Exception as e:
                    print('  echec', s['id'], e)
                    continue
                open(f, 'wb').write(data)
            meta[s['id']] = {**s, 'group': grp}
            got += 1
        print(grp, got, 'sons', flush=True)
        json.dump(meta, open(meta_p, 'w'), indent=1, ensure_ascii=False)
    json.dump(meta, open(meta_p, 'w'), indent=1, ensure_ascii=False)
    write_credits(meta)


def write_credits(meta):
    txt = open(CREDITS, encoding='utf-8').read() if os.path.exists(CREDITS) else ''
    head = '## Prises de terrain Freesound (CC0)'
    txt = txt.split('\n' + head)[0].rstrip() + '\n\n' + head + '\n\n'
    txt += 'Licence Creative Commons 0 (domaine public), verifiee sur la page de chaque son. Merci aux auteurs :\n\n'
    for s in sorted(meta.values(), key=lambda s: (s['user'].lower(), int(s['id']))):
        txt += '- « %s » par %s : https://freesound.org/people/%s/sounds/%s/\n' % (s['title'], s['user'], s['user'], s['id'])
    open(CREDITS, 'w', encoding='utf-8').write(txt)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '')
