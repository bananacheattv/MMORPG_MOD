# -*- coding: utf-8 -*-
"""Style des mobs du Laboratoire Corrompu : chair recousue, cuivre vert-de-grise, verre, acide vert-jaune, cuir et rats."""
import entity_kit as ek
from entity_kit import pal, Mat, scratches, blotches

P_CHAIR = pal('#3a2622', '#5c3c34', '#86584a', '#ac7a66', '#cc9c82', '#e8c0a2')
P_PALE = pal('#3e463a', '#626c54', '#8a9474', '#aeb694', '#ced4b4', '#eaeed4')
P_ACIDE = pal('#14300a', '#2c5a0c', '#4c8c10', '#76bc18', '#a8e030', '#d8ff70', '#f6ffc8')
P_CUIVRE = pal('#1e0e06', '#42200c', '#6c3614', '#98521e', '#c2742e', '#e49c4c', '#ffcc84')
P_GRIS = pal('#0e1c18', '#1c342c', '#2e5446', '#46785e', '#6aa07e', '#98c8a4')
P_VERRE = pal('#24484a', '#3c7070', '#64a09c', '#94c8c0', '#c4ece0', '#f0fffa')
P_CUIR = pal('#120a06', '#24160c', '#3a2414', '#523420', '#6c4830', '#8a6244')
P_POIL = pal('#161214', '#28222a', '#3e363e', '#584e56', '#766a70', '#968a8c')
P_ROSE = pal('#3c1418', '#66242c', '#943c44', '#c05c60', '#e08884', '#f8b8ac')
P_IVOIRE = pal('#5a5030', '#8c805c', '#bcb08a', '#e0d8b4', '#fffce0')

TACHES = blotches(1.3, (P_ACIDE[2], P_ACIDE[1]), (0.5, 1.1))
ROUILLE = blotches(1.5, (P_GRIS[3], P_GRIS[4]), (0.6, 1.2))

CHAIR = Mat(P_CHAIR, level=0.55, noise=0.2, scale=(2, 4), grad=0.35, up=0.25, down=-0.3, rim=0.2, decos=[scratches(2, P_CHAIR[1])])
PALE = Mat(P_PALE, level=0.55, noise=0.18, scale=(2, 4), grad=0.35, up=0.25, down=-0.3, rim=0.22)
PALE_T = Mat(P_PALE, level=0.5, noise=0.2, scale=(2, 3), grad=0.3, up=0.22, down=-0.3, rim=0.2, decos=[TACHES])
ACIDE = Mat(P_ACIDE, level=0.6, noise=0.4, scale=1.5, grad=0.35, up=0.2, glow=True)
CUIVRE = Mat(P_CUIVRE, level=0.55, noise=0.16, scale=(2, 3), grad=0.35, up=0.3, down=-0.3, rim=0.28, decos=[ROUILLE])
LAITON = Mat(P_CUIVRE, level=0.72, noise=0.12, scale=2.0, grad=0.25, up=0.25, down=-0.25, rim=0.22)
VERRE = Mat(P_VERRE, level=0.6, noise=0.1, scale=(1, 5), grad=0.25, up=0.3, rim=0.34)
CUIR = Mat(P_CUIR, level=0.55, noise=0.18, scale=(2, 3), grad=0.3, up=0.25, down=-0.3, rim=0.2)
POIL = Mat(P_POIL, level=0.55, noise=0.34, scale=(1, 3), grad=0.35, up=0.25, down=-0.3, rim=0.2)
ROSE = Mat(P_ROSE, level=0.6, noise=0.16, scale=2.0, grad=0.25, up=0.22, down=-0.25, rim=0.18)
IVOIRE = Mat(P_IVOIRE, level=0.65, noise=0.12, scale=(1, 3), grad=0.25, up=0.2, rim=0.16)
YEUX = Mat(P_ACIDE, level=0.88, noise=0.1, scale=1.0, glow=True)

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
if not getattr(ek.Model, '_labo_entier', False):
    _cube = ek.Model.cube

    def _entier(self, bone, name, origin, size, *a, **k):
        import math
        return _cube(self, bone, name, origin, tuple(max(1, math.ceil(s - 1e-6)) for s in size), *a, **k)

    ek.Model.cube = _entier
    ek.Model._labo_entier = True
NOIR_B = Mat(pal('#050806','#0a120c','#121e14','#1c2e1e'), level=0.5, noise=0.15, scale=2.0)
GELEE = Mat(P_ACIDE, level=0.5, noise=0.14, scale=(3, 5), grad=0.55, up=0.3, down=-0.2, rim=0.4, glow=True)
