"""PIXEL ENHANCED TEST. A bookshop grown inside a living tree, cut open like a level map, with a cellar down in the roots."""
from kloudray2 import *

LOOK = {"style": "pixel-enhanced", "preset": "vivid", "levers": {"bright": 1.25, "glow": .75, "haze": 0.05}}


def build(s):
    rg = np.random.default_rng(14); M = s.mat; A = np.array
    M("bark", (.23, .11, .07), (.33, .17, .09), rough=.95, scale=1.1, contrast=2.4); M("inner", (.56, .31, .13), (.47, .24, .10), rough=.8, scale=1.6); M("floor", (.42, .19, .08), rough=.6); M("shelf", (.30, .12, .05), rough=.7); M("soil", (.10, .055, .06), (.15, .08, .07), rough=1, scale=1.5); M("moss", (.16, .34, .06), (.24, .42, .08), rough=1, scale=2)
    M("leafA", (.05, .22, .12), rough=1); M("leafB", (.09, .32, .14), rough=1); M("leafC", (.20, .42, .12), rough=1); M("bgA", (.015, .05, .075), rough=1); M("bgB", (.02, .085, .10), rough=1); M("lamp", (0, 0, 0), e=(75, 40, 11)); M("lampg", (0, 0, 0), e=(2.5, 9, 5)); M("fly", (0, 0, 0), e=(5, 9, 2)); M("fire", (0, 0, 0), e=(60, 18, 2.4)); M("win", (0, 0, 0), e=(9, 5.2, 1.5)); M("rug", (.52, .05, .07), rough=.9); M("rug2", (.80, .55, .25), rough=.9); M("chair", (.06, .30, .32), rough=.8); M("iron", (.04, .04, .05), rough=.6); M("paper", (.86, .78, .60), rough=.9); M("stone", (.26, .25, .28), rough=.9)
    B = ["bk%d" % i for i in range(8)]
    for n, c in zip(B, ((.62, .08, .06), (.80, .40, .06), (.06, .28, .40), (.10, .38, .16), (.45, .12, .36), (.82, .68, .40), (.12, .12, .34), (.70, .22, .22))): M(n, c, rough=.6)
    rooms = [(-.1, .9, 3.3, 1.35), (.15, 4.1, 2.9, 1.25), (-.25, 7.1, 2.5, 1.15), (.2, 9.8, 1.9, .95), (-1.9, -2.5, 2.2, .95)]   # x, y centre, half width, half height
    R = lambda y: 3.55 - .16 * y + .0115 * y ** 2 + 2.3 * np.exp(-(y + .5) / 1.1) * (y > -3)
    def tree(X, Y, Z):
        n = fbA((X * .9).astype(np.float32), (Y * .32).astype(np.float32), (Z * .9).astype(np.float32), 4) - .5; a = np.arctan2(Z, X); y = np.clip(Y, -.6, 20)
        d = np.sqrt(X * X + (Z * 1.25) ** 2) - (3.9 - .12 * y + .012 * (y - 4) ** 2 * (y > 4) * .9 + 1.7 * np.exp(-np.maximum(y, 0) / .9) * (.55 + .45 * np.sin(a * 5))) - n * .8
        d = np.maximum(d, np.maximum(-.6 - Y, Y - 12.3))
        for x, yy, w, h in rooms[:4]: q = np.maximum(np.maximum(np.abs(X - x) - w, np.abs(Y - yy) - h), -1.5 - Z); q = smin(-q, -q, .1) * -1; r = np.sqrt(np.maximum(np.abs(X - x) - w + .5, 0) ** 2 + np.maximum(np.abs(Y - yy) - h + .5, 0) ** 2) - .5; d = np.maximum(d, -np.maximum(r, -1.5 - Z))
        return d.astype(np.float32)
    def pick(c):
        k = np.zeros(len(c), int)
        for x, yy, w, h in rooms[:4]: k |= ((np.abs(c[:, 0] - x) < w + .05) & (np.abs(c[:, 1] - yy) < h + .05) & (c[:, 2] > -1.56) & (c[:, 2] < 2.3)).astype(int)
        return k, ["bark", "inner"]
    s.sdf(tree, (-7, -1.2, -5), (7, 12.8, 5), .085, "bark", pick=pick)
    # boughs, canopy as soft masses, hanging lanterns
    for a, b, c in (((-1.5, 10.5, -1), (-5.5, 13.2, -1.2), (-9, 13.6, -1)), ((1.5, 10.8, -1), (5.2, 13.6, -1), (9.4, 13.2, -.6)), ((-2.6, 7.9, 0), (-5.6, 9.4, .4), (-7.8, 9.3, .6)), ((2.3, 8.3, 0), (5.2, 10.0, .2), (7.4, 9.6, .5))): s.tube([a, b, c], [.75, .5, .25], "bark", 10)
    for cx, cy, r, m, z in ((-8.6, 14.2, 2.8, "leafA", -2), (9, 14, 2.9, "leafA", -2), (0, 15.2, 4, "leafA", -2.5), (-4.5, 14.9, 2.8, "leafB", -.6), (4.8, 15.0, 2.9, "leafB", -.6), (-7.9, 9.9, 1.5, "leafB", .5), (7.6, 10.2, 1.5, "leafB", .5), (0, 14.1, 2.4, "leafC", 1.0), (-7.2, 13.3, 1.5, "leafC", 1.0), (7.3, 13.1, 1.5, "leafC", 1.0)):
        o = s.sub()
        for i in range(46): p = nz(rg.normal(0, 1, 3)) * r * rg.uniform(.55, 1); ball(o, (cx + p[0] * 1.15, cy + p[1] * .7, z + p[2] * .6), rg.uniform(.35, .75) * r * .36, m, 9)
        for i in range(70): a = rg.uniform(0, 6.3); leaf(o, m, L=.55, W=.15, base=(cx + r * 1.12 * np.cos(a), cy + r * .68 * np.sin(a), z + rg.uniform(-.3, .8)), yaw=90 * np.sign(np.cos(a)), lift=rg.uniform(-.6, 1.2), droop=.3, fold=0)
        s.add(o.merge(), whole=True)
    for x, y, l, m in ((-7.6, 8.8, 1.4, "lamp"), (-5.9, 12.6, 1.9, "lampg"), (6.1, 9.3, 1.5, "lamp"), (7.9, 12.5, 2.1, "lampg"), (5.0, 13.2, 1.1, "lamp"), (-8.9, 12.9, 1.2, "lamp")): s.cyl((x, y, .8), (x, y - l, .8), .025, "iron", 5); s.lathe([(.10, .2), (.22, .02), (.22, -.03), (.06, -.32), (0, -.33)], (x, y - l, .8), m, 10); s.lathe([(0, .32), (.26, .12), (.24, .05)], (x, y - l, .8), "iron", 10)
    # shelves packed with books
    def shelf(x, y, w, h, rows, z=-1.25, ladder=False):
        s.box((x, y + h / 2, z - .17), (w, h / 2, .03), "shelf")
        for i in range(rows + 1): s.box((x, y + h * i / rows, z), (w, .035, .2), "shelf")
        for e in (-1, 1): s.box((x + e * w, y + h / 2, z), (.04, h / 2, .2), "shelf")
        for i in range(rows):
            u = x - w + .07; b = y + h * i / rows + .035; room = h / rows - .1
            while u < x + w - .1:
                t, l = rg.uniform(.045, .095), room * rg.uniform(.62, .97)
                if rg.random() < .07: u += rg.uniform(.08, .22); continue
                s.box((u + t, b + l / 2, z + .03), (t * .92, l / 2, .13), B[rg.integers(8)], rot("z", rg.normal(0, 1.5))); u += 2 * t
        if ladder: [s.tube([(x + w * .3 + e * .17, y, z + .62), (x + w * .3 + e * .17, y + h * .98, z + .25)], .025, "rug2", 6) for e in (-1, 1)]; [s.box((x + w * .3, y + h * q, z + .62 - .37 * q), (.17, .018, .03), "rug2") for q in np.linspace(.1, .9, 8)]
    def lampd(x, y, z=-.2): s.cyl((x, y + .75, z), (x, y, z), .02, "iron", 5); s.lathe([(.05, .14), (.25, 0), (.23, 0)], (x, y, z), "chair", 12); ball(s, (x, y - .02, z), .10, "lamp", 10)
    for i, (x, y, w, h) in enumerate(rooms[:4]): s.box((x, y - h + .02, -.2), (w * .97, .05, 1.25), "floor")
    x, y, w, h = rooms[0]; b = y - h + .07; shelf(-2.35, b, .78, 2.2, 5); shelf(-.55, b, .85, 2.2, 5, ladder=True); s.box((1.55, b + .42, -.35), (.85, .42, .32), "shelf", bev=.03); s.box((1.55, b + .88, -.35), (.95, .04, .40), "rug2"); [s.box((1.2 + .02 * j, b + .95 + j * .08, -.3), (.2, .035, .14), B[j], rot("y", 12 * j)) for j in range(5)]; s.box((2.0, b + 1.0, -.3), (.14, .09, .12), "brassy" if 0 else "iron"); s.box((2.55, b + .75, -1.3), (.42, .78, .05), "win"); lampd(-1.4, y + .55); lampd(1.5, y + .6); s.lathe([(.8, .0), (.8, .03), (0, .035)], (-.6, b, -.1), "rug", 24); [ball(s, (2.9, b + .1 + .17 * j, .5), (.24 - .03 * j, .10, .2), B[(j * 3) % 8], 8) for j in range(0)]
    x, y, w, h = rooms[1]; b = y - h + .07; shelf(1.95, b, .95, 2.05, 5, ladder=True); shelf(-2.2, b, .48, 2.05, 5); s.box((-.55, b + .62, -1.3), (.62, .62, .16), "stone"); s.box((-.55, b + .40, -1.12), (.36, .32, .04), "iron"); ball(s, (-.55, b + .25, -1.08), (.24, .20, .06), "fire", 12); s.box((-.55, b + 1.28, -1.2), (.75, .05, .26), "rug2"); s.box((-.55, b + 1.9, -1.35), (.26, .7, .12), "stone"); s.lathe([(.9, 0), (.9, .03), (0, .035)], (-.3, b, .0), "rug2", 24)
    for cx, fl in ((-1.55, 1), (.75, -1)): s.box((cx, b + .30, -.1), (.30, .16, .32), "chair", bev=.06); s.box((cx - fl * .28, b + .68, -.1), (.10, .44, .32), "chair", bev=.06); s.box((cx, b + .5, .22), (.30, .10, .07), "chair", bev=.04)
    lampd(.4, y + .62)
    x, y, w, h = rooms[2]; b = y - h + .07; shelf(-1.8, b, .75, 1.9, 4); shelf(1.5, b, .6, 1.9, 4); s.lathe([(0, 0), (.48, 0), (.48, .04), (0, .05)], (-.15, y + .15, -1.45), "win", 24, axis=(0, 0, 1)); s.lathe([(.47, 0), (.47, .12), (.58, .12), (.6, 0)], (-.15, y + .15, -1.47), "shelf", 24, axis=(0, 0, 1)); s.box((-.15, y + .15, -1.38), (.48, .025, .02), "shelf"); s.box((-.15, y + .15, -1.38), (.025, .48, .02), "shelf"); s.box((-.1, b + .36, -.6), (.55, .03, .3), "rug2"); [s.cyl((-.1 + e * .45, b, -.6), (-.1 + e * .45, b + .36, -.6), .03, "shelf", 6) for e in (-1, 1)]; [s.box((-.35 + j * .24, b + .42, -.55), (.10, .03, .12), B[j + 2], rot("y", 25 * j)) for j in range(3)]; lampd(.55, y + .6)
    x, y, w, h = rooms[3]; b = y - h + .07; shelf(1.05, b, .65, 1.5, 4); s.box((-.75, b + .22, -.5), (.72, .10, .34), "shelf", bev=.02); s.box((-.75, b + .36, -.5), (.70, .09, .32), "paper", bev=.05); s.box((-.45, b + .42, -.48), (.42, .09, .34), "rug", bev=.05); ball(s, (-1.25, b + .5, -.5), (.18, .10, .24), "paper", 12); lampd(-.2, y + .55)
    for (x0, y0), (x1, y1) in (((2.3, 2.2), (2.3, 2.9)), ((-1.6, 5.3), (-1.6, 6.0)), ((.9, 8.2), (.9, 8.9))): [s.box((x0, y, .3), (.22, .03, .05), "rug2") for y in np.linspace(y0 - 1.9, y1 + .4, 11)]; [s.cyl((x0 + e * .24, y0 - 2.0, .3), (x0 + e * .24, y1 + .6, .3), .035, "shelf", 6) for e in (-1, 1)]
    # ground cut away, cellar between the roots
    def dirt(X, Y, Z):
        top = -.55 + .22 * np.sin(X * .6 + 1) * np.clip(np.abs(X) / 4 - .6, 0, 1); d = Y - top; cx, cy, w, h = rooms[4]; r = np.sqrt(np.maximum(np.abs(X - cx) - w + .6, 0) ** 2 + np.maximum(np.abs(Y - cy) - h + .6, 0) ** 2) - .6; n = fbA((X * .8).astype(np.float32), (Y * .8).astype(np.float32), (Z * .8).astype(np.float32), 3) - .5
        return np.maximum(np.maximum(d + n * .15, Z - 1.9 - n * .5), -np.maximum(r, -1.2 - Z)).astype(np.float32)
    s.sdf(dirt, (-21, -6.4, -4), (21, .8, 2.4), .12, "soil", pick=lambda c: ((c[:, 1] > -.84 + .22 * np.sin(c[:, 0] * .6 + 1) * np.clip(np.abs(c[:, 0]) / 4 - .6, 0, 1)).astype(int), ["soil", "moss"]))
    for i in range(15): x = rg.uniform(-9, 9); t = np.linspace(0, 1, 9); s.tube(np.stack([x + np.sign(x) * t * rg.uniform(.5, 2.5) + .2 * np.sin(t * 8 + i), -.4 - t * rg.uniform(1.5, 4), 2.0 + .1 * t], 1), .17 * (1 - t * .8), "bark", 7)
    for i in range(30): ball(s, (rg.uniform(-16, 16), rg.uniform(-4.9, -1.2), 1.95), (rg.uniform(.15, .4), rg.uniform(.10, .25), .15), "stone", 10)
    cx, cy, w, h = rooms[4]; b = cy - h + .05; s.box((cx, b, .2), (w * .95, .05, 1.3), "stone"); shelf(cx - 1.2, b + .05, .7, 1.45, 3, z=-.8)
    for i in range(3): s.lathe([(0, -.4), (.30, -.4), (.38, 0), (.30, .4), (0, .4)], (cx + .1 + i * .72, b + .42, -.4), "floor", 16, axis=(0, 0, 1)); s.lathe([(.385, -.05), (.395, 0), (.385, .05)], (cx + .1 + i * .72, b + .42, -.4), "iron", 16, axis=(0, 0, 1))
    lampd(cx + .5, cy + .45, .3)
    for i in range(90): x = rg.uniform(-12, 12); y = -.5 + .22 * np.sin(x * .6 + 1) * np.clip(abs(x) / 4 - .6, 0, 1); abs(x) > 4.4 and leaf(s, "leafC" if i % 3 else "leafB", L=rg.uniform(.3, .8), W=.06, lift=1.3, droop=.5, base=(x, y - .1, rg.uniform(.6, 1.9)), yaw=rg.choice([-90, 90]) + rg.normal(0, 25), fold=.1)
    for x, h in ((-5.3, .9), (-6.0, .55), (5.6, 1.1), (6.3, .7), (9.4, .8), (-10, 1.0)): y = -.5 + .22 * np.sin(x * .6 + 1); s.tube([(x, y - .1, 1.2), (x + .05, y + h, 1.2)], [.10, .07], "paper", 8); s.lathe([(0, h * .42), (.22 * h + .1, h * .22), (.42 * h + .1, 0), (.1, .02)], (x + .05, y + h - .08, 1.2), "lampg" if h < .8 else "rug", 16)
    for z, m, n in ((-9, "bgB", 9), (-15, "bgA", 13)):   # night forest behind
        for i in range(n): x = (i - n / 2 + .5) * 4.6 + rg.normal(0, .8); s.tube([(x, -2, z), (x + rg.normal(0, .5), 8, z), (x + rg.normal(0, 1), 17, z)], [.9, .5, .3], m, 8); [s.tube([(x, y, z), (x + e * 2.2, y + 1.4, z)], [.22, .05], m, 6) for y, e in ((7, 1), (9.5, -1), (11.5, 1))]
        o = s.sub(); [ball(o, (rg.uniform(-30, 30), 15.5 + rg.normal(0, 1.5), z), rg.uniform(1, 2.2), m, 8) for _ in range(40)]; [ball(o, (rg.uniform(-30, 30), -.2 + rg.normal(0, .4), z), (rg.uniform(1, 2.5), rg.uniform(.6, 1.6), .5), m, 8) for _ in range(40)]; s.add(o.merge(), whole=True)
    for i in range(60): ball(s, (rg.uniform(-13, 13), rg.uniform(.3, 12), rg.uniform(-6, 2.5)), .045, "fly", 6)
    D = directions(); E = (A([.006, .022, .045]) + A([.012, .065, .085]) * np.exp(-((D[..., 1:2] - .0) / .22) ** 2)).astype(np.float32)
    return dict(cam=(0, 6.3, 40), tgt=(0, 5.55, 0), fov=25, ortho=19.2, env=E, sun=(-.4, .8, .6), sunc=(.30, .44, .62), sunr=.05)
