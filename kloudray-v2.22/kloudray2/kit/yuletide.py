"""Holiday set dressing: bottle-brush trees, a living-room tree with lights, garlands, candles, gifts, tiny townsfolk."""

import numpy as np
from .scene import nz, rot
from .props import ball, leaf
from .village import brush_tree, lamp_post, swag

A = np.array


def yule_mats(s):
    """Every colour the village uses. Names starting with win are lit windows; cotton is the snow blanket."""
    for n, c in dict(cream=(0.86, 0.76, 0.56), brick=(0.50, 0.12, 0.08), sage=(0.34, 0.44, 0.28), blue=(0.18, 0.32, 0.46), mustard=(0.78, 0.48, 0.12), rose=(0.70, 0.32, 0.28), white=(0.86, 0.84, 0.78), plum=(0.32, 0.12, 0.18), stone=(0.46, 0.43, 0.40), slate=(0.16, 0.19, 0.24), rroof=(0.42, 0.10, 0.07), groof=(0.10, 0.22, 0.15), broof=(0.26, 0.15, 0.09), wood=(0.34, 0.17, 0.08), woodd=(0.16, 0.08, 0.045), red=(0.66, 0.04, 0.04), green=(0.04, 0.25, 0.10), gold=(0.86, 0.58, 0.16), iron=(0.06, 0.07, 0.07), skin=(0.86, 0.58, 0.42), navy=(0.06, 0.10, 0.24), teal=(0.05, 0.32, 0.32)).items():
        s.mat(n, c, rough=0.45)
    s.mat("pine", (0.03, 0.13, 0.06), (0.06, 0.20, 0.09), rough=0.8, scale=6)
    s.mat("pinef", (0.30, 0.42, 0.36), (0.42, 0.52, 0.46), rough=0.8, scale=6)
    s.mat("trunk", (0.25, 0.13, 0.07), rough=0.8)
    s.mat("cotton", (0.84, 0.86, 0.90), (0.90, 0.91, 0.94), rough=1, scale=3, bump=0.05, sss=0.05)
    s.mat("raw_ice", (0.52, 0.66, 0.74), (0.60, 0.74, 0.82), rough=0.05, f0=0.16, scale=1.4, bump=0.003)
    s.mat("win", (0, 0, 0), e=(9.5, 4.9, 1.35))
    s.mat("winr", (0, 0, 0), e=(8.5, 3.4, 1.0))
    s.mat("lamp", (0, 0, 0), e=(26, 14, 4.2))
    for n, e in dict(bw=(20, 12, 4.5), br=(20, 1.6, 1.0), bg=(1.6, 15, 3.2), bb=(1.8, 5, 22), by=(20, 9, 1.0), bp=(18, 3, 10)).items():
        s.mat(n, (0, 0, 0), e=e)
    s.mat("orn_r", (0.62, 0.03, 0.04), rough=0.18, coat=1)
    s.mat("orn_g", (0.80, 0.52, 0.12), rough=0.15, metal=1)
    return ["bw", "br", "bg", "bb", "by", "bp"]


def snowfield(s, H, x0, x1, z0, z1, n=300, mat="cotton"):
    from .props import terrain

    terrain(s, H, x0, x1, z0, z1, n, int(n * (z1 - z0) / (x1 - x0)) + 2, mat)


def folk(s, coat="red", hat="green", scarf="cream", h=0.42, kind=0, arms=(0, 0), look=0):
    """Painted townsperson about as tall as a door."""
    o = s.sub()
    o.lathe([(0.10, 0), (0.115, 0.02), (0.10, 0.12), (0.07, 0.24), (0.045, 0.285), (0, 0.29)], (0, 0, 0), coat, 16)
    ball(o, (0, 0.335, 0), (0.052, 0.058, 0.052), "skin", 14)
    o.lathe([(0.052, 0.27), (0.068, 0.285), (0.055, 0.305)], (0, 0, 0), scarf, 14)
    o.tube([(0.04, 0.28, 0.045), (0.055, 0.22, 0.085), (0.05, 0.17, 0.09)], 0.014, scarf, 6)
    if kind == 0:
        o.lathe([(0.058, 0.36), (0.062, 0.375), (0.045, 0.42), (0, 0.435)], (0, 0, 0), hat, 14)
        ball(o, (0, 0.445, 0), 0.018, scarf, 8)
    elif kind == 1:
        o.lathe([(0.085, 0.37), (0.085, 0.378), (0.05, 0.382), (0.05, 0.46), (0, 0.465)], (0, 0, 0), hat, 16)
    else:
        o.lathe([(0.06, 0.335), (0.072, 0.36), (0.055, 0.405), (0, 0.415)], (0, 0, -0.008), hat, 14)
    ball(o, (0, 0.335, 0.052), 0.010, "rose", 6)
    for e, a in zip((-1, 1), arms):
        o.tube([(e * 0.06, 0.255, 0), (e * (0.105 + 0.03 * a), 0.20 + 0.07 * a, 0.03), (e * (0.085 + 0.08 * a), 0.145 + 0.17 * a, 0.065)], [0.028, 0.025, 0.02], coat, 7)
        ball(o, (e * (0.085 + 0.08 * a), 0.14 + 0.175 * a, 0.068), 0.021, scarf, 8)
    o.merge()
    return o


def snowman(s, hat="iron", scarf="red"):
    o = s.sub()
    for y, r in ((0.14, 0.15), (0.34, 0.11), (0.49, 0.078)):
        ball(o, (0, y, 0), r, "cotton", 20)
    o.lathe([(0.10, 0.545), (0.10, 0.555), (0.06, 0.56), (0.06, 0.65), (0, 0.655)], (0, 0, 0), hat, 16)
    o.lathe([(0.075, 0.415), (0.095, 0.43), (0.075, 0.445)], (0, 0, 0), scarf, 16)
    o.tube([(0.05, 0.43, 0.07), (0.07, 0.35, 0.11), (0.065, 0.28, 0.115)], 0.016, scarf, 6)
    o.tube([(0, 0.49, 0.07), (0, 0.485, 0.15)], [0.014, 0.003], "mustard", 7)
    for x, y, z in ((-0.025, 0.515, 0.07), (0.025, 0.515, 0.07), (0, 0.37, 0.108), (0, 0.32, 0.112), (0, 0.19, 0.148)):
        ball(o, (x, y, z), 0.010, "iron", 7)
    for e in (-1, 1):
        o.tube([(e * 0.10, 0.36, 0), (e * 0.22, 0.42, 0.02), (e * 0.27, 0.48, 0.02)], [0.010, 0.008, 0.004], "woodd", 5)
    o.merge()
    return o


def far_tree(s, c, h, r, bulbs, n=130, seed=1, mat="pine"):
    """The big living-room tree, meant to be out of focus: boughs and plenty of lights."""
    q = np.random.default_rng(seed)
    for i in range(260):
        t = q.random() ** 0.8
        a = q.uniform(0, 6.3)
        R = r * (1 - t) + 0.1
        p = A(c) + [0, h * t, 0]
        d = A([np.cos(a), -0.35, np.sin(a)])
        s.tube([p, p + d * R * 0.6, p + d * R * q.uniform(0.9, 1.1)], [0.16 * r * 0.4, 0.14 * r * 0.4, 0.01], mat, 5, cap=False)
    for i in range(n):
        t = q.random() ** 0.9
        a = q.uniform(0, 6.3)
        R = (r * (1 - t) + 0.1) * q.uniform(0.85, 1.05)
        ball(s, A(c) + [R * np.cos(a), h * t - 0.3 * R, R * np.sin(a)], 0.028 * r, bulbs[i % len(bulbs)], 8)
        if i % 3 == 0:
            ball(s, A(c) + [R * np.cos(a + 0.4), h * t - 0.34 * R, R * np.sin(a + 0.4)], 0.075 * r, "orn_r" if i % 2 else "orn_g", 14)


def garland(s, pts, r, mat="pine", bulbs=(), n=900, seed=0, berries="orn_r"):
    """Pine garland along a path, with lights and berries."""
    q = np.random.default_rng(seed)
    P = A(pts, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    f = lambda t: A([np.interp(t * d[-1], d, P[:, k]) for k in range(3)])
    for i in range(n):
        t = q.random()
        p, u = f(t), f(min(1, t + 0.01)) - f(max(0, t - 0.01))
        v = nz(q.normal(0, 1, 3) + nz(u) * 0.6)
        s.tube([p, p + v * r * 0.6, p + v * r * q.uniform(0.9, 1.3)], [0.035 * r + 0.004, 0.03 * r + 0.003, 0.001], mat, 4, cap=False)
    for i in range(int(d[-1] / (0.55 * r))):
        p = f((i + 0.5) / int(d[-1] / (0.55 * r))) + nz(q.normal(0, 1, 3)) * r * 0.85
        ball(s, p, r * 0.11, bulbs[i % len(bulbs)], 8) if bulbs and i % 2 == 0 else ball(s, p, r * 0.15, berries, 12)
