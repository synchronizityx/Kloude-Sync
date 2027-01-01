"""PHOTOREAL INDIE TEST. A seafront organ that the tide plays: rusting pipes as tall as houses, fed by ducts from the sea."""
from kloudray2 import *

LOOK = {"style": "photoreal", "preset": "indie", "levers": {"bright": 0.92}}


def build(s):
    s.smooth = True; rg = np.random.default_rng(5); M = s.mat; A = np.array
    M("pave", (.40, .37, .33), rough=.55, tex="flagstone", tscale=3.2, tbump=1.0); M("conc", (.48, .46, .42), rough=.8, tex="concrete", tscale=3.4); M("concd", (.30, .29, .27), rough=.8, tex="concrete", tscale=2.3)
    M("pipeA", (.10, .30, .30), rough=.38, tex="paint", tscale=2.6); M("pipeB", (.62, .54, .38), rough=.40, tex="paint", tscale=2.9); M("rust", (.4, .2, .1), rough=.75, tex="rust", tscale=2.0); M("steel", (.50, .50, .50), rough=.35, metal=1, tex="metal", tscale=1.5)
    M("iron", (.05, .055, .06), rough=.45, tex="paint", tscale=1.2); M("wood", (.36, .22, .12), rough=.6, tex="wood", tscale=1.1); M("dark", (.012, .012, .014), rough=.9); M("weed", (.05, .09, .02), (.12, .15, .03), rough=.5, trans=.3); M("foam", (.75, .78, .78), rough=.9)
    M("water", (.50, .78, .76), rough=.02, f0=.02, scale=.9, bump=.016, trans=-.55); M("sea", (.018, .055, .070), rough=.10, f0=.03, scale=.55, bump=.05); M("rockm", (.20, .18, .165), rough=.7, tex="rock", tscale=3); M("lamp", (0, 0, 0), e=(26, 15, 6)); M("brass", (.75, .50, .18), rough=.3, metal=1, tex="metal", tscale=.9)
    # promenade with shallow puddles, sea wall, sea
    H = lambda X, Z: (.060 * (fbA((X * .32).astype(np.float32), X * 0, (Z * .32).astype(np.float32), 4) - .5) + .012 * np.sin(X * .7)).astype(np.float32)
    terrain(s, H, -5.0, 16, -70, 16, 260, 700, "pave"); s.quad((-5, -.006, 16), (16, -.006, 16), (16, -.006, -70), (-5, -.006, -70), "water")
    s.quad((-5, -.075, 16), (16, -.075, 16), (16, -.075, -70), (-5, -.075, -70), "pave")
    for i in range(44):
        z = 15 - i * 2; s.box((-5.35, .02, z), (.42, .14, .985), "conc", bev=.03); s.box((-5.5, -2.0, z), (.35, 1.95, .99), "concd", bev=.02)
        s.cyl((-5.4, .1, z), (-5.4, 1.12, z), .045, "iron", 10); ball(s, (-5.4, 1.17, z), .075, "iron", 14)
    for y in (.45, .80, 1.10): s.cyl((-5.4, y, 16), (-5.4, y, -72), .026, "iron", 8)
    W = lambda X, Z: (-2.15 + .30 * np.sin(X * .33 + .7 * np.sin(Z * .12)) * np.sin(Z * .10 + 1) + .5 * (fbA((X * .22).astype(np.float32), X * 0 + 3, (Z * .36).astype(np.float32), 5) - .5)).astype(np.float32)
    terrain(s, W, -90, -5.4, -150, 18, 420, 620, "sea"); s.quad((-900, -2.3, 20), (-5.4, -2.3, 20), (-5.4, -2.3, -1500), (-900, -2.3, -1500), "sea")
    for i in range(26): z = 12 - i * 2.6 + rg.uniform(-1, 1); o = s.sub(); rock(o, "rockm", i, rg.uniform(.6, 1.2), .12, .6); s.add(o, (-6.4 - rg.uniform(0, 1.6), -2.2, z), yaw=rg.uniform(0, 360))
    # the organ: stepped plinth, wind chest, pipes in a long double wave
    for y, x0, h in ((.22, 4.3, .24), (.66, 4.9, .22), (1.35, 5.5, .50)):
        for i in range(12): s.box(((x0 + 15) / 2, y, 1.5 - i * 3.5), ((15 - x0) / 2, h, 1.735), "conc", bev=.03)
    s.cyl((7.0, 2.55, 3.6), (7.0, 2.55, -40), .78, "pipeA", 40); 
    for i in range(13):
        z = 3.4 - i * 3.4; s.lathe([(.78, -.10), (.98, -.10), (.98, .10), (.78, .10)], (7.0, 2.55, z), "rust", 40, axis=(0, 0, 1)); s.box((7.0, 1.95, z + .9), (.55, .24, .22), "concd", bev=.03)
        for a in range(0, 360, 30): q = np.radians(a); ball(s, (7.0 + .89 * np.cos(q), 2.55 + .89 * np.sin(q), z + .11), .045, "steel", 8)
    def pipe(x, z, r, h, m, lean=0.):
        o = s.sub(); y0 = 0; o.lathe([(r * .30, 0), (r * .34, .25), (r, 1.25 + r)], (0, 0, 0), m, 36); b = 1.25 + r
        o.lathe([(r, b), (r, h), (r + .05, h + .01), (r + .05, h + .14), (r - .05, h + .14), (r - .05, h - 1.0)], (0, 0, 0), m, 36); o.lathe([(r - .05, h - .6), (0, h - .6)], (0, 0, 0), "dark", 24)
        o.hull(A([(e * r * .62, y, d) for e in (-1, 1) for y, d in ((b + .10, r * .80), (b + .10, r * 1.06), (b + r * 1.15, r * 1.02), (b + r * 1.15, r * .80))]), "dark"); o.hull(A([(e * r * k, y, d) for e in (-1, 1) for y, d, k in ((b + r * 1.1, r * 1.10, .66), (b + r * 1.15, r * .85, .66), (b + r * 2.6, r * .97, .30), (b + r * 2.6, r * .80, .30))]), m); o.box((0, b + .04, r * .92), (r * .74, .06, r * .24), "steel", bev=.01)
        for e in (-1, 1): o.box((e * r * .72, b + r * .55, r * .84), (.035, r * .62, r * .25), "steel")
        k = b + r * 3
        while k < h - .5: o.lathe([(r, k - .06), (r + .035, k - .05), (r + .035, k + .05), (r, k + .06)], (0, 0, 0), "rust" if rg.random() < .6 else "steel", 36); k += rg.uniform(1.5, 2.3)
        s.add(o.merge(), (x, 2.9, z), R=rot("y", -62) @ rot("z", lean))
    for i in range(21):
        z = 2.5 - i * 1.95; u = i / 20; h = 4.2 + 6.8 * (np.sin(u * 2.0 * np.pi * 1.25 - .9) * .5 + .5) ** 1.1 + .6 * u; r = .26 + .042 * h; pipe(7.0, z, r, h, ("pipeA", "pipeB", "rust", "pipeB")[(i * 7 + i // 3) % 4], rg.normal(0, .5))
        if i % 2 == 0: pipe(8.9, z - .9, r * 1.2, h * 1.35 + 1.5, ("pipeB", "rust", "pipeA")[i % 3], rg.normal(0, .5))
    for k in (3.4, 5.6): s.cyl((7.0, 2.9 + k, 3.4), (7.0, 2.9 + k, -39), .05, "iron", 8)
    # sea ducts crossing overhead and diving into the water
    for z, r, m in ((-7.2, .46, "rust"), (-19, .55, "pipeA"), (-33, .5, "pipeB")):
        P = [(7.0, 2.55, z), (5.2, 2.7, z), (4.4, 3.4, z), (4.2, 4.5, z), (3.4, 5.25, z), (1.0, 5.45, z), (-4.6, 5.45, z), (-6.3, 5.1, z), (-6.9, 4.0, z), (-7.0, 1.0, z), (-7.0, -4, z)]; t = np.linspace(0, 1, 60); p = A(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; from scipy.interpolate import PchipInterpolator as PI
        q = np.stack([PI(d / d[-1], p[:, j])(t) for j in range(3)], 1); s.tube(q, r, m, 28)
        for x in (3.0, -.9, -4.4): s.lathe([(r, -.09), (r + .15, -.09), (r + .15, .09), (r, .09)], (x, 5.45, z), "rust", 32, axis=(1, 0, 0)); [ball(s, (x + .1, 5.45 + (r + .08) * np.cos(a), z + (r + .08) * np.sin(a)), .035, "steel", 8) for a in np.linspace(0, 6.283, 12, endpoint=False)]
        for x in (-4.0,): s.box((x, 2.55, z), (.09, 2.6, .09), "iron"); s.box((x, 5.0 - r * .1, z), (.14, .06, r + .2), "iron")
        for i in range(26): a = rg.uniform(0, 6.283); leaf(s, "weed", L=rg.uniform(.3, .9), W=.06, lift=-.6, droop=.7, base=(-7.0 + r * np.cos(a), rg.uniform(-1.9, -.9), z + r * np.sin(a)), yaw=np.degrees(np.pi / 2 - a))
    # console: a weathered keyboard desk with brass stops, a bench, a street lamp
    o = s.sub(); o.box((0, .55, 0), (1.15, .55, .42), "wood", bev=.02); o.box((0, 1.14, .16), (1.2, .035, .60), "wood", bev=.015); o.box((0, 1.52, -.26), (1.15, .38, .10), "wood", bev=.02); o.box((0, 1.93, -.24), (1.28, .05, .20), "wood", bev=.015)
    for j in range(2):
        o.box((0, 1.20 + j * .11, .42 - j * .20), (.95, .04, .11), "dark")
        for i in range(22): o.box((-.90 + i * .086, 1.245 + j * .11, .43 - j * .20), (.037, .012, .10), "foam", bev=.004)
        for i in range(21):
            if i % 7 not in (2, 6): o.box((-.857 + i * .086, 1.265 + j * .11, .39 - j * .20), (.02, .018, .06), "dark")
    for e in (-1, 1):
        for i in range(8): o.lathe([(0, 0), (.018, 0), (.018, .07), (.045, .08), (.045, .10), (0, .11)], (e * (.42 + .17 * (i % 4)), 1.42 + .20 * (i // 4), -.15), "brass", 14, axis=(0, 0, 1))
    for i in range(7): o.box((-.5 + i * .17, .12, .75), (.05, .025, .34), "iron")
    s.add(o.merge(), (2.9, .03, 3.4), yaw=-58); b = s.sub(); b.box((0, .50, 0), (.55, .035, .20), "wood", bev=.01); [b.box((e * .45, .25, 0), (.03, .25, .17), "iron") for e in (-1, 1)]; s.add(b, (1.95, .03, 4.0), yaw=-58)
    for z in (-3.5, -16, -28.5, -41):
        s.lathe([(.22, 0), (.22, .25), (.12, .40), (.075, .8), (.06, 4.3), (.10, 4.35), (.05, 4.5)], (-4.35, 0, z), "iron", 18); s.lathe([(0, 4.5), (.15, 4.52), (.22, 4.95), (0, 4.98)], (-4.35, 0, z), "lamp", 16); s.lathe([(.27, 4.95), (.10, 5.2), (0, 5.4)], (-4.35, 0, z), "iron", 16)
    for x, z in ((1.6, -9.5), (1.6, -23)):
        for y, d, a in ((.48, 0, 0), (.48, .2, 0), (.78, -.18, 75), (1.0, -.22, 75)): s.box((x + d, y, z), (.085, .022, 1.0), "wood", rot("z", a), bev=.005)
        for e in (-.8, .8): s.box((x, .25, z + e), (.24, .25, .035), "iron")
    q = np.random.default_rng(2)   # far headland
    terrain(s, lambda X, Z: (-4 + 46 * np.exp(-((X + 20) / 130) ** 2) * fbA((X * .010).astype(np.float32), X * 0 + 8, (Z * .010).astype(np.float32), 6)).astype(np.float32), -330, 170, -620, -420, 240, 90, "rockm")
    sun = nz((-.66, .21, -.50)); E, D = sky((.66, .42, .30), (.085, .19, .36), sun, glow=(1.5, .78, .34), glow_amt=.42, tight=8, fall=4.6, cloud=.9, cloud_col=(.72, .47, .40), cover=.43, seed=9)
    return dict(cam=(-1.9, 1.62, 9.2), tgt=(1.55, 3.55, -8), fov=56, env=E, sun=tuple(sun), sunc=(7.0, 4.5, 2.6), sunr=.012, depth=6, fog=.0013, fogc=(.97, .95, .93), fogg=.6, fogbox=(-120, -3, -160, 40, 14, 18), aosz=.7)
