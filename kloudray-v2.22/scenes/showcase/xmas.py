"""Christmas dressing for any scene: trees with lit baubles, presents, a santa hat and strings of bulbs."""
import os
from people import *
XMAS = os.environ.get("XMAS") == "1"
BULB = ("xbR", "xbG", "xbB", "xbY", "xbP")


def xmas_mats(s):
    M = s.mat
    M("xsnow", (.86, .89, .95), rough=.8); M("xtree", (.030, .13, .055), rough=.75); M("xred", (.60, .018, .022), rough=.6); M("xfur", (.90, .89, .86), rough=.95); M("xgreen", (.02, .24, .07), rough=.4); M("xgold", (.80, .52, .14), rough=.25, metal=1); M("xblue", (.03, .12, .42), rough=.35); M("xcane", (.88, .86, .83), rough=.35)
    for n, c in zip(BULB, ((5.0, .30, .16), (.35, 3.8, .5), (.25, .9, 5.4), (5.2, 3.0, .5), (3.9, .5, 3.0))): M(n, (0, 0, 0), e=c)
    M("xstar", (0, 0, 0), e=(8, 5.2, 1.4))


def xtree(s, c, k=1.0, rg=None, tiers=6):
    """A fir in scalloped tiers with snow on each, lit baubles on every skirt and a star."""
    rg = rg or np.random.default_rng(3); c = A(c, float); o = s.sub(); o.smooth = True; o.lathe([(.18, 0), (.15, .9)], (0, 0, 0), "barkr", 10)
    for t in range(tiers):
        f = t / (tiers - 1); y = .55 + 4.0 * f ** .92; r = 1.75 * (1 - f) ** .9 + .22; h = 1.35 - .45 * f; n = 72; a = np.linspace(0, 2 * np.pi, n, endpoint=False); w = 1 + .09 * np.cos(a * 9 + t)
        for m, r0, dy, top in (("xtree", 1.0, 0, 1.0), ("xsnow", .80, .30 * h, 1.03)):
            V = [[(r * r0 * g * np.cos(q) * (1 + (wq - 1) * g), y + dy + h * (top - (dy / h) * 1.0) * (1 - g) ** 1.15 - .10 * g * (np.cos(q * 9 + t) < 0) * r0, r * r0 * g * np.sin(q) * (1 + (wq - 1) * g)) for q, wq in zip(a, w)] for g in (.04, .35, .68, 1.0)]; V = np.array(V).reshape(-1, 3)
            o.mesh(V, [q for j in range(3) for i in range(n) for q in ([j * n + i, (j + 1) * n + i, j * n + (i + 1) % n], [(j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n])] + [[j * n + (i + 1) % n, (j + 1) * n + i, j * n + i] for j in range(3) for i in range(n)], m)
        for i in range(9): q = i * 2 * np.pi / 9 + .35 * t; ball(o, (r * 1.07 * np.cos(q), y - .03, r * 1.07 * np.sin(q)), .085, BULB[(i + 2 * t) % 5], 10)
    V = [(.34 * (1 if i % 2 == 0 else .42) * np.sin(i * np.pi / 5), 6.05 + .34 * (1 if i % 2 == 0 else .42) * np.cos(i * np.pi / 5)) for i in range(10)]
    o.hull(A([(0, 6.05, .07), (0, 6.05, -.07)] + [(x * .5, 6.05 + (y - 6.05) * .5, 0) for x, y in V]), "xstar"); [o.hull(A([(V[i][0], V[i][1], 0), (V[i - 1][0], V[i - 1][1], 0), (V[(i + 1) % 10][0], V[(i + 1) % 10][1], 0), (0, 6.05, .07), (0, 6.05, -.07)]), "xstar") for i in range(0, 10, 2)]
    s.add(o.merge(), c, scale=k)


def santa_hat(s, p, R, k=1.0):
    """Red felt hat that flops back, white fur brim and pom-pom. p: middle of the brim."""
    o = s.sub(); o.smooth = True; g = np.linspace(0, 1, 26); P = [A([.10 * np.sin(a * 2.6), .62 * np.sin(a * 1.9), -.95 * a ** 1.8]) for a in g]; o.tube(P, [.335 * (1 - a) ** .85 + .035 for a in g], "xred", 26)
    t = np.linspace(0, 2 * np.pi, 46); o.tube([(.345 * np.cos(a), .012 * np.sin(a * 7), .345 * np.sin(a)) for a in t], .085, "xfur", 14, cap=False); q = np.random.default_rng(4)
    for a in t[:-1]: [ball(o, A([.345 * np.cos(a), 0, .345 * np.sin(a)]) + q.normal(0, .045, 3), .050, "xfur", 8) for _ in range(3)]
    ball(o, P[-1], .125, "xfur", 18); [ball(o, P[-1] + .10 * nz(q.normal(0, 1, 3)), .050, "xfur", 8) for _ in range(26)]; s.add(o.merge(), p, R=R, scale=k)


def gift(s, p, R=None, size=(.22, .16, .22), box="xred", rib="xgold"):
    """A present: box, ribbon both ways, a bow. p: middle of the bottom."""
    o = s.sub(); x, y, z = size; o.box((0, y, 0), (x, y, z), box, bev=.012); o.box((0, y, 0), (x * 1.02, y * 1.02, .030), rib, bev=.003); o.box((0, y, 0), (.030, y * 1.02, z * 1.02), rib, bev=.003)
    for a in (.4, 1.9, 3.5, 5.0): c, d = np.cos(a), np.sin(a); o.tube([(0, 2 * y, 0), (.10 * c, 2 * y + .10, .10 * d), (.15 * c, 2 * y + .06, .15 * d), (.07 * c, 2 * y + .01, .07 * d), (0, 2 * y, 0)], .018, rib, 7)
    s.add(o.merge(), p, R=np.eye(3) if R is None else R)


def bulbs(s, P, r=.055, gap=.45, off=(0, 0, 0)):
    """Coloured bulbs along a path."""
    P = A(P, float) + A(off, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = int(L[-1] / gap); o = s.sub(); o.smooth = True; [ball(o, [np.interp(i * gap, L, P[:, j]) for j in range(3)], (r, r * 1.35, r), BULB[i % 5], 10) for i in range(n)]; s.add(o.merge(), whole=True)
