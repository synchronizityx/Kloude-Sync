"""Racing machines of our own. One body, many colours, and a cute setting that gives them ears and faces."""
import os
from people import *
CUTE = os.environ.get("CUTE") == "1"


def car_mats(s, paints):
    M = s.mat
    for n, c in paints.items(): M("p_" + n, c, rough=.30, f0=.05, coat=1.0)
    M("canopy", (.010, .014, .020), rough=.05, f0=.09, coat=.6); M("carbon", (.022, .023, .026), rough=.34, f0=.06, coat=.35); M("tyre", (.022, .022, .024), rough=.75, tex="wear", tscale=.3); M("rimc", (.55, .55, .57), rough=.22, metal=1); M("rimd", (.10, .10, .11), rough=.28, metal=1); M("hl", (0, 0, 0), e=(26, 29, 34)); M("tl", (0, 0, 0), e=(34, 2.2, 1.4)); M("und", (0, 0, 0), e=(2, 12, 16)); M("exh", (0, 0, 0), e=(9, 14, 40)); M("exw", (0, 0, 0), e=(34, 18, 7)); M("spk", (0, 0, 0), e=(40, 17, 4)); M("earin", (.95, .50, .58), rough=.6); M("wht", (.93, .93, .92), rough=.4, coat=.5); M("blk", (.012, .012, .016), rough=.12, f0=.06, coat=.6); M("blush", (.98, .46, .50), rough=.6)


def cute_mats(s):
    if CUTE: [s.mat(n, c, rough=.6) for n, c in dict(carbon=(.30, .22, .38), canopy=(.16, .24, .46), rimc=(.95, .93, .97), rimd=(.80, .74, .88), tyre=(.20, .16, .26)).items()]


CAST = ("p_", "wht", "blk", "tyre", "rim", "canopy", "carbon", "blush", "earin")


def smax(a, b, k): return -smin(-a, -b, k)


def racer(s, pos, R=None, paint="red", trim="wht", steer=0, spin=0, num=None, res=.020, boost=False, cute=None, squash=0.0):
    """4.5 m machine, nose toward +z: wasp waist, four pods for wheels, one teardrop canopy, a hoop for a tail."""
    cute = CUTE if cute is None else cute; o = s.sub(); o.smooth = True; X_, ZF, ZR, RW = .82, 1.36, -1.30, .36
    def body(X, Y, Z):
        aX = np.abs(X); zz = Z / 2.25; hull_ = np.maximum(np.abs(Y - .36 - .05 * np.clip(-zz, 0, 1)) - (.155 - .085 * np.clip(zz, 0, 1) ** 2 + .05 * np.clip(-zz, 0, 1)), aX - (.60 - .30 * np.clip(zz - .30, 0, 1) ** .9 - .16 * np.exp(-((Z + .05) / .55) ** 2) + .06 * np.clip(-zz, 0, 1))); hull_ = smax(hull_, np.abs(Z + .03) - 2.12, .12)
        d = hull_ - .035; d = smin(d, el(X, Y, Z, (0, .55, -.30), (.40, .30, 1.18)), .12); d = smin(d, el(X, Y, Z, (0, .58, -1.25), (.20, .26, .95)), .14)
        for zc, rx, ry, rz, yc in ((ZF, .205, .30, .62, .44), (ZR, .245, .36, .72, .47)): d = smin(d, el(aX, Y, Z, (X_, yc, zc - .03), (rx, ry, rz)), .085)
        d = smin(d, np.maximum(el(aX, Y, Z, (.66, .30, .02), (.28, .125, 1.15)), -(Y - .16)), .06); d = smax(d, -(np.sqrt((Y - .34) ** 2 + (Z - ZF) ** 2) - RW - .045 + .6 * np.maximum(0, .58 - aX)), .015); d = smax(d, -(np.sqrt((Y - .36) ** 2 + (Z - ZR) ** 2) - RW - .055 + .6 * np.maximum(0, .56 - aX)), .015)
        d = smax(d, -el(aX, Y, Z, (.60, .50, -.52), (.11, .12, .52)), .02); d = smax(d, -np.maximum(np.abs(aX - .30) - .16, np.maximum(np.abs(Y - .33) - .050, 1.72 - Z)), .015); d = smax(d, -(Y - .135), .01); d = smax(d, -np.maximum(np.abs(aX - .33) - .17, np.maximum(np.abs(Y - .40) - .085, Z + 2.00)), .015); g = np.abs(aX - .255 - .05 * zz) - .004; return smax(d, -np.maximum(g, np.maximum(np.abs(Z - 1.05) - .42, -(d + .012))), .003)
    def lab(c): aX = np.abs(c[:, 0]); st = (np.abs(aX - .115 - .02 * c[:, 2]) < .034) & (c[:, 1] > .40); lo = c[:, 1] < .225; side = (aX > .70) & (np.abs(c[:, 1] - .47 - .05 * np.sin(c[:, 2] * 2)) < .020); return np.select([lo, st | side], [1, 2], 0), ["p_" + paint, "carbon", trim]
    o.sdf(body, (-1.16, .06, -2.34), (1.16, 1.05, 2.34), res, "p_" + paint, pick=lab)
    def glass(X, Y, Z): d = el(X, Y, Z, (0, .60, .04), (.335, .300, .86)); return np.maximum(d, .595 - .05 * Z - Y)
    o.sdf(glass, (-.40, .5, -.95), (.40, .95, 1.0), .014, "canopy")
    for e in (-1, 1):
        for zc, yy, st in ((ZF, .34, steer), (ZR, .36, 0)):
            Q = rot("y", st); c = A([e * (X_ + .035), yy, zc]); ax = Q @ A([e, 0, 0]); k = 1.0; o.lathe([(.20, .105), (.27, .118), (.325, .112), (.352, .085), (.358, .0), (.352, -.085), (.325, -.112), (.26, -.118)], c, "tyre", 52, axis=ax); o.lathe([(.262, .100), (.276, .112), (.270, .06), (.255, -.05)], c, "p_" + paint if zc < 0 else "rimc", 48, axis=ax); o.lathe([(0, .0), (.25, .0)], c, "carbon", 32, axis=ax); o.lathe([(0, .100), (.032, .098), (.046, .080), (.050, .03)], c, "rimc", 20, axis=ax); u = Q @ A([0, 1., 0]); w = np.cross(ax, u)
            for i in range(7):
                a = spin + 2 * np.pi * i / 7; d = u * np.cos(a) + w * np.sin(a); t = -u * np.sin(a) + w * np.cos(a); o.hull(A([c + d * r + t * g * wd + ax * h for r, wd, h0 in ((.035, .020, .075), (.262, .036, .085)) for g in (-1, 1) for h in (h0, h0 - .03)]), "rimc" if not cute else "wht")
            o.lathe([(.07, .01), (.19, .01), (.19, .03), (.07, .03)], c, "rimc", 30, axis=ax)
        if not cute: o.hull(A([(e * x, y, z) for x, y, z in ((.60, .485, 1.86), (.92, .500, 1.66), (.60, .505, 1.855), (.92, .520, 1.655), (.62, .49, 1.82), (.90, .505, 1.62))]), "hl"); o.hull(A([(e * x, y, z) for x, y, z in ((.60, .435, 1.90), (.82, .445, 1.79), (.60, .445, 1.895), (.82, .455, 1.785), (.62, .44, 1.86))]), "hl")
        o.tube([(e * (.56 + .40 * np.sin(a)), .60 + .10 * np.cos(a) * .6, -1.965 + .05 * np.cos(a * 2) - .02) for a in np.linspace(-.2, 1.5, 12)], .0155, "tl", 7); o.hull(A([(e * x, y, z) for x in (1.02, 1.06) for y, z in ((.16, 1.0), (.16, -.85), (.20, 1.0), (.20, -.85))]), "carbon"); o.hull(A([(e * (.44 + .30 * f), .74 - .02 * f + y, .52 + z) for f in (0, 1) for y in (-.012, .012) for z in (-.02, .02)]), "carbon"); ball(o, (e * .80, .735, .50), (.075, .045, .055), "p_" + paint, 14)
        for i in range(0 if cute else 4): o.hull(A([(e * (.14 + .12 * i) + g * .006, y, z) for g in (-1, 1) for y, z in ((.10, -1.7), (.10, -2.22), (.27, -2.22), (.16, -1.7))]), "carbon")
        o.lathe([(.040, -.05), (.058, -.02), (.060, .05), (.050, .055), (.046, 0)], (e * .17, .40, -2.17), "rimc", 22, axis=(0, 0, -1)); o.lathe([(0, 0), (.046, 0)], (e * .17, .40, -2.155), "exh" if boost else "tl", 18, axis=(0, 0, -1))
    if not cute: o.box((0, .125, 2.02), (.80, .010, .11), "carbon", bev=.005); [o.box((e * .79, .165, 2.00), (.008, .045, .11), "carbon", bev=.004) for e in (-1, 1)]
    o.box((0, .115, -.1), (.62, .02, 1.85), "carbon")
    a = np.linspace(-.20, np.pi + .20, 40); V = [(.86 * np.cos(q), .70 + .40 * np.sin(q), -1.92 - .10 * np.sin(q)) for q in a]; cute and o.tube(V, .060, trim, 14)   # tail hoop
    for p, q in (() if cute else zip(V, V[1:])): o.hull(A([A(v) * [k, 1, 1] + A([0, (k - 1) * .5, z]) for v in (p, q) for k in (.985, 1.02) for z in (-.15, .15)]), "carbon" if not cute else trim)
    o.tube([A(v) + [0, 0, -.155] for v in V[6:-6]], .008, "tl", 6)
    if num is not None:
        seg = {0: "abcdef", 1: "bc", 2: "abged", 3: "abgcd", 4: "fgbc", 5: "afgcd", 6: "afgedc", 7: "abc", 8: "abcdefg", 9: "abcdfg"}; w, h = .055, .075; L = dict(a=((-w, h), (w, h)), b=((w, h), (w, 0)), c=((w, 0), (w, -h)), d=((-w, -h), (w, -h)), e=((-w, 0), (-w, -h)), f=((-w, h), (-w, 0)), g=((-w, 0), (w, 0)))
        for side in (-1, 1): pass
    if cute:   # big shiny eyes in the nose, blush, ears, a smile
        for e in (-1, 1):
            c = A([e * .48, .56, 1.80]); n = nz((e * .22, .34, 1)); u = nz(np.cross((0, 1, 0), n)); v = np.cross(n, u); disc_ = lambda c_, ru, rv, m, l: o.mesh(np.vstack([[c_ + u * ru * np.cos(t) * np.sqrt(1 - f) + v * rv * np.sin(t) * np.sqrt(1 - f) + n * (l + .06 * f) for f in (0, .4, .8) for t in np.linspace(0, 2 * np.pi, 33)[:-1]], c_ + n * (l + .068)]), [q for j in range(2) for i in range(32) for q in ([j * 32 + i, j * 32 + (i + 1) % 32, (j + 1) * 32 + i], [j * 32 + (i + 1) % 32, (j + 1) * 32 + (i + 1) % 32, (j + 1) * 32 + i])] + [[64 + i, 64 + (i + 1) % 32, 96] for i in range(32)], m, np.tile(n, (97, 1)))
            disc_(c, .215, .235, "wht", .0); disc_(c - v * .01, .165, .195, "blk", .018); disc_(c - v * .075, .115, .085, "p_" + ("sky" if "p_sky" in o.names else paint), .032); disc_(c + v * .075 - u * .055, .060, .066, "wht", .055); disc_(c - v * .065 + u * .062, .026, .030, "wht", .055); disc_(A([e * .80, .43, 1.74]), .085, .045, "blush", .03)
            b = A([e * .33, .86, -.42]); m = nz((e * .30, 1, -.06)); tip = b + m * .46; r = .175; fr = nz(np.cross(m, (0, 0, 1))); o.hull(A([b + fr * r * np.cos(t) + A([0, 0, 1]) * .085 * np.sin(t) for t in np.linspace(0, 6.28, 20)] + [tip + fr * .03 * np.cos(t) + A([0, 0, 1]) * .03 * np.sin(t) for t in np.linspace(0, 6.28, 8)] + [b + m * .25 + fr * r * .80 * np.cos(t) + A([0, 0, 1]) * .075 * np.sin(t) for t in np.linspace(0, 6.28, 16)]), "p_" + paint); o.hull(A([b + m * .05 + fr * r * .60 * g + A([0, 0, .088]) for g in (-1, 1)] + [b + m * .34 + A([0, 0, .075])] + [b + m * .05 + fr * r * .55 * g + A([0, 0, .06]) for g in (-1, 1)]), "earin")
        [o.tube([(e * .085 + x, .338 - .050 * np.sqrt(max(0, 1 - (x / .085) ** 2)), 2.235 - .25 * x * x) for x in np.linspace(-.085, .085, 15)], .0085, "blk", 8) for e in (-1, 1)]; ball(o, (0, .375, 2.225), (.050, .034, .030), "blush", 14); tl_ = [A([.34 * np.sin(g * 5.2) * g ** .7, .62 + 1.06 * g ** .9, -2.05 - .46 * np.sin(g * 2.9)]) for g in np.linspace(0, 1, 30)]; o.tube(tl_, [.050 + .070 * np.sin(g * 2.6) for g in np.linspace(0, 1, 30)], "p_" + paint, 18); ball(o, tl_[-1] + A([0, .05, .01]), (.105, .15, .105), "wht", 20)
    s.add(o.merge(), pos, R=np.eye(3) if R is None else R)


def buddy(s, pos, R, fur="wht", scarf="p_sky", k=1.0):
    """The co-pilot for the cute setting: a round puffball with stubby paws, leaf-shaped ears and a flying scarf. Looks along +z of R."""
    o = s.sub(); o.smooth = True; ball(o, (0, .20, 0), (.235, .215, .215), fur, 30); ball(o, (0, .52, .02), (.285, .245, .250), fur, 34)
    for e in (-1, 1):
        b = A([e * .135, .715, 0]); m = nz((e * .42, 1, -.10)); [o.tube([b + m * q for q in (0, .05, .11, .17, .215, .235)], [.050 * w, .074 * w, .080 * w, .062 * w, .030 * w, .004], c, 16) if not z else o.tube([b + m * q + A([0, 0, z]) for q in (.04, .09, .14, .185)], [.022, .040, .034, .006], c, 14) for c, w, z in ((fur, 1, 0), ("earin", 1, .052))]
        q = nz((e * .40, .06, 1)); u = nz(np.cross((0, 1, 0), q)); v = np.cross(q, u); c = A([0, .52, .02]) + q * A([.285, .245, .250]) * .985
        for (du, dv), (ru, rv), l, mm in (((0, 0), (.050, .066), .004, "blk"), ((0, -.022), (.034, .026), .010, "p_sky"), ((-.016 , .024), (.020, .023), .016, "wht"), ((.018, -.026), (.009, .010), .016, "wht")): t_ = np.linspace(0, 2 * np.pi, 29)[:-1]; P = np.vstack([c + u * (du + ru * np.cos(t_))[:, None] + v * (dv + rv * np.sin(t_))[:, None] + q * l, c + u * du + v * dv + q * (l + .010)]); o.mesh(P, [[i, (i + 1) % 28, 28] for i in range(28)], mm, np.tile(q, (29, 1)))
        bq = nz((e * .78, -.18, 1)); ball(o, A([0, .52, .02]) + bq * A([.285, .245, .250]) * .97, (.040, .026, .018), "blush", 14); ball(o, (e * .195, .285, .125), (.062, .058, .070), fur, 16); ball(o, (e * .105, .040, .165), (.070, .050, .085), fur, 16)
        o.tube([(e * .021 + x, .470 - .016 * np.sqrt(max(0, 1 - (x / .021) ** 2)), .2735) for x in np.linspace(-.021, .021, 9)], .0052, "blk", 7)
    ball(o, (0, .492, .272), (.020, .014, .012), "blush", 12)
    th = np.linspace(0, 2 * np.pi, 34); o.tube([(.185 * np.cos(a), .345 + .012 * np.sin(3 * a), .01 + .172 * np.sin(a)) for a in th], .042, scarf, 12, cap=False); g = np.linspace(0, 1, 20); V = np.array([A([-.15 - .62 * a, .34 + .10 * np.sin(a * 5) + .10 * a + h * (.060 + .025 * a), .02 - .10 * a]) for a in g for h in (-1, 1)]); o.mesh(V, [f for i in range(19) for f in ([2 * i, 2 * i + 1, 2 * i + 2], [2 * i + 1, 2 * i + 3, 2 * i + 2], [2 * i + 2, 2 * i + 1, 2 * i], [2 * i + 2, 2 * i + 3, 2 * i + 1])], scarf)
    s.add(o.merge(), pos, R=R, scale=k)


def track(s, C, U, W=7.0, road="tarmac", n=None, kerb=("kR", "kW"), rail="rail", rg=None, thick=.45, lines="paintw", glow=None, kw=.55):
    """A road sheet along points C with up-vectors U. Kerbs, white lines, low rails, a body underneath."""
    C, U = A(C, float), A(U, float); n = len(C); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); U = U - T * (U * T).sum(1, keepdims=True); U /= np.linalg.norm(U, axis=1, keepdims=True); S = np.cross(U, T); ln = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; h = W / 2
    def strip(a, b, ha, hb, mat, i0=0, i1=None, loc=True): i1 = i1 or n; V = np.concatenate([np.stack([C[i] + S[i] * a + U[i] * ha, C[i] + S[i] * b + U[i] * hb]) for i in range(i0, i1)]); N = np.repeat(U[i0:i1], 2, 0); m = i1 - i0; F = [q for i in range(m - 1) for q in ([2 * i, 2 * i + 1, 2 * i + 2], [2 * i + 1, 2 * i + 3, 2 * i + 2])]; Lc = np.concatenate([np.stack([[a, 0, ln[i]], [b, 0, ln[i]]]) for i in range(i0, i1)]); s.mesh(V, F, mat, N if abs(ha - hb) < 1e-6 else None, local=Lc)
    strip(h, -h, 0, 0, road)
    for e in (-1, 1): strip(e * (h - .55), e * (h - .72), .006, .006, lines); strip(e * (h + kw + .05), e * (h + kw + .05), .09, -thick, "under"); strip(e * h, e * h * .2, -thick * .2, -thick, "under")
    strip(h + kw, -h - kw, -thick * .6, -thick * .6, "under"); k = 0
    while k < n - 1:
        j = k
        while j < n - 1 and ln[j] - ln[k] < 1.3: j += 1
        for e in (-1, 1): strip(e * h, e * (h + kw), .01, .085, kerb[int(ln[k] / 1.3) % 2], k, j + 1); int(ln[k] / 1.3) % 4 == 0 and strip(.07, -.07, .006, .006, lines, k, j + 1)
        k = j
    for e in (-1, 1):
        for y in (.48, .78): s.tube([C[i] + S[i] * e * (h + kw + .16) + U[i] * y for i in range(0, n, 2)], .045, rail, 6)
        glow and s.tube([C[i] + S[i] * e * (h + kw + .12) + U[i] * .20 for i in range(0, n, 2)], .035, glow, 6); q = 0
        for i in range(n):
            if ln[i] >= q: q += 2.6; s.tube([C[i] + S[i] * e * (h + kw + .16), C[i] + S[i] * e * (h + kw + .16) + U[i] * .84], .04, rail, 6)
    return lambda d, x, y=0: (lambda i: (C[i] + S[i] * x + U[i] * y, frame(np.cross(U[i], T[i]), U[i], T[i])))(min(n - 1, int(np.searchsorted(ln, d))))
