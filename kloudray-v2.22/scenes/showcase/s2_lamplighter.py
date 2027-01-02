"""THE LAMPLIGHTER. Portrait: one soldier in the rain, lamp lit, the black sun behind."""
from kit2 import *
LOOK = {"style": "photoreal-pro", "levers": {"auto": .15, "bright": 1.0, "contrast": 1.28, "glow": .16, "lens": .62, "grade": "film", "bumps": .9, "detail": .8}}
def build(s):
    s.smooth = True; mats(s); world(s); gear(s, wet=.9, lantern=(60, 27, 7)); rg = np.random.default_rng(8); s.mat("bead", (.95, .97, 1), ior=1.33, coat=.02)
    d = nz((.050, .075, -1)); E, D = eclipse(s, d, 8.6, hor=(.060, .058, .064), zen=(.008, .011, .018), corona=(1.9, 1.4, .85), power=.55, clouds=.5, plumes=((-.55, .12, .6, .25, .95, 3), (.75, .14, .6, -.2, .9, 6)), fires=((-.55, .18, .05, (1.2, .32, .05)), (.72, .2, .05, (1.1, .30, .05))), fill=(.05, .065, .085))
    s.quad((-60, 0, -120), (60, 0, -120), (60, 0, 8), (-60, 0, 8), "road")
    # his back to us, rifle slung across it, arms down, looking over his shoulder
    yw = 209; Yb = rot("y", yw); lk = Yb.T @ nz((-.98, -.03, .13)); o = s.sub(); W_ = soldier(o, (0, 0, 0), yw, pelvis=(0, .95, 0), chest=(0, 1.37, .03), twist=0, look=tuple(lk), gun=None, lh=(.30, .86, .05), rh=(-.30, .86, .05), poles=((.5, -.6, -.45), (-.5, -.6, -.45)), res=.0055, hres=.0022, wind=(.10, -.05), seed=3, pack=False, light=False, vest=False, tails=False)
    Pb, Cb = A([0, .95, 0.]), A([0, 1.37, .03]); up_b = nz(Cb - Pb); Tb = frame((1, 0, 0), up_b, np.cross((1, 0, 0), up_b)); q = s.sub(); q.smooth = True; fieldback(q, Pb, Cb, Tb, rg)
    n_, m_ = 15, 46; V = []   # the loose end, out on the wind in front of the black sun
    for j in range(m_): g = j / (m_ - 1); c_ = Yb.T @ (A([.115, 1.575, .02]) + A([.62 * g, .135 * np.sin(g * 2.6) - .05 * g + .020 * np.sin(g * 13), -.16 * g + .035 * np.sin(g * 9)])); w_ = .030 + .050 * min(1, g * 3) ** .7; V.append([c_ + Yb.T @ A([.012 * np.sin(x * 7 + g * 5), (x - .5) * 2 * w_, .018 * np.sin(x * 8 + g * 11) + .012 * np.sin(x * 15 - g * 17)]) for x in np.linspace(0, 1, n_)])
    i_ = np.arange(n_ * m_).reshape(m_, n_); sheet(q, A(V).reshape(-1, 3), np.concatenate([np.stack([i_[:-1, :-1], i_[1:, :-1], i_[:-1, 1:]], -1).reshape(-1, 3), np.stack([i_[1:, :-1], i_[1:, 1:], i_[:-1, 1:]], -1).reshape(-1, 3)]), "scarf", n_, m_); o.add(q, (0, 0, 0), yaw=yw)
    gd = nz((-.70, .71, .02)); Rg = aim(gd, 0); g0 = Cb + A([.120, -.150, -.262]); q = s.sub(); rifle(q, g0, Rg, lamp=False, full=True, scale=1.06); o.add(q, (0, 0, 0), yaw=yw)
    L = lambda *p: Yb @ A(p, float); G_ = lambda x, y, z: g0 + Rg @ A([x, y, z], float)
    def strap(P, w=.019, m="webb"): [o.hull(A([L(*(A(p) + A(u) * g + A(n) * l)) for p, u, n in (P[k], P[k + 1]) for g in (-w, w) for l in (0, .006)]), m) for k in range(len(P) - 1)]
    f_, b_ = G_(0, -.02, .40), G_(0, -.03, -.20); up_ = (.71, .70, 0); strap([(f_, up_, (0, 0, -1)), (f_ + [-.01, .03, .05], up_, (0, 0, -1)), (Cb + [-.150, .165, -.085], (.9, .2, 0), (0, .5, -1)), (Cb + [-.128, .205, .0], (1, 0, 0), (0, 1, 0)), (Cb + [-.110, .165, .09], (1, 0, 0), (0, .6, 1))]); strap([(b_, up_, (0, 0, -1)), (b_ + [.05, .0, .07], (.3, 1, 0), (.3, 0, -1)), (Cb + [.215, -.20, -.06], (0, 1, 0), (1, 0, -.4)), (Cb + [.222, -.16, .03], (0, 1, 0), (1, 0, .2))])
    lp = Cb + A([-.165, -.300, -.205]); q = s.sub(); lantern(q, lp, "lant", 1.25); q.tube([lp + A([0, .055, 0]), Cb + A([-.150, -.120, -.165])], .0035, "leath", 6); o.add(q, (0, 0, 0), yaw=yw)
    Kb = lambda x, y, z: L(*(A([0, .865, 0]) + A([x, y, z]))); o.tube([Kb(.20 * g, .055, -.205) for g in np.linspace(-1, 1, 12)], .058, "poncho", 20); [o.tube([Kb(x, .055 + .060 * np.cos(a), -.205 + .060 * np.sin(a)) for a in np.linspace(0, 6.283, 20)], .008, "webb", 6, cap=False) for x in (-.10, .10)]
    o.merge(); parts = [o.t[0]]; s.add(o)
    0 and beads(s, parts, rg, 1700, near=(0, 1.50, .05), rad=.42)
    for x, z, y, k in ((-2.3, -4.2, 10, WALK), (2.6, -5.5, -14, AIM), (-3.6, -8.5, 5, WALK), (1.5, -9.5, 0, WALK), (4.4, -10, -8, RUN)): soldier(s, (x, 0, z), y, seed=int(-z * 3), res=.016, hres=.010, **k)
    for x, z, w, h, br in ((-24, -30, 14, 19, .5), (-40, -40, 14, 30, .2), (26, -32, 14, 21, .4), (44, -42, 16, 30, .3), (-16, -62, 9, 11, .6), (21, -66, 10, 12, .5)): tower(s, rg, x, z, w, 10, h, (0, 0, 1), broken=br, lit=.14, mn=2.4)
    for c, r, q in (((-7.5, .5, -19), 1.7, 2), ((8.4, .4, -22), 1.5, 4)): blast(s, c, r, q, res=.08)
    sparks(s, rg, (0, 1.5, -1.6), 260, (1.7, .9, 1.4), (.6, .6, .1), (.0012, .0042), (.004, .03)); sparks(s, rg, (-.2, 1.5, .5), 26, (.7, .45, .25), (.6, .6, .1), (.0006, .0013), (.003, .012))
    softbox(s, (-2.6, 2.5, 1.9), (0, 1.45, 0), .9, 1.0, (5.2, 6.0, 7.2), "keyb"); softbox(s, (.5, .75, 2.6), (0, 1.2, 0), .8, .4, (7.5, 6.4, 5.6), "lowb"); softbox(s, (2.3, 1.9, -1.5), (0, 1.5, 0), .35, 1.0, (26, 15, 7), "rimb"); softbox(s, (-2.75, 2.3, -1.7), (0, 1.5, 0), .35, .9, (11, 13, 17), "rimc")
    cam, tgt = A([.06, 1.46, 1.90]), A([.045, 1.415, 0]); rainfall(s, rg, cam, tgt, 1100, .55, 7, 34, r=.00035, L=.10, slant=(.16, -1, .03))
    return dict(cam=tuple(cam), tgt=tuple(tgt), fov=31, env=E, sun=tuple(d), sunc=(9, 7, 4.8), sunr=.08, fog=.010, fogc=(.96, .96, .97), fogg=.4, fogbox=(-40, -1, -70, 40, 30, -1.0), depth=7, clamp=6, focus_on=1.66)
