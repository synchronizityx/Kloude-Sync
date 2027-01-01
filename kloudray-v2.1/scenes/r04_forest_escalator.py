"""PHOTOREAL PRO TEST. An escalator climbs through an old forest. It is still plugged in, and still running."""
from kloudray2 import *

LOOK = {"style": "photoreal-pro", "levers": {"grade": "green", "contrast": 1.38, "bright": 0.82, "color": 1.12}}


def build(s):
    s.smooth = True; rg = np.random.default_rng(31); M = s.mat; A = np.array
    M("floor", (.155, .115, .065), rough=.95, tex="dirt", tscale=1.7); M("moss", (.115, .19, .035), rough=.95, tex="grass", tscale=.55, tbump=.8); M("bark", (.235, .145, .095), rough=.9, tex="bark", tscale=1.5, tbump=2.4); M("barkm", (.17, .165, .07), rough=.95, tex="bark", tscale=1.5, tbump=2.4)
    M("steel", (.56, .56, .55), rough=.30, metal=1, tex="metal", tscale=.9, tbump=.5); M("step", (.30, .30, .31), rough=.42, metal=1, tex="metal", tscale=.5, tbump=.7); M("rubber", (.022, .022, .024), rough=.42); M("yel", (.72, .46, .04), rough=.5, tex="paint", tscale=.7); M("panel", (.44, .45, .43), rough=.35, tex="paint", tscale=2.6); M("dark", (.02, .02, .022), rough=.6)
    M("glass", (.72, .92, .84), ior=1.5, coat=.55); M("strip", (0, 0, 0), e=(15, 11.5, 7)); M("grn", (0, 0, 0), e=(.5, 7, 2.2)); M("leafA", (.055, .15, .02), (.11, .24, .035), rough=.42, trans=.42, scale=5); M("leafB", (.035, .10, .02), (.075, .17, .03), rough=.42, trans=.38, scale=5); M("litter", (.30, .15, .05), (.20, .09, .03), rough=.8, trans=.2, scale=4); M("stem", (.12, .09, .035), rough=.8); M("canopy", (.05, .12, .02), (.09, .19, .03), rough=.6, trans=.5, scale=1); M("mush", (.62, .46, .28), rough=.5, sss=.01)
    slope = np.tan(np.radians(30)); z0, z1 = 3.2, -9.2; ey = lambda z: np.clip((z0 - z) * slope, 0, (z0 - z1) * slope)
    G = lambda X, Z: (.9 * (fbA((X * .16).astype(np.float32), X * 0, (Z * .16).astype(np.float32), 5) - .5) * np.clip(np.abs(X) / 3 - .25, 0, 1) + .16 * (fbA((X * 1.3).astype(np.float32), X * 0 + 4, (Z * 1.3).astype(np.float32), 4) - .5) + np.clip((-Z - .5) * .36, 0, 9) * (.55 + .45 * np.clip(np.abs(X) / 2.2, 0, 1)) + .05 * np.abs(X)).astype(np.float32)
    terrain(s, G, -26, 26, -40, 11, 520, 520, "floor", pick=lambda x, y, z, k: ((fbA((x * .55).astype(np.float32), (x * 0 + 2).astype(np.float32), (z * .55).astype(np.float32), 4) > .49).astype(int), ["floor", "moss"]))
    # escalator body: truss, steps with grooved treads, glass balustrades, handrails, lights under the edges
    for e in (-1, 1):
        x = e * .86
        prof = [(6.0, .02), (z0 + .5, .02), (z0, .05), (z1, ey(z1) + .05), (z1 - 2.6, ey(z1) + .05)]
        for (za, ya), (zb, yb) in zip(prof, prof[1:]): s.hull(A([(x + d, y + g, z) for d in (-.13, .13) for z, y in ((za, ya), (zb, yb)) for g in (-.85, .24)]), "panel"); s.hull(A([(x + d, y + g, z) for d in (-.145, .145) for z, y in ((za, ya), (zb, yb)) for g in (.24, .275)]), "steel"); s.hull(A([(x - e * .135 + d, y + g, z) for d in (-.008, .008) for z, y in ((za, ya), (zb, yb)) for g in (.12, .15)]), "strip")
        n = 9; Z = np.linspace(z0 + .3, z1 - .3, n + 1)
        for za, zb in zip(Z, Z[1:]): za, zb = za - .03, zb + .03; s.hull(A([(x + d, ey(z) + .05 + g, z) for d in (-.006, .006) for z in (za, zb) for g in (.28, .92)]), "glass"); s.cyl((x, ey(zb) + .30, zb - .03), (x, ey(zb) + .98, zb - .03), .014, "steel", 8)
        t = [(6.05, .55), (6.18, .78), (6.05, 1.02), (5.6, 1.06), (z0 + .5, 1.06), (z0 - .1, 1.12), (z1 + .2, ey(z1) + .96), (z1 - .5, ey(z1) + 1.06), (z1 - 2.6, ey(z1) + 1.06)]; s.tube([(x, y, z) for z, y in t], .048, "rubber", 14); s.tube([(x, y - .055, z) for z, y in t[2:]], .025, "steel", 8); s.hull(A([(x + d, y, z) for d in (-.05, .05) for z, y in ((6.0, .05), (6.12, .8), (5.5, .98), (4.3, .98), (4.3, .05))]), "panel"); s.box((x - e * .14, .55, 5.3), (.012, .07, .16), "dark"); s.lathe([(0, 0), (.035, 0), (.035, .012)], (x - e * .155, .55, 5.38), "grn", 14, axis=(-e, 0, 0))
    k = 0; z = z0 + .1
    while z > z1:
        y = ey(z - .2); s.box((0, y - .10, z - .2), (.71, .105, .205), "step"); [s.box((-.69 + i * .0395, y + .012, z - .2), (.0105, .012, .20), "step") for i in range(36)]; s.box((0, y + .014, z - .008), (.71, .0125, .018), "yel"); [s.box((e * .695, y + .016, z - .2), (.016, .012, .2), "yel") for e in (-1, 1)]; z -= .405
    s.box((0, .012, 4.9), (.72, .03, 1.45), "steel"); [s.box((-.69 + i * .0395, .05, 4.6), (.009, .010, 1.1), "step") for i in range(36)]; s.box((0, .055, 3.42), (.71, .012, .05), "yel"); s.box((0, ey(z1) - .02, z1 - 1.5), (.8, .05, 1.4), "steel")
    # trees with root flares, most of them enormous
    def trunk(x, z, r, h, sd, m):
        q = np.random.default_rng(sd); g = float(at(G, x, z)); a = np.linspace(0, 6.2832, 161); Y = np.r_[-1.6, 0, .12, .3, .6, 1, 1.3, 1.6, 2, 2.5, 3, 3.5, 4, 5, 6, 7, 9, 12, 16, h]; ph = q.uniform(0, 6.3); V = []
        for y in Y:
            f = np.exp(-max(y, 0) / (.75 * r)); R = r * (1 - .25 * y / h) * (1 + f * (.42 + .62 * np.maximum(0, np.sin(a * 5 + ph)) ** 1.6 + .2 * np.sin(a * 3 + 2 * ph))) * (1 + .035 * np.sin(a * 9 + y * .7 + ph)) * (1 - .055 * np.abs(np.sin(a * 13 + .9 * np.sin(y * .8 + ph) + .35 * np.sin(y * 2.3))) ** .6 - .02 * np.abs(np.sin(a * 31 + 1.5 * np.sin(y * 1.7)))); V.append(np.stack([x + R * np.cos(a) + .12 * np.sin(y * .5 + ph), np.full(161, g - .25 + y), z + R * np.sin(a)], 1))
        V = np.concatenate(V); i = np.arange(len(Y) * 161).reshape(len(Y), 161); c = lambda *u: np.stack(u, -1).reshape(-1, 3); F = np.concatenate([c(i[:-1, :-1], i[1:, :-1], i[:-1, 1:]), c(i[1:, :-1], i[1:, 1:], i[:-1, 1:])]); W = V.reshape(len(Y), 161, 3); N = np.cross(np.gradient(W, axis=1), np.gradient(W, axis=0)); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9; L = W - [x, 0, z]; L = np.stack([np.arctan2(L[..., 2], L[..., 0]) * r, L[..., 1] - g, np.full(L.shape[:2], .1)], -1); s.mesh(V, F, m, N.reshape(-1, 3), local=V - [x, 0, z])
    T = [(-3.3, -1.5, .85), (3.5, -4.6, 1.15), (-4.7, -8.6, 1.3), (5.6, .6, .75), (-7.4, 1.8, 1.2), (8.2, -7.5, 1.35), (-2.9, -14.5, .95), (3.0, -15.5, 1.05), (-9.5, -13, 1.1), (11, -2.5, .9), (-11.5, -4.5, .9), (6.5, -19, 1.2), (-6.2, -21, 1.1), (.4, -23, 1.0), (12.5, -14, 1.1), (-14, -19, 1.3), (-4.2, -28, .9), (4.4, -29, 1.0), (9.8, -27, 1.1), (-10.5, -30, 1.1), (15, -22, 1.0), (-16, -9, 1.0), (1.8, -34, 1.1)]
    for i, (x, zz, r) in enumerate(T): trunk(x, zz, r, 26, i, "barkm" if i % 3 == 0 else "bark")
    for i in range(46):   # stubs and dead lower branches
        x, zz, r = T[rg.integers(len(T))]; a, y = rg.uniform(0, 6.3), rg.uniform(3, 15); g = float(at(G, x, zz)); d = A([np.cos(a), rg.uniform(-.15, .3), np.sin(a)]); b = A([x, g + y, zz]) + d * r * .8; L = rg.uniform(.5, 3); s.tube([b, b + d * L * .5 + [0, .05, 0], b + d * L + [0, -.12 * L, 0]], [.07, .045, .012], "bark", 7)
    o = s.sub()   # broken roof of leaves, far up: this is what cuts the sun into beams
    for i in range(6200): p = A([rg.uniform(-26, 24), rg.uniform(15, 25), rg.uniform(-42, 9)]); n = fbA(*(np.array([q * .17], np.float32) for q in p), 3)[0]; n > .47 and leaf(o, "canopy", L=rg.uniform(.8, 1.7), W=.42, lift=rg.uniform(-.4, .5), droop=.4, base=tuple(p), yaw=rg.uniform(0, 360), n=3)
    s.add(o.merge(), whole=True)
    F = []
    for i in range(7):
        o = s.sub(); m = rg.integers(7, 11)
        for j in range(m): f = frond(s, "leafA" if (i + j) % 3 else "leafB", "stem", rg, L=rg.uniform(.8, 1.25), pairs=17, lw=.030, ll=.24, lift=rg.uniform(.75, 1.2), droop=.75); o.add(f, yaw=j * 360 / m + rg.uniform(-14, 14))
        F.append(o.merge())
    def fern(x, zz, k): s.add(F[rg.integers(len(F))], (x, float(at(G, x, zz)) - .03, zz), yaw=rg.uniform(0, 360), scale=k)
    for i in range(210): x, zz = rg.normal(0, 7), rg.uniform(-26, 8.6); abs(x) > 1.35 and fern(x, zz, rg.uniform(.45, 1.1) * (1 if zz < 5 else .7))
    for zz, e in ((6.6, -1), (5.4, 1), (3.6, -1), (2.2, 1), (.6, -1), (-.9, 1), (7.4, 1), (-2.6, -1)): fern(e * rg.uniform(1.25, 1.6), zz, rg.uniform(.6, .9))
    for i in range(1500):
        x, zz = rg.normal(0, 4.5), rg.uniform(-14, 9); on = abs(x) < .68 and zz < 6; y = (ey(zz - .0) + .03 if zz < z0 else .065) if on else float(at(G, x, zz)) + .012
        if on and rg.random() < .35: continue
        leaf(s, "litter", L=rg.uniform(.05, .12), W=.03, lift=rg.uniform(.05, .5), droop=.4, base=(x, y, zz), yaw=rg.uniform(0, 360), n=4)
    for i in range(26):   # moss cushions and sprouts on the steps and rails
        zz = rg.uniform(z1, z0); e = rg.choice([-1, 1]); z_ = z0 + .1 - .405 * int((z0 + .1 - zz) / .405) - .33; y = ey(z_ + .13); ball(s, (e * rg.uniform(.45, .68), y + .01, z_), (rg.uniform(.05, .15), rg.uniform(.02, .05), rg.uniform(.05, .10)), "moss", 12); i % 3 == 0 and [leaf(s, "leafA", L=rg.uniform(.12, .28), W=.05, lift=1.2, droop=.7, base=(e * .6, y, z_), yaw=rg.uniform(0, 360), n=5) for _ in range(5)]
    for x, zz in ((-1.5, 4.6), (-1.62, 4.35), (1.55, 3.3), (-2.3, 3.2), (-2.42, 3.45), (2.5, 5.2)): g = float(at(G, x, zz)); h = rg.uniform(.10, .2); s.tube([(x, g - .02, zz), (x + .01, g + h, zz)], [.018, .013], "mush", 9); s.lathe([(0, .045), (.045, .035), (.075, 0), (.06, -.006), (.01, .008)], (x + .01, g + h, zz), "mush", 18)
    sun = nz((.46, .76, -.50)); E, D = sky((1.1, 1.15, .95), (.55, .80, .95), sun, glow_amt=.3, cloud=.4)
    return dict(cam=(-.95, 1.52, 9.3), tgt=(.12, 2.55, -2.5), fov=50, env=E, sun=tuple(sun), sunc=(30, 25, 16), sunr=.012, fog=.0115, fogc=(.96, .97, .93), fogg=.62, fogbox=(-26, -2, -42, 26, 26, 10.5), focus_on=7.6, depth=6, clamp=6, aosz=.6)
