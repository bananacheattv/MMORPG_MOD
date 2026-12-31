# -*- coding: utf-8 -*-
"""Style des mobs du Temple Englouti : peau des abysses, ecailles de jade marin, nacre, bronze vert-de-gris, lueurs cyan."""
import entity_kit as ek
from entity_kit import pal, Mat, scratches, blotches

P_PEAU = pal('#04141a', '#0a2a34', '#10464e', '#196864', '#2c8c7a', '#4cb494')
P_ABYSSE = pal('#06060e', '#0e1020', '#171a34', '#22264a', '#323862', '#474e7e')
P_VENTRE = pal('#2a2a1c', '#4c4a2e', '#767040', '#a29a58', '#cac078', '#e8e0a0')
P_NACRE = pal('#3a2c38', '#685064', '#987c92', '#c4aab8', '#e6d2d6', '#fbf0ea')
P_CORAIL = pal('#2c060c', '#56101a', '#8a1e28', '#c03a34', '#e66444', '#fa9a68')
P_BRONZE = pal('#0c140e', '#1c2e20', '#2e4a34', '#4a6a44', '#8a7c38', '#c4a84c')
P_LUEUR = pal('#04303c', '#08647a', '#10a0b4', '#30d8dc', '#80fcf0', '#e0fffa')
P_GELEE = pal('#1a0e38', '#2e1c62', '#4a3090', '#6c4cc0', '#9478e4', '#c0acfa')
P_OS = pal('#20201a', '#403e30', '#66624a', '#928c6a', '#bcb490', '#e4dec0')

PEAU = Mat(P_PEAU, level=0.55, noise=0.2, scale=(2, 3), grad=0.35, up=0.25, down=-0.3, rim=0.24, decos=[scratches(2, P_PEAU[1])])
TACHES = Mat(P_PEAU, level=0.45, noise=0.22, scale=(2, 3), grad=0.3, up=0.25, down=-0.3, rim=0.2, decos=[blotches(1.3, (P_LUEUR[2], P_LUEUR[3]), (0.3, 0.8))])
ABYSSE = Mat(P_ABYSSE, level=0.55, noise=0.22, scale=(2, 3), grad=0.35, up=0.25, down=-0.3, rim=0.28)
VENTRE = Mat(P_VENTRE, level=0.55, noise=0.16, scale=(3, 2), grad=0.3, up=0.2, down=-0.25, rim=0.2)
NACRE = Mat(P_NACRE, level=0.6, noise=0.14, scale=(2, 4), grad=0.3, up=0.28, down=-0.25, rim=0.26)
RAYE = Mat(P_NACRE, level=0.6, noise=0.14, scale=2.0, grad=0.3, up=0.25, down=-0.25, rim=0.24, decos=[blotches(1.6, (P_CORAIL[2], P_CORAIL[3]), (0.5, 1.4))])
CORAIL = Mat(P_CORAIL, level=0.55, noise=0.18, scale=(2, 3), grad=0.35, up=0.25, down=-0.3, rim=0.24)
BRONZE = Mat(P_BRONZE, level=0.55, noise=0.3, scale=(2, 3), grad=0.3, up=0.28, down=-0.3, rim=0.3)
LUEUR = Mat(P_LUEUR, level=0.65, noise=0.35, scale=1.5, grad=0.35, up=0.2, glow=True)
GELEE = Mat(P_GELEE, level=0.6, noise=0.25, scale=(2, 3), grad=0.4, up=0.25, down=-0.2, rim=0.4)
OS = Mat(P_OS, level=0.62, noise=0.14, scale=(1, 3), grad=0.3, up=0.22, rim=0.18)
YEUX = Mat(P_LUEUR, level=0.9, noise=0.1, scale=1.0, glow=True)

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
