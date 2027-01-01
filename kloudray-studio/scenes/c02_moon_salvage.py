"""COMIC NOIR TEST. Night shift on the salvage barge: the moon fell in the harbour and somebody has to winch it back up."""
from kloudray2 import *

LOOK = {"style": "comic", "preset": "noir", "levers": {"spot": "gold"}}


def build(s):
    rg = np.random.default_rng(12); M = s.mat; A = np.array
    M("sea", (.05, .07, .10), rough=.25, f0=.06); M("hull", (.20, .20, .22), rough=.6); M("hull2", (.42, .42, .44), rough=.6); M("deck", (.34, .32, .30), (.26, .24, .23), rough=.8, scale=1); M("steel", (.50, .50, .52), rough=.5); M("dark", (.04, .04, .05), rough=.7); M("rope", (.62, .60, .56), rough=.9); M("tire", (.05, .05, .055), rough=.9); M("cab", (.58, .57, .55), rough=.6)
    M("moon", (0, 0, 0), e=(5.4, 3.7, .75)); M("crat", (0, 0, 0), e=(2.3, 1.35, .16)); M("win", (0, 0, 0), e=(3.4, 2.2, .35)); M("bld", (.045, .045, .06), rough=1); M("bld2", (.10, .10, .125), rough=1); M("drop", (0, 0, 0), e=(3.2, 2.2, .5)); M("star", (0, 0, 0), e=(2.2, 2.2, 2.2)); M("cloud", (.14, .14, .17), rough=1); M("lampw", (0, 0, 0), e=(9, 9, 9))
    def H(X, Z):
        d = np.hypot(X - 3.2, Z + 1.0); r = .42 * np.sin(d * 2.3 - .5) * np.exp(-np.maximum(0, d - 2.8) * .22) * (d > 1.5)
        n = fbA((X * .33 + .15 * Z).astype(np.float32), X * 0, (Z * .8).astype(np.float32), 4); return (r * .55 + (np.abs(n - .5) * -2 + .5) * .62).astype(np.float32)
    terrain(s, H, -34, 34, -62, 13, 420, 420, "sea")
    # the moon: a crescent cut from a ball
    c, Rm = A([3.2, 3.55, -1.0]), rot("z", 28) @ rot("y", 14)
    s.sdf(lambda X, Y, Z: np.maximum(np.sqrt(X * X + Y * Y + (Z * 1.5) ** 2) - 3.35, -(np.sqrt((X - 1.45) ** 2 + Y * Y + (Z * .55) ** 2) - 2.85)), (-3.6, -3.6, -2.6), (3.6, 3.6, 2.6), .07, "moon", R=Rm, c=c)
    for x, y, r in ((-2.35, .55, .36), (-2.05, -.75, .27), (-2.6, -.25, .15), (-1.65, 1.65, .23), (-1.35, -1.95, .20), (-2.0, 1.15, .12)):
        z = np.sqrt(max(0, 3.35 ** 2 - x * x - y * y)) / 1.5; s.lathe([(0, .02), (r, .02), (r, -.2)], c + Rm @ A([x, y, z]), "crat", 22, axis=Rm @ nz((x, y, z * 2.2)))
    hook = c + A([-.35, 4.35, 0])
    for a, b in ((-2.9, 1.55), (-1.25, 3.0)):   # sling chains round the crescent
        p = c + Rm @ A([a, b, 0.]); n = 15
        for i in range(n):
            t = (i + .5) / n; q = p * (1 - t) + hook * t; d = nz(hook - p); u = nz(np.cross(d, [0, 0, 1]) if i % 2 else A([0, 0, 1.])); g = np.linspace(0, 2 * np.pi, 11); s.tube([q + d * .16 * np.cos(z) + u * .085 * np.sin(z) for z in g], .032, "steel", 6, cap=False)
    s.tube([hook + [0, .55, 0], hook + [0, .1, 0], hook + [.25, -.12, 0], hook + [.12, -.38, 0], hook + [-.18, -.30, 0]], [.10, .11, .12, .10, .05], "steel", 10); s.box(hook + [0, .75, 0], (.24, .30, .18), "hull2", bev=.05)
    for i in range(46): a = rg.uniform(-2.7, .6); x = c[0] + a; y = rg.uniform(.3, 2.4); s.tube([(x, y, c[2] + .4), (x, y + rg.uniform(.08, .26), c[2] + .4)], [.04, .008], "drop", 6)
    # barge with a lattice crane
    B = s.sub(); hp = [(-4.8, 0), (4.0, 0), (5.2, 1.25), (-5.0, 1.25)]; B.hull(A([(x, y, z) for x, y in hp for z in (-1.9, 1.9)]), "hull"); B.box((0, 1.30, 0), (5.05, .08, 1.95), "deck"); B.box((0, 1.05, 1.94), (4.9, .08, .06), "hull2")
    for x in np.arange(-4.4, 4.8, 1.15): B.lathe([(.2, -.09), (.38, -.12), (.42, 0), (.38, .12), (.2, .09)], (x, .62, 2.03), "tire", 20, axis=(0, 0, 1))
    B.box((-3.3, 2.35, -.2), (1.15, 1.0, 1.1), "cab", bev=.05); B.box((-3.3, 3.42, -.2), (1.35, .09, 1.3), "dark"); B.box((-3.3, 2.6, .92), (.75, .36, .03), "win"); B.box((-2.13, 2.6, -.2), (.03, .36, .7), "win"); B.cyl((-3.8, 3.4, -.6), (-3.8, 5.0, -.6), .20, "dark", 14); B.cyl((-3.8, 4.5, -.6), (-3.8, 4.75, -.6), .225, "cab", 14)
    for x in (-3.3,): B.box((x, 2.6, .96), (.04, .36, .03), "cab"); 
    B.lathe([(0, 0), (.95, 0), (.95, .45), (.7, .6), (0, .6)], (.2, 1.38, 0), "hull2", 28); B.box((-.35, 2.55, 0), (.95, .6, .7), "hull", bev=.06); B.box((.45, 2.62, .5), (.22, .42, .22), "win")
    f, tp = A([.5, 2.4, 0]), A([5.75, 10.4, 0]); d = nz(tp - f); u = nz(np.cross(d, [0, 0, 1])); L = np.linalg.norm(tp - f); K = 15; P = [[f + d * L * i / K + (u * g + A([0, 0, 1]) * h) * (.42 * (1 - .65 * i / K)) for i in range(K + 1)] for g, h in ((1, 1), (1, -1), (-1, -1), (-1, 1))]
    for q in range(4):
        B.tube([P[q][0], P[q][-1]], .055, "steel", 6)
        for i in range(K): B.cyl(P[q][i], P[(q + 1) % 4][i + 1], .028, "steel", 5); B.cyl(P[q][i], P[(q + 1) % 4][i], .028, "steel", 5)
    B.lathe([(0, -.12), (.34, -.12), (.26, 0), (.34, .12), (0, .12)], tp, "hull2", 20, axis=(0, 0, 1)); m = A([-1.2, 6.2, 0]); B.tube([(-1.0, 2.6, .4), m], .06, "steel", 6); B.tube([(-1.0, 2.6, -.4), m], .06, "steel", 6); B.cyl(m, tp, .025, "rope", 5); B.cyl(m, (-2.0, 2.2, 0), .025, "rope", 5)
    B.lathe([(.55, -.4), (.55, -.33), (.32, -.3), (.32, .3), (.55, .33), (.55, .4)], (1.95, 1.95, .2), "steel", 22, axis=(0, 0, 1)); B.lathe([(.37, -.29), (.40, 0), (.37, .29)], (1.95, 1.95, .2), "rope", 22, axis=(0, 0, 1)); B.box((3.4, 1.7, -.9), (.4, .35, .4), "deck", rot("y", 15)); B.box((3.0, 1.62, .9), (.3, .26, .3), "hull2", rot("y", -20))
    for x in (-4.7, 4.6): B.cyl((x, 1.35, 1.6), (x, 1.75, 1.6), .13, "dark", 10); B.cyl((x - .2, 1.68, 1.6), (x + .2, 1.68, 1.6), .05, "dark", 8)
    B.cyl((-4.6, 1.3, -1.3), (-4.6, 4.4, -1.3), .05, "dark", 6); ball(B, (-4.6, 4.5, -1.3), .14, "lampw", 12)
    b0 = A([-5.6, -.42, -1.2]); s.add(B, b0, R=rot("z", -3.5)); top = b0 + rot("z", -3.5) @ tp; s.cyl(top + [.28, 0, 0], hook + [0, 1.0, 0], .03, "rope", 6); s.cyl(top + [.10, 0, 0], hook + [-.12, 1.0, 0], .03, "rope", 6)
    # rowing boat in front with a lantern and coiled rope
    b = s.sub(); n = 15; T = np.linspace(-1, 1, n); w = .62 * (1 - T ** 4) ** .8 + .02; V = np.concatenate([np.c_[T * 1.9, .52 + .22 * T ** 2, w], np.c_[T * 1.6, T * 0 + .02, w * .55], np.c_[T * 1.6, T * 0 + .02, -w * .55], np.c_[T * 1.9, .52 + .22 * T ** 2, -w]])
    b.mesh(V, [q for r in range(3) for i in range(n - 1) for q in ([r * n + i, r * n + i + 1, (r + 1) * n + i], [r * n + i + 1, (r + 1) * n + i + 1, (r + 1) * n + i])], "hull2")
    for e in (0, 3): b.tube(V[e * n : (e + 1) * n] + [0, .02, 0], .045, "cab", 6)
    for x in (-.8, .5): b.box((x, .36, 0), (.14, .03, .52), "deck")
    b.cyl((1.4, .6, 0), (1.4, 1.55, 0), .03, "dark", 6); b.box((1.4, 1.62, 0), (.13, .17, .13), "win"); b.box((1.4, 1.82, 0), (.17, .04, .17), "dark"); b.tube([(-.3, .55, .5), (-1.2, .1, 2.1)], .035, "deck", 6); b.box((-1.28, .06, 2.22), (.10, .03, .28), "deck", rot("y", 28)); s.add(b, (-1.6, .05, 5.6), R=rot("y", 16) @ rot("z", 4))
    # crooked harbour town and a cold lighthouse
    x = -34.
    while x < 36:
        w, h = rg.uniform(1.4, 3), rg.uniform(3.5, 10.5) * (1 - .35 * np.exp(-((x - 5) / 8) ** 2)); z = -46 - rg.uniform(0, 6); m = "bld" if rg.random() < .5 else "bld2"; l = rg.uniform(-.3, .3); s.hull(A([(x + e * w * .5 + l * (y > 0), y, z + g) for e in (-1, 1) for y in (-1, h) for g in (-1.5, 1.5)]), m); s.hull(A([(x + e * w * .58 + l, h, z + g) for e in (-1, 1) for g in (-1.6, 1.6)] + [(x + l * 1.6, h + rg.uniform(1, 2.6), z)]), "bld")
        for i in range(int(h / 1.5)):
            for e in (-.24, .24):
                if rg.random() < .34: s.box((x + e * w + l * i / 6, 1.2 + i * 1.4, z + 1.55), (.17, .28, .03), "win")
        if rg.random() < .5: s.box((x + w * .2, h + 1.2, z), (.16, .9, .16), "bld")
        x += w * rg.uniform(.85, 1.15)
    s.lathe([(1.5, 0), (1.0, 12), (1.4, 12.2), (1.4, 12.6), (.8, 12.7), (.8, 14.2), (1.1, 14.3), (0, 15.6)], (-25, -1, -40), "bld2", 20)
    for i in range(80): a, e = rg.uniform(-.8, .8), rg.uniform(.16, .75); p = 110 * A([np.sin(a), np.sin(e), -np.cos(a)]); ball(s, p, rg.uniform(.10, .30), "star", 5)
    q = np.random.default_rng(5)
    for cx, cy, w in ((-28, 33, 17), (31, 25, 15), (15, 44, 10)):
        for i in range(24): ball(s, (cx + q.uniform(-1, 1) * w, cy + q.uniform(-.6, 1) * 1.7, -95), (q.uniform(3, 6), q.uniform(1.2, 2.4), 2), "cloud", 14)
    D = directions(256); E = (A([.020, .022, .030]) + A([.16, .17, .20]) * np.exp(-np.abs(D[..., 1:2]) * 6.5)).astype(np.float32)
    return dict(cam=(-1.2, 2.5, 15.5), tgt=(-.9, 4.35, 0), fov=42, env=E, sun=(-.45, .6, .5), sunc=(.55, .58, .66), sunr=.03, aosz=1.0)
