# -*- coding: utf-8 -*-
"""Style des mobs de la Cite du Silence : ardoise engloutie, sculk, os pale, flammes d'ame et laine grise."""
import entity_kit as ek
from entity_kit import pal, Mat, scratches, blotches

P_ARDOISE = pal('#0c0e12', '#171b22', '#252a34', '#363d49', '#4b5361', '#66707e')
P_SCULK = pal('#021014', '#05222a', '#0a3a44', '#105662', '#1a7880', '#2a9c9c')
P_OS = pal('#3a3a32', '#6a685a', '#98947e', '#c0bca2', '#e0dcc4', '#f8f6e6')
P_AME = pal('#06343c', '#0a6470', '#14a0a8', '#3cd8d8', '#96f6f0', '#e8ffff')
P_LAINE = pal('#2a2830', '#48444e', '#68636e', '#8a8490', '#ada7b0', '#d2ced4')
P_VOILE = pal('#10222c', '#1c3a48', '#2c5664', '#447882', '#669ca4', '#94c4c8')
P_FER = pal('#0a0c10', '#181c24', '#2a3038', '#424a54', '#606a76', '#8c96a0')
P_BRONZE = pal('#141a14', '#26342a', '#3a503e', '#547056', '#749472', '#a0bc94')
P_TOILE = pal('#1c1824', '#322c3e', '#4c4458', '#6c6276', '#908698', '#bab2c0')


def mat(p, level=0.55, noise=0.22, scale=(2, 2), **kw):
    kw.setdefault('grad', 0.4)
    kw.setdefault('up', 0.3)
    kw.setdefault('down', -0.3)
    kw.setdefault('rim', 0.35)
    return Mat(p, level=level, noise=noise, scale=scale, **kw)


ARDOISE = mat(P_ARDOISE, 0.6, 0.24, (3, 2), decos=[scratches(3, P_ARDOISE[1])])
SCULK = mat(P_SCULK, 0.52, 0.32, (2, 2), decos=[blotches(5, [P_AME[2], P_AME[3]])])
OS = mat(P_OS, 0.62, 0.18, decos=[scratches(2, P_OS[1])])
LAINE = mat(P_LAINE, 0.55, 0.45, (1, 1))
TOILE = mat(P_TOILE, 0.55, 0.42, (1, 2))
VOILE = mat(P_VOILE, 0.55, 0.28, (1, 3))
FER = mat(P_FER, 0.55, 0.2, rim=0.5, decos=[scratches(2, P_FER[4])])
BRONZE = mat(P_BRONZE, 0.55, 0.24, (2, 3))
NOIR = Mat(P_ARDOISE, level=0.08, noise=0.1, scale=(2, 2), grad=0.1)
AME = Mat(P_AME, level=0.72, noise=0.35, scale=(1, 2), grad=0.35, up=0.2, down=-0.1, glow=True)
YEUX = Mat(P_AME, level=0.92, noise=0.08, scale=1.0, glow=True)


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
