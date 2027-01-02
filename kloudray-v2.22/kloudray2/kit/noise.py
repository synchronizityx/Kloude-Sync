"""Value noise, fBm (numba, parallel). Deterministic: no seed state."""

import numpy as np
from numba import njit, prange


def fade(t):
    return t * t * (3 - 2 * t)


@njit(fastmath=True, cache=True)
def _h(x, y, z):
    h = (x * 374761393 + y * 668265263 + z * 1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    h ^= h >> 16
    return (h & 0xFFFFFF) / 16777215.0


@njit(fastmath=True, cache=True)
def vn(x, y, z):
    X = int(np.floor(x))
    Y = int(np.floor(y))
    Z = int(np.floor(z))
    a = x - X
    b = y - Y
    c = z - Z
    a = a * a * (3 - 2 * a)
    b = b * b * (3 - 2 * b)
    c = c * c * (3 - 2 * c)
    p = _h(X, Y, Z) * (1 - a) + _h(X + 1, Y, Z) * a
    q = _h(X, Y + 1, Z) * (1 - a) + _h(X + 1, Y + 1, Z) * a
    r = _h(X, Y, Z + 1) * (1 - a) + _h(X + 1, Y, Z + 1) * a
    s = _h(X, Y + 1, Z + 1) * (1 - a) + _h(X + 1, Y + 1, Z + 1) * a
    return (p * (1 - b) + q * b) * (1 - c) + (r * (1 - b) + s * b) * c


@njit(fastmath=True, cache=True)
def fb(x, y, z, o):
    s = 0.0
    a = 0.5
    n = 0.0
    for i in range(o):
        s += a * vn(x, y, z)
        n += a
        x, y, z = z * 2.03 + 1.7, x * 2.03 + 9.2, y * 2.03 + 4.1
        a *= 0.5
    return s / n


@njit(fastmath=True, parallel=True, cache=True)
def fbA(X, Y, Z, o):
    r = np.empty(X.size, np.float32)
    x = X.ravel()
    y = Y.ravel()
    z = Z.ravel()
    for i in prange(x.size):
        r[i] = fb(x[i], y[i], z[i], o)
    return r.reshape(X.shape)
