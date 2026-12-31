# -*- coding: utf-8 -*-
"""Style des mobs du Colisee des Champions : marbre, bronze, cuir, pourpre, sable et fauve."""
import entity_kit as ek
from entity_kit import pal, Mat, scratches, blotches

P_MARBRE = pal('#4a443c', '#787064', '#a49a8a', '#c8beac', '#e6dece', '#faf6ea')
P_BRONZE = pal('#261404', '#4c2a0a', '#784614', '#a86a22', '#d29438', '#f8c868')
P_CUIR = pal('#160a04', '#2c160a', '#482612', '#68381c', '#8a4e28', '#ac6a3a')
P_POURPRE = pal('#1c0410', '#3a0a1c', '#5e102a', '#8a1a34', '#b42a3c', '#da4a4c')
P_PEAU = pal('#3a1c10', '#5e3220', '#86502f', '#ac7048', '#cc9264', '#e8b488')
P_FAUVE = pal('#2a1604', '#54300a', '#845014', '#b47620', '#d89e38', '#f4c862')
P_CRIN = pal('#160602', '#30100a', '#501c0e', '#762c14', '#9c421c', '#c4622a')
P_PLUME = pal('#1a1008', '#322010', '#50341a', '#724c26', '#966a36', '#bc8e4e')
P_BLANC = pal('#6a6258', '#98908a', '#bcb6ac', '#dad6cc', '#f0ece2', '#ffffff')

MARBRE = Mat(P_MARBRE, level=0.62, noise=0.16, scale=(3, 2), grad=0.25, up=0.2, down=-0.25, rim=0.2, decos=[scratches(4, P_MARBRE[1])])
BRONZE = Mat(P_BRONZE, level=0.55, noise=0.25, scale=(2, 2), grad=0.35, up=0.3, down=-0.3, rim=0.35)
CUIR = Mat(P_CUIR, level=0.55, noise=0.22, scale=(2, 2), grad=0.35, up=0.25, down=-0.3, rim=0.28)
POURPRE = Mat(P_POURPRE, level=0.55, noise=0.18, scale=(1, 3), grad=0.35, up=0.25, down=-0.3, rim=0.3)
PEAU = Mat(P_PEAU, level=0.55, noise=0.12, scale=(2, 2), grad=0.3, up=0.22, down=-0.28, rim=0.25)
FAUVE = Mat(P_FAUVE, level=0.58, noise=0.2, scale=(2, 2), grad=0.35, up=0.25, down=-0.2, rim=0.28)
CRIN = Mat(P_CRIN, level=0.55, noise=0.35, scale=(1, 3), grad=0.35, up=0.3, down=-0.25, rim=0.3)
PLUME = Mat(P_PLUME, level=0.55, noise=0.2, scale=(1, 4), grad=0.3, up=0.25, down=-0.25, rim=0.3)
BLANC = Mat(P_BLANC, level=0.65, noise=0.14, scale=(1, 3), grad=0.3, up=0.2, down=-0.25, rim=0.25)
OMBRE = Mat(P_CUIR, level=0.12, noise=0.1, scale=2, grad=0.1)
YEUX = Mat(pal('#401000', '#802800', '#c05000', '#f08810', '#ffc040', '#fff0a0'), level=0.85, noise=0.1, scale=1.0, glow=True)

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


def humain(m, co_y, tunique, jambiere, brassard):
    """Bassin, jambes, torse nu, tete et bras d'un gladiateur ; renvoie (corps, tete, bras_d, bras_g, avant_d, avant_g)."""
    co = m.bone('corps', (0, co_y, 0), 'racine')
    m.cube(co, 'bassin', (-5, co_y - 1, -3), (10, 4, 6), tunique)
    for i, x in enumerate((-5, -2, 1, 4)):
        m.cube(co, f'pteruge{i}', (x, co_y - 6, -3.5), (2, 6, 1), CUIR, share='pteruge')
    m.cube(co, 'pagne', (-2, co_y - 8, -3.8), (4, 8, 1), POURPRE)
    m.cube(co, 'taille', (-5.5, co_y + 2, -3.5), (11, 3, 7), BRONZE)
    m.cube(co, 'ventre', (-4, co_y + 5, -2.5), (8, 4, 5), PEAU)
    m.cube(co, 'torse', (-6, co_y + 9, -3.5), (12, 8, 7), PEAU)
    te = m.bone('tete', (0, co_y + 17, 0), co)
    m.cube(te, 'visage', (-3.5, co_y + 17, -3.5), (7, 7, 7), PEAU)
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'oeil_{side}', (1.8 * sx - 1, co_y + 21, -4), (2, 1, 1), YEUX, share='oeil')
    bras, avant = {}, {}
    for side, sx in (('d', 1), ('g', -1)):
        br = m.bone(f'bras_{side}', (7 * sx, co_y + 15, 0), co)
        m.cube(br, f'haut_{side}', (8 * sx - 2, co_y + 8, -2), (4, 9, 4), PEAU, share='haut')
        av = m.bone(f'avant_{side}', (8 * sx, co_y + 9, 0), br)
        m.cube(av, f'av_{side}', (8 * sx - 2, co_y + 1, -2), (4, 8, 4), PEAU, share='av')
        m.cube(av, f'bracelet_{side}', (8 * sx - 2.5, co_y + 2, -2.5), (5, 5, 5), brassard, share='bracelet')
        bras[side], avant[side] = br, av
        j = m.bone(f'jambe_{side}', (3 * sx, co_y, 0), 'racine')
        m.cube(j, f'cuisse_{side}', (3 * sx - 2, co_y - 8, -2), (4, 8, 4), PEAU, share='cuisse')
        t = m.bone(f'tibia_{side}', (3 * sx, co_y - 8, 0), j)
        m.cube(t, f'jam_{side}', (3 * sx - 2.5, 1, -2.5), (5, co_y - 9, 5), jambiere, share='jam')
        m.cube(t, f'sandale_{side}', (3 * sx - 2.5, 0, -4), (5, 2, 7), CUIR, share='sandale')
    return co, te, bras['d'], bras['g'], avant['d'], avant['g']


HUM = ['corps', 'tete', 'bras_d', 'bras_g', 'avant_d', 'avant_g', 'jambe_d', 'jambe_g', 'tibia_d', 'tibia_g']


def pas(g, s, M, amp=34):
    return M(g, {'jambe_d': (amp * s, 0, 0), 'jambe_g': (-amp * s, 0, 0), 'tibia_d': (-20 if s < 0 else -4, 0, 0), 'tibia_g': (-20 if s > 0 else -4, 0, 0),
                 'bras_d': (-16 * s, 0, 0), 'bras_g': (16 * s, 0, 0), 'corps': (4, 7 * s, 0)})
