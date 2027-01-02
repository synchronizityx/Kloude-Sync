"""The place: an eclipse that never ends, stone towers, rubble, rain, fire, and the ring machine."""
from dusk import *


def world(s, wet=1):
    M = s.mat
    M("stone", (.115, .112, .108), rough=.78 - .25 * wet, tex="concrete", tscale=4.2, tbump=1.2); M("stoneb", (.070, .070, .072), rough=.72 - .25 * wet, tex="concrete", tscale=3.1, tbump=1.2); M("stonec", (.165, .150, .130), rough=.8 - .2 * wet, tex="plaster", tscale=4.5); M("void", (.010, .010, .012), rough=.8)
    M("road", (.060, .061, .064), rough=.50 if wet else .8, tex="asphalt", tscale=3.4, tbump=.9); M("mud", (.060, .050, .040), rough=.55, tex="dirt", tscale=1.6); M("rebar", (.20, .095, .05), rough=.75, tex="rust", tscale=.4)
    M("hullm", (.085, .084, .080), rough=.48, tex="paint", tscale=3.2, coat=.15 * wet); M("hulln", (.050, .050, .052), rough=.5, tex="paint", tscale=2.4, coat=.15 * wet); M("hullp", (.20, .175, .135), rough=.5, tex="paint", tscale=2.9); M("rustm", (.17, .085, .045), rough=.75, tex="rust", tscale=2.2); M("tread", (.035, .034, .033), rough=.55, metal=.4, tex="metal", tscale=1.1)
    M("chrome", (.46, .45, .43), rough=.3, metal=1); M("accent", (.50, .47, .41), rough=.5, tex="paint", tscale=1); M("hullb", (.05, .05, .052), rough=.5, tex="paint", tscale=2)
    M("win", (0, 0, 0), e=(7.5, 4.0, 1.3)); M("winc", (0, 0, 0), e=(1.1, 1.7, 2.1)); M("search", (0, 0, 0), e=(60, 66, 74)); M("warn", (0, 0, 0), e=(30, 3.2, .9))
    M("fireA", (0, 0, 0), e=(17, 6.2, 1.2)); M("fireB", (0, 0, 0), e=(7, 1.7, .24)); M("fireC", (0, 0, 0), e=(1.7, .27, .035)); M("soot", (.018, .016, .015), rough=.95); M("ember", (0, 0, 0), e=(30, 9, 1.4)); M("tracer", (0, 0, 0), e=(18, 52, 66)); M("tracr", (0, 0, 0), e=(70, 20, 6)); M("rain", (0, 0, 0), e=(.085, .10, .115)); M("flash", (0, 0, 0), e=(150, 190, 210))
    M("banner", (.22, .030, .022), rough=.8, tex="cloth", tscale=.5, trans=.25); M("bannerb", (.15, .135, .11), rough=.85, tex="cloth", tscale=.5, trans=.25)
    M("ring", (0, 0, 0), e=(0, 0, 0)); M("disc", (.002, .002, .0025), rough=1)


def eclipse(s, d, r=8.0, hor=(.42, .40, .40), zen=(.045, .060, .085), corona=(2.9, 2.35, 1.7), power=1.0, clouds=.75, cover=.43, seed=3, plumes=(), h=2048, fires=(), dist=3000, rim=1.0, fill=(.16, .20, .25)):
    """Sky with a black sun: a hot ring, streaming corona, torn cloud, smoke standing on the horizon. d points at it, r in degrees."""
    d = nz(d); E, D = sky(hor, zen, d, glow=(.95, .72, .48), glow_amt=.55 * power, tight=7, fall=3.2, cloud=clouds, cloud_col=(.16, .155, .16), cover=cover, seed=seed, h=h)
    E = E - np.asarray((.95, .72, .48)) * (np.clip(D @ f32(d), 0, 1) ** 350 * 1.8)[..., None]; E = np.maximum(E, .004)
    u = nz(np.cross([0, 1, 0], d)); v = np.cross(d, u); an = np.arccos(np.clip(D @ f32(d), -1, 1)); R = np.radians(r); th = np.arctan2(D @ f32(v), D @ f32(u)); q = np.maximum(an - R, 0)
    near = an < 1.1; st = np.zeros_like(an); st[near] = fbA(f32(np.cos(th[near]) * 3.2), f32(np.sin(th[near]) * 3.2), f32(q[near] * 1.5 + seed), 5); st = np.clip(st * 2.2 - .45, 0, 2)
    c = (9.0 * np.exp(-q / (.022 * R)) + 2.6 * np.exp(-q / (.07 * R)) + .85 * st * np.exp(-q / (.42 * R)) + .22 * np.exp(-q / (1.5 * R))) * (an > R * .985); dim = 1 - .55 * np.clip((fbA(f32(D[..., 0] * 5), f32(D[..., 1] * 16), f32(D[..., 2] * 5 + seed), 5) - .5) * 5, 0, 1)
    E = E + np.asarray(corona) * power * (c * dim)[..., None]; E = E * np.where(an < R, .02, 1)[..., None]
    az = np.arctan2(D[..., 0], -D[..., 2]); el = np.arcsin(np.clip(D[..., 1], -1, 1))
    for a0, w, top, lean, dens, k in plumes:   # smoke columns: heading (radians, 0 = -z), width, height, lean, darkness, seed
        t = np.clip(el / top, 0, 1.3); ce = a0 + lean * t ** 1.5; ww = w * (.35 + 1.5 * t); m = np.abs(az - ce) < ww * 2.5; m &= (el > -.02) & (t < 1.3); n = np.zeros_like(el); x = (az[m] - ce[m]) / ww[m]; n[m] = np.clip(1.25 - np.abs(x) * 1.15 - 1.0 * np.clip(t[m] - .55, 0, 1) + 1.9 * (fbA(f32(x * 1.3 + k), f32(t[m] * 5 * top / w * .16 - k), f32(x * 0 + k * 3.1), 6) - .5), 0, 1); a = np.clip(n * 2.2, 0, 1) * dens; E = E * (1 - a[..., None]) + a[..., None] * np.asarray((.030, .029, .031)) * (1 + 2.0 * np.clip(n, 0, 1)[..., None] * (1 - t.clip(0, 1))[..., None] * np.asarray((1.9, .8, .3)))
    for a0, w, hgt, col in fires: E = E + np.asarray(col) * (np.exp(-((az - a0) / w) ** 2) * np.exp(-np.clip(el, 0, 2) / hgt) * (el > -.05))[..., None]
    if rim: a = np.linspace(0, 2 * np.pi, 181); rr = np.tan(R) * dist; lop = lambda t: .0045 + .020 * np.clip(np.cos(t - 2.2), 0, 1) ** 3 + .008 * np.clip(np.cos(t + .6), 0, 1) ** 6; c0 = d * dist; P0 = A([c0 + (u * np.cos(t) + v * np.sin(t)) * rr for t in a]); P1 = A([c0 + (u * np.cos(t) + v * np.sin(t)) * rr * (1 + lop(t) * rim) for t in a]); s.eclipse = (P0, P1, c0)
    b = np.clip(-(D @ f32(nz((d[0], 0, d[2])))) * .9 + .25, 0, 1) * np.clip(D[..., 1] * 1.5 + .45, 0, 1); E = E + np.asarray(fill) * b[..., None]
    V = np.concatenate([P0, P1]); n = len(a); F = [[i, i + 1, n + i] for i in range(n - 1)] + [[i + 1, n + i + 1, n + i] for i in range(n - 1)]; 0; s.mesh(np.vstack([P0, c0]), [[i, i + 1, n] for i in range(n - 1)], "disc")
    return E.astype(np.float32), D


def chunk(s, rg, c, r, mat="stone", flat=.6):
    """A broken block of wall."""
    p = rg.uniform(-1, 1, (11, 3)); p /= np.abs(p).max(1, keepdims=True) ** .8; s.hull(p * A([1, flat, rg.uniform(.5, 1)]) * r, mat, R=rot("y", rg.uniform(0, 360)) @ rot("x", rg.uniform(-35, 35)) @ rot("z", rg.uniform(-35, 35)), c=c)


def rubble(s, rg, c, r, n, size=(.05, .5), h=.6, mats=("stone", "stone", "stoneb", "stonec"), bars=0, G=None):
    for i in range(n):
        a, d = rg.uniform(0, 6.283), r * rg.random() ** .7; x, z = c[0] + d * np.cos(a), c[2] + d * np.sin(a); k = size[0] * (size[1] / size[0]) ** (rg.random() ** 2.2); y = (G(x, z) if G else c[1]) + h * max(0, 1 - d / r) * rg.random() + k * .15; chunk(s, rg, (x, y, z), k, mats[rg.integers(len(mats))])
    for i in range(bars):
        a, d = rg.uniform(0, 6.283), r * .7 * rg.random(); p = A([c[0] + d * np.cos(a), c[1] + h * .4, c[2] + d * np.sin(a)]); q = nz((rg.normal(), rg.uniform(.5, 2), rg.normal())); l = rg.uniform(.5, 1.6); s.tube([p, p + q * l * .6, p + q * l + A([rg.normal(), -.3, rg.normal()]) * .2], .011, "rebar", 6)


def tower(s, rg, x, z, w, d, h, face=(1, 0, 0), y0=0, lit=.10, broken=0, mn=1.7, th=.16, fins=True, cap=True):
    """Cast-stone block with relief plates, slit windows, ledges and fins. face: which way the detailed front looks (+-x or +-z)."""
    f = A(face, float); u = np.cross((0, 1, 0), f); hw = (w if abs(f[0]) < .5 else d) / 2; hd = (d if abs(f[0]) < .5 else w) / 2; c = A([x, y0, z], float); P = lambda a, b, q=0: c + u * a + A([0, b, 0]) + f * (hd + q); B = lambda a, b, q, ha, hb, hq, m: s.box(P(a, b, q), np.abs(u) * ha + A([0, hb, 0]) + np.abs(f) * hq, m, bev=.02)
    top = [h * (1 - broken * rg.random()) for _ in range(5)]; a = np.linspace(-hw, hw, 5)
    for i in range(4): s.hull(A([c + u * q + A([0, y, 0]) + f * g * hd * .995 for q, t in ((a[i] - .01, top[i]), (a[i + 1] + .01, top[i + 1])) for y in (-1.5, t) for g in (-1, 1)]), "stoneb")
    lv = 0; H = min(top)
    while lv < H - 1:
        e = min(H, lv + rg.uniform(5, 8)); panels(s, [P(-hw, lv), P(hw, lv), P(hw, e), P(-hw, e)], rg, mats=("stone", "stoneb", "stone", "stonec"), base=None, mn=mn, th=th, gap=.03, detail=.0); B(0, e, .12, hw + .12, .16, .22, "stone"); lv = e
    for i in range(int(hw * 2 / 1.5)):
        for j in range(int(H / 2.6)):
            r = rg.random(); q = -hw + .9 + i * 1.5
            if r < .62 and abs(q) < hw - .4: y = 2.4 + j * 2.6; B(q, y, .14, .20, .75, .05, "void"); B(q, y - .82, .22, .30, .05, .10, "stone"); r < .62 * lit and B(q, y + rg.uniform(-.1, .1), .195, .15, .62 * rg.uniform(.4, 1), .004, "win" if rg.random() < .7 else "winc")
    if fins:
        for q in np.linspace(-hw, hw, max(2, int(hw / 2.2)) + 1): s.hull(A([P(q + g * .22, y, k) for g in (-1, 1) for y, k in ((-1, 0), (-1, .95), (H * .55, .62), (H * .8, .25), (H * .8, 0))]), "stone")
    for i in range(int(2 + hw)): q = rg.uniform(-hw, hw); y1 = rg.uniform(2, H); s.tube([P(q, 0, .22), P(q, y1, .22), P(q + .25, y1 + .3, .05)], rg.uniform(.03, .08), rg.choice(["rustm", "hulln", "tread"]), 7)
    return P


def cable(s, a, b, sag, r=.02, mat="void", cloths=0, rg=None, L=1.1):
    a, b = A(a, float), A(b, float); t = np.linspace(0, 1, 22)[:, None]; P = a + (b - a) * t - A([0, 1, 0]) * sag * 4 * t * (1 - t); s.tube(P, r, mat, 6)
    for i in range(cloths):
        k = rg.integers(3, 18); p = P[k]; dr = nz(P[k + 1] - p); w = rg.uniform(.3, .6); l = L * rg.uniform(.5, 1.3); n, m = 10, 12; V = [p + dr * w * (x - .5) + A([0, -l * y, 0]) + np.cross(dr, (0, 1, 0)) * (.16 * l * np.sin(x * 5 + y * 3 + i) * y + .35 * l * y * y) for y in np.linspace(0, 1 - .18 * rg.random(), m) for x in np.linspace(0, 1, n)]; V = A(V); q = np.arange(n * m).reshape(m, n); F = np.concatenate([np.stack([q[:-1, :-1], q[1:, :-1], q[:-1, 1:]], -1).reshape(-1, 3), np.stack([q[1:, :-1], q[1:, 1:], q[:-1, 1:]], -1).reshape(-1, 3)]); sheet(s, V, F, rg.choice(["banner", "bannerb", "bannerb"]), n, m)


def blast(s, c, r, seed=1, res=.055, lift=1.3, smoke=1.0):
    """A fireball: churned lumps, hot in the folds and sooty outside."""
    f = lambda q, g, a=0: f32(q * g / r + seed * 3.7 + a)
    def fn(X, Y, Z): d = np.sqrt(X * X + (Y / lift) ** 2 + Z * Z) - r * .78; n = fbA(f(X, 1.7), f(Y, 1.7, 2), f(Z, 1.7, 5), 5); return d + r * 1.25 * (np.abs(n - .5) * 2 - .22)
    def pick(p): n = fbA(f(p[:, 0], 1.7), f(p[:, 1], 1.7, 2), f(p[:, 2], 1.7, 5), 5); k = np.abs(n - .5) * 2; h = p[:, 1] / r; q = np.linalg.norm(p / [1, lift, 1], axis=1) / r; e = k * 1.6 + .55 * (1.05 - q) - .30 * h * smoke + .25; return np.select([e > .62, e > .40, e > .22], [0, 1, 2], 3), ["fireA", "fireB", "fireC", "soot"]
    k = r * 1.75; s.sdf(fn, (-k, -r * .9, -k), (k, k * lift, k), res * r, "soot", c=c, pick=pick)


def sparks(s, rg, c, n, spread, v=(0, 1, 0), r=(.004, .010), L=(.02, .12), mat="ember"):
    for i in range(n): p = A(c) + rg.normal(0, 1, 3) * A(spread); d = nz(A(v) + rg.normal(0, .5, 3)); l = rg.uniform(*L); k = rg.uniform(*r); s.tube([p, p + d * l], [k, k * .3], mat, 5, cap=False)


def rainfall(s, rg, cam, tgt, n=2600, near=.9, far=16, fov=70, slant=(.10, -1, .05), r=.0011, L=.24, mat="rain"):
    w = nz(A(tgt, float) - cam); u = nz(np.cross(w, (0, 1, 0))); v = np.cross(u, w); k = np.tan(np.radians(fov / 2)); d = nz(slant)
    for i in range(n): z = near + (far - near) * rg.random() ** .8; p = A(cam) + w * z + u * z * k * 1.9 * rg.uniform(-1, 1) + v * z * k * 1.1 * rg.uniform(-1, 1); l = L * rg.uniform(.5, 1.3) * (.6 + z * .06); e = r * (.6 + z * .13); s.tube([p, p + d * l], [e, e * .6], mat, 4, cap=False)


def ringwar(s, pos, R=17., yaw=0, rg=None, width=5.0, lean=0, lod=1.0):
    """The siege ring: a hollow wheel the size of a city block, tracks on its rim, a hanging keep inside. Rolls along local x. Hole faces z."""
    rg = rg or np.random.default_rng(5); o = s.sub(); hw = width / 2; ri = R * .735; P = lambda r, a, z: A([r * np.cos(a), R + r * np.sin(a), z]); N = int(66 * lod)
    def band(r0, r1, z0, z1, mat, n=96, a0=0, a1=2 * np.pi):
        t = np.linspace(a0, a1, n + 1)
        for a, b in zip(t, t[1:]): o.hull(A([P(r, q, z) for r in (r0, r1) for q in (a, b) for z in (z0, z1)]), mat)
    band(ri, R * .955, -hw * .80, hw * .80, "hulln")
    for i in range(N):   # track shoes with cleats
        a = 2 * np.pi * i / N; w = 2 * np.pi / N * .44; o.hull(A([P(r, a + g * w * k, z) for g in (-1, 1) for r, k in ((R * .955, 1), (R * .992, .92)) for z in (-hw, hw)]), "tread")
        for z in (-hw * .55, 0, hw * .55): o.hull(A([P(r, a + g * w * k, z + e * hw * .20) for g in (-1, 1) for r, k in ((R * .99, .55), (R * 1.018, .30)) for e in (-1, 1)]), "tread")
    for e in (-1, 1):   # armoured side faces: three rows of plates, bolts, lamps
        rows = ((ri * 1.005, ri * 1.10, 48, .30), (ri * 1.11, R * .90, 32, .46), (R * .905, R * .952, 64, .25))
        for r0, r1, n, t in rows:
            for i in range(n):
                if rg.random() < .05: continue
                a, b = 2 * np.pi * (i + .03) / n, 2 * np.pi * (i + .97) / n; z = e * hw * .80; q = t * rg.uniform(.75, 1.25); m = rg.choice(["hullm", "hullm", "hulln", "hullp", "rustm"], p=[.42, .25, .20, .07, .06]); o.hull(A([P(r, g, z + e * k) for r, k in ((r0, 0), (r1, 0), (r0 + .12, q), (r1 - .12, q)) for g in (a, b)]), m)
                if r1 - r0 > 1 and rg.random() < .55: am, rm = (a + b) / 2, (r0 + r1) / 2; c = P(rm, am, z + e * q); o.lathe([(0, .16), (.34, .16), (.42, .08), (.42, -.05)], c, "hulln", 18, axis=(0, 0, e)); o.lathe([(0, .17), (.20, .17)], c, "warn" if rg.random() < .12 else "void", 14, axis=(0, 0, e))
        for i in range(40): a = 2 * np.pi * i / 40; c = P(R * .927, a, e * (hw * .80 + .30)); o.lathe([(0, .09), (.13, .07), (.15, -.05)], c, "tread", 10, axis=(0, 0, e))
        for a, L_ in ((.55, 2.3), (2.55, 2.3), (3.9, 1.6), (5.4, 1.6)): c = P(ri * 1.16, a, e * (hw * .80 + .5)); o.lathe([(0, .9), (.55, .8), (.95, .3), (1.05, -.2)], c, "hullm", 24, axis=(0, 0, e)); [o.cyl(c + A([g * .28, 0, e * .5]), c + A([g * .28 + 1.0 * np.cos(a), .25, e * (L_ + .4)]), [.13, .09], "tread", 12) for g in (-1, 1)]
    for i in range(36):   # ribs inside the rim
        a = 2 * np.pi * i / 36; o.hull(A([P(r, a + g * .018, z) for r in (ri * .955, ri * 1.01) for g in (-1, 1) for z in (-hw * .74, hw * .74)]), "rustm" if i % 6 == 0 else "hullm"); i % 3 == 0 and o.hull(A([P(ri * .950, a + .06 + g * .012, z) for r in (1,) for g in (-1, 1) for z in (-hw * .5, hw * .5)] + [P(ri * .965, a + .06 + g * .012, z) for g in (-1, 1) for z in (-hw * .5, hw * .5)]), "win")
    # the keep: rides the inside of the rim on rollers, stays level
    k = o.sub(); q = ri * .50; yb = R - ri * .955; W_ = ri * .46
    sec = lambda w, t, b, c: [(w, b + c), (w, t - c), (w - c, t), (-w + c, t), (-w, t - c), (-w, b + c), (-w + c, b), (w - c, b)]
    for (z0, w0, t0), (z1, w1, t1) in (((-hw * .95, W_ * .8, yb + q * .62), (-hw * .55, W_, yb + q * .74)), ((-hw * .55, W_, yb + q * .74), (hw * .55, W_, yb + q * .74)), ((hw * .55, W_, yb + q * .74), (hw * .95, W_ * .8, yb + q * .62))): loft(k, [(z0, sec(w0, t0, yb + .9, .9)), (z1, sec(w1, t1, yb + .9, .9))], rg, cap=("hulln", "hulln"), mats=("hullm", "hullm", "hulln"), base="hulln", mn=1.0, th=.10, detail=.0)
    for x in np.linspace(-W_ * .68, W_ * .68, 9):
        for z in (-hw * .96, hw * .96): k.box((x, yb + q * .46, z), (.22, .16, .05), "win" if rg.random() < .75 else "void")
    k.hull(A([(x * W_ * w, y, z * hw) for x in (-1, 1) for w, y, z in ((.62, yb + q * .70, -.62), (.62, yb + q * .70, .62), (.48, yb + q * 1.05, -.45), (.48, yb + q * 1.05, .45))]), "hullm"); k.hull(A([(x * W_ * w, y, z * hw) for x in (-1, 1) for w, y, z in ((.30, yb + q * 1.04, -.32), (.30, yb + q * 1.04, .32), (.20, yb + q * 1.34, -.22), (.20, yb + q * 1.34, .22))]), "hulln")
    for x in np.linspace(-W_ * .42, W_ * .42, 7): [k.box((x, yb + q * .90, z * hw), (.17, .20, .05), "winc", rot("x", -z * 20)) for z in (-.56, .56)]
    for x, l in ((-W_ * .15, 5.5), (W_ * .12, 7.5), (.3, 4.2)): k.cyl((x, yb + q * 1.3, 0), (x * 1.05, yb + q * 1.3 + l, 0), .05, "tread", 6)
    k.lathe([(0, .6), (1.3, .6), (1.7, .1), (1.7, -.5)], (0, yb + q * .30, hw * .95), "hullm", 30, axis=(0, 0, 1)); k.cyl((0, yb + q * .30, hw * .95), (0, yb + q * .36, hw * .95 + 5.2), [.42, .30], "tread", 20); k.lathe([(.30, -.5), (.52, -.45), (.52, .45), (.34, .5)], (0, yb + q * .36, hw * .95 + 5.2), "hulln", 20, axis=(0, 0, 1))
    for x in (-W_ * .72, W_ * .72): k.lathe([(0, .0), (.44, .0)], (x, yb + q * .62, hw * .95 + .42), "search", 20, axis=(0, 0, 1)); k.lathe([(.46, .25), (.56, .25), (.56, -.4), (.3, -.5)], (x, yb + q * .62, hw * .95 + .40), "hulln", 20, axis=(0, 0, 1))
    for a in (-2.35, -1.95, -1.57, -1.19, -.79): c = P(ri * .90, a, 0); k.cyl(c + [0, 0, -hw * .7], c + [0, 0, hw * .7], ri * .045, "tread", 20); k.cyl(c, A([c[0] * .8, yb + 1.4, 0]), .28, "hulln", 10)
    for g in (-1, 1): k.tube([(g * W_ * .9, yb + q * .5, 0), (g * ri * .80, R - ri * .22, 0), (g * ri * .955, R + ri * .02, 0)], .30, "hullm", 10); [k.cyl((g * W_ * .9, yb + q * .30, z), (g * ri * .86, R - ri * .34, z), .11, "rustm", 8) for z in (-1, 1)]
    o.add(k.merge()); s.add(o.merge(), pos, R=rot("y", yaw) @ rot("x", lean))
