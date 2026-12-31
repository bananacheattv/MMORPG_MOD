# -*- coding: utf-8 -*-
"""Style des mobs du Sanctuaire Glace : givre, acier bleui, argent, vitrail et aurore."""
import entity_kit as ek
from entity_kit import pal, Mat, scratches, blotches

P_GIVRE = pal('#123048', '#22547a', '#3a80aa', '#62aed0', '#9cdcee', '#e4fbff')
P_ACIER = pal('#0c1420', '#1c2a40', '#2e4262', '#465e84', '#6a84a8', '#a0b8d4')
P_ARGENT = pal('#343c48', '#5a6472', '#86909e', '#b0bac6', '#d6dee8', '#ffffff')
P_NUIT = pal('#060818', '#0e1230', '#1a2050', '#2a3272', '#404a96', '#6470bc')
P_AURORE = pal('#0a3830', '#127058', '#1eac7c', '#40d8a0', '#8cf4c4', '#e0fff0')
P_ROSE = pal('#300a30', '#5a1452', '#8c2478', '#bc40a0', '#e674c4', '#ffc0ec')
P_AMBRE = pal('#3a1c04', '#6e3a08', '#a86210', '#d8901e', '#f8c048', '#ffeca0')
P_BRONZE = pal('#1c1406', '#3a2c10', '#60491a', '#8a6c28', '#b4923c', '#e2c468')
P_BURE = pal('#10141c', '#1e2634', '#303c50', '#46546c', '#607088', '#8090a8')

GIVRE = Mat(P_GIVRE, level=0.62, noise=0.25, scale=(2, 4), grad=0.35, up=0.3, down=-0.25, rim=0.45, decos=[scratches(3, P_GIVRE[5])])
NEIGE = Mat(P_ARGENT, level=0.78, noise=0.18, scale=(3, 2), grad=0.2, up=0.2, down=-0.2, rim=0.2)
ACIER = Mat(P_ACIER, level=0.55, noise=0.2, scale=(2, 2), grad=0.4, up=0.3, down=-0.3, rim=0.4)
ARGENT = Mat(P_ARGENT, level=0.55, noise=0.22, scale=(2, 2), grad=0.35, up=0.3, down=-0.3, rim=0.35)
NUIT = Mat(P_NUIT, level=0.55, noise=0.18, scale=(1, 3), grad=0.35, up=0.25, down=-0.3, rim=0.3)
BURE = Mat(P_BURE, level=0.5, noise=0.22, scale=(1, 3), grad=0.35, up=0.25, down=-0.3, rim=0.25)
BRONZE = Mat(P_BRONZE, level=0.55, noise=0.25, scale=(2, 2), grad=0.35, up=0.3, down=-0.3, rim=0.35, decos=[blotches(4, [P_GIVRE[3], P_GIVRE[4]])])
AURORE = Mat(P_AURORE, level=0.65, noise=0.35, scale=(1, 3), grad=0.4, up=0.2, down=-0.1, glow=True)
VERT = Mat(P_AURORE, level=0.55, noise=0.2, scale=(2, 2), grad=0.3, rim=0.5)
ROSE = Mat(P_ROSE, level=0.55, noise=0.2, scale=(2, 2), grad=0.3, rim=0.5)
AMBRE = Mat(P_AMBRE, level=0.6, noise=0.2, scale=(2, 2), grad=0.3, rim=0.5)
YEUX = Mat(pal('#083858', '#1470a0', '#28b4e0', '#70e8ff', '#c0faff', '#ffffff'), level=0.85, noise=0.1, scale=1.0, glow=True)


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


def humain(m, co_y, torse, tunique, bras_mat, jambiere):
    """Bassin, jambes, torse, tete (sans visage) et bras ; renvoie (corps, tete, bras_d, bras_g, avant_d, avant_g)."""
    co = m.bone('corps', (0, co_y, 0), 'racine')
    m.cube(co, 'bassin', (-5, co_y - 1, -3), (10, 4, 6), tunique)
    m.cube(co, 'taille', (-5.5, co_y + 2, -3.5), (11, 3, 7), ARGENT)
    m.cube(co, 'ventre', (-4, co_y + 5, -2.5), (8, 4, 5), torse)
    m.cube(co, 'torse', (-6, co_y + 9, -3.5), (12, 8, 7), torse)
    te = m.bone('tete', (0, co_y + 17, 0), co)
    bras, avant = {}, {}
    for side, sx in (('d', 1), ('g', -1)):
        br = m.bone(f'bras_{side}', (7 * sx, co_y + 15, 0), co)
        m.cube(br, f'haut_{side}', (8 * sx - 2, co_y + 8, -2), (4, 9, 4), bras_mat, share='haut')
        av = m.bone(f'avant_{side}', (8 * sx, co_y + 9, 0), br)
        m.cube(av, f'av_{side}', (8 * sx - 2.5, co_y + 1, -2.5), (5, 8, 5), jambiere, share='av')
        bras[side], avant[side] = br, av
        j = m.bone(f'jambe_{side}', (3 * sx, co_y, 0), 'racine')
        m.cube(j, f'cuisse_{side}', (3 * sx - 2, co_y - 8, -2), (4, 8, 4), tunique, share='cuisse')
        t = m.bone(f'tibia_{side}', (3 * sx, co_y - 8, 0), j)
        m.cube(t, f'jam_{side}', (3 * sx - 2.5, 1, -2.5), (5, co_y - 9, 5), jambiere, share='jam')
        m.cube(t, f'pied_{side}', (3 * sx - 2.5, 0, -4), (5, 3, 7), ACIER, share='pied')
    return co, te, bras['d'], bras['g'], avant['d'], avant['g']


HUM = ['corps', 'tete', 'bras_d', 'bras_g', 'avant_d', 'avant_g', 'jambe_d', 'jambe_g', 'tibia_d', 'tibia_g']


def pas(g, s, M, amp=34):
    return M(g, {'jambe_d': (amp * s, 0, 0), 'jambe_g': (-amp * s, 0, 0), 'tibia_d': (-20 if s < 0 else -4, 0, 0), 'tibia_g': (-20 if s > 0 else -4, 0, 0),
                 'bras_d': (-16 * s, 0, 0), 'bras_g': (16 * s, 0, 0), 'corps': (4, 7 * s, 0)})
