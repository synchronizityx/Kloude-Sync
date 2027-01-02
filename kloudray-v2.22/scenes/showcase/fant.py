"""THE HOLLOW AGE. The old gods were giants, and they lay down and died. People live in what is left of them."""
from hoops import *
from kloudray2.kit.figures import limbs, ik, smin


def old_world(s):
    kit_mats(s); skins(s); M = s.mat
    for n, c in dict(ckA=(.20, .052, .038), ckB=(.055, .085, .12), ckC=(.16, .125, .075), ckD=(.055, .075, .050), ckE=(.33, .27, .18), ckF=(.10, .06, .13)).items(): M(n, c, rough=.85, tex="cloth", tscale=.11, tbump=1.3)
    M("hide", (.13, .075, .042), rough=.55, tex="wear", tscale=.3, tbump=1.2); M("fur", (.25, .18, .12), (.42, .33, .23), rough=.9, scale=.3); M("furW", (.62, .58, .52), (.80, .77, .72), rough=.9, scale=.4); M("steelo", (.50, .50, .50), rough=.28, metal=1, tex="wear", tscale=.4); M("brz", (.48, .29, .11), rough=.34, metal=1, tex="wear", tscale=.5); M("wood", (.17, .10, .055), rough=.75, tex="bark", tscale=.3); M("wax", (.72, .64, .48), rough=.5, trans=.3)
    M("flame", (0, 0, 0), e=(34, 15, 3.4)); M("flamb", (0, 0, 0), e=(6, 20, 26)); M("gloA", (0, 0, 0), e=(16, 8.5, 2.6)); M("gloB", (0, 0, 0), e=(3, 11, 12)); M("winl", (0, 0, 0), e=(9, 5, 1.6)); M("leafv", (.09, .16, .035), (.20, .27, .06), rough=.6, trans=.4, scale=.8); M("mossm", (.075, .11, .030), rough=.95, tex="grass", tscale=.5)
    M("facest", (.60, .52, .40), rough=.82, tex="rock", tscale=9, tbump=.9); M("sandst", (.285, .165, .105), rough=.85, tex="rock", tscale=6.5, tbump=1.5); M("sandsb", (.23, .135, .090), rough=.88, tex="rock", tscale=8, tbump=1.7); M("sandf", (.80, .63, .42), rough=.9, trans=.45); M("sandp", (.62, .46, .29), rough=.95, tex="dirt", tscale=1.4)


def cloaked(s, pos, yaw=0, k=1.0, cloak="ckA", lh=(.30, 1.05, .20), rh=(-.30, 1.05, .20), wind=(.10, -.12), hood=True, seed=0, step=.16, lean=.0, collar=None, res=.011, face_=None, under="hide", open_=0., sleeve=None, turn=0, hem=.16, glove="hide"):
    """A traveller in a heavy cloak, facing +z."""
    o = s.sub(); o.smooth = True; rg = np.random.default_rng(seed); sleeve = sleeve or cloak; zl = lambda y: lean * (y / 1.5) ** 1.3
    def ck(X, Y, Z):
        t = np.clip((1.47 - Y) / 1.32, 0, 1); cx = wind[0] * t ** 1.7; cz = zl(Y) - .035 - .03 * t + wind[1] * t ** 1.6; x, z = X - cx, Z - cz; th = np.arctan2(x, z); q = np.hypot(x / (.185 + .185 * t ** 1.15), z / (.135 + .215 * t ** 1.1)); f = 1 + .135 * t ** .8 * np.sin(th * 8 + 2.1 * np.sin(th * 3 + seed) + seed) + .05 * t * np.sin(th * 19 + 3 * np.sin(th * 2 + Y * 2)) + .05 * (fbA(f32(X * 3 + seed), f32(Y * 3), f32(Z * 3), 3) - .5); d = (q - f) * (.14 + .10 * t); sh = np.sqrt((X / .225) ** 2 + ((Y - 1.415) / .10) ** 2 + ((Z - zl(Y) + .03) / .135) ** 2) - 1; d = smin(d, sh * .11, .05); d = np.abs(d + .010) - .010; d = np.maximum(d, np.maximum(hem + .05 * np.sin(th * 5 + seed) + .035 * np.sin(th * 13) - Y, Y - 1.50)); return np.maximum(d, -(np.abs(th) - open_) * .2 * -1 if 0 else -np.maximum(np.abs(th) - open_, -z) * -.2 * 0 - 9) if not open_ else np.maximum(d, (open_ * np.clip(t * 1.4, .25, 1) - np.abs(th)) * .25)
    w = .62; o.sdf(ck, (-w + min(0, wind[0]), hem - .1, -w + min(0, wind[1]) + min(0, lean)), (w + max(0, wind[0]), 1.55, w + max(0, lean)), res, cloak)
    H = A([0, 1.625, zl(1.62) + .035]); RT = rot("y", turn)
    if hood:
        def hd(X, Y, Z): d = (np.sqrt((X / .135) ** 2 + ((Y - .01) / .158) ** 2 + ((Z + .015) / .155) ** 2) - 1) * .135; d = smin(d, cap_(X, Y, Z, (0, .05, -.12), (wind[0] * .5, -.02, -.235), .07, .022), .07); d = smin(d, cap_(X, Y, Z, (0, -.12, -.03), (0, -.19, -.03), .115, .15), .06); d = d - .006 * np.sin(np.arctan2(X, Y) * 7 + Z * 20); ins = (np.sqrt((X / .100) ** 2 + ((Y + .005) / .128) ** 2 + ((Z - .04) / .135) ** 2) - 1) * .1; return np.maximum(d, -ins)
        o.sdf(hd, (-.22, -.27, -.32), (.22, .20, .18), .0085, cloak, R=RT, c=H)
    if face_ is not None: face(o, H, RT @ A([0, 0, 1.]), **face_)
    elif hood: ball(o, H + RT @ A([0, -.01, .03]), (.082, .112, .085), "sk2", 18)
    limbs(o, [((0, .92, zl(.9) - .01), (0, 1.38, zl(1.4) - .01), .135, .140, .05)], under, res=.016, wob=.004)
    for e, h in ((1, lh), (-1, rh)):
        S = A([e * .185, 1.405, zl(1.4) - .01]); E_, W_ = ik(S, A(h, float), .30, .27, (e * .5, -.8, -.4)); d = nz(W_ - E_); cloth = [(S, E_, .070, .062, .03), (E_, W_ - d * .01, .060, .070, .03)]; limbs(o, cloth, sleeve, res=.010, wob=.005); limbs(o, [(W_ - d * .03, W_ + d * .05, .034, .042, .02)] + [(W_ + d * .05 + A([0, (j - 1.5) * .019, 0]), W_ + d * .085 + A([-e * .02, (j - 1.5) * .019, .01]), .0145, .0125, .006) for j in range(4)], glove, res=.007, wob=.001)
    for e in (-1, 1): f = A([e * .11, 0, zl(0) + e * step]); limbs(o, [(f + [0, .09, -.02], f + [0, .50, -.03 - e * step * .4], .062, .075, .03), (f + [0, .05, -.03], f + [0, .042, .135], .052, .042, .03)], under, res=.012, wob=.003)
    if collar: [lock(o, *( [p := A([np.cos(a) * .19, 1.475 + .02 * np.sin(a), np.sin(a) * .135 + zl(1.47) - .03]), p + [np.cos(a) * .05, .03, np.sin(a) * .05], p + [np.cos(a) * .10, -.02, np.sin(a) * .10], p + [np.cos(a) * .12 + rg.normal(0, .02), -.10 - .04 * rg.random(), np.sin(a) * .12 + rg.normal(0, .02)]]), .024, collar, .6, 7, m=6) for a in rg.uniform(0, 6.283, 130)]
    s.add(o.merge(), pos, yaw=yaw, scale=k); R = rot("y", yaw); return lambda x, y, z: A(pos, float) + R @ A([x, y, z], float) * k


def torch(s, p, d=(0, 1, 0), L=.75, k=1., rg=None, mat="wood", fl=("flame", "flA", "flB")):
    p, d = A(p, float), nz(d); s.tube([p - d * L * .35 * k, p + d * L * .55 * k], [.016 * k, .021 * k], mat, 9); t = p + d * L * .58 * k; s.lathe([(.02 * k, -.05 * k), (.050 * k, 0), (.055 * k, .05 * k), (.03 * k, .07 * k)], t, "brz", 12, axis=d); flame(s, [t + d * .05 * k, t + A([.02, .20, 0]) * k, t + A([.10, .42, .02]) * k], .085 * k, rg or np.random.default_rng(2), 46, fl, L=.20 * k); return t + d * .08 * k


def staff(s, p, L=2.1, k=1., glow="flamb", tilt=(0, 1, 0), head="ring", mat="wood"):
    p, d = A(p, float), nz(tilt); a, b = p - d * 1.12 * k, p + d * (L - 1.12) * k; s.tube([a, a * .6 + b * .4 + [.008, 0, .01], b], [.017 * k, .020 * k, .019 * k], mat, 9); u = nz(np.cross(d, (0, .1, 1))); c = b + d * .17 * k; s.tube([c + (u * np.cos(t) + d * np.sin(t)) * .16 * k for t in np.linspace(-1.45, 4.6, 34)], .014 * k, "brz", 9); ball(s, c, .060 * k, glow, 18); [s.tube([b - d * y * k + (u * np.cos(t) + np.cross(d, u) * np.sin(t)) * .022 * k for t in np.linspace(0, 6.28, 14)], .006 * k, "brz", 6) for y in (.02, .06, .30)]; return c


def sheetwall(s, fn, u, v, mat):
    """Mesh of a surface fn(u,v)->xyz on a grid."""
    U, V = np.meshgrid(u, v); P = fn(U.ravel(), V.ravel()); n, m = len(u), len(v); i = np.arange(n * m).reshape(m, n); s.mesh(P, np.concatenate([np.stack([i[:-1, :-1], i[1:, :-1], i[:-1, 1:]], -1).reshape(-1, 3), np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3)]), mat)
