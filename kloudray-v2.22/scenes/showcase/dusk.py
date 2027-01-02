"""Building blocks for the eclipse war: the trooper, the coil rifle, the sky that never clears. All original, all from code."""
import os, sys
from kloudray2 import *
from kloudray2.kit.figures import ik, human, limbs, smin

A = np.array
f32 = lambda a: np.asarray(a, np.float32)


def mats(s, wet=1.0, shell=(.052, .056, .066), mark=(.50, .47, .41), cloth=(.058, .046, .040), slit=(15, 17, 19)):
    M = s.mat
    M("shell", shell, rough=.42, f0=.05, tex="paint", tscale=.62, tbump=.55, coat=.35 * wet, round=.003)
    M("shellb", tuple(.42 * v for v in shell), rough=.45, f0=.05, tex="paint", tscale=.5, tbump=.5, coat=.35 * wet, round=.003)
    M("mark", mark, rough=.5, tex="paint", tscale=.33, tbump=.6, coat=.25 * wet)
    M("cloth", cloth, rough=.85 - .25 * wet, tex="cloth", tscale=.075, tbump=1.0)
    M("cloth2", tuple(.55 * v for v in cloth), rough=.85 - .25 * wet, tex="cloth", tscale=.06, tbump=1.0)
    M("coat", (.088, .058, .044), rough=.75 - .2 * wet, tex="cloth", tscale=.11, tbump=1.3)
    M("rubber", (.022, .023, .025), rough=.48, f0=.045, tex="wear", tscale=.3)
    M("strap", (.085, .065, .040), rough=.7, tex="cloth", tscale=.035)
    M("gun", (.070, .072, .076), rough=.40, f0=.06, tex="paint", tscale=.9, tbump=.25, coat=.2)
    M("gunb", (.14, .125, .10), rough=.42, f0=.06, tex="paint", tscale=.55, tbump=.3, coat=.15)
    M("steel", (.42, .42, .42), rough=.32, metal=1, tex="metal", tscale=.35, tbump=.5)
    M("dsteel", (.16, .16, .165), rough=.34, metal=1, tex="metal", tscale=.35, tbump=.5)
    M("brass", (.62, .42, .17), rough=.34, metal=1, tex="metal", tscale=.25, tbump=.5)
    M("lens", (.01, .013, .016), rough=.05, f0=.09)
    M("slit", (0, 0, 0), e=slit)
    M("heat", (0, 0, 0), e=(3.2, .55, .10))
    M("coil", (0, 0, 0), e=(5, 22, 30))
    M("lamp", (0, 0, 0), e=(150, 158, 165))
    M("redl", (0, 0, 0), e=(26, 2.2, .8))
    M("tube", (.75, .9, .92), ior=1.5, coat=.3)


def frame(side, up, fwd):
    return np.stack([side, up, fwd], 1)


def along(a, b, hint=(0, 0, 1)):
    """Axes of a limb: y runs from a to b, z faces the hint as well as it can."""
    y = nz(A(b, float) - A(a, float)); z = nz(A(hint, float) - y * np.dot(hint, y)); return frame(np.cross(y, z), y, z)


def plate(s, mat, c, r, t, cut, R=None, res=.006, pos=(0, 0, 0), k=.004, pick=None):
    """A curved armour plate: the skin of an ellipsoid, trimmed by planes (n, d): keeps n.p < d."""
    r = A(r, float); c = A(c, float); cut = [(nz(n), d) for n, d in cut]
    def fn(X, Y, Z):
        x, y, z = X / r[0], Y / r[1], Z / r[2]; q = np.sqrt(x * x + y * y + z * z); g = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2) + 1e-6
        d = np.abs(q * (q - 1) / g) - t
        for n, h in cut: e = X * n[0] + Y * n[1] + Z * n[2] - h; m = np.clip(.5 + .5 * (d - e) / k, 0, 1); d = e * (1 - m) + d * m + k * m * (1 - m)
        return d
    e = r + t + .012; s.sdf(fn, -e, e, res, mat, R=R, c=A(pos, float) + (c if R is None else A(R) @ c))


def rbox(s, mat, c, h, r=.008, R=None, pos=(0, 0, 0)):
    c = A(c, float); R = np.eye(3) if R is None else A(R); s.box(A(pos, float) + R @ c, h, mat, R, bev=r)


def bolt(s, p, n, r=.005, mat="steel", seg=8):
    p, n = A(p, float), nz(n); s.lathe([(0, r * .7), (r * .75, r * .6), (r, 0), (r, -r)], p, mat, seg, axis=n)


def hose(s, P, r, mat="rubber", rings=True, n=40, seg=12):
    """A ribbed hose through points P."""
    P = A(P, float); t = np.linspace(0, 1, len(P)); u = np.linspace(0, 1, n)
    from scipy.interpolate import CubicSpline
    Q = CubicSpline(t, P)(u); rr = r * (1 + (.13 * (np.arange(n) % 2) if rings else 0)); s.tube(Q, rr, mat, seg)


# ------------------------------------------------------------------ helmet
def helmet(s, pos, look, up=(0, 1, 0), res=.005, slit="slit", mark=True, hose_to=None, fine=False, side=1):
    """Ceramic shell with a keel down the face and two upright slits that glow. Centre is the middle of the head."""
    z = nz(look); y = nz(A(up, float) - z * np.dot(up, z)); R = frame(np.cross(y, z), y, z); pos = A(pos, float); o = s.sub()
    def fn(X, Y, Z):
        dome = (np.sqrt((X / .122) ** 2 + ((Y - .030) / .142) ** 2 + ((Z + .012) / .152) ** 2) - 1) * .125
        dome = np.maximum(dome, -(Y + .070 + .25 * np.clip(-Z, 0, 1)))
        ax = np.abs(X)
        face = np.maximum.reduce([Z * .86 + ax * .50 - .1385 + .10 * np.clip(Y, 0, 1), ax - .094 - .10 * np.clip(Y, -.1, .05), Y - .060, -(Y + .128) + .55 * np.clip(ax - .03, 0, 1) * 1.0, -(Z - .0)]) - .004
        d = smin(dome, face, .018)
        brow = np.sqrt((np.sqrt((X / 1.0) ** 2 + ((Z + .010) / 1.16) ** 2) - .124) ** 2 + (Y - .050 + .22 * np.clip(Z, 0, 1)) ** 2) - .0085
        d = smin(d, np.maximum(brow, -(Z + .07)), .007)
        crest = np.maximum(np.abs(X - .030) - .0065, np.abs(np.sqrt((X / .122) ** 2 + ((Y - .030) / .142) ** 2 + ((Z + .012) / .152) ** 2) * .14 - .1445) - .0105); d = smin(d, np.maximum(crest, np.maximum(-(Y - .075), Z - .10)), .004)
        cut = np.maximum.reduce([np.abs(ax - .0335) - .0088, np.abs(Y + .020) - .062, .078 - Z]); d = np.maximum(d, -cut)                        # eye slits
        for i in range(4): d = np.maximum(d, -np.maximum.reduce([np.abs(Y + .094 + i * .0085 - .012) - .0022, np.abs(X) - .020 + i * .002, .1 - Z]))     # breathing slots
        seam = np.maximum(np.abs(Y - .088 + .10 * Z) - .0014, -(dome + .004)); d = np.maximum(d, -seam)
        return d
    o.sdf(fn, (-.16, -.16, -.19), (.16, .20, .19), res, "shell", pick=lambda c: (np.select([(c[:, 2] > .02) & (c[:, 1] < .045) & (np.abs(c[:, 0]) < .1), mark & (np.abs(c[:, 0] - .030) < .0105) & (c[:, 1] > .075)], [1, 2], 0), ["shell", "shellb", "mark"]))
    for e in (-1, 1):
        o.hull(A([(e * .0335 + a * .0066, -.020 + b * .058, .0905 - g) for a in (-1, 1) for b in (-1, 1) for g in (0, .008)]), slit)
        o.lathe([(0, .020), (.016, .020), (.018, .016), (.024, .016), (.026, .011), (.034, .010), (.036, 0), (.036, -.02)], (e * .118, .000, -.018), "dsteel", 28, axis=(e, 0, 0)); o.lathe([(.029, .0125), (.031, .0145), (.033, .0125)], (e * .118, 0, -.018), "brass", 28, axis=(e, 0, 0))
        ax = nz((e * .62, -.38, .68)); c = A([e * .062, -.098, .078]); o.lathe([(0, .050), (.020, .050), (.023, .046), (.023, .040), (.027, .038), (.027, .012), (.024, .010), (.024, -.03)], c, "rubber", 24, axis=ax); o.lathe([(.0275, .034), (.0285, .030), (.0275, .026)], c, "steel", 24, axis=ax)
        for i in range(8): a = i * np.pi / 4; u = nz(np.cross(ax, (0, 1, 0))); w = np.cross(ax, u); p = c + ax * .0505 + (u * np.cos(a) + w * np.sin(a)) * .013; o.lathe([(0, .0012), (.0035, .001), (.0035, -.002)], p, "lens", 8, axis=ax)
        for zz, yy in ((.100, .047), (.060, .051), (.010, .053)): bolt(o, (e * (.124 * np.sqrt(max(0, 1 - ((zz + .01) / .144) ** 2)) + .007), yy - .22 * max(zz, 0) + .004, zz), (e, 0, .3 * (zz > .05)), .0042)
        o.tube([(e * .112, -.03, .01), (e * .098, -.095, .035), (e * .070, -.135, .070)], .0065, "strap", 8)
    o.cyl((.118, .02, -.05), (.128, .20, -.085), .0022, "rubber", 6); o.cyl((.118, .0, -.045), (.122, .07, -.060), .0065, "dsteel", 8)
    o.box((-.118, .055, -.045), (.012, .020, .030), "shellb", bev=.004); o.lathe([(0, .004), (.008, .003), (.009, -.004)], (-.130, .058, -.030), "redl" if False else "lens", 12, axis=(-1, 0, 0))
    for q in range(3):
        n, m = 60, 5; V = []
        for j in range(m): t = j / (m - 1); th = np.linspace(-2.05 + .10 * q, 2.05 - .10 * q, n); r = .126 + .030 * q + .046 * t; V.append(np.stack([r * np.sin(th) * (1.02 + .02 * q), -.022 - .030 * q - .030 * t - .030 * np.cos(th) ** 2 * (t + q) * .5, -.012 - r * np.cos(th) * 1.14], 1))
        V = np.concatenate(V); i = np.arange(n * m).reshape(m, n); F = np.concatenate([np.stack([i[:-1, :-1], i[1:, :-1], i[:-1, 1:]], -1).reshape(-1, 3), np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3)]); sheet(o, V, F, "shellb" if q % 2 else "shell", n, m); o.tube(V[-n:], .0036, "dsteel", 7); [bolt(o, V[n * 2 + k] + [0, .003, 0], (np.sin(-2.05 + 4.1 * k / 59), 1.2, -np.cos(-2.05 + 4.1 * k / 59)), .0036, "brass") for k in range(4, 58, 9)]
    # cloth shroud under the back of the shell
    n, m = 64, 10; V = []
    for j in range(m):
        t = j / (m - 1); th = np.linspace(-2.25, 2.25, n); r = .112 + .050 * t ** 1.4; w = .006 * np.sin(th * 11 + 2 * t) * t + .004 * np.sin(th * 23) * t; V.append(np.stack([(r + w) * np.sin(th) * (.96), -.045 - .135 * t + .01 * np.sin(th * 5) * t, -.012 - (r + w) * np.cos(th) * 1.10], 1))
    V = np.concatenate(V); i = np.arange(n * m).reshape(m, n); F = np.concatenate([np.stack([i[:-1, :-1], i[1:, :-1], i[:-1, 1:]], -1).reshape(-1, 3), np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3)]); sheet(o, V, F, "cloth2", n, m)
    s.add(o, pos, R=R); return R


def sheet(s, V, F, mat, n, m, both=True):
    """Smooth-shaded cloth grid, n across and m down."""
    G = V.reshape(m, n, 3); N = np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0)); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9; s.mesh(V, F, mat, N.reshape(-1, 3))


# ------------------------------------------------------------------ rifle, barrel along +z, origin where the grip meets the body
def rifle(s, pos=(0, 0, 0), R=None, lamp=False, glow="coil", scale=1.0, long=False, sight=True, full=False):
    o = s.sub(); ex = .34 if long else 0
    # body
    o.hull(A([(x * w, y, z) for x in (-1, 1) for w, y, z in ((.022, -.010, -.16), (.022, -.018, .10), (.019, -.014, .19), (.027, .012, .20), (.027, .012, -.17), (.027, .050, -.17), (.027, .054, .21), (.019, .068, .19), (.019, .066, -.14))]), "gun")
    for e in (-1, 1):
        o.box((e * .0275, .030, -.055), (.003, .018, .085), "gunb", bev=.002); o.box((e * .0285, .032, .150), (.003, .014, .040), "gunb", bev=.002); o.box((e * .030, .034, -.055), (.0025, .006, .05), "dsteel", bev=.001)
        for z in (-.15, -.125, .02, .118, .182): bolt(o, (e * .030, .016 if z < .1 else .022, z), (e, 0, 0), .0038)
        for i in range(5): o.box((e * .0245, -.004, -.02 - i * .012), (.002, .007, .0035), "dsteel", rot("x", 20))
    # glowing coil chamber, open to the sides
    o.box((0, .034, .068), (.0305, .020, .037), "rubber", bev=.003); o.cyl((0, .036, .036), (0, .036, .100), .0125, glow, 16)
    for e in (-1, 1): o.cyl((e * .0285, .036, .037), (e * .0285, .036, .099), .0070, glow, 12); [o.lathe([(.0078, -.0022), (.0105, -.0018), (.0105, .0018), (.0078, .0022)], (e * .0285, .036, .040 + i * .0095), "brass", 16, axis=(0, 0, 1)) for i in range(7)]; [o.box((e * .031, .036 + g * .016, .068), (.003, .003, .040), "steel", bev=.001) for g in (-1, 1)]
    # top rail and sight
    o.box((0, .073, .06), (.011, .005, .21), "gun", bev=.001)
    for i in range(24): o.box((0, .0805, -.14 + i * .0172), (.0115, .0030, .0052), "dsteel", bev=.0008)
    if not sight:
        for z, h in ((-.10, .020), (.235, .024)): o.hull(A([(x * .010, y, z + q) for x in (-1, 1) for y, q in ((.082, -.010), (.082, .010), (.090, -.008), (.090, .008))]), "gunb"); [o.box((e * .0085, .090 + h * .45, z), (.0022, h * .5, .004), "gun", bev=.001) for e in (-1, 1)]
        o.box((0, .100, .235), (.0016, .009, .002), "gun"); ball(o, (0, .110, .235), .0022, glow, 8)
    elif not long and not full:
        o.hull(A([(x * .019, y, z) for x in (-1, 1) for y, z in ((.082, -.075), (.082, .005), (.098, .005), (.098, -.075))]), "gunb")
        o.lathe([(.0235, -.035), (.0265, -.033), (.0265, .030), (.0290, .036), (.0290, .044), (.0235, .044), (.0225, .0), (.0225, -.03), (.0235, -.035)], (0, .124, -.035), "gun", 32, axis=(0, 0, 1)); o.lathe([(0, .0), (.0222, .0)], (0, .124, -.001), "tube", 24, axis=(0, 0, 1)); o.box((.0295, .124, -.035), (.006, .008, .010), "dsteel", bev=.002); o.lathe([(0, 0), (.0011, .0)], (0, .124, -.004), glow, 10, axis=(0, 0, -1)); o.lathe([(.0078, 0), (.0086, .0)], (0, .124, -.004), glow, 32, axis=(0, 0, -1))
        for z in (-.060, -.010): o.lathe([(.0265, -.004), (.0295, -.0035), (.0295, .0035), (.0265, .004)], (0, .124, -z - .07), "dsteel", 28, axis=(0, 0, 1))
    else:
        o.lathe([(0, -.155), (.020, -.155), (.024, -.150), (.024, -.09), (.0165, -.07), (.0165, .06), (.030, .10), (.030, .155), (.027, .157), (.027, .150), (0, .148)], (0, .128, .0), "gun", 32, axis=(0, 0, 1)); o.lathe([(0, .1495), (.0268, .1495)], (0, .128, 0), "lens", 28, axis=(0, 0, 1)); o.cyl((0, .128, -.01), (0, .158, -.01), .011, "dsteel", 16); o.cyl((0, .128, -.01), (.034, .128, -.01), .011, "dsteel", 16)
        for z in (-.045, .035): o.box((0, .098, z), (.014, .018, .010), "dsteel", bev=.002); o.lathe([(.0165, -.008), (.0215, -.008), (.0215, .008), (.0165, .008)], (0, .128, z), "dsteel", 24, axis=(0, 0, 1))
    # barrel shroud with slots, barrel, muzzle cage
    L1 = .46 + ex; sh = s.smooth; o.smooth = False
    o.lathe([(.026, .195), (.030, .205), (.030, L1 - .012), (.024, L1), (.012, L1)], (0, .036, 0), "gunb", 8, axis=(0, 0, 1)); o.smooth = sh
    for i in range(int((L1 - .24) / .034)):
        for k in range(8): a = k * np.pi / 4 + np.pi / 8; d = A([np.cos(a), np.sin(a), 0]); Rr = rot("z", np.degrees(a)); o.box(A([0, .036, .235 + i * .034]) + d * .0272, (.0024, .0052, .0115), "rubber", Rr, bev=.0015)
    o.cyl((0, .036, L1 - .01), (0, .036, L1 + .20), .0105, "dsteel", 18); o.lathe([(.0105, 0), (.0165, .004), (.0165, .018), (.0105, .022)], (0, .036, L1 + .03), "steel", 20, axis=(0, 0, 1))
    zc = L1 + .135
    for k in range(6): a = k * np.pi / 3; o.box(A([0, .036, zc + .038]) + A([np.cos(a), np.sin(a), 0]) * .0175, (.0028, .0030, .045), "dsteel", rot("z", np.degrees(a)), bev=.001)
    for z in (zc - .006, zc + .038, zc + .084): o.lathe([(.0135, -.005), (.0215, -.005), (.0215, .005), (.0135, .005), (.0135, -.005)], (0, .036, z), "dsteel", 24, axis=(0, 0, 1))
    # feed canister slung under the front, with clamps
    o.cyl((0, -.022, .135), (0, -.022, .365), .0255, "gunb", 24); o.lathe([(0, .012), (.018, .010), (.0255, 0)], (0, -.022, .365), "dsteel", 24, axis=(0, 0, 1)); o.lathe([(0, .008), (.016, .008), (.0265, 0), (.0265, -.02)], (0, -.022, .135), "dsteel", 24, axis=(0, 0, -1))
    for z in (.17, .25, .33): o.lathe([(.0255, -.006), (.0285, -.005), (.0285, .005), (.0255, .006)], (0, -.022, z), "steel", 24, axis=(0, 0, 1)); 
    o.lathe([(.0262, -.014), (.0262, .014)], (0, -.022, .29), "mark", 24, axis=(0, 0, 1)); hose(o, [(.020, -.022, .145), (.040, -.030, .110), (.036, -.012, .060), (.024, .004, .045)], .0055, n=26, seg=8)
    # grip, guard, stock
    Rg = rot("x", 17); o.box(Rg @ A([0, -.066, 0]) + [0, 0, -.045], (.0145, .054, .022), "rubber", Rg, bev=.007); [o.box(Rg @ A([0, -.035 - i * .014, .001]) + [0, 0, -.045], (.0155, .0025, .0235), "gun", Rg, bev=.001) for i in range(6)]
    o.tube([(0, -.014, .025), (0, -.050, .020), (0, -.056, -.005), (0, -.050, -.028)], .0032, "dsteel", 8); o.tube([(0, -.014, -.002), (0, -.030, .003), (0, -.040, -.001)], .0026, "steel", 6)
    if full:   # everything that says rifle from across a street: curved magazine, big guard and trigger, hand grip, shoulder stock
        M = s.mat; M("magm", (.30, .285, .25), rough=.42, metal=.35, tex="paint", tscale=1.2); M("stockm", (.17, .10, .055), rough=.5, tex="wood", tscale=.5, coat=.2); M("gripm", (.030, .029, .028), rough=.6)
        mc = lambda u: (A([0, -.014 - .176 * u, .066 + .052 * u ** 1.8]), rot("x", -32 * u ** .9))
        for k in range(9): (c0, r0), (c1, r1) = mc(k / 9), mc((k + 1) / 9); o.hull(A([c + r @ A([x * w, 0, z]) for c, r in ((c0, r0), (c1, r1)) for x in (-1, 1) for w, z in ((.0150, -.022), (.0150, .024), (.0110, -.030), (.0110, .032))]), "magm"); k and [o.tube([c0 + r0 @ A([e * .0158, 0, z]) for z in (-.024, .026)], .0022, "gunb", 6) for e in (-1, 1)]
        c_, r_ = mc(1.0); o.box(c_ + r_ @ A([0, -.006, .001]), (.0185, .0075, .037), "gunb", r_, bev=.003); o.box((0, -.016, .068), (.0200, .012, .040), "gunb", bev=.003)
        o.tube([(0, -.012, .024), (0, -.040, .026), (0, -.061, .012), (0, -.066, -.008), (0, -.058, -.028)], .0048, "steel", 9); o.tube([(0, -.014, .004), (0, -.032, .010), (0, -.050, .006)], .0044, "brass", 8)
        o.hull(A([Rg @ A([x * w, y, z]) + [0, 0, -.045] for x in (-1, 1) for w, y, z in ((.0180, -.008, -.026), (.0180, -.008, .024), (.0195, -.075, -.024), (.0195, -.070, .027), (.0205, -.138, -.030), (.0205, -.130, .024))]), "gripm"); [o.tube([Rg @ A([e * .0200, -.030 - .016 * i, z]) + [0, 0, -.045] for z in (-.020, .020)], .0024, "gunb", 6) for i in range(6) for e in (-1, 1)]
        for P_s in (((.066, -.160), (.066, -.400), (.030, -.400), (.034, -.160)), ((.020, -.160), (-.008, -.165), (-.088, -.395), (-.050, -.405)), ((.070, -.370), (.070, -.425), (-.108, -.432), (-.100, -.372))): o.hull(A([(x * .0195, y, z) for x in (-1, 1) for y, z in P_s] + [(x * .0150, y * 1.0 + (.004 if y > 0 else -.004), z) for x in (-1, 1) for y, z in P_s]), "stockm")
        o.hull(A([(x * .0215, y, z) for x in (-1, 1) for y, z in ((.076, -.425), (.076, -.442), (-.114, -.450), (-.114, -.430))]), "rubber"); [bolt(o, (e * .0205, y, z), (e, 0, 0), .005, "brass") for e in (-1, 1) for y, z in ((.048, -.20), (.048, -.35), (-.080, -.40))]
    for y in () if full else (.050, .006): o.cyl((0, y, -.165), (0, y * .8 - .012, -.345), .0085, "dsteel", 14)
    if not full: o.hull(A([(x * .0165, y, z) for x in (-1, 1) for y, z in ((.064, -.335), (.060, -.365), (-.070, -.372), (-.074, -.350), (-.02, -.325))]), "rubber"); o.hull(A([(x * .0175, y, z) for x in (-1, 1) for y, z in ((.066, -.215), (.066, -.325), (.040, -.325), (.040, -.215))]), "gunb")
    for i in range(7): o.lathe([(.0095, -.004), (.0125, -.003), (.0125, .003), (.0095, .004)], (0, .050 - .0008 * i, -.185 - .0045 * i), "strap", 12, axis=(0, 0, 1)) if i < 5 else None
    # side lamp
    o.cyl((-.043, .046, .31), (-.043, .046, .395), .0155, "gun", 20); o.lathe([(.0155, 0), (.0205, .010), (.0205, .030), (.0175, .030), (.0165, .012)], (-.043, .046, .395), "gun", 24, axis=(0, 0, 1)); o.lathe([(0, 0), (.0160, 0)], (-.043, .046, .412), "lamp" if lamp else "lens", 20, axis=(0, 0, 1)); o.box((-.031, .046, .345), (.008, .006, .014), "dsteel", bev=.001)
    # cloth wrap near the end of the shroud, sling loops
    rg = np.random.default_rng(4)
    for i in range(7): z = L1 - .075 + i * .0085; a = np.linspace(0, 2 * np.pi, 26); r = .0325 + .0015 * np.sin(a * 3 + i); o.tube(np.stack([r * np.cos(a), .036 + r * np.sin(a), z + .004 * np.sin(a + i)], 1), .0052, "strap", 7, cap=False)
    s.add(o, pos, R=np.eye(3) if R is None else R, scale=scale)


def aim(d, roll=0):
    """Axes for a rifle that points along d."""
    z = nz(d); x = nz(np.cross((0, 1, 0), z)); return frame(x, np.cross(z, x), z) @ rot("z", roll)


# ------------------------------------------------------------------ trooper
def trooper(s, pos=(0, 0, 0), yaw=0, pelvis=(0, .96, 0), chest=None, head=None, look=(0, 0, 1), twist=0, lf=(.13, 0, .05), rf=(-.13, 0, -.08), lkp=None, rkp=None, toe=(0, 0, 1), gun=((-.10, 1.28, .22), (0, -.05, 1)), lh=None, rh=None,
            long=False, lamp=False, res=.011, pres=.007, hres=.006, coat=1.0, wind=(0, 0), seed=0, slit="slit", markc=True, scale=1.0, roll=0, pack=True, helm=True):
    o = s.sub(); rg = np.random.default_rng(seed); P = A(pelvis, float); C = A(chest if chest is not None else P + [0, .42, .03], float); up = nz(C - P); side = nz(rot("y", twist) @ A([1., 0, 0])); side = nz(side - up * (side @ up)); fwd = np.cross(side, up); T = frame(side, up, fwd); b = 1.06
    HD = A(head if head is not None else C + up * .300 + fwd * .035, float); hints = dict(le=(.55, -.9, -.25), re=(-.75, -.75, -.3))
    if gun is not None:
        g0, gd = A(gun[0], float), nz(gun[1]); Rg = aim(gd, roll); rifle(o, g0, Rg, lamp=lamp, long=long); rh0 = g0 + Rg @ A([0, -.060, -.040]); lh0 = g0 + Rg @ A([.004, -.052, .25])
        sh = C - side * .185 * b + up * .03; d = nz(rh0 - sh); rh = rh0 - d * .04; sh = C + side * .185 * b + up * .03; d = nz(lh0 - sh); lh = lh0 - d * .045
    lh = A(lh if lh is not None else C + side * .3 - up * .5); rh = A(rh if rh is not None else C - side * .3 - up * .5)
    human(o, "cloth", pelvis=P, chest=C, head=HD, look=look, lh=lh, rh=rh, lf=lf, rf=rf, twist=twist, lkp=lkp, rkp=rkp, toe=toe, build=b, res=res, outfit=dict(head="rubber", hair="rubber", top="cloth", legs="cloth2", shins="cloth2", boots="rubber", gloves="rubber"), **hints)
    # fingers round the rifle
    if gun is not None:
        for i in range(4):
            a = np.linspace(-2.6, .9, 9); z = .215 + i * .021; r = .037; o.tube([g0 + Rg @ A([r * np.cos(t), -.020 + r * np.sin(t) * .98, z]) for t in a], [.0105] * 8 + [.007], "rubber", 8)
            a = np.linspace(-.5, 3.4, 8); y = -.036 - i * .020; R2 = rot("x", 17); o.tube([g0 + Rg @ (R2 @ A([-.019 * np.cos(t) * 1.15, y, .010 + .030 * np.sin(t)]) + [0, 0, -.045]) for t in a], [.0098] * 7 + [.007], "rubber", 8)
    # chest: one keeled plate, lames below it, back plate
    plate(o, "shell", (0, .0, .0), (.205, .250, .168), .0085, [((0, 0, -1), -.030), ((0, 1, 0), .125), ((0, -1, 0), .125), ((1, .35, 0), .150), ((-1, .35, 0), .150)], R=T, pos=C - up * .03, res=pres)
    plate(o, "shellb", (0, 0, 0), (.212, .255, .176), .0085, [((0, 0, -1), -.05), ((0, 1, 0), .050), ((0, -1, 0), .060), ((1, 0, 0), .082), ((-1, 0, 0), .082)], R=T, pos=C - up * .02, res=pres)
    for i in range(3): plate(o, "shellb" if i % 2 else "shell", (0, 0, 0), (.184 - .004 * i, .130, .158 - .004 * i), .0070, [((0, 0, -1), -.015), ((0, 1, .2), .038), ((0, -1, 0), .034), ((1, 0, 0), .150), ((-1, 0, 0), .150)], R=T, pos=C - up * (.195 + .058 * i) + fwd * .004, res=pres)
    plate(o, "shell", (0, 0, 0), (.200, .260, .165), .0085, [((0, 0, 1), -.03), ((0, 1, 0), .130), ((0, -1, 0), .170)], R=T, pos=C - up * .04, res=pres)
    W = lambda x, y, z: C + T @ A([x, y, z], float)
    for x in (-.06, .06): bolt(o, W(x, .015, .172), fwd, .0055)
    rbox(o, "gunb", (-.055, -.085, .172), (.030, .022, .012), .004, T, C); o.lathe([(0, .003), (.006, .002), (.006, -.003)], W(-.040, -.082, .185), "redl", 10, axis=fwd)
    for x in (.035, .068, .101): rbox(o, "cloth2", (x, -.215, .160 - .25 * (x - .03)), (.0145, .046, .016), .006, T @ rot("y", 14), C); rbox(o, "strap", (x, -.180, .168 - .25 * (x - .03)), (.0150, .016, .017), .004, T @ rot("y", 14), C)
    # standing collar
    n, m = 40, 6; V = []
    for j in range(m): t = j / (m - 1); th = np.linspace(-2.45, 2.45, n); r = .118 + .020 * t; V.append(A([W(r * np.sin(q) * 1.12, .112 + .070 * t + .018 * np.cos(q) * t, -.020 - r * np.cos(q)) for q in th]))
    V = np.concatenate(V); i = np.arange(n * m).reshape(m, n); F = np.concatenate([np.stack([i[:-1, :-1], i[1:, :-1], i[:-1, 1:]], -1).reshape(-1, 3), np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3)]); sheet(o, V, F, "coat", n, m); o.tube(V[-n:], .0075, "strap", 8)
    # straps
    for e in (-1, 1): o.tube([W(e * .125, .125, -.10), W(e * .128, .150, -.02), W(e * .120, .120, .09), W(e * .105, .05, .155), W(e * .098, -.03, .170)], .0095, "strap", 8); rbox(o, "dsteel", (e * .101, .005, .174), (.014, .010, .005), .002, T, C)
    # shoulders: three overlapping plates; forearm and shin guards; knees
    for e, hand, pole in ((1, lh, hints["le"]), (-1, rh, hints["re"])):
        S = C + side * .185 * e * b + up * .03; el, ha = ik(S, hand, .29, .265, pole); d = nz(el - S); out = nz(side * e * 1.0 + up * .55 - d * (side * e * 1.0 + up * .55) @ d); Q = along(S, el, out)
        for i, (r, l) in enumerate(((.100, .088), (.094, .075), (.088, .070))): plate(o, "mark" if (i == 0 and e == 1 and markc) else "shell" if i != 1 else "shellb", (0, 0, 0), (r * .98, l, r), .0068, [((0, 0, -1), .010), ((0, 1, 0), .032 + .012 * (i == 2)), ((0, -1, 0), .085)], R=Q, pos=S + d * (.005 + .052 * i) + out * .004, res=pres)
        o.tube([S + d * .15 + np.cross(d, out) * .075 * np.cos(t) + out * .075 * np.sin(t) for t in np.linspace(0, 6.283, 20)], .006, "strap", 6, cap=False)
        v = nz(ha - el); out2 = nz(side * e + up * .5 - v * ((side * e + up * .5) @ v)); Q = along(el, ha, out2); plate(o, "shell", (0, 0, 0), (.070, .165, .069), .0062, [((0, 0, -1), .008), ((0, 1, 0), .105), ((0, -1, 0), .100)], R=Q, pos=el + v * .135, res=pres); plate(o, "shellb", (0, 0, 0), (.075, .075, .074), .006, [((0, 0, -1), -.010), ((0, 1, 0), .045), ((0, -1, 0), .05)], R=Q, pos=el + v * .03, res=pres); bolt(o, el + v * .16 + out2 * .073, out2, .005); bolt(o, el + v * .10 + out2 * .075, out2, .005)
        for l in (.085, .19): o.tube([el + v * l + np.cross(v, out2) * .066 * np.cos(t) + out2 * .066 * np.sin(t) for t in np.linspace(0, 6.283, 18)], .0055, "strap", 6, cap=False)
    for e, ft, kp in ((1, lf, lkp), (-1, rf, rkp)):
        hip = P + side * .09 * e - up * .04; kn, an = ik(hip, A(ft, float) + [0, .09, 0], .44, .43, kp if kp is not None else (0, 0, 1)); u, v = nz(kn - hip), nz(an - kn); f = nz(u - v + 1e-3 * fwd) if np.linalg.norm(u - v) > .15 else fwd; Q = along(kn, an, f)
        plate(o, "shell", (0, 0, 0), (.088, .098, .098), .0070, [((0, 0, -1), -.030), ((0, 1, 0), .062), ((0, -1, 0), .068)], R=Q, pos=kn + f * .006, res=pres); plate(o, "shellb", (0, 0, 0), (.086, .235, .090), .0065, [((0, 0, -1), -.012), ((0, 1, 0), .145), ((0, -1, 0), .125)], R=Q, pos=kn + v * .215, res=pres); bolt(o, kn + f * .107, f, .009, "dsteel", 10)
        for l in (.12, .30): o.tube([kn + v * l + np.cross(v, f) * .080 * np.cos(t) + f * .080 * np.sin(t) for t in np.linspace(0, 6.283, 18)], .006, "strap", 6, cap=False)
        Q = along(hip, kn, f); c = hip + u * .20 + side * e * .100; rbox(o, "cloth", (0, 0, 0), (.030, .085, .055), .012, Q, c); rbox(o, "strap", (0, -.052, 0), (.032, .030, .057), .008, Q, c); plate(o, "shell", (0, 0, 0), (.118, .200, .116), .0068, [((0, 0, -1), -.045), ((0, 1, 0), .11), ((0, -1, 0), .10)], R=Q, pos=hip + u * .20, res=pres)
        o.box(A(ft, float) + A(toe) * .05 + [0, .012, 0], (.053, .014, .135), "rubber", along((0, 0, 0), (0, 1, 0), toe), bev=.006); plate(o, "shellb", (0, 0, 0), (.060, .060, .085), .006, [((0, -1, 0), -.004), ((0, 0, -1), -.02)], R=along((0, 0, 0), (0, 1, 0), toe), pos=A(ft, float) + A(toe) * .10 + [0, .022, 0], res=pres)
    # belt with pouches
    a = np.linspace(0, 2 * np.pi, 40); B = lambda t, r=0, y=0: P + T @ A([(.178 + r) * np.cos(t), .035 + y, (.145 + r) * np.sin(t)]); [o.tube([B(t, 0, y) for t in a], .010, "strap", 8, cap=False) for y in (-.012, .004)]
    for t in (.25, .75, 2.25, 2.8, 3.5, 4.1, 5.3, 5.9): d = nz(T @ A([np.cos(t) / .178, 0, np.sin(t) / .145])); q = along((0, 0, 0), up, d); rbox(o, rg.choice(["cloth", "cloth2", "shellb"]), (0, 0, 0), (.034, .042, .020), .007, q, B(t, .022, -.03)); rbox(o, "strap", (0, .024, .003), (.030, .014, .020), .005, q, B(t, .022, -.03))
    rbox(o, "brass", (0, 0, 0), (.020, .017, .006), .003, T, B(np.pi / 2, .012, -.004)); o.cyl(B(4.7, .035, -.06) - side * .11, B(4.7, .035, -.06) + side * .11, .045, "coat", 18)
    # coat tails
    if coat:
        n, m = 90, 22; V = []; ph = rg.uniform(0, 6)
        for j in range(m):
            t = j / (m - 1); th = np.linspace(-1.95, 1.95, n); r = .165 + .13 * t ** .9; fold = (.030 * np.sin(th * 7 + ph + 1.3 * t) + .012 * np.sin(th * 15 + ph * 2)) * t; L = .62 * coat * (1 - .16 * fbA(f32(th * 3 + ph), f32(th * 0), f32(th * 0 + seed), 4) * t)
            X = (r + fold) * np.sin(th) * 1.12 + wind[0] * t ** 1.6; Y = .04 - L * t + abs(wind[1]) * .35 * t ** 2; Z = -(r * .88 + fold) * np.cos(th) + wind[1] * t ** 1.6; V.append(P + np.stack([X, Y, Z], 1) @ frame(side, A([0, 1., 0]), nz(np.cross(side, (0, 1, 0)))).T)
        V = np.concatenate(V); i = np.arange(n * m).reshape(m, n); F = np.concatenate([np.stack([i[:-1, :-1], i[1:, :-1], i[:-1, 1:]], -1).reshape(-1, 3), np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3)]); sheet(o, V, F, "coat", n, m)
    # pack: frame, two cells, bedroll, valve wheel, hose to the helmet
    K = lambda x, y, z: W(x, y, -.165 + z)
    if pack:
        rbox(o, "gunb", (0, -.05, -.205), (.110, .165, .035), .010, T, C)
        o.hull(A([K(x * w, y, z) for x in (-1, 1) for w, y, z in ((.075, .115, -.055), (.118, .060, -.055), (.118, -.175, -.055), (.080, -.225, -.055), (.060, .095, -.120), (.098, .045, -.120), (.098, -.160, -.120), (.066, -.205, -.120))]), "shell")
        for q in range(9): y = .030 - q * .0215; rbox(o, "dsteel", (0, y, -.165 - .128), (.080, .0030, .020), .001, T, C); rbox(o, "heat", (0, y - .0108, -.165 - .1215), (.074, .0040, .002), 0, T, C)
        for x in (-.088, .088): rbox(o, "gunb", (x, -.060, -.165 - .130), (.008, .115, .022), .004, T, C)
        rbox(o, "gunb", (0, .062, -.165 - .126), (.060, .016, .016), .005, T, C); rbox(o, "mark", (0, -.185, -.165 - .120), (.045, .010, .004), .002, T, C)
        o.cyl(K(-.15, .155, -.05), K(.15, .155, -.05), .050, "coat", 20); [o.lathe([(.050, -.010), (.0535, -.008), (.0535, .008), (.050, .010)], K(x, .155, -.05), "strap", 20, axis=side) for x in (-.09, .09)]
        rbox(o, "cloth", (.135, -.10, -.215), (.028, .070, .045), .012, T, C); rbox(o, "cloth2", (-.135, -.07, -.215), (.026, .085, .045), .012, T, C); o.cyl(K(-.10, .10, -.03), K(-.118, .62, -.06), .0035, "rubber", 6)
    if helm:
        Rh = helmet(o, HD, look, res=hres, slit=slit, mark=markc); j = HD + Rh @ A([-.085, -.118, .100]); pack and hose(o, [j, j + Rh @ A([-.035, -.045, .010]), W(-.165, .085, .060), W(-.170, .150, -.05), K(-.100, .125, -.10)], .0115, n=46)
    s.add(o.merge(), pos, yaw=yaw, scale=scale); Y = rot("y", yaw); return lambda p: A(pos) + scale * Y @ A(p, float)
