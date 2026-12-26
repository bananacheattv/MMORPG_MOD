"""Bruits deterministes en coordonnees absolues du monde (les tuiles se raccordent sans couture)."""
import numpy as np

_M = np.uint64(0xFFFFFFFF)


def _hash(ix, iz, seed):
    h = (ix.astype(np.int64) * 374761393 + iz.astype(np.int64) * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    h = h.astype(np.uint64)
    h = (h ^ (h >> np.uint64(13))) * np.uint64(1274126177) & _M
    h = h ^ (h >> np.uint64(16))
    return (h & np.uint64(0xFFFFFF)).astype(np.float64) / float(0xFFFFFF)


def vnoise(x, z, scale, seed):
    """Bruit de valeur lisse dans [0, 1]."""
    fx, fz = x / scale, z / scale
    ix, iz = np.floor(fx), np.floor(fz)
    tx, tz = fx - ix, fz - iz
    tx = tx * tx * tx * (tx * (tx * 6 - 15) + 10)
    tz = tz * tz * tz * (tz * (tz * 6 - 15) + 10)
    ix, iz = ix.astype(np.int64), iz.astype(np.int64)
    a = _hash(ix, iz, seed)
    b = _hash(ix + 1, iz, seed)
    c = _hash(ix, iz + 1, seed)
    d = _hash(ix + 1, iz + 1, seed)
    return (a * (1 - tx) + b * tx) * (1 - tz) + (c * (1 - tx) + d * tx) * tz


def fbm(x, z, scale, octaves, seed, gain=0.5):
    """Somme fractale centree dans [-1, 1] (environ)."""
    tot, amp, norm = 0.0, 1.0, 0.0
    for o in range(octaves):
        a = 0.61 * (o + 1) + seed * 0.13
        rx, rz = x * np.cos(a) - z * np.sin(a), x * np.sin(a) + z * np.cos(a)
        tot = tot + (vnoise(rx, rz, scale / (2 ** o), seed + 101 * o) * 2 - 1) * amp
        norm += amp
        amp *= gain
    return tot / norm


def ridged(x, z, scale, octaves, seed):
    """Crêtes dans [0, 1] (1 = sommet)."""
    tot, amp, norm = 0.0, 1.0, 0.0
    for o in range(octaves):
        a = 0.43 * (o + 1) + seed * 0.17
        rx, rz = x * np.cos(a) - z * np.sin(a), x * np.sin(a) + z * np.cos(a)
        n = 1 - np.abs(vnoise(rx, rz, scale / (2 ** o), seed + 211 * o) * 2 - 1)
        tot = tot + n * n * amp
        norm += amp
        amp *= 0.5
    return tot / norm


def rand01(x, z, seed):
    """Valeur pseudo-aleatoire par bloc (entiers)."""
    return _hash(np.asarray(x), np.asarray(z), seed)
