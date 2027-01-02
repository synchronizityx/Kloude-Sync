"""Anime people for the Ultra preview: a tired father and a sleeping child. Faces drawn as shapes on sculpted heads, hair as real locks."""
from cars import *
from kloudray2.kit.figures import limbs as L_, ik, smin
from scipy.interpolate import RegularGridInterpolator as RG


def fam_mats(s):
    for n, c in dict(c_face=(.71, .425, .325), c_skin=(.71, .425, .325), c_face2=(.76, .48, .395), c_skin2=(.76, .48, .395), c_feat_fs=(.42, .40, .56), c_feat_fc=(.62, .29, .07), c_hair=(.085, .066, .090), c_hairk=(.235, .125, .085), c_white=(.97, .97, .96), c_iris=(.22, .13, .09), c_iris2=(.58, .36, .22), c_dark=(.05, .03, .05), c_brow=(.075, .050, .065), c_lash=(.085, .04, .055), c_mouth=(.62, .22, .20), c_blush=(.93, .42, .38), c_shirt=(.70, .70, .75), c_shirtb=(.52, .52, .66), c_tie=(.50, .13, .16), c_suit=(.135, .165, .265), c_suitb=(.095, .115, .20), c_lining=(.52, .36, .30), c_pant=(.15, .165, .235), c_belt=(.16, .09, .06), c_metal=(.85, .74, .45), c_coat=(.80, .45, .11), c_coatb=(.70, .36, .09), c_short=(.34, .46, .60), c_sock=(.96, .95, .92), c_shoe=(.86, .22, .18), c_sole=(.95, .94, .90), c_button=(.98, .97, .92), c_pinA=(.95, .33, .30), c_pinB=(.34, .66, .88), c_stick=(.82, .66, .44), c_feat_stub=(.56, .31, .24), c_feat_shade=(.58, .29, .22), c_feat_lid=(.80, .50, .44)).items(): s.mat(n, c, rough=.6)


def fhead(s, kind="man", look=(0, 0), blink=0., smile=1., seed=1, wind=(.3, .1), mouth=0., res=.0042):
    """Head centred on 0 facing +z. kind: man or kid."""
    o = s.sub(); o.smooth = True; q = np.random.default_rng(seed); kid = kind == "kid"; face, skin, hair = ("c_face2", "c_skin2", "c_hairk") if kid else ("c_face", "c_skin", "c_hair"); jw, jp, chin = (.103, .66, -.104) if kid else (.101, .70, -.128)
    def skull(X, Y, Z):
        d = np.sqrt((X / .108) ** 2 + ((Y - .035) / .120) ** 2 + ((Z + .008) / .118) ** 2) - 1; t = np.clip((.02 - Y) / (.02 - chin), 0, 1); w = jw * (1 - jp * t ** (2.0 if kid else 2.3)) + .003; j = np.maximum(np.sqrt((X / w) ** 2 + ((Z - .022 - .02 * t) / (.083 * (1 - .50 * t ** 1.6))) ** 2) - 1, (-Y + chin) / .08); j = np.maximum(j, (Y - .05) / .1); h = np.clip(.5 + .5 * (j - d) / .30, 0, 1); r = ((j + (d - j) * h - .30 * h * (1 - h)) * .085)
        a = np.sqrt(X ** 2 + ((Y + .024) * .62) ** 2 + (Z - (.100 if kid else .1035)) ** 2) - (.0065 if kid else .0090); r = smin(r, a, .012); k = np.sqrt((np.abs(X) - .056) ** 2 + (Y + .036) ** 2 + (Z - .062) ** 2) - (.030 if kid else .022); return smin(r, k, .02).astype(np.float32)
    o.sdf(skull, (-.13, -.16, -.15), (.13, .18, .15), res, face); gx, gy = np.linspace(-.10, .10, 101), np.linspace(-.13, .12, 121); XX, YY = np.meshgrid(gx, gy); fr = np.zeros_like(XX); hit = np.zeros(XX.shape, bool)
    for z in np.linspace(.15, 0, 220): v = skull(XX, YY, np.full_like(XX, z)) < 0; fr[v & ~hit] = z; hit |= v
    F = RG((gy, gx), fr, bounds_error=False, fill_value=.02); at = lambda p, l: A([[x, y, float(F((y, x))) + l] for x, y in p])
    def patch(p, m, l): p = at(p, l); c = p.mean(0); o.mesh(np.vstack([p, c]), [[i, (i + 1) % len(p), len(p)] for i in range(len(p))], m, np.tile([0, .1, 1.], (len(p) + 1, 1)))
    line = lambda p, r, m, l: o.tube(at(p, l), r, m, 6); t = np.linspace(0, 2 * np.pi, 44); W, H0 = (.0235, .0235) if kid else (.0225, .0165); H = H0 * (1 - blink); ec = -.012 if kid else -.002
    for e in (-1, 1):
        cx, cy = e * .0445, ec
        if blink > .8:   # asleep: one soft curve, lashes resting on the cheek
            a = np.linspace(.12, np.pi - .12, 17); x = cx + W * 1.08 * np.cos(a); y = cy - .006 - .0088 * np.sin(a) + .0016 * e * np.cos(a); line(np.stack([x, y], 1), .0008 + .0017 * np.sin(a) ** .6, "c_lash", .0022)
            for f in (.14, .34, .55, .75): b = (1 - f) * .25 + f * 1.35; p = A([cx + e * W * 1.05 * np.cos(b), cy - .006 - .0088 * np.sin(b)]); line([p, p + [e * .0026, -.0034], p + [e * .0062, -.0050]], [.0011, .0008, .0003], "c_lash", .0024)
            a = np.linspace(.6, 2.4, 9); line(np.stack([cx + W * .98 * np.cos(a), cy + .0070 + .0045 * np.sin(a)], 1), .00055, "c_blush", .0012)
        else:
            patch(np.stack([cx + W * np.cos(t), cy + np.where(np.sin(t) > 0, H * .96, H0 * .62) * np.sin(t) - .0015 * e * np.cos(t)], 1), "c_white", .0012); ix, iy = cx + .0070 * look[0], cy + .004 * look[1]; clip = lambda p: A([[x, np.clip(y, cy - H0 * .60, cy + H * .92)] for x, y in p]); circ = lambda rx, ry, dx=0, dy=0: clip(np.stack([ix + dx + rx * np.cos(t), iy + dy + ry * np.sin(t)], 1))
            patch(circ(.0118, .0150), "c_dark", .0020); patch(circ(.0106, .0138), "c_iris", .0026); patch(circ(.0078, .0062, 0, -.0060), "c_iris2", .0032); patch(circ(.0050, .0070, 0, .0005), "c_dark", .0038); patch(circ(.0035, .0035, -.0040, .0040), "c_white", .0046); patch(circ(.0016, .0018, .0045, -.0055), "c_white", .0046)
            a = np.linspace(np.pi * .99, .01, 17) if e > 0 else np.linspace(.01, np.pi * .99, 17); la = np.stack([cx + W * 1.06 * np.cos(a), cy + H * 1.04 * np.sin(a) - .0015 * e * np.cos(a)], 1); line(np.vstack([la, la[-1] + [e * .0050, -.0016]]), np.append(.0010 + .0017 * np.linspace(.2, 1, 17), .0005), "c_lash", .0042)
            a = np.linspace(.45, 2.6, 11); line(np.stack([cx + W * 1.02 * np.cos(a), cy + .0048 + H * 1.16 * np.sin(a)], 1), .00065, "c_lash", .0011); a = np.linspace(-.35, -1.15, 8) if e > 0 else np.linspace(np.pi + .35, np.pi + 1.15, 8); line(np.stack([cx + W * np.cos(a), cy + H0 * .62 * np.sin(a)], 1), np.linspace(.0011, .0004, 8), "c_lash", .0026)
            line([(cx - e * .010, cy - .0190), (cx + e * .002, cy - .0215), (cx + e * .013, cy - .0195)], [.0003, .0007, .0003], "c_feat_stub", .0009)
        x = np.linspace(-.021, .025, 11); by = cy + (.0400 if kid else .0315); tilt = .22 if kid else .16; line(np.stack([cx + e * x, by + .0035 * np.sin(np.linspace(.3, 2.9, 11)) - tilt * x * (1 if kid else .8)], 1), (.0014 if kid else .0031) * np.sin(np.linspace(.5, 2.95, 11)) ** .8 + .0004, "c_hairk" if kid else "c_brow", .0022)
        if kid: patch(np.stack([e * .059 + .0155 * np.cos(t), -.0435 + .0078 * np.sin(t)], 1), "c_blush", .0009); [line([(e * .059 + d - .0016, -.0400), (e * .059 + d - .0044, -.0470)], [.0005, .0003], "c_mouth", .0015) for d in (-.006, 0, .006)]
        L_(o, [((e * .104, -.020, -.012), (e * .115, .022, -.022), .0115, .0150, .01)], skin, res=.004, wob=0); o.tube([(e * .117, -.012, .000), (e * .121, .012, -.006), (e * .117, .026, -.014)], .0012, "c_blush", 6)
    ny = -.040 if kid else -.050
    if kid: o.tube(at([(-.0012, ny + .009), (.0030, ny), (-.0020, ny - .0030)], .0026), [.0003, .0010, .0005], "c_blush", 6)
    else: patch(A([(.0025, ny + .030), (.0062, ny + .012), (.0100, ny - .0010), (.0040, ny - .0040), (-.0030, ny - .0042), (.0016, ny + .004)]), "c_feat_shade", .0012); line([(-.0050, ny - .0030), (.0010, ny - .0058), (.0072, ny - .0036)], [.0004, .0011, .0004], "c_mouth", .0020)
    my = -.071 if kid else -.0845; x = np.linspace(-1, 1, 15); mw = .0115 if kid else .0200
    if mouth: patch(np.stack([.0052 * np.cos(t) + .002, my - .001 + .0048 * mouth * np.sin(t)], 1), "c_mouth", .0014)
    else: line(np.stack([mw * x, my + .0045 * smile * x * x - .002 * smile + .0006 * x], 1), .00125 * (1 - .5 * x * x) + .0003, "c_mouth", .0018); line([(mw * .32 * x_, my - .0085 - .0008 * (1 - x_ * x_)) for x_ in (-1, 0, 1)], [.0002, .0006, .0002], "c_feat_stub", .0010)
    if not kid:
        for i in range(70): a = q.uniform(-1, 1); y = -.100 - .022 * q.random() + .030 * a * a; line([(a * .052, y), (a * .052 + .0008, y - .0022)], .00034, "c_feat_stub", .0006)
    def cap(X, Y, Z): d = np.sqrt((X / .1185) ** 2 + ((Y - .045) / .1215) ** 2 + ((Z + .018) / .127) ** 2) - 1; lo = (-.10 if kid else -.045); return np.maximum(np.maximum(d * .11, np.minimum(Z + .012 - .9 * (Y - .085), .2) * .8), lo - Y).astype(np.float32)
    o.sdf(cap, (-.15, -.12, -.18), (.15, .19, .14), .0055, hair)
    def lock(a, b, c, d, r, flat=.42, n=15, m=10):
        u = np.linspace(0, 1, n)[:, None]; P = (1 - u) ** 3 * A(a) + 3 * (1 - u) ** 2 * u * A(b) + 3 * (1 - u) * u * u * A(c) + u ** 3 * A(d); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; out = P - A([0, .03, -.015]); out /= np.linalg.norm(out, axis=1, keepdims=True) + 1e-9; U = np.cross(T, out); U /= np.linalg.norm(U, axis=1, keepdims=True) + 1e-9; N = np.cross(U, T); w = r * np.clip(np.sin(np.pi * np.clip(.16 + .84 * u[:, 0], 0, 1)) ** .75, 0, 1); w[-1] = .0003; an = np.linspace(0, 2 * np.pi, m, endpoint=False)
        V = np.concatenate([P[i] + np.outer(np.cos(an) * w[i], U[i]) + np.outer(np.sin(an) * w[i] * flat, N[i]) for i in range(n)]); NN = np.concatenate([np.outer(np.cos(an) * flat, U[i]) + np.outer(np.sin(an), N[i]) for i in range(n)]); o.mesh(V, [f for i in range(n - 1) for j in range(m) for f in ([i * m + j, i * m + (j + 1) % m, (i + 1) * m + j], [i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j])], hair, NN / (np.linalg.norm(NN, axis=1, keepdims=True) + 1e-9))
    wx, wy = wind; top = A([.012, .158, .022]); zf = lambda x, y: float(F((min(y + .03, .11), np.clip(x, -.095, .095)))) + .018
    if kid:
        for x, y, r in ((-.096, -.018, .017), (-.078, .006, .018), (-.058, .018, .019), (-.036, .010, .018), (-.014, .022, .019), (.008, .013, .018), (.030, .022, .019), (.053, .012, .018), (.076, .004, .018), (.095, -.020, .017)): z = zf(x, y); lock(top + [x * .30, 0, 0], top + [x * .8, -.004, .080], [x * 1.03 - wx * .012, y + .050, z + .017], [x + wx * .030, y - .012 + wy * .02, z + .001], r)
        for i in range(30):
            a = np.pi * (-.12 + 1.24 * i / 29); b = A([.121 * np.cos(a), 0, -.018 - .126 * np.sin(a)]); tip = A([b[0] * .98 + wx * .02, -.112 - .010 * (i % 3) + q.normal(0, .003), b[2] * .98 + .012]); lock([b[0] * .35, .155, b[2] * .35], [b[0] * 1.12, .128, b[2] * 1.14], [b[0] * 1.30, -.030, b[2] * 1.20], tip, .027, .55, 17)
        ball(o, (.098, .072, .062), .0125, "c_button", 12); [ball(o, A([.098, .072, .066]) + .0150 * A([np.cos(k) * .6, np.sin(k), -np.cos(k) * .6]), .0098, "c_pinA", 10) for k in np.arange(0, 6.2, 1.2566)]   # a flower clip
    else:
        part = A([-.040, .158, .040])   # parted, pushed over with one hand on the train
        for dx, dz, e1, e2, e3, r in ((.000, .012, (.016, .176, .090), (.070, .128, .118), (.082, .040, .096), .025), (.006, .004, (.030, .182, .078), (.094, .130, .098), (.104, .040, .066), .025), (-.004, .016, (.000, .168, .100), (.046, .118, .129), (.056, .044, .109), .023), (-.008, .018, (-.014, .160, .104), (.018, .112, .134), (.026, .050, .116), .020), (-.010, .018, (-.034, .158, .100), (-.014, .112, .130), (-.004, .062, .117), .015), (.012, -.008, (.046, .186, .058), (.108, .132, .068), (.112, .046, .034), .025)): a0 = part + [dx, 0, dz - .012]; lock(a0, e1, e2, A(e3) + [wx * .012, 0, 0], r, .46, 18)
        for e1, e2, e3, r in (((-.062, .168, .070), (-.092, .120, .096), (-.090, .046, .078), .021), ((-.072, .164, .050), (-.108, .116, .064), (-.106, .040, .044), .021), ((-.054, .166, .086), (-.070, .120, .116), (-.066, .056, .100), .016)): lock(part + [-.004, 0, -.004], e1, e2, e3, r, .46, 16)
        for i in range(40):
            a = np.pi * (-.10 + 1.20 * i / 39); b = A([.121 * np.cos(a), 0, -.018 - .126 * np.sin(a)]); side = abs(np.cos(a)) > .72; fl = .010 * np.sin(i * 2.3); tip = A([b[0] * (.98 if side else 1.0) + wx * .015, (.006 if side else -.066) - .010 * (i % 3), b[2] * 1.0]); lock([b[0] * .24 - .010, .164, b[2] * .24 + .01], [b[0] * (1.02 + fl), .156 + fl, b[2] * 1.06], [b[0] * 1.17, .066, b[2] * 1.12], tip, .0215, .5, 15)
        for x, z, e in ((.02, -.01, (.060, .186, -.030)), (-.03, -.03, (-.070, .180, -.060)), (.03, -.05, (.050, .176, -.100))): lock(top + [x, -.004, z - .02], top + [x * 1.4, .020, z - .03], A(e) + [0, .006, 0], e, .012, .5, 10)
    return o.merge()


def ribbon(o, P, W, m, thick=.006, up=(0, 0, 1)):
    """A smooth strap along P, half-width W at each point, facing up."""
    P = A(P, float); W = A(W, float); n = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S = np.cross(T, up); S /= np.linalg.norm(S, axis=1, keepdims=True); N = np.cross(S, T); V = np.concatenate([P - S * W[:, None], P + N * thick, P + S * W[:, None]]); NN = np.concatenate([N - S * .35, N, N + S * .35]); F = [q for i in range(n - 1) for a in (0, n) for q in ([a + i, a + i + 1, a + n + i], [a + i + 1, a + n + i + 1, a + n + i])]; o.mesh(V, F + [f[::-1] for f in F], m, NN)


def folds_(o, pr, lines, m, r=.0026, k=.04):
    """Drawn creases laid on a body made of capsules. lines: list of (x, y) paths, seen from the front."""
    def dist(p):
        d = None
        for a, b, r1, r2, kk in pr: a, b = A(a, float), A(b, float); v = b - a; t = np.clip((p - a) @ v / max(1e-9, v @ v), 0, 1); e = np.linalg.norm(p - a - v * t) - (r1 + (r2 - r1) * t); d = e if d is None else float(smin(np.float64(d), np.float64(e), kk))
        return d
    for path in lines:
        q = A(path, float); u = np.linspace(0, 1, 16); c = CubicSpline_(np.linspace(0, 1, len(q)), q)(u); P = []
        for x, y in c:
            z = .34
            for _ in range(60):
                d = dist(A([x, y, z]))
                if d < .0012: break
                z -= max(.0015, d * .8)
            if z > -.02: P.append([x, y, z])
        if len(P) < 5: continue
        u = np.linspace(0, 1, len(P)); o.tube(P, list(r * np.sin(np.pi * np.clip(u * .92 + .05, 0, 1)) ** .8 + .0002), m, 6)


def CubicSpline_(t, q):
    from scipy.interpolate import CubicSpline
    return CubicSpline(t, q) if len(q) > 2 else (lambda u: q[0] + (q[1] - q[0]) * np.asarray(u)[:, None])


def hand_(o, W, H, pal, m="c_skin", k=1., curl=.4, res=.0052, side=1):
    """Simple drawn hand. W wrist, H direction point, pal: palm normal. side 1 is a left hand, -1 a right hand."""
    W = A(W, float); d = nz(A(H, float) - W); u = nz(np.cross(d, pal)); v = np.cross(u, d); u = u * side; pr = [(W - d * .03 * k, W + d * .045 * k, .0255 * k, .0300 * k, .018 * k), (W + d * .03 * k - u * .020 * k, W + d * .062 * k - u * .044 * k + v * .014 * k, .0125 * k, .0095 * k, .010 * k)]
    for j in range(4): a = W + d * .062 * k + u * (j - 1.4) * .0155 * k; b = a + (d * (1 - .5 * curl) + v * curl * .7) * .034 * k; pr += [(a, b, .0112 * k, .0100 * k, .006 * k), (b, b + (d * (1 - 1.5 * curl) + v * curl * 1.1) * .030 * k, .0100 * k, .0078 * k, .004 * k)]
    for j in range(3):   # a drawn line between the fingers, back and front
        g = u * (j - .9) * .0155 * k
        for sd in (-1, 1): q = [W + d * .052 * k + g + v * sd * .0125 * k]; a = W + d * .066 * k + g; b = a + (d * (1 - .5 * curl) + v * curl * .7) * .034 * k; c = b + (d * (1 - 1.5 * curl) + v * curl * 1.1) * .024 * k; o.tube([q[0], a + v * sd * .0098 * k, b + v * sd * .0088 * k, c + v * sd * .0070 * k], [.0004, .0013 * k, .0013 * k, .0005], "c_feat_shade", 6)
    L_(o, pr, m, res=res, wob=0)
