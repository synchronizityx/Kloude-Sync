"""THE DROWNED LIBRARY. Every book that sank here bled its ink, and after enough years the ink learned to move."""
from fant import *
LOOK = {"style": "pixel-pro", "preset": "showcase", "levers": {"bright": .88, "contrast": 1.38, "color": 1.3, "steps": 28, "haze": 0, "glow": .45, "tilt": .35}}


def build(s):
    from kit2 import softbox
    s.smooth = True; rg = np.random.default_rng(17); old_world(s); M = s.mat
    M("marb", (.44, .40, .34), rough=.5, tex="concrete", tscale=2.2); M("marbd", (.16, .135, .12), rough=.6, tex="concrete", tscale=2.4); M("shelf", (.19, .095, .045), rough=.6, tex="bark", tscale=.5); M("shelfd", (.055, .030, .018), rough=.8); M("pagee", (.84, .76, .58), rough=.8, trans=.3); M("water", (.010, .030, .034), rough=.035, f0=.05); M("inkb", (.012, .012, .026), rough=.10, f0=.09, coat=.9); M("inkg", (.72, .47, .13), rough=.22, metal=1); M("inkf", (.15, .020, .030), rough=.35, coat=.5, trans=.2); M("eyef", (0, 0, 0), e=(46, 13, 2)); M("magic", (0, 0, 0), e=(3.0, 15, 17)); M("magicd", (0, 0, 0), e=(1.0, 5, 6)); M("candle", (0, 0, 0), e=(46, 21, 5)); M("glassb", (0, 0, 0), e=(1.1, 2.1, 3.4)); M("lead", (.03, .03, .035), rough=.5); M("rug", (.34, .045, .055), rough=.9, tex="cloth", tscale=.3)
    for i, c in enumerate(((.42, .07, .05), (.07, .15, .31), (.09, .24, .13), (.50, .33, .09), (.25, .08, .26), (.56, .49, .36), (.10, .085, .08), (.06, .28, .30))): M(f"bk{i}", c, rough=.55)
    def shelf(x, z, w, h, face_):   # wall of books; face_: +1 looks to +x, -1 to -x, 0 looks to +z
        R = rot("y", {1: 90, -1: -90, 0: 0}[face_]); at = lambda a, b, c: A([x, 0, z]) + R @ A([a, b, c]); s.box(at(0, h / 2, -.42), (w, h / 2, .06), "shelfd", R=R); [s.box(at(e * w, h / 2, -.05), (.11, h / 2, .42), "shelf", R=R, bev=.02) for e in (-1, 1)]; n = int(h / .92)
        for j in range(n + 1): s.box(at(0, .06 + j * h / n, -.05), (w, .05, .42), "shelf", R=R, bev=.015)
        for j in range(n):
            X = -w + .16
            while X < w - .2:
                if rg.random() < .07: X += rg.uniform(.2, .6); continue
                t, hh = rg.uniform(.035, .085), rg.uniform(.48, .74); tl = rg.normal(0, 2) if rg.random() < .9 else 14; m = f"bk{rg.integers(8)}"; c = at(X + t, .12 + j * h / n + hh / 2, rg.uniform(-.06, .06)); s.box(c, (t * .92, hh / 2, .24), m, R=R @ rot("z", tl)); rg.random() < .5 and [s.box(c + R @ A([0, hh * g, .242]), (t * .93, .016, .006), "gold", R=R @ rot("z", tl)) for g in (-.3, .3)]; X += 2 * t + .006
        s.hull(A([at(a, h + b, c) for a, b, c in ((-w - .25, .05, .5), (w + .25, .05, .5), (-w - .25, .05, -.5), (w + .25, .05, -.5), (-w - .1, .32, .4), (w + .1, .32, .4), (-w - .1, .32, -.4), (w + .1, .32, -.4))]), "shelf")
    H = 11.
    for z in (-3.5, -10.5, -17.5, -24.5):
        for e in (-1, 1):
            shelf(e * 8.6, z, 2.75, H, -e); c = A([e * 8.0, 0, z - 3.5]); s.lathe([(.85, -1), (.85, .5), (.66, .7), (.60, 1.0), (.55, H - 1.2), (.66, H - .9), (.60, H - .7), (.95, H), (.95, H + .4)], c, "marb", 26); [s.tube([c + A([.585 * np.cos(q), 1.1, .585 * np.sin(q)]), c + A([.54 * np.cos(q), H - 1.3, .54 * np.sin(q)])], .045, "marb", 6) for q in np.arange(0, 6.28, .524)]; s.lathe([(.62, 0), (.68, .08), (.62, .16)], c + [0, 1.0, 0], "gold", 26); s.lathe([(.60, 0), (.68, .08), (.60, .16)], c + [0, H - 1.1, 0], "gold", 26)
        for zz in (z - 3.5,): a = np.linspace(0, np.pi, 31); [s.tube([(8.0 * np.cos(q) * k_, H + .35 + 7.2 * np.sin(q) * k_, zz + d) for q in a], r, m, 10) for d, r, m, k_ in ((-.35, .28, "marb", 1), (.35, .28, "marb", 1), (0, .42, "marbd", 1.03), (.0, .09, "gold", .955))]
    a = np.linspace(0, np.pi, 41); [s.hull(A([(8.7 * np.cos(q), H + .4 + 7.9 * np.sin(q), z) for q in (a[i], a[i + 1]) for z in (-30, -9.5)] + [(9.2 * np.cos(q), H + .4 + 8.4 * np.sin(q), z) for q in (a[i], a[i + 1]) for z in (-30, -9.5)]), "marbd" if i % 4 else "marb") for i in range(40) if i not in (17, 18, 19, 20, 21, 22)]
    # round window at the end, split by lead into a great open eye
    zc = -31.; C = A([0, 11.2, zc]); R0 = 5.6; s.lathe([(0, .0), (R0, .0)], C, "glassb", 48, axis=(0, 0, 1)); s.lathe([(R0, -.3), (R0 + .9, -.3), (R0 + .9, .35), (R0 + .2, .5), (R0, .3)], C, "marb", 64, axis=(0, 0, 1)); [s.tube([C + A([np.cos(q) * r0, np.sin(q) * r0, .12]), C + A([np.cos(q) * r1, np.sin(q) * r1, .12])], .10, "lead", 6) for q in np.arange(0, 6.28, np.pi / 8) for r0, r1 in ((2.0, R0),)]; [s.tube([C + A([np.cos(q) * r, np.sin(q) * r, .12]) for q in np.linspace(0, 6.283, 50)], .11, "lead", 6) for r in (2.0, 3.8)]
    for x0, x1 in ((-9.4, -R0 * .0 - 6.1), (6.1, 9.4)): s.box(((x0 + x1) / 2, 9, zc - .2), ((x1 - x0) / 2, 11, .3), "marbd")
    s.box((0, 2.3, zc - .2), (6.2, 3.1, .3), "marbd"); s.box((0, 19, zc - .2), (6.2, 1.9, .3), "marbd"); shelf(-3.1, zc + .9, 2.7, 4.6, 0); shelf(3.1, zc + .9, 2.7, 4.6, 0)
    s.quad((-60, 0, -40), (60, 0, -40), (60, 0, 20), (-60, 0, 20), "water") if 0 else sheetwall(s, lambda x, z: np.stack([x, .012 * np.sin(x * 2.3 + 1.3 * np.sin(z * 1.7)) + .010 * np.sin(z * 3.9 + x * 1.1) + .022 * np.sin(np.hypot(x - 1.2, z + 7.2) * 5.5) * np.exp(-np.hypot(x - 1.2, z + 7.2) / 6), z], 1), np.linspace(-12, 12, 240), np.linspace(14, -31, 420)[::-1], "water")
    # the steps and the reading desk she is standing on
    for i, (r, y) in enumerate(((3.1, .10), (2.6, .30), (2.1, .50))): s.lathe([(0, 0), (r, 0), (r - .05, -.03), (r, -.06), (r, -.6), (0, -.6)], (-2.4, y, .4), "marb", 48); s.tube([(-2.4 + (r - .10) * np.cos(q), y + .006, .4 + (r - .10) * np.sin(q)) for q in np.linspace(0, 6.283, 60)], .022, "gold", 6)
    s.lathe([(0, .006), (1.55, .006), (1.55, -.02)], (-2.4, .505, .4), "rug", 40)
    for i in range(70): q, r = rg.uniform(0, 6.28), rg.uniform(1.2, 2.9); p = A([-2.4 + r * np.cos(q), (.50 if r < 2.0 else .30 if r < 2.5 else .10), .4 + r * np.sin(q)]); (rg.random() < .7) and [s.box(p + [rg.normal(0, .02), .045 + .085 * j, 0], (.17, .04, .13), f"bk{rg.integers(8)}", R=rot("y", rg.uniform(0, 360)), bev=.01) for j in range(rg.integers(1, 5))]; (rg.random() < .30) and (s.lathe([(.035, 0), (.033, .16), (.02, .17)], p + [.2, 0, .1], "wax", 9), ball(s, p + [.2, .205, .1], (.014, .03, .014), "candle", 8))
    m = cloaked(s, (-2.35, .505, .55), 154, 1.06, "ckF", lh=(.30, 1.42, .36), rh=(-.40, 1.30, .22), wind=(.34, -.22), seed=6, hood=False, collar=None, face_=dict(hair="long", hm="hwhite", skin="sk3", res=.004)); q = staff(s, m(-.43, 1.32, .26), 2.35, glow="magic", tilt=(.05, 1, -.05))
    hd = m(.34, 1.52, .46)   # the spell: rings of letters, and pages turning into light
    n_ = nz(A([.42, .22, -1])); u = nz(np.cross((0, 1, 0), n_)); v = np.cross(n_, u); c = hd + n_ * .55
    for r, w in ((.98, .016), (.86, .009), (.52, .012)): s.tube([c + (u * np.cos(t) + v * np.sin(t)) * r for t in np.linspace(0, 6.2832, 64)], w, "magic", 6, cap=False)
    for i in range(22): t = i * 6.2832 / 22; p = c + (u * np.cos(t) + v * np.sin(t)) * .92; a1, a2 = nz(u * np.cos(t) + v * np.sin(t)), nz(-u * np.sin(t) + v * np.cos(t)); [s.tube([p + a1 * y0 * .035 + a2 * x0 * .030, p + a1 * y1 * .035 + a2 * x1 * .030], .0075, "magic", 5) for x0, y0, x1, y1 in [((-1, -1, 1, 1), (-1, 1, 1, 1), (0, -1, 0, 1), (1, -1, -1, 1), (-1, 0, 1, 0), (-1, -1, -1, 1))[k] for k in rg.choice(6, 3, replace=False)]]
    for i in range(3): t = np.linspace(0, 6.2832, 4) + i * .7; s.tube([c + (u * np.cos(k) + v * np.sin(k)) * .52 for k in t], .008, "magicd", 5, cap=False)
    # the serpent: two coils out of the water, neck high, mouth open at her light
    P = [(9.8, -1.6, -15.5), (7.2, 1.9, -15.5), (4.6, 4.1, -14.2), (1.8, 2.8, -12.6), (-.6, -.9, -11.6), (-3.2, -1.6, -9.6), (-4.3, 1.2, -8.2), (-3.3, 4.2, -8.8), (-.4, 5.1, -9.6), (2.5, 3.0, -8.8), (4.0, .5, -7.0), (5.0, .1, -5.4), (5.6, 2.4, -5.2), (5.0, 5.0, -6.2), (3.5, 6.35, -6.2), (2.45, 5.85, -5.1)]
    rr = [.35, .62, .80, .92, 1.0, 1.02, 1.02, 1.0, .98, .96, .95, .92, .84, .72, .58, .52]; f = serpent(s, P, rr, rg, "inkb", "inkf", "inkg", spikes=True)
    for i in range(44): t = .05 + .92 * i / 44; p, d = f(t); r = float(np.interp(t, np.linspace(0, 1, len(rr)), rr)); uu = nz(np.cross(d, (0, 1, .01))); vv = np.cross(uu, d); s.tube([p + (uu * np.cos(k) + vv * np.sin(k)) * r * 1.035 for k in np.linspace(-.45, np.pi + .45, 26)], .030 if i % 3 else .060, "inkg", 6)
    hp = A([2.15, 5.50, -4.75]); lk = nz(A([-2.9, 1.9, .2]) - hp); drake_head(s, hp, lk, 2.05, jaw=.62, eye="eyef", skin="inkb"); w = nz(np.cross((0, 1, 0), lk)); up = np.cross(lk, w)
    for e in (-1, 1):   # a frill of torn pages behind the jaw
        for i in range(15): th = -.9 + 2.3 * i / 14; d = nz(w * e * np.cos(th) + up * np.sin(th) - lk * .45); b = hp - lk * .55 + d * .45; l = 1.45 * (1 - .25 * abs(th - .3)); x = nz(np.cross(d, lk)); s.mesh(A([b - x * .06, b + x * .06, b + d * l * .6 + x * .21, b + d * l * .6 - x * .19, b + d * l - lk * .25 + x * .10, b + d * l * .92 - lk * .2 - x * .15]), [[0, 1, 2], [0, 2, 3], [3, 2, 4], [3, 4, 5], [2, 1, 0], [3, 2, 0], [4, 2, 3], [5, 4, 3]], "pagee"); s.tube([b, b + d * l * .97 - lk * .22], [.030, .008], "inkg", 5)
    for i in range(60): t = rg.random(); p, d = f(.05 + .9 * t); r = .9; q_ = p + A([rg.normal(0, .4), -r - rg.random() * 1.2, rg.normal(0, .4)]); q_[1] > .05 and s.tube([q_ + [0, .22 * rg.random(), 0], q_], [.006, .032], "inkb", 6)
    for (x, z) in ((7.2, -15.3), (.2, -11.9), (-4.1, -8.6), (4.3, -6.6), (5.3, -5.3)):   # where it breaks the surface
        for k in range(3): s.tube([(x + (1.15 + .35 * k) * np.cos(t), .015, z + (1.15 + .35 * k) * np.sin(t)) for t in np.linspace(0, 6.283, 44)], .030 - .007 * k, "water", 6, cap=False)
        for k in range(26): t = rg.uniform(0, 6.28); r = rg.uniform(.9, 1.5); ball(s, (x + r * np.cos(t), rg.uniform(.05, 1.0) ** 1.5, z + r * np.sin(t)), rg.uniform(.02, .07), "inkb", 8)
    # books and loose pages in the air and on the water
    def book(p, R, k=1., op=.8, m="bk0"): [s.add(_half(s, e, op, m), p, R=R, scale=k) for e in (-1, 1)]
    def _half(s, e, op, m): o = s.sub(); R = rot("z", e * np.degrees(op) * .5); o.box(R @ A([e * .17, 0, 0]), (.17, .010, .24), m, R=R); o.box(R @ A([e * .165, .030, 0]), (.155, .022, .225), "pagee", R=R); return o
    for i in range(44): p = A([rg.uniform(-7, 7), rg.uniform(3.2, 12), rg.uniform(-24, -2)]); (np.hypot(p[0] - 2, p[1] - 5) > 2.6 or p[2] < -13) and book(p, rot("y", rg.uniform(0, 360)) @ rot("x", rg.uniform(-40, 40)) @ rot("z", rg.uniform(-40, 40)), rg.uniform(.9, 1.6), rg.uniform(.3, 1.3), f"bk{rg.integers(8)}")
    for i in range(110): p = A([rg.uniform(-7, 7), rg.uniform(.6, 10), rg.uniform(-20, 2.5)]); R = rot("y", rg.uniform(0, 360)) @ rot("x", rg.uniform(-80, 80)); b_ = rg.uniform(.02, .07); V = A([p + R @ A([x, b_ * np.sin(4 * y + i), y * .8]) for y in (-.16, -.05, .05, .16) for x in (-.095, .095)]); s.mesh(V, [q for j in range(3) for q in ([2 * j, 2 * j + 1, 2 * j + 2], [2 * j + 1, 2 * j + 3, 2 * j + 2], [2 * j + 2, 2 * j + 1, 2 * j], [2 * j + 2, 2 * j + 3, 2 * j + 1])], "pagee")
    for i in range(46): x, z = rg.uniform(-6.5, 6.5), rg.uniform(-18, 4.5); np.hypot(x + 2.4, z - .4) > 3.3 and (s.box((x, .02, z), (.17, .035, .24), f"bk{rg.integers(8)}", R=rot("y", rg.uniform(0, 360)), bev=.01) if rg.random() < .6 else s.box((x, .022, z), (.10, .003, .14), "pagee", R=rot("y", rg.uniform(0, 360))))
    for i in range(34): p = A([rg.uniform(-7.2, 7.2), rg.uniform(3.5, 10.5), rg.uniform(-26, -5)]); s.lathe([(.05, -.14), (.055, 0), (.035, .01)], p, "wax", 9); ball(s, p + [0, .06, 0], (.030, .060, .030), "candle", 9); s.lathe([(0, -.15), (.11, -.145), (.12, -.12)], p, "gold", 12)
    for i in range(90): p = c + rg.normal(0, .55, 3) + n_ * rg.random() * 2.0; ball(s, p, rg.uniform(.006, .017), "magic", 6)
    E = np.zeros((64, 128, 3), np.float32) + f32([.012, .018, .034]); D = None; sun = nz((.10, .78, -.60))
    softbox(s, (-5.6, 3.6, 5.8), (-2.3, 1.5, .5), 1.5, 1.0, (4.6, 4.2, 4.4)); softbox(s, (6.8, 9.5, .5), (2.5, 5.2, -6), 1.9, 1.3, (8.5, 9.0, 10.5))
    return dict(cam=(-.45, 2.35, 7.4), tgt=(.15, 4.25, -6), fov=54, env=E, sun=tuple(sun), sunc=(9, 11.5, 15), sunr=.012, fog=.0055, fogc=(.95, .97, 1), fogg=.35, fogbox=(-9, 0, -31, 9, 19, 7), depth=7, focus_on=8.2, clamp=6)
