"""ANIME TEST, sunset. End of the route: a hill of pinwheels, an old listening dish, and nobody else for miles."""
from kloudray2 import *

LOOK = {"style": "anime-basic", "preset": "sunset", "levers": {"bright": 0.5, "glow": 0.5, "sky_wash": 0.4, "beams": 0.35}}


def build(s):
    s.smooth = True; rg = np.random.default_rng(8); M = s.mat; A = np.array; heroine.cast(s)
    M("cloud", (.96, .66, .56), rough=1); M("cloudb", (.62, .40, .56), rough=1); M("grass", (.30, .36, .12), (.44, .42, .14), rough=.9, scale=.7); M("blade", (.42, .46, .15), rough=.9, trans=.25); M("blade2", (.66, .52, .18), rough=.9, trans=.25); M("steel", (.50, .44, .48), (.40, .34, .40), rough=.5, scale=.8); M("rust", (.52, .26, .17), rough=.8); M("dark", (.16, .12, .18), rough=.7); M("stick", (.72, .56, .36), rough=.7); M("hill", (.30, .24, .34), rough=1); M("hillb", (.46, .32, .40), rough=1); M("sea", (.50, .36, .42), rough=.15, scale=.3, bump=.03); M("lamp", (0, 0, 0), e=(14, 4, 2.4)); M("bag", (.72, .22, .14), rough=.5); M("brass", (.84, .60, .22), rough=.35)
    for n, c in dict(pA=(.95, .36, .28), pB=(.98, .78, .34), pC=(.96, .92, .86), pD=(.24, .52, .62), pE=(.90, .50, .60)).items(): M(n, c, rough=.6, trans=.35)
    H = lambda X, Z: (-.055 * (Z + 2.5) ** 2 * (Z < -2.5) * .55 - .010 * X ** 2 + .16 * np.sin(X * .5 + 1) * np.cos(Z * .4) + .05 * np.sin(X * 2 + Z)).astype(np.float32); terrain(s, H, -24, 24, -26, 8, 300, 260, "grass"); gy = lambda x, z: at(H, x, z)
    s.quad((-400, -12, -40), (400, -12, -40), (400, -12, -900), (-400, -12, -900), "sea")
    for cx, w, h, z, m in ((-60, 46, 13, -170, "hillb"), (30, 60, 9, -210, "hillb"), (88, 40, 17, -180, "hill"), (-20, 30, 6, -140, "hill")): s.lathe([(w, -14), (w * .7, h * .45 - 9), (w * .4, h * .8 - 9), (0, h - 9)], (cx, 0, z), m, 22)
    # big dish, retired
    D0 = A([7.2, gy(7.2, -12.5), -12.5]); R = rot("y", -28) @ rot("x", 50); s.lathe([(1.1, 0), (.95, .3), (.55, .6), (.42, 2.3), (.5, 2.5)], D0 - [0, .2, 0], "steel", 24); c = D0 + [0, 3.3, 0]; s.lathe([(r, .16 * r * r / 2.9 * 2.0) for r in np.linspace(0, 3.3, 18)] + [(3.36, 1.24), (3.3, 1.14)] + [(r, .16 * r * r / 2.9 * 2.0 - .10) for r in np.linspace(3.2, 0, 14)], c, "steel", 52, axis=R @ A([0, 1, 0])); u = R @ A([0, 1, 0])
    for q in np.linspace(0, 6.2832, 17)[:-1]: s.tube([c + R @ A([r * np.cos(q), .11 * r * r + .012, r * np.sin(q)]) for r in np.linspace(.2, 3.28, 9)], .016, "rust", 5)
    for q in (.5, 2.6, 4.7): s.cyl(c + R @ A([2.5 * np.cos(q), .70, 2.5 * np.sin(q)]), c + u * 2.7, .035, "dark", 7)
    s.box(c + u * 2.72, (.17, .17, .22), "rust", R, bev=.03); ball(s, c + u * 3.02, .07, "lamp", 12); s.box(D0 + [0, 2.55, 0], (.7, .22, .55), "rust", rot("y", -32), bev=.04); [s.cyl(D0 + [-.62, y, .2], D0 + [-.30, y, .46], .016, "dark", 5) for y in np.linspace(.3, 2.3, 9)]
    # pinwheels
    def pin(x, z, h, r, m, a, yw):
        g = gy(x, z); s.cyl((x, g - .1, z), (x, g + h, z), .011 + .005 * r, "stick", 6); R = rot("y", yw); c = A([x, g + h, z]) + R @ A([0, 0, .05])
        for k in range(4): t = a + k * 1.5708; d, e = A([np.cos(t), np.sin(t), 0]), A([-np.sin(t), np.cos(t), 0]); P = [c, c + R @ (d * r), c + R @ (d * r * .72 + e * r * .72), c + R @ (e * r * .16 + d * r * .28 + A([0, 0, .09 * r / .3]))]; s.mesh(P, [[0, 1, 2], [0, 2, 3]], m); s.mesh([c + R @ A([0, 0, .03]), P[2], P[3]], [[0, 1, 2]], m)
        ball(s, c + R @ A([0, 0, .05]), .018 + .03 * r, "brass", 9)
    C = ("pA", "pB", "pC", "pD", "pE"); n = 0
    while n < 250:
        x, z = rg.uniform(-15, 15), rg.uniform(-15, 3.0)
        if (abs(x - .1) < 1.0 and z > -1.6) or abs(x - 7.2) < 1.3 and abs(z + 12.5) < 1.5: continue
        n += 1; pin(x, z, rg.uniform(.5, 1.15), rg.uniform(.15, .27), C[n % 5], rg.uniform(0, 1.57), rg.normal(-12, 9))
    for i in range(5200): x, z = rg.uniform(-9, 9), rg.uniform(-10, 4.4); leaf(s, "blade" if i % 3 else "blade2", L=rg.uniform(.14, .42), W=.014, lift=1.35, droop=rg.uniform(.3, .9), base=(x, gy(x, z) - .02, z), yaw=rg.normal(80, 40), n=4)
    # sitting in the grass with her mailbag
    g = gy(-.75, 0); b, hp, R = heroine.body(s, dict(pelvis=(0, .17, 0), chest=(-.02, .46, -.07), lh=(.20, .40, .33), rh=(-.34, .09, -.22), lf=(.17, .0, .50), rf=(-.10, .0, .66), lk=(.22, 1.0, .3), rk=(-.25, 1.0, .5), re=(-.7, -.3, -.5), le=(.9, -.2, .2), palm=(0, 1, .1)), scarf_wind=(1.0, .42)); yaw = 38; W = A([-.75, g + .04, 0]); s.add(b, W, yaw=yaw); s.add(heroine.head(s, look=(.7, .35), smile=.8, wind=(.85, .40), blink=.12), W + rot("y", yaw) @ hp, R=rot("y", yaw - 4) @ rot("z", -3) @ rot("x", -8), scale=1.06)
    o = s.sub(); o.box((0, .14, 0), (.20, .14, .08), "bag", bev=.03); o.box((0, .20, .088), (.19, .09, .006), "rust", bev=.004); o.box((0, .13, .098), (.022, .03, .006), "brass", bev=.003); [o.box((-.08 + .07 * j, .29, 0), (.05, .05, .004), "pC", rot("z", 14 * (j - 1)) @ rot("y", 8 * j)) for j in range(3)]; s.add(o.merge(), (-1.38, gy(-1.38, .1), .12), yaw=14)
    for c, w, h, m, sd in (((-70, 2, -260), 60, 46, "cloud", 3), ((95, 0, -300), 76, 62, "cloudb", 5), ((16, 26, -320), 62, 12, "cloudb", 8), ((-130, 20, -300), 60, 16, "cloudb", 9)): cumulus(s, c, w, h, m, sd, 200)
    sun = nz((-.42, .135, -.88)); E, D = sky((1.55, .66, .36), (.15, .13, .40), sun, glow=(2.4, 1.2, .5), glow_amt=.7, tight=9, fall=3.2, cloud=.9, cloud_col=(1.1, .42, .42), cover=.45, seed=6); E = disc(E, D, tuple(sun), .040, (16, 9.5, 4.2), light=(0, 0, -1), haze=1)
    return dict(cam=(.55, .78, 2.55), tgt=(.28, .98, -2), fov=48, env=E.astype(np.float32), sun=(-.72, .42, .28), sunc=(3.6, 2.0, 1.15), sunr=.03, depth=5)
