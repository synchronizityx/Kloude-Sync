"""PIXEL 16-BIT TEST. A town of gourd houses that hangs from giant leaf-shaped kites, moored to a cliff above the clouds."""
from kloudray2 import *

LOOK = {"style": "pixel", "preset": "16bit"}


def build(s):
    rg = np.random.default_rng(11); M = s.mat
    M("rockA", (.24, .08, .13), (.30, .11, .14), rough=.9, scale=.5, strat=2, contrast=2); M("rockB", (.44, .17, .12), (.50, .22, .13), rough=.9, scale=.5); M("rockC", (.14, .05, .13), (.18, .07, .15), rough=.9, scale=.5); M("rockD", (.58, .30, .18), (.52, .25, .16), rough=.9, scale=.5); M("grass", (.20, .30, .06), (.34, .38, .08), rough=.9, scale=.7); M("grass2", (.42, .44, .10), rough=.9)
    M("cloud", (.42, .26, .46), (.56, .36, .52), rough=1, scale=.05); M("wood", (.32, .13, .06), (.42, .19, .08), rough=.8, scale=1); M("rope", (.70, .48, .24), rough=.9); M("dark", (.06, .03, .07), rough=.8)
    M("gourdA", (.86, .36, .06), (.74, .24, .04), rough=.5, scale=.8); M("gourdB", (.52, .58, .16), (.40, .46, .10), rough=.5, scale=.8); M("gourdC", (.86, .66, .36), (.76, .52, .26), rough=.5, scale=.8); M("roof", (.10, .26, .34), rough=.7); M("roof2", (.36, .06, .16), rough=.7)
    for n, c in dict(kR=(.80, .07, .05), kO=(.95, .42, .05), kC=(.92, .78, .50), kT=(.04, .42, .42), kN=(.08, .10, .30), kM=(.62, .08, .30)).items(): M(n, c, rough=.7, trans=.35)
    M("win", (0, 0, 0), e=(9, 5.0, 1.2)); M("lamp", (0, 0, 0), e=(12, 6, 1.4)); M("far", (.20, .10, .26), rough=1); M("far2", (.34, .18, .36), rough=1); M("cloth1", (.85, .82, .72), rough=.9, trans=.3); M("cloth2", (.10, .45, .55), rough=.9, trans=.3)

    def kite(o, a, b, L, W, belly=.7):   # leaf-shaped sail with ribs and scalloped stripes, nose toward +z
        n, m = 34, 25; T, U = np.meshgrid(np.linspace(0, 1, n), np.linspace(-1, 1, m), indexing="ij")
        w = W * np.sin(np.pi * T ** .72) ** .8 * (1 + .05 * np.cos(T * 40)); V = np.stack([U * w, belly * (1 - U ** 2) * np.sin(np.pi * T) * W * .55 - .12 * W * U ** 2, (.5 - T) * L], -1)
        i = np.arange(n * m).reshape(n, m); q = lambda *k: np.stack(k, -1).reshape(-1, 3); F = np.concatenate([q(i[:-1, :-1], i[1:, :-1], i[:-1, 1:]), q(i[1:, :-1], i[1:, 1:], i[:-1, 1:])])
        c = V.reshape(-1, 3)[F].mean(1); u = np.abs(c[:, 0]) / W; z = .5 - c[:, 2] / L; k = np.floor((z + .22 * u) * 7).astype(int) % 3
        for j, mt in enumerate((a, b, "kC")): o.mesh(V.reshape(-1, 3), F[k == j], mt)
        o.tube(V[:, m // 2] - [0, .06, 0], .07, "dark", 6)
        for g in (6, 12, 19, 26): o.tube(V[g] - [0, .05, 0], .045, "dark", 5)
        for e in (-1, 0, 1):   # tail ribbons
            t = np.linspace(0, 1, 14); o.tube(np.stack([e * .5 + e * t * .8, -.25 * t * L * .5 + .18 * np.sin(t * 11 + e), -L / 2 - t * L * .45], 1), .05, "rope", 5)
            for h in (5, 9, 13): ball(o, (e * .5 + e * t[h] * .8, -.25 * t[h] * L * .5 + .18 * np.sin(t[h] * 11 + e), -L / 2 - t[h] * L * .45), (.26, .16, .2), a if h % 2 else b, 8)
        return o

    def house(o, m, roof, r, h, seed):   # hollowed-out hanging gourd
        q = np.random.default_rng(seed); o.lathe([(0, -.95 * r), (.55 * r, -.85 * r), (.98 * r, -.35 * r), (r, .1 * r), (.78 * r, .55 * r), (.52 * r, .85 * r), (.60 * r, 1.15 * r), (.42 * r, 1.55 * r), (.12 * r, 1.75 * r), (.07 * r, h), (0, h)], (0, 0, 0), m, 28)
        o.lathe([(.86 * r, .52 * r), (.56 * r, .98 * r), (.50 * r, .98 * r)], (0, 0, 0), roof, 20)
        for a in range(0, 360, 60):
            d = np.array([np.sin(np.radians(a)), 0, np.cos(np.radians(a))]); c = d * r * .95 + [0, .02 * r, 0]; ball(o, c, .24 * r, "dark", 14); ball(o, c + d * .07 * r, .19 * r, "win", 12)
        for a in (30, 150, 270):
            d = np.array([np.sin(np.radians(a)), 0, np.cos(np.radians(a))]); ball(o, d * r * .58 + [0, 1.2 * r, 0], .10 * r, "win", 8)
        o.lathe([(.9 * r, -.52 * r), (1.38 * r, -.52 * r), (1.38 * r, -.60 * r), (.9 * r, -.60 * r)], (0, 0, 0), "wood", 24)
        for a in range(0, 360, 24):
            d = np.array([np.sin(np.radians(a)), 0, np.cos(np.radians(a))]); o.cyl(d * r * 1.34 + [0, -.52 * r, 0], d * r * 1.34 + [0, -.18 * r, 0], .03, "rope", 5)
        o.lathe([(1.35 * r, -.20 * r), (1.38 * r, -.16 * r), (1.33 * r, -.16 * r)], (0, 0, 0), "rope", 24); return o

    # cliff on the left
    def H(X, Z):
        c = 1 / (1 + np.exp((X + 8.2 + 1.2 * np.sin(Z * .45) + .5 * np.sin(Z * 1.3)) * 3.2)); n = fbA((X * .35).astype(np.float32), X * 0, (Z * .35).astype(np.float32), 5)
        return (-16 + 16.6 * c + (n - .5) * 3.4 * c * (1 - c) * 4 + .5 * n * c + 1.6 * np.exp(-((X + 17) / 4) ** 2) * n * 2).astype(np.float32)
    terrain(s, H, -24, -3, -14, 7, 300, 300, "rockA", pick=lambda x, y, z, k: ((k > .80).astype(int) * (1 + ((np.sin(x * 9) * np.sin(z * 8)) > .5)), ["rockA", "grass", "grass2"]))
    for i in range(90):
        x, z = rg.uniform(-16, -9), rg.uniform(-8, 6); y = at(H, x, z)
        if y > .2:
            for a in range(3): leaf(s, "grass2" if i % 2 else "grass", L=.6, W=.07, base=(x, y - .05, z), yaw=rg.uniform(0, 360))
    # cloud sea
    C = lambda X, Z: (-8.2 + 3.2 * np.abs(fbA((X * .10).astype(np.float32), X * 0 + 2, (Z * .10).astype(np.float32), 3) - .5) * 2 + 1.6 * (1 - np.abs(np.sin(X * .33 + 1.5 * np.sin(Z * .21))) ** .6) + .9 * (1 - np.abs(np.sin(X * .9 + Z * .5)) ** .7)).astype(np.float32)
    terrain(s, C, -90, 90, -130, 4, 420, 320, "cloud")
    for x, z, h, w in ((22, -60, 16, 5), (31, -72, 21, 6), (-6, -95, 13, 5), (9, -105, 18, 7), (47, -100, 15, 8), (-30, -80, 14, 5)):   # needle mountains poking through
        q = np.random.default_rng(int(h)); yy = np.linspace(0, 1, 12); s.lathe([(w * (1 - y) ** .8 * q.uniform(.75, 1.2) * .55 + .02, y * h * 1.5) for y in yy], (x, -9, z), "far" if z > -80 else "far2", 9, axis=(.08 * q.normal(), 1, 0))
    pts = []
    for (x, y, z), a, b, L, W, yaw, m, rf, r, sd in (((1.6, 8.4, -4), "kR", "kO", 8.6, 3.5, 62, "gourdA", "roof", 1.45, 1), ((10.8, 5.8, -8), "kT", "kN", 7.6, 3.1, 74, "gourdC", "roof2", 1.25, 2), ((-4.4, 9.3, -15), "kM", "kC", 7.2, 3.0, 55, "gourdB", "roof2", 1.15, 3), ((16.5, 9.8, -22), "kO", "kR", 8, 3.2, 66, "gourdA", "roof2", 1.2, 4), ((5.5, 10.8, -34), "kT", "kM", 8, 3.2, 60, "gourdC", "roof", 1.2, 5)):
        K = kite(s.sub(), a, b, L, W).merge(); s.add(K, (x, y, z), R=rot("y", yaw) @ rot("x", -30) @ rot("z", 14)); base = np.array([x, y - 6.6, z]); top = base + [0, 1.95 * r, 0]
        s.add(house(s.sub(), m, rf, r, 2.0 * r, sd).merge(), base, yaw=18 * sd); R = rot("y", yaw) @ rot("x", -30) @ rot("z", 14)
        for e in ((-.6 * W, 0, 1.2), (.6 * W, 0, 1.2), (0, .3, -2.2), (0, .3, 3)): s.cyl(top, np.array([x, y, z]) + R @ np.array(e, float), .045, "rope", 6)
        pts.append((base, r))
    # moorings, rope bridges, washing line
    def rope(a, b, sag, r=.05, n=16):
        t = np.linspace(0, 1, n)[:, None]; p = np.asarray(a) * (1 - t) + np.asarray(b) * t - np.array([0, 1, 0]) * sag * 4 * t * (1 - t); s.tube(p, r, "rope", 6); return p
    def bridge(a, b, sag):
        a, b = np.asarray(a, float), np.asarray(b, float); p = rope(a, b, sag, n=40); sd = nz(np.cross(b - a, [0, 1, 0])) * .38
        for q in p: s.box(q, (.42, .04, .10), "wood", rot("y", np.degrees(np.arctan2(b[0] - a[0], b[2] - a[2]))))
        for e in (-1, 1):
            u = rope(a + sd * e + [0, .75, 0], b + sd * e + [0, .75, 0], sag, .035, 40)
            for q in range(0, 40, 3): s.cyl(u[q], p[q] + sd * e, .02, "rope", 4)
    (b0, r0), (b1, r1), (b2, r2) = pts[0], pts[1], pts[2]; edge = np.array([-9.6, at(H, -9.6, -2.0) + .12, -2.0])
    bridge(edge, b0 + [-1.3 * r0, -.54 * r0, .3], .8); bridge(b0 + [1.3 * r0, -.54 * r0, -.5], b1 + [-1.3 * r1, -.54 * r1, .4], 1.0)
    for d in (-.55, .55): s.cyl(edge + [-.1, -.4, d], edge + [-.1, 1.7, d], .10, "wood", 8); ball(s, edge + [-.1, 1.95, d], .20, "lamp", 12)
    p = rope(b0 + [.6, .9 * r0, 1.2], b1 + [-.7, .9 * r1, .9], .5, .025)
    for i in range(3, 13):
        q = p[i]; w, h = .26, (.5, .75, .42)[i % 3]; s.quad(q + [-w, 0, 0], q + [w, 0, 0], q + [w * .9, -h, .08], q + [-w * .9, -h, .05], ("cloth1", "cloth2", "kR")[i % 3])
    g = at(H, -12.4, .2)   # winch hut on the cliff, a fallen gourd
    hut = house(s.sub(), "gourdC", "roof2", 1.35, 2.6, 9).merge(); s.add(hut, (-12.6, g + 1.05, .2), yaw=25)
    for x, z in ((-10.9, 1.4), (-10.6, -4.2)):
        y = at(H, x, z); s.cyl((x, y - .3, z), (x, y + 1.1, z), .16, "wood", 10); rope((x, y + .9, z), pts[0][0] + [0, 2.6 * r0, 0] if z > 0 else pts[2][0] + [0, 2.5 * r2, 0], .35, .045)
    for i in range(6):   # stout seed-tufts on the cliff
        x, z = rg.uniform(-15.5, -10.6), rg.uniform(-6, 4); y = at(H, x, z); s.cyl((x, y - .1, z), (x + .1, y + 1.0, z), .05, "wood", 6); ball(s, (x + .1, y + 1.2, z), .34, "kM" if i % 2 else "kO", 12)
    sun = nz((.62, .16, -.76)); E, D = sky((1.25, .34, .20), (.10, .09, .38), sun, glow=(2.6, .9, .2), glow_amt=.5, tight=9, fall=4.6, cloud=.95, cloud_col=(1.0, .28, .38), cover=.44, seed=5)
    return dict(cam=(1.2, 3.4, 21), tgt=(1.2, 2.9, 0), fov=39, env=E, envcam=.85, sun=(.75, .34, .42), sunc=(3.6, 1.7, .8), sunr=.03)
