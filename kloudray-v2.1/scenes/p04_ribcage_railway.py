"""PIXEL ENHANCED TEST. The evening train runs straight through the ribs of something enormous that died in the desert."""
from kloudray2 import *

LOOK = {"style": "pixel-enhanced", "preset": "moody", "levers": {"haze": 0.22, "bright": 0.9}}


def build(s):
    rg = np.random.default_rng(3); M = s.mat; A = np.array
    M("sand", (.52, .26, .20), (.62, .34, .22), rough=.95, scale=.25); M("sandf", (.34, .17, .25), rough=1); M("bone", (.78, .68, .54), (.60, .48, .40), rough=.7, scale=.6, contrast=2.2); M("boned", (.30, .20, .22), rough=.9); M("stone", (.36, .22, .24), (.28, .16, .20), rough=.9, scale=1.2); M("iron", (.05, .05, .08), rough=.5)
    M("red", (.62, .06, .05), rough=.35); M("teal", (.03, .30, .34), rough=.35); M("cream", (.80, .64, .40), rough=.5); M("brass", (.80, .45, .08), rough=.3); M("win", (0, 0, 0), e=(10, 5.4, 1.3)); M("lamp", (0, 0, 0), e=(20, 10, 2.4)); M("blue", (0, 0, 0), e=(1.2, 5, 7)); M("smoke", (.62, .42, .50), rough=1); M("plant", (.10, .28, .24), rough=.8); M("bud", (0, 0, 0), e=(6, 1.0, 3.2)); M("wood", (.26, .11, .07), rough=.8)
    H = lambda X, Z: (.9 * np.sin(X * .16 + .6 * np.sin(Z * .2)) * np.clip((-Z + 2) / 14, 0, 1) + .35 * np.sin(X * .5 + Z * .3) + .12 * np.sin(X * 2.2 + 3 * np.sin(Z * .7)) - .5 + 1.2 * np.exp(-((Z - 9) / 3.5) ** 2) * (.5 + .5 * np.sin(X * .22 + 2))).astype(np.float32)
    terrain(s, H, -34, 34, -60, 14, 300, 300, "sand")
    for x, z, w, h in ((-40, -75, 22, 9), (20, -90, 34, 12), (52, -70, 16, 15), (-8, -100, 20, 7)): s.lathe([(w, -2), (w * .72, h * .5), (w * .55, h * .55), (w * .5, h), (0, h)], (x, 0, z), "sandf", 9)
    # spine, ribs, skull
    X = np.linspace(-19, 15, 27); sp = lambda x: A([x, 11.2 - .018 * (x + 1) ** 2 + .3 * np.sin(x * .5), -5.])
    for i, x in enumerate(X):
        c = sp(x); k = 1 - .4 * abs(x + 1) / 20; s.lathe([(0, -.42 * k), (.72 * k, -.46 * k), (.52 * k, 0), (.72 * k, .46 * k), (0, .42 * k)], c, "bone", 14, axis=(1, 0, 0)); s.hull(A([c + [dx, dy, dz] for dx, dy, dz in ((-.2, .3, -.12), (.25, .3, -.12), (-.2, .3, .12), (.25, .3, .12), (-.5 * k, 1.9 * k, 0), (-.2 * k, 2.0 * k, 0))]), "bone")
        if i % 2 == 0 and 1 < i < 25:
            for e in (-1, 1):
                W = 6.4 * k; t = np.linspace(0, 1, 18); br = (i == 8 and e > 0) ; T = t[: 9] if br else t; P = np.stack([c[0] + .9 * np.sin(T * 2.4) - .8 * T, c[1] - .2 - (c[1] + .9) * T ** 1.35, c[2] + e * W * np.sin(T * np.pi * .80) ** .9], 1); s.tube(P, (.42 * (1 - .55 * T) + .05) * k, "bone", 10)
    sk = s.sub(); limbs(sk, [((0, 0, 0), (2.2, -.3, 0), 1.7, 1.5, .6), ((2.0, -.6, 0), (6.6, -1.9, 0), 1.25, .38, .7), ((1.0, .6, 0), (3.0, .4, 0), 1.2, .8, .6)], "bone", res=.13, wob=.10); s.add(sk, (16.8, 5.6, -5), R=rot("z", -12), scale=1.15)
    for e in (1,): ball(s, (18.6, 6.1, -5 + 1.72), (.72, .58, .35), "boned", 18); ball(s, (18.7, 6.1, -5 + 1.98), .17, "blue", 10)
    s.tube([(16.6, 3.2, -4.2), (19.5, 1.6, -4.1), (22.5, .6, -4.3), (24.6, .7, -4.8)], [.55, .5, .34, .12], "bone", 10)
    # viaduct and train
    for i in range(18):
        x = -34 + i * 4.0; s.box((x, .2, -5), (.42, 2.0, .9), "stone"); a = np.linspace(0, np.pi, 9); s.hull(A([(x + 2 + 2.0 * sx, 2.95, -5 + z) for sx in (-1, 1) for z in (-.95, .95)] + [(x + 2 + 2.0 * sx, 2.45, -5 + z) for sx in (-1, 1) for z in (-.95, .95)]), "stone")
        for e in (-1, 1): s.hull(A([(x + 2 + e * 1.6, 2.5, -5 + z) for z in (-.9, .9)] + [(x + 2 + e * .6, 2.5, -5 + z) for z in (-.9, .9)] + [(x + 2 + e * 1.6, 1.5, -5 + z) for z in (-.9, .9)]), "stone")
    s.box((0, 3.0, -5), (40, .07, 1.05), "cream"); [s.box((0, 3.11, -5 + z), (40, .04, .04), "iron") for z in (-.45, .45)]
    for c, m in ((-13.9, "teal"), (-10.3, "red"), (-6.7, "teal"), (-3.1, "red")):
        s.box((c, 4.15, -5), (1.62, .78, .72), m, bev=.06); s.lathe([(0, -1.66), (.66, -1.66), (.74, 0), (.66, 1.66), (0, 1.66)], (c, 4.72, -5), "iron", 14, axis=(1, 0, 0)); s.box((c, 3.72, -4.27), (1.62, .05, .02), "cream")
        for i in range(5): s.box((c - 1.2 + i * .6, 4.35, -4.27), (.20, .24, .02), "win")
        for i in (-1.1, -.7, .7, 1.1): s.lathe([(0, -.06), (.26, -.06), (.26, .06), (0, .06)], (c + i, 3.36, -4.45), "iron", 14, axis=(0, 0, 1))
    e = 1.1; s.lathe([(0, -1.9), (.62, -1.9), (.62, .9), (.70, .95), (.70, 1.5), (0, 1.55)], (e, 4.25, -5), "teal", 20, axis=(1, 0, 0)); s.box((e - 1.35, 4.45, -5), (.62, 1.02, .78), "red", bev=.05); s.box((e - 1.35, 5.52, -5), (.80, .07, .92), "iron"); s.box((e - 1.3, 4.85, -4.2), (.3, .28, .02), "win")
    s.lathe([(.16, 0), (.18, .55), (.34, .95), (.30, .95)], (e + 1.0, 4.8, -5), "iron", 14); s.lathe([(0, 0), (.24, 0), (.2, .3), (0, .36)], (e + .1, 4.83, -5), "brass", 14); ball(s, (e + 1.62, 4.3, -5), .20, "lamp", 14); s.hull(A([(e + 1.5, 3.2, -5 + z) for z in (-.7, .7)] + [(e + 2.2, 3.15, -5.)] + [(e + 1.5, 3.75, -5 + z) for z in (-.5, .5)]), "red")
    for i, r in ((-1.3, .42), (-.35, .42), (.5, .42), (1.25, .24)): s.lathe([(r - .07, -.05), (r, -.05), (r, .05), (r - .07, .05)], (e + i, 3.16 + r, -4.25), "red", 18, axis=(0, 0, 1)); ball(s, (e + i, 3.16 + r, -4.22), .09, "brass", 8)
    s.tube([(e - 1.3, 3.5, -4.17), (e + .6, 3.45, -4.17)], .035, "cream", 6); sm = s.sub(); q = np.random.default_rng(1)
    for i in range(70): t = (i / 70) ** .8; ball(sm, (e + 1.0 - 17 * t + q.normal(0, .25), 6.1 + 1.9 * t + .5 * np.sin(t * 9) + q.normal(0, .25 + .3 * t), -5 + q.normal(0, .3)), .22 + .55 * t * q.uniform(.6, 1.2), "smoke", 12)
    s.add(sm.merge(), whole=True)
    # a halt with lamps, desert plants with glowing buds
    for x in np.linspace(5.6, 11.4, 4): s.add(lamp_post(s, 2.3, "iron", "lamp"), (x, 3.05, -3.7)); s.box((x, 1.3, -3.6), (.10, 1.7, .10), "wood")
    s.box((8.5, 2.98, -3.5), (3.4, .08, .75), "wood"); s.add(house(s, .8, .45, 1.2, "cream", "red", "wood", "win", "teal", rise=.55, floors=1, cols=2, rows=3), (8.5, 3.05, -3.6))
    for i in range(34):
        x, z = rg.uniform(-16, 17), rg.uniform(.5, 8.5); g = at(H, x, z); h = rg.uniform(.6, 1.9); n = rg.integers(1, 4)
        for j in range(n): a = rg.uniform(0, 6.3); tp = (x + .35 * j * np.cos(a), g + h * (1 - .25 * j), z + .2 * np.sin(a)); s.tube([(x, g - .1, z), (x + .3 * j * np.cos(a), g + h * .4, z), tp], [.10, .13, .09], "plant", 8); ball(s, (tp[0], tp[1] + .08, z), .10, "bud", 8)
    for x, z, h in ((-12.2, 4.5, 3.4), (12.8, 5.2, 2.7), (-17, 1, 4.2)):
        g = at(H, x, z); s.tube([(x, g - .2, z), (x, g + h, z)], [.30, .24], "plant", 10); ball(s, (x, g + h, z), .25, "plant", 10)
        for e in (-1, 1): s.tube([(x, g + h * .4, z), (x + e * .8, g + h * .45, z), (x + e * .85, g + h * (.8 if e > 0 else .68), z)], [.17, .18, .14], "plant", 8); ball(s, (x + e * .85, g + h * (.84 if e > 0 else .72), z), .16, "bud", 10)
    sun = nz((-.72, .17, -.62)); E, D = sky((.60, .19, .15), (.022, .022, .11), sun, glow=(1.1, .36, .12), glow_amt=.45, tight=8, fall=5.2, cloud=.85, cloud_col=(.40, .10, .17), cover=.46, seed=4)
    E = disc(E, D, (.25, .285, -.93), .085, (.62, .52, .50), light=(-.8, .2, -.4), haze=.5)
    for i in range(700): v = nz(rg.normal(0, 1, 3)); v[1] = abs(v[1]) * .8 + .22; v = nz(v); y, x = int(np.arccos(v[1]) / np.pi * 1024), int((np.arctan2(v[0], v[2]) / 6.28319 + .5) * 2048) % 2048; E[y : y + 2, x : x + 2] += rg.uniform(.15, 1.1)
    return dict(cam=(2.2, 4.6, 24), tgt=(2.6, 6.3, -5), fov=37, env=E, sun=(-.75, .34, .55), sunc=(2.3, .92, .62), sunr=.03)
