"""PHOTOREAL PRO TEST. A glassblower who has only ever made one thing: lamps shaped like jellyfish."""
from kloudray2 import *

LOOK = {"style": "photoreal-pro", "levers": {"grade": "film", "contrast": 1.18}}


def build(s):
    s.smooth = True; rg = np.random.default_rng(12); M = s.mat; A = np.array
    M("brick", (.34, .15, .10), rough=.85, tex="brick", tscale=1.25); M("conc", (.24, .23, .215), rough=.55, tex="concrete", tscale=2.2); M("wood", (.34, .19, .095), rough=.5, tex="wood", tscale=.85); M("woodd", (.15, .085, .05), rough=.6, tex="wood", tscale=.7); M("iron", (.11, .11, .115), rough=.42, metal=1, tex="metal", tscale=.6); M("rust", (.3, .15, .08), rough=.7, tex="rust", tscale=.7); M("paint", (.10, .20, .20), rough=.45, tex="paint", tscale=1.1); M("brass", (.78, .52, .2), rough=.28, metal=1, tex="metal", tscale=.5); M("leather", (.22, .10, .05), rough=.55, tex="cloth", tscale=.35); M("paper", (.72, .66, .52), rough=.9); M("dark", (.015, .015, .016), rough=.7); M("cord", (.02, .02, .022), rough=.7)
    G = {"gA": (.45, .90, .95), "gP": (.96, .50, .66), "gV": (.66, .52, .97), "gG": (.55, .95, .66), "gY": (.99, .78, .36), "gC": (.93, .97, .97)}
    for n, c in G.items(): M(n, c, ior=1.5, coat=9)
    M("bulb", (0, 0, 0), e=(210, 118, 44)); M("bulbc", (0, 0, 0), e=(75, 140, 180)); M("fire", (0, 0, 0), e=(85, 26, 4.2)); M("hot", (0, 0, 0), e=(38, 11, 1.8)); M("win", (0, 0, 0), e=(.75, 1.15, 1.9))
    X, Z, H = 4.4, -4.6, 3.9
    s.box((0, -.05, 0), (6, .05, 7), "conc"); s.box((0, H / 2, Z - .1), (X + .3, H / 2, .1), "brick"); [s.box((e * (X + .1), H / 2, 0), (.1, H / 2, 7), "brick") for e in (-1, 1)]; s.box((0, H + .05, 0), (X + .3, .05, 7), "woodd"); [s.box((0, H - .12, z), (X, .12, .09), "woodd", bev=.015) for z in np.arange(-4, 6, 1.5)]
    for i in range(5):   # tall factory window at the back left
        for j in range(5): s.box((-2.9 + i * .50, 1.62 + j * .44, Z + .03), (.235, .205, .01), "win")
    [s.box((-2.9 + (i - .5) * .5, 2.5, Z + .05), (.016, 1.12, .03), "iron") for i in range(6)]; [s.box((-1.9, 1.62 + (j - .5) * .44, Z + .05), (1.27, .016, .03), "iron") for j in range(6)]; s.box((-1.9, 1.32, Z + .12), (1.42, .05, .16), "conc", bev=.01)
    def jelly(c, r, g, tall=.95, n=9, lit="bulb", L=1.0, cord=True, tilt=(0, 0)):
        o = s.sub(); th = .035 * r + .006; t = np.linspace(0, 1, 15); R = lambda q: r * np.sin(np.minimum(q * 1.72, 1.9)) * (1 + .05 * q ** 6); Y = lambda q: r * tall * np.cos(q * 1.5) - .05 * r
        pr = [(R(q), Y(q)) for q in t] + [(r * 1.06, -.12 * r), (r * .93, -.15 * r)] + [(max(0, R(q) - th), Y(q) - th) for q in t[::-1]]; o.lathe(pr, (0, 0, 0), g, 46)
        for k in range(12): a = k * 6.2832 / 12; ball(o, (r * 1.02 * np.cos(a), -.13 * r, r * 1.02 * np.sin(a)), .055 * r + .003, g, 10)
        for k in range(n):   # trailing arms: some thin rods, some ruffled
            a = k * 6.2832 / n + .3; l = L * r * rg.uniform(2.2, 3.9); q = np.linspace(0, 1, 26); w = .16 * r * (q + .15); rr = .58 * r * (1 - .35 * q) * (1 if k % 2 else .55); p = np.stack([rr * np.cos(a) + w * np.sin(q * 11 + k), -.05 * r - l * q, rr * np.sin(a) + w * np.cos(q * 9 + 2 * k)], 1); o.tube(p, r * (.045 if k % 2 else .075) * (1 - .78 * q) + .002, g if k % 2 else "gC", 9); k % 2 and ball(o, p[-1], r * .045, g, 9)
        lit and ball(o, (0, .22 * r, 0), (.13 * r, .19 * r, .13 * r), lit, 16); o.lathe([(0, .0), (.10 * r, 0), (.12 * r, .1 * r), (.05 * r, .2 * r), (.02, .26 * r)], (0, r * tall - .05 * r, 0), "brass", 16); lit and o.cyl((0, r * tall, 0), (0, .36 * r, 0), .03 * r, "brass", 8)
        s.add(o.merge(), c, R=rot("z", tilt[0]) @ rot("x", tilt[1])); cord and s.cyl((c[0], c[1] + r * tall, c[2]), (c[0], H, c[2]), .007, "cord", 6)
    for c, r, g, lit, L in (((-.25, 2.35, -.1), .40, "gA", "bulb", 1.0), ((1.32, 2.72, -1.0), .33, "gP", "bulb", .9), ((-1.55, 2.78, -1.3), .30, "gV", "bulbc", 1.0), ((.55, 3.02, -2.3), .26, "gY", "bulb", .8), ((2.45, 2.35, -2.2), .36, "gG", "bulb", .9), ((-2.7, 2.45, .1), .30, "gP", "bulb", .9), ((-.75, 3.05, -3.0), .24, "gA", "bulb", .8), ((3.15, 2.95, -.2), .28, "gV", "bulbc", .9)): jelly(c, r, g, lit=lit, L=L)
    # bench with a finished piece, tools and offcuts
    s.box((.15, .86, .35), (1.75, .045, .52), "wood", bev=.008); [s.box((.15 + e * 1.55, .42, .35 + z), (.055, .42, .055), "woodd", bev=.005) for e in (-1, 1) for z in (-.38, .38)]; s.box((.15, .22, .35), (1.55, .025, .42), "woodd"); s.box((.15, .74, .84), (1.6, .08, .02), "woodd")
    jelly((.72, 1.33, .42), .20, "gC", lit=None, L=.55, cord=False, tilt=(0, 0)); s.lathe([(.14, 0), (.14, .015), (.012, .03), (.012, .62)], (.72, .905, .16), "iron", 20); s.tube([(.72, 1.52, .16), (.72, 1.58, .22), (.72, 1.55, .42)], .010, "iron", 8)
    s.tube([(-1.35, .935, .28), (.15, .935, .62)], .013, "iron", 10); ball(s, (.20, .955, .632), (.075, .055, .055), "hot", 18); s.tube([(.12, .935, .613), (.17, .94, .625)], [.014, .03], "hot", 10)
    [s.tube([(-.95 + .28 * k, .915, .62), (-.86 + .28 * k, .915, .40), (-.90 + .28 * k, .915, .12)], [.009, .012, .006], "iron", 8) for k in (0, .16)]; s.tube([(-.52, .915, .66), (-.47, .93, .4), (-.50, .915, .16)], [.02, .013, .010], "wood", 9); s.box((-1.15, .925, .05), (.20, .010, .15), "leather", rot("y", 20), bev=.005); s.box((1.45, .912, .48), (.16, .004, .22), "paper", rot("y", -14)); s.box((1.42, .918, .46), (.15, .004, .21), "paper", rot("y", -4)); [s.tube([(1.42 + .07 * np.cos(q) * k, .924, .44 + .05 * np.sin(q) * k) for q in np.linspace(3.1, 6.3, 12)], .0022, "dark", 4) for k in (1, .6)]
    for k in range(16): p = A([rg.uniform(-.3, 1.6), .912, rg.uniform(.0, .72)]); s.hull(p + rg.uniform(-.022, .022, (6, 3)) * [1, .5, 1] + [0, .008, 0], list(G)[k % 6])
    s.lathe([(0, 0), (.055, 0), (.06, .11), (.05, .115), (.048, .01), (0, .01)], (1.0, .905, .72), "paint", 20); [s.tube([(1.0 + .02 * k, .93, .72), (1.0 + .045 * k, 1.12, .70 + .02 * k)], .005, "wood", 6) for k in (-1, 0, 1)]
    # shelves of coloured stock, furnace, barrel, blowpipes
    for y in (1.15, 1.72, 2.29):
        s.box((1.75, y, Z + .22), (1.35, .022, .17), "wood", bev=.004); [s.box((1.75 + e * 1.2, y - .09, Z + .14), (.015, .09, .10), "iron") for e in (-1, 1)]; x = .55
        while x < 2.95: r, h = rg.uniform(.045, .085), rg.uniform(.16, .40); g = list(G)[rg.integers(6)]; s.lathe([(0, 0), (r, 0), (r, h * .6), (r * .4, h * .78), (r * .4, h), (r * .4 - .007, h), (r * .4 - .007, h * .76), (r - .009, h * .58), (r - .009, .012), (0, .012)], (x + r, y + .023, Z + rg.uniform(.16, .27)), g, 22); x += 2 * r + rg.uniform(.02, .10)
    f = A([-3.25, 0, -2.3]); s.box(f + [0, .95, 0], (.72, .95, .72), "brick", bev=.02); s.lathe([(.66, 1.9), (.62, 2.1), (.45, 2.3), (.20, 2.42), (.17, H)], f, "rust", 28); R = rot("y", 38); d = R @ A([0, 0, 1.0]); s.box(f + [.0, 1.08, .74], (.34, .30, .05), "rust", bev=.01); s.lathe([(0, .0), (.19, 0), (.19, -.1)], f + [0, 1.08, .80], "fire", 26, axis=(0, 0, 1)); s.lathe([(.18, .0), (.18, .06), (.25, .06), (.26, 0)], f + [0, 1.08, .79], "iron", 26, axis=(0, 0, 1)); [s.box(f + [0, y, .735], (.68, .03, .02), "rust") for y in (.35, 1.65)]
    o = s.sub(); o.lathe([(0, 0), (.24, 0), (.275, .2), (.285, .4), (.27, .62), (.24, .78), (.225, .78), (.25, .6), (.25, .1)], (0, 0, 0), "woodd", 30); [o.lathe([(r, y - .025), (r + .006, y), (r, y + .025)], (0, 0, 0), "rust", 30) for y, r in ((.14, .268), (.62, .274))]; s.add(o, (-2.0, 0, -1.9)); [s.cyl((-2.0 + .1 * np.cos(k), .1, -1.9 + .1 * np.sin(k)), (-2.0 + .24 * np.cos(k), 1.5 + .1 * np.sin(3 * k), -1.9 + .2 * np.sin(k)), .011, "iron", 8) for k in range(6)]
    for p, yw in (((3.3, 0, .6), 12), ((3.45, .5, .55), -8), ((3.25, 0, -.35), 30)): c = A(p) + [0, .25, 0]; [s.box(c + [0, -.22 + .11 * j, e * .22], (.30, .045, .012), "wood", rot("y", yw), bev=.003) for j in range(5) for e in (-1, 1)] if yw == 0 else s.box(c, (.28, .24, .22), "wood", rot("y", yw), bev=.01)
    s.lathe([(.16, .46), (.17, .48), (.17, .52), (0, .53)], (-.95, 0, 1.35), "wood", 24); [s.tube([(-.95 + .12 * np.cos(q), .46, 1.35 + .12 * np.sin(q)), (-.95 + .19 * np.cos(q), 0, 1.35 + .19 * np.sin(q))], .014, "iron", 7) for q in (.6, 2.2, 3.7, 5.3)]
    E = np.zeros((32, 64, 3), np.float32) + A([.012, .016, .024], np.float32)
    return dict(cam=(.55, 1.52, 3.85), tgt=(-.02, 1.62, -.6), fov=52, env=E, sun=(-.3, .7, .6), sunc=(0, 0, 0), fog=.006, fogc=(.95, .95, .95), fogg=.3, fogbox=(-4.4, 0, -4.6, 4.4, 3.9, 3.6), focus_on=3.75, depth=9, clamp=4, aosz=.4)
