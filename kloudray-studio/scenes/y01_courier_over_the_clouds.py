"""ANIME TEST. The courier carries letters between towns that float. Today's wind is a good one."""
from kloudray2 import *

LOOK = {"style": "anime-basic", "preset": "film", "levers": {"bright": 0.76, "contrast": 1.12}}


def build(s):
    s.smooth = True; rg = np.random.default_rng(3); M = s.mat; A = np.array; heroine.cast(s)
    M("cloud", (.93, .94, .97), rough=1); M("cloudb", (.80, .86, .95), rough=1); M("wood", (.50, .30, .17), (.42, .24, .13), rough=.7, scale=2); M("rail", (.80, .30, .18), rough=.5); M("rope", (.80, .66, .42), rough=.8); M("white", (.92, .90, .85), rough=.6); M("roofr", (.80, .30, .20), rough=.6); M("roofb", (.16, .36, .52), rough=.6); M("wall", (.94, .88, .76), rough=.7); M("grass", (.36, .58, .20), (.46, .66, .24), rough=.9, scale=.5); M("rock", (.52, .44, .42), (.40, .34, .36), rough=.9, scale=.6); M("glass", (.20, .36, .50), rough=.2); M("dark", (.12, .10, .14), rough=.7); M("leaf", (.26, .50, .20), rough=.8); M("paper", (.97, .95, .88), rough=.7); M("seal", (.80, .14, .16), rough=.5); M("sailA", (.96, .76, .30), rough=.7, trans=.3); M("sailB", (.90, .36, .26), rough=.7, trans=.3); M("brass", (.84, .60, .22), rough=.35)
    # heroine at the rail, letter in hand, wind from the left
    b, hp, R = heroine.body(s, dict(pelvis=(0, .98, 0), chest=(.015, 1.27, .01), lh=(.16, 1.17, .36), rh=(-.27, 1.60, .10), lf=(.10, 0, 0), rf=(-.10, 0, .02), re=(-1, .1, .1), le=(.8, -.7, .2), palm=(0, .4, 1)), scarf_wind=(1.0, .28)); yaw = 20; W = A([-.40, 0, 0]); s.add(b, W, yaw=yaw); s.add(heroine.head(s, look=(.25, .15), smile=1.2, mouth=.5, wind=(.55, .30)), W + rot("y", yaw) @ hp, R=rot("y", yaw - 12) @ rot("z", -5) @ rot("x", -3), scale=1.06)
    p = W + rot("y", yaw) @ A([.13, 1.235, .44]); Q = rot("y", yaw + 12) @ rot("x", -28) @ rot("z", 12); s.box(p, (.085, .056, .003), "paper", Q); s.mesh([p + Q @ A(v) for v in ((-.084, .055, .0045), (.084, .055, .0045), (0, -.008, .006))], [[0, 1, 2]], "white"); ball(s, p + Q @ A([0, -.004, .007]), (.013, .013, .005), "seal", 12)
    o = s.sub(); o.box((0, 0, 0), (.15, .11, .055), "rail", bev=.02); o.hull(A([(x, y, z) for x in (-.155, .155) for y, z in ((.115, -.05), (.115, .062), (.0, .068), (.01, .058))]), "seal"); o.box((0, .02, .07), (.018, .026, .006), "brass", bev=.004); s.add(o.merge(), W + rot("y", yaw) @ A([-.19, .90, .02]), R=rot("y", yaw - 62) @ rot("z", 6)); s.tube([W + rot("y", yaw) @ A(v) for v in ((-.19, 1.0, .10), (-.05, 1.18, .125), (.09, 1.36, .07), (.10, 1.385, -.02), (-.06, 1.20, -.14), (-.20, 1.0, -.05))], .010, "rail", 7)
    # the landing stage: deck, painted rail, pennants
    for i in range(12): s.box((-3.6 + i * .62, -.05, -.3), (.30, .05, 2.2), "wood", bev=.01)
    for x in (-2.6, -1.5, .62, 1.9, 3.2): s.cyl((x, 0, .62 if 0 else -.42), (x, 1.02, -.42), .030, "rail", 10); ball(s, (x, 1.06, -.42), .05, "brass", 14)
    for y in (.50, .98): s.tube([(x, y - .045 * (i % 2), -.42) for i, x in enumerate(np.linspace(-4, 4.4, 15))], .014, "rope", 7)
    s.cyl((2.35, 0, -.9), (2.35, 3.9, -.9), .045, "white", 10); [s.mesh([(2.35, 3.75 - .42 * j, -.9), (2.35, 3.45 - .42 * j, -.9), (3.35 - .12 * j, 3.66 - .42 * j + .05, -.82)], [[0, 1, 2]], ("seal", "sailA", "roofb")[j]) for j in range(3)]
    # floating towns
    def isle(c, r, k, sd):
        q = np.random.default_rng(sd); o = s.sub(); H = lambda X, Z: (.16 * r * np.exp(-((X / r) ** 2 + (Z / r) ** 2) * 1.2) * (1 + .5 * np.sin(X * 2.3 / r + sd))).astype(np.float32); a = np.linspace(0, 6.2832, 30)[:-1]; ring = lambda f, y: [(f * r * (1 + .10 * np.sin(5 * t + sd)) * np.cos(t), y * r, f * r * (1 + .10 * np.sin(5 * t + sd)) * np.sin(t)) for t in a]
        L = [ring(.15, .20), ring(.55, .15), ring(1.0, .0), ring(1.02, -.06), ring(.80, -.28), ring(.55, -.50), ring(.30, -.78), ring(.06, -1.05)]; m = len(a)
        for i, (u, v) in enumerate(zip(L, L[1:])): u, v = [(x + q.normal(0, .035 * r * (i > 2)), y + q.normal(0, .03 * r * (i > 2)), z_) for x, y, z_ in u] if i > 2 else u, v; o.mesh(A(list(u) + list(v)), [f for j in range(m) for f in ([j, m + j, (j + 1) % m], [(j + 1) % m, m + j, m + (j + 1) % m])], "grass" if i < 2 else "rock")
        o.mesh(A(L[0] + [(0, .205 * r, 0)]), [[j, (j + 1) % m, m] for j in range(m)], "grass")
        for j in range(k): t, d = q.uniform(0, 6.3), r * .72 * q.random() ** .5; x, z = d * np.cos(t), d * np.sin(t); y = .20 * r * (1 - (d / r) ** 1.6); g = r * .085; h = house(s, 1.0, .9, q.uniform(1.6, 3.0), "wall", ("roofr", "roofb")[j % 3 == 0], "white", "glass", "dark", rise=1.1, along="xz"[j % 2], floors=2, cols=2, rows=0, seed=j); o.add(h, (x, y - .01 * r, z), yaw=q.uniform(-40, 40), scale=g)
        for j in range(k * 2): t, d = q.uniform(0, 6.3), r * .9 * q.random() ** .5; ball(o, (d * np.cos(t), .20 * r * (1 - (d / r) ** 1.6) + .05 * r, d * np.sin(t)), r * q.uniform(.05, .09), "leaf", 12)
        o.add(tower(s, 1.0, 5.2, "wall", "roofr", "white", "glass", rise=3.0, floors=2), (0, .18 * r, 0), scale=r * .085); s.add(o.merge(), c)
    isle((15, -1.5, -46), 7.5, 15, 1); isle((-21, 5.0, -70), 7, 12, 2); isle((34, 9.5, -88), 6.5, 9, 3); isle((2.5, 11.5, -105), 6, 8, 4)
    def ferry(c, k, yw):   # lens-shaped sail over a small boat
        o = s.sub(); n, m = 26, 12; T, U = np.meshgrid(np.linspace(0, 1, n), np.linspace(-1, 1, m), indexing="ij"); w = 1.7 * np.sin(np.pi * T) ** .7; V = np.stack([(T - .5) * 6.4, 1.0 * (1 - U ** 2) * np.sin(np.pi * T) + 2.3, U * w], -1); i = np.arange(n * m).reshape(n, m); q = lambda *g: np.stack(g, -1).reshape(-1, 3); F = np.concatenate([q(i[:-1, :-1], i[1:, :-1], i[:-1, 1:]), q(i[1:, :-1], i[1:, 1:], i[:-1, 1:])]); c_ = (V.reshape(-1, 3)[F].mean(1)[:, 0] + 3.2) // .8 % 2; [o.mesh(V.reshape(-1, 3), F[c_ == j], ("sailA", "sailB")[j]) for j in (0, 1)]; lump(o, [((-1.2, 0, 0), (1.2, 0, 0), .42, .42, .2), ((1.2, .05, 0), (1.9, .25, 0), .36, .10, .2)], "wood", .07); o.box((-.1, .5, 0), (.6, .26, .3), "wall", bev=.05); [o.cyl((x, .2, z), (x * 1.5, 2.45, z * 2.6), .025, "dark", 5) for x in (-1.3, 1.3) for z in (-.3, .3)]; s.add(o.merge(), c, yaw=yw, scale=k)
    ferry((4.6, 4.3, -19), 1.0, 24); ferry((-9.5, 8.2, -42), 1.1, -20); ferry((13, 9.8, -52), 1.0, 10)
    for c, w, h, m, sd in (((14, -11, -95), 30, 38, "cloud", 1), ((-36, -12, -110), 34, 52, "cloud", 2), ((58, -14, -130), 36, 46, "cloud", 3), ((-8, -14, -80), 26, 11, "cloudb", 4), ((30, -13, -62), 24, 9, "cloudb", 5), ((-32, -12, -58), 22, 8, "cloud", 6), ((2, -16, -52), 30, 7, "cloud", 7)): cumulus(s, c, w, h, m, sd, 190)
    for i in range(7): t = A([-7 + 1.0 * i + rg.normal(0, .3), 4.6 + .5 * np.sin(i), -14 - i]); [s.mesh([t, t + [e * .42, .16, .05], t + [e * .16, .0, .10]], [[0, 1, 2]], "white") for e in (-1, 1)]
    E, D = sky((.62, .80, .98), (.055, .22, .66), (.5, .5, .5), glow=(.3, .25, .15), glow_amt=.3, fall=2.6)
    return dict(cam=(.22, 1.42, 1.72), tgt=(.06, 1.47, -1), fov=42, env=E, sun=(-.52, .62, .58), sunc=(2.9, 2.65, 2.2), sunr=.02)
