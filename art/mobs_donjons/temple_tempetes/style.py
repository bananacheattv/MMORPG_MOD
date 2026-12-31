# -*- coding: utf-8 -*-
"""Style des mobs du Temple des Tempetes : marbre, or pale, nuages d'orage et foudre."""
import entity_kit as ek
from entity_kit import pal, Mat, scratches, blotches

P_MARBRE = pal('#4a4e62', '#6e748c', '#969cb4', '#bcc2d6', '#dee2ee', '#ffffff')
P_OR = pal('#2e2004', '#5e440c', '#927018', '#c29c2c', '#eac854', '#fff0ac')
P_BRONZE = pal('#1c140e', '#382618', '#5a3e26', '#825c38', '#aa7e50', '#d4a874')
P_NUAGE = pal('#1c2038', '#303856', '#485478', '#66749c', '#8c9abe', '#bcc8e4')
P_BLANC = pal('#707890', '#98a0b8', '#bec6da', '#dce2f0', '#f2f4fc', '#ffffff')
P_NUIT = pal('#080a1c', '#101634', '#1c2856', '#2c3e7c', '#425aa4', '#607cc8')
P_FOUDRE = pal('#0c2a6a', '#1450b0', '#2884e8', '#54c0ff', '#a8ecff', '#ffffff')
P_PEAU = pal('#0e1c44', '#1a3270', '#2a4e9c', '#4472c4', '#6a9ae0', '#9cc4f4')
P_PLUME = pal('#14182c', '#262e4e', '#3c4874', '#586894', '#7c8cb4', '#a8b8d8')

MARBRE = Mat(P_MARBRE, level=0.66, noise=0.16, scale=(3, 2), grad=0.35, up=0.3, down=-0.3, rim=0.4, decos=[scratches(3, P_MARBRE[1])])
OR = Mat(P_OR, level=0.6, noise=0.2, scale=(2, 2), grad=0.4, up=0.3, down=-0.3, rim=0.45, decos=[scratches(2, P_OR[5])])
BRONZE = Mat(P_BRONZE, level=0.55, noise=0.22, scale=(2, 3), grad=0.35, up=0.3, down=-0.3, rim=0.4)
NUAGE = Mat(P_NUAGE, level=0.55, noise=0.3, scale=(3, 3), grad=0.55, up=0.35, down=-0.35, rim=0.25, decos=[blotches(4, [P_NUAGE[4], P_NUAGE[2]])])
BLANC = Mat(P_BLANC, level=0.66, noise=0.2, scale=(3, 2), grad=0.35, up=0.3, down=-0.3, rim=0.3)
NUIT = Mat(P_NUIT, level=0.55, noise=0.18, scale=(1, 3), grad=0.4, up=0.25, down=-0.3, rim=0.35)
PEAU = Mat(P_PEAU, level=0.6, noise=0.22, scale=(2, 2), grad=0.4, up=0.3, down=-0.3, rim=0.4)
PLUME = Mat(P_PLUME, level=0.58, noise=0.3, scale=(1, 3), grad=0.4, up=0.3, down=-0.3, rim=0.35)
NOIR = Mat(P_NUIT, level=0.12, noise=0.1, scale=(2, 2), grad=0.1)
FOUDRE = Mat(P_FOUDRE, level=0.72, noise=0.35, scale=(1, 3), grad=0.35, up=0.2, down=-0.1, glow=True)
YEUX = Mat(pal('#705000', '#b08800', '#f0c810', '#ffe850', '#fff8b0', '#ffffff'), level=0.88, noise=0.1, scale=1.0, glow=True)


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


# tailles entieres (box UV)
if not getattr(ek.Model, '_fort_entier', False):
    _cube = ek.Model.cube

    def _entier(self, bone, name, origin, size, *a, **k):
        import math
        return _cube(self, bone, name, origin, tuple(max(1, math.ceil(s - 1e-6)) for s in size), *a, **k)

    ek.Model.cube = _entier
    ek.Model._fort_entier = True
