"""ABSTRACT TEST, spirit. Tall listening presences with nobody inside them, gathered around a sound you cannot hear."""
from kloudray2 import *

LOOK = {"style": "abstract", "preset": "spirit"}


def build(s):
    s.smooth = True; rg = np.random.default_rng(23); M = s.mat; A = np.array
    M("veil", (.62, .70, .74), (.40, .50, .62), rough=.85, trans=.45, scale=1.2); M("veil2", (.80, .62, .56), (.60, .40, .46), rough=.85, trans=.45, scale=1.2); M("veil3", (.34, .40, .62), rough=.85, trans=.4); M("light", (0, 0, 0), e=(24, 17, 9)); M("soft", (0, 0, 0), e=(3.2, 4.2, 4.6)); M("water", (.04, .07, .10), rough=.06, f0=.06, scale=.8, bump=.012); M("gold", (.95, .70, .30), rough=.25, metal=1); M("stone", (.30, .30, .34), rough=.8); M("petal", (.90, .78, .74), rough=.5, trans=.5)
    s.box((0, -.1, -18), (40, .1, 32), "water")
    def presence(x, z, h, m, yaw, lean, sd):   # a robe that stands by itself; the hood opens onto light
        o = s.sub(); q = np.random.default_rng(sd); n, k = 84, 46; a = np.linspace(0, 6.2832, n); T = np.linspace(0, 1, k); V = []
        for t in T: fold = (.10 * (1 - t) + .03) * np.sin(a * 9 + 2 * np.sin(t * 5 + sd)) + .05 * (1 - t) * np.sin(a * 17 + sd); r = (.58 * (1 - t) ** 1.5 + .17 + .15 * np.exp(-((t - .84) / .10) ** 2)) * (1 + fold) * (1 if t < .93 else max(.08, 1 - ((t - .93) / .07) ** 2)); cut = .30 * np.exp(-((t - .82) / .07) ** 2) * np.exp(-((np.mod(a + np.pi, 6.2832) - np.pi) / .75) ** 2); V.append(np.stack([(r - cut) * np.sin(a) + lean * t * t, np.full(n, h * t), (r - cut) * np.cos(a) + .10 * np.sin(t * 3)], 1))
        V = A(V); i = np.arange(k * n).reshape(k, n); c = lambda *g: np.stack(g, -1).reshape(-1, 3); N = np.cross(np.gradient(V, axis=1), np.gradient(V, axis=0)); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9; o.mesh(V.reshape(-1, 3), np.concatenate([c(i[:-1, :-1], i[1:, :-1], i[:-1, 1:]), c(i[1:, :-1], i[1:, 1:], i[:-1, 1:])]), m, N.reshape(-1, 3)); ball(o, (lean * .67, h * .82, .19), (.10, .17, .07), "soft", 16)
        o.tube([(lean * .8 + .42 * np.cos(t), h * .86 + .42 * np.sin(t), -.18) for t in np.linspace(0, 6.2832, 49)], .010, "gold", 6, cap=False); s.add(o.merge(), (x, 0, z), yaw=yaw, whole=True)
    k = 0
    for ring, n, h in ((3.3, 7, 3.2), (5.9, 11, 4.3), (9.3, 15, 5.9)):
        for i in range(n):
            a = np.pi * (1.06 - 1.12 * i / (n - 1)) + np.pi * 1.0; a = np.pi + np.pi * (i + .5) / n if ring > 4 else np.pi * .88 + np.pi * 1.24 * i / (n - 1); x, z = ring * np.cos(a), ring * np.sin(a) * .9; k += 1; presence(x, z, h * rg.uniform(.85, 1.15), ("veil", "veil2", "veil3")[k % 3], np.degrees(np.arctan2(-x, -z)), rg.normal(0, .12), k)
    ball(s, (0, 2.0, 0), .20, "light", 26)
    for j in range(7): r = .42 + .30 * j; R = rot("x", 90 * 0 + 9 * np.sin(j * 1.3)) @ rot("z", 9 * np.cos(j * 1.9)); s.tube([A([0, 2.0 + .05 * np.sin(j), 0]) + R @ A([r * np.cos(t), .05 * np.sin(t * (3 + j)), r * np.sin(t)]) for t in np.linspace(0, 6.2832, 91)], .011, "gold", 6, cap=False)
    for j in range(16): a = j * .3927; leaf(s, "petal", L=1.25, W=.30, lift=.25 + .5 * (j % 2), droop=-.35, base=(0, .12, 0), yaw=np.degrees(a), fold=.25, n=9)
    for i in range(60): p = A([rg.normal(0, 4.5), rg.uniform(.6, 7), rg.uniform(-9, 2.5)]); ball(s, p, rg.gamma(1.5, .016) + .010, "soft" if i % 3 else "light", 8)
    for i in range(30): a, r = rg.uniform(0, 6.3), rg.uniform(1.6, 7); s.lathe([(0, .0), (.16, .01), (.24, .07), (.22, .07), (0, .03)], (r * np.cos(a), .01, r * np.sin(a) * .6 + .6), "petal", 16); i % 2 and ball(s, (r * np.cos(a), .09, r * np.sin(a) * .6 + .6), .035, "light", 8)
    E, D = sky((.16, .24, .30), (.03, .05, .12), (0, .25, -1), glow=(.55, .48, .42), glow_amt=.8, tight=4, fall=2.2, cloud=.5, cloud_col=(.2, .26, .34))
    return dict(cam=(0, 2.0, 8.8), tgt=(0, 2.35, -2), fov=54, env=E, sun=(-.3, .8, .4), sunc=(.9, 1.05, 1.25), sunr=.12, fog=.03, fogc=(.96, .97, .98), fogg=.5, fogbox=(-16, 0, -24, 16, 12, 8), depth=5)
