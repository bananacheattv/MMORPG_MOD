# -*- coding: utf-8 -*-
"""Style des mobs de la Bibliotheque Arcanique : cuirs anciens, parchemin, dorures, encre violette, lueurs arcanes."""
import entity_kit as ek
from entity_kit import pal, Mat, scratches, blotches

P_PARCH = pal('#3c2c18', '#6a5230', '#9a8050', '#c4ac74', '#e4d29c', '#fbf0c8')
P_CUIR = pal('#200608', '#3e0e12', '#62181c', '#8c2826', '#b04030', '#d46444')
P_BLEU = pal('#080a22', '#10163e', '#1a2660', '#283c88', '#3c58b0', '#6080d8')
P_VERT = pal('#06140e', '#0e281c', '#18422a', '#245e3a', '#367c48', '#56a05c')
P_OR = pal('#2c1c04', '#583c08', '#8c6412', '#c09424', '#e8c444', '#fff088')
P_ENCRE = pal('#04020c', '#0c0820', '#171038', '#251a54', '#3a2a78', '#5640a4')
P_ARCANE = pal('#0c0a40', '#1c2080', '#3448c0', '#5880f0', '#90bcff', '#e0f0ff')
P_PLUME = pal('#10303a', '#1c5c66', '#349094', '#64c0b8', '#a8e4d4', '#eafff4')

PARCH = Mat(P_PARCH, level=0.65, noise=0.16, scale=(3, 1), grad=0.25, up=0.2, down=-0.2, rim=0.16)
ECRIT = Mat(P_PARCH, level=0.68, noise=0.12, scale=(3, 1), grad=0.2, up=0.2, down=-0.2, rim=0.12, decos=[scratches(5, P_ENCRE[2])])
CUIR = Mat(P_CUIR, level=0.55, noise=0.22, scale=(2, 2), grad=0.35, up=0.25, down=-0.3, rim=0.3)
BLEU = Mat(P_BLEU, level=0.55, noise=0.22, scale=(2, 2), grad=0.35, up=0.25, down=-0.3, rim=0.3)
VERT = Mat(P_VERT, level=0.55, noise=0.22, scale=(2, 2), grad=0.35, up=0.25, down=-0.3, rim=0.3)
OR = Mat(P_OR, level=0.55, noise=0.25, scale=(2, 2), grad=0.3, up=0.3, down=-0.3, rim=0.32)
ENCRE = Mat(P_ENCRE, level=0.55, noise=0.25, scale=(2, 3), grad=0.4, up=0.3, down=-0.25, rim=0.42)
TACHES = Mat(P_ENCRE, level=0.5, noise=0.22, scale=(2, 3), grad=0.3, up=0.25, down=-0.25, rim=0.35, decos=[blotches(1.3, (P_ARCANE[2], P_ARCANE[3]), (0.3, 0.8))])
PLUME = Mat(P_PLUME, level=0.6, noise=0.14, scale=(1, 4), grad=0.3, up=0.25, down=-0.25, rim=0.28)
LUEUR = Mat(P_ARCANE, level=0.65, noise=0.35, scale=1.5, grad=0.35, up=0.2, glow=True)
YEUX = Mat(P_OR, level=0.9, noise=0.1, scale=1.0, glow=True)

def S(base, d):
    out = dict(base)
    out.update(d)
    return out


def poser(dos):
    """Cles de pose : pour les os du dos, x > 0 = se penche en avant."""
    def P(a, frames, channel='rotation', interp=None, bones=None):
        if channel == 'rotation':
            frames = [(f[0], {k: ((-v[0], v[1], v[2]) if k in dos else v) for k, v in f[1].items()}) + tuple(f[2:]) for f in frames]
        return ek.key_poses(a, frames, channel, interp, bones)
    return P


def hauteur(P, a, bone, keys):
    P(a, [(t, {bone: (0, y, 0)}) for t, y in keys], 'position', bones=[bone])


# tailles entieres (box UV) : les demi-pixels des croquis sont arrondis au-dessus
if not getattr(ek.Model, '_fort_entier', False):
    _cube = ek.Model.cube

    def _entier(self, bone, name, origin, size, *a, **k):
        import math
        return _cube(self, bone, name, origin, tuple(max(1, math.ceil(s - 1e-6)) for s in size), *a, **k)

    ek.Model.cube = _entier
    ek.Model._fort_entier = True
