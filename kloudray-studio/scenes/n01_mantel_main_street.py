"""SANTA TEST. Main Street on the mantelpiece: porcelain shops, a bandstand and a skating mirror, tree lights beyond."""
from kloudray2 import *

LOOK = {"style": "santa"}


def build(s):
    s.smooth = True; rg = np.random.default_rng(4); B = yule_mats(s); M = s.mat; A = np.array
    M("raw_mantel", (.19, .085, .04), (.26, .12, .055), rough=.35, scale=3, coat=.3); M("raw_wall", (.16, .07, .065), rough=.9); M("candle", (.90, .82, .66), rough=.5, sss=.03); M("flame", (0, 0, 0), e=(90, 42, 9))
    s.box((0, -.16, -.2), (9, .14, 2.6), "raw_mantel", bev=.04); s.quad((-14, -3, -9), (14, -3, -9), (14, 12, -9), (-14, 12, -9), "raw_wall")
    px, pz = .55, .95
    def H(X, Z):
        b = .10 * (fbA((X * 1.1).astype(np.float32), X * 0, (Z * 1.1).astype(np.float32), 3) - .5) + .34 * np.clip((-Z - .25) / 1.7, 0, 1) ** 1.2 + .05; e = np.clip((np.abs(X) - 5.6) / .7, 0, 1) + np.clip((Z - 1.9) / .35, 0, 1); d = np.sqrt(((X - px) / 1.15) ** 2 + ((Z - pz) / .60) ** 2); return (b * np.clip((d - .92) / .28, 0, 1) - .012 - .25 * e ** 1.5).astype(np.float32)
    snowfield(s, H, -6.6, 6.6, -2.4, 2.4, 420); a = np.linspace(0, 6.2832, 49); s.mesh([(px + 1.34 * np.cos(q), .020, pz + .70 * np.sin(q)) for q in a] + [(px, .020, pz)], [[i, i + 1, 49] for i in range(48)], "raw_ice")
    gy = lambda x, z: at(H, x, z)
    K = dict(trim="white", glass="win", step="stone", plinth="stone", dark="winr", lit=.8, over=.12, rows=6, wsize=(.095, .14))
    S = [(-4.55, -1.15, "brick", "slate", .58, .48, 1.05, .78, "x", dict(chimney="brick", dormer=False, floors=2, cols=3, door_mat="green", shutters="green", awning=("red", "white"))),
         (-3.25, -1.25, "cream", "rroof", .50, .48, 1.35, .80, "z", dict(floors=3, cols=2, door_mat="red", timber="wood", chimney="stone")),
         (-2.05, -1.10, "sage", "broof", .56, .46, .98, .72, "x", dict(floors=2, cols=3, door_mat="wood", chimney="brick", bay=True)),
         (2.55, -1.15, "blue", "slate", .55, .48, 1.12, .76, "z", dict(floors=2, cols=2, door_mat="mustard", chimney="stone", shutters="white", sign="gold")),
         (3.75, -1.2, "mustard", "rroof", .52, .46, 1.42, .74, "x", dict(floors=3, cols=2, door_mat="plum", timber="woodd", chimney="brick")),
         (4.95, -1.05, "rose", "groof", .54, .46, 1.0, .82, "z", dict(floors=2, cols=2, door_mat="teal", awning=("green", "white"), chimney="stone"))]
    for i, (x, z, w, r, a, d, h, ri, al, kw) in enumerate(S): s.add(house(s, a, d, h, w, r, rise=ri, along=al, arch=i % 2 == 0, seed=i + 3, **{**K, **kw}), (x, gy(x, z) - .05, z), yaw=(4 if x < 0 else -4) + rg.normal(0, 2))
    # town hall with a clock tower at the end of the street
    c = A([.35, 0, -1.55]); c[1] = gy(c[0], c[2]) - .05; s.add(house(s, .78, .46, 1.05, "white", "slate", "stone", "win", "red", rise=.55, along="x", floors=2, cols=4, arch=True, rows=6, over=.12, wsize=(.085, .15), step="stone", plinth="stone", seed=1), c); s.add(tower(s, .29, 1.85, "white", "groof", "stone", "win", rise=.85, seg=8, clock="cream", hands="iron", ball_top="gold", floors=1), c + [0, .35, .18]); [s.lathe([(.055, 0), (.045, .05), (.04, .62), (.055, .68)], c + [x, 0, .62], "white", 12) for x in (-.36, -.14, .14, .36)]; s.hull(A([c + [x, y, z] for x, y in ((-.46, .68), (.46, .68), (0, .92)) for z in (.44, .70)]), "stone")
    # bandstand by the pond with carollers
    b = A([-1.05, gy(-1.05, .2), .15]); s.lathe([(.44, 0), (.44, .10), (0, .10)], b, "white", 8); [s.cyl(b + [.37 * np.cos(q), .10, .37 * np.sin(q)], b + [.37 * np.cos(q), .62, .37 * np.sin(q)], .020, "white", 8) for q in np.linspace(0, 6.2832, 9)[:-1]]; s.lathe([(.50, .62), (.48, .66), (.30, .82), (.09, .98), (.05, 1.04), (.07, 1.10), (0, 1.17)], b, "rroof", 8); [swag(s, b + [.41 * np.cos(q), .62, .41 * np.sin(q)], b + [.41 * np.cos(q + .785), .62, .41 * np.sin(q + .785)], .045, "green", B, 4, .006, .015, .012) for q in np.linspace(0, 6.2832, 9)[:-1]]; ball(s, b + [0, .58, 0], .05, "lamp", 12)
    for j, (x, z, ck, k) in enumerate(((-.16, .10, "navy", 1), (.02, .16, "red", 0), (.18, .08, "green", 2))): s.add(folk(s, ck, ("iron", "cream", "plum")[j], ("red", "green", "cream")[j], kind=k, arms=(.3, .3)), b + [x, .10, z], yaw=rg.normal(10, 15), scale=.82)
    for x, z, ck, hk, k, y, a in ((.15, .75, "red", "white", 0, 60, (.9, .7)), (.95, 1.05, "teal", "cream", 2, -70, (.8, 1.)), (1.2, .68, "mustard", "green", 0, 200, (.6, .9)), (.45, 1.25, "navy", "red", 1, 110, (.5, .6))): s.add(folk(s, ck, hk, "cream", kind=k, arms=a), (x, .022, z), R=rot("y", y) @ rot("x", 9), scale=.92)
    for x, z, ck, hk, k, y in ((-2.4, .25, "plum", "iron", 1, 70), (-2.15, .32, "green", "red", 2, 70), (-3.3, .2, "red", "green", 0, 20), (2.25, -.1, "navy", "mustard", 0, -60), (2.75, .15, "rose", "cream", 2, -110), (3.9, .1, "brick", "iron", 1, 10), (-.1, -.55, "teal", "red", 0, 0), (.72, -.62, "red", "cream", 2, -15)): s.add(folk(s, ck, hk, ("cream", "red", "mustard")[k], kind=k), (x, gy(x, z) - .01, z), yaw=y)
    s.add(snowman(s), (-3.95, gy(-3.95, .75) - .02, .75), yaw=22, scale=1.05); s.add(snowman(s, "red", "green"), (3.3, gy(3.3, .85) - .02, .85), yaw=-25, scale=.85)
    L = [(-4.9, .1), (-2.75, .05), (-1.75, .95), (2.05, .75), (3.25, .0), (4.75, .15), (-.55, -.7), (1.25, -.7)]
    for x, z in L: p = A([x, gy(x, z) - .02, z]); s.add(lamp_post(s, .80, "iron", "lamp"), p); s.lathe([(.055, -.012), (.075, 0), (.055, .012), (.035, 0), (.055, -.012)], p + [0, .60, .035], "green", 14, axis=(0, 0, 1)); ball(s, p + [0, .55, .06], .018, "red", 8)
    for (a, h1), (b_, h2) in (((0, 1.0), (1, 1.0)), ((4, 1.0), (5, 1.0))): swag(s, (L[a][0], gy(*L[a]) + .80, L[a][1]), (L[b_][0], gy(*L[b_]) + .80, L[b_][1]), .16, "green", B, 15, .008, .020, .018)
    for x, z, h, m in ((-5.35, -.5, 1.25, "pine"), (-5.75, .35, .8, "pinef"), (-3.95, -.35, .62, "pinef"), (-1.45, -.95, 1.2, "pine"), (1.5, -1.1, 1.35, "pine"), (1.95, -.45, .7, "pinef"), (4.35, -.35, .75, "pinef"), (5.6, -.35, 1.3, "pine"), (5.75, .55, .8, "pine"), (-4.75, 1.15, .7, "pine"), (2.55, 1.35, .62, "pine"), (-2.85, -1.9, 1.5, "pine"), (3.1, -1.95, 1.6, "pine"), (-.95, -2.0, 1.5, "pinef"), (1.7, -2.05, 1.7, "pine")): s.add(brush_tree(s, h, h * .33, m, "trunk", layers=8, seed=int(abs(x * 31)), tips=("orn_r", "orn_g") if m == "pine" else None, n=30), (x, gy(x, z) - .02, z))
    big = A([2.0, gy(2.0, .1), .15]); fence(s, [(-5.3, gy(-5.3, .95) - .02, .95), (-4.3, gy(-4.3, 1.25) - .02, 1.25), (-2.6, gy(-2.6, 1.35) - .02, 1.35)], "white", .17, .075)
    for p, q in (((-5.3, .0), 1),): pass
    o = s.sub(); [o.tube([(-.24, .02, e * .09), (.18, .02, e * .09), (.27, .07, e * .09), (.28, .13, e * .09)], .012, "gold", 6) for e in (-1, 1)]; o.hull(A([(x, y, z) for x, y in ((-.22, .07), (.16, .07), (.22, .20), (-.26, .17)) for z in (-.10, .10)]), "red"); [o.box((-.10 + .09 * j, .21 + .02 * (j % 2), .02 * (j - 1)), (.045, .05, .05), ("green", "gold", "blue")[j], rot("y", 20 * j), bev=.006) for j in range(3)]; s.add(o.merge(), (-3.0, gy(-3.0, .8) + .0, .82), yaw=-28, scale=1.25)
    garland(s, [(-9, -.05, 2.25), (-5, -.13, 2.42), (-2, -.08, 2.36), (1, -.15, 2.46), (4, -.08, 2.38), (9, -.1, 2.3)], .24, "pine", B, 3800, 2)
    for x, h, r in ((-6.6, 1.5, .24), (-7.3, .95, .26), (6.7, 1.25, .25), (7.4, 1.9, .24)): s.lathe([(0, -.02), (r, -.02), (r, h), (r * .8, h - .04), (0, h - .07)], (x, 0, .2), "candle", 30); s.lathe([(0, 0), (.045, .05), (.03, .14), (0, .22)], (x, h - .02, .2), "flame", 12)
    far_tree(s, (-3.6, -2.0, -6.6), 9.5, 3.9, B, 260, 1); far_tree(s, (8.5, -3.5, -7.4), 8, 3.0, B, 120, 5)
    E = np.zeros((32, 64, 3), np.float32) + A([.11, .075, .055], np.float32)
    return dict(cam=(.3, 1.75, 6.7), tgt=(.12, .72, -.4), fov=37, env=E, sun=(-.45, .70, .62), sunc=(.75, .68, .78), sunr=.18, focus_on=6.5, clamp=5)
