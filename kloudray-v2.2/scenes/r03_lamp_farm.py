"""PHOTOREAL PS2 TEST. Streetlights are grown from seed on a foggy farm. Small ones in front, harvest-ready ones behind."""
from kloudray2 import *

LOOK = {"style": "photoreal", "preset": "ps2"}


def build(s):
    s.smooth = True; rg = np.random.default_rng(9); M = s.mat; A = np.array
    M("soil", (.20, .13, .085), rough=.95, tex="dirt", tscale=2.4); M("grass", (.20, .24, .09), rough=.95, tex="grass", tscale=2.2); M("road", (.24, .18, .125), rough=.95, tex="dirt", tscale=3.5)
    M("pole", (.14, .20, .18), rough=.5, tex="paint", tscale=1.3); M("polen", (.24, .36, .20), rough=.5, tex="paint", tscale=1.0); M("head", (.16, .18, .18), rough=.45, tex="metal", tscale=.9); M("wood", (.34, .25, .17), rough=.85, tex="wood", tscale=1.3); M("woodr", (.36, .11, .07), rough=.85, tex="wood", tscale=1.6); M("roof", (.40, .40, .40), rough=.6, tex="rust", tscale=2.4); M("iron", (.20, .12, .08), rough=.7, tex="rust", tscale=.9); M("dark", (.015, .015, .02), rough=.9); M("tire", (.03, .03, .03), rough=.9, tex="cloth", tscale=.5)
    M("bulb", (0, 0, 0), e=(46, 26, 9)); M("bulbs", (0, 0, 0), e=(20, 10.5, 3.2)); M("bulbd", (.80, .74, .60), rough=.15, f0=.06); M("win", (0, 0, 0), e=(9, 5, 1.8)); M("leaf", (.10, .16, .04), (.16, .22, .06), rough=.6, trans=.3); M("sack", (.40, .30, .18), rough=.95, tex="cloth", tscale=.5); M("hill", (.10, .12, .10), rough=1, tex="grass", tscale=9)
    rows = np.arange(-15.4, 16, 2.2)
    def H(X, Z):
        f = ((Z < 5.4) & (Z > -62)) * 1.0; r = .17 * np.cos(X / 2.2 * 2 * np.pi) * f; p = np.exp(-((X - 1.1) / .8) ** 2) * f; return (r * (1 - p) - .05 * p + .10 * (fbA((X * .8).astype(np.float32), X * 0, (Z * .8).astype(np.float32), 4) - .5) + .9 * np.exp(-((X + 23) / 5) ** 2)).astype(np.float32)
    terrain(s, H, -34, 34, -64, 16, 420, 420, "soil", pick=lambda x, y, z, k: (((z > 5.3) | (z < -62) | (np.abs(x) > 16.9)).astype(int) * (1 + (np.abs(z - 7.6 - .3 * np.sin(x * .6)) < 1.5)), ["soil", "grass", "road"]))
    terrain(s, lambda X, Z: (-1 + 17 * fbA((X * .018).astype(np.float32), X * 0 + 4, (Z * .018).astype(np.float32), 5) * np.clip((-Z - 64) / 60, 0, 1)).astype(np.float32), -190, 190, -190, -62, 130, 60, "hill")
    def lamp(h, k, lit="bulb", m="pole", seed=0):
        """One lamp at growth h (metres). Young ones are curled like fern tips."""
        q = np.random.default_rng(seed); o = s.sub(); c = np.clip(1.5 - h / 2.6, 0, 1); t = np.linspace(0, 1, 26); bend = .10 * h * np.sin(t * 2.2) * q.uniform(-1, 1) * c; top = h * .86
        P = np.stack([bend, t * top, t * 0], 1); a = np.linspace(0, np.pi * (.62 + .75 * c), 18)[1:]; R = h * (.15 + .02 * c); rr = R * (1 - .45 * c * np.linspace(0, 1, 17)); P = np.vstack([P, np.stack([bend[-1] + R - rr * np.cos(a), top + rr * np.sin(a) * .95, a * 0], 1)])
        r0 = .035 + .016 * h; o.tube(P, np.linspace(r0, r0 * .5, len(P)), m, 12); o.lathe([(r0 * 2.6, -.1), (r0 * 2.4, .10 * h ** .4), (r0 * 1.1, .22 * h ** .5)], (0, 0, 0), m, 14)
        e, d = P[-1], nz(P[-1] - P[-3]); w = .07 + .045 * h; d = nz(d * (.3 + .7 * c) + A([.55, -.5, 0]) * (1 - c) + [0, -.35, 0])
        o.lathe([(r0 * .5, -.02), (w * .55, .02), (w, w * .9), (w * 1.02, w * 1.1), (w * .9, w * 1.1)], e, "head", 18, axis=tuple(d)); ball(o, e + d * w * 1.05, w * (.62 if lit != "bulbd" else .6), lit, 14)
        n = int(4 + 5 * c)
        for i in range(n): leaf(o, "leaf", L=(.22 + .13 * h) * q.uniform(.7, 1.2), W=.05 + .012 * h, lift=1.0, droop=.9, base=(0, .03 + .10 * i * h / 7, 0), yaw=i * 137 + seed * 40, n=6)
        return o.merge()
    for xi, x in enumerate(rows):
        if abs(x - 1.1) < .6: continue
        z = 1.9 if -5 < x < -1.5 else 5.2; j = 0
        while z > -60:
            g = np.clip((4.6 - z) / 21, 0, 1); h = (.42 + 5.6 * g ** 1.25) * rg.uniform(.86, 1.12); d = .95 + 2.6 * g; zz = z + rg.normal(0, .06); xx = x + rg.normal(0, .05)
            lit = "bulbd" if (h < 1.0 and rg.random() < .5) or rg.random() < .06 else "bulbs" if h < 3 else "bulb"
            if 4.4 < zz and abs(x) > 6: z -= d; continue
            s.add(lamp(h, 0, lit, "polen" if h < 1.7 else "pole", int(rg.integers(0, 999))), (xx, at(H, xx, zz) - .02, zz), yaw=rg.normal(0 if x < 1 else 180, 22)); z -= d; j += 1
    # barn-red shed with a corrugated roof
    o = s.sub(); w, dd, h = 2.3, 2.0, 2.5
    for i in range(16): x = -w + (i + .5) * 2 * w / 16; hh = h + 1.25 * (1 - abs(x) / w); o.box((x, hh / 2, dd), (w / 16 - .008, hh / 2, .03), "woodr", rot("z", rg.normal(0, .25)))
    for e in (-1, 1): [o.box((e * w, h / 2, -dd + (i + .5) * 2 * dd / 12), (.03, h / 2, dd / 12 - .008), "woodr") for i in range(12)]
    o.box((0, h / 2, -dd), (w, h / 2, .03), "woodr"); o.box((0, 1.05, dd + .03), (.62, 1.05, .02), "dark"); o.box((.9, 1.02, dd + .25), (.60, 1.0, .03), "wood", rot("y", 38)); o.box((0, 2.9, dd + .05), (.34, .30, .03), "win"); [o.box((0, 2.9 + y, dd + .08), (.38, .03, .02), "wood") for y in (-.31, 0, .31)]; [o.box((x, 2.9, dd + .08), (.03, .33, .02), "wood") for x in (-.36, 0, .36)]
    for e in (-1, 1):
        n = 90; u = np.linspace(-dd - .35, dd + .35, n); cor = .035 * np.sin(u * 42); V = np.concatenate([np.stack([u * 0, h + 1.42 + cor, u], 1), np.stack([u * 0 + e * (w + .4), h - .12 + cor, u], 1)]); o.mesh(V, [[i, i + n, i + 1] for i in range(n - 1)] + [[i + 1, i + n, i + n + 1] for i in range(n - 1)], "roof")
    s.add(o.merge(), (-9.4, .15, 8.2 - 2.4), yaw=36) if 0 else s.add(o, (10.3, .0, 3.0), yaw=-32)
    # fence, sign-less post, cart of harvested bulbs, sacks
    for i in range(18):
        x = -17 + i * 2.05
        if -5.5 < x < 5.2 or x > 7: continue
        s.box((x, .55, 5.75), (.065, .62, .065), "wood", rot("z", rg.normal(0, 3)))
        for y in (.45, .88): s.box((x + 1.0, y + rg.normal(0, .02), 5.70), (1.06, .055, .022), "wood", rot("z", rg.normal(0, 1.6)))
    c = s.sub(); c.box((0, .62, 0), (.95, .03, .55), "wood"); [c.box((0, .80, e * .55), (.95, .16, .02), "wood") for e in (-1, 1)]; [c.box((e * .95, .80, 0), (.02, .16, .55), "wood") for e in (-1, 1)]
    for e in (-1, 1):
        a = np.linspace(0, 6.2832, 29); c.tube(np.stack([.25 + .46 * np.cos(a), .46 + .46 * np.sin(a), a * 0 + e * .66], 1), .035, "iron", 8, cap=False); [c.cyl((.25, .46, e * .66), (.25 + .44 * np.cos(q), .46 + .44 * np.sin(q), e * .66), .018, "wood", 6) for q in np.linspace(0, 6.283, 9)[:-1]]; c.tube([(-.9, .62, e * .42), (-2.1, .30, e * .36)], .032, "wood", 8)
    c.cyl((.25, .46, -.7), (.25, .46, .7), .035, "iron", 8)
    for i in range(44): x, y, z = rg.uniform(-.78, .78), .76 + .075 * (i // 15), rg.uniform(-.40, .40); ball(c, (x, y, z), (.105, .105, .105), "bulbs" if i % 7 == 0 else "bulbd", 12); c.cyl((x, y - .02, z), tuple(A([x, y - .02, z]) + nz(rg.normal(0, 1, 3)) * .16), .045, "head", 8)
    s.add(c.merge(), (-3.35, .02, 4.75), yaw=-34)
    for x, z, a in ((5.3, 6.3, 0), (6.0, 6.0, 40), (5.7, 6.9, 80)): robe(s, "sack", (x, 0, z), .72, .34, .20, 8, .10, int(a)); s.lathe([(.20, 0), (.10, .07), (.20, .22)], (x, .70, z), "sack", 12)
    for i in range(500): x, z = rg.uniform(-16, 16), rg.uniform(5.9, 13); (abs(z - 7.6) > 1.3) and leaf(s, "leaf", L=rg.uniform(.15, .45), W=.022, lift=1.3, droop=.5, base=(x, at(H, x, z) - .02, z), yaw=rg.uniform(0, 360), n=5)
    s.lathe([(.26, 0), (.30, .02), (.34, .42), (.37, .44), (.33, .40), (.25, .03)], (3.9, .0, 7.2), "iron", 20)
    E, D = sky((.50, .33, .25), (.045, .095, .20), (-.5, .05, -.8), glow=(.5, .22, .10), glow_amt=.6, tight=3, fall=4.5, cloud=.9, cloud_col=(.26, .17, .18), cover=.42)
    return dict(cam=(.1, 1.22, 7.5), tgt=(.75, 1.95, -8), fov=54, env=E, sun=(-.5, .35, -.5), sunc=(.9, .55, .40), sunr=.05, depth=4, fog=.015, fogh=7, fogc=(.96, .97, .98), fogg=.55, fogbox=(-60, -2, -100, 60, 16, 13), clamp=5, aosz=.6)
