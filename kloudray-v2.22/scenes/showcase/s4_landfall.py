"""LANDFALL. The hoop-ships come in low over black water and the first boots hit the beach."""
from kit2 import *
LOOK = {"style": "photoreal-pro", "levers": {"auto": .2, "bright": 1.0, "contrast": 1.28, "glow": .15, "lens": .05, "grade": "cold", "color": 1.05, "bumps": .9, "detail": .7}}
def build(s):
    s.smooth = True; mats(s); world(s); gear(s, wet=1.0); rg = np.random.default_rng(31); d = nz((-.20, .165, -1))
    E, D = eclipse(s, d, 7.0, hor=(.085, .092, .105), zen=(.010, .015, .024), corona=(1.8, 1.45, 1.0), power=.55, clouds=.6, seed=7, plumes=((.55, .10, .5, .25, .9, 2), (.85, .14, .55, .3, .9, 4)), fires=((.55, .12, .035, (1.1, .32, .06)), (.85, .14, .03, (.9, .25, .05))), fill=(.10, .125, .16))
    s.mat("sea", (.016, .024, .030), rough=.13, f0=.035); s.mat("foam", (.50, .53, .55), rough=.85); s.mat("sand", (.060, .056, .054), rough=.55, tex="dirt", tscale=1.3, tbump=1.1); s.mat("wets", (.030, .029, .030), rough=.16, f0=.045, tex="dirt", tscale=1.3, tbump=.35); s.mat("spray", (.62, .66, .70), rough=.9, trans=.45)
    shore = lambda X: -3.4 + .9 * np.sin(X * .21 + .6) + .4 * np.sin(X * .63)
    def G(X, Z): t = Z - shore(X); return (np.where(t > 0, .045 * t + .0016 * t * t, .11 * t) + .10 * (fbA(f32(X * .7), f32(X * 0), f32(Z * .7), 4) - .5) + .03 * (fbA(f32(X * 4), f32(X * 0 + 3), f32(Z * 4), 3) - .5)).astype(np.float32)
    terrain(s, G, -40, 40, -14, 12, 620, 240, "sand", pick=lambda x, y, z, k: ((y < .10 + .05 * np.sin(x * .8)).astype(int), ["sand", "wets"]))
    def S(X, Z):
        t = np.clip((shore(X) - Z) / 7, 0, 1); a = .10 + .42 * t; h = a * (np.sin(Z * .95 + .35 * X * .3 + 2.5 * fbA(f32(X * .10), f32(X * 0), f32(Z * .10), 3)) * .45 + (fbA(f32(X * .55), f32(X * 0 + 9), f32(Z * 1.1), 5) - .5) * 1.1) + .05 * (fbA(f32(X * 2.5), f32(X * 0 + 5), f32(Z * 3.5), 3) - .5); return (h * .8 - .02).astype(np.float32)
    terrain(s, S, -150, 150, -190, -15.95, 420, 700, "sea")
    lace = lambda x, z: (1 - np.abs(fbA(f32(x * 1.1), f32(x * 0 + 2), f32(z * 1.7), 5) * 2 - 1)) ** 2.0 * .75 + .35 * fbA(f32(x * 5), f32(x * 0 + 4), f32(z * 6), 3)
    terrain(s, S, -27, 27, -16, -2.0, 1150, 330, "sea", pick=lambda x, y, z, k: ((lace(x, z) > .70 + .016 * np.abs(z - shore(x) + 1.1) ** 1.3 - .25 * np.exp(-((z - shore(x) + .25) / .28) ** 2)).astype(int), ["sea", "foam"]))
    # ships
    def spin(o, r, n=90):   # water thrown outward under a hoop
        for i in range(n * 4): a = rg.uniform(0, 6.283); q = r * rg.uniform(.75, 2.2); u = A([np.cos(a), 0, np.sin(a)]); h = .9 * rg.random() ** 2.2 * (1.3 - .35 * q / r); k = .006 + .030 * rg.random() ** 3; ball(s, u * q + o + [0, h, 0], (k, k * rg.uniform(.7, 1.6), k), "spray", 6)
    R1 = rot("y", 14) @ rot("x", 4) @ rot("z", -3); p1 = A([4.6, 2.15, -15.5]); dropship(s, p1, R1, np.random.default_rng(7)); [spin(A((p1 + R1 @ A([e * 5.3, 0, -.9])) * [1, 0, 1]), 2.6, 230) for e in (-1, 1)]
    dropship(s, (-17, 8.5, -42), rot("y", 24) @ rot("z", 9), np.random.default_rng(8), ramp=False); dropship(s, (17, 12.5, -66), rot("y", -6) @ rot("z", -7), np.random.default_rng(9), ramp=False); dropship(s, (-34, 20, -105), rot("y", 16), np.random.default_rng(10), ramp=False); dropship(s, (3, 24, -130), rot("y", 2), np.random.default_rng(11), ramp=False)
    # stone jacks on the beach
    for x, z, k in ((-5.6, -1.4, 1.0), (-9.5, -3.6, 1.15), (8.8, -2.2, 1.1), (-3.6, -7.4, 1.0), (12.5, -5.5, 1.1), (-14, -1.5, 1.2), (2.9, 2.6, .8)):
        R = rot("y", rg.uniform(0, 360)) @ rot("x", rg.uniform(20, 50)); y = float(at(G, x, z)) + .55 * k
        for v in np.vstack([np.eye(3), ]): u = nz(v); q = nz(np.cross(u, (.3, 1, .2))); w = np.cross(u, q); s.hull(A([A([x, y, z]) + R @ ((u * a * 1.15 + q * b * c + w * e * c) * k) for a, c in ((-1, .13), (1, .13), (0, .21)) for b in (-1, 1) for e in (-1, 1)]), "stone")
    # first wave
    def splash(x, z, n=46, h=.55):
        for i in range(n * 6): a = rg.uniform(0, 6.283); l = rg.random() ** .7; q = .14 + .42 * l; k = .0035 + .012 * rg.random() ** 3; ball(s, (x + q * np.cos(a), .03 + h * 1.5 * l * (1.15 - l) * rg.uniform(.5, 1.6), z + q * np.sin(a)), (k, k * rg.uniform(.8, 1.9), k), "spray", 6)
    for x, z, yw, k, sd, po in ((-1.75, 1.05, 44, P_(SPRINT, look=(-.42, .03, 1)), 2, False), (1.05, -2.5, 36, P_(SPRINT2, look=(-.35, .03, 1)), 5, False), (-3.2, -4.0, 14, P_(AIM, gun=((-.085, 1.40, .30), (-.10, 0, 1))), 4, False), (-.5, -6.0, 34, SPRINT, 7, False), (2.6, -7.4, -4, WALK, 9, True), (5.9, -5.0, -12, P_(CROUCH), 8, False), (1.2, -9.6, 36, SPRINT2, 12, False), (-5.8, -2.6, 16, KNEEL, 14, False)):
        y = float(at(G, x, z)); y = max(y, -.38); soldier(s, (x, y, z), yw, seed=sd, res=.008 if z > -3 else .012, hres=.0045 if z > -3 else .008, poncho=po, wind=(.16, -.10), who=PEOPLE[{2: 1, 5: 5, 4: 3, 7: 2, 9: 0, 8: 4, 12: 6, 14: 3}[sd]], **k)
        if z < -3.2: splash(x + .1, z + .35), splash(x - .12, z - .3, 30)
    for i, (x, z) in enumerate(((3.9, -11.4), (4.6, -12.2))): soldier(s, tuple(p1 + R1 @ A([.7 - 1.5 * i, -.75 + .55 * i, 7.0 - 1.4 * i])), 14, seed=20 + i, res=.014, hres=.009, who=PEOPLE[4 + i], **(WALK if i else SPRINT))
    for c, r, q in (((-10.5, .9, -13), 1.5, 3), ((21, .4, -27), 2.3, 6), ((-26, .6, -48), 2.4, 8)):
        blast(s, c, r * .62, q, res=.07)
        for i in range(2600): a = rg.normal(0, .30); b = rg.uniform(0, 6.283); l = r * 2.7 * rg.random() ** .55; f = l / (r * 2.7); u = A([np.sin(a) * np.cos(b), np.cos(a), np.sin(a) * np.sin(b)]); k = r * (.008 + .052 * rg.random() ** 3 * (1.15 - f)); ball(s, A([c[0], 0, c[2]]) + u * l * [1 + .5 * f, 1, 1 + .5 * f], (k, k * rg.uniform(.8, 1.5), k), "spray", 6)
    for a, b in (((-8, 3.2, 14), (4.0, 4.5, -20)), ((9, 2.6, 14), (-9, 7.0, -40)), ((3, 2.2, 14), (1.6, 2.3, -16))): a, b = A(a, float), A(b, float); [s.tube([a + (b - a) * t, a + (b - a) * (t + .05)], .016, "tracr", 6) for t in (.34, .62, .80)]
    ringwar(s, (56, -1.5, -150), 19, -24, np.random.default_rng(6))
    softbox(s, (-5, 6, 11), (0, .8, -2), 4, 2.2, (7.5, 8.2, 9.4)); softbox(s, (9, 2.5, 7), (1, 1, -2), 1.2, 1.2, (5.0, 2.3, .9), "warmb")
    cam, tgt = A([-.35, .78, 4.3]), A([.35, 1.95, -8]); rainfall(s, rg, cam, tgt, 1100, 1.5, 18, 48, r=.0006, L=.16, slant=(-.25, -1, .1))
    for i in range(46): p = cam + A([rg.uniform(-1.4, 1.4), rg.uniform(-.5, .9), -rg.uniform(.9, 2.6)]); ball(s, p, rg.uniform(.0012, .0042), "spray", 6)
    return dict(cam=tuple(cam), tgt=tuple(tgt), fov=50, env=E, sun=tuple(d), sunc=(11, 9.4, 7.4), sunr=.06, fog=.0048, fogc=(.96, .97, .98), fogg=.45, fogbox=(-90, -1, -190, 90, 60, 12), depth=5, clamp=6, focus_on=5.5)
