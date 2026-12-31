# -*- coding: utf-8 -*-
"""Style des mobs de la Forteresse Infernale : peau carmin, fer noir, laiton, braise, corne et os."""
import entity_kit as ek
from entity_kit import pal, Mat, scratches, blotches

P_PEAU = pal('#2a0806', '#54100a', '#821c10', '#b02c18', '#d84a26', '#f27444')
P_SOMBRE = pal('#14080a', '#261014', '#3c1a1e', '#542628', '#703634', '#8e4c42')
P_FER = pal('#08080a', '#141418', '#24242a', '#383840', '#50505a', '#70707c')
P_LAITON = pal('#261404', '#4c2c08', '#7a4a0e', '#aa701a', '#d49a2e', '#f8c856', '#ffe698')
P_BRAISE = pal('#3a0a00', '#7a1c00', '#c03c00', '#f06a08', '#ffa020', '#ffd250', '#fff4b0')
P_CORNE = pal('#1c140e', '#3a2c1e', '#62503a', '#90785a', '#bca47c', '#e4d0a4')
P_TOILE = pal('#100a14', '#1e1424', '#301e36', '#442c4a', '#5a3e60', '#74547a')
P_CUIR = pal('#120a06', '#24160c', '#3a2414', '#523420', '#6c4830', '#8a6244')

FISSURES = blotches(1.2, (P_BRAISE[3], P_BRAISE[4]), (0.3, 0.9))
BRAISES = blotches(1.4, (P_BRAISE[2], P_BRAISE[3]), (0.4, 1.0))

PEAU = Mat(P_PEAU, level=0.55, noise=0.2, scale=(2, 4), grad=0.35, up=0.25, down=-0.3, rim=0.22, decos=[scratches(2, P_PEAU[1])])
SOMBRE = Mat(P_SOMBRE, level=0.55, noise=0.22, scale=(2, 3), grad=0.35, up=0.25, down=-0.3, rim=0.24)
ROCHE = Mat(P_SOMBRE, level=0.45, noise=0.3, scale=(2, 3), grad=0.3, up=0.22, down=-0.3, rim=0.2, decos=[FISSURES])
FER = Mat(P_FER, level=0.55, noise=0.14, scale=(2, 3), grad=0.3, up=0.3, down=-0.3, rim=0.34)
FER_R = Mat(P_FER, level=0.55, noise=0.16, scale=(2, 3), grad=0.3, up=0.28, down=-0.3, rim=0.3, decos=[BRAISES])
LAITON = Mat(P_LAITON, level=0.55, noise=0.12, scale=2.0, grad=0.3, up=0.28, down=-0.25, rim=0.26)
BRAISE = Mat(P_BRAISE, level=0.62, noise=0.4, scale=1.5, grad=0.4, up=0.2, glow=True)
CORNE = Mat(P_CORNE, level=0.6, noise=0.14, scale=(1, 3), grad=0.3, up=0.22, rim=0.18)
TOILE = Mat(P_TOILE, level=0.55, noise=0.2, scale=(1, 4), grad=0.4, up=0.22, down=-0.3, rim=0.18)
CUIR = Mat(P_CUIR, level=0.55, noise=0.18, scale=(2, 3), grad=0.3, up=0.25, down=-0.3, rim=0.2)
YEUX = Mat(P_BRAISE, level=0.9, noise=0.1, scale=1.0, glow=True)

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
