"""The mountain table: board, terrace, faceted trees, painted banners. Bright, chunky, sunlit."""
from chess import *
SQ = 2.1


def table(s, rg):
    M = s.mat; enamel(s); skins(s)
    for t, r, g, f, sk, gem in (("W", (.055, .17, .50), (.80, .52, .13), (.80, .75, .66), (.66, .37, .25), (.02, .42, .62)), ("B", (.50, .040, .035), (.70, .34, .07), (.085, .060, .045), (.44, .225, .13), (.55, .02, .03))): M(t + "robe", r, rough=.8, tex="wear", tscale=2.5); M(t + "robe2", tuple(.4 * q for q in r), rough=.8); M(t + "gold", g, rough=.26, metal=1); M(t + "fur", f, rough=.9); M(t + "skin", sk, rough=.5, sss=.02); M(t + "gem", gem, rough=.08, f0=.08)
    M("sqL", (.86, .78, .60), rough=.55, tex="wear", tscale=2.1); M("sqD", (.045, .145, .34), rough=.5, tex="wear", tscale=2.1); M("rim", (.72, .20, .065), rough=.6, tex="wear", tscale=2.6); M("rimg", (.86, .58, .16), rough=.3, metal=1); M("stoneA", (.60, .47, .36), rough=.85, tex="wear", tscale=3); M("stoneB", (.42, .30, .26), rough=.85, tex="wear", tscale=3); M("leafy1", (.33, .50, .055), rough=.7); M("leafy2", (.52, .60, .07), rough=.7); M("leafy3", (.80, .42, .045), rough=.7); M("trunk", (.26, .13, .075), rough=.85); M("cloud", (.95, .94, .95), rough=1); M("hillA", (.22, .34, .46), rough=1); M("hillB", (.34, .46, .58), rough=1); M("snowc", (.90, .93, .97), rough=.9); M("bannA", (.06, .22, .58), rough=.8, trans=.2); M("bannB", (.62, .06, .05), rough=.8, trans=.2); M("bannY", (.92, .66, .12), rough=.8, trans=.2); M("dustc", (.85, .76, .62), rough=1); M("sparkc", (0, 0, 0), e=(26, 15, 5)); M("shard", (0, 0, 0), e=(6.5, 2.2, .45)); M("shardb", (0, 0, 0), e=(1.2, 4.2, 7.5))
    for i in range(8):
        for j in range(8): s.box(((i - 3.5) * SQ, -.10, (j - 3.5) * SQ), (SQ / 2 - .012, .10, SQ / 2 - .012), "sqL" if (i + j) % 2 else "sqD", bev=.018)
    h = 4 * SQ; s.box((0, -.55, 0), (h + 1.15, .42, h + 1.15), "rim", bev=.08)
    for e in (-1, 1): s.box((e * (h + .58), -.06, 0), (.56, .13, h + 1.14), "rim", bev=.05); s.box((0, -.06, e * (h + .58)), (h + .02, .13, .56), "rim", bev=.05); [(s.box((e * (h + .09 + 1.0 * g), .05, 0), (.05, .035, h + .09 + 1.0 * g), "rimg", bev=.01), s.box((0, .05, e * (h + .09 + 1.0 * g)), (h + .09 + 1.0 * g, .035, .05), "rimg", bev=.01)) for g in (0, 1)]
    for x in (-1, 1):
        for z in (-1, 1): s.lathe([(0, .34), (.20, .30), (.30, .12), (.42, .06), (.46, -.05), (.3, -.2)], (x * (h + .58), .12, z * (h + .58)), "rimg", 24)
    # the table is a mountain top
    s.smooth = False; pr = [(h + 1.6, -.9), (h + 2.2, -1.5), (h + 2.0, -3.4), (h + 3.3, -4.6), (h + 3.0, -7.5), (h + 5.5, -11), (h + 5, -18), (h + 9, -40)]; s.lathe([(0, -.9)] + [(r * 1.18, y) for r, y in pr], (0, 0, 0), "stoneB", 14); s.smooth = True


def tree(s, rg, c, k=1.0, mats=("leafy1", "leafy2"), n=7):
    if XMAS: return xtree(s, c, k * .80, rg)
    c = A(c, float); top = c + A([.2 * k, 2.6 * k, 0]); s.tube([c, c + [.1 * k, 1.3 * k, .05 * k], top], [.28 * k, .20 * k, .12 * k], "trunk", 8)
    for i in range(n):
        p = top + A([rg.normal(0, .85), rg.uniform(-.3, 1.3), rg.normal(0, .85)]) * k; q = rg.normal(0, 1, (11, 3)); q /= np.linalg.norm(q, axis=1, keepdims=True); s.hull(q * A([1.15, .80, 1.1]) * k * rg.uniform(.7, 1.15), mats[rg.integers(len(mats))], c=p)


def sky_day(s, rg, sun, yaw=0, hills=True):
    E, D = sky((.56, .80, 1.06), (.045, .19, .66), sun, glow=(1.2, .9, .6), glow_amt=.20, cloud=.15, seed=2)
    if hills:
        for i in range(46): a = rg.uniform(0, 6.283); r = rg.uniform(110, 300); hh = rg.uniform(25, 70) * r / 180; q = A([(x, y, z) for x, y, z in [(rg.uniform(-.8, .8), -.6, rg.uniform(-.8, .8)) for _ in range(7)] + [(rg.uniform(-.15, .15), 1, 0), (rg.uniform(-.4, .4), .55, rg.uniform(-.3, .3))]]); p = A([r * np.cos(a), -46, r * np.sin(a)]); s.hull(q * A([hh * .9, hh, hh * .9]), "hillA" if r < 190 else "hillB", c=p); s.hull(A([(x * .30, y, z * .30) for x, y, z in ((-1, .66, 0), (1, .62, .3), (0, .64, 1), (.2, .66, -1), (0, 1.02, 0))]) * A([hh * .9, hh, hh * .9]), "snowc", c=p)
    from hoops import puffs
    for i in range(40): a = rg.uniform(0, 6.283); r = rg.uniform(38, 190); puffs(s, rg, (r * np.cos(a), rg.uniform(-30, -17), r * np.sin(a)), rg.uniform(10, 24), rg.uniform(4, 9), 11)
    for i in range(7): a = yaw + rg.uniform(-.9, .9); r = 260; w = rg.uniform(22, 44); puffs(s, rg, (r * np.sin(a), rg.uniform(40, 95), -r * np.cos(a)), w, w * .36, 14)
    return E


def burst(s, rg, c, n, r, mats, up=.5):
    """A beaten piece coming apart into light."""
    for i in range(n): d = nz(rg.normal(0, 1, 3) + A([0, up, 0])); l = r * rg.random() ** .6; q = rg.normal(0, 1, (5, 3)); s.hull(q / np.linalg.norm(q, axis=1, keepdims=True) * rg.uniform(.015, .075) * A([1, 1.8, .6]), mats[rg.integers(len(mats))], c=A(c) + d * l)
