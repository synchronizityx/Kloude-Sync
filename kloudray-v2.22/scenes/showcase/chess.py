"""Living chess: every piece is a person whose helmet is the piece. And the two giants who play them."""
from people import *
from xmas import *


def enamel(s):
    M = s.mat
    for k, a, b, t, c in (("W", (.70, .66, .57), (.86, .83, .76), (.66, .40, .10), (.10, .24, .46)), ("B", (.050, .052, .085), (.10, .10, .16), (.62, .30, .07), (.50, .055, .035))):
        M(k + "arm", a, rough=.34, f0=.06, coat=.35, tex="wear", tscale=.9); M(k + "arm2", b, rough=.38, f0=.05, coat=.25, tex="wear", tscale=.7); M(k + "trim", t, rough=.30, metal=1); M(k + "cloth", c, rough=.8, tex="wear", tscale=.6); M(k + "under", tuple(.35 * q for q in c), rough=.85)
    M("blade", (.72, .74, .77), rough=.16, metal=1); M("grip", (.10, .045, .022), rough=.7); M("slitb", (.004, .004, .006), rough=.9); M("leather", (.20, .095, .045), rough=.6, tex="wear", tscale=.4)


def piece_helm(s, kind, t, HD, R):
    o = s.sub(); o.smooth = True; a1, a2, tr = t + "arm", t + "arm2", t + "trim"
    bowl = [(.0, .150), (.045, .146), (.085, .128), (.112, .090), (.122, .040), (.124, -.02), (.118, -.075), (.108, -.125), (.100, -.128)]
    def visor(y=.006): [o.hull(A([(e * (.018 + .066 * f), y + g + .010 * f, .1245 * np.sqrt(max(0, 1 - ((.018 + .066 * f) / .126) ** 2)) + z) for f in (0, 1) for g in (-.0085, .0085) for z in (-.01, .0055)]), "slitb") for e in (-1, 1)]; [ball(o, ((i - 1.5) * .014, -.045 - .016 * j, .1215 - .002 * j), .0042, "slitb", 6) for i in range(4) for j in range(3)]; o.hull(A([(g * .007, y_, z_) for g in (-1, 1) for y_, z_ in ((.09, .100), (.05, .126), (-.11, .112), (.09, .092), (.05, .116), (-.11, .102))]), tr)
    def ring(r, y, h=.008, m=tr): o.lathe([(r - .004, -h), (r + .006, -h * .6), (r + .006, h * .6), (r - .004, h)], (0, y, 0), m, 40)
    if kind == "pawn": o.lathe([(0, .262), (.030, .258), (.050, .236), (.056, .210), (.048, .182), (.030, .162), (.036, .152)], (0, 0, 0), a2, 30); o.lathe(bowl, (0, 0, 0), a1, 40); o.lathe([(.120, .010), (.172, -.018), (.176, -.026), (.120, -.008)], (0, .050, 0), a1, 40); ring(.040, .158); ring(.172, .030, .005); visor(-.014)
    elif kind == "rook":
        o.lathe([(0, .135), (.118, .135), (.118, .09), (.112, .05), (.120, -.02), (.118, -.13), (.108, -.13)], (0, 0, 0), a1, 40); o.lathe([(.112, .10), (.142, .125), (.142, .175), (.116, .175), (.116, .135)], (0, 0, 0), a2, 40); ring(.118, .092); visor()
        for i in range(6): a = i * np.pi / 3 + .26; q = rot("y", np.degrees(a)); o.hull(A([q @ A([r * np.sin(b), y, r * np.cos(b)]) for r in (.116, .142) for b in (-.30, .30) for y in (.17, .222)]), a2)
    elif kind == "bishop":
        def mitre(X, Y, Z): r = .118 * np.clip(1 - ((Y - .03) / .26), 0, 1) ** .52 * (Y > .03) + .118 * (Y <= .03); d = (np.sqrt(X ** 2 + Z ** 2) - r) * .75; d = np.maximum(d, -(Y + .128)); return np.maximum(d, -np.maximum(np.abs((Y - .17) * .8 - (X) * .9) - .0085, -Z - .2))
        o.sdf(mitre, (-.14, -.15, -.14), (.14, .30, .14), .0042, a1); ball(o, (0, .305, 0), .024, tr, 20); ring(.118, .030); visor(-.004)
    elif kind == "knight":   # a horse's neck and head rising off the helm
        o.lathe(bowl, (0, 0, 0), a1, 40); visor(-.010)
        hp = [((0, .08, -.07), (0, .235, -.030), .070, .056, .04), ((0, .235, -.030), (0, .265, .055), .056, .043, .03), ((0, .262, .050), (0, .205, .158), .042, .030, .02), ((0, .205, .158), (0, .190, .178), .031, .028, .01), ((0, .215, .07), (0, .180, .125), .034, .024, .02)]; limbs(o, hp, a2, res=.005, wob=0)
        for e in (-1, 1): o.tube([(e * .026, .290, -.005), (e * .034, .335, -.012), (e * .030, .352, -.004)], [.016, .010, .002], a2, 10); ball(o, (e * .037, .258, .068), .0085, "slitb", 10); ball(o, (e * .016, .205, .186), .0055, "slitb", 8)
        for i in range(9): f = i / 8; o.hull(A([(g * .006, y, z) for g in (-1, 1) for y, z in ((.300 - .21 * f, -.030 - .07 * np.sin(f * 1.6)), (.318 - .20 * f, -.068 - .075 * np.sin(f * 1.6)), (.282 - .21 * f, -.085 - .07 * np.sin(f * 1.6)), (.27 - .20 * f, -.040 - .07 * np.sin(f * 1.6)))]), tr)
    elif kind in ("queen", "king"):
        o.lathe(bowl, (0, 0, 0), a1, 40); visor(-.006); n = 9 if kind == "queen" else 6
        for i in range(n): a = 2 * np.pi * i / n; d_ = A([np.sin(a), 0, np.cos(a)]); sd_ = A([np.cos(a), 0, -np.sin(a)]); h = .105 if kind == "queen" else .075; o.hull(A([d_ * .116 + sd_ * g * .034 + [0, .060, 0] for g in (-1, 1)] + [d_ * .124 + sd_ * g * .034 + [0, .060, 0] for g in (-1, 1)] + [d_ * (.158 if kind == "queen" else .136) + [0, .075 + h, 0], d_ * (.152 if kind == "queen" else .130) + [0, .075 + h, 0]]), tr); ball(o, d_ * (.156 if kind == "queen" else .134) + [0, .082 + h, 0], .0115, "W" + "arm2" if t == "W" else "Bcloth", 12)
        ring(.120, .062, .012)
        if kind == "king": o.hull(A([(x, y, z) for x, y in ((-.010, .14), (.010, .14), (-.013, .25), (.013, .25)) for z in (-.008, .008)]), tr); o.box((0, .212, 0), (.036, .011, .008), tr)
        else: ball(o, (0, .170, 0), .030, a2, 18)
    s.add(o.merge(), HD, R=R)


def longsword(s, p, d, edge=(1, 0, 0), L=.95, t="W", k=1.0):
    d = nz(d); e = nz(A(edge, float) - d * np.dot(edge, d)); n = np.cross(d, e); p = A(p, float); q = lambda a, b, c: p + (d * a + e * b + n * c) * k
    s.hull(A([q(a, b, c) for a, w in ((.06, .030), (L * .86, .021)) for b, c in ((-w, 0), (w, 0), (0, .006), (0, -.006))] + [q(L, 0, 0)]), "blade"); s.hull(A([q(a, b, c) for a in (.035, .062) for b in (-.115, .115) for c in (-.012, .012)]), t + "trim"); s.cyl(q(-.14, 0, 0), q(.04, 0, 0), .014 * k, "grip", 12); ball(s, q(-.160, 0, 0), .026 * k, t + "trim", 14)


def warrior(s, kind, t, pos=(0, 0, 0), yaw=0, pelvis=(0, .96, 0), chest=None, look=(0, 0, 1), twist=0, lh=None, rh=None, lf=(.15, 0, .08), rf=(-.15, 0, -.10), lkp=None, rkp=None, le=(.7, -.6, -.3), re=(-.7, -.6, -.3), R=None, arms=True, sword=None, shield=None, cape=True, wind=(0, 0), seed=0, res=.011, pres=.0085, scale=1.0, toe=(0, 0, 1)):
    """One chess piece. sword: direction the weapon points from the right hand; shield: True to carry one on the left arm."""
    o = s.sub(); o.smooth = True; rg = np.random.default_rng(seed); P = A(pelvis, float); C = A(chest if chest is not None else P + [0, .43, .02], float); up = nz(C - P); sd = nz(rot("y", twist) @ A([1., 0, 0])); sd = nz(sd - up * (sd @ up)); fw = np.cross(sd, up); T = frame(sd, up, fw); W = lambda x, y, z: C + T @ A([x, y, z], float); HD = C + up * .315 + fw * .03; b = {"rook": 1.22, "king": 1.1, "queen": .92, "pawn": .96}.get(kind, 1.03); a1, a2, tr, cl, un = (t + q for q in ("arm", "arm2", "trim", "cloth", "under"))
    lh = A(lh if lh is not None else W(.30, -.40, .16), float); rh = A(rh if rh is not None else W(-.30, -.38, .18), float)
    human(o, un, pelvis=P, chest=C, head=HD, look=look, lh=lh, rh=rh, lf=lf, rf=rf, le=le, re=re, twist=twist, lkp=lkp, rkp=rkp, toe=toe, build=b, res=res, outfit=dict(head=un, hair=un, top=un, legs=un, shins=un, boots=a1, gloves="leather"))
    z = nz(look); y = nz(A([0, 1., 0]) - z * z[1]); Rh = frame(np.cross(y, z), y, z); piece_helm(o, kind, t, HD + A([0, .012, 0]), Rh)
    plate(o, a1, (0, 0, 0), (.205 * b, .275, .178 * b), .010, [((0, 0, -1), -.01), ((0, 1, 0), .150), ((0, -1, 0), .215), ((1, .45, 0), .175 * b), ((-1, .45, 0), .175 * b)], R=T, pos=C - up * .03, res=pres); plate(o, a1, (0, 0, 0), (.205 * b, .275, .172 * b), .010, [((0, 0, 1), -.01), ((0, 1, 0), .150), ((0, -1, 0), .215)], R=T, pos=C - up * .03, res=pres)
    o.hull(A([W(x, y, z) for x, y, z in ((0, .10, .165 * b), (.012, -.05, .188 * b), (-.012, -.05, .188 * b), (0, -.20, .168 * b), (.01, .0, .17 * b), (-.01, .0, .17 * b))]), tr); o.tube([W(.118 * np.sin(q), .130 + .012 * np.cos(q), .02 + .118 * np.cos(q)) for q in np.linspace(0, 6.283, 30)], .015, tr, 9, cap=False)
    # emblem: the piece's own colour on the chest
    o.lathe([(0, .012), (.040, .010), (.046, .0)], W(0, .025, .180 * b), cl, 20, axis=fw)
    for e, h, pole in ((1, lh, le), (-1, rh, re)):
        S = C + sd * .185 * e * b + up * .03; E_, H_ = ik(S, h, .29, .265, pole); d = nz(E_ - S); out = nz(sd * e + up * .55 - d * ((sd * e + up * .55) @ d)); Q = along(S, E_, out); k_ = 1.28 if kind == "rook" else 1.06
        for i in range(3): plate(o, a1 if i != 1 else a2, (0, 0, 0), ((.108 - .008 * i) * k_, (.088 - .010 * i) * k_, (.110 - .008 * i) * k_), .008, [((0, 0, -1), .012), ((0, 1, 0), .034), ((0, -1, 0), .080)], R=Q, pos=S + d * (.004 + .05 * i) + out * .006, res=pres)
        v = nz(H_ - E_); out2 = nz(sd * e + up * .5 - v * ((sd * e + up * .5) @ v)); Q = along(E_, H_, out2); plate(o, a1, (0, 0, 0), (.070 * b, .185, .070 * b), .007, [((0, 1, 0), .100), ((0, -1, 0), .105)], R=Q, pos=E_ + v * .14, res=pres); plate(o, a2, (0, 0, 0), (.072 * b, .072, .076 * b), .008, [((0, 0, -1), .0), ((0, 1, 0), .05), ((0, -1, 0), .05)], R=Q, pos=E_ + v * .01, res=pres); o.tube([H_ - v * .035 + np.cross(v, out2) * .054 * np.cos(q) + out2 * .054 * np.sin(q) for q in np.linspace(0, 6.283, 20)], .009, tr, 8, cap=False)
        if e == 1: LH, LV = H_, v
        else: RH, RV = H_, v
    for e, ft, kp in ((1, lf, lkp), (-1, rf, rkp)):
        hip = P + sd * .09 * e - up * .04; K, N = ik(hip, A(ft, float) + [0, .09, 0], .44, .43, kp if kp is not None else (0, 0, 1)); u, v = nz(K - hip), nz(N - K); f = nz(u - v) if np.linalg.norm(u - v) > .15 else fw; Q = along(K, N, f)
        plate(o, a2, (0, 0, 0), (.092 * b, .100, .104 * b), .009, [((0, 0, -1), -.02), ((0, 1, 0), .066), ((0, -1, 0), .07)], R=Q, pos=K + f * .006, res=pres); plate(o, a1, (0, 0, 0), (.084 * b, .250, .086 * b), .008, [((0, 1, 0), .135), ((0, -1, 0), .150)], R=Q, pos=K + v * .215, res=pres); o.lathe([(0, .010), (.026, .008), (.030, -.01)], K + f * .112 * b, tr, 18, axis=f); Q = along(hip, K, f); plate(o, a1, (0, 0, 0), (.118 * b, .215, .116 * b), .009, [((0, 0, -1), -.02), ((0, 1, 0), .12), ((0, -1, 0), .13)], R=Q, pos=hip + u * .20, res=pres); tt = nz(toe); [plate(o, a1 if i % 2 else a2, (0, 0, 0), (.058, .055, .062), .007, [((0, -1, 0), -.002), ((0, 0, -1), .005)], R=along((0, 0, 0), (0, 1, 0), tt), pos=A(ft, float) + tt * (.05 + .045 * i) + [0, .024, 0], res=.006) for i in range(3)]
    # skirt of cloth, belt, cape
    n, m = 96, 12; V = []; th = np.linspace(0, 2 * np.pi, n)
    for j in range(m): q = j / (m - 1); r = .150 * b + .085 * q; fo = (.016 * np.sin(th * 9 + seed) + .008 * np.sin(th * 17)) * q; slit = .10 * np.clip(np.cos(th - np.pi / 2), 0, 1) ** 6; V.append(P + np.stack([(r + fo) * np.cos(th), .05 - .36 * q + slit * q, (r * .9 + fo) * np.sin(th)], 1) @ frame(sd, A([0, 1., 0]), nz(np.cross(sd, (0, 1, 0)))).T)
    V = np.concatenate(V); i = np.arange(n * m).reshape(m, n); F = np.concatenate([np.stack([i[:-1, :-1], i[1:, :-1], i[:-1, 1:]], -1).reshape(-1, 3), np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3)]); sheet(o, V, F, cl, n, m); o.tube(V[-n:], .008, tr, 7); o.tube([P + T @ A([.160 * b * np.cos(q), .05, .140 * b * np.sin(q)]) for q in np.linspace(0, 6.283, 40)], .017, "leather", 9, cap=False); o.lathe([(0, .014), (.030, .012), (.034, 0)], P + up * .05 + fw * .150 * b, tr, 18, axis=fw)
    if cape and kind != "pawn":
        L = {"queen": 1.28, "king": 1.28, "bishop": 1.15}.get(kind, 1.0); n, m = 60, 24; V = []; x = np.linspace(-1, 1, n)
        for j in range(m): q = j / (m - 1); w = .17 * b + .22 * q; fo = (.040 * np.sin(x * 9 + seed + 1.5 * q) + .016 * np.sin(x * 21)) * q ** .7; V.append(C + sd * 0 + np.outer(x * w + wind[0] * q ** 1.5, sd) + np.outer(.10 * np.ones(n) - L * q * (1 - .30 * np.hypot(*wind) * q), (0, 1, 0)) + np.outer(-(.155 * b + .05 * np.cos(x * 1.5) * (1 - q) + .10 * q) - fo + wind[1] * q ** 1.5, fw * [1, 0, 1]))
        V = np.concatenate(V); i = np.arange(n * m).reshape(m, n); F = np.concatenate([np.stack([i[:-1, :-1], i[1:, :-1], i[:-1, 1:]], -1).reshape(-1, 3), np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3)]); sheet(o, V, F, cl, n, m); o.tube(V[-n:], .009, tr, 7)
    gp = RH + RV * .055
    if sword is not None:
        d = nz(sword)
        if kind == "pawn": o.cyl(gp - d * .95, gp + d * 1.05, .015, "grip", 12); o.hull(A([gp + d * 1.03 + w * g for g in (-.035, .035) for w in (sd, fw * .3)] + [gp + d * 1.32, gp + d * .98]), "blade"); o.lathe([(.016, 0), (.024, .02), (.016, .05)], gp + d * .98, tr, 14, axis=d)
        elif kind == "bishop": o.cyl(gp - d * .75, gp + d * .62, .016, "grip", 12); ball(o, gp + d * .72, .070, a2, 20); [o.tube([gp + d * .72 + nz(w) * .060, gp + d * .72 + nz(w) * .115], [.018, .002], tr, 8) for w in [(np.cos(a) * np.cos(c), np.sin(c), np.sin(a) * np.cos(c)) for c in (-.7, 0, .7, 1.5) for a in np.linspace(0, 5.5, 7)]]
        elif kind == "rook": o.cyl(gp - d * .30, gp + d * .74, .020, "grip", 12); o.box(gp + d * .80, (.085, .075, .175), a1, along((0, 0, 0), d, np.cross(d, (.3, .2, 1))), bev=.018); [o.box(gp + d * .80 + along((0, 0, 0), d, np.cross(d, (.3, .2, 1))) @ A([0, 0, g * .165]), (.095, .085, .022), tr, along((0, 0, 0), d, np.cross(d, (.3, .2, 1))), bev=.006) for g in (-1, 1)]
        else: longsword(o, gp, d, np.cross(d, fw + A([.01, .02, 0])), {"king": 1.15, "queen": .9}.get(kind, .98), t)
    if shield:
        n_ = nz(shield); c = LH + n_ * .075; Q = along((0, 0, 0), (0, 1, 0), n_); big = 1.35 if kind == "rook" else 1.0; pts = [(-.24, .30), (0, .34), (.24, .30), (.25, .02), (.17, -.24), (0, -.42), (-.17, -.24), (-.25, .02)]
        o.hull(A([c + Q @ A([x * big, y * big, z]) for x, y in pts for z in (-.014, .004)] + [c + Q @ A([x * .55 * big, y * .55 * big, .040]) for x, y in pts]), a1); o.tube([c + Q @ A([x * big, y * big, 0]) for x, y in pts + pts[:1]], .014, tr, 8); o.lathe([(0, .065), (.045, .055), (.060, .030), (.065, .0)], c + Q @ A([0, .0, .020]), tr, 22, axis=n_); o.hull(A([c + Q @ A([x, y, z]) for x in (-.022, .022) for y, z in ((.28 * big, .018), (-.33 * big, .018), (0, .046))]), cl)
    s.add(o.merge(), pos, R=rot("y", yaw) if R is None else R, scale=scale); Y = rot("y", yaw) if R is None else A(R); return lambda p: A(pos) + scale * Y @ A(p, float)


def giant(s, pos, yaw, t="W", k=7.0, lean=0, look=(0, -.35, 1), lh=None, rh=None, ld=None, rd=None, lp=(0, -1, 0), rp=(0, -1, 0), curl=(.5, .5), fc={}, seed=0):
    """A king big enough to lean over the board: robe, fur collar, crown, real beard. Built at human size, then scaled."""
    o = s.sub(); o.smooth = True; rg = np.random.default_rng(seed); P = A([0, .0, 0]); C = A([0, .46, .10 + lean]); HD = C + A([0, .36, .10 + lean * .5]); cl, tr, un = t + "robe", t + "gold", t + "robe2"
    lh = A(lh if lh is not None else (.34, .02, .52), float); rh = A(rh if rh is not None else (-.34, .02, .52), float); pr = [((-.10, .02, 0), (-.11, .42, .06 + lean), .24, .19, .08), ((.10, .02, 0), (.11, .42, .06 + lean), .24, .19, .08)] + [((.05 * e, .58, .06 + lean), (.24 * e, .50, .06 + lean), .11, .12, .08) for e in (-1, 1)]; H = {}
    for e, h in ((1, lh), (-1, rh)): S = A([.27 * e, .49, .07 + lean]); E_, H_ = ik(S, h, .34, .31, (.8 * e, -.45, -.2)); v = nz(H_ - E_); pr += [(S, E_, .125, .110, .08), (E_, H_ - v * .10, .110, .125, .05)]; H[e] = (H_, v)
    from soldier import cloth_sdf; cloth_sdf(o, pr, cl, .0135, .030, seed=seed)
    for e, dd, pp, cu in ((1, ld, lp, curl[0]), (-1, rd, rp, curl[1])): H_, v = H[e]; hand(o, H_ - v * .01, dd if dd is not None else v, pp, t + "skin", cu, .6, 1.25, e, res=.0045); o.tube([H_ - v * .115 + np.cross(v, (.1, 1, 0)) * .118 * np.cos(q) + nz(np.cross(np.cross(v, (.1, 1, 0)), v)) * .118 * np.sin(q) for q in np.linspace(0, 6.283, 30)], .026, t + "fur", 10, cap=False); limbs(o, [(H_ - v * .14, H_, .052, .036, .02)], un, res=.007, wob=.004, R=np.eye(3))
    for i in range(1700):   # fur collar, tufts all round the shoulders
        a = rg.uniform(0, 6.283); f = rg.random(); r = .145 + .165 * f; p = A([r * 1.18 * np.cos(a), .655 - .20 * f ** 1.5 + .012 * np.sin(a * 6), .065 + lean + r * .92 * np.sin(a) + .02]); q = nz((np.cos(a), -.55, np.sin(a))); g = rg.normal(0, .012, 3); lock(o, p, p + q * .022 + [0, .016, 0], p + q * .042 + g, p + q * .056 + g + [0, -.016, 0], .0088, t + "fur", .6, 6, m=5)
    for i in range(11): a = .5 + (np.pi - 1.0) * i / 10; p = A([.30 * np.cos(a), .46 - .10 * np.sin(a), .10 + lean + .265 * np.sin(a)]); o.lathe([(0, .016), (.026, .013), (.030, 0), (.026, -.01)], p, tr, 16, axis=(np.cos(a), .1, np.sin(a)))
    F = face(o, HD, look, k=1.30, skin=t + "skin", res=.0030, seed=seed, **{**dict(beard="king", hair="long", age=1), **fc}); z = nz(look); y = nz(A([0, 1., 0]) - z * z[1]); Rh = frame(np.cross(y, z), y, z); q = lambda x, y_, zz: HD + 1.30 * Rh @ A([x, y_, zz])
    if XMAS: santa_hat(o, q(0, .082, -.008), Rh @ rot('x', -14) @ rot('z', 10 if t == 'W' else -10), .435)
    else:
        n = 8   # crown
        o.tube([q(.096 * np.sin(a), .078, -.012 + .114 * np.cos(a)) for a in np.linspace(0, 6.283, 44)], .011, tr, 9, cap=False); o.tube([q(.099 * np.sin(a), .104, -.012 + .117 * np.cos(a)) for a in np.linspace(0, 6.283, 44)], .006, tr, 8, cap=False)
        tt = np.linspace(0, 2 * np.pi, 97); hh = .060 * np.abs(np.cos(tt * n / 2)) ** 1.4 + .030; V = A([q(.0975 * np.sin(a), .078, -.012 + .1155 * np.cos(a)) for a in tt] + [q(.106 * np.sin(a), .078 + h, -.012 + .124 * np.cos(a)) for a, h in zip(tt, hh)]); o.mesh(V, [f for i in range(96) for f in ([i, i + 1, 97 + i], [i + 1, 98 + i, 97 + i])], tr)
        for i in range(n): a = 2 * np.pi * i / n; ball(o, q(.1065 * np.sin(a), .178, -.012 + .1245 * np.cos(a)), .0115, t + "gem", 12); ball(o, q(.101 * np.sin(a), .096, -.012 + .1195 * np.cos(a)), .0095, t + "gem", 12)
    s.add(o.merge(), pos, yaw=yaw, scale=k); return lambda p: A(pos) + k * rot("y", yaw) @ A(p, float)
