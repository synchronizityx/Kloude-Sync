"""Fantasy basketball: courts that should not exist, a stone keeper, an ogre, a dragon, and a ball that burns."""
from people import *


def kit_mats(s):
    world(s, wet=0); M = s.mat
    for n, c, r in (("jerA", (.05, .22, .62), .7), ("jerAt", (.90, .78, .30), .6), ("jerB", (.48, .045, .10), .7), ("jerBt", (.92, .86, .74), .6), ("jerAs", (.022, .085, .27), .7), ("jerBs", (.20, .018, .045), .7), ("shoeA", (.85, .84, .82), .45), ("shoeB", (.92, .32, .06), .45), ("shoeC", (.06, .06, .08), .4), ("shoeS", (.93, .92, .88), .5), ("sockw", (.88, .88, .86), .8), ("bseam", (.02, .018, .016), .6)): M(n, c, rough=r)
    M("bball", (.62, .20, .05), rough=.55, tex="wear", tscale=.12); M("ogre", (.20, .30, .12), rough=.55, sss=.01, tex="wear", tscale=.5); M("tusk", (.72, .64, .46), rough=.4)
    M("rockg", (.34, .31, .27), rough=.85, tex="rock", tscale=1.7, tbump=1.3); M("rune", (0, 0, 0), e=(2.0, 13, 11)); M("gold", (.82, .56, .17), rough=.26, metal=1); M("chainm", (.55, .55, .56), rough=.3, metal=1)
    M("flA", (0, 0, 0), e=(3.9, 1.75, .40)); M("flA2", (0, 0, 0), e=(3.3, 1.12, .17)); M("flB2", (0, 0, 0), e=(1.9, .36, .035)); M("flB", (0, 0, 0), e=(2.7, .66, .075)); M("flC", (0, 0, 0), e=(1.35, .19, .02)); M("embr", (0, 0, 0), e=(22, 7, 1.2)); M("scaleA", (.050, .11, .10), rough=.36, f0=.06, coat=.3, tex="tiles", tscale=.55); M("scaleB", (.30, .22, .10), rough=.5, tex="tiles", tscale=.5); M("wingm", (.22, .055, .035), rough=.6, trans=.35); M("hornm", (.16, .13, .10), rough=.45)


def flame(s, pts, r, rg, n=70, mats=("flA", "flA2", "flB", "flB2", "flC"), L=.35, flick=1.0):
    """Tongues of fire that stream along a path: hot at the start, thin and red at the end. Each tongue is a curling lick."""
    from scipy.interpolate import CubicSpline
    P = A(pts, float); C = CubicSpline(np.linspace(0, 1, len(P)), P); K = len(mats)
    for i in range(int(n * 2.4)):
        t = rg.random() ** 1.5 * .92; off = rg.normal(0, 1, 3); off /= np.linalg.norm(off) + 1e-6; p = C(t) + off * r * (.62 * (1 - .45 * t)) * rg.random() ** .5; d = nz(C(min(1, t + .08)) - C(t)); l = L * rg.uniform(.6, 1.7) * (1 - .25 * t); w = r * rg.uniform(.07, .20) * (1 - .55 * t); sd = nz(np.cross(d, off + [1e-3, 0, 0])); ph = rg.uniform(0, 6.28); am = l * rg.uniform(.05, .16) * flick; g = np.linspace(0, 1, 8)
        q = [p + d * l * x + off * r * .30 * np.sin(x * 2.4) + sd * am * np.sin(x * 5.2 + ph) * x for x in g]; s.tube(q, list(w * np.maximum(.03, np.sin(np.pi * (.22 + .78 * g)) ** .8)), mats[min(K - 1, max(0, int((t + rg.uniform(-.14, .20)) * K)))] if t > .05 else mats[0], 7, cap=False)


def hoop(s, c, face_, R=.235, board=True, net="chainm", rim="gold", glow=None, bw=.95, bh=.62, mat="rockg"):
    """Rim, chain net and a carved round board. c: middle of the rim, face_: direction the board looks."""
    c = A(c, float); f = nz(A(face_, float) * [1, 0, 1]); u = np.cross((0, 1, 0), f); t = np.linspace(0, 2 * np.pi, 49); s.tube([c + (u * np.cos(a) + f * np.sin(a)) * R for a in t], .0135, rim, 10, cap=False); glow and s.tube([c + (u * np.cos(a) + f * np.sin(a)) * (R + .016) + [0, -.012, 0] for a in t], .006, glow, 6, cap=False)
    n = 12
    for j in range(5):
        y0, y1, r0, r1 = -.085 * j, -.085 * (j + 1), R * (1 - .42 * (j / 5) ** .7), R * (1 - .42 * ((j + 1) / 5) ** .7)
        for i in range(n): a0 = 2 * np.pi * (i + .5 * (j % 2)) / n; [s.tube([c + (u * np.cos(a0) + f * np.sin(a0)) * r0 + [0, y0, 0], c + (u * np.cos(a0 + g * np.pi / n) + f * np.sin(a0 + g * np.pi / n)) * r1 + [0, y1, 0]], .0052, net, 5, cap=False) for g in (-1, 1)]
    b = c - f * (R + .15) + A([0, .36, 0]); s.box(c - f * (R + .07), np.abs(u) * .05 + A([0, .03, 0]) + np.abs(f) * .09, rim, bev=.01) if abs(f[0]) < .05 or abs(f[2]) < .05 else s.tube([c - f * R, b - [0, .36, 0]], .03, rim, 8)
    if board:
        q = lambda x, y, z: b + u * x + A([0, y, 0]) + f * z; o = np.linspace(0, 2 * np.pi, 41); s.hull(A([q(bw * np.sign(np.cos(a)) * abs(np.cos(a)) ** .6, bh * np.sign(np.sin(a)) * abs(np.sin(a)) ** .6, z) for a in o for z in (-.06, .02)]), mat); s.tube([q(bw * np.sign(np.cos(a)) * abs(np.cos(a)) ** .6, bh * np.sign(np.sin(a)) * abs(np.sin(a)) ** .6, .01) for a in o], .035, rim, 9, cap=False); s.tube([q(x, y, .030) for x, y in ((-.30, -.26), (.30, -.26), (.30, .17), (-.30, .17), (-.30, -.26))], .012, glow or rim, 6)
    return b


def golem(s, pos, yaw, lh, rh, k=1.0, rg=None, lean=0):
    """A keeper made of stacked boulders, runes alight."""
    rg = rg or np.random.default_rng(3); o = s.sub(); o.smooth = True; B = [rock(o, "rockg", i, 1.0, .11, .42, squash=(1, .85, .9)) for i in range(5)]; put = lambda p, r, sq=(1, 1, 1): o.add(B[rg.integers(5)], p, R=rot("y", rg.uniform(0, 360)) @ rot("x", rg.uniform(-25, 25)), scale=np.broadcast_to(r, (3,)) * A(sq) if 0 else r)
    C = A([0, 2.05, lean]); put(C, .62), put(C + [0, -.62, -.04], .46), put(C + [.30, .22, 0], .46), put(C + [-.30, .22, 0], .46); H = C + A([0, .80, .22 + lean * .4]); put(H, .30), put(H + [0, -.17, .08], .22)
    for e in (-1, 1): ball(o, H + [e * .105, .02, .235], (.045, .030, .03), "rune", 10)
    for e, h in ((1, lh), (-1, rh)):
        S = C + A([e * .74, .26, 0]); E_, W_ = ik(S, A(h, float), .85, .80, (e * .9, -.5, -.4)); put(S, .34)
        for t in (.45, .95): put(S + (E_ - S) * t, .25 - .02 * t)
        for t in (.35, .72): put(E_ + (W_ - E_) * t, .25)
        d = nz(W_ - E_); put(W_, .27); u = nz(np.cross(d, (.1, .2, 1))); [(put(W_ + d * .24 + u * g, .105), put(W_ + d * .40 + u * g * 1.15, .088)) for g in (-.20, -.07, .07, .20)]; put(W_ + u * .32 + d * .04, .10)
        o.tube([S + (E_ - S) * .2 + [0, .05, .30], S + (E_ - S) * .6 + [0, .02, .26]], .018, "rune", 6)
    for e in (-1, 1):
        for y, r in ((1.02, .33), (.68, .29), (.36, .31)): put((e * (.33 + .03 * (1 - y)), y, .02), r)
        put((e * .38, .14, .14), .26)
    for pts in ([(-.22, .18), (0, .34), (.22, .18), (0, -.12), (-.22, .18)], [(0, .34), (0, -.34)]): o.tube([C + [x, y, .60 - .28 * (x * x + y * y)] for x, y in pts], .020, "rune", 6)
    for i in range(50): p = C + A([rg.uniform(-.8, .8), .55 + rg.uniform(-.1, .1), rg.uniform(-.4, .3)]); leaf(o, "grassg" if "grassg" in o.names else "rockg", L=.16, W=.02, lift=1.1, droop=.6, base=tuple(p), yaw=rg.uniform(0, 360), n=4)
    s.add(o.merge(), pos, yaw=yaw, scale=k)


def serpent(s, pts, r, rg, skin="scaleA", belly="scaleB", spine="hornm", res=.06, spikes=True):
    """A long scaled body along a spline. r: list of radii matching pts."""
    from scipy.interpolate import CubicSpline
    t = np.linspace(0, 1, len(pts)); C, Rr = CubicSpline(t, A(pts, float)), CubicSpline(t, A(r, float)); n = 220; u = np.linspace(0, 1, n); P = C(u); q = np.maximum(.01, Rr(u)); sg = 26; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); V, N, lab = [], [], []; up = A([0, 1., 0]); w = nz(np.cross(T[0], up))
    for i in range(n):
        w = nz(w - T[i] * (w @ T[i])); w = nz(w * .93 + .07 * nz(np.cross(T[i], up) + 1e-4)); w = nz(w - T[i] * (w @ T[i])); v = np.cross(w, T[i]); a = np.linspace(0, 2 * np.pi, sg, endpoint=False); k = 1 + .035 * np.sin(i * 1.6); d = np.outer(np.cos(a), w) + np.outer(np.sin(a), v); V.append(P[i] + d * q[i] * k); N.append(d)
        if spikes and i % 4 == 0 and q[i] > .05: h = q[i] * .55; s.hull(A([P[i] + v * q[i] * .9 + w * g * q[i] * .12 + T[i] * b * q[i] * .28 for g in (-1, 1) for b in (-1, 1)] + [P[i] + v * (q[i] + h) - T[i] * h * .7]), spine)
    V, N = np.concatenate(V), np.concatenate(N); F = A([[f for j in range(sg) for f in ([i * sg + j, i * sg + (j + 1) % sg, (i + 1) * sg + j], [i * sg + (j + 1) % sg, (i + 1) * sg + (j + 1) % sg, (i + 1) * sg + j])] for i in range(n - 1)]).reshape(-1, 3); a = (F[:, 0] % sg) / sg * 2 * np.pi; b = (np.sin(a) < -.55); s.mesh(V, F[~b], skin, N); s.mesh(V, F[b], belly, N); return lambda x: (C(x), nz(C(min(1, x + .01)) - C(max(0, x - .01))))


def drake_head(s, pos, look, k=1.0, jaw=.35, eye="rune", skin="scaleA", up=(0, 1, 0)):
    z = nz(look); y = nz(A(up, float) - z * (z @ A(up, float))); R = frame(np.cross(y, z), y, z); o = s.sub(); o.smooth = True; c, s_ = np.cos(jaw), np.sin(jaw); J = lambda y_, zz: (0, -.10 + y_ * c - zz * s_, zz * c + y_ * s_)
    def fn(X, Y, Z):
        aX = np.abs(X); d = el(X, Y, Z, (0, .04, -.05), (.26, .20, .34)); d = smin(d, cap_(X, Y, Z, (0, .02, .15), (0, -.03, .80), .17, .105), .08); d = smin(d, cap_(aX, Y, Z, (.07, .0, .76), (.045, .03, .84), .05, .04), .04); d = smin(d, cap_(aX, Y, Z, (.15, .17, .12), (.17, .12, -.16), .055, .07), .05); d = np.maximum(d, -el(aX, Y, Z, (.075, .035, .865), (.016, .014, .03))); d = np.maximum(d, -(Y + .085 + .02 * np.sin(Z * 14)) * (Z > .05) - 1 * (Z <= .05))
        j = cap_(X, Y, Z, J(0, -.10), J(-.02, .72), .135, .070); j = np.maximum(j, (Y * c + Z * s_ + .10 * c) - .015 + 0 * X); return np.minimum(d, j) + .006 * np.abs(np.sin(X * 46)) * np.abs(np.sin(Z * 40 + Y * 20))
    o.sdf(fn, (-.34, -.75, -.45), (.34, .34, 1.0), .0135, skin)
    for e in (-1, 1):
        for i in range(9): f = i / 8; zz = .18 + .58 * f; x = e * (.135 - .055 * f); h = .075 + .05 * (i in (1, 7)); o.tube([(x, -.085, zz), (x * .98, -.085 - h, zz + .012)], [.019, .003], "tusk", 7); p = A(J(.02, zz - .02)); q = A(J(.02 + h * .8, zz)); o.tube([p + [x * .9, 0, 0], q + [x * .9, 0, 0]], [.016, .003], "tusk", 7)
        ball(o, (e * .195, .105, .155), (.030, .038, .050), eye, 14); o.hull(A([(e * (.222 + g * .004), .105 + y_, .165 + zz) for g in (0, 1) for y_, zz in ((.034, 0), (-.034, 0), (0, .007), (0, -.007))]), "pup"); lock(o, (e * .13, .16, -.16), (e * .20, .34, -.34), (e * .34, .44, -.62), (e * .30, .60, -.95), .070, "hornm", .9, 16, end=.06, m=12); lock(o, (e * .21, .03, -.20), (e * .36, .06, -.34), (e * .44, .02, -.50), (e * .50, .10, -.66), .038, "hornm", .9, 12, end=.05, m=10)
        for i in range(5): o.hull(A([(e * (.24 + .05 * i * .5), -.02 - .05 * i, -.15 - .05 * i), (e * (.24 + .05 * i * .5), .03 - .05 * i, -.14 - .05 * i), (e * .22, -.02 - .05 * i, -.20 - .05 * i), (e * (.40 + .03 * i), .03 - .07 * i, -.36 - .06 * i)]), "hornm")
    lock(o, J(.03, .05), J(.06, .30), J(.05, .55), J(.13, .74), .050, "lip", .4, 12); s.add(o.merge(), pos, R=R, scale=k); return lambda p: A(pos) + k * R @ A(p, float)


def wing(s, root, tips, mat="wingm", bone="scaleA", r=.12):
    """Membrane stretched between an arm and fingers. tips: finger ends, first one leads."""
    root = A(root, float); T = A(tips, float); el_ = root * .45 + T[0] * .55 + A([0, .35 * np.linalg.norm(T[0] - root) * .4, 0]); s.tube([root, (root + el_) / 2 + [0, .1, 0], el_], [r, r * .8, r * .7], bone, 12)
    for t in T: m = (el_ + t) / 2 + A([0, .08 * np.linalg.norm(t - el_), 0]); s.tube([el_, m, t], [r * .55, r * .34, r * .06], bone, 9)
    for a, b in zip([*T], [*T[1:], root]):
        n = 16; ma, mb = (el_ + a) / 2 + A([0, .08 * np.linalg.norm(a - el_), 0]), ((el_ + b) / 2 + A([0, .08 * np.linalg.norm(b - el_), 0])) if b is not root else (el_ + root) / 2; q = np.linspace(0, 1, n); E1 = [(1 - t) ** 2 * el_ + 2 * (1 - t) * t * (2 * ma - .5 * el_ - .5 * a) + t * t * a for t in q]; E2 = [(1 - t) ** 2 * el_ + 2 * (1 - t) * t * (2 * mb - .5 * el_ - .5 * b) + t * t * b for t in q]; V = A([[E1[i] * (1 - x) + E2[i] * x - (el_ * 0 + nz(A(a) + b - 2 * el_)) * np.sin(x * np.pi) * .16 * np.linalg.norm(A(a) - b) * q[i] ** 2 - A([0, 1, 0]) * np.sin(x * np.pi) * .05 * np.linalg.norm(A(a) - b) * q[i] for x in np.linspace(0, 1, n)] for i in range(n)]).reshape(-1, 3); i = np.arange(n * n).reshape(n, n); F = np.concatenate([np.stack([i[:-1, :-1], i[1:, :-1], i[:-1, 1:]], -1).reshape(-1, 3), np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3)]); sheet(s, V, F, mat, n, n)


def puffs(s, rg, c, w, h, n, mat="cloud", d=None):
    o = s.sub(); o.smooth = True
    for i in range(n): x = rg.uniform(-1, 1); r = (1 - abs(x) ** 1.6) * .55 + .18; ball(o, (x * w, rg.uniform(0, .8) * h * (1 - abs(x) ** 1.4), rg.uniform(-.5, .5) * (d or w * .5)), (w * .26 * r * rg.uniform(.7, 1.3) + h * .2, h * .52 * r * rg.uniform(.7, 1.2), w * .24 * r + h * .2), mat, 22)
    s.add(o.merge(), c, whole=True)
