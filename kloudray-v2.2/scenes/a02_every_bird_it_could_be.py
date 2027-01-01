"""ABSTRACT TEST, quantum. One tree, growing up and down at once. Each branch has not yet decided whether it is a bird."""
from kloudray2 import *

LOOK = {"style": "abstract", "preset": "quantum", "levers": {"anchor": 0.75, "recolor": 0.5}}


def build(s):
    s.smooth = True; rg = np.random.default_rng(17); M = s.mat; A = np.array
    M("bark", (.55, .34, .26), (.34, .18, .20), rough=.5, scale=2); M("wing", (.92, .88, .82), rough=.5, trans=.25); M("wing2", (.95, .46, .14), rough=.5, trans=.25); M("wing3", (.10, .46, .62), rough=.5, trans=.25); M("core", (0, 0, 0), e=(26, 20, 11)); M("ring", (.92, .66, .30), rough=.2, metal=1); M("cube", (.90, .86, .80), rough=.25, coat=.6); M("cubed", (.12, .16, .30), rough=.25, coat=.6); M("glass", (.84, .96, .98), ior=1.4, coat=.3)
    def bird(p, d, k, m, f):   # two folded wings and a spindle: barely a bird
        d = nz(d); r = nz(np.cross(d, [0, 1, .01])); u = np.cross(r, d); o = A(p); s.tube([o - d * .5 * k, o, o + d * .42 * k, o + d * .62 * k], [.01, .085 * k, .055 * k, .004], m, 8)
        for e in (-1, 1): a = o + d * .12 * k; b = a + (r * e * .55 + u * (.50 * f) + d * .12) * k; c = a + (r * e * 1.15 + u * (.18 * f) - d * .25) * k; t = o - d * .22 * k; s.mesh([a, b, c, t, b * .6 + t * .4 - d * .15 * k], [[0, 1, 4], [1, 2, 4], [0, 4, 3]], m)
    def grow(p, d, L, r, g, sg):
        n = 7; P = [A(p, float)]
        for _ in range(n): d = nz(d + rg.normal(0, .14, 3) + A([0, .05 * sg, 0])); P.append(P[-1] + d * L / n)
        s.tube(P, np.linspace(r, r * .62, n + 1), "bark", 8, cap=False)
        if g >= 6 or r < .012: bird(P[-1], d, rg.uniform(.34, .62), ("wing", "wing", "wing2", "wing3")[rg.integers(4)], rg.uniform(-.5, 1.2)); return
        for k in range(2 if g else 3): a = rg.uniform(0, 6.3) if g else k * 2.1 + .4; w = nz(np.cross(d, [np.cos(a), .2, np.sin(a)])); grow(P[-1], nz(d + w * rg.uniform(.45, .85)), L * rg.uniform(.68, .86), r * .64, g + 1, sg)
    grow((0, .15, 0), (0.05, 1, 0), 1.75, .26, 0, 1); grow((0, -.15, 0), (-.05, -1, 0), 1.75, .26, 0, -1); ball(s, (0, 0, 0), .44, "core", 30); ball(s, (0, 0, 0), .78, "glass", 40)
    for r, tx, tz in ((1.5, 12, 8), (2.3, -22, 15), (3.3, 30, -12), (4.6, -8, -28)): R = rot("z", tz) @ rot("x", tx); s.tube([R @ A([r * np.cos(t), 0, r * np.sin(t)]) for t in np.linspace(0, 6.2832, 91)], .022, "ring", 7, cap=False)
    for i in range(230): a, r = rg.uniform(0, 6.3), 1.2 + rg.gamma(2.2, 1.25); y = rg.normal(0, .28 + .10 * r); k = rg.gamma(1.5, .05) + .025; s.box((r * np.cos(a), y, r * np.sin(a)), (k, k, k), "cube" if i % 3 else "cubed", rot("y", rg.uniform(0, 90)) @ rot("x", rg.uniform(0, 90)))
    for i in range(26): a = rg.uniform(0, 6.3); p = A([rg.uniform(4, 9) * np.cos(a), rg.uniform(-4, 5), -abs(rg.uniform(1, 6))]); bird(p, (np.cos(a), .2 * np.sign(p[1]), .3), rg.uniform(.5, .9), ("wing", "wing2", "wing3")[i % 3], rg.uniform(-.3, 1.2))
    E, D = sky((.10, .16, .30), (.02, .03, .09), (0, .1, -1), glow=(.30, .22, .30), glow_amt=1.0, tight=3, fall=2.0); E = np.where(D[..., 1:2] < 0, E[::-1], E)
    return dict(cam=(.6, .9, 13.5), tgt=(0, .05, 0), fov=44, env=E.astype(np.float32), sun=(-.5, .7, .6), sunc=(2.6, 2.2, 1.9), sunr=.05, depth=6)
