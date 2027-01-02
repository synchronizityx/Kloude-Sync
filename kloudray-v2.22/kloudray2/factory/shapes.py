"""Smooth shapes for characters, objects and stages. All take a Scene and add one part to it."""

import numpy as np
from ..kit.scene import Scene

A = lambda *v: np.array(v, float)


def unit(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


def skin(s, rings, mat, closed=True, rest=None):
    """rings: K x N x 3 points. Joins them into one surface that shades smoothly, with round ends.
    rest: the same points before posing, which is where the clay texture is fixed."""
    R = np.asarray(rings, float)
    K, N = R.shape[:2]
    V = R.reshape(-1, 3)
    L = V if rest is None else np.asarray(rest, float).reshape(-1, 3)
    k, j = np.meshgrid(np.arange(K - 1), np.arange(N), indexing="ij")
    a, b = (k * N + j).ravel(), (k * N + (j + 1) % N).ravel()
    F = np.concatenate([np.stack([a, b, a + N], 1), np.stack([b, b + N, a + N], 1)])
    if closed:
        V = np.vstack([V, R[0].mean(0), R[-1].mean(0)])
        L = np.vstack([L, L[:N].mean(0), L[-N:].mean(0)])
        j = np.arange(N)
        F = np.vstack([F, np.stack([(j + 1) % N, j, np.full(N, K * N)], 1), np.stack([(K - 1) * N + j, (K - 1) * N + (j + 1) % N, np.full(N, K * N + 1)], 1)])
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    vn = np.stack([np.bincount(F.ravel(), np.repeat(n[:, c], 3), len(V)) for c in range(3)], 1)
    vn = unit(vn)
    if (vn * (V - V.mean(0))).sum() < 0:
        F, vn = F[:, ::-1], -vn
    s.mesh(V, F, mat, vn, L)


_BALLS = {}


def _unit_ball(n):
    if n not in _BALLS:
        t = Scene()
        t.mat("x", (1, 1, 1))
        a = np.linspace(0.02, np.pi - 0.02, n)[:, None]
        b = np.linspace(0, 2 * np.pi, n * 2, endpoint=False)[None]
        skin(t, np.stack([np.sin(a) * np.cos(b), np.cos(a) * np.ones_like(b), np.sin(a) * np.sin(b)], -1), "x")
        _BALLS[n] = t.t[0].reshape(-1, 3), unit(t.t[0].reshape(-1, 3))
    return _BALLS[n]


def ball(s, c, r, mat, R=None, n=18, shape=None):
    """Ball or egg. r: one radius or three. shape: function(unit points) -> moved points, for heads and pebbles."""
    if shape is None:  # the same ball over and over: only move and stretch it
        P, N = _unit_ball(n)
        r = np.broadcast_to(np.asarray(r, float), (3,))
        L, N = P * r, unit(N / np.maximum(r, 1e-9))
        W = L if R is None else L @ np.asarray(R).T
        N = N if R is None else N @ np.asarray(R).T
        s.t.append((W + np.asarray(c, float)).reshape(-1, 9).astype(np.float32))
        s.n.append(N.reshape(-1, 9).astype(np.float32))
        s.i.append(np.full(len(P) // 3, s.names[mat], np.int32))
        s.l.append(L.reshape(-1, 9).astype(np.float32))
        s.count += 1
        s.o.append(np.full(len(P) // 3, s.count, np.int32))
        return
    a = np.linspace(0.02, np.pi - 0.02, n)[:, None]
    b = np.linspace(0, 2 * np.pi, n * 2, endpoint=False)[None]
    p = np.stack([np.sin(a) * np.cos(b), np.cos(a) * np.ones_like(b), np.sin(a) * np.sin(b)], -1)
    if shape:
        p = shape(p)
    p = p * np.broadcast_to(np.asarray(r, float), (3,))
    rest = p
    if R is not None:
        p = p @ np.asarray(R).T
    skin(s, p + np.asarray(c, float), mat, rest=rest)


def bend(points, n=15, soft=2):
    """A joint chain as a smooth line: corners get rounded, ends stay where they are."""
    P = np.asarray(points, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    t = np.linspace(0, d[-1], n)
    q = np.stack([np.interp(t, d, P[:, k]) for k in range(3)], 1)
    for _ in range(soft):
        q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
    return q


def limb(s, points, r, mat, n=15, soft=2, seg=14, flat=1.0):
    """A soft tube along a joint chain with round ends. r: radii spread along it. flat: below 1 squashes it into a ribbon."""
    q = bend(points, n, soft) if len(points) < n else np.asarray(points, float)
    n = len(q)
    r = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(np.atleast_1d(r))), np.atleast_1d(r)) if np.ndim(r) else np.full(n, float(r))
    T = unit(np.gradient(q, axis=0))
    caps = [(q[0] - T[0] * r[0] * np.cos(g), r[0] * np.sin(g), 0) for g in (0.25, 0.7, 1.15)]
    cape = [(q[-1] + T[-1] * r[-1] * np.cos(g), r[-1] * np.sin(g), -1) for g in (1.15, 0.7, 0.25)]
    u = np.cross(T[0], A(0, 0, 1))
    u = unit(u if np.linalg.norm(u) > 0.15 else np.cross(T[0], A(1, 0, 0)))
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)[:, None]
    U = []
    for k in range(n):
        u = unit(u - T[k] * (u @ T[k]))
        U.append(u)
    ring = lambda c, rr, k: c + rr * (np.cos(a) * U[k] + flat * np.sin(a) * np.cross(T[k], U[k]))
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    along = [-r[0] * np.cos(g) for g in (0.25, 0.7, 1.15)] + list(run) + [run[-1] + r[-1] * np.cos(g) for g in (1.15, 0.7, 0.25)]
    wide = [c[1] for c in caps] + list(r) + [c[1] for c in cape]
    rest = [np.hstack([w * np.cos(a), np.full_like(a, t), w * np.sin(a)]) for t, w in zip(along, wide)]
    skin(s, [ring(*c) for c in caps] + [ring(q[k], r[k], k) for k in range(n)] + [ring(*c) for c in cape], mat, rest=rest)


def loft(s, centers, half, mat, side=(1, 0, 0), front=(0, 0, 1), power=2.3, seg=28, fine=0):
    """Rounded cross-sections stacked along a line: bodies, boots, bags, bottles. half: (sideways, front-back) per section."""
    if fine:  # extra sections in between, along a smooth curve
        from scipy.interpolate import PchipInterpolator as Curve

        t, u = np.arange(len(half)), np.linspace(0, len(half) - 1, (len(half) - 1) * fine + 1)
        centers, half = Curve(t, np.asarray(centers, float))(u), Curve(t, np.asarray(half, float))(u)
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    c, d = np.cos(a), np.sin(a)
    k = (np.abs(c) ** power + np.abs(d) ** power) ** (-1 / power)
    side, front = np.asarray(side, float), np.asarray(front, float)
    rings, rest = [], []
    P = np.asarray(centers, float)
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    for q, t, (w, h) in zip(P, run, half):
        rings.append(q + np.outer(c * k * w, side) + np.outer(d * k * h, front))
        rest.append(np.stack([c * k * w, np.full_like(c, t), d * k * h], 1))
    skin(s, rings, mat, rest=rest)


def block(s, c, h, mat, R=None, soft=0.25):
    """A box with soft edges. soft: 0 = sharp, 1 = nearly a pebble."""
    p = 2 + 10 * (1 - soft) ** 2 if soft < 1 else 2
    if soft <= 0.02:
        return s.box(c, h, mat, R)

    def sq(q):
        m = (np.abs(q) ** p).sum(-1, keepdims=True) ** (-1 / p)
        return q * m

    ball(s, c, h, mat, R, 26, sq)
