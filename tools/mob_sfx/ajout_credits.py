# -*- coding: utf-8 -*-
"""Ajoute a CREDITS_SONS.md les prises Freesound citees par une recette et pas encore creditees, sans toucher aux autres
lignes (un conteneur neuf n'a pas tout le cache : `fetch_freesound_cc0.py --credits` y perdrait des credits).

Usage : python tools/mob_sfx/ajout_credits.py tools/mob_sfx/mobs_donjons.py"""
import os
import re
import sys
import urllib.parse

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import fetch_freesound_cc0 as f  # noqa: E402

HEAD = '## Prises de terrain Freesound (CC0)'


def main(recette):
    meta = f.load_meta()
    txt = open(f.CREDITS, encoding='utf-8').read()
    have = set(re.findall(r'/sounds/(\d+)/', txt))
    src = open(recette, encoding='utf-8').read()
    ids = sorted(i for i in set(re.findall(r'\b(\d{3,7})\b', src)) if i in meta and i not in have)
    before, _, after = txt.partition('\n' + HEAD)
    m = re.search(r'\n## ', after)
    tail, body = (after[m.start():], after[:m.start()]) if m else ('', after)
    lines = [l for l in body.split('\n') if l.startswith('- « ')]
    for i in ids:
        s = meta[i]
        lines.append('- « %s » par %s : https://freesound.org/people/%s/sounds/%s/' % (s['title'], s['user'], urllib.parse.quote(s['user']), s['id']))
    lines.sort(key=lambda l: (re.search(r' par (.*) : https', l).group(1).lower(), int(re.search(r'/sounds/(\d+)/', l).group(1))))
    pre = body.split('\n- « ')[0]
    open(f.CREDITS, 'w', encoding='utf-8', newline='\n').write(before + '\n' + HEAD + pre + '\n' + '\n'.join(lines) + '\n' + tail)
    print('credits ajoutes :', ', '.join(ids) or 'aucun')


if __name__ == '__main__':
    main(sys.argv[1])
