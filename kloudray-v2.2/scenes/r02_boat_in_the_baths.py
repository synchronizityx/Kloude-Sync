"""PHOTOREAL PS3 TEST. A fishing boat has come to rest in a drained, tiled swimming hall, and the garden is taking over."""
from kloudray2 import *

LOOK = {"style": "photoreal", "preset": "ps3"}


def build(s):
    s.smooth = True; rg = np.random.default_rng(3); M = s.mat; A = np.array
    M("tileW", (.72, .74, .70), rough=.22, f0=.05, tex="tiles", tscale=1.2); M("tileB", (.05, .24, .30), rough=.20, f0=.05, tex="tiles", tscale=1.2); M("tileG", (.16, .36, .28), rough=.22, f0=.05, tex="tiles", tscale=1.2); M("plas", (.62, .56, .42), rough=.9, tex="plaster", tscale=4.5); M("conc", (.44, .42, .38), rough=.85, tex="concrete", tscale=3)
    M("steelp", (.14, .22, .20), rough=.5, tex="paint", tscale=1.6); M("chrome", (.7, .7, .7), rough=.18, metal=1, tex="metal", tscale=.8); M("hullW", (.66, .64, .58), rough=.55, tex="paint", tscale=2.1); M("hullR", (.34, .055, .035), rough=.6, tex="paint", tscale=1.7); M("hullB", (.05, .15, .26), rough=.5, tex="paint", tscale=1.3); M("deck", (.38, .25, .14), rough=.7, tex="wood", tscale=1.0); M("beam", (.26, .16, .09), rough=.8, tex="wood", tscale=.8)
    M("glass", (.02, .03, .03), rough=.06, f0=.08); M("rope", (.48, .38, .24), rough=.95, tex="cloth", tscale=.15); M("ring", (.75, .16, .03), rough=.5, tex="paint", tscale=.8); M("dirt", (.22, .16, .10), rough=.95, tex="dirt", tscale=1.6); M("leafA", (.10, .24, .03), (.20, .34, .05), rough=.45, trans=.45, scale=3); M("leafB", (.05, .15, .03), (.12, .24, .05), rough=.45, trans=.4, scale=3); M("leafD", (.34, .22, .06), rough=.7, trans=.3); M("stem", (.14, .10, .05), rough=.9); M("water", (.45, .70, .60), rough=.02, f0=.02, scale=2, bump=.008, trans=-.9)
    X0, X1, Z0, Z1, HT = -8.5, 8.5, -24., 8., 8.6; px, pz0, pz1, dp = 5.0, -20., 5., 2.5
    # pool basin, sloping floor, deck round it
    fl = lambda z: -dp + 1.2 * np.clip((z - -4) / 9, 0, 1)
    zs = np.linspace(pz0, pz1, 30)
    for a, b in zip(zs, zs[1:]): s.quad((-px, fl(a), a), (px, fl(a), a), (px, fl(b), b), (-px, fl(b), b), "tileW")
    for x in (-3, 0, 3): [s.quad((x - .16, fl(a) + .004, a), (x + .16, fl(a) + .004, a), (x + .16, fl(b) + .004, b), (x - .16, fl(b) + .004, b), "tileB") for a, b in zip(zs, zs[1:])]
    for e in (-1, 1): s.quad((e * px, 0, pz0), (e * px, -dp - .1, pz0), (e * px, -dp - .1, pz1), (e * px, 0, pz1), "tileW"); s.box((e * (px + .01), -.32, (pz0 + pz1) / 2), (.02, .16, (pz1 - pz0) / 2), "tileB"); s.box((e * (px + .22), .05, (pz0 + pz1) / 2), (.24, .07, (pz1 - pz0) / 2 + .46), "tileB", bev=.03)
    s.quad((-px, 0, pz0), (px, 0, pz0), (px, -dp - .1, pz0), (-px, -dp - .1, pz0), "tileW"); s.quad((-px, 0, pz1), (px, 0, pz1), (px, -dp - .1, pz1), (-px, -dp - .1, pz1), "tileW")
    for z in (pz0 - .22, pz1 + .22): s.box((0, .05, z), (px + .45, .07, .24), "tileB", bev=.03)
    for e in (-1, 1): s.quad((e * px, 0, Z0), (e * X1, 0, Z0), (e * X1, 0, Z1), (e * px, 0, Z1), "tileG")
    s.quad((-px, 0, Z0), (px, 0, Z0), (px, 0, pz0), (-px, 0, pz0), "tileG"); s.quad((-px, 0, pz1), (px, 0, pz1), (px, 0, Z1), (-px, 0, Z1), "tileG"); s.quad((-px, -dp + .07, pz0), (px, -dp + .07, pz0), (px, -dp + .07, -3.3), (-px, -dp + .07, -3.3), "water")
    # walls: tiled dado, peeling plaster above, tall openings at the far end
    for e in (-1, 1): s.box((e * (X1 + .15), 1.1, (Z0 + Z1) / 2), (.15, 1.1, (Z1 - Z0) / 2), "tileG"); s.box((e * (X1 + .2), 5.5, (Z0 + Z1) / 2), (.15, 3.4, (Z1 - Z0) / 2), "plas"); s.box((e * (X1 + .0), 2.25, (Z0 + Z1) / 2), (.10, .07, (Z1 - Z0) / 2), "tileB", bev=.02)
    s.box((0, 4.4, Z1 + .2), (X1 + .3, 4.6, .15), "plas")
    for x, w in ((-7.6, 1.0), (-3.35, .55), (0, .0), (3.35, .55), (7.6, 1.0)):
        if w: s.box((x, 4.3, Z0 - .15), (w, 4.4, .3), "plas")
    s.box((0, 1.0, Z0 - .15), (X1, 1.0, .3), "tileG"); s.box((0, 7.7, Z0 - .15), (X1, 1.0, .3), "plas")
    for x0, x1 in ((-6.6, -3.9), (-2.8, 2.8), (3.9, 6.6)):
        n = max(3, int((x1 - x0) / .65))
        for i in range(n + 1): s.box((x0 + (x1 - x0) * i / n, 4.4, Z0), (.03, 2.4, .05), "steelp")
        for y in (2.9, 3.8, 4.7, 5.6): s.box(((x0 + x1) / 2, y, Z0), ((x1 - x0) / 2, .025, .05), "steelp")
    # columns with a gallery
    for e in (-1, 1):
        for z in np.arange(-22, 8, 5.0): s.box((e * 6.6, 1.75, z), (.26, 1.75, .26), "tileB", bev=.03); s.box((e * 6.6, 3.45, z), (.38, .12, .38), "conc", bev=.03); s.box((e * 6.6, 6.0, z), (.20, 2.4, .20), "steelp", bev=.02)
        s.box((e * 7.55, 3.72, (Z0 + Z1) / 2), (1.2, .16, (Z1 - Z0) / 2), "conc", bev=.02)
        for y in (4.35, 4.85): s.cyl((e * 6.38, y, Z0), (e * 6.38, y, Z1), .028, "steelp", 8)
        for z in np.arange(Z0, Z1, .55): s.cyl((e * 6.38, 3.85, z), (e * 6.38, 4.85, z), .013, "steelp", 6)
    # roof: trusses, purlins, a long skylight with most of its glass gone
    for e in (-1, 1): s.hull(A([(e * 3.0, 10.3 + d, z) for d in (0, .14) for z in (Z0, Z1)] + [(e * (X1 + .4), HT + d, z) for d in (0, .14) for z in (Z0, Z1)]), "conc")
    for z in np.arange(-22, 8, 5.0):
        for e in (-1, 1): s.tube([(0, 10.9, z), (e * 3, 10.2, z), (e * 8.5, 8.5, z)], .09, "steelp", 8); s.tube([(0, 10.9, z), (e * 2.9, 8.5, z), (e * 2.9, 10.2, z), (e * 5.6, 8.5, z), (e * 5.6, 9.35, z)], .045, "steelp", 6)
        s.cyl((-8.5, 8.5, z), (8.5, 8.5, z), .07, "steelp", 8)
    for x in (-3, -2, -1, 0, 1, 2, 3): s.box((x, 10.95 - abs(x) * .22, (Z0 + Z1) / 2), (.035, .06, (Z1 - Z0) / 2), "steelp")
    for z in np.arange(Z0, Z1, 1.25): s.tube([(-3, 10.28, z), (0, 10.95, z), (3, 10.28, z)], .028, "steelp", 5)
    # the boat: clinker hull from cross-sections
    B = s.sub(); L, nT, nS = 4.9, 64, 27; T = np.linspace(-1, 1, nT); S = np.linspace(-1, 1, nS)
    def hull(t, u):   # t along (bow = +1), u across
        w = 1.52 * (1 - np.clip(t, 0, 1) ** 2.4) ** .9 * (1 - .22 * np.clip(-t, 0, 1) ** 2); sh = 1.45 + .55 * np.clip(t, 0, 1) ** 2 + .18 * np.clip(-t, 0, 1) ** 2; k = .02 + .55 * np.clip(t, 0, 1) ** 5
        v = np.abs(u); cl = .018 * ((v * 9) % 1); return A([np.sign(u) * (w * np.sin(v * np.pi / 2) ** .75 + cl * (v > .05)) + 0, k + (sh - k) * (1 - np.cos(v * np.pi / 2)) ** 1.05 * 1.0 + 0, t * L + .35 * np.clip(t, 0, 1) * (1 - (1 - v) ** 2)])
    V = A([[hull(t, u) for u in S] for t in T]); i = np.arange(nT * nS).reshape(nT, nS); f = np.concatenate([np.stack([i[:-1, :-1], i[1:, :-1], i[:-1, 1:]], -1).reshape(-1, 3), np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3)]); P = V.reshape(-1, 3); uu = np.abs(S[(f % nS).min(1)] + 1 / (nS - 1))
    for m, k in (("hullR", uu < .54), ("hullW", (uu >= .54) & (uu < .84)), ("hullB", uu >= .84)): B.mesh(P, f[k], m)
    for e in (0, -1): B.tube(V[:, e] + [0, .03, 0], .055, "beam", 10)
    B.hull(A([V[0, j] for j in range(nS)] + [V[0, j] + [0, 0, -.06] for j in range(nS)]), "hullW"); B.tube([(0, -.10, -L), (0, -.10, L * .6), (0, .2, L * .93), (0, 1.0, L * 1.02), (0, 2.15, L * 1.07)], .075, "beam", 8)
    for a, b in zip(range(0, nT - 6, 1), range(1, nT - 5, 1)): B.quad(V[a, 1] + [0, -.22, 0], V[a, -2] + [0, -.22, 0], V[b, -2] + [0, -.22, 0], V[b, 1] + [0, -.22, 0], "deck")
    B.box((0, 2.05, -1.9), (.86, .85, 1.0), "hullW", bev=.03); B.box((0, 2.97, -1.85), (1.02, .05, 1.2), "hullB", bev=.02)
    for x in (-.45, .45): B.box((x, 2.35, -.89), (.30, .28, .02), "glass"); [B.box((x, 2.35 + g * .30, -.87), (.34, .035, .03), "beam") for g in (-1, 1)]; [B.box((x + g * .32, 2.35, -.87), (.03, .33, .03), "beam") for g in (-1, 1)]
    for e in (-1, 1): [(B.box((e * .865, 2.35, z), (.02, .26, .28), "glass"), B.box((e * .87, 2.64, z), (.03, .03, .32), "beam"), B.box((e * .87, 2.06, z), (.03, .03, .32), "beam")) for z in (-1.45, -2.3)]
    B.cyl((0, 1.3, 1.2), (.05, 5.3, 1.15), .07, "beam", 12); B.cyl((.03, 2.4, 1.2), (.03, 3.2, 3.6), .045, "beam", 10)
    for p in ((1.3, 1.45, .2), (-1.3, 1.45, .2), (0, 2.2, 5.0), (0, 3.0, -2.2)): B.cyl((.05, 5.15, 1.15), p, .011, "rope", 5)
    B.lathe([(.28, -.05), (.34, -.02), (.34, .04), (.28, .07), (.22, .04), (.22, -.02), (.28, -.05)], (.895, 1.75, -1.1), "ring", 28, axis=(1, 0, 0))
    for j in range(5): a = np.linspace(0, 6.283, 26); r = .34 - j * .02; B.tube(np.stack([.35 + r * np.cos(a), a * 0 + 1.40 + j * .05, 2.4 + r * np.sin(a)], 1), .028, "rope", 7, cap=False)
    R = rot("y", 24) @ rot("z", -11) @ rot("x", -3); bp = A([.5, -2.28, -7.6]); s.add(B.merge(), bp, R=R)
    for z, e in ((-9.8, 1), (-5.2, 1), (-7.5, -1)): s.tube([(bp[0] + e * 2.9, -2.35, z), (bp[0] + e * 1.35, -1.25, z + .2)], .085, "beam", 8)
    # pool ladders, starting blocks, fallen ladder bits
    for e, z in ((1, 1.5), (-1, 1.5), (1, -16)):
        for d in (-.27, .27): s.tube([(e * (px + .55), .1, z + d), (e * (px + .5), .85, z + d), (e * (px + .15), .98, z + d), (e * (px - .12), .8, z + d), (e * (px - .12), -1.5, z + d)], .026, "chrome", 10)
        for y in (-.2, -.55, -.9, -1.25): s.box((e * (px - .12), y, z), (.045, .012, .27), "chrome")
    for x in (-3.9, -1.5, 1.5, 3.9): s.hull(A([(x + g * .30, y, z) for g in (-1, 1) for y, z in ((0.1, pz0 - .75), (.62, pz0 - .75), (.50, pz0 - .1), (.1, pz0 - .1))]), "conc")
    # soil drifts and plants
    def clump(c, n, L, mats=("leafA", "leafB"), w=.10, lift=(.7, 1.3), dr=.8):
        for i in range(n): leaf(s, mats[int(rg.random() * len(mats))], L=L * rg.uniform(.5, 1.15), W=w * L * rg.uniform(.7, 1.3), lift=rg.uniform(*lift), droop=dr * rg.uniform(.6, 1.2), base=tuple(A(c) + rg.normal(0, .10 * L, 3) * [1, .2, 1]), yaw=rg.uniform(0, 360), n=7)
    for cx, cz, r in ((-3.6, 2.2, 1.9), (2.9, 1.9, 1.5), (-3.8, -5.5, 1.5), (3.9, -12, 1.5), (-.3, 3.6, 1.3)):
        y = fl(cz); terrain(s, lambda X, Z, cx=cx, cz=cz, r=r, y=y: (fl(Z) - .10 + .50 * np.exp(-((X - cx) ** 2 + (Z - cz) ** 2) / r ** 2 * 1.9) * (.6 + .8 * fbA((X * 1.5).astype(np.float32), X * 0 + cx, (Z * 1.5).astype(np.float32), 4))).astype(np.float32), cx - r * 1.3, cx + r * 1.3, cz - r * 1.3, cz + r * 1.3, 70, 70, "dirt")
        for k in range(11): a, d = rg.uniform(0, 6.3), r * .75 * rg.random() ** .6; clump((cx + d * np.cos(a), y + .25, cz + d * np.sin(a)), 15, rg.uniform(.45, 1.15))
    for k in range(3): o = s.sub(); [frond(o, "leafA", "stem", rg, L=1.5, pairs=13, lw=.045, ll=.36, lift=rg.uniform(.8, 1.3)) if 0 else None for _ in range(1)] if 0 else None
    for e in (-1, 1):   # creepers spilling from the gallery
        for z in np.arange(Z0 + 1, Z1 - 1, .42):
            if fbA(np.array([z * .35 + e * 9], np.float32), np.zeros(1, np.float32), np.zeros(1, np.float32), 3)[0] < .47: continue
            l = rg.uniform(.5, 2.3); x = e * 6.34; P = A([(x - e * .06 * np.sin(q * 5), 4.0 - q * l, z + .10 * np.sin(q * 7 + z)) for q in np.linspace(0, 1, 9)]); s.tube(P, .010, "stem", 4)
            for p in P: [leaf(s, "leafB" if rg.random() < .5 else "leafA", L=rg.uniform(.12, .24), W=.055, lift=-.2, droop=.6, base=tuple(p), yaw=rg.uniform(0, 360), n=5) for _ in range(6)]
    for i in range(520):   # dead leaves
        x, z = rg.uniform(-8, 8), rg.uniform(-20, 7.5); y = fl(z) + .015 if abs(x) < px and pz0 < z < pz1 else .012; leaf(s, "leafD", L=rg.uniform(.07, .15), W=.035, lift=.25, droop=.35, base=(x, y, z), yaw=rg.uniform(0, 360), n=4)
    for k in range(60): p = bp + R @ A([rg.uniform(-.9, .9), 1.42, rg.uniform(1.4, 3.9)]); clump(p, 7, rg.uniform(.25, .6))
    sun = nz((.50, .80, -.10)); E, D = sky((1.5, 1.45, 1.35), (.75, .98, 1.30), sun, glow_amt=.3, cloud=.5)
    return dict(cam=(-4.3, 1.55, 6.9), tgt=(.75, .25, -7.2), fov=58, env=E * 1.6, envcam=.9, portal=((-3.1, 10.9, Z0), (6.2, 0, 0), (0, 0, Z1 - Z0)), sun=tuple(sun), sunc=(24, 20.5, 15.5), sunr=.010, depth=7, fog=.0095, fogc=(.96, .96, .94), fogg=.35, fogbox=(-8.5, -2.6, -24, 8.5, 10.9, 8), aosz=.6)
