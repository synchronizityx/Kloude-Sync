"""Poses, first-person arms, vehicles and the dropship."""
from soldier import *

AIM = dict(pelvis=(0, .93, -.02), chest=(.01, 1.35, .05), twist=-28, lf=(.17, 0, .22), rf=(-.16, 0, -.22), gun=((-.085, 1.40, .30), (.02, -.03, 1)), look=(-.02, -.04, 1))
WALK = dict(pelvis=(0, .93, 0), chest=(0, 1.345, .07), twist=-18, lf=(.11, 0, .34), rf=(-.12, .05, -.34), gun=((-.10, 1.22, .28), (.16, -.30, 1)), look=(.05, -.05, 1))
RUN = dict(pelvis=(0, .90, 0), chest=(0, 1.29, .19), twist=-14, lf=(.10, .02, .46), rf=(-.10, .30, -.46), gun=((-.10, 1.12, .40), (.42, -.10, 1)), look=(0, -.02, 1))
# sprinting at us: lead knee driving up, back leg long and pushing off its toes, rifle held across the chest in both hands
SPRINT = dict(pelvis=(0, .93, .02), chest=(0, 1.325, .19), twist=10, lf=(.10, .30, .40), rf=(-.10, .035, -.46), lkp=(.05, .45, 1), rkp=(-.05, 0, 1), ltoe=(0, -.18, 1), rtoe=(0, -.75, .75), gun=((-.155, 1.095, .355), (.80, .56, .12)), look=(0, .02, 1), poles=((1, -.55, .15), (-1, -.5, .05)), zipper=True)
SPRINT2 = dict(pelvis=(0, .92, .02), chest=(0, 1.31, .20), twist=-12, lf=(.10, .035, -.46), rf=(-.10, .32, .38), lkp=(.05, 0, 1), rkp=(-.05, .45, 1), ltoe=(0, -.75, .75), rtoe=(0, -.15, 1), gun=((-.165, 1.055, .36), (.86, .42, .20)), look=(0, .03, 1), poles=((1, -.5, .15), (-1, -.5, .05)), zipper=True)
CROUCH = dict(pelvis=(0, .70, -.05), chest=(0, 1.08, .14), twist=-24, lf=(.16, 0, .30), rf=(-.16, 0, -.26), gun=((-.085, 1.13, .40), (0, -.02, 1)), look=(0, -.03, 1))
KNEEL = dict(pelvis=(0, .50, -.06), chest=(0, .90, .03), twist=-26, lf=(.16, 0, .36), rf=(-.14, .02, -.42), rkp=(0, -1, .55), gun=((-.085, .955, .30), (.0, .0, 1)), look=(0, -.02, 1))


def P_(base, **k): return {**base, **k}


def enemy(s, pos, yaw, rg, **k):
    """The other side: the same people, the same cold, a red lamp."""
    soldier(s, pos, yaw, foe=True, res=.016, hres=.010, seed=int(rg.integers(1, 99)), **k)


def glove(o, W, F, K, res=.0035, right=False):
    """A hand closed round something. W wrist, F list of 4 finger paths, K thumb path, knuckle ridge from the first points."""
    pr = [(W, np.mean([f[0] for f in F], 0) * .55 + A(W) * .45, .031, .030, .02)]
    for f in F: pr.append((A(W) * .35 + A(f[0]) * .65, f[0], .0175, .0155, .014)); pr += [(a, b, .0135 - .0011 * i, .0128 - .0011 * i, .004) for i, (a, b) in enumerate(zip(f, f[1:]))]
    pr.append((A(W) * .7 + A(K[0]) * .3, K[0], .022, .019, .016)); pr += [(a, b, .0158 - .0012 * i, .0145 - .0012 * i, .005) for i, (a, b) in enumerate(zip(K, K[1:]))]
    limbs(o, pr, "leath", res=res, wob=.0016, R=np.eye(3))


def firstperson(s, cam, tgt, grip=(.135, -.185, -.345), d=(-.085, .050, -1), lamp=False, flash=False):
    """Arms and rifle seen by the person holding them, built in camera space."""
    w = nz(A(tgt, float) - cam); u = nz(np.cross(w, (0, 1, 0))); v = np.cross(u, w); o = s.sub(); g = A(grip); R = aim(d, roll=3); G = lambda x, y, z: g + R @ A([x, y, z], float)   # rifle axes: x is to the left here
    rifle(o, g, R, lamp=lamp, sight=False)
    # left hand under the shroud, fingers coming up round the far side
    Wl = G(.052, -.098, .205); F = []
    for i in range(4): z = .262 + i * .0235; F.append([G(.030, -.062, z - .004), G(-.008, -.064, z), G(-.040, -.044, z + .001), G(-.0470, -.006, z), G(-.0440, .034, z), G(-.0290, .066, z + .002)])
    glove(o, Wl, F, [G(.050, -.050, .268), G(.050, -.016, .300), G(.041, .018, .325)])
    for i in range(4): z = .262 + i * .0235; rbox(o, "vestb", (0, 0, 0), (.0095, .0040, .0115), .002, R @ rot("z", 32), G(.036, -.074, z - .006))
    E1 = A([-.30, -.47, -.22]); dv = nz(Wl - E1)
    def sleeve(a, b, r0, r1, m, n=34, seed=0): t = np.linspace(0, 1, n); q = A([A(a) * (1 - x) + A(b) * x for x in t]); rr = r0 + (r1 - r0) * t + .0038 * np.sin(t * 46 + seed) * np.sin(t * 9 + 1) + .0022 * np.sin(t * 91 + seed); o.tube(q, rr, m, 30)
    def cuff(a, dv, L, r, hint): Q = along(a, A(a) + dv, hint); plate(o, "vestb", (0, 0, 0), (r, L * 1.7, r), .0075, [((0, 0, -1), .006), ((0, 1, 0), L), ((0, -1, 0), L)], R=Q, pos=a, res=.0045); plate(o, "leath", (0, 0, 0), (r * 1.06, L * .8, r * 1.06), .0050, [((0, 0, -1), -.018), ((0, 1, 0), L * .42), ((0, -1, 0), L * .42)], R=Q, pos=A(a) + dv * L * .1, res=.0045); z = Q[:, 2]; [bolt(o, A(a) + dv * l + z * (r + .009), z, .0045, "brass") for l in (-L * .72, L * .78)]; o.box(A(a) - dv * L * .62 + z * (r + .002), (.014, .012, .004), "brass", Q, bev=.002)
    def straps(a, dv, ls, r, hint): x, y, z = along(a, A(a) + dv, hint).T; [o.tube([A(a) + dv * (l + e) + x * r * np.cos(t) + z * r * np.sin(t) for t in np.linspace(0, 2 * np.pi, 30)], .0048, "strap", 7, cap=False) for l in ls for e in (-.005, .004)]
    sleeve(E1, Wl - dv * .012, .060, .036, "jacket", seed=1); o.tube([Wl - dv * .040, Wl - dv * .006], [.0375, .0385], "scarf", 26); straps(Wl, dv, (-.024, -.215), .0405, (0, 1, .2)); cuff(Wl - dv * .125, dv, .078, .052, (-.25, .9, .35))
    # right hand on the grip
    Rg = rot("x", 17); H = lambda x, y, z: G(0, 0, 0) + R @ (Rg @ A([x, y, z], float) + A([0, 0, -.045])); Wr = H(-.012, -.040, -.078); F = []
    for i in range(1, 4): y = -.030 - i * .0205; F.append([H(-.020, y, -.030), H(-.029, y, .010), H(-.016, y, .036), H(.010, y, .036), H(.024, y, .018)])
    F.insert(0, [H(-.022, -.030, -.030), H(-.031, -.016, .010), G(-.033, .002, .010), G(-.031, .004, .040)]); glove(o, Wr, F, [H(.018, -.014, -.040), H(.027, -.004, -.006), G(.030, .004, -.010)])
    for i in range(4): rbox(o, "vestb", (0, 0, 0), (.0038, .0088, .0110), .002, R @ Rg, H(-.032, -.030 - i * .0205, -.022))
    E2 = A([.36, -.44, .06]); dv = nz(Wr - E2); sleeve(E2, Wr - dv * .01, .062, .037, "jacket", seed=4); o.tube([Wr - dv * .036, Wr - dv * .002], [.038, .039], "scarf", 26); straps(Wr, dv, (-.020,), .041, (0, 1, .2)); cuff(Wr - dv * .12, dv, .075, .053, (.3, .9, .2))
    if flash: muzzle(o, G(0, .036, .69), R[:, 2], .10)
    s.add(o.merge(), cam, R=frame(u, v, -w)); return lambda *p: A(cam) + frame(u, v, -w) @ G(*p)


def muzzle(s, p, d, r=.12, seed=1):
    """A short star of light at the end of a barrel."""
    rg = np.random.default_rng(seed); d = nz(d); u = nz(np.cross(d, (0, 1, 0))); v = np.cross(u, d)
    for i in range(9): a = rg.uniform(0, 6.283); k = d * rg.uniform(.3, 1.6) + (u * np.cos(a) + v * np.sin(a)) * rg.uniform(.35, 1.0); l = r * rg.uniform(.5, 1.25); s.tube([A(p), A(p) + k * l * .4, A(p) + k * l], [r * .10, r * .13, r * .01], "flash", 7, cap=False)
    ball(s, p, r * .22, "flash", 10)


def crawler(s, pos, yaw=0, rg=None, tilt=0, lod=1, lamps=True):
    """Troop crawler: a wedge hull on six drum wheels."""
    rg = rg or np.random.default_rng(2); o = s.sub(); sec = lambda w, t, b: [(w * .78, b), (w, b + .42), (w * .80, t - .1), (w * .62, t), (-w * .62, t), (-w * .80, t - .1), (-w, b + .42), (-w * .78, b)]
    loft(o, [(-3.0, sec(1.25, 1.75, .75)), (-1.2, sec(1.42, 2.35, .62)), (1.0, sec(1.42, 2.35, .62)), (2.3, sec(1.30, 1.70, .70)), (3.2, sec(1.05, 1.15, .82))], rg, cap=("hulln", "hulln"), mats=("hullm", "hullm", "hulln", "hullp"), base="hulln", mn=.55, th=.045, gap=.012, detail=.35)
    for z in (-2.1, .05, 2.15):
        for e in (-1, 1): o.lathe([(0, .10), (.20, .12), (.24, .05), (.46, .03), (.62, .10), (.66, .02), (.66, -.34), (.60, -.38)], (e * 1.50, .66, z), "tread", 30, axis=(e, 0, 0)); [o.box(A([e * 1.34, .66 + .67 * np.sin(a), z + .67 * np.cos(a)]), (.18, .028, .045), "tread", rot("x", -np.degrees(a)), bev=.008) for a in np.linspace(0, 2 * np.pi, 22, endpoint=False)]; o.lathe([(0, .16), (.10, .16), (.13, .10)], (e * 1.50, .66, z), "rustm", 16, axis=(e, 0, 0))
    o.lathe([(0, .46), (.38, .44), (.62, .20), (.70, 0), (.70, -.1)], (0, 2.36, -.2), "hullm", 28); o.cyl((.0, 2.56, .2), (.0, 2.72, 2.1), [.09, .065], "tread", 14); o.cyl((.16, 2.54, .2), (.16, 2.68, 1.7), [.06, .05], "tread", 12)
    if lamps: [(o.lathe([(0, 0), (.11, 0)], (e * .72, 1.34, 2.92), "win", 16, axis=(0, .2, 1)), o.lathe([(.12, .03), (.15, .02), (.15, -.1)], (e * .72, 1.34, 2.92), "hulln", 16, axis=(0, .2, 1))) for e in (-1, 1)]
    for i in range(6): o.cyl((-1.2 + .1 * i, 2.36, -2.1 + .25 * i), (.9, 2.40 + .03 * i, -2.0 + .24 * i), .05, "coat", 8)
    o.cyl((-.9, 2.3, -1.1), (-.95, 4.3, -1.3), .012, "tread", 5); s.add(o.merge(), pos, R=rot("y", yaw) @ rot("z", tilt))


def dropship(s, pos, R=None, rg=None, ramp=True, scale=1.0, lamps=True, glow="engine"):
    """Ring-wing lander: a blunt keel hull slung between two great hoops that hold it up. Nose and ramp toward +z."""
    rg = rg or np.random.default_rng(7); o = s.sub(); "engine" in s.names or s.mat("engine", (0, 0, 0), e=(38, 62, 84)); "inner" in s.names or s.mat("inner", (0, 0, 0), e=(20, 6, 1.6))
    sec = lambda w, t, b, c=.5: [(w, b + c), (w, t - c * 1.4), (w - c * 1.5, t), (-w + c * 1.5, t), (-w, t - c * 1.4), (-w, b + c), (-w + c, b), (w - c, b)]
    loft(o, [(-6.4, sec(1.1, 2.4, .9, .35)), (-4.6, sec(2.1, 3.1, .25)), (-1.0, sec(2.5, 3.6, 0)), (3.2, sec(2.5, 3.5, 0)), (4.8, sec(2.2, 3.1, .15))], rg, cap=("hulln", None), mats=("hullm", "hullm", "hulln", "hullm", "hullp"), base="hulln", mn=.75, th=.07, gap=.018, detail=.40)
    loft(o, [(4.8, [(x, max(y, 2.35)) for x, y in sec(2.2, 3.1, 2.3, .2)]), (6.3, [(x * .74, 2.35 + (max(y, 2.35) - 2.35) * .35 + .05) for x, y in sec(2.2, 3.1, 2.3, .2)])], rg, cap=(None, "hulln"), mats=("hullm", "hulln"), base="hulln", mn=.5, th=.05, detail=.2)
    for x in np.linspace(-1.25, 1.25, 6): o.hull(A([(x + g * .17, y, z) for g in (-1, 1) for y, z in ((2.72, 5.9), (2.92, 5.35), (2.66, 5.9), (2.86, 5.35))]) + [0, .03, .03], "winc")
    # hold, open at the front
    for x in (-1, 1): o.quad((x * 2.05, .2, 4.78), (x * 2.05, 2.3, 4.78), (x * 2.05, 2.3, -2), (x * 2.05, .2, -2), "hulln"); [o.box((x * 1.98, 1.25, z), (.05, 1.05, .08), "hullm") for z in np.arange(-1.5, 4.7, .9)]; [o.box((x * 1.9, 2.1, z), (.03, .03, .32), "inner") for z in np.arange(-1.0, 4.6, 1.1)]
    o.quad((-2.05, .22, 4.78), (2.05, .22, 4.78), (2.05, .22, -2), (-2.05, .22, -2), "tread"); o.quad((-2.05, 2.3, 4.78), (2.05, 2.3, 4.78), (2.05, 2.3, -2), (-2.05, 2.3, -2), "hulln"); o.quad((-2.05, .2, -2), (2.05, .2, -2), (2.05, 2.3, -2), (-2.05, 2.3, -2), "hullm")
    if ramp:
        o.hull(A([(x, y + d, z) for x in (-1.9, 1.9) for d in (0, -.12) for y, z in ((.2, 4.7), (-1.15, 7.9))]), "tread"); [o.box((0, .2 - 1.35 * t + .03, 4.7 + 3.2 * t), (1.8, .03, .04), "hullm", rot("x", 23)) for t in np.linspace(.06, .96, 12)]; [o.cyl((x * 1.95, 1.9, 4.75), (x * 1.9, -.55, 6.5), .045, "steel", 8) for x in (-1, 1)]
    # hoops
    for e in (-1, 1):
        c = A([e * 5.3, 2.2, -.9]); Rr, t_ = 2.55, .46; n = 60; a = np.linspace(0, 2 * np.pi, n + 1)
        for p, q in zip(a, a[1:]):
            f = lambda g, r, y: c + A([r * np.cos(g), y, r * np.sin(g)]); o.hull(A([f(g, r, y) for g in (p + .004, q - .004) for r, y in ((Rr - t_ * .6, -.30), (Rr - t_ * .6, .22), (Rr - .05, .48), (Rr + t_ * .7, .30), (Rr + t_, -.10), (Rr + t_ * .5, -.45), (Rr - t_ * .2, -.46))]), "hullm" if int(p * 6) % 3 else "hulln")
        for p, q in zip(a[::1], a[1::1]): o.hull(A([c + A([r * np.cos(g), y, r * np.sin(g)]) for g in (p, q) for r in (Rr - .12, Rr + .10) for y in (-.49, -.47)]), glow)
        for k in range(5): g = k * 2 * np.pi / 5 + .3; o.hull(A([c + rot("y", -np.degrees(g)) @ A([x, y, z]) for x, w in ((.3, .20), (Rr - .2, .34)) for y, z in ((.06, -w), (.14, w), (-.02, -w), (.05, w))]), "tread")
        o.lathe([(0, .55), (.28, .50), (.44, .15), (.42, -.35), (0, -.55)], c, "hulln", 26); o.hull(A([(e * x, y, z) for x, h, w in ((2.3, .42, 1.5), (3.1, .24, 1.0)) for y in (2.2 - h, 2.2 + h) for z in (-.9 - w, -.9 + w)]), "hullm")
        o.lathe([(0, 0), (.15, 0)], (e * (5.3 + Rr + t_ + .02), 2.15, -.9), "warn", 14, axis=(e, 0, 0))
    for x in (-.9, .9): o.lathe([(.5, 0), (.62, -.1), (.66, .5), (.52, .9), (.48, .5), (.44, 0)], (x * .62, 1.75, -6.5), "tread", 26, axis=(0, 0, -1)); o.lathe([(0, 0), (.44, 0)], (x * .62, 1.75, -6.55), glow, 22, axis=(0, 0, -1))
    o.cyl((0, .1, 2.6), (0, -.35, 2.6), .30, "hulln", 18); o.cyl((.0, -.32, 2.7), (.0, -.45, 4.6), [.09, .07], "tread", 12)
    if lamps: [(o.lathe([(0, 0), (.17, 0)], (e * 1.75, .45, 4.95), "search", 16, axis=(0, -.35, 1)), o.lathe([(.18, .12), (.23, .12), (.23, -.2)], (e * 1.75, .45, 4.93), "hulln", 16, axis=(0, -.35, 1))) for e in (-1, 1)]
    for y, x in ((3.6, .7), (3.6, -.9)): o.cyl((x, y - .2, -1.2), (x * 1.1, y + 1.5, -1.9), .018, "tread", 5)
    s.add(o.merge(), pos, R=R, scale=scale)


def softbox(s, c, tgt, w, h, e, name="fillbox"):
    """A big soft light outside the frame."""
    s.mat(name, (0, 0, 0), e=e); c = A(c, float); z = nz(A(tgt, float) - c); x = nz(np.cross((0, 1, 0), z)); y = np.cross(z, x); s.quad(c - x * w - y * h, c + x * w - y * h, c + x * w + y * h, c - x * w + y * h, name)


def beads(s, parts, rg, n, mat="bead", r=(.0006, .0022), up=.15, near=None, rad=.5):
    """Rain standing on a surface: small domes of water on the upward faces of finished parts."""
    t = np.concatenate([q.reshape(-1, 3, 3) for q in parts]); nn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); a = np.linalg.norm(nn, axis=1); nn /= a[:, None] + 1e-12; c = t.mean(1); ok = (nn[:, 1] > up) & (a > 0)
    if near is not None: ok &= np.linalg.norm(c - A(near), axis=1) < rad
    i = np.flatnonzero(ok); i = rg.choice(i, n, p=a[i] / a[i].sum())
    for k in i: w = rg.dirichlet((1, 1, 1)); p = w @ t[k]; q = r[0] * (r[1] / r[0]) ** (rg.random() ** 1.6); ball(s, p + nn[k] * q * .25, (q, q * rg.uniform(.9, 1.3), q), mat, 8)
