# -*- coding: utf-8 -*-
"""Style des mobs de la Citadelle du Neant : purpur, pierre de l'End, obsidienne, lueurs magenta et or de couronne."""
import entity_kit as ek
from entity_kit import pal, Mat, scratches, blotches

P_PURPUR = pal('#2a1430', '#48244e', '#6a3a70', '#8c548e', '#aa74aa', '#cc9cca')
P_OBSI = pal('#06040c', '#0e0a18', '#181228', '#261c3c', '#382a54', '#4e3c70')
P_END = pal('#4a4a30', '#76764e', '#a2a26e', '#c8c88e', '#e2e2ac', '#f6f6cc')
P_CHORUS = pal('#1c0c24', '#341640', '#522460', '#743684', '#9a50a8', '#c07ccc')
P_NEANT = pal('#2a0450', '#5410a0', '#8428e0', '#b45cff', '#dca8ff', '#f8ecff')
P_OR = pal('#2e1c04', '#5a3c0a', '#8c6414', '#c09428', '#e8c450', '#fcec9c')
P_VOILE = pal('#10081e', '#20123a', '#341e5a', '#4c2c7c', '#6a42a0', '#8c62c4')


def mat(p, level=0.55, noise=0.22, scale=(2, 2), **kw):
    kw.setdefault('grad', 0.4)
    kw.setdefault('up', 0.3)
    kw.setdefault('down', -0.3)
    kw.setdefault('rim', 0.35)
    return Mat(p, level=level, noise=noise, scale=scale, **kw)


PURPUR = mat(P_PURPUR, 0.56, 0.2, (3, 3), rim=0.6, decos=[scratches(2, P_PURPUR[1])])
OBSI = mat(P_OBSI, 0.6, 0.3, (3, 2), decos=[blotches(4, [P_NEANT[1], P_NEANT[2]])])
END = mat(P_END, 0.6, 0.3, (2, 2), decos=[blotches(4, [P_END[1], P_END[2]])])
CHORUS = mat(P_CHORUS, 0.58, 0.34, (2, 2))
VOILE = mat(P_VOILE, 0.55, 0.28, (1, 3))
OR = mat(P_OR, 0.6, 0.18, rim=0.55, decos=[scratches(2, P_OR[5])])
NOIR = Mat(P_OBSI, level=0.08, noise=0.1, scale=(2, 2), grad=0.1)
FEU = Mat(P_NEANT, level=0.72, noise=0.35, scale=(1, 2), grad=0.35, up=0.2, down=-0.1, glow=True)
YEUX = Mat(P_NEANT, level=0.94, noise=0.06, scale=1.0, glow=True)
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
