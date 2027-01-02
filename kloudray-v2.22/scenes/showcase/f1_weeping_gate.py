"""THE WEEPING GATE. A giant's face in a canyon. It has been crying sand since before anyone kept count, and its mouth is the only door."""
from fant import *
LOOK = {"style": "photoreal-pro", "preset": "cinema", "levers": {"lens": .22, "auto": .30, "bright": .70, "color": 1.10, "contrast": 1.36, "glow": .18, "grade": "film"}}


def colossus(s, c, k):
    def fn(X, Y, Z):
        aX = np.abs(X); d = el(X, Y, Z, (0, .10, -.10), (.60, .88, .52)); d = smin(d, el(X, Y, Z, (0, -.52, .06), (.43, .44, .38)), .14); d = smin(d, el(X, Y, Z, (0, -.86, .24), (.19, .15, .17)), .10)
        d = smin(d, el(aX, Y, Z, (.33, -.20, .26), (.17, .20, .15)), .10); d = smin(d, cap_(aX, Y, Z, (.05, .245, .42), (.40, .285, .25), .060, .050), .05); d = -smin(-d, el(aX, Y, Z, (.235, .10, .47), (.170, .110, .115)), .04)
        ey = el(aX, Y, Z, (.235, .080, .345), (.142, .092, .092)); gl = np.abs(Y - .040 - 1.5 * (aX - .235) ** 2) - .009; ey = np.maximum(ey, -np.maximum(gl, .30 - Z)); d = np.minimum(d, ey); d = smin(d, cap_(aX, Y, Z, (.115, .135, .385), (.365, .130, .330), .018, .014), .02)
        d = smin(d, cap_(X, Y, Z, (0, .25, .40), (0, -.20, .535), .050, .078), .045); d = smin(d, el(aX, Y, Z, (.075, -.215, .475), (.055, .045, .060)), .03); d = np.maximum(d, -el(aX, Y, Z, (.045, -.262, .525), (.028, .028, .05)))
        w, h = .235, .165; mo = np.maximum(np.sqrt((X / w) ** 2 + ((Y + .575) / h) ** 2) - 1, 0) ; lip = np.abs(np.sqrt((X / (w + .02)) ** 2 + ((Y + .565) / (h + .03)) ** 2) - 1) * .17 - .045; d = smin(d, np.maximum(lip, np.abs(Z - .36 + .5 * X * X) - .115), .035); hole = np.maximum(np.maximum((np.sqrt((X / w) ** 2 + ((Y + .575) / h) ** 2) - 1) * .16, -(Y + .665)), -.85 - Z); d = np.maximum(d, -hole)
        ch = np.maximum(np.abs(aX - .235 - .03 * np.sin(Y * 5)) - .024, np.maximum(Y + .03, -Y - .9)); d = np.maximum(d, -np.maximum(ch, (-.030 - d)))   # channels cut by the sand
        for y0, hh in ((.46, .020), (.56, .020)): d = np.maximum(d, -np.maximum(np.abs(Y - y0 + .10 * X * X) - hh * .45, -.030 - d))
        a = np.arctan2(X, Z + .1); gly = np.maximum.reduce([np.abs(Y - .51 + .10 * X * X) - .026, np.abs(np.mod(a * 9 + .5, 1) - .5) / 9 - .030 + .02 * np.sin(np.floor(a * 9 + .5) * 5.1) ** 2, -.022 - d]); d = np.maximum(d, -gly)
        q = (Y - .60) / .135; lv = np.floor(q); rr = .60 - .050 * np.clip(lv, 0, 9) + .055; tier = np.maximum(np.hypot(X / 1.0, (Z + .10) / .90) - rr, np.maximum(.60 - Y, Y - 1.36)); notch = np.maximum(np.abs(np.mod(a * 7 + .5 * np.mod(lv, 2), 1) - .5) / 7 - .018, -.05 - tier); tier = np.maximum(tier, -np.maximum(notch, np.abs(np.mod(q, 1) - .5) * .135 - .05)); d = np.minimum(d, tier)
        er = el(aX, Y, Z, (.615, .02, -.06), (.075, .24, .12)); er = np.maximum(er, -el(aX, Y, Z, (.68, .03, -.02), (.05, .17, .07))); d = smin(d, er, .03); d = np.minimum(d, np.maximum(np.abs(np.hypot(aX - .635, Y + .30) - .075) - .024, np.abs(Z + .04) - .035))
        n = fbA(f32(X * 2.3 + 3), f32(Y * 2.3), f32(Z * 2.3), 5); d = d + .024 * (n - .5); r = np.abs(fbA(f32(X * 1.5 + 9), f32(Y * 1.1 + 2), f32(Z * 1.5), 5) - .5); d = d + .042 * np.exp(-(r / .0075) ** 2); d = d + .0035 * np.abs(np.sin(Y * 30 + 2 * n)) * (Y < .44)
        bite = .26 - np.sqrt((X - .66) ** 2 + (Y - 1.12) ** 2 + (Z - .22) ** 2) + .30 * (fbA(f32(X * 3 + 20), f32(Y * 3), f32(Z * 3), 4) - .5); return np.maximum(d, bite)
    s.sdf(fn, (-.82, -1.10, -.75), (.82, 1.42, .68), .0112, "facest", c=c, sc=k)


def build(s):
    from kit2 import softbox
    s.smooth = True; rg = np.random.default_rng(12); old_world(s); K = 23.; c = A([0, 15.3, -50.]); colossus(s, c, K)
    my = 15.3 - .665 * K   # floor of the mouth
    for i in range(9): s.box((0, my + .25 + i * .42, -48 - i * 1.5), (5.2 - .05 * i, .25, .80), "sandsb", bev=.05)
    for i, z in enumerate((-46, -51, -56)): [ball(s, (e * 4.2, my + 3.4 + i * .9, z), (.5, .8, .5), "flame", 12) for e in (-1, 1)]
    s.quad((-4, my + 3, -64), (4, my + 3, -64), (4, my + 9, -64), (-4, my + 9, -64), "gloA")
    # canyon: two walls and a back wall, all strata and ledges
    def wall(e):
        def f(z, y): n = fbA(f32(z * .045 + e * 7), f32(y * .035), f32(z * 0 + e), 6); m = fbA(f32(z * .22 + e * 3), f32(y * .18), f32(z * 0 + 5), 5); lg = np.round((y * .16 + 2.2 * n)) ; st = .9 * np.sin(y * 1.9 + n * 9) * .35 + 1.5 * (y * .16 + 2.2 * n - lg); x = 15.0 + 20 * (n - .45) + 6.5 * (m - .5) - st * 1.3 + .10 * np.maximum(0, y - 10) - 6.0 * np.exp(-((z - 9) / 7) ** 2) * (1 if e < 0 else .9); return np.stack([e * np.maximum(x, 5.6 if 1 else 0), y, z], 1)
        return f
    for e in (-1, 1): sheetwall(s, wall(e), np.linspace(24, -95, 300)[::e], np.linspace(-34, 62, 250), "sandst" if e < 0 else "sandsb")
    def back(x, y): n = fbA(f32(x * .05 + 4), f32(y * .05), f32(x * 0 + 2), 6); return np.stack([x, y, -62 - 26 * (n - .3) + .18 * np.maximum(0, y - 20) * 0 - .25 * np.maximum(0, y - 22)], 1)
    sheetwall(s, back, np.linspace(-60, 60, 220)[::-1], np.linspace(-34, 70, 190), "sandsb")
    s.quad((-50, -30, 20), (50, -30, 20), (50, -30, -100), (-50, -30, -100), "sandp")
    # causeway over the drop, half of its parapet gone
    L = np.linspace(1.5, -45, 24)
    for i, z in enumerate(L):
        w = 2.5 + .12 * rg.random(); [s.box((x + rg.normal(0, .02), my - .30 + rg.normal(0, .025), z), (.60, .30, .98), "sandst" if rg.random() < .6 else "sandsb", R=rot("y", rg.normal(0, .8)), bev=.05) for x in (-1.9, -.64, .64, 1.9)]
        for e in (-1, 1):
            if rg.random() < (.78 if z < -6 else .5): s.box((e * 2.75, my + rg.uniform(.10, .42), z), (.26, .55, .86), "sandsb", R=rot("y", rg.normal(0, 2)) @ rot("z", rg.normal(0, 2.5)), bev=.06)
        if i % 5 == 2: [(s.box((e * 2.85, my + .9, z), (.42, 1.45, .42), "sandst", bev=.07), s.lathe([(.12, 1.25), (.52, 1.65), (.58, 1.80), (.48, 1.78), (.1, 1.5)], (e * 2.85, my + 1.1, z), "brz", 16), (e * (i % 10 - 4.5) > 0 or i > 16) and flame(s, [(e * 2.85, my + 2.8, z), (e * 2.85 + .1, my + 3.4, z), (e * 2.85 + .3, my + 4.1, z)], .34, rg, 46, ("flame", "flA", "flB"), L=.7)) for e in (-1, 1)]
    for z in (-10, -27): a = np.linspace(0, np.pi, 15); [s.hull(A([(x, my - .6 - 9.5 + 8.9 * np.sin(p) * 1.0 if 0 else my - .62 - .0 - 8.6 * (1 - np.sin(p)), z + 7.6 * np.cos(p)) for p in (a[j], a[j + 1]) for x in (-2.3, 2.3)] + [(x, my - .55, z + 7.6 * np.cos(p)) for p in (a[j], a[j + 1]) for x in (-2.3, 2.3)]), "sandsb") for j in range(14)]; s.box((0, my - 20, z - 8.5), (2.3, 20, 1.2), "sandst", bev=.1); s.box((0, my - 20, z + 8.3), (2.3, 20, 1.2), "sandst", bev=.1)
    # sand from the eyes: two long veils, and a mound that keeps growing
    for e in (-1, 1):
        for i in range(150): x = e * .235 * K + rg.normal(0, .36); z0 = c[2] + .475 * K - abs(rg.normal(0, .25)); y0 = c[1] + .03 * K - rg.random() ** 2 * 22; y1 = y0 - rg.uniform(3, 15); s.tube([(x + rg.normal(0, .03), y0, z0), (x + rg.normal(0, .05), (y0 + y1) / 2, z0 + .35), (x + rg.normal(0, .12), y1, z0 + .9)], [.015, rg.uniform(.02, .07), .01], "sandf", 5, cap=False)
    for x0, y0, z0, n in ((-13.5, 26, -36, 46), (12.5, 30, -30, 40), (-10, 19, -14, 26)):
        for i in range(n): x = x0 + rg.normal(0, .5); y = y0 - rg.random() * 14; s.tube([(x, y, z0 + rg.normal(0, .5)), (x + .1, y - rg.uniform(4, 16), z0 + .5)], [.02, .03], "sandf", 5, cap=False)
    # fallen hand, blocks, roots and hanging green
    for i in range(70): z = rg.uniform(-56, 6); e = rg.choice([-1, 1]); chunk(s, rg, (e * rg.uniform(3.2, 7), my - .4 + rg.uniform(-1.2, .3), z) if z > 0 else (e * rg.uniform(4, 11), my - rg.uniform(3, 14), z), rg.uniform(.2, 1.3), "sandsb")
    for i in range(64):
        e = rg.choice([-1, 1]); z = rg.uniform(-58, 3); y = rg.uniform(10, 34); x = e * rg.uniform(8.5, 15); l = rg.uniform(4, 13); P = [A([x + .3 * np.sin(t * 5 + i), y - l * t, z + .3 * np.cos(t * 4 + i)]) for t in np.linspace(0, 1, 9)]; s.tube(P, [.05] * 8 + [.01], "wood", 5); [leaf(s, "leafv", L=rg.uniform(.25, .5), W=.16, lift=-.2, droop=.8, base=tuple(P[rg.integers(9)] + rg.normal(0, .14, 3)), yaw=rg.uniform(0, 360), n=3) for _ in range(40)]
    for n, c in dict(flame=(3.4, 1.4, .30), flA=(2.0, .74, .15), flA2=(1.7, .46, .06), flB=(1.4, .25, .025), flB2=(1.1, .13, .014)).items(): s.mat(n, (0, 0, 0), e=c)
    # near ledge and the three who came
    def ledge(x, z): return np.stack([x, my - .02 + .35 * (fbA(f32(x * .5), f32(z * .5), f32(x * 0), 4) - .5) - 3.5 * np.maximum(0, (np.abs(x) - 5.5) / 6) ** 2 * 0 + .10 * np.maximum(0, np.abs(x) - 3.5) ** 1.3, z], 1)
    sheetwall(s, ledge, np.linspace(-12, 12, 90), np.linspace(2.2, 20, 70)[::-1], "sandp"); [chunk(s, rg, (rg.uniform(-7, 7), my + .02, rg.uniform(3, 12)), rg.uniform(.04, .22), "sandsb") for _ in range(110)]
    a = cloaked(s, (-1.05, my, 6.4), 176, 1.0, "ckA", lh=(.34, 1.30, .26), rh=(-.30, .98, .10), wind=(-.22, -.16), seed=2, hood=False, collar="fur", face_=dict(hair="long", hm="hbrown", skin="sk1", res=.004)); torch(s, a(.37, 1.34, .31), (-.10, 1, -.12), rg=rg)
    b = cloaked(s, (.62, my, 5.4), 186, .97, "ckB", lh=(.26, 1.0, .16), rh=(-.36, 1.22, .22), wind=(.20, -.16), seed=5); staff(s, b(-.39, 1.24, .27), 2.2)
    d = cloaked(s, (2.25, my, 7.2), 168, 1.10, "ckC", lh=(.28, 1.06, .2), rh=(-.28, 1.35, .14), wind=(.14, -.14), seed=8, hood=False, collar="furW", face_=dict(hair="bun", hm="hred", skin="sk4", res=.004)); q = d(-.24, 1.40, .10); ax = nz(A([.55, .75, .2])); s.tube([q - ax * .5, q + ax * .95], .020, "wood", 9); e_ = q + ax * .84; n_ = nz(np.cross(ax, (0, .2, 1))); s.mat("axed", (.13, .125, .12), rough=.5, metal=.7, tex="metal", tscale=.5); s.mat("axee", (.62, .60, .56), rough=.28, metal=1)
    for sd in (1, -.45):   # a broad bearded blade with a bright edge, and a short spike behind
        L_ = ((.0, .07, .030), (.0, -.07, .030), (.15, .15, .014), (.215, .12, .009), (.235, 0, .009), (.20, -.17, .009), (.13, -.19, .014)) if sd > 0 else ((.0, .05, .028), (.0, -.05, .028), (.34, .02, .004)); s.hull(A([e_ + ax * y + n_ * x * sd + g * A([0, 0, 1.]) * t_ for x, y, t_ in L_ for g in (-1, 1)]), "axed")
    for (x0, y0), (x1, y1), (u0, v0), (u1, v1) in zip(((.15, .15), (.215, .12), (.235, 0)), ((.215, .12), (.235, 0), (.20, -.17)), ((.19, .21), (.275, .15), (.300, -.01)), ((.275, .15), (.300, -.01), (.245, -.235))): s.hull(A([e_ + ax * y + n_ * x + g * A([0, 0, 1.]) * t_ for x, y, t_ in ((x0, y0, .010), (x1, y1, .010), (u0, v0, .001), (u1, v1, .001)) for g in (-1, 1)]), "axee")
    if 1: pass; shp = d(0, 1.15, -.40); s.lathe([(0, .075), (.07, .070), (.085, .045), (.30, .025), (.37, .0), (.38, -.015), (.36, -.02), (0, .02)], shp, "hide", 40, axis=nz(d(0, 1.15, -1.4) - shp)); s.tube([shp + nz(d(0, 1.15, -1.4) - shp) * .015 + (d(np.cos(q), 1.15 + np.sin(q), -.40) - shp) * .37 for q in np.linspace(0, 6.283, 50)], .020, "brz", 8); s.lathe([(0, .10), (.05, .09), (.075, .06), (.08, .03)], shp, "brz", 26, axis=nz(d(0, 1.15, -1.4) - shp)); [s.lathe([(0, .05), (.016, .042), (.018, .02)], shp + (d(np.cos(q) * .27, 1.15 + np.sin(q) * .27, -.40) - shp), "brz", 12, axis=nz(d(0, 1.15, -1.4) - shp)) for q in np.arange(0, 6.2, .785)]
    for i in range(7): p = A([-7 + i * 2.3 + rg.normal(0, .8), 24 + 4 * np.sin(i * 2.1), -38 + rg.normal(0, 4)]); [s.mesh(A([p, p + [g * .75, .30, .05], p + [g * .28, .04, .16]]), [[0, 1, 2], [0, 2, 1]], "hblack") for g in (-1, 1)]
    for i in range(240): p = A([rg.uniform(-4.5, 5), my + rg.uniform(.2, 5), rg.uniform(1, 11)]); ball(s, p, rg.uniform(.003, .008), "sandf", 5)
    sun = nz((-.24, .60, .78)); E, D = sky((1.05, .88, .66), (.15, .30, .58), sun, glow=(2, 1.3, .7), glow_amt=.45, cloud=.35, cloud_col=(1.1, .95, .8), seed=3)
    softbox(s, (3.2, my + 4.5, 13.5), (.4, my + 1.2, 6), 2.6, 1.4, (1.5, 1.7, 2.3)); softbox(s, (-7, my + 33, -17), (-3, my + 14, -44), 6, 5, (3.0, 2.85, 2.8), "fillw")
    return dict(cam=(.50, my + 1.95, 11.6), tgt=(.10, my + 10.6, -30), fov=54, env=E, sun=tuple(sun), sunc=(8.6, 7.0, 5.2), sunr=.010, fog=.0060, fogc=(.97, .94, .90), fogg=.35, fogbox=(-40, -30, -90, 40, 60, 13), depth=6, focus_on=7.0, clamp=6)
