"""Reusable set dressing: terrain, skies, plants, rocks, provisional aliens, a provisional ship, small objects.
Everything here is placeholder design for concept images, not canon."""

import numpy as np, cv2
from .noise import fbA
from .scene import nz, rot
from .figures import limbs


# ---------------------------------------------------------------- landscape and sky
def terrain(s, H, x0, x1, z0, z1, n, m, mat, pick=None):
    """Heightfield. H(X, Z) -> Y on arrays. pick(X, Y, Z, slope) -> (labels, material names) optional."""
    X, Z = np.meshgrid(np.linspace(x0, x1, n, dtype=np.float32), np.linspace(z0, z1, m, dtype=np.float32))
    Y = H(X, Z)
    gx, gz = np.gradient(Y, X[0, 1] - X[0, 0], axis=1), np.gradient(Y, Z[1, 0] - Z[0, 0], axis=0)
    N = np.stack([-gx, np.ones_like(Y), -gz], -1)
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    i = np.arange(n * m).reshape(m, n)
    q = lambda a, b, c: np.stack([a, b, c], -1).reshape(-1, 3)
    F = np.concatenate([q(i[:-1, :-1], i[1:, :-1], i[:-1, 1:]), q(i[1:, :-1], i[1:, 1:], i[:-1, 1:])])
    V, N = np.stack([X, Y, Z], -1).reshape(-1, 3), N.reshape(-1, 3)
    if pick is None:
        return s.mesh(V, F, mat, N)
    c = V[F].mean(1)
    lab, names = pick(c[:, 0], c[:, 1], c[:, 2], N[F].mean(1)[:, 1])
    for k, nm in enumerate(names):
        if (lab == k).any():
            s.mesh(V, F[lab == k], nm, N)


def at(H, x, z):
    """Height of a terrain function at one point."""
    return float(H(np.full((1, 1), x, np.float32), np.full((1, 1), z, np.float32))[0, 0])


def directions(h=1024):
    V, U = np.mgrid[0:h, 0 : 2 * h].astype(np.float32)
    th, ph = (V + 0.5) / h * np.pi, ((U + 0.5) / (2 * h) - 0.5) * 2 * np.pi
    return np.stack([np.sin(th) * np.sin(ph), np.cos(th), np.sin(th) * np.cos(ph)], -1)


def sky(
    hor,
    zen,
    sun,
    glow=(1.5, 0.9, 0.4),
    glow_amt=0.4,
    tight=14,
    fall=4.0,
    cloud=0.0,
    cloud_col=(1, 1, 1),
    cover=0.47,
    seed=0,
    h=1024,
    stretch=1.7,
):
    """Gradient sky with sun glow and stretched cloud streaks. Returns an equirect image and its directions."""
    D = directions(h)
    sun = nz(sun).astype(np.float32)
    mu, el = np.clip(D @ sun, 0, 1), np.clip(D[..., 1], 0, 1)
    k = np.exp(-el * fall)[..., None]
    E = np.asarray(hor) * k + np.asarray(zen) * (1 - k)
    E = E + np.asarray(glow) * (mu**tight * glow_amt + mu**350 * 1.8)[..., None]
    if cloud > 0:
        P = D / np.maximum(0.10, D[..., 1:2] + 0.06)
        o = np.full_like(el, 3.3 + seed)
        q = fbA(P[..., 0] * 0.55 + 0.4 * fbA(P[..., 0], P[..., 2], o * 0 + seed, 3), P[..., 2] * stretch, o, 6)
        c = (np.clip((q - cover) * 4.5, 0, 1) * np.clip(el * 9, 0, 1) * cloud)[..., None]
        E = E * (1 - 0.7 * c) + c * np.asarray(cloud_col) * (0.55 + 0.9 * mu**5)[..., None]
    return np.maximum(E, 0).astype(np.float32), D


def disc(E, D, direction, radius, col, light=(0.6, 0.5, -0.4), soft=0.004, seed=1, haze=0.25):
    """Paint a shaded moon or planet onto a sky. radius in radians."""
    c = nz(direction)
    u = nz(np.cross([0, 1, 0], c))
    v = np.cross(c, u)
    x, y, z = [(D @ q.astype(np.float32)) for q in (u, v, c)]
    r = np.hypot(x, y) / np.sin(radius)
    m = np.clip((1 - r) * np.sin(radius) / soft, 0, 1) * (z > 0)
    nzv = np.sqrt(np.clip(1 - r * r, 0, 1))
    l = nz(light)
    sh = np.clip(x / np.sin(radius) * l[0] + y / np.sin(radius) * l[1] - nzv * l[2], 0, 1)
    t = 0.75 + 0.5 * fbA(
        (x * 14 / radius * 0.3).astype(np.float32), (y * 30 / radius * 0.3).astype(np.float32), np.full_like(x, seed), 4
    )
    P = np.asarray(col) * (sh * t)[..., None]
    m = m[..., None]
    return (E * (1 - m) + m * (E * haze + P)).astype(np.float32)


# ---------------------------------------------------------------- plants
def leaf(
    s, mat, L=1.0, W=0.16, droop=0.7, lift=0.9, fold=0.25, n=9, shape=0.6, wave=0.0, base=(0, 0, 0), yaw=0, tip=1.6
):
    """One curved blade growing from base toward +z."""
    t = np.linspace(0, 1, n)
    a = lift - droop * 2.2 * t**1.3
    z = np.concatenate([[0], np.cumsum(np.cos(a[:-1]))]) * L / (n - 1)
    y = np.concatenate([[0], np.cumsum(np.sin(a[:-1]))]) * L / (n - 1)
    w = W * np.clip(t + 0.04, 0, 1) ** shape * np.clip(1 - t, 0, 1) ** (1 / tip) * 1.7
    w = w * (1 + wave * np.sin(t * 40))
    nx, ny = np.sin(a) * -1, np.cos(a)
    V = np.concatenate(
        [
            np.stack([-w, y + fold * w * ny, z + fold * w * nx], 1),
            np.stack([w * 0, y, z], 1),
            np.stack([w, y + fold * w * ny, z + fold * w * nx], 1),
        ]
    )
    F = []
    for j in range(2):
        for k in range(n - 1):
            p = j * n + k
            F += [[p, p + 1, p + n], [p + 1, p + n + 1, p + n]]
    V = V @ rot("y", yaw).T + np.asarray(base)
    e = V[F]
    fn = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0])
    N = np.zeros_like(V)
    for k in range(3):
        np.add.at(N, np.asarray(F)[:, k], fn)
    s.mesh(V, F, mat, N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12))


def rosette(s, mat, rg, count=10, L=1.0, W=0.16, lift=0.9, droop=0.7, var=0.3, **k):
    """Fern-like or agave-like clump."""
    o = s.sub()
    for i in range(count):
        q = rg.uniform(1 - var, 1 + var, 3)
        leaf(
            o,
            mat,
            L * q[0],
            W * q[1],
            droop * q[2],
            lift * rg.uniform(0.7, 1.2),
            yaw=i * 137.5 + rg.uniform(-15, 15),
            **k
        )
    return o.merge()


def frond(s, mat, stem, rg, L=2.0, pairs=14, lw=0.05, ll=0.5, lift=1.1, droop=0.6):
    """Arching stem with paired leaflets, growing toward +z."""
    o = s.sub()
    t = np.linspace(0, 1, pairs + 2)
    a = lift - droop * 2.0 * t
    P = (
        np.stack(
            [t * 0, np.concatenate([[0], np.cumsum(np.sin(a[:-1]))]), np.concatenate([[0], np.cumsum(np.cos(a[:-1]))])],
            1,
        )
        * L
        / (pairs + 1)
    )
    o.tube(P, np.linspace(0.022, 0.006, len(t)) * L / 2, stem, 6, cap=False)
    for k in range(1, pairs + 1):
        q = np.sin(np.pi * (0.12 + 0.86 * t[k])) ** 0.7
        for sg in (-1, 1):
            leaf(
                o,
                mat,
                ll * q * rg.uniform(0.85, 1.15),
                lw * (0.6 + 0.4 * q),
                0.35,
                0.25,
                n=5,
                base=P[k],
                yaw=sg * rg.uniform(62, 78),
            )
    return o.merge()


def bloom_plant(s, stem, petal, core, rg, h=1.0, R=0.22, petals=7, bend=0.2, cup=0.5, layers=1, pw=0.35):
    """Tall stalk with one open flower."""
    o = s.sub()
    b = rg.uniform(-bend, bend, 2)
    t = np.linspace(0, 1, 8)
    P = np.stack([b[0] * t**2 * h, h * t, b[1] * t**2 * h], 1)
    o.tube(P, np.linspace(0.018, 0.010, 8) * (0.6 + h * 0.5), stem, 7, cap=False)
    for l in range(layers):
        for i in range(petals):
            leaf(
                o,
                petal,
                R * (1 - 0.25 * l),
                R * pw,
                0.35,
                cup + 0.45 * l,
                fold=0.35,
                n=6,
                base=P[-1],
                yaw=360 / petals * (i + 0.5 * l),
                shape=0.7,
                tip=2.4,
            )
    ball(o, P[-1] + [0, R * 0.10, 0], R * 0.20, core)
    return o.merge()


def ball(s, c, r, mat, seg=14, sq=1.0):
    a = np.linspace(0, np.pi, seg // 2 + 2)
    r = np.broadcast_to(r, (3,)) if np.ndim(r) else np.array([r, r * sq, r])
    b = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    N = np.stack(
        [np.outer(np.sin(a), np.cos(b)), np.outer(np.cos(a), np.ones(seg)), np.outer(np.sin(a), np.sin(b))], -1
    ).reshape(-1, 3)
    F = []
    for i in range(len(a) - 1):
        for j in range(seg):
            p, q = i * seg + j, i * seg + (j + 1) % seg
            F += [[p, q, p + seg], [q, q + seg, p + seg]]
    M = N / r
    s.mesh(np.asarray(c) + N * r, F, mat, M / np.linalg.norm(M, axis=1, keepdims=True))


def scatter(s, protos, H, pts, rg, scale=(0.7, 1.3), sink=0.03, tilt=8, remap=None):
    """Place random copies of props on a terrain function."""
    P = np.asarray(pts, np.float32)
    Y = H(P[:, :1], P[:, 1:2])[:, 0]
    for (x, z), y in zip(P, Y):
        k = rg.uniform(*scale)
        R = rot("x", rg.uniform(-tilt, tilt)) @ rot("z", rg.uniform(-tilt, tilt)) @ rot("y", rg.uniform(0, 360))
        s.add(protos[rg.integers(len(protos))], (x, y - sink * k, z), scale=k, R=R)


# ---------------------------------------------------------------- rocks
def rock(s, mat, seed, r=1.0, res=0.09, rough=0.55, pits=0.0, squash=(1, 0.8, 1)):
    o = s.sub()
    q = np.asarray(squash, float)

    def fn(X, Y, Z):
        f = lambda v, g, a=0: (v * g / r + seed * 7.3 + a).astype(np.float32)
        d = np.sqrt((X / q[0]) ** 2 + (Y / q[1]) ** 2 + (Z / q[2]) ** 2) - r
        d = d + r * rough * (fbA(f(X, 1.3), f(Y, 1.3, 3), f(Z, 1.3, 5), 5) - 0.45) * 2
        if pits:
            c = fbA(f(X, 2.6, 9), f(Y, 2.6), f(Z, 2.6), 2)
            d = d + r * pits * np.clip(c - 0.56, 0, 1) * 3
        return d

    e = r * (1.5 + rough * 0.5)
    o.sdf(fn, (-e,) * 3, (e,) * 3, res * r, mat)
    return o


# ---------------------------------------------------------------- provisional aliens (anonymous shapes, not species designs)
def robe(s, mat, c, h, r0, r1, folds=9, depth=0.12, seed=0, seg=72, lean=(0, 0)):
    """Hanging cloth cone from neck (r1) to hem (r0)."""
    t = np.linspace(0, 1, 16)
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    V = []
    for k in t:
        r = r0 + (r1 - r0) * k**0.75
        w = 1 + depth * (1 - k) ** 1.3 * (
            np.sin(a * folds + seed) + 0.5 * np.sin(a * (folds * 2 - 3) + seed * 2 + k * 2)
        )
        V.append(
            np.stack(
                [np.cos(a) * r * w + lean[0] * k * h, np.full(seg, h * k), np.sin(a) * r * w * 0.88 + lean[1] * k * h],
                1,
            )
        )
    V = np.concatenate(V)
    i = np.arange(len(V)).reshape(16, seg)
    j = np.roll(i, -1, 1)
    q = lambda a, b, c: np.stack([a, b, c], -1).reshape(-1, 3)
    F = np.concatenate([q(i[:-1], i[1:], j[:-1]), q(j[:-1], i[1:], j[1:])])
    e = V[F]
    fn = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0])
    N = np.zeros_like(V)
    for k in range(3):
        np.add.at(N, F[:, k], fn)
    s.mesh(V + np.asarray(c), F, mat, N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12))


def alien(
    s,
    kind,
    skin,
    cloth,
    pos=(0, 0, 0),
    yaw=0,
    scale=1.0,
    reach=None,
    reach2=None,
    nod=0.0,
    trim=None,
    eyes=None,
    res=0.016,
    seed=0,
):
    """kind 'tall'  : long neck, broad crescent head, robe          (about 2.4 m)
    kind 'wide'  : low four-armed bulk with a small domed head     (about 1.4 m)
    kind 'stalk' : three thin legs, bell body, eye-stalks          (about 1.7 m)
    kind 'small' : knee-high round body, two legs, ear fans        (about 0.7 m)
    reach / reach2: optional local hand targets."""
    o = s.sub()
    p = []
    trim = trim or cloth
    if kind == "tall":
        n = np.array([0, 1.95, 0.06])
        h = np.array([0, 2.28 - nod * 0.10, 0.20 + nod * 0.22])
        robe(o, cloth, (0, 0.02, 0), 1.62, 0.44, 0.17, 8, 0.13, seed)
        robe(o, trim, (0, 1.10, 0), 0.56, 0.34, 0.12, 7, 0.10, seed + 2)
        p += [((0, 1.5, 0), n, 0.10, 0.055, 0.05), (n, h, 0.055, 0.06, 0.05)]
        p += [(h + [0, 0, -0.10], h + [0, -0.03, 0.12], 0.10, 0.07, 0.05)]
        # broad crest folding backward from the brow
        for g in (-2, -1, 0, 1, 2):
            p += [
                (
                    h + [0.02 * g, 0.05, -0.05],
                    h + [0.10 * g, 0.20 - 0.035 * abs(g), -0.30 + 0.03 * abs(g)],
                    0.075,
                    0.022,
                    0.07,
                )
            ]
        hands = [reach or (0.30, 0.95, 0.22), reach2 or (-0.28, 1.02, 0.24)]
        for g, q in zip((1, -1), hands):
            sh, q = np.array([0.17 * g, 1.52, 0.02]), np.asarray(q, float)
            el = (sh + q) / 2 + [0.10 * g, -0.12, -0.03]
            p += [(sh, el, 0.055, 0.038, 0.04), (el, q, 0.038, 0.026, 0.03)]
            v = nz(q - el)
            for f in (-1, 0, 1):
                p.append((q, q + v * 0.13 + np.array([0.035 * f, 0.02 * abs(f), 0]), 0.018, 0.009, 0.015))
        eye = [(h + [0.055 * g, 0.0, 0.17]) for g in (-1, 1)]
    elif kind == "wide":
        p += [((0, 0.62, 0), (0, 0.92, 0), 0.40, 0.36, 0.1), ((0, 1.05, 0.10), (0, 1.30, 0.20), 0.17, 0.14, 0.12)]
        for g in (-1, 1):
            p += [
                ((0.20 * g, 0.42, 0), (0.24 * g, 0.08, 0.04), 0.17, 0.12, 0.06),
                ((0.24 * g, 0.07, 0.0), (0.25 * g, 0.06, 0.18), 0.10, 0.08, 0.03),
            ]
        hands = [reach or (0.42, 0.75, 0.48), reach2 or (-0.42, 0.80, 0.46)]
        for g, q in zip((1, -1), hands):
            sh, q = np.array([0.34 * g, 1.02, 0.05]), np.asarray(q, float)
            el = (sh + q) / 2 + [0.16 * g, -0.10, 0]
            p += [(sh, el, 0.11, 0.08, 0.06), (el, q, 0.08, 0.065, 0.04)]
            p += [
                ((0.34 * g, 0.72, 0.10), (0.52 * g, 0.55, 0.22), 0.085, 0.06, 0.05),
                ((0.52 * g, 0.55, 0.22), (0.30 * g, 0.52, 0.44), 0.06, 0.05, 0.03),
            ]
        robe(o, cloth, (0, 0.25, 0), 0.72, 0.50, 0.30, 10, 0.06, seed)
        h = np.array([0, 1.30, 0.20])
        eye = [h + np.array([x, 0.045, 0.13]) for x in (-0.07, 0.07)]
    elif kind == "stalk":
        for a in (30, 150, 270):
            d = np.array([np.cos(np.radians(a)), 0, np.sin(np.radians(a))])
            p += [
                (d * 0.10 + [0, 0.85, 0], d * 0.34 + [0, 0.52, 0], 0.07, 0.035, 0.04),
                (d * 0.34 + [0, 0.52, 0], d * 0.28 + [0, 0.04, 0], 0.035, 0.028, 0.02),
            ]
        p += [((0, 0.88, 0), (0, 1.12, 0), 0.24, 0.15, 0.08), ((0, 1.12, 0), (0, 1.26, 0.02), 0.15, 0.10, 0.06)]
        robe(o, cloth, (0, 0.66, 0), 0.52, 0.36, 0.13, 6, 0.10, seed)
        eye = []
        for x, y, z in ((-0.13, 1.56, 0.10), (0.02, 1.68, 0.06), (0.16, 1.52, 0.12)):
            q = np.array([x, y - nod * 0.1, z + nod * 0.2])
            p += [((x * 0.4, 1.28, 0.02), q, 0.04, 0.024, 0.03), (q, q + [0, 0.02, 0.02], 0.065, 0.060, 0.02)]
            eye.append(q + [0, 0.02, 0.065])
        for g, q in zip((1, -1), (reach or (0.38, 0.95, 0.30), reach2 or (-0.36, 0.88, 0.28))):
            sh, q = np.array([0.15 * g, 1.08, 0.05]), np.asarray(q, float)
            el = (sh + q) / 2 + [0.10 * g, 0.10, 0]
            p += [(sh, el, 0.045, 0.030, 0.03), (el, q, 0.030, 0.034, 0.02)]
    else:
        p += [((0, 0.34, 0), (0, 0.44, 0.02), 0.19, 0.17, 0.08)]
        for g in (-1, 1):
            p += [
                ((0.08 * g, 0.22, 0), (0.09 * g, 0.05, 0.02), 0.055, 0.05, 0.04),
                ((0.09 * g, 0.045, 0), (0.09 * g, 0.04, 0.08), 0.045, 0.035, 0.02),
            ]
            p += [
                ((0.10 * g, 0.55, 0), (0.24 * g, 0.72, -0.05), 0.05, 0.020, 0.04),
                ((0.15 * g, 0.38, 0.05), reach if (reach and g > 0) else (0.24 * g, 0.28, 0.14), 0.04, 0.028, 0.03),
            ]
        eye = [np.array([0.065 * g, 0.47, 0.175]) for g in (-1, 1)]
    limbs(o, p, skin, res=res)
    if eyes:
        for e in eye:
            ball(o, e, 0.030 if kind != "small" else 0.034, eyes, 10)
    s.add(o, pos, yaw, scale)


# ---------------------------------------------------------------- provisional ship
def ship(s, hull, dark, glow, window, metal, pos=(0, 0, 0), R=None, scale=1.0, res=0.10, trim=None):
    """Small blunt utility vessel, nose toward +z, about 13 m long. Deliberately undecided design."""
    o = s.sub()
    trim = trim or dark

    def fn(X, Y, Z):
        rb = (
            lambda x, y, z, a, b, c, r: np.sqrt(
                np.maximum(np.abs(x) - a + r, 0) ** 2
                + np.maximum(np.abs(y) - b + r, 0) ** 2
                + np.maximum(np.abs(z) - c + r, 0) ** 2
            )
            - r
            + np.minimum(np.maximum(np.abs(x) - a + r, np.maximum(np.abs(y) - b + r, np.abs(z) - c + r)), 0)
        )
        tp = 1 - 0.32 * np.clip((Z - 1) / 5, 0, 1) - 0.12 * np.clip((-Z - 2) / 4, 0, 1)
        d = rb(X / tp, (Y + 0.10 * np.clip(Z, 0, 6)) / tp, Z, 1.55, 1.05, 5.2, 0.8) * 0.8
        d = np.minimum(d, rb(X - 0.35, Y - 1.05, Z - 1.1, 0.75, 0.55, 1.5, 0.35))
        for g in (-1, 1):
            d = np.minimum(
                d, np.maximum(np.hypot(X - 2.15 * g, Y + 0.35) - 0.62 + 0.03 * np.abs(Z + 2.6), np.abs(Z + 2.6) - 2.5)
            )
            d = np.minimum(d, rb(X - 1.6 * g, Y + 0.30, Z + 2.4, 0.7, 0.16, 1.1, 0.1))
        g = np.minimum(np.abs(((Z + 9) % 1.45) - 0.72), 9)
        return d + 0.035 * (g < 0.06)

    o.sdf(fn, (-3.2, -1.7, -6.0), (3.2, 2.2, 6.2), res, hull)
    for g in (-1, 1):
        o.lathe(
            [(0.0, 0.0), (0.50, 0.0), (0.56, -0.35), (0.62, -0.35), (0.62, 0.2)],
            (2.15 * g, -0.35, -5.05),
            dark,
            28,
            (0, 0, 1),
        )
        o.lathe([(0.0, 0.0), (0.44, 0.0)], (2.15 * g, -0.35, -5.12), glow, 24, (0, 0, 1))
    o.lathe([(0.0, 0.0), (0.34, 0.0)], (0, 0.1, -5.24), glow, 20, (0, 0, 1))
    o.box((0.35, 1.12, 2.62), (0.52, 0.17, 0.02), window)
    o.box((0, 0.02, 5.18), (0.42, 0.10, 0.03), window)
    for g in (-1, 1):
        for z in (0.4, 1.5, 2.6):
            o.box((g * 1.53, 0.25, z), (0.03, 0.10, 0.16), window)
    o.box((-0.75, 1.10, -1.7), (0.55, 0.22, 0.9), trim, bev=0.08)
    o.box((0.5, 1.08, -2.4), (0.35, 0.16, 0.6), metal, bev=0.06)
    o.tube([(-0.9, 1.05, 0.6), (-0.9, 1.9, 0.5), (-0.9, 2.5, 0.1)], 0.045, metal, 8)
    o.tube([(0.9, -1.0, -3.0), (0.9, -1.9, -4.4)], 0.06, metal, 8)
    o.box((0.9, -1.95, -4.5), (0.05, 0.35, 0.45), trim, bev=0.02)
    s.add(o, pos, R=np.eye(3) if R is None else R, scale=scale)


# ---------------------------------------------------------------- small objects
SKIN = [(0.20, 0.12, 0.08), (0.52, 0.34, 0.25), (0.34, 0.21, 0.13), (0.62, 0.43, 0.33)]
HAIR = [(0.025, 0.02, 0.018), (0.10, 0.055, 0.03), (0.03, 0.025, 0.02), (0.26, 0.12, 0.05)]


def crew(s, prefix="", suit=(0.42, 0.38, 0.30), legs=(0.13, 0.15, 0.18), pack=(0.50, 0.22, 0.08)):
    """Register clothing materials and return an outfit for human(). Skin and hair tones vary from person to person."""
    m = lambda n, c, **k: s.mat(prefix + n, c, tuple(1.25 * v for v in c), rough=0.8, scale=7, **k)
    o = dict(top=m("top", suit), legs=m("legs", legs), boots=m("boots", (0.045, 0.04, 0.035)), gloves=m("gloves", (0.09, 0.07, 0.06)), pack=m("pack", pack))
    o["skins"] = [m(f"skin{i}", c) for i, c in enumerate(SKIN)]
    o["hairs"] = [m(f"hair{i}", c) for i, c in enumerate(HAIR)]
    return o


def hat(s, c, mat, r=0.26, h=0.11, band=None, up=(0, 1, 0)):
    s.lathe(
        [(0, h), (0.085, h), (0.105, h * 0.6), (0.112, 0.0), (r, -0.025), (r, -0.035), (0.10, -0.012)], c, mat, 32, up
    )
    if band:
        s.lathe([(0.115, 0.0), (0.112, h * 0.35)], c, band, 32, up)


def jar(s, c, r, h, glass, lid, inside=None):
    s.lathe([(0, 0), (r, 0), (r * 1.04, h * 0.1), (r * 1.04, h * 0.8), (r * 0.8, h * 0.92), (r * 0.8, h)], c, glass, 24)
    s.lathe([(0, h * 1.12), (r * 0.86, h * 1.12), (r * 0.88, h * 0.98), (r * 0.8, h * 0.98)], c, lid, 24)
    if inside:
        ball(s, np.asarray(c) + [0, h * 0.45, 0], np.array([r * 0.6, h * 0.28, r * 0.6]), inside, 12)


def awning(s, mat, a, b, sag=0.25, n=20, ripple=0.03, seed=0):
    """Cloth sheet between edges a=(p0,p1) and b=(p0,p1)."""
    a0, a1, b0, b1 = [np.asarray(q, float) for q in (*a, *b)]
    U, V = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n))
    U, V = U[..., None], V[..., None]
    P = (a0 * (1 - U) + a1 * U) * (1 - V) + (b0 * (1 - U) + b1 * U) * V
    P[..., 1] -= (sag * 4 * V * (1 - V) * (0.6 + 1.6 * U * (1 - U)) + ripple * np.sin(U * 17 + seed + 3 * V))[..., 0]
    N = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0))
    N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12
    i = np.arange(n * n).reshape(n, n)
    q = lambda a, b, c: np.stack([a, b, c], -1).reshape(-1, 3)
    F = np.concatenate([q(i[:-1, :-1], i[1:, :-1], i[:-1, 1:]), q(i[1:, :-1], i[1:, 1:], i[:-1, 1:])])
    s.mesh(P.reshape(-1, 3), F, mat, N.reshape(-1, 3))
