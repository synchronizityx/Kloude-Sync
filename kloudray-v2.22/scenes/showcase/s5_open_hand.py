"""THE OPEN HAND. Overwatch from the palm of a fallen giant, above the last lit city."""
from kit2 import *
LOOK = {"style": "photoreal-pro", "levers": {"auto": .2, "bright": 1.1, "contrast": 1.25, "glow": .16, "lens": .05, "grade": "film", "color": 1.05, "bumps": 1.0, "detail": .7}}
def build(s):
    s.smooth = True; mats(s, wet=.4); world(s, wet=.3); gear(s, wet=.3, lantern=(44, 20, 5)); rg = np.random.default_rng(41); d = nz((.20, .165, -1))
    E, D = eclipse(s, d, 8.0, hor=(.15, .12, .105), zen=(.012, .018, .032), corona=(2.1, 1.6, 1.0), power=.62, clouds=.62, seed=11, plumes=((-.30, .05, .36, .16, .9, 2), (.62, .05, .30, .2, .85, 5)), fires=((-.30, .07, .03, (1.2, .34, .06)),), fill=(.11, .14, .19))
    s.mat("statue", (.20, .185, .160), rough=.72, tex="rock", tscale=3.2, tbump=1.4); s.mat("moss", (.045, .060, .022), rough=.95, tex="grass", tscale=.5)
    # the hand: palm up, fingers half closed, one broken off. Metres; the wrist goes back into the cliff on the left
    P = [(( -7.5, -2.3, 2.6), (-3.4, -1.55, .8), 1.75, 1.55, .9), ((-3.2, -1.45, .9), (.6, -1.25, -.9), 1.50, 1.25, .8), ((-3.4, -1.45, -.6), (.2, -1.2, -2.2), 1.3, 1.1, .8), ((-2.6, -1.35, 2.0), (1.1, -1.1, .9), 1.15, 1.05, .8)]
    F = [[(.9, -1.0, 1.1), (3.3, -.55, .9), (4.6, .75, .7), (4.5, 2.0, .6)], [(1.0, -1.0, -.25), (3.8, -.65, -.75), (5.3, .75, -1.0), (5.25, 2.25, -1.1)], [(.8, -1.0, -1.5), (3.4, -.70, -2.4), (4.7, .45, -2.8)], [(.1, -1.1, -2.6), (2.1, -.85, -3.9), (3.1, .25, -4.4), (3.0, 1.2, -4.6)]]
    for f, r in zip(F, (.66, .72, .68, .56)): P += [(a, b, r * (1 - .09 * i), r * (.92 - .09 * i), .22) for i, (a, b) in enumerate(zip(f, f[1:]))]
    P += [((-2.9, -.95, 2.4), (-1.7, -.25, 3.7), .85, .70, .5), ((-1.7, -.25, 3.7), (.1, .45, 4.0), .66, .52, .25)]
    def hand(X, Y, Z):
        dd = None
        for a, c, r1, r2, k in P: a, c = A(a, float), A(c, float); v = c - a; t = np.clip(((X - a[0]) * v[0] + (Y - a[1]) * v[1] + (Z - a[2]) * v[2]) / (v @ v), 0, 1); e = np.sqrt((X - a[0] - t * v[0]) ** 2 + (Y - a[1] - t * v[1]) ** 2 + (Z - a[2] - t * v[2]) ** 2) - (r1 + (r2 - r1) * t); dd = e if dd is None else smin(dd, e, k)
        pit = (np.sqrt(((X + .9) / 2.6) ** 2 + ((Y - .75) / 1.02) ** 2 + ((Z + .1) / 1.9) ** 2) - 1) * 1.0; dd = np.maximum(dd, -pit); n = fbA(f32(X * .9), f32(Y * .9), f32(Z * .9), 5); cr = np.abs(fbA(f32(X * .55 + 7), f32(Y * .55), f32(Z * .55), 4) - .5); return dd - .10 * (n - .5) + .10 * np.exp(-(cr / .012) ** 2) + .05 * np.maximum(0, fbA(f32(X * 4), f32(Y * 4), f32(Z * 4), 3) - .6)
    s.sdf(hand, (-9.6, -4.4, -5.6), (6.6, 3.2, 5.2), .055, "statue")
    for i in range(8): chunk(s, rg, (4.9 + rg.normal(0, .12), .55 + rg.normal(0, .1), -2.9 + rg.normal(0, .15)), .2, "statue")
    rubble(s, rg, (-.8, -.30, .2), 1.8, 90, (.015, .16), .02, mats=("statue", "stone")); hit = .0
    for i in range(70): x, z = rg.normal(-1.6, 1.3), rg.normal(.6, 1.0); leaf(s, "moss", L=rg.uniform(.10, .30), W=.018, lift=rg.uniform(.7, 1.3), droop=.6, base=(x, -.28 + .06 * ((x + .9) ** 2 / 4 + z * z / 3), z), yaw=rg.uniform(0, 360), n=5)
    # two people who have been up here a long time
    gy = -.27; soldier(s, (.35, gy, .05), 152, seed=3, long=True, res=.007, hres=.004, poncho=True, wind=(.12, -.10), **P_(KNEEL, gun=((-.085, .965, .30), (.02, -.055, 1)), look=(-.04, -.07, 1)))
    soldier(s, (-1.15, gy + .01, .30), 158, seed=6, res=.007, hres=.004, gun=None, wind=(.20, -.14), pelvis=(0, .94, 0), chest=(0, 1.36, .02), look=(.10, -.03, 1), lf=(.15, 0, .10), rf=(-.14, 0, -.10), lh=(.15, 1.50, .33), rh=(-.27, .86, .12)); R = rot("y", 158); q = A([-1.15, gy + .01, .30]) + R @ A([.09, 1.60, .30]); ax = R @ nz((.10, -.03, 1)); s.lathe([(0, -.16), (.020, -.16), (.022, .02), (.028, .03), (.030, .16), (.026, .16), (.026, .15), (0, .15)], q, "brass", 20, axis=ax)
    rbox(s, "leath", (.95, gy + .13, .75), (.17, .11, .12), .03, rot("y", 25)); lantern(s, (.62, gy + .10, .82), "lant", 1.7); s.tube([(.3, gy + .03, .95), (.05, gy + .05, 1.15), (-.25, gy + .03, 1.0), (-.1, gy + .04, .8), (.25, gy + .03, .9)], .018, "cord", 8); [s.cyl((1.25 + .05 * i, gy + .04, .45 + .03 * i), (1.27 + .05 * i, gy + .20, .46 + .03 * i), .016, "brass", 10) for i in range(4)]
    # the canyon and its city
    def side(e, z0, z1, n, base):
        for i in range(n):
            z = z0 + (z1 - z0) * (i + rg.random()) / n; off = rg.uniform(0, 26) * (.5 + rg.random()); x = e * (17 + off + .055 * abs(z)); h = rg.uniform(18, 44) + off * .55; w = rg.uniform(7, 14); near = abs(z) < 85
            if near: tower(s, rg, x, z, w, rg.uniform(7, 12), h, (-e, 0, 0), y0=base, lit=.42, broken=.25, mn=3.2, th=.3); tower(s, rg, x, z, w, 9, h * .97, (0, 0, 1), y0=base, lit=.34, mn=3.6, th=.3, fins=False)
            else: s.hull(A([(x + a * w / 2, y, z + b * w / 2) for a in (-1, 1) for b in (-1, 1) for y in (base, base + h * rg.uniform(.85, 1))]), "stoneb"); s.hull(A([(x + a * w / 3, y, z + b * w / 3) for a in (-1, 1) for b in (-1, 1) for y in (base + h * .8, base + h * 1.15)]), "stone"); [s.box((x + rg.uniform(-.45, .45) * w, base + h * rg.uniform(.15, .95), z + w / 2 + .05), (rg.uniform(.2, .5), rg.uniform(.3, .9), .04), "win") for _ in range(9)]
    base = -42.; side(-1, -26, -210, 34, base); side(1, -26, -210, 34, base); s.quad((-140, base, -420), (140, base, -420), (140, base, 20), (-140, base, 20), "road")
    for z, y, sg in ((-46, -17, 3), (-72, -11, 3), (-104, -15, 4), (-140, -9, 4)):
        w = 17 + .055 * abs(z) + 3; t = np.linspace(-1, 1, 25); Y = y - sg * (1 - t * t)
        for a, b, ya, yb in zip(t, t[1:], Y, Y[1:]): s.hull(A([(q * w, yy + g, z + c) for q, yy in ((a, ya), (b, yb)) for g in (-.5, 0) for c in (-1.3, 1.3)]), "stone")
        for e in (-1, 1): s.tube([(q * w, yy + 1.0, z + e * 1.25) for q, yy in zip(t, Y)], .07, "tread", 5); cable(s, (-w, y + 9, z + e * 1.25), (w, y + 9, z + e * 1.25), 9.5, .10, "tread"); [s.cyl((q * w, yy, z + e * 1.25), (q * w, y + 9 - 9.5 * (1 - q * q), z + e * 1.25), .035, "tread", 4) for q, yy in zip(t[1:-1], Y[1:-1])]
        [ball(s, (q * w, yy + 1.3, z + 1.3), .13, "win", 8) for q, yy in zip(t[2:-1:3], Y[2:-1:3])]
    for i in range(9): z = -34 - 15 * i; cable(s, (-(17 + .055 * abs(z)) - 2, rg.uniform(-14, 2), z), (17 + .055 * abs(z) + 2, rg.uniform(-14, 2), z - rg.uniform(-9, 9)), rg.uniform(3, 7), .06, "void", 5, rg, 5.0)
    ringwar(s, (4, base, -150), 17, 12, np.random.default_rng(6)); [dropship(s, p, rot("y", y) @ rot("z", r), np.random.default_rng(int(y) + 50), ramp=False) for p, y, r in (((-16, -5, -72), 205, 8), ((9, 3, -104), 190, -7), ((-6, 9, -150), 200, 4))]
    for c, r, q in (((-9, base + 2, -118), 4.2, 2), ((13, base + 11, -92), 2.6, 5), ((-3, base + 1, -140), 3.2, 7)): blast(s, c, r, q, res=.06)
    sparks(s, rg, (0, 1.6, -1.5), 90, (3.4, 1.4, 1.6), (-.6, .4, .1), (.0016, .0045), (.006, .03))
    softbox(s, (-3.5, 4.5, 7.5), (-.4, .6, 0), 2.6, 1.8, (1.9, 2.3, 3.0)); softbox(s, (5.2, 4.2, 9.5), (.4, .4, -.5), 1.0, 1.0, (9, 5.0, 2.2), "warmb")
    return dict(cam=(-1.05, 2.75, 7.4), tgt=(.75, 1.15, -4), fov=52, env=E, sun=tuple(d), sunc=(11, 8.8, 6.0), sunr=.07, fog=.0052, fogc=(.97, .96, .95), fogg=.5, fogbox=(-120, base - 1, -330, 120, 40, -7), depth=5, clamp=6, focus_on=7.3)
