"""PIXEL PRO TEST. A brass orrery the size of a house still turns in a ruined garden, long after the astronomers left."""
from kloudray2 import *

LOOK = {"style": "pixel-pro", "preset": "showcase", "levers": {"bright": 0.6, "haze": 0.1, "contrast": 1.3, "shafts": 0.5}}


def build(s):
    s.smooth = True; rg = np.random.default_rng(19); M = s.mat; A = np.array
    M("stone", (.50, .46, .38), rough=.8, tex="flagstone", tscale=2.0); M("block", (.48, .44, .36), rough=.8, tex="concrete", tscale=2.2); M("grass", (.20, .34, .07), rough=.95, tex="grass", tscale=1.8); M("earth", (.26, .15, .09), rough=.95, tex="dirt", tscale=1.8); M("brass", (.86, .54, .16), rough=.22, metal=1, tex="metal", tscale=1.2, tbump=.4); M("copper", (.20, .48, .42), rough=.5, tex="paint", tscale=1.4); M("iron", (.10, .10, .11), rough=.5)
    M("leafA", (.08, .26, .05), (.14, .36, .06), rough=.7, trans=.25); M("leafB", (.22, .42, .06), (.30, .50, .09), rough=.7, trans=.25); M("leafC", (.05, .18, .08), rough=.8, trans=.2); M("bark", (.24, .15, .09), rough=.9, tex="bark", tscale=1.2); M("flow", (.90, .30, .42), rough=.6, trans=.3); M("flow2", (.95, .85, .60), rough=.6, trans=.3); M("flow3", (.45, .35, .85), rough=.6, trans=.3); M("water", (.10, .50, .56), rough=.03, f0=.03, scale=1.6, bump=.03, trans=-2.2); M("foam", (.90, .95, .98), rough=.5)
    P = {"p0": (.85, .30, .08), "p1": (.10, .34, .62), "p2": (.78, .66, .46), "p3": (.50, .12, .16), "p4": (.14, .48, .36), "moon": (.80, .78, .72)}
    for n, c in P.items(): M(n, c, tuple(.6 * q for q in c), rough=.25, scale=2.2, contrast=2.5)
    M("sunny", (0, 0, 0), e=(19, 11, 3.6))
    G = lambda X, Z: (.35 * (fbA((X * .4).astype(np.float32), X * 0, (Z * .4).astype(np.float32), 4) - .5) + .5 * np.clip((np.hypot(X, Z) - 6.5) / 4, 0, 1) ** 2 * (1 + np.sin(np.arctan2(Z, X) * 3)) - .9 * np.exp(-(((X - 5.2) / 1.9) ** 2 + ((Z - 2.6) / 1.5) ** 2) ** 2)).astype(np.float32)
    terrain(s, G, -13, 13, -14, 10, 240, 220, "grass", pick=lambda x, y, z, k: ((y < -.28).astype(int), ["grass", "earth"])); s.quad((2.6, -.30, 4.6), (7.8, -.30, 4.6), (7.8, -.30, .6), (2.6, -.30, .6), "water")
    for r, y, h in ((5.2, .0, .22), (4.5, .22, .20), (3.7, .42, .18)): s.lathe([(r, y - .3), (r, y + h), (0, y + h)], (0, 0, 0), "stone", 44); s.lathe([(r + .04, y + h - .07), (r + .04, y + h + .01), (r - .1, y + h + .01)], (0, 0, 0), "block", 44)
    # broken colonnade
    for i in range(12):
        a = np.radians(i * 30 + 8); p = A([4.75 * np.cos(a), .22, 4.75 * np.sin(a)]); h = (3.9, 3.9, 2.0, 3.9, 3.9, 3.9, 1.1, .5, .35, .7, 1.5, 3.9)[(i + 3) % 12]
        if 50 < (i * 30 + 8) % 360 < 130: h = .5 if i % 2 else .25
        s.lathe([(.38, 0), (.38, .16), (.30, .22), (.27, .3), (.245, h)], p, "block", 16); [s.box(p + [0, .12, 0], (.42, .12, .42), "block", rot("y", -np.degrees(a)), bev=.02)]
        if h > 3: s.box(p + [0, h + .10, 0], (.36, .10, .36), "block", rot("y", -np.degrees(a)), bev=.02)
        else: s.hull(p + A([(.22 * np.cos(t), h + rg.uniform(-.1, .25), .22 * np.sin(t)) for t in np.linspace(0, 6.2, 9)] + [(.2 * np.cos(t), h - .2, .2 * np.sin(t)) for t in np.linspace(0, 6.2, 9)]), "block")
    for i0 in (-1, 0, 2, 3, 4, 8 if 0 else 2):
        a = [np.radians((i0 + 6 + k) * 30 + 8) for k in (0, .5, 1)]; 
        for k in (0, 1): u, v = (A([4.75 * np.cos(q), 4.50, 4.75 * np.sin(q)]) for q in (a[k], a[k + 1])); s.box((u + v) / 2, (np.linalg.norm(v - u) / 2 + .05, .20, .30), "block", rot("y", -np.degrees(np.arctan2(v[2] - u[2], v[0] - u[0]))), bev=.02)
    for p, y, t in (((3.1, .75, 3.2), 30, 86), ((-3.6, .55, 4.3), -50, 90), ((6.2, .35, -1.2), 75, 84)): o = s.sub(); o.lathe([(.25, -1.0), (.25, 1.0), (0, 1.0)], (0, 0, 0), "block", 16); o.lathe([(0, -1.0), (.25, -1.0)], (0, 0, 0), "block", 16); s.add(o, p, R=rot("y", y) @ rot("z", t))
    # orrery: sun lamp on a geared pedestal, tilted rings, planets on arms
    s.lathe([(1.25, .6), (1.25, .78), (.95, .86), (.80, 1.1), (.42, 1.25), (.30, 1.9), (.34, 2.0), (.16, 2.1), (.13, 3.0)], (0, 0, 0), "brass", 32)
    for k in range(28): a = k * 6.2832 / 28; s.box((1.27 * np.cos(a), .69, 1.27 * np.sin(a)), (.07, .08, .055), "brass", rot("y", -np.degrees(a)))
    c = A([0, 3.35, 0]); ball(s, c, .46, "sunny", 28); [s.tube([c + .56 * (rot("y", q) @ A([np.cos(t), np.sin(t), 0])) for t in np.linspace(0, 6.2832, 33)], .022, "brass", 7, cap=False) for q in (0, 60, 120)]
    def ring(r, tx, tz, w=.045, m="brass", seg=72, tick=0):
        R = rot("z", tz) @ rot("x", tx); a = np.linspace(0, 6.2832, seg + 1); s.tube([c + R @ A([r * np.cos(t), 0, r * np.sin(t)]) for t in a], w, m, 9, cap=False)
        for k in range(tick): t = k * 6.2832 / tick; s.box(c + R @ A([r * np.cos(t), 0, r * np.sin(t)]), (w * 2.0, w * .7, w * .5), m, R @ rot("y", -np.degrees(t)))
        return R
    for r, tx, tz, ang, rp, m in ((1.15, 8, 4, 40, .17, "p2"), (1.72, -10, 7, 155, .26, "p3"), (2.35, 14, -6, 285, .33, "p1"), (3.05, -7, -11, 62, .46, "p0"), (3.75, 5, 9, 205, .38, "p4")):
        R = ring(r, tx, tz, .034 if r < 3 else .05, tick=24 if r > 2 else 0); t = np.radians(ang); p = c + R @ A([r * np.cos(t), 0, r * np.sin(t)]); ball(s, p, rp, m, 28); s.cyl(p - [0, rp * 1.5, 0], p + [0, rp * 1.5, 0], .022, "brass", 7); ball(s, p + [0, rp * 1.55, 0], .05, "brass", 8)
        if m in ("p1", "p0"): [s.tube([p + rp * k * (rot("x", 24) @ A([np.cos(q), 0, np.sin(q)])) for q in np.linspace(0, 6.2832, 41)], .03, "brass" if k > 1.6 else "p2", 6, cap=False) for k in ((1.45, 1.7) if m == "p0" else (1.5,))]; m == "p1" and ball(s, p + [rp * 1.5, .06, .1], .09, "moon", 14)
    ring(4.3, 62, 20, .07, "copper", tick=36); ring(4.3, -38, 64, .06, "copper")
    # ivy, trees, flowers, little waterfall
    def ivy(p0, p1, n, sw=.3):
        t = np.linspace(0, 1, 16)[:, None]; P = A(p0) * (1 - t) + A(p1) * t + np.c_[np.sin(t * 9) * sw * .3, np.zeros(16), np.cos(t * 7) * sw * .3]; s.tube(P, .018, "bark", 5)
        for i in range(n): p = P[rg.integers(16)] + rg.normal(0, .10, 3); leaf(s, ("leafA", "leafB", "leafC")[i % 3], L=rg.uniform(.14, .28), W=.09, lift=rg.uniform(-.6, .6), droop=.5, base=tuple(p), yaw=rg.uniform(0, 360), n=4)
    for i in range(12):
        a = np.radians(i * 30 + 8); 
        if i % 3 != 1: p = A([4.75 * np.cos(a), .25, 4.75 * np.sin(a)]); ivy(p + [.26, 0, .1], p + [.1, 2.6 if 130 < i * 30 + 8 < 400 else .5, .25], 60)
    for k in range(9): a = np.radians(195 + k * 17); p = A([4.75 * np.cos(a), 4.35, 4.75 * np.sin(a) + .3]); ivy(p, p - [0, rg.uniform(.5, 1.7), -.05], 40)
    def tree(x, z, h, r, sd):
        q = np.random.default_rng(sd); g = at(G, x, z); s.tube([(x, g - .2, z), (x + .2, g + h * .4, z), (x - .1, g + h * .75, z)], [.34, .22, .12], "bark", 10); o = s.sub()
        for i in range(1500): v = nz(q.normal(0, 1, 3)); b = A([x, g + h * .8, z]) + v * [r, r * .72, r] * q.uniform(.55, 1.0) + [0, 0, 0]; b += nz(A([np.sin(3 * v[0] + sd), np.cos(4 * v[1]), np.sin(5 * v[2])])) * r * .25; leaf(o, ("leafA", "leafB", "leafC")[int(q.random() * 2.6)], L=.42, W=.17, lift=q.uniform(-.3, .9), droop=.5, base=tuple(b), yaw=q.uniform(0, 360), n=4)
        s.add(o.merge(), whole=True)
    for x, z, h, r, sd in ((-8.6, -5.5, 6.4, 2.7, 1), (-9.6, 1.6, 5.0, 2.1, 2), (8.8, -6.4, 7.2, 3.0, 3), (1.5, -10.5, 7.0, 3.2, 4), (-4.5, -11, 6.0, 2.7, 5), (11, .5, 5.2, 2.2, 6)): tree(x, z, h, r, sd)
    for i in range(1500):
        a, r = rg.uniform(0, 6.3), rg.uniform(5.4, 11); x, z = r * np.cos(a), r * np.sin(a); y = at(G, x, z)
        if y > -.2: leaf(s, ("leafA", "leafB")[i % 2], L=rg.uniform(.18, .5), W=.03, lift=1.3, droop=.6, base=(x, y - .02, z), yaw=rg.uniform(0, 360), n=4)
        if i % 5 == 0 and y > -.2: h = rg.uniform(.2, .5); s.cyl((x, y, z), (x, y + h, z), .010, "leafA", 4); m = ("flow", "flow2", "flow3")[(i // 5) % 3]; [ball(s, (x + .055 * np.cos(q), y + h, z + .055 * np.sin(q)), (.045, .022, .045), m, 6) for q in np.linspace(0, 6.28, 6)[:-1]]
    for k in range(9): rk = s.sub(); rock(rk, "block", k, rg.uniform(.35, .7), .12, .5); a = rg.uniform(0, 6.3); s.add(rk, (5.2 + 2.3 * np.cos(a), -.25, 2.6 + 1.8 * np.sin(a)), yaw=rg.uniform(0, 360))
    sun = nz((-.55, .62, -.42)); E, D = sky((.60, .62, .50), (.10, .28, .52), sun, glow=(1.4, 1.0, .5), glow_amt=.3, cloud=.6)
    return dict(cam=(4.2, 7.6, 15.6), tgt=(.25, 2.0, -.2), fov=35, env=E, sun=tuple(sun), sunc=(8.5, 6.0, 3.2), sunr=.012, focus_on=17.2, fog=.006, fogc=(.97, .96, .92), fogg=.5, fogbox=(-14, -1, -15, 14, 12, 11))
