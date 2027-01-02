"""THE BREACH. They come through the wall of the archive, lamps first."""
from kit2 import *
LOOK = {"style": "photoreal-pro", "levers": {"auto": .25, "bright": .85, "contrast": 1.3, "glow": .15, "lens": .10, "grade": "cold", "color": 1.05, "bumps": .9, "detail": .7}}
def build(s):
    s.smooth = True; mats(s, wet=.3); world(s, wet=0); gear(s, wet=.2); rg = np.random.default_rng(21); s.mat("beam", (0, 0, 0), e=(9000, 9500, 10500)); s.mat("tile", (.13, .125, .115), rough=.34, tex="flagstone", tscale=2.2); s.mat("paper", (.50, .46, .36), rough=.9, trans=.2); s.mat("shelf", (.10, .060, .035), rough=.6, tex="wood", tscale=.9); s.mat("book", (.14, .05, .03), rough=.7, tex="wear", tscale=.3); s.mat("book2", (.05, .07, .065), rough=.7, tex="wear", tscale=.3); s.mat("book3", (.19, .14, .07), rough=.7, tex="wear", tscale=.3)
    X, H, Z0, Z1 = 6.2, 7.4, -13.0, 7.0; s.quad((-X, 0, Z0), (X, 0, Z0), (X, 0, Z1), (-X, 0, Z1), "tile"); s.quad((-X, H, Z0), (X, H, Z0), (X, H, Z1), (-X, H, Z1), "stoneb"); s.quad((-X, 0, Z1), (X, 0, Z1), (X, H, Z1), (-X, H, Z1), "stoneb")
    for e in (-1, 1): s.quad((e * X, 0, Z0), (e * X, 0, Z1), (e * X, H, Z1), (e * X, H, Z0), "stoneb")
    # blown wall, laid in blocks; the hole follows a ragged oval
    hole = lambda x, y: np.hypot((x + .25) / 2.55, (y - 1.75) / 2.65) + .28 * (fbA(f32([x * 1.1]), f32([y * 1.1]), f32([3.]), 3)[0] - .5) * 2
    for j in range(int(H / .46) + 1):
        for i in range(-8, 9):
            x, y = i * .84 + .42 * (j % 2), .23 + j * .46; q = hole(x, y)
            if q > 1.12: s.box((x, y, Z0), (.4215, .231, .42), "stone" if rg.random() < .7 else "stoneb", rot("z", rg.normal(0, .25)), bev=.03)
            elif q > .93: chunk(s, rg, (x + rg.normal(0, .05), y, Z0 + rg.normal(0, .1)), .36, "stone", .6)
    # arches and book stacks down both sides, some toppled
    for z in (-10.2, -6.0, -1.8):
        for e in (-1, 1):
            s.box((e * 4.15, 2.3, z), (.34, 2.3, .34), "stone", bev=.05); s.box((e * 4.15, .22, z), (.46, .22, .46), "stone", bev=.05); s.box((e * 4.15, 4.68, z), (.48, .16, .48), "stone", bev=.05)
        t = np.linspace(0, np.pi, 17); [s.hull(A([(r * np.cos(a), 4.84 + (r - 1.95) * .95 * np.sin(a) if 0 else 4.84 + .52 * r * np.sin(a), z + g) for a in (p, q) for r in (3.78, 4.55) for g in (-.34, .34)]), "stone") for p, q in zip(t, t[1:])]
    def stack(x, y0, z, yaw, R=None, w=1.7, h=3.5):
        o = s.sub(); [o.box((g * w, h / 2, 0), (.05, h / 2, .22), "shelf", bev=.01) for g in (-1, 0, 1)]
        for k in range(8):
            y = .08 + k * h / 8; o.box((0, y, 0), (w, .025, .22), "shelf"); q = -w + .08
            while q < w - .1:
                b = rg.uniform(.018, .05); hh = rg.uniform(.24, .37); rg.random() < .82 and o.box((q + b, y + .025 + hh / 2, .04 + rg.uniform(-.03, .03)), (b * .92, hh / 2, .14), rg.choice(["book", "book2", "book3"]), rot("z", rg.normal(0, 3.5)), bev=.005); q += 2 * b
        s.add(o.merge(), (x, y0, z), R=rot("y", yaw) if R is None else R)
    for z in (-8.1, -3.9, .3): [stack(e * 5.6, 0, z, -e * 90) for e in (-1, 1)]
    for x, z, w, h, br in ((-15, -46, 9, 9.5, .4), (-25, -58, 11, 17, .2), (13.5, -50, 9, 12, .3), (24, -60, 11, 20, .2), (-6.5, -84, 7, 7.5, .6), (8, -88, 8, 9, .5)): tower(s, rg, x, z, w, 8, h, (0, 0, 1), broken=br, lit=.16, mn=2.4)
    blast(s, (-4.2, .8, -38), 2.6, 3)
    for i in range(300): a = rg.uniform(0, 6.283); r = 5.2 * rg.random() ** .6; x, z = np.clip(r * np.cos(a), -5.5, 5.5), -5.4 + 1.35 * r * np.sin(a); s.box((x, .03 + .05 * rg.random(), z), (.09, .018, .13), rg.choice(["book", "book2", "book3", "paper"]), rot("y", rg.uniform(0, 360)) @ rot("x", rg.normal(0, 9)), bev=.004)
    for i in range(95): p = A([rg.normal(-.2, 2.6), abs(rg.normal(1.6, 1.5)) + .1, rg.uniform(-11.5, -3.5)]); R = rot("y", rg.uniform(0, 360)) @ rot("x", rg.uniform(-80, 80)); w, h = .09, .125; s.quad(*[p + R @ A([a * w, .015 * a * a, b * h]) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], "paper")
    for i in range(130): a = rg.normal(0, .5); l = 9 * rg.random() ** 1.3; p = A([-.25 + np.sin(a) * l * .55, max(.05, 1.6 + rg.normal(0, 1.0) * (.5 + l * .18)), Z0 + .6 + l * np.cos(a)]); chunk(s, rg, p, .02 * 9 ** (rg.random() ** 2), "stone", .7)
    rubble(s, rg, (-.3, 0, Z0 + .9), 3.1, 300, (.05, .62), .55, mats=("stone", "stone", "stoneb"))
    # the squad
    def light(W, g, gd): R = aim(gd); p = A(g) + R @ A([-.043, .046, .405]); q, dd = W(p), nz(W(p + nz(gd)) - W(p)); s.lathe([(0, 0), (.011, 0)], q + dd * .022, "beam", 10, axis=dd); s.lathe([(.0205, .030), (.0205, .105), (.0225, .105), (.0225, .0)], q, "gun", 16, axis=dd)
    T = ((-.95, -5.2, 8, P_(CROUCH, gun=((-.085, 1.13, .40), (.10, -.10, 1))), 2, False), (1.05, -6.9, -16, P_(AIM, gun=((-.085, 1.40, .30), (-.25, -.10, 1))), 5, False), (-1.9, -8.6, 14, P_(WALK, gun=((-.10, 1.28, .30), (.30, -.10, 1))), 4, True), (.15, -10.3, 0, P_(SPRINT), 7, False), (-.5, -12.9, 0, WALK, 9, True))
    for x, z, yw, k, sd, po in [(a, b + (2.3 if b > -12 else 1.2), *r) for a, b, *r in T]: y0 = .30 * np.exp(-((z - Z0) / 1.1) ** 2); W = soldier(s, (x, y0, z), yw, seed=sd, res=.009, hres=.005, poncho=po, wind=(.05, .10), who=PEOPLE[{2: 5, 5: 1, 4: 2, 7: 3, 9: 6}[sd]], **{"zipper": True, **k}); light(W, *k["gun"])
    # somebody left in a hurry: table, chair, lamp, a red lantern still burning
    s.box((2.35, .78, -1.9), (.95, .035, .48), "shelf", rot("y", 18), bev=.01); [s.box(A([2.35, .38, -1.9]) + rot("y", 18) @ A([a * .86, 0, b * .40]), (.035, .38, .035), "shelf", rot("y", 18)) for a in (-1, 1) for b in (-1, 1)]; lantern(s, (1.95, .875, -1.72), "lantr", 1.9); [s.box(A([2.6, .83 + .045 * i, -2.0]), (.14, .021, .19), ("book", "book3", "book2")[i % 3], rot("y", 18 + 13 * i), bev=.004) for i in range(4)]; s.box((2.15, .822, -1.55), (.17, .004, .12), "paper", rot("y", 30)); s.box((2.5, .822, -1.5), (.15, .004, .11), "paper", rot("y", -8)); s.box((1.0, .24, -1.1), (.21, .025, .21), "shelf", rot("y", 40) @ rot("z", 78)); [s.cyl(A([1.0, .24, -1.1]) + rot("y", 40) @ rot("z", 78) @ A([a * .18, 0, b * .18]), A([1.0, .24, -1.1]) + rot("y", 40) @ rot("z", 78) @ A([a * .19, -.45, b * .19]), .016, "shelf", 8) for a in (-1, 1) for b in (-1, 1)]
    for x, z, sg in ((-1.6, -3.0, 1.0), (1.2, -6.4, .6), (-.4, .2, .7)): s.tube([(x - 1.8, H, z), (x - .6, H - sg * .9, z + .2), (x + .6, H - sg, z), (x + 1.9, H, z + .1)], .02, "void", 7)
    softbox(s, (-3.4, 3.6, 5.2), (-.2, 1.2, -4), 2.3, 1.7, (15, 16.2, 19))
    d = nz((.10, .36, -1)); E, D = eclipse(s, nz((-.030, .112, -1)), 4.6, hor=(.34, .27, .21), zen=(.05, .06, .08), corona=(2.6, 1.9, 1.15), power=1.0, clouds=.5, plumes=((-.24, .05, .5, .12, .9, 3), (.22, .045, .5, -.10, .9, 6)), fires=((-.24, .16, .05, (1.6, .45, .08)), (.2, .2, .05, (1.4, .4, .07))), fill=(.02, .025, .03)); E = E * .52; s.quad((-30, 0, -40), (30, 0, -40), (30, 0, Z0), (-30, 0, Z0), "stone"); softbox(s, (4.6, 2.9, -3.2), (-1, 1.3, -6), .25, .9, (17, 7.5, 2.4), "lampw")
    return dict(cam=(.30, .95, 1.7), tgt=(-.05, 1.72, -7), fov=43, env=E, sun=tuple(d), sunc=(15, 11.6, 8), sunr=.03, fog=.0095, fogc=(.97, .97, .97), fogg=.35, fogbox=(-X, 0, Z0 - 5, X, H, Z1), depth=6, clamp=6, focus_on=5.0)
