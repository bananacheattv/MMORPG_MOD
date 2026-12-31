# -*- coding: utf-8 -*-
"""Style des mobs du Temple de Jade : jade poli, laque vermillon, or imperial, papier huile, soie et ecailles."""
import entity_kit as ek
from entity_kit import pal, Mat, scratches, blotches

P_JADE = pal('#08251c', '#0f3e2e', '#1a5c42', '#2a8058', '#46a672', '#76cc96', '#b6f0c8')
P_PALE = pal('#3a6a52', '#5a9274', '#82b898', '#aed8bc', '#d4f0da', '#f2fff4')
P_OR = pal('#2a1a02', '#4e3406', '#7a560c', '#a87c14', '#d4a624', '#f8d450', '#fff2a8')
P_ROUGE = pal('#200504', '#3c0a08', '#62120c', '#8c1e12', '#b8301a', '#e0522a', '#ff8a50')
P_BLANC = pal('#5a5660', '#86828c', '#b0acb4', '#d4d2d8', '#eeecf0', '#ffffff')
P_NOIR = pal('#0a080a', '#141014', '#201a20', '#2e262e', '#403640', '#584c56')
P_PEAU = pal('#3c1e10', '#64361c', '#8c522e', '#b07044', '#cc905e', '#e8b482')
P_PAPIER = pal('#6a1a08', '#a0300c', '#d05414', '#f08020', '#ffac3c', '#ffd878', '#fff4c8')
P_FEU = pal('#104858', '#1c7c8c', '#30b4b4', '#64e0cc', '#b0fae4', '#f0fffa')
P_EAU = pal('#0a3050', '#14507c', '#2478a8', '#40a4cc', '#7cd0e8', '#d0f4ff')

VEINES = blotches(1.4, (P_PALE[3], P_PALE[2]), (0.5, 1.0))

JADE = Mat(P_JADE, level=0.55, noise=0.22, scale=(2, 4), grad=0.35, up=0.28, down=-0.3, rim=0.26, decos=[VEINES, scratches(2, P_JADE[6])])
JADE_S = Mat(P_JADE, level=0.38, noise=0.18, scale=(2, 3), grad=0.3, up=0.22, down=-0.3, rim=0.2)
PALE = Mat(P_PALE, level=0.6, noise=0.14, scale=2.0, grad=0.3, up=0.22, down=-0.25, rim=0.2)
OR = Mat(P_OR, level=0.55, noise=0.16, scale=2.0, grad=0.3, up=0.3, down=-0.3, rim=0.26)
ROUGE = Mat(P_ROUGE, level=0.55, noise=0.14, scale=(2, 4), grad=0.3, up=0.22, down=-0.3, rim=0.2)
BLANC = Mat(P_BLANC, level=0.68, noise=0.16, scale=(1, 3), grad=0.3, up=0.2, down=-0.22, rim=0.16)
NOIR = Mat(P_NOIR, level=0.55, noise=0.14, scale=(2, 3), grad=0.3, up=0.25, down=-0.3, rim=0.2)
PEAU = Mat(P_PEAU, level=0.58, noise=0.1, scale=2.0, grad=0.25, up=0.2, down=-0.25, rim=0.14)
PAPIER = Mat(P_PAPIER, level=0.62, noise=0.18, scale=(1, 6), grad=0.2, up=0.1, rim=0.16, glow=True)
FEU = Mat(P_FEU, level=0.66, noise=0.4, scale=1.3, grad=0.4, up=0.2, glow=True)
EAU = Mat(P_EAU, level=0.62, noise=0.3, scale=(2, 4), grad=0.3, up=0.25, rim=0.3)
YEUX_OR = Mat(P_OR, level=0.85, noise=0.1, scale=1.0, glow=True)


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
if not getattr(ek.Model, '_jade_entier', False):
    _cube = ek.Model.cube

    def _entier(self, bone, name, origin, size, *a, **k):
        import math
        return _cube(self, bone, name, origin, tuple(max(1, math.ceil(s - 1e-6)) for s in size), *a, **k)

    ek.Model.cube = _entier
    ek.Model._jade_entier = True
