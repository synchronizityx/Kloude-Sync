"""PIXEL HYBRID TEST. A repair shop for broken weather: bottled clouds, spools of rainbow, a lightning stand, a storm in for service."""
from kloudray2 import *

LOOK = {"style": "pixel", "preset": "hybrid", "levers": {"bright": 1.5}}


def build(s):
    rg = np.random.default_rng(6); M = s.mat
    M("wood", (.30, .13, .06), (.40, .18, .08), rough=.6, scale=2); M("wood2", (.22, .09, .05), (.30, .13, .06), rough=.6, scale=2); M("bench", (.50, .24, .09), rough=.5); M("wall", (.09, .15, .24), rough=.9); M("wallb", (.12, .20, .30), rough=.9); M("trim", (.45, .20, .07), rough=.5)
    M("dirt", (.10, .06, .10), rough=1); M("steel", (.36, .40, .46), rough=.35); M("brass", (.78, .42, .08), rough=.3); M("dark", (.03, .03, .05), rough=.6); M("cream", (.80, .70, .50), rough=.8); M("red", (.62, .06, .04), rough=.5); M("teal", (.03, .36, .36), rough=.5)
    M("cW", (.82, .85, .92), rough=1); M("cG", (.20, .22, .34), rough=1); M("cP", (.85, .42, .52), rough=1); M("cY", (.92, .70, .30), rough=1); M("ice", (.45, .75, .90), rough=.2)
    M("bolt", (0, 0, 0), e=(10, 8.5, 1.6)); M("boltb", (0, 0, 0), e=(2.2, 5.5, 12)); M("sunny", (0, 0, 0), e=(15, 7.0, 1.3)); M("neon", (0, 0, 0), e=(7, 1.0, 4.5)); M("fire", (0, 0, 0), e=(12, 3.2, .4)); M("rain", (0, 0, 0), e=(.8, 1.9, 3.2)); M("moon", (0, 0, 0), e=(1.5, 1.8, 2.6)); M("dial", (.46, .40, .28), e=(0, 0, 0), rough=.6); M("star", (0, 0, 0), e=(3, 3, 3.6)); M("night", (.02, .03, .10), rough=.9); M("bulb", (0, 0, 0), e=(16, 9.5, 4))
    R6 = ["r0", "r1", "r2", "r3", "r4", "r5"]
    for n, c in zip(R6, ((.85, .05, .06), (.95, .36, .03), (.95, .75, .06), (.10, .60, .16), (.05, .30, .80), (.40, .10, .62))): M(n, c, rough=.6)
    A = np.array
    def cloud(o, c, r, m, seed=0, n=9, sq=.62):
        q = np.random.default_rng(seed); ball(o, c, (r * .75, r * .6, r * .65), m, 18)
        for i in range(n):
            a = i * 2.4 + seed; d = r * (.35 + .38 * q.random()); ball(o, A(c) + [np.cos(a) * d * 1.15, r * (q.random() * .5 - .12) * sq * 1.6, np.sin(a) * d * .8], r * (.30 + .26 * q.random()), m, 14)
    def zig(o, a, b, m, seed=0, r=.05, k=5):
        q = np.random.default_rng(seed); a, b = A(a, float), A(b, float); t = np.linspace(0, 1, k + 1)[:, None]; p = a * (1 - t) + b * t; L = np.linalg.norm(b - a)
        for i in range(1, k): p[i] += (A([1, 0, -1.]) * (-1) ** i * .16 + q.normal(0, .02, 3)) * L
        for i in range(k): o.tube([p[i], p[i + 1]], [r * (1 - i / k * .6), r * (1 - (i + 1) / k * .6)], m, 6)
    # floating slab, plank floor, two walls
    s.box((0, -.42, 0), (4.35, .34, 4.35), "dirt"); s.box((0, -.10, 0), (4.3, .06, 4.3), "trim")
    for i in range(14):
        x = -4 + (i + .5) * 8 / 14
        for z0, z1 in ((-4, rg.uniform(-1.6, 1.6)), (None, 4)):
            z0 = zl if z0 is None else z0; zl = z1; s.box((x, 0, (z0 + z1) / 2), (.275, .05, (z1 - z0) / 2 - .015), "wood" if rg.random() < .55 else "wood2")
    for e, (c, h) in enumerate((((-4.12, 2.4, 0), (.12, 2.45, 4.24)), ((0, 2.4, -4.12), (4.24, 2.45, .12)))):
        s.box(c, h, "wall"); 
    for i in range(16):   # board-and-batten walls, wainscot, top rail
        u = -3.75 + i * .5; s.box((-3.98, 3.1, u), (.02, 1.7, .05), "wallb"); s.box((u, 3.1, -3.98), (.05, 1.7, .02), "wallb"); s.box((-3.97, .75, u), (.035, .68, .22), "wood2"); s.box((u, .75, -3.97), (.22, .68, .035), "wood2")
    for y in (1.45, 4.85): s.box((-3.95, y, 0), (.07, .06, 4.2), "trim"); s.box((0, y, -3.95), (4.2, .06, .07), "trim")
    # shelves of bottled weather on the back walls
    def jar(c, r, h, kind, seed):
        x, y, z = c; s.lathe([(0, 0), (r, 0), (r, .06), (0, .07)], c, "brass", 20); s.lathe([(r * .82, h), (r * .82, h + .10), (0, h + .12)], c, "brass" if seed % 3 else "red", 20)
        for a in (20, 70, 200): s.cyl((x + r * .97 * np.cos(np.radians(a)), y + .05, z + r * .97 * np.sin(np.radians(a))), (x + r * .97 * np.cos(np.radians(a)), y + h, z + r * .97 * np.sin(np.radians(a))), .012, "ice", 5)
        m = (x, y + h * .55, z)
        if kind in ("cW", "cG", "cP", "cY"): cloud(s, m, r * .72, kind, seed, 7)
        if kind == "cG": zig(s, (x + .05, y + h * .5, z + r * .5), (x + .05, y + .07, z + r * .5), "bolt", seed, .028, 3)
        if kind == "sun": ball(s, m, r * .52, "sunny", 16)
        if kind == "snow":
            for q in range(12): ball(s, (x + rg.uniform(-.6, .6) * r, y + .1 + rg.random() * h * .8, z + rg.uniform(-.6, .6) * r), .032, "star", 6)
            cloud(s, (x, y + .09, z), r * .8, "cW", seed, 5, .2)
        if kind == "twist": s.tube([(x + r * .7 * t * np.cos(t * 22), y + .06 + t * h * .85, z + r * .7 * t * np.sin(t * 22)) for t in np.linspace(.05, 1, 40)], .035, "ice", 6)
    K = ["cW", "cG", "snow", "cP", "twist", "sun", "cY", "cG", "cW", "snow", "cP", "twist", "cG", "cW"]; j = 0
    for y in (2.15, 3.35):
        s.box((1.75, y - .05, -3.66), (2.1, .05, .34), "bench"); s.box((-3.66, y - .05, 1.9), (.34, .05, 1.9), "bench")
        for i in range(6): jar((-.0 + i * .70, y, -3.62), .27, .78 if i % 2 else .66, K[j % 14], j); j += 1
        for i in range(5): jar((-3.62, y, .35 + i * .76), .28, .80 if i % 2 else .64, K[(j + 4) % 14], j); j += 1
    # round window with a moon, neon cloud sign, big barometer
    s.lathe([(.0, .0), (.95, .0), (.95, .02)], (-2.3, 3.2, -3.98), "night", 40, axis=(0, 0, 1)); s.lathe([(.90, 0), (.92, .16), (1.08, .16), (1.10, 0)], (-2.3, 3.2, -3.98), "trim", 40, axis=(0, 0, 1)); ball(s, (-2.05, 3.45, -3.94), (.30, .30, .02), "moon", 20)
    for i in range(9): ball(s, (-2.3 + rg.uniform(-.7, .7), 3.2 + rg.uniform(-.6, .3), -3.94), .022, "star", 6)
    s.box((-2.3, 3.2, -3.88), (.03, .92, .03), "trim"); s.box((-2.3, 3.2, -3.88), (.92, .03, .03), "trim")
    s.lathe([(0, 0), (.80, 0), (.86, .10), (.74, .16), (.72, .08), (0, .08)], (-3.97, 3.2, -2.3), "brass", 40, axis=(1, 0, 0)); s.lathe([(0, .10), (.72, .10)], (-3.97, 3.2, -2.3), "dial", 40, axis=(1, 0, 0))
    for i in range(25):
        a = np.radians(210 - i * 10); s.box((-3.83, 3.2 + .57 * np.sin(a), -2.3 - .57 * np.cos(a)), (.02, .10 if i % 4 else .13, .055), ("r4", "teal", "r2", "r1", "r0")[i // 5], rot("x", np.degrees(a) - 90))
    s.tube([(-3.78, 3.1, -2.37), (-3.78, 3.62, -1.98)], [.075, .03], "dark", 8); ball(s, (-3.78, 3.2, -2.3), .10, "brass", 12)
    # workbench: a thunderhead in a clamp, being serviced
    B = s.sub(); B.box((0, 1.02, 0), (1.75, .07, .78), "bench", bev=.02)
    for x in (-1.55, 1.55):
        for z in (-.6, .6): B.box((x, .5, z), (.09, .48, .09), "wood2")
    B.box((0, .35, 0), (1.55, .04, .6), "wood2")
    for x in (-.78, .78): B.box((x, 1.18, 0), (.12, .11, .3), "steel", bev=.02); B.cyl((x, 1.2, 0), (x, 1.75, 0), .05, "steel", 8); B.box((x * .84, 1.86, 0), (.05, .17, .26), "red", bev=.02); B.cyl((x * .9, 1.86, 0), (x * 1.55, 1.86, 0), .045, "brass", 8); B.box((x * 1.55, 1.86, 0), (.03, .16, .03), "dark")
    cloud(B, (0, 1.98, 0), .66, "cG", 5, 14); cloud(B, (.12, 2.28, -.1), .34, "cW", 2, 8)
    zig(B, (-.18, 1.7, .35), (-.42, 1.12, .55), "bolt", 1, .045, 4); zig(B, (.28, 1.72, .32), (.42, 1.12, .5), "bolt", 4, .04, 4)
    B.lathe([(0, 0), (.16, 0), (.20, .22), (.17, .22), (.14, .03)], (1.4, 1.09, .4), "teal", 16)
    for i in range(4): B.cyl((1.4, 1.15, .4), (1.4 + .12 * np.cos(i * 1.7), 1.6, .4 + .12 * np.sin(i * 1.7)), .02, ("red", "steel", "brass", "cream")[i], 6)
    for i, x in enumerate((-1.45, -1.2)): B.box((x, 1.13, .35 - i * .3), (.10, .03, .22), ("cream", "r4")[i], rot("y", 20 + 30 * i))
    B.box((-.2, .52, .1), (.4, .13, .3), "red", bev=.03); B.cyl((-.4, .72, .1), (0, .72, .1), .03, "steel", 6); s.add(B, (.35, .05, -.5), yaw=0)
    # hanging lamp and crank arm above the bench
    s.cyl((.35, 4.55, -.5), (.35, 3.55, -.5), .025, "dark", 6); s.lathe([(.05, .32), (.16, .28), (.52, 0), (.48, 0), (.12, .24)], (.35, 3.25, -.5), "teal", 24); ball(s, (.35, 3.26, -.5), .15, "bulb", 14); s.box((-1.85, 4.58, -.5), (2.25, .045, .045), "trim"); 
    # rainbow spools
    for i, m in enumerate(R6):
        z = 1.0 + i * .46; s.lathe([(0, -.20), (.21, -.20), (.21, -.15), (.13, -.13), (.13, .13), (.21, .15), (.21, .20), (0, .20)], (-3.35, .30, z), "bench", 18, axis=(0, 0, 1)); s.lathe([(.18, -.125), (.19, 0), (.18, .125)], (-3.35, .30, z), m, 18, axis=(0, 0, 1))
    a = np.linspace(0, np.pi, 26)
    for i, m in enumerate(R6): s.tube(np.stack([-2.55 + (.95 - i * .085) * np.cos(a), .06 + (1.05 - i * .085) * np.sin(a), a * 0 + 3.2 - .25 * np.cos(a)], 1), .045, m, 8)
    # lightning stand, umbrella-stand style
    s.lathe([(0, 0), (.34, 0), (.30, .75), (.36, .80), (.28, .78), (.26, .05)], (2.9, .05, -3.0), "brass", 24)
    for i in range(5): zig(s, (2.9 + .14 * np.cos(i * 1.3), .5, -3.0 + .14 * np.sin(i * 1.3)), (2.9 + .42 * np.cos(i * 1.3), 1.65 + .12 * (i % 2), -3.0 + .42 * np.sin(i * 1.3)), "bolt" if i % 2 else "boltb", i, .045, 4)
    # a leak: small raincloud over a bucket and puddle
    cloud(s, (2.75, 2.45, 1.9), .55, "cW", 8, 11); s.lathe([(0, 0), (.30, 0), (.40, .52), (.44, .54), (.36, .5), (.27, .04)], (2.75, .05, 1.9), "steel", 24); s.lathe([(0, .44), (.35, .44)], (2.75, .05, 1.9), "ice", 24)
    for i in range(24): x, z, y = 2.75 + rg.uniform(-.36, .36), 1.9 + rg.uniform(-.3, .3), rg.uniform(.7, 2.1); s.cyl((x, y, z), (x, y + .17, z), .014, "rain", 5)
    # sun stove with pipe, a small star warming on top
    s.box((3.25, .62, -.9), (.55, .55, .5), "dark", bev=.06); s.lathe([(0, 0), (.30, 0), (.30, .05)], (2.69, .62, -.9), "fire", 20, axis=(-1, 0, 0)); s.box((3.25, 1.2, -.9), (.60, .04, .55), "brass"); s.cyl((3.45, 1.2, -1.1), (3.45, 4.7, -1.1), .13, "dark", 14)
    # stool, rug, crates, rolled fog, broom
    s.lathe([(1.35, .055), (1.35, .075), (1.12, .08)], (.3, 0, 2.1), "red", 40); s.lathe([(1.12, .08), (.62, .082)], (.3, 0, 2.1), "cream", 40); s.lathe([(.62, .083), (0, .084)], (.3, 0, 2.1), "teal", 40)
    s.lathe([(0, .66), (.33, .66), (.33, .74), (0, .76)], (.2, .05, 1.3), "red", 20)
    for a in (45, 135, 225, 315): s.cyl((.2 + .24 * np.cos(np.radians(a)), .7, 1.3 + .24 * np.sin(np.radians(a))), (.2 + .34 * np.cos(np.radians(a)), .05, 1.3 + .34 * np.sin(np.radians(a))), .035, "bench", 6)
    for c, h, w in (((-3.3, .42, -3.2), .38, 12), ((-2.4, .33, -3.35), .29, -8), ((-3.25, 1.06, -3.2), .26, 30)):
        s.box(c, (h, h, h), "bench", rot("y", w)); 
        for e in (-1, 1): s.box((c[0], c[1] + e * h * .85, c[2]), (h * 1.03, h * .13, h * 1.03), "wood2", rot("y", w))
    cloud(s, (-3.25, 1.45, -3.2), .26, "cP", 3, 7)
    s.lathe([(0, -.55), (.17, -.55), (.19, 0), (.17, .55), (0, .55)], (1.75, .24, 3.35), "cW", 18, axis=(1, 0, .15)); 
    for e in (-.3, .3): s.lathe([(.185, -.03), (.2, 0), (.185, .03)], (1.75 + e, .24, 3.35 + e * .15), "red", 18, axis=(1, 0, .15))
    # neon sign: little cloud with a bolt, on the top of the wall
    P = [(-3.84, 3.98, -.9)]   # one closed neon line: flat bottom, three puffs on top
    for cz, cy, r, a0, a1 in ((-.62, 4.12, .24, 215, 60), (-.15, 4.28, .34, 165, 25), (.32, 4.14, .25, 120, -35)):
        for a in np.radians(np.linspace(a0, a1, 14)): P.append((-3.84, cy + r * np.sin(a), cz + r * np.cos(a)))
    P.append((-3.84, 3.98, .5)); P.append((-3.84, 3.98, -.6)); s.tube(P[1:], .04, "neon", 6)
    E = np.zeros((64, 128, 3), np.float32) + np.array([.035, .030, .085], np.float32)
    return dict(cam=(14, 12.2, 14), tgt=(0, 2.0, 0), fov=20, ortho=11.0, env=E, envcam=.55, sun=(.35, .8, .62), sunc=(.42, .50, .85), sunr=.05)
