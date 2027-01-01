"""COMIC COLOUR TEST. The post office gets up on its stilts and strides over the salt flats, dropping mail as a storm closes in."""
from kloudray2 import *

LOOK = {"style": "comic", "preset": "color"}


def build(s):
    rg = np.random.default_rng(8); M = s.mat; A = np.array
    M("salt", (.78, .70, .62), (.68, .58, .54), rough=.9, scale=.4); M("crack", (.30, .20, .24), rough=1); M("mesa", (.55, .18, .10), (.66, .25, .13), rough=.9, scale=.05); M("mesa2", (.36, .16, .26), rough=1)
    M("plank", (.05, .32, .34), (.04, .26, .30), rough=.8, scale=1.5); M("plank2", (.07, .38, .38), rough=.8); M("trim", (.88, .74, .44), rough=.6); M("roof", (.62, .07, .05), (.50, .05, .05), rough=.7, scale=2); M("wood", (.42, .20, .08), (.34, .15, .06), rough=.8, scale=1); M("woodd", (.20, .09, .05), rough=.8)
    M("brass", (.90, .50, .08), rough=.35); M("dark", (.03, .025, .04), rough=.7); M("win", (0, 0, 0), e=(7, 4.2, 1.1)); M("paper", (.93, .89, .78), rough=.9); M("flap", (.80, .74, .62), rough=.9); M("seal", (.75, .05, .04), rough=.5); M("sack", (.62, .46, .26), (.52, .38, .20), rough=1, scale=2); M("rope", (.55, .38, .18), rough=1); M("cl", (.34, .27, .42), rough=1); M("cl2", (.62, .54, .60), rough=1)
    # cracked salt plates
    pts = rg.uniform(-1, 1, (260, 2)) * [26, 22] + [0, -8]
    from scipy.spatial import Voronoi
    s.box((0, -.32, -40), (160, .1, 90), "crack"); vo = Voronoi(np.vstack([pts, [[200, 0], [-200, 0], [0, 200], [0, -200]]]))
    for i in range(len(pts)):
        g = vo.regions[vo.point_region[i]]
        if -1 in g or not g: continue
        c = pts[i]; q = vo.vertices[g]
        if np.abs(q - c).max() > 6: continue
        q = c + (q - c) * .955; h = rg.uniform(-.02, .09); top = c + (q - c) * .95
        s.hull(np.vstack([np.c_[q[:, 0], np.full(len(q), -.2), q[:, 1]], np.c_[q[:, 0], np.full(len(q), h - .06), q[:, 1]], np.c_[top[:, 0], np.full(len(q), h), top[:, 1]]]), "salt")
    
    s.box((0, -.10, -75), (160, .1, 46), "salt")
    for x, z, w, h, m in ((-34, -70, 9, 11, "mesa"), (-22, -84, 6, 8, "mesa"), (30, -78, 12, 9, "mesa"), (47, -66, 6, 14, "mesa"), (12, -105, 20, 7, "mesa2"), (-55, -100, 18, 12, "mesa2")):
        a = np.linspace(0, 2 * np.pi, 11, endpoint=False); r = w * rg.uniform(.75, 1.1, 11); L = []
        for y, k in ((0, 1.25), (h * .45, 1.0), (h * .55, .86), (h, .80)): L.append(np.c_[np.cos(a) * r * k + x, np.full(11, y), np.sin(a) * r * k + z])
        for p, q in zip(L, L[1:]): s.mesh(np.vstack([p, q]), [f for i in range(11) for f in ([i, i + 11, (i + 1) % 11], [(i + 1) % 11, i + 11, (i + 1) % 11 + 11])], m)
        s.hull(np.vstack([L[-1], L[-1] - [0, .3, 0]]), m)
    # the office
    o = s.sub(); W, Dp = 1.75, 1.45
    for lv, (y0, y1, k) in enumerate(((0, 2.5, 1.0), (2.5, 4.7, 1.14))):
        w, d = W * k, Dp * k; o.box((0, (y0 + y1) / 2, 0), (w, (y1 - y0) / 2, d), "dark" if 0 else "plank")
        for i in range(8):
            x = -w + (i + .5) * 2 * w / 8; o.box((x, (y0 + y1) / 2, d + .02), (w / 8 - .02, (y1 - y0) / 2, .04), "plank" if i % 2 else "plank2")
            if i < 7: z = -d + (i + .5) * 2 * d / 7; [o.box((e * (w + .02), (y0 + y1) / 2, z), (.04, (y1 - y0) / 2, d / 7 - .02), "plank2" if i % 2 else "plank") for e in (-1, 1)]
        for y in (y0 + .02, y1 - .02): o.box((0, y, 0), (w + .12, .09, d + .12), "trim")
        for e in (-1, 1):
            for g in (-1, 1): o.box((e * w, (y0 + y1) / 2, g * d), (.10, (y1 - y0) / 2, .10), "trim")
    def window(x, y, z, w, h, ax=0):
        R = rot("y", 90 * ax); f = lambda a, b, c: A([x, y, z]) + R @ A([a, b, c], float)
        o.box(f(0, 0, 0), (w, h, .05), "win", R); o.box(f(0, h, .03), (w + .1, .06, .1), "trim", R); o.box(f(0, -h, .05), (w + .14, .06, .16), "trim", R)
        for a in (-w, 0, w): o.box(f(a, 0, .05), (.045, h, .06), "trim", R)
        o.box(f(0, 0, .05), (w, .04, .05), "trim", R)
    window(-1.05, 3.65, 1.74, .38, .52); window(1.05, 3.65, 1.74, .38, .52); window(2.08, 3.6, .1, .55, .5, 1); window(1.84, 1.35, -.2, .45, .5, 1); window(-2.08, 3.6, 0, .5, .5, -1)
    # wide letter-slot mouth with a brass lid, parcel balcony, round clock-less gable light
    o.box((0, 1.45, 1.52), (1.05, .34, .06), "dark"); o.box((0, 1.98, 1.72), (1.15, .06, .32), "brass", rot("x", -28)); o.box((0, 1.05, 1.62), (1.15, .06, .22), "brass"); 
    for i in range(6): e = rg.uniform(-.8, .8); o.box((e, 1.32 + .1 * (i % 3), 1.66), (.30, .02, .2), "paper", rot("y", rg.uniform(-25, 25)) @ rot("x", rg.uniform(-10, 30)))
    o.box((0, 2.52, 2.05), (2.2, .06, .55), "wood")
    for i in range(12): o.cyl((-2.1 + i * .382, 2.55, 2.55), (-2.1 + i * .382, 3.02, 2.55), .03, "trim", 6)
    o.cyl((-2.15, 3.04, 2.55), (2.15, 3.04, 2.55), .045, "trim", 8)
    roof = A([(-2.5, 4.7, 2.1), (2.5, 4.7, 2.1), (2.5, 4.7, -2.1), (-2.5, 4.7, -2.1), (-.5, 7.3, .1), (.75, 7.5, .1)]); o.hull(roof, "roof")
    for i in range(1, 7): t = i / 7; a, b = roof[0] * (1 - t) + roof[4] * t, roof[1] * (1 - t) + roof[5] * t; o.tube([a + [0, .03, .05], b + [0, .03, .05]], .035, "woodd", 6)
    for i in range(1, 7): t = i / 7; a, b = roof[1] * (1 - t) + roof[5] * t, roof[2] * (1 - t) + roof[5] * t; o.tube([a + [.04, .03, 0], b + [.04, .03, 0]], .035, "woodd", 6)
    o.lathe([(0, 0), (.42, 0), (.42, .08), (0, .1)], (.05, 5.65, 1.50), "win", 24, axis=(0, .62, .78)); o.lathe([(.42, 0), (.52, 0), (.52, .16), (.42, .16)], (.05, 5.65, 1.48), "trim", 24, axis=(0, .62, .78))
    o.cyl((.1, 7.3, .1), (.1, 9.1, .1), .05, "dark", 8)   # envelope weathervane
    o.box((.1, 9.0, .1), (.62, .40, .035), "brass", rot("y", 20)); [o.cyl(A([.1, 0, .1]) + rot("y", 20) @ A([e * .6, 9.36, .05]), A([.1, 0, .1]) + rot("y", 20) @ A([0, 8.95, .05]), .035, "dark", 6) for e in (-1, 1)]
    for x, h in ((-1.5, 7.0), (-1.05, 7.6)): o.tube([(x, 4.6, -.6), (x, h, -.6), (x - .1, h + .35, -.4), (x - .3, h + .4, -.1)], .15, "brass", 12); o.lathe([(.15, 0), (.34, .35), (.30, .35)], (x - .3, h + .4, -.1), "brass", 16, axis=(-.5, .15, .7))
    for x, z, L in ((-1.9, 1.7, 1.5), (1.95, 1.75, 1.9), (2.2, -1.2, 1.4), (-2.2, -.6, 1.8)):   # mail sacks swinging below
        o.cyl((x, .1, z), (x + .25, -L, z), .03, "rope", 6); robe(o, "sack", (x + .28, -L - 1.15, z), 1.12, .52, .17, 7, .10, int(x * 9) % 7); ball(o, (x + .28, -L - 1.08, z), (.50, .22, .50), "sack", 16); o.lathe([(.17, 0), (.34, .22), (.10, .10)], (x + .28, -L - .06, z), "sack", 12); o.lathe([(.18, -.05), (.21, 0), (.18, .05)], (x + .28, -L - .06, z), "rope", 14)
    o.merge(); C = A([0, 6.6, 0]); R = rot("z", -6) @ rot("y", -24) @ rot("x", 4); s.add(o, C, R=R)
    # stilts with clog feet
    for hx, hz, kn, ft, up in ((-1.4, 1.1, (-4.1, 6.2, 2.4), (-3.7, 0, 3.6), 0), (1.4, 1.1, (3.6, 7.4, 2.8), (4.9, 2.2, 4.2), 24), (-1.5, -1.1, (-3.8, 6.8, -2.4), (-5.6, 0, -3.4), 0), (1.5, -1.1, (3.6, 6.4, -2.2), (3.3, 0, -3.8), 0), (0, 1.2, (-.9, 5.0, 3.0), (.1, 0, 3.3), 0)):
        h = C + R @ A([hx, 0, hz]); kn, ft = A(kn, float), A(ft, float); s.tube([h, kn], [.20, .15], "wood", 10); s.tube([kn, ft + [0, .4, 0]], [.15, .12], "wood", 10); ball(s, kn, .27, "brass", 16); s.cyl(kn - [0, 0, .38], kn + [0, 0, .38], .10, "dark", 10)
        for t in (.3, .62): p = kn * (1 - t) + (ft + [0, .4, 0]) * t; d = nz(ft - kn); s.tube([p - d * .12, p + d * .12], .18, "rope", 10)
        c = s.sub(); limbs(c, [((0, .16, -.35), (0, .14, .35), .26, .24, .1), ((0, .14, .35), (0, .20, .72), .22, .13, .1), ((0, .1, -.2), (0, .55, -.15), .2, .17, .08)], "woodd", res=.05, wob=0); s.add(c, ft + [0, .02, -.1], R=rot("y", 14) @ rot("x", up), scale=1.25)
    # letters on the wind
    for i in range(58):
        t = i / 58; p = C + A([-2.1 - 13.5 * t ** 1.15, .9 + (.6 + 2.4 * t) * np.sin(t * 6.5) + rg.normal(0, .25 + .7 * t) + 2.2 * t, 3.4 + 2.5 * t + rg.normal(0, .3 + .7 * t)]); k = rg.uniform(.8, 1.3); q = rot("y", rg.uniform(0, 360)) @ rot("x", rg.uniform(-70, 70)) @ rot("z", rg.uniform(-60, 60)); f = lambda *a: p + k * (q @ A(a, float))
        if p[1] < .4: continue
        s.quad(f(-.34, -.22, 0), f(.34, -.22, .06), f(.34, .22, .06), f(-.34, .22, 0), "paper"); s.mesh([f(-.34, .22, .02), f(.34, .22, .08), f(0, -.03, .09)], [[0, 1, 2]], "flap"); s.mesh([f(-.34, .22, -.02), f(.34, .22, .04), f(0, -.03, -.02)], [[0, 1, 2]], "flap"); ball(s, f(0, -.02, .08), .055 * k, "seal", 8)
    for i in range(9): p = (rg.uniform(-9, 7), .10, rg.uniform(1, 8)); s.box(p, (.34, .012, .22), "paper", rot("y", rg.uniform(0, 180)))
    q = np.random.default_rng(3); cl = s.sub()   # towering storm cloud
    for i in range(420):
        t = q.random() ** .8; y = 14 + t * 46; w = (15 if t < .75 else 15 + (t - .75) * 170) * q.uniform(.2, 1); a = q.uniform(0, 6.3); ball(cl, (38 + np.cos(a) * w, y, -150 + np.sin(a) * w * .5), 2.2 + 6 * q.random() ** 2.5, "cl", 18)
    s.add(cl.merge(), whole=True)
    sun = (-.62, .42, .55); E, D = sky((.86, .40, .15), (.02, .17, .33), sun, glow=(.8, .4, .1), glow_amt=.25, tight=6, fall=3.2)
    return dict(cam=(3.4, 3.1, 18.3), tgt=(-1.2, 7.5, 0), fov=53, env=E, sun=sun, sunc=(2.9, 2.0, 1.15), sunr=.02, aosz=1.2)
