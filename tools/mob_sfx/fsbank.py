# -*- coding: utf-8 -*-
"""Acces aux vraies prises Freesound CC0 (tools/fetch_freesound_cc0.py) pour les recettes « pro ».

Une prise est designee par son groupe et son identifiant Freesound (ex. take('acide_bumblebee', 466795, ...)) : les
identifiants cites dans les recettes servent aussi a ecrire les credits.
"""
import numpy as np

from engine import SR, _decode, cut, fade, files, hit, norm, os, region, semis, CACHE

FS = 'freesound/'


def path(grp, sid):
    return FS + '%s/%s.mp3' % (grp, sid)


def raw(grp, sid):
    """La prise entiere (mono, 44,1 kHz, normalisee)."""
    return norm(_decode(os.path.join(CACHE, files(path(grp, sid))[0])))


def take(grp, sid, start, dur, st=0.0, a=0.004, r=0.06):
    """Un passage [start, start+dur] d'une prise, transpose de st demi-tons (vari-vitesse : la duree change avec la hauteur)."""
    x = raw(grp, sid)
    need = dur * 2 ** (st / 12.0)                       # duree a prelever pour obtenir dur apres transposition
    s = int(start * SR)
    if s + int(need * SR) > len(x):                     # la prise est plus courte : on recule le debut
        s = max(0, len(x) - int(need * SR) - 64)
    y = x[s:s + int(need * SR) + 64]
    y = semis(y, st) if st else y
    return cut(norm(y), 0, dur, a, r)


def loudest(grp, sid, dur, st=0.0, a=0.01, r=0.08, avoid_edges=0.05):
    """Le passage de duree dur le plus fort de la prise (le coeur d'un bourdonnement, d'un rugissement...)."""
    x = raw(grp, sid)
    need = dur * 2 ** (st / 12.0)
    n = int(need * SR)
    if len(x) <= n:
        return take(grp, sid, 0, min(dur, len(x) / SR / 2 ** (st / 12.0)), st, a, r)
    e = np.convolve(x ** 2, np.ones(1024) / 1024, mode='same')
    c = np.cumsum(e)
    lo = int(avoid_edges * len(x))
    hi = max(lo + 1, len(x) - n - lo)
    i = lo + int(np.argmax(c[lo + n:hi + n] - c[lo:hi]))
    return take(grp, sid, i / SR, dur, st, a, r)


def event(grp, sid, i=0, maxlen=0.6, st=0.0, delta=0.12, decay=None):
    """Le i-eme evenement (attaque detectee) d'une prise : un battement d'aile, un claquement, un crachat..."""
    y = hit(path(grp, sid), i, maxlen=maxlen * 2 ** (st / 12.0), delta=delta, decay=decay)
    return norm(semis(y, st)) if st else y


def events(grp, sid, delta=0.12):
    """Instants (s) des attaques detectees d'une prise (pour choisir un evenement)."""
    from engine import _onsets
    return [o / SR for o in _onsets(os.path.join(CACHE, files(path(grp, sid))[0]), delta, 0.08)]


def loop_bed(grp, sid, start, dur, st=0.0):
    """Nappe longue (boucle, ambiance) sans fondu dur."""
    return take(grp, sid, start, dur, st, 0.05, 0.05)
