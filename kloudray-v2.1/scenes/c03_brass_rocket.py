"""COMIC NEWSPRINT TEST. A rocket built from a brass band lifts off beside its music-stand launch tower."""
from kloudray2 import *

LOOK = {"style": "comic", "preset": "newsprint"}


def build(s):
    rg = np.random.default_rng(21); M = s.mat; A = np.array
    M("brass", (.95, .55, .06), (.88, .46, .04), rough=.3, scale=.6); M("brassd", (.66, .28, .03), rough=.4); M("silver", (.72, .76, .82), rough=.3); M("red", (.80, .05, .04), rough=.4); M("cream", (.93, .84, .62), rough=.6); M("rope", (.92, .88, .74), rough=.8); M("wood", (.45, .16, .05), (.36, .12, .04), rough=.5, scale=1.5); M("dark", (.05, .04, .07), rough=.6); M("teal", (.03, .42, .44), rough=.5)
    M("sand", (.86, .50, .24), (.76, .40, .20), rough=.9, scale=.15); M("rock", (.62, .20, .12), (.50, .15, .12), rough=.9, scale=.2); M("rock2", (.46, .22, .34), rough=1); M("smoke", (.90, .86, .82), rough=1); M("smoke2", (.86, .62, .46), rough=1); M("f1", (0, 0, 0), e=(16, 11, 3)); M("f2", (0, 0, 0), e=(14, 4.0, .5)); M("win", (0, 0, 0), e=(2, 7, 8)); M("page", (.93, .91, .82), rough=.9); M("pad", (.40, .40, .44), rough=.8)
    H = lambda X, Z: (.5 * np.sin(X * .13 + Z * .1) + .12 * np.sin(X * 1.1 + 2 * np.sin(Z * .3)) - .3).astype(np.float32)
    terrain(s, H, -90, 90, -120, 20, 260, 260, "sand")
    for x, z, w, h, m in ((-30, -58, 6, 12, "rock"), (-40, -50, 5, 8, "rock"), (32, -62, 8, 10, "rock"), (45, -58, 4, 16, "rock"), (-12, -95, 16, 8, "rock2"), (20, -98, 18, 10, "rock2"), (-62, -90, 14, 14, "rock2")):
        L = []; n = 12; a = np.linspace(0, 6.283, n, endpoint=False); r = w * rg.uniform(.7, 1.1, n)
        for y, k in ((-1, 1.3), (h * .4, .95), (h * .5, .8), (h, .7)): L.append(np.c_[np.cos(a) * r * k + x, np.full(n, y), np.sin(a) * r * k + z])
        for p, q in zip(L, L[1:]): s.mesh(np.vstack([p, q]), [f for i in range(n) for f in ([i, i + n, (i + 1) % n], [(i + 1) % n, i + n, (i + 1) % n + n])], m)
        s.hull(np.vstack([L[-1], L[-1] - [0, .3, 0]]), m)
    o = s.sub()
    def bell(c, d, L, R, r=.16, m="brass", mi="brassd"):   # flared horn bell, open end along d
        t = np.linspace(0, 1, 16); pr = [(r + (R - r) * q ** 4.5 + .25 * r * q, q * L) for q in t]; o.lathe(pr + [(pr[-1][0] + .05, L - .02), (pr[-1][0] + .05, L - .08)], c, m, 32, axis=d); o.lathe([(p * .9, h - .01) for p, h in pr[6:]], c, mi, 32, axis=d)
    def drum(y, R, h, m, z=9):
        o.lathe([(R, y), (R, y + h)], (0, 0, 0), m, 40)
        for q in (y, y + h): o.lathe([(R - .03, q - .11), (R + .10, q - .11), (R + .10, q + .11), (R - .03, q + .11)], (0, 0, 0), "wood" if m != "wood" else "cream", 40)
        P = [((R + .07) * np.sin(i * np.pi / z), y + (.1 if i % 2 else h - .1), (R + .07) * np.cos(i * np.pi / z)) for i in range(2 * z + 1)]; o.tube(P, .035, "rope", 6)
        for p in P[::2]: o.box(p, (.07, .13, .07), "silver", rot("y", np.degrees(np.arctan2(p[0], p[2]))))
    drum(3.0, 1.45, 1.7, "red"); drum(5.0, 1.36, 1.35, "cream", 8); drum(6.65, 1.22, 1.5, "teal", 8)
    o.lathe([(1.5, 2.75), (1.55, 2.9), (1.4, 3.0)], (0, 0, 0), "silver", 40); o.lathe([(1.22, 8.25), (1.55, 8.32), (1.0, 8.45), (.55, 8.7), (.5, 8.75)], (0, 0, 0), "brass", 40)   # cymbal collar
    o.lathe([(.55, 8.7), (.60, 9.6), (.52, 10.4), (.36, 11.2), (.17, 11.9), (.09, 12.6), (0, 12.7)], (0, 0, 0), "dark", 28)   # clarinet nose
    for y, r in ((9.0, .64), (9.75, .62), (10.45, .55), (11.2, .40)): o.lathe([(r - .05, y - .07), (r + .03, y - .05), (r + .03, y + .05), (r - .05, y + .07)], (0, 0, 0), "silver", 28)
    for i in range(5): o.lathe([(0, 0), (.13, 0), (.11, .07), (0, .08)], (0, 9.22 + i * .34 + .1 * (i > 1), .60 - .03 * i), "silver", 14, axis=(0, 0, 1))
    for y in (5.68,): o.lathe([(0, .02), (.42, .02)], (0, y, 1.38), "win", 26, axis=(0, 0, 1)); o.lathe([(.42, 0), (.42, .12), (.55, .12), (.57, 0)], (0, y, 1.36), "brass", 26, axis=(0, 0, 1))
    # coiled horns wrapped round the body
    for y0, tr, R, w, m in ((3.3, 1.6, 1.78, .17, "brass"), (6.9, 1.35, 1.52, .13, "silver")):
        t = np.linspace(0, 1, 90); a = t * 2 * np.pi * tr + (0 if m == "brass" else 2.4); o.tube(np.c_[R * np.sin(a), y0 + t * 1.25, R * np.cos(a)], w, m, 12)
        e = A([R * np.sin(a[-1]), y0 + 1.25, R * np.cos(a[-1])]); d = nz(A([np.cos(a[-1]), .55, -np.sin(a[-1])])); bell(e, d, 1.9, .95, w, m)
    for i in range(3): x = -.45 + i * .45; o.cyl((x, 3.35, 1.62), (x, 4.35, 1.62), .16, "brassd", 14); o.cyl((x, 4.35, 1.62), (x, 4.55, 1.62), .05, "silver", 8); o.lathe([(0, .0), (.15, 0), (.15, .06), (0, .08)], (x, 4.55, 1.62), "silver", 14)
    for q in (0, 72, 144, 216, 288):   # five horn-bell engines and their flames
        c = A([np.sin(np.radians(q + 20)) * .95, 2.9, np.cos(np.radians(q + 20)) * .95]); d = nz(A([c[0] * .16, -1, c[2] * .16])); bell(c, d, 2.4, .82, .2); e = c + d * 2.1
        o.tube([e, e + d * 1.2, e + d * 2.6, e + d * 4.6], [.50, .62, .42, .03], "f2", 16); o.tube([e, e + d * 1.0, e + d * 2.2], [.40, .40, .05], "f1", 14, cap=True)
    for q in (-25, 205, 90):   # harp fins
        R = rot("y", q); g = lambda x, y: R @ A([x, y, 0.]); P = [g(1.5, 5.4), g(2.3, 5.3), g(3.0, 4.4), g(3.45, 3.0), g(3.75, 1.2)]; o.tube(P, [.12, .17, .17, .15, .10], "wood", 10); Q = [g(1.45, 3.1), g(2.5, 2.2), g(3.75, 1.2)]; o.tube(Q, [.15, .17, .12], "wood", 10); ball(o, g(3.75, 1.15), .19, "brass", 12)
        for i in range(8): t = (i + .7) / 8.5; o.cyl(g(1.55 + 2.05 * t, 5.35 - 3.6 * t ** 1.7), g(1.5 + 2.15 * t, 3.05 - 1.75 * t ** 1.05), .018, "rope", 5)
    o.merge(); s.add(o, (.6, 6.0, 0), R=rot("z", -9) @ rot("y", 12) @ rot("x", 4))
    # music-stand gantry and pad
    s.lathe([(0, .5), (6.2, .5), (6.6, -.3)], (0, 0, 0), "pad", 8); g = A([-7.6, 0, -2.5])
    for a in (20, 140, 260): s.tube([g + [0, 3.0, 0], g + [2.3 * np.cos(np.radians(a)), 0, 2.3 * np.sin(np.radians(a))]], .14, "dark", 8)
    s.cyl(g + [0, 2.5, 0], g + [0, 11, 0], .20, "dark", 12); s.cyl(g + [0, 4.4, 0], g + [0, 5.0, 0], .34, "brass", 14); R = rot("y", 24) @ rot("x", -16)
    f = lambda x, y, z=0.: g + A([0, 13.4, 0]) + R @ A([x, y, z]); s.box(f(0, 0), (3.4, 2.4, .07), "dark", R); s.box(f(0, -2.45, .3), (3.5, .09, .38), "dark", R)
    for e in (-1, 1):
        s.box(f(e * 1.55, .05, .12), (1.5, 2.1, .02), "page", R @ rot("y", e * 4))
        for j in range(3):
            s.box(f(e * 1.55, 1.2 - j * 1.25, .17), (1.3, .02, .01), "dark", R); s.box(f(e * 1.55, .95 - j * 1.25, .17), (1.3, .02, .01), "dark", R)
            for h in range(4): x, y = e * 1.55 - 1.0 + h * .66, 1.2 - j * 1.25 - .13 * ((h * 3 + j * 2) % 4); s.box(f(x, y, .19), (.15, .10, .02), "dark", R @ rot("z", 20)); s.box(f(x + .13, y + .28, .19), (.03, .28, .015), "dark", R)
    for y in (6.4, 9.4): s.tube([g + [0, y, 0], g + [2.6, y + .3, .8], g + [4.7, y - .2, 1.6]], [.12, .10, .08], "dark", 8); s.tube([g + [4.7, y - .2, 1.6], g + [4.9, y - 1.7, 1.7], g + [4.4, y - 2.6, 1.5]], .06, "red", 8)
    q = np.random.default_rng(4); sm = s.sub()   # rolling smoke
    for i in range(900):
        a, t = q.uniform(0, 6.3), q.random(); r = 2.0 + 17 * t ** 1.1; h = .3 + (1.0 + 2.3 * t) * q.uniform(0, 1.0); p = (np.cos(a) * r, max(.3, h), np.sin(a) * r * .8 - 1)
        if p[2] > 5: continue
        ball(sm, p, (.30 + 1.1 * q.random() ** 2.2) * (.8 + .5 * t), "smoke", 20)
    for i in range(60): ball(sm, (.9 + q.normal(0, 1.1), .6 + i * .035, q.normal(0, 1)), q.uniform(.4, .9), "smoke", 18)
    s.add(sm.merge(), whole=True)
    sun = (.62, .50, .60); E, D = sky((.95, .42, .12), (.00, .22, .42), sun, glow_amt=.12, fall=2.8)
    return dict(cam=(4.6, 3.6, 24), tgt=(-1.6, 8.9, 0), fov=46, env=E, sun=sun, sunc=(2.7, 2.0, 1.2), sunr=.02, aosz=1.2)
