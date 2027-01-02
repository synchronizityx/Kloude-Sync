"""Stages: empty backgrounds in separate layers. Everything is placed on a strip that wraps around, and seen without
perspective, so the left edge continues the right edge exactly."""

import numpy as np, cv2
from ..kit.scene import Scene, rot
from . import shoot
from .hero import rgb
from .shapes import A, ball, limb, loft, block, unit
from .things import THEMES, paints

h2 = lambda h: np.array([int(h[i : i + 2], 16) for i in (1, 3, 5)], np.float32) / 255

# A stage's weather and time of day: sky top, sky bottom, air colour, sun or moon colour, how bright the land is
TIMES = dict(
    morning=("#6fb7de", "#fdecc8", "#cfe6e2", "#fff6d8", 1.05), day=("#4fa3dd", "#dff1ee", "#bfe0ea", "#fffbe6", 1.08), golden=("#e59a62", "#ffe3a6", "#f3cf9c", "#fff0b8", 1.0), dusk=("#4a4a8c", "#f0a68c", "#b78fae", "#ffd9a8", 0.86), night=("#141b40", "#4a5f96", "#40568c", "#f0f4ff", 0.66), mist=("#8fb0b4", "#dfeae0", "#c6dad2", "#f8fbef", 0.96), deep=("#1f2b4a", "#3a6a78", "#2f5a6c", "#bff0e6", 0.72),
)
STAGES = dict(
    forest=[("Edge of the woods", "morning", 0), ("Deep woods", "mist", 1), ("Old grove", "dusk", 2)], cave=[("Cave mouth", "golden", 0), ("Crystal hall", "deep", 1), ("Glowing lake", "night", 2)],
    desert=[("Dune road", "day", 0), ("Red canyon", "golden", 1), ("Starlit ruins", "night", 2)], snow=[("Snowy pass", "day", 0), ("Frozen pines", "mist", 1), ("Aurora ridge", "night", 2)],
)
THEME_OF = dict(forest="storybook", cave="moonlit", desert="sunbaked", snow="frosty")


class Strip:
    """A place to put things that repeats every `w` metres."""

    def __init__(s, theme, w, h, seed):
        s.s = Scene()
        s.s.smooth = True
        paints(s.s, theme)
        s.w, s.h, s.q = w, h, np.random.default_rng(seed)

    def put(s, o, x, y=0, z=0, **k):
        for d in (-1, 0, 1):
            X = x % s.w - s.w / 2 + d * s.w
            if abs(X) < s.w / 2 + 4.5:  # the copies that can reach into the picture
                s.s.add(o, (X, y, z), **k)

    def hill(s, y, bumps, mat, z=0, thick=0.5, n=240, lumps=0.0):
        """Ground that wraps around: height y plus waves (times around, height, phase)."""
        x = np.linspace(-1.5 * s.w, 1.5 * s.w, 3 * n + 1)
        t = 2 * np.pi * x / s.w
        top = y + sum(a * np.sin(k * t + p) for k, a, p in bumps)
        prof = np.array([(-1.0, -1), (-0.55, -0.10), (-0.2, -0.015), (0.0, 0.0), (0.35, -0.02), (0.75, -0.14), (1.0, -0.45), (1.05, -12)])
        V = np.stack([np.stack([x, top + b, np.full_like(x, z + a * thick)], 1) for a, b in prof])
        K, N = V.shape[:2]
        k, j = np.meshgrid(np.arange(K - 1), np.arange(N - 1), indexing="ij")
        a, b = (k * N + j).ravel(), (k * N + j + 1).ravel()
        F = np.concatenate([np.stack([a, a + N, b], 1), np.stack([b, a + N, b + N], 1)])
        P = V.reshape(-1, 3)
        g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
        vn = np.stack([np.bincount(F.ravel(), np.repeat(g[:, c], 3), len(P)) for c in range(3)], 1)
        # texture fixed to a ring, so it also meets itself at the seam
        L = np.stack([np.cos(t) * s.w / 6.28, np.zeros_like(t), np.sin(t) * s.w / 6.28], 1)
        L = np.concatenate([L + A(0, b, a) for a, b in prof])
        s.s.mesh(P, F, mat, unit(vn), L)
        return lambda X: y + sum(a * np.sin(k * 2 * np.pi * (X % s.w - s.w / 2) / s.w + p) for k, a, p in bumps)

    def spread(s, n, wobble=0.35):
        """n places around the strip, evenly but not stiffly."""
        return (np.arange(n) + s.q.uniform(-wobble, wobble, n)) * s.w / n


# ---- things that grow. Each returns a small scene with its foot on y = 0.
def crown(o, c, r, q, mats, n=26, size=0.34):
    for i in range(int(n * 2.3)):  # many small tufts, each a little flattened and tilted, like pressed bits of clay
        v = unit(q.normal(size=3)) * A(1, 0.78, 0.7)
        w = r * size * 0.66 * q.uniform(0.7, 1.25)
        ball(o, A(*c) + v * r * q.uniform(0.60, 1.05), A(w * 1.18, w * 0.80, w), mats[0] if v[1] + 0.5 * v[0] * -1 + q.uniform(-0.5, 0.5) > -0.15 else mats[1], rot("z", q.uniform(-35, 35)), 9)


def tree(s, h, q, bare=False, trunk="wood2", mats=("leaf", "leaf2"), fat=1.0):
    o = s.s.sub()
    b = q.uniform(-0.12, 0.12) * h
    limb(o, [(0, -0.3, 0), (b * 0.3, h * 0.25, 0), (b, h * 0.52, 0), (b * 1.2, h * 0.75, 0)], [0.085 * h * fat, 0.052 * h * fat, 0.040 * h * fat, 0.022 * h * fat], trunk, n=20, seg=14)
    for a in q.uniform(0, 6.28, 5):
        d = A(np.cos(a), 0, abs(np.sin(a)) * 0.8 + 0.2)
        limb(o, [A(0, 0.07 * h, 0) + d * 0.02 * h, d * 0.085 * h + A(0, 0.018 * h, 0), d * 0.15 * h + A(0, -0.02 * h, 0)], [0.036 * h * fat, 0.026 * h * fat, 0.006 * h], trunk, n=9, seg=9)
    for e in (-1, 1, -0.6, 0.7):
        y = q.uniform(0.44, 0.62) * h
        tip = A(b + e * 0.20 * h, y + q.uniform(0.10, 0.20) * h, q.uniform(-0.05, 0.08) * h)
        limb(o, [(b * y / h * 1.7, y, 0), (b + e * 0.10 * h, y + 0.05 * h, 0), tip], [0.024 * h * fat, 0.017 * h, 0.008 * h], trunk, n=10, seg=9)
        bare or crown(o, tip + A(0, 0.03 * h, 0), 0.125 * h, q, mats, 15)
    bare or (crown(o, (b * 1.2, h * 0.84, 0), 0.185 * h, q, mats, 30), crown(o, (b * 0.6, h * 0.70, 0.06 * h), 0.15 * h, q, mats, 16))
    return o.merge()


def pine(s, h, q, snow=False):
    o = s.s.sub()
    limb(o, [(0, -0.3, 0), (0, h * 0.5, 0)], [0.045 * h, 0.022 * h], "wood2", n=8)
    for i in range(6):
        y, r = h * (0.20 + 0.135 * i), h * (0.235 - 0.034 * i)
        for a in np.arange(11) * 2 * np.pi / 11 + i * 0.4:
            d = A(np.cos(a), 0, np.sin(a))
            limb(o, [A(0, y + 0.13 * h, 0), d * r * 0.6 + A(0, y + 0.035 * h, 0), d * r * q.uniform(0.9, 1.1) + A(0, y - 0.03 * h, 0)], [0.03 * h, 0.046 * h, 0.010 * h], "leaf2" if q.random() > 0.45 else "leaf", n=9, seg=8)
            snow and ball(o, d * r * 0.62 + A(0, y + 0.065 * h, 0), A(0.055, 0.022, 0.05) * h, "grass", None, 9)
    limb(o, [(0, h * 0.95, 0), (0, h * 1.04, 0)], [0.026 * h, 0.005 * h], "leaf", n=5)
    return o.merge()


def fern(s, h, q, mat="leaf"):
    o = s.s.sub()
    for a in np.linspace(-1.15, 1.15, 7) + q.uniform(-0.1, 0.1, 7):
        l = h * q.uniform(0.75, 1.1)
        c = [A(np.sin(a) * l * t * (1 + 0.25 * t), l * (t * 1.15 - 0.55 * t * t * abs(a)), 0.18 * h * np.cos(3 * a) * t) for t in np.linspace(0, 1, 9)]
        limb(o, c, [0.028 * h, 0.012 * h], mat, n=12, seg=7)
        for t, p in zip(np.linspace(0, 1, 9)[2:], c[2:]):
            for e in (-1, 1):
                d = A(np.cos(a) * e, -np.sin(a) * e - 0.25, 0.2) * 0.17 * h * (1.15 - t)
                limb(o, [p, p + d * 0.6, p + d], [0.020 * h, 0.046 * h * (1.1 - t), 0.004 * h], mat, n=6, seg=7, flat=0.8)
    return o.merge()


def moonbell(s, h, q, n=4):
    """The world's own flower: a bent stem with lamps for petals. It turns up on every forest stage."""
    o = s.s.sub()
    e = 1 if q.random() > 0.5 else -1
    limb(o, [(0, 0, 0), (-e * 0.05 * h, h * 0.6, 0), (e * 0.10 * h, h, 0), (e * 0.42 * h, h * 0.92, 0), (e * 0.56 * h, h * 0.70, 0)], [0.032 * h, 0.022 * h, 0.012 * h], "leaf2", n=22, seg=9)
    for t in np.linspace(0.30, 0.56, n):
        y = h * (1.0 - 1.1 * (t - 0.28) ** 1.35)
        ball(o, (e * t * h, y - 0.10 * h, 0), A(0.055, 0.072, 0.055) * h, "lit", None, 10), ball(o, (e * t * h, y - 0.045 * h, 0), A(0.066, 0.040, 0.066) * h, "cloth", None, 10)
    [limb(o, [(0, 0, 0), (d * 0.14 * h, 0.16 * h, 0.05 * h), (d * 0.26 * h, 0.10 * h, 0.08 * h)], [0.02 * h, 0.05 * h, 0.004 * h], "leaf", n=8, flat=0.4) for d in (-1, 1)]
    return o.merge()


def boulder(s, r, q, mat="stone", moss="grass"):
    o = s.s.sub()
    f = q.normal(size=(4, 3)) * 1.5
    ball(o, (0, r * 0.45, 0), A(1.0, 0.72, 0.8) * r, mat, None, 20, lambda v: v * (1 + 0.13 * np.sin(v @ f.T).sum(-1, keepdims=True) / 2))
    moss and ball(o, (-0.05 * r, r * 0.98, 0), A(0.72, 0.20, 0.6) * r, moss, None, 14)
    return o.merge()


def standing(s, h, q):
    """A standing stone with a spiral, the other thing that returns from stage to stage."""
    o = s.s.sub()
    block(o, (0, h * 0.46, 0), A(0.17, 0.54, 0.12) * h, "stone", rot("z", q.uniform(-7, 7)), 0.55)
    a = np.linspace(0, 4.4 * np.pi, 46)
    limb(o, [A(0.0085 * b * np.cos(b), 0.60 + 0.0085 * b * np.sin(b), 0.118) * h for b in a], 0.011 * h, "lit", n=46, seg=7, soft=0), ball(o, (0, 0.03 * h, 0.05 * h), A(0.26, 0.06, 0.20) * h, "grass", None, 12)
    return o.merge()


def crystal(s, h, q, lit=True):
    o = s.s.sub()
    for i in range(6):
        a, l = q.uniform(-0.75, 0.75), h * q.uniform(0.45, 1.0)
        R = rot("z", -np.degrees(a)) @ rot("y", q.uniform(0, 60))
        w = l * 0.13
        P = [(w * np.cos(b), y * l, w * np.sin(b)) for b in np.arange(6) * np.pi / 3 for y in (-0.05, 0.76)] + [(0, l, 0)]
        o.hull(np.array(P) @ R.T + A(q.uniform(-0.12, 0.12) * h, 0, 0), ("gem", "cloth", "gem")[i % 3])
    lit and ball(o, (0, 0.10 * h, 0.10 * h), 0.05 * h, "spark", None, 8)
    return o.merge()


def cactus(s, h, q):
    o = s.s.sub()
    r = 0.10 * h
    limb(o, [(0, -0.2, 0), (0, h, 0)], r, "leaf2", n=12, seg=16)
    for e, y in ((-1, 0.38), (1, 0.55)):
        limb(o, [(0, y * h, 0), (e * 0.24 * h, y * h, 0), (e * 0.27 * h, (y + 0.28) * h, 0)], r * 0.66, "leaf", n=16, seg=14)
    ball(o, (0, h * 1.04 + r * 0.6, 0), r * 0.5, "accent", None, 9)
    return o.merge()


def arch(s, h, q, mat="stone"):
    o = s.s.sub()
    f = [0.20 * h, 0.15 * h, 0.13 * h, 0.14 * h, 0.21 * h]
    limb(o, [(-0.55 * h, -0.3, 0), (-0.50 * h, 0.55 * h, 0), (-0.12 * h, 0.92 * h, 0), (0.34 * h, 0.80 * h, 0), (0.55 * h, 0.35 * h, 0), (0.60 * h, -0.3, 0)], f, mat, n=26, seg=18, soft=5)
    [ball(o, (x * h, y * h, 0.05 * h), A(w, 0.035, 0.10) * h, "grass", rot("z", a), 12) for x, y, w, a in ((-0.30, 0.955, 0.13, 24), (-0.10, 1.01, 0.12, 6), (0.13, 0.99, 0.10, -12), (-0.44, 0.84, 0.07, 48))]
    return o.merge()


def pillar(s, h, q, broken=True):
    o = s.s.sub()
    block(o, (0, 0.06 * h, 0), A(0.15, 0.07, 0.15) * h, "stone2", None, 0.3)
    n = 5 if not broken else q.integers(2, 5)
    [loft(o, [(0, (0.12 + 0.17 * i) * h, 0), (0, (0.28 + 0.17 * i) * h, 0)], [(0.098 * h, 0.098 * h)] * 2, "stone" if i % 2 else "paper", power=2.4) for i in range(n)]
    broken or block(o, (0, 1.02 * h, 0), A(0.16, 0.05, 0.16) * h, "stone2", None, 0.3)
    return o.merge()


# ---------------------------------------------------------------- the layers of each place. k = 0, 1, 2 through the stages.
def far(s, place, k):
    q = s.q
    if place in ("forest", "snow", "desert"):
        y = s.hill(3.3, [(2, 0.55, 0.4), (3, 0.35, 2.0), (5, 0.16, 1.0)], "stone2" if place != "desert" else "stone2", -6, 1.2)
        for x in s.spread(6):
            H = q.uniform(2.2, 4.4) * (1.15 if place == "snow" else 0.9)
            o = s.s.sub()
            f = q.normal(size=(4, 3)) * 1.8
            if place == "desert":
                W = q.uniform(1.0, 1.9)
                loft(o, [(0, t * H * 0.75, 0) for t in (-0.6, 0, 0.45, 0.5, 0.92, 1.0)], [(W * 1.25, 0.8), (W * 1.05, 0.8), (W * 0.86, 0.7), (W * 0.74, 0.65), (W * 0.70, 0.6), (W * 0.60, 0.5)], "earth", power=2.8)
            else:
                P = np.array([(0, H, 0)] + [(np.cos(a) * H * r * q.uniform(0.85, 1.15), H * z + q.uniform(-0.08, 0.08) * H, np.sin(a) * H * 0.3) for r, z in ((0.20, 0.72), (0.45, 0.36), (0.85, -0.25)) for a in np.arange(7) * 0.9])
                o.hull(P, "stone2")
                o.hull(P[0] + (P[:8] - P[0]) * 1.02 + A(0, 0.012 * H, 0.06), "white")
            s.put(o.merge(), x, y(x) - 0.25, -7)
    if place == "forest":
        y = s.hill(3.2 if k != 1 else 2.6, [(1, 0.35, 1.0), (3, 0.25, 0.2), (4, 0.14, 2.2)], "leaf2", -4, 1.0)
        for x in s.spread(26 if k != 1 else 34):
            s.put(tree(s, q.uniform(1.5, 2.6) * (1 if k != 1 else 1.6), q), x, y(x) - 0.1, -4 + q.uniform(-0.4, 0.4))
    if place == "snow":
        y = s.hill(3.0, [(1, 0.4, 0.5), (3, 0.22, 1.2)], "grass", -4, 1.0)
        [s.put(pine(s, q.uniform(1.2, 2.3), q, True), x, y(x) - 0.1, -4) for x in s.spread(24)]
    if place == "desert":
        y = s.hill(2.7, [(1, 0.5, 2.2), (2, 0.3, 0.3)], "stone", -4, 1.0)
        [s.put(pillar(s, q.uniform(0.9, 1.7), q), x, y(x) - 0.1, -4) for x in s.spread(3 + 3 * k)]
    if place == "cave":
        y = s.hill(2.6, [(1, 0.5, 0.4), (3, 0.35, 1.5), (5, 0.2, 0.2)], "stone2", -5, 1.0)
        for x in s.spread(15):
            H = q.uniform(1.2, 3.2)
            up = q.random() > 0.5
            o = s.s.sub()
            limb(o, [(0, -0.4, 0), (0, H * 0.5, 0), (0.05, H, 0)], [0.30 * H**0.6, 0.16 * H**0.6, 0.03], "stone2", n=12, seg=12)
            s.put(o.merge(), x, y(x) - 0.2 if up else s.h + 0.3, -5, **({} if up else dict(R=rot("z", 180))))
        [s.put(crystal(s, q.uniform(0.7, 1.5), q, False), x, y(x) - 0.1, -4.2) for x in s.spread(7 + 2 * k)]


def mid(s, place, k):
    q = s.q
    if place == "forest":
        y = s.hill(2.05, [(1, 0.28, 2.0), (2, 0.22, 0.7), (5, 0.06, 1.0)], "grass", 0, 1.4)
        n = (9, 11, 7)[k]
        for i, x in enumerate(s.spread(n)):
            s.put(tree(s, q.uniform(3.6, 5.2) * (1, 1.35, 1.15)[k], q, fat=(1, 1.25, 1.5)[k]), x, y(x) - 0.12, -0.7 + 0.35 * (i % 3))
        [s.put(fern(s, q.uniform(0.45, 0.75), q), x, y(x) - 0.03, 0.5) for x in s.spread(13)]
        [s.put(moonbell(s, q.uniform(0.7, 1.1), q), x, y(x) - 0.03, 0.6) for x in s.spread((3, 6, 8)[k])]
        k == 2 and [s.put(standing(s, q.uniform(1.3, 2.1), q), x, y(x) - 0.05, 0.2) for x in s.spread(4)]
        k == 0 and s.put(standing(s, 1.25, q), s.w * 0.7, y(s.w * 0.7) - 0.05, 0.5)
    if place == "snow":
        y = s.hill(2.0, [(1, 0.3, 1.0), (3, 0.16, 0.7)], "grass", 0, 1.4)
        [s.put(pine(s, q.uniform(2.6, 4.6), q, True), x, y(x) - 0.1, -0.6 + 0.3 * (i % 3)) for i, x in enumerate(s.spread((9, 14, 8)[k]))], [s.put(boulder(s, q.uniform(0.3, 0.6), q), x, y(x) - 0.1, 0.5) for x in s.spread(5)]
        k and [s.put(standing(s, q.uniform(1.2, 1.9), q), x, y(x) - 0.05, 0.3) for x in s.spread(2 + k)]
    if place == "desert":
        y = s.hill(1.9, [(1, 0.35, 0.4), (2, 0.2, 1.7)], "grass", 0, 1.5)
        [s.put(cactus(s, q.uniform(1.1, 2.2), q), x, y(x) - 0.1, 0.1) for x in s.spread((6, 4, 3)[k])], [s.put(boulder(s, q.uniform(0.35, 0.8), q, "earth", None), x, y(x) - 0.1, 0.4) for x in s.spread(6)]
        k >= 1 and [s.put(arch(s, q.uniform(2.4, 3.3), q, "earth"), x, y(x) - 0.1, -0.7) for x in s.spread(2)]
        k == 2 and [s.put(pillar(s, q.uniform(2.0, 3.2), q), x, y(x) - 0.1, 0) for x in s.spread(6)]
    if place == "cave":
        y = s.hill(1.7, [(1, 0.3, 0.9), (3, 0.2, 0.1), (6, 0.07, 1)], "stone", 0, 1.3)
        for x in s.spread(8):
            o = s.s.sub()
            H = q.uniform(1.6, 3.4)
            limb(o, [(0, -0.5, 0), (0.05, H * 0.5, 0), (0, H, 0)], [0.46, 0.24, 0.03], "stone", n=12, seg=14), s.put(o.merge(), x, s.h + 0.3, -0.3, R=rot("z", 180))
        [s.put(crystal(s, q.uniform(0.8, 1.9) * (0.7 + 0.3 * k), q), x, y(x) - 0.08, 0.2) for x in s.spread((4, 9, 7)[k])]
        from .things import mushroom

        for x in s.spread(6):
            o = s.s.sub()
            mushroom(o, 0, q), s.put(o.merge(), x, y(x) - 0.03, 0.6, scale=q.uniform(1.0, 2.2))


def near(s, place, k):
    """Right behind the play area. Ends at the ground line, so game platforms sit cleanly in front of it."""
    q = s.q
    g = dict(forest="grass", snow="grass", desert="stone", cave="stone2")[place]
    y = s.hill(1.02, [(2, 0.07, 0.6), (5, 0.035, 1.7)], g, 0, 1.2)
    if place == "forest":
        for i, x in enumerate(s.spread((3, 4, 3)[k])):
            s.put(tree(s, q.uniform(8.5, 10.5), q, fat=(0.75, 0.9, 1.25)[k]), x, y(x) - 0.1, -0.9)
        [s.put(bush_(s, q.uniform(0.9, 1.5), q), x, y(x) - 0.08, -0.3) for x in s.spread(5)], [s.put(fern(s, q.uniform(0.5, 0.9), q, "leaf" if q.random() > 0.4 else "leaf2"), x, y(x) - 0.03, 0.2) for x in s.spread(11)], [s.put(boulder(s, q.uniform(0.25, 0.5), q), x, y(x) - 0.06, 0.1) for x in s.spread(4)]
        [s.put(moonbell(s, q.uniform(0.8, 1.35), q), x, y(x) - 0.03, 0.3) for x in s.spread((2, 4, 5)[k])]
        k == 2 and s.put(arch(s, 4.2, q, "wood2"), s.w * 0.5, y(s.w * 0.5) - 0.1, -0.6)
    if place == "snow":
        [s.put(pine(s, q.uniform(5.5, 7.5), q, True), x, y(x) - 0.1, -0.8) for x in s.spread(3)], [s.put(boulder(s, q.uniform(0.35, 0.75), q), x, y(x) - 0.06, 0) for x in s.spread(6)]
    if place == "desert":
        [s.put(cactus(s, q.uniform(2.2, 3.2), q), x, y(x) - 0.1, -0.3) for x in s.spread(2)], [s.put(boulder(s, q.uniform(0.3, 0.8), q, "earth", None), x, y(x) - 0.06, 0) for x in s.spread(7)], k == 2 and [s.put(pillar(s, 3.9, q, i == 1), x, y(x) - 0.1, -0.5) for i, x in enumerate(s.spread(3))]
    if place == "cave":
        [s.put(boulder(s, q.uniform(0.4, 1.0), q, "stone2", None), x, y(x) - 0.1, 0) for x in s.spread(7)], [s.put(crystal(s, q.uniform(0.9, 1.7), q), x, y(x) - 0.06, 0.3) for x in s.spread(3 + k)]
        for x in s.spread(3):
            o = s.s.sub()
            limb(o, [(0, -1, 0), (0.1, s.h * 0.5, 0), (-0.1, s.h + 1, 0)], [0.75, 0.42, 0.85], "stone2", n=18, seg=18), s.put(o.merge(), x, 0, -1.1)


def bush_(s, r, q):
    o = s.s.sub()
    crown(o, (0, r * 0.38, 0), r * 0.62, q, ("leaf", "leaf2"), 24, 0.36)
    return o.merge()


def front(s, place, k):
    """In front of the player: only low plants and the top corners, never the middle."""
    q = s.q
    low = dict(forest=lambda: fern(s, q.uniform(0.9, 1.3), q, "leaf2"), snow=lambda: boulder(s, q.uniform(0.4, 0.7), q), desert=lambda: boulder(s, q.uniform(0.35, 0.6), q, "earth", None), cave=lambda: crystal(s, q.uniform(0.6, 1.0), q, False))[place]
    for x in s.spread(5, 0.3):
        s.put(low(), x, -0.45, 2)
    if place in ("forest", "snow"):
        for x in s.spread(2, 0.2):
            o = s.s.sub()
            crown(o, (0, 0, 0), 1.25, q, ("leaf2", "leaf2") if place == "forest" else ("leaf2", "grass"), 30, 0.30), s.put(o.merge(), x, s.h + 0.45, 2)
    if place == "cave":
        for x in s.spread(6):
            o = s.s.sub()
            H = q.uniform(0.7, 1.5)
            limb(o, [(0, -0.3, 0), (0, H, 0)], [0.34, 0.03], "stone2", n=8, seg=12), s.put(o.merge(), x, s.h + 0.1, 2, R=rot("z", 180))


def sky(w, h, time, place, k, seed, theme, style, v):
    top, bot, air, sun, _ = TIMES[time]
    q = np.random.default_rng(seed + 9)
    y = np.linspace(0, 1, h)[:, None, None].astype(np.float32)
    t = np.clip(y / 0.78, 0, 1) ** 1.15
    im = h2(top) * (1 - t) + h2(bot) * t
    im = np.broadcast_to(im, (h, w, 3)).copy()
    X, Y = np.meshgrid(np.arange(w), np.arange(h))
    wrap = lambda cx: np.minimum(np.abs(X - cx), w - np.abs(X - cx))
    if place == "cave":  # no sky underground: only a far glow
        d = np.hypot(wrap(w * 0.55) / 1.9, Y - h * 0.5) / h
        return np.clip(im * 0.75 + h2(sun) * 0.30 * np.exp(-((d / 0.30) ** 2))[..., None], 0, 1)
    cx, cy, r = w * (0.66, 0.5, 0.34)[k], h * (0.20, 0.24, 0.30)[k], h * (0.050 if time in ("night", "deep") else 0.062)
    d = np.hypot(wrap(cx), Y - cy)
    im += ((h2(sun) - im) * (0.62 * np.exp(-((d / (r * 3.4)) ** 2)) + 0.25 * np.exp(-((d / (r * 9)) ** 2)))[..., None]).astype(np.float32)
    im += (h2(sun) - im) * np.clip(r - d + 0.5, 0, 1)[..., None]
    if time in ("night", "dusk", "deep"):
        for _ in range(150 if time != "dusk" else 45):
            sx, sy, b, z = q.uniform(0, w), h * 0.62 * q.random() ** 1.3, q.uniform(0.35, 1), q.uniform(0.7, 1.9) * h / 1080
            x0, y0 = int(sx), int(sy)
            p = int(4 * z + 2)
            ys, xs = np.mgrid[max(0, y0 - p) : min(h, y0 + p + 1), x0 - p : x0 + p + 1]
            g = b * np.exp(-(((xs - sx) ** 2 + (ys - sy) ** 2) / (z * z)))[..., None]
            im[ys, xs % w] += (1 - im[ys, xs % w]) * g
    if place == "snow" and time == "night":  # ribbons of light
        for c, yy, f in (("#7ff0c0", 0.20, 2), ("#8fb8ff", 0.28, 3)):
            m = h * (yy + 0.05 * np.sin(2 * np.pi * f * X / w + yy * 30) + 0.02 * np.sin(2 * np.pi * 5 * X / w))
            a = np.exp(-np.maximum(m - Y, 0) / (h * 0.13)) * (Y < m) * np.clip((Y - m + h * 0.3) / (h * 0.3), 0, 1) * (0.65 + 0.35 * np.sin(2 * np.pi * 17 * X / w + 3 * np.sin(2 * np.pi * 3 * X / w)))
            im += (h2(c) - im) * (0.5 * cv2.GaussianBlur(np.hstack([a, a, a]).astype(np.float32), (0, 0), h / 200)[:, w : 2 * w])[..., None]
    return np.clip(im, 0, 1)


def clouds(s, k, n):
    q = s.q
    for i, x in enumerate(s.spread(n)):
        o = s.s.sub()
        W = q.uniform(0.9, 1.8)
        for j in range(13):
            t = q.uniform(-1, 1)
            ball(o, (t * W, 0.34 * (1 - t * t) * q.uniform(0.2, 1.3), q.uniform(-0.2, 0.2)), q.uniform(0.20, 0.38) * (1.15 - 0.6 * abs(t)), "white", None, 12)
        s.put(o.merge(), x, s.h * q.uniform(0.66, 0.90), -9, scale=(1, 0.8, 1))


# name, maker, parallax speed (1 = moves with the ground), share of the distance colour, land brightness, low mist
LAYERS = [("sky", None, 0.05, 0, 1, 0), ("far", far, 0.25, 0.58, 1.0, 0.10), ("mid", mid, 0.55, 0.27, 1.0, 0.14), ("near", near, 0.85, 0.11, 0.95, 0.04), ("front", front, 1.25, 0.06, 0.55, 0)]


def render(place, k, w, h, seed, style, v, fine=2, theme=None, time=None, only=None):
    """{layer name: RGBA picture}, each exactly w x h and wrapping around sideways."""
    theme = THEMES[theme or THEME_OF[place]]
    time = time or STAGES[place][k][1]
    _, _, air, sun, lum = TIMES[time]
    unit = h / 8.44  # metres to pixels: a stage is 8.44 m high, so a 1.14 m character fits at 128 px per metre on 1080
    W, pad = w / unit, 24
    out = {}
    for name, make, _, fade, tint, low in LAYERS:
        if only and name not in only:
            continue
        s = Strip(theme, W, h / unit, seed * 101 + k * 13 + len(name) * 7)
        if name == "sky":
            bg = sky(w, h, time, place, k, seed, theme, style, v)
            if place != "cave":
                clouds(s, k, 6)
            else:
                ball(s.s, (0, -50, 0), 0.1, "stone")
        else:
            make(s, place, k)
        f = shoot.frame(s.s, w + 2 * pad, h, unit, ((w + 2 * pad) / 2, h), fine, sun=(-0.5, 0.75, 0.45), aosz=0.5, rays=8)
        if name == "sky":
            q = style.layer(f, v, fine, h2(air), 0.30, 0.55 + 0.45 * min(1, lum))[:, pad:-pad]
            a = q[..., 3:] * 0.92
            out[name] = np.dstack([q[..., :3] * a + bg * (1 - a), np.ones((h, w))]).astype(np.float32)
            continue
        q = style.layer(f, v, fine, h2(air), fade, tint * lum, low)[:, pad:-pad]
        if name == "front":
            q = cv2.GaussianBlur(np.dstack([q[..., :3] * q[..., 3:], q[..., 3]])[:, np.r_[w - 16 : w, 0:w, 0:16]], (0, 0), h / 700)[:, 16:-16]
            q = np.dstack([q[..., :3] / np.maximum(q[..., 3:], 1e-3), q[..., 3]])
        out[name] = np.clip(q, 0, 1).astype(np.float32)
    return out


def seam(img):
    """How visible the joint is: the step across it, compared with normal steps between neighbouring columns (1 = same)."""
    p = np.dstack([img[..., :3] * img[..., 3:], img[..., 3]])
    d = np.abs(np.diff(p, axis=1)).mean((0, 2))
    return float(np.abs(p[:, 0] - p[:, -1]).mean() / (np.percentile(d, 95) + 1e-5))


def stack(layers):
    im = None
    for n, *_ in LAYERS:
        if n in layers:
            q = layers[n]
            im = q[..., :3] if im is None else im * (1 - q[..., 3:]) + q[..., :3] * q[..., 3:]
    return im


# ---------------------------------------------------------------- ground and platforms
def tiles(place, size, style, v, seed, fine=3, theme=None):
    """Tiles that join on every side: name -> RGBA, size x size pixels. One tile is one metre."""
    th = THEMES[theme or THEME_OF[place]]
    top = dict(forest="grass", snow="grass", desert="stone", cave="stone2")[place]
    q = np.random.default_rng(seed)
    bits = [(q.random(), q.uniform(0.10, 0.80), q.uniform(0.035, 0.085), q.random()) for _ in range(9)]
    tuft = [((i + q.uniform(0.1, 0.9)) / 11, q.uniform(0.028, 0.062)) for i in range(11)]
    out = {}

    def shot(fn, w=1, h=1):
        s = Scene()
        s.smooth = True
        paints(s, th)
        for m in s.m:
            m[12] = m[13] = 0.0  # no clay texture here: it would not meet itself at the joints
            m[3:6] = m[0:3]
        fn(s)
        return style.cutout(shoot.frame(s, int(w * size), int(h * size), size, (w * size / 2, h * size), fine, rays=16), {**v, "look": "painted", "outline": 0.0}, fine)

    def ground(s, a, b, y0=0.0, cap=True, body="earth", deep=3):
        """Earth from x = a to b, rounded where it ends. a, b = None: goes on forever."""
        A_, B_ = -4 if a is None else a, 4 if b is None else b
        block(s, ((A_ + B_) / 2, 0.44 - deep / 2 + y0, 0), ((B_ - A_) / 2, deep / 2 + 0.44, 0.5), body, None, 0.0 if a is None and b is None else 0.05)
        for i in range(-4, 5):
            for x, y, r, c in bits:
                X = x + i - 0.5
                if A_ + r < X < B_ - r:
                    for d in range(0, 3):
                        ball(s, (X, y - d + y0, 0.5), (r * 1.3, r, 0.04), "stone2" if c > 0.45 else "wood2", None, 10)
            if cap:
                for x, r in tuft:
                    X = x + i - 0.5
                    A_ < X < B_ and ball(s, (X, 0.815 + y0, 0.44), (r * 1.1, r * 1.7, 0.10), top, None, 12)
        cap and limb(s, [(A_ + 0.02, 0.90 + y0, 0.30), (B_ - 0.02, 0.90 + y0, 0.30)], 0.098, top, n=40, seg=16), cap and block(s, ((A_ + B_) / 2, 0.90 + y0, -0.1), ((B_ - A_) / 2, 0.095, 0.45), top, None, 0.05)

    out["ground_left"], out["ground_mid"], out["ground_right"] = shot(lambda s: ground(s, -0.5, None)), shot(lambda s: ground(s, None, None)), shot(lambda s: ground(s, None, 0.5))
    out["wall_left"], out["fill"], out["wall_right"] = shot(lambda s: ground(s, -0.5, None, cap=False, y0=1)), shot(lambda s: ground(s, None, None, cap=False, y0=1)), shot(lambda s: ground(s, None, 0.5, cap=False, y0=1))

    def plat(s, a, b):
        A_, B_ = -4 if a is None else a, 4 if b is None else b
        for i in range(-4, 5):
            X = i + 0.0
            A_ < X < B_ and [block(s, (X + e * 0.25, 0.80, 0), (0.246, 0.10, 0.30), "wood" if e > 0 else "wood2", None, 0.12) for e in (-1, 1) if A_ < X + e * 0.25 < B_]
        limb(s, [(A_ + 0.05, 0.66, 0.16), (B_ - 0.05, 0.66, 0.16)], 0.05, "wood2", n=30, seg=12)
        for i in range(-4, 5):
            A_ < i < B_ and ball(s, (i, 0.80, 0.31), 0.026, "metal", None, 9)
        for x in [A_] * (a is not None) + [B_] * (b is not None):
            limb(s, [(x * 0.90, 0.66, 0.2), (x * 0.90, 0.94, 0.2)], 0.055, "metal", n=6)

    out["platform_left"], out["platform_mid"], out["platform_right"], out["platform_single"] = shot(lambda s: plat(s, -0.5, None)), shot(lambda s: plat(s, None, None)), shot(lambda s: plat(s, None, 0.5)), shot(lambda s: plat(s, -0.5, 0.5))
    return out
