"""PIXEL PRO TEST. In the street where it never stops raining, the roofs are umbrellas and every shop mends them."""
from kloudray2 import *

LOOK = {"style": "pixel-pro", "preset": "night", "levers": {"bright": 1.25, "motes": 0.1}}


def build(s):
    s.smooth = True; rg = np.random.default_rng(7); M = s.mat; A = np.array
    M("cob", (.17, .18, .24), rough=.16, f0=.06, tex="flagstone", tscale=2.2); M("wA", (.34, .24, .20), rough=.8, tex="plaster", tscale=3); M("wB", (.16, .26, .30), rough=.8, tex="wood", tscale=1.3); M("wC", (.40, .17, .12), rough=.8, tex="brick", tscale=1.5); M("wD", (.38, .33, .24), rough=.8, tex="plaster", tscale=3); M("roof", (.13, .15, .21), rough=.45, tex="tiles", tscale=1.1); M("roofb", (.25, .10, .10), rough=.45, tex="tiles", tscale=1.1)
    M("wood", (.26, .13, .07), rough=.6, tex="wood", tscale=1); M("trim", (.48, .34, .18), rough=.6, tex="wood", tscale=.8); M("iron", (.05, .055, .07), rough=.4); M("door", (.10, .30, .28), rough=.5, tex="wood", tscale=.8); M("win", (0, 0, 0), e=(7, 3.9, 1.2)); M("winb", (0, 0, 0), e=(1.0, 2.4, 3.6)); M("lamp", (0, 0, 0), e=(26, 12, 3)); M("lampr", (0, 0, 0), e=(20, 3.4, 1.6)); M("lampc", (0, 0, 0), e=(2.5, 11, 12)); M("rain", (0, 0, 0), e=(.20, .27, .40)); M("drop", (0, 0, 0), e=(.28, .40, .58)); M("dark", (.02, .02, .03), rough=.7); M("crate", (.36, .20, .10), rough=.8, tex="wood", tscale=.6)
    C = ["u0", "u1", "u2", "u3", "u4", "u5"]
    for n, c in zip(C, ((.66, .05, .07), (.85, .45, .05), (.03, .36, .42), (.80, .70, .48), (.36, .10, .42), (.08, .18, .48))): M(n, c, rough=.35, tex="cloth", tscale=.6, tbump=.4)
    def umb(c, r, a, b, tilt=(0, 0), h=None, n=12, closed=False):
        o = s.sub(); v = []
        if closed: o.lathe([(.02, 1.0), (.055, .85), (.085, .35), (.03, .22), (.015, .2)], (0, 0, 0), a, 8); o.cyl((0, .2, 0), (0, -.06, 0), .012, "wood", 6); o.tube([(0, -.06, 0), (0, -.13, 0), (.05, -.16, 0), (.08, -.11, 0)], .014, "wood", 6); o.cyl((0, 1, 0), (0, 1.1, 0), .008, "iron", 5); return o.merge()
        for k in range(n):
            g = []
            for t in np.linspace(0, 1, 7):
                for q in np.linspace(0, 1, 4): an = 6.2832 * (k + q) / n; sc = 1 - .05 * np.sin(np.pi * q) * t; g.append([r * t * sc * np.cos(an), r * .42 * np.cos(t * 1.45) - r * .42 * (1 - t) * 0 + .03 * r * np.sin(np.pi * q) * t, r * t * sc * np.sin(an)])
            o.mesh(A(g), [f for i in range(6) for j in range(3) for f in ([i * 4 + j, i * 4 + j + 1, i * 4 + j + 4], [i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4])], (a, b)[k % 2]); an = 6.2832 * k / n; o.tube([(r * t * np.cos(an), r * .42 * np.cos(t * 1.45) - .012 * r, r * t * np.sin(an)) for t in np.linspace(0, 1.03, 7)], .010 * r + .004, "iron", 5)
        L = h or r * 1.5; o.cyl((0, r * .58, 0), (0, -L + r * .4, 0), .018 * r + .012, "wood", 8); o.lathe([(.05 * r, r * .42), (.02 * r, r * .62), (0, r * .64)], (0, 0, 0), "iron", 8); s.add(o.merge(), c, R=rot("z", tilt[0]) @ rot("x", tilt[1]))
    s.box((0, -.1, -14), (5, .1, 24), "cob"); [s.box((e * 2.75, .05, -14), (.75, .09, 24), "cob", bev=.02) for e in (-1, 1)]
    z = {1: 4.2, -1: 3.6}; i = 0
    while min(z.values()) > -26:   # two rows of tall thin shops
        for e in (-1, 1):
            w, h = rg.uniform(1.25, 1.75), rg.uniform(4.2, 6.6); z[e] -= w; i += 1
            o = house(s, w, 1.5, h, ("wA", "wB", "wC", "wD")[i % 4], ("roof", "roofb")[i % 3 == 0], "trim", "win", "door", "brassy" if 0 else None, rise=rg.uniform(1.0, 2.0), along="z" if i % 2 else "x", floors=3, cols=2 + (w > 1.55), arch=i % 2 == 0, timber="wood" if i % 4 in (0, 3) else None, chimney="wC" if i % 2 else None, step="cob", bay=i % 3 == 1, dark="winb", lit=.72, seed=i, rows=7, plinth="cob", wsize=(.20, .30))
            s.add(o, (e * 4.85, .1, z[e]), yaw=-90 * e); 
            if i % 2: s.box((e * 3.0, h * .42, z[e] + w * .6), (.38, .02, .02), "iron"); umb((e * 2.72, h * .42 - .22, z[e] + w * .6), .24, C[i % 6], C[(i + 2) % 6], h=.3, n=8)
            ball(s, (e * 3.22, 1.75, z[e] + w * .5), (.10, .14, .10), ("lamp", "lampr", "lampc")[i % 3], 12); s.lathe([(.13, .12), (.03, .2), (0, .22)], (e * 3.22, 1.75, z[e] + w * .5), "iron", 10)
            z[e] -= w + .04
    for c, r, a, b, t in (((-1.2, 5.0, -1.6), 2.0, 0, 3, (7, 4)), ((1.5, 5.9, -3.4), 2.2, 2, 3, (-8, 2)), ((-.7, 5.4, -6.6), 2.1, 1, 0, (4, -3)), ((1.6, 5.0, -8.6), 1.8, 4, 1, (-5, 6)), ((-1.3, 6.3, -10.5), 2.3, 5, 2, (6, 0)), ((.9, 5.6, -13.5), 2.1, 0, 3, (-3, 4)), ((-.6, 6.1, -17.5), 2.4, 2, 1, (2, 0))): umb(c, r, C[a], C[b], t, h=r * .9); p = A(c, float); [s.tube([p + [0, -r * .4, 0], (e * 3.35, p[1] + .9, p[2])], .018, "iron", 5) for e in (-1, 1)]; ball(s, p - [0, r * .55, 0], (.16, .2, .16), ("lamp", "lampr", "lamp")[a % 3], 12)
    # mending stall, racks of umbrellas, crates, puddle rings
    s.box((1.95, .48, 1.0), (.42, .42, .85), "crate", bev=.02); s.box((1.95, .93, 1.0), (.52, .04, .95), "trim", bev=.01); umb((2.0, 2.45, 1.0), 1.15, "u1", "u3", (-6, 3), h=2.0); [s.lathe([(0, 0), (.05, 0), (.05, .1), (0, .11)], (1.8 + .1 * j, .97, .5 + j * .2), C[j], 8) for j in range(4)]; umb((1.9, 1.15, 1.35), .30, "u4", "u0", (70, 20), h=.35, n=8); s.box((1.85, 1.3, .32), (.03, .3, .03), "iron"); ball(s, (1.85, 1.66, .32), .10, "lamp", 12)
    for cx, cz in ((-2.3, 1.7), (-2.35, -2.6), (2.35, -4.9)):
        s.lathe([(0, 0), (.24, 0), (.30, .5), (.27, .5), (.22, .04)], (cx, .14, cz), "iron", 14)
        for j in range(7): a = j * .9; s.add(umb(None, .3, C[j % 6], None, closed=True), (cx + .12 * np.cos(a), .32, cz + .12 * np.sin(a)), R=rot("y", 50 * j) @ rot("z", 9 + 3 * (j % 3)), scale=rg.uniform(.85, 1.05))
    for c, h, y in (((-2.15, .33, .2), .22, 10), ((-2.5, .33, -.35), .24, -15), ((-2.3, .76, -.05), .19, 40), ((2.5, .35, -1.9), .25, 20), ((2.4, .8, -1.95), .17, 5)): s.box(c, (h, h, h), "crate", rot("y", y), bev=.015)
    umb((-.55, .46, 2.55), .55, "u2", "u3", (112, 30), h=.75, n=10); umb((.75, .30, -.8), .42, "u0", "u1", (165, 0), h=.5, n=10)
    for i in range(420): x, y, zz = rg.uniform(-3.4, 3.4), rg.uniform(.2, 7.5), rg.uniform(-16, 3.5); l = rg.uniform(.10, .28); s.tube([(x, y, zz), (x - .05 * l, y - l, zz)], .0042, "rain", 3, cap=False)
    for i in range(70): x, zz = rg.uniform(-2, 2), rg.uniform(-9, 4.5); r = rg.uniform(.04, .13); a = np.linspace(0, 6.2832, 13); s.tube(np.stack([x + r * np.cos(a), a * 0 + .012, zz + r * np.sin(a)], 1), .006, "drop", 3, cap=False)
    D = directions(256); E = (A([.045, .075, .17]) + A([.16, .14, .22]) * np.exp(-np.abs(D[..., 1:2]) * 3.2)).astype(np.float32)
    return dict(cam=(.15, 2.2, 7.6), tgt=(.05, 2.75, -4), fov=50, env=E, sun=(.2, .9, .35), sunc=(.42, .55, .95), sunr=.15, fog=.014, fogc=(.93, .95, .98), fogg=.3, fogbox=(-6, 0, -32, 6, 12, 9), focus_on=7.4, clamp=5)
