"""THE JUMP. Three machines off the lip at once, a city of bells below, and something very large swimming past."""
from cars import *
from hoops import puffs
from r1_waterfall_road import scenery, blossom, cliff
LOOK = {"style": "photoreal-pro", "preset": "cinema", "levers": {"lens": .20, "auto": .25, "bright": .84, "color": 1.15, "contrast": 1.3, "glow": .18, "grade": "film"}} if not CUTE else {"style": "anime-ultra", "preset": "sweet"}


def whale(s, pos, R, k=1.0, rg=None):
    """A sky whale with gardens on its back."""
    o = s.sub(); o.smooth = True; M = s.mat; M("whA", (.10, .16, .26) if not CUTE else (.50, .66, .93), rough=.5, tex="wear", tscale=6, coat=.2); M("whB", (.52, .54, .54) if not CUTE else (.95, .93, .98), rough=.6, tex="wear", tscale=4)
    def fn(X, Y, Z):
        t = np.clip((Z + 10) / 20, 0, 1); cy = 1.5 * np.clip(.45 - t, 0, 1) ** 2 * 5; r = 2.9 * np.sin(np.pi * np.clip(.055 + .90 * t ** .80, 0, 1)) ** .72 + .22; r = r * np.sqrt(np.clip(1 - (np.clip(Z - 5.6, 0, None) / 4.9) ** 2.6, 0, 1)) * (1 - .58 * (np.clip(-4.5 - Z, 0, 5.7) / 5.7) ** 1.3); d = np.sqrt((X / 1.05) ** 2 + ((Y - cy) / .88) ** 2) - r; d = np.maximum(d, np.abs(Z) - 10.6) * .6; aX = np.abs(X)
        fl = np.maximum(np.abs(Y + .9 + .32 * (aX - 2) + .02 * Z) - .22 * np.clip(1.5 - aX / 6.5, .1, 1), np.maximum(np.abs(Z - 2.6 + .62 * (aX - 2)) - 1.25 * np.clip(1.35 - aX / 6.8, .1, 1), aX - 7.0)); d = smin(d, fl, .5)
        fk = np.maximum(np.abs(Y - cy - .35 - .16 * aX) - .20 * np.clip(1.4 - aX / 3.6, .15, 1), np.maximum(np.abs(Z + 10.3 + .50 * aX) - 1.05 * np.clip(1.25 - aX / 4.3, .1, 1), aX - 4.0)); d = smin(d, fk, .5); mo = np.exp(-((Y + .55 - .05 * (Z - 4) - .12 * np.sin(Z * .5)) / .07) ** 2) * (Z > 4.2); return d + .10 * mo + .045 * np.maximum(0, np.sin(X * 7.5)) * (Y < -.75) * (Z > -1)
    o.sdf(fn, (-7.6, -4.6, -13.2), (7.6, 5.2, 10.8), .085, "whA", pick=lambda c: ((c[:, 1] < -.60 + .05 * (c[:, 2] - 4) + .2 * np.sin(c[:, 2] * .6)) & (c[:, 2] > -7.5)).astype(int).__and__(1) if 0 else (((c[:, 1] < -.60 + .03 * (c[:, 2] - 4)) & (c[:, 2] > -7.0) & (np.abs(c[:, 0]) < 3.1)).astype(int), ["whA", "whB"]))
    for e in (-1, 1): c = A([e * 1.68, .03, 7.75]); ball(o, c, .36 if not CUTE else .46, "blk", 18); ball(o, c + [e * .25, .16, .14], .085 if not CUTE else .13, "ligh", 8); o.tube([c + A([e * .06, .34 * np.sin(a), .42 * np.cos(a)]) for a in np.linspace(.2, 2.9, 12)], .07, "whA", 8); CUTE and ball(o, c + [-.03 * e, -.62, .5], (.10, .22, .36), "blush", 12)
    q = np.random.default_rng(8)
    for i in range(30): z = q.uniform(-4.5, 5.0); t = (z + 10) / 20; r = 2.9 * np.sin(np.pi * (.055 + .90 * t ** .80)) ** .72 + .22; x = q.normal(0, .9); y = .88 * np.sqrt(max(.1, r * r - x * x)); ball(o, (x, y, z), (q.uniform(.5, 1.2), .25, q.uniform(.5, 1.2)), "grass1", 10)
    for x, z, h in ((-.4, 2.2, 2.0), (.7, .6, 2.9), (-.6, -1.2, 2.3), (.4, 3.6, 1.5), (.2, -2.9, 1.7)): y = 2.35; o.lathe([(.42, 0), (.38, h), (.58, h + .05), (.50, h + .25), (.05, h + 1.1)], (x, y, z), "kW", 14); o.lathe([(.60, h + .04), (.52, h + .28), (.04, h + 1.15)], (x, y, z), "kR", 14); [o.box((x + .39 * np.sin(a), y + f * h, z + .39 * np.cos(a)), (.07, .12, .07), "ligh") for a in (0, 1.6, 3.1, 4.7) for f in (.4, .75)]
    [blossom(o, q, (x, 2.25, z), .55, 170) for x, z in ((1.3, 2.4), (-1.3, .4), (1.1, -1.5), (-1.0, 3.8))]
    s.add(o.merge(), pos, R=R, scale=k)


def build(s):
    from kit2 import softbox
    from scipy.interpolate import CubicSpline
    s.smooth = True; rg = np.random.default_rng(16); scenery(s); M = s.mat; M("bell", (.55, .36, .12) if not CUTE else (.98, .80, .42), rough=.34, metal=0 if CUTE else 1, tex="metal", tscale=3); M("wallc", (.42, .36, .30) if not CUTE else (.92, .80, .76), rough=.8, tex="plaster", tscale=4); M("rooft", (.16, .055, .045) if not CUTE else (.98, .56, .62), rough=.6, tex="wear", tscale=2); M("winl", (0, 0, 0), e=(9, 5.2, 1.8))
    # launch ramp far side, landing road near side
    n = 260; t = np.linspace(0, 1, n); C1 = np.stack([1.5 * np.sin(t * 2.2), 1.0 - 8.5 * (1 - t) ** 1.0 + 2.4 * t ** 2.6 - .9, -112 + 84 * t], 1); track(s, C1, np.tile(A([0, 1., 0]), (n, 1)), 12.5, glow="ligh"); e_ = C1[-1]
    C2 = np.stack([1.2 + .5 * np.sin(t * 2), -2.2 + 1.1 * (1 - t) ** 2 * 0 - .6 * t, -11.5 + 60 * t], 1); track(s, C2, np.tile(A([0, 1., 0]), (n, 1)), 12.5, glow="ligh")
    for d in (.25, .55, .85): p = C1[int(d * (n - 1))]; s.lathe([(1.3, 0), (1.1, 1), (1.0, 60)], p - [0, 60.5, 0], "under", 14)
    for d in (.1, .5): p = C2[int(d * (n - 1))]; s.lathe([(1.3, 0), (1.1, 1), (1.0, 60)], p - [0, 60.5, 0], "under", 14)
    # in the air
    P = []
    def fly(p, yaw, pitch, roll, paint, **k): R = rot("y", yaw) @ rot("x", -pitch) @ rot("z", roll); racer(s, p, R, paint, **k); P.append((A(p, float), R))
    fly((-.55, .62, -4.7), 17, -3, -9, "red" if not CUTE else "pink", steer=-8, spin=.4, boost=True, res=.0130); fly((3.75, 1.95, -11.6), -16, -5, 11, "gold" if not CUTE else "lemon", steer=6, spin=1.0, boost=True, res=.017); fly((-4.9, 3.25, -15.5), 24, -4, -10, "blue" if not CUTE else "sky", spin=.2, boost=True, res=.019); fly((.4, 4.6, -23.5), 6, 4, 5, "mint" if not CUTE else "lilac", res=.026, boost=True); racer(s, tuple(C1[200] + A([2.4, 0, 0])), rot("x", -12), "ink" if not CUTE else "pink", res=.04)
    if CUTE: buddy(s, tuple(P[0][0] + P[0][1] @ A([.02, .84, -1.15])), P[0][1] @ rot("y", -4), scarf="p_sky"); buddy(s, tuple(P[1][0] + P[1][1] @ A([0, .84, -1.15])), P[1][1] @ rot("y", 10), scarf="p_pink")
    for p, R in P[:4]:   # wake of light from the wheels and the twin exhausts
        for e in (-1, 1):
            for off, m, w, L in (((e * .17, .40, -2.2), "exh" if not CUTE else "ligh", .042, 2.6), ((e * .96, .62, -1.95), "tl", .014, 4.2)): a = p + R @ A(off); d = R @ A([0, -.02, -1]); s.tube([a, a + d * L * .35, a + d * L * .7 + [0, -.05, 0], a + d * L + [0, -.16, 0]], [w, w * .8, w * .4, .002], m, 8)
        if not CUTE: [s.tube([b, b + v * rg.uniform(.05, .22)], [.006, .0015], "spk", 5, cap=False) for b, v in ((p + R @ A([rg.normal(0, .8), rg.uniform(-.1, .2), rg.uniform(-4.2, -1.6)]), nz(rg.normal(0, 1, 3) + [0, -.2, -2])) for _ in range(34))]
    # lip of the ramp throws dust
    if CUTE: o = s.sub(); o.smooth = True; [ball(o, e_ + A([rg.normal(0, 3.2), rg.uniform(-.2, 1.5), rg.normal(-1.5, 2)]), rg.uniform(.25, .9), "smokec", 12) for _ in range(46)]; s.add(o.merge(), whole=True)
    a = np.linspace(-.35, np.pi + .35, 48)   # the gate of the jump
    for r, z, m, w in ((9.4, -26.2, "gate", .36), (9.4, -24.9, "gate", .36), (10.3, -25.5, "gate", .30), (9.85, -24.62, "ligh", .11)): s.tube([(.7 + r * np.cos(q), 4.2 + r * np.sin(q), z) for q in a], w, m, 12)
    for q in np.linspace(-.3, np.pi + .3, 15): c = A([.7 + 10.9 * np.cos(q), 4.2 + 10.9 * np.sin(q), -25.5]); s.lathe([(0, .7), (.30, .62), (.46, .1), (.72, -.45), (.78, -.55), (.0, -.50)], c, "bell", 16); ball(s, c - [0, .65, 0], .17, "ligh", 8)
    whale(s, (-21, 13.0, -50), rot("y", 62) @ rot("x", -7) @ rot("z", 11), 1.9, rg); whale(s, (50, 30, -135), rot("y", -62) @ rot("z", -6), 2.0, rg)
    # bell city on pillars below and behind
    def house(c, k, hh):
        c = A(c, float); s.box(c + [0, hh / 2, 0], (k, hh / 2, k * .9), "wallc", bev=.05); s.hull(A([c + A([x * k * 1.22, hh - .1, z * k * 1.12]) for x in (-1, 1) for z in (-1, 1)] + [c + A([x * k * .25, hh + k * 1.35, 0]) for x in (-1, 1)]), "rooft"); [s.box(c + A([x * k * .5, hh * f, k * .92]), (k * .13, k * .20, .04), "winl" if rg.random() < .7 else "blk", bev=.01) for x in (-1, 0, 1) for f in np.arange(.22, .95, .9 / max(1, hh / 1.5))]
    for x, z, h, r, sd in ((-25, -56, 36, 9, 1), (23, -52, 40, 9.5, 2), (40, -84, 52, 14, 3), (-50, -98, 50, 16, 4), (16, -128, 50, 14, 5), (-18, -140, 58, 15, 6), (72, -126, 60, 17, 7), (-88, -138, 64, 19, 8), (34, -24, 25, 6, 9), (-24, -20, 24, 5.5, 10)):
        cliff(s, rg, (x, -58, z), r, h + (58 - 48), "rockA" if sd % 2 else "rockB", sd=sd * 2.3); y = -58 + h + 10
        for i in range(int(r * 1.7)): q, d = rg.uniform(0, 6.28), r * .72 * rg.random() ** .6; house((x + d * np.cos(q), y - .1, z + d * np.sin(q)), rg.uniform(.7, 1.35), rg.uniform(2.2, 6.5))
        s.lathe([(1.5, 0), (1.35, r * .9), (1.7, r * .95), (1.7, r * 1.1), (0, r * 1.1)], (x, y, z), "wallc", 16); s.lathe([(0, 2.6), (.9, 2.4), (1.4, 1.2), (2.1, .2), (2.3, 0), (0, .1)], (x, y + r * 1.1, z), "bell", 20); [blossom(s, rg, (x + r * .7 * np.cos(q), y - .2, z + r * .7 * np.sin(q)), 1.0, 150) for q in (1.2, 2.4)]
    for i in range(44): puffs(s, rg, (rg.uniform(-170, 170), rg.uniform(-34, -22), rg.uniform(-260, -12)), rg.uniform(14, 30), rg.uniform(3, 6), 22)
    for x, y, z, w in ((-130, 70, -330, 58), (70, 92, -360, 66), (190, 60, -330, 56), (-20, 52, -380, 48)): puffs(s, rg, (x, y, z), w, w * .34, 20)
    for i in range(190): p = A([rg.uniform(-6, 6), rg.uniform(-1.5, 6), rg.uniform(-14, .5)]); leaf(s, "petal", L=rg.uniform(.06, .12), W=.045, lift=rg.uniform(-1, 1), droop=.6, base=tuple(p), yaw=rg.uniform(0, 360), n=3)
    sun = nz((-.78, .46, .22)) if not CUTE else nz((-.48, .62, .45)); E, D = sky((.40, .42, .52), (.022, .095, .36), sun, glow=(1.3, .8, .4), glow_amt=.20, cloud=.4, cloud_col=(.9, .65, .55), seed=8) if not CUTE else sky((.74, .68, .84), (.080, .26, .76), sun, glow=(.8, .6, .5), glow_amt=.2, cloud=.1, seed=5); E = disc(E, D, (.62, .46, -1), .15, (.62, .56, .60) if not CUTE else (.92, .74, .90), light=(-.7, .4, -.45), haze=.5)
    softbox(s, (3.8, 4.6, 4.5), (-.7, .8, -5), 2.2, 1.3, (7.0, 7.1, 7.8) if not CUTE else (.5, .5, .5))
    return dict(cam=(1.25, 1.75, .15), tgt=(-.45, 2.75, -11), fov=60, env=E, sun=tuple(sun), sunc=(10.5, 8.2, 5.6) if not CUTE else (4.1, 3.7, 3.3), sunr=.012, fog=.0008 if not CUTE else .0013, fogc=(.97, .95, .94), fogg=.45, fogbox=(-300, -60, -400, 300, 130, 2), cast=CAST + ("wh", "eye") if CUTE else (), depth=5, focus_on=5.8, clamp=6)
