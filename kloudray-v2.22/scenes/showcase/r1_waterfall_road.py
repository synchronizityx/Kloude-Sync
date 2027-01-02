"""THE WATERFALL ROAD. Lap two, last bend before the falls. Runs in two moods: real, and cute (CUTE=1)."""
from cars import *
from hoops import puffs, flame
from xmas import *
LOOK = {"style": "photoreal-pro", "preset": "cinema", "levers": {"lens": .16, "auto": .25, "bright": .78, "color": 1.18, "contrast": 1.3, "glow": .14}} if not CUTE else {"style": "anime-ultra", "preset": "sweet"}


def scenery(s):
    M = s.mat; world(s, wet=0)
    if CUTE: pal = dict(road=(.24, .22, .34), rockA=(.60, .42, .52), rockB=(.44, .33, .54), g1=(.26, .66, .34), g2=(.52, .82, .30), kR=(.96, .26, .44), rail=(.98, .94, .90), water=(.56, .84, .98), bark=(.58, .38, .30), blo=(.98, .46, .62), blo2=(.99, .70, .78))
    else: pal = dict(road=(.060, .060, .064), rockA=(.30, .225, .17), rockB=(.20, .165, .145), g1=(.075, .17, .030), g2=(.14, .24, .045), kR=(.62, .055, .035), rail=(.52, .53, .55), water=(.40, .52, .58), bark=(.17, .105, .065), blo=(.62, .16, .05), blo2=(.72, .36, .06))
    M("tarmac", pal["road"], rough=.42, tex="asphalt", tscale=3.2, tbump=.8); M("paintw", (.85, .84, .80), rough=.5); M("kR", pal["kR"], rough=.45, tex="wear", tscale=1); M("kW", (.84, .83, .80), rough=.45, tex="wear", tscale=1); M("rail", pal["rail"], rough=.3, metal=0 if CUTE else 1); M("under", pal["rockB"], rough=.8, tex="concrete", tscale=3)
    M("rockA", pal["rockA"], rough=.85, tex="rock", tscale=5, tbump=1.6); M("rockB", pal["rockB"], rough=.85, tex="rock", tscale=6, tbump=1.6); M("grass1", pal["g1"], rough=.85, tex="grass", tscale=1.6); M("leafg", pal["g1"], pal["g2"], rough=.6, trans=.35, scale=1.5); M("barkr", pal["bark"], rough=.9, tex="bark", tscale=1.6); M("petal", pal["blo"], pal["blo2"], rough=.6, trans=.4, scale=1.2); M("falls", pal["water"], rough=.35, trans=.25); M("cloud", (.95, .94, .95), rough=1); M("lakew", (.10, .34, .40) if CUTE else (.018, .050, .055), rough=.10, f0=.04); M("smokec", (.90, .88, .90) if CUTE else (.55, .52, .50), rough=1); M("gate", (.98, .76, .30) if CUTE else (.62, .42, .13), rough=.3, metal=0 if CUTE else 1); M("ligh", (0, 0, 0), e=(4.2, 2.9, 1.2) if not CUTE else (4.5, 3.4, 2.6))
    car_mats(s, dict(red=(.58, .018, .012), blue=(.012, .10, .48), gold=(.80, .42, .03), mint=(.10, .46, .40), ink=(.03, .03, .045), pink=(.97, .36, .54), sky=(.26, .62, .96), lemon=(.99, .76, .20), lilac=(.60, .42, .92)))
    if XMAS: xmas_mats(s); M("grass1", (.84, .88, .95), rough=.85); M("tarmac", (.22, .25, .32), rough=.45, tex="asphalt", tscale=3.2, tbump=.6); M("rockA", (.34, .32, .36), rough=.85, tex="rock", tscale=5, tbump=1.4); M("rockB", (.24, .24, .30), rough=.85, tex="rock", tscale=6, tbump=1.4); M("petal", (.90, .93, .98), (.90, .93, .98), rough=.8); M("falls", (.62, .78, .92), rough=.18, coat=.8)
    cute_mats(s); M("puffA", (.98, .50, .66), rough=.9); M("puffB", (1.0, .66, .76), rough=.9)


def cliff(s, rg, c, r, h, mat="rockA", top="grass1", sd=0):
    """Tall eroded pillar with a green crown."""
    n, m = 44, 26; a = np.linspace(0, 2 * np.pi, n); V = []
    for j in range(m): y = j / (m - 1); k = r * (1.0 + .28 * (1 - y) ** 2 + .07 * np.sin(y * 21 + sd)) ; w = fbA(f32(np.cos(a) * 1.9 + sd), f32(y * 1.2 + a * 0), f32(np.sin(a) * 1.9 + sd), 5); led = .05 * np.round(fbA(f32(a * 0 + sd), f32(y * 9 + a * 0), f32(a * 0), 2) * 5) / 5; V.append(np.stack([c[0] + k * (.62 + .85 * w + led) * np.cos(a), np.full(n, c[1] + h * y), c[2] + k * (.62 + .85 * w + led) * np.sin(a)], 1))
    V = A(V); V[:, -1] = V[:, 0]; i = np.arange(n * m).reshape(m, n); F = np.concatenate([np.stack([i[:-1, :-1], i[1:, :-1], i[:-1, 1:]], -1).reshape(-1, 3), np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3)]); s.mesh(V.reshape(-1, 3), F, mat); o = s.sub(); o.smooth = True
    for q in np.linspace(0, 6.28, 22): p = V[-1][int(q / 6.283 * (n - 1))]; cc = A(c, float) + [0, h, 0]; pp = cc + (p - cc) * rg.uniform(.35, .95); ball(o, pp + [0, -.02 * r, 0], (r * .28, r * rg.uniform(.10, .18), r * .28), top, 12)
    s.add(o.merge(), whole=True)


def blossom(s, rg, c, k=1.0, n=420, mat="petal"):
    if XMAS: return xtree(s, c, k * 1.05, rg)
    c = A(c, float); tips = []
    s.tube([c, c + A([.25, 1.3, .1]) * k, c + A([.05, 2.5, .2]) * k], [.26 * k, .18 * k, .12 * k], "barkr", 9)
    for i in range(7): a = i * .9 + rg.random(); e = c + A([1.9 * np.cos(a), 3.0 + rg.uniform(0, 1.3), 1.9 * np.sin(a)]) * k; s.tube([c + A([.05, 2.2, .2]) * k, (c + A([.05, 2.5, .2]) * k + e) / 2 + [0, .35 * k, 0], e], [.10 * k, .07 * k, .03 * k], "barkr", 7); tips.append(e)
    if CUTE:   # round candy-floss crowns
        o = s.sub(); o.smooth = True; [[ball(o, e + rg.normal(0, .40, 3) * k * (j > 0) + A([0, .10 * k, 0]), rg.uniform(.50, .66) * k * (1 if j == 0 else .60), "puffA" if rg.random() < .7 else "puffB", 18) for j in range(7)] for e in [*tips, c + A([.05, 3.9, .2]) * k]]; s.add(o.merge(), whole=True); n = n // 9
    o = s.sub(); [leaf(o, mat, L=rg.uniform(.22, .42) * k, W=.17 * k, lift=rg.uniform(-.8, 1.2), droop=.5, base=tuple(tips[rg.integers(7)] + rg.normal(0, 1, 3) * A([.72, .42, .72]) * k), yaw=rg.uniform(0, 360), n=3) for _ in range(n)]; s.add(o.merge(), whole=True)


def build(s):
    from kit2 import softbox
    s.smooth = True; rg = np.random.default_rng(6); scenery(s)
    # the road: in from the right foreground, a long banked left, then out across the gorge toward the falls
    from scipy.interpolate import CubicSpline
    K = A([(13, .0, 24), (9.2, .0, 12), (4.2, .0, 0), (-2.8, .2, -12), (-14, 1.0, -23), (-30, 2.6, -29), (-47, 4.6, -36), (-58, 7.4, -52), (-54, 11, -72), (-36, 15, -86), (-12, 19, -92), (14, 22, -97), (40, 24, -110)]); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K, axis=0), axis=1))]; C = CubicSpline(t, K)(np.linspace(0, t[-1], 620)); bank = np.interp(np.linspace(0, 1, 620), [0, .08, .22, .40, .55, .72, 1], [.05, .16, .30, .24, -.30, -.26, 0]); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S0 = np.cross((0, 1, 0), T); U = A([0, 1, 0]) + S0 * bank[:, None]; at_ = track(s, C, U, 9.0, glow="ligh")
    for i in range(70, 600, 46): p = C[i]; s.lathe([(.9, 0), (.75, .5), (.62, 6), (.60, 60)], p - [0, 60.4, 0], "under", 14); s.lathe([(.6, 0), (2.6, 1.6), (2.8, 2.0)], p - [0, 2.4, 0], "under", 14)
    # cars
    def put(d, x, drift, paint, trim="wht", **k): p, R = at_(d, x, .0); racer(s, p, R @ rot("y", drift), paint, trim, **k); return p, R @ rot("y", drift)
    P1, R1 = put(27.5, .35, 21, "red" if not CUTE else "pink", steer=-22, spin=.3, boost=True, res=.0135)
    put(36.5, 2.5, 14, "blue" if not CUTE else "sky", steer=-16, spin=.9, res=.019); put(47, -1.9, 12, "gold" if not CUTE else "lemon", steer=-12, spin=.1, res=.024); put(61, 1.2, 9, "mint" if not CUTE else "lilac", steer=-8, res=.030); put(112, .6, -8, "ink" if not CUTE else "pink", res=.05)
    if XMAS:   # the sleigh has been replaced
        santa_hat(s, tuple(P1 + R1 @ A([0, .86, -.10])), R1 @ rot("x", -6), 1.05)
        for q, yw, sz, b, r in (((-.22, .70, -1.15), 12, (.20, .15, .20), "xgreen", "xgold"), ((.24, .70, -1.20), -20, (.18, .19, .18), "xblue", "xcane"), ((.02, .98, -1.18), 35, (.17, .12, .17), "xred", "xcane"), ((-.02, .70, -1.55), 5, (.16, .11, .14), "xgold", "xred")): gift(s, tuple(P1 + R1 @ A(q)), R1 @ rot("y", yw), sz, b, r)
        for q, yw, tl, b, r in (((.55, .02, -3.1), 30, 0, "xred", "xgold"), ((-.75, .62, -2.75), 60, 35, "xgreen", "xcane"), ((1.55, .02, -1.6), 15, 0, "xblue", "xgold")): gift(s, tuple(P1 + R1 @ A(q)), R1 @ rot("y", yw) @ rot("z", tl), (.16, .13, .16), b, r)
        for e in (-1, 1): bulbs(s, [C[i] + np.cross(A([0, 1., 0]), T[i]) * e * 3.98 + A([0, .98, 0]) for i in range(20, 330)], .060, .62)
    if CUTE: buddy(s, tuple(P1 + R1 @ A([-.10, .80, -1.28])), R1 @ rot("y", 206), k=1.0)
    for w, n in ((A([.86, .05, -1.30]), 42), (A([-.86, .05, -1.30]), 30), (A([.86, .05, 1.36]), 9)) if CUTE else ():
        o = s.sub(); o.smooth = True; b = P1 + R1 @ w; back = nz(R1 @ A([.42, .0, -1]))
        for i in range(n): f = rg.random() ** 1.2; r = .04 + .26 * f; ball(o, b + back * 2.5 * f + A([rg.normal(0, .18 + .3 * f), .02 + r * .62 + .35 * f * rg.random(), rg.normal(0, .18 + .3 * f)]), (r, r * .8, r), "smokec", 14)
        s.add(o.merge(), whole=True)
    if not CUTE:
        M = s.mat; M("rubbr", (.012, .012, .013), rough=.55)
        for e in (-1, 1): pts = [at_(27.5 - g * 9, .35 + e * .80 * np.cos(np.radians(21)) + .9 * g ** 1.5 + e * .1 * g, .012)[0] - R1[:, 2] * 1.3 * (1 - g) for g in np.linspace(0, 1, 26)]; [s.mesh(A([pts[k] - R1[:, 0] * .13, pts[k] + R1[:, 0] * .13, pts[k + 1] + R1[:, 0] * .13, pts[k + 1] - R1[:, 0] * .13]), [[0, 1, 2], [0, 2, 3], [2, 1, 0], [3, 2, 0]], "rubbr") for k in range(25)]
    if not CUTE:
        for i in range(150): b = P1 + R1 @ A([rg.choice([-1, 1]) * rg.uniform(.5, .95), .04, rg.uniform(-2.1, -1.3)]); v = nz(R1 @ A([.35 + rg.normal(0, .25), rg.uniform(.03, .55), -1])); l = 2.6 * rg.random() ** 1.5; s.tube([b + v * l, b + v * (l + rg.uniform(.05, .28))], [.006, .0015], "spk", 5, cap=False)
    else:
        for i in range(34): b = P1 + R1 @ A([rg.normal(0, .8), rg.uniform(.2, 1.5), -2.4 - 3.0 * rg.random()]); r = rg.uniform(.05, .14); q = [b + A([r * (1 if j % 2 else .45) * np.cos(j * np.pi / 5 + .3), r * (1 if j % 2 else .45) * np.sin(j * np.pi / 5 + .3), 0]) for j in range(10)]; s.mesh(np.vstack([q, b]), [[j, (j + 1) % 10, 10] for j in range(10)], "ligh" if i % 2 else "blo" if "blo" in s.names else "petal")
    # the falls: a wall of water behind the far span
    for x, z, h, r, sd in ((-34, -128, 92, 26, 1), (4, -138, 104, 24, 2), (44, -142, 96, 26, 3), (-78, -104, 88, 24, 4), (-74, -36, 62, 15, 5), (82, -112, 84, 24, 6), (34, -34, 46, 11, 7), (-20, -52, 30, 6.5, 8), (58, -66, 64, 15, 9), (-108, -66, 90, 22, 10), (26, 2, 30, 7.5, 11), (-112, -150, 120, 30, 12), (-50, 3, 50, 10, 13), (-92, 6, 104, 21, 14), (-128, -22, 118, 24, 15), (-76, 44, 92, 18, 16), (-46, 34, 38, 8, 17)): cliff(s, rg, (x, -46, z), r, h, "rockA" if sd % 3 else "rockB", sd=sd * 3.1)
    def water(x, z, y0, y1, w, out=5, n=70):
        for i in range(n): q = rg.normal(0, .36); xx = x + q * w; f = rg.uniform(0, .25); ww = rg.uniform(.15, .7) * (1 - abs(q) * .5); s.tube([(xx, y1 - (y1 - y0) * (f + g * (1 - f)), z + out * (g + f) ** .5 + rg.normal(0, .12)) for g in np.linspace(0, rg.uniform(.45, 1), 9)], np.r_[.3, np.ones(7), .3] * ww, "falls", 7)
    for x, z, y1, w in ((-16, -117, 52, 9), (24, -124, 55, 11), (-56, -106, 42, 8), (62, -124, 44, 9), (-68, -23.5, 15, 4)): water(x, z, -44, y1, w)
    for cx, cz, dx, dz, w, y1, n in ((-92 + 20, 6 - 8, .9, -.35, 8, 54, 110), (-128 + 23, -22 + 2, .95, .1, 8, 66, 100), (-76 + 17, 44 - 8, .9, -.4, 6, 40, 70)):   # the big ones, side on to the road
        d_ = nz((dx, 0, dz)); u_ = np.cross((0, 1, 0), d_)
        for i in range(n): q = rg.normal(0, .36); f = rg.uniform(0, .25); ww = rg.uniform(.15, .7) * (1 - abs(q) * .5) * min(1, w / 5); s.tube([A([cx, y1 - (y1 + 44) * (f + g * (1 - f)), cz]) + u_ * (q * w + rg.normal(0, .12)) + d_ * 5 * (g + f) ** .5 for g in np.linspace(0, rg.uniform(.45, 1), 9)], np.r_[.3, np.ones(7), .3] * ww, "falls", 7)
        for i in range(26): r = rg.uniform(2, 5.5); ball(s, A([cx, -42 + abs(rg.normal(0, 6)), cz]) + d_ * 6 + u_ * rg.normal(0, w * .7), (r, r * .8, r), "smokec", 12)
    for i in range(90): c = ((-16, -109), (24, -116), (-56, -98), (62, -116))[i % 4]; r = rg.uniform(2, 6); ball(s, (c[0] + rg.normal(0, 7), -42 + abs(rg.normal(0, 7)), c[1] + rg.normal(0, 4)), (r, r * .8, r), "smokec", 12)
    s.quad((-900, -45, -900), (900, -45, -900), (900, -45, 600), (-900, -45, 600), "lakew")
    # gate over the far span, trees by the road, things in the air
    for d, k in ((74, 1.0), (172, 1.2)): p, R = at_(d, 0, 0); a = np.linspace(-.25, np.pi + .25, 34); [s.tube([p + R @ A([r * np.cos(q) * k, r * np.sin(q) * k + .2, z]) for q in a], .20 * k, "gate", 10) for r, z in ((6.3, -.4), (6.3, .4), (7.0, 0))]; s.tube([p + R @ A([6.62 * np.cos(q) * k, 6.62 * np.sin(q) * k + .2, .42]) for q in a], .09 * k, "ligh", 8)
    for d, x, k in ((40, 8.4, 1.7), (52, 9.0, 1.9), (33, -8.5, 1.3), (64, 9.6, 1.6), (80, -8.6, 1.6)): p, _ = at_(d, x, 0); blossom(s, rg, p - [0, 1.0, 0], k); cliff(s, rg, p - [0, 31, 0], 3.3 * k, 30.2, "rockB", sd=d)
    for i in range(300): p = A([rg.uniform(-9, 12), rg.uniform(.1, 5), rg.uniform(-16, 14)]); leaf(s, "petal", L=rg.uniform(.07, .13), W=.05, lift=rg.uniform(-1, 1), droop=.6, base=tuple(p), yaw=rg.uniform(0, 360), n=3)
    for x, y, z, w in ((-120, 62, -330, 50), (40, 88, -360, 66), (170, 58, -330, 52), (-240, 80, -300, 52), (-30, 44, -380, 48)): puffs(s, rg, (x, y, z), w, w * .34, 20)
    for i in range(18): puffs(s, rg, (rg.uniform(-190, 190), rg.uniform(-40, -30), rg.uniform(-260, -70)), rg.uniform(12, 24), rg.uniform(4, 7), 10)
    sun = nz((.62, .36, -.55)) if not CUTE else nz((.50, .62, .25)); E, D = sky((.80, .58, .46), (.045, .13, .40), sun, glow=(1.7, .95, .4), glow_amt=.40, cloud=.45, cloud_col=(.95, .62, .48), seed=5) if not CUTE else sky((.66, .70, .86), (.085, .27, .76), sun, glow=(.8, .6, .5), glow_amt=.2, cloud=.1, seed=5)
    if XMAS:   # blue hour, a low moon, and a candy-cane arch over the road
        sun = nz((.55, .62, .05)); E, D = sky((.30, .36, .60), (.030, .050, .17), sun, glow=(.3, .3, .5), glow_amt=.15, cloud=.35, cloud_col=(.34, .38, .58), seed=5)
        for d, k in ((40, .78), (58, .84)):
            p, R = at_(d, 0, 0); a = np.linspace(-.12, np.pi + .12, 60)
            for j in range(0, 59): s.tube([p + R @ A([6.2 * np.cos(q) * k, 6.2 * np.sin(q) * k + .2, 0]) for q in np.linspace(a[j], a[j + 1], 4)], .30 * k, "xred" if j % 4 < 2 else "xcane", 14, cap=False)
            bulbs(s, [p + R @ A([6.2 * np.cos(q) * k, 6.2 * np.sin(q) * k + .2, .36 * k]) for q in a], .085, .75)
        softbox(s, tuple(P1 + R1 @ A([-4.5, 3.6, -5.6])), tuple(P1 + R1 @ A([0, .8, -.5])), 1.5, 1.1, (11, 8.2, 5.2), "xkey")
    softbox(s, tuple(P1 + R1 @ A([-6.5, 5.5, -6.5])), tuple(P1), 2.6, 1.6, (5.0, 5.0, 5.6) if not CUTE else (.5, .5, .5))
    c0 = P1 + R1 @ A([-2.35, 1.30, -4.35]); return dict(cam=tuple(c0), tgt=tuple(P1 + R1 @ A([.55, .95, 2.6])), fov=54, env=E, sun=tuple(sun), sunc=(2.1, 2.5, 3.8) if XMAS else (12.5, 8.8, 5.2) if not CUTE else (4.1, 3.7, 3.3), sunr=.012, fog=.0008 if not CUTE else .0005, fogc=(.97, .95, .93), fogg=.5, fogbox=(-300, -46, -420, 300, 130, 120), cast=CAST if CUTE else (), depth=5, focus_on=5.0, clamp=6)
