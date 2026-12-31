# -*- coding: utf-8 -*-
"""Style des mobs de la Tour de l'Horloge : laiton, cuivre, noyer, email et lueur du temps."""
import entity_kit as ek
from entity_kit import pal, Mat, scratches, blotches

P_LAITON = pal('#2a1a04', '#5a3c0a', '#8c6414', '#bc9024', '#e4bc48', '#ffeaa0')
P_CUIVRE = pal('#2c0e06', '#5c2410', '#8c3e1c', '#b85e30', '#dc8850', '#ffc090')
P_ACIER = pal('#0e0e14', '#202230', '#363a4a', '#52586a', '#788092', '#aab4c4')
P_NOYER = pal('#140a04', '#2a180a', '#462a12', '#64401e', '#865a2e', '#a87844')
P_EMAIL = pal('#6a6250', '#928a74', '#b8b098', '#d8d2bc', '#efebd8', '#fffdf0')
P_NUIT = pal('#0a0614', '#160e28', '#261a42', '#3a2a5e', '#544082', '#7460a8')
P_ROUGE = pal('#2c0408', '#560a12', '#8a1620', '#b82a30', '#e05048', '#ff9078')
P_VERT = pal('#06241c', '#0c4434', '#167056', '#24a07c', '#54d0a4', '#b0ffe0')

LAITON = Mat(P_LAITON, level=0.58, noise=0.2, scale=(2, 2), grad=0.4, up=0.3, down=-0.3, rim=0.45, decos=[scratches(3, P_LAITON[5])])
CUIVRE = Mat(P_CUIVRE, level=0.55, noise=0.22, scale=(2, 3), grad=0.35, up=0.3, down=-0.3, rim=0.4, decos=[blotches(4, [P_VERT[2], P_VERT[3]])])
ACIER = Mat(P_ACIER, level=0.55, noise=0.2, scale=(2, 2), grad=0.4, up=0.3, down=-0.3, rim=0.4)
NOYER = Mat(P_NOYER, level=0.55, noise=0.25, scale=(1, 4), grad=0.3, up=0.25, down=-0.3, rim=0.3)
EMAIL = Mat(P_EMAIL, level=0.72, noise=0.12, scale=(2, 2), grad=0.25, up=0.2, down=-0.2, rim=0.2)
NUIT = Mat(P_NUIT, level=0.55, noise=0.18, scale=(1, 3), grad=0.35, up=0.25, down=-0.3, rim=0.3)
ROUGE = Mat(P_ROUGE, level=0.55, noise=0.2, scale=(2, 2), grad=0.35, up=0.25, down=-0.3, rim=0.3)
NOIR = Mat(P_ACIER, level=0.18, noise=0.1, scale=(2, 2), grad=0.1)
TEMPS = Mat(P_VERT, level=0.65, noise=0.35, scale=(1, 3), grad=0.4, up=0.2, down=-0.1, glow=True)
YEUX = Mat(pal('#5a2400', '#a04c00', '#e08010', '#ffb830', '#ffe080', '#ffffff'), level=0.85, noise=0.1, scale=1.0, glow=True)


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
    m.cube(co, 'taille', (-5.5, co_y + 2, -3.5), (11, 3, 7), LAITON)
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


def engrenage(m, bone, name, c, r, mat, ep=2, dents=8, share=None):
    """Roue dentee dans le plan yz (axe x) centree en c : disque croise, moyeu et dents."""
    x, y, z = c
    k = share or name
    m.cube(bone, name + '_a', (x - ep / 2, y - r, z - r * 0.55), (ep, 2 * r, r * 1.1), mat, share=k + 'a')
    m.cube(bone, name + '_b', (x - ep / 2, y - r * 0.55, z - r), (ep, r * 1.1, 2 * r), mat, share=k + 'b')
    m.cube(bone, name + '_m', (x - ep / 2 - 0.5, y - 1.5, z - 1.5), (ep + 1, 3, 3), ACIER, share=k + 'm')
    import math
    for i in range(dents):
        a = i * 2 * math.pi / dents
        m.cube(bone, f'{name}_d{i}', (x - ep / 2, y + (r + 0.5) * math.sin(a) - 1, z + (r + 0.5) * math.cos(a) - 1), (ep, 2, 2), mat, share=k + 'd')
