"""ANIME TEST, night. One letter left and the street gate is shut, so she takes the roofs."""
from kloudray2 import *

LOOK = {"style": "anime-basic", "preset": "night"}


def build(s):
    s.smooth = True; rg = np.random.default_rng(12); M = s.mat; A = np.array; heroine.cast(s)
    M("roofA", (.10, .13, .26), rough=.3); M("roofB", (.20, .11, .22), rough=.3); M("roofC", (.08, .20, .26), rough=.3); M("wall", (.24, .22, .34), rough=.8); M("wallb", (.16, .20, .32), rough=.8); M("wallc", (.34, .22, .30), rough=.8); M("trim", (.40, .34, .44), rough=.6); M("dark", (.05, .05, .09), rough=.6); M("pipe", (.30, .32, .42), rough=.35); M("win", (0, 0, 0), e=(6.5, 3.6, 1.2)); M("winb", (0, 0, 0), e=(.5, 1.2, 2.2)); M("pink", (0, 0, 0), e=(9, 1.2, 5)); M("cyan", (0, 0, 0), e=(1.0, 7, 8)); M("amber", (0, 0, 0), e=(15, 7, 1.6)); M("moon", (0, 0, 0), e=(2.2, 2.25, 2.05)); M("cloud", (.20, .24, .40), rough=1); M("cloth", (.74, .74, .84), rough=.8, trans=.3); M("clothb", (.70, .30, .36), rough=.8, trans=.3); M("paper", (.97, .95, .88), rough=.7); M("bag", (.72, .22, .14), rough=.5); M("cat", (.05, .045, .07), rough=.6); M("eye", (0, 0, 0), e=(4, 4.5, 1)); M("leaf", (.10, .26, .18), rough=.8)
    def block(x, z, w, d, h, rise, roof, wall, along, sd, near=False):
        q = np.random.default_rng(sd); b = s.sub(); y0 = -14; b.box((0, (h + y0) / 2, 0), (w, (h - y0) / 2, d), wall); W, D = (w, d) if along == "z" else (d, w); Q = np.eye(3) if along == "z" else rot("y", 90); n = max(4, int((W * W + rise * rise) ** .5 / .26))
        for e in (-1, 1):
            b.mesh([Q @ A([-W, h, e * D]), Q @ A([W, h, e * D]), Q @ A([0, h + rise, e * D])], [[0, 1, 2]], wall)
            for i in range(n): t0, t1 = i / n, (i + 1) / n; f = lambda t, l: A([e * t * (W + .25), h + rise * (1 - t) - rise * .25 / W * t + l, 0]); b.hull(A([Q @ (f(t, l + k) + [0, 0, z_]) for t, l in ((t0, .0), (t1, .05)) for k in (0, .05) for z_ in (-D - .2, D + .2)]), roof)
        b.tube([Q @ A([0, h + rise + .07, -D - .25]), Q @ A([0, h + rise + .07, D + .25])], .085, "trim", 10); b.box((0, h - .04, 0), (w + .1, .07, d + .1), "trim")
        for fl in range(5):
            for xx in np.linspace(-w, w, int(w / .55) + 2)[1:-1]: q.random() < .62 and window(b, (xx, h - .95 - 1.5 * fl, d + .01), .20, .32, "win" if q.random() < .7 else "winb", "trim", cross=(1, 1))
            for zz in np.linspace(-d, d, int(d / .6) + 2)[1:-1]: [q.random() < .55 and window(b, (e * (w + .01), h - .95 - 1.5 * fl, zz), .20, .32, "win" if q.random() < .7 else "winb", "trim", R=rot("y", 90 * e)) for e in (-1, 1)]
        cx = w * .45 * q.choice([-1, 1]); b.box((cx, h + rise * .8, -d * .3), (.20, rise * .55, .20), wall); [b.cyl((cx + e * .08, h + rise * 1.3, -d * .3), (cx + e * .08, h + rise * 1.3 + .28, -d * .3), .055, "pipe", 10) for e in (-1, 1)]
        s.add(b.merge(), (x, 0, z))
    block(-3.6, -.6, 2.3, 2.2, 0, 1.25, "roofA", "wall", "x", 1, True); block(3.9, -1.6, 2.2, 2.3, -.5, 1.35, "roofB", "wallb", "x", 2, True)
    for i, (x, z, w, d, h, r, rf, wl, al) in enumerate(((-.3, -8.5, 2.2, 2, -.2, 1.5, "roofC", "wallc", "z"), (-6.5, -8, 2.3, 2, .9, 1.3, "roofB", "wallb", "x"), (5.9, -8.5, 2.2, 2, 1.0, 1.5, "roofA", "wall", "z"), (-3.2, -14, 2.4, 2, 1.6, 1.7, "roofA", "wallc", "z"), (2.6, -14, 2.3, 2, 1.1, 1.3, "roofB", "wall", "x"), (9.2, -14, 2.5, 2, 2.3, 1.6, "roofC", "wallb", "x"), (-10, -14, 2.5, 2, 1.9, 1.5, "roofC", "wall", "x"), (-7, -21, 2.6, 2, 3.2, 1.6, "roofB", "wallb", "z"), (-.6, -21, 2.6, 2, 2.6, 1.9, "roofC", "wall", "z"), (6, -21, 2.6, 2, 3.1, 1.5, "roofA", "wallc", "x"), (13, -21, 2.7, 2, 3.8, 1.8, "roofB", "wall", "z"), (-14, -22, 2.7, 2, 3.6, 1.6, "roofA", "wallc", "x"))): block(x, z, w, d, h, r, rf, wl, al, i + 20)
    s.add(tower(s, 1.3, 8.5, "wallb", "roofB", "trim", "win", rise=4.2, clock="amber", hands="dark", floors=2), (10.5, -1, -30)); s.lathe([(5.2, 0), (0, 0)], (-4.6, 17.5, -70), "moon", 60, axis=(0, 0, 1))
    for c, w, h, sd in (((-22, 5, -80), 22, 7, 1), ((20, 8, -85), 26, 9, 2), ((4, 4, -78), 20, 4, 3)): cumulus(s, c, w, h, "cloud", sd, 130)
    # leap between two roofs
    b, hp, R = heroine.body(s, dict(pelvis=(0, .98, 0), chest=(.06, 1.25, .10), lh=(.52, 1.58, .38), rh=(-.50, 1.14, -.30), lf=(.14, .58, .68), rf=(-.10, .55, -.80), lk=(.1, .5, 1), rk=(-.1, -.8, .3), re=(-.4, -.6, -.6), le=(.7, -.2, .2), palm=(0, .2, 1)), scarf_wind=(-.15, .42)); yaw = 64; W = A([.10, .72, -.1]); s.add(b, W, yaw=yaw); s.add(heroine.head(s, look=(.2, -.1), smile=.9, mouth=.8, wind=(-.25, .75), hair_len=1.0), W + rot("y", yaw) @ hp, R=rot("y", yaw - 26) @ rot("x", 4) @ rot("z", 5), scale=1.06)
    p = W + rot("y", yaw) @ A([.555, 1.66, .43]); Q = rot("y", 20) @ rot("z", 18); s.box(p, (.095, .062, .003), "paper", Q); s.mesh([p + Q @ A(v) for v in ((-.094, .061, .0045), (.094, .061, .0045), (0, -.008, .006))], [[0, 1, 2]], "cloth"); ball(s, p + Q @ A([0, -.004, .007]), (.014, .014, .005), "clothb", 12)
    q = W + rot("y", yaw) @ A([-.20, .98, -.22]); s.box(q, (.15, .11, .055), "bag", rot("y", yaw - 70) @ rot("z", 24), bev=.02); s.tube([W + rot("y", yaw) @ A(v) for v in ((-.18, 1.04, -.14), (-.03, 1.14, .13), (.14, 1.34, .16), (.14, 1.36, .05))], .010, "bag", 7)
    for i in range(6): a = A([-2.1 - .17 * i, .25 + .10 * i, 1.0 + .1 * i]); s.hull(a + rg.uniform(-.09, .09, (6, 3)) * [1, .3, 1], "roofA")   # loose tiles kicked up
    # roof life: washing line, aerials, a cat, signs in the street below
    t = np.linspace(0, 1, 20); L = np.stack([-5.4 + 4.3 * t * 0 + .2, 0 * t, 0 * t], 1); a, e = A([-5.7, 2.05, -1.6]), A([-6.6, 1.8, -6.6]); P = A([a * (1 - k) + e * k - A([0, 1, 0]) * .5 * 4 * k * (1 - k) * .5 for k in t]); s.tube(P, .010, "dark", 5); [s.quad(P[j], P[j + 2], P[j + 2] - [0, .55, .08], P[j] - [0, .55, -.05], ("cloth", "clothb", "cloth")[j // 3 % 3]) for j in (3, 6, 9, 12)]
    for x, y, z in ((-4.9, 1.25, -1.3), (5.0, .85, -2.4), (5.6, 2.4, -8.5), (-7.1, 2.1, -8)): s.cyl((x, y - .2, z), (x, y + 1.5, z), .018, "pipe", 6); [s.cyl((x - .35 + .05 * k, y + 1.42 - .16 * k, z), (x + .35 - .05 * k, y + 1.42 - .16 * k, z), .010, "pipe", 5) for k in range(4)]
    c = A([4.45, .98, -1.55]); o = s.sub(); lump(o, [((0, .02, 0), (0, .16, .02), .095, .065, .05), ((0, .24, .05), (0, .25, .06), .062, .060, .04), ((.05, .0, -.08), (.16, .02, -.16), .03, .022, .03), ((.16, .02, -.16), (.20, .16, -.20), .022, .014, .03)], "cat", .012, .001); [o.tube([(e * .035, .29, .05), (e * .048, .35, .045)], [.022, .003], "cat", 7) for e in (-1, 1)]; [ball(o, (e * .024, .255, .115), .011, "eye", 8) for e in (-1, 1)]; s.add(o.merge(), c, yaw=-58, scale=1.5)
    for x, y, z, m, k in ((-1.15, -1.7, -2.9, "pink", 0), (1.62, -2.6, -3.1, "cyan", 1), (-1.1, -3.4, -4.6, "amber", 0), (2.9, -.55, -6.4, "pink", 1), (-4.1, -.3, -5.9, "cyan", 0)): s.box((x, y, z), (.17, .52, .05), "dark", bev=.02); [s.tube([(x + .10 * np.cos(q + j), y + .30 - .30 * j + .10 * np.sin(q), z + .07) for q in np.linspace(0, 4.4 + k, 12)], .014, m, 6) for j in range(3)]
    for z in (-3.5, -5.5, -7.5): [s.lathe([(0, .0), (.10, .03), (.13, .14), (.10, .25), (0, .28)], (-1.2 + .5 * j, -1.35 - .12 * np.sin(j * 1.05), z), "amber" if (j + z) % 2 else "pink", 12) for j in range(6)]; s.tube([(-1.4 + .3 * j, -1.05 - .15 * np.sin(j * .35), z) for j in range(10)], .008, "dark", 4)
    E, D = sky((.10, .16, .42), (.018, .03, .13), (-.0705, .219, -1), glow=(.35, .40, .60), glow_amt=.5, tight=6, fall=2.4)
    st = np.zeros(E.shape, np.float32)
    for i in range(500): v = nz(rg.normal(0, 1, 3)); v[1] = abs(v[1]); y, x = int(np.arccos(v[1]) / np.pi * 1024), int((np.arctan2(v[0], v[2]) / 6.28319 + .5) * 2048) % 2048; st[y, x] += rg.uniform(2, 16)
    E = E + cv2.GaussianBlur(st, (0, 0), .9)
    return dict(cam=(.75, .95, 5.5), tgt=(.18, 1.66, -1), fov=40, env=E, sun=(-.55, .62, .55), sunc=(.95, 1.10, 1.55), sunr=.02)
