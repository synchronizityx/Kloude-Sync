"""THE RING. First person, second wave up the Avenue of Banners. The siege ring has reached the square."""
from kit2 import *
LOOK = {"style": "photoreal-pro", "levers": {"auto": .20, "bright": 1.12, "contrast": 1.3, "color": .95, "glow": .14, "lens": .035, "grade": "film", "bumps": .8, "detail": .6}}
def build(s):
    s.smooth = True; mats(s); world(s); gear(s); rg = np.random.default_rng(11); d = nz((.02, .315, -1)); E, D = eclipse(s, d, 6.6, hor=(.075, .072, .078), zen=(.010, .014, .022), corona=(1.7, 1.28, .82), power=.52, clouds=.55, plumes=((-.42, .09, .62, .22, .95, 1), (.36, .07, .55, .28, .9, 2), (.9, .2, .7, .2, .9, 4), (-1.0, .2, .6, .3, .9, 5)), fires=((-.42, .16, .045, (1.3, .36, .06)), (.40, .12, .035, (1.0, .28, .05))))
    G = lambda X, Z: (.10 * (fbA(f32(X * .5), f32(X * 0), f32(Z * .5), 4) - .5) - .0035 * np.abs(X) ** 1.1).astype(np.float32); terrain(s, G, -34, 34, -90, 8, 300, 420, "road")
    for e in (-1, 1): s.box((e * 8.6, .06, -40), (1.2, .16, 48), "stone", bev=.04)
    # the avenue, opening into a square
    z = -3.0
    for i, (w, h, br) in enumerate(((10, 25, .0), (11, 31, .2), (9, 17, .6))): tower(s, rg, -19.5, z - w / 2, 15, w - .4, h, (1, 0, 0), broken=br, lit=.09); z -= w
    z = -1.0
    for i, (w, h, br) in enumerate(((11, 29, .1), (10, 20, .6), (11, 33, .15))): tower(s, rg, 19.5, z - w / 2, 15, w - .4, h, (-1, 0, 0), broken=br, lit=.09); z -= w
    for x, zz, w, h in ((-37, -88, 15, 38), (38, -92, 17, 44), (-24, -118, 11, 27), (27, -122, 12, 30), (-54, -104, 16, 50), (56, -110, 18, 42)): tower(s, rg, x, zz, w, 12, h, (0, 0, 1), broken=.3, lit=.05, mn=3, fins=False)
    ringwar(s, (.5, -.4, -60), 16.0, 9, np.random.default_rng(5))
    for a, b, sg, n in (((-12, 15, -12), (12, 18, -15), 1.9, 4), ((-12, 20, -22), (12, 15, -20), 2.4, 4), ((-12, 9, -30), (12, 12, -31), 1.7, 4), ((-12, 10.5, -7), (12, 23, -11), 1.5, 2)): cable(s, a, b, sg, .028, "void", n, rg, 2.3)
    # street fight
    Gs = lambda x, z: float(at(G, x, z)); crawler(s, (5.3, .02, -15.5), 196, tilt=-4); rubble(s, rg, (-5.8, 0, -11), 3.6, 210, (.05, .75), 1.1, bars=16, G=Gs); rubble(s, rg, (6.6, 0, -24), 4.2, 190, (.06, .9), 1.5, bars=10, G=Gs); rubble(s, rg, (-3, 0, -30), 5, 150, (.06, .8), .8, bars=8, G=Gs); rubble(s, rg, (0, 0, -16), 11, 420, (.02, .16), .0, G=Gs); rubble(s, rg, (2.0, 0, -5.5), 4, 110, (.012, .07), 0, G=Gs)
    for x, zz, y, k in ((-2.35, -5.6, 148, SPRINT), (-.75, -9.2, 178, AIM), (-3.9, -11.0, 176, KNEEL), (.55, -14, 212, SPRINT2), (3.3, -13.0, 180, P_(AIM, lamp=True)), (-2.2, -18, 150, SPRINT)): soldier(s, (x, Gs(x, zz), zz), y, seed=int(abs(zz)), wind=(.10, -.06), res=.010 if zz > -10 else .014, **k)
    muzzle(s, (-.72, 1.42, -10.5), (0, 0, -1), .24, 3); softbox(s, (4, 8.5, 9), (0, 0, -6), 5, 3, (2.9, 3.3, 4.0)); softbox(s, (-1.5, 2.9, 2.1), (-.12, 1.45, .35), .45, .40, (15, 16.5, 20), "handl")
    for x, zz in ((-3.2, -39), (1.4, -41), (3.9, -38), (-.6, -44), (6.2, -42), (-6.1, -43)): enemy(s, (x, Gs(x, zz), zz), rg.uniform(-12, 12), rg, coat=0, **(AIM if rg.random() < .6 else RUN))
    blast(s, (-8.4, 1.5, -37), 3.0, 2); blast(s, (7.8, 1.0, -46), 2.4, 5)
    for a, b in (((-3.1, 1.5, -38), (-.75, 2.05, -4)), ((1.5, 1.5, -40), (1.15, 1.75, -7)), ((4, 1.6, -37), (3.6, 2.3, -9))): a, b = A(a, float), A(b, float); [s.tube([a + (b - a) * t, a + (b - a) * (t + .055)], .014, "tracr", 6) for t in (rg.uniform(.15, .4), rg.uniform(.6, .9))]
    for a, b in (((-.72, 1.42, -10.8), (1.6, 2.2, -42)), ((-3.8, 1.0, -11.9), (-3.0, 1.6, -40))): a, b = A(a, float), A(b, float); [s.tube([a + (b - a) * t, a + (b - a) * (t + .07)], .013, "tracer", 6) for t in (.16, .5)]
    sparks(s, rg, (-7.5, 3.4, -35), 130, (2.2, 2.0, 1.5), (.3, 1, .2), (.014, .035), (.05, .4)); sparks(s, rg, (-.5, 2.2, -6), 70, (3.5, 1.2, 2.5), (.5, .5, .2), (.0018, .005), (.01, .05))
    cam, tgt = A([.05, 1.60, .9]), A([-.25, 4.9, -18]); firstperson(s, cam, tgt); rainfall(s, rg, cam, tgt, 1500, 1.6, 22, 54, r=.0006, L=.20)
    return dict(cam=tuple(cam), tgt=tuple(tgt), fov=54, env=E, sun=tuple(d), sunc=(9, 7.4, 5.4), sunr=.07, fog=.0042, fogc=(.96, .96, .97), fogg=.45, fogbox=(-50, -2, -110, 50, 60, 8), depth=5, clamp=5, focus_on=3.2)
