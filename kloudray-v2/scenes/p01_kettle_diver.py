"""PIXEL 8-BIT TEST. A walking kettle-shaped diving machine waters a garden of glass bell-flowers on the sea floor."""
from kloudray2 import *

LOOK = {"style": "pixel", "preset": "8bit"}


def build(s):
    rg = np.random.default_rng(4)
    M = s.mat
    M("sand", (.44, .17, .30), (.34, .10, .28), rough=.9, scale=.8); M("cut", (.12, .04, .17), (.17, .05, .20), rough=.9, scale=1.2); M("stone", (.34, .22, .50), rough=.8)
    M("red", (.80, .035, .012), rough=.25); M("cream", (.85, .62, .28), rough=.35); M("brass", (.90, .33, .02), rough=.3, metal=.0); M("dark", (.05, .05, .13), rough=.5); M("leg", (.62, .20, .04), rough=.5)
    M("stem", (.05, .50, .30), rough=.6); M("leaf", (.10, .70, .36), rough=.6); M("kelp", (.01, .22, .17), rough=.8); M("kelp2", (.01, .10, .17), rough=.8); M("far", (.01, .05, .16), rough=1); M("far2", (.01, .08, .22), rough=1)
    M("china", (.42, .55, .60), rough=.3); M("chinab", (.06, .22, .70), rough=.3); M("spoon", (.75, .85, .92), rough=.25)
    M("bellP", (.95, .20, .55), rough=.2, trans=.4); M("bellC", (.10, .75, .85), rough=.2, trans=.4); M("coral", (.95, .30, .22), rough=.7); M("coralb", (.95, .62, .12), rough=.7)
    M("coreP", (0, 0, 0), e=(9, 2.2, 5)); M("coreC", (0, 0, 0), e=(2, 8, 9)); M("win", (0, 0, 0), e=(9, 6, 1.6)); M("drop", (0, 0, 0), e=(2.4, 7, 9)); M("bub", (0, 0, 0), e=(.55, 1.3, 1.9))
    H = lambda X, Z: (.55 * np.sin(X * .55 + 1) + .30 * np.sin(X * 1.3) - .9 * np.exp(-((X - 6.1) / 1.1) ** 2) + .10 * Z * -1 + .12 * np.sin(Z * 2 + X)).astype(np.float32)
    terrain(s, H, -11, 11, -4, 1.6, 240, 60, "sand")
    x = np.linspace(-11, 11, 160); top = np.array([at(H, q, 1.6) for q in x])
    for lo, hi, m in ((0, .34, "sand"), (.34, 9, "cut")):   # front of the level, cut like a cake
        V = np.concatenate([np.stack([x, top - lo, x * 0 + 1.6], 1), np.stack([x, top - hi, x * 0 + 1.6], 1)]); n = len(x)
        s.mesh(V, [[i, i + n, i + 1] for i in range(n - 1)] + [[i + 1, i + n, i + n + 1] for i in range(n - 1)], m)
    for i in range(26):
        q = rg.uniform(-9, 9); ball(s, (q, at(H, q, 1.6) - rg.uniform(.8, 2.6), 1.62), (rg.uniform(.12, .4), rg.uniform(.08, .2), .1), "stone", 12)
    # far layers
    for z, m, a, b, f in ((-14, "far", 3.2, 1.5, .45), (-9, "far2", 1.2, .9, .8)):
        terrain(s, lambda X, Z, a=a, b=b, f=f: (a + b * np.sin(X * f + a) + .5 * b * np.sin(X * f * 2.7)).astype(np.float32), -14, 14, z - .5, z + .5, 120, 3, m)
        xx = np.linspace(-14, 14, 120); yy = a + b * np.sin(xx * f + a) + .5 * b * np.sin(xx * f * 2.7)
        V = np.concatenate([np.stack([xx, yy, xx * 0 + z + .5], 1), np.stack([xx, yy * 0 - 5, xx * 0 + z + .5], 1)]); s.mesh(V, [[i, i + 120, i + 1] for i in range(119)] + [[i + 1, i + 120, i + 121] for i in range(119)], m)
    for q, z, m, h in ((-7.4, -6, "kelp2", 7), (-6.6, -5.5, "kelp2", 5.4), (3.0, -6, "kelp2", 5), (7.6, -5, "kelp", 7.6), (6.9, -5.4, "kelp2", 5.6), (-8.0, -3.2, "kelp", 5)):   # ribbon kelp
        t = np.linspace(0, 1, 16); p = np.stack([q + .35 * np.sin(t * 9 + q), -1 + t * h, t * 0 + z], 1); s.tube(p, .07, m, 6)
        for k in range(1, 15):
            d = 1 if k % 2 else -1; c = p[k]; s.mesh([c, c + [d * .42, .16, 0], c + [d * .92, .62, 0], c + [d * .30, .40, 0]], [[0, 1, 2], [0, 2, 3]], m)
    # half-buried giant teacup, a ruin from bigger days
    cup = s.sub(); cup.lathe([(.5, 0), (.7, .1), (1.5, 1.1), (1.75, 2.3), (1.62, 2.3), (1.4, 1.2), (.3, .3)], (0, 0, 0), "china", 40); cup.lathe([(1.70, 1.62), (1.78, 1.95), (1.72, 1.96)], (0, 0, 0), "chinab", 40)
    a = np.linspace(-1.3, 1.3, 14); cup.tube(np.stack([1.55 + .85 * np.cos(a), 1.35 + .75 * np.sin(a), a * 0], 1), .16, "china", 10); s.add(cup, (4.2, at(H, 4.2, -2.6) - .5, -2.7), R=rot("z", 24))
    # the kettle
    k = s.sub(); k.lathe([(0, -1.0), (.9, -.95), (1.32, -.55), (1.42, 0), (1.22, .6), (.8, .95), (0, 1.0)], (0, 0, 0), "red", 40); k.lathe([(1.40, -.16), (1.47, -.06), (1.47, .06), (1.40, .14)], (0, 0, 0), "cream", 40)
    k.lathe([(.86, .9), (.90, 1.0), (.55, 1.22), (0, 1.3)], (0, 0, 0), "cream", 32); ball(k, (0, 1.42, 0), .20, "brass", 14)
    k.tube([(1.15, -.35, 0), (1.75, -.2, 0), (2.05, .35, 0), (2.25, .95, 0), (2.62, 1.12, 0)], [.36, .28, .20, .16, .19], "red", 16); k.lathe([(.19, 0), (.26, .1), (.2, .12)], (2.58, 1.1, 0), "brass", 16, axis=(1, .35, 0))
    a = np.linspace(-.12, 3.3, 24); k.tube(np.stack([0 + 1.18 * np.cos(a), .72 + 1.55 * np.sin(a), a * 0], 1), .13, "cream", 10)
    k.lathe([(.60, 0), (.62, .12), (.46, .16), (.44, .06)], (.05, .02, 1.33), "brass", 28, axis=(0, 0, 1)); ball(k, (.05, .02, 1.36), (.45, .45, .12), "win", 24); k.box((.05, .02, 1.50), (.03, .46, .03), "brass"); k.box((.05, .02, 1.50), (.46, .03, .03), "brass")
    for q in range(7): ball(k, (1.44 * np.sin(q * .42 - 1.26), .0, 1.44 * np.cos(q * .42 - 1.26)), .05, "dark", 8)
    for g, zz in ((-1.05, .8), (-.35, .95), (.45, .95), (1.05, .8)):
        kx = g * 1.75; k.tube([(g * .8, -.75, zz * .7), (kx, -.75, zz), (kx + .1, -1.95, zz)], [.15, .13, .11], "leg", 8); ball(k, (kx, -.75, zz), .17, "brass", 12); k.lathe([(0, -.05), (.30, -.05), (.12, .16)], (kx + .1, -2.0, zz), "brass", 16)
    P = np.array([-3.0, 2.15, -.2]); s.add(k, P, R=rot("z", 5))
    sp = P + [2.62, 1.45, 0]
    for i in range(9): ball(s, sp + [.12 + i * .13 + .05 * (i % 2), -.05 * i - .035 * i * i, .1], .075, "drop", 8)
    # bell-flower garden
    for q, h, c, z in ((-.1, 1.5, "P", .6), (1.0, 2.5, "C", .2), (1.9, 1.7, "P", .7), (2.9, 1.25, "C", .8), (-6.2, 1.6, "C", .4), (-7.2, 2.4, "P", 0), (7.6, 1.8, "P", .6), (5.0, .95, "C", 1.0)):
        g = at(H, q, z); d = 1 if rg.random() < .5 else -1; s.tube([(q, g - .1, z), (q + .05 * d, g + h * .6, z), (q + .22 * d, g + h, z), (q + .55 * d, g + h * .98, z)], [.07, .06, .05, .04], "stem", 8)
        b = (q + .58 * d, g + h * .98, z); s.lathe([(.06, .02), (.26, -.10), (.36, -.38), (.50, -.62), (.44, -.60)], b, "bell" + c, 24); ball(s, (b[0], b[1] - .42, z + .12), .17, "core" + c, 14)
        for e in (-1, 1): ball(s, (q + e * .28, g + .22, z + .1), (.32, .09, .12), "leaf", 12)
    for q, z in ((-4.9, 1.2), (3.7, 1.2), (8.6, .9), (-8.6, 1.1)):   # stubby coral
        g = at(H, q, z)
        for i in range(5): t = (i - 2) * .30; s.tube([(q, g - .1, z), (q + t * .6, g + .4, z), (q + t * 1.3, g + .75 + .2 * (i % 2), z)], [.13, .11, .10], "coral" if i % 2 else "coralb", 8)
    for i in range(9):   # a school of spoonfish
        q = np.array([1.6 + (i % 3) * 1.25 + .3 * (i // 3), 5.8 + .62 * (i // 3) + .16 * (i % 2), -1.5]); ball(s, q, (.27, .19, .08), "spoon", 14); s.tube([q + [.2, 0, 0], q + [.75, .05, 0]], [.06, .045], "spoon", 8); ball(s, q + [-.12, .05, .08], .035, "dark", 6)
    for i in range(16): ball(s, (P[0] + .1 + .25 * np.sin(i * 1.9), P[1] + 2.4 + i * .28, .1), .05 + .06 * (i % 3 == 0), "bub", 8)
    D = directions(); e = np.clip((D[..., 1:2] + .30) / .52, 0, 1)   # deep water below, lit water above
    E = (np.array([.008, .02, .12]) * (1 - e) ** 2 + np.array([.01, .10, .42]) * 2 * e * (1 - e) + np.array([.02, .34, .80]) * e ** 2).astype(np.float32)
    return dict(cam=(0, 4.9, 24), tgt=(0, 3.55, 0), fov=30, ortho=9.6, env=E, sun=(-.35, .85, .55), sunc=(2.6, 2.7, 2.4), sunr=.03)
