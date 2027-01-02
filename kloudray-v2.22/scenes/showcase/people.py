"""People with faces: stylised heads, beards, athletes, kings, pieces. All shapes from code."""
from world import *


def skins(s, sat=1.0):
    for n, c in dict(sk1=(.62, .36, .24), sk2=(.40, .21, .125), sk3=(.20, .095, .055), sk4=(.74, .48, .35), sk5=(.30, .15, .085)).items(): s.mat(n, c, rough=.48, f0=.035, sss=.004)
    for n, c in dict(hblack=(.018, .014, .013), hbrown=(.085, .042, .022), hred=(.30, .085, .022), hgrey=(.36, .34, .31), hwhite=(.66, .63, .57), hblond=(.46, .29, .10)).items(): s.mat(n, c, rough=.55, f0=.05)
    s.mat("glint", (.95, .95, .95), e=(1.6, 1.6, 1.6)); s.mat("eyew", (.78, .76, .72), rough=.12, f0=.05); s.mat("lip", (.42, .17, .13), rough=.45); s.mat("pup", (.008, .007, .007), rough=.06, f0=.06)
    for n, c in dict(irb=(.07, .20, .34), irg=(.10, .24, .09), irh=(.20, .085, .025)).items(): s.mat(n, c, rough=.1, f0=.05)


def lock(s, a, b, c, d, r, mat, flat=.55, n=14, twist=0, end=.03, m=9):
    """A lock of hair: bezier spine, almond section."""
    t = np.linspace(0, 1, n)[:, None]; a, b, c, d = (A(q, float) for q in (a, b, c, d)); P = (1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    w = r * np.maximum(end, np.sin(np.pi * (.22 + .78 * t[:, 0])) ** .7); an = np.linspace(0, 2 * np.pi, m, endpoint=False); u = np.cross(T[0], (.3, .2, 1)); V, N = [], []
    for i in range(n): u = nz(u - T[i] * (u @ T[i])); v = np.cross(T[i], u); q = an + twist * t[i, 0]; V.append(P[i] + np.outer(np.cos(q) * w[i], u) + np.outer(np.sin(q) * w[i] * flat, v)); N.append(np.outer(np.cos(q) * flat, u) + np.outer(np.sin(q), v))
    V, N = np.concatenate(V), np.concatenate(N); s.mesh(V, [f for i in range(n - 1) for j in range(m) for f in ([i * m + j, i * m + (j + 1) % m, (i + 1) * m + j], [i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j])], mat, N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9))


def el(X, Y, Z, c, r): return (np.sqrt(((X - c[0]) / r[0]) ** 2 + ((Y - c[1]) / r[1]) ** 2 + ((Z - c[2]) / r[2]) ** 2) - 1) * min(r)


def cap_(X, Y, Z, a, b, r0, r1):
    a, b = A(a, float), A(b, float); v = b - a; t = np.clip(((X - a[0]) * v[0] + (Y - a[1]) * v[1] + (Z - a[2]) * v[2]) / (v @ v), 0, 1); return np.sqrt((X - a[0] - t * v[0]) ** 2 + (Y - a[1] - t * v[1]) ** 2 + (Z - a[2] - t * v[2]) ** 2) - (r0 + (r1 - r0) * t)


def face(s, pos, look=(0, 0, 1), up=(0, 1, 0), k=1.0, skin="sk1", iris="irb", hair="short", hm="hbrown", beard=None, bm=None, open_=.50, frown=.3, smile=0., jaw=0., age=0., gaze=(0, 0), nose=1.0, res=.0032, wide=1.0, seed=0, brows=True, ears=True, sink=0.):
    """Head about 0.24 tall before scaling by k. look: where the face points. gaze: where the eyes turn."""
    z = nz(look); y = nz(A(up, float) - z * np.dot(up, z)); R = frame(np.cross(y, z), y, z); o = s.sub(); o.smooth = True; rg = np.random.default_rng(seed); bm = bm or hm; W = wide; ex, ey, ez = .0325 * W, .008, .0725 - sink
    def fn(X, Y, Z):
        X = X / W; aX = np.abs(X); d = el(X, Y, Z, (0, .035, -.012), (.078, .100, .098)); d = smin(d, el(X, Y, Z, (0, -.056 - .012 * jaw, .020), (.060, .064, .066)), .025); d = smin(d, el(X, Y, Z, (0, -.103 - .016 * jaw, .052), (.026, .020, .022)), .020)
        d = smin(d, el(aX, Y, Z, (.045, -.020 + .004 * smile, .049), (.022, .020, .024)), .018); bz = .0785; d = smin(d, cap_(aX, Y, Z, (.006, .0315 - .010 * frown, bz + .004), (.046, .035 + .003 * frown, bz - .014), .0110, .0085), .012)
        d = -smin(-d, el(aX, Y, Z, (.033, .006, .0985), (.0215, .0165, .020)), .008)
        d = smin(d, cap_(X, Y, Z, (0, .022, .0835), (0, -.026, .1030 + .006 * nose), .0068 * nose, .0108 * nose), .010); d = smin(d, el(aX, Y, Z, (.0125 * nose, -.0335, .0935), (.0095, .0075, .0110)), .006); d = np.maximum(d, -el(aX, Y, Z, (.0070, -.0430, .0985), (.0042, .0040, .0060)))
        mw = .024 + .004 * smile; my = -.0675; cy = my + .007 * smile * (aX / mw) ** 2 * (aX < mw * 1.4); d = smin(d, el(X, Y, Z, (0, my, .071), (.034, .020, .017)), .010); gap = .0016 + .016 * jaw * np.sqrt(np.clip(1 - (aX / mw) ** 2, 0, 1)); d = np.maximum(d, -np.maximum.reduce([np.abs(Y - cy + .5 * (gap - .0016)) - gap, aX - mw, .070 - Z]))
        d = smin(d, np.maximum(np.abs(np.sqrt((aX - .0) ** 2 + 0) - 0) - mw * .86, np.sqrt((Y - cy - gap * .2 - .0062) ** 2 + (Z - .0865 + .35 * aX ** 2 / .024) ** 2) - .0044), .004); d = smin(d, np.maximum(aX - mw * .78, np.sqrt((Y - cy + gap * 1.5 + .0066) ** 2 + (Z - .0855 + .35 * aX ** 2 / .024) ** 2) - .0056), .004)
        if ears: q = el(aX, Y, Z, (.0805, .002, -.012), (.0085, .0290, .0180)); q = np.maximum(q, -el(aX, Y, Z, (.0890, .004, -.006), (.0060, .0190, .0105))); d = smin(d, q, .006)
        if age: a = np.exp(-((aX - .030 - .30 * np.maximum(0, -.02 - Y)) / .0028) ** 2) * (Y < -.022) * (Y > -.085) * (Z > .03); d = d + .0022 * age * a; d = d + .0016 * age * np.exp(-((np.sin((Y - .055) * 420)) / .5) ** 2) * (Y > .048) * (Y < .088) * (Z > .05)
        return d
    o.sdf(fn, (-.115 * W, -.155, -.125), (.115 * W, .15, .135), res, skin, pick=lambda c: ((np.abs(c[:, 1] + .0685 + .008 * jaw - .007 * smile * (np.abs(c[:, 0]) / .026 / W) ** 2) < .0125 + .010 * jaw) & (np.abs(c[:, 0]) < .0235 * W) & (c[:, 2] > .0800)).astype(int) if True else None, **{}) if False else o.sdf(fn, (-.115 * W, -.155, -.125), (.115 * W, .15, .135), res, skin, pick=lambda c: (((np.abs(c[:, 1] + .0685 + .008 * jaw - .007 * smile * (np.abs(c[:, 0]) / .026 / W) ** 2) < .0122 + .010 * jaw) & (np.abs(c[:, 0]) < .0225 * W) & (c[:, 2] > .0815)).astype(int), [skin, "lip"]))
    if jaw: o.box((0, -.060, .074), (.018 * W, .0045, .006), "eyew", bev=.002); o.box((0, -.070 - .012 * jaw, .060), (.022, .02, .01), "pup")
    for e in (-1, 1):
        c = A([e * ex, ey, ez]); g = nz((gaze[0], gaze[1], 1)); ball(o, c, .0142, "eyew", 22); u = nz(np.cross((0, 1, 0), g)); v = np.cross(g, u); t = np.linspace(0, 2 * np.pi, 27)
        for r, m, l, top in ((.0086, iris, .01150, .0149), (.0040, "pup", .01395, .0153)):
            P = [c + g * (l + (top - l) * f) + (u * np.cos(a) + v * np.sin(a)) * r * np.sqrt(1 - f) for f in (0, .35, .7, .93) for a in t[:-1]]; n_ = 26; o.mesh(np.vstack([P, c + g * top]), [q for j in range(3) for i in range(n_) for q in ([j * n_ + i, j * n_ + (i + 1) % n_, (j + 1) * n_ + i], [j * n_ + (i + 1) % n_, (j + 1) * n_ + (i + 1) % n_, (j + 1) * n_ + i])] + [[3 * n_ + i, 3 * n_ + (i + 1) % n_, 4 * n_] for i in range(n_)], m, np.tile(g, (4 * n_ + 1, 1)))
        ball(o, c + g * .0146 + u * -.0030 + v * .0034, .0010, "glint" if "glint" in o.names else "eyew", 6)
        def lid(X, Y, Z): q = np.sqrt(X * X + Y * Y + Z * Z); d = np.abs(q - .0153) - .0012; sl = Y - e * X * (-.16 + .22 * frown); return np.maximum(d, np.maximum(np.minimum(.0140 * open_ - sl, .0095 * open_ + sl + .0) if 0 else -np.maximum(sl - .0128 * open_, -.0088 * open_ - sl), -Z - .004))
        o.sdf(lid, (-.019,) * 3, (.019,) * 3, .0011, skin, c=c)
        if brows:
            for i in range(15): f = i / 14; x = .012 + .040 * f; yy = .0330 - .013 * frown * (1 - f) + .004 * np.sin(f * 2.4) + .003; p = A([e * x * W, yy, .0905 - .016 * f ** 2 - .004 * f]); lock(o, p, p + [e * .004, .002, .003], p + [e * .009, .002, .002], p + [e * .014, -.001 - .002 * f, -.001], .0036 * (1.1 - .5 * f) * (1.5 if age else 1), bm if age else hm, .7, 6, m=6)
    def shell(pad, groove, freq, cut):
        def fn2(X, Y, Z): d = np.minimum(el(X / W, Y, Z, (0, .035, -.012), (.078 + pad, .100 + pad, .098 + pad)), el(X / W, Y, Z, (0, -.02, -.03), (.072 + pad, .07 + pad, .066 + pad))); th = np.arctan2(X, Z + .01); ph = np.arctan2(Y - .02, np.hypot(X, Z)); d = d + groove * np.abs(np.sin(th * freq + 2.2 * np.sin(ph * 2.1) + 1.5 * fbA(f32(X * 30), f32(Y * 30), f32(Z * 30), 2))); return np.maximum(d, cut(X / W, Y, Z))
        return fn2
    hl = lambda X, Y, Z: np.minimum(np.maximum(Z - .046 - .35 * np.clip(.10 - Y, 0, 1) * -1 * 0, .066 - Y), np.maximum(Z + .000, -(Y + .030)) if 0 else .2)
    def hairline(low=-.045, side=.0, front=.076): return lambda X, Y, Z: np.minimum(np.maximum(front - Y - .10 * np.abs(X), -.2 + 0 * X), np.maximum(Z - side, low - Y))
    if hair == "short": o.sdf(shell(.010, .0035, 26, hairline()), (-.11 * W, -.07, -.14), (.11 * W, .165, .11), .0032, hm)
    elif hair == "fade": o.sdf(shell(.0045, .0012, 60, hairline(-.03, .012, .080)), (-.11 * W, -.07, -.13), (.11 * W, .155, .10), .003, hm)
    elif hair == "afro":
        def af(X, Y, Z): d = el(X, Y, Z, (0, .072, -.022), (.128, .112, .122)); return np.maximum(d + .012 * (fbA(f32(X * 60), f32(Y * 60), f32(Z * 60), 2) - .5), np.minimum(.062 - Y - .1 * np.abs(X), np.maximum(Z - .006, -.05 - Y)))
        o.sdf(af, (-.145, -.08, -.16), (.145, .20, .12), .0042, hm)
    elif hair in ("locs", "long", "pony", "bun"):
        o.sdf(shell(.011, .0045, 20 if hair == "locs" else 34, hairline(-.03, .004)), (-.11 * W, -.07, -.14), (.11 * W, .165, .11), .0032, hm)
        if hair == "locs":
            for i in range(46): a = rg.uniform(-2.3, 2.3) + np.pi; h = rg.uniform(.02, .11); r = .088 * np.sqrt(max(.1, 1 - ((h - .03) / .11) ** 2)); p = A([r * np.sin(a), h, -.015 + r * 1.15 * np.cos(a)]); q = A([np.sin(a), 0, np.cos(a)]); L = rg.uniform(.12, .22); sw = A(s.wind if hasattr(s, "wind") else (0, 0, 0)) if 0 else A([0, 0, 0]); lock(o, p, p + q * .03 + [0, .005, 0], p + q * .035 + [0, -L * .6, -.01], p + q * .028 + [0, -L, -.012], .0078, hm, .95, 10, end=.55, m=7)
        elif hair == "long":
            for i in range(54): a = np.pi + np.linspace(-2.25, 2.25, 54)[i]; p = A([.060 * np.sin(a), .105, -.015 + .070 * np.cos(a)]); q = A([np.sin(a), 0, np.cos(a)]); L = rg.uniform(.24, .34); lock(o, p, p + q * .050 + [0, -.03, 0], p + q * .052 + [0, -L * .55, 0], p + q * (.038 + rg.uniform(0, .03)) + [rg.normal(0, .01), -L, 0], .0165, hm, .5, 12, rg.uniform(-.6, .6))
        else:
            b = A([0, .10 if hair == "bun" else .07, -.125]); ball(o, b, .036, hm, 18)
            if hair == "pony": [lock(o, b, b + [rg.normal(0, .01), .01, -.06], b + [rg.normal(0, .03), -.10, -.09], b + [rg.normal(0, .035), -.24 - .05 * rg.random(), -.06], .016, hm, .6, 12) for _ in range(12)]
    if beard:
        n, L, spread = dict(stubble=(0, 0, 0), short=(150, .035, .012), full=(230, .11, .025), long=(300, .26, .035), king=(360, .34, .05))[beard]
        def base(X, Y, Z): d = np.minimum(el(X / W, Y, Z, (0, -.056, .020), (.066, .070, .072)), el(X / W, Y, Z, (0, -.103, .052), (.032, .027, .029))); m = np.maximum.reduce([np.abs(X / W) - .030, np.abs(Y + .072) - .0125, .07 - Z]); return np.maximum(np.maximum(d + .003 * np.abs(np.sin(X * 500 + 3 * np.sin(Y * 90))), np.minimum(Y + .030 + .55 * np.clip(.055 - np.abs(X / W), -.05, .03), .012 - Z) if 0 else Y + .040 - .9 * np.clip(np.abs(X / W) - .038, 0, .05)), -m)
        o.sdf(base, (-.09 * W, -.15, -.04), (.09 * W, .03, .115), .003, bm)
        for i in range(n):
            a = rg.uniform(-1.45, 1.45); h = rg.random(); x = np.sin(a); p = A([x * (.062 - .018 * h) * W, -.050 - .062 * h + .035 * abs(x) ** 2, .020 + np.cos(a) * (.066 - .006 * h)]); q = nz((x * .8, -.25, np.cos(a))); ll = L * rg.uniform(.55, 1.0) * (1 - .55 * abs(x)) * (.5 + .5 * h); tip = p + A([-x * .030 * (L > .1) + rg.normal(0, spread * .35), -ll, .25 * spread + .018 * np.cos(a)]); lock(o, p - q * .006, p + q * (.012 + spread * .35), p + q * (.014 + spread * .6) + [0, -ll * .55, 0], tip, rg.uniform(.0050, .0085) * (1 + (L > .1) * .45), bm, .6, 11 if L > .1 else 7, rg.uniform(-1, 1), m=6)
        for e in (-1, 1):
            for i in range(13 if L > .05 else 8): f = i / 12; p = A([e * (.002 + .016 * f) * W, -.0535 - .003 * f, .0955 - .004 * f]); ll = (.020 + .030 * (L > .05) + .035 * (L > .2)) * rg.uniform(.7, 1.1); lock(o, p, p + [e * .010, .001, .006], p + [e * .024, -.006 - ll * .3, .002], p + [e * (.026 + .010 * f), -.010 - ll, -.006], .0052, bm, .65, 9, m=6)
    s.add(o.merge(), pos, R=R, scale=k); return lambda p: A(pos) + k * R @ A(p, float)


def hand(s, W, d, palm, mat="sk1", curl=.3, spread=.5, k=1.0, side=1, res=.0042):
    """Open hand. W wrist, d where the fingers go, palm the way the palm faces."""
    d = nz(d); n = nz(A(palm, float) - d * np.dot(palm, d)); u = np.cross(d, n) * side; W = A(W, float); pr = [(W - d * .01 * k, W + d * .05 * k, .026 * k, .034 * k, .02)]
    for i, (x, L) in enumerate(((-.026, .070), (-.009, .080), (.009, .076), (.026, .060))):
        b = W + d * .082 * k + u * x * k; f = nz(d + u * x * 9 * spread); p = [b]; 
        for j in range(3): f = nz(f + n * curl * (.5 + .4 * j)); p.append(p[-1] + f * L * k * (.46, .30, .24)[j])
        pr.append((W + d * .03 * k + u * x * .8 * k, b, .0150 * k, .0115 * k, .015)); pr += [(a, c, (.0108 - .0011 * j) * k, (.0098 - .0011 * j) * k, .004) for j, (a, c) in enumerate(zip(p, p[1:]))]
    t0 = W + d * .025 * k - u * .026 * k; t1 = t0 + nz(-u * .9 + d * .6 + n * .5) * .040 * k; pr += [(W + d * .015 * k, t0, .020 * k, .017 * k, .015), (t0, t1, .0145 * k, .0120 * k, .006), (t1, t1 + nz(d + n * .35 - u * .15) * .032 * k, .0118 * k, .0092 * k, .004)]
    limbs(s, pr, mat, res=res * k, wob=0, R=np.eye(3))


def athlete(s, pos=(0, 0, 0), yaw=0, pelvis=(0, .95, 0), chest=None, look=(0, 0, 1), head=None, twist=0, lh=None, rh=None, lf=(.13, 0, .05), rf=(-.13, 0, -.08), lfd=(0, 0, 1), rfd=(0, 0, 1), lkp=None, rkp=None, le=(.6, -.4, -.5), re=(-.6, -.4, -.5), ld=None, rd=None, lp=(0, 0, 1), rp=(0, 0, 1),
            skin="sk2", jersey="jerA", trim="jerAt", shorts="jerAs", shoe="shoeA", sole="shoeS", R=None, scale=1.0, fc={}, num=None, band_=None, sleeve=None, tights=None, curl=(.3, .3), wind=(0, 0, 0), big=1.0, res=.0085, sock="sockw"):
    """A basketball player: muscle, loose jersey and shorts, proper shoes. Feet are ankle targets in the air or on the ground."""
    o = s.sub(); o.smooth = True; P = A(pelvis, float); C = A(chest if chest is not None else P + [0, .44, .02], float); up = nz(C - P); sd = nz(rot("y", twist) @ A([1., 0, 0])); sd = nz(sd - up * (sd @ up)); fw = np.cross(sd, up); T = frame(sd, up, fw); W = lambda x, y, z: C + T @ A([x, y, z], float); B = big; HD = A(head if head is not None else C + up * .318 + fw * .035, float)
    # skin: neck, arms with muscle, legs
    pr = [(W(0, .10, -.005), HD - up * .06, .062 * B, .054, .03)] + [(W(.05 * e, .12, -.02), W(.17 * e, .075, 0), .062, .066, .04) for e in (-1, 1)]; hands = {}
    for e, h, pole in ((1, lh, le), (-1, rh, re)):
        h = A(h if h is not None else W(.30 * e, -.45, .1), float); S = W(.195 * e * B ** .5, .065, 0); E_, H_ = ik(S, h, .315, .285, pole); v, w_ = nz(E_ - S), nz(H_ - E_); pr += [(S - v * .01, S + v * .10, .074 * B, .062 * B, .03), (S + v * .08, E_ - v * .05, .056 * B, .046 * B, .03), (E_ - v * .05, E_ + w_ * .02, .044, .044, .025), (E_ + w_ * .02, E_ + w_ * .11, .048 * B, .046 * B, .025), (E_ + w_ * .11, H_, .044, .028, .03)]; hands[e] = (S, E_, H_, w_)
    limbs(o, pr, skin, res=res * .8, wob=.002, R=np.eye(3))
    for e, dd, pp, cu in ((1, ld, lp, curl[0]), (-1, rd, rp, curl[1])): S, E_, H_, w_ = hands[e]; hand(o, H_, dd if dd is not None else w_, pp, skin, cu, side=e, k=1.05)
    if sleeve: S, E_, H_, w_ = hands[sleeve]; v = nz(E_ - S); cloth_(o, [(S + v * .13, E_, .058 * B, .050, .02), (E_, E_ + w_ * .2, .051 * B, .040, .02)], trim, .006, .003)
    if band_: S, E_, H_, w_ = hands[band_]; o.tube([H_ - w_ * .060, H_ - w_ * .015], [.0345, .0345], "sockw", 22)
    legs = {}; pl = []; pc = []
    for e, ft, fd, kp in ((1, lf, lfd, lkp), (-1, rf, rfd, rkp)):
        hip = P + sd * .095 * e * B ** .5 - up * .05; fd = nz(fd); K, N = ik(hip, A(ft, float) + [0, .10, 0], .475, .455, kp if kp is not None else fw); u, v = nz(K - hip), nz(N - K); bk = nz(-(nz(u - v) if np.linalg.norm(u - v) > .1 else fw)); legs[e] = (hip, K, N, fd, u, v); pl += [(hip, K, .098 * B, .066, .04), (K, K + v * .04, .064, .062, .03), (K + v * .05 + bk * .012, K + v * .20 + bk * .020, .060 * B, .057 * B, .035), (K + v * .20 + bk * .012, N, .052, .038, .035)]; pc.append((e, hip, K, u))
    limbs(o, pl, tights or skin, res=res * .8, wob=.002, R=np.eye(3))
    # jersey, hem out over the shorts
    def jer(X, Y, Z):
        q = np.sqrt((X / (.188 * B)) ** 2 + (Z / .142) ** 2); t = np.clip((-Y - .02) / .48, 0, 1); d = (q - (1 - .06 * np.sin(t * np.pi) + .05 * t + .085 * np.clip(t - .55, 0, 1) / .45)) * .15; d = np.maximum(d, np.maximum(Y - .135 + .9 * np.maximum(0, np.abs(X) - .07) * .4, -(Y + .50))); d = np.maximum(d, .098 - np.sqrt((np.abs(X) - .258 * B ** .5) ** 2 + (Y - .045) ** 2 * .7)); d = np.maximum(d, .072 - np.sqrt(X ** 2 + (Y - .150) ** 2 + (Z - .03) ** 2 * .35)); f = fbA(f32(X * 9 + pos[0] * 3), f32(Y * 7), f32(Z * 9), 3); return d - .017 * ((1 - np.abs(f * 2 - 1)) ** 2 - .4) * (.35 + t)
    def jp(c): e = np.sqrt((np.abs(c[:, 0]) - .258 * B ** .5) ** 2 + (c[:, 1] - .045) ** 2 * .7); n = np.sqrt(c[:, 0] ** 2 + (c[:, 1] - .150) ** 2 + (c[:, 2] - .03) ** 2 * .35); return ((e < .112) | (n < .084) | (np.abs(np.abs(c[:, 0]) - .165 * B) < .012) * (c[:, 1] < -.02)).astype(int), [jersey, trim]
    o.sdf(jer, (-.27 * B, -.54, -.22), (.27 * B, .17, .22), res * .85, jersey, R=T, c=C, pick=jp)
    if num is not None:
        seg = {0: "abcdef", 1: "bc", 2: "abged", 3: "abgcd", 4: "fgbc", 5: "afgcd", 6: "afgedc", 7: "abc", 8: "abcdefg", 9: "abcdfg"}; w, h = .034, .046; L = dict(a=((-w, h), (w, h)), b=((w, h), (w, 0)), c=((w, 0), (w, -h)), d=((-w, -h), (w, -h)), e=((-w, 0), (-w, -h)), f=((-w, h), (-w, 0)), g=((-w, 0), (w, 0)))
        for sg, zz, k_ in ((1, 1, .9), (-1, -1, 1.45)):
            ds = [int(c) for c in str(num)]
            for i, dg in enumerate(ds):
                for c in seg[dg]:
                    (x0, y0), (x1, y1) = L[c]; cx = (i - (len(ds) - 1) / 2) * .100 * k_; pts = [W(sg * (cx + x * k_), -.10 + y * k_, zz * (.1535 * np.sqrt(max(.1, 1 - ((cx + x * k_) / (.20 * B)) ** 2)) + .004)) for x, y in ((x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2), (x1, y1))]; o.tube(pts, .0095 * k_, trim, 8)
    for e, hip, K, u in pc:   # shorts: two wide legs joined at the waist
        pass
    def sh(X, Y, Z):
        d = None
        for e, hip, K, u in pc: L = .30; t = np.clip((X - hip[0]) * u[0] + (Y - hip[1]) * u[1] + (Z - hip[2]) * u[2], -.015, L); q = np.sqrt((X - hip[0] - t * u[0]) ** 2 + (Y - hip[1] - t * u[1]) ** 2 + (Z - hip[2] - t * u[2]) ** 2); al = (X - hip[0]) * u[0] + (Y - hip[1]) * u[1] + (Z - hip[2]) * u[2]; f = fbA(f32(X * 11), f32(Y * 7 + e), f32(Z * 11), 3); q = q - (.118 * B + .022 * np.clip(t / L, 0, 1)) - .020 * ((1 - np.abs(f * 2 - 1)) ** 2 - .4); q = np.maximum(q, al - L + .012 * np.sin(X * 40)); d = q if d is None else smin(d, q, .018)
        w = np.sqrt((X - P[0]) ** 2 + (Z - P[2]) ** 2) - .136 * B; w = np.maximum(w, np.abs(Y - P[1] - .02) - .09); d = smin(d, w, .04); in_ = None
        for e, hip, K, u in pc: al = (X - hip[0]) * u[0] + (Y - hip[1]) * u[1] + (Z - hip[2]) * u[2]; q = np.sqrt((X - hip[0] - al * u[0]) ** 2 + (Y - hip[1] - al * u[1]) ** 2 + (Z - hip[2] - al * u[2]) ** 2) - .121 * B; q = np.maximum(q, .215 - al); in_ = q if in_ is None else np.minimum(in_, q)
        return np.maximum(d, -in_)
    lo = np.min([np.minimum(h_, k_) for _, h_, k_, _ in pc], 0) - .22; hi = np.max([np.maximum(h_, k_) for _, h_, k_, _ in pc], 0) + .22; lo = np.minimum(lo, P - .22); hi = np.maximum(hi, P + .16)
    def sp(c): r = np.full(len(c), 9.); [np.minimum(r, np.where(np.linalg.norm(c - h_ - u * ((c - h_) @ u)[:, None], axis=1) < .24, np.abs((c - h_) @ u - .318), 9.), out=r) for _, h_, _, u in pc]; return (r < .016).astype(int), [shorts, trim]
    o.sdf(sh, lo, hi, res * .95, shorts, pick=sp)
    for e, (hip, K, N, fd, u, v) in legs.items():
        cloth_(o, [(N - v * .13, N + v * .01, .045, .043, .01)], sock, .006, .003); q = nz(np.cross((0, 1, 0), fd) if abs(fd[1]) < .9 else np.cross(v, fd)); dn = nz(v - fd * (v @ fd)); Q = frame(np.cross(-dn, fd), -dn, fd)
        def boot(X, Y, Z): d = cap_(X, Y, Z, (0, -.055, -.045), (0, -.064, .110), .046, .040); d = smin(d, cap_(X, Y, Z, (0, -.03, -.035), (0, .035, -.022), .047, .043), .03); d = np.maximum(d, Y - .040); d = np.maximum(d, -cap_(X, Y, Z, (0, .0, -.022), (0, .10, -.016), .036, .038)); return np.maximum(d, -(Y + .092))
        o.sdf(boot, (-.07, -.11, -.12), (.07, .06, .18), .0055, shoe, R=Q, c=N, pick=lambda c: (np.select([(c[:, 1] > -.045) & (c[:, 2] < -.045), np.abs(c[:, 1] + .03 - .35 * (c[:, 2] - .03)) < .010], [1, 1], 0), [shoe, trim])); o.hull(A([N + Q @ A([x * w, y, z]) for x in (-1, 1) for w, z in ((.036, -.100), (.050, -.05), (.046, .03), (.052, .10), (.034, .160)) for y in (-.108, -.080)]), sole)
        for i in range(5): z_ = .005 + .020 * i; o.tube([N + Q @ A([x, -.012 - .34 * (z_ - .0) - .45 * x * x / .05, z_ + .012]) for x in (-.026, -.012, 0, .012, .026)], .0034, "sockw", 6)
    face(o, HD, look, skin=skin, res=.0036, **{'sink': .0035, 'open_': .40, **fc}); s.add(o.merge(), pos, R=rot("y", yaw) if R is None else R, scale=scale)


def cloth_(s, prims, mat, res, amp=.01):
    from soldier import cloth_sdf
    cloth_sdf(s, prims, mat, res, amp)


def basketball(s, p, r=.121, R=None, mat="bball", seam="bseam"):
    ball(s, p, r, mat, 40); R = np.eye(3) if R is None else R; t = np.linspace(0, 2 * np.pi, 61); q = lambda P: [A(p) + R @ A(v) * r * 1.0 for v in P]
    s.tube(q([(np.cos(a), np.sin(a), 0) for a in t]), .0032 * r / .121, seam, 6, cap=False); s.tube(q([(0, np.sin(a), np.cos(a)) for a in t]), .0032 * r / .121, seam, 6, cap=False)
    for e in (-1, 1): s.tube(q([nz((e * (.62 + .22 * np.cos(2 * a)), .78 * np.sin(a), .78 * np.cos(a))) for a in t]), .0032 * r / .121, seam, 6, cap=False)
