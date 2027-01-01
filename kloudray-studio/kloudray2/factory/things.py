"""Objects, items, effects, menu parts and letters, all sculpted from the same clay as the characters. Each maker adds one
thing to scene s, standing on y = 0 (items float around the middle), in metres, so everything fits next to a character."""

import numpy as np
from ..kit.scene import Scene, rot
from .hero import rgb, clay
from .shapes import A, ball, limb, loft, block, unit, bend

THEMES = {  # one palette per project: every object, menu and stage uses these names
    "storybook": dict(wood="#8a5a33", wood2="#5f3b22", stone="#8d8a86", stone2="#6b6a70", metal="#c9963f", iron="#5b6270", accent="#c23a30", accent2="#2f63b5", leaf="#5c9a45", leaf2="#3c7a4a", cloth="#2a938f", paper="#f1e2c0", glow="#ffd98a", gem="#4fc0d0", earth="#7a4e33", grass="#74ab46", ink="#3a2430"),
    "moonlit": dict(wood="#6b5470", wood2="#45385a", stone="#7c86a3", stone2="#565f80", metal="#b9c0d8", iron="#4b5478", accent="#c43f86", accent2="#4f7bd0", leaf="#4f8a8a", leaf2="#356a78", cloth="#7a4bb0", paper="#dfe3f5", glow="#a8e6ff", gem="#b98cf0", earth="#4c4468", grass="#5f9a94", ink="#251c3c"),
    "sunbaked": dict(wood="#a8703a", wood2="#7a4a2c", stone="#c9a06b", stone2="#a67a4c", metal="#d8a040", iron="#77624f", accent="#d4572c", accent2="#2a938f", leaf="#8ea04a", leaf2="#6b8043", cloth="#c23a30", paper="#f6e6bf", glow="#ffe08a", gem="#3fb6a8", earth="#b06f3e", grass="#c4a24a", ink="#4a2a20"),
    "frosty": dict(wood="#8a6a58", wood2="#5f4a48", stone="#9db2c4", stone2="#7890a8", metal="#c3ccd8", iron="#5f7088", accent="#c8453e", accent2="#3a6fc0", leaf="#4f8f86", leaf2="#37706e", cloth="#c8453e", paper="#f4f4ee", glow="#ffe2a0", gem="#7fd4f0", earth="#6f7f98", grass="#eaf2f6", ink="#263248"),
}


def paints(s, theme):
    for n, c in theme.items():
        s.mat(n, rgb(c), clay(c), rough=dict(metal=0.24, iron=0.35, gem=0.10, glow=0.4).get(n, 0.7), scale=0 if n in ("gem", "glow") else 6, bump=0 if n in ("gem", "metal", "glow") else 0.05, contrast=1.6)
    s.mat("lit", rgb(theme["glow"]), e=tuple(1.5 * np.array(rgb(theme["glow"])) + 0.15)), s.mat("hot", (1, 1, 1), e=(1.7, 1.5, 1.0)), s.mat("fire", (1, 0.4, 0.1), e=(1.55, 0.48, 0.07)), s.mat("spark", (1, 1, 1), e=tuple(1.3 * np.array(rgb(theme["gem"])) + 0.25))
    s.mat("smoke", rgb("#d9d2cc"), rgb("#b9b0ae"), rough=0.9, scale=5, bump=0.08, contrast=1.6), s.mat("soot", rgb("#6d6468"), rgb("#514a50"), rough=0.9, scale=5, bump=0.08, contrast=1.6), s.mat("water", rgb("#5fb6e0"), rough=0.12), s.mat("foam", rgb("#e9f7fb"), rough=0.5)
    s.mat("gold", rgb("#f0b73a"), rough=0.18), s.mat("gold2", rgb("#b87a22"), rough=0.3), s.mat("red", rgb("#d8402f"), rough=0.25), s.mat("green", rgb("#68b04a"), rough=0.5), s.mat("white", rgb("#fbfaf5"), rough=0.4), s.mat("black", rgb("#2b2630"), rough=0.5), s.mat("gloss", tuple(np.minimum(1, np.array(rgb(theme["gem"])) * 1.3)), rough=0.08)


def plank(o, c, h, mat, q, R=None):
    """A board that was clearly cut by hand."""
    block(o, c, A(*h) * (1 + q.uniform(-0.05, 0.05, 3)), mat, rot("z", q.uniform(-1.6, 1.6)) if R is None else R, 0.22)


def spin_ring(c, r, axis="z", n=33, k=1.0):
    a = np.linspace(0, 2 * np.pi, n)
    p = np.stack([np.cos(a) * r, np.sin(a) * r * k, 0 * a], 1)
    return (p if axis == "z" else p[:, [0, 2, 1]]) + np.asarray(c, float)


# ------------------------------------------------ objects: maker(o, t, q). t runs 0 to 1 through the states (closed to open).
def door(o, t, q):
    for e in (-1, 1):
        loft(o, [(e * 0.50, y, 0) for y in (0, 0.1, 1.1, 1.25)], [(0.13, 0.15), (0.11, 0.13), (0.105, 0.125), (0.12, 0.14)], "stone", power=4)
    for i in range(7):
        a = np.pi * (i + 0.5) / 7
        block(o, (0.50 * np.cos(a), 1.25 + 0.50 * np.sin(a), 0), (0.115, 0.115, 0.14), "stone" if i % 2 else "stone2", rot("z", np.degrees(a)), 0.3)
    block(o, (0, 0.03, 0.06), (0.62, 0.045, 0.20), "stone2", None, 0.3), block(o, (0, 0.75, -0.14), (0.45, 0.75, 0.02), "black", None, 0.1), ball(o, (0, 1.25, -0.14), (0.45, 0.45, 0.02), "black")
    d = o.sub()
    for i in range(5):
        x = (i - 2) * 0.158 + 0.39
        plank(d, (x, (1.27 + 0.36 * np.sqrt(max(0, 1 - ((x - 0.39) / 0.42) ** 2))) / 2 + 0.06, 0), (0.077, (1.27 + 0.36 * np.sqrt(max(0, 1 - ((x - 0.39) / 0.42) ** 2))) / 2 - 0.02, 0.035), "wood" if i % 2 else "cloth", q)
    for y in (0.38, 1.10):
        block(d, (0.36, y, 0.045), (0.36, 0.045, 0.016), "iron", None, 0.3), [ball(d, (x, y, 0.065), 0.020, "metal", None, 8) for x in (0.12, 0.36, 0.60)]
    limb(d, spin_ring((0.66, 0.74, 0.07), 0.055), 0.014, "metal", n=33, seg=8)
    o.add(d, (-0.39, 0, 0.02), yaw=-82 * t)


def chest(o, t, q):
    for i in range(4):
        plank(o, (0, 0.075 + i * 0.098, 0), (0.36, 0.052, 0.235), "wood" if i % 2 else "wood2", q, np.eye(3))
    for x in (-0.30, 0.30):
        block(o, (x, 0.215, 0), (0.045, 0.225, 0.25), "metal", None, 0.25)
    block(o, (0, 0.42, 0), (0.33, 0.02, 0.21), "black", None, 0.1)
    if t > 0.3:
        for i in range(24):
            ball(o, (q.uniform(-0.25, 0.25), 0.40 + 0.085 * q.random() * t, q.uniform(-0.12, 0.17)), (0.055, 0.055, 0.016), "gold", rot("x", q.uniform(20, 80)) @ rot("y", q.uniform(-60, 60)), 10)
        ball(o, (0.10, 0.48, 0.06), 0.052, "gem", None, 7), ball(o, (-0.14, 0.47, 0.04), 0.045, "red", None, 7)
    l = o.sub()
    arc = lambda x, r, m, w: loft(l, [(x - w, 0, 0.225), (x + w, 0, 0.225)], [(r, r * 0.80)] * 2, m, side=(0, 0, 1), front=(0, 1, 0), power=2)
    for x, m in ((-0.18, "wood"), (0, "wood2"), (0.18, "wood")):
        arc(x, 0.225, m, 0.105)
    for x in (-0.30, 0.30):
        arc(x, 0.245, "metal", 0.045)
    block(l, (0, -0.10, 0.225), (0.40, 0.095, 0.27), "cut") if "cut" in o.names else None
    block(l, (0, 0.0, 0.47), (0.07, 0.085, 0.030), "metal", None, 0.3), ball(l, (0, -0.01, 0.50), (0.020, 0.028, 0.012), "black", None, 10)
    o.add(l, (0, 0.43, -0.225), R=rot("x", -72 * t))


def crate(o, t, q):
    for i in range(4):
        plank(o, (0, 0.10 + i * 0.155, 0), (0.30, 0.073, 0.30), "wood", q, np.eye(3))
    for x in (-0.28, 0.28):
        for z in (-0.28, 0.28):
            block(o, (x, 0.33, z), (0.055, 0.345, 0.055), "wood2", None, 0.25)
    for z, yw in ((0.31, 0), (0.31, 90), (0.31, -90)):
        b = o.sub()
        block(b, (0, 0.33, z), (0.036, 0.36, 0.022), "wood2", rot("z", 41), 0.25), [block(b, (0, y, z), (0.30, 0.045, 0.026), "wood2", None, 0.25) for y in (0.05, 0.61)]
        [ball(b, (x, y, z + 0.03), 0.014, "metal", None, 6) for x in (-0.25, 0.25) for y in (0.05, 0.61)], o.add(b, yaw=yw)
    block(o, (0, 0.655, 0), (0.32, 0.03, 0.32), "wood", None, 0.2)


def barrel(o, t, q):
    loft(o, [(0, y, 0) for y in (0, 0.02, 0.35, 0.68, 0.70)], [(0.20, 0.20), (0.22, 0.22), (0.285, 0.285), (0.22, 0.22), (0.20, 0.20)], "wood", power=2, fine=4), [limb(o, spin_ring((0, y, 0), r, "y"), 0.022, "iron", n=33, seg=8) for y, r in ((0.10, 0.245), (0.26, 0.277), (0.44, 0.277), (0.60, 0.245))]
    ball(o, (0, 0.70, 0), (0.185, 0.02, 0.185), "wood2")


def switch(o, t, q):
    block(o, (0, 0.06, 0), (0.24, 0.07, 0.16), "stone", None, 0.35), block(o, (0, 0.14, 0), (0.17, 0.03, 0.10), "iron", None, 0.3)
    a = np.radians(38 - 76 * t)
    e = A(-np.sin(a), np.cos(a), 0) * 0.42 + A(0, 0.14, 0)
    limb(o, [(0, 0.14, 0), e], [0.028, 0.022], "metal"), ball(o, e, 0.072, "lit" if t > 0.5 else "accent")


def lantern_post(o, t, q):
    limb(o, [(0, 0, 0), (0.02, 0.8, 0), (-0.01, 1.45, 0), (0.14, 1.72, 0), (0.30, 1.66, 0)], [0.055, 0.042, 0.036, 0.030], "iron", n=20), ball(o, (0, 0.04, 0), (0.14, 0.07, 0.14), "iron"), lantern(o, t, q, (0.30, 1.40, 0), 0.9)


def lantern(o, t, q, c=(0, 0, 0), k=1.0):
    c = A(*c)
    ball(o, c, A(0.085, 0.105, 0.085) * k, "lit"), [limb(o, [c + A(np.cos(a) * 0.05, -0.12, np.sin(a) * 0.05) * k, c + A(np.cos(a) * 0.115, 0, np.sin(a) * 0.115) * k, c + A(np.cos(a) * 0.05, 0.12, np.sin(a) * 0.05) * k], 0.012 * k, "metal", n=9, seg=7) for a in np.arange(6) * np.pi / 3 + 0.3]
    ball(o, c + A(0, 0.135, 0) * k, A(0.085, 0.045, 0.085) * k, "metal"), ball(o, c - A(0, 0.13, 0) * k, A(0.08, 0.03, 0.08) * k, "metal"), limb(o, spin_ring(c + A(0, 0.215, 0) * k, 0.05 * k), 0.011 * k, "metal", n=33, seg=7)


def sign(o, t, q):
    limb(o, [(0, 0, -0.03), (0.01, 0.9, -0.03)], [0.055, 0.045], "wood2"), plank(o, (0.03, 0.72, 0.03), (0.36, 0.115, 0.032), "wood", q), plank(o, (-0.03, 0.44, 0.03), (0.28, 0.085, 0.030), "wood", q)
    limb(o, [(-0.14, 0.72, 0.075), (0.20, 0.72, 0.075)], 0.018, "paper", n=6), [limb(o, [(0.20, 0.72, 0.075), (0.12, 0.72 + e * 0.06, 0.075)], 0.018, "paper", n=5) for e in (-1, 1)]


def table(o, t, q):
    plank(o, (0, 0.50, 0), (0.48, 0.035, 0.28), "wood", q, np.eye(3)), [limb(o, [(x * 0.38, 0.47, z * 0.20), (x * 0.42, 0, z * 0.23)], [0.038, 0.030], "wood2") for x in (-1, 1) for z in (-1, 1)]


def stool(o, t, q):
    ball(o, (0, 0.34, 0), (0.20, 0.05, 0.20), "accent"), [limb(o, [(np.cos(a) * 0.12, 0.32, np.sin(a) * 0.12), (np.cos(a) * 0.17, 0, np.sin(a) * 0.17)], [0.030, 0.024], "wood2") for a in (0.5, 2.6, 4.7)]


def ladder(o, t, q):
    [limb(o, [(e * 0.20, 0, 0), (e * 0.20, 1.0, 0)], 0.036, "wood2", n=6) for e in (-1, 1)], [limb(o, [(-0.21, 0.125 + i * 0.25, 0.01), (0.21, 0.125 + i * 0.25, 0.01)], 0.028, "wood", n=6) for i in range(4)]


def rock(o, t, q):
    for c, r in (((0, 0.17, 0), (0.30, 0.22, 0.24)), ((0.24, 0.10, 0.10), (0.16, 0.13, 0.14)), ((-0.22, 0.09, 0.12), (0.13, 0.10, 0.12))):
        f = q.normal(size=(3, 3)) * 1.7
        ball(o, c, r, "stone" if r[0] > 0.2 else "stone2", None, 18, lambda v: v * (1 + 0.10 * np.sin(v @ f.T).sum(-1, keepdims=True) / 1.5))
    ball(o, (-0.03, 0.335, 0.02), (0.20, 0.055, 0.16), "grass")


def bush(o, t, q):
    for _ in range(26):
        v = unit(q.normal(size=3)) * A(0.34, 0.24, 0.22) * q.uniform(0.6, 1)
        ball(o, v + A(0, 0.25, 0), q.uniform(0.09, 0.15), "leaf" if q.random() > 0.35 else "leaf2", None, 11)
    [ball(o, unit(A(q.uniform(-1, 1), q.uniform(0, 1), 1)) * A(0.40, 0.32, 0.32) + A(0, 0.24, 0), 0.032, "accent", None, 8) for _ in range(7)]


def mushroom(o, t, q):
    for x, h, r in ((0, 0.34, 0.24), (0.24, 0.18, 0.13), (-0.20, 0.13, 0.09)):
        limb(o, [(x * 0.9, 0, 0), (x, h * 0.6, 0), (x * 1.04, h, 0)], [r * 0.34, r * 0.26, r * 0.28], "paper"), ball(o, (x * 1.04, h, 0), (r, r * 0.66, r), "cloth", None, 18, lambda v: np.where(v[..., 1:2] < 0, v * A(1, 0.22, 1), v))
        [ball(o, A(x * 1.04, h, 0) + unit(A(np.sin(a) * 0.8, b, np.cos(a) * 0.8)) * A(r, r * 0.66, r), r * 0.14, "paper", None, 8) for a, b in ((0.1, 0.4), (1.2, 0.5), (-1.1, 0.55), (0.5, 1.2), (-0.5, 1.0))]


def flower(o, t, q):
    for x, h, c in ((0, 0.34, "accent"), (0.15, 0.24, "gold"), (-0.14, 0.20, "gem")):
        limb(o, [(x * 0.5, 0, 0), (x * 0.9, h * 0.6, 0), (x, h, 0)], 0.014, "leaf2"), [ball(o, (x + 0.05 * np.cos(a), h + 0.05 * np.sin(a), 0), (0.036, 0.036, 0.018), c, None, 9) for a in np.arange(6) * np.pi / 3], ball(o, (x, h, 0.02), 0.026, "glow", None, 9), limb(o, [(x * 0.7, h * 0.35, 0), (x * 0.7 + 0.08, h * 0.5, 0.03)], [0.026, 0.006], "leaf", n=6, flat=0.4)


def machine(o, t, q):
    block(o, (0, 0.36, 0), (0.38, 0.36, 0.26), "accent2", None, 0.35), block(o, (0, 0.06, 0), (0.44, 0.07, 0.31), "iron", None, 0.3), block(o, (-0.16, 0.50, 0.26), (0.13, 0.10, 0.03), "iron", None, 0.3), ball(o, (-0.16, 0.50, 0.285), (0.10, 0.075, 0.02), "lit")
    limb(o, [(0.22, 0.70, -0.05), (0.22, 0.95, -0.05), (0.34, 1.05, -0.05)], [0.055, 0.055, 0.07], "metal", n=12)
    for c, r, n, ph in (((0.17, 0.36, 0.29), 0.14, 9, 0), ((0.02, 0.20, 0.29), 0.085, 6, 0.3)):
        a0 = ph + (2 * np.pi * t / n) * (1 if n == 9 else -1)
        ball(o, c, (r, r, 0.03), "metal"), [block(o, A(*c) + A(np.cos(a), np.sin(a), 0) * r, (r * 0.22, r * 0.20, 0.026), "metal", rot("z", np.degrees(a)), 0.4) for a in a0 + np.arange(n) * 2 * np.pi / n], ball(o, A(*c) + A(0, 0, 0.03), r * 0.3, "iron")


# ------------------------------------------------ items: centred on 0, about 0.4 m tall. t = one turn of the spin.
def coin(o, t, q):
    R = rot("y", 360 * t)
    ball(o, (0, 0, 0), (0.185, 0.185, 0.040), "gold", R, 24, lambda v: unit(v) * (np.abs(unit(v)) ** 6).sum(-1, keepdims=True) ** 0 * A(1, 1, 1)), limb(o, spin_ring((0, 0, 0), 0.170) @ R.T, 0.032, "gold", n=33, seg=10)
    for z in (-1, 1):
        [limb(o, [R @ A(0, 0, 0.040 * z), R @ A(0.095 * np.cos(a), 0.095 * np.sin(a), 0.034 * z)], [0.034, 0.008], "gold2", n=5, seg=8) for a in np.arange(5) * 2 * np.pi / 5 + np.pi / 2]


def gem(o, t, q):
    a0 = 2 * np.pi * t
    P = [A(0.19 * np.cos(a), 0.07, 0.19 * np.sin(a)) for a in a0 + np.arange(7) * 2 * np.pi / 7] + [A(0.11 * np.cos(a), 0.17, 0.11 * np.sin(a)) for a in a0 + (np.arange(7) + 0.5) * 2 * np.pi / 7] + [A(0, -0.22, 0)]
    o.hull(np.array(P), "gem"), ball(o, (-0.07, 0.11, 0.17), (0.030, 0.018, 0.012), "hot", rot("z", 30), 8)


def key(o, t, q):
    limb(o, spin_ring((0, 0.13, 0), 0.085), 0.030, "gold", n=33, seg=10), limb(o, [(0, 0.05, 0), (0, -0.21, 0)], 0.027, "gold"), [block(o, (0.055, y, 0), (0.045, 0.020, 0.020), "gold", None, 0.4) for y in (-0.19, -0.12)], ball(o, (0, 0.035, 0), (0.05, 0.022, 0.05), "gold2"), ball(o, (0, 0.13, 0), 0.042, "gem")


def potion(o, t, q):
    loft(o, [(0, y, 0) for y in (-0.20, -0.18, -0.06, 0.04, 0.09, 0.14)], [(0.08, 0.08), (0.135, 0.135), (0.165, 0.165), (0.09, 0.09), (0.048, 0.048), (0.050, 0.050)], "gem", power=2, fine=5), limb(o, spin_ring((0, 0.145, 0), 0.048, "y"), 0.018, "gloss", n=33, seg=8), limb(o, [(0, 0.14, 0), (0, 0.215, 0)], [0.040, 0.046], "wood", n=5)
    block(o, (0, -0.07, 0.158), (0.075, 0.055, 0.012), "paper", None, 0.3), ball(o, (-0.085, 0.0, 0.11), (0.016, 0.040, 0.012), "hot", rot("z", -22), 8), limb(o, spin_ring((0, 0.075, 0), 0.060, "y"), 0.012, "accent", n=33, seg=8)


def heart(o, t, q, m="red"):
    a = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    x, y = 0.0118 * 16 * np.sin(a) ** 3, 0.0118 * (13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a))
    from .shapes import skin

    k = 1 + 0.08 * np.sin(2 * np.pi * t)
    skin(o, [np.stack([x * c * k, y * c * k + 0.01, 0 * x + z], 1) for z, c in ((-0.075, 0.35), (-0.065, 0.72), (-0.03, 0.96), (0.0, 1.0), (0.03, 0.96), (0.065, 0.72), (0.075, 0.35))], m), ball(o, (-0.085, 0.085, 0.068), (0.030, 0.020, 0.014), "hot", rot("z", 38), 8)


def star(o, t, q):
    a = np.arange(40) * 2 * np.pi / 40 + np.pi / 2
    r = 0.165 + 0.055 * np.cos(5 * (a - np.pi / 2))
    from .shapes import skin

    R = rot("y", 360 * t)
    skin(o, [np.stack([np.cos(a) * r * c, np.sin(a) * r * c, 0 * a + z], 1) @ R.T for z, c in ((-0.075, 0.12), (-0.05, 0.62), (-0.02, 0.95), (0.02, 0.95), (0.05, 0.62), (0.075, 0.12))], "gold")


def apple(o, t, q):
    ball(o, (0, -0.02, 0), 0.165, "red", None, 20, lambda v: v * (1 - 0.16 * np.exp(-((v[..., :1] ** 2 + v[..., 2:] ** 2) / 0.09)) * (v[..., 1:2] > 0)) * A(1, 0.94, 1)), limb(o, [(0, 0.10, 0), (0.02, 0.20, 0)], 0.014, "wood2"), limb(o, [(0.02, 0.16, 0), (0.08, 0.20, 0.02), (0.14, 0.17, 0.03)], [0.012, 0.042, 0.006], "green", flat=0.4), ball(o, (-0.07, 0.05, 0.13), (0.026, 0.036, 0.012), "hot", rot("z", -25), 8)


def scroll(o, t, q):
    block(o, (0, 0, 0), (0.13, 0.16, 0.012), "paper", None, 0.1), [limb(o, [(-0.16, y, 0.01), (0.16, y, 0.01)], 0.034, "paper", n=5) for y in (-0.16, 0.16)], [ball(o, (x, y, 0.01), 0.026, "accent", None, 9) for x in (-0.19, 0.19) for y in (-0.16, 0.16)], [limb(o, [(-0.08, y, 0.024), (0.08 - 0.05 * (i == 2), y, 0.024)], 0.009, "ink", n=5) for i, y in enumerate((0.07, 0.01, -0.05))], ball(o, (0.06, -0.085, 0.03), (0.030, 0.030, 0.012), "accent", None, 9)


def book(o, t, q):
    R = rot("y", -28) @ rot("x", 8)
    block(o, (0, 0, 0), (0.14, 0.18, 0.045), "accent2", R, 0.2), block(o, R @ A(0.014, 0, 0), (0.135, 0.165, 0.034), "paper", R, 0.1), limb(o, [R @ A(-0.14, -0.17, 0), R @ A(-0.14, 0.17, 0)], 0.046, "accent2", n=6), [block(o, R @ A(x, y, 0.045), (0.030, 0.030, 0.010), "metal", R, 0.4) for x in (-0.10, 0.115) for y in (-0.15, 0.15)], ball(o, R @ A(0.01, 0, 0.048), (0.045, 0.045, 0.014), "metal", R, 12), ball(o, R @ A(0.01, 0, 0.062), 0.022, "gem")


def sword(o, t, q, c=(0, -0.13, 0), R=np.eye(3), k=1.0):
    P = lambda *v: A(*c) + R @ (A(*v) * k)
    o.hull(np.array([P(x, y, z) for x, y, z in ((-0.036, 0.05, 0), (0.036, 0.05, 0), (0, 0.05, 0.013), (0, 0.05, -0.013), (-0.032, 0.34, 0), (0.032, 0.34, 0), (0, 0.34, 0.012), (0, 0.34, -0.012), (0, 0.42, 0))]), "blade" if "blade" in o.names else "stone"), limb(o, [P(-0.095, 0.045, 0), P(0, 0.035, 0), P(0.095, 0.045, 0)], [0.020 * k, 0.026 * k, 0.020 * k], "gold"), limb(o, [P(0, 0.03, 0), P(0, -0.08, 0)], 0.019 * k, "accent", n=5), ball(o, P(0, -0.095, 0), 0.028 * k, "gold", None, 10), ball(o, P(0, 0.04, 0.026), 0.018 * k, "gem", None, 9)


def shield(o, t, q, c=(0, 0, 0), R=np.eye(3), k=1.0):
    ball(o, c, A(0.175, 0.195, 0.050) * k, "accent2", R, 20), limb(o, spin_ring((0, 0, 0), 0.172 * k, k=1.12) @ np.asarray(R).T + A(*c), 0.024 * k, "metal", n=33, seg=9), ball(o, A(*c) + R @ A(0, 0, 0.05 * k), 0.05 * k, "metal", None, 12), [limb(o, [A(*c) + R @ A(0, 0, 0.045 * k), A(*c) + R @ A(0.12 * np.cos(a), 0.13 * np.sin(a), 0.032 * k)], [0.020 * k, 0.008 * k], "paper", n=6) for a in np.arange(4) * np.pi / 2 + np.pi / 4]


def wand(o, t, q, c=(0, 0, 0), R=np.eye(3), k=1.0):
    P = lambda *v: A(*c) + R @ (A(*v) * k)
    limb(o, [P(0, -0.20, 0), P(0.015, 0, 0), P(0, 0.12, 0)], [0.020 * k, 0.015 * k], "wood2"), limb(o, [P(0, 0.10, 0), P(0.055, 0.15, 0), P(0.045, 0.22, 0)], [0.014 * k, 0.006 * k], "wood2"), limb(o, [P(0, 0.10, 0), P(-0.055, 0.15, 0), P(-0.045, 0.22, 0)], [0.014 * k, 0.006 * k], "wood2"), ball(o, P(0, 0.18, 0), 0.042 * k, "spark")


def ring(o, t, q):
    limb(o, spin_ring((0, -0.05, 0), 0.125), 0.030, "gold", n=33, seg=10), ball(o, (0, 0.10, 0), (0.06, 0.03, 0.05), "gold2"), o.hull(np.array([(0.065 * np.cos(a), 0.135, 0.065 * np.sin(a)) for a in np.arange(6)] + [(0.035 * np.cos(a), 0.175, 0.035 * np.sin(a)) for a in np.arange(6)] + [(0, 0.09, 0)]), "red")


def crown(o, t, q):
    limb(o, spin_ring((0, -0.09, 0), 0.155, "y"), 0.034, "gold", n=33, seg=10)
    for i in range(7):
        a = 2 * np.pi * i / 7 + 0.45
        d = A(np.cos(a), 0, np.sin(a))
        limb(o, [d * 0.155 + A(0, -0.07, 0), d * 0.175 + A(0, 0.08, 0)], [0.050, 0.012], "gold", n=6, flat=0.6), ball(o, d * 0.178 + A(0, 0.10, 0), 0.024, "red" if i % 2 else "gem", None, 9)


def bomb(o, t, q):
    ball(o, (0, -0.04, 0), 0.155, "black"), limb(o, [(0, 0.09, 0), (0, 0.135, 0)], 0.045, "iron", n=4), limb(o, [(0, 0.13, 0), (0.03, 0.19, 0), (0.09, 0.20, 0)], 0.012, "paper"), ball(o, (0.10, 0.20, 0), 0.028, "fire"), ball(o, (-0.06, 0.03, 0.12), (0.028, 0.040, 0.012), "hot", rot("z", -25), 8)


def compass(o, t, q):
    ball(o, (0, 0, 0), (0.165, 0.165, 0.045), "metal"), ball(o, (0, 0, 0.022), (0.130, 0.130, 0.032), "paper"), limb(o, spin_ring((0, 0, 0.03), 0.140), 0.018, "gold2", n=33, seg=8), limb(o, [(0, 0, 0.06), (0.06, 0.085, 0.06)], [0.020, 0.004], "red", n=5), limb(o, [(0, 0, 0.06), (-0.06, -0.085, 0.06)], [0.020, 0.004], "accent2", n=5), limb(o, spin_ring((0, 0.195, 0), 0.032), 0.012, "metal", n=33, seg=7)


# ------------------------------------------------ effects: t = 0 to 1 through the life of the effect. Clay puffs, like stop motion.
def puffs(o, q, n, t, r0, r1, size, mats, up=0.0, flat=1.0):
    for i in range(n):
        a = 2.39996 * i + 0.5  # spread evenly, with a little wobble
        v = A(np.cos(a), np.sin(a) * flat, q.uniform(-0.5, 0.6)) * np.sqrt((i + 0.6) / n)
        s_ = q.uniform(0.7, 1.25) * size * np.interp(t, [0, 0.25, 0.6, 1], [0.45, 1.0, 0.82, 0.10])
        ball(o, v * (r0 + (r1 - r0) * (1 - (1 - t) ** 2.2)) * q.uniform(0.75, 1.1) + A(0, up * t, 0), s_, mats[i % len(mats)], None, 11)


def smoke(o, t, q):
    puffs(o, q, 16, t, 0.05, 0.34, 0.13, ("smoke", "smoke", "soot"), 0.22)


def explosion(o, t, q):
    if t < 0.62:
        puffs(o, q, 13, min(1, t * 1.45), 0.03, 0.30, 0.17, ("fire", "lit", "fire", "hot"))
    if t > 0.15:
        puffs(o, q, 18, (t - 0.15) / 0.85, 0.12, 0.46, 0.15, ("soot", "smoke", "soot"), 0.12)
    for a in np.arange(9) * 2 * np.pi / 9 + 0.3:
        r = 0.20 + 0.42 * t**0.6
        t < 0.8 and limb(o, [A(np.cos(a), np.sin(a), 0.1) * r, A(np.cos(a), np.sin(a), 0.1) * (r + 0.13 * (1 - t))], [0.034 * (1 - t) + 0.004, 0.004], "lit", n=5, seg=8)


def sparks(o, t, q):
    for i in range(12):
        a, v = q.uniform(0, 2 * np.pi), q.uniform(0.6, 1.1)
        p = A(np.cos(a), np.sin(a), 0) * v * 0.46 * (1 - (1 - t) ** 2) + A(0, -0.22 * t * t, 0)
        d = unit(A(np.cos(a), np.sin(a) - 0.9 * t, 0))
        limb(o, [p - d * 0.09 * (1 - t), p + d * 0.02], [0.004, 0.026 * (1 - t) + 0.004], ("lit", "hot", "fire")[i % 3], n=5, seg=8)
    t < 0.3 and ball(o, (0, 0, 0), 0.10 * (1 - t * 3), "hot")


def splash(o, t, q):
    for i in range(18):
        a = q.uniform(0.18 * np.pi, 0.82 * np.pi)
        v = q.uniform(0.7, 1.25)
        p = A(np.cos(a) * v * 0.52 * t, np.sin(a) * v * 1.25 * t - 1.25 * t * t, q.uniform(-0.1, 0.1))
        r = q.uniform(0.030, 0.062) * (1 - 0.55 * t)
        p[1] > -0.06 and ball(o, p, (r, r * 1.35, r), "water" if i % 3 else "foam", None, 10)
    limb(o, spin_ring((0, -0.02, 0), 0.10 + 0.34 * t, "y"), 0.045 * (1 - t) + 0.006, "foam" if t > 0.4 else "water", n=33, seg=9)


def impact(o, t, q):
    for i, a in enumerate(np.arange(8) * np.pi / 4 + 0.2):
        l = (0.40 if i % 2 else 0.26) * np.interp(t, [0, 0.35, 1], [0.4, 1, 1.15])
        limb(o, [A(np.cos(a), np.sin(a), 0) * (0.05 + 0.30 * t), A(np.cos(a), np.sin(a), 0) * l], [0.062 * (1 - t) + 0.004, 0.005], "hot" if i % 2 else "lit", n=6, seg=9)
    t < 0.5 and ball(o, (0, 0, 0), 0.15 * (1 - t * 1.9), "hot")


def energy(o, t, q):
    ball(o, (0.05, 0, 0), 0.115 * (1 + 0.07 * np.sin(2 * np.pi * t)), "hot"), ball(o, (0.02, 0, -0.03), 0.155, "spark")
    for k in range(3):
        a = 2 * np.pi * (t + k / 3)
        p = [A(0.04 + 0.05 * np.sin(b), 0.20 * np.cos(b), 0.20 * np.sin(b)) for b in np.linspace(a, a + 1.5, 12)]
        limb(o, p, [0.004, 0.022, 0.030], "spark", n=12, seg=8)
    for k in range(5):
        u = (t + k / 5) % 1
        ball(o, A(-0.14 - 0.34 * u, 0.085 * np.sin(k * 2.4 + 2 * np.pi * u), 0), 0.055 * (1 - u) + 0.004, "spark", None, 9)


def magic(o, t, q):
    for k in range(14):
        u = (t + k / 14) % 1
        a = k * 2.4 + 3.0 * u
        r = 0.28 * np.sin(np.pi * u) + 0.03
        p = A(np.cos(a) * r, -0.35 + 0.80 * u, np.sin(a) * r)
        m = ("spark", "lit", "hot")[k % 3]
        s_ = 0.055 * np.sin(np.pi * u) + 0.006
        [limb(o, [p - d * s_, p, p + d * s_], [0.003, s_ * 0.34, 0.003], m, n=7, seg=7) for d in (A(1, 0, 0), A(0, 1, 0))]


OBJECTS = dict(door=(door, 1.55, 2.0, -18, 5), chest=(chest, 1.1, 1.1, -24, 5), crate=(crate, 1.0, 0.95, -26, 1), barrel=(barrel, 0.8, 0.95, 0, 1), switch=(switch, 0.9, 0.9, -10, 3), lamp=(lantern_post, 1.2, 2.1, 0, 1), sign=(sign, 1.0, 1.1, -12, 1), table=(table, 1.3, 0.8, -18, 1), stool=(stool, 0.6, 0.6, 0, 1), ladder=(ladder, 0.625, 1.0, 0, 1), rock=(rock, 1.0, 0.6, 0, 1), bush=(bush, 1.1, 0.75, 0, 1), mushroom=(mushroom, 0.9, 0.7, 0, 1), flower=(flower, 0.6, 0.55, 0, 1), machine=(machine, 1.2, 1.3, -22, 8))
ITEMS = dict(coin=(coin, 8), gem=(gem, 8), star=(star, 8), heart=(heart, 6), key=(key, 1), potion=(potion, 1), apple=(apple, 1), scroll=(scroll, 1), book=(book, 1), sword=(sword, 1), shield=(shield, 1), wand=(wand, 1), ring=(ring, 1), crown=(crown, 1), bomb=(bomb, 1), compass=(compass, 1), lantern=(lantern, 1))
EFFECTS = dict(smoke=(smoke, 8, False), explosion=(explosion, 9, False), sparks=(sparks, 7, False), splash=(splash, 8, False), impact=(impact, 6, False), energy=(energy, 6, True), magic=(magic, 8, True))
GEAR = ("sword", "shield", "wand", "lantern", "skateboard", "balloon")


def gear_on(o, g, J, F, d, p):
    """Something the character holds or stands on, attached to the same joint in every pose."""
    u = J["u"]
    if "gold" not in o.names:
        paints(o, {k: v for k, v in THEMES["storybook"].items()})
    hand = lambda S: (J["hand" + S], J["reach" + S])
    if g in ("sword", "wand", "lantern", "balloon"):
        h, v = hand("R")
        f = unit(F["front"] * 0.85 + A(0, 0.55, 0) - v * 0.35)
        x = unit(np.cross(f, A(1, 0, 0.001)))
        R = np.stack([x, f, np.cross(x, f)], 1)
        if g == "sword":
            sword(o, 0, None, h + f * 0.07 * u, R, 1.35 * u)
        if g == "wand":
            wand(o, 0, None, h + f * 0.12 * u, R, 1.25 * u)
        if g == "lantern":
            lantern(o, 0, None, h - A(0, 0.20, 0) * u, 0.85 * u)
        if g == "balloon":
            w = p["wind"]
            b = h + A(0, 0.95, 0) * u - F["front"] * 0.28 * w * u
            limb(o, [h, h + A(0, 0.4, 0) * u - F["front"] * 0.06 * w * u, b], 0.006 * u, "paper", seg=6), ball(o, b + A(0, 0.15, 0) * u, A(0.15, 0.18, 0.15) * u, "gem")
    if g == "shield":
        h, v = hand("L")
        z = unit(F["side"] * 0.75 + F["front"] * 0.65)
        y = A(0, 1, 0)
        x = unit(np.cross(y, z))
        shield(o, 0, None, h + z * 0.045 * u, np.stack([x, np.cross(z, x), z], 1), 1.05 * u)
    if g == "skateboard":
        t = unit(J["toeL"] + J["toeR"])
        n = unit(np.cross(t, A(1, 0, 0)))
        c = (J["anL"] + J["anR"]) / 2
        low = min(J["anL"] @ n, J["anR"] @ n) - J["ankle"]
        c = c - n * (c @ n - low + 0.022 * u) + t * 0.03 * u
        at = lambda a, b, e=0: c + t * a * u + n * b * u + A(e * u, 0, 0)
        loft(o, [at(-0.40, 0.065), at(-0.30, 0.008), at(0, 0), at(0.30, 0.008), at(0.40, 0.065)], [(0.05 * u, 0.014 * u), (0.095 * u, 0.018 * u), (0.10 * u, 0.018 * u), (0.095 * u, 0.018 * u), (0.05 * u, 0.014 * u)], "cloth", side=(1, 0, 0), front=n, power=3)
        for a in (-0.24, 0.24):
            limb(o, [at(a, -0.045, -0.08), at(a, -0.045, 0.08)], 0.014 * u, "iron", n=4), [ball(o, at(a, -0.050, e * 0.082), A(0.022, 0.036, 0.036) * u, "paper", None, 12) for e in (-1, 1)]
