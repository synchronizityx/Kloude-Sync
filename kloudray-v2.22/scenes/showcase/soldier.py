"""The soldier, second design. Soft gear only: a padded roll-hood, one wide pair of goggles, a wound scarf, a quilted vest, shin wraps,
knotted cords that count the years, and a small caged lantern, because on this world it never gets light by itself."""
from world import *


def gear(s, wet=.6, top=(.125, .118, .098), vest=(.085, .092, .078), hood=(.105, .088, .066), scarf=(.20, .165, .115), trousers=(.095, .088, .076), lantern=(34, 15, 4)):
    M = s.mat
    import people; people.skins(s)
    for n, c in dict(sk1=(.45, .255, .175), sk2=(.33, .175, .105), sk3=(.17, .082, .048), sk5=(.25, .125, .072)).items(): M(n, c, rough=.62, f0=.03, sss=.004)
    M('eyew', (.46, .43, .39), rough=.2, f0=.04)
    M("jacket", top, rough=.82 - .2 * wet, tex="cloth", tscale=.085, tbump=1.1); M("trous", trousers, rough=.84 - .2 * wet, tex="cloth", tscale=.08, tbump=1.1); M("vest", vest, rough=.74 - .15 * wet, tex="cloth", tscale=.045, tbump=1.0); M("vestb", tuple(.62 * v for v in vest), rough=.72 - .15 * wet, tex="cloth", tscale=.045, tbump=1.0)
    M("hood", hood, rough=.62 - .15 * wet, tex="wear", tscale=.35, tbump=1.0); M("hoodb", tuple(.6 * v for v in hood), rough=.6, tex="wear", tscale=.35); M("scarf", scarf, rough=.9 - .15 * wet, tex="cloth", tscale=.05, tbump=1.5); M("leath", (.150, .088, .050), rough=.50, f0=.045, tex="wear", tscale=.25, tbump=1.2); M("webb", (.125, .110, .078), rough=.8, tex="cloth", tscale=.03)
    M("skinx", (.42, .245, .165), rough=.5, sss=.004); M("gog", (.020, .022, .026), rough=.06, f0=.10, coat=.6); M("cord", (.46, .41, .31), rough=.85, tex="cloth", tscale=.03); M("lant", (0, 0, 0), e=lantern); M("lantr", (0, 0, 0), e=(34, 3.0, 1.2)); M("poncho", (.105, .100, .082), rough=.7 - .25 * wet, tex="cloth", tscale=.12, tbump=1.0)


def folds(X, Y, Z, k=0.):
    """Creases in heavy cloth: sharp ridges, soft valleys."""
    a = fbA(f32(X * 7 + k), f32(Y * 13 + k), f32(Z * 7), 3); b = fbA(f32(X * 17 - k), f32(Y * 26), f32(Z * 17 + k), 2); return (1 - np.abs(a * 2 - 1)) ** 2.2 * .75 + (1 - np.abs(b * 2 - 1)) ** 2 * .25


def cloth_sdf(s, prims, mat, res, amp=.016, pick=None, seed=0.):
    pr = [(A(a, float), A(b, float), r1, r2, k) for a, b, r1, r2, k in prims]; m = max(max(p[2], p[3]) for p in pr) + .06; lo = A([np.minimum(p[0], p[1]) for p in pr]).min(0) - m; hi = A([np.maximum(p[0], p[1]) for p in pr]).max(0) + m
    def fn(X, Y, Z):
        d = None
        for a, c, r1, r2, k in pr: v = c - a; t = np.clip(((X - a[0]) * v[0] + (Y - a[1]) * v[1] + (Z - a[2]) * v[2]) / max(1e-9, v @ v), 0, 1); e = np.sqrt((X - a[0] - t * v[0]) ** 2 + (Y - a[1] - t * v[1]) ** 2 + (Z - a[2] - t * v[2]) ** 2) - (r1 + (r2 - r1) * t); d = e if d is None else smin(d, e, k)
        return d - amp * (folds(X, Y, Z, seed) - .35) if amp else d
    s.sdf(fn, lo, hi, res, mat, pick=pick)


def band(s, c, x, y, rx, ry, mat, w=.008, h=.02, n=40, a0=0, a1=2 * np.pi, nrm=None):
    """A flat strap round an oval: w thick, h tall."""
    c, x, y = A(c, float), A(x, float), A(y, float); z = nz(np.cross(x, y)) if nrm is None else nrm; a = np.linspace(a0, a1, n); V = []; 
    for t in a: p = c + x * rx * np.cos(t) + y * ry * np.sin(t); o = nz(x * np.cos(t) / rx + y * np.sin(t) / ry); V += [p - z * h / 2, p + o * w - z * h * .42, p + o * w + z * h * .42, p + z * h / 2]
    F = [q for i in range(n - 1) for j in range(3) for q in ([4 * i + j, 4 * i + j + 4, 4 * i + j + 1], [4 * i + j + 1, 4 * i + j + 4, 4 * i + j + 5])]; s.mesh(A(V), F, mat)


def lantern(s, p, glow="lant", k=1.0):
    """A hand-sized caged lamp on a hook."""
    p = A(p, float); q = lambda y: p + A([0, y * k, 0]); s.cyl(q(-.030), q(.022), .0165 * k, glow, 14)
    for y in (-.036, .026): s.lathe([(0, .007 * k), (.018 * k, .006 * k), (.025 * k, 0), (.025 * k, -.006 * k), (0, -.006 * k)], q(y), "brass", 16)
    for i in range(6): a = i * np.pi / 3; s.cyl(q(-.036) + A([np.cos(a), 0, np.sin(a)]) * .022 * k, q(.026) + A([np.cos(a), 0, np.sin(a)]) * .022 * k, .0018 * k, "brass", 5)
    s.tube([q(.030) + A([.012 * k * np.cos(t), .016 * k * np.sin(t), 0]) for t in np.linspace(0, np.pi, 9)], .0022 * k, "dsteel", 6)


def headgear(s, pos, look, up=(0, 1, 0), res=.0045, hoodup=False, seed=0, tails=(0, 0), skin="skinx", fine=False, ntails=2, who=None):
    """Padded roll-hood with ear flaps, goggles, and a scarf wound over the mouth. Local: +z forward, origin mid-head."""
    z = nz(look); y = nz(A(up, float) - z * np.dot(up, z)); R = frame(np.cross(y, z), y, z); o = s.sub(); rg = np.random.default_rng(seed)
    def face(X, Y, Z):
        d = (np.sqrt((X / .074) ** 2 + ((Y - .012) / .108) ** 2 + ((Z + .004) / .092) ** 2) - 1) * .085; j = (np.sqrt((X / .056) ** 2 + ((Y + .062) / .056) ** 2 + ((Z - .030) / .060) ** 2) - 1) * .056; d = smin(d, j, .02); return d
    if who is None: o.sdf(face, (-.11, -.15, -.13), (.11, .15, .14), res, skin)
    else: import people; people.face(o, (0, .004, .004), (0, 0, 1), k=.98, ears=False, hair="none", sink=.0045, res=max(.0032, res * .75), seed=seed, **who)
    def cap(X, Y, Z):
        r = np.sqrt((X / .091) ** 2 + ((Y - .028) / .116) ** 2 + ((Z + .010) / .113) ** 2); d = (r - 1) * .1; th = np.arctan2(X, Y - .005); d = d - .0085 * np.abs(np.cos(th * 5.0)) ** .55 + .003
        open_ = np.maximum.reduce([.020 - Z, Y - .048 - .0 * Z, np.abs(X) - .070]); d = np.maximum(d, -open_); d = np.maximum(d, -(Y + .025)); flap = np.maximum.reduce([np.abs(np.abs(X) - .083) - .011 - .002 * np.cos(Y * 160), np.abs(Z - .002) - .040 + .12 * np.clip(-Y - .01, 0, 1), -(Y + .088), Y - .03]) - .004; d = smin(d, flap, .012)
        roll = np.sqrt((np.sqrt((X / .089) ** 2 + ((Z + .010) / .111) ** 2) - 1) ** 2 * .0098 + (Y - .050) ** 2) - .0125; d = smin(d, np.maximum(roll, .030 - Z), .005); return d
    o.sdf(cap, (-.13, -.11, -.15), (.13, .17, .15), res, "hood", pick=lambda c: ((np.abs(np.cos(np.arctan2(c[:, 0], c[:, 1] - .005) * 5.0)) < .20).astype(int), ["hood", "hoodb"]))
    # goggles: one wide curved lens in a soft frame
    gy = .012 if who is None else .086; 
    gk = 1.0 if who is None else .90
    def frm(X, Y, Z): X, Z = X / gk, (Z + .012) / gk - .012; q = np.sqrt((X / 1.0) ** 2 + ((Z + .012) * .94) ** 2); a = np.abs(X); sl = np.maximum(np.abs(q - .097) - .012, 0); h = np.maximum(np.abs(Y - gy) - (.022 - .010 * np.clip(a - .05, 0, 1) * 8 - .010 * np.exp(-(a / .012) ** 2) * (Y < gy)), 0); w = np.maximum(a - .066, 0); return np.maximum(np.sqrt(sl ** 2 + h ** 2 + w ** 2) - .007, -(Z - .02))
    o.sdf(frm, (-.10, gy - .062, 0), (.10, gy + .058, .13), res * .8, "rubber")
    n = 30; a = np.linspace(-.60, .60, n); r = .1135 * gk; L = A([[(r * np.sin(t), gy + k * (.0185 - .0075 * np.clip(abs(r * np.sin(t)) - .045, 0, 1) * 30 * .25 - (.0095 * np.exp(-(r * np.sin(t) / .011) ** 2) if k < 0 else 0)), -.012 + r * np.cos(t) * 1.07) for t in a] for k in (1, -1)]).reshape(-1, 3); N = A([[(np.sin(t), 0, np.cos(t)) for t in a]] * 2).reshape(-1, 3); o.mesh(L + N * .0035, [q for i in range(n - 1) for q in ([i, n + i, i + 1], [i + 1, n + i, n + i + 1])], "gog", N)
    for e in (-1, 1) if who is None else (): o.hull(A([(e * x, gy + g, zz) for x, zz in ((.060, .078), (.074, .068)) for g in (-.012, .012)] + [(e * .078, gy + g, .060) for g in (-.010, .010)]), "dsteel")
    band(o, (0, gy + .003, -.010), (1, 0, 0), (0, 0, 1), .0985 * (1 if who is None else .865), .1235 * (1 if who is None else .875), "webb", .0045, .024, 44, np.pi * .88, np.pi * 2.12)
    # scarf: wound loops, loose knot, tails
    def wound(X, Y, Z):
        zc = .010 - .018 * np.clip(-Y / .14, 0, 1); th = np.arctan2(X, Z - zc); k = np.clip((-Y - .012) / .135, 0, 1.15); q = np.sqrt((X / 1.0) ** 2 + ((Z - zc) * .93) ** 2); yy = Y + .016 * np.cos(th) * (1 - k) + .012 * np.sin(th * 2 + 1)
        r = .086 + .050 * k ** 1.15; n = fbA(f32(np.sin(th) * 2.2 + seed), f32(Y * 22 + np.sin(th * 1.5) * .9), f32(np.cos(th) * 2.2), 3); ridge = (1 - np.abs(np.sin(yy * 62 + 1.5 * np.sin(th * 1.0 + .7) + 3.2 * (n - .5)))) ** 1.6; d = q - r - .0125 * ridge - .010 * (n - .5); d = np.maximum(d, -(q - r + .030)); return np.maximum(d, np.maximum(yy + .006, -(Y + .158 - .03 * np.cos(th)))) - .003
    if who is None: o.sdf(wound, (-.18, -.20, -.18), (.18, .03, .18), res * .9, "scarf")
    for q in range(ntails):
        n, m = 12, 20; V = []; ph = rg.uniform(0, 6)
        for j in range(m): t = j / (m - 1); c = A([.055 + .03 * q, -.135 - .30 * t * (1 - .55 * min(1, np.hypot(*tails))), -.095 - .05 * t]) + A([tails[0], .06 * np.hypot(*tails) * np.sin(3 * t), tails[1]]) * t ** 1.3 * (1 - .25 * q) ; V.append([c + A([(x - .5) * .075 * np.cos(.5 * q + t), .004 * np.sin(x * 9), (x - .5) * .05 + .010 * np.sin(x * 8 + 5 * t + ph)]) for x in np.linspace(0, 1, n)])
        V = A(V).reshape(-1, 3); i = np.arange(n * m).reshape(m, n); F = np.concatenate([np.stack([i[:-1, :-1], i[1:, :-1], i[:-1, 1:]], -1).reshape(-1, 3), np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3)]); sheet(o, V, F, "scarf", n, m)
    s.add(o, pos, R=R); return R


def soldier(s, pos=(0, 0, 0), yaw=0, pelvis=(0, .96, 0), chest=None, head=None, look=(0, 0, 1), twist=0, lf=(.13, 0, .05), rf=(-.13, 0, -.08), lkp=None, rkp=None, toe=(0, 0, 1), gun=((-.10, 1.28, .22), (0, -.05, 1)), lh=None, rh=None,
            long=False, lamp=False, res=.010, hres=.006, wind=(0, 0), seed=0, scale=1.0, roll=0, pack=True, foe=False, poncho=False, light=True, coat=None, pres=None, poles=None, zipper=False, vest=True, tails=True, who=None, ltoe=None, rtoe=None):
    o = s.sub(); rg = np.random.default_rng(seed); P = A(pelvis, float); C = A(chest if chest is not None else P + [0, .42, .03], float); up = nz(C - P); side = nz(rot("y", twist) @ A([1., 0, 0])); side = nz(side - up * (side @ up)); fwd = np.cross(side, up); T = frame(side, up, fwd); W = lambda x, y, z: C + T @ A([x, y, z], float)
    HD = A(head if head is not None else C + up * .300 + fwd * .040, float); le, re = poles or ((.55, -.9, -.25), (-.75, -.75, -.3))
    if gun is not None: g0, gd = A(gun[0], float), nz(gun[1]); Rg = aim(gd, roll); rifle(o, g0, Rg, lamp=lamp, long=long, full=True); rh0 = g0 + Rg @ A([0, -.060, -.040]); lh0 = g0 + Rg @ A([.004, -.052, .25]); rh = rh0 - nz(rh0 - W(-.19, .03, 0)) * .05; lh = lh0 - nz(lh0 - W(.19, .03, 0)) * .055
    lh = A(lh if lh is not None else W(.28, -.48, .06), float); rh = A(rh if rh is not None else W(-.28, -.48, .06), float)
    # jacket: heavy sleeves that bunch at the elbow
    pr = [(P + side * .055 * e + up * .01, W(.085 * e, -.02, 0), .116, .112, .05) for e in (-1, 1)] + [(W(.03 * e, .12, 0), W(.160 * e, .045, 0), .060, .068, .05) for e in (-1, 1)]; arms = {}
    for e, h, pole in ((1, lh, le), (-1, rh, re)): S = W(.188 * e, .03, 0); el, ha = ik(S, h, .29, .265, pole); arms[e] = (S, el, ha); d = nz(ha - el); pr += [(S, el, .070, .058, .05), (el, ha - d * .03, .060, .046, .035)]
    pr += [(W(0, .10, -.005), W(0, .205, .022), .098, .088, .03)]
    cloth_sdf(o, pr, "jacket", res, .023, seed=seed * 1.7)
    legs = {}; pr = [(P + side * .05 * e, P + side * .09 * e - up * .07, .116, .112, .05) for e in (-1, 1)]
    for e, ft, kp in ((1, lf, lkp), (-1, rf, rkp)): hip = P + side * .09 * e - up * .04; kn, an = ik(hip, A(ft, float) + [0, .09, 0], .44, .43, kp if kp is not None else (0, 0, 1)); legs[e] = (hip, kn, an, A(ft, float)); v = nz(an - kn); pr += [(hip, kn, .102, .080, .05), (kn, kn + v * .17, .082, .072, .04)]
    cloth_sdf(o, pr, "trous", res, .025, seed=seed * 1.3 + 5)
    for e in (-1, 1):
        S, el, ha = arms[e]; d = nz(ha - el); Q = along(el, ha, side * e + up * .5); tg = (lh0 if e > 0 else rh0) if gun is not None else None; pe = ha + d * .075 if tg is None else ha + nz(tg - ha + d * .012) * min(.058, np.linalg.norm(tg - ha) + .012); cloth_sdf(o, [(ha - d * .035, ha + d * .012, .040, .036, .01), (ha, pe, .037, .031, .014)], "leath", .005, .0025); x, y, z = Q.T; band(o, ha - d * .030, x, z, .0455, .0455, "webb", .004, .024, 24); band(o, el + d * .09, x, z, .060, .060, "vestb", .006, .030, 26)
        out = nz(el - S + .001); f2 = nz(nz(S - el) * -1 - d); plate(o, "vestb", (0, 0, 0), (.064, .078, .070), .009, [((0, 0, -1), -.030), ((0, 1, 0), .055), ((0, -1, 0), .055)], R=along(S, el, f2), pos=el, res=.007); band(o, el - nz(el - S) * .045, *along(S, el, f2).T[[0, 2]], .066, .066, "webb", .004, .018, 26)
        hip, kn, an, ft = legs[e]; u, v = nz(kn - hip), nz(an - kn); f = nz(u - v) if np.linalg.norm(u - v) > .15 else fwd; Q = along(kn, an, f); x, y, z = Q.T
        plate(o, "vestb", (0, 0, 0), (.083, .108, .094), .010, [((0, 0, -1), -.042), ((0, 1, 0), .072), ((0, -1, 0), .078)], R=Q, pos=kn + f * .004, res=.007); [band(o, kn + v * l, x, z, .085, .085, "webb", .004, .018, 26) for l in (-.045, .060)]
        n = 120; t = np.linspace(0, 1, n); a = t * 2 * np.pi * 6.5; r = .066 - .012 * t; o.tube([kn + v * (.150 + .215 * q) + x * rr * np.cos(b) + z * rr * np.sin(b) for q, b, rr in zip(t, a, r)], .0205, "scarf" if seed % 3 == 0 else "webb", 8); band(o, kn + v * .165, x, z, .082, .082, "webb", .006, .020, 24)   # shin wraps
        tt = nz((ltoe if e > 0 else rtoe) or toe); g = an - A([0, .045, 0]); cloth_sdf(o, [(an + A([0, .05, 0]), an, .060, .058, .02), (an, g, .058, .056, .02), (g - tt * .05, g + tt * .145, .054, .046, .02)], "leath", .007, .003); o.hull(A([ft + tt * l + np.cross((0, 1, 0), tt) * w * k + A([0, h, 0]) for l, k in ((-.105, .7), (-.08, 1), (.10, 1.05), (.185, .6)) for w in (-.052, .052) for h in (0, .026)]), "rubber"); [o.tube([g + tt * l + np.cross((0, 1, 0), tt) * .050 * np.cos(q) + A([0, .052 * np.sin(q) + .004, 0]) for q in np.linspace(.3, np.pi - .3, 9)], .0035, "webb", 5) for l in (.02, .045, .07)]
        c = hip + u * .21 + side * e * .118; e == -1 and [rbox(o, "vest", (0, 0, 0), (.030, .085, .055), .012, along(hip, kn, f), c), band(o, hip + u * .17, *along(hip, kn, f).T[[0, 2]], .120, .120, "webb", .005, .022, 28)]
    if gun is not None:
        for i in range(4):
            a = np.linspace(-2.6, .9, 9); z = .215 + i * .021; r = .037; o.tube([g0 + Rg @ A([r * np.cos(t), -.020 + r * np.sin(t) * .98, z]) for t in a], [.0110] * 8 + [.0095], "leath", 8); ball(o, g0 + Rg @ A([r * np.cos(a[-1]), -.020 + r * np.sin(a[-1]) * .98, z]), .0100, "leath", 10); a = np.linspace(-.5, 3.4, 8); y = -.036 - i * .020; R2 = rot("x", 17); o.tube([g0 + Rg @ (R2 @ A([-.019 * np.cos(t) * 1.15, y, .010 + .030 * np.sin(t)]) + [0, 0, -.045]) for t in a], [.0100] * 7 + [.007], "leath", 8)
    # quilted vest: front and back pads sewn in rolls, side laces, pouches
    if vest:
        def pad(X, Y, Z): q = np.sqrt((X / .182) ** 2 + (Z / .158) ** 2); d = (q - 1) * .165 - .012; d = np.maximum(d, np.abs(Y + .075) - .195); d = np.maximum(d, -(np.abs(Z) - .035 - .25 * np.clip(-Y - .05, 0, 1))); arm = .135 - np.sqrt((np.abs(X) - .235) ** 2 + (Y - .07) ** 2); d = np.maximum(d, arm); neck = .088 - np.sqrt(X ** 2 + (Y - .145) ** 2); d = np.maximum(d, neck); return d + .0065 * np.abs(np.sin((Y + .075) * np.pi / .042)) ** .5 * -1 + .0065 - .006 * (fbA(f32(X * 16), f32(Y * 16), f32(Z * 16), 3) - .5)
        o.sdf(pad, (-.24, -.31, -.22), (.24, .15, .22), .006, "vest", R=T, c=C)
        for e in (-1, 1):
            o.hull(A([W(e * (.072 + g * .026), y, z) for g in (-1, 1) for y, z in ((.10, .150), (.188, .05), (.196, -.03), (.11, -.150), (.085, .140), (.172, .05), (.180, -.03), (.09, -.140))]), "vestb")
            for y in (-.09, -.15, -.21): band(o, W(0, y, 0), side, fwd, .185, .158, "webb", .0045, .026, 18, *((-.55, .55) if e > 0 else (np.pi - .55, np.pi + .55)))
        for i, x in enumerate((-.108, -.036, .036, .108)): zz = .168 * np.sqrt(max(0, 1 - (x / .20) ** 2)) + .020; yw = rot("y", np.degrees(x * 2.9)); rbox(o, "vest" if i % 2 else "vestb", (x, -.165, zz), (.031, .058, .020), .008, T @ np.eye(3) if 0 else T, C + T @ A([0, 0, 0])); rbox(o, "webb", (x, -.128, zz + .003), (.032, .022, .020), .006, T, C); rbox(o, "brass", (x, -.145, zz + .024), (.007, .005, .002), .001, T, C); o.hull(A([W(x + g * .020, -.106 + h, zz + q) for g in (-1, 1) for h, q in ((0, -.012), (0, .010), (.022, -.012), (.022, .010))]), "gunb")
        rbox(o, "vestb", (-.085, -.02, .180), (.040, .030, .016), .006, T, C); rbox(o, "leath", (.075, -.015, .182), (.034, .024, .012), .005, T, C)
        for i in range(4): band(o, W(.0, -.02 - .012 * i * 0, 0) if 0 else W(0, .0, 0), side, fwd, .01, .01, "webb", .001, .001, 3) if 0 else None
        sl = [W(x, y, z) for x, y, z in ((-.13, .165, -.02), (-.115, .13, .09), (-.07, .06, .165), (.0, -.03, .188), (.075, -.10, .180), (.140, -.17, .120), (.185, -.21, .02))]
        for g in (-.011, 0, .011): o.tube([q + side * g * .5 + up * g for q in sl], .0068, "webb", 7)
        rbox(o, "brass", (-.035, .012, .186), (.016, .012, .004), .002, T @ rot("z", -42), C + T @ A([0, 0, 0]))
        cloth_sdf(o, [(W(0, .135, .010), W(0, .215, .030), .088, .080, .02)], "vestb", .007, .012)
    if zipper:   # a proper front: storm flap, toggles, collar and two shoulder straps with buckles
        fr = lambda x, y, l=0: W(x, y, .158 * np.sqrt(max(.02, 1 - (x / .182) ** 2)) + .026 + l)
        o.hull(A([fr(x, y, l) for x in (-.020, .020) for y in (.075, -.095) for l in (-.012, .006)]), "vestb"); [o.tube([fr(-.030, y, .010), fr(.0, y + .004, .016), fr(.030, y, .010)], .0062, "cord", 8) for y in (.055, .015, -.025, -.065)]; [o.cyl(fr(.026, y - .012, .014), fr(.026, y + .012, .014), .0068, "brass", 10) for y in (.055, .015, -.025, -.065)]
        for e in (-1, 1): pts = [W(e * .100, .150, .020), W(e * .102, .135, .085), fr(e * .100, .080, .006), fr(e * .098, .000, .008), fr(e * .096, -.090, .006)]; [o.hull(A([p + side * g * .019 + q * l for p, q in ((pts[k], fwd if k else up), (pts[k + 1], fwd)) for g in (-1, 1) for l in (0, .009)]), "webb") for k in range(4)]; rbox(o, "brass", (e * .098, .028, .158 * np.sqrt(1 - (.098 / .182) ** 2) + .038), (.022, .012, .005), .003, T, C)
    # knotted year-cords from the left shoulder
    for i in range(4 if vest else 0): L = .17 + .05 * i * .6 + rg.uniform(-.02, .02); p0 = W(.165 + .012 * i, .088, .045 - .028 * i); pts = [p0 + side * (.045 * np.sin(np.pi * min(1, t * 1.6) / 2)) + A([0, -L * t, 0]) + fwd * .01 * np.sin(5 * t + i) + A([wind[0], 0, wind[1]]) * .5 * t * t for t in np.linspace(0, 1, 9)]; o.tube(pts, .0042, "cord", 6); [ball(o, pts[k], .0092, "cord", 8) for k in (3, 5, 6, 8)[: 2 + (seed + i) % 3]]
    # belt, pouches, rolled blanket
    Bp = lambda t, r=0, y=0: P + T @ A([(.182 + r) * np.cos(t), .045 + y, (.150 + r) * np.sin(t)]); band(o, P + up * .045, side, fwd, .180, .150, "leath", .007, .042, 46)
    for t, m, sz in ((.35, "vest", (.036, .046, .024)), (.95, "vestb", (.030, .040, .020)), (2.3, "leath", (.030, .036, .022)), (2.9, "vest", (.036, .050, .026)), (3.6, "vestb", (.034, .044, .024)), (4.35, "vest", (.05, .05, .03)), (5.2, "leath", (.040, .050, .024)), (5.9, "vest", (.036, .048, .026))): d = nz(T @ A([np.cos(t) / .182, 0, np.sin(t) / .150])); q = along((0, 0, 0), up, d); rbox(o, m, (0, 0, 0), sz, .010, q, Bp(t, .026, -.030)); rbox(o, "webb", (0, sz[1] * .55, .003), (sz[0] * .92, sz[1] * .42, sz[2]), .006, q, Bp(t, .026, -.030))
    rbox(o, "brass", (0, 0, 0), (.022, .017, .005), .002, T, Bp(np.pi / 2, .010))
    K = lambda x, y, z: W(x, y, -.150 + z)
    if pack and not poncho:   # soft rucksack, blanket roll, coil of line, shovel
        def sack(X, Y, Z): d = np.sqrt(np.maximum(np.abs(X) - .100, 0) ** 2 + np.maximum(np.abs(Y + .06) - .140, 0) ** 2 + np.maximum(np.abs(Z + .255) - .035, 0) ** 2) - .045; return d - .016 * (folds(X, Y, Z, 3.) - .35) + .008 * np.exp(-((Y - .045) / .008) ** 2)
        o.sdf(sack, (-.20, -.30, -.37), (.20, .17, -.15), .008, "jacket", R=T, c=C); [o.hull(A([W(x + g * .012, y, z) for g in (-1, 1) for y, z in ((.13, -.20), (.10, -.345), (-.18, -.350), (.13, -.21), (.095, -.335), (-.18, -.340))]), "webb") for x in (-.062, .062)]; rbox(o, "vest", (0, -.10, -.345), (.055, .060, .022), .012, T, C); rbox(o, "webb", (0, -.060, -.348), (.056, .022, .022), .008, T, C)
        t = np.linspace(-1, 1, 12); o.tube([K(.19 * q, .175 + .004 * np.sin(q * 5), -.075) for q in t], .056 + .003 * np.sin(t * 9), "poncho", 20); [band(o, K(x, .175, -.075), up, fwd, .058, .058, "webb", .004, .020, 22) for x in (-.095, .095)]; [o.tube([K(.165 + .006 * i, -.10 + .07 * np.cos(q), -.10 + .05 * np.sin(q)) for q in np.linspace(0, 6.283, 22)], .0062, "cord", 6, cap=False) for i in range(3)]
        o.cyl(K(-.175, .06, -.12), K(-.178, -.32, -.12), .012, "leath", 10); o.hull(A([K(-.178 + g * .006, y, -.12 + q) for g in (-1, 1) for y, q in ((.06, -.03), (.06, .03), (.13, -.055), (.13, .055), (.20, -.045), (.20, .045), (.23, 0))]), "dsteel")
    if poncho:
        n, m = 120, 30; V = []; ph = rg.uniform(0, 6)
        for j in range(m):
            t = j / (m - 1); th = np.linspace(0, 2 * np.pi, n); drop = .02 + .62 * t; sx = .10 + .285 * min(1, t * 2.6) ** .6 + .09 * t; sz = .11 + .215 * min(1, t * 2.2) ** .7 + .07 * t; fo = (.030 * np.sin(th * 6 + ph) + .016 * np.sin(th * 13 + ph * 2 + t)) * t ** .8; y = .170 - .10 * min(1, t * 3) ** 1.5 * (1 - .35 * np.abs(np.cos(th))) - .58 * np.maximum(0, t - .18) * (1 + .05 * np.sin(th * 4 + ph)); V.append(A([W((sx + fo[i]) * np.cos(q), y[i], -.02 - (-(sz + fo[i]) * np.sin(q))) for i, q in enumerate(th)]) + A([wind[0], .25 * np.hypot(*wind), wind[1]]) * t ** 2 * (1 + .25 * np.sin(th * 3 + ph))[:, None])
        V = np.concatenate(V); i = np.arange(n * m).reshape(m, n); F = np.concatenate([np.stack([i[:-1, :-1], i[1:, :-1], i[:-1, 1:]], -1).reshape(-1, 3), np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3)]); sheet(o, V, F, "poncho", n, m)
    if light: p = W(.118, .035, .165) if not poncho else W(.15, -.02, .27); lantern(o, p, "lantr" if foe else "lant"); o.tube([p + A([0, .046, 0]), W(.088, .12, .11)], .0035, "leath", 5)
    headgear(o, HD, look, res=hres, seed=seed, tails=(wind[0] * 1.5, wind[1] * 1.5), ntails=(2 if tails and who is None else 0), who=who)
    if who is not None: cowl(o, P, C, T, HD, res, seed, rg)
    s.add(o.merge(), pos, yaw=yaw, scale=scale); Y = rot("y", yaw); return lambda p: A(pos) + scale * Y @ A(p, float)


PEOPLE = [dict(skin="sk2", iris="irh", beard="short", bm="hblack", hm="hblack", frown=.9, jaw=.75, open_=.30), dict(skin="sk1", iris="irb", beard="stubble", bm="hbrown", hm="hbrown", frown=1.0, jaw=.30, age=.6, open_=.30), dict(skin="sk1", iris="irg", beard=None, hm="hbrown", frown=1.0, jaw=.40, nose=.88, open_=.30), dict(skin="sk3", iris="irh", beard="full", bm="hblack", hm="hblack", frown=1.0, jaw=.2, open_=.30), dict(skin="sk5", iris="irh", beard=None, hm="hblack", frown=.9, jaw=.4, nose=.95, open_=.30), dict(skin="sk1", iris="irg", beard="full", bm="hred", hm="hred", frown=1.0, jaw=.5, open_=.30), dict(skin="sk2", iris="irh", beard="stubble", bm="hblack", hm="hblack", frown=.7, jaw=.1, age=.8, open_=.30)]


def cowl(o, P, C, T, HD, res, seed, rg):
    """A scarf worn loose: thick turns resting on the collar, under the chin, with a short end on the chest."""
    C = A(C, float); hd = T.T @ (A(HD, float) - C)
    def sc(X, Y, Z):
        k = np.clip((.215 - Y) / .125, 0, 1.15); zc = hd[2] * (1 - k) * .75 + .012; xc = hd[0] * (1 - k) * .6; x, z = X - xc, Z - zc; th = np.arctan2(x, z); rx, rz = .098 + .070 * k ** 1.2, .100 + .062 * k ** 1.2; q = np.hypot(x / rx, z / rz); n = fbA(f32(np.sin(th) * 2.4 + seed), f32(Y * 20 + np.sin(th * 1.5)), f32(np.cos(th) * 2.4), 3); yy = Y + .020 * np.cos(th) + .010 * np.sin(th * 2 + seed); ridge = (1 - np.abs(np.sin(yy * 50 + 1.6 * np.sin(th + .7) + 3.4 * (n - .5)))) ** 1.5; d = (q - 1) * .115 - .016 * ridge - .011 * (n - .5); return np.maximum(np.maximum(d, -(d + .036)), np.maximum(yy - .222, .070 - Y - .025 * np.cos(th)))
    o.sdf(sc, (-.24, .0, -.22), (.24, .28, .25), max(res * .9, .0048), "scarf", R=T, c=C)
    n, m = 9, 14; V = [[C + T @ A([-.055 + .055 * (x - .5) * 1.3 + .010 * np.sin(g * 4), .105 - .175 * g, .176 + .020 * np.sin(g * 3) + .008 * np.sin(x * 9 + g * 5)]) for x in np.linspace(0, 1, n)] for g in np.linspace(0, 1, m)]; i = np.arange(n * m).reshape(m, n); sheet(o, A(V).reshape(-1, 3), np.concatenate([np.stack([i[:-1, :-1], i[1:, :-1], i[:-1, 1:]], -1).reshape(-1, 3), np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3)]), "scarf", n, m)


def torso(P, C, T):
    """How far a point is from the jacket, in chest space. Used to lay straps and cloth on his back."""
    p0 = T.T @ (A(P, float) - C); pr = [(p0 + [.055 * e, .01, 0], A([.085 * e, -.02, 0]), .116, .112) for e in (-1, 1)] + [(A([.03 * e, .12, 0]), A([.160 * e, .045, 0]), .060, .068) for e in (-1, 1)] + [(A([.188 * e, .03, 0]), A([.25 * e, -.20, -.02]), .070, .060) for e in (-1, 1)] + [(A([0, .10, -.005]), A([0, .205, .022]), .098, .088)]
    def d_(X, Y, Z):
        d = None
        for a, b, r1, r2 in pr: v = b - a; t = np.clip(((X - a[0]) * v[0] + (Y - a[1]) * v[1] + (Z - a[2]) * v[2]) / max(1e-9, v @ v), 0, 1); e = np.sqrt((X - a[0] - t * v[0]) ** 2 + (Y - a[1] - t * v[1]) ** 2 + (Z - a[2] - t * v[2]) ** 2) - (r1 + (r2 - r1) * t); d = e if d is None else smin(d, e, .05)
        return d
    return d_


def fieldback(o, P, C, T, rg, scarf="scarf"):
    """The back of a soldier: yoke and centre seams, a Y harness down to the belt, and a wound scarf with its point hanging between the shoulders."""
    C = A(C, float); D_ = torso(P, C, T); W = lambda x, y, z: C + T @ A([x, y, z], float)
    def zb(x, y, lift=.014):
        z = np.linspace(-.34, .05, 400); d = D_(np.full(400, x), np.full(400, y), z); i = np.argmax(d < 0); return (z[i] if d[i] < 0 else -.05) - lift
    def lay(pts, w, m, lift=.014, th=.007, n=18):   # a strap that follows his back
        from scipy.interpolate import CubicSpline
        q = A(pts, float); c = CubicSpline(np.linspace(0, 1, len(q)), q)(np.linspace(0, 1, n)) if len(q) > 2 else q[0] + (q[1] - q[0]) * np.linspace(0, 1, n)[:, None]; tg = np.gradient(c, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); S = np.stack([tg[:, 1], -tg[:, 0]], 1); V = []
        for p, s_ in zip(c, S): V.append([W(*(p + s_ * g), zb(*(p + s_ * g * .9), lift + l)) for g, l in ((-w, -.004), (-w * .92, th), (w * .92, th), (w, -.004))])
        V = A(V).reshape(-1, 3); F = [f for i in range(n - 1) for j in range(3) for f in ([4 * i + j, 4 * i + j + 1, 4 * i + 4 + j], [4 * i + j + 1, 4 * i + 5 + j, 4 * i + 4 + j])]; o.mesh(V, F + [f[::-1] for f in F], m)
        for g in (-.72, .72): o.tube([W(*(p + s_ * g * w), zb(*(p + s_ * g * w), lift + th + .0005)) for p, s_ in zip(c, S)], .0011, "cord", 5)
        return c
    for x0, y0, x1, y1, m in ((-.20, .035, .20, .035, "jacket"), (0, .03, 0, -.40, "jacket")): o.tube([W(x0 + (x1 - x0) * g, y0 + (y1 - y0) * g - .030 * np.sin(np.pi * g) * (x0 != 0), zb(x0 + (x1 - x0) * g, y0 + (y1 - y0) * g - .030 * np.sin(np.pi * g) * (x0 != 0), .010)) for g in np.linspace(0, 1, 40)], .0052, m, 8)
    for e in (-1, 1):
        lay([(e * .128, .125), (e * .108, .045), (e * .062, -.060), (e * .008, -.150)], .0215, "webb", .027); lay([(e * .150, -.335), (e * .100, -.255), (e * .012, -.165)], .0165, "webb", .024)
        bx, by = e * .098, .005; rbox(o, "brass", (0, 0, 0), (.029, .013, .004), .002, T @ rot("z", -e * 24), W(bx, by, zb(bx, by, .039))); rbox(o, "webb", (0, 0, 0), (.019, .005, .005), .001, T @ rot("z", -e * 24), W(bx, by, zb(bx, by, .044)))
        rbox(o, "vestb", (0, 0, 0), (.046, .052, .018), .010, T @ rot("y", e * 20), W(e * .118, -.325, zb(e * .118, -.325, .018))); rbox(o, "webb", (0, 0, 0), (.047, .020, .020), .006, T @ rot("y", e * 20), W(e * .118, -.292, zb(e * .118, -.292, .020)))
    lay([(0, -.150), (0, -.40)], .0205, "webb", .028); rbox(o, "leath", (0, 0, 0), (.036, .036, .006), .004, T @ rot("z", 45), W(0, -.155, zb(0, -.155, .037))); o.lathe([(.016, .003), (.022, .006), (.028, .003), (.028, -.002)], W(0, -.155, zb(0, -.155, .044)), "brass", 26, axis=T @ A([0, 0, -1.]))
    # the scarf: two thick turns round the neck, and a point that lies over the shoulders
    def sc(X, Y, Z):
        zc = .004; th = np.arctan2(X, -(Z - zc)); k = np.clip((.275 - Y) / .165, 0, 1.1); rx, rz = .122 + .062 * k ** 1.3, .120 + .050 * k ** 1.3; q = np.hypot(X / rx, (Z - zc) / rz); n = fbA(f32(np.sin(th) * 2.4 + 3), f32(Y * 20 + np.sin(th * 1.5)), f32(np.cos(th) * 2.4), 3); yy = Y + .022 * np.cos(th) + .012 * np.sin(th * 2 + 1); ridge = (1 - np.abs(np.sin(yy * 50 + 1.6 * np.sin(th + .7) + 3.4 * (n - .5)))) ** 1.5; d = (q - 1) * .125 - .017 * ridge - .012 * (n - .5); d = np.maximum(np.maximum(d, -(d + .034)), np.maximum(yy - .290, .088 - Y + .02 * np.cos(th * 3)))
        dj = D_(X, Y, Z); aX = np.abs(X); f = np.sin(aX * 52 + Y * 30 + 5 * fbA(f32(X * 7), f32(Y * 7), f32(Z * 7 + 2), 3)); ed = -.085 + .98 * aX ** 1.08 + .010 * np.sin(X * 60); sh = np.abs(dj - .026 - .0075 * f * np.clip((.17 - Y) * 6, .2, 1)) - .0065; sh = np.maximum(sh, np.maximum(ed - Y, np.maximum(Y - .20, Z - .05))); return smin(d, sh, .030)
    o.sdf(sc, (-.25, -.12, -.25), (.25, .32, .22), .0042, scarf, R=T, c=C)
    for x in np.linspace(-.145, .145, 56): y = -.085 + .98 * abs(x) ** 1.08 + .010 * np.sin(x * 60); p = W(x, y + .004, zb(x, y, .032)); l = rg.uniform(.020, .034); o.tube([p, p + T @ A([rg.normal(0, .003), -l * .6, -.004]), p + T @ A([rg.normal(0, .006), -l, -.002])], [.0026, .0022, .0009], scarf, 5)
    return zb
