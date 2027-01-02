"""ABSTRACT TEST, surreal. A corridor of doorframes turns through open space. Something like a sea is coming in."""
from kloudray2 import *

LOOK = {"style": "abstract", "preset": "surreal", "levers": {"recolor": 0.28, "bright": 1.5, "dissolve": 0.75, "waves": 0.5, "states": 4, "color": 1.3}}


def build(s):
    s.smooth = True; rg = np.random.default_rng(6); M = s.mat; A = np.array
    M("frame", (.80, .30, .12), (.55, .12, .10), rough=.45, scale=.8); M("frame2", (.10, .34, .48), (.05, .18, .36), rough=.4, scale=.8); M("stone", (.62, .56, .52), rough=.8); M("sea", (.03, .20, .30), (.10, .42, .46), rough=.12, scale=.5); M("pearl", (.90, .82, .76), rough=.16, coat=.8); M("red", (.80, .06, .07), rough=.3); M("moon", (0, 0, 0), e=(7.5, 5.8, 3.6)); M("gold", (.95, .62, .16), rough=.25, metal=1); M("glass", (.80, .92, .98), ior=1.45, coat=.4); M("cloth", (.74, .12, .18), rough=.8, trans=.3)
    for i in range(15):
        t = i / 14; R = rot("z", -150 * t ** 1.25) @ rot("y", 26 * np.sin(t * 5)) @ rot("x", 10 * np.sin(t * 7)); c = A([1.9 * np.sin(t * 4.2), 2.7 + 1.5 * np.sin(t * 3.1), -1.7 * i * (1 + .08 * i)]); w, h, b = 1.35 * (1 + .10 * i), 2.35 * (1 + .09 * i), .15 + .018 * i; m = "frame" if i % 2 == 0 else "frame2"
        for e in (-1, 1): s.box(c + R @ A([e * w, 0, 0]), (b, h, b * 1.2), m, R, bev=.03); s.box(c + R @ A([0, e * h, 0]), (w + b, b, b * 1.2), m, R, bev=.03)
        if i in (2, 5): s.box(c + R @ A([w * .42, 0, .75]), (.05, h * .96, w * .62), "red", R @ rot("y", -50), bev=.02); ball(s, c + R @ A([w * .1, 0, 1.3]), .09, "gold", 12)
    ball(s, (-1.7, 3.4, -52), 7.0, "moon", 48); [ball(s, (1.9 * np.sin(i * .3) - .6, 1.2 + .4 * (i % 3), -2.9 * i - 1.5), .22 + .03 * i, "moon", 16) for i in range(9)]
    W = lambda X, Z: (-.35 + .9 * np.sin(X * .32 + .8 * np.sin(Z * .25)) * np.clip((-Z + 3) / 22, .12, 1) + .5 * np.sin(Z * .5 + X * .2) * .5 + .7 * (fbA((X * .35).astype(np.float32), X * 0, (Z * .5).astype(np.float32), 5) - .5)).astype(np.float32); terrain(s, W, -28, 28, -46, 7, 420, 420, "sea")
    for i in range(13): a = .34 * i; s.box((-3.3 + .9 * np.cos(a) - .1 * i, .18 * i - .1, 1.2 - .46 * i + .6 * np.sin(a)), (.62, .08, .24), "stone", rot("y", 14 * i), bev=.02)
    for i in range(150): t = rg.random(); a = rg.uniform(0, 6.3); r = .5 + 4.2 * t; p = A([1.2 + r * np.cos(a + 5 * t), 1.0 + 6.5 * t + .6 * rg.normal(), -3 - 9 * t + r * .5 * np.sin(a)]); ball(s, p, rg.gamma(1.6, .085) + .03, ("pearl", "pearl", "gold", "red")[i % 4], 14)
    for p, r in (((-1.5, 3.9, 1.4), .62), ((2.5, 1.5, 1.9), .42), ((.6, 5.1, -1.5), .5)): ball(s, p, r, "glass", 34)
    n, m = 90, 16; u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(-1, 1, m), indexing="ij"); V = np.stack([-4.6 + 9 * u + .5 * np.sin(v * 2 + u * 9), 1.9 + 2.6 * np.sin(u * 4.2) + .55 * v * np.cos(u * 11) + .3 * np.sin(u * 17), 1.1 - 5 * u + .6 * v * np.sin(u * 11)], -1); i = np.arange(n * m).reshape(n, m); q = lambda *g: np.stack(g, -1).reshape(-1, 3); N = np.cross(np.gradient(V, axis=1), np.gradient(V, axis=0)); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9; s.mesh(V.reshape(-1, 3), np.concatenate([q(i[:-1, :-1], i[1:, :-1], i[:-1, 1:]), q(i[1:, :-1], i[1:, 1:], i[:-1, 1:])]), "cloth", N.reshape(-1, 3))
    E, D = sky((.95, .46, .34), (.05, .07, .26), (.1, .2, -1), glow=(1.2, .7, .4), glow_amt=.5, tight=6, fall=2.6, cloud=.9, cloud_col=(.7, .30, .42), cover=.42)
    return dict(cam=(-.3, 2.3, 8.6), tgt=(.25, 2.9, -3), fov=50, env=E, sun=(-.5, .55, .5), sunc=(3.0, 2.2, 1.7), sunr=.04, depth=6)
